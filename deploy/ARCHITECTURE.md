# Архитектурный план деплоя FLORiCa

## 1. Обзор топологии

```
                        [ Internet ]
                             │
                    [ Nginx :80/:443 ]  ← единственная точка входа (SSL)
                             │
              ┌──────────────┼──────────────────┐
              │              │                  │
        /api/v1/*     /grafana/          (внутр. сервисы)
              │              │                  │
        [florica_core]   [grafana]        [orchestrator + агенты]
              │              │                  │
        [PostgreSQL]    [Alloy]─метрики─►[Grafana]
              │              │
        [Redis Streams]◄─────┘  (события заказов/эскроу/платежей)
```

## 2. Слои

### Инфраструктура (общая)
| Сервис | Роль |
|---|---|
| **nginx** | reverse proxy, SSL-терминация, наружу 80/443 |
| **postgres** | основное хранилище (florica_core + финансовый контур, схема t488) |
| **redis** | Redis Streams — события заказов/эскроу/платежей/уведомлений |
| **alloy** | Grafana Alloy — сбор метрик со всех сервисов |
| **grafana** | дашборды (через /grafana/) |

### Ядро (постоянное состояние)
| Сервис | БД | Назначение |
|---|---|---|
| **florica_core** | PostgreSQL | REST API, JWT/RBAC, заказы, каталог, вебхуки, outbox, E2E |
| **financial_agent** | PostgreSQL (логика) | сплит 38/30/18/14, сверка, эскроу |
| **posta_integration** | PostgreSQL | доставка Poșta Moldovei (тарифы, трекинг, tenant) |

### Агенты (логика/принятие решений, низкий трафик)
19 агентов (flowers_api … hr_agent) + orchestrator — stateless/FastAPI,
внутренние, без проброса портов. Для первого запуска используют встроенный
SQLite (эпhemeral); миграция на PostgreSQL — следующий этап.

## 3. Сетевые потоки

- Наружу: **только 80/443** (nginx). Всё остальное — изолированная bridge-сеть `florica-net`.
- Внутренние сервисы общаются по именам контейнеров (`app`, `postgres`, `redis`, `financial_agent`…).
- События: `florica:orders` / `florica:escrow` / `florica:payments:events` / `florica:reports` / `florica:notifications`.

## 4. Поток заказа (сквозной)

```
заказ (florica_core) → вебхук оплаты (подпись/идемпотентность)
  → outbox → Redis Streams → financial_agent (сплит 38/30/18/14)
  → florist_agent (сборка) → qa_agent (QC-гейт) → escrow release
  → posta_integration (доставка/трекинг) → уведомления
```

## 5. Переменные окружения (единый .env)

Все секреты — в `deploy/.env`, передаются через `environment` в compose.
Ключевые: `POSTGRES_PASSWORD`, `JWT_SECRET`, `GRAFANA_PASSWORD`,
`GRAFANA_CLOUD_USER/API_KEY` (для Alloy), при необходимости `REDIS_URL`.
