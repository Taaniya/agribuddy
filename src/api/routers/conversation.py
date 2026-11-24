"""Conversation API router."""

import logging
from typing import List, Optional, Literal
from uuid import UUID, uuid4
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from fastapi.responses import StreamingResponse

from src.conversation.service import ConversationService
from src.generation.prompt_templates.chat_template import ChatMessage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    query: str
    user_id: str
    chat_id: UUID = Field(default_factory=uuid4)
    session_id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.now)

class RetrievedNode(BaseModel):
    node_id: str
    text: str
    score: float
    metadata: dict


class ChatResponse(BaseModel):
    query: str
    user_id: UUID
    response: str
    retrieved_context: List[RetrievedNode] = None
    context_count: int
    chat_id: UUID
    session_id: UUID


# Dependency to get the conversation service
def get_conversation_service() -> ConversationService:
    """Dependency injection for ConversationService."""
    from src.api.main import retrieval_service, settings
    conversation_service = ConversationService(
        retrieval_service=retrieval_service,
        enable_query_rewrite=True,
    )
    return conversation_service


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    service: ConversationService = Depends(get_conversation_service),
):
    """
    Process a user query through the complete conversation pipeline.
    
    This endpoint orchestrates:
    1. Query rewriting (using conversation history if provided)
    2. Document retrieval from the knowledge base
    3. Response generation using retrieved context
    
    Args:
        request: Conversation request with query, user_id, and optional parameters
        service: ConversationService instance for processing
        
    Returns:
        ChatResponse: Generated response with retrieved context
    """
    try:
        # Collect the complete response
        response_text = ""
        retrieved_nodes = []
        
        from src.api.main import settings
        async for token in service.process_query(
            query=request.query,
            user_id=request.user_id,
            retriever_type=settings.default_retriever_type,
            top_k=request.top_k,
        ):
            response_text += token
        
        # For the non-streaming endpoint, we need to retrieve the context separately
        # to include it in the response
        from src.api.main import retrieval_service, settings
        retrieved_nodes = await retrieval_service.aretrieve(
            query=request.query,
            retriever_type=settings.default_retriever_type,  # type: ignore
            top_k=request.top_k,
            process_query=True,
        )
        
        retrieved_context = [
            RetrievedNode(
                node_id=node.node_id,
                text=node.text,
                score=node.score if node.score is not None else 0.0,
                metadata=node.metadata,
            )
            for node in retrieved_nodes
        ]
        
        return ChatResponse(
            query=request.query,
            user_id=UUID(request.user_id),
            response=response_text,
            retrieved_context=retrieved_context,
            context_count=len(retrieved_context),
            chat_id=request.chat_id,
            session_id=request.session_id,
        )
    except Exception as e:
        logger.error(f"Conversation processing failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Conversation processing failed: {str(e)}")


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    service: ConversationService = Depends(get_conversation_service),
):
    """
    Process a user query with streaming response.
    
    This endpoint provides the same functionality as the non-streaming endpoint
    but streams the response tokens as they are generated for a better user experience.
    
    Args:
        request: Conversation request with query, user_id, and optional parameters
        service: ConversationService instance for processing
        
    Returns:
        StreamingResponse: Streamed response tokens
    """
    async def generate():
        try:
            from src.api.main import settings
            async for token in service.process_query(
                query=request.query,
                user_id=request.user_id,
                retriever_type=settings.default_retriever_type,
            ):
                yield token
        except Exception as e:
            logger.error(f"Streaming conversation failed: {str(e)}", exc_info=True)
            yield f"\n[Error: {str(e)}]"
    
    return StreamingResponse(
        generate(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
