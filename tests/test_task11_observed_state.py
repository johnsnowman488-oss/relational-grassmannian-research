from types import SimpleNamespace

import pytest

from rgm.experiments.babi_expansion_adapters import (
    ExpansionQuery, ExpansionStory, Task11MentionEvent,
)
from rgm.experiments.babi_task11_prediction import (
    predict_task11_from_observed_state, predict_task11_from_learned_state,
)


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
