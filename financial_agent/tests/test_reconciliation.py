from app.services import reconciliation


def test_matched():
    assert reconciliation.classify(1000.0, 1000.0, 1000.0) == "MATCHED"


def test_pending():
    assert reconciliation.classify(1000.0, 1000.0, None) == "PENDING"


def test_mismatch():
    assert reconciliation.classify(1000.0, 980.0, 980.0) == "MISMATCH"


def test_dispute():
    assert reconciliation.classify(1000.0, 1000.0, 1000.0, dispute=True) == "DISPUTE"
