#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ModelBench-CLI - Lightweight Terminal AI Model Performance Benchmark Engine
轻量级终端AI模型性能基准测试引擎

A comprehensive CLI tool for benchmarking AI model performance across multiple providers.
Supports latency testing, throughput analysis, cost comparison, and quality evaluation.
"""

__version__ = "1.0.0"
__author__ = "ModelBench Team"
__license__ = "MIT"

from .core import ModelBench, BenchmarkConfig, ModelConfig, BenchmarkResult
from .benchmark import BenchmarkRunner
from .providers import ProviderManager
from .report import ReportGenerator
from .tui import TUIDashboard

__all__ = [
    "ModelBench",
    "BenchmarkConfig",
    "ModelConfig",
    "BenchmarkResult",
    "BenchmarkRunner", 
    "ProviderManager",
    "ReportGenerator",
    "TUIDashboard",
]
