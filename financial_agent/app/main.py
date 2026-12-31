"""FastAPI-приложение финансового менеджера."""
from fastapi import FastAPI

from app import schemas
from app.services import cashflow, financial, reconciliation, split_engine

app = FastAPI(title="Financial Agent", version="0.1.0")


@app.post("/split", response_model=schemas.SplitResult)
async def split(req: schemas.FinancialEvent):
    return schemas.SplitResult(**financial.process_event(req.model_dump()))


@app.post("/reconcile")
async def reconcile(req: schemas.ReconcileRequest):
    return {"status": reconciliation.classify(req.order_amount, req.gateway_amount, req.payout_amount, req.dispute)}


@app.post("/cashflow")
async def cashflow_summary(inflow: float, outflow: float):
    return cashflow.summary(inflow, outflow)


@app.post("/split/validate")
async def validate(base: float, amounts: dict[str, float]):
    from decimal import Decimal

    return {"valid": split_engine.validate(base, {k: Decimal(str(v)) for k, v in amounts.items()})}
