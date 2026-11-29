from pathlib import Path
from types import SimpleNamespace
import inspect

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
    assert "python - <<'PY'" in workflow
    assert 'statuses != ["**Status:** APPROVED"]' in workflow
    assert "expected one APPROVED protocol status" in workflow
    assert "grep -Fqx '**Status:** APPROVED'" not in workflow
    assert "needs.pilot-units.result == 'success'" in workflow
    assert "**Status:** APPROVED" in protocol
    assert "needs: [prepare, build-native]" in workflow
    assert "needs: [prepare, resource-preflight, build-native]" not in workflow
    assert "timeout-minutes: 240" in workflow

def test_wave2_runner_records_condition_specific_learning_and_three_hour_stop():
    runner = Path("scripts/run_babi_task11_feasibility_unit.py").read_text()
    acceptance = Path("scripts/accept_babi_task11_feasibility.py").read_text()
    assert "UNIT_STOP_SECONDS = 10800" in runner
    assert '"learning_enabled_during_fit": condition != "no_learning"' in runner
    assert 'config.get("learning_enabled_during_fit") != (metrics.get("condition") == "full_learning")' in acceptance
    assert 'config.get("learning_enabled_during_validation") is not False' in acceptance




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
" in workflow
    assert "grep -Fqx '**Status:** APPROVED'" not in workflow
    assert "needs.pilot-units.result == 'success'" in workflow
    assert "**Status:** APPROVED" in protocol
    assert "needs: [prepare, build-native]" in workflow
    assert "needs: [prepare, resource-preflight, build-native]" not in workflow
    assert "timeout-minutes: 240" in workflow

def test_wave2_runner_records_condition_specific_learning_and_three_hour_stop():
    runner = Path("scripts/run_babi_task11_feasibility_unit.py").read_text()
    acceptance = Path("scripts/accept_babi_task11_feasibility.py").read_text()
    assert "UNIT_STOP_SECONDS = 10800" in runner
    assert '"learning_enabled_during_fit": condition != "no_learning"' in runner
    assert 'config.get("learning_enabled_during_fit") != (metrics.get("condition") == "full_learning")' in acceptance
    assert 'config.get("learning_enabled_during_validation") is not False' in acceptance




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
