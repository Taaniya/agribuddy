from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from llama_index.core.schema import Document

class BaseDocumentReader(ABC):
    """Abstract interface for document ingestion readers."""

    @abstractmethod
    def load_documents(self, input_path: Path) -> List[Document]:
        """Parse files from input_path into LlamaIndex Document objects."""
        raise NotImplementedError


