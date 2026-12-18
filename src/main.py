import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from llama_index.core.postprocessor import SentenceTransformerRerank

from src.config import settings
from src.retrieval.service import RetrievalService
from src.services.conversation.service import ConversationService
from src.api.routers import ingestion as ingestion_router
from src.api.routers import retrieval as retrieval_router
from src.services.ingestion.service import IngestionService
from src.api.routers import conversation as conversation_router
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider

logger = logging.getLogger(__name__)


# Global service instances
weaviate_provider: DockerWeaviateProvider = None
ingestion_service: IngestionService = None
retrieval_service: RetrievalService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    global weaviate_provider
    logger.info("Starting AgriBuddy API...")
    
    # Initialize shared resources
    weaviate_provider = await DockerWeaviateProvider.create_async(config=settings)
    
    # Initialize services with shared provider
    app.state.ingestion_service = IngestionService(config=settings, store_provider=weaviate_provider)
    app.state.retrieval_service = RetrievalService(
        vector_store_provider=weaviate_provider,
        default_retriever_type=settings.default_retriever_type,
        similarity_top_k=settings.retrieval_topk,
        hybrid_alpha=0.5,
        enable_query_processing=True,
        config=settings
    )
    reranker = SentenceTransformerRerank(
        model=settings.reranker_model_name,
        top_n=settings.rerank_topk,
    )
    app.state.reranker = reranker
    app.state.conversation_service = ConversationService(
        retrieval_service=app.state.retrieval_service,
        enable_query_rewrite=True,
        reranker=reranker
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
