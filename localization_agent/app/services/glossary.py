"""Глоссарий единой терминологии (ru/ro/en/gag)."""

TERMS = [
    {"ru": "букет", "ro": "buchet", "en": "bouquet", "gag": "buket"},
    {"ru": "цветы", "ro": "flori", "en": "flowers", "gag": "çiçekler"},
    {"ru": "доставка", "ro": "livrare", "en": "delivery", "gag": "getirme"},
    {"ru": "заказ", "ro": "comandă", "en": "order", "gag": "sipariş"},
    {"ru": "подписка", "ro": "abonament", "en": "subscription", "gag": "abonelik"},
    {"ru": "свадьба", "ro": "nuntă", "en": "wedding", "gag": "düğün"},
    {"ru": "цена", "ro": "preț", "en": "price", "gag": "fiyat"},
    {"ru": "корзина", "ro": "coș", "en": "cart", "gag": "sepet"},
    {"ru": "оплата", "ro": "plată", "en": "payment", "gag": "ödeme"},
    {"ru": "скидка", "ro": "reducere", "en": "discount", "gag": "indirim"},
]


def terms() -> list[dict]:
    return TERMS


def add_term(term: dict) -> bool:
    """Добавляет термин (обязателен ключ ru)."""
    if not term.get("ru"):
        return False
    TERMS.append(term)
    return True
