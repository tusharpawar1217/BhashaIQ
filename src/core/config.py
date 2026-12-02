"""Configuration management for BhashaIQ."""

from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Database
    database_url: str = Field(
        default="postgresql://bhashaiq_user:password@localhost:5432/bhashaiq",
        description="PostgreSQL connection string"
    )

    # OpenAI
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key"
    )

    # Application
    log_level: str = Field(default="INFO", description="Logging level")
    max_upload_size_mb: int = Field(default=100, description="Max file upload size in MB")
    chunk_size: int = Field(default=1000, description="Text chunk size for embeddings")
    chunk_overlap: int = Field(default=200, description="Chunk overlap size")

    # Retrieval
    top_k_retrieval: int = Field(default=5, description="Number of documents to retrieve")
    rerank_top_k: int = Field(default=3, description="Number of documents after reranking")
    max_retry_attempts: int = Field(default=2, description="Max query rewrite attempts")

    # Security
    api_rate_limit: int = Field(default=100, description="Requests per period")
    api_rate_limit_period: int = Field(default=60, description="Rate limit period in seconds")

    # Embedding Model
    embedding_model: str = Field(
        default="sentence-transformers/multilingual-e5-small",
        description="Multilingual embedding model"
    )
    embedding_dimension: int = Field(default=384, description="Embedding vector dimension")

    @field_validator("openai_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Validate OpenAI API key is provided."""
        if not v or v == "":
            raise ValueError("OPENAI_API_KEY must be set in environment")
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"log_level must be one of {valid_levels}")
        return v.upper()


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
