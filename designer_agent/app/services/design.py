"""Интегратор дизайн-элементов: FFmpeg-наложение графики.

Позиционирование: фиксированные позиции (top-left/center/…) либо «auto» —
тогда элемент ставится в центр зоны интереса (из детекций CV). Таймкоды
передаются через enable='between(t,start,end)'.

Требует установленный `ffmpeg` в PATH. Текстовые наложения (drawtext) для
кириллицы нуждаются в шрифте (fontfile=… с поддержкой Cyrillic).
"""
import subprocess
from typing import Optional

from app import config

MARGIN = 20
IMAGE_TYPES = {"logo", "watermark", "ui"}
TEXT_TYPES = {"caption", "plate"}


def position_expr(position: str, zone: Optional[dict]) -> tuple[str, str]:
    """Возвращает FFmpeg-выражения (x, y) для позиции элемента (overlay-фильтр).

    В выражениях используются main_w/main_h (размер видео) и
    overlay_w/overlay_h (размер накладываемого изображения).
    """
    if position == "auto" and zone:
        x, y, w, h = zone["bbox"]
        return (f"{x}+({w}-overlay_w)/2", f"{y}+({h}-overlay_h)/2")

    fixed = {
        "top-left": (f"{MARGIN}", f"{MARGIN}"),
        "top-right": (f"main_w-overlay_w-{MARGIN}", f"{MARGIN}"),
        "bottom-left": (f"{MARGIN}", f"main_h-overlay_h-{MARGIN}"),
        "bottom-right": (f"main_w-overlay_w-{MARGIN}", f"main_h-overlay_h-{MARGIN}"),
        "center": ("(main_w-overlay_w)/2", "(main_h-overlay_h)/2"),
    }
    return fixed.get(position, fixed["bottom-right"])


def build_overlay_plan(
    operations: list[dict], detections: list[dict], palette: Optional[dict] = None
) -> list[dict]:
    """Строит план наложения: позиция + таймкод + цвет (из палитры) для текста."""
    zones = detections[0]["zones_of_interest"] if detections else []
    plan: list[dict] = []
    for op in operations:
        zone = zones[0] if op.get("position") == "auto" and zones else None
        x, y = position_expr(op["position"], zone)
        item = {
            "type": op["type"],
            "content": op["content"],
            "x": x,
            "y": y,
            "start_ms": op.get("start_ms", 0),
            "end_ms": op.get("end_ms"),
        }
        if op["type"] in TEXT_TYPES:
            item["color"] = (
                palette.get("text_color")
                if (palette and op.get("color_match", True))
                else None
            )
        plan.append(item)
    return plan


def _enable(start_ms: int, end_ms: Optional[int]) -> str:
    start = start_ms / 1000.0
    end = end_ms / 1000.0 if end_ms is not None else "1e6"
    return f"between(t,{start},{end})"


def _fontfile(path: str) -> str:
    """Экранирует путь к шрифту для FFmpeg (слэши + двоеточие диска)."""
    return path.replace("\\", "/").replace(":", "\\:")


def build_ffmpeg_command(video_path: str, plan: list[dict], output_path: str) -> list[str]:
    """Собирает корректную команду ffmpeg (цепочка overlay/drawtext)."""
    cmd = ["ffmpeg", "-y", "-i", video_path]
    for op in plan:
        if op["type"] in IMAGE_TYPES:
            cmd += ["-i", op["content"]]

    filters: list[str] = []
    prev = "0:v"
    img_idx = 1
    node = 1
    for op in plan:
        enable = _enable(op["start_ms"], op["end_ms"])
        out_label = f"v{node}"
        if op["type"] in IMAGE_TYPES:
            filters.append(
                f"[{prev}][{img_idx}:v]overlay={op['x']}:{op['y']}:enable='{enable}'[{out_label}]"
            )
            img_idx += 1
        else:  # TEXT_TYPES
            text = op["content"].replace("'", "\\'")
            x = op["x"].replace("overlay_w", "text_w").replace("overlay_h", "text_h")
            y = op["y"].replace("overlay_w", "text_w").replace("overlay_h", "text_h")
            opts = [
                f"fontfile='{_fontfile(config.DRAWTEXT_FONT)}'",
                f"text='{text}'",
            ]
            if op.get("color"):
                opts.append(f"fontcolor={op['color']}")
            opts += [f"x={x}", f"y={y}", f"enable='{enable}'"]
            filters.append(f"[{prev}]drawtext={':'.join(opts)}[{out_label}]")
        prev = out_label
        node += 1

    if not filters:
        return ["ffmpeg", "-y", "-i", video_path, "-c", "copy", output_path]

    filter_complex = ";".join(filters)
    return cmd + [
        "-filter_complex", filter_complex,
        "-map", f"[{prev}]", "-map", "0:a?",
        "-c:a", "copy", output_path,
    ]


def overlay_elements(
    video_path: str,
    operations: list[dict],
    detections: list[dict],
    palette: Optional[dict] = None,
) -> str:
    """Накладывает элементы через ffmpeg (subprocess)."""
    plan = build_overlay_plan(operations, detections, palette)
    out = video_path.rsplit(".", 1)[0] + ".branded.mp4"
    subprocess.run(build_ffmpeg_command(video_path, plan, out), check=True)
    return out
