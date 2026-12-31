# SMM Manager — каркас

Агент SMM-менеджер: адаптация видео под TikTok/Telegram, контент-план
и шаблоны взаимодействия с аудиторией.

## Модули
- `services/adapt.py` — адаптация: хук/хэштеги/9:16 (TikTok), текст/CTA/опрос (Telegram).
- `services/planning.py` — пиковое время публикаций.
- `services/audience.py` — шаблоны ответов и работа с негативом.
- `models.py` / `db.py` — SQLAlchemy: Post (контент-план).

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/adapt/tiktok` | адаптация под TikTok |
| POST | `/adapt/telegram` | адаптация под Telegram |
| POST/GET | `/posts` | контент-план |
| GET | `/posts/{id}` | публикация |
| GET | `/slots/{platform}` | пиковое время |
| GET | `/replies/{category}` | шаблон ответа |
| GET | `/negativity` | гайдлайны по негативу |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
