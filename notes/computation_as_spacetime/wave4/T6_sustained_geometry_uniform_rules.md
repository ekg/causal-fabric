# T6 — Sustained-Organization Geometry under a Common Uniform Local Rule and Resource Budget (Wave 4)

**Program:** *Computation as Spacetime*, Wave 4, lane T6.
**Timebox:** strict 18 min (reading + literature + proof write-up; no new laboratory run).
**Evidence labels:** `[P]` primary source read (full text or substantial body); `[A]` abstract/metadata only; `[R]` bibliographic record/secondary summary; `[H]` proved here, self-contained; `[I]` inherited from a prior note whose statement/proof was read in full this pass; `[E]` inherited exact finite experiment.

**Read this pass:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/wave4/WAVE4_BRIEF.md`; Wave-3 `T5_dimension_dictionary_sustained_geometry.md`, `R3_geometry_matched_budget.md`, `SYNTHESIS_WAVE3.md`; Wave-2 `T2_resource_forcing_geometry.md`; Wave-1 `H3-forced-geometry.md`. External primary reads/search this pass are listed in §8. Only this file is created; no other edit; no commit.

---

## 0. Orientation record (required by `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Under one *common uniform* local rule and one matched resource budget, does sustained organization—persistence, repair, regeneration and accumulation, rather than one-shot I/O—force a geometry (grid-like, tree-like, expander-like, or low-doubling)? Or is geometry still supplied, with only conditional resource tradeoffs?
2. **Alternatives / competing formulations.** (i) Geometry is forced by sustained local dynamics; (ii) geometry is supplied by the interaction skeleton and only order/graph/cut/coding tradeoffs are forced; (iii) low diameter is mistaken for low dimension (expanders/trees); (iv) uniform rule plus finite alphabet/degree forces a geometric shape; (v) rule uniformity is weaker than resource bounds because universal/local-repair rules exist (Rule 110; Gács; Itkis–Levin). Sustained organization is treated as four separate axes (persistence, repair, regeneration, accumulation), not one scalar.
3. **What counts as advance / boundary / failure.** Advance: exact uniform-rule model plus explicit metric/density/doubling/edge-cost axioms and conditional inequalities with matched witnesses. Boundary: same uniform rule and budget realized on grids, trees, expanders and rewired fabrics with incompatible profiles; low-diameter graphs have unbounded doubling dimension; fixed finite fabric cannot accumulate without growing resources. Failure: deriving Euclidean dimension or curvature from connectivity; equating diameter with dimension; treating a supplied metric/ports/initial state as emergent.
4. **Avoiding substitute progress.** No theorem count is progress. The test is whether *any* geometric invariant is forced once the common uniform rule and resource budget are stated precisely, and which axiom does the forcing. The answer below is: only conditional cut/coding/volume/edge-cost tradeoffs; no topology or dimension is forced.
5. **Unresolved / redirect.** No new experiment; inherited finite R3 data are finite-window only. Binary-alphabet achievability gap remains. Asynchronous/port-labeled/heterogeneous rules and unbounded-time universality are only partially covered. No physical-lift claim.

---

## 1. Common uniform local rule and exact resource/budget axioms

### 1.1 Carrier and uniform-rule class

Let `G=(V,E)` be a finite connected undirected graph, `N=|V|`, maximum degree `Δ`. A **layered causal fabric** over `G` has events `(v,t)`, `v∈V`, `t=0,…,T`, with immediate causal predecessors `P(v,t)={(u,t−1):u∈N_G[v]}` (closed neighbourhood, self included), or a declared directed/port-labelled sub-neighbourhood. An epoch is one layer transition `t→t+1`.

A **common uniform local rule** in class `𝒰(Σ,Δ,ρ)` is a single function

`f : Σ_⊥^{≤Δ+1} → Σ`,  `|Σ|≤2^b`,  description length `≤ρ`,

applied at every event, where `⊥` is a fixed erasure/blank symbol for deleted predecessors. If `G` is anonymous (no ports), `f` must be invariant under permutations of the non-self neighbour arguments; a distinguished self slot is allowed. If `f` uses port numbers, grid directions, coordinates or a scheduler order, that structure is **supplied** beyond `G`, and must be declared. Two uniformity strengths are kept distinct:

- **(U1) Homogeneous on one graph:** one rule at every event of that fabric.
- **(U2) Common across families:** the same rule description `f` works on grids, trees, expanders and rewired fabrics with the same alphabet `b` and arity bound `Δ+1`.

All matched comparisons below use **(U2)**; the inherited R3 parity/majority rules are symmetric and satisfy U2 `[E]`. Itkis–Levin's uniform finite automata also satisfy U1/U2 over arbitrary connected graphs, but require a supplied centered orientation in their fields (p. 3) `[P]`.

### 1.2 Exact axioms used (each claim names the subset it needs)

- **A1 (degree budget).** `G` connected, maximum degree `Δ`, no port labels unless separately declared.
- **A2 (uniform rule budget).** `f∈𝒰(Σ,Δ,ρ)` for U1/U2; deterministic synchronous epoch update; if asynchronous/random, that scheduler/probability is an extra supplied axiom.
- **A3 (alphabet budget).** `|Σ|≤2^b`, i.e. at most `b` bits per event; state set `S` has `|S|=2^n`.
- **A4 (supplied metric, optional).** A metric `d` on events with every direct causal step of length `≤1`; unit-ball density `≤M` (`|B(x,1)|≤M` for all `x`); doubling constant `λ=2^δ≥2` (every ball is coverable by `≤λ` balls of half radius). `d` may be the cover-graph metric or an external metric; it is **supplied**, not derived.
- **A5 (edge cost).** For epoch `t`, `C_t` = number of causal edges from layer `t−1` to layer `t`, counted with multiplicity, including temporal self-edges if the rule reads the self state. Always `C_t≤(Δ+1)|K_t|` when the active region is `K_t`; lower bounds are in §4.
- **A6 (sustained-organization axes).** A **record** at epoch `t` is a map `c_t:S→Σ^{K_t}` injective on `S` (`SO-record`). **Repair tolerance `f`:** after any deletion `D⊆K_t`, `|D|≤f` (surviving coordinates known, erased ones blank), the state remains recoverable or regenerable. **Regeneration time `R`:** a designated anchor/output event at epoch `t+R` determines the state via paths of length `≤R` from surviving events. **Accumulation:** strict unbounded growth of operational types or persistent record support across epochs; kept separate from *history accumulation* (new events always remain in the complete fabric, regardless of state recurrence).
- **A7 (observer/access).** Whether repair is required at a single anchor (observer access), at every record position, or merely "some copy survives somewhere in the fabric" (event existence). Confusing these changes the theorem (T5 S3; `DIRECTION.md`).
- **A8 (segmentation).** Epoch regions `K_t`, damage class and decoding anchor are declared. Epoch selection is supplied, not intrinsic (T5 O3).

### 1.3 Dimension-notion discipline (kept from T5; no conflation)

`Δ` (degree), `D` (diameter), `κ` (vertex connectivity), balanced separator `s(β)`, `C_t` (edge cost) and `N` (volume) are graph/resource parameters, **not** dimension. Dimension symbols are used only with their carrier:

| Symbol | Meaning here | Carrier/status |
|---|---|---|
| `δ_dbl=log₂λ` | doubling dimension from A4 | supplied metric; uniform only if one λ works at all scales |
| `d_growth` | ball-growth exponent `limsup log|B(v,r)|/log r` | cover/supplied metric; scale-dependent |
| `dim_c`, `dim_1` | distortion-`c` / isometric embedding dimension | supplied normed host; representation-relative |
| `dim_OM` | Dushnik–Miller order dimension | intrinsic to `≺`; not spatial |
| `D` | cover-graph diameter | resource parameter; **not dimension** |

Low diameter with bounded degree does **not** imply low `δ_dbl` or `dim_c`: trees and expanders have `D=Θ(log N)` and unbounded doubling/embedding dimension; grids have `δ_dbl=Θ(2)` and `D=Θ(√N)`. A star has `D=2` and density `M=N` (violates A4). See T5 §1.4, T2 Prop. 4.3 `[I]`; R3 `[E]`.

---

## 2. What the uniform rule can and cannot see (local-to-global boundary)

### 2.1 Theorem U1 (rooted-view localization) `[H]`

**Hypothesis.** Anonymous symmetric uniform rule `f` (A1–A3, no ports). Let `V_t(v;x)` be the rooted radius-`t` view: state `x(v)` plus the multiset of rooted radius-`t−1` views of neighbours. Then for every `t≤T`, the state of `(v,t)` is a function only of `V_t(v;x_0)`.

**Proof.** Induction on `t`. At `t=0`, `x_0(v)` is part of `V_0`. At step `t`, `f` reads the self state and the multiset of neighbour states at `t−1`; by induction each neighbour's state is a function of its rooted `(t−1)`-view, and symmetry of `f` makes the result a function of the multiset of those views plus the self view, i.e. `V_t(v;x_0)`. ∎

**Consequences.**
1. **Local indistinguishability.** If two fabrics have isomorphic rooted radius-`T` views at their compared events under the same initial-state pattern, a common U2 rule produces identical `T`-epoch trajectories there, regardless of global topology or size. In particular, every `Δ`-regular graph of girth `>2T+1` has the same rooted `T`-view as the infinite `Δ`-regular tree at every vertex; a common anonymous rule cannot locally distinguish tree, high-girth expander, or any other such regular fabric within `T` steps. Geometry can affect behavior only through differences in views/global closure at radius `≳girth/2` or through boundaries.
2. **No geometry selection by the rule alone.** A uniform rule is a local constraint; it does not supply, prefer or recover a global metric. Any claim that sustained organization "selects" grids vs trees vs expanders must add a global task/interface, initial-state structure, port/orientation structure, or metric axiom. This is the same view limitation as anonymous networks (Yamashita–Kameda, Krebs–Verbitsky; T2 §5.2 `[I]`) and the operational basis of Itkis–Levin's topology-independent protocols `[P]`.

### 2.2 Uniformity is not a bound on computational richness `[P]`

- **Rule 110:** a fixed elementary 1D binary rule (`Δ=2`, `b=1`, constant `ρ`) is computationally universal; Cook proves Wolfram's 1985 conjecture, and states that with fixed periodic left/right patterns, whether a given finite initial condition becomes periodic is undecidable (abstract and §1 p. 1; §2.2 pp. 7–8; §2.3 p. 10; §4.5–4.6 p. 37) `[P]`. Universality is carried by the initial condition/tape data, not by per-size rules. Hence `ρ` and `b` being fixed does not bound possible computation or accumulation.
- **1D fault-tolerant self-organization:** Gács constructs an asynchronous 1D fault-tolerant cellular automaton with a homogeneous initial configuration that builds its hierarchy over time and is "under repair all the time", with self-stabilization recovering from arbitrary damage (abstract; §1.3; §1.4 Attribution/Healing Lemmas; footnote 1 distinguishes fault-free restoration from continuous faults) `[P]`. This is an explicit counterexample to any claim that sustained repair/self-organization is impossible in one spatial dimension under a uniform local rule; its cost is unbounded hierarchy/space/time and probabilistic transitions, not a geometric dimension axiom.
- **Uniform automata on arbitrary networks:** Itkis–Levin give protocols of identical finite automata, independent of network size/topology, that self-stabilize arbitrary connected asynchronous networks of `n` nodes, diameter `d`, degree bound `δ` from any initial configuration, in `O(d δ log n)` steps (Theorem 1, p. 5; model pp. 3–5) `[P]`. Caveat: they require a supplied centered orientation in their `S`-fields and, for nonconstant `δ`, a cyclic ordering of edges (p. 3); they see the *set* (not multiset) of incident links. Thus topology-dependent **stabilization time** remains, while topology is not forced.

**Conclusion of §2.** Uniform local rules can compute (Rule 110), self-organize/repair (Gács) and self-stabilize arbitrary topologies (Itkis–Levin). Uniformity alone excludes per-size rule engineering, but it does not force or forbid any geometry; the resource/mode axioms do the work.

---

## 3. Matched-budget comparison for sustained organization

Budget: matched `b=1` (binary alphabet), `Δ=4` (closed-neighbourhood arity `≤5`), same epoch count `T`, same symmetric uniform rule family, sizes `N` equal; `K_t⊆V` is the persistent organization region with `n=Θ(N)` state bits when full capacity is used. For grids/expanders/trees, `δ_dbl` and growth are those of the cover-graph metric; `d_growth` is the ball-growth exponent; separators `s(β)` are balanced vertex separators (`β∈(½,1)`); `κ` vertex connectivity. All entries are conditional on A4 when a numerical `δ_dbl` is used.

| Fabric (matched `b,Δ,N`) | `D` | `δ_dbl` / growth | `s(β)` | `κ` | Repair/regeneration profile (axes §1.2 A6) | Accumulation at fixed `N,b` |
|---|---|---|---|---|---|---|
| 2D torus `L×L`, `N=L²` | `Θ(√N)` | `Θ(2)`, polynomial ball growth `Θ(R²)` | `Θ(√N)` | `4` | `n`-bit record: `R_gen=Ω(√(n/b))` by ball volume (and T5 S2); one-step `f`-tolerance needs local cone `≥f+1`, so `f` up to `Δ` necessary, not sufficient; `O(N)` bits fits globally, repair localized with polynomial radius | finite state space `2^{bN}`; ≤N event positions |
| Balanced binary tree, `N=2^{h+1}−1` | `Θ(log N)` | no uniform finite `δ_dbl`; `λ` grows with radius; `|B(v,R)|≤3·2^R` (exponential growth) | `1` (root cut) | `1` | `n=Θ(N)` bits can be recorded and collected within radius `Θ(log N)` (ball volume `Θ(2^R)`); **but `κ=1`**: any `f≥1` single-anchor deletion at a cut vertex isolates a subtree, so T5 S3 blocks single-anchor fault tolerance; no repair across a cut without duplication/observer change | finite `2^{bN}`; hierarchy can host `Θ(N)` bits but fragile at cuts |
| 4-regular expander family | `Θ(log N)` | `δ_dbl=Ω(log N/log log N)` (unbounded), exponential local growth until half-size, no fixed `δ` | `Θ(N)` (no sublinear balanced separator) | `≤4=Δ` (typically `4`) | `n=Θ(N)` bits within radius `Θ(log N)` (diameter); regeneration depth `Θ(log N)` if connectivity intact; `f≤4` single-anchor cap; linear separator means any bounded-local sweep/repair region must touch many vertices or grow; expansion is not dimension | finite `2^{bN}`; fast global access but no small local boundary |
| Rewired 4-regular grid / random 4-regular | `Θ(log N)` (asymptotically) | unbounded with `N`; finite R3 proxies near expander | between grid and expander; no exact asymptotic claim | `≤4` | same degree sequence as grid but regeneration/access closer to expander; finite R3: grid radius 6, ball `r=2` 13, `λ` lower 5; random/rewired radius 4, ball `r=2` 14.5–15.7, `λ` lower 7 at `N=36` `[E]` | same finite bound; same degree sequence, different effective structure |
| Path / cycle controls | `N−1` / `N/2` | `δ_dbl` bounded (cover metric), growth `Θ(1)` | `1` / `2` | `1` / `2` | `R_gen=Ω(n/b)`; lowest dimension but worst regeneration/repair locality; `f≥2` impossible on path | finite `2^{bN}` |
| Star / complete (out of budget controls) | `2` / `1` | `M=N` violates A4 density; `δ_dbl=Θ(log N)` | `1` / `N−1` | `1` / `N−1` | low diameter only by unbounded degree/density; not a dimension statement; `κ`/degree inconsistency if `Δ` enforced | out of budget |

**Finite inherited evidence (`R3`, `N=36`, 10 families; `N=16`, 8 controls) `[E]`.** All four 4-regular main families share degree sequence `4^36`; the 6×6 torus has radius 6, ball `r=2` 13, doubling lower bound 5, whereas random 4-regular/rewired 4-regular have radius 4, ball `r=2` ≈14.5–15.7, doubling lower bound 7; path/cycle/tree separators are exact 1/2/1 while grid/random/rewired are bounds [4,10] vs [4,13]. The 4×4 torus is exactly `Q4` (`C4□C4=Q4`), and the anonymous overlap classifier honestly misses it as `low_diameter` (F1 0.571). Parity and majority were applied as the **same symmetric closed-neighbourhood rules** to every family; parity direct sensitivity is 1 everywhere while global effective coverage is 0.375 on the grid vs 0.63 on path/cycle/tree and transitivity violations are 0.44–0.58; majority effective width inflates to 239 on the grid vs syntactic width 36, and random-layered effective depth drops to 2/4. These are finite-window, realized-orbit data, not asymptotic theorems, but they establish experimentally that U2 + matched budget + same task leaves topology/geometry unfixed and changes effective organization without changing local rule.

---

## 4. Conditional tradeoffs under the uniform rule and metric/edge-cost axioms

### 4.1 Theorem U2 (local repair-radius bound) `[H]`

**Hypothesis.** A4 holds (supplied metric `d`, step length `≤1`, density `M`, doubling `λ=2^δ`). At epoch `t`, a record `c_t:S→Σ^{K_t}`, `|S|=2^n`, must be restored at an event `v` (or every event of `K_{t+R}`) after deletion of any `D⊆K_t` with `|D|≤f`. Let `L_v(R)={e∈K_t : e has a causal path of length ≤R to v}` be the `R`-cone. Suppose there are two admissible states `x,x'∈S` whose required restored values at `v` differ.

**Conclusion.** The restriction of `{c_t(x):x∈S}` to `L_v(R)` has minimum Hamming distance `≥f+1`. In particular `|L_v(R)|≥f+1`, and since `L_v(R)⊆B(v,R)`,
`f+1 ≤ |L_v(R)| ≤ |B(v,R)| ≤ M λ^{⌈log₂R⌉} ≤ M(2R)^δ`,
so
`R ≥ ½ ((f+1)/M)^{1/δ}`.

**Proof.** If two states `x,x'` with different required restored value at `v` differed on at most `f` events of `L_v(R)`, choose `D` to be exactly those events. All surviving events in `L_v(R)` agree; events outside `L_v(R)` have no directed path of length `≤R` to `v`. By locality of the uniform rule (induction on causal distance), the restored value at `v` is identical for `x` and `x'`, contradiction. Thus every pair requiring different `v`-values differs on at least `f+1` events of `L_v(R)`; the Hamming bound follows. The ball inclusion follows from step length `≤1` and triangle inequality; the volume bound is A4's doubling iteration (T5 S1/S2 proof `[I]`). ∎

**One-step special case (`R=1`, synchronous epoch).** If a target `(v,t+1)` must be restored after any `f` deletions in the previous epoch and its value is nonconstant over `S`, then deleting all its predecessors when `|P(v,t)|≤f` leaves no state-dependent input, so every nonconstant target has at least `f+1` predecessors. Under A1 with closed neighbourhood, `1+deg_G(v)≥f+1`, i.e. `deg_G(v)≥f`, hence `f≤Δ`, and the epoch's causal edge count satisfies
`C_t ≥ (f+1)|K_{t+1}|`
(including temporal self-edges; excluding them, at least `f|K_{t+1}|` temporal edges, and at least `f|K_{t+1}|/2` undirected communication edges if each target needs `f` distinct non-self neighbours). If `K_{t+1}` is a minimal f-tolerant record (all coordinates nonconstant), Singleton gives `|K_{t+1}|≥f+n/b` (T5 S1 `[I]`), hence
`C_t ≥ (f+1)(f+n/b)`.
This is a **necessary** edge-cost bound, not achievability. Multi-round repair avoids the one-step degree bound by using `R`-cones; the `R`-cone size bound above still applies, and total edge cost over `R` epochs is `≤R(Δ+1)N` with no matching general lower bound beyond `|L_v(R)|≥f+1`.

### 4.2 Theorem U3 (regeneration volume–doubling bound) `[H]`

**Hypothesis.** A4 holds; an anchor event `a` at epoch `t+R` must determine the full `n`-bit state after any `f` deletions of `K_t` events, using only events in `L_a(R)` (those with causal path length `≤R` to `a`).

**Conclusion.** `|L_a(R)| ≥ f + n/b`, and therefore
`f + n/b ≤ M(2R)^δ`,  so  `R ≥ ½ ((f+n/b)/M)^{1/δ}`.
With `f=0`, `R ≥ ½ (n/(bM))^{1/δ}` (T5 S2 `[I]`).

**Proof.** Restrict the record code to `L_a(R)`. It must remain injective after deleting any `≤f` coordinates of `L_a(R)`; otherwise two states collide on surviving events in `L_a(R)` and, by locality, give the same value at `a`. Thus the restricted code has minimum distance `≥f+1`; Singleton gives `2^n≤(2^b)^{|L_a(R)|−f}`, i.e. `|L_a(R)|≥f+n/b`. The ball/doubling bound gives the rest. ∎

**Consequence for matched families.** For a grid with fixed `δ=2`, `M=O(1)`, `n=Θ(N)` bits: `R_gen=Ω(√N)`; for an expander with `δ=Ω(log N/log log N)`, the same inequality is weak at its global `δ` but direct ball growth `|B(v,R)|≤(Δ+1)^R` and diameter `O(log N)` give `R_gen=Θ(log N)`; for a complete binary tree, `δ_dbl` is not uniform in radius, and direct ball growth `|B(v,R)|=Θ(2^R)` gives `R_gen=Θ(log N)`. **The same uniform rule and budget therefore admits polynomial-radius bounded-`δ` (grid) and logarithmic-radius unbounded-`δ` (tree/expander) regeneration; neither `δ` nor `R` is forced.** The tree's `Θ(log N)` doubling figure is scale-dependent, not a fixed λ for all radii—a point that must not be reported as bounded dimension.

### 4.3 Theorem U4 (fixed-fabric accumulation ceiling) `[H]`

**Hypothesis.** Finite graph `N` vertices, alphabet `|Σ|≤2^b`, deterministic uniform rule `f` (A1–A3), synchronous epochs; no external input or oracle.

**Conclusion.** The global configuration lies in `Σ^N`, of size `≤2^{bN}`. The trajectory is eventually periodic with transient+period `≤2^{bN}`; the number of distinct global configurations, and hence distinct operational types realized at successive epochs, is at most `2^{bN}`. If the persistent region is confined to a metric ball of radius `R` under A4, then `|K|≤M(2R)^δ`, so distinct persistent configurations are at most `2^{bM(2R)^δ}`.

**Proof.** Deterministic map on a finite set; pigeonhole. ∎

**Qualification (essential for `DIRECTION.md`).** This bounds **configuration accumulation**, not **history accumulation**: the complete causal fabric may contain unboundedly many distinct events over unbounded `T` even if the global configuration is periodic. To get unbounded growth of operational types or persistent record support, at least one of `N` (hence radius/density), `b`, `δ`/`M`, external input/oracle, nondeterminism/rule growth, or unbounded initial description must grow. This matches T1's lexical obstruction (fixed interface/alphabet/volume gives finitely many types) `[I]`; it does not say which geometry must host the growth: a path with `Θ(N)` events accumulates `Θ(N)` positions with `R=Θ(N)`, while tree/expander accumulate `Θ(N)` positions with `R=Θ(log N)`. Rule 110 shows that a fixed `b=1`, `Δ=2` rule can carry universal computation in the *pattern/initial data*, so uniformity plus finite local state does not bound generativity `[P]`.

### 4.4 Theorem U5 (fault tolerance is connectivity, capped by degree) `[H]`/`[I]`

If a single anchor must recover a state after any `f` event deletions, then every directed/undirected vertex cut separating the record from the anchor has size `≥f+1` (Menger; T2 Thm 3.4, T5 S3 `[I]`). Every graph has vertex connectivity `κ≤Δ` (or `κ≤δ_min≤Δ`); hence under A1 **no bounded-degree fabric can provide unbounded single-anchor fault tolerance**, whatever its topology or dimension. Grids have `κ≤4`, trees `κ=1`, 4-regular expanders `κ≤4`; unbounded `f` requires unbounded degree/density, unbounded distributed record (replication/many anchors), or relaxing A7 from single-anchor recovery to "some copy survives somewhere" (event existence vs observer access). In one-step uniform repair, the edge-cost lower bound `C_t≥(f+1)(f+n/b)` makes the price of tolerance quadratic in `f` and linear in the record size; the lower bound is conditional on a minimal nonconstant record and one-step epoch rule (Theorem U2).

### 4.5 Non-forcing corollary for sustained organization `[H]`/`[E]`

Under matched `(b=1, Δ=4, same symmetric uniform rule, same N/T)`:
- the **same uniform rule and task** can run on grids, trees, expanders and rewired 4-regular fabrics (R3 executed parity/majority on all; Itkis–Levin gives topology-independent self-stabilizing protocols `[P]`);
- the same sustained-repair/regeneration requirement `(n,f,R)` is met, if at all, with different `(δ_dbl,D,s(β),κ,C_t)` profiles;
- **no fixed geometry, no fixed dimension `δ_dbl`, no fixed diameter/separator exponent, and no fixed topology** is implied by persistence + repair + regeneration + accumulation alone. What is implied is the conditional tradeoff set U1–U5.

---

## 5. What could be forced, and what is not (ledger)

| Claim | Status under stated axioms | Evidence |
|---|---|---|
| Local rule determines local trajectory from rooted view; high-girth regular graphs indistinguishable up to radius `girth/2` | theorem (U1) | `[H]` |
| Same U2 rule cannot select grid vs tree vs expander from local data alone | consequence | `[H]`; Itkis–Levin `[P]`; T2 §5.2 `[I]` |
| Uniformity + finite alphabet bounds computational richness | **false** (Rule 110; Gács; initial data can carry program) | Cook `[P]`; Gács `[P]` |
| Single-anchor `f`-fault recovery requires cut `≥f+1`, hence `κ≥f+1`, `f≤Δ` | necessary (U5) | `[H]`/`[I]` |
| One-step f-tolerant minimal record of n bits costs `|K|≥f+n/b`, `C_t≥(f+1)(f+n/b)` causal edges | necessary (U2) | `[H]`; Singleton T5 `[I]` |
| Regeneration of n bits at anchor within R steps requires `|L_a(R)|≥f+n/b`, `M(2R)^δ≥f+n/b` | necessary conditional on A4 | `[H]` |
| Fixed finite fabric accumulates unbounded distinct configurations | **false** (≤`2^{bN}`; eventually periodic) | `[H]` |
| History accumulation (new events in complete fabric) is automatic over unbounded T | definitional distinction | `[H]`; `DIRECTION.md` |
| Low diameter implies low dimension | **false** (expander/tree: `D=Θ(log N)`, `δ_dbl` unbounded; star `D=2`, `M=N`) | T5/T2 `[I]`; R3 `[E]` |
| Grids have bounded dimension and good regeneration | grid: `δ_dbl=Θ(2)` but `R_gen=Ω(√N)` for `n=Θ(N)`; tradeoff, not dominance | T5 `[I]`; `[H]` |
| Same degree sequence determines geometry | **false** (R3 4-regular grid vs random/rewired) | R3 `[E]` |
| Local uniform repair/self-organization forces dimension ≥2 | **false** (1D Gács; 1D Rule 110; Itkis–Levin arbitrary graphs) | Gács `[P]`; Cook `[P]`; Itkis–Levin `[P]` |
| Local repair succeeds for arbitrarily large damage at fixed finite local rules on a fixed lattice | **false in the tested majority model**: square-damage efficiency →0 as `n→∞` | Fukś–Gómez Soto `[A]` |
| Metric `d`, density `M`, doubling `δ` are derived from behavior | **no**; supplied A4; non-forcing under subdivision/relabeling | T2 Prop. 2.3 `[I]`; `[H]` |

---

## 6. Boundary cases and counterexamples (kept explicit)

1. **C1 (low diameter ≠ dimension).** 4-regular expander: `Δ=4`, `D=Θ(log N)`, `κ≤4`, `δ_dbl=Ω(log N/log log N)`, no sublinear balanced separator; balanced binary tree: `Δ=3`, `D=Θ(log N)`, `κ=1`, exponential ball growth; star: `D=2`, `M=N`. Diameter is not dimension; connectivity at bounded degree caps repair. `[I]` T2 Prop. 4.3/T5 §1.4.
2. **C2 (same degree sequence, different geometry/effective dynamics).** R3 N=36: 6×6 torus, random 4-regular and rewired 4-regular all have `4^36` degree sequence; radii 6 vs 4, ball `r=2` 13 vs 14.5–15.7, λ lower 5 vs 7; parity/majority effective coverage, transitivity and width differ by topology/rule. `[E]`.
3. **C3 (finite grid is a hypercube).** `C4□C4=Q4`: 4×4 torus is a 10-regular? overlap graph and is honestly misclassified as low-diameter by R3's fixed overlap classifier (edge F1 0.571). A finite "grid" label does not fix dimension either. `[E]`.
4. **C4 (1D sustained self-organization exists).** Gács's 1D asynchronous fault-tolerant CA builds a hierarchy from a homogeneous initial configuration, repairs arbitrary damage, and self-stabilizes; cost is unbounded hierarchy/space/time and probabilistic local transitions. This blocks any assertion that sustained repair/self-organization requires dimension ≥2. `[P]` Gács abstract/§1.3–1.4.
5. **C5 (uniform rule universal).** Rule 110 is a fixed binary elementary rule, universal via initial tape/periodic background; no per-size rule is needed. Thus "uniform finite rule" does not bound generativity or accumulation by itself. `[P]` Cook pp. 1, 7–8, 10, 37.
6. **C6 (self-healing majority has a damage-size threshold).** On the infinite 2D checkerboard with Moore-neighbourhood majority-conjugate rule, single-color damage is always repaired and square damage up to 3×3 is always repaired; for larger `n×n` damage efficiency falls below 100%, remains >98% for `n≤5`, >75% for `n≤7`, and tends to 0 as `n→∞`. Thus local repair is not unbounded fault tolerance. `[A]` Fukś–Gómez Soto abstract.
7. **C7 (self-stabilization depends on constraint class).** Fatès–Marcovici–Taati define self-stabilisation as falling back to valid configurations after a finite perturbation and report efficient rules for `k`-colourings (`k≠3`) and North-East deterministic constraints, but also local constraints for which the problem is inherently hard; optimal speed is isomorphic-invariant. Thus repair capability is a rule/constraint property, not a geometric dimension. `[A]` Fatès et al. abstract.
8. **C8 (topology-independent stabilization with supplied orientation).** Itkis–Levin Theorem 1 (p. 5): any task `Γ` on any connected asynchronous network with centered orientation can be solved by identical finite automata self-stabilizing in `O(d δ log n)` steps; degree bound `δ`, diameter `d` enter the time, not a geometric dimension. The orientation/cyclic edge ordering is supplied (p. 3). `[P]`.
9. **C9 (repair locality is a coding tradeoff).** Locally repairable codes make repair locality `r` and distance explicit: an `(n,r,d,M,α)`-LRC has `d≤n−⌈M/α⌉−⌈M/(rα)⌉+2` (Theorem 1), scalar `d≤n−k−⌈k/r⌉+2`, with achievability over large fields (Theorem 2); repair locality is the number of symbols accessed to reconstruct one symbol (Definition 3). This is a coding-theoretic, non-geometric tradeoff directly parallel to U2's local-cone bound. `[P]` Papailiopoulos–Dimakis.
10. **C10 (storage/repair bandwidth tradeoff).** Regenerating codes replace a failed node by communicating functions from surviving nodes and exhibit a fundamental storage-versus-repair-bandwidth tradeoff (search abstract); context only, no geometry claim. `[A]` Dimakis et al.
11. **C11 (classic finite-state self-stabilization).** Dijkstra's self-stabilizing systems: local rules in a sparsely connected finite-state network guarantee convergence to a global legitimate state in a bounded number of steps from any initial state; the original setting is a ring/connected graph of finite-state machines. `[A]` (abstract/metadata; full EWD HTML fetch failed).

---

## 7. Open problems and residual risks

1. **Asymptotic repair/regeneration threshold for common U2 rules.** R3 is finite (`N=36/16`, `T=8`, one orbit); no asymptotic theorem classifies which symmetric uniform rules self-repair on which graph families. Fatès et al. and Fukś–Gómez Soto show the answer is constraint/rule-specific `[A]`.
2. **Binary coding gap.** U2/U3 use the Singleton bound, which is not tight for binary records at matched `b=1` (T5 O2); the exact achievable `(n,f,|K|,C_t)` region is open.
3. **One-step vs multi-round edge cost.** U2's `C_t≥(f+1)(f+n/b)` is one-step and assumes a minimal nonconstant record; multi-round regeneration only has the `R`-cone size bound and no matching edge-cost lower bound. Closing this is open.
4. **Uniform rule with ports/heterogeneous/asynchronous dynamics.** U1 assumes symmetric anonymous fresh-epoch updates; port-labeled rules, asynchronous schedulers, and rules that read more than one radius need explicit extra axioms and may alter local indistinguishability. Itkis–Levin and Gács already show supplied orientation/asynchrony changes the model `[P]`.
5. **Accumulation predicate.** U4 is a finite-state ceiling, not a definition of generative accumulation; T1's encoding-free generativity remains open, and Rule 110 shows uniform finite rules can be universal while computing only computable traces.
6. **Metric realizability.** A4's supplied metric may be external; the cover metric changes under subdivision (T2 Prop. 2.3). No intrinsic metric-free growth exponent is established (T5 O1). No claim is made that any of these inequalities force Euclidean, manifold, Lorentzian or low-dimensional geometry.
7. **Timebox limits.** No new experiment/Lean/lab run was performed in this pass; R3 evidence is inherited finite-window `[E]`; literature checks were targeted and several items are abstract-only (`[A]`), as individually labelled.

---

## 8. External source ledger (exact records; labels as read this pass)

1. `[P]` M. Cook, "Universality in Elementary Cellular Automata," *Complex Systems* **15**(1), 1–40 (2004). URL: https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf (journal page: https://www.complex-systems.com/abstracts/v15_i01_a01/). Read: abstract and §1 p. 1 (purpose: prove Wolfram 1985 conjecture that Rule 110 is capable of universal computation; questions such as periodicity formally undecidable); §2.2 pp. 7–8 (cyclic tag systems, universality emulation); §2.3 p. 10 (program encoded in tape/initial arrangement with fixed periodic left/right patterns); §4.5–4.6 p. 37 (undecidability of periodicity for given finite initial condition with fixed periodic background). No numbered theorem statement in extracted text.
2. `[P]` P. Gács, "Reliable Cellular Automata with Self-Organization," *Journal of Statistical Physics* **103**(1–2), 45–267 (2001), DOI 10.1023/A:1004823720305; corrected/strengthened arXiv:math/0003117v2 (2024). URL: https://arxiv.org/abs/math/0003117 and https://arxiv.org/html/math/0003117v2. Read: abstract; §1.3 ("self-organization": transition function increases hierarchy over time; homogeneous initial configuration; asynchronous 1D fault-tolerant CA); §1.4 overview items 11, 15–16 (self-stabilization/amplifier; Attribution and Healing Lemmas); footnote 1 (distinguishes distributed-computing self-stabilization from continuous faults). Exact theorem numbers not present in extracted HTML.
3. `[P]` G. Itkis, L. A. Levin, "Flat Holonomies on Automata Networks," arXiv:cs/0512077 (2005). URL: https://arxiv.org/pdf/cs/0512077. Read: abstract p. 1; network model and anonymous finite automata pp. 3–4 (reflexive undirected connected graph, n nodes, diameter d, degree bound δ; automata independent of network size/topology; transitions depend on set without multiplicity; nonconstant δ needs cyclic ordering of edges supplied); self-stabilization definition p. 5; **Theorem 1, p. 5**: "Any task Γ can be solved on any asynchronous networks G with (unchanging) centered orientation in their S-fields by protocols self-stabilizing in T(G,I) O(dδ log n) steps"; Theorem 2 p. 8.
4. `[A]` N. Fatès, I. Marcovici, S. Taati, "Self-stabilisation of Cellular Automata on Tilings," arXiv:2101.12682 (2022). URL: https://arxiv.org/abs/2101.12682. Abstract read only: definition ("starting from a finite perturbation of a valid configuration, the cellular automaton must eventually fall back into the space of valid configurations where it remains still"); efficient self-stabilising CAs for classes such as `k`-colourings (`k≠3`) and North-East deterministic constraints in linear/quadratic time, examples of inherently hard local constraints, isomorphism-invariance of optimal speed, randomness may simplify. No theorem numbers/pages in abstract.
5. `[A]` H. Fukś, J. M. Gómez Soto, "Cellular automaton model of self-healing," arXiv:2410.13689 (2024). URL: https://arxiv.org/html/2410.13689. Abstract read: infinite 2D checkerboard, binary Moore-neighbourhood checkerboard voting rule topologically conjugate to majority; single-colour damage always fixed; arbitrary damage ≤11 sites fixed; square `n×n` damage 100% fixable for `n≤3`, efficiency >98% for `n≤5`, >75% for `n≤7`, tends to 0 as `n→∞`.
6. `[A]` M. McCann, N. Pippenger, "Fault Tolerance in Cellular Automata at Low Fault Rates," arXiv:1207.5550 (2012). URL: https://arxiv.org/abs/1207.5550. Abstract read only: majority-vote cellular automata; completely classifies regular 2D tessellations for transient faults and combined manufacturing+transient faults (three classes). No theorem numbers read.
7. `[P]` D. S. Papailiopoulos, A. G. Dimakis, "Locally Repairable Codes," arXiv:1206.3804v2 (2014). URL: https://arxiv.org/html/1206.3804v2. Read: Definition 1 `(n,r,d,M,α)`-LRC; Definition 3 repair locality `r` (one symbol expressible as function of at most `r` other symbols); **Theorem 1**: `d ≤ n − ⌈M/α⌉ − ⌈M/(rα)⌉ + 2` (scalar `d ≤ n − k − ⌈k/r⌉ + 2`); **Theorem 2**: achievability when `(r+1)|n`, `r≤n−d`, over sufficiently large finite field.
8. `[A]` A. G. Dimakis, P. B. Godfrey, Y. Wu, M. J. Wainwright, K. Ramchandran, "Network Coding for Distributed Storage Systems," arXiv:0803.0632 (2010; IEEE Trans. Inf. Theory 56(9):4539–4551). Abstract/metadata from search: regenerating codes let a new node communicate functions of surviving nodes; fundamental tradeoff between storage and repair bandwidth. Used only as context; full paper not read this pass.
9. `[A]` E. W. Dijkstra, "Self-stabilizing systems in spite of distributed control," *Communications of the ACM* **17**(11), 643–644 (1974), DOI 10.1145/361179.361202; EWD 426 archive: https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD426.html. Abstract/metadata and search excerpts only: local rules of behaviour in a sparsely connected system with distributed control guarantee within a bounded number of steps convergence towards a global requirement; ring/connected graph of finite-state machines. Full EWD HTML fetch failed (403/404); no theorem numbers read.
10. `[I]` Internal prior notes read in full this pass: `notes/computation_as_spacetime/wave1/H3-forced-geometry.md`; Wave-2 `T2_resource_forcing_geometry.md`; Wave-3 `T5_dimension_dictionary_sustained_geometry.md`, `R3_geometry_matched_budget.md`, `SYNTHESIS_WAVE3.md`. Their primary-source inheritances used here: Gupta–Krauthgamer–Lee (FOCS 2003, p. 1 doubling definition); Linial–London–Rabinovich (Combinatorica 15(2):215–245, 1995; Lemma 5.6 p. 14, Prop. 4.2 p. 12, Theorem 6.1 p. 16); Linial (SIAM J. Comput. 21(1):193–201, 1992, p. 194); Bombelli–Henson–Sorkin (gr-qc/0605006, Theorem 1 p. 4); Surya (Living Rev. Relativ. 22:5, 2019, §2/§4); Yamashita–Kameda; Krebs–Verbitsky. `[E]` inherited exact finite lab: `experiments/computation_as_spacetime/wave3/R3_geometry/results.json` via R3 note.

---

## 9. Bottom line for Wave-4 priority 4

Under a **common uniform symmetric local rule** and matched `(b,Δ,N,T)` budget, sustained organization—persistence, `f`-fault repair, regeneration and accumulation—does **not** force grids, expanders, trees or any dimension. The matched families differ in `(D, δ_dbl, s(β), κ, ball growth, C_t)`, and the same uniform rule/task can be realized across them (R3 `[E]`; Itkis–Levin `[P]`). The forced structure is a set of **conditional tradeoffs**, not a geometry:

- bounded degree caps single-anchor fault tolerance (`κ≥f+1 ⇒ f≤Δ`);
- `f`-tolerant `n`-bit records need `|K|≥f+n/b` and, for one-step repair, causal edge cost `C_t≥(f+1)(f+n/b)`;
- regeneration within `R` steps requires local cone `|L_a(R)|≥f+n/b`, hence `M(2R)^δ≥f+n/b` under supplied metric/density/doubling;
- low diameter is not low dimension; grids pay polynomial radius, trees/expanders pay unbounded doubling (and tree cuts/expander separators), rewired fabrics show the same degree sequence does not fix geometry;
- fixed finite fabric cannot accumulate unbounded distinct configurations; only history accumulation is automatic.

Uniformity of the rule is weaker than the resource axioms: Rule 110 and Gács show a fixed small-alphabet rule can be universal/self-organizing, and Itkis–Levin show topology-independent stabilization; what constrains sustained organization is the explicit budget and metric/interface/observer axioms, all supplied and non-forcing.

*No other files were created or modified; no commit; no staged files. No novelty is claimed for the elementary view/coding/edge-count arguments or for the cited primary results; the contribution is the explicit uniform-rule model, axiom ledger, and conditional sustained-organization tradeoff/non-forcing record.*
