"""Celery-задачи агента-дизайнера: тяжёлая обработка в воркере.

Статус и прогресс пишутся в БД (реестр задач), а по завершении или при
ошибке отправляется email-сигнал.
"""
from app import notifications, schemas, storage
from app.celery_app import celery_app
from app.db import update_task_record
from app.services import color, design, renderer, vision


@celery_app.task(name="designer_agent.process_video", bind=True)
def process_video(self, payload: dict) -> dict:
    """Полный конвейер: загрузка -> CV -> AI Color Matching -> дизайн -> рендер -> выгрузка."""
    req = schemas.TaskRequest(**payload)
    task_id = self.request.id
    notify = req.notify_email

    update_task_record(task_id, status="processing", progress=10.0)
    try:
        local = storage.download(req.source)
        detections = vision.analyze_frames(local)
        palette = color.match_palette(local)
        update_task_record(task_id, status="processing", progress=50.0)

        out = design.overlay_elements(
            local, [o.model_dump() for o in req.operations], detections, palette
        )
        out = renderer.render(out, req.output.model_dump())
        result_url = storage.upload(out)

        update_task_record(task_id, status="done", progress=100.0, result_url=result_url)
        if notify:
            notifications.send_email(
                notify,
                "Designer Agent: задача завершена",
                f"Ролик готов.\nРезультат: {result_url}\ntask_id={task_id}",
            )
        return {"result_url": result_url}
    except Exception as exc:  # noqa: BLE001
        update_task_record(task_id, status="failed", error=str(exc))
        if notify:
            notifications.send_email(
                notify,
                "Designer Agent: ошибка",
                f"Обработка не удалась.\nОшибка: {exc}\ntask_id={task_id}",
            )
        raise
