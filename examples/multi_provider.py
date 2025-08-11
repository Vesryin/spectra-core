"""
Multi-Provider Example

This example demonstrates how to use multiple AI providers
(OpenAI and Claude) with the same prompt.
"""

import os
from dotenv import load_dotenv
from i_core import OpenAIProvider, ClaudeProvider
from memory import ConversationMemory


# Load environment variables from .env file
load_dotenv()


def main():
    """Run the multi-provider example."""
    print("Spectra AI Multi-Provider Example\n")
    
    # Initialize providers
    openai_provider = OpenAIProvider(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="gpt-3.5-turbo"
    )
    
    claude_provider = ClaudeProvider(
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        model="claude-instant-1"
    )
    
    # Create conversation memories for each provider
    openai_memory = ConversationMemory()
    claude_memory = ConversationMemory()
    
    # Test prompt
    system_prompt = """You are a helpful AI assistant that provides concise responses."""
    
    user_prompt = """Explain the difference between Python's list comprehensions and generator expressions in 3 bullet points."""
    
    # Get response from OpenAI
    print("Querying OpenAI...")
    openai_response = openai_provider.complete(
        system_message=system_prompt,
        user_message=user_prompt,
        memory=openai_memory
    )
    
    # Get response from Claude
    print("Querying Claude...")
    claude_response = claude_provider.complete(
        system_message=system_prompt,
        user_message=user_prompt,
        memory=claude_memory
    )
    
    # Display results
    print("\n" + "-" * 80)
    print("OpenAI Response:")
    print("-" * 80)
    print(openai_response)
    print("\n" + "-" * 80)
    
    print("Claude Response:")
    print("-" * 80)
    print(claude_response)
    print("\n" + "-" * 80)
    
    # Compare token usage
    openai_tokens = openai_provider.last_token_usage
    claude_tokens = claude_provider.last_token_usage
    
    print("\nToken Usage Comparison:")
    print(f"OpenAI: Input tokens: {openai_tokens['input']} | Output tokens: {openai_tokens['output']} | Total: {openai_tokens['total']}")
    print(f"Claude: Input tokens: {claude_tokens['input']} | Output tokens: {claude_tokens['output']} | Total: {claude_tokens['total']}")
    
    # Follow-up question to demonstrate memory
    print("\n" + "-" * 80)
    print("Follow-up question with memory:")
    print("-" * 80)
    
    follow_up = "Give me a simple code example of each."
    
    # Get follow-up from OpenAI
    print("Querying OpenAI with follow-up...")
    openai_followup = openai_provider.complete(
        user_message=follow_up,
        memory=openai_memory
    )
    
    # Get follow-up from Claude
    print("Querying Claude with follow-up...")
    claude_followup = claude_provider.complete(
        user_message=follow_up,
        memory=claude_memory
    )
    
    # Display results
    print("\n" + "-" * 80)
    print("OpenAI Follow-up Response:")
    print("-" * 80)
    print(openai_followup)
    print("\n" + "-" * 80)
    
    print("Claude Follow-up Response:")
    print("-" * 80)
    print(claude_followup)
    print("\n" + "-" * 80)


if __name__ == "__main__":
    main()
