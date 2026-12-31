# Designer Agent — каркас

Автономный агент для обработки видео: анализ кадров (CV), наложение
дизайн-элементов (водяные знаки, титры, логотипы, плашки), AI Color Matching
и рендеринг (до 4K/8K, аппаратное ускорение).

## Модули
- `services/vision.py` — CV: детекция объектов/лиц/зон/сцен (заглушка).
- `services/design.py` — FFmpeg-наложение с учётом таймкода и зон интереса.
- `services/color.py` — AI Color Matching: доминирующие цвета + контрастный текст.
- `services/renderer.py` — FFmpeg-рендеринг до 4K/8K с HW-ускорением.
- `storage.py` — Google Drive: загрузка/выгрузка видео.
- `notifications.py` — email-нотификации (SMTP).
- `celery_app.py` — Celery-приложение (транспорт Redis).
- `tasks.py` — Celery-задача `process_video` (конвейер обработки).
- `db.py` / `models.py` — SQLAlchemy + реестр задач (`TaskRecord`).

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/tasks` | принять задачу на обработку |
| GET | `/tasks/{id}` | статус задачи |
| GET | `/tasks` | список задач |

## Запуск
```bash
pip install -r requirements.txt

# 1. Поднимите Redis (или docker run -p 6379:6379 redis)
# 2. Воркер (отдельный процесс — тяжёлая обработка изолирована):
celery -A app.celery_app worker -l info

# 3. API:
uvicorn app.main:app --reload   # Swagger: /docs
```

## Что доделать
- CV: детекция лиц/сцен/зон интереса реализована (эвристика); для точности — YOLO/Detectron.
