# Round-21 lane `round21_foundation` — semantics, shared-interface gluing, laws

Owner `round21-foundation`; baseline `d5e9a35`; exact int/Fraction arithmetic;
self-contained (no floats/RNG/clock/third-party/sibling imports).

## 1. Local gates and operational DAG semantics

For finite maps `m_i: X -> A_i` (possibly empty family), a total local table
`g: prod_i A_i -> A_out` satisfying `g((m_i(x))_i)=out(x)` exists iff the
intersection of incoming kernels is contained in `ker(out)`.  With no incoming
wires the empty product is a singleton, so `out` must be constant (top meet).
Exhaustive checks on `n=2,3,4`, binary alphabets, all output maps and incoming
families of size 0/1/2 give zero mismatches (`local_gate_factorization_equivalence`).

For a declared two-source chain DAG (`X=range(3)`, binary source observations,
binary gate wire and binary sink demand), operational total-table existence is
checked exhaustively against partition/kernel refinement and agrees everywhere
(`operational_dag_chain_equivalence`).  The stronger general operational
DAG-with-executable-typed-tables theorem in Lean is explicitly open
(`Realization.operationalDagEquivalenceStatus`), while local single-gate
factorization is proved in Lean (`local_quotient_factorization`).

## 2. Shared-interface gluing

Let two finite partition components share a boundary variable `b`.  For each
boundary partition `b`, let `L(b)` (resp. `R(b)`) be the minimum internal class
product and let `L_count(b)`, `R_count(b)` count attaining internal
assignments.  Then the shared-interface gluing theorem is

```
global_min_product = min_b q_b * L(b) * R(b),
global_optimal_count = sum_{b attaining min} L_count(b) * R_count(b).
```

This is a genuine shared-boundary law, not the disjoint-union theorem
`Gluing.disjointGlue_realization_iff`.  Exact enumeration on K4 partition
components verifies the formula:
- kernel-constrained compatible/incompatible examples (boundary feasible
  intersection and counts match brute force);
- an asymmetric no-kernel example with **disjoint local argmin boundary sets**
  (global optimal boundary count 1 vs many local optima), showing independent
  local optimality does not compose without matching the shared boundary.

General shared-interface network gluing in Lean remains explicitly open
(`Gluing.sharedInterfaceGluingStatus`).

## 3. Batching subadditivity, min-plus and capacity laws

Given a `t`-copy realization on `X^t` and an `s`-copy realization on `X^s`,
their product on `X^{t+s}=X^t x X^s` meets discretely on every edge iff both
blocks do, and class counts multiply; hence log costs add and
`C_{t+s} <= C_t + C_s` (subadditivity).  In the four-state constants-allowed
model the exact clique values `C_1(K4)=5`, `C_2(K4)=8`, `C_3(K4)=12`,
`C_4(K4)=16` bits witness strict subadditivity `12 < 5+8=13` and
equality `16=8+8`.  Min-plus matrix composition associativity and capacity
monotonicity (`cap1<=cap2` preserves feasibility) are checked on exact small
matrices/enumeration.  General contextual/min-plus/Pareto composition laws
beyond declared finite instances and preserved Round-20 scoped results remain
open.

## 4. Open ledger

1. Full general operational DAG-with-executable-typed-tables equivalence in Lean
   (single-gate factorization and small Python templates proved; general Lean
   statement open status).
2. General shared-interface network gluing theorem beyond finite partition
   tables and cost-sharing conventions.
3. General contextual/min-plus conversion and Pareto composition laws.
4. Infinite-history/topology optimization and any priority/unification claim.
