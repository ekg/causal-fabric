# Round 2 H1 — Operational Context Sheaf (OCS) exact toy

Additive calibration artifacts for the speculative foundation in
`notes/spontaneous_organization/round2/H1_alternative_foundation.md`.
This file documents only the H1/OCS artifacts; other files in this directory
belong to the parallel H2/CSM program. No generic, empirical, physical, quantum
or gravitational claim is made.

The toy is a finite possibilistic behavior presheaf over the three-context
operational cover `{ab, bc, ca}` on three binary probes. Local behaviors are
nonempty binary relations; restriction is projection; a global section is a
nonempty subset of `{0,1}^3` whose pairwise projections equal the local
relations. The toy also instantiates a two-context tree cover `{ab, bc}` and
four-probe extension checks.

## Files (H1 only)

- `ocs_core.py` — exact definitions and enumeration/rank helpers (stdlib only).
- `run_toy.py` — deterministic generator of `data/ocs_exact_results.json`.
- `data/ocs_exact_results.json` — exact committed results.
- `verify_toy.py` — independent brute-force verifier (enumerates all nonempty
  subsets of outcome assignments rather than reusing the core global-section
  routine; checks GF(2) claims by assignment enumeration).
- `tests/test_ocs.py` — pytest regression tests.

## Run

```bash
cd experiments/spontaneous_organization/round2/h_foundations
PYTHONDONTWRITEBYTECODE=1 python3 run_toy.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_toy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_ocs.py
```

## Exact headline results

- Triangle cover `{ab,bc,ca}`: 3375 relation triples; 405 compatible; 165
  globally realizable; 240 compatible-but-obstructed. Minimum total support of
  an obstruction is 6, attained by exactly 4 families (all three
  anticorrelated, or two equality and one anticorrelated).
- Path/tree cover `{ab,bc}`: 99 compatible pairs, 99 globally realizable (no
  obstruction on a tree).
- Equality organization `E,E,E`: 2 global modes (`000`, `111`). Anticorrelated
  `N,N,N`: compatible but 0 global modes. Restricting `N,N,N` to the path
  cover yields `{010,101}` — cover-relative obstruction.
- Single-context damage `ab -> any nonempty relation` (others fixed `E`):
  8 incompatible, 1 global (`E`), 6 compatible-but-obstructed. For `F,F,F`:
  8 incompatible, 7 global, 0 obstructed. Crystal `{00},{00},{00}`: 1 global
  mode, 14 incompatible damages.
- `E,E,E`, `N,N,N` and the obstructed damage `N,E,E` have identical
  single-probe marginals `{0,1}` at every probe; local one-probe readout cannot
  distinguish persistence from global obstruction.
- GF(2) linearization: cycles `C_3..C_6` have `H^1` dimension 1, consistent
  labelings are exactly even edge parity with 2 global modes; paths have
  `H^1 = 0` and every labeling has 2 modes.
- One-coordinate-edit sector graph on the 27 compatible `{E,N,F}^3`
  populations is connected (one component of 27) and contains both 11
  globally viable and 16 obstructed populations; in the 8 E/N populations,
  globalizability is exactly even N-parity.
- S3 relabeling: 0 classification violations over 405 compatible families x 6
  permutations.
- Extension monotonicity: every compatible 4-probe extension of `N,N,N` remains
  obstructed (0 of 9); every compatible extension of `E,E,E` globalizes (9 of
  9), 6 nontrivially coupled; `E,E,E` extends with new context `cd = N` to
  global section `{0001,1110}`. Crystal extensions have no nontrivial coupling.

Scope limits: finite calibration only; the declared compatibility cover is a
supplied specialization, not generated geometry or a physical spacetime; the
presheaf is possibilistic support-level; no scheduler/typicality claim beyond
the exact quantifier reported; no novelty claim (see the note's prior-art
section).
