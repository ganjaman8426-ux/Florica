from app.services import compliance


def test_compliance_full():
    text = "Договор: 231/2010, персональные данные, права потребителей"
    r = compliance.compliance_check(text)
    assert r["passed"] is True


def test_compliance_missing():
    r = compliance.compliance_check("Обычный договор")
    assert r["passed"] is False
