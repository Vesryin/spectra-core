"""
Example usage of Hugging Face models in Spectra Core.

This demonstrates how to use Open Hermes and Mistral models
both locally and via Hugging Face Inference API.
"""

import asyncio
import os
from pathlib import Path

# Add parent directory to path for imports
import sys
sys.path.append(str(Path(__file__).parent.parent))

from i_core import create_huggingface_provider, HuggingFaceConfig


async def demo_huggingface_models():
    """Demonstrate different Hugging Face model configurations."""
    
    print("🤖 Hugging Face Models Demo")
    print("=" * 50)
    
    # 1. OpenHermes-2.5-Mistral (Hosted Inference)
    print("\n📡 Testing OpenHermes-2.5-Mistral (Hosted)")
    print("-" * 40)
    
    try:
        # Create hosted provider
        provider = create_huggingface_provider(
            model_name="teknium/OpenHermes-2.5-Mistral-7B",
            use_local=False,
            temperature=0.7
        )
        
        print(f"✓ Model: {provider.config.model_name}")
        print(f"✓ Mode: {'Local' if provider.config.use_local else 'Hosted'}")
        
        # Test chat completion
        messages = [
            {"role": "user", "content": "Explain quantum computing in simple terms."}
        ]
        
        response = await provider.chat_completion(messages)
        print(f"✓ Response: {response['choices'][0]['message']['content'][:100]}...")
        print(f"✓ Tokens: {response['usage']['total_tokens']}")
        
    except Exception as e:
        print(f"❌ Hosted inference failed: {e}")
        print("💡 You may need to set HF_TOKEN environment variable")
    
    # 2. Local Inference (if you have the model downloaded)
    print("\n💻 Testing Local Inference Setup")
    print("-" * 40)
    
    try:
        # Create local provider (will fail if model not downloaded)
        local_config = HuggingFaceConfig(
            model_name="teknium/OpenHermes-2.5-Mistral-7B",
            use_local=True,
            temperature=0.7,
            max_length=512
        )
        
        print(f"✓ Local config created for: {local_config.model_name}")
        print(f"✓ Max length: {local_config.max_length}")
        print("⚠️  Local inference requires model download (several GB)")
        
        # Uncomment to actually try local inference:
        # provider_local = HuggingFaceProvider(local_config)
        # response_local = await provider_local.chat_completion(messages)
        
    except Exception as e:
        print(f"ℹ️  Local setup info: {e}")
    
    # 3. Model Information
    print("\n📋 Available Models")
    print("-" * 40)
    
    provider = create_huggingface_provider()
    available_models = provider.get_available_models()
    
    for i, model in enumerate(available_models, 1):
        model_info = provider.get_model_info(model)
        print(f"{i}. {model}")
        print(f"   Type: {model_info.get('type', 'Unknown')}")
        print(f"   Use case: {model_info.get('use_case', 'General')}")
    
    # 4. Configuration Examples
    print("\n⚙️  Configuration Examples")
    print("-" * 40)
    
    configs = {
        "Fast Generation": HuggingFaceConfig(
            model_name="teknium/OpenHermes-2.5-Mistral-7B",
            temperature=0.3,
            max_length=256,
            use_local=False
        ),
        "Creative Writing": HuggingFaceConfig(
            model_name="teknium/OpenHermes-2.5-Mistral-7B", 
            temperature=0.9,
            top_p=0.95,
            max_length=1024,
            use_local=False
        ),
        "Code Generation": HuggingFaceConfig(
            model_name="codellama/CodeLlama-7b-Instruct-hf",
            temperature=0.1,
            max_length=512,
            use_local=False
        )
    }
    
    for name, config in configs.items():
        print(f"• {name}:")
        print(f"  Model: {config.model_name.split('/')[-1]}")
        print(f"  Temperature: {config.temperature}")
        print(f"  Max Length: {config.max_length}")


async def interactive_chat():
    """Interactive chat with OpenHermes model."""
    
    print("\n💬 Interactive Chat with OpenHermes")
    print("=" * 50)
    print("Type 'quit' to exit, 'clear' to reset conversation")
    
    # Create provider
    provider = create_huggingface_provider(
        model_name="teknium/OpenHermes-2.5-Mistral-7B",
        use_local=False,
        temperature=0.7
    )
    
    conversation = []
    
    while True:
        try:
            user_input = input("\n🧑 You: ").strip()
            
            if user_input.lower() == 'quit':
                print("👋 Goodbye!")
                break
            elif user_input.lower() == 'clear':
                conversation = []
                print("🗑️  Conversation cleared!")
                continue
            elif not user_input:
                continue
            
            # Add user message
            conversation.append({"role": "user", "content": user_input})
            
            # Get response
            print("🤖 OpenHermes: ", end="", flush=True)
            response = await provider.chat_completion(conversation)
            
            assistant_message = response['choices'][0]['message']['content']
            print(assistant_message)
            
            # Add assistant response to conversation
            conversation.append({"role": "assistant", "content": assistant_message})
            
            # Show token usage
            tokens = response['usage']['total_tokens']
            print(f"📊 Tokens: {tokens}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


def main():
    """Main demo function."""
    print("🚀 Starting Hugging Face Models Demo")
    
    # Check if HF token is available
    hf_token = os.getenv("HF_TOKEN")
    if not hf_token:
        print("⚠️  No HF_TOKEN found. Some features may be limited.")
        print("💡 Set HF_TOKEN environment variable for full access.")
    
    print("\nChoose a demo:")
    print("1. Model overview and examples")
    print("2. Interactive chat")
    print("3. Both")
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice in ["1", "3"]:
        asyncio.run(demo_huggingface_models())
    
    if choice in ["2", "3"]:
        asyncio.run(interactive_chat())


if __name__ == "__main__":
    main()
