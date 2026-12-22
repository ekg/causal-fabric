# Round 8 brief — Resolve one frontier theorem

Goal `mxyg3lem-z1tb6w`: resolve **at least one** of:

- **(A) Arbitrary-SLP additive/affine prediction:** For a fixed additive/affine radius-one CA \(R\), initial row \(w_0\in\{0,1\}^N\) given by an SLP of size \(g\), cell \(i\), and binary \(T\), either prove an algorithm polynomial in \((g,\log N,\log T)\) or prove a matching query lower bound/reduction.
- **(B) Unconditional Rule-110 hardness:** Make fixed binary radius-one Rule-110 SLP-row binary-\(T\) prediction hardness unconditional by verifying the H1/H110-ring lift, or prove a comparable new hardness theorem for another nonlinear CA.
- **(C) Clock-free partial-observation/feedback realization theorem:** Prove the exact contextual realization theorem for time-invariant interaction/interface regions with partial observation and feedback (including quotient vs arbitrary replacement and clock/interface cost).

Round 7/7B established: canonical-dyadic affine queries are \(O(g+\log N+\log T)\), but arbitrary-SLP additive support can be \(\Theta(T)\); 66–74 nonlinear rules have structural shortcuts, 166+ remain open; Rule 110 unary-T P-completeness and conditional H1 binary-T/SLP hardness; clock-free unconstrained theory and finite partial/feedback examples but no general exact theorem.

## Required standards

- Pick a precise model and state every encoding/hypothesis: fixed vs input rule, boundary (ring/open/infinite zero-background), \(N,T\) encoding, SLP size convention, uniformity, field, output vs field, query model, allowed replacement class, observation/feedback semantics, cost unit.
- A result counts only as a complete proof/certificate or explicit counterexample/reduction. Bounded searches and tests are supporting evidence, not proof.
- Independent adversarial replication and primary-source novelty audit are mandatory.
- Preserve prior negative/collapse results and charge all interface/clock/encoder/table costs.
- Bounded searches; no unbounded backtracking. Commit in isolated worktree; notes.md/claims.tsv/tests; report branch/commit/tests/result/open risks.

## Workstreams

**Track A (arbitrary-SLP additive/affine):** automatic-kernel/SLP DP algorithms; exact implementation/validation; lower-bound reductions from SLP/compressed-word problems; boundary/encoding corrections; source audit; adversarial audit.
**Track B (Rule-110/nonlinear hardness):** formalize and verify/refute H1/H110-ring ring-simulation lift; implement explicit gadget/periodic-block/target mapping checks where feasible; alternative nonlinear CA/block/q-ary hardness; complexity-model distinctions; source audit; adversarial audit.
**Track C (clock-free partial observation/feedback):** exact realization definitions and theorem (quotient vs replacement, observation equivalence, well-defined feedback); exact finite witnesses/solver; Lean core; source audit; adversarial audit.
**Cross-cutting:** integrate claims/reports/mission queue, run full verification, challenge all novelty and assumptions.
