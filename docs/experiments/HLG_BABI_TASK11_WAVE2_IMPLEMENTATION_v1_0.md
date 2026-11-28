# Task 11 Wave 2 implementation contract v1.0

**Status:** IMPLEMENTATION DRAFT — not yet approved for scientific execution  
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

Operational ceilings are taken directly from protocol v1.0: 9,000 seconds per unit; 2,048 MiB worker RSS; 1,024 MiB peak Python allocation; 512 MiB checkpoint; 256 MiB evidence output. A 180-minute workflow job leaves time for setup and immutable artifact upload after the 150-minute unit stop. An operational stop or integrity breach is an incomplete/failed attempt, not a scientific pass.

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
| Contract design | Common typed observation, grounding and state contracts implemented; CI verification pending |
| Leakage audit | Predictor API is learner/label independent; structural tests added; CI verification pending |
| Targeted tests | Grounding ambiguity, multiple entities, event order, cutoff, story isolation, state changes, witnesses, and abstention tests added; CI verification pending |
| Lifecycle | Transaction rollback, fresh restore and replay checks implemented in runner; native execution not yet performed |
| Baseline independence | Candidate API has no baseline dependency; structural test added; CI verification pending |
| Full repository CI | Not yet accepted for this implementation head |
| Resource preflight | **NOT RUN** |
| Manifest/run-key/code/native freeze | Manifest will be generated by the manual workflow from the downloaded source and built native library; not yet generated |

No Wave 2 preflight or pilot unit has been launched by this implementation. The canonical protocol remains **DRAFT**, and the four-unit pilot remains **NOT AUTHORISED** until all gates pass. No result or status from Wave 1 is modified.

## 8. Claim ceiling

A future Lane A pass would establish only that the tested common architecture solves this Task 11 validation split under the declared observation-grounding contract and bounded execution. It would not establish independent coreference-edge accuracy, learning generalisation, unseen-entity transfer, continual learning, cross-task relational reasoning, performance on official test data, or the original one-hour scaling target.
