"""
Hugging Face provider implementation for Spectra Core.

Supports local and hosted inference of open-source models like:
- OpenHermes-2.5-Mistral-7B (teknium/OpenHermes-2.5-Mistral-7B)
- Mistral models
- Other HuggingFace text-generation models
"""

import os
import logging
from typing import Dict, List, Optional, Any, Union
from pathlib import Path

try:
    from transformers import (
        AutoTokenizer, 
        AutoModelForCausalLM, 
        pipeline,
        TextGenerationPipeline
    )
    from huggingface_hub import InferenceClient
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False

from .provider import AIProvider, ProviderConfig


class HuggingFaceConfig(ProviderConfig):
    """Configuration for Hugging Face provider."""
    
    def __init__(
        self,
        model_name: str = "teknium/OpenHermes-2.5-Mistral-7B",
        use_local: bool = False,
        device: str = "auto",
        max_length: int = 2048,
        temperature: float = 0.7,
        do_sample: bool = True,
        top_p: float = 0.9,
        hf_token: Optional[str] = None,
        cache_dir: Optional[str] = None,
        **kwargs
    ):
        # Set the model field required by ProviderConfig
        kwargs['model'] = model_name
        super().__init__(**kwargs)
        self.model_name = model_name
        self.use_local = use_local
        self.device = device
        self.max_length = max_length
        self.temperature = temperature
        self.do_sample = do_sample
        self.top_p = top_p
        self.hf_token = hf_token or os.getenv("HF_TOKEN")
        self.cache_dir = cache_dir


class HuggingFaceProvider(AIProvider):
    """Hugging Face model provider supporting local and hosted inference."""
    
    RECOMMENDED_MODELS = {
        "openhermes-mistral": "teknium/OpenHermes-2.5-Mistral-7B",
        "openhermes-2": "teknium/OpenHermes-2-Mistral-7B", 
        "mistral-7b": "mistralai/Mistral-7B-Instruct-v0.1",
        "zephyr": "HuggingFaceH4/zephyr-7b-beta",
        "neural-chat": "Intel/neural-chat-7b-v3-1",
        "code-llama": "codellama/CodeLlama-7b-Instruct-hf"
    }
    
    def __init__(self, config: Optional[HuggingFaceConfig] = None):
        """Initialize Hugging Face provider."""
        if not HF_AVAILABLE:
            raise ImportError(
                "Hugging Face transformers not available. Install with: "
                "pip install transformers torch accelerate"
            )
        
        self.config = config or HuggingFaceConfig()
        self.logger = logging.getLogger(__name__)
        
        # Initialize based on local vs hosted
        if self.config.use_local:
            self._init_local_model()
        else:
            self._init_inference_client()
    
    def _init_local_model(self):
        """Initialize local model for inference."""
        try:
            self.logger.info(f"Loading local model: {self.config.model_name}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.config.model_name,
                token=self.config.hf_token,
                cache_dir=self.config.cache_dir
            )
            
            # Set pad token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config.model_name,
                token=self.config.hf_token,
                cache_dir=self.config.cache_dir,
                device_map=self.config.device,
                torch_dtype="auto"
            )
            
            # Create pipeline
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device_map=self.config.device
            )
            
            self.client = None
            self.logger.info("Local model loaded successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to load local model: {e}")
            raise
    
    def _init_inference_client(self):
        """Initialize Hugging Face Inference API client."""
        self.client = InferenceClient(
            model=self.config.model_name,
            token=self.config.hf_token
        )
        self.pipeline = None
        self.tokenizer = None
        self.model = None
        self.logger.info(f"Inference client initialized for: {self.config.model_name}")
    
    def _format_messages_for_model(self, messages: List[Dict[str, str]]) -> str:
        """Format messages for the specific model format."""
        # OpenHermes uses ChatML format
        if "openhermes" in self.config.model_name.lower():
            formatted = ""
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                formatted += f"<|im_start|>{role}\n{content}<|im_end|>\n"
            formatted += "<|im_start|>assistant\n"
            return formatted
        
        # Mistral format
        elif "mistral" in self.config.model_name.lower():
            formatted = ""
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role == "user":
                    formatted += f"[INST] {content} [/INST] "
                elif role == "assistant":
                    formatted += f"{content} "
                else:
                    formatted += f"{content} "
            return formatted.strip()
        
        # Default format - simple concatenation
        else:
            return "\n".join([
                f"{msg.get('role', 'user')}: {msg.get('content', '')}"
                for msg in messages
            ]) + "\nassistant:"
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate chat completion."""
        try:
            # Format input
            prompt = self._format_messages_for_model(messages)
            
            # Use provided parameters or defaults
            gen_kwargs = {
                "max_length": max_tokens or self.config.max_length,
                "temperature": temperature or self.config.temperature,
                "do_sample": self.config.do_sample,
                "top_p": self.config.top_p,
                "pad_token_id": None,
                **kwargs
            }
            
            if self.config.use_local and self.pipeline:
                # Local inference
                gen_kwargs["return_full_text"] = False
                result = self.pipeline(prompt, **gen_kwargs)
                
                if result and len(result) > 0:
                    response_text = result[0]["generated_text"]
                else:
                    response_text = "No response generated"
                
                return {
                    "choices": [{
                        "message": {
                            "role": "assistant",
                            "content": response_text.strip()
                        },
                        "finish_reason": "stop"
                    }],
                    "usage": {
                        "prompt_tokens": len(prompt.split()),
                        "completion_tokens": len(response_text.split()),
                        "total_tokens": len(prompt.split()) + len(response_text.split())
                    },
                    "model": self.config.model_name
                }
            
            elif self.client:
                # Hosted inference
                response = self.client.text_generation(
                    prompt,
                    max_new_tokens=gen_kwargs["max_length"],
                    temperature=gen_kwargs["temperature"],
                    do_sample=gen_kwargs["do_sample"],
                    top_p=gen_kwargs["top_p"],
                    return_full_text=False
                )
                
                return {
                    "choices": [{
                        "message": {
                            "role": "assistant", 
                            "content": response.strip()
                        },
                        "finish_reason": "stop"
                    }],
                    "usage": {
                        "prompt_tokens": len(prompt.split()),
                        "completion_tokens": len(response.split()),
                        "total_tokens": len(prompt.split()) + len(response.split())
                    },
                    "model": self.config.model_name
                }
            
            else:
                raise RuntimeError("No inference method available")
                
        except Exception as e:
            self.logger.error(f"Chat completion failed: {e}")
            raise
    
    async def get_embeddings(
        self,
        text: Union[str, List[str]],
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get text embeddings (if model supports it)."""
        # Most generative models don't support embeddings
        # This would need a separate embedding model
        raise NotImplementedError(
            "Embeddings not supported for generative models. "
            "Use a dedicated embedding model like sentence-transformers."
        )
    
    def validate_config(self) -> bool:
        """Validate provider configuration."""
        try:
            if self.config.use_local:
                # Check if model files exist locally
                return self.pipeline is not None and self.model is not None
            else:
                # Check if inference client can connect
                return self.client is not None
        except Exception as e:
            self.logger.error(f"Config validation failed: {e}")
            return False
    
    def get_available_models(self) -> List[str]:
        """Get list of available/recommended models."""
        return list(self.RECOMMENDED_MODELS.values())
    
    def get_model_info(self, model_name: Optional[str] = None) -> Dict[str, Any]:
        """Get information about the current or specified model."""
        target_model = model_name or self.config.model_name
        
        info = {
            "model_name": target_model,
            "provider": "huggingface",
            "local_inference": self.config.use_local,
            "recommended": target_model in self.RECOMMENDED_MODELS.values()
        }
        
        # Add model-specific info
        if "openhermes" in target_model.lower():
            info.update({
                "type": "instruction_tuned",
                "base_model": "Mistral-7B",
                "format": "ChatML",
                "use_case": "General conversation, reasoning, coding"
            })
        elif "mistral" in target_model.lower():
            info.update({
                "type": "base_model",
                "format": "Mistral",
                "use_case": "Text generation, completion"
            })
        
        return info


def create_huggingface_provider(
    model_name: str = "teknium/OpenHermes-2.5-Mistral-7B",
    use_local: bool = False,
    **kwargs
) -> HuggingFaceProvider:
    """Convenience function to create HuggingFace provider."""
    config = HuggingFaceConfig(
        model_name=model_name,
        use_local=use_local,
        **kwargs
    )
    return HuggingFaceProvider(config)
