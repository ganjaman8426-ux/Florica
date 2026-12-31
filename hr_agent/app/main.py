"""FastAPI-приложение HR-агента."""
from fastapi import FastAPI, HTTPException

from app import config, schemas
from app.services import evaluation, interview

app = FastAPI(title="HR Agent", version="0.1.0")


@app.get("/scripts/{role}")
async def get_script(role: str, name: str = ""):
    try:
        return interview.script(role, name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/roles")
async def list_roles():
    return list(config.ROLES.keys())


@app.post("/evaluate", response_model=schemas.EvaluateResult)
async def evaluate(req: schemas.EvaluateRequest):
    try:
        return schemas.EvaluateResult(**evaluation.evaluate(req.role, req.checklist, req.identity_verified))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
