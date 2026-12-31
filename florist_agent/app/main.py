"""FastAPI-приложение агента по работе с флористами."""
from fastapi import Depends, FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db, init_db
from app.services import lifecycle, payouts

app = FastAPI(title="Florist Agent", version="0.1.0")

init_db()


def _florist_out(f: models.FloristProfile) -> schemas.FloristOut:
    return schemas.FloristOut(
        id=f.id, florist_id=f.florist_id, full_name=f.full_name, tier=f.tier,
        sla_rating=f.sla_rating, verified=f.verified, payout_details_ref=f.payout_details_ref,
    )


def _assignment_out(a: models.OrderAssignment) -> schemas.AssignmentOut:
    return schemas.AssignmentOut(
        id=a.id, order_id=a.order_id, florist_id=a.florist_id, segment=a.segment,
        status=a.status, qc_status=a.qc_status, cold_chain_required=a.cold_chain_required,
        content_approved=a.content_approved,
    )


@app.post("/florists", response_model=schemas.FloristOut)
async def create_florist(req: schemas.FloristCreate, db: Session = Depends(get_db)):
    f = models.FloristProfile(**req.model_dump())
    db.add(f)
    db.commit()
    db.refresh(f)
    return _florist_out(f)


@app.get("/florists", response_model=list[schemas.FloristOut])
async def list_florists(db: Session = Depends(get_db)):
    rows = db.execute(select(models.FloristProfile).order_by(models.FloristProfile.id)).scalars().all()
    return [_florist_out(f) for f in rows]


@app.post("/assignments", response_model=schemas.AssignmentOut)
async def create_assignment(req: schemas.AssignmentCreate, db: Session = Depends(get_db)):
    a = models.OrderAssignment(**req.model_dump())
    db.add(a)
    db.commit()
    db.refresh(a)
    return _assignment_out(a)


@app.get("/assignments", response_model=list[schemas.AssignmentOut])
async def list_assignments(florist_id: str | None = None, db: Session = Depends(get_db)):
    q = select(models.OrderAssignment)
    if florist_id:
        q = q.where(models.OrderAssignment.florist_id == florist_id)
    rows = db.execute(q.order_by(models.OrderAssignment.id)).scalars().all()
    return [_assignment_out(a) for a in rows]


@app.post("/assignments/{assignment_id}/transition", response_model=schemas.AssignmentOut)
async def transition(assignment_id: int, req: schemas.StatusUpdate, db: Session = Depends(get_db)):
    a = db.get(models.OrderAssignment, assignment_id)
    if a is None:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if not lifecycle.can_transition(a.status, req.status):
        raise HTTPException(status_code=409, detail=f"Invalid transition {a.status} -> {req.status}")
    a.status = req.status
    db.commit()
    db.refresh(a)
    return _assignment_out(a)


@app.post("/assignments/{assignment_id}/qc", response_model=schemas.AssignmentOut)
async def submit_qc(assignment_id: int, req: schemas.QcRequest, db: Session = Depends(get_db)):
    a = db.get(models.OrderAssignment, assignment_id)
    if a is None:
        raise HTTPException(status_code=404, detail="Assignment not found")
    a.qc_photo_urls = req.photo_urls
    a.qc_status = "submitted"
    if lifecycle.can_transition(a.status, "QC_PHOTO"):
        a.status = "QC_PHOTO"
    db.commit()
    db.refresh(a)
    return _assignment_out(a)


@app.post("/payouts/calculate")
async def calculate(req: schemas.PayoutRequest):
    return payouts.calculate_split(req.order_total_mdl)


@app.post("/payouts/escrow")
async def escrow(req: schemas.EscrowRequest):
    return {"release_allowed": payouts.escrow_release_allowed(req.qc_passed, req.delivery_confirmed)}


@app.post("/lifecycle/transition")
async def transition(req: schemas.TransitionRequest):
    return {"allowed": lifecycle.can_transition(req.from_state, req.to_state)}


@app.post("/lifecycle/deadline")
async def deadline(req: schemas.DeadlineRequest):
    return {"accept_deadline_minutes": lifecycle.accept_deadline_minutes(req.urgent)}
