"""Управление денежными потоками."""
from app import config


def summary(inflow: float, outflow: float) -> dict:
    reserve = round(inflow * config.RESERVE_RATIO, 2)
    return {
        "inflow": round(inflow, 2),
        "outflow": round(outflow, 2),
        "reserve": reserve,
        "available_balance": round(inflow - outflow - reserve, 2),
    }
