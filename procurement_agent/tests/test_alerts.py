from datetime import datetime

from app.services import alerts


def test_missing_fields():
    q = {"moq": 0, "valid_until": "", "availability": ""}
    assert len(alerts.missing_fields(q)) == 3


def test_clarification_draft():
    draft = alerts.clarification_draft("Теплица", ["MOQ", "дата срезки"])
    assert "Теплица" in draft
    assert "MOQ" in draft


def test_is_stale():
    old = datetime(2026, 1, 1)
    now = datetime(2026, 1, 20)
    assert alerts.is_stale(old, "flowers", now)["stale"] is True    # 19 > 14
    assert alerts.is_stale(old, "packaging", now)["stale"] is False  # 19 < 30


def test_rfq_template():
    t = alerts.rfq_template()
    assert t["subject"]
    assert "MOQ" in t["body"]


def test_po_draft():
    draft = alerts.po_draft("Теплица A", [{"name": "тюльпан", "quantity": 500, "unit_price_mdl": 17.5}])
    assert "Теплица A" in draft
    assert "500" in draft
    assert "утверждение координатора" in draft
