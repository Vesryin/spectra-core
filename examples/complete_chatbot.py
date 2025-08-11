"""
Complete Chatbot Example

This example demonstrates a complete chatbot that uses:
- AI Provider (OpenAI)
- Conversation Memory
- Vector Memory for knowledge retrieval
- Prompt Templates
- TypeScript utilities for validation
"""

import os
import json
from dotenv import load_dotenv
from i_core import OpenAIProvider
from memory import ConversationMemory, VectorMemory, SimpleEmbedder
from models import TemplateLibrary, PromptTemplate
from s_utils import TSSchemaValidator


# Load environment variables from .env file
load_dotenv()


class SpectraChatbot:
    """A chatbot built with Spectra components."""
    
    def __init__(self):
        """Initialize the chatbot with all components."""
        # Initialize AI provider
        self.provider = OpenAIProvider(
            api_key=os.getenv("OPENAI_API_KEY"),
            model="gpt-3.5-turbo"
        )
        
        # Initialize embedder for vector memory
        self.embedder = SimpleEmbedder(
            api_key=os.getenv("OPENAI_API_KEY"),
            model="text-embedding-ada-002"
        )
        
        # Initialize memories
        self.conversation_memory = ConversationMemory()
        self.knowledge_memory = VectorMemory(embedder=self.embedder)
        
        # Load knowledge base
        self._load_knowledge()
        
        # Initialize template library
        self.templates = TemplateLibrary()
        if "chatbot" not in self.templates.list_templates():
            # Create a custom template if not found in library
            self.chatbot_template = PromptTemplate("""
            You are a helpful assistant named {{assistant_name}}. 
            
            {% if knowledge %}
            Use the following retrieved knowledge to help answer the user's question:
            
            {{knowledge}}
            {% endif %}
            
            Answer the user's question in a {{tone}} tone.
            """)
        else:
            self.chatbot_template = self.templates.load_template("chatbot")
        
        # Define message schema for validation
        self.message_schema = """
        interface UserMessage {
            /**
             * The user's message content
             */
            message: string;
            
            /**
             * Optional tone for the response
             */
            tone?: "professional" | "friendly" | "concise" | "detailed";
        }
        """
        
        # Create validator
        self.validator = TSSchemaValidator(self.message_schema)
    
    def _load_knowledge(self):
        """Load knowledge base into vector memory."""
        knowledge = [
            {
                "id": "spectra_overview",
                "content": """
                Spectra is a powerful AI toolkit that provides interfaces to various AI providers,
                memory management, prompt templating, and utilities for TypeScript conversion.
                It's designed to be modular and extensible, allowing developers to build sophisticated
                AI applications with minimal effort.
                """
            },
            {
                "id": "ai_providers",
                "content": """
                Spectra supports multiple AI providers including OpenAI (GPT models) and 
                Anthropic (Claude models). Each provider implements a common interface,
                making it easy to switch between providers or use multiple providers
                in the same application.
                """
            },
            {
                "id": "memory_systems",
                "content": """
                Spectra offers two types of memory systems:
                1. ConversationMemory: Maintains the history of a conversation
                2. VectorMemory: Stores and retrieves information using semantic search
                
                These memory systems can be used together to create assistants with both
                conversational context and knowledge retrieval capabilities.
                """
            },
            {
                "id": "prompt_templates",
                "content": """
                Prompt templates in Spectra use a Jinja2-like syntax for creating dynamic prompts.
                The TemplateLibrary allows loading templates from files, while the PromptTemplate
                class provides methods for rendering templates with variables.
                """
            },
            {
                "id": "typescript_utils",
                "content": """
                Spectra includes utilities for working with TypeScript:
                - ts_interface_to_pydantic: Converts TypeScript interfaces to Pydantic models
                - TSSchemaValidator: Validates objects against TypeScript interfaces
                - ts_to_openapi_schema: Converts TypeScript interfaces to OpenAPI schemas
                
                These utilities make it easy to maintain type safety between TypeScript
                frontends and Python backends.
                """
            }
        ]
        
        # Add knowledge to vector memory
        for item in knowledge:
            self.knowledge_memory.add_entry(item)
    
    def validate_input(self, user_input):
        """Validate user input against schema."""
        # Try parsing JSON if provided
        if isinstance(user_input, str) and user_input.strip().startswith('{'):
            try:
                user_input = json.loads(user_input)
            except json.JSONDecodeError:
                # If not valid JSON, treat as plain message
                user_input = {"message": user_input}
        
        # If string was provided directly, convert to expected format
        if isinstance(user_input, str):
            user_input = {"message": user_input}
        
        # Validate against schema
        is_valid, errors = self.validator.validate(user_input)
        
        if not is_valid:
            return False, errors, None
        
        # Default tone if not specified
        if "tone" not in user_input:
            user_input["tone"] = "friendly"
        
        return True, None, user_input
    
    def respond(self, user_input):
        """Generate a response to user input."""
        # Validate input
        is_valid, errors, validated_input = self.validate_input(user_input)
        
        if not is_valid:
            return f"Error in input format: {errors}"
        
        # Extract message and tone
        message = validated_input["message"]
        tone = validated_input["tone"]
        
        # Retrieve relevant knowledge
        knowledge_results = self.knowledge_memory.search(message, top_k=1)
        knowledge = knowledge_results[0]["content"] if knowledge_results else None
        
        # Render system prompt using template
        system_prompt = self.chatbot_template.render(
            assistant_name="Spectra Assistant",
            knowledge=knowledge,
            tone=tone
        )
        
        # Get response from AI provider
        response = self.provider.complete(
            system_message=system_prompt,
            user_message=message,
            memory=self.conversation_memory
        )
        
        return response


def main():
    """Run the complete chatbot example."""
    print("Spectra AI Complete Chatbot Example\n")
    
    chatbot = SpectraChatbot()
    
    # Example interactions
    questions = [
        "What is Spectra?",
        {"message": "Tell me about the memory systems in Spectra", "tone": "professional"},
        "How can I use prompt templates?",
        {"message": "Explain TypeScript utilities", "tone": "concise"},
        "Can I switch between different AI providers?",
    ]
    
    for i, question in enumerate(questions):
        print("-" * 80)
        print(f"Query {i+1}: {question}")
        print()
        
        response = chatbot.respond(question)
        print("Response:")
        print(response)
        print()
    
    print("-" * 80)
    print("\nInteractive mode (type 'exit' to quit):\n")
    
    while True:
        user_input = input("You: ")
        
        if user_input.lower() in ["exit", "quit"]:
            break
        
        response = chatbot.respond(user_input)
        print("\nSpectra Assistant:", response, "\n")


if __name__ == "__main__":
    main()
