"""Pydantic-модели агента комьюнити-менеджера."""
from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    platform: str = Field(..., min_length=1)
    author: str = ""
    text: str = Field(..., min_length=1)


class CommentOut(CommentCreate):
    id: int
    category: str
    status: str


class ReplyOut(BaseModel):
    category: str
    reply: str
    escalate: bool
