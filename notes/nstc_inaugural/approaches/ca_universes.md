# Cellular automata as computational universes after forgetting supplied space and time

**Lane:** Inaugural approaches — cellular automata universes  
**Status:** Foundational working memo for the NSTC inaugural cycle (not peer-reviewed; exact finite computations and prior-art checks performed 2026-12-27).  
**Owned path:** `notes/nstc_inaugural/approaches/ca_universes.md`  
**Epistemic key:** **[Lit]** established literature / primary-source inspected; **[Lit-metadata]** bibliographic or abstract-level only; **[RD]** independently rediscovered or recomputed here; **[NF]** new formulation / synthesis; **[Exp]** exact finite experiment run here; **[Spec]** speculation.

---

## 0. Executive summary

A standard cellular automaton (CA) presentation supplies a great deal of structure that is not intrinsic to the computation it performs: a cell set with a specified adjacency/coordinate structure, a neighborhood support, a state alphabet, a synchronous global update schedule (a global tick), and usually a preferred measure of distance or dimension. If those supplied coordinates and the tick are removed, what remains is **not a unique geometry or a unique time**, but an equivalence class of presentations together with a hierarchy of reconstructible invariants.

The main findings of this memo are:

1. **What is reconstructible depends on observational access.** With local interventions (or labeled local transition data), the *syntactic dependency digraph* of the rule is exactly reconstructible from Boolean derivatives; with only an unlabeled global state-transition graph, substantially less is reconstructible. Without interventions, even the cell adjacency can be completely unobservable (constant, identity, and complement rules).
2. **The dependency digraph recovers geometry only up to its automorphism group.** Across the 256 elementary CAs (ECAs), exact enumeration gives dependency sets: empty (2 rules), `{0}` (2), each single offset (2 each), each pair (10 each), and full radius-one support `{-1,0,1}` (218). For a ring `C_n`, the induced dependency graph has automorphism group of size `n!` for the 4 trivial rules, `n` for one-sided rules, and `2n` (dihedral) for the 218 full-support rules and the 10 symmetric rules. Hence even with full perturbation access, ring geometry is recovered only up to dihedral or cyclic relabeling, and not at all for trivial rules.
3. **Syntactic causal cones are not effective influence.** For linear rules, Boolean cancellations remove paths from the actual influence relation even though they remain in the syntactic dependency cone. For nonlinear rules, influence is context-dependent. Exact example: flipping one input bit under Rule 110 on `C_7` changes the three radius-one output positions in `96/128`, `96/128`, and `32/128` of states; the intersection is empty. Rule 90 after two steps has actual influence offsets `{±2}` (the centre path cancels), whereas its syntactic cone includes the centre.
4. **Global state-transition dynamics does not determine local geometry, rule, or update mechanism.** Exact finite-ring census of all 256 ECA rules on `C_n` (`n=2..6`) gives only `9, 40, 82, 82, 85` conjugacy classes (functional-digraph isomorphism classes) of the `16, 256, 256, 256, 256` distinct global maps. There are `88` classes under the standard reflection/complement symmetry group; functional-graph conjugacy collapses further, even across different dependency geometries. Exact witness: on `C_5`, Rule 10 (dependency `{-1,+1}`) and Rule 34 (dependency `{0,+1}`) have isomorphic global transition graphs, in different reflection/complement orbits, with an explicit 32-state conjugacy permutation given in §7. Conversely, Rules 3 and 12 on `C_4` have the same dependency set `{-1,0}` but non-isomorphic transition graphs.
5. **Reversibility is presentation-dependent, not solely a property of the local rule.** On `C_n`, Rule 150 (and Rule 105) is bijective for `n in {2,4,5,7,8,10}` and not for `n in {3,6,9}` (matching the invertibility criterion `3∤n` for Rule 150 in the inherited corpus); Rule 45 is bijective for `n in {3,5,7,9}` only in the range checked; Rule 184 is bijective only for `n=2,3`; on `C_6` only the six trivial reversible rules `{15,51,85,170,204,240}` remain.
6. **The supplied synchronous tick is not derived from causal order.** A synchronous CA supplies a global layer index and an atomic read-all/write-all barrier. Its local-event dependency graph is a layered poset with concurrent events inside layers; the tick is an extra totalization/barrier, not an intrinsic order. For `n=4`, two-layer syntactic event posets have `24` comparable ordered pairs and `59,136` linear extensions (Rule 90), `40` and `21,600` (Rules 150 and 110 — identical because both have full support), and `12` and `369,600` (Rules 170/240). Rule 150 and Rule 110 have the same syntactic causal poset but different dynamics, so causal support structure is coarser than dynamics.
7. **Depth and spatial radius trade off exactly.** Rule 90 on `C_n` (`n=5,6,7`) satisfies `F_90^2 =` one radius-2 layer with mask `{−2,+2}`; Rule 150 satisfies `F_150^2 =` one radius-2 layer with mask `{−2,0,+2}`. Across all 256 ECAs on `C_7`, the squared map has dependency radius `2` for 238 rules, `1` for 10, and `0` for 8; 174 rules have full size-5 support. Thus the same global computation has two presentations with different supplied time/space granularity. Only intermediate-state observations or a declared event model can distinguish them.
8. **Asynchrony changes the causal organization and the attractor structure.** Exact enumeration on `C_4`, initial state `0001`: Rule 90 synchronously goes `0001 → 1010 → 0000` (fixed point) but asynchronously reaches `15/16` states; 24 one-sweep orders produce `5` distinct endpoints. Rule 184 synchronously runs a 4-cycle `0001→0010→0100→1000→0001`, while 24 one-sweep orders split `12/12` into eventual all-zero and all-one regimes; no one-sweep order lands on the synchronous successor `0010`. The asynchronous relation is a family of computations indexed by schedules/event structures, not a single global map; fixed points, however, are update-scheme independent (a state is fixed iff every site is passive).
9. **Equivalence must be stratified.** At least five distinct notions are conflated in informal talk of “equivalent CAs”: local-rule symmetry, global-map conjugacy (unlabeled transition graph), topological conjugacy on the infinite shift, causal/event-structure equivalence, and simulation/intrinsic-universality equivalence. They preserve different invariants and identify different pairs. Established undecidability results (conjugacy undecidable, reversibility undecidable in 2D+, nilpotency and limit-set properties undecidable in 1D) rule out any general effective classifier; finite-ring censuses certify finite facts only.
10. **Prior-art caution.** Many components are established: ECA 88 reflection/complement classes, Epperlein’s 83 topological-conjugacy classes, weak vs strong conjugacy, undecidability results, Toffoli–Margolus reversibility, Durand-Lose’s `d+1` block-permutation representation, Lamport causal partial orders, Arrighi–Dowek causal graph dynamics, and the causal-set/Wolfram/'t Hooft analogies. Our exact finite tables, the explicit finite-ring conjugacy witnesses, the syntactic-vs-effective cone comparison, the poset/linear-extension counts, and the supplied/derived protocol are computations and formulations for this program; they should be treated as foundations for further audit, not as claims of broad novelty.

---

## 1. Models, conventions, and hidden assumptions

### 1.1 Standard finite CA presentation

Fix a finite alphabet `A` (for ECAs, `A={0,1}`), a finite cell set `V`, a finite read-offset set `D ⊂ Z^d`, and a local rule `f: A^D → A`. On a finite ring/torus `V = Z_{n_1}×...×Z_{n_d}` with `N = ∏ n_i`, the synchronous global map is

```
F(x)_i = f( (x_{i+o})_{o∈D} ),    x∈A^V, i∈V,
```

with indices modulo side lengths. An **ECA rule** `r ∈ {0,...,255}` is encoded by

```
f_r(l,c,r) = (rule >> (4l+2c+r)) & 1,
```

so output cell `i` reads `(x_{i-1}, x_i, x_{i+1})`; Rule 170 reads the right neighbor `x_{i+1}`, Rule 240 reads the left neighbor `x_{i-1}`, Rule 15 computes `¬x_{i-1}`, Rule 51 computes `¬x_i`, Rule 204 is the identity, and Rules 0/255 are constant 0/1.

A **presentation** (realization) is the tuple

```
P = (A, V, G, D, f, σ)
```

where `G` is the cell graph/coordinate structure, `D` the labeled neighborhood offsets (or a port-labeled neighborhood scheme), and `σ` the update schedule. In the standard case `σ = synch`: all sites read the same old snapshot and write simultaneously, indexed by a supplied global tick `t ∈ N`.

### 1.2 What is “supplied” and what is “forgotten”

- **Supplied space:** the decomposition of the global state set as `A^V`, the coordinate labels, the adjacency/neighborhood relation, and the uniform port ordering of `D`.
- **Supplied time:** the global layer index `t` and the atomic synchronous barrier (all reads of layer `t` occur before any write of layer `t+1`).
- **Forgotten data (when we erase coordinates):** the cell labels/positions, the specific graph `G`, the specific offset set `D`, possibly the state labels, and the schedule `σ`; only behavioral or interventional observations remain.
- **Hidden resource assumptions in a synchronous CA:** (i) a globally available clock/barrier; (ii) zero-cost parallel read of the whole neighborhood; (iii) zero-cost write and no communication latency inside the supplied neighborhood; (iv) no update conflicts because all reads use a snapshot; (v) uniform local rule and homogeneous update; (vi) for asynchronous variants, a scheduler/fairness assumption or stochastic law.

This memo treats the synchronous CA as an extremely useful **specialization/realization**, not as a fundamental clock-free universe. The program brief’s commitment (“no primitive global clock or independent time dimension”) therefore requires treating synchronous ticks and lattices as supplied coordinates to be explained or eliminated, not as derived structure.

### 1.3 Observational models used here

To avoid equivocation, define four access regimes:

- **O1 — full labeled state-transition oracle.** An observer knows the global state set with labels and the full map `F` (or can query successors).
- **O2 — local intervention oracle.** An observer can prepare states and perturb single cells/regions, observing which outputs change. This reveals dependency/influence relations.
- **O3 — unlabeled transition graph.** Only the abstract directed graph `x → F(x)` (or its isomorphism class) is available; state labels, cell decomposition, and coordinates are forgotten.
- **O4 — asynchronous trace/event access.** The observer sees local events and their ordering/reads/writes, or the family of schedules, rather than a global tick.

“Derived” below means: invariant across all presentations consistent with the declared observations, or definable from the reconstructed causal/observational structure. “Supplied” means: part of a chosen presentation not forced by the behavior under that observational model.

---

## 2. What intrinsic observable/causal structure can be reconstructed?

### 2.1 Dependency digraph from local interventions (exact ECA census)

For a Boolean local rule `f`, define the **syntactic dependency set**

```
Dep(f) = { o∈D : ∃ x,x' differing only at offset o with f(x) ≠ f(x') }.
```

This is the support of the Boolean derivative. Under O2 (or with the full rule table), `Dep(f)` is exactly recoverable. Its exact distribution over the 256 ECAs (offsets ordered `-1,0,+1`) is:

| dependency set | rules | count |
|---|---:|---:|
| `∅` | Rules 0, 255 | 2 |
| `{−1}` | Rules 15, 240 | 2 |
| `{0}` | Rules 51, 204 | 2 |
| `{+1}` | Rules 85, 170 | 2 |
| `{−1,0}` | 10 rules | 10 |
| `{−1,+1}` | 10 rules | 10 |
| `{0,+1}` | 10 rules | 10 |
| `{−1,0,+1}` | 218 rules | 218 |
| total | | 256 |

Let `G_D` be the **dependency digraph** on `V = Z_n`: directed edge `i → i+o` (or equivalently `i+o` supplies `i`) for each `o∈Dep(f)`. Its automorphism group, computed exactly for `n=5,6`, gives the residual spatial ambiguity:

| dependency set type | `|Aut(G_D)|` on `C_n`, `n≥5` | geometry recovered? |
|---|---:|---|
| `∅` or `{0}` | `n!` (`120` at n=5, `720` at n=6) | none; every permutation of cells is an automorphism |
| one directed offset, or `{−1,0}` / `{0,+1}` | `n` (`5` at n=5, `6` at n=6) | cyclic order/orientation only, up to translation |
| `{−1,+1}` or full `{−1,0,+1}` | `2n` (`10` at n=5, `12` at n=6) | undirected cycle, up to dihedral symmetry |

Hence, even in the best case with full local intervention access, a radius-one ring CA does not label the ring absolutely; it recovers a cycle metric up to `Aut(C_n)`. For the 218 full-support rules and 10 symmetric two-neighbor rules, the geometry is recovered only up to dihedral relabeling. For the 4 rules with `Dep ⊆ {0}` (constants, identity, complement), no spatial adjacency is observable at all.

### 2.2 Syntactic dependency versus effective influence

`Dep(f)` is existential over contexts; it records the **structural causal support**, not the actual influence in a given state or over a finite time. Define the effective influence at horizon `T` from input cell `0` to output cell `j` as the set of states `x` for which flipping `x_0` changes `(F^T x)_j`.

Exact computations on `C_7` (`128` states):

- **Rule 90** (linear, `Dep={−1,+1}`): at `T=1`, flipping input 0 changes outputs at offsets `{0−1, 0+1}` in all `128/128` states; at `T=2`, only offsets `{±2}` change (`128/128` each). The syntactic two-step cone contains paths to offset `0` as well, but the two paths cancel mod 2.
- **Rule 150** (linear, full support): at `T=1`, offsets `{−1,0,+1}` change in all states; at `T=2`, offsets `{−2,0,+2}` change in all states.
- **Rule 110** (nonlinear, full support): flipping input 0 changes the radius-one outputs at offsets `−1`, `0`, `+1` in `96/128`, `96/128`, and `32/128` states respectively; no state has all three outputs change, and the union over states is the full syntactic support. Thus influence is context-dependent and strictly smaller than the syntactic support for a given configuration.
- **Rule 170/240** (one-sided shifts): exactly one output changes in all states, at offset `−1` for Rule 170 and `+1` for Rule 240 (direction conventions as in §1.1); the dependency cone has a single directed ray.

**Consequence.** There are at least three distinct “causal structures” one might mean:

1. the **syntactic support relation** (what the rule can read; a static local constraint);
2. the **effective influence relation** (what actually changes under perturbations, state-dependent for nonlinear rules; can be strictly smaller because of cancellations or insensitive contexts);
3. the **event causal order** of individual update events (which reads precede which writes, with read/write conflicts).

None is identical to the supplied lattice adjacency, and (2) is not determined by (1) without the rule plus initial-state ensemble. In the inherited causal-spacetime program, dependency radius determines exact minimum one-layer causal radius and communication volume on a fixed layout (`manuscript_cellular_spacetime.md`, Theorem 3.4); this memo adds that the dependency support itself is only an upper bound on effective influence and is itself recoverable only under O2.

### 2.3 Geometry from dynamics alone: exact finite-ring census

Let `F_r^{(n)}: {0,1}^n → {0,1}^n` be the synchronous global map of ECA rule `r` on the ring `C_n`. Because `F` is a functional digraph (each state has one outgoing edge), its unlabeled isomorphism class is completely determined by the directed cycle lengths and the rooted in-trees attached to cycle vertices. Exact canonicalization (cycle-plus-rooted-tree codes; details in §7) over all 256 rules gives:

| ring `n` | distinct global maps (256 rules) | functional-digraph classes | rules inducing bijections | notes |
|---:|---:|---:|---:|---|
| 2 | 16 | 9 | 64 rule labels (only 4 distinct bijective maps) | left and right neighbors coincide; 16 rules per 2-bit local map |
| 3 | 256 | 40 | 36 | radius-one window covers the whole ring |
| 4 | 256 | 82 | 8 | `{15,51,85,105,150,170,204,240}` |
| 5 | 256 | 82 | 16 | includes `{45,75,89,101,105,150,154,166,180,210}` beyond the 6 |
| 6 | 256 | 85 | 6 | only `{15,51,85,170,204,240}` |

The standard reflection/complement symmetry group `{id, R, C, RC}` has order 4 and partitions the 256 rules into exactly **88 orbits** (exact computation; matches Fatès 2020’s statement of 88 non-equivalent ECA classes under reflection and conjugation [L3]). Functional-digraph conjugacy is coarser than reflection/complement symmetry (every symmetry orbit lies inside a functional-graph class), and strictly coarser for `n=4,5,6` (`82,82,85 < 88`).

#### Explicit non-identifiability witnesses

- **Across different dependency geometries**: on `C_5`, Rule 10 (`Dep={−1,+1}`) and Rule 34 (`Dep={0,+1}`) have isomorphic functional digraphs. They lie in different 88-orbits (`{10,80,175,245}` vs `{34,48,187,243}`). An explicit conjugacy permutation `P` (with `P(F_10(x)) = F_34(P(x))`) is:

```
P = [0, 1, 2, 5, 4, 3, 10, 13, 8, 24, 6, 14, 20, 25, 26, 30,
     16, 18, 17, 22, 12, 7, 28, 15, 9, 11, 19, 23, 21, 27, 29, 31]
```

  (states encoded as 5-bit integers, bit `i` = cell `i`). Verified for all 32 states.
- **Shift versus complement-shift**: on `C_4` (and `C_6,C_8`) the four rules `{15,85,170,240}` (shift, complement-shift, and their reflections) are in one functional-graph class. An explicit state permutation `P` with `P(F_15(x)) = F_170(P(x))` on `C_4` is

```
P = [5, 1, 3, 7, 4, 0, 14, 2, 12, 11, 15, 9, 13, 8, 6, 10]
```

  (verified for all 16 states). On even rings an alternating-cell flip XOR mask `0101...` conjugates Rule 170 to Rule 85 and Rule 240 to Rule 15; it does not work on odd rings. Epperlein reports the analogous weak-but-not-strong conjugacy between `W15` and `W170` on the bi-infinite shift via flipping every second cell (with his shift convention) [L4]; our finite-ring witness is an independent small-arena check, not a new bi-infinite result.
- **Same dependency, different dynamics**: on `C_4`, Rules 3 and 12 both have `Dep={−1,0}` but non-isomorphic functional digraphs. Thus even knowing the exact interaction digraph and the update rule’s support does not determine the global transition system.
- **Complete geometry collapse for trivial rules**: Rule 0 (constant 0) on any `n`-cell arena (ring `C_n`, path `P_n`, complete graph `K_n`) produces the same global transition graph: one fixed point `0^n` with all other `2^n−1` states mapping to it. Similarly Rule 204 (identity) gives `2^n` fixed points on any graph. Thus supplied geometry can be entirely unobservable from O1/O3.

#### Reversibility depends on the finite arena

Exact bijectivity census on `C_n` (`n=2..10`):

- Rules bijective on every checked ring: `{15,51,85,170,204,240}` (the six trivial bijective ECA rules: shift, complement-shift, identity, complement).
- Rules 105 and 150: bijective exactly when `3∤n` in the checked range (`n=2,4,5,7,8,10`; not `3,6,9`). This matches the inherited exact transfer-polynomial unit criterion for Rule 150 (`manuscript_cellular_spacetime.md`, Theorem 3.1: `P_n=1+S+S^{-1}` is a unit iff `3∤n`).
- Rule 45: bijective for odd `n in {3,5,7,9}` only in the checked range; not for `2,4,6,8,10`.
- Rule 184: bijective only for `n=2,3` in the checked range; not for `4..10`.
- On `C_4` and `C_8`, 8 reversible rules appear; on `C_5` and `C_7`, 16; on `C_3`, 36; on `C_6`, only 6.

Thus “Rule 150 is reversible” is not a well-formed rule-only statement unless the arena/quotient is specified. Bijectivity on a finite ring is also not the same as reversibility of the bi-infinite CA on the full shift; for infinite CAs, 1D injectivity/surjectivity are decidable (Amoroso–Patt 1972) while reversibility is undecidable in dimension ≥2 (Kari 1990/1994) [L5,L7,L9].

### 2.4 Causal order and the supplied tick

A synchronous presentation defines a layered syntactic event poset: events `e=(i,t)` for `t=0,...,T` and `i∈V`; there is an edge from `(i,t−1)` to `(j,t)` when `j` reads `i`, i.e. `i−j∈Dep(f)`. Take the transitive closure.

Exact parameters for `T=2`:

| ring | rule | `Dep` | events | comparable ordered pairs | linear extensions |
|---:|---|---|---:|---:|---:|
| `C_4` | 90 | `{−1,+1}` | 12 | 24 | 59,136 |
| `C_4` | 150 | `{−1,0,+1}` | 12 | 40 | 21,600 |
| `C_4` | 110 | `{−1,0,+1}` | 12 | 40 | 21,600 |
| `C_4` | 170 | `{+1}` | 12 | 12 | 369,600 |
| `C_5` | 90 | `{−1,+1}` | 15 | 35 | 13,977,600 |
| `C_5` | 150/110 | full | 15 | 55 | 4,572,000 |
| `C_5` | 170/240 | single | 15 | 15 | 168,168,000 |

Observations:

- The poset height is `T` and width `n` for all full/symmetric rules; height and width alone do not distinguish them. Transitive comparability and linear extensions do distinguish support shapes, but **Rule 150 and Rule 110 have identical syntactic causal posets** despite different dynamics (linear XOR vs nonlinear Rule 110). The event support structure cannot be the whole story.
- Within a synchronous layer, events are causally incomparable in this syntactic poset, yet the synchronous update is **not** equivalent to serially executing them in place: all cells must read the same old snapshot. Executing two neighboring updates serially changes the intermediate input seen by the second. A true asynchronous realization of synchronous semantics needs a double buffer/old-new state distinction plus a barrier (a global phase distinction), i.e., additional memory and synchronization not present in the bare graph of cells.
- This is precisely Lamport’s point in distributed systems: the “happened-before” relation is an irreflexive partial order generated by process order and message send→receive; concurrent events are incomparable, and logical clocks only guarantee `a→b ⇒ C(a)<C(b)`, not the converse; any total order extending it is not unique [L1]. A synchronous CA’s global tick is such a non-unique totalization/barrier supplied externally.

### 2.5 Depth–radius tradeoff: the same map with different supplied time and space

Exact exhaustive checks on `C_5, C_6, C_7` (all states):

```
(F_90)^2  =  one radius-2 layer with mask {−2,+2}:  x_i ↦ x_{i−2} ⊕ x_{i+2}
(F_150)^2 =  one radius-2 layer with mask {−2,0,+2}: x_i ↦ x_{i−2} ⊕ x_i ⊕ x_{i+2}
```

For all 256 ECAs on `C_7`, the dependency radius of `F^2` is: radius `2` for 238 rules, radius `1` for 10 rules, radius `0` for 8 rules; 174 rules have full size-5 support `{−2,−1,0,+1,+2}`. Thus the squared map generally spreads to radius 2, but cancellations/symmetries reduce it for 18 rules.

Consequences:

- A two-step radius-1 presentation and a one-step radius-2 presentation compute exactly the same global map on the ring, while differing in supplied tick count, intermediate event structure, and one-layer neighborhood volume (`3n` vs `5n` for a one-layer cost model; more generally the inherited cone/communication coordinates differ).
- On `C_5`, `F_150^2` is also the inverse mask `Q_5 = 1+S^2+S^{-2} = P_5^{-1}` (since `5=3·1+2` and `P_5 Q_5=1` by inherited Theorem 3.1). Thus the inherited Rule-150/inverse matched-boundary-spectrum pair already instantiates the depth/radius tradeoff on the 5-ring: identical complete labeled cut spectra and product-local-unitary boundary tensors, different intrinsic causal radii (`1` vs `2` at ring size 5; asymptotically `1` vs `floor((n−1)/2)` fixed-layout and `floor((n−1)/3)` layout-minimized; see `manuscript_cellular_spacetime.md`, Theorems 3.2, 3.4, 3.6). This is a stronger non-identifiability than finite transition-graph collisions: even rich boundary/static data can conceal different causal realizations.
- If an observer sees every intermediate global configuration with a tick label, the two presentations are distinguishable. If the observer sees only initial/final states, or only a coarse causal depth, or allows arbitrary time rescaling/stuttering, they are not. Hence the tick count is presentation-relative; the intrinsic candidate is causal dependency depth (rank) or the event partial order, not absolute tick count.

### 2.6 Asynchrony: schedule-dependent causal organization (exact small systems)

Define a single-site asynchronous update `U_i` on a ring configuration `x` by setting only cell `i` to `f(x_{i−1},x_i,x_{i+1})` using the current configuration. A sequence of site choices is a schedule; a full random sweep updates one uniformly chosen site per step (Fatès’s fully asynchronous scheme [L3]); a fixed permutation sweep updates each site exactly once in a chosen order.

Exact enumeration on `C_4` (16 states, 24 site permutations):

| initial state | rule | synchronous orbit | asynchronous reachable states | distinct one-sweep endpoints (orders out of 24) |
|---|---:|---|---:|---|
| `0001` | 90 | `0001→1010→0000`; transient 2, period 1 | 15/16 | 5: `0000`(8), `0111`(3), `1010`(6), `1011`(4), `1101`(3) |
| `0001` | 150 | `0001↔1011`; period 2 | 12/16 | 8 |
| `0001` | 110 | `0001→1001→1101→0111→1101`; period 2 | 9/16 | 4 |
| `0001` | 184 | `0001→0010→0100→1000→0001`; period 4 | 5/16 | 4: `0000`(12), `0011`(4), `0111`(5), `1111`(3) |

On `C_5` from `00001`: Rule 90 synchronous orbit length 4 (`00001→10010→01100→11110` then cycle) reaches 31/32 states asynchronously; Rule 150 reaches 20/32; Rule 110 reaches 15/32; Rule 184 reaches 6/32.

Further exact facts for `C_4`, `x_0=0001`:

- **Rule 90**: for the fixed sweep order `(1,0,3,2)` the endpoint is `1011`, and repeating that sweep yields a 7-cycle; the other 20 of 24 orders eventually reach the fixed point `0000`. Synchronous Rule 90 from `0001` reaches `0000` in two ticks. Thus schedule choice changes whether the system settles or cycles.
- **Rule 184**: repeated fixed sweeps send `0000→0000` and `0011,0111,1111 → 1111`. Of 24 orders, 12 eventually reach all-zero and 12 eventually reach all-one; no one-sweep endpoint equals the synchronous successor `0010`.
- **Fixed points are schedule-independent**: a configuration is fixed for synchronous update iff every cell is passive, which is equivalent to every single-site update leaving it unchanged. This general equivalence means the fixed-point set is a genuine O3 invariant, while transients/attractors/reachability are not. Fatès 2020 states the same fact for fully asynchronous ECA [L3].
- **Asynchrony is not a single rule.** A fair random schedule defines a Markov chain; a fixed sweep defines a block-sequential deterministic map; arbitrary finite schedules define a transition relation/reachability set; concurrency-theoretic “asynchronous cellular automata” over pomsets/DAGs (Zielonka; Bollig [L12]) are a different formalism (automata reading event DAGs, not cells asynchronously updated on a spatial ring). These must not be conflated.
- **Causal invariance vs confluence.** Wolfram’s programmatic notions distinguish update-order independence of the *causal graph* (causal invariance, “potentially” relativistic) from convergence to the same state (confluence) [L13]. Our exact examples show both can fail or hold independently: Rule 184 schedules both converge to states and differ; Rule 90 schedules can yield different attractors. In general, same terminal state does not imply same causal history, and same causal graph need not imply same state semantics unless the state is reconstructed from the graph.

---

## 3. Equivalence of rules, geometries, update mechanisms, and causal organizations

### 3.1 A stratified equivalence hierarchy

| level | name | definition (sketch) | examples / preserved invariants |
|---|---|---|---|
| E0 | presentation equality | same `(A,V,G,D,f,σ)` | everything |
| E1 | local symmetry | cell-graph automorphism (translation/reflection/dilation) + alphabet relabeling + compatible schedule changes | for ECA, `{id,R,C,RC}` gives 88 orbits; preserves local rule up to geometry |
| E2 | global-map conjugacy | bijection `φ: A^V → A^{V'}` with `φF=F'φ` (arbitrary state permutation, not necessarily local) | finite: functional-digraph isomorphism; preserves cycle lengths, basin tree shapes, number of periodic points, entropy for infinite systems |
| E3 | topological / symbolic conjugacy | homeomorphism/conjugacy of full-shift dynamical systems; **strong** if shift-commuting, **weak** otherwise | Epperlein: 83 strong/weak? (paper result: 83 up to topological conjugacy; strong conjugacy allows CA/reflection); preserves periodic point structure, entropy; conjugacy/factor/subsystem undecidable in general [L4,L5] |
| E4 | causal / event-structure equivalence | same causal support poset, same effective influence relation, or same event structure/localizable causal law | coarser than dynamics: Rules 150 and 110 have identical full-support syntactic poset but different dynamics; dependency support alone does not determine transition graph |
| E5 | simulation / universality equivalence | space-time rescaling + encoding `α,β` with `F^n = β G^{τn} α` (Ollinger intrinsic universality; Durand-Lose block simulation) | does not preserve cell count, radius, tick count, geometry; rule 110 Turing-universal but not automatically intrinsically universal; universal CA can simulate others with hidden overhead |

### 3.2 What equivalence preserves and what it loses

- **E1 (symmetry)** preserves the “same local rule on the same geometry” intuition but not absolute coordinates; for ECA, `R` and `C` generate 88 classes. Our functional-graph classes `82,82,85` are strictly coarser for `n=4,5,6`, so E2 identifies rules from different E1 orbits (explicit Rule 10/34 witness). Epperlein’s 83 topological-conjugacy classes of bi-infinite ECA are a still different equivalence: shift-commuting/non-shift-commuting homeomorphisms, not finite-ring functional graphs. A finite-ring isomorphism can arise from small-size coincidences and does not imply infinite-lattice conjugacy; conversely an infinite-lattice weak conjugacy may require nonlocal state relabeling that fails on a finite ring (`W15/W170` via alternating flips requires even ring length).
- **E2 (global conjugacy)** preserves only unlabeled transition structure. It does not preserve locality, radius, dependency graph, or causal cost. Any finite function can be conjugated arbitrarily; many different CA local rules can produce isomorphic functional graphs (our census). In the infinite shift, topological conjugacy does preserve entropy and periodic-point structure [L4,L5], which is why Epperlein can distinguish 83 classes—but decidability fails in general [L5].
- **E3 (causal support)** is a projection of the presentation, not of the global map unless a local factorization is assumed. It preserves the dependency digraph/cone and thus bounds effective influence and minimal one-layer radius (inherited Theorem 3.4). It loses the Boolean function values; many rules share full support, with different dynamics (Rules 150 vs 110) and different effective influence (linear cancellations vs nonlinear context dependence). For a clock-free program, the event structure (reads/writes/causal order) is a better primitive than a supplied adjacency matrix, but it must be declared as an additional structure, not claimed as uniquely recovered.
- **E4 (causal/event equivalence)** could be defined operationally as equality of sets of event posets/languages; in practice different formalisms (trace theory, pomsets, causal graph dynamics, event structures) make different identifications. Arrighi–Dowek causal graph dynamics is a principled way to let the graph itself evolve while retaining bounded-speed causality: their Theorem 3.1 states causality iff localizable, Theorem 4.1 gives composability, Theorem 5.1 characterizes continuity/causality in the finite alphabet case, and Theorem 6.1 gives stability under inversion [L10]. Their framework still postulates synchronous discrete steps and isomorphism-invariance; it does not derive spacetime geometry or gravity.
- **E5 (simulation/universality)** loses supplied dimensions and clock rate by design: a `d`-dimensional reversible CA of radius `r` can be represented by a reversible block CA (R-BCA) with `d+1` block partitions and block width `3(d+1)r`, in real time, by Durand-Lose Theorem 7 [L9]. The representation uses an enlarged intermediate state encoding (`S^2`-type states with markers), and its construction requires an effective inverse; for `d>1` the inverse’s complexity cannot be bounded by any computable function because reversibility is undecidable. This is exact evidence that “the same computation” can live in different geometries, partition schedules, and state alphabets with hidden overhead.
- **Turing universality is weaker than intrinsic universality.** Rule 110 can simulate a universal cyclic tag system (Cook 2004; prediction P-complete with `t` unary, Neary–Woods 2006) [prior corpus; L20?]. Intrinsic universality requires uniform simulation of any CA under space-time rescaling and local encoding (Ollinger [L18]); Goles et al. show intrinsically universal CA has maximal communication complexity and linear CAs including 90,102,170 are not intrinsically universal [prior corpus]. Universality therefore does not identify a unique geometry/time and can conceal significant spatial/temporal rescaling and encoding overhead.

### 3.3 Geometry equivalence and small-arena degeneracies

- On `C_2`, the left and right neighbors coincide, so the 256 ECA rules collapse to 16 distinct global maps; 64 rule labels induce bijections but only 4 distinct bijections. On `C_3`, the radius-one window is the whole ring; on `C_4`, wrap-around creates coincidences between offsets; on `C_5`, Rule 150’s inverse mask is radius 2. Any inference of “the geometry” from tiny rings must control these degeneracies.
- Constant/identity/complement rules realize identical global maps on non-isomorphic graphs with the same number of cells (ring vs path vs complete graph). Therefore **no general theorem can recover `G` from the global transition graph without assumptions on the local rule/neighborhood or intervention access.**
- Conversely, if the dependency digraph is `C_n` with a nondegenerate rule, the only graph automorphisms are dihedral (or cyclic for directed one-sided dependencies); the geometry is recovered as a cycle metric up to those automorphisms. If the rule ignores edges, the automorphism group can be the full symmetric group.
- On product geometries, the inherited cone theorem gives a further constraint: for a `d`-dimensional torus with box radii `u_s`, after layers `u_1...u_s` dependencies lie in the Minkowski box `B(Σ_s)`, so the causal cone volume is `∏_i(2Σ_i+1)`; a single `d`-box layer is strictly more expensive than `d` axis layers for `d≥2`, `rho_i≥1` (`∏(2rho_i+1) > 2Σrho_i+d`) [inherited Theorem 5.1]. Thus “dimension” and “radius per axis” are themselves presentation-dependent coordinates; only the cone growth/volume invariants can be candidates for derivation.

### 3.4 Update-mechanism equivalence

- **Synchronous vs block-sequential:** A synchronous step is not equivalent to any in-place single-site sweep in general (Rule 184 exact counterexample: no one-sweep endpoint equals the synchronous successor). It is equivalent to a two-phase “read/compute all from snapshot into buffer, then swap/commit” protocol; the swap is a global synchronization event and the buffer doubles state. This makes the global tick a *resource*, not a derived relation.
- **Synchronous vs asynchronous semantics:** The asynchronous relation is not a function; it is a transition system or a family of deterministic maps indexed by schedules. Under fair random schedules it becomes a Markov chain; under fixed sweeps it is a block-sequential CA; under all finite schedules it is the set of reachable states. These notions have different invariants (fixed points same; attractors/reachability different). Fatès 2014 emphasizes that there is no agreed definition of asynchronism and that changing the schedule can change behavior qualitatively [L2]; Fatès 2020 gives exact convergence classes for all 256 ECAs under fully asynchronous ring updates [L3].
- **Synchronous vs reversible block CA:** Toffoli–Margolus block CA alternates partitions; each block update is a permutation, and reversing time requires reversing the partition schedule and applying inverse permutations (Lemma 2 in Durand-Lose 2001 [L9]; Toffoli–Margolus 1990 [L8]). The alternating phase (which partition is active) is a supplied clock parity/hidden state; forgetting it requires encoding phase in the state or accepting a two-step full-period map. Reversibility is also distinct from time-reversal invariance: Toffoli–Margolus distinguish “invertible” (unique predecessor) from “invariant under time reversal” (isomorphic to inverse) [L8, footnote #2]. An arrow of time in a reversible CA therefore cannot be inferred from invertibility alone; it requires an orientation or coarse-graining assumption.

---

## 4. Concrete exact small-system laboratory (what was run)

All computations below were run with Python 3 using exact integers/bit operations and exhaustive finite enumeration; no floating point, no random sampling, no third-party libraries. These are **finite exact certificates**, not proofs about infinite lattices. The inlined code in §7 reproduces them. (No files other than this memo were written; scripts were stdin heredocs.)

### 4.1 Experiments and outputs

1. **Dependency census and graph automorphism groups** (`n=5,6`):
   - Output: `{∅:2, {−1}:2, {0}:2, {+1}:2, {−1,0}:10, {−1,+1}:10, {0,+1}:10, full:218}`.
   - Automorphism sizes: `120/5/10` at `n=5` and `720/6/12` at `n=6` for trivial/one-sided/symmetric-full classes.
2. **Functional-digraph canonicalization** (`n=2..6`):
   - Counts as in §2.3 table; exact cycle+rooted-tree canonical form; verified explicit conjugacy witnesses `P_10→34` (`n=5`) and `P_15→170` (`n=4`).
   - R/C symmetry orbits: exactly `88`, orbit sizes only `1` or `4` in the distribution top (88 total).
3. **Reversibility census** (`n=2..10`):
   - Counts `64,36,8,16,6,16,8,14,8`; lists as in §2.3; specific rules 45/105/150/184 checked across `n=2..10`.
4. **Synchronous vs asynchronous reachability and one-sweep order sensitivity** (`n=4,5`):
   - Results in §2.6 table; exact fixed-point lists for `n=4`: Rule 90 `{0000}`, Rule 150 `{0000,0101,1010,1111}`, Rule 110 `{0000}`, Rule 184 `{0000,1111}`, shift rules `{0000,1111}`.
   - Rule 90 `C_4`: 24 orders → 5 endpoints; endpoint `1011` under fixed order `(1,0,3,2)` gives a 7-cycle; 20 orders reach `0000`.
   - Rule 184 `C_4`: 24 orders → endpoints `0000`(12),`0011`(4),`0111`(5),`1111`(3); repeated sweeps lead 12 orders to all-zero and 12 to all-one.
5. **Syntactic event posets** (`n=4,5`, `T=2`):
   - Comparable-pair and linear-extension counts in §2.4; height/width same for all support shapes; Rule 150 and 110 identical.
6. **Single-cell perturbation influence** (`C_7`, `T=1,2`):
   - Rule 90 actual offsets `{±1}` then `{±2}`; Rule 150 `{−1,0,+1}` then `{−2,0,+2}`; Rule 110 context counts `96/128,96/128,32/128`; Rule 170/240 single directed offset.
7. **Depth–radius tradeoff** (`C_5,6,7`, all states):
   - Exact equalities `F_90^2 = mask{±2}` and `F_150^2 = mask{0,±2}`; `F^2` radius distribution on `C_7`: `{0:8, 1:10, 2:238}`; full support 174.
8. **R/C orbit vs functional-graph class joint census** (`n=5`):
   - `91` distinct `(functional-graph class, dependency-set)` joint classes; multiplicity range `1..8`; functional-graph class of 8 rules `{10,34,48,80,175,187,243,245}` spans two R/C orbits and three dependency-set types.

### 4.2 What these experiments do and do not establish

- They establish exact finite facts about the declared ECA-on-ring model and the declared synchronous/asynchronous rules.
- They do **not** establish impossibility for infinite CAs, nor classify all geometries; they illustrate mechanisms with independently replayable certificates.
- The n=2, n=3, n=4 small-ring coincidences (left=right, wrap-around, whole-ring neighborhood) are features of finite presentation, not general laws; any extrapolation must be checked for `n→∞`.

---

## 5. How to distinguish supplied vs derived geometry and time

The following operational protocol is a **new formulation** [NF] synthesizing the exact results and prior art.

### 5.1 Declare the observational model first

Before asking whether geometry/time is “real” or “derived,” specify:

1. **What is observed:** full labeled states (O1), local interventions (O2), unlabeled transition graph (O3), event traces/schedules (O4), coarse aggregate outputs, or boundary/cut spectra.
2. **What equivalences are allowed:** cell relabelings? state relabelings? arbitrary global-state bijections? time rescaling/stuttering? graph isomorphism? schedule/event-structure equivalence?
3. **What resources are charged:** global clock/barrier, memory/buffering, communication radius, address/initialization, state alphabet size, reversal memory.

A quantity is **derived** only if it is invariant across all presentations consistent with the chosen observations and allowed equivalences; otherwise it is **supplied** by the presentation.

### 5.2 Practical tests

| question | test | outcome / exact certificate |
|---|---|---|
| Is adjacency recoverable? | Under O2, flip each cell/input and record which outputs change over all contexts; compute `Dep(f)` and dependency digraph `G_D`. | Recoverable only up to `Aut(G_D)`: `n!` for trivial rules, `n` for one-sided, `2n` for full symmetric ring rules. No geometry for constant/identity/complement. |
| Is the ring/arena geometry unique? | Check whether an alternative graph `G'` with a (possibly different) rule/schedule yields the same observed transition graph or traces. | Constant/identity rules: any `n`-cell graph works. Rule 10 vs 34 on `C_5`: different dependency geometry, same unlabeled functional graph (explicit P). |
| Is the tick/global time derived? | Reconstruct event causal poset from read/write dependencies; compute rank/height and linear extensions. Ask whether a total layer order is definable from the partial order. | Synchronous tick is a supplied barrier/totalization; within-layer events are incomparable. Height/width can match across different supports; Rule 150 and 110 share poset yet differ dynamically. |
| Is depth/space resolution intrinsic? | Search for two presentations with different `(tau, R)` realizing the same global map; compare intermediate observations. | `F_90^2` and `F_150^2` equal one radius-2 layer on `C_5,6,7`; same map, different tick/radius. If only endpoints or coarse depth are observed, unidentifiable. |
| Is the update schedule observable? | Hold rule fixed, vary asynchronous order; compare reachable sets, attractors, causal histories. | `C_4` Rule 184: sync 4-cycle vs async reach 5/16, 12/12 split between 0000 and1111; Rule 90: 5 endpoints, one 7-cycle. Fixed points same under all schedules. |
| Is a local rule reversible? | Test bijectivity of global map on the actual finite arena; distinguish finite-ring bijection from bi-infinite reversibility. | Rule 150 bijective for `3∤n` in checked range, not for 3|n; Rule 45 odd n only; Rule 184 only n=2,3. |
| Is universal computation forcing a geometry? | Compare intrinsic universality under space-time rescaling vs Turing universality; check encoding overhead/communication complexity. | Rule 110 weak/Turing universal; intrinsic universality is stronger and excludes linear CAs; reversible CA simulated by block CA with `d+1` partitions and state overhead. |
| Is a coarse-grained macro-CA the same universe? | Ask for block map/renormalization commuting with dynamics; compare fine and coarse state spaces. | Israeli–Goldenfeld coarse-graining yields local macro-CA for 240/256 ECA (prior audit), but macro-rule need not determine micro-geometry; universality can coexist with predictable macros. |

### 5.3 Decision rule

- **Derived geometry:** only equivalence-class invariants such as `Aut(G_D)`-quotient of the dependency graph, effective influence cone growth, cone/communication bounds, graph-invariant causal indices, or a graph dynamics law invariant under isomorphism. Absolute coordinates, port ordering beyond automorphism, and supplied dimension labels are not derived.
- **Derived time:** only a causal partial order or its rank/causal-depth invariants, plus operational clocks/communication-round lower bounds that can be recovered from event traces. The synchronous tick number, total order, and partition-phase parity are supplied or must be charged as resources.
- **Speculation caution:** identifying the causal partial order with physical spacetime (causal sets, Wolfram causal graphs, ’t Hooft CA interpretation) is a further hypothesis, not a consequence of CA equivalence [L13,L14,L15]. Finite CA experiments can demonstrate mechanisms and non-identifiability; they do not establish emergent Lorentzian geometry.

---

## 6. Prior-art ledger (with exact URLs, versions, caveats)

### 6.1 CA equivalence, classification, undecidability

- **Epperlein, “Classification of Elementary Cellular Automata up to Topological Conjugacy,” AUTOMATA 2015, pp. 99–112.** DOI `10.1007/978-3-662-47221-7_8`; CRIS record `https://cris.bgu.ac.il/en/publications/classification-of-elementary-cellular-automata-up-to-topological-/`; talk PDF fetched `https://math.utu.fi/automata2015/wp-content/uploads/sites/5/2015/06/talk-automata-2015.pdf` (36 pp). **[Lit + talk inspection]** Exact headline: “Exactly 83 equivalence classes up to topological conjugacy” (p.35); strong conjugacy = CA or CA composed with reflection (p.5); only CA conjugate to shift σ are σ and σ^{-1}; W170=σ and W15=σ∘ν conjugate but not strongly conjugate via flipping every second bit (p.31); bipermutive CAs W90, W105, W150 conjugate to one-sided full shift on `|A|^{2r}` symbols (Kurka–Nasu, p.32). **Caveat:** exact theorem numbers are not numbered in the slides; the peer-reviewed paper text was not fetched (CRIS page 403), so cite the 83-class count as confirmed by abstract + slides.
- **Jalonen & Kari, “Conjugacy of one-dimensional one-sided cellular automata is undecidable,” arXiv:1710.08111v1** (submitted 23 Oct 2017; 12 pages; accepted SOFSEM 2018), `https://arxiv.org/abs/1710.08111` and HTML `https://arxiv.org/html/1710.08111v1`. **[Lit]** Theorem 2 (p.3): sets (i) pairs with `h(F)>h(G)` and (ii) strongly conjugate zero-entropy pairs are recursively inseparable. Corollary 1: conjugacy, factor, subsystem are undecidable in strong and weak variants, one-sided and two-sided. §1 states: 1D surjectivity/injectivity (thus reversibility) decidable, undecidable in higher dimensions; nilpotency and equicontinuity undecidable in 1D and higher. **Caveat:** this paper proves undecidability of general conjugacy; it does not contradict the finite ECA 83-class table, which is a restricted finite rule set.
- **Jalonen, arXiv:1906.00796v1 (2019)**, `https://arxiv.org/abs/1906.00796`. **[Lit abstract]** Extends the same undecidability results to reversible two-dimensional CAs. **Caveat:** arXiv admin note says text overlaps arXiv:1710.08111; inspect if using for a load-bearing 2D reversible claim.
- **Kari, “Reversibility of 2D cellular automata is undecidable,” Physica D 45(1–3):379–385 (1990)**; ScienceDirect `https://www.sciencedirect.com/science/article/pii/016727899090195U` (abstract page; PDF 403). **Kari, “Reversibility and surjectivity problems of cellular automata,” J. Comput. Syst. Sci. 48(1):149–182 (1994)**; **Kari, “The nilpotency problem of one-dimensional cellular automata,” SIAM J. Comput. 21(3) (1992)**; **Kari, “Rice’s theorem for the limit sets of cellular automata,” Theoret. Comput. Sci. 127(2):229–254 (1994)**. **[Lit-metadata/indirect]** Bibliographic data verified via search results and reference lists of Durand-Lose [L9] and Toffoli–Margolus [L8]; exact theorem numbers in primary Kari PDFs were not inspected (publisher 403). Statements used (1D decidable, ≥2D undecidable; nilpotency/limit-set Rice theorem) are also stated in Jalonen–Kari §1 [L5].
- **Amoroso & Patt, “Decision procedure for surjectivity and injectivity of parallel maps for tessellation structures,” J. Comput. Syst. Sci. 6:448–464 (1972).** **[Lit-metadata via Durand-Lose ref [AP72]]** Decidability of 1D surjectivity/injectivity. Primary PDF not fetched.
- **Curtis–Hedlund–Lyndon theorem** (CA = continuous shift-commuting maps): standard; stated in Jalonen–Kari §2 and Epperlein p.2 [L4,L5]. **[Lit]**
- **88 ECA symmetry classes** (reflection + complement): Fatès 2020 p.4 explicitly states the 256 rules split into 88 non-equivalent classes under reflection and conjugation [L3]; our exact `{id,R,C,RC}` orbit computation reproduces `88`. **[Lit + Exp]**
- **Israeli & Goldenfeld, “Coarse-graining of cellular automata, emergence, and the predictability of complex systems,” arXiv:nlin/0508033v1, Phys. Rev. E 73:026203 (2006)**, `https://arxiv.org/abs/nlin/0508033`. **[Lit abstract + prior corpus audit]** Local coarse-grained CA descriptions; exact prior audit in `sources.md` records 240/256 ECA coarse-grained and 16 failures; used as prior for renormalization/coarse-graining, not as identity of micro/macro universes.
- **Rule 110 / universality:** Cook’s Wolfram Prize proof (2004) and Neary–Woods, “P-completeness of cellular automaton Rule 110” (BCRI-04-06; `https://dna.hamilton.ie/assets/dw/NearyWoodsBCRI-04-06.pdf`) **[Lit-metadata/prior corpus]**; prior corpus records Neary–Woods Theorem 1 as logspace-complete for P with `t` in unary and Cook’s cyclic-tag emulation. **Caveat:** universality is computational simulation, not intrinsic universality; Ollinger, “Intrinsically Universal Cellular Automata,” arXiv:0906.3213v1, EPTCS 1:199–204 (2009), `https://arxiv.org/abs/0906.3213` distinguishes them. Goles et al., arXiv:0912.1777v4, `https://arxiv.org/abs/0912.1777` shows intrinsically universal CA has maximal communication complexity and linear CAs including 90,102,170 are not intrinsically universal (prior corpus).
- **Inverse rule/neighborhood inference:** Elser, “Reconstructing cellular automata rules from observations at nonconsecutive times,” arXiv:2012.02179v2, Phys. Rev. E 104:034301 (2021), `https://arxiv.org/abs/2012.02179`: constraint-projection reconstruction of rule and unobserved intermediate states from one data item; unique reconstruction requires initial state large enough to contain all input patterns; 1D binary up to `n=6` inputs. **[Lit abstract]** Zhao & Billings, “Neighborhood detection using mutual information for the identification of cellular automata” (2006) **[Lit-metadata/search only]**; “Observability and reconstructibility of bounded cellular automata,” Int. J. Syst. Sci. (2022), DOI `10.1080/00207721.2022.2064556` **[abstract only]**. Caveat: statistical/inverse reconstruction literature does not address causal realization-coset geometry in our sense.

### 6.2 Causal structure, distributed time, causal graph dynamics

- **Lamport, “Time, Clocks, and the Ordering of Events in a Distributed System,” Commun. ACM 21(7):558–565 (1978), DOI `10.1145/359545.359563`.** PDF fetched from `https://www.cs.uky.edu/~manivann/cs570/Lamport.pdf` (8 pp) **[Lit]**. Exact Definition (p.559): `→` is smallest relation with (1) same-process order, (2) send→receive, (3) transitivity; irreflexive partial order; concurrent if neither `a→b` nor `b→a`. Clock Condition: `a→b ⇒ C(a)<C(b)`; converse cannot be expected; total order extension is not unique. Used as primary prior art for causal partial order vs supplied total clock.
- **Arrighi & Dowek, “Causal graph dynamics,” arXiv:1202.1098v3 (2012), Information and Computation 223:78–93 (2013)**, `https://arxiv.org/abs/1202.1098`. **[Lit HTML inspection]** Definition 9 (causality = uniform continuity + bounded out-degree/antecedent bound); Theorem 3.1 (Structure): causal iff localizable; Theorem 4.1 (Composability); Theorem 5.1 (Continuity and causality, finite alphabet/edge labels); Theorem 6.1 (Causal, invertible, reversible; finite case inverse causal). **Caveat:** this is a mathematical framework for synchronous time-varying graphs, not a derivation of spacetime geometry/gravity.
- **Arrighi, Nesme & Werner, “Unitarity plus causality implies localizability,” arXiv:0711.3975v3 (2009/2011)**, `https://arxiv.org/abs/0711.3975` (abstract fetched). **[Lit]** On a fixed countable graph with one quantum system per node, a unitary global evolution with causal speed bound one graph edge per iteration can be implemented as a local quantum circuit; takes QCA as example. **Caveat:** underlying graph and discrete iteration are assumed, not derived.
- **Bollig, “On the Expressiveness of Asynchronous Cellular Automata,” FCT 2005, LNCS 3623**, PDF `https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/Bol-fct05.pdf` **[Lit]**. ACAs over pomsets/DAGs without autoconcurrency; original ACA by Zielonka in Mazurkiewicz traces; expressive equivalence to existential MSO with types; caveat: this is concurrency-theoretic event-DAG acceptance, **not** the same as spatial CA with asynchronous single-site updates (§2.6).
- **Wolfram Physics Project, “Appendix: Graph Types” and “Causal Invariance,”** `https://wolframphysics.org/technical-introduction/additional-material/appendix-graph-types/index.html` and `https://www.wolframphysics.org/technical-introduction/the-updating-process-in-our-models/causal-invariance/` (fetched). **[Spec/programmatic]** Causal graphs and causal invariance are explicitly presented as “potentially” representing light cones/spacetime; hyperbolic hypergraphs “potentially” approximate space; research program, not established physics.
- **Wolfram, A New Kind of Science (2002), online pages 486, 497** (time/causal networks; event-driven models without global clock): prior corpus `sources/round11_sources.md` R11-S02 records direct page inspection; book exposition, not theorem-numbered. **[Lit-metadata / programmatic]**
- **Surya, “The causal set approach to quantum gravity,” Living Reviews in Relativity 22:1 (2019), DOI `10.1007/s41114-019-0023-1`, arXiv:1903.11544v2**, `https://arxiv.org/abs/1903.11544`. **[Lit abstract]** Causal sets are locally finite posets; partial order is proto-causality, local finiteness encodes discreteness; continuum finite-volume regions contain finite elements; Lorentz invariance in continuum approximation. **Caveat:** not CA; used only as an analogy/contrast: causal-set theory makes order fundamental, whereas standard CA supplies lattice and clock.
- **’t Hooft, “The Cellular Automaton Interpretation of Quantum Mechanics,” arXiv:1405.1548v3 (2015), 259 pp**, `https://arxiv.org/abs/1405.1548`. **[Spec]** Book-length interpretation proposal (“quantum mechanics as a tool,” classical core, superdeterminism, collapse/measurement discussion); no theorem establishing emergent geometry; cite only as speculative context.

### 6.3 Reversible cellular automata

- **Toffoli & Margolus, “Invertible cellular automata: A review,” Physica D 45:229–253 (1990),** PDF fetched `https://people.csail.mit.edu/nhm/ica.pdf` **[Lit]**. Definitions (indefinitely extended network of identical, uniformly interconnected, synchronously clocked cells; lattice = space); invertibility = global map bijective; footnote #2 distinguishes invertibility from time-reversal invariance; Lemma 4.1 (Richardson): inverse of invertible CA is a CA; Lemma 4.2 effective inverse verification; Theorem 4.3 invertible CAs recursively enumerable.
- **Margolus, “Physics-like models of computation,” Physica D 10:81–95 (1984)** (search/Toffoli–Margolus ref); block CA/billiard-ball model; **[Lit-metadata]**. 
- **Durand-Lose, “Representing Reversible Cellular Automata with Reversible Block Cellular Automata,” DMTCS Proceedings AA (DM-CCG 2001):145–154, DOI `10.46298/dmtcs.2297`, HAL `hal-01182977v1`**, PDF fetched `https://hal.science/hal-01182977v1/document` **[Lit]**. Exact Theorem 7: any `d`-dimensional reversible CA of radius `r` can be expressed as composition of `d+1` block permutations of width `3(d+1)r` with same block permutation `e`, or as a reversible block CA with `d+1` partitions; origins `0,3r,6r,...,3dr`; state encoding in intermediate configurations; linear-time/real-time simulation; construction needs effective inverse; complexity unbounded in `d>1` because reversibility undecidable. Also cites Kari [Kar94], Amoroso–Patt [AP72], Toffoli–Margolus conjecture [TM90, Conj. 8-1].
- **Morita, reversible computing/CA surveys and universal RCA constructions:** K. Morita, “Reversible computing and cellular automata — A survey,” Theoret. Comput. Sci. (2008), `https://www.sciencedirect.com/science/article/pii/S030439750800100X`; “Universality Issues in Reversible Computing Systems and Cellular Automata” (2010), `https://www.sciencedirect.com/science/article/pii/S1571066110000174`; 16-state 2D and 8-state triangular universal RCAs; 1D number-conserving universal RCA. **[Lit-metadata/search-level]** Exact theorem numbers not inspected; use as existence/prior-art pointers only.
- **Bennett, “Logical reversibility of computation,” IBM J. Res. Dev. 6:525–532 (1973)**; URL `https://www.cs.princeton.edu/courses/archive/fall06/cos576/papers/bennett73.html`; reversible embedding `(x,0)↦(x,f(x))` retains input/history; later time-space tradeoffs. **[Lit-metadata/standard]** Used for the general phenomenon that reversibility costs memory/history; not a CA theorem.
- **Kari undecidability** as in §6.1: reversibility undecidable in 2D+ while decidable in 1D; exact citations/caveats there.

### 6.4 Asynchronous CA

- **Fatès, “A guided tour of asynchronous cellular automata,” arXiv:1406.0792v2 (2014), J. Cellular Automata 9(5–6):387–416**, PDF fetched `https://arxiv.org/pdf/1406.0792` **[Lit]**. Definitions: fully asynchronous (one uniformly random cell per step), α-asynchronous (each cell updates with probability α), random sweeps, fixed sweeps, sequential ordered, step-driven vs time-driven, non-deterministic vs stochastic; explicit p.2 quote: synchronous update “implies a strong simultaneity: cells need to gather simultaneously the state of their neighbours, they need to process this information simultaneously, the transitions have to occur in a single time step”; p.5: “there is no agreement on how this word should defined” and open questions on equivalence of updating schemes; p.6–7: Ingerson–Buvel, Schönfisch–de Roos, Fatès–Morvan show update scheme alters qualitative behavior.
- **Fatès, “A tutorial on elementary cellular automata with fully asynchronous updating: General properties and convergence dynamics,” Natural Computing 19(1):179–197 (2020), DOI `10.1007/s11047-020-09782-7`, HAL `hal-02400792`**, PDF fetched `https://inria.hal.science/hal-02400792/file/tutorial-Fates-AsynchECA-2020-hal-NaCo.pdf` **[Lit]**. Ring `n≥3`; fully asynchronous one cell uniformly random per step; fixed points = no active cell, independent of synchronous/asynchronous scheme (p.3); 88 equivalence classes under reflection/conjugation (p.4); convergence scaling classes logarithmic/linear/quadratic/exponential/non-converging.
- **US EPA? no.** For concurrency-theoretic ACAs see Bollig [L12] above.

---

## 7. Reproduction appendix (inline exact Python)

The following self-contained Python 3 script (stdlib only, exact integer/bit arithmetic) reproduces the main exact certificates in this memo. Outputs quoted above were produced by these routines; no floating point or random choices are used.

```python
from collections import Counter, defaultdict, deque
from itertools import permutations
from functools import lru_cache

def eca_bit(r, l, c, rr):
    return (r >> ((l << 2) | (c << 1) | rr)) & 1

def step_sync(r, n, x):
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        rr = (x >> ((i + 1) % n)) & 1
        if eca_bit(r, l, c, rr):
            y |= 1 << i
    return y

def dep_set(r):
    d = set()
    for idx, off in [(0, -1), (1, 0), (2, 1)]:
        for pat in range(8):
            v = [(pat >> 2) & 1, (pat >> 1) & 1, pat & 1]
            v1 = v[:]; v1[idx] ^= 1
            if eca_bit(r, *v) != eca_bit(r, *v1):
                d.add(off); break
    return frozenset(d)

def canon_fgraph(F):
    N = len(F)
    rev = [[] for _ in range(N)]; indeg = [0] * N
    for u, v in enumerate(F):
        rev[v].append(u); indeg[v] += 1
    q = deque(i for i in range(N) if indeg[i] == 0)
    removed = [False] * N
    while q:
        u = q.popleft(); removed[u] = True
        v = F[u]; indeg[v] -= 1
        if indeg[v] == 0: q.append(v)
    cyc = [not removed[i] for i in range(N)]
    memo = {}
    def tc(u):
        if u not in memo:
            memo[u] = tuple(sorted(tc(w) for w in rev[u] if not cyc[w]))
        return memo[u]
    seen = [False] * N; comps = []
    for i in range(N):
        if cyc[i] and not seen[i]:
            c = []; u = i
            while not seen[u]:
                seen[u] = True; c.append(u); u = F[u]
            seq = tuple(tc(u) for u in c); L = len(seq)
            comps.append(min(seq[k:] + seq[:k] for k in range(L)))
    comps.sort()
    return tuple(comps)

def ring_map(r, n):
    return [step_sync(r, n, x) for x in range(1 << n)]

# dependency census
print(Counter(dep_set(r) for r in range(256)))

# functional-graph classes / reversible counts
for n in range(2, 7):
    maps = {tuple(ring_map(r, n)): [] for r in range(256)}
    for r in range(256):
        F = ring_map(r, n)
        maps[tuple(F)].append(r)
    classes = defaultdict(list)
    for F, rs in maps.items():
        classes[canon_fgraph(list(F))].extend(rs)
    rev = [r for r in range(256) if len(set(ring_map(r, n))) == (1 << n)]
    print(n, len(maps), len(classes), len(rev), rev[:8])

# reversibility by rule/n
for r in [45, 105, 150, 184]:
    print(r, [n for n in range(2, 11)
              if len(set(ring_map(r, n))) == (1 << n)])

# async one-sweep endpoints and reachability (example C4 rule 184 x0=0001)
def step_site(r, n, x, i):
    l = (x >> ((i - 1) % n)) & 1; c = (x >> i) & 1
    rr = (x >> ((i + 1) % n)) & 1
    b = eca_bit(r, l, c, rr)
    return (x & ~(1 << i)) | (b << i)

def sweep_endpoints(r, n, x0):
    out = Counter()
    for p in permutations(range(n)):
        x = x0
        for i in p: x = step_site(r, n, x, i)
        out[x] += 1
    return out

def async_reach(r, n, x0):
    seen = {x0}; q = deque([x0])
    while q:
        x = q.popleft()
        for i in range(n):
            y = step_site(r, n, x, i)
            if y not in seen:
                seen.add(y); q.append(y)
    return seen

# poset linear extensions for layered synchronous dependency DAG
def poset_stats(r, n, T):
    dep = dep_set(r)
    ev = [(i, t) for t in range(T + 1) for i in range(n)]
    idx = {e: k for k, e in enumerate(ev)}; N = len(ev)
    pk = [set() for _ in range(N)]
    for t in range(1, T + 1):
        for j in range(n):
            k = idx[(j, t)]
            for off in dep:
                pk[k].add(idx[((j - off) % n, t - 1)])
    reach = [0] * N
    for k in range(N):
        for p in pk[k]:
            reach[k] |= reach[p] | (1 << p)
    full = (1 << N) - 1
    @lru_cache(None)
    def cnt(mask):
        if mask == full: return 1
        return sum(cnt(mask | (1 << k)) for k in range(N)
                   if not (mask >> k) & 1 and (reach[k] & ~mask) == 0)
    return N, sum(bin(r).count('1') for r in reach), cnt(0)

# depth/radius exact equality check for rule 90/150 squared maps
for n in [5, 6, 7]:
    for r, offs in [(90, [-2, 2]), (150, [-2, 0, 2])]:
        F = ring_map(r, n); F2 = [F[F[x]] for x in range(1 << n)]
        single = []
        for x in range(1 << n):
            y = 0
            for i in range(n):
                b = 0
                for o in offs: b ^= (x >> ((i + o) % n)) & 1
                if b: y |= 1 << i
            single.append(y)
        print(n, r, F2 == single)
```

Additional witness checks used the same `ring_map`/`canon_fgraph` code with explicit permutation arrays in §2.3; the arrays `P` satisfy `all(P[F1[x]] == F2[P[x]] for x in range(len(F1)))` and are verified by construction.

**What was inspected vs run.** The finite tables and exact checks above were executed locally via `python3` stdin heredocs on 2026-12-27. Prior-art claims were checked with `web_search`/`fetch_content`/`source_check`; the primary texts actually fetched are listed in §6 (PDFs/HTML/abs pages); items marked metadata/abstract-only were not read in full, and `source_check` returned “unclear” automatic confidence for several claims, so verification was done manually against fetched passages as described.

---

## 8. Synthesis, limits, and open questions

### 8.1 What is established / rediscovered / new here

- **Established literature [Lit]:** CA definitions and Curtis–Lyndon–Hedlund; ECA 88 reflection/complement classes; Epperlein 83 topological-conjugacy classes; Jalonen–Kari undecidability; Kari reversibility/surjectivity/nilpotency/limit-set undecidability; Toffoli–Margolus invertibility and recursive enumerability; Durand-Lose block-permutation representation; Lamport happened-before; Fatès asynchronous update taxonomy and 2020 ECA convergence results; Arrighi–Dowek causal graph dynamics; causal sets/Wolfram/'t Hooft as programmatic/speculative contexts.
- **Independent rediscovery / exact finite verification [RD/Exp]:** ECA dependency-set census and graph automorphism sizes; finite-ring functional-graph class counts for n=2..6 and explicit conjugacy permutations for Rule 10 vs 34 (`C_5`), Rule 15 vs 170 (`C_4`), and Rule 184 schedule split; reversible-by-n census; syntactic event poset comparability/linear-extension counts; Rule 110 context-sensitive perturbation counts; Rule 90/150 squared-map radius-2 equalities and `F^2` radius distribution. Some may overlap the inherited repo’s CA atlases (Round 11/18); no novelty claim is made without ledger comparison.
- **New formulation [NF]:** the supplied/derived decision protocol (§5); observational hierarchy O1–O4; explicit distinction between syntactic dependency support and effective influence; use of finite-ring functional-graph conjugacy to show geometry non-identifiability; depth–radius tradeoff as a clean certificate of supplied clock non-identifiability; equivalence hierarchy E0–E5 and invariant table.
- **Speculation [Spec]:** causal posets as emergent geometry; causal sets/Wolfram causal graphs/’t Hooft interpretation as physical analogies; dimension reconstruction from cone growth across system sizes. These are hypotheses for follow-up, not consequences proved here.

### 8.2 Limits of this memo

1. Finite-ring results certify finite facts; they do not prove asymptotic theorems or undecidability. Small `n` wrap-around creates coincidences (noted n=2,3,4,5).
2. The functional-graph conjugacy counts are for arbitrary global-state permutations; they classify finite dynamical systems, not locality-preserving CA conjugacies. Epperlein’s 83 topological-conjugacy classes and the finite-ring class counts answer different questions.
3. The dependency graph reconstruction assumes O2 intervention access and exact knowledge of rule table/context coverage; with limited/noisy observations, neighborhood/rule inference is statistical and non-identifiability is worse (Elser; Zhao–Billings; observability literature).
4. No Lean formalization was done in this lane; any load-bearing claims selected for Lean need formal statements, nonvacuity checks, and independent statement-correspondence audit.
5. Prior-art checks were bounded searches, not exhaustive literature surveys; absence of a source is not proof of novelty. Several sources are metadata/abstract-only (Kari primary PDFs, Morita details, Zhao–Billings, observability paper); caveats are recorded.
6. The memo does not analyze quantum CA beyond citing Arrighi–Nesme–Werner context; no quantum claims are made.

### 8.3 Open questions / recommended next steps

- **Definition of computational universe:** Is the right object an equivalence class of presentations under E3/E4, or a category with morphisms (simulations, coarse-grainings, causal maps)? Need compare with inverse-realization and tensor-geometry lanes.
- **Canonical causal object:** Given O2 or O4, can we define a canonical event structure/value that is invariant under schedule changes but retains causal depth, rather than the syntactic dependency poset? How do read/write conflicts and double-buffering enter?
- **Geometry inference beyond rings:** Extend the dependency-graph/automorphism and functional-graph collision analysis to 2D tori, non-product graphs, arbitrary degree, and heterogeneous neighborhoods; test whether the inherited 2D cone/axis-layer strict inequality gives observable dimension bounds.
- **Asynchronous causal order and fairness:** Define exact equivalence between schedules; characterize when schedules are confluent, when attractor sets agree, and when causal partial orders differ; connect to causal invariance/confluence and distributed-systems notions (trace theory, event structures).
- **Reversible CA without supplied phase:** Can block-CA partition phase be derived from the event causal structure, or is it a supplied clock? What is the exact resource cost of eliminating it? Relate to Bennett history storage and Durand-Lose state encoding.
- **Nonlinear vs linear causal influence:** Quantify the gap between syntactic cone and effective influence across all 256 ECA and horizons; is there an intrinsic causal structure defined by all state-dependent derivatives (a hypergraph over contexts) that separates Rule 150 from Rule 110?
- **Universality and geometry:** Does intrinsic universality impose lower bounds on causal cone growth/degree/dimension? Does the simulation encoding necessarily hide a supplied spacetime rescaling? (Goles et al. communication complexity is a start.)
- **Observer-relative identifiability:** Add coarse-grained output maps, random initial ensembles, unknown cell labels, and held-out initial states; compare constructive reconstruction vs impossibility certificates.
- **Lean targets:** finite exact statements such as dependency-radius lower bound, `C_n` functional-graph collision certificates, and canonicalization correctness are candidates, but would need independent statement audit and nonvacuity checks.

---

## 9. Acceptance summary

- **Path written:** `notes/nstc_inaugural/approaches/ca_universes.md` only; no other files edited.
- **Key synthesis points for parent:** (1) forgetting coordinates leaves a stratified equivalence problem, not a unique spacetime; (2) local interventions reconstruct dependency digraph only up to `Aut(G_D)`, while global transition graphs collapse different geometries (explicit exact witnesses); (3) syntactic causal cones are upper bounds on effective influence (cancellation/context dependence); (4) synchronous ticks and radius/depth are presentation-relative (exact depth–radius tradeoff), while causal partial order/fixed points are better candidates for derived structure; (5) prior-art anchors are Epperlein 2015, Jalonen–Kari 2017/2019, Kari, Toffoli–Margolus 1990, Durand-Lose 2001, Fatès 2014/2020, Lamport 1978, Arrighi–Dowek 2012/2013, with speculation clearly separated.
- **Residual risks:** finite-ring computation scope; several prior-art items abstract/metadata-only; no Lean; no general classification theorem claimed.
