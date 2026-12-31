# HR Agent — каркас

HR-агент FLORiCa: скрипты интервью, верификация личности и оценка кандидатов.

## Модули
- `services/interview.py` — скрипты интервью по ролям (флорист/водитель/…).
- `services/evaluation.py` — оценка по чек-листу + обязательная верификация.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| GET | `/scripts/{role}` | скрипт интервью |
| GET | `/roles` | список ролей |
| POST | `/evaluate` | оценка кандидата |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
