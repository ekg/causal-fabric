# D1 — Operational ablations on rootless self-maintaining worlds

*Round 2 Program D: n=4, L=2, S4-equivariant two-sort world (activity bits,
pair-lifetime registers), complete supplied pair opportunity, generated
connectivity starting empty, all-zero state plus symmetric external nucleation.
Constructive-only repair; no asymptotic, fair-schedule, physical, quantum or
gravity claim.*

Exact BFS over 11,664 states: 716 `closed_collective`, 466 same-support
self-maintaining, 508 any-goal self-maintaining. **Active necessity:** removing
a bridge pathway from saturated `tree4` leaves 0 constructive actions and no
closed goal (144/2,094 active-edge ablations); removing `path3`/`pair` bridges
kills same-support maintenance, but extension rescues in 3 events (30 cases).
Bridge lifetime 2→1 in saturated `tree4` leaves closed true but
destroys single-damage self-maintenance (144/1,134 decrements). All 1,808
single-node ablations restore the exact state in one event; whole-support
removal is unrecoverable. **Incidental correlation:** removing a `cycle4` edge
leaves closed and same-support self-maintenance intact (1,080/1,920 non-bridge
removals preserve it); cycle presence correlates with self-maintenance
(`P=432/528`, `phi=0.588` among closed), yet 34 self-maintaining states are
acyclic. **Predicate-encoded:** the same `cycle4` removal destroys `cycle_core`
(`None`) while closed maintenance survives; `cycle3` edge removal fails
fixed-size/exact/cycle-core-at-size-3 predicates but recovers `cycle_core` at
size 4 in 3 events. Named-edge/exact predicates fail by definition. Matched
controls (same n, active set, L, one-write cost): `path3` vs `cycle3`, `tree4`
vs `cycle4`, bridge vs cycle renewal. All 716 closed states become
self-maintaining if decay is allowed as repair. All 50 maintained vacancy
states extend in 2 events (3 self-maintaining); none of 348 single-site
ablations preserve maintenance while destroying extension.
