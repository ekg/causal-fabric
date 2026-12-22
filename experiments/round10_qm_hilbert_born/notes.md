# Lane W7 (round10-qm-hilbert-born): finite-dimensional Hilbert, tensor / path-sum amplitudes, and Born structure

Owner: `round10-qm-hilbert-born`. Owned paths: `experiments/round10_qm_hilbert_born/`,
`tests/test_round10_qm_hilbert_born.py`.

All arithmetic in the implementation is **exact** over the cyclotomic field
`Q(zeta_8) = Q(i, sqrt(2))` with `z = exp(i*pi/4)`, `z^4 = -1`, represented as
`a + b*z + c*z^2 + d*z^3` with `a,b,c,d in Q` (`fractions.Fraction`).  It
contains `i = z^2` and `1/sqrt(2) = (z - z^3)/2`, so the qubit gates `H,S,X,Y,Z,
CNOT,CZ`, the normalisation `2^{-N/2}` of graph tensors, and all probabilities
below are exact.  No floating point, numerical eigenvalue, or SVD is used
anywhere in this lane.  All searches are finite with explicit caps.  There is
no continuum limit, physical-energy, hardware-runtime, or experimental claim.

Status labels used in `claims.tsv`: `proved`, `independently reproduced`,
`numerically supported`, `conjectural`, `refuted`.  This lane has no
`numerically supported` or `conjectural` claim.

---

## 1. Declared model and conventions

### 1.1 Finite-dimensional semantics

* State space: `C^{d^N}` for `N` sites of local dimension `d`.  In the code a
  state is a dense tuple of exact field elements, site 0 most significant.
* Inner product: `<u|v> = sum_j conj(u_j) v_j`, exact; `<v|v> > 0` for nonzero
  `v` is decided exactly in the real subfield `Q(sqrt(2))`.
* Tensor factorisation: `C^{d^N} = (C^d)^{⊗N}` with the product basis order and
  products of local matrix elements; local operator action is `apply_operator`.
* POVM: a tuple of effects `E_o` certified by `E_o = sum_k |v_{o,k}><v_{o,k}|`
  (so positive semidefiniteness is exact by construction) together with
  pairwise Hermiticity and `sum_o E_o = I`.
* Instrument: one Kraus list per outcome `o`, trace preservation certified by
  `sum_{o,j} K_{o,j}^dag K_{o,j} = I`.
* Born rule: for an unnormalised state `psi` and effect `E`,
  `P(E) = <psi|E|psi> / <psi|psi> = Tr(rho E)` with `rho = |psi><psi|/<psi|psi>`.

### 1.2 QCA circuit used for path-sum checks

Declared finite-depth local unitary circuit:

| parameter | declaration |
|---|---|
| local Hilbert space | `H_site = C^2` (`d=2`) |
| lattice | ring `Z_3` (periodic, `N=3`) |
| layers | L1: `H` on site 0, `H` on site 1, `H` on site 2; L2: `CNOT(0→1)` and `S` on site 2; L3: `CNOT(1→2)` and `Y` on site 0 |
| step locality | radius 1; gates within a layer have disjoint supports |
| boundary | periodic |
| arithmetic | exact `Q(zeta_8)` |
| continuum parameters | none declared; this is exact finite semantics only |
| rule | fixed circuit, no input-dependent program |

### 1.3 Graph-tensor declaration (Rounds 1–2 link)

For a Boolean map `F : {0,1}^N -> {0,1}^N`, the unnormalised graph tensor is
`T_F = sum_x |x_0,y_0>...|x_{N-1},y_{N-1}>` with party `i` holding `(x_i,y_i)`
(local dimension 4).  For probabilities we use `psi_F = 2^{-N/2} T_F`; the
factor `2^{-N/2}` is exact in `Q(zeta_8)`.  The register is `N` sites of local
dimension 4, basis index `2 x_i + y_i` at site `i`, matching `context.md`.

### 1.4 Classical CA convention (when comparing)

`f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; affine radius-one rules have
`(a,b,c)` with `f(e)` and exact GF(2) update; for a width-`w` block
`x_{t+1,i} = a x_{t,i-1} + b x_{t,i} + c x_{t,i+1}` with external ports
`u=(u_L,u_R)`, `x_{t,-1}=u_L`, `x_{t,w}=u_R`, and current edge output
`(x_{t,0}, x_{t,w-1})` (for `w=1` the edge bit is duplicated).  This is the
Round-9 convention (`experiments/round9_renorm_model`, `round9_coord_horizon`).

---

## 2. Axioms assumed versus consequences derived

The code stores this list in `core.AXIOM_CENSUS` and
`core.DERIVED_CONSEQUENCES`.

### Axioms assumed (not derived here)

* **A1 (state space / inner product).** States form `C^{d^N}` with the standard
  positive-definite Hermitian inner product.
* **A2 (tensor factorisation).** Disjoint subsystems factorise as a tensor
  product with the product inner product and local operator action.
* **A3 (local unitary dynamics).** Closed-system one-step dynamics is a
  finite-depth local unitary circuit with declared lattice, local dimension,
  layers and boundary condition.
* **A4 (Born rule).** For a normalised state and effect `E`, outcome
  probability is `P(E) = <psi|E|psi> = Tr(rho E)`.
* **A5 (measurement/POVM/instrument).** Measurements are POVMs (Hermitian PSD
  effects summing to `I`); instruments have Kraus operators with
  `sum_{o,j} K_{o,j}^dag K_{o,j} = I`.
* **A6 (probability axioms, weaker than A4).** Non-negativity, normalisation
  per measurement, and additivity on declared coarsenings/refinements.  A6 is
  used only as the hypothesis set for the dimension-2 non-uniqueness results.

### Consequences derived (under named hypotheses)

| id | consequence | hypotheses / derivation |
|---|---|---|
| D1 | Linearity of expectation and POVM additivity | A1 + A4 (+ A5); bilinearity of inner product |
| D2 | Probability conservation `sum_o P(E_o) = 1` | A4 + A5 sum-to-identity |
| D3 | Positivity `P(E) >= 0` | A1 positive definiteness + A5 PSD (Kraus certificate) |
| D4 | No-signaling for local operations | A1–A3 + tensor factorisation; exact finite checks |
| D5 | Tensor factorisation of inner products/norms/unitary action | A2 |
| D6 | Path-sum identity for finite-depth local circuits | A3 + distributivity of matrix multiplication; exact finite checks |
| D7 | Trace preservation of Kraus instruments | A5 + cyclicity of trace |
| D8 | Single-system realification isomorphism (and its failure as a tensor functor) | exact block-matrix algebra + dimension count |

No claim is made that A1–A5 are derived from CA primitives; section 8 only
gives exact finite consistency links to Rounds 1–2 graph tensors and Round-9
boundary transducers.

---

## 3. Path-sum amplitude semantics (`proved`, finite exact)

A layer `L_t` is a list of local gates on disjoint site supports.  The dense
layer matrix is `L_t = operator_matrix(layer_t)`.  For two configurations
`in,out` the **local-product amplitude** is

```
A_t(in -> out) = prod_{gates (sites,U) in L_t} U[local_out, local_in]
                   * (0 if an untouched site changes its digit),
```

and we verify `A_t(in->out) == (L_t)[out,in]` for every basis pair.  The
**path-sum amplitude** over `T` layers is

```
A_path(in -> out) = sum_{x_1,...,x_{T-1}} prod_{t=1}^T (L_t)[x_t, x_{t-1}],
   with x_0 = in, x_T = out,
```

and the theorem `D6` is `A_path(in->out) = (L_T ... L_1)[out,in]`.  It is
verified exactly for every basis transition and every prefix `T=1,2,3` of the
declared circuit, and independently for `T=2` using only products of local gate
amplitudes.  The declared circuit is applied to `|000>`; the final state has
exact norm 1, carries nonzero imaginary amplitudes (the `S` and `Y` gates), and
all Born probabilities are exact.

---

## 4. POVM / Born consistency (`proved`, finite exact)

Checks include:

* Hermiticity, sum-to-identity and exact Kraus/vector certificates for the
  projective `Z`, `X`, `Y` basis POVMs, the rational three-outcome POVM
  `E1=(1/2)|0><0|`, `E2=(1/2)|+><+|`, `E3=I-E1-E2`, and qutrit projectors.
* Exact agreement of the quadratic form `<psi|E|psi>` with the manifestly
  non-negative Kraus form `sum_k |<v_k|psi>|^2` on several normalised and
  unnormalised states.
* Positivity and normalisation on all states and POVMs checked.
* Bell-state joint probabilities in the `X` and `Z` bases (e.g. `++` and `--`
  have probability `1/2`, `+-` and `-+` are `0`), exact.
* Qutrit (`d=3`) and tensor `d=3 x d=2` sanity checks (Born positivity,
  normalisation, unitarity).

---

## 5. No-signaling checks (`proved`, finite exact under A1–A3)

1. **Static bipartite marginals.** For Bell states (including a complex-phase
   entangled state) and a product state, marginal outcome probabilities on A
   are independent of the choice of POVM on B (`Z`, `X`, `Y`, three-outcome
   POVM) and all joint tables are non-negative and sum to 1.
2. **Local unitaries.** Applying any of `I,H,S,X,Y,HS` on B leaves A's reduced
   density matrix and A's outcome probabilities identically unchanged.
3. **QCA spacelike separation.** On a 6-qubit ring (`N=6`) with a one-step
   layer of disjoint radius-1 pair gates on `(0,1),(2,3),(4,5)` and initial
   `GHZ_6=(|0^6>+|1^6>)/sqrt(2)`, local gates on region `B={2,3,4}` before the
   layer leave the reduced density matrix of region `A={0}` (and of `{0,1}`)
   exactly invariant, because `B` is disjoint from the radius-1 causal input
   cone `{0,1}` of `A`.  As a sanity check the site-3 marginal does change.

These are exact finite checks of the derived no-signaling consequence, not a
general proof for arbitrary states/regions (the general implication is the
standard linear-algebra argument `D4`).

---

## 6. Finite non-uniqueness and obstruction results

### 6.1 Dimension-2 finite non-uniqueness (`proved`)

**Witness A (two incompatible projective bases).**  Declared measurement family
`M_Z = {P0,P1}`, `M_X = {P+,P-}`.  The assignment

```
p'(M_Z) = (1,0),    p'(M_X) = (1,0)
```

satisfies positivity, normalisation and within-measurement additivity for the
declared family, but is not Born for any density matrix.  Proof: `p'(P0)=1` with
`Tr(rho)=1` forces `rho=|0><0|`; positivity `|rho01|^2 <= rho00 rho11 = 0`
gives `rho01=0`, hence the Born value is `p(P+) = 1/2 != 1`.

**Witness B (three-outcome POVM with declared coarsening).**  With
`E1=(1/2)|0><0|`, `E2=(1/2)|+><+|`, `E3=I-E1-E2` (rational matrices, PSD
certified by exact trace/determinant) and declared coarsening `{E1+E2, E3}`:

* Born for `rho=|0><0|`: `(1/2, 1/4, 1/4)`.
* Born for `rho=I/2`: `(1/4, 1/4, 1/2)`.
* Alternative assignment `p' = (1/2, 1/2, 0)` with coarsened `(1,0)` satisfies
  positivity, normalisation and additivity for the declared coarsening, but no
  density matrix reproduces it: `p'(E1)=rho00/2=1/2` forces `rho00=1`, then
  `rho11=0`; `p'(E2)=(1+2 Re rho01)/4=1/2` forces `Re rho01=1/2`, contradicting
  `|rho01|^2 <= rho00 rho11 = 0`.

Thus positivity + normalisation + declared additivity do **not** force the Born
rule on finite measurement families in `d=2` (and the same trivial freedom
exists on any finite restricted family in any dimension).  The claim is about
what finite declared axioms do not force; it is not a claim that Born is
optional for the full quantum measurement structure.

### 6.2 Dimension-2 continuous frame-function obstruction (`proved`)

On the qubit Bloch sphere, `f(n) = (1 + n_z^3)/2` satisfies exactly:

* `f(n) + f(-n) = 1` for every unit vector `n` in `R^3` (every orthonormal basis
  of `C^2` is `{n,-n}`),
* `0 <= f <= 1` and continuity,
* `f` is not of Born form `(1 + r.n)/2` for any `r in R^3`, because `n_z^3` is
  not affine in `n`.

Rational sample unit vectors (Pythagorean triples) are evaluated exactly; the
implied linear coefficient `r_z = n_z^2` takes different values (`16/25` vs
`144/169`).  Hence the Born rule is not the unique frame function in dimension
2 even over the full set of projective bases; the standard Gleason hypothesis
`d >= 3` is essential.

### 6.3 Contrast with Gleason for `d >= 3` (cited, not proved here)

Standard statement (Gleason, A. M. (1957), *Measures on the closed subspaces of
a Hilbert space*, J. Math. Mech. 6(6), 885-893, Theorem 1): for a separable
complex Hilbert space of dimension `d >= 3`, every non-negative countably
additive frame function on closed subspaces (equivalently every finitely
additive probability measure on the lattice of closed subspaces with total
weight 1) is of the form `f(P) = Tr(rho P)` for a unique density operator
`rho`.

**We do not prove and do not claim any finite verification of the `d>=3`
theorem.**  Primary-source audit is owned by the Round-10 `source-audit` lane;
this lane only cites the standard statement and clearly separates it from the
exact `d=2` obstruction above.  Bounded checks on chosen `d=3` bases are not
evidence for Gleason's theorem and are not presented as such.

### 6.4 Contextuality: Mermin-Peres magic square (`proved`)

Two-qubit (d=4) 9-observable magic square
`Z⊗I, I⊗Z, Z⊗Z / I⊗X, X⊗I, X⊗X / Z⊗X, X⊗Z, Y⊗Y`.  Exact checks:

* every row and column triple pairwise commutes;
* row products are `+I,+I,+I`; column products are `+I,+I,-I`;
* exhaustive `2^9 = 512` evaluation of noncontextual `±1` assignments shows
  `0` assignments satisfy all six product constraints;
* on `|Phi+>` the exact expectations are
  `[[0,0,1],[0,0,1],[0,0,-1]]` and `P(+1)=(1+<O>)/2` holds for all 9
  observables (state-independent contradiction from the exact product
  identities).

### 6.5 Order effects and instruments (`proved`)

Lüders instruments for `Z` and `X` bases are trace-preserving, each Kraus
operator Hermitian; on `|+>`, the sequential joint probability tables for
`Z then X` and `X then Z` are exact and differ (`Z then X` is uniform `1/4`,
`X then Z` has `(+,0)=1/2, (+,1)=1/2`).  A non-projective three-outcome
instrument `K0=I/sqrt(2)`, `K1=Z/2`, `K2=X/2` satisfies
`sum K_i^dag K_i = I` and yields non-negative normalised probabilities
`(1/2,1/4,1/4)` on `|+>`; its induced POVM sums to `I`.

---

## 7. Complex versus real (`proved` finite exact)

### 7.1 Single-system realification

For `v_j = a_j + i b_j in C^n`, put `R(v) = (a_0,b_0,...,a_{n-1},b_{n-1}) in
R^{2n}` and for a complex matrix `A` put `R(A)` as the standard real block
matrix with 2x2 blocks `[[Re A_ij, -Im A_ij],[Im A_ij, Re A_ij]]`.  Exact checks
confirm, for the declared states/matrices:

* `R(A v) = R(A) R(v)`, `R(A B) = R(A) R(B)`, `R(A^dag) = R(A)^T`;
* `R(A)` is orthogonal whenever `A` is unitary, and `R(A)` commutes with the
  global complex structure `J` (`J^2=-I`, `J` orthogonal skew);
* `Re<u|v>_C = <Ru,Rv>_R` and `Im<u|v>_C = <J Ru, Rv>_R`, hence
  `<u|v>_C = <Ru,Rv>_R + i <J Ru,Rv>_R`;
* for every single-system POVM effect `E`, the Born probability
  `<v|E|v>/<v|v>` equals `<Rv,R(E)Rv>_R / <Rv,Rv>_R` exactly.

So for a single system with no tensor-product requirement, complex quantum
theory and real quantum theory on `R^{2n}` are exactly isomorphic.

### 7.2 Tensor-factorisation obstruction

The realification map is **not** a tensor-product functor:

* `dim_R R(C^4) = 8` (`R` of the two-qubit complex space `C^2⊗_C C^2`),
* `dim_R (R(C^2) ⊗_R R(C^2)) = 4*4 = 16`,
* `dim_R (R^2 ⊗_R R^2) = 4`.

No real-linear isomorphism can identify the physical `R(C^2⊗_C C^2)` with
either tensor product of real local spaces.  The missing/extra 2-dimensional
real factor is the global complex structure.

**Local-phase witness.**  Starting from the real product state
`|+>|0> = (|00>+|10>)/sqrt(2)`, the local complex unitary `S⊗I` produces
`(|00> + i|10>)/sqrt(2)`, which has non-zero imaginary amplitudes and is not
in the real subspace of `C^4`.  The realified operator `R(S⊗I)` is an `8x8`
real orthogonal matrix, whereas `R(S) ⊗ I_4` (realifying each local factor
separately) is `16x16`; complex local unitaries on A and B commute, and their
realifications commute, but the realified composite cannot be a tensor product
of the separately realified local unitaries.

**Declared operational setting.**  We compare (i) complex amplitudes with local
tensor product `C^2⊗_C C^2`, and (ii) real-amplitude theories either on the same
`C^4` (real subspace `R^4`) or on doubled local spaces `R^4⊗_R R^4`.  The
statements above are finite exact witnesses in this setting.  We do not claim a
full operational classification of all real versus complex theories (Hardy-type
reconstructions are outside this lane).

---

## 8. Link to CA primitives (Rounds 1–2 and Round 9)

### 8.1 Graph-tensor Born probabilities (`proved`, finite exact)

For the `N=3` ring and all 16 affine radius-one rules (after the
`f_R(l,c,h)` convention), the normalised graph tensor on three parties of local
dimension 4 is a unit vector over `Q(zeta_8)`.  For every affine rule:

* every support configuration has exact Born probability `2^{-3} = 1/8`
  (`8` support points);
* the number of distinct party-A computational outcomes is `2^{r_A}` and every
  such outcome has exact probability `2^{-r_A}` (flat spectrum) where `r_A` is
  the projection rank of the graph support code onto party A;
* the exact rational flattening rank across the A|BC cut equals `2^{lambda}`
  with `lambda = r_A + r_R - N`, matching the Round-1–2 flattening identity
  for linear support codes; for rules 90,102,170 we get `r_A=2, r_R=3, lambda=2`,
  flattening rank `4`, party-A probabilities `1/4` each.

This is static support-code/Born consistency.  The graph tensor is **not** a
dynamical QCA state; no dynamical equivalence is claimed from it.

### 8.2 Round-9 boundary-transducer behavior quotients (`independently reproduced`)

We independently implement the deterministic finite-horizon behavior
equivalence of the Round-9 width-`w` open block transducer (inputs `u_L,u_R in
{0,1}`, state `x in GF(2)^w`, current edge output `(x_0,x_{w-1})`) by brute
trace comparison over all input words.  For all 16 affine rules, `w=1,2,3`,
`T=0,1,2` (144 cases), the number of equivalence classes equals
`2^{r(w,T)}` with the Round-9 additive rank formula
`r(w,T) = min(w,2)` if `a=c=0`; `min(w,T+2)` if `a!=c`; `min(w,2T+2)` if
`a=c!=0`.  A cross-check against the committed
`experiments/round9_coord_horizon/core.py::observability_rank_exact` over
`w=1..4`, `T=0..2` (192 cases) also matches with 0 failures.

### 8.3 One-step transducer relation tensor (`proved`, finite exact)

For rules 90, 102, 170 and block widths `w=1,2`, the uniform relation tensor
over the one-step map `(u_L,u_R,x) -> x' = step(u_L,u_R,x)` (normalised by
`2^{-(2+w)/2}`) has exact Born probability `2^{-(2+w)}` on each of the
`2^{2+w}` transducer-graph points and `0` elsewhere (72 input rows checked).
This is an exact finite consistency between the tensor/Born semantics and the
Round-9 transducer transition relation.  The relation tensor is a static
uniform superposition, not a physical QCA dynamics.

**Non-conflation.**  The Round-9 dynamical finite-horizon boundary quotient
(state classes by output traces) and the Round-1–2 static graph-tensor party
cut flattening rank are distinct objects; each is verified against its own
definition.  We do not identify them or compare them as one scalar.

---

## 9. Exact evidence, reproduction and hashes

Reproduce from the repository root:

```
python3 -m experiments.round10_qm_hilbert_born.run_all
python3 -m pytest -q tests/test_round10_qm_hilbert_born.py
```

Current exact totals (written to `data/results.json`, hashes in
`manifest.json` after final edits):

* total checks: `2129`; total failures: `0`
* field `169`, gates `11`, inner-product/tensor `10`, POVM/Born `119`,
  path-sum QCA `474` (including `64` local-product path-sum checks),
  no-signaling `214`, dimension-2 non-uniqueness `15`, Gleason contrast `18`,
  magic square `56`, order effects `16`, complex-vs-real `199`,
  graph-tensor link `330`, Round-9 transducer link `498` (`144` quotient
  rows, `192` Round-9 cross-checks, `72` relation-table input rows and their
  probability/table checks).
* Deterministic: no random seeds, no unordered set iteration in any reported
  output; JSON is sorted-key with exact field strings.

---

## 10. Limitations and next step

* **Finite exact only.**  Only finitely many states, measurements, circuits and
  small lattices (`N <= 6`, `d <= 4`, local exact field `Q(zeta_8)`) are
  checked.  None of these finite checks establishes a continuum or asymptotic
  statement.
* **Gleason `d>=3` is cited, not proved or verified.**  The dimension-2
  non-uniqueness and continuous obstruction are exact; the positive higher-
  dimensional uniqueness theorem is left to the primary-source audit / Lean
  lane and is not claimed as a finite computation.
* **Axioms not derived from CA primitives.**  We did not derive the Hilbert
  space, tensor product, unitarity, or Born axioms from CA primitives; section
  8 gives exact finite consistency checks only.  The graph tensor and relation
  tensor are static encodings, not dynamical QCA evolutions.
* **Real vs complex scope.**  The tensor-factorisation obstruction is proved
  in a declared comparison setting; a full operational classification of
  real/complex theories is outside this lane.
* **Next step.**  For the Round-10 synthesis, combine the exact finite
  Born/no-signaling certificates with the QCA model and Dirac/continuum lanes
  (shared arithmetic and circuit declaration), and hand the `d>=3` Gleason
  statement to the source-audit lane for primary-source verification.
