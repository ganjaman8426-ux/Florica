"""Pydantic-модели агента локализации."""
from typing import Optional

from pydantic import BaseModel, Field


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1)
    target_lang: str = "ro"
    source_lang: str = "ru"


class TranslateResult(BaseModel):
    translated: str
    target_lang: str
    source_lang: str
    unknown_words: list[str]


class DictRequest(BaseModel):
    entries: dict[str, str]
    target_lang: str = "ro"
    source_lang: str = "ru"


class QaRequest(BaseModel):
    source: str
    target: str
    max_len: Optional[int] = None


class QaResult(BaseModel):
    issues: list[dict]
    ok: bool
