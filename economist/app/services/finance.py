"""Финансовое моделирование: NPV, IRR, DPP, ROI, сценарии."""
from app import config


def npv(cash_flows: list[float], rate: float, initial_investment: float) -> float:
    """NPV = Σ CF_t/(1+r)^t − I0."""
    total = 0.0
    for t, cf in enumerate(cash_flows, start=1):
        total += cf / (1 + rate) ** t
    return total - initial_investment


def irr(cash_flows: list[float], initial_investment: float) -> float:
    """Внутренняя норма доходности, % (бинарный поиск)."""
    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(cash_flows, mid, initial_investment) > 0:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2 * 100, 2)


def dpp(cash_flows: list[float], rate: float, initial_investment: float) -> float | None:
    """Дисконтированный срок окупаемости, лет (None — не окупается)."""
    cumulative = 0.0
    for t, cf in enumerate(cash_flows, start=1):
        discounted = cf / (1 + rate) ** t
        cumulative += discounted
        if cumulative >= initial_investment:
            prev = cumulative - discounted
            fraction = (initial_investment - prev) / discounted
            return round(t - 1 + fraction, 2)
    return None


def roi(total_profit: float, initial_investment: float) -> float:
    return round(total_profit / initial_investment * 100, 2) if initial_investment else 0.0


def metrics(initial_investment: float, cash_flows: list[float], discount_rate: float) -> dict:
    total_profit = sum(cash_flows) - initial_investment
    return {
        "npv": round(npv(cash_flows, discount_rate, initial_investment), 2),
        "irr": irr(cash_flows, initial_investment),
        "dpp": dpp(cash_flows, discount_rate, initial_investment),
        "roi": roi(total_profit, initial_investment),
    }


def scenarios(initial_investment: float, base_cash_flows: list[float], discount_rate: float) -> dict:
    """Оптимистичный / базовый / пессимистичный сценарии."""
    result: dict = {}
    for name, factor in config.SCENARIO_FACTORS.items():
        flows = [cf * factor for cf in base_cash_flows]
        result[name] = metrics(initial_investment, flows, discount_rate)
    return result
