# Task 11 Architecture Feasibility Protocol v1.0

**Protocol ID:** HLG-BABI-TASK11-ARCHITECTURE-FEASIBILITY-v1.0  
**Status:** DRAFT — approved direction; implementation and execution gates remain open  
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

## 2. Resource policy for this feasibility track

The corrected 10,800-second limit is the operational wall-time pass/fail ceiling for this feasibility track.

To keep execution bounded and preserve evidence-upload time, each feasibility unit has a **10,800-second (180-minute) operational stop limit**. This is an execution safety boundary, not a performance target and not a scaling qualification. The GitHub Actions job timeout must exceed 180 minutes sufficiently to leave time for setup, diagnostics and immutable evidence upload; it is a separate execution envelope and must not truncate the evidence-upload step.

The following integrity and capacity ceilings remain unchanged because Wave 1 did not identify them as the limiting factor:

| Measure | Feasibility-track ceiling |
|---|---:|
| Worker RSS | 2,048 MiB |
| Peak Python allocation | 1,024 MiB |
| Full checkpoint | 512 MiB |
| Evidence artifacts per unit | 256 MiB |
| HLB relation store | 262,144 records |
| Event-resolved eligibility ledger | 131,072 records |
| Operational unit stop | 10,800 s |

Exceeding an integrity or memory/capacity ceiling remains a stop/failure. Runtime above 10,800 seconds is an operational stop and must be preserved as an incomplete attempt.

No additional temporal-credit optimisation is required before this feasibility test. The eager reference and exactness-tested lazy stream may be used, but the selected implementation, checkpoint mode and source fingerprint must be frozen before execution. Do not combine further performance changes with the architecture-contract change.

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

No feasibility unit may start until all are complete:

1. **Contract design review:** freeze schemas and semantics for source observation, L0 binding, story-local state update, learned prediction, query retrieval, answer/witness and abstention.
2. **Leakage audit:** demonstrate that raw mentions and source observations are distinct from inferred bindings; evaluator labels remain inaccessible to learner and prediction modules.
3. **Targeted tests:** test event order, cutoff visibility, entity ambiguity, unresolved pronouns, multiple entities, state changes, witness provenance, answer abstention and story reset.
4. **Lifecycle tests:** exact transaction rollback, checkpoint/restore into a fresh runtime, deterministic continuation and replay; include eager/lazy mode identity.
5. **Baseline independence:** candidate modules do not call or import the nearest-compatible or recency baseline implementations.
6. **Full repository CI:** all supported Python versions and native-runtime tests pass.
7. **Resource preflight:** one separately identified diagnostic workload confirms memory/checkpoint limits and that a full feasibility unit is operationally plausible under 10,800 seconds. The preflight is not one of the four pilot units.
8. **Freeze:** assign a new source commit, native dependency identity, protocol fingerprint, manifest hash, four fresh run keys and artifact paths. Do not reuse Wave 1 keys, seed 953100, retired seed 953099, or the frozen campaign's unit identity.

If a gate fails, stop and preserve evidence. Do not launch the four-unit pilot.

## 7. Pilot interpretation and stop rules

A Lane A pass means only that the tested common architecture can solve the frozen Task 11 validation split with source-grounded answers and witnesses under the revised contract. It does not prove cross-task transfer, unseen-task generalisation, continual learning, or broad relational reasoning.

A Lane A failure means the architecture has not yet demonstrated Task 11 solving under this contract. Inspect and document the failure mechanism; do not lower thresholds or substitute baseline outputs.

A Lane B failure does not erase a Lane A task-solving pass, but it prevents claims that cross-story learned temporal prediction is established.

Stop immediately for label leakage, source/partition mismatch, invalid witness provenance, nondeterministic replay, checkpoint corruption, exceeded memory/capacity ceiling, or the 10,800-second operational stop. Preserve every partial/failed attempt and assign a new attempt identity to any subsequent run.

## 8. After feasibility: generalisation and scaling

Only after the architecture demonstrates the Lane A capability should the programme move to:

- **Generalisation:** unseen entity names, held-out relational/temporal compositions, longer contexts, distribution shifts, Tasks 14 and 19, and cross-task reuse of the same shared mechanisms.
- **Continual learning:** retention, interference, adaptation and consolidation over task sequences, with frozen capability-retention tests.
- **Scaling:** revisit eligibility traversal, temporal-credit update complexity, journaling, checkpointing, HLB relation-store occupancy, memory, throughput and the original three-hour per-unit operational ceiling. Optimisation is then judged against a demonstrated capability baseline so that performance work does not obscure whether the architecture actually solves the task.

A separate scaling protocol must measure the three-hour per-unit ceiling with workload-size curves and resource margins. This feasibility protocol does not repeal or rewrite the amended Task 11 resource requirement; it establishes a different, explicitly bounded question.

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

**Protocol status:** draft. The architecture contract, targeted tests, full CI, resource preflight, manifest and new run identities are not yet complete.

**Execution status:** NOT STARTED. No new Task 11 unit or campaign run has been launched under this protocol.
