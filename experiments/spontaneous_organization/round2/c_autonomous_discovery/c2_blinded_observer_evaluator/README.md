# Round 2 Program C2 — blinded observer/evaluator pipeline

Additive, stdlib-only pipeline for blinded discovery on **homogeneous worlds**
built from public deterministic transition tables only. Governing vision:
[`DIRECTION.md`](../../../../../DIRECTION.md) and Round-2 orientation
[`notes/spontaneous_organization/round2/orientation.md`](../../../../../notes/spontaneous_organization/round2/orientation.md)
(Program C). The synthesis note is
[`notes/spontaneous_organization/round2/C2_blinded_observer_evaluator.md`](../../../../../notes/spontaneous_organization/round2/C2_blinded_observer_evaluator.md).

This pipeline lives in `c2_blinded_observer_evaluator/` as an isolated child of
`experiments/spontaneous_organization/round2/c_autonomous_discovery/`; the
parent directory also contains concurrent Program-C sibling artifacts
(`generate.py`, `world.py`, `observer.py`, `reveal.py`, …), which were not
modified after isolation.

## Declared world class

* Finite sites `0..n-1`, binary local state `Q={0,1}`.
* Supplied vertex-transitive potential connectivity: `cycle`, `complete`, or
  `circulant` (offsets `{1,2}`, declared only for `n>=7`). Rotation/transposition
  witnesses are verified exactly for every declared fabric; no
  self-generated connectivity is claimed.
* One uniform permutation-equivariant Boolean local rule
  `f(own_state, active_neighbour_count, degree)` applied at every site:
  * training families: `const0`, `const1`, `identity`, `negate`,
    `or_neighbors`, `anti_majority_neighbors`;
  * held-out families: `parity_neighbors`, `not_all_neighbors`,
    `exact_half_neighbors`.
* Asynchronous one-site local events: action `i` writes only site `i`; all
  transitions are total and deterministic.
* Initial state is `all0` or `all1` (invariant under every declared fabric
  automorphism). No root, privileged site, prescribed shape, externally
  installed role, or target site set.
* Full factorial grid over `n in {5,6,7,8}` x 9 rule families x declared
  fabrics x both uniform initials: **180 worlds**, split
  **48 train** (`n in {5,6}`, training rules, seen fabrics) and
  **132 query** (remaining cells: held-out sizes, rules and fabric, including
  all extrapolation combinations).

## Roles and protocol

| role | module | access |
|---|---|---|
| generator | `world_model.py`, `generate_corpus.py` | writes public tables only; private truth payload held in memory |
| observer | `observer.py` | stdlib only; reads **only** `public/{train,queries,measurement_schema}.json`; commits `predictions.json` + `commitment.json` (prediction SHA-256 + public input hashes) |
| reveal | `generate_corpus.write_private` | private truth file materialized only after observer commitment; verified absent during observer run |
| evaluator | `evaluator.py` | stdlib only; verifies commitment hashes *before* loading private truth; recomputes truth with independent iterative Kosaraju SCC; scores exact matches, held-out slices, baselines |
| leakage tests | `leakage_tests.py` | isolated `python -I` sandbox with only public inputs + copied observer; salt/order/strip/relabel/decoy/tamper probes |
| measurement sensitivity | `sensitivity.py` | post-reveal definition/horizon/coarse-graining/initial-condition analyses |
| exact nulls | `null_models.py` | exhaustive enumeration of the symmetric local-rule class and matched resource controls |

Public worlds contain only generic keys
`id, site_count, action_count, initial_index, states, transitions`;
`measurement_schema.json` supplies generic numeric definitions and has no
provenance names, dynamics names, split factors, or outcome values.

## Reproduce

```bash
cd experiments/spontaneous_organization/round2/c_autonomous_discovery/c2_blinded_observer_evaluator
python3 run_all.py
python3 verify_pipeline.py
python3 -m unittest tests/test_c2_pipeline.py -v
```

`run_all.py` cleans only this directory's `data/` subpaths, runs the whole
pipeline, and writes `data/validation.json`. `verify_pipeline.py` performs a
single independent validation pass and writes `data/verification.json`.

## Exact validation result (2027-01-01 UTC run)

`data/validation.json` status **PASS**; `data/verification.json` status
**PASS** (8/8 checks).

* **Observer exactness:** 132/132 query worlds exact on all 13 scored fields =
  **1716/1716 field checks**, 0 mismatches. Binary exactness: persistent 132,
  generative 132, class 132, max core 132, max active 132.
* **Independent truth consistency:** 0 mismatches between stored truth and
  recomputation from public tables; three distinct SCC implementations agree
  (world-model bitset closure, evaluator Kosaraju, observer Tarjan).
* **Homogeneity:** 90 fabric/rule equivariance checks over 258,336
  state/action/permutation triples, 0 failures; 10 vertex-transitivity
  witness sets, 0 failures; initial-state invariance 0 failures.
* **Held-out slices:** all 132 correct across every holdout cell
  (`size=0,rule=1,fabric=0`: 24; `1,0,0`: 48; `1,0,1`: 24; `1,1,0`: 24;
  `1,1,1`: 12). Marginals: heldout rule 60/60, heldout size 108/108,
  heldout fabric 36/36.
* **Determinism:** isolated sandbox rerun prediction SHA-256 equals committed
  SHA-256 `7b559b406d0df3fe639c6544b579bd49476dfebc5274a86b52894c019e325ad6`.
* **Leakage:** 13/13 checks pass (public inventory/schema/token scan; static
  observer audit; isolated sandbox reproduction; id-salt + file-order
  invariance; metadata strip; site/action/state-order relabelling; decoy
  metadata ignored; commitment tamper protection; prediction token scan;
  duplicate truth consistency; descriptor insufficiency; phase ordering).
* **Baselines:** all-false persistent 67/132, generative 110/132, class 55/132;
  initial-active heuristic 87/132 persistent, 88/132 generative, 65/132 class;
  train descriptor-majority lookup 68/132 persistent, 110/132 generative,
  53/132 class; depth-2 surface-feature tree 107/132 persistent (train
  40/48), 108/132 generative, 100/132 class (train 40/48). Public descriptor
  groups have 2 conflicting persistent, 2 conflicting generative, 4
  conflicting class groups; descriptor-only oracle-group majority caps at
  126/132 persistent, 126/132 generative, 120/132 class.
* **Measurement sensitivity (132 queries):** base class distribution extinct
  55, active_noncore 12, persistent_static 43, persistent_generative 22.
  Persistence-definition flips vs `core_any`: `union_support_any` 12,
  `recurrent_activity_any` 12, `core_at_least_half` 6,
  `multistate_terminal_active` 77; `singleton_terminal_active`,
  `core_singleton_terminal`, `core_at_least_2` 0. Generativity flips vs
  primary: activity/union definitions 6, `core_gt_initial` 0. Horizon d=0:
  45 persistent and 22 generative flips, 51 class changes; d=1: 17 persistent
  and 0 generative flips. Active-count coarse-graining: 3 activity mismatches,
  15 persistent mismatches. All0/all1 pair changes over 66 pairs: persistent
  21, generative 22, class 43, max core 21. Core-size threshold counts
  `t=1..8`: 65, 65, 65, 56, 40, 33, 27, 13.
* **Exact nulls:** full class `2^(2(d+1))` functions per initial, neighbor-only
  `2^(d+1)`, pooled over both initials:
  * cycle n=5 and n=7: 128 worlds, persistent 29/64, generative 1/8; neighbor
    only 16 worlds, persistent 5/8, generative 1/4.
  * complete n=5: 2048 worlds, persistent 63/128, generative 1/8; neighbor
    only 64 worlds, persistent 47/64, generative 1/4.
  * complete n=7: 32768 worlds, persistent 255/512, generative 1/8; neighbor
    only 256 worlds, persistent 191/256, generative 1/4.
  * circulant n=7: 2048 worlds, persistent 117/256, generative 123/1024;
    neighbor only 64 worlds, persistent 39/64, generative 7/32.
  Matched reachable-state-count controls and per-named-rule ranks are in
  `data/null_report.json` / `validation.json`.

## Scope and residual risks

Finite `n<=8`, binary alphabet, deterministic total one-site events, supplied
vertex-transitive fabrics only. Training/query is a declared factorial
extrapolation, not a random-population or asymptotic claim. Cross-split
duplicate public tables (4 groups) are genuine observational equivalences
with truth-identical profiles and carry no public outcome metadata; they do
create provenance ambiguity. The observer is an exact operational discoverer,
not a learned model; the shallow feature tree is a deliberately weaker
surface control. Measurement variants change labels (exact flips reported), so
the primary definition is a declared choice. Null enumeration is exact for the
five declared configurations only. No physical, quantum, gravitational,
agency, selection, or universal-emergence claim is made.
