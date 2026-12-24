# Round-18 lane `round18_spectral_no_go3` — four-party group/cocycle matched pairs, operator-invariant axiom no-gos, and finite orbit-supremum separators

Owner: `round18-spectral-no-go3` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18SNG3-` · directory `experiments/round18_spectral_no_go3/` ·
test file `tests/test_round18_spectral_no_go3.py` · base commit `fbaf7c8`.

Commands:

```bash
python3 -m experiments.round18_spectral_no_go3.run_all
python3 -m pytest -q tests/test_round18_spectral_no_go3.py
```

This lane owns only `experiments/round18_spectral_no_go3/**` and
`tests/test_round18_spectral_no_go3.py`.  Committed sibling lanes and root
documents are read at most as committed text/JSON/TSV; they are never imported,
executed or edited.  All central arithmetic is exact: Python `int` and
`fractions.Fraction` over Q.  There is **no floating point, no randomness, no
wall clock, no third-party library and no sibling-lane import** in
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`.  Bounded computations carry declared caps and certify finite
facts only; no bounded scan is promoted to an asymptotic theorem.  No
`omega > 2`, priority, novelty or physics claim is made.

**Startup primary-literature verification (executed before lane files were
written).**  `web_search` response ids: `my144zejvvjr5d` (three queries: CVZ
universal points/gauge points; VZ26 interval theorem; VBCLNWZ25 moment
polytope of matrix multiplication) and `my144yw631qhi1` (three queries: DM18
maxrank/ncrank definitions; Landsberg 111-algebra Theorem 7.4; WDGC13
entanglement polytopes).  `fetch_content` response ids: `my1451osbp59hj`
(abstracts of arXiv:1709.07851v3, arXiv:2611.34664v1, arXiv:2503.22633v1),
`my1454gj18ag0m` (abstracts of arXiv:1606.06701v1, arXiv:1208.0365v4, and
Landsberg Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11 full PDF),
`my145a91ezh3o5` (arXiv:1709.07851v3 HTML full text, including Section 1.1
items (a)–(d), Theorem 1.1, Example 1.4 and Proposition 1.6).  Exact versions,
URLs, DOI/arXiv identifiers, theorem labels and declared ASCII snippet SHA-256
hashes are in `data/results.json["primary_sources"]` and Section 8.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact certificate matching a cited or
committed value), **conditional** (explicit cited external premiss), **open**,
**negative/refuted**.

---

## 0. Short verdict

1. **Four-party matched-profile group/cocycle catalogue (SNG3-02).**  Exact
   profiles are recomputed for six four-party `T_{G,alpha}` records: `F_2^2`
   trivial/Pauli/alternating, `F_2^3` trivial/k1, and `C_4` trivial.  All have
   valid normalised unit-modulus cocycles (0 violations over all `d^3` triples),
   support `d^2`, are concise and connected, and have complete labelled flat
   profile `[d,d,d^2,d,d^2,d,d]` on masks `[1,3,5,7,9,11,13]`.  Exact matched
   profiles hold for `T_F2_2_triv/T_F2_2_pauli`, `T_F2_2_triv/T_F2_2_alt`,
   `T_F2_3_triv/T_F2_3_k1`, and for `T_C4_triv/T_F2_2_triv` (same labelled
   profile across different order-4 groups).
2. **Diagonal/torus cocycle-blindness theorem (SNG3-03, proved).**  For a fixed
   finite group `G` and any unit-modulus normalised 2-cocycle `alpha`, every
   diagonal-filter reduced Gram on every canonical cut of `T_{G,alpha}` is
   diagonal and independent of the cocycle phases (`|alpha|=1` and the support
   graph makes all cross terms vanish).  Hence all diagonal-filter/torus
   profile catalogues coincide for all cocycles on the same group.  Exact grid:
   `F_2^2` 1296 filters per cocycle (3 cocycles, **0 differences**); `F_2^3`
   16 filters per cocycle (2 cocycles, **0 differences**).  No diagonal/orbit
   torus supremum separates `T_trivial/T_pauli` or `T_F2_3_triv/k1`.
3. **Ambient-box sandwich for support functionals (SNG3-04, proved with finite
   certificates).**  For a rational per-party linear functional `w` on sorted
   one-party spectra, if its ambient maximum over the product of sorted
   simplices is attained at a vertex tuple realisable by an explicit
   coordinate-box/top-weight selection, then `Lambda_w` equals that ambient
   maximum on every same-order all-cuts-flat group/cocycle tensor and is blind
   on matched pairs.  On `F_2^2` (d=4) 17 vertex tuples are validated against
   both matched tensors and **1516 of 4096** declared weight-grid combinations
   are certified blind (2580 undecided, 147 undecided vertex tuples); on `F_2^3`
   (d=8) 42 tuples are validated and **976 of 4096** are certified blind (3120
   undecided, 1504 undecided vertex tuples).  Explicit certified values:
   `sum_negative_top1_each_party` = `-1`;
   `nonmonotone_second_eigenvalue_each_party` = `2`;
   `mixed_second_and_flat` = `5/4`; the 3-party `D_2/W_3` weight
   `(-1,-1,-1)` extended to four parties is blind at `-1`.  Remaining weights
   are recorded honestly as undecided, not separators.
4. **Corrected 2x2x2 rational support-functional separation (SNG3-05).**
   `W_3` has exact rational profile `(2/3,1/3)^3` and `D_2` (squared weights
   `(1,2)`) the same matched profile.  With the corrected rational vertex lists
   (Kronecker/GHZ class **5 vertices**; W class **4 vertices**; the
   box/upper-pyramid descriptions are strictly too large) the rational support
   functional `w=(-1,-1,-1)` gives `Lambda_w(D_2) = -3/2` and
   `Lambda_w(W_3) = -2`, exact gap `1/2`.  Single-coordinate weights and the
   positive top-eigenvalue sum are blind on this pair.
5. **Operator-invariant exact catalogue and axiom failures (SNG3-06/07/08).**
   - `stab_dim` on unit diagonal slice spaces in `Mat_r` (`r=1..4`) is
     `2,4,6,8` (fails normalization); it fails monotonicity on an exact
     restriction (`<2>_3`, `4 -> 6` for `S=|000>`), multiplicativity
     (`stab_dim(W_row)=7`, `stab_dim(W_col)=7`, `stab_dim(W_prod)=24`,
     `49 != 24`), and additivity (`stab_dim(W_sum)=18 != 7+7`).  It separates
     `T_F2_2_triv` (8) from `T_F2_2_pauli` (11), `T_F2_3_triv` (16) from
     `T_F2_3_k1` (22), and `W_3` (5) from `GHZ_3` (4), but is not monotone or
     normalized.
   - `maxrank` passes S1/S2/S4 but fails S3 (`1*1 != 2` on `W_row`, `W_col`,
     `W_prod`).  `ncrank` passes S1/S2 (monotonicity proof) and fails S3
     (`1*1 != 2`; exact blow-up witness rank 4 at d=2 gives `ncrank=2`).
   - dual `maxrank` fails S1 (`<1>_4` gives 0 vs 1), S2 (anti-monotone exact
     `1 -> 2` on `T=|000>+|110>` to `S=|110>`), and S3 (`1*1 != 4` via the
     explicit permutation row-images `(1,3,0,2)` in `W_prod^perp`).
   - slice determinant on `T_F2_2_triv/T_F2_2_pauli`: exact identities
     `D_triv = prod_{s in F_2^2} (sum_c chi_s(c) lambda_c)` (11 monomials,
     4 distinct linear factors) and `D_pauli = -q^2` with
     `q = lambda0^2 - lambda1^2 - lambda2^2 + lambda3^2` (10 monomials, one
     irreducible quadratic factor multiplicity 2).  Total degree equals `dim W`
     = the class-K gauge cut rank (passes all four axioms but is blind); the
     zero-locus indicator fails normalization (`1` on every `<r>_4`) and
     additivity (`<2>_4 (+) <2>_4 = <4>_4` gives `1 != 2`); factor
     multiplicity fails normalization (`1` on every `<r>_4`).
   - `I_4` in fixed format `4^4` gives `0,0,0,24` on `<1>,<2>,<3>,<4>_4`
     (and natural-format `I_r(<r>_4) = r! = 1,2,6,24`) and scales `24 -> 48`
     under party-0 `diag(2,1,1,1)` (`det=2`); it fails all four axioms with
     exact witnesses (`0*0 != 24`; `0+0 != 24`).
   - `R_d` is undefined on all unit tensors `<r>_4`, `r >= 2`, because the
     crossing flattening has rank `r < r^2` (determinant 0); only `r=1` is
     defined.  `LP` is undefined on all `<r>_4`, `r >= 2`, because the `r`
     rank-1-line slices are `E_jj` of rank `1 < r`.  Exact LP cycle-length
     histograms: `C_4` `[[2,2],[4,4]]`, `F_2^2` `[[2,6]]`, `F_2^3` `[[2,28]]`.
6. **Structural no-go statements (SNG3-08).**  (i) Relative-character no-go:
   if `F((x A_i)T) = (prod det A_i)^e F(T)` with `e != 0` and `F(T) != 0`,
   the GL orbit realises every nonzero scalar multiple of `F(T)`, so every
   GL-invariant function of the scalar `F` factors through the zero locus and
   cannot be normalized across unit tensors.  (ii) Domain no-go: a universal
   spectral point must be finite and normalized on every `<r>_k`; `R_d` and
   `LP` fail this.  (iii) Invariant-collision: the exact unit-tensor value
   tables of `stab_dim`, `I_4`, slice-det indicator and factor multiplicity
   prohibit any scalar function of the invariant value alone from being
   normalized.
7. **Symmetric/rank-vector candidate audit (SNG3-09).**  Exact receipt of
   failures: arithmetic mean multiplicativity `8/3 != 25/9`; geometric mean
   additivity `36 > 32`; root-mean-square squared normalization `4 != 2`;
   `max_cut_rank` multiplicativity `6 != 9` and additivity `5 != 6`;
   `min_cut_rank` multiplicativity `2 != 1` and additivity `3 != 2`;
   rank product `M^theta` strictly superadditive `12 > 6 + 4 sqrt(2)`
   (`36 > 32`); support size fails GL invariance/monotonicity (`2 -> 8` under
   the invertible shear `[[1,1],[0,1]]^{x3}` on `<2>_3`).  The only known
   normalized additive multiplicative cut-rank functions remain single-cut
   gauge points.
8. **Honest negative finding.**  No new universal spectral point is
   constructed; no spectral-point separator is obtained for any four-party
   same-order group/cocycle pair; all `M`-equalities of those pairs remain open
   (`M(T_F2_2_triv)=M(T_F2_2_pauli)`, `M(T_F2_3_triv)=M(T_F2_3_k1)`,
   `M(T_C4_triv)=M(T_F2_2_triv)`), as do exact four-party moment polytopes,
   `Q~(T_{G,alpha})` and `omega > 2`.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and `parameters.caps`.

| item | declaration |
|---|---|
| parties / masks | `[n]={0,...,n-1}`; canonical masks contain party 0 and exclude full: `n=3 [1,3,5]`, `n=4 [1,3,5,7,9,11,13]`; bit `i` is party `i` |
| reduced state | `rho_A(T)=Tr_{A^c}|T><T|/<T,T>`; exact Gram computed on the smaller side of each canonical cut |
| profile `B(T)` | tuple over canonical cuts of sorted normalized nonzero eigenvalues of `rho_A(T)` |
| `M(T)`, `Delta_T` | `M(T)=closure{B((x A_i)T) : A_i in GL(V_i)}`; `Delta_T=pi(M(T))` is the one-party moment polytope; for `n=3` `pi` is a bijection |
| universal spectral point | CVZ17 Section 1.1: (S1) `xi(<r>_k)=r`; (S2) restriction monotone; (S3) tensor multiplicative; (S4) direct-sum additive |
| `T_{G,alpha}` | `sum_{a,b in G} alpha(a,b) |a,b,ab,(ab)^{-1}>`, support `d^2`, `d=|G|`; inverse-output differs from duplicated output by a party-3 basis permutation |
| top-weight oracle | for integer weight vectors `a_i`, the top-weight sub-tensor keeps support terms maximising `sum_i a_i[t_i]`; it lies in the GL-orbit closure `M(T)` |
| sorted simplex vertices | `v_k=(1/k,...,1/k,0,...,0)`, `k=1..d`; vertices of the sorted probability simplex |
| operator invariants | `stab_dim` (left-right stabiliser Lie algebra dimension), `maxrank` (DM18 Def. 1.3), `ncrank` (DM18 Def. 1.9 blow-up), dual `maxrank` on `W^perp`, slice determinant `D_W(lambda)`, alternating contraction `I_d`, `R_d=det(X_{02|13})/I_d^d`, `LP` rank-1 line-pencil multiset |
| fields | exact `int` and `Fraction` over Q; real/complex only in cited statements |
| caps | 6 four-party records, max order 8, max support 64; diagonal grids 1296 (`n=4,d=4`) and 16 (`n=4,d=8`); weight grid `8^4=4096`; `2^d <= 256` subgroup enumeration; maxrank coefficient grid `{-1,0,1}^k`, `k<=4`; stab_dim linear systems up to 36 variables and 64 equations; slice-det 24 Leibniz terms; `I_4` 24 permutations; 2x2x2 vertices 5 and 4 |

Bounded scans certify finite facts only.

---

## 2. Four-party group/cocycle catalogue and diagonal blindness

Exact records (`core.group_records`; masks `[1,3,5,7,9,11,13]`):

| record | group | d | cocycle | profile ranks | all flat | concise | connected |
|---|---|---|---|---|---|---|---|
| `T_F2_2_triv` | `F_2^2` | 4 | trivial | `[4,4,16,4,16,4,4]` | yes | yes | yes |
| `T_F2_2_pauli` | `F_2^2` | 4 | `a0*b1` | `[4,4,16,4,16,4,4]` | yes | yes | yes |
| `T_F2_2_alt` | `F_2^2` | 4 | `a0*b1+a1*b0` | `[4,4,16,4,16,4,4]` | yes | yes | yes |
| `T_C4_triv` | `C_4` | 4 | trivial | `[4,4,16,4,16,4,4]` | yes | yes | yes |
| `T_F2_3_triv` | `F_2^3` | 8 | trivial | `[8,8,64,8,64,8,8]` | yes | yes | yes |
| `T_F2_3_k1` | `F_2^3` | 8 | `a0*b1` | `[8,8,64,8,64,8,8]` | yes | yes | yes |

All cocycles satisfy the normalised cocycle identity over all `d^3` triples with
0 violations.  Every matched pair listed in Section 0 has exactly equal labelled
profiles including exact normalized spectra.

**Theorem (diagonal/torus cocycle blindness, proved).**  Fix a finite group `G`
and two normalised unit-modulus 2-cocycles `alpha, alpha'`.  For every diagonal
filter `D=(x)_i diag(d_i)` with nonzero rational entries and every canonical
cut, the reduced Gram of `DT_{G,alpha}` is diagonal and its nonzero entries are
sums of products `|alpha(a,b)|^2 prod_i d_i(t_i)^2`; since `|alpha|=1`, the
profile equals that of `DT_{G,alpha'}`.  *Proof:* the support graph
`(a,b) -> (a,b,ab,(ab)^{-1})` makes every pair of distinct support terms
differ on at least one coordinate of each cut's chosen smaller side (or has
distinct orthogonal rest basis states), so cross terms vanish under diagonal
filters; phases only enter through `alpha \overline{alpha'}` on coincident
terms, which never occur off the diagonal; diagonal terms use `|alpha|^2=1`.
∎

Exact grid certificates: `F_2^2` 1296 filters per record (1296 = 6^4; identity,
four single-coordinate `2` filters, alternating `2`), 0 profile differences
among trivial/Pauli/alt; `F_2^3` 16 filters per record (2^4), 0 profile
differences trivial/k1.

---

## 3. Ambient-box sandwich and four-party support functionals

Let `S_d` be the sorted probability simplex with vertices `v_1,...,v_d`.  For a
rational linear functional `w=(w_0,w_1,w_2,w_3)` on four one-party spectra, its
ambient maximum over `S_d^4` is `sum_i max_{v in S_d} <w_i,v>`; write the
maximising vertex indices as `k=(k_0,...,k_3)`.  If some maximising `k` is
realised by a coordinate-box/top-weight selection of `T` (i.e. the singleton
spectra of the selected sub-tensor are exactly `(v_{k_0},...,v_{k_3})`), then
`Lambda_w(T)` is sandwiched between the achieved value and the ambient upper
bound, hence equals the ambient maximum and is blind on both matched tensors.

`core.discover_achievable_vertex_tuples` constructs and `core.box_realises_vertex_tuple`
verifies explicit index-subset boxes for the declared tuples (single-party
selections, pure corner, injective product pairs, finite subgroups).  Exact
counts of the finite `8^4 = 4096` declared weight grid (`core.weight_grid`):

| group | d | validated achievable vertex tuples | certified blind weights | undecided weights | undecided vertex tuples |
|---|---|---|---|---|---|
| `F_2^2` | 4 | 17 | 1516 | 2580 | 147 |
| `F_2^3` | 8 | 42 | 976 | 3120 | 1504 |

Special declared candidates on `F_2^2` (all certified blind with exact witness):

| weight | ambient max | achievable witness `k` | certified blind |
|---|---|---|---|
| `(-1,0,0,0)` each party (`-sum top1`) | `-1` | `(4,4,4,4)` | yes |
| `(0,1,0,0)` each party (non-monotone second eigenvalue) | `2` | `(2,2,2,2)` | yes |
| mixed `(0,1,0,0),(0,0,0,1)^3` | `5/4` | `(2,4,4,4)` | yes |
| single-party `(1,0,0,0)` only party 0 | `1` | `(1,1,1,1)` | yes |

Undecided weights (those whose ambient maximiser is not among the validated
coordinate-box vertices) are not claimed to separate; non-diagonal filters and
full four-party moment polytopes remain open.

---

## 4. Orbit-suprema and majorization ledger (four-party)

For every all-cuts-flat record with canonical ranks `r_b`, the flat identity
profile is the unique majorization minimum at every cut, so the purity-sum
orbit-supremum `G(T)=sup_{M(T)}(-sum_b p_2(mu_b))` is attained at the identity
and equals `-sum_b 1/r_b` exactly.  Exact values:

| records | ranks | purity-sum `G(T)` | uniform rank product |
|---|---|---|---|
| `T_F2_2_triv/pauli/alt`, `T_C4_triv` | `[4,4,16,4,16,4,4]` | `-11/8` | `2^18 = 262144` |
| `T_F2_3_triv/k1` | `[8,8,64,8,64,8,8]` | `-21/32` | `2^27 = 134217728` |

Hence every coordinatewise Schur-monotone orbit-supremum and all class-K
values are rank-determined and blind on all matched four-party pairs.

---

## 5. Operator invariants: exact catalogue and axiom audit

Exact unit diagonal slice spaces in `Mat_r` (slicing scheme `(row=0,col=1,fixed=(2,3))`;
4-party `<r>_4`):

| r | `stab_dim` | `maxrank` | `minrank` | dual dim | dual `maxrank` |
|---|---|---|---|---|---|
| 1 | 2 | 1 | 1 | 0 | 0 |
| 2 | 4 | 2 | 1 | 2 | 2 |
| 3 | 6 | 3 | 1 | 6 | 3 |
| 4 | 8 | 4 | 1 | 12 | 4 |

Matrix-space witnesses (`W_row=span{E00,E01}`, `W_col=span{E00,E10}`,
`W_prod=W_row (x) W_col` in `Mat_4`, `W_sum` block diagonal):
`stab_dim = 7, 7, 24, 18`; `maxrank = 1, 1, 2, 2`; `ncrank = 1, 1, 2`
(exact blow-up d=2 witness rank 4 for `W_prod`); dual dims `2,2,12,12`;
dual `maxrank(W_prod^perp) = 4` with explicit permutation witness
row-images `(1,3,0,2)` orthogonal to all of `W_prod`.

Slice determinants: on `T_F2_2_triv`, `D_triv` is a product of four distinct
linear forms (11 monomials), `D_triv(lambda)=prod_{s in F_2^2} sum_c chi_s(c)
lambda_c`; on `T_F2_2_pauli`, `D_pauli = -q^2` with `q = lambda0^2 - lambda1^2
- lambda2^2 + lambda3^2` (10 monomials, quadratic symmetric matrix rank 4).
`stab_dim` catalogue values: `<2>_3 4`, `<3>_3 6`, `GHZ_3 4`, `W_3 5`,
`T_F2_2_triv 8`, `T_F2_2_pauli 11`, `T_F2_2_alt 8`, `T_F2_3_triv 16`,
`T_F2_3_k1 22`, `T_C4_triv 8`.

Alternating contraction `I_4` in format `4^4`: `0,0,0,24` on embedded
`<1>_4..<4>_4`; natural-format `I_r(<r>_4) = r! = 1,2,6,24`; exact scaling
`24 -> 48` under party-0 `diag(2,1,1,1)`; `0*0 != 24` multiplicativity and
`0+0 != 24` additivity witnesses.  `R_d` domain: crossing cut `mask 5` rank
`1,2,3,4` vs ambient `r^2 = 1,4,9,16`; determinant defined only at `r=1`.
`LP` domain: unit slices `E_jj` rank 1 `< r` for `r >= 2`; histograms
`C_4 [[2,2],[4,4]]`, `F_2^2 [[2,6]]`, `F_2^3 [[2,28]]`.

Axiom audit summary (exact witnesses in `data/results.json["axiom_audit"]`):

| candidate | S1 | S2 | S3 | S4 | verdict |
|---|---|---|---|---|---|
| `maxrank` | pass | pass | fail `1*1!=2` | pass | not spectral |
| `ncrank` | pass | pass | fail `1*1!=2` | pass on witness | not spectral |
| dual `maxrank` | fail `<1>_4: 0!=1` | fail `1->2` | fail `1*1!=4` | pass on witness | not spectral |
| `stab_dim` | fail `2r!=r` | fail `4->6` | fail `7*7!=24` | fail `18!=14` | not spectral |
| slice-det total degree | pass | pass | pass | pass | equals gauge `dim W`, blind |
| slice-det zero indicator | fail | pass on tests | pass on tests | fail `1!=2` | not spectral |
| `I_4` | fail `0,0,0,24` | fail `24->48` | fail `0*0!=24` | fail `0+0!=24` | not spectral |
| `R_d` | undefined `r>=2` | undefined | undefined | undefined | domain no-go |
| `LP` | undefined `r>=2` | n/a | n/a | n/a | domain no-go |
| support size | pass | fail (GL/monotone) | pass | pass | not spectral |

Structural no-go proofs are recorded in `notes.md` Section 5 / `axiom_audit`:
relative character for `I_4` and slice determinant; domain no-go for `R_d`, `LP`;
invariant-collision for `stab_dim`, `I_4`, indicator and multiplicity.

---

## 6. Symmetric/rank-vector candidates and 3-party separator

Canonical 3-party rank vectors (masks `[1,3,5]`):
`u=(2,2,1)`, `v=(2,1,2)`, `w=(1,2,2)`, `x=(3,2,2)`, `y=(2,3,2)`.
Exact failures: arithmetic mean multiplicativity `8/3 != 25/9`; geometric mean
additivity in cubes `36 > 32`; RMS squared normalization `4 != 2`;
`max` multiplicativity `6 != 9` and additivity `5 != 6`; `min` multiplicativity
`2 != 1` and additivity `3 != 2`; rank product mixed theta superadditive
`12 > 6+4 sqrt(2)` (`36 > 32`); support size `2 -> 8` under shear.

2x2x2 rational polytopes (corrected vertex lists):
`Kronecker_2x2x2` 5 vertices `(1/2,1/2,1/2)`, permutations of `(1/2,1/2,1)`,
and `(1,1,1)`; `Delta(W_3)` 4 vertices `(1,1,1)` and permutations of
`(1,1/2,1/2)`.  With `w=(-1,-1,-1)`: `Lambda_w(D_2)=-3/2`,
`Lambda_w(W_3)=-2`, gap `1/2`.  `W_3` exact profile `(2/3,1/3)^3` matches
`D_2` (squared weights `(1,2)`).  Single-coordinate weights and positive
top-eigenvalue sum are blind (`1` and `3` respectively).

---

## 7. Open ledger, negatives, residual risks

**Open ledger** (`data/results.json["open_ledger"]`):
`OPEN-SNG3-1` `M(T_trivial)=M(T_pauli)`; `OPEN-SNG3-2`
`M(T_F2_3_triv)=M(T_F2_3_k1)`; `OPEN-SNG3-3`
`M(T_C4_triv)=M(T_F2_2_triv)`; `OPEN-SNG3-4` non-diagonal support-functional
separator; `OPEN-SNG3-5` exact four-party moment polytopes; `OPEN-SNG3-6`
`Q~(T_{G,alpha}) in [1,d]`; `OPEN-SNG3-7` exotic universal spectral point;
`OPEN-SNG3-8` `omega > 2`.

**Honest negatives.**  No new universal spectral point; no spectral separator
for any four-party same-order group/cocycle pair; undecided weight-grid
combinations are not separators; 2x2x2 polytopes rely on cited classification;
no `omega > 2` claim.

**Residual risks** (`data/results.json["residual_risks"]`): bounded finite
grids/caps; cited 2x2x2 vertex classification; unrefereed VBCLNWZ25/VZ26 v1
preprints; small witness spaces for invariant failures; undecided weight grids;
no priority/novelty claim over cited authors or committed sibling lanes.

---

## 8. Primary sources (versions, URLs, theorems, hashes)

Exact snippet SHA-256 hashes are in `data/results.json["primary_sources"]`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018), J. Amer.
   Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996;
   <https://arxiv.org/abs/1709.07851v3>; fetched `my1451osbp59hj`,
   `my145a91ezh3o5`.  Used: Section 1.1 items (a)–(d), Theorem 1.1, Example
   1.4 (gauge points), Proposition 1.6 (`Q~=min`, `R~=max`).
2. **VZ26** — J. Zuiddam, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026), DOI 10.48550/arXiv.2611.34664;
   <https://arxiv.org/abs/2611.34664v1>; fetched `my1451osbp59hj`.  Unrefereed
   v1 preprint.  Used: abstract interval theorem.
3. **VBCLNWZ25** — M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer,
   M. Walter, J. Zuiddam, *The moment polytope of matrix multiplication is not
   maximal*, arXiv:2503.22633v1 (28 Mar 2025), DOI
   10.48550/arXiv.2503.22633; <https://arxiv.org/abs/2503.22633v1>; fetched
   `my1451osbp59hj`.  Unrefereed v1 preprint.  Used: abstract separation and
   no-go statement.
4. **DM18** — H. Derksen, V. Makam, *On non-commutative rank and tensor rank*,
   Linear and Multilinear Algebra 66(6) (2018) 1069–1084, DOI
   10.1080/03081087.2017.1337058, arXiv:1606.06701v1 (21 Jun 2016);
   <https://arxiv.org/abs/1606.06701v1>; fetched `my1454gj18ag0m`.  Used:
   Definition 1.3 (`maxrank`), Definition 1.9 (`ncrank`, blow-up), Proposition
   1.11 (`maxrank <= ncrank < 2 maxrank`).
5. **LANDSBERG22** — J. M. Landsberg, *Geometry and complexity theory*,
   Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11, DOI
   10.13137/2464-8728/34006; <https://rendiconti.dmi.units.it/volumi/54/011.pdf>;
   fetched `my1454gj18ag0m`.  Used: Definition 7.3 and Theorem 7.4 (111-algebra
   commutative unital with injective projections), Section 2.1/7.4 context.
6. **WDGC13** — M. Walter, B. Doran, D. Gross, M. Christandl, *Entanglement
   Polytopes: Multiparticle Entanglement from Single-Particle Information*,
   arXiv:1208.0365v4 (14 Nov 2014), Science 340(6137) (2013) 1205–1208, DOI
   10.1126/science.1232957; <https://arxiv.org/abs/1208.0365v4>; fetched
   `my1454gj18ag0m`.  Used: three-qubit GHZ/W polytope classes (corrected
   rational vertex lists carried in-lane).

**Novelty verdict:** none of the mechanisms is claimed new; the lane's
contribution is an exact, self-contained four-party diagonal-blindness +
ambient-sandwich obstruction package, an explicit operator-invariant axiom
audit with structural relative-character/domain no-gos, and the corrected
2x2x2 rational separator reproduction.  No priority is claimed.

---

## 9. Reproducibility and manifest

```bash
python3 -m experiments.round18_spectral_no_go3.run_all       # writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_spectral_no_go3.py   # lane tests
```

- 11 checks `C01`–`C11`, 0 failures; results deterministic (sorted keys,
  2-space indent, trailing newline, only strings/ints/bools/lists/dicts).
- `manifest.json` binds `results_sha256`, `results_bytes`, `owned_source_sha256`
  (all owned files and the test file) and `cited_text_sha256` (committed sibling
  text read-only).
- Runner runtime is about 19 s (dominated by the exact 1296-filter `F_2^2`
  diagonal grid and the weight-grid sandwich); pytest is a few seconds.
