# Spectra Ecosystem Integration

This document outlines how `spectra-core` integrates with the other Spectra repositories and how to set up cross-repository development.

## Repository Overview

The Spectra ecosystem consists of four interconnected repositories:

- **spectra-core** (this repository): Shared AI libraries and utilities
- **spectra-web**: Next.js 14 frontend application  
- **spectra-api**: FastAPI backend server
- **spectra-infra**: Infrastructure as Code (IaC) and deployment

## Integration Architecture

```
┌─────────────────┐    ┌─────────────────┐
│   spectra-web   │────│   spectra-api   │
│   (Next.js 14)  │    │   (FastAPI)     │
└─────────────────┘    └─────────────────┘
         │                       │
         │              ┌────────┴────────┐
         │              │                 │
         ▼              ▼                 ▼
┌─────────────────┐    ┌─────────────────┐
│  spectra-core   │    │  spectra-infra  │
│  (Python libs)  │    │  (IaC/Deploy)   │
└─────────────────┘    └─────────────────┘
```

## How spectra-core Connects

### 1. spectra-api Integration

The API server uses spectra-core as a Python dependency:

```python
# In spectra-api/requirements.txt or pyproject.toml
spectra-core @ git+https://github.com/Vesryin/spectra-core.git

# Or for local development
-e ../spectra-core
```

**Usage in API:**
```python
# spectra-api/app/services/ai_service.py
from i_core import OpenAIProvider, ClaudeProvider
from memory import ConversationMemory, VectorMemory
from models import TemplateLibrary
from libs import get_config, get_logger

class AIService:
    def __init__(self):
        config = get_config()
        self.provider = OpenAIProvider(
            api_key=config.openai.api_key,
            model=config.openai.model
        )
        self.memory = ConversationMemory()
        self.logger = get_logger("ai_service")
```

### 2. spectra-web Integration

The frontend communicates with spectra-core through the API, but can also use TypeScript utilities:

```typescript
// spectra-web/lib/types.ts
// Generated from spectra-core TypeScript utilities
export interface UserMessage {
  message: string;
  tone?: "professional" | "friendly" | "concise" | "detailed";
}
```

**Schema Validation:**
```python
# In spectra-api, generate TypeScript types
from s_utils import ts_interface_to_pydantic, generate_openapi_schema

# Export schemas for frontend consumption
schemas = generate_frontend_schemas()
```

### 3. spectra-infra Integration

Infrastructure configuration references spectra-core for deployment:

```yaml
# spectra-infra/docker/api.dockerfile
FROM python:3.11-slim

# Install spectra-core
RUN pip install git+https://github.com/Vesryin/spectra-core.git

# Environment configuration
ENV SPECTRA_CORE_CONFIG=/app/config/production.json
```

## Development Setup

### Local Development with All Repositories

1. **Clone all repositories:**
   ```bash
   mkdir spectra-workspace
   cd spectra-workspace
   
   git clone https://github.com/Vesryin/spectra-core.git
   git clone https://github.com/Vesryin/spectra-api.git
   git clone https://github.com/Vesryin/spectra-web.git
   git clone https://github.com/Vesryin/spectra-infra.git
   ```

2. **Setup spectra-core for development:**
   ```bash
   cd spectra-core
   python -m venv venv
   source venv/bin/activate  # or .\venv\Scripts\activate on Windows
   pip install -e .
   ```

3. **Setup spectra-api with local spectra-core:**
   ```bash
   cd ../spectra-api
   python -m venv venv
   source venv/bin/activate
   pip install -e ../spectra-core  # Local development link
   pip install -r requirements.txt
   ```

4. **Setup spectra-web:**
   ```bash
   cd ../spectra-web
   npm install
   # Configure API endpoint to local spectra-api
   ```

5. **Setup spectra-infra:**
   ```bash
   cd ../spectra-infra
   # Infrastructure setup depends on your chosen platform
   ```

### Configuration Synchronization

Use shared configuration files across repositories:

```bash
# spectra-workspace/.env.shared
OPENAI_API_KEY=your-key
ANTHROPIC_API_KEY=your-key
DATABASE_URL=postgresql://...
REDIS_URL=redis://...

# Each repo sources this file
# spectra-core/.env -> symlink to ../.env.shared
# spectra-api/.env -> symlink to ../.env.shared
```

## Package Distribution

### Publishing spectra-core

For production use, publish spectra-core as a proper Python package:

```bash
# Build and publish
python -m build
python -m twine upload dist/*

# Or publish to private PyPI/GitHub packages
```

### Version Management

Use semantic versioning across all repositories:

```json
// spectra-web/package.json
{
  "dependencies": {
    "@spectra/api-client": "^0.1.0"
  }
}
```

```toml
# spectra-api/pyproject.toml
[project]
dependencies = [
    "spectra-core==0.1.0"
]
```

## Cross-Repository Development Workflow

### Making Changes to spectra-core

1. **Develop in spectra-core:**
   ```bash
   cd spectra-core
   # Make changes, run tests
   pytest
   ```

2. **Test integration in spectra-api:**
   ```bash
   cd ../spectra-api
   # Since installed with -e, changes are immediately available
   python -m pytest tests/integration/
   ```

3. **Test end-to-end:**
   ```bash
   # Start API server
   cd spectra-api && uvicorn app.main:app --reload
   
   # Start web app in another terminal
   cd spectra-web && npm run dev
   
   # Test full integration
   ```

### Continuous Integration

Set up GitHub Actions to test cross-repository integration:

```yaml
# .github/workflows/integration.yml
name: Cross-Repository Integration
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test-integration:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Clone dependent repos
        run: |
          git clone https://github.com/Vesryin/spectra-api.git
          git clone https://github.com/Vesryin/spectra-web.git
      
      - name: Test API integration
        run: |
          cd spectra-api
          pip install -e ../spectra-core
          pytest tests/integration/
```

## API Contracts and Schemas

### Shared Type Definitions

Use spectra-core to generate consistent types:

```python
# spectra-core/s_utils/api_schemas.py
from typing import Dict, List, Optional
from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    provider: str = "openai"
    model: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    token_usage: Dict[str, int]
    provider: str
```

### Generate OpenAPI Specs

```python
# spectra-api/scripts/generate_schemas.py
from s_utils import generate_openapi_schema
from api.schemas import ChatRequest, ChatResponse

# Generate for frontend consumption
openapi_spec = generate_openapi_schema([ChatRequest, ChatResponse])

# Save for spectra-web to consume
with open("../spectra-web/lib/api-schema.json", "w") as f:
    json.dump(openapi_spec, f)
```

## Deployment Integration

### Docker Compose Development

```yaml
# spectra-workspace/docker-compose.dev.yml
version: '3.8'
services:
  api:
    build:
      context: ./spectra-api
      dockerfile: Dockerfile.dev
    volumes:
      - ./spectra-core:/app/spectra-core
    environment:
      - SPECTRA_CORE_DEV=true
    
  web:
    build:
      context: ./spectra-web
      dockerfile: Dockerfile.dev
    depends_on:
      - api
    
  redis:
    image: redis:7-alpine
  
  postgres:
    image: postgres:15-alpine
```

### Production Deployment

Use spectra-infra to deploy with proper spectra-core versioning:

```terraform
# spectra-infra/modules/api/main.tf
resource "kubernetes_deployment" "api" {
  spec {
    template {
      spec {
        container {
          image = "spectra-api:${var.api_version}"
          env {
            name = "SPECTRA_CORE_VERSION"
            value = var.core_version
          }
        }
      }
    }
  }
}
```

## Monitoring and Observability

Use spectra-core's logging to provide consistent monitoring:

```python
# Shared across spectra-api services
from libs import get_logger, SpectraLogger

logger = get_logger("spectra.api")

# Structured logging that can be aggregated
logger.log_api_call(
    provider="openai",
    model="gpt-4", 
    tokens_used=150,
    duration=0.5,
    success=True,
    service="chat_endpoint"
)
```

This integration approach ensures that spectra-core serves as the foundational library that powers the AI capabilities across the entire Spectra ecosystem while maintaining clean separation of concerns and enabling independent development of each component.
