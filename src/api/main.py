import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.config import Settings
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider
from src.services.ingestion.service import IngestionService
from src.retrieval.service import RetrievalService
from src.api.routers import ingestion as ingestion_router
from src.api.routers import retrieval as retrieval_router
from src.api.routers import conversation as conversation_router

logger = logging.getLogger(__name__)


# Global service instances
settings: Settings = None
weaviate_provider: DockerWeaviateProvider = None
ingestion_service: IngestionService = None
retrieval_service: RetrievalService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    global settings, weaviate_provider, ingestion_service, retrieval_service
    logger.info("Starting AgriBuddy API...")
    
    # Initialize shared resources
    settings = Settings()
    weaviate_provider = await DockerWeaviateProvider.create_async(config=settings)
    
    # Initialize services with shared provider
    ingestion_service = IngestionService(config=settings, store_provider=weaviate_provider)
    retrieval_service = RetrievalService(
        vector_store_provider=weaviate_provider,
        default_retriever_type="hybrid",
        similarity_top_k=5,
        hybrid_alpha=0.5,
        enable_query_processing=True,
        config=settings
    )
    
    yield
    logger.info("Shutting down AgriBuddy API...")
    # Cleanup connections if needed
    if weaviate_provider:
        await weaviate_provider.aclose()


app = FastAPI(
    title="AgriBuddy API",
    description="REST API for agricultural document ingestion and retrieval",
    version="1.0.0",
    lifespan=lifespan,
)

# Include routers
app.include_router(ingestion_router.router)
app.include_router(retrieval_router.router)
app.include_router(conversation_router.router)


@app.get("/")
async def root():
    """Root endpoint to check API health."""
    return {"status": "healthy", "service": "AgriBuddy API"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}
