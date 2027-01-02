# W6-D lab — finite checks for conflict-robust generativity and presentability

Deterministic, Python 3 standard library only. This lab supports
`notes/computation_as_spacetime/wave6/W6-D_conflict_generativity.md` with exact
finite combinatorial and syntactic checks. It does **not** compute Kolmogorov
complexity, Martin-Löf randomness, or any infinite limit; those claims are hand
proofs with primary sources in the note.

## Files

- `w6d_lab.py` — producer; writes `results.json`.
- `results.json` — exact finite output (deterministic).
- `tests/test_w6d_lab.py` — independent checker/tests; does not import
  `w6d_lab.py` and recomputes the finite facts from scratch.

## What is checked

1. **Tree-fabric census.** Events, configurations, maximal histories,
   prime multiplicity `β`, literal and hereditary minimal non-faces, `ρ` on:
   full binary tree depth 3; singleton chain depth 3; comb tree depth 3;
   a truncated complement-of-c.e.-open tree depth 4; and the Winskel
   disjunctive-cause example (`β(2)=2`).
2. **Complement-tree construction.** For finite c.e.-open specifications
   `S` with enumeration stages, checks downward closure and
   `[T] = 2^ω \ U` on finite depth windows, exact rational complement
   measures, and the dead-end phenomenon (a node can be in `T` while both
   children are excluded by late-discovered prefixes in `S`).
3. **Trace encoding.** Checks the self-delimiting encoding
   `e(p)=1^{|p|}0p` and the `n`-block concatenation
   `T_n=e(p↾1)…e(p↾n)` for all prefixes up to length 10: parser recovers
   all prefixes, last prefix recovered, injectivity at each level, and
   length `n(n+2)`. Indexing note: the note's D4 defines
   `T_n=e(t_0)#…#e(t_n)` with `t_i=v_{p↾(i+1)}`, i.e. `n+1` blocks
   encoding `p↾(n+1)`, with exact identity `K(T_n)=K(p↾(n+1))+O(1)`;
   the lab's `n`-block string is the corresponding `p↾n` truncation
   (and the identity becomes `K(T_n)=K(p↾n)+O(1)` after reindexing the
   trace to the empty root table). See W6-D §1.2/§2.1/§9.3.
4. **Dead-end / greedy-path finite lemma.** Enumerates all 676
   downward-closed binary trees of depth ≤3; verifies that the greedy
   leftmost path exists in all 255 trees with no dead ends.
5. **Normal-form lemma.** All 15 set partitions of a 4-element set; checks
   `nf(c)=min` equivalent code satisfies `nf(c)~c` and
   `c~c' ⇔ nf(c)=nf(c')`.
6. **Interval-parity core of Becher–Grigorieff Theorem 7.6.** Finite-horizon
   check (15 prefix nodes, 14 steps) of the interval parity/order/gap
   invariants on a mock `R` and mock monotone `α'`.

## Commands

```bash
cd experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity
python3 w6d_lab.py
python3 -m unittest discover -s tests -v
```

Producer writes `results.json`; independent checker runs 11 unit tests.

## Non-claims

- Results are finite truncations/abstractions, not proofs of infinite claims.
- Truncated trees count depth-boundary leaves as leaves of the finite tree;
  true interior dead ends are reported separately in `complement_construction`.
- No 3D/geometry, quantum, physical, selection or agency claim.
- No prior-wave file is modified; no commit.
