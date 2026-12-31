"""FastAPI-приложение агента по закупкам."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import alerts, pricing

app = FastAPI(title="Procurement Agent", version="0.1.0")

init_db()


def _supplier_out(s: models.Supplier) -> schemas.SupplierOut:
    return schemas.SupplierOut(
        id=s.id, name=s.name, email=s.email, category=s.category,
        verified=s.verified, sla_rating=s.sla_rating,
    )


def _quote_out(q: models.Quote) -> schemas.QuoteOut:
    return schemas.QuoteOut(
        id=q.id, supplier_id=q.supplier_id, item_name=q.item_name, category=q.category,
        unit_price_mdl=q.unit_price_mdl, moq=q.moq, delivery_fee_mdl=q.delivery_fee_mdl,
        valid_until=q.valid_until, stem_length_cm=q.stem_length_cm,
    )


# --- Поставщики ---

@app.post("/suppliers", response_model=schemas.SupplierOut)
async def create_supplier(req: schemas.SupplierCreate, db: Session = Depends(get_db)):
    s = models.Supplier(**req.model_dump())
    db.add(s)
    db.commit()
    db.refresh(s)
    return _supplier_out(s)


@app.get("/suppliers", response_model=list[schemas.SupplierOut])
async def list_suppliers(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Supplier).order_by(models.Supplier.id)).scalars().all()
    return [_supplier_out(s) for s in rows]


# --- Прайсы ---

@app.post("/quotes", response_model=schemas.QuoteOut)
async def create_quote(req: schemas.QuoteCreate, db: Session = Depends(get_db)):
    if db.get(models.Supplier, req.supplier_id) is None:
        raise HTTPException(status_code=404, detail="Supplier not found")
    q = models.Quote(
        supplier_id=req.supplier_id, item_name=req.item_name, category=req.category,
        unit_price_mdl=pricing.to_mdl(req.unit_price, req.currency),
        moq=req.moq, delivery_fee_mdl=req.delivery_fee_mdl,
        valid_until=req.valid_until, stem_length_cm=req.stem_length_cm,
    )
    db.add(q)
    db.commit()
    db.refresh(q)
    return _quote_out(q)


@app.get("/quotes", response_model=list[schemas.QuoteOut])
async def list_quotes(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Quote).order_by(models.Quote.id)).scalars().all()
    return [_quote_out(q) for q in rows]


# --- Ценообразование и алерты ---

@app.post("/pricing/compare")
async def compare(req: schemas.CompareRequest):
    return pricing.compare_quotes([q.model_dump() for q in req.quotes], req.quantity)


@app.post("/pricing/budget")
async def budget(req: schemas.BudgetRequest):
    return pricing.budget_share(req.supplier_cost, req.order_total)


@app.post("/pricing/price-change")
async def price_change(req: schemas.PriceChangeRequest):
    return pricing.flag_price_change(req.old_price, req.new_price)


@app.post("/alerts/clarification")
async def clarification(req: dict):
    missing = alerts.missing_fields(req)
    return {"missing": missing, "draft": alerts.clarification_draft(req.get("supplier_name", ""), missing)}


@app.get("/template/rfq")
async def rfq():
    return alerts.rfq_template()
