"""
Tests for the OpenAI provider implementation.
"""

import pytest
import os
from unittest.mock import MagicMock, AsyncMock, patch
from i_core.provider import ProviderConfig, Message
from i_core.openai_provider import OpenAIProvider


@pytest.fixture
def provider():
    """Create a mock OpenAI provider for testing."""
    provider = OpenAIProvider()
    provider.client = MagicMock()
    provider.encoding = MagicMock()
    provider.config = ProviderConfig(
        api_key="fake-api-key",
        model="gpt-4"
    )
    return provider


def test_initialize():
    """Test initializing the OpenAI provider."""
    provider = OpenAIProvider()
    
    # Mock the OpenAI client
    with patch("openai.OpenAI") as mock_openai, \
         patch("tiktoken.encoding_for_model") as mock_tiktoken:
        
        mock_openai.return_value = MagicMock()
        mock_tiktoken.return_value = MagicMock()
        
        config = ProviderConfig(
            api_key="test-api-key",
            model="gpt-4",
            temperature=0.5,
            max_tokens=2000
        )
        
        result = provider.initialize(config)
        
        assert result is True
        mock_openai.assert_called_once_with(api_key="test-api-key")
        mock_tiktoken.assert_called_once_with("gpt-4")
        assert provider.config == config


@pytest.mark.asyncio
async def test_generate(provider):
    """Test generating a response from the OpenAI provider."""
    # Mock the OpenAI response
    mock_response = MagicMock()
    mock_response.model = "gpt-4"
    mock_response.choices = [
        MagicMock(
            message=MagicMock(content="This is a test response"),
            finish_reason="stop"
        )
    ]
    mock_response.usage = MagicMock(
        prompt_tokens=10,
        completion_tokens=5,
        total_tokens=15
    )
    mock_response.dict = lambda: {"mock": "response"}
    
    # Set up the mock client
    provider.client.chat.completions.create = AsyncMock(return_value=mock_response)
    
    # Create test messages
    messages = [
        Message(role="system", content="You are a helpful assistant."),
        Message(role="user", content="Tell me a joke.")
    ]
    
    # Generate a response
    response = await provider.generate(messages)
    
    # Check that the response is correct
    assert response.content == "This is a test response"
    assert response.model == "gpt-4"
    assert response.usage == {
        "prompt_tokens": 10,
        "completion_tokens": 5,
        "total_tokens": 15
    }
    assert response.finish_reason == "stop"
    assert response.raw_response == {"mock": "response"}


def test_get_token_count(provider):
    """Test counting tokens in a string."""
    provider.encoding.encode.return_value = [1, 2, 3, 4, 5]
    
    count = provider.get_token_count("Test string")
    
    assert count == 5
    provider.encoding.encode.assert_called_once_with("Test string")
