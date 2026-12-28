# Blinded Computational-Universe Laboratory (Stage-1 Design and Implementation)

## Separation of roles
1. **Generator** (`core.causal_poset`, `build_blinded_corpus`): constructs declared grid/path/ring/torus causal posets, stores hidden ground truth (`dims`, `shape`, `radius`, `T`, coordinates, dimension) separately, and emits a public record containing only `case_id`, event count `n`, and transitive relation masks after a relabeling permutation.
2. **Observer** (`reconstruct_dimension_radius1_family` + `poset_invariants`): receives only public record; computes height, minimal/maximal counts, exact Dilworth width via bipartite matching, comparable fraction, cover degree profiles, and pairwise cover-intersection profile; emits predictions before hidden labels are joined.
3. **Evaluator** (`build_blinded_corpus` scoring; `verifier.verify_package`): checks predictions after reveal, relabeling invariance, public schema leakage, tamper corruptions, and records both positive recovery and ambiguity/negative controls.

## Protocol rules implemented
- Public record top-level schema must be exactly `{case_id, public}` with opaque `case_id` matching `case_\d{2}`; public schema must be exactly `{n, succ_masks}`; any extra field (e.g. `dims`) or leaky case ID rejected by verifier tamper tests.
- Relabeling: independent random permutations for each case; observer invariants must be identical (16/16).
- Prediction-before-reveal is structural in `core.py`: predictions dict is constructed solely from public records before hidden dict is used in scoring.
- Include non-identifiability cases: single-site passive trace identical on 1D path-9/2D grid-9×9; one-feature cover-degree ambiguity between 1D ring radius-2 and 2D torus 3×3 radius-1; trace sequentialization width collapse.
- Independent verifier recomputes public invariants, predictions, dimensions, observer equivalence classes, OR propagation supports and all resource-table rows; tamper tests mutate schema/records/case IDs/predictions/dimension invariants/resource rows/trace flags/centralized degeneracy (15/15 rejected).
- Visualizations/data: `data/results.json` stores full records/hidden/score/invariants/relabel tests; later stages can render them without leaking coordinates.

## Limitations
Finite declared corpus; classifier is family-relative; no claim of general geometric reconstruction or universal dimension. Exact canonical poset isomorphism checking is a later-stage milestone; current verifier tests label-free invariants and independent recomputation.
