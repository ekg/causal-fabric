# Round-2 Program G4 — causal realization complexity and scalar-proxy refutations

Read `DIRECTION.md` first. Governing Round-2 orientation:
`notes/spontaneous_organization/round2/orientation.md`; operator directive:
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`. Research note:
`notes/spontaneous_organization/round2/G4_causal_realization_complexity.md`.

This G4 artifact set is separate from the concurrent G1 and G3 artifact sets in
the same program directory (`g1_*`, `g3_core.py`, `run_all.py`, `data/results.json`);
no G1/G3 file is modified. All arithmetic is finite and exact (`int`,
`fractions.Fraction`, exact ranks over Q). No randomness, wall clock, global
clock, supplied metric/topology or physical lift is used as a primitive.

## Files

- `g4_core.py` — operational local-event realization core: residual index
  (Myhill–Nerode / deterministic causal-state partition), mapped product
  bisimulation, transition-system serialization, direct/relay chain family,
  hidden-state padding, site relabeling, activation / dependency-fan-in /
  locality-radius lower-bound witnesses, exact code capability and repair-event
  BFS (general Boolean fan-in ≤2 and GF(2)-linear pair-read classes).
- `g4_run_all.py` — deterministic generation of `data/g4_results.json`.
- `g4_verify_results.py` — independent compact recomputation (does not import
  `g4_core`); exits 0 on PASS.
- `g4_test_exact.py` — pytest checks (10 tests).
- `g4_README.md` — this file.
- `data/g4_results.json` — exact certificates.
- `data/g4_sources.json` — external literature ledger with URLs, evidence
  labels and theorem/page labels.
- `notes/spontaneous_organization/round2/G4_causal_realization_complexity.md`
  — full research note.

## Commands

```
python3 experiments/spontaneous_organization/round2/g_information_tensor/g4_core.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/g4_run_all.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/g4_verify_results.py
python3 -m pytest experiments/spontaneous_organization/round2/g_information_tensor/g4_test_exact.py -q
```

## Headline results

1. **Operational definition.** For a behavior `B` on an interface
   `(read_sites, actions)` and a declared one-site-write realization class `C`,
   causal realization complexity is the vector over interface actions of the
   minimum primitive-event count of an action protocol over all realizations in
   `C` that produce `B` for every finite word. It is a realization-layer
   quantity, not determined by behavior alone.
2. **Structural lower bounds (proved; tight witnesses).**
   - residual state bound `#reachable states >= residual index n_B` (attained by
     the behavioral quotient; direct world 4 states, relay worlds 6 raw states,
     residual index 4);
   - one-site-write activation bound `k` events for `k` observable site changes
     (tight for k=2,3,4);
   - dependency fan-in bound `ceil((d-1)/(r-1))` for a function depending
     essentially on `d` inputs with event fan-in `<=r` (tight for d=2..6,
     r=2,3; corollary: parity of `n-1` survivors needs `n-2` pair-read events);
   - locality radius bound `ceil(L/q)` on a declared interaction graph
     (tight on path4/star/complete/q=2 witnesses).
3. **Same behavior, different realization.** Relay chains `k=0..4` all realize
   the same behavior for every finite word (bisimulation true; residual index 4)
   while `pulse` costs `1,2,3,4,5`, direct/relay raw reachable states are 4/6,
   and the minimum enabled one-step action cost stays 1. Hidden padding doubles
   raw states (4 vs 8) at fixed behavior and cost; site relabeling preserves
   residual index and cost; changing the rule vocabulary changes repair cost
   for the same support (C3 general `[1,1,1,1]` vs linear `[2,2,2,2]`).
4. **Scalar-proxy refutations.** All five code witnesses use n=4 binary sites
   (alphabet sum 8). R4 and P4 have identical all-cut flattening ranks (all 2)
   and MPS bond profile `[2,2,2]`, but repair profiles `[1,1,1,1]` vs
   `[2,2,2,2]`, tolerances 3 vs 1, survival 15/16 vs 5/16, known capacities 2
   vs 8, unknown capacities 2 vs 1. R4, A2 and B4 share repair profile
   `[1,1,1,1]` but differ in tolerance/survival/capacity. Star hub-to-leaf and
   leaf-to-leaf copies have the same graph diameter 2 and degree sequence
   `[3,1,1,1]` but costs 1 vs 2; path4 vs complete4 copy costs 3 vs 1. No
   examined scalar orders organizational capability across declared damage
   models; the structural lower bounds are necessary constraints, not sufficient
   predictors.

## Nonclaims

All statements are finite exact statements about declared local-event worlds,
interfaces, code supports, damage/erasure models and rule vocabularies. A
residual class, causal state or bond dimension is not a physical object, spatial
dimension, spacetime region, quantum state or biological individual. The
locality-radius bound is prior-art radius locality, not a new principle; no
novelty is claimed for minimal automata, causal states, coding bounds or local
distributed lower bounds. No physical, quantum, gravitational, agency or
evolutionary-selection claim is made.
