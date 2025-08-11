"""
Tests for configuration utilities.
"""

import pytest
import tempfile
import json
from pathlib import Path
from libs.config import SpectraConfig, ProviderSettings, MemorySettings, ConfigManager


class TestProviderSettings:
    """Test ProviderSettings class."""
    
    def test_default_values(self):
        """Test default values are set correctly."""
        settings = ProviderSettings()
        assert settings.api_key is None
        assert settings.model == "gpt-3.5-turbo"
        assert settings.temperature == 0.7
        assert settings.max_tokens is None
        assert settings.timeout == 30


class TestMemorySettings:
    """Test MemorySettings class."""
    
    def test_default_values(self):
        """Test default values are set correctly."""
        settings = MemorySettings()
        assert settings.max_conversation_length == 100
        assert settings.vector_dimension == 1536
        assert settings.similarity_threshold == 0.7
        assert settings.max_search_results == 10


class TestSpectraConfig:
    """Test SpectraConfig class."""
    
    def test_default_initialization(self):
        """Test default initialization."""
        config = SpectraConfig()
        assert isinstance(config.openai, ProviderSettings)
        assert isinstance(config.claude, ProviderSettings)
        assert isinstance(config.memory, MemorySettings)
        assert config.template_directory == "models/templates"
        assert config.log_level == "INFO"
        assert config.enable_cache is True
    
    def test_from_env_with_values(self, monkeypatch):
        """Test loading from environment variables."""
        monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
        monkeypatch.setenv("OPENAI_MODEL", "gpt-4")
        monkeypatch.setenv("OPENAI_TEMPERATURE", "0.5")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-claude-key")
        monkeypatch.setenv("CLAUDE_MODEL", "claude-3-opus")
        monkeypatch.setenv("MAX_CONVERSATION_LENGTH", "50")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        
        config = SpectraConfig.from_env()
        
        assert config.openai.api_key == "test-openai-key"
        assert config.openai.model == "gpt-4"
        assert config.openai.temperature == 0.5
        assert config.claude.api_key == "test-claude-key"
        assert config.claude.model == "claude-3-opus"
        assert config.memory.max_conversation_length == 50
        assert config.log_level == "DEBUG"
    
    def test_from_env_without_values(self, monkeypatch):
        """Test loading from environment with no variables set."""
        # Clear relevant environment variables
        env_vars = [
            "OPENAI_API_KEY", "OPENAI_MODEL", "OPENAI_TEMPERATURE",
            "ANTHROPIC_API_KEY", "CLAUDE_MODEL", "CLAUDE_TEMPERATURE",
            "MAX_CONVERSATION_LENGTH", "SIMILARITY_THRESHOLD",
            "TEMPLATE_DIRECTORY", "LOG_LEVEL", "CACHE_DIRECTORY"
        ]
        for var in env_vars:
            monkeypatch.delenv(var, raising=False)
        
        config = SpectraConfig.from_env()
        
        # Should have default values
        assert config.openai.api_key is None
        assert config.openai.model == "gpt-3.5-turbo"
        assert config.log_level == "INFO"
    
    def test_to_file_and_from_file(self):
        """Test saving to and loading from file."""
        config = SpectraConfig()
        config.openai.api_key = "test-key"
        config.openai.model = "gpt-4"
        config.log_level = "DEBUG"
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_file = f.name
        
        try:
            # Save to file
            config.to_file(config_file)
            
            # Load from file
            loaded_config = SpectraConfig.from_file(config_file)
            
            assert loaded_config.openai.api_key == "test-key"
            assert loaded_config.openai.model == "gpt-4"
            assert loaded_config.log_level == "DEBUG"
        finally:
            Path(config_file).unlink(missing_ok=True)
    
    def test_from_file_nonexistent(self):
        """Test loading from non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            SpectraConfig.from_file("nonexistent.json")
    
    def test_validate_success(self):
        """Test successful validation."""
        config = SpectraConfig()
        config.openai.api_key = "test-key"
        config.openai.temperature = 0.5
        config.claude.temperature = 0.8
        config.memory.max_conversation_length = 10
        config.memory.similarity_threshold = 0.5
        
        errors = config.validate()
        assert len(errors) == 1  # Only template directory error expected
        assert "Template directory does not exist" in errors[0]
    
    def test_validate_failures(self):
        """Test validation failures."""
        config = SpectraConfig()
        config.openai.api_key = None
        config.claude.api_key = None
        config.openai.temperature = 3.0  # Invalid
        config.claude.temperature = 2.0  # Invalid
        config.memory.max_conversation_length = 0  # Invalid
        config.memory.similarity_threshold = 1.5  # Invalid
        
        errors = config.validate()
        
        assert len(errors) >= 5
        assert any("At least one API key" in error for error in errors)
        assert any("OpenAI temperature must be between 0.0 and 2.0" in error for error in errors)
        assert any("Claude temperature must be between 0.0 and 1.0" in error for error in errors)
        assert any("Max conversation length must be at least 1" in error for error in errors)
        assert any("Similarity threshold must be between 0.0 and 1.0" in error for error in errors)


class TestConfigManager:
    """Test ConfigManager class."""
    
    def test_load_config_from_env(self, monkeypatch):
        """Test loading config from environment when no file exists."""
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "test_config.json"
            manager = ConfigManager(str(config_file))
            
            config = manager.load_config()
            assert config.openai.api_key == "test-key"
            assert config.log_level == "DEBUG"
    
    def test_load_config_from_file(self):
        """Test loading config from existing file."""
        config_data = {
            "openai": {
                "api_key": "file-key",
                "model": "gpt-4",
                "temperature": 0.5,
                "max_tokens": None,
                "timeout": 30
            },
            "claude": {
                "api_key": None,
                "model": "claude-instant-1",
                "temperature": 0.7,
                "max_tokens": None,
                "timeout": 30
            },
            "memory": {
                "max_conversation_length": 75,
                "vector_dimension": 1536,
                "similarity_threshold": 0.8,
                "max_search_results": 5
            },
            "log_level": "WARNING"
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_file = f.name
        
        try:
            manager = ConfigManager(config_file)
            config = manager.load_config()
            
            assert config.openai.api_key == "file-key"
            assert config.openai.model == "gpt-4"
            assert config.openai.temperature == 0.5
            assert config.memory.max_conversation_length == 75
            assert config.log_level == "WARNING"
        finally:
            Path(config_file).unlink(missing_ok=True)
    
    def test_save_config(self):
        """Test saving configuration to file."""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            config_file = f.name
        
        try:
            manager = ConfigManager(config_file)
            manager._config = SpectraConfig()
            manager._config.openai.api_key = "test-save-key"
            manager._config.log_level = "ERROR"
            
            manager.save_config()
            
            # Verify file was created and contains correct data
            with open(config_file, 'r') as f:
                saved_data = json.load(f)
            
            assert saved_data["openai"]["api_key"] == "test-save-key"
            assert saved_data["log_level"] == "ERROR"
        finally:
            Path(config_file).unlink(missing_ok=True)
    
    def test_update_config(self, monkeypatch):
        """Test updating configuration."""
        monkeypatch.setenv("OPENAI_API_KEY", "initial-key")
        
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "test_config.json"
            manager = ConfigManager(str(config_file))
            
            # Load initial config
            config = manager.load_config()
            assert config.log_level == "INFO"
            
            # Update config
            manager.update_config(log_level="DEBUG")
            assert manager.config.log_level == "DEBUG"
