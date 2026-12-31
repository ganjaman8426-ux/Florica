from app.services import verification


def test_verified_legal():
    r = verification.check_verification(["trade_authorization", "id_document", "bank_details"], True)
    assert r["verified"] is True


def test_missing_documents():
    r = verification.check_verification(["id_document"], False)
    assert r["verified"] is False
    assert "medical_book" in r["missing"]
