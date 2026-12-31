"""Pydantic-модели агента по закупкам."""
from typing import Optional

from pydantic import BaseModel, Field


class SupplierCreate(BaseModel):
    name: str = Field(..., min_length=1)
    email: str = ""
    category: str = "flowers"
    sla_rating: float = Field(0, ge=0, le=5)


class SupplierOut(SupplierCreate):
    id: int
    verified: bool


class QuoteCreate(BaseModel):
    supplier_id: int
    item_name: str = Field(..., min_length=1)
    category: str = "flowers"
    unit_price: float = Field(..., gt=0)
    currency: str = "MDL"
    moq: int = Field(0, ge=0)
    delivery_fee_mdl: float = 0
    valid_until: str = ""
    stem_length_cm: Optional[int] = None


class QuoteOut(BaseModel):
    id: int
    supplier_id: int
    item_name: str
    category: str
    unit_price_mdl: float
    moq: int
    delivery_fee_mdl: float
    valid_until: str
    stem_length_cm: Optional[int]


class QuoteItem(BaseModel):
    supplier_name: str
    item_name: str
    unit_price_mdl: float = Field(..., gt=0)
    delivery_fee_mdl: float = 0
    moq: int = 0


class CompareRequest(BaseModel):
    quotes: list[QuoteItem] = Field(..., min_length=1)
    quantity: int = Field(..., gt=0)


class BudgetRequest(BaseModel):
    supplier_cost: float = Field(..., gt=0)
    order_total: float = Field(..., gt=0)


class PriceChangeRequest(BaseModel):
    old_price: float = Field(..., ge=0)
    new_price: float = Field(..., ge=0)
