# Financial Agent — каркас

Финансовый менеджер: точный сплит-движок 38/30/18/14 (Decimal),
трёхсторонняя сверка и идемпотентность.

## Модули
- `services/split_engine.py` — сплит с остатком на платформу.
- `services/reconciliation.py` — MATCHED/MISMATCH/PENDING/DISPUTE.
- `services/cashflow.py` — денежные потоки + резерв.
- `services/financial.py` — обработка события заказа.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/split` | сплит заказа |
| POST | `/reconcile` | сверка |
| POST | `/cashflow` | денежные потоки |
| POST | `/split/validate` | проверка суммы долей |

## Правила
- точная десятичная арифметика (Decimal);
- остаток округления ±0.01 → платформа;
- idempotency_key: `split_{order_id}_v{version}`.

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
