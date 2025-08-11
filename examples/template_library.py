"""
Template Library Example

This example demonstrates how to use the template library
to load and render prompt templates.
"""

from models import TemplateLibrary


def main():
    """Run the template library example."""
    print("Spectra AI Template Library Example\n")
    
    # Initialize the template library with default templates directory
    library = TemplateLibrary()
    
    # List available templates
    templates = library.list_templates()
    print(f"Available templates: {templates}\n")
    
    # Load a template
    if "system_role" in templates:
        template = library.load_template("system_role")
        print("System Role Template:")
        print(template.raw_content)
        print("\n" + "-" * 80 + "\n")
        
        # Render the template
        rendered = template.render(
            role="AI Assistant",
            capabilities=["Answer questions", "Write code", "Explain concepts"],
            limitations=["Cannot access internet", "Cannot run code"]
        )
        
        print("Rendered Template:")
        print(rendered)
    else:
        # Create a simple template if the system_role isn't available
        from models import PromptTemplate
        
        template_text = """
        You are a {{role}} with the following capabilities:
        {% for capability in capabilities %}
        - {{capability}}
        {% endfor %}
        
        You have the following limitations:
        {% for limitation in limitations %}
        - {{limitation}}
        {% endfor %}
        """
        
        template = PromptTemplate(template_text)
        
        # Render the template
        rendered = template.render(
            role="AI Assistant",
            capabilities=["Answer questions", "Write code", "Explain concepts"],
            limitations=["Cannot access internet", "Cannot run code"]
        )
        
        print("Custom Template:")
        print(template_text)
        print("\n" + "-" * 80 + "\n")
        
        print("Rendered Template:")
        print(rendered)
    
    print("\n" + "-" * 80 + "\n")
    
    # Create a custom template
    print("Creating and Rendering Custom Template:")
    from models import PromptTemplate
    
    code_template = PromptTemplate("""
    # {{language}} Example: {{example_name}}
    
    {% if description %}
    {{description}}
    {% endif %}
    
    ```{{language}}
    {{code}}
    ```
    
    ## Usage
    
    {% for step in usage_steps %}
    {{loop.index}}. {{step}}
    {% endfor %}
    """)
    
    rendered_code = code_template.render(
        language="python",
        example_name="Hello World",
        description="A simple hello world example in Python.",
        code="print('Hello, World!')",
        usage_steps=[
            "Copy the code above",
            "Paste it into a Python file",
            "Run the file using `python filename.py`"
        ]
    )
    
    print(rendered_code)


if __name__ == "__main__":
    main()
