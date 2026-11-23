"""
Integration tests for ResponseGenerator.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from llama_index.core.schema import NodeWithScore, TextNode

from src.generation.generator import ResponseGenerator
from src.generation.prompt_templates.chat_template import ChatMessage
from openai import APIConnectionError, APITimeoutError


class TestResponseGenerator:
    """Test suite for ResponseGenerator class."""

    @pytest.fixture
    def generator(self):
        """Create a ResponseGenerator instance for testing."""
        return ResponseGenerator()

    def test_initialization(self, generator):
        """Test that ResponseGenerator initializes correctly."""
        assert generator.llm_client is not None
        assert hasattr(generator, '_convert_to_llm_messages')

    def test_convert_to_llm_messages_chat_template(self, generator):
        """Test converting chat template messages to LLM client messages."""
        chat_messages = [
            ChatMessage(role="system", content="System prompt"),
            ChatMessage(role="user", content="User query")
        ]
        
        llm_messages = generator._convert_to_llm_messages(chat_messages)
        
        assert len(llm_messages) == 2
        assert llm_messages[0].role == "system"
        assert llm_messages[0].content == "System prompt"
        assert llm_messages[1].role == "user"
        assert llm_messages[1].content == "User query"

    def test_convert_to_llm_messages_qa_template(self, generator):
        """Test converting QA template messages to LLM client messages."""
        from src.generation.prompt_templates.qa_template import QAMessage
        
        qa_messages = [
            QAMessage(role="system", content="System prompt"),
            QAMessage(role="user", content="User query")
        ]
        
        llm_messages = generator._convert_to_llm_messages(qa_messages)
        
        assert len(llm_messages) == 2
        assert llm_messages[0].role == "system"
        assert llm_messages[1].role == "user"

    @pytest.mark.asyncio
    async def test_rewrite_query_without_history(self, generator):
        """Test query rewriting without conversation history."""
        query = "What is natural farming?"
        
        # Mock the LLM client's generate_stream method to capture messages
        captured_messages = []

        await generator.rewrite_query(query=query, conversation_history=None)
        
        # Verify the LLM was called with proper query rewriting messages
        assert len(captured_messages) == 2
        assert captured_messages[0].role == "system"
        assert "query rewriting assistant" in captured_messages[0].content.lower()
        assert captured_messages[1].role == "user"
        assert query in captured_messages[1].content
        assert "Rewritten query:" in captured_messages[1].content

    @pytest.mark.asyncio
    async def test_rewrite_query_with_history(self, generator):
        """Test query rewriting with conversation history."""
        query = "How much should I use?"
        conversation_history = [
            ChatMessage(role="user", content="Tell me about Jeevamrut"),
            ChatMessage(role="assistant", content="Jeevamrut is a liquid organic fertilizer.")
        ]
        
        # Mock the LLM client's generate_stream method to capture messages
        captured_messages = []
        # async def mock_stream(messages):
        #     captured_messages.extend(messages)
        #     yield ""  # Yield empty to be a valid async generator
        #
        # generator.llm_client.generate_stream = mock_stream
        
        await generator.rewrite_query(query=query, conversation_history=conversation_history)
        
        # Verify the LLM was called with conversation history included
        assert len(captured_messages) == 4  # system + 2 history + current query
        assert captured_messages[0].role == "system"
        assert captured_messages[1].role == "user"
        assert "Tell me about Jeevamrut" in captured_messages[1].content
        assert captured_messages[2].role == "assistant"
        assert "Jeevamrut is a liquid organic fertilizer" in captured_messages[2].content
        assert captured_messages[3].role == "user"
        assert query in captured_messages[3].content

    @pytest.mark.asyncio
    async def test_rewrite_query_strips_whitespace(self, generator):
        """Test that rewritten query has whitespace stripped."""
        query = "Test query"
        
        # Mock the LLM client's generate_stream method with extra whitespace
        async def mock_stream(messages):
            yield "  Rewritten query with spaces  "
        
        generator.llm_client.generate_stream = mock_stream
        
        result = await generator.rewrite_query(query=query, conversation_history=None)
        
        assert result == "Rewritten query with spaces"

    @pytest.mark.asyncio
    async def test_generate_with_string_contexts(self, generator):
        """Test response generation with NodeWithScore objects."""
        query = "What is natural farming?"
        node1 = NodeWithScore(node=TextNode(text="Natural farming is chemical-free."), score=0.9)
        node2 = NodeWithScore(node=TextNode(text="It uses organic methods."), score=0.85)
        
        # Mock the LLM client's generate_stream method
        async def mock_stream(messages):
            yield "Natural farming is a chemical-free agricultural approach that uses organic methods."
        
        generator.llm_client.generate_stream = mock_stream
        
        tokens = []
        async for token in generator.generate(query=query, context=[node1, node2]):
            tokens.append(token)
        
        result = "".join(tokens)
        assert "Natural farming" in result

    @pytest.mark.asyncio
    async def test_generate_with_node_with_score(self, generator):
        """Test response generation with NodeWithScore objects."""
        query = "How to prepare Jeevamrut?"
        node1 = NodeWithScore(node=TextNode(text="Mix cow dung, cow urine, jaggery, and water."), score=0.9)
        node2 = NodeWithScore(node=TextNode(text="Ferment for 48 hours."), score=0.85)
        
        # Mock the LLM client's generate_stream method
        async def mock_stream(messages):
            yield "To prepare Jeevamrut, mix cow dung, cow urine, jaggery, and water, then ferment for 48 hours."
        
        generator.llm_client.generate_stream = mock_stream
        
        tokens = []
        async for token in generator.generate(query=query, context=[node1, node2]):
            tokens.append(token)
        
        result = "".join(tokens)
        assert "Jeevamrut" in result

    @pytest.mark.asyncio
    async def test_generate_with_source_metadata(self, generator):
        """Test response generation with source metadata."""
        query = "What are the benefits?"
        node1 = NodeWithScore(node=TextNode(text="Benefit 1"), score=0.9)
        node2 = NodeWithScore(node=TextNode(text="Benefit 2"), score=0.85)
        source_metadata = [
            {"document": "Handbook.pdf", "page": 10},
            {"document": "Guide.pdf", "page": 25}
        ]
        
        # Mock the LLM client's generate_stream method
        async def mock_stream(messages):
            yield "The benefits include improved soil health and reduced chemical dependency."
        
        generator.llm_client.generate_stream = mock_stream
        
        tokens = []
        async for token in generator.generate(
            query=query,
            context=[node1, node2],
            source_metadata=source_metadata
        ):
            tokens.append(token)
        
        result = "".join(tokens)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_generate_streaming(self, generator):
        """Test that generate properly streams tokens."""
        query = "Test query"
        node = NodeWithScore(node=TextNode(text="Test context"), score=0.9)
        
        # Mock the LLM client to yield multiple tokens
        async def mock_stream(messages):
            for token in ["This ", "is ", "a ", "streamed ", "response."]:
                yield token
        
        generator.llm_client.generate_stream = mock_stream
        
        tokens = []
        async for token in generator.generate(query=query, context=[node]):
            tokens.append(token)
        
        assert tokens == ["This ", "is ", "a ", "streamed ", "response."]
        assert "".join(tokens) == "This is a streamed response."

    @pytest.mark.asyncio
    async def test_rewrite_query_error_handling(self, generator):
        """Test error handling in rewrite_query."""
        query = "Test query"
        
        # Mock the LLM client to raise an error (as async generator)
        async def mock_stream_error(messages):
            raise Exception("Connection failed")
            yield  # Required for async generator
        
        generator.llm_client.generate_stream = mock_stream_error
        
        with pytest.raises(Exception):
            await generator.rewrite_query(query=query, conversation_history=None)

    @pytest.mark.asyncio
    async def test_generate_error_handling(self, generator):
        """Test error handling in generate."""
        query = "Test query"
        node = NodeWithScore(node=TextNode(text="Test context"), score=0.9)
        
        # Mock the LLM client to raise an error (as async generator)
        async def mock_stream_error(messages):
            raise Exception("Request timed out")
            yield  # Required for async generator
        
        generator.llm_client.generate_stream = mock_stream_error
        
        with pytest.raises(Exception):
            tokens = []
            async for token in generator.generate(query=query, context=[node]):
                tokens.append(token)

    @pytest.mark.asyncio
    async def test_generate_empty_context(self, generator):
        """Test generation with empty context."""
        query = "Test query"
        contexts = []
        
        # Mock the LLM client's generate_stream method
        async def mock_stream(messages):
            yield "I don't have enough information in the provided context to answer this question."
        
        generator.llm_client.generate_stream = mock_stream
        
        tokens = []
        async for token in generator.generate(query=query, context=contexts):
            tokens.append(token)
        
        result = "".join(tokens)
        assert len(result) > 0
