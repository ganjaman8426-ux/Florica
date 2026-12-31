"""FastAPI-приложение агента-аналитика."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import analytics

app = FastAPI(title="Analyst Agent", version="0.1.0")

init_db()


def _metric_out(m: models.Metric) -> schemas.MetricOut:
    return schemas.MetricOut(
        id=m.id, platform=m.platform, content_title=m.content_title, theme=m.theme,
        published_at=m.published_at, views=m.views, reach=m.reach, likes=m.likes,
        comments=m.comments, shares=m.shares, saves=m.saves, clicks=m.clicks,
        er=analytics.engagement_rate(m), ctr=analytics.ctr(m),
    )


@app.post("/metrics", response_model=schemas.MetricOut)
async def create_metric(req: schemas.MetricCreate, db: Session = Depends(get_db)):
    m = models.Metric(**req.model_dump())
    db.add(m)
    db.commit()
    db.refresh(m)
    return _metric_out(m)


@app.get("/metrics", response_model=list[schemas.MetricOut])
async def list_metrics(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Metric).order_by(models.Metric.id)).scalars().all()
    return [_metric_out(m) for m in rows]


@app.get("/report", response_model=schemas.Report)
async def report(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Metric).order_by(models.Metric.id)).scalars().all()
    classification = analytics.classify(rows)
    return schemas.Report(
        aggregate=analytics.aggregate(rows),
        classification=schemas.Classified(top=classification["top"], worst=classification["worst"]),
        recommendations=analytics.recommendations(rows),
    )
