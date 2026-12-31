"""Pydantic-модели агента-контент-менеджера."""
from typing import Optional

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1)
    description: str = ""
    folder_path: str = ""


class ProjectOut(BaseModel):
    id: int
    name: str
    description: str
    folder_path: str
    status: str


class ContentItemCreate(BaseModel):
    title: str = Field(..., min_length=1)
    type: str = "episode"
    script: str = ""
    source_url: str = ""
    duration_ms: Optional[int] = Field(None, ge=0)
    resolution: Optional[str] = None


class ContentItemOut(BaseModel):
    id: int
    project_id: int
    title: str
    type: str
    script: str
    source_url: str
    duration_ms: Optional[int]
    resolution: Optional[str]
    title_seo: Optional[str]
    description: Optional[str]
    tags: list[str]
    timecodes: list[dict]
    status: str


class MetadataResult(BaseModel):
    title_seo: str
    description: str
    tags: list[str]
    timecodes: list[dict]


class VideoMeta(BaseModel):
    duration_ms: int = Field(..., ge=0)
    resolution: str = "1080p"
    has_logo: bool = True
    has_captions: bool = True


class QcCheck(BaseModel):
    name: str
    passed: bool
    detail: str


class QcResult(BaseModel):
    passed: bool
    checks: list[QcCheck]
    notes: str


class DispatchTask(BaseModel):
    source: str
    operations: list[dict]
    output: dict
