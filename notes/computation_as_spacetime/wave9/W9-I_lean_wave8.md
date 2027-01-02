# W9-I — Lean core of Wave-8 repair and production boundaries

## Orientation before formalization

1. **Question ([DIRECTION.md](../../../DIRECTION.md)).** Which properties of
   maintenance and construction are necessary for sustained organization, and
   which depend on the chosen intervention semantics? This stage targets the
   W8-A repair-dependence boundary and W8-K monotone production boundary.
2. **Alternatives and assumptions.** Repair is a deterministic function of
   visible survivors; block roles, valid words and damage sets are supplied.
   Catalytic production uses a declared type universe and non-consuming rules.
   These are separate operational specializations, not a common carrier or a
   derivation of geometry. Consumption, turnover, new types, multi-resource
   semantic construction and richer observation remain alternatives.
3. **Advance, boundary, failure.** A useful result makes the corrected W8-A
   damage hypothesis unavoidable and makes the W8-K absorption obstruction
   explicit, with actual examples. Failure would be a vacuous implication,
   unproved correspondence, or a claim that these finite facts solve organized
   generativity.
4. **Avoiding proxy progress.** The verifier counts attest proof coverage only.
   The conceptual result is the boundary between restoration, dependence,
   closure and strict expansion; no theorem count measures organization.
5. **Open question and redirection.** Can a non-monotone, multi-resource
   construction semantics support repair and new organization without a
   spectator attachment? These formal results preserve that open target.

## Work record

Started with a full reading of `DIRECTION.md`, then the Wave-9 brief, program
charter/orientation, Lean README, verifier and relevant correspondence/W8
records. Selected W8-A Definition 2.5/Lemma 2.6 and W8-K Proposition 1/Theorems
1 and 3 as the initial compiling core. No prior-wave research file is edited.
This is a timeboxed finite-core formalization, with no unbounded search and no
new literature/priority claim.

## Definitions and exact results

All names below are in `CausalFabric.Wave9Formal`; the new module is
`proofs/lean/CausalFabric/Wave9Formal.lean`.

### W8-A: a corrected intervention boundary

`Repair.erase D w : S → Option Q` gives a visible erasure marker or survivor
value at each block. The deterministic channel `ρ` receives only that map.
`Restores W damage ρ` requires exact restoration for every admitted word and
damage. This is the injective-observed-type specialization of W8-A; for the
replica witness the word and its common Boolean value determine each other.

`Dep W damage ρ i j` means `i≠j` and there are admitted `D,w,v` with `i∈D`,
`j∉D`, agreement outside `D∪{j}`, and unequal repaired values at `i`.
`CoordinateInjective W` means agreement at any single block determines the
entire valid word.

1. **Spare-coordinate lemma.** `no_dep_of_spare` proves no dependence when
   every relevant `D,j` leaves a different surviving coordinate. This needs
   only deterministic repair, not restoration correctness.
2. **Cardinality and single-erasure boundary.** `no_dep_of_damage_card`
   discharges that condition from `|D|+1<|S|`.
   `single_erasure_no_dep` specializes to `|S|≥3` and every `|D|≤1`, exactly
   the corrected W8-A Lemma 2.6(b)/audit E1 boundary.
3. **Exact multi-block counterexample.** On `S=Fin 3`, `Q=Bool`, the valid
   words are `000,111`. `replicaRepair` copies the first surviving value;
   it takes no target value and has a default only outside admitted survivors.
   Both the single-erasure and double-erasure families include the empty
   damage, and membership is proved equivalent to the respective cardinality
   limit. `replica_restores` and `replica_single_restores` prove exact repair.
   `replica_single_no_dep` gives the empty relation. In contrast,
   `replica_double_dep_iff` gives precisely every off-diagonal pair and
   `replica_multiblock_dep` certifies dependence of repair of `0` on `2`.
   `replica_boundary_witness` bundles nonempty valid words, actual damage,
   coordinate injectivity, repair and the changed relation.

This is a formal necessity of the damage hypothesis, not an assertion that
replication has an observer-independent dependence graph. It formalizes one
of the requested W8-A cores; the binary four-word parity rigidity theorem and
the oracle-implementation chain are deliberately outside this core.

### W8-K: production, closure, cycles and absorption

A `Reaction X` has finite reactant/product sets. `Fabric X` is a set of
reactions. Firing adds products and retains inputs. `Closed`, `SelfProducing`,
`SourceFree` and `Organization` have the W8-K §1.2 definitions; organization
explicitly includes nonemptiness. Finite derivation trees generate `closure`.

1. **Actual closure correspondence.** `closure_eq_intersection` proves the
   derivation-tree closure equals the intersection of closed supersets from
   W8-K's definition. Extensivity, monotonicity, idempotence and the equivalence
   of closedness with being a fixed point follow without a finite-universe
   hypothesis.
2. **Absorption.** `absorption` and `organization_no_strict_expansion` prove
   W8-K Theorem 3(1): every generated subset of a closed organization remains
   within it. This is a restriction of the supplied monotone semantics, not a
   general exclusion of sustained generativity.
3. **Saturation of self-producing seeds.** `closure_selfProducing` and
   `closure_organization` prove Theorem 3(2) for source-free fabrics and
   nonempty self-producing seeds. New derived types have nonempty internal
   producers; source-created types are not silently counted as self-produced.
4. **Finite bound.** `expand`/`rounds` form a parallel proof presentation.
   `finite_stationary_round` and `finite_closure_reached` prove that a
   stationary round and exact closure occur by `Nat.card X` for every finite
   type universe. The proof uses strict set-cardinality growth, with no search
   cap and no clock supplied to the operational fabric.
5. **Finite cycles and insufficiency.** `finite_selfProducing_cycle` proves
   that a nonempty self-producing set forces `TransGen (Depends F) x x` for
   some `x`: a nonempty closed directed walk, hence failure of acyclicity.
   The theorem does not extract a simple cycle. The nonempty-producer condition
   in self-production makes a separate global source-free hypothesis
   redundant. `cycle_not_sufficient_witness` checks the exact two-type rules
   `a+b→a, b→∅`: a self-loop exists, yet there is no organization.
6. **Renewal not determined by closure.** `closure_withLoops` proves that any
   self-loop decoration leaves closure unchanged. On the one-type fabric,
   `a→∅` has no organization, while adding `a→a` makes `{a}` an organization.
   `renewal_not_determined_by_closure` includes equality of all closure
   observations and both organization claims on the same pair.
7. **Nonvacuous expansion followed by absorption.** `expansion_witness` uses
   `a→a, a→b`. The seed `{a}` is self-producing, strictly expands to `{a,b}`,
   and reaches an absorbing organization. The formal statement does not claim
   uniqueness of that organization.

## Correspondence, evidence and gaps

**[L]** The Lean kernel checks all above claims. Finite replica checks use
ordinary `decide` after unfolding their predicates, not an external oracle.
The general closure, saturation and cycle proofs are mathematical proofs,
not exhaustive searches. **[W]** Nonvacuity is provided by the actual replica,
one-type inert/renewing pair, two-type blocked cycle and two-type expansion.

**[H]** Manual definition comparison was made to W8-A Definition 2.5/Lemma
2.6(b), `w8a_lab.py::audit_code`, W8-K §1.2/Proposition 1/Theorems 1–3 and
`cpf_lab.py`'s closure, self-production, dependency and parallel-round
functions. `false/true` map to `0/1` for replicas and `a/b` for production.
The public repair channel observes erasure positions, as does Python's tuple
of values/`None`. No prior-wave producer or result file was rewritten.

There is no mechanized Python extraction, lab-to-Lean conversion, or conversion
to the existing `LocalSystem`/event-structure carriers. Full formal mappings
and assumptions appear in `proofs/lean/CausalFabric/CORRESPONDENCE.md` §14.

**Unformalized W8-A results:** the parity/replica four-type comparison,
four-word parity-coset rigidity, general many-to-one observed restoration,
task refinement/implementation, checksum padding, staged trees, novelty and
spectator-hardening results.

**Unformalized W8-K results:** arbitrary fair asynchronous schedules; the
infinite acyclic descending-producer boundary; interactive closure with
sources and source masking; spectator invariance; minimum bases; bounded
enumeration tables. No consumption, multiplicities, rates, turnover,
new-type generation or semantic multi-resource constructor is supplied.

No W8-C/D/E/F/J formalization is claimed. There is no physical, geometry,
quantum-gravity, evolutionary-selection or agency conclusion.

## Validation and implementation record

Targeted Lean compilation passed after correcting reducibility for finite
decisions and current Mathlib lemma names. Intermediate compilation failures
were implementation errors, not failed mathematical claims; no proof holes or
weakened theorem statements were retained. The last pre-integration targeted
check passed; the final full verifier checks the final source and anchors.

Exact commands (from the repository root unless specified):

```bash
# Working directory: proofs/lean_mathlib
lake env lean --root=../lean ../lean/CausalFabric/Wave9Formal.lean

# Full required gate, stdout/stderr captured separately from its JSON artifact
python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w9.json > /tmp/cf_verify_w9.log 2>&1

# Final repository hygiene
git diff --check
git diff --cached --name-only
git status --short
```

**Full verifier: PASS, exit 0.** Report timestamp (start of verification):
`2027-01-02T07:36:13Z`; artifact `/tmp/cf_verify_w9.json`; complete captured
output `/tmp/cf_verify_w9.log`.

| Gate | Observed result |
|---|---|
| Modules compiled | **23/23** |
| Constants audited | **2146** |
| Theorem constants (including generated/private helpers) | **1251** |
| Public-theorem axiom probes | **984/984**, none missing |
| Forbidden/advisory executable tokens | **0/0** |
| Compilation errors / proof-hole warnings | **0/0** |
| Axiom violations | **0**; allowed only `propext`, `Classical.choice`, `Quot.sound` |
| Topology / import completeness / integration audit | **PASS / PASS / PASS** |
| Aggregate failures | **[]** |
| New module output | No warnings or errors |
| Repository whitespace check / staged files | `git diff --check` passed / **0** |

Compared with the preserved W8 snapshot (22 modules, 2027 constants, 1189
theorem constants, 932 probes), this adds one module, 119 constants, 62 theorem
constants and 52 public probes. Those are coverage/attestation counts only.
The machine-readable projection in the Lean README was generated from the
actual verifier JSON. The report contains timestamps and temporary build paths;
its byte hash is not expected to be stable across reruns.

## Synthesis and next objective

The original question in `DIRECTION.md` is still being addressed through
explicit boundaries, not solved by these proofs. Repair succeeds in both
damage regimes while dependence changes; closure observations agree while
renewal changes; a self-producing seed can expand, but a closed organization
cannot do so under the same monotone fixed-type semantics. A finite cycle is
necessary yet insufficient for self-production. These are different notions
that should remain separate in the next model.

This supports W8-L/W9-A's redirection toward explicit non-monotone,
multi-resource semantic construction while leaving spectator exclusion and
sustained novelty open. The saturation count is an obstruction in this model,
not a scalar measure of organization; verifier counts measure attestation.

## File manifest and residual risks

- Added `proofs/lean/CausalFabric/Wave9Formal.lean`.
- Updated `proofs/lean/CausalFabric/Integration.lean` with one import and 15
  explicit axiom anchors, preserving the audit implementation.
- Updated `proofs/lean/CausalFabric/README.md` and `CORRESPONDENCE.md`.
- Added this note, `notes/computation_as_spacetime/wave9/W9-I_lean_wave8.md`.

No commit or staging. Prior mathematical modules, prior-wave research/lab
files, the manuscript and verifier are preserved. Other pre-existing Wave-9
orchestration files are outside this lane's edits.

Residual risks: correspondence to the Python lab is manually reviewed rather
than proved; exact repair specializes injective observations; finite cycle
necessity must not be applied to an infinite universe; monotone closure has no
turnover/consumption; this finite core does not settle organized generativity.
