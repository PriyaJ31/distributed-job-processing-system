import logging
import time
import traceback
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.logging_config import setup_logging
from app.core.redis_client import redis_client
from app.db.session import SessionLocal
from app.models.job import Job
from app.models.job_status import JobStatus


setup_logging()
logger = logging.getLogger(__name__)

QUEUE_NAME = "jobs_queue"


def process_job(db: Session, job: Job) -> None:
    logger.info("Processing job %s type=%s", job.id, job.job_type)

    job.status = JobStatus.in_progress.value
    db.commit()

    try:
        time.sleep(5)

        if job.payload and "force_fail" in job.payload:
            raise RuntimeError("Simulated job failure triggered by payload")

        job.status = JobStatus.completed.value
        job.error_message = None

        logger.info("Job %s completed", job.id)

    except Exception as e:
        job.status = JobStatus.failed.value
        job.error_message = str(e)

        logger.error("Job %s failed: %s", job.id, e)

    db.commit()


def worker_loop() -> None:
    logger.info("Worker started. Waiting for jobs...")

    while True:
        try:
            result = redis_client.blpop(QUEUE_NAME)
            logger.info("BLPOP returned: %s", result)

            if not result:
                continue

            _, job_id = result
            logger.info("Dequeued job_id: %s", job_id)

            db = SessionLocal()

            try:
                job = db.get(Job, UUID(job_id))
                logger.info("Loaded job from DB: %s", job)

                if not job:
                    logger.warning("Job %s not found", job_id)
                    continue

                if job.status != JobStatus.queued.value:
                    logger.warning(
                        "Skipping job %s because status is %s, not queued",
                        job.id,
                        job.status,
                    )
                    continue

                process_job(db, job)

            finally:
                db.close()

        except Exception as e:
            logger.exception("Worker loop error: %s", e)
            traceback.print_exc()


if __name__ == "__main__":
    worker_loop()