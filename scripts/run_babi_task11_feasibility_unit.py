#!/usr/bin/env python3
"""Run one isolated Task 11 Wave 2 feasibility or resource-preflight unit.

The v1.1 campaign runner is intentionally untouched: Wave 2 has its own fresh
seed, partition manifest, run keys, resource stop and result schema.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time
import tracemalloc

from rgm.experiments.babi_expansion_adapters import (
    parse_expansion_source,
)
from rgm.experiments.babi_expansion_baselines import evaluate_baselines
from rgm.experiments.babi_expansion_preflight import _fit_validation_split
from rgm.experiments.babi_expansion_runtime import BabiExpansionRuntime
from rgm.experiments.babi_task11_prediction import (
    evaluate_task11_predictions,
    predict_task11_from_learned_state,
    predict_task11_from_observed_state,
    task11_prediction_model_fingerprint,
)
from rgm.leptograph.m4.learning import ErrorChannel

# Reuse the frozen H1 native construction/constants, not its v1.1 unit policy.
from run_babi_task11_campaign_unit import (
    CHANNELS, NATIVE_COMMIT, FEATURE_DIMS, SOE_DT, TOP_DOWN_GAIN,
    HLB_CAPACITY, ELIGIBILITY_CAPACITY, _make_adapter, _learning_state,
)


SEED = 953110
UNIT_STOP_SECONDS = 10800
RSS_LIMIT_MB = 2048
PYTHON_LIMIT_MB = 1024
CHECKPOINT_LIMIT_BYTES = 536870912
ARTIFACT_LIMIT_BYTES = 268435456
REPLAY_STORY_COUNT = 4
PROTOCOL_ID = "HLG-BABI-TASK11-ARCHITECTURE-FEASIBILITY-v1.0"


def _canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, default=str).encode("utf-8")


def _digest(value) -> str:
    return sha256(_canonical(value)).hexdigest()


def _sha_file(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, value) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True,
                                ensure_ascii=False, default=str) + "\n",
                    encoding="utf-8")
    return _sha_file(path)


def _sha_ids(values) -> str:
    return sha256("\n".join(values).encode()).hexdigest()


def _validate_phase(stories, expected: dict, name: str) -> None:
    story_ids = [story.story_id for story in stories]
    query_ids = [query.query_id for story in stories for query in story.queries]
    event_ids = [event.event_id for story in stories for event in story.events]
    query_story_ids = [story.story_id for story in stories for _query in story.queries]
    event_story_ids = [story.story_id for story in stories for _event in story.events]
    observed = {
        "story_ids": story_ids,
        "query_ids": query_ids,
        "event_ids": event_ids,
        "query_story_ids": query_story_ids,
        "event_story_ids": event_story_ids,
        "story_count": len(story_ids),
        "query_count": len(query_ids),
        "event_count": len(event_ids),
        "story_ids_sha256": _sha_ids(story_ids),
        "query_ids_sha256": _sha_ids(query_ids),
        "event_ids_sha256": _sha_ids(event_ids),
        "query_story_ids_sha256": _sha_ids(query_story_ids),
        "event_story_ids_sha256": _sha_ids(event_story_ids),
    }
    for field, value in observed.items():
        if expected.get(field) != value:
            raise ValueError(f"Wave 2 {name} phase {field} differs from frozen manifest")


def _phase_stories(stories, ids):
    by_id = {story.story_id: story for story in stories}
    if len(by_id) != len(stories):
        raise ValueError("duplicate Task 11 story IDs")
    missing = set(ids) - set(by_id)
    if missing:
        raise ValueError(f"manifest references missing stories: {sorted(missing)[:3]}")
    return [by_id[story_id] for story_id in ids]


def _state_checkpoint(runtime: BabiExpansionRuntime) -> dict:
    return {
        "schema": "HLG-TASK11-WAVE2-RUNTIME-CHECKPOINT-v1",
        "temporal_credit_mode": runtime.adapter.learning.temporal_credit_mode,
        "director": runtime.director.snapshot(),
        "native": runtime.adapter.bridge.runtime.checkpoint(),
        "evidence": runtime.evidence.snapshot(),
    }


def _restore_checkpoint(runtime: BabiExpansionRuntime, state: dict) -> None:
    if state.get("schema") != "HLG-TASK11-WAVE2-RUNTIME-CHECKPOINT-v1":
        raise ValueError("unsupported Task 11 Wave 2 runtime checkpoint")
    if state.get("temporal_credit_mode") != runtime.adapter.learning.temporal_credit_mode:
        raise ValueError("checkpoint eager/lazy temporal-credit mode mismatch")
    # The HLB adapter's director validates its evidence watermark against the
    # retained source journal, so merge that journal before restoring the director.
    runtime.evidence.merge_snapshot(state["evidence"])
    runtime.adapter.bridge.runtime.restore(state["native"])
    runtime.director.restore(state["director"], preserve_observations=False)


def _transaction_rollback_probe(runtime: BabiExpansionRuntime) -> dict:
    learner = runtime.adapter.learning
    before = learner.snapshot()
    tx = learner.transaction_checkpoint()
    learner.context_transitions.observe(
        "task11:wave2:rollback-probe", "location:must-not-survive",
    )
    learner.rollback_transaction(tx)
    after = learner.snapshot()
    before_fp, after_fp = _digest(before), _digest(after)
    if before_fp != after_fp:
        raise AssertionError("LearningRuntime transaction rollback was not exact")
    return {
        "status": "PASS",
        "before_fingerprint": before_fp,
        "after_fingerprint": after_fp,
        "exact_match": True,
    }


def _runtime(adapter, architecture: str, condition: str, *, learning_enabled: bool):
    channels = CHANNELS[condition]
    return BabiExpansionRuntime(
        adapter,
        capacity=HLB_CAPACITY,
        learning_enabled=learning_enabled,
        enabled_channels=channels,
        eligibility_capacity=ELIGIBILITY_CAPACITY,
        profiler=None,
        temporal_credit_mode="eager",
    )


def _fresh_runtime(architecture: str, condition: str, native_library, gfe,
                   python_abi_path: Path, checkpoint: dict):
    sys.path.insert(0, str(python_abi_path))
    adapter = _make_adapter(architecture, native_library, gfe)
    runtime = _runtime(adapter, architecture, condition, learning_enabled=False)
    _restore_checkpoint(runtime, checkpoint)
    runtime.learning_enabled = False
    return runtime


def _assert_resource_gates(elapsed: float, peak_rss_mb: float,
                           python_peak_mb: float, checkpoint_bytes: int,
                           artifact_bytes: int) -> dict:
    checks = {
        "worker_rss_mb": peak_rss_mb <= RSS_LIMIT_MB,
        "python_allocation_mb": python_peak_mb <= PYTHON_LIMIT_MB,
        "checkpoint_bytes": checkpoint_bytes <= CHECKPOINT_LIMIT_BYTES,
        "unit_wall_seconds": elapsed <= UNIT_STOP_SECONDS,
        "artifact_bytes": artifact_bytes <= ARTIFACT_LIMIT_BYTES,
    }
    active_checks = {
        "checkpoint_bytes": checks["checkpoint_bytes"],
        "unit_wall_seconds": checks["unit_wall_seconds"],
        "artifact_bytes": checks["artifact_bytes"],
    }
    deferred_checks = {
        "worker_rss_mb": checks["worker_rss_mb"],
        "python_allocation_mb": checks["python_allocation_mb"],
    }
    return {
        "limits": {
            "worker_rss_mb": RSS_LIMIT_MB,
            "python_allocation_mb": PYTHON_LIMIT_MB,
            "checkpoint_bytes": CHECKPOINT_LIMIT_BYTES,
            "unit_wall_seconds": UNIT_STOP_SECONDS,
            "artifact_bytes": ARTIFACT_LIMIT_BYTES,
        },
        "observed": {
            "worker_rss_mb": peak_rss_mb,
            "python_allocation_mb": python_peak_mb,
            "checkpoint_bytes": checkpoint_bytes,
            "unit_wall_seconds": elapsed,
            "artifact_bytes": artifact_bytes,
        },
        "checks": checks,
        "active_checks": active_checks,
        "deferred_checks": deferred_checks,
        "within_limits": all(checks.values()),
        "within_active_limits": all(active_checks.values()),
    }


def run_unit(source_root: Path, manifest_path: Path, protocol_path: Path,
             native_library_path: Path, python_abi_path: Path,
             architecture: str, condition: str, seed: int,
             output_root: Path, run_kind: str) -> dict:
    if architecture not in {"HLA", "HLB"} or condition not in {"full_learning", "no_learning"}:
        raise ValueError("Wave 2 permits HLA/HLB and full_learning/no_learning only")
    if seed != SEED:
        raise ValueError("Wave 2 has a single fresh seed: 953110")
    if run_kind not in {"preflight", "pilot"}:
        raise ValueError("run kind must be preflight or pilot")
    if run_kind == "preflight" and (architecture, condition) != ("HLB", "full_learning"):
        raise ValueError("resource preflight is reserved for HLB/full_learning")
    output_root.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_core = dict(manifest)
    recorded_manifest_hash = manifest_core.pop("manifest_sha256", None)
    if recorded_manifest_hash != _digest(manifest_core):
        raise ValueError("Wave 2 manifest SHA-256 does not match its canonical content")
    protocol_text = protocol_path.read_text(encoding="utf-8")
    if PROTOCOL_ID not in protocol_text or _sha_file(protocol_path) != manifest["protocol_sha256"]:
        raise ValueError("canonical feasibility protocol fingerprint mismatch")
    if not native_library_path.is_file():
        raise FileNotFoundError(native_library_path)
    native_sha = _sha_file(native_library_path)
    if manifest["native_dependency"]["commit"] != NATIVE_COMMIT:
        raise ValueError("native dependency commit differs from frozen Wave 2 pin")
    if manifest["native_dependency"]["library_sha256"] != native_sha:
        raise ValueError("compiled native library hash differs from Wave 2 manifest")
    if manifest["source"]["official_test_member_loaded"] is not False:
        raise ValueError("manifest does not preserve the official-test boundary")
    expected_runtime = {
        "soe_feature_dims": list(FEATURE_DIMS),
        "soe_dt": SOE_DT,
        "top_down_gain": TOP_DOWN_GAIN,
        "hlb_model_relation_capacity": HLB_CAPACITY,
        "eligibility_capacity": ELIGIBILITY_CAPACITY,
    }
    if manifest.get("runtime") != expected_runtime:
        raise ValueError("runtime constants differ from frozen Wave 2 manifest")
    if manifest["evaluator_policy"]["learner_labels_loaded"] != 0:
        raise ValueError("manifest permits learner labels")

    expected_key = (
        manifest["resource_preflight"]["run_key"] if run_kind == "preflight"
        else next(row["run_key"] for row in manifest["pilot_units"]
                  if row["architecture"] == architecture and row["condition"] == condition)
    )
    run_key = expected_key
    source_path = source_root / manifest["source"]["member"]
    if _sha_file(source_path) != manifest["source"]["sha256"]:
        raise ValueError("Task 11 source hash differs from the frozen Wave 2 manifest")

    # Learner/prediction parsing is label-free. Official test is never opened.
    stories, learner_labels = parse_expansion_source(
        source_path, task_id=11, split="train", include_labels=False,
    )
    if learner_labels:
        raise AssertionError("label-free parser returned evaluator labels")
    fit, validation = _fit_validation_split(stories, 11)
    if len(validation) != 200 or sum(len(s.queries) for s in validation) != 1000:
        raise ValueError("Task 11 validation population differs from protocol v1.0")
    warm = _phase_stories(fit, manifest["warm_start"]["story_ids"])
    online = _phase_stories(fit, manifest["online_adaptation"]["story_ids"])
    if (len(warm) != manifest["warm_start"]["story_count"]
            or len(online) != manifest["online_adaptation"]["story_count"]):
        raise ValueError("Wave 2 warm/online phase sizes differ from manifest")
    if set(s.story_id for s in warm) & set(s.story_id for s in online):
        raise AssertionError("Wave 2 warm/online partition overlap")
    if set(s.story_id for s in warm) | set(s.story_id for s in online) != {
        s.story_id for s in fit
    }:
        raise AssertionError("Wave 2 warm/online partition does not cover fit")
    if {s.story_id for s in validation} != set(manifest["validation"]["story_ids"]):
        raise AssertionError("Wave 2 validation story membership differs from manifest")
    _validate_phase(fit, manifest["fit"], "fit")
    _validate_phase(warm, manifest["warm_start"], "warm_start")
    _validate_phase(online, manifest["online_adaptation"], "online_adaptation")
    _validate_phase(validation, manifest["validation"], "validation")

    sys.path.insert(0, str(python_abi_path))
    import gfe_ctypes as gfe
    native_library = gfe.load_gfe_library()
    adapter = _make_adapter(architecture, native_library, gfe)
    runtime = _runtime(adapter, architecture, condition, learning_enabled=(condition != "no_learning"))
    profiler = None
    del profiler

    tracemalloc.start()
    started = time.perf_counter()
    deadline = time.monotonic() + UNIT_STOP_SECONDS
    previous_handler = signal.getsignal(signal.SIGALRM)

    def _alarm_handler(signum, frame):
        raise TimeoutError(f"Task 11 Wave 2 operational stop reached ({UNIT_STOP_SECONDS}s)")

    signal.signal(signal.SIGALRM, _alarm_handler)
    signal.setitimer(signal.ITIMER_REAL, UNIT_STOP_SECONDS)
    checkpoint = None
    checkpoint_bytes = 0
    replay_report = None
    decisions_observed = {}
    decisions_learned = {}
    prediction_rows = []
    labels_loaded = 0
    evaluation_observed = None
    evaluation_learned = None
    transaction_report = None
    try:
        warm_started = time.perf_counter()
        runtime.ingest_story_sequence(warm)
        warm_seconds = time.perf_counter() - warm_started

        online_started = time.perf_counter()
        runtime.ingest_story_sequence(online)
        online_seconds = time.perf_counter() - online_started

        if runtime.adapter.learning.temporal_credit_mode != "eager":
            raise AssertionError("Wave 2 selected eager reference mode but runtime is not eager")
        transaction_report = _transaction_rollback_probe(runtime)

        checkpoint = _state_checkpoint(runtime)
        checkpoint_hash = _digest(checkpoint)
        checkpoint_bytes = len(_canonical(checkpoint))

        # Restore into a completely new adapter/native runtime. Include the
        # external HLA evidence journal as well as HLB's director/store state.
        restored = _fresh_runtime(
            architecture, condition, native_library, gfe, python_abi_path, checkpoint,
        )
        restored_hash = _digest(_state_checkpoint(restored))
        if restored_hash != checkpoint_hash:
            raise AssertionError("fresh-runtime checkpoint/restore fingerprint mismatch")

        # Replay the same held-out story prefix from two restored runtimes.
        # Both clones are read-only with respect to learned parameters.
        replay_a = _fresh_runtime(
            architecture, condition, native_library, gfe, python_abi_path, checkpoint,
        )
        replay_b = _fresh_runtime(
            architecture, condition, native_library, gfe, python_abi_path, checkpoint,
        )
        replay_stories = validation[:min(REPLAY_STORY_COUNT, len(validation))]
        replay_a.ingest_story_sequence(replay_stories)
        replay_b.ingest_story_sequence(replay_stories)
        replay_a_hash = _digest(_state_checkpoint(replay_a))
        replay_b_hash = _digest(_state_checkpoint(replay_b))
        replay_report = {
            "status": "PASS" if replay_a_hash == replay_b_hash else "FAIL",
            "story_count": len(replay_stories),
            "temporal_credit_mode": "eager",
            "replay_a_fingerprint": replay_a_hash,
            "replay_b_fingerprint": replay_b_hash,
            "deterministic_exact_match": replay_a_hash == replay_b_hash,
        }
        replay_a.director.close()
        replay_b.director.close()
        restored.director.close()
        if replay_report["status"] != "PASS":
            raise AssertionError("deterministic checkpoint continuation/replay mismatch")

        fit_model_state = _learning_state(adapter)
        fit_model_fingerprint = _digest(fit_model_state)
        frozen_prediction_fingerprint = task11_prediction_model_fingerprint(adapter)
        runtime.learning_enabled = False

        validation_started = time.perf_counter()
        for story in validation:
            if time.monotonic() >= deadline:
                raise TimeoutError("Wave 2 operational deadline reached during validation")
            runtime.ingest_story_sequence([story])
            for query in story.queries:
                observed = predict_task11_from_observed_state(story, query)
                learned = predict_task11_from_learned_state(
                    adapter, story, query,
                    frozen_model_fingerprint=frozen_prediction_fingerprint,
                )
                decisions_observed[query.query_id] = observed
                decisions_learned[query.query_id] = learned
                row = {
                    "query_id": query.query_id,
                    "story_id": story.story_id,
                    "query_cutoff": query.observed_at,
                    "observed_state": {
                        "answer": observed.prediction.answer,
                        "abstained": observed.prediction.abstained,
                        "reason": observed.prediction.reason,
                        "witness_event_ids": list(observed.prediction.witness_event_ids),
                        "grounding_event_ids": list(observed.grounding_event_ids),
                        "grounding_diagnostics": list(observed.grounding_diagnostics),
                        "state_fingerprint": observed.model_fingerprint,
                    },
                    "learned_prediction": {
                        "answer": learned.prediction.answer,
                        "abstained": learned.prediction.abstained,
                        "reason": learned.prediction.reason,
                        "witness_event_ids": list(learned.prediction.witness_event_ids),
                        "grounding_event_ids": list(learned.grounding_event_ids),
                        "model_context": learned.model_context,
                        "model_fingerprint": learned.model_fingerprint,
                    },
                }
                prediction_rows.append(row)
        validation_seconds = time.perf_counter() - validation_started
        validation_model_state = _learning_state(adapter)
        validation_model_fingerprint = _digest(validation_model_state)
        validation_updates = int(validation_model_fingerprint != fit_model_fingerprint)
        if validation_updates:
            raise AssertionError("validation changed fit model parameters or HLB learned relations")

        evaluation_baselines = None
        if run_kind == "pilot":
            # The only point at which official answer/support labels are opened:
            # both candidate lanes and every prediction row are now immutable.
            query_ids = {query.query_id for story in validation for query in story.queries}
            _label_free_story_check, validation_labels = parse_expansion_source(
                source_path, task_id=11, split="train", include_labels=True,
                label_query_ids=query_ids,
            )
            if len(validation_labels) != len(query_ids):
                raise AssertionError("validation evaluator labels are incomplete")
            labels_loaded = len(validation_labels)
            evaluation_observed = evaluate_task11_predictions(
                validation, decisions_observed, validation_labels,
            )
            evaluation_learned = evaluate_task11_predictions(
                validation, decisions_learned, validation_labels,
            )
            # Lane C is scored in its own frozen baseline module, after
            # candidate predictions are immutable and on the identical queries.
            baseline_report = evaluate_baselines(
                validation, validation_labels, evaluate_labels=True,
            )
            evaluation_baselines = baseline_report["task_results"]["11"]

        elapsed = time.perf_counter() - started
        _, python_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        if labels_loaded and labels_loaded != 1000:
            raise AssertionError("Wave 2 pilot did not open exactly the 1,000 validation labels")
        if not labels_loaded and (evaluation_observed is not None or evaluation_learned is not None):
            raise AssertionError("resource preflight must not open or score evaluator labels")

        config = {
            "schema": "HLG-BABI-TASK11-WAVE2-UNIT-CONFIG-v1",
            "run_key": run_key,
            "run_kind": run_kind,
            "task_id": 11,
            "architecture": architecture,
            "condition": condition,
            "seed": seed,
            "temporal_credit_mode": "eager",
            "learning_enabled_during_fit": condition != "no_learning",
            "learning_enabled_during_validation": False,
            "source_sha256": manifest["source"]["sha256"],
            "protocol_sha256": manifest["protocol_sha256"],
            "manifest_sha256": manifest["manifest_sha256"],
            "native_commit": NATIVE_COMMIT,
            "native_library_sha256": native_sha,
            "fit_story_count": len(fit),
            "warm_story_count": len(warm),
            "online_story_count": len(online),
            "validation_story_count": len(validation),
            "validation_query_count": len(prediction_rows),
            "warm_story_ids_sha256": manifest["warm_start"]["story_ids_sha256"],
            "online_story_ids_sha256": manifest["online_adaptation"]["story_ids_sha256"],
            "validation_story_ids_sha256": manifest["validation"]["story_ids_sha256"],
            "soe_feature_dims": list(FEATURE_DIMS),
            "soe_dt": SOE_DT,
            "top_down_gain": TOP_DOWN_GAIN,
            "hlb_model_relation_capacity": HLB_CAPACITY,
            "eligibility_capacity": ELIGIBILITY_CAPACITY,
            "resource_stop_seconds": UNIT_STOP_SECONDS,
            "evaluator_labels_loaded": labels_loaded,
            "official_test_queries_loaded": 0,
            "confirmatory_labels_loaded": 0,
        }
        _write_json(output_root / "per-run-config.json", config)
        _write_json(output_root / "source-and-partition-manifest.json", {
            "source": manifest["source"],
            "counts": manifest["counts"],
            "fit": manifest["fit"],
            "warm_start": manifest["warm_start"],
            "online_adaptation": manifest["online_adaptation"],
            "validation": manifest["validation"],
            "official_test_queries_loaded": 0,
            "confirmatory_labels_loaded": 0,
        })
        _write_json(output_root / "checkpoint-audit.json", {
            "checkpoint_fingerprint": checkpoint_hash,
            "fresh_restore_fingerprint": restored_hash,
            "checkpoint_exact_match": checkpoint_hash == restored_hash,
            "checkpoint_bytes": checkpoint_bytes,
            "temporal_credit_mode": "eager",
            "transaction_rollback": transaction_report,
            "deterministic_continuation": replay_report,
        })
        with (output_root / "prediction-journal.jsonl").open("w", encoding="utf-8") as stream:
            for row in prediction_rows:
                stream.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
        with (output_root / "witness-audit.jsonl").open("w", encoding="utf-8") as stream:
            for row in prediction_rows:
                stream.write(json.dumps({
                    "query_id": row["query_id"], "story_id": row["story_id"],
                    "observed_state_witness_event_ids": row["observed_state"]["witness_event_ids"],
                    "observed_state_grounding_event_ids": row["observed_state"]["grounding_event_ids"],
                    "learned_witness_event_ids": row["learned_prediction"]["witness_event_ids"],
                    "learned_grounding_event_ids": row["learned_prediction"]["grounding_event_ids"],
                }, sort_keys=True) + "\n")
        phase_times = {
            "warm_start_seconds": warm_seconds,
            "online_adaptation_seconds": online_seconds,
            "validation_seconds": validation_seconds,
        }
        _write_json(output_root / "resource-usage.json", {
            "elapsed_seconds": elapsed,
            "peak_worker_rss_mb": peak_rss,
            "peak_python_allocation_mb": python_peak / (1024.0 * 1024.0),
            "checkpoint_bytes": checkpoint_bytes,
            "phase_times": phase_times,
        })
        _write_json(output_root / "lane-metrics.json", {
            "run_kind": run_kind,
            "lane_a_observed_state": evaluation_observed,
            "lane_b_learned_prediction": evaluation_learned,
            "lane_c_independent_baselines": evaluation_baselines,
            "lane_b_claim_boundary": (
                "Separate learned-transition diagnostic; not substituted for Lane A answers."
            ),
            "coreference_edge_metrics": "NOT_INDEPENDENTLY_EVALUABLE",
        })

        artifact_bytes = sum(
            path.stat().st_size for path in output_root.iterdir()
            if path.is_file() and path.name not in {"sha256sums.txt", "per-run-metrics.json"}
        )
        resource_gate = _assert_resource_gates(
            elapsed, peak_rss, python_peak / (1024.0 * 1024.0),
            checkpoint_bytes, artifact_bytes,
        )
        unit_complete = len(prediction_rows) == 1000 and (
            run_kind == "preflight" and labels_loaded == 0
            or run_kind == "pilot" and labels_loaded == 1000
        )
        if not unit_complete:
            raise AssertionError("Wave 2 unit did not complete its exact validation population")

        metrics = {
            "schema": "HLG-BABI-TASK11-WAVE2-FEASIBILITY-UNIT-v1",
            "status": "COMPLETE" if resource_gate["within_active_limits"] else "OPERATIONAL_FAIL",
            "run_key": run_key,
            "run_kind": run_kind,
            "architecture": architecture,
            "condition": condition,
            "seed": seed,
            "source_sha256": manifest["source"]["sha256"],
            "protocol_sha256": manifest["protocol_sha256"],
            "manifest_sha256": manifest["manifest_sha256"],
            "native_commit": NATIVE_COMMIT,
            "native_library_sha256": native_sha,
            "temporal_credit_mode": "eager",
            "fit_story_count": len(fit),
            "warm_story_count": len(warm),
            "online_story_count": len(online),
            "validation_story_count": len(validation),
            "validation_queries": len(prediction_rows),
            "learner_labels_loaded": 0,
            "validation_evaluator_labels_opened_after_predictions": labels_loaded,
            "official_test_queries_loaded": 0,
            "confirmatory_labels_loaded": 0,
            "validation_parameter_updates": validation_updates,
            "fit_model_fingerprint": fit_model_fingerprint,
            "validation_model_fingerprint": validation_model_fingerprint,
            "checkpoint_fingerprint": checkpoint_hash,
            "restored_checkpoint_fingerprint": restored_hash,
            "checkpoint_exact_match": checkpoint_hash == restored_hash,
            "transaction_rollback": transaction_report,
            "deterministic_continuation": replay_report,
            "phase_times": phase_times,
            "elapsed_seconds": elapsed,
            "peak_worker_rss_mb": peak_rss,
            "peak_python_allocation_mb": python_peak / (1024.0 * 1024.0),
            "checkpoint_bytes": checkpoint_bytes,
            "resource_gate": resource_gate,
            "lane_a_observed_state": evaluation_observed,
            "lane_b_learned_prediction": evaluation_learned,
            "lane_c_independent_baselines": evaluation_baselines,
            "claim_boundary": manifest["claim_boundary"],
        }
        # The metrics file is self-describing and cannot include its own
        # checksum. The checksum manifest therefore covers payload files
        # except per-run-metrics.json and sha256sums.txt.
        metrics["artifact_bytes_before_metrics_and_checksums"] = artifact_bytes
        _write_json(output_root / "per-run-metrics.json", metrics)
        sums = []
        for item in sorted(output_root.iterdir()):
            if item.is_file() and item.name not in {"sha256sums.txt", "per-run-metrics.json"}:
                sums.append(f"{_sha_file(item)}  {item.name}")
        (output_root / "sha256sums.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
        # Iterate until the recorded complete directory size is stable.
        for _ in range(4):
            final_bytes = sum(item.stat().st_size for item in output_root.iterdir() if item.is_file())
            metrics["resource_gate"]["observed"]["artifact_bytes"] = final_bytes
            metrics["resource_gate"]["checks"]["artifact_bytes"] = final_bytes <= ARTIFACT_LIMIT_BYTES
            metrics["resource_gate"]["active_checks"]["artifact_bytes"] = final_bytes <= ARTIFACT_LIMIT_BYTES
            metrics["resource_gate"]["within_limits"] = all(metrics["resource_gate"]["checks"].values())
            metrics["resource_gate"]["within_active_limits"] = all(metrics["resource_gate"]["active_checks"].values())
            metrics["artifact_bytes"] = final_bytes
            _write_json(output_root / "per-run-metrics.json", metrics)
            revised_bytes = sum(item.stat().st_size for item in output_root.iterdir() if item.is_file())
            if revised_bytes == final_bytes:
                break
        if not metrics["resource_gate"]["within_active_limits"]:
            raise RuntimeError("Task 11 Wave 2 unit exceeded an active task-solving operational limit")
        return metrics
    except Exception as exc:
        _write_json(output_root / "incomplete-attempt.json", {
            "schema": "HLG-BABI-TASK11-WAVE2-INCOMPLETE-v1",
            "run_key": run_key,
            "run_kind": run_kind,
            "architecture": architecture,
            "condition": condition,
            "seed": seed,
            "error_type": type(exc).__name__,
            "error": str(exc),
            "elapsed_seconds": time.perf_counter() - started,
            "source_sha256": manifest.get("source", {}).get("sha256"),
            "protocol_sha256": manifest.get("protocol_sha256"),
            "manifest_sha256": manifest.get("manifest_sha256"),
            "labels_loaded": labels_loaded,
            "official_test_queries_loaded": 0,
        })
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        if tracemalloc.is_tracing():
            tracemalloc.stop()
        runtime.director.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--native-library", type=Path, required=True)
    parser.add_argument("--python-abi-path", type=Path, required=True)
    parser.add_argument("--architecture", choices=("HLA", "HLB"), required=True)
    parser.add_argument("--condition", choices=("full_learning", "no_learning"), required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--run-kind", choices=("preflight", "pilot"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    os.environ["GFE_CORE_LIB"] = str(args.native_library)
    result = run_unit(
        args.source_root, args.manifest, args.protocol, args.native_library,
        args.python_abi_path, args.architecture, args.condition, args.seed,
        args.output, args.run_kind,
    )
    print(json.dumps({
        "run_key": result["run_key"],
        "status": result["status"],
        "run_kind": result["run_kind"],
        "lane_a": (
            None if result["lane_a_observed_state"] is None else {
                "answer_exact_match": result["lane_a_observed_state"]["answer_exact_match"],
                "coverage": result["lane_a_observed_state"]["forecast_coverage"],
                "witness_recall": result["lane_a_observed_state"]["support_witness_recall"],
                "false_witness_rate": result["lane_a_observed_state"]["false_witness_rate"],
            }
        ),
        "resource_gate": result["resource_gate"]["within_active_limits"],
        "deferred_resource_checks": result["resource_gate"]["deferred_checks"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
