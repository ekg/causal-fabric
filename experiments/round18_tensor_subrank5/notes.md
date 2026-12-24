# Round-18 Wave-14 lane `round18_tensor_subrank5` — exact subrank, rank, border and restriction values for non-MM and small matched-profile tensors

Owner: `round18-tensor-subrank5` · round 18 · goal `my0rmxio-n1hkoc` ·
claim prefix `R18TS5-` · directory `experiments/round18_tensor_subrank5/` ·
test file `tests/test_round18_tensor_subrank5.py` · base commit `645964e`.

Commands:

```bash
python3 -m experiments.round18_tensor_subrank5.run_all
python3 -m pytest -q tests/test_round18_tensor_subrank5.py
```

Owned paths only: `experiments/round18_tensor_subrank5/**` and
`tests/test_round18_tensor_subrank5.py`.  Committed sibling lanes and root
documents are read at most as committed text, never imported, executed or
edited.

All central arithmetic is exact: Python integers and `fractions.Fraction` over
`Q`; `Q(i) = {a + b i}` pairs of Fractions are used only for the D4/Q8
Wedderburn maps and the exact `U_3` rank-4 decomposition.  There is **no
floating point, no randomness, no wall clock, no third-party numerical library
and no sibling-lane import** in `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`.  Bounded finite
computations carry declared caps (`data/results.json.caps`) and certify finite
facts only; no finite computation is promoted to an unbounded or asymptotic
theorem.  No `omega > 2`, priority, novelty, physics/quantum or
completed-theory claim is made.

**Startup primary-literature verification.**  `web_search` response ids
`my11mj0we2wa9y` (rank/border rank/asymptotics of the 3x3 determinant) and
`my11mq90h3uyx4` (AME(4,4)/OA tensor rank and subrank); `fetch_content`
response ids `my11mt6j69ff39` (Krishna–Makam arXiv:1801.00496v1 abstract) and
`my11mt0pjansup` (Ilten–Teitler arXiv:1503.00822v2 abstract).  Exact versions
and theorem-level statements are in Section 10.  Committed sibling values are
cited as text and labelled `cited`.

Status labels: **proved**, **independently reproduced**, **cited**, **negative**,
**open**, **refuted**.

---

## 0. Short verdict

1. **Both matched-profile non-group 4-party pairs get exact single-copy
   subrank `Q = 3`.**  `OA_plus/OA_minus` have profile
   `[4,16,16,4,16,4,4]` all cuts flat and `m0/m1` have profile
   `[4,12,12,4,12,4,4]` (all three `2|2` cuts non-flat).  Explicit true
   monomial boxes of size 3 certify `Q >= 3`; `Q < 4` follows because a
   `<4>_4` restriction between concise local-dim-4 tensors would be a GL
   equivalence, contradicted by the `2|2` cut rank 16 (OA) or 12 (m0/m1).
   `Q(m0)=Q(m1)=3` is new in this lane.
2. **New exact rank/border values for `Alt3/T_sk`, `Y3`, `U3`, `D4/Q8`.**
   - `T_sk = Alt3` exactly; `R = Rbar = 5` (Koszul `K_1` rank 9 / divisor 2
     gives `Rbar >= 5`; an exact rational 5-term decomposition gives `<= 5`).
   - `Y3 = <3>_3`: `Q = Q~ = R = Rbar = R~ = 3` exactly.
   - `U3`: `Q_Q(U3) = 2` via a new rational monomial box (explicit subsets
     `{0,1},{0,2},{1,2}`); a 4-term exact `Q(i)` decomposition gives
     `R_C = Rbar_C = 4` (Koszul lower 4); rational rank stays in `[4,6]`.
   - `D4/Q8` group tensors `T_G = sum_{abcd=e}|a,b,c,d>`: exact Wedderburn
     maps send `T_G` to exactly 20 support entries (four character entries
     `512`, sixteen matrix-block entries `64`, zero mixed block), so
     `R(T_G) <= 20`; mask-5 flattening rank 20 gives `Rbar(T_G) >= 20`; hence
     `R = Rbar = 20` exactly for both groups (stronger than the previously
     recorded `R~ = 20`).
   - `S_prime`: `Q = 2` (rank-one-free slice space); `Rbar, R in [4,6]`
     (Koszul `K_1` rank 8 gives `>=4`, support gives `<=6`); exact value open.
3. **New finite tensor-square border-rank lower bounds.**  Exhaustive exact
   Koszul ranks for `p=0..8` on the Kronecker squares give border rank `>= 14`
   for `Alt3^{tensor 2}`, `S_prime^{tensor 2}` and `U3^{tensor 2}` (max ratios
   `95/7`, `467/35`, `467/35`).  These are **finite square** border bounds and
   explicitly do **not** lower-bound `R~`; asymptotic intervals are unchanged.
4. **Negative subrank result for D4/Q8.**  A `<6>_4` restriction is certified
   through the Wedderburn maps with diagonal coefficients
   `[512,512,512,512,64,64]`; exhaustive search of all `8^4 = 4096` complement
   tuples finds **no** size-7 monomial box in `T_G` for `D4` or `Q8`; a size-8
   box is impossible.  Hence `Q(D4)=Q(Q8) in {6,7}` (exact value open).
5. **Recomputed OA separation and PT diagnostics.**  Exact
   `I(OA_plus)=96`, `I(OA_minus)=48`; flattening determinants `+1`, `-1`;
   absolute GL invariants `R = 1/84934656` vs `-1/5308416`; PT ranks both 16.
   Exact partial-transpose ranks of `m0/m1` are `14/12` (non-LU).
6. **Exact restriction/separation ledger and honest open intervals.**  Full-rank
   singleton rigidity (proved in Section 1) turns differing GL invariants into
   single-copy restriction-incomparability.  Asymptotic intervals are kept
   explicit and labelled derived/cited; no `omega > 2`, no unconditional
   spectral separator, and no promotion of finite searches to asymptotics.

---

## 1. Definitions, fields, hypotheses, caps and rigidity lemma

Machine-readable in `data/results.json.definitions`, `.caps` and
`.sources`.

- **Tensors.**  `OA_± = sum_{i,j in GF(4)} (±1)|i,j,i+j,i*omega+j>` with
  `omega^2=omega+1` (phase `-1` only at `(0,0)` for `OA_-`); `m0,m1` are the
  committed function-lift tensors with integer tuples `PHI_M0/SIGNS_M0` and
  `PHI_M1/SIGNS_M1` replicated as text; `T_sk = sum_a e_a (x) A_a`
  (`A_1=E_{23}-E_{32}, A_2=E_{31}-E_{13}, A_3=E_{12}-E_{21}`);
  `S_prime = sum_a e_a (x) N_a` (`N_1=E_{00}+E_{11}, N_2=E_{01}+E_{22},
  N_3=E_{12}+E_{20}` in 0-based matrix units); `Alt3 = sum_{sigma in S_3}
  sgn(sigma) e_{sigma(0)} (x) e_{sigma(1)} (x) e_{sigma(2)}`;
  `Y3 = <3>_3 = sum_{j=0}^2 |j,j,j>`; `U3 = sum_{j=1}^2 (|0,j,j>+|j,0,j>+
  |j,j,0>)`; `T_G = sum_{abcd=e}|a,b,c,d>` for `G=D_4,Q_8` (order 8, support
  512); `K4 = T_2(C_4)` (graph tensor, dims 4, support 16).
- **Cut profiles.**  Canonical masks contain party 0: `[1,3,5]` for arity 3
  and `[1,3,5,7,9,11,13]` for arity 4 (bit `i` = party `i`).  `flat` on a cut
  means the reduced Gram on the smaller side has `G^2 = (tr G / rank) G`.
- **Subrank.**  `Q(T) = max{r : <r>_k <= T}` with `S <= T` iff
  `S = (A_0 (x) ... (x) A_{k-1}) T`.  `Q_M` is the monomial (coordinate
  selection) version: subsets `S_i` of local labels such that the support in
  the product box is exactly `r` terms forming a matching (each chosen label
  used once on every leg) with nonzero coefficients.  This is the **true box**
  condition; a mere transversal of size `r` is not enough when the product box
  contains additional support terms.
- **Ranks.**  `R` = tensor rank; `Rbar` = border rank; `R~` = asymptotic rank;
  `Q~` = asymptotic subrank.  Universal spectral points are normalised,
  restriction-monotone, additive and multiplicative (CVZ 2018; WZ25);
  `Q~ = min_xi xi`, `R~ = max_xi xi`.
- **Full-rank singleton rigidity (proved).**  If `S,T` are concise same-format
  tensors (every singleton flattening rank equals the local dimension `d_i`)
  and `S = (x_i A_i) T`, then every `A_i` is invertible.  *Proof.*  Fix `i`
  and view the `i`-flattening as a `d_i x D` matrix `M_T` of full row rank with
  right inverse `R`; then `M_S = A_i M_T C` gives
  `d_i = rank(M_S) <= rank(A_i M_T) = rank(A_i) <= d_i`.  ∎  Consequently any
  single-copy restriction between concise same-format tensors is a local-GL
  equivalence, so any differing GL invariant (including any cut rank)
  certifies restriction-incomparability in both directions.
- **Fields.**  `Q` everywhere; `Q(i)` only for `D4/Q8` Wedderburn matrices and
  the exact `U3` rank-4 certificate.  Asymptotic statements over `C` via cited
  theorems.
- **Caps** (`core.CAPS`): max support 512; max local dim 8; 7 canonical masks;
  Gram side cap 16; Koszul dim 9 (square tables `p=0..8`); tensor power 2;
  small true-box exhaustive search only for local dimension `<=4`; D4/Q8
  size-7 box complement search exactly 4096 tuples.

---

## 2. Exact profiles and matched pairs (`C02`, `C07`)

| tensor | dims | support | canonical ranks `[1,3,5,...]` | flat flags (canonical) |
|---|---|---|---|---|
| `OA_plus`, `OA_minus` | 4^4 | 16 | `[4,16,16,4,16,4,4]` | all true |
| `m0`, `m1` | 4^4 | 16 | `[4,12,12,4,12,4,4]` | `[T,F,F,T,F,T,T]` (masks 3,5,9 non-flat) |
| `T_sk`, `S_prime`, `Y3`, `U3`, `Alt3` | 3^3 | 6 (Y3: 3) | `[3,3,3]` | all true |
| `D4`, `Q8` (`T_G`) | 8^4 | 512 | `[8,8,20,8,8,8,8]` | not computed for pair cuts (side 64 > cap 16) |
| `K4` | 4^4 | 16 | `[4,4,16,4,4,4,4]` | all true |

All listed tensors are concise (singleton flattening ranks equal local
dimensions).  Matched-profile pairs: `OA_plus/OA_minus`, `m0/m1`,
`T_sk/S_prime`, `Y3/U3`, `Alt3/Y3`, `D4/Q8`.  The `m0/m1` non-flat `2|2` cuts
are recorded in committed sibling text with Gram eigenvalue distribution
`2^4,1^8`; this lane verifies the non-flatness flags exactly.

---

## 3. Exact single-copy subrank values (`C03`, `C04`)

True monomial boxes found by exhaustive subset search (local dimension `<=4`):

| tensor | `Q_M` | witness subsets (per party) | inside support terms | `Q` exact |
|---|---|---|---|---|
| `OA_plus/OA_minus` | 3 | `{0,1,2},{0,1,2},{1,2,3},{0,1,3}` | `(0,1,1,1),(1,2,3,0),(2,0,2,3)` | `3` |
| `m0` | 3 | `{0,1,3},{0,1,3},{1,2,3},{1,2,3}` | `(0,1,1,1),(1,3,2,3),(3,0,3,2)` | `3` (new) |
| `m1` | 3 | `{0,2,3},{0,1,3},{0,1,2},{1,2,3}` | `(0,0,0,2),(2,3,1,1),(3,1,2,3)` | `3` (new) |
| `T_sk` | 2 | `{0,1},{0,2},{1,2}` | `(0,2,1),(1,0,2)` | `2` |
| `Alt3` | 2 | `{0,1},{0,2},{1,2}` | `(0,2,1),(1,0,2)` | `2` |
| `S_prime` | 2 | `{0,1},{0,2},{0,2}` | `(0,0,0),(1,2,2)` | `2` |
| `U3` | 2 | `{0,1},{0,2},{1,2}` | `(1,0,1),(0,2,2)` | `2` (rational box; clarifies prior `Q_Q in {1,2}` text) |
| `Y3` | 3 | `{0,1,2}^3` | all diagonal | `3` |

Upper bounds:

- **OA±, m0, m1:** if `<4>_4 <= T` with local dims 4 and singleton ranks 4,
  full-rank singleton rigidity makes every local map invertible, so `T` would
  be GL-equivalent to `<4>_4` and all cuts would have rank 4; but OA has `2|2`
  rank 16 and m0/m1 rank 12.  Hence `Q <= 3`.
- **T_sk/Alt3:** the party-0 slice space is exactly the skew-symmetric 3x3
  matrices; every nonzero element has rank 2 (determinant zero identically, a
  nonzero skew 3x3 matrix cannot have rank 1).  If `<3>_3 <= T`, invertible
  row/column maps would carry the diagonal slice space (containing `I_3` of
  rank 3) to a skew space containing no rank-3 element, impossible.  Hence
  `Q <= 2`.
- **S_prime:** general slice `M(x,y,z) = [[x,y,0],[0,x,z],[z,0,y]]`.  The `2x2`
  minor on rows `{0,1}`, cols `{0,1}` is `x^2`, forcing `x=0`; the minor on
  rows `{0,2}`, cols `{1,2}` then gives `y^2`, forcing `y=0`; the minor on
  rows `{0,2}`, cols `{2,0}` (with `x=y=0`) gives `z^2`, forcing `z=0`.  So the
  slice space is rank-one-free over `C`; the `<3>_3` diagonal slice space is
  spanned by rank-one matrices, so `<3>_3 <= S_prime` is impossible.  Hence
  `Q <= 2`.
- **U3:** general slice `M(x,y,z) = [[0,y,z],[y,x,0],[z,0,x]]`; minors give
  `y^2=0`, `z^2=0`, leaving `diag(0,x,x)` of rank 2 for `x != 0`, so the slice
  space is rank-one-free over `C`; same argument gives `Q <= 2`.  The explicit
  rational box gives `Q >= 2`, hence `Q_Q(U3) = 2`.
- **Y3:** unit tensor, `Q = 3`.

---

## 4. Rank, border rank, Koszul flattenings and explicit decompositions (`C04`, `C05`)

### 4.1 Exact decompositions verified in-lane

- **`T_sk = Alt3` coefficient-wise** (3-party index equality, `C04`).
- **Alt3 5-term rational decomposition** (`alt3_five_term_check`): using
  `e_i`, terms
  `(e_1+e_2, e_0, e_1, +1)`,
  `(e_0+e_2, e_1, e_0, -1)`,
  `(e_1, e_0+e_2, e_1+e_2, -1)`,
  `(e_1-e_0, e_2, e_0+e_1+e_2, +1)`,
  `(e_0, e_1+e_2, e_0+e_2, +1)`;
  the exact sum equals Alt3 (all 27 entries checked; support 6).  Provenance:
  Krishna–Makam / Derksen form (Ilten–Teitler rank 5; Krishna–Makam border
  rank 5 in char `!= 2`).
- **U3 4-term `Q(i)` decomposition** (`u3_four_term_check`):
  `U3 = (1/8) sum_{L in {L1,L2,L3,L4}} L (x) L (x) L` with
  `L1=(1,2,0)`, `L2=(1,-2,0)`, `L3=(-1,0,2i)`, `L4=(-1,0,-2i)`; entry-wise
  equality over `Q(i)` verified for all 27 basis triples.  Over `Q` the
  certificate is not rational, so rational rank is left in `[4,6]`.

### 4.2 Single-copy Koszul flattening table (exact ranks over `Q`)

`K_p: Lambda^p A (x) B^* -> Lambda^{p+1} A (x) C` (`A,B,C` the three parties),
rank bound `Rbar(T) >= rank(K_p)/binom(dim A - 1, p)`.

| tensor | `p=0` | `p=1` (rank/divisor) | `p=2` | consequence |
|---|---|---|---|---|
| `Alt3`, `T_sk` | 3/1 | **9/2** | 3/1 | `Rbar >= 5`; rank 5 upper => `R = Rbar = 5` |
| `S_prime` | 3/1 | **8/2** | 3/1 | `Rbar >= 4`; support `<=6` => `R, Rbar in [4,6]` |
| `U3` | 3/1 | **8/2** | 3/1 | `Rbar_C >= 4`; `Q(i)` 4-term => `R_C = Rbar_C = 4` |
| `Y3` | 3/1 | 6/2 | 3/1 | `Rbar >= 3`; 3-term upper => `R = Rbar = 3` |

### 4.3 Kronecker-square Koszul table (`n=2`, dims `(9,9,9)`, exact sparse ranks)

For each of `Alt3`, `S_prime`, `U3`, ranks for `p=0..8`:

| `p` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| `Alt3^2` rank | 9 | 80 | 315 | 720 | **950** | 720 | 315 | 80 | 9 |
| `Alt3^2` divisor | 1 | 8 | 28 | 56 | **70** | 56 | 28 | 8 | 1 |
| `S_prime^2` / `U3^2` rank | 9 | 80 | 315 | 720 | **934** | 720 | 315 | 80 | 9 |

Maximum ratios: `950/70 = 95/7` (`Alt3^2`, ceil 14) and `934/70 = 467/35`
(`S_prime^2`, `U3^2`, ceil 14).  Therefore `Rbar >= 14` for all three squares.
**Warning:** finite tensor-power border rank is not a lower bound for the
asymptotic-rank infimum `R~ = lim R(T^{tensor n})^{1/n}`; no asymptotic
inference is made.

---

## 5. D4/Q8: exact rank 20, Q interval `{6,7}`, no size-7 box (`C07`, `C03`)

For `G in {D_4, Q_8}` (order 8) let `T_G = sum_{abcd=e}|a,b,c,d>` (support
512).  Exact group axioms hold (`8^3` triples, 0 violations).  With explicit
character rows and the 2-dimensional irreducible representation over `Q`
(`D_4`) or `Q(i)` (`Q_8`), the 8x8 Wedderburn matrix `Phi` has exact rank 8,
satisfies the homomorphism/irreducibility checks (`irrep_span_rank = 4`) and
sends

```
(Phi^{x4}) T_G = 512 <4>_4  (+)  64 K_4   (block direct sum on C^4 + C^4 = C^8)
```

exactly: transformed support is 20 entries (4 character entries `512`, 16
matrix-block entries `64` in the `T_2(C_4)` pattern, zero mixed block).
Consequences:

- **Exact ordinary/border rank 20.**  `Phi` is invertible local, so tensor rank
  is preserved and `R(T_G) <= support((Phi^{x4})T_G) = 20`.  Flattening rank on
  mask 5 (`{0,2}|{1,3}`) is 20, so `Rbar(T_G) >= 20`; hence `R = Rbar = 20`
  exactly for both `D4` and `Q8`.
- **Subrank interval.**  The six-term restriction maps (four character rows +
  two `K_4` box rows per party) send `T_G` to a diagonal 6-tensor with nonzero
  coefficients `[512,512,512,512,64,64]`, so `<6>_4 <= T_G` and `Q >= 6`.
  Exhaustive search over all `8^4 = 4096` choices of one excluded label per
  party finds **no** size-7 true monomial box (the inside-count distribution
  shows no `7` term matching; all 4096 tuples tested).  A size-8 box selects
  all labels and contains all 512 support terms, not a matching.  Full-rank
  singleton rigidity at local dim 8 excludes `<8>_4` directly (`T_G` would be
  GL-equivalent to `<8>_4`, contradicting mask-5 rank 20), so `Q <= 7` and
  `Q(D4)=Q(Q8) in {6,7}`.  Exact value open.
- **Derived/cited endpoints.**  Because every universal spectral point is
  additive under direct sums and `phi(<4>_4)=4`, `phi(T_G)=4+phi(K_4)`.
  `R~(K_4)=16` exactly (support 16 and maximal cut rank 16), hence
  `R~(D4)=R~(Q8)=20`; `Q~(K_4)=4` is the CVZ min-cut theorem for `T_2(C_4)`
  (cited), giving `Q~(D4)=Q~(Q8)=8` (cited).

---

## 6. OA± invariants, m0/m1 partial transpose and separation (`C06`, `C09`)

- **OA±.**  Relative epsilon contraction
  `I(T) = sum T_a T_b T_c T_d prod_k eps[a_k,b_k,c_k,d_k]` over the four
  support factors: `I(OA_plus)=96`, `I(OA_minus)=48`; `(0,1)|(2,3)` flattening
  determinant `det = +1` (`OA_plus`) and `-1` (`OA_minus`).  The absolute
  invariant `R(T) = det / I(T)^4` takes exact values
  `1/84934656` and `-1/5308416` (ratio `-16`).  `R` is a `GL^4` invariant, so
  OA± are non-GL; with singleton ranks 4 = local dimension they are
  single-copy restriction-incomparable.  Their partial-transpose ranks on
  `rho_{01}^{T_1}` are both 16 (blind).
- **m0/m1.**  Partial-transpose ranks are exactly `14` (`m0`) and `12` (`m1`),
  proving non-LU.  Their exact single-copy subranks are both 3, so `Q` does not
  separate them.  Non-GL and single-copy incomparability for `m0/m1` rely on
  the committed sibling `round18_operator_algebra3` Theorem OA3-3 dual
  slice-space maxrank `3` vs `2` on cut `03|12` (cited text, not recomputed
  here); this lane claims only its own PT/subrank/profile certificates.

---

## 7. Asymptotic interval ledger (`C08`)

Derived bounds use `Q <= Q~ <= min cut rank` and
`max cut rank <= R~ <= R <= support` (gauge points; CVZ Example 1.4,
Proposition 1.6).  Every entry is labelled derived or cited:

| tensor | `Q` | `R` | `Rbar` | `Q~` | `R~` |
|---|---|---|---|---|---|
| `OA_plus`, `OA_minus` | 3 | 16 | 16 | `[3,4]` | `[16,16]` |
| `m0`, `m1` | 3 | `[12,16]` | `[12,16]` | `[3,4]` | `[12,16]` |
| `T_sk`, `Alt3` | 2 | 5 | 5 | derived `[2,3]`; `3` cited GZ25 text | `[3,5]` |
| `S_prime` | 2 | `[4,6]` | `[4,6]` | `[2,3]` | `[3,6]` |
| `Y3` | 3 | 3 | 3 | `[3,3]` | `[3,3]` |
| `U3` | 2 | 4 (`C`) | 4 (`C`) | derived `[2,3]`; `3` cited GZ25 text | `[3, 3931/1000)` cited Alman–Li |
| `D4`, `Q8` | `{6,7}` | 20 | 20 | `8` cited VC17 min-cut via `phi(T_G)=4+phi(K_4)` | `20` derived (`R~(K4)=16`) |
| `K4` | 2 | 16 | 16 | `4` cited VC17 | `16` exact (support/max-cut) |

`Q~(T_sk/Alt3)=3`, `Q~(U3)=3`, `Q~(K4)=4` and the upper `3931/1000` for
`R~(U3)` are carried as `cited` from committed sibling text / primary sources
and are **not** re-proved in this lane.  The derived bracket `[2,3]` is what
the lane itself certifies for `Q~(T_sk)`, `Q~(Alt3)`, `Q~(U3)` (no
unconditional spectral separator from these intervals).  No `omega > 2` or
unconditional distinct asymptotic restriction class is claimed.  The finite
square Koszul border bounds of Section 4.3 are **not** used to lower-bound
`R~`.

---

## 8. Restriction/separation ledger (`C09`)

All declared tensors are concise, so full-rank singleton rigidity applies; any
restriction between concise same-format tensors is a GL equivalence.  Hence
pairs with different profiles forbid single-copy restrictions in both
directions automatically.

| matched pair | separator (own unless marked cited) | single-copy conclusion | asymptotic status |
|---|---|---|---|
| `OA_plus/OA_minus` | absolute GL invariant `I`/`R` (`96/48`, ratio `-16`); PT blind (16,16) | non-LU, non-GL, restriction-incomparable | `Q~` intervals equal `[3,4]`, `R~=16`; no separator, open |
| `m0/m1` | PT ranks 14 vs 12 (non-LU); cited dual maxrank 3 vs 2 (non-GL) | non-LU; non-GL cited; `Q=3` both | `Q~` `[3,4]`/`[3,4]`, `R~` `[12,16]` both; open |
| `T_sk/S_prime` | slice-space maxrank 2 vs 3 (witness `-(N1+N2+N3)`, det `-2`); `Q=2` both | non-GL, restriction-incomparable | `Q~` `[2,3]` both; `R~` `[3,5]` vs `[3,6]`; open |
| `Y3/U3` | `Q` 3 vs 2; `R` 3 vs 4; `Rbar` 3 vs 4 | restriction-incomparable | `Q~=3` both; `R~(U3)` in `[3,3931/1000)`; separator iff `R~(U3)>3`, open |
| `Alt3/Y3` | `Q` 2 vs 3; `R` 5 vs 3; `Rbar` 5 vs 3 | restriction-incomparable | `Q~=3` cited both; `R~(Alt3)` in `[3,5]`; separator iff `R~(Alt3)>3`, open |
| `D4/Q8` | none found: profile/rank/border/`Q` intervals equal; cited LU equivalence | not separated | exact equal `Delta=[8,20]`; no distinct class claimed |

---

## 9. Honest negatives, open problems and residual risks (`C10`)

**Negative / bounded results.**
- No size-7 (nor size-8) monomial box in `T_{D4}` or `T_{Q8}`; `Q(D4/Q8)`
  remains the two-valued set `{6,7}`.
- `S_prime` rank and border rank are not determined (window `[4,6]`).
- `m0/m1` exact rank and border rank are not determined (window `[12,16]`).
- Rational rank of `U3` remains in `[4,6]` (the rank-4 decomposition is
  `Q(i)`-valued).
- Tensor-square border-rank lower bounds (`>=14`) do not imply any asymptotic
  rank lower bound.
- `Q~(OA±)` and `Q~(m0/m1)` remain in `[3,4]`; `R~(U3)>3` and
  `R~(Alt3)>3` remain open; no `omega > 2` claim.

**Open problems.**  Exact `Q(D4)=Q(Q8)`; exact `R(S_prime)`, `R(m0)`, `R(m1)`
and their border ranks; exact `rank_Q(U3)`; exact `Q~(OA±)`, `Q~(m0/m1)`;
`R~(U3)>3`, `R~(Alt3)>3`; all-`n` GL status of `OA±/m0m1` beyond `n=1`;
existence of any universal spectral point separating a declared matched pair.

**Residual risks.**  Cited literature values (`Q~(K4)=4` VC17, `Q~(Alt3)=3`
GZ25 as carried text, `R~(U3)<3931/1000` Alman–Li) are not re-proved here;
non-GL separation of `m0/m1` uses committed sibling text for the dual
`maxrank(W^perp)` certificate while this lane only certifies PT non-LU; all
bounded computations certify finite facts only; no priority/novelty, physics,
quantum or completed-theory claim is made; absence of a separator is not a
no-go over all universal spectral points.

---

## 10. Primary sources (exact versions, URLs, theorem-level statements)

Full machine-readable list in `data/results.json.sources`.

1. **Ilten–Teitler (IT15).**  N. Ilten, Z. Teitler, *Product Ranks of the
   3x3 Determinant and Permanent*, arXiv:1503.00822v2 (17 Mar 2015),
   Canad. Math. Bull. 59 (2016) no. 2, 311–319, DOI
   `10.4153/CMB-2015-076-1`, <https://arxiv.org/abs/1503.00822>; fetched
   response `my11mt0pjansup`.  Used: product rank and tensor rank of the 3x3
   determinant are 5 (5-term decomposition re-verified exactly here).
2. **Krishna–Makam (KM18).**  S. Krishna, V. Makam, *On the tensor rank of
   3x3 permanent and determinant*, arXiv:1801.00496v1 (1 Jan 2018),
   <https://arxiv.org/abs/1801.00496>; fetched response
   `my11mt6j69ff39`.  Used: tensor rank and border rank of the 3x3 determinant
   are 5 when characteristic is not 2 (rank stays 5 in characteristic 2).
3. **CVZ18.**  M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018), J. Amer.
   Math. Soc. 36(1) (2023) 31–79, DOI `10.1090/jams/996`,
   <https://arxiv.org/abs/1709.07851>.  Used via committed sibling text and
   standard definitions: restriction/asymptotic restriction, spectral points,
   `Q~=min xi`, `R~=max xi`, gauge points, and the graph-tensor min-cut value
   `Q~(T_2(C_4))=4` (cited).
4. **GZ25 (carried cited text).**  `Q~(Alt3)=3` is carried from committed
   sibling `round18_mm_decouple` text citing arXiv:2307.06115v2 Lemma 2.5
   (unrefereed v2); not independently re-proved here.
5. **Alman–Li (cited via sibling text).**  `R~(cw_2)<3931/1000` upper bound
   carried from committed `round17_cw` sibling text; not re-fetched here.
6. **Committed sibling lanes (text only, never imported/edited):**
   `round18_operator_algebra3` (OA `I/R`, m0/m1 dual `maxrank(W^perp)`),
   `round18_algebraic_asymptotic` (`PHI_M0/SIGNS_M0/PHI_M1/SIGNS_M1`),
   `round18_algebraic_asymptotic_sep` (profiles/PT values),
   `round18_mm_decouple` (Alt3/U3 values, five-term decomposition shape),
   `round17_k4_subrank` (`D4/Q8` Wedderburn identity, `<6>_4` certificate,
   `R17REG-07` LU-equivalence citation), `round17_cw` (`U3` conventions,
   `Q~`/`R~` intervals), `round17_oa_subrank` (OA box context).

No priority or novelty over these sources or sibling lanes is claimed; the
lane's new exact contributions are the `Q(m0)=Q(m1)=3` values, the `Q_Q(U3)=2`
rational box, the exact `R=Rbar=20` for `D4/Q8`, the exhaustive no-size-7-box
negative for `D4/Q8`, the tensor-square Koszul border lower bounds `>=14`, and
the consolidated exact restriction/interval ledger with derived/cited labels.

---

## 11. Reproducibility

```bash
python3 -m experiments.round18_tensor_subrank5.run_all
python3 -m pytest -q tests/test_round18_tensor_subrank5.py
```

`run_all` executes 10 deterministic checks (`C01`–`C10`), 15 assertions and
writes canonical sorted `data/results.json` (exact ints/strings/bools/lists/
dicts/None only, no floats, no `Fraction(` text) plus `manifest.json` with
SHA-256 of every owned source file, `claims.tsv`, the test file and
`results.json`, plus `results_bytes`, `check_count`, `assertion_count`,
`claim_count` and `failures`.  Total runtime is about 2.5 s (well below 120 s).
Owned files: `__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_tensor_subrank5.py`.
