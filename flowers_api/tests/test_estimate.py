"""Тесты логики расчёта сметы (/estimate): валюты, налог, округление."""
from app.services.estimate import estimate


def test_empty_items_returns_zero():
    result = estimate([], commission_percent=10)
    assert result["currency"] == "MDL"
    assert result["lines"] == []
    assert result["subtotal"] == 0.0
    assert result["tax"] == 0.0
    assert result["commission"] == 0.0
    assert result["total"] == 0.0


def test_catalog_price_lookup():
    # unit_price == 0 -> цена из прайс-листа (tulip = 18 MDL)
    result = estimate([{"name": "tulip", "quantity": 10, "unit_price": 0}], commission_percent=0)
    assert result["lines"][0]["unit_price"] == 18.0
    assert result["subtotal"] == 180.0


def test_catalog_price_lookup_is_case_insensitive():
    result = estimate([{"name": "Tulip", "quantity": 2, "unit_price": 0}], commission_percent=0)
    assert result["lines"][0]["unit_price"] == 18.0


def test_explicit_price_overrides_catalog():
    result = estimate([{"name": "tulip", "quantity": 2, "unit_price": 25.0}], commission_percent=0)
    assert result["lines"][0]["unit_price"] == 25.0
    assert result["subtotal"] == 50.0


def test_unknown_item_has_zero_price():
    result = estimate([{"name": "mystery", "quantity": 5, "unit_price": 0}], commission_percent=0)
    assert result["lines"][0]["unit_price"] == 0.0
    assert result["subtotal"] == 0.0


def test_commission_is_share_of_total():
    # комиссия 15% берётся от ИТОГА: total = subtotal / (1 - 0.15)
    result = estimate(
        [
            {"name": "tulip", "quantity": 21, "unit_price": 0},     # 378.0
            {"name": "greenery", "quantity": 3, "unit_price": 0},  # 36.0
            {"name": "work_hour", "quantity": 1, "unit_price": 0},  # 150.0
        ],
        commission_percent=15,
    )
    assert result["subtotal"] == 564.0
    assert result["tax"] == 0.0
    assert round(result["commission"] / result["total"] * 100, 1) == 15.0
    assert round(result["total"], 2) == round(564.0 / 0.85, 2)


def test_tax_is_applied():
    # налог 20% от subtotal (36); комиссия 10% от итога (20); total = 180 + 36 + 20
    result = estimate(
        [{"name": "tulip", "quantity": 10, "unit_price": 0}],
        tax_percent=20,
        commission_percent=10,
    )
    assert result["subtotal"] == 180.0
    assert result["tax"] == 36.0
    assert result["commission"] == 20.0
    assert result["total"] == 236.0


def test_rounding_half_up():
    # 1.005 при банковском round() дал бы 1.00; half-up -> 1.01
    result = estimate([{"name": "x", "quantity": 1, "unit_price": 1.005}], commission_percent=0)
    assert result["subtotal"] == 1.01


def test_float_precision_rounding():
    # 0.1 + 0.2 должно дать ровно 0.3
    result = estimate(
        [
            {"name": "a", "quantity": 1, "unit_price": 0.1},
            {"name": "b", "quantity": 1, "unit_price": 0.2},
        ],
        commission_percent=0,
    )
    assert result["subtotal"] == 0.3
    assert result["total"] == 0.3


def test_line_subtotals():
    result = estimate(
        [
            {"name": "tulip", "quantity": 4, "unit_price": 0},  # 72.0
            {"name": "decor", "quantity": 2, "unit_price": 0},  # 50.0
        ],
        commission_percent=0,
    )
    assert result["lines"][0]["subtotal"] == 72.0
    assert result["lines"][1]["subtotal"] == 50.0
    assert result["subtotal"] == 122.0


def test_currency_echo_and_catalog_conversion():
    # 1 тюльпан из каталога (18 MDL) * 0.052 EUR/MDL = 0.936 -> 0.94 EUR
    result = estimate(
        [{"name": "tulip", "quantity": 1, "unit_price": 0}],
        currency="eur",
        commission_percent=0,
    )
    assert result["currency"] == "EUR"
    assert result["subtotal"] == 0.94


def test_currency_zero_decimals_rounding():
    # JPY: 0 знаков после запятой; 10.5 -> 11 (half-up)
    result = estimate(
        [{"name": "x", "quantity": 1, "unit_price": 10.5}],
        currency="JPY",
        commission_percent=0,
    )
    assert result["subtotal"] == 11.0
    assert result["total"] == 11.0


def test_split_distribution():
    # явная цена 100, комиссия 14%: доли от итога 30/38/18/14 и 8/10
    result = estimate([{"name": "x", "quantity": 1, "unit_price": 100.0}], commission_percent=14)
    s = result["split"]
    total = result["total"]
    assert round(s["supplier"] / total * 100, 1) == 30.0
    assert round(s["florist"] / total * 100, 1) == 38.0
    assert round(s["logistics"] / total * 100, 1) == 18.0
    assert round(s["drivers"] / total * 100, 1) == 8.0
    assert round(s["cold_chain"] / total * 100, 1) == 10.0
    assert round(s["platform"] / total * 100, 1) == 14.0
    # логистика = водители + холодовая цепь
    assert round(s["drivers"] + s["cold_chain"], 2) == round(s["logistics"], 2)
