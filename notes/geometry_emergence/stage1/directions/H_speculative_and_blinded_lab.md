# Lane H — Independent speculative foundations and blinded laboratory design (Dialectic II, Stage 1)

Baseline `a60a979`. Fresh-perspective formulation, allowed to diverge from prevailing vocabulary.

## Independent formulation
Treat a computational universe as an **unknown causal experiment oracle** with hidden microstate geometry. An observer is a triple `(M, P, A)`: bounded local memory `M`, port/communication apparatus `P`, and intervention/query policy `A`. The observer’s world is the equivalence class of hidden presentations inducing the same transcript under all policies in its budget. Geometry is not an object in the transcript; it is a property of the fiber of all compatible presentations. Distinguish:
- `R(U)`: recovered candidate set (possibly one architecture);
- `N(U)`: invariants constant on the fiber for a declared observer budget;
- `I(G)`: invariants intrinsic to an order/architecture up to isomorphism.

## Blinded lab protocol (enforced in Stage-1 core.py)
1. Generator writes hidden ground truth separately; public record contains only opaque event IDs and relation masks (no dims/coords/rule labels).
2. Observer runs a declared algorithm on public records first; predictions stored in `predictions` before hidden labels are consulted.
3. Evaluator scores only afterward; reports both successful reconstruction and provable ambiguity/negative cases.
4. Leakage audit rejects public fields outside schema; tamper tests corrupt masks/predictions/records/signatures.
5. Relabeling invariance check: independent permuted copies must produce identical observer invariants.
6. Include negative controls: single-site passive trace (1 class for five universes), 1D radius-2 vs 2D radius-1 cover-degree ambiguity, trace sequentialization width collapse.

## Speculative directions worth keeping open
Alternative algebraic/topological encodings of causal experiments; intrinsic dimension via query complexity rather than graph metrics; observer-relative “horizons” as non-identifiable boundaries; resource-bounded interrogation games; counterfactual/active probes that break symmetries; connections to causal discovery faithfulness failures as a warning about hidden assumptions.

## Open
Whether any coordinate-free invariant is canonical across all admissible observer budgets; whether asymptotic/statistical geometry can be sharply separated from presentation geometry; avoid physics/priority claims.
