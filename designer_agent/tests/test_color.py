"""Тесты AI Color Matching (color.py)."""
import os

import cv2
import numpy as np

from app.services import color

_TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".tmp")


def _make_video(name="color.avi", size=(160, 120)):
    os.makedirs(_TMP, exist_ok=True)
    path = os.path.join(_TMP, name)
    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), 30.0, size)
    assert writer.isOpened()
    for _ in range(10):
        frame = np.full((size[1], size[0], 3), 255, np.uint8)
        cv2.rectangle(frame, (20, 20), (60, 60), (0, 0, 255), -1)  # красный квадрат
        writer.write(frame)
    writer.release()
    return path


def test_contrast_color():
    assert color.contrast_color("#ffffff") == "#000000"
    assert color.contrast_color("#000000") == "#ffffff"


def test_dominant_colors_sorted_by_frequency():
    img = np.full((100, 100, 3), (0, 0, 255), np.uint8)  # красный (BGR)
    img[80:, :, :] = (255, 255, 255)  # нижние 20 строк — белый
    palette = color.dominant_colors(img, k=2)
    assert palette[0] == "#ff0000"  # красный — самый частый


def test_match_palette():
    path = _make_video()
    result = color.match_palette(path)
    assert len(result["palette"]) >= 1
    assert result["background"] is not None
    assert result["text_color"] in ("#000000", "#ffffff")
