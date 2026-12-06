"""
Query rewriting prompt templates for AgriBuddy.

This module provides prompt templates for rewriting user queries using
conversation history to create complete, standalone queries for retrieval.
"""

from typing import List, Optional
from pydantic import BaseModel


class ChatMessage(BaseModel):
    """Represents a single message in the conversation."""
    role: str  # "system", "user", or "assistant"
    content: str


class RewrittenQuery(BaseModel):
    """Represents the output of query rewriting."""
    is_follow_up: bool  # True if current query references conversation history, else False
    rewritten_query: str  # Rewritten complete query


class QueryRewriteTemplate:
    """Template for query rewriting using conversation history."""
    
    # System prompt for query rewriting
    SYSTEM_PROMPT = """You are a query rewriting assistant. Your task is to rewrite the current user query into a complete, standalone query and for follow ups, also incorporate relevant context from the conversation history.

Your role is to:
- Analyze the conversation history to understand context and references
- Rewrite the current query to be self-contained and complete
- Resolve pronouns (e.g., "it", "they", "that") to their actual referents
- If current query is a follow up, include relevant entities, topics, or constraints mentioned in previous turns wherever necessary.
- Maintain the original intent and meaning of the query
- Keep the rewritten query concise and clear
- Do not add information not present in the conversation or current query

Additional instructions -
- Treat distinct agricultural terms and preparations (like beejamrit and jeevamrit) as separate entities; do not substitute or merge them even when both appear in the conversation.

When rewriting:
1. If the current query is already complete and standalone, return it as-is
2. If the query references previous context (e.g., "What about it?", "How much?"), expand it with the relevant information
3. If the user is asking follow-up questions, include the topic from previous turns
4. Preserve technical terms, specific values, and constraints from the original query
5. Output ONLY the rewritten query, no explanations or additional text

Output format:
{
"is_follow_up": True/False,   // True of current query references conversation history, else False
"rewritten_query": ""
}
"""

    @staticmethod
    def format_conversation(
        query: str,
        conversation_history: Optional[List[ChatMessage]] = None
    ) -> List[ChatMessage]:
        """
        Format a query rewriting prompt with conversation history.
        
        Args:
            query: The current user query to rewrite
            conversation_history: Optional list of previous conversation messages
            
        Returns:
            List of formatted messages for the LLM
        """
        messages = [ChatMessage(role="system", content=QueryRewriteTemplate.SYSTEM_PROMPT)]
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current query with instruction to rewrite
        rewrite_instruction = f"""Rewrite the following query to be complete and standalone, incorporating relevant context from the conversation history above:

Current query: {query}

Rewritten query:"""
        messages.append(ChatMessage(role="user", content=rewrite_instruction))
        
        return messages
