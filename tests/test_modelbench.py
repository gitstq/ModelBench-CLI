#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ModelBench-CLI Unit Tests
"""

import pytest
import json
import tempfile
import os
from pathlib import Path

from modelbench import ModelBench, BenchmarkConfig, ModelConfig
from modelbench.core import BenchmarkResult
from modelbench.providers import ProviderManager
from modelbench.report import ReportGenerator, generate_comparison_chart


class TestBenchmarkConfig:
    """Test BenchmarkConfig dataclass"""
    
    def test_default_config(self):
        """Test default configuration values"""
        config = BenchmarkConfig()
        assert config.warmup_runs == 2
        assert config.test_runs == 5
        assert config.timeout_seconds == 60
        assert len(config.test_prompts) == 5
    
    def test_custom_config(self):
        """Test custom configuration"""
        config = BenchmarkConfig(
            warmup_runs=3,
            test_runs=10,
            test_prompts=["Test prompt"]
        )
        assert config.warmup_runs == 3
        assert config.test_runs == 10
        assert len(config.test_prompts) == 1


class TestModelConfig:
    """Test ModelConfig dataclass"""
    
    def test_model_config_creation(self):
        """Test creating model configuration"""
        model = ModelConfig(
            name="gpt-4o",
            provider="openai",
            cost_per_1k_input=0.0025,
            cost_per_1k_output=0.01
        )
        assert model.name == "gpt-4o"
        assert model.provider == "openai"
        assert model.supports_streaming == True
        assert model.supports_vision == False


class TestBenchmarkResult:
    """Test BenchmarkResult dataclass"""
    
    def test_result_creation(self):
        """Test creating benchmark result"""
        result = BenchmarkResult(
            provider="openai",
            model="gpt-4o",
            test_name="test1",
            latency_ms=150.5,
            tokens_per_second=50.0,
            success=True
        )
        assert result.provider == "openai"
        assert result.latency_ms == 150.5
        assert result.success == True
    
    def test_result_to_dict(self):
        """Test converting result to dictionary"""
        result = BenchmarkResult(
            provider="anthropic",
            model="claude-4-sonnet",
            test_name="test2",
            latency_ms=200.0,
            success=True
        )
        d = result.to_dict()
        assert d["provider"] == "anthropic"
        assert d["latency_ms"] == 200.0


class TestModelBench:
    """Test ModelBench engine"""
    
    def test_model_registration(self):
        """Test registering models"""
        bench = ModelBench()
        model = ModelConfig(name="test-model", provider="test")
        bench.register_model(model)
        
        assert "test/test-model" in bench.models
    
    def test_single_benchmark(self):
        """Test running single benchmark"""
        bench = ModelBench()
        model = ModelConfig(
            name="test-model",
            provider="test",
            cost_per_1k_input=0.001,
            cost_per_1k_output=0.002
        )
        bench.register_model(model)
        
        result = bench.run_single_benchmark(
            "test/test-model",
            "Test prompt",
            "test1"
        )
        
        assert result.success == True
        assert result.latency_ms > 0
    
    def test_benchmark_suite(self):
        """Test running benchmark suite"""
        config = BenchmarkConfig(test_runs=2, warmup_runs=1)
        bench = ModelBench(config)
        
        model1 = ModelConfig(name="model1", provider="test", cost_per_1k_input=0.001)
        model2 = ModelConfig(name="model2", provider="test", cost_per_1k_input=0.002)
        
        bench.register_model(model1)
        bench.register_model(model2)
        
        results = bench.run_benchmark_suite()
        
        assert len(results) > 0
        assert all(r.success for r in results)
    
    def test_statistics(self):
        """Test statistics calculation"""
        bench = ModelBench()
        model = ModelConfig(name="test", provider="test", cost_per_1k_input=0.001)
        bench.register_model(model)
        
        bench.run_benchmark_suite()
        stats = bench.get_statistics()
        
        assert "test/test" in stats
        assert "latency" in stats["test/test"]
    
    def test_export_json(self):
        """Test exporting results as JSON"""
        bench = ModelBench()
        model = ModelConfig(name="test", provider="test")
        bench.register_model(model)
        bench.run_benchmark_suite()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_path = f.name
        
        try:
            bench.export_results(output_path, format="json")
            
            with open(output_path, 'r') as f:
                data = json.load(f)
            
            assert "statistics" in data
        finally:
            os.unlink(output_path)
    
    def test_export_markdown(self):
        """Test exporting results as Markdown"""
        bench = ModelBench()
        model = ModelConfig(name="test", provider="test")
        bench.register_model(model)
        bench.run_benchmark_suite()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            output_path = f.name
        
        try:
            bench.export_results(output_path, format="markdown")
            
            with open(output_path, 'r') as f:
                content = f.read()
            
            assert "# ModelBench" in content
        finally:
            os.unlink(output_path)


class TestProviderManager:
    """Test ProviderManager"""
    
    def test_list_providers(self):
        """Test listing providers"""
        mgr = ProviderManager()
        providers = mgr.list_providers()
        
        assert "openai" in providers
        assert "anthropic" in providers
        assert "google" in providers
    
    def test_list_models(self):
        """Test listing models"""
        mgr = ProviderManager()
        models = mgr.list_models()
        
        assert len(models) > 0
        assert any("openai" in m for m in models)
    
    def test_get_model(self):
        """Test getting model configuration"""
        mgr = ProviderManager()
        model = mgr.get_model("openai/gpt-4o")
        
        assert model is not None
        assert model.name == "gpt-4o"
    
    def test_filter_by_provider(self):
        """Test filtering models by provider"""
        mgr = ProviderManager()
        openai_models = mgr.list_models("openai")
        
        assert all(m.startswith("openai/") for m in openai_models)
    
    def test_cheapest_models(self):
        """Test getting cheapest models"""
        mgr = ProviderManager()
        cheapest = mgr.get_cheapest_models(limit=3)
        
        assert len(cheapest) <= 3
        # Prices should be sorted
        prices = [c[1] for c in cheapest]
        assert prices == sorted(prices)


class TestReportGenerator:
    """Test ReportGenerator"""
    
    def test_generate_markdown(self):
        """Test generating Markdown report"""
        gen = ReportGenerator()
        stats = {
            "test/model": {
                "provider": "test",
                "model": "model",
                "total_tests": 10,
                "successful_tests": 10,
                "success_rate": 100.0,
                "latency": {
                    "mean_ms": 100.0,
                    "median_ms": 95.0,
                    "min_ms": 80.0,
                    "max_ms": 120.0,
                    "stdev_ms": 10.0,
                    "p50_ms": 95.0,
                    "p95_ms": 115.0,
                    "p99_ms": 118.0
                },
                "throughput": {
                    "mean_tps": 50.0,
                    "median_tps": 48.0,
                    "max_tps": 60.0
                },
                "cost": {
                    "total_usd": 0.01,
                    "mean_usd": 0.002,
                    "per_1k_tokens_usd": 0.001
                },
                "tokens": {
                    "total_input": 1000,
                    "total_output": 500,
                    "total": 1500
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            output_path = f.name
        
        try:
            gen.generate(stats, output_path, format="markdown")
            
            with open(output_path, 'r') as f:
                content = f.read()
            
            assert "# ModelBench" in content
            assert "test/model" in content
        finally:
            os.unlink(output_path)
    
    def test_generate_html(self):
        """Test generating HTML report"""
        gen = ReportGenerator()
        stats = {
            "test/model": {
                "provider": "test",
                "model": "model",
                "total_tests": 10,
                "successful_tests": 10,
                "success_rate": 100.0,
                "latency": {
                    "mean_ms": 100.0,
                    "median_ms": 95.0,
                    "min_ms": 80.0,
                    "max_ms": 120.0,
                    "stdev_ms": 10.0,
                    "p50_ms": 95.0,
                    "p95_ms": 115.0,
                    "p99_ms": 118.0
                },
                "throughput": {
                    "mean_tps": 50.0,
                    "median_tps": 48.0,
                    "max_tps": 60.0
                },
                "cost": {
                    "total_usd": 0.01,
                    "mean_usd": 0.002,
                    "per_1k_tokens_usd": 0.001
                },
                "tokens": {
                    "total_input": 1000,
                    "total_output": 500,
                    "total": 1500
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            output_path = f.name
        
        try:
            gen.generate(stats, output_path, format="html")
            
            with open(output_path, 'r') as f:
                content = f.read()
            
            assert "<!DOCTYPE html>" in content
            assert "ModelBench" in content
        finally:
            os.unlink(output_path)


class TestComparisonChart:
    """Test comparison chart generation"""
    
    def test_latency_chart(self):
        """Test latency comparison chart"""
        stats = {
            "model1": {
                "latency": {"mean_ms": 100.0}
            },
            "model2": {
                "latency": {"mean_ms": 200.0}
            }
        }
        
        chart = generate_comparison_chart(stats, "latency")
        
        assert "Latency Comparison" in chart
        assert "model1" in chart
        assert "model2" in chart


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
