"""Retrieval service orchestrating document retrieval."""

import logging
from typing import List, Optional, Literal
from llama_index.core.schema import NodeWithScore

from src.config import Settings
from src.retrieval.retrievers.base_retriever import BaseRetriever
from src.retrieval.retrievers.vector_retriever import VectorRetriever
from src.retrieval.retrievers.hybrid_retriever import HybridRetriever
from src.retrieval.query_processor import QueryProcessor
from src.ingestion.base.store import BaseVectorStoreProvider
from src.utils.tracing import initialize_tracer
from src.utils.logging_config import setup_logging

tracer = initialize_tracer()
setup_logging()
logger = logging.getLogger(__name__)

RetrieverType = Literal["vector", "hybrid"]


class RetrievalService:
    """Service layer for document retrieval operations.
    
    This service provides a high-level interface for retrieving documents
    using different retrieval strategies (vector or hybrid).
    """

    def __init__(
        self,
        config: Settings,
        vector_store_provider: BaseVectorStoreProvider,
        default_retriever_type: RetrieverType = "hybrid",
        similarity_top_k: int = 15,
        hybrid_alpha: float = 0.5,
        enable_query_processing: bool = True,
    ) -> None:
        """Initialize the retrieval service.
        
        Args:
            vector_store_provider: Provider for the vector store connection
            default_retriever_type: Default retriever type ('vector' or 'hybrid')
            similarity_top_k: Default number of results to return
            hybrid_alpha: Alpha parameter for hybrid search (0.0-1.0)
            enable_query_processing: Whether to enable query preprocessing
        """
        self._vector_store_provider = vector_store_provider
        self._default_retriever_type = default_retriever_type
        self.similarity_top_k = similarity_top_k
        self._hybrid_alpha = hybrid_alpha
        self._enable_query_processing = enable_query_processing
        self.config = config

        self._query_processor = QueryProcessor(
            domain="agriculture",
            enable_expansion=enable_query_processing,
        )
        
        self._vector_retriever: Optional[VectorRetriever] = None
        self._hybrid_retriever: Optional[HybridRetriever] = None

    def _get_vector_retriever(self) -> VectorRetriever:
        """Get or create the vector retriever."""
        if self._vector_retriever is None:
            self._vector_retriever = VectorRetriever(
                vector_store_provider=self._vector_store_provider,
                similarity_top_k=self.similarity_top_k,
                config=self.config
            )
        return self._vector_retriever

    def _get_hybrid_retriever(self) -> HybridRetriever:
        """Get or create the hybrid retriever."""
        if self._hybrid_retriever is None:
            self._hybrid_retriever = HybridRetriever(
                config=self.config,
                vector_store_provider=self._vector_store_provider,
                similarity_top_k=self.similarity_top_k,
                alpha=self._hybrid_alpha,
            )
        return self._hybrid_retriever

    def _get_retriever(self, retriever_type: Optional[RetrieverType] = None) -> BaseRetriever:
        """Get the appropriate retriever based on type.
        
        Args:
            retriever_type: Type of retriever to use. If None, uses default.
            
        Returns:
            The requested retriever instance
        """
        if retriever_type is None:
            retriever_type = self._default_retriever_type
        
        if retriever_type == "vector":
            return self._get_vector_retriever()
        elif retriever_type == "hybrid":
            return self._get_hybrid_retriever()
        else:
            raise ValueError(f"Unknown retriever type: {retriever_type}")

    def retrieve(
        self,
        query: str,
        retriever_type: Optional[RetrieverType] = None,
        top_k: Optional[int] = None,
        alpha: Optional[float] = None,
        process_query: bool = True,
    ) -> List[NodeWithScore]:
        """Retrieve relevant documents for a query.
        
        Args:
            query: The query string
            retriever_type: Type of retriever to use ('vector' or 'hybrid')
            top_k: Number of results to return (overrides default)
            alpha: Alpha parameter for hybrid search (overrides default)
            process_query: Whether to preprocess the query
            
        Returns:
            List of retrieved nodes with scores
        """
        # Process query if enabled
        processed_query = self._query_processor.process(query) if process_query else query
        
        # Get retriever
        retriever = self._get_retriever(retriever_type)
        
        # Retrieve
        if retriever_type == "hybrid" or (retriever_type is None and self._default_retriever_type == "hybrid"):
            results = retriever.retrieve(processed_query, top_k=top_k, alpha=alpha)
        else:
            results = retriever.retrieve(processed_query, top_k=top_k)
        
        logger.info(
            "Retrieved %d documents for query '%s' using %s retriever",
            len(results),
            query,
            retriever_type or self._default_retriever_type,
        )
        
        return results

    @tracer.retriever(name="retrieval-service")
    async def aretrieve(
        self,
        query: str,
        retriever_type: Optional[RetrieverType] = None,
        top_k: Optional[int] = None,
        alpha: Optional[float] = None,
        process_query: bool = True,
    ) -> List[NodeWithScore]:
        """Asynchronously retrieve relevant documents for a query.
        
        Args:
            query: The query string
            retriever_type: Type of retriever to use ('vector' or 'hybrid')
            top_k: Number of results to return (overrides default)
            alpha: Alpha parameter for hybrid search (overrides default)
            process_query: Whether to preprocess the query
            
        Returns:
            List of retrieved nodes with scores
        """
        # Process query if enabled
        processed_query = self._query_processor.process(query) if process_query else query
        
        # Get retriever
        retriever = self._get_retriever(retriever_type)
        
        # Retrieve
        if retriever_type == "hybrid" or (retriever_type is None and self._default_retriever_type == "hybrid"):
            results = await retriever.aretrieve(processed_query, top_k=top_k, alpha=alpha)
        else:
            results = await retriever.aretrieve(processed_query, top_k=top_k)
        
        logger.info(
            "Async retrieved %d documents for query '%s' using %s retriever",
            len(results),
            query,
            retriever_type or self._default_retriever_type,
        )
        
        return results

    async def aclose(self) -> None:
        """Clean up resources held by the retrieval service and retrievers."""
        if self._vector_retriever is not None:
            await self._vector_retriever.aclose()
            self._vector_retriever = None
        if self._hybrid_retriever is not None:
            await self._hybrid_retriever.aclose()
            self._hybrid_retriever = None
