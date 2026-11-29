# Integrated Leptograph Capability Ledger v1.0

**Ledger ID:** HLG-INTEGRATED-LEPTOGRAPH-CAPABILITIES-v1  
**Date opened:** 2026-11-28  
**Status:** proposed architecture programme; capability promotions are evidence-gated  
**Scope:** Aberconics–D2C–Leptograph research, with the relational-Grassmannian repository as the active implementation/evidence home  
**Architecture baseline:** H0 shared three-level hierarchy; H1 HLA/HLB workload-conditional alternatives  
**Companion record:** [H1 five-workstreams ledger](HLG_H1_FIVE_WORKSTREAMS_LEDGER.md)

---

## 1. Purpose and governing claim boundary

This ledger connects the research programme's architectural capabilities to implementation, task evidence, transfer evidence, continual-learning evidence and confirmatory evidence. It is not a roadmap of features to implement at any cost, and it is not evidence that the integrated architecture already exists.

The intended research objective is a hierarchical relational learning architecture that can acquire, represent, retain, compose, adapt and retrieve structured knowledge across tasks and over continued experience. bAbI is an initial controlled empirical route for testing component capabilities. It is not the definition or final boundary of Leptograph.

**Current architectural claim:** H0 supplies a shared three-level contract; H1 has validated two different evidence-handling strategies, HLA and HLB, under specified synthetic task conditions. A general integrated learning architecture, cross-task transfer, continual retention and broad generalisation remain unestablished.

## 2. Capability promotion scale

A capability may only be promoted when the corresponding evidence exists. A higher level implies all lower levels are satisfied.

| Level | Meaning | Minimum evidence |
|---|---|---|
| Proposed | Defined concept and contract | Explicit semantics, owner, inputs/outputs, risks and falsifiable tests |
| Implemented | Code exists | Reviewed implementation, unit/integration tests, versioned contract and deterministic state handling |
| Task-validated | Works on a frozen task evaluation | Independent scoring, frozen partitions, label firewall, baselines, witnesses and limitations |
| Cross-task validated | Reused across a distinct task | Same core mechanism, no task-specific reasoning substitute, independently frozen evaluation |
| Continual validated | Survives subsequent learning | Retention, interference, adaptation cost, rollback and resource evidence across a declared sequence |
| Confirmed | Survives sealed challenge | Frozen candidate, generated challenge specification/seeds/hashes, independent scoring and integrity/resource gates |

A deterministic task executor, source-observed answer, or non-oracle baseline may be a necessary comparator; none alone establishes that the learning architecture has acquired the capability.

## 3. Capability register

The initial register deliberately separates concepts that are often collapsed into a single “reasoning” score.

| ID | Capability | Architectural owner (proposed) | Current promotion | Main evidence gap |
|---|---|---|---|---|
| C01 | Evidence ingestion and provenance | Shared adapter/observation contract | Implemented in bounded H0/H1 paths | Cross-task source/provenance parity |
| C02 | Entity identity and reference resolution | L0 grounding + entity-resolution service | Proposed / partially implemented | Leakage-safe mentions vs inferred bindings; independent gold |
| C03 | Relational and event-role representation | L1 relational layer | Implemented in bounded task paths | Task 11 independent validation; cross-task reuse |
| C04 | Temporal representation and story-local state updates | L2 state layer + observation ledger | Proposed as shared contract | Separate observed updates from learned transition predictions |
| C05 | Relational and temporal composition | Shared composition/query layer | Task-specific evidence only | Generalisation to new structures/depths |
| C06 | Query interpretation and answer production | Query contract and task adapter | Partially implemented | Separation of interpretation, retrieval, prediction, witness and abstention |
| C07 | L0/L1/L2 learning and prediction contracts | Shared learning runtime | Implemented primitives; Task 11 result weak | Independent layer-wise prediction/evaluation and causal ablations |
| C08 | Persistent relational memory and retrieval | HLB canonical relation store | Task-validated in prior H1 no-replay condition | Realistic scale, memory, write/lookup latency and transfer |
| C09 | Current-evidence readout and replay | HLA | Task-validated in prior H1 replay conditions | Broader data/noise/generalisation conditions |
| C10 | Adaptation, consolidation and retention | Shared learning lifecycle | Proposed / partially implemented | Multi-task sequence, retention and interference evidence |
| C11 | Integrity, rollback, checkpoint/restore and determinism | Shared runtime lifecycle | Implemented in bounded H0/H1 paths | Lazy temporal-credit path full exactness and runtime requalification |
| C12 | Resource scaling and execution efficiency | Runtime/profiling layer | Diagnostic profiling only; full scaling qualification deferred | Reopen memory/RSS ceilings, workload-size curves and the later one-hour scaling objective after Task 11 task-solving evidence |
| C13 | Task adapters and unseen-task generalisation | Adapter boundary + common representation | Proposed | Demonstrate reuse without task-specific solver logic |

**Promotion discipline:** C08 and C09 retain the narrow H1 evidence boundary. Their earlier task validation does not imply cross-task, continual or confirmed status. C12 is not task-validated: a bounded diagnostic profile is not a full-unit resource qualification.

## 4. Shared architecture contract

The intended common pipeline is:

1. **Input adapter:** parses a task's surface format into the shared representation; it does not answer the task.
2. **Observation/evidence layer:** records what was observed, when it occurred, when it became available, where it came from and which source evidence supports it.
3. **Grounding/entity layer (L0):** maintains observed mentions, candidate identities, bindings, ambiguity and resolution provenance.
4. **Relational/event layer (L1):** represents typed relations, event roles, participants and compositional structure.
5. **Temporal/state layer (L2):** tracks state over time and context; keeps direct source updates distinct from learned transition hypotheses.
6. **Learning layer:** learns reusable features, relation patterns, temporal dependencies and abstractions at declared levels.
7. **Composition/query layer:** interprets queries, composes supported relations/state, retrieves evidence and distinguishes learned prediction from exact answer.
8. **Answer/evidence contract:** returns answer, witness set, provenance/state version, confidence or abstention reason.
9. **Lifecycle layer:** supports adaptation, consolidation, checkpoint/restore, transaction rollback, deterministic replay and integrity checks.
10. **Evaluator:** independently scores answers, witnesses, prediction, calibration, coverage and generalisation without exposing evaluator labels to the learner.

HLA and HLB remain distinct strategies behind this common contract:
- **HLA:** current-evidence/readout path without a persistent canonical relation-instance store.
- **HLB:** bounded canonical typed relation store retaining relation identity and witnesses.

A hybrid is a future hypothesis, not a default design choice. Any hybrid must demonstrate an advantage over matched HLA and HLB under the same resource and evidence constraints.

## 5. Task progression and intended capability contribution

| Task | Capability emphasis | Role in the programme |
|---|---|---|
| bAbI 3/5 | Entity references, object movement, event roles, relational consistency | Foundational reference capability and regression controls |
| bAbI 11 | Coreference/entity-specific state and temporal location tracking | Tests whether entity grounding and temporal state cooperate |
| bAbI 14 | Temporal ordering and composition | Extends temporal representation beyond current-state tracking |
| bAbI 19 | Multi-step spatial/path composition | Tests compositional relational structure |
| bAbI 2/4 | Simpler controls | Helps isolate which capability is needed for harder tasks |

The progression is not an assertion that success on one task automatically transfers to another. Each task needs its own input contract, non-oracle baselines, partitions, scoring and limitations. Shared capability claims require matched cross-task tests.

## 6. Task 11 evidence and unresolved architectural issue

### 6.1 Current result boundary

The Task 11 Wave 1 campaign is not accepted. At the frozen branch point recorded in the Task 11 campaign ledger, both full-learning units exceeded the one-hour unit ceiling; no-learning units passed. The resource/integrity gate was skipped, and the remaining 116 units were not authorised. Those failed attempts remain immutable evidence and must not be rerun under the same keys.

The Task 11 validation answer results were weak: HLA achieved 15/1,000 exact answers (1.5%) and HLB achieved 0/1,000; both abstained heavily. The nearest-compatible non-oracle baseline scored 1.000 exact match on that validation split. This is a Task 11 failure of the current learned answer/prediction path on the tested split, not evidence that Leptograph as a whole cannot perform the task.

### 6.2 Contract hypothesis requiring a versioned review

The current answer path relies heavily on a learned L2 transition conditioned on entity and previous location, then rejects conflicting or ambiguous transitions. The inspected model snapshots show that the same context can have multiple destinations across stories. This produces many conflicts/abstentions.

The proposed architectural distinction is:

- a source-observed location update changes the current story-local state;
- learned temporal structure predicts or generalises transitions from experience;
- query retrieval reads the state/evidence available at the query cutoff;
- final answers and witnesses are returned only with valid provenance.

A learned global transition should not be an unnecessary gate to reading a state that the current story has already directly observed. This is a hypothesis to test, not an approved change to the frozen Task 11 contract. A new contract must version the semantics and define independent tests for observation update, learned prediction, retrieval, answer/witness and abstention.

### 6.3 Evaluation requirements

- Keep evaluator labels sealed from all learner inputs.
- Separate raw mention observations from inferred antecedent/entity bindings.
- Do not claim independent antecedent/coreference gold from official Task 11 labels where it is absent.
- Keep deterministic answer executors and non-oracle baselines as separate comparators.
- Score answer exact match, witness correctness/recall, false witnesses, coverage, abstention reasons, layer-level predictions and resource cost.

## 7. Runtime profiling and lazy temporal-credit diagnostic

### 7.1 Provenance

Bounded diagnostic workflow: [run 46161989624](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46161989624).  
Profile branch at the time of execution: `research/task11-runtime-profiling-v1`; profile commit: `38b43cebd47adaddc46de80f2051606422a56e7f`.  
Pinned native source commit: `48228f8c326c0e8546855eb898d374453d705b77`.  
Native library SHA-256: `f2a657101b5733bd750e3a18f39f457aa53e1d36481afc1a9b31ad7ea6a99375`.  
Frozen diagnostic input manifest SHA-256: `e5194b996660a43022fa4ab4f579bf6ad32a0378cb4ed55fe7d53db4c32e02a4`.  
Source SHA-256: `edfcd97fecd4a5045af25e1790cf1408856ae362c39521b1b69cd32b88ec0ced`.  
Reserved diagnostic seed: `953099` (not a campaign seed); 128 warm-start stories, 32 online-adaptation stories, 32 validation queries; 1,280 warm events and 320 online events. No training/evaluator labels, official test queries or confirmatory labels were loaded.

Artifacts:
- HLA artifact ID `15269733887`, JSON SHA-256 `0f15e670143a1695c0816363029656927bef558f718132ee99e60a6923f073b0`, ZIP SHA-256 `fd86922850c61f522ca04c1e9f82851fa520e1997d7a9dc4d74a98a7b446a72c`.
- HLB artifact ID `15270096860`, JSON SHA-256 `2bf3868f3498a30792e4998ab5a59264d6a571d63c5ee2aea3eb74ed08a155e7`, ZIP SHA-256 `aa70d20b4c0b09b4ead6e44c3195a150add73c73242457058dd3ac8013a39014`.

### 7.2 Eager reference versus lazy candidate

| Metric | HLA eager | HLA lazy | HLB eager | HLB lazy |
|---|---:|---:|---:|---:|
| Uninstrumented elapsed time | 76.086 s | 72.863 s | 49.773 s | 47.677 s |
| Lazy speedup vs eager | — | 1.0442× | — | 1.0439× |
| Instrumented elapsed time | — | 73.579 s | — | 48.542 s |
| Instrumentation overhead vs lazy uninstrumented | — | 0.716 s / 0.98% | — | 0.865 s / 1.81% |
| Peak Python allocation (lazy instrumented) | — | 52.08 MB | — | 57.20 MB |
| Checkpoint size | 8.80 MB | 8.80 MB | 9.53 MB | 9.53 MB |

Eager and lazy runs matched the checkpoint, model, final learning-state and prediction fingerprints within each architecture. The diagnostic profile reported PASS. This is evidence of a roughly 4.4% improvement in this bounded sample, not a demonstrated full-unit improvement or proof that the 3,600-second ceiling will be met.

### 7.3 Component measurements

Component timings are nested in the profiled runtime and must not be summed as independent wall-time components.

| Component | HLA | HLB | Work count |
|---|---:|---:|---|
| Eligibility scans | 50.267 s | 31.966 s | 4,368 calls; 3,926,653 entries scanned/returned |
| Temporal-credit updates | 39.529 s | 25.089 s | 2,768 calls; 1,562,705 eligibility entries |
| Native checkpoint | 1.609 s | 1.023 s | 1,600 calls |
| Prediction journaling | 0.336 s | 0.224 s | 7,798 calls |
| HLB relation index scan | — | 0.000867 s | 21 calls; 26,586 records considered; 2,568 subject candidates |
| HLB relation filtering | — | 0.000396 s | 21 calls; 2,568 transition matches |
| Learning checkpoint | 0.961 s | 0.693 s | 3 calls |
| Learning restore | 0.487 s | 0.359 s | 1 call |
| Prediction journal checkpoint | 0.079 s | 0.072 s | 3 calls |
| Prediction journal restore | 0.109 s | 0.067 s | 1 call |
| Learning transaction checkpoint | 0.045 s | 0.033 s | 1,600 calls |
| Checkpoint wrapper copy | 0.249 s | 0.190 s | 1,600 calls |

The largest measured work lies in eligibility traversal and temporal-credit updates. HLB relation lookup is negligible at this tested occupancy; it is not currently the Task 11 runtime bottleneck. The per-event native checkpoint wrapper was called 1,600 times and accumulated about 1.61 s (HLA) / 1.02 s (HLB); a separately timed composite native checkpoint call itself was about 1 ms. Director restore, at roughly 1.3–1.5 s, is more visible than the native restore call. Prediction journaling remains small in this sample. These nested and differently scoped timings must not be conflated or added together.

### 7.4 Lazy implementation and exactness gate

The candidate introduces a canonical-order lazy eligibility iterator consumed directly by temporal-credit updates, avoiding the intermediate materialised dictionary. The eager path remains available as a reference.

A checkpoint exactness issue was discovered: normalising lazy eligibility values to the current tick changes floating-point multiplication grouping after restore/continuation. Eligibility checkpoint schema v2 therefore stores raw value and last tick; schema v1 remains readable. The mode is execution metadata and is deliberately excluded from model-state parity comparisons, while a runtime checkpoint must still restore into a matching execution mode.

Targeted tests are being used to establish:
- eager/lazy model-state and prediction parity;
- exact transaction rollback;
- exact checkpoint restoration and deterministic continuation;
- schema-v1 backward compatibility;
- proof that the lazy path does not materialise the eligibility mapping.

**Targeted-test status:** PASS. The parity test now compares model state independently of execution-mode metadata; same-mode checkpoint restore retains and validates the mode. Exact transaction rollback, checkpoint restoration/continuation, eager/lazy parity, lazy non-materialisation and schema-v1 compatibility all pass in the repository suite on Python 3.10 and 3.12 (workflow [46162717491](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46162717491)). The dedicated runtime-contract workflow passed on both versions at commit `a6d15ccc` (workflow [46162573443](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46162573443)). This does not promote C12: the bounded profile is not a full-unit resource qualification.

## 8. Requalification protocol — fixed one-hour limit

The original Task 11 Wave 1 attempts remain preserved as failed attempts. The scientific unit wall limit remains **3,600 seconds**. The 180-minute GitHub Actions job timeout remains diagnostic/evidence-upload allowance only and does not change the scientific limit.

Before any requalification:
1. Complete targeted tests for lazy/eager parity, exact rollback, checkpoint restore/continuation and backward compatibility.
2. Pass full repository tests and runtime-contract checks on supported Python versions.
3. Run a resource preflight using the pinned native runtime and a separately identified diagnostic key; record runtime, peak memory/RSS, checkpoint size/restore, component profile, hashes and worker conditions.
4. Explain the measured improvement and projected full-unit resource margin without assuming linear scaling unless validated.
5. Freeze a new versioned Task 11 requalification protocol and new run keys/attempt IDs. Preserve prior failed artifacts and results; never rerun or overwrite the failed Wave 1 keys.
6. Require the Wave 1 resource/integrity gate to pass under the unchanged 3,600-second ceiling before authorising any remaining campaign units.

No candidate selection, full campaign continuation, official test evaluation or confirmatory challenge is authorised by this profiling work.



### 8.1 Requalification decision — NO-GO at this point

**Decision:** do not start Task 11 requalification yet. Keep the 3,600-second per-unit limit unchanged and preserve the failed Wave 1 attempts.

The eager-to-lazy speedup measured in this bounded sample is approximately 1.044× for both architectures. Applying that ratio illustratively to the prior 6,650–6,718 second Wave 1 full-learning runtimes still leaves approximately 6,370–6,435 seconds (about 106–107 minutes), far above the one-hour ceiling. This is only a scale illustration, not a validated extrapolation; it is nevertheless enough to show that the current lazy candidate does not establish an adequate resource margin.

The lazy implementation is accepted as an exactness-tested candidate path, not as a requalification fix. It removes intermediate mapping materialisation but still traverses millions of eligibility entries and updates a large temporal-credit weight map. The next optimisation investigation should test whether an incremental/deferred credit accumulator can reduce repeated per-error history traversal while preserving event cutoffs, channel routing, exact model-state semantics, transaction rollback, checkpoint/restore and deterministic continuation. That design requires a separate targeted protocol and benchmark before integration.

A new requalification path may be considered only after that optimisation (or another measured improvement) passes targeted tests, full CI, resource preflight and a new versioned protocol with fresh run keys. No original Wave 1 key may be reused. The profile artifacts are currently retained by GitHub Actions subject to the repository's maximum retention (90 days); their IDs, internal hashes and ZIP hashes above are recorded here.

### 8.2 Task-solving-first direction — ACTIVE

The research priority is to establish whether the shared Leptograph architecture can **solve Task 11 accurately**, before spending further effort on resource qualification or broad architecture certification. This is the active direction and supersedes the earlier sequencing that made a separate resource preflight a prerequisite to the task-solving pilot.

The architectural hypothesis is explicit:

1. Source observations update story-local state directly, with event time, availability time, story identity and source provenance preserved.
2. L0 grounding resolves entity references only where supported; ambiguous references remain ambiguous and must not be resolved by recency alone.
3. Query retrieval reads the target entity's observed state at the query cutoff and returns source-event witnesses.
4. Learned temporal prediction remains a distinct lane. It must be scored for its own accuracy, coverage, calibration where defined, and generalisation. It must not block retrieval of a state already established by permitted source observations.
5. Final answer accuracy and witness correctness are evaluated independently of the learning-prediction score.

The primary task-solving target remains exact match 1.000, support-witness recall 1.000, false-witness rate 0, and full coverage on the predeclared answerable validation queries. These thresholds are frozen and must not be weakened after results are seen. The nearest-compatible baseline remains a separate comparator and may never be used as a candidate fallback.

The initial comparison remains HLA/HLB × full_learning/no_learning at the fresh Wave 2 seed 953110. The no-learning conditions are essential controls for determining whether source-grounded state solving works independently of cross-story learning. The full-learning conditions establish whether the learned machinery contributes useful prediction or task accuracy rather than merely consuming resources.

#### Gate triage for the task-solving phase

**Remain active — directly protects task correctness or learning claims**
- Correctness of source observation, entity grounding, cutoff visibility, story reset and state updates.
- Answer exact match, answerable-query coverage, witness recall and false-witness thresholds.
- Separate measurement of Lane A observed-state answers and Lane B learned temporal predictions.
- Learning/no-learning condition identity, training/validation separation, prequential prediction journaling and validation read-only behaviour.
- Label firewall, source provenance, independent baseline implementation and no hidden deterministic solver/fallback.
- Minimum deterministic execution and evidence identity needed to reproduce and interpret a result.

**Deferred — close as blockers for this task-solving phase, retain as recorded follow-up work**
- The former 1,024 MiB Python-allocation and 2,048 MiB worker-RSS qualification ceilings.
- Full-unit resource preflight as a prerequisite to starting the task-solving experiment.
- One-hour scaling qualification, workload-size curves, throughput optimisation and resource-margin certification.
- Broad runtime qualification, storage-capacity scaling and long-horizon checkpoint performance beyond the minimum needed to complete and preserve the task-solving run.
- Cross-task, continual-learning and sealed generated-challenge promotion gates.

Deferred does not mean passed. The Wave 2 preflight's measured memory exceedances remain recorded as observations and must be reopened for the scaling phase. A conservative operational stop and the GitHub runner's actual execution limits still apply; a run must not be allowed to corrupt state or lose evidence.

#### Execution sequence

1. Finish the small contract/provenance corrections and run the relevant correctness suite.
2. Freeze the task-solving contract, source/partition identities, seed 953110, code/native identities and four run keys.
3. Run the four matched units without making the deferred memory ceilings a pilot blocker. Capture elapsed time, Python allocation, RSS, checkpoint and artifact sizes as diagnostics.
4. Evaluate Lane A task answers and witnesses against the frozen validation targets.
5. Evaluate Lane B learned predictions separately; report whether learning improves accuracy, coverage or generalisation relative to no-learning controls.
6. Diagnose failures by mechanism. Do not substitute baseline answers, tune against evaluator labels, or relax thresholds.
7. Reopen resource/scaling gates only after the task-solving evidence is understood, or earlier if an operational limit threatens safe execution or evidence integrity.

This sequencing is a research-priority change, not a claim that resource qualification passed. The earlier Wave 1 and Wave 2 records remain immutable, and the original v1.1 campaign is not resumed. The four-unit Wave 2 feasibility track remains separate from the 120-unit campaign.

## 9. Programme sequence and gates

| Phase | Work | Exit condition |
|---|---|---|
| P0 | Freeze this capability ledger and maintain H0/H1 evidence boundaries | Capability owners and promotion criteria reviewed |
| P1 | Complete runtime profiling and eager/lazy exactness tests | Targeted tests + full CI pass; immutable artifacts |
| P2 | Task 11 architecture-feasibility contract, tests and bounded pilot (separate v1.0 protocol) | Lane A task-solving criteria pass; Lane B learning results separately reported |
| P3 | Generalisation across unseen structures and Tasks 14/19 | Shared mechanisms transfer under independent frozen tests |
| P4 | Continual learning and capability retention | Retention, adaptation cost and interference measured |
| P5 | Scaling qualification | One-hour target and larger workload/resource margins demonstrated |
| P6 | Sealed generated challenge and broader generalisation | Frozen candidate, sealed labels, integrity/resource acceptance |


No later phase is automatically authorised by completion of an earlier phase. Frozen Task 3/5 evidence remains unchanged and is used as a reference, not rewritten.

## 10. Open questions and explicit non-claims

- Does the lazy temporal-credit candidate retain its exactness under the full production Task 11 event order and transaction lifecycle?
- Does its bounded 4.4% speedup persist at full workload scale, and is it enough to satisfy the fixed one-hour limit?
- Are repeated eligibility traversals still the dominant cost after lazy streaming, or does temporal-credit weight-map growth become the next bottleneck?
- Can observed state updates be separated cleanly from learned transition prediction without weakening witness/provenance guarantees?
- Which capabilities transfer from Tasks 3/5 into Task 11 and later Tasks 14/19 without bespoke reasoning code?
- What are the resource and retention costs of HLB's canonical relation store at substantially larger occupancy?
- Does a hybrid architecture offer a measured advantage, or merely combine both architectures' costs?

This ledger does not claim that Leptograph has already achieved general relational intelligence, open-world reasoning, cross-task transfer, continual learning or broad generalisation. Those remain falsifiable research objectives.
