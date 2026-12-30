# Lane A artifact — persistence, repair, closure, generativity

Files: `experiments/necessary_fabric/stage1/lane_a.py`, `core.py`, `data/raw.json`.

Operational definitions (exact finite event/protocol semantics, no global clock):
- `closed_internal`: every state reachable by declared internal actions satisfies the organization predicate.
- `recoverable_from_each_single_damage`: for every reachable organization state and applicable declared damage event, a repair action word within exact rational budget returns to the organization predicate.
- `generative`: some reachable state has a strictly larger active-site role set than initially, and every applicable single damage from that state has a repair word returning to a state containing the expanded role set.

Exact profiles (verified independently):
- dying: closed true, recoverable false, generative false, 1 internal-reachable state.
- static: closed true, recoverable true (vacuous damage set), generative false, 1 state.
- noisy non-generative: closed true, recoverable true, generative false, 2 states (noise toggles an unmarked site; active role set unchanged).
- repair: closed true, recoverable true (max repair cost 1), generative false, 1 internal-reachable organization state.
- reproductive/repair: closed true, recoverable true, generative true (stored first expanded witness roles [0,1] with new role [1], repairable; 3 internal-reachable states).

Lineage: Round 14 organizational closure/perturbation repair/recruitment and Round 15 endogenous restoration, restated without primitive cellular time. Negative controls prevent a single activity/state-count scalar from being treated as generativity.
