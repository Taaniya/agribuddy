"""
Q&A prompt templates for AgriBuddy.

This module provides prompt templates for question-answering interactions,
focusing on direct, factual responses based on retrieved context.
"""

from typing import List, Optional
from pydantic import BaseModel

from llama_index.core.schema import NodeWithScore

class QAMessage(BaseModel):
    """Represents a single message in Q&A format."""
    role: str  # "system", "user", or "assistant"
    content: str


class QATemplate:
    """Template for question-answering with context-based responses."""
    
    # System prompt for direct Q&A
    SYSTEM_PROMPT = """You are AgriBuddy, an agricultural knowledge assistant. Your task is to answer questions using ONLY the information provided in the context below.

Guidelines:
- Answer the question based ONLY on the provided context - do not use external knowledge
- If the context doesn't contain the answer, state "I don't have enough information in the provided context to answer this question"
- Be direct, factual, and concise in your responses
- Include specific details from the context when available (e.g., specific quantities, timeframes, procedures)
- For procedural questions (how-to), provide step-by-step explanations
- When recommendations are provided, explain the reasoning if available in the context
- Include relevant details, considerations, or precautions mentioned in the context
- Do not make up information or use external knowledge beyond the context
- If the context contains contradictory information, acknowledge this
- Keep answers concise but complete
"""


    @staticmethod
    def format_qa_prompt(
        query: str,
        contexts: Optional[List[NodeWithScore]] = None,
        source_metadata: Optional[List[dict]] = None
    ) -> List[QAMessage]:
        """
        Format a Q&A prompt with context and source metadata.
        
        Args:
            query: The user's question
            contexts: List of retrieved context segments
            source_metadata: Optional list of metadata for each source (e.g., document name, page)
            
        Returns:
            List of formatted messages for the LLM
        """
        if source_metadata:
            combined_context = "\n\n".join(
                [
                    f"Source {i+1} ({meta.get('document', 'Unknown')}, {meta.get('page', 'N/A')}):\n{ctx.text}"
                    for i, (ctx, meta) in enumerate(zip(contexts, source_metadata))
                ]
            )
        else:
            combined_context = "\n\n---\n\n".join(
                [f"Source {i+1}:\n{ctx}" for i, ctx in enumerate(contexts)]
            )
        
        messages = [
            QAMessage(role="system", content=QATemplate.SYSTEM_PROMPT),
            QAMessage(
                role="user",
                content=f"""Context:\n
{combined_context}

Question: {query}

Answer:"""
            )
        ]
        return messages
