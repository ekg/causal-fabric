# Round 27 Adversarial Challenge Summary

This note records the independent adversarial challenge requested for Round
27. The challenge was run as a read-only worker separate from the main
implementation. The exact certificates that are load-bearing for the
Round-27 claims were independently reimplemented in
`experiments/round26_round27/core.py` and are checked by the 11 lane checks.
H6 below is retained as a bounded follow-up design observation, not promoted
to a central claim or stored result.

## Promoted and recomputed certificates (H1–H5)

* **H1 — fixed-state uniqueness refuted.** Moore echo `E` and precharged `E'`
  have identical total behavior and two minimal states; the unique
  isomorphism swaps states and moves the initial state, no fixed-state
  isomorphism exists, and `Aut(E)` is trivial. Recomputed in
  `fixed_state_uniqueness`.
* **H2 — finite-horizon generalization refuted without a bound.** Two
  2-state machines agree on every behavior trace through depth 1 and first
  differ at word `(1,1)` of length 2, with traces `[0,1,0]` and `[0,1,1]`.
  Recomputed in `partial_identifiability`; bounded subset synthesis is
  checked in `synthesis_prediction` and `generated_prediction`.
* **H3 — finite-field Hankel rank does not equal deterministic state count
  in general.** Unary 3-state DFA for `{a^n : n ≡ 1,2 mod 3}` has exact
  GF(2) Hankel rank 2, rational rank 3, and three residual classes; a
  3-class nonlinear quotient cannot be realized by an F2-linear state vector
  because observable linear quotient counts are powers of two. Recomputed in
  `hankel_rank_gap`; linear-only equality is checked in
  `linear_hankel_tensor`.
* **H4 — no monotone resource law under composition/embedding.** Constant
  after parity collapses component minimal counts `[2,1]` to 1, while the
  independent-input parallel product of two parities needs 4 states; budgets
  are upward-closed only for a fixed total behavior. Recomputed in
  `composition_nonmonotonicity` and `resource_synthesis`.
* **H5 — contextual classes depend on declared experiment alphabet.** A
  3-state Boolean Moore machine has 3 residual classes on full alphabet
  `{0,1}` (word `0` separates states 0 and 1) and 1 class from init under
  restricted alphabet `{1}` where behavior is constant 0. Recomputed in
  `experiment_alphabet`.

## Follow-up design observation (H6, not promoted)

The adversarial worker also reported a bounded cellular-automaton/profile
exploration: at window 2 and height 2 with zero initial block and free
boundary alphabet, all 256 Boolean rules give class-count profiles
`[1,1,1]` (68 rules), `[1,2,1]` (128), `[1,3,1]` (14), `[1,4,1]` (46);
labeled layered quotient machines have 153 classes with largest collision 32
rules agreeing with rule 0 on fired triples; rule 13/22 exhibit nonmonotone
profile `[1,3,1]` and persistent 2 bits despite final class count 1; rule 90
at width 2, height 3 has `[1,4,4,1]`; rules 90 vs 94 with zero init agree at
height 1 and differ at height 2. These are worker-reported bounded scans,
not reimplemented as Round-27 stored checks and not used to claim universal
profile laws. They motivate a future declared-observation/reachable-set
study of nonmonotone cut profiles and initial-set under-determination.

## Corrected hypotheses used in Round-27 claims

1. Minimal deterministic realization is canonical as the residual quotient
   and unique up to initial-state-preserving isomorphism, not fixed-state
   identity.
2. Finite behavior data certify infinite-horizon predictions only with a
   declared sufficient horizon/state bound or equivalence oracle.
3. Linear Hankel/flattening rank equals minimal linear dimension; arbitrary
   nonlinear deterministic state counts require residual/field-aware
   obstruction checks.
4. Budgets are upward-closed for fixed behavior; no universal monotonicity
   under composition or embedding is claimed.
5. Contextual residual counts and memory predictions are relative to a
   declared experiment alphabet/context.
6. Reachable-set/profile counts are scope-bound and do not by themselves
   determine a unique global rule.
