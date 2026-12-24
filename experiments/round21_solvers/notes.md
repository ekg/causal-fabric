# Round-21 lane `round21_solvers` — two independent exact solvers

Owner `round21-solvers`; baseline `d5e9a35`; self-contained exact `Fraction`/
`int` only; no floats/RNG/clock/third-party/sibling imports.

## 1. Solver A: exact primal/dual vertex enumeration

Enumerates all vertices of `P={x>=0, x_u+x_v>=1}` by exact Gaussian
elimination over `Fraction` on tight nonnegativity/edge constraints, and all
vertices of the dual fractional-matching polytope `{y>=0, sum_{e ni v} y_e <=
w_v}` by exact vertex enumeration.  Returns min weighted primal objective,
max dual sum, primal witness `x`, dual witness `y`.

## 2. Solver B: half-integral primal + exact rational simplex

Enumerates all `x in {0,1/2,1}^n` satisfying edge constraints for the primal
minimum and solves the dual `max sum y_e` by an exact Fraction simplex with
slack variables and Bland's rule.  Independent implementation from Solver A.

## 3. Differential, witnesses and negative certificates

All 18 unlabeled graphs `n<=4` with all 218 weight vectors in `{1,2}^V`
(the same panel as `round21_joint_encoding`) are solved by both solvers:
- primal/dual values agree exactly between A and B and LP strong duality
  holds in every row;
- every primal witness `x` and dual witness `y` is verified by
  `verify_solution_certificate`;
- dual `y` is a checkable lower-bound ("negative") certificate proving no
  realization has weighted log cost below `2t*sum(y)=2t*tau_f^w`;
- for every row, a projective-direction partition witness at the graph's
  threshold `t` is constructed and its weighted log cost equals
  `2t*tau_f^w`;
- rows match the `R21JE` target weighted results exactly (tau and threshold).
The explicit K4 dual certificate has value `2` (lower bound `4t` bits) and
`t=2` direction witness product `256=2^8`.

## 4. Metamorphic tests

Vertex relabelling invariance (all n<=4 atlas graphs), positive weight scaling
by 2, edge-deletion monotonicity and disjoint-union additivity (`K3+K2`
primal/dual `5/2`) pass with zero mismatches.

## 5. Open limits

General mixed-integer solvers for restricted message families, scalable
general network solvers beyond the LP/half-integral graph model, and
non-prime-power orthogonality designs remain open.  No priority or completed
theory claim is made.
