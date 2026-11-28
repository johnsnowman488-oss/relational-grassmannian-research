# Integrated Leptograph Capability Ledger — v1

**Status:** architectural direction recorded; capability promotion remains evidence-gated.  
**Created from:** Task 11 Wave 1 baseline commit `21756a82a619e58b7573d3576f7bff2815b9de3f`.  
**Scope:** H0/H1 shared hierarchy, HLA/HLB, bAbI capability progression and future integrated learning architecture.

## 1. Architectural notice

The bAbI programme is to be treated as a cumulative route toward an integrated Leptograph learning architecture, not as a collection of independent task-specific solvers. The target system should acquire, represent, retain, compose, retrieve and adapt structured knowledge across tasks while preserving evidence provenance, temporal order, rollback integrity and explicit uncertainty.

The architecture must separate a task's input/output adapter from the shared learning and reasoning machinery. A task adapter may translate a story and query into common representations; it must not silently implement the reasoning that the experiment is intended to measure.

This notice is a research direction and organising ledger. It does **not** claim that the integrated architecture or all listed capabilities have been implemented, validated or confirmed.

## 2. Shared architectural capability map

| Capability | Intended responsibility | Evidence required before promotion |
|---|---|---|
| Evidence ingestion and provenance | Convert source observations into typed, time-stamped, attributable events without importing evaluator labels | Leakage tests, source/evaluator separation, deterministic replay and provenance checks |
| Entity identity and reference resolution (L0) | Represent mentions, candidate bindings, uncertainty and identity continuity | Independently scored reference tasks; ambiguity and novel-entity controls |
| Relational structure and event roles (L1) | Represent typed relations, event participants, role bindings and relation patterns | Held-out relational prediction and witness-integrity evaluation |
| Temporal state and updates (L2) | Maintain story-local state from observations and model temporal dependencies | Temporal ordering/state reconstruction tasks; late-arrival and cutoff tests |
| Relational/temporal composition | Compose multi-edge and multi-step structures while retaining exact witnesses | Tasks 14/19 and generated depth/generalisation challenges |
| Query interpretation and answer production | Map queries to capability requirements and produce answer, evidence, uncertainty and abstention reason | Independent answer scoring, witness precision/recall, false-witness and coverage measures |
| Hierarchical prediction and learning | Learn and evaluate distinct L0/L1/L2 predictions without confusing predictions with observations | Prequential prediction contracts, calibration, independent target scoring |
| Persistent relational memory (HLB strategy) | Retain typed source relations, indexes and witness identity across no-replay intervals | Capacity, integrity, retrieval latency, storage and exact rollback/checkpoint tests |
| Current-evidence readout (HLA strategy) | Reason from query-visible evidence without a canonical persistent relation-instance store | Replay/no-replay comparisons and exact witness validation |
| Adaptation and consolidation | Update parameters/representations, isolate candidates, consolidate and preserve incumbents | Online adaptation, candidate isolation, exact promotion/rollback and retention tests |
| Cross-task retention and transfer | Reuse acquired capabilities across tasks without bespoke task reasoning | Sequential learning, transfer controls, interference and forgetting measures |
| Runtime integrity and reproducibility | Preserve deterministic state, checkpoint/restore, rollback and evidence identity | Paired exact-state/fingerprint tests on compiled native runtime |
| Resource scaling | Bound runtime, memory, checkpoint size and retrieval/update cost | Component-level profiles, scale curves and frozen resource preflight |
| Task adapters and generalisation | Add new task formats while preserving common capability contracts | Adapter-only additions, unseen task distributions and sealed generated challenges |

## 3. Observed-state versus learned-prediction boundary

A source observation may update the current story-local state directly, subject to its event/observation time and provenance. A learned model may predict future state, infer a latent relation, resolve an uncertain reference, or estimate a transition. A learned prediction must not be an unnecessary gate on reading a state that has already been directly observed.

These are distinct operations and must remain distinguishable in implementation, logs and evaluation:

1. **Source observation:** immutable evidence received from the task adapter.
2. **Derived state update:** deterministic update of the current episode's state from admitted observations.
3. **Learned prediction:** a prequential model output issued from an explicit evidence cutoff.
4. **Answer construction:** query-specific selection/composition of observed and derived state, with provenance.
5. **Evaluation:** evaluator-only labels applied after predictions/answers have been committed.

This is a design principle to test, not permission to silently change the frozen Task 11 prediction contract. Task 11's observed Wave 1 failure and its proposed state-update/prediction separation require a separately versioned design and evaluation protocol.

## 4. HLA and HLB remain complementary strategies

- **HLA:** current-evidence/readout strategy; no canonical relation-instance store. Exact claims must be checked against evidence available to the query.
- **HLB:** bounded canonical typed relation memory with indexes and witness-preserving retrieval. It can retain observed evidence across a no-replay interval, with additional capacity, storage, indexing and consistency costs.

The prior H1 evidence supports a conditional HLB advantage in the tested no-replay outage condition; with replay, HLA catches up. Neither is a universal winner. Future integrated work should preserve both strategies behind common input, prediction, answer, witness, abstention and lifecycle contracts. A hybrid is a hypothesis to evaluate, not an assumed winner.

## 5. bAbI capability progression

| Task family | Primary capability under study | Intended architectural dependency |
|---|---|---|
| Tasks 3/5 | Object/entity references, movement, event roles and relational consistency | Evidence ingestion, L0 grounding, L1 relations, query/witness production |
| Task 11 | Coreference/reference continuity and entity-specific temporal state | Tasks 3/5 grounding plus temporal state, with separate learned prediction |
| Task 14 | Temporal ordering and composition | Temporal representation/state plus relational composition |
| Task 19 | Spatial path and multi-step route composition | Typed spatial relations, ordered composition and witness-preserving query |
| Tasks 2/4 | Controls for simpler reasoning requirements | Distinguish capability-specific gains from general task difficulty |

The task sequence is cumulative only where the shared capability is genuinely reused. A task-specific parser, rule or answer shortcut does not count as transfer.

## 6. Capability promotion policy

Each capability receives one status only when its evidence meets the corresponding gate:

1. **Proposed:** conceptual definition only.
2. **Implemented:** code exists and targeted unit/integration tests pass.
3. **Task-validated:** independently evaluated on a frozen task split with leakage controls.
4. **Cross-task validated:** demonstrated on another task without bespoke reasoning being added to its adapter.
5. **Continual validated:** retained after subsequent learning, with adaptation cost and interference measured.
6. **Confirmed:** passes a sealed generated challenge, integrity checks and resource gates under a frozen protocol.

No capability is promoted from deterministic task code, a non-oracle baseline, a single task's answer accuracy, or an unsealed exploratory run alone.

## 7. Current evidence state at the ledger baseline

- H0 shared three-level hierarchy/SOE bridge and H1 HLA/HLB implementations are recorded in their existing implementation ledgers.
- Prior H1 evidence supports retaining HLA and HLB as workload-conditional alternatives, not selecting a universal winner.
- Task 3/5 protocol and recovery work remain frozen reference material; this ledger does not alter them.
- Task 11 Wave 1 run `46141751130` is a failed resource/integrity gate: both full-learning units exceeded the frozen 3,600-second per-unit limit. HLA and HLB no-learning controls passed.
- Task 11 validation performance was poor under the then-frozen prediction path; this is evidence about that implementation/contract and split, not a general impossibility result for Leptograph.
- The Task 11 full-learning attempts and their artifacts are immutable historical evidence. They must not be overwritten or relabelled as successful.

## 8. Immediate architectural and experimental priorities

1. Profile the Task 11 runtime by component before attributing the full-learning cost to eligibility scans.
2. Compare the existing temporal-credit implementation against an incremental/lazy candidate under exact numerical, transaction rollback and checkpoint/restore equivalence tests.
3. Preserve HLA and HLB parity while measuring HLB relation lookup and store costs separately.
4. Keep the per-unit wall limit at one hour. A corrected implementation must pass targeted correctness tests and resource preflight before any requalification campaign.
5. Give requalification a new protocol version, new run/attempt identities and an explicit relationship to the failed Wave 1 record.
6. Revisit Task 11's observed-state/learned-prediction boundary only through a separately versioned contract and independent evaluation.

## 9. Claim boundary

This ledger records the intended integrated architecture and the evidence/promotion policy. It is not evidence of general intelligence, open-world reasoning, arbitrary-depth composition, broad transfer, continual-learning success, or production scalability. Those claims require the corresponding frozen and independently evaluated evidence.
