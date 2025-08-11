"""
Enhanced TypeScript schema validation and conversion utilities.

This module provides advanced utilities for working with TypeScript schemas,
including schema validation, OpenAPI schema conversion, and more.
"""

import json
from typing import Dict, Any, List, Optional, Union, Tuple
import re
from pydantic import BaseModel
from s_utils.typescript import ts_interface_to_pydantic


class TSSchemaValidator:
    """
    Validates JavaScript/TypeScript objects against TypeScript interfaces.
    """
    
    def __init__(self, ts_interface: str):
        """
        Initialize with a TypeScript interface.
        
        Args:
            ts_interface: String containing TypeScript interface definition
        """
        self.interface_str = ts_interface
        self._parse_interface()
    
    def _parse_interface(self) -> None:
        """Parse the TypeScript interface into a structured representation."""
        # Extract interface name
        name_match = re.search(r"interface\s+(\w+)", self.interface_str)
        if not name_match:
            raise ValueError("Could not find interface name")
        
        self.interface_name = name_match.group(1)
        
        # Extract properties
        self.properties = {}
        
        # Look for property definitions
        prop_pattern = r"(\w+)(\?)?:\s*([^;/]+)(?://\s*(.+))?"
        for match in re.finditer(prop_pattern, self.interface_str):
            prop_name = match.group(1)
            optional = bool(match.group(2))
            prop_type = match.group(3).strip()
            description = match.group(4).strip() if match.group(4) else None
            
            self.properties[prop_name] = {
                "type": prop_type,
                "optional": optional,
                "description": description
            }
    
    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate a JavaScript/TypeScript object against the interface.
        
        Args:
            data: Dictionary representing a JavaScript/TypeScript object
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check for required properties
        for prop_name, prop_info in self.properties.items():
            if not prop_info.get("optional", False) and prop_name not in data:
                errors.append(f"Missing required property: {prop_name}")
        
        # Check property types
        for prop_name, value in data.items():
            if prop_name in self.properties:
                prop_info = self.properties[prop_name]
                type_errors = self._validate_type(value, prop_info["type"], prop_name)
                errors.extend(type_errors)
            else:
                # Property not in interface
                errors.append(f"Unknown property: {prop_name}")
        
        return len(errors) == 0, errors
    
    def _validate_type(
        self, 
        value: Any, 
        ts_type: str, 
        prop_path: str
    ) -> List[str]:
        """
        Validate a value against a TypeScript type.
        
        Args:
            value: The value to validate
            ts_type: TypeScript type as string
            prop_path: Property path for error messages
            
        Returns:
            List of error messages (empty if valid)
        """
        errors = []
        
        # Handle union types
        if "|" in ts_type:
            types = [t.strip() for t in ts_type.split("|")]
            # For union types, we only need one type to match
            type_errors = []
            for t in types:
                sub_errors = self._validate_type(value, t, prop_path)
                if not sub_errors:
                    # Found a matching type
                    return []
                type_errors.extend(sub_errors)
            
            # If we get here, none of the types matched
            errors.append(
                f"Property '{prop_path}' with value '{value}' doesn't match "
                f"any type in union: {ts_type}"
            )
            return errors
        
        # Handle literal types
        if ts_type.startswith('"') and ts_type.endswith('"'):
            literal_value = ts_type[1:-1]
            if value != literal_value:
                errors.append(
                    f"Property '{prop_path}' must be exactly '{literal_value}', "
                    f"got '{value}'"
                )
            return errors
        
        # Handle number literals
        if ts_type.isdigit() or (ts_type.startswith("-") and ts_type[1:].isdigit()):
            literal_value = int(ts_type)
            if value != literal_value:
                errors.append(
                    f"Property '{prop_path}' must be exactly {literal_value}, "
                    f"got {value}"
                )
            return errors
        
        # Handle basic types
        if ts_type == "string":
            if not isinstance(value, str):
                errors.append(
                    f"Property '{prop_path}' must be a string, got {type(value).__name__}"
                )
        elif ts_type == "number":
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                errors.append(
                    f"Property '{prop_path}' must be a number, got {type(value).__name__}"
                )
        elif ts_type == "boolean":
            if not isinstance(value, bool):
                errors.append(
                    f"Property '{prop_path}' must be a boolean, got {type(value).__name__}"
                )
        elif ts_type == "null":
            if value is not None:
                errors.append(
                    f"Property '{prop_path}' must be null, got {type(value).__name__}"
                )
        elif ts_type == "undefined":
            # This is harder to validate in Python
            pass
        elif ts_type == "any" or ts_type == "unknown":
            # Any type is always valid
            pass
        elif ts_type.endswith("[]"):
            # Array type
            if not isinstance(value, list):
                errors.append(
                    f"Property '{prop_path}' must be an array, got {type(value).__name__}"
                )
            else:
                # Validate array elements
                element_type = ts_type[:-2]
                for i, elem in enumerate(value):
                    elem_errors = self._validate_type(
                        elem, 
                        element_type, 
                        f"{prop_path}[{i}]"
                    )
                    errors.extend(elem_errors)
        elif ts_type.startswith("Array<") and ts_type.endswith(">"):
            # Generic array
            if not isinstance(value, list):
                errors.append(
                    f"Property '{prop_path}' must be an array, got {type(value).__name__}"
                )
            else:
                # Validate array elements
                element_type = ts_type[6:-1]  # Remove "Array<" and ">"
                for i, elem in enumerate(value):
                    elem_errors = self._validate_type(
                        elem, 
                        element_type, 
                        f"{prop_path}[{i}]"
                    )
                    errors.extend(elem_errors)
        elif ts_type.startswith("Record<") and ts_type.endswith(">"):
            # Record type
            if not isinstance(value, dict):
                errors.append(
                    f"Property '{prop_path}' must be an object, got {type(value).__name__}"
                )
            else:
                # Parse key and value types
                type_params = ts_type[7:-1]  # Remove "Record<" and ">"
                key_type, value_type = type_params.split(",", 1)
                key_type = key_type.strip()
                value_type = value_type.strip()
                
                # Validate keys and values
                for k, v in value.items():
                    key_errors = self._validate_type(k, key_type, f"{prop_path} (key)")
                    errors.extend(key_errors)
                    
                    val_errors = self._validate_type(v, value_type, f"{prop_path}.{k}")
                    errors.extend(val_errors)
        elif ts_type == "object":
            # Generic object
            if not isinstance(value, dict):
                errors.append(
                    f"Property '{prop_path}' must be an object, got {type(value).__name__}"
                )
        else:
            # Assume custom type, interfaces, etc.
            # This would require a more complex validation system
            pass
        
        return errors


def ts_to_openapi_schema(ts_interface: str) -> Dict[str, Any]:
    """
    Convert a TypeScript interface to an OpenAPI schema.
    
    Args:
        ts_interface: String containing TypeScript interface definition
        
    Returns:
        Dictionary representing an OpenAPI schema
    """
    validator = TSSchemaValidator(ts_interface)
    
    schema = {
        "type": "object",
        "properties": {},
        "required": [],
    }
    
    # Map TypeScript types to OpenAPI types
    type_map = {
        "string": {"type": "string"},
        "number": {"type": "number"},
        "boolean": {"type": "boolean"},
        "any": {},
        "object": {"type": "object"},
    }
    
    for prop_name, prop_info in validator.properties.items():
        ts_type = prop_info["type"]
        description = prop_info.get("description")
        
        # Start with an empty property schema
        prop_schema = {}
        
        # Add description if available
        if description:
            prop_schema["description"] = description
        
        # Handle basic types
        if ts_type in type_map:
            prop_schema.update(type_map[ts_type])
        
        # Handle arrays
        elif ts_type.endswith("[]") or (ts_type.startswith("Array<") and ts_type.endswith(">")):
            prop_schema["type"] = "array"
            
            # Get element type
            if ts_type.endswith("[]"):
                element_type = ts_type[:-2]
            else:  # Array<T>
                element_type = ts_type[6:-1]  # Remove "Array<" and ">"
            
            # Set items schema based on element type
            if element_type in type_map:
                prop_schema["items"] = type_map[element_type]
            else:
                # For complex types, just use a reference or object type
                prop_schema["items"] = {"type": "object"}
        
        # Handle union types
        elif "|" in ts_type:
            types = [t.strip() for t in ts_type.split("|")]
            
            # Check for nullable type pattern
            if "null" in types or "undefined" in types:
                non_null_types = [t for t in types if t not in ("null", "undefined")]
                if len(non_null_types) == 1:
                    # Simple nullable type
                    null_type = non_null_types[0]
                    if null_type in type_map:
                        prop_schema.update(type_map[null_type])
                    prop_schema["nullable"] = True
                else:
                    # Complex nullable type
                    prop_schema["oneOf"] = []
                    for t in non_null_types:
                        if t in type_map:
                            prop_schema["oneOf"].append(type_map[t])
                        else:
                            prop_schema["oneOf"].append({"type": "object"})
                    prop_schema["nullable"] = True
            else:
                # Regular union type
                prop_schema["oneOf"] = []
                for t in types:
                    if t in type_map:
                        prop_schema["oneOf"].append(type_map[t])
                    else:
                        prop_schema["oneOf"].append({"type": "object"})
        
        # For other complex types, just use object
        else:
            prop_schema["type"] = "object"
        
        # Add the property to the schema
        schema["properties"][prop_name] = prop_schema
        
        # Add to required list if not optional
        if not prop_info.get("optional", False):
            schema["required"].append(prop_name)
    
    # If no required properties, remove the empty array
    if not schema["required"]:
        del schema["required"]
    
    return schema
