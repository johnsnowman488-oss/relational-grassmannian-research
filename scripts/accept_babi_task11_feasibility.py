#!/usr/bin/env python3
"""Validate the Task 11 Wave 2 four-unit evidence package without tuning gates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


PROTOCOL_ID = "HLG-BABI-TASK11-ARCHITECTURE-FEASIBILITY-v1.0"
EXPECTED_CONDITIONS = {
    ("HLA", "full_learning"),
    ("HLA", "no_learning"),
    ("HLB", "full_learning"),
    ("HLB", "no_learning"),
}


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _verify_payload_checksums(unit_dir: Path) -> None:
    checksum_path = unit_dir / "sha256sums.txt"
    if not checksum_path.is_file():
        raise ValueError(f"{unit_dir}: checksum manifest is missing")
    listed = set()
    for line in checksum_path.read_text(encoding="utf-8").splitlines():
        if "  " not in line:
            raise ValueError(f"{unit_dir}: malformed checksum row")
        expected, name = line.split("  ", 1)
        target = unit_dir / name
        if name in {"sha256sums.txt", "per-run-metrics.json"} or not target.is_file():
            raise ValueError(f"{unit_dir}: checksum refers to an invalid artifact {name}")
        import hashlib
        if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
            raise ValueError(f"{unit_dir}: artifact checksum mismatch for {name}")
        listed.add(name)
    actual = {
        path.name for path in unit_dir.iterdir()
        if path.is_file() and path.name not in {"sha256sums.txt", "per-run-metrics.json"}
    }
    if listed != actual:
        raise ValueError(f"{unit_dir}: checksum manifest does not cover the complete payload")


def _read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        raise ValueError(f"missing evidence journal: {path.name}")
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _assert_unit_integrity(unit_dir: Path, metrics: dict, manifest: dict,
                           *, is_preflight: bool) -> dict | None:
    if metrics.get("status") != "COMPLETE":
        raise ValueError(f"{metrics.get('run_key')}: unit did not complete resource/integrity gates")
    if metrics.get("source_sha256") != manifest["source"]["sha256"]:
        raise ValueError("unit source fingerprint differs from frozen manifest")
    if metrics.get("protocol_sha256") != manifest["protocol_sha256"]:
        raise ValueError("unit protocol fingerprint differs from frozen manifest")
    if metrics.get("manifest_sha256") != manifest["manifest_sha256"]:
        raise ValueError("unit manifest fingerprint differs from frozen manifest")
    if metrics.get("native_commit") != manifest["native_dependency"]["commit"]:
        raise ValueError("unit native dependency commit differs from manifest")
    if metrics.get("native_library_sha256") != manifest["native_dependency"]["library_sha256"]:
        raise ValueError("unit native library hash differs from manifest")
    if metrics.get("temporal_credit_mode") != "eager":
        raise ValueError("unit temporal-credit mode differs from frozen eager reference")
    if metrics.get("seed") != 953110:
        raise ValueError("unit seed is not the fresh Wave 2 seed")
    if metrics.get("validation_queries") != 1000:
        raise ValueError("unit did not complete exactly 1,000 validation predictions")
    if metrics.get("learner_labels_loaded") != 0:
        raise ValueError("learner-side label leakage detected")
    if metrics.get("official_test_queries_loaded") != 0:
        raise ValueError("official test was opened")
    if metrics.get("confirmatory_labels_loaded") != 0:
        raise ValueError("confirmatory labels were opened")
    if metrics.get("validation_parameter_updates") != 0:
        raise ValueError("validation changed fit model parameters")
    if metrics.get("checkpoint_exact_match") is not True:
        raise ValueError("fresh-runtime checkpoint restoration was not exact")
    if metrics.get("transaction_rollback", {}).get("exact_match") is not True:
        raise ValueError("learning transaction rollback was not exact")
    if metrics.get("deterministic_continuation", {}).get("deterministic_exact_match") is not True:
        raise ValueError("deterministic continuation/replay did not match exactly")
    if metrics.get("resource_gate", {}).get("within_active_limits") is not True:
        raise ValueError("an active task-solving operational safeguard was exceeded")

    config = _load(unit_dir / "per-run-config.json")
    if config.get("run_key") != metrics.get("run_key"):
        raise ValueError("per-run configuration and metric run keys differ")
    if config.get("architecture") != metrics.get("architecture"):
        raise ValueError("per-run configuration and metric architecture differ")
    if config.get("condition") != metrics.get("condition"):
        raise ValueError("per-run configuration and metric condition differ")
    if config.get("learning_enabled_during_fit") != (metrics.get("condition") == "full_learning"):
        raise ValueError("per-run learning provenance differs from the run condition")
    if config.get("learning_enabled_during_validation") is not False:
        raise ValueError("validation learning must remain disabled")
    if config.get("seed") != metrics.get("seed"):
        raise ValueError("per-run configuration and metric seed differ")
    checkpoint = _load(unit_dir / "checkpoint-audit.json")
    if checkpoint.get("checkpoint_exact_match") is not True:
        raise ValueError("checkpoint audit does not confirm exact restore")
    if checkpoint.get("transaction_rollback", {}).get("exact_match") is not True:
        raise ValueError("checkpoint audit does not confirm exact transaction rollback")
    if checkpoint.get("deterministic_continuation", {}).get("deterministic_exact_match") is not True:
        raise ValueError("checkpoint audit does not confirm deterministic continuation")

    prediction_rows = _read_jsonl(unit_dir / "prediction-journal.jsonl")
    witness_rows = _read_jsonl(unit_dir / "witness-audit.jsonl")
    expected_query_ids = manifest["validation"]["query_ids"]
    observed_query_ids = [row.get("query_id") for row in prediction_rows]
    witness_query_ids = [row.get("query_id") for row in witness_rows]
    if observed_query_ids != expected_query_ids or len(set(observed_query_ids)) != 1000:
        raise ValueError("prediction journal query ordering or population differs from manifest")
    if witness_query_ids != expected_query_ids or len(witness_query_ids) != 1000:
        raise ValueError("witness audit query ordering or population differs from manifest")
    query_story = dict(zip(
        manifest["validation"]["query_ids"],
        manifest["validation"]["query_story_ids"],
    ))
    event_story = dict(zip(
        manifest["validation"]["event_ids"],
        manifest["validation"]["event_story_ids"],
    ))
    if len(query_story) != 1000 or len(event_story) != len(manifest["validation"]["event_ids"]):
        raise ValueError("manifest validation identity maps contain duplicate IDs")
    witness_by_query = {row["query_id"]: row for row in witness_rows}
    for row in prediction_rows:
        query_id = row["query_id"]
        if row.get("story_id") != query_story.get(query_id):
            raise ValueError("prediction query is assigned to the wrong validation story")
        witness = witness_by_query[query_id]
        for lane in ("observed_state", "learned_prediction"):
            if lane not in row or "gold_answer" in row[lane]:
                raise ValueError("prediction lane is missing or contains evaluator label material")
            if lane == "observed_state":
                witness_key = "observed_state_witness_event_ids"
                grounding_key = "observed_state_grounding_event_ids"
            else:
                witness_key = "learned_witness_event_ids"
                grounding_key = "learned_grounding_event_ids"
            if witness.get(witness_key) != row[lane].get("witness_event_ids", []):
                raise ValueError("witness audit does not match the prediction journal")
            if witness.get(grounding_key) != row[lane].get("grounding_event_ids", []):
                raise ValueError("grounding audit does not match the prediction journal")
            for field in ("witness_event_ids", "grounding_event_ids"):
                event_ids = row[lane].get(field, ())
                if not set(event_ids) <= set(event_story):
                    raise ValueError("prediction references a source event outside validation")
                if any(event_story[event_id] != row["story_id"] for event_id in event_ids):
                    raise ValueError("prediction used witness/grounding from another story")
            for diagnostic in row[lane].get("grounding_diagnostics", ()):
                event_id = diagnostic.get("event_id")
                if event_id not in event_story or event_story[event_id] != row["story_id"]:
                    raise ValueError("grounding diagnostic references an event outside its validation story")
    _verify_payload_checksums(unit_dir)

    lane_a = metrics.get("lane_a_observed_state")
    lane_b = metrics.get("lane_b_learned_prediction")
    if is_preflight:
        if metrics.get("run_kind") != "preflight":
            raise ValueError("resource-preflight artifact has the wrong run kind")
        if (metrics.get("architecture"), metrics.get("condition")) != ("HLB", "full_learning"):
            raise ValueError("resource preflight must be the dedicated HLB/full-learning workload")
        if metrics.get("validation_evaluator_labels_opened_after_predictions") != 0:
            raise ValueError("resource preflight opened evaluator labels")
        if lane_a is not None or lane_b is not None:
            raise ValueError("resource preflight must not score predictions")
    else:
        if metrics.get("run_kind") != "pilot":
            raise ValueError("pilot artifact has the wrong run kind")
        if metrics.get("validation_evaluator_labels_opened_after_predictions") != 1000:
            raise ValueError("pilot did not open exactly the 1,000 validation labels after prediction")
        if not isinstance(lane_a, dict) or not isinstance(lane_b, dict):
            raise ValueError("pilot must report separate Lane A and Lane B evaluations")
        lane_c = metrics.get("lane_c_independent_baselines")
        if not isinstance(lane_c, dict) or lane_c.get("label_scoring_enabled") is not True:
            raise ValueError("pilot must preserve the independent Lane C baseline evaluation")
        task11_baselines = lane_c.get("task_results", {}).get("11", {})
        if set(task11_baselines) != {"nearest-compatible-antecedent", "recency-only"}:
            raise ValueError("Lane C must contain both frozen independent Task 11 baselines")
        if any(row.get("queries") != 1000 or row.get("labels_scored") != 1000
               for row in task11_baselines.values()):
            raise ValueError("Lane C baseline population differs from the frozen 1,000-query validation set")
        if lane_a.get("query_count") != 1000 or lane_b.get("query_count") != 1000:
            raise ValueError("Lane A/B validation query counts differ from 1,000")
        if lane_a.get("coreference_edge_metrics", {}).get("status") != "NOT_INDEPENDENTLY_EVALUABLE":
            raise ValueError("pilot exceeds official Task 11 coreference label claim ceiling")
        if lane_b.get("coreference_edge_metrics", {}).get("status") != "NOT_INDEPENDENTLY_EVALUABLE":
            raise ValueError("Lane B exceeds official Task 11 coreference label claim ceiling")
        return task11_baselines
    return None


def lane_a_acceptance(evaluation: dict) -> dict:
    checks = {
        "answer_exact_match": evaluation.get("answer_exact_match") == 1.0,
        "support_witness_recall": evaluation.get("support_witness_recall") == 1.0,
        "false_witness_rate": evaluation.get("false_witness_rate") == 0.0,
        "coverage": evaluation.get("forecast_coverage") == 1.0,
        "witness_recovery": evaluation.get("witness_recovery_mismatch_count") == 0,
        "unwitnessed_answers": evaluation.get("unwitnessed_answer_count") == 0,
    }
    return {"passed": all(checks.values()), "checks": checks}


def accept(manifest_path: Path, run_root: Path, output_path: Path) -> dict:
    manifest = _load(manifest_path)
    if manifest.get("protocol_id") != PROTOCOL_ID:
        raise ValueError("acceptance manifest is not Task 11 feasibility protocol v1.0")
    if manifest.get("source", {}).get("official_test_member_loaded") is not False:
        raise ValueError("manifest indicates official-test access")
    if len(manifest.get("pilot_units", ())) != 4:
        raise ValueError("Wave 2 pilot manifest must contain exactly four fresh units")

    found = {}
    for metrics_path in run_root.rglob("per-run-metrics.json"):
        metrics = _load(metrics_path)
        key = metrics.get("run_key")
        if not key:
            raise ValueError(f"missing run_key in {metrics_path}")
        if key in found:
            raise ValueError(f"duplicate Wave 2 run artifact: {key}")
        found[key] = (metrics_path.parent, metrics)

    preflight_key = manifest["resource_preflight"]["run_key"]
    preflight = None
    if preflight_key in found:
        preflight_dir, preflight = found[preflight_key]
        _assert_unit_integrity(preflight_dir, preflight, manifest, is_preflight=True)

    expected = {
        (row["architecture"], row["condition"]): row["run_key"]
        for row in manifest["pilot_units"]
    }
    if set(expected) != EXPECTED_CONDITIONS:
        raise ValueError("pilot run matrix differs from frozen four-unit HLA/HLB design")
    summaries = []
    task11_baselines = None
    lane_a_all_passed = True
    for combination in sorted(EXPECTED_CONDITIONS):
        key = expected[combination]
        if key not in found:
            raise ValueError(f"missing pilot unit {key}")
        unit_dir, metrics = found[key]
        unit_baselines = _assert_unit_integrity(
            unit_dir, metrics, manifest, is_preflight=False
        )
        if task11_baselines is None:
            task11_baselines = unit_baselines
        elif unit_baselines != task11_baselines:
            raise ValueError("Lane C independent baselines differ across matched pilot units")
        if (metrics["architecture"], metrics["condition"]) != combination:
            raise ValueError(f"{key}: architecture/condition differs from manifest")
        config = _load(unit_dir / "per-run-config.json")
        if config.get("run_key") != key:
            raise ValueError(f"{key}: per-run-config identity mismatch")
        lane_a = lane_a_acceptance(metrics["lane_a_observed_state"])
        lane_a_all_passed = lane_a_all_passed and lane_a["passed"]
        lane_b = metrics["lane_b_learned_prediction"]
        summaries.append({
            "run_key": key,
            "architecture": combination[0],
            "condition": combination[1],
            "lane_a_observed_state": {
                "answer_exact_match": metrics["lane_a_observed_state"]["answer_exact_match"],
                "coverage": metrics["lane_a_observed_state"]["forecast_coverage"],
                "support_witness_recall": metrics["lane_a_observed_state"]["support_witness_recall"],
                "false_witness_rate": metrics["lane_a_observed_state"]["false_witness_rate"],
                "unwitnessed_answer_count": metrics["lane_a_observed_state"]["unwitnessed_answer_count"],
                **lane_a,
            },
            "lane_b_learned_prediction": {
                "answer_exact_match": lane_b["answer_exact_match"],
                "coverage": lane_b["forecast_coverage"],
                "support_witness_recall": lane_b["support_witness_recall"],
                "false_witness_rate": lane_b["false_witness_rate"],
                "abstention_rate": lane_b["abstention_rate"],
            },
            "lane_c_independent_baselines": task11_baselines,
            "elapsed_seconds": metrics["elapsed_seconds"],
            "resource_gate": metrics["resource_gate"],
        })

    expected_keys = set(expected.values()) | ({preflight_key} if preflight is not None else set())
    extra = set(found) - expected_keys
    if extra:
        raise ValueError(f"unexpected run identities in Wave 2 evidence package: {sorted(extra)}")

    report = {
        "schema": "HLG-BABI-TASK11-WAVE2-ACCEPTANCE-v1",
        "status": "COMPLETE_EVIDENCE",
        "protocol_id": PROTOCOL_ID,
        "manifest_sha256": manifest["manifest_sha256"],
        "source_sha256": manifest["source"]["sha256"],
        "native_commit": manifest["native_dependency"]["commit"],
        "native_library_sha256": manifest["native_dependency"]["library_sha256"],
        "seed": 953110,
        "preflight": (
            None if preflight is None else {
                "run_key": preflight_key,
                "status": preflight["status"],
                "elapsed_seconds": preflight["elapsed_seconds"],
                "resource_gate": preflight["resource_gate"],
                "labels_loaded": preflight["validation_evaluator_labels_opened_after_predictions"],
            }
        ),
        "pilot_unit_count": len(summaries),
        "pilot_units": summaries,
        "lane_a_all_four_units_pass": lane_a_all_passed,
        "scientific_decision": (
            "LANE_A_FEASIBILITY_PASS"
            if lane_a_all_passed else "LANE_A_FEASIBILITY_FAIL"
        ),
        "lane_b_interpretation": (
            "Learned prediction is a separate diagnostic lane. It does not substitute "
            "for Lane A and official labels do not independently score coreference edges."
        ),
        "frozen_lane_a_criteria": {
            "answer_exact_match": 1.0,
            "support_witness_recall": 1.0,
            "false_witness_rate": 0.0,
            "coverage": 1.0,
            "witness_recovery_mismatch_count": 0,
            "unwitnessed_answer_count": 0,
        },
        "claim_boundary": manifest["claim_boundary"],
        "confirmatory_or_official_test_access": False,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = accept(args.manifest, args.run_root, args.output)
    print(json.dumps({
        "status": report["status"],
        "scientific_decision": report["scientific_decision"],
        "lane_a_all_four_units_pass": report["lane_a_all_four_units_pass"],
        "pilot_unit_count": report["pilot_unit_count"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
