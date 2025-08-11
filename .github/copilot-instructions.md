# Spectra-Core AI Collaboration Guide

This guide provides essential context for AI coding agents working in the Spectra-Core repository, the foundation of Spectra's shared AI packages and utilities.

## Project Architecture

Spectra-Core is organized into modular components:
- `i_core/` - Core AI provider interfaces and implementations
  - `provider.py` - Base interfaces for AI providers
  - `openai_provider.py` - OpenAI implementation
- `models/` - AI model interfaces and prompt templates  
  - `prompt_templates.py` - Template management for AI interactions
- `memory/` - Memory management and context utilities
  - `conversation.py` - Conversation history management
- `libs/` - Core AI utilities and helpers
  - `assistant.py` - Example AI assistant implementation
- `s_utils/` - TypeScript utilities
  - `typescript.py` - Utilities for TypeScript conversion
- `tests/` - Unit and integration tests
  - `test_openai_provider.py` - Tests for OpenAI provider

## Development Environment

- **Python Version**: 3.11+ required
- **Environment Setup**:
  ```bash
  python -m venv venv
  ./venv/Scripts/activate  # Windows
  source venv/bin/activate # macOS/Linux
  pip install -r requirements.txt
  ```
- **VS Code Configuration**: Open spectra-core folder only and set Python interpreter to virtual environment

## Workflows & Conventions

### Development Workflow
1. Review Strategist AI's daily plans for priorities
2. Collaborate with Engineer AI for implementation
3. Run tests continuously to validate functionality
4. Update documentation alongside code changes

### Coding Standards
- Write modular, reusable AI utilities with clear interfaces
- Include comprehensive docstrings for all functions and classes
- Maintain strict typing and validation throughout
- Follow test-driven development with pytest for all core features

## Integration Points

- AI components must adhere to established interfaces
- Reference existing modules for consistent patterns
- Cross-component communication follows strict data protocols

## Critical Guidelines

- **ALWAYS** base solutions on the current codebase state
- Dynamic adaptation to evolving code patterns is essential
- Next.js 14 compatibility is required where applicable
- Examine existing code for implementation patterns when uncertain
- Strict adherence to documented approaches

## Response Preferences

- Include relevant code examples
- Explain code with metaphors where helpful
- Encourage modular component design
- Suggest accessibility improvements
- Highlight performance considerations
- Avoid overly verbose explanations

## Critical Guidelines

### Up-to-date Information
- **NEVER** use outdated training data for any decisions or recommendations
- **ALWAYS** base solutions on the current project state as observed in the workspace
- All suggestions must be compatible with the latest version of Next.js 14 and its features
- Dynamically adapt to the evolving codebase rather than relying on pre-existing knowledge
- When uncertain about implementation details, examine the existing code patterns
- Strictly adhere to what is explicitly stated in the project documentation and code
