# C7 — Observer sensitivity on existing Round 2 finite worlds

Round 3 Program C, 2027-01-01. Governing vision: [`DIRECTION.md`](../../../../../DIRECTION.md);
orientation: [`round3/orientation.md`](../../../../../notes/spontaneous_organization/round3/orientation.md).
This is a post-hoc sensitivity audit of Round 2 C2 discovery conclusions on
the **existing** 180 finite transition-table worlds; no new worlds and no
Round 2 file modification. Full narrative:
[`C7_observer_sensitivity.md`](../../../../../notes/spontaneous_organization/round3/C7_observer_sensitivity.md).

## Headline exact results (132 query worlds)

- **Primary observer:** 1848/1848 field matches (C2's 13 scored fields plus
  `initial_active`), 0 mismatches; 132/132 worlds exact.
- **Procedure invariance:** Tarjan, iterative Kosaraju, Warshall-closure mutual
  reachability, and reachability-characterization terminal classes agree on
  all 132 worlds and all 14 fields (0 mismatches).
- **Action labels are not needed for terminal-class targets:** action-union
  observer (all action edges merged, labels forgotten) is exact 1848/1848.
- **Impoverished observers degrade target-dependently:**
  - horizon `h=0`: persistent 87/132, generative 110/132, class 81/132;
    `h=1`: 115/132, 132/132, 115/132; `h=6`: 120/132, 132/132, 116/132;
    `h=max_depth` control exact;
  - action prefix `k=1,2,3`: persistent 103/132, generative 126/132, class
    103/132; single-action any-match 103/126/103;
  - site prefix `k=1,2,4`: persistent 101/113/123, generative 124/124/130,
    class 92/104/114; full `k=n` control exact 1848/1848; action-wise strongly
    lumpable in 84/132 worlds (same set for `k=1,2,4`); over all 2946 size-2
    site subsets, any subset matches persistent in 113, generative in 124,
    class in 104 worlds;
  - active-count projection: recurrent activity 129/132, persistent
    has-positive 117/132 (15 flips, matches C2 coarse-graining), persistent
    all-positive terminal core 129/132 (3 flips), generative 126/132;
  - initial-index-oblivious: structural 1188/1188 exact, persistent 132/132,
    generative 89/132 (43 false→true flips), class 89/132;
  - graph-only: structural 528/528 exact; state-dependent targets undefined.
- **C2 definition/horizon/coarse-graining sensitivity reproduced exactly:**
  9 persistence + 7 generativity flip counts, horizon `h=0..3` flips, coarse
  weight counts, core threshold sweep, and 5-descriptor conflicts/lookup
  (`2/2/4` conflicting groups; lookup 68/110/53; oracle ceilings 126/126/120).
- **Surface-feature sensitivity (new):** 1-NN on 18 public surface features
  trained on 48 train worlds reaches persistent 129/132, generative 132/132,
  class 129/132 (tie-majority same; 106 tie worlds). 1-NN on only the five C2
  descriptors reaches 107/115/90. The exact same three worlds
  (`w0000`, `w0085`, `w0164`) are the residual 18-feature 1-NN errors and the
  three weight-projection all-positive-core errors.
- **Leakage probes:** 0 provenance-token hits; 0 world-key violations; decoy
  metadata (static/true/wrong) leaves the entire observer bundle byte-identical
  (0 differing worlds); ID salt + order reversal blind on 132/132 world bundles;
  state/action/site relabeling exact on 132/132 worlds each (0 field mismatches);
  isolated public-only sandbox reproduces bundle SHA-256
  `ce2c703f83c791c74af30d66d88d4051400a4c2ba8fa8797fd7a5f61e4d82343`
  (with and without decoy metadata); 30 duplicate table groups (136 worlds),
  4 cross-split groups, all truth-consistent, 10 query worlds with a train
  duplicate (provenance ambiguity, not public label leakage).
- **Provenance leakage ceiling (descriptors only):** oracle group majority
  exact for `initial_kind`, `n_sites`, `heldout_size` (132/132 each), 111/132
  for `heldout_rule`, 103/132 `heldout_fabric`, 70/132 `fabric`, 67/132
  `rule_family`; public initial state directly infers `initial_kind` 132/132.
  ID-number/file-position stumps give no gain over majority.

## Reproduce

```bash
cd experiments/spontaneous_organization/round3/c_discovery/observer_sensitivity
python3 run_all.py          # ~30 s; writes data/validation.json, commitment, bundle
python3 verify_c7.py        # 16/16 checks PASS; writes data/verification.json
python3 -m pytest -q tests/test_c7.py   # 10 passed
```

`data/commitment.json` records public input hashes, observer source hashes and
the committed predictions SHA-256. `data/validation.json` holds all exact
counts and probes; `data/verification.json` is the independent verification
pass (`status: PASS`, 16/16). No physical, quantum, gravitational, curvature,
dimension, agency or evolutionary-selection claim is made.
