"""Адаптация видеоконтента под TikTok и Telegram."""
import re

from app import config

_TIKTOK_BASE_TAGS = ["fyp", "viral", "trend", "цветы", "букеты", "florica"]


def adapt_tiktok(title: str, theme: str = "") -> dict:
    """TikTok: хук (первые 3 секунды), хэштеги, звук, субтитры, формат 9:16."""
    hook = f"Стоп! {title[:60]} — первые 3 секунды решают всё"
    words = re.findall(r"[A-Za-zА-Яа-яЁё0-9]+", (title + " " + theme).lower())
    hashtags = ["#" + t for t in _TIKTOK_BASE_TAGS]
    hashtags += ["#" + w for w in words if w not in _TIKTOK_BASE_TAGS and w != "florica"]
    return {
        "hook": hook,
        "hashtags": hashtags[:10],
        "sound": "трендовый звук из TikTok Sounds",
        "subtitles": "крупные субтитры, ключевая фраза — в первые 3 секунды",
        "format": "вертикальный 9:16 (1080×1920)",
    }


def adapt_telegram(title: str, description: str = "") -> dict:
    """Telegram: текст-сопроводитель, форматирование, CTA, ссылка, опрос."""
    caption = f"**{title}**\n\n{description}\n\n{config.CTA}"
    return {
        "caption": caption,
        "cta": config.CTA,
        "poll": "Понравился ролик? 👍 / 👎",
        "links": [config.CHANNEL],
    }
