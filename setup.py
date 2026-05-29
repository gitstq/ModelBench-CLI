#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ModelBench-CLI Setup Configuration
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="modelbench-cli",
    version="1.0.0",
    author="ModelBench Team",
    author_email="modelbench@example.com",
    description="🚀 Lightweight Terminal AI Model Performance Benchmark Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/ModelBench-CLI",
    license="MIT",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Testing",
        "Topic :: System :: Benchmark",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        # No external dependencies - pure Python standard library
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "isort>=5.12.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "modelbench=modelbench.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="ai benchmark llm openai anthropic google performance testing cli terminal",
    project_urls={
        "Bug Tracker": "https://github.com/gitstq/ModelBench-CLI/issues",
        "Documentation": "https://github.com/gitstq/ModelBench-CLI#readme",
        "Source Code": "https://github.com/gitstq/ModelBench-CLI",
    },
)
