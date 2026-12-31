"""Celery-приложение: транспорт задач на Redis.

Брокер (очередь) и result-backend живут в разных БД Redis (0 и 1),
чтобы статусы не смешивались с очередью.
"""
from celery import Celery

celery_app = Celery(
    "designer_agent",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/1",
)

celery_app.conf.update(
    task_track_started=True,      # состояние STARTED в result-backend
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_ignore_result=False,     # хранить результат для GET /tasks/{id}
    worker_prefetch_multiplier=1,  # тяжёлые задачи — не захватывать пачкой
    include=["app.tasks"],          # регистрация задач в воркере
)
