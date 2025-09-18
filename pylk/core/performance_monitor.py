"""Performance monitoring utilities for Pylk."""

import logging
import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetric:
    """A single performance measurement."""

    operation: str
    duration_ms: float
    timestamp: float
    metadata: Optional[Dict] = None


class PerformanceMonitor:
    """Monitor and track performance metrics for Pylk operations."""

    def __init__(self, max_metrics: int = 1000):
        """Initialize performance monitor.

        Args:
            max_metrics: Maximum number of metrics to keep in memory
        """
        self._metrics: List[PerformanceMetric] = []
        self._max_metrics = max_metrics
        self._operation_times: Dict[str, float] = {}

    def start_operation(self, operation: str) -> None:
        """Start timing an operation.

        Args:
            operation: Name of the operation being timed
        """
        self._operation_times[operation] = time.time()
        logger.debug(f"Started timing operation: {operation}")

    def end_operation(self, operation: str, metadata: Optional[Dict] = None) -> float:
        """End timing an operation and record the metric.

        Args:
            operation: Name of the operation being timed
            metadata: Optional metadata about the operation

        Returns:
            Duration in milliseconds
        """
        if operation not in self._operation_times:
            logger.warning(f"Operation '{operation}' was not started")
            return 0.0

        start_time = self._operation_times.pop(operation)
        duration_ms = (time.time() - start_time) * 1000

        metric = PerformanceMetric(
            operation=operation, duration_ms=duration_ms, timestamp=time.time(), metadata=metadata
        )

        self._add_metric(metric)
        logger.debug(f"Operation '{operation}' completed in {duration_ms:.2f}ms")
        return duration_ms

    def _add_metric(self, metric: PerformanceMetric) -> None:
        """Add a metric to the collection.

        Args:
            metric: The performance metric to add
        """
        self._metrics.append(metric)

        # Keep only the most recent metrics
        if len(self._metrics) > self._max_metrics:
            self._metrics = self._metrics[-self._max_metrics :]

    @contextmanager
    def time_operation(self, operation: str, metadata: Optional[Dict] = None):
        """Context manager for timing operations.

        Args:
            operation: Name of the operation being timed
            metadata: Optional metadata about the operation

        Example:
            with monitor.time_operation("residuals_computation"):
                # Do work here
                pass
        """
        self.start_operation(operation)
        try:
            yield
        finally:
            self.end_operation(operation, metadata)

    def get_metrics(self, operation: Optional[str] = None) -> List[PerformanceMetric]:
        """Get performance metrics.

        Args:
            operation: Optional filter by operation name

        Returns:
            List of performance metrics
        """
        if operation is None:
            return self._metrics.copy()
        else:
            return [m for m in self._metrics if m.operation == operation]

    def get_average_duration(self, operation: str) -> float:
        """Get average duration for an operation.

        Args:
            operation: Name of the operation

        Returns:
            Average duration in milliseconds
        """
        metrics = self.get_metrics(operation)
        if not metrics:
            return 0.0
        return sum(m.duration_ms for m in metrics) / len(metrics)

    def get_max_duration(self, operation: str) -> float:
        """Get maximum duration for an operation.

        Args:
            operation: Name of the operation

        Returns:
            Maximum duration in milliseconds
        """
        metrics = self.get_metrics(operation)
        if not metrics:
            return 0.0
        return max(m.duration_ms for m in metrics)

    def get_min_duration(self, operation: str) -> float:
        """Get minimum duration for an operation.

        Args:
            operation: Name of the operation

        Returns:
            Minimum duration in milliseconds
        """
        metrics = self.get_metrics(operation)
        if not metrics:
            return 0.0
        return min(m.duration_ms for m in metrics)

    def get_operation_summary(self) -> Dict[str, Dict[str, float]]:
        """Get summary statistics for all operations.

        Returns:
            Dictionary with operation names as keys and statistics as values
        """
        operations = set(m.operation for m in self._metrics)
        summary = {}

        for operation in operations:
            metrics = self.get_metrics(operation)
            if metrics:
                durations = [m.duration_ms for m in metrics]
                summary[operation] = {
                    "count": len(durations),
                    "avg_ms": sum(durations) / len(durations),
                    "min_ms": min(durations),
                    "max_ms": max(durations),
                    "total_ms": sum(durations),
                }

        return summary

    def clear_metrics(self) -> None:
        """Clear all stored metrics."""
        self._metrics.clear()
        self._operation_times.clear()
        logger.debug("Cleared all performance metrics")

    def log_summary(self) -> None:
        """Log a summary of performance metrics."""
        summary = self.get_operation_summary()
        if not summary:
            logger.info("No performance metrics recorded")
            return

        logger.info("Performance Summary:")
        for operation, stats in summary.items():
            logger.info(
                f"  {operation}: {stats['count']} calls, "
                f"avg={stats['avg_ms']:.2f}ms, "
                f"min={stats['min_ms']:.2f}ms, "
                f"max={stats['max_ms']:.2f}ms, "
                f"total={stats['total_ms']:.2f}ms"
            )


# Global performance monitor instance
_global_monitor = PerformanceMonitor()


def get_performance_monitor() -> PerformanceMonitor:
    """Get the global performance monitor instance.

    Returns:
        The global PerformanceMonitor instance
    """
    return _global_monitor


def time_operation(operation: str, metadata: Optional[Dict] = None):
    """Convenience function to time an operation using the global monitor.

    Args:
        operation: Name of the operation being timed
        metadata: Optional metadata about the operation

    Returns:
        Context manager for timing the operation
    """
    return _global_monitor.time_operation(operation, metadata)
