"""
Core AI provider interface definitions.
This module defines the standard interfaces that all AI providers must implement.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel


class ProviderConfig(BaseModel):
    """Configuration for an AI provider."""
    
    api_key: Optional[str] = None
    model: str
    temperature: float = 0.7
    max_tokens: int = 1000
    additional_params: Dict[str, Any] = {}


class Message(BaseModel):
    """Represents a single message in a conversation."""
    
    role: str  # "system", "user", "assistant", "function"
    content: str
    name: Optional[str] = None  # Used for function messages


class AIResponse(BaseModel):
    """Standard response format from AI providers."""
    
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str
    raw_response: Optional[Dict[str, Any]] = None


class AIProvider(ABC):
    """Abstract base class that all AI providers must implement."""
    
    @abstractmethod
    def initialize(self, config: ProviderConfig) -> bool:
        """Initialize the provider with the given configuration."""
        pass
    
    @abstractmethod
    async def generate(self, messages: List[Message], **kwargs) -> AIResponse:
        """Generate a response based on the provided messages."""
        pass
    
    @abstractmethod
    def get_token_count(self, text: str) -> int:
        """Count the number of tokens in the provided text."""
        pass
