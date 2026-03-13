import logging

from fastapi import FastAPI

import app.db.models  # noqa: F401
from app.api.health import router as health_router
from app.api.jobs import router as jobs_router
from app.core.config import settings
from app.core.logging_config import setup_logging
from app.db.base import Base
from app.db.session import engine


setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="A backend system for asynchronous job processing using FastAPI, Redis, and PostgreSQL.",
)

Base.metadata.create_all(bind=engine)

app.include_router(health_router)
app.include_router(jobs_router)

logger.info("FastAPI application initialized")


@app.get("/")
def root() -> dict[str, str]:
    logger.info("Root endpoint accessed")
    return {"message": f"{settings.app_name} API is running"}