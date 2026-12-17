import pytest
import warnings

from src.config import Settings
from src.ingestion.components.reader import AgriDoclingReader
from src.ingestion.components.chunking import build_docling_node_parser, NodeMetadataSanitizer
from src.ingestion.pipeline import ContentDeduplicator

# Suppress ResourceWarning for unclosed transports from third-party HTTP clients
warnings.filterwarnings("ignore", category=ResourceWarning, message="unclosed transport")


def test_chunking_flow():
    """Test the chunking flow: document reading -> chunking -> metadata sanitization -> deduplication.
    
    This test follows the same flow as test_ingestion_pipeline but stops after chunking,
    returning the nodes without embedding and vector store operations.
    """

    settings = Settings()
    doc_reader = AgriDoclingReader()

    # Step 1: Load documents from input directory
    documents = doc_reader.load_documents(settings.input_dir)
    
    assert len(documents) > 0, "Should load at least one document from input directory"
    print(f"\n✅ Loaded {len(documents)} document(s) from {settings.input_dir}")

    # Step 2: Build node parser for chunking
    node_parser = build_docling_node_parser(max_tokens=settings.max_chunk_tokens)
    
    # Step 3: Chunk documents into nodes
    nodes = node_parser.get_nodes_from_documents(documents)
    
    assert isinstance(nodes, list), "Chunking should return a list of nodes"
    assert len(nodes) > 0, "Should generate at least one node from documents"
    print(f"✅ Chunked documents into {len(nodes)} nodes")

    # Step 4: Sanitize node metadata
    node_metadata_sanitizer = NodeMetadataSanitizer(domain_tag=settings.domain_tag)
    sanitized_nodes = node_metadata_sanitizer(nodes)
    
    assert len(sanitized_nodes) == len(nodes), "Metadata sanitization should preserve node count"
    print(f"✅ Sanitized metadata for {len(sanitized_nodes)} nodes")

    # Step 5: Deduplicate nodes by content
    content_deduplicator = ContentDeduplicator()
    deduplicated_nodes = content_deduplicator(sanitized_nodes)
    
    assert isinstance(deduplicated_nodes, list), "Deduplication should return a list of nodes"
    assert len(deduplicated_nodes) <= len(sanitized_nodes), "Deduplication should not increase node count"
    print(f"✅ Deduplicated to {len(deduplicated_nodes)} unique nodes")

    # Verify node structure
    for node in deduplicated_nodes:
        assert node.text, "Node should have text content"
        print(f"Node content: {node.text}")
        assert node.metadata, "Node should have metadata"
        # Check for expected metadata fields from NodeMetadataSanitizer
        assert "domain" in node.metadata, "Node metadata should contain domain tag"
        assert isinstance(node.metadata["domain"], str), "Domain should be a string"

    print(f"\n✅ Chunking flow complete. {len(deduplicated_nodes)} nodes ready for embedding.")

    return deduplicated_nodes


if __name__ == "__main__":
    test_chunking_flow()
