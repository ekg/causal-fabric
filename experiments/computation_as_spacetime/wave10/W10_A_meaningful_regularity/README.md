# W10-A lab — typed meaningful regularity on a non-monotone turnover fabric

Deterministic stdlib-only finite lab for `notes/computation_as_spacetime/wave10/W10-A_meaningful_regularity.md`.

## What is checked exactly

- **Declared finite design class `D_8` on 8-bit codes** (391 models: all-strings, simple zero/alternating prefix patterns at declared cost 2, literal cylinder models of 1–2 coordinates at cost k+2, half-duplication at cost 1, singletons at cost 10). Model costs are declared description lengths, **not** computed Kolmogorov complexities.
- **Structured family** `0000 + r` (16 tails): typed content specificity 4 and naive meaningful information 4 at budget `α=2`.
- **Raw proxy** `10110110`: typed specificity 0 and naive meaningful information 0 at `α=2`; 120/256 strings have no model of cost ≤2 other than the all-strings model.
- **Duplication padding attack**: every duplicated 4-bit word `u+u` has naive meaningful information 4 at `α=1` (the cost-1 duplication model), while its typed content-projected specificity on the 4 content coordinates is 0. All 16 words.
- **Gadget attachment invariance**: for all 256 8-bit strings, gadget lengths 1 (parity) and 2 (parity + half-parity xor), budgets `α=0..4` (2560 comparisons), the typed specificity of the content coordinates is unchanged when the fixed gadget decoder is added (one-bit design-cost shift for the lift). Naive meaningful information increases by exactly `g` for every raw string (padding attack).
- **Preprogrammed tower** `00000000`: at singleton budget 10, design residual `h=0`, specificity 8 → fails the residual-freedom clause.
- **Non-monotone turnover carrier** over `T_struct = {ε, 00, 0000, 0001, 0010, 0011}`: 8 types, 10 rules (5 split 1→2, 5 joint 2→1), 4 branches, live counts `1,2,1,2,1`, lane one-token incomparability, no proper-submultiset module producer, 5 nonroot modules with unique producers, 64/64 two-stage 2-of-3 parity repair patterns restored, full-stage-deletion ambiguity (1 survivor class, 4 targets, no deterministic record-only repair).

## What is NOT checked

No Kolmogorov complexity, Martin–Löf randomness, infinite branches, limiting rates, or conditional complexity of residuals is computed. Those claims are symbolic/hand proofs in the note with primary-source citations. The finite design class is a declared finite specialization, not the full algorithmic-statistics model class.

## Commands

```bash
cd experiments/computation_as_spacetime/wave10/W10_A_meaningful_regularity
python3 meaningful_lab.py results.json
python3 check_meaningful.py results.json
python3 -m unittest discover -s tests -v
```

Observed: producer `22/22` checks pass; independent checker `INDEPENDENT CHECK PASSED (24 checks)`; `7` unittests OK.

`results.json` SHA-256 (after last run): `8a9c8fe79bcabc865e5b44cefb822638e986635d4620334f7d92e83a80a5f405`.
