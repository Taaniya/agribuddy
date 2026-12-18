"""Conversation service orchestrating query rewriting, retrieval, and generation."""

import logging
from uuid import UUID
from typing import List, Optional, AsyncGenerator

from llama_index.core.schema import QueryBundle, NodeWithScore
from llama_index.core.postprocessor import SentenceTransformerRerank

from src.config import settings
from src.models.conversation import ChatRequest, SessionResponse, MessageResponse
from src.generation.generator import ResponseGenerator
from src.generation.prompt_templates.chat_template import ChatMessage, RewrittenQuery
from src.models.database.db_models import MessageRole
from src.retrieval.service import RetrievalService
from src.utils.database import persist_chat_message, create_chat_session, list_user_sessions, get_session_messages, delete_chat_session
from src.utils.logging_config import setup_logging
from src.utils.tracing import initialize_tracer

tracer = initialize_tracer()
setup_logging()
logger = logging.getLogger(__name__)


class ConversationService:
    """Service for handling end-to-end conversation flow.
    
    This service orchestrates the complete conversation pipeline:
    1. Query rewriting (using conversation history)
    2. Document retrieval
    3. Response generation using retrieved context
    """

    def __init__(
        self,
        retrieval_service: RetrievalService,
        enable_query_rewrite: bool = True,
        reranker: Optional[SentenceTransformerRerank] = None
    ) -> None:
        """Initialize the conversation service.
        
        Args:
            retrieval_service: Service for document retrieval
            enable_query_rewrite: Whether to enable query rewriting
        """
        self.retrieval_service = retrieval_service
        self.enable_query_rewrite = enable_query_rewrite
        self.generator = ResponseGenerator()
        self.reranker = reranker

        logger.info("ConversationService initialized")

    async def process_query(
        self,
        request: ChatRequest,
        retriever_type: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """Process a user query through the complete conversation pipeline.
        
        Args:
            request: ChatRequest object containing query, user_id, session_id, and other metadata
            retriever_type: Type of retriever to use ('vector' or 'hybrid')
            
        Yields:
            Streamed response tokens
        """

        conversation_history = self.get_conversation_history(request.session_id)
        top_k = settings.retrieval_topk
        query = request.query

        # Persist user message to database
        persist_chat_message(
            session_id=request.session_id,
            role=MessageRole.user,
            content=query,
            metadata_json={"chat_id": str(request.chat_id), "user_id": request.user_id}
        )

        try:
            logger.info(f"\n Processing query for user {request.user_id}: {query[:100]}")

            with tracer.start_as_current_span(f"process-query", openinference_span_kind='chain') as span:

                # Step 1: Rewrite query if enabled and conversation history is provided
                if self.enable_query_rewrite and len(conversation_history):
                    rewritten_query_obj: RewrittenQuery = await self.generator.rewrite_query(
                        query=query,
                        conversation_history=conversation_history
                    )
                    rewritten_query = rewritten_query_obj.rewritten_query
                    logger.info(f"Rewritten query: {rewritten_query[:100]}")
                    logger.info(f"Is follow-up: {rewritten_query_obj.is_follow_up}")
                else:
                    rewritten_query = query
                    logger.info("Using original query (no rewriting)")

                # Step 2: Retrieve relevant documents
                retrieved_nodes: List[NodeWithScore] = await self.retrieval_service.aretrieve(
                    query=rewritten_query,
                    retriever_type=retriever_type,  # type: ignore
                    top_k=top_k,
                    process_query=True,
                )

                logger.info(f"Retrieved {len(retrieved_nodes)} documents")

                if self.reranker:
                    reranked_nodes = self.rerank(query=rewritten_query,
                                                 retrieved_nodes=retrieved_nodes)
                final_context_nodes = reranked_nodes if reranked_nodes else retrieved_nodes
                # Step 3: Generate response using retrieved context
                source_metadata = [
                    {
                        "node_id": node.node_id,
                        "score": node.score if node.score is not None else 0.0,
                        "metadata": node.metadata,
                    }
                    for node in final_context_nodes
                ]

                full_response = ""
                async for token in self.generator.generate(
                    query=rewritten_query,
                    context=final_context_nodes,
                    source_metadata=source_metadata,
                ):
                    full_response += token
                    yield token

                # Persist assistant response to database after streaming completes
                if full_response:
                    persist_chat_message(
                        session_id=request.session_id,
                        role=MessageRole.assistant,
                        content=full_response,
                        metadata_json={"chat_id": str(request.chat_id), "user_id": request.user_id}
                    )

        except Exception as e:
            logger.error(f"Error in process_query: {str(e)}", exc_info=True)
            raise

    def get_conversation_history(self, session_id: UUID) -> Optional[List[ChatMessage]]:
        """Get conversation history for a specific session.
        
        Args:
            session_id: The session UUID
            
        Returns:
            List of ChatMessage objects for the session
        """
        messages = get_session_messages(session_id)
        
        # Convert to ChatMessage format for the generator
        chat_messages = []
        for msg in messages:
            chat_messages.append(
                ChatMessage(
                    role=msg.role.value,
                    content=msg.content
                )
            )
        return chat_messages

    def create_session(self, user_id: str, title: str = "New Conversation") -> SessionResponse:
        """Create a new chat session.
        
        Args:
            user_id: The user ID
            title: Optional title for the session
            
        Returns:
            SessionResponse with session details
        """
        session = create_chat_session(user_id=user_id, title=title)
        if session:
            return SessionResponse(
                session_id=session.id,
                user_id=str(session.user_id),
                title=session.title,
                created_at=session.created_at,
                updated_at=session.updated_at
            )
        raise Exception("Failed to create session")

    def list_sessions(self, user_id: str) -> List[SessionResponse]:
        """List all sessions for a user.
        
        Args:
            user_id: The user ID
            
        Returns:
            List of SessionResponse objects
        """
        sessions = list_user_sessions(user_id)
        return [
            SessionResponse(
                session_id=session.id,
                user_id=str(session.user_id),
                title=session.title,
                created_at=session.created_at,
                updated_at=session.updated_at
            )
            for session in sessions
        ]

    def get_session_messages(self, session_id: UUID) -> List[MessageResponse]:
        """Get all messages for a session.
        
        Args:
            session_id: The session UUID
            
        Returns:
            List of MessageResponse objects
        """
        messages = get_session_messages(session_id)
        return [
            MessageResponse(
                id=msg.id,
                session_id=msg.session_id,
                role=msg.role.value,
                content=msg.content,
                created_at=msg.created_at
            )
            for msg in messages
        ]

    def delete_session(self, session_id: UUID) -> None:
        """Delete a session.
        
        Args:
            session_id: The session UUID
        """
        success = delete_chat_session(session_id)
        if not success:
            raise Exception("Failed to delete session")

    @tracer.reranker(name="reranking")
    def rerank(self, query: str, retrieved_nodes: List[NodeWithScore]) -> List[NodeWithScore]:
        query_bundle = QueryBundle(query)
        reranked_nodes: List[NodeWithScore] = self.reranker.postprocess_nodes(
            retrieved_nodes,
            query_bundle=query_bundle,
        )
        return reranked_nodes