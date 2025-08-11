---
applyTo: '**'
---
Provide project context and coding guidelines that AI should follow when generating code, answering questions, or reviewing changes.# Spectra-Core Setup and Workflow Instructions

## 1. Environment Setup

- **Install Python:**  
  Python 3.11+ recommended. Download from [python.org](https://python.org).

- **Clone the repo:**  
  ```bash
  git clone <your-github-url>/spectra-core.git
  cd spectra-core
Create and activate a virtual environment:

bash
Copy
Edit
python -m venv venv
source venv/bin/activate   # macOS/Linux  
.\venv\Scripts\activate    # Windows
Install dependencies:

bash
Copy
Edit
pip install -r requirements.txt
2. VS Code Setup
Open the spectra-core folder only for focused development.

Enable Python and GitHub Copilot extensions.

Use Copilot Chat, injecting prompt.md as the system prompt to guide AI behavior.

Set the Python interpreter to the virtual environment.

3. Coding Standards & Best Practices
Write modular, reusable AI utilities and libraries.

Use clear, descriptive docstrings for functions and classes.

Write unit tests with pytest for all core functionality.

Maintain strict typing and validation where possible.

4. Daily AI-Driven Workflow
Review the Strategist AI’s daily plans for core package development.

Collaborate with Engineer AI to implement, test, and document features.

Conduct thorough code reviews and update documentation continuously.

Response Preferences
Include relevant code examples.

Explain code with metaphors where helpful.

Encourage modular component design.

Suggest accessibility improvements.

Highlight performance considerations.

Avoid overly verbose explanations.

Critical Guidelines
Up-to-date Information
NEVER use outdated training data for any decisions or recommendations.

ALWAYS base solutions on the current project state as observed in the workspace.

All suggestions must be compatible with the latest version of Next.js 14 and its features.

Dynamically adapt to the evolving codebase rather than relying on pre-existing knowledge.

When uncertain about implementation details, examine the existing code patterns.

Strictly adhere to what is explicitly stated in the project documentation and code.