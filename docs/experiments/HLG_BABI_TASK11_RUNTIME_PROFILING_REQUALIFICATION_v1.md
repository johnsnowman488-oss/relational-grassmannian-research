# Task 11 Runtime Profiling and Requalification Protocol — v1

**Protocol ID:** HLG-BABI-TASK11-RUNTIME-PROFILING-v1  
**Status:** design/profiling protocol; no optimization or requalification pass claimed  
**Baseline commit:** `21756a82a619e58b7573d3576f7bff2815b9de3f`  
**Failed Wave 1 run:** `46141751130`  
**Native dependency commit:** `48228f8c326c0e8546855eb898d374453d705b77`  
**Per-unit scientific wall limit:** **3,600 seconds (unchanged)**

## 1. Purpose and decision

The two Task 11 full-learning Wave 1 units exceeded the frozen one-hour unit ceiling. The measured runtimes were approximately 6,649.9 s (HLA) and 6,717.6 s (HLB). Their peak Python allocations, worker RSS and checkpoint sizes remained below their respective ceilings. The no-learning controls completed in approximately 116.6 s (HLA) and 127.1 s (HLB).

The immediate task is to localise runtime cost and determine whether an incremental or lazy temporal-credit implementation materially reduces it without changing learning semantics or lifecycle guarantees. This protocol does not authorise raising the wall limit, relaxing resource ceilings, changing Task 11's frozen scientific questions, or starting the remaining 116 campaign units.

## 2. Immutable evidence and controls

Preserve the original Wave 1 run, job logs, all four unit artifacts, input manifest and pinned native runtime artifacts exactly as recorded. Do not rerun the failed unit keys and do not overwrite artifacts.

Baseline facts to retain:
- HLA full learning: 6,649.9 s; peak Python allocation 591.3 MB; peak worker RSS 1,251.2 MB; checkpoint 101.8 MB.
- HLB full learning: 6,717.6 s; peak Python allocation 648.2 MB; peak worker RSS 1,347.3 MB; checkpoint 110.2 MB.
- HLA no learning: 116.6 s.
- HLB no learning: 127.1 s.
- Full-learning warm-start phase was approximately 4,290 s and online adaptation approximately 1,900 s. Treat these as phase-level reported measurements; they do not identify the cost centres below.
- The one-hour unit ceiling is scientific protocol, not the GitHub Actions job timeout.

All comparisons must use the same frozen input stories, event/query order, seeds, phase boundaries, worker allocation, native source commit, compiler/build configuration and environment. HLA and HLB must remain paired. Profiling overhead must be measured and reported; use an uninstrumented wall-clock control in the same environment.

## 3. Required component measurements

Collect independent inclusive and exclusive wall-clock durations, call counts, work counts and normalised costs (per story, event, query and eligibility entry where meaningful) for:

1. **Eligibility scans:** `EligibilityLedger.values`, channel selection/index traversal, cutoff filtering, effective-decay evaluation, sorting/materialisation and any repeated reads of the same eligibility state.
2. **Temporal-credit updates:** `TemporalCreditLearner.update`, number of eligibility traces consumed, parameter/weight updates, allocations and time spent outside the ledger scan.
3. **Native checkpoints:** native `checkpoint` and `restore` calls separately; Python wrapper/deep-copy/serialization overhead separately; checkpoint bytes and restore validation time.
4. **Prediction journaling:** issue/score/status mutations, journal append, transaction delta logging, snapshot/restore and replay/reconstruction time; count records by kind.
5. **HLB relation lookup:** subject/type index selection, candidate count, cutoff/context/time filtering, witness composition and result materialisation; report store occupancy and query selectivity. Keep HLA's corresponding readout/current-evidence path as a paired comparison, not as a fabricated relation-store cost.

Also report total phase duration, CPU time where available, peak Python allocation, process RSS, checkpoint size, number of native calls, and profiling overhead. Use deterministic profiling for call attribution plus low-overhead explicit timers/counters for the five required paths. Do not infer a hotspot from aggregate duration alone.

## 4. Experimental sequence

### P0 — instrumentation validity
- Add opt-in profiling with no effect on default execution.
- Unit-test counters/timers, nested-span accounting, disabled-mode behaviour and deterministic output schema.
- Verify instrumented and uninstrumented runs produce identical predictions, learning state, journal content, HLB records, witnesses and final fingerprints.
- Quantify instrumentation overhead on a bounded fixed workload.

### P1 — baseline component profile
- Profile the existing implementation on a fixed, representative Task 11 workload using both HLA and HLB.
- Include full-learning and no-learning controls.
- Report each of the five components separately, plus unattributed remainder.
- Repeat a bounded profile enough to report run-to-run variability; do not launch the 120-unit campaign.
- If component instrumentation cannot run within the diagnostic job envelope, split profiling into deterministic fixed-size segments and sum them; do not increase the scientific per-unit ceiling.

### P2 — temporal-credit candidate
- Keep the current implementation as the reference oracle.
- Implement one candidate at a time: either incremental channel aggregates/indexed active sets or lazy event-driven materialisation. Do not combine several optimisations before attribution.
- Preserve event identity, channel membership, cutoff semantics, minimum-magnitude filtering, decay convention, deterministic iteration/tie ordering, capacity behaviour and all observable outputs.
- Candidate state must be reconstructible from the immutable eligibility journal and must not change source evidence.
- Compare exact eligibility values and temporal-credit parameter states after every event/tick, not only final aggregate scores.

### P3 — lifecycle equivalence
For both HLA and HLB, test:
- begin/commit/rollback around inserts, advances, expiry and resets;
- rollback after a mixed sequence of eligibility ingestion and temporal-credit updates;
- checkpoint, restore into a fresh runtime, then continue with identical events;
- restore followed by rollback and deterministic replay;
- failed transaction and exception paths;
- empty channels, multiple channels, cutoff boundaries, minimum-magnitude boundary, capacity boundary and long sparse histories.

Acceptance requires exact equality for discrete state, keys, journal ordering, fingerprints and predictions. Floating-point temporal-credit arrays must be bitwise equal where the operation order is preserved; if a proposed algorithm necessarily changes summation order, it must be separately assessed against a frozen numerical tolerance and must not be called exact equivalence. No tolerance may be introduced merely to hide a semantic change.

### P4 — component and end-to-end comparison
- Compare reference and candidate component timings under identical workloads.
- Compare full-learning end-to-end wall time for HLA and HLB separately.
- Report memory, checkpoint bytes, restore latency and HLB store lookup scaling.
- Attribute speedup to measured components; retain negative or neutral results.

## 5. Acceptance gates before requalification

All gates are conjunctive:

1. **Correctness:** targeted tests pass; no source/evaluator leakage; no change to frozen task semantics.
2. **Exact lifecycle:** rollback, checkpoint/restore, continued execution and replay meet the equivalence requirements in P3.
3. **Architecture parity:** HLA and HLB use the same learner semantics and event sequence; HLB-specific store behaviour remains independently tested.
4. **Performance:** an uninstrumented, representative full-learning unit completes in less than 3,600 s with a documented safety margin. The proposed preflight target is at most 2,880 s (48 minutes) to leave 20% headroom; the hard acceptance ceiling remains 3,600 s.
5. **Resource:** all original memory, checkpoint, determinism and integrity ceilings remain unchanged and pass.
6. **Evidence:** source commit, protocol/config hashes, environment, native binary hash, raw profiles, logs, outputs and artifact hashes are preserved.

A candidate that only passes under instrumentation, only passes one architecture, or reaches 3,600 s without headroom does not qualify.

## 6. Requalification identity and failed-attempt policy

Wave 1 run `46141751130` and its four unit keys remain failed historical attempts. They are not retried, overwritten, deleted, or counted as successful requalification.

After P0–P4 pass, create a new protocol version (for example, `HLG-BABI-TASK11-LEARNING-CAMPAIGN-v1.2`) with:
- a new protocol/config fingerprint;
- a new source commit and implementation fingerprint;
- separately identified requalification units/attempts and new run IDs;
- an explicit lineage link to Wave 1 and a change log explaining the implementation correction;
- the same 3,600-second per-unit scientific limit and all other frozen ceilings unless a separate, evidence-backed protocol amendment is reviewed and approved.

The requalification path must first execute only the explicitly authorised resource-qualification subset. It must not automatically unlock the remaining 116 units. Passing requalification is a gate to a separate continuation decision, not authorisation to launch the full campaign.

## 7. Stop conditions

Stop and preserve evidence if:
- instrumented and uninstrumented execution diverge in any prediction, journal, witness, state fingerprint or rollback result;
- reference and candidate temporal-credit state diverge unexpectedly;
- source evidence is modified or evaluator labels cross the learner boundary;
- a unit exceeds 3,600 s;
- HLA/HLB event order, seeds, partitions, runtime pin or learner semantics cease to be paired;
- a resource ceiling is exceeded.

No threshold relaxation, hidden retry, same-key rerun, artifact replacement, or post-result protocol tuning is permitted.

## 8. Required outputs

- Profiling schema and instrumentation tests.
- Baseline HLA/HLB profiles with all five component measurements and unattributed remainder.
- Reference-versus-candidate semantic equivalence report.
- Exact rollback/checkpoint/restore test report.
- Component and end-to-end resource comparison.
- Requalification decision record: `NOT READY`, `READY FOR RESOURCE QUALIFICATION`, or `BLOCKED`, with evidence references.

**Current decision: BLOCKED / NOT READY.** The five component-level measurements and candidate lifecycle-equivalence results do not yet exist. No requalification campaign is authorised by this protocol.


## 9. Source-path inspection before instrumentation (not timing evidence)

A source inspection at the baseline commit identified the following exact call paths. These are instrumentation targets and hypotheses only; no component duration has yet been measured.

- **Eligibility scans:** `LearningRuntime.advance_temporal()` calls `EligibilityLedger.values()`. `LearningRuntime.observe_temporal_error()` also calls `values()` before checking whether the error is routed to a learner or whether `learn=False`. The ledger's decay is lazy, but `values()` still traverses selected keys, filters by cutoff and minimum magnitude, computes effective values and materialises a sorted mapping.
- **Temporal-credit updates:** `TemporalCreditLearner.update()` sorts the supplied eligibility mapping, constructs a JSON key for each `(event_id, feature_id, channel)`, logs transaction pre-images and updates each weight. Measure scan/materialisation and update separately; avoid attributing their combined time to either one.
- **Native checkpoints:** the Task 11 runner times one explicit full `_checkpoint()` and `_restore()` pair. The H1 exchange transaction path also calls the persistent runtime's `checkpoint()` while capturing per-exchange rollback state. Instrument these separately, including Python snapshot/deep-copy work around the native call.
- **Prediction journaling:** `LearningRuntime` maintains an append-only observation journal; prediction issue/score paths maintain a separate prediction journal with transaction deltas. Snapshot/restore deep-copies or reconstructs journal state. Count journal records by kind and separate append, transaction logging, serialization and replay.
- **HLB relation lookup:** `HLBAdapter.query()` obtains cutoff-visible records from the canonical relation store, then calls the witness-preserving path composer. Measure index selection, candidate records, filtering, composition and witness materialisation separately. Also measure store occupancy and compare against HLA's current-evidence/readout path.

The most specific unverified temporal-credit hypothesis is repeated scan/materialisation plus per-update sorting/key construction. A second hypothesis is avoidable eligibility materialisation on non-learning paths. Neither should be called the dominant bottleneck until P1 profiles confirm it.


## 10. P0/P1 execution record — bounded profile run 46160645215

**Run:** [GitHub Actions 46160645215](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46160645215)  
**Source commit:** `077e5d19519bcb6daff1fd6cd494b2273cf813cb`  
**Native commit:** `48228f8c326c0e8546855eb898d374453d705b77`  
**Native library SHA-256:** `f2a657101b5733bd750e3a18f39f457aa53e1d36481afc1a9b31ad7ea6a99375`  
**Manifest SHA-256:** `e5194b996660a43022fa4ab4f579bf6ad32a0378cb4ed55fe7d53db4c32e02a4`  
**Source SHA-256:** `edfcd97fecd4a5045af25e1790cf1408856ae362c39521b1b69cd32b88ec0ced`

P0 correctness tests passed on Python 3.10 and 3.12, including the new opt-in profile transparency, learning rollback and checkpoint/restore tests. The runtime-contract checks also passed on both Python versions on the latest tested head.

P1 ran an instrumented and uninstrumented pass for each architecture on the reserved seed 953099: 32 warm-start stories (320 events), 8 online-adaptation stories (80 events), and 32 validation queries. No learner labels, official-test queries or confirmatory labels were loaded.

| Component | HLA calls | HLA seconds | HLB calls | HLB seconds |
|---|---:|---:|---:|---:|
| Eligibility scans | 1,133 | 0.3472 | 1,133 | 0.6137 |
| Temporal-credit updates | 683 | 1.0297 | 683 | 1.9777 |
| Native per-exchange checkpoints | 400 | 0.1853 | 400 | 0.3871 |
| Python checkpoint-copy wrapper | 400 | 0.0359 | 400 | 0.0621 |
| Prediction issue/score journaling | 1,933 | 0.0392 | 1,933 | 0.0807 |
| HLB relation-index scan | — | — | 21 | 0.000486 |
| HLB relation filtering | — | — | 21 | 0.000329 |

The explicit full checkpoint call took 0.00067 s for HLA and 0.00133 s for HLB; explicit native restore took 0.00061 s and 0.00091 s respectively. The larger per-exchange checkpoint totals above are the cumulative cost across 400 exchange checkpoints.

| Whole diagnostic pass | HLA | HLB |
|---|---:|---:|
| Uninstrumented elapsed | 3.4929 s | 6.5658 s |
| Instrumented elapsed | 3.5430 s | 6.6608 s |
| Instrumentation overhead | 1.44% | 1.45% |
| Checkpoint bytes | 2,162,285 | 2,341,870 |
| Peak Python allocation | 13.11 MB | 14.43 MB |

Instrumented and uninstrumented runs had identical checkpoint fingerprints, model fingerprints, final learning-state fingerprints and prediction fingerprints for each architecture. The diagnostic harness therefore passed its transparency gate at this sample size.

### P1 interpretation boundary

- Temporal-credit updates and eligibility scans are the largest of the five explicitly instrumented components in this bounded sample. They merit the first optimization experiment.
- HLB's relation lookup cost is negligible for these 32 validation queries; it is not a demonstrated Task 11 bottleneck at this scale.
- HLB takes approximately 1.88× HLA elapsed time in this sample. The component profile does not yet explain all of that difference; relation insertion, per-exchange store maintenance, state snapshot work and unattributed runtime remain candidates for further measurement.
- The sample contains only 400 events. It is not a reliable extrapolation to the 1,800-story full learning unit, and it does not explain the earlier 6,650–6,718 s full-unit measurements by itself.
- Do not select or implement an optimization solely from this sample. Run a larger fixed-size scaling profile first, then compare the current and candidate temporal-credit implementations.

### Immutable profile artifacts

- HLA artifact ID `15269595594`; ZIP SHA-256 `791e10d2b26ebd6aff6c5c329bdebdaae0a1e697a662dbba90ca13c94d9bd6c3`; extracted report SHA-256 `c66f4524427091ed88159a4b3d8868c325caf64321cfdeee56f1566fd79a23c1`.
- HLB artifact ID `15269475973`; ZIP SHA-256 `4b4f154e5f161383e51e3e7aa0663173f57af57a4e470fab0a7a13bcccecb6f0`; extracted report SHA-256 `b9cf6613fc38a1b51f5082d3e3bfdaee2d82fea3fbe4d054cb1afc256983dd2c`.
- Input artifact ID `15269446268`; pinned native artifact ID `15269278683`.

The profile run is diagnostic only. It is not a campaign unit, a successful resource qualification, or a requalification attempt. The 3,600-second per-unit ceiling remains unchanged.


## 11. P1 scaling profile — 160-story sample, run 46160965981

**Run:** [GitHub Actions 46160965981](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46160965981)  
**Source commit:** `9d27e091e987ee9855dc59136ff69be722d79ba6`  
**Native commit, manifest and source hashes:** identical to Section 10.  
**Sample:** reserved seed 953099; 128 warm-start stories (1,280 events), 32 online-adaptation stories (320 events), and 32 validation queries. No learner/evaluator labels, official-test queries or confirmatory labels were loaded.

| Component | HLA calls | HLA seconds | HLB calls | HLB seconds |
|---|---:|---:|---:|---:|
| Eligibility scans | 4,598 | 12.5773 | 4,598 | 13.0589 |
| Temporal-credit updates | 2,768 | 28.1267 | 2,768 | 32.7864 |
| Native per-exchange checkpoints | 1,600 | 1.3835 | 1,600 | 1.6697 |
| Python checkpoint-copy wrapper | 1,600 | 0.2374 | 1,600 | 0.2545 |
| Prediction issue/score journaling | 7,798 | 0.3057 | 7,798 | 0.3274 |
| HLB relation-index scan | — | — | 21 | 0.001116 |
| HLB relation filtering | — | — | 21 | 0.000737 |

| Whole diagnostic pass | HLA | HLB |
|---|---:|---:|
| Uninstrumented elapsed | 62.1031 s | 70.3298 s |
| Instrumented elapsed | 62.4315 s | 69.6757 s |
| Instrumentation overhead | 0.53% | -0.93% (measurement noise; profiled pass was faster) |
| Checkpoint bytes | 8,853,638 | 9,584,952 |
| Peak Python allocation | 52.21 MB | 57.44 MB |

Again, instrumented and uninstrumented checkpoint, model, final learning-state and prediction fingerprints matched exactly.

### Scaling interpretation

Compared with the 40-story/400-event profile in Section 10, this 160-story/1,600-event sample increased the workload by 4×, but measured component time grew substantially faster:

- HLA eligibility scans: 0.3472 s → 12.5773 s (about 36.2×).
- HLA temporal-credit updates: 1.0297 s → 28.1267 s (about 27.3×).
- HLB eligibility scans: 0.6137 s → 13.0589 s (about 21.3×).
- HLB temporal-credit updates: 1.9777 s → 32.7864 s (about 16.6×).
- HLB relation lookup remained negligible at this scale (about 0.0019 s across index scan and filter).

This is direct evidence of superlinear growth in the eligibility/temporal-credit path as the persistent history grows. It strengthens the case for a lazy eligibility stream and for avoiding redundant materialisation/sorting. It does not yet identify how much of temporal-credit update time is spent in sorting, JSON key construction, transaction logging or weight mutation; the next candidate comparison should instrument those sub-operations.

### Candidate decision after P1

Proceed with a separately selectable **lazy temporal-credit candidate** while retaining the eager implementation as the reference:

1. Add a sorted, lazy eligibility-item stream that preserves the exact canonical key order.
2. Let temporal-credit update consume that stream directly, avoiding construction of an intermediate dictionary and the second sort; arbitrary external mappings must retain the existing sorted path.
3. Keep the current eager path available as the oracle. Compare every event's eligibility values and temporal-credit weights exactly.
4. Test transaction rollback, checkpoint/restore into a fresh runtime, continued execution and deterministic replay for both HLA and HLB.
5. Separately test an internal tick-advance path that advances eligibility without materialising a values mapping where the caller discards the return value. Preserve the public `advance_temporal()` API unchanged.

Do not combine these optimizations into one unexplained change. First validate the lazy-stream candidate against the eager reference. Then measure the tick-advance change independently.

### Immutable scaling-profile artifacts

- HLA artifact ID `15270135892`; ZIP SHA-256 `2fb124816fbcc73ae676d363b3227ea1ef71298da150db246f45be1f5d7ecc20`; extracted report SHA-256 `d77409f70335a913869458d69f86269baea2c14d85be87dbc7bda9967b341905`.
- HLB artifact ID `15269626984`; ZIP SHA-256 `fcd6ae7669048496f62640581260db73b2acc177a3be29d6baf5bac8b73603c0`; extracted report SHA-256 `bb8c4e15f7aa93574b929ba01f78ccd0a7044afd17bc684dddd59b13eade54c7`.

This scaling profile remains diagnostic only. No campaign unit was run, no failed Wave 1 key was retried, and no requalification was performed or authorised.
