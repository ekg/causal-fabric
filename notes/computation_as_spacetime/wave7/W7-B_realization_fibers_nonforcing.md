# W7-B — Behavior-indexed realization fibers: general non-forcing and the positive-forcing boundary

*Wave-7 lane W7-B. Written from `DIRECTION.md`, `WAVE7_BRIEF.md`, W6-J §§4–5, W5 T13/R14, W4 T6, W6-C, and the W1/W2 geometry non-forcing notes. Only this note and `experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/` are created; no prior file is modified; no commit.*

**Evidence labels.** **[P]** primary source read this pass (section/definition stated); **[P-A]** abstract/metadata or section-level primary source only; **[R]** bibliographic/secondary record; **[I]** inherited result from a prior internal note read in full this pass (not re-fetched/re-proved); **[H]** proved or exact derivation here; **[E]** exact finite computation in the W7-B lab (`results.json`); **[D]** synthesis/formulation judgment; **[B]** boundary/counterexample; **[O]** unresolved.

---

## 0. Orientation record (per `AGENTS.md` and `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What properties must a causal fabric possess for coherent, extended, *sustained generative* computation, and conversely which global causal/spacetime structures are compatible with local computational relationships and which are inevitable? This lane tests the behavior-indexed realization-fiber reformulation proposed by `W6-J_fresh_synthesis.md` §§4–5: necessity is constancy on a realization fiber over a declared behavior at a declared budget/observation/encoding; obstruction is fiber emptiness; recoverability is kernel factorization; and geometry forcing is constancy of a geometric functional on the fiber. The specific W7-B question is whether a sharp *general non-forcing theorem* holds for a broad class of behaviors/geometric functionals, or whether a task can force a non-supplied intrinsic geometric functional without naming geometry.

2. **Alternatives and assumptions held open.** (i) The fiber schema `(𝔅, ℜ, R, Obs, c)` with `ℜ` instantiated as classical layered graph/rule fabrics, finite event-order fabrics, anonymous portless uniform-rule fabrics, or repair-block carriers; (ii) exact behavior classes (one observed value) versus task classes (a predicate satisfied by several observed profiles), which behave differently; (iii) observation semantics `Obs` = boundary I/O, rooted view, or declared carrier/interface data; (iv) cost/representation grading `c` including supplied metrics (A4), block templates, interfaces, decoders, encoding; (v) positive ordering tasks (non-interference/standard example) and positive global-depth readout tasks (causal-radius bound); (vi) external comparators: anonymous-network view/fibration theory, universal-cover depth bounds, doubling dimension, order dimension. No global clock, foliation, metric, dimension, lattice, topology, physical substrate, or quantum-gravity claim is installed.

3. **Advance / boundary / failure.** Advance: an exact fiber decomposition separating *forcing* from *observational recoverability*; a general view/local-task non-forcing theorem across regular graphs and covers; a block-transfer non-forcing theorem for the repeatedly hardened repair/accumulation schema; a sharp separation between *cost-profile lower bounds* and *geometry constancy*; and two positive-forcing boundaries (intrinsic order dimension, intrinsic graph-metric doubling divergence) with exact hypotheses. Boundary: without a global/independence clause, no task in the declared local/view/repair classes forces an intrinsic metric or topological invariant; with such a clause, only divergence/order structure—not a unique geometry or low spatial dimension—is forced. Failure: claiming a task forces a lattice/manifold/dimension, treating a supplied metric/template/decoder as emergent, conflating recoverability with fiber constancy for multi-profile tasks, or counting theorem/test numbers as progress.

4. **Avoiding proxy progress.** No theorem, test, graph, or check count is treated as progress. The tests applied are: (i) does the fiber over the same declared task and budget contain geometrically inequivalent carriers? (ii) is a claimed forced functional literally constant on the fiber, or only bounded below on a supplied cost coordinate? (iii) does the result survive alternative presentations (portless vs. cover vs. rooted view vs. event order)? (iv) is a supplied metric/interface/template doing the forcing? Results: local/view and repair-task fibers vary across intrinsic geometry; fast-readout/one-anchor tasks force only a cost-profile inequality plus, in one exact A4 specialization, a divergence of an intrinsic graph-metric functional; order-dimension forcing is real but is not spatial/metric geometry.

5. **Unresolved questions and possible redirection.** A full syntactic/semantic classification of task languages that do/do not encode geometry is open. No task is constructed that forces a non-supplied, representation-invariant *metric/topological* geometric invariant without a global clause. The intrinsic graph-metric doubling corollary is only for the single-layer graph-metric specialization; the general layered-event A4 metric remains a supplied coordinate (W6-C). Whether an invariance-notion between order dimension and metric growth can be defined as an intrinsic geometric functional remains `[O]`. The H3 order-dimension upper-bound exhibit is corrected below (lower bound unaffected).

---

## 1. The fiber schema, exact decomposition, and the boundary of meaningful forcing

### 1.1 Definitions

A **fibered realization structure** is a quintuple `Σ = (𝔅, ℜ, R, Obs, c)` where:

- `𝔅` is a declared class of **behaviors/tasks** (e.g., boundary I/O relations, intervention-response tables, view-local predicates, repair/accumulation task schemas, or parametric depth/readout clauses);
- `ℜ` is a declared class of **realizations** (e.g., causal fabrics, labeled graphs with local rules, event orders with constraints, operator-valued processes);
- `R ⊆ ℜ × 𝔅` is the **realization relation**, with `r ⊨ b` abbreviating `(r,b) ∈ R`;
- `Obs : ℜ → 𝒪` is a declared **observation/access map** (e.g., boundary I/O, rooted view, full labeled causal structure; it may ignore part of `r`);
- `c : ℜ → C` is a **resource/encoding grading** into a preordered cost class `(C,≤)`; every supplied metric, interface, block template, decoder, factorization, and type syntax is part of the representation data recorded in `c` (or in the declared realization data whose use `c` records).

For `b ∈ 𝔅` and a budget `c₀ ∈ C`:

- **fiber:** `ℜ_b := {r ∈ ℜ : r ⊨ b}`;
- **budget subfiber:** `ℜ_b(c₀) := {r ∈ ℜ_b : c(r) ≤ c₀}`;
- `b` is **obstructed at `c₀`** if `ℜ_b(c₀) = ∅`, and **realizable** otherwise;
- **weak forcing:** a functional `G : ℜ → 𝒢` is *weakly forced by `b`* if `G` is constant on `ℜ_b`;
- **forcing at budget:** `G` is *forced by `(b,c₀)`* if `G` is constant on `ℜ_b(c₀)` (and the subfiber is nonempty); **non-forced** if it takes at least two values;
- **`Obs`-recoverability on a fiber:** `G` is *`Obs`-recoverable on `F ⊆ ℜ`* if `Obs(r)=Obs(r') ⇒ G(r)=G(r')` for all `r,r' ∈ F`, i.e. `ker(Obs|_F) ⊆ ker(G|_F)`;
- **observational non-identifiability:** there exist `r,r' ∈ F` with `Obs(r)=Obs(r')` and `G(r) ≠ G(r')`;
- **cost-profile statement:** for a declared cost functional `γ : C → V`, a **cost-coordinate lower bound** on `F` is `∀r∈F, γ(c(r)) ≥ L`;
- **intrinsic / gauge / supplied:** if `ℜ` carries a declared isomorphism/gauge equivalence `≃` (graph isomorphism, causal-poset isomorphism, allowed re-presentation/refinement), a functional is **intrinsic** if `r≃r' ⇒ G(r)=G(r')`; it is **representation-relative** if it is intrinsic to a presentation but not invariant under the allowed refinement; a functional that reads a supplied coordinate in `c` (e.g., an externally chosen metric `d`, a supplied block template or pointer basis) is **supplied/representation-functional**. A **generativity path** in `R` is a sequence `(r_n,b_n)` with `r_n⊨b_n` and a declared novelty predicate; W7-B does not develop generativity further.

A behavior `b` is **`Obs`-defined at budget `c₀`** if, inside `ℜ(c₀):={r:c(r)≤c₀}`, the subfiber `ℜ_b(c₀)` is a union of `Obs`-fibers: `r∈ℜ_b(c₀)` and `Obs(r')=Obs(r)` with `c(r')≤c₀` implies `r'∈ℜ_b(c₀)` for `r'∈ℜ`. Boundary I/O behavior classes are `Obs_IO`-defined; a view-local (duplication-invariant/N-blind) task predicate is `Obs_view`-defined; a task that names a global property of the carrier is generally **not** `Obs_IO`- or `Obs_view`-defined.

### 1.2 Theorem 1.1 (fiber decomposition of forcing) `[H]`

Let `b∈𝔅`, `c₀∈C`, and `F := ℜ_b(c₀) ≠ ∅`. For each `o∈Obs(F)` define the slice `F_o := {r∈F : Obs(r)=o}` and the slice value set `G(F_o) := {G(r):r∈F_o}`. Then:

**(i)** `G` is forced by `(b,c₀)` iff
1. `G` is `Obs`-recoverable on `F` (each `G(F_o)` is a singleton), and
2. the induced value is constant on `Obs(F)` (all those singletons coincide).

Equivalently, `|⋃_{o∈Obs(F)} G(F_o)| = 1`.

**(ii)** `G` forced ⇒ `G` `Obs`-recoverable on `F`; the converse fails whenever `Obs(F)` contains two observations with different induced `G`-values.

**(iii)** If `Obs` is constant on `F` (an **exact observational behavior**, e.g. `b` specifies one boundary I/O value and `Obs=Obs_IO`), then forcing and `Obs`-recoverability coincide.

**(iv)** If `b` is `Obs`-defined at `c₀` and `F=Obs^{-1}(P)∩ℜ(c₀)` with `P=Obs(F)`, then (i) becomes: `G` is forced iff `G` factors through `Obs` on `F` and the factor is constant on `P`.

*Proof.* `G(F)=⋃_{o∈Obs(F)} G(F_o)`. This union is a singleton iff every `G(F_o)` is a singleton and all their values coincide. (ii)–(iv) are immediate specializations. ∎

**Refinement of W6-J §4.2 `[D]`.** W6-J writes both “forcing = constant on the fiber” and “recoverability = `ker Obs ⊆ ker G` on the fiber”. These are **not** the same for a task behavior whose fiber contains several observed profiles. Recoverability says the observer can compute `G` *from what it sees* on the fiber; forcing says every realization of the task has the same `G`, regardless of what is seen. The difference is exactly the second condition above. For exact observational behaviors (`Obs` constant on the fiber) they coincide, which is why the shorthand was harmless in W6-J’s examples but not in general.

**Example `[E]`.** The lab’s 5-realization toy has observations `a: {r0,r1}` with `G=0`, `b: {r2,r3}` with `G=1` and `r4` with `G=0`. Among all `31` nonempty behavior subsets: `10` forced, `19` `Obs`-recoverable, `3` `Obs`-defined; forced⇒recoverable holds for all `31`; for all `3` `Obs`-defined behaviors, forced ⇔ recoverable ∧ profile-constant; and `{r0,r1,r2,r3}` is an explicit recoverable-but-not-forced behavior (`G∈{0,1}`, but `G` is a function of `Obs` on it). The same-`Obs` pair `(r2,r4)` has `G=1≠0`, giving observational non-identifiability on the `b`-fiber.

### 1.3 Proposition 1.2 (selection triviality and the no-free-lunch boundary) `[H]`

1. **Arbitrary-predicate triviality.** Let `ℜ` be a set and let `𝔅 = 2^ℜ` with `r⊨b_S ⇔ r∈S`. Then for every functional `G:ℜ→𝒢` and every `g∈𝒢`, the behavior `b_{G^{-1}(g)}` forces `G=g` on its fiber (if nonempty). More generally, `b_S` forces every functional constant on `S`. Hence, if `𝔅` is allowed to range over arbitrary predicates on `ℜ`, “some behavior forces `G`” is vacuous and cannot distinguish derived geometry from supplied selection.

2. **Observation-defined behaviors.** If `𝔅` consists only of `Obs`-defined behaviors at `c₀`, then no `G` that fails `Obs`-recoverability on `ℜ_b(c₀)` can be forced by `b`: any `F` that is a union of `Obs`-fibers and on which `G` varies contains an `Obs`-fiber on which `G` varies, or two `Obs`-fibers with different values; in both cases `G` is not constant on `F`.

3. **Selection boundary.** If `G` is not `Obs`-recoverable on `F` and a behavior `b` nevertheless forces `G` on `F`, then `b` must separate two realizations `r,r'∈F` with `Obs(r)=Obs(r')`: `b` is not `Obs`-defined. Thus forcing a non-observable geometric invariant requires a task that carries extra-observational information (e.g., a supplied metric/template or an explicit global clause), or an observation map that already includes the target structure.

*Proof.* (1) and (2) are immediate from Theorem 1.1; (3) is the contrapositive of (2). ∎

**Consequence.** A meaningful non-forcing theorem must quantify over a declared behavior class whose semantics is fixed independently of the target functional or the realization’s non-observed structure. The rest of this note proves such theorems for (a) local/view behaviors and coverings, (b) the W6-C hardened repair/accumulation task schema, and (c) exact observation-defined behaviors. It also identifies two declared tasks with extra clauses that do force intrinsic order/metric divergence.

### 1.4 Resource bounds versus geometry forcing: definitions `[H]`

To answer the brief’s requested boundary, keep three kinds of statement apart on a fiber `F=ℜ_b(c₀)`:

- **Quantitative structural necessity (resource/order bound).** `∀r∈F, Q(r) ≥ L(b,c₀)` for a scalar functional `Q` (degree, causal depth, width, cone size, cone volume, redundancy, supplied-metric doubling). `Q` may be intrinsic (depth, width) or supplied/representation (A4 doubling `δ`); in either case this is an inequality, not constancy.
- **Cost-coordinate bound.** `∀r∈F, γ(c(r)) ≥ L` for a declared cost/representation functional (e.g., `γ=δ_dbl` of a supplied A4 metric, or `M_N`, or `Δ`). This constrains the declared cost profile; it does not fix the carrier’s isomorphism class.
- **Geometry forcing (constancy).** For an intrinsic structural functional `G`, `∀r∈F, G(r)=g_*`; equivalently `|G(F)|=1`. This is the only notion that says a behavior *selects* a geometry/functional value.

**Lemma 1.3.** If `G` is only bounded below on `F` (`∀r∈F, G(r)≥L`) and takes at least two values on `F`, then `G` is **not** geometry-forced. A cost-coordinate lower bound on a supplied metric implies no geometry forcing in the intrinsic sense. Conversely, a cost lower bound can coexist with arbitrary intrinsic variation. ∎

**Corollary 1.4 (budget-pinning caveat).** A cost budget can create forcing by restricting the fiber: if `ℜ_b(c₀)` is a singleton or all its members share `G`, then `G` is forced at that budget. Every forcing claim must name `c₀`; `F` above is always budget-indexed. In particular, a budget that itself fixes a supplied metric/template/geometry is not a proof that the behavior forces that geometry.

---

## 2. General non-forcing for view-local behaviors in anonymous uniform-rule fabrics

### 2.1 Object and observation

Fix integers `b≥1`, `Δ≥1`, `T≥0`. Let `𝒰(b,Δ)` be the class of **anonymous portless uniform-rule fabrics**
`r = (G, f, x₀)` where:

- `G=(V,E)` is a finite connected simple graph with `max_v deg_G(v) ≤ Δ`;
- `Σ` is a finite alphabet with `|Σ| ≤ 2^b`; `x₀:V→Σ` is the initial node colouring;
- `f : Σ × (finite multisets over Σ of size ≤Δ) → Σ` is one deterministic symmetric local rule (self slot distinguished; no port/orientation labels), applied synchronously at every event `(v,t)` to the self state and the multiset of neighbour states at `t−1`;
- events are `(v,t)` with immediate predecessors `{(u,t−1):u∈N_G[v]}`.

The **rooted depth-`R` view** `∂_R(r,v)` is the depth-`R` truncation of the universal-cover tree of `G` rooted at `v`, with each node labelled by the initial state of the corresponding vertex (recursively: root label `x₀(v)`, children are the multiset of depth-`(R−1)` views of neighbours). Define:

- `Obs_root(r) := ∂_∞(r,v₀)` for a designated root `v₀` if supplied;
- `Obs_view,R(r) := { ∂_R(r,v) : v∈V }` — the **set/deduplicated collection** of depth-`R` rooted views. Multiplicities and `|V|` are **not** part of `Obs_view,R`; when a rooted instance is supplied, `Obs_root` is the single rooted view;
- a behavior `b` is **`R`-view-local** if its satisfaction is a predicate of the rooted-view set `Obs_view,R(r)` (equivalently, a duplication-invariant/**N-blind** predicate of the collection `(∂_R(r,v))_{v∈V}` that ignores multiplicities and `|V|`), e.g. `∀v P(∂_R(v))`, `∃v P(∂_R(v))`, or a declared function of the set of distinct rooted views. View-local behaviors do not count `|V|`; a predicate that depends on multiplicity or on `|V|` is **not** `R`-view-local (if `|V|` is part of the task interface it must be declared separately as a budget coordinate, not read through `Obs_view,R`).

**Lemma 2.1 (view determinism; U1)** `[I]`/`[H]`. For every `t≥0` and every `v∈V`, the state of `(v,t)` is a function of `∂_t(r,v)`. *Proof:* induction on `t`; at `t=0` the root label is `x₀(v)`; at step `t`, the rule reads the self state at `t−1` and the multiset of neighbour states at `t−1`, each a function of the corresponding depth-`(t−1)` view by induction; symmetry of `f` makes the result depend only on the multiset of child views. ∎

### 2.2 Theorem 2.2 (universal-cover degeneracy of regular graphs) `[H]`; `[P]` support

Let `G` be connected and `Δ`-regular, and let `x₀` be constant (`x₀(v)=σ₀` for all `v`). Then for every `v∈V` and every `R≥0`, `∂_R(r,v)` is the rooted depth-`R` complete `Δ`-ary tree with all labels `σ₀`; it is independent of `G`. Hence:

1. For every `R`, all connected `Δ`-regular graphs with alphabet `Σ`, rule `f`, and constant initial state have identical rooted `R`-views at every vertex, identical `Obs_root`, and identical local state trajectories at every `(v,t)`.
2. For any `R`-view-local (duplication-invariant/N-blind) behavior `b` (any depth/horizon) satisfied by at least one such regular fabric `r` in a budget class `ℜ(c₀)`, the fiber `ℜ_b(c₀)` contains **every** connected `Δ`-regular graph in `ℜ(c₀)` with the same `(Σ,f,σ₀)`: `Obs_view,R(r)` is the singleton set of the common rooted view at every `R`, with no multiplicity or `|V|` data. Consequently, any functional that takes at least two values on connected `Δ`-regular fabrics is non-forced by `b` at any budget `c₀` that admits two such fabrics with different values.
3. If the budget fixes `N=|V|`, the same statement holds on the subclass of connected `Δ`-regular graphs on `N` vertices; matched-`N` witnesses below show that nontrivial variation persists for `Δ=3` (`N=6,8`).

*Proof.* Induction on `R`: `∂_0(v)` is the one-node tree labelled `σ₀`. If every vertex has degree `Δ`, the root has exactly `Δ` children, each a neighbor of degree `Δ`; by induction every child's depth-`(R−1)` view is the same rooted complete `Δ`-ary tree (every node has `Δ` children, unwinding back-tracking walks as distinct nodes) labelled `σ₀`, so the multiset of children is independent of the graph and of `v`. View determinism (Lemma 2.1) gives trajectory equality. ∎

**External alignment `[P]`/`[P-A]`.** This is the portless, uniform-colouring view phenomenon behind anonymous-network views: Yamashita–Kameda define the view of a port-labelled graph (Definition 1, PDF p. 7) and prove views determine anonymous protocol information (Lemma 1 p. 8; Lemma 3/Norris p. 11); their view includes port labels, so ports/uniformity matter. Boldi–Vigna define graph fibrations (Definition 1, PDF p. 6) and prove the Lifting Lemma (Lemma 1, PDF p. 8) and the unique fibration-prime minimum base (Theorem 1, PDF p. 9); a connected `Δ`-regular graph with constant input has the one-vertex `Δ`-loop graph as its minimum base (all views equal). Norris’s depth-`n−1` criterion (as stated in YK Lemma 3 `[P]`; Norris abstract `[R]`) bounds when finite truncations determine infinite views; Krebs–Verbitsky `[P-A]` show that across two graphs with at most `n` vertices, matching to depth `T(n)` guarantees full universal-cover isomorphism with `T(n)=(2−o(1))n`, so finite-depth indistinguishability is not an artefact of small windows. (Universal-cover isomorphism itself still does not determine the graph: distinct covers have isomorphic universal covers.)

**Exact matched and unmatched witnesses `[H]`/`[E]`.** The lab verifies depth-3 view equality with constant initial state while the following intrinsic functionals vary:

| Pair (Δ) | `N` | diameter | girth | `β₁` | bipartite | `N` budget / role |
|---|---|---|---|---:|---|---|
| `C3` vs `C6` (Δ=2) | 3 vs 6 | 1 vs 3 | 3 vs 6 | 1 vs 1 | false vs true | unmatched `N`; cover pair |
| `K4` vs `Q3` (Δ=3) | 4 vs 8 | 1 vs 3 | 3 vs 4 | 3 vs 5 | false vs true | unmatched `N`; cover pair |
| `K_{3,3}` vs triangular prism (Δ=3) | 6 vs 6 | 2 vs 2 | 4 vs 3 | 4 vs 4 | true vs false | **matched `N=6`** |
| `Q3` vs Möbius ladder `M8` (Δ=3) | 8 vs 8 | 3 vs 2 | 4 vs 4 | 5 vs 5 | true vs false | **matched `N=8`** |

Thus `|V|`, diameter, girth, cycle rank, bipartiteness, and (by the covering/spectral argument below) adjacency spectra all vary across the same `R`-view-local fiber (the view set is identical). Which functionals *are* constant across the fiber? Exactly those determined by the rooted-view set (no `|V|`/multiplicity dependence): maximum degree, local degree profiles, local ball/motif counts read from a rooted view, and any duplication-invariant predicate defined directly on views. This is the sharp boundary of Theorem 2.2.

**Caveat `[B]`.** The theorem requires (a) no port labels and (b) constant initial colouring. With ports or nonuniform supplied initial colours, views can distinguish graphs (e.g., a port-labelled cycle can encode a periodic pattern); the covering lemma below handles arbitrary base colourings when the entire colouring is lifted from a base. A task that counts `N` (or requires an output vector of length `N`) is not view-local and forces `N` only in the trivial sense that `N` is part of its interface/budget.

### 2.3 Covering transfer and exact invariants

A **finite connected covering** of a simple graph `G` is a surjective graph map `π : G' → G` such that for every `v'∈V(G')`, the restriction `π : N_{G'}(v') → N_G(π(v'))` is a bijection (a special case of a graph fibration, Boldi–Vigna Definition 1 p. 6). For `r=(G,f,x₀)`, define the lifted fabric `r^π := (G', f, x₀∘π)`; with a designated root `v₀` or interface, lift to a chosen `v₀'∈π^{-1}(v₀)`.

**Lemma 2.3 (fibrewise view/trajectory invariance)** `[H]`; `[I]` U1. For every `v'∈V(G')`, every `R≥0`, `∂_R(r^π,v') = ∂_R(r,π(v'))`. Hence every state `(v',t)` equals `(π(v'),t)` for all `t`; every `R`-view-local (duplication-invariant/N-blind) behavior and every rule trajectory lifts fibrewise.

*Proof.* Induction on `R`; at `R=0`, `x₀∘π(v')=x₀(π(v'))`; at the induction step, the covering bijection identifies the multiset of neighbour views at `v'` with that at `π(v')`. View determinism (Lemma 2.1) then gives the trajectory statement; this is also the Lifting Lemma of Boldi–Vigna (Lemma 1, PDF p. 8) specialized to undirected simple covers. ∎

**Lemma 2.4 (covering invariants)** `[H]`. Let `π:G'→G` be a `d`-fold connected cover (`d≥2`) and `r,r^π` a lifted pair. Then:

1. `|V(G')| = d|V(G)|`, `|E(G')| = d|E(G)|`.
2. `β₁(G') := |E'|−|V'|+1 = d(β₁(G)−1)+1`.
3. `girth(G') ≥ girth(G)`, and strict inequality occurs (e.g., `C6→C3`: `6>3`; `Q3→K4`: `4>3`).
4. `diam(G') ≥ diam(G)` (π is surjective and 1-Lipschitz), and strict inequality occurs (`C6→C3`: `3>1`; `Q3→K4`: `3>1`).
5. **Adjacency spectrum.** Let `A_G` and `A_{G'}` be adjacency matrices and `(Pf)(v')=f(π(v'))`. Then `A_{G'}P=PA_G` and `P` is injective; hence the adjacency spectrum of `G` (with multiplicities) is a sub-multiset of that of `G'`, and since `|V'|=d|V|>|V|` the multisets differ.
6. **Ball volumes.** If `r < girth(G)/2` (integer `r`), then `B_{G'}(v',r)` projects isomorphically onto `B_G(π(v'),r)`, so the two ball volumes agree and local radius-`r` statistics are preserved. For `r ≥ girth(G)/2` they can split: `C3` vs `C6` at `r=2` gives `3` vs `5`; `K4` vs `Q3` at `r=2` gives `4` vs `7`.

*Proof.* (1) follows from fibre cardinality; (2) from `V'−E'=d(V−E)` and connectedness; (3) any cycle in `G'` projects to a closed walk in `G` containing a cycle of length at most that of the projected walk; (4) π is surjective and 1-Lipschitz; (5) `(A_{G'}Pf)(v')=Σ_{u'∼v'} f(π(u'))=Σ_{u∼π(v')} f(u)=(PA_Gf)(v')` because `π` maps `N(v')` bijectively to `N(π(v'))`; injectivity of `P` from surjectivity of `π`; (6) if two distinct vertices of `B_{G'}(v',r)` project to the same vertex of `G`, unique path lifting gives a closed walk in `G` of length `≤2r<girth(G)`, impossible; conversely every shortest path of length `≤r` in `G` from `π(v')` lifts uniquely, so `B_{G'}(v',r)` maps bijectively and locally bijectively onto `B_G(π(v'),r)`. (The ball need not be a tree; injectivity on radius `r` follows from the girth bound.) ∎

**Corollary 2.5 (covering non-forcing)** `[H]`. Let `b` be any `R`-view-local (duplication-invariant/N-blind) behavior satisfied by `r`, and let `c₀` be a budget admitting both `r` and `r^π`. Then every functional that varies on the pair `(r,r^π)`—among `N`, `β₁`, diameter, girth, adjacency spectrum, and ball volumes beyond the injectivity scale—is **not forced** by `(b,c₀)`. Functionals determined by rooted views (degree, local radius-<girth/2 profiles, root-view predicates) are constant on the pair and may be forced. If `c₀` fixes `N` exactly, a cover pair is not matched at that budget; the matched-`N` regular witnesses in Theorem 2.2 remain available for `Δ=3`, and covers then witness cross-budget observational non-identifiability (`Obs_root` equal, geometry different) rather than a matched-`N` failure.

**Lab checks `[E]`.** Exact cover maps `C6→C3` (`i↦i mod 3`) and `Q3→K4` (`000/111→0`, unit vector `e_i→i`, complement `e_i→i`) pass the local-bijection check. With a lifted non-uniform base colouring, depth 1–3 views agree fibrewise for all vertices; parity and majority state trajectories agree at `t=0..3`; `β₁` satisfies the covering identity (`C3/C6: 1`; `K4/Q3: 3→5`); ball sizes are `C3:[3,3,3]` vs `C6:[3,5,6]`, and `K4:[4,4,4]` vs `Q3:[4,7,8]` for radii `1,2,3`. All `67/67` producer checks and `9/9` independent checker tests pass.

**What this establishes conceptually.** For the broad class of `R`-view-local (duplication-invariant/N-blind) tasks, the fiber over a fixed task/rule/alphabet/degree budget contains all connected regular fabrics; no intrinsic metric/topological global invariant that varies among regular graphs can be forced. The only forced content is local-view content (which is part of the supplied observation/rule interface) and any quantity the task explicitly names. This is a precise, hypothesis-explicit non-forcing theorem, not a finite counterexample list.

---

## 3. The repeatedly hardened repair/accumulation task fiber

### 3.1 Setup (W6-C construction in fiber language)

Fix `f≥1`, `k:=f+2`, `Δ:=f+2`, alphabet `Σ={⊥,I,0,1}` (`b=2` bits/event). Define the fixed symmetric rule `h` of W6-C (independent of `f`): bits persist; `I→I`; a blank `⊥` with `z` zero- and `o` one-valued neighbours outputs majority (`1` if `o>z`, else `0`) when `z+o≥2`, and outputs `I` when `z+o≤1`.

For a base graph `G` with `n=|V(G)|` and max degree `≤Δ`, the **block blow-up** `B_f(G)` (W6-C Construction 4.1) has:
- one block `K_{f+2}` per base vertex;
- for each base edge `{u,v}`, two new inert connector vertices `w_{1},w_{2}` and a length-3 path `port_u - w_1 - w_2 - port_v`, using a distinct block vertex (port) for each incident base edge;
- `N=(f+2)n+2|E(G)|` vertices; max degree `≤f+2`; every block vertex has internal degree `f+1` and at most one external edge; every connector is adjacent to at most one block vertex; distinct blocks are at graph distance `≥3`.

Declare the **repair task schema** `b_rep(f,n)`:
- supplied partition into `n` blocks (`B_1,…,B_n`, fixed template `K_{f+2}`), state `x∈{0,1}^n` encoded as pristine block colours (block `i` all `x_i`, all non-block vertices `I`), supplied write/initialisation channel, supplied decoder reading block surviving bits/majorities;
- **repeated per-epoch adaptive transient deletion** `E2-rep`: for every horizon `T≥0` and every sequence `(D_0,…,D_{T−1})` with `|D_t|≤f` (possibly adaptive), at the attacked layer each block still has at least `k−f=2` surviving bit cells all equal to `x_i` (so a majority/tuple decoder recovers `x`), and after every update the state is pristine again;
- capacity `n=Θ(N)` across the carrier family (supplied writes; not endogenous configuration growth—`A-state` remains impossible at fixed `(N,b)` by W4 U4).

**Budget `c_0`**: fixes `(b=2, Δ=f+2, fault budget f, template K_{f+2}, n blocks, rule h, decoder, writes)` and permits the carrier graph/size to range over `B_f(G)` with `n=Θ(N)`; the supplied graph shortest-path metric is representation data in `c`, not derived from the rule. `N` varies over `[(f+4)n−2,\,2(f+2)n]` at fixed `n` (a constant factor).

### 3.2 Theorem 3.1 (uniform transfer: every blow-up is in the fiber) `[I]` W6-C Thm 3.3/4.2; `[H]` restatement `[E]` finite

For every finite connected `G` with max degree `≤f+2`, the fabric `B_f(G)` with rule `h` and pristine initial state satisfies `b_rep(f,n)` for all `T` and all adaptive deletion sequences. Hence `B_f(G) ∈ ℜ_{b_rep(f,n)}` for every admissible `G`.

*Proof (self-contained for the key step).* Induct on the epoch. Suppose the layer is pristine. Delete `D` with `|D|≤f`. Any non-deleted block vertex persists its bit. A deleted block vertex had `f+1` internal block neighbours; at most `f−1` of them are also deleted (itself is one of the `≤f` deletions), so at least `2` remain bit-valued with the block's common value `x_i`; its optional external neighbour is `I` in the pristine layer (or deleted, hence blank, not bit-valued). Rule `h` therefore outputs `x_i`. A deleted connector has at most one block neighbour and its other neighbours are inert/blank, so it has at most one bit-valued neighbour and outputs `I`. Non-deleted connectors remain `I`. Thus the next layer is pristine. The attacked layer retains at least `(f+2)−f=2` block bit cells equal to `x_i`, so decoding holds. ∎

### 3.3 Lemma 3.2 (blow-up metric distortion and invariant transfer) `[H]`

Let `G` be connected with diameter `D` and block blow-up `B=B_f(G)`. Then:

1. **Block-to-block distances.** For `x∈K_u`, `y∈K_v`, `u≠v`, and `d=d_G(u,v)`,
   \[
   3d \le d_B(x,y) \le 4d+1.
   \]
   Every vertex of `B` is within distance `≤1` of some block vertex. Hence `3D−2 \le \operatorname{diam}(B) \le 4D+3` for `D≥1`.
2. **Diameter/ball growth.** `diam(B)=Θ(diam(G))` with constants depending only on `f` (indeed the displayed `3,4` are independent of `f`); ball-growth exponents of families are preserved up to constants.
3. **Balanced separators.** A balanced vertex separator `S` of `G` yields a balanced separator of `B` of size `O_f(|S|)` (remove the corresponding blocks), and a balanced separator of `B` yields a balanced separator of `G` of size `O_f(|S|)` (map separator vertices to their blocks/edge endpoints); hence separator growth order is preserved up to constants.
4. **Bounded vs. unbounded graph-metric doubling.** For fixed `f`, the fixed-size blocks/connectors and fixed additive/multiplicative distortion imply: `G` has bounded doubling iff `B_f(G)` has bounded doubling (with constants depending on `f` and the base constant). In particular, path/cycle/torus bases give bounded-doubling blow-ups, while complete-binary-tree bases give unbounded-doubling blow-ups.

*Proof sketch.* (1) Upper: within a block ≤1 to a port; a shortest base path of length `d` gives `d` gadgets of length `3` and `d−1` internal block transitions of length `1`, plus ≤1 at each end: `3d+(d−1)+2=4d+1`. Lower: a path between distinct blocks must cross at least `d` base-edge gadgets, each of length `3`, so length `≥3d`. Every connector is adjacent to one block vertex, so is within distance `1` of a block. Add `−1/+1` for endpoints to obtain the diameter bounds. (2) immediate from (1). (3) Block/gadget sizes are bounded by a constant depending on `f`; balancedness changes by constant factors. (4) For bounded base doubling `λ_G`, pull a ball of radius `R` in `B` to a base ball of radius `O(R)`; cover it by `λ_G^{O(1)}` balls of radius `R/(4C)` by iterating doubling a constant number of times; each pulls back into a `B`-ball of radius `R/2` for large `R` (small `R` are bounded by `(\Delta+1)^{R_0}`). Conversely, a maximal `(3R)`-separated set of base vertices in `B_G(u,2R)` maps into a `B`-ball of radius `O(R)`; doubling of `B` bounds its size by `λ_B^{O(1)}`, hence the base ball is coverable by `λ_B^{O(1)}` radius-`R` balls. ∎

### 3.4 Corollary 3.3 (repair/accumulation fiber non-forcing) `[H]`; asymptotic W6-C/W5; finite `[E]`

Fix `f≥1`, rule `h`, template `K_{f+2}`, budget `c_0` as above, and take base families with `n→∞` and max degree `≤f+2`. Then the fiber `ℜ_{b_rep(f,n)}` contains all `B_f(G)`, including blow-ups of:

- path/cycle bases: `diam(B)=Θ(N)`, balanced separator `Θ(1)`, bounded graph-metric doubling;
- 2-D torus `C_L×C_L` base (`n=L²`): `diam(B)=Θ(√N)`, separator `Θ(√N)`, bounded graph-metric doubling (W6-C §4.1; base torus cover by four half-radius balls, finite torus quasi-isometry);
- complete binary tree base: `diam(B)=Θ(log N)`, balanced separator `Θ(1)`, unbounded graph-metric doubling (ball of radius `r` in the tree contains `2^r` leaves and requires `λ≥2^{r/2}→∞`);
- (conditional, inherited standard expander facts) bounded-degree expander base: `diam(B)=Θ(log N)`, separator `Θ(N)`, unbounded doubling.

Therefore none of: topology, bounded vs. unbounded graph-metric doubling, diameter growth exponent, balanced-separator growth class, or a geometric “dimension value” is forced by the repeated-fault repair/accumulation task. What *is* forced/required is the **supplied local interface/resource content**: the `K_{f+2}` template, min internal degree `f+1` for this threshold-2 construction, `Δ≤f+2` in this class, `n` blocks with `n=Θ(N)`, fault budget `f`, decoder, and the coding/volume inequalities below. The finite lab corroborates the `f=1`/`f=2` transfer and finite invariant variation; asymptotic claims are analytic above and inherited from W5 T13/W6-C, not inferred from finite windows.

**Finite lab `[E]` (`f=1`, `K3`, `n=4` matched blocks, rule `h`, adaptive horizon 3):**

| base | base `N` | base `D` | base sep | blow-up `N` | blow-up `D` | blow-up sep | blow-up `λ_int` | 3-epoch adaptive campaign |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `P4` | 4 | 3 | 1 | 18 | 13 | 1 | 4 | all `7,239` transitions pass |
| `C4` | 4 | 2 | 2 | 20 | 9 | 2 | 4 | all `9,723` transitions pass |
| `K4` | 4 | 1 | 2 | 24 | 7 | 3 | 4 | all `16,275` transitions pass |
| `star4` | 4 | 2 | 1 | 18 | 9 | 1 | 4 | all `7,239` transitions pass |

(Total `40,476` update transitions; all template/degree/connector/block-distance checks pass; every attacked layer has ≥2 surviving bits per block. Note the exact matched pair `P4` vs `star4`: both have `n=4` blocks and `N=18` blow-up vertices, identical `(b,Δ,f,template,rule)`, yet diameter `13` vs `9`; `C4` and `K4` add `N=20,24` with separators `2,3`.) For `f=2` (`K4` blocks, rule `h`), exhaustive one-step closure from pristine over all deletion subsets `|D|≤2` has `137` actions on `P3` (`N=16`) and `172` actions on `C3` (`N=18`), with `0` bad transitions. The finite `λ_int` is a radius convention and all four are `4` here; no finite doubling-splitting claim is made—the asymptotic split is proved via the tree/torus bases.

**Scope warnings preserved.** The template `K_{f+2}` is supplied; this is not a theorem that arbitrary bounded-degree graphs admit the task (a path does not contain a `K5`). The threshold-2 rule is a sufficient repeated-fault construction, not a necessity classification; T13-C/R14’s earlier rule is not repeatedly hardened (W6-C Proposition 3.1), and no universal 1-D impossibility is claimed (Gács boundary). The whole-carrier graph metric is supplied representation data (`A4`), except in the static single-layer specialization of §5.2.

---

## 4. What a task can force: cost-profile inequalities versus intrinsic geometry

### 4.1 The W6-C single-anchor volume–coding bound (exact statement; preserved qualifications)

Keep W6-C §4.2 and W5 T13-B. Let an `n_N`-bit record be encoded in a region and decoded by a single supplied anchor `a` from the radius-`R_N` causal cone `L_a(R_N)` after any `f_N` deletions (single-anchor task with supplied decoder; **not** the anchor-state-only variant). Then, with `b` bits/event and the exact binary erasure redundancy `r_{2^b}(n_N/b,f_N)` (W6-C exact values for `f=1,2,3`, fixed-`f` leading term, finite nonlinear advantage; no re-derivation here):

\[
|L_a(R_N)|\ \ge\ \frac{n_N}{b}+r_{2^b}\!\left(\frac{n_N}{b},f_N\right)
\ \ge\ \frac{n_N}{b}+\frac{f_N}{b},
\tag{4.1}
\]
and under supplied A4 metric `d` with unit-ball density `M_N` and doubling `δ_N`,
\[
M_N(2R_N)^{\delta_N}\ \ge\ \frac{n_N}{b}+r_{2^b}\!\left(\frac{n_N}{b},f_N\right).
\tag{4.2}
\]
Without any metric, bounded degree `Δ_N` gives
\[
R_N\ \ge\ \log_{\Delta_N+1}\!\left(\frac{n_N}{b}+r_{2^b}\!\left(\frac{n_N}{b},f_N\right)\right)-1.
\tag{4.3}
\]

If `R_N=O(\log n_N)`, `Δ_N=O(1)`, `M_N=O(1)`, then (4.2) forces
\[
\delta_N\ \ge\ \frac{\log_2(n_N/(bM_N))}{\log_2(2R_N)}
\ =\ \Omega\!\left(\frac{\log n_N}{\log\log n_N}\right)\ \to\ \infty,
\tag{4.4}
\]
or else `M_N→\infty`. This is an inequality on the **supplied-metric cost coordinate**. It excludes bounded-`δ_N` supplied metrics at bounded density; it forces no lattice, manifold, low dimension, or unique topology: complete binary trees and expanders satisfy fast readout with unbounded supplied-metric doubling, but their separators and topologies differ (W6-C Corollaries 4.4–4.5). The proof of (4.1) uses the restricted record code on `L_a(R_N)`, minimum distance `≥f_N+1` (else delete differing positions and the supplied decoder collides), and the A4 doubling iteration; (4.3) uses at most `(Δ_N+1)^R` predecessors in the causal cone. `[I]` W6-C; exact `r_{2^b}` bounds in W6-C §2.

**Preserved W6-C qualifications `[I]`/`[H]`.**
- `d, M_N, δ_N` are supplied; `M_N, δ_N` may grow with `N`; `d` is not derived from the rule; A4’s step-length bound, density, and doubling are extra axioms.
- `δ_dbl` is not an intrinsic invariant of the carrier; it is a metric/representation coordinate, included in `c` by the schema’s convention.
- `R_N=O(\log n_N)` is a **global clause** (anchor + radius scaling + supplied decoder over the cone); it is not a view-local task.
- The exact coding results of W6-C (binary `r_2(n,1)=1`, `r_2(n,2)=min{r:n≤2^r−1−r}`, `r_2(n,3)=1+r_2(n,2)`, fixed-`f` leading `⌊f/2⌋log₂n+O(f log f)`, growing-`f` `Θ(f log(n/f))` via GV, finite `r_2(8,4)=7<8`, `r_2(8,5)=8<9`) supersede T13’s odd-`f` BCH coefficient and BCH-only proof; none of this changes the order `n/b` in (4.4).

### 4.2 Proposition 4.1 (same carrier, two admissible A4 metrics) `[E]`

Take the path `P6` with its graph metric `d_path` and the equilateral unit metric `d_eq(v,w)=1` for `v≠w`, `0` for `v=w`. Both satisfy “every direct causal step has length `≤1`” (the path’s direct causal steps are edges; all distinct vertices are distance `1` in `d_eq`). Both are valid supplied A4 metrics on the same carrier/rule/interface with different cost coordinates:

| metric | `M` (max unit ball) | `λ_int` (exact discrete) | diameter |
|---|---:|---:|---:|
| path shortest-path | 3 | 3 | 5 |
| equilateral unit | 6 | 6 | 1 |

Thus `(M,δ_dbl)` can vary on the same carrier/behavior without changing any intrinsic carrier structure; when density is allowed to grow, the fast-readout inequality can be satisfied at bounded `δ_dbl` by inflating `M`. With `M=O(1)` fixed, (4.4) forces `δ_dbl→∞`—for the supplied metric; for the graph metric of a bounded-degree tree/torus this is a genuine growth statement (see §5.2). This is exactly the W6-C supplied-metric qualification made explicit in the fiber schema.

### 4.3 Corollary 4.2 (the boundary requested by the brief) `[H]`

Let `F=ℜ_b(c₀)`. Then:

1. A **resource/cost lower bound** has the form `∀r∈F, Q(r)≥L` (or `γ(c(r))≥L`) with `Q` an order/resource functional or `γ` a representation coordinate; it does **not** force geometry: `F` may contain arbitrary intrinsic variation above the bound, and `Q` may be supplied/representation-relative.
2. **Geometry forcing** is constancy `|G(F)|=1` of an intrinsic functional `G` on `F`.
3. Every non-forcing theorem in §§2–3 exhibits a single fiber (same declared behavior, same budget) with at least two distinct values of intrinsic geometric functionals. Every positive bound in §4.1 is a lower-bound inequality, not constancy; the only way a behavior forces a geometry value in our examples is either (i) the task/budget explicitly names/encodes that structure (supplied template, metric, anchor/radius, planarity clause, etc.), or (ii) an order/independence task whose clauses already supply the relation pattern (§5.1).

---

## 5. The positive-forcing boundary: two tasks that force an intrinsic functional

### 5.1 Theorem 5.1 (intrinsic order-dimension forcing by a non-interference task) `[H]`; `[P]` order-dimension theorem; `[E]` finite

Let `S_n` be the Dushnik–Miller **standard example**: `2n` elements `a_1,…,a_n,b_1,…,b_n` with `a_i < b_j` iff `i≠j`, and no other strict comparabilities. Define the task `b_{S_n}` on finite deterministic event-order fabrics with designated events and a boundary output: the designated `2n` events are distinct, and the induced causal order on them is exactly `S_n` (all `a_i ≺ b_j` for `i≠j`; `a_i` and `b_i` causally incomparable; `a_i,a_j` mutually incomparable and `b_i,b_j` mutually incomparable for `i≠j`). The task names no metric, dimension, or “order dimension”.

**Claim.** Every realization `r⊨b_{S_n}` has Dushnik–Miller order dimension `dim_OM(C(r)) ≥ n`.

*Proof.* By hypothesis the designated `2n` events form an induced subposet isomorphic to `S_n`. Order dimension is monotone under induced subposets: restricting a realizer of the full causal poset to the designated subset gives a realizer of the induced subposet. It remains to show `dim_OM(S_n)=n`.

- **Lower bound `≥n`.** Let `L_1,…,L_m` be linear extensions of `S_n` whose intersection is `S_n`. For each `i`, since `a_i` and `b_i` are incomparable in `S_n`, some `L_t` must put `b_i < a_i`. No single linear extension can put `b_i<a_i` and `b_j<a_j` for `i≠j`: together with the required relations `a_i<b_j` and `a_j<b_i`, it would contain
  \[
  b_i < a_i < b_j < a_j < b_i,
  \]
  a cycle in a total order. Hence at least `n` linear extensions are needed.
- **Upper bound `≤n`.** For each `i=1,…,n` define `L_i` by ordering:
  \[
  \{\text{all } a_j\ (j\ne i)\},\quad b_i,\quad a_i,\quad \{\text{all } b_j\ (j\ne i)\},
  \]
  with any fixed order inside the two blocks (e.g. increasing indices). Each `L_i` respects all relations of `S_n`: for `j≠k`, if `k=i` then `a_j` is in the first block before `b_i`; if `j=i` then `a_i` is after `b_i` and before all `b_k` (`k≠i`); if `j,k≠i`, `a_j` is in the first block and `b_k` in the last. The intersection of the `L_i` has all cross relations `a_j<b_k` (`j≠k`); `b_i<a_i` in `L_i` removes the diagonal; `a_k<a_j` in `L_j` and `a_j<a_k` in `L_k` remove all `a`-comparabilities; `b_j<b_k` in `L_j` and `b_k<b_j` in `L_k` remove all `b`-comparabilities. Hence the intersection is exactly `S_n`.∎

**Correction to W1 H3 Lemma 3.2 `[H]`/`[E]`.** H3’s lower-bound cycle argument is correct, but its parenthetical upper-bound construction—“an order with `b_i` first, then all `a`’s, then all `b`’s except `b_i`”—is **not** a linear extension of `S_n` for any `n≥2`: it violates the required relation `a_j<b_i` for every `j≠i` (for example, `n=2` `b_1` first violates `a_2<b_1`). The corrected `L_i` above places all `a_j (j≠i)` before `b_i`. The lab verifies the corrected realizer and checks the naive order fails, for `n=2,3,4`. The lower bound and `dim_OM(S_n)=n` are unchanged.

**Boundary: the same boundary I/O behavior does not force `dim_OM` `[H]`/`[E]`.** Give both fabrics the trivial boundary behavior “no inputs; one designated output event with constant value `0`”. The `S_n` poset fabric (with the output event attached irrelevantly) has `dim_OM≥n`; a **central coordinator** fabric with all pairs `a_i≺b_j` including `i=j` (the complete height-2 poset `C_n`) has `dim_OM(C_n)=2` (for `n≥2`): the two orders `a_1…a_n b_1…b_n` and `a_n…a_1 b_n…b_1` intersect to give all `a_i<b_j` and no within-block comparisons; `C_n` is not a chain. Both realize the same boundary I/O. Thus the boundary behavior alone is non-forcing; the explicit non-interference/order clause in `b_{S_n}` is load-bearing. `dim_OM` is an intrinsic, metric-free **order** dimension, not a spatial or metric dimension; hidden comparabilities collapse it to 2. Lab `[E]`: `S_2,S_3,S_4` have `6,48,720` linear extensions; every extension reverses at most one diagonal pair (histograms `{0:4,1:2}`, `{0:36,1:12}`, `{0:576,1:144}`); the corrected `n`-order realizers and the coordinator two-order realizations check exactly.

### 5.2 Theorem 5.2 (a global depth clause forces intrinsic graph-metric doubling divergence) `[H]`/`[I]` W6-C §4.2 specialization

Now specialize A4 to the **canonical carrier graph metric** on a static/single-layer local fabric. Declare the realization class `ℜ_gather` of finite connected simple graphs `G=(V,E)` with a designated anchor `a∈V`, max degree `≤Δ`, alphabet `≤b` bits/event, and an `n`-bit record presented at distinct source vertices (source-separated interface; at most `b` bits per source event), with an output event at `a` (or supplied decoder) required to recover the record from its causal past of depth `≤R`. The behavior/task `b_gather(n,R)` includes the **global clause** that the causal depth from every source to the anchor's output is `≤R`; it names no metric, doubling dimension, or topology.

**Claim.** Every `r∈ℜ_{b_gather(n,R)}` has at least `⌈n/b⌉` distinct source vertices inside `B_G(a,R)`, and the canonical graph-metric doubling dimension `δ_G := log_2 λ_G` satisfies
\[
\frac{n}{b}\ \le\ |B_G(a,R)|\ \le\ (\Delta+1)\,(2R)^{\delta_G},
\qquad\text{hence}\qquad
\delta_G\ \ge\ \frac{\log_2(n/(b(\Delta+1)))}{\log_2(2R)}.
\tag{5.1}
\]
In particular, with `Δ,b` fixed and `R=O(\log n)`,
\[
\delta_G\ =\ \Omega\!\left(\frac{\log n}{\log\log n}\right)\ \to\ \infty.
\tag{5.2}
\]

*Proof.* By influence-ancestry in local fabrics (W1 H1 Lemma 1 / W2 T2 Prop. 2.2 `[I]`), every source bit that the output depends on lies in the causal past of the output event. A causal path of length `≤R` in a graph-local layered fabric from a source vertex to the anchor's vertex projects to a graph walk of length `≤R`; hence every source vertex lies in `B_G(a,R)`. Distinct source vertices carry at most `b` bits each and the `n`-bit record is injectively encoded, so there are at least `⌈n/b⌉` sources in the ball. The graph metric satisfies A4 with `M=Δ+1` (closed unit ball `≤Δ+1`), direct step length `1`, and doubling constant `λ_G=2^{δ_G}` (by definition of graph-metric doubling). Iterating half-radius covers gives `|B_G(a,R)| ≤ (Δ+1) λ_G^{⌈log_2 R⌉} ≤ (Δ+1)(2R)^{δ_G}` (as in W2 T2 Theorem 4.1 / W4 T6 U2–U3 `[I]`), which with `|B_G(a,R)|≥n/b` gives (5.1); substituting `R=O(\log n)` gives (5.2).∎

**Sharp qualifications `[H]`/`[B]`.**

1. **Global clause is essential.** A view-local/gather task with no bound on causal depth (or with polynomial depth `R=Θ(n^{1/d})`) does not force `δ_G→∞`: grids with `R=Θ(√n)` satisfy the weaker clause at bounded `δ_G=Θ(2)`. The displayed divergence uses the sub-linear/logarithmic depth clause `R=O(\log n)`.
2. **Divergence, not constancy.** Even here `δ_G` is not constant on the fiber: complete binary trees (root anchor, degree 3, `R=Θ(\log n)`, unbounded `δ_G`, balanced separator `1`) and bounded-degree expanders (diameter `Θ(\log n)`, unbounded `δ_G`, separator `Θ(N)`) both satisfy `b_gather`; the forced content is the lower bound (5.1), not a geometry value, topology, or low dimension. This is Corollary 4.2 applied to an intrinsic graph functional.
3. **Intrinsic graph metric vs. supplied A4 metric.** The theorem is the specialization of W6-C Corollary 4.4 where the supplied A4 metric is chosen to be the canonical graph metric; then `M=Δ+1` cannot grow, so the bound cannot hide in density (unlike §4.2’s equilateral witness). With an arbitrary supplied A4 metric, only the supplied-coordinate `δ_N` is forced; the intrinsic graph-metric statement is not available for that arbitrary metric. This preserves W6-C’s qualification exactly.
4. **Presentation relativity.** “Intrinsic” here means intrinsic to the declared carrier-graph realization (isomorphism-invariant); it is **not** invariant under subdivision/refinement of the fabric (W1 H3 Lemma 2.2 / W2 T2 Prop. 2.3 `[I]`). Subdividing edges by a constant factor scales distances and changes the event count; non-constant subdivision changes the depth budget. The theorem is therefore a boundary result about a declared graph-presentation functional, not a representation-invariant spacetime dimension.
5. **Supplied interface.** The anchor, source-separated interface, decoder, and alphabet/degree bound are supplied. If inputs are serialized on a thread or packed into fewer vertices, the count `⌈n/b⌉` of source events and the ball-size conclusion change (W2 T2 Prop. 3.3 `[I]`); if degree `Δ` or density grows, (5.2) is evaded.
6. **Finite lab corroboration `[E]`.** On 12 small graphs the exact discrete `λ` and ball sizes satisfy (5.1)’s finite analog `|B(v,R)| ≤ M λ^{⌈log_2 R⌉}` and the degree-cone bound `|B(v,R)| ≤ (Δ+1)^R` for all vertices/radii. Example exact values: `C16` has `D=8, λ_int=3`; complete binary tree on 15 vertices has `D=6, λ_int=5`; `torus C4×C4` has `D=4, λ_int=5`; `Q3` has `D=3, λ_int=4`. These finite values are illustrations of the exact inequality, not asymptotic claims.

**What this does and does not deliver for W7-B.** It *does* deliver a task (`b_gather`, with a global depth/radius clause and no metric/dimension vocabulary) that forces divergence of a non-supplied intrinsic graph-metric functional, strengthening the negative-only picture. It *does not* deliver a task that forces a non-supplied intrinsic **metric/topological geometry value** without any global or independence clause: the clause names the causal depth/readout radius, and the conclusion is a divergence bound, not a selected geometry. We found no such stronger positive task in the declared classes.

---

## 6. Relation to prior waves and external literature

### 6.1 Internal prior results (fiber restatement)

| Prior result | Fiber restatement | Status/qualification |
|---|---|---|
| W6-J §4.2 fiber schema | Definitions 1.1; Theorem 1.1 adds the missing separation of recoverability and fiber constancy for multi-profile tasks | `[I]`/`[H]`; no prior file edited |
| W1 H1 Prop. 1, W1 H3 Lemma 2.2, W2 T2 Props. 2.1–2.4 | Selection triviality (Prop. 1.2); unbounded-resource collapse/cost relocation are fiber non-forcings at budgets admitting collapse/paths/trees/stars | `[I]`; reproduced in schema form |
| W4 T6 U1/U2, R3 finite evidence | Lemma 2.1 view determinism; Theorems 2.2–2.4 regular-graph/view non-forcing; finite matched `N=36` variation inherited | `[I]`; new exact matched-`N` witnesses in lab `[E]` |
| W1 H4 Prop. 1 kernel criterion | Theorem 1.1 `Obs`-recoverability condition; non-identifiability = equal `Obs`, different `G` | `[I]`; sharpened for task vs exact behaviors |
| W5 T13-B1/B2/B3, W6-C §4.2 | §4.1 volume–coding and fast-readout inequalities with exact `r_{2^b}` and supplied-metric qualifications; §5.2 graph-metric specialization | `[I]`; qualifications preserved |
| W5 T13-C, R14, W6-C §§3–4 | §3 hardened `h`/`K_{f+2}` transfer theorem; repeated-fault non-forcing; T13-C/R14 single-burst not repeatedly hardened; corrected rule/spacing; no universal 1-D impossibility | `[I]`; finite lab independently exercises `f=1` all-adaptive `T=3` and `f=2` one-step closure, not a re-run of W6-C `f=3` |
| W5 T10/T11, W4 T8, W6-A (via W6-J §3.2) | Factorization/premium results are cost/representation tradeoffs, not geometry forcing; same inequality-vs-constancy separation | `[I]` via W6-J / `[D]` comparison only |
| W1 H3 Lemma 3.2 | `dim_OM(S_n)=n`; corrected explicit upper-bound realizer; boundary coordinator `dim_OM=2` | `[I]` with erratum `[H]`/`[E]` |

### 6.2 External primary sources read this pass

1. `[P]` **M. Yamashita, T. Kameda**, “Computing on Anonymous Networks, Part I: Characterizing the Solvable Cases,” *IEEE Trans. Parallel and Distributed Systems* **7**(1), 69–89 (1996), DOI 10.1109/71.481599; author PDF `https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf`. Read: §3 Definition 1 (view), PDF p. 7 (printed p. 6); Lemma 1 PDF p. 8; Corollary 1 and Definition 2 (symmetricity) PDF p. 9; Lemma 3 (Norris depth `n−1` view equivalence) PDF p. 11 (printed p. 10); §2 model PDF pp. 5–7. Used for rooted views and the port-labelled view framework.
2. `[P]` **P. Boldi, S. Vigna**, “An Effective Characterization of Computability in Anonymous Networks,” *DISC 2001*, LNCS 2180, pp. 33–47, DOI 10.1007/3-540-45414-4_3; PDF `https://vigna.di.unimi.it/ftp/papers/Effective.pdf`. Read: Definition 1 (graph fibration) PDF p. 6; Lemma 1 (Lifting Lemma) PDF p. 8; Theorem 1 (unique fibration-prime minimum base, fibre = same view) PDF p. 9; Theorem 2 PDF p. 10; Theorem 3 (effective characterization) PDF p. 11. Used for covering/fibration lift and minimum-base view equivalence.
3. `[P-A]` **A. Krebs, O. Verbitsky**, “Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth,” arXiv:1407.3175v2 (2015), 25 pp., DOI 10.48550/arXiv.1407.3175; abstract read `https://arxiv.org/abs/1407.3175`. Reports `T(n)=(2−o(1))n` for matching rooted universal covers across graphs of at most `n` vertices, and colour-refinement round lower bounds. Used only as an abstract-level qualification on finite-depth view equivalence; no theorem number claimed.
4. `[R]` **N. Norris**, “Universal covers of graphs: Isomorphism to depth `n−1` implies isomorphism to all depths,” *Discrete Applied Mathematics* **56** (1995) 61–74, PII 0166218X93E0133J. Primary text not fetched this pass; theorem statement used via YK Lemma 3 `[P]` and the abstract/metadata search record.
5. `[P]` **G. M. Bergman**, “Some frustrating questions on dimensions of products of posets,” preprint; *Discrete Mathematics* **349**(6) (2026) 115002, DOI 10.1016/j.disc.2026.115002; PDF `https://math.berkeley.edu/~gbergman/papers/poset_dim.pdf`. Read: Definition 1.1 (poset dimension) p. 2; standard example `S_n` eq. (1.6) p. 2; proof that `dim(S_n)=n` p. 2; remark p. 3 that a bijective isotone non-isomorphism can increase, decrease or leave dimension unchanged. Original Dushnik–Miller 1941, *Amer. J. Math.* **63**(3), 600–610, DOI 10.2307/2371374, is `[R]` (not fetched; the needed `dim(S_n)=n` proof is self-contained above).
6. `[P]` **A. Gupta, R. Krauthgamer, J. R. Lee**, “Bounded Geometries, Fractals, and Low-Distortion Embeddings,” *Proc. 44th IEEE FOCS* (2003); PDF `https://www.cs.princeton.edu/courses/archive/spr05/cos598E/bib/Gupta-bounded-geometries-fractals.pdf`. Read: p. 1 doubling constant/dimension definition and finite-metric bound; p. 3 Proposition 1.1 (`|B(x,t)∩Y| ≤ λ^{⌈log₂(t/r)⌉}` for an `r`-separated net `Y`). Used for the doubling definition and ball-cover iteration.
7. `[I]` Internal notes read in full this pass: `DIRECTION.md`; `WAVE7_BRIEF.md`; `W6-J_fresh_synthesis.md` §§4–5 (and §8 reconciliation); Wave-5 `T13_uniform_geometry_task_forcing.md`, `R14_uniform_repair_geometry.md`; Wave-4 `T6_sustained_geometry_uniform_rules.md`; Wave-1 `H1-realization-classes.md`, `H3-forced-geometry.md`, `H4-nonidentifiability.md`; Wave-2 `T2_resource_forcing_geometry.md`; Wave-6 `W6-C_uniform_geometry.md` (supplied-metric qualifications and exact coding/repeated-fault results). Their inherited results are cited as `[I]`, not re-proved except where explicitly restated.

**Prior-art / novelty statement.** The fiber/identifiability framing is standard inverse-problem/observational-equivalence language; the view/fibration, universal-cover, order-dimension, doubling-dimension, coding, and repair results are inherited or prior art. No novelty is claimed for those ingredients. The contribution of this lane is the exact fiber decomposition with the recoverability/forcing separation, the regular-graph/covering non-forcing theorem stated uniformly in fiber language, the block-transfer fiber packaging with cost-vs-geometry boundary, the corrected H3 upper-bound realizer, and the two qualified positive-forcing boundary theorems.

---

## 7. Ledger: what is forced, under which hypotheses

| # | Claim | Status and exact hypotheses | Evidence |
|---|---|---|---|
| 1 | Fiber decomposition: `G` forced on `F=ℜ_b(c₀)` iff `Obs`-recoverable on `F` and constant on `Obs(F)`; forced⇒recoverable; exact observational behavior makes them coincide | Theorem `[H]`; any `(𝔅,ℜ,R,Obs,c)`, budget `c₀` | §1.2; toy `[E]` |
| 2 | If `𝔅=2^ℜ`, every `G` is forced by some behavior; Obs-defined behaviors cannot force non-Obs-recoverable `G` | Proposition `[H]` | §1.3 |
| 3 | Connected `Δ`-regular graphs with uniform initial state have identical rooted views at all depths and identical anonymous rule trajectories | Theorem `[H]`; portless, uniform colouring, symmetric rule; ports/nonuniform colours need extra hypotheses | §2.2; lab depth-3 `[E]`; YK/Boldi–Vigna `[P]` |
| 4 | Any `R`-view-local (duplication-invariant/N-blind) behavior satisfied by one connected `Δ`-regular fabric has all such fabrics in its fiber; any intrinsic functional varying among them is non-forced | Corollary `[H]`; budget admitting two differing carriers; exact-`N` budget uses matched-`N` pairs | §2.2; `C3/C6`, `K4/Q3`, `K_{3,3}/prism`, `Q3/M8` `[E]` |
| 5 | Covering lift preserves rooted views/trajectories fibrewise; `N`, `β₁`, diameter, girth, adjacency spectrum, ball volumes beyond girth scale vary on cover pairs | Lemma/Corollary `[H]`; finite connected cover, `d≥2`; fixed-`N` budget caveat | §2.3; `C6→C3`, `Q3→K4` `[E]` |
| 6 | Hardened rule `h` on `K_{f+2}` blow-ups restores pristine after every adaptive per-epoch `≤f` deletion and decodes at attacked layer | Theorem `[I]` W6-C Thm 3.3 restated `[H]`; template `K_{f+2}` supplied; threshold-2 sufficient, not necessary | §3.2; lab `f=1` `T=3` all `40,476` transitions, `f=2` `309` actions `[E]` |
| 7 | Repair/accumulation task fiber contains blow-ups of path/cycle/torus/binary tree/(expander), with `diam Θ(N)/Θ(√N)/Θ(log N)`, separators `Θ(1)/Θ(√N)/Θ(N)`, bounded vs. unbounded graph-metric doubling | Corollary `[H]` + W6-C/W5 `[I]`; `n=Θ(N)`, supplied template/decoder, max base degree `≤f+2`; expander case conditional | §3.3–3.4; finite `f=1` table `[E]` |
| 8 | Single-anchor volume–coding and fast-readout bounds `|L_a(R)|≥n/b+r_{2^b}`, `M(2R)^δ≥...`, `δ=Ω(log n/loglog n)` at `R=O(log n), Δ,M=O(1)` | `[I]` W6-C; supplied A4 metric `d,M,N,δ`, supplied decoder; `M_N,δ_N` may grow; no topology/low-dimension selection | §4.1 |
| 9 | Same carrier `P6` admits two A4 metrics with `(M,λ_int)=(3,3)` and `(6,6)` while all direct steps have length `≤1` | Proposition `[H]`/`[E]` | §4.2; lab |
| 10 | Resource/cost lower bounds are not geometry forcing; geometry forcing is constancy of an intrinsic functional | Corollary `[H]`/`[D]` | §1.4, §4.3 |
| 11 | Task `b_{S_n}` (exact non-interference/order pattern, no metric words) forces intrinsic Dushnik–Miller order dimension `≥n`; same boundary I/O realized by coordinator of dimension 2 | Theorem `[H]`; faithful distinct designated events, induced `S_n`; `dim_OM` is order dimension, not spatial/metric dimension | §5.1; lab `n=2,3,4` `[E]`; Bergman `[P]` |
| 12 | Global single-anchor gather task with `R=O(log n)` at bounded degree forces intrinsic graph-metric doubling `δ_G=Ω(log n/loglog n)→∞` | Theorem `[H]` (W6-C specialization); static single-layer graph-metric A4, source-separated bits, supplied anchor/decoder; divergence not constancy; trees and expanders both satisfy; grid needs polynomial `R` | §5.2; finite inequality checks `[E]` |
| 13 | No task in the declared local/view/repair classes forces an intrinsic metric/topological geometry value without a global/independence clause | Theorem/corollary for declared classes; **not** a universal classification of all task languages (`[O]`) | §§2–4; §5 boundary |
| 14 | T13-C/R14 rule repeatedly fault-hardened; W6-C exact coding values replaced by gross estimates | **False / superseded** as in W6-C; preserve W6-C corrections and single-burst scope | `[I]` W6-C/W5; §3.4 warnings |
| 15 | W1 H3 Lemma 3.2 explicit `n`-extension upper bound as written | **Correction**: “`b_i` first, then all `a`’s” violates `a_j<b_i`; corrected realizer in §5.1; lower bound unchanged | `[H]`/`[E]` |

---

## 8. Lab, commands, validation

**Files created.**
- `experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/w7b_realization_fibers.py` — deterministic producer (stdlib only).
- `experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/tests/test_w7b_realization_fibers.py` — independent `unittest` checker (does not import producer; rebuilds graphs, covers, views, repair campaigns, doubling constants, order-dimension enumerations).
- `experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/results.json` — exact finite evidence (`67/67` producer checks; `9/9` independent tests).
- `experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/README.md`.
- This note.

**Commands run (exact).**
```bash
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/w7b_realization_fibers.py
python3 -m unittest experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/tests/test_w7b_realization_fibers.py -v
sha256sum experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/results.json
```
Producer output: `wrote .../results.json`, `checks: 67/67`, `repair f=1 transitions: 40476`.
Independent tests: `9` tests, `OK` (deterministic; runtime ~0.07 s).
Determinism: two consecutive producer runs produced identical `results.json` SHA-256 `f7a922a74907e06b235400ebf1105160f12de5275cc14ef47b2a3921ef54a0c7`.

**What the lab does not show.** All graph/poset computations are finite (`n=4` blocks for `f=1`, `n=3` for `f=2`; 12 graphs for ball/doubling checks; `n=2,3,4` for order dimension). Asymptotic diameters/separators/doubling divergence and the general `f` repair theorem are analytic (W6-C/W5 plus §3–5 proofs), not inferred from finite values. `λ_int` is an exact finite integer-radius convention, not the asymptotic doubling dimension. The `K_{f+2}` template and all anchors/decoders/metrics are supplied representation/interface data.

---

## 9. Open problems and residual risks

1. **Task-language classification `[O]`.** We prove non-forcing for view-local behaviors, coverings, and the specific hardened repair/accumulation schema, and show arbitrary predicates trivialize forcing. A general characterization of which task syntax can encode geometry without naming it—beyond the Obs-defined / view-local / global-clause split—is not proved.
2. **No representation-invariant intrinsic metric/topological forcing `[O]`.** The positive metric result (§5.2) forces divergence of a carrier-graph-metric functional, which is presentation-relative under refinement; the positive order result (§5.1) forces Dushnik–Miller order dimension, which is not spatial geometry and requires an explicit independence/order pattern. Whether any task without a global/independence clause forces a refinement-invariant intrinsic geometric functional is open.
3. **Layered intrinsic event metric `[O]`.** W6-C’s general A4 statement is about a supplied metric on events (possibly across epochs). Our intrinsic graph-metric specialization is for the single-layer carrier metric; extending `M=Δ+1` to a layered event metric with bounded density across unbounded epochs is not automatic and is left to the supplied-metric formulation.
4. **H3 erratum audit.** The corrected `S_n` upper-bound realizer is proved and lab-checked for `n=2,3,4`; a global audit of other `dim_OM` claims in W1 H3/W2 T2 that reused the parenthetical construction is recommended (the lower-bound cycle argument and monotonicity lemma are unaffected).
5. **Finite lab scope / missed regimes.** No `f≥3` or large-`N` lab; no random expander asymptotics from finite instances; no coding-optimal achievability under a local rule; no Lean formalization in this lane.
6. **External read depth.** Krebs–Verbitsky and Norris are `[P-A]`/`[R]` this pass (abstract/secondary/YK statement), not full primary proofs; no theorem number from them is used. Bergman, Gupta–Krauthgamer–Lee, YK, Boldi–Vigna were read at the cited sections; not exhaustively.
7. **No physical/quantum-gravity/agency/selection claim.** All statements are about declared mathematical realization classes and finite/analytic resource models.

---

## 10. Manifest

- **Created:** `notes/computation_as_spacetime/wave7/W7-B_realization_fibers_nonforcing.md` (this note).
- **Created:** `experiments/computation_as_spacetime/wave7/W7_B_realization_fibers/w7b_realization_fibers.py`, `tests/test_w7b_realization_fibers.py`, `results.json`, `README.md`.
- **Not modified:** any prior Wave-1–Wave-6 file, `manuscript_causal_fabric.md`, the living manuscript, other Wave-7 lane files.
- **No commit.** No staged files.
- **Residual risks:** finite lab scope; abstract-only access to two external sources; supplied template/metric/decoder assumptions; order-dimension forcing is not spatial/metric geometry; the graph-metric divergence theorem is presentation-relative and uses a global depth clause; the claimed broad non-forcing theorem is exact for view-local/cover and hardened repair classes, not a classification of all possible task languages.
