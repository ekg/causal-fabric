# Round-18 lane `round18_operator_matroids` — noncommutative rank, slice-space maxrank, matched-spectrum monotone separation, shear/sheaf/duality no-gos

Owner: `round18-operator-matroids` · round 18 · claim prefix `R18OPMAT-` ·
directory `experiments/round18_operator_matroids/` ·
runner `python3 -m experiments.round18_operator_matroids.run_all` ·
tests `python3 -m pytest -q tests/test_round18_operator_matroids.py` ·
base `c1ff9c7`.

Owned paths only: `experiments/round18_operator_matroids/**` and
`tests/test_round18_operator_matroids.py`.  Committed sibling lanes and root
documents are read as text only (never imported, executed or edited).  All
lane arithmetic is exact: Python `int` and `fractions.Fraction`, plus finite
field `GF(3)` rank enumeration for labelled incidence certificates.  There is
**no floating point, no randomness, no wall clock, no third-party numerical
library and no sibling-lane import** anywhere in this lane.

**Startup primary-literature searches (before any lane edit).**
`web_search` response ids: `my0tupus92r2r9`, `my0tur0lv33x9u`.
`fetch_content` response ids: `my0tvds1q3mfzg` (arXiv:1606.06701 abstract),
`my0tveuiscvdek` (Derksen–Makam author PDF full text),
`my0tvm3xmjdp91` (Ivanyos–Qiao–Subrahmanyam HTML v6),
`my0tvlkgowhotv` (Garg–Gurvits–Oliveira–Wigderson HTML).  One publisher page
(tandfonline DOI) returned HTTP 403 and was not used.

Status labels: **proved**, **independently reproduced**, **conjectural/open**,
**refuted**.  Bounded computations have declared caps and certify finite
facts only.

---

## 0. Short verdict

The lane attacks campaign 3 from the operator/matroid side beyond the
already-refuted non-monotone candidates: noncommutative rank of slice spaces,
slice-space maximal rank, multiplicativity/monotonicity axioms, low-rank
incidence, a sheaf-like kernel-incidence invariant, and trace-orthogonal
duality.

1. **New exact monotone invariants.**  For a tensor `T` with slice space
   `W(T) subset Mat_d(Q)` (primary schemes declared below), three natural
   slice-space functionals were audited over `Q`:
   - `dim W` is normalized, GL-invariant, restriction-monotone,
     multiplicative and additive, hence a **class-K gauge spectral point**
     (CVZ Example 1.4).
   - `maxrank(W) = max{rank M : M in W}` (Derksen–Makam Definition 1.3
     commutative rank `rk(X)`) is normalized, GL-invariant,
     restriction-monotone and additive; it **fails multiplicativity** by an
     exact witness.
   - `ncrank(W)` (Fortin–Reutenauer; Ivanyos–Qiao–Subrahmanyam Definition 1.1
     and Fortin–Reutenauer formula; Derksen–Makam Lemma 1.8/Definition 1.9) is
     normalized, GL-invariant, restriction-monotone, additive and
     supermultiplicative; it **fails multiplicativity** by the same witness.
   Both `maxrank` and `ncrank` are therefore **not universal spectral points**
   (multiplicativity is an axiom), but they are genuine new restriction-monotone
   invariants: `maxrank <= ncrank < 2 maxrank` (Derksen–Makam
   Proposition 1.11).
2. **Exact matched-spectrum separation by the new monotone `maxrank`
   (Theorem).**  Two concise connected `(3,3,3)` tensors
   `T_sk = sum_a e_a (x) A_a` (skew-symmetric 3x3 basis slices) and
   `S_prime = sum_a e_a (x) N_a` (`N_1=E11+E22`, `N_2=E12+E33`,
   `N_3=E23+E31`) have **identical complete labelled bipartite spectra**
   (Gram characteristic polynomials on all 7 labelled masks; all cuts flat,
   normalized eigenvalues uniform `1/3`; norm² `6`; concise and connected),
   yet `maxrank(T_sk) = 2 < 3 = maxrank(S_prime)`.  Since both have singleton
   flattening rank `3 = local dimension`, any restriction between them would
   force every local map invertible; `maxrank` is GL-invariant, so the pair is
   GL-inequivalent and restriction-incomparable.  The class-K gauge value is
   `3` on both and `ncrank = 3` on both.  This is a **monotone separation
   beyond class K** (with an explicit exact certificate) but **not** a
   spectral-point separation, because `maxrank` fails multiplicativity.
3. **Exact no-go package.**  `minrank` fails normalization (`minrank(D_r)=1`
   for all `r`) and monotonicity (`T=|000>+|111> -> S=Tx` raises minrank
   `1 -> 2`); rank-locus incidence counts are not monotone (exact `GF(3)`
   restriction `T_sk -> S_sk` raises the number of rank-1 elements `0 -> 8`);
   the sheaf-like kernel incidence `iota` is GL-invariant but rises `0 -> 2`
   under `Td -> Tx`; trace-orthogonal dual invariants `maxrank(W^perp)`,
   `ncrank(W^perp)` are GL-invariant but **anti-monotone** (exact strict
   witness `1 -> 2`).
4. **Exact nc-rank/shadow certificate.**  The skew-symmetric 3x3 slice space
   `W_sk` has `maxrank = 2` and `ncrank = 3`: an explicit `d=2` blow-up
   element has exact rank `6`, giving `rk(W{2})/2 = 3`; ambient upper bound
   `3` closes it.  This attains the Fortin–Reutenauer `3/2` ratio exactly
   (Derksen–Makam Example 1.6), within the general strict bound `ncrank < 2
   maxrank` (Proposition 1.11).
5. **Derksen–Makam inequality ledger** verified on every catalogue and
   witness row (`maxrank <= ncrank < 2 maxrank`).
6. **Honest open ledger and finite caps.**  Exact classification of all
   monotone slice-space functionals, regularized rates, 4-party matched-pair
   separation by `maxrank`, and spectral separation of `T_sk/S_prime` remain
   open.

---

## 1. Definitions, fields, hypotheses and caps

- **Tensor** `(dims, supp)`: legs with positive integer dimensions and a
  finite support dict of nonzero exact rational amplitudes.  Global nonzero
  scaling is irrelevant to every invariant used.
- **Slicing scheme** `(row, col, fixed)`: legs `row`/`col` are matrix rows and
  columns; legs in `fixed` label the slice matrices.
  * Primary 4-party scheme: `(row, col, fixed) = (0, 1, (2, 3))`.
  * Primary 3-party scheme: `(row, col, fixed) = (1, 2, (0))`.
- **Slice space** `W(T) = span_Q{M_f}`.  `dim W(T)` equals the flattening
  rank across `{row, col} | fixed` (a class-K gauge point).
- **`maxrank(W)`**: maximal matrix rank among elements of `W` (commutative
  rank `rk(X)` of Derksen–Makam Definition 1.3).
- **`ncrank(W)`**: non-commutative rank of the matrix space `W` (Fortin–
  Reutenauer; Ivanyos–Qiao–Subrahmanyam; Derksen–Makam Definition 1.9):
  `ncrank(W) = n - max{c : exists c-shrunk subspace U}` for `W <= Mat_n`, where
  `U <= k^n` is c-shrunk if `dim W(U) <= dim U - c`; equivalently
  `ncrank(W) = max_d rk(W{d})/d = lim_d rk(W{d})/d`, with tensor blow-up
  `W{d} = M_d(Q) tensor W`.
- **`minrank(W)`**: minimal rank of nonzero elements of `W`.
- **`W^perp`**: `{Y in Mat_n : tr(M^T Y) = 0 for all M in W}`.
- **Sheaf-like kernel incidence**: `K_S =` left kernel of the flattening
  `V_S -> V_{S^c}` (i.e. `{x in V_S^* : x^T M_S = 0}`), and
  `iota(T; S subset T_big) = dim(K_Tbig cap (K_S tensor V_{T_big\S}^*))`.
- **Fields**: `Q` for every exact certificate (`int`, `Fraction`); `GF(3)` for
  labelled finite rank distributions; `C` only for cited functional statements
  (CVZ spectral axioms, class-K gauge points).
- **Caps** (`data/results.json parameters.caps`): full-rank witness grid
  `{-1,0,1}^dimW`, at most `3^4 = 81` tuples; `GF(3)` rank distributions over
  spaces with `dim W <= 4`, at most `81` elements; blow-up `d <= 2`; six
  kernel-incidence pairs; five local-map examples.  Bounded computations
  certify finite facts only and are never promoted to unbounded or asymptotic
  theorems.

---

## 2. Source ledger (exact versions, URLs, theorem numbers)

| id | source | used statements |
|---|---|---|
| DM18 | H. Derksen, V. Makam, *On non-commutative rank and tensor rank*, Linear and Multilinear Algebra **66**(6) (2018) 1069–1084; online 6 Jun 2017; DOI **10.1080/03081087.2017.1337058**; arXiv:1606.06701v1 | Definition 1.3 (`rk(X)` maximal rank); Definition 1.5 tensor blow-up; Lemma 1.8 blow-up characterization (quoting IQS17); Definition 1.9 `ncrk(X)=max_d rk(X{d})/d`; Lemma 1.10; Example 1.6 skew 3x3 blow-up rank 6; Proposition 1.11 `ncrk(X) < 2 rk(X)`; Theorem 1.15 ratio approaching 2 |
| IQS17 | G. Ivanyos, Y. Qiao, K. V. Subrahmanyam, *Constructive non-commutative rank computation is in deterministic polynomial time*, ITCS 2017, LIPIcs vol. 67, 55:1–55:19; DOI **10.4230/LIPIcs.ITCS.2017.55**; arXiv:1512.03531v6 | Definition 1.1 c-shrunk subspace; Fortin–Reutenauer Theorem 1 formula `ncrk(B)=n-max{c: exists c-shrunk subspace}`; Definition 1.2 blow-up; second Wong sequence Fact 1.3 (IKQS15 Lemmas 9–10) context only |
| FR04 | M. Fortin, C. Reutenauer (2004), *Commutative and non-commutative rank of linear matrices* | Theorem 1 via IQS17; skew 3x3 `3/2` ratio example (also DM18 Example 1.1) |
| GGOW16 | A. Garg, L. Gurvits, R. Oliveira, A. Wigderson, *Non-commutative Edmonds' problem and matrix semi-invariants*, arXiv:1508.00690v2 | equivalent formulations of nc-rank; matrix semi-invariants; blow-up/max-rank characterization; infinite-field field-extension context |
| CVZ18 | M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the asymptotic spectrum of tensors*, arXiv:1709.07851v3; JAMS **36**(1) (2023) 31–79; DOI **10.1090/jams/996** | Section 1.1 spectral point axioms; Example 1.4 gauge points `dim V_i` (class K) |
| SIB | committed sibling lanes read as committed text only: `round18_geometry_monotones`, `round18_geometry_compression`, `round18_spectral_frontier` | prior refutations of slice-algebra/PI-degree/commutator/dim A, evaluation matroid, PT rank, minrank; class-K blindness and spectral pinning |

No priority over these sources or committed sibling lanes is claimed.

**Field caveat.**  `ncrank` is invariant under extensions of infinite fields
via the blow-up polynomial argument (GGOW).  A finite-field reduction of an
integer matrix space can differ from the rational nc-rank (rank certificates
may vanish mod `p`); all rational nc-rank values here are certified over `Q`
by explicit rational shrinkable subspaces and explicit rational blow-up
elements, never by finite-field counts.

---

## 3. Operator/matroid invariant axiom audit (exact)

`data/results.json: checks.operator_invariant_axioms`.

| invariant | GL-inv | normalized on `D_r` | restriction-monotone | multiplicative | additive | verdict |
|---|---|---|---|---|---|---|
| `dim W` | yes | `r` | yes | yes | yes | class-K gauge point (CVZ Example 1.4) |
| `maxrank(W)` | yes | `r` | yes | **no** | yes | new monotone; not spectral |
| `ncrank(W)` | yes | `r` | yes | **no** | yes | new monotone; not spectral; `maxrank <= ncrank < 2 maxrank` |
| `minrank(W)` | yes | **no** (`1` on all `D_r`) | **no** | not claimed | not claimed | refuted |

**Monotonicity proof for `maxrank` and `dim W`.**  For
`S = (A_0 (x) A_1 (x) A_2) T` (3-party scheme sliced at party `0`,
matrix legs `1,2`), every slice of `S` is
`A_1 (sum_i (A_0)_{a i} M_i) A_2^T`; hence
`W(S) subset A_1 W(T) A_2^T` and every element of `W(S)` has rank
`<= maxrank(W(T))`, so `maxrank(S) <= maxrank(T)`; taking dimensions gives
`dim W(S) <= dim W(T)`.  The same compressions hold for any declared scheme.

**Monotonicity proof for `ncrank`.**  From the blow-up characterization
`ncrank(W) = max_d rk(W{d})/d`: for a subspace `W' subset W` and constant
matrices `L, R`, `rk(W'{d}) <= rk((L W R){d}) <= rk(W{d})` (rank cannot
increase under constant left-right multiplication), giving
`ncrank(W') <= ncrank(L W R) <= ncrank(W)`.

**Normalization.**  For diagonal spaces `D_r = span{E_ii}` (`r=1,2,3,4`),
exact rank witnesses give `maxrank(D_r) = ncrank(D_r) = r`, certified by a
rank-`r` element and the ambient upper bound `r` (all entries exact).

**Multiplicativity failure (exact witness).**  Let
`W_row = span{E11, E12}` (slice space of `T1 = |000> + |101>`) and
`W_col = span{E11, E21}` (slice space of `T2 = |000> + |110>`), both in
`Mat_2(Q)`.  Exact values:
- `dim W_row = dim W_col = 2`;
- `maxrank(W_row) = maxrank(W_col) = 1` (only row 0, resp. only column 0,
  nonzero; nonzero elements rank 1);
- `ncrank(W_row) = ncrank(W_col) = 1`: for `W_row`, `U = Q^2` has
  `dim W_row U = 1`, defect `1`, so `ncrank <= 2-1 = 1`; for `W_col`,
  `U = span e_2` has `W_col U = 0`, defect `1`, so `ncrank <= 1`; lower
  bound `maxrank = 1 <= ncrank`.
- `W_row tensor W_col` (`dim = 4`) is supported on rows `{0,1}` and columns
  `{0,2}` (as a 4x4 matrix space), so every element has rank `<= 2`; the
  explicit element with coefficients `(1,1,1,-1)` has rank `2`; the full space
  `U = Q^4` gives `dim WU = 2`, defect `2`, so `ncrank <= 4-2 = 2`.
Hence `maxrank(W_row tensor W_col) = 2 != 1*1` and
`ncrank(W_row tensor W_col) = 2 != 1*1`.  Both invariants are
supermultiplicative (rank of a Kronecker product of witnesses multiplies),
but neither is multiplicative, so neither is a universal spectral point.

**Additivity.**  For block-diagonal direct sums `W_1 (+) W_2`, matrix rank
adds (`rank(X (+) Y) = rank X + rank Y`) and generic nc-rank over the free
skew field adds (block-diagonal rank); exact direct-sum witness for
`W_row (+) W_col` gives `maxrank = 2 = 1+1`.

**`minrank` refutation (exact restriction witness).**
`T = |000> + |111>` has slicing party 0 slice space `W = span{E11, E22} = D_2`
(`minrank = 1`).  Applying `A_0 = [[1,1],[0,0]]` on party 0 gives
`S = (A_0 (x) I_2 (x) I_2) T = |000> + |011> = Tx`, recomputed exactly in
lane; its slice space is `span{E11 + E22}` (dim 1, `minrank = 2`).  Thus
`minrank` strictly increases under restriction, and it also fails
normalization (`minrank(D_r) = 1` for every `r`).

---

## 4. Catalogue values (exact, primary schemes)

`data/results.json: checks.catalogue_values`.  Fields `Q`; full-rank
witnesses from the bounded grid `{-1,0,1}^dimW` (cap `81`); upper bounds are
ambient (`d`) or structural.

| tensor | slicing | dims | dim W | maxrank | ncrank | maxrank certificate |
|---|---|---|---|---|---|---|
| `T_trivial` | `(0,1|2,3)` | 4,4,4,4 | 4 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,0)` |
| `T_pauli` | `(0,1|2,3)` | 4,4,4,4 | 4 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,0)` |
| `T_alt` | `(0,1|2,3)` | 4,4,4,4 | 4 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,-1)` |
| `K4` | `(0,1|2,3)` | 4,4,4,4 | 4 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,0)` |
| `OA_plus` | `(0,1|2,3)` | 4,4,4,4 | 16 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,-1,...)` |
| `OA_minus` | `(0,1|2,3)` | 4,4,4,4 | 16 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,-1,...)` |
| `<4>_4` | `(0,1|2,3)` | 4,4,4,4 | 4 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,-1)` |
| `MM2` | `(1,2|0)` | 4,4,4 | 4 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,0)` |
| `<4>_3` | `(1,2|0)` | 4,4,4 | 4 | 4 | 4 | rank-4 slice witness `(-1,-1,-1,-1)` |
| `<2>_3` | `(1,2|0)` | 4,4,4 | 2 | 2 | 2 | diagonal support on first two coordinates -> rank `<= 2`; shrinkable `U=span{e2,e3}` defect 2 |
| `W3` | `(1,2|0)` | 2,2,2 | 2 | 2 | 2 | rank-2 witness `(-1,-1)` |
| `Tx` | `(1,2|0)` | 2,2,2 | 1 | 2 | 2 | rank-2 witness `(-1)` (slice `E11+E22`) |
| `T_sk` | `(1,2|0)` | 3,3,3 | 3 | 2 | 3 | skew-symmetric 3x3: `det(A)=det(-A^T)=-det(A)=0`, rank `<= 2`; d=2 blow-up rank 6 |
| `S_prime` | `(1,2|0)` | 3,3,3 | 3 | 3 | 3 | rank-3 witness `(-1,-1,-1)` (`det N = -2`) |

Derksen–Makam bound `maxrank <= ncrank < 2 maxrank` holds on every row
(strict at `T_sk`: `2 <= 3 < 4`; equality `maxrank = ncrank` on all
full-rank rows; `<2>_3`: `2 <= 2 < 4`).

All declared 4-party catalogue slice spaces have `maxrank = ncrank = 4`, so
no tested operator/rank invariant on a single slicing separates
`T_trivial/T_pauli` or the isospectral 4-party group; this is consistent with
committed class-K blindness and with sibling non-monotone refutations.

---

## 5. `ncrank` and blow-up / shrinkable certificates

`data/results.json: checks.nc_rank_and_shrinkability`.

- **Definitions used**: `U <= Q^n` is c-shrunk if `dim(W U) <= dim U - c`
  (IQS17 Definition 1.1); Fortin–Reutenauer formula
  `ncrank(W) = n - max{c : exists c-shrunk U}`; blow-up characterization
  `ncrank(W) = max_d rk(W{d})/d` (DM18 Lemma 1.8/Definition 1.9).
- **Skew space `W_sk = span{E23-E32, E31-E13, E12-E21}`** (`dim W_sk = 3`).
  Every element is skew-symmetric 3x3, so `det = 0` (over char `!= 2`) and
  `maxrank = 2` (explicit rank-2 element `A_1 = E23-E32`).  The explicit
  `d = 2` blow-up element
  ```
  A1 (x) [[1,0],[0,0]] + A2 (x) [[0,1],[1,0]] + A3 (x) [[0,0],[0,1]]
  ```
  has exact rank `6` over `Q` (`6 x 6` matrix), so
  `rk(W{2})/2 = 3 <= ncrank(W_sk)`.  Ambient upper bound `3` gives
  `ncrank(W_sk) = 3`.  This is DM18 Example 1.6 / the Fortin–Reutenauer `3/2`
  example; `maxrank <= ncrank < 2 maxrank` gives `2 <= 3 < 4`.
- **Shrinkable-defect calculus** on the multiplicativity witness:
  `W_row`, `U = Q^2`: `U_dim=2`, `dim WU=1`, defect `1`, `ncrank=1`;
  `W_col`, `U = span e_2`: `U_dim=1`, `dim WU=0`, defect `1`, `ncrank=1`;
  `W_row tensor W_col`, `U = Q^4`: `U_dim=4`, `dim WU=2`, defect `2`,
  `ncrank=2`; explicit rank-2 element `(1,1,1,-1)` (`det = -2`).
- **Field caveat**: all rational nc-rank values are certified over `Q`;
  no finite-field shrinkable scan is used.

---

## 6. Matched-spectrum separation by `maxrank` (exact theorem)

`data/results.json: checks.matched_spectrum_separation`.

**Tensors.**  `T_sk = sum_a e_a (x) A_a` with `A_1 = E23-E32`,
`A_2 = E31-E13`, `A_3 = E12-E21`; `S_prime = sum_a e_a (x) N_a` with
`N_1 = E11+E22`, `N_2 = E12+E33`, `N_3 = E23+E31`.  Both in
`C^3 (x) C^3 (x) C^3`, integer amplitudes, `norm^2 = 6`.

**Identical complete labelled bipartite spectra.**  Masks `1..7` (bits for
parties `0,1,2`; mask 7 is the trivial all-vs-empty norm cut).  Exact Gram
characteristic polynomials (Faddeev–LeVerrier over `Q`):
- singleton masks `1, 2, 4`: `L^3 - 6 L^2 + 12 L - 8 = (L-2)^3`, rank `3`;
- pair masks `3, 5, 6`: `L^9 - 6 L^8 + 12 L^7 - 8 L^6 = L^6 (L-2)^3`, rank `3`;
- mask `7`: `L^27 - 6 L^26 = L^26 (L-6)`, rank `1`.
These polynomials, ranks, flatness (`r G^2 = tr(G) G`) and traces agree
exactly for `T_sk` and `S_prime` on every mask.  The explicit Gram **matrices**
differ on pair cuts (recorded `gram_matrices_equal_all_masks: false`), so
the equality is a spectral equality (complete labelled bipartite spectrum)
and not a basis-level identity.  All cuts are flat; singleton Gram is
`2 I_3`, normalized `rho_i = I_3/3` (balanced).  Both are concise and
connected: all six proper nonempty cuts have rank `3 > 1`.

**Monotone separation.**  `maxrank(T_sk) = 2` (all elements skew-symmetric;
rank-2 witness `A_1`) and `maxrank(S_prime) = 3` (witness
`-(N_1+N_2+N_3)` with determinant `-2`; explicit coeff vector `(-1,-1,-1)`).
`ncrank(T_sk) = ncrank(S_prime) = 3`; class-K gauge value is `3` on both
(flat rank `3`).

**Restriction incomparability.**  All singleton flattening ranks equal
`3` = local dimension `3`.  If `S = (A_0 (x) A_1 (x) A_2) T` with `S,T`
concise and every singleton flattening rank of `S` is `3`, then
`rank(A_i) >= 3` hence every `A_i` is invertible.  Therefore any restriction
between `T_sk` and `S_prime` is a local-GL equivalence.  Since `maxrank` is
GL-invariant and `2 != 3`, the two tensors are not GL-equivalent and hence
**restriction-incomparable in both directions**.

**Interpretation.**  `maxrank` is a normalized, GL-invariant, additive,
restriction-monotone invariant that separates a pair with identical complete
labelled bipartite spectra and identical class-K value `3`.  It is not a
universal spectral point (multiplicativity fails, Section 3), so this is not
a spectral-point separation.  No spectral separator is claimed; the two
tensors are restriction-incomparable and their exact `Q~`, `R~` are not
computed here.

---

## 7. Incidence geometry of low-rank slice loci

`data/results.json: checks.incidence_rank_loci`.  Exact `GF(3)` rank
distributions obtained by enumerating `GF(3)^dimW` (dim `<= 4`, at most 81
elements) with exact `GF(3)` Gaussian elimination:

| space | `dim W` | `GF(3)` rank counts |
|---|---|---|
| `D_2` (`T=|000>+|111>`) | 2 | `{0:1, 1:4, 2:4}` |
| `W_Tx` (`S=Tx`) | 1 | `{0:1, 2:2}` |
| `W_sk` | 3 | `{0:1, 2:26}` |
| `W_S_prime` | 3 | `{0:1, 2:10, 3:16}` |
| `W_row` | 2 | `{0:1, 1:8}` |
| `W_col` | 2 | `{0:1, 1:8}` |
| `W_row tensor W_col` | 4 | `{0:1, 1:32, 2:48}` |

**Non-monotonicity of rank-locus counts.**  Apply the rank-1 local map
`diag(1,0,0)` on the matrix-row party 1 to `T_sk`:
`S_sk = (I_3 (x) diag(1,0,0) (x) I_3) T_sk`.  Its slice space `W(S_sk)` has
dimension `2` (rows `0` of skew matrices placed in row `0`) and
`GF(3)` rank counts `{0:1, 1:8}`; `W_sk` has `0` rank-1 elements over
`GF(3)`.  The rank-1-locus count strictly increases under restriction
(`0 -> 8`), so incidence counts (and rank-locus dimensions) are GL-invariant
data but not monotone.  By contrast the top rank **level** `maxrank` is
monotone.  (The committed `R18COMP` evaluation-matroid non-invariance is
cited as text; no evaluation-matroid monotone is claimed here.)

---

## 8. Sheaf-like kernel incidence and trace-orthogonal duality

`data/results.json: checks.sheaf_incidence_and_duality`.

### 8.1 Kernel incidence `iota`

For a tensor `T` and a cut `S` let `K_S =` left kernel of the flattening
`V_S -> V_{S^c}` (coordinates `x in V_S^*` with `x^T M_S = 0`).  Under
invertible local maps `g_i`, `K_S` transforms by `g_S^{-T}`; for
`S subset T_big` both `K_Tbig` and `K_S tensor V_{T_big\S}^*` transform by
`g_Tbig^{-T}`, so

```
iota(T; S subset T_big) = dim( K_Tbig cap (K_S tensor V_{T_big\S}^*) )
```

is GL-invariant (symbolic covariance argument plus exact finite check on `Tx`
with invertible `A_0 = diag(2,1)`, `A_1 = [[1,1],[0,1]]` giving unchanged
`iota = 2`).

Exact values for `S = {0}`, `T_big = {0,1}`:
- `Td = |000> + |111>`: `iota = 0`;
- `Tx = |000> + |011>`: `iota = 2`;
- single term `|000>`: `iota = 2`;
- 4-party `T_trivial`: `iota = 0`;
- `T_sk`: `0`; `S_prime`: `0`.

`iota` is **not monotone**: `Tx = (A_0 (x) I_2 (x) I_2) Td` with
`A_0 = [[1,1],[0,0]]` is an exact restriction and `iota` rises `0 -> 2`.
Thus this sheaf-like constraint is a GL-invariant no-go candidate, not a
monotone.

### 8.2 Duality `W^perp`

`W^perp = {Y in Mat_n(Q) : tr(M^T Y) = 0 for all M in W}`.

- **GL-invariance**: for invertible local maps `W -> L W R`, `W^perp ->
  L^{-T} W^perp R^{-1}` (left-right equivalent), so `maxrank(W^perp)` and
  `ncrank(W^perp)` are GL-invariant.
- **Anti-monotonicity**: `W(S) subset A W(T) B` implies
  `W(S)^perp supset A^{-T} W(T)^perp B^{-1}`; monotonicity of `maxrank` and
  `ncrank` gives `maxrank(W(S)^perp) >= maxrank(W(T)^perp)` and
  `ncrank(W(S)^perp) >= ncrank(W(T)^perp)`.  Both dual invariants are
  nondecreasing under restriction (anti-monotone), not monotone.
- **Strict exact witness**: `T = |000> + |110>` has `W = span{E11, E21}`;
  `W^perp = span{E12, E22}` (matrices with first column zero, `dim 2`),
  `maxrank = ncrank = 1` (rank `<= 1`; nonzero `E12` attains `1`; `U=span e_1`
  is 1-shrunk).  Its exact restriction `S = |110> = (A_0 (x) I (x) I)T` with
  `A_0 = [[0,1],[0,0]]` has `W(S) = span{E21}` and
  `W(S)^perp = {Y : Y_21 = 0}` (`dim 3`), which contains `I_2` (explicit
  combination found), hence `maxrank = ncrank = 2`: strict increase `1 -> 2`
  under restriction.
- **Dual values on the matched pair**: `T_sk^perp` and `S_prime^perp` both
  have dimension `6`; `T_sk^perp` contains `I_3` (`maxrank = ncrank = 3`),
  `S_prime^perp` has an explicit rank-3 element with coefficients
  `(-1,-1,-1,-1,-1,0)` (`maxrank = ncrank = 3`).  Dual invariants do not
  separate `T_sk` from `S_prime`.

---

## 9. Classification / no-go ledger

`data/results.json: checks.classification_no_go_ledger`.

- **N1.** No new universal spectral point is constructed.  `maxrank` and
  `ncrank` fail multiplicativity (`1,1 -> 2` exact witness); `minrank` fails
  monotonicity (`1 -> 2`); rank-locus counts are not monotone (`0 -> 8`);
  sheaf `iota` increases (`0 -> 2`); dual invariants are anti-monotone
  (`1 -> 2`).
- **N2.** For functions of a single slice space, `dim W` is multiplicative but
  is a class-K gauge point; `maxrank` and `ncrank` are monotone but not
  multiplicative.  Committed sibling refutations (slice-algebra dim/centre/
  commutator/PI-degree, evaluation matroid, PT rank) are preserved and cited
  as committed text.
- **N3.** `maxrank` separates the matched all-cuts-flat pair `T_sk/S_prime`
  (`2` vs `3`), which is restriction-incomparable; this is a monotone
  separation beyond class K but not a spectral-point separation.
- **N4.** Derksen–Makam bounds `maxrank <= ncrank < 2 maxrank` hold exactly
  on all rows; skew attains ratio `3/2` via an explicit rank-6 blow-up element.
- **N5.** Field discipline: rational certificates over `Q`; `GF(3)` counts
  are finite labelled evidence only; no finite-field reduction certifies a
  rational nc-rank.

**Open ledger.**

1. Complete classification of all restriction-monotone slice-space
   functionals beyond the declared finite axiom audit (are `dim W`,
   `maxrank`, `ncrank` the only natural monotone rank/operator invariants?).
2. Exact asymptotic/regularized rates
   `lim_n maxrank(W(T^{x n}))^{1/n}` and
   `lim_n ncrank(W(T^{x n}))^{1/n}`, and their relation to `R~` and `Q~`
   (`maxrank` is supermultiplicative; no equality claimed).
3. Whether `maxrank` separates any 4-party matched-spectrum pair (all
   declared 4-party catalogue slice spaces have `maxrank = 4 = ambient`;
   no larger search was run).
4. Whether any universal spectral point separates `T_sk` from `S_prime`
   (both all-cuts-flat rank `3`; class K gives `3`; `maxrank` is not a
   spectral point; exact `Q~`, `R~` intervals not computed).
5. Genuine sheaf cohomology/gluing obstruction across the full 7-cut lattice
   beyond the single kernel-incidence dimension `iota`.
6. Whether any monotone operator/matroid invariant detects
   `T_pauli` vs `T_trivial` on the 4-party catalogue (all tested invariants
   give equal values `4`).

---

## 10. Honest limitations, negative findings and caps

- No new universal spectral point; no exact classification beyond the finite
  axiom audit; `maxrank`/`ncrank` are new **monotone** invariants only.
- The `4-party` catalogue is not separated by any tested slice-space
  operator invariant (all `maxrank = ncrank = 4`); the separation theorem is on
  a new 3-party pair `T_sk/S_prime`, not on the original Pauli/trivial pair.
- `maxrank` is computed exactly via explicit witness elements plus structural
  or ambient upper bounds; the bounded grid `{-1,0,1}^dimW` (at most 81
  tuples) certifies witnesses only and is never promoted to an unbounded
  theorem.
- `ncrank` values are certified by explicit rational blow-up elements at
  `d = 2` or full-rank/ambient bounds; no general blow-up bound is claimed
  from the lane.
- `GF(3)` rank distributions certify finite-field incidence only; the
  skew-symmetric rank-2 statement is proved over `Q` (char `!= 2`).
- `iota` is one coarse kernel-incidence dimension, not a full sheaf
  cohomology; its GL-invariance is argued symbolically and checked on one
  invertible local map example.
- Dual `maxrank`/`ncrank` values are not normalized and are anti-monotone;
  they are recorded as no-go/duality witnesses only.
- Any use of committed sibling claims is as committed text context; no
  sibling module is imported, executed or edited.

---

## 11. Reproducibility

```bash
python3 -m experiments.round18_operator_matroids.run_all
python3 -m pytest -q tests/test_round18_operator_matroids.py
```

8 checks (`sources_and_status`, `operator_invariant_axioms`,
`catalogue_values`, `matched_spectrum_separation`,
`nc_rank_and_shrinkability`, `incidence_rank_loci`,
`sheaf_incidence_and_duality`, `classification_no_go_ledger`), 0 failures.
`data/results.json` is deterministic (`json.dumps(..., sort_keys=True,
indent=2)` + trailing newline, only ints/strings/lists/dicts/bools) and
`manifest.json` records `results_sha256`, `results_bytes` and source hashes.

Owned files: `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`notes.md`, `claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_operator_matroids.py`.


---

## Post-audit GF(4) correction (round18_wave3_audit)

The inherited `_gf4_mul` was non-field (1*1=3), so OA_plus/OA_minus were mislabelled and their slice-space dimension was erroneously 4. After correcting multiplication to GF(4) with omega^2=omega+1, OA_plus and OA_minus each have profile `[4,16,16,4,16,4,4]` and slice-space dim `16` (ambient 16), with maxrank=ncrank=4 as recorded above. All other catalogue rows and the T_sk/S_prime matched-profile separation remain valid; the earlier OA dim_W=4 row is preserved as refuted historical audit verdict.
