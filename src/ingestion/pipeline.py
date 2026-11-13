import logging
from typing import List
from llama_index.core.ingestion import DocstoreStrategy, IngestionCache, IngestionPipeline
from llama_index.core.schema import BaseNode
from llama_index.core.storage.docstore import SimpleDocumentStore

from src.ingestion.base.reader import BaseDocumentReader
from src.ingestion.base.store import BaseVectorStoreProvider
from src.ingestion.components.chunking import AgriMetadataSanitizer, build_docling_node_parser
from src.ingestion.components.reader import AgriDoclingReader
from src.ingestion.components.embeddings import build_qwen3_ollama_embedder
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider
from src.config import Settings

logger = logging.getLogger(__name__)


class IngestionOrchestrator:
    """End-to-end production ingestion orchestrator."""

    def __init__(
        self,
        config: Settings,
        reader: BaseDocumentReader,
        store_provider: BaseVectorStoreProvider,
    ) -> None:
        self.config = config
        self.reader = reader
        self.store_provider = store_provider

    async def run(self) -> List[BaseNode]:
        self.config.cache_dir.mkdir(parents=True, exist_ok=True)
        cache_path = self.config.cache_dir / "pipeline_cache.json"
        docstore_path = self.config.cache_dir / "docstore.json"

        # Load persistent cache & docstore for incremental upserts
        cache = (
            IngestionCache.from_persist_path(str(cache_path))
            if cache_path.exists()
            else IngestionCache()
        )
        docstore = (
            SimpleDocumentStore.from_persist_path(str(docstore_path))
            if docstore_path.exists()
            else SimpleDocumentStore()
        )

        documents = await self.reader.aload_documents(self.config.input_dir)
        if not documents:
            logger.warning("No documents found in %s. Exiting.", self.config.input_dir)
            return []

        node_parser = build_docling_node_parser(max_tokens=self.config.max_chunk_tokens)
        metadata_sanitizer = AgriMetadataSanitizer(domain_tag=self.config.domain_tag)
        embed_model = build_qwen3_ollama_embedder(self.config)

        async with self.store_provider as store:
            vector_store = store.get_vector_store()

            pipeline = IngestionPipeline(
                transformations=[
                    node_parser,
                    metadata_sanitizer,
                    embed_model,
                ],
                vector_store=vector_store,
                cache=cache,
                docstore=docstore,
                docstore_strategy=DocstoreStrategy.UPSERTS,
            )

            logger.info("Executing ingestion pipeline on %d documents...", len(documents))
            nodes = await pipeline.arun(documents=documents, show_progress=True)

            # Persist ingestion cache localling to disk at cache_path & docstore state after successful upsert
            pipeline.cache.persist(str(cache_path))      # persis ingestion
            docstore.persist(str(docstore_path))

            logger.info("Ingestion complete. %d nodes upserted into Weaviate.", len(nodes))
            return nodes


