"""Цветокоррекция и стилизация: AI Color Matching (OpenCV).

Реализовано (эвристический baseline без ML):
- доминирующие цвета кадра через KMeans (отсортированы по частоте);
- определение фона (самый частый цвет);
- подбор контрастного цвета текста (чёрный/белый) для читаемости.

Для точного AI-матчинга замените на обученную модель, сохранив контракт
`match_palette(video_path) -> {palette, background, text_color}`.
"""
from typing import Optional

import cv2
import numpy as np


def _read_frame(video_path: str, frame_index: int = 0) -> np.ndarray:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Не удалось открыть видео: {video_path}")
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        raise ValueError("Не удалось прочитать кадр видео")
    return frame


def dominant_colors(frame: np.ndarray, k: int = 5) -> list[str]:
    """Доминирующие цвета кадра (KMeans), отсортированы по частоте (#RRGGBB)."""
    pixels = frame.reshape(-1, 3).astype(np.float32)
    step = max(1, len(pixels) // 5000)
    pixels = pixels[::step]
    k = min(k, len(pixels))
    if k == 0:
        return []

    _, labels, centers = cv2.kmeans(
        pixels, k, None,
        (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0),
        3, cv2.KMEANS_PP_CENTERS,
    )
    counts = np.bincount(labels.flatten(), minlength=k)
    order = np.argsort(-counts)
    centers = centers.astype(int)

    colors: list[str] = []
    for i in order:
        b, g, r = centers[i]
        colors.append("#{:02x}{:02x}{:02x}".format(int(r), int(g), int(b)))
    return colors


def _luminance(hex_color: str) -> float:
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def contrast_color(hex_color: str) -> str:
    """Контрастный цвет текста (чёрный/белый) для заданного фона."""
    return "#000000" if _luminance(hex_color) > 0.5 else "#ffffff"


def match_palette(
    video_path: str, elements: Optional[list[str]] = None, k: int = 5
) -> dict:
    """Анализирует видео и возвращает палитру + рекомендации для наложения."""
    frame = _read_frame(video_path)
    palette = dominant_colors(frame, k)
    if not palette:
        return {"palette": [], "background": None, "text_color": "#ffffff"}
    background = palette[0]  # самый частый цвет — фон
    return {
        "palette": palette,
        "background": background,
        "text_color": contrast_color(background),
    }
