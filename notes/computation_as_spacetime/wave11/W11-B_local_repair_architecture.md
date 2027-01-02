# W11-B — Minimal local causal architectures for self-maintenance and repair

*Wave-11 lane W11-B. Lab: [`experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/`](../../../experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/). New files only: this note and the lab directory (`w11b_lab.py`, `results.json`, `tests/test_w11b.py`, `README.md`). No prior-wave file edited; no commit; no staged files. Timebox: hard ~20 min.*

**Evidence labels.** **[P]** primary source read this pass (exact locator stated); **[A]** primary abstract/metadata page read this pass only; **[I]** inherited internal note read this pass; **[D]** definition/formulation judgment; **[H]** proof or exact derivation here; **[E]** exact finite lab computation in the W11-B lab; **[B]** boundary/counterexample; **[O]** open. No physical, curvature, dimension, quantum-gravity, agency, selection or novelty claim is made.

---

## 0. Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess so that sustained organization can be *maintained and repaired through local interactions*, with no supplied global clock/scheduler, metric, lattice, persistent spectator or site-specific repair map? Wave 11 redirects from exclusion checklists to the constructive phenomenon of locally specified sustained organization; this lane asks which minimal **local composition/architecture** makes repair possible, and which conditions are necessary rather than supplied by a template.
2. **Alternatives and assumptions held open.** (i) Catalytic local copy/activation rules on a graph, where a surviving token of a type can convert a dead local token into that type (a genuine consumptive rewrite of the dead token; source retained); (ii) general consumptive multiset rewrites where inputs are destroyed; (iii) local one-step repair certificates (alternative producer supports in a radius-`r` ball) and their hitting-set/transversal condition; (iv) global seed-component repair with edge/site faults and alternative causal routes; (v) bounded-degree geometric carriers (paths, cycles, grids/cubes, prisms) versus low-diameter non-geometric carriers (Wagner/Möbius ladder, Petersen, complete bipartite); (vi) supplied repair templates or external sources, explicitly excluded from the declared template-free class. No primitive global clock, advancing present, foliation, metric, dimension, lattice, topology, observer frame, physical substrate or quantum-gravity claim is installed. Low diameter is not dimension; graph connectivity is not physical curvature.
3. **What counts as advance, boundary or failure.** *Advance:* an exact characterization of when local repair succeeds without a template, a local certificate/transversal theorem with explicit cone-volume consequences, a causal-cone horizon bound, and an exact matched comparison showing what low diameter does and does not buy. *Boundary:* the failure of monotone repair closure under genuine consumption; zero-state absorption when all seeds/links are lost; the distinction between resilience (connectivity), degree and diameter; the fact that the catalytic copy subclass has static rather than generative maintenance. *Failure:* calling an external spare/template emergent, inferring physical geometry from connectivity, counting tests/theorems as progress, or treating the copy subclass as general consumptive turnover.
4. **Avoiding proxy progress.** The load-bearing content is the seed-component iff theorem, the transversal iff theorem, the causal-cone lower bound, the degree/connectivity no-go, and the matched cube/Wagner and prism/Petersen witnesses. The `9` check flags and `8` unittests are corroboration only.
5. **Unresolved and redirection.** The copy subclass repairs tokens but does not by itself generate ongoing turnover; maintenance under repeated damage is a sequence of repairs, and active renewal is the W11-A/W10-G question. General consumptive planning, multi-type conflict scheduling, stochastic repair, and adaptive rewiring remain open. The lane redirects to: *repair architecture is necessary but not sufficient for sustained generative organization; add a renewal/flux mechanism separately.*

---

## 1. Declared local consumptive causal fabric (LCRF)

### 1.1 General definition `[D]`

A **local consumptive causal fabric** is `F=(G,Q,ρ,r)` where:
- `G=(V,E)` is a finite undirected graph, `d_G` graph distance, `B_r(v)={u:d_G(u,v)≤r}` (closed radius-`r` ball), max degree `Δ`; a causal step may use an edge (or be routed within radius `r` by one local event).
- `Q` is a finite token alphabet; a **configuration** is a multiset `μ:V×Q→ℕ` (or support subsequence when multiplicities are `≤1`).
- `ρ` is a finite set of **local rules** `(v,I→O)`: `I` is a finite multiset of tokens based in `B_r(v)`, `O` is a nonempty multiset based at `v`. A rule is **enabled** at `μ` if `I≤μ`; firing replaces `μ` by `μ−I+O`. If `I⊄O` as multisets the rule is **consumptive** (it destroys at least one input token not reproduced).
- There is **no global clock and no scheduler**. A history is any finite sequence of enabled local rule firings, at arbitrary sites, in any order. `S⟹_F S'` means some finite history takes `S` to `S'`. If every rule input is nonempty, the fabric is **source-free/template-free at the rule level**: no token is created from nothing. The **support closure** `cl_F(S)` is the least set containing `S` and closed under: if all input tokens of a rule are in the set, add its output tokens. This is a monotone over-approximation that ignores destruction.

A **repair architecture** is a tuple `(F,S_*,D,T)` where `S_*` is a home configuration, `D` a declared damage convention (erases/severs/disables tokens or sites), and `T` a target support/configuration predicate. `D` is **repairable** if `S_*(D)⟹_F μ'` for some `μ'∈T`. We keep “exists a repair history” (may-repair) separate from “every fair history repairs” (must-repair). The copy subclass below is confluent, so the two coincide there; general consumptive rules are not confluent.

### 1.2 Template-free catalytic copy subclass (positive class) `[D]`

One home type `p`, one token per site from `{p,⊥}` (`⊥` = inactive/damaged marker). For every site `v` and every `u∈B_r(v)`, include the local rule
\[
  (u:p)+(v:\bot)\;\longrightarrow\;(u:p)+(v:p).
\tag{1.1}
\]
The rule consumes the dead token `⊥` at the target and retains the source token `p`; it is a consumptive rewrite (`⊥` is removed) and **catalytic** in `p`. It is uniform in `v`, has no site index, no external source, no spare token, and no site-specific repair map: this is the declared **template-free copy architecture**. If a required site is already `p`, no rule acts on it, so `p` is never overwritten. For several independent types `p_1,…,p_m`, use disjoint token layers `(v,p_j)` with their own dead markers and the same rule separately in each layer; there is no cross-type conflict.

**Home configuration / damage.** `S_*` has `p` at every site; seed set `S⊆V` is the set of initially supplied `p` tokens. Damage `D⊆V` erases `p` to `⊥` at `D`; edge faults `F⊆E` remove causal links. A site in `D` can be repaired from a live neighbour once a route exists; a site in `F`'s endpoints remains usable. For permanently removed sites `U⊆V` (not repairable), replace `G−F` by `G−(F∪U)`.

### 1.3 Supplied vs derived ledger

| Item | Status |
|---|---|
| Graph `G`, radius `r`, local rule family (1.1), token alphabet, home demand `p` | **supplied** law/carrier/interface |
| Seed set `S`, damage set `D`, link faults `F`, site removals `U` | **supplied** initial condition / fault model |
| Surviving anonymous seed, component route, repair cone, certificate family, repair history | **derived/forced** by the rules and damage |
| Site-specific repair map, spare token outside `S`, external `p` source or rule that creates `p` without an existing `p` | **supplied repair template**, excluded from the template-free class |
| Physical curvature/dimension/agency | **not represented**; no claim |

---

## 2. Exact results

### Theorem 1 (seed-component characterization for template-free local copy repair) `[H]`

Consider the copy subclass (1.1), radius `r≥1`, seed set `S⊆V`, site erasures `D⊆V`, and link faults `F⊆E`. The home target is `p` at every vertex.

1. **Exact iff.** Repair to all-`p` exists **iff every connected component of `G−F` contains at least one vertex of `S\D`**.
2. **Schedule independence.** In each component satisfying the condition, every fair asynchronous firing sequence of enabled copy rules repairs the component in at most `|V|` firings; no global scheduler is required. A repair sequence may be chosen causally along paths.
3. **Causal horizon, radius 1.** If `v` is repaired from surviving seed set `S'=S\D`, its minimum causal depth is exactly `dist_{G−F}(v,S')` (with `∞` if no seed is reachable). Thus the worst repair depth across vertices is the covering radius `max_v dist_{G−F}(v,S')`.
4. **Seed redundancy.** With no link faults and target all vertices, repair is guaranteed against every `D` with `|D|≤f` **iff** `|S|≥f+1`. More generally, with up to `f` seed erasures and up to `f` edge faults, a sufficient condition is that `S` has at least `f+1` seeds and `G` is `(f+1)`-edge-connected; the exact condition for a particular fault pair remains clause 1.
5. **Permanent site removal.** For `U⊆V` permanently removed, the analogous exact condition is: every component of `G−F` induced on `V\U` that contains a required live vertex contains a surviving seed `S\D`. If `G` is `(f+1)`-vertex-connected and only permanent removals are allowed (`|U|≤f`, no seed erasures), then `|S|≥f+1` guarantees a surviving seed and all live sites are repairable. If both up to `f` site removals and up to `f` seed erasures may occur, the conservative sufficient bound is `|S|≥2f+1` (at most `f` seeds can be erased by `D` and at most `f` more removed by `U`).

*Proof.* (1) If a component `C` of `G−F` has no seed in `S\D`, initially every site in `C` is `⊥` or (if `D` is only the damaged set) remains `⊥` where damaged; no rule (1.1) can fire inside `C` without a `p` token, and no rule crosses a deleted edge, so by induction `C` never acquires `p`. Conversely, if `C` has a seed, pick for each `v∈C` a path from a seed to `v`; walk the path from the seed, firing at the first dead site, then the next; each firing is local and enabled, so every vertex on the path becomes `p`; repeating over the finite set repairs `C`. (2) Rules only change `⊥` to `p`; once `p`, a site never changes. Any fair sequence (one that does not stop while an enabled rule would add a token) reaches the unique least fixed point, which by (1) is all-`p` on a seeded component. Each firing increases the number of `p` tokens by 1, so at most `|V|` firings. (3) Every rule reads a `p` at graph distance at most 1 (for `r=1`) from the target, so a causal chain producing `p` at `v` at depth `t` yields a path of length `≤t` from an initial seed; conversely the path firing of (1) realizes depth `dist`. For general `r`, replace distance by `ceil(dist/r)`. (4) If `|S|≤f`, the adversary erases all seeds (`D=S`), leaving no source; if `|S|≥f+1`, at least one seed survives every `D` of size `≤f`. The stated edge-connected sufficient condition makes `G−F` connected, so clause 1 holds. (5) follows by applying clause 1 to `G−F` on `V\U`; `(f+1)`-vertex-connectivity means every `U` with `|U|≤f` leaves `V\U` connected. With only removals, `|S|≥f+1` leaves a seed outside `U`; with up to `f` erasures plus up to `f` removals, `|S|≥2f+1` leaves a seed outside `D∪U`. ∎

**Template-free consequence `[B]`.** If no external source/template is supplied (no rule can create `p` from non-`p` tokens), then **a surviving `p` seed in every would-be repair component is necessary**, not an artifact of the proof. Deleting the last seed is an absorbing zero state: even an arbitrarily high local degree or many alternate routes cannot recreate `p` once no `p` exists. This is the exact “no repair from nothing” boundary, independent of schedule.

**Qualification on (4)/(5).** The global `(f+1)`-connectivity condition is sufficient, not necessary: a disconnected graph with a seed in each component still repairs (Theorem 1.1). The exact architecture requirement is component-wise seed coverage, not global connectivity. Conversely, global connectivity alone is insufficient if one component after faults has no seed.

---

### Theorem 2 (local one-step redundancy: certificate transversal iff, cone volume, degree/locality tradeoff) `[H]`

Fix a target token `(v,p)` and the finite family of local rules of radius `r` that can output `p` at `v`. For each rule `i`, let `A_i` be the set of sites (or token occurrences) in `B_r(v)` whose erasure disables that rule. Consider a fault set `D` of token/site erasures; rule `i` remains usable iff `A_i∩D=∅`.

1. **One-step iff.** `(v,p)` is producible in one local firing from the surviving state after `D` **iff** some certificate `A_i` is disjoint from `D`.
2. **Guaranteed `f`-fault one-step repair iff transversal number.** Let
   \[
   \tau(\mathcal A):=\min\{|T|:T\cap A_i\ne\varnothing \text{ for all }i\}
   \]
   be the minimum hitting set of the alternative certificate family `\mathcal A={A_i}`. Then `(v,p)` survives every `D` with `|D|≤f` in one step **iff `τ(\mathcal A)≥f+1`**.
3. **Counting corollaries.** `τ≥f+1` implies (i) at least `f+1` alternative certificates (`|\mathcal A|≥f+1`) and (ii) `|\bigcup_i A_i|≥f+1`. `f+1` pairwise disjoint certificates suffice; they are not necessary (overlapping families with high transversal also work). The exact condition is the transversal, not the number of rules or the presence of one high-degree hub.
4. **Cone-volume bound.** All `A_i⊆B_r(v)`, so
   \[
   |B_r(v)|\ge\left|\bigcup_i A_i\right|\ge f+1.
   \tag{2.1}
   \]
   For a graph of max degree `Δ`, the Moore bound gives
   \[
   |B_r(v)|\le M(\Delta,r):=1+\Delta\sum_{i=0}^{r-1}(\Delta-1)^i,
   \tag{2.2}
   \]
   hence one-step `f`-fault local repair necessarily requires `M(Δ,r)≥f+1`. Two distinct necessary bounds must be kept separate:
   - **Moore upper-bound corollary (all graphs of max degree `Δ`).** For `Δ=2` (path/cycle) `M=2r+1`, so `r≥f/2`; for `Δ=4` the tree-like Moore bound is `M(4,r)=2·3^r−1`, giving only `r≥log_3((f+2)/2)`; for fixed `Δ≥3` it permits `r=Ω(log_Δ f)` (e.g. locally tree-like carriers).
   - **Exact square-lattice ball size (specific carrier `C_∞□C_∞`, `Δ=4`).** The actual ball is `|B_r(v)|=1+2r(r+1)`, which is smaller than `M(4,r)` for every `r≥1` because the lattice has many BFS collisions; the necessary condition `1+2r(r+1)≥f+1` gives `r≥(−1+√(1+2f))/2 ≈ √(f/2)`. This exact-lattice bound is **stronger/tighter** than the Moore corollary for the square lattice; Moore alone does not imply it.
   These are **necessary** local cone capacities, not sufficient global repair conditions.
5. **Cascade caveat.** Failure of one-step `τ≥f+1` does not imply global failure: a type may be produced through a multi-step chain from seeds outside `B_r(v)` (Theorem 1/3). The transversal condition is exact for one-step local repair and is the right local redundancy count when the demand is immediate repair within one firing.

*Proof.* (1) A rule with certificate disjoint from `D` has all inputs present and outputs `p`. Conversely, if every rule is hit by `D`, no enabled rule outputs `p` at that firing. (2) If some `T` with `|T|≤f` hits all `A_i`, taking `D=T` disables every alternative, so one-step repair fails; if no such `T` exists, every `D` of size `≤f` misses at least one `A_i`, which is then usable. (3) A set of one element from each of `≤f` nonempty certificates has size `≤f` and hits all; if the union has size `≤f`, the union itself hits all. Pairwise disjoint `f+1` sets cannot be hit by `≤f` points. (4) Define `n_0=1`, `n_i≤Δ(Δ−1)^{i−1}` nodes at distance exactly `i` in a tree-like BFS of max degree `Δ`; summation gives (2.2), and `B_r⊆V`; (2.1) gives the rest. The square-lattice ball count and fixed-`Δ` exponential growth are direct evaluations of (2.2) / the lattice lattice-ball formula. ∎

**Exact finite check `[E]`.** On three sites with certificate families `\mathcal A_A=\{\{0,1\},\{1,2\},\{0,2\}\}` and `\mathcal A_B=\{\{0\},\{1\},\{2\}\}`, the lab computes `τ=2` and `τ=3` by exhaustive hitting sets; `\mathcal A_A` survives all single-site erasures (`f=1`) but fails the pair `D={0,1}` (`f=2`), exactly as `τ=2`; `\mathcal A_B` survives every pair (`f=2`) and fails only `D={0,1,2}` (`f=3`), exactly as `τ=3`. Moore values: `M(2,1)=3, M(2,2)=5, M(2,3)=7`; `M(3,2)=10, M(4,2)=17`. `[E]`

---

### Theorem 3 (universal causal repair cone bound for any radius-`r` local rules) `[H]`

Let all rules of an LCRF have radius at most `r`. Suppose a token at `v` is present in some state reachable from initial state `S_0` by a history of causal depth `t` (i.e., a state after at most `t` sequential firings along any causal ancestry chain; parallel/asynchronous events at separate sites have depth 0 relative to each other). Then some token in `S_0` lies in the graph ball `B_{tr}(v)`. Equivalently, the set of sites that can be affected within causal depth `t` is contained in `B_{tr}(S_0)`. Therefore:
- if all surviving seeds are at distance `>tr` from `v`, `v` cannot be repaired within `t` causal events;
- minimum causal depth of repair at `v` is at least `ceil(dist(v,S_0)/r)`;
- in the copy subclass this lower bound is attained, with repair depth `ceil(dist(v,S')/r)` for surviving seed set `S'`.

*Proof.* Induction on event depth. At depth 0 the token is in `S_0`. An event at `v` of depth `t` has inputs in `B_r(v)` and every input token has depth `≤t−1`; by induction each input token has an ancestor in `S_0` within distance `(t−1)r` of a site in `B_r(v)`, hence within distance `tr` of `v`. The copy rule firing along a path realizes the bound. ∎

**Reading.** This is representation-invariant within the declared radius: it is a causal-cone statement, not a metric or spatial-dimension claim. Low diameter changes the cone reach per causal event; it does not change the required local radius for a one-step certificate (Theorem 2), nor the seed requirement (Theorem 1).

---

### Theorem 4 (degree, connectivity, diameter: exact no-go and matched finite witnesses) `[H]`/`[E]`

Let `κ(G)` be vertex connectivity, `λ(G)` edge connectivity, `δ(G)` minimum degree, `Δ(G)` maximum degree.

1. **Degree lower bound.** `κ(G)≤λ(G)≤δ(G)≤Δ(G)`. Hence a fabric that guarantees global reachability after arbitrary `f` vertex or edge faults must have `Δ≥f+1`; no bounded-degree family with fixed `Δ` can guarantee global connectivity for `f≥Δ`.
2. **Low diameter is not resilience.** The star `K_{1,7}` has diameter 2, `Δ=7`, but `κ=λ=1`; deletion of its centre or one spoke disconnects it. Low diameter alone says nothing about alternative causal routes.
3. **Degree is not resilience.** Two copies of `K_4` joined by one bridge have minimum degree 3, maximum degree 4, diameter 3, but `κ=λ=1`; a single bridge fault separates the two sides. High degree at individual vertices does not supply alternative routes across a cut.
4. **Matched bounded-degree comparison.** The cube graph `Q_3` and the Wagner/Möbius ladder `W_8` both have `n=8`, `Δ=3`, `κ=λ=3`, and both repair every single-seed edge-fault pattern with `f≤2` (`79/79` fault sets; both fail at `f=3`, `8/299` failures by cutting around a vertex), so they have identical degree, connectivity and global fault-tolerance for `f≤2`. They differ in **repair cone and horizon**:
   - `Q_3`: diameter 3; radius-1 max ball 4, radius-2 max ball **7**, radius-3 max ball 8; single-seed copy repair depth **3**.
   - `W_8`: diameter 2; radius-1 max ball 4, radius-2 max ball **8**, radius-3 max ball 8; single-seed repair depth **2**.
   Both have radius-1 ball 4, so one-step local certificate capacity is identical under the same `Δ,r`; the low-diameter graph buys earlier global propagation (Theorem 3), not extra local radius-1 redundancy. The same gap appears at `n=10`: pentagonal prism `C_5□K_2` (`Δ=3, κ=λ=3, diam=3`, max radius-2 ball 8, horizon 3) versus Petersen graph (`Δ=3, κ=λ=3, diam=2`, max radius-2 ball 10, horizon 2). `[E]`
5. **Faults can erase the diameter advantage.** For `Q_3` and `W_8`, the worst diameter after deleting one edge is **3 for both** (witness edge `(0,1)` in the lab labeling); the initial diameter gap (3 versus 2) does not survive one adversarial edge deletion. Thus a low-diameter advantage at `f=0` is not by itself a fault-tolerant guarantee. `[E]`
6. **Moore diameter bound.** A finite graph of max degree `Δ` and diameter `D` has `|V|≤M(Δ,D)`. With fixed `Δ`, unbounded `n` forces `D→∞`; the exact shape of growth is carrier-dependent (paths have diameter `n−1`; square grids `Θ(√n)`; low-diameter expanders can have `O(log n)` diameter at fixed degree). This is a size/degree/diameter bound, not a fault-tolerance or dimension claim. `[E]` for finite values; analytic inequality elementary.

*Proof.* (1) `κ≤λ≤δ`: a minimum-degree vertex has `δ` incident edges, whose removal disconnects (or isolates) it, and any edge cut gives a vertex cut by deleting one endpoint of each cut edge (at most the same size). (2)–(3) direct vertex/edge cut witnesses. (4)–(5) exact finite BFS, edge-subset enumeration and min-cut enumeration in the lab (`results.json`). (6) BFS from any root has at most `1+Δ+Δ(Δ−1)+…+Δ(Δ−1)^{D−1}` nodes if every node at distance `<D` has at most `Δ−1` children; all nodes are within distance `D`; this is `M(Δ,D)`. ∎

**Family comparison at a glance.**

| Carrier | `n` | `Δ` | diam | `κ=λ` | radius-2 max ball | single-seed horizon | 2-edge-fault repair |
|---|---:|---:|---:|---:|---:|---:|---|
| Path `P_8` (geometric, bounded degree 2) | 8 | 2 | 7 | 1 | 5 | 7 | `1/29` (only `F=∅`) |
| Cycle `C_8` (geometric 1D) | 8 | 2 | 4 | 2 | 5 | 4 | f≤1 only |
| Cube `Q_3` (planar cube graph) | 8 | 3 | 3 | 3 | 7 | 3 | `79/79` |
| Wagner `W_8` (nonplanar Möbius ladder) | 8 | 3 | 2 | 3 | 8 | 2 | `79/79` |
| Prism `C_5□K_2` (geometric strip) | 10 | 3 | 3 | 3 | 8 | 3 | (matched cubic) |
| Petersen (nonplanar low-diameter) | 10 | 3 | 2 | 3 | 10 | 2 | (matched cubic) |
| Star `K_{1,7}` | 8 | 7 | 2 | 1 | 8 | 1 | fails a single edge |
| `K_4`–`K_4` bridge | 8 | 4 | 3 | 1 | 8 | — | fails bridge |
| `K_{4,4}` | 8 | 4 | 2 | 4 | 8 | 2 | tolerates 3 faults |

The table records exact finite lab values; `P_8`/`C_8`/`K_{4,4}` rows outside the headline checks are read from `results.json`. No claim that the cube is the only geometric carrier or that Wagner/Petersen are physically “non-geometric”: they are declared finite nonplanar low-diameter controls in the same cubic, 3-connected class.

---

### Theorem 5 (general consumption: monotone closure is necessary but not sufficient) `[H]`/`[B]`

For an arbitrary LCRF with consumptive rules, define `cl_F(S_0)` as the least support closed under all rules ignoring consumption (retain inputs while adding outputs). Then:

1. **Necessity.** Every token appearing in any reachable configuration lies in `cl_F(S_0)`; hence if target `T⊄cl_F(S_0)`, no repair history exists.
2. **Sufficiency fails.** Let `S_0={a}` and rules `a→b`, `a→c`, `b+c→d` (all consume their inputs). The monotone closure is `{a,b,c,d}` (retaining `a` allows both `b` and `c`), so the closure test passes for target `d`, but no consuming history reaches `d`: the sole `a` can make either `b` or `c`, never both. The exact reachable states are `{a}`, `{b}`, `{c}`. `[E]`
3. **Consequence.** Theorems 1–2 are proved in the catalytic copy class where dead-token consumption does not destroy the source; their closure/fixed-point computations are exact there. For general consumptive rules, repair is a resource-sensitive planning/reachability question; no closure-only characterization holds. A supplied repair template or an extra catalyst/source would break this boundary and must be counted as supporter data.

*Proof.* (1) Induction on history: if all current tokens lie in `cl`, every rule input lies in `cl`, so each output lies in `cl`. (2) direct exhaustive finite reachability. ∎

---

## 3. What the architecture does and does not establish

**Sufficient/necessary architectural conditions (declared class).**
- **Surviving anonymous seed coverage** per `G−F` component is necessary and sufficient for template-free local copy repair (Theorem 1.1); `f+1` seeds are necessary and sufficient under arbitrary `f` seed erasures with no faults (Theorem 1.4).
- **Alternative local producer certificates** with transversal number `τ≥f+1` are necessary and sufficient for one-step `f`-fault repair at a target (Theorem 2.2). This is the exact local redundancy condition; number of rules alone or a hub's degree is not enough.
- **Cone volume / degree-locality tradeoff**: `|B_r(v)|≥f+1` and `M(Δ,r)≥f+1` are necessary; bounded degree `2` needs radius linear in `f`; for the exact square lattice (`Δ=4`) the actual ball size `1+2r(r+1)` gives radius `~√f` (sharper than the Moore corollary `log_3((f+2)/2)` on that carrier); fixed `Δ≥3` permits `O(log f)` radius on locally tree-like carriers. These are local capacity constraints, not guarantees of global cascades.
- **Alternative routes / connectivity**: global fault tolerance requires connectivity (or distributed seeds in every resulting component), with `Δ≥f+1` necessary for global `f`-fault connectivity. Low diameter can shorten the causal repair horizon (`dist` lower bound, Theorem 3) but does not create seed redundancy, alternative local certificates, or fault tolerance; star/degree/one-edge examples show this sharply.
- **Template-free no-go**: without a supplied source/template, erasing the last seed in a repair component is absorbing; no local architecture alone recovers it.

**What this does not establish.**
- It does not classify all consumptive local fabrics; the exact positive theorem is for catalytic copy rules, and general consumption only has the closure necessity plus counterexample.
- It does not establish *active maintenance/turnover*: the all-`p` home is absorbing in the copy subclass, so “maintenance” here means survival of seeds and repeated repair under fresh damage, not endogenous regeneration of resources. W10-G’s use–decay and W11-A’s turnover question are separate.
- It does not establish any intrinsic geometry, dimension, curvature, metric, or physical interpretation. `κ,λ,Δ`, diameter and ball sizes are finite graph invariants of the declared carrier; low diameter is not dimension and connectivity is not curvature.
- It does not prove asymptotic expander families or general graph constructions beyond the exact finite witnesses; no unbounded search was run.

---

## 4. Primary literature context (read this pass)

- **[P] E. W. Dijkstra, “Self-stabilizing systems in spite of distributed control,” *Communications of the ACM* 17(11):643–644 (November 1974), DOI 10.1145/361179.361202.** Read the two-page PDF at `https://courses.csail.mit.edu/6.852/05/papers/p643-Dijkstra.pdf` (pp. 643–644): abstract/keywords (“self-repair”, “error recovery”, “robustness”); §1 model of a connected graph with finite-state machines at nodes, privileges as Boolean functions of own and neighbours’ states, a **central daemon** selecting privileges, global legitimate-state criterion, and the definition: “regardless of the initial state and regardless of the privilege selected each time for the next move, at least one privilege will always be present and the system is guaranteed to find itself in a legitimate state after a finite number of moves”; pp. 643–644 give ring solutions and state that with a central daemon `K>N` is sufficient (p. 644 Note 1) and that replacing it by a distributed daemon is outside the paper (p. 643). Used as primary prior art for local self-stabilization without global state; our copy subclass is confluent and does not require a central daemon, while our general-consumption boundary notes schedule dependence.
- **[P] J. Hao, S.-T. Xia, K. W. Shum, B. Chen, F.-W. Fu, Y.-X. Yang, “Bounds and Constructions of Locally Repairable Codes: Parity-check Matrix Approach,” arXiv:1601.05595v2 [cs.IT] (22 Oct 2019), DOI 10.48550/arXiv.1601.05595.** Read the HTML full text at `https://arxiv.org/html/1601.05595v2`: §I states the LRC definition (every code symbol recoverable from at most `r` other code symbols), the Singleton-like bound `d≤n−k−⌈k/r⌉+2`, and the two parallel locality generalizations `(r,δ)`-locality (punctured subcode length `≤r+δ−1`, distance `≥δ`) and `(r,t)`-locality (`t` disjoint repair groups of size at most `r`); §III Claim 1 and (3)–(4) derive the locality-row/parity-check framework. Used only as prior art for local repair cost and disjoint alternative repair groups; no coding-theoretic bound is transferred to graph fabrics, and our transversal condition is a set-system analogue, not a coding claim.
- **[P] Cornell CS 6820 lecture notes, “Combinatorial applications of max-flow,” 12 September 2012**, `https://www.cs.cornell.edu/courses/cs6820/2013fa/handouts/flow_applics.pdf`, pp. 1–3, **Theorem 3 (Menger’s Theorem)**: maximum number of edge-disjoint `s–t` paths equals minimum `s–t` edge cut, and maximum internally vertex-disjoint paths equals minimum `s–t` vertex cut (for directed/undirected graphs). Read pp. 1–3 (proof via max-flow min-cut). Used for the edge/vertex cut equivalence underlying alternative causal routes; original Menger paper not fetched (lecture-note statement only).
- **[A] G. Pandurangan and A. Trehan, “Xheal: Localized Self-healing using Expanders,” arXiv:1104.0882v1 (5 April 2011), PODC 2011 short version.** Read the arXiv abstract page: fully distributed self-healing under repeated omniscient adversary; maintains expansion/spectral properties and connectivity with low stretch and `O(κd)` degree increase per node using local changes/information. Used only as contextual prior art that low-diameter/expander backbones are studied for self-healing in reconfigurable networks; no theorem or quantitative claim is taken from it (abstract only).
- **[I] Internal lineage read this pass:** `DIRECTION.md`; `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`; W10-H blinded Round 5 note (repair continuity/turnover boundary); W9-C intrinsic geometry note (`RFT_edge`, `β₁≥f`, C6/K3,3); W10-G endogenous coupling note (use–decay, availability thresholds and collapse, E5); W8-A constructional dependence note (repair-dependence parity/replica, `Dep_ρ`); W8-K catalytic production fabrics; W9-J construction fabrics/repair-requires-disjunction; W10-J supporter-relative role cap and repair-information factorization; Wave-10 synthesis. No results from these are re-proved or claimed new.

**Novelty qualification.** The seed-component iff, set-system transversal condition, Moore/cone lower bounds, and exact graph comparisons are elementary finite/structural consequences of local copying and cut arguments; local repair codes, graph connectivity, self-stabilizing systems and expander self-healing are established neighboring literatures. No priority or novelty claim is made; the contribution here is the exact declared template-free repair architecture and its boundaries in this program’s carrier.

---

## 5. Lab, commands, validation, limits

Directory `experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/`:
- `w11b_lab.py` — deterministic stdlib producer (`int` only, no `random`/`time`), writes `results.json`.
- `tests/test_w11b.py` — independent `unittest` suite (does not import the producer), 8 tests.
- `results.json` — exact finite evidence; SHA-256 `3e267c9d3763c8e54f8fbb406daeabe4d66b850ab434eb4b776adde3b4019d80`.
- `README.md` — scope, commands, what is/is not checked.

**Commands actually run (from repository root):**
```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/w11b_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/tests/test_w11b.py -v
sha256sum experiments/computation_as_spacetime/wave11/W11_B_local_repair_architecture/results.json
```
Observed: producer `wrote .../results.json`; `checks: 9 / 9`; `all_checks_pass=true`; independent tests `Ran 8 tests ... OK`; `results.json` SHA-256 above. Producer checks cover matched cube/Wagner and prism/Petersen cubic 3-connectivity and ball gaps; star low diameter/not resilient; `K_4` bridge degree/not resilient; single-seed edge-fault scans (`f=0,1,2` all pass for both cubic graphs, `f=3` fails both); seed-erasure redundancy (`k=1,2` fail some `f=2`; `k=3,4` pass all `f=2`); consumption closure counterexample; transversal families; Moore values; repair horizons/cones (cube 3, Wagner 2, path 7); and edge-deletion worst diameter (both cube/Wagner 3).

**What the lab does not show.** Finite checks only (`n∈{8,10}`, fault budgets `f≤3`, finite certificate families, one radius); the general iff theorems and Moore/cone inequalities are proved analytically. The producer’s `edge_connectivity`/`vertex_connectivity` brute-force enumerations are exact for the listed small graphs, not a general algorithm claim. Copy repair is single-type; multi-type layers are independent by construction and are not jointly simulated. No asynchronous fair-schedule simulation of arbitrary consumptive rules (which can have nonconfluent outcomes) is claimed. No physical or dimension claim.

**Residual risks / failures.** (i) The exact positive theorem applies to the catalytic copy subclass; general consumption only gets the closure necessity and explicit insufficiency counterexample (Theorem 5). (ii) `(f+1)`-connectivity is sufficient but not necessary for combined faults; exact repair uses component seed coverage, which we state. (iii) The copy subclass has no active turnover; “maintenance” is seed persistence + repair, not a renewal flux. (iv) Finite graph claims use lab BFS/min-cut enumeration; no asymptotic expander family is proved. (v) Primary literature was read as noted; Xheal is abstract-only and Menger is a lecture-note statement, not the original paper. (vi) No honest lab test failures; all 9 producer checks and 8 independent tests pass.

---

## 6. Open items `[O]`

- **O-W11B-1.** Characterize repair reachability for general consumptive LCRFs with resource-sensitive scheduling (e.g., Petri/VASS classes, T-invariants, local confluence) beyond the copy subclass; determine when closure plus an explicit flux invariant is sufficient.
- **O-W11B-2.** Multi-type shared-site repair where types compete for sites/tokens: characterize when component seed coverage admits a conflict-free schedule; this is the genuinely multi-type version of Theorem 1.
- **O-W11B-3.** Quantitative tradeoff between repair horizon, local redundancy, and degree under bounded-degree graph families; prove asymptotic families (e.g. bounded-degree expanders vs planar grids/tori) rather than the exact finite witnesses here.
- **O-W11B-4.** Connect this repair architecture to active maintenance/turnover (W10-G/W11-A): a catalytic copy subclass can repair `⊥` but cannot sustain a non-static token flux without a separate renewal cycle.
- **O-W11B-5.** Stochastic/noisy local repair and probabilistic damage; current results are deterministic worst-case over declared fault sets.

---

*This lane is a finite/analytic architecture characterization of template-free repair in a declared local consumptive carrier, not a completion of the program and not a physical claim.*
