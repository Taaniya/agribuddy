import logging
from typing import List
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.core.ingestion import DocstoreStrategy, IngestionCache, IngestionPipeline
from llama_index.core.schema import BaseNode, TransformComponent
from llama_index.core.storage.docstore import SimpleDocumentStore

from src.config import Settings
from src.ingestion.base.reader import BaseDocumentReader
from src.ingestion.base.store import BaseVectorStoreProvider
from src.ingestion.base.node_transformer import BaseNodeTransformer
from src.ingestion.components.embeddings import build_qwen3_ollama_embedder
from src.ingestion.components.chunking import NodeMetadataSanitizer, build_docling_node_parser


logger = logging.getLogger(__name__)


class ContentDeduplicator(BaseNodeTransformer):
    """Deduplicates nodes by text content to prevent duplicate chunks from chunker."""
    
    def __call__(self, nodes: List[BaseNode], **kwargs) -> List[BaseNode]:
        seen_texts = set()
        deduplicated = []
        for node in nodes:
            text_key = node.text.strip()
            if text_key not in seen_texts:
                seen_texts.add(text_key)
                deduplicated.append(node)
        
        if len(deduplicated) < len(nodes):
            logger.info("Deduplicated %d nodes with identical text content", len(nodes) - len(deduplicated))
        
        return deduplicated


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

    async def run(self, force_refresh: bool = False, file_path: str = None) -> List[BaseNode]:
        """Run the document ingestion pipeline.

        Orchestrates the end-to-end ingestion process: reading documents,
        chunking, sanitizing metadata, embedding, and storing nodes in Weaviate.
        Uses persistent cache and docstore for incremental upserts to avoid
        reprocessing already-indexed documents.

        Args:
            force_refresh: If True, clears the local cache and docstore before
                ingestion to force reprocessing of all documents. Useful for
                testing or when the vector store has been manually cleared.
            file_path: Optional path to a specific file to ingest. If provided,
                only this file will be processed. If None, all documents in the
                input directory will be processed.

        Cache Files:
            cache_path: LlamaIndex's ingestion cache at
                <cache_dir>/pipeline_cache.json that tracks transformation
                results to avoid redundant processing.
            docstore_path: LlamaIndex's document store at
                <cache_dir>/docstore.json that stores document hashes and
                metadata for deduplication. Used with DocstoreStrategy.UPSERTS
                to skip already-processed documents.

        Returns:
            List of BaseNode objects that were successfully ingested into Weaviate.

        Raises:
            Exception: If document reading, transformation, embedding, or
                vector store operations fail.
        """
        self.config.cache_dir.mkdir(parents=True, exist_ok=True)
        cache_path = self.config.cache_dir / "pipeline_cache.json" # LlamaIndex's ingestion cache that tracks transformation results
        docstore_path = self.config.cache_dir / "docstore.json"

        # Load persistent cache & docstore for incremental upserts
        if force_refresh:
            # Clear existing cache to force fresh ingestion
            if cache_path.exists():
                cache_path.unlink()
                logger.info("Cleared pipeline cache for forced refresh")
            if docstore_path.exists():
                docstore_path.unlink()
                logger.info("Cleared docstore for forced refresh")
            cache = IngestionCache()
            docstore = SimpleDocumentStore()
        else:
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
        
        # Filter documents if a specific file_path is provided
        if file_path:
            from pathlib import Path
            target_path = Path(file_path).resolve()
            documents = [doc for doc in documents if Path(doc.metadata.get("file_path", "")).resolve() == target_path]
            if not documents:
                logger.warning(f"No documents found matching file_path: {file_path}")
                return []
            logger.info(f"Processing {len(documents)} document(s) matching file_path: {file_path}")
        
        if not documents:
            logger.warning("No documents found in %s. Exiting.", self.config.input_dir)
            return []

        node_parser = build_docling_node_parser(max_tokens=self.config.max_chunk_tokens)
        node_metadata_sanitizer = NodeMetadataSanitizer(domain_tag=self.config.domain_tag)
        content_deduplicator = ContentDeduplicator()
        embed_model: OllamaEmbedding = build_qwen3_ollama_embedder(self.config)

        vector_store = await self.store_provider.get_async_vector_store()

        pipeline = IngestionPipeline(
            transformations=[
                node_parser,
                node_metadata_sanitizer,
                content_deduplicator,
                embed_model,
            ],
            vector_store=vector_store,
            cache=cache,
            docstore=docstore,
            docstore_strategy=DocstoreStrategy.UPSERTS,
        )

        logger.info("Executing ingestion pipeline on %d documents...", len(documents))
        nodes = await pipeline.arun(documents=documents, show_progress=True)

        # Persist ingestion cache locally to disk at cache_path & docstore state after successful upsert
        pipeline.cache.persist(str(cache_path))      # persis ingestion
        docstore.persist(str(docstore_path))

        # Close embed model HTTP client to prevent resource leaks
        if hasattr(embed_model, '_async_client') and hasattr(embed_model._async_client, "_client"):
            await embed_model._async_client._client.aclose()

        elif hasattr(embed_model, '_client') and embed_model._client is not None:
            if hasattr(embed_model._client, 'close'):
                embed_model._client.close()

        logger.info("Ingestion complete. %d nodes upserted into Weaviate.", len(nodes))
        return nodes


