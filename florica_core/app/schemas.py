"""Pydantic-модели REST API."""
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=3)
    phone: str = Field(..., min_length=5)
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=1)
    role_name: str = "client_b2c"


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    token: str
    role: str


class ContractorCreate(BaseModel):
    category: str
    company_name: str = ""
    bio: str = ""


class ContractorOut(BaseModel):
    id: str
    category: str
    company_name: str | None
    rating: float
    is_approved: bool


class OrderCreate(BaseModel):
    order_type: str
    total_amount_bani: int = Field(..., gt=0, description="Сумма в банях (минимальные единицы MDL).")
    delivery_address: str = ""
    contractor_id: str | None = None


class OrderOut(BaseModel):
    id: str
    order_type: str
    status: str
    total_amount_bani: int
    currency: str


class WebhookRequest(BaseModel):
    signature: str
    payload: dict
