# Round-22 exact solvers and verdict catalogue

Two independent exact modules:
- `solver_a.py`: primal fractional-cover LP vertex enumeration, exhaustive finite
  partition optimization (graphs/hypergraphs/stars/K4/constants-forbidden base),
  modular-sum source enumeration, MAIS brute force, GF(4) direction check.
- `solver_b.py`: independent dual fractional-packing LP vertex enumeration and
  primal/dual witness verification; C5 scalar/vector linear codes; exact 7+5
  Shannon entropy certificate; MAIS; Vámos/Ingleton and Zhang–Yeung witnesses.

All arithmetic is exact int/Fraction; no floats/RNG/clock/third-party/sibling
imports.  Differentials compare primal and dual optima across all 18 unlabeled
graphs n<=4 and seven hypergraph examples; every primal/dual witness is
feasible with value equal to optimum; dual packing values are recorded as
negative lower-bound certificates.  Metamorphic checks cover relabelling,
positive weight scaling by 3, edge duplication, edge deletion monotonicity and
disjoint union additivity on tested cases.

Joint-block and multi-source checks: K4 t=1 constants-forbidden exhaustive
product 32/5 bits versus lower 16/4 (gap 1); K3 t=1 product 8; star K_{1,2}
product 8; GF(4) K4 t=2 directions product 256; distributed modular-sum exact
products 4 vs common 2 at t=1 and 16 vs4 at t=2; C5 scalar 3-bit and rank-5
two-copy codes; Shannon/MAIS; Vámos Ingleton defect -1; Zhang–Yeung functional
-1; capped K2 (bits 1,2 at t=2) max product 8<16 infeasibility certificate.

Catalogue (CAT-01..CAT-10) classifies each bounded instance by strongest failed
relaxation and regularization survival: LP/CDM-to-LP collapse, MAIS failure for
C5 with tight Shannon, distributed observation-locality persistent gap,
constants-forbidden additive gap vanishing after normalized batching, K4
one-shot threshold repaired at t=2, directed/undirected triangle tight cuts,
Vámos representability obstruction, Zhang–Yeung Shannon/entropic gap, odd
prime-power rounding gap, and common-source hypergraph LP tightness.  Catalogue
claims are bounded to the listed finite certificates and analytic Round-22
results; no universal classification extrapolation is made.
