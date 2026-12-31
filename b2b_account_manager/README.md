# B2B Account Manager — каркас

Агент B2B Account-менеджера: CRM клиентов, заказы/абонементы,
рекламации и аналитика аккаунта.

## Модули
- `services/analytics.py` — GMV, средний чек, частота, NPS, CSAT, кредитный лимит.
- `models.py` / `db.py` — SQLAlchemy: Client, Order, Complaint.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST/GET | `/clients` | CRM клиентов |
| POST/GET | `/orders` | заказы/абонементы |
| POST/GET | `/complaints` | рекламации |
| POST | `/analytics/account` | GMV/средний чек/частота |
| POST | `/analytics/nps` `/analytics/csat` | удовлетворённость |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
