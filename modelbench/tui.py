#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TUI Dashboard Module - Terminal User Interface for ModelBench
"""

import sys
import time
import threading
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime


@dataclass
class DashboardConfig:
    """Dashboard configuration"""
    refresh_rate: float = 0.1  # seconds
    show_progress: bool = True
    show_stats: bool = True
    color_output: bool = True
    unicode_borders: bool = True


class Colors:
    """ANSI color codes"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # Foreground colors
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    
    # Background colors
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"


class TUIDashboard:
    """
    Terminal User Interface Dashboard
    
    Features:
    - Real-time progress display
    - Live statistics updates
    - ASCII charts
    - Color-coded output
    - Responsive layout
    """
    
    def __init__(self, config: Optional[DashboardConfig] = None):
        self.config = config or DashboardConfig()
        self._running = False
        self._lock = threading.Lock()
        self._progress: Dict[str, Any] = {}
        self._stats: Dict[str, Any] = {}
        self._messages: List[str] = []
        
    def _supports_color(self) -> bool:
        """Check if terminal supports color"""
        if not self.config.color_output:
            return False
        return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()
    
    def _color(self, text: str, color: str) -> str:
        """Apply color to text if supported"""
        if self._supports_color():
            return f"{color}{text}{Colors.RESET}"
        return text
    
    def _clear_screen(self) -> None:
        """Clear terminal screen"""
        print("\033[2J\033[H", end="")
    
    def _move_cursor(self, row: int, col: int) -> None:
        """Move cursor to position"""
        print(f"\033[{row};{col}H", end="")
    
    def _draw_box(
        self,
        title: str,
        content: List[str],
        width: int = 60
    ) -> List[str]:
        """Draw a box with title and content"""
        if self.config.unicode_borders:
            tl, tr, bl, br = "┌", "┐", "└", "┘"
            h, v = "─", "│"
        else:
            tl, tr, bl, br = "+", "+", "+", "+"
            h, v = "-", "|"
        
        lines = []
        
        # Top border with title
        title_display = f" {title} "
        title_padding = (width - len(title_display) - 2) // 2
        top = f"{tl}{h * title_padding}{self._color(title_display, Colors.CYAN)}{h * (width - len(title_display) - title_padding - 2)}{tr}"
        lines.append(top)
        
        # Content lines
        for line in content:
            padded_line = line[:width - 4].ljust(width - 4)
            lines.append(f"{v} {padded_line} {v}")
        
        # Bottom border
        lines.append(f"{bl}{h * (width - 2)}{br}")
        
        return lines
    
    def _draw_progress_bar(
        self,
        current: int,
        total: int,
        width: int = 40,
        label: str = ""
    ) -> str:
        """Draw a progress bar"""
        if total == 0:
            percentage = 0
        else:
            percentage = current / total
        
        filled = int(width * percentage)
        empty = width - filled
        
        if self.config.unicode_borders:
            bar = "█" * filled + "░" * empty
        else:
            bar = "#" * filled + "-" * empty
        
        percentage_str = f"{percentage * 100:.1f}%"
        
        if label:
            return f"{label:<20} [{bar}] {current}/{total} ({percentage_str})"
        return f"[{bar}] {current}/{total} ({percentage_str})"
    
    def _draw_sparkline(
        self,
        values: List[float],
        width: int = 20
    ) -> str:
        """Draw a sparkline chart"""
        if not values:
            return " " * width
        
        # Sparkline characters
        chars = " ▁▂▃▄▅▆▇█"
        
        # Normalize values
        min_val = min(values)
        max_val = max(values)
        range_val = max_val - min_val if max_val != min_val else 1
        
        # Sample values if too many
        if len(values) > width:
            step = len(values) / width
            sampled = []
            for i in range(width):
                idx = int(i * step)
                sampled.append(values[idx])
            values = sampled
        
        # Convert to sparkline
        sparkline = ""
        for v in values:
            normalized = (v - min_val) / range_val
            char_idx = int(normalized * (len(chars) - 1))
            sparkline += chars[char_idx]
        
        return sparkline.ljust(width)
    
    def show_header(self) -> None:
        """Display dashboard header"""
        header = """
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║   ███╗   ███╗███████╗ ██████╗ ██████╗ ██████╗ ███████╗                   ║
║   ████╗ ████║██╔════╝██╔════╝██╔═══██╗██╔══██╗██╔════╝                   ║
║   ██╔████╔██║█████╗  ██║     ██║   ██║██║  ██║█████╗                     ║
║   ██║╚██╔╝██║██╔══╝  ██║     ██║   ██║██║  ██║██╔══╝                     ║
║   ██║ ╚═╝ ██║███████╗╚██████╗╚██████╔╝██████╔╝███████╗                   ║
║   ╚═╝     ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝                   ║
║                                                                           ║
║           Lightweight Terminal AI Model Performance Benchmark Engine      ║
║                          Version 1.0.0 | MIT License                      ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""
        print(self._color(header, Colors.CYAN))
    
    def show_progress(
        self,
        current: int,
        total: int,
        status: str = "",
        model: str = ""
    ) -> None:
        """Display progress bar"""
        self._progress = {
            "current": current,
            "total": total,
            "status": status,
            "model": model
        }
        self._render()
    
    def update_stats(self, stats: Dict[str, Any]) -> None:
        """Update statistics display"""
        self._stats = stats
        self._render()
    
    def add_message(self, message: str, level: str = "info") -> None:
        """Add a message to the log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        color_map = {
            "info": Colors.BLUE,
            "success": Colors.GREEN,
            "warning": Colors.YELLOW,
            "error": Colors.RED
        }
        
        color = color_map.get(level, Colors.WHITE)
        self._messages.append(self._color(f"[{timestamp}] {message}", color))
        
        # Keep only last 10 messages
        if len(self._messages) > 10:
            self._messages = self._messages[-10:]
        
        self._render()
    
    def _render(self) -> None:
        """Render the dashboard"""
        self._clear_screen()
        self.show_header()
        
        # Progress section
        if self._progress:
            progress_content = [
                self._draw_progress_bar(
                    self._progress.get("current", 0),
                    self._progress.get("total", 100),
                    label=self._progress.get("model", "")
                ),
                f"Status: {self._progress.get('status', 'Running...')}"
            ]
            
            for line in self._draw_box("Progress", progress_content):
                print(line)
        
        print()
        
        # Statistics section
        if self._stats:
            stats_content = []
            
            for model_key, s in list(self._stats.items())[:5]:  # Show top 5 models
                if "latency" not in s:
                    continue
                
                success_color = Colors.GREEN if s['success_rate'] >= 95 else Colors.YELLOW if s['success_rate'] >= 80 else Colors.RED
                
                latency_str = f"{s['latency']['mean_ms']:.1f}ms"
                tps_str = f"{s['throughput']['mean_tps']:.1f} tps"
                success_str = f"{s['success_rate']:.0f}%"
                
                stats_content.append(
                    f"{model_key[:25]:<26} │ "
                    f"{self._color(latency_str, Colors.CYAN):<12} │ "
                    f"{self._color(tps_str, Colors.GREEN):<12} │ "
                    f"{self._color(success_str, success_color)}"
                )
            
            if stats_content:
                stats_content.insert(0, f"{'Model':<26} │ {'Latency':<12} │ {'Throughput':<12} │ {'Success'}")
                stats_content.insert(1, "─" * 70)
                
                for line in self._draw_box("Statistics", stats_content, width=75):
                    print(line)
        
        print()
        
        # Messages section
        if self._messages:
            for line in self._draw_box("Log", self._messages[-5:], width=75):
                print(line)
        
        print()
        print(self._color("Press Ctrl+C to stop", Colors.DIM))
    
    def show_summary(self, stats: Dict[str, Any]) -> None:
        """Display final summary"""
        self._clear_screen()
        self.show_header()
        
        print(self._color("\n📊 Benchmark Results Summary\n", Colors.BOLD + Colors.CYAN))
        
        # Summary table
        print(f"{'Model':<30} {'Latency':<15} {'Throughput':<15} {'Cost':<12} {'Success'}")
        print("─" * 90)
        
        for model_key, s in stats.items():
            if "latency" not in s:
                continue
            
            success_color = Colors.GREEN if s['success_rate'] >= 95 else Colors.YELLOW if s['success_rate'] >= 80 else Colors.RED
            
            latency_str = f"{s['latency']['mean_ms']:.1f}ms"
            tps_str = f"{s['throughput']['mean_tps']:.1f} tps"
            success_str = f"{s['success_rate']:.0f}%"
            
            print(
                f"{model_key[:30]:<30} "
                f"{self._color(latency_str, Colors.CYAN):<15} "
                f"{self._color(tps_str, Colors.GREEN):<15} "
                f"${s['cost']['total_usd']:.4f}     "
                f"{self._color(success_str, success_color)}"
            )
        
        print()
        
        # Rankings
        valid_stats = [(k, v) for k, v in stats.items() if "latency" in v]
        
        if len(valid_stats) > 1:
            print(self._color("🏆 Rankings\n", Colors.BOLD + Colors.YELLOW))
            
            # Fastest
            by_latency = sorted(valid_stats, key=lambda x: x[1]['latency']['mean_ms'])
            print(f"{'🚀 Fastest:':<15} {self._color(by_latency[0][0], Colors.GREEN)} ({by_latency[0][1]['latency']['mean_ms']:.1f}ms)")
            
            # Cheapest
            by_cost = sorted(valid_stats, key=lambda x: x[1]['cost']['total_usd'])
            print(f"{'💰 Cheapest:':<15} {self._color(by_cost[0][0], Colors.GREEN)} (${by_cost[0][1]['cost']['total_usd']:.4f})")
            
            # Highest throughput
            by_tps = sorted(valid_stats, key=lambda x: x[1]['throughput']['mean_tps'], reverse=True)
            print(f"{'⚡ Fastest TPS:':<15} {self._color(by_tps[0][0], Colors.GREEN)} ({by_tps[0][1]['throughput']['mean_tps']:.1f} tps)")
        
        print()
        print(self._color("─" * 90, Colors.DIM))
        print(self._color("Benchmark completed successfully!", Colors.GREEN + Colors.BOLD))
    
    def show_error(self, error: str) -> None:
        """Display error message"""
        print(self._color(f"\n❌ Error: {error}\n", Colors.RED + Colors.BOLD))
    
    def show_help(self) -> None:
        """Display help information"""
        self._clear_screen()
        self.show_header()
        
        help_text = """
Usage: modelbench [OPTIONS] COMMAND [ARGS]

Commands:
  run        Run benchmark on specified models
  compare    Compare multiple models side by side
  list       List available models and providers
  config     Manage configuration
  report     Generate reports from results

Options:
  -m, --models TEXT       Models to benchmark (comma-separated)
  -p, --provider TEXT     Filter by provider
  -o, --output PATH       Output file path
  -f, --format TEXT       Output format (json, csv, markdown, html)
  -r, --runs INTEGER      Number of test runs per prompt
  -w, --warmup INTEGER    Number of warmup runs
  --parallel              Enable parallel execution
  --no-color              Disable colored output
  -h, --help              Show this help message

Examples:
  # Run benchmark on specific models
  modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet
  
  # Compare all registered models
  modelbench compare --all
  
  # Generate HTML report
  modelbench report -f html -o report.html
  
  # List available models
  modelbench list models
  modelbench list providers

Configuration:
  API keys are read from environment variables:
  - OPENAI_API_KEY
  - ANTHROPIC_API_KEY
  - GOOGLE_API_KEY
  
  Or set via config:
  modelbench config set openai.api_key YOUR_KEY

For more information, visit: https://github.com/gitstq/ModelBench-CLI
"""
        print(help_text)


class InteractiveDashboard(TUIDashboard):
    """
    Interactive Dashboard with keyboard controls
    """
    
    def __init__(self, config: Optional[DashboardConfig] = None):
        super().__init__(config)
        self._input_thread: Optional[threading.Thread] = None
        self._callbacks: Dict[str, Callable] = {}
    
    def register_callback(self, key: str, callback: Callable) -> None:
        """Register a callback for a key press"""
        self._callbacks[key.lower()] = callback
    
    def start_input_handler(self) -> None:
        """Start background input handler"""
        self._running = True
        self._input_thread = threading.Thread(target=self._handle_input, daemon=True)
        self._input_thread.start()
    
    def stop_input_handler(self) -> None:
        """Stop input handler"""
        self._running = False
    
    def _handle_input(self) -> None:
        """Handle keyboard input in background"""
        try:
            import tty
            import termios
            
            old_settings = termios.tcgetattr(sys.stdin)
            try:
                tty.setcbreak(sys.stdin.fileno())
                
                while self._running:
                    char = sys.stdin.read(1)
                    if char.lower() in self._callbacks:
                        self._callbacks[char.lower()]()
                    elif char == '\x03':  # Ctrl+C
                        self._running = False
                        break
            finally:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        except Exception:
            pass  # Fallback for non-Unix systems
