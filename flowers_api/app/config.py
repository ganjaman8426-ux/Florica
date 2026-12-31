"""Настройки приложения.

Сюда складываются пути, идентификаторы моделей и прайс-лист,
чтобы сервисы не содержали «магических» значений.
"""
from decimal import Decimal
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

APP_NAME = "Flower Design API"
VERSION = "0.1.0"

# Прайс-лист для /estimate (в MDL). Заполните реальными ценами.
PRICE_CATALOG_MDL = {
    "tulip": 18.0,       # тюльпан
    "rose": 45.0,        # роза
    "greenery": 12.0,    # зелень
    "decor": 25.0,       # декор
    "packaging": 40.0,   # упаковка
    "work_hour": 150.0,  # час работы флориста
}

# Целевые доли заказа (от суммы до налога, base = subtotal + commission).
# В сумме с платформой (комиссией) дают 1.0.
SUPPLIER_SHARE = Decimal("0.30")
FLORIST_SHARE = Decimal("0.38")
LOGISTICS_SHARE = Decimal("0.18")            # = водители + холодовая цепь
LOGISTICS_DRIVERS_SHARE = Decimal("0.08")    # водители/экспедиторы
LOGISTICS_COLD_CHAIN_SHARE = Decimal("0.10")  # холодовая цепь

# Знаки после запятой по валютам (ISO 4217).
CURRENCY_DECIMALS = {
    "MDL": 2,
    "EUR": 2,
    "USD": 2,
    "RON": 2,
    "UAH": 2,
    "JPY": 0,
}

# Курсы: сколько единиц валюты даёт 1 MDL (базовая валюта). ЗАПОЛНИТЕ реальными курсами.
EXCHANGE_RATES = {
    "MDL": Decimal("1"),
    "EUR": Decimal("0.052"),
    "USD": Decimal("0.056"),
    "RON": Decimal("0.26"),
    "UAH": Decimal("2.4"),
    "JPY": Decimal("8.2"),
}

# Идентификаторы моделей для ControlNet (Hugging Face).
SD_MODEL_ID = "runwayml/stable-diffusion-v1-5"
CONTROLNET_MODEL_IDS = {
    "canny": "lllyasviel/control_v11p_sd15_canny",
    "depth": "lllyasviel/control_v11f1p_sd15_depth",
    "pose": "lllyasviel/control_v11p_sd15_openpose",
}
