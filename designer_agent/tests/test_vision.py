"""Тесты CV-модуля (vision.py) на синтетическом видео."""
import os

import cv2
import numpy as np
import pytest

from app.services import vision

_TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".tmp")


def _make_video(name="synthetic.avi", n_frames=90, size=(320, 240), fps=30.0) -> str:
    os.makedirs(_TMP, exist_ok=True)
    path = os.path.join(_TMP, name)
    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), fps, size)
    assert writer.isOpened(), "VideoWriter не открылся (проблема кодека)"
    half = n_frames // 2
    for i in range(n_frames):
        frame = np.full((size[1], size[0], 3), 255, np.uint8)
        if i < half:
            cv2.rectangle(frame, (20, 20), (120, 120), (40, 40, 40), -1)
        else:
            cv2.rectangle(frame, (200, 20), (300, 120), (40, 40, 40), -1)
        writer.write(frame)
    writer.release()
    return path


def test_reads_video_and_metadata():
    path = _make_video()
    detections = vision.analyze_frames(path, sample_every=30)
    assert len(detections) > 0
    first = detections[0]
    assert first["width"] == 320
    assert first["height"] == 240
    assert first["timestamp_ms"] == 0
    assert "faces" in first
    assert "zones_of_interest" in first


def test_scene_change_detected():
    path = _make_video()
    detections = vision.analyze_frames(path, sample_every=30)
    assert any(d["scene_change"] for d in detections)


def test_zones_of_interest_found():
    path = _make_video()
    detections = vision.analyze_frames(path, sample_every=30)
    assert any(d["zones_of_interest"] for d in detections)


def test_invalid_video_raises():
    with pytest.raises(ValueError):
        vision.analyze_frames("nonexistent.avi")
