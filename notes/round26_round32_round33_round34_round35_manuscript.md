# Round 35: Transition-aware lossless-memory filters and a finite reassignment benchmark

## 1. Scope and semantics

This additive lane starts from approved Round-34 commit `99ff65a` and preserves all Round-1–34 files and root `claims.tsv`. It keeps the existing two-component all-shared-action operational semantics: local states have exact residual supports, outputs are constant on supports, enabled guards satisfy the residual mask equation, transitions target support-contained local states, reachable conditioned residual fibers are functional under refinement, and lossless mode additionally requires every reachable fiber `E_q` to equal the Cartesian product of its marginal projections. Componentwise budgets `(b1,b2)` are upper bounds on reachable local state counts; private/proper-subset-action specifications remain outside scope. Natural numbers are local state cardinalities and pass counts only; no global clock, simultaneous update or free synchronization is introduced.

## 2. Mandatory finite benchmark

The audited Round-34 `R=3,A=3` regression has `q0=0`, masks `[7,1,4]`, outputs `[(0,0),(0,1),(1,0)]`, step `[[1,0,2],[0,1,1],[2,2,0]]` and all actions shared by components `{0,1}`. Holding `q0`, masks, outputs and the four disabled-stutter entries fixed, we enumerate every reassignment of the five defined successor entries `(0,0),(0,1),(0,2),(1,0),(2,2)` among the three residuals: exactly `3^5=243` raw candidates. Retaining candidates whose enabled successors reach all three residuals and whose existing minimal Moore quotient convention yields three distinct residual classes gives **150 retained canonical residual specifications**. All 150 canonical specifications are unique (`0` duplicates); `75` were reindexed by the existing BFS quotient convention and are recorded with both `raw_step` and canonical `step`; the original regression is retained. No symmetry reduction is used. The enumeration, canonicalisation and coverage are recorded in `data/certificate.json` and independently reconstructed by `verifier.independent_family`.

## 3. Transition-aware necessary filter

The Round-34 static lossless filter checks initial intersection singleton, pairwise support intersections of size at most one and all-pair guard correlation. It ignores whether required transition targets can jointly realize those local supports. For a fixed layout `(F0,F1)` define the sound transition over-approximation from `(q0,0,0)`: for each over-approximation cell `(q,s0,s1)` and each enabled action, take every local target pair `(t0,t1)` where `t0` is an allowed target of `(s0,a)` (local step support contained in `F0[t0]`), `t1` is allowed for `(s1,a)`, and `q'=step(q,a)` lies in both target supports; add `(q',t0,t1)`. A genuine realization's reachable cells are contained in this over-approximation because every genuine local target is allowed and every genuine next residual lies in both supports. The **refined filter** requires the static lossless conditions, support containment and guard correlation on over-approximation cells, existence of at least one compatible target pair for every enabled action at every over-approximation cell, and exact support coverage by over-approximation projections.

For lossless realizations, functional box fibers imply every support pair containing a residual `q` is genuinely reachable; hence every over-approximation cell is genuinely reachable and the refined checks are necessary. Lean 4 file `CausalTransitionFilter.lean` proves: `genuineReach_subset_overapprox` (genuine-step containment in the over-approximation), `overapprox_cell_is_genuine_of_lossless` (box losslessness makes support-compatible over-approximation cells genuine-reachable), and `lossless_implies_transition_filter` (enabled-target existence and support coverage). The file compiles directly with standard axioms only (`propext`, `Classical.choice`, `Quot.sound`) and contains no proof placeholders. This theorem is scoped to lossless realizations with static lossless filters; the refined filter is not claimed necessary for arbitrary unrestricted realizations outside the finite benchmark.

## 4. Complete search outcomes and separations

Across the 150 specs and ordered profiles `n1,n2 in {1,2,3}^2` there are **1182 distinct-support layouts**, all of which pass the static lossless filter:

| Outcome | Layout count |
|---|---:|
| static filter passes | 1182 |
| refined transition-aware filter passes | 937 |
| unrestricted exact-support operational realization exists | 861 |
| lossless operational realization exists | 825 |

Separations under the explicit lexicographic ordering `(sum(profile), profile[0], profile[1], raw_step, sorted(F0), sorted(F1), layout_indices)`:

1. **Static passes, operational realization impossible**: 321 layouts. Minimal: spec 12, raw step `[[0,1,2],[0,1,1],[2,2,0]]`, canonical step same, profile `(2,3)`, `F0=(3,4)`, `F1=(5,2,4)`. Both unrestricted and lossless complete searches exhaust (9 branches; failure `support_not_exact`).
2. **Static passes, refined fails**: 245 layouts; the same spec 12 example is minimal (refined fails at `overapprox_support_not_exact`/support coverage; exact reason stored in certificate).
3. **Refined passes, operational realization impossible**: 76 layouts. Minimal: spec 25, raw step `[[0,2,1],[0,1,1],[2,2,1]]` (canonical step `[[0,1,2],[1,1,2],[0,2,2]]` after BFS residual reindexing), profile `(2,3)`, `F0=(5,2)`, `F1=(3,2,4)`. Complete unrestricted and lossless searches exhaust 15 branches. Thus the transition-aware filter is necessary for lossless realizations but not sufficient for operational realizability.
4. **Unrestricted realizable, lossless impossible**: 36 layouts. Minimal: spec 17, raw/canonical step `[[0,1,2],[1,1,1],[2,2,2]]`, profile `(3,3)`, `F0=(1,4,3)`, `F1=(1,2,5)`. An executable unrestricted witness has 5 reachable configurations and fiber loss 1; complete lossless search exhausts 60 branches (`support_not_exact:4`, `lossy_fiber:2`).

Each minimality claim is checked against the complete outcome table: no qualifying layout precedes the selected one under the ordering. Exclusion evidence records allowed target sets, branch counts and failure-reason counts, and is independently replayed by `verifier.py`; the unrestricted witness is replayed through the Round-30 verifier and independently checked for loss count.

## 5. Budget classification and absence certificate

Componentwise budget rows cover all 9 ordered positive pairs with `b1,b2<=3` for each of 150 specs (1350 spec-budget rows). Budgets `(1,1),(1,2),(1,3),(2,1),(3,1)` have zero statically passing layouts; `(2,2)` has 31 layouts/specs with 31 lossless; `(2,3)` and `(3,2)` each have 191 layouts across 67 specs with 162 lossless and 162 unrestricted; `(3,3)` has 1182 layouts across 150 specs with 825 lossless and 861 unrestricted. For every spec-budget row with at least one static layout, at least one lossless realization exists at some profile within that componentwise budget: the count of `static_without_lossless_at_any_permitted_profile` rows is **0**. This is an exhaustive absence certificate within the stated finite family, not a general sufficiency theorem. Layout-level exact-profile failures exist at `(2,3),(3,2),(3,3)` (29, 29 and 299 non-lossless layouts respectively; at (3,3), 831 static minus 532 lossless = 299, of which 263 have no unrestricted realization and 36 are unrestricted-but-not-lossless), but every spec-profile that has a static layout still has at least one lossless layout (`specs_no_lossless_at_profile=0` at all nine profiles), so no spec-budget upper-bound separation exists. Separately, the benchmark contains 36 layouts with unrestricted realization but no lossless realization, and 861 unrestricted realizations overall.

## 6. Regression reproduction and Round-34 witness bindings

The audited regression layout (`F0=(1,4,3)`, `F1=(1,2,5)` on the original step) reproduces the Round-34 finding: first-completion DFS returns a lossy 5-configuration witness with loss count 1, whereas complete lazy lossless search finds the 6-configuration lossless witness in 28 branches. Both are replayed independently.

A new read-only validation layer `round34_bindings.py` binds preserved Round-34 optimal-witness keys to profiles: `unrestricted.witness -> [3,3]`, `lossless.witness_6_3 -> [6,3]`, `lossless.witness_3_6 -> [3,6]`, `lossless.witness_7_7 -> [7,7]`. It checks witness/profile/support metadata, network local-state arity, replays every network through the Round-30 verifier and verifies lossless mode, and rejects key/profile swaps or inconsistent aggregate metadata. All 10 adversarial mutations are rejected; no Round-34 file is modified.

## 7. Verification and limitations

The lane provides reproducible enumeration and classification artifacts, an independent certificate checker, 17 adversarial certificate mutations (all rejected), the independent Round-34 witness-binding layer (10 mutations all rejected), preserved Round-26–34 gates, Lean compilation with standard axioms, and a persisted independent adversarial audit. All results are exact finite bitmask/transition computations. No claim is made about general private-action specs, unrestricted Pareto frontiers, inherent complexity/hardness, or sufficiency of the refined filter beyond lossless necessity. Historical Round-33 count discrepancies remain documented additively in Round-34 errata; preserved files are untouched.
