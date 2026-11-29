import threading
from typing import Optional

from fastapi import BackgroundTasks

from core.config import JOB_QUEUE_BACKEND, JOB_QUEUE_NAME, REDIS_URL
from core.logger import get_logger

logger = get_logger(__name__)


def get_queue_backend() -> str:
    if JOB_QUEUE_BACKEND == "inline":
        return "inline"
    if JOB_QUEUE_BACKEND == "redis" or (JOB_QUEUE_BACKEND == "auto" and bool(REDIS_URL)):
        return "redis"
    return "inline"


def _run_inline(user_id: int, unique_id: str, optimization_objective: str, background_tasks: Optional[BackgroundTasks]) -> dict:
    from api.training import run_pipeline

    if background_tasks is not None:
        background_tasks.add_task(run_pipeline, user_id, unique_id, optimization_objective)
    else:
        t = threading.Thread(
            target=run_pipeline,
            args=(user_id, unique_id, optimization_objective),
            daemon=True,
        )
        t.start()
    return {"backend": "inline", "queue": "in-process", "job_id": unique_id}


def enqueue_training_job(
    user_id: int,
    unique_id: str,
    optimization_objective: str = "revenue",
    background_tasks: Optional[BackgroundTasks] = None,
) -> dict:
    """Enqueue ML training onto Redis/RQ when configured, or fall back to in-process execution."""
    backend = get_queue_backend()
    if backend == "redis":
        if not REDIS_URL:
            raise RuntimeError("JOB_QUEUE_BACKEND='redis' requires REDIS_URL to be configured")
        try:
            from redis import Redis
            from rq import Queue

            conn = Redis.from_url(REDIS_URL)
            queue = Queue(JOB_QUEUE_NAME, connection=conn)
            rq_job = queue.enqueue(
                "api.training.run_pipeline",
                user_id,
                unique_id,
                optimization_objective,
                job_id=unique_id,
                job_timeout="30m",
            )
            logger.info(f"Enqueued training job {unique_id} to Redis queue '{JOB_QUEUE_NAME}'")
            return {"backend": "redis", "queue": JOB_QUEUE_NAME, "job_id": rq_job.id}
        except Exception as exc:
            if JOB_QUEUE_BACKEND == "redis":
                raise
            logger.warning(f"Redis queue unavailable ({exc}); falling back to inline background task")

    return _run_inline(user_id, unique_id, optimization_objective, background_tasks)


def get_queue_status() -> dict:
    backend = get_queue_backend()
    info = {
        "backend": backend,
        "queue_name": JOB_QUEUE_NAME,
        "redis_configured": bool(REDIS_URL),
        "queued_count": 0,
        "started_count": 0,
        "failed_count": 0,
        "workers": 0,
    }
    if backend == "redis" and REDIS_URL:
        try:
            from redis import Redis
            from rq import Queue, Worker

            conn = Redis.from_url(REDIS_URL)
            queue = Queue(JOB_QUEUE_NAME, connection=conn)
            info["queued_count"] = queue.count
            info["started_count"] = queue.started_job_registry.count
            info["failed_count"] = queue.failed_job_registry.count
            info["workers"] = len(Worker.all(queue=queue))
        except Exception as exc:
            info["error"] = str(exc)
    return info
