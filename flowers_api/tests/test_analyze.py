"""Тесты OpenCV-логики (/analyze).

Эти тесты задают КОНТРАКТ обработки изображения: на чистой синтетике метод
контуров должен считать объекты верно, а рамки и confidence — иметь корректную
форму. При переходе на ML-модель (YOLO/Detectron/SAM) модель обязана пройти
те же проверки — тогда замена будет безопасной.
"""
import base64

import cv2
import numpy as np
import pytest

from app.services import analyze as analyze_svc


# ------------------------------ decode_image ------------------------------

def test_decode_image_rejects_invalid_base64():
    with pytest.raises(ValueError):
        analyze_svc.decode_image("!!!not-base64!!!")


def test_decode_image_rejects_non_image_base64():
    # "aGk=" — корректный base64 ("hi"), но это не изображение
    with pytest.raises(ValueError):
        analyze_svc.decode_image("aGk=")


def test_decode_image_roundtrip():
    img = np.full((20, 20, 3), 200, np.uint8)
    ok, buf = cv2.imencode(".png", img)
    assert ok
    encoded = base64.b64encode(buf.tobytes()).decode()
    decoded = analyze_svc.decode_image(encoded)
    assert decoded.shape == img.shape


# ------------------------------ подсчёт элементов ------------------------------

def _synthetic_blooms(count=5, size=400, radius=25):
    """Белое поле с `count` тёмными кругами-«цветками»."""
    img = np.full((size, size, 3), 255, np.uint8)
    for i in range(count):
        cx = 80 + (i % 4) * 70
        cy = 80 + (i // 4) * 120
        cv2.circle(img, (cx, cy), radius, (40, 40, 40), -1)
    return img


def test_counts_distinct_blooms():
    img = _synthetic_blooms(count=5)
    result = analyze_svc.analyze(img)
    assert result["flower_count"] == 5


def test_detections_have_valid_fields():
    img = _synthetic_blooms(count=3)
    result = analyze_svc.analyze(img)
    assert result["flower_count"] == 3
    for d in result["detections"]:
        assert d["label"] == "bloom"
        assert 0.0 <= d["confidence"] <= 1.0
        x, y, w, h = d["bbox"]
        assert w > 0 and h > 0


def test_min_area_filters_small_noise():
    img = np.full((200, 200, 3), 255, np.uint8)
    cv2.circle(img, (60, 100), 8, (40, 40, 40), -1)     # ~201 px² — шум
    cv2.circle(img, (150, 100), 40, (40, 40, 40), -1)   # ~5027 px²
    result = analyze_svc.analyze(img, min_area=1000)
    assert result["flower_count"] == 1


def test_dominant_colors_present():
    img = _synthetic_blooms(count=3)
    result = analyze_svc.analyze(img)
    assert len(result["dominant_colors"]) >= 1
    for c in result["dominant_colors"]:
        assert c.startswith("#") and len(c) == 7
