"""Pydantic-модели B2B Account-менеджера."""
from pydantic import BaseModel, Field


class ClientCreate(BaseModel):
    legal_name: str = Field(..., min_length=1)
    contact_person: str = ""
    address: str = ""
    category: str = "hotel"
    contract_status: str = "active"
    payment_form: str = "invoice"
    credit_limit: float = Field(0, ge=0)


class ClientOut(ClientCreate):
    id: int


class OrderCreate(BaseModel):
    client_id: int
    order_type: str = "one_off"
    amount: float = Field(..., gt=0)
    status: str = "new"


class OrderOut(OrderCreate):
    id: int


class ComplaintCreate(BaseModel):
    client_id: int
    description: str = Field(..., min_length=1)


class ComplaintOut(ComplaintCreate):
    id: int
    status: str
    compensation: float


class AccountAnalyticsRequest(BaseModel):
    amounts: list[float] = Field(default_factory=list)
    days: int = Field(30, gt=0)


class NpsRequest(BaseModel):
    scores: list[int] = Field(default_factory=list)


class CsatRequest(BaseModel):
    scores: list[int] = Field(default_factory=list)
