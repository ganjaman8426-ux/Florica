"""Библиотека UI-компонентов и ключевые экраны."""

COMPONENTS = [
    {"name": "header", "category": "navigation", "states": ["default", "scrolled"]},
    {"name": "mobile_menu", "category": "navigation", "states": ["open", "closed"]},
    {"name": "breadcrumbs", "category": "navigation", "states": ["default"]},
    {"name": "tabs", "category": "navigation", "states": ["default", "active"]},
    {"name": "button", "category": "button", "states": ["default", "hover", "focus", "active", "disabled", "loading"]},
    {"name": "input", "category": "form", "states": ["default", "focus", "error", "disabled"]},
    {"name": "select", "category": "form", "states": ["default", "open", "error"]},
    {"name": "date_picker", "category": "form", "states": ["default", "open"]},
    {"name": "file_upload", "category": "form", "states": ["default", "dragging", "error"]},
    {"name": "bouquet_card", "category": "card", "states": ["default", "hover"]},
    {"name": "subscription_card", "category": "card", "states": ["default", "hover"]},
    {"name": "contractor_card", "category": "card", "states": ["default", "hover"]},
    {"name": "order_card", "category": "card", "states": ["default", "active"]},
    {"name": "badge_verified", "category": "feedback", "states": ["default"]},
    {"name": "rating", "category": "feedback", "states": ["default"]},
    {"name": "toast", "category": "feedback", "states": ["success", "error", "info"]},
    {"name": "modal", "category": "feedback", "states": ["open", "closed"]},
    {"name": "skeleton", "category": "feedback", "states": ["loading"]},
]

SCREENS = [
    {"name": "Главная B2C", "scope": "B2C"},
    {"name": "Каталог букетов", "scope": "B2C"},
    {"name": "Оформление предзаказа", "scope": "B2C"},
    {"name": "Кабинет B2B HoReCa", "scope": "B2B"},
    {"name": "Абонентское обслуживание", "scope": "B2B"},
    {"name": "Карточка исполнителя", "scope": "исполнитель"},
    {"name": "Фотоотчёт и статус заказа", "scope": "QC"},
]


def catalog() -> list[dict]:
    return COMPONENTS


def screens() -> list[dict]:
    return SCREENS
