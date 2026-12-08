import logging
import time
from pathlib import Path
from typing import List

from llama_index.core import Document
from llama_index.readers.docling import DoclingReader
from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import DoclingDocument, SectionHeaderItem, TextItem
from docling.datamodel.pipeline_options import (EasyOcrOptions, PdfPipelineOptions, RapidOcrOptions,
                                                HeadingHierarchyOptions, OcrMacOptions)
from docling.datamodel.document import ConversionResult


from src.ingestion.base.reader import BaseDocumentReader

logger = logging.getLogger(__name__)


def get_document_converter(ocr_type: str = "mac_ocr") -> DocumentConverter:
    """Create a DocumentConverter with specified OCR configuration."""
    if ocr_type == "rapid_ocr":
        ocr_options = RapidOcrOptions()
    elif ocr_type == "mac_ocr":
        ocr_options = OcrMacOptions(
                        lang=["en-US"],  # Optional: pass BCP-47 language codes (e.g., ["en-US", "de-DE"])
                        force_full_page_ocr=False)
    else:
        ocr_options = EasyOcrOptions()

    pipeline_options = PdfPipelineOptions(
            do_ocr=True,
            ocr_options=ocr_options,
            generate_page_images=True,
            images_scale=2.0,
            heading_hierarchy_options=HeadingHierarchyOptions(enabled=True)
        )
    # elif ocr_type == "mac_ocr":
    #     pipeline_options = PdfPipelineOptions(
    #                                           do_ocr=True,
    #                                           ocr_options = OcrMacOptions(
    #                     lang=["en-US"],  # Optional: pass BCP-47 language codes (e.g., ["en-US", "de-DE"])
    #                     force_full_page_ocr=False),  # Set to True for scanned PDFs with broken/missing text layers
    #                     images_scale=2.0,
    #                     heading_hierarchy_options = HeadingHierarchyOptions(enabled=True
    #                                                                         )
    #                                           )
    # else:  # default to easy_ocr
    #     pipeline_options = PdfPipelineOptions(
    #         do_ocr=True,
    #         ocr_options=EasyOcrOptions(),
    #         generate_page_images=True,
    #         images_scale=2.0,
    #         heading_hierarchy_options=HeadingHierarchyOptions(enabled=True)
    #     )
    #
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)}
    )


def repair_docling_hierarchy(doc: DoclingDocument) -> DoclingDocument:
  items = list(doc.iterate_items())
  prev_was_header = False
  current_header_depth = 1

  for i, (item, _level) in enumerate(items):
    # 1. Fix flat consecutive headers (e.g. L1 -> L1 -> L1 with no text in between)
    if isinstance(item, SectionHeaderItem):
      if prev_was_header:
        current_header_depth += 1
      else:
        current_header_depth = getattr(item, "level", 1)

      item.level = current_header_depth
      prev_was_header = True

    # 2. If a short [text] line is immediately followed by a [section_header],
    # merge it into that header so it doesn't become a 3-token orphan chunk
    # elif isinstance(item, TextItem) and len(item.text.split()) <= 5:
    #   if i + 1 < len(items) and isinstance(items[i + 1][0], SectionHeaderItem):
    #     next_header = items[i + 1][0]
    #     next_header.text = f"{item.text.strip()} {next_header.text.strip()}"
    #     item.text = ""  # Clear orphan text so HybridChunker skips it
    #   else:
    #     prev_was_header = False
    else:
      # Ignore empty [picture] items when tracking consecutive headers
      if getattr(item, "text", "").strip():
        prev_was_header = False

  return doc



class AgriDoclingReader(BaseDocumentReader):
    """Extracts structured JSON representations of documents via docling."""

    def __init__(self, ocr_type: str = "mac_ocr") -> None:
        self._reader = DoclingReader(export_type=DoclingReader.ExportType.JSON)
        self.converter = get_document_converter(ocr_type)

        logger.info(f"Document Reader with OCR Type: {ocr_type} initialized.")

    # def _process_pdf(self, pdf_path: Path) -> Document:
    #     """Process a single PDF file synchronously."""
    #     conv_res = self.converter.convert(pdf_path)
    #     repaired_doc = repair_docling_hierarchy(conv_res.document)
    #     return Document(
    #         text=repaired_doc.model_dump_json(),
    #         metadata={"file_path": str(pdf_path)},
    #     )

    def load_documents(self, input_path: Path) -> List[Document]:
        if not input_path.exists():
            raise FileNotFoundError(f"Input directory not found: {input_path}")

        logger.info("Scanning directory %s for PDF documents...", input_path)
        
        # Get all PDF files recursively
        pdf_files = sorted(input_path.rglob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {input_path}")
            return []
        
        documents = []
        start = time.time()
        
        for pdf_path in pdf_files:
            logger.info(f"Processing {pdf_path}...")
            conv_res: ConversionResult = self.converter.convert(pdf_path)
            repaired_doc: DoclingDocument = repair_docling_hierarchy(conv_res.document)

            # Serialize as JSON so DoclingNodeParser preserves the repaired tree
            document = Document(
                text=repaired_doc.model_dump_json(),
                metadata={"file_path": str(pdf_path)},
            )
            documents.append(document)
            # document = self._process_pdf(pdf_path)
        logger.info(f"Successfully parsed {len(documents)} document(s) via Docling in {time.time() - start} seconds.")
        return documents

    # async def aload_documents(self, input_path: Path) -> List[Document]:
    #     """Async version that processes PDFs concurrently."""
    #     if not input_path.exists():
    #         raise FileNotFoundError(f"Input directory not found: {input_path}")
    #
    #     logger.info("Scanning directory %s for PDF documents...", input_path)
    #
    #     # Get all PDF files recursively
    #     pdf_files = sorted(input_path.rglob("*.pdf"))
    #
    #     if not pdf_files:
    #         logger.warning(f"No PDF files found in {input_path}")
    #         return []
    #
    #     start = time.time()
    #
    #     # Process PDFs concurrently using asyncio.to_thread
    #     tasks = [asyncio.to_thread(self._process_pdf, pdf_path) for pdf_path in pdf_files]
    #     documents = await asyncio.gather(*tasks)
    #
    #     logger.info(f"Successfully parsed {len(documents)} document(s) via Docling in {time.time() - start} seconds.")
    #     return documents


    # async def lazy_load_data(self, file_path, extra_info=None):
    #     # Handle single path or list of paths
    #     paths = file_path if isinstance(file_path, list) else [file_path]
    #     for path in paths:
    #         conv_res = self.converter.convert(path)
    #         repaired_doc = repair_docling_hierarchy(conv_res.document)
    #
    #         # Serialize as JSON so DoclingNodeParser preserves the repaired tree
    #         yield Document(
    #             text=repaired_doc.model_dump_json(),
    #             metadata=extra_info or {"file_path": str(path)},
    #         )


# class RepairingDoclingReader(DoclingReader):
#
#   def lazy_load_data(self, file_path, extra_info=None):
#     # Handle single path or list of paths
#     paths = file_path if isinstance(file_path, list) else [file_path]
#     for path in paths:
#       conv_res = self.converter.convert(path)
#       repaired_doc = repair_docling_hierarchy(conv_res.document)
#
#       # Serialize as JSON so DoclingNodeParser preserves the repaired tree
#       yield Document(
#           text=repaired_doc.model_dump_json(),
#           metadata=extra_info or {"file_path": str(path)},
#       )