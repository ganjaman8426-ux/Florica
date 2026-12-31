from app.services import payouts


def test_split():
    r = payouts.calculate_split(1000.0)
    assert r["florist"] == 380.0
    assert r["supplier"] == 300.0
    assert r["logistics"] == 180.0
    assert r["platform"] == 140.0
    assert r["logistics_breakdown"]["driver"] == 80.0
    assert r["logistics_breakdown"]["cold_chain"] == 100.0


def test_split_sums_to_total():
    r = payouts.calculate_split(1000.0)
    total = r["florist"] + r["supplier"] + r["logistics"] + r["platform"]
    assert total == 1000.0


def test_escrow_release_allowed():
    assert payouts.escrow_release_allowed(True, True) is True
    assert payouts.escrow_release_allowed(True, False) is False
    assert payouts.escrow_release_allowed(False, True) is False
