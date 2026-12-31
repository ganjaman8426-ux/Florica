from app.services import escrow, fraud


def test_fraud_high_on_bypass():
    r = fraud.risk_assess({"anti_bypass": True})
    assert r["level"] == "high"
    assert r["blocked"] is True


def test_fraud_low():
    r = fraud.risk_assess({})
    assert r["level"] == "low"
    assert r["blocked"] is False


def test_escrow_blocked_without_photos():
    r = escrow.escrow_check(False, False, True, True)
    assert r["blocked"] is True
    assert "MISSING_PHOTO_BEFORE" in r["reasons"]


def test_escrow_allowed():
    r = escrow.escrow_check(True, True, True, True)
    assert r["allowed"] is True
