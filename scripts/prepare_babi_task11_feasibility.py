#!/usr/bin/env python3
"""Freeze the independent Task 11 Wave 2 feasibility inputs and four run keys."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

from rgm.experiments.babi_expansion_adapters import parse_expansion_source
from rgm.experiments.babi_expansion_preflight import _fit_validation_split


TASK11_TRAIN = "qa11_basic-coreference_train.txt"
SEED = 953110
WARM_ONLINE_SEED = "HLG-BABI-TASK11-WAVE2-WARM-ONLINE-v1"
WARM_FRACTION = 0.80
NATIVE_COMMIT = "48228f8c326c0e8546855eb898d374453d705b77"
FEATURE_DIMS = [3, 3, 3]
SOE_DT = 0.01
TOP_DOWN_GAIN = 1.0
HLB_CAPACITY = 262144
ELIGIBILITY_CAPACITY = 131072
PILOT_UNITS = tuple(
    {
        "run_key": f"task11-wave2-{architecture}-{condition}-seed{SEED}",
        "task_id": 11,
        "architecture": architecture,
        "condition": condition,
        "seed": SEED,
    }
    for architecture in ("HLA", "HLB")
    for condition in ("full_learning", "no_learning")
)
PREFLIGHT = {
    "run_key": f"task11-wave2-resource-preflight-HLB-full_learning-seed{SEED}",
    "task_id": 11,
    "architecture": "HLB",
    "condition": "full_learning",
    "seed": SEED,
    "not_a_pilot_unit": True,
}


def _canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _sha_bytes(value: bytes) -> str:
    return sha256(value).hexdigest()


def _sha_file(path: Path) -> str:
    return _sha_bytes(path.read_bytes())


def _validate_protocol_status(protocol_text: str) -> None:
    """Accept the frozen draft state and the explicitly approved pilot state."""
    statuses = [
        line.strip() for line in protocol_text.splitlines()
        if line.strip().startswith("**Status:**")
    ]
    if len(statuses) != 1 or statuses[0] not in {
        "**Status:** NOT STARTED",
        "**Status:** APPROVED",
    }:
        raise ValueError("canonical protocol status section is not recognised")


def _phase(stories) -> dict:
    story_ids = [story.story_id for story in stories]
    query_ids = [query.query_id for story in stories for query in story.queries]
    event_ids = [event.event_id for story in stories for event in story.events]
    query_story_ids = [story.story_id for story in stories for _query in story.queries]
    event_story_ids = [story.story_id for story in stories for _event in story.events]
    return {
        "story_ids": story_ids,
        "query_ids": query_ids,
        "event_ids": event_ids,
        "query_story_ids": query_story_ids,
        "event_story_ids": event_story_ids,
        "story_count": len(story_ids),
        "query_count": len(query_ids),
        "event_count": sum(len(story.events) for story in stories),
        "story_ids_sha256": _sha_bytes("\n".join(story_ids).encode()),
        "query_ids_sha256": _sha_bytes("\n".join(query_ids).encode()),
        "event_ids_sha256": _sha_bytes("\n".join(event_ids).encode()),
        "query_story_ids_sha256": _sha_bytes("\n".join(query_story_ids).encode()),
        "event_story_ids_sha256": _sha_bytes("\n".join(event_story_ids).encode()),
    }


def seeded_warm_online_split(fit_stories, seed: int = SEED):
    """Deterministic, whole-story 80/20 split with source order retained."""
    ranked = sorted(
        fit_stories,
        key=lambda story: sha256(
            f"{WARM_ONLINE_SEED}:{seed}:11:{story.story_id}".encode()
        ).digest(),
    )
    warm_count = int(len(fit_stories) * WARM_FRACTION + 0.5)
    warm_ids = {story.story_id for story in ranked[:warm_count]}
    warm = [story for story in fit_stories if story.story_id in warm_ids]
    online = [story for story in fit_stories if story.story_id not in warm_ids]
    warm_ids_out = {story.story_id for story in warm}
    online_ids = {story.story_id for story in online}
    if (not warm or not online or warm_ids_out & online_ids
            or warm_ids_out | online_ids != {story.story_id for story in fit_stories}):
        raise AssertionError("invalid Wave 2 whole-story warm/online split")
    return warm, online


def build_manifest(source_root: Path, protocol_path: Path,
                   native_library_path: Path, output_root: Path) -> dict:
    source_path = source_root / TASK11_TRAIN
    if not source_path.is_file():
        raise FileNotFoundError(source_path)
    if not native_library_path.is_file():
        raise FileNotFoundError(native_library_path)
    protocol_text = protocol_path.read_text(encoding="utf-8")
    protocol_id = "HLG-BABI-TASK11-ARCHITECTURE-FEASIBILITY-v1.0"
    required_protocol_clauses = (
        "# Task 11 Architecture Feasibility Protocol v1.0",
        protocol_id,
        "Task 11 only; HLA and HLB remain paired",
        "10,800 seconds (three hours) per unit",
        "Answer exact match | 1.000 (1,000/1,000)",
        "Support-witness recall | 1.000",
        "False-witness rate | 0.000",
        "Coverage on answerable official validation queries | 1.000",
        "953110",
        "official test",
    )
    missing_clauses = [clause for clause in required_protocol_clauses
                       if clause not in protocol_text]
    if missing_clauses:
        raise ValueError(
            "Wave 2 must use the canonical Task 11 feasibility protocol v1.0; "
            f"missing clauses: {missing_clauses}"
        )
    _validate_protocol_status(protocol_text)

    stories, learner_labels = parse_expansion_source(
        source_path, task_id=11, split="train", include_labels=False,
    )
    if learner_labels:
        raise AssertionError("label-free source parsing unexpectedly returned labels")
    fit, validation = _fit_validation_split(stories, 11)
    counts = {
        "training_stories": len(stories),
        "training_queries": sum(len(s.queries) for s in stories),
        "fit_stories": len(fit),
        "fit_queries": sum(len(s.queries) for s in fit),
        "validation_stories": len(validation),
        "validation_queries": sum(len(s.queries) for s in validation),
    }
    expected = {
        "training_stories": 2000, "training_queries": 10000,
        "fit_stories": 1800, "fit_queries": 9000,
        "validation_stories": 200, "validation_queries": 1000,
    }
    if counts != expected:
        raise ValueError(f"Task 11 source counts differ from protocol v1.0: {counts}")

    warm, online = seeded_warm_online_split(fit)
    fit_ids = {s.story_id for s in fit}
    validation_ids = {s.story_id for s in validation}
    if fit_ids & validation_ids or fit_ids | validation_ids != {s.story_id for s in stories}:
        raise AssertionError("fit/validation partition overlap or omission")

    manifest = {
        "schema": "HLG-BABI-TASK11-WAVE2-FEASIBILITY-MANIFEST-v1",
        "protocol_id": protocol_id,
        "protocol_sha256": _sha_file(protocol_path),
        "source": {
            "member": TASK11_TRAIN,
            "sha256": _sha_file(source_path),
            "official_test_member_loaded": False,
        },
        "counts": counts,
        "fit": _phase(fit),
        "warm_start": _phase(warm),
        "online_adaptation": _phase(online),
        "validation": _phase(validation),
        "partition": {
            "seed": SEED,
            "seed_label": f"{WARM_ONLINE_SEED}:{SEED}",
            "warm_fraction": WARM_FRACTION,
            "unit": "whole story",
            "ordering": "SHA-256 ranked assignment; source order retained within each phase",
        },
        "pilot_units": list(PILOT_UNITS),
        "resource_preflight": PREFLIGHT,
        "native_dependency": {
            "repository": "johnsnowman488-oss/aberconics-framework",
            "commit": NATIVE_COMMIT,
            "library_sha256": _sha_file(native_library_path),
        },
        "runtime": {
            "soe_feature_dims": FEATURE_DIMS,
            "soe_dt": SOE_DT,
            "top_down_gain": TOP_DOWN_GAIN,
            "hlb_model_relation_capacity": HLB_CAPACITY,
            "eligibility_capacity": ELIGIBILITY_CAPACITY,
        },
        "evaluator_policy": {
            "learner_labels_loaded": 0,
            "official_test_queries_loaded": 0,
            "confirmatory_labels_loaded": 0,
            "validation_labels_opened_only_after_both_prediction_lanes_are_frozen": True,
        },
        "claim_boundary": (
            "Four-unit Task 11 architecture-feasibility pilot only; not learning "
            "generalisation, official-test performance, continual learning or scaling qualification."
        ),
    }
    manifest["manifest_sha256"] = _sha_bytes(_canonical(manifest))
    output_root.mkdir(parents=True, exist_ok=True)
    path = output_root / "task11-wave2-feasibility-manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest["manifest_file_sha256"] = _sha_file(path)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--native-library", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    manifest = build_manifest(
        args.source_root, args.protocol, args.native_library, args.output_root,
    )
    print(json.dumps({
        "status": "PASS",
        "manifest_sha256": manifest["manifest_sha256"],
        "source_sha256": manifest["source"]["sha256"],
        "native_library_sha256": manifest["native_dependency"]["library_sha256"],
        "counts": manifest["counts"],
        "pilot_units": [row["run_key"] for row in manifest["pilot_units"]],
        "resource_preflight": manifest["resource_preflight"]["run_key"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
