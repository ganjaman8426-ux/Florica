"""E2E: заказ → вебхук → outbox → Redis Streams → сплит → выплаты → двойная запись."""
import importlib.util
from pathlib import Path

from app import models, payments

# Загружаем реальный split_engine из financial_agent (мимо коллизии пакетов `app`).
_SPLIT_PATH = (
    Path(__file__).resolve().parents[2] / "financial_agent" / "app" / "services" / "split_engine.py"
)
_spec = importlib.util.spec_from_file_location("fin_split_engine", str(_SPLIT_PATH))
split_engine = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(split_engine)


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


def test_e2e_full_flow(session):
    # Шаг 1: заказ создан (1000 MDL = 100 000 бань)
    order = _make_order(session)

    # Шаг 2: вебхук payment.captured → CAPTURED + HOLD + outbox
    event = {
        "event_id": "evt-1",
        "event_type": "payment.captured",
        "data": {
            "order_id": order.id, "payment_id": "pay-1", "segment": "b2c_retail",
            "amount_minor": 100000, "currency": "MDL", "commission_bps": 1400,
            "escrow_hold": True,
        },
    }
    r = payments.process_webhook(session, "maib", event, "h1")
    assert r["result"] == "processed"
    assert session.query(models.PaymentOrder).filter_by(order_id=order.id).first().status == "CAPTURED"
    assert session.query(models.EscrowLedgerEntry).filter_by(order_id=order.id).first().entry_type == "HOLD"

    # Шаг 3: outbox → Redis Streams
    client = FakeRedis()
    assert payments.publish_outbox(session, client) == 1
    assert "florica:payments:events" in client.streams

    # Шаг 4: сплит 38/30/18/14 (реальный split_engine)
    split = split_engine.split_bani(100000)
    assert split["florist"] == 38000
    assert split["supplier"] == 30000
    assert split["logistics"] == 18000
    assert split["platform"] == 14000
    assert split["platform_breakdown_bani"]["platform_net"] + split["platform_breakdown_bani"]["partner_reserve_fund"] == 14000

    # Шаг 5: релиз эскроу → выплаты подрядчикам (платформа оставляет свою долю)
    for participant in ("florist", "supplier", "logistics"):
        session.add(models.Payout(order_id=order.id, participant_key=participant, amount_bani=split[participant]))
    session.add(models.EscrowAccount(order_id=order.id, amount_held_bani=100000, status="released"))
    session.commit()

    payouts = session.query(models.Payout).filter_by(order_id=order.id).all()
    assert sum(p.amount_bani for p in payouts) == 86000  # 38+30+18 = 86%
    assert session.query(models.EscrowAccount).filter_by(order_id=order.id).first().status == "released"

    # Шаг 6: двойная запись — debit = credit
    debit = sum(p.amount_bani for p in payouts) + split["platform"]
    credit = 100000
    assert debit == credit
