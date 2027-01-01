# F7 — Topology and quenched-disorder robustness of finite-budget self-maintenance

*Round 3, Program F (asymptotic systems), task F7. Governing vision:
[`DIRECTION.md`](../../../DIRECTION.md); orientation context:
[`round3/orientation.md`](orientation.md) and Round 2
[`orientation.md`](../round2/orientation.md) /
[`OPERATOR_DIRECTIVE.md`](../round2/OPERATOR_DIRECTIVE.md). Artifacts:
`experiments/spontaneous_organization/round3/f_asymptotic/disorder/`. No audit
loop was run.*

## Orientation record (AGENTS.md)

1. **Conceptual question.** Under what conditions can an organization maintain
   the causal fabric necessary for its own continuation? F7 asks which
   self-maintenance persistence/extinction properties are robust across
   potential topologies and quenched disorder/damage under exact small finite
   event budgets, and which are fragile single-topology artifacts.

2. **Alternatives and assumptions.** Apparent robustness may come from the
   supplied full potential graph, a favorable single seed, transient repairable
   damage, annealed averaging over environments, one chosen observable
   (ever-hit by budget vs state occupancy at budget), or one finite horizon. We
   separate supplied potential pair set from generated active edges, transient
   local decay from permanent (quenched) pair/node removal, full-graph from
   fixed subgraph realizations, and seeds/topologies/budgets. The model is the
   finite symmetric one-site-write local-event world of Round 1 Lane C /
   Round 2 A1–A2 with `n` node bits and edge-lifetime registers
   `ell_p in {0,...,L}`; event count is budget, not a clock. Uniform
   enabled-event selection is a declared process measure; no global clock,
   metric, lattice dimension or physical lift is assumed.

3. **Advance, boundary, failure.** Advance: exact finite-budget formation,
   quenched-subgraph and damage census with explicit robust vs fragile
   classification. Boundary: exhaustive unreachability certificates and exact
   rational finite-horizon probabilities; failure would be presenting full-K4
   conclusions as generic, treating a transient 1-event repair as quenched
   robustness, or extrapolating finite-budget laws to asymptotic threshold
   claims.

4. **Avoiding count/checklist progress.** State, witness, check and test counts
   are scaffolding. Load-bearing content is the exact budget/census probability
   structure and the counterexamples; no theorem-count or verification-count
   progress claim is made.

5. **Unresolved and redirection.** Scope is `n=4/5`, `L=2`, exact finite
   budgets and uniform enabled-event selection; no infinite-state or continuous-
   time FACM comparison is made. The findings redirect away from
   single-topology/complete-graph extrapolation toward reporting seed, quench
   convention, observable and horizon for every persistence claim.

## Exact setting and methods

`disorder_core.py` implements the symmetric self-maintenance world: node
activity bits `a_i in {0,1}`, registers `ell_p in {0,...,L}` on supplied pairs
`P`; events `decay_node` (`1 -> 0`), `decay_edge` (`ell -> ell-1`), `grow`
(`ell=0`, XOR endpoint active `-> 1`), `conduct` (active source, inactive
target, `ell>0` -> target active), `renew` (both endpoints active,
`0<ell<L` -> `L`). Each event writes exactly one site. Predicates are
`collective`, `closed_collective`, `cycle_core`, and `saturated_*` versions
requiring every positive register to equal `L`. Exact forward BFS gives minimum
event budgets and exhaustive unreachability; exact `Fraction` dynamic
programming gives finite-horizon laws under uniform enabled-event selection.

External context (non-load-bearing): quenched random dilution of contact
processes can change infinite-volume extinction from homogeneous behaviour and
produce Griffiths phases (Durrett, arXiv:2403.18592, abstract and §§1–3 read:
random edge/vertex deletion fixed before the process, polynomial density decay
below percolation threshold); quenched spatial disorder can also yield
infinite-randomness critical scaling (Vojta & Dickison,
arXiv:cond-mat/0505354, abstract read). These are infinite-volume
contact-process results and do not transfer to our finite event-budget model;
they only reinforce the distinction between a fixed quenched realization and a
full-graph/annealed description. No novelty is claimed for the general
quenched-vs-annealed distinction.

## Results (all exact; see `results.json`)

- **Formation budgets.** `closed_collective` and `collective` form in exactly
  **2** constructive events on K4, C4, P4, star S4 and 2K2 (and C5, P5, star S5
  at `n=5`); saturated versions take **3**. `cycle_core` is topology-dependent:
  K4 **5** (saturated **8**), C4 **7** (**11**), C5 **9** (**14**), and
  unreachable (exhaustive BFS) on P4/P5, S4/S5 and 2K2. All n=4 constructive
  budgets equal all-action budgets.
- **Quenched pair-retention `p=1/2`.** Each base pair is retained independently
  and then fixed. From seed 0, closed-collective reachability is **56/64** on K4
  (budget 2), **12/16** on C4 (budget 2), **7/8** on star hub, **1/2**
  on path endpoint and **2/4** on 2K2. Cycle-core reachability is **25/64** on
  K4 with budget histogram `{5:19, 7:3, 9:3, unreachable:39}`, conditional mean
  `143/25`; **1/16** on C4 (budget 7, 15 unreachable); **0** on path/star/2K2.
  The full-graph K4 budget (5) describes only 19/64 realizations and 39/64 fail;
  full-graph C4 budget (7) describes 1/16. K4 quenched edge-loss census:
  6/6 at k=1, 15/15 at k=2, 3/20 at k=3, 0 for k>=4; C4: 0 for every k>=1.
- **Transient vs quenched damage.** From a formed saturated cycle, one local
  edge decay `2 -> 1` is repaired in **1** event (`renew`) on both K4 and C4.
  Permanently removing the same pair leaves C4 cycle-core **unreachable at any
  budget** (43 reachable states checked for C4 edge removal; closed collective
  and saturated closed collective already hold at budget 0), while K4 triangle
  recovers cycle-core in **3** events and saturated cycle in **5** by recruiting
  the fourth node. K4 node removal likewise recovers cycle-core in **3** /
  saturated **5**; C4 node removal keeps saturated closed collective at budget
  0 but loses cycle-core forever. Star hub removal destroys even
  closed-collective reachability (search exhausts 2 states); leaf removal
  recovers closed collective in **2** events (saturated **3**). Under uniform
  enabled events, K4 transient saturated repair hits by h=1 with probability
  `1/10`, while quenched K4 edge removal hits cycle-core by h=3 with
  probability `1/180` (saturated by h=5: `1/8100`); C4 transient saturated
  repair is `1/9` at h=1 while quenched C4 cycle-core remains `0` through all
  computed horizons (1–3, supports 7/25/60).
- **Finite-horizon laws.** Exact hit/extinction probabilities at horizon 6:
  K4 closed hit `1131721/4536000`, extinct `353/640`; star hub hit
  `918079/3528000`, extinct `361/640`; ring C4 hit `33827/132300`, extinct
  `145/216`; path endpoint hit `43/216`, extinct `179/216`; path interior hit
  `78271/302400`, extinct `293/432`. At horizon 9 the star hub has higher hit
  (`306406242143/1066867200000` vs `11349837181129001/41232934334592000`) and
  higher extinction (`49797877/69120000` vs `900390997/1354752000`) than K4:
  topology rankings depend on observable and budget. In-goal-at-horizon can be
  much smaller than ever-hit-by-horizon (K4 h6: `2580187/42336000` vs
  `1131721/4536000`).

## Robust vs fragile, and counterexamples to single-topology claims

**Robust (within declared finite class).** Closed-collective formation budget
2 / saturated 3 whenever the seed has an incident pair; all-zero extinction is
the unique absorbing state with finite-budget extinction probabilities rising
with budget, and absorption is almost sure from every finite state under
uniform enabled selection by the Round-2 A1 finite absorption obstruction
([`A1_extinction_obstruction.md`](../round2/A1_extinction_obstruction.md));
quenched closed-collective reachability at budget 2 is conditional only on seed
non-isolation.

**Fragile.** Cycle-core existence/budget; full-graph quenched performance;
transient-to-quenched robustness; seed-invariance (K4/C4 vertex-transitivity is
a symmetry special case, not a rule property: path endpoint vs interior has
horizon-1 extinction `1/2` vs `1/3`, star hub vs leaf `1/4` vs `1/2`);
finite-budget topology identification (C4 vs C5 hit/extinction laws are exactly
equal through h=6 and differ at h=7; P4 vs P5 hit/extinction remain equal
through h=7 while in-goal-at differs at h=7).

**Counterexamples to single-topology claims.**
1. "Cycle-core budget is a local-rule invariant" — K4 5 vs C4 7 vs tree ∞.
2. "Transient repair implies quenched resistance" — C4 repair 1 vs quenched
   cycle-core unreachable; K4 3/5; star hub ∞ vs leaf 2.
3. "Adding potential pairs always improves persistence" — star hub (3 pairs)
   has higher closed-collective hit than K4 (6 pairs) at h=6/9, yet higher
   extinction at h=6; hit and survival rank differently.
4. "A single seed represents all seeds" — path endpoint vs interior and star
   hub vs leaf exact differences above.
5. "Full-graph/annealed budget describes quenched disorder" — K4 cycle full 5
   vs 25/64 quenched success (19/64 at 5, 39/64 fail); C4 full 7 vs 1/16.
6. "Finite-budget laws identify graph size" — C4/C5 and P4/P5 exact coincidences
   above.

All claims are scoped to these finite worlds, `L=2`, uniform enabled-event
selection and listed budgets; no infinite-volume, asymptotic-threshold,
physical-topology, quantum or gravity claim is made.

## Verification

`python3 run_all.py` runs `build_study.py`, `verify_study.py` and pytest.
`verify_study.py` passes 13/13 checks: no floats in `results.json`; independent
declarative rule implementation matches the frozen Round-2 extinction model on
all states/actions for C4 and P4; independent recomputation of the n=4
formation table, selected finite-horizon laws and the full 64-realization K4
quenched census; aggregate probability/mean checks; independent witness
replays; quenched-damage summary and finite-horizon repair-probability checks.
`test_disorder.py` passes 9 tests. `results.json` sha256 is recorded in
`verification.json`.

## Report (≤200 words)

Exact finite-budget analysis separates robust from fragile self-maintenance
across K4, C4/C5, P4/P5, star and 2K2.
Closed-collective formation is topology-invariant at budget 2 (saturated 3)
whenever the seed has an incident pair; all finite worlds retain the all-zero
absorbing state and a.s. extinction. Cycle-core formation is fragile: K4 needs 5
events (saturated 8), C4 7 (11), C5 9; trees and 2K2 never reach it. Quenched p=1/2 pair-retention: from seed 0, K4 closed collective
succeeds in 56/64 realizations (budget 2), but cycle core only in 25/64
(budget 5:19, 7:3, 9:3, unreachable 39; conditional mean 143/25); C4 cycle core
succeeds in 1/16 despite full-graph budget 7. Transient decay of one
saturated-cycle edge repairs in 1 event on K4 and C4, yet permanent removal of
that edge makes C4 cycle core unreachable at any budget while K4 recovers in 3
events (saturated 5). Star hub removal destroys closed-collective reachability;
leaf removal recovers in 2. Rankings also depend on seed and observable:
star-hub seed has higher closed-collective hit than K4 at h=6/h=9 and higher
extinction at h=6; C4/C5 hit laws coincide through h=6 but separate at h=7.
Scope: declared finite worlds/budgets only; no asymptotic or physical claim.
