from copy import deepcopy

from rgm.leptograph.m4.learning import (
    EligibilityEvent,
    ErrorChannel,
    LearningRuntime,
)


def _event(tick, index):
    return EligibilityEvent(
        event_id=f"event-{tick}-{index}",
        feature_id=f"feature-{index % 3}",
        channel=ErrorChannel.TEMPORAL.value,
        event_time=float(tick),
        observed_at=float(tick),
        observed_tick=tick,
        magnitude=1.0 / (index + 1),
        config_fingerprint="h1-soe-eligibility-v1",
    )


def _model_snapshot(runtime):
    state = runtime.snapshot()
    state.pop("temporal_credit_mode", None)
    return state


def _pair_step(eager, lazy, tick):
    for index in range(4):
        event = _event(tick, index)
        eager.observe_eligibility(event)
        lazy.observe_eligibility(event)
        assert _model_snapshot(eager) == _model_snapshot(lazy)

    eager.advance_temporal(tick)
    lazy.advance_temporal(tick)
    assert _model_snapshot(eager) == _model_snapshot(lazy)

    eager.observe_temporal_error(0.125 * tick, tick=tick, learn=True)
    lazy.observe_temporal_error(0.125 * tick, tick=tick, learn=True)
    assert _model_snapshot(eager) == _model_snapshot(lazy)


def test_lazy_temporal_credit_matches_eager_after_every_event():
    eager = LearningRuntime(eligibility_capacity=256, temporal_credit_mode="eager")
    lazy = LearningRuntime(eligibility_capacity=256, temporal_credit_mode="lazy")

    for tick in range(1, 25):
        _pair_step(eager, lazy, tick)

    assert _model_snapshot(eager) == _model_snapshot(lazy)
    assert eager.temporal_credit.snapshot() == lazy.temporal_credit.snapshot()


def test_lazy_temporal_credit_rollback_is_exact():
    eager = LearningRuntime(eligibility_capacity=256, temporal_credit_mode="eager")
    lazy = LearningRuntime(eligibility_capacity=256, temporal_credit_mode="lazy")
    for tick in range(1, 8):
        _pair_step(eager, lazy, tick)

    eager_before = eager.snapshot()
    lazy_before = lazy.snapshot()
    eager_tx = eager.transaction_checkpoint()
    lazy_tx = lazy.transaction_checkpoint()

    for tick in range(8, 13):
        _pair_step(eager, lazy, tick)

    eager.rollback_transaction(eager_tx)
    lazy.rollback_transaction(lazy_tx)
    assert eager.snapshot() == eager_before
    assert lazy.snapshot() == lazy_before
    assert _model_snapshot(eager) == _model_snapshot(lazy)


def test_lazy_temporal_credit_checkpoint_restore_and_continuation_are_exact():
    eager = LearningRuntime(eligibility_capacity=256, temporal_credit_mode="eager")
    lazy = LearningRuntime(eligibility_capacity=256, temporal_credit_mode="lazy")
    for tick in range(1, 12):
        _pair_step(eager, lazy, tick)

    checkpoint = lazy.snapshot()
    restored_lazy = LearningRuntime(
        eligibility_capacity=256, temporal_credit_mode="lazy",
    )
    restored_lazy.restore(checkpoint)
    assert restored_lazy.snapshot() == checkpoint

    for tick in range(12, 20):
        _pair_step(eager, lazy, tick)
        restored_lazy.observe_eligibility(_event(tick, 0))
        restored_lazy.observe_eligibility(_event(tick, 1))
        restored_lazy.observe_eligibility(_event(tick, 2))
        restored_lazy.observe_eligibility(_event(tick, 3))
        restored_lazy.advance_temporal(tick)
        restored_lazy.observe_temporal_error(0.125 * tick, tick=tick, learn=True)
        assert _model_snapshot(restored_lazy) == _model_snapshot(eager)


def test_lazy_eligibility_stream_is_identical_to_materialised_values():
    runtime = LearningRuntime(eligibility_capacity=32, temporal_credit_mode="lazy")
    for tick in range(1, 6):
        runtime.observe_eligibility(_event(tick, 0))
    runtime.eligibility.advance(5)

    materialised = runtime.eligibility.values(prediction_cutoff_tick=5)
    streamed = dict(runtime.eligibility.iter_values(prediction_cutoff_tick=5))
    assert list(streamed.items()) == sorted(materialised.items())
    assert streamed == materialised


def test_lazy_temporal_credit_does_not_materialise_eligibility_mapping():
    runtime = LearningRuntime(eligibility_capacity=16, temporal_credit_mode="lazy")
    runtime.observe_eligibility(_event(1, 0))
    runtime.eligibility.advance(1)

    def forbidden_materialisation(**_kwargs):
        raise AssertionError("lazy temporal-credit path materialised an eligibility mapping")

    runtime.eligibility.values = forbidden_materialisation
    runtime.observe_temporal_error(0.5, tick=1, learn=True)
    assert runtime.temporal_credit.weights


def test_eligibility_checkpoint_v1_remains_readable_after_v2_upgrade():
    runtime = LearningRuntime(eligibility_capacity=32)
    runtime.observe_eligibility(_event(1, 0))
    runtime.eligibility.advance(5)
    current = runtime.eligibility.snapshot()
    assert current["schema"] == 2

    legacy = deepcopy(current)
    legacy["schema"] = 1
    for row in legacy["states"]:
        row["value"] *= legacy["decay"] ** (legacy["last_tick"] - row["last_tick"])
        row["last_tick"] = legacy["last_tick"]

    restored = LearningRuntime(eligibility_capacity=32)
    restored.eligibility.restore(legacy)
    assert restored.eligibility.values(
        prediction_cutoff_tick=legacy["last_tick"],
    ) == runtime.eligibility.values(
        prediction_cutoff_tick=legacy["last_tick"],
    )
