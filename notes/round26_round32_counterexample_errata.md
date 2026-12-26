# Round 32 Counterexample Errata and Independent Audit

## Status

The reviewer-supplied counterexample is independently reproduced and verified.
It refutes Round-32 Theorem 1's k=2 "minimal-profile factorization" necessity
claim and therefore the claimed equivalence between marginal-minimum
existential all-pair GC and joint realizability.

Historical Round-32 files are preserved; this note is the additive scientific
correction and supersedes `R32REF-01`, `R32REF-02`, `R32REF-05`, `R32REF-06` as
described in `notes/round26_round32_claims_corrected.tsv`.

## Certified witness (independently reproduced)

- `k=2`, `R=7`, `A=7`, `q0=0`, all actions shared participants `{0,1}`.
- Raw masks: `[126,62,62,94,94,30,31]`.
- Raw outputs: `[[1,1],[0,1],[0,1],[1,0],[1,0],[0,0],[0,0]]`.
- Raw step table and supplied 3x3 local network/rho are committed in
  `experiments/round26_round32/counterexample.py` and checked by
  `tools/check_round26_round32_counterexample.py`.
- Result: all 9 local-state pairs reachable; `rho` replays all 9x7
  configuration/action pairs (outputs, availability masks, transitions) and
  passes the independent Round-30 network verifier.
- Marginal minima `(3,3)`; marginal option counts `(2,2)` = 4 pairs:
  - component 0 option masks: `(25,36,98)` and `(25,98,100)`;
  - component 1 option masks: `(7,40,112)` and `(7,104,112)`.
- `pair_count=4`, `gc_pairs=0`, `joint=True`, `order_ok=False`,
  `factorization_ok=False`, reason `joint_feasible_without_gc_family`.
- Support intersection audit: compatible pairs 9, reachable pairs 9,
  unreachable compatible pairs 0, non-singleton support intersections 1.
  In particular local pair `(2,2)` has marginal support intersection `{5,6}`
  while its realized joint residual is uniquely `6` (`rho[2][2]=6`).
  Thus the failure is not merely unreachable Cartesian local pairs: reachable
  pairs can have support intersections strictly larger than the conditioned
  joint residual relation.

Standalone certificate:
`experiments/round26_round32/data/counterexample_certificate.json` with
`ok=true` and no errors, produced by `tools/check_round26_round32_counterexample.py`.

## Mathematical audit

1. **Marginal lower bound.** Component 0 residual states 1 and 2 have the same
   current local output but action 5 maps them to residuals 0 and 2 with
   different component-0 outputs; no locally valid support can contain both,
   and residual 0 has a different current output from both, so at least three
   component-0 states are necessary. Symmetrically component 1 residuals 3,4
   are separated by action 6 (successors 3,0), with residual 0 of the other
   local output value, forcing at least three component-1 states. The supplied
   network achieves `(3,3)`.
2. **Existence of the 4 marginal options.** Exhaustive finite local support
   checking (reproduced by `core.factorization_diagnostics`, the independent
   standalone verifier, and Lean `marginal_options_exact`) gives exactly the
   two size-3 options per component listed above; sizes 1 and 2 are impossible
   (`no_small_comp0`, `no_small_comp1`).
3. **No all-pair GC at marginal minima.** Any component-0 size-3 family must
   contain both residuals 5 and 6 in some support (action 1 maps residuals 3,4
   in the unique output-1 support to 5,6). Symmetrically some component-1
   support contains 5,6 (action 4 maps residuals 1,2 to 6,5). Action 0 is
   enabled at residual 6 and disabled at 5, while both supports are ready via
   residual 6, so all-pair GC fails on residual 5 for every one of the 4 pairs.
   `no_gc_at_marginal_minima` checks all 4 pairs.
4. **Realization.** The supplied network realizes the specification at `(3,3)`;
   `network_realizes_spec`, `all_nine_reachable`, and Lean
   `complete_separation` check this from the operational tables.

## Corrected claims

- **Retracted:** Round-32 Theorem 1 necessity / minimal-profile support
  factorization; existential marginal-minimum all-pair GC is **sufficient but
  not necessary** for k=2 joint realizability.
- **Retained:** Round-31 constructive sufficiency theorem
  (`gc_product_realization` in `CausalCanonicalViewSupport.lean`) and the
  Python product verifier remain valid: an all-pair GC minimal-family pair
  constructs a realizing product network at `(m0,m1)`.
- **Retained exact criterion:** Round-30 `joint_profile_feasible` full
  reachable support-tuple closure with functional refinement and tuple guard
  correlation remains the exact decision procedure for general finite k.
- **Corrected structural principle:** marginal support intersections are not
  the conditioned joint residual relation; exact support intersections can be
  strictly larger than the residual actually realized at a reachable local
  pair. The localization error is the projection-then-intersection step.
- **Cutoff-tightness retraction:** `R32REF-05`/`R32REF-06` are retracted.
  The `(8,1)` multiset realization of the R=3 witness is dominated by the
  feasible distinct-only `(3,1)` profile for the same specification (also
  feasible `(4,1)`,`(5,1)`,`(6,1)` exist) and therefore does not demonstrate
  optimal cutoff tightness or a Pareto frontier exceeding `R`. The `2^R` bound
  remains only a proved solver/cutoff upper bound; frontier optimality and
  universal `n_i<=R` on the frontier remain open/scoped observations.
- **Higher-arity hierarchy:** the explicit k=3 R=2 A=2 negative witness and
  positive `chain_L2_k3` profile `(1,1,2)` were independently replayed by the
  existing Round-32 verifier and remain valid as finite witnesses; the exact
  general-k N&S statement remains the Round-30 tuple solver, not a new
  closed-form pairwise reduction.

## Lean formalization

`proofs/lean_mathlib/round26_metadata/Round32/CausalCounterexample.lean`
compiles directly (`lake env lean`, rc=0), contains no `sorry`/`admit`/
`native_decide`/custom axioms, and proves from operational transition/output/
mask definitions:
- `no_small_comp0`, `no_small_comp1` (marginal lower bounds);
- `marginal_options_exact` (exact four size-3 option families);
- `no_gc_at_marginal_minima` (all 4 pairs fail GC);
- `network_realizes_spec`, `all_nine_reachable` (realizing network and full
  reachability);
- `complete_separation` (conjunction of the separation).
Printed axioms for `complete_separation` are standard only (`propext`).

## Provenance

Historical Round-32 commit `d33e5d6`, file-level records and manifests are
preserved; diagnostic fix recorded at `c80727a`; external reviewer witness
fields and reproduction are attributed in this note and
`experiments/round26_round32/counterexample.py`. No earlier claim file is
silently rewritten.
