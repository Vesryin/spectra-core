"""
API Integration utilities for Spectra Core.

These utilities help integrate spectra-core with the spectra-api FastAPI backend.
"""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field
from enum import Enum


class ProviderType(str, Enum):
    """Supported AI providers."""
    OPENAI = "openai"
    CLAUDE = "claude"
    HUGGINGFACE = "huggingface"
    LOCAL = "local"


class ToneType(str, Enum):
    """Response tone options."""
    PROFESSIONAL = "professional"
    FRIENDLY = "friendly"
    CONCISE = "concise"
    DETAILED = "detailed"


class ChatRequest(BaseModel):
    """Request model for chat completions."""
    message: str = Field(..., description="User message content")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    provider: ProviderType = Field(ProviderType.HUGGINGFACE, description="AI provider to use")
    model: Optional[str] = Field("teknium/OpenHermes-2.5-Mistral-7B", description="Specific model to use")
    tone: Optional[ToneType] = Field(None, description="Response tone")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0, description="Response creativity")
    max_tokens: Optional[int] = Field(None, gt=0, description="Maximum response tokens")
    system_message: Optional[str] = Field(None, description="System prompt override")
    use_memory: bool = Field(True, description="Whether to use conversation memory")
    use_knowledge: bool = Field(False, description="Whether to search knowledge base")


class TokenUsage(BaseModel):
    """Token usage information."""
    input_tokens: int = Field(..., description="Input tokens consumed")
    output_tokens: int = Field(..., description="Output tokens generated") 
    total_tokens: int = Field(..., description="Total tokens used")


class ChatResponse(BaseModel):
    """Response model for chat completions."""
    response: str = Field(..., description="AI response content")
    conversation_id: str = Field(..., description="Conversation ID")
    provider: ProviderType = Field(..., description="Provider used")
    model: str = Field(..., description="Model used")
    token_usage: TokenUsage = Field(..., description="Token consumption details")
    duration_ms: float = Field(..., description="Response time in milliseconds")
    cached: bool = Field(False, description="Whether response was cached")


class MemorySearchRequest(BaseModel):
    """Request model for memory search."""
    query: str = Field(..., description="Search query")
    conversation_id: Optional[str] = Field(None, description="Conversation to search within")
    top_k: int = Field(5, ge=1, le=20, description="Number of results to return")
    similarity_threshold: float = Field(0.7, ge=0.0, le=1.0, description="Minimum similarity score")


class MemoryEntry(BaseModel):
    """Memory entry model."""
    id: str = Field(..., description="Entry ID")
    content: str = Field(..., description="Entry content")
    timestamp: str = Field(..., description="ISO timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    similarity_score: Optional[float] = Field(None, description="Similarity score for search results")


class MemorySearchResponse(BaseModel):
    """Response model for memory search."""
    results: List[MemoryEntry] = Field(..., description="Search results")
    total_found: int = Field(..., description="Total matching entries")
    query: str = Field(..., description="Original query")


class TemplateRequest(BaseModel):
    """Request model for template rendering."""
    template_name: str = Field(..., description="Template name")
    variables: Dict[str, Any] = Field(default_factory=dict, description="Template variables")


class TemplateResponse(BaseModel):
    """Response model for template rendering."""
    rendered: str = Field(..., description="Rendered template")
    template_name: str = Field(..., description="Template used")
    variables_used: List[str] = Field(..., description="Variables that were substituted")


class SchemaValidationRequest(BaseModel):
    """Request model for TypeScript schema validation."""
    schema: str = Field(..., description="TypeScript interface definition")
    data: Dict[str, Any] = Field(..., description="Data to validate")


class SchemaValidationResponse(BaseModel):
    """Response model for schema validation."""
    valid: bool = Field(..., description="Whether data is valid")
    errors: List[str] = Field(default_factory=list, description="Validation errors")
    schema_name: Optional[str] = Field(None, description="Extracted interface name")


class ConversionRequest(BaseModel):
    """Request model for TypeScript conversion."""
    typescript_code: str = Field(..., description="TypeScript interface code")
    target_format: str = Field("pydantic", description="Target format (pydantic, openapi)")


class ConversionResponse(BaseModel):
    """Response model for TypeScript conversion."""
    converted_code: str = Field(..., description="Converted code/schema")
    source_format: str = Field("typescript", description="Source format")
    target_format: str = Field(..., description="Target format")
    interface_name: Optional[str] = Field(None, description="Extracted interface name")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="spectra-core version")
    providers: Dict[str, bool] = Field(..., description="Provider availability")
    memory_stats: Dict[str, Any] = Field(..., description="Memory system statistics")
    cache_stats: Dict[str, Any] = Field(..., description="Cache statistics")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    request_id: Optional[str] = Field(None, description="Request ID for tracking")


# Helper functions for API integration

def create_chat_request(
    message: str,
    conversation_id: Optional[str] = None,
    provider: Union[str, ProviderType] = ProviderType.HUGGINGFACE,
    **kwargs
) -> ChatRequest:
    """Helper to create a ChatRequest."""
    if isinstance(provider, str):
        provider = ProviderType(provider)
    
    return ChatRequest(
        message=message,
        conversation_id=conversation_id,
        provider=provider,
        **kwargs
    )


def create_error_response(
    error_type: str,
    message: str,
    details: Optional[Dict[str, Any]] = None,
    request_id: Optional[str] = None
) -> ErrorResponse:
    """Helper to create an ErrorResponse."""
    return ErrorResponse(
        error=error_type,
        message=message,
        details=details,
        request_id=request_id
    )


def validate_provider_config(provider: ProviderType, config: Dict[str, Any]) -> List[str]:
    """Validate provider configuration."""
    errors = []
    
    if provider == ProviderType.OPENAI:
        if not config.get("api_key"):
            errors.append("OpenAI API key is required")
        if not config.get("model"):
            errors.append("OpenAI model is required")
    
    elif provider == ProviderType.CLAUDE:
        if not config.get("api_key"):
            errors.append("Anthropic API key is required")
        if not config.get("model"):
            errors.append("Claude model is required")
    
    return errors


# Export all models for easy import
__all__ = [
    "ProviderType",
    "ToneType", 
    "ChatRequest",
    "ChatResponse",
    "TokenUsage",
    "MemorySearchRequest",
    "MemoryEntry",
    "MemorySearchResponse",
    "TemplateRequest",
    "TemplateResponse",
    "SchemaValidationRequest",
    "SchemaValidationResponse",
    "ConversionRequest",
    "ConversionResponse",
    "HealthResponse",
    "ErrorResponse",
    "create_chat_request",
    "create_error_response",
    "validate_provider_config",
]
