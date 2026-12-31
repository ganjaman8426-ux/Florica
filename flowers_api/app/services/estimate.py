"""Расчёт сметы: мультивалютность, налог, округление и распределение долей.

Доли заказа задаются фиксированными процентами от суммы заказа до налога
(base = subtotal + commission):
    supplier 30%, logistics 18% (drivers 8% + cold_chain 10%), florist 38%,
    platform 14% (комиссия, параметр commission_percent).

Комиссия трактуется как ДОЛЯ ПЛАТФОРМЫ от итога: commission = base * rate,
где base = subtotal / (1 - rate). Внутри вся арифметика в Decimal (ROUND_HALF_UP).
"""
from decimal import Decimal, ROUND_HALF_UP

from app import config


def _d(value) -> Decimal:
    """Превращает число в Decimal без потери точности float."""
    return Decimal(str(value))


def _currency_decimals(currency: str) -> int:
    return config.CURRENCY_DECIMALS.get(currency.upper(), 2)


def _rate(currency: str) -> Decimal:
    return config.EXCHANGE_RATES.get(currency.upper(), Decimal("1"))


def _quantize(value: Decimal, currency: str) -> Decimal:
    decimals = _currency_decimals(currency)
    quantum = Decimal(1).scaleb(-decimals)
    return value.quantize(quantum, rounding=ROUND_HALF_UP)


def _unit_price(name: str, unit_price: Decimal, currency: str) -> Decimal:
    """Цена продажи единицы в валюте запроса."""
    if unit_price > 0:
        return unit_price  # явная цена уже в валюте запроса
    base_mdl = _d(config.PRICE_CATALOG_MDL.get(name.lower(), 0.0))
    return base_mdl * _rate(currency)  # каталог в MDL -> конвертация


def estimate(
    items: list[dict],
    currency: str = "MDL",
    tax_percent: float = 0.0,
    commission_percent: float = 14.0,
) -> dict:
    """Считает смету и возвращает словарь, совместимый с EstimateResult."""
    currency = currency.upper()
    lines: list[dict] = []
    subtotal = Decimal("0")

    for it in items:
        price = _unit_price(it["name"], _d(it["unit_price"]), currency)
        qty = _d(it["quantity"])
        line_subtotal = qty * price
        subtotal += line_subtotal
        lines.append(
            {
                "name": it["name"],
                "quantity": it["quantity"],
                "unit_price": float(_quantize(price, currency)),
                "subtotal": float(_quantize(line_subtotal, currency)),
            }
        )

    platform_rate = _d(commission_percent) / _d(100)
    base = subtotal / (Decimal("1") - platform_rate)  # subtotal + commission
    commission = base * platform_rate
    supplier = base * config.SUPPLIER_SHARE
    florist = base * config.FLORIST_SHARE
    logistics = base * config.LOGISTICS_SHARE
    drivers = base * config.LOGISTICS_DRIVERS_SHARE
    cold_chain = base * config.LOGISTICS_COLD_CHAIN_SHARE
    tax = subtotal * _d(tax_percent) / _d(100)
    total = base + tax

    return {
        "currency": currency,
        "lines": lines,
        "subtotal": float(_quantize(subtotal, currency)),
        "tax": float(_quantize(tax, currency)),
        "commission": float(_quantize(commission, currency)),
        "total": float(_quantize(total, currency)),
        "split": {
            "supplier": float(_quantize(supplier, currency)),
            "florist": float(_quantize(florist, currency)),
            "logistics": float(_quantize(logistics, currency)),
            "drivers": float(_quantize(drivers, currency)),
            "cold_chain": float(_quantize(cold_chain, currency)),
            "platform": float(_quantize(commission, currency)),
        },
    }
