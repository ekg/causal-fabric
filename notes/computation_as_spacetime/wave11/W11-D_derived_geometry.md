# W11-D — Derived causal geometry from local intervention/response: cones, repair horizons, coordination radius, and a girth–doubling no-go

*Wave-11 lane W11-D. Written from `DIRECTION.md`, `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`, `W10-F_intrinsic_geometry_value.md`, `W10-G_endogenous_coupling.md`, `W9-C_intrinsic_geometry.md`, `W8-J_dynamical_geometry.md`, `W8-C_task_language_geometry.md`, and the external sources in §9. New files only: this note and `experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/` (`w11d_derived_geometry.py`, `tests/test_w11d_derived_geometry.py`, `results.json`, `README.md`). No prior file edited; no commit; no staged files.*

**Evidence labels.** **[P]** primary source read this pass with exact locator (§9); **[I]** inherited internal result from a prior note read in full this pass; **[H]** proved/derived here; **[E]** exact finite computation in the W11-D lab (`results.json`, 17/17 producer checks, 11 independent tests); **[B]** boundary/counterexample; **[D]** formulation judgment; **[O]** open.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Cutting direction 4 asks how causal accessibility, communication cost, operational distance, order/geometric response and coordination depend on persistent structures and activity, and which notions of distance/dimension become identifiable without a supplied metric; `DIRECTION.md` also demands that geometric/low-dimensional structures be compared against non-geometric/low-diameter networks and that graph connectivity not be identified with physical curvature. W11-D asks: *using only local intervention/response data—no supplied metric, clock, lattice or observer frame—which operational geometric objects (causal cones, repair horizons, influence/separation distances, coordination radius) can be defined, what exact tradeoffs hold between bounded-degree geometric carriers and low-diameter expanders under matched local rules/tasks, and what sharp no-go forces extra axioms before a representation-invariant derived geometry exists?*
2. **Alternative explanations and assumptions held open.** Carriers are finite simple connected graphs `G=(V,E)` (declared carrier presentation, not physical space) with a local rule `Φ` (synchronous radius-1 map; step index is extern analysis bookkeeping, not a primitive clock). Competing carriers: bounded-degree geometric (`P_n`, `C_n`, `grid/torus`), low-diameter non-geometric (circulants, Margulis–Gabber–Galil, hypercube, complete/star), and high-girth cubic expander witnesses (Petersen, Heawood, Möbius–Kantor, Desargues; LPS asymptotic family). Rules compared: faithful OR-flooding versus degenerate reset/identity rules. Derived quantities kept separate: influence distance `d_inf`/cones (rule-relative step counts), fixed-terminal cut distance `λ(a,S)` (subdivision-invariant for fixed terminals), local repair horizon `R_rep` (girth-half-radius), coordination radius `ρ_T` (dependency cone). No metric, dimension, curvature, lattice, global clock, observer frame, physical substrate, quantum-gravity or selection claim is installed. Low diameter is not dimension; graph connectivity/cycle rank is not curvature.
3. **What counts as conceptual advance, boundary result, or failure.** Advance: exact operational definitions that do not presuppose a metric (cones from interventions, coordination radius as a dependency-cone theorem, `R_rep(e)=⌊(ℓ_e−1)/2⌋`), the girth–doubling–coordination tradeoff for regular carriers, and the matched-pair / subdivision / degenerate-rule boundaries. Boundary: `Q4 ≅ C4□C4` (not a distinct geometric-vs-hypercube witness); `torus4x4` vs `circ16(1,5)` share full anonymous ball profile and coarse derived invariants but are non-isomorphic; subdivision multiplies step/cone/renormalized repair/coordination values while preserving `β₁` and fixed-terminal cut; degenerate rules erase all carrier geometry; and without a faithfulness/gauge/regularity axiom no representation-invariant step geometry exists. Failure: calling graph distance/diameter/radius a spatial metric or dimension, presenting a low-diameter expander as low-dimensional, treating a supplied rule/gauge as emergent geometry, or counting the 17 checks/11 tests as progress.
4. **Avoiding proxy progress.** The load-bearing content is the operational definitions, Theorems D2/D5, Lemmas D1/D3/D4, and the exact no-go D6/D7 with witnesses. Finite enumerations are corroboration on declared finite carriers, not asymptotic or physical claims.
5. **Unresolved questions and redirection.** The tradeoff D5 is proved for finite regular carriers in the graph presentation; whether an analogous intrinsic tradeoff exists for event-order/poset, hypergraph or asynchronous consumptive carriers (W10-F/W11-A/B) is `[O]`. Whether a *positive* representation-invariant geometry value can be derived from richer interventional data without a gauge/regularity axiom remains `[O]` (W9-C/W10-F already found no intrinsic topological value forced; W11-D adds that step-count operational geometry is subdivision-relative). Any physical lift would require the full extra-axiom ladder of W8-J J6 plus a dynamical coupling law; not attempted here. Redirect: future derived-geometry work should state (A0) rule faithfulness, (A1) link semantics, (A3) refinement gauge, (A5) regularity class, and whether the observer sees labeled full responses or only anonymous cone profiles.

---

## 1. Operational primitives (no supplied metric)

A **constructive world** in this lane is a tuple `W = (G, Σ, σ_0, Φ)`:

- `G=(V,E)` finite simple connected graph, `N=|V|`, max degree `Δ`, declared as carrier presentation (elementary causal steps are edges).
- `Σ` finite local alphabet, `σ_0∈Σ^V` initial local state, `Φ` a deterministic radius-1 local update rule (`σ_v(t+1)` is a function of `σ_v(t)` and the states of `N(v)`; for portless anonymous worlds, a symmetric function). The synchronous step index `t=0,1,…` is a declared analysis convention; no primitive clock is assumed.
- An **intervention** sets a local state (e.g. flips `σ_x(0)` from 0 to 1, others 0) or deletes a fault set `F⊆E`. The **response** is the induced trajectory `R_I(t)`.

Derived operational quantities:

1. **Influence and causal cone.** `x →_t y` iff there exists a single-site intervention at `x` whose response differs at `y` at time `t` from the baseline (no intervention). Define
   `Cone_t(x) := { y : x →_t y }`, `d_inf(x,y) := min{ t≥0 : x →_t y }` (`∞` if never).
   `d_inf` is rule-relative and is not supplied.
2. **Coordination radius.** For a task predicate `T` of the initial state and designated output locus `o`,
   `ρ_T(W,o) := min{ t : ∃ radius-1 local rule Φ computing T at o by time t for all initial states }`.
   This is an organization-task quantity, not a carrier invariant until the rule/task class is fixed.
3. **Operational separation/cut distance.** `λ(a,S) := min{|F|⊆E : no a–S path in G−F}`. It is derived from fault interventions (the largest `k` for which path existence survives every `|F|≤k`; W10-F Proposition E). It is integer-valued, symmetric for singletons, and not a supplied metric.
4. **Local repair horizon.** For an edge `e={u,v}`, let `B_R(e) := { w : min(d_G(w,u), d_G(w,v)) ≤ R }` (a ball around the damaged locus, derived from carrier steps) and define
   `R_rep(e) := min{ R≥0 : u and v are connected in G[B_R(e)]−e }`,
   with `R_rep(e)=∞` if `e` is a bridge. This is the smallest local causal cone that contains an alternate route around a single-edge damage event; it is the declared local-repair convention (repair may only use links inside the radius-`R` cone; no template/re-add oracle).
5. **Anonymous cone profile.** For comparison with coarse derived geometry: multiset `{|Cone_t(x)| : x∈V}` (for vertex-transitive carriers a single sequence `|B_t(0)|`), plus `β₁=E−N+c`, `λ`-value set, `R_rep_max`, half-scale cover `Δ+1`.

**Presentation status to keep explicit.** Step counts (`d_inf`, cones, `D`, `rad`, `ρ_T`, `R_rep`) are isomorphism-invariant but **subdivision-relative**; `β₁` and fixed-terminal `λ(a,S)` are isomorphism- **and** subdivision-invariant (W9-C/W10-F); doubling constant `Λ_dbl` (W8-J all-scales cover convention; not the spectral gap `λ_2`) is isomorphism-invariant and invariant under uniform metric scaling, but not under non-uniform refinement/degree loss; the carrier metric `d_G` appears only as the derived `d_inf` of a faithful rule, never as supplied data.

**Supplied/declared coordinates.** `G` (carrier presentation), `Σ,σ_0,Φ` (local rule), `t` (analysis step index), intervention/fault budget `f`, task `T` and output `o`, and the repair convention are declared. No numeric metric, density, doubling, dimension, curvature, template, decoder or clock is supplied.

---

## 2. Exact operational results

### Lemma D1 (finite-speed cone containment; rule-faithfulness is load-bearing) `[H]`/`[E]`

1. For every radius-1 local rule `Φ` and all `x,y,t`: if `x →_t y` then `d_G(x,y) ≤ t`. Hence `Cone_t(x) ⊆ B_t(x)`, where `B_t(x)` is the carrier graph ball.
2. For the **OR-flooding** rule `σ_v(t+1) = σ_v(t) ∨ ⋁_{u∈N(v)} σ_u(t)`, starting from `σ_x(0)=1`, others 0, the response set at time `t` is exactly `B_t(x)`; hence `Cone_t(x)=B_t(x)` and `d_inf(x,y)=d_G(x,y)`.
3. **Rule-dependence no-go:** under the constant-0 reset rule (`Φ≡0`) or the identity rule, the single-site intervention-response signatures of non-isomorphic carriers `P_4`, `C_4`, `K_4` are identical for every intervention locus and time horizon (reset: `{x}` at `t=0`, `∅` for `t≥1`; identity: `{x}` at all `t`). Therefore no nonconstant carrier functional is determined by intervention/response data uniformly over all declared local rules: an extra axiom (A0, *operational faithfulness*, e.g. every distinguishable local state propagates along each edge / `d_inf` finite and faithful) is required before response data can determine carrier geometry.

*Proof.* (1) Induction on `t`: at `t=0` the updated site is `x` itself (`d=0`); at step `t+1` the response at `y` depends only on states at `y` and `N(y)`, so a causal chain of length `t+1` links `x` to `y`. (2) Induction: `B_t(x)` adds exactly the neighbors of `B_{t-1}(x)`; OR propagates a 1 to every neighbor of an active vertex and preserves active vertices. (3) Direct evaluation: reset erases every state after one step; identity preserves it. Exact lab `rule_dependence_P4_K4_C4` and `OR_flooding_cones_equal_balls` (verified for `P_16,C_16,grid4x4,torus4x4,circ16(1,4),Petersen`). ∎

### Theorem D2 (coordination radius = dependency eccentricity) `[H]`/`[E]`

Let `T` be a task value at output `o` computed by some radius-1 local rule by time `t`.

1. **Dependency-cone lower bound.** If `T` depends on the initial coordinate at `x` (there are two initial states differing only at `x` with different `T`), then `x` must lie in the backward `t`-step influence cone of `o`: `d_inf(x,o) ≤ t`.
2. **Exact OR task.** Let `T_all(σ)=⋁_{v∈V} σ_v` be the OR of all initial bits. Then `ρ_{T_all}(W,o) = ecc_G(o)` and `min_o ρ_{T_all}(W,o) = rad(G)`. Upper bound: OR-flooding computes `T_all` at `o` in `ecc(o)` steps; lower bound: for `t<ecc(o)` some `x∉B_t(o)`, and flipping only `x` from 0 to 1 leaves `T_all` at `o` at time `t` unchanged in the all-zero baseline (`B_t(o)` contains no 1), so `t` cannot suffice.

*Proof.* (1) A radius-1 local rule of depth `t` can depend on coordinate `x` only through a chain of `t` neighbor dependencies ending at `o`; if no such influence path exists, changing `x` cannot change the output. (2) By D1(2) the forward response from `x` reaches `o` only at `t≥d_G(x,o)`; the farthest input needs `ecc(o)` steps, and OR-flooding achieves it. ∎

**Consequence.** Coordination geometry for a global dependency task is exactly the eccentricity geometry of the carrier under a faithful rule: `ρ_{T_all}` is an operational radius, not a supplied metric. On vertex-transitive carriers (`C_n`, `torus`, `Q_d`, `circ16`, `Petersen`, `Heawood`) `rad=diam`. Exact lab checks for all vertices of eight carriers (`coordination_radius_exact_OR`); `rad` values: `P16=8`, `C16=8`, `grid4x4=4`, `torus4x4=4`, `circ16(1,4)=3`, `Petersen=2`, `Heawood=3`, `MK16=4`.

### Lemma D3 (operational cut distance is a non-metric similarity; fixed-terminal subdivision-invariant) `[H]`/`[E]`

Let `λ(a,S)` be the minimum `a–S` edge cut.

1. By edge Menger, `λ(a,S)` equals the maximum number of edge-disjoint `a–S` paths; it is the exact threshold robustness value forced by the two-sided interventional clause `Exactλ` of W10-F Proposition E (`[I]`).
2. **Ultrametric-like inequality.** For all `x,y,z`: `λ(x,y) ≥ min( λ(x,z), λ(z,y) )`. Any edge cut separating `x` from `y` puts `z` on one side, so it separates `x` from `z` or `z` from `y`.
3. **Not a metric.** `K_4` plus a pendant leaf `z` at `x` has `λ(x,y)=3` for `y∈K_4\{x}`, while `λ(x,z)=λ(z,y)=1`; hence `3 > 1+1` violates the triangle inequality. Exact lab `mincut_distance_not_a_metric`.
4. **Presentation.** For fixed original `a,S`, `λ(a,S)` is invariant under edge subdivision (W10-F D3 `[I]`: cuts separating `a` from `S` correspond; subdividing an edge lets a unit cut be placed on one segment, and no new degree-2 cut can separate `a` from `S` more cheaply). Values on all pairs are coarse: for vertex-transitive 4-regular carriers in the lab, `λ(x,y)=4` for every pair (`torus4x4`, `circ16(1,4)`, `circ16(1,5)`, `Q4`); for cubic `Petersen`, `Heawood`, `MK16`, `λ=3`; for the nonregular `MGG_4` simple graph values are `{4,5,6}`. Exact lab `values_by_carrier` / `cut_distance_coarse_bounded_by_degree`.

Thus `λ` is a genuine subdivision-invariant operational separation cost, but it is a cut/similarity invariant rather than a geometry metric and does not distinguish grid from expander at vertex pairs in a bounded-degree class.

### Lemma D4 (local repair horizon = half the shortest cycle through the edge) `[H]`/`[E]`

Let `e={u,v}` be a non-bridge edge and `ℓ_e` the length of the shortest cycle containing `e`. Let `R_rep(e)` be the least `R` such that `G[B_R(e)]−e` connects `u` and `v` (declared local repair convention). Then:
\[
R_{\mathrm{rep}}(e)=\Big\lfloor\frac{\ell_e-1}{2}\Big\rfloor,\qquad
R_{\mathrm{rep}}^{\max}:=\max_{e:e\text{ non-bridge}} R_{\mathrm{rep}}(e)=\Big\lfloor\frac{g-1}{2}\Big\rfloor,
\tag{D1}
\]
where `g` is the girth; for bridges `R_rep(e)=∞`. Moreover, for any finite connected graph with a cycle,
\[
R_{\mathrm{rep}}^{\max}\ \le\ \operatorname{rad}(G)\ \le\ \operatorname{diam}(G).
\tag{D2}
\]

*Proof.* Let `P` be the alternate `u–v` path in a shortest cycle through `e`, so `|P|=ℓ_e−1`. For a vertex `w` at position `i` along `P` (`i` edges from `u` in `G−e`), `min(d_G(w,u),d_G(w,v)) = min(i, ℓ_e−1−i)` because any shorter route to `u` or `v` would give a shorter cycle through `e` (or combine with `e`/`P` accordingly). The maximum of this minimum over `i=0,…,ℓ_e−1` is `⌊(ℓ_e−1)/2⌋`, so `P⊆B_R(e)` iff `R≥⌊(ℓ_e−1)/2⌋`; and a repair inside `B_R(e)` needs an alternate path, which has length at least `ℓ_e−1`, so any such path contains a vertex at distance `≥⌊(ℓ_e−1)/2⌋` from the nearer endpoint. Hence (D1) first equality. For the maximum: every `ℓ_e≥g`, and an edge on a shortest cycle has `ℓ_e=g`, so `R_rep^max=⌊(g−1)/2⌋`. For (D2): `R_rep^max ≤ rad` follows from BFS tree counting: if `R=rad` and `g>2R+1`, then `B_{R}(o)` is acyclic (a cycle inside `B_R(o)`, or two distinct BFS paths to the same vertex, yields a cycle of length `≤2R+1`; equivalently BFS from `o` to depth `R` has no collision and `B_R(o)` is a tree), but `B_R(o)=V` and `G` contains a cycle, contradiction. Hence `g≤2R+1`, so `⌊(g−1)/2⌋≤R=rad`; `rad≤diam` is standard. ∎

**Exact lab verification.** For every edge of `torus4x4`, `grid4x4`, `C16`, `Petersen`, `Heawood`, `MK16`, `circ16(1,4)`, `Q4`, the independent ball-connectivity definition equals (D1) (`repair_formula_verified=true`, `repair_horizon_girth_identity_and_R_le_rad`). Values: `torus4x4` all 32 edges `ℓ_e=4 ⇒ R_rep=1` (`R_rep^max=1`); `grid4x4` 24 edges `R=1`; `C16` 16 edges `ℓ_e=16 ⇒ R_rep=7≤rad8`; `Petersen` 15 edges `R=2≤rad2`, girth 5; `Heawood` 21 edges `R=2≤rad3`, girth 6; `MK16` 24 edges `R=2≤rad4`; `Desargues20` 30 edges `R=2≤rad5`; `P16` 15 bridges, `R_rep^max=None`; `K16` 120 edges `R=1`; `star16` 15 bridges. `MGG_4` simple graph girth 3, all 40 edges `R=1`. Exact checks confirm `R_rep^max=⌊(g−1)/2⌋≤rad≤D` on all non-bridge carriers.

### Theorem D5 (girth–doubling–coordination tradeoff for regular carriers) `[H]`/`[P]`

Let `G` be connected `Δ`-regular on `N` vertices, `Δ≥3`, girth `g`, diameter `D`, radius `R`, and graph-metric doubling constant `Λ_dbl(G)` (all-scales cover definition of W8-J §1.3; distinct from the spectral gap `λ_2`). Put `T_r := 1+Δ∑_{i=0}^{r-1}(Δ−1)^i` (size of a rooted radius-`r` ball in the `Δ`-regular tree).

1. **Moore counting.** If `g>2r+1`, every radius-`r` ball is a tree of size `T_r`, so `N≥T_r`. Since every vertex is within distance `R` of a center, the BFS tree gives `N≤T_R`. Consequently `g≤2R+1` and (D1) gives `R_rep^max≤R`; also `R≥log_{Δ−1} N−O(1)` (lower bound on radius/diameter) and `g≤2log_{Δ−1}N+O(1)`, `R_rep^max≤log_{Δ−1}N+O(1)`.
2. **Exact girth–doubling inequality.** If `g>4r+1` (`r≥1`), then `B(v,r)` and `B(v,2r)` are both trees for every `v`. Any radius-`r` ball contains at most `T_r` vertices (maximum degree `Δ`), so
   \[
   \Lambda_{\mathrm{dbl}}(G)\ \ge\ \frac{T_{2r}}{T_r}\ \ge\ \frac{\Delta-2}{\Delta}(\Delta-1)^r .
   \tag{D3}
   \]
   With `r=⌊(g−2)/4⌋`, (D3) yields `Λ_dbl(G) ≥ c_Δ (Δ−1)^{⌊(g−2)/4⌋}` with `c_Δ=(Δ−2)/Δ`. Thus **fixed `Δ` and bounded doubling `Λ_dbl(G)≤L` bound girth and local repair horizon**: `g ≤ 4 log_{Δ−1}(L/c_Δ)+O(1)` and `R_rep^max = ⌊(g−1)/2⌋ = O(log_{Δ−1} L)`.
3. **Expander vs torus separation.** For a family of `Δ`-regular spectral expanders `(N,Δ,α)` with fixed `Δ` and `α<1/2` (equivalently spectral gap `λ_2(G)≤αΔ` for fixed `α` below the threshold in [P]), `D=Ω(log_{Δ−1}N)` by Moore and `D=O(log N)` by expansion (HLW p.455; Corollary 1.17 p.8), so `D=Θ(log N)`; girth is `O(log_{Δ−1}N)` by Moore. The LPS Ramanujan family has `g≥(4/3)log_{Δ−1}N` (Linial p.198 `[P]`), hence `g=Θ(log N)`, `R_rep^max=Θ(log N)`, `D=Θ(log N)`, and by (D3) its doubling constant satisfies `Λ_dbl(G)=Ω(N^{1/3})` (up to the constant `c_Δ`). In contrast, the 2D torus `C_L□C_L` (`N=L²`, `Δ=4`) has `g=4`, `R_rep^max=1`, `D=2⌊L/2⌋=Θ(√N)`, and bounded doubling `Λ_dbl≤9` (cover `B(v,2r)` by 9 radius-`r` balls centred at `⌊r⌋·(c,d)`, `c,d∈{−1,0,1}`, plus the small-`r` singleton case; quotient to the torus is 1-Lipschitz so the bound persists). The complete graph `K_N` (`Δ` growing) has `D=1`, `R_rep^max=1`, `Λ_dbl=N`; the path `P_N` has `Δ=2`, `R_rep^max=∞`, `D=N−1`, `Λ_dbl≤3` (W8-J J5.3).

*Proof of (D3).* If `g>4r+1`, then for any `v`, BFS to depth `2r` has no collision or extra edge (otherwise cycle `≤4r+1`), so `|B(v,2r)|=T_{2r}` and every radius-`r` ball has at most `T_r` vertices. Covering `B(v,2r)` by radius-`r` balls therefore needs at least `T_{2r}/T_r` balls, which is a lower bound on the all-scales doubling constant `Λ_dbl` at scale `r`. For `Δ≥3`, `T_r = 1+Δ((Δ−1)^r−1)/(Δ−2) ≤ (Δ/(Δ−2))(Δ−1)^r` and `T_{2r} ≥ (Δ−1)^{2r}`; divide. ∎

**Finite lab corroboration.** (D3) at `r=1`: for `Heawood`, `MK16`, `Desargues20` (`Δ=3`, `g=6>5`), `T_2=10`, `T_1=4`, ratio `2.5`, formal lower bound `((3−2)/3)·2=2/3`, holds (lab `girth_doubling_checks`). For `torus4x4` (`Δ=4,g=4`), no `r≥1` satisfies `g>4r+1`, and the measured all-scales cover is `≤5` at the half-scale and `≤3` at `r=1` (lab; `Λ_dbl≤9` analytic). The finite MGG/torus table confirms the growth separation (§4).

### Theorem D6 (no representation-invariant step geometry without extra axioms) `[H]`/`[B]`/`[E]`

Consider the class of finite graph carriers closed under edge subdivision. Let `G_k` be the carrier obtained by replacing every edge of `G` by a path of length `k` (uniform `k`-subdivision). Then:

1. **Reachability/order and topological/interface invariants are preserved.** On the original namable vertices, causal reachability is unchanged; `β₁(G_k)=β₁(G)`; fixed-terminal cut values `λ(a,S)` between original terminals are unchanged (W10-F D3, `[I]`).
2. **Every step-count operational quantity changes.** For original adjacent `u,v`, `d_inf(u,v)` becomes `k`; `Cone_t` balls are `k`-scaled (so any fixed-`t` cone changes); distances between original vertices scale by `k`; `D`, `rad` and `ρ_{T_all}` change and need not be homogeneous (new subdivision vertices enter; in the exact `C4→C8` witness `D,rad` go `2→4`); the shortest cycle through an original edge becomes `kℓ_e`, so `R_rep(e)` becomes `⌊(kℓ_e−1)/2⌋` (not equal to `k R_rep(e)` in general due to the floor).
3. **Exact witness `C4→C8`** (`k=2`, replacing each edge by a length-2 path; lab `subdivision_C4_C8`):
   | quantity | `C4` | `C8` (2-subdivision) |
   |---|---:|---:|
   | `n,E` | 4,4 | 8,8 |
   | `β₁` | 1 | 1 |
   | `d_inf` original opposite pair `(0,2)` | 2 | 4 |
   | `coordination radius` OR task (`rad`) | 2 | 4 |
   | `R_rep^max` (girth 4 vs 8) | 1 | 3 |
   | fixed-terminal `λ(0,2)` | 2 | 2 |
   Thus the same operational data at the named interface (`reachability`, `β₁`, `λ`) is preserved while every step/cone/repair/coordination number changes. Therefore **no nonconstant finite-valued step-count metric, cone radius, repair horizon or coordination radius is representation-invariant on a class closed under subdivision** (where a step-count metric means one built from the declared elementary link steps; coarse invariants such as `β₁`/fixed-terminal `λ` are not step metrics).
4. **Extra axioms needed.** To obtain a representation-invariant derived geometry one must supply at least one of: **(A0)** operational faithfulness of `Φ` (exclude reset/identity; D1); **(A1)** declared link/cost semantics and which elementary steps are atomic; **(A3)** a scale/refinement gauge (a declared indivisible event/link scale, calibration, or a convention that subdivision vertices are presentation artifacts not causal events); **(A5)** a declared regularity class not closed under subdivision (e.g. `Δ`-regular carriers as in D5, where subdivision leaves the class); and **(A4)** a coarse-graining convention (current-state quotient vs full event history; W8-J J3). Without these, only the coarse invariants in (1) are invariant, and within a fixed `(N,Δ)` carrier class they do not distinguish geometric from expander bounded-degree carriers (`torus4x4` vs `circ16(1,4)`: both `β₁=17` and all-pairs `λ=4` at `N=16, Δ=4`, yet `D=4` vs `3` and cone profiles differ).

**No physical claim.** `β₁`, `λ`, `g`, `Λ_dbl`, `λ_2`, `R_rep`, `ρ_T` are discrete graph/order/robustness quantities (cut distance `λ(a,S)`, doubling constant `Λ_dbl`, and spectral gap `λ_2` are distinct; `λ(a,S)` is never the spectral gap). No metric scale, dimension, Lorentzian signature, curvature, quantum-gravity, agency or selection claim is made.

### Theorem D7 (anonymous cone profiles and coarse derived geometry do not determine the carrier) `[H]`/`[E]`/`[I]`

1. **Matched non-isomorphic pair with identical full ball profile** (`torus4x4` vs `circ16(1,5)`, both `N=16`, `Δ=4`): both are vertex-transitive 4-regular graphs with
   `E=32`, `β₁=17`, `D=rad=4`, full ball-size profile `[1,5,11,15,16]`, `girth=4`, `R_rep^max=1`, half-scale cover `5`, and `λ(x,y)=4` for every distinct pair. They are **not isomorphic**: the number of simple unoriented 4-cycles is `24` vs `32` and `trace(A^4)` is `640` vs `704` (exact integer lab `matched_full_profile_pair_torus_vs_circ16_1_5`; the identity used is `tr(A^4) = 2E + 2Σ_v d_v(d_v−1) + 8·C4`, so `(640−(64+384))/8=24` and `(704−(64+384))/8=32`; a direct 4-vertex enumeration in the independent test confirms 24/32). Hence the entire anonymous cone-size profile plus coordination radius, repair horizon, cycle rank, cut distance and half-scale doubling do not determine the carrier's refinement/topology (local motif structure). (If a labeled observer sees full `t=1` responses from every vertex under OR-flooding, it recovers adjacency; the non-determination is for the listed anonymous/coarse derived geometry, not for full labeled carrier data.)
2. **`Q4 ≅ C4□C4 = torus4x4`** (explicit Gray-code isomorphism `(x,y)↦(00,01,11,10)`; lab `Q4_is_torus4x4_explicit_isomorphism`). This corrects any reading of the `N=16` panel in W8-J where `Q4` and `torus4x4` were compared as distinct carriers: they are the same graph, which is why their ball profiles and invariants coincide. The genuine non-isomorphic matched-profile pair is item 1.
3. **Matched `(N=16,Δ=4)` separation:** `torus4x4` vs `circ16(1,4)` share `N=16`, `E=32`, `Δ=4`, `β₁=17`, `girth=4`, half-scale cover `5`, and min-cut value `4`, but differ in coordination radius `rad=4` vs `3` and full ball profile `[1,5,11,15,16]` vs `[1,5,12,16]` (lab `matched_N16_Delta4`). Thus even the coarsest operational coordination datum separates these two while topological/robustness invariants do not.
4. **Finite-horizon non-determination (inherited `[I]`).** W8-C §2.3 gives `Q3` vs Möbius `M8` (`N=8`, `Δ=3`) with identical radius-1 induced balls and unfolding views, differing at radius 2; W9-C Theorem B gives `C16` vs `C8⊔C8` with identical fault-local radius-2 signatures while differing in `c` and `β₁`. Combined with D1(3), no fixed finite horizon and no degenerate rule determines the global carrier. Extra horizon/interface or faithfulness/regularity axioms are required for a positive identification theorem.

---

## 3. Forced/supplied/derived ledger (W11-D)

| Item | Status | Evidence |
|---|---|---|
| Carrier `G=(V,E)`, local alphabet/state, local rule `Φ`, step index, task `T`, output `o`, fault budget `f`, repair convention | **declared/supplied representation and rule data** | §1 |
| `x→_t y`, `Cone_t(x)`, `d_inf` | **derived from intervention/response**; rule-relative | D1; lab OR cones |
| `Cone_t⊆B_t` for every radius-1 rule; `Cone_t=B_t` for OR-flooding | **forced conditional on declared rule** | D1 `[H]`/`[E]` |
| Degenerate reset/identity rules give identical responses on `P4,C4,K4` | **no-go: rule-faithfulness A0 needed** | D1(3) `[E]` |
| `ρ_OR(W,o)=ecc(o)`, `min_o=rad(G)` | **derived coordination geometry** under faithful rule; subdivision-relative | D2 `[H]`/`[E]` |
| `λ(a,S)` = min cut = max edge-disjoint paths; ultrametric-like; not metric; fixed-terminal subdivision-invariant | **derived robustness/cut distance**; too coarse to distinguish grid/expander pairs | D3 `[H]`/`[E]`; W10-F Prop. E `[I]` |
| `R_rep(e)=⌊(ℓ_e−1)/2⌋`, `R_rep^max=⌊(g−1)/2⌋≤rad≤D` | **derived local repair horizon**; subdivision-relative numeric | D4 `[H]`/`[E]` |
| `Δ`-regular: `Λ_dbl(G)≥c_Δ(Δ−1)^{⌊(g−2)/4⌋}` when `g>4r+1`; bounded `Λ_dbl,Δ ⇒ R_rep^max=O(log Λ_dbl)` | **girth–doubling tradeoff** (graph-presentation regular class) | D5 `[H]`; finite checks `[E]` |
| LPS high-girth expanders: `D=Θ(log N)`, `R_rep^max=Θ(log N)`, `Λ_dbl=Ω(N^{1/3})`; 2D torus: `D=Θ(√N)`, `R_rep=1`, `Λ_dbl≤9` | **asymptotic geometric-vs-expander separation** | D5 `[H]` + `[P]` HLW/Linial/LLR |
| Subdivision `C4→C8`: `β₁=1`, `λ(0,2)=2` fixed; `d_inf 2→4`, `D,rad 2→4`, `R_rep^max 1→3` | **no-go for representation-invariant step geometry without gauge/regularity** | D6 `[H]`/`[E]` |
| `torus4x4` vs `circ16(1,5)`: identical anonymous profile and coarse derived invariants, different 4-cycle count/trace | **coarse derived geometry non-forcing** | D7(1) `[E]` |
| `Q4 ≅ C4□C4 = torus4x4` | **exact isomorphism correction** | D7(2) `[E]` |
| `torus4x4` vs `circ16(1,4)` matched `N,Δ`: coordination radius `4` vs `3` | **matched-task separation** | D7(3) `[E]` |
| Metric/dimension/curvature/spacetime identification | **not claimed** | throughout |

---

## 4. Finite lab evidence (`[E]`)

**Directory:** `experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/`.
Producer `w11d_derived_geometry.py`: deterministic, stdlib only, exact `int`, writes `results.json`, `17/17` checks true, `all_checks_pass=true`. Independent `tests/test_w11d_derived_geometry.py` does **not** import the producer; rebuilds carriers/balls/flows/OR-flooding/repair checks; `Ran 11 tests ... OK`.

### 4.1 Carrier panel (selected exact rows; full table in `results.json`)

| carrier | `n` | `E` | `deg` | `β₁` | `D` | `rad` | balls from 0 | `g` | `R_rep^max` | half-scale cover |
|---|---:|---:|---|---:|---:|---:|---|---:|---:|---:|
| `P16` | 16 | 15 | 1–2 | 0 | 15 | 8 | `[1..16]` | — (tree) | ∞ (15 bridges) | 3 |
| `C16` | 16 | 16 | 2 | 1 | 8 | 8 | `[1,3,5,7,9,11,13,15,16]` | 16 | 7 | 3 |
| `grid4x4` | 16 | 24 | 2–4 | 9 | 6 | 4 | `[1,3,6,10,13,15,16]` | 4 | 1 | 5 |
| `torus4x4` | 16 | 32 | 4 | 17 | 4 | 4 | `[1,5,11,15,16]` | 4 | 1 | 5 |
| `Q4` (≅ torus4x4) | 16 | 32 | 4 | 17 | 4 | 4 | `[1,5,11,15,16]` | 4 | 1 | 5 |
| `circ16(1,4)` | 16 | 32 | 4 | 17 | 3 | 3 | `[1,5,12,16]` | 4 | 1 | 5 |
| `circ16(1,5)` | 16 | 32 | 4 | 17 | 4 | 4 | `[1,5,11,15,16]` | 4 | 1 | 5 |
| `circ16(1,6)` | 16 | 32 | 4 | 17 | 3 | 3 | `[1,5,13,16]` | 4 | 1 | 5 |
| `K16` | 16 | 120 | 15 | 105 | 1 | 1 | `[1,16]` | 3 | 1 | 16 |
| `star16` | 16 | 15 | 1–15 | 0 | 2 | 1 | `[1,16,16]` | — | ∞ | 16 |
| `MGG_4` (dedup) | 16 | 40 | 4–6 | 25 | 3 | 2 | `[1,5,15,16]` | 3 | 1 | 7 |
| `Petersen` | 10 | 15 | 3 | 6 | 2 | 2 | `[1,4,10]` | 5 | 2 | 4 |
| `Heawood` | 14 | 21 | 3 | 8 | 3 | 3 | `[1,4,10,14]` | 6 | 2 | 4 |
| `MK16` | 16 | 24 | 3 | 9 | 4 | 4 | `[1,4,10,15,16]` | 6 | 2 | 4 |
| `Desargues20` | 20 | 30 | 3 | 11 | 5 | 5 | `[1,4,10,16,19,20]` | 6 | 2 | 4 |

All `R_rep^max` values equal `⌊(g−1)/2⌋` and satisfy `R_rep^max≤rad≤D`; `check_repair_formula` verifies the direct ball definition edge-by-edge on all carriers with `n≤20`.

### 4.2 Exact matched/motif values

- `torus4x4` vs `circ16(1,4)`: same `N=16, Δ=4, E=32, β₁=17, g=4`, half-scale cover `5`, all-pairs `λ=4`; `D=rad` `4` vs `3`; balls `[1,5,11,15,16]` vs `[1,5,12,16]`.
- `torus4x4` vs `circ16(1,5)`: same list plus same full ball profile `[1,5,11,15,16]`; 4-cycles `24` vs `32`, `trace(A^4)=640` vs `704` ⇒ non-isomorphic.
- `Q4` explicit Gray isomorphism: verified for all 16 vertices and all neighbor sets.
- `MGG` simple-graph vs torus growth (exact diameters, N=n²):
  | `n` | `N` | `MGG` `D` | `MGG` `rad` | torus `D=rad` |
  |---:|---:|---:|---:|---:|
  | 4 | 16 | 3 | 2 | 4 |
  | 5 | 25 | 3 | 3 | 4 |
  | 6 | 36 | 4 | 3 | 6 |
  | 8 | 64 | 4 | 3 | 8 |
  | 10 | 100 | 5 | 4 | 10 |
  | 12 | 144 | 5 | 4 | 12 |
  | 16 | 256 | 6 | 4 | 16 |
  MGG balls from 0: `[1,5,15,16]` (N=16), `[1,5,24,58,64]` (N=64), `[1,5,24,96,221,255,256]` (N=256); torus balls at N=256: `[1,5,13,25,41,61,85,113,143,171,195,215,231,243,251,255,256]` (quadratic growth). All MGG simple graphs here have girth 3 (`R_rep^max=1`); the quoted spectral bound is for the original multigraph and is **not** transferred to the deduplicated graph.
- Girth–doubling check: `Heawood`, `MK16`, `Desargues20` (`Δ=3, g=6, r=1`): `T_2/T_1=10/4=2.5 ≥ ((3−2)/3)·2=2/3`; `Petersen` girth 5 is not in `g>4r+1` for `r≥1` (`applicable=false`).
- Min-cut: `K4+leaf` `λ(1,2)=3 > λ(1,4)+λ(2,4)=1+1`; ultrametric-like inequality holds for all triples in `torus4x4`, `circ16(1,4)`, `K4+leaf`, `Petersen`.
- Subdivision `C4→C8`: table in D6(3).
- Rule dependence: reset/identity identical on `P4,C4,K4`; OR differs.

**What the lab does not show.** All computations are finite (`N≤256` for MGG/torus growth; `N≤20` for full min-cut matrices and repair checks). The asymptotic statements are D5's analytic proof plus cited primary sources, not extrapolated from the table. The simple-graph MGG dedup is not claimed to inherit the multigraph spectral gap. No physical/curvature/dimension claim is inferred.

---

## 5. What this advances, failures, limits, residual risks

**Advances relative to W8-J/W8-C/W9-C/W10-F/W10-G.**
- W8-J gave response kinematics and an axiom ladder A1–A7 but no operational cone/repair/coordination definitions derived from local interventions; W11-D supplies D1–D4 with exact formulas and finite witnesses.
- W9-C/W10-F showed fault-tolerant reachability forces `β₁≥f` and exact `λ` but is a robustness/cut invariant; W11-D adds the non-metric/ultrametric structure of `λ`, the `R_rep` girth-half-radius identity, and the girth–doubling–coordination tradeoff D5 separating bounded-doubling geometric carriers from high-girth expanders.
- W8-J's `Q4` vs `torus4x4` panel item is corrected: they are isomorphic (`Q4≅C4□C4`); the genuine non-isomorphic matched-profile pair is `torus4x4` vs `circ16(1,5)`.
- W11-D sharpens the representation-relativity point: not only are numerical metrics presentation-relative (W8-C §4.1(vi)), but **every step/cone/repair/coordination quantity scales under subdivision**, while only reachability, `β₁`, and fixed-terminal cut values survive; extra axioms A0/A1/A3/A4/A5 are needed for any positive representation-invariant derived geometry.

**Refuted temptations / boundaries.**
1. *"Intervention/response data determines carrier geometry without specifying the rule."* False: reset/identity rules give identical signatures on `P4,C4,K4` (D1(3)); A0 needed.
2. *"Graph distance/diameter/radius is an intrinsic representation-invariant geometry."* False: `C4→C8` scales `d_inf,rad,ρ,R_rep` by subdivision while `β₁` and `λ` stay fixed (D6).
3. *"Low diameter is low dimension / expanders are geometric."* False: `K16` has `D=1`, half-scale cover 16, `P16` has `D=15`, cover 3 (W8-J `[I]`; lab); high-girth expanders have `D=Θ(log N)`, `R_rep=Θ(log N)`, doubling `Λ_dbl=Ω(N^{1/3})`, while torus has `D=Θ(√N)`, `R_rep=1`, `Λ_dbl≤9` (D5).
4. *"Bounded-degree + bounded doubling can support long-range global coordination and long local repair horizons simultaneously."* No: D5 gives bounded doubling ⇒ `g=O(log Λ_dbl)`, `R_rep^max=O(log Λ_dbl)`; a high-girth expander must have unbounded doubling and long local repair horizon (under the declared local-repair convention).
5. *"Anonymous cone-size profile determines the carrier."* False: `torus4x4` vs `circ16(1,5)` share full profile + coarse invariants, differ in 4-cycles/trace (D7(1)).
6. *"Min-cut is a metric."* False: `K4+leaf` violates triangle inequality; it satisfies the ultrametric-like similarity inequality (D3).
7. *"Graph connectivity/cycle rank is curvature."* Not claimed; all quantities are discrete graph/order/robustness invariants.

**Limits and residual risks.**
- The repair horizon D4 uses a declared ball-connectivity local repair convention (no re-add/template oracle); other repair architectures (W6-C hardened blocks, W11-B/W11-A consumptive rules) may have different horizons. D4/D5 are graph-carrier statements, not universal claims about all constructive worlds.
- D5 assumes finite connected `Δ`-regular carriers and `Δ≥3`; `Δ=2` (cycles/paths) and nonregular carriers satisfy only the stated boundary cases; the differentiability of the doubling constant `Λ_dbl` (and of cut distance `λ`) under non-uniform subdivision/weights is inherited from W8-C/W8-J.
- The LPS asymptotic girth statement is cited from Linial p.198; the original LPS 1988 paper was not fetched in this pass (`[P]` via Linial's statement). The MGG lab graph is the deduplicated underlying simple graph and only its exact finite diameters/balls are used; no spectral-gap transfer is claimed.
- The OR task is a deliberately simple global dependency task; `ρ_T=ecc(o)` depends on the faithful rule and full dependence on all inputs. Other tasks (e.g. 3-coloring a cycle) can have `log*` locality lower bounds (Linial Theorem 2.1) or `n−1` (Theorem 2.2), showing task choice matters; these are noted as prior art, not claimed as derived here.
- No claim of representation-invariant *positive geometry value* beyond coarse `β₁`/cut invariants; existence of richer interventional data forcing a value remains `[O]`.
- No physical, curvature, spatial-dimension, Lorentzian, quantum-gravity, agency, evolutionary-selection or universal-response claim.

---

## 6. Unresolved items and redirection

- `[O]` Extend D1–D5 to **event-order/DAG**, hypergraph/Levi and asynchronous consumptive carriers (W10-F §3, W11-A/B); the current proofs use graph balls and edge subdivision.
- `[O]` Characterize which local repair rules/architectures realize a finite repair horizon when local re-adding/templates are allowed (contrast W6-C hardened blow-ups and W10-G threshold availability); D4 is the minimum-cone no-template specialization.
- `[O]` General task classification for `ρ_T`: OR-all gives `rad`; cycle 3-coloring gives `Ω(log* n)` (Linial Thm 2.1); cycle 2-coloring gives `n−1` (Thm 2.2); characterize when coordination geometry is radius-like vs task-specific.
- `[O]` Whether a richer interventional semantics (e.g. full labeled response + declared interface + refinement gauge) forces a representation-invariant geometry *value* (not just inequalities/cut/cycle invariants), and whether such a value lifts to anything physical only under W8-J A1–A7 plus dynamics.
- `[O]` Non-uniform subdivision and weighted carriers: D6 gives uniform scaling; weighted edge lengths would require a declared A1/A3 gauge and are not covered by the exact lab.

---

## 7. Files, commands, validation

**Created (only these, Wave 11):**
- `notes/computation_as_spacetime/wave11/W11-D_derived_geometry.md` (this note)
- `experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/w11d_derived_geometry.py`
- `experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/tests/test_w11d_derived_geometry.py`
- `experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/results.json`
- `experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/README.md`
**Not modified:** any prior Wave-1–10 file, `DIRECTION.md`, `manuscript_causal_fabric.md`, other Wave-11 lane files. **No commit; no staged files.**

**Commands run (exact, from this worktree cwd):**
```bash
python3 experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/w11d_derived_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/tests/test_w11d_derived_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/results.json
```
**Recorded.** Producer `wrote .../results.json`, `checks: 17/17`; `results.json` SHA-256 `2290879e93a1f3b5e7555b170b66cd3f39d8c69407770be37905d5ab53b76f5b`; independent suite `Ran 11 tests ... OK` (runtime ~0.08 s; no producer import). Deterministic stdlib-only (no `random`, `time`, `datetime`); exact `int` arithmetic.

---

## 8. Forced/supplied comparison with prior lanes (compact)

| W11-D object | predecessor | what changed |
|---|---|---|
| `d_inf`, OR cones = graph balls | W8-J J1/J4 (cost/order/duration non-determination), W10-G (views) | now defined directly from single-site interventions under a declared local rule; rule-relative |
| `ρ_{OR}=rad` | W8-C access radius / W9-C `R` | exact dependency-cone theorem; global task geometry derived from responses |
| `λ(a,S)` non-metric | W10-F Prop. E exact robustness value | added ultrametric-like inequality, triangle failure, lab matrix |
| `R_rep(e)=⌊(ℓ_e−1)/2⌋` | new | exact local repair horizon identity + `R_rep^max≤rad` |
| girth–doubling–coordination tradeoff | W8-J J5.3 doubling reversal; W8-C §4.1(iv) | exact regular-carrier inequality D3 and expander/torus separation D5 |
| subdivision no-go | W8-C §4.1(vi) presentation relativity; W8-J J5.4 | step/cone/repair/coordination all scale; exact C4/C8 table; extra axioms listed |
| matched-profile non-determination | W8-C §2.3 finite pairs | `torus4x4` vs `circ16(1,5)`; corrected `Q4≅torus4x4` |
| degenerate rule no-go | new | reset/identity identical on `P4,C4,K4`; A0 faithfulness |

---

## 9. External primary-source ledger (read this pass)

1. **[P] S. Hoory, N. Linial, A. Wigderson, “Expander Graphs and Their Applications,” *Bulletin of the American Mathematical Society* 43(4) (2006), 439–561, DOI `10.1090/S0273-0979-06-01126-8`.** Read p.455 (PDF/article p.455, §2.4, bullet after Expander Mixing Lemma): “an `(n,d,α)`-graph `G` has diameter `O(log n)`,” with the ball-growth proof `|B(x,r+1)| ≥ (1+ε)|B(x,r)|` for `ε=1/2−α` while `|B(x,r)|≤n/2`; Corollary 5.4 p.484: every `(n,d)`-graph has `λ₂ ≥ 2√(d−1)(1−O(1/log² n))` and “the diameter of an `(n,d)`-graph is `Ω(log_{d−1} n)`”; Definition 5.11 p.488: Ramanujan graphs `λ_2(G)≤2√(d−1)` and existence by Lubotzky–Phillips–Sarnak / Margulis. Used for expander diameter bound in D5; standard Moore bound D5(1) proved self-containedly.
2. **[P] N. Linial, “Locality in Distributed Graph Algorithms,” *SIAM Journal on Computing* 21(1) (1992), 193–201, DOI `10.1137/0221015`.** Read p.194 (Introduction): in the synchronous distributed model every function of `G` can be computed in `O(diameter(G))` time and after that time every processor obtains complete knowledge of `G` and ID; p.195 **Theorem 2.1**: 3-coloring an `n`-cycle requires at least `1/2(log* n−3)` time (MIS `≥1/2(log* n−1)`); p.196 **Theorem 2.2**: 2-coloring a labeled `2n`-cycle requires at least `n−1` units; p.198 proof of Theorem 3.1 cites Lubotzky–Phillips–Sarnak graphs `R_{d,n}` on `n` vertices with all cycles of length `≥ (4/3)(log n / log(d−1))`. Used for the task-dependence note and the high-girth Ramanujan girth locator in D5.
3. **[P] M. Hopkins, S. Lovett, “CSE 291g: Expanders and HDX Course Notes,” UC San Diego, February 2021 (69 pp.).** Read Definition 1.3 p.3 (edge expansion/Cheeger constant `h(G)`), Corollary 1.17 p.8: for a `d`-regular `λ`-spectral expander with `λ<1/3`, `Ω(log n/log d) ≤ diam(G) ≤ O(log n)`; Construction 5.1 p.29: Margulis–Gabber–Galil graph `G_n` on `Z_n×Z_n`, vertices adjacent to `T_1v, T_2v, T_1v+e_1, T_2v+e_2` and four inverse moves, `T_1=[[1,2],[0,1]]`, `T_2=[[1,0],[2,1]]`, `e_1=(1,0)`, `e_2=(0,1)`, parallel edges/self-loops allowed; **Theorem 5.2** p.29: `λ(M_n)≤5√2` for the 8-regular multigraph. Used for the lab's finite MGG neighbor move set (deduplicated simple graph only; spectral bound not transferred).
4. **[I] Internal sources read in full this pass:** `DIRECTION.md`; `AGENTS.md`; `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`; `W10-F_intrinsic_geometry_value.md` (Theorem F/C, Prop. E, D/H; subdivision precision D3); `W10-G_endogenous_coupling.md` (E1–E6 and observer non-determination); `W9-C_intrinsic_geometry.md` (Theorem A/B, `RFT_edge`); `W8-J_dynamical_geometry.md` (J1–J6, A1–A7, doubling reversal, Q4/torus profile); `W8-C_task_language_geometry.md` (access ball-volume bounds, presentation relativity, local non-forcing pairs). Their results are cited as `[I]`/`[H]` and not silently rewritten; the sole correction recorded is `Q4≅C4□C4` (D7(2)), which is an internal consistency correction, not a modification of W8-J.

**Prior-art / novelty statement.** Moore bounds, girth, graph doubling, expander diameter `O(log n)`, Linial's locality lower bounds, Margulis–Gabber–Galil construction, Menger/min-cut, and the W8-C/W9-C/W10-F robustness results are standard or inherited prior art. No novelty is claimed for these ingredients. The lane's contribution is the operational intervention/response definitions D1–D4, the exact bridge `R_rep(e)=⌊(ℓ_e−1)/2⌋≤rad` and girth–doubling tradeoff D5, the matched-pair/subdivision/rule-faithfulness boundaries D6–D7, and the exact finite lab witnesses.

---

## 10. Manifest

- **Created:** `notes/computation_as_spacetime/wave11/W11-D_derived_geometry.md` (this note).
- **Created:** `experiments/computation_as_spacetime/wave11/W11_D_derived_geometry/w11d_derived_geometry.py`, `tests/test_w11d_derived_geometry.py`, `results.json`, `README.md`.
- **Not modified:** prior Wave-1–10 files, `DIRECTION.md`, `manuscript_causal_fabric.md`, other W11 lanes.
- **No commit. No staged files** (per Wave-11 brief).
- **Residual risks:** D4/D5 are graph-carrier statements with a declared no-template local repair convention; event-order/hypergraph/asynchronous extensions open; D5 constants are explicit but finite lab checks only finite instances (`N≤256`); MGG lab graph is the deduplicated simple graph (no spectral transfer); LPS girth statement read via Linial p.198, original LPS paper not fetched; `Q4≅torus4x4` correction to the W8-J panel is exact and explicit; no physical/curvature/dimension/quantum-gravity/agency/selection claim; no representation-invariant metric/topological value beyond coarse `β₁`/cut invariants found.
