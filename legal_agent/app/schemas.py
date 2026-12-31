"""Pydantic-модели агента-юриста."""
from pydantic import BaseModel, Field


class Finding(BaseModel):
    fragment: str
    risk_type: str
    level: str  # critical | high | medium | low
    explanation: str


class RiskReport(BaseModel):
    verdict: str  # green | yellow | red
    findings: list[Finding]
    recommendations: list[str]
    missing_data: list[str]
    disclaimer: str


class ContractRequest(BaseModel):
    text: str = Field(..., min_length=1)
    jurisdiction: str = ""
    role: str = ""


class AssetItem(BaseModel):
    name: str
    type: str = ""
    source: str = ""  # original | stock | cc | fair_use | unknown


class CopyrightRequest(BaseModel):
    assets: list[AssetItem] = Field(..., min_length=1)
    ai_generated: bool = False


class ComplianceRequest(BaseModel):
    content: str = Field(..., min_length=1)
    platform: str = ""
    commercial: bool = False
    jurisdiction: str = ""
