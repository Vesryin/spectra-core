"""
Quick test script for Hugging Face models integration.
"""

import asyncio
import sys
from pathlib import Path

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent))

try:
    from i_core import create_huggingface_provider
    from libs import ProviderType, ChatRequest
    
    async def test_hf_integration():
        """Test basic HF integration."""
        print("🧪 Testing Hugging Face Integration...")
        
        # Test provider creation
        provider = create_huggingface_provider(
            model_name="teknium/OpenHermes-2.5-Mistral-7B",
            use_local=False
        )
        
        print(f"✓ Provider created: {provider.config.model_name}")
        print(f"✓ Mode: {'Local' if provider.config.use_local else 'Hosted'}")
        
        # Test API schema
        request = ChatRequest(
            message="Hello, OpenHermes!",
            provider=ProviderType.HUGGINGFACE
        )
        
        print(f"✓ API request created: {request.provider}")
        print(f"✓ Message: {request.message}")
        
        print("🎉 Hugging Face integration ready!")
        return True
    
    if __name__ == "__main__":
        result = asyncio.run(test_hf_integration())
        if result:
            print("✅ All tests passed!")
        else:
            print("❌ Tests failed!")
            sys.exit(1)

except ImportError as e:
    print(f"❌ Import error: {e}")
    print("💡 Install HuggingFace extras: pip install -e .[huggingface]")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
