"""FastAPI-приложение ядра Florica (REST API + RBAC)."""
import json

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import auth, models, payments, schemas, webhook_security
from app.db import get_db, init_db
from app.streams import STREAMS

app = FastAPI(title="Florica Core API", version="0.1.0")

init_db()


def get_current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    try:
        payload = auth.decode_token(authorization[7:])
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    return payload


def require_role(*roles: str):
    def dep(user: dict = Depends(get_current_user)) -> dict:
        if user.get("role") not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user

    return dep


@app.post("/api/v1/auth/register", response_model=schemas.TokenResponse)
async def register(req: schemas.RegisterRequest, db: Session = Depends(get_db)):
    role = db.execute(select(models.Role).where(models.Role.name == req.role_name)).scalar_one_or_none()
    if role is None:
        raise HTTPException(status_code=400, detail="Unknown role")
    user = models.User(
        email=req.email, phone=req.phone, full_name=req.full_name,
        password_hash=auth.hash_password(req.password), role_id=role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return schemas.TokenResponse(token=auth.create_token(user.id, req.role_name), role=req.role_name)


@app.post("/api/v1/auth/login", response_model=schemas.TokenResponse)
async def login(req: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.execute(select(models.User).where(models.User.email == req.email)).scalar_one_or_none()
    if user is None or not auth.verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    role = db.get(models.Role, user.role_id)
    role_name = role.name if role else "client_b2c"
    return schemas.TokenResponse(token=auth.create_token(user.id, role_name), role=role_name)


@app.post("/api/v1/contractors", response_model=schemas.ContractorOut)
async def create_contractor(
    req: schemas.ContractorCreate,
    user: dict = Depends(require_role("contractor", "admin")),
    db: Session = Depends(get_db),
):
    c = models.Contractor(user_id=user["sub"], category=req.category, company_name=req.company_name, bio=req.bio)
    db.add(c)
    db.commit()
    db.refresh(c)
    return schemas.ContractorOut(id=c.id, category=c.category, company_name=c.company_name, rating=c.rating, is_approved=c.is_approved)


@app.get("/api/v1/contractors", response_model=list[schemas.ContractorOut])
async def list_contractors(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Contractor).order_by(models.Contractor.id)).scalars().all()
    return [
        schemas.ContractorOut(id=c.id, category=c.category, company_name=c.company_name, rating=c.rating, is_approved=c.is_approved)
        for c in rows
    ]


@app.post("/api/v1/orders", response_model=schemas.OrderOut)
async def create_order(
    req: schemas.OrderCreate,
    user: dict = Depends(require_role("client_b2c", "client_b2b", "coordinator", "admin")),
    db: Session = Depends(get_db),
):
    o = models.Order(
        client_id=user["sub"], order_type=req.order_type, total_amount_bani=req.total_amount_bani,
        delivery_address=req.delivery_address, contractor_id=req.contractor_id,
    )
    db.add(o)
    db.commit()
    db.refresh(o)
    return schemas.OrderOut(id=o.id, order_type=o.order_type, status=o.status, total_amount_bani=o.total_amount_bani, currency=o.currency)


@app.get("/api/v1/orders", response_model=list[schemas.OrderOut])
async def list_orders(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Order).order_by(models.Order.id)).scalars().all()
    return [
        schemas.OrderOut(id=o.id, order_type=o.order_type, status=o.status, total_amount_bani=o.total_amount_bani, currency=o.currency)
        for o in rows
    ]


@app.get("/api/v1/streams")
async def list_streams():
    return STREAMS


@app.get("/api/v1/bouquets")
async def list_bouquets(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Bouquet).order_by(models.Bouquet.id)).scalars().all()
    return [
        {"id": b.id, "name": b.name, "description": b.description, "price_bani": b.price_bani, "image_url": b.image_url}
        for b in rows
    ]


@app.post("/api/v1/webhooks/payments/{provider}")
async def payment_webhook(provider: str, request: Request, db: Session = Depends(get_db)):
    raw = await request.body()
    body = raw.decode("utf-8")
    signature = request.headers.get("X-Florica-Signature", "")
    timestamp = int(request.headers.get("X-Florica-Timestamp", "0"))

    ok, reason = webhook_security.verify_signature(timestamp, body, signature)
    if not ok:
        raise HTTPException(status_code=401, detail=reason)

    body_hash = webhook_security.payload_hash(body)
    event = json.loads(body)
    result = payments.process_webhook(db, provider, event, body_hash)
    return JSONResponse(status_code=result["http_status"], content=result)
