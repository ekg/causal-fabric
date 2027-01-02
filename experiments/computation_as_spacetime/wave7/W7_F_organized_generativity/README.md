# W7-F lab — finite checks for organized generativity

Deterministic, Python 3 standard library only. This lab supports
`notes/computation_as_spacetime/wave7/W7-F_organized_generativity.md` with exact
finite tree, block-stack, repair-budget and trace-encoding checks. It does
**not** compute Kolmogorov complexity, Martin-Löf randomness, structure
functions, or any infinite limit; those claims are hand proofs with primary
sources in the note.

## Files

- `w7f_lab.py` — producer; writes `results.json`.
- `results.json` — exact finite output (deterministic).
- `tests/test_w7f_lab.py` — independent checker/tests; recomputes from scratch
  without importing `w7f_lab.py` and cross-checks `results.json`.

## What is checked

1. **Toy complement tree.** `S={"00":1,"01":1}`, depth 5: 33 nodes, 34
   configurations, 1 interior dead end `"0"`, 16 depth-5 boundary nodes;
   greedy least-child path stalls at `"0"` (non-total continuation).
2. **Greedy no-go census.** All 676 downward-closed binary trees of depth ≤3
   enumerated; 255 have no interior dead end; the greedy path reaches depth 3
   in all 255 (0 violations).
3. **Block-hardened stack `F_B` finite prefix.** Over the toy tree: 33
   histories/configurations, 96 events, 17 maximal finite configurations;
   persistence holds on every tree edge (`H(σ)⊂H(σa)` and the difference is
   exactly the new 3-copy block); one fresh input bit per step.
4. **Repair budgets.**
   - at most one deletion per block: all 64 patterns repaired;
   - at most two deletions per block: all 343 patterns repaired;
   - full deletion of the latest block: histories for `100` and `101` have the
     same 6-event survivor but different 9-event pristine histories; the local
     survivor-only repair returns only the 6-event prior history and cannot
     restore either target.
5. **Self-delimiting trace encoding.** `e(p)=1^{|p|}0p`; parser recovers all
   prefixes up to length 10; injective; `n`-block concatenation has length
   `n(n+2)`.
6. **Finite separation proxies.** The noise tree and the block-hardened stack
   over the same finite tree have identical node/type/maximal-history/dead-end
   proxies; they differ in local repair availability. The lab cannot compute
   `K`/randomness; the note separates the examples symbolically.

## Commands

```bash
cd experiments/computation_as_spacetime/wave7/W7_F_organized_generativity
python3 w7f_lab.py
python3 -m unittest discover -s tests -v
```

The producer writes `results.json` with `all_checks_pass: true`; the
independent checker passes 8 unit tests.

## Non-claims

- Results are finite truncations/abstractions, not proofs of infinite or
  complexity claims.
- No ULRF, bounded-alphabet, bounded-interface or bounded-volume realization.
- No physical, biological, selection or agency claim.
- No prior-wave file modified; no commit; no staged files.
