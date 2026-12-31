"""FastAPI-приложение агента комьюнити-менеджера."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import classify, reply

app = FastAPI(title="Community Manager", version="0.1.0")

init_db()


def _comment_out(c: models.Comment) -> schemas.CommentOut:
    return schemas.CommentOut(
        id=c.id, platform=c.platform, author=c.author, text=c.text,
        category=c.category, status=c.status,
    )


@app.post("/comments", response_model=schemas.CommentOut)
async def create_comment(req: schemas.CommentCreate, db: Session = Depends(get_db)):
    category = classify.classify(req.text)
    c = models.Comment(
        platform=req.platform, author=req.author, text=req.text,
        category=category, status="hidden" if category == "spam" else "new",
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    return _comment_out(c)


@app.get("/comments", response_model=list[schemas.CommentOut])
async def list_comments(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Comment).order_by(models.Comment.id)).scalars().all()
    return [_comment_out(c) for c in rows]


@app.get("/comments/{comment_id}", response_model=schemas.CommentOut)
async def get_comment(comment_id: int, db: Session = Depends(get_db)):
    c = db.get(models.Comment, comment_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    return _comment_out(c)


@app.post("/comments/{comment_id}/reply", response_model=schemas.ReplyOut)
async def reply_comment(comment_id: int, db: Session = Depends(get_db)):
    c = db.get(models.Comment, comment_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    result = reply.generate(c.category, c.author, c.text)
    c.status = "escalated" if result["escalate"] else "answered"
    db.commit()
    return schemas.ReplyOut(category=c.category, reply=result["reply"], escalate=result["escalate"])
