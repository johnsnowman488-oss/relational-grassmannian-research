# Task 11 Wave 2 audit — CI run 46171340190

**Audit date:** 2026-11-29  
**Branch:** `research/task11-wave2-observed-state-v1`  
**Audited commit:** `8b4de73b6adf227183c28e69623b0eda281bc6a8`  
**Workflow:** [Task 11 Wave 2 observed-state architecture feasibility](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46171340190)  
**Disposition:** software and frozen-input gates pass; resource preflight BLOCKED; pilot not authorized

## 1. Run chronology

| Run | Event | Result | Finding |
|---|---|---|---|
| [46171257176](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46171257176) | push | failure | Both Python contract jobs failed; downstream jobs skipped. |
| [46171340190](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46171340190) | push | failure | Python 3.10/3.12 contracts, pinned native build and source/partition preparation passed; HLB/full-learning preflight failed memory ceilings. |

The first failure is superseded as a code/test state by the corrected second run; it remains preserved as historical CI evidence. The second run is the authoritative Wave 2 resource-preflight attempt.

## 2. Job-level result

| Job | Conclusion |
|---|---|
| Full repository and Wave 2 contracts — Python 3.10 | Success (637 passed) |
| Full repository and Wave 2 contracts — Python 3.12 | Success (637 passed) |
| Pinned HLA/HLB native runtime build | Success |
| Freeze source, partitions and seed-953110 identities | Success |
| HLB/full-learning resource preflight | Failure |
| Four pilot units | Skipped by gate |
| Four-unit acceptance | Skipped by gate |

Native artifact ID: `15273329981`  
Frozen-input artifact ID: `15273742932`  
Resource-preflight artifact ID: `15275964844`  
Preflight artifact ZIP SHA-256: `cbd3e0ff1e69d9f40bb8418d4d45643d702836d8c571777a165bc61fac945b45`

## 3. Resource and integrity evidence

The preflight ran HLB / full_learning / seed 953110 with the frozen Task 11 training source, 1,800 fit stories, 200 validation stories and 1,000 validation queries. It loaded no evaluator labels, official-test queries or confirmatory labels.

| Metric | Observed | Gate | Result |
|---|---:|---:|---|
| Elapsed | 4,416.34 s | Corrected 10,800 s | Pass |
| Peak Python allocation | 1,046.77 MiB | 1,024 MiB | Fail |
| Peak worker RSS | 2,195.11 MiB | 2,048 MiB | Fail |
| Checkpoint | 120,048,406 bytes | 536,870,912 bytes | Pass |
| Artifact | 5,862,644 bytes | 268,435,456 bytes | Pass |

Phase times: warm start 2,726.88 s; online adaptation 1,280.53 s; validation 285.72 s.

Lifecycle evidence:
- Fresh-runtime checkpoint restore exact match: PASS.
- Transaction rollback exact match: PASS.
- Deterministic continuation replay: PASS.
- Validation parameter updates: 0.
- Evaluator labels opened: 0.
- Official test and confirmatory labels loaded: 0.

The runner raised `Task 11 Wave 2 unit exceeded one or more operational resource limits` because both memory checks were false. The original 9,000-second wall stop was not reached. Under the corrected three-hour ceiling the wall-time check passes, but the memory failure remains decisive.

## 4. Provenance defect found

The preflight configuration file correctly recorded `learning_enabled_during_fit: true` for this full-learning unit. Source inspection found the runner hard-coded that field to `true` for every condition, including no-learning controls. The runtime itself was configured from the condition, but the config record would misdescribe no-learning runs. The evidence acceptance script did not verify this field against the condition.

The audit-corrections branch changes the recorded field to derive from the condition and adds acceptance checks requiring:
- fit learning enabled exactly for `full_learning`;
- fit learning disabled for `no_learning`;
- learning disabled during validation for every condition.

This is a provenance correction, not a change to learner behaviour.

## 5. CI coverage defect found

The Wave 2 workflow push path filter covered its own workflow file and the Wave 2 contract test, but omitted several files that materially define the run: runner, preparation/acceptance scripts, prediction implementation, common observations module and protocol/implementation documents. A change limited to one of those files could therefore fail to launch the intended Wave 2 preflight. This must be corrected and tested before treating the workflow as a reliable gate.

## 6. Current gate disposition

| Gate | State |
|---|---|
| Contract tests, Python 3.10 and 3.12 | PASS |
| Native build and pinned ABI | PASS |
| Source and partition manifest | PASS |
| Label firewall / no official-test access in preflight | PASS |
| Checkpoint, rollback and deterministic replay | PASS |
| Learning-condition provenance | CORRECTION IMPLEMENTED ON AUDIT BRANCH; CI RECHECK REQUIRED |
| CI path coverage | OPEN |
| Three-hour wall ceiling | PASS on audited preflight |
| Python allocation ceiling | FAIL |
| Worker RSS ceiling | FAIL |
| Protocol approval | OPEN — remains DRAFT |
| Four-unit pilot authorization | NOT GRANTED |

## 7. Required next steps

1. Complete the workflow path-filter and job-timeout correction so a 10,800-second unit stop has a separate evidence-upload buffer.
2. Profile the HLB memory peak and identify the actual allocation/RSS contributors. Do not infer that the relation store is the cause from the aggregate figures.
3. Make one bounded memory optimization at a time, preserving eager temporal-credit semantics and exact rollback/checkpoint/replay behaviour.
4. Add tests and run the full contract suite on Python 3.10 and 3.12.
5. Run a new, uniquely identified HLB/full-learning preflight with the unchanged 1,024 MiB Python and 2,048 MiB RSS ceilings and corrected 10,800-second stop.
6. Only after all gates pass, review the DRAFT protocol for approval. Pilot authorization remains a separate explicit decision.

No pilot units were launched by the audited runs. This record does not authorize them.


## 8. Subsequent research-priority decision — 2026-11-29

The integrated capability ledger v1.0 now governs the immediate sequence: solve Task 11 accurately first, with learned temporal prediction scored separately. The memory failures in this preflight remain valid and immutable, but the former Python-allocation/RSS ceilings and a separate full-unit resource preflight are deferred as blockers for the initial task-solving pilot. They are reopened for the later scaling phase.

The intended operational wall stop is 10,800 seconds (three hours). The four-unit task-solving design remains HLA/HLB × full_learning/no_learning at seed 953110. Lane A answer exactness and witness validity are primary; Lane B learned prediction is reported independently. No-learning controls are necessary to establish whether source-observed state solving works without learned cross-story transitions.

This decision does not turn the preflight memory result into a pass, does not change historical run conclusions, and does not authorize the frozen 120-unit campaign. The protocol remains DRAFT until task-correctness, learning-provenance, relevant CI, label-firewall and freeze requirements pass.
