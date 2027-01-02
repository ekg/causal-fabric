# R6 — Infinite / Locally Finite Causal Fabrics, Finite-Witness vs Cofinal Obstructions, Covering/Fibration Twins and Causal-Horizon Limits

*Wave 3, Computation as Spacetime laboratory. Self-contained Python 3 standard
library only; reads no repository files; running `r6_infinite_obstructions.py`
regenerates `results.json` next to the script.*

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Conceptual question.** Wave-3 priority 3: extend finite-witness obstruction
   results beyond finite-valued finitary CSPs, and ask what locally finite
   fabrics separate (local finiteness, past finiteness, cover generation,
   bounded valency, infinite chains) without assuming a global clock, lattice,
   metric or dimension. Priority 6 adds acyclic conflict-fabric covering twins
   and causal-horizon limits: what can a passive rooted causal past see?
2. **Alternatives tested.** (i) local finiteness + finite constraints force
   finite obstructions; (ii) non-compact local state or an infinitary cofinal
   condition admits only cofinal/infinite-witness obstruction; (iii) covering
   twins share every rooted past view yet differ in event count, maximal-event
   count and configuration count; (iv) two fabrics can share every finite
   approximated past view yet differ beyond an unobservable causal horizon.
3. **Advance / boundary / failure.** *Advance:* exact finite-window tables for
   9 infinite-family schemas with explicit symbolic certificates; exact finite
   witnesses for triangle and odd-cycle CSPs; two explicit escape constructions
   (`N`-valued decrement and `FIN` on `2^N`) where every finite subset is
   satisfiable but no global section exists; exact 2- and 3-sheet acyclic
   conflict-fabric covers of the diamond with identical rooted past views and
   exact past-view isomorphism witnesses; horizon-limit pairs. *Boundary:*
   finite-domain finitary constraints have finite witnesses (Cowen CCT), while
   infinite local domain and cofinal conditions escape any finite witness;
   passive past views cannot read the future horizon, and the finite truncation
   of the infinite merged binary tree introduces boundary leaf links. *Failure:*
   presenting a finite window table as a proof of an infinite claim, or reading
   the cover twins as physically distinct spacetimes — the claims are symbolic
   and combinatorial only.
4. **Avoiding proxy progress.** Numbers of families/checks are not progress.
   The load is carried by exact separations (each row has an algebraic
   certificate), exhaustive finite enumerations, independent recomputation
   checks, and explicit controls (twisted view map rejected; no single history).
5. **Unresolved.** Infinite family statuses are symbolic statements backed by
   finite windows, not machine-checked infinite proofs. `P_fin_N` is countable,
   directed, past-finite and cofinally chained, so it witnesses the failure of
   the usual finite-domain compactness route without any cofinal obstruction.
   The stored conflict relation of the cover twins is oriented (asymmetric);
   see the caveat below.

## TypeError fix (this pass)

`r6_infinite_obstructions.py` previously raised
`TypeError: '<' not supported between instances of 'str' and 'int'` when
computing `N_with_top` windows, because events mix ints `0..N-1` with the top
symbol `"T"` and `downset`, `interval` and `covers` used default tuple/`sorted`
ordering.

- `downset(...)` and `interval(...)` now sort elements with `key=str`.
- `covers(...)` sorts output pairs with
  `key=lambda pair: (str(pair[0]), str(pair[1]))`.
- Exact set semantics are unchanged: each function returns the same elements
  as before, only in a deterministic `str`-keyed order; all comparisons and
  set-based checks continue to operate on sets. `results.json` was regenerated
  after the fix.

`results.json` SHA-256:
`64153be3b03ba1488620a8efb23f1fed20a90c6f9855fb74c1b95e4455c0d694`
(27,387 bytes).

## Files

- `r6_infinite_obstructions.py` — whole experiment (stdlib only; deterministic;
  full run ~65 s because `is_strict_poset` checks the depth-9 merged-tree
  window with an exact triple loop; writes `results.json`).
- `results.json` — all exact finite-window / finite-object outputs, symbolic
  statuses and certificates, and the 10 independent checks.
- `tests/test_r6_infinite_obstructions.py` — 10 stdlib `unittest` tests; reads
  committed results, recomputes small exact cases, and regresses the mixed
  int/str sorting fix. Does **not** rebuild the full results.
- `README.md` — this file.
- Research note: `notes/computation_as_spacetime/wave3/R6_infinite_coverings.md`.

Run from this directory:

```bash
python3 r6_infinite_obstructions.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Exact results

### Infinite-family windows (events, relations, links, max interval, max cover valency, max comparability degree)

Windows use parameter `N in {5,7,9}` (`P_fin_N` uses `{3,4,5}`).

| family | window 5 (or 5 for P_fin) | symbolic status (certificate in JSON) |
|---|---|---|
| `N_chain` | n=5, rel=10, links=4, int=5, val=2, cmp=4 | LF, PF, no terminal event; comparability unbounded |
| `Z_chain` | n=11, rel=55, links=10, int=11, val=2, cmp=10 | LF not PF; every element has infinite past and future |
| `N_with_top` | n=6, rel=15, links=5, int=6, val=2, cmp=5 | not LF; terminal limit `T` above all `n`; no immediate predecessor in the limit |
| `parallel_fan` | n=7, rel=11, links=10, int=7, val=5, cmp=6 | not LF; order generated by covers; cover valency unbounded |
| `merged_binary_tree` | n=65, rel=323, links=96, int=65, val=33, cmp=64 | not LF; bounded cover valency; interval `[x,y]` infinite |
| `infinite_antichain` | n=5, rel=0, links=0, int=0, val=0, cmp=0 | LF, PF, no relations, no influence |
| `infinite_fence` | n=11, rel=10, links=10, int=2, val=2, cmp=2 | LF, PF, connected, bounded valency and comparability degree, height 2, no infinite chain |
| `N_x_N_product` | n=25, rel=200, links=40, int=25, val=4, cmp=24 | LF, PF; unbounded past size `(i+1)(j+1)-1` and unbounded width |
| `P_fin_N` | n=8, rel=19, links=12, int=8, val=3, cmp=7 | LF, PF, countable directed, cofinal chain |

Exact separations recorded:
`cover_generation_not_LF=parallel_fan`,
`bounded_cover_valency_not_LF=merged_binary_tree`,
`LF_not_PF=Z_chain`,
`LF_PF_bounded_valency_not_infinite_chain=infinite_fence`,
`incommensurable_past_sizes=N_x_N_product`.

Parallel fan: cover closure equals the order on windows `N=5,7,9`, and
`[x,y]` has sizes `7, 9, 11` (growing despite order generation by covers).

Merged binary tree boundary artifact: depths `1,2,3` give `[x,y]` sizes
`5, 9, 17` and tree-node counts `3, 7, 15`; `y` has lower links `b` plus all
`2^d` boundary leaves in the finite truncation (`depth=1`: `b,t0,t1`), while
`b` has only lower link `x`. In the infinite limit `y` has unique lower link
`b`.

### CSP / global-section obstructions

- **Triangle** `x0 != x1`, `x1 != x2`, `x0 != x2` on binary domains: all 8
  subsets checked, exactly one unsatisfiable subset `[0, 1, 2]`;
  `minimal_unsat_size = 1`, `minimal_unsat_witnesses = [[0, 1, 2]]`.
- **Odd discrete cycles** `k = 3, 5, 7` plus equality (`cycle_length = 4,6,8`):
  each has one minimal unsat witness of size `4,6,8`; no smaller finite
  witness (`has_smaller_finite_witness = False`).
- **Non-compact decrement counter** `q_{n+1} = q_n - 1` on `N` (windows with
  `2,4,6,8,10` edges): every finite subset satisfiable, no global assignment;
  for each window `q0 < N` all fail and `q0 = N` satisfies; valuation unique
  given `q0`.
- **Cofinal `FIN`** (`x_n = 1` for all `n`, and only finitely many `x_n = 1`):
  windows `N = 3, 5, 7` check `2^(N+1) - 1` proper subsets (`15, 63, 255`),
  all satisfiable; `FIN_c` is satisfiable exactly when `c >= N` (`c < N`
  fails); no global assignment exists.

### Covering / fibration twins (diamond base)

Base diamond: 4 events, 6 configurations; rooted past-view codes
`a=(1,(),())`, `b=c=(2,(0,),(0,))`, `d=(4,(0,0,0,0,0,0),(0,0,0,0,0,0))`.

| cover | events | causal rels | conflict pairs | configurations | maximal events |
|---|---:|---:|---:|---:|---:|
| 2-sheet | 8 | 10 | 16 | 11 | 2 |
| 3-sheet | 12 | 15 | 48 | 16 | 3 |

- Every event's rooted `(poset + conflict)` past view equals its base image
  (canonical code equality), and an explicit independent bijection
  `past(ex) -> past(base image)` preserves/reflects order and conflict in
  both covers.
- Fibres: all base events have 2 (2-sheet) or 3 (3-sheet) preimages.
- Configuration count obeys exact formula `1 + sheets*(|Con(base)|-1)`:
  `11` and `16`, independently recomputed by brute force.
- Twisted control mapping `(0,d)` to base `a` is rejected (`False`).
- No single history: no configuration contains all 8 events, yet every event
  belongs to some configuration (11 configurations).
- **Caveat (exact committed output):** `conflict_hereditary = False` for both
  covers. The stored `conflict` set contains only oriented pairs
  `((i,x),(j,y))` for `i < j`; `conflict_hereditary` first requires symmetry,
  whereas `conflict_free_downsets` symmetrizes internally. This is a
  representation/orientation artifact, recorded as computed and not altered in
  this pass.

### Causal-horizon limits

- Finite extension pairs `C2..C6` at the same endpoint: past views equal in
  all 5 pairs; past sizes `2,3,4,5,6`; outside-horizon size `0` (smaller) vs
  `1` (larger).
- Infinite ray `(N,<)`: at `n-1 = 1..5`, the finite-chain endpoint view equals
  the ray prefix view (all `True`); finite fabric has a terminal event, the
  ray does not; outside-horizon is infinite (symbolic).
- Depth-truncated past universe: `C4@3` and `C5@3` each have 1 distinct
  depth-`h` view class for `h=0..4`; `fan@y` and `crownC8@max0` each have 2.

### Independent checks (all 10 passed)

`diamond_view_code_partition`, `triangle_edge_counting_no_2coloring`,
`triangle_every_two_edges_satisfiable`, `fan_cover_closure_equals_order`,
`cover2_config_count_formula`, `cover3_config_count_formula`,
`horizon_past_size_equal`, `horizon_outside_differs`,
`decrement_boundary_exact`, `cofinal_FIN_c_boundary_exact`.

## Primary sources read (recorded verbatim in `results.json`)

- R. Cowen, *A compactness theorem for infinite constraint satisfaction*,
  Reports on Mathematical Logic 32 (1998), 97–107. Read: Theorem 3.1 (p. 99,
  CCT for finitary constraints over finite domains), Theorem 3.5 (p. 101, CCT
  implies BPI). URL: <https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf>.
- A. Krebs and O. Verbitsky, *Universal covers, color refinement, and
  two-variable counting logic: Lower bounds for the depth*, LICS 2015,
  689–700; arXiv:1407.3175v2. Read: Sec. 2.1 `U_x(G)`, Lemma 2.1, Lemma 2.7,
  Fig. 1 (`C_6` covers `C_3`, infinite path is universal cover of both).
- S. Surya, *The causal set approach to quantum gravity*, Living Reviews in
  Relativity 22 (2019); arXiv:1903.11544v2. Read: causal set = locally finite
  poset (every order interval finite); Sec. 6.1 past-finite sample space
  `Omega_g` (as recorded in T7).
- P. Boldi and S. Vigna, *Fibrations of graphs*, Discrete Mathematics 243
  (2002), 21–66. Read: fibration = unique lifting along fibres (local
  in-isomorphism); covering = fibration + opfibration. Used only as
  definitional background; no graph theorem is transferred.

## Scope and evidence labels

- **Exact finite computations:** all tables, counts, views, configurations,
  CSP enumerations and horizon pairs above.
- **Symbolic infinite statements:** family statuses and their algebraic
  certificates; *not* finite approximations presented as proofs.
- **No physical claim:** no spacetime, gravity, quantum, dimensionality,
  agency or novelty claim is made. The objects are finite/symbolic posets,
  conflict fabrics and CSP families.
