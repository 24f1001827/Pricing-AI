"""Dedicated external RQ worker process for ML training and optimization jobs."""
from redis import Redis
from rq import Queue, Worker

from core.config import JOB_QUEUE_NAME, REDIS_URL, validate_runtime_config
from core.database import ensure_schema
from core.logger import get_logger

logger = get_logger(__name__)


def main() -> None:
    validate_runtime_config()
    ensure_schema()
    if not REDIS_URL:
        raise RuntimeError("REDIS_URL must be configured to run the external job worker")

    conn = Redis.from_url(REDIS_URL)
    queue = Queue(JOB_QUEUE_NAME, connection=conn)
    logger.info(f"Starting RQ worker on queue '{JOB_QUEUE_NAME}'")
    worker = Worker([queue], connection=conn)
    worker.work(with_scheduler=False)


if __name__ == "__main__":
    main()
