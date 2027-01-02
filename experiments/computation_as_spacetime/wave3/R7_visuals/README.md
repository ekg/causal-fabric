# Wave-3 Laboratory Index and R7 Visual Explorations

This directory is the Wave-3 entry point of the *Computation as Spacetime*
computational laboratory. It contains the Wave-3 lane **R7_visuals** and a
runner/index for the complete Wave-2 + Wave-3 laboratory. Orientation comes
from [`DIRECTION.md`](../../../../DIRECTION.md),
[`COMPUTATION_AS_SPACETIME_PROGRAM.md`](../../../../COMPUTATION_AS_SPACETIME_PROGRAM.md),
[`WAVE3_BRIEF.md`](../../../../notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md),
and the Wave-2 laboratory [`README.md`](../wave2/README.md).

Everything here uses only the Python standard library and deterministic inline
SVG. No CDN, external JavaScript, fonts, images, network access, or timestamps
are used. All figures are exact finite illustrative fixtures, **not** general
theorems and **not** novelty claims. No physical, quantum, gravity, biological
or dimensionality claim is made.

## Runner

```bash
cd experiments/computation_as_spacetime/wave3/R7_visuals
python3 run_lab.py                 # read-only index + R7 freshness + R7 tests
python3 run_lab.py --wave2-verify  # also runs Wave-2 verify_all.py on a temp copy
```

Default `run_lab.py` writes nothing in the repository: it validates the
committed Wave-2 index (`../wave2/verification_summary.json`, lane set,
`overall_ok`), regenerates the R7 SVGs into a temporary directory, checks XML
validity/self-containment/freshness by SHA-256, runs `test_visuals.py`, and
prints a JSON summary. `--wave2-verify` copies the Wave-2 laboratory to a
temporary directory and runs its `verify_all.py` there so the committed
`wave2/verification_summary.json` is not rewritten.

Individual R7 commands:

```bash
python3 generate_visuals.py [--outdir DIR]
python3 -m unittest discover -s . -p 'test_*.py' -v
```

## Complete Wave-2 + Wave-3 lane index

### Wave 2 — completed exact finite laboratory (`../wave2/`)

| Lane | Directory | Content (see `../wave2/README.md` for full definitions/tests) |
|---|---|---|
| Core | `wave2/` | Finite possibility fabrics `(events, interfaces, rooted configuration family)`; forcing/conflict/necessity clauses, configuration-local order, linear extensions, observer views, canonical JSON/digest. |
| L1 | `wave2/L1_ca_spacetime/` | Anonymized complete CA fabrics (Rule 90, Rule 110, Life, block CNOT, radius-4 template); rank/cycle/dimension/arrow reconstruction; syntactic vs effective dependence; non-identifiability witnesses. |
| L2 | `wave2/L2_foliations/` | Linear extensions, strict/cover-preserving antichain layerings, retiming, hidden extended links, conflict-boundary states, bounded subdivision, order-complex Betti numbers. |
| L3 | `wave2/L3_objects_gliders/` | Rule-110 complete spacetime with glider/collision/controls; five candidate object criteria; scalar-proxy failure table; annihilation witness. |
| L4 | `wave2/L4_compatibility/` | Local-to-global compatibility obstructions: parity triangle, K4 3-coloring, join-tree control, Round-32 corner witness, parity-fiber tensor/Boolean ranks. |
| L5 | `wave2/L5_blinded/` | Blinded generation–reconstruction–evaluation over 92 frozen public fabrics; preregistration hash and honest report of the arity miss. |
| L6 | `wave2/L6_observer/` | Embedded-observer views: C3/C6 covering pair, paths/trees, causal horizon/access, finite memory/record capacity, intervention vs passive observation. |
| L7 | `wave2/L7_visualizations/` | Wave-2 visual fixtures: Rule-80 complete fabric + intrinsic glider, two foliations, parity obstruction. |
| L8 | `wave2/L8_independent_oracle/` | Independent finite oracle for configuration families, 10 benchmark families, 11 theorem checks, 3 primary-source checks. |

Wave-2 integration entry point: `cd ../wave2 && python3 verify_all.py`
(writes `wave2/verification_summary.json`; exits 0 iff all checks pass).

### Wave 3 — laboratory lanes (`../`)

| Lane | Directory | Content | Status |
|---|---|---|---|
| R1 | `wave3/R1_falsification/` | Generativity falsification suite adapted from Wave-2 `FALSIFICATION_PROGRAM_WAVE2.md` §5 (H-GEN-D/F/O); frozen preregistration, generator/observer/evaluator separation. | Implemented. |
| R2 | `wave3/R2_blinded/` | Blinded reconstruction from serialized unlabelled causal fabrics: effective arity, objects, dimension class, arrow identifiability; controls incl. period-2, duplication, noise, reversible/async families. | Implemented. |
| R3 | `wave3/R3_geometry/` | Geometry under a matched local budget: grids vs expanders vs trees, separators, bounded growth, low diameter vs dimension, rewiring. | Implemented. |
| R4 | `wave3/R4_repair/` | Damage, repair, replacement lineages and extended-object identity (exact finite experiment). | Implemented. |
| R6 | `wave3/R6_infinite_obstructions/` | Infinite/cofinal obstruction classes (script; companion note `notes/.../wave3/T4_infinite_cofinal_obstructions.md`). | Script present. |
| R7 | `wave3/R7_visuals/` (this directory) | Three deterministic self-contained SVGs: grid/tree/expander contrast; covering-twins observer equivalence; repair records, ambiguous successor, lineage thread. | Implemented, outputs + tests. |
| R8 | `wave3/R8_independent/` | Independent oracle/crosscheck package (`core.py`, `crosscheck.py`, `run_all.py`, `results.json`). | Present. |
| visual_story | `wave3/visual_story/` | Self-contained interactive HTML visual explainer (M6 visual story prototype; companion note `M6_visual_story.md`). | Present. |

Wave-3 theory notes live in `notes/computation_as_spacetime/wave3/` (T1, T4, T5, T7, T8, T9, M6, R1–R4, R7, alternative frameworks, cross-disciplinary transfer). The Wave-3 brief priorities not yet represented by a dedicated experimental directory when this index was written: quantum/indefinite-order generativity and observers (priority 4) and factorization invariants (priority 7) have theory notes (`T8`, `T7`) but no experiment lane here. R7 touches priorities 5, 6 and 9 by exact finite visualization.

## R7 figures

Generated outputs are committed in `outputs/`:

### Fig. 1 — `fig1_grid_expander_tree.svg`: grid vs tree vs expander

Three 15-event networks under the same budget (one-bit events, bounded local
closed-neighbourhood fan-in ≤ 5): the 2-D grid `P3 □ P5`, the perfect binary
tree `T15`, and the 4-regular circulant expander `Z15(±1, ±4)`. The local rule
is monotone OR signal propagation; a single source's exact effective influence
set after `t` rounds is the closed graph ball (checked by bitmask propagation
for every `t` and vertex).

Exact finite results (computed and exhaustively checked):

| Network | edges | max degree | diameter | radius | exact min balanced vertex separator | marked-source balls `t=0..ecc` |
|---|---|---|---|---|---|---|
| grid `P3 □ P5` | 22 | 4 | 6 | 3 | 3 | `1,3,6,9,12,14,15` (corner) |
| binary tree `T15` | 14 | 3 | 6 | 3 | 1 | `1,3,7,15` (root) |
| expander `Z15(±1,±4)` | 30 | 4 | 3 | 3 | 6 | `1,5,13,15` (any vertex) |

Radius ties at 3: a single depth scalar does not separate them. Diameter,
separator and volume growth do. The expander's low diameter is not spatial
dimension; the grid is a declared 2-D specialization. T2 Prop. 2.4's
same-parity asymptotic contrast is context only, not computed here.

### Fig. 2 — `fig2_covering_twins.svg`: covering-twin observer equivalence

The 2-fold covering map `π: C6 → C3`, `i ↦ i mod 3` (edge-preserving, locally
bijective, fibres of size 2, each base edge has 2 lifts). Passive rooted
non-backtracking views from root 0 coincide at every depth `h = 0..8` (and
structurally for all `h`: the universal cover of a cycle is an infinite path),
while global invariants differ: `|V|` 3 vs 6, girth 3 vs 6, bipartite
False vs True, diameter 1 vs 3.

Interventions (exact, recomputed):

- Active identity-return probe: first return to the same event is `k = 3`
  (C3) vs `k = 6` (C6).
- Single-lift edge cut ({0,1} in both): rooted views agree at depths 0–2,
  **first separate at depth 3**.
- Fibre-symmetric cut ({0,1} in C3 and both lifts {0,1},{3,4} in C6): π remains
  a covering map and rooted views agree at all tested depths 0..6.

Scope: graph-fabric specialization (undirected non-backtracking universal
cover), not an acyclic causal-poset covering theorem; no quantum or physical
claim. Anchors: Krebs & Verbitsky (2015), arXiv:1407.3175, §2.1 and Fig. 1;
Yamashita & Kameda (1996), Def. 1 and Lemma 3.

### Fig. 3 — `fig3_repair_lineage.svg`: repair, ambiguity, lineage

- **Redundant repetition code:** valid states `{000, 111}`, erase coordinate 0;
  surviving records are `00` vs `11` (distinct), so a deterministic exact
  restoration decoder exists on 2/2 states.
- **No redundancy:** valid states `{00, 10}`, erase coordinate 0; both yield
  the same record `?0` (collision). Exact restoration is impossible; functional
  reset to `00` works for both. Boundary check: Wave-2 T8 §3.3's stated
  `{00, 11}` witness actually yields distinct records `0` and `1`; `{00, 10}`
  is the correct two-state collision witness (verified).
- **Ambiguous successor (Y-poset):** `p<q`, `p<r`, `q ∥ r`; one-event schema
  with `A={p}` has two valid successors `{q}`, `{r}`; the automorphism group
  fixing `p` has size 2 (swaps `q,r`), so no structural predicate selects one.
- **Lineage thread in the complete fabric:** six events
  `a0<a1<b0<b1<c0<c1`; supports `A={a0,a1}`, `B={b0,b1}`, `C={c0,c1}` are each
  2-chain realizations, pairwise disjoint, with `B ⊆ ↑A`, `C ⊆ ↑B`, and thread
  `A ⇒ B ⇒ C` connected. All six events remain in the complete fabric; object
  identity is structural continuity across replacement, not shared event
  tokens. A nonempty-interface witness `A={a,b}`, `B={a,c}` (share `a`,
  interiors disjoint, `b ∥ c`) is also checked.

## Evidence labels and verification contract

- **Checked exactly (finite, by generator + tests):** all graph metrics,
  exhaustive balanced-separator minima, ball/influence equality for every
  `t,v`, covering-map local bijection, view codes at all tested depths,
  intervention depths, repair record injectivity/collisions, poset closure,
  disjointness, future and thread checks, automorphism counts, SVG XML
  validity, self-containment, determinism, committed-output freshness.
- **External anchors (context only):** Linial (1992), *SIAM J. Comput.*
  21(1):193–201, p. 194 (a node's `t`-round knowledge is its graph
  `t`-neighbourhood; global computation in `O(diameter)`); Krebs & Verbitsky
  (2015), arXiv:1407.3175v2, §2.1 and Fig. 1; Yamashita & Kameda (1996),
  *IEEE TPDS* 7(1):69–89, Def. 1 and Lemma 3. See the companion note
  [`notes/computation_as_spacetime/wave3/R7_visuals.md`](../../../../notes/computation_as_spacetime/wave3/R7_visuals.md).
- **Not claimed:** asymptotic theorems, background-free ontology, canonical
  lineage without an anchor, physical spacetime/dimension/curvature, quantum
  contextuality, or novelty of the constructions.
- **Limits:** N=15 exact graphs; grid layout/colours and all coordinates are
  presentation only; covering twins are a graph-fabric specialization; repair
  is a finite record-theoretic model; the Y-poset ambiguity is a
  declared-schema boundary, not a universal impossibility theorem.

## Files

- `generate_visuals.py` — deterministic stdlib-only SVG generator.
- `test_visuals.py` — stdlib `unittest` suite (exact finite claims, SVG checks,
  freshness, README/runner/note presence).
- `run_lab.py` — Wave-3 runner/index checker (read-only by default).
- `outputs/fig1_grid_expander_tree.svg`
- `outputs/fig2_covering_twins.svg`
- `outputs/fig3_repair_lineage.svg`
- `README.md` — this file; companion note in `notes/computation_as_spacetime/wave3/R7_visuals.md`.
