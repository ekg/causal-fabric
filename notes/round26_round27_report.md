# Round 27 Report: Constructive Inverse Realization and Necessary Organization

*Baseline: clean approved Round 26 at `190adb283122dc8f65b9e7c737542e999b4321b1`. Additive work only; root historical `claims.tsv` preserved.*

## Objective covered in this stage

Starting from the preserved Round-26 baseline, this stage develops and
executes a finite causal inverse/realization core:

* finite deterministic Mealy/Moore causal transducers with endogenous local
  input order (no primitive global clock, simultaneous update, or free
  scheduler);
* residual quotient construction, exact trace preservation, exact prediction,
  and reachable-residual minimality in Lean/Mathlib;
* executable inverse synthesis from finite behavior trees, held-out
  prediction on explicit and generated withheld machines;
* state-budget lower bounds with explicit distinguishing-word certificates,
  constructible accessible expansions, and composition counterexamples;
* linear Hankel/tensor-flattening rank checks, exact rank-gap/nonlinear
  obstruction certificates, and experiment-alphabet relativity;
* transition-system causal recoding hierarchy calibration;
* an endogenous asynchronous causal-poset network calibration distinguishing
  local physical state from historical execution position;
* primary-source verification, conservative novelty audit, and independent
  adversarial challenge.

## Lean formalization

Module:
`proofs/lean_mathlib/round26_metadata/Round27/CausalInverseRealization.lean`

* Compiled directly with `lake env lean proofs/lean_mathlib/round26_metadata/Round27/CausalInverseRealization.lean` under the Lake/Mathlib environment. It is stored in the permitted Round-26 metadata prefix rather than inside `NecessaryOrganizationMathlib/Round26/` so that the preserved Round-26 recursive nonvacuity module scan and its historical module count stay byte-reproducible.
* Contains **56 theorem/lemma declarations**; all checked with `#print axioms`.
* No `sorry`, `admit`, `native_decide`, `unsafe`, or custom mathematical
  axioms. Only standard axioms `propext`, `Classical.choice`, `Quot.sound`.
* Key declarations:
  * Mealy: `quotient_trace_mk`, `residualEquiv_iff_quotient_eq`,
    `exact_prediction`, `quotient_observable`, `factorMap_injective`,
    `card_quotient_le_of_tracePreserving`,
    `card_quotient_eq_of_surjective`, `reachable_quotient_minimal`.
  * Moore: quotient trace/prediction/observability/bisimulation and the
    non-vacuous 3-state-to-2-class example with `card_quotient_eq_two`.
* Statement map: `notes/round26_round27_theorem_map.tsv`.
* Scope caveat formalized in commentary: the quotient/minimality layer is
  classical Myhill–Nerode/Moore/coalgebra mathematics; novelty is limited to
  exact finite-transducer integration and checked extensions.

## Executable exact lab

Entry point: `python3 -m experiments.round26_round27.run_all`
Output: `experiments/round26_round27/data/results.json`
Result: **11/11 check groups pass**, zero failures.

1. `synthesis_prediction` — six explicit withheld transducers (2–4 states,
   including cumulative recoding, nonlinear 3-state, unreachable-fourth-state 4→3,
   linear $\mathbb F_2$, ternary 3-state); all synthesized realizations
   exhaustively behavior-equivalent and all held-out predictions match.
2. `generated_prediction` — twelve generated random 3-state Boolean
   transducers (seed 2701), hidden behind behavior trees; all minimal
   quotients recovered and all held-out predictions verified.
3. `partial_identifiability` — exact counterexample: two 2-state machines
   agree through depth 1, first differ at word `(1,1)` length 2 with traces
   `[0,1,0]` vs `[0,1,1]`.
4. `resource_synthesis` — all pairwise quotient-state distinguishing-word
   certificates; budget $N$ realized; accessible $N+1$-state expansion
   re-minimized to $N$ for all six test quotients (e.g. 4 states/6 pair
   certificates → 5-state expansion → 4-state quotient).
5. `linear_hankel_tensor` — six observable/controllable linear systems over
   $\mathbb F_2,\mathbb F_3$ dims 1–3; exact Hankel rank $=r=\log_p$
   quotient states; Markov parameters reproduced. Scoped to declared linear
   systems.
6. `hankel_rank_gap` — unary 3-state DFA: GF(2) Hankel rank 2, rational rank
   3, residual states 3; nonlinear 3-class quotient not realizable by an
   $\mathbb F_2$-linear state vector because 3 is not a power of two; a
   nonlinear 3-state realization exists.
7. `composition_nonmonotonicity` — constant-after-parity composition
   collapses component minimal states `[2,1]` to 1; independent-input
   parallel product of two parities has 4 minimal states.
8. `experiment_alphabet` — Boolean Moore machine has 3 residual classes on
   `{0,1}` (word `0` separates 0 and 1) but 1 class from init on restricted
   input `{1}` where behavior is constant 0.
9. `recoding_equivalence` — shift vs cumulative D=1 binary transition
   machines: fixed-state and global I/O relabeling fail; state-dependent
   input-edge relabeling/causal invertible recoding, equal state count, and
   equal profile hold; original labeled state-output behavior is not equal.
10. `async_causal_network` — six-event two-node two-message poset: 12
    predecessor-closed downsets, 12 linear extensions, 12 residual predictor
    states (4 bits) under observable next-event protocol vs 4 local physical
    states (2 bits); non-downset cuts `{5}`/`{2}` rejected; no global clock.
11. `fixed_state_uniqueness` — echo E vs precharged E': equal behavior, unique
    isomorphism swaps 0/1 and moves init, no fixed-state isomorphism,
    automorphism group trivial.

### Adversarial/dialectical outcomes

The independent adversarial challenge (summarized in
`notes/round26_round27_adversarial.md`) produced exact counterexamples H1–H6.
The lane checks recompute H1–H5 and the approved claims incorporate those
corrections; H6 is retained as a bounded follow-up design observation, not
promoted to a central claim:

* H1: minimal realization uniqueness is up to initial-state-preserving
  isomorphism, not fixed-state identity (check `fixed_state_uniqueness`).
* H2: finite-horizon behavior alone cannot guarantee infinite-horizon
  generalization without a state/horizon bound (check
  `partial_identifiability`; Tether/Gold prior art).
* H3: finite-field Hankel rank is not equal to residual state count for
  arbitrary nonlinear deterministic machines (check `hankel_rank_gap`).
* H4: resource budgets are non-monotone under composition/parallel product
  (check `composition_nonmonotonicity`).
* H5: contextual residual class counts depend on the declared experiment
  alphabet (check `experiment_alphabet`).
* H6 (not promoted): reachable-set/profile counts are scope-bound and do not
  determine a unique global rule; non-monotone layer profiles require declared
  observation/alphabet initial sets. Only the finite certificates H1–H5 in
  the stored lane checks are used in Round-27 claims; the broader CA/profile
  scans are retained in `notes/round26_round27_adversarial.md` as follow-up
  research directions rather than silently promoted.

## Source and novelty audit

`sources/round26/round27/source_validation.json` records 12 verified primary
source metadata records (Nerode 1958; Moore 1956; Ho–Kalman 1966; Tether
1970; Paull–Unger 1959; Gold 1978; Oseledets 2011; Shalizi–Crutchfield 2001;
Rutten 2000; Fannes–Nachtergaele–Werner 1992; Hopcroft 1971; Angluin 1987)
with DOI/URL, verification method, supported claim, and caveat. Web search
tool response `my3mwozlx9sk4g` supplied metadata; arXiv abstract was fetched
(response `my3mxxit4ux710`) and its exact quote hash is recorded. Prior-art
collapse is explicit: residual minimization, reduced machines, Hankel-rank
realization, tensor-train flattening rank, and causal-state prediction are
classical. No priority claim is made; search-based absence is not novelty
proof.

## Independent audit

A fresh read-only independent reviewer audited candidate commit `d6f7940`:
static line-by-line recomputation matched all load-bearing numeric results and
the 56 Lean declaration/theorem-map names, with no P0/P1 blockers. Eight P2
precision/documentation findings were addressed (H6 summary artifact,
unreachable-fourth-state wording, hashed docs, computed seven-row recoding
table, explicit disabled-event self-loop protocol, caveats, hygiene, source
provenance); the full audit record is `notes/round26_round27_audit.md`. The
supervisor re-ran executable gates after the fixes.

## Verification commands

```bash
python3 -m experiments.round26_round27.run_all
python3 tools/check_round26_round27.py
python3 tools/check_round26_lean.py
python3 tools/check_round26_all.py
REPRO_JOBS=16 bash tools/reproduce.sh --quick
```

## Preservation and unresolved frontiers

* Baseline `190adb2` remains an ancestor; root historical `claims.tsv` is
  byte-identical to baseline; all new files live under additive declared
  Round-26 prefixes; Round-26 checker and quick contract are required to pass
  before completion.
* Open directions (not completion blockers): general distributed saturation
  laws beyond product profiles; asymptotic/unbounded resource laws; arbitrary
  nonlinear encoder/state-amalgamation classification; representation-
  independent geometry; general categorical unification; and independent
  external specialist review. No physical-spacetime, biological, or agency
  claim is made.
