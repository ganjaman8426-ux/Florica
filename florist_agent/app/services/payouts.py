"""Эскроу-расчёты: сплит сметы и условия разблокировки выплаты."""
from app import config


def calculate_split(order_total_mdl: float) -> dict:
    """Сплит 38/30/18/14 с детализацией логистики 8/10."""
    result = {k: round(order_total_mdl * v, 2) for k, v in config.SHARES.items()}
    result["logistics_breakdown"] = {
        k: round(order_total_mdl * v, 2) for k, v in config.LOGISTICS_BREAKDOWN.items()
    }
    return result


def escrow_release_allowed(qc_passed: bool, delivery_confirmed: bool) -> bool:
    """Выплата 38% флористу — только при QC + доставке."""
    return bool(qc_passed) and bool(delivery_confirmed)
