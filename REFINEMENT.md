# Refinement obligations (living)

Following `~/cadence-lean/REFINEMENT.md`: every abstract claim must name the concrete model it refines, or be marked conditional.

| Id | Concrete → abstract | Obligation | Status |
|---|---|---|---|
| R1 | clock-free interactive transducer semantics → timed/free-clock layered model | explicit clock phase/port recovery and cost mapping | Round-7 lanes 1/2/3 (Lean core proved for uniform schedule) |
| R2 | exact SLP/CA code → compressed-prediction theorem | algorithm matches brute-force evolution on all tested rows; exact g/N/T encoding | Round-7/7B lanes 4/5/6/9 |
| R3 | rule classification → nonlinear/affine structural theorem | each class membership has a proof/certificate, not a heuristic score | Round-7/7B lanes 4/6 |
| R4 | hardness reduction → explicit CA prediction model | fixed vs input rule, unary vs binary T, SLP input, uniformity | Round-7/7B lanes 7/9 |
| R5 | operational/economics accounting → realization cost claims | interface/clock/encoder/program/runtime bits charged separately | Round 5/6 plus Round-7 clock-cost lane |
| R6 | claim ledger → report/prose | every central sentence has a claim id and status; no prose above evidence | coordinator synthesis |

A claim without a completed refinement arrow is conditional or open, not proved.
