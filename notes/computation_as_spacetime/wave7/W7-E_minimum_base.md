# W7-E — Least-Cardinality Base Uniqueness, Properness Separations, and Observer/Conflict Connections

*Wave-7 theory + exact-lab note, Computation as Spacetime, lane W7-E. Read `DIRECTION.md` in full, `WAVE7_BRIEF.md`, Wave-6 `W6-E-minimum_base.md`, Wave-4 `T7_schema_fibration_conflict.md` / `R7_conflict_coverings.md`, and Wave-3 `T6_objects_schema_fibration.md` in this pass. Only new files under `notes/computation_as_spacetime/wave7/` and `experiments/computation_as_spacetime/wave7/W7_E_minimum_base/` were created; no prior file modified; no commit. Timeboxed / steered pass: the n=4 bounded search was terminated by the supervisor and is recorded as incomplete; no all-parameter claim is made from finite searches.*

**Evidence labels.** **[D]** definition, proof, derivation or counterexample of this note; **[C]** exact finite computation committed in `experiments/computation_as_spacetime/wave7/W7_E_minimum_base/results.json` and checked by `check_results.py` and `test_minimum_base_w7.py`; **[P]** primary source fetched/read (locators in §8; W6-E primary locators inherited and spot-confirmed by W7 web fetch); **[W6]/[W4]/[W3]** prior internal result read here; **[OPEN]** unresolved. No physical, quantum-gravity, dimensional, selection or novelty claim is made.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Which structural commitments are forced by sustained, generative computation in a causal fabric, separating observable behaviour, causal realization and geometric/representation layers? W7-E advances the W6-E quotient/minimum-base question for finite conflict/flow event structures: when is a "least" base of a fabric unique, what do weak/proper/strong/history-surjective lifting conditions actually separate, and what can an embedded observer recover?
2. **Alternatives and assumptions held open.** Carriers: finite poset event structures (PES, Baldan–Raffaetà Def. 1–2 p. 4), prime conflict fabrics `(E,<,#)` with hereditary conflict (R7 D1), and the *graph PES* `G(Γ)` of a finite simple graph (configurations ∅, singletons, edges as two-event antichain posets). Weak (set-only) vs poset ACF; labelled vs unlabelled; weak proper (history iso-class sets), strong proper (rooted history-system isomorphism), and history-surjectivity kept distinct. No global clock, foliation, metric, lattice, dimension, observer frame or physical substrate is installed.
3. **What counts as advance, boundary or failure.** Advance: exact implication/equivalence structure among properness and history-surjectivity under ACF; a positive rigidity theorem for rooted prime conflict fabrics; an exact finite counterexample to least-cardinality base uniqueness under ACF + strong properness + history-surjectivity, even prime-to-prime; the corrected observer-recoverability hypothesis (labelled weak properness = history-surjectivity); the conflict-fibration trivialization observation. Boundary: a rejected 12-event graph-covering candidate because its target PES is incoherent. Failure: proving uniqueness from properness alone, conflating graph coverings with coherent PES ACFs, or claiming a general theorem from a bounded search.
4. **Avoiding proxy progress.** Base tables, witness counts and test counts are evidence for the exact finite statements only. The load is carried by the implication theorem, the rigidity theorem, the counterexample, the refuted candidate, and the conflict/observer connections.
5. **Unresolved and possible redirection.** General classification of when least ACF bases are unique (rooted prime rigidity is only one sufficient hypothesis); infinite/locally finite fabrics; labelled/unlabelled strong properness at scale; conflict-aware ACF beyond the trivialization observation; observer architectures with resources. This redirects toward class- and carrier-indexed uniqueness statements rather than one universal minimum-base theorem.

---

## 1. Definitions (inherit W6-E D1–D5)

- **PES** `S=(E, Conf(S), λ)`: coherent, prefix-closed family of finite labelled posets; `E = ⋃Conf(S)`.
- **ACF** `p:P→B` (W6-E D2): surjective event map satisfying A1 (strong configuration morphism), A2 (order well-definedness), A3 (base coverage), A4 (anchored unique extension lifting, UEL, from every nonempty source configuration). **Weak ACF** forgets local orders/A2. **Proper** adds A5 weak properness; **strong proper** compares rooted history systems; **history-surjective** requires every labelled base principal history at `p(x)` to be attained at every lift `x`.
- **Prime conflict fabric** (R7 D1): `F=(E,<,#)` with `<` strict partial order, `#` symmetric irreflexive hereditary (`x#y ∧ y<z ⇒ x#z`), configurations = conflict-free downsets. A **global least event** `ρ` satisfies `ρ ≤ x` for all `x∈E`.
- **Graph PES `G(Γ)`**: for a finite simple graph `Γ=(V,Edges)`, events `V`, configurations `∅`, every singleton, and every edge as a two-event antichain poset (no higher configurations). This is a valid PES iff `Γ` is triangle-free: coherence fails for a triangle in `Γ`, because the three singleton configurations `{a},{b},{c}` are pairwise compatible (each pair has the edge as upper bound) but no configuration contains all three (*refuted candidate*, §5). For triangle-free `Γ`, `G(Γ)` is a prime conflict fabric with empty causal order and conflict = non-edges; its configurations are exactly the cliques of `Γ` (vertices and edges).

---

## 2. Theorem 1 — exact hierarchy of properness and history-surjectivity under ACF

> **Theorem 1 [D, C].** Let `p:P→B` be a labelled ACF (A1–A4).
> 1. **Labelled weak proper ⇔ labelled history-surjective.** For all `x,y` in a fibre, `Hist_P(x)` and `Hist_P(y)` have the same labelled iso-class sets iff every labelled base principal history at `p(x)` is `≅ p(K)` for some `K∈Hist_P(x)`.
> 2. **Unlabelled weak proper ⇔ unlabelled history-surjective.**
> 3. **Strong proper ⇒ weak proper** in both label regimes: labelled strong proper ⇒ labelled weak proper; unlabelled strong proper ⇒ unlabelled weak proper. Consequently labelled strong proper ⇒ labelled weak proper ⇔ labelled history-surjective.
> 4. The implications are strict: `P_split` (5 events, [W6]) is unlabelled weak proper and unlabelled strong proper but **not** labelled weak proper or labelled history-surjective; `P_sep` (8 events, [C]) is labelled weak proper and labelled history-surjective but **not** strong proper, labelled or unlabelled.
> 5. Unlabelled strong proper and labelled weak proper are **incomparable** (`P_split` separates the first from the second; `P_sep` separates the second from the first).

**Proof.** (1) A1 gives, for every `C∈Conf_P` containing `x`, a labelled rooted isomorphism `C[x] ≅ p(C[x])` onto a base principal history at `p(x)`; hence `classes(Hist_P(x)) ⊆ classes(Hist_B(p(x)))` always. A3 coverage applied to a base principal history `H∈Hist_B(b)` yields `C` with `p(C)=H`; `C` is isomorphic to `H` as a labelled poset and has a unique maximum `x_H` over `b` (since `p|_C` is an order isomorphism and `H` is a principal history with maximum `b`), so `C=C[x_H]∈Hist_P(x_H)` and `[H]∈classes(Hist_P(x_H))`. Thus each labelled base history class appears at *some* lift of its top. If `p` is labelled weak proper, the class sets are equal across the fibre, so every lift `x` has a principal history `K` with `[K]=[H]`; since `p|_K` is label-preserving iso onto `p(K)`, `p(K)≅H`, giving history-surjectivity. Conversely history-surjectivity at every lift gives `classes(Hist_B(b)) ⊆ classes(Hist_P(x))` for every `x` over `b`, and the reverse inclusion is automatic, so the class sets equal the base set, hence equal each other: labelled weak proper. (2) is the same argument with labels forgotten. (3) Strong proper gives a bijection of rooted history systems preserving each history's labelled-rooted iso type; hence the sets of iso types are equal, which is weak proper. (4) verified exactly: see §4 for `P_sep` (`weak_proper_labelled=True`, `history_surjective_labelled_all=True`, `strong_proper_labelled=False`, `strong_proper_unlabelled=False`; history multiplicities 2 at `x`, 1 at `y`); `P_split` flags are in `[C]` (unlabelled weak/strong proper true; labelled weak proper/history-surjectivity false; prime rooted source, non-prime target). (5) follows from (4). `□`

**Reading.** Under ACF + coverage, the "non-automatic hypothesis" used in W6-E Theorem 2 — history-surjectivity — is *exactly* labelled weak properness (unlabelled weak properness for unlabelled records). Strong properness is strictly stronger because it also sees multiplicity and prefix structure of histories; ACF alone does not supply it.

---

## 3. Theorem 2 — positive rigidity for rooted prime conflict fabrics

> **Theorem 2 [D].** Let `P` and `B` be finite prime conflict fabrics, and suppose `P` has a global least event `ρ` (`ρ≤x` for all `x`). Then every anchored configuration fibration `p:P→B` is an isomorphism (in particular bijective on events). Consequently the identity is the unique ACF base of `P` in the class of prime conflict fabrics; no nontrivial connected prime conflict cover exists when source and base are both prime and the source is globally rooted.

**Proof.** (i) `b0:=p(ρ)` is global least in `B`: for `b∈E_B`, choose a configuration `D∋b`; A3 gives `C` with `p(C)=D`, `C` nonempty, hence `ρ∈C` and `ρ≤x` for all `x∈C`; A1 makes `p|_C` a poset isomorphism so `b0≤b` in `D`, hence in `B`'s global order. Thus every nonempty base configuration contains `b0`. (ii) `Fib_P({b0})={ρ}`: if `x≠ρ` with `p(x)=b0`, any configuration `C∋x` also contains `ρ`, contradicting injectivity of `p` on `C` (A1) since `p(x)=p(ρ)`. (iii) Every base configuration `D` has at most one lift: `D` is a finite downset of `≤_B` containing `b0`; in a linear extension of `D\{b0}` every prefix `D_i` is a downset hence a configuration, and every one-event extension `D_i∪{b}` is a valid base extension with restricted global order. Starting from the unique lift `{ρ}` of `{b0}`, A4 (UEL) lifts each step uniquely; any lift `C` of `D` restricts to lifts of the `D_i` and contains `ρ`, so induction gives `C` equal to the unique constructed lift. (iv) `p` is injective on events: for `x,y` with `p(x)=p(y)=b`, `↓x` and `↓y` are configurations (downsets of a conflict-free past are conflict-free by hereditary conflict), and A1 gives `p(↓x)=↓_B b=p(↓y)`: `p(↓x)` is a base configuration containing `b`, hence (B prime) contains `↓_B b`, and every image of `z≤x` is `≤_B b`. By (iii) both `↓x` and `↓y` equal the unique lift of `↓_B b`; then `x,y` lie in the same configuration and A1 injectivity gives `x=y`. (v) `p` is surjective on events by A3 and now bijective; A1/A3 make it an isomorphism of PESs and of prime conflict fabrics (global order and derived conflict are read off configurations). `□`

**Necessity of the hypotheses [C, W6].** Target primeness cannot be dropped: `P_split` is a prime conflict fabric with global least event `r0` (checked in `[C]`: configurations equal conflict-free downsets, unique history at every event), yet `P_split → B_hub` is a proper unlabelled ACF of 5 events onto the non-prime 4-event `B_hub`. Source rootedness/global order cannot be dropped: the W7-E counterexample §4 is a prime-to-prime ACF between 16- and 8-event prime conflict fabrics with no global root. W6-E's `P_hub → B_hub` already showed that rooted configuration structures with non-hereditary conflict can cover; Theorem 2 isolates the hereditary-conflict (prime) regime.

---

## 4. Counterexample: least-cardinality ACF base is not unique

### 4.1 The exact 16-event prime-to-prime witness `W_prime` `[C]`

Events `0,…,15`; graph edges (`18` edges, `P` triangle-free and bipartite, `pes_valid_P=True`):

```
(0,2), (0,12), (1,3), (1,13), (2,4), (3,5), (4,6), (4,15),
(5,7), (5,14), (6,8), (7,9), (8,10), (9,11), (10,14), (11,15),
(12,14), (13,15)
```

Define two free involutions on `P` by their pairs:
- `τ₁ = [[0,1],[2,3],[4,5],[6,7],[8,9],[10,11],[12,13],[14,15]]`
- `τ₂ = [[0,8],[1,9],[2,10],[3,11],[4,14],[5,15],[6,12],[7,13]]`

Let `B₁ = P/⟨τ₁⟩` (`8` events, `9` edges: `[0,1],[0,6],[1,2],[2,3],[2,7],[3,4],[4,5],[5,7],[6,7]`) and `B₂ = P/⟨τ₂⟩` (`8` events, `9` edges: `[0,2],[0,6],[1,3],[1,7],[2,4],[3,5],[4,5],[4,6],[5,7]`). Both are simple graphs of degree sequence `(3,3,2,2,2,2,2,2)` with `9` edges; `B₁` is non-bipartite, `B₂` is bipartite, so they are non-isomorphic; both are triangle-free.

> **Proposition 3 (non-uniqueness of minimum ACF base) [C, D].** `P` is a prime conflict fabric (`G(P)` valid PES, triangle-free, bipartite). Both quotient maps `P→B₁` and `P→B₂` are ACFs; `B₁` and `B₂` are prime conflict fabrics. Both maps are labelled weak proper, strong proper, and labelled history-surjective (with constant labels; all principal histories are singletons). The least cardinality of an ACF base of `P` is `8`, and `B₁`, `B₂` are two non-isomorphic minimum bases. Hence **least-cardinality proper ACF bases need not be unique**, even under ACF + strong properness + labelled history-surjectivity, and even when source and both minimum bases are prime conflict fabrics.

**Proof of minimality.** For `G(P)`, every ACF target is again a graph PES (images of source configurations are antichain singletons/edges; coherence forces the base graph triangle-free), and ACF is equivalent to a graph covering: A1 injectivity forbids edges inside a fibre; A4 from singleton configs is precisely local bijection `N(v) → N(p(v))`; A4 from edge configs is vacuous because a coherent triangle-free graph PES has no 3-event configuration to extend an edge. A connected graph covering of a connected graph has constant fibre size `f`, so `|E_B|=16/f` and `f` divides the multiplicities of every degree: `P` has `4` vertices of degree `3` and `12` of degree `2`, so `f | 4` (`f∈{1,2,4}`). For `f=4`, the base would have one degree-3 and three degree-2 vertices, degree sum `3+6=9` (odd), impossible by the handshaking lemma. `f=1` is the identity (`16` events); `f=2` gives `|E_B|=8`, attained by `B₁` and `B₂`. No base of size `<8` exists. `□`

`[C]` verifies both covering maps as ACFs (`map_tau1.ok=True`, `map_tau2.ok=True`), the four degree/base data, the prime-conflict checks for `P,B₁,B₂`, and strong/labelled properness. The join of the two congruences is not an ACF: its blocks are `[[0,1,8,9],[2,3,10,11],[4,5,14,15],[6,7,12,13]]`, and the edge configurations `[4,15]` and `[5,14]` lie inside blocks, violating A1 injectivity (`join_failure_prime16` in `[C]`); the analogous hexagonal-prism join failure is `join_failure_hex`.

### 4.2 Reading relative to prior art

- Boldi–Vigna prove minimum *fibration* bases are unique (Thm. 4.3 p. 18) but explicitly note this fails for (symmetric) coverings, with Fig. 5 pp. 19–20 giving two non-isomorphic prime coverings of a common finite cover [P1]. W7-E's `W_prime` is an exact event-structure analogue of the failure for covering-like ACFs, stronger because it holds with strong properness/history-surjectivity and prime carriers, and because both bases are minimum (not merely prime).
- Baldan–Raffaetà obtain unique minimal folding quotients for general and prime event structures, but not for asymmetric/flow subclasses (Prop. 23 p. 12; §4.2, Fig. 6 pp. 15–16) [P2, W6]. Our counterexample is for a stronger, unique-lift ACF morphism on the general PES carrier; it does not contradict their folding theorem (different morphism and relation).

---

## 5. A refuted 12-event candidate (preserved failure)

The hexagonal prism `P_hex = C₆ □ K₂` (12 events, 18 edges, cubic, bipartite, triangle-free) has a local-bijection graph covering onto the triangular prism (`(i,e) ↦ (i mod 3, e)`) and another onto `K_{3,3}` (`(i,e) ↦` quotient by `(i+3, 1-e)`). Both were initially found by a bounded graph-covering search as the first (12-event) collision of 2-covers [C]. However the triangular-prism 1-skeleton `G(prism)` is **not a valid PES**: its graph has a triangle `{a,b,c}`, so the three singleton configurations `{a},{b},{c}` are pairwise compatible (upper bounds `{a,b}`, etc.) with no common upper bound configuration; coherence fails. The map `P_hex → prism` is a local graph covering but not an ACF into a coherent target (`map_prism_local_bijection_ok=True`, `prism_target_coherent=False`). Only `P_hex → K_{3,3}` is a valid ACF base in `[C]` (`valid_acf_bases_found=["k33"]`).

**Lesson.** Coherence of the graph-PES carrier forces triangle-freeness of the graph; graph-covering intuition must be checked against PES coherence. The 16-event `W_prime` survives because both bases are triangle-free. The candidate is retained as a refuted construction, not used as a theorem.

---

## 6. Observer recoverability and conflict/flow connections

1. **Corrected observer hypothesis.** W6-E Theorem 2 assumed history-surjectivity plus weak properness. Theorem 1 shows the event-local history observer statement is exactly: *labelled weak proper* (= labelled history-surjective) ACFs are indistinguishable from their bases by every labelled principal-history architecture; unlabelled weak proper for unlabelled record architectures. `P_sep` shows strong properness is not needed for the local observer conclusion, but is strictly stronger as a fibre invariant (multiplicity/prefix of histories).
2. **No local distinguisher of the minimum bases.** In `W_prime`, with constant labels every event of `P`, `B₁`, `B₂` has the same singleton principal-history profile; all three have the same event count of base (`8`) and same configuration count (`1+8+9=18`). Even these global counts do not distinguish `B₁` from `B₂`; an observer must access the co-occurrence/conflict relation (or use the labelled edge structure): `B₁` and `B₂` differ by bipartiteness of their graph, hence by the derived conflict relation (non-edges). Recoverability of a base is therefore architecture-dependent — a direct instance of `DIRECTION.md`'s separation of observable behaviour, causal realization and representation, and of W6-E §3's qualification.
3. **Conflict fibrations are too rigid on hereditary-conflict carriers.** In any ACF, two distinct events in the same fibre cannot co-occur in a configuration (A1 injectivity), so they are in derived conflict (`x#_P y`). A "strong conflict fibration" requiring `x#y ⇒ p(x)#p(y)` would send `x#x` to `p(x)#p(x)`, impossible for irreflexive `#`; hence no non-injective ACF can be a strong conflict fibration. More generally on a prime conflict fabric, if `b#b'` and `y₁,y₂` are two lifts of `b`, then for any lift `x` of `b'`, `x` and `y_i` cannot co-occur (otherwise A1 maps to a base configuration containing `b,b'`, contradicting `b#b'`), so both `y₁,y₂` conflict with `x` and the *weak* conflict lift is not unique. Thus conflict-lifting axioms on hereditary conflict fabrics force singleton fibres on every conflict-involved event; the ACF covers of §4 are invisible to strong conflict fibrations and fail weak unique conflict lifting. Conflict-aware lifting therefore either trivializes on prime fabrics or requires non-hereditary/flow carriers (W6-E W2's `P_hub` derived-conflict non-heredity; R6/R7 weak-vs-strong conflict fibration separation). This is an exact boundary, not a solved conflict-Acf theory.
4. **Flow/asymmetric carriers.** `P_split` is a finite prime conflict fabric whose ACF target `B_hub` is non-prime (non-hereditary derived conflict, disjunctive causes). Asymmetric/flow event structures are the natural carriers for disjunctive causes, and Baldan–Raffaetà report non-unique minimal folding quotients there [P2]. Our `W_prime` is a prime graph PES, so flow-specific uniqueness remains [OPEN].

---

## 7. Exact finite evidence, bounded scope and incomplete search

All numbers below are from `[C]` (`results.json`).

**Completed exact checks.**
- `witness_sep`: 8-event PES, 3-event base; ACF true; labelled/unlabelled weak proper true; labelled/unlabelled strong proper false; labelled/unlabelled history-surjective true; history counts at `x`: `2`, at `y`: `1`.
- `witness_split`: 5-event PES, 4-event base; ACF true; unlabelled weak proper and unlabelled strong proper true; labelled weak proper false; labelled history-surjective false; labelled strong proper false; source prime and globally rooted (`global_least_events=["r0"]`), target non-prime.
- `witness_prime16`: PES valid, `P` prime/bipartite/triangle-free; both maps ACF true (`base_n=8`, 9 edges, degrees `[3,3,2,2,2,2,2,2]`); `B₁` bipartite, `B₂` non-bipartite, non-isomorphic; both bases prime; labelled weak proper and strong proper true for both; degree multiplicities `{2:12,3:4}`; possible covering fibres `(1,16,True),(2,8,True),(4,4,False)`.
- `witness_hex_failed_candidate`: local prism covering true, prism target coherent false; only `k33` is a valid ACF base; recorded as refuted.
- `join_failure_hex`: join of the two hex-prism congruences has blocks `[[0,3,6,9],[1,4,7,10],[2,5,8,11]]` and identifies endpoints of edge `[0,6]`, so `join_is_valid_acf=False`.
- **New bounded PES search (completed, n=3, one local order per event set, all configuration sizes 0..3, poset ACF, unlabelled):** `403` families; every family has a base; minimum-base-size histogram `{1:1, 2:3, 3:399}`; `0` families with non-unique least base. Scope is exactly the declared one; it says nothing about n≥4, multiple local orders on the same event set, labels, or strong properness.
- **Prior bounded search (cited from W6-E):** n=2 (10 families) and n=3 size≤2 (523 families), unlabelled poset ACF + weak proper: 0 non-unique least bases.
- **Bounded graph-covering search (exploration, exact check of witnesses in `[C]`):** all connected simple graphs on 5 vertices (21) and 6 vertices (112) as 2-fold bases; no collision at 10 vertices; first 12-vertex collisions included the refuted triangular-prism candidate; the first valid coherent prime-to-prime 16-event counterexample is `W_prime`. This is a bounded search statement only.

**Incomplete search.** The n=4, configurations size≤2, one-local-order-per-event-set exhaustive PES search (all `Bell(4)=15` partitions, poset ACF) was started and **terminated by the supervisor as resource-bounded**; it is recorded in `results.json` (`incomplete_searches`) with status "terminated by supervisor as resource-bounded; incomplete; no result claimed". No conclusion is drawn from it.

**Limits.** General classification of unique least ACF bases remains open: Theorem 2 covers only rooted prime-to-prime ACFs (and exclusion of the non-prime target case is witnessed); properness alone does not imply unique minimum bases (`W_prime`); finite counterexamples do not settle infinite/locally finite fabrics; the n=3 search does not cover all PES (only one local order per set). No novelty claim: the graph-fibration minimum-base/covering distinction is Boldi–Vigna's; event-structure folding results are Baldan–Raffaetà's; the ACF definitions and exact witnesses are internal Wave-4/6/7 constructions.

---

## 8. Primary sources and prior internal results

**[P1] P. Boldi and S. Vigna, "Fibrations of Graphs," *Discrete Mathematics* 243 (2002) 21–66; revised PDF `https://vigna.di.unimi.it/ftp/papers/FibrationsOfGraphs.pdf`.** W7-E fetch (answer mode) confirms: Thm. 4.3 p. 18 (if `G` is minimally fibred over `B` and `C`, there is an isomorphism `B→C`; all minimal fibrations have the same codomain = minimum base); text p. 18 states Thm. 4.3 does not extend to (symmetric) coverings; Fig. 5 p. 19 caption "Two nonisomorphic prime coverings with the same universal covering", explanation p. 20: both are covering-prime and nonisomorphic (one disconnects on node removal, the other not) yet share a common finite symmetric cover by Leighton's Theorem, "minimal (symmetric) covering bases are not isomorphic". Full page locators for Def. 2.1/2.2, Prop. 2.2, Def. 4.1–4.2 also in W6-E `[P1]` read here. Fetch response ids: `mydygihkf0n9lf` (paper), `mydyg1rnphx9st` (search).

**[P2] P. Baldan and A. Raffaetà, "Minimisation of Event Structures," arXiv:1907.07042v1 (16 July 2019), 33 pp.; FSTTCS 2019, LIPIcs 150, 30:1–30:15, DOI 10.4230/LIPIcs.FSTTCS.2019.30.** W7-E fetched arXiv abstract page (`mydygeygadzpk1`): abstract states a folding producing a uniquely determined minimal quotient always exists for the general class, prime event structures always admit a unique minimal quotient, "while this is not the case for various other event structure models". Exact theorem/page locators (Def. 1–2 p. 4; Def. 3 p. 5; Def. 6–11 pp. 6–9; Def. 13/15 pp. 10; Lemma 17 p. 11; Prop. 23 p. 12; §4.2/Fig. 6 pp. 15–16) are inherited from W6-E `[P2]`, which fetched and read the PDF; the W7 abstract fetch is consistent with them. Search response id `mydyg37pvn1fzc`.

**Inherited internal sources read here:** W6-E `W6-E-minimum_base.md` (D1–D5, Theorems 1–3, W1–W3, open Q1–Q7); W4 T7 (`ACF`, P_hub/B_hub/V); W4 R7 (`prime conflict fabric`, weak/strong conflict fibrations, exact counts, label corrections); W3 T6 (rooted rigidity, 4/8-crown, repair separation).

---

## 9. Files and commands

Created (only these):
- `notes/computation_as_spacetime/wave7/W7-E_minimum_base.md` (this note)
- `experiments/computation_as_spacetime/wave7/W7_E_minimum_base/minimum_base_w7.py`
- `experiments/computation_as_spacetime/wave7/W7_E_minimum_base/check_results.py`
- `experiments/computation_as_spacetime/wave7/W7_E_minimum_base/test_minimum_base_w7.py`
- `experiments/computation_as_spacetime/wave7/W7_E_minimum_base/results.json`
- `experiments/computation_as_spacetime/wave7/W7_E_minimum_base/README.md`

Run from the lab directory (stdlib only, deterministic, strict timeouts):

```bash
timeout 120 python3 minimum_base_w7.py          # writes results.json
timeout 60  python3 check_results.py            # independent re-derivation: PASSED
timeout 120 python3 -m unittest -v test_minimum_base_w7.py   # 9 tests OK
```

No prior file modified by this lane; no commit; no staged files.

---

## 10. What would count as failure / next redirection

- A general minimum-base uniqueness theorem would need a hypothesis excluding `W_prime` while keeping interesting covers (e.g., rooted prime sources with extra hypotheses on targets; or a conflict/flow-specific class). We proved only the rooted prime-to-prime rigidity (Theorem 2); seeking a broader positive theorem is redirected to a future lane with an exact statement about which rooted non-prime targets admit unique minimum bases.
- Strong properness vs multiplicity: full classification for labelled/unlabelled strong proper bases and their base lattices is [OPEN].
- Observer recovery with resources/multi-event boundaries over the two minimum bases of `W_prime` is [OPEN].
- The n=4 search should be re-run only with a resource-bounded sampler or optimized enumeration; no claim from the terminated run.
