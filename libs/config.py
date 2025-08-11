"""
Configuration Management Module

This module provides configuration management utilities for Spectra Core,
including environment variable handling, configuration validation, and
settings management.
"""

import os
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ProviderSettings:
    """Settings for AI providers."""
    api_key: Optional[str] = None
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    timeout: int = 30


@dataclass
class MemorySettings:
    """Settings for memory components."""
    max_conversation_length: int = 100
    vector_dimension: int = 1536
    similarity_threshold: float = 0.7
    max_search_results: int = 10


@dataclass
class SpectraConfig:
    """Main configuration class for Spectra Core."""
    
    # Provider settings
    openai: ProviderSettings = field(default_factory=ProviderSettings)
    claude: ProviderSettings = field(default_factory=ProviderSettings)
    
    # Memory settings
    memory: MemorySettings = field(default_factory=MemorySettings)
    
    # Template settings
    template_directory: str = "models/templates"
    
    # Logging settings
    log_level: str = "INFO"
    log_file: Optional[str] = None
    
    # Cache settings
    enable_cache: bool = True
    cache_directory: str = ".spectra_cache"
    cache_ttl: int = 3600  # 1 hour
    
    @classmethod
    def from_env(cls) -> "SpectraConfig":
        """Create configuration from environment variables."""
        config = cls()
        
        # OpenAI settings
        if openai_key := os.getenv("OPENAI_API_KEY"):
            config.openai.api_key = openai_key
        if openai_model := os.getenv("OPENAI_MODEL"):
            config.openai.model = openai_model
        if openai_temp := os.getenv("OPENAI_TEMPERATURE"):
            config.openai.temperature = float(openai_temp)
        
        # Claude settings
        if claude_key := os.getenv("ANTHROPIC_API_KEY"):
            config.claude.api_key = claude_key
        if claude_model := os.getenv("CLAUDE_MODEL"):
            config.claude.model = claude_model
        if claude_temp := os.getenv("CLAUDE_TEMPERATURE"):
            config.claude.temperature = float(claude_temp)
        
        # Memory settings
        if max_conv := os.getenv("MAX_CONVERSATION_LENGTH"):
            config.memory.max_conversation_length = int(max_conv)
        if sim_threshold := os.getenv("SIMILARITY_THRESHOLD"):
            config.memory.similarity_threshold = float(sim_threshold)
        
        # Other settings
        if template_dir := os.getenv("TEMPLATE_DIRECTORY"):
            config.template_directory = template_dir
        if log_level := os.getenv("LOG_LEVEL"):
            config.log_level = log_level
        if cache_dir := os.getenv("CACHE_DIRECTORY"):
            config.cache_directory = cache_dir
        
        return config
    
    @classmethod
    def from_file(cls, filepath: str) -> "SpectraConfig":
        """Load configuration from a JSON file."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {filepath}")
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        # Create config with defaults
        config = cls()
        
        # Update with file data
        if "openai" in data:
            for key, value in data["openai"].items():
                setattr(config.openai, key, value)
        
        if "claude" in data:
            for key, value in data["claude"].items():
                setattr(config.claude, key, value)
        
        if "memory" in data:
            for key, value in data["memory"].items():
                setattr(config.memory, key, value)
        
        # Update other settings
        for key in ["template_directory", "log_level", "log_file", 
                   "enable_cache", "cache_directory", "cache_ttl"]:
            if key in data:
                setattr(config, key, data[key])
        
        return config
    
    def to_file(self, filepath: str) -> None:
        """Save configuration to a JSON file."""
        data = {
            "openai": {
                "api_key": self.openai.api_key,
                "model": self.openai.model,
                "temperature": self.openai.temperature,
                "max_tokens": self.openai.max_tokens,
                "timeout": self.openai.timeout
            },
            "claude": {
                "api_key": self.claude.api_key,
                "model": self.claude.model,
                "temperature": self.claude.temperature,
                "max_tokens": self.claude.max_tokens,
                "timeout": self.claude.timeout
            },
            "memory": {
                "max_conversation_length": self.memory.max_conversation_length,
                "vector_dimension": self.memory.vector_dimension,
                "similarity_threshold": self.memory.similarity_threshold,
                "max_search_results": self.memory.max_search_results
            },
            "template_directory": self.template_directory,
            "log_level": self.log_level,
            "log_file": self.log_file,
            "enable_cache": self.enable_cache,
            "cache_directory": self.cache_directory,
            "cache_ttl": self.cache_ttl
        }
        
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def validate(self) -> List[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        # Check required API keys
        if not self.openai.api_key and not self.claude.api_key:
            errors.append("At least one API key (OpenAI or Claude) must be provided")
        
        # Validate temperature ranges
        if not 0.0 <= self.openai.temperature <= 2.0:
            errors.append("OpenAI temperature must be between 0.0 and 2.0")
        
        if not 0.0 <= self.claude.temperature <= 1.0:
            errors.append("Claude temperature must be between 0.0 and 1.0")
        
        # Validate memory settings
        if self.memory.max_conversation_length < 1:
            errors.append("Max conversation length must be at least 1")
        
        if not 0.0 <= self.memory.similarity_threshold <= 1.0:
            errors.append("Similarity threshold must be between 0.0 and 1.0")
        
        # Validate directories
        if not Path(self.template_directory).exists():
            errors.append(f"Template directory does not exist: {self.template_directory}")
        
        return errors


class ConfigManager:
    """Manages configuration loading and validation."""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize config manager."""
        self.config_file = config_file or "spectra.config.json"
        self._config: Optional[SpectraConfig] = None
    
    @property
    def config(self) -> SpectraConfig:
        """Get the current configuration."""
        if self._config is None:
            self.load_config()
        return self._config
    
    def load_config(self) -> SpectraConfig:
        """Load configuration from file or environment."""
        # Try to load from file first
        if Path(self.config_file).exists():
            self._config = SpectraConfig.from_file(self.config_file)
        else:
            # Fall back to environment variables
            self._config = SpectraConfig.from_env()
        
        # Validate configuration
        errors = self._config.validate()
        if errors:
            raise ValueError(f"Configuration validation failed:\n" + "\n".join(errors))
        
        return self._config
    
    def save_config(self) -> None:
        """Save current configuration to file."""
        if self._config:
            self._config.to_file(self.config_file)
    
    def update_config(self, **kwargs) -> None:
        """Update configuration with new values."""
        if self._config is None:
            self.load_config()
        
        for key, value in kwargs.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
        
        # Re-validate after updates
        errors = self._config.validate()
        if errors:
            raise ValueError(f"Configuration validation failed after update:\n" + "\n".join(errors))


# Global config manager instance
_config_manager = ConfigManager()


def get_config() -> SpectraConfig:
    """Get the global configuration instance."""
    return _config_manager.config


def update_config(**kwargs) -> None:
    """Update the global configuration."""
    _config_manager.update_config(**kwargs)


def save_config() -> None:
    """Save the global configuration to file."""
    _config_manager.save_config()
