import asyncio
import pytest
from openai import APIConnectionError, APITimeoutError

from src.generation.llm_client import OllamaLLMClientManager, LLMChatMessage


@pytest.mark.asyncio
async def test_ollama_client_stream():
    """Test OllamaClientManager streaming functionality with sample conversation."""
    manager = OllamaLLMClientManager()

    # Simulating standard chat history state
    conversation = [
        LLMChatMessage(role="system", content="You are a precise, production-oriented coding assistant."),
        LLMChatMessage(role="user", content="Explain the benefits of connection pooling in three bullet points.")
    ]

    print("\n🤖 Local LLM Response Stream:\n" + "-" * 30)

    try:
        # Properly consume async generator output
        async for token in manager.generate_stream(conversation):
            print(token, end="", flush=True)
        print("\n" + "-" * 30 + "\nExecution completed successfully.")

    except (APIConnectionError, APITimeoutError):
        print("\n❌ Execution halted: Failed to communicate with the local AI engine.")
        pytest.skip("Local AI engine not available")
    except Exception as e:
        print("\n❌ Execution halted due to internal system failure.")
        raise

if __name__ == "__main__":
    # Ensure correct event loop handling for CLI execution
    asyncio.run(test_ollama_client_stream())