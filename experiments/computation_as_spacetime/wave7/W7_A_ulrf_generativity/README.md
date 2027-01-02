# W7-A lab — finite checks for uniform finite local-rule (ULRF) generativity

Deterministic, Python 3 standard library only. This lab supports
`notes/computation_as_spacetime/wave7/W7-A_ulrf_generativity.md`.

It checks finite combinatorial, syntactic and finite-prefix facts. It does
**not** compute Kolmogorov complexity, Martin–Löf randomness, any infinite
limit, or the universality of a finite local-rule table; all infinite and
computability claims in the note are hand proofs with primary sources.

## Files

- `w7a_ulrf.py` — deterministic producer; writes `results.json`.
- `results.json` — exact finite output.
- `tests/test_w7a_ulrf.py` — independent checker/tests; does **not** import
  `w7a_ulrf.py` and recomputes the finite facts from scratch.
- `README.md` — this file.

## What is checked

1. **Explicit C4 semi-Thue ULRF.** Alphabet `{B,0,1}`, seed `B`, two uniform
   branch rules `B -> 0B` and `B -> 1B`. Enumerates the finite derivation tree
   to depth 8: `2^d` histories at depth `d` (256 leaves), no dead ends, every
   word is `bits + B`, the full binary shift appears at depth 8, the zero
   branch `0^omega` exists, and the self-delimiting type codes
   `e(w)=1^{|w|}0w` are injective, prefix-free, decode correctly and have
   length `2n+1`.
2. **Finite-control / bounded-volume graphs.** Enumerates all labelled graphs
   with 1 state (4 start-graphs) and 2 states (512 start-graphs) over branch
   labels `{0,1}`. For every nonempty infinite-path set, independently finds a
   lasso `u v^omega` and verifies it by simulation: 3/4 and 474/512 nonempty,
   all with verified lassos (max lasso length 1 and 2). Also records the
   one-state two-loop graph: all 32 length-5 words are paths, `0^omega` is an
   infinite run, and the lasso is the one-edge cycle `0` — so uncountably many
   histories are compatible with a computable periodic history.
3. **Bounded static-port type space.** Computes `N_m = sum_{j<=m} q^j` and the
   bound `2^{N_m^2}` for `(q,m) = (2,1),(2,2),(3,1),(3,2),(4,1)`. For
   `(q,m)=(2,1)` exactly enumerates all `2^9 = 512` behaviour relations and
   computes the longest inclusion chain: `10 = 9+1 = N_m^2+1`.
4. **Kraft / bad-antichain counting.** Enumerates all 677 prefix-free sets
   ("antichains") of strings of length at most 3 (counts by size
   `1,15,71,166,207,146,58,12,1`), verifies Kraft sum `<= 1` (maximum exactly
   `1`), and verifies the termwise bound `sum_{d in D} 2^{-(|d|+c+1)} <=
   2^{-c}` for `c=1,2,3` used for the measure of the minimal bad-prefix
   antichain. Reports conservative `R_c` lower measures `1-2^{-c}`.
5. **TM -> semi-Thue compilation lemma (sample).** Compiles a one-state
   bit-flip scanner (halting on blank) to 8 length-bounded semi-Thue rules
   (LHS <= 2, RHS <= 3) and checks 25 configurations / 16 TM steps: exactly
   one semi-Thue redex on every nonhalting valid configuration, zero redexes
   at halting configurations, one-step correspondence with the TM, and the
   expected bit-flipped outputs. This verifies the compilation mechanism on a
   sample; it is not a universal-machine table.
6. **Toy `K_s` / `T_c` prefix tree.** A toy prefix-free machine (8 descriptions
   of length 3 with 8 distinct length-4 outputs) computes `K_s` and finite
   trees `T_c` (depth <= 4) for `c=0,1,2`: `K_s` monotone in `s`, `T_c`
   downward closed and monotone in `c`; at `c=0`, `T_c` has 23 words and dead
   ends `000,001,010,011`; at `c=1,2`, it is full to depth 4. This is a syntax
   check of the `T_c` definition, not a universal machine.

## Commands

```bash
cd experiments/computation_as_spacetime/wave7/W7_A_ulrf_generativity
python3 w7a_ulrf.py
python3 -m unittest discover -s tests -v
```

Producer writes `results.json` and prints `RESULTS_SHA256` and
`ALL_CHECKS_PASS True`. Independent checker runs 7 unittest methods.

## Non-claims

- No Kolmogorov complexity, randomness, infinite limit, or universality claim
  is machine-checked.
- The sample TM and toy `K_s` machine are illustrations, not the `T_1`
  verifier.
- No verified finite local-rule table for `GA^{forall-inf-exists}` is claimed.
- No physical, geometric, quantum, selection or agency claim.
- No prior-wave file is modified; no commit.
