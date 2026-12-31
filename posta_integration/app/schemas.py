"""Pydantic-модели интеграции Poșta Moldovei."""
from pydantic import BaseModel, Field


class ShipmentCreate(BaseModel):
    tenant_id: str = Field(..., min_length=1)
    order_id: str = Field(..., min_length=1)
    recipient_name: str = Field(..., min_length=1)
    recipient_address: str = Field(..., min_length=1)
    weight_kg: float = Field(..., gt=0)
    distance_km: float = Field(..., ge=0)
    temperature_required: bool = False
    fragile: bool = False


class ShipmentOut(BaseModel):
    id: str
    tenant_id: str
    order_id: str
    tracking_number: str
    recipient_name: str
    cost_mdl: float
    status: str
    temperature_required: bool
    fragile: bool


class StatusUpdate(BaseModel):
    status: str


class PricingRequest(BaseModel):
    weight_kg: float = Field(..., gt=0)
    distance_km: float = Field(..., ge=0)
    temperature_required: bool = False
    fragile: bool = False
