"""
Response generation service for AgriBuddy.

This module provides the main generation service that integrates the LLM client
with prompt templates to generate responses for user queries.
"""

import json
import json_repair
import logging
from typing import AsyncGenerator, List, Optional, Union

from llama_index.core.schema import NodeWithScore
from openinference.semconv.trace import SpanAttributes

from src.generation.llm_client import OllamaLLMClientManager, LLMChatMessage
from src.generation.prompt_templates.chat_template import QueryRewriteTemplate, ChatMessage as ChatTemplateMessage, RewrittenQuery
from src.generation.prompt_templates.qa_template import QATemplate, QAMessage as QATemplateMessage
from src.utils.logging_config import setup_logging
from src.utils.tracing import initialize_tracer




tracer = initialize_tracer()
setup_logging()
logger = logging.getLogger("generation-service")




class ResponseGenerator:
    """
    Main response generation service.
    
    Integrates LLM client with prompt templates to generate context-aware responses.
    """
    
    def __init__(self):
        """Initialize the response generator with LLM client."""
        self.llm_client = OllamaLLMClientManager()
        logger.info("ResponseGenerator initialized with LLM client")
    
    def _convert_to_llm_messages(
        self,
        messages: Union[List[ChatTemplateMessage], List[QATemplateMessage]]
    ) -> List[LLMChatMessage]:
        """
        Convert template messages to LLM client messages.
        
        Args:
            messages: List of template messages
            
        Returns:
            List of LLM client messages
        """
        return [
            LLMChatMessage(role=msg.role, content=msg.content)
            for msg in messages
        ]
    @tracer.llm(name="query-rewriting")
    async def rewrite_query(
        self,
        query: str,
        conversation_history: Optional[List[ChatTemplateMessage]] = None
    ) -> RewrittenQuery:
        """
        Rewrite the user query to be complete and standalone using conversation history.
        
        This method uses the ChatTemplate to rewrite queries that may contain pronouns
        or references to previous conversation turns. The rewritten query can then be
        used for retrieval in the downstream flow.
        
        Args:
            query: The current user query
            conversation_history: Optional list of previous conversation messages
            
        Returns:
            RewrittenQuery object containing is_follow_up flag and rewritten_query string
        """
        try:
            logger.info("Rewriting query: %s", query[:100])
            
            # Format messages using chat template for query rewriting
            template_messages = QueryRewriteTemplate.format_conversation(
                query=query,
                conversation_history=conversation_history
            )
            
            # Convert to LLM client format
            llm_messages = self._convert_to_llm_messages(template_messages)
            
            # Collect the complete response (not streaming for query rewriting)
            llm_response = ""

            # with tracer.start_as_current_span(f"query-rewriting", openinference_span_kind="llm") as span:
            async for token in self.llm_client.generate_stream(llm_messages):
                llm_response += token
                # span.set_input({"messages": [item.model_dump() for item in llm_messages]})
                # span.set_output(rewritten_query)
                # span.set_attribute(SpanAttributes.LLM_MODEL_NAME, f"{self.llm_client}")
            
            # Parse JSON response and validate with Pydantic model
            try:
                # response_json = json.loads(llm_response.strip())
                response_json = json_repair.loads(llm_response.strip())
                rewritten_query = RewrittenQuery(**response_json)
                logger.info("Rewritten query: %s", rewritten_query.rewritten_query[:100])
                return rewritten_query
            except (json.JSONDecodeError, ValueError) as e:
                logger.error("Failed to parse LLM response as RewrittenQuery: %s", str(e))
                logger.error("LLM response: %s", llm_response[:200])
                # Fallback: return original query with is_follow_up=False
                return RewrittenQuery(is_follow_up=False, rewritten_query=query.strip())
                
        except Exception as e:
            logger.error("Error in rewrite_query: %s", str(e), exc_info=True)
            raise

    @tracer.llm(name="response-generation")
    async def generate(
        self,
        query: str,
        context: Union[str, List[NodeWithScore]],
        source_metadata: Optional[List[dict]] = None
    ) -> AsyncGenerator[str, None]:
        """
        Generate a response for the user query using retrieved context.
        
        This method provides factual, concise responses based on the provided context.
        It automatically provides step-by-step explanations for procedural questions and
        explains the reasoning behind recommendations when available in the context.
        
        Args:
            query: The user's query (can be original or rewritten)
            context: Retrieved context (string or list of strings from knowledge base)
            source_metadata: Optional list of metadata for each context source (e.g., document name, page)
            
        Yields:
            Streamed response tokens
        """
        try:
            logger.info("Generating response for query: %s", query[:100])
            
            # Format messages using QA template
            template_messages = QATemplate.format_qa_prompt(
                query=query,
                contexts=context,
                source_metadata=source_metadata
            )
            
            # Convert to LLM client format
            llm_messages:  List[LLMChatMessage] = self._convert_to_llm_messages(template_messages)
            
            # Stream response
            async for token in self.llm_client.generate_stream(llm_messages):
                yield token
                
        except Exception as e:
            logger.error("Error in generate: %s", str(e), exc_info=True)
            raise
