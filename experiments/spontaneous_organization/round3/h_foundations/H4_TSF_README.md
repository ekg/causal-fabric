# H4 — Transformation Semigroup Foundation (TSF) exact artifacts

Additive Round-3 Program H artifacts for the fourth independent foundation in
`notes/spontaneous_organization/round3/H4_fourth_foundation.md`.  The
formulation is a finite partial-transformation / automata-algebra foundation,
distinct from Round-2 H1 (operational context sheaf), Round-2 H2
(current-supported maintenance), and Round-3 H3 (reservoir-closure rewriting,
Petri-net multiset rewriting).  Nothing in this directory changes or imports
H1/H2/H3; the shared semigroup/automata definitions are cited to the public
literature in the note and no novelty claim is made.

## Files (H4-specific)

- `tsf_core.py` — exact finite partial-transformation core: postfix
  composition, word-induced monoid, rank/domain/kernel/image, intrinsic
  Green's R/L/J/H/D relations from principal ideals, idempotents, maximal
  subgroups, element periods, collapse/trap/role-chain analyses, repair
  grades (uniform / observation-feedback / per-state), observation
  bisimulation, minimal DFA and syntactic monoid.
- `tsf_worlds.py` — 14 exact worlds (calibration controls, T_3, three local
  event scaffold worlds, observer/realization worlds).
- `run_tsf.py` — deterministic generator of `data/tsf_exact_results.json`
  (assertion guards on headline values).
- `verify_tsf.py` — independent brute-force verifier reading only the JSON
  and re-declaring the worlds; it saturates monoids by pairwise composition
  (not generator-BFS), computes Green's partitions from explicit principal
  ideals, and rechecks every reported count, collapse, repair grade, trap,
  role chain, trace, minimal DFA and 2x2 class (648 checks; stdlib only).
- `tests/test_tsf.py` — 13 pytest regressions.
- `data/tsf_exact_results.json` — committed exact results.

(H3/RCR files `rcr_core.py`, `run_rcr.py`, `verify_rcr.py`,
`H3_RCR_README.md`, `tests/test_rcr.py`, `data/rcr_exact_results.json` are
separate artifacts left as authored by the H3 program.)

## Commands

```bash
cd experiments/spontaneous_organization/round3/h_foundations
PYTHONDONTWRITEBYTECODE=1 python3 run_tsf.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_tsf.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_tsf.py
```

## Headline exact results

- T_3 (27 elements): 3 constants (rank 1), 18 rank-2 maps, 6 permutations;
  R/L/J = 5/7/3 classes; 10 idempotents; maximal subgroup orders
  `{1:3, 2:6, 6:1}`; R iff same kernel, L iff same image, J iff same rank
  (Pin 1986 Prop. 2.1); synchronizing yet non-aperiodic.
- `org3`: 3 sites, 5 one-site-write partial events, `|M| = 47`; every element
  partial injective; aperiodic (all elements period 1); J/R/L/H = 15/33/19/47.
  Cumulative role chain `100 -> 110 -> 111` (length 2).  Trap `Z = {b0=0}`
  closed and reached by `erase0`, irreversible (no seed 0 recovery), even
  though no word merges states.  All 32 rank-1 elements have singleton domain;
  the growth word `grow1grow2` is rank 1.
- `org3_safe` (no `erase0`): `|M| = 25`; seed-active states forward closed;
  reachable set from `100` is exactly `{100,101,110,111}`.
- `org4`: 4 sites, `|M| = 189`; role chain `1000 -> 1100 -> 1110 -> 1111`
  (length 3); old events restrict correctly under `s -> 2s`.
- Repair ladder (`V={110,111}`, damage `{decay1,decay2}`): outcomes
  `{100,101,110}`; each individually repairable; no uniform repair word;
  observation of site 0 only fails; observation of `(b0,b1)` succeeds
  (`grow1` on `{100,101}`, identity on `{110}`); full state succeeds.
  Single damage `decay1` has uniform repair `grow1`.
- Observer/realization: `obs_direct` and `obs_hidden` have identical observed
  traces (length <= 6 exact), identical minimal DFA and syntactic monoid
  (size 2, aperiodic), but realized monoids of sizes 2 vs 3 and observable
  accept distances 1 vs 2.  `hide_c2` has a 2-element aperiodic syntactic
  monoid while its realized monoid has two C2 maximal subgroups.
- Presentation dependence: `c3` and `c3_red` have the same C3
  transformation set and Green structure; `d(0,2) = 2` vs `1`.

## Scope

Finite partial-transformation worlds only; supplied event alphabets and
declared role/damage/observation data; no global clock, metric, lattice,
dimension, graph topology, probability/rates, physical, quantum, gravitational
or agency claim.  Verification shares the operational definitions with the
generator; it checks implementation, not modeling-choice correctness.
