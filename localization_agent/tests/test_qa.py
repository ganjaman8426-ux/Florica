from app.services import qa


def test_qa_missing_var():
    r = qa.qa_report("Привет, {name}", "Hello, ")
    assert r["ok"] is False
    assert any(i["type"] == "missing_vars" for i in r["issues"])


def test_qa_overflow():
    r = qa.qa_report("текст", "очень длинный текст", max_len=5)
    assert r["ok"] is False
    assert any(i["type"] == "overflow" for i in r["issues"])


def test_qa_ok():
    r = qa.qa_report("Привет, {name}", "Hello, {name}", max_len=100)
    assert r["ok"] is True


def test_missing_translations():
    entries = {"кнопка": {"ro": "buton", "en": ""}, "меню": {"ro": "", "en": "menu"}}
    missing = qa.missing_translations(entries, "ro")
    assert "меню" in missing
