"""Pydantic models and constants for node metadata properties."""

from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from enum import Enum


class WeaviateProperty(str, Enum):
    """Constants for Weaviate collection property names."""
    TEXT = "text"
    DOMAIN = "domain"
    SOURCE_FILE = "source_file"
    SECTION_HIERARCHY = "section_hierarchy"
    PAGE_NUMBER = "page_number"
    DOCUMENT_HASH = "document_hash"


class NodeMetadata(BaseModel):
    """Metadata schema for agricultural document nodes stored in Weaviate.

    This model validates the structure and constraints of node metadata
    before it is stored in the vector database.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
    )

    domain: str = Field(
        min_length=1,
        max_length=100,
        description="Domain tag for the document (e.g., 'agriculture')"
    )
    source_file: str = Field(
        min_length=1,
        max_length=500,
        description="Original file name of the document"
    )
    section_hierarchy: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Hierarchical section path joined by ' > '"
    )
    page_number: Optional[int] = Field(
        default=None,
        ge=1,
        description="Page number where the chunk originated (1-indexed)"
    )
    document_hash: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=128,
        description="Hash of the source document for deduplication"
    )

    @field_validator('section_hierarchy')
    @classmethod
    def validate_section_hierarchy(cls, v: Optional[str]) -> Optional[str]:
        """Validate section hierarchy format if provided."""
        if v is not None and not v.strip():
            return None
        return v
