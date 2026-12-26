# Round 28 Report: Finite Asynchronous Distributed Realization

*Baseline: clean approved Round-27 commit `ea1768829859116946d449eb31ac07afbc99b9aa`.
Additive material only; root historical `claims.tsv` and all Rounds 1–27 artifacts
remain unchanged.*

## Scope and model

Two or more finite components; each component has a finite local state set
(states `0..n_i-1`, initial state fixed to `0` without loss by local state
relabeling), a local output function, and partial local guarded transition
tables for the actions in which it participates. Actions have an owner and a
nonempty participant set; private actions have one participant, shared
communication/commitment actions have at least two. An action is enabled iff
every participant has a local successor; firing updates only participants,
and a disabled action is a declared total self-loop. Execution order is an
action word/local commitment sequence; there is no primitive global clock,
simultaneous global update or scheduler state.

A specification is a finite deterministic Moore machine over the same action
alphabet and a declared observation alphabet. The four observation protocols
are:

* `availability`: `(local_outputs_tuple, enabled_action_bitmask)` — the mask
  is explicitly part of the observation, not a free query to the cut;
* `outputs`: `local_outputs_tuple`;
* `parity`: xor/parity of the local output values;
* `silent`: constant `0`.

Each protocol is a declared map of global configurations. Coarser protocols
never read a hidden cut or enabledness mask.

## Constructive criterion and Lean formalization

For a network `N` and specification `S`, let `Reach(N)` be its reachable global
configurations and let `S.Quot` be the residual quotient of `S`. A
**refinement map** is a map `rho : Reach(N) → S.Quot` satisfying
`rho(init) = [init_S]`, observation agreement, and action commutation for all
reachable configurations and actions. The map is not required to be injective:
one specification residual class may contain multiple reachable implementation
configurations.

Lean module:
`proofs/lean_mathlib/round26_metadata/Round28/CausalDistributedRealization.lean`
(41 theorem/lemma declarations; compiled directly under the Lake/Mathlib
environment; no `sorry`, `admit`, `native_decide`, `unsafe`, or custom axioms;
axioms `propext`, `Classical.choice`, `Quot.sound` only).

Key proved implications (`notes/round26_round28_theorem_map.tsv`):

* `realizes_of_refinement`: existence of a refinement map implies behavioral
  realization for all finite action words.
* `refinementMap_of_realizes`: any realization induces a canonical refinement
  map from reachable network configurations (completeness).
* `rhoReach_surjective`: the canonical map is surjective onto all reachable
  specification residual classes.
* `card_reachClass_le_reach`: reachable spec residual classes ≤ reachable
  network configurations.
* `card_reach_le_product`: reachable network configurations ≤ `|S0| * |S1|`.
* Non-vacuous parity instance: `N_realizes_S` proves a two-component
  private-flip network realizes the 2-state parity spec; `rho_not_injective`
  proves its refinement map is non-injective.

The Lean scope is two components, arbitrary finite local state types, an
arbitrary action type and an arbitrary observation map; Python lab checks
cover two and three components over declared small bounds.

## Exact executable lab (8/8 check groups pass)

Entry point: `python3 -m experiments.round26_round28.run_all`
Output: `experiments/round26_round28/data/results.json`

1. **`parity_separation`** — private actions `a,b`, binary local outputs, xor
   parity protocol, 2-state parity spec. Exhaustive bounds `n_i ∈ {1,2}`:
   profiles `(1,1)`, `(1,2)`, `(2,1)` are infeasible with full counts/digests
   (16, 144, 144 candidates); only `(2,2)` is feasible, Pareto state/bit
   profiles `(2,2)`/`(1,1)`. All 1,296 candidates of profile `(2,2)` were
   enumerated: 2 feasible networks, both with 4 reachable configurations
   (never central residual count 2), both non-injective refinements, zero
   direct-quotient candidates. Analytic private-owner parity-change proof
   supports the two-state lower bound beyond the exhaustive grid.
2. **`protocol_comparison`** — same two-bit behavior under four protocols:
   availability residual 4, outputs residual 4, parity residual 2, silent
   residual 1. Pareto bits: availability/outputs/parity `(1,1)`, silent
   `(0,0)`. Availability/outputs have injective 4-config realizations; parity
   keeps local memory `(1,1)` and reachable 4 while refining 2 residuals;
   silent has 1 config and 0 bits. No coarser protocol accesses the cut.
3. **`locality_family`** — six-case private/shared participation family:
   PrivateToggleBits residual4/profile `(2,2)` injective; PrivateToggleParity
   residual2/profile `(2,2)` reachable4 refinement; SharedToggleParity
   feasible `(1,2),(2,1),(2,2)` with Pareto state `(1,2),(2,1)` and bits
   `(0,1),(1,0)`; SharedToggleBits profile `(2,2)` reachable2 synchronized;
   PrivateCoordImpossible all 4 bounded profiles infeasible with full
   exclusions; SharedCoordFeasible Pareto `(2,1)` after sharing the
   coordinating action.
4. **`independent_crosscheck`** — separate module
   `experiments/round26_round28/exhaustive.py` independently enumerates local
   tables and checks direct product-BFS trace equivalence without the
   refinement criterion. Feasible profile sets agree on all four declared
   instances; on all 1,296 candidates of the 2x2 parity domain the refinement
   criterion and direct BFS agree on every candidate (0 mismatches).
5. **`heldout_prediction`** — six generated nontrivial hidden-network
   behaviors (seed 2801, 17 attempts; residual classes `[2,2,2,2,4,2]`,
   alternating parity/output protocols) agree between solver and
   independent exhaustive enumeration; all hidden networks realize their
   derived specs. Four held-out k=3 parity masks (`100,110,111,011`) test a
   quantitative prediction: predicted minimal state profile `(2 if mask_i else
   1)`, bits `(1 if mask_i else 0)`, reachable count `2^{sum(mask)}`, and
   refinement iff `sum(mask)>1`; all four match exact synthesis.
6. **`round27_composition_crosscheck`** — Round-27 composition calibration:
   constant-after-parity minimal 1 matched by silent spec profile `(1,1)` and
   1 residual class; independent parallel parity product minimal 4 matched by
   private-parity profile `(2,2)` with 4 reachable configs refining central
   parity residual 2. Round-27 stored values are read directly from
   `experiments/round26_round27/data/results.json`.
7. **`adversarial_counterexamples`** — C1 noncommuting private-action parity
   spec residual2 all bounded profiles infeasible; C2 period-3 parity spec
   residual3 profile (3,1) feasible/2048 candidates and (2,2) infeasible/1296
   excluded; E4 availability mask-0 deadlock all bounded profiles infeasible;
   E5 shared-toggle reachable2/product4/residual2; E1–E3 criterion hypotheses
   resolved. Full note: `notes/round26_round28_adversarial.md`.
8. **`six_event_crosscheck`** — six-event two-chain/two-message poset (12
   downsets, 12 linear extensions, matching Round 27) is encoded as a
   two-component local-guard network using shared message commitment actions
   `A1`/`B1` to update receiver flags. Reachable local state sets reduce to
   `7,7` (3 bits each); 12 reachable global configs biject to downsets;
   product-BFS and criterion both PASS (injective 12=12). Protocol recount:
   action-labeled availability/outputs/parity each 12 classes; no-action
   output-language trace semantics also 12; silent 1 class with profile
   `(1,1)`.

Raw witness networks are persisted in `results.json` for parity, protocol
comparison, locality Pareto witnesses and the six-event local network; generated
held-out witnesses are verified in-process and reproducible by deterministic
enumeration. All infeasible profile certificates contain
`checked == candidate_count`, candidate counts and SHA-256 digests over the
canonical candidate universe. Pareto-minimal state and bit profiles are
complete within declared search regions (`n_i ≤ 2` in the bounded exhaustive
cases except C2's (3,1) profile and six-event witness; six-event is a verified
witness plus exact protocol counts, not an exhaustive six-action minimality
claim).

## Primary literature and novelty boundary

15 primary-source records are in `sources/round26/round28/source_validation.json`
and summarized in `notes/round26_round28_sources.md`: Zielonka asynchronous
automata, Mazurkiewicz traces, Diekert–Métivier trace theory, Genest et al.
optimal Zielonka construction, Pnueli–Rosner reactive/distributed synthesis
(including FOCS 1990 undecidability), Finkbeiner–Schewe uniform distributed
synthesis, Schewe–Finkbeiner bounded synthesis, Madhusudan–Thiagarajan local
specifications, Brand–Zafiropulo communicating machines, and related work.
Exact DOIs/URLs, web-search/fetch response IDs, fetched-PDF theorem locations,
normalized abstract quote hashes, applicability caveats and a conservative
novelty matrix are recorded. Classical ingredients are fully acknowledged;
Round-28 novelty is limited to the explicit bounded reachable-refinement
criterion, parity separation/direct-quotient certificate, and protocol-indexed
resource comparisons. General distributed synthesis may be undecidable; no
unbounded decidability claim is made. No physical-spacetime, biological or
agency claim is made.

## Independent audit and adversarial resolution

A fresh independent audit worker with shell access recomputed all key values
and digests, ran preserved gates, and found no P0/P1 mathematical/content
blocker; its only blocking issue was the missing audit record/finalization,
closed by `notes/round26_round28_audit.md`. P2 wording/witness/generated-suite
items were incorporated (nontrivial Q>=2 generated cases, witness networks
persisted, product-bound wording corrected, adversarial C1/C2/E4/E5 checks
added). The adversarial worker's C1/C2/E4/E5 and E1–E3 resolutions are
documented in `notes/round26_round28_adversarial.md` and the new exact check.

## Verification commands

```bash
python3 -m experiments.round26_round28.run_all
python3 tools/check_round26_round28.py
python3 tools/check_round26_round27.py
python3 tools/check_round26_all.py
python3 tools/check_round26_lean.py
REPRO_JOBS=16 bash tools/reproduce.sh --quick
```

## Open directions

General k-component Lean criterion beyond two components; unbounded or
asymptotic local-memory lower bounds; channel/queue and partial-transition
protocol lattices; trace-closedness constraints for general distributed
specifications; irregular observation/communication costs; synthesis of
six-event local profile minimality; and external specialist review remain
future research directions, not completion blockers.
