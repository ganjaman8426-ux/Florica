"""Реестр координаторов Florica и ролевая маршрутизация эскалации."""

COORDINATORS = [
    {"id": "sanya", "name": "Саня", "role": "founder", "title": "Основатель и владелец"},
    {"id": "vasya", "name": "Вася", "role": "orchestrator", "title": "Координатор / Центральный AI-оркестратор"},
    {"id": "margarita", "name": "Маргарита", "role": "clients_dealers", "title": "Клиенты и дилеры"},
    {"id": "stella", "name": "Стелла", "role": "pr", "title": "PR-менеджер"},
    {"id": "estelle", "name": "Эстель", "role": "ui_ux", "title": "Дизайнер / UI-UX"},
    {"id": "zhora", "name": "Жора", "role": "security", "title": "Безопасность"},
    {"id": "atlas", "name": "Атлас", "role": "logistics", "title": "Логистика"},
    {"id": "leksa", "name": "Лекса", "role": "legal", "title": "Юрист"},
    {"id": "solomon", "name": "Соломон", "role": "procurement", "title": "Закупки"},
]

ESCALATION_ROUTING = {
    "ANTI_BYPASS_ALERT": "security",
    "STOCK_DEFICIT": "procurement",
    "PRICE_DELTA_ALERT": "procurement",
    "FLORIST_REJECTED": "orchestrator",
    "FLORIST_TIMEOUT": "orchestrator",
    "LOGISTICS_FAILURE": "logistics",
    "LEGAL_DISPUTE": "legal",
    "CLIENT_COMPLAINT": "clients_dealers",
    "BRAND_CHECK_FAILED": "ui_ux",
}


def coordinator_for(event_type: str) -> str:
    return ESCALATION_ROUTING.get(event_type, "founder")


def get_coordinator(coordinator_id: str) -> dict | None:
    """Ищет координатора по id или по роли (security/procurement/…)."""
    for c in COORDINATORS:
        if c["id"] == coordinator_id or c["role"] == coordinator_id:
            return c
    return None
