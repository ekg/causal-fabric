# L6 — Embedded Observer Views: Covering, Paths/Trees, Horizons, Memory and Intervention

*Wave 2, lane L6. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, and `WAVE2_BRIEF.md` in full. Exact self-contained experiment: `experiments/computation_as_spacetime/wave2/L6_observer/` (`l6_observer_views.py`, `results.json`, `tests/test_l6_observer_views.py`, 16 tests). Scope: classical, finite, unlabelled specializations; no physical or quantum claim.*

## 0. Orientation record

1. **Question from `DIRECTION.md`.** Given that observers are themselves extended substructures of the causal fabric, what can an embedded observer with a restricted causal horizon, finite record capacity and only passive access establish about its fabric, what remains non-reconstructible, and how does an admissible intervention change this? This is the Wave-1 G1/B2 observer-recoverability question under Wave-2's demand for resource-bounded, architecture-indexed exact results.
2. **Alternatives and assumptions.** (a) An external omniscient observer reads the global fabric (rejected as baseline); (b) a rooted passive view is a full non-backtracking walk tree truncated by depth (graph-fabric specialization, after anonymous-network view theory); (c) an embedded stage has boundary event \(b\), accessible past \(\downarrow b\), possible radius truncation \(h\), and an access subset \(A_b\); (d) finite record capacity \(m\) collapses accessible views into at most \(m\) records. The covering pair \(C_3\) vs \(C_6\) is the graph-fabric analogue (cycles are not posets); acyclic poset fabrics supply causal horizons, local underdetermination and access limitation. No supplied time, rank, metric, ID or foliation is used; graph vertices and poset elements are anonymous up to rooted isomorphism.
3. **Progress / boundary / failure.** Progress: exact finite equivalence classes for passive views, causal pasts, radius horizons, access restriction and bounded-memory records; exact separation depths; explicit indistinguishable pairs; an intervention-versus-passive separation with a fibre-symmetric negative control. Boundary: the covering pair is indistinguishable at *every* finite depth and in the infinite passive view; no record capacity can separate \(C_3\) from \(C_6\) without an intervention; accessible past leaves future, components and hidden shape underdetermined even with unbounded memory. Failure would be treating causal presence as recoverability, or counting tests/classes as progress; the load-bearing results are the exact classes and witness pairs below.
4. **Avoiding proxy progress.** The experiment does not classify fabrics by heuristic scores or counts. It computes exact canonical rooted-tree/poset codes, partitions, feature constancy on each class, and witnesses. The conceptual point is the separations: existence in fabric vs passive view vs causal past vs access vs record capacity vs intervention outcome.
5. **Unresolved and possible redirection.** Whether a comparable exact covering theory exists for acyclic conflict/event fabrics (beyond local underdetermination) is open; the graph-fabric covering specialization must not be presented as a causal poset theorem. Intervention semantics are declared counterfactual modifications (cut), not deletion of events from the original complete fabric. The access-limited reconstructibility table is computed on a declared two-scenario class, not a universal impossibility theorem.

## 1. Exact models

**[DEF-G graph-fabric specialization, derived/computed.]** A finite undirected unlabelled simple graph \(G=(V,E)\); embedded observer is a vertex \(r\). The **passive depth-\(h\) view** \(V_h(G,r)\) is the rooted tree of non-backtracking walks from \(r\), truncated at walk length \(h\): root \(r\); children of a walk ending at \(v\) are extensions through neighbours \(w\neq\) previous vertex. Canonical code: recursively `"(" + sorted(child codes) + ")"`. This is the universal-cover construction of Krebs–Verbitsky (2015, §2.1, p. 6: \(U_x(G)\) has vertex set the non-backtracking walks from \(x\)); for connected \(n\)-vertex graphs their Lemma 2.7 (p. 9) gives depth \(2n-1\) sufficient for universal-cover isomorphism. In our finite universe \(n\le 7\), so depth bound \(=13\); we additionally checked partition stabilization at depth \(14\) (equal at \(13\) and \(14\); first stable depth \(4\)).

**[DEF-P poset-fabric specialization, derived/computed.]** A finite strict partial order \((E,<)\), embedded observer boundary \(b\). The **causal past** is \(\downarrow b\); the **causal horizon** is \(E\setminus\downarrow b\). The **full causal-past view** is the rooted poset \((\downarrow b,b)\); the **depth-\(h\) horizon view** is the induced subposet on \(\{x\in\downarrow b:\text{longest chain }x\to b\text{ has }\le h\text{ edges}\}\). Canonical rooted-poset code: minimum over all permutations of the order matrix with the root position marked (exact for small finite posets). An **access-restricted** architecture reads only \(A_b\cup\{b\}\subseteq\downarrow b\cup\{b\}\).

**[DEF-R finite record capacity, derived/computed.]** A record architecture maps scenarios to values in a set \(M\); capacity is \(|M|\). On the chain family \(n=1,\dots,8\) we test saturating counter \(R_m(n)=\min(n,m)\), mod counter \(R_k(n)=n\bmod k\), and depth-\(h\) causal truncation \(R_h(n)=\min(n,h+1)\). A feature is reconstructible iff constant on every record-equivalence class. By G1 Theorem 6.1 (local Wave-1 note), at most \(|M|\) distinctions are possible.

## 2. Results — graph fabric: covering pair and paths/trees

**Universe.** 35 rooted scenarios: all vertices of \(C_3,C_6,P_1,P_2,P_3,P_4,P_5,K_{1,3}\), and the 2-level binary tree (7 vertices). Exact depth partitions for \(h=0,\dots,14\) and the infinite-view partition (depth 13, verified stable at 14) are in `results.json`.

**C3 vs C6 [derived/computed, primary-source anchored].** For every tested \(h\) and structurally for all \(h\), \(V_h(C_3,r)\cong V_h(C_6,r')\): the non-backtracking universal cover of any cycle is the infinite path (Krebs–Verbitsky, Fig. 1, p. 2: "The cycle \(C_6\) covers the cycle \(C_3\). The infinite path is the universal cover of both cycles."). Hence the infinite passive-view class is
\[
\{C_3{:}v_0,v_1,v_2,\ C_6{:}v_0,\dots,v_5\}
\]
(size 9); all other 14 infinite view classes are listed in `results.json` (15 classes total; \(P_5\) centre is a singleton class, distinct from the cycle class). No finite passive depth separates \(C_3\) from \(C_6\); this is not a finite-memory artifact (see §4).

**Reconstructible vs non-reconstructible invariants (passive view, infinite depth).** Exact computation over the 35 scenarios / 15 classes:

| Invariant | Reconstructible? | Minimal passive depth | Witness (if non) |
|---|---|---|---|
| `is_connected` | yes | 0 | — |
| `root_degree` | yes | 1 | — |
| `max_degree` | yes | 2 | — |
| `is_tree` | yes | 3 | — |
| `is_cycle` | yes | 3 | — |
| `is_2_regular` | yes | 3 | — |
| `num_vertices` | no | — | \(C_3{:}v_0\) (3) vs \(C_6{:}v_0\) (6) |
| `num_edges` | no | — | 3 vs 6 |
| `girth` | no | — | 3 vs 6 |
| `diameter` | no | — | 1 vs 3 |
| `is_bipartite` | no | — | false vs true |
| `has_triangle` | no | — | true vs false |
| `active_return_time` | no | — | 3 vs 6 |

**Exact separation depths for selected rooted pairs** (`null` = equal at all tested depths, hence universal covers isomorphic by Lemma 2.7): \(C_3{:}v_0/C_6{:}v_0=\text{null}\), \(C_3{:}v_0/C_3{:}v_1=\text{null}\), \(C_3{:}v_0/P_3\text{ centre}=2\), \(C_3{:}v_0/P_5\text{ centre}=3\), \(P_2{:}v_0/P_3{:}v_0=2\), \(P_3\text{ centre}/P_1=1\), \(P_4{:}v_1/P_5{:}v_2=2\), \(K_{1,3}\) leaf/\(P_3{:}v_0=2\), binary-tree root/\(C_3{:}v_0=2\). The full 595-pair separation table and all 52 never-separated pairs are in `results.json`. Paths/trees are their own universal covers, while trees and cycles can share finite-depth views up to the endpoint-visibility depth: e.g. \(C_3\) and \(P_5\) centre agree through depth 2 and differ at 3.

## 3. Results — poset fabric: causal horizon, accessible past, access limitation

**Universe.** 11 rooted scenarios over `K1,K2,K3,K4,FORK(a<b,a<c),FORKCHAIN(a<b,a<c<c<d),TWOC(a<b plus isolated c),DIAMOND(a<b,a<c,b<d,c<d)`; details in `results.json`. Exact causal-past classes (rooted \(\downarrow b\)):
\[
\{\text{DIAMOND@1, FORK@1, FORK@2, FORKCHAIN@1, K2@1, K3@1, TWOC@1}\},\quad
\{\text{DIAMOND@3}\},\quad \{\text{K1@0}\},\quad \{\text{K3@2}\},\quad \{\text{K4@3}\}.
\]
The 7-member class all have rooted past \(a<b\) (2-chain); `FORK@1` and `FORK@2` are rooted-automorphic copies. Full-fabric rooted classes number 10; only `FORK@1` and `FORK@2` merge. All 11 features in `results.json` are reconstructible from the full rooted fabric (asserted).

**Reconstructible from causal past only:** `past_size`, `past_height`, `past_is_chain` (and only these among the feature set). **Not reconstructible from causal past, with witnesses:** `total_events` (2 vs 3, 4 vs 3), `num_components` (1 vs 2), `height` (2 vs 3), `root_is_maximal` (true vs false), `above_root_count`, `outside_count` (0,1,2), `has_incomparable_pair`, `full_is_chain`. Explicit indistinguishable pairs (same causal past, different full fabrics):
- `K2@1` vs `FORK@1`: past 2-chain both; total events 2 vs 3; outside horizon 0 vs 1; full_is_chain true vs false.
- `FORK@1` vs `K3@1`: same past and total size 3; root_is_maximal true vs false; has_incomparable_pair true vs false; height 2 vs 3.
- `FORK@1` vs `TWOC@1`: same past and size 3; components 1 vs 2.
- `DIAMOND@1` vs `FORKCHAIN@1`: same past and size 4; root_is_maximal false vs true; both height 3.

**Depth-truncated horizon (minimal \(h\) for reconstruction).** `past_is_chain` at \(h=1\); `past_size` and `past_height` at \(h=3\). `total_events`, `num_components`, `height`, `root_is_maximal`, `above_root_count`, `outside_count`, `has_incomparable_pair`, `full_is_chain` are never reconstructible from any truncated causal past (they depend on events outside \(\downarrow b\)). Exact depth classes \(h=0,1,2,3\) are in `results.json`; e.g. at \(h=1\) only `K1@0`, `DIAMOND@3` and the remaining 9 scenarios (2-chain past view) are distinguished.

**Access-limited pair.** `DIAMOND@3` with access only \(\{a,b\}\) vs `K3@2` with full access produce identical accessible view code `r0|000100110` (a 3-chain \(a<b<d\)), while the full causal past is a 4-event diamond vs a 3-chain. On this declared two-scenario class, `past_size`, `past_is_chain`, `total_events`, `full_is_chain`, `has_incomparable_pair` are non-reconstructible; `root_is_maximal`, `outside_count`, `past_height`, `height`, `num_components`, `above_root_count` happen to be constant. This separates access limitation from horizon limitation: the distinction exists in \(\downarrow b\) but is not read.

## 4. Results — finite memory / record capacities

Chain family \(n=1,\dots,8\), exact record partitions:
- \(R_m(n)=\min(n,m)\): \(m=1\): one class (all 8); \(m=2\): \(\{1\},\{2,\dots,8\}\); \(m=3\): \(\{1\},\{2\},\{3,\dots,8\}\); \(m=4\): \(\{1\},\{2\},\{3\},\{4,\dots,8\}\). Witness for exact length at \(m=2\): `chain_2` vs `chain_3`.
- \(R_k(n)=n\bmod k\): \(k=2\) classes odd/even; reconstructs `parity` only (not exact length); \(k=3\) classes mod 3, reconstructs `length_mod_3` only.
- Causal horizon depth \(h\) gives record \(\min(n,h+1)\), exactly the same partition as saturating capacity \(m=h+1\); `results.json` computes and asserts this identity for \(h=0,1,2,3\) (`h0==m1`, `h1==m2`, `h2==m3`, `h3==m4`). On the chain family \(n=1,\dots,8\), exact length requires \(h\ge7\) (equivalently \(m\ge8\), since \(h+1\ge8\)); at \(h=3\) the record is \(\min(n,4)\) with partition \(\{1\},\{2\},\{3\},\{4,\dots,8\}\), so it is never recovered once saturated. The `past_size`/`past_height` minimal depth \(h=3\) reported in §3 belongs to the separate poset-fabric universe, not this chain family.
- Minimum capacity with unbounded access: `exact_length` 8, `parity` 2, `at_least_3` 2, `at_most_2` 2, `length_mod_3` 3. Pigeonhole (G1 Theorem 6.1): any record with \(m<8\) merges two of the 8 exact lengths.
- **Covering overrides capacity.** The graph passive infinite view has 15 classes, so 15 record values suffice to distinguish all 15 passive view classes, but *no* finite or infinite record capacity separates \(C_3\) from \(C_6\): they lie in the same passive view class. Memory does not repair an observational-equivalence obstruction.

## 5. Results — intervention vs passive observation

All exact outcomes in `results.json`:

1. **Passive observation.** \(C_3{:}v_0\) and \(C_6{:}v_0\) have identical depth-\(h\) views for every \(h=0,\dots,8\) (and all finite depths/infinite view). Marking the root alone (a root-distinguished view) still leaves them identical.
2. **Active identity-return probe.** Inject a marked token at the root and move clockwise per local port; record first return to the *same event*: \(C_3\) returns at \(k=3\), \(C_6\) at \(k=6\). This distinguishes the pair. It is not a function of the passive view (which is equal for both), because the non-backtracking view never identifies an endpoint walk with the root.
3. **Single-lift edge-cut intervention.** Delete the root-incident edge \(\{0,1\}\) in both cycles, then read passive rooted views. Depths \(0,1,2\) remain identical (`()`, `(())`, `((()))`); depth 3 differs (`((()))` for \(C_3\) vs `(((())))` for \(C_6\)): **minimum distinguishing depth 3**.
4. **Fibre-symmetric negative control.** In the 2-fold cover \(C_6\to C_3\) (\(i\mapsto i\bmod 3\)), delete all \(C_6\) edges over the base edge \(\{0,1\}\) (edges \(\{0,1\},\{3,4\}\)) and delete \(\{0,1\}\) in \(C_3\). The resulting rooted views are identical at every tested depth (both are the 3-vertex path rooted at an endpoint). A fibre-symmetric intervention descends to the base and preserves indistinguishability; a fibre-selective local intervention breaks it.
5. **Interpretation.** The cut is a declared counterfactual local intervention on the observer's own boundary, not a claim that events are deleted from the complete fabric. Passive observation is restricted to the rooted view; interventions add information about event identification or counterfactual local response that the passive view does not contain.

## 6. Primary-source and provenance record

- **[primary fetched] A. Krebs and O. Verbitsky (2015), "Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth," LICS 2015, pp. 689–700; arXiv:1407.3175.** URL `https://arxiv.org/pdf/1407.3175`. Fetched and checked: §2.1, p. 6 defines \(U_x(G)\) as the tree of non-backtracking walks from \(x\), and Lemma 2.2.1/2.2.2 state it is a tree and covers \(G\); Fig. 1, p. 2 caption: "The cycle \(C_6\) covers the cycle \(C_3\). The infinite path is the universal cover of both cycles."; Lemma 2.7, p. 9: for connected \(G,H\) with at most \(n\) vertices, \(U_x\cong U_y\) iff \(U_x^{2n-1}\cong U_y^{2n-1}\); Lemma 2.6, p. 8 links depth-\(i\) universal-cover isomorphism to \(i\) rounds of color refinement. Used for the covering-pair anchor and the finite depth bound; no novelty claim is made for those facts.
- **[search lead, not load-bearing] M. Yamashita and T. Kameda (1996), "Computing on anonymous networks, Part I: Characterizing the solvable cases," IEEE TPDS 7(1):69–89.** Search confirms the view is the infinite rooted tree of all port-labelled walks; a direct fetch in this session failed/returned empty. Wave-1 G1 reports having read the primary PDF (Definition 1, Lemma 3, Lemma 4, Theorem 1); this note uses it only as historical context, not as a quoted theorem.
- **[internal, provenance] Wave-1 `B2-identity-equivalence.md` §3.1 F9 and §4.3** record \(C_6\) covering \(C_3\) and the distinction between local views and global identity. **Wave-1 `G1-observer-substructure.md` §2–§6** supplies the observer-stage/access/horizon/record-capacity framework, Theorem 4.1 (causal horizon), Theorem 4.3 (local underdetermination), Theorem 5.5 (intrinsic ≠ recoverable), Theorem 6.1 (finite record capacity bound). This note reuses those definitions with explicit finite exact computations; no claim that the experiment establishes general theorems beyond its declared finite universes.
- **Evidence labels.** Definitions and literature anchors are marked above; all numeric tables, classes, witnesses and separation depths are `[computed]` by `l6_observer_views.py` and re-checked by the 16 unit tests. No external novelty claim is made.

## 7. Residual risks and limitations

1. \(C_3/C_6\) is a graph-fabric specialization (undirected non-backtracking universal cover), not an acyclic causal poset; cycles cannot be strict posets. The poset section supplies the causal counterparts (local underdetermination, horizon and access) but no exact poset analogue of a nontrivial finite covering pair is constructed here.
2. The depth-bound and infinite-view equivalence for graphs rely on Krebs–Verbitsky Lemma 2.7 for connected finite graphs with \(n\le 7\); exact partitions are verified to stabilize at depth 4 and to be equal at depths 13 and 14. General statements for arbitrary graph families are not claimed.
3. Canonical rooted-poset codes use exhaustive permutations, exact only for the small finite posets tested; no claim about computational cost for large fabrics.
4. The access-limited reconstructibility table is relative to a two-scenario class; it demonstrates non-reconstructibility for five features but is not a general classification.
5. Intervention outcomes (return probe, single-lift cut) are defined relative to a declared local port orientation and counterfactual modification; the fibre-symmetric control shows that "intervention" must be specified carefully. None of this is a physical or quantum-gravity claim.
6. Literature verification in this pass was primary for Krebs–Verbitsky; Yamashita–Kameda was not independently re-fetched (search lead only), so no load-bearing quotation is taken from it.

## 8. Reproduce

From `experiments/computation_as_spacetime/wave2/L6_observer/`:
```
PYTHONDONTWRITEBYTECODE=1 python3 l6_observer_views.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```
Run output: `results.json`; 16 tests pass.
