# W8-C — A task-language classification for intrinsic geometry forcing: local, access, pattern, resource, and naming clauses

*Wave-8 lane W8-C. Written from `DIRECTION.md`, `WAVE8_BRIEF.md`, W7-B (`W7-B_realization_fibers_nonforcing.md`), W6-J §§4–5, W5 T13, W6-C, W7 synthesis/status, and the external primary sources recorded in §8. Only this note and `experiments/computation_as_spacetime/wave8/W8_C_task_geometry/` are created; no prior file is modified; no commit.*

**Evidence labels.** **[P]** primary source read this pass (section/definition/theorem stated); **[P-A]** abstract/metadata or section-level primary source only; **[R]** bibliographic/secondary record; **[I]** inherited result from a prior internal note read in full this pass (not re-fetched/re-proved); **[H]** proved or exact derivation here; **[E]** exact finite computation in the W8-C lab (`results.json`); **[D]** formulation/synthesis judgment; **[B]** boundary/counterexample; **[O]** unresolved. **Audit revision:** edited after the independent Wave-8 adversarial review to correct the displayed coordinator `C_n` realizer in Theorem 4.3(2) and the planarity/blow-up Hanf sub-proof and max-degree wording in §2.2; see `W8_AUDIT_FIXES.md`.

---

## 0. Orientation record (per `AGENTS.md` and `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation—distinctions maintained, transformations continuing, new organization arising and interacting without annihilation—and conversely which global causal/spacetime structures are compatible with local computational relationships and which are necessary? This lane addresses the W7-B `[O]` item *"task-language classification"*: which kinds of task clauses force intrinsic metric, topological, or order-dimension properties, and which produce only resource/cost tradeoffs or presentation-relative bounds? It does not install a metric, dimension, topology, global clock, foliation, lattice, observer frame, physical substrate, or quantum-gravity/curvature claim.

2. **Alternatives and assumptions held open.** We keep the behavior-indexed realization-fiber schema `(𝔅, ℜ, R, Obs, c)` of W6-J/W7-B as bookkeeping, with `ℜ` instantiated as (i) anonymous portless uniform-rule graph fabrics, (ii) static single-layer graph/rule carriers with supplied interfaces, (iii) finite deterministic event-order fabrics, and (iv) hardened block blow-up carriers as an inherited instance. We compare local semantic strata: unfolding-view set (N-blind), unfolding-view counting (1-WL / `FO^2#`), Hanf induced-ball counting (FO-local), operational access clauses, interface order patterns, resource budgets, and geometric naming clauses. All metrics used are either the canonical graph shortest-path metric of a declared carrier presentation or an explicitly supplied A4 metric in the cost grading `c`; density `M_N` and doubling `δ_N` remain supplied coordinates. We do not assume the strata exhaust all conceivable task predicates.

3. **What counts as conceptual advance, boundary result, or failure.** Advance: a semantic stratification of task clauses with exact per-stratum forcing statements, proofs, and model-theoretic separations: (a) the unfolding-view vs Hanf/FO locality distinction and its finite/infinite witnesses; (b) the exact scaling threshold `R = n^{o(1)}` (equivalently `log R = o(log n)`) for graph-metric doubling divergence, with polynomial-depth non-divergence; (c) the placement of order-dimension forcing as a monotone lower bound from an explicit interface pattern (not a geometry value) with Hasse-metric non-forcing witnesses; (d) a topological separation using matched-view regular pairs (planarity via exhaustive finite rotation enumeration) and the supplied-metric/presentation-relative separation on `P6` and its 2-subdivision. Boundary: no clause in the declared language without an access/pattern/naming clause forces an intrinsic geometry value; every positive non-naming result is an inequality, divergence, or order lower bound; supplied `M,δ,d` are not derived; low diameter is not dimension. Failure: claiming a task forces a lattice/manifold/dimension/topology, treating a supplied metric/template/decoder as emergent, conflating W7-B's unfolding view-local class with all FO/Hanf-local tasks, claiming a classification of all possible task predicates, or counting checks/theorems as progress.

4. **Avoiding proxy progress.** No theorem, check, test, or graph count is counted as progress. The lane's tests are: (i) does a clause class admit two realizations in the same fiber with different intrinsic geometry? (ii) is a claimed positive result a genuine bound/inequality with the declared hypotheses, or an undeclared value selection? (iii) are supplied metric, density, doubling, template, decoder, and anchor kept in the representation/cost data? (iv) do the finite witnesses instantiate the exact separations claimed between semantic classes? The substantive output is the classification in §1–§6 and its exact witnesses, not the `130/130` checks.

5. **Unresolved questions and possible redirection.** A representation-invariant intrinsic metric/topological forcing theorem remains absent; our positive metric outcome is presentation-relative (graph presentation) and our order outcome is order-theoretic and pattern-supplied. Full logics beyond the declared language (MSO/global second-order, arbitrary predicates) are outside the classification: arbitrary predicates trivialize forcing (W7-B Prop. 1.2), and MSO-style global constructs can express connectivity/acyclicity directly, i.e. supply a global clause. The general layered-event A4 metric (across unbounded epochs) remains supplied; the intrinsic graph-metric theorem is single-layer/static. Whether a refinement-invariant intrinsic geometric value can be forced without a naming or pattern clause is `[O]`. A finding here redirects: future positive geometry work must either pin a canonical presentation or explicitly declare supplied geometry; local/access clauses alone cannot.

---

## 1. Fiber schema, target invariants, and the task-language strata

### 1.1 Realization fibers and the forcing vocabulary (inherited, `[I]` W7-B)

A **fibered realization structure** is `Σ = (𝔅, ℜ, R, Obs, c)` with behaviors/tasks `𝔅`, realizations `ℜ`, realization relation `R ⊆ ℜ×𝔅`, observation map `Obs`, and resource/encoding grading `c : ℜ → C` into a preordered cost class. For a behavior `b` and budget `c₀`, define the **fiber** `ℜ_b := {r∈ℜ : r⊨b}` and **budget subfiber** `ℜ_b(c₀) := {r∈ℜ_b : c(r)≤c₀}`. For an intrinsic functional `G : ℜ → 𝒢`:

- `G` is **forced by `(b,c₀)`** iff `G` is **constant** on `F := ℜ_b(c₀)` (and `F≠∅`); equivalently `|G(F)|=1`. **Non-forced** means there exist `r,r'∈F` with `G(r)≠G(r')`. This is the only notion called *geometry forcing* / *value forcing* here.
- `G` **satisfies an inequality/bound** on `F` iff `∀r∈F, G(r) ≥ L` (or `G(r)→∞` along a family); this is **not** constancy (W7-B Lemma 1.3).
- `G` is **`Obs`-recoverable on `F`** iff `Obs(r)=Obs(r') ⇒ G(r)=G(r')` for all `r,r'∈F`. W7-B Theorem 1.1: `G` forced by `(b,c₀)` iff `G` is `Obs`-recoverable on `F` and the induced value is constant on `Obs(F)`; for an exact observational behavior (`Obs` constant on `F`) forcing and recoverability coincide. **Budget-pinning caveat:** if the budget subfiber itself consists of one `G`-value (e.g. it fixes a unique isomorphism class), constancy is *budget-supplied*, not derived from the behavior (W7-B Corollary 1.4).

**Intrinsic/gauge/supplied.** If `ℜ` carries a declared isomorphism/gauge equivalence `≃`, a functional is **intrinsic** if `r≃r' ⇒ G(r)=G(r')`. It is **presentation-relative** if intrinsic to the declared presentation class but not invariant under an allowed refinement/re-presentation (e.g. graph subdivision). A functional that reads a declared supplied coordinate in `c` (metric `d`, density `M`, supplied doubling `δ`, block template, decoder, anchor, encoding) is **supplied/representation**.

### 1.2 Target invariant classes (kept separate)

| Class | Examples | Status in a carrier presentation | Under refinement/subdivision |
|---|---|---|---|
| **Order** | Dushnik–Miller dimension `dim_OM(P)` of a finite poset | intrinsic to the causal-order realization; metric-free | invariant under order isomorphism; depends on relations, not presentation |
| **Topological** | cycle rank `β₁ = |E|−|V|+1` for connected graphs, planarity (sphere embeddability), homeomorphism type of the 1-complex | intrinsic to the carrier graph as a topological 1-complex | `β₁`, planarity, homeomorphism type preserved by subdivision |
| **Metric-presentation** | diameter, girth, ball-growth exponent, graph-metric doubling `λ_G, δ_G = log₂ λ_G`, access radius | intrinsic to the declared *graph presentation* (isomorphism-invariant) | **presentation-relative**: subdivision changes `N`, diameter, depth profiles, and may change doubling constant (`[P]` GKL p.4 notes subdividing edges can increase the doubling constant) |
| **Supplied/representation** | supplied A4 metric `d` on events, unit-ball density `M_N`, supplied doubling `δ_N`, block template, decoder, anchor/source interface | representation data, part of `c` | may be re-chosen independently of the carrier |

In particular: **no symbol `δ_G` or `δ_N` below is a spatial dimension, curvature, or physical claim.** `δ_G` is the log doubling constant of a declared graph metric; `δ_N` is a supplied A4 metric coordinate that may grow with `N`; `dim_OM` is a poset dimension. Low diameter is not dimension: a complete binary tree and a bounded-degree expander both have logarithmic diameter and unbounded doubling, while a torus grid has polynomial diameter and bounded doubling (W6-C §4.2, W7-B §5.2 `[I]`).

### 1.3 Task-language `ℒ_T`: six clause strata

Fix a declared carrier signature `σ` (for graphs: symmetric irreflexive `E`; for event orders: strict `≺`; designated unary interface predicates/constants) and a realization class `ℜ`. For graph carriers, define:

- For `R≥0`, the **rooted depth-`R` unfolding view** `∂_R(r,v)` is the rooted universal-cover tree of walks of length `≤R` from `v` with node labels propagated from the carrier (back-tracking walks are represented by distinct tree nodes, not identified). This is the anonymous-network view of Yamashita–Kameda and the color-refinement/universal-cover object of Krebs–Verbitsky (Lemma 2.6 `[P]`).
  - `Obs_{V,R}(r) := { ∂_R(r,v) : v∈V }` — the **set** of rooted views, no multiplicity, no `|V|`. A task is in stratum **V** if its truth depends only on `Obs_{V,R}` for some `R`. This is W7-B's duplication-invariant / `N`-blind `R`-view-local class.
  - `Obs_{VC,R}(r) := {{ ∂_R(r,v) : v∈V }}` — the **multiset** of rooted views (a count function on view types). A task is in stratum **VC** if its truth depends only on `Obs_{VC,R}` for some `R`. This is the 1-WL / color-refinement / `FO^2#` observation class (Krebs–Verbitsky Lemma 2.6 p.8, Lemma 4.3 p.17 `[P]`).
- For `d≥0`, the **Hanf `d`-type** `τ^{H}_d(r,v)` is the isomorphism type of the induced rooted radius-`d` neighbourhood `N^{G_r}_d(v)` in the Gaifman graph (for a graph carrier, the induced subgraph on `{u: d_{G_r}(u,v)≤d}`). `Obs_{H,d}(r)` is the count function `τ ↦ #{v : τ^{H}_d(r,v)=τ}`. A task is in stratum **H** if its truth depends only on `Obs_{H,d}` for some `d`. By Hanf's theorem (Libkin Theorem 4.12 p.52 `[P]`; Immerman Theorem 6.20 p.129 `[P]`), every first-order-definable query is Hanf-local (exact-count form); on bounded-degree structures the threshold form (Libkin Theorem 4.24 p.61 `[P]`) also applies.

**V vs VC vs H are distinct observation classes, not nested.** K3,3 vs prism and Q3 vs M8 have identical unfolding views and 1-WL states (V and VC agree), while H can see triangles/local induced balls (K3,3 vs prism differ at `d=1`; Q3 vs M8 differ only at `d=2`, §2.4 `[E]`). Conversely, with non-uniform colours a long colored walk pattern visible to unfolding views is captured by a count of walk types; the formal relationship between VC and H is not needed below—each is treated as its own semantic stratum.

The remaining strata are **global/interface clauses**:

- **R (resource/budget atoms).** Comparisons of declared cost coordinates `c(r)` and cardinality: `|V|`, max degree `Δ`, alphabet bits `b`, fault budget `f`, block/template counts, supplied metric parameters `(d,M_N,δ_N)`, supplied decoder/anchor/template descriptors. These restrict the budget class; `|V|` is also determined by `Obs_{VC}` and `Obs_H` counts, which is harmless—R records it as a *budget/representation coordinate*.
- **A (operational access clause).** In a static/single-layer bounded-degree fabric with supplied anchor `a`, source-separated interface (record of `n` bits at designated source events/vertices, `≤b` bits per event) and supplied decoder `D`, the clause `Access(a,S,n,b,R)` says every source has a causal path of length `≤R` to the anchor output event and `D` recovers the `n`-bit record from the radius-`R` causal cone. The clause names no metric, diameter, topology, or doubling; causal path length is operational in the declared local rule/carrier.
- **P (interface pattern clause).** The designated interface events `D` (constants of the signature) satisfy an exact finite relation/pattern `P₀`: e.g. the induced causal order on `D` is the standard example `S_n`; or a supplied block partition/template and boundary I/O table. The pattern is supplied interface/representation content; it is not anonymous observation.
- **G (geometric naming clause).** Directly mentions an intrinsic functional or class: `diam≤D`, `planar`, `δ_G≤λ`, `β₁=k`, `dim_OM≤m`, "is a grid", etc. Such a clause *names* the target.

A task sentence in the declared language `ℒ_T` is a Boolean combination of clauses from these strata (with the natural semantic reading). The classification below states what each stratum can and cannot force.

### 1.4 Statement types distinguished in the classification

For a fiber `F = ℜ_φ(c₀)` and an intrinsic functional `G`, we distinguish:

1. **Value forcing (constancy):** `|G(F)|=1`.
2. **Inequality/bound:** `∀r∈F, G(r) ≥ L` (a scalar lower bound; `G` may take many values).
3. **Divergence:** along a family `r_N`, `G(r_N)→∞`.
4. **Resource/cost bound:** a bound on a supplied/representation coordinate `γ(c(r)) ≥ L` or a constraint on a budget coordinate.
5. **Budget-pinning/supply:** `F` is geometrically rigid only because `c₀` or a naming clause already encodes the geometry.

The classification's negative content is exact variation witnesses in the fiber; its positive content is (1) only for observation-determined content or supplied naming/pinning, and (2)/(3) for access clauses and (an order lower bound, a special inequality) for pattern clauses.

---

## 2. Local strata (V, VC, H): non-forcing on anonymous regular fabrics

### 2.1 Setup

Fix integers `Δ≥1`, `b≥1`, `T≥0`. A **connected `Δ`-regular anonymous portless uniform-rule fabric** is `r=(G,f,x₀)` where `G=(V,E)` is finite connected simple, every vertex has degree `Δ` (so `Δ`-regular), `x₀` is constant (`x₀(v)=σ₀`), `f` is one deterministic symmetric local rule with alphabet `|Σ|≤2^b`, and events `(v,t)` have predecessors `{(u,t−1):u∈N_G[v]}`. No ports, no IDs, no designated vertices in the anonymous observation; initial colours are uniform.

### 2.2 Theorem 1 (local non-forcing on regular fabrics) `[H]`; `[I]` W7-B Thm 2.2, Lemma 2.1; `[P]` Hanf/Gaifman/1-WL

Let `c₀` fix `(b,Δ,f)` and possibly the cardinality `N` or other budget atoms, with no geometric constraint. Let `G` be any intrinsic functional that varies among connected `Δ`-regular fabrics in the budget class.

**(V) N-blind view-local clauses.** For every `R≥0`, every `v∈V`, `∂_R(r,v)` is the complete rooted `Δ`-ary tree `T_{Δ,R}` with uniform labels, independent of `G` and `v`. Hence `Obs_{V,R}(r)` is the singleton `{T_{Δ,R}}`. If a V-clause `φ` is satisfied by one connected `Δ`-regular fabric in the budget class, every connected `Δ`-regular fabric in the budget class satisfies `φ`. In particular, if the budget does not pin `N`, `N` itself varies; if it pins `N`, all matched-`N` regular fabrics remain in the fiber. Any `G` taking ≥2 values in that class is **not forced**.

**(VC) View-counting clauses (1-WL / `FO^2#`).** For every `R`, `Obs_{VC,R}(r)` is the multiset of `N(r)` copies of `T_{Δ,R}`. Hence a VC-clause's truth on the class is a function of `N(r)` alone (given `Δ,b,f`). At a budget with `N` pinned, every matched-`N` connected `Δ`-regular fabric has identical `Obs_{VC,R}` for all `R`; every VC-clause has the same truth value on all of them. Consequently no VC-clause at an `N`-pinned budget forces any intrinsic functional that varies among matched-`N` `Δ`-regular fabrics. (Equivalently, in the terminology of Krebs–Verbitsky: connected equal-`N` graphs are `FO^2#`-equivalent iff they have a common cover—Theorem 4.5 proof pp.17–18, Lemma 2.8 pp.9–10 `[P]`—and all connected `Δ`-regular graphs share the infinite `Δ`-regular tree as universal cover.) At an open budget, VC can only see `N`; geometry still varies within any fixed-`N` class.

**(H) Hanf/FO-local clauses.** Let `φ` be any FO sentence of quantifier rank `k` (or any clause depending only on `Obs_{H,d}` for a fixed `d`). By Hanf-locality (Libkin Theorem 4.12 `[P]`; Immerman Theorem 6.20 `[P]`), there is `d` such that truth depends only on `Obs_{H,d}`. If `G` is `Δ`-regular with girth `> 2d+1`, then every induced radius-`d` ball is the complete rooted `Δ`-ary tree of depth `d`, so `Obs_{H,d}(r)` is `N(r)` copies of that single type.
- *Exact-count form:* if two connected `Δ`-regular fabrics have the same `N` and both have girth `> 2d+1`, then `Obs_{H,d}` is identical for all `d` up to that girth bound; all FO sentences whose Hanf rank `≤ d` agree. If they differ on a geometric functional (topology, diameter, etc.), no such FO sentence forces that functional.
- *Threshold form:* on max-degree-`Δ` structures, Libkin Theorem 4.24 `[P]` gives `(d,m)` such that `A ⇆^{thr}_{d,m} B ⇒ A ≡_k B`. For `Δ`-regular fabrics of girth `> 2d+1` and `N ≥ m`, `Obs_{H,d}` is a single type with count `N ≥ m`, so threshold equivalence holds; hence **any two sufficiently large `Δ`-regular graphs of girth `> 2d+1` satisfy the same FO sentence of quantifier rank `k`, regardless of `N`**, so on the unbounded class FO cannot force a value of `N` or of `β₁ = N(Δ/2−1)+1` (topological cycle rank): a fixed FO sentence can only bound `N` by a constant depending on its quantifier rank, and pairs with `N,N' ≥ m` agree; small-`N` pinning is budget/cardinality supply. Standard existence of `Δ`-regular high-girth graphs of arbitrarily large order (Ramanujan/high-girth regular graphs as used by Linial Theorem 3.1 p.198 `[P]`; random regular graphs) supplies both bipartite and non-bipartite families, so bipartiteness is not FO-forced either; suitable choices of large high-girth regular graphs also vary diameter and spectrum (random vs structured). **Planarity** cannot be obtained from high-girth `Δ`-regular families (Euler's formula bounds the girth of a planar graph of minimum degree `≥3` uniformly; e.g. planar cubic graphs have girth `≤5`), but FO still cannot force planarity: for the `(d,m)` given by Theorem 4.24 on max-degree `≤3` graphs, start from two graphs of max degree `≤3` with the same `N` and `E`, one planar and one nonplanar (e.g. the cubic prism and `K3,3`, certified in §2.3). Replace every vertex by a triangle, attaching each incident base edge to a distinct triangle vertex: the result keeps max degree `3` (it is cubic) with the same `N,E` equality, stays planar when the base is planar (local replacement in a disk in a planar embedding), and stays nonplanar when the base is nonplanar (contracting each triangle recovers the base, hence its `K3,3` minor). Subdivide every base edge by a path of length `L>2d+1`; the resulting graphs have degree-`2` subdivision vertices, so their max degree is still `3` (which is what Theorem 4.24 requires), but they are no longer cubic. For `d<L/2` every radius-`d` ball is confined to the gadget of a single triangle or a single subdivided base edge: its type depends only on the position within that gadget, and the number of copies of each type is determined solely by `N_base`, `E_base`, `L`, and `d` (identical for the two graphs). Hence the `d`-type count functions are **equal for every type**; by Definition 4.23 (`[P]` Libkin p.61), threshold equivalence `A ⇆^{thr}_{d,m} B` asks for each type either equal counts **or** both counts at least `m`, so identical counts—whether below or above `m`—suffice. No choice of `N_base` large enough for `3N_base ≥ m` is needed (and none is available from the fixed `N_base=6` prism/`K3,3` pair); similarly the path-interior count `E_base(L−2d)` is identical in the two graphs, so no separate threshold-size requirement is needed there either. Theorem 4.24 then makes the two graphs agree on every FO sentence of quantifier rank `k`, while exactly one is planar. Thus no FO sentence of the declared kind forces planarity, bipartiteness, `β₁`, diameter or spectrum either (for the last four, use the large high-girth regular families above).

*Proof.*
- (V): induction on `R`; `∂_0(r,v)` is a single uniformly labelled node; if every vertex has degree `Δ`, the root has `Δ` children, each child is again a vertex of a connected `Δ`-regular graph and by induction its depth-`(R−1)` view is `T_{Δ,R−1}`; symmetry of local rule ensures trajectory equality by W7-B Lemma 2.1. ∎
- (VC): immediate from the multiset `N` copies; the `FO^2#`/common-cover statement is external alignment `[P]`. ∎
- (H): Since `girth(G)>2d+1`, any cycle contained in `B_G(v,d)` would have two vertices reached by paths of length `≤d` from `v` plus one edge, giving a cycle of length `≤2d+1`, contradiction. Hence `B_G(v,d)` is acyclic, and because `G` is `Δ`-regular its rooted induced ball is the complete rooted `Δ`-ary tree of depth `d`. Exact-count and threshold Hanf theorems then give the stated agreements. ∎
  *Exactness note:* the condition `girth > 2d+1` is needed for the **induced** ball to be the rooted tree; the weaker condition `girth > 2d` suffices only for vertex-ball *volumes* to agree (a cycle of length `2d+1` can lie inside `B_G(v,d)` and add an edge between distance-`d` vertices without changing ball cardinality). W7-B Lemma 2.4(6)'s ball-volume statement is unaffected; the induced-ball isomorphism used here is the sharper `2d+1` version. `[H]`

**Scope caveats (`[B]`).** (i) Ports, non-uniform initial colours, IDs, or designated constants break the view degeneracy; then V/VC clauses can distinguish local patterns around labelled vertices, but only content recoverable from those labelled views (Hanf then gives type-count restrictions). (ii) A task that counts `N` exactly is not V; it is VC/R and can force `N` trivially (resource/cardinality). (iii) The theorem is for the declared anonymous annotated-regular class; `Δ`-regularity with constant colour is what makes all views/balls identical. It is not a claim about arbitrary carrier classes. (iv) "Topological" variation here means intrinsic graph topological properties such as planarity/`β₁`; the finite matched-`N` pairs below separate planarity and other invariants, and cover pairs separate `β₁`. `β₁` is constant across matched `N=6` K3,3/prism but varies across `K4/Q3` and across the repair blow-ups inherited from W7-B.

### 2.3 Exact finite separation table `[E]` (lab `results.json`)

All quantities exact (`int`/`Fraction`); checks `130/130`.

| Pair | Status | Same | Different |
|---|---|---|---|
| `K3,3` vs prism (`N=6`, `Δ=3`) | matched-`N` regular; **V & VC identify; Hanf `d=1` separates** | `N=6`, `Δ=3`, `diam=2`, `β₁=4`, `λ_int=4`, all vertex depth-1..3 **unfolding** views identical, 1-WL one class, radius-1 unfolding view multiset identical | planarity (nonplanar vs planar), girth `4` vs `3`, bipartite `T` vs `F`, triangles `0` vs `2`, adjacency char. poly, **radius-1 induced-ball Hanf type** (triangle in prism) |
| `Q3` vs Möbius `M8` (`N=8`, `Δ=3`) | matched-`N` regular; **V, VC, and Hanf `d=1` identify; Hanf `d=2` separates** | `N=8`, `Δ=3`, `β₁=5`, `girth=4`, triangles `0`, `λ_int=4`, unfolding views identical, 1-WL one class, radius-1 induced-ball type multiset (one star type, count 8) | diameter `3` vs `2`, bipartite `T` vs `F`, adjacency char. poly, radius-2 induced-ball type multiset |
| `C6 -> C3` cover | exact cover map `i↦i mod 3`; fibrewise views equal at depths 1–3 with lifted non-uniform colouring | `β₁=1` both | `N 6/3`, `diam 3/1`, `girth 6/3`, bipartite `T/F`, char. poly `[1,0,−6,0,9,0,−4]` vs `[1,0,−3,−2]` |
| `Q3 -> K4` cover | exact cover map `[0,1,2,3,3,2,1,0]`; fibrewise views equal | — | `N 8/4`, `β₁ 5/3`, `diam 3/1`, `girth 4/3`, bipartite `T/F`, char. poly differs |
| Heawood 2-lifts `A/B` (`N=28`, `Δ=3`) | covers of Heawood (`n=14`, cubic, girth 6, bipartite); **exact Hanf `d=2` match** | both connected covers, `N=28`, `Δ=3`, girth `6`, bipartite `T`, every radius-2 induced ball the same rooted 10-vertex tree, radius-2 type multiset = `[28]` | `tr(A^6)=2820` vs `2772` (and traces agree up to `k=4`), hence nonisomorphic and different spectra; diameters both 6 |

**Planarity certificates `[E]`:** prism has an explicit sphere embedding with 5 faces (`V−E+F = 6−9+5 = 2`); `Q3` has an explicit sphere embedding with 6 faces (`8−12+6=2`); exhaustive enumeration of all `6^6 = 46,656` orientable rotation systems of `K3,3` gives maximum face count `3` (sphere requires `F=5`), certifying nonplanarity independently of citing Kuratowski (Kuratowski's theorem also gives it directly). The same enumerator finds `F=5` for prism.

**What the separations establish.** (a) V and VC cannot force planarity, girth, bipartiteness, triangles, diameter, or spectrum even at matched `N` (K3,3/prism; Q3/M8). (b) H/FO can force local motif content (triangle existence in prism) but still cannot force global topology/metric at any fixed quantifier rank (threshold Hanf high-girth argument; exact `d=2` Heawood lift witness). (c) Cover pairs show cover-invariant local observations coexist with changes in `N`, `β₁`, diameter, girth, spectrum. (d) The finite computations are witnesses, not proofs of the asymptotic statements; the proofs are the view induction and the cited Hanf theorems.

### 2.4 What local strata can force

Only functionals **determined by the declared local observation** on the fiber: e.g. local degree profiles, existence/counts of bounded-depth motifs, `N` when counting views/types, and any local-type predicate. In fiber terms, a local clause can force `G` only if `G` factors through `Obs_V/VC/H` on the fiber (W7-B Theorem 1.1); otherwise matched observation structures with different `G` are explicit non-forcing witnesses. This is not a defect of a particular theorem: it is a consequence of the observation semantics plus the model-theoretic locality theorems `[P]`.

---

## 3. Resource/cost stratum R: budgets are coordinates, not geometry

### 3.1 Proposition 2 (R-clauses restrict `c`, not intrinsic geometry) `[H]`/`[E]`

Let `φ` be a conjunction of R-atoms and any local V/VC/H clauses.

1. The fiber `F` is `ℜ_loc ∩ {r : c(r)≤c₀ and R-atoms hold}`: R-atoms restrict the cost/budget coordinates (`N`, `Δ`, `b`, `f`, block/template count, supplied metric `d`, density `M_N`, supplied doubling `δ_N`, decoder/anchor descriptors). They impose no further intrinsic geometric condition.
2. If the budget class admits matched local-type pairs with different intrinsic `G` (as in §2.3), then adding R-atoms consistent with that budget does not force `G`. In particular `N`, `Δ`, `b` are resource/cardinality coordinates, not a geometry value; `β₁`, planarity, diameter, bipartiteness, spectrum, and graph-metric doubling still vary in the matched-`N` pairs.
3. **Budget-pinning caveat:** a budget can make `G` constant by making the subfiber geometrically rigid. E.g. the regular-class budget `Δ=3, N=4` leaves only `K4`; all functionals are constant. This is *supply by the budget class*, not task-derived forcing (W7-B Corollary 1.4 `[I]`). Any claim that "the task forces geometry" on such a budget must exhibit the pinning atom and treat it as supplied structure.
4. **Supplied A4 metric/density/doubling are R coordinates.** On the same carrier `P6` and same local rule/interface, the path shortest-path metric `d_path` and the equilateral unit metric `d_eq(v,w)=1 (v≠w)` both satisfy "every direct causal step has length `≤1`", but
   - `d_path`: `M=3` (max unit ball), exact `λ_int=3`, diameter `5`;
   - `d_eq`: `M=6`, exact `λ_int=6`, diameter `1`.
   Hence `(M,δ)` can be changed on one carrier/behavior without changing any intrinsic carrier structure. A bound on supplied `M` or `δ_N` is a *cost-coordinate* statement, not geometry forcing. With `M_N` allowed to grow, a fast-readout inequality can be satisfied at bounded supplied `δ_N` by inflating `M_N`; only when the supplied metric is pinned to the canonical graph metric (`M≤Δ+1`) does the metric bound become an intrinsic *graph-presentation* statement (§4) (W6-C §4.2, W7-B Prop. 4.1 `[I]`; reproduced `[E]`).
5. **Repair/accumulation as R + supplied interface/template.** W7-B Theorem 3.1/Corollary 3.3 `[I]` (from W6-C) fits the classification as follows: the hardened repeated-fault task supplies the block template `K_{f+2}`, decoder, writes, fault budget `f`, and capacity `n=Θ(N)` (R + P-interface content), with fixed local rule `h` and no access/naming clause. Every `K_{f+2}` block blow-up `B_f(G)` is in the fiber; finite `f=1,n=4` witnesses `P4,C4,K4,star4` (blow-up `N=18,20,24,18`, diameters `13,9,7,9`, separators `1,2,3,1`, all `40,476` adaptive transitions pass), and asymptotic bases path/cycle/torus/binary tree/(conditional expander) give diameters `Θ(N)/Θ(√N)/Θ(log N)`, balanced separators `Θ(1)/Θ(√N)/Θ(N)`, bounded vs unbounded graph-metric doubling. Therefore the fiber contains arbitrary variation in topology, doubling, diameter exponent and separator class; the forced content is exactly the supplied local template/degree/decoder and coding/resource inequalities (§4.1). No universal 1-D impossibility is claimed (Gács boundary preserved in W6-C).

*Proof.* (1)–(3) are definitional + §2 witnesses. (4) exact finite computation `[E]`. (5) inherited proof of W6-C/W7-B `[I]`; not re-proved here. ∎

---

## 4. Operational access stratum A: ball-volume inequalities and presentation-relative divergence

### 4.1 Setup and exact theorem

Declare the realization class `ℜ_gather` of finite connected simple graphs `G=(V,E)` with max degree `Δ`, canonical graph shortest-path metric `d_G`, alphabet `≤b` bits/event, a supplied anchor `a`, a source-separated interface carrying an `n`-bit record (distinct source vertices/events, `≤b` bits per event), and a supplied decoder `D` that recovers the record from the radius-`R` causal cone of `a` (static/single-layer specialization of W6-C/W7-B §5.2). The task `b_gather(n,R)` is the access clause `Access(a,S,n,b,R)`: all source events have causal paths of length `≤R` to the anchor output. It names no metric, diameter, doubling or topology.

**Theorem 3 (access classification) `[H]`; `[I]` W6-C §4.2/W7-B Thm 5.2 for the R=O(log n) case; generalized threshold `[H]`.**

**(i) Cone/ball lower bound.** Every `r⊨Access` satisfies
\[
\#\text{sources}\ \ge\ \left\lceil\frac{n}{b}\right\rceil,\qquad
|B_G(a,R)|\ \ge\ \left\lceil\frac{n}{b}\right\rceil .
\]
*Proof.* A causal path of length `≤R` from a source to the anchor output projects to a graph walk of length `≤R`, so every source vertex lies in `B_G(a,R)`. Source separation plus `≤b` bits per source event gives at least `⌈n/b⌉` distinct source vertices. (Equivalently in the bit-count form: the radius-`R` static cone carries at most `b|B_G(a,R)|` bits and `D` is injective on `2^n` records.) ∎

**(ii) Exact doubling inequality.** Let `λ_G` be the (asymptotic) graph-metric doubling constant: every ball of radius `t>0` can be covered by `λ_G` balls of radius `t/2`; `δ_G:=log₂λ_G`. Then for every vertex `v` and integer `R≥1`,
\[
|B_G(v,R)|\ \le\ (\Delta+1)\,\lambda_G^{\lceil\log_2 R\rceil}\ \le\ (\Delta+1)(2R)^{\delta_G}.
\tag{4.1}
\]
Consequently every realization of `Access(a,S,n,b,R)` satisfies
\[
\delta_G\ \ge\ \max\!\left(0,\ \frac{\log_2\!\big(n/(b(\Delta+1))\big)}{\log_2(2R)}\right).
\tag{4.2}
\]
*Proof.* Cover `B_G(v,R)` by `λ_G` balls of radius `R/2`; iterate `k=⌈log₂R⌉` times until radius `≤1`. Each radius-1 closed ball in a graph of max degree `Δ` has at most `Δ+1` vertices, so `|B_G(v,R)| ≤ λ_G^k(Δ+1)`. Since `k ≤ 1+log₂R`, `λ_G^k ≤ λ_G·R^{log₂λ_G} = (2R)^{δ_G}` (using `2^{δ_G}=λ_G`). Combining with (i) gives (4.2). ∎
The finite-discrete lab verifies the exact integer-radius analog `|B(v,R)| ≤ (Δ+1)λ_int^{⌈log₂R⌉}` for every vertex and radius of all lab graphs `[E]`; the asymptotic inequality is analytic.

**(iii) Exact scaling threshold.** Fix `Δ,b` and let `n→∞`, `R=R(n)`.
- If `log R = o(log n)` — equivalently `R = n^{o(1)}`, in particular `R=O(log n)` — then `δ_G ≥ (1−o(1))\log₂ n / \log₂(2R) → ∞`. Every realization has **unbounded graph-metric doubling** in the declared presentation.
- If `R = Θ(n^{1/d})` for a fixed `d≥1`, then (4.2) gives only the finite lower bound `δ_G ≥ d(1+o(1))`; it does **not** force divergence. A `d`-dimensional torus grid with `n` sources and `R=Θ(n^{1/d})` is a realization with bounded `δ_G` (for `d=2`, a 2-D torus with `R=Θ(√n)`, `δ_G=Θ(2)`).
- More generally, if `R = n^{α+o(1)}` with `α>0`, then `δ_G ≥ (1/α)(1−o(1))`. The exact criterion for (4.2) to diverge is `log R = o(log n)`.

Thus the sub-polynomial-depth clause is the load-bearing hypothesis; `R=O(log n)` is the strongest divergence regime, and `R=Θ(√n)` destroys the divergence completely. This sharpens W7-B Theorem 5.2, which stated the `R=O(log n)` divergence case without the exact threshold or the polynomial-depth separation. `[H]`

**(iv) Not value forcing; no topology selection.** `Access` forces an inequality, never constancy of a metric/topological value.
- Complete binary tree (root anchor, max degree 3, `R=Θ(log n)`, planar, `β₁=0`, balanced separator 1, unbounded doubling) and bounded-degree expander (`R=Θ(log n)`, nonplanar for large `n`, `β₁=Θ(n)`, separator `Θ(n)`, unbounded doubling) both realize `Access`; so neither planarity, `β₁`, separator class, nor any geometry value is selected.
- At polynomial depth, a planar square grid has `R=Θ(√n)`, bounded graph-metric doubling and `β₁=Θ(n)`; non-planar torus grids also have bounded doubling; complete binary trees have `R=Θ(log n)` and hence satisfy any relaxed access bound `R≤C√n` with unbounded doubling. So even the readout-radius growth class and bounded-doubling regime do not select topology or planarity.
- **Exact finite witnesses** `[E]`: `K3,3` and prism both satisfy `Access(a=0, S=all vertices, n=6, b=1, R=2)` (diameter 2 both; cone covers all 6 vertices); their planarity, girth, bipartiteness and triangle count differ. `Q3` and `M8` both satisfy `Access(a=0, S=all vertices, n=8, b=1, R=3)`; diameters 3 vs 2, bipartiteness T vs F, spectra differ. Both pairs have matched `N`, `Δ`, `b`, `R`, `n`, and same local unfolding views. (The anchor-rooted induced local type can distinguish K3,3/prism at depth 1; the access clause alone still does not.)
- No physical curvature/dimension claim: `δ_G→∞` says bounded doubling fails, compatible with trees and expanders; low diameter ≠ dimension (tree/expander log diameter, unbounded doubling; torus bounded doubling, polynomial diameter) (W6-C §4.2 `[I]`; W7-B §5.2 `[I]`).

**(v) Supplied-metric form: only supplied coordinates.** If `d` is an arbitrary supplied A4 metric (not pinned to the graph metric), with unit-ball density `M_N` and doubling `δ_N` (possibly growing), and fault budget `f_N`, the inherited single-anchor volume–coding bound is
\[
M_N(2R_N)^{\delta_N}\ \ge\ \frac{n_N}{b}+r_{2^b}\!\left(\frac{n_N}{b},f_N\right)
\tag{4.3}
\]
(`[I]` W6-C §4.2 / W5 T13-B; the exact `r_{2^b}` values are inherited, not re-derived; `f_N=0` for the fault-free access clause above). This is a **supplied-coordinate** inequality: `M_N` may grow, and `δ_N` may be made finite or large independently on the same carrier. The same carrier `P6` admits `(M,λ)=(3,3)` and `(6,6)` under the two admissible A4 metrics of §3.1, both with all direct causal steps `≤1` `[E]`. Only in the specialization where the supplied metric is pinned to the canonical graph metric (so `M≤Δ+1` is fixed by degree) does (4.2)–(4.3) impose an intrinsic graph-presentation doubling lower bound; even then it is intrinsic to the presentation, not representation-invariant.

**(vi) Presentation relativity under subdivision.** Let `G'` be the 2-subdivision of `P6` (every edge replaced by a path of length 2): `N` changes `6→11`, edges `5→10`, `β₁=0` and bipartiteness are unchanged (same 1-complex topology: a tree), diameter changes `5→10`, and the maximum distance from the anchor (vertex 0) to the six original source vertices changes `5→10`. A fixed access clause with `n=6, b=1, R=5, anchor 0` is satisfied by `P6` and **violated** by its subdivision `[E]`. In general uniform `K`-fold edge subdivision multiplies distances between original vertices by `K`, turns `N` into `N+(K−1)|E|`, and scales diameter and every depth budget by `K`; so the forced `δ_G` bound depends on the presentation. The finite `λ_int` may change under non-uniform subdivision, and Gupta–Krauthgamer–Lee's weighted edge-length/subdivision remark (`[P]` p.4) shows the doubling constant is not generally subdivision-invariant. Therefore all access-clause metric conclusions are **presentation-relative bounds**, not representation-invariant geometry values. No representation-invariant intrinsic metric/topological value is forced by `A`. `[H]`/`[B]`

---

## 5. Interface pattern stratum P: monotone order-dimension bounds, not spatial/metric geometry

### 5.1 Definitions and exact results

For a finite strict poset `P=(X,<)`, the **Dushnik–Miller order dimension** `dim_OM(P)` is the least number of linear orders on `X` whose intersection is `≤_P` (equivalently the least `d` such that `P` embeds into a product of `d` chains) (Bergman Definition 1.1 p.2 `[P]`). Let `S_n` be the **standard example**: `2n` elements `a_1,…,a_n,b_1,…,b_n` with `a_i<b_j` iff `i≠j` and no other strict comparabilities (`[P]` Bergman eq. (1.6) p.2).

**Lemma 4.1 (monotonicity under induced subposets) `[H]`.** If `Q` is an induced subposet of `P`, then `dim_OM(Q) ≤ dim_OM(P)`.
*Proof.* Restrict each linear order of a realizer of `P` to `Q`. The intersection of the restricted orders is exactly `≤_Q` (comparisons between elements of `Q` are unchanged by restriction), so it is a realizer of `Q` of the same size. ∎

**Theorem 4.2 (`dim_OM(S_n)=n`) `[H]`/`[P]`.** `dim_OM(S_n)=n` for `n≥2`.
*Proof.* Lower bound: let `L_1,…,L_m` be a realizer. For each `i`, since `a_i,b_i` are incomparable in `S_n`, some `L_{t(i)}` must place `b_i<a_i`. No single linear order can reverse two distinct diagonal pairs: if `b_i<a_i` and `b_j<a_j` for `i≠j`, then using the required `a_i<b_j` and `a_j<b_i` we get `b_i<a_i<b_j<a_j<b_i`, a cycle in a total order. Hence the `t(i)` are `n` distinct orders and `m≥n`. Upper bound: for each `i`, define the linear order `L_i` by the blocks
\[
\{a_j\ (j\ne i),\ \text{in increasing }j\},\quad b_i,\quad a_i,\quad \{b_j\ (j\ne i),\ \text{in increasing }j\}.
\]
Each `L_i` respects all `a_j<b_k` (`j≠k`): if `j≠i`, `a_j` is in the first block before all `b`'s; if `j=i`, `a_i` is after `b_i` and before all `b_k` (`k≠i`). The intersection contains all cross relations `a_j<b_k` (`j≠k`); `L_i` puts `b_i<a_i`, removing the diagonal; for `j≠k`, `L_j` and `L_k` order `a_j,a_k` oppositely and `b_j,b_k` oppositely, removing within-block comparisons. Hence the intersection is exactly `S_n` and `dim_OM(S_n)≤n`. ∎
(Bergman p.2 gives the same lower-bound idea and the embedding of `S_n` into `2^n` for the upper bound `[P]`; the explicit corrected `n`-order realizer above is the W7-B correction to W1 H3. `[I]`/`[H]`)

**Theorem 4.3 (pattern forcing, boundary, and non-forcing of metric/topology) `[H]`/`[E]`.** Let event-order fabrics be finite strict causal posets with designated interface events `D` and boundary I/O.

1. **Pattern clause.** Let `b_{S_n}` be the task `Pattern(D,S_n)`: the designated `2n` events are distinct and the induced causal order on `D` is exactly `S_n`. Then every `r⊨b_{S_n}` has `dim_OM(C(r)) ≥ n`. There are no metric, dimension, topology or "order-dimension" words in the clause—but the clause explicitly supplies the exact relation pattern on the designated interface events.
   *Proof.* `D` induces `S_n`, so by Lemma 4.1 and Theorem 4.2, `dim_OM(C(r)) ≥ dim_OM(S_n)=n`. ∎
2. **Boundary I/O alone does not force.** Give both fabrics the trivial boundary behavior "no inputs; one designated output event with constant value 0". The `S_n`-fabric with the output attached irrelevantly has `dim_OM≥n`; the **central coordinator** `C_n` with all pairs `a_i<b_j` (including `i=j`) and no within-block comparabilities has the same trivial boundary I/O and `dim_OM(C_n)=2` for `n≥2`: the two linear orders
   `a_1<…<a_n<b_1<…<b_n` and `a_n<…<a_1<b_n<…<b_1`
   (both put all `a`'s before all `b`'s and reverse the order within each block) intersect to give all cross relations `a_i<b_j` (including the diagonal) and no within-block comparisons, and `C_n` is not a chain (two distinct `a`'s are incomparable), so `dim_OM≥2`. Hence the explicit non-interference/order pattern in `b_{S_n}` is load-bearing; boundary I/O alone is non-forcing. `[H]`/`[E]` (lab checks explicit two realizers for `n=2,3,4`).
3. **Order dimension is not metric/topological geometry, and P-clauses do not force carrier metric/topology.** Extend `S_n` by a chain `c_1<…<c_L` below all `a_i` (so `c_L<a_i` and, by transitivity, all `c_t<b_j`), leaving the designated `S_n` elements' induced order unchanged. For `n=3`, `L=0` vs `L=4`:
   - induced subposet on the 6 designated events is exactly `S_3` in both;
   - explicit `3`-order realizers (prefix `c_1<…<c_L`, then `a_j (j≠i)`, `b_i`, `a_i`, `b_j (j≠i)`) are linear extensions and their intersection is exactly the extended poset, so `dim_OM=3` in both (lower bound by induced `S_3`, upper by the realizer);
   - Hasse-diagram invariants differ exactly: `L=0`: `N=6` elements, `6` edges, `β₁=1`, diameter `3`, height `2`; `L=4`: `N=10` elements, `12` edges, `β₁=3`, diameter `5`, height `6`.
   Thus a P-clause forces only the monotone order lower bound on the designated subobject; the whole carrier's Hasse topology/metric can vary. No implication from `dim_OM` to graph metric doubling, diameter, `β₁`, planarity, or a spatial/metric dimension is available. `[E]`
4. **Finite enumeration `[E]`.** `S_2,S_3,S_4` have `6,48,720` linear extensions; the histogram of reversed diagonal pairs is `{0:4,1:2}`, `{0:36,1:12}`, `{0:576,1:144}`: no linear extension reverses two diagonals (verifying the lower-bound cycle argument) and every diagonal is reversible (so each must be witnessed). The corrected `n`-order realizers check; the naive W1-H3 order ("`b_i` first, then all `a`'s") is not a linear extension for `n≥2`, as recorded in W7-B §5.1. The coordinator two-order realizers check for `n=2,3,4`.

**Classification status of P.** `P` is *not* an anonymous local clause (it names and constrains designated interface events/constants). It can force a **monotone inequality** `dim_OM≥n` because the exact pattern is supplied as a witness and order dimension is monotone under induced subposets. It cannot force a **value** of `dim_OM` (extensions can have higher dimension? For our chain extension dim stays `n`; in general extensions can increase dimension, so `b_{S_n}` only forces `≥n`), nor any metric or topological property of the carrier. This is a positive forcing boundary: exact, but order-theoretic and pattern-supplied, not emergent spatial geometry.

---

## 6. Naming stratum G, synthesis theorem, and the classification table

### 6.1 Naming clauses supply geometry

**Proposition 5.1 `[H]`/`[D]`.** A G-clause `θ(r)∈A` (or an isomorphism/class predicate such as "is a grid", "is planar", "`δ_G≤λ`") forces `θ(r)∈A` on its fiber **by definition**. Constancy `|G(F)|=1` follows only if `A` is a singleton or additional clauses/budget pin the value; a bound `θ(r)≤D` does not force a value. Naming clauses are the formal counterpart of "supplying geometry", not deriving it; they are included in `ℒ_T` so that tasks that explicitly mention geometry are not silently conflated with operational clauses.

### 6.2 Synthesis classification theorem

**Theorem 5.2 (forcing power of `ℒ_T` on the declared classes) `[H]`/`[D]`.** Let `φ∈ℒ_T` be a task sentence, `c₀` a budget, `F=ℜ_φ(c₀)≠∅`, and `G` an intrinsic functional in the order, topological, or metric-presentation class. Then:

1. **Observation-determined content.** If `φ` consists only of V/VC/H/R clauses, then `φ` has no non-local clause; any constancy of `G` on `F` is a consequence of the observation data selected by `φ` and the budget atoms (including the degenerate case where those clauses/budget restrict `F` to a single `G`-value—observation/budget pinning, not a non-local necessity). On the anonymous regular class, for each fixed such `φ` the matched-observation or threshold-Hanf pair lies in the fiber: V leaves every intrinsic functional varying among regular fabrics (except view-determined content); VC leaves every intrinsic functional varying among matched-`N` regular fabrics; H leaves every intrinsic functional varying among matched-type high-girth fabrics (or threshold-equivalent large high-girth fabrics); R adds only budget coordinates. Exact witnesses are in §2.3 and §3.1. In particular no such clause forces planarity, `β₁`, diameter, girth, spectrum, or graph-metric doubling unless the budget already pins it.
2. **Operational access.** If `φ` contains an A-clause, it forces the ball-volume inequality (4.1)–(4.2) and the divergence (4.2) when `R=n^{o(1)}` (with `Δ,b` fixed), but no value, topology, or geometry class; finite matched witnesses and tree/expander/torus families show variation. With an arbitrary supplied A4 metric only the supplied coordinate inequality (4.3) is forced; the same carrier admits different `(M,δ)`. All metric conclusions are presentation-relative under subdivision.
3. **Interface pattern.** If `φ` contains a P-clause `Pattern(D,P₀)`, it forces monotone order bounds `dim_OM(C(r)) ≥ dim_OM(P₀)` (in particular `≥n` for `S_n`) on the designated subobject. The boundary I/O alone admits the dimension-2 coordinator; the pattern does not force metric/topological properties of the carrier (Hasse extension witness).
4. **Naming/supply.** If `φ` contains a G-clause, its geometric content is supplied/definitional.
5. **Conjunctions and pinning.** For a Boolean combination, the fiber is the intersection; a conjunction of clauses from different strata can only shrink the fiber. If the intersection still contains one of the variation witnesses (same local data, same budget satisfactions, same pattern truth, same access satisfaction), `G` is not forced. Constancy in a conjunction can arise from (a) local observation determining `G`, (b) a P-clause's monotone bound together with extra clauses pinning the value, (c) a G-clause, or (d) budget-pinning. The classification does not claim that every conceivable combination is covered by the listed finite witnesses; it claims exact per-stratum forcing and the separations exhibited, with the semantic scope of `ℒ_T` fixed above.
6. **No representation-invariant intrinsic geometry value.** No clause in V/VC/H/R/A/P forces an intrinsic metric or topological **value** without naming/pinning or a supplied pattern; in particular no representation-invariant metric/topological value is forced. Order dimension is forced only as a monotone lower bound from an explicit supplied order pattern.

*Proof.* Case analysis on the highest clause stratum present, using W7-B Theorem 1.1 (forcing = constancy on the fiber; recoverability condition), §2 Theorems, §3 Prop. 2, §4 Theorem 3, §5 Theorem 4.3, Prop. 5.1, and the witness pairs. Any constancy not covered by (a)–(d) would require a witness pair to fail to lie in the fiber; the table records the pairs showing non-forcing for each stratum. ∎

### 6.3 Classification table (clause stratum × invariant class)

| Clause stratum | What it constrains | Order dim | Topological (`β₁`, planarity, homeomorphism type) | Metric-presentation (diam, girth, `δ_G`, spectrum) | Supplied/cost (`d,M_N,δ_N`, template, decoder) | Example / witness |
|---|---|---|---|---|---|---|
| **V** unfolding-view set, N-blind | anonymous rooted view set at depth `R` | not forced | not forced | not forced (even `N` varies) | no | K3,3 vs prism; C6/C3 cover; all regular fabrics share views `[E]`/`[H]` |
| **VC** unfolding-view counts (=1-WL/`FO^2#`) | multiset of rooted view types | not forced at matched `N` | not forced at matched `N` | not forced at matched `N` (N is visible) | no | K3,3/prism, Q3/M8 matched `N`; cover-equivalence `[P]`/`[E]` |
| **H** Hanf induced-ball counts (FO-local) | counts of induced rooted `d`-ball types | not forced (global order not FO) | not forced at fixed rank (threshold Hanf: high-girth regular for `β₁`/bipartite/diam/spectrum; blown-up/subdivided planar vs nonplanar max-degree-3 pair for planarity; exact `d=2` covers for spectrum) | not forced at fixed rank | no | Q3/M8 `d=1`; Heawood 2-lifts `d=2` exact; Thm 4.24 families `[E]`/`[P]` |
| **R** resource/budget atoms | `N,Δ,b,f,n`, template, supplied metric `d,M,δ`, decoder | no | no (matched-`N` pairs vary; budget-pinning is supply) | only budget inequalities; supplied `(M,δ)` varies on same carrier | yes, by declaration | P6 path vs equilateral metrics; N=6 matched pairs; K4 pinning; repair blow-ups `[E]`/`[I]` |
| **A** operational access | causal depth `≤R` from sources to anchor, supplied decoder | no | no | forces ball-volume inequality and `δ_G` divergence iff `R=n^{o(1)}`; not values; presentation-relative | no (unless A4 form: supplied `M,δ` inequality) | K3,3/prism `R=2,n=6`; Q3/M8 `R=3,n=8`; P6 vs 2-subdivision; tree/expander/grid `[E]`/`[H]` |
| **P** interface pattern `Pattern(D,P₀)` | exact relation pattern on designated events | forces monotone lower bound `dim_OM≥dim_OM(P₀)` (≥n for S_n); not a value | no (Hasse extension varies) | no (Hasse extension varies) | no | S_n vs coordinator (dim n vs 2); S3 vs S3+chain4 (β₁ 1 vs 3, diam 3 vs 5) `[E]`/`[H]` |
| **G** geometric naming | names `θ` or class | definitional supply | definitional supply | definitional supply | may constrain supplied data | `diam≤D`, `planar`, `δ_G≤λ`, "grid" `[D]` |

### 6.4 Exact separations between candidate classes

- **V vs VC:** `C3` vs `C6` cover pair: `Obs_V` singleton at all depths for both while `Obs_VC` counts 3 vs 6; VC can see `N`, V cannot. `K3,3`/prism matched `N=6` defeat VC as well as V.
- **VC vs H:** `K3,3` vs prism are VC-equivalent (all unfolding views identical, 1-WL one class) but **not** Hanf `d=1` equivalent (prism's radius-1 induced ball has adjacent neighbours/triangles). `Q3` vs `M8` are V, VC and Hanf `d=1` equivalent but **not** Hanf `d=2` equivalent (radius-2 balls 7 vs 8 vertices). This separates the three local strata exactly `[E]`.
- **H vs global geometry:** threshold Hanf + high-girth regular families: any fixed FO sentence agrees on sufficiently large high-girth bipartite vs non-bipartite (or planar vs non-planar) `Δ`-regular fabrics; exact matched-N Heawood 2-lifts agree on all radius-2 induced-ball counts while `tr(A^6)` differs `[P]`/`[E]`.
- **Access vs naming:** access forces inequality/divergence only; naming forces values by definition. K3,3/prism and Q3/M8 realize the same access clause with different topology/diameter; tree vs expander both satisfy log-depth access with different topology; torus satisfies polynomial-depth with bounded doubling while tree/expander have unbounded doubling `[E]`/`[H]`.
- **Pattern vs boundary I/O:** `S_n` forces `dim_OM≥n`; coordinator `C_n` has same boundary I/O and `dim_OM=2` `[E]`/`[H]`.
- **Pattern vs metric/topology:** Hasse extension `S3` vs `S3+chain4` preserves dim=3 but changes `β₁`/diameter `[E]`.
- **Supplied metric vs intrinsic graph metric:** same carrier `P6` with path vs equilateral A4 metrics gives `(M,λ)=(3,3)` vs `(6,6)`; intrinsic graph metric is fixed path `[E]`.
- **Presentation vs representation-invariance:** `P6` vs 2-subdivision same tree topology (`β₁=0`) but `N`, diameter and required access depth change `[E]`; uniform subdivision is a quasi-isometry changing the metric value/budget.
- **Selection triviality limit:** if the task language allowed arbitrary predicates `𝔅=2^ℜ`, every functional is forced by the behavior selecting its preimage (W7-B Prop. 1.2 `[I]`); our classification is for the declared operational/local/interface/naming language, not arbitrary subsets.

---

## 7. Relation to W7-B, W5 T13, W6-C: what is advanced

| Prior result | Restatement/advance in W8-C |
|---|---|
| W7-B Theorem 2.2 (all `Δ`-regular constant-colour fabrics have same rooted depth-`R` views; view-local non-forcing) | Placed as stratum **V**; extended with **VC** (multiset/1-WL/`FO^2#`, matched `N` via common cover, Krebs–Verbitsky primary) and **H** (Hanf/FO induced-ball types, threshold high-girth non-forcing, exact `d=1`/`d=2` witnesses). Corrected precision: induced-ball tree condition `girth>2d+1`; `2d<girth` suffices only for ball volumes. |
| W7-B Corollary 2.5 (cover lifting; `N,β₁`, diam, girth, spectrum, ball volumes vary) | Retained as exact cover witnesses `C6→C3`, `Q3→K4`, and extended by Heawood 2-lifts (exact Hanf `d=2` match with spectral variation); classified under V/VC/H + R. |
| W7-B §3/W6-C (hardened repair blow-ups non-forcing; template supplied) | Classified as **R + P-interface** (supplied template/decoder/fault budget, no A/G clause); inherits finite/asymptotic variation; forced content is supplied local template/resource inequalities. |
| W7-B §4.1/P6 prop (supplied A4 metric/density/doubling; two metrics on P6) | Classified under **R** (and supplied-A4 form of **A**); kept distinct from intrinsic graph-metric `δ_G`; reproduced `(M,λ)=(3,3)` vs `(6,6)` `[E]`. |
| W7-B Theorem 5.1 (order dimension forcing via `S_n`; corrected H3 realizer) | Classified as **P** monotone lower bound; added exact boundary `C_n` dim 2 (`n=2,3,4` realizers), Hasse extension witness showing `P` forces no carrier metric/topology; finite `S_2,S_3,S_4` enumeration `[E]`. |
| W7-B Theorem 5.2 (graph-metric doubling divergence for `R=O(log n)`) | Generalized to exact scaling: `δ_G ≥ max(0, log₂(n/(b(Δ+1)))/log₂(2R))`; divergence iff `R=n^{o(1)}`; `R=Θ(n^{1/d})` yields only finite `δ_G≥d`; added exact finite ball/doubling checks and subdivision presentation witness. |
| W5 T13/W6-C supplied metric/density/doubling qualifications; no topology/dimension selection | Preserved explicitly; no physical curvature/dimension claim; `δ_N` supplied and may grow; graph-metric `δ_G` is presentation-relative; low diameter ≠ dimension. |
| W7-B open `[O]`: task-language classification | Partially resolved for the declared six-stratum language `ℒ_T`: exact semantic classification with positive statements, non-forcing witnesses, and class separations. Not a universal classification of all predicates/logics (`[O]` remains outside `ℒ_T`). |

**What actually changed conceptually.** W7-B established individual non-forcing theorems plus two narrow positive-forcing boundaries. This lane shows that those boundaries are exactly what the semantic strata predict: local strata cannot force geometry values; an operational access clause forces a presentation-relative metric inequality/divergence with an exact scaling threshold; an interface order pattern forces an order-theoretic monotone lower bound; resource/budget/supplied-metric clauses are coordinates; naming clauses are supplies. The surprising negative is the exact separation of **VC/1-WL from full FO/Hanf**: full FO sees local motifs (triangles) that view-local/1-WL tasks cannot, yet by threshold Hanf still cannot force any global geometry value at fixed quantifier rank. The surprising positive boundary remains order dimension (pattern-supplied, not metric) and graph-metric doubling divergence (presentation-relative, sub-polynomial-depth-supplied).

---

## 8. External primary-source ledger (read this pass)

1. **[P] L. Libkin**, *Elements of Finite Model Theory*, Springer (book PDF dated February 7, 2012; ISBN/Springer 2004), PDF `https://homepages.inf.ed.ac.uk/libkin/fmt/fmt.pdf`. Read here: §4.1–§4.6, specifically Definition 4.3 (`⇆_d`, printed p.47/PDF p.59), Lemma 4.5 (counting neighborhood types, p.47), Definition 4.6 (Hanf-locality, p.47), connectivity not Hanf-local (p.48), Definition 4.7/4.8 (Gaifman locality, pp.48–49), Lemma 4.9, Corollary 4.10 (p.50), Theorem 4.11 (Hanf-local non-Boolean ⇒ Gaifman-local, p.51), **Theorem 4.12** (every FO query is Hanf-local; `hlr(Q) ≤ (3^k−1)/2` for quantifier rank `k`, printed p.52/PDF p.64), Corollary 4.13, **Theorem 4.22** (Gaifman normal form, p.60/PDF p.72), Definition 4.23 (threshold equivalence, p.61), **Theorem 4.24** (threshold Hanf-locality on bounded-degree structures, p.61), §4.6 bibliographic notes (Hanf 1965; finite version Fagin–Stockmeyer–Vardi; Gaifman 1982, p.62). Used for Hanf/Gaifman/1-WL-versus-FO statements. (The book is an authoritative textbook, not the original 1982/1965 papers; original attributions recorded from §4.6.)

2. **[P] N. Immerman**, *Descriptive Complexity*, Springer, Chapter 6 “Ehrenfeucht–Fraïssé Games,” PDF `https://people.cs.umass.edu/~immerman/book/ch6.pdf`. Read: Definition 6.19 (Gaifman graph and `d`-type, book p.128/PDF p.12), **Theorem 6.20 (Hanf's Theorem)** (if `A,B` have exactly the same number of elements of each `2r`-type then `A≡_r B`, book p.129/PDF p.13), proof via EF game, Proposition 6.23 (acyclicity not FO, pp.129–130), Exercise 6.25 (two-colourability/connectivity not FO, p.131). Used as a second primary textbook statement of exact-count Hanf locality.

3. **[P] A. Krebs, O. Verbitsky**, “Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth,” arXiv:1407.3175v2 [cs.LO], 29 Jan 2015, 25 pp., DOI 10.48550/arXiv.1407.3175, PDF `https://arxiv.org/pdf/1407.3175v2` (abstract page `https://arxiv.org/abs/1407.3175`). Read: §1 pp.1–4 (covering maps p.5 definition; Angluin's observation that covering graphs are indistinguishable in local distributed computation p.2; color refinement and `FO^2#` relation pp.3–4; ports remark p.4); Lemma 2.4 (universal covers of covers isomorphic, p.6); §2.3 Equation (1) color refinement p.8 and **Lemma 2.6** (`U_x^i(G) ≅ U_y^i(H)` iff colour `C_i(α(x))=C_i(β(y))`, p.8); **Lemma 2.7** (truncation depth `2n−1` suffices, p.9); **Lemma 2.8** (common cover equivalences, pp.9–10); Lemma 3.1 (bisimulation game iff colours equal, p.11); **Theorem 3.2** (n-vertex graphs with truncated universal covers equal up to `2n−16√n` yet non-isomorphic universal covers, p.11); Remark 3.5 (port-numbered analogue pp.14–15); Lemma 4.1 (`C_i` colours definable in `FO^2#` quantifier depth i, p.16); Lemma 4.3 (FO^2# equivalence for equal-N connected graphs, p.17); **Theorem 4.5 proof** (common-cover problem P-complete; connected equal-N graphs are FO^2#-equivalent iff common covering graph, p.18); **Theorem 4.6** (`FO^2#` distinguishing depth bound `n+1`, lower `n−8√n`, p.18). Used for VC/1-WL/FO^2# and cover-invariance and the equal-N common-cover characterization; not used for physical claims.

4. **[P] N. Linial**, “Locality in Distributed Graph Algorithms,” *SIAM J. Comput.* **21**(1), 193–201 (February 1992), DOI 10.1137/0221015; PDF `https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf`. Read: abstract and §1 pp.193–194 (local data, distributed model, `O(diam(G))` upper, local-vs-global classification question), **Theorem 2.1** (MIS/3-colouring on n-cycle `Ω(log* n)`, p.195), Theorem 2.2 (2-colouring n-cycle `n−1`, p.196), Proposition 2.3 (neighborhood graphs, p.197), Corollary 2.1 (randomization does not help for colouring, p.197), Theorem 3.1 (colouring d-regular tree radius r in time `≤2r/3` needs `Ω(√d)` colours; uses d-regular Ramanujan graphs `R_{d,n}` with cycle lengths `≥(4/3)log n/log(d−1)`, p.198), Theorems 4.1–4.2 (`O(Δ²)`-colouring in `O(log* n)`, pp.198–200). Used for local-vs-global distributed task framing and as a primary reference for high-girth regular graphs (Ramanujan graphs) used in threshold Hanf non-forcing.

5. **[P] A. Gupta, R. Krauthgamer, J. R. Lee**, “Bounded Geometries, Fractals, and Low-Distortion Embeddings,” *Proc. 44th IEEE FOCS* (2003), PDF `https://www.cs.princeton.edu/courses/archive/spr05/cos598E/bib/Gupta-bounded-geometries-fractals.pdf`. Read: abstract p.1 and §1.1–1.2 pp.1–2 (doubling constant “every ball covered by λ balls of half the radius”, `dim(X)=log₂ λ`; graph shortest-path metrics; `r`-net definition), §1.3 pp.2–3 (balls vs diameter definition; KR-dimension; local density β(G)), **Proposition 1.1** (`|B(x,t)∩Y| ≤ λ^{⌈log₂(t/r)⌉}` for an `r`-separated net `Y`, p.3), and §2.1 p.4 remark “Notice that subdividing edges might increase the doubling constant; consider for instance an n-leaf star with edge lengths 2^i …”. Used for the doubling definition, ball-cover iteration, and presentation-relativity of doubling under subdivision.

6. **[P] G. M. Bergman**, “Some frustrating questions on dimensions of products of posets,” preprint; *Discrete Mathematics* **349**(6) (June 2026) 115002, DOI 10.1016/j.disc.2026.115002; PDF `https://math.berkeley.edu/~gbergman/papers/poset_dim.pdf`. Read: §1 p.1 (Szpilrajn's theorem eq. (1.3)), **Definition 1.1** (poset dimension, p.2), standard example eq. (1.6) p.2, proof `dim(S_n)=n` p.2, case n=2 p.3, remark p.3 that bijective isotone non-isomorphisms can increase/decrease/leave dimension; later product results not used. Used for the Dushnik–Miller dimension definition and standard example proof.

7. **[R] B. Dushnik, E. W. Miller**, “Partially Ordered Sets,” *American Journal of Mathematics* **63**(3) (1941), 600–610, DOI 10.2307/2371374. Original paper not fetched (the attempted TU Delft PDF `https://fa.ewi.tudelft.nl/~hart/37/onderwijs/set_theory/material/dushnik_miller-partially_ordered_sets.pdf` failed to fetch); the needed definition and `dim(S_n)=n` are proved self-containedly in Theorem 4.2 and attributed via Bergman `[P]` Definition 1.1.

8. **[I]/[P] H. Gaifman**, “On local and non-local properties,” in *Proceedings of the Herbrand Symposium: Logic Colloquium '81*, ed. J. Stern, Studies in Logic and the Foundations of Mathematics **107**, North-Holland (1982), pp. 105–135, DOI 10.1016/S0049-237X(08)71879-2. Original chapter not fetched full; theorem statement read via Libkin Theorem 4.22 `[P]` and bibliographic record `[R]` (CRIS HUJI metadata/abstract: every FO sentence equivalent to Boolean combination of local neighborhood claims about sufficiently many disjoint neighborhoods).

9. **Inherited internal primary reads (not re-fetched this pass):** Yamashita–Kameda (1996) anonymous-network views, Boldi–Vigna (2001) graph fibrations/lifting/minimum base, Norris (1995) depth `n−1`, and W7-B's primary reads of those sources are `[I]` via W7-B §6.2; no new theorem number from them is claimed here. Fagin–Stockmeyer–Vardi (finite Hanf threshold) is recorded via Libkin §4.6 attribution `[P]`; original paper not fetched.

**Prior-art / novelty statement.** The fibers schema, view/cover/color-refinement/Hanf/Gaifman locality, doubling dimension, standard example/order dimension, and the individual W7-B non-forcing theorems are inherited or prior art; no novelty is claimed for these ingredients. The contribution of this lane is the explicit six-stratum semantic classification `ℒ_T`, the exact V/VC/H separation (including Heawood 2-lift Hanf witness and planarity certificates), the exact `R=n^{o(1)}` scaling threshold with polynomial-depth non-divergence, the Hasse-extension non-forcing of carrier metric/topology under a `P` order pattern, and the synthesis placing W7-B's local/repair/access/order/naming results into one exact classification relative to the declared language.

---

## 9. Ledger: what is forced, under which hypotheses

| # | Claim | Status / exact hypotheses | Evidence |
|---|---|---|---|
| 1 | Fiber forcing = constancy; forcing iff `Obs`-recoverable `∧` profile-constant; budget-pinning is supply | `[I]` W7-B Thm 1.1/Cor 1.4; restated | §1.1 |
| 2 | On connected `Δ`-regular uniform-colour portless fabrics, all rooted depth-`R` unfolding views are the same complete `Δ`-ary tree; V-tasks are constant across such fabrics and cannot force any varying intrinsic functional | `[H]` induction + W7-B Lemma 2.1; no ports/uniform colour | §2.2; lab `[E]` |
| 3 | VC (unfolding-view multiset = 1-WL/`FO^2#`) on regular fabrics depends only on `N`; matched-`N` regular pairs are indistinguishable by all VC tasks; equal-`N` connected graphs are `FO^2#`-equivalent iff common cover | `[H]`+`[P]` Krebs Lemma 2.6/Lemma 4.3/Thm 4.5 proof; matched-`N` witnesses K3,3/prism, Q3/M8 | §2.2–2.3; lab `[E]` |
| 4 | Hanf/FO-local tasks depend only on induced rooted `d`-ball type counts; on bounded degree threshold Hanf implies any fixed FO sentence agrees on sufficiently large `Δ`-regular graphs of girth `>2d+1`; exact matched-N `d=2` Heawood 2-lifts have identical Hanf types and different spectra | `[H]`+`[P]` Libkin Thm 4.12/4.24, Immerman Thm 6.20; exact `d=1` Q3/M8 and `d=2` lifts `[E]` | §2.2–2.4; lab `[E]` |
| 5 | V vs VC vs H are distinct: C3/C6 separates V/VC; K3,3/prism separates VC/H at `d=1`; Q3/M8 separates H `d=1` from H `d=2`; Heawood lifts give exact Hanf `d=2` non-forcing | `[E]` exact finite witnesses | §2.3–2.4; lab |
| 6 | Planarity/topology variations: prism planar (5-face sphere cert), Q3 planar (6-face cert), K3,3 nonplanar (46,656 rotation systems max faces 3 <5); cover pairs vary `β₁`/diam/girth/spectrum | `[E]` exact certificates + Kuratowski `[R]`/standard | §2.3; lab |
| 7 | R-clauses restrict budget/cost only; matched-`N` regular pairs + budget pinning K4 show R does not force geometry values; supplied A4 metrics `P6`: `(M,λ)=(3,3)` vs `(6,6)` | `[H]`+`[E]`; W7-B Prop 4.1 `[I]` reproduced | §3.1; lab |
| 8 | Hardened repair/accumulation fiber (supplied `K_{f+2}` template/decoder + capacity) contains blow-ups with varying diam `Θ(N)/Θ(√N)/Θ(log N)`, separators, bounded vs unbounded doubling; forced content is supplied local template/resource budget | `[I]` W6-C/W7-B §3; finite f=1 table inherited | §3.1(5) |
| 9 | Access clause forces `|B_G(a,R)| ≥ ⌈n/b⌉`, exact inequality `|B(v,R)| ≤ (Δ+1)λ_G^{⌈log₂R⌉} ≤ (Δ+1)(2R)^{δ_G}`, hence `δ_G ≥ max(0, log₂(n/(b(Δ+1)))/log₂(2R))` | `[H]`; static/single-layer, graph metric, source-separated/`b` bits, supplied decoder/anchor; finite integer-radius analog `[E]` | §4.1; lab `[E]` |
| 10 | Exact access scaling: divergence iff `R=n^{o(1)}` (`log R=o(log n)`) at fixed `Δ,b`; `R=Θ(n^{1/d})` gives only finite `δ_G≥d`; polynomial-depth grid satisfies bounded doubling | `[H]` from (9) | §4.1(iii) |
| 11 | Access does not force topology/value: tree and expander both satisfy log-depth access with differing `β₁`/planarity/separators; finite matched access pairs K3,3/prism (`R=2,n=6`) and Q3/M8 (`R=3,n=8`) share access and differ topology/diameter | `[H]` standard families + `[E]` finite witnesses | §4.1(iv); lab |
| 12 | Supplied A4 metric form `M_N(2R)^{δ_N} ≥ n/b + r_{2^b}` constrains supplied `M_N,δ_N` only; `M_N` may grow; density/doubling are not derived; arbitrary supplied metrics vary on same carrier | `[I]` W6-C/W7-B + W5 T13-B; P6 two-metric `[E]` | §4.1(v) |
| 13 | Subdivision changes `N`, diameter and required access depth; fixed `R=5` clause holds on P6 and fails on 2-subdivision; access metric conclusions are presentation-relative | `[H]`/`[E]`; GKL p.4 subdivision-doubling remark `[P]` | §4.1(vi); lab |
| 14 | `dim_OM(S_n)=n`; induced-pattern clause `Pattern(D,S_n)` forces `dim_OM≥n`; boundary I/O alone admits coordinator `dim_OM=2` | `[H]` + `[P]` Bergman Def 1.1/S_n; W7-B corrected realizer `[E]` | §5.1; lab |
| 15 | P-clauses do not force carrier metric/topology: `S3` vs `S3+chain4` both dim 3, same induced `S_3`, but Hasse `N 6/10`, edges `6/12`, `β₁ 1/3`, diam `3/5` | `[H]`/`[E]` | §5.1(3); lab |
| 16 | Naming clauses supply geometry definitionally; synthesis: no V/VC/H/R/A/P clause forces an intrinsic metric/topological value without naming/pinning/supplied pattern; only A inequalities/divergence and P order lower bounds are positive non-naming content | `[H]`/`[D]` classification for declared `ℒ_T` | §6.2–6.3 |
| 17 | Selection triviality: arbitrary predicates trivialize forcing; classification is for `ℒ_T` only, not all predicates/logics | `[I]` W7-B Prop 1.2; `[D]` scope | §6.4; §11 |
| 18 | No physical curvature/dimension/quantum-gravity/agency/selection claim; `δ_G` graph-metric doubling, `δ_N` supplied A4 coordinate, `dim_OM` poset dimension; low diameter ≠ dimension | standing constraint | throughout |

---

## 10. Lab, commands, validation

**Files created.**
- `experiments/computation_as_spacetime/wave8/W8_C_task_geometry/w8c_task_geometry.py` — deterministic stdlib-only producer (exact `int`/`Fraction`; writes `results.json`).
- `experiments/computation_as_spacetime/wave8/W8_C_task_geometry/tests/test_w8c_task_geometry.py` — independent `unittest` checker (does not import producer; rebuilds graphs, unfolding views, 1-WL, covers, induced-ball Hanf types, Heawood 2-lifts, exact doubling constants, metrics, planarity certificates, order-dimension enumerations).
- `experiments/computation_as_spacetime/wave8/W8_C_task_geometry/results.json` — exact finite evidence (`130/130` producer checks).
- `experiments/computation_as_spacetime/wave8/W8_C_task_geometry/README.md`.
- This note.

**Commands run (exact).**
```bash
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave8/W8_C_task_geometry/w8c_task_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave8/W8_C_task_geometry/tests/test_w8c_task_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave8/W8_C_task_geometry/results.json
```

**Results.** Producer: `wrote .../results.json`, `checks: 130/130`; independent tests: `Ran 11 tests ... OK` (runtime ~1 s); determinism: two consecutive producer runs gave identical `results.json` SHA-256 `0c24f97e5bf249fa70f88dc9f59582dc7bb79010acc87c9b288839c7edc0af1d`. Exact finite values recorded include: graph invariants for 11 graphs + Heawood base + two 28-vertex 2-lifts; exact discrete doubling constants (`K3,3/prism/Q3/M8 = 4`, `bin_tree_15 = 5`, `torus_C4xC4 = 5`); matched-view/1-WL/cover/Hanf tables; `P6` supplied metric values; subdivision distances `5/10`; planarity certificates (K3,3 max faces `3` over `46656` rotation systems; prism `5`; Q3 `6`); order-dimension enumerations `S_2:6`, `S_3:48`, `S_4:720` with diagonal histograms `{0:4,1:2}`, `{0:36,1:12}`, `{0:576,1:144}`; Hasse `S3` vs `S3+chain4` `N 6/10`, edges `6/12`, `β₁ 1/3`, diam `3/5`.

**What the lab does not show.** All graph/poset computations are finite (`N≤28`, radius `≤6`, `n≤4` for `S_n`, `46,656` rotation systems). Asymptotic claims (threshold Hanf high-girth families, `R=n^{o(1)}` divergence, tree/expander/torus growth classes, general `f` repair) are analytic/inherited, not inferred from finite windows. Exact discrete `λ_int` is a finite radius convention, not an asymptotic doubling dimension. The Heawood lift spectral difference is an exact finite witness, not a general asymptotic statement. Planarity certificates are finite combinatorial sphere embeddings/rotation enumeration; no claim about higher-dimensional embeddings is made.

---

## 11. Failures, limits, residual risks, and open items

1. **Scope of classification `[O]` (explicit).** The classification is for the declared six-stratum language `ℒ_T` on the declared realization classes. It is **not** a classification of all possible task predicates, all logics, or all cost models. Arbitrary predicates trivialize forcing (W7-B Prop. 1.2 `[I]`); MSO/global second-order clauses can express connectivity/acyclicity directly (e.g. `¬∃S (S nonempty proper ∧ no crossing edge)` for disconnectedness), i.e. they supply a global clause rather than derive geometry from local computation; we do not claim a converse theorem for MSO. A full expressiveness classification beyond `ℒ_T` is open.
2. **No representation-invariant intrinsic metric/topological forcing `[O]`.** The positive metric result is an inequality/divergence on the canonical graph metric of a declared presentation, relative to refinement (P6 vs 2-subdivision); the positive order result is order-theoretic and pattern-supplied. Whether any clause without access/pattern/naming can force a refinement-invariant intrinsic metric or topological **value** remains open and is not achieved here.
3. **Layered-event metric `[O]`.** The intrinsic graph-metric doubling theorem is for the static/single-layer specialization. The general A4 metric on events across unbounded epochs remains a supplied coordinate (W6-C), and extending `M≤Δ+1` to layered event metrics is not automatic; only the supplied-metric form (4.3) is inherited.
4. **Asymptotic existence assumptions.** Threshold Hanf non-forcing uses standard existence of `Δ`-regular high-girth graphs of arbitrarily large order, and the access/topology statements use standard families of trees, grids/tori and bounded-degree expanders (as in W6-C/W7-B and Linial's Ramanujan graphs `[P]`). No finite computation proves existence/asymptotics; no new expander construction is supplied.
5. **Exactness precision.** The induced-ball tree condition is `girth > 2d+1`; the weaker `girth > 2d` suffices only for vertex-ball volume agreement (see §2.2 exactness note). W7-B Lemma 2.4(6)'s “projects isomorphically” wording is stronger than the volume statement; no prior file is edited here, and the distinction is recorded as a boundary clarification.
6. **Order-dimension P-clause value forcing.** `Pattern(D,S_n)` forces only `dim≥n`; extensions can change the value upward, and no exact `dim` value is forced. The Hasse extension witness shows non-forcing of carrier metric/topology for `n=3,L=0/4`; it is not a proof that every metric/topological invariant varies for every `n`, though the construction generalizes (adding a chain of length `L` changes `N`, edges, `β₁`, diameter for every `n≥2`; the lab checks `n=3`).
7. **External read depth.** Libkin, Immerman, Krebs–Verbitsky, Linial, Gupta–Krauthgamer–Lee, Bergman were read at the cited sections/pages. Original Gaifman 1982 and Dushnik–Miller 1941 were not fetched full (`[R]`/`[P-A]`); the needed results are stated/proved self-containedly and cross-checked through the textbooks/Bergman. Yamashita–Kameda, Boldi–Vigna, Norris are inherited `[I]` via W7-B, not re-fetched this pass. No priority/novelty claim is made beyond the stated contribution.
8. **No physical/quantum-gravity/curvature/agency/selection claim.** All statements are about declared finite mathematical realization classes, local observations, supplied interfaces/metrics, and exact resource bounds. `δ_G`/`δ_N`/`dim_OM` are not spatial dimensions, curvature, or physical claims; low diameter is not dimension; no evolutionary selection or probability distribution over universes is assumed.

---

## 12. Manifest

- **Created:** `notes/computation_as_spacetime/wave8/W8-C_task_language_geometry.md` (this note).
- **Created:** `experiments/computation_as_spacetime/wave8/W8_C_task_geometry/w8c_task_geometry.py`, `tests/test_w8c_task_geometry.py`, `results.json`, `README.md`.
- **Not modified:** any prior Wave-1–Wave-7 file, `manuscript_causal_fabric.md`, the living manuscript, other Wave-8 lane files.
- **No commit. No staged files.**
- **Residual risks:** classification scope limited to `ℒ_T` and declared classes; supplied metric/template/decoder assumptions preserved; graph-metric divergence is presentation-relative and single-layer; order-dimension forcing is pattern-supplied and not spatial/metric; finite lab scope; abstract/secondary access for Gaifman/Dushnik–Miller originals and inherited YK/Boldi–Vigna/Norris reads; standard asymptotic existence assumptions for high-girth/expander families; no universal task-language or physical claim.
