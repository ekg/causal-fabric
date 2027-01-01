# C6 — Out-of-sample evaluation of Round 2 discovery hypotheses (Round 3, Program C)

*Design fixed before any C6 result was computed. Single-worker out-of-sample
evaluation relative to Round 2; not an independent-team replication and not a
new preregistration of Round 2. Exact finite rational arithmetic only.*

## 1. Scope and orientation

Governing question: `DIRECTION.md` (what sustained generative organization
requires of a causal fabric) and Round-3 orientation (complete unfinished
discovery lanes; reopen independent approaches). Round 2 Program C left an
explicit open item: C4 was finite `n <= 6`, supplied topology, single-agent
procedural blinding; C1's H360 and C2's symmetric-rule nulls were finite and
mostly `n <= 6/8`; C4's primary H1 failed and H4/H5 showed ambiguity and
definition sensitivity. C6 evaluates whether Round-2 discovery hypotheses
(targets, null behaviour, ambiguity, measurement sensitivity) survive on
larger `n`, new held-out rule families, new topologies and alternative
measurement definitions.

No physical, quantum, gravitational, curvature, dimension, agency or
evolutionary-selection claim is made. Supplied topologies are graph data, not
physical geometry. Every world is finite and every reported count is exact.

## 2. Declared finite world class

World `U = (n, E, K, x0)`:
- `n` binary sites; `x0 in {0,1}^n`.
- `E` a connected simple undirected graph on the `n` sites; actions are edges,
  chosen uniformly. One event applies a swap-equivariant pair kernel `K` to
  the two site values on the chosen edge. No site index, degree, root, role,
  prescribed shape or target enters `K`.
- A state transition graph has an edge `x -> y` iff some action has positive
  probability of moving `x` to `y`. Terminal SCCs are the sink strongly
  connected components reachable from `x0`.
- Initial conditions: primary uniform extremes `all0` and `all1`; sensitivity
  additionally all `n` one-active placements (the orbit used by C4).

Topologies (new size `n=7`, plus `n=8` scale check):
- `n=7` reference/C4 families: `cycle7`, `complete7`, `path7`, `star7`
  (path/star were C4 held-out topologies at `n=4..6`).
- `n=7` NEW held-out topologies: `circulant7_2` (`C7^2`, degree 4, 14 edges),
  `K2_5` (complete bipartite, 10 edges), `wheel7` (12 edges),
  `binary_tree7` (perfect binary tree depth 2, 6 edges).
- `n=8` scale check: `cycle8`, `complete8`, `circulant8_2`, `path8`, `star8`.

Rule classes:
- `H360`: exact enumeration of all 360 swap-equivariant binary pair kernels
  with positive outcome weights in `{0,1/2,1}` (C1 class; contains G36).
- `G36`: exact 36-rule subset (deterministic equal/mixed actions; C3 class).
- `R2_NAMED`: exact C4 training (9) and held-out (6) named kernels, reimplemented
  from C4 `world.py` formulas, including `random_structural_a/b` generated
  with the same declared seed `20270101`.
- `NEW_Q`: eight new held-out kernels with rational weights `1/4,3/4,1/2,1/16`
  outside Round 2 and outside H360/G36:
  `q_voter_stay, q_split_stay, q_copy0_stay, q_copy1_stay, q_biased_contest,
  q_swap_stay, q_pair_flip, q_noisy_voter`. Explicit definitions are in
  `c6_core.py` and are listed with exact row tables in `data/c6_results.json`.
- Negative controls: `random_reset` (uniform 1/4 each pair outcome; outside
  H360) and `identity` (pair stays; in H360/G36).

Null ladder (exact, uniform over distinct kernels in each declared finite
class): `H360` (360), `G36` (36), C3 support-skeleton strata within G36/H360,
`PROFILE(K)` = all swap-equivariant kernels with the exact same per-row
positive probability-weight multisets as `K` (resource-matched in support,
description entries and row entropies; exact enumeration, e.g. 16 for
deterministic kernels, 24 for voter, 48 for biased_voter), and negative
controls. A named-rule comparison is labelled **resource-matched** only when a
null class matches the named rule's exact row weight multisets; support-only
comparisons are labelled as such. No p-value is claimed from a finite class;
exact rates, counts and upper-tail rank counts are reported.

## 3. Measurement definitions (all exact)

Primary carried-forward targets:
- C4 seven: `DYN` (any reachable terminal SCC size > 1 and all states mixed),
  `FROZEN` (size 1, mixed), `PN` (any terminal SCC all mixed), `CORE` (a
  terminal SCC with both an all-1 core site and an all-0 core-comp site),
  `ACTIVE` (some terminal state has active count >= 1), `GEN_INC` (some
  terminal state active count > initial active count), `GEN_UNIFORM`
  (initial state uniform and `PN`).
- C2 three: `C2_PERSISTENT` (terminal SCC with core_size > 0), `C2_GENERATIVE`
  (core_size > 0 and max_active > initial active), `C2_RECURRENT_ACTIVE`
  (same predicate as C4 `ACTIVE`), plus C2 four-way `organization_class`.

C6 alternative definitions (fixed here):
- `P_UNION_ACTIVE`: terminal union support nonempty.
- `P_CORE_GE2`: terminal core_size >= 2.
- `P_DYNAMIC_CORE`: terminal core_size > 0 and SCC size > 1.
- `P_CORE_OR_DYN`: core_size > 0 or DYN.
- `P_ALL_TERMINAL_MIXED`: every terminal SCC is all-mixed.
- `P_SOME_MIXED_STATE`: some terminal SCC has at least one mixed state.
- `P_MULTI_STATE_ACTIVE`: terminal SCC size > 1 with max_active >= 1.
- `STATIC_ALL_TERMINAL`: every terminal SCC is a singleton.
- `GEN_INC_GE2`: some terminal state active >= initial_active + 2.
- `GEN_UNION_GT_INIT`: terminal union_size > initial active count.
- `GEN_CORE_UNION_GT_INIT`: core_size > 0 and union_size > initial active.
- `GEN_NEW_SITE_CORE`: core_size > 0 and a terminal-union site is 0 initially.
- `GEN_UNIFORM_UNION`: initial uniform and union support nonempty.
- `GEN_UNIFORM_CORE`: initial uniform and C2 persistent.
- `GEN_UNIFORM_DYN`: initial uniform and C4 DYN.

## 4. Fixed evaluation questions and metrics

E1 scale extrapolation: exact target counts/rates for C4/C2 targets on n=7
(and n=8) across rule classes and topologies; compare with Round-2 committed
patterns (DYN minority, ACTIVE/GEN_INC broad, GEN_UNIFORM rare, C2 class
distribution; no claims of statistical significance).
E2 new held-out rules: target rates for NEW_Q; exact `PROFILE(K)`, H360, G36
and support-stratum rates; upper-tail rank counts for `max_core_size`,
`max_union_support`, `max_terminal_active`, `max_terminal_size` pooled over
n=7 conditions.
E3 new held-out topologies: per-topology rates; declared topology classes
`geometric_low_degree` (cycle, path, circulant2, binary_tree) vs
`low_diameter_or_branching` (complete, star, K2_5, wheel); no dimension claim.
E4 measurement sensitivity: exact pairwise disagreement matrix over all 25
targets across all n=7 primary worlds (all distinct declared kernels);
threshold sweeps (core size 1..n, extension >=1..3); horizon truncation
(truncated transition graph at L=1,2,3) flip counts; initial-condition
(all0 vs all1) flips; one-active placement counts.
E5 ambiguity and observation determinacy: exact partial public observation at
horizon L=1,2,3; canonical **unlabeled** key invariant under all site
permutations and action permutations; exact opposite-label collision groups
and compatible-set statistics on the declared held-out corpus (R2_NAMED held-
out 6 + NEW_Q 8 rules x 6 topologies `{cycle, complete, path, star,
circulant2, K2_5}` x `{all0, all1}` = 168 worlds, L=1,2; L=3 on a frozen
18-world subset). Also C4 16-feature descriptor collision groups on the
full n=7 named+G36 corpus. Exact lookup ceiling (best single prediction per
observation/feature group) for every target: an upper bound on any observer
using that public data. Compare with C4 H4 (L=1 opposite DYN groups, L=2 none).
E6 null comparison: exact H360/G36/PROFILE rates; matched vs support-only
labels; negative controls; check C4 H3 null pattern at n=7.
E7 initial-condition sensitivity: all0/all1 flips; one-active aggregate.

Statuses are descriptive only: `supported-out-of-sample` (pattern present),
`not-supported-out-of-sample`, `boundary`, `not-applicable`; no inferential
significance gate and no new discovery claim is manufactured from exact
enumeration. All numbers are retained including negative outcomes.

## 5. Scope limits and residual risks fixed before computation

- Finite `n=7,8`, binary states, supplied connected graphs, pair kernels only,
  uniform edge selection, no decay/damage/repair/accumulation/endogenous
  connectivity.
- `PROFILE(K)` matches row probability multisets, not global function
  complexity; H360/G36 are declared finite classes, not a sampling prior.
- Canonical ambiguity is exponential in n and restricted to the stated
  bounded corpus; feature-vector ambiguity is not canonical-table ambiguity.
- Single-worker implementation; independent verifier recomputes SCC targets,
  kernel invariants and selected ambiguity groups on a different code path.
- No physical, quantum, gravity, agency or selection lift.
