"""Классификация комментариев по тональности и категории."""

_SPAM_MARKERS = ["http", "www.", "купить", "заработ", "реклама", "крипто", "казино"]
_NEGATIVE_MARKERS = ["плохо", "ужас", "отврат", "разочар", "жалоб", "недовол", "не нравится", "хуже"]
_POSITIVE_MARKERS = ["спасибо", "супер", "класс", "отлично", "люблю", "красив", "шикарн", "👍", "❤", "🔥"]
_QUESTION_MARKERS = ["сколько", "цена", "как", "где", "когда", "почему", "есть ли", "стоит"]


def classify(text: str) -> str:
    """Возвращает категорию: positive | question | negative | spam."""
    t = (text or "").lower()
    if any(m in t for m in _SPAM_MARKERS):
        return "spam"
    if any(m in t for m in _NEGATIVE_MARKERS):
        return "negative"
    if "?" in t or any(m in t for m in _QUESTION_MARKERS):
        return "question"
    if any(m in t for m in _POSITIVE_MARKERS):
        return "positive"
    return "question"
