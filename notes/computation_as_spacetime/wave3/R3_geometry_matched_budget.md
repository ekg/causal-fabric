# R3 — Matched-budget geometry: grids, low-diameter graphs, trees and rewired fabrics

*Wave 3 research note, Computation as Spacetime. Evidence labels: `[E]` exact finite experiment in `experiments/computation_as_spacetime/wave3/R3_geometry/results.json`; `[H]` self-contained exact check in code; `[P]` primary source read; `[R]` secondary/prior-note record. No physical, relativity, quantum-gravity or novelty claim.*

## Orientation record (per `DIRECTION.md`)

1. **Conceptual question.** Under one matched local budget (1-bit alphabet, degree ≤4 / closed-neighbourhood fan-in ≤5, same finite rule family, same 8-layer causal template), which geometric invariants are forced by the computation, and which are supplied by the chosen spatial skeleton? This presses Wave-3 priority 5 and the `DIRECTION.md` requirement to compare geometric networks with non-geometric low-diameter networks rather than equating fast global communication with dimension.
2. **Alternatives / assumptions.** (a) Geometry is forced by bounded local resources. (b) Geometry is supplied; bounded resources force only order/cut/depth tradeoffs. (c) Low diameter ≠ dimension; bounded degree + low diameter is compatible with unbounded doubling/growth. (d) Degree-preserving rewiring and random layered fabrics break geometry while matching the budget. (e) Local arity, causal depth and width are not spatial dimension.
3. **Advance / boundary / failure.** Advance: exact comparison across 10 main families (N=36) and 8 exact small controls (N=16), with all-event intervention semantics, exact poset width by Dilworth, exact small separators/doubling covers, defect counts and an anonymous overlap reconstruction. Boundary: identical 4-regular degree sequences produce different overlap reconstruction (grid F1 2/3, random ~0.91–0.94, rewired ~0.87–0.88), cancellation, growth and separator profiles; 4×4 torus is exactly Q4. Failure: treating a supplied metric or low diameter as forced physical geometry.
4. **Avoiding proxy progress.** No single scalar measures progress; multiple independent invariants and negative/boundary controls are kept (star/complete, centralized collapse, 4×4 torus=Q4, random layered, orbit-dependent effective fractions).
5. **Unresolved.** Finite N/T only; no asymptotic dimension; overlap reconstruction is deliberately low-information and ambiguous under 4-cycles; effective fractions are realized-orbit dependent; defect counts use a supplied background; physical interpretation is out of scope.

## Construction `[E]`

`r3_geometry.py` (stdlib only, deterministic) defines the closed-neighbourhood layered fabric: events `(v,t)`, parents `(u,t−1)` for `u∈N[v]` (self first), `T=8`. Rules: `parity` (XOR) and `majority` with tie-break by the self bit. Main families N=36: path, cycle, 6×6 torus grid, complete binary tree (max deg 3), two seeds of `random_4regular` (cycle + two edge-disjoint random perfect matchings), two seeds of `rewired_grid` (240 degree-preserving 2-switches), two `random_layered` fabrics (each event takes 5 iid random parents from the previous rank). Small controls N=16: path, cycle, 4×4 torus, complete binary tree, random 4-regular, rewired 4×4 grid, star, complete. All graph families are inside the budget; star/complete are out-of-budget controls. Checked: all main graph families max degree 4; random layered fan-in 5; `C4□C4 = Q4` by explicit Gray-code isomorphism `[H]`.

## Main findings

### 1. Geometry proxies separate skeletons that share the local budget

| family | diam | radius | sep bounds | λ bounds | growth exp | ball r=2 |
|---|---:|---:|---|---|---:|---:|
| path_36 | 35 | 18 | 1 exact | [3,3] | 0.795 | 4.83 |
| cycle_36 | 18 | 18 | 2 exact | [3,3] | 0.840 | 5.00 |
| grid_6x6_torus | 6 | 6 | [4,10] | [5,8] | 1.379 | 13.00 |
| tree_36 | 9 | 5 | 1 exact | [5,7] | 1.096 | 5.72 |
| random_4reg_36_r0/r1 | 4 | 4 | [4,13]/[4,12] | [7,10] | 1.65/1.64 | 15.72/15.61 |
| rewired_grid_36_r0/r1 | 5 | 4 | [4,11]/[4,12] | [7,10] | 1.54/1.56 | 14.50/14.72 |

All four 4-regular families have identical degree sequence `4^36`, yet the grid is the slowest to saturate (radius 6, ball r=2 = 13) and has the smallest doubling lower bound (5); random/rewired are faster (radius 4, ball r=2 ≈15.6–15.7) with λ lower bound 7. The balanced-separator bounds for N=36 are lower ≥4 and upper 10 (grid) vs 11–13 (random/rewired); the slight distinction is in the heuristic upper, flagged as non-exact. Path/cycle/tree separators are exact (1/2/1 on N=36; also exact on N=16: 1/2/1/6/5/5/1/8 for path/cycle/tree/grid4x4/random/rewired/star/complete). Small exact doubling constants: path/cycle 3; grid4x4/tree/random/rewired 5; star/complete 16. Low diameter with unbounded density (star/complete: diam 2/1, λ=16) is not dimension; tree/random have diam 4–9 and λ lower 5–7, not bounded low dimension in any asymptotic sense.

**Measure qualification.** For N=36, λ is `[counting lower, greedy upper]` (not exact); growth slopes use only 1–2 pre-saturation radii and vanish (`None`) when saturation is immediate; separators are exact only when `exact_found_by_exhaustive_search` is true (path/cycle/tree), else bounds. All-ball profiles are in `results.json`.

### 2. Syntactic vs effective dependence is orbit- and topology-sensitive

- **Parity:** direct local effective fraction is exactly `1.0` for every slot in every family (parity is syntactically and locally fully sensitive), but all-event interventions reveal strong cancellation: effective/syntactic coverage is `0.3752` on the 6×6 grid, `0.63` on path/cycle/tree, `0.57–0.61` on random/rewired/layered. Transitivity violations are `0.44–0.58` on spatial families and `0.498` on random layered (fractions of eligible triples). Thus causally effective influence is not transitive and local arity does not determine global effective influence.
- **Majority (self tie-break):** context shielding gives direct effective fractions `0.093` (grid), `0.15–0.25` (random), `0.31` (path), `0.35` (tree); effective/syntactic coverage `0.012–0.164`. In all runs the effective relation is already transitive (closure pairs = direct pairs; 0 violations), and its closure poset width is much larger than syntactic width (grid 239 vs 36; path 152 vs 36; random layered 242 vs 37). Effective longest chain depth is `7` on all spatial families but drops to `2/4` on random layered.
- **Exact cross-check:** direct local effective slot count equals the number of Δt=1 changed pairs under all-event perturbation for every family/rule (checked, all true), and zero-background control yields 0 defects for both rules everywhere.

### 3. Defect/object counts relative to supplied background

With the supplied all-zero background and a single seeded `1` at vertex 0, time 0: parity defect-event counts are 23 (path), 40 (cycle), 60 (grid), 118 (tree), 102/116 (random), 106/118 (rewired), 121/127 (layered); all are a single connected defect component in this finite window, final-layer counts 6–33. Majority defects almost always die after one step (1 defect event, final 0), **except** the path endpoint where the degree-1 closed neighbourhood has size 2 and majority-with-self-tie-break reduces to identity: the seed persists for all 8 layers (8 defect events, final 1). This is an exact boundary where the syntactic rule itself degenerates at low degree. These counts are not intrinsic objects: background and seed are supplied, and alternative backgrounds change the count (Wave-2 L3 C5).

### 4. Anonymous reconstruction accuracy

Observer sees only shuffled parent lists (no coordinates, states, rule or time labels). Ranks are reconstructed exactly for all 18 families. On rank `t`, two events are linked when their parent sets at rank `t−1` share ≥2 events (overlap graph). Fixed declared classifier (not blinded): max fan-in >5 → `out_of_budget`; nonstationary overlap signature → `nonstationary`; connected overlap max degree ≤2 → `1d_ordered`; connected tree max degree ≤3 → `tree`; connected 8-regular → `2d_grid`; else `low_diameter`.

- Main N=36 topology-class accuracy **10/10** (descriptive, fixed rules).
- Edge recovery F1: path/cycle/tree **1.0**; grid 6×6 **0.6667** (recall 1, precision 0.5: 4 true + 4 diagonal false edges from 4-cycle common neighbours); random 0.911/0.935; rewired 0.867/0.883; random layered unscorable (no stationary skeleton) but flagged `nonstationary` (rank-layer overlap edge counts vary, e.g. 76–99).
- Small boundary control: 4×4 torus is exactly Q4 and its overlap graph is 10-regular, so the classifier predicts `low_diameter` against target `2d_grid` (honest miss; edge F1 0.571). This shows a finite "grid" label can coincide with a low-diameter non-grid graph; topology/dimension are not generally recoverable from causal structure alone.

## Forced vs supplied — ledger `[E]`/`[H]`

| Property | Status under matched budget | Evidence |
|---|---|---|
| Local alphabet, fan-in, rule, T | supplied by the class | declared budget |
| Causal depth T−1, syntactic width N | forced by the layered construction, not by geometry | all main fabrics have syntactic depth 7; width 36/37 |
| Parity direct local effective fraction = 1 | forced by the rule, independent of topology | exact all families |
| Global effective influence, coverage, transitivity | depends on topology and realized orbit; not forced by local budget | coverage 0.375 (grid) vs 0.63 (path/cycle/tree); violations 0.44–0.58 |
| Effective closure width / depth | depends on rule and topology | majority grid width 239 vs 36; random layered depth drops to 2/4 |
| Degree, diameter, radius, separator, doubling, growth | supplied by skeleton (and proxy-dependent); on N=36 partly bounded | tables above; random/rewired vs grid same degree sequence |
| Depth–volume–doubling `n ≤ Mλ^{⌈log2 t⌉}` | conditional on supplied metric/density/doubling; holds for all rows | grid RHS 2560 (t=6), path 729 (t=18), random 500 (t=4); cone lower bound from fan-in alone is only t≥3 |
| Gather depth / radius | topology-dependent realization of the same parity boundary task under same local budget | radius 4–18; centralized fan-in-36 control depth 1 outside budget |
| Topology/dimension recoverability | partial: exact on trees/paths/cycles, ambiguous under 4-cycles, detects nonstationarity | F1 1.0 vs 0.667; Q4 boundary; random layered nonstationary |
| Physical Lorentzian geometry / curvature | not established; out of scope | no claim |

**Synthesis.** The matched local budget forces order/depth/width bounds and local sensitivity patterns, but does not force dimension or topology: 4-regular grids, random and rewired graphs, trees and paths all realize the same parity boundary task within the budget with different radii (4–18) and different separator/doubling/growth profiles. Geometry becomes a forcing constraint only when a metric/density/doubling bound is *supplied*: then the depth–volume–doubling inequality (Wave-2 T2 Thm 4.1) holds, and low diameter without bounded density/doubling (star, complete, finite low-diameter graphs) does not imply bounded dimension. The anonymous reconstruction shows what is recoverable from the fabric alone: degrees/ranks everywhere, exact skeleton on tree/path/cycle, but only partial and ambiguous structure on 4-cycle-rich grids and no stationary skeleton for random layered fabrics.

## Limits and open questions

- Finite N=16/36, T=8; no asymptotic limit; growth slopes and N=36 doubling/separator values are explicit proxies/bounds.
- One seeded random initial condition per family/rule; effective fractions are realized-orbit dependent and majority/parity behavior is not claimed for other rules/backgrounds.
- The classifier and overlap reconstruction were designed by the same worker (not blinded); 10/10 accuracy is descriptive on constructed families.
- Whether a sharper intrinsic separation theorem exists between "supplied geometry forcing depth" and "low-diameter non-geometric realization" under a *uniform* finite rule description (rather than fixed T/N) remains open, as does recovery of dimension from richer observer interfaces than overlap graphs.

## Sources checked

- **[P]** A. Gupta, R. Krauthgamer, J. R. Lee, *Bounded Geometries, Fractals, and Low-Distortion Embeddings*, FOCS 2003. Fetched PDF `https://homes.cs.washington.edu/~jrl/papers/pdf/ass-focs.pdf`: p. 1 doubling constant/dimension definition ("smallest λ such that every ball in X can be covered by λ balls of half the radius; dim(X)=log2 λ"), p. 3 diameter-2r formulation, pp. 1–2 bounded growth relation. Used to define the finite doubling proxy; no theorem of this lane is attributed to it beyond the definition.
- **[P in Wave-2 T2; metadata confirmed, PDF fetch failed here]** N. Linial, E. London, Y. Rabinovich, *The geometry of graphs and some of its algorithmic applications*, Combinatorica 15(2):215–245 (1995), DOI 10.1007/BF01200757. Wave-2 T2 primary reading records Prop. 5.5 p. 14, Lemma 5.6 p. 14, Thm 6.1 p. 16, Prop. 4.2 p. 12; cited as conditional supplied-metric/expander context only.
- **Prior internal primary work:** Wave-2 T2 `T2_resource_forcing_geometry.md` (Prop. 2.1–2.4 non-forcing; Thm 3.1 cone; Thm 3.2 cut; Thm 4.1 depth–volume–doubling; Prop. 4.3 independence), Wave-2 L1 (Rule 90/110 syntactic vs effective cancellation), Wave-2 L3 (supplied background-relative defects and object-criteria ambiguity), Wave-2 L5 (realized-orbit under-determination, negative controls, ordered-port caveat). No novelty is claimed for the elementary proxies or constructions; this lane's contribution is the exact matched-budget comparison and boundary controls.
