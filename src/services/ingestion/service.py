"""Ingestion service for handling document ingestion operations."""

import logging
import traceback
from typing import List, Dict, Any

from llama_index.core.schema import BaseNode

from src.config import Settings
from src.ingestion.components.reader import AgriDoclingReader
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider
from src.ingestion.pipeline import IngestionOrchestrator

logger = logging.getLogger(__name__)


class IngestionService:
    """Service class for managing document ingestion operations."""

    def __init__(self, config: Settings = None, store_provider: DockerWeaviateProvider = None):
        """
        Initialize the ingestion service.
        
        Args:
            config: Application settings. If None, loads from environment.
            store_provider: Pre-initialized vector store provider. If None, will be lazy-initialized.
        """
        self.config = config or Settings()
        self._reader = None
        self._store_provider = store_provider

    @property
    def reader(self) -> AgriDoclingReader:
        """Lazy initialization of document reader."""
        if self._reader is None:
            self._reader = AgriDoclingReader()
        return self._reader

    @property
    def store_provider(self) -> DockerWeaviateProvider:
        """Get vector store provider, lazy-initializing if not provided."""
        if self._store_provider is None:
            self._store_provider = DockerWeaviateProvider(config=self.config)
        return self._store_provider

    async def ingest_documents(self, file_path: str = None) -> Dict[str, Any]:
        """
        Execute the document ingestion pipeline.

        Args:
            file_path: Optional path to a specific file to ingest. If provided,
                only this file will be processed. If None, all documents in the
                input directory will be processed.

        Returns:
            Dictionary containing ingestion results including status,
            message, node count, and node data.

        Raises:
            Exception: If ingestion fails.
        """
        try:
            orchestrator = IngestionOrchestrator(
                config=self.config,
                reader=self.reader,
                store_provider=self.store_provider,
            )

            logger.info(f"Starting document ingestion for: {file_path or 'all files'}...")
            nodes = await orchestrator.run(file_path=file_path)
            
            # Convert nodes to serializable format
            nodes_data = self._serialize_nodes(nodes)

            # TODO: update message to already exists if the existing file is already indexed in VectorDB
            return {
                "status": "success",
                "message": f"Successfully ingested {len(nodes)} nodes",
                "nodes_count": len(nodes),
                "nodes": nodes_data,
            }

        except Exception as e:
            logger.error(f"Ingestion failed: {str(e)} \n Error trace: {traceback.print_exc()}", exc_info=True)
            raise

    def _serialize_nodes(self, nodes: List[BaseNode]) -> List[Dict[str, Any]]:
        """
        Convert nodes to serializable dictionary format.
        
        Args:
            nodes: List of BaseNode objects.
            
        Returns:
            List of serialized node dictionaries.
        """
        return [
            {
                "node_id": node.node_id,
                "text": node.text[:200] + "..." if len(node.text) > 200 else node.text,
                "metadata": node.metadata,
            }
            for node in nodes
        ]

    async def delete_collection(self) -> Dict[str, Any]:
        """
        Delete the Weaviate collection.
        
        This is a destructive operation that cannot be undone.
        Also clears the local cache and docstore files.
        
        Returns:
            Dictionary containing deletion results.
        
        Raises:
            Exception: If deletion fails.
        """
        try:
            await self.store_provider.delete_collection_async()
            
            # Clear local cache and docstore files
            cache_path = self.config.cache_dir / "pipeline_cache.json"
            docstore_path = self.config.cache_dir / "docstore.json"
            
            if cache_path.exists():
                cache_path.unlink()
                logger.info("Deleted pipeline cache file: %s", cache_path)
            
            if docstore_path.exists():
                docstore_path.unlink()
                logger.info("Deleted docstore file: %s", docstore_path)
            
            return {
                "status": "success",
                "message": f"Successfully deleted collection '{self.config.weaviate_collection_name}' and local cache",
                "collection_name": self.config.weaviate_collection_name,
            }
        except Exception as e:
            logger.error(f"Collection deletion failed: {str(e)} \n Error trace: {traceback.print_exc()}", exc_info=True)
            raise

    def get_status(self) -> Dict[str, Any]:
        """
        Get the current status of the ingestion system.
        
        Returns:
            Dictionary containing system configuration status.
        """
        return {
            "status": "ready",
            "input_dir": str(self.config.input_dir),
            "cache_dir": str(self.config.cache_dir),
            "weaviate_collection": self.config.weaviate_collection_name,
        }
