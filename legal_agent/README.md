# Legal Agent — каркас

Агент-юрист/комплаенс: проверка договоров, авторских прав и соответствия
законодательству и правилам платформ. Stateless (тексты не сохраняются).

## Модули
- `services/contract.py` — проверка договоров (риски + отсутствующие разделы).
- `services/copyright.py` — авторские права (источники ассетов, ИИ-контент).
- `services/compliance.py` — реклама/18+/спам по платформам.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/review/contract` | проверка договора |
| POST | `/review/copyright` | проверка ассетов |
| POST | `/review/compliance` | проверка контента |

## Отчёт (светофор риска)
- verdict: green / yellow / red;
- findings: фрагмент → тип → уровень → объяснение;
- recommendations: готовые правки;
- missing_data: что уточнить (юрисдикция, роль, платформа).

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

⚠️ Дисклеймер: агент не даёт официальных юридических заключений.
