# Wave-2 exact finite causal-fabric laboratory

This directory is the Wave-2 computational spacetime laboratory: a set of
stdlib-only exact finite experiments, an exact finite possibility-fabric core,
an independent oracle, fixtures and visualizations. Orientation comes from
[`DIRECTION.md`](../../../DIRECTION.md), the
[`COMPUTATION_AS_SPACETIME_PROGRAM.md`](../../../COMPUTATION_AS_SPACETIME_PROGRAM.md)
charter, and [`WAVE2_BRIEF.md`](../../../notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md).
No physical, quantum-gravity, relativity or novelty claim is made by the finite
laboratory results; see **Scope limits** below.

## Unified verification entry point

```bash
cd experiments/computation_as_spacetime/wave2
python3 verify_all.py
```

`verify_all.py` is the integration/verification entry point (Python standard
library only, no network). It runs the environment audit, the lab core tests and
then the L1–L8 lane scripts/tests in the fixed deterministic order

`environment -> core -> L1 -> L2 -> L3 -> L4 -> L5 -> L6 -> L7 -> L8`,

checks JSON/SVG presence, parsed schemas, recorded SHA-256 hashes or canonical
stable digests, and key exact invariants, and explicitly runs
`L8_independent_oracle/run_all.py` as a direct script. It writes
`verification_summary.json` (counts, per-lane status, every check, every command
transcript tail, expected and actual hash metadata) and exits `0` iff all checks
and commands pass. A full run takes about 13 seconds here.

The verifier's own imports are stdlib-only. The four pytest-style suites
(core, L1, L2, L5) are run with `python3 -m pytest` when pytest is available;
otherwise a built-in stdlib runner executes their plain `test_*` functions.
L6 and L7 use the standard-library `unittest` runner. Proxies are cleared and
`PYTHONHASHSEED=0` is set for every child process. No network client imports are
allowed in lab Python files (checked by `verify_all.py`).

## Lab index

| Unit | Directory | Question / exact finite content | Entry point and tests | Primary outputs |
|---|---|---|---|---|
| Core | `.` | Finite **possibility fabrics** `(events, interfaces, rooted configuration family)`; forcing preorder/quotient, conflict, disjunctive necessity clauses, configuration-local order, linear extensions, observer views, canonical JSON/digest. | `lab_core.py`; `test_lab_core.py` (15 pytest tests, including exhaustive 3-token enumeration). | No JSON artifact; tests and canonical witness digests. |
| L1 | `L1_ca_spacetime/` | Complete finite CA spacetimes anonymized to event/state/edge fabrics (Rule 90, Rule 110, Life, block CNOT, radius-4 template); name-free structural reconstruction of rank/cycle/dimension/arrow (threshold-free overlap profile, ring/block/generic detector); syntactic vs realized effective dependence; explicit non-identifiability witnesses. | `run_experiment.py` (internal exact checks; ~7 s); `tests/test_name_free.py` (3 pytest-style name-free/renaming checks). | `results.json`; `fabrics/*.json` (5 anonymized fabrics). |
| L2 | `L2_foliations/` | Linear extensions, strict/cover-preserving antichain layerings, retiming, hidden extended links, spurious simultaneous objects, conflict-boundary state, bounded subdivision, exact order-complex Betti numbers. | `l2_foliations.py`; `tests/test_l2_foliations.py` (8 pytest tests). | `results.json`. |
| L3 | `L3_objects_gliders/` | Rule-110 complete finite spacetime with glider/collision/controls; five candidate object criteria compared; temporal-window, depth and background-reference dependence; scalar-proxy failure table; annihilation witness. | `l3_objects_gliders.py` (~4 s; no separate test file — `verify_all.py` checks exact invariants). | `results.json`. |
| L4 | `L4_compatibility/` | Local-to-global compatibility obstructions: parity triangle, K4 3-coloring, acyclic join-tree positive control, Round-32 corner witness, parity-fiber tensor/Boolean ranks. | `experiment.py`; `independent_check.py` (65 from-scratch checks). | `results.json`. |
| L5 | `L5_blinded/` | Blinded generation–reconstruction–evaluation over 92 frozen public fabrics: effective arity, object presence, dimension class, arrow identifiability, with negative controls and pre-registration hash. | `run_experiment.py`; `tests/test_l5_blinded.py` (9 pytest tests). | `results.json`; `PREREGISTRATION.md`; `REPORT.md`. |
| L6 | `L6_observer/` | Exact embedded-observer views: C3/C6 cover, paths/trees, causal horizon/accessible past, finite memory/record capacity, intervention vs passive observation. | `l6_observer_views.py`; `tests/test_l6_observer_views.py` (16 unittest tests). | `results.json`. |
| L7 | `L7_visualizations/` | Three deterministic self-contained SVG fixtures: complete rule-80 fabric with intrinsic background-relative object, two foliations of the same fabric, parity obstruction (triangle vs square). Illustrative, not general theorems. | `generate_visualizations.py`; `test_visualizations.py` (12 unittest tests, including freshness of committed SVGs). | `outputs/fig1_ca_glider_fabric.svg`, `outputs/fig2_foliations.svg`, `outputs/fig3_parity_obstruction.svg`. |
| L8 | `L8_independent_oracle/` | Independent stdlib oracle for finite configuration families: forcing algorithms, rooted-hereditary enumeration, linear extensions, ternary/disjunctive witnesses, XOR parity, chromatic polynomials, covering views, finite-state eventual periodicity; 10 benchmark families, 11 theorem checks, 3 primary-source checks. | `run_all.py` (direct script or module); `core.py`. | `results.json` (schema version 1). |

Per-lane documentation: `L1_ca_spacetime/README.md`,
`L2_foliations/README.md`, `L3_objects_gliders/README.md`,
`L4_compatibility/README.md`, `L5_blinded/PREREGISTRATION.md` +
`L5_blinded/REPORT.md`, `L7_visualizations/README.md`; L6 and L8 describe their
scope inside `results.json`. Companion research notes live in
`notes/computation_as_spacetime/wave2/` and were not modified by this
laboratory-integration change.

## Exact lab core

`lab_core.py` is a stdlib-only exact core for finite **possibility fabrics**:
event occurrence tokens, local interface labels, a finite rooted family of
admissible configurations, and derived forcing/conflict/local-order/observer
structure. `test_lab_core.py` contains independent tests, including exhaustive
checks over all rooted configuration families on three event tokens.

### Model

An `Event(token, kind, interfaces)` is an occurrence token (not a type).
`interfaces` is a canonical sorted tuple of `(channel, label)` pairs, unique
channels per occurrence. Two tokens are distinct occurrences even with equal
`kind` and labels.

A `CausalFabric(events, configurations)` requires:

1. `∅ ∈ C` (rooted), `C` nonempty, every token occurs in some configuration;
2. all configurations contain only declared tokens and no repeated token.

`is_hereditary` is computed exactly (immediate-subset closure). Passing
`require_hereditary=True` rejects any family that is not subset-closed.
Branching is allowed in both regimes: `is_branching` means more than one
maximal configuration.

### Derived structure

For `e, f ∈ E` and `C ∈ 𝒞`:

- **Forcing preorder**: `e ≼ f` iff every admissible config containing `f`
  also contains `e`. Equivalently, in occurrence-signature terms,
  `sig(f) ⊆ sig(e)`. `forcing_quotient()` is the finite poset of equivalence
  classes under mutual forcing (`e ≡ f` iff `sig(e) = sig(f)`); classes are
  sorted token tuples.
- **Conflict**: `e # f` iff no admissible configuration contains both.
  `conflict_pairs()` returns canonical unordered pairs; `conflict_relation()`
  is the symmetric ordered relation. Higher-order incompatibility is retained
  in `minimal_incompatible_sets()` (the inclusion-minimal event sets not
  jointly compatible). With all subsets of a maximal configuration admissible,
  compatible is trivial; in general ternary obstructions are visible.
- **Necessity clauses**: `necessity_clauses(e)` returns inclusion-minimal sets
  `A` such that every configuration containing `e` meets `A`. Singletons are
  ordinary forced predecessors; clauses of size > 1 are genuine disjunctive
  conditions.
- **Configuration-local causal order**: for `X ∈ 𝒞`, `d ≼_X e` iff every
  admissible `Y ⊆ X` containing `e` also contains `d`.
  `configuration_local_order(X)` quotients by local mutual forcing into a
  `FinitePoset`. This need not be the restriction of the global forcing order:
  branch-local causation can exist where global forcing is trivial.
- **Linear extensions**: `linear_extensions(X)` enumerates all linear
  extensions of the local quotient poset as tuples of blocks (each block is a
  sorted tuple of locally equivalent tokens). `FinitePoset` validates
  irreflexivity/transitivity and independently supports `covers()` and
  `is_linear_extension()`.
- **Observer substructure views**: an `Observer` selects visible occurrences
  by token, kind, interface channel, or exact `(channel, label)` pair.
  `observer_view(obs)` projects every global configuration to visible tokens,
  returns a projected `CausalFabric`, canonical `fiber_counts`, and
  `realizations(observed)` recovering all full configurations with that view.
  Observation is access, not deletion: hidden events remain in the fiber.
- **Canonical serialization**: `to_dict()` / `to_json()` sort events by token,
  interfaces by channel, and configurations by `(size, token tuple)`; compact
  JSON has sorted keys and no whitespace. `from_json()` round-trips exactly,
  `canonical_digest()` is SHA-256 of the canonical JSON.

### Heredity boundary (important)

For a **hereditary** rooted family in which every event occurs, every singleton
`{e}` is admissible. Therefore for distinct `e, f`, the configuration `{f}`
contains `f` but not `e`, so `e ≼ f` fails. The same singleton argument applies
to subconfigurations of any `X`, so on such families both the global forcing
preorder and every configuration-local forcing preorder are identities, and
the quotients are discrete. A simple causal chain or disjunctive local order
therefore cannot be represented by a hereditary family alone (this also means
Wave-1 D1's hereditary convention and D6's non-hereditary disjunctive witness
cannot both hold literally).

The core keeps heredity as an explicit regime rather than hiding the issue:
`witness_ternary_conflict()` is hereditary and satisfies
`require_hereditary=True`; the simple poset and disjunctive causation witnesses
are rooted event-structure families that are deliberately not subset-closed
(they require singleton `{b}` or `{e}` to be inadmissible). This matches the
configuration families of Wave-1 A1 Prop. 3.10 / D6.

### Exact witnesses

| Builder | Events / configurations | Key facts |
|---|---|---|
| `witness_ternary_conflict()` | `a,b,c`; all subsets except `{a,b,c}` | hereditary, branching; empty binary conflict; missing triple is minimal incompatible |
| `witness_disjunctive_causation()` | `a,b,e`; `∅,{a},{b},{a,e},{b,e}` | `a#b`; global forcing/quotient trivial; `necessity_clauses(e) = (('a','b'),)`; local `a<e` in `{a,e}` and `b<e` in `{b,e}` |
| `witness_simple_poset()` | `a,b,c`; `∅,{a},{a,b},{a,b,c}` | forcing quotient chain `a<b<c`; unique linear extension; empty conflict, yet nontrivial order |

No novelty is claimed; definitions follow the configuration-structure /
event-structure literature and Wave-1 `CANDIDATE_FOUNDATIONS_WAVE1.md`
(D1, D4–D6).

## Reproducing individual lanes

Run from the repository root (or from this directory with adjusted paths). All
commands use only the Python standard library except the `pytest` test runner.

```bash
python3 experiments/computation_as_spacetime/wave2/L1_ca_spacetime/run_experiment.py
python3 experiments/computation_as_spacetime/wave2/L1_ca_spacetime/tests/test_name_free.py
python3 experiments/computation_as_spacetime/wave2/L2_foliations/l2_foliations.py
python3 -m pytest -q experiments/computation_as_spacetime/wave2/L2_foliations/tests
python3 experiments/computation_as_spacetime/wave2/L3_objects_gliders/l3_objects_gliders.py
python3 experiments/computation_as_spacetime/wave2/L4_compatibility/experiment.py
python3 experiments/computation_as_spacetime/wave2/L4_compatibility/independent_check.py
python3 experiments/computation_as_spacetime/wave2/L5_blinded/run_experiment.py
python3 -m pytest -q experiments/computation_as_spacetime/wave2/L5_blinded/tests
python3 experiments/computation_as_spacetime/wave2/L6_observer/l6_observer_views.py
python3 -m unittest discover -s experiments/computation_as_spacetime/wave2/L6_observer/tests -p 'test_*.py'
python3 experiments/computation_as_spacetime/wave2/L7_visualizations/generate_visualizations.py
python3 -m unittest discover -s experiments/computation_as_spacetime/wave2/L7_visualizations -p 'test_*.py'
python3 experiments/computation_as_spacetime/wave2/L8_independent_oracle/run_all.py
python3 -m pytest -q experiments/computation_as_spacetime/wave2/test_lab_core.py
```

Simplest full reproduction is `python3 verify_all.py` from this directory; it
runs the above in deterministic order and validates the outputs.

## Outputs and verification contract

- `verification_summary.json` — written by `verify_all.py`: per-lane and
  per-check/per-command status, exact command lines and return codes, stable
  digests, expected hashes, elapsed time and `overall_ok`.
- `lab_core.py`, `test_lab_core.py` — exact core code and tests.
- `L1_ca_spacetime/results.json` + `L1_ca_spacetime/fabrics/*.json` — L1
  full analysis and the five anonymized event fabrics. `results.json` carries
  volatile `generated_utc` and `runtime_seconds`; verification hashes the
  remaining stable canonical content and the five fabric files exactly.
- `L2_foliations/results.json`, `L3_objects_gliders/results.json`,
  `L4_compatibility/results.json`, `L5_blinded/results.json`,
  `L6_observer/results.json`, `L8_independent_oracle/results.json` — exact lane
  outputs. Deterministic lane files are verified by full SHA-256; L5 is verified
  by a canonical digest excluding its recorded `environment` block, plus the
  pre-registration hash and exact metric/confusion invariants.
- `L7_visualizations/outputs/*.svg` — deterministic self-contained SVG fixtures,
  verified by SHA-256, XML parse, self-containment scan and generator-freshness
  tests.
- `L5_blinded/PREREGISTRATION.md` — frozen pre-registration
  (`sha256 fb60c85ab598dabc…`, recorded in `L5_blinded/results.json`).

## Scope limits

- This is an **exact finite laboratory**: every enumerated statement is bounded
  by the finite constructions and parameters in the lane `results.json`. No
  infinite/locally finite limit, continuum limit, asymptotic theorem or
  complexity-class claim is established here.
- No claim of physical spacetime, Lorentzian geometry, curvature, quantum
  gravity, quantum computation or agency is made. Local arity is not dimension;
  domination by a network is not spacetime geometry; "geometry" labels are
  finite mathematical relations only.
- L1 uses finite periodic/open spacetimes with recorded dense pseudo-random
  initial conditions; Life multi-step perturbation is sampled (128 sources);
  the shell-growth dimension estimator is finite-`H`; 1-WL hashes are
  incomplete invariants (explicit maps/checks back the non-identifiability
  claims); no asymptotic or infinite-fabric claim.
- L2's main enumeration is conflict-free posets plus one conflict-boundary
  example; general possibility fabrics, indefinite order and infinite
  local-finiteness are scoped out.
- L3 uses a finite Rule-110 ring/window and syntactic radius-1 dependency;
  background-relative defect (C5) presupposes a supplied reference; the five
  object criteria disagree and no canonical object decomposition is claimed.
- L4 concerns finite relations and exact tensor/Boolean ranks only; the
  Round-32 projection certificate is checked from a supplied certificate, and
  matching Betti/rank data is not a general homotopy or sheaf theorem.
- L5 is a small fixed 92-example dataset with supplied ordered local ports;
  rule-level effective arity can be unidentifiable from one realized orbit (the
  pre-registered arity band was missed and diagnosed in `REPORT.md`); no
  confidence intervals or full random-guessing distributions are computed.
- L6 verifies finite graph/poset observer views and the explicit C3/C6 covering
  pair; it does not prove general anonymous-network reconstruction theorems.
- L7 figures are illustrative exact fixtures, not theorems or novelty claims.
- L8 is an independent finite oracle (small `n`, explicit enumerated families
  and graphs); it cross-checks exact claims and records its primary-source
  checks, not a general configuration-structure theory.
- Verification checks local artifacts and exact invariants only; it does not
  re-review external literature and performs no network access. No novelty is
  claimed for the lab constructs; primary sources and prior-wave links are
  recorded in lane outputs/READMEs and companion notes.
