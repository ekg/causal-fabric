# Round-10 lane W8 `qm-stabilizer-clifford` — Clifford QCA, GF(2) symplectic dynamics, and stabilizer/graph-tensor entropy

Owner: `round10-qm-stabilizer-clifford`.  Owned files:
`experiments/round10_qm_stabilizer_clifford/` and
`tests/test_round10_qm_stabilizer_clifford.py`.  Status labels used:
**proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.

This lane defines exact Pauli/Clifford conventions, the induced GF(2)-linear
symplectic dynamics of a local Clifford QCA, its specialization to the
Round-9 additive GF(2) CA operator algebra, exact stabilizer/graph-state
entropy and MPO bond dimensions, explicit 1D Clifford QCA examples, and an
exact/numerically-labelled non-Clifford contrast.  All finite scans are
declared finite evidence; no continuum, asymptotic or physical-energy claim is
made.

---

## 1. Conventions and declared models

- **Local Hilbert space:** `H_site = C^2` (qubit) for all Clifford examples.
- **Lattice:** periodic ring `Z_N` (declared in every finite check) and the
  formal infinite line for the locality theorem.  Brickwork models use even
  `N >= 4` with a declared period-2 unit cell where applicable.
- **Dynamics:** one-step shift-invariant finite-depth local Clifford circuit
  (layers declared) or, for the additive shift comparison, a finite-radius
  unitary.  Heisenberg convention: `phi_U(sigma) = U^dagger sigma U`; state
  evolution is `|psi_t> = U^t |psi_0>`, so a single-step circuit applies gates
  in listed layer order and its Heisenberg maps compose in reverse order.
- **Pauli representation:** on `n` qubits a Pauli operator is `i^p X^x Z^z`
  with `x,z in GF(2)^n` packed as `v = x | (z << n)` and `p in Z/4`.
  Product rule:
  `(i^p X^x Z^z)(i^q X^u Z^w) = i^(p+q+2*popcount(z&u)) X^(x+u) Z^(z+w)`.
  Hermiticity is `p == popcount(x&z) (mod 2)`; the canonical Hermitian phase is
  `p_c = popcount(x&z) mod 4`.
- **Symplectic form:** `omega((x,z),(x',z')) = x.z' + z.x' (mod 2)`.
- **Dense field:** exact cyclotomic field `Q(zeta_8) = Q(i, sqrt(2))`
  represented as `a + b i + c sqrt(2) + d i sqrt(2)` with rational
  `a,b,c,d`.  Dense amplitudes, inner products, Schmidt ranks and reduced
  purities are exact in this field.  The single exception is the labelled
  numerical eigenvalue/entropy computation in Section 6 (tolerance `1e-12`).
- **CA convention (Round 9):** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`;
  affine linear part `(a,b,c)` with
  `x'_{i} = a*x_{i-1} + b*x_i + c*x_{i+1}` over GF(2).  Open-block truncation
  at boundaries; periodic ring `y_i = a x_{i-1} + b x_i + c x_{i+1} (mod N)`
  with entries added by XOR (wrap coincidences cancel in GF(2)).

---

## 2. Exact Pauli/Clifford formalism

### Theorem 2.1 (Phase-cocycle and GF(2) symplectic homomorphism) — **proved**

For any Clifford unitary `U` on `n` qubits, conjugation `phi_U(sigma)=U^dagger
sigma U` maps every Pauli operator to a Pauli operator.  Writing
`phi_U(i^p X^x Z^z) = i^(p + p_U(x,z)) X^(L_U(x,z)) Z^(M_U(x,z))`:

1. `Phi_U : (x,z) -> (L_U, M_U)` is a GF(2)-linear map
   `GF(2)^{2n} -> GF(2)^{2n}`;
2. `Phi_U` preserves `omega`: `omega(Phi_U v, Phi_U w) = omega(v,w)`;
3. the phase correction is a ±1 cocycle: for Pauli basis products,
   `phi_U(AB) = phi_U(A) phi_U(B)` holds exactly, so `Phi_U` is a group
   homomorphism modulo phases with an exact lift tracked in `p mod 4`.

*Proof sketch.* Conjugation by a unitary preserves products and Hermiticity;
the Pauli group modulo phases is the symplectic vector space
`(GF(2)^{2n}, omega)`, and the commutator of Pauli operators is
`(-1)^omega`, so an automorphism preserves `omega`.  Linearity follows from
`phi_U(P^2)=phi_U(P)^2` in characteristic 2 / by multiplying basis images.

### Exact verification (`data/results.json`)

- Gate dense conjugation checks: **480** exact `Q(zeta_8)` comparisons over all
  Paulis (`p mod 4`) for `n=1` gates `I,H,S,Sdag,X,Z` and `n=2` gates
  `H,S,CNOT(0,1),CNOT(1,0),CZ,SWAP`; **0 failures**.
- Circuit dense checks: **140** comparisons for `H-CNOT` Bell, a mixed
  `H-S-CNOT-CZ` circuit, and a 3-qubit GHZ circuit; **0 failures**.
- Composition vs dense matrix product: **64** comparisons; **0 failures**.
- Every listed gate and circuit map passes `is_symplectic_map`
  (`M^T J M = J` over GF(2), rank `2n`) and
  `verify_clifford_map_linearity` (basis vector linearity and exact phase
  product on all basis pairs).  `inverse_clifford_map` satisfies
  `compose(m, m^{-1}) = identity` exactly.
- Non-Clifford witness: `T = diag(1, zeta_8)` gives exact
  `T^dagger X T = [[0, zeta_8],[zeta_8^{-1}, 0]]`, which is **not** a
  (signed/phase) Pauli string; `T^dagger Z T = Z`.

---

## 3. Locality, banded GF(2) maps, light cone, no-signaling

### Theorem 3.1 (Finite propagation and banded symplectic map) — **proved**

Let a one-step QCA on the line be a finite-depth circuit with layers
`l = 1..L`; let layer radius `d_l` be the maximum spatial diameter of a gate
support in layer `l`, and set `R = sum_l d_l`.  Then a single step maps any
locally supported Pauli on a set `S` to a Pauli supported inside the
`R`-neighborhood of `S`; after `t` steps the image is supported inside the
`tR`-neighborhood.  Equivalently, the induced `2n x 2n` GF(2) symplectic
matrix is banded: nonzero entries only at cyclic site distance `<= tR` (on a
ring, modulo `N`; for `tR < N/2` this is the line statement).

*Corollary 3.2 (No-signaling).* If a region `B` lies outside the radius-`tR`
forward light cone of region `A`, every Pauli operator supported on `B` has
Heisenberg image disjoint from `A` at time `t` (hence commutes with all local
operators on `A`); dually every observable on `A` at time `t` pulls back to
the radius-`tR` causal cone of `A`.

### Exact finite checks

Models (periodic rings, declared layers/radii):

| Model | Layers | Layer radii | `R` |
|---|---|---|---|
| `cluster_ring` | `H` all; `CZ` even bonds; `CZ` odd bonds | `(0,1,1)` | 2 |
| `hadamard_cnot_ring` | `H` even sites; `CNOT` even bonds; `CNOT` odd bonds | `(0,1,1)` | 2 |
| `cnot_ladder_ring` | `CNOT` even bonds; `CNOT` odd bonds | `(1,1)` | 2 |
| `swap_ring` | `SWAP` even bonds | `(1,)` | 1 |
| `rule170_shift` | Heisenberg shift `X_q,Z_q -> X_{q+1},Z_{q+1}` | — | 1 |

- **37 locality checks** on `N in {8,10,12}` for `t=0..3` (and `rule170_shift`
  `t=0..4`): matrix bandwidth, propagation radius and maximum image support
  size all satisfy the `tR` bound; **0 failures**.
- **62 no-signaling checks**: forward images of Paulis on `B` (cyclic distance
  `> tR` from `A={0}`) have zero support on `A`, and inverse images of
  `{X_0,Z_0}` stay inside the radius-`tR` causal cone; **0 failures**.
- Exact symplectic and linearity checks pass for every model and step map.

---

## 4. Exact link to additive GF(2) CA (Round 9 operator algebra)

### Proposition 4.1 (Z-subalgebra specialization and rank formula) — **independently reproduced**

A Clifford circuit using only `CNOT`, `SWAP`, and diagonal phase gates (`S`,
`CZ`) preserves the abelian Z-Pauli subgroup and acts on its exponent vectors
by a GF(2)-linear matrix: `Z_i -> Z^(row i of F)`.  For the open-block
truncated additive CA matrix `A` (`w x w`), the edge-generated Z-observables
`e_0^T A^t, e_{w-1}^T A^t` (`t=0..T`) span a GF(2) subspace whose dimension is
the Round-9 finite-horizon observability rank
`r(w,T) = min(w,(a+c)T+2)` with the declared cases
`a=c=0: min(w, 1 if w==1 else 2)`, `a!=c: min(w,T+2)`,
`a==c!=0: min(w,2T+2)`.

- All 8 radius-1 linear parts `(a,b,c) in GF(2)^3`, widths `w=1..8`, horizons
  `T=0..6`: **448 checks** comparing direct GF(2) observability rank,
  Z-subalgebra span rank and the formula; **0 failures**.
- Cross-check against `experiments/round9_coord_horizon/core.py`:
  **480 checks** over all 16 affine ECA rules, `w=1..6`, `T=0..4`, all
  `ours == round9 observability_rank_exact == round9 formula_rank`;
  **0 failures**.
- Support/band tables for selected parts at `w=8, T=0..4` record edge row
  support sizes and span ranks matching the formula.

### Proposition 4.2 (Frobenius identity on periodic rings) — **proved**

On `Z_N`, let `A = a L + b I + c R` with commuting cyclic shifts `L,R` and
`a,b,c in GF(2)`.  In characteristic 2, cross terms vanish and
`A^(2^k) = a L^(2^k) + b I + c R^(2^k)` for every `k >= 0` (interpreted modulo
`x^N - 1`; equal terms cancel by XOR).  Exact finite verification:
**320 checks** over all 8 linear parts, `N=2..9`, `k=0..4`; **0 failures**.
Examples: Rule 150 `N=4, k=1` has `L^2 = R^2` so the terms cancel and
`A^2 = I` (row support size 1); Rule 90 `N=5,k=1` has two-site support;
Rule 170 `N=8,k=2` is a single shift by 4.

### Theorem 4.3 (Clifford-unitary realizability obstruction) — **proved / finite-table exact**

For the classical permutation unitary `U_F |x> = |F x>` on `n` qubits with
invertible GF(2) matrix `F`, the Heisenberg map is
`X_j -> X^(column j of F^{-1})`, `Z_k -> Z^(row k of F)` (all phases `+`).
It is a bounded-radius Clifford QCA only if **both** `F` and `F^{-1}` are
banded with a uniform radius.

1. Only linear parts `(0,1,0)` (identity) and the two shifts `(0,0,1)`,
   `(1,0,0)` are invertible with bounded-radius inverse on all rings; they
   embed as finite-radius Clifford QCA.  Exact symplectic, linearity,
   Z-action-match and light-cone checks pass (`rule170_shift`, `rule204_identity`).
2. `(1,1,1)` (Rule 150) is invertible on `Z_N` iff `3` does not divide `N`
   (exact table `N=2..9`; polynomial `1+x+x^2`).  Its Z-action is local radius
   1, but `F^{-1}` has unbounded support radius over `N` (exact table
   `N=2:0, 4:1, 5:2, 7:3, 8:3, 10:4, 11:5, 13:6, 14:6`, growing for `N>=5`); on the infinite line
   `1/(1+x+x^2) = (1+x)/(1+x^3)` is an infinite formal power series.  Hence
   `U_F` has nonlocal X-Heisenberg action and is **not** a finite-radius
   Clifford QCA (it is a valid but nonlocal Clifford unitary).
3. `(0,0,0)`, `(1,0,1)` (Rule 90), `(0,1,1)` (Rule 102), `(1,1,0)` (Rule 60)
   are singular on every periodic ring `N=2..9` (exact nullities; `1+x` factor
   argument for Rules 90/102/60).  They are endomorphisms of the abelian
   Z-subalgebra with clamped/open boundaries, not invertible Clifford
   unitaries on the same qubits.  This is recorded as an obstruction, not
   patched by an undeclared ancilla construction.
4. The explicit `cnot_ladder_ring` QCA is a valid finite-depth Clifford QCA
   (`R=2`) whose Z-action is a local period-2 linear reversible GF(2) map
   (`N=8`: row support sizes `[3,2,3,2,3,2]`, inverse row support sizes
   `[2,3,2,3,2,3]`, max row radius 2).  It is not a single scalar
   translation-invariant `(a,b,c)` rule (period-2 unit cell).

---

## 5. Stabilizer states, graph tensors, normal forms, MPO bond dimension

### Proposition 5.1 (Exact bipartite entropy) — **proved**

For a pure `n`-qubit stabilizer state with independent commuting Hermitian
stabilizers generating a Lagrangian subspace `L <= GF(2)^{2n}` and a bipartition
`A | B`:

`S(A) = |A| - dim(L_A) = |A| - n + rank(proj_B L)`,

where `L_A = {l in L : l vanishes on B}`.  The equivalent direct-kernel
formula is implemented independently in `stabilizer_entropy_from_generators`
and `stabilizer_entropy_dual`; both agree on every tested cut.  The exact
Schmidt rank across the cut is `2^{S(A)}`, and
the reduced density matrix is uniform on its support, so
`Tr(rho_A^2) = 2^{-S(A)}` exactly.

### Exact dense `Q(zeta_8)` checks (n = 4 and n = 6)

Cases: GHZ (`n=4,6`), cluster ring QCA state (`n=4,6`), path graph state
(`n=4,6`), and the `hadamard_cnot_ring` QCA state at `t=1, n=6`.
**94 dense checks**: exact state normalization `= 1`, exact stabilizer
eigenvalue `+1` for every generator, exact dense Schmidt rank `= 2^{S}`,
exact reduced purity `= 2^{-S}`, and agreement of the two entropy formulas;
**0 failures**.  The exact generators in every case are independent isotropic
sets (Lagrangian) and dense eigenvectors check passed for all 7 cases.

### Proposition 5.2 (Tripartite normal forms and MPO bond dimension) — **independently reproduced**

For a pure tripartite stabilizer state with normal-form counts `(g, e_AB,
e_AC, e_BC, s_A,s_B,s_C,l_A,l_B,l_C)`, this lane computes `g` and `e` directly
from symplectic subspace dimensions (`L_hat_P` kernels and the Lagrangian
sum formula) without importing normal-form code.  Results match
`experiments/matroids/stabilizer.py::tripartite_counts` on **7/7 cases**:

| case | `g` | `(e_AB,e_AC,e_BC)` | `(s_A,s_B,s_C)` |
|---|---|---|---|
| GHZ3, GHZ6 | 1 | (0,0,0) | (1,1,1) |
| cluster ring 6 | 0 | (1,1,1) | (2,2,2) |
| path graph 6 | 0 | (1,0,1) | (1,2,1) |
| star 4, triangle 3 | 1 | (0,0,0) | (1,1,1) |
| `hadamard_cnot_ring_6 t=1` | 0 | (1,1,1) | (2,2,2) |

MPO bond dimension equals the flattening/Schmidt rank across the cut.  For the
cluster ring 6 QCA state, exact dense flattening ranks equal `2^{S(A)}`:
cut `[0] -> 2`, cuts `[0,1],[0,1,2],[0,1,2,3],[1,2] -> 4`, matching
`2^{S}` (`S=1` and `S=2`).  This is the exact minimal contiguous MPO bond
dimension baseline; no separate scalar "MPO cost" is claimed.

### Proposition 5.3 (Cluster graph-state boundary formula) — **proved**

For the 1D cluster graph state on a cycle `C_N` (`N>=4`), the entanglement
entropy of any proper contiguous interval `A` is
`S(A) = min(|A|, N-|A|, 2)`.
For the path `P_N` cluster state it is
`S(A) = min(|A|, N-|A|, cuts(A))`, where `cuts(A)` is the number of path edges
between `A` and its complement (so `1` for a boundary segment, `2` for a
strictly interior interval, `0` for the whole chain).  Each boundary cut
contributes at most one bit, limited by qubit counts.

*Proof sketch.* `L_A` is spanned by subsets `S` of stabilizer generators whose
X-parts vanish outside `A` (so `S` is supported inside `A`) and whose Z-parity
on each complement vertex vanishes; on a cycle this leaves the two endpoints
constrained and `|A|-2` free interior generators (with the symmetric
`|A|=N-1` case leaving `|A|-1`), giving `dim L_A = max(|A|-2,0)` adjusted at
the complement of size one, hence `S=|A|-dim L_A=min(|A|,N-|A|,2)`.  Verified
exactly on **525** cycle/path intervals `N=4..10`; **0 failures**.  The cluster
Clifford QCA circuit state at `t=1` has the same RREF stabilizer space as the
cycle graph state for `N=4,6,8,10`, and **176** QCA cluster boundary checks
also pass.

---

## 6. Explicit Clifford QCA examples and entanglement growth/area law

### Theorem 6.1 (Exact gate-count entanglement bound) — **proved**

Let a one-step circuit have layers of local gates; for a region `A` define
`c(A) = sum over 2-qubit gates crossing the A|A^c cut of log2(chi_g)`, where
`chi_g` is the operator Schmidt rank across the cut (`chi=2` for CNOT and CZ;
`chi=4` for SWAP; 1-qubit gates contribute 0).  Applying a gate with operator
Schmidt rank `chi` multiplies the rank of `rho_A` by at most `chi`, so
entanglement entropy across the cut increases by at most `log2(chi)` bits.
Starting from the product state `|0...0>` (`S=0`), after `t` steps:

`S_t(A) <= t * c(A)`, and also `S_t(A) <= min(|A|, |A^c|)`.

For a contiguous interval in the brickwork models (`CNOT`/`CZ` layers are
matchings), exactly two nearest-neighbour gates cross the two cuts per step, so
`c(A)=2` and `S_t(A) <= 2t` independent of interval length (until the ring
bound).  The bound is exact finite-step area-law/boundary growth; no asymptotic
claim is made.

### Exact entropy profiles (`start0_profile_by_ell` for `ell=1..N-1`)

| model | `N` | `t=1` | `t=2` | `t=3` |
|---|---|---|---|---|
| `cluster_ring` | 8 | `[1,2,2,2,2,2,1]` | `[1,2,3,4,3,2,1]` | `[1,2,2,2,2,2,1]` |
| `cluster_ring` | 10 | `[1,2,2,2,2,2,2,2,1]` | `[1,2,3,4,4,4,3,2,1]` | `[1,2,3,4,4,4,3,2,1]` |
| `hadamard_cnot_ring` | 8 | `[1,2,2,2,2,2,1]` | `[1,2,3,4,3,2,1]` | `[1,2,3,2,3,2,1]` |
| `hadamard_cnot_ring` | 12 | `[1,2,2,2,2,2,2,2,2,2,1]` | `[1,2,3,4,3,4,3,4,3,2,1]` | `[1,2,3,4,5,6,5,4,3,2,1]` |
| `swap_ring` / `cnot_ladder_ring` | 8 | all 0 | all 0 | all 0 |

- `cluster_ring t=1` saturates the exact boundary formula
  `S(A)=min(|A|,N-|A|,2)`.
- `hadamard_cnot_ring` shows light-cone growth and period-2 sublattice parity
  effects; for `N=12, t=3` the start-0 profile reaches `6=2t` at half-ring,
  matching the gate-count bound.  Profiles are not assumed translation
  invariant for this period-2 model; the bound was checked on all translates.
- `swap_ring` and `cnot_ladder_ring` are permutation/linear reversible
  circuits preserving the Z-product state `|0...0>`; zero entropy is a
  negative control (not an entangling QCA).

**174** profile entries and **1518** bound checks (all shifts, all listed
models/times) pass with **0 failures**.

No-signaling and finite propagation are exact for the same models: see
Section 3 (37 locality and 62 no-signaling checks, 0 failures).

---

## 7. Non-Clifford dense contrast (bounded exact + numerically labelled)

- **Exact non-Clifford witness:** `T = diag(1, zeta_8)` in `Q(zeta_8)` has
  `T^dagger X T` equal to an exact non-Pauli matrix (Section 2); `T^dagger Z T
  = Z`.
- **Exact 2-qubit dense contrast:** Clifford circuit `H_0, CNOT(0,1)` produces
  the Bell state: exact norm `1`, exact Schmidt rank `2`, exact purity `1/2`,
  exact entropy `1` bit (stabilizer rank formula), 3 nonidentity Hermitian
  Pauli stabilizer strings (each with ± sign).
  Non-Clifford circuit `H_0, T_0, H_0, CNOT(0,1)` produces a dense state:
  exact norm `1`, exact Schmidt rank `2`, exact reduced purity **`3/4`**
  (not a reciprocal power of two, hence an exact proof the state is not a
  stabilizer state), only 1 nonidentity Hermitian Pauli stabilizer string
  (`ZZ`, up to sign).  Its exact reduced density matrix has characteristic
  spectrum `1/2 ± sqrt(2)/4`; numerical eigenvalues
  `[0.8535533905932737, 0.1464466094067262]` and von Neumann entropy
  **`0.6008760366928562`** bits (tolerance `1e-12`, **numerically supported
  only**).  Exact checks: **6**; **0 failures**.
- This contrast is deliberately bound to small dense qubits; no general
  non-Clifford hardness or complexity claim is made.

---

## 8. Limitations and open risks

- All exact finite tables are on rings up to `N=14` and widths/horizons
  `<=8`/`<=6`; they are supporting evidence, not continuum or asymptotic
  theorems.
- The locality theorem is for finite-depth circuits on a ring/infinite line
  with declared layer radii.  It does not assert a uniform circuit decomposition
  for arbitrary finite-radius QCA (only the banded symplectic map statement),
  and does not analyze boundary reflections/open boundaries.
- The Clifford realizability obstruction is proved for the classical
  permutation unitary `U_F` of a local additive matrix.  It does not rule out
  Clifford unitaries with ancillas, reversible dilation, or measurement/feedback
  that realize the same open-block rank statistics; those constructions are
  not claimed here.
- Rule-150 inverse-range growth is checked on finite rings and via the formal
  series identity `(1+x+x^2)^{-1} = (1+x)/(1+x^3)`; no asymptotic theorem is
  inferred from the finite table beyond that identity.
- Dense exact checks for stabilizer states use `n <= 6`; dense non-Clifford
  contrast uses `n <= 2`.  Numeric entropy eigenvalues are supporting only and
  are not used as certificates (all certificates use exact ranks/purities).
- The cluster boundary formula is proved for path/cycle graph states and
  verified for the QCA cluster state; other graphs and non-contiguous cuts are
  outside the closed-form claim (handled only by general symplectic rank).
- Entanglement growth profiles are finite-ring, finite-time arrays; no area-law
  saturation theorem or volume/area-law transition is claimed for arbitrary
  times or models.

---

## 9. Next step

Connect the exact GF(2) symplectic certificate to sibling lanes:
- `qca-model`/`qca-nosignal` can consume the Heisenberg `(v,p)` convention and
  the finite-propagation/no-signaling certificate (`core.py`).
- `qca-entanglement-geometry` can reuse the stabilizer rank/purity checks and
  the `S_t(A) <= t*c(A)` gate-count bound as the Clifford baseline.
- `qm-hilbert-born` can use the exact `Q(zeta_8)` dense consistency checks and
  the exact non-stabilizer purity witness `3/4`.
- `qca-dirac`/`sr-continuum-limit` remain separate: this lane makes no
  dispersion/continuum claim for its finite-ring QCA models.

---

## 10. Reproduction

From repo root:

```
python3 -m experiments.round10_qm_stabilizer_clifford.run_all
python3 -m pytest -q tests/test_round10_qm_stabilizer_clifford.py
```

`run_all.py` writes `data/results.json` and `manifest.json` (results SHA-256 and
source file SHA-256 map).  `tests/test_round10_qm_stabilizer_clifford.py`
recomputes the hashes and checks all exact certificates and the manifest.
