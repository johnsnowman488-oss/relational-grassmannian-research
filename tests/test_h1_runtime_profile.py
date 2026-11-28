from rgm.leptograph.m4.learning import EligibilityEvent, ErrorChannel, LearningRuntime
from rgm.leptograph.m4.runtime_profile import RuntimeProfiler


def _event(event_id, tick):
    return EligibilityEvent(
        event_id=event_id,
        feature_id="feature-a",
        channel=ErrorChannel.TEMPORAL.value,
        event_time=float(tick),
        observed_at=float(tick),
        observed_tick=tick,
        magnitude=1.0,
        config_fingerprint="h1-soe-eligibility-v1",
    )


def _exercise(runtime):
    runtime.observe_eligibility(_event("e1", 1))
    runtime.advance_temporal(1)
    runtime.observe_temporal_error(0.25, tick=1, learn=True)
    return runtime.snapshot()


def test_opt_in_profile_records_components_without_changing_learning_state():
    plain = LearningRuntime(eligibility_capacity=16)
    profiler = RuntimeProfiler()
    measured = LearningRuntime(eligibility_capacity=16, profiler=profiler)

    plain_state = _exercise(plain)
    measured_state = _exercise(measured)

    assert measured_state == plain_state
    components = profiler.snapshot()["components"]
    assert components["eligibility_scans"]["calls"] == 2
    assert components["eligibility_scans"]["work_counts"]["entries_scanned"] == 2
    assert components["temporal_credit_updates"]["calls"] == 1
    assert components["temporal_credit_updates"]["work_counts"]["eligibility_entries"] == 1
    assert components["learning_checkpoint"]["calls"] == 1


def test_profiled_learning_transaction_rollback_is_exact():
    profiler = RuntimeProfiler()
    runtime = LearningRuntime(eligibility_capacity=16, profiler=profiler)
    _exercise(runtime)
    before = runtime.snapshot()

    transaction = runtime.transaction_checkpoint()
    runtime.observe_eligibility(_event("e2", 2))
    runtime.advance_temporal(2)
    runtime.observe_temporal_error(0.5, tick=2, learn=True)
    runtime.rollback_transaction(transaction)

    assert runtime.snapshot() == before
    components = profiler.snapshot()["components"]
    assert components["learning_transaction_checkpoint"]["calls"] == 1
    assert components["temporal_credit_updates"]["calls"] == 2


def test_profiled_learning_checkpoint_restores_into_fresh_runtime_exactly():
    profiler = RuntimeProfiler()
    source = LearningRuntime(eligibility_capacity=16, profiler=profiler)
    _exercise(source)
    checkpoint = source.snapshot()

    restored = LearningRuntime(eligibility_capacity=16, profiler=RuntimeProfiler())
    restored.restore(checkpoint)
    assert restored.snapshot() == checkpoint
