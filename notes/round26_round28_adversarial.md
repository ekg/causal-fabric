# Round 28 Adversarial Challenge and Counterexample Resolution

This note records the independent adversarial model/refutation worker and the
main implementation's exact recomputation of its key counterexamples. The
worker was read-only and wrote validation scripts under `/tmp`; no repo files
were edited by the worker. The four concrete counterexamples C1, C2, E4 and E5
are recomputed in `experiments/round26_round28/lab.py`
(`adversarial_counterexamples` check); E1–E3 are resolved by the declared
criterion hypotheses.

## Criterion theorem verified

The worker proved the refinement-map criterion sound and complete for the
declared finite total-Moore subclass: realization by local tables iff a map
`rho` from reachable global configurations to the reachable residual quotient
exists with initial, declared-observation and all-action commutation
conditions. The map is unique/canonical for a fixed network and may be
non-injective; its kernel is exactly behavioral equivalence on reachable
configurations. Requiring commutation only on enabled actions, dropping the
availability mask from observation matching, requiring an injective map, or
requiring the map on all product configurations (including unreachable ones)
is respectively unsound or incomplete.

## Recomputed counterexamples (check `adversarial_counterexamples`, all PASS)

* **C1 (noncommuting private specification).** Two private actions `a,b` on
  disjoint components and a 2-state parity spec with transitions
  `q0 --a,b--> q1`, `q1 --a--> q0`, `q1 --b--> q1`, outputs `0,1`.
  Residual classes 2, traces `ab=[0,1,1]`, `ba=[0,1,0]`. Private disjoint
  updates commute on global configurations, so no finite local realization
  exists. Exhaustive bounds `n_i≤2` find zero feasible profiles
  (`(1,1):16/16`, `(1,2):144/144`, `(2,1):144/144`, `(2,2):1296/1296`
  candidates excluded with digests).
* **C2 (period-3 parity local memory).** Two private actions `a` (component 0)
  and `b` (component 1); 3-state spec `q_i --a--> q_{i+1 mod 3}`,
  `q_i --b--> q_i`, outputs `[0,0,1]`. Residual classes 3; trace
  `aa=[0,0,1]`. Component 1 is untouched by `a`, so parity output sequence
  0,0,1 along `aa` forces at least three local output states on component 0,
  independent of component 1. Exact checks: profile `(3,1)` feasible
  (2,048 candidates enumerated all? first witness; full enumeration recorded),
  profile `(2,2)` infeasible with 1,296/1,296 candidates excluded and digest.
  Thus product `4≥3` is not sufficient and residual-count order does not order
  local product: parity P2 has residual 2/min product 4 while C2 has residual
  3/min product 3.
* **E4 (availability deadlock).** One shared action `c` on both components,
  constant local outputs and availability spec with observations
  `((0,0),1) --c--> ((0,0),0) --c--> ((0,0),1)`. A mask-0 state followed by
  a demand for mask-1 is unrealizable at every finite budget because a
  disabled shared action self-loops forever; exhaustive `n_i≤2` finds no
  feasible profile (full exclusions/digests). This is the necessary
  spec-side condition `mask_c=0 ⇒ quotient stutters on c`.
* **E5 (shared-toggle correlation).** One shared action `c` on both
  components, output-tuple spec `(0,0)↔(1,1)`. Local profile `(2,2)` has
  product 4 but only 2 reachable configurations (synchronized diagonal),
  equal to 2 residual classes and an injective abstraction. Unreachable
  product configurations `(0,1),(1,0)` have observations outside the quotient
  image, proving why the criterion is restricted to reachable configurations.

## E1–E3 hypotheses resolved

* **E1 enabled-only commutation unsound:** criterion requires action
  commutation for all actions, including declared disabled self-loops.
* **E2 dropping availability mask from observation matching unsound:**
  criterion enforces declared protocol observation equality at every reachable
  configuration.
* **E3 injective/full-product map incomplete:** parity instance requires a
  non-injective reachable map; E5 has unreachable product states with
  observations outside the quotient image.

## Model precision corrections incorporated

* Python `Signature` enforces nonempty participants and owner membership;
  Lean is a two-component participant-mask model and now includes a
  `nonempty` field (`part0 a = true ∨ part1 a = true`) for parity with the
  finite model. Lean remains slightly more permissive in not recording owner
  labels; this does not affect soundness/completeness because action
  commutation and local participant tables are explicit.
* Parity observation is declared only for binary/group-valued local outputs;
  the lab uses binary outputs for parity protocols.
* Protocol alphabets are part of the specification; changing availability to
  parity changes the spec/residual quotient (4→2), not a free gauge
  transformation.
* Disabled-action self-loop is a declared totalization; availability specs
  must satisfy the mask-0 stutter condition.
* Bounds count local state cardinalities. Shared action counts, participant
  sets and table entries are reported separately and are not hidden in the
  local-state criterion; no claim is made that local-state bounds charge
  communication cost.
