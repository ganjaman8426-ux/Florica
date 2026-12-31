"""SQLAlchemy-модели (соответствуют florica_schema_t488.sql).

Деньги — целочисленные бань (BIGINT). Сплит — в order_split_allocations.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    phone: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(255))
    role_id: Mapped[int | None] = mapped_column(ForeignKey("roles.id"), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow, onupdate=_utcnow)


class Contractor(Base):
    __tablename__ = "contractors"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    category: Mapped[str] = mapped_column(String(100))
    company_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    rating: Mapped[float] = mapped_column(Float, default=5.0)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    client_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    contractor_id: Mapped[str | None] = mapped_column(ForeignKey("contractors.id"), nullable=True)
    order_type: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(50), default="created")
    total_amount_bani: Mapped[int] = mapped_column(Integer)  # минимальные единицы
    currency: Mapped[str] = mapped_column(String(3), default="MDL")
    delivery_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow, onupdate=_utcnow)


class EscrowAccount(Base):
    __tablename__ = "escrow_accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), unique=True)
    amount_held_bani: Mapped[int] = mapped_column(Integer)  # сплит — в order_split_allocations
    status: Mapped[str] = mapped_column(String(50), default="held")
    funded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    released_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class SplitRule(Base):
    __tablename__ = "split_rules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    version: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class SplitRuleItem(Base):
    __tablename__ = "split_rule_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    split_rule_id: Mapped[str] = mapped_column(ForeignKey("split_rules.id"))
    participant_key: Mapped[str] = mapped_column(String(50))
    share_bps: Mapped[int] = mapped_column(Integer)
    is_rounding_sink: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"))
    idempotency_key: Mapped[str] = mapped_column(String(255), unique=True)
    gateway_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    amount_bani: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="MDL")
    status: Mapped[str] = mapped_column(String(50), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow, onupdate=_utcnow)


class OrderSplitAllocation(Base):
    __tablename__ = "order_split_allocations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"))
    participant_key: Mapped[str] = mapped_column(String(50))
    share_bps: Mapped[int] = mapped_column(Integer)
    amount_bani: Mapped[int] = mapped_column(Integer)
    is_rounding_sink: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class OrderReport(Base):
    __tablename__ = "order_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"))
    contractor_id: Mapped[str] = mapped_column(ForeignKey("contractors.id"))
    photo_urls: Mapped[list] = mapped_column(JSON, default=list)
    actor_statement: Mapped[str | None] = mapped_column(Text, nullable=True)
    client_approved: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    coordinator_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class PartnerReferral(Base):
    __tablename__ = "partner_referrals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    partner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    referred_client_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    commission_share_percent: Mapped[float] = mapped_column(Float, default=2.5)
    total_earned: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class LedgerTransaction(Base):
    __tablename__ = "ledger_transactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"))
    type: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class LedgerEntry(Base):
    __tablename__ = "ledger_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    ledger_transaction_id: Mapped[str] = mapped_column(ForeignKey("ledger_transactions.id"))
    account_key: Mapped[str] = mapped_column(String(50))
    debit_bani: Mapped[int] = mapped_column(Integer, default=0)
    credit_bani: Mapped[int] = mapped_column(Integer, default=0)


class Payout(Base):
    __tablename__ = "payouts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"))
    participant_key: Mapped[str] = mapped_column(String(50))
    recipient_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    amount_bani: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class OutboxEvent(Base):
    """Transactional Outbox: события для публикации в Redis Streams после commit."""
    __tablename__ = "outbox_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    aggregate_type: Mapped[str] = mapped_column(String(32), default="payment_order")
    aggregate_id: Mapped[str] = mapped_column(String(64), default="")
    event_type: Mapped[str] = mapped_column(String(64))
    stream_name: Mapped[str] = mapped_column(String(128), default="florica:payments:events")
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(16), default="PENDING")  # PENDING/PUBLISHED/FAILED
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    next_retry_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class WebhookEvent(Base):
    """Дедупликация вебхуков (source of truth)."""
    __tablename__ = "webhook_events"
    __table_args__ = (UniqueConstraint("provider", "event_id", name="uq_webhook_provider_event"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    provider: Mapped[str] = mapped_column(String(32))
    event_id: Mapped[str] = mapped_column(String(128))
    event_type: Mapped[str] = mapped_column(String(64))
    payload_hash: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    received_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class PaymentOrder(Base):
    """Состояние платежа заказа (конечный автомат)."""
    __tablename__ = "payment_orders"

    order_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    payment_id: Mapped[str] = mapped_column(String(64), unique=True)
    segment: Mapped[str] = mapped_column(String(24), default="b2c_retail")
    status: Mapped[str] = mapped_column(String(32), default="PENDING")
    amount_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="MDL")
    commission_bps: Mapped[int] = mapped_column(Integer, default=0)
    escrow_hold: Mapped[bool] = mapped_column(Boolean, default=True)
    partner_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    provider_tx_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow, onupdate=_utcnow)


class EscrowLedgerEntry(Base):
    """Журнал эскроу (двойная запись, UNIQUE по reference_event_id + entry_type)."""
    __tablename__ = "escrow_ledger_entries"
    __table_args__ = (UniqueConstraint("reference_event_id", "entry_type", name="uq_ledger_ref_type"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("payment_orders.order_id"))
    reference_event_id: Mapped[str] = mapped_column(String(128))
    entry_type: Mapped[str] = mapped_column(String(32))  # HOLD/PLATFORM_FEE/PARTNER_FEE/CONTRACTOR_PAYOUT/REFUND
    amount_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="MDL")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class Bouquet(Base):
    """Каталог букетов (B2C-витрина)."""
    __tablename__ = "bouquets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    price_bani: Mapped[int] = mapped_column(Integer)
    image_url: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
