"""Pydantic-модели оркестратора."""
from datetime import datetime
from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class AgentId(str, Enum):
    B2B = "b2b_agent"
    PROCUREMENT = "procurement_agent"
    LOGISTICS = "logistics_geo_agent"
    FLORIST = "florist_agent"
    PR_SMM = "pr_smm_agent"
    UI_UX = "ui_ux_agent"
    QA = "qa_agent"
    FINANCIAL = "financial_agent"
    ESCROW = "escrow_service"
    COORDINATOR = "human_coordinator"


class EscrowSplit(BaseModel):
    order_total_mdl: float = Field(gt=0)
    florist_ratio: float = 0.38
    supplier_ratio: float = 0.30
    logistics_ratio: float = 0.18
    driver_ratio: float = 0.08
    cold_chain_ratio: float = 0.10
    platform_ratio: float = 0.14
    escrow_status: Literal["held", "ready_to_release", "released", "disputed"] = "held"

    @model_validator(mode="after")
    def validate_split_sum(self):
        main = round(
            self.florist_ratio + self.supplier_ratio + self.logistics_ratio + self.platform_ratio, 4
        )
        if main != 1.0:
            raise ValueError("Сумма основных долей должна быть строго 1.0")
        if round(self.driver_ratio + self.cold_chain_ratio, 4) != round(self.logistics_ratio, 4):
            raise ValueError("driver_ratio + cold_chain_ratio должны равняться logistics_ratio (0.18)")
        return self


class AgentCommand(BaseModel):
    target_agent: AgentId
    command: str
    sla_deadline_at: Optional[datetime] = None
    priority: Literal["low", "normal", "high", "urgent"] = "normal"
    payload: dict = Field(default_factory=dict)


class OrchestratorDecision(BaseModel):
    correlation_id: str
    order_id: Optional[str] = None
    next_state: str
    commands: list[AgentCommand] = Field(default_factory=list)
    escrow_gate_passed: bool = False
    escalation_required: bool = False
    escalation_reason: Optional[str] = None
    coordinator: Optional[str] = None
    warnings: list[str] = Field(default_factory=list)


class DecideRequest(BaseModel):
    correlation_id: str
    order_id: Optional[str] = None
    event_type: str
    payload: dict = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
