# W10-F — Interventional task language beyond W9-C: monotone classification, exact robustness value, and dynamic/non-graph extension

*Wave-10 lane W10-F. Written from `DIRECTION.md`, `notes/computation_as_spacetime/wave10/WAVE10_BRIEF.md`, W9-C (`W9-C_intrinsic_geometry.md`), W8-C (`W8-C_task_language_geometry.md`), W7-B (`W7-B_realization_fibers_nonforcing.md`), and the external sources listed in §7. New files only: this note and `experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/` (`w10f_intrinsic_geometry.py`, `tests/test_w10f_intrinsic_geometry.py`, `results.json`, `README.md`). No prior file edited; no commit; no staged files.*

**Evidence labels.** **[P]** primary/textbook source read this pass with exact locator (§7); **[I]** inherited internal result from a prior note read in full this pass; **[H]** proved/re-derived here; **[E]** exact finite computation in the W10-F lab (`results.json`); **[D]** formulation judgment; **[B]** boundary/counterexample; **[O]** open.

---

## 0. Orientation record (per `AGENTS.md` and `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, sustained generative computation, and which global structures are compatible with local computational relationships and which are necessary? This lane advances the W9-C/W8-C intrinsic-geometry frontier: can an operational/interventional task force a representation-invariant intrinsic **value** (or a sharper topological/dimension invariant) without supplying metric/access/pattern/naming clauses, or what is the exact no-go/classification for a broader interventional and semantic task language including dynamic, multi-layer and non-graph carriers? No metric, dimension, curvature, global clock, lattice, observer frame, or physical substrate is installed.
2. **Alternatives and assumptions held open.** We keep the fiber schema `(𝔅,ℜ,R,Obs,c)` and the carrier/interface discipline of W7-B/W8-C. Carriers compared: (i) finite simple undirected graphs with edge-fault worlds (W9-C); (ii) finite directed/acyclic event graphs and their time-unfoldings (dynamic/multi-layer carriers); (iii) finite hypergraphs with hyperedge-fault worlds, paths alternating state vertices and hyperedges, and the Levi/incidence 1-complex as the topological carrier. Interface coordinates (anchor `a`, source set `S`, fault budget `f`, radius `R`, budgets `N,Δ_max`) remain **supplied**; no decoder, supplied metric, pattern or naming clause is added. Languages compared: single-query Boolean algebra, positive monotone conjunctions, exact-threshold (positive + negative) clauses, and the full profile-determined Boolean language.
3. **What counts as advance / boundary / failure.** Advance: an exact upward-closure/pinning analysis of when a monotone interventional task can force the cycle-rank value `β₁` (upward closure, add-edge variation, vertex-saturation as sufficient budget pinning, and the edge-maximal non-regular boundary; the general `ℒ_I^+` expressiveness/necessity question is left open), an exact positive **robustness value** forced by a two-sided interventional clause (`λ = f+1`) distinguished from a topological value, and positive extensions of W9-C's inequality to directed/time-unfolded and hypergraph carriers. Boundary: the finite obstruction pairs and exact statement that the single-query language cannot force `β₁` or planarity even with negation; exact scope limits (edge faults, supplied interface, finite carriers). Failure: claiming `β₁`/connectivity/`λ` is a spatial dimension/metric/curvature, calling a budget-pinned or extremal value task-forced geometry, or counting the `37/37` checks and 7 tests as progress.
4. **Avoiding proxy progress.** The substantive outputs are Theorem F/C (classification), Proposition E (exact robustness value vs topological value), and Theorems D/H (carrier extension). The finite enumeration and rotation-system certificates instantiate the exact hypotheses; they are not the result itself.
5. **Unresolved questions and redirection.** W9-C left open the general interventional/robustness task-language classification, higher-`f`/layered/non-graph carriers, and whether an interventional clause alone can force a representation-invariant *value*. This lane answers: (a) on connected graph carriers, vertex-saturation (`min degree = Δ_max`, budget-pinned) is a **sufficient** condition for the monotone positive language to force a `β₁` value; whether it is necessary for a positive `RFT_edge` clause is left open (general `ℒ_I^+` expressiveness), and no non-budget-pinned topological value is proved forced; (b) negation can force the intrinsic **robustness value** `λ(a,S) = f+1`, which is a cut value, not a topological/geometric value and not globally subdivision-invariant; (c) W9-C's `β₁ ≥ f` inequality extends to directed/event-DAG carriers and hypergraphs (via hypergraph Menger and the Levi graph); (d) the full Boolean profile language is exactly characterized by profile-fiber constancy, and concrete indistinguishable pairs defeat `β₁`/planarity value forcing. No representation-invariant intrinsic metric/topological/dimension *value* was found; the general classification beyond profile-determined languages and the dimension question remain `[O]`.

---

## 1. W9-C settlement and the distinctions this lane keeps explicit

W9-C Theorem A `[I]`: for finite simple undirected graph carriers with anchor `a`, nonempty `S`, edge-fault budget `f≥1`, and the path-existence clause `RFT_edge(a,S,f,R)` (“every `|F|≤f` and `s∈S` has a finite `a–s` path of length `≤R` in `G−F`”), every realization has `f+1` edge-disjoint `a–s` paths, no `a–S` edge cut of size `≤f`, and `β₁(G) ≥ f`; `S=V\{a}` also forces `c(G)=1` and `λ(G)≥f+1`. W9-C Theorem B: anonymous fault-local observations do not determine `c` or `β₁` (`C_N` vs `C_a⊔C_b`).

Three distinctions must remain explicit in everything below.

**(D1) Inequality/robustness class vs value.** W9-C forces an **inequality** `β₁≥f` and a robustness class (`f+1` edge-disjoint paths); it does not fix `β₁`, planarity, diameter, spectrum or doubling (`C6` vs `K3,3` both in `RFT_edge(a,V\{a},1,5)`; `β₁=1` vs `4`). §2–§3 below classify exactly when an interventional clause can do more.

**(D2) Robustness value vs topological value.** A two-sided clause can force an exact numerical **robustness** invariant, e.g. `λ(a,S) := min{|F| : F separates a from S}`. This is not a topological/geometric *value* even though it is intrinsic and numerical. Nullity/cycle-rank (`β₁`) and planarity remain unfixed in the same fibers (§2.4–§2.5).

**(D3) Presentation precision for `λ` vs `β₁`.** `β₁ = |E|−|V|+c` is invariant under graph isomorphism and edge subdivision (W9-C proof (4)). `a–S` minimum cut size is invariant under subdivision when `a,S` are fixed original vertices. **Global** edge-connectivity `λ(G)` is *not* subdivision-invariant: subdividing one edge creates a degree-2 vertex, so the two incident edges form a 2-cut (for any original `λ≥3`). W9-C's proof (4) wording “cut sizes … are subdivision-invariant” is correct only for cuts separating fixed original interface vertices; the global `λ≥f+1` conclusion is tied to the declared interface `S=V\{a}` (after subdivision the new vertices are new sources, so the same clause with `S=V` is a different interface). No prior file is edited; recorded here as a precision.

---

## 2. General interventional task language on graph carriers

### 2.1 Declarations

Fix `N` and `Δ_max ≤ N−1`. Let `ℜ_{N,Δ}` be finite simple graphs on the labeled vertex set `[N]` (or isomorphism classes; labeled counting is used in §2.6) with `max degree ≤ Δ_max`. An **interface signature** is a finite list `I = ((a_i,S_i,f_i,R_i))_{i∈[m]}` with `a_i∈[N]`, `∅≠S_i⊆[N]\{a_i}`, `f_i∈ℕ`, `R_i∈ℕ∪{∞}`. For each `G∈ℜ_{N,Δ}` define:

- **Atomic profile:** `Φ_I(G) := ( RFT_edge(a_i,S_i,f_i,R_i)(G) )_{i∈[m]} ∈ {0,1}^m`.
- **Positive monotone language `ℒ_I^+`:** all conjunctions/disjunctions of positive atomic clauses `RFT_edge(...)` and budget atoms (`N,Δ_max`), i.e. monotone Boolean combinations of `Φ_I(G)`.
- **Exact-threshold sublanguage:** `ℒ_I^±` adds negations of atoms.
- **Full profile language `ℒ_I`:** all Boolean combinations of atoms (equivalently all predicates of `Φ_I(G)`), budgets fixed.
- Fault model: edge deletion; the path-existence reading of `RFT_edge` is retained (literal extended-real `dist≤∞` excluded, W9-C §2.1).

### 2.2 Theorem F (exact profile-separation criterion for the full language) `[H]`

Fix `N,Δ_max` and a signature `I`, and let `θ:ℜ_{N,Δ}→𝒢` be an intrinsic functional. For a profile value `φ∈{0,1}^m` let `F_φ := {G∈ℜ_{N,Δ} : Φ_I(G)=φ}`.

1. Every clause `π∈ℒ_I` is constant on each `F_φ`; every fiber `{G : π(G)=true}` is a union of profile fibers.
2. There exists a satisfiable `π∈ℒ_I` whose fiber is nonempty and `θ`-constant **iff** there exists `φ` with `F_φ≠∅` and `|θ(F_φ)|=1`. In that case the pointwise profile clause “`Φ_I = φ`” is the forcing clause.
3. In particular, if every nonempty `F_φ` contains two graphs with different `θ`-values, **no satisfiable clause of `ℒ_I` forces `θ`** (regardless of clause length or negations).

*Proof.* (1) is immediate because `π` is a Boolean function of `Φ_I`. For (2), if `π` forces `θ` on a nonempty fiber, that fiber is `⋃_{φ∈P}F_φ` for some profile set `P`; `θ`-constancy on the union makes `θ` constant on each member `F_φ`. Conversely if `|θ(F_φ)|=1`, the predicate `Φ_I=φ` is in `ℒ_I` and forces that value. (3) is the contrapositive of (2). ∎

**Exact no-go instance `[E]`/`[H]`.** Take the single-query signature `I={(a=0,S=V\{0},f=1,R=5)}` at `N=6, Δ_max=3`. Both `C6` (`E=6, β₁=1`, planar) and `K3,3` (`E=9, β₁=4`, nonplanar) satisfy the atom (lab `rft_table` `Q1:*`). Thus the only nonempty profile fiber with `Φ=1` contains both; Theorem F(3) gives: **no clause of the full Boolean algebra with this signature forces `β₁` or planarity**, even though `RFT_edge` itself is satisfied-only-by-set-membership and the clause can use negation. This is the cheapest exact boundary: a single observed atom has two profile values (`Φ∈{0,1}`), hence at most **2** semantic fibers (both nonempty here), and the “true” fiber carries `β₁∈{1,4}` and both planarity values.

**What Theorem F does not do.** It is a relative classification: for a richer signature `I`, `Φ_I` may separate more. It converts the value-forcing question into a concrete question about the profile fibers, which §2.3–§2.5 settle for monotone and exact-threshold sublanguages.

### 2.3 Theorem C (monotone sufficient pinning for `β₁`) `[H]`/`[E]`

Let `F⊆ℜ_{N,Δ}` be the fiber of any clause in `ℒ_I^+` at fixed `(N,Δ_max)` (a positive conjunction; disjunctions give unions and the same criterion applies per union component), and assume carriers are **connected** (i.e. the clause/interface forces `c=1`; e.g. an atom with `f=0,S=V\{a}`, or any atom with `S=V\{a}`, `R∈ℕ∪{∞}` and path-existence, which forces connectedness by `F=∅`).

1. **Upward closure.** `F` is upward-closed in the edge poset: if `G∈F` and `e` is a non-edge of `G` whose addition keeps `max degree ≤ Δ_max`, then `G+e∈F`. *Proof:* every atom is `RFT_edge`: adding an edge cannot remove a path, cannot increase a distance, and cannot decrease an edge cut; each fault world `(G+e)−F` is `(G−F)` plus possibly an edge, so all atoms and their conjunctions remain true. ∎
2. **Add-edge variation.** If `G∈F` and there is a non-edge `e=uv` with `deg_G(u),deg_G(v)<Δ_max`, then `G+e∈F` and, since `G` is connected, `β₁(G+e)=β₁(G)+1`. Hence `β₁` is **not** forced on `F`.
3. **Vertex-saturation pinning.** If every `G∈F` has every vertex of degree `Δ_max` (all `Δ_max`-regular; when `Δ_max=N−1`, this is `K_N`), then `E=NΔ_max/2` is fixed by `(N,Δ_max)` and `β₁=NΔ_max/2−N+1`. This is **budget + max-degree pinning**, not task-derived topology; the clause only supplied the min-degree lower bound (via edge-disjoint paths) that meets `Δ_max`.
4. **Edge-maximality is weaker than vertex-saturation.** An upward-closed family can contain graphs that are edge-maximal under `Δ_max` yet not `Δ_max`-regular; their `β₁` need not agree with the regular value. So `Δ_max`-maximality alone does not pin `β₁`; vertex-saturation (all degrees at the cap) is a **sufficient** pinning condition. Whether every positive clause/fiber with constant `β₁` must consist of vertex-saturated graphs is left open (see the weakened Corollary below).

*Proof of (4).* Exhibited at `N=6, Δ_max=3`: take `K_4−e` on the high vertices `{0,1,2,3}` (edges `(0,1),(0,2),(0,3),(1,2),(1,3)`, missing `(2,3)`) together with the low adjacent pair `{4,5}`, attached by `4–2` and `5–3`. Its degree sequence is `(3,3,3,3,2,2)`, `E=8`, it is connected with `β₁=8−6+1=3` and `λ=2`; every non-edge is incident to a degree-3 vertex except `(4,5)`, which is already an edge, so there is no addable edge within `Δ_max=3`: the graph is edge-maximal and not 3-regular. It is an explicit member of the enumeration's `180` edge-maximal non-regular graphs, all with `E=8`, `β₁=3` (`lam2_no_addable_non_saturated=180`, `lam2_no_addable_non_saturated_by_E={8:180}`). The 3-regular `K3,3` (`E=9, β₁=4`) is also edge-maximal, and both lie in the same positive-clause fiber `RFT_edge(0,V\{0},1,6)`. (Warning: `K3,3` minus one edge is **not** edge-maximal—its degree sequence is `(2,2,3,3,3,3)` and its two degree-2 vertices are the endpoints of the deleted edge and are non-adjacent, so re-adding that edge is allowed within `Δ_max=3`; it lies among the `1410` addable graphs, not among the `180` maximal ones.) ∎

**Exact finite evidence `[E]` (exhaustive over all `2^15=32,768` labeled graphs on `N=6`; `37/37` producer checks, 7 independent tests).**

| Fiber at `N=6`, connected, `Δ_max=3` | `β₁` histogram (labeled counts) | monotone add-edge stat |
|---|---|---|
| `λ≥2` ⇔ `RFT_edge(0,V\{0},1,6)` | `{1:60, 2:720, 3:810, 4:70}` (`1660` graphs) | `1410` graphs have an allowed add-edge; `180` edge-maximal non-regular graphs all have `E=8` (`β₁=3`); `70` are 3-regular (`β₁=4`) |
| `λ≥3` ⇔ `RFT_edge(0,V\{0},2,6)` | `{4:70}` (`70` graphs) | all `70` are 3-regular: vertex-saturated, `E=9`, `β₁=4` pinned by `(N,Δ_max)+(λ≥3)` |

The `70` labeled cubic graphs split into the `60` labeled prisms and `10` labeled `K3,3`s; both are in the `λ≥3` (vertex-saturated) fiber, and prism is planar while `K3,3` is nonplanar (exact rotation-system certificates below), so even at vertex-saturation **planarity is not forced**.

**Monotone supergraph witness at `N=8, Δ_max=4`, `f=2`, `R=4` `[E]`.** `Q3` (cube; `E=12`, `β₁=5`, planar), `Q3+{0,7}` (`E=13`, `β₁=6`, max degree 4), and `K4,4` (`E=16`, `β₁=9`, nonplanar) all satisfy `RFT_edge(0,V\{0},2,4)` (verified exhaustively over all fault sets `|F|≤2`; worst post-fault distances `4`, `3`, `3`). Thus the same positive clause fiber carries `β₁∈{5,6,9}`, and `Q3→Q3+e` is the exact add-edge variation of Theorem C(2).

**Corollary (sufficient pinning; expressiveness left open).** At fixed `(N,Δ_max)` on connected carriers, vertex-saturation (`Δ_max`-regularity, or the complete graph when `Δ_max=N−1`) is a **sufficient** condition for a clause in `ℒ_I^+` to force a single `β₁` value: all degrees at the cap fix `E=NΔ_max/2` and hence `β₁=E−N+1`. The converse direction—whether every positive clause/upward-closed `RFT_edge` fiber whose `β₁` is constant must consist of vertex-saturated graphs—is **not proved**: Theorem C(1)–(4) only exhibits upward closure, add-edge variation, sufficiency of saturation, and an edge-maximal non-regular graph coexisting in a fiber. In the edge poset, an upward-closed subset consisting solely of edge-maximal graphs with a single edge count `E` has constant `β₁=E−N+1` without vertex-saturation; the `N=6, Δ_max=3, λ≥2` census has `180` edge-maximal non-regular graphs all with `E=8` (`β₁=3`), and no expressiveness lemma for `ℒ_I^+` is given that would exclude a positive `RFT_edge` clause selecting only such maximal `E=8` graphs. Nor is any non-budget-pinned topological value proved forced. Thus vertex-saturation is budget-pinned pinning; general `ℒ_I^+` expressiveness and necessity remain `[O]`. ∎

### 2.4 Exact robustness value from a two-sided clause (positive value, still not geometry) `[H]`/`[E]`

Define the **exact-threshold clause**
\[
\mathrm{Exact}\lambda(a,S,k) := \mathrm{RFT\_edge}(a,S,k-1,R=\infty)\ \wedge\ \neg\,\mathrm{RFT\_edge}(a,S,k,R=\infty)
\]
with the path-existence reading (`R=∞` means “finite path exists in every fault world”). Then:

1. `Exactλ(a,S,k)` holds iff `λ(a,S) := min{|F| : F⊆E separates a from S} = k`. *Proof:* the first conjunct gives `λ(a,S) ≥ k` (no cut of size `≤k−1`); the second gives a fault set of size `≤k` with some source unreachable, i.e. a cut of size `≤k`; hence `=k`. ∎ With `S=V\{a}` the first conjunct also gives connectivity, and the clause forces the global edge-connectivity value `λ(G)=k`. This is an **intrinsic numerical robustness value forced by an interventional clause without naming λ**, and it is a genuine positive addition relative to W9-C's inequality-only classification.
2. It is **not** a topological/geometric value: the exact-threshold fiber at `N=6, Δ_max=3, k=2` (`S=V\{0}`, `R=∞`) contains `C6` (`E=6, β₁=1, λ=2`) and the twice-subdivided diamond (`E=7, β₁=2, λ=2`); both satisfy `f=1` and fail `f=2` (lab `rft_table` `E:*`). Thus exact `λ` does not force `β₁` (nor planarity: both are planar here; planarity fails in §2.5 fiber).
3. `Exactλ` is not monotone (negation adds a “fail at k” condition), which is why Theorem C does not apply to it; the counterexample in (2) shows non-monotonicity does not rescue topological value forcing on this fiber.
4. Presentation status: `λ(a,S)` for fixed original `a,S` is isomorphism- and subdivision-invariant (cuts separating `a` from `S` correspond under subdivision; degree-2 vertices created inside edges do not separate `a` from `S`). Global `λ(G)` (with `S=V`) is not subdivision-invariant (new degree-2 vertices give 2-cuts); forced `λ(G)=k` is therefore tied to the supplied vertex-set interface, not representation-invariant under refinement (D3).

### 2.5 Planarity is not forced even at vertex-saturation `[E]`/`[H]`

At `N=6, Δ_max=3, f=2, R=6`, the fiber is the 70 vertex-saturated (cubic) graphs, all with `β₁=4`. It contains `prism` (`E=9`, planar, `max_faces=5` over 64 rotation systems) and `K3,3` (`E=9`, nonplanar, `max_faces=3` over 64 rotation systems; Euler `V−E+F=2−2g`, sphere requires `F=5`). Both satisfy the clause exhaustively (worst post-fault distance `3`). Hence planarity, girth (`3` vs `4`), and bipartiteness (`false` vs `true`) vary inside the vertex-saturated fiber even though `β₁` is pinned by `(N,Δ_max)`. The rotation-system enumeration is an exact finite certificate for these two graphs; `K3,3` is independently nonplanar by the bipartite planar bound `E=9>2V−4=8`.

**Synthesis of §2.** On finite connected graph carriers with supplied anchor/source/fault/radius interface: (a) the single-query full Boolean language forces neither `β₁` nor planarity (Theorem F instance); (b) vertex-saturation/budget pinning is a **sufficient** way for the positive monotone language to force `β₁` (Theorem C + enumeration), while whether it is necessary is open and no non-budget-pinned topological value is proved forced; (c) two-sided clauses can force the intrinsic **robustness value** `λ(a,S)` exactly, but that value is not topological/geometric and does not pin `β₁` (Proposition E); (d) planarity is never forced in the exhibited fibers, even when `β₁` is pinned. **No representation-invariant intrinsic topological or dimension value is forced.**

---

## 3. Dynamic/multi-layer and non-graph carriers

### 3.1 Directed event DAGs and time-unfoldings (dynamic/multi-layer carriers) `[H]`/`[E]`

**Carrier class `ℜ_D`.** Finite directed acyclic graphs (event fabrics; arcs = immediate causal steps; events are vertices; multi-layer/time-unfolded fabrics are the special case of layered DAGs). Anchor `a`, source set `S`, fault budget `f` deleting arcs, radius `R`. Clause `RFT_dir(a,S,f,R)`: every `|F|≤f` and `s∈S` has a finite directed `a→s` path of length `≤R` in `G−F` (path-existence convention). No metric, pattern or naming clause.

**Theorem D (directed/layered extension of W9-C Theorem A) `[H]`.** Suppose `D∈ℜ_D` satisfies `RFT_dir(a,S,f,R)`, `S≠∅`, `f≥1`.

1. For each `s∈S` there are `f+1` **arc-disjoint directed** `a→s` paths in `D` (directed edge Menger: max arc-disjoint directed `a→s` paths = min directed `a→s` edge cut `[P]` Cornell CS6820 Thm 3). No directed `a–S` cut of size `≤f` exists.
2. Let `U(⋃P_i)` be the underlying simple undirected graph of the union of the `f+1` directed paths. Its total cycle rank satisfies `β₁(U(⋃P_i)) = |E_und|−|V|+c ≥ f`; since cycle rank is monotone under adding vertices/edges, `β₁(U(D)) ≥ f`. (For a DAG no antiparallel arcs occur, so `|E_und|=|A|`; for general digraphs take the underlying undirected multigraph with one edge per arc.)
3. **Sharpness:** the directed theta with `f+1` internally vertex-disjoint length-2 `a→s` routes (`V=f+3`, `A=2(f+1)`) has `β₁=f` and satisfies `RFT_dir(a,{s},f,2)`. For `S=V\{a}`, the same `f≥2` internal-vertex deletion obstruction as W9-C applies (removing the two arcs into an internal vertex isolates it), while `f=1` sharpness holds (a 4-cycle time-unfolded is the minimal example).
4. **Refinement:** subdividing a directed arc by a directed path preserves `β₁` of the underlying 1-complex and the `f+1` arc-disjoint path count between fixed interface events; `β₁≥f` is refinement-invariant.
5. **Vertex-fault boundary:** if faults delete events other than `a,s`, the direct arc `a→s` (no internal event) satisfies 1-vertex-fault reachability with `β₁=0`; the arc-fault formulation (or non-adjacency hypothesis) is load-bearing, exactly as in W9-C.

**Multi-layer time-unfolded examples `[E]`.** (i) The 4-event diamond `a→b, a→c, b→s, c→s` (time-unfolded two-route carrier) has `min directed cut = max arc-disjoint paths = 2`, underlying `β₁=1=f`, satisfies `f=1` and fails `f=2`. (ii) The single directed path `a→b→s` has `λ_dir=1`, `β₁=0`, fails `f=1`. (iii) The directed theta with 3 routes has `λ_dir=3`, packing `3`, `β₁=2`, satisfies `f=2`. (iv) **Time-unfolding of `C4` over 3 layers** (`12` event vertices, `16` arcs `(u,t)→(u±1,t+1)`): from `(0,0)` to `(0,2)` there are two arc-disjoint directed paths (clockwise/counterclockwise neighborhood choices), `min directed cut = packing = 2`, `RFT_dir(f=1)` holds and `f=2` fails; the underlying undirected 1-complex has `16` edges, `12` vertices, `2` components (parity `t+u mod 2` invariant), total `β₁=16−12+2=6 ≥ 1` (each component `β₁=3`; the union of the two paths contributes the forced cycle). This is a genuinely temporal/multi-layer carrier, not a static graph with a global clock installed: layers are a declared presentation of the DAG, and the invariant is computed on the event 1-complex.

### 3.2 Hypergraph carriers with hyperedge faults and the Levi 1-complex `[H]`/`[P]`/`[E]`

**Carrier class `ℜ_H`.** Finite hypergraphs `H=(V,E)` with hyperedges `e⊆V` (`|e|≥2`, multiset allowed), anchor `a`, source set `S`, fault budget `f` deleting **hyperedges**. A path is an alternating sequence of distinct vertices and hyperedges `(v_0,e_1,v_1,…,e_k,v_k)` with `v_{i−1},v_i∈e_i` (standard hypergraph path; EGRES TR §2.1 `[P]`). Clause `RFT_hyper(a,S,f,R)`: every `|F|≤f` and `s∈S` has an alternating `a–s` path in `H−F` sharing no deleted hyperedge, of length `k≤R` in hyperedge steps. The intrinsic topological carrier is the **Levi (incidence) graph** `L(H)`: vertex set `V∪E`, one edge per incidence `(v,e)` with `v∈e`; define
\[
\beta_1^{\mathrm{L}}(H) := |\text{incidences}(H)| - (|V|+|E_H|) + c(L(H)).
\]
For a 2-uniform hypergraph (a graph) `β₁^L` equals the graph `β₁ = |E|−|V|+c`.

**Theorem H (hypergraph extension) `[H]`/`[P]`.** Suppose `H∈ℜ_H` satisfies `RFT_hyper(a,S,f,R)`, `S≠∅`, `f≥1`.

1. For each `s∈S`, there are `f+1` **hyperedge-disjoint** `a–s` paths (hypergraph edge Menger: `λ_H(S,T)=min{d_H(X): T⊆X⊆V−S}`; EGRES TR-2013-07 §2.1 Theorem 2 `[P]`, attributing Menger [17]). No hyperedge cut of size `≤f` separates `a` from `S`.
2. `β₁^L(H) ≥ f`. *Proof:* let `P_0,…,P_f` be hyperedge-disjoint `a–s` paths. In the Levi graph, each path `P_i` is an alternating walk; distinct paths use disjoint hyperedge nodes and therefore disjoint Levi edges (an incidence edge `(v,e)` belongs to hyperedge `e`). They may share state-vertex nodes and may traverse the same hyperedge? No — they share no hyperedge, so they share no Levi edge; also within one path the alternating sequence has distinct vertices/hyperedges so no repeated Levi edge. Build the union `L(P_0)∪…∪L(P_f)` in the Levi graph. `L(P_0)` is a tree (a path), `β₁=0`. For `i≥1`, `L(P_i)` has both endpoints `a,s` already in the connected union; it shares no *edges* with the union; adding its `L_i` edges and `r_i≤L_i−1` new internal nodes changes `β₁` by `L_i−r_i ≥ 1`. Hence `β₁(L(⋃P_i)) ≥ f`; Levi cycle rank is monotone under adding vertices/edges to a subgraph, so `β₁^L(H)≥β₁(L(⋃P_i))≥f`. ∎ (The naive incidence-graph vertex-Menger substitution is not what is used: hypergraph edge Menger permits paths to share state vertices, as needed; the capacity-1 arc in the standard incidence flow network sits on each hyperedge, ensuring edge-disjointness of Levi paths.)
3. **Sharpness (non-graph, not a 2-uniform graph):** the 3-uniform hypergraph on `V={a,s,x,y}` with two hyperedges `e_1={a,s,x}`, `e_2={a,s,y}` has `f=1`, `f+1=2` hyperedge-disjoint `a–s` paths `a-e_1-s`, `a-e_2-s`, minimum hyperedge cut `2`, and Levi graph with vertices `{a,s,x,y,e_1,e_2}` (`V_inc=6`), incidences `6` (`E_inc=6`), connected (a 4-cycle `a-e_1-s-e_2-a` with two leaves `x-e_1`, `y-e_2`), hence `β₁^L = 6−6+1 = 1 = f`. Exact lab `hypergraph_carriers.sharp_two_hyperedges`.
4. **Shared-state-vertex example:** `V={a,s,x,y,z,w,b}`, hyperedges `e_1={a,x,b}`, `e_2={b,y,s}`, `e_3={a,z,b}`, `e_4={b,w,s}`. The two hyperedge-disjoint `a–s` paths `a-e_1-b-e_2-s` and `a-e_3-b-e_4-s` share state vertex `b` but no hyperedge; `min cut=packing=2`, incidences `12`, `V_inc=|V|+|E|=11`, connected, so `β₁^L = 12−11+1 = 2 ≥ 1 = f`. Exact lab `hypergraph_carriers.shared_vertex_four_hyperedges`. (This is outside the 2-uniform graph class: no graph with 7 vertices and 4 edges can have 2 edge-disjoint `a–s` paths and 12 incidences; the Levi graph has 11 vertices.)
5. **Boundary:** hyperedge isomorphism preserves `β₁^L`; no claim is made about arbitrary hypergraph "subdivision" or about vertex-fault hypergraph robustness (vertex faults reduce to event-deletion; adjacent `a,s` in one hyperedge can survive with `β₁^L` arbitrary, so the arc/hyperedge-fault formulation is load-bearing). The hypergraph Menger theorem is `[P]` (EGRES crest TR §2.1 Thm 2); the Levi cycle-rank count is self-contained `[H]`.

### 3.3 What counts as "non-graph carrier" here

The hypergraph extension is not a mere relabelling: hyperedges of size `≥3` are genuinely multi-way causal steps, paths may share state vertices while being hyperedge-disjoint, and the intrinsic invariant is `β₁` of the incidence 1-complex (which equals graph `β₁` only for 2-uniform carriers). The directed extension covers dynamic/multi-layer event fabrics. Still, both classes remain **finite discrete step systems** with a declared step-fault model and supplied interface; no continuous, quantum or physical carrier is treated, and `β₁^L`/`β₁(U(D))` are first Betti numbers of finite 1-complexes, **not** spatial dimensions, curvature, or physical spacetime invariants.

---

## 4. Forced vs supplied ledger (W10-F)

| Item | Status | Evidence |
|---|---|---|
| `N, Δ_max`, anchor `a`, source set `S`, fault budget `f`, radius `R`, interface signature `I` | **supplied/interface/resource coordinates** | §2.1; W9-C §4 |
| `RFT_edge`, `RFT_dir`, `RFT_hyper` (path-existence) | **operational interventional clauses over fault worlds**; no metric/pattern/naming words | §2.1, §3.1–3.2 |
| `RFT_edge(f)` ⇒ `f+1` edge-disjoint paths, `β₁≥f`; `S=V\{a}` ⇒ `c=1, λ≥f+1` | **forced intrinsic inequality/robustness class**, isomorphism/subdivision-invariant (`β₁`) | W9-C Thm A `[I]`; §1 |
| Single-query full Boolean language `I={(0,V\{0},1,5)}` at `N=6,Δ_max=3` | **cannot force `β₁` or planarity**; `C6` and `K3,3` both profile-true, `β₁=1/4`, planar/nonplanar | Theorem F; lab `Q1:*` `[E]` |
| Positive monotone language `ℒ_I^+` on connected carriers | vertex-saturation `Δ_max`-regularity (budget pinning) or complete graph is a **sufficient** condition to force `β₁`; necessity/general positive-clause expressiveness open `[O]`; otherwise add-edge variation `β₁→β₁+1` | Theorem C (sufficient pinning); N=6 enumeration `[E]`/`[H]` |
| `N=6, Δ_max=3, f=1` fiber (`λ≥2`) | `1660` connected labeled graphs; `β₁∈{1,2,3,4}`; `1410` addable, `180` edge-maximal non-regular `E=8` (`β₁=3`), `70` cubic (`β₁=4`) | exhaustive enumeration `[E]` |
| `N=6, Δ_max=3, f=2` fiber (`λ≥3`) | exactly `70` cubic graphs, `β₁=4` pinned by `(N,Δ_max)`; prism planar vs `K3,3` nonplanar | exhaustive enumeration + rotation certs `[E]` |
| `N=8, Δ_max=4, f=2, R=4` fiber | `Q3` (`β₁=5`, planar), `Q3+e` (`β₁=6`), `K4,4` (`β₁=9`, nonplanar) all satisfy; monotone add-edge witness | lab `Q3:*`, cube planarity `[E]` |
| `Exactλ(a,S,k)` clause | forces exact intrinsic **robustness value** `λ(a,S)=k` (global `λ=k` if `S=V\{a}`); not a topological value; not subdivision-invariant globally | Proposition E `[H]`; `C6` vs subdivided diamond `[E]` |
| Directed/event-DAG carriers `ℜ_D` | `f+1` arc-disjoint directed paths; underlying 1-complex `β₁≥f`; sharp theta; time-unfolded `C4` (`β₁=6≥1`, `λ_dir=2`) | Theorem D `[H]`; lab `directed_carriers` `[E]` |
| Hypergraph carriers `ℜ_H` | `f+1` hyperedge-disjoint paths; Levi-graph `β₁^L≥f`; sharp 3-hypergraph `β₁^L=1=f`; shared-state-vertex example `β₁^L=2≥1` | Theorem H `[H]`/`[P]`; lab `hypergraph_carriers` `[E]` |
| `β₁` value / planarity value / dimension value from `RFT` without naming/pinning | **not forced** in exhibited classes; no representation-invariant metric/topological/dimension value found | Theorems F/C, §2.5 `[H]`/`[E]` |
| `β₁`/`β₁^L` as spatial dimension, curvature, metric or physical claim | **not claimed** | standing constraint throughout |

---

## 5. Lab, commands, validation

**Files created.**
- `experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/w10f_intrinsic_geometry.py` — deterministic stdlib-only producer (`int` arithmetic; writes `results.json`).
- `experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/tests/test_w10f_intrinsic_geometry.py` — independent `unittest` checker (does not import producer; rebuilds graphs/hypergraphs/directed carriers, edge cuts, RFT checks, rotation-system planarity, exhaustive `N=6` census, directed Menger counts, Levi `β₁`).
- `experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/results.json` — exact finite evidence (`37/37` producer checks; deterministic SHA-256 below).
- `experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/README.md`.
- This note.

**Commands run (exact, from repository root of this worktree).**
```bash
python3 experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/w10f_intrinsic_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/tests/test_w10f_intrinsic_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/results.json
```
Producer: `wrote .../results.json`, `checks: 37/37` (runtime ~0.5 s). Independent tests: `Ran 7 tests ... OK` (runtime ~0.16 s). Two consecutive producer runs produced identical `results.json` SHA-256 `fc8d0ef2102c9aef5dec2026a1c8e91606b587822bae29b303e23acd4e18ed66`.

**Exact values recorded in `results.json`.**
- Graph invariants: `C6` `(N=6,E=6,β₁=1,λ=2,diam=3,girth=6,bip=T)`, `K3,3` `(6,9,4,3,2,4,T)`, `prism` `(6,9,4,3,2,3,F)`, `subdiv_diamond` `(6,7,2,2,3,5,T)`, `cube_Q3` `(8,12,5,3,3,4,T)`, `K4,4` `(8,16,9,4,2,4,T)`, `cube_plus_07` `(8,13,6,3,3,4,T)`.
- Planarity rotation certificates: `C6` planar `max_faces=2` (1 system), `prism` planar `5` (64 systems), `K3,3` nonplanar `3` (64 systems), `cube_Q3` planar `6` (256 systems).
- RFT table: `Q1` `C6,K3,3: true` at `f=1,R=5`; `Q2` `prism,K3,3: true` at `f=2,R=6`; `Q3` `cube,K4,4,cube+07: true` at `f=2,R=4` (worst distances `4,3,3`); exact-threshold `C6,subdiv_diamond`: `f=1 true`, `f=2 false`.
- Exhaustive `N=6` census (labeled graphs, connected, `Δ≤3`): `λ≥2` total `1660`, histogram `{1:60,2:720,3:810,4:70}`, addable `1410`, edge-maximal non-regular `180` all `E=8`, `λ≥3` total `70` all cubic `β₁=4`; `Δ≤4, λ≥3` total `820`, histogram `{4:70,5:465,6:270,7:15}`.
- Directed: diamond `(mincut 2, packing 2, β₁=1, f=1 true, f=2 false)`; path `(1,1,0,f=1 false)`; theta3 `(3,3,2,f=2 true)`; time-unfolded `C4` `(mincut 2, packing 2, 2 components, total β₁=6, f=1 true, f=2 false)`.
- Hypergraphs: sharp `(V=4, E_H=2, incidences=6, mincut=2, packing=2, β₁^L=1)`; shared-vertex `(V=7, E_H=4, incidences=12, mincut=2, packing=2, β₁^L=2)`.

**What the lab does not show.** All computations are finite (`N≤8`, fault budget `f≤2`, `N=6` exhaustive over `2^15` labeled graphs, rotation systems `≤256`). Theorems C/F/D/H are analytic; the enumeration witnesses the exact `N=6` instances and does not extrapolate to all `N`. Bounded-degree, bounded-fault, fixed-interface scope only. No asymptotic, infinite-carrier, physical, curvature or dimension claim.

---

## 6. Failures, limits, residual risks, open items

1. **No representation-invariant intrinsic topological/dimension *value*.** We found none; the positive exact value is the robustness invariant `λ(a,S)` (and global `λ(G)`), which is a cut/robustness value, not a topological/geometric value, and global `λ` is not subdivision-invariant. Under monotone clauses, vertex-saturation budget pinning is a sufficient route to a `β₁` value; whether it is necessary (or whether some positive `RFT_edge` clause can pin `β₁` on non-saturated edge-maximal graphs) is open. Whether some richer interventional/semantic clause outside the declared profile or outside edge-fault graph/DAG/hypergraph carriers can force a representation-invariant value remains `[O]`.
2. **Classification scope.** Theorem F is relative to a declared interface signature `I` and budget `(N,Δ_max)`; arbitrary predicates trivialize forcing (W7-B Prop. 1.2 `[I]`). Theorem C is for positive monotone clauses on connected carriers and proves sufficient pinning via vertex-saturation, not a necessity or full expressiveness classification of `ℒ_I^+`; exact-threshold/negated clauses are not covered by the monotone proof (only the `Exactλ` sublanguage is classified). Disjunctive clauses give unions; the criterion is per profile fiber, not a general syntactic characterization.
3. **Fault-model scope.** All positive results use edge/arc/hyperedge faults and path-existence `RFT`. Vertex/event faults fail on adjacent endpoints (`β₁=0`), as in W9-C; higher-`f` vertex-fault versions with non-adjacency hypotheses and mixed faults are not treated. `R=∞` literal extended-real reading remains excluded (W9-C §2.1).
4. **Carrier scope.** Directed results are for finite event DAGs/time-unfoldings with arc faults; hypergraph results are for finite hypergraphs with hyperedge faults and the Levi 1-complex. Infinite carriers, continuous time, quantum carriers, layered-event A4 metric doubling and non-incidence "cycle" notions for hypergraphs are not addressed. `β₁`/`β₁^L` are first Betti numbers of finite 1-complexes, not spatial dimensions or curvature; low diameter is not dimension.
5. **Finite-check limits.** The `N=6` enumeration is exhaustive only at `N=6`, `Δ≤3` (and `Δ≤4` for the histogram), labeled graphs; it verifies the `N=6` instances of Theorem C, not the theorem. `N=8` pairs are individually verified over all `|F|≤2` fault sets. Planarity certificates are exact for rotation-system embeddings; no higher-genus classification is claimed.
6. **External read depth.** Menger's theorem for directed/undirected graphs and its hypergraph statement were read in the lecture/technical-report statements cited in §7 (`[P]`); Menger's 1927 original and Edmonds' rotation-system original were not fetched (`[R]`/standard). W9-C/W8-C/W7-B results are inherited `[I]`, not re-proved except for the precision in (D3). No priority/novelty claim is made for Menger, Euler/rotation embeddings, or standard graph connectivity; the lane's contribution is the classification/extension relative to W9-C and the exact finite witnesses.

---

## 7. External primary-source ledger (read this pass)

1. **[P] Cornell University CS 6820 (Fall 2012), *Lecture notes: Combinatorial applications of max-flow* (September 12, 2012), PDF `https://www.cs.cornell.edu/courses/cs6820/2013fa/handouts/flow_applics.pdf`.** Read: §3 “Menger's Theorem”, Definition 1 (edge-disjoint/vertex-disjoint `s–t` paths), Definition 2 (`s–t` edge/vertex cut), **Theorem 3 (Menger's Theorem)** printed p.3: “Let `G` be a (directed or undirected) graph … The maximum number of edge-disjoint `s–t` paths equals the minimum cardinality of an `s–t` edge cut, and the maximum number of vertex-disjoint `s–t` paths equals the minimum cardinality of an `s–t` vertex cut”; proof by max-flow/min-cut with unit capacities including the directed case. Used for Theorem D(1) directed arc Menger.
2. **[P] A. Bernáth, Y. Kobayashi, “The Generalized Terminal Backup Problem,” Egerváry Research Group Technical Report TR-2013-07, December 2013, PDF `https://egres.elte.hu/tr/egres-13-07_December_2013.pdf`.** Read: §2.1 “Hypergraphs and edge-connectivity”, printed pp.4–5 (PDF pp.5–6): definition of hypergraph path as alternating sequence of distinct nodes and hyperedges, definition of hypergraph edge-connectivity `λ_H(S,T)` as maximum number of pairwise hyperedge-disjoint paths, and **Theorem 2 (Menger's Theorem [17])**: `λ_H(S,T) = min{ d_H(X) : T⊆X⊆V−S }` (their `d_H(X)` counts hyperedges entering `X`). Used for Theorem H(1). Note: the report cites “Menger [17]” in its bibliography (original not fetched here); the theorem statement and definitions are read directly at the cited pages.
3. **[R] K. Menger**, “Zur allgemeinen Kurventheorie,” *Fundamenta Mathematicae* **10** (1927), 96–115 — original Menger theorem, not fetched; standard attribution via the two `[P]` sources above.
4. **[R] Combinatorial map / rotation-system planarity criterion** (Heffter 1891; Edmonds 1960; standard): a finite graph embeds in the sphere iff some rotation system has Euler characteristic `V−E+F=2`; implemented self-containedly in the lab (`planar_rotation_cert`), with exhaustive enumeration for the `≤256` cubic rotation systems used. No original fetched; the criterion is used in its standard finite combinatorial form, and the `K3,3` nonplanarity is also certified by the elementary bipartite Euler bound `E≤2V−4`.
5. **[I] Inherited internal sources read in full this pass:** `DIRECTION.md`; `AGENTS.md`; `notes/computation_as_spacetime/wave10/WAVE10_BRIEF.md`; `W9-C_intrinsic_geometry.md`; `W8-C_task_language_geometry.md`; `W7-B_realization_fibers_nonforcing.md`; plus the W9 `SYNTHESIS_WAVE9.md` open-item list (§§ and W9-C row) for orientation. Their results are cited as `[I]`/`[H]` and not silently rewritten.

**Prior-art / novelty statement.** The fiber schema, view/access/pattern/naming strata, `RFT_edge` and the `β₁≥f` inequality, Menger's theorem (graph, directed, hypergraph), Euler rotation-system planarity, graph edge-connectivity and cycle rank are inherited or standard prior art. No novelty is claimed for these ingredients. The contribution of this lane is: the exact profile-separation criterion for the full Boolean interventional language; the monotone sufficient-pinning theorem for `β₁` (upward closure, add-edge variation, vertex-saturation pinning, edge-maximal non-regular boundary; general `ℒ_I^+` expressiveness/necessity open); the exact-threshold robustness-value positive (`λ` forced exactly, still not topological/geometric); the directed/time-unfolded and hypergraph (Levi 1-complex) extensions of W9-C; and the exact finite separation/classification witnesses in `results.json`.

---

## 8. Manifest

- **Created:** `notes/computation_as_spacetime/wave10/W10-F_intrinsic_geometry_value.md` (this note).
- **Created:** `experiments/computation_as_spacetime/wave10/W10_F_intrinsic_geometry/w10f_intrinsic_geometry.py`, `tests/test_w10f_intrinsic_geometry.py`, `results.json`, `README.md`.
- **Not modified:** any prior Wave-1–9 file, `DIRECTION.md`, `manuscript_causal_fabric.md`, the living manuscript, other Wave-10 lane files.
- **No commit. No staged files** (per Wave-10 brief).
- **Residual risks:** no representation-invariant topological/dimension value found; classification relative to declared interface signature and budgets; monotone theorem restricted to connected carriers and positive clauses; exact-threshold only classified for `λ`; fault model edge/arc/hyperedge only; directed/hypergraph extensions finite and interface-supplied; `β₁`/`β₁^L` are finite 1-complex Betti numbers, not spatial dimension/curvature; finite lab windows (`N≤8`, `f≤2`, `N=6` exhaustive) instantiate but do not prove the analytic theorems; external original Menger 1927 and rotation-system originals not fetched (statements read via `[P]` lecture/tech-report and standard criterion); no physical/quantum-gravity/agency/selection claim.
