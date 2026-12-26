# Next Dialectical Objective: Information Lost under Projection

The certified counterexample establishes that causal realizations can carry
joint information discarded by marginal supports: at a reachable local-state
pair `(s,t)`, `supp(P_s) ∩ supp(P_t)` may strictly contain the residual
actually realized at `(s,t)` (here `{5,6}` vs `{6}`). The eliminated quantity is
the conditioned relation `R_q(s,t)`, not the intersection of its marginals.

Develop a general theory of this loss:

1. **Three-layer semantics.** Formalize residual support of local states,
   intersection of marginal supports, and exact conditioned joint relation;
   characterize the projection map and its fibers.
2. **Lossless marginal criterion.** Characterize exactly when marginal
   supports/projections determine joint behavior (relational lossless-join /
   acyclic / sheaf-compatible specializations), with finite certificates and
   infinite separating families when they do not.
3. **Indispensable correlation and memory.** Quantify how much extra local
   memory eliminates dependence on correlations; distinguish state-count,
   bit, table and interface costs, keeping time endogenous to local
   commitment/pass order.
4. **Higher-arity projection hierarchy.** Generalize beyond k=2 using explicit
   tuple relations, pairwise/ternary projections, and exact obstruction
   invariants; compare with contextuality/sheaf-theoretic compatibility and
   nonnegative/Boolean tensor factorization.
5. **Constructive algorithms and machine-checked core.** Give exact finite
   decision procedures, structural obstructions, and Lean-checked theorems
   from operational definitions; retain Round-31 sufficiency and Round-30
   tuple-closure criterion as preserved baselines.
6. **Cross-domain correspondences.** Relate to relational database lossless
   joins, distributed synthesis, automata decomposition, information geometry
   and causal inference; audit priority/provenance and avoid unsupported
   generality or external clock assumptions.
