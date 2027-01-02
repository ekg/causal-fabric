# W10-J — Fresh-alternative finite lab

Deterministic stdlib lab for the W10-J note
`notes/computation_as_spacetime/wave10/W10-J_fresh_alternative.md`.

## Declared specialization

Finite well-founded causal fabrics over two labels `{0,1}` with a finite local
rule basis `{const, copy, not, and, or}`.  Nodes are events; edges are immediate
causal-predecessor relations; a `const` rule marks a **supplied** event (the
spectator support in this finite presentation class).  Evaluation is by
topological recursion; every topological order is checked to give the same
labels.  This is a declared finite specialization, not a foundational axiom of
the program.

## Files

- `w10j_lab.py` — enumerates truth tables, minimum depths, 3-node presentations,
  presentation-swap witness, syntactic-vs-semantic chain, repair witness;
  writes `results.json` with a canonical SHA-256 digest.
- `independent_check.py` — from-scratch recomputation, does not import the lab;
  38 checks including digest match.
- `test_w10j.py` — 6 stdlib unittest tests.

## Exact commands and observed results

```bash
python3 w10j_lab.py
python3 independent_check.py
python3 -m unittest -v test_w10j.py
```

Observed (deterministic; `results.json` digest
`e91273b2f50725119c68ca1a9cf14eee7ec2b1bb6de2515d9c4f0de39436f0aa`):

- `b=1`: 4 roles, max minimum fan-in-2 depth 2.
- `b=2`: 16 roles, 0 missing, max minimum depth 3; 2 constants, 4 functions of
  one variable only each, **10** functions genuinely depending on both supplied
  bits.
- `b=3`: 256 roles, max minimum depth 5.
- 3-node DAGs respecting order `0<1<2`: 216 presentations, 64 distinct completed
  labelled fabrics; all topological-order evaluations agree.  Minimum supplied
  support distribution across the 64 completed fabrics is `{1: 24, 2: 32, 3: 8}`,
  which equals 8 labellings times the 3/4/1 graphs with 1/2/3 causal sources.
- Presentation swap: the completed chain `0->1->2` with labels `(0,1,0)` has a
  presentation with one supplied event (`const 0; not 0; not 1`) and one with
  three (`const 0; const 1; const 0`).  Minimum support is 1.
- Syntactic vs semantic: a 4-event chain from one supplied bit in the
  `{copy, not}` basis has 4 events but only 2 distinct role functions.
- Repair: two fabrics with identical surviving data after damage to node 1's
  rule have targets 1 and 0; no replacement rule from the basis matches both,
  so no uniform deterministic repair exists.  The recomputation positive
  control succeeds.

## Limits

Finite two-label DAG specialization only; the minimum-depth computation uses
the declared fan-in-2 basis with no free constants; the minimum-support result
is for the declared rule basis and freely chosen presentations, not a
machine-independent Kolmogorov-complexity measure; the repair witness models
deterministic repair strategies as functions of the declared surviving data.
No physical, geometric, probabilistic or quantum claim is made.
