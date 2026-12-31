# Geographer / Logistics Agent — каркас

Агент географ/логист Florica: геопривязка заказов, зоны обслуживания,
скоринг и назначение подрядчиков, ETA и логистические надбавки.

## Модули
- `services/geo.py` — haversine, зоны, ETA, надбавки.
- `services/matching.py` — взвешенный скоринг и назначение.

## Зоны
- C_LUNGA_CORE (≤10 км), GAGAUZIA_NEAR (≤30 км), SOUTH_MD_EXT;
- supply-плечи: BARDAR_SUPPLY, CHISINAU_SUPPLY.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| GET | `/zones` | список зон |
| POST | `/geo/distance` | расстояние между точками |
| POST | `/geo/zone` | зона по координатам |
| POST | `/match` | подбор подрядчика |

## Скоринг (из ТЗ)
score = 0.35·(зона/время) + 0.25·SLA + 0.20·tier + 0.15·(цена/календарь) + 0.05·история.

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
