# Content Manager — каркас

Агент-контент-менеджер видеопроекта: планирование, материалы, SEO-метаданные,
постановка задач агенту-дизайнеру и контроль качества (SLA).

## Модули
- `services/metadata.py` — SEO: заголовки/описания/теги/таймкоды (шаблонно).
- `services/quality.py` — контроль качества: длительность, разрешение, элементы.
- `services/dispatch.py` — задача для агента-дизайнера (видео).
- `models.py` / `db.py` — SQLAlchemy: Project, ContentItem.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/projects` | создать проект |
| GET | `/projects` `/projects/{id}` | список / проект |
| POST | `/projects/{id}/items` | создать контент-единицу |
| GET | `/items/{id}` | контент-единица |
| POST | `/items/{id}/metadata` | сгенерировать SEO |
| POST | `/items/{id}/qc` | контроль качества |
| POST | `/items/{id}/dispatch` | задача агенту-дизайнеру |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
