# Round-18 Wave-11 lane `round18_operator_dual4` — dual slice-space, determinant/epsilon-contraction and factor-degree invariants, with exact spectral-point no-gos on matched-profile pairs

Owner `round18-operator-dual4` · round 18 · goal `my0rmxio-n1hkoc` ·
claim prefix `R18OD4-` · directory `experiments/round18_operator_dual4/` ·
test file `tests/test_round18_operator_dual4.py` · base commit `a597269`.

Commands:

```bash
python3 -m experiments.round18_operator_dual4.run_all
python3 -m pytest -q tests/test_round18_operator_dual4.py
```

Owned paths only: `experiments/round18_operator_dual4/**` and
`tests/test_round18_operator_dual4.py`.  Committed sibling lanes and root
documents are read at most as committed text (`notes.md`, `claims.tsv`,
`data/results.json`), never imported, executed or edited.

All central arithmetic is exact: Python `int` and `fractions.Fraction` over
`Q`, plus pairs of Fractions over `Q(i)` (`a + b i`, `i^2 = -1`) used for an
explicit DFT/Hadamard left-right equivalence certificate.  There is **no
floating point, no randomness, no wall clock, no third-party numerical
library and no sibling-lane import** in `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded finite computations carry declared caps
(`data/results.json.checks.C02.result.caps`) and certify finite facts only;
no finite computation is promoted to an unbounded or asymptotic theorem.
No `omega > 2`, priority or novelty claim is made.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response id **`my10k60d2prkh6`** (three queries:
CVZ `arXiv:1709.07851` spectral points; Derksen–Makam `arXiv:1606.06701`
commutative/noncommutative rank; Yamaguchi `arXiv:1405.1900` group
determinant).  `fetch_content` response ids **`my116xebw5vgb0`**
(`https://arxiv.org/abs/1709.07851`, abstract v3), **`my116xiegjbmro`**
(`https://arxiv.org/abs/1405.1900`, abstract v1), **`my116xm6dcxmyf`**
(`https://arxiv.org/abs/1606.06701`, abstract v1).  Exact versions, URLs and
used statements are recorded in `data/results.json.checks.C01.result.sources`
and §10.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact value agreeing with a
committed sibling or cited source), **refuted** (explicit counterexample),
**negative**, **open**.

---

## 0. Short verdict

1. **Matched-profile families reconstructed and re-certified (`C03`).**  All
   12 declared group/cocycle records (`C4_triv`, `F2_2_triv`,
   `F2_2_pauli`, `T_alt`, `F2_3_triv`, `F2_3_k1`, `D4_triv`, `Q8_triv`,
   `F2_4_triv`, `F2_4_k1`, `F2_4_k2`, `Z3_2_triv`) have exact group and
   normalised unit-modulus cocycle certificates (`d^3` triples, **0
   violations**), and all 14 labelled cuts have exact Gram rank/flatness
   matching canonical ranks `[d, d, d^2, d, d^2, d, d]`, balanced, concise
   and connected.  The non-group pairs `OA_+/OA_-` (profile
   `[4,16,16,4,16,4,4]`, all flat), `m0/m1` (profile `[4,12,12,4,12,4,4]`,
   non-flat with exact eigenvalue distribution `1^8, 2^4` on every `2|2`
   cut and identical block characteristic polynomials), and `T_sk/S_prime`
   (3-party `[3,3,3]`, flat) are matched.  `T_alt` is **GL-equivalent to
   `F2_2_triv`** by the exact diagonal sign maps `diag(1,1,1,-1)` on parties
   0,1,2 (`chi = -1`, slice relation verified).
2. **Dual slice-space invariants extended to all declared records and cuts
   (`C04`).**  For every declared record and every labelled 2|2 (resp.
   3-party) slicing: exact `dim W`, `dim W^perp`, `maxrank(W)`,
   `maxrank(W^perp)` with a certified upper bound (ambient, common kernel or
   determinant identically zero) and an explicit witness, plus explicit
   low-rank dual witnesses.  All 72 table rows are exact.  In particular
   `maxrank(W^perp) = d` **exactly** for `d = 8` (`F2_3_triv`, `F2_3_k1`,
   `D4_triv`, `Q8_triv`), `d = 9` (`Z3_2_triv`) and `d = 16`
   (`F2_4_triv/k1/k2`, dual dimension 240), sharpening the committed
   `R18OA3` lower bounds (OPEN-4/OPEN-6); these invariants remain blind on
   all matched pairs except the known `m0/m1` separation `maxrank(W^perp)`
   `3` vs `2` on cut `03|12` (reproduced here).
3. **New GL^4-invariant separation of `m0` and `m1` by the dual determinant
   factor pattern (`C05`, Theorem OD4-1).**  On cut `01|23` (where both dual
   spaces have dimension 4 and `maxrank(W^perp) = 4`), the determinant
   restricted to `W^perp` is
   - `m0`: `Delta_{W^perp} = -(c_0 c_2)^2`, a **perfect square over `C`**
     with factor-degree multiset `{1,1}` and multiplicities `(2,2)`
     (not squarefree);
   - `m1`: `Delta_{W^perp} = (c_0 c_3 - c_1 c_2)(c_0 c_3 + c_1 c_2)`,
     a product of two distinct rank-4 quadratic forms, each irreducible
     over `C`, hence **squarefree over `C`** with factor-degree multiset
     `{2,2}` (not a square).
   Both "is a square over `C`" and "is squarefree over `C`" are invariant
   under invertible linear coordinate changes (hence under left-right GL
   equivalence of `W^perp`).  Since `m0`, `m1` are concise with singleton
   flattening ranks 4, full-rank singleton rigidity makes them non-GL and
   single-copy restriction-incomparable in both directions.  This is a new
   invariant and a new cut, independent of the committed `maxrank(W^perp)`
   separation on `03|12`.
4. **New GL^4-invariant separation of `C4_triv` and `F2_2_triv` by the
   degree-4 epsilon contraction `I` (`C07`, Theorem OD4-2).**  For 4-party
   local dimension 4, `I(T) = sum T_a T_b T_c T_d prod_p eps4[a_p,b_p,c_p,d_p]`
   is a relative `GL^4` invariant with character `prod_p det(A_p)`, so its
   zero locus is `GL^4` invariant.  Exact values: `I(C4_triv) = 0`
   (the cyclic group `C4` admits no complete mapping: no ordered 4-tuple has
   `a`, `b`, `a+b` all distinct), `I(F2_2_triv) = 192`, `I(T_alt) = -192`
   (consistent with `T_alt`'s `chi = -1` equivalence to `F2_2_triv`),
   `I(F2_2_pauli) = 0`, `I(K4) = 288`, `I(OA_+) = 96`, `I(OA_-) = 48`,
   `I(<r>_4) = 0,0,0,24` for `r = 1,2,3,4`.  Therefore `C4_triv` and
   `F2_2_triv` are **non-GL** and, being concise, single-copy
   restriction-incomparable in both directions.  This resolves the pair left
   open by committed `R18AR`/`R18OA3`.
5. **Exact single-cut no-go: `C4_triv` vs `F2_2_triv` is invisible to every
   left-right invariant of `W` or `W^perp` on cut `01|23` (`C06`,
   Theorem OD4-3).**  Explicit invertible `Q(i)` matrices
   `P = H^{-1} F` and `Q = F^{-1} R H` (Fourier `F`, Hadamard `H`, column
   permutation `R`) satisfy `P W(C4_triv) Q = W(F2_2_triv)` (span equality,
   verified exactly over `Q(i)`).  Hence `dim`, `maxrank`, `minrank` and the
   determinant factor pattern of both `W` and `W^perp` coincide; a `C4/V4`
   separator must use multi-cut / full 4-party data (such as `I`).
6. **Dual invariants blind on `T_sk/S_prime` and on order-4 group dual
   spaces (`C05`, `C09`).**  Both `T_sk` and `S_prime` have 6-dimensional dual
   spaces in `Mat_3` with `maxrank(W^perp) = 3`, `minrank(W^perp) = 1`, and
   dual determinant cubic **irreducible over `C`** (exact certificates:
   linear in one variable with irreducible quadratic content of rank 3/4
   not dividing the remainder).  The slice determinants are `0` (`T_sk`,
   skew-symmetric) and `x_a (x_b^2 + x_c^2)` (`S_prime`), so the known
   `maxrank(W) = 2` vs `3` separation (verified on all three slicings) is a
   slice determinant separation; dual invariants do not separate them.
   All four order-4 group dual determinants have 72 monomials, none is a
   square over `C`, and `minrank(W^perp) = 1` via explicit rank-1
   algebra witnesses (zero divisors in the twisted group algebra).
7. **Complete axiom refutations for the dual candidates (`C08`).**
   `maxrank(W^perp)` fails **all four** CVZ axioms: restriction monotonicity
   (`OA_+` value `0` -> restriction `S_abs = |0000>` value `4`, exact
   increase), normalization (`<r>_4` values `4,4,4,4` vs `1,2,3,4`),
   multiplicativity (`W_row`, `W_col` values `1,1` -> product `4`), and
   additivity (`1+1 -> 4`).  `dim W^perp` fails monotonicity (`0 -> 15`),
   normalization (`16-r` vs `r`), multiplicativity (`2*2 -> 12`) and
   additivity (`2+2 -> 12`).  `minrank(W^perp)` fails normalization
   (`1,1,1,1` vs `r`), multiplicativity (`T_aniso x T_aniso`: `2*2 -> 2`,
   certified with an explicit rank-2 element and an exact rank-1
   non-membership argument) and additivity (`1+1 -> 1`); its restriction
   monotonicity is **not refuted** (no witness found; recorded open).
   `I` is not a spectral point candidate: it is format-specific (4^4 only),
   fails normalization, and is not defined under tensor products or direct
   sums.  The determinant factor patterns are GL-orbit invariants only, not
   numeric spectral points.  **No new universal spectral point and no new
   multiplicative/normalized additive invariant is constructed.**
8. **Honest negatives / opens preserved (`C09`, `C10`).**  `D4_triv` vs
   `Q8_triv` (and the order-8/16 matched pairs) remain unseparated by every
   invariant computed here (all dual dimensions/maxranks/minranks blind; dual
   determinant of degree 8 in 56 variables is not expanded).  `m0/m1` dual
   minrank on cuts `02|13` is only an open witness bound; the nondeg `Z3^2`
   cocycle needs `Q(zeta_3)`, outside the declared `Q/Q(i)` contract.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json.checks.C02.result`.

- Tensor `(dims, supp)` with finite exact rational support; global nonzero
  scaling is irrelevant.
- Slicing scheme `(row, col, fixed)`: matrix rows = leg `row`, columns = leg
  `col`, slice label = tuple of `fixed` legs.  Slice space
  `W(T) = span_Q{M_f} <= Mat_{nr,nc}(Q)`; `dim W` equals the flattening rank
  of `{row,col}|{fixed}` (checked in `C04`: `dim_W_matches_cut_rank`).
- Dual slice space `W^perp = {Y : tr(M^T Y) = 0 for all M in W}`.  Under
  invertible local maps, `W -> P W Q^T` and `W^perp -> P^{-T} W^perp Q^{-1}`
  (left-right equivalence); `dim`, `maxrank`, `minrank` and the determinant
  factor pattern of `W^perp` are left-right invariants.
- `maxrank(W) = max{rank M : M in W}`, `minrank(W) = min{rank M : 0 != M}`.
- **Dual determinant** `Delta_V(c) = det(sum_k c_k Y_k)` for a basis `{Y_k}`
  of `V = W^perp` when `V` contains full-rank matrices (else identically 0).
  Up to nonzero scalar and invertible coordinate change it is a left-right
  invariant; its perfect-square-over-`C` and squarefree-over-`C` properties
  are invariants.
- **Degree-4 epsilon contraction** for format `4^4`:
  `I(T) = sum_{a,b,c,d} T_a T_b T_c T_d prod_{p=0}^3 eps4[a_p,b_p,c_p,d_p]`
  where `eps4` is the alternating 4-form on `{0,1,2,3}`.  Under
  `(A_0 x ... x A_3)`: `I -> (prod_p det A_p) I`; over `C` the zero locus is
  GL invariant.  `Lambda^4(C^d)` is 1-dimensional only for `d = 4`, so this
  relative invariant exists only for format `4^4` (exact `d = 5`
  counterexample in `C07`: `24 -> 0` under det-1 maps).
- **Matched profile**: all canonical labelled cut Gram ranks, flatness,
  eigenvalue distributions, traces and (for non-flat `m0/m1`) exact block
  characteristic polynomials coincide.
- **Fields**: `Q` (int/Fraction) for all certificates; `Q(i)` (pairs of
  Fractions) only for the explicit DFT/Hadamard equivalence in `C06`.
- **Caps** (`checks.C02.result.caps`): 12 group/cocycle records (orders
  `4,8,9,16`), 6 non-group 4-party tensors, 2 three-party tensors, 4 unit
  tensors, 4 auxiliary witnesses; 14/6 labelled cuts; max support 256; max
  dual dimension 240; dual analysis on `01|23` for group records with
  full-matrix cuts shortcut to zero dual; determinant expansion only for
  square spaces of basis dimension `<= 12` and matrix size `<= 4` (or dual
  cubics of dimension 6 in `Mat_3`); `I` computed only for support `<= 16`
  tensors; maxrank/minrank witnesses use at most 13 deterministic
  coefficient patterns (no exhaustive grid search); signed basis pairs only
  for basis dimension `<= 6`.  Bounded computations certify finite facts
  only.

---

## 2. Theorem OD4-1 — dual determinant factor pattern separates `m0` from `m1`

`m0`, `m1` are the function-lift tensors
`sum_{a,b in F_2^2} s(4a+b) |a,b,a+b,phi(4a+b)>` with the committed
`round18_algebraic_asymptotic` tuples.  On cut `01|23` both have
`dim W = 12`, `dim W^perp = 4`, `maxrank(W^perp) = 4`.  In the deterministic
dual basis computed in-lane (`C05`):

- `m0`: `Delta_{W^perp}(c_0,c_1,c_2,c_3) = - c_0^2 c_2^2`.  Certificate:
  `square_identity_ok = True`, root monomial `c_0 c_2`, factor-degree
  multiset over `C` `{1,1}`, multiplicities `(2,2)`, squarefree `False`,
  guaranteed power exponent 2.
- `m1`: `Delta_{W^perp} = -c_1^2 c_2^2 + c_0^2 c_3^2 =
  (c_0 c_3 - c_1 c_2)(c_0 c_3 + c_1 c_2)`.  Certificate:
  `product_identity_ok = True`; both quadratic factors have exact symmetric
  rank 4 (`q1_quadratic_rank = q2_quadratic_rank = 4`), hence are irreducible
  over `C` (a reducible homogeneous quadratic would be a product of two
  linear forms and have symmetric rank `<= 2`); the factors are distinct
  (`factors_distinct = True`); squarefree over `C` `True`, square over `C`
  `False`, factor degrees `{2,2}`.

Under a left-right equivalence `W^perp -> L W^perp R`, `Delta` changes by the
nonzero scalar `det(L) det(R)` and an invertible linear change of coordinates,
so "square over `C`" and "squarefree over `C`" are preserved.  Hence
`m0`/`m1` have different values and are **non-GL**.  Both are concise with
singleton flattening ranks 4, so by full-rank singleton rigidity (§7) any
single-copy restriction between them would be a GL equivalence; therefore
they are single-copy **restriction-incomparable in both directions**.

### 2.1 `m0`/`m1` dual minrank on cut `01|23` (`= 2`, basis proof)

The in-lane dual bases are

```
m0: B0=-E03+E21, B1=E00+E22, B2=E12+E30, B3=E01+E32
m1: B0=E01+E10, B1=E02+E13, B2=E21+E30, B3=E23+E31
```

For `m0`, a general element `M(a,b,c,d)` has rows
`[b,d,0,-a]`, `[0,0,c,0]`, `[0,a,b,0]`, `[c,0,d,0]` and
`det = -a^2 c^2`.
*Rank `<= 1` case analysis.*  If `c != 0`, rows 1 and 3 are nonzero with
disjoint pivot columns (col 2 and col 0), so rank `>= 2`.  If `c = 0` and
`d != 0`, rows 2 and 3 are nonzero and not proportional.  If `c = d = 0`,
then `M` has rows `[b,0,0,-a]`, `[0,a,b,0]`; if `a != 0` or `b != 0` these
two rows are not proportional (when `a,b` both nonzero the `col 0` entry of
row 2 is `0` while row 0 has `b != 0`; the remaining cases are immediate), so
rank `>= 2`.  Hence `minrank >= 2`; `B0` has rank 2, so `minrank = 2`.
For `m1`, a general element has rows `[0,a,b,0]`, `[a,0,0,b]`,
`[0,c,0,d]`, `[c,0,d,0]`; the same case split (starting with `a`, then `b`,
then `c,d`) shows no rank-1 element exists, and `B0` has rank 2, so
`minrank = 2`.  On cut `03|12` both dual spaces contain explicit rank-1
witnesses (`minrank = 1`); on cut `02|13` only a lower-bound witness is
recorded (`minrank` left open).

---

## 3. Theorem OD4-2 — epsilon contraction `I` separates `C4_triv` and `F2_2_triv`

`I` is defined in §1.  Exact covariance certificates (`C07`):
`I(P . T) = 4 I(T)` for the integer local map `diag(2,1,1,1)` on parties
0,2 and shear `I+E_{01}` on parties 1,3 (`chi = 4`) applied to `F2_2_triv`,
`OA_minus` and `K4`; and `I(T_alt) = -192 = (-1) * I(F2_2_triv)` matching
the `chi = -1` diagonal sign equivalence of `T_alt` with `F2_2_triv`.

Exact values (all rational):

| tensor | `I` |
|---|---|
| `C4_triv` | `0` |
| `F2_2_triv` | `192` |
| `F2_2_pauli` | `0` |
| `T_alt` | `-192` |
| `K4` | `288` |
| `OA_+` | `96` |
| `OA_-` | `48` |
| `m0`, `m1` | `0` |
| `<1>_4`, `<2>_4`, `<3>_4` | `0` |
| `<4>_4` | `24` |

**Consequences.**
1. `I(C4_triv) = 0 != 192 = I(F2_2_triv)`; since `I` is a nonzero-character
   relative invariant, `C4_triv` and `F2_2_triv` are **non-GL** and (concise,
   singleton ranks 4) single-copy restriction-incomparable in both
   directions.  Structural reason for `I(C4_triv) = 0`: the sum runs over
   ordered 4-tuples of support entries `(a_i, b_i, a_i+b_i, a_i+b_i)` with
   `{a_i}`, `{b_i}`, `{a_i+b_i}` each `{0,1,2,3}`; for cyclic `C4` no
   complete mapping exists (Hall–Paige parity), so the sum is empty.  For
   `F2_2` complete mappings exist and the signed sum is `192`.
2. `I` also separates `C4_triv` from `T_alt` (`0` vs `-192`), reproduces
   `OA_+` vs `OA_-` (`96` vs `48`, committed `R18OA3`), and is blind on
   `F2_2_pauli` vs `C4_triv` (`0` vs `0`) and on `m0` vs `m1` (`0` vs `0`).
3. **Format obstruction.**  On a `d = 5` tensor `T5 = sum_{i=0}^3 |iiii>`
   the naive 4-form contraction is `24`; applying the det-1 local maps
   sending `e_0 -> e_0+e_4` on parties 0,1 changes it to `0`, so the naive
   contraction is not GL invariant for `d > 4`.  This is exact evidence that
   `I` cannot be extended format-independently as a relative invariant.

---

## 4. Theorem OD4-3 — `C4_triv`/`F2_2_triv` single-cut dual no-go over `Q(i)`

Let `F` be the 4×4 Fourier matrix `F[k][a] = i^{ka}` and `H` the real
Hadamard matrix `H[k][a] = (-1)^{popcount(k&a)}`, both exact over `Q(i)`
(`H^T H = 4 I`, `F F^* = 4 I`, verified).  With `R` the column permutation
`(0)(1 3)(2)` and `P = H^{-1} F`, `Q = F^{-1} R H`, `C06` verifies exactly
over `Q(i)` that `P M_c(C4) Q` (`c = 0,1,2,3`) spans the same 4-dimensional
subspace as the slices `M_c(V4)` of `F2_2_triv`
(`rank_v4 = rank_images = rank_union = 4`, mutual span containment, both
`det P` and `det Q` nonzero).  Therefore `W(C4_triv)` and `W(F2_2_triv)` are
left-right equivalent, and so are their dual spaces; every left-right
invariant (`dim`, `maxrank`, `minrank`, determinant factor pattern) is
identical.  In particular the `C4`/`V4` dual determinants are both
non-squares with 72 monomials.  Any `C4/V4` separator must use multi-cut
data (e.g. `I`); single-cut dual slice-space methods cannot resolve the pair.

---

## 5. `T_sk` / `S_prime` and order-4 group dual factor patterns

- `T_sk`: all elements of `W` on each of the three slicings are
  skew-symmetric 3×3, so `det|_W = 0` and `maxrank(W) = 2` (explicit rank-2
  witness; upper bound from `det` identically zero).  `S_prime`:
  `det|_W` has exact terms `c_1 c_2^2 + c_1 c_2^2`-type pattern
  `x_a (x_b^2 + x_c^2)` (exact certificate: linear variable 1, square
  variables `{0,2}`), so over `Q` it is a linear factor times an irreducible
  quadratic (over `C` three linear factors); `maxrank(W) = 3` on all three
  slicings.
- Dual spaces: both dimension 6 in `Mat_3`, `maxrank(W^perp) = 3` (ambient
  upper + witness), `minrank(W^perp) = 1` (explicit rank-1 basis witness).
  The dual determinant cubics (`5` terms for `Sym_3`-like `T_sk^perp`, `6`
  terms for `S_prime^perp`) are each **irreducible over `C`** by exact
  certificates: a variable in which the cubic is linear (`x_0`), quadratic
  content `A` of symmetric rank 3 (`T_sk`) or 4 (`S_prime`) so irreducible,
  and an explicit rational point with `A = 0`, `B != 0` showing `A` does not
  divide `B`; Gauss then gives irreducibility.  Hence dual determinant factor
  patterns are both `{3}` and **blind** on `T_sk/S_prime`.
- Order-4 group records: slice determinants are `4` distinct linear factors
  over `C` for `C4_triv` and `F2_2_triv` (exact Frobenius character-product
  identity, sign `-1` for `C4` and `+1` for `F2_2`, verified over `Q(i)` /
  `Q`), `q^2` with `q` a rank-4 quadratic (irreducible over `C`) for
  `F2_2_pauli`, and `{1,1,1,1}` for `T_alt` (exact slice relation to
  `F2_2_triv`).  Dual determinants of all four are non-squares with 72
  monomials; dual spaces contain explicit rank-1 witnesses (`minrank = 1`).

---

## 6. Dual slice-space invariant table (selected rows)

Full machine-readable table in `data/results.json.checks.C04.result.table`.
Entries are `(`dim W, dim W^perp, maxrank W, maxrank W^perp, minrank W^perp,
dual det status`)`; all `maxrank` values are certified exact.

| tensor | cut/slicing | `dim W` | `dim W^perp` | `maxrank W` | `maxrank W^perp` | `minrank W^perp` | dual det |
|---|---|---|---|---|---|---|---|
| `OA_+`, `OA_-` | all three `2|2` | 16 | 0 | 4 | 0 | 0 | zero space |
| `m0` | `01|23` | 12 | 4 | 4 | 4 | 2 | deg 4 |
| `m0` | `02|13` | 12 | 4 | 4 | 3 | open (witness 2) | identically 0 |
| `m0` | `03|12` | 12 | 4 | 4 | 3 | 1 | identically 0 |
| `m1` | `01|23` | 12 | 4 | 4 | 4 | 2 | deg 4 |
| `m1` | `02|13` | 12 | 4 | 4 | 3 | open (witness 2) | identically 0 |
| `m1` | `03|12` | 12 | 4 | 4 | **2** | 1 | identically 0 |
| `C4_triv`, `F2_2_triv`, `F2_2_pauli`, `T_alt` | `01|23` | 4 | 12 | 4 | 4 | 1 | deg 4, non-square |
| same | `02|13`, `03|12` | 16 | 0 | 4 | 0 | 0 | zero space |
| `F2_3_triv`, `F2_3_k1`, `D4_triv`, `Q8_triv` | `01|23` | 8 | 56 | 8 | **8** | 1 | not expanded (deg 8) |
| same | `02|13`, `03|12` | 64 | 0 | 8 | 0 | 0 | zero space |
| `Z3_2_triv` | `01|23` | 9 | 72 | 9 | **9** | 1 | not expanded (deg 9) |
| `F2_4_triv/k1/k2` | `01|23` | 16 | 240 | 16 | **16** | 1 | not expanded (deg 16) |
| same | `02|13`, `03|12` | 256 | 0 | 16 | 0 | 0 | zero space |
| `T_sk` | any of 3 slicings | 3 | 6 | **2** | 3 | 1 | deg 3 irreducible |
| `S_prime` | any of 3 slicings | 3 | 6 | **3** | 3 | 1 | deg 3 irreducible |

All `dim W` values match the exact cut flattening ranks computed from the
Gram block decomposition (`dim_W_matches_cut_rank = True` everywhere).

---

## 7. Full-rank singleton rigidity and separation ledger

> **Lemma (full-rank singleton rigidity).**  If same-format `S, T` have
> singleton flattening ranks `d` and `S = (A_0 x ... x A_{k-1}) T`, then every
> `A_i` is invertible.  *Proof.*  The `i`-flattening `M_T` is `d x D` full
> row rank with right inverse `R`; `M_S = A_i M_T C` gives
> `d = rank(M_S) <= rank(A_i M_T) = rank(A_i) <= d`. ∎

Consequences (`C09`): any single-copy restriction between congruent concise
same-format tensors is GL equivalence; a GL-invariant difference therefore
certifies non-GL and single-copy restriction-incomparability in both
directions (no asymptotic/monotone inference).

| pair | invariant | values | non-GL & incomparable | provenance |
|---|---|---|---|---|
| `C4_triv` / `F2_2_triv` | `I` zero locus | `0` / `192` | yes | **new (this lane)** |
| `C4_triv` / `T_alt` | `I` zero locus | `0` / `-192` | yes | **new** |
| `F2_2_triv` / `F2_2_pauli` | slice-det pattern | `linear^4` / `q^2` | yes | independently reproduced |
| `C4_triv` / `F2_2_pauli` | slice-det pattern | `linear^4` / `q^2` | yes | independently reproduced |
| `T_alt` / `F2_2_pauli` | slice-det pattern | `linear^4` / `q^2` | yes | independently reproduced |
| `OA_+` / `OA_-` | `I` | `96` / `48` | yes | independently reproduced |
| `m0` / `m1` | dual-det factor pattern on `01|23` | square `{1,1}` mult `(2,2)` / squarefree `{2,2}` | yes | **new invariant & cut** (also reproduces dual maxrank `3` vs `2` on `03|12`) |
| `T_sk` / `S_prime` | `maxrank(W)` all slicings | `2` / `3` | yes | independently reproduced |

Unseparated by this lane's invariants (no equivalence claimed):
`D4_triv`/`Q8_triv`, `F2_3_triv`/`F2_3_k1`, `F2_4` pairs (all dual
dimensions/maxranks/minranks equal; high-degree dual determinants not
expanded).

---

## 8. Candidate axiom audit (exact witnesses)

| candidate | GL-inv | monotone | normalized | multiplicative | additive | verdict |
|---|---|---|---|---|---|---|
| `maxrank(W^perp)` | yes | **no** (`OA_+` `0 -> S_abs` `4`) | **no** (`<r>_4`: `4,4,4,4` vs `r`) | **no** (`W_row x W_col`: `1*1 -> 4`) | **no** (`1+1 -> 4`) | refuted on all four axioms |
| `dim W^perp` | yes | **no** (`0 -> 15`) | **no** (`16-r` vs `r`) | **no** (`2*2 -> 12`) | **no** (`2+2 -> 12`) | refuted |
| `minrank(W^perp)` | yes | **open** (no witness) | **no** (`1,1,1,1` vs `r`) | **no** (`T_aniso x T_aniso`: `2*2 -> 2`) | **no** (`1+1 -> 1`) | refuted (3 axioms) |
| epsilon contraction `I` | relative | not tested | **no** (`0,0,0,24` vs `r`) | not defined (format 4^4) | not defined (format 4^4) | not a spectral point; relative orbit invariant only |
| dual determinant factor pattern | yes | not numeric | not numeric | not numeric | not numeric | GL-orbit invariant for separation only |

Witness details (all exact, no grids):
- `maxrank(W^perp)` monotonicity: `OA_+` has `W = Mat_4`, `W^perp = 0`,
  value `0`; restriction `S_abs = (E_{00} x E_{00} x I x I) OA_+ = |0000>`
  has `W(S_abs) = span{E_{00}}`, `W(S_abs)^perp = {Y : Y_{00}=0}` (dim 15)
  containing a permutation matrix of rank 4; value `4 > 0`.
- `maxrank(W^perp)` multiplicativity: `W_row = span{E00,E01}` (`T = |000> +
  |011>`), `W_col = span{E00,E10}` (`T = |000> + |101>`), each dual value 1
  (row/column support bound plus rank-1 witness).  Tensor product has
  `W_prod = W_row (x) W_col`, `W_prod^perp` of dimension 12 containing the
  explicit rank-4 permutation-support witness (deterministic coefficient
  pattern `[1,0,-1,1,0,-1,...]`, rank 4, ambient upper 4), so `1*1 -> 4`.
- `maxrank(W^perp)` additivity: direct sum `W_row (+) W_col` has dual
  dimension 12 and an explicit rank-4 element (`1+1 -> 4`).
- `dim W^perp` witnesses use the same tensors plus `m0` and `<r>_4`.
- `minrank(W^perp)` multiplicativity: `T_aniso` has `W = span{diag(1,-1),
  [[0,1],[1,0]]}` and dual `span{E01+E10, E00+E11}` (i.e. span of `I` and
  the rotation `J`); every nonzero rational combination `aI + bJ` has
  determinant `a^2 + b^2 > 0`, so `minrank = 2` exactly.  The tensor square
  has `W (x) W` dual containing the explicit rank-2 element `I_2 (x) E_{00}`
  (verified membership and exact rank 2); a rank-1 matrix `u v^T` (with
  `u = u1 (x) u2`, `v = v1 (x) v2`) lies in `(W (x) W)^perp` only if
  `(u1^T M1 v1)(u2^T M2 v2) = 0` for all `M1, M2 in W`, i.e. iff
  `u1 v1^T in W^perp` or `u2 v2^T in W^perp`; both are impossible since
  `minrank(W^perp) = 2`.  Hence `minrank((W (x) W)^perp) = 2 != 2*2`.
- Normalization `<r>_4`: for `W = span{E_{ii} : i < r}`,
  `W^perp = {Y : Y_{ii} = 0 for i < r}`.  It contains `E_{01}` (rank 1), so
  `minrank = 1` for all `r`; it contains a full-rank permutation matrix for
  every `r`, so `maxrank = 4` for all `r`; `dim W^perp = 16 - r`.

---

## 9. Honest negatives, open ledger and residual risks

**Honest negatives.**
- No new universal spectral point; no new normalized additive multiplicative
  invariant; no monotone scalar invariant constructed.
- `D4_triv` vs `Q8_triv` and all order-8/16 matched pairs are unseparated by
  every invariant computed here; no equivalence is claimed.
- `T_sk`/`S_prime` dual invariants are blind; the only lane separation is the
  known `maxrank(W)` `2` vs `3` (plus slice det `0` vs nonzero).
- `C4_triv`/`F2_2_triv` single-cut dual invariants are provably blind
  (left-right equivalent over `Q(i)`).
- `minrank(W^perp)` monotonicity is not refuted here; only normalization,
  multiplicativity and additivity are.
- `T_alt` is GL-equivalent to `F2_2_triv`, so it is not an independent
  matched pair; only the `I` covariance check adds information.

**Open problems.**
1. Exact dual determinant factor pattern / left-right invariants for
   `d >= 8` (degree 8 in 56 variables, degree 16 in 240 variables) and
   separation of `D4_triv/Q8_triv`, `Z2Z4_nontriv/D4_nontriv`,
   `A4_nontriv/Z2Z6_nontriv`.
2. Exact `minrank(W^perp)` for `m0/m1` on cuts `02|13` and `03|12` (only
   witness bounds recorded there).
3. Restriction monotonicity status of `minrank(W^perp)` (no strict increase
   witness found).
4. Standard asymptotic restriction (`n+o(n)` copies) between any matched
   pair remains open in both directions.
5. Nondeg `Z3^2` cocycle over `Q(zeta_3)` excluded by the declared `Q/Q(i)`
   arithmetic contract.
6. Exact `Q~` of the matched 4-party tensors; any universal spectral-point
   separator; nothing here bears on `omega > 2`.
7. Automated algebraic certificate for the `m0/m1` dual minrank `= 2` case
   analysis (currently basis case analysis in notes plus explicit rank-2
   witness).

**Residual risks.**
- Finite exact certificates cover declared records only; no bounded
  computation is promoted to an asymptotic theorem.
- `maxrank`/`minrank` use deterministic finite coefficient probes plus
  structural upper bounds (ambient, common kernel, det identically zero);
  every exact value has an explicit upper certificate; no exhaustive grid
  search is used.
- Full multivariate factorisation over `C` is not implemented; factor-degree
  conclusions rely on exact square/quadratic-rank/cubic-linearity criteria.
- External theorems (CVZ spectral axioms, Frobenius group determinant,
  Derksen–Makam definitions) are cited from primary abstracts and committed
  text; only small consequences are recomputed.
- No priority/novelty over cited authors or committed sibling lanes is
  claimed; the absence of a literature hit for the `C4/V4` epsilon
  separation is not a proof of novelty.

---

## 10. Primary sources (exact versions, URLs, labels, response ids)

Machine-readable list in `data/results.json.checks.C01.result.sources`.

1. **CVZ18** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in
   the asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31–79; DOI `10.1090/jams/996`;
   <https://arxiv.org/abs/1709.07851>; fetch response `my116xebw5vgb0`.
   Used: restriction preorder and `n+o(n)` asymptotic restriction; universal
   spectral point axioms (monotone, normalised, additive, multiplicative);
   Example 1.4 gauge points; `Q~ = min xi`, `R~ = max xi`.
2. **YAMAGUCHI14** — N. Yamaguchi, *Factorization of group determinant in
   some group algebras*, `arXiv:1405.1900v1` (8 May 2014), 22 pp., math.RT;
   <https://arxiv.org/abs/1405.1900>; fetch response `my116xiegjbmro`.
   Used as cited context for Frobenius character-product factorisation of
   the group determinant (order-4 identity reproduced exactly in-lane over
   `Q(i)`/`Q`).
3. **DM18** — H. Derksen, V. Makam, *On non-commutative rank and tensor
   rank*, `arXiv:1606.06701v1` (21 Jun 2016); Linear and Multilinear Algebra
   66(6) (2018) 1069–1084; <https://arxiv.org/abs/1606.06701>; fetch
   response `my116xm6dcxmyf`.  Used: Definition 1.3 commutative rank
   `max{rank M : M in W}`; blow-up/non-commutative rank context.
4. **COMMITTED SIBLINGS (text only, never imported or edited):**
   `round18_operator_algebra3` (dual maxrank table, `I`/`R` values, open
   `C4/V4` pair), `round18_operator_matroids` (`T_sk/S_prime` matched pair,
   dual anti-monotone witnesses), `round18_geometry_monotones` (GF(4)
   correction, slice algebra, K4/T_alt definitions),
   `round18_algebraic_restriction` (slice determinant factor pattern,
   full-rank singleton rigidity, balanced-rigidity refutation),
   `round18_spectral_monotones2` (multiplicativity witnesses, `dim W` gauge),
   `round18_group_cocycle2` (extended group/cocycle records),
   `round18_algebraic_asymptotic` (`m0/m1` exact tuples).

---

## 11. Reproducibility

```bash
python3 -m experiments.round18_operator_dual4.run_all
python3 -m pytest -q tests/test_round18_operator_dual4.py
```

The runner is deterministic (re-running gives byte-identical
`data/results.json`), takes about 14 s, and writes canonical sorted
`data/results.json` (`sort_keys=True, indent=2`, trailing newline; exact
ints/strings/bools/lists/dicts only, Fractions rendered as exact strings, no
`Fraction(` text, no floats) plus `manifest.json` with the SHA-256 of
`data/results.json`, all owned files and the test file, `results_bytes`,
`check_count = 10`, `assertion_count = 27`, `claim_count = 12`,
`failures = []`.  Owned files: `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`, `manifest.json`,
`data/results.json`; tests: `tests/test_round18_operator_dual4.py`.
