from app.services import classify


def test_classify_positive():
    assert classify.classify("Спасибо, очень красиво!") == "positive"


def test_classify_question():
    assert classify.classify("Сколько стоит букет?") == "question"


def test_classify_negative():
    assert classify.classify("Это ужасно, я недоволен") == "negative"


def test_classify_spam():
    assert classify.classify("Заработай на http://spam.com") == "spam"
