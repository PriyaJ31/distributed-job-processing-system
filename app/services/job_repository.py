from typing import List
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.job_status import JobStatus


def create_job(
    db: Session,
    job_type: str,
    payload: str | None,
) -> Job:
    job = Job(
        job_type=job_type,
        payload=payload,
        status=JobStatus.queued.value,
        retry_count=0,
        error_message=None,
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    return job


def get_job_by_id(db: Session, job_id: UUID) -> Job | None:
    return db.get(Job, job_id)


def list_jobs(db: Session) -> List[Job]:
    return db.query(Job).order_by(Job.created_at.desc()).all()


def update_job_for_retry(db: Session, job: Job) -> Job:
    job.status = JobStatus.retrying.value
    job.retry_count += 1
    job.error_message = None

    db.commit()
    db.refresh(job)

    return job

def cancel_job_record(db: Session, job: Job) -> Job:
    job.status = JobStatus.cancelled.value
    db.commit()
    db.refresh(job)
    return job