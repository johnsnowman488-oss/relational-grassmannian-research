# Task 11 three-hour resource-limit correction — v1.0

**Status:** approved clarification for the Task 11 resource gate  
**Applies to:** Task 11 campaign v1.1 resource interpretation and the separate Wave 2 feasibility track  
**Authority:** user clarification recorded 2026-11-29  
**Supersedes:** the one-hour / 3,600-second per-unit wall-time statements as the intended Task 11 operational ceiling  
**Does not change:** memory, checkpoint, artifact, integrity, leakage, scientific acceptance, or authorization requirements

## 1. Correction

The intended Task 11 per-unit wall-time ceiling is **10,800 seconds (three hours)**. Earlier protocol text and gate implementations that stated 3,600 seconds (one hour) reflected an incorrect limit. This clarification corrects the intended operational resource limit; it is not a post-result relaxation of a scientific accuracy threshold.

Preserve all original protocols, run records, logs, metrics, hashes and artifacts. Do not rewrite historical measurements or pretend the original jobs used a three-hour gate. Apply the corrected interpretation prospectively and when re-evaluating historical wall-time measurements.

The GitHub Actions job timeout must exceed the 10,800-second unit stop sufficiently to allow failure handling and immutable artifact upload. The workflow job timeout is not itself the scientific unit limit.

## 2. Wave 1 re-interpretation

The four Wave 1 units remain immutable. Their measured runtimes were:

| Unit | Elapsed | Corrected three-hour wall gate |
|---|---:|---|
| HLA / full_learning | 6,649.9 s | Pass |
| HLB / full_learning | 6,717.6 s | Pass |
| HLA / no_learning | 116.6 s | Pass |
| HLB / no_learning | 127.2 s | Pass |

The two full-learning jobs were marked failed under the erroneous 3,600-second wall gate. Under the corrected 10,800-second limit, their measured wall time is within limit. This corrects only the wall-time classification. It does not upgrade task-solving performance, prove learning generalisation, or authorize the remaining 116 campaign units. Other Wave 1 integrity/resource checks remain governed by their original evidence and must be reviewed independently.

## 3. Wave 2 application

Wave 2 must use a 10,800-second unit stop. The current Wave 2 resource preflight from run [46171340190](https://github.com/johnsnowman488-oss/relational-grassmannian-research/actions/runs/46171340190) took 4,416.3 seconds, so it passed the corrected wall-time limit. It nevertheless failed two unchanged memory ceilings:

- Peak Python allocation: 1,046.8 MiB against 1,024 MiB.
- Peak worker RSS: 2,195.1 MiB against 2,048 MiB.

Checkpoint size (120,048,406 bytes) and evidence artifact size (5,862,644 bytes) were within limits. Exact checkpoint restore, transaction rollback and deterministic continuation passed. No evaluator, official-test or confirmatory labels were loaded.

**Wave 2 remains BLOCKED** until both memory ceilings pass on a new, separately identified preflight attempt. Do not raise either ceiling merely to obtain a green workflow.

## 4. Research-policy boundaries

- Keep the original 3,600-second records and workflow conclusions as historical facts about the gate that was actually applied.
- Do not mutate or overwrite Wave 1 run identities or artifacts.
- Do not authorize the 116 remaining v1.1 units through this correction.
- Keep the Wave 2 protocol in DRAFT until all implementation, provenance, CI, memory and resource gates are closed and reviewed.
- Do not launch the four-unit pilot, load evaluator labels, or change the pilot authorization input as part of this correction.
- A resource pass is not a task-solving pass, a generalisation result, or a scaling qualification.
