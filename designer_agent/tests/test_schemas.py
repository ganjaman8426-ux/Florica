"""Тесты Pydantic-валидации схем агента-дизайнера."""
import pytest
from pydantic import ValidationError

from app import schemas


def test_overlay_operation_requires_content():
    with pytest.raises(ValidationError):
        schemas.OverlayOperation(type="watermark", content="")


def test_overlay_operation_rejects_negative_start():
    with pytest.raises(ValidationError):
        schemas.OverlayOperation(type="caption", content="Текст", start_ms=-1)


def test_task_request_requires_operations():
    with pytest.raises(ValidationError):
        schemas.TaskRequest(source="s3://video.mp4", operations=[])


def test_task_request_defaults():
    req = schemas.TaskRequest(
        source="s3://video.mp4",
        operations=[{"type": "logo", "content": "florica.png"}],
    )
    assert req.output.resolution == "1080p"
    assert req.output.hardware_acceleration is False
    assert req.notify_email is None
