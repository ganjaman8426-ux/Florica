"""Сплит-движок: точная десятичная арифметика 38/30/18/14."""
from decimal import Decimal, ROUND_HALF_UP

SHARES = {
    "florist": Decimal("0.38"),
    "supplier": Decimal("0.30"),
    "logistics": Decimal("0.18"),
    "platform": Decimal("0.14"),
}

# t488: доли в базисных пунктах (bps), сумма = 10 000 bps.
SHARES_BPS = {
    "florist": 3800,
    "supplier": 3000,
    "logistics": 1800,
    "platform": 1400,  # is_rounding_sink — приёмник остатка округления
}
LOGISTICS_BREAKDOWN_BPS = {"driver": 800, "cold_chain": 1000}
# Платформа 14% = platform_net 11% + partner_reserve_fund 3%.
PLATFORM_BREAKDOWN_BPS = {"platform_net": 1100, "partner_reserve_fund": 300}
BPS_TOTAL = 10000


def split_amounts(base) -> dict[str, Decimal]:
    """Распределяет базу по долям; остаток округления (±0.01) — на платформу."""
    base = Decimal(str(base))
    amounts = {
        k: (base * v).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        for k, v in SHARES.items()
    }
    residue = (base - sum(amounts.values())).quantize(Decimal("0.01"))
    amounts["platform"] = (amounts["platform"] + residue).quantize(Decimal("0.01"))
    return amounts


def split_bani(amount_bani: int) -> dict:
    """Целочисленный сплит в минимальных единицах (бани).
    Остаток целочисленного деления → платформа (is_rounding_sink)."""
    amounts: dict[str, int] = {}
    total = 0
    for key, bps in SHARES_BPS.items():
        amt = amount_bani * bps // BPS_TOTAL
        amounts[key] = amt
        total += amt
    amounts["platform"] += amount_bani - total  # rounding sink
    amounts["logistics_breakdown_bani"] = {
        k: amount_bani * bps // BPS_TOTAL for k, bps in LOGISTICS_BREAKDOWN_BPS.items()
    }
    reserve = amount_bani * PLATFORM_BREAKDOWN_BPS["partner_reserve_fund"] // BPS_TOTAL
    amounts["platform_breakdown_bani"] = {
        "partner_reserve_fund": reserve,
        "platform_net": amounts["platform"] - reserve,
    }
    return amounts


def validate(base, amounts: dict) -> bool:
    return sum(amounts.values()) == Decimal(str(base))


def idempotency_key(order_id: str, version: int = 1) -> str:
    return f"split_{order_id}_v{version}"
