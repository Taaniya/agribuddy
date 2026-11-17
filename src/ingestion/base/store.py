from abc import abstractmethod
from contextlib import AbstractAsyncContextManager

from llama_index.core.vector_stores.types import BasePydanticVectorStore

class BaseVectorStoreProvider(AbstractAsyncContextManager):
    """Abstract lifecycle and connection manager for vector databases."""

    @abstractmethod
    def get_vector_store(self) -> BasePydanticVectorStore:
        """Return an initialized LlamaIndex Vector store instance"""
        raise NotImplementedError

    @abstractmethod
    def initialize_collection(self) -> None:
        """Initialize the vector database collection with the required schema.
        
        Creates the collection if it doesn't exist, ensuring all required
        properties and vectorizer configurations are set up correctly.
        """
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        """Gracefully closes database connection"""
        raise NotImplementedError

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Default async context manager exit."""
        self.close()


