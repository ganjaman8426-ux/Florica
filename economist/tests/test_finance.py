from app.services import finance


def test_npv():
    assert round(finance.npv([500.0, 500.0, 500.0], 0.10, 1000.0), 2) == 243.43


def test_irr():
    result = finance.irr([500.0, 500.0, 500.0], 1000.0)
    assert 20.0 < result < 25.0


def test_dpp():
    assert round(finance.dpp([500.0, 500.0, 500.0], 0.10, 1000.0), 2) == 2.35


def test_roi():
    assert finance.roi(500.0, 1000.0) == 50.0


def test_scenarios():
    r = finance.scenarios(1000.0, [500.0, 500.0, 500.0], 0.10)
    assert r["optimistic"]["npv"] > r["base"]["npv"] > r["pessimistic"]["npv"]
