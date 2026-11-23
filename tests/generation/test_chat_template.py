"""
Unit tests for QueryRewriteTemplate prompt template.
"""

import pytest

from src.generation.prompt_templates.chat_template import QueryRewriteTemplate, ChatMessage


class TestQueryRewriteTemplate:
    """Test suite for QueryRewriteTemplate class."""

    def test_format_conversation_without_history(self):
        """Test formatting conversation without conversation history."""
        query = "What is natural farming?"
        
        messages = QueryRewriteTemplate.format_conversation(query=query, conversation_history=None)
        
        assert len(messages) == 2
        assert messages[0].role == "system"
        assert messages[1].role == "user"
        assert query in messages[1].content
        assert "Rewrite the following query" in messages[1].content
        assert "Rewritten query:" in messages[1].content

    def test_format_conversation_with_history(self):
        """Test formatting conversation with conversation history."""
        query = "How much should I use?"
        conversation_history = [
            ChatMessage(role="user", content="Tell me about Jeevamrut"),
            ChatMessage(role="assistant", content="Jeevamrut is a liquid organic fertilizer made from cow dung, urine, jaggery, and water.")
        ]
        
        messages = QueryRewriteTemplate.format_conversation(
            query=query,
            conversation_history=conversation_history
        )
        
        assert len(messages) == 4  # system + 2 history + current query
        assert messages[0].role == "system"
        assert messages[1].role == "user"
        assert messages[2].role == "assistant"
        assert messages[3].role == "user"
        assert "Tell me about Jeevamrut" in messages[1].content
        assert "Jeevamrut is a liquid organic fertilizer" in messages[2].content
        assert query in messages[3].content

    def test_format_conversation_empty_history(self):
        """Test formatting conversation with empty conversation history."""
        query = "Test query"
        conversation_history = []
        
        messages = QueryRewriteTemplate.format_conversation(
            query=query,
            conversation_history=conversation_history
        )
        
        assert len(messages) == 2  # system + current query only
        assert messages[0].role == "system"
        assert messages[1].role == "user"

    def test_format_conversation_complex_history(self):
        """Test formatting conversation with multi-turn conversation history."""
        query = "What about the second step?"
        conversation_history = [
            ChatMessage(role="user", content="How do I prepare Jeevamrut?"),
            ChatMessage(role="assistant", content="Step 1: Mix ingredients. Step 2: Ferment for 48 hours. Step 3: Dilute before use."),
            ChatMessage(role="user", content="What ingredients do I need?"),
            ChatMessage(role="assistant", content="You need cow dung, cow urine, jaggery, and water.")
        ]
        
        messages = QueryRewriteTemplate.format_conversation(
            query=query,
            conversation_history=conversation_history
        )
        
        assert len(messages) == 6  # system + 4 history + current query
        assert messages[0].role == "system"
        assert messages[-1].role == "user"
        assert query in messages[-1].content

    def test_system_prompt_content(self):
        """Test that system prompt contains expected guidelines."""
        assert "query rewriting assistant" in QueryRewriteTemplate.SYSTEM_PROMPT.lower()
        assert "complete, standalone query" in QueryRewriteTemplate.SYSTEM_PROMPT.lower()
        assert "pronouns" in QueryRewriteTemplate.SYSTEM_PROMPT.lower()

    def test_chat_message_model(self):
        """Test ChatMessage Pydantic model validation."""
        message = ChatMessage(role="user", content="Test content")
        
        assert message.role == "user"
        assert message.content == "Test content"
        
        # Test with system role
        system_msg = ChatMessage(role="system", content="System instruction")
        assert system_msg.role == "system"
        
        # Test with assistant role
        assistant_msg = ChatMessage(role="assistant", content="Assistant response")
        assert assistant_msg.role == "assistant"

    def test_format_conversation_preserves_query(self):
        """Test that the original query is preserved in the formatted messages."""
        query = "Original query text"
        
        messages = QueryRewriteTemplate.format_conversation(query=query, conversation_history=None)
        
        assert "Original query text" in messages[1].content

    def test_format_conversation_instruction_format(self):
        """Test that the rewrite instruction is properly formatted."""
        query = "Test query"
        
        messages = QueryRewriteTemplate.format_conversation(query=query, conversation_history=None)
        
        user_message = messages[1].content
        assert "Current query:" in user_message
        assert "Rewritten query:" in user_message
        assert user_message.index("Current query:") < user_message.index("Rewritten query:")
