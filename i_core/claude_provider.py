"""
Anthropic Claude provider implementation.
This module implements the AIProvider interface for Anthropic's Claude API.
"""

import anthropic
from typing import Dict, List, Optional, Any
import tiktoken  # For token counting approximation
import asyncio
from loguru import logger

from i_core.provider import AIProvider, ProviderConfig, Message, AIResponse


class ClaudeProvider(AIProvider):
    """Implementation of AIProvider for Anthropic's Claude."""
    
    def __init__(self):
        self.client = None
        self.config = None
        # Claude doesn't have an official tokenizer, we'll use GPT's as approximation
        self.encoding = None
    
    def initialize(self, config: ProviderConfig) -> bool:
        """Initialize the Claude client with the given configuration."""
        try:
            self.config = config
            self.client = anthropic.Anthropic(api_key=config.api_key)
            # Use cl100k_base for tokenization approximation
            self.encoding = tiktoken.get_encoding("cl100k_base")
            logger.info(f"Claude provider initialized with model {config.model}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Claude provider: {str(e)}")
            return False
    
    async def generate(self, messages: List[Message], **kwargs) -> AIResponse:
        """Generate a response using Anthropic's API."""
        if not self.client:
            raise RuntimeError("Claude provider not initialized. Call initialize() first.")
        
        # Convert our Message objects to Anthropic's format
        # Anthropic uses a different format than OpenAI
        anthropic_messages = []
        for msg in messages:
            if msg.role == "system":
                # Claude handles system prompts differently
                system_prompt = msg.content
                continue
            elif msg.role == "user":
                anthropic_messages.append({"role": "user", "content": msg.content})
            elif msg.role == "assistant":
                anthropic_messages.append({"role": "assistant", "content": msg.content})
            # Claude doesn't support function messages directly
        
        # Combine kwargs with the config
        params = {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            **self.config.additional_params,
            **kwargs
        }
        
        if "system_prompt" in locals():
            params["system"] = system_prompt
        
        try:
            response = await asyncio.to_thread(
                self.client.messages.create,
                messages=anthropic_messages,
                **params
            )
            
            # Estimate token usage since Anthropic doesn't provide it directly
            prompt_tokens = sum(self.get_token_count(msg.content) for msg in messages)
            completion_tokens = self.get_token_count(response.content[0].text)
            
            result = AIResponse(
                content=response.content[0].text,
                model=response.model,
                usage={
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": prompt_tokens + completion_tokens
                },
                finish_reason=response.stop_reason,
                raw_response=response.dict() if hasattr(response, "dict") else None
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Claude API error: {str(e)}")
            raise
    
    def get_token_count(self, text: str) -> int:
        """
        Count the number of tokens in the provided text.
        
        Note: This is an approximation since Anthropic doesn't provide
        a public tokenizer. We use tiktoken's cl100k_base for estimation.
        """
        if not self.encoding:
            raise RuntimeError("Encoding not initialized. Call initialize() first.")
        
        return len(self.encoding.encode(text))
