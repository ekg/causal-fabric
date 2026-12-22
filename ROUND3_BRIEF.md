# Round 3 brief — Contextual computational complexity \(C(R\mid E)\)

## Motivation

Rounds 1–2 established a static, partition-relative tensor-rank separation between cut-identical regions, and several operational baselines, but also found:

- a closed-ring exact coarse-graining can disappear when the block is opened and coupled to a boundary environment;
- two 3-port blocks with identical individual cut spectra can differ after gluing to the same neighbor;
- static cut profiles/\(g\)/entropy do not determine grouped sensor cost, while exact causal quotients do capture task memory;
- the stronger nine-cell tensor witness decomposes into bounded factors and collapses/reverses under permissive port regrouping.

The next target is a theory of **contextual computational complexity**: for a region \(R\) and an environment/context \(E\), determine the minimum realization of \(R\) that preserves its behavior within \(E\),

\[
C(R\mid E).
\]

Investigate how \(C(R\mid E)\) changes when \(E\) varies, when regions are composed, when feedback is present, and when observation/control is restricted. Keep structure, cost, and operational use separate. A precise collapse result (e.g. context dependence reduces to a known observability/minimization quantity) is a success, as is a certified context-sensitive separation.

## Mandatory formal hygiene

Define every use of \(C(R\mid E)\) by stating:

1. the model of \(R\) and \(E\) (finite Mealy/Moore transducer, finite-horizon causal quotient, linear system/graph tensor, spacetime rectangle, or distributional model);
2. the interface and coupling (inputs, outputs, feedback, initial-state sets, allowed environment traces);
3. the allowed replacement \(R'\) and equivalence criterion (exact pointwise, distributional, approximate with error metric/horizon/law);
4. the cost unit (state count, persistent bits \(\lceil\log_2 \#\text{classes}\rceil\), tensor rank/log-rank, table bits, sensors/interventions, etc.);
5. whether \(R'\) must be a quotient of \(R\), an arbitrary transducer with the same interface, a local tensor preimage, or a state-space realization.

Do not mix units or silently equate static tensor costs with causal memory. Prove any bridge between models before using one to bound another. An empty environment that observes nothing must give \(C=0\); a fully distinguishing environment must recover the ordinary minimal machine; these sanity limits are required.

### Candidate definitions to compare

- **Finite-state contextual quotient.** Couple \(R=(X,\delta,\lambda)\) to environment \(E=(Q,\eta,\omega)\) through a declared interface. Fix initial sets and horizon (or infinite reachable behavior). Group reachable states of \(R\) by equality of their residual interface/external behavior for all environment states/reachable environment traces. Under free clock/layer transitions the minimal state count is the number of residual classes; persistent bits are its ceiling log2. State precisely when a quotient of \(R\) is optimal versus an arbitrary replacement \(R'\).
- **Linear context.** For a finite linear transfer map \(T\) with allowed input subspace \(U\) and observed output quotient \(W\), a natural contextual minimal rank is
  \[
  r(T\mid U,W)=\operatorname{rank}(W T|_U).
  \]
  Check whether this is the minimum rank of any replacement \(S\) preserving \(W S|_U=W T|_U\) under the declared sparsity/allowed blocks; prove the exact statement and find where it fails for nonlinear/tensor contexts. For finite-horizon CA, relate this to state-space reachability/observability under the context.
- **Contextual tensor/restriction cost.** Let \(E\) be a linear contraction/observation on declared boundary ports. Define minimum resource (rank, diagonal dimension, restriction monotone price) of a replacement \(S\) with \(E(S)=E(T)\). Be explicit about the preimage class; distinguish the exact value from a lower/upper bound.
- **Contextual coarse-graining.** An environment restricts the reachable internal states and admissible future boundary streams. Compare exact input-aware quotients in the closed ring, open trace-preserving block, periodic homogeneous/heterogeneous embeddings, fixed-boundary, and feedback contexts. Separate exact, distributional and approximate claims.

## Required Round-3 questions

1. **Basic theorems.** Prove (or refute) the finite-horizon minimal-quotient theorem, monotonicity under environment refinement (if \(E_1\) exposes no more than \(E_2\), then \(C(R\mid E_1)\le C(R\mid E_2)\) under stated hypotheses), and at least one composition/submultiplicativity or feedback inequality. State hypotheses and prove any bridge.
2. **CA context atlas.** Implement an exact small-case atlas of \(C(R\mid E)\) for elementary radius-one rules and environment families (zero/fixed boundary, restricted boundary alphabets, all free boundary streams, periodic homogeneous and heterogeneous rings, simple feedback environments, observation restrictions). Compare with full-state, uncontextual quotient, linear observability rank, ordinary time-cut rank, static cut profiles, \(g\), and MPO bond dimension. Test held-out rules and sizes; no exponent from small fits.
3. **Same cuts, different context.** Find the smallest actual CA-rectangle (or explicitly finite-state) pair with identical declared individual cut spectra but different composite/coupled cut profile or different \(C(R\mid E)\) under the same \(E\). If only an abstract non-CA tensor witness exists, say so. Minimize the witness and check whether conventional invariants (affineness, image size, 3-tangle, graph connectivity, etc.) already separate it.
4. **Environment variation and feedback.** Exhibit environments \(E_0,E_1\) that reverse the ordering of two regions' contextual costs, or prove no reversal is possible in a broad class. Test feedback vs open-loop and observation restriction. Quantify the smallest witness.
5. **Operational use.** Show whether \(C(R\mid E)\) predicts a concrete decision (streaming memory, sensor/actuator placement, simulator partition, retained state) better than strong inexpensive baselines; otherwise report the negative result. Count preprocessing/interface maps and runtime/storage separately.
6. **Novelty audit.** Thoroughly search classical automata minimization (Myhill–Nerode, Moore/Mealy minimization, don't-cares/constrained inputs), computational mechanics/causal states, causal abstraction, cybernetics (requisite variety/good regulator), interface automata/modular synthesis, model reduction with exogenous inputs, contextual emergence, tensor-network context/rank, network coding, and CA coarse-graining. Record exact versions/theorems/URLs and the closest prior result; do not claim novelty without it.

## Round-3 lanes

1. **Definitions and finite-state theory** (`experiments/contextual_theory/`): formal models, minimal contextual quotient theorem, monotonicity, composition/feedback inequalities, sanity limits, reference implementation and tests.
2. **Contextual CA coarse-graining atlas** (`experiments/contextual_ca/`): exact environment-family atlas, closed-vs-open disappearance, reachability/stream restrictions, held-out rules, comparisons.
3. **Contextual tensor/linear rank** (`experiments/contextual_tensor/`): linear formula and proof, context-restricted rank examples, actual CA-rectangle gluing witness search, port/frame audit.
4. **Contextual observation and control** (`experiments/contextual_control/`): environment-dependent sensor/actuator/feedback policies, exact small solutions, baselines, measured gains or impossibility.
5. **Composition, feedback and ordering reversals** (`experiments/contextual_composition/`): composition inequalities, feedback environments, two-region ordering reversals, minimal witnesses.
6. **Source and novelty audit** (`sources/round3_*`): exact primary-source audit and closest-work ledger; include cybernetics/computational mechanics/automata/tensor-network/network-coding connections.
7. **Adversarial replication** (`experiments/contextual_adversarial/`): independently derive the smallest witnesses, challenge trivialization/definitional collapse, look for cheaper realizations, test whether conventional invariants explain everything, minimize counterexamples; report directly to coordinator.
8. **Lean formalization** (`proofs/lean/Contextual.lean` and `proofs/lean/contextual/`): formalize at least the finite quotient minimality/cardinality theorem, monotonicity under context refinement, and the linear contextual-rank formula or exact algebraic inequalities; keep theorem scope explicit; no Mathlib unless needed.
9. **Cross-model bridge and linear-systems exact characterization** (`experiments/contextual_bridge/`): compare finite-state quotient, linear observability/reachability, and tensor contexts; prove exact correspondences where valid and explicit counterexamples where not; determine whether linear contextual complexity reduces to a known Hankel/observability rank.
10. **Operational benchmark** (`experiments/contextual_use/`): held-out CA rules/sizes, streaming simulation, sensor/control placement, simulator partition; compare \(C(R\mid E)\) to full state, uncontextual minimization, observability rank, cut/g/MPO baselines; measure preprocessing/interface overhead.

## Integration and handoff

- Every lane edits only its own directory and writes lane-local `notes.md` and `claims.tsv` with the canonical columns; tests under a unique `tests/test_contextual_*.py` name. Use package-qualified imports (`from experiments.<lane> import ...`) to avoid module collisions.
- Record exact versions, theorem numbers, fields, hypotheses, URLs, correction status and formalization scope in the source ledger.
- Label every claim proved, independently reproduced, numerically supported, conjectural, or refuted. External theorems are conditional until audited.
- Commit in each isolated worktree and report branch, commit, tests, changed files, and open risks. Coordinator merges and checks all certificates.
- Round-3 first integration point: a shared minimal fixture for (a) a finite-state context quotient and (b) a linear context rank; lanes must be able to reproduce each other's fixture from definitions.
- Stop condition: if a definition collapses to a conventional invariant on a broad class, prove the collapse and preserve it as the main result; if a contextual separation survives, exhibit the machine/protocol/certificate and its allowed operations.
