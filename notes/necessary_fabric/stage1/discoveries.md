# Stage 1 Discoveries — Necessary Fabric (reworked after auditor rejection)

Governing vision: `DIRECTION.md`; orientation: `orientation.md`.

## Findings

- **Operational formalization without primitive time:** exact finite
  asynchronous local-event semantics (`core.py`) with declared read sites,
  one-site writes, finite histories, exact rational costs, interface
  bisimulation, adaptive topology-register networks (`AdaptiveNetworkSpec`),
  periodic recurrence, functional replacement under a role readout, and
  strictly expanding accumulation profiles.
- **Lane A controls:** dying, static, noisy non-generative and repair controls
  are separated from the generative reproductive_repair control; exact profiles
  in `raw.json` (dying closed/non-recoverable; static/noisy non-generative;
  repair max cost 1; reproductive generative, 3 internal-reachable states).
  Periodic oscillator has cycle length 2; replacement witness `["set1"]`
  changes encoding while preserving role readout; accumulation chain
  `[0] -> [0,1] -> [0,1,2]` takes 2 growth events / 2 new roles.
- **Conditional retention and resource bound (Lane B):** Lean retention
  injection (`recovery_preserves_distinct_damaged_states`,
  `state_repair_preserves_distinct_damaged_states`, plus
  `repair_restores_empty_continuation`; no axioms), with positive witness,
  collapse boundary, and 64-combination check. New Lean resource lower bounds
  `generative_event_lower_bound` and `generative_cost_lower_bound` (standard
  Mathlib axioms only): `k` new active roles in a one-site-write local-event
  world require `>= k` events and cost `>= k*cmin` under any additive cost
  model with minimum event cost `cmin`. Exact witnesses: uniform 2 events/cost2
  tight; weighted site costs 2+3=5 tight; redundant storage 1 event/cost3;
  chain shortcut cost comparisons (cost2 preferred; cost4 weighted model keeps
  base cost3 despite 1-event shortcut); nonlocal broadcast boundary violates
  local bound by 1.
- **Observer equivalence (Lane B):** direct vs relay worlds are bisimilar on
  read sites `{0,2}` and actions `pulse,reset1,toggle` (relation size 6), while
  pulse costs 1 vs 2 local events and hidden site h differs after pulse.
- **Diverse-rule discovery lab (Lane C2):** 25 public training worlds across 5
  fabrics and 5 training rule families, 10 query worlds from held-out rule
  families `xor` and `majority` across geometric (`cycle5,path5,grid2x3`) and
  low-diameter (`star5,complete5`) fabrics. Separate stdlib-only
  `lab_observer_discovery.py` reads only public transition tables, commits
  before reveal, and discovers persistent organization, generativity, core size
  and max active support exactly 10/10 (0 mismatches). By rule: xor
  persistent/generative true 3/5, majority 1/5; by fabric class geometric 2/6,
  low-diameter 2/4. Old C1 lab remains 7/7.
- **Geometry response and adaptive network (Lane D):** ring source-0
  `[0,1,2,3,4,5,6,7] -> [0,1,2,3,1,2,3,4]` (sum 28->16 delta12, all-pairs
  224->194, pair 0->4 4->1); star hub 7->7 delta0, leaf1 13->12 delta1, pair
  1->2 2->1, diameter2. Full-interface signal observer separates baseline vs
  shortcut with witness `["short_forward"]` (relation size 4); reading flags
  separates at empty word; restricted interface excluding short_forward is
  bisimilar (relation size 24). Fixed supplied-topology model reports 0->4=4 vs
  internal organization-relative 1. Adaptive topology world changes 0->3
  distance 3->2->3 on registering link 0->2 and restores on removal.
- **Lane E/F:** all five lifts unclaimed with explicit extra axioms; six
  adversarial attacks preserved; F6 updated for full-interface separation and
  model/internal-layer distinction; no universe-resemblance selection.

## Surprises

- Low-diameter star hub source response delta is 0 while ring source response
  delta is 12; fast global communication saturates persistent-structure response
  instead of producing geometric distance structure.
- A full-interface signal observer is not blind to the persistent shortcut: a
  single `short_forward` action separates baseline/shortcut (relation size 4),
  even though restricted signal interface without that action is bisimilar
  (size 24). Geometry-layer conclusions depend on both model and intervention
  interface.
- Weighted cost models can reverse the uniform event-count preference for a
  persistent shortcut (cost2 preferred; cost4 rejected by weighted optimum
  despite one event), and nonlocal broadcast breaks the local accumulation bound
  immediately.
- Held-out rule families show distinct recurrent-organization behavior (xor
  persistent 3/5; majority 1/5) while exact SCC discovery remains 10/10, showing
  the discovery algorithm does not rely on rule-family labels.

## Open questions

- General/asymptotic organization theory beyond finite n<=6 worlds; how do
  resource lower bounds behave without one-site locality or with stochastic/
  probabilistic events?
- Which repair/necessity results survive adaptive/observer-dependent policies
  and hidden label channels, beyond conditional common-policy retention?
- Broader cost-model and intervention-interface comparisons; can shared-fabric
  response laws be established beyond finite ring/star adaptive controls?
- What explicit additional axioms would support Lorentzian, quantum or
  gravity interfaces, and can any be derived from sustained organization rather
  than assumed? All physical lifts remain unclaimed.
- Stage-1 findings favor redirecting Stage 2 toward condition classification
  for observer/policy-relative necessity and broader controlled fabric response,
  not adding more identical certificate/probe counts.
