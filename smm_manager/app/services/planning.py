"""Контент-план: рекомендации по времени публикаций."""

_PEAK_SLOTS = {
    "tiktok": ["07:00", "12:00", "19:00", "21:00"],
    "telegram": ["08:00", "13:00", "18:00", "21:00"],
}


def recommended_slots(platform: str) -> list[str]:
    """Пиковая активность аудитории по площадкам."""
    return _PEAK_SLOTS.get(platform.lower(), [])
