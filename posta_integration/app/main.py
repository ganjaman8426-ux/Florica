"""FastAPI-приложение интеграции Poșta Moldovei."""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import pricing, tracking

app = FastAPI(title="Posta Moldovei Integration", version="0.1.0")

init_db()


def _out(s: models.Shipment) -> schemas.ShipmentOut:
    return schemas.ShipmentOut(
        id=s.id, tenant_id=s.tenant_id, order_id=s.order_id,
        tracking_number=s.tracking_number, recipient_name=s.recipient_name,
        cost_mdl=s.cost_mdl, status=s.status,
        temperature_required=s.temperature_required, fragile=s.fragile,
    )


@app.post("/pricing/calculate")
async def calculate(req: schemas.PricingRequest):
    return {"cost_mdl": pricing.calculate_cost(req.weight_kg, req.distance_km, req.temperature_required, req.fragile)}


@app.post("/shipments", response_model=schemas.ShipmentOut)
async def create_shipment(req: schemas.ShipmentCreate, db: Session = Depends(get_db)):
    import uuid

    cost = pricing.calculate_cost(req.weight_kg, req.distance_km, req.temperature_required, req.fragile)
    s = models.Shipment(
        tenant_id=req.tenant_id, order_id=req.order_id,
        tracking_number="PM" + uuid.uuid4().hex[:10].upper(),
        recipient_name=req.recipient_name, recipient_address=req.recipient_address,
        weight_kg=req.weight_kg, distance_km=req.distance_km, cost_mdl=cost,
        temperature_required=req.temperature_required, fragile=req.fragile,
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return _out(s)


@app.get("/shipments", response_model=list[schemas.ShipmentOut])
async def list_shipments(tenant_id: str, db: Session = Depends(get_db)):
    rows = db.execute(
        select(models.Shipment).where(models.Shipment.tenant_id == tenant_id).order_by(models.Shipment.created_at)
    ).scalars().all()
    return [_out(s) for s in rows]


@app.post("/shipments/{shipment_id}/status", response_model=schemas.ShipmentOut)
async def update_status(shipment_id: str, req: schemas.StatusUpdate, db: Session = Depends(get_db)):
    s = db.get(models.Shipment, shipment_id)
    if s is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    if not tracking.can_transition(s.status, req.status):
        raise HTTPException(status_code=409, detail=f"Invalid transition {s.status} -> {req.status}")
    s.status = req.status
    db.commit()
    db.refresh(s)
    return _out(s)


@app.get("/shipments/track/{tracking_number}")
async def track(tracking_number: str, db: Session = Depends(get_db)):
    s = db.execute(
        select(models.Shipment).where(models.Shipment.tracking_number == tracking_number)
    ).scalar_one_or_none()
    if s is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return {
        "tracking_number": s.tracking_number,
        "status": s.status,
        "recipient_name": s.recipient_name,
        "recipient_address": s.recipient_address,
        "cost_mdl": s.cost_mdl,
    }
