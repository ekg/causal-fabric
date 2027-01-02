# W6-B — Positive cofinal / accumulation laboratory

Wave-6 lane W6-B deterministic stdlib laboratory. It produces exact finite-window
diagnostics and finite enumeration checks for the positive cofinal-accumulation theory
and the preprogramming/innovation separation; infinite claims are symbolic in the
companion note.

## Files

- `w6b_cofinal.py` — self-contained stdlib producer, writes `results.json` and
  `results.json.sha256`.
- `results.json` — deterministic output: finite windows for O2/E7/P_fin, finite-datum
  enumeration and completions, toy prefix-machine/Kraft checks, toy `R_c`-tree syntax
  check, separation table, symbolic-claim ledger, sources, checks.
- `results.json.sha256` — SHA-256 of `results.json`.
- `tests/test_w6b.py` — independent stdlib `unittest` suite (recomputes finite facts
  without importing the producer; checks producer determinism and the hash).
- `notes/computation_as_spacetime/wave6/W6-B_cofinal_accumulation.md` — research note.

## Run

```bash
cd experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation
python3 w6b_cofinal.py
python3 -m unittest discover -s tests -v
```

Expected: `all_checks_pass: True`, 10 unittest methods pass.

## Honesty / boundary notes

- Finite windows are exact finite computations **and can mask cofinal obstructions**:
  e.g. the `P_fin` window chain reaches the window top although the global union is not
  a member; on a small O2 window truncation creates spurious inclusions among `A_n`.
  Each such artifact is recorded in `results.json` and in the note.
- No infinite claim is machine-checked. The symbolic results are Theorems 1–8 of the
  note; external arithmetic/randomness facts are cited to primary/lecture sources read
  in this pass (Cholak, Downey, Patey).
- Rooted finite completion: Theorem 5(1) uses the rooted finite completion
  `(E_0, P(E_0))` (or `(E_0, T_0 ∪ {∅})`), since the datum `(E_0,T_0)` itself need not
  contain `∅` and hence need not be rooted. The finite no-infinite-chain checks in
  `results.json` are unaffected.
- The toy prefix-free machine and toy `K_toy` are illustrations of Kraft/closed-tree
  syntax only, not Kolmogorov complexity.
