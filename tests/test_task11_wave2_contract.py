from pathlib import Path
from types import SimpleNamespace
import inspect
import json

import pytest

from rgm.experiments.babi_task11_prediction import predict_task11_from_observed_state
from rgm.leptograph.m4.observations import (
    ConservativeMentionGrounder,
    MentionObservation,
    ObservedStateLedger,
    ObservedStateRecord,
)
from scripts.prepare_babi_task11_feasibility import (
    PILOT_UNITS,
    SEED,
    _validate_protocol_status,
    seeded_warm_online_split,
)
from scripts.verify_task11_protocol_approval import validate_protocol_approval




def test_wave2_manifest_accepts_only_recognised_protocol_statuses():
    _validate_protocol_status("**Status:** APPROVED\n")
    _validate_protocol_status("**Status:** NOT STARTED\n")
    with pytest.raises(ValueError, match="status section"):
        _validate_protocol_status("**Status:** DRAFT\n")
    with pytest.raises(ValueError, match="status section"):
        _validate_protocol_status("**Status:** APPROVED\n**Status:** NOT STARTED\n")


def test_wave2_run_matrix_is_four_fresh_matched_unit_identities():
    assert SEED == 953110
    keys = [row["run_key"] for row in PILOT_UNITS]
    assert len(keys) == len(set(keys)) == 4
    assert set((row["architecture"], row["condition"]) for row in PILOT_UNITS) == {
        ("HLA", "full_learning"),
        ("HLA", "no_learning"),
        ("HLB", "full_learning"),
        ("HLB", "no_learning"),
    }
    assert all("seed953110" in key and "wave2" in key for key in keys)
    assert all("953100" not in key and "953099" not in key for key in keys)


def test_wave2_warm_online_split_is_deterministic_disjoint_and_source_ordered():
    stories = [
        SimpleNamespace(story_id=f"story-{index}", events=(), queries=())
        for index in range(10)
    ]
    warm_a, online_a = seeded_warm_online_split(stories)
    warm_b, online_b = seeded_warm_online_split(stories)
    assert [row.story_id for row in warm_a] == [row.story_id for row in warm_b]
    assert [row.story_id for row in online_a] == [row.story_id for row in online_b]
    assert len(warm_a) == 8
    assert len(online_a) == 2
    assert set(row.story_id for row in warm_a).isdisjoint(
        row.story_id for row in online_a
    )
    positions = {row.story_id: index for index, row in enumerate(stories)}
    assert [positions[row.story_id] for row in warm_a] == sorted(positions[row.story_id] for row in warm_a)
    assert [positions[row.story_id] for row in online_a] == sorted(positions[row.story_id] for row in online_a)


def test_common_grounder_handles_multiple_entities_without_cross_binding():
    result = ConservativeMentionGrounder.resolve((
        MentionObservation("m1", "Mary", False, 1, "s#line=1", "female"),
        MentionObservation("m2", "John", False, 2, "s#line=2", "male"),
        MentionObservation("m3", "she", True, 3, "s#line=3", "female"),
        MentionObservation("m4", "he", True, 4, "s#line=4", "male"),
    ))
    assert [(row.event_id, row.entity_id) for row in result.bindings] == [
        ("m1", "mary"), ("m2", "john"), ("m3", "mary"), ("m4", "john"),
    ]
    assert result.unresolved == ()


def test_common_grounder_rejects_future_or_duplicate_mention_identity():
    with pytest.raises(ValueError, match="source-time order"):
        ConservativeMentionGrounder.resolve((
            MentionObservation("m1", "Mary", False, 3, "s#line=3", "female"),
            MentionObservation("m2", "she", True, 2, "s#line=2", "female"),
        ))
    with pytest.raises(ValueError, match="duplicate mention event"):
        ConservativeMentionGrounder.resolve((
            MentionObservation("m1", "Mary", False, 1, "s#line=1", "female"),
            MentionObservation("m1", "she", True, 2, "s#line=2", "female"),
        ))


def test_observed_state_predictor_is_learner_and_label_independent_by_contract():
    signature = inspect.signature(predict_task11_from_observed_state)
    assert list(signature.parameters) == ["story", "query"]
    source = inspect.getsource(predict_task11_from_observed_state)
    assert "GoldLabel" not in source
    assert "adapter." not in source
    assert "predict_task11(" not in source
    assert "nearest-compatible" not in source
    assert "recency-only" not in source


def test_observed_state_ledger_rejects_duplicate_story_event_and_preserves_story_scope():
    first = ObservedStateRecord("story-a", "mary", "kitchen", 1, "m1", "a#line=1")
    ledger = ObservedStateLedger((first,))
    with pytest.raises(ValueError, match="duplicate source event"):
        ledger.append(first)
    ledger.append(ObservedStateRecord(
        "story-b", "mary", "office", 1, "m1", "b#line=1",
    ))
    assert ledger.retrieve("story-a", "mary", cutoff=2).value == "kitchen"
    assert ledger.retrieve("story-b", "mary", cutoff=2).value == "office"


def test_frozen_lane_a_thresholds_are_not_relaxed_or_reweighted():
    from scripts.accept_babi_task11_feasibility import lane_a_acceptance

    passed = lane_a_acceptance({
        "answer_exact_match": 1.0,
        "support_witness_recall": 1.0,
        "false_witness_rate": 0.0,
        "forecast_coverage": 1.0,
        "witness_recovery_mismatch_count": 0,
        "unwitnessed_answer_count": 0,
    })
    assert passed["passed"] is True

    failed = lane_a_acceptance({
        "answer_exact_match": 0.999,
        "support_witness_recall": 1.0,
        "false_witness_rate": 0.0,
        "forecast_coverage": 1.0,
        "witness_recovery_mismatch_count": 0,
        "unwitnessed_answer_count": 0,
    })
    assert failed["passed"] is False
    assert failed["checks"]["answer_exact_match"] is False


def test_common_grounder_accepts_finite_runtime_clock_ticks():
    result = ConservativeMentionGrounder.resolve((
        MentionObservation("m1", "Mary", False, 1.0, "s#line=1", "female"),
        MentionObservation("m2", "she", True, 2.0, "s#line=2", "female"),
    ))
    assert [row.entity_id for row in result.bindings] == ["mary", "mary"]



def test_wave2_workflow_requires_dispatch_or_one_shot_authorized_push():
    workflow = Path(".github/workflows/task11-wave2-feasibility.yml").read_text()
    protocol = Path(
        "docs/experiments/HLG_BABI_TASK11_ARCHITECTURE_FEASIBILITY_v1_0.md"
    ).read_text()
    assert "authorize_pilot:" in workflow
    assert "default: true" in workflow
    assert "run_resource_preflight:" in workflow
    assert "default: false" in workflow
    assert "github.event_name == 'workflow_dispatch' && inputs.authorize_pilot" in workflow
    assert "github.event_name == 'push'" in workflow
    assert "github.ref_name == 'research/task11-wave2-observed-state-v1'" in workflow
    assert "contains(github.event.head_commit.message, '[wave2-pilot]')" in workflow
    assert "AUTHORIZE_PILOT: ${{ (github.event_name == 'workflow_dispatch' && inputs.authorize_pilot)" in workflow
    assert "python scripts/verify_task11_protocol_approval.py" in workflow
    assert "grep -Fqx '**Status:** APPROVED'" not in workflow
    assert "needs.pilot-units.result == 'success'" in workflow
    assert "**Status:** APPROVED" in protocol
    assert "needs: [prepare, build-native]" in workflow
    assert "needs: [prepare, resource-preflight, build-native]" not in workflow
    for required_path in (
        "src/rgm/experiments/babi_expansion_adapters.py",
        "tests/test_task11_observed_state.py",
        "tests/test_babi_expansion_adapters.py",
        "tests/test_babi_task11_prediction.py",
        "tests/test_babi_task11_prediction_integration.py",
    ):
        assert workflow.count(required_path) == 2
    assert "timeout-minutes: 240" in workflow

def test_wave2_runner_records_condition_specific_learning_and_three_hour_stop():
    runner = Path("scripts/run_babi_task11_feasibility_unit.py").read_text()
    acceptance = Path("scripts/accept_babi_task11_feasibility.py").read_text()
    assert "UNIT_STOP_SECONDS = 10800" in runner
    assert "from rgm.experiments.babi_expansion_baselines import evaluate_baselines" in runner
    assert '"lane_c_independent_baselines": evaluation_baselines' in runner
    assert '"grounding_diagnostics": list(observed.grounding_diagnostics)' in runner
    assert 'pilot must preserve the independent Lane C baseline evaluation' in acceptance
    assert '"learning_enabled_during_fit": condition != "no_learning"' in runner
    assert 'config.get("learning_enabled_during_fit") != (metrics.get("condition") == "full_learning")' in acceptance
    assert 'config.get("learning_enabled_during_validation") is not False' in acceptance




def test_aggregate_acceptance_returns_and_cross_checks_lane_c_baselines():
    source = Path("scripts/accept_babi_task11_feasibility.py").read_text()
    assert "return task11_baselines" in source
    assert "task11_baselines = None" in source
    assert "unit_baselines = _assert_unit_integrity(" in source
    assert "elif unit_baselines != task11_baselines:" in source
    assert '"lane_c_independent_baselines": task11_baselines' in source

def test_aggregate_acceptance_builds_report_from_all_four_validated_unit_baselines(tmp_path, monkeypatch):
    import scripts.accept_babi_task11_feasibility as acceptance

    baseline = {
        "nearest-compatible-antecedent": {"queries": 1000, "labels_scored": 1000, "exact_match": 1.0},
        "recency-only": {"queries": 1000, "labels_scored": 1000, "exact_match": 0.704},
    }
    combinations = [
        ("HLA", "full_learning"), ("HLA", "no_learning"),
        ("HLB", "full_learning"), ("HLB", "no_learning"),
    ]
    manifest = {
        "protocol_id": "HLG-BABI-TASK11-ARCHITECTURE-FEASIBILITY-v1.0",
        "source": {"official_test_member_loaded": False, "sha256": "source-hash"},
        "manifest_sha256": "manifest-hash",
        "native_dependency": {"commit": "native-commit", "library_sha256": "native-hash"},
        "resource_preflight": {"run_key": "task11-resource-preflight-not-included"},
        "claim_boundary": {"coreference_edges": "not independently evaluable"},
        "pilot_units": [],
    }
    run_root = tmp_path / 'units'
    for architecture, condition in combinations:
        run_key = f"task11-wave2-{architecture}-{condition}-seed953110"
        manifest["pilot_units"].append({"architecture": architecture, "condition": condition, "run_key": run_key})
        unit_dir = run_root / run_key
        unit_dir.mkdir(parents=True)
        metrics = {
            "run_key": run_key, "architecture": architecture, "condition": condition,
            "lane_a_observed_state": {
                "query_count": 1000, "answer_exact_match": 1.0,
                "forecast_coverage": 1.0, "support_witness_recall": 1.0,
                "false_witness_rate": 0.0, "witness_recovery_mismatch_count": 0,
                "unwitnessed_answer_count": 0,
            },
            "lane_b_learned_prediction": {
                "answer_exact_match": 0.03, "forecast_coverage": 0.03,
                "support_witness_recall": 0.03, "false_witness_rate": 0.0,
                "abstention_rate": 0.97, "query_count": 1000,
            },
            "lane_c_independent_baselines": {"label_scoring_enabled": True, "task_results": {"11": baseline}},
            "elapsed_seconds": 100.0, "resource_gate": {"within_active_limits": True},
        }
        (unit_dir / "per-run-metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
        (unit_dir / "per-run-config.json").write_text(json.dumps({"run_key": run_key}), encoding="utf-8")
    manifest_path = tmp_path / 'manifest.json'
    manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
    monkeypatch.setattr(
        acceptance,
        '_assert_unit_integrity',
        lambda unit_dir, metrics, manifest, *, is_preflight: metrics["lane_c_independent_baselines"]["task_results"]["11"],
    )
    report_path = tmp_path / 'acceptance.json'
    report = acceptance.accept(manifest_path, run_root, report_path)
    assert report['pilot_unit_count'] == 4
    assert report['lane_a_all_four_units_pass'] is True
    assert all(row['lane_c_independent_baselines'] == baseline for row in report['pilot_units'])
    assert json.loads(report_path.read_text())['pilot_unit_count'] == 4

    altered_path = run_root / manifest['pilot_units'][-1]['run_key'] / 'per-run-metrics.json'
    altered = json.loads(altered_path.read_text())
    altered['lane_c_independent_baselines']['task_results']['11']['recency-only']['exact_match'] = 0.71
    altered_path.write_text(json.dumps(altered), encoding='utf-8')
    with pytest.raises(ValueError, match='Lane C independent baselines differ across matched pilot units'):
        acceptance.accept(manifest_path, run_root, report_path)

def test_wave2_memory_ceilings_are_recorded_but_deferred_from_task_acceptance():
    runner = Path("scripts/run_babi_task11_feasibility_unit.py").read_text()
    acceptance = Path("scripts/accept_babi_task11_feasibility.py").read_text()
    assert '"within_active_limits": all(active_checks.values())' in runner
    assert '"deferred_checks": deferred_checks' in runner
    assert 'metrics["resource_gate"]["active_checks"]["artifact_bytes"] = final_bytes <= ARTIFACT_LIMIT_BYTES' in runner
    assert 'metrics.get("resource_gate", {}).get("within_active_limits") is not True' in acceptance
    assert 'metrics.get("resource_gate", {}).get("within_limits") is not True' not in acceptance


def test_wave2_four_unit_acceptance_does_not_require_separate_resource_preflight():
    acceptance = Path("scripts/accept_babi_task11_feasibility.py").read_text()
    assert 'preflight = None' in acceptance
    assert 'if preflight_key in found:' in acceptance
    assert 'required separate resource-preflight artifact is missing' not in acceptance
    assert 'None if preflight is None else {' in acceptance

def test_pilot_authorization_requires_exactly_one_approved_protocol_status(tmp_path):
    protocol = tmp_path / "protocol.md"
    protocol.write_text("**Status:** APPROVED  \n", encoding="utf-8")
    validate_protocol_approval(protocol)

    protocol.write_text("**Status:** DRAFT\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="exactly one APPROVED"):
        validate_protocol_approval(protocol)

    protocol.write_text(
        "**Status:** APPROVED\n**Status:** APPROVED\n",
        encoding="utf-8",
    )
    with pytest.raises(SystemExit, match="exactly one APPROVED"):
        validate_protocol_approval(protocol)
