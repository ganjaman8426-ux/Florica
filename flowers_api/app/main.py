"""FastAPI-приложение: /analyze, /generate, /estimate + чтение по id и удаление."""
import uuid

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config, models, schemas
from app.db import get_db, init_db
from app.services import analyze as analyze_svc
from app.services import estimate as estimate_svc
from app.services import generate as generate_svc

app = FastAPI(title=config.APP_NAME, version=config.VERSION)

init_db()  # создаёт таблицы при импорте приложения


def _not_found(resource: str, record_id: int) -> HTTPException:
    return HTTPException(status_code=404, detail=f"{resource} {record_id} not found")


def _analyze_full(r: models.AnalyzeRecord) -> dict:
    return {
        "id": r.id,
        "request_id": r.request_id,
        "flower_count": r.flower_count,
        "width": r.width,
        "height": r.height,
        "dominant_colors": r.dominant_colors,
        "detections": r.detections,
        "created_at": r.created_at.isoformat(),
    }


def _generate_full(r: models.GenerateRecord) -> dict:
    return {
        "id": r.id,
        "request_id": r.request_id,
        "prompt": r.prompt,
        "image_base64": r.image_base64,
        "seed": r.seed,
        "model": r.model,
        "created_at": r.created_at.isoformat(),
    }


def _estimate_full(r: models.EstimateRecord) -> dict:
    return {
        "id": r.id,
        "request_id": r.request_id,
        "currency": r.currency,
        "subtotal": r.subtotal,
        "tax": r.tax,
        "commission": r.commission,
        "total": r.total,
        "split": r.split,
        "lines": r.lines,
        "created_at": r.created_at.isoformat(),
    }


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


# ============================== /analyze ==============================

@app.post("/analyze", response_model=schemas.AnalyzeResponse)
async def analyze(
    req: schemas.AnalyzeRequest, db: Session = Depends(get_db)
) -> schemas.AnalyzeResponse:
    try:
        image = analyze_svc.decode_image(req.image_base64)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    result = analyze_svc.analyze(
        image,
        min_area=req.min_contour_area,
        max_area=req.max_contour_area,
        min_circularity=req.min_circularity,
    )
    request_id = str(uuid.uuid4())

    db.add(
        models.AnalyzeRecord(
            request_id=request_id,
            flower_count=result["flower_count"],
            detections=result["detections"],
            dominant_colors=result["dominant_colors"],
            width=result["width"],
            height=result["height"],
        )
    )
    db.commit()

    return schemas.AnalyzeResponse(
        request_id=request_id, result=schemas.AnalyzeResult(**result)
    )


@app.get("/analyze")
async def list_analyze(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(
        select(models.AnalyzeRecord)
        .order_by(models.AnalyzeRecord.id.desc())
        .limit(100)
    ).scalars().all()
    return [
        {
            "id": r.id,
            "request_id": r.request_id,
            "flower_count": r.flower_count,
            "dominant_colors": r.dominant_colors,
            "width": r.width,
            "height": r.height,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@app.get("/analyze/{record_id}")
async def get_analyze(record_id: int, db: Session = Depends(get_db)) -> dict:
    record = db.get(models.AnalyzeRecord, record_id)
    if record is None:
        raise _not_found("analyze", record_id)
    return _analyze_full(record)


@app.delete("/analyze/{record_id}")
async def delete_analyze(record_id: int, db: Session = Depends(get_db)) -> dict:
    record = db.get(models.AnalyzeRecord, record_id)
    if record is None:
        raise _not_found("analyze", record_id)
    db.delete(record)
    db.commit()
    return {"deleted": record_id}


# ============================== /generate ==============================

@app.post("/generate", response_model=schemas.GenerateResponse)
async def generate(
    req: schemas.GenerateRequest, db: Session = Depends(get_db)
) -> schemas.GenerateResponse:
    result = generate_svc.generate(
        prompt=req.prompt,
        negative_prompt=req.negative_prompt,
        control_image_base64=req.control_image_base64,
        control_type=req.control_type,
        width=req.width,
        height=req.height,
        num_steps=req.num_steps,
        guidance_scale=req.guidance_scale,
        seed=req.seed,
    )
    request_id = str(uuid.uuid4())

    db.add(
        models.GenerateRecord(
            request_id=request_id,
            prompt=req.prompt,
            image_base64=result["image_base64"],
            seed=result["seed"],
            model=result["model"],
        )
    )
    db.commit()

    return schemas.GenerateResponse(
        request_id=request_id, result=schemas.GenerateResult(**result)
    )


@app.get("/generate")
async def list_generate(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(
        select(models.GenerateRecord)
        .order_by(models.GenerateRecord.id.desc())
        .limit(100)
    ).scalars().all()
    return [
        {
            "id": r.id,
            "request_id": r.request_id,
            "prompt": r.prompt,
            "seed": r.seed,
            "model": r.model,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@app.get("/generate/{record_id}")
async def get_generate(record_id: int, db: Session = Depends(get_db)) -> dict:
    record = db.get(models.GenerateRecord, record_id)
    if record is None:
        raise _not_found("generate", record_id)
    return _generate_full(record)


@app.delete("/generate/{record_id}")
async def delete_generate(record_id: int, db: Session = Depends(get_db)) -> dict:
    record = db.get(models.GenerateRecord, record_id)
    if record is None:
        raise _not_found("generate", record_id)
    db.delete(record)
    db.commit()
    return {"deleted": record_id}


# ============================== /estimate ==============================

@app.post("/estimate", response_model=schemas.EstimateResponse)
async def estimate(
    req: schemas.EstimateRequest, db: Session = Depends(get_db)
) -> schemas.EstimateResponse:
    items = [it.model_dump() for it in req.items]
    result = estimate_svc.estimate(
        items,
        currency=req.currency,
        tax_percent=req.tax_percent,
        commission_percent=req.commission_percent,
    )
    request_id = str(uuid.uuid4())

    db.add(
        models.EstimateRecord(
            request_id=request_id,
            currency=result["currency"],
            subtotal=result["subtotal"],
            tax=result["tax"],
            commission=result["commission"],
            total=result["total"],
            split=result["split"],
            lines=result["lines"],
        )
    )
    db.commit()

    return schemas.EstimateResponse(
        request_id=request_id, result=schemas.EstimateResult(**result)
    )


@app.get("/estimate")
async def list_estimate(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(
        select(models.EstimateRecord)
        .order_by(models.EstimateRecord.id.desc())
        .limit(100)
    ).scalars().all()
    return [
        {
            "id": r.id,
            "request_id": r.request_id,
            "currency": r.currency,
            "subtotal": r.subtotal,
            "tax": r.tax,
            "commission": r.commission,
            "total": r.total,
            "split": r.split,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@app.get("/estimate/{record_id}")
async def get_estimate(record_id: int, db: Session = Depends(get_db)) -> dict:
    record = db.get(models.EstimateRecord, record_id)
    if record is None:
        raise _not_found("estimate", record_id)
    return _estimate_full(record)


@app.delete("/estimate/{record_id}")
async def delete_estimate(record_id: int, db: Session = Depends(get_db)) -> dict:
    record = db.get(models.EstimateRecord, record_id)
    if record is None:
        raise _not_found("estimate", record_id)
    db.delete(record)
    db.commit()
    return {"deleted": record_id}
