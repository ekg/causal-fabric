# The Necessary Spacetime of Computation — Program Brief

This file is the standing reference for the pi-dialectic research program. Every stage must read this brief and the living synthesis manuscript `manuscript_necessary_spacetime.md` before acting. The program is a sustained, multi-stage investigation, not a single-round task.

## Central question

What properties of spacetime can be deduced from the computations that must occur within it?

Develop a general mathematical theory of the causal, informational, and geometric organization necessarily implied by observable behavior under explicit constraints on physical realization. Allow the architecture itself to vary. Seek to understand how space, time, locality, memory, communication, dimension, and computational organization arise from more primitive causal and informational relationships.

The ambition is a constructive inverse theory of computational spacetime: given behavior and admissible physical primitives, determine the possible universes in which that behavior can occur, the properties common to all such universes, and the resource costs of alternative organizations.

## Foundational commitments

- There is no primitive global clock or independent time dimension.
- Time arises from causal relationships, local commitments, and the accumulation of irreversible dependencies, respecting the operational philosophy of `ekg/cadence-lean`.
- Do not assume a background spatial lattice, metric, dimensionality, preferred foliation, or fixed communication topology except within explicitly identified specializations.
- Distinguish causal order, logical dependence, physical communication, observation, synchronization, and representation.
- Proposed physical realizations must account for actual resources; expose hidden coordination, scheduling, addressing, communication, initialization, and shared-information assumptions.
- Study precisely which conclusions depend on which assumptions. Investigate degeneracies and impossibility results when assumptions are removed.
- Treat geometry as potentially recoverable from the requirements of computation.

## Research strategy

1. Organize a sustained, highly parallel, autonomous dialectical program.
2. Use broad intellectual diversity and substantial parallelism: spawn 30–40 concurrent research workers when genuinely useful, with rolling replacement as lanes finish or stall. Mix models and agent types; do not let one successful lane dictate the whole agenda.
3. At the start of each major cycle, independently generate multiple substantially different approaches to the central question. Give teams freedom to choose mathematical objects, definitions, conjectures, experiments, and proof strategies. Encourage competing foundational formulations and permit challenges to inherited definitions.
4. Periodically spawn fresh investigators given only the central question and foundational commitments, without exposure to the prevailing internal theory.
5. Devote substantial effort to synthesis: unexpected equivalences, translations, dualities, contradictions, common invariants. Preserve a meaningful fraction of capacity for speculative exploration.
6. Treat counterexamples as discoveries. For important conjectures commission independent teams to prove, refute, minimize, generalize, find alternative formulations, derive operational consequences, and relate to prior art.
7. Use `web_search`/`source_check` extensively for prior art; verify primary sources and record exact versions, URLs, theorem labels, and caveats. Maintain distinctions among established results, independent rediscovery, genuine advances, experimental evidence, and speculation.
8. Build an executable laboratory: exact small-system enumeration, randomized discovery, adversarial construction, symbolic computation, independent solvers, blinded experiments where possible, predictions before withheld structures, and visualizations.
9. Drive aggressively toward complete Lean formalization of the mathematical core in parallel with theory. Audit assumptions, quantifiers, nonvacuity, constructive content, and semantic bridges. No `sorry`, `admit`, `native_decide`, `unsafe`, unapproved axioms, circular definitions, or conclusions hidden in hypotheses. Independently verify that each Lean statement says the intended thing.
10. Preserve reproducible builds, exact arithmetic (integers/rationals/finite fields where applicable), independent certificates, and additive historical preservation. Never silently rewrite prior claims, refutations, manifests, or documents.
11. Perform periodic fundamental reviews: what has been learned, what is genuinely general, which silent assumptions supply the geometry, what fresh question would a new investigator ask, and what alternative direction could overturn the current theory. Use reviews to redirect resources.
12. Judge progress by conceptual discoveries, explanatory reach, proved results, successful predictions, and elimination of incorrect ideas—not by theorem/test counts alone.

## Illustrative directions (non-exhaustive)

- **Emergent geometry:** intrinsic distance, neighborhood, volume, boundary, curvature, dimension, minimum spatial dimension/connectivity from families of behaviors; what distinguishes low-dimensional realizations.
- **Causal realization and inverse problems:** admissible architectures, identifiability vs interchangeability, minimal/Pareto-optimal realizations, impossibility certificates, observer-indistinguishable spacetime realizations.
- **Information and organization:** relationship information among events/regions/histories/representations; correlations substituting for memory, communication, synchronization, or causal depth; intrinsic measures, inequalities, asymptotic rates, composition, coarse-graining, replication, joint encoding, representation change.
- **Tensor geometry, algebra and combinatorics:** tensor factorizations/networks, algebraic geometry, asymptotic spectra, matroids, polymatroids, entropy regions; static behavior descriptions vs causal resources; what geometry/algebra is lost by forgetting causal structure.
- **Cellular automata and computational universes:** forget supplied spatial/temporal coordinates; reconstruct structure from restricted observations; equivalence of rules/geometries/update mechanisms/causal organizations; asynchronous, reversible, nonlinear, universal, distributed systems.
- **Observers and physical interpretation:** embedded observers inferring surrounding universe from interactions; operational clocks, relative causal depth, signal propagation, horizons, simultaneity, observer-dependent descriptions vs invariants; carefully distinguish analogy, derived consequence, and speculation.
- **Unexpected approaches:** actively recruit outside perspectives and seek unnamed directions.

## Existing foundation

The `causal-fabric` repository through Round 37 is an extensive prior body of executable experiments, formal proofs, counterexamples, and conjectures—including clock-free causal realization/Cadence operationalism, cellular automata with equivalent static spectral descriptions but different causal execution requirements, tensor-geometric limits of static invariants, exact causal streaming capacity/memory, constructive inverse realization of distributed machines, the Round-32 counterexample to marginal support factorization, the Round-34 exact correlation-elimination memory premium, and the Round-37 arbitrary-width consistency characterization. Independently audit inherited results before relying on them. Use the repository as resource and experimental foundation, but do not restrict the new program to extensions of existing results. The Round-32 counterexample is especially instructive: a two-component machine with three local states per component requires (6,3) or (3,6) lossless profiles under the specified marginal-reconstruction model. Investigate whether such phenomena reflect general principles.

## Experimental and formal program

- Build an executable laboratory for computational spacetime.
- Develop generator/inference experiments in which one team produces computational universes and another infers necessary organization from restricted observational information, independently and blinded where possible.
- Require predictions before revealing withheld structures; investigate both successful reconstruction and fundamental non-identifiability, and characterize additional observations/assumptions needed to resolve ambiguity.
- Produce illuminating visualizations of causal structure, information flow, alternative realizations, and emergent geometry.
- Maintain explicit correspondence between operational definitions, manuscript statements, executable implementations, and Lean theorems.

## Living synthesis and long-term questions

Maintain a living synthesis manuscript provisionally titled **The Necessary Spacetime of Computation** at `manuscript_necessary_spacetime.md`. Periodically rewrite it from first principles as the theory evolves; preserve the strongest findings, limitations, and unresolved frontier. Do not terminate the overall investigation merely because an intermediate objective completes.

Continue autonomously through successive generations of conjecture, criticism, experimentation, proof, and synthesis toward general characterization theorems, constructive algorithms, sharp impossibility results, independently verified predictions, and complete formal proofs answering:

1. What causal structures can realize a given computation?
2. Which features of those structures are unavoidable?
3. How do resource constraints determine possible geometries?
4. Which properties of space and time can be recovered intrinsically?
5. What information is embodied in organization itself?
6. What can an observer infer about the universe in which it operates?

## Operating setup for this dialectic program

- **Dialectician (next-objective derivation):** `openai-codex/gpt-6.3-astra` at thinking level `max`.
- **Default worker/executor and completion auditor:** `lunaroute/deepseek-4.1-flash` at thinking level `max`.
- **Mixed worker pool:** deliberately mix `lunaroute/deepseek-4.1-flash:max`, `lunaroute/ergo:max`, and `lunaroute/glm-5.3:max` across research lanes and independent reviewer/adversarial lanes. Use independent fresh agents (`scout`, `worker`, `reviewer`, and custom `nstc-researcher`) and alternate models when checking claims. A custom worker definition is provided at `.pi/agents/nstc-researcher.md`.
- **Rolling fan-out:** each stage should maintain multiple independent lanes and spawn follow-up workers as lanes complete; use up to 30–40 concurrent agents when productive. Preserve capacity for fresh-perspective and speculative investigations. If a lane finishes early, spawn follow-ups or synthesis tasks rather than waiting.
- **Repository discipline:** additive lanes by default, starting from the latest approved commit; preserve all prior artifacts and root historical records. Use isolated worktrees for concurrent writers where appropriate. Independently audit inherited results and new claims. Record concise stage discoveries in the dialectic discovery file and make sure required deliverables are committed/pushed before claiming completion.
- **No hidden geometry or clocks:** all models must declare any synchronous/ticked/lattice/communication assumptions; foundational models remain clock-free and endogenous-time.

## Stage expectations

Every stage must produce concrete, independently inspectable artifacts (notes/manuscripts, exact executable results and certificates, Lean proofs where load-bearing, adversarial audits, reconciled claims/STATUS/manifests) and a concise discoveries note with `## Findings`, `## Surprises`, and `## Open questions`. Stage 1 should launch the inaugural broad cycle: a fresh prior-art and foundational-formulation map across competing approaches, a laboratory/design plan, and initial exact/formal results or counterexamples—not merely a restatement of this brief. Later stages are derived dialectically from prior discoveries and must retain the freedom to redirect the research agenda.
