# Localization Agent — каркас

Агент локализации: словарный перевод (RU/RO/EN/Gagauz), глоссарий
и контроль качества перевода.

## Модули
- `services/glossary.py` — глоссарий единой терминологии.
- `services/translator.py` — словарный перевод (плейсхолдеры сохраняются).
- `services/qa.py` — проверка плейсхолдеров, длины строк, пропусков.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| GET/POST | `/glossary` | глоссарий |
| POST | `/translate` | перевод текста |
| POST | `/translate/dict` | перевод словаря UI |
| POST | `/qa` | контроль качества |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Языки
ru (русский), ro (румынский), en (английский), gag (гагаузский).
