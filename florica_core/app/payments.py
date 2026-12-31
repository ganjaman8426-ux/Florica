"""Платёжный контур: обработка вебхука, FSM, ledger, Transactional Outbox."""
import hashlib
from datetime import datetime, timezone

from app import models, streams, webhook_security

def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def process_webhook(db, provider: str, event: dict, body_hash: str) -> dict:
    """Обработка вебхука: дедупликация + FSM + ledger + outbox.

    Возвращает {'http_status': int, 'result': str}.
    """
    event_id = event["event_id"]
    event_type = event.get("event_type", "")
    data = event.get("data", {})
    order_id = data.get("order_id", "")

    # 1) дедупликация по (provider, event_id)
    existing = db.query(models.WebhookEvent).filter_by(provider=provider, event_id=event_id).first()
    if existing:
        if existing.payload_hash == body_hash:
            return {"http_status": 200, "result": "duplicate"}
        return {"http_status": 409, "result": "payload_conflict"}

    # 2) сохранить webhook_event
    db.add(models.WebhookEvent(
        provider=provider, event_id=event_id, event_type=event_type,
        payload_hash=body_hash, payload=event,
    ))

    # 3) конечный автомат payment_orders
    target = webhook_security.EVENT_TO_STATUS.get(event_type)
    if target:
        po = db.query(models.PaymentOrder).filter_by(order_id=order_id).first()
        if po is None:
            db.add(models.PaymentOrder(
                order_id=order_id, payment_id=data.get("payment_id", ""),
                segment=data.get("segment", "b2c_retail"), status=target,
                amount_minor=data.get("amount_minor", 0), currency=data.get("currency", "MDL"),
                commission_bps=data.get("commission_bps", 0),
                escrow_hold=data.get("escrow_hold", True),
                partner_id=data.get("partner_id"), provider_tx_id=data.get("provider_tx_id"),
            ))
        else:
            if webhook_security.can_transition(po.status, event_type):
                po.status = target
                po.version += 1
            # иначе — некорректный обратный переход: игнорируем (логируется в проде)

    # 4) запись в эскроу-журнал (для capture с холдом)
    if event_type == "payment.captured" and data.get("escrow_hold"):
        db.add(models.EscrowLedgerEntry(
            order_id=order_id, reference_event_id=event_id, entry_type="HOLD",
            amount_minor=data.get("amount_minor", 0), currency=data.get("currency", "MDL"),
        ))

    # 5) outbox-событие
    db.add(models.OutboxEvent(
        aggregate_type="payment_order", aggregate_id=order_id,
        event_type=event_type, payload=event,
    ))

    db.commit()
    return {"http_status": 200, "result": "processed"}


def publish_outbox(db, redis_client) -> int:
    """Публикует неопубликованные outbox-события в Redis Streams."""
    pending = db.query(models.OutboxEvent).filter_by(status="PENDING").all()
    for ev in pending:
        streams.publish(redis_client, ev.event_type, ev.payload, correlation_id=ev.aggregate_id)
        ev.status = "PUBLISHED"
        ev.published_at = _utcnow()
    db.commit()
    return len(pending)
