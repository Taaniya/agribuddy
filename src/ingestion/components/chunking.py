import json
import logging
from typing import Any, Dict, List

from docling.chunking import HybridChunker


from docling_core.transforms.serializer.base import (
    BaseDocSerializer,
    SerializationResult
)
from docling_core.types import DoclingDocument
from docling_core.types.doc import DocItemLabel, PictureItem
from docling_core.transforms.serializer.common import create_ser_result
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from docling_core.transforms.serializer.markdown import MarkdownParams, MarkdownPictureSerializer
from docling_core.transforms.chunker.hierarchical_chunker import ChunkingDocSerializer, ChunkingSerializerProvider

from llama_index.core.schema import BaseNode
from llama_index.node_parser.docling import DoclingNodeParser
from transformers import AutoTokenizer

from src.ingestion.base.node_transformer import BaseNodeTransformer
from src.ingestion.models.node_metadata import NodeMetadata, WeaviateProperty
from src.config import settings

logger = logging.getLogger(__name__)


class PictureWithOCRTextSerializer(MarkdownPictureSerializer):
    def serialize(
        self,
        *,
        item: PictureItem,
        doc_serializer: BaseDocSerializer,
        doc: DoclingDocument,
        **kwargs: Any,
    ) -> SerializationResult:
        # Pull the nested OCR text items that appear in the JSON export
        ocr_lines = []
        for child_ref in item.children:
            child = child_ref.resolve(doc)
            if hasattr(child, "text") and child.text.strip():
                ocr_lines.append(child.text.strip())
        text = "\n".join(ocr_lines)
        return create_ser_result(text=text, span_source=item)


# 2. Configure serializer to traverse inside PictureItems
class OCRPictureSerializerProvider(ChunkingSerializerProvider):
    def get_serializer(self, doc: DoclingDocument) -> BaseDocSerializer:
        return ChunkingDocSerializer(
            doc=doc,
            picture_serializer=PictureWithOCRTextSerializer(),
            params=MarkdownParams(
                # traverse_pictures=True,     # Extracts OCR text nested inside pictures. Disable this when overriding the picture serializer with a custom one.
                include_annotations=True    # Also includes VLM (Vision Language Model) descriptions if enabled
            )
        )


def build_docling_node_parser(max_tokens: int = 512) -> DoclingNodeParser:
    """Factory for Layout-aware DoclingNodeParser using HybridChunker"""

    hf_tokenizer = AutoTokenizer.from_pretrained(settings.chunking_tokenizer_model)
    tokenizer = HuggingFaceTokenizer(tokenizer=hf_tokenizer, max_tokens=max_tokens, use_fast=True)
    chunker = HybridChunker(tokenizer=tokenizer,
                            merge_peers=True,
                            always_emit_headings=False,
                            serializer_provider=OCRPictureSerializerProvider()
                            )
    return DoclingNodeParser(chunker=chunker)


class NodeMetadataSanitizer(BaseNodeTransformer):
    """
    Flattens nested Docling provenance metadata into Weaviate-compatible
    primitive types (str, int, float, bool) and injects domain tags.
    """

    domain_tag: str = settings.domain_tag

    def __call__(self, nodes: List[BaseNode], **kwargs: Any) -> List[BaseNode]:
        for node in nodes:
            # Build metadata using the Pydantic model
            metadata_dict = {
                WeaviateProperty.DOMAIN: self.domain_tag,
            }

            # Extract page number from Docling provenance items if available
            doc_items = node.metadata.get("doc_items", [])
            if doc_items and isinstance(doc_items, list):
                first_prov = doc_items[0].get("prov", [])
                if first_prov and isinstance(first_prov, list):
                    metadata_dict[WeaviateProperty.PAGE_NUMBER] = int(first_prov[0].get("page_no", 0))

            # Serialize headings list into a searchable string for BM25 hybrid boost
            headings = node.metadata.get("headings", [])
            if headings and isinstance(headings, list):
                headings_ = headings[-3:] if len(headings) > 3 else headings
                headings_str = " > ".join(str(h) for h in headings_)
                formatted_headings = self.format_headings(headings)
                metadata_dict[WeaviateProperty.SECTION_HIERARCHY] = formatted_headings
                # Prepend headings to node content for embeddings and contextualized content
                node.text = f"Section headings: \n{formatted_headings}\n\nContent:\n {node.text}"

            # Convert binary_hash or complex origin dicts safely
            origin = node.metadata.get("origin", {})
            if isinstance(origin, dict) and "binary_hash" in origin:
                metadata_dict[WeaviateProperty.DOCUMENT_HASH] = str(origin["binary_hash"])
                if "filename" in origin:
                    metadata_dict[WeaviateProperty.SOURCE_FILE] = origin["filename"]

            # Validate and create NodeMetadata model
            node_meta = NodeMetadata(**metadata_dict)
            clean_meta = node_meta.model_dump(exclude_none=True)

            # Preserve any remaining primitive metadata keys
            for key, value in node.metadata.items():
                if key not in clean_meta and isinstance(value, (str, int, float, bool)):
                    clean_meta[key] = value
                elif key not in clean_meta and value is not None:
                    # Fallback JSON serialization for complex structures
                    clean_meta[f"{key}_json"] = json.dumps(value, default=str)

            node.metadata = clean_meta
            # Exclude serialized JSON fields from LLM/Embedding context to save tokens
            node.excluded_embed_metadata_keys = [
                k for k in clean_meta if k.endswith("_json") or k == WeaviateProperty.DOCUMENT_HASH
            ]
            node.excluded_llm_metadata_keys = list(node.excluded_embed_metadata_keys)

        return nodes


    def format_headings(self, headings: List[str]) -> str:
        formatted_header = ""
        for level, heading in enumerate(headings):
            formatted_header += "  " * (level + 1) + f"H{level + 1}. " + f"{heading}\n"
        return formatted_header

