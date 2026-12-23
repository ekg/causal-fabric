# Round-17 lane `isospectral` — connected four-party isospectral tensor families

Owner: `round17-isospectral` · round 17 · active goal `my00tti9-z7em1j`.
Owned paths: `experiments/round17_isospectral/`,
`tests/test_round17_isospectral.py`.
Command: `python3 -m experiments.round17_isospectral.run_all`.
Test command: `python3 -m pytest -q tests/test_round17_isospectral.py`.

All central computations are exact: integers, `fractions.Fraction`, and the
cyclotomic ring `Q[z]/(z^4+1) = Q(zeta_8)`. There is **no floating point, no
randomness, no wall clock, and no sibling-lane import**. Bounded finite checks
support proofs and never prove asymptotic or all-`n` statements. Source results
are cited with exact URLs/versions/theorem numbers and are never silently
promoted to independent theorems. Status labels: **proved**, **independently
reproduced**, **numerically supported** (unused), **conjectural**, **refuted**.

---

## 1. Definitions, fields, hypotheses, caps

For a nonzero tensor `T in V_1 ⊗ ... ⊗ V_4` with labelled local dimensions
`d_1,...,d_4` and `rho_A(T) = Tr_{A^c}|T><T| / <T,T>` for every
`empty != A proper subset {0,1,2,3}`, define the complete **labelled**
bipartition spectral profile

```
B(T) = (Spec rho_A(T))_{A nonempty proper subset of {0,1,2,3}}
```

including multiplicities, zero eigenvalues, and labelled cut identity (both
`A|A^c` and `A^c|A`, 14 labelled cuts for 4 parties; spectra of complementary
cuts agree for a pure state and are checked separately in the code).

- **Fields:** amplitudes over `Q` (integers `1`, or rationals `1/d` with
  phases `±1`); spectra over `Q`; Fourier certificate in `Q[z]/(z^4+1)`.
- **Spectral signature** used for equality of spectra:
  `(rank, flat, nonzero_eigenvalue, zeros, dim_A)` where `flat` means all
  `rank` nonzero eigenvalues of `rho_A` are equal (checked exactly via the
  cleared-denominator Gram identity `r * Gint^2 = tr(Gint) * Gint`).
- **Restriction preorder:** `S <= T` iff `S = (A_1 ⊗ A_2 ⊗ A_3 ⊗ A_4) T` with
  `A_i in GL(V_i)`.
- **Connected / no product padding (operational):** no party-cut factorization
  (every nontrivial cut has flattening rank `> 1`), plus a directly
  indecomposable finite group for the group-tensor family. Internal
  local-dimension tensor factorization (`V_i = A_i ⊗ B_i`) is **not** excluded
  by `B` and is recorded as open.
- **Tensor rank:** exact rank over `Q`/`C`. Border rank is only claimed when it
  is squeezed between an exact rank upper bound and the flattening lower bound.
- **Caps** (`results.json["parameters"]["caps"]`): group order 8; 14 labelled
  cuts; twisted group order 4; OA orders 3 and 4 (supports 9 and 16); LU
  invariant degree 4; main-effect rows 16; 3-party algebra dimension 4;
  4,096 cyclotomic tuples. Bounded checks are certificates only.

---

## 2. Family I — 4-party group tensors `T_G`

For a finite group `G` of order `d` with multiplication table and inverse map,
define over `Q` (integer amplitudes)

```
T_G = sum_{a,b,c in G} |a, b, c, (abc)^{-1}>  =  sum_{abcd=e} |a,b,c,d> .
```

Support is `d^3` (512 at `d = 8`), all coefficients `1`. Local dimensions are
`d` at all four parties. Exact code builds the multiplication tables of
`Z_8`, `D_4` and `Q_8`, verifies group axioms (closure, associativity, identity,
inverses), support size, and direct indecomposability (no nontrivial normal
`H, K` with `H ∩ K = {e}` and `HK = G`; certificate for all three).

### 2.1 Proved spectral structure

For **abelian** `G`: `abcd = e` iff `a+b+c+d = 0` in additive notation. For any
nontrivial labelled cut `A|A^c`, the condition depends only on the sum of the
coordinates in `A` and the sum in `A^c`, so the flattening matrix is a block
all-ones matrix with `|G| = d` distinct row classes, rank `d`, and exact
nonzero spectrum `1/d` repeated `d` (all cuts flat). In particular all abelian
groups of the same order are mutually isospectral.

For **nonabelian** `G` at order 8 (`D_4`, `Q_8`), exact computation of all 14
labelled cuts gives:

| cut type | rank | flat | nonzero eigenvalue | zeros | dim_A |
|---|---|---|---|---|---|
| `1|3` (all four) | 8 | true | `1/8` (x8) | 0 | 8 |
| aligned `2|2` `{0,1}|{2,3}`, `{2,3}|{0,1}`, `{0,3}|{1,2}`, `{1,2}|{0,3}` | 8 | true | `1/8` (x8) | 56 | 64 |
| crossing `2|2` `{0,2}|{1,3}` (complement `{1,3}|{0,2}`) | 20 | **false** | not flat | 44 | 64 |

The aligned cut `{0,1}|{2,3}` sees `(ab)(cd) = e`, which depends only on `ab`
and `cd`, giving rank `d`; the crossing cuts interleave the noncommutative
product and increase the rank to 20 with a non-flat spectrum. Exact profiles:
`D4 == Q8` on all 14 labelled cuts (isospectral); `Z8 != D4` and `Z8 != Q8`
(crossing cut rank 8 flat vs 20 non-flat).

**Refuted naive claim (honest negative):** the natural hope that the group
tensor of any group of order `d` is all-cuts flat rank `d` (and that an
abelian/nonabelian pair of the same order separates tensor rank with matched
`B`) is **refuted** by exact computation: `Z_8` and `D_4`/`Q_8` are **not**
isospectral. The only isospectral group pair found at order 8 is `D_4` vs
`Q_8`, and their complex group algebras are isomorphic.

### 2.2 Tensor-rank bounds (cited classical algebra)

- **Abelian `G`:** Fourier decomposition
  `delta_{a+b+c+d=0} = (1/d) sum_{k=0}^{d-1} zeta_d^{k(a+b+c+d)}` writes
  `T_G = (1/d) sum_k u_k ⊗ u_k ⊗ u_k ⊗ u_k` with `d` rank-one terms, while any
  flattening has rank `d`; hence `R(T_G) = d` exactly. For `Z_8` this is
  certified in `Q[z]/(z^4+1)` over all 4,096 tuples (0 mismatches):
  `R(T_{Z_8}) = 8`.
- **Group-to-algebra lower bound (proved here):** group parties `(1,2)|3|4`,
  apply the linear map `L(|a,b>) = |ab>` on the grouped leg and inversion on the
  last leg. Since `#{(a,b): ab = g} = d` for every `g`,
  `(L ⊗ I ⊗ inv) S = d * M_G` where `M_G = sum_{a,b} |a,b,ab>` is the group
  algebra multiplication tensor. Grouping legs and applying linear maps cannot
  increase tensor rank, so `R(T_G) >= R(C[G])`. Verified coefficient-wise for
  `Z_8, D_4, Q_8` (0 mismatches).
- **`D_4` and `Q_8`:** `C[D_4] ≅ C[Q_8] ≅ C^4 ⊕ M_2(C)` (irrep degrees
  `1,1,1,1,2`; conjugacy class count `5`; `sum d_lambda^2 = 8`, all verified
  exactly). Alder–Strassen 1981 gives
  `R(C[D_4]) = R(C[Q_8]) >= 2*8 - 5 = 11`; Strassen 1969 (`rank(M_2) <= 7`)
  plus four 1-dimensional characters gives `<= 4*1 + 7 = 11`, so both equal
  **11 exactly**. Hence `R(T_{D_4}) >= 11`, `R(T_{Q_8}) >= 11`; trivial
  irrep-expansion bound `sum_lambda d_lambda^5 = 4 + 32 = 36` gives
  `11 <= R(T_{D_4}), R(T_{Q_8}) <= 36` (exact values open).
- Because `C[D_4] ≅ C[Q_8]`, the isospectral pair `D_4, Q_8` gives the **same**
  algebra rank 11; no matched-`B` tensor-rank separation is obtained in the
  4-party group family. Whether the two 4-party tensors are LU-equivalent is
  left open.

### 2.3 1-uniform restriction rigidity (proved)

**Lemma.** Let `T, S` be nonzero tensors with all single-party reductions
`rho_i(T) = I_{d_i}/d_i` and `rho_i(S) = I_{d_i}/d_i`. If
`S = (A_1 ⊗ ... ⊗ A_n) T` with `A_i in GL(V_i)`, then every `A_i` is a nonzero
scalar times a unitary (`A_i A_i^dagger` proportional to `I`); hence
restriction between 1-uniform tensors is exactly local unitary equivalence up
to scalars.

*Proof.* For invertible `A_i`, tracing out all parties but `i` gives
`rho_i((⊗ A_j)T) = A_i rho_i(T) A_i^dagger / Tr(A_i rho_i(T) A_i^dagger)`.
Substituting `rho_i(T) = I/d_i` and `rho_i(S) = I/d_i` yields
`A_i A_i^dagger = c_i I`; polar decomposition gives `A_i = c_i' U_i` with `U_i`
unitary. ∎

**Consequence:** for two isospectral 1-uniform tensors that are not LU
equivalent, neither restricts to the other (**restriction incomparability**),
so no restriction monotone quantity can order them. This applies to the
`D_4/Q_8` group tensors (if non-LU), to the OA/AME phase pair below (non-LU
certified exactly), and to the twisted-family pair (LU status open). It does
**not** imply equality or inequality of geometric prices.

---

## 3. Family II — orthogonal-array AME(4,d) phases (connected, all cuts maximally mixed)

Let `L_1, L_2` be a pair of orthogonal Latin squares of order `d` (equivalently
an irredundant orthogonal array `IrOA(d^2, 4, d, 2)`), and let
`alpha_{ij} in U(1)` be arbitrary phases. Define

```
|T(alpha)> = (1/d) sum_{i,j} alpha_{ij} |i, j, L_1(i,j), L_2(i,j)> .
```

**Theorem (reproduced/independently verified).** For every choice of phases with
`|alpha_{ij}| = 1`, every labelled nontrivial bipartition is maximally mixed:
`rho_A = I_{d^{|A|}} / d^{|A|}`. Hence `B(T(alpha))` is independent of all
phases and of the chosen OLS: `1|3` cuts have flat spectrum `(1/d)` repeated
`d`; `2|2` cuts have flat spectrum `(1/d^2)` repeated `d^2`; zero eigenvalues
`d^{|A|} - d^{min(|A|,4-|A|)}`. This is the `k = 2` case of the
Goyeneche–Życzkowski orthogonal-array construction (arXiv:1404.3586, Theorem 2
and Eq. (9); see §8). The code independently certifies it exactly for
`d = 3` (`OA(9,4,3,2)` from `Z_3`) and `d = 4` (`OA(16,4,4,2)` from `GF(4)`)
and all 14 labelled cuts.

**Connected / no padding:** all `1|3` flattening ranks are `d` (full local
dimension) and all `2|2` flattening ranks are `d^2` (full), so every cut has
rank `> 1`; no party-cut factorization exists. The support has minimal size
`d^2`.

**Constant rank (negative finding):** minimal support `d^2` plus balanced
flattening rank `d^2` forces `R(T(alpha)) = d^2` and border rank `d^2` for every
phase assignment. Thus tensor rank and border rank do **not** separate this
family; all reduced-density spectral functionals (entropy, Rényi, moments,
flattening-rank points) are also constant.

### 3.1 Exact LU-inequivalence certificate at `d = 4` (independent reproduction)

Use the `d = 4` OA from `GF(4)`: `(i, j, i+j, i+ω j)` with `ω^2 = ω+1`. Compare

- `T_+`: all phases `+1`;
- `T_-`: phase `-1` at the single row `(i,j) = (0,0)`, all others `+1`.

Both have identical complete labelled `B` (verified). The degree-4 polynomial
LU invariant `A(σ,τ,ρ,λ)` of Rather–Ramadas–Kodiyalam–Lakshminarayan
(arXiv:2212.06737v2, Eq. (19)–(21) with the Latin-square permutations
`σ=(1234)`, `τ=(2143)`, `ρ=(3412)`, `λ=(4321)`) evaluates exactly (integer
unitary-scale amplitudes `±1`; state amplitudes are `±1/4`) to:

- `T_+`: **256** (normalized `256/4^8 = 1/256`);
- `T_-`: **208** (normalized `208/4^8 = 13/4096`);
- difference `48/65536 = 3/4096`.

Using a formal phase `alpha` at row `(0,0)` the code computes the exact Laurent
polynomial

```
183 + 12 alpha + 12 conj(alpha) + 48 alpha conj(alpha) + alpha^4 conj(alpha)^4,
```

which on `|alpha| = 1` reduces to `232 + 12(alpha + conj(alpha)) =
8(29 + 3 cos theta)`, reproducing Eq. (22) of arXiv:2212.06737v2 at
`theta = 0` (256) and `theta = pi` (208). Therefore `T_+` and `T_-` are **not
LU equivalent** despite identical complete labelled spectra, and by the
1-uniform restriction rigidity lemma they are **restriction-incomparable in
both directions**. The 1-parameter enphasing family
`alpha_{0,0} = e^{i theta}` is a continuous deformation with constant complete
`B` and infinitely many LU classes (Rather et al. Theorem 2, `d >= 4`).

### 3.2 Local-diagonal gauge and `d = 3` consistency

The local diagonal phase gauge is the span of `1 + 4(d-1)` single-column
functions on the `d^2` OA rows. Exact rational rank:

- `d = 3`: rank `9` out of `9` rows (full gauge); all phase patterns are
  absorbable by local diagonal unitaries, consistent with the unique LU class
  of AME(4,3) (arXiv:2212.06737v2 Theorem 1). No non-LU isospectral pair can
  be built at `d = 3` from the OA support.
- `d = 4`: rank `13` out of `16` rows (3-dimensional gauge complement); the
  single-row flip has augmented rank `14`, so it is **outside** the local
  diagonal gauge (and non-LU by the Eq. (21) invariant anyway).

Numbers match the published structural threshold `d^2 > 4d - 3` for
phase-inequivalence (equality at `d = 3`, strict for `d >= 4`).

---

## 4. Family III — twisted group-basis algebra states (connected, phase-blind `B`)

On `G = Z_2 x Z_2` (`d = 4`) define for phases `alpha(a,b)` of modulus 1

```
T_alpha = sum_{a,b in G} alpha(a,b) |a, b, a+b, a+b> .
```

The support is the multiplication graph `{(a,b,a+b,a+b)}` (16 terms). Exact
computation for the trivial cocycle (`alpha = 1`, algebra `C^4`) and the
alternating cocycle `alpha(a,b) = (-1)^{a_1 b_2 + a_2 b_1}` (a coboundary:
`alpha(a,b)=f(a)f(b)f(a+b)` with `f(a)=(-1)^{a_1 a_2}`, so its algebra is
`C^4`, NOT `M_2(C)`; corrected by Wave-4 `R17FOUR2-02/03`) gives identical
complete labelled spectra:

- `1|3` cuts: flat `1/4` repeated 4, rank 4;
- aligned `2|2` `{0,1}|{2,3}`: flat `1/4` repeated 4, rank 4, zeros 12;
- crossing `2|2` `{0,2}|{1,3}`, `{0,3}|{1,2}`: flat `1/16` repeated 16, rank 16.

All cuts have rank `> 1`: connected, no party-cut padding. Crossing-cut
flattening is a scaled permutation matrix of full rank `16 =` support size, so
exact tensor rank is **16 for every phase choice** (no rank separation). The
Eq. (21) invariant evaluates to 256 for both phases: **it does not separate**
the trivial and cocycle tensors (honest negative; LU-equivalence status open).
The construction nonetheless shows that `B` is blind to a nontrivial
associative-algebra cocycle (`C^4` vs `M_2(C)`): the alternating pair is actually LU-equivalent (both `C^4`); the genuine
`M_2(C)` algebra arises for the distinct Pauli cocycle
`omega(a,b)=(-1)^{a_1 b_2}` and yields a non-LU/non-GL connected balanced
matched-`B` pair (`R17FOUR2-04..06`).

---

## 5. Obstruction: the 3-party isospectral rank separation does not lift to 4 parties

The elementary 3-party pair on local dimension 4 **is** isospectral with
different tensor rank:

- `M_{C^4} = sum_{a,b} |a, b, a+b>` (group basis, support 16): all three
  `1|2` cuts flat `1/4` repeated 4; exact rank `4` (Fourier decomposition plus
  flattening lower bound).
- `M_{M_2} = sum_{i,j,l} |E_{ij}, E_{jl}, E_{il}>` (matrix-unit basis, support
  8): all three `1|2` cuts flat `1/4` repeated 4; exact rank `7` (`M_2`
  multiplication: Strassen 1969 upper, Winograd 1971 lower).

Both natural 4-party extensions fail to preserve the matched spectrum together
with the rank gap:

1. **Split party 3** (`dim 4 -> 2 x 2` binary basis): the 4-party tensors are
   not isospectral. Cuts `{0,2},{1,3}` have rank `4` (eig `1/4`) for `C^4` vs
   rank `2` (eig `1/2`) for `M_2`; cuts `{0,3},{1,2}` have rank `4` (eig
   `1/4`) vs rank `8` (eig `1/8`).
2. **Duplicate party 3 into party 4**: in the matrix-unit basis the two
   tensors are not isospectral (`{0,2}` rank `16` eig `1/16` vs rank `8` eig
   `1/8`); in the group/cocycle basis all phases match spectra but the crossing
   flattening rank equals the support size `16`, forcing tensor rank `16` for
   every phase choice (Section 4).

Consequently the naive 3-to-4 lifts do not produce a connected 4-party
matched-`B` rank separation; this obstruction is preserved as a negative
result.

---

## 6. Summary of no-go / obstruction theorems and positive separations

**Proved positive results**

1. `D_4` and `Q_8` 4-party group tensors are connected and have identical
   complete labelled spectra on all 14 cuts (exact, non-flat crossing rank 20).
2. OA/AME(4,4) phase pair `T_+`, `T_-` are connected (all cuts full rank) and
   have identical complete labelled spectra (all cuts maximally mixed) but are
   non-LU by the exact degree-4 polynomial invariant (256 vs 208) and hence
   restriction-incomparable.
3. 1-uniform restriction rigidity lemma (restriction = LU up to scalars);
   applies to all 1-uniform isospectral families.
4. Twisted group-basis family `T_alpha`: connected, complete `B` independent of
   unit phases (including a nontrivial algebra cocycle), exact rank constant
   `d^2 = 16`.

**Proved negative/obstruction results**

- `Z_8` vs `D_4`/`Q_8` are **not** isospectral: naive abelian-vs-nonabelian
  rank separation refuted.
- `D_4` vs `Q_8` isospectral but `C[D_4] ≅ C[Q_8]` gives equal algebra rank 11;
  no separation.
- Minimal-support OA/AME family: exact tensor rank = border rank = `d^2`
  constant; all marginal/entropy spectral functionals constant.
- Twisted group-basis family: rank constant 16; Eq. (21) invariant does not
  distinguish trivial vs cocycle phases.
- 3-party isospectral rank pair (`C^4` rank 4 vs `M_2` rank 7) does not lift to
  4 parties by party splitting or output duplication.

**Open questions / proof gaps**

- Exact tensor ranks of `T_{D_4}`, `T_{Q_8}` (only `11 <= R <= 36`) and whether
  they are LU-equivalent.
- Whether two finite groups of order 16 (or larger) give isospectral 4-party
  group tensors with different `R(C[G])`: order 8 has no such pair.
- Resolved by Wave-4: trivial vs alternating are LU-equivalent (coboundary);
  trivial vs Pauli cocycle are non-LU/non-GL via partial-transpose rank 4 vs16
  (`R17FOUR2-02..06`).
- Internal local-dimension tensor factorization of group tensors is not
  excluded by `B`.
- **Geometric price separation is not established** for any 4-party family
  here: Round-16 Euclidean price is `H(T;x) = W(S) log2 F_S(T)` with an
  unspecified spectral point `F_S` (source Theorem 1.1). Restriction
  incomparability gives no order; all marginal spectral points coincide on the
  AME family. A separating non-marginal spectral point (if one exists) is open.
- Any unconditional `P_E(T) != P_E(S)` for these connected 4-party isospectral
  families remains conjectural/open (not claimed).

---

## 7. Literature comparison (primary sources, exact versions/theorems)

1. **Goyeneche, Życzkowski**, *Genuinely multipartite entangled states and
   orthogonal arrays*, arXiv:1404.3586 (2014-04-14), Phys. Rev. A 90, 022316
   (2014), <https://arxiv.org/pdf/1404.3586>: **Theorem 2** (every index-unity
   `OA(r,N,d,k)` is irredundant and yields a `k`-uniform state when
   `k <= N/2`); **Eq. (9)** gives the phase-weighted IrOA state
   `1/sqrt(r) sum_j e^{i theta_j} |s_j>`, which is `k`-uniform. Used for the
   arbitrary-phase OA/AME theorem (`N = 4, k = 2`, `r = d^2`).
2. **Rather, Ramadas, Kodiyalam, Lakshminarayan**, *Absolutely maximally
   entangled state equivalence and the construction of infinite quantum
   solutions to the problem of 36 officers of Euler*, arXiv:2212.06737v2
   (2023-09-14), Phys. Rev. A 108, 032412 (2023),
   <https://arxiv.org/html/2212.06737v2>: **Theorem 1** (unique LU class of
   AME(4,3)); **Theorem 2** (infinitely many LU classes of AME(4,d) for
   `d >= 4`); **Eq. (19)–(21)** complete LU polynomial invariants and the
   explicit degree-4 Latin-square invariant; **Eq. (22)** invariant value
   `8(29 + 3 cos theta)` for `P_16(theta)`. Independently reproduced exactly
   for `d = 4` (256 and 208 at `theta = 0, pi`; Laurent polynomial in
   Section 3.1).
3. **Alder, Strassen**, *On the algorithmic complexity of associative
   algebras*, Theoretical Computer Science 15 (1981) 201–211,
   <https://doi.org/10.1016/0304-3975(81)90070-0>: **Theorem** (Alder–Strassen
   bound) `R(A) >= 2 dim A - t(A)` for a finite-dimensional associative algebra
   with `t(A)` maximal two-sided ideals. Used for `R(C[D_4]) = R(C[Q_8]) >= 11`
   (`dim = 8`, `t = 5`).
4. **Strassen**, *Gaussian elimination is not optimal*, Numerische Mathematik
   13 (1969) 354–356, <https://doi.org/10.1007/BF02165411>: `rank(M_2) <= 7`.
5. **Winograd**, *On multiplication of 2 x 2 matrices*, Linear Algebra and its
   Applications 4 (1971) 381–388,
   <https://doi.org/10.1016/0024-3795(71)90009-7>: `rank(M_2) >= 7`.
6. **Higuchi, Sudbery**, arXiv:quant-ph/0110083, Phys. Lett. A 307 (2003)
   152–156 (as cited by Rather et al. 2023): no AME(4,2); context only
   (minimal local dimension for 4-party AME OA states is `d = 3`).

**Priority/novelty scope (honest):** the OA/AME enphasing construction and the
degree-4 LU invariant are published; the `D_4/Q_8` isospectrality, the
`Z_8`-vs-`D_4` non-isospectrality refutation, the twisted group-basis family,
the 3-to-4 obstruction, the restriction rigidity lemma application, and all
exact rational/cyclotomic certificates are lane reconstructions. No broad
priority claim is made.

---

## 8. Deterministic reproduction and test coverage

`python3 -m experiments.round17_isospectral.run_all` writes
`data/results.json` and `manifest.json` with SHA-256 of the results and all
owned source files. `tests/test_round17_isospectral.py` checks: schema and
claim ledger (9 columns, allowed statuses, owner/round), no float/complex
literals in lane code, no sibling imports, manifest hashes match committed
files, deterministic rerun equals committed JSON, and independent exact
re-checks of the group spectra, cyclic Fourier identity, OA spectra, LU
invariant values, twisted family, and 3-to-4 obstruction. Bounded exact
computations are certificates only; no asymptotic or all-`n` statement is
promoted from them.


## Exact characteristic-polynomial certificate for D4/Q8 (remediation)

`cut_spectrum` now commits the full monic characteristic polynomial
`charpoly` (descending coefficients, exact Fractions) of the normalized
reduced state on every one of the 14 labeled cuts for every group tensor,
computed by exact Faddeev–LeVerrier on the distinct-row Gram matrix and
multiplying by the appropriate zero-root factor. For the non-flat crossing cut
`{0,2}|{1,3}` of `D4` and `Q8`, both full degree-64 polynomials are identical
(leading `1`, trace coefficient `-1`, zero multiplicity 44); all 14 cut
polynomials agree pairwise. This replaces the earlier weaker rank/trace/flatness
comparison with an exact full-spectrum certificate.
