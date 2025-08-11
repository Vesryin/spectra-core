"""
Core AI utilities and helpers.
"""

from .config import (
    SpectraConfig,
    ProviderSettings,
    MemorySettings,
    ConfigManager,
    get_config,
    update_config,
    save_config
)

from .logging import (
    SpectraLogger,
    SpectraFormatter,
    get_logger,
    setup_logging
)

from .cache import (
    SpectraCache,
    CacheBackend,
    FileCacheBackend,
    MemoryCacheBackend,
    get_cache,
    cached
)

from .api_schemas import (
    ProviderType,
    ToneType,
    ChatRequest,
    ChatResponse,
    TokenUsage,
    MemorySearchRequest,
    MemoryEntry,
    MemorySearchResponse,
    TemplateRequest,
    TemplateResponse,
    SchemaValidationRequest,
    SchemaValidationResponse,
    ConversionRequest,
    ConversionResponse,
    HealthResponse,
    ErrorResponse,
    create_chat_request,
    create_error_response,
    validate_provider_config,
)

from .web_integration import (
    generate_typescript_types,
    generate_openapi_spec,
    pydantic_to_typescript_interface,
    json_schema_to_ts_type,
    generate_api_client_types,
)

from .ecosystem_validator import (
    EcosystemValidator,
)

__all__ = [
    # Config
    "SpectraConfig",
    "ProviderSettings", 
    "MemorySettings",
    "ConfigManager",
    "get_config",
    "update_config",
    "save_config",
    
    # Logging
    "SpectraLogger",
    "SpectraFormatter",
    "get_logger",
    "setup_logging",
    
    # Caching
    "SpectraCache",
    "CacheBackend",
    "FileCacheBackend",
    "MemoryCacheBackend",
    "get_cache",
    "cached",
    
    # API Schemas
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
    
    # Web Integration
    "generate_typescript_types",
    "generate_openapi_spec",
    "pydantic_to_typescript_interface",
    "json_schema_to_ts_type",
    "generate_api_client_types",
    
    # Ecosystem Validation
    "EcosystemValidator",
]
