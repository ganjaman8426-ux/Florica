"""FastAPI-приложение B2B Account-менеджера."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import analytics

app = FastAPI(title="B2B Account Manager", version="0.1.0")

init_db()


def _client_out(c: models.Client) -> schemas.ClientOut:
    return schemas.ClientOut(
        id=c.id, legal_name=c.legal_name, contact_person=c.contact_person,
        address=c.address, category=c.category, contract_status=c.contract_status,
        payment_form=c.payment_form, credit_limit=c.credit_limit,
    )


def _order_out(o: models.Order) -> schemas.OrderOut:
    return schemas.OrderOut(
        id=o.id, client_id=o.client_id, order_type=o.order_type, amount=o.amount, status=o.status,
    )


def _complaint_out(c: models.Complaint) -> schemas.ComplaintOut:
    return schemas.ComplaintOut(
        id=c.id, client_id=c.client_id, description=c.description, status=c.status, compensation=c.compensation,
    )


# --- Клиенты ---

@app.post("/clients", response_model=schemas.ClientOut)
async def create_client(req: schemas.ClientCreate, db: Session = Depends(get_db)):
    c = models.Client(**req.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return _client_out(c)


@app.get("/clients", response_model=list[schemas.ClientOut])
async def list_clients(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Client).order_by(models.Client.id)).scalars().all()
    return [_client_out(c) for c in rows]


# --- Заказы ---

@app.post("/orders", response_model=schemas.OrderOut)
async def create_order(req: schemas.OrderCreate, db: Session = Depends(get_db)):
    if db.get(models.Client, req.client_id) is None:
        raise HTTPException(status_code=404, detail="Client not found")
    o = models.Order(**req.model_dump())
    db.add(o)
    db.commit()
    db.refresh(o)
    return _order_out(o)


@app.get("/orders", response_model=list[schemas.OrderOut])
async def list_orders(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Order).order_by(models.Order.id)).scalars().all()
    return [_order_out(o) for o in rows]


# --- Рекламации ---

@app.post("/complaints", response_model=schemas.ComplaintOut)
async def create_complaint(req: schemas.ComplaintCreate, db: Session = Depends(get_db)):
    if db.get(models.Client, req.client_id) is None:
        raise HTTPException(status_code=404, detail="Client not found")
    c = models.Complaint(client_id=req.client_id, description=req.description)
    db.add(c)
    db.commit()
    db.refresh(c)
    return _complaint_out(c)


@app.get("/complaints", response_model=list[schemas.ComplaintOut])
async def list_complaints(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Complaint).order_by(models.Complaint.id)).scalars().all()
    return [_complaint_out(c) for c in rows]


# --- Аналитика ---

@app.post("/analytics/account")
async def account_analytics(req: schemas.AccountAnalyticsRequest):
    orders = [{"amount": a} for a in req.amounts]
    return {
        "gmv": analytics.gmv(orders),
        "avg_check": analytics.avg_check(orders),
        "order_count": len(orders),
        "frequency_per_day": analytics.order_frequency(orders, req.days),
    }


@app.post("/analytics/nps")
async def nps(req: schemas.NpsRequest):
    return {"nps": analytics.nps(req.scores)}


@app.post("/analytics/csat")
async def csat(req: schemas.CsatRequest):
    return {"csat": analytics.csat(req.scores)}
