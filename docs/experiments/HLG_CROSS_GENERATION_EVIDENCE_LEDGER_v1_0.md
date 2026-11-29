# Cross-generation evidence ledger — M4 through Task 11

**Ledger version:** 1.0  
**Snapshot date:** 2026-11-29  
**Status:** Evidence synthesis; no new experiment was run by this ledger.  
**Purpose:** Separate demonstrated memory/reasoning capabilities from demonstrated learning and prediction, while preserving the lineage and claim limits of earlier campaigns.

## 1. Governing interpretation

This ledger synthesizes existing implementation records, frozen protocols, archived campaign evidence and CI records. It does not replace any experiment-specific ledger, alter frozen criteria, or promote a diagnostic result into confirmatory evidence.

Three outcomes must remain distinct:

1. **Observed-state memory and retrieval:** preserve and retrieve information that was actually observed.
2. **Structured reasoning and evidence use:** answer queries by composing or selecting available evidence while preserving provenance and witnesses.
3. **Learning and prediction:** acquire patterns from prior experience that improve predictions or performance on later, unfamiliar observations.

Success in one category is not evidence of success in another. In particular, perfect retrieval of observed facts is not evidence of learning a useful future transition model.

## 2. Cross-generation evidence map

| Generation / work | Evidence recorded | Capability supported | Claims not supported |
|---|---|---|---|
| M4 architecture and confirmatory work | Typed relational evidence, witness-preserving composition, first-failure diagnostics, A/B memory architectures, bounded lifecycle/revision and resource accounting. The M4 confirmatory ledger records a frozen 120-world test partition evaluated once, with bounded integrity gates passing. Earlier development results are explicitly corrected for reuse of the same structural topology across seeds. | A structured relational system can retain, select and compose evidence with explicit provenance under the tested synthetic task families and tested depths. The A/B comparison gives a controlled basis for memory-architecture claims within that scope. | Arbitrary open-world discovery, unrestricted composition depth, broad cross-domain transfer, language understanding, unrestricted switching stability, or a general Grassmannian advantage. The repeated-topology development results are not independent structural generalisation. |
| H0 shared hierarchy contract and SOE bridge | Three-level shared contract; explicit HLA/HLB architectural boundary; lossless SOE trace embedding; transactional updates and synchronization tests. | A common hierarchical interface and representation bridge can support distinct HLA and HLB implementations while preserving their different evidence-storage semantics. | A hierarchy contract by itself does not establish learning efficacy or predictive generalisation. |
| H1 HLA/HLB workstreams | HLA learned upper-level readouts; HLB canonical typed relation store and witness-preserving composition; persistent native runtime; paired evaluation partitions; composite checkpoint/promotion/rollback. The H1 ledger reports the frozen smoke, continuation, rollback, matched validation/confirmatory and P6 v4 stability/resource gates as passed. It retains HLA and HLB as workload-conditional alternatives, not a universal winner. | The integrated hierarchical runtime, its evidence/lifecycle contracts and the tested workload-conditional architectural behaviours. | Passing architecture, lifecycle and stability gates does not by itself show that each learning mechanism makes an independent causal contribution to future prediction. |
| bAbI Tasks 3/5 structured pilot and protocol | Archived pilot evidence reports 100% structured query accuracy and perfect witness recall across six conditions, including no-learning conditions, while exact held-out forecast performance remained around 2–3%. Protocol v1.2.2 explicitly separates deterministic structured query execution from learned event prediction. Official test configurations with overlap are quarantined; the generated confirmatory challenge is not an official bAbI test set. | Structured event parsing/annotation and evidence execution can solve the defined task queries with strong witness integrity. The pilot shows that this can occur even without learning. It therefore provides a useful negative control against equating task accuracy with learning. | It does not establish strong predictive learning, general natural-language understanding, or official bAbI test-set performance. The v1.2.2 generated challenge must be described as a bAbI-compatible structured challenge. The later v1.3 protocol was a proposed amendment in the records reviewed, not an executed result. |
| Task 11 Wave 2 | Four matched units: HLA/HLB × full_learning/no_learning, same seed 953110 and frozen source/partitions. The original unit workflow (run 46262915395) completed all four units successfully, but aggregate acceptance failed with a verifier NameError (`task11_baselines` undefined). Aggregate-only reacceptance run 46280976241 downloaded the original manifest and all four immutable unit artifacts, reran integrity/scientific acceptance, and passed. Subsequent runs 46280976162 and 46281106295 passed repository contracts on Python 3.10/3.12, native build and input freezing, while the matrix and aggregate jobs were skipped because the preserved evidence was reused. | The Task 11 evidence separates Lane A observed-state answering/witness retrieval from Lane B learned temporal prediction. The accepted run's reported Lane A results were 100% exact match, 100% coverage, 100% support-witness recall and 0% false-witness rate. Lane B remained weak: HLA/full_learning had the best reported forecast coverage at approximately 3%, while the other conditions were near zero. | A green follow-up workflow with skipped matrix jobs is not a fresh four-unit execution. Strong Lane A results do not establish predictive learning. The deferred full-workload resource preflight was skipped; the earlier HLB/full-learning memory-ceiling exceedance remains recorded and is not converted into a resource pass. |

## 3. Task 11 execution and acceptance provenance

The latest relevant sequence inspected for this ledger is:

- **Run 46262915395:** four matched Wave 2 units all completed successfully. The aggregate acceptance job failed because the acceptance script referenced an undefined `task11_baselines` variable. This was an acceptance-code defect, not a failure of the four unit executions.
- **Run 46280976241:** aggregate-only reacceptance. It downloaded the frozen manifest and the four original immutable pilot artifacts, reran aggregate integrity and scientific acceptance, and completed successfully. This is the acceptance result for the preserved four-unit evidence.
- **Runs 46280976162 and 46281106295:** repository contract suites passed on Python 3.10 and 3.12; pinned HLA/HLB native build and source/partition freezing passed. The four matrix units and aggregate verification were skipped. These runs validate the corrected current code path but do not constitute a new matrix execution.
- **Run 46171340190:** earlier HLB/full-learning resource preflight passed time/checkpoint/artifact limits but exceeded the then-frozen Python-allocation and worker-RSS ceilings. The later task-solving-first decision deferred that resource preflight as an immediate blocker; it did not erase the measurements or turn them into a pass.

The evidence hierarchy is therefore: preserve the four original unit artifacts; use the successful aggregate-only reacceptance as their accepted aggregate result; describe later green workflows as contract/build/input-preparation validation only.

## 4. Synthesis: what the sequence actually teaches us

The generations support a coherent but bounded progression:

1. M4 demonstrates that relational evidence can be represented, composed and audited under controlled conditions.
2. H0/H1 demonstrate that this substrate can be organized hierarchically, connected to a persistent runtime, and given explicit prediction, evidence, checkpoint and lifecycle contracts.
3. Tasks 3/5 demonstrate that structured query solving can be excellent even when held-out prediction is poor. This is a direct warning against using answer accuracy as a proxy for learning.
4. Task 11 strengthens the distinction: observed-state retrieval and learned future-state prediction are separately measured, and the former is substantially stronger than the latter in the reported Wave 2 results.

**Best-supported conclusion:** the system has meaningful structured-memory and evidence-retrieval capability, while useful predictive learning remains the weaker and unresolved capability.

**Research hypothesis, not yet established:** Leptographic relational-temporal organization may provide a useful substrate for multiple complementary learning processes, but its causal contribution to learning has not yet been isolated.

## 5. Candidate learning capabilities — hypotheses to test, not established modules

The following are useful functional categories, not a claim that six independent learners must be implemented:

- **Associative:** connect facts, entities and events across non-adjacent observations.
- **Temporal:** learn order, duration, recurrence and transitions.
- **Relational:** learn changing roles, dependencies and multi-step relation patterns.
- **Predictive:** estimate future states from prior context and history.
- **Credit assignment:** attribute later outcomes to eligible earlier events/states.
- **Abstraction/generalisation:** form reusable patterns that transfer to unfamiliar entities, structures or tasks.

Some functions may share representations, traces or error channels. The experiment should test functional contribution, not assume one module per category.

## 6. Next research decision

Before a new multi-mechanism campaign:

1. Inspect the actual HJB and TD-error implementation status and contracts; do not treat deferred F-series mechanisms as already implemented.
2. Preserve the current Leptographic substrate and frozen input partitions while measuring individual mechanisms first.
3. Use matched conditions: no-learning baseline, HJB alone (if implemented), TD error alone (if implemented), then their combination. Add a further mechanism only when its interface and independent hypothesis are specified.
4. Keep observed-state retrieval, prediction accuracy/coverage, evidence integrity, calibration/abstention and resource use as separate endpoints.
5. Compare familiar and held-out/unfamiliar structures; do not use retrieval accuracy as the learning endpoint.
6. Freeze seeds, order, partitions, resource ceilings and acceptance criteria before confirmatory execution. Preserve all historical artifacts and report implementation success separately from scientific acceptance.

A separate controlled substrate comparison may later be needed to estimate the causal contribution of Leptographic organization itself. The initial mechanism ablation should hold the substrate constant.

## 7. Source records

- M4: `docs/experiments/HLG_M4_CONFIRMATORY_LEDGER.md`, branch `research/hlg-m4-preimplementation-ledger`, PR #32 and its dependent M4 implementation PRs #37–#39.
- H0/H1: `docs/experiments/HLG_H0_IMPLEMENTATION_LEDGER.md`, `docs/experiments/HLG_H1_FIVE_WORKSTREAMS_LEDGER.md`, `docs/experiments/HLG_H1_ARCHITECTURE_EVIDENCE_REVIEW_v1.md`, branches `research/h0-shared-hierarchy-contract-soe-bridge` and `research/h1-hla-hlb-five-workstreams`, PRs #47–#50.
- Tasks 3/5: `docs/experiments/HLG_BABI_TASKS_3_5_LEARNING_PROTOCOL_v1_2.md`, branch `research/h1-babi-learning-campaign-v1-1`, PR #52.
- Task 11: `docs/experiments/HLG_BABI_TASK11_WAVE2_IMPLEMENTATION_v1_0.md`, `docs/experiments/evidence/TASK11_WAVE2_AUDIT_RUN_46171340190.md`, branch `research/task11-wave2-observed-state-v1`, PR #64; audit correction PR #65 is merged into that branch.
- Task 11 CI: [unit + initial aggregate run 46262915395](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46262915395), [aggregate-only reacceptance 46280976241](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46280976241), [latest Wave 2 workflow 46281106295](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46281106295).

## 8. Claim discipline

This ledger is a cross-generation synthesis, not a new confirmatory result. It must not be cited as evidence that a proposed learning mechanism works. Any future update must append or version new evidence without rewriting historical campaign outcomes, frozen criteria or provenance.
