"""Conversation service orchestrating query rewriting, retrieval, and generation."""

import logging
from typing import List, Optional, AsyncGenerator

from llama_index.core.schema import NodeWithScore

from src.generation.generator import ResponseGenerator
from src.generation.prompt_templates.chat_template import ChatMessage
from src.retrieval.service import RetrievalService
from src.utils.logging_config import setup_logging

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
    ) -> None:
        """Initialize the conversation service.
        
        Args:
            retrieval_service: Service for document retrieval
            enable_query_rewrite: Whether to enable query rewriting
        """
        self._retrieval_service = retrieval_service
        self._enable_query_rewrite = enable_query_rewrite
        self._generator = ResponseGenerator()
        logger.info("ConversationService initialized")

    async def process_query(
        self,
        query: str,
        user_id: str,
        retriever_type: Optional[str] = None,
        top_k: Optional[int] = None,
    ) -> AsyncGenerator[str, None]:
        """Process a user query through the complete conversation pipeline.
        
        Args:
            query: The user's query
            user_id: Unique identifier for the user
            retriever_type: Type of retriever to use ('vector' or 'hybrid')
            top_k: Number of documents to retrieve
            
        Yields:
            Streamed response tokens
        """
        conversation_history = self.get_conversation_history(user_id)

        try:
            logger.info(f"Processing query for user {user_id}: {query[:100]}")
            
            # Step 1: Rewrite query if enabled and conversation history is provided
            if self._enable_query_rewrite and len(conversation_history):
                rewritten_query = await self._generator.rewrite_query(
                    query=query,
                    conversation_history=conversation_history
                )
                logger.info(f"Rewritten query: {rewritten_query[:100]}")
            else:
                rewritten_query = query
                logger.info("Using original query (no rewriting)")
            
            # Step 2: Retrieve relevant documents
            retrieved_nodes = await self._retrieval_service.aretrieve(
                query=rewritten_query,
                retriever_type=retriever_type,  # type: ignore
                top_k=top_k,
                process_query=True,
            )
            
            logger.info(f"Retrieved {len(retrieved_nodes)} documents")
            
            # Step 3: Generate response using retrieved context
            source_metadata = [
                {
                    "node_id": node.node_id,
                    "score": node.score if node.score is not None else 0.0,
                    "metadata": node.metadata,
                }
                for node in retrieved_nodes
            ]
            
            async for token in self._generator.generate(
                query=rewritten_query,
                context=retrieved_nodes,
                source_metadata=source_metadata,
            ):
                yield token
                
        except Exception as e:
            logger.error(f"Error in process_query: {str(e)}", exc_info=True)
            raise

    @staticmethod
    def get_conversation_history(self, user_id: str) -> Optional[List[ChatMessage]]:
        return []