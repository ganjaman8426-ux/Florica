"""Настройки агента по закупкам."""

APP_NAME = "Procurement Agent"
VERSION = "0.1.0"

# Курсы для нормализации в MDL.
EXCHANGE_RATES = {"MDL": 1.0, "EUR": 19.5, "USD": 18.0}

# Целевая доля поставщика в смете заказа.
BUDGET_SHARE_TARGET = 0.30

# Порог алерта по изменению цены.
PRICE_CHANGE_THRESHOLD_PCT = 5.0

# Срок актуальности прайса (дни) по категориям.
STALE_DAYS = {"flowers": 14, "packaging": 30, "decor": 30, "frame": 30}

RFQ_SUBJECT = "Запрос актуального прайс-листа — платформа Florica (Чадыр-Лунга)"
