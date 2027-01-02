# W11-H — Finite cores for maintenance and information-preserving repair

## Orientation (before implementation)

1. **Question.** Following `DIRECTION.md` (read in full before the brief), what
   resources and retained distinctions must a realization provide for sustained
   organization through use, decay, and damage? This lane formalizes finite
   boundaries that a constructive world must respect, rather than claiming that
   periodic activity already supplies generativity.
2. **Alternatives and assumptions.** Compare maintained activity, oscillating
   activity, and absorbing failure; compare repair with and without a surviving
   record. W10-G's synchronous update and two-route carrier are explicitly
   supplied specializations, not a primitive time or emergent geometry. W10-J's
   deterministic observation/repair maps are a separate operational layer.
   Asynchronous local consumptive worlds remain the intended constructive target.
3. **Advance/boundary/failure.** An advance here is a reusable checked mechanism
   or exact boundary with nonempty witnesses. Failure would be calling a
   stationary aggregate self-repair, a choice-based repair map an executable
   local repair process, or finite role counting open-ended organization.
4. **No proxy progress.** Compilation and axiom counts audit the stated models;
   they do not establish that distinctions persist, repair occurs locally, or
   cumulative organization grows. Those claims require explicit witnesses and
   separate correspondence.
5. **Unresolved/redirection.** Endogenous local route selection, repair cost and
   locality, growing interfaces, and geometric versus low-diameter carriers
   remain open. The next objective should connect maintenance to retained
   repair information in a local consumptive construction, not add counters.

## Result

**PASS: W10-G and W10-J finite cores compile in the new
`proofs/lean/CausalFabric/Wave11Formal.lean`.** The unchanged full verifier
passed in this worktree: **25/25 modules, 2411 audited constants, 1404 theorem
constants, 1097/1097 public-theorem probes, zero failures and zero axiom
violations**. The report start timestamp is `2027-01-02T16:06:06Z`.
Only `propext`, `Classical.choice`, and `Quot.sound` are allowed. The new
module compiles without warnings. This completes the requested finite-core
lane; it does not complete the constructive research program.

The coherent connection is operational: sustained activity is not enough to
identify what must be restored after damage. An actual maintenance 2-cycle
has the same total activity in its two distinct phases. That total cannot
support exact phase repair; one explicit observation bit can. This combines
the maintenance and repair results on the same example, instead of equating
a conserved scalar with organized persistence.

## Definitions and exact checked results

All names below have prefix `CausalFabric.Wave11Formal`.

### W10-G: use–decay maintenance

`Maintenance.update δ η a u = (1-δ)*a + η*u`, over `ℚ`. The update index is
an external analysis convention for this supplied synchronous specialization;
it is not a primitive clock in the general causal-fabric program.

- `capacity_box`: for `0<δ≤1`, `η≥0`, `0≤a≤η/δ` and `0≤u≤1`, the next
  activity is in the same box. `trajectory_box` proves this for every natural
  iterate given the recurrence and bounded usage; it is not a bounded search.
- `aggregate_update`: for any finite edge index type, the sum after updating
  is `(1-δ)*sum(a) + η*sum(u)`. `graded_full_decay` explicitly assumes
  `sum(u)=ℓ` and gives total `ηℓ` at `δ=1`. Thus there is no silent inference
  of constant route length or route existence from an arbitrary carrier.
- `Diamond = ℚ×ℚ` records equal per-edge loads `(α,β)` on two disjoint
  length-two routes. `diamondStep` selects A exactly when `2α≤g+2β`, where
  `g` is B's baseline cost minus A's; ties select A. `total=2α+2β` counts
  all four edges. `diamond_total` proves its recurrence.
- `full_decay_fixed_iff`: for `δ=1,η>0,g≥0`, a fixed point exists iff
  `2η≤g`. `full_decay_two_cycle`: for `g<2η`, `(η,0)` and `(0,η)` exchange
  and are distinct. This includes the exact equality/tie boundary of W10-G
  E2.1(iii); it is not the general partial-decay classification.
- `phase_step`, `phase_total`, `phase_distinct`, `phase_nonnegative`: at
  `δ=1/2,η=1,g=0`, `(4/3,2/3)` and `(2/3,4/3)` exchange, are distinct and
  nonnegative, and both have total 4. Each coordinate represents two edges,
  matching W10-G's four-edge vector witness. `no_strict_descent_on_cycle`
  rules out any real-valued function that strictly decreases at both steps.
- `thresholdStep` is the mandatory-link scalar law: usage is 1 iff `θ≤a`.
  It also represents equal loads and thresholds on the unique two-link path.
  `positive_fixed_iff` proves positive fixed-point existence iff `θ≤η/δ`
  for `δ>0,η>0`. `inactive_forever` proves that nonnegative activity below
  threshold remains below it at every iterate when `0≤δ≤1`; `zero_absorbing`
  requires a strictly positive threshold.
- `threshold_witness` checks the exact collapse prefix
  `3→5/2→9/4<5/2` at `δ=1/2,η=1,θ=5/2`, then permanent inactivity. With
  `θ=1`, it checks the maintained fixed point `a=2` and the absorbing zero
  control. It does not claim all active initial states converge to the fixed
  point or formalize general graph cuts.

### W10-J: survivor information, roles and presentations

- `Information.Repairable F damage target` requires a map from surviving
  data to an admissible member of `F`, with the original target value.
  `repairable_iff` proves equivalence to constancy of `target` on equal-damage
  fibers when `F` is nonempty. The repair cannot read the original world.
  Nonemptiness supplies a default for survivors outside the image; classical
  choice supplies representatives inside the image. This is existence of an
  unrestricted reconstruction map, with no cost/locality/reachability claim.
- `no_repair_of_collision` is the reusable negative implication.
  `rule_erasure_boundary` gives two Boolean worlds (COPY versus NOT at a
  fixed false source): rule erasure leaves the same source and loses the
  target bit; retaining the rule-choice bit allows reconstruction. This is
  the abstract two-world information core of W10-J Theorem 2(a), not a
  mechanized rule-replacement protocol.
- `Input b = Fin b → Bool`, `Role b = Input b → Bool`. `role_count` and
  `role_cap` prove the `2^(2^b)` cap for any finite sample from an arbitrary
  event-indexed family of binary roles. Deterministic factorization through
  those inputs is supplied in the type; the full well-founded-DAG
  determination theorem is not proved here.
- `Formula b` gives variable, NOT, AND and OR syntax, recursive evaluation,
  and `formula_role_cap`. `one_bit_role_sharp` checks four distinct roles
  from a single input (variable, negation, contradiction, tautology). The
  syntax has no free constants; there is no all-b completeness claim and
  no replication of the b=2/3 minimum-depth census.
- `Presentation` supplies the first value and two local rules on a fixed
  three-event chain. `presentation_witness` evaluates both
  `false; NOT; NOT` and `false; const true; const false` to `(false,true,false)`,
  with supplied counts 1 and 3. `support_not_determined_by_completion`
  excludes every function of completed labels purporting to recover the
  supplied count on all such presentations. The chain is supplied and
  unchanged; this is not a minimum-source theorem for arbitrary DAGs.

### Shared witness and nonvacuity

`aggregate_cannot_repair_phase` applies the general repair-collision theorem
to the two actual maintenance phases: `damage b = total(phase b)=4`, while
the desired target is the phase `b`. `phaseRecord b` instead records whether
the first route's per-edge activity is less than 1. `phaseRecord_exact` and
`phase_record_repairs` prove that this bit suffices to reconstruct the phase.
The repair classes are inhabited; the orbit states are distinct and
nonnegative; both failed and successful repair maps have explicit witnesses.
The one-bit role cap is attained, and the two presentations genuinely have
the same evaluated completion with different support counts.

## Correspondence, failures and residual scope

The detailed mapping is in `proofs/lean/CausalFabric/CORRESPONDENCE.md` §16.
Correspondence is manual; no laboratory JSON is extracted and no external
producer/checker is invoked by the Lean verifier. W10-D and W10-F were read
as alternative targets but are not part of this module. W10-G/J are the two
selected cores; no results of W10-A/B/E are claimed here.

One precision found while checking W10-G: E2.1(ii)'s statement that the
selected-route costs agree at the two cycle phases needs `g=0`. For positive
baseline gap, the selected route on each phase has the same load contribution
but different baseline, so the selected costs differ by `g`. The formal
partial-decay witness uses `g=0`, where the equality claim is consistent;
general positive-gap cost equality is not asserted. The prior note is
preserved, as requested.

Not covered: arbitrary graph route enumeration/fixed-point classification,
gradient convergence, general disconnection and cut proofs, internal observer
examples, all-parameter partial-decay cycles and intermediate windows,
asynchronous or multi-demand rules, stochastic/quantum repair, general DAG
determination, basis-robust support minima, and arbitrary-b formula completeness.
In particular, no assertion is made that finite interfaces are necessary for
well-founded recursion, or that the note's law trilemma is exhaustive.

The constructive gap remains substantive: the global route comparison and
thresholds are supplied, the repair criterion permits unrestricted
reconstruction, and the phase bit is an externally specified observation.
There is no endogenous local repair process, consumptive growing world,
carrier comparison, metric/dimension/curvature theorem, evolutionary-selection
claim or positive open-ended-generativity witness. Constant totals and finite
role counts alone are insufficient measures of organization.

The initial targeted compile found two conditional-simplification errors in
the full-decay cycle proof and linter suggestions. The conditions were
normalized and deprecated tactic names replaced. The subsequent targeted
compile and full verifier both passed; no proof statement was weakened to
resolve those errors.

## Verification and dependency outcome

The worktree initially had no `proofs/lean_mathlib/.lake` and no Mathlib
compiled cache. The installed toolchain was available: Lean `4.37.1`, Lake
`5.0.0-src+6be762c`. The existing manifest pins Mathlib to
`58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`. `lake exe cache get` successfully
materialized the pinned dependencies under `proofs/lean_mathlib/.lake` and
downloaded/decompressed **9211 cache files**. `MATHLIB_CACHE_DIR`,
`XDG_CACHE_HOME` and `TMPDIR` were directed inside that project. No manifest
or toolchain file changed; no dependency blocker remains.

The full report is
`experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json`:

| Gate | Result |
|---|---|
| All discovered modules | 25/25 compiled |
| Static scan | 25 files; 0 forbidden tokens; 0 advisory tokens |
| Topology / Integration | PASS; 24 imports; no missing imports or cycles |
| Compilation | 0 errors; 0 proof-hole warnings; new module warning-free |
| Independent environment audit | 2411 constants; 1404 theorem constants; 0 violations |
| Public theorem probes | 1097 requested, 1097 observed; 0 missing, 0 violations |
| Allowed logical axioms | `propext`, `Classical.choice`, `Quot.sound` only |
| Final verdict | `passed=true`, `failures=[]`, process exit 0 |

These are attestation counts, not research progress. Generated declarations
are included in the constant/theorem counts; public probes are a separate
measure. Relative to the preserved W10 snapshot, the increase is 174 constants,
93 theorem constants and 61 probes. Integration has 19 explicit new anchors;
the verifier discovers all public theorems independently. Existing modules
retain their old linter warnings; the verifier records output tails, not a
complete warning census.

The verifier's temporary build directory was under
`proofs/lean_mathlib/.lake/tmp` and was cleaned by the unchanged verifier.
The preserved report `experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json` (SHA-256 `cd2db05c406fb737c373129a2253394a148c2ade11318a8a1121628f5be11797`, unchanged) **embeds absolute compile-command/warning paths rooted at the W11-H generation worktree** `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`, not at the integrated checkout. This is generation provenance only (analogous to the W10 snapshot note in `proofs/lean/CausalFabric/README.md`); the report is preserved unchanged. A post-audit independent full-verifier rerun in the integrated worktree (`VERIFICATION_WAVE11.md` §5, `W11_AUDIT_FIXES.md`) exited 0 with identical stable fields: `passed=true`, `failures=[]`, 25/25 modules, 2411 audited constants, 1404 theorem constants, 1097/1097 public-theorem probes, 0 violations, allowed axioms only `propext`, `Classical.choice`, `Quot.sound` (different `generated_utc` and compile-root provenance only). Reproduction commands below use relative paths and do not overwrite historical reports. Ignored build/cache/log files remain local; only the new report is a research artifact.

## Files and exact commands

New research files:

- `proofs/lean/CausalFabric/Wave11Formal.lean`
- `notes/computation_as_spacetime/wave11/W11-H_lean_cores.md`
- `experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json`

Authorized existing-file updates:

- `proofs/lean/CausalFabric/Integration.lean` (import, anchors, internal-temp documentation)
- `proofs/lean/CausalFabric/README.md` (scope, commands, summary and historical W10 row)
- `proofs/lean/CausalFabric/CORRESPONDENCE.md` (current scope and §16 mapping/gaps)

From the repository root:

```bash
mkdir -p proofs/lean_mathlib/.lake/tmp experiments/computation_as_spacetime/wave11/W11_H_lean
```

Dependency setup and targeted compile, run with cwd `proofs/lean_mathlib`:

```bash
lake --version
MATHLIB_CACHE_DIR=.lake/cache XDG_CACHE_HOME=.lake/xdg TMPDIR=.lake/tmp lake exe cache get > ../../experiments/computation_as_spacetime/wave11/W11_H_lean/dependency_setup.log 2>&1
lake env lean --root=../lean ../lean/CausalFabric/Wave11Formal.lean > ../../experiments/computation_as_spacetime/wave11/W11_H_lean/targeted_compile.log 2>&1
```

Full verifier, run from the repository root:

```bash
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json > experiments/computation_as_spacetime/wave11/W11_H_lean/full_verifier.log 2>&1
git diff --check
git diff --cached --exit-code
git status --short
```

No prior-wave research file, earlier mathematical module or verifier was
modified. No files were staged and no commit was made. The requested
`contact_supervisor` tool was not exposed in this session's tool catalog;
there was no blocking scope decision requiring coordination.

## Synthesis against DIRECTION.md

The original question is still about maintaining operational distinctions,
not merely recurring activity. The checked example makes that distinction
concrete: total activity survives a 2-cycle but loses the phase; a surviving
bit changes the repair possibility. The role/presentation results similarly
separate a larger syntax or a fixed completed pattern from retained semantic
capacity and supplied resources. This is finite supporting infrastructure,
not a constructive solution. The next objective should provide a local
consumptive mechanism that both maintains resources and retains/distributes
the records needed for repair while growing its operational interface.
