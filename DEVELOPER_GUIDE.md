# Spectra Core Developer Guide

## Table of Contents

1. [Getting Started](#getting-started)
2. [Architecture Overview](#architecture-overview)
3. [Core Components](#core-components)
4. [Configuration](#configuration)
5. [Examples and Usage](#examples-and-usage)
6. [Testing](#testing)
7. [Deployment](#deployment)
8. [Contributing](#contributing)

## Getting Started

### Prerequisites

- Python 3.11 or higher
- pip package manager
- Git (for version control)
- API keys for AI providers (OpenAI, Anthropic)

### Quick Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Vesryin/spectra-core.git
   cd spectra-core
   ```

2. **Run the deployment script:**
   ```bash
   python scripts/deploy.py
   ```

3. **Configure API keys:**
   Edit the `.env` file and add your API keys:
   ```
   OPENAI_API_KEY=your-openai-api-key
   ANTHROPIC_API_KEY=your-anthropic-api-key
   ```

4. **Activate virtual environment:**
   ```bash
   # Windows
   .\venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

5. **Run examples:**
   ```bash
   python examples/complete_chatbot.py
   ```

## Architecture Overview

Spectra Core follows a modular architecture with the following principles:

- **Modularity**: Each component can be used independently
- **Extensibility**: Easy to add new providers and features
- **Type Safety**: Full type hints and validation
- **Caching**: Built-in caching for performance
- **Logging**: Comprehensive logging and monitoring

### Directory Structure

```
spectra-core/
├── i_core/                 # AI provider interfaces
│   ├── provider.py         # Base provider interface
│   ├── openai_provider.py  # OpenAI implementation
│   └── claude_provider.py  # Anthropic Claude implementation
├── models/                 # Prompt templates and models
│   ├── prompt_templates.py # Template classes
│   ├── template_library.py # Template loader
│   └── templates/          # Built-in templates
├── memory/                 # Memory management
│   ├── conversation.py     # Conversation memory
│   └── vector_memory.py    # Vector-based memory
├── libs/                   # Core utilities
│   ├── config.py          # Configuration management
│   ├── logging.py         # Logging utilities
│   └── cache.py           # Caching utilities
├── s_utils/               # TypeScript utilities
│   ├── typescript.py      # TS conversion
│   └── ts_schema.py       # Schema validation
├── tests/                 # Test suite
├── examples/              # Usage examples
└── scripts/               # Deployment scripts
```

## Core Components

### AI Providers (`i_core`)

The provider system allows you to use different AI services with a common interface:

```python
from i_core import OpenAIProvider, ClaudeProvider

# Initialize providers
openai = OpenAIProvider(api_key="your-key", model="gpt-4")
claude = ClaudeProvider(api_key="your-key", model="claude-3-opus")

# Use the same interface for both
response = openai.complete(
    system_message="You are a helpful assistant.",
    user_message="Hello!"
)
```

#### Supported Providers

- **OpenAI**: GPT-3.5, GPT-4, and other OpenAI models
- **Anthropic**: Claude Instant, Claude 3 Opus, Sonnet, Haiku

#### Features

- Token usage tracking
- Streaming support
- Rate limiting
- Error handling and retries

### Memory Management (`memory`)

Two types of memory systems for maintaining context:

#### Conversation Memory
```python
from memory import ConversationMemory

memory = ConversationMemory()
# Automatically manages conversation history
```

#### Vector Memory
```python
from memory import VectorMemory, SimpleEmbedder

embedder = SimpleEmbedder(api_key="your-key")
memory = VectorMemory(embedder=embedder)

# Add entries
memory.add_entry({"id": "1", "content": "Information about AI"})

# Search
results = memory.search("What is AI?", top_k=3)
```

### Prompt Templates (`models`)

Dynamic prompt generation with template support:

```python
from models import PromptTemplate, TemplateLibrary

# Using templates directly
template = PromptTemplate("Hello {{name}}, you are a {{role}}.")
rendered = template.render(name="Alice", role="developer")

# Using template library
library = TemplateLibrary()
template = library.load_template("system_role")
```

### TypeScript Utilities (`s_utils`)

Bridge between TypeScript and Python:

```python
from s_utils import ts_interface_to_pydantic, TSSchemaValidator

# Convert TypeScript interface to Pydantic
ts_code = "interface User { id: number; name: string; }"
pydantic_code = ts_interface_to_pydantic(ts_code)

# Validate objects against TypeScript schemas
validator = TSSchemaValidator(ts_code)
is_valid, errors = validator.validate({"id": 1, "name": "John"})
```

### Utilities (`libs`)

#### Configuration Management
```python
from libs import get_config, SpectraConfig

# Load from environment or file
config = get_config()

# Access settings
api_key = config.openai.api_key
model = config.openai.model
```

#### Logging
```python
from libs import get_logger

logger = get_logger()
logger.info("Application started")
logger.log_api_call("openai", "gpt-4", 150, 0.5)
```

#### Caching
```python
from libs import get_cache, cached

# Manual caching
cache = get_cache()
cache.set("expensive_data", computed_value, ttl=3600)

# Decorator caching
@cached("function_name", ttl=300)
def expensive_function(param):
    return complex_computation(param)
```

## Configuration

### Environment Variables

Create a `.env` file with your configuration:

```bash
# AI Provider Keys
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key

# Model Settings
OPENAI_MODEL=gpt-4
CLAUDE_MODEL=claude-3-opus-20240229
OPENAI_TEMPERATURE=0.7

# Memory Settings
MAX_CONVERSATION_LENGTH=100
SIMILARITY_THRESHOLD=0.7

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/spectra.log

# Caching
CACHE_DIRECTORY=.spectra_cache
```

### Configuration Files

For more complex setups, use JSON configuration:

```json
{
  "openai": {
    "api_key": "your-key",
    "model": "gpt-4",
    "temperature": 0.7,
    "max_tokens": 2000
  },
  "claude": {
    "api_key": "your-key", 
    "model": "claude-3-opus-20240229",
    "temperature": 0.7
  },
  "memory": {
    "max_conversation_length": 50,
    "similarity_threshold": 0.8
  },
  "log_level": "DEBUG",
  "enable_cache": true
}
```

Load with:
```python
from libs import SpectraConfig
config = SpectraConfig.from_file("my_config.json")
```

## Examples and Usage

### Basic Assistant

```python
from i_core import OpenAIProvider
from memory import ConversationMemory

provider = OpenAIProvider(api_key="your-key")
memory = ConversationMemory()

response = provider.complete(
    system_message="You are a helpful coding assistant.",
    user_message="How do I implement a binary search?",
    memory=memory
)

print(response)
```

### Multi-Provider Comparison

```python
from i_core import OpenAIProvider, ClaudeProvider

providers = {
    "OpenAI": OpenAIProvider(api_key="openai-key"),
    "Claude": ClaudeProvider(api_key="claude-key")
}

question = "Explain machine learning in simple terms."

for name, provider in providers.items():
    response = provider.complete(user_message=question)
    print(f"{name}: {response}")
```

### Knowledge Base with Vector Memory

```python
from memory import VectorMemory, SimpleEmbedder
from i_core import OpenAIProvider

# Setup
embedder = SimpleEmbedder(api_key="your-key")
memory = VectorMemory(embedder=embedder)
provider = OpenAIProvider(api_key="your-key")

# Add knowledge
knowledge = [
    {"id": "1", "content": "Python is a programming language..."},
    {"id": "2", "content": "Machine learning is a subset of AI..."},
]

for item in knowledge:
    memory.add_entry(item)

# Query with context
query = "What is Python?"
relevant_info = memory.search(query, top_k=2)

# Use in prompt
context = "\n".join([item["content"] for item in relevant_info])
response = provider.complete(
    system_message=f"Answer based on this context:\n{context}",
    user_message=query
)
```

### Template-Based Responses

```python
from models import PromptTemplate
from i_core import OpenAIProvider

# Create template
template = PromptTemplate("""
You are a {{role}} assistant specialized in {{domain}}.

Task: {{task}}

Guidelines:
{% for guideline in guidelines %}
- {{guideline}}
{% endfor %}

Please help the user with their request.
""")

# Render with context
prompt = template.render(
    role="senior",
    domain="software development", 
    task="code review",
    guidelines=[
        "Focus on code quality and best practices",
        "Suggest improvements where applicable", 
        "Be constructive and specific"
    ]
)

provider = OpenAIProvider(api_key="your-key")
response = provider.complete(
    system_message=prompt,
    user_message="Please review this Python function..."
)
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=spectra-core

# Run specific test file
pytest tests/test_openai_provider.py

# Run with verbose output
pytest -v
```

### Writing Tests

Follow the existing patterns in the `tests/` directory:

```python
import pytest
from i_core import OpenAIProvider

class TestOpenAIProvider:
    def test_initialization(self):
        provider = OpenAIProvider(api_key="test-key")
        assert provider.api_key == "test-key"
    
    def test_token_counting(self):
        provider = OpenAIProvider(api_key="test-key")
        tokens = provider.count_tokens("Hello world")
        assert tokens > 0
```

### Test Configuration

Tests use environment variables or mock objects for API keys:

```python
@pytest.fixture
def mock_provider():
    """Create a mock provider for testing."""
    return OpenAIProvider(api_key="test-key")
```

## Deployment

### Development Setup

1. **Using the deploy script:**
   ```bash
   python scripts/deploy.py
   ```

2. **Manual setup:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # or .\venv\Scripts\activate on Windows
   pip install -r requirements.txt
   pip install -e .
   ```

### Production Deployment

1. **Install from source:**
   ```bash
   git clone https://github.com/Vesryin/spectra-core.git
   cd spectra-core
   pip install .
   ```

2. **Docker deployment:**
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   COPY . .
   
   RUN pip install -r requirements.txt
   RUN pip install -e .
   
   CMD ["python", "your_app.py"]
   ```

### Environment Configuration

For production, use environment variables or secure configuration management:

```bash
export OPENAI_API_KEY="your-production-key"
export LOG_LEVEL="WARNING"
export CACHE_DIRECTORY="/var/cache/spectra"
```

## Contributing

### Development Workflow

1. **Fork and clone** the repository
2. **Create a feature branch:** `git checkout -b feature/new-feature`
3. **Make changes** following the coding standards
4. **Write tests** for new functionality
5. **Run tests:** `pytest`
6. **Update documentation** as needed
7. **Submit a pull request**

### Coding Standards

- **Type hints:** All functions should have type hints
- **Docstrings:** Use Google-style docstrings
- **Formatting:** Use Black for code formatting
- **Linting:** Code should pass flake8 checks
- **Testing:** Maintain test coverage above 80%

### Adding New Providers

To add a new AI provider:

1. **Create provider class** inheriting from `AIProvider`
2. **Implement required methods** (`complete`, `stream`, etc.)
3. **Add tests** in `tests/test_new_provider.py`
4. **Update documentation**
5. **Add to exports** in `i_core/__init__.py`

Example:
```python
from .provider import AIProvider

class NewProvider(AIProvider):
    def __init__(self, api_key: str, model: str = "default"):
        super().__init__(api_key, model)
    
    def complete(self, **kwargs) -> str:
        # Implementation here
        pass
```

### Adding New Memory Types

1. **Inherit from base classes** in `memory/`
2. **Implement storage and retrieval methods**
3. **Add comprehensive tests**
4. **Document usage patterns**

### Adding Utilities

1. **Create module** in appropriate package (`libs/`, `s_utils/`)
2. **Follow existing patterns** for configuration and caching
3. **Add to package exports**
4. **Write examples** demonstrating usage

---

For more specific questions or issues, please refer to the issue tracker or contact the development team.
