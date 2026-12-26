# Round 29 Report: Unbounded Finite-Memory Availability Distributed Realization

*Baseline: approved Round-28 commit `29b4bd08b512757b45bec5749a9828008a99b7d5`.*

## Theory

For the Round-28 availability protocol (observation = component output tuple plus
enabled mask), derive local information from projections of successful
commitment histories. For each component i define closure under actions not
involving i, initial compatible residual set X0_i, and local transition
`step_i(X,a)=closure_{not i}({next(q,a): q in X, mask_a(q)=1})`. Reachable local
sets L_i are subsets of residual set R, hence |L_i| <= 2^r.

**Criterion (necessary and sufficient).** A finite realization without budgets
exists iff: (1) disabled actions stutter in the residual quotient
(`mask_a(q)=0 => next(q,a)=q`); (2) every X in L_i has constant component output
`out_i`; (3) on every reachable canonical tuple state `(q, X_i)` under successful
actions, for every action a, `mask_a(q)=1` iff all participants have local
expectation/ready truth `X_i` contains some residual with `mask_a=1`; for mask0
collective refusal means at least one participant has no mask1-compatible
residual. Guards are forced as ready(a,X) iff X intersects mask1; transitions map
X to step_i(X,a). This gives a canonical realization with <=2^r states/component.
The necessity proof uses that a component's local state depends only on its
successful projection; if a compatible set contains a mask1 residual its local
guard must be defined; collective refusal otherwise follows. Replacement:
an oversized component can be replaced by its canonical compatible-set machine
without increasing any other component's budget (validated 8-state -> 2-state
replacement keeping other component at 2).

## Exact lab (6/6 checks pass)

`python3 -m experiments.round26_round29.run_all` ->
`experiments/round26_round29/data/results.json`

1. `six_event_characterization`: R=12, canonical L_i=7 each (3 bits), cutoff
   2^12=4096 holds; 12 reachable tuple states, 16 successful edges; canonical
   network realized/verified.
2. `six_event_exact_pareto`: canonical blocks partition R (7 per component); all Bell(7)=877 canonical-block
   partitions per component checked (sizes 6/7; feasible profiles
   `[[6,6],[6,7],[7,6],[7,7]]`; Pareto `[6,6]`, bits `[3,3]`; witness verified).
   Independent audit stronger searches (1040 base-class-refining residual
   partitions and 26 closed output/private-readiness-consistent subsets) confirm
   no <=5-state family and min 6. Round-28 `[7,7]` is dominated; certification is
   scoped to these exhaustive searches, not a general union-of-blocks theorem.
3. `availability_bounded_crosscheck`: criterion agrees with Round-28 independent
   exhaustive bounded synthesis on E5 shared-toggle availability-lift (2,2),
   E4 deadlock (infeasible), two-private-flip availability (2,2).
4. `coarser_protocol`: E4 availability fails `disabled_not_stutter`; outputs-only
   projection collapses E4 to 1 residual and trivial (1,1) realization. Identifies
   mask-dependent proof steps (disabled stutter, collective refusal, ready guard).
5. `component_replacement`: 8-state oversized parity component replaced by 2
   canonical states while other stays 2; both realize; cutoff 2^2=4.
6. `parametric_parity`: private parity law (residual2, each state >=2, reachable
   >=2^k) and C2 period-3 reversal (residual3/min product3 vs P2 residual2/product4);
   scalar parity examples protocol-qualified, not claimed as availability checks.

## Lean

`proofs/lean_mathlib/round26_metadata/Round29/CausalAvailabilityRealization.lean`:
8 theorems/lemmas, arbitrary finite component/residual/action types:
`card_range_le` (<=2^r), `compatible_guard_trace`, `compatible_output_trace`,
`compatible_mem_trace`, `compatible_success_update`, and nonvacuous E5 shared-action
`E5Compatible`, `E5_card_range`, `E5_shared_action_guard`. Directly compiled; no
forbidden tokens; only standard axioms `propext`, `Classical.choice`, `Quot.sound`.

## Protocol qualification and prior art

Round-28 parity P2/C1/C2 use scalar parity (not component outputs+mask), so they
do not satisfy Round-29 availability hypotheses; E4/E5 availability-lift and
six-event do. Primary-source index and conservative novelty matrix are in
`sources/round26/round29/source_validation.json` and
`notes/round26_round29_sources.md` (12 inherited verified records with URLs/DOIs,
two fetched-PDF quote hashes/theorem locations, caveats). Classical Zielonka
asynchronous automata, trace theory, Pnueli–Rosner undecidability, Finkbeiner–Schewe
and bounded synthesis are acknowledged; no priority/unbounded-decidable/
physical-spacetime/agency claim.

## Preservation

Root historical `claims.tsv` byte-identical; all Round-29 files additive in
declared Round-26/27/28-compatible prefixes; Round-26/27/28 checkers and
`REPRO_JOBS=16 bash tools/reproduce.sh --quick` pass; clean committed/pushed.
