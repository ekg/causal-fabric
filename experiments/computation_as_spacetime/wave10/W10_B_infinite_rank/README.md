# W10-B lab — infinite-rank / restricted / non-effective classes

Deterministic stdlib-only finite checks supporting
`notes/computation_as_spacetime/wave10/W10-B_infinite_rank_restricted.md`.

## Files

- `w10b_lab.py` — producer; writes `results.json` (114 checks).
- `check_w10b.py` — independent checker (does not import producer; 87 checks).
- `tests/test_w10b_lab.py` — independent unittests (6 tests).
- `results.json` — exact output; SHA-256
  `51b0352ce981268d7baefa68b94f57b91fcc01110972deca5851dcd0a1bed015`.
- `README.md` — this file.

## Commands

```bash
cd experiments/computation_as_spacetime/wave10/W10_B_infinite_rank
python3 w10b_lab.py results.json
python3 check_w10b.py results.json
python3 -m unittest discover -s tests -v
sha256sum results.json
```

Determinism check: runs under `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2` were
byte-identical to `results.json`.

## Scope

Exact finite computations only:

- unbounded-arity monotone cut functions `f_p = (OR_{P_p} x) AND (OR_{comp} x)`
  are monotone, outside the AND-only and OR-only positive clones, explicitly
  constructible from `AND_2/OR_2`, and injective on prefixes (all 14 prefixes
  of lengths 1–3);
- finite-segment check of the abstract infinite-rank semantic structure
  `{0,…,6,⊤}` satisfying (I1)–(I5) with fixed top and no incomparable pairs;
- Dedekind counts `[2,3,6,20,168]` for `m=0..4` and bounded-arity finite
  closure counts;
- depth-3 toy `B_inf(T)`: 14 nodes, 12 coherent restriction edges, 8 distinct
  branch traces, all `J_sep` conditions checked by truth-table membership;
- census of all 676 downward-closed depth-≤3 binary trees, 624 total up to
  depth-2 with greedy paths, and 15 single-path stream-analogue trees.

Not computed: Kolmogorov complexity, Martin–Löf randomness, `K^O`, infinite
branches, `GA`, `Nov`, `OG_0`, oracle/stream reductions. Those are hand proofs
or inherited results in the note. Bounded enumerations are not all-parameter
claims.
