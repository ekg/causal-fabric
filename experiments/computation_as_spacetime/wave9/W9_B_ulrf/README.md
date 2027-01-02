# W9-B lab — finite boundary witnesses for the ULRF/rewriting route

Supports `notes/computation_as_spacetime/wave9/W9-B_ulrf_positive_or_boundary.md`.

This lab is **deterministic, Python 3 standard library only**, and checks only
finite combinatorial/syntactic facts. It does **not** compute Kolmogorov
complexity, randomness, context-freeness, noncomputability, or any
infinite-branch limit. All infinite claims in the note are hand proofs with
the primary sources recorded there.

## Files

| Path | Role |
|---|---|
| `w9b_ulrf.py` | Deterministic producer: serializes E2 and VASS tables, runs finite checks, writes `results.json`. |
| `tables/E2_ulrf.json` | Explicit 15-symbol, 15-rule finite BDPT semi-Thue ULRF `E2` with seed `["|","Q0","$"]`; branch language `{0^omega} U {3^omega} U {0^n 1^n 2^n 3^omega : n>=1}` (proved symbolically not omega-context-free). |
| `tables/VASS_example.json` | Small 3-place Petri/VASS example (`q` persistent control token; `A,B` nonnegative counters) illustrating monotonicity and the Dickson repeated-block argument. |
| `tests/test_w9b_ulrf.py` | Independent checker (does not import the producer): re-implements semi-Thue stepping, branch-tree BFS, VASS firing and the sample TM/semi-Thue correspondence; 9 unittest methods. |
| `results.json` | Producer output with all finite checks and table SHA-256 values. |

## What is checked

1. **E2 table syntax and BDPT discipline.** Alphabet/rule counts, unique ids,
   symbols in alphabet, per-phase branch-label injectivity
   (`branch_labels_unique_global=false`, `per_phase=true`), max LHS 3 / max RHS 4.
2. **E2 finite branch tree to depth 6.** Reachable branch-phase records at
   depths `0..6` have counts `1,2,3,4,5,6,7` and equal the analytic prefix set
   of `B(E2)` at every depth; no mixed/nondeterministic-deterministic or
   duplicate-label reachable state; no reachable dead ends; deterministic
   closures stay within the declared cap (max seen `11` on depth 6).
3. **E2 lassos and invalid extensions.** Simulates `0^omega`, `3^omega`,
   `0^n1^n2^n3^omega` for `n=1,2` and checks that premature `2`/`3` or extra
   `1`/`2` are not branch transitions.
4. **E2 type codes.** Canonical `e(v_w)=1^{2|w|}0 encode(w)` (`0->00, 1->01,
   2->10, 3->11`) is injective, prefix-free over depths `0..6`, and has length
   `4|w|+1`.
5. **VASS monotonicity** on the bounded grid `{0..3}^3`: 1320 checks of
   `m <= m'` and transition enabled at `m` implying enabled at `m'` with
   `fire(m,t) <= fire(m',t)`.
6. **VASS Dickson replay.** The finite prefix `a^1b^1c^1 ... a^10b^10c^10`
   is a valid firing sequence returning to the initial marking at every block
   boundary; the first increasing boundary pair is `(0,1)`; the block `abc` is
   replayed for 50 periods; a single `a` is replayed 30 times from its
   one-step successor.
7. **VASS finite return windows.** Among all words of length `3n` (`n=1,2,3`),
   the ordered `a^*b^*c^*` complete-return words are exactly `a^n b^n c^n`
   (symbolically this intersection is non-context-free; finite windows only
   are machine-checked). Return-word counts are `1, 5, 42`.
8. **TM -> semi-Thue sample.** Compiles a 2-state sample TM to 24 semi-Thue
   rules (max LHS 2, max RHS 3) using the W7-A A3 four-rule-form
   architecture; verifies unique-rule step-by-step correspondence for 6 TM
   steps and zero applicable rules at the halting configuration.
9. **Results consistency.** Table SHA-256 values and all boolean checks in
   `results.json` are re-read and asserted by the independent tests.

## Commands

```bash
cd experiments/computation_as_spacetime/wave9/W9_B_ulrf
python3 w9b_ulrf.py
python3 -m unittest discover -s tests -v
```

Producer determinism was checked with two `PYTHONHASHSEED` values
(`1` and `987`); both produced byte-identical `results.json` with SHA-256
`ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339`.
Table hashes: `tables/E2_ulrf.json`
`c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`;
`tables/VASS_example.json`
`1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`.

## Non-claims

- `E2` is a **negative/boundary** table: every branch of `E2` is ultimately
  periodic/computable, so it is not positive-rate evidence and does not close
  the positive `GA^{for-all-inf-exists}` table problem (`O-W7A-1` /
  `O-W8B-1` / `O-W9B-1`).
- `E2`'s non-omega-context-freeness is a symbolic proof in the note; the lab
  checks only finite prefixes, not non-context-freeness.
- The VASS example is a boundary illustration; the general Dickson/WQO
  theorem is symbolic.
- The TM compilation sample is a finite correspondence check, not a verified
  universal machine or verifier table.
- No claim of Kolmogorov complexity, randomness, noncomputability, infinite
  branch limits, physical geometry, dimension, curvature, agency or selection.
