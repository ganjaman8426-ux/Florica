"""Pydantic-модели агента-дизайнера."""
from typing import Literal, Optional

from pydantic import BaseModel, Field


class OverlayOperation(BaseModel):
    """Один накладываемый дизайн-элемент."""
    type: Literal["watermark", "caption", "logo", "plate", "ui"] = Field(
        ..., description="Тип элемента."
    )
    content: str = Field(..., min_length=1, description="Текст / путь к логотипу / данные.")
    position: str = Field("bottom-right", description="Позиция: top-left, center, …")
    start_ms: int = Field(0, ge=0, description="Таймкод начала (мс).")
    end_ms: Optional[int] = Field(None, ge=0, description="Таймкод конца (None = до конца).")
    color_match: bool = Field(True, description="Включить AI Color Matching.")


class OutputSettings(BaseModel):
    resolution: str = Field("1080p", description="720p | 1080p | 4k | 8k")
    format: str = Field("mp4")
    hardware_acceleration: bool = Field(False, description="Аппаратное ускорение рендеринга.")


class TaskRequest(BaseModel):
    source: str = Field(..., min_length=1, description="URL/путь к исходному видео.")
    operations: list[OverlayOperation] = Field(..., min_length=1)
    output: OutputSettings = Field(default_factory=OutputSettings)
    notify_email: Optional[str] = Field(None, description="Email для уведомлений.")


class TaskResponse(BaseModel):
    task_id: str
    status: str = "pending"


class TaskStatus(BaseModel):
    task_id: str
    status: str  # pending | processing | done | failed
    progress: float = 0.0
    result_url: Optional[str] = None
    error: Optional[str] = None
