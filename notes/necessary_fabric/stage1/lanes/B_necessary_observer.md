# Lane B artifact — necessary organization, resource lower bounds, observer access

Files: `experiments/necessary_fabric/stage1/lane_b.py`, `NecessaryFabricStage1.lean`, `core.py`, `data/raw.json`.

## Conditional retention theorem

**B_RETENTION_INJECTION.** In a finite deterministic local-event world, if a single common repair action word restores every state in a declared subset `S` after deterministic damage `d`, then `d` preserves behavioral distinctions on `S`. Lean: `recovery_preserves_distinct_damaged_states` (behavioral), `state_repair_preserves_distinct_damaged_states` (exact-state condition matching Python witness search), and `repair_restores_empty_continuation`; all no axioms. Positive witness `scramble1`/`clear1`; collapse boundary `erase0` (no common repair word <=3); 64-combination enumeration 4 universal restore pairs, 0 collapsed. Hidden-label repair (`[]` vs `["set0"]`) evades common-policy necessity (F3).

## Generative resource lower bound and cost-model comparison

**B_GENERATIVE_RESOURCE_LOWER_BOUND.** In any finite one-site-write local-event world, reaching a state with `k` newly active roles requires at least `k` events; under any additive cost model with minimum event cost `cmin`, cost >= `k*cmin`; each newly active site i requires an event writing i, giving per-site minimum-write-cost sum lower bound. Lean: `generative_event_lower_bound` and `generative_cost_lower_bound` (standard Mathlib axioms `propext, Classical.choice, Quot.sound`).

Exact witnesses (`resource_lower_bound_study`):
- uniform accumulation: count lower bound 2, exact min length 2, cost `"2"`, tight;
- weighted site1 cost2/site2 cost3: count bound 2, weighted bound `"5"`, exact min cost `"5"`, tight;
- redundant storage (init `[1,1,0]`): count bound 1 = exact 1 event, weighted `"3"`, tight;
- chain shortcut comparison: no shortcut (3 events, cost `"3"`), shortcut cost2 (1 event, cost `"2"`), shortcut cost4 (1 event, weighted optimum cost `"3"` via base chain word);
- nonlocal multi-write broadcast boundary: 1 event activates 2 new sites vs local lower bound 2, violates by 1.

## Observer/access tradeoff

Direct and hidden-relay worlds are exactly bisimilar on read sites `{0,2}`, actions `pulse,reset1,toggle` (product relation size 6); pulse realization costs 1 vs 2 local events; minimum enabled one-step action costs both `"1"`; hidden site h after pulse 0 vs 1. Causal distance is not identified by this behavioral interface; reading h or measuring realization cost distinguishes them.
