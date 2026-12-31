"""FastAPI-приложение PR/SMM-стратега."""
from fastapi import FastAPI

from app import schemas
from app.services import generator

app = FastAPI(title="PR / SMM Strategist", version="0.1.0")


@app.post("/generate", response_model=schemas.StrategyResult)
async def generate(req: schemas.StrategyRequest):
    r = generator.generate(req.model_dump())
    return schemas.StrategyResult(
        hook=r["hook"],
        script_scenes=[schemas.Scene(**s) for s in r["script_scenes"]],
        designer_brief=schemas.DesignerBrief(**r["designer_brief"]),
        promotion=schemas.Promotion(**r["promotion"]),
        kpi_targets=schemas.KpiTargets(**r["kpi_targets"]),
        qa_flags=r["qa_flags"],
    )
