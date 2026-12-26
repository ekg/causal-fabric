No counterexample found in the completed exhaustive domains, and no general elimination theorem was proved.

**Result (investigation only; no repository edits):** The question remains open between “always eliminable” and “counterexample exists.” Every completed exact check found identical Pareto frontiers for multiset supports and distinct-only supports, implying that every multiset-feasible profile in the searched grid was dominated componentwise by a distinct-only feasible profile.

**Searched domains (exact enumeration, constant outputs `(0,...,0)`, stutter-on-disabled models, quotiented via `from_availability_spec`; all ordered nonempty participant patterns):**
- Existing calibration specs: `chain(2,2)`, `chain(2,3)`, `chain(3,2)`, `chain(3,3)`, `seed51`, `seed8`, `shared_three_residual_collective_spec` — multiset and distinct-only Pareto frontiers equal.
- `k=2, A=2, R=2`: 288 unique residual specs, profile grid `{1..3}^2` — no counterexample.
- `k=2, A=2, R=3`: 4635 unique residual specs, profile grids `{1..3}^2` and `{1..4}^2` — no counterexample.
- `k=3, A=2, R=2`: 1568 unique residual specs, profile grid `{1..2}^3` — no counterexample.

**Exact counterexample condition used:** find a multiset-feasible profile `p` for which no distinct-only-feasible profile `q` satisfies `q <= p` componentwise. This would mean no duplicate-free realization fits within component budgets `p`; the search did not find one.

**Structural observations from reading `core.py`/`verifier.py`:**
- Local family validity is multiplicity-insensitive: a multiset support family satisfies local cover, initial, and step-target obligations iff its distinct support set does. Thus any obstruction to duplicate elimination must come solely from joint reachable closure, guard/mask correlation, and nonfunctional-refinement collisions, not from local support obligations.
- A duplicate of the full residual set `allmask` appears behaviorally collapsible (identical readiness/outputs for all residuals), though this was not developed into a full proof.

**Scope caveat:** The exhaustive search is not a proof. Unexplored: nonconstant local outputs, `A>=3`, `k>=3` with `R>=3`, `R>=4`, and component budgets above the stated grid maxima. The completed searches cover only bounded finite domains.

Changed files: none in `/home/erikg/causal-fabric`; temporary scripts written under `/tmp` only.
Validation: all listed scripts ran to completion without finding a discrepancy.
Open risks/questions: no counterexample and no proof; duplicate-support eliminability remains conjectural for the general class.
Recommended next step: decide whether the Round-30 audit should record this as “no small counterexample found; theorem still open,” or commission a focused proof/counterexample attempt outside the bounded search.

## Post-audit resolution addendum

Duplicate-support elimination without changing other component budgets is proved in `manuscript_round26_round30_joint_cover.md` Theorem 4 via Round-29 canonical view-set replacement of the chosen component (other budgets/tables unchanged; canonical states have distinct exact supports; the replacement component count is bounded by 2^R). The earlier exploratory "open/conjectural" statements in this worker record are superseded for that quantifier.
