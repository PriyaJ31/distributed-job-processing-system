from typing import List
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.job import Job
from app.models.job_status import JobStatus
from app.schemas.job import JobCreate
from app.services.job_queue import enqueue_job
from app.services.job_repository import (
    create_job,
    get_job_by_id,
    list_jobs,
    update_job_for_retry,
    cancel_job_record
)


def create_new_job(db: Session, job_data: JobCreate) -> Job:
    job = create_job(
        db=db,
        job_type=job_data.job_type,
        payload=job_data.payload,
    )

    enqueue_job(str(job.id))

    return job


def get_job(db: Session, job_id: UUID) -> Job | None:
    return get_job_by_id(db, job_id)


def get_jobs(db: Session) -> List[Job]:
    return list_jobs(db)


def retry_job(db: Session, job_id: UUID) -> Job | None:
    job = get_job_by_id(db, job_id)

    if not job:
        return None

    if job.status != JobStatus.failed.value:
        raise ValueError("Only failed jobs can be retried")

    if job.retry_count >= settings.job_max_retries:
        raise ValueError("Job has reached maximum retry limit")

    job = update_job_for_retry(db, job)

    job.status = JobStatus.queued.value
    db.commit()
    db.refresh(job)

    enqueue_job(str(job.id))

    return job

def cancel_job(db: Session, job_id: UUID) -> Job | None:
    job = get_job_by_id(db, job_id)

    if not job:
        return None

    if job.status != JobStatus.queued.value:
        raise ValueError("Only queued jobs can be cancelled")

    return cancel_job_record(db, job)