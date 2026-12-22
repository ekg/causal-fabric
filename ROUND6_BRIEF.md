# Round 6 brief — Frontier theorems after the collapse and economics study

Round 5/5B (see `report_round5.md`) established: exact amortized threshold formulas (convention-sensitive), exact same-per-time-alphabet/different-process witnesses, structured DAG/SLP compression with explicit query costs, exact grammar/incompressibility distributions, and that secondary lower-bound/predictor/causal/bisimulation nodes largely reduce to classical theory.

All contextual quotient results so far use **free clock / layer-specific transitions**. Round 6 attacks the sharp remaining theoretical gaps, with proofs or minimal counterexamples rather than more atlases.

## Targets

1. **Time-invariant vs layered/free-clock contextual minimization.** Characterize the gap between a single time-invariant replacement machine and a layer-specific schedule. Prove bounds/counterexamples; find minimal separation; relate to streaming/OBDD/one-way communication. Determine where Round-3–5 equalities fail.
2. **Partial observation/feedback lower-bound chain.** Test whether the equality chain (quotient bits = arbitrary replacement = one-way communication/OBDD width/streaming) survives feedback or partial observation; identify exact invariants and separations.
3. **Compact predictor theory.** On a restricted but nontrivial machine/environment class, give a cheap summary that exactly predicts `C_arb`/`C_quot`, or prove a query/communication lower bound on exact prediction. No finite-prefix table lookup counted as “cheap” unless its size/query cost is bounded and stated.
4. **General port-partition theorem.** Characterize min-over-all-port-partitions costs (cut rank/CP rank/log rank) for general k/party counts; prove tight bounds/constructions or hardness; settle whether unrestricted rebundling always saturates to simple invariants.
5. **Additive/linear CA grammar compression theorem.** Give a natural infinite CA family with proved polynomial-size grammar/DAG and exact query cost without expansion (e.g. additive/self-similar evolution), quantify exponential compression vs explicit tables, and separate representation from runtime/query.
6. **Grammar-compressed query lower bounds.** Characterize when membership/query is cheap vs hard for compressed CA/transducers; prove a concrete lower bound/conditional hardness or exact query-vs-size tradeoff.
7. **Heterogeneous program-library complexity.** Prove NP-hardness/structure for optimal subset compilation/cache placement (e.g. set cover/paging reduction) and give exact approximation/bounds on small instances.
8. **Approximate cascade error theory.** Characterize when a component error vector controls composed/reused error; prove tight bound/condition or minimal counterexample; separate worst-case/TV/expected and feedback.
9. **Causal states vs minimal generative state count.** Prove an unbounded separation or exact characterization between causal-state count/statistical complexity and minimal stochastic generator size for finite processes; state support/finite-prefix caveats.
10. **Adversarial synthesis.** Independently attack every Round-6 theorem/witness, minimize examples, check whether claims collapse to known results or fail under alternate accounting/semantics.

## Guardrails

- Bounded search only; no unbounded loops or ad hoc `/tmp` scripts. Exact certificates; state hypotheses and allowed operations. Each lane owns `experiments/round6_*` and `tests/test_round6_*.py`, commits in its worktree, writes notes.md/claims.tsv, reports branch/commit/tests/open risks.
- Prioritize a well-delimited theorem/counterexample over coverage. Label proved/independently reproduced/numerically supported/conjectural/refuted.
