"""
Web Integration utilities for Spectra Core.

These utilities help integrate spectra-core with the spectra-web Next.js frontend.
"""

import json
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
from s_utils import ts_interface_to_pydantic, ts_to_openapi_schema
from .api_schemas import (
    ChatRequest, ChatResponse, TokenUsage,
    MemorySearchRequest, MemoryEntry, MemorySearchResponse,
    TemplateRequest, TemplateResponse,
    SchemaValidationRequest, SchemaValidationResponse,
    ConversionRequest, ConversionResponse,
    HealthResponse, ErrorResponse,
    ProviderType, ToneType
)


def generate_typescript_types(output_dir: str = "./types") -> Dict[str, str]:
    """
    Generate TypeScript type definitions from API schemas.
    
    Args:
        output_dir: Directory to save TypeScript files
        
    Returns:
        Dictionary mapping filename to generated content
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    generated_files = {}
    
    # Generate types for all API schema models
    schemas = {
        "ChatRequest": ChatRequest,
        "ChatResponse": ChatResponse,
        "TokenUsage": TokenUsage,
        "MemorySearchRequest": MemorySearchRequest,
        "MemoryEntry": MemoryEntry,
        "MemorySearchResponse": MemorySearchResponse,
        "TemplateRequest": TemplateRequest,
        "TemplateResponse": TemplateResponse,
        "SchemaValidationRequest": SchemaValidationRequest,
        "SchemaValidationResponse": SchemaValidationResponse,
        "ConversionRequest": ConversionRequest,
        "ConversionResponse": ConversionResponse,
        "HealthResponse": HealthResponse,
        "ErrorResponse": ErrorResponse,
    }
    
    # Generate enum types
    enum_content = '''// Generated enum types from spectra-core
export type ProviderType = "openai" | "claude";

export type ToneType = "professional" | "friendly" | "concise" | "detailed";

export const PROVIDER_TYPES = {
  OPENAI: "openai" as const,
  CLAUDE: "claude" as const,
} as const;

export const TONE_TYPES = {
  PROFESSIONAL: "professional" as const,
  FRIENDLY: "friendly" as const,
  CONCISE: "concise" as const,
  DETAILED: "detailed" as const,
} as const;
'''
    
    # Generate interface types
    interface_content = '''// Generated interface types from spectra-core
'''
    
    for name, schema_class in schemas.items():
        # Convert Pydantic model to TypeScript interface
        try:
            schema_dict = schema_class.model_json_schema()
            ts_interface = pydantic_to_typescript_interface(name, schema_dict)
            interface_content += f"\n{ts_interface}\n"
        except Exception as e:
            print(f"Warning: Could not generate TypeScript for {name}: {e}")
    
    # Save files
    enum_file = output_path / "enums.ts"
    interface_file = output_path / "interfaces.ts" 
    
    enum_file.write_text(enum_content)
    interface_file.write_text(interface_content)
    
    generated_files["enums.ts"] = enum_content
    generated_files["interfaces.ts"] = interface_content
    
    # Generate API client types
    api_client_content = generate_api_client_types()
    api_client_file = output_path / "api-client.ts"
    api_client_file.write_text(api_client_content)
    generated_files["api-client.ts"] = api_client_content
    
    return generated_files


def pydantic_to_typescript_interface(name: str, schema: Dict[str, Any]) -> str:
    """Convert Pydantic JSON schema to TypeScript interface."""
    properties = schema.get("properties", {})
    required = schema.get("required", [])
    
    interface_lines = [f"export interface {name} {{"]
    
    for prop_name, prop_schema in properties.items():
        prop_type = json_schema_to_ts_type(prop_schema)
        optional = "" if prop_name in required else "?"
        description = prop_schema.get("description", "")
        
        if description:
            interface_lines.append(f"  /** {description} */")
        
        interface_lines.append(f"  {prop_name}{optional}: {prop_type};")
    
    interface_lines.append("}")
    
    return "\n".join(interface_lines)


def json_schema_to_ts_type(schema: Dict[str, Any]) -> str:
    """Convert JSON schema type to TypeScript type."""
    schema_type = schema.get("type")
    
    if schema_type == "string":
        enum_values = schema.get("enum")
        if enum_values:
            return " | ".join(f'"{val}"' for val in enum_values)
        return "string"
    
    elif schema_type == "number":
        return "number"
    
    elif schema_type == "integer":
        return "number"
    
    elif schema_type == "boolean":
        return "boolean"
    
    elif schema_type == "array":
        items_schema = schema.get("items", {})
        item_type = json_schema_to_ts_type(items_schema)
        return f"{item_type}[]"
    
    elif schema_type == "object":
        properties = schema.get("properties")
        if properties:
            # Generate inline object type
            prop_types = []
            required = schema.get("required", [])
            
            for prop_name, prop_schema in properties.items():
                prop_type = json_schema_to_ts_type(prop_schema)
                optional = "" if prop_name in required else "?"
                prop_types.append(f"{prop_name}{optional}: {prop_type}")
            
            return f"{{ {'; '.join(prop_types)} }}"
        else:
            return "Record<string, any>"
    
    # Handle $ref or anyOf/oneOf
    if "$ref" in schema:
        ref_name = schema["$ref"].split("/")[-1]
        return ref_name
    
    if "anyOf" in schema:
        types = [json_schema_to_ts_type(s) for s in schema["anyOf"]]
        return " | ".join(types)
    
    return "any"


def generate_api_client_types() -> str:
    """Generate TypeScript API client types and functions."""
    return '''// Generated API client types and utilities
import type {
  ChatRequest,
  ChatResponse,
  MemorySearchRequest,
  MemorySearchResponse,
  TemplateRequest,
  TemplateResponse,
  SchemaValidationRequest,
  SchemaValidationResponse,
  ConversionRequest,
  ConversionResponse,
  HealthResponse,
  ErrorResponse,
} from "./interfaces";

export interface ApiClientConfig {
  baseUrl: string;
  timeout?: number;
  headers?: Record<string, string>;
}

export interface ApiResponse<T> {
  data?: T;
  error?: ErrorResponse;
  status: number;
  headers: Record<string, string>;
}

export type ChatEndpoint = {
  request: ChatRequest;
  response: ChatResponse;
};

export type MemorySearchEndpoint = {
  request: MemorySearchRequest;
  response: MemorySearchResponse;
};

export type TemplateRenderEndpoint = {
  request: TemplateRequest;
  response: TemplateResponse;
};

export type SchemaValidationEndpoint = {
  request: SchemaValidationRequest;
  response: SchemaValidationResponse;
};

export type ConversionEndpoint = {
  request: ConversionRequest;
  response: ConversionResponse;
};

export type HealthEndpoint = {
  request: void;
  response: HealthResponse;
};

// API client interface
export interface ISpectraApiClient {
  chat(request: ChatRequest): Promise<ApiResponse<ChatResponse>>;
  searchMemory(request: MemorySearchRequest): Promise<ApiResponse<MemorySearchResponse>>;
  renderTemplate(request: TemplateRequest): Promise<ApiResponse<TemplateResponse>>;
  validateSchema(request: SchemaValidationRequest): Promise<ApiResponse<SchemaValidationResponse>>;
  convertTypeScript(request: ConversionRequest): Promise<ApiResponse<ConversionResponse>>;
  health(): Promise<ApiResponse<HealthResponse>>;
}

// Utility types for frontend components
export type ChatState = {
  messages: Array<{
    id: string;
    role: "user" | "assistant";
    content: string;
    timestamp: Date;
  }>;
  isLoading: boolean;
  conversationId?: string;
  provider: ProviderType;
  error?: string;
};

export type MemoryState = {
  entries: MemoryEntry[];
  isSearching: boolean;
  lastQuery?: string;
  error?: string;
};

export type TemplateState = {
  availableTemplates: string[];
  isRendering: boolean;
  lastRendered?: {
    template: string;
    variables: Record<string, any>;
    result: string;
  };
  error?: string;
};

// React hook types for frontend integration
export interface UseChatOptions {
  conversationId?: string;
  provider?: ProviderType;
  onMessage?: (response: ChatResponse) => void;
  onError?: (error: ErrorResponse) => void;
}

export interface UseMemoryOptions {
  conversationId?: string;
  onResults?: (results: MemorySearchResponse) => void;
  onError?: (error: ErrorResponse) => void;
}

export interface UseTemplateOptions {
  onRender?: (response: TemplateResponse) => void;
  onError?: (error: ErrorResponse) => void;
}
'''


def generate_openapi_spec(output_file: str = "./openapi.json") -> Dict[str, Any]:
    """
    Generate OpenAPI specification for the API.
    
    Args:
        output_file: File to save OpenAPI spec
        
    Returns:
        OpenAPI specification dictionary
    """
    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "Spectra API",
            "description": "API for Spectra AI platform powered by spectra-core",
            "version": "0.1.0",
            "contact": {
                "name": "Spectra Team",
                "url": "https://github.com/Vesryin/spectra-core"
            }
        },
        "servers": [
            {
                "url": "http://localhost:8000",
                "description": "Development server"
            },
            {
                "url": "https://api.spectra.ai",
                "description": "Production server"
            }
        ],
        "paths": {
            "/chat": {
                "post": {
                    "summary": "Chat completion",
                    "description": "Generate AI chat completion",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ChatRequest"}
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Successful response",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ChatResponse"}
                                }
                            }
                        },
                        "400": {
                            "description": "Bad request",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/memory/search": {
                "post": {
                    "summary": "Search memory",
                    "description": "Search conversation or knowledge memory",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/MemorySearchRequest"}
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Search results",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/MemorySearchResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/template/render": {
                "post": {
                    "summary": "Render template",
                    "description": "Render a prompt template with variables",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/TemplateRequest"}
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Rendered template",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/TemplateResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/health": {
                "get": {
                    "summary": "Health check",
                    "description": "Check API and service health",
                    "responses": {
                        "200": {
                            "description": "Health status",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/HealthResponse"}
                                }
                            }
                        }
                    }
                }
            }
        },
        "components": {
            "schemas": {}
        }
    }
    
    # Add schema definitions
    schemas = [
        ChatRequest, ChatResponse, TokenUsage,
        MemorySearchRequest, MemoryEntry, MemorySearchResponse,
        TemplateRequest, TemplateResponse,
        SchemaValidationRequest, SchemaValidationResponse,
        ConversionRequest, ConversionResponse,
        HealthResponse, ErrorResponse
    ]
    
    for schema_class in schemas:
        schema_name = schema_class.__name__
        schema_dict = schema_class.model_json_schema()
        spec["components"]["schemas"][schema_name] = schema_dict
    
    # Save to file
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(spec, f, indent=2)
    
    return spec


# Export all functions
__all__ = [
    "generate_typescript_types",
    "generate_openapi_spec", 
    "pydantic_to_typescript_interface",
    "json_schema_to_ts_type",
    "generate_api_client_types",
]
