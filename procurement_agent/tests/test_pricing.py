from app.services import pricing


def test_to_mdl():
    assert pricing.to_mdl(10.0, "EUR") == 195.0
    assert pricing.to_mdl(10.0, "USD") == 180.0
    assert pricing.to_mdl(10.0, "MDL") == 10.0


def test_total_cost():
    assert pricing.total_cost(20.0, 100, 50.0) == 2050.0


def test_flag_price_change():
    assert pricing.flag_price_change(10.0, 10.6)["flagged"] is True   # +6%
    assert pricing.flag_price_change(10.0, 10.4)["flagged"] is False  # +4%


def test_budget_share():
    assert pricing.budget_share(300, 1000)["within_target"] is True
    assert pricing.budget_share(400, 1000)["within_target"] is False


def test_compare_quotes():
    quotes = [
        {"supplier_name": "A", "item_name": "тюльпан", "unit_price_mdl": 15.0, "delivery_fee_mdl": 200},
        {"supplier_name": "B", "item_name": "тюльпан", "unit_price_mdl": 16.0, "delivery_fee_mdl": 0},
    ]
    r = pricing.compare_quotes(quotes, 100)
    # A: 15*100+200=1700; B: 16*100=1600 -> дешевле B
    assert r["best"] == "B"


def test_buffer_quantity():
    assert pricing.buffer_quantity(100, 0.05) == 105
    assert pricing.buffer_quantity(100, 0.10) == 110


def test_dedup_key():
    assert pricing.dedup_key("Теплица A", "тюльпан", 50) == "Теплица A|тюльпан|50"
