# Branch integration readiness — 2026-11-29

**Purpose:** Record whether the substantial unsynchronized research branches can be finalized as reviewable pull requests without losing lineage or combining incompatible work.  
**Snapshot:** GitHub repository state inspected 2026-11-29, immediately before opening documentation-only PR #66. The counts below are the pre-#66 baseline; PR #66 adds one branch and one open PR.  
**Default branch:** `main`, head `1d0197253cb1c0215d6094a27be82ab04a88541d`.  
**Scope:** Inventory and dependency review only. No research branch was merged, rebased, force-pushed or deleted by this review.

## 1. Executive finding

A safe consolidation is feasible, but **one giant PR containing every outstanding branch is not the safe option**.

The repository has 66 branches, 16 open PRs, and no branch in the returned branch inventory is protected. The open PRs form several stacked dependency chains. Some are already based on other feature branches rather than `main`; others are siblings intended to land in a shared integration branch. Four open PRs reported `mergeable=false` at the time of inspection: #18, #29, #37 and #50. These must not be treated as ready to merge merely because their CI may have passed.

The recommended solution is a small number of coherent integration PRs (or one umbrella PR per coherent workstream), with the original branch/PR history preserved. Each final integration tree must receive its own complete CI and evidence-integrity review before merge. A draft PR is safe to prepare for later review; it is not evidence that the combined tree is merge-safe.

## 2. Current inventory

- 66 branches returned by GitHub.
- 16 open pull requests.
- All 66 returned branch records report `protected=false`; do not rely on branch protection to prevent accidental direct updates.
- Open PRs are not all aimed at `main`. Several use another feature branch as their base.
- Nine non-main branches had no matching open or closed PR head in the returned PR inventory. These are listed in Section 5; their existence alone does not prove that they contain unique work worth merging.

## 3. Dependency map

### A. M4 implementation and H0/H1 foundation

The current PR structure is:

```text
main
└── #32  research/hlg-m4-preimplementation-ledger
    ├── #37  m4/job1-p0-p1-implementation
    ├── #38  m4/job2-p5-architecture-implementation
    ├── #39  m4/job3-p6-stability-implementation
    └── #47  research/h0-shared-hierarchy-contract-soe-bridge
        └── #48  research/h1-hla-hlb-five-workstreams
            ├── #49  research/h1-learning-mechanisms
            └── #50  research/h1-learning-runtime-integration
                └── #52  research/h1-babi-learning-campaign-v1-1
```

Interpretation and cautions:

- #32 is the integration root targeting `main`; #37–#39 are sibling implementation PRs targeting #32's branch, not `main`.
- #47 depends on the M4 preimplementation ledger (#32); #48 depends on H0 (#47).
- #49 and #50 are logically sequential: #50's description says it integrates the primitives from #49. The commit comparison confirms #50 is 50 commits ahead of #49's head with no commits behind, so #50 contains the #49 line. However, #50 currently reports `mergeable=false`; resolve its current base conflict/state before merging.
- #49's head is 8 commits ahead of the H1 base but 1 commit behind/diverged from it. Refresh it against the current #48 base before treating it as final.
- #52 is based on the H1 runtime branch. Compared with the current #50 head, it is 101 commits ahead and 6 behind. It therefore needs an explicit synchronization/rebase decision before merge; do not assume its open PR base has absorbed the latest runtime integration.
- M4 Job 4 PRs #44 and #45 are already closed as merged into the M4 preimplementation branch. Preserve those merges; do not recreate them as duplicate main-target PRs.

**Safe sequencing:** integrate #37–#39 and #47 into the #32 integration line; then #48; then #49 and #50 in dependency order; finally #52 after reconciling its six-commit divergence. Keep the integration line's PR to `main` as the review/merge boundary. If the PR tooling or repository policy makes that sequence awkward, create one explicit M4/H0/H1 integration branch from `main` and merge the reviewed heads in dependency order, then test that exact tree.

### B. Task 11 campaign and Wave 2

```text
research/task11-campaign-execution-v1  (currently no PR with this head)
└── #62  research/task11-wave1-protocol-v1-1
    └── #63  research/task11-runtime-profiling-v1
        └── #64  research/task11-wave2-observed-state-v1
            └── #65  audit corrections (closed and merged into #64's branch)
```

- #62 → #63 → #64 is a clean commit stack in the pairwise comparisons inspected: #63 is 42 commits ahead of #62 with no commits behind; #64 is 109 commits ahead of #63 with no commits behind.
- The root `research/task11-campaign-execution-v1` branch has no current PR with that head. It is the base for #62 and contains earlier campaign lineage, including merged PR work. It must be reviewed as part of the eventual integration; merging only #64 directly to `main` without preserving its intended base lineage risks importing a large, difficult-to-audit change set.
- PR #65 is already merged into the Wave 2 branch. Do not re-open it as a separate main-target PR.
- Latest Task 11 CI state and scientific evidence are described in the cross-generation evidence ledger. In particular, later green workflows reuse accepted immutable unit artifacts and skip the four matrix jobs; do not describe them as fresh matrix runs.

**Safe sequencing:** first establish the root campaign-execution integration against `main` (or an explicit staging branch from `main`), then land #62, #63 and #64 in order. Keep the immutable unit artifacts and aggregate-only acceptance record attached to the final evidence trail. The deferred resource preflight remains a separate unresolved resource qualification item, not a reason to erase the accepted task-solving evidence.

### C. Independent direct-to-main PRs

| PR | Workstream | Current GitHub mergeability | Recommendation |
|---|---|---|---|
| #30 | Experiment lineage / policy guardrails | mergeable | Review and merge independently; policy affects all future work. |
| #29 | M3 G2 detector telemetry replay | not mergeable | Resolve reported mergeability issue, then validate replay against frozen historical totals. |
| #28 | M3 G3 environmental adaptation | mergeable | Review independently; preserve its own frozen campaign and evidence. |
| #18 | LG-01B hidden-topology recovery | not mergeable | Resolve reported mergeability issue; do not bundle blindly with HLG work. |
| #32 | M4 preimplementation integration | mergeable | Main integration root for the M4/H0/H1 chain; merge only after its dependent PRs are incorporated or deliberately excluded. |

The mergeability flag is GitHub's current mergeability assessment, not a scientific acceptance decision. CI status, review state and frozen-evidence compliance still need to be checked on the final merge candidate.

## 4. Why one universal PR is unsafe

1. **Different research lineages:** M4, H0/H1, Task 11, M3 telemetry/adaptation, LG-01B and policy work have distinct protocols, acceptance criteria and claim boundaries.
2. **Stacked bases:** many open PRs are based on feature branches. A direct PR from the tip of a deep stack to `main` can import a very large diff and obscure which layer introduced a regression.
3. **Shared files:** multiple branches modify `.github/workflows/ci.yml`, learning/runtime modules, campaign scripts and experiment ledgers. A single bulk merge increases the chance of silent overwrite or order-dependent integration.
4. **Known divergence/conflicts:** #50 and #37 currently report `mergeable=false`; #49 and #52 show commit divergence against their logical dependencies.
5. **Scientific provenance:** combining campaign changes must not rewrite frozen inputs, historical outcomes, artifact hashes, or acceptance criteria. A single green CI run cannot validate every scientific claim in a mixed integration.

A single umbrella PR could be created later as a *review container* only after the branches are synchronized into one tested staging branch. It should not be used as a shortcut around the dependency and evidence review above.

## 5. Branches without a matching PR head

The following non-main branches had no matching open or closed PR head in the returned inventory:

| Branch | Initial disposition |
|---|---|
| `m4/job4-reconciliation-protocol` | Inspect whether its reconciliation work is already included in the M4 integration line; if unique, attach it to M4 Job 4 before final integration. |
| `research/babi-task-expansion-v1` | Task-expansion root. Required to understand the Task 11 ancestry; review as a base/integration branch, not as a standalone feature PR without its children. |
| `research/h1-babi-artifact-layout-fix` | Supporting recovery/layout branch; determine whether its changes are already included in later H1/Task 11 descendants. |
| `research/h1-babi-execution-recovery-v1` | Supporting recovery branch; retain its incident/provenance history and check whether later campaign branches contain it. |
| `research/h1-babi-prediction-contract-v1` | Prediction-contract branch; compare against the accepted H1/Task 11 implementation before deciding whether it adds unique code or is superseded. |
| `research/hybrid-relational-leptograph-m0` | Historical M0 lineage; inspect ancestry and whether its work is already incorporated into later M1/M2/M3 branches. |
| `research/hybrid-relational-leptograph-m3-refinements` | M3 refinement branch; compare to merged M3 PRs and current `main` before proposing a PR. |
| `research/task11-campaign-execution-v1` | Root/base for the current Task 11 stack; should be incorporated through the Task 11 integration sequence. |
| `research/task11-model-prediction-contract-v1` | Prediction-contract branch; compare with Task 11 Wave 1/Wave 2 contracts and preserve only non-duplicated, still-current work. |

One sampled old branch, `research/hybrid-relational-leptograph-m3-foundation-campaign`, compared as 0 commits ahead and 139 behind `main`; it is already contained in `main` and does not need a new PR. This illustrates why stale branch names must not be treated as missing work.

## 6. Recommended finalization plan

1. **Keep this review branch and ledger-only PR separate** from implementation integration. It documents the evidence and branch topology without changing scientific code.
2. **M4/H0/H1 integration:** resolve #37 and #50 mergeability issues, refresh #49 and #52 against their logical parents, then integrate in dependency order under #32.
3. **Task 11 integration:** preserve the root campaign branch and land #62 → #63 → #64 in order; retain #65's merged corrections and immutable evidence artifacts.
4. **Independent PRs:** review #30 and #28 separately; resolve #29 and #18 before deciding their merge order. Avoid coupling LG-01B or M3 telemetry/adaptation to Task 11.
5. **Orphan branches:** perform ancestry/diff checks for each branch in Section 5. Do not create PRs for changes already contained in descendants or `main`.
6. **Final candidate validation:** after each coherent integration branch is assembled, run the required full repository CI and focused acceptance workflows on that exact head. Check that all intended matrix jobs ran (not skipped), and preserve the run/artifact IDs. No merge until the final diff, CI coverage, research-policy controls and scientific claim boundaries are reviewed.

## 7. Decision

**Yes:** the valuable unsynchronized work can be finalized into reviewable PRs and staged for later merge.

**No:** it should not be collapsed immediately into one giant PR or merged as one undifferentiated change. The safest structure is:
- one M4/H0/H1 integration line,
- one Task 11 integration line,
- separate M3/policy/LG-01B PRs,
- a small ledger-only PR documenting the evidence synthesis.

This retains the independent work, makes dependencies visible, and allows the final combined trees to be tested without erasing the original research lineage.
