# Round-20 lane `round20_solver`

Owner `round20-solver`, prefix `R20SOLV-`. Baseline commit `2fa96cc`.
Independent brute-force exact solver for declared small finite deterministic
acyclic message networks.  The solver enumerates normalized message functions
`m_e: X -> {0,..,q-1}` (`q <= cap`) and checks local-gate/output factorization
by pointwise function factorization; it does **not** import sibling lanes or
call the Round-19 production partition-enumeration solver.  All arithmetic is
exact `int`/`Fraction`; no floats, RNG, clock, third-party libraries or sibling
imports occur in owned modules.

Run:

```bash
python3 -m experiments.round20_solver.run_all
python3 -m pytest -q tests/test_round20_solver.py
```

## 1. Solver API

`solve(network, max_assignment_space=1_000_000)` accepts:

```
n, boundary_inputs {name: [values length n]},
edges [{id, cap, copy_of}], sources [{edge, available}],
vertices [{id, in, out}], outputs [{id, in, F}]
```

Semantics match the Round-19 BRIEF single-input deterministic model: source
messages factor through the joint available boundary inputs (empty available
inputs force a constant message); each vertex outgoing message factors through
the joint incoming messages; each output `F` factors through the joint incoming
messages; `copy_of` forces equal message and shares one root cost; caps bound
`|image(m_e)|`.  Cost coordinates reported are `total_classes_root_edges`,
`total_communication_bit_ceiling`, `max_edge_classes`,
`total_classes_all_edges`, `root_edge_count`, `total_edge_count`, plus
`root_product` and `all_edges_product`.  The minimization key is
`(total_classes_root_edges, total_communication_bit_ceiling,
max_edge_classes, canonical_assignment_tuple)`.

Messages are image-normalized surjective functions.  This is exhaustive up to
alphabet renaming: every finite map has a unique first-occurrence normalized
representative with the same kernel and class count, and all constraints are
kernel/class-count properties.  `solution_count` counts distinct canonical
kernel tuples, so it is comparable with Round-19 partition assignment counts;
`feasible_assignments` additionally records raw normalized-function labelings.

## 2. Witnesses and independently checkable negatives

For every feasible result the solver returns explicit edge maps, source tables,
vertex outgoing-gate tables and output decoder tables, and runs
`verify_witness` (independent pointwise checks over all `x in X`, including
copy equality and cap checks).  Every infeasible result returns an exhaustive
negative certificate: per-group effective cap, unfiltered and source-filtered
candidate counts, search statistics, the normalization lemma, and the result of
`plain_product_feasible`, a separate no-pruning product enumeration over the
same domains confirming zero feasible assignments.  All 7 infeasible
representative cases pass this independent plain check; all 8 feasible cases
pass witness verification (check `explicit_witnesses_and_checkable_negatives`).

## 3. Comparison with Round-19 solvers

Reference snapshots are transcribed into `sections.py` from baseline commit
`2fa96cc` committed JSON, with source paths and SHA-256:
`round19_foundation/data/results.json`
(`5bc39f3f...`) and `round19_gap/data/results.json` (`e7bcd640...`).  No sibling
import is used.

* **15 Round-19 foundation representative instances:** all 15 agree on
  feasibility, canonical solution count and all six `min_cost` coordinates
  (15/15; 0 disagreements).
* **6 Round-19 gap declared small cases:** `chain_L1`, `chain_L2`,
  `tree_2leaves`, minimal 3-edge structural counterexample, pairwise `(4,2)`
  and `(4,3)` all agree on product cost and (where recorded) canonical solution
  counts (6/6; 0 disagreements).  Example: minimal structural counterexample
  both give product 8 and 1039 canonical feasible assignments.
* **Uncompared / unknown caps (not disagreements):** `(4,4)` and `(4,7)` G*
  (candidate function space `75^4 = 31,640,625` and `75^7`, above the
  `1,000,000` cap), `round19_gap` `diamond_identity_kernel` n=4 (`75^4`),
  512-network census (`512·75^3 = 215,625,000`), n=5/6 pairwise rows, and the
  foundation 95-case cross-check (snapshot has aggregate 95/95 only, no
  per-instance rows).  These are reported explicitly; no claim of disagreement.

## 4. Metamorphic tests

All recorded in `metamorphic_tests` and passing:

* **Relabeling** of input domain `X` leaves feasibility, `min_cost`,
  `solution_count`, `root_product` and `all_edges_product` invariant (6 cases).
* **Adding an unconstrained message edge** (cap 2, source on identity input):
  feasibility and root/all-edge product unchanged; `total_classes_root_edges`,
  `total_classes_all_edges`, `root_edge_count`, `total_edge_count` increase by
  1; `solution_count` multiplies by the number of distinct kernels `q <= cap`
  (e.g. 4 for `n=3,cap=2`).
* **Cap relaxation** (componentwise larger cap): infeasible cases become
  feasible (`broadcast cap2→3`, `direct cap2→3`, `chain (1,2)→(2,2)`,
  `two_index cap1→2`); feasible case keeps feasibility, nonincreasing product
  and nondecreasing `solution_count` (`direct n4 cap2→4`).
* **Adding an optional message input** at a vertex relaxes local
  factorization: an infeasible chain becomes feasible with verified witness;
  for a feasible chain product is nonincreasing and `solution_count`
  nondecreasing.
* **Adding an output constraint** shrinks the feasible set: feasible example
  product increases (`2→3`) and solution count decreases; infeasible example
  stays infeasible.
* **Zero-charge fanout copy**: redirecting consumers to a `copy_of` edge keeps
  feasibility, root product, root class/bit costs and solution count, adds one
  edge, and multiplies all-edges product by the root class count.

## 5. Identical partitions, constants, repeated labels, repeated discrete, fanout

* Pairwise identity output on `n=4` with two cap-2 edges: solver finds exactly
  the 6 ordered balanced-binary orthogonal pairs (product 4); identical
  non-discrete partitions fail because `meet(p,p)=p` is not discrete.
* Repeated discrete partitions are legal: forcing both edges to identity
  (`F=id` on each edge plus pair output) gives feasible product 16, root class
  total 8, solution count 1, best relations both `[0,1,2,3]`; one edge repeated
  in an output input list `["e0","e0"]` with identity `F` is feasible with cap 4
  (solution count 1) and infeasible with cap 2.
* Constants `q=1`: `n=3`, caps `(1,3)`, identity output gives feasible product
  3, root class total 4, solution count 1.
* Repeated labels/relabelings: raw `(1,1,0,0)` canonicalizes to `(0,0,1,1)`;
  15 distinct kernels for cap 4; solution counts canonicalize so alphabet
  relabelings do not inflate counts.
* Fanout: broadcast two-output networks, separate-edge fanout, and copy-edge
  fanout are all exercised; witness decoding tables are built for every output.

## 6. Caps and limits

Declared cap: `max_assignment_space = 1,000,000`; plain no-pruning check cap
`200,000`.  Finite brute-force certificates cover only declared small networks;
larger Round-19 cases listed above are left uncompared.  The solver is a small
independent oracle, not a production solver for large `n` or `m`.
