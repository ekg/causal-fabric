# CausalFabric — Wave-2 Lean integration and verification

*Scope: `proofs/lean/CausalFabric/` in the Computation-as-Spacetime program
(`notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md`).*

This directory integrates the Wave-2 Lean formal core for configuration
structures, compatibility obstructions, observers, resource bounds,
generativity, and time-as-presentation. It contains no new mathematical
claims: it is the aggregate import root, axiom gate, static scan, and
operational-correspondence record for the lane modules written in parallel.

Files owned by this integration task:

- `Integration.lean` — aggregate import root for every `CausalFabric` module
  present at verification time, plus an exhaustive environment axiom audit
  (`Lean.collectAxioms`, the implementation behind `#print axioms`) with
  explicit `#print axioms` anchors across the core lanes.
- `verify_causal_fabric_lean.py` — stdlib-only independent verifier (Python
  ≥3.9; tested on 3.12). Static scan, dependency-order compilation, audit
  driver, explicit `#print axioms` probe, JSON summary, non-zero exit on any
  failure. It never edits Lean sources and uses a throw-away build directory.
- `README.md` — this record, including the machine-readable snapshot below.

No file from another lane was edited; no commit was made; no files are
staged.

## Exact commands

All compile checks use the Mathlib-enabled Lake project
`proofs/lean_mathlib` (Lean/Lake `leanprover/lean4:v4.37.1`; Mathlib revision
`58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`). The plain `proofs/lean` project
has no Mathlib dependency, and the CausalFabric modules `import Mathlib`.

### Full self-contained verification (authoritative)

From the repository root:

```bash
python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out /tmp/cf_verify.json
```

The script discovers every `*.lean` under `proofs/lean/CausalFabric/`, strips
comments/strings, statically scans for forbidden tokens, topologically sorts
`import CausalFabric.*` edges, compiles each module and `Integration.lean` in
dependency order, runs the environment axiom audit over all built modules, and
runs a generated `#print axioms` probe for every public theorem. Exit code is
`0` iff every gate passes. Last run (2027-01-01T23:25:42Z): **exit 0, PASS**.

### Single-module compile (documented pattern)

From `proofs/lean_mathlib`:

```bash
lake env lean --root=../lean \
  -o /tmp/cf_build/CausalFabric/Config.olean \
  ../lean/CausalFabric/Config.lean
```

### Manual compile loop for all modules and Integration

```bash
cd proofs/lean_mathlib
rm -rf /tmp/cf_build && mkdir -p /tmp/cf_build/CausalFabric
export LEAN_PATH=/tmp/cf_build
for m in Compatibility Config Generativity Observers Resources TimePresentation; do
  lake env lean --root=../lean -o /tmp/cf_build/CausalFabric/$m.olean \
    ../lean/CausalFabric/$m.lean || exit 1
done
lake env lean --root=../lean -o /tmp/cf_build/CausalFabric/Integration.olean \
  ../lean/CausalFabric/Integration.lean
```

(`LEAN_PATH` must include the build directory so `Integration.lean` resolves
the six module oleans; `lake env` appends the project's Mathlib paths. The
verifier does this automatically.)

## Machine-readable snapshot

`verifier_schema = "causal-fabric-lean-verification-v1"`. Snapshot taken at
`2027-01-01T23:25:42Z` against the seven `.lean` files then present
(`Compatibility`, `Config`, `Generativity`, `Observers`, `Resources`,
`TimePresentation`, `Integration`). Re-run the verifier after concurrent lanes
add modules; `Integration.lean` must then import them (the verifier reports any
`missing_imports` and fails).

```json
{
  "schema": "causal-fabric-lean-verification-v1",
  "generated_utc": "2027-01-01T23:25:42Z",
  "scope": "proofs/lean/CausalFabric",
  "project": "proofs/lean_mathlib",
  "toolchain": "leanprover/lean4:v4.37.1",
  "modules": [
    "CausalFabric.Compatibility",
    "CausalFabric.Config",
    "CausalFabric.Generativity",
    "CausalFabric.Integration",
    "CausalFabric.Observers",
    "CausalFabric.Resources",
    "CausalFabric.TimePresentation"
  ],
  "static_scan": {
    "files_scanned": 7,
    "forbidden_hits": [],
    "advisory_hits": [],
    "status": "pass"
  },
  "compile": {
    "all_ok": true,
    "per_module": [
      {"module": "CausalFabric.Compatibility", "file": "proofs/lean/CausalFabric/Compatibility.lean", "returncode": 0, "status": "pass", "error_count": 0, "sorry_warning": false},
      {"module": "CausalFabric.Config", "file": "proofs/lean/CausalFabric/Config.lean", "returncode": 0, "status": "pass", "error_count": 0, "sorry_warning": false},
      {"module": "CausalFabric.Generativity", "file": "proofs/lean/CausalFabric/Generativity.lean", "returncode": 0, "status": "pass", "error_count": 0, "sorry_warning": false},
      {"module": "CausalFabric.Observers", "file": "proofs/lean/CausalFabric/Observers.lean", "returncode": 0, "status": "pass", "error_count": 0, "sorry_warning": false},
      {"module": "CausalFabric.Resources", "file": "proofs/lean/CausalFabric/Resources.lean", "returncode": 0, "status": "pass", "error_count": 0, "sorry_warning": false},
      {"module": "CausalFabric.TimePresentation", "file": "proofs/lean/CausalFabric/TimePresentation.lean", "returncode": 0, "status": "pass", "error_count": 0, "sorry_warning": false},
      {"module": "CausalFabric.Integration", "file": "proofs/lean/CausalFabric/Integration.lean", "returncode": 0, "status": "pass", "error_count": 0, "sorry_warning": false}
    ]
  },
  "integration": {
    "present": true,
    "file": "proofs/lean/CausalFabric/Integration.lean",
    "imports": [
      "CausalFabric.Compatibility",
      "CausalFabric.Config",
      "CausalFabric.Generativity",
      "CausalFabric.Observers",
      "CausalFabric.Resources",
      "CausalFabric.TimePresentation"
    ],
    "missing_imports": [],
    "returncode": 0,
    "audit_status": "pass",
    "status": "pass"
  },
  "axiom_audit": {
    "allowed": ["propext", "Classical.choice", "Quot.sound"],
    "status_line": "AXIOM_AUDIT_STATUS\tpass\tchecked=557\ttheorems=316\tviolations=0",
    "checked_constants": 557,
    "theorems": 316,
    "violation_count": 0,
    "status": "pass"
  },
  "print_axioms": {
    "requested": 218,
    "observed": 218,
    "missing": [],
    "violations": [],
    "returncode": 0,
    "status": "pass"
  },
  "failures": [],
  "passed": true
}
```

## What the gates check

1. **Static scan (source-level).** Nested Lean block comments `/- … -/`
   (including module docstrings) and line comments `--` are stripped, as are
   double-quoted string bodies. Executable source is scanned for word-boundary
   occurrences of `sorry`, `admit`, `native_decide`, `unsafe`, and `axiom`
   (custom axiom declarations). Advisory tokens `implemented_by`, `extern`,
   `skipKernelTC` are reported separately; none occur. Result: 7 files
   scanned, 0 forbidden hits, 0 advisory hits.
2. **Compilation.** Each module is compiled in dependency order with
   `lake env lean --root=../lean -o …` from `proofs/lean_mathlib`, capturing
   rc, errors, and any Lean `'sorry'` warning. Result: all 7 modules rc 0,
   0 errors, 0 sorry warnings. (During concurrent lane writing, intermediate
   versions of `Resources.lean` were observed with unfinished proofs; the
   final snapshot above is after the lane's completion at verification time.)
3. **Exhaustive axiom audit.** A generated driver imports every built module
   and iterates every constant whose declaring module starts with
   `CausalFabric.`. For each constant it records kind and transitive axiom
   dependencies via `Lean.collectAxioms`; any axiom outside
   `{propext, Classical.choice, Quot.sound}`, any in-module `axiom`
   declaration, or any non-generated `unsafe` constant is a violation.
   Compiler-generated `._impl`/`._boxed`/`._closed_` codegen artifacts are
   excluded from the `unsafe` violation check (source `unsafe` is already
   caught statically). Result: 557 constants checked (316 theorems), 0
   violations; the driver's `checked` count matches the parsed row count.
   `Integration.lean` runs the same audit and reports `pass`.
4. **Explicit `#print axioms` probe.** Every public theorem discovered in the
   audit (218 names; private/compiler names containing `_proof_`, `_private`,
   `.match_`, `._hyg`, `._boxed`, `_closed_`, `._elab` excluded) is emitted
   as `#print axioms Name` in a temporary probe. Multi-line axiom brackets are
   parsed. Result: 218 requested, 218 observed, 0 missing, 0 violations;
   every theorem depends only on the standard axioms (many on none).

## Module ↔ Wave-2 lab operational correspondence

The laboratory under `experiments/computation_as_spacetime/wave2/` provides
the operational side of the correspondence; the Lean modules formalize the
load-bearing finite facts and boundaries. Paths below are relative to the
repository root. This map is descriptive, not a claim that every lab test is
mechanically proved in Lean.

| Lean module (`proofs/lean/CausalFabric/`) | Formal content | Lab / Wave-2 artifacts |
|---|---|---|
| `Config.lean` | Hereditary configuration families, derived forcing preorder and quotient, ternary conflict with empty binary conflict, supplied disjunctive annotation (not a derived local order) vs discrete global forcing | `experiments/computation_as_spacetime/wave2/L4_compatibility/` (`experiment.py`, `independent_check.py`, `results.json`), `lab_core.py`, `test_lab_core.py`; `notes/computation_as_spacetime/wave2/T10_composition_first_axioms.md`, `ALT_FRAMEWORK_B.md` |
| `Compatibility.lean` | Finite constraint families and global sections; pairwise consistency; parity-triangle pairwise-consistent obstruction with no global section; two-bag tree/path gluing; automatic gluing of local sections | `experiments/computation_as_spacetime/wave2/L4_compatibility/`; `L8_independent_oracle/` (`core.py`, `run_all.py`, `results.json`); `ALT_FRAMEWORK_B.md` (empty-global-section presheaf/process boundary) |
| `Observers.lean` | Observer substructure, causal past vs accessed past, causal horizon locality, record-extension indistinguishability, finite record capacity/pigeonhole, chain/fork local-record equivalence with global non-isomorphism | `experiments/computation_as_spacetime/wave2/L6_observer/` (`l6_observer_views.py`, `results.json`), `L5_blinded/observer.py`; `notes/computation_as_spacetime/wave2/T1_generativity_predicate.md` (observer-relative reads) |
| `Resources.lean` | Local finite systems, source cones/ancestry, influence implication, essential variables, cone cardinality `≤ b^d`, separated-frontier boundary lower bound; the parity-tree, star, and serialized-equality witnesses are external T2/T6/L1 lab witnesses, not Lean declarations | `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/` (`fabrics/{rule90,rule110,life,block_cnot,radius4_1d_template}.json`, `run_experiment.py`, `results.json`), `L5_blinded/generator.py` + `evaluator.py` (effective arity = essential variables), `L8_independent_oracle/`; `notes/computation_as_spacetime/wave2/T2_resource_forcing_geometry.md` |
| `Generativity.lean` | Finite-capacity deterministic systems: repeat bound, eventual periodicity, non-injectivity/no infinite novelty; reflective finite-stage chain with fresh element; unbounded cardinality; finite-capacity obstruction; transient/period-2, duplication and `Nat.succ` witnesses | `experiments/computation_as_spacetime/wave2/L3_objects_gliders/` (`l3_objects_gliders.py`, `README.md`, `results.json`), `L5_blinded` controls (period-2, pure duplication, noise), `L5_blinded/generator.py`; `notes/computation_as_spacetime/wave2/T1_generativity_predicate.md`, `T7_infinite_locally_finite.md` |
| `TimePresentation.lean` | Linear extensions of a partial order; causal order = intersection of all total presentations; incomparable pairs orderable both ways; presentation gauge; retiming invariance under strictly increasing reparameterization; diamond rank uniqueness/cover-preserving slicing; two-element antichain witness | `experiments/computation_as_spacetime/wave2/L2_foliations/` (`l2_foliations.py`, `results.json`), `L5_blinded` arrow-identifiability target and `observer.py`; `L7_visualizations/generate_visualizations.py`; `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md` (foliations/linearizations) |
| `Integration.lean` | Aggregate import root, standard-axiom declaration, exhaustive environment audit, explicit `#print axioms` anchors | `experiments/computation_as_spacetime/wave2/README.md`, `L8_independent_oracle/run_all.py`, `test_lab_core.py`; `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md` (Lean formalization workstream) |

Additional Wave-2 lab entry points linked by the same operational picture:
`L1_ca_spacetime/README.md`, `L2_foliations/README.md`,
`L3_objects_gliders/README.md`, `L4_compatibility/README.md`,
`L5_blinded/PREREGISTRATION.md` + `REPORT.md`,
`L7_visualizations/test_visualizations.py`, and the wave-2 theory notes
`T1_generativity_predicate.md`, `T2_resource_forcing_geometry.md`,
`T7_infinite_locally_finite.md`, `T10_composition_first_axioms.md`,
`ALT_FRAMEWORK_B.md`.

## Scope, assumptions, and residual risks

- **No global clock, metric, lattice, or foliation is assumed by the Lean
  modules.** `Resources.lean` assumes only a finite graded local interface;
  `TimePresentation.lean` treats total orders/clocks as presentations and
  proves retiming invariance; `Observers.lean` takes a finite partial order as
  its sole fabric primitive; `Config.lean` and `Compatibility.lean` use
  finite event tokens/constraint families with explicitly supplied local
  scopes. Any physical/relativistic reading requires additional axioms and is
  outside these files.
- **Snapshot under concurrency.** Lane modules were written in parallel and
  `Resources.lean` was edited during the verification window. The JSON snapshot
  and PASS verdict apply to the file set at 2027-01-01T23:25:42Z. New modules
  or edits after that time require re-running the verifier and adding import
  lines to `Integration.lean` (the verifier fails on `missing_imports`).
- **Static scan limits.** The scanner strips Lean comments and
  double-quoted strings and uses word-boundary token matching. It does not
  attempt full Lean parsing or macro expansion; the kernel-checked axiom audit
  and `#print axioms` probe cover generated/macro-produced dependencies.
- **Generated internals.** The audit covers every constant in `CausalFabric.*`
  modules, including compiler-generated helpers. `._impl`/`._boxed`/
  `._closed_` codegen artifacts are excluded only from the `unsafe` byte-level
  flag; they remain in the axiom audit. Explicit source `unsafe` is caught by
  the static scan.
- **Independent verification.** Run the Python verifier above from a clean
  checkout of this directory; it writes no repository artifacts except an
  optional `--json-out` file and removes its temporary build directory.

## Wave-3 verification snapshot (2027-01-02T01:01:43Z)

The Wave-2 snapshot above is retained as history. Re-running
`python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_wave3_snapshot.json`
after adding `InfluenceConfig.lean`, `TimeAlgebra.lean`,
`ObstructionBoundary.lean` and updating `Integration.lean` gives exit 0 PASS:

- modules (10): `CausalFabric.Compatibility`, `Config`, `Generativity`,
  `InfluenceConfig`, `Observers`, `ObstructionBoundary`, `Resources`,
  `TimeAlgebra`, `TimePresentation`, `Integration`;
- static scan: pass (no forbidden executable tokens); compile: 10/10 pass;
- axiom audit: 860 constants checked, 501 theorems, 0 violations; allowed
  `{propext, Classical.choice, Quot.sound}`;
- explicit `#print axioms` probe: 358 requested / 358 observed / 0 missing /
  0 violations.

Wave-3 Lean scope notes: `GenerativityBounds.lean` and
`ConflictStructures.lean` were planned but are **absent**; no theorem about
T1's asymptotic oracle boundary or T3's full conflict order/prime multiplicity
is formalized in Lean. `InfluenceConfig` formalizes the finite grounded
production/intervention implication; `TimeAlgebra` formalizes finite linear
thought experiments and the Rule-90 cancellation witness; `ObstructionBoundary`
formalizes finite S2/odd-cycle obstructions and a cofinal `WithTop ℕ` boundary.
No physical/quantum-gravity claim follows.

## Wave-4 verification snapshot (2027-01-02T01:31:47Z)

Re-running
`python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_w4_final.json`
after repairing `FactorizationInvariants.lean` and updating `Integration.lean`
to import every existing module gives exit 0 PASS (JSON SHA-256
`031494941563b9e052a568f7b4c9d52f39bf3ad0781a0bb187ac31db9e1b8c9e`).

- modules (17): `CausalFabric.Compatibility`, `CausalFabric.Config`,
  `CausalFabric.ConflictStructures`, `CausalFabric.DynamicObstruction`,
  `CausalFabric.FactorizationInvariants`, `CausalFabric.Generativity`,
  `CausalFabric.GenerativityBounds`, `CausalFabric.InfluenceConfig`,
  `CausalFabric.Integration`, `CausalFabric.Observers`,
  `CausalFabric.ObstructionBoundary`, `CausalFabric.QuantumObserverBoundary`,
  `CausalFabric.RepairBounds`, `CausalFabric.Resources`,
  `CausalFabric.SustainedGeometry`, `CausalFabric.TimeAlgebra`,
  `CausalFabric.TimePresentation`;
- static scan: 17 files, 0 forbidden hits, 0 advisory hits; compile: 17/17
  return code 0, 0 errors, 0 `sorry` warnings; topology pass;
- `Integration.lean` imports all 16 non-integration modules,
  `missing_imports = []`, integration audit `pass`;
- axiom audit: `AXIOM_AUDIT_STATUS	pass	checked=1425	theorems=819	violations=0`;
  allowed axioms `{propext, Classical.choice, Quot.sound}`;
- explicit `#print axioms` probe: 625 requested / 625 observed / 0 missing /
  0 violations.

Wave-4 Lean scope notes: `FactorizationInvariants.lean` now compiles with no
`sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`. All original theorem
statements are retained (none removed or weakened); the compile repair changed
the `cardSet` helper to `Fintype.card` on the subtype and added helper lemmas
`par_not`, `boxCoverNumber_spec` and `boxCoverNumber_le_of_cover`. The finite
parity interface core (`gluingOrder_evenRel`, `boxCoverNumber_evenRel =
2 ^ (|σ| - 1)`, `interfaceOrd_eq`, `interfaceBeta_eq`), absolute collapse
(`absolute_invariant_collapses`), explicit nonvacuity witness
(`interface_2_2_nonvacuous`), lossless-join support-overlap characterization
(`lossless_iff_support_overlap`), and E5 corner/marginal blindness
(`corner_marginals_blind`, `no_marginals_only_invariant_detects_losslessness`,
`corner_support_witness`) are present and axiom-audited. No asymptotic or
infinite minimal-resource lossless-premium theorem is claimed here. Earlier
Wave-3 modules (`GenerativityBounds`, `ConflictStructures`) are now present and
verified; `DynamicObstruction`, `QuantumObserverBoundary`, `RepairBounds` and
`SustainedGeometry` are likewise imported and verified. No physical or
quantum-gravity claim follows.

## Wave-5 verification snapshot (2027-01-02T01:56:32Z)

Re-running `python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_w5_fix.json` after adding `GenerativitySemantics.lean` and `OperationalFactorization.lean` and updating `Integration.lean` gives exit 0 PASS on 19 modules (`Compatibility`, `Config`, `ConflictStructures`, `DynamicObstruction`, `FactorizationInvariants`, `OperationalFactorization`, `Generativity`, `GenerativitySemantics`, `GenerativityBounds`, `InfluenceConfig`, `Observers`, `ObstructionBoundary`, `QuantumObserverBoundary`, `RepairBounds`, `Resources`, `SustainedGeometry`, `TimeAlgebra`, `TimePresentation`, `Integration`): 1725 constants checked, 1012 theorems, 0 axiom violations, and 781/781 explicit `#print axioms` probes. This verifies the committed modules only; Wave-5 lanes R11, R14, ALT-E, and the unresolved-source update remained incomplete/absent.
