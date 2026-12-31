"""FastAPI-приложение агента-юриста (stateless)."""
from fastapi import FastAPI

from app import config, schemas
from app.services import compliance, contract, copyright as copyright_svc

app = FastAPI(title="Legal Agent", version="0.1.0")


def _report(verdict: str, findings: list[dict], recommendations: list[str], missing: list[str]):
    return schemas.RiskReport(
        verdict=verdict,
        findings=[schemas.Finding(**f) for f in findings],
        recommendations=recommendations,
        missing_data=missing,
        disclaimer=config.DISCLAIMER,
    )


@app.post("/review/contract", response_model=schemas.RiskReport)
async def review_contract(req: schemas.ContractRequest):
    r = contract.review(req.text, req.jurisdiction, req.role)
    return _report(r["verdict"], r["findings"], r["recommendations"], r["missing_data"])


@app.post("/review/copyright", response_model=schemas.RiskReport)
async def review_copyright(req: schemas.CopyrightRequest):
    r = copyright_svc.check([a.model_dump() for a in req.assets], req.ai_generated)
    return _report(r["verdict"], r["findings"], r["recommendations"], r["missing_data"])


@app.post("/review/compliance", response_model=schemas.RiskReport)
async def review_compliance(req: schemas.ComplianceRequest):
    r = compliance.check(req.content, req.platform, req.commercial, req.jurisdiction)
    return _report(r["verdict"], r["findings"], r["recommendations"], r["missing_data"])
