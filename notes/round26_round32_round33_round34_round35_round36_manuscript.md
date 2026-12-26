# Round 36: Bounded consistency over reusable operational decisions

## 1. Scope and baseline

This additive lane starts from approved Round-35 commit `5805795` and preserves all Round-1–35 artifacts and root `claims.tsv` byte-identically. It keeps the two-component all-shared-action semantics, exact support requirements, endogenous local commitment/pass ordering, deterministic residual transitions and private/proper-subset-action scope limitation of Round 35. Width zero is the existing Round-35 transition-aware lossless filter. Widths one and two strengthen it using finite fixed-point consistency over partial assignments to reusable operational decisions; neither complete realization search nor any Round-35 outcome label participates in filtering.

## 2. Filtering definitions, termination and bounds

For a fixed statically passing layout `(F0,F1)` on residual specification `RS` with component state counts `(n0,n1)` and actions `A`, define the **decision space**:

- A **decision key** is a triple `(i,s,a)` with `i in {0,1}`, `0 <= s < n_i`, and nonempty local-step support `Y = ctx.step(i,F_i[s],a)` (all actions are shared, so this means some residual in `F_i[s]` enables `a`). Its finite domain is
  `D(i,s,a) = { t : Y subseteq F_i[t] }`, the maximal target set whose support contains the local step support. A single key is **reusable**: one target choice is used for every reachable cell and residual pair where component `i` is in local state `s` and action `a` is enabled.
- Keys `(i,s,a)` with `ctx.step(i,F_i[s],a) = empty` are **unused local-transition slots**: they are not decision variables because no reachable residual in support `s` enables `a`; their count and list are recorded explicitly for each layout.
- A **partial assignment** `alpha` is a finite map from a subset of decision keys to values in their domains. Its size is the number of assigned keys. Assignments of size at most width `k` are considered.
- The **required fiber-product cells** are `Req = { (q,s0,s1) : q in F0[s0] intersect F1[s1] }`. For a lossless realization every required cell must be reachable and every enabled action there must have a compatible target pair.
- For a partial assignment `alpha`, the **compatible transition over-approximation** is the reachability closure from `(q0,0,0)` under every action enabled at the current residual: for each component decision key, if `alpha` assigns the key to `t`, only target `t` is allowed; otherwise every target in its domain is allowed; a target pair `(t0,t1)` is compatible when `RS.step(q,a)` belongs to both `F0[t0]` and `F1[t1]`. The assignment is **viable** iff (i) every cell of `Req` is in this closure, and (ii) at every cell of `Req` and every enabled action there is at least one compatible target pair consistent with `alpha`. Note that (ii) is a necessary condition of every genuine realization extending `alpha`; (i) is necessary because lossless fibers must reach the whole projection product.
- For width `k in {1,2}`, start with the set `S0` of all viable partial assignments of size at most `k`. Repeatedly eliminate `alpha in S` if (a) `alpha` is not viable, (b) some proper subassignment of `alpha` is no longer in `S`, or (c) `size(alpha) < k` and for some unassigned decision key `d` there is **no** value `v in D(d)` with `alpha union {d -> v}` still in `S`. When `alpha` is unused under the current over-approximation, every domain value induces the same reachability set; the extension check still ranges over `D(d)` and is satisfied whenever its domain is nonempty and the unaffected assignment remains viable. Iterate until no candidate is eliminated. The width-`k` filter rejects exactly when the empty assignment is eliminated; descendants of eliminated subassignments are removed by clause (b).
- Width zero is the preserved Round-35 refined filter (`r35.refined_filter`), including its static lossless conditions, support containment, guard correlation, compatible-target existence and support coverage. Width `k>=1` requires width zero to pass before entering the decision fixed point.

**Termination.** The set of candidates `S0` is finite and each elimination iteration removes at least one candidate; therefore the loop terminates in at most `|S0|` removal rounds and one final fixed-point check. Recorded benchmark maxima are 2 elimination rounds (3 checks) at width 1 and 4 rounds (5 checks) at width 2.

**Size and running-time bounds.** Let `|D| <= A(n0+n1)` be the number of decision keys, `d_max = max |D(k)| <= max(n0,n1)`, and `Rbox = |Req| <= n0*n1` (for this benchmark `|D| in {8..14}`, `d_max in {1,2}`, `Rbox in {3..6}`). For fixed width `k`, the candidate count is
`N_k <= sum_{j=0}^k C(|D|, j) d_max^j`, i.e. `O(1 + |D| d_max)` for `k=1` and `O(1 + |D| d_max + |D|^2 d_max^2)` for `k=2`. One viability evaluation performs a closure BFS over at most `Rbox` cells, at most `A` actions per cell, and at most `d_max^2` target pairs per enabled action: `O(Rbox * A * d_max^2)` operations and `O(Rbox + |D| d_max)` storage. Each elimination iteration scans at most `N_k` assignments, each subassignment/extension check uses at most `k` proper subassignments and `|D|` decisions with `d_max` values per extension: overall
`O(N_k * (Rbox*A*d_max^2 + k^2 + |D|*d_max))` per round, at most `N_k` rounds and one final check; total time
`O(N_k^2 * (Rbox*A*d_max^2 + k^2 + |D|*d_max))`, polynomial in the represented input for each fixed width `k`, and memory `O(N_k * (k + Rbox))`. Width zero runs the Round-35 filter without decision enumeration. These are exact finite bounds, not hardness claims.

**Conditional/unused accounting.** Decision keys exist only for nonempty local transition obligations; empty-step slots are recorded in `unused_local_transition_slots`. Under assigned decisions, keys not exercised in the compatible over-approximation are recorded as `unused_decisions` for the empty assignment (and in the policy); extension checks range over all decision keys, and fixing an unused key does not change the compatible reachability closure. Width-zero failing layouts never enter width-1/2 assignment pipelines. Filtering is isolated in `decision_filter.py`, source-audited to contain none of `complete_search_for`, `first_completion_search`, `layout_outcomes`, `ground_truth`, `R35_CERT`; complete search is invoked only after filtering for ground-truth corroboration and minimal witness/exclusion evidence.

## 3. Lean formalization

`proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/Round35/Round36/CausalBoundedConsistency.lean` formalizes partial assignments `D -> Option V`, support/size, subassignment, extension, the closed-set fixed-point specification and the pruning operator/iteration. Five public theorems compile with only `propext`, `Classical.choice`, `Quot.sound` and no placeholders:

1. `genuine_restrictions_closed`: under the operational correspondence hypothesis `hgen` (every restriction of a genuine lossless assignment is viable because fixing compatible decisions preserves all genuine box-reaching paths in the over-approximation), the set of restrictions of the genuine assignment with size `<= k` is `Closed`.
2. `genuine_survives_all_pruning`: every genuine restriction survives every pruning iteration `Iter Viable k n` for all `n`.
3. `genuine_accepts_width`: genuine viability plus width-0 `BaseOK` implies width-k acceptance.
4. `accept_two_implies_one`: truncating a width-2 closed set to assignments of size at most 1 yields a width-1 closed set, so width-2 acceptance implies width-1 acceptance.
5. `accept_one_implies_zero`: width-1 acceptance implies width-0 `BaseOK`.

The hypothesis `hgen` is explicitly the decision-fixed over-approximation containment property; it is not a tautology or an assumed conclusion. The Lean file proves the abstract pruning survival and nested acceptance; concrete benchmark outcomes are machine-checked by the Python certificates.

## 4. Benchmark evaluation over all 1182 layouts

All 1182 Round-35 statically passing layouts are evaluated at widths 0, 1 and 2. Width-0 survivors are exactly 937; width 1 leaves **835** survivors; width 2 leaves **833** survivors. All **825** lossless layouts survive every width (0 pruned), and survivors are strictly nested `w2 subset w1 subset w0`. Improvements are 102 layouts from width 0 to 1 and 2 from width 1 to 2 (104 from width 0 to 2). Width-1 pruning eliminates 26 of the 36 unrestricted-only layouts; width 2 eliminates 2 more, leaving 8. All 76 width-0 surviving operatively impossible layouts are eliminated by width 1, and width 2 adds no new impossible eliminations; no operational-impossible layout survives width 2.

Convergence among the 937 layouts reaching assignment evaluation: width-1 histogram of elimination rounds is `{0: 853, 2: 84}` (835 pass at round 0; failures: 18 at round 0 because empty was initially nonviable, 84 at round 2), max 2 rounds / 3 fixed-point checks. Width-2 histogram is `{0: 760, 2: 175, 4: 2}` (742 pass round 0, 91 pass round 2; failures 18/84/2), max 4 rounds / 5 checks. Width-0 failing layouts = 245 are not run through decision width enumeration.

Pruning by Round-35 ground-truth class:

| Class | Total | w0 survivors | w1 survivors | w2 survivors | incremental rejects w0 / w1 / w2 |
|---|---:|---:|---:|---:|---:|
| operational impossible (static, no unrestricted) | 321 | 76 | 0 | 0 | 245 / 76 / 0 |
| unrestricted-only (unrestricted, no lossless) | 36 | 36 | 10 | 8 | 0 / 26 / 2 |
| lossless | 825 | 825 | 825 | 825 | 0 / 0 / 0 |

## 5. Minimal examples, traces and absence certificates

Ordering is the explicit lexicographic key `(sum(profile), profile[0], profile[1], raw_step, sorted(F0), sorted(F1), layout_indices)`. Every example stores decision keys/domains, required cells, unused-slot accounting, candidate/initial-viable counts, per-round elimination justifications, final surviving assignment set, fixed-point closure, and post-hoc operational witness or exclusion evidence.

- **Width-1 over width-0 strict improvement** (102 qualifying): minimal spec 25 raw step `[[0,2,1],[0,1,1],[2,2,1]]` (canonical `[[0,1,2],[1,1,2],[0,2,2]]`), profile `(2,3)`, `F0=(5,2)`, `F1=(3,2,4)`, layout `[0,3]`, ground truth operational-impossible. Width-0 refined filter passes; width-1 fixed point has 2 elimination rounds: round 1 eliminates the empty assignment by `no_extension` (one decision has no viable singleton), round 2 eliminates 8 singletons by `subassignment`, leaving empty eliminated; unrestricted and lossless searches both exhaust (15 branches, `support_not_exact`).
- **Width-2 over width-1 strict improvement** (2 qualifying): minimal spec 57 raw step `[[1,1,2],[0,1,1],[2,2,0]]`, profile `(3,3)`, `F0=(1,4,3)`, `F1=(1,2,5)`, layout `[1,1]`, unrestricted-only. Width-1 leaves 15 assignments with empty alive; width-2 takes 4 elimination rounds (2+25+12+66 eliminated; final survivor set empty) and rejects empty; an unrestricted witness has 5 configurations and fiber loss 1 while lossless complete search exhausts.
- **Width-2 over width-0** (104 qualifying): minimal coincides with spec 25 example (width1 already removes it).
- **Remaining failure class after width 2** (8 qualifying unrestricted-only survivors): minimal spec 47 raw step `[[1,0,2],[1,1,1],[2,2,2]]`, profile `(3,3)`, `F0=(1,4,3)`, `F1=(1,2,5)`, layout `[1,1]`. Width-1 leaves 17 assignments; width-2 fixed point retains 106 assignments (size 0:1, size1:14, size2:91) with empty alive; unrestricted witness exists with loss count > 0 and lossless exclusion evidence is recorded. Width-2 survivors are exactly 825 lossless + 8 unrestricted-only layouts; this is a benchmark-scoped remaining failure class, not a claim of general sufficiency.

Exhaustive absence certificates within the finite benchmark: zero lossless deletions at width 1 or 2; zero operational-impossible survivors at width 2; zero width-1/width-2 strict deletions outside operational-impossible and unrestricted-only classes. Exact-profile layout-level failures from Round 35 do not become budget-level separations and are unchanged.

## 6. Verification, limits and preservation

The independent verifier reconstructs all layouts, decision spaces, width outcomes, elimination rounds/justifications, trace closure, fixed-point closure, minimality, witness replay and aggregate statistics; 20 adversarial mutations are all rejected (unsound deletions, invalid extensions/decisions, incomplete closure/rounds, inconsistent metadata). Worker harness reproduces counts/convergence. Lean compiles directly with standard axioms. Scope limits remain: two-component all-shared-action specifications, distinct supports, exact supports, profiles `<=3`; no private/proper-subset theorem, no general sufficiency, no global clock/tick/simultaneous update/free synchronization, no unrestricted Pareto frontier. All Round-1–35 files and root `claims.tsv` are untouched; Round-36 is an additive nested lane. An independent adversarial audit using `lunaroute/deepseek-4.1-flash:max` is persisted.
