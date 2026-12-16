"""Ingestion API router."""

import logging
import traceback
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel

from src.services.ingestion.service import IngestionService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ingest", tags=["ingestion"])


class IngestionResponse(BaseModel):
    status: str
    message: str
    nodes_count: int
    nodes: list[dict] = []


class DeleteCollectionResponse(BaseModel):
    status: str
    message: str
    collection_name: str


# Dependency to get the ingestion service
def get_ingestion_service(request: Request) -> IngestionService:
    """Dependency injection for IngestionService."""
    return request.app.state.ingestion_service


@router.post("", response_model=IngestionResponse)
async def ingest_documents(
    file_path: str = None,
    service: IngestionService = Depends(get_ingestion_service)
):
    """
    Trigger the document ingestion pipeline.

    This endpoint reads documents from the configured input directory,
    processes them through the ingestion pipeline, and stores them in Weaviate.

    Args:
        file_path: Optional path to a specific file to ingest. If provided,
            only this file will be processed. If None, all documents in the
            input directory will be processed.

    Returns:
        IngestionResponse: Status of the ingestion operation and count of nodes processed.
    """
    try:
        result: Dict[str, Any] = await service.ingest_documents(file_path=file_path)
        return IngestionResponse(**result)
    except Exception as e:
        logger.error(f"Ingestion failed: {str(e)} \n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@router.get("/status")
async def get_ingestion_status(
    service: IngestionService = Depends(get_ingestion_service)
):
    """
    Get the current status of the ingestion system.
    
    Returns:
        Dictionary with system status information.
    """
    try:
        return service.get_status()
    except Exception as e:
        logger.error(f"Failed to get status: {str(e)} \n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")


@router.delete("/collection", response_model=DeleteCollectionResponse)
async def delete_collection(
    service: IngestionService = Depends(get_ingestion_service)
):
    """
    Delete the Weaviate collection.
    
    This is a destructive operation that cannot be undone. It will delete
    all documents and vectors stored in the collection.
    
    Returns:
        DeleteCollectionResponse: Status of the deletion operation.
    """
    try:
        result: Dict[str, Any] = await service.delete_collection()
        return DeleteCollectionResponse(**result)
    except Exception as e:
        logger.error(f"Collection deletion failed: {str(e)}\n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Collection deletion failed: {str(e)}")
