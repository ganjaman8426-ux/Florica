"""Pydantic-модели HR-агента."""
from pydantic import BaseModel, Field


class EvaluateRequest(BaseModel):
    role: str
    identity_verified: bool = False
    checklist: dict[str, bool] = Field(default_factory=dict)


class EvaluateResult(BaseModel):
    score: float
    passed: int
    total: int
    identity_verified: bool
    verdict: str  # approved | pending | rejected
    missing: list[str]
