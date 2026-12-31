from app.services import glossary, translator


def test_translate_known_term():
    assert translator.translate("букет", "ro") == "buchet"


def test_translate_phrase():
    r = translator.translate("букет и доставка", "ro")
    assert "buchet" in r and "livrare" in r


def test_translate_preserves_placeholder():
    r = translator.translate("Заказ {name}: букет", "en")
    assert "{name}" in r
    assert "bouquet" in r


def test_unknown_words():
    unknown = translator.unknown_words("букет и загадочноеслово", "ru")
    assert "букет" not in unknown
    assert "загадочноеслово" in unknown


def test_add_term():
    assert glossary.add_term({"ru": "арка", "ro": "arcadă", "en": "arch", "gag": "arka"})
