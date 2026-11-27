import pytest
import asyncio
import multiprocessing
import warnings

from src.config import Settings
from src.ingestion.components.reader import AgriDoclingReader
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider
from src.ingestion.pipeline import IngestionOrchestrator


# Fix for Python 3.14 multiprocessing resource tracker issue
multiprocessing.set_start_method('fork', force=True)

# Suppress ResourceWarning for unclosed transports from third-party HTTP clients
# (OllamaEmbedding, Weaviate) that don't always clean up connections properly
warnings.filterwarnings("ignore", category=ResourceWarning, message="unclosed transport")


@pytest.mark.asyncio
async def test_ingestion_pipeline():
    """Test the end-to-end ingestion pipeline with real components."""

    settings = Settings()
    doc_reader = AgriDoclingReader()

    async with await DockerWeaviateProvider.create_async(config=settings) as weaviate_provider:
        orchestrator = IngestionOrchestrator(
            config=settings,
            reader=doc_reader,
            store_provider=weaviate_provider,
        )

        nodes = await orchestrator.run(force_refresh=True)

        assert isinstance(nodes, list), "Pipeline should return a list of nodes"
        print(f"\n✅ Ingestion complete. {len(nodes)} nodes upserted into Weaviate.")


if __name__ == "__main__":
    asyncio.run(test_ingestion_pipeline())
