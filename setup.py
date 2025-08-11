"""
Setup script for Spectra Core.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
try:
    long_description = (this_directory / "README.md").read_text(encoding="utf-8")
except FileNotFoundError:
    long_description = "Shared AI libraries for the Spectra ecosystem"

# Define requirements
requirements = [
    "python-dotenv>=1.0.0",
    "pydantic>=2.4.0", 
    "openai>=1.1.0",
    "anthropic>=0.7.0",
    "tiktoken>=0.5.0",
    "numpy>=1.24.3",
    "scikit-learn>=1.3.0",
    "jinja2>=3.1.0",
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
]

setup(
    name="spectra-core",
    version="0.1.0",
    author="Vesryin", 
    description="Shared AI libraries for the Spectra ecosystem",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Vesryin/spectra-core",
    project_urls={
        "Bug Reports": "https://github.com/Vesryin/spectra-core/issues",
        "Source": "https://github.com/Vesryin/spectra-core",
        "Documentation": "https://github.com/Vesryin/spectra-core/blob/main/DEVELOPER_GUIDE.md",
        "Ecosystem": "https://github.com/Vesryin/spectra-core/blob/main/ECOSYSTEM_INTEGRATION.md",
    },
    packages=find_packages(exclude=["tests*", "examples*", "scripts*"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers", 
        "License :: Other/Proprietary License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.11",
    install_requires=requirements,
    extras_require={
        "dev": [
            "black>=23.0",
            "flake8>=6.0", 
            "mypy>=1.0",
            "pre-commit>=3.0",
        ],
        "huggingface": [
            "transformers>=4.35.0",
            "huggingface-hub>=0.20.0",
            "accelerate>=0.25.0",
            "torch>=2.1.0",
            "safetensors>=0.4.0"
        ],
        "local": [
            "transformers>=4.35.0",
            "torch>=2.1.0",
            "accelerate>=0.25.0",
            "safetensors>=0.4.0",
            "sentencepiece>=0.1.99",
            "protobuf>=3.19.0"
        ],
        "api": [
            "fastapi>=0.104.0",
            "uvicorn>=0.24.0",
        ],
        "web": [
            # Dependencies for web integration utilities
        ],
    },
    entry_points={
        "console_scripts": [
            "spectra-setup=scripts.deploy:main",
            "spectra-config=libs.config:main",
            "spectra-validate=libs.ecosystem_validator:main",
            "spectra-test=test_integration:main",
        ],
    },
    include_package_data=True,
    package_data={
        "models": ["templates/*.prompt"],
        "": ["*.md", "*.txt"],
    },
)
