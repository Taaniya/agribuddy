import logging
import time
from pathlib import Path
from typing import List

from llama_index.core import SimpleDirectoryReader
from llama_index.core.schema import Document
from llama_index.readers.docling import DoclingReader

from src.ingestion.base.reader import BaseDocumentReader

logger = logging.getLogger(__name__)

class AgriDoclingReader(BaseDocumentReader):
    """Extracts structured JSON representations of documents via docling."""

    def __init__(self) -> None:
        self._reader = DoclingReader(export_type=DoclingReader.ExportType.JSON)


    def load_documents(self, input_path: Path) -> List[Document]:
        if not input_path.exists():
            raise FileNotFoundError(f"Input directory not found: {input_path}")

        logger.info("Scanning directory %s for PDF documents...", input_path)
        directory_reader = SimpleDirectoryReader(
            input_dir=str(input_path),
            required_exts=[".pdf"],
            file_extractor={".pdf": self._reader},
            recursive=True,
            filename_as_id=True,
        )
        start = time.time()
        documents = directory_reader.load_data(show_progress=True)
        logger.info(f"Successfully parsed {len(documents)} document(s) via Docling. in {time.time() - start} seconds." )
        return documents