# Florist Agent — каркас

Агент по работе с флористами: жизненный цикл заказа, онбординг
и эскроу-расчёты по сплиту 38/30/18/14.

## Модули
- `services/payouts.py` — сплит сметы + условие разблокировки выплаты.
- `services/lifecycle.py` — переходы статусов, SLA-дедлайны, эскалация.
- `models.py` / `db.py` — SQLAlchemy: FloristProfile, OrderAssignment.

## Жизненный цикл
NEW → MATCHING → ACCEPTED → IN_PROGRESS → QC_PHOTO → READY_FOR_PICKUP → DELIVERED → SETTLED
(с ветками REJECTED/TIMEOUT/REWORK).

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST/GET | `/florists` | реестр флористов |
| POST/GET | `/assignments` | назначения заказов |
| POST | `/payouts/calculate` | сплит сметы |
| POST | `/payouts/escrow` | условие выплаты |
| POST | `/lifecycle/transition` | валидность перехода |
| POST | `/lifecycle/deadline` | SLA-дедлайн |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
