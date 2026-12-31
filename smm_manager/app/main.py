"""FastAPI-приложение агента SMM-менеджера."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import adapt, audience, planning

app = FastAPI(title="SMM Manager", version="0.1.0")

init_db()


def _post_out(p: models.Post) -> schemas.PostOut:
    return schemas.PostOut(
        id=p.id, platform=p.platform, title=p.title, theme=p.theme,
        caption=p.caption, hashtags=p.hashtags, scheduled_at=p.scheduled_at, status=p.status,
    )


# ------------------------- Адаптация -------------------------

@app.post("/adapt/tiktok", response_model=schemas.TikTokAdapt)
async def adapt_tiktok(req: schemas.AdaptRequest):
    return schemas.TikTokAdapt(**adapt.adapt_tiktok(req.title, req.theme))


@app.post("/adapt/telegram", response_model=schemas.TelegramAdapt)
async def adapt_telegram(req: schemas.AdaptRequest):
    return schemas.TelegramAdapt(**adapt.adapt_telegram(req.title, req.description))


# ------------------------- Контент-план -------------------------

@app.post("/posts", response_model=schemas.PostOut)
async def create_post(req: schemas.PostCreate, db: Session = Depends(get_db)):
    p = models.Post(
        platform=req.platform, title=req.title, theme=req.theme,
        caption=req.caption, hashtags=req.hashtags, scheduled_at=req.scheduled_at,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return _post_out(p)


@app.get("/posts", response_model=list[schemas.PostOut])
async def list_posts(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Post).order_by(models.Post.id)).scalars().all()
    return [_post_out(p) for p in rows]


@app.get("/posts/{post_id}", response_model=schemas.PostOut)
async def get_post(post_id: int, db: Session = Depends(get_db)):
    p = db.get(models.Post, post_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return _post_out(p)


@app.get("/slots/{platform}")
async def slots(platform: str):
    return planning.recommended_slots(platform)


# ------------------------- Аудитория -------------------------

@app.get("/replies/{category}", response_model=schemas.ReplyOut)
async def reply(category: str):
    return schemas.ReplyOut(reply=audience.reply(category))


@app.get("/negativity")
async def negativity():
    return audience.negativity_guidelines()
