"""Pydantic-модели агента географ/логист."""
from typing import Optional

from pydantic import BaseModel, Field


class Point(BaseModel):
    lat: float
    lng: float


class DistanceResult(BaseModel):
    distance_km: float


class ZoneResult(BaseModel):
    zone_id: str
    distance_km: float


class Destination(BaseModel):
    raw_address: str = ""
    lat: Optional[float] = None
    lng: Optional[float] = None
    landmark_note: Optional[str] = None


class Candidate(BaseModel):
    contractor_id: str
    category: str = ""
    tier: str = "core"  # core | reserve
    service_radius_km: float = 30
    base_lat: float
    base_lng: float
    sla_rating: float = Field(0, ge=0, le=5)
    available_slots: list[str] = Field(default_factory=list)
    callout_fee_mdl: float = 0
    history_score: float = Field(0, ge=0, le=1)


class OrderRequest(BaseModel):
    order_id: str
    segment: str = "B2C_RETAIL"
    destination: Destination
    source_preference: str = "auto"
    candidates: list[Candidate] = Field(default_factory=list)


class Zone(BaseModel):
    zone_id: str
    normalized_address: str = ""
    lat: Optional[float] = None
    lng: Optional[float] = None


class Assignment(BaseModel):
    contractor_id: Optional[str] = None
    tier: Optional[str] = None
    source_hub: str = "local_stock"
    eta_minutes: Optional[float] = None
    distance_km: Optional[float] = None
    delivery_surcharge_mdl: float = 0


class MatchResult(BaseModel):
    order_id: str
    status: str  # ASSIGNED | NEEDS_CLARIFICATION | ESCALATED
    zone: Optional[Zone] = None
    assignment: Optional[Assignment] = None
    warnings: list[str] = Field(default_factory=list)
    reasoning: str = ""
