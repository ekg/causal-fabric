# NecessaryOrganizationMathlib (pinned Mathlib-backed Lean project)

This project was added after the independent Round-22 goal audit rejected completion
because the Mathlib-free library left the general Round-21 weighted law,
all-`t` finite fields/projective families, general hypergraph MDS collapse,
complete operational DAG equivalence, multi-boundary gluing, and general
constants-forbidden theorem as certificate-scope or special cases.

Toolchain and dependency pinning:

- `lean-toolchain`: `leanprover/lean4:v4.37.1`.
- `lakefile.toml` / `lake-manifest.json`: Mathlib4 git dependency pinned at
  `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf` (tag `v4.37.1`), plus local
  Mathlib-free `../lean` dependency for the compatible `NecessaryOrganization`
  partition/graph definitions.
- All sources are under `NecessaryOrganizationMathlib/`; the umbrella
  `NecessaryOrganizationMathlib.lean` imports every module.

Discharged obligations (all proved, no `sorry`, `admit`, custom `axiom`, or
`native_decide`; `#print axioms` dependencies stay inside
`{propext, Classical.choice, Quot.sound}`):

1. `Projective.projectiveFamily_exists`: `GaloisField 2 t` and explicit
   projective direction families for every `t >= 1`.
2. `HalfIntegral.extreme_point_half_integral` and
   `fractional_half_integral_rounding`: compact convex fractional-cover polytope
   extreme points are `0`, `1`, or `1/2`; weighted fractional covers round to
   half-integral covers without increasing objective.
3. `JointLaw.weighted_joint_encoding_law_unconditional` and
   `clique_threshold_unconditional`: internally choose an optimal half-integral
   cover and construct direction assignments from the projective family; no
   supplied cover, dual, projective-family, or direction-assignment certificate
   remains on `m <= 2^t + 1`.
4. `MDS.mds_linear_injective` (Vandermonde evaluation at distinct points) and
   `HypergraphMDS.mds_block_construction`, `hypergraph_collapse_asymptotic`:
   finite-field MDS block coding with rational-cover scaling, field-size rounding,
   floor-block plus remainder, weighted ceiling-bit accounting, and all-`t`
   eventual convergence `WCost_w(t)/t -> tau_f^w` for arbitrary finite
   hypergraphs with nonempty edges and nonnegative real weights.
5. `DagEquivalence.dag_program_iff_partition`: complete finite acyclic executable
   producer/level/gate/output program with capacities exists iff the partition
   decomposition exists.
6. `MultiInterface.multi_interface_tables_iff` and
   `multi_interface_cost_product`: arbitrary finite chains of shared boundary
   ports factor through executable multi-interface tables with product cost.
7. `ConstantsForbiddenGeneral.constants_forbidden_general` and
   `constants_forbidden_uniform_threshold`, and `ProductForm.joint_beats_coordinatewise_k4_t2`
   (joint-vs-coordinatewise K4 t=2 distinction: product-form ceiling cost 10 versus unrestricted
   joint constants-forbidden feasible cost `<= 8`): general finite simple graphs,
   optimal half-integral cover existence, binary functional + projective
   directions + binary kernel-coset avoidance construction, weighted ceiling
   exactness, all-`t` nonconstant lower bound, and uniform explicit threshold
   `ceilLog2(m) <= t` (hence `m <= 2^t`). The cost is stated as
   `W + (t-1)*halfCoverCost(x2)` for the internally chosen optimal half-integral
   `x2`, equivalently `W + (2t-2)*tau_f`; rational-weight scaling and the exact
   chromatic/affine `T_dir`/`T_aff` below the uniform threshold remain recorded in
   the exact Round-22 lanes and are not overclaimed here.

Residual scope notes (not hidden):

- The mathematical hypergraph theorem uses a finite message-function model
  `HGraph m = Finset (Finset (Fin m))` with full-recovery injective joint
  messages; this is equivalent to normalized partition models up to class-count
  ceiling cost (normalizing a function gives a partition with at most `q`
  classes and preserves joint injectivity). Exact nonmultiple blocklength optima,
  extension-field prime-power refinements, and non-projective `m > 2^t+1`
  realization remain open in the Round-22 lanes.
- The weighted constants-forbidden Lean theorem is stated for nonnegative integer
  weights; rational weights are covered by the exact Python/atlas lane and
  rescale to integer weights after clearing denominators, while the general
  below-threshold exact optimum remains open as recorded in R22CF-10.

## Round-23 Lean extension (`Round23Model.lean`, `Round23Linear.lean`, `Round23.lean`)

- `Round23Model`: finite distributed observation/demand operational model, local
  observation-only encoders, heterogeneous demands/side-info/decoder sets,
  zero-error `Realization`, weighted ceiling cost, `CtCeil`, `Cinfty`, relaxation
  tiers; proves coordinate `coverage_iff` (necessary/sufficient, all t>0) and
  `single_demand_disjoint_lower`/`upper` exact cost theorem for the disjoint
  single-demand class.
- `Round23`: unconditional all-t distributed XOR alphabet/cost lower `2t` and
  common-source upper `t`.
- `Round23Linear`: 11-message linear operational model over `ZMod 2`;
  `linear_profile_reduction` proves its conditional rank/entropy profile has
  monotonicity, submodularity, decoder equalities, alignment-edge bounds and
  profile Ingleton inequality; `ingleton_subspaces` proves Ingleton's subspace
  inequality by dimension identities; `linear_separation_lower` derives
  unconditional `13*t <= 5*H` (rate >=13/5 >5/2), a non-Shannon linear separation
  with no unproved inequality hypotheses.  General nonlinear deterministic ZY
  separation remains exact-certified in the Python audit lanes with classical ZY
  cited rather than assumed in Lean.

Build/check commands:

```
cd proofs/lean_mathlib
lake build
cd ../..
python3 tools/check_necessary_organization_mathlib_lean.py --json
# also invoked automatically from tools/check_necessary_organization_lean.py
```

## Round-24 endogenous causal foundations (`CausalEvent.lean`)

`NecessaryOrganizationMathlib.CausalEvent` adds the clock-free event layer:
`EventStructure` (strict partial order with no time field), `CausalCut`
downsets with union/intersection, `MaximalFrontier` antichain theorem,
`boundary_sources_not_antichain_example` (a concrete three-event causal order
showing crossing boundary sources need not be an antichain), `LocalExecution`
with derived pass counts, `Refinement` reachability preservation, `Layering`
(an explicit synchronous foliation), and finite deterministic
`ResidualEquiv` equivalence.  All 14 public theorems are probed by the
Mathlib checker; no forbidden proof tokens or unproved axioms are used.

## Round-24 causal delay (`CausalDelay.lean`)

`NecessaryOrganizationMathlib.CausalDelay` formalizes over finite history lists
the exact finite-average collision recurrence, the finite-horizon iterated
bound, the elementary `q^L >= L` inequality for `q>=2`, the limiting bound
`C <= (q+1)/q` when `b=1/q`, and the immediate consequence
`m <= (q+1)q^D`.  The module uses no measure-theoretic probability, global
clock or supremum attainment; all 9 public theorems are probed by the Mathlib
checker.

## Round-24 weighted graph compatibility (`CausalGraph.lean`)

`NecessaryOrganizationMathlib.CausalGraph` proves the weighted-collision
limit bound `C_w <= ((q+1)/q) alpha`, the weighted upper bound
`W <= (q+1) q^D alpha`, and its fractional-chromatic consequence
`fractional_chromatic_necessary_bound`.  Together with the exact `D=0`
partition-homomorphism characterization and the `KG(6,2)` separation
(`chi_f=3 <= 3` but not 3-colourable), this formalizes the weighted
obstruction and its scope boundary.  All three public theorems are probed.

## Round-24 finite-state memory lower bounds (`CausalMemory.lean`)

`NecessaryOrganizationMathlib.CausalMemory` formalizes finite-state residual
distinguishability: `distinct_residuals_need_states` proves N pairwise
distinguishable histories require at least N states, and `few_states_collide`
gives the contrapositive.  This is the formal Myhill–Nerode/Hankel lower-bound
principle behind the `q^D` encoder/decoder state bounds and memoryless-delay
collapse recorded in the Python memory lane.

## Round-24 spatial causal geometry (`CausalSpatial.lean`)

`NecessaryOrganizationMathlib.CausalSpatial` proves the integer interaction-line
metric axioms (including `lineDist_triangle`) and constructs finite directed
path causal orders as `EventStructure` instances, with reachability iff order
index `<=`.  It provides the abstract spatial layer used with the exact layout,
propagation, burst and Rule-150 checks in the Python spatial lane, without
claiming physical-spacetime emergence.

## Round-24 regularization with deadlines (`CausalRegularization.lean`)

`NecessaryOrganizationMathlib.CausalRegularization` proves the burst-header
rate law `r+e/(D+1)`, monotonicity/bounds, epsilon-convergence to `r`, and the
fixed-state-cap persistent gap `e/(S+1)>0`.  Together with the Python C5
deadline collapse, polynomial overhead tables and identical-asymptotics /
different-`T_epsilon` family, this formalizes the declared block-window
regularization hierarchy.

## Round-24 Cadence bridge (`CausalCommitment.lean`, `CausalCadenceBridge.lean`)

`CausalCommitment` proves `runN` advances `passCount` by exactly `n` and embeds
commitment chains into finite path causal orders.  `CausalCadenceBridge`
extracts the audited Cadence local-recursion present and two-node message-flow
contracts: `CadenceNodeModel` has no global clock field, `MessageFlow` excludes
causal reversal, `AsyncCompatibility` is a family of message flows over one
event structure, and `pathLayering` yields a synchronous coordinate/rank.
Together with the `CausalEvent` regional/frontier/residual/refinement modules
this forms the Round-24 causal organization library.  The separate
`~/cadence-lean` repository uses Lean v4.35.0-rc21 while this project is pinned
to v4.37.1; the Python reconciliation lane pins source hashes and this Lean
module is the explicit audited-contract interface, not a hidden cross-toolchain
import.
