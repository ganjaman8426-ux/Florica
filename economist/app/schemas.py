"""Pydantic-модели агента-экономиста."""
from typing import Optional

from pydantic import BaseModel, Field


class ProjectRequest(BaseModel):
    initial_investment: float = Field(..., gt=0, description="Стартовые вложения.")
    cash_flows: list[float] = Field(..., min_length=1, description="Годовые чистые потоки (год 1..N).")
    discount_rate: float = Field(0.1, gt=0, lt=1, description="Ставка дисконтирования (доля).")


class ProjectMetrics(BaseModel):
    npv: float
    irr: float  # %
    dpp: Optional[float]  # лет
    roi: float  # %


class ScenarioMetrics(BaseModel):
    optimistic: ProjectMetrics
    base: ProjectMetrics
    pessimistic: ProjectMetrics


class GrantRequest(BaseModel):
    grant_amount: float = Field(..., gt=0)
    tax_revenue: float = Field(0, ge=0)
    direct_jobs: int = Field(0, ge=0)
    indirect_jobs: int = Field(0, ge=0)


class GrantEfficiency(BaseModel):
    budget_multiplier: float
    jobs_multiplier: float
    checklist: list[str]


class RiskRequest(BaseModel):
    inflation_rate: float = Field(0, ge=0, description="Инфляция, %.")
    currency_risk: bool = False
    regulatory_risk: bool = False


class RiskOut(BaseModel):
    risks: list[dict]
    hedging: list[str]
