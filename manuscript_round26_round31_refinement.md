# Round 31: Guard-Correlation Determination, Search Complexity, and the Duplicate-Elimination Boundary

*Additive Round-31 manuscript; baseline approved Round-30 commit
`141badebba4cd7309f5813a6e07a44137e552f8e`.*

## Abstract

We resolve the observed `k=2` guard-correlation criterion for simultaneous
marginal minima, classify the finite search-space complexity of support-family
Pareto synthesis under the Round-29 `2^R` cutoff, measure pruning and
cutoff-tightness on declared instances, and characterize the exact boundary
between unconditional canonical view-set duplicate elimination and budget-
monotone congruent quotienting. The dead-state convention separating Round-28
exhaustive synthesis from Round-30 reachable exact-support profiles is proved
and quantified. All new claims have executable certificates and independent
verifier checks; the canonical view-set exact-support theorem is formalized in
Lean (63 theorem/lemma declarations, standard axioms only).

## 1. k=2 marginal-minimum guard-correlation theorem

Let `Q` be a finite deterministic availability specification with `k=2`
components, residual set `R`, actions `A`, participant sets `part_a`, masks
`mask_a`, update `nxt_a`, component outputs `obs_i`. Disabled actions stutter.
For component `i`, a locally valid distinct support family `F_i` is a finite
family of nonempty subsets of `R` satisfying: union cover `R`; some member
contains the initial nonparticipant closure; output constancy; closure under
successful nonparticipant actions; private-action readiness constancy; and
for every `X∈F_i` and participant action `a`, `Step_i(X,a)` is contained in
some `Z∈F_i` (empty `Step` requires no guard). Let `m_i` be the minimum size
of a locally valid `F_i` (the independent marginal minimum).

For families `F_0,F_1`, define **all-pair guard correlation** `GC(F_0,F_1)`:
for every shared action `a` and every `X∈F_0, Y∈F_1` with nonempty
intersection, `mask_a` is constant on `X∩Y` and equals
`ready_0(X,a) ∧ ready_1(Y,a)`, where `ready_i(X,a)` iff `X` contains a
residual with `mask_a=1`. (If neither is ready the intersection automatically
has mask 0; if both are ready it must be a subset of the enabled residuals.)

**Theorem 1 (k=2 marginal-minimum guard-correlation sufficiency and qualified
criterion).** If there are locally valid families `F_0,F_1` of sizes
`m_0,m_1` satisfying all-pair `GC(F_0,F_1)`, then a joint realization at
`(m_0,m_1)` exists (the product construction below proves sufficiency). The
converse—every joint realization at `(m_0,m_1)` admits a GC minimal family—is
confirmed on all declared exhaustive/generated domains but is **conjectural in
general**; its proof depends on the minimal-profile support-factorization
lemma, for which only a proof sketch is currently available. The exact
necessary-and-sufficient condition is the Round-30 joint reachable
functional support-cover criterion (Theorem 2).

*Sufficiency.* Choose any admissible target `τ_i(X,a)∈F_i` containing
`Step_i(X,a)` for every ready `(X,a)`; define the product network with local
states `F_i`, outputs constant on supports, canonical guards `ready_i(X,a)`
and targets `τ_i`. By induction from the initial pair (whose intersection
contains `q0`), every reachable product pair `(X,Y)` has nonempty intersection,
and the global enabled mask equals `mask_a(q)` for every `q∈X∩Y` by GC (for
shared actions) or private-readiness constancy (for private actions). For any
word `w`, the product trajectory from a reachable pair is independent of which
residual `q∈X∩Y` is followed. If `q,q'∈X∩Y` were distinct residual classes,
they would have identical availability observations along every future word;
the residual quotient is minimal, so `q=q'`. Thus every reachable pair has a
singleton intersection and defines a refinement map `ρ` commuting with
actions/outputs/masks, realizing `Q`. Deleting unreachable local states yields
a realization with profile `≤(m_0,m_1)`; by Round-30 local necessity its exact
support families are locally valid of the same size, so marginal minimality
forces every local state to be reachable and profile `(m_0,m_1)`.

*Conditional necessity / open gap.* If one assumes the minimal-profile support-factorization lemma below, let `N` realize `Q` at `(m_0,m_1)` with exact support families
`F_0,F_1` (distinct supports; a duplicate would dedup to a smaller locally
valid family). The **minimal-profile support-factorization lemma** (conjectural, proof sketch only) would say every
compatible support pair `(X,Y)` with `X∩Y≠∅` is reachable and `X∩Y` is a
singleton: if a compatible pair were unreachable, its two reachable witnesses
for any `q∈X∩Y` (using exactness of `X` and `Y`) would give either a
nonfunctional refinement conflict at a reachable tuple or two states that can
be merged into a locally valid family of size `<m_i` (contradiction with
marginal minimality); a reachable pair with two residuals contradicts
minimality of the residual quotient exactly as in the sufficiency argument.
Hence every shared-action pair intersection is reachable and singleton, and
refinement mask equality at that configuration gives `GC(F_0,F_1)`. ∎

**Theorem 2 (exact decision condition and connection to Round-30 solver).**
For arbitrary finite `k` and profile `p`, the exact necessary-and-sufficient
condition is Round-30's reachable functional support-cover closure: there exist
locally valid families `F_i` of sizes `p_i` and targets such that the least
reachable joint support tuple set is nonempty in every intersection, satisfies
exact support projection, all states used, mask equation and functional
refinement (implemented by `joint_profile_feasible`). At `k=2` and marginal
minimum `m`, existential `GC` is a proved sufficient condition (Theorem 1); the general converse is qualified conjectural in R31REF-01. If all
`m_i=1`, every component's minimal family is `{R}`, and the condition reduces
to: every action mask is constant on `R` (for constant-mask specs the product
network realizes `Q`; a nonconstant mask with `R` ready everywhere violates
guard correlation). For `k≥3`, pairwise projections do not suffice: the
Round-30 `k=3,A=2,R=2` witness rejects all 64 cutoff profiles despite all
pair projections being realizable.

**Finite evidence.** The committed lab exhaustively checks all 6,012
quotient-deduplicated `k=2,A=2,R_raw=2` all-output specs (3,052 marginal-
feasible): 2,760 GC-true = 2,760 jointly feasible, zero mismatches;
generated held-out 60 cases (seed 31337) have zero mismatches; the `m_i=1`
corollary holds on all 400 singleton-minima specs. Known counterexample
families (shared chains, seed51, seed8, pure-guard) have no GC pair and are
jointly infeasible at their marginal minima; the visible-output spec
`R=2, masks=(1,1), outputs=((0,1),(1,1))` has one GC pair and a verified
product realization at `(2,1)`. An independent certificate verifier
recomputes `m`, GC counts and product replay and rejects 16 tampered fields.

## 2. Parameterized complexity classification and corrected bounds

Let `B=2^R`, profile `p_i≤B`, candidate supports `C_i`, initial candidate
supports `q_i` (candidate supports containing the initial closure X0_i), `d_i`
participating actions of component `i`, and `n_{i,v}` the number of residuals
with component-i output value `v`. Write `L_i(p_i)` for the profile option
count (distinct from marginal minimum `m_i`).

**Theorem 3 (corrected search-space classification and bounds).**
1. `C_i <= sum_v (2^{n_{i,v}}-1) <= 2^R-1`; the second bound is tight via
   `all_candidate_spec(R)` (verified 7 at R=3, 15 at R=4), while `chain L=R`
   gives 3,7,15,31 at R=2..5. Initial candidates satisfy
   `q_i <= 2^{R-|X0_i|} <= 2^{R-1}` (tight on chain).
2. Because the implemented solver distinguishes initial state 0:
   at `n_i=1` there is at most one local option; for `n_i>=2`,
   multiset options `L_i(p_i) <= q_i * binom(C_i+p_i-2,p_i-1)` and distinct options
   `<= q_i * binom(C_i-1,p_i-1)`. The profile box has `B^k=2^{Rk}` vectors.
3. For a fixed layout, target-choice DFS has ready-key depth
   `D=sum_i n_i d_i <= A k B`; each key has at most `n_i` targets, so leaves
   `<= prod_i n_i^{n_i d_i} <= B^D <= 2^{A k R 2^R}`, nodes
   `<= (B^{D+1}-1)/(B-1)`. One analysis BFS visits at most `R prod_i n_i <=
   R B^k` pairs with `O(R A k prod_i n_i)` work. Thus
   `T_profile(p) <= [prod_i L_i(p_i)] * O((B^{D+1}/(B-1)) * R A k prod_i p_i)`
   and whole synthesis `<= 2^{O(A k R 2^R)} poly(R,A,k)`; current
   option-list memory is `O(2^{2B+o(B)} k R + R B^k + A k B)` bits.
4. `PROFILE_cutoff(Q,n)` is in `NEXP` (witness local tables `O(k A B R)` bits;
   product BFS `2^{O(Rk)}`), while `REALIZE(Q)` via view-tuple BFS is in
   `PSPACE` capped by `EXPTIME`. Parameter regimes: fixed `k,A` with `R`
   growing gives `NTIME(2^{O(R)})` and solver `2^{O(R2^R)}`; fixed `R,A` with
   `k` growing gives verification/solver `2^{O(k)}`; fixed `R,k` with `A`
   growing gives `PROFILE_cutoff in NP` and solver `2^{O(A)}`. These are
   parameter/search-space classifications; **no NP-hardness/ETH/NEXP-hardness
   reduction is established**, and the lower constructions are algorithmic/
   search-space order bounds, not complexity-class separations.

**Cutoff and measurements.** Every computed committed frontier row has
maximum coordinate equal to `R` (so `max/2^R = R/2^R`: 0.5 at R=2, 0.375 at
R=3), and the chain family `L=R` attains coordinate R, so no universal cutoff
below R is observed and `n_i<=R` is a candidate tight bound, but it is **not
proved**; `2^R` remains the proved safe bound. The committed measurements are
limited to the seven rows below; no uncommitted worker constructions are used
as claims.

A deterministic held-out complexity suite of 16 generated diverse quotient specs (10 R=2 from the all-output universe + 6 R=3 seed 43131, 16 distinct specs, 12 distinct metric signatures, max candidate count 4, max cutoff ratio 0.5, mean pruning ratio 0.60165) records spec IDs/full descriptors, candidate/option counts, pruning/cutoff ratios with independent complexity-certificate verification (`results.json checks.complexity_measurements.heldout_suite`). Measured committed fixed/adversarial rows:

| instance | R | C | m | frontier | cutoff ratio | pruning ratio |
|---|---:|---|---|---|---:|---:|
| chain L2 k2 | 2 | [3,3] | [1,1] | [[1,2],[2,1]] | 0.5 | 0.0 |
| chain L3 k2 | 3 | [7,7] | [1,1] | [[1,3],[3,1]] | 0.375 | 0.4 |
| seed51 | 3 | [4,7] | [2,1] | [[2,3],[3,1]] | 0.375 | 0.72093 |
| seed8 | 2 | [3,2] | [1,1] | [[2,1]] | 0.5 | 0.61538 |
| pure guard | 3 | [4,4] | [2,2] | [[2,3],[3,2]] | 0.375 | 0.58140 |
| all-candidate R3 | 3 | [7,7] | [1,1] | [[1,3],[3,1]] | 0.375 | 0.4 |
| all-candidate R4 | 4 | [15,15] | [1,1] | omitted from bounded frontier sweep (candidate tightness measured) | — | — |

## 3. Exact duplicate-elimination boundary and dead-state divergence

**Theorem 4 (canonical replacement vs same-budget congruent quotient).**
Let `N` realize `Q` and let component `j` have duplicate exact supports.

1. **Canonical view-set replacement** replaces component `j` by its Round-29
   canonical view-set machine `View_j`, keeping every other component's
   states, tables, outputs and budget unchanged. The resulting network
   realizes `Q`; every reachable canonical view set `X` has exact support
   exactly `X`; hence distinct view sets have distinct exact supports and
   duplicates are eliminated. The replacement component has `|View_j|≤2^R`
   states (its count can increase, equal or decrease).
2. **Same-budget congruent quotient** uses the greatest equivalence `~_j` on
   reachable local states within each component with equal exact support and,
   for each participating action, identical guard definedness and
   `~_j`-equivalent targets. Quotienting by `~_j` is well-defined, realizes
   `Q` (refinement is constant on quotient fibers because canonical outputs and
   enabled masks depend only on support), preserves exact supports, and never
   increases any component budget. It eliminates duplicates iff they lie in
   one congruence class.
3. The congruent hypothesis is **strictly stronger** than duplicate existence.
   On the verified `k=2,A=3` profile `(2,3)` example, component 1 states 0 and
   2 both have exact support `{0,1}`, but on action 1 they target supports
   `{0}` and `{0,1}` respectively, so the congruence classes are discrete and
   no same-budget congruent quotient eliminates them. Canonical replacement
   of component 1 verifies `Q` at profile `(2,2)` with component 0's table and
   budget unchanged. On the congruent `R=1,A=1` example two duplicate states
   with targets cycling inside one class quotient from profile `(2,1)` to
   `(1,1)` and verify `Q`. 
4. **Lean formalization.** `CausalCanonicalViewSupport.lean` proves
   `exactSupport_viewSet`, `exactSupport_self_iff`,
   `exactSupport_injOn_range`, the Pareto-frontier dominance theorem
   `pareto_frontier_eq_of_dominated_subset` for Theorem 5, candidate-support cardinal bound `candidate_support_card_bound` plus general DFS leaf bound `dfs_leaf_bound` for Theorem 3, m_i=1 mask constancy `singleConfiguration_mask_constant`, Theorem 1 full product realization theorem `gc_product_realization` (with `sameTrace`/residual-intersection/singleton and product-mask lemmas), nonvacuous `C3`
   view-set support lemmas, and single-configuration corollaries
   (63 theorem/lemma declarations, no forbidden tokens, standard axioms only).

**Theorem 5 (Round-28 vs Round-30 dead-state divergence).** Let `F_28` and
`F_30` be accepted profiles in a fixed bound box under Round-28 exhaustive
synthesis (dead-state-permissive) and Round-30 reachable exact-support
profiles. Then `F_30 ⊆ F_28`; every `p∈F_28` restricts to reachable states
giving `q≤p` in `F_30`; hence state and bit Pareto frontiers in the box are
identical, and deviations are exactly dead-state padding. The committed
minimal witness (`R=2,A=1,k=2`, private action to component 0, `step=((1),(1))`,
`masks=(1,0)`, outputs `((0,1),(1,1))`) has Round-28 `(2,2)` feasible (one
dead allocated state) but Round-30 `(2,2)` rejected, with both frontiers
`[[2,1]]`.

## 4. Provenance, limitations and reconciliation

All claims are finite, bounded and exact; no polynomial algorithm, unconditional
lower bound, priority, physical-spacetime, biological or agency claim is made.
The minimal-profile factorization lemma in Theorem 1 is stated as
conjectural/qualification only (proof sketch, not a completed general proof);
its autogenerated exact sweep and independent verifier give finite
corroboration. Existing Round-1–30 artifacts are
preserved; `notes/round26_round31_round30_errata.md` records stale Round-30
secondary duplicate-elimination/claim-count wording without rewriting history.
Sources include inherited verified records plus new metadata-level complexity/
asynchronous-synthesis records with caveats.

Lean scope is deliberately delimited: the Lean-checked load-bearing general theorems are canonical view-set exact support/injection (Theorem 4), Pareto-frontier dominance plus m_i=1 collapse and mask constancy (Theorem 5), candidate-support cardinal bound and general DFS leaf-count bound `dfs_leaf_bound` (Theorem 3), and the full product realization theorem `gc_product_realization` for Theorem 1 sufficiency (with `sameTrace`, residual-intersection/singleton, product mask and action-commutation lemmas). Theorem 1 general necessity is qualified conjectural; Theorem 2 exact decision is the executable `joint_profile_feasible` criterion; remaining binomial/BFS accounting quantities and parameter-regime membership statements are exact arithmetic certificates and algorithmic accounting, not separately Lean-formalized.

## References (ledger)

See `sources/round26/round31/source_validation.json` for 19 records, DOIs/URLs,
verification level and caveats; inherited Round-30 records are preserved.
