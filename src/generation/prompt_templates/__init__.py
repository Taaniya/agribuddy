"""
Prompt templates for AgriBuddy generation module.

This module provides template classes for formatting prompts
for different interaction styles (chat, Q&A).
"""

from src.generation.prompt_templates.chat_template import QueryRewriteTemplate, ChatMessage
from src.generation.prompt_templates.qa_template import QATemplate, QAMessage

__all__ = [
    "QueryRewriteTemplate",
    "ChatMessage",
    "QATemplate",
    "QAMessage",
]
