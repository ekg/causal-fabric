# Coordinator notes — Round 3 contextual complexity audit

Working notes for integration; not claims until cross-checked.

## Finite-state contextual quotient: what must be fixed

- A replacement theorem depends on whether `R'` must be a quotient of `R` or may be an arbitrary machine with the same interface. A quotient of `R` is always optimal among quotient maps by residual-function classes; an arbitrary replacement can be smaller if the context only reaches a restricted subset of state/interface pairs, or if R was not minimal to begin with.
- Fix initial sets and coupling. The pair `(x,q)` is the natural reachable object, but a replacement `R'` does not see the environment state `q`. For a fixed initial environment state, only reachable pairs from the declared initial set matter. For a context-independent quotient, equivalence on `X` must quantify over all environment states that can co-occur with x/x' or be declared reachable.
- Sanity limits required:
  - context that exposes no output/input distinguishes nothing: one class, `C=0` bits (if cost is ceiling log2 state count);
  - context that exposes full interface behavior for all input sequences recovers the ordinary minimal Mealy machine;
  - if context only restricts reachable states but still observes full output, the quotient is ordinary behavioral minimization restricted to reachable states.
- Monotonicity must be oriented: if E2 can simulate/expose everything E1 can (E2 refines E1), then E2-equivalence is finer, so `C(R|E1) <= C(R|E2)`, provided reachability/allowed-continuation sets are handled consistently. Feedback or state-dependent input restrictions can break naive "more inputs means more cost" statements if they also change which states are reachable; state hypotheses explicitly.

## Linear context rank: exact simple theorem

Let `T : V -> W`, allowed input subspace `U <= V`, and observation map `Q : W -> Z` (or quotient by ignored output subspace). Seek any linear `S : V -> W` satisfying `Q S|_U = Q T|_U`. Then

`min rank(S) = rank(Q T|_U)`.

Proof:
- Lower bound: `rank(Q T|_U) = rank(Q S|_U) <= rank(S|_U) <= rank(S)`.
- Upper bound: factor `R = Q T|_U : U -> Z`; choose a linear section `s : im R -> W` with `Q s = id`; define `S|_U = s R` and `S=0` on a complement of `U`. Then `rank S = rank R` and `Q S|_U = R`.

Caveat: if `S` must respect block sparsity/local party structure, or if the context is a general tensor contraction with a nonlinear/tensor-rank objective, the section argument may fail and `min rank` can be strictly larger. That is precisely the bridge that must be proved or refuted, not assumed.

## Linear finite-horizon systems

For `x_{t+1}=A x_t + B u_t`, `y_t = C x_t`, restricting inputs to `U` and observing `Q y`, the contextual transfer/Hankel operator is `Q * (block Hankel of impulse response restricted to U)`. Its rank is the minimal state dimension of a linear realization of the contextual external behavior. In general this rank is at most ordinary observability/reachability rank and can be strictly smaller when the context excites only a subspace or observes only a quotient. Conversely, when all inputs are allowed and outputs fully observed, it should equal the ordinary minimal realization dimension; when only reachability is restricted, link to residual/observability quotient on reachable states.

## Rule 90 closed/open caution

The closed-ring parity quotient is exact because the global parity `P(x)` is invariant and output-observable on the closed domain. On an open block with boundary traces exposed, two states in the same parity class can have different boundary traces under an exogenous boundary pair; unless the context restricts those pairs to a parity-consistent subset, the quotient is not an input-aware transducer congruence. This is a concrete instance of `C(R|E)` changing with E, but it must be checked that the difference is not merely a changed output alphabet/task definition.

## Adversarial collapse checks

- If a claimed `C(R|E)` is just `ceil(log2 |Reach_E(R)|)`, it ignores behavioral merging; distinguish.
- If it is just the ordinary minimal Mealy machine, `E` has no content; distinguish.
- If it is just observability rank of a linear system, test nonlinear and restricted-input cases.
- If all examples are explained by changed observation alphabet or increased output requirements, the contextual claim collapses.
- Empty-context and full-context limits must be included in every implementation.
