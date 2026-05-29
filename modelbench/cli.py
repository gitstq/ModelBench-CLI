#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ModelBench-CLI - Command Line Interface Entry Point

Lightweight Terminal AI Model Performance Benchmark Engine
"""

import sys
import json
import argparse
from typing import List, Optional
from pathlib import Path

from modelbench import ModelBench, BenchmarkConfig
from modelbench.providers import ProviderManager
from modelbench.benchmark import BenchmarkRunner
from modelbench.report import ReportGenerator, generate_comparison_chart
from modelbench.tui import TUIDashboard


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="modelbench",
        description="🚀 ModelBench-CLI - Lightweight Terminal AI Model Performance Benchmark Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run benchmark on specific models
  modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet
  
  # Compare all registered models
  modelbench compare --all
  
  # Generate HTML report
  modelbench report -f html -o report.html
  
  # List available models
  modelbench list models

For more information: https://github.com/gitstq/ModelBench-CLI
        """
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Run benchmark on models")
    run_parser.add_argument(
        "-m", "--models",
        type=str,
        help="Models to benchmark (comma-separated, e.g., openai/gpt-4o,anthropic/claude-4-sonnet)"
    )
    run_parser.add_argument(
        "-p", "--provider",
        type=str,
        help="Filter models by provider"
    )
    run_parser.add_argument(
        "-r", "--runs",
        type=int,
        default=5,
        help="Number of test runs per prompt (default: 5)"
    )
    run_parser.add_argument(
        "-w", "--warmup",
        type=int,
        default=2,
        help="Number of warmup runs (default: 2)"
    )
    run_parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output file path for results"
    )
    run_parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["json", "csv", "markdown", "html"],
        default="json",
        help="Output format (default: json)"
    )
    run_parser.add_argument(
        "--parallel",
        action="store_true",
        help="Enable parallel execution"
    )
    run_parser.add_argument(
        "--config",
        type=str,
        help="Path to configuration file"
    )
    
    # Compare command
    compare_parser = subparsers.add_parser("compare", help="Compare multiple models")
    compare_parser.add_argument(
        "-m", "--models",
        type=str,
        help="Models to compare (comma-separated)"
    )
    compare_parser.add_argument(
        "--all",
        action="store_true",
        help="Compare all registered models"
    )
    compare_parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output file path"
    )
    
    # List command
    list_parser = subparsers.add_parser("list", help="List models or providers")
    list_parser.add_argument(
        "type",
        choices=["models", "providers", "capabilities"],
        help="What to list"
    )
    list_parser.add_argument(
        "-p", "--provider",
        type=str,
        help="Filter by provider (for models)"
    )
    
    # Report command
    report_parser = subparsers.add_parser("report", help="Generate reports")
    report_parser.add_argument(
        "-i", "--input",
        type=str,
        help="Input results file (JSON)"
    )
    report_parser.add_argument(
        "-o", "--output",
        type=str,
        required=True,
        help="Output file path"
    )
    report_parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["json", "csv", "markdown", "html"],
        default="markdown",
        help="Output format (default: markdown)"
    )
    
    # Config command
    config_parser = subparsers.add_parser("config", help="Manage configuration")
    config_parser.add_argument(
        "action",
        choices=["show", "set", "init"],
        help="Config action"
    )
    config_parser.add_argument(
        "key",
        nargs="?",
        help="Configuration key (e.g., openai.api_key)"
    )
    config_parser.add_argument(
        "value",
        nargs="?",
        help="Configuration value"
    )
    
    return parser


def cmd_run(args, dashboard: TUIDashboard, provider_mgr: ProviderManager) -> int:
    """Execute run command"""
    # Parse models
    if args.models:
        model_keys = [m.strip() for m in args.models.split(",")]
    elif args.provider:
        model_keys = provider_mgr.list_models(args.provider)
    else:
        model_keys = provider_mgr.list_models()[:5]  # Default: first 5 models
    
    if not model_keys:
        dashboard.show_error("No models found. Use --models or --provider to specify.")
        return 1
    
    # Create benchmark config
    config = BenchmarkConfig(
        warmup_runs=args.warmup,
        test_runs=args.runs
    )
    
    # Initialize ModelBench
    bench = ModelBench(config)
    
    # Register models
    for key in model_keys:
        model_config = provider_mgr.get_model(key)
        if model_config:
            bench.register_model(model_config)
        else:
            dashboard.add_message(f"Model not found: {key}", "warning")
    
    if not bench.models:
        dashboard.show_error("No valid models to benchmark.")
        return 1
    
    dashboard.add_message(f"Starting benchmark for {len(bench.models)} models...", "info")
    
    # Progress callback
    def progress_callback(current: int, total: int, status: str):
        dashboard.show_progress(current, total, status)
    
    # Run benchmark
    try:
        runner = BenchmarkRunner(bench)
        results = runner.run(
            model_keys=list(bench.models.keys()),
            parallel=args.parallel,
            progress_callback=progress_callback
        )
        
        # Get statistics
        stats = bench.get_statistics()
        
        # Show summary
        dashboard.show_summary(stats)
        
        # Export results
        if args.output:
            report_gen = ReportGenerator()
            report_gen.generate(stats, args.output, args.format, results)
            dashboard.add_message(f"Results saved to: {args.output}", "success")
        
        return 0
        
    except KeyboardInterrupt:
        dashboard.show_error("Benchmark cancelled by user.")
        return 130
    except Exception as e:
        dashboard.show_error(str(e))
        return 1


def cmd_compare(args, dashboard: TUIDashboard, provider_mgr: ProviderManager) -> int:
    """Execute compare command"""
    if args.all:
        model_keys = provider_mgr.list_models()
    elif args.models:
        model_keys = [m.strip() for m in args.models.split(",")]
    else:
        dashboard.show_error("Please specify models with --models or use --all")
        return 1
    
    # Run benchmark
    config = BenchmarkConfig()
    bench = ModelBench(config)
    
    for key in model_keys:
        model_config = provider_mgr.get_model(key)
        if model_config:
            bench.register_model(model_config)
    
    if len(bench.models) < 2:
        dashboard.show_error("Need at least 2 models to compare.")
        return 1
    
    dashboard.add_message(f"Comparing {len(bench.models)} models...", "info")
    
    runner = BenchmarkRunner(bench)
    results = runner.run(list(bench.models.keys()))
    
    # Get comparison
    comparison = bench.compare_models(list(bench.models.keys()))
    stats = bench.get_statistics()
    
    # Show comparison
    dashboard.show_summary(stats)
    
    # Generate comparison chart
    print("\n" + generate_comparison_chart(stats, "latency"))
    print(generate_comparison_chart(stats, "throughput"))
    print(generate_comparison_chart(stats, "cost"))
    
    return 0


def cmd_list(args, dashboard: TUIDashboard, provider_mgr: ProviderManager) -> int:
    """Execute list command"""
    if args.type == "providers":
        print("\n📋 Available Providers:\n")
        for provider in provider_mgr.list_providers():
            info = provider_mgr.get_provider(provider)
            if info:
                print(f"  • {info.name} ({provider})")
                if info.api_key_env:
                    has_key = "✓" if provider_mgr.get_api_key(provider) else "✗"
                    print(f"    API Key: {has_key} ({info.api_key_env})")
        print()
        
    elif args.type == "models":
        models = provider_mgr.list_models(args.provider)
        print(f"\n📋 Available Models{f' ({args.provider})' if args.provider else ''}:\n")
        
        for model_key in models:
            model = provider_mgr.get_model(model_key)
            if model:
                print(f"  • {model_key}")
                print(f"    Input: ${model.cost_per_1k_input:.6f}/1K tokens")
                print(f"    Output: ${model.cost_per_1k_output:.6f}/1K tokens")
                capabilities = []
                if model.supports_vision:
                    capabilities.append("vision")
                if model.supports_tools:
                    capabilities.append("tools")
                if model.supports_streaming:
                    capabilities.append("streaming")
                if capabilities:
                    print(f"    Capabilities: {', '.join(capabilities)}")
        print()
        
    elif args.type == "capabilities":
        print("\n📋 Models by Capability:\n")
        
        print("  Vision-capable models:")
        for m in provider_mgr.get_models_by_capability(vision=True):
            print(f"    • {m}")
        
        print("\n  Tool-capable models:")
        for m in provider_mgr.get_models_by_capability(tools=True):
            print(f"    • {m}")
        
        print("\n  Cheapest models:")
        for m, cost in provider_mgr.get_cheapest_models():
            print(f"    • {m}: ${cost:.6f}/1K input")
        print()
    
    return 0


def cmd_report(args, dashboard: TUIDashboard) -> int:
    """Execute report command"""
    if not args.input:
        dashboard.show_error("Please specify input file with --input")
        return 1
    
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        stats = data.get("statistics", {})
        raw_results = data.get("raw_results", [])
        
        report_gen = ReportGenerator()
        report_gen.generate(stats, args.output, args.format, raw_results)
        
        print(f"✓ Report generated: {args.output}")
        return 0
        
    except FileNotFoundError:
        dashboard.show_error(f"Input file not found: {args.input}")
        return 1
    except json.JSONDecodeError:
        dashboard.show_error(f"Invalid JSON in input file: {args.input}")
        return 1


def cmd_config(args, dashboard: TUIDashboard, provider_mgr: ProviderManager) -> int:
    """Execute config command"""
    if args.action == "show":
        config = provider_mgr.export_config()
        print(json.dumps(config, indent=2))
        
    elif args.action == "init":
        config_path = Path.home() / ".modelbench" / "config.json"
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w') as f:
            json.dump(provider_mgr.export_config(), f, indent=2)
        
        print(f"✓ Configuration initialized: {config_path}")
        
    elif args.action == "set":
        if not args.key or not args.value:
            dashboard.show_error("Usage: modelbench config set <key> <value>")
            return 1
        
        # Parse key (e.g., "openai.api_key")
        parts = args.key.split(".")
        if len(parts) == 2 and parts[1] == "api_key":
            provider_mgr.set_api_key(parts[0], args.value)
            print(f"✓ Set {args.key}")
        else:
            dashboard.show_error(f"Unknown config key: {args.key}")
            return 1
    
    return 0


def main() -> int:
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Initialize components
    dashboard = TUIDashboard()
    provider_mgr = ProviderManager()
    
    # Handle no command
    if not args.command:
        parser.print_help()
        return 0
    
    # Route to command handler
    commands = {
        "run": lambda: cmd_run(args, dashboard, provider_mgr),
        "compare": lambda: cmd_compare(args, dashboard, provider_mgr),
        "list": lambda: cmd_list(args, dashboard, provider_mgr),
        "report": lambda: cmd_report(args, dashboard),
        "config": lambda: cmd_config(args, dashboard, provider_mgr),
    }
    
    return commands.get(args.command, lambda: 1)()


if __name__ == "__main__":
    sys.exit(main())
