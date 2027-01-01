# Round 3 B6 — Geometry necessity bounds under local resource constraints

*Round 3 Program B, worker B6. Governing vision: `DIRECTION.md`.*
*Note: `notes/spontaneous_organization/round3/B6_geometry_necessity_bounds.md`.*

Self-contained exact finite calibration lane. Standard library only. No
clock, metric, lattice, dimension, curvature, quantum, gravity, agency or
evolutionary-selection claim is made; all graphs are declared potential
adjacency specializations and all values are finite exact integers or exact
rationals.

## What is here

| file | role |
|---|---|
| `b6_core.py` | graph constructors and exact invariants; spanning trees; realized-subgraph diameter/register frontier; k-vertex-connectivity register minima; endogenous one-site-write link-register world (exact BFS + monotone-DP repair table); complete5 same-cost break-repair counterexample; executable constructive-distance BFS, prop-only BFS and live-source helpers (`live_source_set`, `live_source_min_graph_distance`); both complete5 damaged P5 examples (unique live source 4/4/2; live sites {0,3} graph 0->4=4 vs prop 1 via `prop:9:4`); exact interleaved reset-recovery Dijkstra (exact restoration vs organization-predicate recovery); direct/relay observation worlds with exact product-BFS trace equivalence and executable propagation distance; exact rational maintenance chain and linear solver |
| `b6_study.py` | runs S1–S6 and writes `data/results.json` (including `constructive_distance_vs_realized_distance.live_source_set_counterexample` and corrected equality conditions) |
| `verify_b6.py` | independent recomputation (own BFS/Bareiss determinant/subgraph enumeration/tuple-state endogenous and counterexample BFS/own product BFS/own 0-1 BFS executable propagation/own tuple-state constructive-distance, live-source-set counterexample and reset-recovery Dijkstra/own Fraction solve with residual assertions/own degree and Moore-scope check) and 33 tamper probes; writes `data/verification.json` |
| `test_b6.py` | 16 pytest contract tests |
| `data/results.json` | exact results |
| `data/verification.json` | verifier output |

## Reproduction (from this directory)

```
python3 b6_study.py
python3 verify_b6.py
python3 -m pytest -q test_b6.py
```

## Exact headline results

- **Endogenous formation identity.** From one live seed, reaching all `n`
  live signal sites with a connected *realized* register graph costs exactly
  `2(n-1)` one-site writes in every connected supplied world; the number of
  optimal goal states equals the number of spanning trees `tau(G)` (exact BFS:
  n=5/6 worlds; e.g. path6 1, cycle6 6, grid2x3 15, K3,3 81, complete5 125).
- **Maintenance identity (exact restoration vs predicate recovery).** With a
  register per supplied edge and interleaved single-bit resets leaving a live
  signal enabler, **exact restoration** of a goal state with `e` realized
  registers costs exactly `n + e` writes (every one of the `n` signals and `e`
  registers rewritten after its last reset); minimum `e = n-1` gives `2n-1`
  writes (15 at n=8), attained in every connected world. **Recovery to the
  organization predicate `O`** instead has lower bound `n + (n-1) = 2n-1`
  regardless of `e >= n-1` and can be strictly cheaper than exact restoration:
  on the five-site cycle (`n=e=5`, ten initially live bits) exact search gives
  **10** writes for exact restoration but **9** for `O` recovery (5 signal
  propagations + 4 register reinstalls). The two coincide at `e=n-1` (spanning
  tree). Exact-restoration full-reset count is idle in shape (diameter, degree,
  boundary); single-register-break repair is not (next bullet).
- **Effective/constructive vs realized distance (live source set + installs).**
  Effective propagation distance is measured from the current live source set
  `L(s) = {u: live_u=1}` (any live source may enable propagation), not from a
  source-specific graph distance alone. With registers frozen,
  `D_prop(s,v) = min_{u in L(s)} d_H(u,v)`; with installs enabled,
  `D_cons(s,v) <= D_prop(s,v) <= d_H(u0,v)` for every `u0 in L(s)`.
  Equality with source-specific `d_H(u0,v)` requires `u0` to be a nearest live
  source (e.g. `L(s)={u0}`); equality of the executable constructive distance
  additionally requires no install shortcut (sufficient: frozen registers /
  prop-only alphabet). Two reachable damaged complete5 path examples (same
  five-register cycle with register 3 / edge (0,4) broken, realized path `P5`):
  (i) unique live source `{0}` (sites 1–4 dead): graph distance `d_H(0,4)=4`,
  frozen prop-only distance 4, executable constructive distance **2** via
  `install:3, prop:3:4`; (ii) live sites `{0,3}` (only sites 1,2,4 dead):
  `d_H(0,4)=4` but `prop:9:4` (edge (3,4) already installed, live site 3)
  makes site 4 live in **1** propagation, so frozen prop-only and executable
  constructive distance are both **1**. Frozen registers alone are insufficient;
  they do not determine the state-level distance without `L(s)`. The
  diameter/register frontier and Hamiltonian-path diameters below are all-pairs
  graph-metric diameters of the frozen-register realized subgraph.
- **Writable-damage boundary and same-cost counterexample.** On a canonical
  spanning-tree realization: single kill = 1, single tree-register break = 1,
  pair kill = 2, break all tree registers = `n-1`; killing all sites is
  unreachable (no live enabler), identical across path/cycle/grid/star/K3,3/
  complete (n=5/6). Not universal over all realizations: on complete5, two
  reachable five-register goal states, both constructed in exactly 9 events
  from one live seed, require 0 vs 1 repair events after breaking supplied
  edge (3,4) — the edge lies on a cycle in one (non-bridge, `O` still holds)
  and is a bridge in the other (`O` disconnects). Geometry is not universally
  idle under writable damage.
- **Exact diameter/register frontier (n=8).** Frozen-register realized-subgraph
  diameters for `H <= G`:
  path8 cannot beat diam 7; cycle8 7->4 costs 8 registers; grid2x4 5->4 costs
  8; cube_Q3 5->4->3 costs 8 then 9; wagner_M8 4->3->2 costs 9 then all 12;
  star8 diam 2 at 7; complete8 diam 2 at 7 and diam 1 only at 28. Path8,
  cycle8, grid2x4 and cube_Q3 (supplied diam 7,4,4,3) cannot reach diameter 2
  at any budget by subgraph monotonicity. This is not a blanket bounded-degree
  exclusion: wagner_M8 is also bounded-degree (max degree 3) and realizes
  diameter 2 at all 12 registers; the Moore bound $M_{3,2}=10 \ge 8$ permits
  this, so degree alone does not exclude diameter 2.
- **Fault tolerance.** `k` blocked sites require realized `kappa(H) >= k+1`;
  exact minima (n=8): `kappa>=2` costs 8 registers in cycle/grid/cube/Wagner/
  complete, impossible in path/star; `kappa>=3` costs all 12 in cube/Wagner or
  12 in complete8, impossible in cycle/grid/path/star.
- **Layer separation.** Same supplied -> different realized (grid2x4 7 vs 8
  registers, frozen-register diameters 5 vs 4; exact restoration 15 vs 16,
  predicate recovery 15 in both). Same realized P8 (7 registers, frozen-register
  diameter 7, 15 exact-restoration writes/cycle = predicate recovery at e=n-1)
  in 6 of 7 n=8 worlds (supplied diam 7,4,4,1,3,2; kappa 1,2,2,7,3,3). Direct vs
  relay worlds are trace-equivalent for all finite words at reads {0,2} with
  actions {pulse,reset1,toggle} (relation size 6) but need 1 vs 2 registers, 3
  vs 5 raw events per pulse, executable propagation distance 0->2 of 1 vs 2
  (exact 0-1 BFS over link-install and propagation events; potential hop is 1
  vs 2). Reachability and maintenance are computed from the raw transition
  system: direct all-live is unreachable (max reachable live support 3 bits,
  computed exact-restoration interleaved reset cycle 3 writes); relay all-live
  is reachable (5 live bits, computed exact-restoration interleaved reset cycle
  5 writes). An extra supplied-
  but-unwritable link is unobservable (relation 6) and drops potential hop
  0->2 from 2 to 1 while executable propagation stays 2.
- **Maintenance capacity (exact chain).** Interior drift `D(k)=1-pk-p^k`
  (`1<=k<M`), `D(M)=1-pM-p^M-(1-p)^M`; capacity `k_cap(p)=max{k:pk+p^k<1}`
  (3,5,9,19 for p=1/4,1/6,1/10,1/20); absorption a.s. with finite exact
  expected time for every finite M; lifetimes depend only on `M=n+e`, strictly
  increasing in M but saturating above capacity (p=1/10: E_15=872,209 vs
  E_36=876,714). Direction: additional registers (larger M) **lower** the
  tolerable decay probability p (threshold root of (M-1)p+p^(M-1)=1 decreases
  with M). At p=1/16 (k_cap=15), M=15 tree penultimate k=14 has D(14)>0 while
  M=20 Wagner penultimate k=19 has D(19)<0.

## Scope limits

All claims are exact only for the declared finite worlds, event family,
damage models and declared chain. No asymptotic/infinite-site claim, no
independent blinded discovery claim, no priority claim. Effective distance is
the executable constructive-event distance from the current live source set
`L(s)`; with frozen registers it is `min_{u in L(s)} d_H(u,v)`, and
source-specific equality requires a nearest live source plus no install
shortcut (complete5 examples: unique-live-source 4/4/2 and `{0,3}`-live graph
4 vs prop 1). The `n+e` maintenance identity is exact restoration, while
predicate recovery has lower bound `2n-1` (five-site cycle 9 vs 10).
Physical/quantum/gravity lifts remain conditional and unclaimed.
