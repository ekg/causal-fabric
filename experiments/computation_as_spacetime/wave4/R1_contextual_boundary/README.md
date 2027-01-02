# R1 — Contextual Boundary Lab (Wave 4)

Computation-as-spacetime Wave-4 lab executing the missing R5-style contextual
boundary lane: exact classical definite possibility fabrics, parity/Mermin
contextuality with empty global Boolean section, a finite OCB process-matrix
witness of causal nonseparability, and an exact test of the diagonal
embedding/pinching relation.

All arithmetic is exact over the rationals and Q(sqrt(2)) (SymPy).  No
floating-point decision determines any result.

## Files

- `experiment.py` — self-contained exact experiment; writes `results.json`.
- `tests/test_r1_contextual_boundary.py` — stdlib `unittest` checks (12 tests),
  including recomputation of OCB parity/Mermin values.
- `results.json` — generated exact tables.
- Interpretation, primary-source evidence, and limits:
  `notes/computation_as_spacetime/wave4/R1_contextual_boundary.md`.

## Run (from repo root)

```bash
python3 experiments/computation_as_spacetime/wave4/R1_contextual_boundary/experiment.py
python3 -m unittest experiments/computation_as_spacetime/wave4/R1_contextual_boundary/tests/test_r1_contextual_boundary.py -v
```

`experiment.py` runs in about 3.3 seconds and prints the summary JSON.
The unittest suite passes 12/12.

## What is computed

### 1. Classical definite fabrics and acyclic control

| model | global sections | local sections | pairwise projections agree | minimal obstruction |
|---|---:|---:|---|---:|
| `definite_chain` (downsets of `a<b<c`) | 4 | — | — | none; unique maximal |
| `branching_conflict` (`C={∅,{a},{a,b},{a,c}}`) | 4 | — | — | none; two maximal, b/c conflict |
| `join_tree_acyclic_control` (ABC all distinct, BCD b≠c,c≠d, CDE c≠d,d≠e) | 24 | 6,12,12 | yes | none; GYO acyclic; J1=243, J2=24 |
| `parity_triangle` (x⊕y=0, y⊕z=0, x⊕z=1) | 0 | 2,2,2 | yes | all 3 contexts; GF(2) rank 2, augmented 3 |
| `mermin_square` (3 row + 3 column ternary ±1 contexts, products +1,+1,+1,+1,+1,−1) | 0 | 4,4,4,4,4,4 | yes | all 6 contexts; GF(2) rank 5, augmented 6 |

Additional exact invariants are in `results.json`: `every_local_section_extends`,
local-support box sizes (8 for parity, 512 for Mermin, 243 for join tree vs 24
global sections), hypergraph GYO acyclicity, primal cycle ranks, Mermin
single-variable marginal fullness and two-context occurrence, and all minimal
unsatisfiable context subsets.

### 2. Stochastic parity obstruction on the diagonal sector

The compatible local pair marginals—uniform on `{00,11}` for XY and YZ, and
uniform on `{01,10}` for XZ—have no nonnegative joint distribution.  Exact
linear system: coefficient rank 7, augmented rank 7 (signed realization exists),
one free parameter `t`, but nonnegativity requires `t ≥ 1/2` and `t ≤ 0`.
Thus the empty Boolean section is not repaired by passing to stochastic
diagonal states.

### 3. OCB process matrix and causal-inequality witness

Using OCB (2012) Eqs. (4)–(8):

```
W_OCB = 1/4 [ I + (1/sqrt(2)) ( Z^{A2} Z^{B1} + Z^{A1} X^{B1} Z^{B2} ) ]
```

- Trace = 4 = d_A2 d_B1; Hermitian; exact PSD from anticommuting Hermitian
  unitaries `T1=Z^{A2}Z^{B1}`, `T2=Z^{A1}X^{B1}Z^{B2}`: `(T1+T2)^2=2I`,
  `W_OCB = P_+/2`, `P_+` an 8-dimensional projection.  Eigenvalues: 0 (×8),
  1/2 (×8).
- Expansion in the 4-qubit Pauli product basis has no forbidden OCB
  Hilbert–Schmidt terms; the only nonzero terms are identity, `A2B1`
  (A≼B allowed) and `A1B1B2` (B≼A allowed).  This verifies OCB Eq. (5)
  (`Tr[W(M_A⊗M_B)]=1` for all local CPTP maps), and two CPTP maps are also
  checked directly.
- OCB protocol (Appendix .5, Eqs. (20)–(27)): all 32 outcome probabilities sum
  to 1; `P(x=b|b'=0) = P(y=a|b'=1) = 1/2 + sqrt(2)/4`; therefore
  `p_succ = (2+sqrt(2))/4 = 0.853553... > 3/4`, violating the causal inequality
  by exactly `(sqrt(2)−1)/4`.

### 4. Diagonal pinching / embedding relation

Define on states `E(p)=diag(p)`, `Pi(X)=diag(X)` (computational product pointer
basis); on process matrices `Pi` keeps the diagonal entries.

- `Pi ∘ E = id` on diagonal probability vectors and deterministic histories.
- `Pi` is non-injective: `W_OCB != Pi(W_OCB)` but `Pi(W_OCB)=Pi(Pi(W_OCB))`.
- `Pi(W_OCB) = 1/4 [ I + (1/sqrt(2)) Z^{A2} Z^{B1} ]`, diagonal, trace 4,
  valid process, and its only non-identity term is `A2B1`, i.e. it lies in the
  causally ordered cone A≼B.  Under the same protocol its game value drops to
  `P(x=b|b'=0) = 1/2`, `P(y=a|b'=1) = 1/2+sqrt(2)/4`, so
  `p_succ = (4+sqrt(2))/8 = 0.676777... ≤ 3/4`: causal nonseparability is
  forgotten and the diagonal shadow no longer violates the causal inequality.
- `Pi` is not functorial under channel composition: with `H=(X+Z)/sqrt(2)` and
  `rho=|0><0|`, `Pi(H H rho H H)=|0><0|` but `Pi(H Pi(H rho H) H)=I/2`.

Boundary statement: the diagonal embedding `E` has nonempty global sections as
its domain (4, 4, 24 sections for the classical controls; 0 for parity/Mermin).
Contextual models lie outside its image; a global operator `W_OCB` exists while
its diagonal shadow is a causally ordered classical process.  Axis A (empty
Boolean global section) and Axis B (no definite-order decomposition) remain
distinct.

## Primary literature

- O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal
  order," *Nature Communications* **3**, 1092 (2012); arXiv:1105.4464v3.
  Read HTML: Eqs. (1)–(8), Appendix §.3 allowed terms, §.5 protocol
  Eqs. (20)–(27), §.6 classical limit.  URL: https://arxiv.org/abs/1105.4464
- N. D. Mermin, "Simple unified form for the major no-hidden-variables
  theorems," *Physical Review Letters* **65**(27), 3373–3376 (1990);
  DOI 10.1103/PhysRevLett.65.3373.  Read full PDF: Peres–Mermin nine-operator
  construction, Eqs. (4), pp. 3374–3375 (six product constraints, product of
  left sides +1, right sides −1).  URL:
  https://cpb-us-e1.wpmucdn.com/blog.umd.edu/dist/0/196/files/2015/10/Mermin1990-2jvtdbh.pdf
- S. Abramsky, A. Brandenburger, "The sheaf-theoretic structure of non-locality
  and contextuality," *New Journal of Physics* **13**, 113036 (2011);
  arXiv:1102.0264v7; abstract read this pass, primary sections inherited from
  Wave-2 L4/T4 (global sections / contextuality, Theorem 8.1).
- Wave-2 L4 (`experiments/computation_as_spacetime/wave2/L4_compatibility/`):
  parity-triangle stochastic obstruction and join-tree closure profile
  cross-checked exactly.
- Wave-3 T8 Proposition 1 (diagonal retraction, pinching, non-functoriality
  qualification) is the internal formulation tested here.

No novelty is claimed for these standard finite objects or for the pinching
retraction; this lab supplies exact computation, tests, and the explicit
embedding-boundary separation.
