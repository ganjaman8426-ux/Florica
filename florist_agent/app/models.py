"""SQLAlchemy-модели: флористы и назначения заказов."""
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class FloristProfile(Base):
    __tablename__ = "florists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    florist_id: Mapped[str] = mapped_column(String(64), unique=True)
    full_name: Mapped[str] = mapped_column(String(200))
    tier: Mapped[str] = mapped_column(String(20), default="reserve")  # core | reserve
    sla_rating: Mapped[float] = mapped_column(Float, default=0.0)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    payout_details_ref: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class OrderAssignment(Base):
    __tablename__ = "order_assignments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[str] = mapped_column(String(64), unique=True)
    florist_id: Mapped[str] = mapped_column(String(64), default="")
    segment: Mapped[str] = mapped_column(String(30), default="B2C_RETAIL")
    status: Mapped[str] = mapped_column(String(30), default="NEW")
    qc_status: Mapped[str] = mapped_column(String(20), default="pending")  # pending/approved/rework
    qc_photo_urls: Mapped[list] = mapped_column(JSON, default=list)
    cold_chain_required: Mapped[bool] = mapped_column(Boolean, default=True)
    content_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
