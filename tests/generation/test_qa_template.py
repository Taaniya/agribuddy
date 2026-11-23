"""
Unit tests for QATemplate prompt template.
"""

import pytest
from llama_index.core.schema import NodeWithScore, TextNode

from src.generation.prompt_templates.qa_template import QATemplate, QAMessage


class TestQATemplate:
    """Test suite for QATemplate class."""

    def test_format_qa_prompt_with_string_contexts(self):
        """Test formatting Q&A prompt with string contexts."""
        query = "What is natural farming?"
        contexts = ["Natural farming is a chemical-free agricultural approach.", "It uses organic methods."]
        
        messages = QATemplate.format_qa_prompt(query=query, contexts=contexts)
        
        assert len(messages) == 2
        assert messages[0].role == "system"
        assert messages[0].content == QATemplate.SYSTEM_PROMPT
        assert messages[1].role == "user"
        assert "Context:" in messages[1].content
        assert "Source 1:" in messages[1].content
        assert "Source 2:" in messages[1].content
        assert query in messages[1].content
        assert "Answer:" in messages[1].content

    def test_format_qa_prompt_with_node_with_score(self):
        """Test formatting Q&A prompt with NodeWithScore objects."""
        query = "How to prepare Jeevamrut?"
        node1 = NodeWithScore(node=TextNode(text="Mix cow dung, cow urine, jaggery, and water."), score=0.9)
        node2 = NodeWithScore(node=TextNode(text="Ferment for 48 hours."), score=0.85)
        
        messages = QATemplate.format_qa_prompt(query=query, contexts=[node1, node2])
        
        assert len(messages) == 2
        assert messages[0].role == "system"
        assert messages[1].role == "user"
        assert "Source 1:" in messages[1].content
        assert "Mix cow dung" in messages[1].content
        assert "Ferment for 48 hours" in messages[1].content

    def test_format_qa_prompt_with_source_metadata(self):
        """Test formatting Q&A prompt with source metadata."""
        query = "What are the benefits?"
        node1 = NodeWithScore(node=TextNode(text="Benefit 1"), score=0.9)
        node2 = NodeWithScore(node=TextNode(text="Benefit 2"), score=0.85)
        source_metadata = [
            {"document": "Handbook.pdf", "page": 10},
            {"document": "Guide.pdf", "page": 25}
        ]
        
        messages = QATemplate.format_qa_prompt(
            query=query,
            contexts=[node1, node2],
            source_metadata=source_metadata
        )
        
        assert len(messages) == 2
        assert messages[1].role == "user"
        assert "Handbook.pdf" in messages[1].content
        assert "10" in messages[1].content
        assert "Guide.pdf" in messages[1].content
        assert "25" in messages[1].content

    def test_format_qa_prompt_empty_contexts(self):
        """Test formatting Q&A prompt with empty contexts."""
        query = "Test query"
        contexts = []
        
        messages = QATemplate.format_qa_prompt(query=query, contexts=contexts)
        
        assert len(messages) == 2
        assert messages[0].role == "system"
        assert messages[1].role == "user"

    def test_format_qa_prompt_none_source_metadata(self):
        """Test formatting Q&A prompt when source_metadata is None."""
        query = "Test query"
        contexts = ["Context 1"]
        
        messages = QATemplate.format_qa_prompt(
            query=query,
            contexts=contexts,
            source_metadata=None
        )
        
        assert len(messages) == 2
        assert "Source 1:" in messages[1].content
        # Should not have document/page info
        assert "document" not in messages[1].content.lower()

    def test_system_prompt_content(self):
        """Test that system prompt contains expected guidelines."""
        assert "AgriBuddy" in QATemplate.SYSTEM_PROMPT
        assert "ONLY the information provided in the context" in QATemplate.SYSTEM_PROMPT
        assert "do not use external knowledge" in QATemplate.SYSTEM_PROMPT

    def test_qa_message_model(self):
        """Test QAMessage Pydantic model validation."""
        message = QAMessage(role="system", content="Test content")
        
        assert message.role == "system"
        assert message.content == "Test content"
        
        # Test with different valid roles
        user_msg = QAMessage(role="user", content="User query")
        assert user_msg.role == "user"
        
        assistant_msg = QAMessage(role="assistant", content="Assistant response")
        assert assistant_msg.role == "assistant"

    def test_format_qa_prompt_single_context(self):
        """Test formatting with single context."""
        query = "Single context test"
        contexts = ["Single context content"]
        
        messages = QATemplate.format_qa_prompt(query=query, contexts=contexts)
        
        assert len(messages) == 2
        assert messages[1].content.count("Source") == 1
        assert "Single context content" in messages[1].content
