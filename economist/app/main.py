"""FastAPI-приложение агента-экономиста (stateless)."""
from fastapi import FastAPI

from app import schemas
from app.services import finance, regional, risk

app = FastAPI(title="Economist Agent", version="0.1.0")


@app.post("/finance/metrics", response_model=schemas.ProjectMetrics)
async def finance_metrics(req: schemas.ProjectRequest):
    return schemas.ProjectMetrics(
        **finance.metrics(req.initial_investment, req.cash_flows, req.discount_rate)
    )


@app.post("/finance/scenarios", response_model=schemas.ScenarioMetrics)
async def finance_scenarios(req: schemas.ProjectRequest):
    r = finance.scenarios(req.initial_investment, req.cash_flows, req.discount_rate)
    return schemas.ScenarioMetrics(
        optimistic=schemas.ProjectMetrics(**r["optimistic"]),
        base=schemas.ProjectMetrics(**r["base"]),
        pessimistic=schemas.ProjectMetrics(**r["pessimistic"]),
    )


@app.post("/grant/efficiency", response_model=schemas.GrantEfficiency)
async def grant_efficiency(req: schemas.GrantRequest):
    return schemas.GrantEfficiency(
        budget_multiplier=regional.budget_efficiency(req.tax_revenue, req.grant_amount),
        jobs_multiplier=regional.jobs_multiplier(req.direct_jobs, req.indirect_jobs),
        checklist=regional.grant_checklist(),
    )


@app.post("/risk/assess", response_model=schemas.RiskOut)
async def risk_assess(req: schemas.RiskRequest):
    return schemas.RiskOut(**risk.assess(req.inflation_rate, req.currency_risk, req.regulatory_risk))
