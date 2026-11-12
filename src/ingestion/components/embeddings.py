import logging

from llama_index.embeddings.ollama import OllamaEmbedding

from src.config import settings

logger = logging.getLogger(__name__)

def build_qwen3_ollama_embedder(config: settings) -> OllamaEmbedding:
    """Initializes local Qwen-3 embedding model via Ollama."""
    logger.info(
        "Initializing OllamaEmbedding with model='%s' at %s",
        config.ollama_embed_model,
        config.ollama_base_url,
    )
    return OllamaEmbedding(
        model_name=config.ollama_embed_model,
        base_url=config.ollama_base_url,
        embed_batch_size=config.embed_batch_size,
        client_kwargs={"timeout": config.ollama_request_timeout},
    )

