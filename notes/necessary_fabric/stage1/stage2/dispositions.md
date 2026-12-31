# Stage-2 dispositions for carried-forward tensions and open questions

Every tension/open question from the Stage-2 context is explicitly disposed:

## T1. Persistent shortcut ring delta 12 vs star <=1; low diameter saturates response
**Disposition: resolved within declared finite families + scoped.** Exact
parametric formulas verified against independent BFS for n<=10 and evaluated to
n=64: directed ring source-0 sum delta grows from 12 (n=8) to 992 (n=64)
(shortcut target floor(n/2); pair 0->target drops 32->1 at n=64), while star hub
source delta stays 0 and leaf1 delta stays exactly 1 with diameter 2. Low
diameter saturates causal-accessibility response rather than encoding geometric
order. Evidence: `fabric_scaling.py`, `raw.json` ring/star_scaling,
`verifier.py` independent bitmask BFS/formula. Not a physical-geometry claim.

## T2. External fixed signal observer cannot distinguish baseline/shortcut vs internal geometry 0->4 4->1
**Disposition: clarified/resolved by access ladder; restricted interface is a
declared control.** Full-interface signal observer including `short_forward`
separates baseline/shortcut with witness `["short_forward"]` (relation size 4 at
n=8); flag reading separates at empty word (relation size 1); only the restricted
signal interface excluding `short_forward` is bisimilar (relation size 24). This
holds for n=4,6,8 with min separating actions 0/1/none. Fixed supplied-topology
model vs internal organization-relative geometry remains a model-layer
distinction, not inherent unobservability. Evidence: `raw.json`
interface_ladder, verifier product BFS, Stage-1 Lane D.

## T3. Blind depth-2 tree 7/7 vs retention necessity failure under hidden label
**Disposition: resolved by condition-sensitive policy-class characterization.**
Exact product-BFS policy table: common-repair control all policy classes true;
noncollapsing damage pair has no common word but state-feedback/full-observation/
site0 policy true, coarse observation false; collapsing pair has all
deterministic policies false but hidden original-label policy true. Lean proves
state-feedback and observation-interface policy retention injectivity; hidden
labels bound the condition. Finite classification performance is not a
necessity theorem; C2 diverse-rule lab remains 10/10 exact under public
transitions only. Evidence: `policy_classes.py`, `NecessaryFabricStage2.lean`,
`raw.json`, Stage-1 C/C2 labs.

## T4. All three Stage-1 Lean declarations no axioms
**Disposition: resolved/clarified.** Stage-1 retention/behavioral-correspondence
declarations (`recovery_preserves_distinct_damaged_states`,
`state_repair_preserves_distinct_damaged_states`,
`repair_restores_empty_continuation`) have no axioms; Stage-1 resource lower
bounds (`generative_event_lower_bound`, `generative_cost_lower_bound`) use
standard Mathlib axioms `propext, Classical.choice, Quot.sound`. Stage-2 new
theorems `state_feedback_policy_retains_distinction` and
`observer_policy_retains_distinction` have no axioms. Verified by checker.

## O1. Does nontrivial structural necessity beyond conditional retention hold across ALL finite local-event worlds, or must useful necessity state interface/policy/observer conditions?
**Disposition: partially resolved theorem + boundary; general all-world
classification remains open.** Extended retention to any deterministic
state-feedback or observation-interface repair policy (Lean theorems). Boundary
counterexamples show hidden-label and nonlocal multi-write policies evade the
bounds, so unconditional all-world necessity without conditions is refuted;
conditional exact characterizations beyond these policy classes remain open.
Evidence: NB2-01/NB2-04, Lean axioms check, exact product BFS.

## O2. How handle asymptotic families, unbounded sites/state spaces, infinite histories without global clock/metric?
**Disposition: partial resolution/scoped; infinite-state theory open.** All-n
Lean resource bounds quantify over arbitrary finite n and state type Q with no
global clock. Parametric ring/star finite-state families have exact formulas
verified against BFS for n<=10 and evaluated to n=64. Genuinely infinite-state
or unbounded-history organization requires explicit finiteness/compactness
assumptions and is not claimed; persistent-state/observational properties over
finite-state worlds are determined by finite action words. Evidence: NB2-05,
`fabric_scaling.py` asymptotic_scope, `ASSUMPTIONS.md`.

## Scope note
No physical curvature/Lorentzian dimension/quantum/gravity/agency/selection
claim is made. Stage-2 deliverables are exact finite-state policy/scaling/access
results plus explicit open scopes.
