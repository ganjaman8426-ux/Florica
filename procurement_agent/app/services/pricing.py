"""Ценообразование: нормализация в MDL, сравнение, бюджетная доля."""
from app import config


def to_mdl(amount: float, currency: str) -> float:
    rate = config.EXCHANGE_RATES.get((currency or "MDL").upper(), 1.0)
    return round(amount * rate, 2)


def total_cost(unit_price_mdl: float, quantity: int, delivery_fee_mdl: float = 0.0) -> float:
    return round(unit_price_mdl * quantity + delivery_fee_mdl, 2)


def price_change_pct(old_price: float, new_price: float) -> float:
    if not old_price:
        return 0.0
    return round((new_price - old_price) / old_price * 100, 2)


def flag_price_change(old_price: float, new_price: float) -> dict:
    pct = price_change_pct(old_price, new_price)
    return {"pct": pct, "flagged": abs(pct) > config.PRICE_CHANGE_THRESHOLD_PCT}


def budget_share(supplier_cost: float, order_total: float) -> dict:
    share = supplier_cost / order_total if order_total else 0.0
    return {"share": round(share, 4), "within_target": share <= config.BUDGET_SHARE_TARGET}


def compare_quotes(quotes: list[dict], quantity: int) -> dict:
    """Ранжирует предложения по итоговой стоимости (цена × количество + доставка)."""
    ranked = []
    for q in quotes:
        total = total_cost(q.get("unit_price_mdl", 0), quantity, q.get("delivery_fee_mdl", 0))
        ranked.append(
            {
                "supplier_name": q.get("supplier_name"),
                "item_name": q.get("item_name"),
                "unit_price_mdl": q.get("unit_price_mdl"),
                "delivery_fee_mdl": q.get("delivery_fee_mdl", 0),
                "total_mdl": total,
            }
        )
    ranked.sort(key=lambda x: x["total_mdl"])
    return {"ranked": ranked, "best": ranked[0]["supplier_name"] if ranked else None}


def buffer_quantity(quantity: int, pct: float = 0.05) -> int:
    """Резерв буферного объёма (+5–10% на брак/пересорт)."""
    return round(quantity * (1 + pct))


def dedup_key(supplier_name: str, item_name: str, stem_length_cm=None) -> str:
    """Ключ дедупликации прайса (supplier + позиция + длина стебля)."""
    return f"{supplier_name}|{item_name}|{stem_length_cm or ''}"
