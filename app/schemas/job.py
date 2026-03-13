from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.job_status import JobStatus


class JobCreate(BaseModel):
    job_type: str = Field(..., min_length=1, max_length=50)
    payload: Optional[str] = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_type: str
    payload: Optional[str]
    status: JobStatus
    retry_count: int
    error_message: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]