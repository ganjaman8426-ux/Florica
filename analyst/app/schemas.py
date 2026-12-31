"""Pydantic-модели агента-аналитика."""
from datetime import datetime

from pydantic import BaseModel, Field


class MetricCreate(BaseModel):
    platform: str = Field(..., min_length=1)
    content_title: str = Field(..., min_length=1)
    theme: str = ""
    published_at: datetime
    views: int = Field(0, ge=0)
    reach: int = Field(0, ge=0)
    likes: int = Field(0, ge=0)
    comments: int = Field(0, ge=0)
    shares: int = Field(0, ge=0)
    saves: int = Field(0, ge=0)
    clicks: int = Field(0, ge=0)


class MetricOut(MetricCreate):
    id: int
    er: float
    ctr: float


class Classified(BaseModel):
    top: list[dict]
    worst: list[dict]


class Report(BaseModel):
    aggregate: dict
    classification: Classified
    recommendations: list[str]
