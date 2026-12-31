"""Настройки интеграции Poșta Moldovei."""

APP_NAME = "Posta Moldovei Integration"
VERSION = "0.1.0"

# Тарифы (заглушка — в проде берутся из API Poșta Moldovei).
BASE_RATE_MDL = 25.0
RATE_PER_KG = 10.0
RATE_PER_KM = 2.0
TEMPERATURE_SURCHARGE = 0.30  # +30% (рефрижератор/термобокс)
FRAGILE_SURCHARGE = 0.15      # +15% (хрупкий груз)
