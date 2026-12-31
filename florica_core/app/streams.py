"""Redis Streams: публикация, потребление, идемпотентность, ретраи и DLQ.

Redis-клиент передаётся первым аргументом (dependency injection), поэтому
модуль тестируется без реального Redis — на любой duck-typed реализации
методов xadd / xreadgroup / xack / xgroup_create / set / get / exists.
"""
import json
import uuid

STREAMS = {
    "florica:orders": ["order.created", "order.assigned", "order.status_changed", "order.cancelled"],
    "florica:escrow": [
        "escrow.funded",
        "escrow.release_requested",
        "escrow.released",
        "escrow.refunded",
        "escrow.disputed",
    ],
    "florica:reports": ["report.submitted", "report.approved", "report.rejected"],
    "florica:notifications": ["notification.email", "notification.telegram", "notification.sms"],
    "florica:payments:events": [
        "payment.authorized",
        "payment.captured",
        "payment.failed",
        "payment.refunded",
        "escrow.released",
        "payout.completed",
    ],
}

DLQ_STREAM = "florica:dlq"
MAX_RETRIES = 3
IDEMPOTENCY_TTL_SECONDS = 86400


def stream_for(event_type: str) -> str:
    for stream, events in STREAMS.items():
        if event_type in events:
            return stream
    raise ValueError(f"unknown event_type: {event_type}")


def idempotency_key(event_id: str) -> str:
    return f"processed:{event_id}"


def publish(client, event_type: str, payload: dict, event_id: str | None = None, correlation_id: str | None = None) -> str:
    """Публикует событие в нужный поток. Возвращает message_id."""
    stream = stream_for(event_type)
    eid = event_id or str(uuid.uuid4())
    entry = {
        "event_id": eid,
        "event_type": event_type,
        "correlation_id": correlation_id or "",
        "payload": json.dumps(payload, ensure_ascii=False),
    }
    return client.xadd(stream, entry)


def create_group(client, stream: str, group: str, start: str = "0") -> None:
    try:
        client.xgroup_create(stream, group, id=start, mkstream=True)
    except Exception:
        pass  # группа уже существует


def is_processed(client, event_id: str) -> bool:
    return bool(client.exists(idempotency_key(event_id)))


def mark_processed(client, event_id: str, ttl: int = IDEMPOTENCY_TTL_SECONDS) -> None:
    client.set(idempotency_key(event_id), "1", ex=ttl)


def process_message(client, stream, group, consumer, message_id, entry, handler, max_retries: int = MAX_RETRIES) -> str:
    """Обрабатывает сообщение с идемпотентностью и ретраями.

    Возвращает: 'duplicate' | 'processed' | 'retry' | 'dlq'.
    """
    event_id = entry.get("event_id", "")
    if is_processed(client, event_id):
        client.xack(stream, group, message_id)
        return "duplicate"
    try:
        handler(entry)
        mark_processed(client, event_id)
        client.xack(stream, group, message_id)
        return "processed"
    except Exception as exc:  # noqa: BLE001
        retries = int(entry.get("retry_count", 0))
        if retries >= max_retries:
            client.xadd(DLQ_STREAM, {"event_id": event_id, "reason": str(exc), "original": json.dumps(entry, ensure_ascii=False)})
            client.xack(stream, group, message_id)
            return "dlq"
        client.xadd(stream, {**entry, "retry_count": str(retries + 1)})
        client.xack(stream, group, message_id)
        return "retry"
