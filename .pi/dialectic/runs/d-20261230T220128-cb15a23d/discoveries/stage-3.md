# Stage 3 discoveries — Necessary Fabric

## Findings

- Adaptive belief-state AND-OR synthesis (`adaptive_policy_synthesis.py`) exactly
  decides finite observation-history repair policies: active_probe world admits
  adaptive post-damage sensor-history policy while common open-loop word and
  one-step sensor policy fail; collapsing pair is recoverable with pre-damage
  observation memory (pre identity) but not by post-damage deterministic
  policies; coarse observation fails. Lean
  `NecessaryFabricStage3.lean` theorem
  `history_policy_collapsed_prefix_cannot_restore_distinguishable` has no axioms.
- Exact rational stochastic local-event semantics (`stochastic_local.py`):
  deterministic repair eventual1; retry repair steps 1/2,3/4,15/16 eventual1
  almost-sure; risky repair step 1/2 and eventual1/2 positive but not
  almost-sure; noisy decay failure steps 1/2,3/4,15/16, survival
  1/2,1/4,1/16, eventual failure1/active persistence0; stochastic growth
  prob target within1=0, optimal 2-step word prob1/4, pathwise lower bound2.
- Bounded counter boundary (`infinite_boundary.py`): for B=1..8, W_{B+1} and
  W_{B+2} have identical at_bound traces up to length B and minimal separating
  length B+1 (witness `inc` repeated B+1); no uniform finite observation depth
  identifies arbitrary unbounded counter bound without extra assumptions.
  Stage-1 all-n resource bounds apply to unbounded site values with finite
  site count; infinite-site theory remains open.
- Multi-family response and interface scaling (`fabric_families.py`): n=6
  responses ring6 delta6, path6 delta4, grid2x3 delta2, star6 hub0/leaf1
  delta1, complete6 delta0; restricted ring interface relation size exactly 3n
  for n=4..10 (12..30), full interface relation4 witness `["short_forward"]`,
  flag relation1 witness `[]`, min actions None/1/0.
- All six Stage-2 carried tensions/open questions are disposed in
  `notes/necessary_fabric/stage1/stage2/stage3/dispositions.md`.

## Surprises

- Pre-damage observation memory recovers a collapsed damaged state when it
  distinguished originals before damage, while every post-damage deterministic
  policy fails; observation history is a causal access resource.
- A sensor-only active probe makes adaptive history strictly stronger than both
  common open-loop repair words and one-step observation policies.
- Positive-probability recovery can be 1/2 while almost-sure recovery is 0
  (absorbing risky failure), and noisy persistence decays to eventual failure 1
  despite positive survival at every finite step.

## Open questions

- General infinite-site/infinite-state organization and resource theory
  requires explicit finiteness/compactness assumptions and remains open.
- Arbitrary adaptive stochastic/continuous-observation controllers beyond
  finite rational deterministic belief synthesis remain open.
- Universal shared-fabric response laws remain open; all physical/quantum/gravity
  lifts remain unclaimed; no physical geometry claim is made.
- Stage-3 findings redirect Stage 4 toward assumption/condition classification
  and cross-model transfer rather than more local certificate counts.
