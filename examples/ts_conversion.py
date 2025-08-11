"""
TypeScript Conversion Example

This example demonstrates how to use the TypeScript utilities
to convert TypeScript interfaces to Python Pydantic models.
"""

from s_utils import (
    ts_interface_to_pydantic,
    TSSchemaValidator,
    ts_to_openapi_schema
)


def main():
    """Run the TypeScript conversion example."""
    print("Spectra AI TypeScript Utilities Example\n")
    
    # Example TypeScript interface
    ts_interface = """
    interface Product {
        /**
         * Unique identifier for the product
         */
        id: number;
        
        /**
         * Product name
         */
        name: string;
        
        /**
         * Product description
         */
        description?: string;
        
        /**
         * Product price
         */
        price: number;
        
        /**
         * Available inventory
         */
        inventory: number;
        
        /**
         * Product categories
         */
        categories: string[];
        
        /**
         * Product metadata
         */
        metadata?: Record<string, any>;
    }
    """
    
    print("Example TypeScript Interface:")
    print(ts_interface)
    print("\n" + "-" * 80 + "\n")
    
    # Convert to Pydantic model
    print("Generated Pydantic Model:")
    pydantic_model = ts_interface_to_pydantic(ts_interface)
    print(pydantic_model)
    print("\n" + "-" * 80 + "\n")
    
    # Validate objects against the schema
    validator = TSSchemaValidator(ts_interface)
    
    print("Schema Validation Examples:\n")
    
    # Valid object
    valid_object = {
        "id": 1,
        "name": "Ergonomic Chair",
        "price": 249.99,
        "inventory": 45,
        "categories": ["furniture", "office"],
        "metadata": {
            "color": "black",
            "weight": "15kg",
            "dimensions": "60x70x120cm"
        }
    }
    
    is_valid, errors = validator.validate(valid_object)
    print("Valid Object Test:")
    print(f"  Valid: {is_valid}")
    if errors:
        print(f"  Errors: {errors}")
    
    # Invalid object (wrong types)
    invalid_object = {
        "id": "ABC123",  # Should be number
        "name": "Ergonomic Chair",
        "price": "249.99",  # Should be number
        "inventory": 45,
        "categories": "furniture"  # Should be array
    }
    
    is_valid, errors = validator.validate(invalid_object)
    print("\nInvalid Object Test:")
    print(f"  Valid: {is_valid}")
    print(f"  Errors: {errors}")
    
    # Convert to OpenAPI schema
    print("\n" + "-" * 80 + "\n")
    print("Generated OpenAPI Schema:")
    openapi_schema = ts_to_openapi_schema(ts_interface)
    
    import json
    print(json.dumps(openapi_schema, indent=2))


if __name__ == "__main__":
    main()
