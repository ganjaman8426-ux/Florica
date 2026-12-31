# Procurement Agent — каркас

Агент по закупкам: реестр поставщиков, нормализация прайсов (MDL),
сравнение предложений, бюджетная доля и алерты.

## Модули
- `services/pricing.py` — нормализация валют, сравнение, бюджетная доля (≤30%).
- `services/alerts.py` — уточнения по прайсу, просрочка, RFQ-шаблон.
- `models.py` / `db.py` — SQLAlchemy: Supplier, Quote.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST/GET | `/suppliers` | реестр поставщиков |
| POST/GET | `/quotes` | прайсы (нормализация в MDL) |
| POST | `/pricing/compare` | сравнение предложений |
| POST | `/pricing/budget` | доля поставщика в смете |
| POST | `/pricing/price-change` | флаг изменения цены ±5% |
| POST | `/alerts/clarification` | черновик уточнения |
| GET | `/template/rfq` | шаблон запроса прайса |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
