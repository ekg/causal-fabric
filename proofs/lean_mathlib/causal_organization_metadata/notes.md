# CausalOrganization Mathlib-backed library metadata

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

## Additional Round-24 Lean modules (post-audit remediation)

`CausalPriority` defines finite priority universes and height-minimizing `tau`,
with witness/composition bounds. `CausalProjective` proves D=0 pair recovery
over any finite field and general truncated-family cardinality
`q^(D+1)+q^D`. `CausalGraphDefs` defines finite graphs, independent sets,
weighted independence/fractional-chromatic bounds, balanced partitions and
orthogonality, and proves the three binary partitions pairwise orthogonal.
`CausalHigherOrder` proves the k=2 bound reduction and binary k=3,m=4 any-three
recovery code. Python lanes supply all-D inverse checks, KG(6,2) separation,
higher-order non-sharpness/A_2(6,3)=8, and open frontiers.
