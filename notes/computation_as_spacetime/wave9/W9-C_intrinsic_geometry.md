# W9-C — Interventional fault-tolerant access forces an intrinsic cycle-rank bound; fault-local observation cannot force topology

*Wave-9 lane W9-C. Written from `DIRECTION.md`, `notes/computation_as_spacetime/wave9/WAVE9_BRIEF.md`, W8-C (`W8-C_task_language_geometry.md`), W7-B (`W7-B_realization_fibers_nonforcing.md`), and W6-C/W5 T13 as cited through those notes. New files only: this note and `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/` (`w9c_intrinsic_geometry.py`, `tests/test_w9c_intrinsic_geometry.py`, `results.json`, `README.md`). No prior file edited; no commit (Wave-9 brief).*

**Evidence labels.** **[P]** primary source (cited via prior notes); **[I]** inherited internal result; **[H]** proved here; **[E]** exact finite computation in the W9-C lab (`results.json`, 26/26 producer checks, 8 independent tests); **[D]** formulation judgment; **[B]** boundary/counterexample; **[O]** open.

**Audit-fix note.** This note was corrected in the Wave-9 audit-fixes pass for adversarial findings E1, E4, E5 and G5: `RFT_edge` now explicitly requires finite path existence (excluding the vacuous literal extended-real reading at `R=∞`), with the single-edge counterexample recorded; the theta `V` arithmetic is corrected to `V=f+3`; the global `S=V\{a}` sharpness remark is qualified to `f=1` (where the 2-path theta graph is sharp) and `f≥2`; and the `C6`/`2C3` anonymous-view wording is restricted to degree/radius-0 data. See `W9_AUDIT_FIXES.md`.

---

## 0. Orientation record (per `AGENTS.md` and `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, sustained, generative computation, and which global spacetime structures are compatible with local computational relationships? This lane advances the W8-C task-language classification (`ℒ_T`) on the intrinsic-geometry frontier: does any task clause force a representation-invariant intrinsic topological property without naming topology, supplying a metric, access/decoder or an interface pattern? It installs no metric, dimension, curvature, global clock, lattice, observer frame, or physical claim.
2. **Alternatives and assumptions held open.** We keep the fiber schema `(𝔅, ℜ, R, Obs, c)` of W7-B/W8-C. Realizations here are finite simple undirected graph causal fabrics `G=(V,E)` (causal step = edge), with supplied interface coordinates: anchor `a`, source set `S`, fault budget `f`, radius `R`, and cardinality/degree budget `(N, Δ_max)`. We compare: (i) static six-stratum `ℒ_T` (W8-C); (ii) an **interventional** clause universally quantified over single-fault worlds (edge deletion); (iii) a broader **fault-local anonymous observation** class querying the local view data of every fault world but not global reachability. The target invariant `β₁ = |E|−|V|+c` is the first Betti number of the graph 1-complex; it is invariant under graph isomorphism and edge subdivision (homeomorphism of the 1-complex), hence representation-invariant in the declared graph-presentation class. `β₁` is *not* a spatial dimension.
3. **What counts as advance / boundary / failure.** Advance: an exact, non-supplied positive forcing of a refinement-invariant intrinsic topological bound (`β₁ ≥ f` and bridgeless anchor–source connectivity from `f`-fault-tolerant causal reachability), plus an exact no-go for the broader fault-local observation class (identical fault-local data with different component count and `β₁`). Boundary: static Access under a saturated source budget already forces connectedness (an edge case of W8-C Theorem 3(i)); vertex-fault (rather than edge-fault) resilience does not force a cycle because adjacent anchor/source has no deletable internal vertex. Failure: calling a supplied metric/template/decoder emergent, claiming `β₁`/connectivity is a spatial metric value, or claiming the fault-local no-go for anchored/interface observations (not proved here).
4. **Avoiding proxy progress.** The load-bearing outputs are Theorem A (positive intrinsic topological forcing outside static `ℒ_T`), the exact edge-fault/vertex-fault boundary, and Theorem B (exact no-go for a strictly broader fault-local class). The `26/26` checks and 7 tests are witnesses for the finite models, not progress in themselves.
5. **Unresolved questions and redirection.** W8-C open item 2 asked whether any clause without access/pattern/naming can force a refinement-invariant intrinsic topological value. Answer in part: *interventional* fault-tolerant access does force an intrinsic topological **bound** (`β₁≥f`, 2-edge-connectivity; exact value not forced), whereas fault-local anonymous observation of all fault worlds cannot force even connectedness or `β₁≥1`. The remaining open frontier is a general classification of interventional/robustness task languages beyond the single-clause `RFT_edge`, including higher-connectivity/layered-event and non-graph carriers.

---

## 1. Baseline in W8-C and the exact gap

W8-C Theorem 3(i) proves for the static access clause `Access(a,S,n,b,R)` that every realization has at least `⌈n/b⌉` distinct source vertices inside `B_G(a,R)`. W8-C §4.1(iv) summarizes: “`Access` forces an inequality, never constancy of a metric/topological value.” Two exact qualifications are needed.

**(a) Static-access saturation edge case (budget/interface pinning) `[H]`.** If the budget and interface pin `|V| ≤ ⌈n/b⌉` (equivalently `S=V\{a}` with `n=N, b=1`, and no extra unreachable vertex), Theorem 3(i) gives `B_G(a,R) ⊇ V`, so every vertex is within `R` of `a`. Hence the static clause forces `c(G)=1` (connected) and `diam(G) ≤ 2R` — a topological **value** and a metric bound, both obtained by interface saturation (`S=V`) plus access. This is consistent with W8-C's budget-pinning caveat (the interface/budget supplies `S=V`), but its unqualified “never constancy” sentence must be read with `|V| > ⌈n/b⌉` or an open source set. Lab: `static_access_examples`: `RFT(C6, f=0, S={1..5}, R=5)=true`; `RFT(2C3, f=0, S={1..5}, R=5)=false`, with both graphs 2-regular `N=6` and identical degree-count/radius-0 anonymous data (both are 2-regular on 6 vertices). Their rooted induced radius-1 (Hanf ball) views are *not* identical (`C3` gives triangle balls, `C6` gives path balls); only the degree-count/radius-0 data (and portless unfolding views) coincide. `[E]`

**(b) What static `ℒ_T` still cannot do.** Static V/VC/H/R/A/P clauses force no intrinsic topological **bound** beyond consequences of supplied local data/interface saturation, and W8-C's only intrinsic positive inequalities were graph-metric doubling (presentation-relative: changes under subdivision) and order dimension (pattern-supplied). The new ingredient here is a clause quantified over **fault intervention worlds**, not a static observation of one carrier.

---

## 2. Interventional edge-fault-tolerant access: positive intrinsic topological forcing

### 2.1 Declarations

- **Realization class `ℜ_f`:** finite simple undirected graphs `G=(V,E)` (possibly disconnected unless stated), with supplied anchor `a∈V`, nonempty source set `S⊆V\{a}`, max-degree budget `Δ_max`, fault budget `f∈ℕ`, radius cap `R∈ℕ∪{∞}`. No metric `d`, density `M`, supplied doubling `δ`, template, decoder, or interface pattern is supplied. `N=|V|`, `Δ_max` are resource/interface coordinates.
- **Clause `RFT_edge(a,S,f,R)`:** for every edge set `F⊆E` with `|F|≤f` and every `s∈S`, there exists a **finite** `a–s` path in `G−F` of length at most `R`; equivalently, `dist_{G−F}(a,s)<∞` and `dist_{G−F}(a,s)≤R`.
  Reading: causal steps (edges) may be deleted by an adversarial fault of budget `f`; every source must still reach the anchor by a finite path of at most `R` causal steps. The clause names no topology, cycle, metric, or doubling. It is an operational access/reachability clause over fault worlds, not a clause of W8-C's static `ℒ_T`. **Convention on `R=∞`.** `RFT_edge` requires path existence in every fault world, not merely the extended-real inequality `dist≤R`. Under the literal extended-real convention with `dist_{G−F}(a,s)=∞` for disconnected pairs, `dist≤∞` is automatic and `R=∞` would make the clause vacuous; that reading is excluded. Counterexample to the literal reading: the single edge `a—s`, `f=1`, `S={s}`, `R=∞`; after deleting the edge `dist=∞≤∞` holds literally, but `β₁=0<f` and there is only one edge-disjoint `a–s` path, so the literal `R=∞` clause would make Theorem A false. Under the path-existence definition the single edge fails `RFT_edge` for `f=1`, and Theorem A holds for all `R∈ℕ∪{∞}`.

### 2.2 Theorem A (forced intrinsic topological bound) `[H]`

Let `G∈ℜ_f`, `S≠∅`, `f≥1`, and suppose `G ⊨ RFT_edge(a,S,f,R)` for `R∈ℕ∪{∞}` under the path-existence definition of §2.1 (the literal extended-real reading `dist≤∞` is excluded by the single-edge counterexample there).

1. **For every `s∈S`, there are `f+1` edge-disjoint `a–s` paths in `G`.** Hence `a` and `s` lie in the same 2-edge-connected (bridgeless) block; no edge separates `a` from `S`; and every edge cut separating `a` from `s` has size at least `f+1`.
2. **Cycle-rank lower bound:** `β₁(G) ≥ f`. If `S=V\{a}`, then `c(G)=1` (connected), `G` is `(f+1)`-edge-connected (global edge connectivity `λ(G)≥f+1`), and `β₁(G) ≥ f`.
3. **Sharpness of the bound.** For `S={s}` and `f≥1`, the theta graph with `f+1` internally vertex-disjoint length-2 `a–s` paths has `β₁=f` and satisfies `RFT_edge(a,{s},f,2)` (deleting at most `f` edges leaves one `a–s` path of length 2). For the global source set `S=V\{a}`:
   - When `f=1`, the same theta graph (`f+1=2` length-2 paths) satisfies `RFT_edge(a,V\{a},1,3)` with `β₁=1=f` and `λ(G)=2=f+1`; a single edge deletion cannot disconnect an internal degree-2 vertex, so global `S=V` sharpness holds at `f=1`.
   - When `f≥2`, deleting the two edges incident to an internal degree-2 theta vertex is an allowed fault set of size `2≤f` and isolates that vertex, so the same graph fails `RFT_edge(a,V\{a},f,R)` for every `R`. The obstruction needs two edge deletions; hence the failure of the theta-graph sharpness argument for global `S=V` is qualified to `f≥2`. For `S=V` the bound `β₁≥f` and `λ(G)≥f+1` still hold.
4. **Representation invariance.** Both `β₁` and the bounded-cut/cycle-through-`(a,s)` property are invariant under graph isomorphism and under edge subdivision (including non-uniform subdivision). Thus the forced bound is intrinsic and refinement-invariant, unlike W8-C's graph-metric doubling bound (which changes under subdivision).
5. **No value or other geometry is forced.** In the fiber `RFT_edge(a=0, S={1,…,5}, f=1, R=5)` at budget `N=6`, `Δ_max≤3`, both `C6` and `K3,3` lie (also `prism`). They differ in `β₁` (`1` vs `4`), girth (`6` vs `4`), diameter (`3` vs `2`), planarity (planar vs nonplanar; the latter certified in W8-C lab and by Kuratowski), and adjacency spectrum (W8-C §2.3 records the characteristic-polynomial difference; inherited, not recomputed in this lab). Hence no topological value, planarity, metric value, or spectrum value is forced. `[E]` (lab `rft_edge_examples`, `invariants`).
6. **Subdivision check.** The 2-subdivision of `C6` is `C12` (`N=12`, `β₁=1`); the 2-subdivision of `K3,3` has `N=15`, `β₁=4`. Both satisfy `RFT_edge(a=0, S={1,…,5}, f=1, R=10)`, confirming invariance and preservation of the fibre property with scaled radius. `[E]`

*Proof.*
(1) Fix `s∈S`. First `F=∅` gives an `a–s` path. Suppose there were an edge set `F` with `|F|≤f` meeting every `a–s` path (a cut of size `≤f`); then in `G−F` we have no `a–s` path, contradicting `RFT_edge`. By the edge version of Menger's theorem (equivalently the max-flow/min-cut theorem with unit edge capacities) the minimum `a–s` edge cut has size at least `f+1`, so there exist `f+1` edge-disjoint `a–s` paths. No edge is a bridge separating `a` from `s`; deleting any single edge leaves an `a–s` path, so they lie in one 2-edge-connected block.
(2) Let `P_0,…,P_f` be `f+1` edge-disjoint `a–s` paths and let `H = ⋃_i P_i` be their union. `H` is connected. Adding the paths one at a time: after `P_0`, `H_0=P_0` has `β₁=0`; for each `i≥1`, `P_i` is edge-disjoint from `H_{i-1}` and its endpoints `a,s` already lie in the connected graph `H_{i-1}`. Adding the edges of `P_i` (and any new internal vertices) changes `β₁ = |E|−|V|+1` by `|E(P_i)| − (# new internal vertices of P_i) ≥ |E(P_i)| − (|E(P_i)|−1) = 1`: the path enters/leaves the existing connected union at least once beyond its endpoints' component, creating at least one independent cycle. Hence `β₁(H) ≥ f`, and `β₁(G) ≥ β₁(H) + (cycles in other components) ≥ f`. (Equivalently, the cycle space of `⋃P_i` has dimension ≥ `f+1−1=f`.) If `S=V\{a}`, `F=∅` makes every vertex reachable from `a`, so `c(G)=1`; every cut separating `a` from any other vertex has size ≥ `f+1`, so `λ(G)≥f+1`. For `S=V`, a cut of size ≤`f` disconnecting any vertex from `a` violates `F=∅` reachability (and cuts separating two non-anchor vertices are irrelevant to `RFT_edge`, so only `λ(G)` away from `a` is forced; for global `λ(G)` when `S=V\{a}`, any cut separating `V` into `A∋a` and `B≠∅` has `B⊆V\{a}=S`, so a source fails reachability; hence every disconnecting cut has size ≥`f+1`). ∎
(3) An `a–s` path of length 2 has 2 edges; `f+1` internally vertex-disjoint such paths use `f+1` distinct internal vertices plus `a,s`, hence `V=f+3` vertices and `E=2(f+1)` edges. Removing any `f` edges leaves at least one path intact: each removed edge lies on exactly one of the internally disjoint paths, so at most `f` of the `f+1` paths are hit (two removed edges on the same path hit fewer paths), leaving at least one intact. Thus `β₁ = E−V+1 = 2(f+1) − (f+3) + 1 = f`. For `S=V\{a}` and `f=1`, every single-edge deletion leaves the other length-2 path intact and the internal vertex on the hit path reaches `a` through `s` in at most 3 edges, so `RFT_edge(a,V\{a},1,3)` holds and `λ=2=1+1`. For `f≥2`, deleting the two edges incident to one internal vertex isolates it, so `RFT_edge(a,V\{a},f,R)` fails. ∎
(4) Graph isomorphism preserves `|E|,|V|`, components, edge connectivity and path existence. Subdividing an edge replaces it by a path of length `K`, preserving `|E|−|V|+1` (adds `K−1` edges and `K−1` vertices) and preserving edge-disjoint path counts between original vertices: any two edge-disjoint paths map to edge-disjoint subdivided paths; conversely a subdividing path cannot be split between two edge-disjoint paths because it is the unique route through its new degree-2 vertices. Hence `β₁`, cut sizes and the existence of `a–s` cycles are subdivision-invariant. ∎
(5)–(6) exact finite checks in the lab; planarity/spectrum records are inherited from W8-C's independent lab and finite spectra are recomputed from the adjacency matrices. ∎

**Necessity of edge faults (vertex-fault boundary) `[H]`/`[B]`.** If the fault budget deletes **vertices** (excluding endpoints `a,s`) instead of edges, 1-fault tolerance does *not* force a cycle: the two-vertex graph `a—s` has no deletable internal vertex, satisfies vertex-fault reachability for all `F` with `|F|≤1, a,s∉F` (only `F=∅` or `F={v}` for vertices not `a,s`), yet `β₁=0`. More generally, with vertex faults and adjacent `a,s` the direct edge survives all allowed faults. Thus the edge-fault formulation (or a non-adjacency/2-connectivity hypothesis) is load-bearing for the cycle-rank conclusion; the lab's `RFT` is deliberately the edge-fault version.

### 2.3 What this changes relative to W8-C

- W8-C's positive intrinsic results: graph-metric doubling divergence (presentation-relative) and `dim_OM` lower bound (pattern-supplied). Theorem A adds a **positive intrinsic, refinement-invariant topological lower bound** `β₁≥f` (and bridgelessness/edge-connectivity) forced by an operational causal-step-fault clause, with **no supplied metric, template, decoder, anchor-pattern or geometry naming**.
- The clause is outside static `ℒ_T`: it is a universal quantifier over intervention worlds `G−F`. No single static observation of `G` recovers `beta₁` or connectivity from the clause; the operational robustness over all `f`-edge deletions is the load-bearing content.
- The forced content is *only* an inequality/robustness class: exact values of `β₁`, connectedness when `S` is not saturated, planarity, diameter, spectrum, doubling all vary in the same fiber (`C6` vs `K3,3`). No physical dimension/curvature claim is made; `β₁` is first Betti number of the graph 1-complex.

---

## 3. Exact no-go for fault-local anonymous observation

The positive result uses global reachability over all fault worlds. Does merely *observing the local views of every single-fault world* suffice to force topology? No.

### 3.1 The broader class `ℒ_T^{FL,d,R}`

Let `N,Δ_max,f` be budget atoms and `d,R≥0`. For a finite graph `G` with at most `Δ_max` degree and `f=1`, define its **fault-local anonymous signature** `FL_{d,R}(G)` as the collection of:
- degree-count histogram (Hanf `d=0`),
- set of rooted depth-`R` unfolding views `Obs_{V,R}` and multiset `Obs_{VC,R}`,
- multiset of rooted induced radius-`d` ball isomorphism types `Obs_{H,d}`,
computed **both on `G` and on every edge-deletion world `G−F` with `|F|≤1`**, treated as a multiset over fault worlds with no fault-location or edge-identity labels. A clause in `ℒ_T^{FL,d,R}` is any Boolean combination of predicates of `FL_{d,R}(G)` and budgets `(N,Δ_max,f)`. This strictly extends W8-C's static V/VC/H observation classes by universally quantifying over a bounded fault family while remaining anonymous/local in each world; it does **not** include global reachability or designated anchors/sources.

### 3.2 Theorem B (no-go) `[H]`/`[E]`

For every `d,R≥0`, let `N` be large enough to write `N=a+b` with `a,b > 2·max(d,R)+1` (or take `C_N` with `N>2·max(d,R)+1`). Let
\[
G_1 = C_N \quad\text{(one }N\text{-cycle)},\qquad G_2 = C_a \sqcup C_b \quad\text{(two disjoint cycles)}.
\]
Then `FL_{d,R}(G_1) = FL_{d,R}(G_2)` as anonymous multisets (including all single-edge-deletion worlds), and `N,Δ_max≤2,f=1` agree, while `c(G_1)=1`, `c(G_2)=2`, `β₁(G_1)=1`, `β₁(G_2)=2`. Hence no clause of `ℒ_T^{FL,d,R}` can force connectedness, number of components, or `β₁` (nor any functional distinguishing the pair), even with the complete single-fault local observation.

*Proof of equality.* Both graphs are 2-regular; `G_i−F` for `|F|=0` is 2-regular, and for `|F|=1` deleting one edge from a cycle `C_L` gives the path `P_L` together with the intact cycles. All quantities depend only on `N,d,R`:
- **Degree counts:** base: `N` vertices of degree 2. Fault: two degree-1 endpoints and `N−2` degree-2 vertices, independent of how `N` is partitioned into cycles.
- **Unfolding views:** in any 2-regular graph every vertex has the same complete depth-`R` view type `T_R`, so `Obs_V={T_R}`, `Obs_VC` is `N` copies. After one edge deletion, in the affected path `P_L` vertices at graph distance `j<R` from an endpoint have a truncated path view type `U_j` (two vertices per `j=0,…,R−1` when `L>2R`), and all other vertices (path interior at distance `≥R`, plus all vertices of intact cycles) have type `T_R`; total copies `N−2R`. Thus the multisets are `2×U_0,…,2×U_{R−1}, (N−2R)×T_R` in both graphs. (This uses only `L>2R` for the affected cycle; all cycles `>2max(d,R)+1` satisfy it.)
- **Hanf induced `d`-balls:** for a cycle of length `L≥2d+2`, every radius-`d` induced ball is a path `P_{2d+1}` (no wrap). In the path `P_L` after deleting an edge from a cycle of length `L`, a vertex at distance `j<d` from an endpoint has induced ball `P_{d+j+1}` (two vertices per `j=0,…,d−1`), and the remaining `L−2d` vertices have `P_{2d+1}`; intact cycles of length `>2d+1` contribute all their vertices to `P_{2d+1}`, total `(L−2d)+(N−L)=N−2d`. Thus the type multiset is `2×P_{d+1}, 2×P_{d+2},…,2×P_{2d}, (N−2d)×P_{2d+1}` in both graphs (base: `N×P_{2d+1}`).
Since fault worlds are treated as an anonymous multiset and edge deletion from any edge of a cycle gives the same `P_L` type counts, the signatures are equal. ∎

**Exact finite instance `[E]`.** `N=16`, `d=2`, `R=2`, `f=1`: `G_1=C16`, `G_2=C8⊔C8`. Lab verifies `FL_{2,2}(C16)=FL_{2,2}(C8⊔C8)` exhaustively over all 16 single-edge deletions each; base `Obs_H,d=2` is `16×P5`; every fault world has `2×P3 + 2×P4 + 12×P5`; base/VC multisets and degree counts agree; `c=1` vs `2`, `β₁=1` vs `2`. Meanwhile `RFT_edge(a=0,S={1,…,15},f=1,R=15)` holds on `C16` and fails on `C8⊔C8`. Thus global fault-tolerant reachability strictly separates a pair that is identical under the full fault-local anonymous observation class. `[E]`

**Scope.** Theorem B is for anonymous fault-local observations with no anchor/source interface. It does not claim a no-go for anchored fault-local observations, which can see the anchor’s position relative to deleted edges. The budget `N` and `Δ_max=2` are fixed and identical on the pair; no asymptotic or unbounded search is involved in the proof (the general lemma is uniform in `d,R`).

---

## 4. Forced vs supplied ledger (W9-C)

| Item | Status | Evidence |
|---|---|---|
| Anchor `a`, source set `S`, fault budget `f`, radius `R`, budget `N,Δ_max` | **supplied/interface/resource coordinates** (as in W8-C `c`) | §2.1 |
| `RFT_edge(a,S,f,R)` | **operational interventional clause** requiring a finite `a–s` path in every fault world (not static `ℒ_T`, no geometry words) | §2.1 |
| Literal extended-real reading `dist_{G−F}(a,s)≤∞` with `dist=∞` for disconnected pairs | **vacuous at `R=∞`, excluded**: single edge `a—s`, `f=1`, `S={s}`, `R=∞` satisfies the literal inequality after deletion but has `β₁=0<f` and one edge-disjoint path; fails the path-existence `RFT_edge` | §2.1–§2.2 counterexample `[H]` |
| Every realization has `f+1` edge-disjoint `a–s` paths, no edge cut `≤f` separates `a` from `S`, `β₁≥f`; if `S=V\{a}`, `c(G)=1` and `λ(G)≥f+1` | **forced intrinsic topological bound**, isomorphism- and subdivision-invariant, under the path-existence definition | Theorem A `[H]`; C6/K3,3 `[E]` |
| Theta graph (`f+1=2` length-2 paths), `f=1`, `S=V\{a}` | satisfies `RFT_edge(...,1,3)`; `β₁=1=f`, `λ=2=f+1`; global sharpness holds at `f=1` | §2.2(3) `[H]`/`[E]` |
| Same theta graph, `f≥2`, `S=V\{a}` | fails `RFT_edge` (delete the 2 edges at an internal vertex); global sharpness argument fails only for `f≥2` | §2.2(3) `[H]` |
| Values of `β₁`, planarity, girth, diameter, spectrum, doubling; connectedness when `S` not saturated | **not forced** | C6 vs K3,3 same RFT fiber, differ all listed `[E]` |
| Static Access with saturated budget `|V|≤⌈n/b⌉` or `S=V\{a}` | forces `c(G)=1` and `diam≤2R` by W8-C Thm 3(i) + interface saturation (budget/interface pinning); refines W8-C §4.1(iv) wording | §1(a); C6 vs 2C3 `[E]` |
| 1-vertex-fault reachability (endpoints excluded) | **does not** force a cycle: `a—s` has `β₁=0` | §2.2 boundary `[H]` |
| Fault-local anonymous observation of `G` and all `|F|≤1` edge-deletion worlds (V/VC/H/budgets) | **cannot** force `c` or `β₁`; identical on `C16` vs `C8⊔C8` | Theorem B `[H]`/`[E]` |
| `β₁` is not spatial dimension/curvature | standing constraint | throughout |

---

## 5. Lab, commands, validation

**Files created.**
- `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/w9c_intrinsic_geometry.py` — deterministic stdlib-only producer (`int` only; writes `results.json`).
- `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py` — independent `unittest` checker (does not import producer; reconstructs graphs, invariants, edge-fault checks, unfolding views, exact rooted-ball canonicalization, fault-world signatures).
- `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/results.json` — exact finite evidence.
- `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/README.md`.
- This note.

**Commands run (exact).**
```bash
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/w9c_intrinsic_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/results.json
```

**Results.** Producer: `wrote .../results.json`, `checks: 26/26`. Independent tests: `Ran 8 tests ... OK` (new regression test covers the `R=∞` path-existence convention/single-edge counterexample, the `f=1` theta global-sharpness witness and `f=2` failure, and the `C6`/`2C3` rooted induced radius-1 (Hanf) view difference). `results.json` SHA-256 `d06f634ed1f04a4c0d35550fe1882b83d87ed9ec65b1ad3cc14ecf6e62c965c8`. Exact values: `C6` `(N=6,E=6,comp=1,β₁=1,diam=3,girth=6,bipartite=T)`, `K3,3` `(6,9,1,4,2,4,T)`, `prism` `(6,9,1,4,2,3,F)`, `P6` `(6,5,1,0,5,−,T)`, `2C3` `(6,6,2,2,−,3,F)`, `C16` `(16,16,1,1,8,16,T)`, `2C8` `(16,16,2,2,−,8,T)`; `RFT_edge(a=0,S={1..5},f=1,R=5)`: `C6,K3,3,prism` true, `P6,2C3` false; static `f=0` `C6` true, `2C3` false; 2-subdivision `C6→C12` `β₁=1`, `K3,3→15` vertices `β₁=4`, both RFT `R=10` true; fault-local signatures of `C16` and `C8⊔C8` identical at `R=2,d=2,f=1`, while `RFT(...,f=1,R=15)` separates them.

**What the lab does not show.** All graph computations are finite (`N≤16`, radius `≤2`, ball size `≤5`, all single-edge deletions). The general theorem and no-go lemma are proofs, not extrapolated from these instances. Planarity/nonplanarity and spectral differences of `C6` vs `K3,3` are cited from W8-C's certified lab and matrix invariants rather than re-certified here. No unbounded search.

---

## 6. Failures, limits, residual risks, open items

1. **Scope of positive result.** The forced intrinsic topological content is an inequality/robustness class (`β₁≥f`, `f+1` edge-disjoint paths, `λ≥f+1` when `S=V\{a}`), not a value and not a complete classification of interventional tasks. It relies on edge faults (vertex faults fail on adjacent `a,s`), on finite simple undirected graph carriers, and on the declared supplied anchor/source/fault/radius interface. The clause `RFT_edge` is the path-existence definition of §2.1: the literal extended-real reading `dist≤∞` is vacuous at `R=∞` (single-edge counterexample), and global `S=V` sharpness from the 2-path theta graph holds at `f=1`; the obstruction argument requires `f≥2`.
2. **Scope of no-go.** Theorem B covers anonymous fault-local observations over V/VC/H and budgets on graphs of max degree 2 with a fixed `N`; it does not cover anchored fault-local observations, `f≥2` local observations, or graph-metric/global reachability clauses. It does not classify all interventional task languages; arbitrary predicates still trivialize forcing (W7-B Prop. 1.2).
3. **Independence and exactness.** The no-go pair is a matched-`N`, matched-degree, matched-fault-local-observation pair; no finite check can prove the uniform lemma for all `d,R`, which is proved analytically in §3.2. The lab's rooted-ball canonicalization brute-forces permutations on balls of size `≤5`, exact for those instances.
4. **No metric/physical claim.** `β₁` is the first Betti number of a graph 1-complex; edge-connectivity/cycle rank are topological invariants, not curvature or dimension. The result is a conditional mathematical statement about declared finite realization classes, not a physical or selection claim.
5. **Open `[O]`.** A general classification of interventional/robustness clauses (beyond `RFT_edge`), the exact forced content for layered/event-order carriers and higher `f`/vertex-fault variants with non-adjacency hypotheses, and whether any interventional clause together with only non-supplied resources can force a representation-invariant *value* (rather than inequality/robustness class) remain open.

---

## 7. Manifest

- **Created:** `notes/computation_as_spacetime/wave9/W9-C_intrinsic_geometry.md` (this note).
- **Created:** `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/w9c_intrinsic_geometry.py`, `tests/test_w9c_intrinsic_geometry.py`, `results.json`, `README.md`.
- **Not modified:** any prior Wave-1–8 file, `manuscript_causal_fabric.md`, other Wave-9 lane files.
- **No commit; no staged files** (per Wave-9 brief).
- **Residual risks:** positive forcing is an inequality/robustness class with supplied anchor/source/fault/radius interface; `RFT_edge` requires finite path existence (literal `dist≤∞` at `R=∞` is vacuous and excluded); theta sharpness for `S=V\{a}` holds at `f=1` and the 2-edge-deletion obstruction only bites for `f≥2`; vertex-fault variant does not force cycles without an extra hypothesis; no-go only for anonymous fault-local observation at max degree 2/fixed `N`; general `d,R` lemma proved analytically while finite lab covers `N=16,d=R=2`; `β₁` is graph 1-complex cycle rank, not spatial dimension or curvature; no unbounded search.
