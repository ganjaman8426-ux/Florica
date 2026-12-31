"""Аналитика аккаунта: GMV, средний чек, частота, NPS, CSAT."""


def gmv(orders: list[dict]) -> float:
    return round(sum(o.get("amount") or 0 for o in orders), 2)


def avg_check(orders: list[dict]) -> float:
    n = len(orders)
    return round(gmv(orders) / n, 2) if n else 0.0


def order_frequency(orders: list[dict], days: int) -> float:
    return round(len(orders) / days, 2) if days else 0.0


def nps(scores: list[int]) -> float:
    """NPS = (промоутеры − детракторы) / всего × 100."""
    if not scores:
        return 0.0
    n = len(scores)
    promoters = sum(1 for s in scores if s >= 9)
    detractors = sum(1 for s in scores if s <= 6)
    return round((promoters - detractors) / n * 100, 1)


def csat(scores: list[int]) -> float:
    """CSAT = средний балл / 5 × 100."""
    if not scores:
        return 0.0
    return round(sum(scores) / len(scores) / 5 * 100, 1)


def within_credit_limit(credit_limit: float, outstanding: float, order_amount: float) -> bool:
    return (outstanding + order_amount) <= credit_limit
