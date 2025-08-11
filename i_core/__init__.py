"""
Core AI provider interfaces and implementations.
"""

from i_core.provider import AIProvider, ProviderConfig, Message, AIResponse
from i_core.openai_provider import OpenAIProvider
from i_core.claude_provider import ClaudeProvider
from i_core.huggingface_provider import HuggingFaceProvider, HuggingFaceConfig, create_huggingface_provider

__all__ = [
    "AIProvider", 
    "ProviderConfig", 
    "Message", 
    "AIResponse",
    "OpenAIProvider",
    "ClaudeProvider",
    "HuggingFaceProvider",
    "HuggingFaceConfig",
    "create_huggingface_provider"
]
