from app.services import risk


def test_risk_hedging():
    r = risk.assess(12.0, True, False)
    assert r["risks"]
    assert r["hedging"]


def test_risk_low():
    r = risk.assess(3.0, False, False)
    assert r["risks"][0]["level"] == "low"
