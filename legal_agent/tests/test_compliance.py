from app.services import compliance


def test_compliance_ad_missing_label():
    r = compliance.check("Купите букет со скидкой", "instagram", commercial=True, jurisdiction="Молдова")
    assert r["verdict"] == "yellow"


def test_compliance_clean():
    r = compliance.check("Наш букет: тюльпаны", "telegram", commercial=False, jurisdiction="Молдова")
    assert r["verdict"] == "green"
