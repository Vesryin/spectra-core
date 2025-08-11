"""
Tests for TypeScript utilities.
"""

import pytest
from s_utils import ts_type_to_python, ts_interface_to_pydantic
from s_utils.ts_schema import TSSchemaValidator, ts_to_openapi_schema


def test_ts_type_to_python():
    """Test TypeScript to Python type conversion."""
    # Test basic types
    assert ts_type_to_python("string") == "str"
    assert ts_type_to_python("number") == "float"
    assert ts_type_to_python("boolean") == "bool"
    
    # Test array types
    assert ts_type_to_python("string[]") == "List[str]"
    assert ts_type_to_python("Array<number>") == "List[float]"
    
    # Test union types
    assert ts_type_to_python("string | number") == "Union[str, float]"


def test_ts_interface_to_pydantic():
    """Test TypeScript interface to Pydantic model conversion."""
    ts_interface = """
    interface User {
        id: number;
        name: string;
        email?: string; // Optional email
    }
    """
    
    pydantic_model = ts_interface_to_pydantic(ts_interface)
    
    # Check that the model contains the expected fields
    assert "class User(BaseModel):" in pydantic_model
    assert "id: float" in pydantic_model
    assert "name: str" in pydantic_model
    assert "email: " in pydantic_model


def test_ts_schema_validator():
    """Test TypeScript schema validator."""
    ts_interface = """
    interface Product {
        id: number;
        name: string;
        price: number;
        tags?: string[];
    }
    """
    
    validator = TSSchemaValidator(ts_interface)
    
    # Test valid object
    valid_obj = {
        "id": 1,
        "name": "Test Product",
        "price": 9.99,
        "tags": ["test", "product"]
    }
    is_valid, errors = validator.validate(valid_obj)
    assert is_valid
    assert len(errors) == 0
    
    # Test invalid object (missing required field)
    invalid_obj = {
        "id": 1,
        "name": "Test Product"
        # Missing price
    }
    is_valid, errors = validator.validate(invalid_obj)
    assert not is_valid
    assert len(errors) > 0
    assert any("price" in error for error in errors)
    
    # Test invalid type
    invalid_type_obj = {
        "id": "not a number",  # Should be a number
        "name": "Test Product",
        "price": 9.99
    }
    is_valid, errors = validator.validate(invalid_type_obj)
    assert not is_valid
    assert len(errors) > 0
    assert any("id" in error for error in errors)


def test_ts_to_openapi_schema():
    """Test TypeScript to OpenAPI schema conversion."""
    ts_interface = """
    interface User {
        id: number;
        name: string;
        email?: string; // Optional email
        roles: string[];
    }
    """
    
    schema = ts_to_openapi_schema(ts_interface)
    
    # Check schema structure
    assert schema["type"] == "object"
    assert "properties" in schema
    assert "id" in schema["properties"]
    assert "name" in schema["properties"]
    assert "email" in schema["properties"]
    assert "roles" in schema["properties"]
    
    # Check property types
    assert schema["properties"]["id"]["type"] == "number"
    assert schema["properties"]["name"]["type"] == "string"
    assert schema["properties"]["email"]["type"] == "string"
    assert schema["properties"]["roles"]["type"] == "array"
    
    # Check required fields
    assert "required" in schema
    assert "id" in schema["required"]
    assert "name" in schema["required"]
    assert "roles" in schema["required"]
    assert "email" not in schema["required"]
