# F1 — Reconstructing an Elementary Cellular Automaton from Its Spacetime Fabric

*Wave 1, Program F1. Timeboxed independent report, no prior dialectic notes consulted.*

## Orientation record (per `DIRECTION.md`)

- **Conceptual question.** What must a causal fabric provide so that coherent, extended, generative computation can exist in it? F1 asks the inverse question in the cleanest laboratory: an elementary cellular automaton (ECA) generates a complete spacetime array; with coordinates, timestamps, cell labels and update schedule deleted, what of the generating rule, local neighborhood, dimension and temporal direction is *recoverable from the fabric alone*, and what is intrinsically ambiguous?
- **Alternatives and assumptions.** (a) The fabric is the full causal order of events plus state labels (bits), not merely the unlabeled array; (b) it is only the undirected direct-dependency graph plus labels; (c) it is the syntactic dependency graph plus labels. These are different observables and give different reconstruction theorems. I treat radius 1, alphabet {0,1}, synchronous bi-infinite ECA as the declared specialization; results for finite/periodic fabrics are noted as limits.
- **What counts as advance / boundary / failure.** Advance: a reconstruction theorem that recovers rank (schedule), neighborhood, dimension and rule up to a precisely characterized gauge group, plus exact identifiability criteria for the temporal arrow. Boundary: sharp non-identifiability counterexamples showing which structures are *definition-dependent artifacts of the presentation*. Failure: claiming the rule or dimension is intrinsic when the spacetime admits different generating presentations.
- **Avoiding proxy progress.** The goal is not a catalogue of ECA rules or a counting exercise; it is to separate what the causal fabric *forces* (order, rank, growth, local hypergraph structure) from what is a *compressed description supplied by an observer* (a particular rule table, radius, layer schedule). No theorem count is offered as progress on the central question; only the structural distinction matters.
- **Unresolved.** Whether the residual gauge group (reflection, complement, reversible time reversal, realized-neighborhood equivalence) should be read as genuine physical under-determination or as the expected gap between representation and intrinsic structure. Generative objects (gliders) are out of scope here (Program B).

## 1. Objects and observables

Let an ECA be `x_{i}^{t+1} = f(x_{i-1}^t, x_i^t, x_{i+1}^t)`, `f : {0,1}^3 -> {0,1}`, indexed by rule number `r = Σ_{a,b,c} f(a,b,c) 2^{4a+2b+c}` (Wolfram convention: neighborhoods ordered 111,110,101,100,011,010,001,000). A **spacetime** is a labeling `x : E -> {0,1}` on the event set `E = Z × Z`.

Distinguish four fabrics on the same event set, in decreasing supplied structure:

1. **Array only** — `{0,1}^E` with no relations. Hopeless: all structure is lost; no reconstruction is possible (only cardinality of the label set survives).
2. **Syntactic dependency graph** — `(E, D)` where `D` has edges `(i,t) -> (j,t+1)` for `|j-i| ≤ 1`, plus labels. This is the undirected triangular lattice (each vertex has 6 neighbors; 3 forward, 3 backward), *independent of the rule*.
3. **Causal order** — the transitive closure of (2): `(i,t) ≤ (j,s)` iff `s ≥ t` and `|j-i| ≤ s-t`, i.e. the 1+1-dimensional lattice light-cone order. Also rule-independent. Requires choosing a time orientation; without it only a betweenness/`≤`-up-to-reversal relation is available, and if only the undirected Hasse diagram of (2) is kept, *no* order is available.
4. **Labeled causal order** — `(E, ≤, x)`, the "complete spacetime structure" of the program. This is the strongest reasonable reading of "causal fabric from which everything is to be reconstructed". Below I also record which conclusions survive weakening (4) to (2) or to undirected (2).

**Observables definable from the labeled fabric** (no coordinates used): comparability, cover relation, rank/height, antichains, causal intervals `[u,v] = {w : u ≤ w ≤ v}`, graph balls in the cover graph, lower-cover set `C^-(e)`, empirical local tables, and the rule table induced by lower covers. Everything below is phrased in these terms.

**Layer separation (following `COMPUTATION_AS_SPACETIME_PROGRAM.md` F).** *Syntactic* dependence: all three lower covers of an event are structural predecessors. *Effective* dependence: the minimal subset of those inputs on which the read-out rule actually depends (empty for constant rules, center only for rule 204, one side for 170/240, etc.). *Realized correlation*: depends on the particular orbit. These three coincide for generic non-degenerate rules but diverge sharply for degenerate ones; failure to separate them is the source of several non-identifiability results below.

## 2. Positive reconstruction results

### R1 (Schedule/rank reconstruction; foliations).

**Lemma 1.** The 1+1D light-cone poset `P` is graded with rank function `t(i,t) = t`, unique up to an additive constant; every cover increases rank by 1. Hence the synchronous update layers are *recoverable from the causal order alone* — the supplied timestamp is redundant.

*Proof sketch.* Every element has a rank `h(e)` defined by: `h(b) = h(a)+1` whenever `a` is a lower cover of `b`. In light-cone coordinates `u = t+i`, `v = t-i` (with `u ≡ v mod 2`), the order is coordinatewise `≤` on the even sublattice, and the lower covers of `(u,v)` are `(u-2,v)`, `(u,v-2)`, `(u-1,v-1)`; exact grades exist: `h = (u+v)/2 = t`. Since `P` is connected and every cover changes `t` by 1, `h` is unique up to additive constant.

**Corollary 1a (Undirected ambiguity).** If only the undirected cover graph `(E,D)` is supplied, the time orientation is *not* recoverable: `(E,D)` is the triangular lattice, whose automorphism group `D_6 ⋉ Z^2` is much larger than `Aut(P)`. Some orientations of that graph are not even graded (e.g., orienting the three edge directions `(1,1),(0,1),(1,-1)` consistently is acyclic but admits no rank function), so the undirected dependency graph is strictly weaker data than the causal order. The *rank-graded* order is an extra structure that must be present as input for R1–R3.

**Corollary 1b (Maximal antichains vs. rank slices).** Rank levels are canonical only as *the unique graded slices*. Maximal antichains of `P` are vastly non-unique: the graph of *any* function `t_i` with `|t_i - t_j| < |i-j|` for all `i ≠ j` (`t_i = 0`, or `t_i = ⌊i/2⌋`, etc.) is a maximal antichain, because every element `(j,s)` is comparable to `(j,t_j)`. So "simultaneity slices" are not intrinsic; only the rank function (derived from the dependency order, not from antichain maximality) is. This is a precise foliation ambiguity.

### R2 (Neighborhood recovery and the middle input).

**Lemma 2.** For an event `e` with lower-cover set `C^-(e) = {c_1,c_2,c_3}`, the three covers are pairwise incomparable, and exactly one of them — the "center" `(i,t-1)` — is structurally distinguishable: the number of common lower covers is `|C^-(c_1) ∩ C^-(c_2)| = 2`, `|C^-(c_2) ∩ C^-(c_3)| = 2`, `|C^-(c_1) ∩ C^-(c_3)| = 1`. The center is the unique cover sharing 2 lower covers with each of the other two; the two "side" covers are exchanged only by the global reflection `i ↦ -i`.

Consequently the *unordered* local scheme (3 inputs, one distinguished middle, two exchangeable sides) and the *effective radius* (1, minimal over presentations) are computable from the poset, without coordinates or orientation of the two sides.

**Theorem 1 (Rule read-out).** Let `(P, ≤, x)` be an oriented labeled causal fabric whose event set is a 1+1D ECA spacetime. For each event `e` with lower covers `(a_e, b_e, c_e)` (`b_e` the middle, `a_e,c_e` sides in either order), record `T(e) = (x(a_e), x(b_e), x(c_e)) ↦ x(e)`. Then:
1. The relation `T` is single-valued (a partial function on `{0,1}^3`) iff the fabric is consistent with a radius-1 deterministic rule; this is checkable locally.
2. If every triple in `{0,1}^3` is realized, `T` determines `f` uniquely once an orientation of the sides is chosen; with the sides exchangeable, `f` is determined up to the **mirror** `M f(a,b,c) = f(c,b,a)`.
3. If the two state symbols are not named, `f` is additionally determined only up to **complement-conjugation** `C f(a,b,c) = ¬f(¬a,¬b,¬c)`.
4. Hence, on a generic fabric, the generating rule is identifiable exactly up to the group `⟨M, C⟩` (order ≤ 4), plus translations (trivial). Example: rule 110 has `M(110)=124`, `C(110)=137`, `M C(110)=193`.

### R3 (Dimension reconstruction).

**Theorem 2 (Growth-based dimension).** In the bi-infinite 1+1D ECA causal poset, with causal interval `I_T = [(0,0),(0,T)]` and cover-graph ball `B_T` of radius `T`:
- `|I_T| = T^2/2 + T + 1` for even `T` (asymptotically `(1/2)T^2 + O(T)`), growth exponent 2;
- the rank-slice width `|L_t ∩ I_T| = 2 min(t,T-t)+1` has maximum `T+1`, growth exponent 1;
- `|B_T| = 3T(T+1)+1 ~ 3T^2`, growth exponent 2.

Hence the total causal dimension is `d_time + d_space = (interval exponent) = 2` and the spatial dimension is `d_space = (slice-width exponent) = 1`, in agreement with the number of extreme rays (2) of the future cone generated by the three cover directions. This recovers dimension and effective light speed (lattice unit) *from the order alone*, without a metric. **Limits:** the result is asymptotic and requires an unbounded fabric; finite, cylindrical or eventually periodic fabrics saturate growth and cannot distinguish dimension from diameter; and "dimension" here is a dimension of the causal order, not a supplied metric dimension.

### R4 (Temporal direction).

Given only an unoriented causal order (or the undirected cover graph with a candidate orientation), read the rule in each orientation. The arrow of time is intrinsic precisely when exactly one orientation defines a single-valued local read-out on the realized neighborhoods (equivalently, the realized transition map on rows has a radius-1 local inverse in only one direction). For the six reversible ECA `{15, 51, 85, 170, 204, 240}` both orientations are admissible, and in fact `f^{-1} = M(f)` for all six: temporal reversal is *the same gauge ambiguity as spatial reflection*. For non-reversible rules, the reversed fabric usually fails to be a deterministic radius-1 CA at all (see worked example below); but arrow ambiguity returns on symmetric orbits: on an all-zero (or all-one) symmetric fabric, or any reversal-closed periodic orbit, both orientations are locally consistent even for a non-reversible rule. Thus "temporal direction" is identifiable only relative to the realized orbit, not from the rule family alone.

## 3. Non-identifiability counterexamples

- **C1 (Realized-neighborhood under-determination).** A fabric fixes only `f|_{N(M)}`. Any `f'` agreeing on the realized neighborhood set `N(M)` generates the same spacetime. For the all-zero initial condition, `N = {000}` and 128 rules (all with `f(000)=0`) generate the identical fabric. Single-history rule inference therefore needs an orbit rich enough to visit all 8 neighborhoods — a property of the *initial condition*, not of the rule. (Our worked example happens to visit all 8 within 4 steps.)
- **C2 (Mirror, complement).** 110/124/137/193 are four distinct rules whose spacetimes are the same labeled array under reflection and/or global bit relabeling. Without an externally fixed handedness or state naming, these are the *same fabric*.
- **C3 (Time reversal).** The six reversible ECA are genuinely ambiguous; in a non-reversible finite fragment, reversed-time inconsistency is directly checkable (worked example: reversed read-out assigns both 0 and 1 to neighborhood `000`).
- **C4 (Radius / syntactic padding).** Any radius-1 rule can be presented as a radius-`r` rule ignoring extra inputs; the array is unchanged while the syntactic Hasse diagram is the wider light-cone. Conversely a radius-2 rule may collapse to radius 1 on a restricted orbit. "Local neighborhood radius" is identifiable only after fixing a minimal presentation convention (e.g., least `r` over all presentations that generate the fabric), not from the array alone; the syntactic dependency graph is not identifiable, only the effective minimal support and the invariant causal order.
- **C5 (Foliation and orientation).** See Corollaries 1a–1b: many maximal antichains; the undirected Hasse graph admits orientations that are not graded; the oriented poset's automorphism group is only translations ⋊ reflection, so oriented order pins down the layering, but an unoriented fabric does not.
- **C6 (Presentation by block/staggered CA).** The same array is generated by a radius-1 CA on block-encoded alphabet `{0,1}^m` (standard block-CA simulation) on a coarser lattice. "The ECA rule" is therefore identifiable only within a declared alphabet size and radius; the fabric alone supports a family of generating presentations (this is a feature, not a defect: it is the representation-independence the program asks to characterize).
- **C7 (Finite/periodic dimension).** On `Z_n × Z`, growth saturates; dimension claims from a single finite diagram are unsound. Only local cone structure (3 covers, 2 extreme rays) is available locally.

## 4. Tiny exact worked example (rule 110)

Initial row: single `1` at `i=0`, zeros elsewhere; columns `i = -4..4`; rows `t=0..4` (computed exactly):

```
t=0  0 0 0 0 1 0 0 0 0
t=1  0 0 0 1 1 1 0 0 0
t=2  0 0 1 0 0 1 1 0 0
t=3  0 1 1 1 1 0 1 1 0
t=4  1 0 0 0 1 1 0 1 1
```

- **Recovery.** Within rows `t=0..4` all 8 triples occur, so the local table read via lower covers determines `f` uniquely: e.g. at `t=0`, event `i=0` has inputs `(0,1,0)` and output 1 ⇒ `f(010)=1`; `i=-1` has `(0,0,1)` → 1 ⇒ `f(001)=1`; etc. The full table is rule 110 (`0,1,1,0,1,1,1,0` for 111…000).
- **Ambiguity.** Reflecting the diagram and reading the rule gives `M(110) = 124`; relabeling bits `0↔1` gives `C(110) = 137`. Without handedness/state names, all are the same fabric.
- **Arrow.** Reading the same diagram in reverse time is *inconsistent*: e.g. in row `t=4`, event `i=-2` has inputs `(0,0,0)` and predecessor bit `x_{-2}^{3}=1`, while in row `t=1`, event `i=-3` has inputs `(0,0,0)` with predecessor bit `x_{-3}^{0}=0`. No reversed radius-1 rule exists; here the temporal arrow is identifiable from the labels.
- **Schedule.** The rank `t` is recovered as the unique grading of the order, so no timestamp is needed; but the many maximal antichains (e.g. `t_i = ⌊i/2⌋`) show that "slices" of simultaneity are not intrinsic.

## 5. Brief literature (from prior knowledge; not re-fetched in this timebox — verify before citing)

- S. Wolfram, "Universality and complexity in cellular automata," *Physica D* 10 (1984) 1–35, and *A New Kind of Science* (2002): ECA rule numbering, classification, reversible rules.
- M. Cook, "Universality in elementary cellular automata," *Complex Systems* 15 (2004) 1–40: rule 110 universality (not needed for reconstruction, but the standard reason ECA are a computation laboratory).
- T. Toffoli and N. Margolus, *Cellular Automata Machines* (MIT Press, 1987): reversible CA and block-CA simulation.
- G. A. Hedlund, "Endomorphisms and automorphisms of the shift dynamical system," *Math. Systems Theory* 3 (1969) 320–375: surjectivity/injectivity, Garden-of-Eden, shift-commuting maps; the standard backdrop for reversible/surjective ECA facts.
- The causal-set literature (e.g. Surya, *Living Reviews in Relativity* 22 (2019), arXiv:1903.11544, listed in `DIRECTION.md`): recovering order-theoretic dimension/geometry from a discrete causal order; the same order-vs-label and dimension-from-growth logic.
- Yamashita and Kameda, "Computing on anonymous networks" (listed in `DIRECTION.md`): anonymity and partial reconstruction of network structure — the distributed analogue of "no supplied cell identities".

I did not verify exact theorem/page numbers beyond the above; treat bibliographic details as leads to check, not as load-bearing citations. No novelty claim is made: the order-theoretic lemmas are elementary and likely folklore in CA/causal-set circles.

## 6. Assumptions, limits, unresolved directions

- **Assumptions:** bi-infinite or sufficiently long ECA at radius 1 over `{0,1}`, synchronous, deterministic; the fabric is the *labeled causal order* (or stated weakening). Removing labels destroys reconstruction entirely. Removing order orientation leaves the gauge reflection/reversal ambiguity; removing the transitive closure (undirected Hasse graph only) makes even the schedule non-recoverable.
- **What is intrinsic vs. conventional.** The rank grading, middle-vs-side structure, interval growth dimension, realized local dependency hypergraph and effective minimal support are intrinsic (order-theoretic, label-relative). The rule *number*, handedness, bit naming, syntactic radius, and choice of maximal-antichain slices are conventional/representational. This is a clean instance of the program's three-layer separation (observable / causal realization / representation).
- **Consequence for the central question.** In ECA, the causal fabric is *rule-independent*; all computation content sits in the label field, and the generating rule is a compressed observer description modulo a small gauge group and a realized-neighborhood equivalence. Coherent extended computation (gliders, universal computation) is therefore not encoded in the causal order at all, only in correlations on a rule-independent light cone. This tells us what a more general "computational fabric" must add: rule-dependent, non-uniform causal structure, or intrinsic object-level organization, if the fabric itself is to carry computation rather than merely host labels.
- **Unresolved:** (i) extend R1–R4 to radius `r > 1`, 2D and non-uniform fabrics, and to asynchronous event structures where no rank exists; (ii) characterize fabrics that are *not* generated by any single radius-1 rule but are locally consistent (higher-order/staggered presentations); (iii) how effective-dependence pruning changes dimension and object recovery; (iv) whether orbits under the gauge group can be canonicalized (a normal form for generating presentations); (v) generativity: ECA orbits are not generative in the `DIRECTION.md` sense (no new organization beyond the orbit) — the reconstruction framework here is only a calibration laboratory, not a model of sustained organization.

## 7. Status

Report written within the assigned timebox; only this file was created. Validation: exact computations of the rule-110 fragment, the rule symmetry orbit (`M(110)=124`, `C(110)=137`, `M C(110)=193`), the 128 zero-seed rules, and reversed-time inconsistency were performed locally (Python) and are reproduced above.
