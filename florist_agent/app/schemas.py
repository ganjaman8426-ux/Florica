"""Pydantic-модели агента по работе с флористами."""
from pydantic import BaseModel, Field


class FloristCreate(BaseModel):
    florist_id: str = Field(..., min_length=1)
    full_name: str = Field(..., min_length=1)
    tier: str = "reserve"
    sla_rating: float = Field(0, ge=0, le=5)
    verified: bool = False
    payout_details_ref: str = ""


class FloristOut(FloristCreate):
    id: int


class AssignmentCreate(BaseModel):
    order_id: str = Field(..., min_length=1)
    florist_id: str = ""
    segment: str = "B2C_RETAIL"
    status: str = "NEW"
    qc_status: str = "pending"
    cold_chain_required: bool = True
    content_approved: bool = False


class AssignmentOut(AssignmentCreate):
    id: int


class PayoutRequest(BaseModel):
    order_total_mdl: float = Field(..., gt=0)


class EscrowRequest(BaseModel):
    qc_passed: bool = False
    delivery_confirmed: bool = False


class TransitionRequest(BaseModel):
    from_state: str
    to_state: str


class DeadlineRequest(BaseModel):
    urgent: bool = False


class StatusUpdate(BaseModel):
    status: str


class QcRequest(BaseModel):
    photo_urls: list[str] = Field(default_factory=list)
