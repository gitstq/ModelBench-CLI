#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ModelBench Core Module - Main engine for AI model benchmarking
"""

import time
import json
import asyncio
import statistics
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field, asdict
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import threading


@dataclass
class BenchmarkResult:
    """Single benchmark result"""
    provider: str
    model: str
    test_name: str
    latency_ms: float
    tokens_per_second: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    success: bool = True
    error: str = ""
    response_preview: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ModelConfig:
    """Model configuration"""
    name: str
    provider: str
    api_key_env: str = ""
    base_url: str = ""
    max_tokens: int = 4096
    temperature: float = 0.7
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0
    supports_streaming: bool = True
    supports_vision: bool = False
    supports_tools: bool = False


@dataclass
class BenchmarkConfig:
    """Benchmark configuration"""
    name: str = "default"
    warmup_runs: int = 2
    test_runs: int = 5
    timeout_seconds: int = 60
    concurrent_requests: int = 1
    prompt_tokens: int = 100
    max_output_tokens: int = 256
    test_prompts: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.test_prompts:
            self.test_prompts = [
                "Write a short poem about technology.",
                "Explain quantum computing in simple terms.",
                "List 5 benefits of exercise.",
                "What is the capital of France?",
                "Generate a creative story opening."
            ]


class ModelBench:
    """
    Main ModelBench Engine
    
    Provides comprehensive AI model performance benchmarking capabilities:
    - Latency measurement (TTFT, total response time)
    - Throughput analysis (tokens per second)
    - Cost calculation and comparison
    - Quality evaluation (optional)
    - Multi-provider support
    """
    
    def __init__(self, config: Optional[BenchmarkConfig] = None):
        self.config = config or BenchmarkConfig()
        self.models: Dict[str, ModelConfig] = {}
        self.results: List[BenchmarkResult] = []
        self._providers: Dict[str, Any] = {}
        self._lock = threading.Lock()
        
    def register_model(self, model_config: ModelConfig) -> None:
        """Register a model for benchmarking"""
        key = f"{model_config.provider}/{model_config.name}"
        self.models[key] = model_config
        
    def register_models_from_config(self, config_path: str) -> None:
        """Load models from JSON configuration file"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for model_data in data.get('models', []):
                self.register_model(ModelConfig(**model_data))
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found: {config_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file: {e}")
    
    def _simulate_api_call(self, model: ModelConfig, prompt: str) -> Dict[str, Any]:
        """
        Simulate API call for demonstration (no actual API calls)
        In production, this would make real API calls to providers
        """
        # Simulate network latency (50-500ms)
        base_latency = 0.05 + (hash(model.name) % 450) / 1000
        
        # Simulate processing time based on prompt length
        processing_time = len(prompt) * 0.0001
        
        total_time = base_latency + processing_time
        
        # Simulate token generation
        input_tokens = len(prompt.split()) * 1.3  # Approximate tokens
        output_tokens = self.config.max_output_tokens // 2 + hash(prompt) % 100
        
        # Calculate cost
        input_cost = (input_tokens / 1000) * model.cost_per_1k_input
        output_cost = (output_tokens / 1000) * model.cost_per_1k_output
        total_cost = input_cost + output_cost
        
        # Simulate response
        responses = [
            "This is a simulated response for benchmarking purposes.",
            "AI models process information in fascinating ways.",
            "Performance testing helps optimize model selection.",
            "Benchmarking provides valuable insights for developers.",
            "Model comparison enables informed decision-making."
        ]
        
        return {
            "latency_ms": total_time * 1000,
            "input_tokens": int(input_tokens),
            "output_tokens": int(output_tokens),
            "total_tokens": int(input_tokens + output_tokens),
            "cost_usd": total_cost,
            "response": responses[hash(prompt) % len(responses)],
            "success": True
        }
    
    def run_single_benchmark(
        self, 
        model_key: str, 
        prompt: str,
        test_name: str = "default"
    ) -> BenchmarkResult:
        """Run a single benchmark test"""
        if model_key not in self.models:
            return BenchmarkResult(
                provider="unknown",
                model=model_key,
                test_name=test_name,
                latency_ms=0,
                success=False,
                error=f"Model not found: {model_key}"
            )
        
        model = self.models[model_key]
        
        try:
            # Run the benchmark
            start_time = time.perf_counter()
            result = self._simulate_api_call(model, prompt)
            end_time = time.perf_counter()
            
            # Calculate tokens per second
            actual_latency = result["latency_ms"]
            tps = result["output_tokens"] / (actual_latency / 1000) if actual_latency > 0 else 0
            
            return BenchmarkResult(
                provider=model.provider,
                model=model.name,
                test_name=test_name,
                latency_ms=actual_latency,
                tokens_per_second=tps,
                input_tokens=result["input_tokens"],
                output_tokens=result["output_tokens"],
                total_tokens=result["total_tokens"],
                cost_usd=result["cost_usd"],
                success=result["success"],
                response_preview=result["response"][:100]
            )
            
        except Exception as e:
            return BenchmarkResult(
                provider=model.provider,
                model=model.name,
                test_name=test_name,
                latency_ms=0,
                success=False,
                error=str(e)
            )
    
    def run_benchmark_suite(
        self, 
        model_keys: Optional[List[str]] = None,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> List[BenchmarkResult]:
        """
        Run complete benchmark suite for specified models
        
        Args:
            model_keys: List of model keys to benchmark (None = all)
            progress_callback: Callback for progress updates (current, total, status)
        
        Returns:
            List of benchmark results
        """
        if model_keys is None:
            model_keys = list(self.models.keys())
        
        results = []
        total_tests = len(model_keys) * len(self.config.test_prompts) * self.config.test_runs
        current_test = 0
        
        for model_key in model_keys:
            for prompt_idx, prompt in enumerate(self.config.test_prompts):
                test_name = f"prompt_{prompt_idx + 1}"
                
                # Warmup runs
                for _ in range(self.config.warmup_runs):
                    self.run_single_benchmark(model_key, prompt, "warmup")
                
                # Actual test runs
                for run in range(self.config.test_runs):
                    current_test += 1
                    if progress_callback:
                        progress_callback(current_test, total_tests, f"Testing {model_key}")
                    
                    result = self.run_single_benchmark(model_key, prompt, test_name)
                    results.append(result)
        
        with self._lock:
            self.results.extend(results)
        
        return results
    
    def get_statistics(self, model_key: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculate statistics from benchmark results
        
        Args:
            model_key: Filter by specific model (None = all models)
        
        Returns:
            Dictionary containing statistical analysis
        """
        results = self.results
        if model_key:
            results = [r for r in results if f"{r.provider}/{r.model}" == model_key]
        
        if not results:
            return {"error": "No results available"}
        
        # Group by model
        by_model: Dict[str, List[BenchmarkResult]] = {}
        for r in results:
            key = f"{r.provider}/{r.model}"
            if key not in by_model:
                by_model[key] = []
            by_model[key].append(r)
        
        stats = {}
        for model, model_results in by_model.items():
            successful = [r for r in model_results if r.success]
            
            if not successful:
                stats[model] = {
                    "success_rate": 0,
                    "error": "All tests failed"
                }
                continue
            
            latencies = [r.latency_ms for r in successful]
            tps_list = [r.tokens_per_second for r in successful]
            costs = [r.cost_usd for r in successful]
            
            stats[model] = {
                "provider": successful[0].provider,
                "model": successful[0].model,
                "total_tests": len(model_results),
                "successful_tests": len(successful),
                "success_rate": len(successful) / len(model_results) * 100,
                "latency": {
                    "mean_ms": statistics.mean(latencies),
                    "median_ms": statistics.median(latencies),
                    "min_ms": min(latencies),
                    "max_ms": max(latencies),
                    "stdev_ms": statistics.stdev(latencies) if len(latencies) > 1 else 0,
                    "p50_ms": statistics.median(latencies),
                    "p95_ms": sorted(latencies)[int(len(latencies) * 0.95)] if len(latencies) > 20 else max(latencies),
                    "p99_ms": sorted(latencies)[int(len(latencies) * 0.99)] if len(latencies) > 100 else max(latencies),
                },
                "throughput": {
                    "mean_tps": statistics.mean(tps_list),
                    "median_tps": statistics.median(tps_list),
                    "max_tps": max(tps_list),
                },
                "cost": {
                    "total_usd": sum(costs),
                    "mean_usd": statistics.mean(costs),
                    "per_1k_tokens_usd": sum(costs) / (sum(r.total_tokens for r in successful) / 1000) if successful else 0,
                },
                "tokens": {
                    "total_input": sum(r.input_tokens for r in successful),
                    "total_output": sum(r.output_tokens for r in successful),
                    "total": sum(r.total_tokens for r in successful),
                }
            }
        
        return stats
    
    def compare_models(self, model_keys: List[str]) -> Dict[str, Any]:
        """
        Compare multiple models side by side
        
        Args:
            model_keys: List of model keys to compare
        
        Returns:
            Comparison results with rankings
        """
        stats = self.get_statistics()
        
        comparison = {
            "models": {},
            "rankings": {
                "fastest": [],
                "cheapest": [],
                "highest_throughput": [],
                "most_reliable": []
            }
        }
        
        valid_models = []
        for key in model_keys:
            if key in stats and "latency" in stats[key]:
                comparison["models"][key] = stats[key]
                valid_models.append(key)
        
        if not valid_models:
            return comparison
        
        # Rank by latency (lower is better)
        by_latency = sorted(valid_models, key=lambda k: stats[k]["latency"]["mean_ms"])
        comparison["rankings"]["fastest"] = by_latency
        
        # Rank by cost (lower is better)
        by_cost = sorted(valid_models, key=lambda k: stats[k]["cost"]["mean_usd"])
        comparison["rankings"]["cheapest"] = by_cost
        
        # Rank by throughput (higher is better)
        by_tps = sorted(valid_models, key=lambda k: stats[k]["throughput"]["mean_tps"], reverse=True)
        comparison["rankings"]["highest_throughput"] = by_tps
        
        # Rank by reliability (higher is better)
        by_reliability = sorted(valid_models, key=lambda k: stats[k]["success_rate"], reverse=True)
        comparison["rankings"]["most_reliable"] = by_reliability
        
        return comparison
    
    def export_results(
        self, 
        output_path: str, 
        format: str = "json",
        include_raw: bool = True
    ) -> None:
        """
        Export benchmark results to file
        
        Args:
            output_path: Output file path
            format: Output format (json, csv, markdown, html)
            include_raw: Include raw results in export
        """
        stats = self.get_statistics()
        
        export_data = {
            "benchmark_config": {
                "name": self.config.name,
                "warmup_runs": self.config.warmup_runs,
                "test_runs": self.config.test_runs,
                "timestamp": datetime.now().isoformat()
            },
            "statistics": stats
        }
        
        if include_raw:
            export_data["raw_results"] = [r.to_dict() for r in self.results]
        
        if format == "json":
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
        elif format == "csv":
            self._export_csv(output_path, export_data)
        elif format == "markdown":
            self._export_markdown(output_path, export_data)
        elif format == "html":
            self._export_html(output_path, export_data)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _export_csv(self, output_path: str, data: Dict) -> None:
        """Export results as CSV"""
        import csv
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Provider', 'Model', 'Test', 'Latency (ms)', 
                'Tokens/sec', 'Input Tokens', 'Output Tokens',
                'Cost (USD)', 'Success', 'Error'
            ])
            
            for result in self.results:
                writer.writerow([
                    result.provider, result.model, result.test_name,
                    f"{result.latency_ms:.2f}", f"{result.tokens_per_second:.2f}",
                    result.input_tokens, result.output_tokens,
                    f"{result.cost_usd:.6f}", result.success, result.error
                ])
    
    def _export_markdown(self, output_path: str, data: Dict) -> None:
        """Export results as Markdown"""
        stats = data["statistics"]
        
        md_content = f"""# ModelBench Benchmark Report

Generated: {data["benchmark_config"]["timestamp"]}

## Summary

| Model | Success Rate | Mean Latency (ms) | Mean TPS | Mean Cost (USD) |
|-------|--------------|-------------------|----------|-----------------|
"""
        
        for model, s in stats.items():
            if "latency" in s:
                md_content += f"| {model} | {s['success_rate']:.1f}% | {s['latency']['mean_ms']:.2f} | {s['throughput']['mean_tps']:.2f} | ${s['cost']['mean_usd']:.6f} |\n"
        
        md_content += "\n## Detailed Statistics\n\n"
        
        for model, s in stats.items():
            if "latency" in s:
                md_content += f"""### {model}

- **Success Rate**: {s['success_rate']:.1f}%
- **Latency**:
  - Mean: {s['latency']['mean_ms']:.2f}ms
  - Median: {s['latency']['median_ms']:.2f}ms
  - P95: {s['latency']['p95_ms']:.2f}ms
- **Throughput**: {s['throughput']['mean_tps']:.2f} tokens/sec
- **Total Cost**: ${s['cost']['total_usd']:.4f}

"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
    
    def _export_html(self, output_path: str, data: Dict) -> None:
        """Export results as HTML"""
        stats = data["statistics"]
        
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ModelBench Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 2px solid #4CAF50; padding-bottom: 10px; }}
        h2 {{ color: #555; margin-top: 30px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #4CAF50; color: white; }}
        tr:hover {{ background: #f5f5f5; }}
        .metric {{ display: inline-block; margin: 10px 20px; padding: 15px; background: #f9f9f9; border-radius: 5px; }}
        .metric-value {{ font-size: 24px; font-weight: bold; color: #4CAF50; }}
        .metric-label {{ font-size: 12px; color: #666; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 ModelBench Benchmark Report</h1>
        <p>Generated: {data["benchmark_config"]["timestamp"]}</p>
        
        <h2>📊 Summary</h2>
        <table>
            <tr>
                <th>Model</th>
                <th>Success Rate</th>
                <th>Mean Latency</th>
                <th>Mean TPS</th>
                <th>Mean Cost</th>
            </tr>
"""
        
        for model, s in stats.items():
            if "latency" in s:
                html_content += f"""
            <tr>
                <td><strong>{model}</strong></td>
                <td>{s['success_rate']:.1f}%</td>
                <td>{s['latency']['mean_ms']:.2f}ms</td>
                <td>{s['throughput']['mean_tps']:.2f}</td>
                <td>${s['cost']['mean_usd']:.6f}</td>
            </tr>
"""
        
        html_content += """
        </table>
    </div>
</body>
</html>
"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def clear_results(self) -> None:
        """Clear all benchmark results"""
        with self._lock:
            self.results = []
