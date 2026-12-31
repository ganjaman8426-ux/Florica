"""Метаданные и SEO: заголовки, описания, теги, таймкоды."""
import re

from app import config

_TIMECODE_RE = re.compile(r"(\d{1,2}):(\d{2})(?:\s*[-–]\s*([^\n]+))?")


def _parse_timecodes(script: str) -> list[dict]:
    """Извлекает таймкоды вида «MM:SS — подпись» из сценария."""
    result = []
    for m in _TIMECODE_RE.finditer(script or ""):
        minutes, seconds = int(m.group(1)), int(m.group(2))
        result.append(
            {
                "time_ms": (minutes * 60 + seconds) * 1000,
                "label": (m.group(3) or "").strip(),
            }
        )
    return result


def generate(title: str, item_type: str, script: str, project_name: str = "") -> dict:
    """Генерирует SEO-метаданные по шаблону."""
    project = project_name or "Видеопроект"
    title_seo = config.SEO_TITLE_TEMPLATE.format(title=title, project=project)

    body = script or ""
    description = body[:160] + ("…" if len(body) > 160 else "")
    if description:
        description += f" | {config.SEO_CTA}"

    words = re.findall(r"[A-Za-zА-Яа-яЁё0-9]+", title.lower())
    tags = sorted(set(words) | {item_type, project.lower()})
    return {
        "title_seo": title_seo,
        "description": description,
        "tags": tags,
        "timecodes": _parse_timecodes(script),
    }
