# Lane B — Intrinsic dimension definitions (Dialectic II, Stage 1)

Baseline `a60a979`. No single definition is privileged; Stage 1 compares six finite cases and logs disagreements.

## Taxonomy (distinct objects)
1. **Causal interval growth** from order: interval sizes/volume scaling (Myrheim–Meyer order fraction, Surya 2019 review §4.1; prior repo notes).
2. **Volume/boundary and separator profiles**: isoperimetry, pathwidth/treewidth/branchwidth, cut-rank, minimum balanced separator.
3. **Neighbourhood/packing/covering growth** in an intrinsic graph/order metric.
4. **Order dimension** (Dushnik–Miller) and causal-poset height/width—distinct from spacetime/geometric dimension; prior repo notes warn of detachment above 1+1.
5. **Information propagation / causal depth / communication capacity**: diameter, minimum rounds for all-to-all sensitive tasks, channel/cut capacity.
6. **Tensor factorization rank / branch decomposition** and **observer distinguishability/minimal realization complexity**.

## Exact Stage-1 evidence
`dimension_invariant_corpus` (T=2, 9 sites, 27 events):
- `path9_r1`, `ring9_r1`, `grid3x3_r1`, `torus3x3_r1`, `ring9_r2`, `path9_r2` all share height 3, minimal/maximal counts 9, max antichain width 9. Thus height/width/min/max fail to separate these geometries.
- `max_cover_in_degree`: 3 for radius-1 1D; 5 for 2D radius-1 and all radius-2 cases—conflicting definitions on `ring9_r2` vs `torus3x3_r1`.
- `ring9_r2` and `torus3x3_r1` even agree on comparable pairs `171`, fraction `19/39`, all cover degree profiles; but pairwise cover-intersection profile differs: ring `{0:243,1:18,2:18,3:18,4:18}` vs torus `{0:243,2:36,3:36}`. Full invariant signature splits all five observer corpora cases into 5 classes.
- Exact host diameters for n² sites: grid 2n−2, path n²−1, ring floor(n²/2); these agree with OR-all causal depth.

## Open
Which intrinsic dimension is stable under coarse-graining/refinement; exact hypotheses for unique recovery from order alone; noninteger/scale-dependent/anisotropic versions; relation between order dimension and separator/depth dimensions. Avoid treating any scalar invariant as “the” dimension without its hypothesis class.
