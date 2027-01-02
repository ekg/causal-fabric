# W8-B lab — finite checks for the context-free / one-stack ULRF boundary

Deterministic, Python 3 standard library only. Supports
`notes/computation_as_spacetime/wave8/W8-B_ulrf_positive_or_obstruction.md`.

It serializes and checks a concrete finite branch-deterministic semi-Thue
ULRF table (`E1`) and finite prefixes of its branch tree. It does **not**
compute Kolmogorov complexity, noncomputability, Martin–Löf randomness, any
infinite-branch limit, or the universality of a finite table; those claims in
the note are hand proofs with primary sources.

## Files

- `w8b_ulrf.py` — deterministic producer; writes `tables/E1_ulrf.json` and
  `results.json`.
- `tables/E1_ulrf.json` — serialized finite ULRF table + seed + type-map
  metadata (11 rules: 6 branch, 5 deterministic; 13 symbols; max LHS/RHS 2).
- `results.json` — exact finite output.
- `tests/test_w8b_ulrf.py` — independent checker/tests; does **not** import
  the producer; re-implements semi-Thue stepping from the JSON table.
- `README.md` — this file.

## The explicit table E1 (summary)

Alphabet `{0,1,2,A,$,Q0,Q1,Q2,Q0i,Q0d,Q0z,Q1d,Q1z}`, seed `Q0 $`.

Branch rules: `Q0 -> 0 Q0i` (label 0), `Q0 -> 1 Q0d` (label 1),
`Q0 -> 2 Q0z` (label 2), `Q1 -> 1 Q1d` (label 1), `Q1 -> 2 Q1z` (label 2),
`Q2 -> 2 Q2` (label 2). Deterministic rules: `Q0i -> Q0 A`,
`Q0d A -> Q1`, `Q0z $ -> Q2 $`, `Q1d A -> Q1`, `Q1z $ -> Q2 $`.

The infinite branch language is `{0^omega} U {0^n 1^n 2^omega : n >= 0}`:
omega-context-free via `{0^omega} = {eps}{0}^omega` and
`{0^n1^n2^omega} = {0^n1^n : n>=0}{2}^omega`, and not omega-regular.
All its branches are ultimately periodic/interpretable as computable; E1 is
a strictness witness for `ULRF_FC` vs `ULRF_CF`, not a positive-rate witness.

## What is checked

1. Table schema: finite alphabet, 11 rules, per-phase branch-label uniqueness,
   seed is a branch phase with the three labels 0,1,2.
2. Branch tree to branch depth `D = 6` (max 8 deterministic steps per phase):
   reachable branch-phase records at depths `0..6` have counts
   `1,2,3,4,5,6,7` and equal the analytic prefix set of the branch language;
   12 dead-end branch histories equal the analytic minimal-bad words with an
   available branch label.
3. Type codes `e(v_w)=1^{2|w|}0 encode(w)` (`0->00,1->01,2->10`) at depth 6
   are injective, prefix-free, round-trip, and have length `4*6+1=25`.
4. Lasso samples: `0^omega`, `2^omega`, and `0^2 1^2 2^omega` simulate to
   branch phases; deterministic phases have exactly one applicable rule and
   no mixed branch/deterministic phases occur.
5. Finite CFG-count checks for `U={0^n1^n}` and the decomposition
   `L = {0^omega} U U.{2}^omega`.

## Commands

```bash
cd experiments/computation_as_spacetime/wave8/W8_B_ulrf
python3 w8b_ulrf.py
python3 -m unittest discover -s tests -v
```

Producer prints `ALL_CHECKS_PASS`, `TABLE_SHA256`, `RESULTS_SHA256`.
Independent checker runs 7 unittest methods.

## Non-claims

- No positive `GA^{forall-inf-exists}` ULRF table is claimed; W7-A O-W7A-1
  remains open. E1 has only ultimately periodic (computable) branches.
- No Kolmogorov complexity, randomness, noncomputability, infinite limit, or
  universality claim is machine-checked.
- No physical, geometric, quantum, selection or agency claim.
- No prior-wave file is modified; no commit.
