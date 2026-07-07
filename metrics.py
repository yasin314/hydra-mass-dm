"""Lightning-fast metrics and monitoring."""

import time
from collections import defaultdict
from datetime import datetime
from typing import Dict


class Metrics:
    """Metrics data structure."""
    
    def __init__(self, command_name: str) -> None:
        self.command_name = command_name
        self.success_count = 0
        self.fail_count = 0
        self.total_time = 0.0
        self.start_time = datetime.now()

    @property
    def avg_time(self) -> float:
        """Average time per operation."""
        total = self.success_count + self.fail_count
        return self.total_time / max(total, 1)

    @property
    def throughput(self) -> float:
        """Operations per second."""
        return self.success_count / max(self.total_time, 0.01)


class MetricsCollector:
    """Collect and aggregate metrics."""

    def __init__(self) -> None:
        self.metrics: Dict[str, Metrics] = defaultdict(lambda: Metrics(command_name=""))

    def record(
        self,
        command: str,
        success: int = 0,
        failed: int = 0,
        elapsed: float = 0.0,
    ) -> None:
        """Record command metrics."""
        m = self.metrics[command]
        m.command_name = command
        m.success_count += success
        m.fail_count += failed
        m.total_time += elapsed

    def get_stats(self, command: str) -> dict:
        """Get command statistics."""
        m = self.metrics[command]
        return {
            "command": command,
            "success": m.success_count,
            "failed": m.fail_count,
            "avg_time": f"{m.avg_time:.3f}s",
            "throughput": f"{m.throughput:.1f} ops/s",
            "total_time": f"{m.total_time:.2f}s",
        }

    def get_all_stats(self) -> dict:
        """Get all metrics."""
        return {cmd: self.get_stats(cmd) for cmd in self.metrics}


metrics_collector = MetricsCollector()
