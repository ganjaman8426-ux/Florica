# Economist Agent — каркас

Агент-экономист: финансовое моделирование, региональное бюджетирование
и управление рисками.

## Модули
- `services/finance.py` — NPV, IRR, DPP, ROI, сценарии.
- `services/regional.py` — бюджетная эффективность, мультипликатор, чек-лист гранта.
- `services/risk.py` — инфляционные/валютные/регуляторные риски и хеджирование.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/finance/metrics` | NPV / IRR / DPP / ROI |
| POST | `/finance/scenarios` | оптимистичный/базовый/пессимистичный |
| POST | `/grant/efficiency` | бюджетная эффективность |
| POST | `/risk/assess` | риски + хеджирование |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
