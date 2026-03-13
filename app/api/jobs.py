import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.job import JobCreate, JobResponse
from app.services.job_service import (
    cancel_job,
    create_new_job,
    get_job,
    get_jobs,
    retry_job,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job_endpoint(
    job_data: JobCreate,
    db: Session = Depends(get_db),
) -> JobResponse:
    logger.info("Creating job of type %s", job_data.job_type)
    job = create_new_job(db=db, job_data=job_data)
    logger.info("Created job %s", job.id)
    return JobResponse.model_validate(job)


@router.get("/{job_id}", response_model=JobResponse)
def get_job_endpoint(
    job_id: UUID,
    db: Session = Depends(get_db),
) -> JobResponse:
    logger.info("Fetching job %s", job_id)
    job = get_job(db, job_id)

    if not job:
        logger.warning("Job %s not found", job_id)
        raise HTTPException(status_code=404, detail="Job not found")

    return JobResponse.model_validate(job)


@router.get("", response_model=List[JobResponse])
def list_jobs_endpoint(
    db: Session = Depends(get_db),
) -> List[JobResponse]:
    logger.info("Listing jobs")
    jobs = get_jobs(db)
    return [JobResponse.model_validate(job) for job in jobs]


@router.post("/{job_id}/retry", response_model=JobResponse)
def retry_job_endpoint(
    job_id: UUID,
    db: Session = Depends(get_db),
) -> JobResponse:
    logger.info("Retry requested for job %s", job_id)
    try:
        job = retry_job(db, job_id)
    except ValueError as e:
        logger.warning("Retry rejected for job %s: %s", job_id, e)
        raise HTTPException(status_code=400, detail=str(e)) from e

    if not job:
        logger.warning("Retry failed, job %s not found", job_id)
        raise HTTPException(status_code=404, detail="Job not found")

    logger.info("Job %s re-queued for retry", job.id)
    return JobResponse.model_validate(job)


@router.post("/{job_id}/cancel", response_model=JobResponse)
def cancel_job_endpoint(
    job_id: UUID,
    db: Session = Depends(get_db),
) -> JobResponse:
    logger.info("Cancel requested for job %s", job_id)
    try:
        job = cancel_job(db, job_id)
    except ValueError as e:
        logger.warning("Cancel rejected for job %s: %s", job_id, e)
        raise HTTPException(status_code=400, detail=str(e)) from e

    if not job:
        logger.warning("Cancel failed, job %s not found", job_id)
        raise HTTPException(status_code=404, detail="Job not found")

    logger.info("Job %s cancelled", job.id)
    return JobResponse.model_validate(job)