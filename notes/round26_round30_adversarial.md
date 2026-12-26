# Round 30 Adversarial Checks and Scoped Open Questions

## Verified adversarial outcomes

1. **Marginal conditions are necessary but not sufficient.** Shared chain
   `L=2,k=2` has marginal local minimum 1 for both components but `(1,1)` is
   jointly infeasible; exact frontier is `[(1,2),(2,1)]`. `seed51` (`R=3`)
   marginal `(2,1)` is jointly infeasible, joint frontier `[(2,3),(3,1)]`;
   `seed8` (`R=2`) marginal `(1,1)` jointly infeasible, joint minimum `(2,1)`.
   Independent verifier confirms each feasible profile witness and infeasible
   exclusion. A pure guard/refusal gap with no nonfunctional-refinement
   ambiguity is the single-shared-action `R=3,A=1,k=2` specification:
   `parts=(a0:{0,1})`, `masks=(1,1,0)`, `step=((1),(2),(2))`,
   `outputs=((0,0),(1,1),(0,1))`. Marginal profile `(2,2)` has option counts
   `[1,1]` but fails solely by `guard_correlation`; exact frontier is
   `[(2,3),(3,2)]` (both witnesses replayed with 3 reachable configs).
2. **Component minima not simultaneously attainable.** For shared chain
   `k>=2,L>=2`, any realization needs some component with `>=L` states (fresh
   refusing state along the deterministic orbit), while every component has
   marginal minimum 1; Pareto frontier is exactly the `k` incomparable unit
   profiles with `L` in one coordinate. Verified by unrestricted computation
   on `(k,L) in {(2,2),(2,3),(3,2),(3,3)}`.
3. **Cartesian combinations vs reachable configurations.** Joint feasibility
   explores reachable closed configuration pairs with refinement-consistent
   residuals; it does not take Cartesian products of marginal possibilities.
   `seed8`/chain cases show a marginal family of size 1 can satisfy every local
   cover condition yet have no reachable joint refinement.
4. **Arbitrary support families vs canonical blocks.** Six-event lower bound
   reconstructs all 26 I-closed/output/private-ready candidate subsets per
   component and exhausts distinct-support families through size 6; it never
   assumes partitions of the 7 canonical blocks. Independent audit found 14 of
   26 candidate supports per component are not unions of canonical blocks, and
   2 of the 5 valid size-6 families use non-canonical-block supports. The
   canonical-block Bell(7)=877 search is documented only as a secondary witness
   enumeration, never as the lower-bound justification.
5. **Profile-semantics correction (dead vs reachable states).** Round-30's
   bounded exact-support criterion counts *reachable* local states: every local
   state in the profile must have nonempty exact support (`support_not_exact` /
   `unreachable_local_state`). A realization with an unused dead local state
   (e.g. `k=2,A=1,parts=({1},),R=2` with component 0 having an unused row) is
   valid in the general tableau sense but lies outside the profile convention;
   dead states are removable and do not change Pareto-minimal state budgets.
   Round-28 exhaustive bounded synthesis is dead-state-permissive; the declared
   cross-check grids happen to be convention-insensitive, and broader random
   checks showed differences only of this dead-state form. The manuscript and
   claims state the reachable-state profile convention explicitly.
6. **Verifier trust boundary and hardening.** `verifier.py` reconstructs the
   residual quotient, candidate supports, initial closures, local options,
   transition/guard obligations and joint constraints from the original `Spec`
   rather than trusting solver fields; it validates finite availability
   well-formedness (including disabled-action stuttering), participant sets,
   profile arity/positivity, and owner=min(participant), replays witnesses by
   product BFS/support reconstruction, checks every logical/metadata field and
   digest of cover certificates, and verifies frontier minimality/completeness
   by down-set plus cutoff/layer coverage. `certificate_verifier` now records
   17 rejected tampering categories (including omitted incomparable frontier
   point, dominated claimed frontier, invalid arity, disabled non-stutter spec,
   owner mismatch and secondary cover-metadata fields). It is an
   implementation-level independent re-derivation sharing the support
   characterization, not a separate competing theory.
7. **Canonical-guard normal form and congruent duplicate elimination.** Every
   realization can be converted, with identical state set/supports/reachability/
   refinement, to canonical guards (defined iff support contains a mask-1
   residual). In canonical form, the greatest equivalence congruent on supports
   and participating transitions can be quotiented with state budgets and
   reachable configurations nonincreasing; if refinement is constant on
   quotient fibers it descends. Universal elimination for non-congruent
   duplicate-support states (different target supports or a common-complement
   fiber carrying two residuals) remains open/conjectural.
8. **Duplicate-support finite evidence.** A reproducible deterministic search
   (`experiments/round26_round30/duplicate_search.py`) exhausts the
   quotient-deduplicated domain `k=2,A=2`, raw `R=2`, all nonempty participant
   patterns, all 16 binary output patterns and reachable models: 6,012 unique
   quotient specs (5,904 `R=2`, 108 `R=1`), 63,296 profiles checked under the
   `2^R` cutoff, 144 specs with duplicate local options, zero multiset-only
   profiles, zero essential-duplicate counterexamples and zero layout caps.
   Calibration specs (chains `k,L in {2,3}`, seed51, seed8, collective C3) have
   identical multiset and distinct-only Pareto frontiers. An independent
   exploratory worker also recorded bounded negative searches including `A=3`
   and `R=3` probes (`notes/round26_round30_duplicate_worker.md`). No universal
   elimination theorem is claimed; R30JNT-04 remains `conjectural`.
9. **Exploratory marginal-gap map (non-normative, independent worker).** A
   separate read-only exploration over 15 small grids
   `(R,A,k)` with `R in {2,3,4}`, `A in {1,2,3}`, `k in {1..4}` enumerated
   387,772 unique residual specs and found 24,351 non-dominated marginal gaps
   (marginal conditions feasible, joint infeasible, no componentwise-smaller
   feasible profile); tags were `nonfunctional_refinement` 13,978,
   `guard_correlation` 5,173, both 5,200, and zero pure `support_not_exact` or
   `support_containment` gaps; no gaps for all-private actions or `k=1`, minimum
   `(R,A,k)=(2,1,2)`. This is exploratory boundary evidence, not a committed
   proof artifact; the pure guard example in item 1 is directly rechecked with
   the committed solver/verifier.
10. **Bounded cross-check caveat.** Agreement with Round-28 exhaustive synthesis
    on declared small grids verifies implementation and scope but is not
    evidence for unbounded/asymptotic claims.

## Scoped open questions

- Universal duplicate-support elimination classification for arbitrary finite
  specs, or an explicit Pareto-essential duplicate counterexample outside the
  searched finite domains (especially non-congruent target/fiber conflicts).
- Exact complexity/asymptotics of support-family Pareto search and cutoff
  tightness beyond declared cases.
- Full Lean formalization of the algorithmic joint-cover completeness theorem
  (the Lean module formalizes the load-bearing arbitrary-`k` support/refusal/
  closure/realization implications and concrete chain instance; Python exact
  solver/verifier covers finite algorithms).
- External human specialist review of classical asynchronous automata
  minimization/bounded distributed synthesis boundaries.
