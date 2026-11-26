"""
Celery tasks for document ingestion pipeline.
"""

import logging

from celery import Celery, signals

from src.config import settings
from src.services.ingestion.service import IngestionService
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider

logger = logging.getLogger(__name__)

# Global instances initialized at worker startup
_store_provider: DockerWeaviateProvider = None
_ingestion_service: IngestionService = None

# Build Redis URLs
broker_url = f"redis://{settings.redis_host}:{settings.redis_port}/{settings.redis_db}"
backend_url = f"redis://{settings.redis_host}:{settings.redis_port}/{settings.redis_db}"

# Create Celery App and point Celery to our running Redis broker instance and backend
celery_app = Celery(
    "agribuddy_ingestion",
    broker=broker_url,
    backend=backend_url,     # optional: stores task results/status in Redis
)

# Optional: Configure Celery settings to enforce JSON serialization for clean cross-process messaging
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)


@signals.worker_init.connect
def setup_worker(sender, **kwargs):
    """Initialize shared resources when Celery worker starts."""
    import asyncio

    async def _init():
        global _store_provider, _ingestion_service
        logger.info("Initializing Weaviate provider for Celery worker...")
        _store_provider = await DockerWeaviateProvider.create_async(settings)
        _ingestion_service = IngestionService(config=settings, store_provider=_store_provider)
        logger.info("Celery worker initialization complete")

    asyncio.run(_init())


@signals.worker_shutdown.connect
def cleanup_worker(sender, **kwargs):
    """Cleanup shared resources when Celery worker shuts down."""
    import asyncio

    async def _cleanup():
        global _store_provider
        if _store_provider:
            logger.info("Closing Weaviate provider for Celery worker...")
            await _store_provider.aclose()
            logger.info("Celery worker cleanup complete")

    asyncio.run(_cleanup())


@celery_app.task(name="ingestion.run_ingestion", bind=True, max_retries=3)
def run_ingestion_task(self, file_path: str = None) -> dict:
    """Celery task to run the document ingestion pipeline.

    This task is triggered by the file watcher when new or updated documents
    are detected in the handbooks directory. It uses the globally initialized
    IngestionService to process all documents in the configured input directory
    and upserts them into Weaviate.

    Args:
        self: bind=True passes the running task instance itself (self) as the first argument to your function
        file_path: Optional path to the specific file that triggered the task.
            If provided, used for logging purposes. The pipeline processes all
            documents in the input directory regardless.

    Returns:
        dict: Task result containing the number of nodes ingested and status.

    Raises:
        Exception: If ingestion fails at any stage.
    """
    import asyncio

    logger.info(f"Ingestion task triggered. File: {file_path or 'all files'}")

    async def _run_ingestion() -> dict:
        global _ingestion_service, _store_provider
        # Fallback initialization if worker_init didn't run
        fallback_init = False
        if _ingestion_service is None:
            logger.warning("Ingestion service not initialized, initializing now...")
            _store_provider = await DockerWeaviateProvider.create_async(settings)
            _ingestion_service = IngestionService(config=settings, store_provider=_store_provider)
            fallback_init = True
        result = await _ingestion_service.ingest_documents()
        # Close provider if we initialized it in this task
        if fallback_init and _store_provider:
            await _store_provider.aclose()
        return result

    try:
        result = asyncio.run(_run_ingestion())
        logger.info(f"Ingestion task completed successfully. {result['nodes_count']} nodes processed.")
        return {
            "status": result["status"],
            "nodes_count": result["nodes_count"],
            "file_path": file_path,
        }
    except Exception as exc:
        logger.error(f"Ingestion task failed: {exc}", exc_info=True)
        raise self.retry(exc=exc, countdown=10)
    finally:
        # Ensure event loop is properly closed to avoid resource warnings
        import asyncio
        try:
            loop = asyncio.get_event_loop()
            if not loop.is_closed():
                loop.close()
        except:
            pass
