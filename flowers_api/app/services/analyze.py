"""Обработка изображений через OpenCV.

Реализована базовая, но рабочая логика: детекция контуров и подсчёт элементов
(цветков). Алгоритм:
  1. перевод в градации серого + гауссово размытие;
  2. бинаризация порогом Оцу;
  3. морфологические open/close для очистки от шума;
  4. findContours (RETR_EXTERNAL);
  5. фильтрация контуров по площади и округлости;
  6. подсчёт и рамки (bbox).

Это эвристический baseline без обучения. Для продакшена замените детекцию
на ML-модель (YOLO / Detectron / SAM), сохранив тот же выходной контракт.
"""
import base64
import binascii
import math
from typing import Optional

import cv2
import numpy as np


def decode_image(image_base64: str) -> np.ndarray:
    """Декодирует base64 в BGR-изображение (numpy)."""
    try:
        raw = base64.b64decode(image_base64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Некорректный base64: " + str(exc)) from exc
    arr = np.frombuffer(raw, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Не удалось декодировать изображение (ожидается JPEG/PNG).")
    return image


def _preprocess(image: np.ndarray) -> np.ndarray:
    """Возвращает бинарную маску для поиска контуров."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=3)
    return thresh


def _circularity(contour: np.ndarray) -> float:
    """Округлость контура 4π·area/perimeter² (1.0 — идеальный круг)."""
    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, True)
    if perimeter <= 0:
        return 0.0
    value = 4.0 * math.pi * area / (perimeter * perimeter)
    return min(1.0, max(0.0, value))


def detect_blooms(
    image: np.ndarray,
    min_area: int = 800,
    max_area: Optional[int] = None,
    min_circularity: float = 0.2,
) -> list[dict]:
    """Детекция элементов по контурам, возвращает список рамок."""
    thresh = _preprocess(image)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detections: list[dict] = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < min_area:
            continue
        if max_area is not None and area > max_area:
            continue
        circ = _circularity(contour)
        if circ < min_circularity:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        detections.append(
            {
                "bbox": [float(x), float(y), float(w), float(h)],
                "label": "bloom",
                "confidence": round(circ, 3),
            }
        )

    # стабильный порядок: сначала более «уверенные»
    detections.sort(key=lambda d: d["confidence"], reverse=True)
    return detections


def _dominant_colors(image: np.ndarray, k: int = 5) -> list[str]:
    """Возвращает k доминирующих цветов в HEX (#RRGGBB) через KMeans."""
    pixels = image.reshape(-1, 3).astype(np.float32)
    step = max(1, len(pixels) // 5000)  # прореживание для скорости
    pixels = pixels[::step]
    k = min(k, len(pixels))
    if k == 0:
        return []
    _, _, centers = cv2.kmeans(
        pixels,
        k,
        None,
        (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0),
        3,
        cv2.KMEANS_PP_CENTERS,
    )
    centers = centers.astype(int)
    # центры хранятся в BGR -> переводим в #RRGGBB
    return ["#{:02x}{:02x}{:02x}".format(int(r), int(g), int(b)) for b, g, r in centers]


def analyze(
    image: np.ndarray,
    min_area: int = 800,
    max_area: Optional[int] = None,
    min_circularity: float = 0.2,
) -> dict:
    """Основная точка входа: контуры + палитра + размеры.

    Возвращает словарь, совместимый с AnalyzeResult.
    """
    height, width = image.shape[:2]
    colors = _dominant_colors(image)
    detections = detect_blooms(image, min_area, max_area, min_circularity)

    return {
        "flower_count": len(detections),
        "detections": detections,
        "dominant_colors": colors,
        "width": width,
        "height": height,
    }
