"""Настройки агента по работе с флористами."""

APP_NAME = "Florist Agent"
VERSION = "0.1.0"

# Сплит сметы заказа (сумма = 100%).
SHARES = {
    "florist": 0.38,
    "supplier": 0.30,
    "logistics": 0.18,
    "platform": 0.14,
}

# Детализация логистики (входит в 18%).
LOGISTICS_BREAKDOWN = {"driver": 0.08, "cold_chain": 0.10}

ACCEPT_DEADLINE_STANDARD_MIN = 15
ACCEPT_DEADLINE_URGENT_MIN = 5
