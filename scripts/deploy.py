"""
Deployment and Setup Script for Spectra Core

This script helps set up the Spectra Core project for development
or production use.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from typing import List, Optional


def run_command(command: List[str], cwd: Optional[Path] = None) -> bool:
    """Run a command and return success status."""
    try:
        result = subprocess.run(
            command, 
            cwd=cwd, 
            check=True, 
            capture_output=True, 
            text=True
        )
        print(f"✓ {' '.join(command)}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {' '.join(command)}")
        print(f"  Error: {e.stderr}")
        return False


def check_python_version() -> bool:
    """Check if Python version is 3.11 or higher."""
    if sys.version_info < (3, 11):
        print(f"✗ Python 3.11+ required. Current version: {sys.version}")
        return False
    
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True


def create_virtual_environment(project_dir: Path) -> bool:
    """Create a virtual environment."""
    venv_path = project_dir / "venv"
    
    if venv_path.exists():
        print("✓ Virtual environment already exists")
        return True
    
    print("Creating virtual environment...")
    return run_command([sys.executable, "-m", "venv", "venv"], cwd=project_dir)


def get_pip_command(project_dir: Path) -> List[str]:
    """Get the appropriate pip command for the platform."""
    if os.name == 'nt':  # Windows
        return [str(project_dir / "venv" / "Scripts" / "pip.exe")]
    else:  # Unix-like
        return [str(project_dir / "venv" / "bin" / "pip")]


def install_dependencies(project_dir: Path) -> bool:
    """Install project dependencies."""
    pip_cmd = get_pip_command(project_dir)
    
    print("Installing dependencies...")
    
    # Upgrade pip first
    if not run_command(pip_cmd + ["install", "--upgrade", "pip"], cwd=project_dir):
        return False
    
    # Install requirements
    requirements_file = project_dir / "requirements.txt"
    if requirements_file.exists():
        if not run_command(pip_cmd + ["install", "-r", "requirements.txt"], cwd=project_dir):
            return False
    else:
        print("⚠ No requirements.txt found, installing basic dependencies...")
        basic_deps = [
            "openai",
            "anthropic", 
            "tiktoken",
            "numpy",
            "scikit-learn",
            "jinja2",
            "pydantic",
            "python-dotenv",
            "pytest",
            "pytest-cov"
        ]
        if not run_command(pip_cmd + ["install"] + basic_deps, cwd=project_dir):
            return False
    
    # Install in development mode
    return run_command(pip_cmd + ["install", "-e", "."], cwd=project_dir)


def create_env_file(project_dir: Path) -> bool:
    """Create a .env file template."""
    env_file = project_dir / ".env"
    
    if env_file.exists():
        print("✓ .env file already exists")
        return True
    
    env_template = """# Spectra Core Environment Variables
# Copy this file to .env and fill in your API keys

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_TEMPERATURE=0.7

# Anthropic Configuration  
ANTHROPIC_API_KEY=your-anthropic-api-key-here
CLAUDE_MODEL=claude-instant-1
CLAUDE_TEMPERATURE=0.7

# Memory Configuration
MAX_CONVERSATION_LENGTH=100
SIMILARITY_THRESHOLD=0.7

# Logging Configuration
LOG_LEVEL=INFO
# LOG_FILE=spectra.log

# Cache Configuration
CACHE_DIRECTORY=.spectra_cache
"""
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_template)
        print("✓ Created .env template file")
        return True
    except Exception as e:
        print(f"✗ Failed to create .env file: {e}")
        return False


def create_directories(project_dir: Path) -> bool:
    """Create necessary directories."""
    directories = [
        "models/templates",
        "logs",
        ".spectra_cache",
        "examples",
        "tests"
    ]
    
    for dir_path in directories:
        full_path = project_dir / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
    
    print("✓ Created project directories")
    return True


def run_tests(project_dir: Path) -> bool:
    """Run the test suite."""
    pip_cmd = get_pip_command(project_dir)
    python_cmd = pip_cmd[0].replace("pip", "python").replace("pip.exe", "python.exe")
    
    print("Running tests...")
    return run_command([python_cmd, "-m", "pytest", "-v"], cwd=project_dir)


def create_setup_py(project_dir: Path) -> bool:
    """Create setup.py file."""
    setup_file = project_dir / "setup.py"
    
    if setup_file.exists():
        print("✓ setup.py already exists")
        return True
    
    setup_content = '''"""
Setup script for Spectra Core.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="spectra-core",
    version="0.1.0",
    author="Vesryin",
    description="Shared libraries for Spectra AI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Vesryin/spectra-core",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: Other/Proprietary License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.11",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "flake8>=6.0",
            "mypy>=1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "spectra-setup=scripts.deploy:main",
        ],
    },
)
'''
    
    try:
        with open(setup_file, 'w') as f:
            f.write(setup_content)
        print("✓ Created setup.py")
        return True
    except Exception as e:
        print(f"✗ Failed to create setup.py: {e}")
        return False


def main():
    """Main deployment function."""
    print("Spectra Core Deployment Script")
    print("=" * 50)
    
    # Get project directory
    project_dir = Path(__file__).parent
    print(f"Project directory: {project_dir}")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    if not create_directories(project_dir):
        print("✗ Failed to create directories")
        sys.exit(1)
    
    # Create setup.py
    if not create_setup_py(project_dir):
        print("✗ Failed to create setup.py")
        sys.exit(1)
    
    # Create virtual environment
    if not create_virtual_environment(project_dir):
        print("✗ Failed to create virtual environment")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies(project_dir):
        print("✗ Failed to install dependencies")
        sys.exit(1)
    
    # Create .env file
    if not create_env_file(project_dir):
        print("✗ Failed to create .env file")
        sys.exit(1)
    
    # Run tests
    print("\n" + "=" * 50)
    print("Running tests...")
    test_success = run_tests(project_dir)
    
    print("\n" + "=" * 50)
    print("Deployment Summary")
    print("=" * 50)
    
    if test_success:
        print("✓ All tests passed!")
    else:
        print("⚠ Some tests failed - check the output above")
    
    print("\nNext steps:")
    print("1. Edit .env file with your API keys")
    print("2. Activate virtual environment:")
    
    if os.name == 'nt':  # Windows
        print(f"   .\\venv\\Scripts\\activate")
    else:  # Unix-like
        print(f"   source venv/bin/activate")
    
    print("3. Run examples:")
    print("   python examples/complete_chatbot.py")
    print("   python examples/config_utilities.py")
    
    print("\nDeployment completed!")


if __name__ == "__main__":
    main()
'''

Create deployment script and supporting files:
'''

def create_gitignore(project_dir: Path) -> bool:
    """Create .gitignore file."""
    gitignore_file = project_dir / ".gitignore"
    
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
*.log
logs/

# Environment variables
.env
.env.local
.env.*.local

# Cache
.spectra_cache/
*.cache

# Tests
.pytest_cache/
.coverage
htmlcov/

# OS
.DS_Store
Thumbs.db

# Jupyter Notebooks
.ipynb_checkpoints

# Configuration files with secrets
spectra.config.json
*_config.json

# Temporary files
*.tmp
*.temp
"""
    
    try:
        with open(gitignore_file, 'w') as f:
            f.write(gitignore_content)
        print("✓ Created .gitignore")
        return True
    except Exception as e:
        print(f"✗ Failed to create .gitignore: {e}")
        return False
