"""Геопозиционирование: расстояние, зоны, ETA, надбавки."""
import math

from app import config


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Расстояние по большому кругу, км."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def determine_zone(lat: float, lng: float) -> str:
    """Определяет зону обслуживания по расстоянию от Чадыр-Лунги."""
    d = haversine_km(config.CHADYR_LUNGA[0], config.CHADYR_LUNGA[1], lat, lng)
    if d <= config.ZONE_RADII_KM["C_LUNGA_CORE"]:
        return "C_LUNGA_CORE"
    if d <= config.ZONE_RADII_KM["GAGAUZIA_NEAR"]:
        return "GAGAUZIA_NEAR"
    return "SOUTH_MD_EXT"


def eta_minutes(distance_km: float, speed_kmh: float | None = None) -> float:
    speed = speed_kmh or config.SPEED_KMH
    return round(distance_km / speed * 60)


def surcharge_mdl(distance_km: float, zone: str, callout_fee: float = 0.0) -> float:
    if zone == "C_LUNGA_CORE":
        return round(callout_fee, 2)
    return round(callout_fee + distance_km * config.SURCHARGE_PER_KM_MDL, 2)
