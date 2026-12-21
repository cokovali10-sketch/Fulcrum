"""Reproducible benchmark suite for Fulcrum."""

from __future__ import annotations

import tempfile
import time
from pathlib import Path

from fulcrum.intelligence.context_engine import ContextEngine
from fulcrum.intelligence.incremental import IncrementalIndexer
from fulcrum.memory_sqlite import SqliteMemory
from fulcrum.registry import FulcrumRegistry, SkillSpec


def run_benchmarks() -> str:
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        for i in range(50):
            (ws / f"mod_{i}.py").write_text(f"def func_{i}(x):\n    return x + {i}\n", encoding="utf-8")

        idx = IncrementalIndexer(ws)
        t0 = time.perf_counter()
        idx.update()
        cold_index_ms = (time.perf_counter() - t0) * 1000

        t1 = time.perf_counter()
        idx.update()
        warm_index_ms = (time.perf_counter() - t1) * 1000

        reg = FulcrumRegistry()
        reg.register_skill(SkillSpec("audit", "Audit code", "eng", ("func",)))
        ctx = ContextEngine(reg, idx)
        t2 = time.perf_counter()
        ctx.build_context("func_10", token_budget=500)
        context_ms = (time.perf_counter() - t2) * 1000

        mem = SqliteMemory(ws / "mem.db")
        for i in range(100):
            mem.remember(f"k{i}", f"fact number {i} about python", tags="py")
        t3 = time.perf_counter()
        mem.search("python")
        mem_search_ms = (time.perf_counter() - t3) * 1000
        mem.close()

    return (
        "# Fulcrum Benchmark Results (50 Python files, 100 FTS5 memories)\n\n"
        f"- Cold IncrementalIndexer.update(): {cold_index_ms:.2f} ms\n"
        f"- Warm IncrementalIndexer.update(): {warm_index_ms:.2f} ms\n"
        f"- ContextEngine.build_context(): {context_ms:.2f} ms\n"
        f"- SqliteMemory.search('python'): {mem_search_ms:.2f} ms\n"
    )


if __name__ == "__main__":
    report = run_benchmarks()
    out = Path(__file__).resolve().parents[1] / "artifacts" / "benchmarks" / "latest.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(report)
