"""Base retriever interface for RAG system."""

from abc import ABC, abstractmethod
from typing import List, Optional
from llama_index.core.schema import NodeWithScore


class BaseRetriever(ABC):
    """Abstract base class for all retrievers in the RAG system.
    
    This interface defines the contract for retrieving relevant documents
    from the vector store based on a query.
    """

    @abstractmethod
    def retrieve(self, query: str, top_k: int = 5) -> List[NodeWithScore]:
        """Retrieve relevant nodes for a given query.

        Args:
            query: The query string to search for
            top_k: Number of top results to return

        Returns:
            List of NodeWithScore objects containing retrieved nodes and their scores
        """
        raise NotImplementedError

    @abstractmethod
    async def aretrieve(self, query: str,
                        top_k: Optional[int] = None,
                        alpha: Optional[int] = None
                        ) -> List[NodeWithScore]:
        """Asynchronously retrieve relevant nodes for a given query.

        Args:
            query: The query string to search for
            top_k: Override the default similarity_top_k if provided
            alpha: controls the relative weighting between vector search and sparse keyword search.
                    alpha = 1.0 -> Pure Vector Search, alpha = 0.0 > Pure Keyword Search

        Returns:
            List of NodeWithScore objects containing retrieved nodes and their scores
        """
        raise NotImplementedError

    async def aclose(self) -> None:
        """Clean up resources held by the retriever.
        
        This method should be called to close any open connections
        (e.g., embedding model HTTP clients).
        """
        pass
