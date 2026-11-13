import logging
from typing import Optional
import weaviate
from weaviate import WeaviateClient, WeaviateAsyncClient
from weaviate.connect import ConnectionParams
from weaviate.classes.config import Configure, DataType, Property
from llama_index.vector_stores.weaviate import WeaviateVectorStore

from src.ingestion.base.store import BaseVectorStoreProvider
from src.config import Settings

logger = logging.getLogger(__name__)


class DockerWeaviateProvider(BaseVectorStoreProvider):
    """Manages Weaviate v4 Docker Compose connection and collection schema."""

    def __init__(self, config: Settings) -> None:
        self._config = config
        self._client: Optional[WeaviateClient] = None
        self._async_client: Optional[WeaviateAsyncClient] = None

    def __enter__(self) -> "DockerWeaviateProvider":
        logger.info(
            "Connecting to Weaviate at %s:%d (gRPC: %d)...",
            self._config.weaviate_http_host,
            self._config.weaviate_http_port,
            self._config.weaviate_grpc_port,
        )
        self._client = weaviate.connect_to_local(
            host=self._config.weaviate_http_host,
            port=self._config.weaviate_http_port,
            grpc_port=self._config.weaviate_grpc_port,
        )
        if not self._client.is_ready():
            raise ConnectionError("Weaviate instance is not ready.")
        self.ensure_schema()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    async def __aenter__(self) -> "DockerWeaviateProvider":
        """Async context manager entry."""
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
        # After instantiating the connection, call connect() to connect to the server
        await self._async_client.connect()

        async with weaviate.use_async_with_local() as async_client:
            # The async context manager automatically connects and disconnects
            if not await async_client.is_ready():
                raise ConnectionError("Weaviate async instance is not ready.")
        await self.ensure_schema_async()
        return self


    def ensure_schema(self) -> None:
        if self._client is None:
            raise RuntimeError("Weaviate sync client is not connected.")

        collection_name = self._config.weaviate_collection_name

        if self._client.collections.exists(collection_name):
            logger.info("Weaviate collection '%s' already exists.", collection_name)
            return

        logger.info("Creating Weaviate collection '%s'...", collection_name)
        self._client.collections.create(
            name=collection_name,
            vectorizer_config=Configure.Vectorizer.none(),
            properties=[
                Property(name="text", data_type=DataType.TEXT),
                Property(name="domain", data_type=DataType.TEXT),
                Property(name="source_file", data_type=DataType.TEXT),
                Property(name="section_hierarchy", data_type=DataType.TEXT),
                Property(name="page_number", data_type=DataType.INT),
                Property(name="document_hash", data_type=DataType.TEXT),
            ],
        )

    async def ensure_schema_async(self) -> None:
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
            properties=[
                Property(name="text", data_type=DataType.TEXT),
                Property(name="domain", data_type=DataType.TEXT),
                Property(name="source_file", data_type=DataType.TEXT),
                Property(name="section_hierarchy", data_type=DataType.TEXT),
                Property(name="page_number", data_type=DataType.INT),
                Property(name="document_hash", data_type=DataType.TEXT),
            ],
        )


    def get_vector_store(self) -> WeaviateVectorStore:
        if self._client is None and self._async_client is None:
            raise RuntimeError("Weaviate client is not connected.")
        return WeaviateVectorStore(
            weaviate_client=self._client or self._async_client,
            index_name=self._config.weaviate_collection_name,
            text_key="text",
        )

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._async_client is not None:
            logger.info("Closing Weaviate async client connection.")
            await self._async_client.close()
            self._async_client = None

    def close(self) -> None:
        if self._client is not None:
            logger.info("Closing Weaviate client connection.")
            self._client.close()
            self._client = None

