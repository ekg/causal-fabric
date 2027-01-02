# W10-E — Minimum ACF Bases Beyond Graph-PES: Saturated 2-Truncated Classification, an Infinite Typed Family, and Automatic M-Exactness

*Wave-10 theory + exact-lab note, Computation as Spacetime, lane W10-E. Read `DIRECTION.md` in full, `WAVE10_BRIEF.md`, W8-E `W8-E_minimum_base_classification.md`, W7-E `W7-E_minimum_base.md`, W6-E `W6-E_minimum_base.md`, and W4 T7/R7 in this pass. Only new files under `notes/computation_as_spacetime/wave10/` and `experiments/computation_as_spacetime/wave10/W10_E_minimum_base/` were created; no prior file edited; no commit. Hard timeboxed; every finite search is labelled bounded; all-`k` statements are symbolic proofs, not finite checks.*

**Evidence labels.** **[D]** definition, proof, derivation or counterexample of this note; **[C]** exact finite computation committed in `experiments/computation_as_spacetime/wave10/W10_E_minimum_base/results.json` and checked by `check_results.py` and `test_minimum_base_w10.py`; **[P]** primary source fetched and read this pass (locators in §9); **[W8-E]/[W7-E]/[W6-E]/[W4]** prior internal result read here; **[OPEN]** unresolved. No physical, quantum-gravity, dimensional, selection, agency or novelty claim is made.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What structure must a causal fabric carry for coherent, extended, sustained generative computation, separating observable behaviour, causal realization and mathematical representation? W10-E attacks the W8-E/W9-E open minimum-base frontier beyond the graph-PES dictionary: classify least-cardinality anchored configuration-fibration (ACF) bases for finite carriers strictly larger than graph PESs, construct explicit infinite families, and clarify what M-exactness / strong properness / history-surjectivity / observer record invariance actually separate in those carriers.
2. **Alternatives and assumptions held open.** Carriers: general finite labelled PES after Baldan–Raffaetà Def. 1–2 p. 4; the W8-E graph PES `G(Γ)`; and the new **saturated 2-truncated** PESs (all configurations size ≤ 2, every event in a singleton configuration) = triangle-free graphs with each edge carrying a local order antichain / `u<v` / `v<u`. Prime conflict fabrics, asymmetric/flow carriers and non-saturated 2-truncated carriers (W6-E W1) are kept as distinct regimes. Lifting classes: weak set-only ACF, poset ACF, weak/multiset/strong proper, history-surjective, M-exact (W8-E definitions), labelled and unlabelled. Observer architectures: event-local support, event-local multiset, global configuration count, global conflict/graph structure. No global clock, foliation, metric, dimension, lattice, supplied observer frame or physical substrate is installed.
3. **What counts as advance, boundary or failure.** Advance: an exact ACF↔type-preserving-covering classification for saturated 2-truncated PESs (strictly extending W8-E's graph-PES dictionary to nontrivial local orders / ordered 2-event carriers); proof that M-exactness and strong properness/history-surjectivity are **automatic** on that carrier (contrasting sharply with general PES and with non-saturated 2-truncated W1); an explicit unbounded non-graph family with non-unique least-cardinality proper-prime bases; exact divisibility/gcd bounds; and the W1 saturation boundary. Boundary: graph-covering/coloured-covering phenomenon is prior art; flow/disjunctive 3-configuration carriers remain outside this classification; unsaturated 2-truncated carriers admit M-exact failure; bounded checks do not become all-parameter claims. Failure: presenting the typed covering as a new covering notion; conflating saturated 2-truncated PESs with prime conflict fabrics; claiming general finite-PES or flow uniqueness; treating finite `k≤2` checks as an all-`k` theorem; presenting the W8-E family alone as new.
4. **Avoiding proxy progress.** Lab counts, orbit lists and test counts support the exact finite statements only. The load is carried by the classification theorem, the automatic-M-exactness theorem and its sharp W1 boundary, the all-`k` typed infinite family with gcd proof and non-isomorphism, and the explicit separation from graph-covering prior art.
5. **Unresolved and possible redirection.** General finite-PES least-cardinality uniqueness/minimality; flow/asymmetric carriers with disjunctive causes and 3-event configurations (e.g. `P_hub→B_hub`, where the least base is unique at size 4); infinite non-graph families with non-constant configuration size or unsaturated events; exact count of maximal-fibre typed quotients in the family; resource-bounded observer recovery. These redirect from "does a general minimum-base theorem hold?" to carrier- and architecture-indexed classification.

---

## 1. Definitions carried forward and the saturated 2-truncated carrier

Inherited from W6-E D1–D5 and W8-E §1:

- **PES** `S=(E,Conf(S),λ)`: coherent, prefix-closed family of finite labelled posets, `E=⋃Conf(S)`. `C[x]={y∈C:y=x or y≤_C x}`; `Hist_S(x)={C[x]:C∈Conf(S),x∈C}`.
- **ACF** `p:P→B`: surjective event map satisfying A1 label-preserving strong configuration morphism, A2 order well-definedness, A3 base coverage, A4 anchored unique extension lifting (UEL) from every nonempty source configuration. **Weak ACF** forgets local orders/A2.
- **Weak proper** (history-profile proper), **strong proper** (rooted history-system isomorphism), **history-surjective**, **multiset proper** and **history-multiset-exact (M-exact)** as in W8-E §1: M-exact means `μ_P(x)=μ_B(p(x))` for every event `x`, where `μ_S(x)` is the multiset of labelled rooted poset isomorphism classes of the distinct principal histories `Hist_S(x)`.
- **Prime conflict fabric** `(E,<,#)` with hereditary symmetric conflict; configurations are conflict-free downsets. **Graph PES `G(Γ)`** for finite simple `Γ`: configurations `∅`, singletons, edges as two-event antichains (valid iff `Γ` triangle-free).

**[D] New carrier notions.**

- A **2-truncated PES** has every configuration of cardinality at most `2`. It is **saturated** if every event occurs in a singleton configuration. (W6-E W1 is 2-truncated but not saturated: its top event `y` occurs only in `{x1<y}`, `{x2<y}`.)
- A 2-truncated PES is **order-unambiguous** if at most one local order occurs on each 2-event set. Every ACF source and target is necessarily order-unambiguous: two configurations `C,C'` with the same event set and different local orders would satisfy `p(C)=p(C')` as sets but induce different base orders, violating A2 (and also A1 images). So only order-unambiguous 2-truncated PESs can occur in the ACF theory.
- A **typed graph** on vertices `V` is a finite simple graph `Γ=(V,E)` with a type `t_e∈{⊥, (u,v), (v,u)}` on each edge `e={u,v}`: `⊥` means the 2-configuration is the antichain; `(u,v)` means `u<v`; `(v,u)` means `v<u`. The W8-E **graph PES** over `Γ` is the special case where every edge has type `⊥`.
- For an event `u`, a neighbor `v` has **relation type** `out` if `u<v`, `in` if `v<u`, `perp` if `u⊥v`; `N_r(u)` is the set of `r`-neighbors.
- A **type-preserving covering** `p:Γ→Δ` is a surjective vertex map such that for each source edge `{u,v}` with type `t`, `{p(u),p(v)}` is an edge of `Δ` of the induced type `p(t)`, and for every `u` and every `r∈{out,in,perp}` the map `v↦p(v)` is a bijection `N_r(u)→N_r(p(u))`. It is the symmetric edge-coloured graph covering of Boldi–Vigna p. 5 (colours `{out,in,perp}` with involution `out↔in`, `perp` fixed), with all singletons also required.

**[D] Saturated 2-truncated PES = typed graph.** If `S` is saturated 2-truncated and order-unambiguous, its configurations are exactly `∅`, all singletons `{x}`, and the 2-element posets on the edges of `Γ(S)=(E,{ {x,y} : some 2-configuration has event set {x,y} })`, each with its unique local order. Conversely any finite typed graph with triangle-free underlying graph yields such a PES. Coherence is equivalent to triangle-freeness: three pairwise-compatible singleton configurations would require every pair to be an edge and an upper bound configuration containing all three, impossible when all configurations have size ≤2; conversely, if `Γ` is triangle-free, every pairwise-compatible family is either all singletons of size ≤2 (upper bound `∅`, singleton, or edge) or contains a 2-configuration, which is compatible only with its own prefixes and is an upper bound. (This is the direct typed extension of W8-E Lemma 5.)

---

## 2. Classification theorem: ACFs on saturated 2-truncated PESs are type-preserving coverings

> **Theorem 1 (typed covering dictionary) [D, C].** Let `S` and `T` be finite saturated 2-truncated order-unambiguous PESs with typed graphs `Γ=(V_S,E_S,t_S)` and `Δ=(V_T,E_T,t_T)`, and let `p:V_S→V_T` be a surjective event map (label-preserving if labels are present). Then `p:S→T` is a poset ACF (A1–A4) iff `Δ` is triangle-free and `p` is a type-preserving covering `Γ→Δ`. Equivalently, every ACF base of `S` is the typed graph `Δ` of a type-preserving connected componentwise covering quotient; in particular every such base is again a saturated 2-truncated PES.

**Proof.** `(⇒)` A1 sends singleton configurations to singleton configurations and 2-event configurations to 2-event configurations with the same induced local order, so `p` maps edges of `Γ` to edges of `Δ` preserving the type; `Δ` is coherent hence triangle-free by Lemma 1.1. For `u∈V_S`, a base edge incident to `p(u)` with relation type `r` corresponds to a one-event base extension `D={p(u),a}` of the singleton configuration `{u}` whose restricted local order matches `{u}`. A4 gives a unique `e∉{u}` with `p(e)=a` and `{u,e}` a source configuration mapping to `D`; A1 gives `e∈N_r(u)`. Conversely any `e∈N_r(u)` maps into `N_r(p(u))` by A1. Hence `N_r(u)→N_r(p(u))` is a bijection for every `u` and every `r`.
`(⇐)` Assume `Δ` triangle-free and `p` a type-preserving covering. A1: singleton source configurations map to singletons; each source edge maps injectively to a target edge with the same induced local order (local bijection gives `p(u)≠p(v)` for an edge). A2: each source 2-event set has one local order and each target edge has one local order, so the induced base order is unambiguous. A3: vertices are covered by surjectivity; each target edge `{a,b}` of type `r` is covered by picking any lift `u` over `a` and the unique `r`-neighbor `e` over `b`. A4: for a nonempty source configuration `C`, the only possible base one-event extensions have size 2 when `C` is a singleton, and are exactly the unique local lifts supplied by the covering; when `C` is a 2-event configuration, a base one-event extension would have size 3, impossible because `Δ` has no triangle and all configurations have size ≤2. `□`

> **Corollary 1.2 (fibre, degree and divisibility constraints) [D, C].** Let `p:S→T` be an ACF between saturated 2-truncated PESs with `Γ` connected. Then:
> 1. all event fibres of `p` have the same cardinality `f=|V_S|/|V_T|`; along every edge of `Γ`, local bijections induce bijections between the fibres;
> 2. for every `u`, the rich degree profile `(deg_out(u),deg_in(u),deg_perp(u))` equals that of `p(u)`; hence each fibre lies in one profile class, so `f` divides the multiplicity of every profile in `Γ`;
> 3. for each relation type `r`, `|E_r(Γ)|=f·|E_r(Δ)|`, so `f` divides every type-edge count as well as `|V_S|`;
> 4. the least-cardinality ACF base size of `S` is `|V_S|/f_max`, where `f_max` is the maximum fibre size of a type-preserving connected covering quotient of `Γ` (existence: `1` is realized by the identity); the least base is unique up to PES isomorphism iff the maximal-fibre quotient typed PES is unique up to isomorphism.
> 5. In this carrier the configuration-fibre cardinality over nonempty base configurations (W6-E Theorem 1) equals `f`: each base singleton has `f` singleton lifts, and each base edge has `f` source edge lifts (one from each of the `f` lifts of one endpoint). This equality fails for unsaturated 2-truncated carriers (W6-E W1 has configuration-fibre 2 but event fibres `2,1`).

**Proof.** (1) Type-preserving local bijections at a vertex `u` give bijections `N_r(u)→N_r(p(u))`; an edge `uv` of base type gives a well-defined bijection from the fibre over `p(u)` to the fibre over `p(v)` by sending `u'` to the unique lift of `v` adjacent to `u'` with the appropriate relation type; local bijectivity at `v'` inverts it. Connectedness propagates constant fibre size. (2)–(3) are counting via the local bijections; (4) follows from (1) and the dictionary; (5) is the direct count. `□`

**Reading.** Theorem 1 is the exact extension of W8-E Theorem 6 from graph PESs (all edge types `⊥`) to saturated 2-truncated PESs with causal/asymmetric-like 2-configurations (`u<v`, `v<u`) and antichain edges. The W8-E graph-PES case is recovered by restricting every type to `⊥`. It is not a classification of general PESs: configurations of size ≥3, disjunctive causes/flow structures, and unsaturated 2-truncated carriers are outside it (§5).

---

## 3. Automatic M-exactness on saturated 2-truncated PESs and the saturation boundary

> **Theorem 2 (automatic M-exactness / strongest properness) [D, C].** Let `p:S→T` be any ACF between finite saturated 2-truncated order-unambiguous PESs. Then `p` is labelled and unlabelled **M-exact**, hence also strong proper, multiset proper, labelled/unlabelled weak proper and history-surjective.

**Proof.** Fix an event `x` of `S`. Since every configuration has size ≤2 and `{x}` is a configuration, the configurations containing `x` are `{x}`, each incoming chain `{y<x}`, and each outgoing/antichain edge `{x<z}` or `{x⊥z}`. For an outgoing or antichain edge the principal history `C[x]` is the singleton `{x}`; for a singleton configuration it is also `{x}`; for an incoming chain `{y<x}` it is the two-element chain `{y<x}` with root `x`. Thus as a multiset of labelled rooted history isomorphism classes,
`μ_S(x) = 1·[singleton type λ(x)] + Σ_{y∈N_in(x)} [chain type λ(y)<λ(x)]`.
By Theorem 1, `p` maps `N_in(x)` bijectively onto `N_in(p(x))` and preserves labels; the same formula holds for `μ_T(p(x))`. Hence the multisets are equal. Forgetting labels preserves the equality. M-exact implies strong proper/multiset proper (all lifts of a base event have the same multiset `μ_T(b)`) and support equality gives history-surjective and weak proper (W8-E Theorem 2). `□`

**Corollaries and observer consequences.**
1. In the saturated 2-truncated carrier, every ACF is M-exact; the strict hierarchy separations of W8-E (`P_sep`, `P_split`, `P_double`) require either configuration size ≥3 or unsaturated events.
2. Event-local support and event-local multiset architectures are both invariant across every ACF of this carrier; an event-local observer cannot distinguish a nontrivial cover from its base or distinguish two sheets. On a connected nontrivial cover, configuration counts satisfy `|Conf_S|-1=f(|Conf_T|-1)` by Corollary 1.2(5), so a global configuration counter distinguishes cover from base but not necessarily two non-isomorphic bases with equal sizes/type counts (§4).
3. **Sharpness of saturation.** The W6-E W1 ACF `P_chain3→B_chain2` is 2-truncated but **not saturated**: event `y` appears only as the top of `{x1<y}`, `{x2<y}`, with no singleton configuration `{y}`. Exact lab flags: ACF true, source saturated false, within-fibre strong proper true, labelled weak proper true, **history-surjective labelled true**, but **M-exact false**: `μ_P(y)` has two copies of the chain history `{x_i<y}` while `μ_B(b)` has one chain history `{a<b}` (no singleton history at `b` either because `{b}` is not a base configuration). Thus saturation is the precise hypothesis used in Theorem 2; dropping it allows M-exact failure even in 2-truncated PESs with constant configuration-fibre cardinality. Conversely W8-E `P_double` and collapsed `P_split` show strong proper + history-surjective without M-exactness at configuration size 3.

---

## 4. Infinite non-graph family: typed `W_prime` with non-unique least-cardinality bases

Recall the W7-E/W8-E 16-event graph `W_prime` on events `0..15` with 18 edges
`(0,2),(0,12),(1,3),(1,13),(2,4),(3,5),(4,6),(4,15),(5,7),(5,14),(6,8),(7,9),(8,10),(9,11),(10,14),(11,15),(12,14),(13,15)`, triangle-free and bipartite, with two fixed-point-free involutions `τ1,τ2` (W7-E §4.1) whose 8-vertex quotients `B1,B2` are connected triangle-free with 9 edges and bridge counts `0` and `1` respectively. `B1` is bridgeless; `B2` has one bridge.

**Deck-group edge orbits [C].** The group generated by `τ1,τ2` has order `4` (a Klein four group). On the 18 undirected edges it has five orbits [C]:
- orbit 0 (size 4), directed representative `(0,2)`: `[(0,2),(1,3),(8,10),(9,11)]`;
- orbit 1 (size 4), representative `(0,12)`: `[(0,12),(1,13),(8,6),(9,7)]`;
- orbit 2 (size 4), representative `(2,4)`: `[(2,4),(3,5),(10,14),(11,15)]`;
- orbit 3 (size 4), representative `(4,6)`: `[(4,6),(5,7),(14,12),(15,13)]`;
- orbit 4 (size 2), representative `{4,15}`: `{(4,15),(5,14)}`, **reversing** (some deck element maps `(4,15)` to `(15,4)`).

The four size-4 directed orbits have no orientation reversal under the deck group; orbit 4 reverses orientation and therefore must be typed antichain if both quotient maps are to preserve local orders.

**Typed subdivision family [D].** For `m∈{0,1,2,3,4}` and `k≥0`:
1. On `W_prime`, give the directed edges of the first `m` orbits (in the order above) the chain local order `a<b` for their directed pair `(a,b)`; give all other edges, including orbit 4, type `⊥`. Call this typed graph `W_m` (for `m=0` it is the all-antichain graph PES).
2. Subdivide every edge into a path of length `L=2^k`: a chain edge `a→b` becomes the directed chain path `a=v_0→v_1→…→v_L=b` with every segment typed `v_i<v_{i+1}`; an antichain edge becomes a path with every segment typed `⊥`. All internal vertices are new, so `P_{k,m}` is a saturated 2-truncated PES with `|V|=18·2^k-2`, `|E|=18·2^k`.
3. Extend the quotient maps `p1,p2` from `W_prime` to `p_{1,k,m}:P_{k,m}→Q_{1,k,m}` and `p_{2,k,m}:P_{k,m}→Q_{2,k,m}` by mapping the `t`-th internal vertex on each path to the `t`-th internal vertex on its base path, reversing path parameter if the base endpoint is traversed in the opposite orientation (possible and type-preserving because every path segment of a path has the same type and chain paths are oriented from the chain source to target).

> **Theorem 3 (infinite typed non-uniqueness family) [D, C for k=0..2, m=0..4].** For every `k≥0` and every `m∈{0,1,2,3,4}`:
> 1. `P_{k,m}`, `Q_{1,k,m}`, `Q_{2,k,m}` are finite connected triangle-free saturated 2-truncated PESs. For `m≥1` they have nontrivial chain configurations and are neither graph PESs nor prime conflict fabrics.
> 2. `|V(P_{k,m})|=18·2^k-2`, `|E(P_{k,m})|=18·2^k`; `|V(Q_{i,k,m})|=9·2^k-1`, `|E(Q_{i,k,m})|=9·2^k`.
> 3. The chain/antichain edge counts are
> `|E_chain(P_{k,m})|=4m·2^k`, `|E_⊥(P_{k,m})|=(18-4m)·2^k`,
> `|E_chain(Q_{i,k,m})|=2m·2^k`, `|E_⊥(Q_{i,k,m})|=(9-2m)·2^k`.
> 4. Both maps `p_{i,k,m}` are type-preserving 2-fold coverings, hence ACFs by Theorem 1; by Theorem 2 they are labelled/unlabelled M-exact, strong proper, history-surjective and weak proper.
> 5. The least cardinality of an ACF base of `P_{k,m}` is `9·2^k-1`. Indeed any ACF base fibre size `f` divides `|V(P_{k,m})|=2(9·2^k-1)`, `|E_chain|=4m·2^k` and `|E_⊥|=(18-4m)·2^k`; their gcd is exactly `2`, so `f∈{1,2}`. The two maps attain `f=2`, and `f=1` is the identity base of size `18·2^k-2`.
> 6. `Q_{1,k,m}` and `Q_{2,k,m}` are non-isomorphic for every `k,m`: `Q_{1,k,m}` has 0 bridges (subdivision of a bridgeless graph remains bridgeless), while `Q_{2,k,m}` has exactly `2^k` bridges (the unique bridge of `B2` subdivides into a path of `2^k` bridges). Hence `P_{k,m}` has at least two non-isomorphic least-cardinality ACF bases of size `9·2^k-1`, for unbounded sizes.
> 7. Every 2-fold covering quotient of `P_{k,m}` is proper-prime: its vertex count and type-edge counts are `(9·2^k-1, 2m·2^k, (9-2m)·2^k)`, whose gcd is `1` for all `k≥0, m∈{0..4}`; hence it has no nontrivial covering quotient. (For `m=0`, `gcd(9·2^k-1, 0, 9·2^k)=1`; for `m=1,2,4` the chain/antichain counts give no odd common factor; for `m=3` the only odd common factor 3 of `2m·2^k` and `(9-2m)·2^k` is coprime to `9·2^k-1≡-1 mod 3`; the power of 2 is excluded by `|V_Q|` being odd for `k≥1` and by `|V_Q|=8` with `9-2m` odd at `k=0`.)
> 8. The join of the two 2-fold partitions is never a covering/ACF congruence. If it were a covering congruence on connected `P_{k,m}`, its constant fibre size would be the common block size; the original vertices `0..15` form four blocks of size 4 under the join of the two `V_4`-quotients, whereas any covering fibre size must divide the gcd `2` (item 5), a contradiction. (For `k=0` the join blocks are all size 4 and additionally contain 2 source edges inside blocks; for `k≥1` the join block-size histogram is `{4:…, 2:1}` in the lab.) Hence no lattice of ACF congruences exists on this family.
> 9. Configuration counts are `|Conf(P_{k,m})|=36·2^k-1` and `|Conf(Q_{i,k,m})|=18·2^k`; both bases have the same vertex/edge/type/profile counts and configuration count. Their bridge counts `0` vs `2^k` distinguish them globally, while all event-local records and the global configuration count cannot.

**Proof.** (1) Underlying graphs are subdivisions of triangle-free `W_prime`, hence triangle-free and connected; all singletons are configurations by construction. For `m≥1`, a chain configuration `{a<b}` exists together with singleton `{b}`. If the PES were a prime conflict fabric, the global causal order would have to contain `a<b` (local order is the restriction of the global order), and then causal closure would require `a` in every configuration containing `b`, contradicting the singleton `{b}`. So it is not a prime conflict fabric. (2)–(3) immediate from `|V(W_prime)|=16, |E|=18`, `|V(B_i)|=8, |E|=9`, and each subdivision multiplies edges by `2^k` and adds `|E|(2^k-1)` internal vertices; each chain edge count is preserved through subdivision and halved by the 2-fold quotient. (4) type preservation was verified by construction and checked exactly for the lab range; theorem 1 applies. (5) gcd: `gcd(2(9·2^k-1), 4m·2^k, (18-4m)·2^k)`. The 2-adic part is `2` (first term has exactly one factor 2; the last has `2^k(9-2m)` with `9-2m` odd, and the middle has `2^{k+2}m`). The odd part divides `gcd(m,9-2m)` and hence `gcd(m,9)` (since any common divisor of `m` and `9-2m` divides 9), so it is in `{1,3}`. For `m=3` it is 3, but `9·2^k-1≡-1 mod 3`, so 3 does not divide the first term; for all other `m≤4` the odd part is 1 (for `m=0`, the middle count is 0 and `gcd(9·2^k-1,9·2^k)=1`). Thus gcd is 2. (6) bridge counts are isomorphism invariants of the underlying graph of a typed PES; subdivision of a bridgeless graph is bridgeless, and a single bridge becomes a chain of `2^k` bridges. (7) gcd for the base counts as in the statement: the 2-adic part is 1 (`|V_Q|=9·2^k-1` is odd for `k≥1`; for `k=0`, `|V_Q|=8` but `9-2m` is odd so any common divisor is odd and divides 8, hence 1); the odd part divides `gcd(2m·2^k,(9-2m)·2^k)=gcd(2m,9-2m)` up to powers of 2, i.e. divides `gcd(m,9)`; the only nontrivial case `m=3` gives factor 3, excluded by `9·2^k-1≡-1 mod 3`; for `m=0` `9·2^k-1` is coprime to `9·2^k`. So gcd 1. (8) the four blocks of size 4 on the original 16 vertices are exactly the `V_4`-orbits of vertices; original vertices map to original base vertices under both quotient maps, so they remain in join blocks of size 4. A covering of connected `P_{k,m}` requires all fibres equal to one `f` dividing 2; no join block can have size 4. (9) configurations are `∅`, all vertices, all edges; counts as stated; bases have equal profiles because each is a 2-fold quotient preserving type and degree profiles (Corollary 1.2(2)), so all type/profile counts agree. `□`

**Reading vs W8-E.** `m=0` is the W8-E Theorem 7 graph-PES family (untyped), recovered as the all-antichain special case; the new content is the `m≥1` ordered/asymmetric 2-event carriers and the automatic M-exactness theorem. The family shows the non-uniqueness/cover pathology is not an artefact of graph PESs or antichain-only simultaneous events: it persists with genuine causal local orders and with every event local history / M-exact record invariant. The lab proves at least two non-isomorphic least bases; it does **not** claim exactly two maximal-fibre quotients exist. All 2-fold quotients, whatever their number, are proper-prime by item 7.

---

## 5. General finite PES, flow/asymmetric boundaries and bounded checks

### 5.1 General bounds for arbitrary finite PES [D]

> **Proposition 4 (history-class lower bound) [D].** Let `p:P→B` be a finite ACF.
> 1. If `p` is strong proper (in particular M-exact), then distinct events of `P` with different history-multiset classes `μ_P(x)` cannot lie in the same fibre; hence `|E_B| ≥ h(P) := |{μ_P(x):x∈E_P}|`.
> 2. If `p` is M-exact, then `μ_B(p(x))=μ_P(x)` for every lift `x`, so every base event carries the history multiset of each of its lifts; the bound `|E_B| ≥ h(P)` still holds, but equality need not hold (e.g. a graph PES with constant labels has `h(P)=1` while every base event has the same singleton history type).

**Proof.** (1) Strong proper requires all lifts in a fibre to have isomorphic rooted history systems, hence equal multisets `μ_P`; different classes cannot share a fibre. Surjectivity gives at least one base event per used fibre. (2) Immediate from M-exact definition and surjectivity. `□`

W6-E Theorem 1 (configuration-fibre invariance) and M-exactness remain the only general finite-PES structural constraints proved so far; no general finite-PES least-cardinality uniqueness or classification is obtained here. In particular, the W8-E witnesses `P_sep`, `P_split`, `P_double` retain their strict hierarchy separations at configuration size 3, while Theorem 2 collapses the hierarchy to automatic equality on saturated 2-truncated PESs and W1 separates saturation.

### 5.2 Flow/asymmetric carriers beyond 2-truncation

- The W4/R7 proper conflict cover `P_hub→B_hub` has 3-event configurations with a disjunctive consequence `e` (causes `b` or `c`), is a proper ACF, and has a **unique** least proper base `B_hub` of size 4 (W6-E Theorem 3; R7 §2.6). It is outside the saturated 2-truncated classification: configuration size 3, derived conflict non-hereditary, and the covering maps route lifts across sheets via disjunctive reconvergence rather than local graph coverings.
- W8-E Theorem 8 already showed conflict lifting trivializes on conflict-rich fabrics and that non-injective ACFs cannot be strong conflict fibrations. The W8-E graph-PES infinite family is a prime conflict fabric (the most rigid conflict carrier), so non-uniqueness does not require non-hereditary or disjunctive causes; our typed family adds ordered 2-event local orders. Neither result settles flow/asymmetric carriers with 3-event/disjunctive configurations.
- **Open [OPEN]:** whether flow event structures, asymmetric event structures with 3-event configurations, or general unsaturated 2-truncated carriers admit (i) a unique least-cardinality proper ACF base in general, or (ii) an infinite family of non-unique least bases. The W7-E/W8-E record and Theorems 1–3 here show any general uniqueness theorem must exclude saturated 2-truncated carriers with the gcd-2 family (and graph PESs with W8-E family), while any general non-uniqueness theorem must account for rooted prime sources (W8-E Theorem 3), M-exact rooted sources (W8-E Theorem 4), and `P_hub→B_hub` unique minimum in the finite flow example.

### 5.3 Bounded exact checks (not all-parameter claims)

- `typed_dictionary_bounded` [C]: exhaustive over all typed triangle-free graphs for `n=2,3` and all `n=4` triangle-free graphs with at most 4 edges, all set partitions, comparing generic poset ACF (A1–A4) against the type-preserving covering criterion: **12,628 instances, 0 mismatches**. This is a bounded confirmation of Theorem 1, not a proof.
- `typed_dictionary_arithmetic` [check script]: typed graph counts `3^{|E|}`, partition counts `B_2,B_3,B_4 = 2,5,15`, total `8+185+12435 = 12628`.
- W8-E census [W8-E, bounded]: all labelled connected triangle-free untyped graphs on `n≤6` have no nontrivial valid covering quotient. Since a typed covering quotient forgets to an untyped graph covering quotient, this bounded census also rules out nontrivial typed covers of size≤6 (no new search needed; symbolic reduction via Theorem 1).
- Family lab [C]: `m=0..4`, `k=0..2` (15 rows), generic ACF checks and all hierarchy flags for `k≤2`, counts, type counts, gcd=2, base gcd=1, covers, bridge non-isomorphism, join invalidity, saturated/valid PES checks; W1 flags. Producer ~5.8 s; independent checker 0.07 s; 7 tests ~1.0 s; results deterministic (`PYTHONHASHSEED=1`/`2` byte-identical; SHA-256 `be2542d30d4f89881f94be9a5d64cdff4fe57e32b1e8b1f27856538bb46e92a8`, 54,984 bytes).

---

## 6. Separation from graph-covering prior art

- **Coloured graph coverings are prior art.** Boldi–Vigna's revised PDF defines coloured graphs with a colouring `γ:A_G→C` and, for symmetric graphs, an involution on `C`; morphisms must commute with colouring (p. 5). A graph fibration is unique arc lifting (Def. 2.1 p. 6); a covering projection is a fibration and opfibration (Def. 2.2 p. 7); connected-base coverings have constant fibre size (Prop. 2.2 p. 8). Our type-preserving covering is exactly a symmetric edge-coloured covering in this sense with colours `{out,in,perp}` (involution `out↔in`), restricted to loopless separated undirected graphs. No novelty is claimed for the covering notion, constant-fibre property, or coloured-covering terminology (a web search also returned standard "colour-preserving locally bijective homomorphism" usage; only B–V primary was used for definitions).
- **Minimum fibration bases are unique; minimal symmetric covering bases are not.** B–V Theorem 4.3 p. 18 says all minimal fibrations of a graph have isomorphic codomain (the minimum base). The text immediately states this does **not** extend to (symmetric) coverings (p. 18), gives Figure 5 p. 19 ("Two nonisomorphic prime coverings with the same universal covering") and the p. 20 explanation: the two graphs are covering-prime (prime number of nodes, not regular, Prop. 2.2 p. 8), non-isomorphic (removing a node disconnects one but not the other), and share a common finite symmetric cover by Leighton's theorem (reference [22] p. 4/p. 20), so their minimal symmetric covering bases are not isomorphic. W8-E Theorem 6/7 is the event-structure/graph-PES translation; W10-E Theorems 1/3 extend it to saturated 2-truncated typed event structures with M-exact automaticity. No novelty is claimed for Leighton's theorem, B–V's fibration/covering distinction, Figure 5, or graph-covering non-uniqueness.
- **Foldings are a different quotient notion.** Baldan–Raffaetà's general carrier is coherent families of finite labelled posets (Def. 1–2 p. 4), histories Def. 3 p. 5, prime ES Def. 6–7 p. 6, asymmetric ES Def. 8 p. 7, flow ES Def. 10–11 pp. 8–9, strong morphism Def. 13 p. 10 and folding Def. 15 p. 10 (hhp-bisimulation / existential lifting). Proposition 23 p. 12 gives a complete lattice of folding equivalences / unique minimal quotient for poset event structures; §4.2 pp. 15–16 and Figure 6 p. 16 show asymmetric structures have two minimal foldings with no join, and the same for flow structures (Fig. 5 p. 9, Fig. 6 p. 16); the text notes uniqueness could possibly be recovered by strengthening foldings to "preserve and reflect histories" (pp. 15–16). Our ACF is a **unique extension lifting** strengthening (W6-E D2) and the recognition of W1 (`Multiset exact` failure without saturation) and Theorems 2–3 are internal event-structure results; no theorem is transferred from foldings, and the asymmetry/flow non-uniqueness there does not automatically imply non-uniqueness for ACF bases (e.g. `P_hub→B_hub` has unique least proper base despite flow-like disjunctive causes).

---

## 7. What is established, what is not, and next redirection

**Established [D]/[C].**
1. Exact dictionary: saturated 2-truncated order-unambiguous PES ACFs ↔ type-preserving coverings of triangle-free typed graphs (Theorem 1), with fibre/degree/type-edge divisibility and least-base criterion (Corollary 1.2).
2. Automatic labelled/unlabelled M-exactness, strong properness and history-surjectivity for **every** ACF of this carrier (Theorem 2); sharp failure at non-saturated W1 and at size-3 W8-E witnesses.
3. Explicit infinite non-graph typed family `P_{k,m}→Q_{1,k,m},Q_{2,k,m}` for all `k≥0, 0≤m≤4`: least base size `9·2^k-1`, at least two non-isomorphic proper-prime least bases, bridge invariant, join-invalidity, exact counts, automatic M-exactness; recovers W8-E family at `m=0` (Theorem 3).
4. General strong-proper/M-exact history-class lower bound (Prop. 4); bounded dictionary (12,628 instances, 0 mismatches); exact W1 saturation boundary.

**Not established / limits.**
- No general finite-PES least-cardinality uniqueness or classification; no flow/asymmetric 3-event or disjunctive infinite family; no claim that the family has exactly two maximal-fibre quotients (lab only proves ≥2); no resource-bounded observer recovery theorem (only record-invariance and global-count/graph-invariant separations).
- Bounded checks: dictionary restricted to `n≤4` with ≤4 edges for `n=4`; family lab `k=0..2, m=0..4`; all-`k` statements are symbolic proofs, not finite verification. No claim from finite checks to all parameters.
- The typed family uses constant labels; labelled richness of least bases beyond constant labels is not tested.
- W1 and prior W4/R7 witnesses are read from prior labs; W1 flags were recomputed here [C].
- Primary sources: B–V revised PDF and Baldan–Raffaetà arXiv v1 were fetched and read this pass; page numbers are those of the fetched PDFs and may differ from journal/FSTTCS pagination. Leighton's theorem is used only as cited by B–V p. 20 (not independently fetched).

**What would count as failure / next redirection.** A general minimum-base theorem must now account for (i) W8-E graph-PES and W10-E typed gcd-2 families on the rigid/saturated side, (ii) W8-E rooted prime/M-exact rigidity and W4/R7 `P_hub` unique least base on the disjunctive side, and (iii) W1 M-exact failure when saturation is dropped. The next sharp question is whether a finite **unsaturated or 3-configuration** carrier (flow/disjunctive cause) admits two non-isomorphic least ACF bases; either an explicit finite/infinite witness or an exact impossibility class theorem would redirect this frontier.

---

## 8. Files and commands

Created (only these; no prior file modified; no commit):

- `notes/computation_as_spacetime/wave10/W10-E_minimum_base_general.md` (this note)
- `experiments/computation_as_spacetime/wave10/W10_E_minimum_base/minimum_base_w10.py`
- `experiments/computation_as_spacetime/wave10/W10_E_minimum_base/check_results.py`
- `experiments/computation_as_spacetime/wave10/W10_E_minimum_base/test_minimum_base_w10.py`
- `experiments/computation_as_spacetime/wave10/W10_E_minimum_base/results.json`
- `experiments/computation_as_spacetime/wave10/W10_E_minimum_base/README.md`

Run from the lab directory (stdlib only, deterministic, timeouts):

```bash
timeout 180 python3 minimum_base_w10.py          # writes results.json (~5.8 s)
timeout 120 python3 check_results.py             # independent checker: ALL W10-E CHECKS PASSED
timeout 120 python3 -m unittest -v test_minimum_base_w10.py   # 7 tests OK (~1.0 s)
```

Observed: two producer runs under `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2` produced byte-identical `results.json`; SHA-256 `be2542d30d4f89881f94be9a5d64cdff4fe57e32b1e8b1f27856538bb46e92a8`, 54,984 bytes. `check_results.py` does not import the producer. No staged files.

---

## 9. Primary sources

**[P1] P. Boldi and S. Vigna, "Fibrations of Graphs", *Discrete Mathematics* 243 (2002) 21–66; revised PDF dated 24 December 2026, 42 pp., `https://vigna.di.unimi.it/ftp/papers/FibrationsOfGraphs.pdf`.** Fetched and read this pass: p. 5 coloured graph definition (`γ:A_G→C`, involution on `C` for symmetric graphs, morphisms commute with colouring) and separated graphs; p. 6 Def. 2.1 (fibration: unique arc lifting), Theorem 2.1 (local in-isomorphism), p. 7 Def. 2.2 (opfibration; covering projection = fibration + opfibration), p. 8 Prop. 2.2 (connected base covering has constant fibre cardinality), Def. 2.3 (symmetric covering); p. 18 Theorem 4.3 (minimal fibrations have isomorphic codomain, the minimum base) and text "Theorem 4.3 does not extend to (symmetric) coverings"; p. 19 Figure 5 caption "Two nonisomorphic prime coverings with the same universal covering"; p. 20 explanation (covering-prime via prime number of nodes and non-regularity, non-isomorphic via node removal, common finite symmetric cover by Leighton [22]), reference [22] = F. T. Leighton, "Finite common coverings of graphs", *J. Combin. Theory Ser. B* 33 (1982) 231–238 (cited by B–V p. 4/p. 20; Leighton's paper itself not fetched). Pagination is the revised PDF.

**[P2] P. Baldan and A. Raffaetà, "Minimisation of Event Structures", arXiv:1907.07042v1 (16 July 2019), 33 pp.; FSTTCS 2019, LIPIcs 150, 30:1–30:15, DOI 10.4230/LIPIcs.FSTTCS.2019.30; PDF `https://arxiv.org/pdf/1907.07042`.** Fetched and read this pass: abstract (unique minimal quotient for the general class; prime event structures always admit a unique minimal quotient, "while this is not the case for various other event structure models"); Def. 1 p. 4 (family of posets, prefix order, compatible, coherent, prefix-closed); Def. 2 p. 4 (poset event structure); Def. 3 p. 5 (history `C[x]`, `Hist(x)`); Def. 6–7 p. 6 (prime event structure; configurations); Def. 8 p. 7 (asymmetric event structure, conditions 1–4); Def. 10 p. 8 (flow event structure, non-hereditary conflict, disjunctive causes); Def. 11 p. 9 (flow configuration conditions); Def. 13 p. 10 (strong morphism); Def. 15 p. 10 (folding); Prop. 23 p. 12 (FEq(E) sublattice of equivalence relations; lattice of foldings); §4.2 pp. 15–16 and Fig. 6 p. 16 (asymmetric structures not admitting a minimal quotient; two minimal foldings without a join; flow discussion), including p. 15–16 remark that uniqueness could possibly be recovered by strengthening foldings to "preserve and reflect histories". Note FSTTCS pagination may differ from arXiv v1.

**[P-abs/search]** A `web_search` pass confirmed abstract/context for Baldan–Raffaetà non-uniqueness in asymmetric/flow subclasses and the distinction between minimal fibrations (unique codomain) and symmetric coverings (non-unique minimal bases), and returned standard usage of colour-preserving locally bijective homomorphisms for edge-coloured graph coverings. Search snippets were used only as leads; definitions/theorems above are cited from the fetched primary PDFs [P1],[P2]. No theorem is taken from snippets or from an unfetched secondary source.
