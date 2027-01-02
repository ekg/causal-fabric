# R8 — Independent Wave-3 Oracle

*Wave-3 independent verifier lane. Stdlib only; no network; no edits outside this lane and `notes/computation_as_spacetime/wave3/R8_independent_oracle.md`.*

## What this is

A deliberately independent oracle for the Wave-3 core objects named in the brief:

1. configuration-family **forcing and configuration-local order** (integer bitsets, subset enumeration);
2. **conflict order / minimal forbidden sets / prime multiplicity**, with exact `S_2`, coherence and `T_bullet` closure profiles;
3. **generativity obstruction witnesses**: bounded-interface type pigeonhole, finite causal-horizon bound, W5 parity tower and W6 conflict-branch finite truncation;
4. **contextual boundary sections**: parity triangle and PR-box context covers (no global section, nonempty local supports, equal overlap marginals), plus a satisfiable independent-bits control;
5. **covering views**: recursive non-backtracking unfolding vs iterative directed-edge messages, universal-cover classes, exact covering maps `C6->C3` and `C8->C4`;
6. **finite-state and cofinal witnesses**: Brent vs orbit-dictionary eventual periodicity for eight systems, `FIN ∧ INF` on `2^N`, and finite truncations of vGP Example 20;
7. **targeted cross-checks** of sibling Wave-3 JSONs (`R1_falsification`, `R2_blinded`, `R3_geometry`, `R4_repair`) recomputed from data recorded inside those files.

## Files

| File | Role |
|---|---|
| `core.py` | Algorithms only: bitset forcing, local order, closure profiles, prime multiplicity, view messages, arc-consistency + backtracking section solver, GF(2) rank, Brent/orbit cycles, cofinal probes. |
| `run_all.py` | Builds `results.json` deterministically (sorted keys, indent 2, trailing newline, no floats). |
| `crosscheck.py` | Targeted recomputation against sibling `../*/results.json` files; never writes to them. |
| `tests/test_r8_independent.py` | Stdlib `unittest` suite (also pytest-compatible). |
| `results.json` | Exact generated results, 14/14 checks passed. |

## Deliberate algorithm differences from L8 / other lanes

- Forcing uses per-event occurrence bitsets (`occ[f] & ~occ[e] == 0`) and is paired with direct nested quantification; local order uses a configuration-restricted bitset closure, not the recursive route.
- Closure properties use subfamily enumeration over the literal vGP Definition 5.2 conditions (`Cn_2(union A)` checks every <=2 subset of the union), not a stored closure flag.
- Contextual sections pair exhaustive global assignment enumeration with arc-consistency fixed point + backtracking; parity models also get a GF(2) rank certificate.
- Covering views pair recursive non-backtracking canonical strings with iterative directed-edge message colours.
- Finite-state dynamics pair Brent's algorithm with orbit dictionaries on every state of all eight systems.
- Cofinal `FIN ∧ INF` is tested by exact finite-prefix projection tables rather than by symbolic assertion.

## Exact checks and headline values

`results.json` has 14 theorem checks, all passed:

- rooted family totals `n=0..4`: `1, 2, 8, 128, 32768`; hereditary counts `1, 2, 5, 19, 167` (Dedekind minus one); active-all `1, 1, 5, 109, 32297`;
- forcing bitset vs direct agree on all 128 rooted families on 3 events and all 32,768 on 4 events; every forcing quotient is a partial order (3-event sizes: `1:2, 2:18, 3:108`);
- global forcing equals the intersection of configuration-local orders over configurations containing the target; 38 of 128 rooted families on 3 events have some local order pair not globally forced (disjunctive branching);
- `ternary_conflict_3`: minimal forbidden `{d,e,f}`, `S2` and coherence fail, `T_bullet` holds, `rho=3`, all `beta=1`; exhaustive search over 19 posets × 8 binary conflict relations finds **0** models;
- `rensinck_example19_3`: literal minimal forbidden `{c}` (`rho=1`), hereditary-closure minimal forbidden `{a,b,c}` (`rho=3`), `S2` fails, coherence and `T_bullet` hold, `beta(c)=2`; the distinction between literal non-hereditary minimality and hereditary-closure conflict order is recorded explicitly;
- `unstable_disjunctive_3`: `T_bullet` fails (`{a,c} ∩ {b,c} = {c}`), `beta(c)=3` with the least prime `{c}` not in the family;
- bounded-interface type bound at `(q=2,m=1)` is `512`; parity tower has 8 distinct types for arities 1..8; finite causal-horizon bounds `k=2,h=0..4` are `1,3,7,15,31` nodes;
- parity triangle and PR box have 0 global sections, nonempty local supports and equal overlap marginals; parity triangle is a minimal 3-context unsat core (each context removal leaves 2 sections) with GF(2) ranks `2` vs `3`; PR box ranks `3` vs `4`; control has 4 sections;
- covering views: `C3/C4/C6/C8` share views at depths 0..6 despite diameters 1 and 3; `K4/K33` share views; `C6->C3` and `C8->C4` are verified 2-fold coverings;
- finite-state start cycles: `rule90 n5 (1,3)`, `n6 (1,2)`, `n7 (1,7)`; `rule110 n5 (5,1)`, `n6 (2,9)`, `n5 all-ones (1,1)`; rotation `(0,5)`, zero-fill `(5,1)`; Brent = orbit dictionary on every state;
- `FIN ∧ INF`: every finite prefix extends to both classes, no global sequence satisfies both, so no finite witness exists; vGP Example 20 finite truncations keep every finite prefix as a configuration while the limit is absent.

## Cross-checks of sibling Wave-3 JSONs

`crosscheck.py` currently discovers `R1_falsification`, `R2_blinded`, `R3_geometry`, `R4_repair` (and excludes itself). Targeted checks: R1/R2 preregistration SHA-256 against sibling files, empty forbidden-metadata violations, split/count consistency; R3 degree sums, degree sequences, diameters, connectivity and exact balanced-separator sizes for the five canonical 16-node graphs plus recorded-field consistency; R4 transitive closure of every fabric cover and deletion-record injectivity/collision counts. All 4 + 4 + 44 + 112 = 164 targeted checks pass. Lanes without a targeted adapter are listed in `crosscheck.wave3_results_discovered` but not modified.

## Reproduce

```bash
python3 -m experiments.computation_as_spacetime.wave3.R8_independent.run_all
python3 -m unittest discover -s experiments/computation_as_spacetime/wave3/R8_independent/tests -p 'test_*.py'
# or: python3 -m pytest -q experiments/computation_as_spacetime/wave3/R8_independent/tests
```

`results.json` is deterministic (no floats, no randomness, no time values). Its `crosscheck` block hashes sibling JSONs; if a sibling lane rewrites its results, re-run `run_all` and the rebuild test will track the new hashes.

## Limits

- Finite depths/arities/state spaces only; no infinite-genericity theorem.
- The contextual section implementation covers deterministic set-valued supports; operator-valued/probabilistic sections are only referenced, not implemented.
- GF(2) rank is a sound affine diagnostic for the two parity models here, not a complete contextuality test.
- Cross-checks recompute only invariants that are recoverable from the sibling JSON records; they do not audit those lanes' preregistration prose or code.
