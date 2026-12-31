# Poșta Moldovei Integration — каркас

Интеграция доставки: расчёт стоимости, трекинг, multi-tenant (tenant_id).

## Модули
- `services/pricing.py` — тарифы (база + вес + км + термо + хрупкость).
- `services/tracking.py` — статусы и переходы отправлений.
- `models.py` — Shipment с tenant_id (логическая изоляция).

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/pricing/calculate` | расчёт стоимости |
| POST | `/shipments` | создать отправление |
| GET | `/shipments?tenant_id=` | список по tenant |
| POST | `/shipments/{id}/status` | сменить статус |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
