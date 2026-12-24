# Round-18 Wave-16 lane `round18_operatorsystems` — operator-system / matrix-space invariants, dual slice-space axiom failures, determinant and Amitsur-Levitzki certificates, matroid/rank-locus no-gos

Owner: `round18-operator-systems` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18OS-` · directory `experiments/round18_operatorsystems/` ·
tests `tests/test_round18_operatorsystems.py` · base commit `1fc2e9f`.

Commands:

```bash
python3 -m experiments.round18_operatorsystems.run_all
python3 -m pytest -q tests/test_round18_operatorsystems.py
```

This lane owns only `experiments/round18_operatorsystems/**` and
`tests/test_round18_operatorsystems.py`.  Committed sibling lanes and root
documents are read at most as committed text (`notes.md`, `claims.tsv`,
`data/results.json`), never imported, executed or edited.

All central arithmetic is exact: Python `int` and `fractions.Fraction` only.
There is **no floating point, no randomness, no wall clock, no third-party
numerical library and no sibling-lane import** in `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.  Bounded
finite computations carry declared caps in
`data/results.json["parameters"]["caps"]` and certify finite facts only; no
bounded scan is promoted to an unbounded or asymptotic theorem.  No
`omega > 2`, priority or novelty over cited authors/committed sibling lanes
is claimed.

**Startup primary-literature verification (before any lane edit).**
`web_search` response ids: `my11uksy4t5sr0` (Atkinson–Lloyd matrix-space
equivalence / primitive spaces), `my11udmjskxe1i` (Derksen–Makam
arXiv:1606.06701), `my11uf718uqx48` (Amitsur–Levitzki), `my11ufr58096ju`
(CVZ arXiv:1709.07851), `my11v84hp5zsbh` (matrix-space left-right stabiliser
Lie algebra), `my11v81sxpk9tg` (rank loci / determinantal varieties).
`fetch_content` response ids: `my11uy458pjzi5` (Derksen–Makam
arXiv:1606.06701v1 full PDF text), `my11uvqvlo2n0z` (CVZ
arXiv:1709.07851v3 HTML), `my11vb2dj2g0tr` (Encyclopedia of Mathematics
Amitsur–Levitzki entry).  The Atkinson–Lloyd PDF URL failed to fetch from the
fetcher; its definition/method are recorded from the search snippet as context
only (Section 7).  No priority over cited authors or committed sibling lanes
is claimed.

Status labels: **proved**, **independently reproduced**, **conjectural**,
**refuted**, **open**.

---

## 0. Short verdict

The lane targets operator-system / matrix-space invariants and exact no-gos on
matched-profile tensors: slice spaces and their trace-orthogonal duals,
left-right stabiliser Lie algebras, slice determinants, Amitsur–Levitzki
standard-polynomial identities and alternating invariants, noncommutative
rank/ncrank, and coordinate-matroid / rank-locus data.

1. **New exact left-right invariant `stab_dim(W)` (`OS-1`, proved).**  For a
   matrix space `W <= Mat_{m x n}(Q)`,
   `stab_dim(W) = dim{(X,Y) in Mat_m(Q) x Mat_n(Q) : X M + M Y^T in W for all M in W}`
   is the dimension of the infinitesimal left-right stabiliser Lie algebra.
   It is invariant under `W -> P W Q` (P,Q invertible) and slice basis
   changes, hence a local-GL invariant of a tensor slice space.  Exact new
   GL-invariant separations on pairs whose complete labelled bipartite
   profiles are verified equal in-lane:
   - `T_sk` vs `S_prime`: `stab_dim = 10` vs `4` (3-party, profile
     `[3,3,3,3,3,3,1]`, all flat, concise);
   - `m0` vs `m1`: `stab_dim = 6` vs `5` on cut `01|23` (4-party non-flat
     profile `[4,12,12,4,12,4,4]`, concise);
   - `T_trivial` vs `T_pauli`: `stab_dim = 8` vs `11` (4-party profile
     `[4,4,16,4,16,4,4]`, all flat, concise).
   By full-rank singleton rigidity (proved in-lane) any single-copy
   restriction between same-format concise tensors with singleton flattening
   ranks equal to local dimension is a local-GL equivalence; hence each
   separated pair is non-GL and single-copy restriction-incomparable in both
   directions.  This is a new invariant independent of the committed
   `maxrank`, dual `maxrank` and dual determinant-pattern separators.
2. **Dual stabiliser identity (`OS-2`, proved).**  `stab_dim(W^perp) =
   stab_dim(W)` under the isomorphism `(X,Y) -> (-X^T, -Y)`; verified
   exactly on `T_sk`, `m0`, `m1`, `T_pauli`.  The dual stabiliser gives no
   additional separation data.
3. **Determinant invariants (`OS-3`, independently reproduced exactly).**
   - `T_trivial`: exact slice determinant
     `D_T(lambda) = prod_{s in F_2^2} (sum_c chi_s(c) lambda_c)` is a product
     of four pairwise distinct linear forms over `Q`
     (squarefree `{1,1,1,1}`; 11 monomials; exact polynomial identity
     verified).
   - `T_pauli`: `D_T(lambda) = - q(lambda)^2` with
     `q = lambda_0^2 - lambda_1^2 - lambda_2^2 + lambda_3^2`
     (explicit 2x2 projective representation of the cocycle verified on all
     16 pairs; symmetric coefficient matrix of `q` has rank `4`, so `q` is
     irreducible over `C`; perfect square up to scalar `-1`, factor pattern
     `{2,2}` with multiplicity 2; 10 monomials).
   - `Delta4`: `D = lambda_0 lambda_1 lambda_2 lambda_3`.
   - Exact covariance `D_{P W Q^T} = det(P) det(Q^T) D` verified as a full
     polynomial identity for an invertible `P` (det 1, shear) and `Q`
     (det 2, diagonal).
4. **Amitsur–Levitzki and alternating invariants (`OS-4`, proved/cap).**
   On the `Mat_2` slice space of the witness tensor `M2_slices`,
   `s_4` vanishes on all `81` coefficient tuples in `{-1,0,1}^4` (declared
   cap; general theorem AL50 cited) and `s_2` is nonzero on an explicit
   witness.  On `M_4`, `s_4(E01,E12,E23,E30) = diag(1,-1,1,-1)` is nonzero.
   The alternating basis-invariant `S_4(W) = s_4(B_1,...,B_4)` is covariant
   under basis change (`S_4(C B) = det(C) S_4(B)`, exact det-2 check) but is
   **not** left-right invariant: it is zero on the identity `T_trivial`
   basis and nonzero of rank `2` after an invertible Jordan left filter.
5. **Coordinate matroid and rank-locus no-gos (`OS-5`, proved/refuted).**
   The coordinate matroid `M(W)` on `[m]x[n]` (`r(S) = dim span{ M -> M_ij :
   (i,j) in S }|_W`) is basis-independent (exact alternate-basis check), but
   not left-right invariant: an invertible shear changes the rank table on
   `4` of `16` subsets.  Existence of a rank-1 element in the slice space is
   invariant but not restriction-monotone: the skew-symmetric `W_sk` has no
   rank-1 element over `Q` (odd skew matrices are singular; even rank), while
   the restriction `S_sk = (I_3 x diag(1,0,0) x I_3) T_sk` has an explicit
   rank-1 element (coefficients `[1,0]`).  Labelled `GF(3)` counts are
   `{0:1, 2:26}` vs `{0:1, 1:8}` (declared finite cap, finite-field evidence
   only).
6. **Candidate spectral-point axiom audit (`OS-6`, exact refutations).**
   - `dim W` passes all four axioms but is the class-K gauge cut rank
     (CVZ18 Example 1.4) and is blind on matched pairs.
   - `maxrank(W)` and `ncrank(W)` fail multiplicativity: `W_row` (1) tensor
     `W_col` (1) gives `maxrank = ncrank = 2` (exact shrinkable-subspace
     certificates `defect = 1, 1, 2`; explicit rank-2 witness).
   - `minrank(W)` fails normalization (`minrank(D_r) = 1` for all
     `r = 1..4`) and monotonicity (`Td` has `1`, restriction
     `Tx = ([[1,1],[0,0]] x I x I) Td` has `2`; restriction recomputed
     exactly).
   - `dim W^perp` fails normalization (`15,14,13,12` on `<r>_4` vs `r`),
     monotonicity (`OA_plus` `0 -> S_abs = |0000>` `15`), multiplicativity
     (`2*2 -> 12`) and additivity (`2+2 -> 12`).
   - `maxrank(W^perp)` fails normalization (`4,4,4,4` vs `r`), monotonicity
     (`0 -> 4` under the same exact restriction), multiplicativity
     (`1*1 -> 4`) and additivity (`1+1 -> 4`).
   - `stab_dim(W)` fails all four axioms: normalization values
     `26,20,14,8` on `<r>_4` vs `r = 1,2,3,4`; monotonicity `Td 4 -> Tx 5`;
     multiplicativity `W_row 7 * W_col 7 = 49 != 24 = stab_dim(W_prod)`;
     additivity `W_row + W_col` block diagonal in `Mat_4` has `18 != 7+7`.
   No new universal spectral point and no new multiplicative invariant is
   constructed.
7. **Order-8 group/cocycle auxiliary records.**  Five order-8 group/cocycle
   records (`Z2Z4_triv`, `Z2Z4_nontriv`, `D4_triv`, `D4_nontriv`, `Q8_triv`)
   have exact group/cocycle tables with `0` violations over all `d^3 = 512`
   triples and canonical 3-party pair ranks `[8,8,8]`.  Exact `stab_dim`
   values are `16, 22, 19, 22, 19` for both the 4-party `T` and 3-party `A`
   records.  Blind honest negatives: `D4_triv/Q8_triv` both `19` (committed
   sibling text records LU equivalence; not recomputed here) and
   `Z2Z4_nontriv/D4_nontriv` both `22` (no equivalence claimed).  Complete
   matched-profile certification is **not** claimed for these auxiliary
   records in-lane.
8. **Honest negatives preserved.**  `OA_plus/OA_minus` both `32`;
   `K4/T_pauli` both `11`; `T_trivial/T_alt` both `8`; no new universal
   spectral point; no `omega > 2` or asymptotic restriction claim.

---

## 1. Definitions, fields, hypotheses and caps

Machine-readable in `data/results.json["checks"]["definitions_and_caps"]`.

- Tensor `(dims, supp)`: finite exact rational support; global nonzero
  scaling is irrelevant.
- Slicing scheme `(row, col, fixed)` partition of legs; slice space
  `W(T) = span_Q{M_f}` in `Mat_{d_row x d_col}(Q)`; `dim W` equals the
  flattening rank across `{row, col}|fixed` (verified on every catalogue row).
- **Primary schemes**: 4-party `(row, col, fixed) = (0, 1, (2, 3))`;
  3-party `(1, 2, (0))`.
- **Dual slice space** `W^perp = {Y : tr(M^T Y) = 0 for all M in W}`.
  Under `W -> P W Q^T`, `W^perp -> P^{-T} W^perp Q^{-1}`; `dim`, `maxrank`,
  `minrank`, `stab_dim` and determinant factor status are left-right
  invariants.
- **`maxrank(W)`** (Derksen–Makam Definition 1.3 commutative rank);
  **`minrank(W)`**; **`ncrank(W)`** via tensor blow-ups
  `W{d} = W tensor Mat_d(Q)` and `ncrank(W) = max_d rk(W{d})/d`
  (Derksen–Makam Definition 1.9; `maxrank <= ncrank < 2 maxrank`,
  Proposition 1.11).  Exact rows carry explicit witnesses and ambient or
  structural upper bounds; `T_sk` carries an explicit `d = 2` rank-6
  blow-up element (DM18 Example 1.6), and the multiplicativity witness
  spaces carry explicit shrinkable subspaces `U` with defect
  `dim U - dim(WU)`.
- **`stab_dim(W)`**: dimension of the infinitesimal left-right stabiliser
  `{(X,Y) : X M + M Y^T in W for all M in W}`; for an independent basis
  `B_1,...,B_k` of `W` this is the solution-space dimension of
  `X B_i + B_i Y^T = sum_j c_{ij} B_j` in unknowns `(X,Y,c)` (unique `c`).
- **Slice determinant** `D_W(lambda) = det(sum_i lambda_i B_i)` for a square
  basis of a square slice space.  Under a basis change it multiplies by a
  nonzero scalar; under `W -> P W Q^T` it multiplies by `det(P) det(Q)` up
  to the chosen basis coordinate.
- **Amitsur–Levitzki standard polynomial**
  `s_k(X_1,...,X_k) = sum_{sigma in S_k} sgn(sigma) X_{sigma(1)}...X_{sigma(k)}`.
  The alternating invariant `S_k(W) = s_k(B_1,...,B_k)` for a basis of a
  `k`-dimensional space is basis-covariant (`S_k(C B) = det(C) S_k(B)`).
- **Coordinate matroid** `M(W)`: ground set `[m] x [n]`; rank of `S` is
  `dim span{ M -> M_{ij} : (i,j) in S }` restricted to `W` (basis
  independent but not left-right invariant).
- **Matched profile**: exact Gram characteristic polynomials, ranks,
  flatness and traces agree on every labelled cut; concise and connected
  flags verified.
- **Full-rank singleton rigidity lemma**: if same-format concise `S,T` have
  singleton flattening ranks equal to local dimension and
  `S = (A_0 tensor ... tensor A_{k-1}) T`, every `A_i` is invertible.
  *Proof.*  View the `i`-flattening of `T` as a full-row-rank matrix `M_T`
  with right inverse `R`.  The `i`-flattening of `S` is
  `M_S = A_i M_T C`, so `d = rank(M_S) <= rank(A_i M_T) <= rank(A_i) <= d`.
  ∎
- **Fields**: `Q` (`int`/`Fraction`) for every exact certificate; `GF(3)` only
  for labelled finite rank distributions; `C` only in cited spectral-point
  statements.
- **Caps** (`sections.CAPS`, `results.json.parameters.caps`): 20 standard
  catalogue tensors + 10 order-8 auxiliary records; max local dimension 8;
  max slice dim 16; max matrix size 8; `stab_dim` linear systems up to 192
  unknowns (`m0/m1`: 176); at most 28 deterministic coefficient patterns per
  space; Gram charpolys only for Gram size <= 16; determinant polynomials only
  `4 x 4` with basis dim <= 4 (24 Leibniz terms); `s_4` scan on `Mat_2` all 81
  tuples in `{-1,0,1}^4`; one det-1 and one det-2 basis change; coordinate
  matroid only `Mat_2` (16 subsets); `GF(3)` only dim <= 3 (<= 27 elements);
  order-8 cocycle scan all 512 triples per group; blow-up `d <= 2`; 4
  invertible filter examples.  Bounded computations certify finite facts only.

---

## 2. Sources (exact versions, URLs, theorem labels)

Machine-readable in `data/results.json["checks"]["sources_and_status"]`.

1. **DM18** — H. Derksen, V. Makam, *On non-commutative rank and tensor
   rank*, Linear and Multilinear Algebra **66(6)** (2018) 1069–1084; online
   6 Jun 2017; DOI `10.1080/03081087.2017.1337058`; `arXiv:1606.06701v1`
   (21 Jun 2016); <https://arxiv.org/abs/1606.06701> and
   <https://arxiv.org/pdf/1606.06701v1>; response ids `my11udmjskxe1i`,
   `my11uy458pjzi5`.  Used: Definition 1.3 (`rk(X)` maximal rank),
   Definition 1.5 (tensor blow-up), Definition 1.9 (`ncrk`), Proposition
   1.11 (`ncrk < 2 rk`), Example 1.6 (skew 3x3 rank-2, rank-6 `d=2`
   blow-up).
2. **CVZ18** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. **36(1)** (2023) 31–79; DOI `10.1090/jams/996`;
   <https://arxiv.org/abs/1709.07851> and
   <https://arxiv.org/html/1709.07851v3>; response ids `my11ufr58096ju`,
   `my11uvqvlo2n0z`.  Used: Section 1.1 restriction preorder and asymptotic
   restriction `n+o(n)`; spectral-point axioms (monotone under restriction,
   normalised on diagonal tensors, additive under direct sum, multiplicative
   under tensor product); Example 1.4 gauge points.
3. **AL50** — S. A. Amitsur, J. Levitzki, *Minimal identities for algebras*,
   Proc. Amer. Math. Soc. **1** (1950) 449–463; via Encyclopedia of
   Mathematics, <https://encyclopediaofmath.org/wiki/Amitsur-Levitzki_theorem>;
   response ids `my11uf718uqx48`, `my11vb2dj2g0tr`.  Used: standard
   polynomial `s_n`; `M_n` satisfies `s_{2n}` and no lower-degree polynomial
   identity; `s_2 = x_1 x_2 - x_2 x_1`.
4. **ATKINSON_LLOYD81** — M. D. Atkinson, S. Lloyd, *Primitive spaces of
   matrices of bounded rank*, J. Austral. Math. Soc. (Series A) **30** (1981)
   473–482; part II **34** (1983) 306–315;
   <https://www.cs.otago.ac.nz/staffpriv/mike/Papers/Matrices/PrimitiveSpaces-1.pdf>;
   response id `my11uksy4t5sr0`.  Used as context for equivalence of matrix
   spaces `T = P W Q` with `P,Q` invertible and bounded-rank/primitive
   decomposition.  **Caveat**: PDF fetch failed from the fetcher; only the
   search-result snippet was consulted; the lane's stabiliser definition is
   derived directly in-lane.
5. **LR_STAB_SNIPPET** — search-result context for the left-right action
   `(P,Q).X = P X Q` and infinitesimal condition `AX + XB in W`
   (<https://upcommons.upc.edu/bitstreams/da39c4bd-eded-4b6d-92c6-25a9ccb61090/download>,
   response id `my11v84hp5zsbh`); snippet only, not a proof premiss.
6. **DETVAR_SNIPPET** — search-result context for rank loci
   `D_r(V) = {A in V : rank A <= r}` cut out by `(r+1)`-minors
   (<https://oaktrust.library.tamu.edu/server/api/core/bitstreams/4caedf6c-7ee1-49fa-9323-4b8b15fd6efe/content>,
   response id `my11v81sxpk9tg`); snippet only, not a proof premiss.
7. **Committed sibling lanes read as text only (never imported):**
   `round18_operator_matroids`, `round18_operator_dual4`,
   `round18_operator_algebra3`, `round18_algebraic_asymptotic`,
   `round18_geometry_monotones`, `round18_spectral_monotones2`,
   `round18_monotone_frontier4`, `round18_group_cocycle2`.  Standard tensor
   definitions are redeclared independently in `core.py`; cited values are
   at most context and are never imported or copied without in-lane exact
   recomputation.

---

## 3. Matched labelled profiles (exact, in-lane)

`data/results.json["checks"]["matched_profiles"]`.  Mask order for 4-party is
`1,3,5,7,9,11,13`; for 3-party all seven labelled masks `1,...,7`.

| pair | rank profile | flat flags | trace | Gram charpoly equal | concise | connected |
|---|---|---|---|---|---|---|
| `T_trivial/T_pauli` | `[4,4,16,4,16,4,4]` | all flat | equal (norm² 16) | yes (all masks) | yes (singleton rank 4) | yes |
| `m0/m1` | `[4,12,12,4,12,4,4]` | flat on singletons/triples, non-flat on the three `2|2` cuts | equal (norm² 16) | yes (all masks) | yes (singleton rank 4) | yes |
| `T_sk/S_prime` | `[3,3,3,3,3,3,1]` | all flat | equal (norm² 6) | yes (all masks) | yes (singleton rank 3) | yes |

**Honest correction.**  `Y3` and `U3` have the same rank profile
`[3,3,3,3,3,3,1]` and flatness but **different exact Gram spectra**
(norm² `3` vs `6`, different charpolys); they are *not* a matched-profile
pair and are not used for matched-profile separation claims in this lane.
They are retained in the stabiliser ledger as a rank-profile-only diagnostic.

---

## 4. Slice-space, dual and nc-rank invariants (exact selected rows)

`data/results.json["checks"]["slice_space_and_dual_invariants"]`.
All rows have `dim_W_matches_flattening_rank = True`.  Complete machine table
in results JSON.  Selected exact rows `(dim W, maxrank, ncrank, dim W^perp,
maxrank W^perp)`:

| tensor | scheme | dim W | maxrank | ncrank | dim W^perp | maxrank W^perp |
|---|---|---|---|---|---|---|
| `T_trivial`, `T_pauli`, `T_alt`, `K4`, `<4>_4` | `0,1|2,3` | 4 | 4 | 4 | 12 | 4 |
| `OA_plus`, `OA_minus` | `0,1|2,3` | 16 | 4 | 4 | 0 | 0 |
| `m0`, `m1` | `0,1|2,3` | 12 | 4 | 4 | 4 | 4 |
| `Y3`, `U3` | `1,2|0` | 3 | 3 | 3 | 6 | 3 |
| `T_sk` | `1,2|0` | 3 | **2** | **3** | 6 | 3 |
| `S_prime` | `1,2|0` | 3 | 3 | 3 | 6 | 3 |
| `Delta4`, `MM2` | `1,2|0` | 4 | 4 | 4 | 12 | 4 |
| `W3` | `1,2|0` | 1 | 2 | 2 | 3 | 2 |
| `Td` | `1,2|0` | 2 | 2 | 2 | 2 | 2 |
| `Tx` | `1,2|0` | 1 | 2 | 2 | 3 | 2 |
| `Ty` | `1,2|0` | 2 | 1 | 1 | 2 | 1 |
| `M2_slices` | `1,2|0` | 4 | 2 | 2 | 0 | 0 |

Certificates:
- Full-rank rows with `maxrank = min(m,n)` take `ncrank = ambient = maxrank`
  (ambient upper bound plus explicit rank witness).
- `T_sk`: every basis matrix is skew-symmetric, so every element is
  skew-symmetric and has even rank `<= 2` over `Q` (structural upper 2;
  rank-2 witness); explicit `d = 2` blow-up element rank `6` (reproduces DM18
  Example 1.6), so `ncrank = 3` against ambient upper 3.
- `W_row`, `W_col`, `W_product`: explicit shrinkable subspaces with defects
  `1, 1, 2`; `W_product` (all `2 x 2` matrices embedded in rows `{0,1}` and
  columns `{0,2}`) has exact `maxrank = ncrank = 2` and explicit rank-2
  witness `(1,2,3,4)` coefficients.
- Derksen–Makam inequality `maxrank <= ncrank < 2 maxrank` holds on every
  exact row.

---

## 5. Stabiliser invariant and new GL-invariant separations (Theorem OS-1)

`data/results.json["checks"]["stabilizer_invariant_and_separations"]`.

> **Lemma OS-1.**  Let `W <= Mat_{m x n}(Q)` and `W' = P W Q` with
> `P in GL_m(Q)`, `Q in GL_n(Q)`.  Then
> `stab_dim(W') = stab_dim(W)`.
> *Proof.*  Differentiating the action at the identity, the map
> `(X,Y) -> (P X P^{-1}, Q Y Q^{-1})` is a linear isomorphism from
> `{(X,Y) : X W + W Y^T subseteq W}` to
> `{(X',Y') : X' W' + W' Y'^T subseteq W'}`:
> `X' W' + W' Y'^T = P X P^{-1} P W Q + P W Q (Q^{-1})^T Y^T Q^T`
> `= P (X W + W Y^T) Q`.  ∎

Local invertible maps on the row/col parties act by left-right multiplication
on the slice space and maps on the fixed legs act by invertible slice basis
changes; hence `stab_dim(W)` is a local-GL invariant of the tensor on a fixed
slicing scheme.  Exact finite invariance checks:
`T_sk` identity `10` vs filtered `10` (invertible 3x3 Jordan shear on both
matrix legs); `m0` identity `6` vs filtered `6` (det-1 shear on party 0,
det-2 diagonal on party 1).

**Dual stabiliser identity.**  For `W' = P W Q`, `W'^perp = P^{-T} W^perp
Q^{-T}` and `(X,Y) -> (-X^T, -Y)` identifies the stabiliser Lie algebras;
verified exactly on `T_sk` (`10 = 10`), `m0` (`6 = 6`), `m1` (`5 = 5`),
`T_pauli` (`11 = 11`).

**Pair ledger** (`stab_dim`, exact):

| pair | stab dim 1 | stab dim 2 | separates | matched profile verified | non-GL & restriction-incomparable |
|---|---|---|---|---|---|
| `T_sk/S_prime` | 10 | 4 | **yes** | yes | **yes** |
| `m0/m1` | 6 | 5 | **yes** | yes | **yes** |
| `T_trivial/T_pauli` | 8 | 11 | **yes** | yes | **yes** |
| `Y3/U3` | 6 | 4 | yes | **yes** (normalized spectra flat 1/3; raw norms differ) | yes |
| `OA_plus/OA_minus` | 32 | 32 | no | yes | no |
| `K4/T_pauli` | 11 | 11 | no | yes | no |
| `T_trivial/T_alt` | 8 | 8 | no | yes | no |

Because all verified matched pairs are concise with singleton flattening
ranks equal to local dimension (`3` for `T_sk/S_prime`, `4` for
`m0/m1` and `T_trivial/T_pauli`), full-rank singleton rigidity makes any
single-copy restriction between them a local-GL equivalence.  Since
`stab_dim` is a local-GL invariant and differs, each separated pair is
non-GL and single-copy restriction-incomparable in both directions.  No
asymptotic restriction or spectral-point separation is claimed.

---

## 6. Dual slice-space axiom failures (exact)

`data/results.json["checks"]["dual_axiom_audit"]`.

**Normalization on `<r>_4`** (`r = 1,2,3,4`): `dim W^perp = 15,14,13,12`
(not `r`); `maxrank(W^perp) = 4,4,4,4` (not `r`).

**Monotonicity witness.**  Exact restriction
`S_abs = (E00 x E00 x I x I) OA_plus = |0000>` (recomputed equal):
`OA_plus` has `W = Mat_4`, `W^perp = 0` (`dim 0`, `maxrank 0`); `S_abs` has
`dim W = 1`, `dim W^perp = 15`, `maxrank(W^perp) = 4` (explicit rank-4
witness).  Both `dim W^perp` and `maxrank(W^perp)` strictly increase under
restriction (`0 -> 15`, `0 -> 4`), so neither is restriction-monotone.

**Multiplicativity / additivity witness.**  In `Mat_2`:
`W_row = span{E00,E01}` (`W^perp = {Y : Y_00 = Y_01 = 0}`; `dim 2`,
`maxrank 1` structural), `W_col = span{E00,E10}` (`dim 2`, `maxrank 1`);
`W_row tensor W_col` (in `Mat_4`, all `2 x 2` matrices embedded in rows
`{0,1}`, columns `{0,2}`, `dim W = 4`) has `dim W^perp = 12` and
`maxrank(W^perp) = 4` (rank-4 witness).  Hence
`dim W^perp: 2*2 = 4 != 12` and `maxrank(W^perp): 1*1 = 1 != 4`.
Block diagonal `W_row (+) W_col` in `Mat_4` has `dim W = 4`,
`dim W^perp = 12`, `maxrank(W^perp) = 4`: additivity fails
`2+2 != 12`, `1+1 != 4`.

---

## 7. Determinant and Amitsur–Levitzki certificates (Theorems OS-3, OS-4)

`data/results.json["checks"]["determinant_and_amitsur_levitzki"]`.

### 7.1 Slice determinant factor patterns

- `T_trivial` (`W = span` of the four F_2^2 permutation/regular matrices):
  exact polynomial identity
  `D_T(lambda) = prod_{s in {0,1,2,3}} (sum_c chi_s(c) lambda_c)`
  with `chi_s(c) = (-1)^{popcount(s & c)}`.  The four coefficient vectors
  `[1,1,1,1], [1,-1,1,-1], [1,1,-1,-1], [1,-1,-1,1]` are pairwise linearly
  independent (each pair has rank 2), so the factors are distinct;
  factor pattern `{1,1,1,1}`, squarefree over `C`; 11 monomials.
- `T_pauli`: with the explicit 2x2 projective representation
  `rho(0)=I, rho(1)=X, rho(2)=Z, rho(3)=XZ` satisfying
  `rho(a)rho(b) = alpha(a,b) rho(a+b)` on all 16 pairs
  (`alpha(a,b)=(-1)^{a_1 b_2}`), the exact identity
  `D_T(lambda) = - q(lambda)^2`,
  `q = lambda_0^2 - lambda_1^2 - lambda_2^2 + lambda_3^2` holds.  `q` has
  symmetric coefficient matrix `diag(1,-1,-1,1)` of rank `4`, so `q` is
  irreducible over `C` (a reducible homogeneous quadratic is a product of
  two linear forms and has symmetric rank `<= 2`).  Hence factor pattern
  `{2,2}` with multiplicity 2, squarefree `False`, perfect square up to the
  nonzero scalar `-1`; 10 monomials.  (For a 2x2 matrix pencil with
  irreducible quadratic determinant, the 4x4 regular determinant is the
  square of the 2x2 block determinant; the explicit `-1` scalar is certified
  in-lane.)
- `Delta4`: `D = lambda_0 lambda_1 lambda_2 lambda_3` (four distinct
  coordinate linear forms), squarefree.
- Covariance: for invertible `P` (4x4 shear, `det = 1`) and `Q` (4x4
  diagonal `diag(1,2,1,1)`, `det = 2`), the full polynomial identity
  `D_{P W Q^T} = det(P) det(Q) D_W` holds exactly (`scalar = 2`).

### 7.2 Amitsur–Levitzki and alternating invariant

- `Mat_2` slice space (witness `M2_slices`, dims `(4,2,2)`, scheme
  `(1,2|0)`): `s_4` vanishes on all `81` coefficient tuples in
  `{-1,0,1}^4` (declared finite cap; general `s_4 = 0` on `M_2` follows from
  AL50 `s_{2n}` with `n = 2`); `s_2` is nonzero on the explicit witness
  `(-E00, -E01)` (fails commutativity).
- `M_4`: `s_4(E01,E12,E23,E30) = diag(1,-1,1,-1)` (nonzero witness; `M_4`
  satisfies `s_8` by AL50, not `s_4`).
- Alternating invariant `S_4(W) = s_4(B_1,...,B_4)` for a 4-dim matrix
  space:
  - `T_trivial` at identity basis: `S_4 = 0`.
  - left Jordan filter `A` (invertible, det 1) on `T_trivial`: `S_4`
    nonzero of rank `2`.
  - basis-change covariance: for invertible `C` with `det C = 1` on the
    transformed basis, `S_4(C B) = det(C) S_4(B)` holds exactly (also
    verified for the original zero basis: remains zero).
  Hence `S_4` is a basis-covariant intrinsic matrix-space invariant that is
  **not** left-right invariant (exact zero -> rank-2 witness), so it cannot
  be a local-GL invariant or universal spectral point.

---

## 8. Coordinate matroid and rank-locus no-gos (Theorem OS-5)

`data/results.json["checks"]["matroid_rank_locus_no_go"]`.

- **Basis independence.**  `W_diag = span{E00,E11}` in `Mat_2`: rank tables
  from `{E00,E11}` and from `{E00+E11, E00-E11}` are identical on all 16
  coordinate subsets.
- **Left-right non-invariance.**  Under the invertible shear
  `P = [[1,1],[0,1]]`, the coordinate matroid rank table changes on 4 of 16
  subsets (`masks 2,3,6,7`).  Thus the coordinate matroid is intrinsic to a
  matrix space but not a local-GL invariant; no monotone spectral point can
  factor through it.
- **Rank-1 locus nonmonotonicity over Q.**  `T_sk` slice space `W_sk` consists
  of skew-symmetric 3x3 matrices; every nonzero skew 3x3 matrix over `Q` has
  even rank (odd-dimensional skew-symmetric matrices are singular; a rank-1
  skew matrix `uv^T` satisfies `uv^T = -vu^T`, forcing `u,v` proportional and
  the matrix zero), so no rank-1 element exists.  Under the rank-1 local map
  `diag(1,0,0)` on matrix party 1, `S_sk` has `dim W = 2` and an explicit
  rank-1 element with coefficient vector `[1,0]` in the computed basis.  The
  **existence** of a rank-1 element is GL-left-right invariant and is not
  restriction-monotone (`False -> True`).
- **Labelled `GF(3)` rank counts** (finite cap, finite-field evidence only):
  `W_sk` has `{0:1, 2:26}` (27 elements); `S_sk` has `{0:1, 1:8}` (9
  elements).  These agree with the exact `Q` rank-stratum statement but are
  not used as `Q` invariants or for nc-rank certificates.

---

## 9. Candidate spectral-point axiom audit (exact)

`data/results.json["checks"]["spectral_candidate_audit"]` and
`["checks"]["dual_axiom_audit"]`.

| candidate | GL-invariant | normalized | monotone | multiplicative | additive | verdict |
|---|---|---|---|---|---|---|
| `dim W` | yes | yes | yes | yes | yes | class-K gauge point (CVZ18 Example 1.4); blind on matched pairs |
| `maxrank(W)` | yes | yes (`D_r -> r`) | yes | **no** (`1*1 -> 2`) | yes | not spectral |
| `ncrank(W)` | yes | yes (`D_r -> r`) | yes | **no** (`1*1 -> 2`) | yes | not spectral |
| `minrank(W)` | yes | **no** (`D_r -> 1` all `r`) | **no** (`Td 1 -> Tx 2`) | not claimed | not claimed | refuted |
| `dim W^perp` | yes | **no** (`15,14,13,12` vs `r`) | **no** (`0 -> 15`) | **no** (`2*2 -> 12`) | **no** (`2+2 -> 12`) | refuted on all four |
| `maxrank(W^perp)` | yes | **no** (`4` vs `r`) | **no** (`0 -> 4`) | **no** (`1*1 -> 4`) | **no** (`1+1 -> 4`) | refuted on all four |
| `stab_dim(W)` | yes | **no** (`26,20,14,8` vs `r`) | **no** (`Td 4 -> Tx 5`) | **no** (`7*7 -> 24`) | **no** (`7+7 -> 18`) | refuted on all four |

Exact witnesses:
- multiplicativity `W_row = span{E00,E01}`, `W_col = span{E00,E10}`,
  `W_prod` embedded `2 x 2` block space in `Mat_4`: `maxrank` and `ncrank`
  values `1, 1 -> 2`; shrinkable defects `1, 1, 2`.
- minrank monotonicity `Tx = ([[1,1],[0,0]] x I_2 x I_2) Td` recomputed
  exactly; `Td` slice space `D_2` contains rank-1 `E00`; `Tx` slice space is
  `span{I_2}` with every nonzero element rank 2.
- `stab_dim` normalization `<r>_4` values `26,20,14,8`; monotonicity
  `Td 4 -> Tx 5`; multiplicativity `W_row 7 * W_col 7 = 49 != 24`; additivity
  block diagonal `W_row (+) W_col` in `Mat_4` `18 != 7 + 7`.  (For
  `D_2 (+) D_2` block diagonal in `Mat_4` the value is `8 = 4 + 4`, so that
  particular witness does not refute additivity; the `W_row (+) W_col`
  witness does.)
- `dim W^perp` / `maxrank(W^perp)` witnesses as in Section 6.

---

## 10. Order-8 auxiliary records, honest negatives and open ledger

`data/results.json["checks"]["group_order8_records"]` and
`["checks"]["no_go_and_open_ledger"]`.

**Auxiliary order-8 group/cocycle records.**  Groups `Z_2 x Z_4` (trivial and
`alpha((a1,a2),(b1,b2)) = (-1)^{a2 b1}`), `D_4` (trivial and the normalized
`+-1` cocycle from the double cover `D_16 -> D_4`), and `Q_8` (trivial):
exact associativity/inverse/cocycle tables have `0` violations over all 512
triples per group.  Exact `stab_dim` values on both the 4-party `T_{G,alpha}`
and 3-party `A_{G,alpha}` records are `16, 22, 19, 22, 19` for
`Z2Z4_triv, Z2Z4_nontriv, D4_triv, D4_nontriv, Q8_triv`; 3-party canonical
pair ranks are `[8,8,8]` for all five.  Complete matched-profile
certification for these order-8 records is **not** claimed here (only
canonical pair ranks and exact group/cocycle tables are re-certified).

**Honest negatives.**
- `D4_triv` vs `Q8_triv`: `stab_dim = 19` both (committed sibling text records
  LU equivalence; not recomputed in-lane).
- `Z2Z4_nontriv` vs `D4_nontriv`: `stab_dim = 22` both; no equivalence claimed.
- `OA_plus` vs `OA_minus`: `stab_dim = 32` both; `K4` vs `T_pauli`: `11` both;
  `T_trivial` vs `T_alt`: `8` both.  No equivalence claimed for unseparated
  pairs.
- `Y3/U3`: same rank profile but different exact Gram spectra (norm² `3` vs
  `6`); not a matched-profile pair.
- No new universal spectral point; no new multiplicative invariant;
  `stab_dim`, `dim W^perp`, `maxrank(W^perp)` all fail axioms; `maxrank` and
  `ncrank` fail multiplicativity; `minrank` fails normalization and
  monotonicity.
- No asymptotic restriction/spectral separation, no `omega > 2` claim, no
  priority/novelty claim.

**Open problems.**
1. Complete classification of left-right invariants of 3-4 dimensional matrix
   spaces and whether any invariant separates `OA_plus/OA_minus`,
   `D4_triv/Q8_triv` or `Z2Z4_nontriv/D4_nontriv` without the epsilon
   contraction.
2. Whether a normalized/regularized variant of `stab_dim` or another
   operator-system invariant is restriction-monotone (the raw invariant fails
   all four spectral axioms here).
3. Exact asymptotic rates
   `lim_n stab_dim(W(T^{x n}))^{1/n}` and
   `lim_n ncrank(W(T^{x n}))^{1/n}`; no equality with `R~` or `Q~` claimed.
4. Exact minimal polynomial identity degrees for slice algebras of all
   matched-profile catalogue tensors beyond the `s_4` certificates here.
5. Whether a genuine GL-invariant matroid-like invariant exists; the
   coordinate matroid is basis-independent but not GL-invariant, and
   finite-field rank-locus counts are not `Q`-invariants.
6. Matched-profile separation of the order-8 nontrivial cocycle pair
   `Z2Z4_nontriv/D4_nontriv` and exact `Q~` of four-party group-basis
   tensors (nothing here bears on `omega > 2`).

**Residual risks.**
- All exact certificates are finite and over `Q`; finite-field `GF(3)` counts
  are labelled finite evidence only.  No bounded computation is promoted to
  an unbounded/asymptotic theorem.
- `maxrank`/`minrank`/`ncrank` exact values rely on explicit witnesses plus
  ambient/structural upper bounds; the coefficient-pattern search is
  deterministic and capped (never an exhaustive proof of universal ranks).
- `stab_dim` GL-invariance is proved symbolically and spot-checked on finite
  invertible filters; the linear-system dimension is exact over `Q`.
- Determinant factor irreducibility for `T_pauli` uses the rank-4 quadratic
  criterion; no general multivariate factorization over `C` is implemented.
- Amitsur–Levitzki `s_4 = 0` on `Mat_2` is certified on the declared 81-tuple
  cap; the general statement is cited from AL50.  The `Mat_4` `s_4` nonzero
  statement is one explicit witness.
- Primary-source metadata for Atkinson–Lloyd and the stabiliser/rank-locus
  context items are search snippets only (PDF fetches failed or were not
  attempted); they are not used as proof premisses.  DM18, CVZ18 and AL50
  were fetched/read.
- No priority or novelty over cited authors or committed sibling lanes is
  claimed.

---

## 11. Reproducibility

```bash
python3 -m experiments.round18_operatorsystems.run_all
python3 -m pytest -q tests/test_round18_operatorsystems.py
```

11 checks (`sources_and_status`, `definitions_and_caps`, `matched_profiles`,
`slice_space_and_dual_invariants`,
`stabilizer_invariant_and_separations`, `dual_axiom_audit`,
`group_order8_records`, `spectral_candidate_audit`,
`determinant_and_amitsur_levitzki`, `matroid_rank_locus_no_go`,
`no_go_and_open_ledger`), 0 failures, runtime about 13 s.
`data/results.json` is deterministic (`json.dumps(..., sort_keys=True,
indent=2)` + trailing newline; only ints/strings/lists/dicts/bools; Fractions
rendered as exact strings, no `Fraction(` text, no floats).  `manifest.json`
records `results_sha256`, `results_bytes`, source SHA-256 hashes for all
owned files and the test file, `check_count`, `claim_count`, and parameters.
Owned files: `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`notes.md`, `claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_operatorsystems.py`.
