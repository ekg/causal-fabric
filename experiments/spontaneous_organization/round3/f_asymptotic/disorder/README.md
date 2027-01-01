# Round 3 F7 — Topology and quenched-disorder robustness

Exact small finite-budget study of the symmetric local-event self-maintenance
world (Round 1 Lane C / Round 2 A1–A2) under topology variation and quenched
disorder/damage.

## Model and measures

State: node activity bits `a_i in {0,1}` and edge-lifetime registers
`ell_p in {0,...,L}` on a supplied potential pair set `P`. Events are one-site
writes: `decay_node`, `decay_edge`, `grow` (XOR boundary -> lifetime 1),
`conduct` (active source + positive pathway -> active target), `renew` (both
endpoints active and `0<ell<L` -> L). Budget is the number of applied events.
Finite-horizon probabilities use exact `Fraction` dynamic programming under
uniform enabled-event selection; the all-zero state is absorbing.

Organization predicates are separated: `collective`, `closed_collective`,
`cycle_core`, and their `saturated_*` versions (every positive edge register
equals L). Quenched topology disorder fixes each pair independently retained
with probability `1/2`; quenched edge/node damage permanently removes the listed
pairs/nodes and restricts the state; transient damage applies one local decay.

## Files

- `disorder_core.py`: exact model, predicates, BFS minimum-event search,
  finite-horizon DP, quenched subgraph census and edge-loss census.
- `build_study.py`: runs the four studies and writes `results.json`.
- `verify_study.py`: independent declarative rule implementation, cross-check
  against frozen Round-2 `extinction_model.py`, independent K4 census and
  finite-horizon recomputation, witness replays and arithmetic checks; writes
  `verification.json`.
- `test_disorder.py`: 9 pytest checks.
- `run_all.py`: build + verify + pytest.

## Key exact results (n=4, L=2 unless stated)

- Closed-collective formation is budget 2 (saturated 3) on K4, C4, P4, star S4
  and 2K2; cycle-core formation is K4 5 (saturated 8), C4 7 (11), C5 9, and
  unreachable on trees/2K2.
- K4 quenched pair-retention p=1/2: closed collective reachable in 56/64
  realizations (all budget 2); cycle core in 25/64 with budget histogram
  `{5:19, 7:3, 9:3, unreachable:39}` (conditional mean `143/25`). C4 cycle core
  reaches only 1/16 (budget 7), despite full-graph budget 7.
- Transient decay of one saturated-cycle edge is repaired in 1 event on both K4
  and C4; permanent removal of the same edge leaves C4 cycle-core unreachable
  at any budget, while K4 recovers cycle-core in 3 events (saturated 5). Under
  uniform enabled events, K4 transient saturated repair hits by h=1 with
  probability 1/10, whereas quenched K4 cycle-core hits by h=3 with 1/180
  (saturated by h=5: 1/8100); C4 transient saturated repair is 1/9 at h=1 and
  quenched C4 cycle-core hit probability is 0 through h=3.
- Star hub removal makes closed collective unreachable; leaf removal recovers
  it in 2 events. K4 node removal recovers cycle core in 3/5 events; C4 node
  removal keeps closed collective (budget 0) but loses cycle core.
- Finite-budget laws depend on seed, topology and observable: star-hub seed has
  higher closed-collective hit than K4 at h=6/h=9 yet higher extinction at h=6;
  C4/C5 hit laws coincide through h=6 and differ at h=7 (P4/P5 hit/extinction
  coincide through h=7, in-goal-at differs at h=7).

No asymptotic threshold, infinite-volume persistence, physical topology or
quantum/gravity lift claim is made.
