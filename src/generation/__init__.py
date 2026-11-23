"""
Generation module for AgriBuddy.

This module provides LLM-based response generation capabilities including:
- LLM client for interfacing with Ollama/vLLM
- Prompt templates for chat and Q&A interactions
- Response generation service with streaming support
"""

from src.generation.llm_client import OllamaLLMClientManager, LLMChatMessage
from src.generation.generator import ResponseGenerator
from src.generation.prompt_templates.chat_template import QueryRewriteTemplate, ChatMessage
from src.generation.prompt_templates.qa_template import QATemplate, QAMessage

__all__ = [
    "OllamaLLMClientManager",
    "LLMChatMessage",
    "ResponseGenerator",
    "QueryRewriteTemplate",
    "ChatMessage",
    "QATemplate",
    "QAMessage",
]
