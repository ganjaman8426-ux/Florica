"""Генерация ответов на комментарии (tone of voice бренда)."""

_REPLIES = {
    "positive": "Спасибо, {a}! Очень приятно 💐 А что вам нравится больше всего?",
    "question": "Отличный вопрос, {a}! Подробности — на сайте и в FAQ. Подсказать что-то конкретное? 🌷",
    "negative": "Спасибо за обратную связь, {a}. Нам жаль, что так вышло 🙏 Напишите нам в личные — разберёмся и поможем.",
    "spam": "",
}

_ESCALATE_MARKERS = ["возврат", "деньги", "гарант", "юрист", "договор", "оплат", "техническ", "данные"]


def _personalize(author: str) -> str:
    return author.strip() or "друг"


def generate(category: str, author: str, text: str = "") -> dict:
    """Возвращает {reply, escalate} для заданной категории."""
    reply_text = _REPLIES.get(category, _REPLIES["question"]).format(a=_personalize(author))
    escalate = category == "spam" or (
        category == "negative" and any(m in (text or "").lower() for m in _ESCALATE_MARKERS)
    )
    return {"reply": reply_text, "escalate": escalate}
