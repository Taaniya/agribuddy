import logging
from typing import Optional
import weaviate
from weaviate import WeaviateAsyncClient
from weaviate.connect import ConnectionParams
from weaviate.classes.config import Configure, DataType, Property, VectorDistances
from llama_index.vector_stores.weaviate import WeaviateVectorStore

from src.ingestion.base.store import BaseVectorStoreProvider
from src.ingestion.models.node_metadata import WeaviateProperty
from src.config import Settings

logger = logging.getLogger(__name__)


class DockerWeaviateProvider(BaseVectorStoreProvider):
    """Manages Weaviate v4 Docker Compose connection and collection schema."""

    def __init__(self, config: Settings) -> None:
        self._config = config
        self._async_client: Optional[WeaviateAsyncClient] = None
        self._connected = False

    @classmethod
    async def create_async(cls, config: Settings) -> "DockerWeaviateProvider":
        """Factory method to create provider with async client initialized."""
        instance = cls(config)
        await instance._connect_async()
        return instance


    async def _connect_async(self) -> None:
        """Establish asynchronous Weaviate connection."""
        if self._connected:
            return
        logger.info(
            "Connecting to Weaviate async at %s:%d (gRPC: %d)...",
            self._config.weaviate_http_host,
            self._config.weaviate_http_port,
            self._config.weaviate_grpc_port,
        )
        self._async_client = weaviate.WeaviateAsyncClient(
        connection_params=ConnectionParams.from_params(
            http_host=self._config.weaviate_http_host,
            http_port=self._config.weaviate_http_port,
            http_secure=False,
            grpc_host=self._config.weaviate_http_host,
            grpc_port=self._config.weaviate_grpc_port,
            grpc_secure=False,
        )
        )
        await self._async_client.connect()

        if not await self._async_client.is_ready():
            raise ConnectionError("Weaviate async instance is not ready.")
        await self.initialize_collection_async()
        self._connected = True

    async def __aenter__(self) -> "DockerWeaviateProvider":
        """Async context manager entry - ensures connection is established."""
        if not self._connected:
            await self._connect_async()
        return self



    async def initialize_collection_async(self) -> None:
        """Asynchronously initialize the Weaviate collection with the required schema.
        
        Creates the collection if it doesn't exist, configuring it with:
        - No built-in vectorizer (external embeddings will be used)
        - Properties for text, domain, source_file, section_hierarchy, page_number, and document_hash
        
        Raises:
            RuntimeError: If the async client is not connected.
        """
        if self._async_client is None:
            raise RuntimeError("Weaviate async client is not connected.")

        collection_name = self._config.weaviate_collection_name

        if await self._async_client.collections.exists(collection_name):
            logger.info("Weaviate collection '%s' already exists.", collection_name)
            return

        logger.info("Creating Weaviate collection '%s'...", collection_name)
        await self._async_client.collections.create(
            name=collection_name,
            vectorizer_config=Configure.Vectorizer.none(),
            vector_index_config=Configure.VectorIndex.hnsw(
                distance_metric=VectorDistances.COSINE,
                quantizer=Configure.VectorIndex.Quantizer.none(),
            ),
            inverted_index_config=Configure.inverted_index(
                bm25_b=0.75,
                bm25_k1=1.2,
                index_property_length=True,
                index_timestamps=False,
                stopwords_preset=None,
            ),
            properties=[
                Property(name=WeaviateProperty.TEXT, data_type=DataType.TEXT,
                         skip_vectorization=False, index_filterable=True, index_searchable=True),
                Property(name=WeaviateProperty.DOMAIN, data_type=DataType.TEXT,
                         skip_vectorization=True, index_filterable=True, index_searchable=True),
                Property(name=WeaviateProperty.SOURCE_FILE, data_type=DataType.TEXT,
                         skip_vectorization=True, index_filterable=True, index_searchable=False),
                Property(name=WeaviateProperty.SECTION_HIERARCHY, data_type=DataType.TEXT,
                         skip_vectorization=True, index_filterable=True, index_searchable=True),
                Property(name=WeaviateProperty.PAGE_NUMBER, data_type=DataType.INT,
                         skip_vectorization=True, index_filterable=True, index_searchable=False),
                Property(name=WeaviateProperty.DOCUMENT_HASH, data_type=DataType.TEXT,
                         skip_vectorization=True, index_filterable=True, index_searchable=False),
            ],
        )
        logger.info(f"Successfully created collection: {collection_name} in Weaviate.")



    async def get_async_vector_store(self) -> WeaviateVectorStore:
        """Get the vector store with async client."""
        if self._async_client is None:
            await self._connect_async()
        # Ensure collection exists before returning vector store
        await self.initialize_collection_async()
        return WeaviateVectorStore(
            weaviate_client=self._async_client,
            index_name=self._config.weaviate_collection_name,
            text_key=WeaviateProperty.TEXT,
        )

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._async_client is not None:
            logger.info("Closing Weaviate async client connection.")
            await self._async_client.close()
            self._async_client = None


    async def delete_collection_async(self) -> None:
        """Asynchronously delete the Weaviate collection.
        
        Deletes the collection if it exists. This is a destructive operation
        that cannot be undone.
        
        Raises:
            RuntimeError: If the async client is not connected.
        """
        if self._async_client is None:
            raise RuntimeError("Weaviate async client is not connected.")

        collection_name = self._config.weaviate_collection_name

        if not await self._async_client.collections.exists(collection_name):
            logger.info("Weaviate collection '%s' does not exist.", collection_name)
            return

        logger.info("Deleting Weaviate collection '%s'...", collection_name)
        await self._async_client.collections.delete(collection_name)
        logger.info("Weaviate collection '%s' deleted successfully.", collection_name)


