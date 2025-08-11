"""
Utilities for working with TypeScript code.
"""

import re
from typing import Dict, Any, List, Optional
import json


def ts_type_to_python(ts_type: str) -> str:
    """
    Convert TypeScript type to equivalent Python type annotation.
    
    Args:
        ts_type: The TypeScript type to convert
        
    Returns:
        The equivalent Python type annotation
    """
    # Basic types
    type_map = {
        "string": "str",
        "number": "float",
        "boolean": "bool",
        "any": "Any",
        "void": "None",
        "null": "None",
        "undefined": "None",
        "never": "NoReturn",
        "object": "Dict[str, Any]",
    }
    
    if ts_type in type_map:
        return type_map[ts_type]
    
    # Arrays
    array_match = re.match(r"(.*)\[\]$", ts_type)
    if array_match:
        inner_type = ts_type_to_python(array_match.group(1))
        return f"List[{inner_type}]"
    
    # Union types
    if "|" in ts_type:
        types = [ts_type_to_python(t.strip()) for t in ts_type.split("|")]
        return f"Union[{', '.join(types)}]"
    
    # Record types
    record_match = re.match(r"Record<(.*), (.*)>$", ts_type)
    if record_match:
        key_type = ts_type_to_python(record_match.group(1))
        value_type = ts_type_to_python(record_match.group(2))
        return f"Dict[{key_type}, {value_type}]"
    
    # Generic types
    generic_match = re.match(r"(.*)<(.*)>$", ts_type)
    if generic_match:
        base_type = generic_match.group(1)
        param_types = [ts_type_to_python(t.strip()) for t in generic_match.group(2).split(",")]
        
        # Map common generic types
        if base_type == "Array":
            return f"List[{param_types[0]}]"
        elif base_type == "Partial":
            return f"Optional[{param_types[0]}]"
        elif base_type == "Promise":
            return f"Awaitable[{param_types[0]}]"
        
        # For other generic types, keep the TypeScript name
        return f"{base_type}[{', '.join(param_types)}]"
    
    # If no special handling, assume it's a class/interface name
    return ts_type


def generate_pydantic_model(
    interface_name: str,
    properties: Dict[str, Dict[str, Any]],
    description: Optional[str] = None
) -> str:
    """
    Generate a Pydantic model from a TypeScript interface description.
    
    Args:
        interface_name: Name of the TypeScript interface
        properties: Dictionary mapping property names to their types and descriptions
        description: Optional class-level description
        
    Returns:
        Python code for a Pydantic model class
    """
    lines = [f"class {interface_name}(BaseModel):"]
    
    # Add class docstring if description is provided
    if description:
        lines.append(f'    """{description}"""')
    
    # Add properties
    for prop_name, prop_info in properties.items():
        prop_type = ts_type_to_python(prop_info.get("type", "any"))
        prop_description = prop_info.get("description", "")
        default_value = prop_info.get("default")
        
        field_args = []
        if prop_description:
            field_args.append(f'description="{prop_description}"')
        
        if "optional" in prop_info and prop_info["optional"]:
            if default_value is not None:
                if isinstance(default_value, str):
                    field_args.append(f'default="{default_value}"')
                else:
                    field_args.append(f'default={default_value}')
            else:
                field_args.append('default=None')
                prop_type = f'Optional[{prop_type}]'
        
        if field_args:
            lines.append(f"    {prop_name}: {prop_type} = Field({', '.join(field_args)})")
        else:
            lines.append(f"    {prop_name}: {prop_type}")
    
    # If no properties were added, add a pass statement
    if len(lines) == 1 or (len(lines) == 2 and description):
        lines.append("    pass")
    
    return "\n".join(lines)


def ts_interface_to_pydantic(ts_interface: str) -> str:
    """
    Convert a TypeScript interface definition to a Pydantic model.
    
    Args:
        ts_interface: String containing the TypeScript interface definition
        
    Returns:
        Python code for a Pydantic model class
    """
    # Extract the interface name
    name_match = re.search(r"interface\s+(\w+)", ts_interface)
    if not name_match:
        raise ValueError("Could not find interface name")
    
    interface_name = name_match.group(1)
    
    # Extract the properties
    properties = {}
    
    # Look for property definitions
    prop_pattern = r"(\w+)(\?)?:\s*([^;/]+)(?://\s*(.+))?"
    for match in re.finditer(prop_pattern, ts_interface):
        prop_name = match.group(1)
        optional = bool(match.group(2))
        prop_type = match.group(3).strip()
        description = match.group(4).strip() if match.group(4) else None
        
        properties[prop_name] = {
            "type": prop_type,
            "optional": optional,
            "description": description
        }
    
    # Extract interface description from comment before the interface
    description_match = re.search(r"/\*\*([\s\S]*?)\*/\s*interface", ts_interface)
    description = None
    if description_match:
        # Clean up the description
        desc_lines = description_match.group(1).split("\n")
        cleaned_lines = []
        for line in desc_lines:
            line = line.strip()
            if line.startswith("*"):
                line = line[1:].strip()
            if line:
                cleaned_lines.append(line)
        
        description = " ".join(cleaned_lines)
    
    return generate_pydantic_model(interface_name, properties, description)
