# Task 11 Architecture Feasibility Protocol v1.0

**Protocol ID:** HLG-BABI-TASK11-ARCHITECTURE-FEASIBILITY-v1.0  
**Status:** APPROVED  
**Parent evidence:** frozen Task 11 learning campaign v1.1; Wave 1 run 46141751130; runtime profile and eager/lazy exactness record  
**Purpose:** determine whether the shared Leptograph architecture can solve Task 11 under the corrected three-hour per-unit operational ceiling  
**Scope:** Task 11 only; HLA and HLB remain paired; Tasks 3/5 remain frozen; Tasks 14/19 remain locked

---

## 1. Decision and separation of acceptance questions

The original Task 11 campaign v1.1 files and Wave 1 evidence remain immutable. The separate Task 11 resource-limit correction records that the intended per-unit wall ceiling is 10,800 seconds; Wave 1's 3,600-second failure classification is preserved as historical workflow output but is superseded for resource interpretation. The Wave 1 units are not rerun, relabelled or overwritten.

This protocol creates a **separate architecture-feasibility track**. It deliberately separates:

1. **Architecture/task-solving feasibility:** can the common Leptograph pipeline ground entities, update story-local relational/temporal state from source evidence, retrieve the correct state at a query cutoff, and return correct answers with valid witnesses?
2. **Learning/generalisation:** what reusable structure is learned across stories, what predictions transfer to unseen entities or compositions, and whether learned capabilities persist across tasks and continued experience?
3. **Scaling/resource qualification:** can the accepted architecture meet the corrected three-hour per-unit operational ceiling and larger workload/resource targets?

The first question is tested now. Learning generalisation and scaling remain separate subsequent stages. A feasibility pass does not imply cross-story generalisation, continual learning, or three-hour resource qualification.

## 2. Resource policy for the task-solving phase

The intended operational wall-time ceiling is **10,800 seconds (three hours) per unit**, as recorded in the Task 11 three-hour resource-limit correction. This is a conservative execution stop, not a scientific accuracy threshold.

The former 1,024 MiB peak Python-allocation and 2,048 MiB worker-RSS ceilings, full-unit resource preflight, and one-hour scaling qualification are **deferred and are not blockers for the initial task-solving pilot**. Their prior measurements remain immutable evidence. In particular, Wave 2 preflight run 46171340190 exceeded both memory ceilings; that result is not relabelled as a pass. It is recorded for reopening during scaling work.

During the task-solving units, record elapsed time, peak Python allocation, worker RSS, checkpoint size, artifact size and restore/replay diagnostics. Do not suppress or discard resource observations. Stop if the environment approaches an actual execution limit, threatens data integrity, or cannot preserve the required evidence. Do not raise operational limits silently.

The checkpoint, rollback, deterministic continuation, label-firewall and source-provenance protections remain mandatory to the extent needed to ensure that the task-accuracy and learning measurements are valid. Broad resource qualification, memory optimisation and workload-size curves are deferred until after the task-solving result is understood.
## 3. Architecture question and contract under test

The current Task 11 answer path gates story-local state retrieval on a learned global entity/location transition. Wave 1 diagnostics showed this gate can conflict with directly observed story transitions and produce near-total abstention. The feasibility track tests a revised separation of responsibilities:

- **Observation ingestion:** record source events and their provenance, observed time, availability time and story identity.
- **L0 grounding:** resolve entity mentions using only permitted source observations and shared grounding logic; preserve ambiguity and abstention.
- **L2 story-local state update:** update the current entity/location state when a valid source event is observed. This is an observation-driven state transition, not a claim that a cross-story learned model predicted the event.
- **Learned temporal prediction:** separately produce learned transition predictions from model state. A missing or conflicting learned prediction must not erase or block retrieval of directly observed state.
- **Query retrieval:** retrieve the target entity's state at the query cutoff from the story-local state/evidence ledger.
- **Answer and witness:** return the answer with source-event witnesses and provenance. If identity or temporal evidence is ambiguous, abstain with a specific reason.

The answer path must not use evaluator labels, official-test labels, a deterministic answer executor, or a hidden baseline fallback. The nearest-compatible antecedent baseline remains an independent comparator. Shared grounding/state mechanisms must be implemented at the common architecture layer; task adapters may parse and map inputs but may not contain task-specific answer reasoning.

The model's learned transition prediction, the source-observed state update, and the final query answer must be separately journalled and independently scoreable. This is the central architectural hypothesis under test.

## 4. Evaluation lanes

### Lane A — evidence-grounded Task 11 solving (primary feasibility criterion)

Evaluate all 1,000 frozen validation queries, preserving whole-story partitions and query cutoffs. Validation observations may be ingested as source context but cannot update model parameters, thresholds, calibration or candidate state.

Pre-registered acceptance thresholds remain the original strongest non-oracle baseline thresholds:

| Metric | Required |
|---|---:|
| Answer exact match | 1.000 (1,000/1,000) |
| Support-witness recall | 1.000 |
| False-witness rate | 0.000 |
| Coverage on answerable official validation queries | 1.000 |
| Label leakage / evaluator input to learner | 0 |
| Unwitnessed answers | 0 |

No threshold may be relaxed after results are seen. The baseline's 1.000 result is a demanding comparator on this validation split; it does not establish independent coreference gold or generalisation.

### Lane B — learned temporal prediction (separate diagnostic)

Report learned transition predictions, coverage, exactness, calibration if defined, conflicts and abstention reasons separately from Lane A. These results do not get silently substituted for Lane A answers, and Lane A success does not imply learned cross-story prediction has been validated.

Official Task 11 labels do not provide independent antecedent-edge gold. Antecedent top-1, coreference-edge precision/recall/F1 and entity-chain exact match remain **NOT INDEPENDENTLY EVALUABLE** unless a separately reviewed annotation set is created.

### Lane C — independent comparators

Run the frozen nearest-compatible antecedent and recency-only baselines on the identical validation inputs as separate implementations. They may not be imported into or called by the candidate architecture. Preserve their prior accepted scores as historical comparison, not as candidate predictions.

## 5. Small feasibility matrix — not the 120-unit campaign

The initial feasibility pilot contains four fresh unit identities:

- HLA / full_learning / feasibility seed 953110;
- HLB / full_learning / feasibility seed 953110;
- HLA / no_learning / feasibility seed 953110;
- HLB / no_learning / feasibility seed 953110.

This is a four-unit architecture feasibility pilot, not a subset or continuation of the frozen 120-unit v1.1 campaign. It uses a newly generated and hashed whole-story warm/online partition for seed 953110, the same Task 11 source member and the same frozen validation partition. The manifest, exact story membership, event/query ordering, source hash, partition hash, code commit, native dependency commit, build identity and run keys must be frozen before launch.

The no-learning controls establish whether evidence-grounded state tracking works independently of cross-story learning. They are not expected to match learned-prediction metrics; their purpose is to expose whether answer retrieval improperly depends on the global learned transition model.

No additional ablation conditions, seeds, candidate-selection matrix, official test, or confirmatory challenge are part of this initial pilot.

## 6. Pre-execution gates

Only gates that protect task correctness, learning interpretation, reproducibility and research-policy integrity block the task-solving pilot:

1. **Contract design review:** freeze source-observation, L0 binding, story-local state update, learned prediction, query retrieval, answer/witness and abstention semantics.
2. **Leakage audit:** raw mentions and source observations must remain distinct from inferred bindings; evaluator labels must remain inaccessible to learner and prediction modules.
3. **Task-correctness tests:** event order, cutoff visibility, entity ambiguity, unresolved pronouns, multiple entities, state changes, witness provenance, answer abstention and story reset.
4. **Learning-evidence tests:** full-learning/no-learning conditions must be accurately recorded; validation must be read-only; prediction journals must preserve prequential order and separate learned predictions from observed-state answers.
5. **Minimum lifecycle integrity:** deterministic run identity, source/partition hashes, exact rollback, checkpoint/restore and replay sufficient to trust the task-accuracy and learning comparisons.
6. **Baseline independence:** candidate modules do not call or import nearest-compatible or recency baseline implementations.
7. **Relevant CI:** contract and task-specific tests pass on supported Python versions and the pinned native runtime builds successfully.
8. **Freeze:** record source/native identities, protocol fingerprint, manifest hash, four fresh run keys and artifact paths.

A separate full-unit resource preflight and the former Python-allocation/RSS qualification ceilings are deferred. Resource measurements must still be captured during the four units. The three-hour operational stop remains active. If an actual runner constraint, integrity risk or evidence-loss risk is discovered, stop and record it rather than bypassing it.

If a task-correctness, learning-provenance, leakage or minimum reproducibility gate fails, stop and preserve evidence. Do not launch the affected unit until corrected.
## 7. Pilot interpretation and stop rules

**Lane A is the primary task-solving acceptance question.** A pass requires exact match 1.000, support-witness recall 1.000, false-witness rate 0, full coverage on the predeclared answerable validation queries, zero label leakage and zero unwitnessed answers. These thresholds remain frozen.

Lane B is reported independently. A Lane B failure does not erase a Lane A task-solving pass, but it prevents claims that cross-story learned temporal prediction has been established. Compare full-learning and no-learning conditions without allowing learned predictions to overwrite directly observed story-local state.

Stop immediately for label leakage, source/partition mismatch, invalid witness provenance, corrupted or non-reproducible state, or an operational condition that threatens evidence preservation. Memory-ceiling exceedances are recorded as resource diagnostics during this phase and do not alone invalidate a task-accuracy result; they must be reopened for scaling qualification. Runtime above 10,800 seconds is an operational stop and must be preserved as an incomplete attempt.

A Lane A failure means the architecture has not demonstrated Task 11 solving under this contract. Diagnose the failure mechanism; do not lower thresholds or substitute baseline outputs.
## 8. After task-solving: generalisation and scaling

After Lane A task-solving results are established and Lane B learning results are separately analysed, reopen the deferred programme in a deliberate sequence:

- **Generalisation:** unseen entity names, held-out relational/temporal compositions, longer contexts, distribution shifts, Tasks 14 and 19, and cross-task reuse of shared mechanisms.
- **Continual learning:** retention, interference, adaptation and consolidation over task sequences, with frozen capability-retention tests.
- **Scaling:** reopen Python allocation and worker RSS ceilings, eligibility traversal, temporal-credit update complexity, journaling, checkpointing, HLB relation-store occupancy, memory, throughput and resource-margin certification. The original one-hour scaling target remains a later measured objective, not a Task 11 task-solving gate.

A task-solving pass does not imply learned generalisation or resource qualification. A learning-prediction pass does not imply answer accuracy. Each claim is promoted only on its own evidence.
## 9. Research-policy invariants

- Preserve Wave 1 run 46141751130 and all associated artifacts; never retry or overwrite its failed unit keys.
- Keep Task 11 campaign v1.1 frozen and unchanged.
- Do not modify frozen Task 3/5 protocols or evidence.
- Keep measured results, interpretations, hypotheses and plans separate.
- No official test or confirmatory labels before a later, separately authorised phase.
- No hidden deterministic solver, baseline fallback, evaluator-label access or task-specific reasoning hidden in adapters.
- No full 120-unit campaign is authorised by this four-unit feasibility protocol.
- All run identities, source hashes, manifests, native hashes, checkpoints, logs and artifacts are immutable and traceable.
- A feasibility pass is not a scaling pass; a scaling pass is not cross-task generalisation.

## 10. Current status

**Direction accepted:** use the corrected three-hour per-unit operational ceiling; scaling qualification remains separate and requires workload-size curves and resource margins.

**Protocol status:** APPROVED for the four-unit Task 11 task-solving feasibility pilot only (2026-11-29). Approval follows the accepted task-solving-first scope, passing Python 3.10/3.12 full-repository and Wave 2 contract CI, successful pinned native build, and successful source/partition/manifest/run-identity freeze in Wave 2 run #15. The four-unit runner retains hard stops for source/hash mismatch, label leakage, failed rollback/restore/replay, invalid provenance, and the 10,800-second operational ceiling. Deferred resource qualification remains explicitly out of scope; the prior preflight memory exceedances remain recorded and are not reclassified.

**Execution status:** The first authorized trigger reached all four matrix jobs, but the per-unit authorization step rejected the push event because it read only the workflow_dispatch input. No pilot computation began. The workflow now checks both the authorized trigger and this exact APPROVED status before executing a unit.
