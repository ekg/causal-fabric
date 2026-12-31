# Lane A artifact — persistence, repair, periodic/functional/accumulation

Files: `experiments/necessary_fabric/stage1/lane_a.py`, `core.py`, `data/raw.json`.

Operational definitions (exact finite event/protocol semantics, no global clock):
- `closed_internal`: every state reachable by declared internal actions satisfies the organization predicate.
- `recoverable_from_each_single_damage`: for every organization state and applicable damage event, a repair word within exact budget returns to the organization predicate.
- `generative`: reachable state has strictly larger active-role set than initially AND every applicable damage from that expanded state has a repair word returning to a state containing the expanded role set.
- `periodic_persistence_profile`: finds a reachable organization-state cycle under internal actions; nontrivial means length > 1.
- `functional_replacement_profile`: finds a changed state satisfying the organization predicate with the same declared role readout after replacement actions.
- `accumulation_profile`: finds the longest internal-action chain with strictly expanding active-role sets.

Exact profiles:
- dying: closed true, recoverable false, generative false, 1 internal-reachable state.
- static: closed true, recoverable true (vacuous damage), generative false, 1 state.
- noisy_non_generative: closed true, recoverable true, generative false, 2 states.
- repair: closed true, recoverable true (max repair cost 1), generative false, 1 state.
- reproductive_repair: closed true, recoverable true, generative true, 3 states.

Richer profiles:
- periodic oscillator: marker site 1 held while site 0 toggles; cycle length 2, cycle states `[0,1]`,`[1,1]`, actions `["toggle0","toggle0"]`, path `["toggle0"]`, nontrivial true.
- functional replacement: witness word `["set1"]` reaches state `[1,1]`; organization predicate and role readout `"1"` preserved in changed encoding.
- accumulation: chain states `[[1,0,0],[1,1,0],[1,1,1]]`, actions `["reproduce1","reproduce2"]`, roles `[[0],[0,1],[0,1,2]]`, max growth events 2, new role count 2.

Round 14/15 lineage is restated without primitive cellular/global time. Negative controls prevent a single activity/state-count scalar from being treated as generativity.
