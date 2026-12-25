# Round-23 exact solvers, differential tests and catalogue

Two independent exact solvers, no third-party libraries/floats:

- **Solver A (`solver_a.py`)**: primal active-set vertex enumeration for
  `min w·x` subject to `sum_{v in e} x_v >= 1` (hyperedge constraints) and
  `x_v>=0`.  Enumerates vertex bases with exact Fraction Gaussian elimination,
  checks all inequalities, returns value and primal witness.
- **Solver B (`solver_b.py`)**: independently implemented dual packing vertex
  enumeration `max sum_e y_e` subject to `sum_{e∋v} y_e <= w_v`, `y_e>=0`;
  verifies primal/dual feasibility and exact strong-duality equality.

Differential: 12 bounded cases (single edge, triangle pairs, weighted path,
weighted star, duplicate edge, isolated vertex, hyperedge triple, weighted
4-cycle, zero-weight cover, two disjoint edges, complete K3 pairs, redundant
edge).  Each case stores primal/dual values, Fraction witnesses and
`verified=True`; values match exactly.  Metamorphic checks: vertex relabel
invariant, weight scaling linear, duplicate-edge unchanged, isolated-observer
unchanged, adding constraint monotone.

Negative/positive feasibility solver: 6 coordinate observation-demand cases;
coverage decisions and explicit indistinguishable state-pair witnesses for
infeasible cases.  (Coordinate coverage theorem applies to coordinate targets;
linear/XOR targets are handled in foundations/characterization.)

Bounded catalogue CAT-01..CAT-10 classifies declared instances by
cut/Shannon/operational values and strongest failed relaxation:

| id | instance | strongest failed relaxation | status |
|---|---|---|---|
| CAT-01 | C5 index coding | cardinality/cut/MAIS | Shannon tight 5/2 |
| CAT-02 | undirected K3 | none | rate1 tight |
| CAT-03 | directed 3-cycle | none | rate2 tight |
| CAT-04 | distributed XOR vs common source | common-source/fractional-cover | persistent 2 vs1 |
| CAT-05 | 3-cycle common-source hypergraph | integral vertex-cover/cut | fractional-cover collapse 3/2 |
| CAT-06 | single-demand disjoint observation | none | exact formula class |
| CAT-07 | 11-message Sun-Jafar family | every Shannon inequality | ZY lower 28/11 > 5/2; upper3 |
| CAT-08 | 4-var ZY polymatroid | entropic/non-Shannon tier | ZY=-1 witness |
| CAT-09 | V8 matroid/Ingleton | linear/Igleton relaxation | V8 nonrepresentable |
| CAT-10 | endpoint swap/layout | purely informational relaxation | 2tL and layout gap2 |

No completeness, minimality over all instances, polynomial-time, or priority
claim is made.  Arbitrary-size LP/entropy/nonlinear solving, exact capacity of
CAT-07, and general observation-demand characterization remain open.


## Extended remediation checks (post-audit)

- Solver A canonical-set-partition enumeration and Solver B exhaustive labeled-map
  enumeration are differentially checked on 10 finite operational instances
  (common/distributed XOR at t=1,2, both-recovery, side-info, two demands,
  weighted, infeasible missing observation, fixed-alphabet/joint-block).
- Exact entropic/polymatroid/matroid certificate solver checks the 4-variable
  Shannon polymatroid witness (ZY functional -1) and V8 matroid (Ingleton
  defect -1).
- The n=2 coordinate feasibility family is systematically enumerated (260
  cases) with explicit indistinguishable-state witnesses for every infeasible
  case.
- Catalogue rows have explicit `tier0_cut`, `tier1_shannon`,
  `tier2_non_shannon`, `operational`, `upper`, `strongest_failed`,
  `mechanically_checked`; CAT-05 correctly labels integral 2 as a failed model
  rather than a valid lower bound, and CAT-07 records exact `C_infty` as open in
  `[28/11,3]` with explicit upper 3.
