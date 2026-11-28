"""Opt-in component timing for H1 runtime diagnostics.

Profiling is disabled unless a RuntimeProfiler instance is explicitly attached.
The profiler stores aggregate durations and operation counts only; it never
participates in model state, prediction decisions, checkpoint contents or hashes.
"""
from __future__ import annotations

from collections import defaultdict
from contextlib import contextmanager
from functools import wraps
from time import perf_counter
from typing import Iterator


class RuntimeProfiler:
    """Low-overhead opt-in aggregate profiler with deterministic output schema."""

    def __init__(self) -> None:
        self._calls = defaultdict(int)
        self._seconds = defaultdict(float)
        self._counts = defaultdict(lambda: defaultdict(int))

    def record(self, component: str, elapsed_seconds: float, **counts: int) -> None:
        if not component or elapsed_seconds < 0:
            raise ValueError("profile component and elapsed time must be valid")
        self._calls[component] += 1
        self._seconds[component] += float(elapsed_seconds)
        for name, value in counts.items():
            if isinstance(value, bool) or int(value) < 0:
                raise ValueError("profile work counts must be non-negative integers")
            self._counts[component][name] += int(value)

    @contextmanager
    def measure(self, component: str, **counts: int) -> Iterator[None]:
        started = perf_counter()
        try:
            yield
        finally:
            self.record(component, perf_counter() - started, **counts)

    def snapshot(self) -> dict:
        return {
            "schema": "h1-runtime-profile-v1",
            "components": {
                name: {
                    "calls": self._calls[name],
                    "total_seconds": self._seconds[name],
                    "work_counts": dict(sorted(self._counts[name].items())),
                }
                for name in sorted(self._calls)
            },
        }


def profiled_method(component: str):
    """Decorate a method so timing is collected only when self.profiler is set."""
    def decorate(method):
        @wraps(method)
        def wrapped(self, *args, **kwargs):
            profiler = getattr(self, "profiler", None)
            if profiler is None:
                return method(self, *args, **kwargs)
            started = perf_counter()
            try:
                return method(self, *args, **kwargs)
            finally:
                profiler.record(component, perf_counter() - started, calls=1)
        return wrapped
    return decorate
