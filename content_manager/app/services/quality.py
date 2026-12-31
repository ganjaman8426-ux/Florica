"""Контроль качества (SLA): проверка видео по ТЗ."""
from app import config


def check(duration_ms: int | None, resolution: str | None, video: dict) -> dict:
    """Проверяет видео на соответствие ТЗ. Возвращает {passed, checks, notes}."""
    checks: list[dict] = []

    if duration_ms is not None:
        actual = video.get("duration_ms", 0)
        ok = abs(actual - duration_ms) <= config.QC_DURATION_TOLERANCE_MS
        checks.append({"name": "duration", "passed": ok, "detail": f"{actual} vs {duration_ms}"})

    if resolution:
        actual = video.get("resolution", "")
        ok = actual == resolution
        checks.append({"name": "resolution", "passed": ok, "detail": f"{actual} vs {resolution}"})

    checks.append(
        {"name": "captions", "passed": bool(video.get("has_captions", True)), "detail": "титры присутствуют"}
    )
    checks.append(
        {"name": "logo", "passed": bool(video.get("has_logo", True)), "detail": "логотип присутствует"}
    )

    passed = all(c["passed"] for c in checks)
    notes = "Соответствует ТЗ" if passed else "Найдены несоответствия"
    return {"passed": passed, "checks": checks, "notes": notes}
