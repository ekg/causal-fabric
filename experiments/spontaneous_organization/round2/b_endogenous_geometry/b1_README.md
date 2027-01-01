# Round 2 Program B1 — Fixed vs adaptively maintained connectivity at matched cost

Exact finite local-event comparison of fixed and adaptively maintained
connectivity under matched memory, formation, maintenance and communication
budgets, with no privileged site.  Governed by `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`, and the
Round-2 orientation/operator directive in
`notes/spontaneous_organization/round2/`.

No global clock, foliation, lattice, metric, dimension, embedding or
physical/quantum/gravity claim is used.  All state spaces are finite (n=4 sites,
6 binary link registers), every local event writes exactly one site or link
register, costs are positive integers, and all exact quantities are integer or
`Fraction` computations.

## Files

- `b1_core.py` — local-event semantics (nucleate, form, propagate, damage,
  break-link), organization predicates, automorphism/vertex-transitivity
  checks, exact forward Dijkstra, damage bursts as words of one-site-write
  events, round-cost accounting.
- `b1_worlds.py` — adaptive world `A`, rootless fixed `F_C4`, `F_K4_strict`,
  `F_2K2`, non-rootless controls `F_star0`, `F_path0`, event-system control
  `F_K4_common`, cap-3 variants, cost vectors and rate scenarios.
- `b1_study.py` — computes accessibility, repair/viability profiles,
  maintenance/communication round-cost tradeoffs, rootless fixed enumeration,
  S4/automorphism equivariance, exact orbit-quotient lifetime values and
  counterexamples; writes `b1_results.json`.
- `b1_verify.py` — independent reimplementation (no import of `b1_core`,
  `b1_worlds`, or `b1_study`) using reverse cost-to-go shortest paths,
  independent topology/automorphism enumeration, equivariance checks, orbit
  quotient and exact rational linear solves; writes `b1_verification.json`.
- `test_b1.py` — 12 pytest contract tests.
- `b1_results.json` — exact machine-readable results.
- `b1_verification.json` — independent verification summary.
- `b1_sources.md` — primary-source literature ledger and qualifications.
- Note with orientation/findings:
  `notes/spontaneous_organization/round2/B1_fixed_vs_adaptive_connectivity.md`.

## Key exact facts (see results/note for details)

- **Matched budgets.** Every world has 6 link registers; initial state is all
  vacant/all links off; identical cost vector `(c_n,c_f,c_c,c_d,c_b)`; identical
  event alphabet; one-site-write damage/break events (single-site-loss burst is
  a word, not a multi-write event).
- **Rootlessness and allowed-vs-active links.** Adaptive rules are
  S4-equivariant and initial state is S4-invariant. Fixed allowed-link
  topologies are rootless iff vertex-transitive: C4 and K4 and 2K2 are rootless;
  star and path are explicitly non-rootless controls. Exhaustive 64-subset
  enumeration: exactly four labeled rootless fixed allowed sets can reach
  `O_common` (three labeled C4 + K4), minimum **allowed** 4 links; no rootless
  fixed allowed set with ≤3 **allowed** pairs reaches `O_common`. Allowed links
  are not active links: under active-link cap 3, rootless fixed
  `F_K4_common_cap3` (all 6 pairs allowed, ≤3 active) reaches `O_common` at cost
  16, identically to `A_cap3`; only `F_C4_cap3`/`F_K4_strict_cap3` and cap≤2
  fail among rootless fixed, and non-rootless `F_star0_cap3` also reaches 16.
- **Accessibility from empty.** `cost = k_O*c_f + min_r(r*c_n+(4-r)*c_c)`;
  for high-nucleation costs `(10,1,1,5,1)`: A=16, A_cap3=16,
  F_K4_common_cap3=16, F_C4=17, F_K4_strict=19, F_star0=16, F_star0_cap3=16;
  F_path0/F_2K2 unreachable (`O_common` impossible); `F_C4_cap3` and
  `F_K4_strict_cap3` unreachable.
- **Repair.** Adaptive diagonal formation repairs a site-loss burst from the
  same all-active ring state in 2 events (`form` diagonal + `prop`) versus 3 for
  fixed C4. Minimal star: average site repair 5/2 and worst 4; fixed ring
  average/worst 3. Dense K4-minus-one tolerates 5/5 single-link breaks at cost 0
  and has worst site repair 2, but costs more formation; strict fixed-intact K4
  has worst site repair 4 and tolerates 0/6 breaks versus 2 and 6/6 for the
  functional `O_common` predicate on the same full state.
- **Round-cost identity and crossover.** Every connected diameter<=2 topology on
  4 vertices has `|E| + S(G) = 12` (26/64 subsets; counts E=3:4, E=4:15,
  E=5:6, E=6:1).  Round cost `|E|*c_m + S*c_c = 12*c_c + |E|(c_m-c_c)`; star is
  optimal when `c_m>c_c`, complete K4 when `c_m<c_c`, all `O_common` topologies
  tie at `c_m=c_c`. `star - ring = c_c - c_m`.
- **Lifetime.** Declared rate-weighted local-event process to first all-vacant/
  all-links-off state (empty state as absorbing measurement boundary), solved
  exactly on verified orbit quotients. More allowed/formed links increased
  expected lifetime in all four tested rate scenarios; worst-case repair and
  round cost supply the hurt regimes. `F_star0::star3` ties `A::star3` in
  accessibility/repair but not lifetime: 295.0425 vs 2307.2046 expected events
  under high_nucleation (CE2). Exact rationals are in `b1_results.json`.
- **Counterexamples.** 13 exact boundary witnesses `CE1`–`CE13`, including
  `CE1` (A and full fixed potentiality are event-isomorphic under `O_common`),
  `CE2` (non-rootless fixed star ties accessibility/repair but not star
  lifetime), `CE3`/`CE4` (star hurts when communication dominates and helps
  when maintenance dominates), `CE6` (hub worst-case), `CE10` (allowed-vs-active
  link boundary: `F_K4_common_cap3` matches `A_cap3` at 16), `CE13` (adaptive
  diagonal repair), plus shape/link-count and predicate warnings.

## Commands

```bash
cd experiments/spontaneous_organization/round2/b_endogenous_geometry
python3 b1_study.py                 # writes b1_results.json
python3 b1_verify.py                # independent verification: PASS 693 checks, 0 errors, 12/12 probes
python3 -m pytest -q test_b1.py     # 12 passed
```

## Scope limits

Finite n=4 deterministic local-event worlds plus one declared rate-weighted
lifetime process; no asymptotic, infinite-site, stochastic-damage-scaling,
cumulative-organization, physical, quantum, gravitational or agency claim.  The
round-cost `S(G)` term is a declared effective-causal accounting observable, not
a primitive clock or physical metric.  Rootless is defined operationally as
vertex-transitivity of fixed allowed-link sets and S4-equivariance/invariance of
the adaptive rules/initial state; other definitions of rootlessness are possible
and would need separate testing.
