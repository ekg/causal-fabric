# Stage 1 Discoveries

Run `d-20261231T092855-86b69918`, stage 1 — Autonomous Organization Dialectic.
Notes: `notes/autonomous_organization/dialectic/stage1/`.

## Findings

- **Adaptive recovery per goal.** In the adaptive topology-register world at
  n=4, the selected optimal path endpoint `[1,1,1,1,1,0,0,1,0,1]` (active
  edges `{01,12,23}`) has sorted recovery profile
  `[1,1,1,3,3,3,unrecoverable]` (3 cost-1, 3 cost-3, 1 irrecoverable
  `disrupt_node_0`), not one-step. Exhaustive enumeration of all **16
  reachable seven-site goals** (4 nodes + 3 tree edges) gives **10 strictly
  worse, 6 equal, 0 better, 0 incomparable**; the worst profile
  `[1,2,2,3,3,3,unrecoverable]` occurs at active edges `{03,13,23}` (goal
  `[1,1,1,1,0,0,1,0,1,1]`). Sorted-profile histogram:
  `[1,1,1,3,3,3,unrecoverable]:6`,
  `[1,1,2,3,3,3,unrecoverable]:9`,
  `[1,2,2,3,3,3,unrecoverable]:1`; 112 damage cases
  `{1:37,2:11,3:48,unrecoverable:16}` with no cost-0 cases. The **38-goal
  reachable set is distinct**: the 16 tree goals plus 22 extra-edge goals
  (edge-count distribution `{3:16,4:15,5:6,6:1}`), which account for 184 cases
  `{0:84,1:59,2:7,3:12,unrecoverable:22}` and all 84 cost-0 cases; the full
  **296-case histogram** is `{0:84,1:96,2:18,3:60,unrecoverable:38}`, all 38
  unrecoverable are `disrupt_node_0`, max recoverable cost 3,
  `all_recover_in_1=false`. Reverse BFS covers all 296 cases and exhaustive
  forward BFS confirms all 296 (258 recoverable + 38 unrecoverable) with 0
  discrepancies. Exhaustive per-goal profiles can be strictly worse than the
  selected witness.
- **Endpoint counts vs repair actions.** `all_optimal_goal_endpoints_recovery(4)`
  gives **6 distinct optimal endpoints from 142 optimal words** (word counts
  1,6,15,15,15,90). All six share the **3/3/1 count profile**
  (`profile_deviations=0`) but have **6 distinct repair-action mappings**;
  active edge sets are `{01,12,23}`, `{01,12,13}`, `{01,03,12}`,
  `{01,02,23}`, `{01,02,13}`, `{01,02,03}`. For `{01,02,03}`,
  `disrupt_node_2` repairs via `activate_02` while `activate_12` is disabled;
  selected `{01,12,23}` uses `activate_12`. Do not generalize selected-witness
  repair actions.
- **Scheduling boundary.** Exact path6 length-6 enumeration: **160 enabled
  disruption-free words**, **all 160 terminal without disruption**, **125
  goal-failing**, **35 goal-reaching**, **32 endpoints x 5 words**, **7 goal
  endpoints**, and only **5 all-scaffold dead ends** as a subset. Structure
  histogram: `scaffold=6,role=0:5`; `scaffold=5,role=1:25`;
  `scaffold=4,role=2:50`; `scaffold=3,role=3:50`; `scaffold=2,role=4:25`;
  `scaffold=1,role=5:5`. Length-5 preserved: path6 **80 total / 10 goal / 70
  fail**, cycle6 26/256, star6 0/1920, grid2x3 172/1040.
  `existential_local_formation=true`,
  `schedule_independent_organization=false`,
  `schedule_independence_claim_refuted=true`; the all-scaffold witness
  `nucleate_1,grow_0,grow_2,grow_3,grow_4,grow_5` -> `[2,2,2,2,2,2]` remains
  valid.
- **Prior boundaries in brief.** Admissible condensation Lean rules and
  witnesses (`CondRuleTag`, `k+1<=length`, path6 witness); site-indexed
  adaptive spanning theorem (`2*(n-1)<=length`, n=4 Bool witness) and
  one-site-write first-writer/accumulation bounds; site-local node-colour
  encoding (4 sites, alphabets 2/4/8/16, 22 actions, 22,528 state/action pairs,
  0 discrepancies, max 1 colour changed) refutes intrinsic separate-edge-
  register necessity; all-pairs potential interaction index is supplied while
  active links are emergent; condensation is a delayed projection of the
  generational core (983/1217/1296/1296 states, 28 profiles/27 nonempty each
  +1, goal 6 vs 5); equal-cost effects A one/B two/C one; star6 has
  role-adjacent catalysis without a 4-vertex simple path; grid2x3 reaches the
  goal without catalysis; raw-organize occurs in 141/189 schedules;
  generational scale law is `max(L,5)` with refutation counterexamples.
  Verification scope: reverse BFS all cases for A/B/C; forward BFS only
  selected examples for A/B and all 296 cases for C.
- **Prior art (context only; no novelty claim).** Hordijk, Hein and Steel
  (2010), *Entropy* 12(7):1733-1742, DOI `10.3390/e12071733`, Section 2
  RA/F/RAF definitions (necessary not sufficient for life); Gravner and
  Griffeath (1998), *Adv. Appl. Math.* 21(2):241-304, DOI
  `10.1006/aama.1998.0599`, Section 2 eq. (2.1) Threshold Growth and Theorem 1
  (PDF p. 6) Shape Theorem; primary sources read directly; no direct prior art
  matching this finite construction.

## Surprises

- Exhaustive adaptive per-goal recovery can be strictly worse than the selected
  witness (10/16 seven-site goals; worst `{03,13,23}`), while the 38-goal set
  adds 22 extra-edge goals and all 84 cost-0 cases.
- Identical 3/3/1 recovery counts across all 6 optimal endpoints do not imply
  identical repair actions: there are 6 distinct mappings, and `{01,02,03}`
  node-2 repair is `activate_02` rather than `activate_12`.
- Only 5 of the 160 terminal six-event path6 words end entirely in scaffolds;
  125 fail the goal and 35 reach it.
- Existential local formation does not give schedule-independent organization:
  only 10/80 path6 length-5 schedules reach the goal.
- Separate edge-register sites are not intrinsically necessary: the
  node-colour encoding is exhaustive-equivalent (22,528 pairs, 0
  discrepancies).
- Concrete admissible rules, site-indexed predicates and positive witnesses
  were required for the Lean theorems to avoid vacuous premises.

## Open questions

- Quantify schedule dependence: fractions/conditions of legal schedules that
  reach organized goals, dead-end avoidance, and schedule-robust organization.
- Characterize per-goal and per-endpoint recovery heterogeneity: what
  conditions force uniform counts or repair actions across endpoints and
  goals?
- Which structural necessities survive arbitrary local rule classes beyond
  the five Lean theorems?
- How do stochastic, continuous, infinite-state and asymptotic versions behave
  without importing a global clock, metric or compactness?
- General representation-invariance, universal repair-law, observer-relative
  discovery, shared-fabric response and physical/quantum/gravity lift
  statements remain open; lifts require explicit extra axioms and are
  unclaimed.
