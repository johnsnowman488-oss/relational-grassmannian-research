# Task 11 Wave 2 implementation contract v1.0

**Status:** APPROVED FOR FOUR-UNIT TASK-SOLVING FEASIBILITY PILOT  
**Parent protocol:** `HLG-BABI-TASK11-ARCHITECTURE-FEASIBILITY-v1.0`  
**Implementation branch:** `research/task11-wave2-observed-state-v1`  
**Scope:** Task 11 only; HLA/HLB paired; full-learning/no-learning controls

## 1. Purpose and preserved boundaries

This document records the implementation contract for the Wave 2 architecture-feasibility pilot. It supplements, but does not revise, the canonical Markdown protocol v1.0. The protocol's Lane A thresholds, independent comparator requirements, resource limits, four-unit matrix, seed, and scientific claim ceiling remain unchanged.

The intended correction is narrow: source-observed state retrieval must not be gated by a learned transition forecast. A failure or absence in the learned-prediction lane must not suppress an answer supported by correctly grounded observations already present in the same story.

The existing Task 11 v1.1 campaign, Wave 1 runs, nearest-compatible and recency-only baseline artifacts, Tasks 3/5, and locked Tasks 14/19 remain separate and immutable. This implementation does not retarget or rewrite PR #63.

## 2. Common observation and grounding contract

The common layer is `src/rgm/leptograph/m4/observations.py`.

- `MentionObservation` carries only source-derived mention identity, surface form, pronoun flag, source time, source reference, and an optional grammatical-gender cue.
- `ConservativeMentionGrounder` gives an explicit name a story-local anchor. It resolves a pronoun only when exactly one distinct compatible prior anchor exists. It does not use future mentions, labels, learned predictions, or recency to break a tie.
- `MentionBinding` records the resulting weak or explicit binding separately from raw source observation.
- `UnresolvedMention` records an abstention and candidate set. Ambiguity is preserved rather than silently resolved.
- `ObservedStateLedger` stores append-only source state with story identity, entity identity, value, source time, event ID and source reference. Retrieval is strictly as-of the query cutoff and story-local; timestamps accept finite source/runtime real values while rejecting booleans and non-finite values. Conflicting latest-time records cause abstention. Its state witness is the latest source event supporting the returned value; when that event is a weak pronoun binding, the explicit-name antecedent is included in the answer witness set as well. Older same-value events are not accumulated as stale witnesses.

The Task 11 adapter maps parsed events and the existing lexical cue metadata into the common grounder. It does not implement a second resolution algorithm or produce query answers. The candidate predictor has no learner or evaluator-label argument.

The gender lexicon is a conservative cue for this controlled Task 11 source, not independent coreference ground truth. Official labels do not permit an antecedent-edge accuracy claim.

## 3. Two separately measured lanes

**Lane A — observed-state retrieval (primary feasibility):**

`predict_task11_from_observed_state(story, query)` uses the common grounder and observed-state ledger only. It returns an answer or explicit abstention, source witness event IDs, grounding event IDs, and a fingerprint of the source/grounding evidence used. It has no adapter, model, or label parameter.

**Lane B — learned temporal prediction (diagnostic):**

`predict_task11_from_learned_state(adapter, story, query)` remains the separate learned-transition path. Its coverage, exactness, conflicts and abstention reasons are reported independently. Lane B never replaces Lane A's answer and no missing/conflicting learned prediction blocks Lane A retrieval.

Both prediction streams are completed and frozen before the validation evaluator labels are materialized and scored. Candidate-side parsing and model fitting use `include_labels=False`. Official test and confirmatory labels are never loaded.

## 4. Fixed pilot design

- Fresh seed: **953110**.
- Source member: Task 11 training source only.
- Fit/validation split: existing frozen whole-story fit/validation split, verified at 1,800 fit stories / 9,000 fit queries and 200 validation stories / 1,000 validation queries.
- Warm/online split: deterministic SHA-256 whole-story assignment within the fit partition; 80% warm start (1,440 stories) and 20% online adaptation (360 stories). The original source order is retained within each assigned phase.
- Matrix: HLA/full-learning, HLA/no-learning, HLB/full-learning and HLB/no-learning. All four pilot jobs use the same seed, source, partitions and validation set and are dispatched concurrently only after the separate preflight passes.
- Resource preflight: a distinct HLB/full-learning full-workload diagnostic with the same fresh seed and data contract, but its own run key. It is not one of the four pilot units, does not score evaluator labels and cannot be relabelled as a pilot result.
- Temporal-credit implementation: **eager reference mode** is explicitly selected and recorded in configuration, checkpoint, metrics and acceptance. No Wave 2 lazy-mode comparison or optimisation is introduced.

Run keys are generated by `scripts/prepare_babi_task11_feasibility.py` and recorded in the manifest before any unit starts. The four pilot keys are:
`task11-wave2-HLA-full_learning-seed953110`,
`task11-wave2-HLA-no_learning-seed953110`,
`task11-wave2-HLB-full_learning-seed953110`, and
`task11-wave2-HLB-no_learning-seed953110`.

## 5. Runtime lifecycle and evidence

The new runner, `scripts/run_babi_task11_feasibility_unit.py`, is separate from the frozen v1.1 campaign runner. It imports the existing pinned HLA/HLB construction helpers and uses the existing shared runtime.

Before validation it performs:
1. a LearningRuntime transaction probe and exact rollback fingerprint comparison;
2. a full checkpoint containing director state, native runtime state and the external source evidence journal;
3. restore into a fresh adapter/runtime and exact checkpoint fingerprint comparison;
4. deterministic continuation of the same four-story validation prefix from two independently restored copies.

The source evidence journal is included because HLA's bridge journal and HLB's durable source journal live outside parts of the native/model checkpoint. The runner merges the journal before the fresh director restore. Eager/lazy checkpoint identity is checked before restore.

During validation, model learning is disabled. Source observations may enter the runtime as context; parameter and learned HLB model-store fingerprints must remain identical to the post-fit values. Predictions, provenance and witness audits are written before evaluator labels are opened.

The runner records all resource observations, but the task-solving-first decision makes the former 1,024 MiB Python-allocation and 2,048 MiB worker-RSS ceilings diagnostic rather than pilot blockers. They remain visible in each unit's resource record and are reopened for later scaling qualification; the earlier preflight exceedances remain failures under those former ceilings. Active execution safeguards are a 10,800-second (three-hour) per-unit wall stop, a 512 MiB checkpoint ceiling, and a 256 MiB evidence-artifact ceiling. The GitHub Actions job timeout is 240 minutes (four hours), leaving up to one hour beyond the unit stop for setup, cleanup and immutable artifact upload. Any active-limit breach, integrity breach or evidence-preservation risk makes the unit incomplete/failed, not a scientific pass.

## 6. Acceptance logic

`scripts/accept_babi_task11_feasibility.py` checks the separate resource-preflight record and exactly the four matched pilot keys. It verifies source/protocol/manifest/native hashes, run identity, label boundaries, full 1,000-query completion, zero validation parameter updates, exact transaction rollback, exact fresh restore, deterministic replay, and all operational resource ceilings.

It evaluates Lane A against the existing frozen criteria without reweighting:
- answer exact match = 1.000;
- support-witness recall = 1.000;
- false-witness rate = 0.000;
- coverage = 1.000;
- zero witness-recovery mismatches;
- zero unwitnessed answers.

A complete, integrity-valid campaign can be a **scientific Lane A failure**. The aggregate reports that failure as such; CI does not hide it, substitute a baseline, or lower thresholds. Lane B remains a diagnostic and does not independently establish coreference-edge accuracy.

## 7. Pre-execution gate status

This implementation document is not itself a gate pass. The current staged status is:

| Protocol gate | Current evidence/status |
|---|---|
| Contract design | Accepted task-solving-first contract; Lane A and Lane B remain separate |
| Leakage audit | Learner/label-independent predictor APIs and structural tests passed full CI |
| Targeted tests | Grounding ambiguity, multiple entities, event order, cutoff, story isolation, state changes, witnesses, abstention and frozen acceptance checks passed full CI |
| Lifecycle | Transaction rollback, fresh restore and deterministic replay are enforced as runtime hard gates inside each pilot unit |
| Baseline independence | Candidate API independence checks passed full CI |
| Full repository CI | Passed Python 3.10 and 3.12 in Wave 2 run #15 and repository CI run #1190 |
| Native build | Pinned HLA/HLB native runtime built successfully in Wave 2 run #15 |
| Resource preflight | **DEFERRED BY APPROVED TASK-SOLVING-FIRST SCOPE**; prior memory exceedances remain recorded |
| Manifest/run-key/code/native freeze | Source, partitions, manifest and run identities frozen successfully in Wave 2 run #15 |

The canonical protocol is **APPROVED for this four-unit feasibility pilot only**. This does not authorize the frozen 120-unit campaign, official-test evaluation, or scaling qualification. No result or status from Wave 1 is modified.

## 8. Claim ceiling

A future Lane A pass would establish only that the tested common architecture solves this Task 11 validation split under the declared observation-grounding contract and bounded execution. It would not establish independent coreference-edge accuracy, learning generalisation, unseen-entity transfer, continual learning, cross-task relational reasoning, performance on official test data, or the original one-hour scaling target.


## 8. Audit record — 2026-11-29

The canonical Wave 2 CI and resource findings are recorded in
`evidence/TASK11_WAVE2_AUDIT_RUN_46171340190.md`. The intended Task 11 unit
wall ceiling is corrected to 10,800 seconds by
`evidence/TASK11_THREE_HOUR_RESOURCE_LIMIT_CORRECTION_v1_0.md`; the old
3,600-second and 9,000-second workflow values are retained only as historical
configuration facts.

The Wave 2 push run 46171340190 passed Python 3.10/3.12 contract suites,
native build and frozen manifest preparation. Its HLB/full-learning preflight
completed in 4,416.3 seconds but exceeded the unchanged Python allocation and
worker RSS ceilings. Checkpoint, artifact, rollback, restore and deterministic
replay checks passed. No evaluator, official-test or confirmatory labels were
loaded. The four pilot units were skipped.

At the time of this historical audit snapshot, a provenance defect
had been identified: the runner hard-coded
`learning_enabled_during_fit=true` in all condition configs. The audit branch
subsequently derived this field from the run condition and acceptance now checks
it. The historical open items (workflow path filter, job timeout/upload buffer,
DRAFT protocol and absent pilot authorization) were later addressed by the
task-solving-first decision and the 2026-11-29 Wave 2 workflow corrections below.
This paragraph preserves the audit's original point-in-time state; it is not the
current execution status.


## 9. Task-solving-first decision — 2026-11-29

The active research priority is now Task 11 solving accuracy, with learned temporal prediction evaluated separately. This follows the integrated capability ledger v1.0, sections 6 and 8.2. The Wave 2 design's Lane A observed-state answer path is the primary task-solving target; Lane B learned temporal prediction remains a separate learning-evidence target.

The former Python-allocation and worker-RSS qualification ceilings, full-unit resource preflight, and one-hour scaling qualification are deferred and are not blockers for the initial task-solving pilot. The intended operational wall-time stop is three hours (10,800 seconds). Resource measurements must still be captured and reported. The Wave 2 preflight memory exceedances remain failures under the former qualification limits and are not relabelled as passes; they are reopened for the later scaling phase.

Task correctness, exact-match and witness thresholds, learning/no-learning identity, read-only validation, prequential prediction provenance, label isolation, independent baselines, source provenance and minimum reproducibility protections remain active. No hidden baseline fallback or evaluator-label access is permitted.

The updated gate policy is specified in Task 11 Architecture Feasibility Protocol v1.0 and the integrated capability ledger. The canonical protocol is approved for the four-unit task-solving feasibility pilot only. The runtime performs rollback, restore, replay, provenance and label-boundary checks as hard stops within each unit. This decision does not authorize the old 120-unit campaign or alter historical Wave 1/Wave 2 results.


## 10. 2026-11-29 execution-gate corrections and current launch

The follow-up workflow attempts exposed and corrected three distinct harness
issues before any pilot computation:

- Wave 2 run #15 reached all four matrix jobs but each per-unit authorization
  step read only the `workflow_dispatch` input. The push-marker authorization
  was therefore not propagated to the step-level gate. No unit computation
  began.
- Wave 2 run #16 corrected the authorization expression, but manifest
  preparation still required the historical `NOT STARTED` protocol status.
  The canonical protocol had been approved for this four-unit pilot, so
  preparation stopped before the matrix.
- Wave 2 run #17 added a strict status parser and regression test, but the
  test fixtures accidentally contained literal backslash-n text instead of
  newline characters. Both Python versions reported 640 passed / 1 failed;
  downstream jobs were skipped. This was a test-fixture defect, not a
  scientific result.

Wave 2 run #18 on commit
`103cfe39c141abede28bdeb16db76e91e7e6df95` then passed both complete
repository/contract suites (641 tests on Python 3.10 and 641 on Python 3.12),
built the pinned native runtime successfully, and prepared/uploaded the frozen
Task 11 training source and manifest. The manifest confirms 2,000 training
stories / 10,000 queries, 1,800 fit stories / 9,000 fit queries, 200
validation stories / 1,000 validation queries, the fresh seed 953110, and the
four exact HLA/HLB × full_learning/no_learning run keys. Its manifest SHA-256
is `5f7c434d4ebb51b074d54825914723c70cf41bcf5bb7a2d445e8646ac01156de`;
the training-source SHA-256 is
`edfcd97fecd4a5045af25e1790cf1408856ae362c39521b1b69cd32b88ec0ced`;
the pinned native-library SHA-256 is
`f2a657101b5733bd750e3a18f39f457aa53e1d36481afc1a9b31ad7ea6a99375`.
The immutable input artifact is Actions artifact `15293216818`.

Run #18 is a prerequisite-validation run, not a pilot run: its commit did not
carry the one-shot `[wave2-pilot]` authorization marker, so it cannot launch
the four-unit matrix. The next dedicated-branch push carries that marker and
the workflow repeats contract tests, native build and manifest preparation
before allowing the four matrix jobs. The matrix has `fail-fast: false` and
`max-parallel: 4`; each unit independently verifies the push authorization
and the exact `APPROVED` protocol status before execution.

The approved scope remains exactly four units at seed 953110. No resource
preflight is required for this task-solving phase. No official-test or
confirmatory labels are loaded. Validation labels are opened only after both
prediction lanes have been frozen. Lane A exact-match and witness thresholds
remain unchanged; Lane B learned prediction is reported separately. Runtime
checks retain source/manifest/native identity, label firewall, condition
provenance, validation read-only behaviour, exact transaction rollback,
fresh checkpoint restore, deterministic continuation/replay, and the
10,800-second stop. The former memory ceilings remain recorded diagnostics,
not passes. No 120-unit campaign, official-test evaluation, or scaling
qualification is authorised by this launch.


## 11. Wave 2 pilot execution failure and runner correction — 2026-11-29

Wave 2 run #26 (`46219474029`, commit
`5d6dc0a7d7ceb21f31beb8175ba0e3aa3f18dec7`) passed both Python contract
matrices (641 tests each), the pinned native build, and frozen source/partition/
run-identity preparation. All four authorized matrix units then entered the
runner and failed at the same baseline-scoring call:

`NameError: name 'evaluate_baselines' is not defined`

The runner called the shared independent-baseline evaluator but had omitted its
import from `rgm.experiments.babi_expansion_baselines`. This is a runner wiring
defect, not a model result or a scientific acceptance failure. The four
unit-specific artifacts were uploaded as failure diagnostics; none is valid
evidence for task accuracy, learning effectiveness, or the aggregate decision.
The aggregate verifier was skipped because all four unit jobs failed.

Correction: import the already-existing shared `evaluate_baselines` function
directly into the Wave 2 runner and add a contract regression assertion that
the runner imports that exact implementation. The evaluator implementation,
baseline definitions, prediction/label boundary, acceptance thresholds, seed,
frozen source, partitions, native pin, and four condition identities are
unchanged. No fallback baseline or alternate scoring path is introduced.

The repository CI run #1201 on this source revision passed (the earlier
approval-fixture regression was already corrected before that run). The
remaining blocker identified in run #26 is therefore the missing runner import.
The next marked push reruns the complete prerequisite chain and all four units;
scientific execution is considered successful only if all four unit artifacts
pass the runtime integrity checks and the aggregate acceptance job completes.


## 2026-11-29 — Wave 2 post-run diagnosis and discourse-grounding correction

- Wave 2 run #27 (GitHub Actions run 46247193649, commit 62440cda9a45c320751e543654c96c64a0e90244) completed all four concurrent units and the aggregate evidence verifier. Execution succeeded, but the frozen Lane A scientific decision was LANE_A_FEASIBILITY_FAIL: each unit returned 621/1,000 exact answers, 621/1,000 coverage and support-witness recall, zero false witnesses, zero unwitnessed answers, and 379 abstentions.
- Prediction-journal inspection showed the 379 Lane A abstentions shared reason ambiguous_entity_mention_after_last_grounded_state. The common grounder considered every distinct prior same-gender name, while the Task 11 parser discarded explicit source discourse markers (After that / Afterwards / Following that / Then).
- An outcome-blind source audit of the frozen Task 11 source found 10,000 pronoun movement events; all 10,000 carried one of those explicit continuity markers, and in all 10,000 cases the immediately preceding source movement event had a matching grammatical-gender cue. This source-structure observation motivated a narrowly scoped grounding correction. No evaluator labels or answer/support fields were used to derive the rule.
- Correction: preserve the marker on Task11MentionEvent; pass a task-neutral explicit_continuity signal to the common L0 grounder; resolve only to the immediately preceding source subject when the explicit marker is present and grammatical gender matches. A mismatch or missing antecedent remains unresolved. Without the explicit cue, the prior unique-candidate rule remains; ambiguous candidates are still quarantined. No generic recency tie-break is introduced, and no labels are used by the predictor.
- Evidence recording correction: include per-query abstention reasons and unresolved mention diagnostics in evaluation output; preserve the complete independent Lane C baseline evaluation envelope (including both Task 11 nearest-compatible and recency-only metrics) in each unit artifact and require it in aggregate acceptance. Diagnostics must reference events from the same frozen validation story.
- Lane A thresholds, source/partition identities, seed, four-unit matrix, label firewall, checkpoint/rollback/replay checks, and 10,800-second operational ceiling remain unchanged. Prior run #27 artifacts remain immutable. This is a new implementation attempt, not a relabelling or overwrite of the prior result.
- Next action: run repository and Wave 2 contract CI, then execute the same four concurrent units under fresh run identities. Compare against run #27. Treat Lane A acceptance independently from Lane B learning diagnostics and Lane C baselines; do not promote a feasibility claim unless all original thresholds pass.

- Implementation review before the next run also made antecedent-witness recovery follow explicit continuity links back to the source name anchor, retained diagnostics on both successful and abstained observed-state decisions, and ensured the aggregate validator reads the complete Lane C report envelope rather than a task-only subobject.

- Workflow trigger coverage was expanded so changes to the Task 11 source adapter and its observed-state, adapter, prediction and integration tests also trigger Wave 2 on the dedicated branch. This closes a path-filter gap that otherwise allowed a grounding change to receive repository CI without rerunning the four-unit feasibility matrix.


## 12. Aggregate acceptance scope repair - 2026-11-29

Wave 2 run #30 (46262915395, commit 846c6313df9efbde23bc03e585c2b81b01e58140) completed all four authorized pilot units and uploaded their evidence. Aggregate acceptance then failed during report assembly with NameError: task11_baselines is not defined. The Lane C baseline mapping was validated inside _assert_unit_integrity but was not returned to the caller constructing the aggregate report.

The repair returns the validated Task 11 Lane C mapping from the integrity helper and captures it in accept(). The first matched unit supplies the report mapping; each remaining unit must contain an exactly equal mapping or aggregate acceptance fails with an explicit cross-unit consistency error. Baseline definitions and scores are not recomputed or changed.

Regression coverage checks that the validated mapping is returned, carried into the aggregate report and cross-checked across units. The four run #30 unit artifacts remain immutable and are intended inputs for a separate aggregate-only reacceptance. No matrix unit is to be rerun solely to repair this report-scope defect.

All research safeguards remain unchanged: four matched HLA/HLB by learning/no-learning units, frozen source/manifest/partition and native identities, independent Lane C baselines, no evaluator-label access during prediction, exact rollback/restore/replay, unchanged Lane A thresholds, the 10,800-second operational ceiling, and explicit reporting of memory qualification exceedances. This repair does not establish coreference-edge accuracy and does not authorize official-test, confirmatory, 120-unit, or scaling-qualification work.


## 13. Aggregate-only reacceptance harness - 2026-11-29

A dedicated aggregate-only workflow, .github/workflows/task11-wave2-reaccept-run-30.yml, retrieves the four immutable pilot artifacts and frozen input manifest from Wave 2 run 46262915395, then executes the corrected aggregate verifier. Its one-shot commit-message guard is distinct from the [wave2-pilot] execution guard. It does not rebuild or execute any HLA/HLB unit and does not open additional data or labels. This permits the run #30 report-scope repair to be verified without repeating the expensive scientific workload. The contract suite also exercises accept() with four synthetic matched units and checks that cross-unit Lane C disagreement is rejected.


## 14. Run #30 aggregate-only reacceptance result - 2026-11-29

The aggregate-only workflow completed successfully in run 46280976241 (commit f7d096fd625c706e22db85a8ab7d2a79c06130ad). It downloaded the frozen input manifest and all four original unit artifacts from run 46262915395, reran scripts/accept_babi_task11_feasibility.py, and uploaded acceptance artifact 15317792328 (task11-wave2-run-30-reacceptance). The report status is COMPLETE_EVIDENCE, pilot_unit_count is 4, and scientific_decision is LANE_A_FEASIBILITY_PASS. All six frozen Lane A criteria passed for each unit. This is an aggregate-only reacceptance of the original evidence, not a new experiment or a rerun of any matrix unit.

The new full four-unit aggregate regression test passed in the Python 3.10 and 3.12 Wave 2 contract suites in run 46280976162; the repository unit/invariant suites also passed on both Python versions in run 46280976161. The pinned native runtime build passed in run 46280976162. The Task 11 manifest-preparation job was still completing at the time this ledger entry was written; neither that prerequisite job nor the absence of a new pilot launch changes the aggregate-only reacceptance result.

Interpretation remains bounded: Lane A exactly matches the nearest-compatible-antecedent baseline (1.000 exact match, 1.000 support-witness recall, 0 false-witness rate) and exceeds the recency-only baseline (0.704 exact match, 0.3255 support-witness recall, 0.349 false-witness rate). Therefore the pilot establishes feasibility for this observed-state Task 11 validation scope, but does not demonstrate an advantage over the simpler nearest-compatible baseline. The official answer labels still do not independently evaluate antecedent edges.

Lane B remains weak: HLA/full-learning exact match and coverage are 0.030 with 0.970 abstention; HLB/full-learning, and both no-learning controls, have zero learned-prediction coverage and abstain on all 1,000 queries. This does not demonstrate effective learned prediction. The two full-learning runs remain failures against the deferred former memory ceilings: HLA reached 1,140.26 MiB Python allocation / 2,340.47 MiB worker RSS, and HLB reached 1,238.21 MiB / 2,511.63 MiB. Both satisfied active task-solving safeguards, including the 10,800-second wall stop, but are not memory-qualification passes. These measurements remain open for the later resource/scaling qualification phase.
