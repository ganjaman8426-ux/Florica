"""Расчёт стоимости доставки."""
from app import config


def calculate_cost(weight_kg: float, distance_km: float, temperature: bool = False, fragile: bool = False) -> float:
    base = config.BASE_RATE_MDL + weight_kg * config.RATE_PER_KG + distance_km * config.RATE_PER_KM
    if temperature:
        base *= 1 + config.TEMPERATURE_SURCHARGE
    if fragile:
        base *= 1 + config.FRAGILE_SURCHARGE
    return round(base, 2)
