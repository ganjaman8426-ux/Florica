# Core Orchestrator — каркас

Центральный AI-оркестратор Florica: маршрутизация событий между агентами,
валидация сплита 38/30/18/14 и эскроу-гейты.

## Модули
- `services/split.py` — сплит сметы + условие эскроу.
- `services/router.py` — матрица маршрутизации событий.
- `services/orchestrator.py` — OrchestratorDecision.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/decide` | решение по событию |
| POST | `/split/calculate` | сплит сметы |
| POST | `/split/validate` | валидация EscrowSplit |

## Сплит (валидируется строго)
флорист 38% + поставщик 30% + логистика 18% + платформа 14% = 100%;
логистика 18% = водители 8% + холодовая цепь 10%.

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
