"""Сплит сметы и эскроу-гейты."""
from app import config


def calculate_split(order_total_mdl: float) -> dict:
    result = {k: round(order_total_mdl * v, 2) for k, v in config.SHARES.items()}
    result["logistics_breakdown"] = {
        k: round(order_total_mdl * v, 2) for k, v in config.BREAKDOWN.items()
    }
    return result


def validate_shares(
    florist: float, supplier: float, logistics: float, platform: float, driver: float, cold_chain: float
) -> bool:
    main = round(florist + supplier + logistics + platform, 4)
    breakdown = round(driver + cold_chain, 4)
    return main == 1.0 and breakdown == round(logistics, 4)


def escrow_gate_passed(qc_approved: bool, delivery_confirmed: bool) -> bool:
    return bool(qc_approved) and bool(delivery_confirmed)
