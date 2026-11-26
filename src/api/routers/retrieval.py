"""Retrieval API router."""

import logging
import traceback
from typing import List, Optional, Literal

from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel

from src.retrieval.service import RetrievalService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/retrieve", tags=["retrieval"])


class RetrievalRequest(BaseModel):
    query: str
    retriever_type: Optional[Literal["vector", "hybrid"]] = "hybrid"
    top_k: Optional[int] = None
    alpha: Optional[float] = None
    process_query: bool = True


class RetrievedNode(BaseModel):
    node_id: str
    text: str
    score: float
    metadata: dict


class RetrievalResponse(BaseModel):
    query: str
    results: List[RetrievedNode]
    count: int


# Dependency to get the retrieval service
def get_retrieval_service(request: Request) -> RetrievalService:
    """Dependency injection for RetrievalService."""
    return request.app.state.retrieval_service


@router.post("", response_model=RetrievalResponse)
async def retrieve_documents(
    request: RetrievalRequest,
    service: RetrievalService = Depends(get_retrieval_service)
):
    """
    Retrieve relevant documents for a query.
    
    This endpoint uses the configured retrieval strategy (vector or hybrid)
    to find the most relevant documents from the vector store.
    
    Args:
        request: Retrieval request with query and optional parameters
        service: RetrievalService instance for document retrieval
        
    Returns:
        RetrievalResponse: Query results with retrieved nodes and scores
    """
    try:
        results = await service.aretrieve(
            query=request.query,
            retriever_type=request.retriever_type,  # type: ignore
            top_k=request.top_k,
            alpha=request.alpha,
            process_query=request.process_query,
        )
        
        retrieved_nodes = [
            RetrievedNode(
                node_id=node.node_id,
                text=node.text,
                score=node.score if node.score is not None else 0.0,
                metadata=node.metadata,
            )
            for node in results
        ]
        
        return RetrievalResponse(
            query=request.query,
            results=retrieved_nodes,
            count=len(retrieved_nodes),
        )
    except Exception as e:
        logger.error(f"Retrieval failed: {str(e)}\n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Retrieval failed: {str(e)}")
