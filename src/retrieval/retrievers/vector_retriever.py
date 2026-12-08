"""Vector-based similarity retriever using Weaviate."""

import logging
from typing import List, Optional
from llama_index.core.schema import NodeWithScore
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core.vector_stores.types import VectorStoreQueryMode

from src.config import Settings
from src.ingestion.base.store import BaseVectorStoreProvider
from src.retrieval.retrievers.base_retriever import BaseRetriever
from src.ingestion.components.embeddings import build_qwen3_ollama_embedder


logger = logging.getLogger(__name__)


class VectorRetriever(BaseRetriever):
    """Pure vector similarity search retriever.
    
    This retriever uses only vector embeddings to find similar documents.
    It's useful when semantic similarity is the primary concern.
    """

    def __init__(
        self,
        config: Settings,
        vector_store_provider: BaseVectorStoreProvider,
        similarity_top_k: int = 5,
    ) -> None:
        """Initialize the vector retriever.
        
        Args:
            vector_store_provider: Provider for the vector store connection
            similarity_top_k: Number of top results to return
        """
        self._vector_store_provider = vector_store_provider
        self._similarity_top_k = similarity_top_k
        self._retriever: Optional[VectorIndexRetriever] = None
        self.config = config

    async def _get_retriever(self) -> VectorIndexRetriever:
        """Get or create the LlamaIndex vector retriever."""
        if self._retriever is None:
            from llama_index.core import VectorStoreIndex
            
            embed_model = build_qwen3_ollama_embedder(self.config)
            vector_store = await self._vector_store_provider.get_async_vector_store()
            index = VectorStoreIndex.from_vector_store(vector_store, embed_model=embed_model)
            self._retriever = VectorIndexRetriever(
                index=index,
                similarity_top_k=self._similarity_top_k,
                embed_model=embed_model
            )
        return self._retriever

    async def retrieve(self, query: str, top_k: Optional[int] = None) -> List[NodeWithScore]:
        """Retrieve relevant nodes using vector similarity.

        Args:
            query: The query string to search for
            top_k: Override the default similarity_top_k if provided

        Returns:
            List of NodeWithScore objects containing retrieved nodes and their scores
        """
        retriever = await self._get_retriever()
        if top_k is not None:
            retriever.similarity_top_k = top_k

        logger.debug("Vector retrieval for query: '%s' with top_k=%d", query, retriever.similarity_top_k)
        return await retriever.aretrieve(query)

    async def aretrieve(self, query: str, top_k: Optional[int] = None) -> List[NodeWithScore]:
        """Asynchronously retrieve relevant nodes using vector similarity.
        
        Args:
            query: The query string to search for
            top_k: Override the default similarity_top_k if provided
            
        Returns:
            List of NodeWithScore objects containing retrieved nodes and their scores
        """
        retriever = await self._get_retriever()
        if top_k is not None:
            retriever.similarity_top_k = top_k
        
        logger.debug("Async vector retrieval for query: '%s' with top_k=%d", query, retriever.similarity_top_k)
        return await retriever.aretrieve(query)

    async def aclose(self) -> None:
        """Clean up resources including the embedding model HTTP client."""
        if self._retriever is not None:
            embed_model = self._retriever._embed_model
            if hasattr(embed_model, '_async_client') and embed_model._async_client is not None:
                await embed_model._async_client.close()
            self._retriever = None
