from app.services import pricing


def test_calculate_cost_base():
    assert pricing.calculate_cost(1.0, 10.0) == 55.0  # 25 + 10 + 20


def test_calculate_cost_temperature():
    assert pricing.calculate_cost(1.0, 10.0, temperature=True) == 71.5  # 55 * 1.30


def test_calculate_cost_fragile_higher():
    a = pricing.calculate_cost(1.0, 10.0, temperature=True, fragile=True)
    b = pricing.calculate_cost(1.0, 10.0, temperature=True)
    assert a > b  # хрупкий груз дороже
