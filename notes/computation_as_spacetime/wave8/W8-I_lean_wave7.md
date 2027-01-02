# W8-I — Finite Lean core of Wave-7 realization boundaries

## Orientation record

1. **Question.** Following [DIRECTION.md](../../../../DIRECTION.md), which operational distinctions and composition constraints are necessary across admissible realizations? This stage targets W7-D's failure of synchronous composition under exact reachable-support semantics and W7-B's separation of observational recoverability from constancy on a task fiber.
2. **Alternatives and assumptions.** Synchronous transition systems and arbitrary observation maps are declared mathematical specializations. Asynchronous/stutter composition, pruning inaccessible residuals, and tasks carrying additional information are competing formulations. No clock, metric, dimension, or topology is inferred from this specialization.
3. **Advance, boundary, failure.** A useful boundary is a nonempty factor realization whose unpruned synchronous square has an empty realization fiber, together with an explicit synchronization hypothesis recovering product exactness. A second boundary is an observable but nonconstant task functional, and a concrete indistinguishable pair. Failure would be encoding the desired conclusion as a hypothesis or silently replacing strict realization semantics by a weaker carrier.
4. **Audit versus progress.** Kernel compilation and axiom/probe counts attest the stated mathematics only. The conceptual contribution is exposing which realization and observation hypotheses carry necessity; theorem counts do not establish sustained organization.
5. **Unresolved and redirection.** Full operational tensor cost optima, general task-language classification, and an anti-spectator criterion of generativity remain outside this finite core. Correspondence gaps and any corrected scope discovered during formalization will be recorded explicitly rather than extending a checklist.

## Work record

Started 2027-01-02 at approximately 06:05 UTC; the proof and verification work
was timeboxed to a finite core, with no search or external laboratory reruns.
`DIRECTION.md` was read in full before the Wave-8 brief and inherited research.
The Lean README, CORRESPONDENCE and verifier and W7-D/B/G/F/A notes were read;
the program charter/orientation and the Wave-7 manuscript, synthesis/status and
final-verification records supplied broader context. W7-D and W7-B were
selected; W7-G/F/A were retained as alternative targets and scope boundaries.
The requested `contact_supervisor` tool is absent from the available tool
catalog; no coordination decision was needed for the authorized file scope.

## Definitions and exact results

The new module is
[`Wave8Formal.lean`](../../../../proofs/lean/CausalFabric/Wave8Formal.lean),
namespace `CausalFabric.Wave8Formal`. The mathematical layers are separate:
`Tensor.System` describes a declared transition behavior, `Tensor.Layout`
describes its two-component realization, and `Fibers` describes what an
observation map can recover on a specified task/budget subfiber. There is no
metric or physical-clock claim.

### W7-D §4: composition under exact reachable supports

The formal specialization has **two all-shared components, full action masks,
and constant outputs**. `Layout.Strict` keeps distinct nonempty supports in
each component, support coverage of every residual, containment closure under
each action, a functional chart, the initial/refinement laws, and both exact
support projections from reachable local tuples. Under full masks and
nonempty supports, every local ready set is the full action set, so the guard
is automatic. Constant outputs make output constancy automatic. No reachability
or exactness law is omitted. A total chart is used, with values outside the
reachable set unconstrained and operationally irrelevant.

1. **Necessary reachability.** `Layout.Strict.chart_reachable` proves that
   every reachable local tuple has a reachable chart residual.
   `Layout.Strict.all_residuals_reachable` then derives reachability of every
   residual from support coverage and exact projection. This requirement is
   proved from realization laws, not installed in `Strict`.
2. **The empty tensor fiber.** `collapse` has residuals `Bool`, action `Unit`,
   initial `false`, and every step sends every residual to `true`.
   `singletonLayout` supplies the W7-D `(2,2)` singleton-support realization;
   `singleton_strict` and `singleton_lossless` verify it in Lean.
   `collapse_tensor_reach_iff` proves that the synchronous square reaches a
   pair exactly when its components are equal. Thus the two cross residuals
   remain in the declared residual set but are inaccessible.
   `collapse_tensor_empty_fiber` proves **no strict layout on any two local
   carrier types exists** for this unpruned square. `tensor_counterexample`
   bundles realizable/lossless factors with failure of synchronization and
   the empty product fiber.
3. **Conditional product construction.** `System.ExactlySynchronized` requires
   every pair of individually reachable states to be jointly reachable.
   `reach_tensor_projects` proves the converse inclusion without assumptions;
   `reach_tensor_iff` gives equality. Applied to the **chosen local tuple
   machines**, this hypothesis makes `Layout.product_strict` prove every
   strict law for Cartesian supports and componentwise transitions.
   `Layout.product_lossless` preserves the exact fiber/box equivalence.
4. **Implemented stutters and nonvacuity.** `System.synchronized_of_stutters`
   proves synchronization when each actual composed state space has an
   identity action. The proof first advances the left component while the
   right stutters, then advances the right while the left stutters.
   `stutteringCollapse` has step `q OR a`, so action `false` is an identity;
   its canonical singleton layout is strict and lossless. The named
   `synchronized_product_witness` proves the product is strict/lossless and
   reaches `(false,true)`. Both factors have two residuals, so the positive
   conditional result is not confined to singleton systems.
5. **Profiles.** `product_profile` proves local cardinalities multiply for
   finite carriers. `profile_bounds` proves
   `max(n0*m0,n1*m1) ≤ max(n0,n1)*max(m0,m1)` and
   `n0*m0+n1*m1 ≤ (n0+n1)*(m0+m1)`.
   These are witness-profile bounds; optimum costs and empty-fiber `∞`
   conventions are not defined in Lean.

This is W7-D's full-mask counterexample and a full-mask specialization of
Proposition 3, not a formal proof of the arbitrary-mask optimal-cost
Corollary 3.1. In particular it cannot restore unconditional tensor
submultiplicativity. Spec-level stutter without identity implementation on
the actual local states is not used as a sufficient hypothesis.

### W7-B §§1–2: forcing, recoverability, selection, and finite views

`Forced F G` means a **nonempty** fiber `F` on which `G` is constant.
`Recoverable F obs G` is the kernel condition
`obs x = obs y → G x = G y` for `x,y∈F`. `Factors` asks for a map from
observations to values agreeing with `G` on `F`.

1. `recoverable_iff_factors` proves the exact equivalence on any nonempty
   fiber, using classical choice for representatives and one fiber member
   as the value outside the observed image. `forcing_decomposition` proves
   that forcing additionally requires that factor to be constant over
   `obs '' F`. `exact_observation_forcing_iff` proves recoverability and
   forcing coincide when `obs` is already constant on the nonempty fiber.
2. `selection_triviality` proves arbitrary inverse-image predicates force
   every attained value. `ObservationClosed budget F obs` explicitly retains
   the budget in the observation-saturation condition.
   `nonforcing_of_indistinguishable` proves nonforcing when a task contains
   one member of an equal-observation/different-value pair and is closed
   under observations inside a budget containing the other member.
   `selection_not_observation_closed` states precisely why selecting away
   that conflicting member uses information beyond the observation.
3. `recoverable_not_forced_witness` uses identity observation and identity
   target on all Booleans: the target is recoverable and nonconstant.
   `empty_not_forced` prevents vacuous forcing on an obstructed fiber.
4. `Views.rootedView` recursively records a root color and a multiset of
   neighbors' prior-depth views. It unwinds walks, retaining backtracking;
   it is not an induced graph ball. `uniform_regular_views` proves the
   common view of a uniformly colored degree-`d` neighbor system by
   induction at **every finite depth**. `viewSet` deduplicates the collection
   across vertices, omitting multiplicity and vertex count.
5. Explicit C3 and C6 neighbor tables have proved degree two, symmetry, and
   no loops. `cycle_views_equal` proves all-depth view-set equality.
   `cycle_task_nonforcing` quantifies over **every predicate on that view
   set** accepting C3 and shows it cannot force the carrier vertex count;
   `view_local_witness` bundles indistinguishability, counts `3≠6`, failure
   of recoverability, and failure of forcing. The budget must admit both
   sizes. No matched-vertex-count claim is made.

The selection theorem uses an actual conflicting pair in the stated budget.
It does not claim that nonrecoverability somewhere in an ambient realization
class prevents every observation-defined subfiber from forcing a value.
This explicit pair formulation avoids ambiguity in an informal global
reading of W7-B Proposition 1.2.

## Evidence and checks

The final targeted compilation emitted no warnings or errors. The full,
unchanged verifier exited **0 / PASS**. Its report has
`generated_utc = 2027-01-02T06:14:44Z` (the report's start timestamp).

| Check | Result |
|---|---|
| Modules | 22/22 compile, including `Wave8Formal` and `Integration` |
| Audited constants | 2027 |
| Theorem constants | 1189, including generated/private helpers |
| Public `#print axioms` probes | 932/932, no missing names |
| Allowed axioms | `propext`, `Classical.choice`, `Quot.sound` only |
| Axiom violations | 0 |
| Forbidden/advisory token hits | 0 / 0 |
| Compile errors / proof-hole warnings | 0 / 0 |
| Missing imports / dependency cycles | 0 / 0 |
| Verifier failures | `[]` |
| New-module output | Empty: no compiler or linter warnings |

`Integration.lean` adds the import and 20 explicit anchors. The verifier
independently discovers/probes all public theorems, including generated public
declarations; anchor count and probe count are different measures. These
counts attest source coverage, not conceptual progress. README's compact JSON
snapshot was generated from the passing report, preserving historical counts.

Exact validation commands (repository root unless a working directory is shown):

```bash
# Working directory: /home/erikg/causal-fabric/proofs/lean_mathlib
lake env lean --root=../lean ../lean/CausalFabric/Wave8Formal.lean

# Working directory: /home/erikg/causal-fabric
python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w8.json > /tmp/cf_verify_w8.stdout.json
sha256sum /tmp/cf_verify_w8.json proofs/lean/CausalFabric/Wave8Formal.lean proofs/lean/CausalFabric/Integration.lean
git diff --check
git diff --cached --name-only
```

Hashes at the successful source snapshot:

| Artifact | SHA-256 |
|---|---|
| `/tmp/cf_verify_w8.json` | `bc65048dd7b42474efd228602e478d54beaf77f078857341ce33c303ceb8039a` |
| `Wave8Formal.lean` | `269efd9150fccb84965c23a0227f314aa8354da90eb22a4d0ef265b146dce7dd` |
| `Integration.lean` | `409ed2d63327f1b98aba88412c027a6bef1cafd67f2223b9ad6ea630c3d9a738` |

During development, targeted compilations exposed ordinary elaboration issues
(action-type mismatch, induction generalization, and simplifier unfolding).
They were repaired in the new module without adding assumptions or weakening
the targeted statements. The final targeted check and the first full verifier
run both passed; there are no unresolved Lean failures. No external lab result
was regenerated or treated as a proof.

## Correspondence gaps, residual risks, and unresolved items

- **Tensor scope.** Full masks, constant outputs, two all-shared components.
  General masks, nonconstant outputs, partial participation and `k>2` are
  external. No optimization/premium/asymptotic theorem is formalized.
- **Independent carrier.** The module uses a strict layout definition with
  explicit correspondence to W7-D. No conversion theorem to the older
  `OperationalFactorization.DetMaskSpec` or Python lab schema is proved.
  Generic lemmas permit arbitrary types; finite witnesses and the finite
  cardinality theorem provide the requested finite core.
- **View scope.** Recursive neighbor multisets with backtracking and uniform
  colors, deduplicated across vertices. No protocol, graph-cover, metric-ball,
  matched-`N` geometric invariant, or global task-language classification is
  formalized. Vertex counts are supplied by the explicit finite carriers.
- **Other targets.** W7-G threshold/count-blind/rule-C facts, W7-F spectator
  hardening/no-go, and W7-A bounded-volume lasso remain unformalized here.
  Their notes were read; no claims about them gain Lean status from this gate.
- **Meaning of verification.** There is no lab JSON extraction, independent
  operational-correspondence checker, or new external source review. The
  full verifier checks proof artifacts and transitive axioms. Older modules
  retain their existing linter warnings, but no proof holes. No novelty,
  physical geometry, quantum-gravity, agency or evolutionary-selection claim.

## Synthesis against DIRECTION.md

The original conceptual question is still being addressed at its operational
boundary: individual realization does not imply joint construction under a
specified composition law, and observable variation differs from necessity
across all realizations. The negative tensor example identifies a genuine
reachability obstruction; the stuttering example identifies a sufficient
coordination resource. The view pair identifies information a local task does
not provide. None supplies a criterion of sustained generative organization.

The next conceptual step should test how a constructional-dependence relation
handles these composition/observation boundaries and excludes spectator
padding. Merely extending these finite lemmas or counting more probes would
not resolve that question. General masks and matched-size view witnesses are
specific formal extensions if they become load-bearing for that next question.

## File manifest and preservation

Created:

- `proofs/lean/CausalFabric/Wave8Formal.lean`
- `notes/computation_as_spacetime/wave8/W8-I_lean_wave7.md`

Updated within the task's explicit authorization:

- `proofs/lean/CausalFabric/Integration.lean` — import and anchors only, plus
  the through-Wave-8 heading.
- `proofs/lean/CausalFabric/README.md` — module/scope summary and fresh verifier
  projection; Wave-7 verification retained in the historical table.
- `proofs/lean/CausalFabric/CORRESPONDENCE.md` — current counts and explicit §13
  hypotheses, witness mapping, and gaps.

No prior-wave research note, existing mathematical module, verifier, manuscript,
or experimental artifact was modified. Other concurrent Wave-8 files are
outside this manifest. No commit or staging was performed; the staged-file
check was empty. The overall research program remains open.
