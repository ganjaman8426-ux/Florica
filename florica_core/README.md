# Florica Core API — этап 1 (REST + модели + JWT/RBAC)

Ядро серверного бэкенда поверх PostgreSQL-схемы florica_schema.sql.

## Модули
- `models.py` — 8 SQLAlchemy-моделей (roles, users, contractors, orders,
  escrow_accounts, transactions, order_reports, partner_referrals).
- `auth.py` — JWT-подобный токен (HMAC) + PBKDF2-хеширование паролей.
- `main.py` — REST API + RBAC (require_role).

## Endpoints
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`
- `POST/GET /api/v1/contractors`
- `POST/GET /api/v1/orders`

## Продакшн
Заменить `DATABASE_URL` на PostgreSQL, добавить pyjwt/bcrypt, Alembic-миграции.

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
