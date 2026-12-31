from app import models, payments


class FakeRedis:
    def __init__(self):
        self.streams = {}
        self._n = 0

    def xadd(self, stream, fields):
        self._n += 1
        self.streams.setdefault(stream, []).append((f"{self._n}-0", dict(fields)))
        return f"{self._n}-0"


def _make_order(session):
    role = models.Role(name="client_b2c")
    session.add(role)
    session.commit()
    user = models.User(email="c@florica.md", phone="1", password_hash="x", full_name="C", role_id=role.id)
    session.add(user)
    session.commit()
    order = models.Order(client_id=user.id, order_type="b2c_retail", total_amount_bani=100000)
    session.add(order)
    session.commit()
    return order


def _captured_event(order_id, event_id="evt-1"):
    return {
        "event_id": event_id,
        "event_type": "payment.captured",
        "data": {
            "order_id": order_id, "payment_id": "pay-1", "segment": "b2c_retail",
            "amount_minor": 100000, "currency": "MDL", "commission_bps": 1400,
            "escrow_hold": True,
        },
    }


def test_process_webhook_captured(session):
    order = _make_order(session)
    r = payments.process_webhook(session, "maib", _captured_event(order.id), "hash-1")
    assert r["http_status"] == 200 and r["result"] == "processed"
    po = session.query(models.PaymentOrder).filter_by(order_id=order.id).first()
    assert po.status == "CAPTURED"
    ledger = session.query(models.EscrowLedgerEntry).filter_by(order_id=order.id).first()
    assert ledger is not None and ledger.entry_type == "HOLD"
    outbox = session.query(models.OutboxEvent).filter_by(event_type="payment.captured").first()
    assert outbox is not None


def test_process_webhook_duplicate(session):
    order = _make_order(session)
    event = _captured_event(order.id)
    payments.process_webhook(session, "maib", event, "hash-1")
    r2 = payments.process_webhook(session, "maib", event, "hash-1")
    assert r2["result"] == "duplicate"


def test_process_webhook_conflict(session):
    order = _make_order(session)
    event = _captured_event(order.id)
    payments.process_webhook(session, "maib", event, "hash-1")
    r2 = payments.process_webhook(session, "maib", event, "hash-2")
    assert r2["result"] == "payload_conflict"
    assert r2["http_status"] == 409


def test_process_webhook_fsm_reverse_ignored(session):
    order = _make_order(session)
    payments.process_webhook(session, "maib", _captured_event(order.id), "h1")
    authorized = {
        "event_id": "evt-2", "event_type": "payment.authorized",
        "data": {"order_id": order.id, "payment_id": "pay-1", "amount_minor": 100000},
    }
    payments.process_webhook(session, "maib", authorized, "h2")
    po = session.query(models.PaymentOrder).filter_by(order_id=order.id).first()
    assert po.status == "CAPTURED"  # обратный переход не применён


def test_publish_outbox(session):
    session.add(models.OutboxEvent(event_type="payment.captured", payload={"order_id": "o1"}, aggregate_id="o1"))
    session.commit()
    client = FakeRedis()
    n = payments.publish_outbox(session, client)
    assert n == 1
    assert "florica:payments:events" in client.streams
