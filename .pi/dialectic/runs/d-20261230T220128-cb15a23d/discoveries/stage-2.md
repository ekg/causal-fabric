# Stage 2 discoveries — Necessary Fabric

## Findings

- Policy-class characterization on exact finite local-event worlds (product-state
  BFS over all finite words, no length cap): common-repair control all policy
  classes possible; noncollapsing damage pair has no common open-loop word but
  deterministic state-feedback and full/site0 observation policies succeed,
  coarse observation fails and hidden-label policy succeeds; collapsing pair
  fails every deterministic damaged-state/observation policy, while hidden
  original-class label policy restores both (`[]` vs `["set0"]`).
- Lean `NecessaryFabricStage2.lean` proves
  `state_feedback_policy_retains_distinction` and
  `observer_policy_retains_distinction` (no axioms), extending Stage-1 retention
  injectivity to deterministic damaged-state/observation-dependent policies.
- Parametric scaling: directed ring shortcut formula and all-pairs formula match
  independent exact BFS for n<=10 and evaluate to n=64 (source-sum delta 12 at
  n=8, 992 at n=64; pair 0->target 32->1 at n=64); star hub source delta stays
  0, leaf1 delta stays 1, diameter 2. Low diameter saturates persistent-structure
  response rather than exposing geometric order.
- Observer-interface ladder n=4,6,8: restricted signal interface excluding
  `short_forward` is bisimilar (relation size 24 at n=8); full action interface
  is not equivalent with witness `["short_forward"]` (relation size 4); flag
  reading separates at empty word (relation size 1); minimum separating actions
  0/1/none. Restricted interface is a declared control, not inherent blindness.
- Asymptotic/all-n disposition: Stage-1 Lean resource bounds quantify all finite
  n/Q without global clock; parametric finite-family ring/star formulas exact to
  n=64; infinite-state/unbounded-history organization is explicitly scoped/open
  requiring extra assumptions.
- Every carried-forward tension/open question is disposed in
  `notes/necessary_fabric/stage1/stage2/dispositions.md`; Stage-1 frozen files
  remain byte-identical and Stage-1 checker remains PASS (Stage-1 manifest
  living-doc hashes refreshed only).

## Surprises

- Noncollapsing damage can have no common open-loop repair word while a
  deterministic state-feedback policy succeeds; the relevant obstruction is
  damaged-state indistinguishability, not absence of a common word alone.
- Ring scaling response grows strongly with n while star leaf response is
  exactly 1 for all n; low diameter collapses the response contrast.
- One added action (`short_forward`) or one added read site (flag) reverses
  restricted-interface bisimulation: access ladder 0/1/none.

## Open questions

- General all-world/infinite-state organization and resource theory requires
  explicit finiteness/compactness assumptions and remains open.
- Stochastic/alternative local models and arbitrary adaptive repair policies
  beyond deterministic damaged-state/observation-dependent policies remain open.
- Shared-fabric universal response laws and all physical/quantum/gravity lifts
  remain unclaimed/open; no physical geometry claim is made.
- Stage-2 findings redirect Stage 3 toward explicit condition/assumption
  classifications and broader controlled world families rather than accumulating
  more local certificate counts.
