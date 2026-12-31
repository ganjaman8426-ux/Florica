"""Автоматическая сверка."""


def classify(
    order_amount: float,
    gateway_amount: float,
    payout_amount: float | None = None,
    dispute: bool = False,
) -> str:
    if dispute:
        return "DISPUTE"
    if payout_amount is None:
        return "PENDING"
    if order_amount == gateway_amount == payout_amount:
        return "MATCHED"
    return "MISMATCH"
