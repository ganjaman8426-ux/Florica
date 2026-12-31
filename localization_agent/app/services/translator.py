"""Словарный перевод с сохранением форматирования."""
import re

from app.services import glossary


def _replace_ci(text: str, old: str, new: str) -> str:
    return re.sub(re.escape(old), new, text, flags=re.IGNORECASE)


def translate(text: str, target_lang: str, source_lang: str = "ru") -> str:
    """Переводит известные термины (длинные фразы — первыми)."""
    result = text
    ordered = sorted(glossary.terms(), key=lambda t: -len(t.get(source_lang, "")))
    for term in ordered:
        src = term.get(source_lang)
        tgt = term.get(target_lang)
        if src and tgt:
            result = _replace_ci(result, src, tgt)
    return result


def translate_dict(entries: dict[str, str], target_lang: str, source_lang: str = "ru") -> dict[str, str]:
    return {k: translate(v, target_lang, source_lang) for k, v in entries.items()}


def unknown_words(text: str, source_lang: str = "ru") -> list[str]:
    """Слова, которых нет в глоссарии (для проверки лингвистом)."""
    words = set(re.findall(r"[A-Za-zА-Яа-яЁёÇçŞşİıĞğ]+", (text or "").lower()))
    known = {t.get(source_lang, "").lower() for t in glossary.terms()}
    return sorted(w for w in words if w and w not in known)
