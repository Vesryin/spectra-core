"""
Prompt template management for AI interactions.

This module provides utilities for managing, formatting, and optimizing
prompt templates for various AI providers.
"""

from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
import re
import os
from pathlib import Path


class PromptTemplate(BaseModel):
    """A template for generating prompts with variable substitution."""
    
    template: str
    name: Optional[str] = None
    description: Optional[str] = None
    variables: Dict[str, str] = Field(default_factory=dict)
    
    def format(self, **kwargs) -> str:
        """Format the template with the provided variables."""
        # Make a copy of the template
        result = self.template
        
        # Replace all variables in the template
        for key, value in kwargs.items():
            placeholder = f"{{{key}}}"
            if placeholder in result:
                result = result.replace(placeholder, str(value))
        
        # Check if there are any remaining variables that weren't provided
        remaining_vars = re.findall(r"{([a-zA-Z0-9_]+)}", result)
        if remaining_vars:
            raise ValueError(
                f"Missing values for variables: {', '.join(remaining_vars)}"
            )
        
        return result
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the template to a dictionary."""
        return {
            "template": self.template,
            "name": self.name,
            "description": self.description,
            "variables": self.variables
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PromptTemplate":
        """Create a PromptTemplate from a dictionary."""
        return cls(
            template=data["template"],
            name=data.get("name"),
            description=data.get("description"),
            variables=data.get("variables", {})
        )


class PromptLibrary:
    """A collection of prompt templates."""
    
    def __init__(self):
        self.templates: Dict[str, PromptTemplate] = {}
    
    def add_template(self, template: PromptTemplate) -> None:
        """Add a template to the library."""
        if not template.name:
            raise ValueError("Template must have a name to be added to the library")
        
        self.templates[template.name] = template
    
    def get_template(self, name: str) -> PromptTemplate:
        """Get a template from the library by name."""
        if name not in self.templates:
            raise KeyError(f"Template '{name}' not found in the library")
        
        return self.templates[name]
    
    def format_template(self, name: str, **kwargs) -> str:
        """Format a template from the library with the provided variables."""
        template = self.get_template(name)
        return template.format(**kwargs)
    
    def load_from_directory(self, directory: Union[str, Path]) -> None:
        """
        Load templates from a directory.
        
        Templates should be stored as text files with the extension .prompt.
        The name of the file (without extension) will be used as the template name.
        The first line of the file can contain metadata in the format:
        # name: Name, description: Description, var1: Description of var1, var2: Description of var2
        """
        directory_path = Path(directory)
        if not directory_path.is_dir():
            raise ValueError(f"'{directory}' is not a valid directory")
        
        for file_path in directory_path.glob("*.prompt"):
            with open(file_path, "r") as f:
                content = f.read()
            
            # Extract name from filename
            name = file_path.stem
            
            # Initialize variables
            description = None
            variables = {}
            
            # Check if the first line contains metadata
            lines = content.split("\n")
            if lines and lines[0].startswith("# "):
                metadata_line = lines[0][2:].strip()
                metadata_parts = [p.strip() for p in metadata_line.split(",")]
                
                for part in metadata_parts:
                    if ":" not in part:
                        continue
                    
                    key, value = [p.strip() for p in part.split(":", 1)]
                    
                    if key == "name":
                        name = value
                    elif key == "description":
                        description = value
                    else:
                        variables[key] = value
                
                # Remove the metadata line
                template_content = "\n".join(lines[1:])
            else:
                template_content = content
            
            # Create and add the template
            template = PromptTemplate(
                template=template_content,
                name=name,
                description=description,
                variables=variables
            )
            
            self.add_template(template)
    
    def save_to_directory(self, directory: Union[str, Path]) -> None:
        """
        Save templates to a directory.
        
        Templates will be stored as text files with the extension .prompt.
        Metadata will be included in the first line of each file.
        """
        directory_path = Path(directory)
        if not directory_path.exists():
            os.makedirs(directory_path)
        
        for name, template in self.templates.items():
            # Create metadata line
            metadata_parts = [f"name: {template.name}"]
            
            if template.description:
                metadata_parts.append(f"description: {template.description}")
            
            for var_name, var_desc in template.variables.items():
                metadata_parts.append(f"{var_name}: {var_desc}")
            
            metadata_line = "# " + ", ".join(metadata_parts)
            
            # Combine metadata and template content
            content = f"{metadata_line}\n{template.template}"
            
            # Write to file
            file_path = directory_path / f"{name}.prompt"
            with open(file_path, "w") as f:
                f.write(content)
