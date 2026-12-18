"""
This uses pydantic-settings to manage environment variables and enforce strict type validation.
"""

from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Anchors to 'AgriBuddy/'
PROJECT_ROOT = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Data Paths
    input_dir: Path = Field(
        default=PROJECT_ROOT.parent / "data" / "handbooks",
        description="Directory containing raw documents for ingestion.",
    )
    cache_dir: Path = Field(default=PROJECT_ROOT.parent / ".cache" / "ingestion_pipeline")

    # Ollama Qwen-3 Embedding Settings
    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_embed_model: str = Field(default="qwen3-embedding:0.6b")
    embed_batch_size: int = Field(default=16)
    ollama_request_timeout: float = Field(default=30.0)

    # Weaviate Settings
    weaviate_http_host: str = Field(default="localhost")
    weaviate_http_port: int = Field(default=8080)
    weaviate_grpc_port: int = Field(default=50051)
    weaviate_collection_name: str = Field(default="AgriculturalPractices")

    # Chunking & Domain Settings
    max_chunk_tokens: int = Field(default=512)
    domain_tag: str = Field(default="agriculture")
    chunking_tokenizer_model: str = Field(default="Qwen/Qwen2.5-0.5B")
    retrieval_topk: int = 15

    # Retrieval Settings
    default_retriever_type: str = Field(default="hybrid")
    reranker_model_name: str = Field(default="BAAI/bge-reranker-base")
    rerank_topk: int = 5

    # Redis Settings (Celery broker/backend)
    redis_host: str = Field(default="localhost")
    redis_port: int = Field(default=6379)
    redis_db: int = Field(default=0)


settings = Settings()