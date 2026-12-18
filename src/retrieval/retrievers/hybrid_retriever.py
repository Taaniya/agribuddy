"""Hybrid retriever combining vector search and BM25 keyword search."""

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


class HybridRetriever(BaseRetriever):
    """Hybrid retriever combining vector similarity and BM25 keyword search.
    
    This retriever uses Weaviate's hybrid search capabilities to combine:
    - Vector similarity search for semantic matching
    - BM25 keyword search for exact term matching
    
    The alpha parameter controls the balance between the two:
    - alpha = 0.0: Pure BM25 (keyword search only)
    - alpha = 0.5: Equal weight (default)
    - alpha = 1.0: Pure vector search
    """

    def __init__(
        self,
        config: Settings,
        vector_store_provider: BaseVectorStoreProvider,
        similarity_top_k: int = 5,
        alpha: float = 0.5
    ) -> None:
        """Initialize the hybrid retriever.
        
        Args:
            vector_store_provider: Provider for the vector store connection
            similarity_top_k: Number of top results to return
            alpha: Balance between vector (1.0) and BM25 (0.0) search. Default 0.5
        """
        self.config = config
        self._vector_store_provider = vector_store_provider
        self.similarity_top_k = similarity_top_k
        self._alpha = alpha
        self.retriever: Optional[VectorIndexRetriever] = None

    async def _get_retriever(self) -> VectorIndexRetriever:
        """Get or create the LlamaIndex hybrid retriever."""
        if self.retriever is None:
            from llama_index.core import VectorStoreIndex
            from llama_index.core.retrievers import VectorIndexRetriever
            
            vector_store = await self._vector_store_provider.get_async_vector_store()
            embed_model = build_qwen3_ollama_embedder(self.config)
            index = VectorStoreIndex.from_vector_store(vector_store, embed_model=embed_model)

            # Create base vector retriever with hybrid mode
            vector_retriever = VectorIndexRetriever(
                index=index,
                similarity_top_k=self.similarity_top_k,
                vector_store_query_mode=VectorStoreQueryMode.HYBRID,
                alpha=self._alpha,
                embed_model=embed_model
            )
            
            self.retriever = vector_retriever
        return self.retriever

    async def retrieve(self, query: str, top_k: Optional[int] = None, alpha: Optional[float] = None) -> List[NodeWithScore]:
        """Retrieve relevant nodes using hybrid search.
        
        Args:
            query: The query string to search for
            top_k: Override the default similarity_top_k if provided
            alpha: Override the default alpha if provided
            
        Returns:
            List of NodeWithScore objects containing retrieved nodes and their scores
        """
        retriever = await self._get_retriever()
        
        if top_k is not None:
            retriever.similarity_top_k = top_k
        if alpha is not None:
            retriever._alpha = alpha
        
        logger.debug(
            "Hybrid retrieval for query: '%s' with top_k=%d, alpha=%.2f",
            query,
            retriever.similarity_top_k,
            retriever._alpha,
        )
        return await retriever.aretrieve(query)

    async def aretrieve(self, query: str, top_k: Optional[int] = None,
                        alpha: Optional[float] = None) -> List[NodeWithScore]:
        """Asynchronously retrieve relevant nodes using hybrid search.
        
        Args:
            query: The query string to search for
            top_k: Override the default similarity_top_k if provided
            alpha: Override the default alpha if provided
            
        Returns:
            List of NodeWithScore objects containing retrieved nodes and their scores
        """
        retriever = await self._get_retriever()
        
        if top_k is not None:
            retriever.similarity_top_k = top_k
        if alpha is not None:
            retriever._alpha = alpha
        
        logger.debug(
            "Async hybrid retrieval for query: '%s' with top_k=%d, alpha=%.2f",
            query,
            retriever.similarity_top_k,
            retriever._alpha,
        )
        return await retriever.aretrieve(query)

    async def aclose(self) -> None:
        """Clean up resources including the embedding model HTTP client."""
        if self.retriever is not None:
            embed_model = self.retriever._embed_model
            if hasattr(embed_model, '_async_client') and embed_model._async_client is not None:
                await embed_model._async_client.close()
            self.retriever = None
