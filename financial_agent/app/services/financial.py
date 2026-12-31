"""Обработка финансового события: сплит + сверка + идемпотентность."""
from decimal import Decimal

from app.services import split_engine


def process_event(event: dict) -> dict:
    gross = Decimal(str(event["gross_amount"]))
    fee = Decimal(str(event.get("gateway_fee", 0)))
    net = event.get("net_amount")
    base = Decimal(str(net)) if net is not None else gross - fee

    amounts = split_engine.split_amounts(base)
    key = split_engine.idempotency_key(event["order_id"])

    participants = event.get("participants", {})
    splits = {
        "florist": {"id": participants.get("florist_id", "fl_unknown"), "share": 0.38, "amount": float(amounts["florist"])},
        "supplier": {"id": participants.get("supplier_id", "sup_unknown"), "share": 0.30, "amount": float(amounts["supplier"])},
        "logistics": {"id": participants.get("logistics_id", "log_unknown"), "share": 0.18, "amount": float(amounts["logistics"])},
        "platform": {"id": "florica", "share": 0.14, "amount": float(amounts["platform"])},
    }

    status = "MATCHED" if (base + fee) == gross else "MISMATCH"
    notes = (
        "Расхождений не выявлено. Готово к выплате."
        if status == "MATCHED"
        else "Выявлено расхождение. Требуется проверка."
    )

    return {
        "status": status,
        "order_id": event["order_id"],
        "idempotency_key": key,
        "distribution_base": float(base),
        "splits": splits,
        "reconciliation_notes": notes,
        "requires_human_approval": status != "MATCHED",
    }
