"""Алерты: уточнения по прайсу, просрочка, RFQ-шаблон."""
from datetime import datetime

from app import config


def missing_fields(quote: dict) -> list[str]:
    fields: list[str] = []
    if not quote.get("moq"):
        fields.append("минимальный объём заказа (MOQ)")
    if not quote.get("valid_until"):
        fields.append("срок действия цены")
    if not quote.get("availability"):
        fields.append("наличие / дата срезки")
    return fields


def clarification_draft(supplier_name: str, missing: list[str]) -> str:
    lines = [
        f"Уважаемый поставщик «{supplier_name}»,",
        "Благодарим за прайс-лист. Для включения в реестр уточните, пожалуйста:",
        *[f"- {m};" for m in missing],
        "С уважением, отдел закупок Florica (zakupki@florica.com)",
    ]
    return "\n".join(lines)


def is_stale(received_at: datetime, category: str, now: datetime | None = None) -> dict:
    now = now or datetime.now()
    age_days = (now - received_at).days
    limit = config.STALE_DAYS.get(category, 30)
    return {"age_days": age_days, "limit_days": limit, "stale": age_days > limit}


def rfq_template() -> dict:
    body = (
        "Здравствуйте!\n"
        "Команда платформы-агрегатора Florica (г. Чадыр-Лунга) обновляет реестр поставщиков "
        "и собирает актуальные оптовые прайс-листы.\n\n"
        "Пожалуйста, направьте прайс-лист (XLSX, CSV или PDF) с указанием:\n"
        "1. Стоимости за единицу (MDL) и кратности упаковки.\n"
        "2. Минимального объёма заказа (MOQ).\n"
        "3. Условий и стоимости доставки до г. Чадыр-Лунга.\n"
        "4. Срока действия прайса и дат срезки.\n"
        "5. Условий оплаты и замены брака.\n\n"
        "С уважением, отдел закупок Florica (zakupki@florica.com)"
    )
    return {"subject": config.RFQ_SUBJECT, "body": body}


def po_draft(supplier_name: str, items: list[dict], delivery_to: str = "г. Чадыр-Лунга") -> str:
    """Проект заказа (PO) для утверждения координатором."""
    lines = [f"Проект заказа (PO) — {supplier_name}", ""]
    for it in items:
        lines.append(
            f"- {it.get('name')}: {it.get('quantity')} шт. × {it.get('unit_price_mdl')} MDL"
        )
    lines += ["", f"Доставка: {delivery_to}.", "Требуется утверждение координатора."]
    return "\n".join(lines)
