"""
Configuration management for ME Engineering Assistant.
"""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """Application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # Ignore extra fields from .env
    )

    # LLM Configuration
    llm_provider: str = Field(default="deepseek", description="LLM provider: deepseek, openai, anthropic, local")
    llm_model_name: str = Field(default="deepseek-chat", description="Model name")
    embedding_model_name: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Embedding model name"
    )
    temperature: float = Field(default=0.1, description="LLM temperature")
    max_tokens: int = Field(default=2048, description="Maximum tokens to generate")

    # API Keys
    deepseek_api_key: Optional[str] = Field(default=None, description="DeepSeek API key")
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")

    # MLflow Configuration
    mlflow_tracking_uri: str = Field(default="mlruns", description="MLflow tracking URI")
    mlflow_experiment_name: str = Field(default="ecu_assistant", description="MLflow experiment name")

    # Vector Store Configuration
    vector_store_path: Path = Field(default=Path("data/vector_stores"), description="Vector store path")
    chunk_size: int = Field(default=512, description="Document chunk size")
    chunk_overlap: int = Field(default=50, description="Document chunk overlap")

    # Document Paths
    docs_path: Path = Field(default=Path("docs"), description="Documents path")

    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=5001, description="API port")

    # Retrieval Configuration
    top_k_retrieval: int = Field(default=3, description="Top K documents to retrieve")


def load_config(env_file: Optional[Path] = None) -> Config:
    """
    Load configuration from environment variables.

    Args:
        env_file: Optional path to .env file

    Returns:
        Config object
    """
    if env_file:
        return Config(_env_file=str(env_file))
    return Config()
