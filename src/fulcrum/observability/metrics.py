"""Observability: lightweight in-memory metrics collector."""

from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class MetricSummary:
    calls: int = 0
    errors: int = 0
    total_ms: float = 0.0


class MetricsCollector:
    """Tracks tool/workflow invocation counts, errors, and latency."""

    def __init__(self) -> None:
        self._stats: dict[str, MetricSummary] = defaultdict(MetricSummary)

    def record(self, name: str, duration_ms: float, error: bool = False) -> None:
        m = self._stats[name]
        m.calls += 1
        if error:
            m.errors += 1
        m.total_ms += duration_ms

    def snapshot(self) -> dict[str, dict[str, float | int]]:
        return {
            k: {"calls": v.calls, "errors": v.errors, "total_ms": round(v.total_ms, 3)}
            for k, v in self._stats.items()
        }
