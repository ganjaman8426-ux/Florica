"""Pydantic-модели финансового менеджера."""
from typing import Optional

from pydantic import BaseModel, Field


class FinancialEvent(BaseModel):
    event_id: str = ""
    event_type: str = "order.delivered"
    order_id: str = Field(..., min_length=1)
    currency: str = "MDL"
    gross_amount: float = Field(..., gt=0)
    gateway_fee: float = 0
    net_amount: Optional[float] = None
    participants: dict = Field(default_factory=dict)


class SplitResult(BaseModel):
    status: str  # MATCHED | MISMATCH | PENDING | DISPUTE
    order_id: str
    idempotency_key: str
    distribution_base: float
    splits: dict
    reconciliation_notes: str
    requires_human_approval: bool


class ReconcileRequest(BaseModel):
    order_amount: float
    gateway_amount: float
    payout_amount: Optional[float] = None
    dispute: bool = False
