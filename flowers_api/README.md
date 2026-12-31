# Flower Design API — каркас

FastAPI-каркас с тремя endpoint'ами и Pydantic-валидацией. Готов к запуску:
эндпоинты отвечают валидным JSON, а «тяжёлая» логика (детекция, ControlNet)
оставлена заглушками с пометками TODO.

## Endpoints

| Метод | Путь | Что делает |
| --- | --- | --- |
| GET | `/health` | проверка живости |
| POST | `/analyze` | обработка изображения (OpenCV): палитра, размеры, детекция контуров и подсчёт элементов |
| POST | `/generate` | генерация через ControlNet (SD) — заглушка, TODO |
| POST | `/estimate` | расчёт сметы с комиссией платформы — готово |

Swagger-документация доступна после запуска: `http://127.0.0.1:8000/docs`

## Запуск

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Примеры запросов

### /estimate

```bash
curl -X POST http://127.0.0.1:8000/estimate \
  -H "Content-Type: application/json" \
  -d '{"items":[{"name":"tulip","quantity":21},{"name":"greenery","quantity":3},{"name":"work_hour","quantity":1}],"commission_percent":15}'
```

### /analyze

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"image_base64":"<base64 изображения>"}'
```

## Что доделать

- `services/analyze.py` — детекция контуров реализована; для продакшена замените на ML-модель (YOLO/Detectron/SAM).
- `services/generate.py` — включить ControlNet (раскомментировать `_load_pipeline`).
- `config.py` — заполнить реальный прайс-лист и идентификаторы моделей.
- `db.py` — заменить `DatabaseStub` на SQLAlchemy / PostgreSQL.
