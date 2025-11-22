"""
Setup script for the Poker AI Bot framework.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="poker-ai-bot",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Modular poker AI bot framework with ML support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/poker-ai-bot",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Games/Entertainment",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "ml": ["torch>=2.0.0", "torchvision>=0.15.0"],
        "dev": ["pytest>=7.0", "black>=22.0", "flake8>=4.0"],
    },
    entry_points={
        "console_scripts": [
            "poker-bot=poker_ai.main:example_simulation",
            "train-poker-bot=train_ml_agent:main",
        ],
    },
)
