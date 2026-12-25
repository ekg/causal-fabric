# Round-24 graph compatibility: weighted collision, fractional chromatic bounds and exact D=0

## Weighted collision converse

For a finite demand graph `H` on streams `V`, let `w_v >= 0` be arbitrary
nonnegative weights and let `alpha_w(H)` be the maximum `w`-weight of an
independent set.  In the declared source-indexed class, define
`C_w(h)=sum_v w_v p_v(h)` where `p_v(h)` is the collision probability of
stream `v`'s length-`D+1` output word under two independent continuations from
history `h`.  Cauchy–Schwarz gives `p_v(h) >= q^{-(D+1)}`, hence
`C_w(h) >= (sum_v w_v) q^{-(D+1)}`.

If the first source symbols differ, the set of colliding streams must be
independent in `H` (otherwise an adjacent pair with identical output histories
would have to decode two different source symbols), so its total weight is at
most `alpha_w(H)`.  Conditioning on equal first symbols and iterating the
finite horizon gives, exactly as in the unweighted collision proof,
`C_w(h) <= (1-q^{-2}) alpha_w + q^{-1} avg_x C_w(h+x)`.  Therefore
`C_w(h) <= (1+1/q) alpha_w` and
`sum_v w_v <= (q+1) q^D alpha_w(H)`.

Taking the supremum over nonnegative weights gives the necessary condition
`chi_f(H) <= (q+1) q^D`.  The lane checks the exact rational algebra for
`q=2..5`, `D=0..2` and verifies that incrementing the weight sum violates the
bound.  This is a lower-bound/fractional-chromatic obstruction for arbitrary
nonlinear and time-varying encoders.

## Exact D=0 characterization

At `D=0`, fix any past history.  Every stream incident to an edge must emit a
balanced partition of the `q^2` current source symbols into `q` cells of size
`q`; two adjacent streams must induce orthogonal partitions (every two cells
intersect in exactly one state).  Thus `D=0` feasibility is exactly graph
homomorphism from the non-isolated part of `H` into the partition-orthogonality
graph `Orth_q` (isolated vertices are unconstrained).  This holds for arbitrary
deterministic time-varying encoders because the condition is applied at every
fixed history; conversely a static homomorphism gives a time-independent code.

For `q=2`, there are exactly three balanced binary partitions of four states and
all distinct pairs are orthogonal, so `Orth_2 = K3`; hence `D=0` feasibility is
exactly 3-colourability (isolated vertices may take any colour).  The lane
exhaustively checks all 1,099 labelled graphs on at most five vertices using a
direct partition-homomorphism search, independent of its colouring routine:
zero mismatches.  For `q=3`, the F3 affine plane gives four explicit pairwise
orthogonal partitions (`K4` in `Orth_3`); this recovers the prime-power
sufficient family but is not asserted to classify all homomorphisms into
`Orth_3`.

## Small separation: fractional condition is not sufficient

The Kneser graph `KG(6,2)` has 15 vertices (2-subsets of `{0,...,5}`), with
adjacency = disjointness.  Its chromatic number is 4 (no 3-colouring; exact
backtracking and the EKR/star counting reason are recorded), while its exact
fractional chromatic number is 3:

- primal: six 5-vertex star independent sets (one per point of `K6`) each with
  weight `1/2`; every vertex (edge of `K6`) lies in exactly two stars, so every
  vertex is covered exactly once and total weight is `3`;
- dual: uniform weight `1/5` on all 15 vertices; exhaustive enumeration of all
  32,768 masks verifies every independent set has size at most 5, hence weight
  at most 1, while total weight is `15/5=3`.

At `q=2,D=0`, the weighted-collision condition is `chi_f(H) <= 3`, which
`KG(6,2)` satisfies exactly (`3 <= 3`), yet it is not 3-colourable and therefore
has no `D=0` realization.  This proves that the fractional/chromatic weighted
bound is necessary but not sufficient; the exact `D=0` obstruction is the
homomorphism/colour condition.  Named checks also record `C5` (`chi=3`,
`chi_f=5/2`, alpha 2), `K3` feasible and `K4` infeasible.  The general interval
`chi_f(H) <= (q+1)q^D` / `chi(H) <= (q+1)q^D` remains an open characterization
problem outside the exact `D=0` homomorphism criterion and prime-power
sufficient family; time-varying, memory and asynchronous graph cases are not
claimed classified.  The exact `D=0` criterion also addresses nonlinear,
linear and time-varying encoders uniformly at zero delay.
