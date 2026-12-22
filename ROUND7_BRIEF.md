# Round 7 brief — Clock-free interfaces and compressed nonlinear spacetime prediction

## Track A — Eliminate the free clock

Round 6 proved \(b_{\mathrm{free}}\le b_{\mathrm{stat}}\le b_{\mathrm{free}}+\lceil\log_2 T\rceil\) and a tight unbounded family. A free global step index is therefore a hidden resource. Redefine contextual realization in terms of **interactions and declared interfaces**:

- A region is a time-invariant interactive transducer over input/output/clock/ack/request events and an environment protocol/process.
- No global layer index is free. If a synchronous clock is used, it must appear as an explicit port/event stream; its information/program/state cost is charged.
- Define composition, feedback, blocking/quiescence, observation, initial states and minimal realization cost in this interface model.
- Relate the new model to the Round-3–6 layered/free-clock model: explicit-clock expansion must recover layered behavior with explicit overhead; identify when costs coincide or strictly differ.
- Test on the Round-6 chain/toggle witnesses and CA blocks; provide exact small certificates and (where feasible) Lean formalization.

## Track B — Compressed nonlinear CA spacetime prediction

Formal problem: fixed radius-one CA rule \(R\), initial row \(w_0\) of length \(N\) given by an SLP/grammar of size \(g\), cell index \(i\), time \(T\) (binary). Target: decide \(w_T[i]\) in time/space polynomial in \(g,\log N,\log T\) for interesting families.

- Implement exact grammar/SLP random-access and query engines; evaluate additive/affine rules via Frobenius/shift DAGs with exact complexity in \(g,\log N,\log T\).
- Screen all 256 elementary rules for structural properties (additivity/affinity, left/right permutivity, nilpotence, finiteness, conserved quantities, block conjugacy, eventual behavior) and identify candidates for compressed prediction.
- Seek nontrivial nonlinear families with polynomial-time compressed queries; prove structural characterizations.
- Establish hardness/conditional lower bounds for universal/chaotic rules (e.g. Rule 110/Rule 30) under explicit reductions/conjectures; do not infer hardness from failed searches.
- Exact finite validation: compare compressed query algorithm against brute-force evolution on grammar-compressed initial rows, including large \(N,T\) where explicit expansion is infeasible but exact formulas apply.

## Goal-definition and stability

Write/test an explicit `mission_queue.json`/goal protocol with acceptance criteria and stop rules. Use bounded searches; report negative results; no vague complexity scalar. Each lane edits only its `experiments/round7_*` directory and unique tests, commits in its worktree, writes notes.md/claims.tsv, and reports branch/commit/tests/open risks.
