"""Pydantic-модели агента SMM-менеджера."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AdaptRequest(BaseModel):
    title: str = Field(..., min_length=1)
    description: str = ""
    theme: str = ""


class TikTokAdapt(BaseModel):
    hook: str
    hashtags: list[str]
    sound: str
    subtitles: str
    format: str


class TelegramAdapt(BaseModel):
    caption: str
    cta: str
    poll: str
    links: list[str]


class PostCreate(BaseModel):
    platform: str = Field(..., description="tiktok | telegram")
    title: str = Field(..., min_length=1)
    theme: str = ""
    caption: str = ""
    hashtags: list[str] = Field(default_factory=list)
    scheduled_at: Optional[datetime] = None


class PostOut(BaseModel):
    id: int
    platform: str
    title: str
    theme: str
    caption: str
    hashtags: list[str]
    scheduled_at: Optional[datetime]
    status: str


class ReplyOut(BaseModel):
    reply: str
