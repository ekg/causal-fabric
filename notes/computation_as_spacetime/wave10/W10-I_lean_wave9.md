# W10-I — Lean core of W9 semantic ceilings and repairable feasibility

## Orientation record

1. **Question.** Following [DIRECTION.md](../../../DIRECTION.md), which
   requirements on construction and repair constrain sustained organization,
   and which apparent dependencies come from the chosen representation?
2. **Alternatives and assumptions.** Compare W9-A's finite-resource semantic
   implementation relation with W9-J's finite feasible-support families.
   Substitution and parallel composition are explicit assumptions in the
   former; accessibility, union closure and deletion feasibility in the latter.
   Neither carrier supplies a clock, metric, geometry, or a physical lift.
3. **Advance, boundary, failure.** The target is to check the semantic ceiling
   and the boundary between conjunctive prerequisites and single-deletion
   feasibility, with nonempty witnesses. A failure would be to replace these
   hypotheses by the conclusions or present these finite facts as generativity.
4. **Avoiding proxy progress.** Module, theorem and probe counts certify the
   artifact only. The conceptual content is what composition cannot add beyond
   initial semantic resources and what a poset representation cannot express
   about repairable dependent organization.
5. **Open questions and redirection.** Meaningful regularity, anti-spectator
   generativity, operational recovery algorithms, consuming multiset histories,
   and equivalence of these two carriers remain open. Explicit boundaries should
   redirect subsequent work toward richer construction/intervention semantics.

## Work record

Read `DIRECTION.md` in full first, then the Wave-10 brief, Lean README,
correspondence and verifier, W9 synthesis/status/verification, and W9-A/J
definitions and proofs. Prior-wave research files and the verifier are preserved.
The isolated worktree initially has no `.lake` dependency cache; dependency
initialization is confined to the worktree. The supervisor contact tool is not
available in this session. The correspondence below is manual; the verifier checks proof artifacts, not
Python laboratory outputs.


## Definitions and exact results

The new module is `proofs/lean/CausalFabric/Wave10Formal.lean`; namespaces
below abbreviate `CausalFabric.Wave10Formal`.

**W9-A: semantic construction.** `Semantics.System B` provides a relation
`impl P b` on finite resource sets, resource monotonicity, identity,
substitution, and parallel pairing with introduction and projections. These
are named hypotheses about an admissible realization class; they do not assume
join collapse or a ceiling. `Dominates a b` is `impl {a} b`, in W9-A's stated
orientation. `JointSep` includes resource incomparability, joint construction,
and exclusion of each singleton implementation. `JointDom` additionally
requires the result to dominate both resources.

1. `System.join_collapse` / `jointDom_collapses`: if `{a,b}` implements c
   and c dominates a and b, c and their parallel pair implement one another.
   The proof substitutes the projection protocols in one direction and the
   two implementations from c in the other. This is W9-A Lemma 3.1, not a
   novelty claim about products.
2. `System.finite_ceiling`: any nonempty finite P implements a behavior t
   which dominates every behavior implementable from P. Finite induction
   constructs t using pairing. The behavior universe and semantic closure
   need not be finite.
3. `System.staged_closed` / `staged_ceiling`: with a realizable base and
   `b(n+1)` implementable from `P ∪ {b(0),…,b(n)}`, every stage remains
   implementable from P and below one fixed implementable ceiling. The
   natural-number index orders the proof, not physical time. This formalizes
   W9-A Theorem 3.3's corrected base/step hypotheses.
4. `escape_requires_failed_hypothesis`: a stage outside the initial closure
   contradicts the conjunction of the base and successor hypotheses. It does
   not infer an external primitive under an impossible antecedent while
   retaining those hypotheses.

**Nonvacuity and boundary.** In `capabilities A`, behaviors are finite atom
sets, `P` implements b iff b is contained in the union of P, and pairing is
union. All model hypotheses are proved. `jointDom_nonvacuous` uses the two
singletons on Bool and their union. `jointSep_not_jointDom` uses
`a={0,1}`, `b={2,3}`, `c={0,2}` on Fin 4: both resources are needed, but c
does not dominate both. `staged_nonvacuous` checks a nonempty initial set,
a strict first expansion, the base and all successor premises, and an actual
uniform ceiling. `missing_base_counterexample` fixes P to `{{false}}`
and every stage to `{true}`: all successors can use the previous stage,
but the base and conclusion fail. These are finite capability witnesses,
**not** the W9-A Boolean clone census or an implementation of HKR protocols.

**W9-J: feasible supports and deletion.** `Feasible.Antimatroid F` means
empty membership, binary union closure and accessibility by removing one
element. `DeletionRobust F S` means S and every single deletion belong to F.
`Forces F x y` is global necessity over admitted sets containing y. `Down R S`
means lower closure under R; `Represents R F` is exact equivalence between
membership in F and being a downset. It is not just sound inclusion.

1. `represented_intersectionClosed` proves the necessary half of W9-J
   Theorem 2: any binary-relation downset family is intersection-closed.
2. `robust_down_no_strict_prerequisite` / `robust_down_primitive` prove
   W9-J Theorem 3's mechanism: deleting a distinct prerequisite of a retained
   y contradicts lower closure. Hence every element of a robust downset has a
   feasible singleton. The proof works even without partial-order laws or
   antimatroid laws; exact representation and deletion feasibility suffice.
3. `robust_dependency_no_representation` rules out every binary-relation
   downset representation if a robust feasible set contains a nonprimitive
   element. This includes partial orders but does not exclude event unfoldings
   with duplicated alternative occurrences.
4. The exact W3 family is
   `{∅,{0},{1},{0,1},{0,2},{1,2},{0,1,2}}`.
   Lean checks accessibility, union closure, full-carrier membership, robustness
   of the full set, infeasibility of `{2}`, discrete global forcing, the exact
   condition `2∈S → (0∈S ∨ 1∈S)`, and absence of a downset representation.
5. The exact W4 family is
   `{∅,{0},{0,1},{0,2},{0,1,2},{0,1,3},{0,2,3},{0,1,2,3}}`.
   Lean checks full antimatroid status, failure of intersection closure and
   downset representation, and that **only ∅ and `{0}` are deletion-robust**.
   Therefore non-poset feasibility is insufficient for a robust nonprimitive
   set. `repair_boundary_witness` bundles the W3/W4 separation.

Finite checks use kernel `decide`; generic results use substitution,
finite/strong induction and direct set arguments. No external enumeration,
compiler evaluation oracle or numerical certificate is imported into Lean.

## Correspondence, failures and limits

- W9-A correspondence is to Definition 2.1, Lemma 3.1, Lemma 3.2(2), and
  Theorem 3.3 including its audit-corrected base and failure clauses.
  Arbitrary-set closure idempotence, finitarity I5 beyond finite resource sets,
  Boolean clone cardinalities, protocol syntax, advice versus primitive
  semantics, consuming CAF dynamics, and gadget/noise reductions remain gaps.
  A finite primitive set does **not** imply a finite-height closure.
- W9-J correspondence is to Theorem 3 and the exact W3/W4 lists in §§2.2–2.3,
  plus the necessary intersection-closure condition from Theorem 2. The full
  representation equivalence, monotone normal form, multiset/support bridge,
  additive-valuation bound and exhaustive n≤4 census are not formalized.
- Deletion feasibility is **not reconstruction** of lost information or a
  recovery algorithm. No repair time, resource budget or intervention history
  is proved. No theorem identifies semantic implementation with support
  feasibility. A fixed finite example is not an anti-spectator witness.
- **Preserved prose issue:** W9-J's W3 paragraph says “every element is
  individually constructible” while also correctly declaring `{2}` infeasible.
  If that phrase means singleton feasibility, it is false. The Lean statements
  distinguish occurrence, singleton feasibility and discrete global forcing.
  No prior-wave file was edited to resolve the wording.
- Initial targeted compiles exposed Lean API/elaboration mismatches
  (`mem_pair`, induction-case naming, erased binder names and definitional
  unfolding). They were corrected without weakening theorem statements. The
  final targeted compile has no errors or warnings.
- The dependency-cache inspection initially found no `.lake` directory.
  Lake materialized the pinned dependencies inside this worktree and the
  Mathlib cache was downloaded to its local `.lake/mathlib-cache`. No parent
  directory was cleaned, no symlinks to an external dependency cache were
  introduced, and no prior-wave research file was changed.

## Commands and evidence

Run from the repository root unless the working directory is specified.
The full-verifier JSON uses a relative output path because the operational
instruction forbids writes outside this isolated worktree. Thus the requested
`/tmp/cf_verify_w10.json` location is deliberately replaced; the verifier
script and all its gates are unchanged. `TMPDIR` also confines its disposable
build directory to this worktree.

**Path provenance (E4 audit note).** The preserved report
`experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json`
(SHA-256 `99b40dd89f8951a00f74054cc489c61a8031421e72c44dc808d5d1026d1cd7b8`,
`passed=true`) records its Lean compile commands, warnings and build paths with
the absolute root of the original isolated lane worktree
(`.../pi-worktree-73af7210-6aab-4f1b-9b07-6309e259735f-s0-0/...`). This is
generation provenance, not a portable path; the snapshot is preserved
unchanged so its recorded content/hash and artifact record remain intact. To
rerun from the integrated checkout, use the repository-relative commands above
(`cd proofs/lean_mathlib`; `lake env lean --root=../lean ...`;
`python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out experiments/...`).
The snapshot is timestamp/build-path-volatile, not a cross-run deterministic
file hash, and counts are artifact coverage only.

**Post-audit confirmation (G2 resolved).** After the audit, the full verifier
was run in the integrated main checkout and passed: 24/24 modules, 2237 audited
constants, 1311 theorem constants, 1036/1036 public-theorem axiom probes, 0
forbidden/advisory hits, 0 violations, allowed axioms only
`propext`/`Classical.choice`/`Quot.sound`. This resolves verification gap G2;
the independent rerun does not change the recorded snapshot or any Lean source.

```sh
# Working directory: proofs/lean_mathlib
lake env lean --version
mkdir -p .lake/tmp .lake/mathlib-cache
MATHLIB_CACHE_DIR=.lake/mathlib-cache TMPDIR=.lake/tmp lake exe cache get
lake env lean --root=../lean ../lean/CausalFabric/Wave10Formal.lean

# Working directory: repository root
mkdir -p experiments/computation_as_spacetime/wave10/W10_I_lean
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json > proofs/lean_mathlib/.lake/w10_verifier_stdout.json
git diff --check
git diff --cached --name-only
```

Toolchain: Lean 4.37.1; pinned Mathlib revision
`58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`. The Mathlib cache download completed
with 9211 files. Targeted compilation passed. The full verifier passed with exit code 0.

At `2027-01-02T11:30:11Z`: **PASS**, exit 0; 24/24 modules compile, 2237 constants audited (1311 theorem constants), 1036/1036 public-theorem axiom probes. Zero forbidden/advisory token hits, compile errors, proof-hole warnings, missing imports, dependency cycles, or axiom violations. Allowed axioms: `propext`, `Classical.choice`, `Quot.sound`.

Every compile result has return code 0, every discovered module is imported,
and topology/integration/independent audit/public probes all pass. The new
module emits no warnings. Versus Wave 9 this adds 1 module, 91 audited
constants, 60 theorem constants and 52 public probes. Compiler-generated
helpers are included in the constant/theorem counts; public probes are a
different measure. Final readback confirmed the README snapshot matches the
JSON, exactly 17 new integration anchors exist, exactly the six deliverables
listed below changed, `git diff --check` passes, and the index is empty.
No deliverable is a symlink. The report is a run snapshot, with a timestamp and local
disposable build paths, not a deterministic cross-run file hash.

## File manifest

- Added `proofs/lean/CausalFabric/Wave10Formal.lean`.
- Updated `proofs/lean/CausalFabric/Integration.lean`: import and 17 axiom anchors.
- Updated `proofs/lean/CausalFabric/README.md` and `CORRESPONDENCE.md`: current
  scope, proof/witness mapping, verification snapshot and explicit gaps.
- Added this note and
  `experiments/computation_as_spacetime/wave10/W10_I_lean/cf_verify_w10.json`.
- Preserved the verifier, all earlier mathematical modules, prior-wave research
  notes/labs, and the manuscript. No commit and no staged files.

## Synthesis and next objective

The original question remains necessary organization under composition and
interventions. This core checks two constraints on proposed answers: finite
composition cannot exceed its supplied semantic ceiling, and a fixed
conjunctive prerequisite order cannot express a robust nonprimitive feasible
support. Neither constraint identifies a generative mechanism. The next
objective should address meaningful regularity and actual recovery processes
on richer construction carriers, while retaining the distinction between
semantic capability, feasible support, and retained event history. The overall
program remains incomplete; theorem and probe counts are artifact coverage.
