import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.services.ingestion.service import IngestionService
from src.api.routers import ingestion as ingestion_router

logger = logging.getLogger(__name__)


# Global service instance
ingestion_service: IngestionService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    global ingestion_service
    logger.info("Starting AgriBuddy API...")
    ingestion_service = IngestionService()
    yield
    logger.info("Shutting down AgriBuddy API...")


app = FastAPI(
    title="AgriBuddy API",
    description="REST API for agricultural document ingestion and retrieval",
    version="1.0.0",
    lifespan=lifespan,
)

# Include routers
app.include_router(ingestion_router.router)


@app.get("/")
async def root():
    """Root endpoint to check API health."""
    return {"status": "healthy", "service": "AgriBuddy API"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}
