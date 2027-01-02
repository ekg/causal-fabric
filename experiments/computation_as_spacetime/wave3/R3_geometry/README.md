# R3 — Geometry under a matched local budget

*Wave 3, Computation as Spacetime laboratory. Self-contained exact finite experiment; Python 3 standard library only; no commit, no other files modified.*

## Orientation record (per `DIRECTION.md`)

1. **Conceptual question.** Given local computational relationships under one matched local budget, when is geometry (dimension, separator structure, bounded growth) forced by the computation, and when is it supplied by the chosen spatial skeleton? This lane addresses the `DIRECTION.md` warning that fast global communication must not be silently equated with spatial dimension, and Wave-3 priority 5's grids-vs-expanders-vs-trees comparison.
2. **Alternatives / competing formulations.** (i) Geometry is forced by bounded local computation. (ii) Geometry is supplied by the skeleton; matched local resources force only order/graph tradeoffs (depth, cone growth, cut/separator). (iii) Low diameter is not dimension: bounded degree + low diameter is compatible with unbounded doubling/growth. (iv) Rewiring preserves degree sequence while destroying grid geometry; a random layered fabric matches fan-in but has no stationary spatial skeleton. (v) Local arity is not dimension; causal depth is not spatial dimension.
3. **Advance / boundary / failure.** *Advance:* exact matched-budget comparison of syntactic vs effective dependence, exact causal depth/width, finite separator/doubling/growth proxies, defect/object counts, and an explicit anonymous-fabric reconstruction with exact small controls. *Boundary:* all four regular families have identical degree sequence (4-regular) yet different overlap reconstruction, cancellation, growth and separator profiles; the 4×4 torus is exactly the 4-cube Q4, so a finite-grid label can coincide with a low-diameter non-grid signature. *Failure:* installing a graph metric or low diameter as primitive physical geometry, or treating a single proxy as dimension.
4. **Avoiding substitute progress.** No scalar is treated as progress; the report compares several independent invariants and keeps negative/out-of-budget controls (star, complete, centralized collapse), boundary controls (4×4 torus = Q4, random layered) and finite-size caveats visible.
5. **Unresolved / redirection.** No infinite/asymptotic limit; no intrinsic geometry from boundary behavior alone; overlap-graph reconstruction is exact on trees/paths/cycles but ambiguous under 4-cycle common-neighbour structure (grid F1 = 2/3), so topology/dimension are not generally recoverable from causal structure alone.

## Files

- `r3_geometry.py` — whole experiment (stdlib only; deterministic; ~3.7 s); writes `results.json`.
- `results.json` — all exact outputs, definitions, construction parameters, checks.
- `tests/test_r3_geometry.py` — 11 stdlib `unittest` tests (verifies committed results, recomputes a small control, and checks exact controls/invariants).
- `README.md` — this file.
- Research note: `notes/computation_as_spacetime/wave3/R3_geometry_matched_budget.md`.

Run from this directory:

```bash
python3 r3_geometry.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

## Declared matched local budget

- alphabet `b = 1` bit per event;
- max graph degree `≤ 4`, so closed-neighbourhood fan-in `≤ 5`;
- same finite rule family: `parity` (XOR of closed neighbourhood) or `majority` with supplied tie-break by the self bit (slot 0);
- same temporal extent `T = 8` layers, synchronous layered causal template `(u,t-1) → (v,t)` iff `u ∈ N[v]` (closed neighbourhood);
- main families: `N = 36` vertices, 10 families (path, cycle, 6×6 torus grid, complete binary tree, two random 4-regular seeds, two degree-preserving rewired-grid seeds, two random layered fabrics);
- exact small controls: `N = 16` (path, cycle, 4×4 torus, complete binary tree, random 4-regular, rewired 4×4 grid, star, complete graph).

The budget is an upper bound for graph families (trees/paths use fewer slots); the small controls `grid_4x4_torus`, `random_4reg_16_r0`, `rewired_grid_16_r0` are all exactly 4-regular on 16 vertices. `star_16`, `complete_16` and the centralized collapse are explicit **out-of-budget** controls.

Graph constructions: `random_4regular` = spanning cycle + two edge-disjoint random perfect matchings (simple, connected, 4-regular); `rewired_grid` = 240 successful degree-preserving 2-switches on the torus grid (simple, connected, 4-regular); `random_layered` = each event at rank `t` takes 5 iid random parents from rank `t-1`, so fan-in is matched (5) but no stationary spatial graph exists. All seeds are recorded in `results.json`.

## Definitions (exact)

- **Syntactic reach**: transitive closure of causal-template parent edges.
- **Direct effective slot**: flip one parent's realized bit in a realized event context; output changes.
- **Effective influence pair**: flip one event's realized state, recompute all later layers; pair `(e,f)` if `f` changes. All-event interventions are exact (not sampled).
- **Effective closure**: transitive closure of the effective influence relation; poset width via Dilworth (`|E| − max bipartite matching`). Depth = longest chain in edges.
- **Transitivity violation**: triple `a⇒b`, `b⇒c` direct effective with `a⇒c` not direct effective; fraction over all eligible triples.
- **Doubling proxy**: for each ball `B(v,R)` (`R = 1..diameter`), minimum number of radius-`R/2` balls covering it. Exact for `n ≤ 16`; for `n = 36` reported as `[counting lower, greedy upper]`; `doubling_dim = log2 λ`.
- **Growth exponent proxy**: log-log least-squares slope of mean ball size vs radius over pre-saturation radii (`1.5 ≤ mean ball ≤ n/2`); finite, not an asymptotic dimension; `None` when fewer than two radii qualify.
- **Balanced separator**: minimum vertex subset whose removal leaves all components `≤ floor(n/2)`. Exact for `n=16` by exhaustive enumeration; for `n=36`, exhaustive up to size 3 plus a ball-boundary upper bound (flags `exact`).
- **Cheeger ball proxy**: min `|∂B|/|B|` over BFS balls of size `≤ n/2` (upper bound on Cheeger).
- **Defect count**: supplied all-zero background + single seeded `1` at vertex 0, time 0; defect = event state `1`; components on defect events linked by causal-template parent–child edges. Supplied reference, not an intrinsic object ontology.
- **Overlap reconstruction (anonymous observer)**: observer sees only shuffled parent lists; recovers ranks, links two events at rank `t` when their parent sets at rank `t-1` intersect in `≥ 2` events. Stationarity = all rank layers have equal overlap edge count and sorted degree sequence. Fixed classifier: max fan-in `>5 → out_of_budget`; nonstationary → `nonstationary`; connected overlap max degree `≤2 → 1d_ordered`; connected overlap tree max degree `≤3 → tree`; connected 8-regular overlap → `2d_grid`; else `low_diameter`.

## Primary results (N = 36, T = 8)

### Geometry proxies (supplied skeleton)

| family | deg | diam | rad | sep bounds | λ bounds | growth exp | ball r=1, r=2 | defect (parity) |
|---|---:|---:|---:|---|---|---:|---|---:|
| path_36 | 2 | 35 | 18 | 1 exact | [3,3] | 0.795 | 2.94, 4.83 | 23 |
| cycle_36 | 2 | 18 | 18 | 2 exact | [3,3] | 0.840 | 3.00, 5.00 | 40 |
| grid_6x6_torus | 4 | 6 | 6 | [4,10] | [5,8] | 1.379 | 5.00, 13.00 | 60 |
| tree_36 | 3 | 9 | 5 | 1 exact | [5,7] | 1.096 | 2.94, 5.72 | 118 |
| random_4reg_36_r0 | 4 | 4 | 4 | [4,13] | [7,10] | 1.653 | 5.00, 15.72 | 102 |
| random_4reg_36_r1 | 4 | 4 | 4 | [4,12] | [7,10] | 1.643 | 5.00, 15.61 | 116 |
| rewired_grid_36_r0 | 4 | 5 | 4 | [4,11] | [7,10] | 1.536 | 5.00, 14.50 | 118 |
| rewired_grid_36_r1 | 4 | 5 | 4 | [4,12] | [7,10] | 1.558 | 5.00, 14.72 | 106 |
| random_layered_36_r0/r1 | — | — | — | — | — | — | — | 121 / 127 |

Key facts: all four 4-regular families share degree sequence `4^36`; the grid has radius 6 while random/rewired have radius 4 and diameter 4–5, yet their doubling lower bound (7) exceeds the grid's (5) and their pre-saturation ball growth at r=2 is faster (15.6–15.7 vs 13.0). The tree has radius 5 and low separator (1) but its growth/doubling proxies differ from the grid. `star_16`/`complete_16` (out of budget) have diameter 2/1 and λ=16: low diameter with unbounded density is not dimension. `random_layered` has no supplied metric.

### Causal invariant comparison (parity vs majority)

| family | parity eff/syn coverage | parity transitivity violations | parity eff closure width / syn width | majority direct eff frac | majority eff/syn coverage | majority eff width / syn width |
|---|---:|---:|---|---:|---:|---|
| path_36 | 0.625678 | 0.466667 | 36 / 36 | 0.312668 | 0.164256 | 152 / 36 |
| cycle_36 | 0.632653 | 0.457447 | 36 / 36 | 0.335979 | 0.161706 | 159 / 36 |
| grid_6x6_torus | 0.375221 | 0.582555 | 36 / 36 | 0.092857 | 0.029597 | 239 / 36 |
| tree_36 | 0.632555 | 0.441016 | 36 / 36 | 0.350404 | 0.112280 | 78 / 36 |
| random_4reg_36_r0 | 0.591212 | 0.485808 | 36 / 36 | 0.150000 | 0.053898 | 200 / 36 |
| rewired_grid_36_r0 | 0.583489 | 0.480151 | 36 / 36 | 0.202381 | 0.067998 | 184 / 36 |
| random_layered_36_r0 | 0.577823 | 0.498124 | 37 / 37 | 0.092857 | 0.011437 | 242 / 37 |

- Parity has direct effective fraction exactly `1.0` for every realized slot of every family (syntactic and local effective coincide), yet multi-step cancellation is strong: effective/syntactic coverage is `0.375` on the grid vs `0.63` on path/cycle/tree; transitivity violations range `0.44–0.58` (random layered `0.50`). Local arity therefore does not identify geometry or global effective influence.
- Majority has context-shielded direct effective fraction `< 1` (0.093 on grid, 0.35 on tree, 0.31 on path) and its effective relation is transitive in these runs (`closure = direct`, 0 violations); its effective closure is much sparser than the syntactic poset (width 239 vs 36 on grid), showing effective dependence need not be transitive or dense.
- Syntactic depth is `T−1 = 7` for all families; effective longest chain depth is `7` for all spatial families under parity, while majority drops to `2/4` on random layered fabrics (`0.0` violations; closure poset width up to 242). Width of the *syntactic* fabric is 36/37 across all families (same-layer antichain), so causal depth/width alone do not recover topology.

### Exact small controls (N = 16)

| control | balanced separator exact | diam | rad | λ exact | overlap edge F1 | predicted / target |
|---|---:|---:|---:|---:|---:|---|
| path_16 | 1 | 15 | 8 | 3 | 1.0 | 1d_ordered / 1d_ordered |
| cycle_16 | 2 | 8 | 8 | 3 | 1.0 | 1d_ordered / 1d_ordered |
| grid_4x4_torus | 6 | 4 | 4 | 5 | 0.5714 | low_diameter / 2d_grid |
| tree_16 | 1 | 7 | 4 | 5 | 1.0 | tree / tree |
| random_4reg_16_r0 | 5 | 3 | 3 | 5 | 0.7711 | low_diameter / low_diameter |
| rewired_grid_16_r0 | 5 | 3 | 2 | 5 | 0.8101 | low_diameter / low_diameter |
| star_16 | 1 | 2 | 1 | 16 | 1.0 | out_of_budget / out_of_budget |
| complete_16 | 8 | 1 | 1 | 16 | 1.0 | out_of_budget / out_of_budget |

Exact identities/controls verified in code:
- `C4 × C4` torus (the 4×4 toroidal grid) is **exactly the 4-cube Q4**: explicit Gray-code isomorphism `(i,j) ↦ gray(i) | gray(j)<<2`; edges preserved, bijection true. Hence its overlap graph is 10-regular and the 8-regular `2d_grid` rule classifies it `low_diameter` (honest boundary miss, not a bug). The grid F1 = 2/3 (overlap degree 8 = 4 true + 4 false diagonal) is the 6×6 case.
- Majority with self tie-break degenerates on degree-1 vertices (closed-neighbourhood size `m=2`): syntactic support is self-only (`mask 1`), so a seeded 1 at a path endpoint persists (8 defect events, final-layer defect 1), whereas on a cycle the same seed dies immediately (1 defect event, final 0). For `m=3,4,5` all slots are syntactically essential.
- The 4×4 torus exact separator is 6; path/tree/star 1; cycle 2; complete 8; `random_4reg_16` and `rewired_grid_16` both 5. All small separators and doubling covers are exact.
- Zero background control: 0 defect events for both rules on every family (exact).

### Reconstruction accuracy

- Anonymous observer: rank reconstruction is exact for all 18 families (all graded, layer size N).
- Main N=36 topology-class accuracy: **1.0 (10/10)** with fixed declared rules (not blinded): path/cycle → `1d_ordered`; 6×6 torus → `2d_grid`; tree → `tree`; random/rewired → `low_diameter`; random layered → `nonstationary`.
- Overlap edge recovery F1: path/cycle/tree **1.0**; grid 6×6 **0.666667** (perfect recall, 50% precision due to diagonal common-neighbour edges); random 4-regular **0.9114 / 0.9351**; rewired grid **0.8675 / 0.8834**; random layered not scorable (no stationary graph) but identified by nonstationary signatures (7 rank layers have different overlap degree sequences; e.g. r0 edge counts vary 76–99).
- Small boundary: `grid_4x4_torus` predicted `low_diameter` (target `2d_grid`), exact Q4 identity; random/rewired small controls F1 0.771/0.810.

### Forced vs supplied geometry

1. **Matched local budget does not force dimension.** All main graph families have `b=1`, max degree `≤4`, fan-in `≤5`, same rule and `T=8`, yet realize the same parity boundary task with causal gather depth (radius) ranging from 4 (random/rewired) to 5 (tree), 6 (grid), 18 (cycle/path) — all bounded resources, different geometries. A centralized event with fan-in 36 computes the same parity at depth 1 with no geometry (out-of-budget control).
2. **What is supplied.** The graph metric, degree sequence, separator, doubling and growth proxies are supplied by the spatial skeleton (or computed from it); they are not derived from boundary behavior. T2's non-forcing propositions apply: topology/dimension are not recoverable from boundary behavior, and subdivision/gadgets change cover-graph geometry while preserving behavior.
3. **What is conditionally forced.** Given a supplied metric with density `M` and doubling constant `λ`, the depth–volume inequality `n ≤ M λ^{⌈log2 t⌉}` holds for every main graph row (verified; e.g. grid `t=6`, `M=5`, `λ_upper=8`, RHS 2560; path `t=18`, RHS 729; random `t=4`, RHS 500). The cylinder/cone lower bound from local fan-in alone is only `t ≥ 3` for all families `n=36`, `M=5`, so topology, not local budget, sets the actual depth 4–18. Bounded degree + low diameter does not force bounded doubling: random/rewired have diameter 4–5 with λ lower bound 7 vs grid's 5.
4. **Exact reconstruction boundary.** Overlap reconstruction is exact on triangle/4-cycle-free skeletons (tree, path, cycle), loses precision on grids due to 4-cycle common-neighbour ambiguity (F1 2/3), and detects nonstationarity in random layered fabrics. The 4×4 torus = Q4 identity shows a finite grid skeleton can be the same graph as a low-diameter hypercube, so a finite "grid" label is representation-dependent.

## Limits

- Finite `N=16/36`, `T=8`; doubling/separator/growth values for `N=36` are bounds/proxies, not exact asymptotic invariants; growth slope uses only pre-saturation radii (often 1–2 points; `None` when too few).
- One pseudorandom initial condition per family/rule (seeded and recorded); realized effective fractions and transitivity violations are orbit-dependent, not uniform-context averages. Majority/parity results are not claimed for other rules or backgrounds.
- Defect counts use a supplied all-zero background and a supplied seed vertex; they are not intrinsic object detection.
- The fixed reconstruction classifier was written by the same worker (not blinded); accuracy 10/10 is descriptive on constructed families, not a generalization claim. Overlap graphs are a deliberate low-information reconstruction; richer observers or ordered ports could do better.
- No claim about Lorentzian geometry, curvature, physical spacetime, quantum gravity, or novelty. Primary-source definitions used are cited below; the elementary cone/cut/degree bounds are from Wave-2 T2, not claimed new.

## Prior art / primary sources (evidence labels)

- **[P] Gupta, Krauthgamer, Lee (2003)**, *Bounded Geometries, Fractals, and Low-Distortion Embeddings*, FOCS 2003. Fetched PDF (`https://homes.cs.washington.edu/~jrl/papers/pdf/ass-focs.pdf`): p. 1 definition "doubling constant … smallest λ such that every ball in X can be covered by λ balls of half the radius. The doubling dimension of X is then defined as dim(X)=log2 λ"; p. 3 equivalent diameter-2r formulation; pp. 1–2 bounded growth related to Assouad. (Internal Wave-2 T2 note records Proposition 1.2 and local density pp. 3–4.)
- **[P in Wave-2 T2; metadata verified here, PDF fetch failed in this session]** Linial, London, Rabinovich (1995), *The geometry of graphs and some of its algorithmic applications*, Combinatorica 15(2):215–245, DOI 10.1007/BF01200757. Wave-2 T2 primary reading records Proposition 5.5 p. 14 (degree ≤3^d−1), Lemma 5.6 p. 14 (diameter), Theorem 6.1 p. 16 (balanced separators), Proposition 4.2 p. 12 (constant-degree expander distortion Ω(log n)); used only as conditional supplied-metric context. Search confirmed metadata; the HUJI PDF fetch failed here, so page-level claims are attributed to the Wave-2 T2 reading, not re-verified in this session.
- **[P in Wave-2 T2]** Linial (1992), *Locality in Distributed Graph Algorithms*, SIAM J. Comput. 21(1):193–201, DOI 10.1137/0221015 (locality/radius observation p. 194; lower bounds pp. 195–198). Used as prior context for depth-as-radius.
- **Internal prior-wave primary evidence consulted:** Wave-2 T2 `notes/computation_as_spacetime/wave2/T2_resource_forcing_geometry.md` (Prop. 2.1–2.4, Thm 3.1, Thm 4.1 depth–volume–doubling, Prop. 4.3 independence table); Wave-2 L1 (`L1_ca_spacetime/README.md`, Rule 90/110 syntactic vs effective dependence, cancellations); Wave-2 L3 (`L3_objects_gliders/README.md`, supplied background-relative defects, object criteria ambiguity); Wave-2 L5 (`L5_blinded/REPORT.md`, realized-orbit under-determination, negative controls, ordered-port caveat). No novelty is claimed for the laboratory constructs; this lane's contribution is the exact matched-budget comparison and its boundary controls.
