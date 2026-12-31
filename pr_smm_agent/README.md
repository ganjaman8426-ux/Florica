# PR / SMM Strategist — каркас

PR/SMM-стратег по видеоконтенту: сценарии (TikTok/Shorts/YouTube),
production/designer brief и продвижение.

## Модуль
- `services/generator.py` — hook, сцены, бриф дизайнеру, продвижение, KPI, QA.

## Платформы
- TIKTOK / YOUTUBE_SHORTS — 9:16, короткие (4 сцены);
- YOUTUBE_LONG — 16:9, 5–12 мин (6 сцен).

## Endpoint
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/generate` | генерация стратегии ролика |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
