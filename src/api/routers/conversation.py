"""Conversation API router."""

import logging
import traceback
from uuid import UUID
from src.config import settings
from fastapi import Request, APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse

from src.services.conversation import ConversationService
from src.retrieval import RetrievalService
from src.models.conversation import ChatRequest, ChatResponse, RetrievedNode, SessionCreate, SessionResponse, SessionListResponse, MessageResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


# Dependency to get the conversation service
def get_conversation_service(request: Request) -> ConversationService:
    """Dependency injection for ConversationService."""
    return request.app.state.conversation_service

def get_retrieval_service(request: Request) -> RetrievalService:
    """Dependency injection for RetrievalService"""
    return request.app.state.retrieval_service


# Session Management Endpoints

@router.post("/sessions", response_model=SessionResponse, status_code=201)
async def create_session(
    request: SessionCreate,
    service: ConversationService = Depends(get_conversation_service),
):
    """
    Create a new chat session.
    
    Args:
        request: Session creation request with user_id and optional title
        service: ConversationService instance
        
    Returns:
        SessionResponse: Created session with session_id
    """
    try:
        session = service.create_session(user_id=request.user_id, title=request.title)
        return session
    except Exception as e:
        logger.error(f"Failed to create session: {str(e)}\n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")


@router.get("/sessions", response_model=SessionListResponse)
async def list_sessions(
    user_id: str,
    service: ConversationService = Depends(get_conversation_service),
):
    """
    List all chat sessions for a user.
    
    Args:
        user_id: User ID to filter sessions
        service: ConversationService instance
        
    Returns:
        SessionListResponse: List of sessions
    """
    try:
        sessions = service.list_sessions(user_id=user_id)
        return SessionListResponse(sessions=sessions)
    except Exception as e:
        logger.error(f"Failed to list sessions: {str(e)}\n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to list sessions: {str(e)}")


@router.get("/sessions/{session_id}/messages", response_model=list[MessageResponse])
async def get_session_messages(
    session_id: UUID,
    service: ConversationService = Depends(get_conversation_service),
):
    """
    Get all messages for a specific session.
    
    Args:
        session_id: Session UUID
        service: ConversationService instance
        
    Returns:
        List of messages in the session
    """
    try:
        messages = service.get_session_messages(session_id=session_id)
        return messages
    except Exception as e:
        logger.error(f"Failed to get session messages: {str(e)}\n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get session messages: {str(e)}")


@router.delete("/sessions/{session_id}", status_code=204)
async def delete_session(
    session_id: UUID,
    service: ConversationService = Depends(get_conversation_service),
):
    """
    Delete a chat session.
    
    Args:
        session_id: Session UUID
        service: ConversationService instance
    """
    try:
        service.delete_session(session_id=session_id)
    except Exception as e:
        logger.error(f"Failed to delete session: {str(e)}\n Error trace: {traceback.print_exc()}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {str(e)}")


# @router.post("/sessions/{session_id}", response_model=ChatResponse)
# async def chat(
#     session_id: UUID,
#     request: ChatRequest,
#     retrieval_service: RetrievalService = Depends(get_retrieval_service),
#     conversation_service: ConversationService = Depends(get_conversation_service),
# ):
#     """
#     Process a user query through the complete conversation pipeline.
#
#     This endpoint orchestrates:
#     1. Query rewriting (using conversation history if provided)
#     2. Document retrieval from the knowledge base
#     3. Response generation using retrieved context
#
#     Args:
#         session_id: Session UUID for the conversation
#         request: Conversation request with query, user_id, and optional parameters
#         retrieval_service: RetrievalService instance
#         conversation_service: ConversationService instance for processing
#
#     Returns:
#         ChatResponse: Generated response with retrieved context
#     """
#     try:
#         # Collect the complete response
#         response_text = ""
#         retrieved_nodes = []
#
#         from src.config import settings
#         async for token in conversation_service.process_query(request,
#             retriever_type=settings.default_retriever_type,
#         ):
#             response_text += token
#
#         # For the non-streaming endpoint, we need to retrieve the context separately
#         # to include it in the response
#         retrieved_nodes = await retrieval_service.aretrieve(
#             query=request.query,
#             retriever_type=settings.default_retriever_type,  # type: ignore
#             process_query=True,
#         )
#
#         retrieved_context = [
#             RetrievedNode(
#                 node_id=node.node_id,
#                 text=node.text,
#                 score=node.score if node.score is not None else 0.0,
#                 metadata=node.metadata,
#             )
#             for node in retrieved_nodes
#         ]
#
#         return ChatResponse(
#             query=request.query,
#             user_id=UUID(request.user_id),
#             response=response_text,
#             retrieved_context=retrieved_context,
#             context_count=len(retrieved_context),
#             chat_id=request.chat_id,
#             session_id=session_id,
#         )
#     except Exception as e:
#         logger.error(f"Conversation processing failed: {str(e)}", exc_info=True)
#         raise HTTPException(status_code=500, detail=f"Conversation processing failed: {str(e)}")


@router.post("/sessions/{session_id}/stream")
async def chat_stream(
    session_id: UUID,
    request: ChatRequest,
    service: ConversationService = Depends(get_conversation_service),
):
    """
    Process a user query with streaming response.
    
    This endpoint provides the same functionality as the non-streaming endpoint
    but streams the response tokens as they are generated for a better user experience.
    
    Args:
        session_id: Session UUID for the conversation
        request: Conversation request with query, user_id, and optional parameters
        service: ConversationService instance for processing
        
    Returns:
        StreamingResponse: Streamed response tokens
    """
    async def generate():
        try:
            async for token in service.process_query(request,
                retriever_type=settings.default_retriever_type,
            ):
                yield token
        except Exception as e:
            logger.error(f"Streaming conversation failed: {str(e)}\n Error trace: {traceback.print_exc()}", exc_info=True)
            yield f"\n[Error: {str(e)}]"
    
    return StreamingResponse(
        generate(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
