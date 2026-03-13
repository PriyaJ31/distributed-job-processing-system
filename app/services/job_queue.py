from app.core.redis_client import redis_client


QUEUE_NAME = "jobs_queue"


def enqueue_job(job_id: str) -> None:
    redis_client.rpush(QUEUE_NAME, job_id)