#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Benchmark Runner Module - Handles benchmark execution workflow
"""

import time
import threading
from typing import Dict, List, Optional, Callable, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from .core import ModelBench, BenchmarkConfig, BenchmarkResult


@dataclass
class BenchmarkTask:
    """Single benchmark task"""
    model_key: str
    prompt: str
    test_name: str
    run_index: int


class BenchmarkRunner:
    """
    Benchmark Runner - Orchestrates benchmark execution
    
    Features:
    - Parallel execution support
    - Progress tracking
    - Error handling and retry logic
    - Resource management
    """
    
    def __init__(
        self, 
        modelbench: ModelBench,
        max_workers: int = 4,
        retry_count: int = 2
    ):
        self.modelbench = modelbench
        self.max_workers = max_workers
        self.retry_count = retry_count
        self._running = False
        self._cancelled = False
        self._progress: Dict[str, Any] = {}
        
    def run(
        self,
        model_keys: Optional[List[str]] = None,
        parallel: bool = False,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
        completion_callback: Optional[Callable[[List[BenchmarkResult]], None]] = None
    ) -> List[BenchmarkResult]:
        """
        Run benchmarks for specified models
        
        Args:
            model_keys: Models to benchmark (None = all registered)
            parallel: Enable parallel execution
            progress_callback: Progress update callback
            completion_callback: Completion callback
        
        Returns:
            List of benchmark results
        """
        self._running = True
        self._cancelled = False
        
        if model_keys is None:
            model_keys = list(self.modelbench.models.keys())
        
        # Build task queue
        tasks = self._build_tasks(model_keys)
        total_tasks = len(tasks)
        completed = 0
        results = []
        
        if parallel and self.max_workers > 1:
            results = self._run_parallel(tasks, progress_callback)
        else:
            results = self._run_sequential(tasks, progress_callback)
        
        self._running = False
        
        if completion_callback:
            completion_callback(results)
        
        return results
    
    def _build_tasks(self, model_keys: List[str]) -> List[BenchmarkTask]:
        """Build list of benchmark tasks"""
        tasks = []
        config = self.modelbench.config
        
        for model_key in model_keys:
            for prompt_idx, prompt in enumerate(config.test_prompts):
                test_name = f"prompt_{prompt_idx + 1}"
                
                # Warmup tasks
                for i in range(config.warmup_runs):
                    tasks.append(BenchmarkTask(
                        model_key=model_key,
                        prompt=prompt,
                        test_name=f"warmup_{test_name}",
                        run_index=i
                    ))
                
                # Actual test tasks
                for i in range(config.test_runs):
                    tasks.append(BenchmarkTask(
                        model_key=model_key,
                        prompt=prompt,
                        test_name=test_name,
                        run_index=i
                    ))
        
        return tasks
    
    def _run_sequential(
        self,
        tasks: List[BenchmarkTask],
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> List[BenchmarkResult]:
        """Run tasks sequentially"""
        results = []
        total = len(tasks)
        
        for idx, task in enumerate(tasks):
            if self._cancelled:
                break
            
            if progress_callback:
                progress_callback(idx + 1, total, f"Testing {task.model_key}")
            
            result = self._execute_task_with_retry(task)
            results.append(result)
            
            # Only store non-warmup results
            if not task.test_name.startswith("warmup"):
                self.modelbench.results.append(result)
        
        return results
    
    def _run_parallel(
        self,
        tasks: List[BenchmarkTask],
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> List[BenchmarkResult]:
        """Run tasks in parallel"""
        results = []
        total = len(tasks)
        completed = 0
        lock = threading.Lock()
        
        def execute_task(task: BenchmarkTask) -> BenchmarkResult:
            nonlocal completed
            result = self._execute_task_with_retry(task)
            
            with lock:
                completed += 1
                if progress_callback:
                    progress_callback(completed, total, f"Testing {task.model_key}")
            
            return result
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(execute_task, task): task for task in tasks}
            
            for future in as_completed(futures):
                if self._cancelled:
                    executor.shutdown(wait=False, cancel_futures=True)
                    break
                
                result = future.result()
                results.append(result)
                
                task = futures[future]
                if not task.test_name.startswith("warmup"):
                    with lock:
                        self.modelbench.results.append(result)
        
        return results
    
    def _execute_task_with_retry(self, task: BenchmarkTask) -> BenchmarkResult:
        """Execute a task with retry logic"""
        last_error = None
        
        for attempt in range(self.retry_count + 1):
            try:
                result = self.modelbench.run_single_benchmark(
                    task.model_key,
                    task.prompt,
                    task.test_name
                )
                
                if result.success:
                    return result
                
                last_error = result.error
                
            except Exception as e:
                last_error = str(e)
        
        # Return failed result
        return BenchmarkResult(
            provider=self.modelbench.models.get(task.model_key, type('obj', (), {'provider': 'unknown'})()).provider,
            model=task.model_key,
            test_name=task.test_name,
            latency_ms=0,
            success=False,
            error=f"Failed after {self.retry_count + 1} attempts: {last_error}"
        )
    
    def cancel(self) -> None:
        """Cancel running benchmark"""
        self._cancelled = True
    
    @property
    def is_running(self) -> bool:
        """Check if benchmark is running"""
        return self._running
    
    @property
    def progress(self) -> Dict[str, Any]:
        """Get current progress"""
        return self._progress.copy()


class StressTestRunner(BenchmarkRunner):
    """
    Stress Test Runner - For load testing AI models
    
    Additional features:
    - Sustained load testing
    - Ramp-up/ramp-down scenarios
    - Resource monitoring
    """
    
    def __init__(
        self,
        modelbench: ModelBench,
        max_workers: int = 10,
        retry_count: int = 2
    ):
        super().__init__(modelbench, max_workers, retry_count)
        self._requests_per_second: float = 0.0
        self._start_time: float = 0.0
    
    def run_stress_test(
        self,
        model_keys: List[str],
        duration_seconds: int = 60,
        target_rps: float = 10.0,
        ramp_up_seconds: int = 10,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Run stress test with sustained load
        
        Args:
            model_keys: Models to test
            duration_seconds: Total test duration
            target_rps: Target requests per second
            ramp_up_seconds: Ramp-up period
            progress_callback: Progress callback
        
        Returns:
            Stress test results
        """
        self._running = True
        self._cancelled = False
        self._start_time = time.time()
        
        results = []
        requests_sent = 0
        test_prompts = self.modelbench.config.test_prompts
        
        end_time = time.time() + duration_seconds
        
        while time.time() < end_time and not self._cancelled:
            elapsed = time.time() - self._start_time
            
            # Calculate current RPS (with ramp-up)
            if elapsed < ramp_up_seconds:
                current_rps = target_rps * (elapsed / ramp_up_seconds)
            else:
                current_rps = target_rps
            
            # Calculate delay between requests
            if current_rps > 0:
                delay = 1.0 / current_rps
            else:
                delay = 0.1
            
            # Send request
            for model_key in model_keys:
                prompt = test_prompts[requests_sent % len(test_prompts)]
                result = self.modelbench.run_single_benchmark(
                    model_key, prompt, "stress_test"
                )
                results.append(result)
                requests_sent += 1
                
                if progress_callback:
                    progress = int((time.time() - self._start_time) / duration_seconds * 100)
                    progress_callback(progress, 100, f"Stress testing {model_key}")
            
            time.sleep(delay)
        
        self._running = False
        
        # Calculate stress test metrics
        successful = [r for r in results if r.success]
        
        return {
            "total_requests": len(results),
            "successful_requests": len(successful),
            "success_rate": len(successful) / len(results) * 100 if results else 0,
            "actual_rps": len(results) / duration_seconds,
            "target_rps": target_rps,
            "duration_seconds": duration_seconds,
            "results": results
        }
