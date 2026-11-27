"""
Integration tests for ConversationService using genuine services.
"""

import pytest
import asyncio
import multiprocessing

from src.config import Settings
from src.ingestion.vector_store.weaviate_client import DockerWeaviateProvider
from src.retrieval.service import RetrievalService
from src.services.conversation import ConversationService
from src.generation.prompt_templates.chat_template import ChatMessage


# Fix for Python 3.14 multiprocessing resource tracker issue
multiprocessing.set_start_method('fork', force=True)


@pytest.mark.asyncio
async def test_conversation_service_without_history():
    """Test the end-to-end conversation service without conversation history."""
    
    settings = Settings()
    weaviate_provider = await DockerWeaviateProvider.create_async(config=settings)
    retrieval_service = RetrievalService(
        vector_store_provider=weaviate_provider,
        default_retriever_type="hybrid",
        similarity_top_k=5,
        hybrid_alpha=0.5,
        enable_query_processing=True,
        config=settings
    )
    conversation_service = ConversationService(
        retrieval_service=retrieval_service,
        enable_query_rewrite=True,
    )
    
    query = "What is natural farming?"
    user_id = "test_user_001"
    
    # Process the query
    tokens = []
    async for token in conversation_service.process_query(
        query=query,
        user_id=user_id,
        conversation_history=None,
    ):
        tokens.append(token)
    
    result = "".join(tokens)
    
    assert isinstance(result, str), "Response should be a string"
    assert len(result) > 0, "Response should not be empty"
    
    print(f"\n✅ Conversation complete without history.")
    print(f"Query: {query}")
    print(f"Response: {result}\n")
    
    await weaviate_provider.aclose()


@pytest.mark.asyncio
async def test_conversation_service_with_history():
    """Test the end-to-end conversation service with conversation history."""
    
    settings = Settings()
    weaviate_provider = await DockerWeaviateProvider.create_async(config=settings)
    retrieval_service = RetrievalService(
        vector_store_provider=weaviate_provider,
        default_retriever_type="hybrid",
        similarity_top_k=5,
        hybrid_alpha=0.5,
        enable_query_processing=True,
        config=settings
    )
    conversation_service = ConversationService(
        retrieval_service=retrieval_service,
        enable_query_rewrite=True,
    )
    
    query = "How much should I use?"
    user_id = "test_user_002"
    conversation_history = [
        ChatMessage(role="user", content="Tell me about Jeevamrut"),
        ChatMessage(role="assistant", content="Jeevamrut is a liquid organic fertilizer made from cow dung, urine, jaggery, and water.")
    ]
    
    # Process the query
    tokens = []
    async for token in conversation_service.process_query(
        query=query,
        user_id=user_id,
        conversation_history=conversation_history,
    ):
        tokens.append(token)
    
    result = "".join(tokens)
    
    assert isinstance(result, str), "Response should be a string"
    assert len(result) > 0, "Response should not be empty"
    
    print(f"\n✅ Conversation complete with history.")
    print(f"Original query: {query}")
    print(f"Conversation history: {len(conversation_history)} messages")
    print(f"Response: {result}\n")
    
    await weaviate_provider.aclose()


@pytest.mark.asyncio
async def test_conversation_service_with_vector_retriever():
    """Test conversation service with vector retriever instead of hybrid."""
    
    settings = Settings()
    weaviate_provider = await DockerWeaviateProvider.create_async(config=settings)
    retrieval_service = RetrievalService(
        vector_store_provider=weaviate_provider,
        default_retriever_type="vector",
        similarity_top_k=3,
        enable_query_processing=True,
        config=settings
    )
    conversation_service = ConversationService(
        retrieval_service=retrieval_service,
        enable_query_rewrite=False,
    )
    
    query = "What are the benefits of organic farming?"
    user_id = "test_user_003"
    
    # Process the query
    tokens = []
    async for token in conversation_service.process_query(
        query=query,
        user_id=user_id,
        retriever_type="vector",
        top_k=3,
    ):
        tokens.append(token)
    
    result = "".join(tokens)
    
    assert isinstance(result, str), "Response should be a string"
    assert len(result) > 0, "Response should not be empty"
    
    print(f"\n✅ Conversation complete with vector retriever.")
    print(f"Query: {query}")
    print(f"Response: {result}\n")
    
    await weaviate_provider.aclose()


@pytest.mark.asyncio
async def test_conversation_service_streaming():
    """Test that conversation service properly streams tokens."""
    
    settings = Settings()
    weaviate_provider = await DockerWeaviateProvider.create_async(config=settings)
    retrieval_service = RetrievalService(
        vector_store_provider=weaviate_provider,
        default_retriever_type="hybrid",
        similarity_top_k=5,
        hybrid_alpha=0.5,
        enable_query_processing=True,
        config=settings
    )
    conversation_service = ConversationService(
        retrieval_service=retrieval_service,
        enable_query_rewrite=True,
    )
    
    query = "Explain soil health management"
    user_id = "test_user_004"
    
    # Process the query and collect tokens
    tokens = []
    async for token in conversation_service.process_query(
        query=query,
        user_id=user_id,
    ):
        tokens.append(token)
        print(token, end="", flush=True)
    
    result = "".join(tokens)
    
    assert isinstance(tokens, list), "Should return a list of tokens"
    assert len(tokens) > 0, "Should receive at least one token"
    assert len(result) > 0, "Complete response should not be empty"
    
    print(f"\n\n✅ Streaming conversation complete.")
    print(f"Total tokens received: {len(tokens)}")
    print(f"Response length: {len(result)} characters\n")
    
    await weaviate_provider.aclose()


if __name__ == "__main__":
    # Run individual tests
    print("=" * 60)
    print("Running conversation service integration tests...")
    print("=" * 60)
    
    asyncio.run(test_conversation_service_without_history())
    asyncio.run(test_conversation_service_with_history())
    asyncio.run(test_conversation_service_with_vector_retriever())
    asyncio.run(test_conversation_service_streaming())
    
    print("=" * 60)
    print("All conversation service tests completed!")
    print("=" * 60)
