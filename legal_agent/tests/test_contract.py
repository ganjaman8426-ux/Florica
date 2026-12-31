from app.services import contract


def test_contract_critical():
    r = contract.review("Договор с неограниченная ответственность заказчика", "Молдова", "исполнитель")
    assert r["verdict"] == "red"
    assert any(f["level"] == "critical" for f in r["findings"])


def test_contract_missing_sections():
    r = contract.review("Предмет договора — поставка цветов.", "Молдова", "исполнитель")
    assert r["verdict"] == "yellow"


def test_contract_clean():
    text = ("Предмет договора. Оплата. Расторжение. Конфиденциальность. "
            "Персональные данные. Форс-мажор. Применимое право.")
    r = contract.review(text, "Молдова", "исполнитель")
    assert r["verdict"] == "green"
