# Round 4 brief — Closing the contextual-complexity question

## Where Round 3 left us

Round 3 (see `report_round3.md`) produced a task-relative collapse and a set of exact finite witnesses:

- Exact finite-state contextual quotient = relative Moore/Myhill–Nerode minimization under the declared interface/observation/initial-set/horizon; arbitrary replacement can be strictly cheaper than a quotient of \(R\).
- Linear finite-horizon context = contextual Hankel/observability rank \(r_t=\operatorname{rank}(W_{\ge t}H_{T-t}|_{R_t})\); unrestricted static linear replacement min rank = \(\operatorname{rank}(W T|_U)\).
- Don't-care/partial observation can break quotient optimality (minimum closed cover/NP-hard in the literature).
- Rule 90 closed parity quotient (1 bit) rises to 3 bits on an open free trace+final block and drops to 1 bit under parity-restricted observation.
- Cut-identical CA witnesses (90 vs 150, 102 vs 170) and ordering reversals (80/95, 90/170, 1/127) are all explained by conventional output image/rank/entropy/boundary-duality baselines. Across 596 open and 3328 ring cut-collision pairs at \(h=1\), **no pair with equal full labeled output response had different contextual cost**.
- In the operational benchmark, affine rules collapse exactly to linear observability rank; gains are sporadic and full-state table storage wins all 256/256 retained-state sweeps once tables are counted.
- No certified non-frame CA-rectangle witness was found at tiny `(1,1),(2,1)` shapes; abstract T1/T2 is non-CA and separated by 3-tangle.

## Round-4 objective

Close the remaining open possibilities with proof, minimal counterexample, or bounded negative result. Do not re-run broad atlases without a new hypothesis.

1. **Exact response-equality collapse.** Prove (or refute) the precise theorem: if two regions have identical environment-restricted behavior on every allowed interaction/initial state/observation in the declaration, then every exact realization cost over the same allowed replacement class is equal—for both quotient-of-\(R\) and arbitrary replacement. Identify where it fails (partial observation, don't-care semantics, hidden initial states, unobserved interfaces, constrained/local tensor replacement).
2. **Partial-observation/don't-care complexity.** Implement exact minimum closed-cover/minimum replacement minimization where quotient is not optimal; find the smallest finite-state witness and a genuine CA/context witness (if possible); characterize when arbitrary replacement beats quotient and whether the problem is NP-hard. Separate total-input congruence from partial/don't-care semantics.
3. **\(h\ge2\) response-matched scan and non-frame CA rectangles.** Extend exact context scans to \(h=2\) (and targeted \(h=3\)) with full response-distribution matching; test whether any pair with matched response has different C (expected impossible under exact semantics; find any model mismatch). At `(2,2)`/`(1,3)` (and larger where feasible), search for a CA-rectangle pair with identical declared cut spectra/port cuts but different composite behavior not explained by party-local GL/basis permutations, 3-tangle, affineness, image, entropy, or other conventional invariants. Report a certified witness or coverage-limited negative.
4. **Tensor context under constraints.** Extend the unrestricted formula \(\min\operatorname{rank}S=\operatorname{rank}(W T|_U)\) to local/CP/sparse/block replacement classes: find minimal examples where constrained contextual rank is strictly larger, relate to partial realization/minrank/matrix completion, and state exact scope. No general price from a wire picture.
5. **Composition/feedback invariance.** Prove that exact behavior equality in a context is preserved under composition/feedback (with explicit coupling/well-definedness), and find minimal quotient obstruction or ordering reversal that survives complete response equality (or prove impossible).
6. **Lean formalization.** Formalize the response-equality collapse (semantic behavior ⇒ same minimal realization cost) and/or the partial-observation/cover counterexample under explicit finite models; keep scope narrow, no Mathlib unless needed.
7. **Adversarial replication.** Independently attack every claimed Round-4 survivor, cheaper replacement, hidden assumption, response-distribution equality, interface/table accounting, and port/frame group. Kill false positives.
8. **Source/novelty follow-up.** Targeted audit of partial-observation/minimization closed covers, contextual abstraction/equivalence, interface/feedback composition, operational baselines and any prior exact "contextual complexity" theorem; record closest work and novelty risk.
9. **Operational benchmark \(h\ge2\).** Held-out 256-rule finite sweeps and concrete tasks (streaming memory, sensor/actuator placement, retained state) with strong baselines including full environment-restricted output behavior, uncontextual minimization, observability rank, cut/g/MPO; count interface/encoder tables and runtime; report measured gain or negative.
10. **Synthesis/integration support.** Maintain exact certificates, reproducible data/manifest, lane ledgers, and report-ready claim tables. Coordinator owns final report.

## Required definitions and guardrails

- State model, interface, initial sets, horizon, observation, allowed replacement class, and cost unit explicitly for every C(R|E).
- Empty observation gives 0 persistent bits; full distinguishing behavior recovers ordinary minimization; reference definitions from Round 3.
- No vague complexity scalar; small-size fits do not establish exponents; external theorems are conditional until audited.
- Label claims proved, independently reproduced, numerically supported, conjectural, refuted.
- One writer per isolated worktree; package-qualified imports; unique test filenames; commit and report branch/commit/tests/open risks.
- Stop condition: the strongest defensible Round-4 result is either (a) a certified surviving contextual separation with operational meaning, or (b) a general collapse/no-go theorem with exact scope plus negative operational benchmark.
