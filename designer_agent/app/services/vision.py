"""Модуль компьютерного зрения (OpenCV): анализ видеокадров.

Реализовано (эвристический baseline без ML):
- чтение видео и метаданные (fps, размер, число кадров);
- детекция лиц (Haar-каскад, если он есть в сборке OpenCV);
- детекция смены сцен (корреляция гистограмм);
- поиск зон интереса (Canny-края + контуры) для позиционирования графики.

Для продакшена замените детекцию на YOLO/Detectron, сохранив выходной контракт.
"""
import cv2
import numpy as np


def _face_cascade():
    """Возвращает Haar-каскад для лиц, если он доступен в сборке OpenCV."""
    try:
        path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        return cv2.CascadeClassifier(path)
    except Exception:  # noqa: BLE001 — каскад может отсутствовать
        return None


def _zones_of_interest(gray: np.ndarray, min_area: int = 5000, top_k: int = 5) -> list[dict]:
    """Находит зоны интереса (регионы с выраженными контурами)."""
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
    edges = cv2.dilate(edges, kernel, iterations=2)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    zones: list[dict] = []
    for c in contours:
        area = float(cv2.contourArea(c))
        if area < min_area:
            continue
        x, y, w, h = cv2.boundingRect(c)
        zones.append({"bbox": [int(x), int(y), int(w), int(h)], "area": area})
    zones.sort(key=lambda z: z["area"], reverse=True)
    return zones[:top_k]


def analyze_frames(video_path: str, sample_every: int = 30) -> list[dict]:
    """Читает видео и возвращает детекции по сэмплированным кадрам.

    Каждый элемент списка:
      {frame_index, timestamp_ms, faces, scene_change,
       zones_of_interest, width, height}
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Не удалось открыть видео: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    cascade = _face_cascade()
    detections: list[dict] = []
    prev_gray = None
    idx = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % sample_every != 0:
            idx += 1
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        timestamp_ms = int(idx / fps * 1000)

        faces: list[dict] = []
        if cascade is not None:
            found = cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
            faces = [{"bbox": [int(x), int(y), int(w), int(h)]} for (x, y, w, h) in found]

        # Смена сцены: покадровая разность (учитывает пространственные изменения,
        # в отличие от гистограммы, которая «не видит» перемещение объектов).
        scene_change = False
        if prev_gray is not None:
            mean_diff = float(cv2.absdiff(prev_gray, gray).mean())
            scene_change = mean_diff > 15.0
        prev_gray = gray

        detections.append(
            {
                "frame_index": idx,
                "timestamp_ms": timestamp_ms,
                "faces": faces,
                "scene_change": scene_change,
                "zones_of_interest": _zones_of_interest(gray),
                "width": width,
                "height": height,
            }
        )
        idx += 1

    cap.release()
    return detections
