"""
OpenAI provider implementation.
This module implements the AIProvider interface for OpenAI's API.
"""

import openai
from typing import Dict, List, Optional, Any
import tiktoken
import asyncio
from loguru import logger

from i_core.provider import AIProvider, ProviderConfig, Message, AIResponse


class OpenAIProvider(AIProvider):
    """Implementation of AIProvider for OpenAI."""
    
    def __init__(self):
        self.client = None
        self.config = None
        self.encoding = None
    
    def initialize(self, config: ProviderConfig) -> bool:
        """Initialize the OpenAI client with the given configuration."""
        try:
            self.config = config
            self.client = openai.OpenAI(api_key=config.api_key)
            self.encoding = tiktoken.encoding_for_model(config.model)
            logger.info(f"OpenAI provider initialized with model {config.model}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI provider: {str(e)}")
            return False
    
    async def generate(self, messages: List[Message], **kwargs) -> AIResponse:
        """Generate a response using OpenAI's API."""
        if not self.client:
            raise RuntimeError("OpenAI provider not initialized. Call initialize() first.")
        
        # Convert Messages to the format expected by OpenAI
        openai_messages = [msg.dict() for msg in messages]
        
        # Combine kwargs with the config
        params = {
            "model": self.config.model,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            **self.config.additional_params,
            **kwargs
        }
        
        try:
            response = await asyncio.to_thread(
                self.client.chat.completions.create,
                messages=openai_messages,
                **params
            )
            
            result = AIResponse(
                content=response.choices[0].message.content,
                model=response.model,
                usage={
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                },
                finish_reason=response.choices[0].finish_reason,
                raw_response=response.dict() if hasattr(response, "dict") else None
            )
            
            return result
            
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise
    
    def get_token_count(self, text: str) -> int:
        """Count the number of tokens in the provided text."""
        if not self.encoding:
            raise RuntimeError("Encoding not initialized. Call initialize() first.")
        
        return len(self.encoding.encode(text))
