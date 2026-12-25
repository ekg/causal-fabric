# Round-22 post-audit Mathlib-backed Lean remediation

Historical Round-22 snapshot `5aab9aa` and its audit ledger are preserved unchanged.
The independent goal audit rejected completion at `5aab9aa` because the general
Lean obligations of the Round-21/22 programme remained certificate-scope or
special-case in the Mathlib-free library (`D-R22-04`).  This addendum records the
post-audit remediation in a separate pinned Mathlib-backed project, as explicitly
permitted by the objective.  It is an addendum rather than a rewrite of the
historical manuscripts/audit rows.

## New project and pinning

- Project: `proofs/lean_mathlib/NecessaryOrganizationMathlib` (10 modules plus umbrella).
- Toolchain: `leanprover/lean4:v4.37.1`.
- Mathlib4: git dependency pinned at commit
  `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf` (tag `v4.37.1`) in both
  `lakefile.toml` and committed `lake-manifest.json`; local compatible
  dependency `../lean` supplies the Mathlib-free partition/graph definitions.
- Checker: `tools/check_necessary_organization_mathlib_lean.py` (9/9 PASS,
  JSON available), test: `tests/test_necessary_organization_mathlib_lean.py`;
  both are invoked in `tools/reproduce.sh --quick`.
- Metadata: `proofs/lean_mathlib/necessary_organization_mathlib/{claims.tsv,
  theorem_map.tsv,notes.md}` with new claims `MM-00..MM-05`; this separate
  ledger is not merged into the historical 5,612-row root snapshot so prior
  Round-17–19 provenance hashes and claim snapshots remain intact.
- Every public theorem is probed with `#check` and `#print axioms`; all completed
  proofs depend only on `{propext, Classical.choice, Quot.sound}` (or no axioms),
  with zero `sorry`, `admit`, `native_decide`, `unsafe`, or custom `axiom`.

## Discharged auditor obligations

1. **Optimal half-integral fractional vertex covers and weighted rounding.**
   `HalfIntegral.extreme_point_half_integral` proves extreme points of the
   compact convex fractional-cover polytope lie in `{0,1,1/2}`;
   `fractional_half_integral_rounding` rounds any weighted fractional cover in
   the polytope to a `HalfIntegralCover` without increasing weighted cost.
2. **Finite fields of size `2^t` and all-`t` projective families.**
   `Projective.projectiveFamily_exists` constructs, for every `t >= 1`, an
   explicit projective direction family over `GaloisField 2 t` with
   `2^t+1` pairwise-discrete `2^t`-class partitions of `Fin(4^t)`.
3. **General weighted lower bound/eventual equality, ceiling accounting, clique
   thresholds, and exact joint recovery.** `JointLaw.weighted_joint_encoding_law_unconditional`
   internally chooses an optimal half-integral cover and constructs direction
   assignments from the projective family, proving the weighted ceiling law and
   exact joint recovery on `m <= 2^t + 1` without supplied cover, dual,
   projective-family, or direction-assignment certificates;
   `JointLaw.clique_threshold_unconditional` proves the unconditional clique
   equality on `2 <= m <= 2^t+1`.
4. **General hypergraph/MDS/extension-field collapse.** `MDS.mds_linear_injective`
   proves the finite-field Vandermonde evaluation map injective;
   `HypergraphMDS.mds_block_construction` builds a general block recovery code
   from any fractional cover with explicit scale/field/share/remainder ceiling
   accounting; `HypergraphMDS.hypergraph_collapse_asymptotic` proves for every
   finite hypergraph with nonempty edges and every nonnegative real weight vector
   that `WCost_w(t)/t -> tau_f^w` with all-`t` eventual upper/lower bounds.
5. **Complete operational executable DAG equivalence and multi-boundary
   shared-interface networking.** `DagEquivalence.dag_program_iff_partition`
   proves existence of executable acyclic producer/level/gate/output programs
   with capacities iff the partition decomposition exists;
   `MultiInterface.multi_interface_tables_iff` and
   `multi_interface_cost_product` prove arbitrary finite shared-boundary chains
   factor through executable multi-interface tables with boundary-once product
   cost.
6. **General constants-forbidden construction/lower bound/explicit threshold.**
   `ConstantsForbiddenGeneral.constants_forbidden_general` internally chooses an
   optimal half-integral cover and constructs actual partitions using a binary
   `F2` functional, all-`t` projective directions, and binary kernel-coset
   partitions avoiding used directions; it proves the exact weighted ceiling
   cost `W + (t-1)*halfCoverCost(x2)` (equiv. `W+(2t-2)*tau_f`) and lower bound
   for every nonconstant feasible realization for all `t >= 1`, with uniform
   threshold `ceilLog2(m) <= t` in `constants_forbidden_uniform_threshold`; and
   `ProductForm.joint_beats_coordinatewise_k4_t2` (joint-vs-coordinatewise
   distinction on K4 at t=2: product-form ceiling cost 10 versus unrestricted
   joint constants-forbidden feasible cost `<= 8`).

## Preserved history and residual scope

The historical Mathlib-free `NecessaryOrganization` library (18 modules, 180
probes), historical Round-22 lanes and their audit ledger are untouched;
`D-R22-04` remains visible there as the pre-remediation snapshot and is marked
resolved by this addendum and `MM-00..MM-05`.

Residual limitations are explicit and are not overclaimed: the Mathlib-backed
constants-forbidden theorem uses nonnegative integer weights and a uniform
`m <= 2^t`/`ceilLog2(m) <= t` threshold (the exact chromatic/affine thresholds
`T_dir`/`T_aff`, rational-weight scaling, and finite atlas remain established in
the Round-22 exact lanes); the hypergraph theorem uses a finite message-function
model equivalent to normalized finite partitions; exact nonmultiple
finite-blocklength optima, prime-power extension-field refinements,
non-projective clique realization for `m > 2^t+1`, and topology optimization
remain open as recorded in the historical Round-22 front matter.  Prior Rounds
1–21 negative/scoped/refuted/open results and all claim IDs are preserved.
