"""FastAPI-приложение агента-контент-менеджера."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import dispatch, metadata, quality

app = FastAPI(title="Content Manager", version="0.1.0")

init_db()


def _project_out(p: models.Project) -> schemas.ProjectOut:
    return schemas.ProjectOut(
        id=p.id, name=p.name, description=p.description,
        folder_path=p.folder_path, status=p.status,
    )


def _item_out(i: models.ContentItem) -> schemas.ContentItemOut:
    return schemas.ContentItemOut(
        id=i.id, project_id=i.project_id, title=i.title, type=i.type,
        script=i.script, source_url=i.source_url, duration_ms=i.duration_ms,
        resolution=i.resolution, title_seo=i.title_seo, description=i.description,
        tags=i.tags, timecodes=i.timecodes, status=i.status,
    )


# ------------------------- Проекты -------------------------

@app.post("/projects", response_model=schemas.ProjectOut)
async def create_project(req: schemas.ProjectCreate, db: Session = Depends(get_db)):
    p = models.Project(name=req.name, description=req.description, folder_path=req.folder_path)
    db.add(p)
    db.commit()
    db.refresh(p)
    return _project_out(p)


@app.get("/projects", response_model=list[schemas.ProjectOut])
async def list_projects(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Project).order_by(models.Project.id)).scalars().all()
    return [_project_out(p) for p in rows]


@app.get("/projects/{project_id}", response_model=schemas.ProjectOut)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    p = db.get(models.Project, project_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return _project_out(p)


# ------------------------- Контент -------------------------

@app.post("/projects/{project_id}/items", response_model=schemas.ContentItemOut)
async def create_item(
    project_id: int, req: schemas.ContentItemCreate, db: Session = Depends(get_db)
):
    if db.get(models.Project, project_id) is None:
        raise HTTPException(status_code=404, detail="Project not found")
    i = models.ContentItem(
        project_id=project_id, title=req.title, type=req.type, script=req.script,
        source_url=req.source_url, duration_ms=req.duration_ms, resolution=req.resolution,
    )
    db.add(i)
    db.commit()
    db.refresh(i)
    return _item_out(i)


@app.get("/items/{item_id}", response_model=schemas.ContentItemOut)
async def get_item(item_id: int, db: Session = Depends(get_db)):
    i = db.get(models.ContentItem, item_id)
    if i is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return _item_out(i)


# ------------------------- Метаданные и QC -------------------------

@app.post("/items/{item_id}/metadata", response_model=schemas.MetadataResult)
async def generate_metadata(item_id: int, db: Session = Depends(get_db)):
    i = db.get(models.ContentItem, item_id)
    if i is None:
        raise HTTPException(status_code=404, detail="Item not found")
    project = db.get(models.Project, i.project_id)
    result = metadata.generate(i.title, i.type, i.script or "", project.name if project else "")
    i.title_seo = result["title_seo"]
    i.description = result["description"]
    i.tags = result["tags"]
    i.timecodes = result["timecodes"]
    db.commit()
    return schemas.MetadataResult(**result)


@app.post("/items/{item_id}/qc", response_model=schemas.QcResult)
async def run_qc(item_id: int, video: schemas.VideoMeta, db: Session = Depends(get_db)):
    i = db.get(models.ContentItem, item_id)
    if i is None:
        raise HTTPException(status_code=404, detail="Item not found")
    result = quality.check(i.duration_ms, i.resolution, video.model_dump())
    return schemas.QcResult(**result)


# ------------------------- Диспетчеризация -------------------------

@app.post("/items/{item_id}/dispatch", response_model=schemas.DispatchTask)
async def dispatch_task(item_id: int, db: Session = Depends(get_db)):
    i = db.get(models.ContentItem, item_id)
    if i is None:
        raise HTTPException(status_code=404, detail="Item not found")
    task = dispatch.build_designer_task(i.source_url, i.title, i.resolution)
    return schemas.DispatchTask(**task)
