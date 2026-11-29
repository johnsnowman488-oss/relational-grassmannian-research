from types import SimpleNamespace

import pytest

from rgm.experiments.babi_expansion_adapters import (
    ExpansionQuery, ExpansionStory, Task11MentionEvent,
)
from rgm.experiments.babi_task11_prediction import (
    predict_task11_from_observed_state, predict_task11_from_learned_state,
)
from rgm.leptograph.m4.observations import MentionObservation


def _story():
    return ExpansionStory("task11/validation/story1", 11, (
        Task11MentionEvent("m1", "Mary", False, "kitchen", 1,
                           "validation#story=1#line=1", "female"),
        Task11MentionEvent("m2", "John", False, "garden", 2,
                           "validation#story=1#line=2", "male"),
        Task11MentionEvent("m3", "she", True, "office", 3,
                           "validation#story=1#line=3", "female"),
    ), ())


def test_observed_state_answers_without_any_learning_adapter():
    story = _story()
    query = ExpansionQuery("q1", 11, 4, "validation#4", entity="mary")
    result = predict_task11_from_observed_state(story, query)
    assert result.prediction.answer == "office"
    assert result.prediction.abstained is False
    assert result.prediction.witness_event_ids == ("m1", "m3")
    assert result.grounding_event_ids == ("m1", "m3")
    assert result.model_context is None
    assert len(result.model_fingerprint) == 64


def test_observed_state_is_independent_of_learned_transition_conflict():
    story = _story()
    query = ExpansionQuery("q1", 11, 4, "validation#4", entity="mary")
    observed = predict_task11_from_observed_state(story, query)
    learned = predict_task11_from_learned_state(
        SimpleNamespace(learning=SimpleNamespace(
            context_transitions=SimpleNamespace(
                predict=lambda key: "location:garden",
                snapshot=lambda: {},
            )
        )), story, query,
    )
    assert observed.prediction.answer == "office"
    assert learned.prediction.abstained is True
    assert learned.prediction.reason == "learned_transition_conflicts_with_story_evidence"


def test_observed_state_uses_source_discourse_marker_to_resolve_same_gender_names():
    story = ExpansionStory("task11/validation/discourse", 11, (
        Task11MentionEvent("m1", "Mary", False, "kitchen", 1,
                           "validation#story=3#line=1", "female"),
        Task11MentionEvent("m2", "Sandra", False, "garden", 2,
                           "validation#story=3#line=2", "female"),
        Task11MentionEvent("m3", "she", True, "office", 3,
                           "validation#story=3#line=3", "female", "then"),
    ), ())
    query = ExpansionQuery("q1", 11, 4, "validation#4", entity="sandra")
    result = predict_task11_from_observed_state(story, query)
    assert result.prediction.abstained is False
    assert result.prediction.answer == "office"
    assert result.prediction.witness_event_ids == ("m2", "m3")
    assert result.grounding_diagnostics == ()


def test_observed_state_respects_query_cutoff():
    story = _story()
    query = ExpansionQuery("q1", 11, 2, "validation#2", entity="mary")
    result = predict_task11_from_observed_state(story, query)
    assert result.prediction.answer == "kitchen"
    assert result.prediction.witness_event_ids == ("m1",)


def test_observed_state_does_not_cross_story_boundaries():
    story = ExpansionStory("task11/validation/story2", 11, (
        Task11MentionEvent("m1", "John", False, "garden", 1,
                           "validation#story=2#line=1", "male"),
    ), ())
    query = ExpansionQuery("q1", 11, 2, "validation#2", entity="mary")
    result = predict_task11_from_observed_state(story, query)
    assert result.prediction.abstained is True
    assert result.prediction.reason == "entity_has_no_unambiguous_story_binding"


def test_observed_state_abstains_on_later_ambiguous_pronoun():
    story = ExpansionStory("task11/validation/ambiguous", 11, (
        Task11MentionEvent("m1", "Mary", False, "kitchen", 1,
                           "validation#story=2#line=1", "female"),
        Task11MentionEvent("m2", "Sandra", False, "garden", 2,
                           "validation#story=2#line=2", "female"),
        Task11MentionEvent("m3", "she", True, "office", 3,
                           "validation#story=2#line=3", "female"),
    ), ())
    query = ExpansionQuery("q1", 11, 4, "validation#4", entity="mary")
    result = predict_task11_from_observed_state(story, query)
    assert result.prediction.abstained is True
    assert result.prediction.reason == "ambiguous_entity_mention_after_last_grounded_state"
    assert result.grounding_diagnostics
    assert result.grounding_diagnostics[0]["reason"] == "ambiguous_gender_candidates"
    assert result.grounding_diagnostics[0]["candidate_entity_ids"] == ["mary", "sandra"]


def test_common_grounder_resolves_only_unique_prior_compatible_anchor():
    from rgm.leptograph.m4.observations import (
        ConservativeMentionGrounder, MentionObservation,
    )
    result = ConservativeMentionGrounder.resolve((
        MentionObservation("m1", "Mary", False, 1, "s#line=1", "female"),
        MentionObservation("m2", "John", False, 2, "s#line=2", "male"),
        MentionObservation("m3", "she", True, 3, "s#line=3", "female"),
    ))
    assert [(row.event_id, row.entity_id, row.antecedent_event_id)
            for row in result.bindings] == [
        ("m1", "mary", "m1"),
        ("m2", "john", "m2"),
        ("m3", "mary", "m1"),
    ]
    assert result.unresolved == ()


def test_common_grounder_uses_explicit_continuity_cue_not_generic_recency():
    from rgm.leptograph.m4.observations import (
        ConservativeMentionGrounder, MentionObservation,
    )
    result = ConservativeMentionGrounder.resolve((
        MentionObservation("m1", "Mary", False, 1, "s#line=1", "female"),
        MentionObservation("m2", "Sandra", False, 2, "s#line=2", "female"),
        MentionObservation("m3", "she", True, 3, "s#line=3", "female", True),
    ))
    assert [(row.event_id, row.entity_id, row.antecedent_event_id, row.target_kind)
            for row in result.bindings] == [
        ("m1", "mary", "m1", "observed_name_anchor"),
        ("m2", "sandra", "m2", "observed_name_anchor"),
        ("m3", "sandra", "m2", "discourse_continuity_coreference"),
    ]
    assert result.unresolved == ()


def test_common_grounder_does_not_override_gender_mismatch_with_old_candidate():
    from rgm.leptograph.m4.observations import (
        ConservativeMentionGrounder, MentionObservation,
    )
    result = ConservativeMentionGrounder.resolve((
        MentionObservation("m1", "Mary", False, 1, "s#line=1", "female"),
        MentionObservation("m2", "John", False, 2, "s#line=2", "male"),
        MentionObservation("m3", "she", True, 3, "s#line=3", "female", True),
    ))
    assert len(result.bindings) == 2
    assert result.unresolved[0].reason == "continuity_antecedent_unavailable_or_gender_mismatch"
    assert result.unresolved[0].candidate_entity_ids == ("mary",)
    assert result.has_ambiguous_mention_after("mary", 1)


def test_common_grounder_quarantines_ambiguous_pronoun_without_recency_tiebreak():
    from rgm.leptograph.m4.observations import (
        ConservativeMentionGrounder, MentionObservation,
    )
    result = ConservativeMentionGrounder.resolve((
        MentionObservation("m1", "Mary", False, 1, "s#line=1", "female"),
        MentionObservation("m2", "Sandra", False, 2, "s#line=2", "female"),
        MentionObservation("m3", "she", True, 3, "s#line=3", "female"),
    ))
    assert len(result.bindings) == 2
    assert result.unresolved[0].reason == "ambiguous_gender_candidates"
    assert result.unresolved[0].candidate_entity_ids == ("mary", "sandra")
    assert result.has_ambiguous_mention_after("mary", 1)
    assert result.has_ambiguous_mention_after("sandra", 2)


def test_observed_state_ledger_snapshot_restores_into_fresh_instance():
    from rgm.leptograph.m4.observations import (
        ObservedStateLedger, ObservedStateRecord,
    )
    original = ObservedStateLedger((
        ObservedStateRecord("story-1", "mary", "kitchen", 1, "m1", "s#line=1"),
        ObservedStateRecord("story-1", "mary", "office", 3, "m3", "s#line=3"),
    ))
    restored = ObservedStateLedger.from_snapshot(original.snapshot())
    assert restored.snapshot() == original.snapshot()
    before_update = restored.retrieve("story-1", "mary", cutoff=3)
    assert before_update.value == "kitchen"
    after_update = restored.retrieve("story-1", "mary", cutoff=4)
    assert after_update.value == "office"
    assert after_update.witness_event_ids == ("m3",)


def test_observed_state_ledger_abstains_on_conflicting_latest_observations():
    from rgm.leptograph.m4.observations import (
        ObservedStateLedger, ObservedStateRecord,
    )
    ledger = ObservedStateLedger((
        ObservedStateRecord("story-1", "mary", "office", 3, "m3", "s#line=3"),
        ObservedStateRecord("story-1", "mary", "kitchen", 3, "m4", "s#line=4"),
    ))
    result = ledger.retrieve("story-1", "mary", cutoff=4)
    assert result.abstained is True
    assert result.reason == "conflicting_observations_at_latest_time"


def test_observed_state_predictor_accepts_finite_runtime_clock_ticks():
    story = ExpansionStory("task11/validation/runtime-clock", 11, (
        Task11MentionEvent("m1", "Mary", False, "kitchen", 1.25,
                           "validation#story=runtime#line=1", "female"),
        Task11MentionEvent("m2", "Mary", False, "office", 3.75,
                           "validation#story=runtime#line=2", "female"),
    ), ())
    query = ExpansionQuery("q-runtime", 11, 4.5, "validation#runtime#4.5", entity="mary")
    result = predict_task11_from_observed_state(story, query)
    assert result.prediction.abstained is False
    assert result.prediction.answer == "office"
    assert result.prediction.witness_event_ids == ("m2",)


def test_observed_state_ledger_rejects_nonfinite_and_boolean_timestamps():
    from rgm.leptograph.m4.observations import ObservedStateLedger, ObservedStateRecord
    for invalid in (True, float("nan"), float("inf"), float("-inf")):
        ledger = ObservedStateLedger()
        with pytest.raises(TypeError, match="finite real source time"):
            ledger.append(ObservedStateRecord(
                "story", "mary", "kitchen", invalid, "event", "source#line=1",
            ))


def test_observed_state_witnesses_only_latest_event_even_when_value_repeats():
    from rgm.leptograph.m4.observations import ObservedStateLedger, ObservedStateRecord
    ledger = ObservedStateLedger((
        ObservedStateRecord("story", "mary", "kitchen", 1, "m1", "s#line=1"),
        ObservedStateRecord("story", "mary", "office", 2, "m2", "s#line=2"),
        ObservedStateRecord("story", "mary", "kitchen", 3, "m3", "s#line=3"),
    ))
    result = ledger.retrieve("story", "mary", cutoff=4)
    assert result.value == "kitchen"
    assert result.witness_event_ids == ("m3",)
