import os
import asyncio
import logging
from typing import AsyncGenerator, Optional, List
from dotenv import load_dotenv

from pydantic import BaseModel, Field
from openai import AsyncOpenAI, APITimeoutError, APIConnectionError

from src.utils.logging_config import setup_logging

# 1. Structured logging setup
setup_logging()
logger = logging.getLogger("ollama-service")

# Load environment variables
load_dotenv()


# Configuration management via environment variables with defaults
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
# Ensure /v1 suffix for OpenAI-compatible API
if not OLLAMA_BASE_URL.endswith("/v1"):
    OLLAMA_BASE_URL = OLLAMA_BASE_URL.rstrip("/") + "/v1"
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY", "ollama")                  # Placeholder needed for SDK compatibility
MODEL_NAME = os.getenv("OLLAMA_LLM_MODEL") or os.getenv("OLLAMA_MODEL", "qwen3:8b")
TIMEOUT_SECONDS = float(os.getenv("OLLAMA_TIMEOUT", "120.0"))
MAX_RETRIES = int(os.getenv("OLLAMA_MAX_RETRIES", "2"))


class LLMChatMessage(BaseModel):
    """Data validation layer using Pydantic."""
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str

class OllamaLLMClientManager:
    def __init__(self):
        # OpenAI-Compatible API
        #  Instantiate a single client instance to reuse connection pools efficiently
        self.aclient = AsyncOpenAI(
            base_url=OLLAMA_BASE_URL,
            api_key=OLLAMA_API_KEY,
            timeout=TIMEOUT_SECONDS,
            max_retries=MAX_RETRIES
        )

    async def generate_stream(self, messages: list[LLMChatMessage]) -> AsyncGenerator[str, None]:
        """Streams tokens out of the local model with robust error boundaries."""
        # Convert Pydantic schemas back to dicts for SDK consumption
        formatted_messages = [msg.model_dump() for msg in messages]

        try:
            logger.info("Initiating local inference via Ollama for model: %s", MODEL_NAME)

            # 4. Asynchronous streaming call
            response_stream = await self.aclient.chat.completions.create(
                model=MODEL_NAME,
                messages=formatted_messages,
                stream=True
                # stream_options={"include_usage": True}
            )

            async for chunk in response_stream:
                token = chunk.choices[0].delta.content
                if token:
                    yield token

        # 5. Production Error Handling / Self-Healing Architecture
        except APITimeoutError:
            logger.error("Request timed out. Local host might be under heavy memory stress.")
            raise
        except APIConnectionError as e:
            logger.error(
                "Failed to reach Ollama instance at %s. Ensure 'ollama serve' is running. Error details: %s",
                OLLAMA_BASE_URL, e
            )
            raise
        except Exception as e:
            logger.critical("Unexpected exception occurred during token streaming: %s", str(e), exc_info=True)
            raise

