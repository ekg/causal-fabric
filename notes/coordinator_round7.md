# Coordinator notes — Round 7 / goal mxyekpyt-hmqc3n

## Clock-free accounting: no-free-lunch expectation

For layered machines at layers t = 0..T-1 with residual class counts q_t, Round 6 gives the time-invariant union construction with at most sum_t q_t states and max_t q_t free-clock states. In an interaction model:

- Without a clock port, phase is internal state; minimal time-invariant realization pays the layer/phase encoding.
- If the environment supplies a clock/phase label event, region cost can drop to max_t q_t, but the clock source and its information/program/interface cost must be charged to the environment/interface.
- If the region must generate or carry phase itself, the phase cost (at least log T states in the worst case for T distinct phases) stays in the region cost.
- An explicit tick port only supplies one bit/event per step; distinguishing T phases still needs log T bits either in state, in a one-hot/multi-valued event, or in an external clock program. Test that the models do not silently hide phase in the scheduler.

Async handshake/quiescence semantics must state whether stuttering/timeouts/fairness are observable; otherwise "clock-free" can hide time in protocol timing.

## Compressed Rule-90 caveat: support size is not log T

For Rule 90 at time T, the Frobenius expansion has support size 2^popcount(T), which can be Theta(T) (e.g. T=2^k-1), not poly(log T). A poly(g, log N, log T) query algorithm therefore cannot enumerate the light-cone support. It must exploit grammar/SLP dynamic programming or a finite/weighted-automatic representation of the spacetime kernel, and must be checked for non-dyadic/boundary/wrap cases.

For T=2^k-1, the kernel is all offsets of one parity, so a parity/partition monoid evaluation over an SLP may compute the answer in O(g) (if the query is a contiguous window; cyclic/row offsets must be handled). For general T, the submask/automatic mask depends on bits of T; its finite monoid/automaton size must be bounded by poly(log T), and SLP evaluation cost by poly(g, log T). If that fails for a rule/time, record it as a counterexample to the target rather than silently using T-step expansion.

Nonlinear rules need separate structural proofs or reductions. Do not infer hardness from a failed search; fixed-rule vs rule-as-input and binary vs unary T must be explicit. Important baseline: for ordinary explicit initial configurations, unary-T prediction for Rule 110 is P-complete (Neary–Woods) and binary-T prediction for a fixed universal CA is PSPACE-complete in the usual finite-configuration setup. Thus a poly(g,log N,log T) algorithm for Rule 110 with an initial row given by an SLP of size g≈N would put PSPACE in P unless P=PSPACE; any such claim must be checked against that reduction. For additive rules the question is subtler because the initial row can be succinct even when T is not; the SLP/automatic-kernel DP rather than light-cone expansion is mandatory.

## Task tracking

- `theory-foundations` active: waiting on Round-7 clock-free theory/models/Lean and adversarial audit.
- Subsequent tasks: `spacetime-classification`, `algorithms-data`, `realization-cost`, `verification-software`, `synthesis`.
- Acceptance requires independent verification, exact evidence, `bash tools/reproduce.sh --quick`, clean tree, pushed `origin/main`.
