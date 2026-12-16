import pytest
import asyncio
import multiprocessing

from src.config import Settings
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider
from src.retrieval.service import RetrievalService


# Fix for Python 3.14 multiprocessing resource tracker issue
multiprocessing.set_start_method('fork', force=True)


# @pytest.mark.asyncio
async def test_retrieval_service():
    """Test the end-to-end retrieval service with real components."""

    settings = Settings()
    weaviate_provider = await DockerWeaviateProvider.create_async(config=settings)
    retrieval_service = RetrievalService(
        vector_store_provider=weaviate_provider,
        default_retriever_type="hybrid",
        similarity_top_k=15,
        hybrid_alpha=0.5,
        enable_query_processing=True,
        config=settings
    )

    # query = "natural farming techniques for soil health"
    query = "How do I prepare Jeevamrit"
    results = await retrieval_service.aretrieve(query)

    assert isinstance(results, list), "Retrieval should return a list of nodes"
    print(f"\n✅ Retrieval complete. {len(results)} documents retrieved for query: '{query}'. \n ")
    for i, node in enumerate(results):
        print(f"{i}) score: {node.score}, node_id: {node.node_id}, Text: {node.text} \n----------")
    
    # Clean up resources
    await retrieval_service.aclose()
    if weaviate_provider:
        await weaviate_provider.aclose()

if __name__ == "__main__":
    asyncio.run(test_retrieval_service())

