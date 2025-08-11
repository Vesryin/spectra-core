"""
Template loader for working with the prompt template library.

This module provides utilities to load and manage the built-in prompt templates.
"""

import os
from pathlib import Path
from typing import Optional, Dict, List
from models.prompt_templates import PromptLibrary, PromptTemplate


class TemplateLibrary:
    """
    Manages access to built-in and custom prompt templates.
    """
    
    def __init__(self, custom_template_dir: Optional[str] = None):
        """
        Initialize the template library.
        
        Args:
            custom_template_dir: Optional path to a directory with custom templates
        """
        self.library = PromptLibrary()
        
        # Load built-in templates
        package_dir = os.path.dirname(os.path.abspath(__file__))
        builtin_dir = os.path.join(package_dir, "templates")
        self.library.load_from_directory(builtin_dir)
        
        # Load custom templates if specified
        if custom_template_dir:
            self.library.load_from_directory(custom_template_dir)
    
    def get_template(self, name: str) -> PromptTemplate:
        """
        Get a template by name.
        
        Args:
            name: Template name
            
        Returns:
            The requested template
        """
        return self.library.get_template(name)
    
    def format_template(self, name: str, **kwargs) -> str:
        """
        Format a template with the provided variables.
        
        Args:
            name: Template name
            **kwargs: Variables to substitute in the template
            
        Returns:
            The formatted template string
        """
        return self.library.format_template(name, **kwargs)
    
    def list_templates(self) -> List[Dict[str, str]]:
        """
        List all available templates.
        
        Returns:
            A list of dictionaries with template name and description
        """
        return [
            {
                "name": name,
                "description": template.description or "No description"
            }
            for name, template in self.library.templates.items()
        ]
    
    def add_template(self, template: PromptTemplate) -> None:
        """
        Add a new template to the library.
        
        Args:
            template: The template to add
        """
        self.library.add_template(template)
    
    def save_custom_template(
        self, 
        template: PromptTemplate, 
        directory: str
    ) -> None:
        """
        Save a custom template to the specified directory.
        
        Args:
            template: The template to save
            directory: Directory to save the template in
        """
        if not template.name:
            raise ValueError("Template must have a name to be saved")
        
        # Create directory if it doesn't exist
        os.makedirs(directory, exist_ok=True)
        
        # Write template to file
        file_path = os.path.join(directory, f"{template.name}.prompt")
        
        # Create metadata line
        metadata_parts = [f"name: {template.name}"]
        if template.description:
            metadata_parts.append(f"description: {template.description}")
        for var_name, var_desc in template.variables.items():
            metadata_parts.append(f"{var_name}: {var_desc}")
        
        metadata_line = "# " + ", ".join(metadata_parts)
        
        # Combine metadata and template content
        content = f"{metadata_line}\n{template.template}"
        
        with open(file_path, "w") as f:
            f.write(content)
