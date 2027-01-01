# Round 3 C6 — Out-of-sample evaluation of Round 2 discovery hypotheses

Exact finite evaluation of Round-2 Program C targets, nulls, ambiguity and
measurement sensitivity on larger `n` (7, 8), new held-out rule families and
new topologies. Pure Python stdlib; exact `Fraction` arithmetic; no network,
no global clock/metric, no physical lift claim.

Design: `PREREGISTRATION.md` (fixed before computation).
Main result summary: `../../../../notes/spontaneous_organization/round3/C6_out_of_sample_discovery.md`.

## Files

| file | role |
|---|---|
| `PREREGISTRATION.md` | fixed design, declared classes, hypotheses, scope |
| `c6_core.py` | exact kernels (H360, G36, R2 named, NEW_Q, `PROFILE(K)`), topologies, transitions, Tarjan terminal SCCs, 25 measurement targets, public observation/features/canonical key |
| `run_c6.py` | runs fixed design and writes `data/c6_results.json` (`937,073` bytes) |
| `verify_c6.py` | independent iterative-Kosaraju verifier, independent observation/feature/canonical recomputation, 275 checks; writes `data/verification.json` |
| `tests/test_c6.py` | 8 stdlib unittest tests |
| `data/c6_results.json` | exact result record (counts, matrices, ambiguity groups, nulls, n=8 check) |
| `data/verification.json` | verifier PASS record + hashes |

## Reproduction (stdlib only)

```bash
cd experiments/spontaneous_organization/round3/c_discovery
python3 -B run_c6.py          # ~46 s, writes data/c6_results.json
python3 -B verify_c6.py       # ~30-60 s, writes data/verification.json (PASS 275, 0)
python3 -B -m unittest tests/test_c6.py -v   # 8 tests OK
```

## Exact scope

- n=7 primary: 8 supplied connected topologies (cycle, complete, path, star,
  `circulant2`, `K2_5`, `wheel`, `binary_tree`), 2 uniform initials
  (`all0`,`all1`), 371 distinct kernels (H360 360 + 11 named outside H360),
  5,936 worlds; 23 named rules (9 C4 train + 6 C4 heldout + 8 new q=1/4 rules);
  1,288 one-active placements.
- n=8 scale check: cycle, complete, `circulant2`, path, star; H360 360 kernels
  and 23 named rules.
- Null ladder: H360 (360), G36 (36), exact per-rule weight-profile classes
  `PROFILE(K)` (16/24/48 for declared kernels), random-reset and identity
  controls.
- Ambiguity: exact unlabeled canonical public observation at L=1,2 on 168
  held-out worlds and L=3 on an 18-world subset; C4 16-feature groups on 368
  named worlds; lookup ceilings.

No physical, quantum, gravitational, agency, evolutionary-selection or
universal-emergence claim is made.
