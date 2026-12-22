# Round 5 brief — Amortized, temporally correlated, and hierarchically compressed realization

## Where Round 4 closed the issue

`report_round4.md` establishes:

- For any fixed **intrinsic** replacement class (membership independent of the source \(R\)), identical environment-restricted response implies identical exact minimum realization cost: \(C_{\mathrm{arb}}\) collapses to the minimal task machine/behavior. This was proved and Lean-checked.
- Quotient-of-\(R\) cost \(C_{\mathrm{quot}}\) can differ under partial observation/don't-care semantics; the hierarchy is \(C_{\mathrm{arb}}\le C_{\mathrm{part}}\le C_{\mathrm{quot}_R}\). The smallest don't-care witness \(S_3\) has 2-state closed cover vs 3-state partitions; a coupled CA witness (Rule 6, \(w=2,h=2,N=4\), final parity only, all states reachable) has 1-bit 2-state replacement vs 2-bit `[4,3,2]` quotient.
- All \(h=1,2,3\) response-matched scans found **0** cost differences; every `(2,2)/(1,3)` non-frame CA candidate is party-local basis-permutation equivalent; constrained tensor rank is strictly harder and NP-hard in general.
- The \(h\ge2\) operational benchmark matched minimal task-machine cost exactly, but **full-state storage won 8,288/8,288 streaming rows and 1,536/1,536 panels** once encoder/interface tables were counted. The benchmark's environment abstraction used per-time reachable boundary **alphabets**, ignoring temporal correlations between successive boundary inputs.

The reviewer's two challenges are accepted: (i) finding two systems with identical complete restricted behavior and different minimum cost is impossible by definition (now formalized); (ii) per-time boundary alphabets can overestimate the memory needed by a temporally correlated boundary process. The economics also need a shared-program cost model.

## Round-5 questions

1. **Amortized realization complexity.**
   Define a shared-program cost
   \[
   M_{\mathrm{total}}(n)=M_{\mathrm{program}}+n\,M_{\mathrm{state}}
   \]
   for \(n\) copies of a minimized region, including compiled Boolean circuits, compressed transition/output tables, shared encoders/decoders, and interface maps. When does minimization pay once \(n\) (or the number of distinct compiled rules) is large? What is the right normalization: bits/gates per region, total bits, compile time vs online lookup? Find exact small cases and explicit thresholds; compare per-instance tables, shared flattened tables, compiled Boolean circuits, decision diagrams, shared state encodings. State whether the result is a change of accounting or a genuine algorithmic tradeoff.

2. **Temporally correlated environments / boundary-process complexity.**
   Replace per-time alphabet abstractions by an explicit **boundary process** \(E\) (finite automaton/generator/regular language of allowed boundary-input streams, possibly state-dependent on outputs). Compare:
   - alphabet abstraction (independent per-time choices),
   - actual trace language/process with temporal correlations,
   - fixed/periodic/heterogeneous external CA embeddings.
   Prove monotonicity: restricting allowed streams can only decrease (or leave unchanged) the contextual realization cost; alphabet abstraction gives an upper bound. Find the smallest finite-state and CA witnesses where two environments have the same per-time alphabets but radically different allowed trajectories (e.g. only all-zero and all-one streams) and different contextual memory/sensor/control costs. Quantify environmental predictability substituting for internal memory. Include exact coupled quotient verification and interface accounting.

3. **Hierarchical composition and grammar-compressed spacetime computation.**
   Build recursive/DAG representations of transducers/spacetime regions from smaller components using series, parallel, feedback, and repeated-block sharing (straight-line programs / grammar-compressed circuits / recursive state machines). Define program size and residual interface cost; support composition, evaluation, and queries without fully expanding the underlying spacetime dynamics. Find exact small cases where a grammar/DAG representation is exponentially smaller than explicit expansion or flat tables, and characterize when query/update/runtime costs offset compression. Connect to grammar compression carefully: cite prior art, do not conflate string SLP compression with transducer realization cost.

4. **Operational economics.**
   Evaluate the three above on held-out CA rules/sizes and concrete tasks (streaming memory across many copies, sensor/actuator placement, simulator partition/retained state, compiled transition function reuse). Compare against full-state, uncontextual minimization, task-machine baseline, observability rank, explicit tables, and expanded circuits. Count program/state/interface/encoder bits and runtime separately. Report exact thresholds and negative results.

5. **Novelty and theory.**
   Audit prior work on amortized program complexity / MDL, shared compiled automata/circuits/decision diagrams, input-process-constrained automata/contextual minimization, trace-language environments, hierarchical/recursive state machines, straight-line programs, grammar-compressed strings/trees/graphs/circuits, tensor-network DAG sharing, and grammar-compressed dynamics. State what is repackaging vs plausibly new.

## Round-5 lanes

1. **Amortized cost theory** (`experiments/round5_amortized_theory/`): rigorous \(M_{\mathrm{program}}+nM_{\mathrm{state}}\) model, thresholds, bounds, compile-time vs runtime accounting, shared encoder/interface caveats.
2. **Shared-program CA benchmark** (`experiments/round5_shared_program/`): exact held-out CA rules, compiled Boolean circuits/decision diagrams/compressed tables, thousands of copies, total bits/gates thresholds vs per-instance minimization/full state.
3. **Boundary-process theory** (`experiments/round5_boundary_theory/`): trace-language/finite-process environments; monotonicity theorems; alphabet-abstraction upper bound; equivalence conditions; exact small finite fixtures.
4. **Temporally correlated CA experiments** (`experiments/round5_boundary_ca/`): same per-time alphabets, different trace languages; exact coupled quotient/memory/sensor/control witnesses; correlated predictability substitution; held-out rules.
5. **Hierarchical/grammar-compressed transducers theory** (`experiments/round5_hierarchy_theory/`): SLP/DAG/recursive transducer definitions, composition, evaluation/query without expansion, size bounds, exact small examples.
6. **Grammar-compressed spacetime benchmark** (`experiments/round5_hierarchy_bench/`): implement DAG/SLP composition of small CA rectangles/tensors; compare explicit expansion; exact query/evaluation; compression ratios vs interface overhead; deterministic data/manifest.
7. **Lean formalization** (`proofs/lean/Round5.lean`, `proofs/lean/round5/`, `tests/test_round5_lean.py`): formalize at least one amortized threshold identity/inequality, boundary-process monotonicity, or SLP/DAG size bound/composition theorem; narrow scope, core Lean if possible.
8. **Adversarial replication** (`experiments/round5_adversarial/`): attack accounting, thresholds, correlated-environment witnesses, compression claims; look for trivial/alternative explanations, re-minimization, hidden interface costs.
9. **Source/novelty audit** (`sources/round5_*`): exact primary-source audit and closest-work ledger.
10. **Operational economics benchmark** (`experiments/round5_use/`): held-out multi-copy simulator/sensor/control tasks; exact total accounting incl. shared programs and rare distinct rules; compare all baselines; report genuine thresholds or negative.

## Guardrails

- Every cost model states what is shared, what is charged per instance, what is compiled/offline vs runtime, and whether counts are bits/gates/table entries.
- Do not claim exponential compression unless an exact achieved ratio and query cost are shown; do not infer from small sizes.
- Temporal-correlation claims must verify exact coupled trajectories, not just prescribed alphabets; include all initial/exterior states and rollout checks.
- Keep static tensor rank, state memory, program bits and runtime distinct; prove bridges before using one to bound another.
- Label claims proved, independently reproduced, numerically supported, conjectural, refuted. Use package-qualified imports, unique test filenames, isolated worktrees, commit and report branch/commit/tests/open risks.
- Stop condition: quantified threshold/collapse theorem or certified compression/predictability witness with honest accounting; preserve negative results.
