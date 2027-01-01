# G — Representation invariants (team 2)

**Approach.** A behavior is a functor B:C^op→Prob (circuit statistics; Chiribella et al., arXiv:1011.6451v3 §II.B–C pp.5–7). Operational equivalence P~P' iff B(P)=B(P'); invariants must be constant on B-fibers, and only fiber-minima are behavior-determined resource bounds. Matroid, sheaf, tensor and entropy quantities are invariants only relative to a declared presentation/encoding class.

**Exact counterexamples.**
- Entropy/projection loss: James–Crutchfield's dyadic/triadic pair (Entropy 19:531, 2017, Table 1 pp.3–5) has identical subset entropies (2,2,2,3,3,3,3), but pairwise-join loss 0 vs 8. Local balanced binary coarse-graining sends both to the same uniform product.
- Matroid: U_{2,3} and dual U_{1,3} have λ≡1 on every cut, but rank functions (0,1,2,2) vs (0,1,1,1); identity U_{2,3}→U_{1,3} is a strong map/quotient (Heunen–Patta, arXiv:1512.01390 Lemma 2.8 p.5).
- Tensor-network: GHZ and W have all six bipartition flattening ranks 2, but reduced spectra I/2 vs diag(2/3,1/3): not LU-equivalent.
- Category/bisimulation: 2-state and duplicated 4-state toggles have identical output traces: state count is not bisimulation-invariant.
- Sheaf: the triangle odd-parity cover {AB,BC,CA} has no global section (Abramsky–Mansfield–Barbosa, arXiv:1111.3620 §6 pp.8–9; cf. arXiv:1102.0264 Thm 8.1), but outcome coarse-graining removes it.

**Load-bearing axioms.** (A1) declared context class (obstructions are cover-relative); (A2) declared encoding class (local bijection, channel, coarse-graining, state splitting); (A3) declared presentation/cost class for state/bond/Boolean ranks; (A4) linearity/uniformity for matroid–entropy identifications; (A5) multi-time transition structure: static snapshots miss successors (repo Round-32/34: SSR 5 < operational 6 < lossless 9).

**Repo comparison.** Existing blindness (Rule-150 duality, entropic shadow) shows static quantities are incomplete; projection loss/Boolean rank is presentation-relative, not behavioral.
