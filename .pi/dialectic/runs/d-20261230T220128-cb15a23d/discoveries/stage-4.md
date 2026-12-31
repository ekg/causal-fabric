# Stage 4 discoveries — Necessary Fabric

## Findings

- Exact finite-horizon rational POMDP belief-DP (`stochastic_pomdp.py`) over
  states `(orig_role0,current_role1,sensor)` with sensor-only observation and
  goal `current_role1==orig_role0`: deterministic probe optimal success over
  H0..4 is `1/2,1/2,1,1,1`; noisy flip p=1/4 is `1/2,1/2,3/4,3/4,27/32`;
  p=1/2 remains `1/2`. Pre-damage observation memory p=1/4 gives H2/3/4=`1`
  vs no-memory `3/4,3/4,27/32`.
- Infinite-site uniformity (`infinite_site_uniformity.py`): line repair needs
  exactly `n-1` local events for n=2..12; for every finite budget B, choosing
  n=B+2 requires B+1>B, so per-n recoverability does not imply a single finite
  uniform repair budget over unbounded site families.
- Bounded-eccentricity shortcut response law (`fabric_response_law.py`): for
  any finite simple directed graph and source with finite source eccentricity
  <=2, adding one directed shortcut reduces the source distance sum by at most
  1 (only the target can drop 2->1). Exhaustive all directed graphs n=2,3,4:
  8292 eccentricity<=2 source cases, 24772 source-target checks, 0 violations,
  max delta1. Eccentricity>2 counterexamples: ring6 shortcut0->3 delta6, ring8
  shortcut0->4 delta12, path6 shortcut0->5 delta4.
- Lean `NecessaryFabricStage4.lean` formalizes bounded-counter
  `bounded_counter_no_uniform_finite_depth` and
  `bounded_counter_separating_word` (compile rc0; standard Mathlib axioms only;
  no forbidden tokens).
- All six Stage-3 carried tensions/open questions explicitly disposed in
  `notes/necessary_fabric/stage1/stage2/stage3/stage4/dispositions.md`.

## Surprises

- For noisy p=1/4 probing, H3 value (3/4) does not exceed H2 (3/4), but H4 rises
  to 27/32: optimal finite-horizon policy value is horizon-sensitive and extra
  actions can be observation gathering before commitment.
- Pre-damage observation memory dominates finite post-damage probing under
  p=1/4 (value1 vs below1 for H2–4).
- One directed shortcut always gives delta<=1 when source eccentricity<=2, yet
  ring8 eccentricity7 gives delta12; low-diameter saturation is a genuine
  structural regime explained by the cap-1 law rather than a small-n artifact.

## Open questions

- Infinite-horizon/continuous-observation adaptive stochastic controllers beyond
  exact finite-horizon rational belief-DP remain open.
- General infinite-site/unbounded organization and resource theory requires
  explicit uniformity/finiteness assumptions; line repair budget grows without
  a uniform finite bound.
- General universal shared-fabric response laws beyond source eccentricity<=2
  remain open; all physical/quantum/gravity/agency/selection lifts remain
  unclaimed.
- Stage-4 findings redirect Stage 5 toward explicit assumption/condition
  classification and cross-model transfer rather than local certificate counts.
