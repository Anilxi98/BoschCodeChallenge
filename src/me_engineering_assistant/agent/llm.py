"""
LLM factory for creating language models.

Supports multiple providers:
- deepseek: DeepSeek API (recommended - cheap and fast)
- openai: OpenAI API (for production)
- anthropic: Anthropic API (for production)
- local: Local Hugging Face models (for development only)
"""

import os
from typing import Any, Optional

from langchain_community.llms import HuggingFacePipeline
from langchain_community.chat_models import ChatHuggingFace
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline


def create_llm(
    provider: str = "deepseek",  # Changed default to DeepSeek
    model_name: str = "deepseek-chat",  # DeepSeek model
    temperature: float = 0.1,
    max_tokens: int = 2048,
    api_key: Optional[str] = None,
    **kwargs: Any,
) -> BaseChatModel:
    """
    Create a language model instance.

    Args:
        provider: LLM provider (deepseek, openai, anthropic, local, huggingface)
        model_name: Model name
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        api_key: API key for cloud providers (reads from env var if not provided)
        **kwargs: Additional arguments

    Returns:
        Language model instance

    Examples:
        # For production with DeepSeek (recommended - cheapest):
        llm = create_llm(provider="deepseek", model_name="deepseek-chat")

        # For production with OpenAI:
        llm = create_llm(provider="openai", model_name="gpt-3.5-turbo")

        # For development (local testing):
        llm = create_llm(provider="local", model_name="microsoft/phi-3-mini-4k-instruct")
    """
    if provider == "deepseek":
        return _create_deepseek_llm(model_name, temperature, max_tokens, api_key, **kwargs)
    if provider == "openai":
        return _create_openai_llm(model_name, temperature, max_tokens, api_key, **kwargs)
    if provider == "anthropic":
        return _create_anthropic_llm(model_name, temperature, max_tokens, api_key, **kwargs)
    if provider in ("local", "huggingface"):
        return _create_local_llm(model_name, temperature, max_tokens, **kwargs)
    raise ValueError(f"Unsupported provider: {provider}")


def _create_deepseek_llm(
    model_name: str = "deepseek-chat",
    temperature: float = 0.1,
    max_tokens: int = 2048,
    api_key: Optional[str] = None,
    **kwargs: Any,
) -> BaseChatModel:
    """
    Create a DeepSeek LLM (recommended for production - cheapest option).

    DeepSeek API: https://platform.deepseek.com/
    Pricing: 1 yuan / 1M tokens (extremely cheap!)

    Args:
        model_name: DeepSeek model name (deepseek-chat, deepseek-coder)
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        api_key: DeepSeek API key (defaults to DEEPSEEK_API_KEY env var)
        **kwargs: Additional arguments

    Returns:
        Chat model instance
    """
    api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError(
            "DeepSeek API key not found. Set DEEPSEEK_API_KEY environment variable "
            "or pass api_key parameter. Get your key at: https://platform.deepseek.com/"
        )

    return ChatOpenAI(
        model=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=api_key,
        base_url="https://api.deepseek.com",  # DeepSeek API endpoint
        **kwargs,
    )


def _create_openai_llm(
    model_name: str = "gpt-3.5-turbo",
    temperature: float = 0.1,
    max_tokens: int = 2048,
    api_key: Optional[str] = None,
    **kwargs: Any,
) -> BaseChatModel:
    """
    Create an OpenAI LLM.

    Args:
        model_name: OpenAI model name (gpt-3.5-turbo, gpt-4, etc.)
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        **kwargs: Additional arguments

    Returns:
        Chat model instance
    """
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OpenAI API key not found. Set OPENAI_API_KEY environment variable "
            "or pass api_key parameter."
        )

    return ChatOpenAI(
        model=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=api_key,
        **kwargs,
    )


def _create_anthropic_llm(
    model_name: str = "claude-3-haiku-20240307",
    temperature: float = 0.1,
    max_tokens: int = 2048,
    api_key: Optional[str] = None,
    **kwargs: Any,
) -> BaseChatModel:
    """
    Create an Anthropic LLM (alternative for production).

    Args:
        model_name: Anthropic model name
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
        **kwargs: Additional arguments

    Returns:
        Chat model instance
    """
    try:
        from langchain_anthropic import ChatAnthropic
    except ImportError as exc:
        raise ImportError(
            "langchain-anthropic not installed. Install with: pip install langchain-anthropic"
        ) from exc

    api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "Anthropic API key not found. Set ANTHROPIC_API_KEY environment variable "
            "or pass api_key parameter."
        )

    return ChatAnthropic(
        model=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=api_key,
        **kwargs,
    )


def _create_local_llm(
    model_name: str,
    temperature: float = 0.1,
    max_tokens: int = 2048,
    **kwargs: Any,
) -> BaseChatModel:
    """
    Create a local Hugging Face LLM.

    Args:
        model_name: Hugging Face model name
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        **kwargs: Additional arguments

    Returns:
        Chat model instance
    """
    try:
        # Load model and tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype="auto",
            device_map="auto",
            trust_remote_code=True,
        )

        # Create pipeline
        pipe = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            max_new_tokens=max_tokens,
            temperature=temperature,
            do_sample=temperature > 0,
            return_full_text=False,
            **kwargs,
        )

        # Wrap in LangChain
        llm = HuggingFacePipeline(pipeline=pipe)
        return ChatHuggingFace(llm=llm)

    except Exception as e:
        raise RuntimeError(f"Failed to create local LLM: {e}") from e
