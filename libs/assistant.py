"""
Example AI assistant implementation using Spectra Core components.

This module demonstrates how to use various components of Spectra Core
to create a simple AI assistant.
"""

import asyncio
import os
from typing import List, Optional
from dotenv import load_dotenv

from i_core.provider import ProviderConfig, Message, AIResponse
from i_core.openai_provider import OpenAIProvider
from memory.conversation import ConversationMemory
from models.prompt_templates import PromptTemplate


class SimpleAssistant:
    """
    A simple AI assistant implementation using Spectra Core components.
    
    This class demonstrates how to combine the provider, memory, and prompt
    template components to create a functional AI assistant.
    """
    
    def __init__(
        self,
        system_prompt: Optional[str] = None,
        provider_type: str = "huggingface",
        model_name: str = "teknium/OpenHermes-2.5-Mistral-7B",
        max_tokens: int = 1000,
        temperature: float = 0.7
    ):
        """
        Initialize the assistant.
        
        Args:
            system_prompt: The system prompt to use (optional)
            model: The model to use for generation
            max_tokens: The maximum number of tokens to generate
            temperature: The temperature to use for generation
        """
        # Load environment variables
        load_dotenv()
        
        # Set up the provider based on type
        if provider_type.lower() == "huggingface":
            from i_core import create_huggingface_provider
            self.provider = create_huggingface_provider(
                model_name=model_name,
                use_local=False,
                temperature=temperature,
                max_length=max_tokens
            )
        elif provider_type.lower() == "openai":
            self.provider = OpenAIProvider()
            self.config = ProviderConfig(
                api_key=os.getenv("OPENAI_API_KEY"),
                model=model_name,
                temperature=temperature,
                max_tokens=max_tokens
            )
            self.provider.initialize(self.config)
        else:
            raise ValueError(f"Unsupported provider type: {provider_type}")
        
        # Set up memory with system prompt
        default_system_prompt = (
            "You are a helpful, friendly AI assistant. "
            "Provide clear, concise responses to user queries."
        )
        self.memory = ConversationMemory(
            provider=self.provider,
            system_prompt=system_prompt or default_system_prompt
        )
    
    async def ask(self, question: str) -> str:
        """
        Ask the assistant a question and get a response.
        
        Args:
            question: The question to ask
            
        Returns:
            The assistant's response
        """
        # Add the user's question to memory
        self.memory.add_message(Message(role="user", content=question))
        
        # Get messages within token limit
        messages = self.memory.get_messages_within_token_limit()
        
        # Generate a response
        response: AIResponse = await self.provider.generate(messages)
        
        # Add the response to memory
        self.memory.add_message(
            Message(role="assistant", content=response.content)
        )
        
        return response.content
    
    def get_conversation_history(self) -> List[Message]:
        """
        Get the full conversation history.
        
        Returns:
            The conversation history as a list of messages
        """
        return self.memory.get_messages(include_system=False)
    
    def clear_conversation(self) -> None:
        """Clear the conversation history, keeping the system prompt."""
        self.memory.clear(keep_system=True)


async def main():
    """Run a simple demo of the assistant."""
    assistant = SimpleAssistant()
    
    print("Welcome to the Spectra AI Assistant Demo!")
    print("Type 'exit' to quit.\n")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ("exit", "quit"):
            break
        
        print("\nAI is thinking...")
        response = await assistant.ask(user_input)
        print(f"\nAI: {response}\n")


if __name__ == "__main__":
    asyncio.run(main())
