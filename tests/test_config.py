"""
Test configuration management.
"""

import pytest
from pathlib import Path
from me_engineering_assistant.utils.config import Config, load_config


def test_default_config():
    """Test default configuration values."""
    config = Config()

    assert config.llm_provider == "local"
    assert config.temperature == 0.1
    assert config.max_tokens == 2048
    assert config.top_k_retrieval == 3


def test_config_from_env():
    """Test loading config from environment."""
    config = Config(llm_provider="huggingface")

    assert config.llm_provider == "huggingface"


def test_vector_store_path():
    """Test vector store path configuration."""
    config = Config(vector_store_path=Path("test/path"))

    assert config.vector_store_path == Path("test/path")
