# Round-17 Wave-1 lane `balanced` — notes

Owner: `round17-balanced` · prefix `R17BAL-` · round 17 · wave 1 · lane dir
`experiments/round17_balanced/` · test file `tests/test_round17_balanced.py`.

Command `python3 -m experiments.round17_balanced.run_all` (exact stdlib core,
no floating point, no randomness, no wall clock, no sibling-lane imports);
test command `python3 -m pytest -q tests/test_round17_balanced.py`.

Mathematical charge: stronger target 5.1–5.3 of `ROUND17_BRIEF.md` — eliminate
the local-filtering loophole of the Round-16 matched-spectrum separation via
(a) balanced representatives `rho_i(T) = I_{d_i}/d_i`, (b) the complete locally
filtered spectral region `M(T)`, and (c) regularised asymptotic spectral
regions / asymptotic spectrum.

Status labels: **proved** (exact proof or self-contained exact certificate),
**independently reproduced** (re-derived with exact certificates, possibly
conditional on explicitly named external theorems), **numerically supported**
(not used for central claims), **conjectural** (open/conditional),
**refuted** (explicit counterexample).

All central arithmetic is exact: integers, `fractions.Fraction`, the number
field `Q(sqrt(2),sqrt(3))`, and sparse multivariate polynomials over `Q`
reduced by the phase relation `c^2+s^2=1`. Bounded finite computations
support proofs only and never prove an asymptotic or all-`n` statement. Caps
are declared in `parameters` of `data/results.json` / `manifest.json`
(local dimensions ≤ 4, parties ≤ 4, graph states `n = 4`, matrix size ≤ 16).

---

## 0. Definitions and exact encoding of the complete profile

Fix `n ≥ 2` parties and local dimensions `d = (d_1,...,d_n)`, `d_i ≥ 1`.
Tensors are finite-dimensional over `C` for GIT/Kempf–Ness statements and over
`Q` for the exact certificates (real amplitudes; `bar T = T`).

**One-party and multipartite reduced states.** For nonzero `T ∈ V_1⊗...⊗V_n`
put `P_A(T) = Tr_{A^c} |T><T|` (unnormalised) and
`rho_A(T) = P_A(T)/Tr P_A(T)` for `∅ ≠ A ⊊ [n]`.  For a real rational tensor
`P_A = M M^T` where `M` is the flattening across `A | A^c` in the declared
lexicographic order.

**Complete labelled bipartition spectral profile `B(T)`.** We encode exact
spectra, including algebraic multiplicities and zero eigenvalues, by the exact
monic characteristic polynomial `charpoly(rho_A(T)) ∈ Q[x]` for every labelled
nonempty proper subset `A ⊂ [n]`, together with `dim V_A = ∏_{i∈A} d_i`.
These characteristic polynomials are exact invariants of the full labelled
eigenvalue multisets; equality of the tuple `B(T)` is equality of all labelled
bipartition spectra.

**Balanced tensors.** `T ≠ 0` is **balanced** when `rho_i(T) = I_{d_i}/d_i`
for every single party `i`.  Equivalently the trace-free one-party moment map
```
mu(T) = ( Tr_{i^c}|T><T| - (||T||^2/d_i) I_{d_i} )_{i=1}^n
```
vanishes (`||T||^2 = Tr P_i` is independent of `i`).

**Locally filtered spectral region `M(T)`.**
```
M(T) = closure{ B((A_1⊗...⊗A_n) T) : A_i ∈ GL(V_i) } .
```
Equivalently `M(T) = B(cl(G·T) \ {0})` (image of the projective `GL`-orbit
closure), a compact subset of the product of labelled marginal-spectrum
simplices.  Its projection to the single-party spectra is the moment polytope
(entanglement polytope) `Delta(T) = Delta(cl(GL·T))` of
`arXiv:2503.22633v1` Definition 1.1.

**Spectral points and geometric prices.** A spectral point `F` is nonnegative,
`F(Δ_J(r)) = r`, restriction-monotone (`S ≤ T` iff `S = (⊗ local linear maps) T`),
multiplicative under `⊗`, additive under `⊕` (Strassen; CVZ
`arXiv:1709.07851` §1.2).  A geometric price at placement `x` is
`P_X(T; x) = W(X,S) log_2 F_S(T)` with geometry length `W(X,S)` and spectral
point `F_S` (Round-16 Euclidean-chart notes §1.2).

**Tensor scaling.** `G = GL(V_1)×...×GL(V_n)`; the scalar parts of the `g_i`
multiply `T` by an overall scalar and cancel in `rho_i(T)`, so balancing by
`G` is equivalent to balancing by `SL(V_1)×...×SL(V_n)` (used implicitly in
the Kempf–Ness input; exact normality check in `balance_data`).

---

## 1. Part (a): balanced representatives

### 1.1 Partial-trace filtering covariance and price invariance (proved)

**Lemma 1 (filtering covariance).** Let `T' = (A_1⊗...⊗A_n)T` and
`A ⊂ [n]` a cut.  Put `A_A = ⊗_{i∈A} A_i` and
`C_{A^c} = ⊗_{j∉A} A_j^† A_j`.  Then
```
P_A(T') = A_A · Tr_{A^c}[ |T><T| (I_A ⊗ C_{A^c}) ] · A_A^† .
```
In particular for a single party `i`,
`P_i(T') = A_i · Tr_{i^c}[|T><T|(I_i ⊗ C_{i^c})] · A_i^†`.

*Proof.* Use `Tr_{A^c}[(I⊗B) X (I⊗B^†)] = Tr_{A^c}[X (I⊗B^†B)]` and the
definition of `A_A`. ∎

Consequences (all exact, verified in `filtering_identity`):
- Local **unitary** filters `(⊗ U_i)` (more generally `U_i` up to nonzero
  scalars) preserve `B(T)` exactly (`covariance_identity_results`, 10 exact
  matrix identities on `Delta_3`, `A_3`, `M_2`; rational orthogonal rotation
  invariance for `GHZ_3`, `A_3`, `Delta_3`).
- Non-unitary local filters change `B(T)`: `diag(1,2,3)` on every party sends
  `rho_i(Delta_3)` from `I_3/3` to `diag(1/794, 32/397, 729/794)`
  (characteristic polynomial
  `[1, -1, 47449/630436, -5832/62570773]`), while `A_3` is unchanged up to
  scalar (`(D⊗D⊗D)A_3 = det(D) A_3`).  Hence `B` is **not** a `GL`-invariant.

**Lemma 2 (price invariance on `GL` orbits; proved).** If `S = (⊗g_i)T` with
`g_i ∈ GL(V_i)`, then `S ≤ T` and `T ≤ S` in the restriction preorder, so
`F(S) = F(T)` for every spectral point `F`, and `H(S; x) = H(T; x)` for every
geometric price at a fixed placement `x`.  Moreover `M(S) = M(T)`.

Thus any matched-spectrum pair whose members are locally `GL`-equivalent
automatically has equal geometric prices; a balanced matched-spectrum
separation must be sought between **distinct `GL` orbits**.  Note that `B` may
differ on a `GL` orbit while prices agree (explicit invertible filter and
inverse verified in `gl_orbit_prices`); the classification of pairs in
Section 3 therefore uses orbit-distinguishing invariants (exact tensor rank,
slice spaces, moment polytopes).

### 1.2 Bipartite no-go (proved)

Let `n = 2` and `T ∈ V_1⊗V_2` nonzero, with coefficient matrix `M`.
`rho_1 = M M^†/||M||^2`, `rho_2 = M^†M/||M||^2`.  Balanced requires
`d_1 = d_2 = d` and `M M^† = c I` with `c = ||M||^2/d`; hence `M` is a
nonzero scalar multiple of an orthogonal matrix (in particular `T` is locally
unitarily equivalent to `Δ_d = Σ_{j=1}^d |jj>`).  So:
- every balanced bipartite tensor has the same complete labelled bipartition
  profile (`1/d` with multiplicity `d` on both labelled cuts);
- all balanced bipartite tensors are mutually local-unitary equivalent, hence
  all spectral points and geometric prices coincide;
- no balanced matched-spectrum separation exists at `n = 2`.

Exact check `bipartite_nogo`: `Delta_2`, `Delta_3` balanced and flat; a
generic `2×2` matrix is not balanced (`M M^T` not scalar) while
`2·orthogonal` is balanced with `M M^T = 4 I`.

### 1.3 Balanced 3-qubit tensors: a single local-unitary orbit (proved)

**Theorem 3 (3 qubits).** Over `C` (and over `R`), a nonzero tensor
`T ∈ C²⊗C²⊗C²` is balanced iff `T` is locally unitarily equivalent to
`GHZ_3 = Δ_2 = |000> + |111>` (up to nonzero scalar).  Consequences:
1. The balanced locus is a single local-unitary orbit; all balanced 3-qubit
   tensors have the same complete labelled bipartition profile: single-party
   cuts flat `1/2` (`x² - x + 1/4`), two-party cuts `(1/2,1/2,0,0)`
   (`x²(x-1/2)²`).
2. Every spectral point and every geometric price is constant on the balanced
   3-qubit locus (by Theorem 3 and Lemma 2); no balanced matched-spectrum pair
   can be separated at `(n,d) = (3,2)`.
3. The 3-qubit W state is unbalanced (`rho_i = diag(2/3,1/3)`) and its `GL`
   orbit contains no balanced representative.

*Proof (self-contained via the Acin normal form).*  Every pure 3-qubit state
is local-unitary equivalent to
```
λ_0|000> + λ_1 e^{iφ}|100> + λ_2|101> + λ_3|110> + λ_4|111>,
λ_i ≥ 0, Σ λ_i² = 1, 0 ≤ φ ≤ π
```
(Acin–Andrianov–Costa–Jane–Tarrach 2001, J. Phys. A 34, 6725; Dür–Vidal–Cirac
2000, PRA 62, 062314).  `core.acin_normal_form_balance_proof` computes all
partial traces **symbolically** (sparse `Q`-polynomials with exact phase
reduction `c²+s²=1`) and verifies the identities
```
P1_00 = l0²,  P1_11 = l1²+l2²+l3²+l4²
P2_00 = l0²+l1²+l2², P2_11 = l3²+l4², P2_01 = l1 l3 e^{iφ} + l2 l4
P3_00 = l0²+l1²+l3², P3_11 = l2²+l4², P3_01 = l1 l2 e^{iφ} + l3 l4
N = l0²+l1²+l2²+l3²+l4².
```
Balance (`P_i = (N/2) I_2`) gives equations `E1..E5` (`E1 = P1_00 - N/2`,
`E2 = P2_00 - N/2`, `E3 = P2_11 - N/2`, `E4 = P3_00 - N/2`,
`E5 = P3_11 - N/2`) and the two complex off-diagonal equations.  The exact
polynomial identities verified by the core are:
```
E2 - E1 = l1² + l2²
E4 - E1 = l1² + l3²
E5 - E1 = l2² + l4² - l0²
E5 - E3 = l2² - l3² .
```
Using `λ_i ≥ 0` (real squares), `E2-E1 = 0` forces `λ1 = λ2 = 0`; then
`E4-E1 = λ3² = 0` forces `λ3 = 0`; then `E5-E1 = λ4² - λ0² = 0` gives
`λ4 = λ0`; finally `N = 2λ0²` and `N = 1` give `λ0 = λ4 = 1/√2`, and both
off-diagonal entries vanish.  The state is `( |000> + |111> )/√2` up to local
unitary phases: `GHZ_3`. ∎

*Exact supporting certificates.*
- `three_qubit`: balance of `Delta_2`, unbalance of `W_3`, exact profiles.
- Cayley hyperdeterminant formula verified exactly against the scaling law
  `Det((A⊗B⊗C)T) = (det A)²(det B)²(det C)² Det(T)` on 12 rational filter
  triples (`hyperdet_scaling_law_checks`, all hold).  `Det(GHZ) = 1` for the
  unnormalised amplitudes `(1,0,...,0,1)` (hence `1/4` for the normalised
  state); `Det(W) = 0`.
- Rational local-orthogonal rotations of `GHZ_3` remain balanced, keep the
  same hyperdeterminant and the same complete profile (3 samples).
- GIT route (independent context, cited): balanced `T` is a critical point of
  the Kempf–Ness function `g ↦ ||g·T||²`, hence `SL_2³`-polystable
  (`arXiv:2503.22633v1` Theorem 2.2, citing Walter 2017 Theorem 3.26).  For
  3 qubits the invariant ring is generated by the degree-4 hyperdeterminant,
  so the null cone is `{Det = 0}` and the non-null semistable locus is the
  `SL`-orbit of `GHZ`.  This route is context only; the Acin proof above is
  self-contained.

### 1.4 3-qutrit balanced matched-spectrum family (proved)

Let `Δ_3 = Σ_{j=0}^2 |jjj>`, `A_3 = Σ_{σ∈S_3} sgn(σ)|σ(0)σ(1)σ(2)>` (the
3×3×3 alternating / 3×3 determinant tensor), and
`U_3 = cw_2 = Σ_{j=1}^2 (|0,j,j>+|j,0,j>+|j,j,0>)` (3-qutrit little Coppersmith–Winograd state; this is NOT the three-qubit W state, which is `U_2`; the Round-16 `U_d`
family at `d = 3`).

**Theorem 4.** `Δ_3`, `U_3`, `A_3` are all balanced and have **identical
complete labelled bipartition profiles** (`charpoly = (x - 1/3)^3` on
single-party cuts; `x^6 (x - 1/3)^3` on two-party cuts).  Their exact tensor
ranks separate them:
- `R(Δ_3) = 3` (flattening rank 3 lower bound and 3 explicit rank-one terms);
- `R(A_3) = 5` (self-contained proof below);
- `rank_C(U_3)=4` (CW03 Q(i) certificate); `rank_Q/rank_R(U_3) ∈ [4,6]` (slice space has no rank-one matrix, so `R ≥ 4`; six
  explicit rank-one terms; exact value not claimed).

Hence `A_3 ≰ Δ_3` and `A_3` is not locally `GL`-equivalent to `Δ_3` (rank
monotonicity).  This upgrades the Round-16 `d = 3` equality observation
(`Δ_3` vs `U_3` flat spectra) to three distinct `GL` orbits with matched
complete bipartition spectra and an exact rank separation.

**Self-contained proof that `R(A_3) = 5`.**

*Upper bound.*  The integral 5-term decomposition
```
A_3 = (e1+e2)⊗(e0+e2)⊗(e0+e1) - e1⊗e0⊗(e0+e1+e2) - e2⊗(e0+e1+e2)⊗e0
      - (e0+e1+e2)⊗e2⊗e1 + e0⊗e1⊗e2
```
(0-based indices; this is the 3×3 determinant formula of the determinant
article and the Krishna–Makam decomposition) is rebuilt exactly in
`a3_rank_certificates` and equals `A_3` coefficientwise.

*Lower bound `R(A_3) ≥ 5`.*  Suppose `A_3 = Σ_{s=1}^r u_s⊗v_s⊗w_s`, `r ≤ 4`.
Let `M_s = v_s⊗w_s` be rank-one matrices and `W = span{M_s}`, `dim W ≤ r`.
The party-`A` slice space `S_A(A_3)` (image of `α ↦ (α⊗I⊗I)A_3`) is the
3-dimensional space of skew-symmetric 3×3 matrices, and
`S_A ⊆ W` because conciseness of `A_3` gives `span{u_s} = C³`.
- If `dim W = 3`, then `W = S_A`, so `W` is spanned by rank-one matrices that
  lie in `S_A`; but no nonzero skew-symmetric 3×3 matrix is rank one: the
  principal 2×2 minors of `[[0,a,b],[-a,0,c],[-b,-c,0]]` are `a², b², c²`
  (exact square-cover certificate in `slice_space_rank_one_certificate`).
- Hence `r = 4` and `dim W = 4`, `W = S_A ⊕ C E` for a nonzero symmetric
  matrix `E` (write `W = S_A ⊕ C M`, `M = E + S_0`, `E = sym(M) ≠ 0`).
  Every rank-one `X ∈ W` writes `X = S + c E` with `S ∈ S_A`; its symmetric
  part is `c E`.  `c = 0` would make `X ∈ S_A` rank one, impossible, so
  rescale `c = 1`: `X = ab^T`, `E = sym(ab^T)`, `S = skew(ab^T)`.
  Let `w ∈ ker E` (`E` has rank ≤ 2, so `w ≠ 0` exists).  From `E w = 0`,
  `a(b·w) + b(a·w) = 0`.  If `a,b` are independent, multiplying by `a` and
  `b` gives a 2×2 linear system with determinant
  `|a×b|² = (a·a)(b·b) - (a·b)² ≠ 0` (Lagrange identity, verified
  symbolically), so `a·w = b·w = 0` and `S w = 0`.  The skew matrices
  annihilating a fixed nonzero `w` form a 1-dimensional space: with
  `S = [[0,a,b],[-a,0,c],[-b,-c,0]]`, the exact identity `S w = v × w` with
  `v = (-c,b,-a)` (verified symbolically) shows `S w = 0` iff `v` is
  proportional to `w`.  If `a,b` are dependent, `X = ab^T` is symmetric and
  `S = 0`.  Thus all rank-one elements of `W` have skew parts in a single
  line `L_E ⊂ S_A` (dimension ≤ 1), so their span is contained in
  `L_E ⊕ C E` (dimension ≤ 2), contradicting `dim W = 4`. ∎

*Slice-space minor certificates.*  `slice_space_rank_one_certificate` computes
all nonzero 2×2 minors of a generic linear combination of an independent
slice basis as exact `Q`-polynomials; for `A_3` and `U_3` the minors contain
nonzero scalar multiples of `λ0², λ1², λ2²`, forcing `λ = 0`, hence no rank-one
matrix.  For `A_3` the slice-space dimension is `3`, giving the intermediate
bound `R(A_3) ≥ 4`; the subspace-span argument above raises it to `5`.

### 1.5 Simultaneous balancing and preservation of matched spectra

`common non-unitary filters do not preserve matching` (proved, exact
counterexample).  `Δ_3` and `A_3` are balanced with `B(Δ_3) = B(A_3)`.  Apply
the same filter `D = diag(1,2,3)` to every party:
- `(D⊗D⊗D) A_3 = det(D) A_3 = 6 A_3`, so `A_3` stays balanced with the same
  profile (`[1, -1, 1/3, -1/27]`);
- `(D⊗D⊗D) Δ_3` has single-party marginal `diag(1/794, 32/397, 729/794)`, not
  balanced, with profile `[1, -1, 47449/630436, -5832/62570773]`.

So `B(T)=B(S)` does not imply `B((⊗g)T)=B((⊗g)S)` for a common filter `g`.
Conversely:
- a common local-unitary filter preserves matching (verified on a rational
  orthogonal 3×3 rotation);
- if `T = (⊗A)T_0`, `S = (⊗A)S_0` with `T_0, S_0` balanced and
  `B(T_0)=B(S_0)`, then applying `A^{-1}` to both balances both and restores
  profile equality.  Thus simultaneous balancing is automatic for jointly
  filtered balanced-matched pairs, but not a consequence of `B(T)=B(S)` alone.

---

## 2. Part (b): locally filtered spectral region `M(T)`

### 2.1 Basic properties (proved)

- **Invariance/closure:** `M((⊗g)T) = M(T)` for `g ∈ GL`; equivalently
  `M(T) = B(cl(GL·T)\{0})`, which is compact.  `B(GL·T)` need not be closed;
  `M(T)` is its closure.
- **Monotonicity under restriction/degeneration:** if `S` is a degeneration of
  `T` (`S ∈ cl(GL·T)`), then `M(S) ⊆ M(T)`; in particular `S ≤ T` implies
  `M(S) ⊆ M(T)`.  Moment-polytope case: `arXiv:2503.22633v1` Proposition 2.7.
- **Determination theorem:** if `M(T) = M(S)`, then for every probability
  distribution `θ` on bipartitions, the CVZ lower quantum functional satisfies
  `E_θ(T) = E_θ(S)` (Definition 3.16: `E_θ(t) = sup_{A_i∈GL} H_θ(A·t)`, with
  `H_θ` continuous in `B`), hence `F_θ(T)=F_θ(S)`.  Likewise every functional
  of the form `sup_{g∈GL} φ(B(g·T))` for continuous `φ` agrees, and all
  gauge/flattening points agree since `B(T) ∈ M(T)`.
- **Boundary/non-closure examples (exact):**
  - `GHZ_3` with `g_t = diag(t,1)` on all parties gives single-party
    eigenvalues `(t^6/(t^6+1), 1/(t^6+1))` (exact formula verified for
    `t=2,3,5`; `1 - p = 1/(t^6+1)`).  Every finite filter of `GHZ_3` has
    single-party marginal rank 2, but the limit `t → ∞` is the pure product
    profile (rank 1).  Hence the boundary profile lies in
    `M(GHZ_3) \ B(GL·GHZ_3)`.
  - `Δ_3` with `g_t = diag(t,1,1)` on all parties has marginal eigenvalues
    `(t^6/(t^6+2), 1/(t^6+2), 1/(t^6+2))` (exact charpoly verified for
    `t=2,3`): finite rank 3, limit pure product profile rank 1.
  - explicit restriction `Δ_2 ≤ Δ_3` via the projection `C³ → C²` on every
    party (verified exact), illustrating `M(Δ_2) ⊆ M(Δ_3)`.

### 2.2 Equality of a balanced profile does NOT imply equality of `M`

**Theorem 5 (independently reproduced; conditional on cited GIT/pencil
lemmas).** For `Delta_4 = Δ_4` (unit tensor of rank 4, local dimension 4) and
`M_2` (2×2 matrix multiplication tensor in the triangle grouping):
1. Both are balanced and `B(Delta_4) = B(M_2)` (`charpoly (x-1/4)^4` on
   single-party cuts, `x^12 (x-1/4)^4` on two-party cuts; all party
   flattening ranks 4).
2. Their moment polytopes differ:
   ```
   p_4 = (u_2 | u_3 | u_4)
       = (1/2,1/2,0,0 | 1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4)
   ```
   satisfies `p_4 ∈ Δ(Delta_4)` and `p_4 ∉ Δ(M_2)`, so
   `M(Delta_4) ≠ M(M_2)`.

*Source theorem.* `arXiv:2503.22633v1` (van den Berg, Christandl, Lysikov,
Nieuwboer, Walter, Zuiddam, *The moment polytope of matrix multiplication is
not maximal*, v1 2025-03-28) Theorem 1.4 for `n = 2, c = 4`: the point
`p_c = (u_2 | u_{c−1} | u_c)` lies in `Δ(U_c) \ Δ(M_n)` whenever
`n² - n + 1 < c ≤ n²`.  The definitions and chain of lemmas are:
- Definition 1.1 / Theorem 1.2: moment polytope `Δ(T)=Δ(cl(GL·T))`, a convex
  polytope (Mumford–Ness, Brion, WDGC13);
- Theorem 2.2 (Kempf–Ness) and Theorem 2.3 (BGO+18 Theorem 3.2): `T` is
  `SL`-semistable iff `(u_a,u_b,u_c) ∈ Δ(T)`;
- Lemma 3.1: `p_c ∈ Δ(T)` iff some `SL`-semistable `S ∈ C²⊗C^{c−1}⊗C^c`
  is a restriction of `T`;
- Corollary 3.5: the `SL`-semistable tensors in `C²⊗C³⊗C⁴` are exactly
  `GL·P_4` (Lemma 3.2 dense pencil orbit [Pok86]; Lemma 3.3 closedness via
  the balanced representative `P'_4`; Lemma 3.4 boundary instability);
- Lemma 3.7 (BCS97 Prop. 14.47): `Delta_4 ≥ P_4`;
- Lemma 3.10: `minrank(P_4) = 3`;
- Lemma 3.11 (with `n = 2, a = 2`): `M_2 ⊵ T` concise in `C²⊗C³⊗C⁴`
  implies `minrank(T) ≤ n(n − floor(sqrt(a−1))) = 2`, using the `n = 2`
  instance of Lemma 3.12 (every 2-dimensional subspace of `2×2` matrices
  contains a nonzero matrix of rank ≤ 1; the determinant of a `2×2` pencil
  is a quadratic over `C`, hence has a root);
- Theorem 1.4 proof: `p_4 ∈ Δ(Delta_4)` since `Delta_4 ≥ P_4`; if `p_4 ∈ Δ(M_2)`
  then `M_2 ⊵ P_4` would give `minrank(P_4) ≤ 2 < 3`, contradiction.

*Independent exact certificates in this lane* (`moment_polytope_separation`):
1. **`P_4 ≤ Delta_4` explicit rational maps.**  Lagrange interpolation at
   `x_s = 0,1,2,3`: `A (2×4)` rows `[1,1,1,1]`, `[0,1,2,3]`; `B (3×4)` rows
   `[1,1,1,1]`, `[0,1,2,3]`, `[0,1,4,9]`; `C (4×4)` columns the coefficient
   vectors of the Lagrange basis polynomials `L_s` (
   `[1,-11/6,1,-1/6]`, `[0,3,-5/2,1/2]`, `[0,-3/2,2,-1/2]`,
   `[0,1/3,-1/2,1/6]`).  Then `(A⊗B⊗C)Delta_4 = P_4` exactly.
2. **`P_4` is balanced by an exact diagonal scaling over
   `Q(sqrt(2),sqrt(3))`.**  `P'_4` has entries `sqrt(4-j)` at `(i=0,j,k=j)`
   and `sqrt(j)` at `(i=1,j,k=j+1)` (1-based `j = 1,2,3`).  Exact `Q23`
   arithmetic verifies `P_A(P'_4) = 6 I_2`, `P_B(P'_4) = 4 I_3`,
   `P_C(P'_4) = 3 I_4` (all trace 12), i.e. `rho_A = I_2/2`, `rho_B = I_3/3`,
   `rho_C = I_4/4`.  The diagonal scalings
   `D_B = diag(sqrt(3), sqrt(6), sqrt(3))`,
   `D_C = diag(1, 1/sqrt(3), 1/sqrt(3), 1)` satisfy
   `P'_4 = (I⊗D_B⊗D_C) P_4` exactly.  Hence `P_4` is `GL`-equivalent to a
   balanced tensor and `p_4 ∈ Δ(P_4) ⊆ Δ(Delta_4)`.
3. **`minrank(P_4) = 3`** (exact): slices of `P_4` are `[I_3 | 0]` and
   `[0 | I_3]`; every nonzero combination `beta_0 S_0 + beta_1 S_1` has a
   3×3 block equal to `beta_0 I_3` or `beta_1 I_3`, hence rank 3.  Symbolic
   determinants `beta_0³`, `beta_1³` recorded; sampled combinations all rank 3.
4. **`n = 2` pencil determinant** is quadratic in the pencil parameter; the
   exact polynomial computation confirms degree 2 (and over `C` any quadratic
   has a root, or the pencil is singular and one slice already has rank ≤ 1).
5. **`M_2` slice positions** recorded exactly; party-`A` slice space is
   `diag(Λ, Λ)` after grouping by `k`, with even ranks `{0,2,4}` only.

*Honest qualification.*  The exact certificates 1–4 are self-contained; the
non-membership `p_4 ∉ Δ(M_2)` is the arXiv:2503.22633v1 Theorem 1.4 result and
depends on the cited Kempf–Ness/uniform-marginals theorem, the matrix-pencil
dense-orbit/closedness lemmas, and the minrank bound.  We do not claim a
purely self-contained proof of the whole chain, only an independent
verification of its exact finite algebraic ingredients.

### 2.3 Balanced matched-spectrum separation for `(Delta_4, M_2)` is equivalent to `ω > 2`

**Theorem 6 (proved, conditional structure explicit).**  For every spectral
point `F` over `C`:
```
Q̃(M_2) ≤ F(M_2) ≤ R̃(M_2),   Q̃(M_2) = 4,   R̃(M_2) = 2^ω,   F(Delta_4) = 4.
```
Hence there exists a spectral point `F` with `F(M_2) ≠ F(Delta_4)` **iff**
`2^ω > 4` **iff** `ω > 2`.

Ingredients:
- `Q̃(M_2) = Q̃(MM_2) = 4`: known asymptotic subrank of the 2×2 matrix
  multiplication tensor (Strassen 1987; Wigderson–Zuiddam survey: "the
  asymptotic subrank of `MM_2` is known to be 4, and so this is the smallest
  point of the asymptotic spectrum"); `R̃(M_2) = 2^ω` (Strassen 1988;
  Wigderson–Zuiddam survey).  `Q̃ = min_φ φ`, `R̃ = max_φ φ`
  (Strassen; CVZ Proposition 1.6).
- `F(Delta_4) = 4` for every spectral point (definition of a spectral point on the
  diagonal/unit tensor `Δ(4)`).
- All CVZ quantum functionals take the value `4` on both `Delta_4` and `M_2`
  (Section 2.4), so the only possible separating spectral points are
  non-quantum points with value `> 4` (or `< 4`; but `Q̃ = 4` excludes `< 4`).
- Under the declared Round-16 conventions `ω` is symbolic and the claimed
  unverified lower bound `ω ≥ 9/4` in Round-16 sources is **not** used.
  Therefore this balanced matched-spectrum separation is **conditional /
  open** (it would follow from any proof of `ω > 2`; conversely, a spectral
  point separating `Delta_4` and `M_2` would prove `ω > 2`).

**Exact self-contained side result:** `Q(M_2) ≤ 3` (single-copy subrank).
Indeed `M_2` has exact rank `≥ 5` (slice space `diag(Λ,Λ)` has no rank-one
matrix; flattening rank 4), while `Δ_4 = Delta_4` has rank 4.  If
`Δ_4 ≤ M_2` with local dims `(4,4,4)`, the flattening-rank equalities force
every local map to be invertible; then `M_2` and `Δ_4` would be
`GL`-equivalent and have equal exact rank, contradicting `R(M_2) ≥ 5 > 4`.
So `Q(M_2) ≤ 3` (and `Q̃(M_2) = 4` is an asymptotic, not single-copy,
statement).  This also reconfirms the Round-16 `M_2` slice obstruction.

---

## 3. Part (c): regularised asymptotic regions and the asymptotic spectrum

### 3.1 Quantum/support functional blindness on balanced tensors (proved)

**Theorem 7 (CVZ quantum functional blindness).** Let `T` be a balanced
tripartite tensor with local dimensions `d = (d_0,d_1,d_2)` (balanced requires
`d_j ≤ d_k d_l` for every `j`).  Then for every probability distribution `θ`
on the 3 unordered bipartitions `b_j = {j}|{k,l}`,
```
E_θ(T) = E^θ(T) = Σ_j θ(b_j) log_2 d_j,   F_θ(T) = F^θ(T) = ∏_j d_j^{θ(b_j)} .
```
In particular every CVZ quantum functional is constant on the entire balanced
tripartite locus (independent of `B(T)`):
- `Δ_3`, `U_3`, `A_3` all have `F_θ = 3^{θ_0+θ_1+θ_2} = 3`;
- `Δ_4`, `M_2` all have `F_θ = 4^{θ_0+θ_1+θ_2} = 4`;
- balanced 3-qubit tensors all have `F_θ = 2`.

*Proof.*  For `k = 3` the set `B` of unordered bipartitions has exactly three
elements, each of the form `{j}|{k,l}`; hence
`P_s(B) = P(B) = P_nc(B)` and CVZ Theorem 3.30 / Corollary 3.31 give
`E^θ = E_θ` (all `θ` are universal spectral points).  By CVZ Definition 3.16,
`E_θ(T) = sup_{A_i∈GL} H_θ(A·T)` where
`H_θ(ψ) = Σ_j θ(b_j) H(rho_j(ψ))` (entropy of a cut equals that of its
complement for a pure state).  For balanced `T`, `H(rho_j(T)) = log_2 d_j`,
attaining the CVZ Theorem 3.19(5) upper bound
`F_θ(T) ≤ ∏_j min{d_j, d_k d_l}^{θ(b_j)} = ∏_j d_j^{θ(b_j)}`; hence equality
and `E_θ(T) = E^θ(T) = Σ_j θ(b_j) log_2 d_j`. ∎

**Support functional for `A_3` (proved).**  The standard-basis support of
`A_3` is the set of 6 permutations of `(0,1,2)`, an antichain in the product
order (all sums equal 3; comparability forces equality).  `A_3` is therefore
oblique, and by CVZ Theorem 2.19 `ζ^θ(A_3) = 2^{H_θ(Φ)}`.  For any `θ`, each
marginal entropy is at most `log_2 3`, and the uniform distribution on the 6
support points has flat marginals `(1/3,1/3,1/3)`; hence `H_θ(Φ) = log_2 3`
and `ζ^θ(A_3) = 3` for every `θ`.  For `M_2` (oblique as the structure tensor
of 2×2 matrix multiplication, CVZ §2), the sandwich
`E_θ ≤ ρ_θ ≤ ρ^θ ≤ E^θ` with `E_θ = E^θ = 2` (i.e. `log_2 4`) gives support
functional `4`.  Obliqueness of `Δ_3`/`Δ_4` is not claimed.

### 3.2 Asymptotic restriction does not determine `M(T)` (independently reproduced)

`arXiv:2503.22633v1` Theorem 1.9 exhibits `S, T` with `S ≲ T` (asymptotic
restriction) and `Δ(S) ⊄ Δ(T)`.  Its first counterexample is exactly our pair
`(Delta_4, M_2)`:
- `Delta_4 ≲ M_2` because `Q̃(M_2) = 4` (asymptotic subrank of `MM_2`), so
  `Delta_4^{⊗n} = Δ_{4^n} ≤ M_2^{⊗(n+o(n))}` for large `n`;
- `Δ(Delta_4) ⊄ Δ(M_2)` by Theorem 1.4 (`p_4` separates them; Section 2.2).

Consequences for part (c):
1. The map `T ↦ Δ(T)` (hence `T ↦ M(T)`) is **not monotone under asymptotic
   restriction** (nor determined by the asymptotic spectrum values), even
   though it is monotone under single-copy restriction and degeneration.
2. The quantum functionals are entropy maximizations over `Δ(T)` (CVZ
   Definition 3.16 / Theorem 3.30): they extract a particular entropy
   optimization from `M(T)`, not the whole region.  Indeed all quantum
   functionals agree on `Delta_4` and `M_2`, while `Δ(Delta_4) ≠ Δ(M_2)` and
   `Delta_4 ≲ M_2`; this is precisely Theorem 1.9 of the source.
3. **What is determined by `M(T)`:** all CVZ lower quantum functionals `E_θ`,
   all singletons/upper quantum functionals in the tripartite regime (where
   upper = lower), gauge/flattening spectral points, and every continuous
   orbit-spectral optimization `sup_{g∈GL} φ(B(g·T))`.
4. **What is not determined / open:** whether arbitrary spectral points in
   the full asymptotic spectrum `Δ_AS` are determined by `M(T)`.  It is open
   whether `Δ_AS` consists only of the quantum functionals (CVZ; explicit
   remark in `arXiv:2503.22633v1` §1.4: if true, `ω = 2` would follow).
   For the balanced matched-spectrum pair `(Delta_4, M_2)`, a spectral point
   containing strictly additional information beyond quantum functionals
   would force `ω > 2` (Theorem 6).  Conversely, if `Δ_AS` equals the quantum
   simplex, no geometric price separates `Delta_4` from `M_2`.

### 3.3 Tensor-power regularisation

For `t ≥ 1`, write `M^{(t)}(T) = M(T^{⊗t})` and
`M^∞(T) = closure(∪_{t≥1} (M^{(t)}(T))^{1/t})` (entrywise `t`-th root in the
spectral coordinates).  Since `B(T^{⊗t})` is the `t`-fold product profile of
`ρ_A(T)^{⊗t}` (nonzero eigenvalues are products), for balanced `T` we have
`T^{⊗t}` balanced with `F_θ(T^{⊗t}) = F_θ(T)^t` by multiplicativity.  The
regularised quantum functionals are determined by the union of the regions
`M^{(t)}(T)`; `M^∞(T)` is constant on asymptotic-equivalence classes only if
`M` were asymptotically monotone, which fails by Theorem 1.9.  The finite
checks of this lane only evaluate the exact single-copy profiles and powers
via charpoly multiplicativity; no asymptotic-region claim is certified
beyond the cited theorems.

---

## 4. Bounded 4-party `d = 2` check (negative, supporting only)

`graph_states_4q_results` enumerates all 64 four-qubit graph states:
- 18 local-Clifford orbits;
- the complete labelled cut-rank profile (GF(2) cut ranks on all 14 labelled
  bipartitions, equivalently the exact flat spectra `1/2^{λ}`) partitions the
  64 graph states into exactly 18 classes, equal to the 18 LC orbits;
- 41 of the 64 graph states are balanced; balance holds iff the graph has no
  isolated vertex (exact tensor marginal check for all 64);
- exact profile computation for the star (GHZ_4) and path `P_4` (4-qubit
  cluster) representatives: both balanced, profiles differ (`complete_profile`
  exact), LC orbits distinct.

This is a bounded `n = 4, d = 2` negative result: within four-qubit graph
states, no non-LU matched-spectrum pair exists (the complete labelled profile
determines the LC orbit, and LC is local unitary).  It is not a general-n
theorem; beyond LC-equivalent families the question remains open.

---

## 5. Sources (exact versions, URLs, theorem numbers)

1. **Matthias Christandl, Péter Vrana, Jeroen Zuiddam**, *Universal points in
   the asymptotic spectrum of tensors*, arXiv:1709.07851 (v3, 2021; journal
   version J. Amer. Math. Soc. 2023).  URL
   <https://arxiv.org/abs/1709.07851>; HTML <https://ar5iv.labs.arxiv.org/html/1709.07851>.
   Used: §1.2 Theorem 1.1 (spectral theorem), Proposition 1.6
   (`Q̃ = min`, `R̃ = max`); §2 Definition 2.1–2.3 (support functionals),
   Theorem 2.4, Theorem 2.10, Theorem 2.15, Definition 2.18 (oblique),
   Theorem 2.19; §3 Definition 3.3 (upper quantum functional), Theorem 3.5,
   Definition 3.15, Definition 3.16 (lower quantum functional), Theorem 3.19
   (in particular item 5 dimension bound), Theorem 3.24, Definition 3.29,
   Theorem 3.30, Corollary 3.31, Theorem 3.34, Theorem 3.35, §4 Example 4.3
   (tight tensors).  Checked against the ar5iv HTML (theorem numbering as
   printed in the HTML).
2. **Maxim van den Berg, Matthias Christandl, Vladimir Lysikov, Harold
   Nieuwboer, Michael Walter, Jeroen Zuiddam**, *The moment polytope of
   matrix multiplication is not maximal*, arXiv:2503.22633v1 (2025-03-28).
   URL <https://arxiv.org/abs/2503.22633>.  Used: Definition 1.1, Theorem 1.2,
   Theorem 1.4, Corollary 1.5, Theorem 1.8, Theorem 1.9, Theorem 2.2
   (Kempf–Ness; citing Walter 2017 Theorem 3.26), Theorem 2.3 (BGO+18
   Theorem 3.2), Proposition 2.7, Lemma 3.1, Lemma 3.2 (Pok86), Lemma 3.3,
   Lemma 3.4, Corollary 3.5, Definition 3.6, Lemma 3.7 (BCS97 Prop 14.47),
   Definition 3.8 (minrank), Lemma 3.9, Lemma 3.10, Lemma 3.11, Lemma 3.12.
   **Primary source of Theorems 1.4/1.9 used in §2.2 and §3.2.**  Preprint
   (v1, not peer-reviewed in the worktree); treated as a cited external
   theorem with independently verified finite algebraic ingredients.
3. **Peter Bürgisser, Cole Franks, Ankit Garg, Rafael Oliveira, Michael
   Walter, Avi Wigderson**, *Efficient Algorithms for Tensor Scaling, Quantum
   Marginals, and Moment Polytopes*, FOCS 2018, pp. 883–897,
   DOI 10.1109/FOCS.2018.00088, arXiv:1804.04739.  URL
   <https://arxiv.org/abs/1804.04739>.  Used as background for tensor scaling,
   weak membership for moment polytopes, Kempf–Ness/uniform marginals
   (as cited inside arXiv:2503.22633v1).
4. **Michael Walter, Brent R. Doran, David Gross, Matthias Christandl**,
   *Entanglement Polytopes: Multiparticle Entanglement from Single-Particle
   Information*, Science 340 (2013) 1205–1208, arXiv:1208.0365v4.  URL
   <https://arxiv.org/abs/1208.0365>.  Used: entanglement polytope definition,
   3-qubit and 4-qubit polytopes, moment-polytope convexity context.
5. **G. Kempf, L. Ness**, *The length of vectors in representation spaces*,
   in Algebraic Geometry (Springer LNM 732, 1979) 233–243; **D. Mumford,
   J. Fogarty, F. Kirwan**, *Geometric Invariant Theory*, 3rd ed., Springer
   1994.  Standard statements used via arXiv:2503.22633v1 Theorem 2.2.
6. **A. Acín, A. Andrianov, L. Costa, E. Jané, J. I. Latorre, R. Tarrach**,
   E. Jané, J. I. Latorre, R. Tarrach, *Three-qubit pure-state canonical
   forms*, J. Phys. A 34 (2001) 6725–6735, DOI
   10.1088/0305-4470/34/35/301.  URL
   <https://iopscience.iop.org/article/10.1088/0305-4470/34/35/301>.  Used for
   the 5-parameter 3-qubit normal form in Theorem 3.
7. **W. Dür, G. Vidal, J. I. Cirac**, *Three qubits can be entangled in two
   inequivalent ways*, Phys. Rev. A 62 (2000) 062314, arXiv:quant-ph/0005115.
   URL <https://arxiv.org/abs/quant-ph/0005115>.  Used for the GHZ/W
   classification context (not needed for the Acin proof itself).
8. **Siddharth Krishna, Visu Makam**, *On the tensor rank of the 3×3
   permanent and determinant*, Electron. J. Linear Algebra 37 (2021) 425–433,
   arXiv:1801.00496.  URL <https://arxiv.org/abs/1801.00496>.  Used for exact
   rank 5 of the 3×3 determinant tensor `A_3` context; our lane supplies an
   independent 5-term integral decomposition and a self-contained rank ≥ 5
   proof.
9. **Murray R. Bremner, Jiaxiong Hu**, *On Kruskal's theorem that every
   3×3×3 array has rank at most 5*, Linear Algebra Appl. 439 (2013) 401–421,
   arXiv:1209.1553.  URL <https://arxiv.org/abs/1209.1553>.  Context for
   maximum rank 5 of 3×3×3 arrays.
10. **Volker Strassen**, *The asymptotic spectrum of tensors*, J. reine
    angew. Math. 384 (1988) 102–152; *Relative bilinear complexity and matrix
    multiplication*, J. reine angew. Math. 375/376 (1987) 406–443.
    Metadata via Wigderson–Zuiddam; `Q̃(MM_2)=4`, `R̃(MM_2)=2^ω` cited via
    the survey below.
11. **Avi Wigderson, Jeroen Zuiddam**, *Asymptotic spectra: theory,
    applications and extensions* (2025 draft / Bull. AMS), URL
    <https://staff.fnwi.uva.nl/j.zuiddam/papers/convexity.pdf> and
    <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>.
    Used for the explicit statement that the largest point of the spectrum of
    `MM_2` is `2^ω` and the smallest is `Q̃(MM_2)=4`.
12. **Jeroen Zuiddam**, *Subrank* (talk notes, 2024), URL
    <https://staff.science.uva.nl/j.zuiddam/talks/subrank4jul2024.pdf>.
    Used for `Q̃(⟨n,n,n⟩)=n²`.

---

## 6. Open questions, proof gaps, residual risks

1. **Unconditional balanced separation.** No balanced matched-spectrum pair
   with an unconditional distinct geometric price is certified.  The pair
   `(Delta_4, M_2)` reduces the problem to `ω > 2` over the full spectral-point
   class; the Round-16 Euclidean spectral point is a particular point and is
   not identified in the sources.
2. **Full asymptotic spectrum vs quantum simplex.** Open whether
   `Δ_AS(C)` consists only of quantum functionals; a positive separation of
   `(Delta_4, M_2)` would prove `ω > 2`, and the conjecture `Δ_AS = quantum
   simplex` would imply `ω = 2`.
3. **`p_4 ∉ Δ(M_2)` proof chain.** Independently verified exact finite
   ingredients, but the cited GIT lemmas (uniform marginals ⇔ semistability,
   dense pencil orbit, boundary instability, minrank degeneration bound) are
   external and not reproved here.
4. **Support functionals for `Δ_3`/`Δ_4`.** Obliqueness is not decided; only
   `A_3` (antichain support) and `M_2` (cited matrix multiplication structure
   tensor) are used.
5. **`rank_Q/rank_R(U_3)`** is bracketed in `[4,6]`; `rank_C(U_3)=4` is certified by CW03; exact Q/R rank not settled.
6. **Four-party isospectral families.** The `n = 4` check covers graph states
   only; the question of a genuinely connected four-party balanced
   matched-spectrum pair with distinct prices remains open (other Round-17
   lanes target it).
7. **`M(T)=M(S)` and arbitrary spectral points.** We proved equality of `M`
   determines all orbit-entropy/quantum functionals; whether equality of `M`
   implies equality of *all* spectral points is not established (and would
   require ruling out spectral points beyond orbit-spectral data; related to
   the open `Δ_AS` question).
8. **Finite checked caps.** All exact checks are bounded (`d ≤ 4`, `n ≤ 4`,
   64 graph states, charpoly size ≤ 16) and support, never replace, the
   symbolic proofs.
