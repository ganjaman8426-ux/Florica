"""FastAPI-приложение QA-агента."""
from fastapi import FastAPI

from app import schemas
from app.services import qa

app = FastAPI(title="QA Agent", version="0.1.0")


@app.post("/check", response_model=schemas.QAVerdict)
async def check(req: schemas.QACheckRequest):
    r = qa.evaluate(
        req.order_id,
        req.stage.value,
        [i.model_dump() for i in req.checklist],
        req.anti_bypass,
        req.delivery_confirmed,
    )
    return schemas.QAVerdict(**r)
