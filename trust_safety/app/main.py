"""FastAPI-приложение агента безопасности."""
from fastapi import FastAPI

from app import schemas
from app.services import compliance, escrow, fraud, verification

app = FastAPI(title="Trust, Safety & Fraud Prevention", version="0.1.0")


@app.post("/verify")
async def verify(req: schemas.VerifyRequest):
    return verification.check_verification(req.documents, req.is_legal_entity)


@app.post("/fraud/risk")
async def fraud_risk(req: schemas.FraudRequest):
    return fraud.risk_assess(req.model_dump())


@app.post("/escrow/check")
async def escrow_check(req: schemas.EscrowRequest):
    return escrow.escrow_check(req.photo_before, req.photo_after, req.qc_passed, req.delivery_confirmed)


@app.post("/compliance/check")
async def compliance_check(req: schemas.ComplianceRequest):
    return compliance.compliance_check(req.contract_text)
