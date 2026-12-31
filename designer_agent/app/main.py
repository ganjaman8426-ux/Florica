"""FastAPI-шлюз агента-дизайнера поверх Celery/Redis и БД (реестр задач)."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.tasks import process_video

app = FastAPI(title="Designer Agent", version="0.1.0")

init_db()  # создаёт таблицы при импорте


def _to_status(record: models.TaskRecord) -> schemas.TaskStatus:
    return schemas.TaskStatus(
        task_id=record.task_id,
        status=record.status,
        progress=record.progress,
        result_url=record.result_url,
        error=record.error,
    )


@app.post("/tasks", response_model=schemas.TaskResponse)
async def create_task(
    req: schemas.TaskRequest, db: Session = Depends(get_db)
) -> schemas.TaskResponse:
    result = process_video.delay(req.model_dump())  # постановка в очередь
    db.add(models.TaskRecord(task_id=result.id, status="pending"))
    db.commit()
    return schemas.TaskResponse(task_id=result.id)


@app.get("/tasks/{task_id}", response_model=schemas.TaskStatus)
async def get_task(task_id: str, db: Session = Depends(get_db)) -> schemas.TaskStatus:
    record = db.get(models.TaskRecord, task_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return _to_status(record)


@app.get("/tasks", response_model=list[schemas.TaskStatus])
async def list_tasks(db: Session = Depends(get_db)) -> list[schemas.TaskStatus]:
    rows = db.execute(
        select(models.TaskRecord).order_by(models.TaskRecord.created_at.desc())
    ).scalars().all()
    return [_to_status(r) for r in rows]
