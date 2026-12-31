# Community Manager — каркас

Агент комьюнити-менеджер: классификация комментариев по тональности,
генерация ответов в tone of voice бренда и эскалация сложных случаев.

## Модули
- `services/classify.py` — категория: positive / question / negative / spam.
- `services/reply.py` — шаблон ответа + флаг эскалации.
- `models.py` / `db.py` — SQLAlchemy: Comment.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/comments` | добавить комментарий (с классификацией) |
| GET | `/comments` `/comments/{id}` | список / комментарий |
| POST | `/comments/{id}/reply` | сгенерировать ответ |

## Категории
- positive → благодарность + открытый вопрос;
- question → ответ + ссылка на FAQ;
- negative → эмпатия + перевод в ЛС (эскалация при возвратах/юр. вопросах);
- spam → скрытие (без ответа, эскалация на модератора).

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
