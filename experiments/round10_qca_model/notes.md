# Round-10 lane W1 `qca-model` — canonical QCA model and bridge dictionary

Owner: `round10-qca-model` (`experiments/round10_qca_model/`,
`tests/test_round10_qca_model.py`).  Status labels used: **proved**,
**independently reproduced**, **numerically supported**, **conjectural**,
**refuted**.  This is a scoping/model milestone: it defines the Round-10 QCA
model, its exact finite reference primitives, its executable bridge to Round
1–9 CA primitives, and its axiom/assumption census.  **No continuum theorem,
no Lorentz/Poincaré claim, no physical constant and no experimental prediction
is made here.**  All finite checks below are exact over the Gaussian rationals
`Q(i)` (or exact formal Laurent polynomials in `z=e^{ik}` over `Q(i)`); there
is no floating-point evidence in this lane.

## 1. Two declared model sectors (do not conflate)

A Round-10 model is declared by `(H, Λ, boundary, dynamics, arithmetic,
continuum parameters, dispersion convention)`.  Because a general
tensor-product QCA does not have a single `d x d` Bloch symbol, this lane
**separates two model sectors explicitly**:

### 1.1 TP-QCA — tensor-product local QCA

* Local dimension `d`, lattice `Λ = ring Z_N` or `open block {0..N-1}`;
  Hilbert space `(C^d)^{⊗N}`; global basis index `Σ_j a_j d^j` (site 0 least
  significant).
* Dynamics: finite-depth local circuit with declared layers; each layer is a
  list of gates on pairwise-disjoint site sets, each gate a
  `d^k x d^k` matrix over `Q(i)`.  `LocalCircuit` rejects overlapping gates,
  wrong gate shapes, and out-of-range sites.
* Light-cone radius: maximum lattice diameter of a layer gate; exact
  Heisenberg support propagation iterates gates in reverse layer order.
* Heisenberg action: exact operator conjugation `U† O U`, exact Pauli
  decomposition `O = Σ c_P P` for `d=2` via `c_P = Tr(P O)/2^n`.
* Tensor/path-sum semantics: initial product state and final product
  projection; direct statevector amplitude equals the literal spacetime
  path sum over configurations `x_0,...,x_T` (and a dynamic-programming path
  sum) for small declared circuits.
* Reduced states: exact partial trace; for pure states an exact Gram witness
  `ρ_keep = V V†` proves positivity; Hermiticity and `Tr ρ = 1` are checked
  exactly.

### 1.2 SI-QCA — shift-invariant local-rule / Bloch QCA

* Single-cell local degree of freedom `C^d` on lattice `Z` or ring `Z_N`;
  Hilbert space `C^{|Λ|} ⊗ C^d` (the single-cell/single-particle sector used
  for dispersion).  Ring basis index `j*d + alpha` (site-major).
* One-step unitary with finite kernel
  `(U ψ)_{j,β} = Σ_{m,α} A_m[β,α] ψ_{j+m,α}` and Fourier symbol
  `U(k) = Σ_m A_m z^m`, `z = exp(i k)`, a `d x d` matrix of Laurent
  polynomials over `Q(i)`.  A conditional shift right by `s` acts as `z^{-s}`.
* Exact unitarity of the symbol is the Laurent-polynomial identity
  `U(z)^* U(z) = I` where `*` maps `z → z^{-1}` and conjugates coefficients.
* Lattice boundary declarations: ring periodic (unitary whenever symbol is
  unitary); open block zero-padded truncation (declared **non-unitary in
  general**, see §3.3); infinite line is symbolic via the kernel/symbol.
* Finite-depth local circuits of coin (`local`) and conditional-shift layers
  build SI-QCA rules; kernel radius = max `|m|` with nonzero `A_m`.
* Dispersion convention: symbol eigenvalues are `exp(-i ω(k) τ)` with declared
  branch/band; eigenvalues are exact at roots of unity in `Q(i)` for declared
  examples.

### 1.3 Why both sectors are necessary

* qca-dirac / sr-continuum-limit need a `d x d` Bloch symbol with exact
  eigenvalues (SI-QCA).
* qca-nosignal / qm-hilbert-born need product-state amplitudes, partial
  traces and commutators of local observables on `(C^d)^{⊗N}` (TP-QCA).
* The only bridge stated here is explicit: an invertible `GF(2)`-linear
  classical CA step is a permutation unitary on `N` qubits (TP-QCA), and its
  one-excitation subspace (when declared) is a scalar `d=1` SI-QCA walk.
  No general TP-QCA is claimed to have an SI-QCA symbol.

## 2. Exact arithmetic and conventions

* `QI = (re, im)` with `Fraction` components; exact field `Q(i)`.
* `LaurentPoly` is a finite dict `{exponent: QI}`; multiplication, addition,
  adjoint (`z -> z^{-1}` and coefficient conjugation) and evaluation at
  `z ∈ {1, -1, i, -i}` are exact.
* Classical CA convention retained for bridge checks:
  `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* Exactness labels: every finite check in `data/results.json` is exact.  There
  are no numerical-tolerance claims in this lane.  Bounded finite checks never
  prove continuum/asymptotic statements.

## 3. Theorems / lemmas / obstructions (exact finite certificates)

### 3.1 Exact unitarity (`proved` on declared instances)

All declared gates are exact unitaries: `I2, X, Y, Z, S`, rational rotation
`[[3/5,4/5],[-4/5,3/5]]`, complex coin `[[3/5,4i/5],[4i/5,3/5]]`, CNOT, SWAP,
CZ, controlled-`i` phase, and a `d=4` block-diagonal coin.  Finite circuits on
`N=3` ring and `N=2` open block are exact unitaries.  The rational and complex
coin-walk symbols satisfy the Laurent-polynomial identity `U^* U = I` exactly,
and their `N=4` ring unitaries are exact unitaries.  Evidence:
`data/results.json` `exact_checks.unitarity` (14 checks, 0 failures) and
`exact_checks.symbol` (7 checks, 0 failures).

### 3.2 Symbol ↔ ring plane-wave agreement and exact eigenvalues (`proved` finite)

For the rational and complex coin walks (coin then conditional shift `+1/-1`),
the `N=4` ring unitary agrees with the Laurent symbol on every plane wave
`ψ_j = z^j v_α` for `z ∈ {1, -1, i, -i}` and every component: 64 exact
comparisons per rule, 0 failures.  For the rational walk,
`U(z) = diag(z^{-1}, z) C`, and at the fourth roots the exact eigenvalues in
`Q(i)` are:

| `z` | eigenvalues |
|---|---|
| `1` | `3/5 ± 4i/5` |
| `-1` | `-3/5 ± 4i/5` |
| `i` | `±i` |
| `-i` | `±i` |

Each pair satisfies the exact characteristic polynomial and has 1-dimensional
eigenspaces; evaluated matrices are unitary with `|det|^2 = 1`.  This is a
finite exact symbol check, not a dispersion/continuum theorem.

### 3.3 Obstruction: zero-padded open-block truncation is not unitary (`proved` finite witness)

For the rational coin walk, the zero-padded open-block matrix on `N=3` is not
unitary: `open_block_zero_padded_N3_is_unitary = false` in
`exact_checks.symbol`.  Consequence: shift-invariant kernel rules on an open
block require a separately declared boundary construction (e.g. a finite-depth
local circuit with gates inside the block, or a reflective/absorbing boundary
with explicit dilation); silently truncating a periodic symbol is not a
unitary open-block QCA.

### 3.4 Path-sum vs direct circuit amplitude equality (`proved` finite)

Literal enumeration over all spacetime configurations `x_0,...,x_T`
(`explicit_path_sum_amplitude`) equals the dynamic-programming path sum and
the direct statevector amplitude exactly:

* `N=2` open, depth 2: 64 paths, amplitude `-7/50`.
* `N=3` ring, depth 2: 512 paths, amplitude `21/100 + (168/625)i`.

### 3.5 Reduced-state positivity/normalization (`proved` finite)

For a normalized exact pure state produced by a `N=3` ring circuit from
`|000>`, partial traces onto sites `[0]` and `[0,1]` are Hermitian, have exact
trace `1`, satisfy the exact Gram factorization `ρ_keep = V V†` (positive
semidefinite witness), with exact Schmidt rank 2 and exact purities
`376513/390625` and `196513/390625`.  A local unitary on the complement leaves
the reduced state on site 0 exactly invariant (model-level no-signaling sanity,
not the general no-signaling theorem).  Evidence:
`exact_checks.reduced_state` (3 checks, 0 failures).

### 3.6 Light-cone and Heisenberg support sanity (`proved` finite)

For the `N=4` open circuit `CNOT(0,1)` then `CNOT(1,2)` with light-cone radius
1, the combinatorial support trace is `[0] → [0,1] → [0,1,2]`; the exact
Heisenberg support of `X_0` after two steps is `[0,2]` (it cancels site 1),
which is contained in the radius-2 ball; `[O_0, Z_3] = 0` exactly at spacelike
separation.  The combinatorial trace is an over-approximation of the exact
operator support; containment, not equality, is the light-cone statement.  For
the SI-QCA rational coin walk on `N=7` ring, the support of a localized
position state after `t=0,1,2` is `[0]`, `[1,6]`, `[0,2,5]`, contained in the
radius-`t` ball.  Evidence: `exact_checks.light_cone` (2 checks, 0 failures).

## 4. Executable bridge dictionary to Round 1–9 primitives

`core.BRIDGE_DICTIONARY` contains 9 entries (`BR-01`…`BR-09`) with explicit
qualifications; `core.bridge_checks()` executes exact checks (8 check groups,
0 failures):

| ID | Round-9/earlier primitive | QCA notion | Exact bridge check |
|---|---|---|---|
| BR-01 | boundary transducer / behavioral quotient | reduced boundary state + local boundary observable algebra | state/reduced-state semantics and observable support; non-bijective CA qualification `HQ-BRIDGE-1` |
| BR-02 | monoid composition / temporal cascade / coarse-graining / frame shift | circuit product, `U^T`, blocking, translation `T` | translation covariance of SI rule on `N=4` |
| BR-03 | structural/GF(2) causal cones | Heisenberg support within radius ball; commuting spacelike observables | `N=4` open support and exact commutator |
| BR-04 | additive GF(2) CA linear part + Frobenius `A^{2^k}=aL^{2^k}+bI+cR^{2^k}` | invertible linear permutation QCA `U_A|x>=|Ax>`; symplectic map `(A^{-1},A^T)`; `U_{A^{2^k}}` | 160 Frobenius matrix checks (`a,b,c∈{0,1}`, `N=3..6`, `k=0..4`); Rule 170 `N=3` and Rule 150 `N=4` permutation unitaries; exact Pauli images for Rule 170 |
| BR-05 | graph tensor `T_F`, matroid connectivity | graph-code stabilizer state; flattening rank = `2^{λ}` = MPO bond dimension | 12 party cuts for Rules 90/102/150/170 on `N=3`: all `λ=2`, flattening rank 4 |
| BR-06 | stabilizer normal forms / MPO bond dimension | Pauli/Clifford Heisenberg, Lagrangian graph-state stabilizers, operator Schmidt rank | 4 graph codes: 6 isotropic generators, rank 6 = 2N (Lagrangian); CNOT operator Schmidt rank 2, SWAP rank 4 |
| BR-07 | Round-9 moving objects | localized translation-covariant SI mode/wavepacket; classical pattern velocity vs group velocity separated | translation covariance and finite-radius support; velocity equivalence explicitly **not** assumed |
| BR-08 | finite-horizon observability rank `r(w,T)` | GF(2) observable span / Heisenberg edge observables | 384 exact checks (`(a,b,c)∈{0,1}^3`, `w=1..8`, `T=0..5`) match `min(w,1/2)`, `min(w,T+2)`, `min(w,2T+2)` |
| BR-09 | separated cost tuple | separate QCA resources (d, bond dim, depth, radius, gate count, symbol degree, ports); no scalar complexity | definitional, kept separate |

## 5. Axiom/assumption census and Round-10 hypotheses

`core.HYPOTHESES` defines 12 named hypotheses (`HQ-ARITH-1`, `HQ-QCA-1`–`HQ-QCA-5`,
`HQ-QM-1`, `HQ-QM-2`, `HQ-SR-1`, `HQ-BRIDGE-1`, `HQ-BRIDGE-2`,
`HQ-MODEL-1`) that sibling lanes should cite.  `core.AXIOM_CENSUS` separates
10 assumed axioms (complex Hilbert space/tensor product, Born/measurement,
unitarity, finite-depth locality, exact arithmetic declaration, continuum
smoothness/scaling, frame/boost covariance, classical→quantum embedding
restrictions, observer/boundary access, model units) from 6 items derived or
certified in this lane (exact unitarity, finite-circuit cone containment,
Laurent symbol/ring agreement, path-sum equality, reduced-state Gram
positivity, GF(2)/stabilizer/MPO bridge instances).

Key separation for later lanes:

* **Assumed (not derived):** complex `C^d` factors and tensor product,
  Born rule and measurement update, unitary dynamics, continuum limit
  smoothness/analyticity, exact Lorentz/boost covariance, physical meaning of
  units.
* **Derived/certified here only:** finite exact unitarity, finite-circuit
  support containment, symbol Laurent structure and finite-root eigenvalue
  certificates, finite path-sum equivalence, finite reduced-state positivity
  and normalization, and finite GF(2)/matroid/stabilizer/MPO bridge checks.
* **Explicitly rejected overclaim:** a general TP-QCA has no single `d×d`
  Bloch symbol; treating the SI-QCA symbol as a tensor-product lattice
  transformation is not justified.

## 6. Evidence in `data/results.json`

Totals (all deterministic exact, zero failures):

* unitarity 14 checks, symbol 7, path-sum 2 (64 and 512 paths), reduced-state
  3, light-cone 2, Heisenberg basis action 16 (all 16 Pauli strings on `N=2`),
  bridge 8 check groups (including 160 Frobenius, 384 observability-rank, 12
  graph-tensor cuts, 4 Lagrangian stabilizer checks, CNOT/SWAP MPO ranks).
* Model metadata: 9 bridge dictionary entries, 10 assumed axioms, 6 derived
  entries, 12 named hypotheses.

Reproduce from repository root:

```bash
python3 -m experiments.round10_qca_model.run_all
python3 -m pytest -q tests/test_round10_qca_model.py
```

## 7. Limitations and open risks

1. **Two-sector semantics:** TP-QCA and SI-QCA are distinct model classes;
   the `d×d` symbol is not a general tensor-product QCA invariant.  Later
   lanes must state which sector they use (dispersions use SI-QCA; no-signaling
   and amplitude/Born checks use TP-QCA).
2. **Finite checks only:** all claims are finite exact certificates.  No
   dispersion asymptotic, remainder bound, continuum Lorentz/Poincaré
   recovery, fermion-doubling classification, or no-signaling theorem is
   proved here (sibling lanes own those).
3. **Open-block boundary:** zero-padded truncation is non-unitary; reflective
   or unitary open boundaries must be constructed explicitly.
4. **Combinatorial support is an over-approximation:** exact operator support
   is computed via Pauli decomposition; containment in the radius ball is the
   proved finite statement, not equality with the gate-intersection trace.
5. **Classical-to-quantum embedding:** only bijective classical steps embed as
   permutation unitaries; non-bijective ECA (including Rules 90/102 on rings)
   are not unitary QCA.  The bridge checks separate the GF(2) matrix/Frobenius
   identity from unitary realization.
6. **Moving objects vs wavepackets:** translation covariance and localized
   support are checked; group velocity/velocity addition are left to
   `relativistic-objects`, and classical pattern velocity is not identified
   with group velocity.

## 8. Next step

Proceed to `qca-nosignal` for the discrete light-cone/no-signaling theorem and
`qca-dirac` / `sr-continuum-limit` for SI-QCA symbol dispersion in declared
scaling limits, citing `HQ-QCA-1`–`HQ-QCA-5`, `HQ-ARITH-1`, `HQ-QM-1/2`,
`HQ-SR-1`, and `HQ-BRIDGE-1/2` as appropriate.  Add explicit open-block
unitary boundary constructions and a cross-sector dictionary when sibling
lanes need one-excitation embeddings.
