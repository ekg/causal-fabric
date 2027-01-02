# R7 — Wave-3 Visual Explorations: Causal-Effective Geometry, Covering Twins, Repair and Lineage

**Lane:** `experiments/computation_as_spacetime/wave3/R7_visuals/` (Wave 3).
**Governing documents read in full:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md`; Wave-2 `README.md`, `L7_visualizations/README.md`, `verify_all.py`, `L6_observer_views.md`, `T2_resource_forcing_geometry.md`, `T8_objects_identity_replacement.md`, and Wave-2 `L7_visualizations.md`.
**Evidence labels:** `[C]` exact finite computation in the generator/tests; `[H]` internal definitions/results cited from the named Wave-2 note; `[P]` primary source read (full text/abstract as noted); `[A]` abstract/metadata only.

## Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** What organization must a causal fabric possess for sustained, generative computation? R7 visualizes three load-bearing distinctions from that question: (a) bounded local computation can be realized in geometries with different effective influence, volume growth and bottlenecks, so low diameter is not dimension; (b) an embedded observer's passive view may be identical across non-isomorphic fabrics (covering twins), with interventions separating them only when they break the covering symmetry; (c) persistence of an object under damage/repair and replacement is structural continuity through a thread, while the complete fabric retains every damaged and replaced event.
2. **Alternatives, competing formulations, assumptions.** (a) Geometry as supplied coordinates/metric vs derived BFS/effective-influence relation; we supply only a finite graph for the drawing and derive ball profiles, diameter, radius and separators. (b) Observer equivalence as graph isomorphism vs rooted non-backtracking universal-cover equivalence; we use the covering-pair specialization and explicitly do not claim it is an acyclic causal-poset theorem. (c) Identity as event identity vs thread/structural continuity; we assume the Wave-2 T8 schema/interface/damage-record framework and finite classical-definite fabrics. All graphs are finite, small, and explicitly declared specializations.
3. **What counts as advance, boundary, failure.** Advance: exact, visually intelligible comparisons that separate single scalars from profile/separator structure, and that exhibit symmetry-dependent intervention effects. Boundary: N=15 radius ties at 3 (a single depth scalar does not separate the three geometries); the covering pair remains indistinguishable at every passive depth and under fibre-symmetric cuts; without redundancy the record collides and exact repair is impossible; a Y-poset has two indistinguishable successors. Failure: treating layout/colour as geometry, claiming asymptotic or physical results, treating covering twins as an acyclic poset theorem, or treating repair as deletion from the complete fabric.
4. **Avoiding substitute progress.** The figures are not theorem-count or citation-count artifacts. Their value is the exact separation of what a passive observer/record can and cannot distinguish, and the demonstration that different structural profiles (separator, diameter, ball growth) carry distinctions that a single scalar (radius) loses.
5. **Unresolved / redirection.** Asymptotic depth/volume/separator bounds under matched local budgets; an exact covering/folding theory for acyclic event/configuration fabrics (not only graph-fabric covers); intrinsic schema selection and canonical lineage without an anchor; self-repair as a causally supported substructure; and repair closure as a generativity condition. R7 supports the Wave-3 priorities 5, 6 and 9 by exact finite fixtures only.

## 1. Exact finite constructions and results

All numbers below are `[C]` by `generate_visuals.py` and re-checked by `test_visuals.py` (stdlib `unittest`). The three outputs are deterministic self-contained SVGs under `outputs/`.

### 1.1 Grid vs tree vs expander (Fig. 1)

Networks: grid `P3 □ P5`, perfect binary tree `T15`, 4-regular circulant `Z15(±1,±4)`; all `N=15`, bounded degree ≤4. Local model: one-bit monotone OR signal propagation with closed-neighbourhood fan-in ≤ `max_degree+1` ≤5. With one distinct source bit per vertex and no cancellation, the exact set of sources influencing vertex `v` at time `t` is the closed graph ball `B(v,t)`; checked by bitmask propagation for every `t` and `v` (`[C]`; 15×`(diameter+1)` checks per graph).

| Network | `|E|` | max deg | diameter | radius | exact min balanced vertex separator | marked-root balls `t=0..ecc` | levels from root |
|---|---|---|---|---|---|---|---|
| `P3 □ P5` | 22 | 4 | 6 | 3 | 3 (witness `{1,7,12}`) | `1,3,6,9,12,14,15` (corner 0) | `1,2,3,3,3,2,1` |
| `T15` | 14 | 3 | 6 | 3 | 1 (witness `{0}`) | `1,3,7,15` (root 0) | `1,2,4,8` |
| `Z15(±1,±4)` | 30 | 4 | 3 | 3 | 6 (witness `{0,1,3,6,8,9}`) | `1,5,13,15` (any vertex) | `1,4,8,2` |

Separator minima are exhaustive over all subsets up to the minimum `[C]`. The radius ties at 3 in all three; the finite geometry contrast is carried by diameter, exact balanced separator and ball growth. The footer records marked-source `t=2` ball = 6, 7, 13 and explicitly says low diameter/high connectivity is not spatial dimension; the grid is a declared 2-D specialization, not an inferred dimension. T2 Prop. 2.4 (`[H]`) gives the related same-parity asymptotic table (grid `Θ(√n)` vs tree/expander `O(log n)` depth); it is context only and is not computed at scale here. Linial (1992) is the primary anchor for the radius/`t`-neighbourhood model (`[P]`: p. 194, every node's time-`t` data are the nodes at distance ≤`t`, and every function can be computed in `O(diameter)`).

### 1.2 Covering twins (Fig. 2)

`C6` covers `C3` by `π(i)=i mod 3`; checked edge-preserving, locally bijective on neighbours, fibres `{0:[0,3],1:[1,4],2:[2,5]}` of size 2, each base edge has 2 lifts `[C]`. Passive rooted non-backtracking view codes agree for `h=0..8` (and structurally for every `h`; each view is a degree-2 root with two rays, i.e. the infinite path universal cover), while global invariants differ: `|V|` 3 vs 6, girth 3 vs 6, bipartite False vs True, diameter 1 vs 3.

Interventions `[C]`: active identity-return probe gives return time 3 (C3) vs 6 (C6); single-lift edge cut `{0,1}` in both gives equal views at depths 0–2 and first separation at depth 3; fibre-symmetric cut (`{0,1}` in C3, both lifts `{0,1},{3,4}` in C6) preserves the covering map and gives equal views at all tested depths 0..6. This parallels the Wave-2 L6 covering/intervention results (`[H]` L6 §2–§5), recast as a visual exploration.

Scope qualification: this is a graph-fabric specialization (undirected non-backtracking universal cover), not a covering theorem for acyclic causal posets. Primary anchors: Krebs & Verbitsky (2015), arXiv:1407.3175v2 (`[A]` abstract re-fetched; `[H]` L6 records §2.1 p. 6, Fig. 1 p. 2, Lemma 2.7 p. 9 from the primary PDF: `C6` covers `C3`, the infinite path is the universal cover of both, and depth `2n−1` suffices for connected `n`-vertex graphs); Yamashita & Kameda (1996), *IEEE TPDS* 7(1):69–89 (`[P]` PDF fetched: Def. 1 defines the view as the infinite rooted labelled tree of all walks; Lemma 3 states `T(u)≡T(v)` iff truncated depth `n−1` views agree).

### 1.3 Repair, ambiguous successor, lineage (Fig. 3)

Repair model: finite valid-state set, erasure of coordinate 0, surviving record = remaining coordinates; a deterministic exact decoder exists iff the record map is injective on valid states `[H]` T8 Prop. 3.3 / Cor. 3.4.

- Redundant repetition code `{000,111}`: records `00` vs `11`, injective; exact decoder `{00→000, 11→111}` exists (2/2 states). `[C]`
- No redundancy `{00,10}`: both records `0`; collision `{'0': ['00','10']}`; exact restoration impossible; functional reset to `00` works for both. `[C]`
- **Boundary correction (recorded, no other file edited):** Wave-2 T8 §3.3 states the two-state erasure witness as valid states `{00,11}` with first-bit deletion giving the same record `?0`. Exact enumeration shows `{00,11}` yields records `0` and `1` (distinct, injective); the correct two-state collision witness is `{00,10}` (or any pair differing only in the erased coordinate). Verified in `test_t8_as_written_witness_is_not_a_collision`. `[C]`
- Ambiguous successor Y-poset `p<q`, `p<r`, `q∥r`: one-event schema with `A={p}` has two valid successors `{q}` and `{r}`; automorphisms fixing `p` number 2 (swap `q,r`), so no purely structural predicate selects one (T8 Prop. 3.2) `[C]`.
- Lineage in complete fabric: chain `a0<a1<b0<b1<c0<c1`; supports `A={a0,a1}`, `B={b0,b1}`, `C={c0,c1}` each 2-chain, pairwise disjoint, `B⊆↑A`, `C⊆↑B`, thread `A⇒B⇒C` connected; all 6 events retained `[C]`. Nonempty-interface witness `A={a,b}`, `B={a,c}`, `a<b`, `a<c`, `b∥c`: interface `{a}`, interiors disjoint, `B⊆↑A`, both 2-chains `[C]`. This realizes T8 D3–D5 / Prop. 3.1 (`[H]`).

## 2. Figures, tests, runner, evidence

- `outputs/fig1_grid_expander_tree.svg`, `outputs/fig2_covering_twins.svg`, `outputs/fig3_repair_lineage.svg`: deterministic self-contained SVGs (no scripts, images, external links, CSS imports or URLs; only inline vector primitives and text).
- `generate_visuals.py`: stdlib only (`argparse`, `itertools`, `math`, `collections`, `pathlib`, `xml.sax.saxutils`). Recomputes every displayed number.
- `test_visuals.py`: stdlib `unittest`; checks exact metrics, exhaustive separators, ball/influence equality, covering map, view codes, intervention depths, repair records and T8 correction, poset/lineage/interface/automorphism facts, XML validity, self-containment, determinism, freshness, and presence of README/runner/note.
- `run_lab.py`: Wave-3 runner/index; default read-only checks of the committed Wave-2 verification summary and R7 outputs/tests; optional `--wave2-verify` runs Wave-2 `verify_all.py` on a temporary copy (13 s class).
- `README.md`: complete Wave-2 L1–L8 + Wave-3 R7 lab index and R7 documentation.

## 3. Limitations and residual risks

1. Exact results are confined to `N=15` graphs, `C3/C6`, and the listed finite state/poset models; no asymptotic, infinite or universal theorem is established.
2. Separator minima are exact only because `N=15` makes exhaustive subset search feasible; larger graphs would need other methods.
3. Covering twins use an undirected graph-fabric specialization; cycles are not strict posets. An acyclic event-structure/configuration covering theory remains open (Wave-3 priority 9).
4. The repair model is record-theoretic (coordinate erasure), not a causal implementation of repair mechanisms; self-repair as a causally supported substructure is not modeled.
5. Linear layout, axes, colours and node positions are presentation only; no physical geometry, dimension, curvature, quantum or biological claim is made.
6. Primary-source checks: Linial (1992) PDF fetched (`courses.csail.mit.edu/6.852/08/papers/Linial.pdf`, SIAM J. Comput. 21(1):193–201); Yamashita & Kameda PDF fetched (`www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf`, pp. 1, 6–10); Krebs & Verbitsky abstract fetched (`arxiv.org/abs/1407.3175`, v2); L6's earlier full-PDF page citations reused for Krebs & Verbitsky. No novelty claim is made for the graph-theoretic or covering facts; the exact finite tables and the T8 witness correction are self-contained `[C]` checks.
