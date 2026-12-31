"""Pydantic-модели агента безопасности."""
from pydantic import BaseModel, Field


class VerifyRequest(BaseModel):
    documents: list[str] = Field(default_factory=list)
    is_legal_entity: bool = False


class FraudRequest(BaseModel):
    anti_bypass: bool = False
    price_leak: bool = False
    unverified_counterparty: bool = False
    missing_photo_before: bool = False
    missing_photo_after: bool = False
    suspicious_transaction: bool = False


class EscrowRequest(BaseModel):
    photo_before: bool = False
    photo_after: bool = False
    qc_passed: bool = False
    delivery_confirmed: bool = False


class ComplianceRequest(BaseModel):
    contract_text: str = ""
