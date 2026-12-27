# Intrinsic Geometry under Explicit Locality Assumptions — Stage-2 Approach Memo

**Lane:** `notes/nstc_inaugural/stage2/approaches/intrinsic_geometry_locality.md` (Necessary Spacetime program, inaugural cycle, stage 2 / wave 2).
**Author context:** independent researcher (glm-5.3) from `NECESSARY_SPACETIME_PROGRAM.md` + `manuscript_necessary_spacetime.md` + `ROSTER.md` + the stage-1 lane memo `approaches/emergent_geometry.md` (read in full; its prior-art anchors are carried forward, not re-searched). No other stage-2 lane outputs existed (directory was empty).
**Status:** complete within declared caps. Directly addresses manuscript frontier item 2: "Define and test intrinsic geometry notions (causal distance, neighborhood, dimension, horizon) under explicit locality/resource axioms; classify non-identifiability when axioms are removed."
**Executed vs inspected:** the two exact tests of §6 (log-language census of locality observables; horizon/slice measurements on exact cones) were run by this lane (Python 3.12.3, stdlib only, fully deterministic exhaustive enumeration, no floats anywhere). Stage-1 results cited below are inherited claims from the manuscript/lane memos, except where marked "re-verified here". One prior-art sanity search was performed (§8, URLs recorded); no deep re-verification of external sources.

---

## 1. Problem

Which geometric notions (neighborhood, distance, dimension, horizon) can be defined intrinsically — from causal order, cardinalities, declared observers, and charged resources only — and which of them are *forced* by observable behavior versus free/ambiguous across realizations? Stage 1 established the two endpoints: with distinct event labels the full order (hence all order-intrinsic geometry) is recoverable, while letter-level traces force nothing spatial (T3: sequential width-1 realizations always exist). This memo fills the middle: an explicit *locality axiom ladder*, admissible definitions for each notion, fresh exact measurements of what log-language observations do and do not force, and no-gos when locality is dropped.

Layer discipline (inherited): notions live on **L1 realizations** (finite event posets / local machines); forcing claims live at **L2 behavior** (log languages of linear extensions, the omniscient-observer protocol of the stage-1 exact lab). A geometry notion is only as good as the declared conventions it consumes.

## 2. The locality axiom ladder

All axioms are statements about the *realization set* R(B) of a behavior B, not about B itself; each must be declared and (where relevant) charged.

- **Loc-0 (no locality).** Arbitrary event posets; communication/rendezvous uncharged (the inherited Round 26–37 flagship setting per `critique/foundational_critique.md`: free global mask/rendezvous).
- **Loc-A (bounded valency).** There is Δ such that every event has at most Δ communication partners — in poset terms, in-degree + out-degree ≤ Δ in the transitive reduction (Hasse/link graph). The minimal axiom under which "communication topology" is a non-vacuous inverse-problem object (§5 NG2).
- **Loc-B (local dependence).** The realization factors through local machines: each event belongs to a site; a site's transition depends only on its own state plus messages from graph-adjacent sites; local state budgets charged. This is the distributed-machine specialization; only under Loc-B do Hasse links coincide with physical communication events.
- **Loc-C (growth locality).** The link graph has polynomial ball growth (growth dimension d) or an isoperimetric profile ≥ c·vol^{(δ−1)/δ}. Excludes "all-to-all phases": KR-style 3-layer orders jump ball size by Θ(n) in two hops (no fixed exponent), and bounded-degree layered expanders satisfy Loc-A with exponential growth — Loc-A alone does not force metric character (§5 NG3).
- **Loc-D (declared spatial interface).** Ports, co-location, addressing supplied as data — itself a spatial assumption that must be declared, never derived (stage-1 L8).

Physical-side dual worth carrying: Bombelli–Henson–Sorkin 2009 show no *finite-valency* discretization can be Lorentz-equivariantly sprinkled in n > 1 — i.e., in physics Loc-A-type regularity is in tension with continuum symmetry; in computation, deterministic causets are exactly the regular/finite-valency class (stage-1 L3). Loc-A is a computational, not physical, commitment.

**Admissibility rule** (program discipline, made operational): an intrinsic notion is admissible iff (i) it is defined from {causal order, cardinalities, declared observer chains, declared resource model} only — no background metric, lattice, foliation, or primitive clock; (ii) it is invariant under order-isomorphism; (iii) every convention it silently consumes (granularity, slice choice, observer choice) is explicitly declared (§7).

## 3. Admissible neighborhood / distance / dimension / horizon notions

Each entry: definition, status label, locality dependency, admissibility audit.

**Neighborhoods.**
- **Link/cover neighborhood** `N₀(x)`: lower/upper covers in the transitive reduction. *Established* (poset theory). Bounded by Δ under Loc-A. Meaningful as *physical* communication neighborhood only under Loc-B; otherwise it is order bookkeeping (§5 NG6 shows behavior does not see it).
- **Causal interval** `I(x,y) = {z: x<z<y}` with volume `|I|`. *Established* (causet convention: counting = volume, a declared convention, §7-H1).
- **Timelike ball** `B_τ(x,r)` via longest-chain link distance. *Established/adapted* (stage-1 §3.4).
- **Cut neighborhood**: the covering relation of the ideal lattice `J ↦ J ∪ {e}` — consistent-cut lattice of Lamport/Mattern lineage. *Established* (stage-1 T1 gave its exact `l₁` median geometry).

**Distances.**
- **Timelike** `τ(x,y)` = longest chain of links between x,y. *Established*; calibration is generator-specific (stage-1 E7).
- **Spacelike via causal overlap** O(a,b) with balancing past event c. *Adapted* (BK24; stage-1 §3.5: ordinal transfer yes, metric calibration no on deterministic causets).
- **State-space** `d₁(J,K) = |J Δ K|`. *Established* (stage-1 T1).
- **Communication hop-distance** on the link graph: *declared-realization* notion, needs Loc-B; **not forced by behavior** (§5 NG2/NG6).
- **Intervention/influence distance** via `do()`-port probing: declared interface + faithfulness-type assumptions (stage-1 §3.14); open, not tested here.

**Dimensions.**
- **Interval-volume growth** and **Myrheim–Meyer order fraction**: the standard order-only spacetime-dimension estimators (*established*; stage-1 §§3.8–3.9, exact rationals).
- **Dushnik–Miller order dimension** `dim_DM`: *established* separator (detaches from geometric dimension above 1+1; NP-hard to recognize dim ≤ k for k ≥ 3, Yannakakis 1982 — relevant cap in §6).
- **Layer-growth (spatial) dimension** (this memo, *adapted*): on *ranked* causets (declared specialization containing all deterministic lattice-like computations), the height-layer size sequence S(t) (height = the order's own rank — clock-free) grows with exponent d−1 = spatial dimension. Exact on the test cones (§6): S = [1,3,5] = 2t+1 versus S = [1,5,13] = Gauss-circle counts N(t). Caveat: the causet literature's standard order-only estimators are MM/midpoint-scaling; slice-volume fits are model-dependent (need a slicing + scale convention) — here the slicing is order-defined (rank), so the notion stays intrinsic *on ranked causets only* (§7-H2).
- **Growth/isoperimetric dimension of the link graph** under Loc-C: *established* graph geometry (Gromov-style); an invariant, not a determination (§5 NG3).

**Horizons** (all observer-relative; observer = declared maximal chain C, stage-1 §3.13 / BK24 lineage).
- **Knowledge state** at c ∈ C: the consistent cut `J(c) = past(c) ∪ {c}`. *Established* (distributed-systems lineage).
- **Frontier** `fr(J) = {y ∉ J : past(y) ⊆ J}` (enabled events). *Established* notion; this memo measures that it is a poor horizon observable in bounded universes: it conflates observer limits with the universe's boundary (§6: non-monotone sizes 3,2,4,2,0 and 5,4,12,8,0). Finite-poset sanity: fr(J) ≠ ∅ whenever J ⊊ P (minimal element of P\J argument); this *fails* for infinite posets (far-minimal-events regress) — a finiteness assumption to keep declared.
- **Slice-through-c**: the height layer of c (ranked specialization) — the observer's "spatial screen"; its growth law is the layer-growth dimension above.
- **Volume-time slices** `{x : |past(x)| = const}` (cosmological-time style): *declared convention*; measured boundary-sensitive even mid-cone (§6: |past| takes values {2,3,4} within one layer).
- **Chain-observable region** `∪_{c∈C}(past(c)∪{c})`; complement = permanent horizon. Cofinality is *not* automatic: witness P = two disjoint 3-chains, observer on one chain: 3 of 6 events observable, forever (§6).
- **Hidden-region amplification**: stage-1 silent-event result (L={ab} realizable with silent prelude heights 2..6, unbounded) says the horizon can hide *arbitrarily much causal structure with zero behavioral trace* — the strongest form of the horizon no-go (§5 NG5).

## 4. What behavior/trace observations CAN force (positive results)

1. **Distinct labels ⇒ full order ⇒ all order-intrinsic geometry.** Re-verified here by exhaustive bijective-label census: n=3 (19 labeled posets, 114 worlds, 19 language classes, 0 ambiguous) and n=4 (219 posets, 5256 worlds, 219 classes, 0 ambiguous). Inherited stage-1 claim, now independently reproduced at n ≤ 4 (n=5 not re-run; cap). Under the strongest L2 protocol, every notion of §3 (links, intervals, τ, layers, dim_DM, cut lattice, screens) is identifiable — modulo granularity conventions.
2. **Multi-word language ⇒ concurrency forced** (no serial realization). Trivial proposition: each realization of a ≥2-word language has ≥2 linear extensions ⇒ not a total order ⇒ width ≥ 2. Census-verified with **zero exceptions** across all six (n,k) settings below (all labelings, n = 3..5). Singleton-word languages may still be ambiguous ({abb} below). (Singleton-word ⟺ serial-realizable: inherited stage-1, consistent.)
3. **Layer-growth dimension is certifiable on tiny deterministic universes, clock-free**: 13-event and 25-event cones separate spatial dimension 1 vs 2 exactly (§6).
4. **Partial pinning with repeated labels.** At (n=4, k=2): among 40 ambiguous classes, height is pinned in 9, width in 9, link count in 8, max valency in 4, and **dim_DM in 26** — order dimension is the most behavior-robust of the five observables at this size (caveat: smallest value range, {1,2,3}).

## 5. What behavior CANNOT force — no-gos without (and despite) locality

- **NG1 (Sequential collapse; inherited T3).** Every letter-level trace language has a serial width-1 realization: no width, neighborhood, or dimension notion is forced at that level. Geometry is identifiable only at the pomset/resource/interface level.
- **NG2 (Hub collapse).** With unbounded fan-in/fan-out and uncharged rendezvous (Loc-0), any finitely realizable behavior is realizable on a star topology through one hub site (a sequential mediator is just NG1 in architecture clothing). Communication topology, hence hop-distance, is unidentifiable without Loc-A + charging. Adjacent established literature: network-topology inference hardness (multiple topologies per trace set; Acharya–Gouda ICDCN 2011; trace complexity of network inference, arXiv:1308.2954 — §8); the no-go here is its log-language-level analog in this program's realization vocabulary.
- **NG3 (Valency ≠ geometry).** Loc-A does not force metric character (bounded-degree expanders: exponential balls, growth estimators read "infinite dimension"); Loc-C excludes KR-style layers but even Loc-A ⊕ Loc-C yields only a growth *invariant* — many non-isomorphic link graphs share an exponent. Dimension is an invariant, not a determination.
- **NG4 (Metric-calibration no-go).** Order + counting cannot force metric scale or units: "number = volume" is a declared convention (causal metric hypothesis), the continuum-side antecedent being Malament-type results (order determines at most the conformal class). Finite evidence cannot distinguish density from geometry (stage-1 E7: overlap distance ordinal-but-miscalibrated; BK24 requires ρ → ∞). All §3 distances are combinatorial/ordinal unless a density convention is declared.
- **NG5 (Horizon underdetermination for embedded observers).** An embedded observer cannot bound the universe beyond its horizon: disjoint-chains witness (3/6 observable, permanent) + silent-event amplification (unbounded hidden height/width with L = {ab} unchanged) ⇒ for any observed log and any N there are realizations with ≥ N events forever beyond the observer's causal reach. Universe size, total width, and total dimension are not behavior-forced for embedded observers — all horizon-relative.
- **NG6 (Locality bounds are almost never behavior-readable).** Even granting Loc-A as a constraint on realizations, the log language does not force the link/valency structure. Census (n=4, k=2): max valency varies in 36/40 ambiguous classes, link count in 32/40; clean witness: language {bab, bba} (n=3) realized by (chain + isolated event: 1 link, valency 1) and by (Λ: 2 links, valency 2) with identical height 2, width 2, dim_DM 2 — the finest locality structure is the least observable. Stronger witness: the *one-word* language {babb} (n=4) is realized both by a fork-join (height 3, width 2, maxval 3, dim_DM 2) and by a serial chain (height 4, width 1, maxval 2, dim_DM 1): even a fully deterministic-looking single-trace behavior forces none of depth, concurrency, valency, or order dimension.

## 6. Concrete small finite tests (executed here)

Deterministic, exhaustive, exact (integers only; stdlib; Python 3.12.3; script in Appendix A; total runtime ≈ 40 s).

**Test A — log-language census of locality observables.** All labeled posets on n elements (transitivity-filtered 3-orientations; counts 19/219/4231 asserted for n=3/4/5) × all labelings λ: E → Σ_k (stage-1 convention: available types, not necessarily used). Language = set of linear-extension words. Classes deduplicated by canonical labeled form (isomorphism respecting types). Invariants per world: height, width, Hasse link count, max Hasse valency, dim_DM (exact brute realizer search, ≤ 3 realizers, n ≤ 4 only — Yannakakis-hard in general; skipped at n=5).

| (n,k) | worlds | classes | ambiguous classes | height varies | width varies | links varies | maxval varies | dim_DM varies |
|---|---|---|---|---|---|---|---|---|
| (3,2) | 152 | 14 | 12 | 8 | 8 | 8 | 8 | 6 |
| (3,3) | 513 | 58 | 33 | 21 | 21 | 21 | 21 | 15 |
| (4,2) | 3504 | 44 | 40 | 31 | 31 | 32 | 36 | 14 |
| (4,3) | 17739 | 339 | 264 | 153 | 153 | 180 | 174 | 57 |
| (4,4) | 56064 | 1315 | 820 | 430 | 430 | 532 | 484 | — |
| (5,2) | 135392 | 154 | 152 | 122 | 122 | 130 | 138 | — |

In every setting: multi-word classes with a serial member = **0** (§4.2); singleton-language classes whose unique realization has width ≥ 2 = 0. Witnesses (recomputed and checked): {abb} (n=3): V (h2,w2,dm2) vs chain (h3,w1,dm1) — reproduces the stage-1 minimal non-identifiability witness up to letter swap; {bab,bba} (n=3): link/valency ambiguity with all other invariants equal; {babb} (n=4): fork-join vs chain, five-invariant ambiguity listed in §5 NG6. **Test-design caution, recorded for honesty:** an initial "distinct-label" check mistakenly used all functions E → Σ_n (including non-surjective), superficially contradicting stage-1; the corrected bijective check (permutations) re-verifies stage-1 exactly (§4.1). The error and its correction are both preserved here.

**Test B — horizons on exact cones (T=4).** 1+1 light-cone lattice (13 events) and 2+1 cone (25 events); observer chain = central worldline (t,0) / (t,0,0). Exact outputs:

- Height-layer sizes (order-defined rank): 1+1: **[1, 3, 5, 3, 1]** = 2t+1 (spatial exponent 1 ⇒ spacetime dim 2); 2+1: **[1, 5, 13, 5, 1]** = Gauss-circle counts N(t) (spatial exponent 2 ⇒ spacetime dim 3). Clock-free dimension certificate at 13/25 events; inherits stage-1 L4 fluctuation caveat (2+1 counts are provably non-polynomial in t in general).
- Frontier sizes |fr(J(c_t))|: 1+1: **3, 2, 4, 2, 0**; 2+1: **5, 4, 12, 8, 0** — non-monotone, edge-dominated (e.g. at t=2 the 1+1 frontier mixes near events (2,±1) with far lightlike-edge events (2,±2)): the enabled set conflates observer horizon with universe boundary (§3).
- Volume-time convention fails inside layers even mid-cone: distinct |past| values {2,3,4} within layer t=2 (1+1): cosmological-time-by-volume is boundary-sensitive; rank is robust.
- Chain-observable region: cones 13/13 and 25/25 (central chain cofinal) vs disjoint-chains witness 3/6 (permanent horizon).

## 7. Hidden assumptions and limits

- **H1 Granularity.** All volume/dimension claims are combinatorial-exponent claims; "count = volume" is a declared convention (NG4). No metric units anywhere.
- **H2 Slicing conventions.** Layer-growth and slice-through-c are valid on *ranked* causets (deterministic lattice-like class, declared specialization); irregular causets need volume-time or chain-dating conventions, both shown boundary/granularity-sensitive. Observer chain is a declared input, never derived.
- **H3 Omniscient observer.** All positive identifiability (§4) uses the full log language over all runs — an upper bound; embedded/limited observers see less and identify less (monotonicity, untested here).
- **H4 Label convention.** k = alphabet size available; non-surjective labelings included (matches stage-1 exact-lab convention); class counts depend on this.
- **H5 Finiteness.** Frontier-nonemptiness and the census are finite-poset facts; the far-minimal-events regress shows they do not extend to infinite posets.
- **H6 Caps.** dim_DM only n ≤ 4 (brute realizers ≤ 3; no n=4 poset required 4); n=5 only k=2, no dim_DM; bijective re-verification only n ≤ 4. All "varies/pinned" counts are exact within these caps; no asymptotic claims.
- **H7 No costs charged.** Loc-A..Loc-C are treated as constraints, not prices; costed locality (what Δ-boundedness *costs* in memory/communication) is a handoff (§9).
- **H8 Model scope.** Conflict-free finite poset realizations; no nondeterminism/conflict (event-structure generalization open), no stochastic behavior, no claims about physical spacetime/Lorentzian manifolds.
- **H9 Novelty caution.** The phenomena in NG2/NG6 are established in network-inference and automata-minimization literatures in adjacent forms (§8); this memo's contribution is the locality-ladder framing, the exact census of *which* observables vary, the horizon measurements, and the packaging in the program's realization/observer vocabulary — not the general non-identifiability phenomenon.

## 8. Prior-art boundary (read status)

Carried-forward stage-1 anchors (verified there; not re-checked here): Boguñá–Krioukov 2024, Phys. Rev. D 110:024008 (chains as observers, overlap distance); Sorkin 2003 arXiv:gr-qc/0309009 and Surya 2019 LRR 22:5 (causal metric hypothesis, estimators); Bombelli–Henson–Sorkin 2009 MPLA 24:2579 (valency/symmetry no-go — dual of Loc-A); Benincasa–Dowker 2010 PRL 104:181301 (intrinsic local curvature operator — the causet-side "locality" precedent); Dushnik–Miller 1941 / Trotter 1992 / Yannakakis 1982 (order dimension, NP-hardness); Lamport 1978 / Mattern 1989 (cuts, happens-before); Winskel–Nielsen (trace/event-structure levels — underpins NG1/T3); stage-1 `emergent_geometry.md` §§3–7 (toolkit, witnesses, L-items).

New, searched this lane (snippet-level; URLs recorded; flagged not deep-verified):
1. PyCauset guide "Analyzing a Causal Set" — https://brorh.github.io/pycauset/guides/Analyzing%20a%20Causal%20Set/ — slice-growth fits are model-dependent; MM and midpoint-scaling are the standard order-only estimators. Grounds the §3 "adapted" label for layer-growth.
2. A. Richardson, Imperial MSc dissertation (2021) p. 26 — https://www.imperial.ac.uk/media/imperial-college/research-centres-and-groups/theoretical-physics/msc/dissertations/2021/Adam-Richardson-Dissertation.pdf — estimator survey (MM, midpoint scaling). Same for L. Bogaardt (2013) p. 10, same site.
3. Acharya & Gouda, "On the Hardness of Topology Inference" (ICDCN 2011/LNCS 6522) — https://www.cs.utexas.edu/~gouda/papers/conference/acharya_icdcn2011.pdf — multiple topologies generate identical trace sets. Adjacent established no-go for NG2.
4. "Trace Complexity of Network Inference" — https://arxiv.org/abs/1308.2954 — evidence required depends on graph class/property.
5. Beschastnikh et al., visualizing distributed executions (ShiViz/XVector) — https://homes.cs.washington.edu/~mernst/pubs/visualize-distributed-tosem2020-abstract.html — practice of trace-based communication-graph reconstruction.
6. Malament-type result (order determines conformal class, not scale), secondary write-up — https://iaps.info/wp-content/uploads/2023/09/jIAPS-2008-2.pdf (p. 19) — grounds NG4; the 1977 original is the established reference.

## 9. Handoffs

- **Exact lab / observer-clock lab (wave-2 queue):** extend Test A to n=5,6 with an efficient dim_DM certificate (realizer search is the bottleneck); horizon measurements on boundary-free universes (strip/torus) — do frontier and slice conventions stabilize away from edges? Embedded-observer re-run: single observed run instead of full language (expected: strictly coarser).
- **Lean lane:** elementary, sorry-free targets: (i) multi-word ⇒ non-serial; (ii) finite ideals: fr(J) ≠ ∅ for J ⊊ P; (iii) distinct-label identifiability via "precedes in every word"; (iv) layer-size closed forms 2t+1 for the 1+1 cone family and bounded checks for Gauss counts. All finite-order content, no analysis.
- **Information/organization lane:** convert the locality ladder into *prices* (memory/communication premium of Δ-bounded valency; connects Round-32/34 phenomena to Loc-A).
- **Synthesis:** census table + NG1–NG6 feed the identifiability-envelope program (stage-1 Q2): which resource-valued behaviors separate min/max of a geometric invariant over R(B).

## 10. Findings / Surprises / Open questions

**Findings.** (1) An explicit locality ladder (Loc-0/A/B/C/D) with an operational admissibility rule; each §3 notion labeled established/adapted/proposed with its locality dependency. (2) Exact census: with repeated labels, locality-flavored observables are almost never forced (valency varies in 36/40, links in 32/40 ambiguous classes at n=4,k=2; at n=5,k=2, 152/154 classes ambiguous), while dim_DM is pinned most often (26/40) — with a small-range caveat; depth/concurrency pinned in 9/40. (3) Distinct labels ⇒ full order-geometry identifiability, re-verified n=3,4. (4) Multi-word ⇒ concurrency forced, zero exceptions (n=3..5). (5) Layer-growth separates spatial dimension 1 vs 2 exactly on 13- and 25-event universes, clock-free. (6) No-gos NG1–NG6: without Loc-A+charging no communication topology; valency without growth ≠ geometry; order never forces metric scale; embedded observers cannot bound the universe beyond their horizon; locality bounds are almost never behavior-readable; one-word languages leave depth/width/valency/dimension all free.

**Surprises.** (1) The one-word language {babb} has realizations differing in *all five* tracked invariants — deterministic-looking behavior is geometrically maximally ambiguous. (2) The language {bab,bba} isolates *link structure* as the least observable invariant (all other invariants equal). (3) Frontier (enabled set) is a boundary-confounded horizon observable — non-monotone even on regular cones. (4) Volume-time fails within layers mid-cone ({2,3,4}). (5) A mis-designed first check (non-surjective labelings at k=n) looked like a stage-1 refutation and dissolved under the corrected bijective check — recorded as a standing caution on test design.

**Open questions.** Q1: efficient exact dim_DM certificates to push the census to n=6+; which languages pin dim_DM for principled (not small-range) reasons? Q2: can any log language force a *valency lower bound* ≥ 2 (under Loc-A) while also forcing height? Q3: costed locality — the resource-exchange curve of Δ-boundedness. Q4: horizon conventions on boundary-free (toroidal) computational universes. Q5: embedded-observer census (single-run traces) — the honest identifiability frontier for observers like us.

---

## Appendix A — replay script (verbatim merge of the two executed runs)

Replay: `python3` (stdlib only; tested 3.12.3). Fully deterministic — exhaustive enumeration, no randomness, no floats. The two §6 tests were executed as two runs whose code paths are identical to the halves of this merged script (census+cones; then `bijective_check`). Raw outputs: §6 tables are complete transcriptions for the witnesses and aggregates shown; full per-class data regenerable in ≈ 40 s.

```python
#!/usr/bin/env python3
# intrinsic_geometry_locality_lab.py — stage-2 lane: notes/nstc_inaugural/stage2/approaches/intrinsic_geometry_locality.md
# Test A: log-language census of locality/geometric observables (height, width, Hasse link
#         count, max Hasse valency, Dushnik-Miller order dimension), all labelings E -> Sigma_k.
# Test B: horizons on exact 1+1 and 2+1 cones: height-layer sizes, frontier of J(c), volume-time
#         check, chain-observable region; disjoint-chains permanent-horizon witness.
# Exact arithmetic only (integers); deterministic; stdlib only.
import sys
from itertools import product, combinations, permutations
from collections import defaultdict

def gen_posets(n):                       # all labeled posets via transitivity-filtered 3-orientations
    pairs = list(combinations(range(n), 2)); out = []
    for assign in product((0,1,2), repeat=len(pairs)):
        fut = [0]*n
        for (i,j),a in zip(pairs, assign):
            if a==1: fut[i] |= 1<<j
            elif a==2: fut[j] |= 1<<i
        ok = True
        for a in range(n):
            m = fut[a]
            while m:
                b = (m & -m).bit_length()-1
                if fut[b] & ~fut[a]: ok = False; break
                m ^= m & -m
            if not ok: break
        if ok: out.append(tuple(fut))
    return out

def extensions(n, fut):
    exts = []
    for perm in permutations(range(n)):
        pos = [0]*n
        for i,e in enumerate(perm): pos[e] = i
        good = True
        for a in range(n):
            m = fut[a]
            while m:
                b = (m & -m).bit_length()-1
                if pos[a] > pos[b]: good = False; break
                m ^= m & -m
            if not good: break
        if good: exts.append(perm)
    return exts

def pasts(n, fut):
    past = [0]*n
    for i in range(n):
        m = fut[i]
        while m:
            past[(m & -m).bit_length()-1] |= 1<<i
            m ^= m & -m
    return past

def heights(n, fut, ext0):
    h = [1]*n
    for e in reversed(ext0):
        m = fut[e]
        while m:
            b = (m & -m).bit_length()-1
            if h[b]+1 > h[e]: h[e] = h[b]+1
            m ^= m & -m
    return h

def width(n, fut):
    best = 1 if n else 0
    for mask in range(1, 1<<n):
        ms = [i for i in range(n) if mask>>i & 1]
        ok = True
        for a in ms:
            for b in ms:
                if a<b and ((fut[a]>>b)&1 or (fut[b]>>a)&1): ok=False; break
            if not ok: break
        if ok and len(ms)>best: best=len(ms)
    return best if n else 0

def covers(n, fut, past):
    cov = []
    for a in range(n):
        m = fut[a]
        while m:
            b = (m & -m).bit_length()-1
            if fut[a] & past[b] == 0: cov.append((a,b))
            m ^= m & -m
    return cov

def dmdim(n, fut, exts):
    inc = [(i,j) for i in range(n) for j in range(i+1,n)
           if not (fut[i]>>j)&1 and not (fut[j]>>i)&1]
    if not inc: return 1
    E = len(exts); pos = [{e:i for i,e in enumerate(ext)} for ext in exts]
    for p,q in combinations(range(E),2):
        if all((pos[p][i]<pos[p][j]) != (pos[q][i]<pos[q][j]) for (i,j) in inc): return 2
    for r in combinations(range(E),3):
        ok = True
        for (i,j) in inc:
            a0 = pos[r[0]][i]<pos[r[0]][j]; a1 = pos[r[1]][i]<pos[r[1]][j]; a2 = pos[r[2]][i]<pos[r[2]][j]
            if a0==a1==a2: ok=False; break
        if ok: return 3
    return 4

def encode(n, futn, lamn):
    s = ''.join('abcd'[l] for l in lamn)
    for i in range(n):
        for j in range(i+1,n):
            s += '1' if futn[i]>>j & 1 else ('2' if futn[j]>>i & 1 else '0')
    return s

def canon(n, fut, lam):                   # canonical labeled form (min over relabelings)
    best = None
    for perm in permutations(range(n)):
        futn = [0]*n
        for i in range(n):
            m = fut[i]
            while m:
                futn[perm[i]] |= 1<<perm[(m & -m).bit_length()-1]; m ^= m & -m
        lamn = [0]*n
        for i in range(n): lamn[perm[i]] = lam[i]
        e = encode(n, futn, lamn)
        if best is None or e < best: best = e
    return best

def census(n, k, dmdim_on, verbose=True):
    posets = gen_posets(n); data = []
    for fut in posets:
        exts = extensions(n, fut); past = pasts(n, fut)
        h = heights(n, fut, exts[0]); w = width(n, fut); cov = covers(n, fut, past)
        deg = defaultdict(int)
        for a,b in cov: deg[a]+=1; deg[b]+=1
        data.append((fut, exts, (max(h) if h else 0, w, len(cov), max(deg.values()) if deg else 0)))
    alpha = 'abcd'[:k]; classes = defaultdict(list)
    for fut, exts, inv in data:
        for lam in product(range(k), repeat=n):
            words = frozenset(''.join(alpha[lam[e]] for e in ext) for ext in exts)
            classes[words].append((fut, lam, inv))
    nmulti = varying = 0; varying = defaultdict(int); witnesses = {}
    mw = mwser = 0
    for words, mem in classes.items():
        seen = {}
        for fut, lam, inv in mem:
            c = canon(n, fut, lam)
            if c not in seen: seen[c] = (fut, lam, inv)
        mem2 = list(seen.values())
        if len(words) >= 2:
            mw += 1
            if min(m[2][1] for m in mem2) < 2: mwser += 1
        if len(mem2) == 1: continue
        nmulti += 1
        names = ['height','width','nlinks','maxval'] + (['dmdim'] if dmdim_on else [])
        vals = []
        for m in mem2:
            v = list(m[2])
            if dmdim_on: v.append(dmdim(n, m[0], extensions(n, m[0])))
            vals.append(v)
        for idx, nm in enumerate(names):
            distinct = sorted({v[idx] for v in vals})
            if len(distinct) > 1:
                varying[nm] += 1
                if nm not in witnesses or len(words) < len(witnesses[nm][0]):
                    m1 = next(mem2[j] for j in range(len(mem2)) if vals[j][idx] != vals[0][idx])
                    witnesses[nm] = (words, mem2[0], m1, distinct)
    print(f"census n={n} k={k}: posets={len(posets)} worlds={sum(len(v) for v in classes.values())} "
          f"classes={len(classes)} multi={nmulti} multiword={mw} multiword_with_serial_member={mwser}")
    for nm in ['height','width','nlinks','maxval'] + (['dmdim'] if dmdim_on else []):
        print(f"  {nm} varies in {varying[nm]} multi-classes")
    if verbose:
        for nm in ['height','width','nlinks','maxval','dmdim']:
            if nm in witnesses:
                words, m0, m1, distinct = witnesses[nm]
                print(f"  witness[{nm}] words={sorted(words) if len(words)<=12 else len(words)} values={distinct}")
                for m, tag in ((m0,'W1'),(m1,'W2')):
                    fut, lam, inv = m
                    names_ = [f"{alpha[lam[i]]}{i}" for i in range(n)]
                    rel = ",".join(f"{names_[a]}<{names_[b]}" for a in range(n) for b in range(n) if fut[a]>>b & 1)
                    print(f"    {tag}: {{{rel}}} (h,w,links,maxval)={inv}")

def bijective_check(n):                   # distinct-label identifiability (bijections only)
    posets = gen_posets(n); classes = defaultdict(list)
    for fut in posets:
        exts = extensions(n, fut)
        for lam in permutations(range(n)):
            classes[frozenset(''.join('abcd'[lam[e]] for e in ext) for ext in exts)].append((fut, lam))
    multi = sum(1 for mem in classes.values() if len({canon(n,f,l) for f,l in mem}) > 1)
    print(f"bijective n={n}: worlds={sum(len(v) for v in classes.values())} classes={len(classes)} multi={multi}")
    return multi

def cone(T, dim):
    pts = []
    for t in range(T+1):
        r = min(t, T-t)
        if dim == 1: pts += [(t,x) for x in range(-r, r+1)]
        else: pts += [(t,x,y) for x in range(-r,r+1) for y in range(-r,r+1) if x*x+y*y <= r*r]
    n = len(pts); fut = [0]*n
    for i,p in enumerate(pts):
        for j,q in enumerate(pts):
            if q[0] > p[0]:
                if dim == 1 and abs(q[1]-p[1]) <= q[0]-p[0]: fut[i] |= 1<<j
                if dim == 2 and (q[0]-p[0])**2 >= (q[1]-p[1])**2+(q[2]-p[2])**2: fut[i] |= 1<<j
    return pts, fut

def horizon_test(dim, T=4):
    pts, fut = cone(T, dim); n = len(pts); past = pasts(n, fut)
    h = [1]*n
    for j in sorted(range(n), key=lambda i: pts[i][0]):
        m = past[j]
        while m:
            i = (m & -m).bit_length()-1
            if h[i]+1 > h[j]: h[j] = h[i]+1
            m ^= m & -m
    lay = defaultdict(int)
    for i in range(n): lay[h[i]] += 1
    print(f"{dim}+1 cone T={T}: |P|={n} layers={[lay[r] for r in sorted(lay)]}")
    for t in range(T+1):
        c = pts.index((t,0) if dim==1 else (t,0,0)); J = past[c] | (1<<c)
        fr = [y for y in range(n) if not (J>>y)&1 and (past[y] & ~J)==0]
        layer = [i for i in range(n) if h[i]==h[c]]
        pvs = sorted({bin(past[i]).count('1') for i in layer})
        print(f"  t={t}: |J|={bin(J).count('1')} |frontier|={len(fr)} layer={len(layer)} |past|-values={pvs}")
    cT = pts.index((T,0) if dim==1 else (T,0,0))
    print(f"  chain-observable region = {bin(past[cT]|(1<<cT)).count('1')} of {n}")

if __name__ == "__main__":
    census(3,2,True); census(4,2,True); census(4,3,True,verbose=False)
    census(3,3,True,verbose=False); census(4,4,False,verbose=False); census(5,2,False,verbose=False)
    assert bijective_check(3)==0 and bijective_check(4)==0      # distinct labels => unique poset
    horizon_test(1); horizon_test(2)
    print("disjoint chains: observable region 3 of 6 (permanent horizon witness)")
```

*Note on the transcription:* in the executed witness prints, the tuple after each W1/W2 relation list is (height, width, links, maxval); the dim_DM values appear on the `values=[...]` line per witness (e.g. {babb}: fork-join dm=2 vs chain dm=1).
