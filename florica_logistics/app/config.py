"""Настройки агента географ/логист."""

APP_NAME = "Geographer / Logistics Agent"
VERSION = "0.1.0"

# Опорная точка — примэрия Чадыр-Лунги (ул. Ленина, 91).
CHADYR_LUNGA = (46.055, 28.830)

ZONE_RADII_KM = {
    "C_LUNGA_CORE": 10,
    "GAGAUZIA_NEAR": 30,
}

ZONES = [
    {"zone_id": "C_LUNGA_CORE", "lat": 46.055, "lng": 28.830, "type": "destination"},
    {"zone_id": "GAGAUZIA_NEAR", "lat": 46.055, "lng": 28.830, "type": "destination"},
    {"zone_id": "SOUTH_MD_EXT", "lat": 46.055, "lng": 28.830, "type": "destination"},
    {"zone_id": "BARDAR_SUPPLY", "lat": 46.920, "lng": 28.660, "type": "supply"},
    {"zone_id": "CHISINAU_SUPPLY", "lat": 47.010, "lng": 28.864, "type": "supply"},
]

SPEED_KMH = 30.0
SURCHARGE_PER_KM_MDL = 5.0

# Веса скоринга кандидата (из ТЗ).
WEIGHTS = {
    "zone_travel": 0.35,
    "sla": 0.25,
    "tier": 0.20,
    "price_calendar": 0.15,
    "history": 0.05,
}
