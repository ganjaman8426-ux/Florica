"""Диспетчеризация задач агенту-дизайнеру (видео)."""


def build_designer_task(
    source_url: str,
    title: str,
    resolution: str | None,
    logo_path: str = "assets/logos/florica.png",
) -> dict:
    """Формирует структурированную задачу в формате агента-дизайнера."""
    operations: list[dict] = []
    if title:
        operations.append(
            {
                "type": "caption",
                "content": title,
                "position": "bottom-left",
                "start_ms": 0,
                "color_match": True,
            }
        )
    operations.append(
        {
            "type": "logo",
            "content": logo_path,
            "position": "top-right",
            "start_ms": 0,
            "color_match": False,
        }
    )
    return {
        "source": source_url,
        "operations": operations,
        "output": {
            "resolution": resolution or "1080p",
            "format": "mp4",
            "hardware_acceleration": False,
        },
    }
