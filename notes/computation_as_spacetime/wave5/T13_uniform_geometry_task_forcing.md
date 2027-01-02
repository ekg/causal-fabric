# T13 — Can a bounded uniform-rule/task pair with repair/accumulation force geometry? (Wave 5)

**Program:** *Computation as Spacetime*, Wave 5, lane T13.
**Timebox:** strict 18 min. **Evidence labels:** `[P]` primary source read this pass; `[A]` abstract/metadata only; `[R]` bibliographic record; `[H]` proved here; `[I]` inherited from a prior note read in full this pass; `[E]` inherited exact finite experiment.

> **Wave-6 correction/addendum (W6-C, dated 2027-01-02).** The Wave-5 text in §§0–8 is preserved. W6-C corrects the binary erasure proof/bounds (odd-`f` coefficient, BCH-only route, exact integer-bit results, finite nonlinear advantage) and shows T13-C/R14 is not repeatedly fault-hardened, replacing it with a threshold-2 `K_{f+2}` hardened rule and corrected-rule/block-spacing accounting; see §9. Do not cite the old `⌈f/2⌉` leading coefficient, the BCH-only proof of `Θ(f log(n/f))`, or the single-burst T13-C witness as repeatedly fault-tolerant without §9.

**Read this pass:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; Wave-5 `WAVE5_BRIEF.md`; Wave-4 `T6_sustained_geometry_uniform_rules.md`, `R3_generativity_blind.md`, `SYNTHESIS_WAVE4.md` §5; Wave-3 `T5_dimension_dictionary_sustained_geometry.md` §3–§6. External reads are in §8. **Only this file is created; no other edits; no commit; no staged files.**

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** T6 U1–U5 showed non-forcing under a symmetric uniform rule plus matched resource budget. Does adding a *global task/interface* or a *repair/regeneration/accumulation predicate* force a geometry (bounded dimension, grid, tree, expander)? What, if anything, is forced asymptotically once the binary-alphabet coding gap is closed?
2. **Alternatives / formulations.** (i) A global task (leader election, consensus, all-to-all readout, bounded-time regeneration) forces a dimension. (ii) Only a *scaling profile* in supplied metric ball volumes is forced; topology and dimension remain unforced. (iii) Binary alphabet changes the redundancy cost from `f` to `Θ(f log n)`, enough to change asymptotic conclusions. (iv) Finite *configuration count* is confused with *history accumulation* or *record capacity*. (v) Multi-round distributed repair escapes the static cut/degree ceiling read into T6 U5.
3. **Advance / boundary / failure.** Advance: exact binary erasure-redundancy theorem (closes T5/T6 binary gap); asymptotic regeneration–volume theorem T13-B, including a forcing consequence for doubling dimension under fast readout; sharp counterexample T13-C: one fixed bounded rule and one fixed repair/accumulation task schema realized on torus, expander, tree and path; scope correction to U5. Boundary: no task forces lattice/topology/intrinsic dimension unless the task/interface names a global invariant or supplies metric/orientation/ports. Failure: reporting a task-supplied invariant (diameter, doubling, grid) as emergent; treating the Singleton `m≥n+f` bound at `b=1` as tight (the bound is true, the tightness claim is false); calling automatic history growth "accumulation".
4. **Avoiding substitute progress.** No theorem count is progress. The test is whether any geometric invariant is forced without being encoded in the supplied A4 metric, supplied interface, or task clause. The answer: forced content is a *metric ball-volume/scaling tradeoff*, and fast-readout tasks can force unbounded doubling dimension or unbounded density, but no geometry/dimension is selected.
5. **Unresolved / redirect.** Analytic only; no lab run or Lean. Binary exact redundancy in the linear relative-distance regime is bounded but not exact. Full classification of global tasks is not attempted. No physical lift.

---

## 1. What is added beyond T6 U1–U5

Keep T6 A1–A8 verbatim. In particular **A4 is supplied**: a metric `d` on events with every direct causal step of length `≤1`, unit-ball density `|B(x,1)|≤M_N`, doubling `λ_N=2^{δ_N}` (every ball coverable by `≤λ_N` balls of half radius). `d` may be a cover-graph or external metric; `M_N,δ_N` may grow with `N`; none of them is derived from the rule. `Δ` (degree), `D` (diameter), `κ` (connectivity), separator `s(β)`, `C_t` (edge cost), `N` (volume) remain non-dimension parameters; `δ_dbl=log₂λ` is the only doubling symbol; `d_growth`, `dim_c`, `dim_OM` are not conflated with it. **No claim below identifies graph connectivity with spatial dimension.**

T6 did not define a global task or distinguish repair modes. Add:

- **(G1) Global interface task schema `𝒯(n,f,R)`.** Supplied data: an interface region `I_t⊆K_t`, a partition into `n` logical slots/blocks `B_1,…,B_n` (a fixed finite slot template repeated `n` times), a designated anchor `a` (single event/region or a declared set of observers), and a decoder `D` from the anchor's radius-`R` causal view to an `n`-bit state `x_t`. `D` and the slot partition are supplied; they may be instantiated differently on differently shaped carriers. If strict growth over epochs is required, a supplied input/write channel is added.
- **(G2) Repair predicates (not interchangeable).**
  - **E1 one-shot erasure recovery:** delete `D⊆K_t`, `|D|≤f`; anchor at `t+1` (or `t+R` with no intermediate repair) recovers `x_t`. Record is static.
  - **E2 transient event deletion with multi-round regeneration:** delete `≤f` events at epoch `t`; later epochs may heal; anchor at `t+R` decodes `x_t` from surviving events in `L_a(R)`. Deleted events do not exist, but new events at the same vertex at later epochs do.
  - **E3 permanent site failure:** all events at `≤f` vertices are removed for all epochs; no regeneration across failed sites; static base-graph cuts apply.
  - **E4 all-anchor / distributed interfaces:** every `v∈V` is an admissible anchor with its own radius-`R` cone (or a declared set of observers each maintaining a fragment).
- **(G3) Accumulation predicates (kept separate).**
  - **A-state:** strictly unbounded distinct *global configurations over time in one fixed fabric*. Impossible at fixed `(N,b)` by U4 (`≤2^{bN}` states, eventual periodicity).
  - **A-hist:** unbounded number of *events/history length* as `T→∞` in the complete causal fabric. Automatic by event existence; holds equally for a 2-cycle; not generativity.
  - **A-cap:** unbounded *record capacity/support* `n_N→∞` across a family with `N→∞` (resources grow), or strict support growth within one growing fabric using a supplied write channel. This is configuration *capacity*, not configuration *count*.
  - **A-endog:** unbounded endogenous configuration accumulation in one fixed fabric: impossible (U4). Any realizable version needs growth of `N`, `b`, `M/δ`, external input, nondeterminism, or rule description.

---

## 2. Binary coding gap closed (Theorem B) `[H]`; code bounds `[P]`

**Erasure equivalence.** A code `C⊆Σ^m` recovers every erasure set of size `≤f` (positions known) iff its minimum Hamming distance is `≥f+1`. Proof: if `Δ(c,c')≤f`, erase the differing positions; conversely if `Δ(c,c')≥f+1`, two distinct codewords cannot agree outside an `f`-set.

**Theorem B (binary redundancy).** Let `C⊆{0,1}^m` have `|C|=2^n` and minimum distance `≥f+1`. Let `t=⌊f/2⌋`.

1. **Hamming (sphere-packing).** `2^n V_2(m,t) ≤ 2^m`, where `V_2(m,t)=∑_{i=0}^t C(m,i) ≥ C(m,t)`. Hence `m−n ≥ log₂ V_2(m,t)`. For `1≤t≤m/2`, `C(m,t)≥(m/(2t))^t`, so
   `m−n ≥ t log₂(m/(2t))`; for `f=2` (`t=1`), `m−n ≥ log₂(m+1)`.
2. **Plotkin.** If `f+1 > m/2` then `2^n ≤ 2(f+1)/(2f+2−m)`. Consequently, if `2^n > 2(f+1)` then `m>2f`; relative distance `f/m` cannot exceed `1/2` for growing codes, and at `1/2` the rate goes to 0 (`|C|≤d·2^{m−2d+2}` for `d<m/2`).
3. **Achievability (BCH).** For `k≥3` and every `t<2^{k−1}`, there is a binary BCH code of length `m=2^k−1` with redundancy `m−dim ≤ kt` and minimum distance `≥2t+1`. Taking `t=⌈f/2⌉` gives distance `≥f+1`; shortening preserves distance and redundancy. Thus for all `n` large and `f≤2n/log₂ n`, there is a binary `f`-erasure code with
   `m = n + r`,  `r ≤ ⌈f/2⌉(log₂ n + 2)`.
4. **Conclusion for `b=1`.**
   - `f=1`: `r_2(n,1)=1` exactly (parity; Singleton `m≥n+1`).
   - `2≤f=o(n/log n)`: with `m=n+r`,
     `(⌊f/2⌋) log₂(m/(2⌊f/2⌋)) ≤ r_2(n,f) ≤ ⌈f/2⌉(log₂ n+2)`,
     hence `r_2(n,f)=Θ(f log₂(n/f))`. In particular **the Singleton bound `m≥n+f` is not asymptotically tight at `b=1`**: fixed `f≥2` costs `Ω(log n)` redundancy, not `O(1)`.
   - `f=Ω(n)`: Hamming gives a linear redundancy lower bound and Gilbert–Varshamov gives a linear upper bound; Plotkin forces `f<m/2` and zero rate as `f/m→1/2`. We use only the bounds, not an exact function.
5. **General `b`.** For alphabet `q=2^b`, Singleton gives `m≥n/b+f`; q-ary Hamming gives `bm−n ≥ log₂ V_q(m,⌊f/2⌋) ≥ t log₂((q−1)m/t)`. Singleton is achieved (Reed–Solomon) only when `q≥m−1` (`[P]` Guruswami note p. 2: MDS families over growing alphabets; fixed-alphabet codes obey stronger bounds). Thus `b=1` is qualitatively different, and T6 U2/U3's Singleton use overstates achievable binary repair.

**Sharpened U3 / U2.**
- **U3′.** If the restricted record code on `L_a(R)` is `f`-erasure recoverable of size `2^n` over `Σ` (`b` bits/event), then
  `|L_a(R)| ≥ n/b + r_{2^b}(n/b,f)` (with `r_2` the binary redundancy when `b=1`; for `b=1`, `|L_a(R)|≥n+r_2(n,f)`).
  Under A4, `M_N(2R)^δ_N ≥ n/b + r_{2^b}(n/b,f)`.
- **U2′ (one-step).** A minimal `f`-tolerant record of `n` bits at `b=1` has `m≥n+r_2(n,f)` nonconstant coordinates. Each nonconstant target at `t+1` needs at least `f+1` distinct predecessors (else deleting all its predecessors leaves a constant target), so the epoch's causal edge cost obeys
  `C_t ≥ (f+1) m ≥ (f+1)(n+r_2(n,f))`.
  Extra constant coordinates are inert and removable. (Necessary bound; not achievability for a given local rule.)

---

## 3. Asymptotic uniform-rule self-repair/regeneration theorem (T13-B) `[H]`

**Hypotheses.** Family of finite connected fabrics `G_N`, maximum degree `Δ_N` (A1), alphabet `b` fixed (A3), one deterministic synchronous rule `f∈𝒰(Σ,Δ,ρ)` (A2; U1 or U2). Supplied metric A4 with density `M_N` and doubling `δ_N`. An `n_N`-bit record is encoded at epoch `t` in `K_t`; anchor `a` must decode the full `n_N`-bit state from `L_a(R_N)={events with a causal path of length ≤R_N to (a,t+R_N)}` after any deletion `D⊆K_t∩L_a(R_N)` with `|D|≤f_N` (E1 or E2; no assumption that intermediate events already healed). The decoder `D` is supplied with the interface (G1).

**Conclusion 1 (volume–coding inequality).** For every `N`,
\[
|L_a(R_N)| \ge n_N/b + r_{2^b}(n_N/b,f_N), \qquad\text{and hence}\qquad
M_N(2R_N)^{\delta_N} \ge n_N/b + r_{2^b}(n_N/b,f_N).
\tag{T13-B1}
\]
In particular, at `b=1`, `M_N(2R_N)^{δ_N} ≥ n_N + r_2(n_N,f_N)`; for `f_N=1` this is `≥n_N+1`; for fixed `f≥2` and `n_N→∞` the right side is `≥n_N+Ω(f log n_N)` in the sparse regime.

**Proof.** Restrict the record code to `L_a(R_N)`. If two distinct states `x,x'` differed on at most `f_N` coordinates of `L_a(R_N)`, deleting those coordinates leaves identical surviving values on `L_a(R_N)`; events outside `L_a(R_N)` have no causal path length `≤R_N` to the anchor. By locality of the uniform rule, the anchor view and hence `D` is identical for `x,x'`, contradiction. Thus the restricted code has size `2^{n_N}` and minimum distance `≥f_N+1`. Apply Theorem B (or its `q=2^b` version) to its length `|L_a(R_N)|`; the ball bound is A4. ∎

**Conclusion 2 (bounded-degree lower bound, no metric needed).** Each backwards causal step branches over at most `Δ+1` predecessors in the closed-neighbourhood model, so the layer-`t` part of `L_a(R_N)` has at most `(Δ_N+1)^{R_N}` events. Hence
\[
R_N \ge \frac{\log(n_N/b+r_{2^b}(n_N/b,f_N))}{\log(\Delta_N+1)}.
\tag{T13-B2}
\]
For fixed `Δ,b,f`, `R_N=Ω(log n_N)` unconditionally. In particular **no constant-radius regeneration of an unbounded record is possible at bounded degree, whatever the geometry.**

**Conclusion 3 (scaling consequences).**
- **(a) Fixed `M,δ`, fixed `f≥2`, `n_N→∞`:** `R_N ≥ ½((n_N+r_2(n_N,f))/M)^{1/δ}=Ω(n_N^{1/δ})`. Grids with `δ=2` have `R=Θ(√n)`; trees/expanders pay unbounded `δ` and attain `R=Θ(log n)` (T6 table `[I]`).
- **(b) Fast-readout forcing.** Suppose `Δ_N,M_N=O(1)` and the task demands `R_N=O(log n_N)` (sub-polynomial global access). Then by (T13-B1),
  \[
  \delta_N \ge \frac{\log_2(n_N/M_N)}{\log_2(2R_N)} = \Omega\!\left(\frac{\log n_N}{\log\log n_N}\right)\to\infty.
  \tag{T13-B3}
  \]
  This matches the expander lower bound `δ_dbl=Ω(log N/log log N)` (T5/T6 `[I]`; Linial–London–Rabinovich). So a bounded-degree, bounded-density task requiring logarithmic-radius access to an unbounded record **forces unbounded doubling dimension** (in the supplied A4 metric) or unbounded density `M_N`; it excludes every bounded-`δ` geometry (grids, lattices, polynomial-growth metrics). It does **not** force a lattice, a manifold, or a *low* dimension; it forces the opposite (high/unbounded doubling), compatible with trees and expanders, whose diameters are logarithmic but whose doubling dimensions diverge.
- **(c) Upper-bound tasks alone do not force geometry.** If the task only imposes `R_N≤C n_N^{1/d₀}`, then for any `d₀≥2` grids (`R≈n^{1/2}`) and trees/expanders (`R≈log n≤c n^{1/d₀}`) both qualify; for `d₀<2`, grids violate but trees/expanders and suitably rewired/heat-bath graphs qualify. Imposing additionally the matching lower bound `R_N=Θ(n_N^{1/2})` selects growth exponent `1/2` of cone volumes; it still does not select a unique topology (many non-isomorphic bounded-degree graphs have quadratic growth), and the exponent is read relative to the **supplied** metric `d` and radius profile.
- **(d) All-anchor predicate (E4).** If every `v` must decode the record from `B(v,R)` after `≤f` deletions, (T13-B1) holds at every `v`. For a single record support `A` and two states whose decoded values differ at every `v`, the difference set must meet every `R`-ball in `≥f+1` events; counting gives `N(f+1) ≤ |A| M(2R)^δ`, again a volume/covering inequality, not a dimension selection.
- **(e) Uniformity.** U1 is unchanged: if the interface `D` reads only a radius-`R` local view, the task is view-local and no global geometry is visible beyond rooted neighborhoods. Only a global clause in `𝒯` (a diameter, radius-scaling, doubling, planarity, or routing clause) can constrain non-local structure.

---

## 4. Task-forcing dichotomy; candidate global tasks (beyond U1–U5) `[H]`

**Dichotomy.** Let `𝒯` be a task/interface predicate added to a bounded uniform rule `f`.
- **(L) Local/view task.** If `𝒯` is evaluable from rooted radius-`R` views (and supplied local interface), then for anonymous symmetric rules U1 gives identical `R`-epoch behavior on any two `Δ`-regular fabrics with isomorphic rooted `R`-views (in particular high-girth expanders and the `Δ`-regular tree). Hence `𝒯` can force at most local motif statistics (degree, girth≤2R, local outputs), not a global geometry. Any specific motif is supplied by `𝒯`.
- **(G) Global task.** If `𝒯` uses a global invariant (diameter bound, separator, planarity, routing, uniform doubling, a named grid, an all-to-all deadline), that invariant is part of the supplied task/interface. Any geometry it excludes or selects is already encoded in `𝒯`, not derived from the uniform rule plus repair/accumulation.

No third route exists: repair/accumulation predicates are either evaluable from views (L) or they add a global clause (G). We now check the natural global candidates.

1. **Unique leader / symmetry breaking.** A deterministic anonymous symmetric uniform rule (`U1`, no ports) cannot break symmetry on vertex-transitive regular fabrics (torus, regular expander, regular tree): all-same initial conditions stay all-same. Itkis–Levin need a supplied centered orientation/cyclic edge ordering `[I]`; Brinker–Emek–Louidor (DISC 2026, `[P]`) give truly uniform *randomized* constant-size port automata self-stabilizing MIS/MM/SO on every graph in polylog time, but the model supplies **ports** and **randomization** (and is port-centric, not the node-anonymous U1 class). So symmetry breaking forces supplied symmetry-breaking structure, not geometry.
2. **Bounded-time all-to-all readout/broadcast.** Bounded degree `Δ` gives `N≤1+Δ+…+Δ^D`, so diameter `D=Ω(log_Δ N)`. With A4 density `M` and doubling `δ`, `N≤M(2D)^δ`, so `D=Ω((N/M)^{1/δ})`. A task demanding bounded diameter/bounded all-to-all time therefore excludes grids at bounded `δ`, but is realized by expanders and balanced trees (low diameter, **unbounded** doubling) and by stars only with unbounded degree. It forces *low diameter/high growth*, not low dimension.
3. **Fast anchor regeneration of an `n`-bit record.** T13-B(3)(b): at bounded `Δ,M`, `R=O(log n)` forces `δ_N=Ω(log n/log log n)→∞`. Again a metric-growth forcing, not spatial dimension.
4. **Consensus / Byzantine / erasure tolerance with distributed record.** E1/E3 cuts: boundary event count between record support `A` and anchor must be `≥f+1`; a single record event has out-degree `≤Δ+1`, so `f≤Δ` for a single-event permanent cut. A distributed record of `m` events has boundary `≤Δm`, so `m≥(f+1)/Δ` suffices on cut capacity, and E2 time-expanded regeneration can tolerate much larger `f` (Theorem U5′ below). No topology is selected once `m` may grow.
5. **Planar/manifold/grid-embedding tasks.** These name geometry; realization is definitional, not emergent.

**Theorem U5′ (scope correction to T6 U5) `[H]`.** T6 U5's claim that single-anchor `f`-fault recovery requires `κ≥f+1` and hence `f≤Δ` is correct only with additional qualifications. State the valid versions:
- **(i) E1 no-repair, record fixed at `t`.** For every down-set boundary separating the record support from the anchor within the radius-`R` cone, boundary event capacity `≥f+1`. If the record is a single event of out-degree `≤d`, `f+1≤d`; if record support is a set `A` of `m` events with boundary capacity `≤Δm`, then `f+1≤Δm`, i.e. `m≥(f+1)/Δ` — distributed record buys tolerance without increasing `Δ` (already present in T5 S3(a) `[I]`).
- **(ii) E3 permanent site failures.** Apply the cut argument to the base graph; a single anchor confined to one component requires connectivity `≥f+1`, and `κ≤Δ` caps `f` for a single-site record. Replication across the cut or multiple observers removes the cap at the price of `|A|` or A7 change.
- **(iii) E2 transient event deletion with multi-round regeneration.** The relevant cut is in the **time-expanded causal DAG** restricted to surviving events, whose width grows with `R` and record multiplicity. Bounded degree does **not** cap `f`. Explicit witness: the path `Δ=2` construction of T13-C tolerates `f=3>Δ=2` with four copies per block and `R_heal=3`. The binding necessary conditions are T13-B1/B2, not `κ≤Δ`.

---

## 5. Sharp counterexample T13-C: same rule + task + repair + accumulation on four geometries `[H]`

Fix `b=2` (`Σ={⊥,I,0,1}`: erased, inert, record bits), maximum degree budget `Δ=4`, fault tolerance `f=3`, and the following **single** anonymous symmetric rule `f_rep` on the closed neighbourhood `N[v]` (self slot distinguished, no ports/coordinates/IDs):
- if self state `s∈{0,1}`, output `s` (**persistence lemma**: record bits never change);
- if `s=I`, output `I` (**inert cells never copy**: no spontaneous bleed from blocks);
- if `s=⊥`, let `V` be the multiset of `0/1` symbols among the neighbours of `v` (self and `I` excluded). If `V≠∅`, output its majority (ties output `0`); if `V=∅`, output `I`.

`f_rep` has a fixed finite description, arity `≤5`, and is applied on every carrier; it satisfies U2. A deleted inert cell adjacent to a block becomes a carrier holding that block's own bit; with the `≥9` spacing it is adjacent to no other block, so it cannot corrupt a block or propagate through inert cells in the single-burst regime below.

**Task schema `𝒯₃`.** The supplied interface specifies `n` pairwise `9`-separated (graph distance `≥9` between blocks) 4-vertex path blocks `B_1,…,B_n`, a state `x∈{0,1}^n`, an anchor `a`, and a decoder `D` reading the block symbols in the anchor's radius-`R` view. Required:
- **(Repair E2, single-burst)** after any `|D|≤3` events are deleted at epoch `t` (the standard T6 A6/T5 one-perturbation model; repeated adversarial campaigns are not claimed here), at `t+3` every block is again uniform equal to its original bit `x_i`, and at `t+R` the anchor view determines `x`;
- **(Capacity accumulation A-cap)** `n=n_N=Θ(N)→∞`, so `2^{n_N}` records and support `4n_N` grow without bound; optionally supplied writes at successive epochs grow persistent support block-by-block (`A-cap`, not `A-state`); history grows automatically (`A-hist`);
- **(No endogenous configuration growth claimed)** without writes, the block values are constant after `t=0`; at fixed `(N,b)`, U4 caps distinct configurations at `2^{bN}` anyway.

**Verification.**
1. *Packing.* In any connected graph of max degree `4` and `N` large, take a maximal family of 4-vertex paths at pairwise distance `≥9`. Every vertex lies within distance `≤12` of some block (otherwise a 4-vertex path extending from it would be `≥9`-separated from all blocks); each radius-12 ball has at most `1+4(1+3+…+3^{11})=O(1)` vertices, so `n=Θ(N)` blocks exist. Blocks are pairwise distance `≥9`, so a deleted inert cell is adjacent to at most one block and holds at most that block's own bit; no cell is adjacent to two blocks. Inert cells persist and never copy, so there is **no spontaneous bleed** from blocks in the pristine state.
2. *Repair.* Before `t` the interface is pristine: blocks uniform, all other cells `I`. At layer `t`, at most `3` events are deleted (`⊥`). Deletions remove at most `3` of the `4` copies in any block, so each block has `≥1` surviving copy of `x_i`; a blank block cell sees `x_i` (and possibly `I` cells, excluded from `V`; a simultaneously deleted adjacent inert cell is also `⊥` at that moment), so it outputs `x_i` at `t+1`. By induction on base distance from the nearest survivor (block diameter `3`), every cell of the block is `x_i` by `t+3`. The persistence lemma prevents any surviving block cell from changing. No wrong `0/1` symbol exists within distance `3` of a block: the only `0/1` symbols outside blocks are carriers created at `t` from deleted inert boundary cells, each holding the bit of the unique block it is adjacent to. Hence E2 holds with `R_heal=3` (and anchor radius `R=R_heal+diam(G)+1` for a single local anchor, or an interface of distributed observers at `R_heal`).
3. *Accumulation.* `n=Θ(N)→∞` gives unbounded record capacity and `2^{Ω(N)}` realizable records; the supplied write channel can realize strict persistent-support growth over epochs. This is capacity/history accumulation, explicitly not endogenous configuration accumulation in a fixed finite fabric (U4).

**Four carriers with the same `f_rep` and same `𝒯₃` (fixed `b=2,Δ=4,f=3`):**

| Carrier family | `Δ` | `D` | `δ_dbl` (supplied metric) | `R` profile for anchor readout | separator |
|---|---|---|---|---|---|
| 2D torus `L×L`, `N=L²` `[I]` | 4 | `Θ(√N)` | `Θ(2)` | `Θ(√N)` | `Θ(√N)` |
| 4-regular expander family `[I]` | 4 | `Θ(log N)` | `Ω(log N/log log N)` (unbounded) | `Θ(log N)` | `Θ(N)` |
| balanced binary tree `[I]` | 3 | `Θ(log N)` | unbounded (`Θ(log N)`-scale) | `Θ(log N)` | `1` |
| path / cycle `[I]` | 2 | `Θ(N)` | bounded (`1`) | `Θ(N)` | `1` / `2` |

All four share `b=2`, `Δ≤4`, `f=3`, the identical rule description `f_rep`, the identical local task template (4-vertex blocks, 3-fault, `R_heal=3`), E2 single-burst repair, and A-cap accumulation. Yet `δ_dbl` is bounded on torus/path and unbounded on tree/expander; `D` is polynomial on torus/path and logarithmic on tree/expander; separators range from `1` to `Θ(N)`; anchor radius ranges from `Θ(log N)` to `Θ(N)`. **No grid, tree, expander, topology, dimension, diameter exponent or separator exponent is forced.** The path also witnesses `f=3>Δ=2` under E2, refuting the unqualified degree cap read into T6 U5. *Caveat:* repeated adversarial bursts can move carriers through deleted inert cells over successive epochs; the witness claims only the standard single-layer repair condition of T6/T5, and repeated-fault hardening is left open.

**What the example does and does not show.** It refutes the universal claim "any bounded uniform-rule/task pair with repair+accumulation forces geometry" for a concrete, uniform, fixed-fault task schema. It does not refute that a task explicitly containing "diameter `≤C`" or "is a grid" forces that property; such a clause is supplied. It also shows that the `f=3` tolerance is bought by `m=4n` record support (`|A|` grows linearly with `N`), exactly as T5 S3(a)/U5′(i) require; no bounded-volume record achieves `f=3` with `Δ=2` in one step.

---

## 6. Ledger: what is forced, what is not

| Claim | Status | Evidence |
|---|---|---|
| Binary `f`-erasure code: for `2≤f=o(n/log n)`, min redundancy `r_2(n,f)=Θ(f log₂(n/f))`; `f=1` gives `r_2=1` | theorem | `[H]` Thm B; Hamming/Plotkin `[P]`, BCH `[P]` |
| Singleton bound `m≥n+f` at `b=1` | **true** (general Singleton bound) | `[H]` Thm B; Guruswami p. 1 `[P]` |
| Singleton bound `m≥n+f` asymptotically tight at `b=1` for `f≥2` (i.e. `O(1)` redundancy, fixed-alphabet MDS families of unbounded length) | **false**; for `2≤f=o(n/log n)`, `r_2(n,f)=Θ(f log₂(n/f))` and at fixed `f≥2`, `m≥n+Ω(f log n)`; MDS needs a growing alphabet | `[H]` Thm B; Guruswami p. 2 `[P]` |
| Regeneration radius volume bound `M(2R)^δ ≥ n/b+r_{2^b}(n/b,f)` | necessary, conditional on A4 | `[H]` T13-B1 |
| At fixed `Δ,b,f`, `R=Ω(log n)` with no metric assumption | theorem | `[H]` T13-B2 |
| Bounded `Δ,M` + `R=O(log n)` + `n→∞` forces `δ_N=Ω(log n/log log n)→∞` (or `M_N→∞`) | theorem (supplied metric) | `[H]` T13-B3 |
| A bounded uniform rule + repair + accumulation forces grid/tree/expander/topology/dimension | **false** | `[H]` T13-C on 4 families; T6 U1 `[I]` |
| Fast-readout task forces *low* spatial dimension | **false**; it forces unbounded doubling (or density), compatible with trees/expanders | `[H]` T13-B3; T6 table `[I]` |
| Local/view task can distinguish high-girth expanders from regular trees | **false** (U1) | `[H]`/`[I]` T6 U1 |
| Anonymous deterministic symmetric rule elects a unique leader on vertex-transitive fabrics | **false**; needs supplied ports/IDs/orientation/randomness | `[H]`; Itkis–Levin `[I]`; Brinker–Emek–Louidor `[P]` |
| Truly uniform randomized port automata self-stabilize MIS/MM/SO on all graphs in polylog time | theorem (prior art; port model, randomized) | `[P]` Brinker et al. 2026, Thm 3.1 etc. |
| U5 literal `κ≥f+1 ⇒ f≤Δ` for all single-anchor repair | **false** under E2 distributed multi-round repair; valid for E1 single-event/no-repair or E3 permanent cut | `[H]` U5′, T13-C |
| Fixed `(N,b)` fabric has unbounded distinct configurations over time | **false** (`≤2^{bN}`, eventually periodic) | `[H]` U4 |
| History accumulation automatic over unbounded `T`; record capacity needs growing resources or supplied writes | distinction | `[H]` §1 G3; U4 |
| Metric `d`, density `M`, doubling `δ` derived from behavior | **no**; supplied A4; `δ` forced to grow only as a condition on the supplied metric | `[H]`; T6 A4 `[I]` |

---

## 7. Open problems and residual risks

1. **Exact binary boundary for linear `f=Θ(m)`.** Theorem B gives Hamming/Plotkin/GV bounds; exact `r_2(n,f)` in the linear relative-distance regime is not determined here (LP/MRRW bounds stronger than Hamming–Plotkin; not needed for the asymptotic conclusions).
2. **General `b` and local achievability.** The volume inequality is clean; whether a given bounded uniform rule attains near-BCH redundancy on a given geometry is rule-specific. T13-C attains only repetition (`m=4n`), not coding-optimal redundancy.
3. **Classification of global tasks.** We give a dichotomy and a counterexample schema plus scaling consequences; we do not classify all possible task predicates. A task that literally names a geometry forces it by definition, which is supplying geometry, not deriving it.
4. **A4 supplied and scale-dependent.** `δ_N` may grow with `N`; T13-B3's conclusion is a statement about the supplied family of metrics, not an intrinsic metric-free dimension. Cover metric vs external metric remains distinguished; subdivision changes ball volumes.
5. **U5 correction needs audit against T6/T5 wording.** T5 S3(a)'s boundary-capacity statement is consistent with U5′; T6 U5's compressed `f≤Δ` sentence should be read with the qualifications in §4. The path witness `Δ=2, f=3` under E2 is analytic here, not lab-run.
6. **No experiment/Lean/no novelty claim.** Coding bounds, BCH, Itkis–Levin, Brinker et al. are prior art; novelty claimed only for the packaging, T13-B sharpening, T13-C schema, and U5 scope correction. No physical/quantum-gravity claim. Timebox respected; only this file written.

---

## 8. External source ledger (exact records, labels as read this pass)

1. `[P]` V. Guruswami, *Introduction to Coding Theory*, CMU Notes 4: "Elementary bounds on codes", January 2010, pp. 1–8. URL: https://www.cs.cmu.edu/~venkatg/teaching/codingtheory/notes/notes4.pdf. Read: p. 1 Hamming/sphere-packing statement (`|C|≤q^n/Vol_q(n,⌊(d−1)/2⌋)`), Gilbert–Varshamov existence; **Theorem 1, p. 1** Singleton `|C|≤q^{n−d+1}` and proof; **Corollary 2, p. 2** `R≤1−δ+o(1)`; p. 2 remark that Reed–Solomon/MDS require alphabet growing with block length and fixed-alphabet codes obey substantial improvements; **Theorem 4, p. 3** binary Plotkin `|C|≤2d/(2d−n)` for `d>n/2`; **Theorem 5, pp. 3–4** `|C|≤d·2^{n−2d+2}` for `d<n/2`; **Corollary 6, p. 4** `R≤1−2δ+o(1)`.
2. `[P]` Y. S. Han, *BCH Codes*, lecture notes, National Taipei University, 35 slides. URL: https://web.ntpu.edu.tw/~yshan/BCH_code.pdf. Read: p. 2 (for `m≥3`, `t<2^{m−1}`: binary BCH block length `n=2^m−1`, parity-check digits `n−k≤mt`, minimum distance `d_min≥2t+1`); pp. 3–4 (`g` is lcm of minimal polynomials, degree `≤mt`, `n−k=mt` for small `t`); pp. 18–21 (BCH bound proof via Vandermonde).
3. `[P]` L. Brinker, Y. Emek, O. Louidor, "Self-Stabilizing Algorithms in the Uniform Port Model", *40th International Symposium on Distributed Computing (DISC 2026)*, LIPIcs vol. 397, Article 3, pp. 3:1–3:21, DOI 10.4230/LIPIcs.DISC.2026.3. URL: https://drops.dagstuhl.de/storage/00lipics/lipics-vol397-disc2026/LIPIcs.DISC.2026.3/LIPIcs.DISC.2026.3.pdf. Read: abstract p. 3:1 (single constant-size finite automaton hosted by every port of every graph, truly uniform); introduction pp. 3:1–3:3 (stone-age model, self-stabilization from arbitrary initial configurations, port model, randomization; prior efficient results limited to bounded diameter / Erdős–Rényi); model pp. 3:4–3:5 (`Alg=⟨Q,ω,δ⟩`, `δ:Q×Q×2^Q→Δ(Q)`, set not multiset of sibling states, fixed description independent of graph; self-stabilizing definition); **Theorem 3.1, p. 3:7** self-stabilizing UP algorithm for MIS in `O(log² n)` w.h.p.; Lemma 2.1 p. 3:6 (LLE). Caveat: randomized, port-hosted; not deterministic node-anonymous U1; used only as prior art for non-forcing under supplied ports/randomness.
4. `[R]` R. C. Singleton, "Maximum distance q-nary codes", *IEEE Trans. Inf. Theory* 10(2):116–118 (1964), DOI 10.1109/TIT.1964.1053661; search abstract read: `d≤r+1`; MDS class exists for a number of `q,k,r`. Bibliographic/abstract only; Theorem B relies on Guruswami `[P]`, not this record.
5. `[I]` Internal notes read in full this pass: Wave-4 `T6_sustained_geometry_uniform_rules.md` (A1–A8, U1–U5, matched table, coding gap, source ledger), `R3_generativity_blind.md` (blinded finite evidence and misses), `SYNTHESIS_WAVE4.md` §5; Wave-3 `T5_dimension_dictionary_sustained_geometry.md` §3–§6 (S1–S4, dimension dictionary, open problems, HKMM scope). Inherited prior-art items used only as inherited, not re-read this pass: Itkis–Levin arXiv:cs/0512077 (Theorem 1 p. 5; supplied centered orientation p. 3); Cook Rule 110; Gács 2001; Linial–London–Rabinovich expander doubling bound; R3 finite lab `experiments/computation_as_spacetime/wave3/R3_geometry/results.json`.
6. Search leads not used as evidence beyond locating the above: NYU/Duke/UCSD coding lecture notes; Cunsheng Ding BCH survey; DISC 2026 UP paper (fetched primary and read); arXiv BCH minimum-distance papers (metadata only, not relied on).

*No other files were created or modified; no commit; no staged files; no novelty claimed for standard coding bounds, BCH, Itkis–Levin, or Brinker–Emek–Louidor.*

---

## 9. Wave-6 correction/addendum (W6-C, dated 2027-01-02)

*Preservation note.* All Wave-5 text in §§0–8 is preserved unchanged as the historical record. This section supersedes/extends the specific statements listed below; detailed proofs, exact checks and witness data are in `W6-C_uniform_geometry.md` and `W6_CORRECTIONS_T11_T13.md`. Evidence labels `[H]`/`[E]` below refer to W6-C (analytic theorem / exact finite computation in `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/`: 13 tests pass, 34 producer checks, all_passed=true).

### 9.1 Exact binary erasure integer-bit results and corrections to §2

- **Exact `f=1,2,3` (`[H]`, finite `[E]`):**
  `r_2(n,1)=r_2^{lin}(n,1)=1`;
  `r_2(n,2)=r_2^{lin}(n,2)=min{r ≥ 0 : n ≤ 2^r − 1 − r}`;
  `r_2(n,3)=r_2^{lin}(n,3)=1+r_2(n,2)=min{r ≥ 0 : n ≤ 2^{r−1} − r}`.
  These are exact for every `n` (linear-optimal), via shortened Hamming codes and the parity-extension identity `A_2(m,2t)=A_2(m−1,2t−1)`; checked for `m=1..16` and `[7,4,3]`, `[8,4,4]` enumerated. Small values: `n=1,2,3,4,8,16,32,64` give `r_2(n,2)=2,3,3,3,4,5,6,7` and `r_2(n,3)=3,4,4,4,5,6,7,8`; in particular `r_2(16,3)=6`. Theorem B's `f=1` parity and `f=2` `Ω(log n)` statements are thereby sharpened.
- **Fixed-`f` asymptotics (`[H]`):** for every fixed `f ≥ 2`, as `n → ∞`,
  `r_2(n,f) = ⌊f/2⌋ log₂ n + O(f log f)`,
  with the same leading term achieved by linear codes. More explicitly, with `t=⌊f/2⌋`, `t log₂(n/t) ≤ r_2(n,f) ≤ t⌈log₂(n+1)⌉ + O(t)` in the stated small-`t` BCH range (odd `f` via the parity relation `r_2(n,f)=1+r_2(n,f−1)` and a `t=(f−1)/2` BCH code).
- **Correction — odd-`f` BCH coefficient:** T13's BCH upper at `t=⌈f/2⌉` gives a loose leading coefficient for odd `f` (e.g. `f=3`: `2 log₂ n + O(1)` from BCH at `t=2`, whereas the exact leading coefficient is `1`); the correct fixed-`f` leading coefficient is `⌊f/2⌋`, not `⌈f/2⌉`.
- **Correction — BCH-only route to `Θ(f log(n/f))`:** T13's displayed BCH upper `⌈f/2⌉(log₂ n+2)` does **not** by itself imply `r_2(n,f)=Θ(f log₂(n/f))` over the full stated range `f=o(n/log n)`: when `log f` is comparable to `log n` (e.g. `f=n/log² n`, where `log₂(n/f)=2 log₂ log n` but `log₂ n` is much larger), BCH gives `Θ(f log n)` while the true order is `Θ(f log(n/f))`. The conclusion is true—and extends to `2 ≤ f=o(n)`—but the proof requires the Gilbert–Varshamov upper bound: `Θ(f log₂(n/f))` with explicit bounds `⌊f/2⌋ log₂(n/⌊f/2⌋) ≤ r_2(n,f) ≤ 2f log₂(en/f)+O(f)` for large `n`, linear codes achieving the order. For `f=n^α` (`0<α<1` fixed), BCH+Hamming already give `Θ(f log n) = Θ(f log(n/f))`; for `f=Θ(n)`, Singleton/Hamming/GV give `Θ(n)`. Exact growing-`f` constants remain open.
- **Finite nonlinear integer-bit advantage (`[H]`/`[E]`/`[R]`):** at `n=8`,
  `r_2(8,4)=7 < 8=r_2^{lin}(8,4)`, and `r_2(8,5)=8 < 9=r_2^{lin}(8,5)`.
  This uses the Nordstrom–Robinson `(16,256,6)` code (Gray image of the octacode), punctured `(15,256,5)`, the radius-2 Hamming bound `≤154<256`, and linear-code tables (`[15,8]` exact `d=4`, `[16,8]` exact `d=5`, `[17,8,6]` exists). It is a **finite** separation at `n=8`; no asymptotic nonlinear advantage is claimed (both linear and nonlinear have coefficient `⌊f/2⌋`; Preparata improves raw size, verified explicitly only at `m=3`). Raw-size gaps without integer-bit gain (e.g. `A_2(9,4)=20` nonlinear vs `16` linear, both `⌊log₂⌋=4`) are a separate phenomenon.
- **T13-B1 use:** replace `n+Θ(f log n)` placeholders by exact `n_N+r_2(n_N,f_N)` (binary) or `n_N/b+r_{2^b}(n_N/b,f_N)`; the order conclusions of T13-B2/B3 are unchanged. Updated necessary inequalities: `|L_a(R_N)| ≥ n_N+r_2(n_N,f_N) ≥ n_N+f_N`, `M_N(2R_N)^{δ_N} ≥ n_N+r_2(n_N,f_N)`, and without metric `R_N ≥ log_{Δ_N+1}(n_N+r_2(n_N,f_N))−1`.

### 9.2 Repeated-fault failure of T13-C/R14 and the threshold-2 hardened rule

- **T13-C/R14 `f_rep` is not repeatedly hardened (`[H]`/`[E]`).** The corrected deferred-blank majority rule (`f_rep`) has threshold 1 and fails under repeated/adversarial per-epoch deletion, even with a prescheduled campaign:
  - `P4`, `f=3`, two epochs: initial `[1,1,1,1]`; `D_0={0,1}` → `[⊥,⊥,1,1]` → update `[⊥,1,1,1]`; `D_1={1,2,3}` → `[⊥,⊥,⊥,⊥]`; all later layers blank (extinction depth 2).
  - Any finite path `P_m` is erased with budget `f=2` in `m−1` epochs by maintaining a blank prefix (tested `m=4,5,6`: depths `3,4,5`); any finite cycle `C_m` is erased with budget `f=3` (tested `C_4..C_7`: depths `2,3,4,5`); `Star5` is erased with `f=2` in 4 epochs; `K4`,`K5` survive `f=3` BFS.
  - `f_rep`'s threshold-1 min-internal-degree `≥f` is sufficient for repeated survival of an isolated block (`[H]`, tight on tested paths/cycles/stars/cliques) but is **not carrier-proof**: a deleted inert connector adjacent to a bit becomes a permanent bit carrier, and repeated campaigns can advance carriers through inert cells and deliver wrong bits. T13-C's `R_heal=3` induction holds only for a single burst with pristine external cells, not repeated bursts even with quiet intervals. These are obstruction results for the declared rules/models, not a universal 1D impossibility theorem (Gács's asynchronous 1D fault-tolerant CA is a boundary `[A]`/`[I]`).
- **Hardened threshold-2 rule `h` and `K_{f+2}` blocks (`[H]`, exhaustive one-step closure `[E]`).** Define one fixed rule `h` on `Σ={⊥,I,0,1}` (independent of `f`): bits persist; `I → I`; a blank `⊥` with `z` zero- and `o` one-valued neighbours outputs majority (`1` if `o>z`, else `0`) when `z+o≥2`, and outputs `I` when `z+o≤1`.
  Fix `f≥1`, `Δ=f+2`; blocks are pairwise disjoint copies of `K_{f+2}`; every block vertex has at most one neighbour outside its block; every non-block vertex is adjacent to at most one block vertex; distinct blocks have graph distance `≥3`. Starting pristine (blocks uniform `x_i`, all other vertices `I`), for every `T` and every adaptive sequence of per-epoch deletion sets with `|D_t|≤f`, after every update the state is pristine again (Theorem 3.3). At the attacked layer each block still has at least `f+2−f ≥ 2` surviving bit cells all equal to `x_i`, so a majority/tuple decoder recovers `x` before healing. One-step closure was verified exhaustively for `f=1,2,3` over `668` deletion actions (`bad_transitions=0`).
  For fixed `Δ=5` and `K5` blocks, `h` tolerates arbitrary repeated/adaptive `f≤3`; `f=4` requires `Δ≥6`/`K6` in this construction. The local coding price is `f+2` cells per bit versus Singleton `f+1` (repetition): one extra cell is the threshold-2 carrier-proofing cost. This is a sufficient construction, not a necessity classification; cross-block/time coding and bounded-block rules on paths/trees remain open.
- **Corrected-rule/block-spacing mismatch (`[I]`/`[H]`/`[E]`).** T13-C's literal rule (blank with no bit neighbour → inert forever) fails a 3-cell gap heal (`[I]` R14; confirmed W6-C). R14's executed witness uses the corrected deferred-blank `f_rep` and 4-vertex-path blocks at cross-block distance **`≥3`**, not T13-C's **`≥9`**; it is a corrected peer witness, not a verbatim replay of T13-C. R14 is finite (`N=36` carriers, `N=16` controls) and does not establish T13-C's `≥9`-separated packing/`Θ(N)` asymptotic. W6-C's hardened blow-up uses block distance `≥3` with `K_{f+2}` blocks.
- **Repeated-fault non-forcing with supplied blocks (`[H]`, finite `[E]`).** Fix `f=3`, `K5`, `Δ=5`, rule `h`, repeated task `𝒯_3`, capacity `n=Θ(N)` via supplied writes. Block blow-up `B_f(G_n)` replaces each base vertex by `K_{f+2}` and each base edge by a length-3 path through two inert connectors, giving `N=(f+2)n+2|E(G_n)|` and `n=Θ(N)`, max degree `Δ=f+2`, internal block degree `f+1`, block distance `≥3`, and supplied graph metric. Taking base families path, cycle, torus, complete binary tree (and conditional expander) realizes the same rule/task/capacity on carriers with `D=Θ(N)`, `Θ(√N)`, `Θ(log N)`, bounded vs unbounded supplied-metric doubling, and balanced separators `1/2`, `Θ(√N)`, conditional `Θ(N)`. **No topology, dimension, diameter exponent, separator class or expander property is forced**; forced content is the supplied local block-degree/redundancy budget (`K_{f+2}` supplied by the interface). The finite lab corroborates five carriers at `n=16` blocks; asymptotic metric claims are analytic quasi-isometry/tree-ball/torus-cover statements plus conditional expander facts, not inferred from the finite window.
- **Fast-readout scope update (T13-B3 updated):** with a supplied decoder over the anchor's radius-`R` causal cone, bounded `Δ,M=O(1)` and `R=O(log n_N)` still force supplied-metric doubling `δ_N=Ω(log n_N/log log n_N)→∞` or density blow-up; this excludes bounded-doubling grids but selects neither low spatial dimension nor a unique topology (complete binary trees and expanders satisfy fast readout with unbounded doubling). The anchor-state-only readout variant (without a supplied cone decoder) is not claimed and remains open.

### 9.3 Status of Wave-5 open statements

- T13 §7 items are updated as follows: exact binary redundancy is now settled for `f=1,2,3` (all `n`) and for the fixed-`f` leading term; exact `r_2(n,f)` for `f≥4` all-parameter and the growing-`f` constant remain `[O]`. Repeated-fault hardening now has an obstruction record and a sufficient `K_{f+2}` threshold-2 theorem; necessity/classification and coding-optimal achievability by a bounded uniform rule remain `[O]`. The non-forcing dichotomy remains an argument plus supplied-block theorem, not a classification of all global tasks; `A4` metric/density remain supplied, not derived.
- The Wave-5 statement `T13-C is realized with all repair/bound checks passing` must be read with R14's corrected rule/spacing and W6-C's single-burst-vs-repeated distinction; the original `≥9`-separated packing and literal rule are not retroactively verified by R14 or W6-C.
- Full evidence and source ledger: `W6-C_uniform_geometry.md` §§2–10 (exact integer tables, NR construction, BFS extinction depths, K5 proof/checks, blow-up carriers, 13 passing unittest checks).
