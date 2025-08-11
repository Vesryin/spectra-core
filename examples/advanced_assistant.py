"""
Advanced AI Assistant Example

This example demonstrates how to use all the components of Spectra-Core
together to create a more sophisticated AI assistant with memory,
templates, and multiple provider support.
"""

import os
import asyncio
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
from loguru import logger

from i_core import (
    ProviderConfig, 
    Message, 
    OpenAIProvider,
    ClaudeProvider
)
from memory import VectorMemory, SimpleEmbedder
from models import TemplateLibrary
from s_utils import ts_interface_to_pydantic


class AdvancedAssistant:
    """
    An advanced AI assistant that demonstrates the capabilities of Spectra-Core.
    
    Features:
    - Multiple AI provider support
    - Vector memory with semantic search
    - Template-based prompting
    - Conversation history management
    """
    
    def __init__(
        self,
        provider_type: str = "openai",
        model: Optional[str] = None,
        persona: str = "helpful and friendly",
        knowledge_areas: str = "general knowledge, science, history, and technology",
        max_tokens: int = 1000,
        temperature: float = 0.7
    ):
        """
        Initialize the advanced assistant.
        
        Args:
            provider_type: The AI provider to use ("openai" or "claude")
            model: The model to use (provider-specific)
            persona: The assistant's personality
            knowledge_areas: Areas of knowledge for the assistant
            max_tokens: Maximum tokens for generation
            temperature: Temperature for generation
        """
        # Load environment variables
        load_dotenv()
        
        # Set up the provider
        if provider_type.lower() == "claude":
            self.provider = ClaudeProvider()
            default_model = "claude-3-opus-20240229"
        else:  # Default to OpenAI
            self.provider = OpenAIProvider()
            default_model = "gpt-4"
        
        # Initialize provider
        self.config = ProviderConfig(
            api_key=os.getenv(f"{provider_type.upper()}_API_KEY"),
            model=model or default_model,
            temperature=temperature,
            max_tokens=max_tokens
        )
        self.provider.initialize(self.config)
        
        # Set up template library
        self.templates = TemplateLibrary()
        
        # Create system prompt from template
        system_prompt = self.templates.format_template(
            "general_assistant", 
            persona=persona,
            knowledge=knowledge_areas
        )
        
        # Initialize embedder for vector memory
        self.embedder = SimpleEmbedder(
            api_key=os.getenv("OPENAI_API_KEY", ""),
            model="text-embedding-ada-002"
        )
        
        # Set up memory with system prompt
        self.memory = VectorMemory(
            provider=self.provider,
            embedder=self.embedder,
            system_prompt=system_prompt
        )
        
        logger.info(f"Advanced assistant initialized with {provider_type} provider")
    
    async def ask(
        self, 
        question: str, 
        use_semantic_search: bool = True,
        search_results: int = 3
    ) -> str:
        """
        Ask the assistant a question and get a response.
        
        Args:
            question: The question to ask
            use_semantic_search: Whether to use semantic search for context
            search_results: Number of similar messages to include
            
        Returns:
            The assistant's response
        """
        # Add the user's question to memory
        self.memory.add_message(Message(role="user", content=question))
        
        messages = []
        
        # Get system message
        for entry in self.memory.entries:
            if entry.message.role == "system":
                messages.append(entry.message)
                break
        
        # If semantic search is enabled, add relevant context
        if use_semantic_search and len(self.memory.entries) > 2:
            similar_messages = self.memory.search_similar(
                question, 
                top_k=search_results,
                exclude_system=True
            )
            
            if similar_messages:
                # Add a note about the context we're including
                context_note = (
                    "I'll include some relevant context from our "
                    "previous conversation:"
                )
                messages.append(Message(role="assistant", content=context_note))
                
                # Add the similar messages as context
                for entry, score in similar_messages:
                    if score > 0.7:  # Only include if similarity is high enough
                        messages.append(entry.message)
        
        # Add the current question
        messages.append(Message(role="user", content=question))
        
        # Generate a response
        response = await self.provider.generate(messages)
        
        # Add the response to memory
        self.memory.add_message(Message(role="assistant", content=response.content))
        
        return response.content
    
    def get_conversation_summary(self) -> List[Dict[str, str]]:
        """
        Get a summary of the conversation history.
        
        Returns:
            List of message dictionaries with role and content
        """
        return [
            {"role": entry.message.role, "content": entry.message.content}
            for entry in self.memory.entries
            if entry.message.role != "system"
        ]
    
    def clear_conversation(self) -> None:
        """Clear the conversation history, keeping the system prompt."""
        self.memory.clear(keep_system=True)
    
    def save_conversation(self, filepath: str) -> None:
        """Save the conversation history to a file."""
        self.memory.save_to_file(filepath)
    
    @classmethod
    def load_conversation(
        cls, 
        filepath: str, 
        provider_type: str = "openai",
        **kwargs
    ) -> "AdvancedAssistant":
        """
        Load a conversation from a file.
        
        Args:
            filepath: Path to the conversation file
            provider_type: The AI provider to use
            **kwargs: Additional arguments for initialization
            
        Returns:
            An initialized AdvancedAssistant with the loaded conversation
        """
        # Create a new instance
        assistant = cls(provider_type=provider_type, **kwargs)
        
        # Load the conversation
        assistant.memory = VectorMemory.load_from_file(
            filepath,
            provider=assistant.provider,
            embedder=assistant.embedder
        )
        
        return assistant


async def main():
    """Run a demo of the advanced assistant."""
    print("Initializing Spectra AI Advanced Assistant...")
    
    assistant = AdvancedAssistant(
        provider_type="openai",  # or "claude"
        persona="friendly, helpful, and slightly humorous",
        knowledge_areas="programming, AI, science, and general knowledge"
    )
    
    print("\nWelcome to the Spectra AI Advanced Assistant Demo!")
    print("Type 'exit' to quit, 'clear' to clear conversation, or 'save' to save conversation.\n")
    
    while True:
        user_input = input("You: ")
        
        if user_input.lower() in ("exit", "quit"):
            break
        elif user_input.lower() == "clear":
            assistant.clear_conversation()
            print("\nConversation cleared.")
            continue
        elif user_input.lower() == "save":
            assistant.save_conversation("conversation.json")
            print("\nConversation saved to conversation.json")
            continue
        
        print("\nAI is thinking...")
        response = await assistant.ask(user_input)
        print(f"\nAI: {response}\n")


if __name__ == "__main__":
    asyncio.run(main())
