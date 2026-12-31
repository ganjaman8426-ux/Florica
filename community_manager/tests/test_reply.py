from app.services import reply


def test_reply_positive():
    r = reply.generate("positive", "Анна", "Спасибо")
    assert "Анна" in r["reply"]
    assert r["escalate"] is False


def test_reply_negative_escalate():
    r = reply.generate("negative", "Иван", "Хочу возврат денег")
    assert r["escalate"] is True


def test_reply_spam():
    r = reply.generate("spam", "", "http://spam.com")
    assert r["reply"] == ""
    assert r["escalate"] is True
