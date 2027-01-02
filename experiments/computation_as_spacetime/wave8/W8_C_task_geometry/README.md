# W8-C — Task-language / intrinsic-geometry classification lab

**Wave 8, Computation as Spacetime.** Self-contained, deterministic, stdlib-only
exact finite laboratory supporting the companion note
`notes/computation_as_spacetime/wave8/W8-C_task_language_geometry.md`.

All computations are exact finite witnesses (`int`/`Fraction`); no asymptotic
statement is inferred from a finite window.

## What this lab checks

1. **Graph invariants and exact presentations.** Eleven graphs (`C3`, `C6`,
   `K4`, `Q3`, `K3,3`, triangular prism, Möbius ladder `M8`, `P6`, the
   2-subdivision of `P6`, complete binary tree on 15 vertices, `C4 x C4`
   torus, plus Heawood base and two 28-vertex 2-lifts): `N`, `m`, degree
   sequence, connectivity, diameter, girth, bipartiteness, cycle rank `beta1`,
   triangle count, exact adjacency characteristic polynomial, ball profiles,
   and exact finite discrete doubling constant `lambda_int`.
2. **Exact finite doubling inequality.** For every graph, every vertex and
   every radius `R=1..diam`:
   `|B(v,R)| <= (Delta+1) * lambda_int^{ceil(log2 R)}`.
3. **Unfolding-view / 1-WL non-forcing (strata V, VC).**
   - `C6` vs `C3`, `K3,3` vs prism, `Q3` vs `M8`: all vertices in each regular
     graph have the same rooted depth-1..3 **unfolding** view; matched-`N`
     pairs have identical view multisets at all computed depths.
   - Colour refinement (1-WL) stabilizes to a single colour class on each
     regular graph, while topological/metric invariants vary (planarity,
     girth, bipartiteness, triangles, diameter, spectrum).
   - Exact covering maps `C6 -> C3` and `Q3 -> K4`: local-bijection check and
     fibrewise view equality at depths 1–3 with a lifted non-uniform colouring.
4. **Hanf induced-ball local witnesses (stratum H, full FO locality).**
   - `Q3` vs `M8` (both triangle-free cubic, `N=8`): identical radius-1
     induced-ball type counts (one star type, count 8), different radius-2
     types and different diameter/bipartiteness.
   - `K3,3` vs prism are **not** radius-1 Hanf-equivalent (triangle in prism):
     this separates the unfolding-view/1-WL class from the Hanf/FO class.
   - Heawood graph (14 vertices, cubic, girth 6) and two connected 2-lifts
     (28 vertices, cubic, girth 6, both covers of Heawood): all 28 radius-2
     induced balls are the same rooted 10-vertex tree type, so the exact Hanf
     `d=2` type multiset matches (`28` of one type), while `tr(A^6)` differs
     (`2820` vs `2772`).
5. **Access-clause witnesses (stratum A).** Matched-`N`, matched-`R` access
   witnesses: `K3,3`/prism with `R=2`, 6 source bits; `Q3`/`M8` with `R=3`,
   8 source bits. The ball-volume inequality is satisfied by both members of
   each pair while planarity/girth/bipartiteness/triangles/diameter vary.
6. **Supplied A4 metrics on `P6`.** Path shortest-path metric and equilateral
   unit metric both satisfy direct-step length `<=1`, but give
   `(M, lambda_int, diameter) = (3,3,5)` vs `(6,6,1)` on the same carrier.
7. **Presentation relativity.** `P6` vs its 2-subdivision: same `beta1=0` and
   bipartiteness, but `N = 6 -> 11`, `diameter = 5 -> 10`, and the maximum
   source-to-anchor distance for the six original source vertices is
   `5 -> 10`; a fixed `R=5` access clause passes on `P6` and fails on the
   subdivision.
8. **Planarity certificates.** Explicit sphere face lists (Euler
   `V-E+F=2`) for prism and `Q3`; exhaustive enumeration of all `6^6 = 46,656`
   orientable rotation systems of `K3,3` gives max faces `3 < 5`, certifying
   nonplanarity (and the same enumerator finds 5 faces for prism).
9. **Order-dimension pattern clauses (stratum P).** Standard example
   `S_2,S_3,S_4`: exhaustive linear extensions (`6, 48, 720`), every extension
   reverses at most one diagonal pair, corrected `n`-order realizer
   intersection, and failure of the naive Wave-1 H3 order. Coordinator `C_n`
   has the same trivial boundary I/O and dimension `2` via two explicit
   realizers. `S_3` vs `S_3` plus a 4-chain below: induced `S_3` and order
   dimension `3` are preserved, while Hasse `N` (`6 -> 10`), edges
   (`6 -> 12`), `beta1` (`1 -> 3`) and diameter (`3 -> 5`) vary.

## Files

- `w8c_task_geometry.py` — deterministic producer; writes `results.json`.
- `tests/test_w8c_task_geometry.py` — independent `unittest` checker (does not
  import the producer; rebuilds graphs, views, covers, induced balls, Heawood
  2-lifts, metrics, planarity rotation enumeration and posets).
- `results.json` — exact finite evidence (`130/130` producer checks).

## Reproduce

```bash
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave8/W8_C_task_geometry/w8c_task_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave8/W8_C_task_geometry/tests/test_w8c_task_geometry.py -v
sha256sum experiments/computation_as_spacetime/wave8/W8_C_task_geometry/results.json
```

Expected: `checks: 130/130`, `Ran 11 tests ... OK`, deterministic
`results.json` SHA-256
`0c24f97e5bf249fa70f88dc9f59582dc7bb79010acc87c9b288839c7edc0af1d`.

## Conventions kept explicit

- **Unfolding view** = rooted universal-cover tree (walks, back-tracking
  allowed), the 1-WL / distributed-local-computation observation.
- **Hanf type** = isomorphism type of the induced rooted radius-`r`
  neighbourhood (lattice of FO-local queries), computed exhaustively for cyclic
  balls of size `<=8` and by rooted AHU tree code for tree balls.
- **`lambda_int`** = exact finite discrete doubling constant: maximum over
  vertices `v` and integer radii `R=1..2*diam` of the minimum number of closed
  balls of radius `R/2` (`2*d <= R`) covering `B(v,R)`.
- **Supplied A4 metrics** on `P6` are representation data, not derived from
  any rule; `C6 x C4` etc. graph metrics are graph-presentation metrics.
- **Order dimension** is Dushnik-Miller poset dimension, not a metric or
  spatial dimension. No physical curvature/dimension claim is made.
