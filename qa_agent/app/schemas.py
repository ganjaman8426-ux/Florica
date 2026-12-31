"""Pydantic-модели QA-агента."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class QAStage(str, Enum):
    SUPPLY_INBOUND = "supply_inbound"
    QC_PHOTO = "qc_photo"
    DELIVERY_INSTALL = "delivery_install"
    BRAND_CHECK = "brand_check"
    CLAIM_REVIEW = "claim_review"


class DefectSeverity(str, Enum):
    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"


class ChecklistItem(BaseModel):
    name: str
    passed: bool
    severity: DefectSeverity = DefectSeverity.MINOR
    description: str = ""


class QACheckRequest(BaseModel):
    order_id: str
    stage: QAStage
    checklist: list[ChecklistItem] = Field(default_factory=list)
    anti_bypass: bool = False
    delivery_confirmed: bool = False


class QAVerdict(BaseModel):
    order_id: str
    stage: str
    verdict: str  # approved | rework | rejected | escalated
    quality_score: float
    escrow_gate_passed: bool
    content_approved: bool
    defects: list[dict] = Field(default_factory=list)
    anti_bypass_alert: bool
    escalation_target: Optional[str] = None
