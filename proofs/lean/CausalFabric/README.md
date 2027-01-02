# CausalFabric — Lean core through Wave 10

This directory contains **24 verified modules**, including the aggregate
`Integration.lean`. It specializes the question in [DIRECTION.md](../../../DIRECTION.md)
to explicit causal, configuration, constraint, observer, and resource models,
chiefly finite with declared infinite boundary cases. Theorems and audit counts are evidence about those stated models;
they are not by themselves a theory of sustained generative organization.

At `2027-01-02T11:30:11Z`: **PASS**, exit 0; 24/24 modules compile, 2237 constants audited (1311 theorem constants), 1036/1036 public-theorem axiom probes. Zero forbidden/advisory token hits, compile errors, proof-hole warnings, missing imports, dependency cycles, or axiom violations. Allowed axioms: `propext`, `Classical.choice`, `Quot.sound`.

*Provenance note (post-audit, E4/G2):* the recorded
`experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json`
snapshot embeds absolute paths from the original isolated lane worktree in its
recorded compile commands/warnings; this is generation provenance only and the
snapshot is preserved unchanged (timestamp/build-path-volatile). Rerun from the
integrated checkout with the repository-relative commands below. A post-audit
full-verifier run in the integrated main checkout passed with the same counts
(24/24 modules, 2237 audited constants, 1311 theorem constants, 1036/1036
probes, 0 violations, allowed axioms only `propext`/`Classical.choice`/`Quot.sound`),
resolving the earlier verification gap G2.

## Verify the complete current source set

From the repository root:

```bash
mkdir -p proofs/lean_mathlib/.lake/tmp experiments/computation_as_spacetime/wave10/W10_I_lean
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json
```

Use the Mathlib-enabled `proofs/lean_mathlib` project, toolchain
`leanprover/lean4:v4.37.1`, pinned Mathlib revision
`58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`. The plain `proofs/lean` project has
no Mathlib dependency. The stdlib Python verifier discovers all modules,
checks imports/cycles, compiles in dependency order into a temporary directory,
runs both integration and independent environment axiom audits, and probes
all discovered public theorems with `#print axioms`. It does not edit Lean
sources or run/extract laboratory JSON. Exit code 0 requires every gate to pass.

For a targeted check of the new module (which imports only Mathlib):

```bash
cd proofs/lean_mathlib
lake env lean --root=../lean ../lean/CausalFabric/Wave10Formal.lean
```

The full verifier handles dependency builds automatically. Do not reuse the
old seven-module compile loop: it misses later modules and their imports.

## Wave-10: semantic construction ceilings and deletion feasibility

`Wave10Formal.lean` formalizes two W9 cores:

- **W9-A, semantic composition.** A finite-resource implementation relation
  explicitly supplies monotonicity, identity, substitution and parallel pairing.
  Joint construction that dominates both inputs is equivalent to their pair.
  Every nonempty finite primitive set has an implementable ceiling; a staged
  construction stays below it when its base and every successor are realizable
  from the declared resources. Finite capability models witness dominance
  jointness, non-separable jointness without dominance, genuine initial
  expansion, and failure when the base condition is omitted.
- **W9-J, repair and prerequisite representation.** A deletion-robust downset
  contains only primitive elements. Thus a robust feasible set containing a
  nonprimitive element has no binary-relation downset representation, including
  no poset representation. The exact full antimatroids W3 and W4 show both
  directions of the boundary: W3 has a robust dependent element and discrete
  forcing; W4 is non-poset but has no robust nonprimitive set.

The capability witnesses are explicitly supplied finite set models, not the
Boolean clone census. A semantic ceiling does not imply finite closure or
finite height. Deletion robustness means the damaged support remains feasible;
it supplies no reconstruction algorithm, time bound, or repair history. No
multiset normal-form theorem, general antimatroid representation equivalence,
anti-spectator result, or sustained-generativity claim is included. See
[CORRESPONDENCE.md §15](CORRESPONDENCE.md#15-wave-10-finite-core-of-wave-9-construction-and-repair)
and [W10-I_lean_wave9.md](../../../notes/computation_as_spacetime/wave10/W10-I_lean_wave9.md).

## Wave-9: intervention dependence and monotone production

`Wave9Formal.lean` formalizes W8-A and W8-K cores on two explicit carriers:

- **W8-A, repair dependence.** A deterministic repair receives only surviving
  block values and erasure positions. Coordinate-injective valid words have
  no repair-dependence edges when every allowed damage set leaves another
  agreeing coordinate; in particular, single erasures on at least three blocks
  give no edges. The exact binary three-replica witness restores every erasure
  of at most two blocks, yet its dependence relation changes from empty under
  single erasures to every off-diagonal pair under double erasures. The damage
  cardinality bounds and nonvacuity are checked inside Lean.
- **W8-K, production closure.** Finite derivation trees give exactly the
  intersection of closed supersets. Closure is extensive, monotone and
  idempotent. Closed organizations cannot strictly expand. Source-free
  production closes any nonempty self-producing seed to an organization;
  finite type universes reach closure within `|X|` parallel rounds. Nonempty
  self-production forces a nonempty closed dependency walk in a finite
  universe, with an explicit cycle that is insufficient for organization.
  Adding self-loops preserves all closure observations but can create an
  organization. A two-type seed expands once and reaches an absorbing
  organization.

These boundaries concern supplied interventions and non-consuming rules.
They do not solve the anti-spectator or semantic joint-construction problem.
The repair witness uses exact restoration (the injective-observation case);
no parity-code classification, task-implementation theorem, asynchronous
fairness theorem, or infinite acyclic CPF example is included. There is no
automatic conversion to lab JSON or existing event/Boolean carriers. See
[CORRESPONDENCE.md §14](CORRESPONDENCE.md#14-wave-9-finite-core-of-wave-8-repair-and-production)
and [W9-I_lean_wave8.md](../../../notes/computation_as_spacetime/wave9/W9-I_lean_wave8.md).

## Wave-8: strict composition and observation fibers

`Wave8Formal.lean` formalizes two W7 cores:

- **W7-D, synchronous composition.** Strict two-component realizations with
  full masks and constant outputs retain distinct nonempty covering supports,
  containment closure, a functional chart, refinement, and exact projections.
  Coverage plus exactness implies every residual is reachable. The two-state
  collapse system has an explicit strict lossless realization, but its
  unpruned synchronous square has only diagonal reachable residuals and no
  strict realization. Exact synchronization of the chosen local-state
  machines preserves strictness and losslessness of their product. Implemented
  identity actions suffice; a two-state stuttering example realizes all four
  product residuals. Product cardinalities and peak/total profile inequalities
  are proved, without an optimization or unconditional tensor claim.
- **W7-B, observation fibers.** Recoverability is equivalent to factorization
  through the observation map on a nonempty task/budget fiber. Forcing further
  requires the factor to be constant across its observed profiles. Arbitrary
  value-selection predicates force any attained value. An indistinguishable
  pair obstructs forcing for observation-closed tasks in a budget admitting
  both members. Explicit C3/C6 neighbor tables have equal deduplicated
  recursive views at every depth but different vertex counts; a Boolean
  example is recoverable without being forced.

The tensor theorem is restricted to full masks/constant outputs; no bridge to
the older `DetMaskSpec` carrier or lab JSON is asserted. The cycle witness is
not matched in vertex count, and the recursive views retain backtracking
walks. General task-language classification, geometry, W7-A/G/F and organized
generativity are not formalized by this addition. See
[CORRESPONDENCE.md §13](CORRESPONDENCE.md#13-wave-8-finite-core-of-wave-7-composition-and-observation)
and [W8-I_lean_wave7.md](../../../notes/computation_as_spacetime/wave8/W8-I_lean_wave7.md).

## Wave-7: finite core of Wave-6 fibre invariance and cofinality

`Wave7Formal.lean` formalizes two W7-I targets, W6-E and W6-B:

- **Anchored configuration fibres.** For a finite rooted configuration map
  with configuration injectivity, restriction closure, and unique anchored
  one-event lifting, the actual restriction map is bijective along admitted
  finite extension paths. Configuration fibre cardinalities agree. The W6-E
  three-event witness has configuration fibres `1,2,2` and event fibres `2,1`;
  restricting to the empty anchor is not injective.
- **Restriction is a substantive hypothesis.** A four-event rooted witness
  has configuration injectivity, coverage, and unique anchored event lifting,
  yet configuration fibres of sizes `1,2`. Its missing source prefix explains
  why the labelled-poset proof cannot transfer to rooted sets alone.
- **Finite cofinal witnesses and positive data.** A finite directed covering
  family of histories contains the top, so cannot consist entirely of proper
  histories. Every finite positive datum on `ℕ` has rooted completions on that
  same infinite carrier with opposite cofinal-accumulation truth values:
  `P(ℕ)` versus `P(K) ∪ {ℕ}`, where `K` is the union of observed histories.

These results have explicit Lean witnesses. They do not prove the labelled
poset-prefix/path bridge, minimum-base uniqueness, topological closedness of
completions, the countable positive cofinality criteria, or organized
generativity. The negative completion has finitely many configurations on an
infinite event carrier. See [CORRESPONDENCE.md §12](CORRESPONDENCE.md#12-wave-7-finite-core-of-wave-6-fibre-invariance-and-cofinality)
and [W7-I_lean_wave6.md](../../../notes/computation_as_spacetime/wave7/W7-I_lean_wave6.md)
for exact hypotheses and gaps.

## Multi-output frontier and concrete nonvacuity

`LocalSystem.boundary_card_lower_multi` proves `n ≤ |boundary A|` for `2^n`
compatible scenarios that agree on sources outside a parent-closed finite `A`
and have pairwise-distinct Boolean **vectors** on a finite output set `O`
outside `A`. `boundary_assignment_injective` first proves that the boundary
vectors distinguish those scenarios, using `boundary_separates` at each output.
The bound follows because the boundary admits `2^|boundary A|` assignments.

`ResourceWitnesses.twoCopy_frontier_witness` checks every hypothesis at
`n = 2`: `Fin 4` events, sources `0,1`, rank-one outputs `2,3` copying them,
`A = {0,1}`, `O = {2,3}`, four scenarios, and boundary exactly `{0,1}`.
The theorem applies the general bound and proves equality in its capacity.

**Historical correction:** `boundary_card_lower` distinguished scenarios at
one Boolean output. Its injectivity hypothesis forces `n ≤ 1`, now proved as
`single_output_injective_bits_le_one`. It remains a valid single-output
corollary, but its old multi-bit interpretation was vacuous for `n > 1`.
The parity-tree, star, and serialized-equality examples previously mentioned
for Resources remain external; the new two-copy system is an actual Lean witness.

## What Bridge connects

All conversions start from `CausalFabric.LocalSystem` (defined in Resources).

- `toObserverFabric` keeps the events and takes `le` to be reflexive-transitive
  parent ancestry. Strict rank proves antisymmetry; `observer_le_eq_ancestor`
  identifies the resulting relation.
- `downsetConfStruct` is the finite rooted family of all parent-closed downsets.
  Its forcing relation is exactly ancestry; parent closure is equivalent to
  downward closure for the observer order.
- `toConstraintFamily` uses scope `insert v (parents v)`. Non-sources must
  obey their local rule; sources are unrestricted. Global sections are exactly
  rule-compatible valuations, and full `Compatible x val` additionally fixes
  the source values. `global_of_compatible` transfers compatible valuations.
- `toCausalPresentation` keeps exactly the same events and parents while
  forgetting rules/rank. Its finite backward-cone membership implies ancestry.
- `toConfigFabric` is the hereditary envelope of the downsets. It admits every
  subset and loses nontrivial causal forcing. `closedConfigFabric` keeps
  precisely the downsets when every event is a source.

**The requested unconditional hereditary-downset conversion is impossible.**
`Config.lean` defines `CausalFabric.Fabric` with closure under arbitrary subsets.
A non-source's singleton is a subset of the full closed event set but is not
closed. `exists_downset_configFabric_iff_all_sources` proves the exact boundary;
`twoCopy_no_downset_configFabric` checks it on the nontrivial witness. No existing
carrier was weakened. `twoCopy_bridge_witness` checks ancestry, a closed history,
non-heredity, four global sections, and shared parents on the same system.

## Complete module inventory

| Module | Formal content |
|---|---|
| [Bridge.lean](Bridge.lean) | LocalSystem conversions; ancestry/sections/parents preserved; exact heredity obstruction |
| [Compatibility.lean](Compatibility.lean) | Local constraints, global sections, two-bag gluing, parity obstruction |
| [Config.lean](Config.lean) | Hereditary configuration families, forcing quotient, ternary conflict, supplied disjunctive annotation |
| [ConflictStructures.lean](ConflictStructures.lean) | Rooted vs hereditary families, derived local forcing, conflict proxies, no-prime-model witness |
| [DynamicObstruction.lean](DynamicObstruction.lean) | Branching, deadlock, non-gluing, repair obstructions, maximal histories |
| [FactorizationInvariants.lean](FactorizationInvariants.lean) | Parity interfaces, box covers, support-overlap losslessness, marginal blindness |
| [Generativity.lean](Generativity.lean) | Finite-state periodicity, designated reflective chains, cardinality boundaries |
| [GenerativityBounds.lean](GenerativityBounds.lean) | Interface/horizon bounds, finite conflict branches, towers, repair records |
| [GenerativitySemantics.lean](GenerativitySemantics.lean) | Progressive finite/infinite paths, existential vs conflict-robust semantics |
| [InfluenceConfig.lean](InfluenceConfig.lean) | Configuration-local intervention/influence and ancestry; disjunctive/indefinite witnesses |
| [Integration.lean](Integration.lean) | All-module imports, exhaustive axiom audit, explicit theorem anchors |
| [Observers.lean](Observers.lean) | Finite partial-order views, access/causal horizons, record capacity, underdetermination |
| [ObstructionBoundary.lean](ObstructionBoundary.lean) | Finite S2/parity obstructions, finite compactness, infinite-domain boundary |
| [OperationalFactorization.lean](OperationalFactorization.lean) | Deterministic transition/mask witness; chart and unstratified join losses |
| [QuantumObserverBoundary.lean](QuantumObserverBoundary.lean) | Supplied finite operator layer: diagonal retraction, coherence loss, basis/product boundaries |
| [RepairBounds.lean](RepairBounds.lean) | Exact restoration and record capacity; repair/generativity separation |
| [Resources.lean](Resources.lean) | Graded Boolean local systems, influence, cone bounds, multi-output frontier, two-copy witness |
| [SustainedGeometry.lean](SustainedGeometry.lean) | Finite cone-depth capacity, binary-tree equality, fan-in counterexample |
| [TimeAlgebra.lean](TimeAlgebra.lean) | Order presentations, additive support, Rule-90 cancellation, abstract frontier bit capacity |
| [TimePresentation.lean](TimePresentation.lean) | Linear extensions and retiming of a supplied poset; diamond/antichain witnesses |
| [Wave7Formal.lean](Wave7Formal.lean) | Anchored restriction bijections and prefix boundary; finite cofinal witness and positive-data obstructions |
| [Wave8Formal.lean](Wave8Formal.lean) | Strict full-mask tensor obstruction and synchronized products; observation factorization, selection boundary, all-depth C3/C6 views |
| [Wave9Formal.lean](Wave9Formal.lean) | Single/double-erasure repair boundary; production closure, finite saturation/cycles, renewal non-identifiability and absorption |
| [Wave10Formal.lean](Wave10Formal.lean) | Finite-resource join/ceiling and base-condition boundary; deletion-feasible downsets and exact W3/W4 antimatroids |

Detailed definitions, assumptions, witness mappings, and the inherited external
lab index are in [CORRESPONDENCE.md](CORRESPONDENCE.md). The Wave-6 research
record is [W6-I_formal_bridge.md](../../../notes/computation_as_spacetime/wave6/W6-I_formal_bridge.md);
the Wave-7 record is [W7-I_lean_wave6.md](../../../notes/computation_as_spacetime/wave7/W7-I_lean_wave6.md).

## Current machine-readable summary

This is a compact projection of
`experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json`, not a replacement for
rerunning the verifier after source changes. The theorem-constant count includes
generated/private helpers; the public probe count is a distinct measure.

```json
{
  "schema": "causal-fabric-lean-verification-v1",
  "generated_utc": "2027-01-02T11:30:11Z",
  "module_count": 24,
  "modules": [
    "CausalFabric.Bridge",
    "CausalFabric.Compatibility",
    "CausalFabric.Config",
    "CausalFabric.ConflictStructures",
    "CausalFabric.DynamicObstruction",
    "CausalFabric.FactorizationInvariants",
    "CausalFabric.Generativity",
    "CausalFabric.GenerativityBounds",
    "CausalFabric.GenerativitySemantics",
    "CausalFabric.InfluenceConfig",
    "CausalFabric.Integration",
    "CausalFabric.Observers",
    "CausalFabric.ObstructionBoundary",
    "CausalFabric.OperationalFactorization",
    "CausalFabric.QuantumObserverBoundary",
    "CausalFabric.RepairBounds",
    "CausalFabric.Resources",
    "CausalFabric.SustainedGeometry",
    "CausalFabric.TimeAlgebra",
    "CausalFabric.TimePresentation",
    "CausalFabric.Wave10Formal",
    "CausalFabric.Wave7Formal",
    "CausalFabric.Wave8Formal",
    "CausalFabric.Wave9Formal"
  ],
  "static_scan": {
    "files_scanned": 24,
    "forbidden_hits": [],
    "advisory_hits": [],
    "status": "pass"
  },
  "compile": {
    "all_ok": true,
    "modules_passed": 24,
    "error_count": 0,
    "sorry_warnings": 0
  },
  "topology": {
    "status": "pass",
    "problems": []
  },
  "integration": {
    "status": "pass",
    "import_count": 23,
    "missing_imports": []
  },
  "axiom_audit": {
    "checked_constants": 2237,
    "theorems": 1311,
    "violation_count": 0,
    "allowed": [
      "propext",
      "Classical.choice",
      "Quot.sound"
    ],
    "status": "pass"
  },
  "print_axioms": {
    "requested": 1036,
    "observed": 1036,
    "missing": [],
    "violations": [],
    "status": "pass"
  },
  "passed": true,
  "failures": []
}
```

## Limits and warnings

The LocalSystem bridge assumes finite Boolean events, deterministic local rules,
parents, and a strict rank. Rank is an induction certificate, not a supplied
global clock; the bridge derives no metric, dimension, physics, or general
sustained-organization theorem. `TimePresentation` continues to start from a
**supplied partial order**. Observer readout locality is enforced by its
signature. No lab JSON extraction or automatic lab-to-Lean correspondence
exists; the full gate checks proof artifacts, not external experimental claims.

`Bridge.lean`, `Wave7Formal.lean`, `Wave8Formal.lean`, `Wave9Formal.lean`, and `Wave10Formal.lean` compile without warnings. Existing modules still emit linter
warnings (unused variables/simp arguments and deprecated tactics/names);
`Resources.boundary_separates`
retains its pre-existing unused `hA` warning. There are no proof-hole warnings.
The verifier retains output tails, not a complete warning count. Static scanning
is lexical; the environment audit and explicit axiom probes check transitive
axiom dependencies, allowing only `propext`, `Classical.choice`, `Quot.sound`.
Compiler-generated code helpers are exempt from the audit's unsafe-flag check,
but remain axiom-audited; executable source `unsafe` is forbidden.

## Historical verification records

These counts are retained as history and do not describe current coverage.

| Snapshot (UTC) | Modules | Constants | Theorem constants | Public probes | Result |
|---|---:|---:|---:|---:|---|
| Wave 2, 2027-01-01T23:25:42Z | 7 | 557 | 316 | 218/218 | PASS |
| Wave 3, 2027-01-02T01:01:43Z | 10 | 860 | 501 | 358/358 | PASS |
| Wave 4, 2027-01-02T01:31:47Z | 17 | 1425 | 819 | 625/625 | PASS |
| Wave 5, 2027-01-02T01:56:32Z | 19 | 1725 | 1012 | 781/781 | PASS |
| Wave 6, 2027-01-02T02:48:18Z | 20 | 1795 | 1069 | 826/826 | PASS |
| Wave 7, 2027-01-02T04:46:20Z | 21 | 1871 | 1116 | 861/861 | PASS |
| Wave 8, 2027-01-02T06:14:44Z | 22 | 2027 | 1189 | 932/932 | PASS |
| Wave 9, 2027-01-02T07:36:13Z | 23 | 2146 | 1251 | 984/984 | PASS |

Wave 4 repaired `FactorizationInvariants` without weakening theorem statements;
its historical JSON SHA-256 was
`031494941563b9e052a568f7b4c9d52f39bf3ad0781a0bb187ac31db9e1b8c9e`.
Wave 5 added `GenerativitySemantics` and `OperationalFactorization`. Wave 6
added the carrier bridge and corrected the frontier's old vacuity limitation.
Wave 7 added `Wave7Formal`; Wave 8 added `Wave8Formal`; Wave 9 adds
`Wave9Formal`. Prior mathematical modules and the verifier are unchanged by
Wave 9; only the aggregate imports/anchors and these documentation files change.

Wave 10 adds `Wave10Formal` and its integration anchors. Its verification
adds 91 audited constants, 60 theorem constants and 52 public probes over
the Wave-9 snapshot. Earlier mathematical modules and the verifier are
unchanged; these counts measure artifact coverage, not conceptual progress.
