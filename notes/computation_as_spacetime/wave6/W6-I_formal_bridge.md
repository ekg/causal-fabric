# W6-I — Formal carrier bridges and a nonvacuous frontier

## Orientation before implementation

1. [DIRECTION.md](../../../DIRECTION.md) asks which organization is
   necessary to preserve operational distinctions across causal interfaces.
   This stage tests whether the finite Boolean resource bound and the order,
   configuration, and constraint representations describe the same system.
2. The specialization is a finite deterministic Boolean `LocalSystem` with
   supplied parents and a strict rank used for induction. General conflict,
   alternative alphabets, and observer-relative equivalence remain open.
   Parent closure and arbitrary-subset heredity are competing conditions,
   not interchangeable assumptions.
3. An advance is a satisfiable multi-bit frontier theorem and explicit
   preservation theorems between carriers. A boundary result is a proof that
   an intended carrier conversion cannot preserve its stated semantics.
   Passing compilation with unsatisfiable hypotheses would be failure.
4. Counts below will measure verification coverage only. The conceptual test
   is whether distinguishable output vectors require enough boundary events,
   and exactly which dependencies the conversions preserve or lose.
5. General sustained organization and representation invariance remain
   unresolved. The heredity obstruction already redirects the configuration
   objective toward rooted downset families rather than assuming that a
   hereditary family can encode nontrivial causal prerequisites.

## Scope conflict found during orientation

`Config.lean` defines `CausalFabric.Fabric` (there is no `Config.Fabric`
namespace) with heredity under **arbitrary** subsets. The requested family of
all parent-closed downsets cannot satisfy that field when any parent edge
exists: the full event set is closed, while the singleton of a non-source is
not. The existing `Fabric.forcing_eq_of_occurs` already exposes this boundary.
The implementation will preserve that carrier, prove the obstruction, use
`ConflictStructures.ConfStruct` for the faithful rooted downset family, and
explicitly identify information lost by its hereditary envelope. No existing
definition will be weakened to make the requested conversion appear valid.

The session exposes no `contact_supervisor` tool (tool discovery checked), so
this conflict is recorded here and in the result rather than silently resolved
by an incorrect proof claim. The explicit task authorization to edit the Lean
files and their documentation governs those edits despite the brief's general
new-note-only default.

## Results and verification

### Frontier statement and proof

For a finite graded deterministic Boolean `S`, let `A` be parent closed and
let `O` be any finite output set outside `A`. Let `x q` and `val q` be source
assignments and compatible valuations for `q : ι`, with `Fintype.card ι = 2^n`.
Require agreement on every source outside `A` and injectivity of
`q ↦ (fun o : O => val q o.val)`. Then
`LocalSystem.boundary_card_lower_multi` proves `n ≤ (S.boundary A).card`.

`boundary_assignment_injective` is the load-bearing intermediate statement:
equal boundary assignments imply equal outside outputs coordinatewise by
`boundary_separates`, hence equal scenarios. Counting Boolean boundary
assignments gives `2^n ≤ 2^|boundary A|`, and monotonicity of powers gives the
bound. Distinct output vectors are the operational distinctions; no output
bit is required to encode the whole scenario.

The old `boundary_card_lower` statement is retained unchanged as a singleton
corollary. `single_output_injective_bits_le_one` formally proves its old
injectivity premise implies `n ≤ 1`; the old multi-bit reading therefore fails.
This preserves the refuted interpretation as a correction, not as a theorem
claim. The downset hypothesis of the existing `boundary_separates` proof is
unused (its linter warning is retained); this stage keeps its API and scope.

### Kernel-checked four-scenario witness

`ResourceWitnesses.twoCopy` uses `Fin 4`: sources `0,1`, copy outputs `2,3`,
parents `∅, ∅, {0}, {1}`, rank `0,0,1,1`. `twoCopyCut = {0,1}` and
`twoCopyOutputs = {2,3}`. With scenarios `q : Fin 4`, `twoCopyVal q` uses
`q.val % 2 = 1` and `2 ≤ q.val` for the two bits, duplicated at the outputs:

| Scenario | Source vector | Output vector |
|---:|---|---|
| 0 | 00 | 00 |
| 1 | 10 | 10 |
| 2 | 01 | 01 |
| 3 | 11 | 11 |

`twoCopy_frontier_witness` bundles all hypotheses and concludes the exact
boundary `{0,1}`, cardinality 2, and the general theorem's bound at `n=2`.
There are no sources outside the cut in this example, so outside-source
agreement is vacuous; scenario existence and vector injectivity are not.
The structure proofs and finite checks use kernel reduction/ordinary proofs.

### Carrier mappings and the required correction

`Config.lean` declares `CausalFabric.Fabric`; Resources declares
`CausalFabric.LocalSystem`. There are no `Config` or `Resources` namespaces.
All general bridge declarations below are in `CausalFabric.LocalSystem`.

| Construction | Exact checked correspondence |
|---|---|
| `toObserverFabric` | Same events, `le = Ancestor` (`observer_le_eq_ancestor`); closure gives reflexivity/transitivity, rank gives antisymmetry |
| `downsetConfStruct` | All finite parent-closed configurations in the existing rooted `ConflictStructures.ConfStruct`; nonempty; forcing iff ancestry |
| `downSet_iff_observer_lower` | Parent closure iff downward closure for the derived observer order |
| `toConfigFabric` | Hereditary envelope, with nonempty/hereditary structure proofs; every subset is admitted and forcing iff equality |
| `closedConfigFabric` | Exactly the downsets, conditional on every event being a source |
| `exists_downset_configFabric_iff_all_sources` | The conditional case is necessary and sufficient; no faithful hereditary-downset carrier with an edge |
| `toConstraintFamily` | Scope `insert v (parents v)`; local relation permits all source values and enforces non-source rules; locality proved from scope agreement |
| `global_iff_ruleCompatible` | Global sections iff every non-source rule holds |
| `compatible_iff_global_and_sources` | Full compatibility iff global section plus the prescribed source values |
| `global_of_compatible`, `global_iff_exists_compatible` | Compatible valuations give sections; every section is compatible with some source assignment (itself) |
| `toCausalPresentation` | Same events/parents; `mem_backCone_ancestor` connects finite backward cones to ancestry |

`twoCopy_bridge_witness` checks a forward edge and no reverse edge, the closed
history `{0,2}`, non-heredity, all four global sections, and the parent interface.
`twoCopy_no_downset_configFabric` is the concrete no-go theorem. Thus item (2a)
cannot be met literally for general LocalSystems without changing an existing
carrier; the correct replacement is proved, rather than silently presenting
arbitrary-subset heredity as parent closure. Other bridge targets retain the
same event/value carrier and the claimed relations.

The imports are acyclic: Bridge imports Resources, Config, ConflictStructures,
Observers, Compatibility, SustainedGeometry; Integration imports Bridge and all
other modules. Integration adds 19 explicit axiom anchors for the new core.

### Verification evidence

At `2027-01-02T02:48:18Z`: **PASS**, exit 0; 20/20 modules compile, 1795 constants audited (1069 theorem constants), 826/826 public-theorem axiom probes. Zero forbidden/advisory token hits, compile errors, proof-hole warnings, missing imports, dependency cycles, or axiom violations. Allowed axioms: `propext`, `Classical.choice`, `Quot.sound`.

The JSON report is `/tmp/cf_verify_w6.json` and captured stdout/stderr is
`/tmp/cf_verify_w6.log`. All existing modules pass, with no missing imports.
`Bridge.lean` has no compiler warnings. Resources retains the original unused
`hA` warning; Observers retains unused-simp and deprecated-name/tactic warnings.
The verifier does not
record a complete warning count; no proof-hole warning or axiom violation
occurred. The verifier itself was read and left unchanged.

Commands run (repository root unless a working directory is specified):

```bash
mkdir -p /tmp/cf_w6_build/CausalFabric
# In proofs/lean_mathlib, individually for the listed modules:
# Config, ConflictStructures, Observers, Compatibility, SustainedGeometry, Resources
lake env lean --root=../lean -o /tmp/cf_w6_build/CausalFabric/Resources.olean ../lean/CausalFabric/Resources.lean
LEAN_PATH=/tmp/cf_w6_build lake env lean --root=../lean -o /tmp/cf_w6_build/CausalFabric/Bridge.olean ../lean/CausalFabric/Bridge.lean
# Back at repository root:
python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w6.json > /tmp/cf_verify_w6.log 2>&1
git diff --check
```

Targeted compilation initially caught witness typeclass unfolding/coercion
errors, which were fixed before the full verifier run. An initial edit command
used the wrong working directory and failed before writing; subsequent edits
used repository paths. These were implementation failures, not failed claims
about the frontier or carrier correspondence. No unfinished proof terms,
custom axioms, `native_decide`, or unsafe source declarations were introduced.

### Synthesis, limits, and next direction

The original conceptual question remains addressed in a declared specialization:
operational distinctions crossing a finite causal interface require enough
Boolean boundary events, and their order/constraint representations now share
checked carriers. The newly explicit hereditary obstruction changes the next
objective: use rooted/secured configurations when causal prerequisites must be
preserved, rather than trying to recover them from a hereditary envelope.

[O] No lab JSON extraction or general operational equivalence across arbitrary
realizations. [O] `TimePresentation` still requires a supplied poset; ancestry
here is derived from supplied parents/rank, not recovered from observations.
[O] No general compatible-valuation existence construction, beyond the concrete
witness and the equivalence of global sections with compatible assignments.
[O] No conflict-bearing/nondeterministic bridge, general alphabet capacity,
metric/dimension/physical lift, or proof of persistence, repair, reproduction,
and sustained generativity. The finite result should support those questions,
not replace them with theorem-count targets.

### Files changed

- `proofs/lean/CausalFabric/Resources.lean`
- `proofs/lean/CausalFabric/Bridge.lean` (new)
- `proofs/lean/CausalFabric/Integration.lean`
- `proofs/lean/CausalFabric/README.md`
- `proofs/lean/CausalFabric/CORRESPONDENCE.md`
- `notes/computation_as_spacetime/wave6/W6-I_formal_bridge.md` (this note)

No commit or staging was performed. Concurrent edits outside these paths were
observed and left untouched. The historical seven-module counts and the old
single-output limitation remain recorded explicitly in the updated documents.
