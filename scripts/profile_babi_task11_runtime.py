#!/usr/bin/env python3
"""Bounded, label-sealed HLA/HLB Task 11 component profiling.

This is a diagnostic sample, not a campaign unit, resource qualification,
candidate selection or requalification attempt. It uses the reserved
preflight partition and never reads evaluator labels.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import sys
import time
import tracemalloc

from rgm.experiments.babi_expansion_adapters import parse_expansion_source
from rgm.experiments.babi_expansion_preflight import _fit_validation_split
from rgm.experiments.babi_expansion_runtime import BabiExpansionRuntime
from rgm.experiments.babi_task11_prediction import (
    predict_task11_from_learned_state,
    task11_prediction_model_fingerprint,
)
from rgm.leptograph.m4.hierarchical import create_hla_adapter, create_hlb_adapter
from rgm.leptograph.m4.learning import ErrorChannel
from rgm.leptograph.m4.runtime_profile import RuntimeProfiler
from rgm.memory.soe import SOEMemory


NATIVE_COMMIT = "48228f8c326c0e8546855eb898d374453d705b77"
HLB_CAPACITY = 262144
ELIGIBILITY_CAPACITY = 131072
SOE_DT = 0.01
FEATURE_DIMS = (3, 3, 3)
SEED = 953099
WARM_SAMPLE = 32
ONLINE_SAMPLE = 8
VALIDATION_QUERIES = 32


def _sha_file(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _digest(value) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(payload.encode("utf-8")).hexdigest()


def _phase_stories(stories, ids):
    by_id = {story.story_id: story for story in stories}
    if len(by_id) != len(stories):
        raise ValueError("duplicate Task 11 story IDs")
    missing = set(ids) - set(by_id)
    if missing:
        raise ValueError(f"manifest references missing stories: {sorted(missing)[:3]}")
    return [by_id[story_id] for story_id in ids]


def _adapter(architecture, native_library, gfe):
    memories = [SOEMemory(feature_dim=dimension) for dimension in FEATURE_DIMS]
    kernels = [{
        "gamma": bank.decay_rates[::-1].tolist(),
        "w": [0.25] * bank.channel_count,
        "linear_decay": [0.05] * (bank.channel_count * bank.feature_dim),
        "forcing_bias": [0.0] * (bank.channel_count * bank.feature_dim),
    } for bank in memories]
    factory = gfe.create_persistent_hierarchy_runtime
    if architecture == "HLA":
        return create_hla_adapter(native_library, memories, kernels, dt=SOE_DT,
                                  runtime_factory=factory, top_down_gain=1.0)
    return create_hlb_adapter(native_library, memories, kernels, dt=SOE_DT,
                              runtime_factory=factory, capacity=HLB_CAPACITY,
                              top_down_gain=1.0)


def _checkpoint(runtime):
    started = time.perf_counter()
    director = runtime.director.snapshot()
    director_seconds = time.perf_counter() - started
    started = time.perf_counter()
    native = runtime.adapter.bridge.runtime.checkpoint()
    native_seconds = time.perf_counter() - started
    return {"director": director, "native": native}, {
        "director_snapshot_seconds": director_seconds,
        "native_checkpoint_seconds": native_seconds,
    }


def _restore(runtime, checkpoint):
    started = time.perf_counter()
    runtime.adapter.bridge.runtime.restore(checkpoint["native"])
    native_seconds = time.perf_counter() - started
    started = time.perf_counter()
    runtime.director.restore(checkpoint["director"], preserve_observations=False)
    director_seconds = time.perf_counter() - started
    return {"native_restore_seconds": native_seconds,
            "director_restore_seconds": director_seconds}


def _pass(architecture, stories, validation_queries, native_library, gfe, *, profiled,
          temporal_credit_mode="eager"):
    profiler = RuntimeProfiler() if profiled else None
    adapter = _adapter(architecture, native_library, gfe)
    runtime = BabiExpansionRuntime(
        adapter, capacity=HLB_CAPACITY, learning_enabled=True,
        enabled_channels=frozenset(ErrorChannel),
        eligibility_capacity=ELIGIBILITY_CAPACITY, profiler=profiler,
        temporal_credit_mode=temporal_credit_mode,
    )
    phase_seconds = {"warm_start": 0.0, "online_adaptation": 0.0,
                     "validation_prediction": 0.0}
    events = {"warm_start": 0, "online_adaptation": 0}
    tracemalloc.start()
    started_total = time.perf_counter()
    try:
        warm, online = stories
        for phase, phase_stories in (("warm_start", warm), ("online_adaptation", online)):
            for story in phase_stories:
                started = time.perf_counter()
                outputs = runtime.ingest_story_sequence([story])
                phase_seconds[phase] += time.perf_counter() - started
                events[phase] += len(story.events)
                if len(outputs) != len(story.events) or any(row.get("abstained") for row in outputs):
                    raise RuntimeError(f"{story.story_id}/{architecture}: incomplete ingestion")

        checkpoint, checkpoint_times = _checkpoint(runtime)
        checkpoint_fingerprint = _digest(checkpoint)
        restore_times = _restore(runtime, checkpoint)
        restored_fingerprint = _digest(_checkpoint(runtime)[0])
        if restored_fingerprint != checkpoint_fingerprint:
            raise AssertionError("diagnostic checkpoint/restore state mismatch")

        model_fingerprint = task11_prediction_model_fingerprint(adapter)
        prediction_rows = []
        started = time.perf_counter()
        for story, query in validation_queries:
            decision = predict_task11_from_learned_state(
                adapter, story, query, frozen_model_fingerprint=model_fingerprint,
            )
            prediction_rows.append({
                "query_id": query.query_id,
                "abstained": decision.prediction.abstained,
                "abstention_reason": decision.prediction.reason,
                "answer_present": decision.prediction.answer is not None,
            })
        phase_seconds["validation_prediction"] = time.perf_counter() - started

        state = runtime.director.snapshot()
        return {
            "profiled": profiled,
            "elapsed_seconds": time.perf_counter() - started_total,
            "phase_seconds": phase_seconds,
            "event_counts": events,
            "checkpoint_fingerprint": checkpoint_fingerprint,
            "restored_checkpoint_fingerprint": restored_fingerprint,
            "model_fingerprint": model_fingerprint,
            "final_learning_state_fingerprint": _digest(state),
            "prediction_fingerprint": _digest(prediction_rows),
            "validation_query_count": len(prediction_rows),
            "checkpoint_bytes": len(json.dumps(checkpoint, sort_keys=True,
                                               separators=(",", ":"), default=str).encode()),
            "checkpoint_times": checkpoint_times,
            "restore_times": restore_times,
            "peak_python_allocation_mb": tracemalloc.get_traced_memory()[1] / (1024 * 1024),
            "runtime_profile": None if profiler is None else profiler.snapshot(),
        }
    finally:
        if tracemalloc.is_tracing():
            tracemalloc.stop()
        runtime.director.close()


def run(source_root: Path, manifest_path: Path, native_path: Path,
        python_abi_path: Path, architecture: str, output: Path,
        warm_sample: int = WARM_SAMPLE, online_sample: int = ONLINE_SAMPLE) -> dict:
    if architecture not in {"HLA", "HLB"}:
        raise ValueError("architecture must be HLA or HLB")
    if not native_path.is_file():
        raise FileNotFoundError(native_path)
    if os.environ.get("GFE_ABERCONICS_COMMIT") != NATIVE_COMMIT:
        raise ValueError("native runtime commit does not match the frozen Task 11 pin")
    if not sys.path or str(python_abi_path) not in sys.path:
        sys.path.insert(0, str(python_abi_path))
    import gfe_ctypes

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("native_commit") != NATIVE_COMMIT:
        raise ValueError("manifest native commit differs from the pinned runtime")
    source_path = source_root / manifest["source"]["member"]
    if _sha_file(source_path) != manifest["source"]["sha256"]:
        raise ValueError("Task 11 source hash differs from the frozen manifest")
    stories, labels = parse_expansion_source(
        source_path, task_id=11, split="train", include_labels=False,
    )
    if labels:
        raise AssertionError("evaluator labels crossed the learner-side parser boundary")
    fit, validation = _fit_validation_split(stories, 11)
    if warm_sample < 1 or online_sample < 1:
        raise ValueError("profiling story sample sizes must be positive")
    partition = manifest["seed_partitions"][str(SEED)]
    warm = _phase_stories(fit, partition["warm_start"]["story_ids"][:warm_sample])
    online = _phase_stories(fit, partition["online_adaptation"]["story_ids"][:online_sample])
    validation_pairs = [
        (story, query) for story in validation for query in story.queries
    ][:VALIDATION_QUERIES]
    if len(warm) != warm_sample or len(online) != online_sample:
        raise ValueError("reserved preflight sample is incomplete")
    if len(validation_pairs) != VALIDATION_QUERIES:
        raise ValueError("Task 11 validation query sample is incomplete")

    native_library = gfe_ctypes.load_gfe_library()
    eager_reference = _pass(
        architecture, (warm, online), validation_pairs, native_library, gfe_ctypes,
        profiled=False, temporal_credit_mode="eager",
    )
    plain = _pass(
        architecture, (warm, online), validation_pairs, native_library, gfe_ctypes,
        profiled=False, temporal_credit_mode="lazy",
    )
    profiled = _pass(
        architecture, (warm, online), validation_pairs, native_library, gfe_ctypes,
        profiled=True, temporal_credit_mode="lazy",
    )
    for candidate_name, candidate in (("lazy uninstrumented", plain),
                                      ("lazy instrumented", profiled)):
        for field in ("checkpoint_fingerprint", "model_fingerprint",
                      "final_learning_state_fingerprint", "prediction_fingerprint"):
            if eager_reference[field] != candidate[field]:
                raise AssertionError(
                    f"lazy temporal-credit candidate changed {field} ({candidate_name})"
                )

    report = {
        "schema": "HLG-BABI-TASK11-BOUNDED-RUNTIME-PROFILE-v1",
        "status": "PASS",
        "diagnostic_only": True,
        "campaign_unit": False,
        "requalification": False,
        "architecture": architecture,
        "native_commit": NATIVE_COMMIT,
        "native_library_sha256": _sha_file(native_path),
        "manifest_sha256": manifest["manifest_sha256"],
        "source_sha256": manifest["source"]["sha256"],
        "reserved_seed": SEED,
        "warm_story_count": len(warm),
        "online_story_count": len(online),
        "validation_query_count": len(validation_pairs),
        "labels_loaded": 0,
        "official_test_queries_loaded": 0,
        "confirmatory_labels_loaded": 0,
        "temporal_credit_candidate": "lazy",
        "eager_reference": eager_reference,
        "uninstrumented": plain,
        "instrumented": profiled,
        "lazy_candidate_speedup_vs_eager": (
            eager_reference["elapsed_seconds"] / plain["elapsed_seconds"]
            if plain["elapsed_seconds"] > 0 else None
        ),
        "instrumentation_overhead_seconds": profiled["elapsed_seconds"] - plain["elapsed_seconds"],
        "instrumentation_overhead_fraction": (
            profiled["elapsed_seconds"] / plain["elapsed_seconds"] - 1.0
            if plain["elapsed_seconds"] > 0 else None
        ),
        "claim_boundary": (
            "Bounded component profiling only. This sample is not a full-unit resource "
            "qualification, candidate result, learning-effectiveness result or requalification."
        ),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report["artifact_sha256"] = _sha_file(output)
    report["artifact_bytes"] = output.stat().st_size
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--native-library", type=Path, required=True)
    parser.add_argument("--python-abi-path", type=Path, required=True)
    parser.add_argument("--architecture", choices=("HLA", "HLB"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--warm-sample", type=int, default=WARM_SAMPLE)
    parser.add_argument("--online-sample", type=int, default=ONLINE_SAMPLE)
    args = parser.parse_args()
    report = run(args.source_root, args.manifest, args.native_library,
                 args.python_abi_path, args.architecture, args.output,
                 args.warm_sample, args.online_sample)
    print(json.dumps({key: value for key, value in report.items()
                      if key not in {"eager_reference", "uninstrumented", "instrumented"}}
                     | {"component_names": sorted(
                         report["instrumented"]["runtime_profile"]["components"]
                     )}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
