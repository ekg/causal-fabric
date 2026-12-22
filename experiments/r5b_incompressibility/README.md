# Round 5B lane 9 — Incompressibility, hardness, and phase scans

Exact finite study of grammar/DAG representation size for elementary-CA
spacetime diagrams and one-step ring transducers, plus counting/entropy lower
bounds and small hardness witnesses.

## Files

- `core.py` — exact rule convention, periodic-ring evolution, spacetime
  diagram strings, ANF degree/rule classes, entropy image sizes.
- `bounds.py` — syntactic binary-SLP counting (`T(g)=((g+1)!)^2`), exact
  finite fraction bounds, length+counting lower bounds, concrete enumerative
  grammar bit-code boundary.
- `slp.py` — exact minimum binary SLP via 0/1 ILP (SciPy/HiGHS) with grammar
  expansion verification and dual-bound optimality check; deduplicated
  exhaustive grammar enumeration for small N; deterministic RePair grammar;
  canonical dyadic block DAG.
- `obdd.py` — shared reduced ordered BDD of all output bits of the global
  one-step ring map under fixed natural variable order; exact fixed-width DAG
  encoding bit cost.
- `run_scan.py` — deterministic scan writing `data/results.json` and
  `data/manifest.json` (SHA-256 hashes, no timestamps/timings in results).
- `notes.md` — exact definitions, proofs, finite tables, phase findings,
  cautious external citations, open risks.
- `claims.tsv` — lane-local claim ledger (prefix `R5B9-`).
- `data/results.json`, `data/manifest.json` — exact scan data and hashes.

## Reproduction

Quick test suite (reads committed data; independent spot checks and exhaustive
N=8 enumeration):

```bash
python3 -m pytest -q tests/test_r5b_incompressibility.py
```

Full deterministic data regeneration (about 2 minutes on 32 workers; the
expensive part is exact ILP on the 938 unique N=12 spacetime strings):

```bash
python3 -m experiments.r5b_incompressibility.run_scan --mode full --workers 32
```

`--mode quick` skips the exact `4x3` (N=12) shape and N=9 exhaustive
cross-check; the committed `data/results.json` and `data/manifest.json` are
produced by `--mode full --workers 32`.

## Representation conventions (short form)

- Rule: `f_r(l,c,h) = (r >> (4*l+2*c+h)) & 1`.
- Shape `(w,h)`: periodic ring width `w`, rows `t=0..h-1`; diagram string is
  row-major, row 0 = initial state (cell 0..w-1 left-to-right).
- `min_slp_size`: number of binary nonterminal rules including root; terminals
  free; exact NP-hard problem in general, solved here exactly for small cases.
- `repl_pair_equiv_size`: deterministic RePair rule count + `max(0,L-1)` root
  concatenations; an upper bound on `min_slp_size`, not a minimum.
- `dyadic_dag` internal nodes: distinct internal subrectangles in a fixed
  balanced binary split DAG; full unshared internal count is `N-1`.
- `ROBDD`: shared reduced ordered BDD of all `w` output bits under
  fixed natural order `x_0..x_{w-1}`; `dd_encoding_bits` is a concrete
  fixed-width code, not a minimal code.
- All exact results are finite; no asymptotic claims are made from these
  small shapes.
