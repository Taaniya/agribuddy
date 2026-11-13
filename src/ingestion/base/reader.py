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

    async def aload_documents(self, input_path: Path) -> List[Document]:
        """Async version of load_documents. Defaults to sync implementation."""
        return self.load_documents(input_path)


