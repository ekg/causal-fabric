# Round-18 lane `round18_group_restriction` — GL^4 alternating contractions, absolute determinant invariants, rank-pencil invariant and all-`n` equal-copy separation of matched group/cocycle tensors

Owner: `round18-group-restriction` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18GR-` · directory `experiments/round18_group_restriction/` ·
test file `tests/test_round18_group_restriction.py` · base commit `e64e0f4`.

Commands:

```bash
python3 -m experiments.round18_group_restriction.run_all
python3 -m pytest -q tests/test_round18_group_restriction.py
```

All central arithmetic is exact: Python `int`, `fractions.Fraction`, cyclotomic
fields `Q(zeta_n)` for `n in {1,3,4,6,8,12}` represented as polynomials modulo
`Phi_n`, and exact determinant evaluations modulo the prime
`p = 1000000009` (1 mod 24) with the explicit coefficient bound
`|coeff| <= d! < p/2` for every excluded determinant for `d <= 12`.  There is
**no floating point, no randomness, no wall clock, no third-party numerical
library and no sibling-lane import** in `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`.  Committed sibling lanes
and root documents are read at most as committed text for context; they are
never imported or edited.  Bounded finite computations with the declared caps
certify finite facts only; no finite computation is promoted to an unbounded or
asymptotic theorem.

**Startup primary-literature verification (executed before any lane file was
finalised).**  `web_search` response ids: `my122timh1ntt1` (CVZ
`arXiv:1709.07851`; Yamaguchi `arXiv:1405.1900`; Waldron `arXiv:1806.06067`) and
`my122yq6fc8sxe` (Hall–Paige complete mapping theorem; four-qubit invariants;
relative invariants of four-party tensors).  `fetch_content` response ids:
`my1235z1d5knql` (CVZ abstract + v3 HTML; Yamaguchi abstract + v1 HTML) and
`my1238k8uq8nzj` (Waldron abstract + v1 HTML; Bray–Cai–Cameron–Spiga–Zhang
`arXiv:1811.12671v2` PDF).  Exact versions, URLs, theorem labels and declared
ASCII snippet SHA-256 hashes are in `data/results.json`
`checks.C11_sources_and_provenance.primary_sources` and §12.

Status labels: **proved** (exact argument and/or exact certificate in this
lane), **independently reproduced** (recomputed exact certificate matching a
committed sibling value or a cited external theorem), **conditional** (explicit
external premiss), **open**, **refuted**.

---

## 0. Short answer

1. **A 19-record exact catalogue (orders 4, 6, 8, 9, 12, 16).**  We reconstruct
   and verify over all `d^3` triples (0 violations): `C4_triv`, `F2_2_triv`,
   `F2_2_pauli`; `C6_triv`, `S3_triv`; `Z2Z4_triv`, `Z2Z4_nontriv`, `D4_triv`,
   `D4_nontriv`, `Q8_triv`; `Z3_2_triv`, `Z3_2_nondeg`; `A4_triv`,
   `A4_nontriv`, `Z2Z6_triv`, `Z2Z6_nontriv`; `Z4Z4_triv`, `Z4Z4_wm1`,
   `Z4Z4_wi`.  Each `T_{G,alpha} = sum_{a,b} alpha(a,b)|a,b,ab,(ab)^{-1}>` has
   support `d^2`, is concise with singleton flattening ranks `d`, and has
   canonical cut ranks `[d,d,d^2,d,d^2,d,d]`.  The complete balanced flat
   profiles are cited from committed sibling `R18ALSEP`/`R18GC2` text (not
   recomputed here).
2. **Exact degree-`d` alternating contraction `I_d` (Theorem GR-1, `C03`).**
   `I_d(T)` is the contraction of `d` copies of `T` with the alternating
   `d`-form `eps_d` on each of the four parties; under local GL maps `A_p` it
   scales by `chi = prod_p det(A_p)`.  For `T_{G,alpha}` in the inverse-output
   convention, `I_d = d! * sgn(g -> g^{-1}) * [prod_g lambda_g] D_T(lambda)`,
   where `D_T(lambda) = det(M_lambda)` with `M_lambda[a,b] = lambda_{ab}
   alpha(a,b)`.  The top coefficient is computed exactly by inclusion–exclusion
   over `2^d` 0/1 specialisations combined with exact evaluation at all
   primitive `field_n`-th roots modulo `p = 1000000009` and the bound
   `|coeff| <= d! < p/2` (`d <= 12`).  Exact values include
   `I_4(C4_triv) = 0`, `I_4(F2_2_triv) = 192` (reproducing committed sibling
   `R18OD4`), `I_8(D4_triv) = 5160960`,
   `I_8(Q8_triv) = -15482880`, `I_8(Z2Z4_nontriv) = -5160960`,
   `I_8(D4_nontriv) = 0`, `I_12(A4_nontriv) = I_12(Z2Z6_nontriv) = 0`.
3. **Exact absolute GL^4 invariant `R_d` (Theorem GR-2, `C04`).**
   `R_d(T) = det(X_{02|13}) / I_d(T)^d` is an absolute GL^4 invariant whenever
   `I_d != 0` and the full-rank `02|13` flattening `X` is invertible (all
   declared group tensors have `X` monomial with `det X != 0`).  Exact values:
   `R_8(D4_triv) / R_8(Q8_triv) = 6561 = 3^8`, so `D4_triv` and `Q8_triv` are
   non-GL and single-copy restriction-incomparable in both directions; the
   zero locus separates `Z2Z4_nontriv` (`I_8 != 0`) from `D4_nontriv`
   (`I_8 = 0`); `R` is blind on `Z2Z4_triv` vs `Z2Z4_nontriv` (same value) and
   undefined on records with `I_d = 0`.
4. **New rank-1 line-pencil GL^4 invariant `LP` (Theorem GR-3, `C05`).**  For a
   tensor whose support subspace `S = (ker Phi_T)^perp` has exactly `d` rank-1
   lines `[w_i]` and invertible slice matrices `M_i = Phi_T(w_i)`, the multiset
   over unordered pairs `{i,j}` of the projective similarity class of
   `M_i^{-1} M_j` (equivalently the projective pencil `span{M_i,M_j}`) is a
   GL^4 invariant.  For `T_{G,alpha}` the permutation part of `M_g^{-1}M_h` is
   right multiplication `b -> b h^{-1} g`; all cycles have length `ord(h^{-1}g)`.
   Cycle products are defined only up to the common scaling `p_i -> c^L p_i`, so
   the exact invariant recorded is the cycle-length histogram together with
   pairwise product ratios (all ratios are `1` in this catalogue).  **Exact
   cycle-length histograms separate all three pairs previously left
   unseparated by committed sibling invariants:**
   - `D4_triv` `[[2,20],[4,8]]` vs `Q8_triv` `[[2,4],[4,24]]`;
   - `Z2Z4_nontriv` `[[2,12],[4,16]]` vs `D4_nontriv` `[[2,20],[4,8]]`;
   - `A4_nontriv` `[[2,18],[3,48]]` vs `Z2Z6_nontriv` `[[2,18],[3,12],[6,36]]`
     (here `I_12` vanishes on both, so `LP` is the only in-lane separator).
   `LP` also separates `C4_triv` (`[[2,2],[4,4]]`) from `F2_2_triv`
   (`[[2,6]]`).
5. **All-`n` equal-copy separation (Theorem GR-4, `C08`).**  Because
   `T_{G,alpha}^{tensor n} = T_{G^n, alpha^{tensor n}}` and tensor powers stay
   concise with singleton ranks `d^n`, full-rank singleton rigidity implies
   that any equal-copy restriction `S^{tensor n} <= T^{tensor n}` is a GL
   equivalence at format `d^n`.  For a prime `p`, the number of unordered line
   pairs whose pencil permutation has cycle length `p` in `G^n` is exactly
   `d^n (|G[p]|^n - 1) / 2`, where `|G[p]| = #{g : g^p = e}`.  The exact `n=1`
   histograms match this formula, and the torsion sizes differ for all four
   target pairs:
   - `D4` vs `Q8`, `p=2`: `|G[2]| = 6` vs `2`;
   - `Z2Z4_nontriv` vs `D4_nontriv`, `p=2`: `4` vs `6`;
   - `A4_nontriv` vs `Z2Z6_nontriv`, `p=3`: `9` vs `3`;
   - `C4_triv` vs `F2_2_triv`, `p=2`: `2` vs `4`.
   Hence no equal-copy restriction exists in either direction for any `n >= 1`
   for these four pairs.  Standard asymptotic restriction with `n+o(n)` copies
   remains **open in both directions**.
6. **Scope correction of the committed R17REG-07 citation (`C09`).**  Committed
   sibling text cites `round17_regular` `R17REG-07` for an explicit `D4 -> Q8`
   local unitary.  That theorem concerns the four-leg tensor
   `T_G = sum_{a,b,c} |a,b,c,(abc)^{-1}>` with support `d^3` (`512` entries at
   `d=8`), not the lane tensor `T_{G,alpha}` with support `d^2` (`64` entries at
   `d=8`).  The citation does not apply to `T_{G,alpha}`; in-lane exact
   invariants separate `D4_triv` from `Q8_triv`.  No sibling file is edited.
7. **Honest negatives.**  `I_12` vanishes on both `A4_nontriv` and
   `Z2Z6_nontriv`, so `I_12` and `R_12` are blind on that pair (`LP` separates
   it).  `I_16`/`R_16` are not computed for order-16 records (determinant
   inclusion–exclusion cap `d <= 12`).  Five same-order pairs are blind to the
   in-lane invariants (`Z2Z4_triv`/`Z2Z4_nontriv`, `A4_triv`/`A4_nontriv`, and
   the three `Z4Z4` pairs); they are separated by committed sibling determinant
   factor patterns or PT ranks (cited, not recomputed here).  No universal
   spectral point, no `omega > 2` claim, no priority/novelty claim, and no
   standard asymptotic restriction separation is claimed.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and
`parameters.caps` (`sections.CAPS`).

- Parties `{0,1,2,3}`; four-party tensor
  `T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a>_0 |b>_1 |ab>_2 |(ab)^{-1}>_3`
  (inverse-output convention; support `d^2`).
- `alpha: G x G -> mu_n` normalised 2-cocycle:
  `alpha(e,b) = alpha(a,e) = 1` and
  `alpha(a,b) alpha(ab,c) = alpha(b,c) alpha(a,bc)`, stored by exact exponents
  of `zeta_n` in `Q(zeta_n)`; unit modulus is automatic.  Nontrivial nonabelian
  classes: `D4_nontriv` from the `2D` spin representation of the double cover
  (`R -> diag(zeta_8,zeta_8^{-1})`, `S -> [[0,1],[1,0]]`, values `+-1`);
  `A4_nontriv` from `2T = SL(2,3)` unit quaternions modulo `+-1` with a
  deterministic isomorphism `2T/{+-1} -> A_4` (values `+-1`).
- **Concise**: singleton flattening ranks equal the local dimension `d`.
  **Connected**: canonical cut ranks all `> 1`.  **Balanced / matched complete
  flat profile** `[d,d,d^2,d,d^2,d,d]`: cited from committed sibling
  `R18ALSEP`/`R18GC2` text; in-lane we certify support, concise ranks and
  canonical cut ranks `[d,d,d^2,d,d^2,d,d]`.
- **Restriction / GL equivalence / asymptotic restriction**: standard CVZ
  definitions; asymptotic restriction uses `n+o(n)` copies and different
  formats, so the fixed-format invariants below do not constrain it.
- **Alternating contraction**: `I_d(T) = sum_{x_1,...,x_d in support^d}
  prod_{p=0}^3 eps_d(x_{1,p},...,x_{d,p}) prod_{k=1}^d T_{x_k}` over `C`;
  under local maps `A_p`, `I_d -> (prod_p det A_p) I_d`.
- **Absolute invariant**: `R_d(T) = det(X_{02|13})/I_d(T)^d` where `X_{02|13}`
  is the `d^2 x d^2` flattening for cut `{0,2}|{1,3}`.  `det(X_{02|13})` scales
  by `(prod_p det A_p)^d` and `I_d^d` by `(prod_p det A_p)^d`, so `R_d` is
  absolute.  For `T_{G,alpha}`, `X_{02|13}` is monomial with permutation
  `(a,c) -> (a^{-1}c, c^{-1})` and entry `alpha(a,a^{-1}c)`, hence
  `det(X_{02|13}) = sgn * prod_{a,b} alpha(a,b)` (exact; nonzero).
- **LP invariant**: let `phi_T: (V_2 tensor V_3)^* -> V_0 tensor V_1` be the
  contraction map and `S = (ker phi_T)^perp` its support subspace.  If `S` has
  exactly `d` rank-1 lines `L_i = [w_i]` and the induced slice matrices
  `M_i = Phi_T(w_i) in V_0 tensor V_1` are invertible, define for each
  unordered pair `{i,j}` the projective similarity class of `M_i^{-1} M_j`
  (depending only on the pair of lines; equivalently the projective pencil
  `span{M_i,M_j}` through the rank function `t -> rank(M_i + t M_j)`), and
  take the multiset over unordered pairs.  For `T_{G,alpha}` the lines are
  `[|g> tensor |g^{-1}>]`, `M_g` has support `(a,b)` with `ab=g`, entry
  `alpha(a,b)`, and all are invertible monomial matrices.
- **Fields**: `Q`, `Q(i)`, `Q(zeta_3)`, `Q(zeta_6)`, `Q(zeta_8)`,
  `Q(zeta_12)`; asymptotic statements over `C` via cited theorems.
- **Caps** (`parameters.caps`): 19 records; orders `<=16`; support `<=256`;
  determinant inclusion–exclusion only for `d <= 12` (`2^12 = 4096` subsets);
  exact modular prime `1000000009` with coefficient bound `|coeff| <= d!`;
  LP over at most `C(16,2)=120` pairs; direct `I_4` product-term check over
  `<= 65536` quadruples; no random sampling, no numerical optimisation, no
  exhaustive scan beyond these caps.

---

## 2. Exact catalogue, cocycles, support and canonical ranks (`C01`, `C02`)

All 19 records verify group associativity/inverses and the normalised cocycle
identity over all `d^3` triples with **0 violations**.  Nontrivial cocycles:
`F2_2_pauli` (`a0 b1`), `Z2Z4_nontriv`, `Z2Z4` (`a1 b0`), `D4_nontriv`
(nonabelian Schur class from the double cover), `Z3_2_nondeg`
(`zeta_3^{a1 b0}`), `A4_nontriv` (nonabelian Schur class from `2T`),
`Z2Z6_nontriv` (`(-1)^{a1 b0}`), `Z4Z4_wm1` (`(-1)^{a1 b0}`), `Z4Z4_wi`
(`i^{a1 b0}`, nondegenerate `M_4` block).

Exact in-lane support/rank data (`C02`): every record has support `d^2`
distinct unit-modulus keys, every party value appears exactly `d` times with
pairwise disjoint complement supports (certifying singleton flattening rank
`d` and concision), the `01|23` slices `M_g` partition `G x G` (rank `d`), and
the `02|13` and `03|12` flattenings are bijections on `G x G` (rank `d^2`).
Thus canonical ranks are `[d,d,d^2,d,d^2,d,d]` and `connected=True` for every
record.  `det(X_{02|13})` is `+-1` for all declared records (exact table in
`C02`; e.g. `-1` for `C6_triv`, `S3_triv`, `+1` otherwise).

---

## 3. Theorem GR-1 — exact alternating contraction (`C03`)

> **Theorem GR-1.**  Let `T = T_{G,alpha}` in the inverse-output convention and
> `D_T(lambda) = det(M_lambda)` with `M_lambda[a,b] = lambda_{ab} alpha(a,b)`.
> Then
> ```
> I_d(T) = d! * sgn(g -> g^{-1}) * [prod_{g in G} lambda_g] D_T(lambda) .
> ```
> Moreover `I_d((A_0 tensor ... tensor A_3) T) = (prod_p det A_p) I_d(T)` for all
> invertible `A_p`.

*Proof of the coefficient identity.*  In `I_d`, each party's `d` indices run
over a permutation of the `d` basis elements; the four party signs multiply to
the sign of the assignment of the unmoved copies.  Grouping ordered `d`-tuples
of support entries by the unordered transversal set contributes a factor `d!`
(all orderings have the same sign because the four party permutation signs are
inverted together, `(-1)^4 = +1`).  Ordering the copies by party 0 (rows)
turns the remaining conditions into a column permutation `b = sigma(a)` with
`g = a sigma(a)` a permutation of `G`; the party-1 sign is `sgn(sigma)`, party
2 and party 3 signs multiply to `sgn(g)^2 = +1`, while the party-3 inverse
convention contributes the fixed `sgn(g -> g^{-1})`.  The sum of
`sgn(sigma) prod alpha(a,sigma(a))` over `sigma` with `a sigma(a)` a
permutation is exactly the coefficient of `prod_g lambda_g` in
`D_T(lambda) = sum_sigma sgn(sigma) prod_a lambda_{a sigma(a)} alpha(a,sigma(a))`.
∎

*Proof of GL character.*  `I_d` is a contraction of four `d`-forms; on each
party `p`, `eps_d(A_p x_1,...,A_p x_d) = det(A_p) eps_d(x_1,...,x_d)`, so the
product over the four parties is `prod_p det(A_p)`. ∎

*Exact computation.*  The coefficient of `prod_g lambda_g` in the homogeneous
degree-`d` polynomial `D_T` in `d` variables is extracted by inclusion–exclusion
over 0/1 specialisations `lambda = 1_S` (`S subseteq G`), because a monomial of
degree `d` in `d` variables has full support iff every exponent is `1`.
`D_T(1_S)` is evaluated exactly at every primitive `field_n`-th root modulo
`p = 1000000009` (`p = 1 mod 24`, so `Phi_n` splits completely), interpolated
back to the basis `1,zeta_n,...,zeta_n^{deg-1}`, and reconstructed as a signed
integer coefficient.  Every determinant term is a unit-modulus product; there
are at most `d!` terms, so every basis coefficient has absolute value at most
`d!`, and `2 * 12! = 958003200 < 1000000009` certifies exact signed
reconstruction for all `d <= 12`.

Exact values (top coefficient and `I_d`; `cap` = excluded by `d <= 12` cap):

| record | d | support | top coeff | `I_d` | inv sign | `R_d` status | `R_d` | LP cycle hist | LP distinct |
|---|---|---|---|---|---|---|---|---|---|
| `C4_triv` | 4 | 16 | `0` | `0` | -1 | `I_d_zero` | - | `[[2,2],[4,4]]` | 2 |
| `F2_2_triv` | 4 | 16 | `8` | `192` | 1 | ok | `1/1358954496` | `[[2,6]]` | 1 |
| `F2_2_pauli` | 4 | 16 | `0` | `0` | 1 | `I_d_zero` | - | `[[2,6]]` | 1 |
| `C6_triv` | 6 | 36 | `0` | `0` | 1 | `I_d_zero` | - | `[[2,3],[3,6],[6,6]]` | 3 |
| `S3_triv` | 6 | 36 | `0` | `0` | -1 | `I_d_zero` | - | `[[2,9],[3,6]]` | 2 |
| `Z2Z4_triv` | 8 | 64 | `-128` | `-5160960` | 1 | ok | `1/503319718089964162193605934522209618376628633600000000` | `[[2,12],[4,16]]` | 2 |
| `Z2Z4_nontriv` | 8 | 64 | `-128` | `-5160960` | 1 | ok | `1/503319718089964162193605934522209618376628633600000000` | `[[2,12],[4,16]]` | 2 |
| `D4_triv` | 8 | 64 | `-128` | `5160960` | -1 | ok | `1/503319718089964162193605934522209618376628633600000000` | `[[2,20],[4,8]]` | 2 |
| `D4_nontriv` | 8 | 64 | `0` | `0` | -1 | `I_d_zero` | - | `[[2,20],[4,8]]` | 2 |
| `Q8_triv` | 8 | 64 | `384` | `-15482880` | -1 | ok | `1/3302280670388254868152248536400217306169060465049600000000` | `[[2,4],[4,24]]` | 2 |
| `Z3_2_triv` | 9 | 81 | `2025` | `734832000` | 1 | ok | `1/62473026217421278437486328317298533476830834990252032000000000000000000000000000` | `[[3,36]]` | 1 |
| `Z3_2_nondeg` | 9 | 81 | `-648` | `-235146240` | 1 | ok | `-1/2198074199949107006206064726588751153985532805181480601497972506624000000000` | `[[3,36]]` | 1 |
| `A4_triv` | 12 | 144 | `0` | `0` | 1 | `I_d_zero` | - | `[[2,18],[3,48]]` | 2 |
| `A4_nontriv` | 12 | 144 | `0` | `0` | 1 | `I_d_zero` | - | `[[2,18],[3,48]]` | 2 |
| `Z2Z6_triv` | 12 | 144 | `41472` | `19865154355200` | 1 | ok | `1/3776620335034284716278296669001960675551957308726601197971255261549793367014308991530790494983307906514838780917775329097068540797648896000000000000000000000000` | `[[2,18],[3,12],[6,36]]` | 3 |
| `Z2Z6_nontriv` | 12 | 144 | `0` | `0` | 1 | `I_d_zero` | - | `[[2,18],[3,12],[6,36]]` | 3 |
| `Z4Z4_triv` | 16 | 256 | cap | cap | 1 | `cap_d_gt_12` | - | `[[2,24],[4,96]]` | 2 |
| `Z4Z4_wm1` | 16 | 256 | cap | cap | 1 | `cap_d_gt_12` | - | `[[2,24],[4,96]]` | 2 |
| `Z4Z4_wi` | 16 | 256 | cap | cap | 1 | `cap_d_gt_12` | - | `[[2,24],[4,96]]` | 2 |

The `d=4` records are cross-checked by direct contraction over `16` basis
product terms: `I_4(C4_triv)=0`, `I_4(F2_2_triv)=192`, `I_4(F2_2_pauli)=0`,
matching the inclusion–exclusion output and committed `R18OD4`.  Vanishing on
`C4_triv` (cyclic Sylow 2), `C6_triv` and `S3_triv` is explained structurally
by the Hall–Paige theorem (no complete mapping); vanishing on `F2_2_pauli`,
`D4_nontriv`, `A4_triv`, `A4_nontriv`, `Z2Z6_nontriv` is signed/cocycle
cancellation despite complete mappings existing (so Hall–Paige is context only,
not a criterion for the signed weighted sum).

---

## 4. Theorem GR-2 — absolute invariant `R_d` and separations (`C04`, `C06`)

`R_d(T) = det(X_{02|13})/I_d(T)^d` is absolute GL^4 invariant whenever
`I_d(T) != 0` and `X_{02|13}` is invertible.  Exact consequences:

- `D4_triv` vs `Q8_triv`: `I_8 = 5160960` vs `-15482880`,
  `det X = 1` both, so
  `R_8(D4_triv)/R_8(Q8_triv) = (15482880/5160960)^8 = 3^8 = 6561`.
  Hence non-GL and, by full-rank singleton rigidity (§7), single-copy
  restriction-incomparable in both directions.
- `Z2Z4_nontriv` (`I_8 = -5160960`) vs `D4_nontriv` (`I_8 = 0`): the zero
  locus of `I_8` separates them (non-GL and single-copy incomparable).
- `C4_triv` (`I_4 = 0`) vs `F2_2_triv` (`I_4 = 192`): zero locus separates them
  (reproducing and extending committed `R18OD4`).
- `Z2Z4_triv` vs `Z2Z4_nontriv`: both `I_8 = -5160960`, `det X = 1`, so
  `R_8` is **equal** (blind); they are separated by committed sibling
  determinant pattern `[1^8]` vs `[2,2]` / PT rank `8` vs `32`.
- `A4_nontriv` vs `Z2Z6_nontriv`: both `I_12 = 0`, so `I_12`/`R_12` are blind;
  separated by `LP` below.

Covariance certificate (`C09`): on `F2_2_triv`, applying the integer local maps
`A_0 = diag(2,1,1,1)` (`det 2`), `A_1 = I + E_{01}` (`det 1`), `A_2=A_3=I`
gives `I_4: 192 -> 384 = 2 * 192`, directly computed `det(X_{02|13}): 1 -> 16 =
2^4`, and `R_4` invariant at `1/1358954496 = 1/192^4`; both exact checks pass
(direct product-term contraction and exact 16x16 flattening determinant).  The general covariance proof is the character computation above.

---

## 5. Theorem GR-3 — rank-1 line-pencil invariant `LP` (`C05`, `C06`)

> **Theorem GR-3.**  Let `T in V_0 tensor V_1 tensor V_2 tensor V_3` have support
> subspace `S = (ker phi_T)^perp` of dimension `d`, exactly `d` rank-1 lines
> `L_i = [w_i]` in `S`, and invertible slice matrices `M_i = Phi_T(w_i)`.  Then
> the multiset over unordered pairs `{i,j}` of the projective similarity class
> of `M_i^{-1}M_j` (equivalently the projective pencil `span{M_i,M_j}`) is
> invariant under `GL(V_0) x GL(V_1) x GL(V_2) x GL(V_3)`.

*Proof.*  Under `(A_0 tensor A_1 tensor A_2 tensor A_3)`, `S` maps to
`(A_2 tensor A_3) S`; a tensor product of invertible maps carries rank-1 lines
bijectively to rank-1 lines.  If `L_i` maps to `L_i'` with representative
`w_i' = (A_2 tensor A_3) w_i`, then
`Phi_{T'}(w_i') = (A_0 tensor A_1) Phi_T(w_i)`, so
`M_i' = (A_0 tensor A_1) M_i` up to the arbitrary line scaling of `w_i'`.
Consequently
`(M_i')^{-1} M_j' = c_{ij} (A_1^{-T} M_i^{-1} M_j A_1^T)` (projectively a
similarity), independent of `A_0`, and the scalar `c_{ij}` rescales the class;
hence the projective similarity class of every pair is preserved. ∎

For `T_{G,alpha}`, `S = span{|g> tensor |g^{-1}>}` and a linear combination
`sum lambda_g |g> tensor |g^{-1}>` has rank equal to the number of nonzero
`lambda_g`, so the rank-1 lines are precisely the `d` lines `[|g> tensor
|g^{-1}>]`; the slice matrix at line `g` is `M_g[a,b] = alpha(a,b)` if `ab=g`
else `0`, an invertible monomial matrix.  A direct computation gives:
`M_g e_b = alpha(g b^{-1}, b) e_{g b^{-1}}`, hence
`(M_g^{-1} M_h) e_b = alpha(h b^{-1}, b) / alpha(h b^{-1}, b h^{-1} g)
e_{b h^{-1} g}`.  The permutation part is right multiplication `b -> b k` with
`k = h^{-1} g`, so every cycle has length `L = ord(k)` and there are `d/L`
cycles.  Cycle products `p_i` are defined up to common `c^L` from independent
line scalings; the exact recorded invariant is `(L, c,` multiset of all
pairwise ratios `p_i p_j^{-1}` in `mu_24)`, which is invariant under
`K -> K^{-1}` because all ordered pairs `(i,j)` are included.  In every
declared record all pairwise ratios are `1`; separation is by the cycle-length
multiplicity histogram.

Exact LP data for the four target pairs:

| pair | order | cycle-length histogram | LP weighted ratios | LP separates |
|---|---|---|---|---|
| `C4_triv` / `F2_2_triv` | 4 | `[[2,2],[4,4]]` / `[[2,6]]` | all `1` / all `1` | yes (hist) |
| `D4_triv` / `Q8_triv` | 8 | `[[2,20],[4,8]]` / `[[2,4],[4,24]]` | all `1` / all `1` | yes (hist) |
| `Z2Z4_nontriv` / `D4_nontriv` | 8 | `[[2,12],[4,16]]` / `[[2,20],[4,8]]` | all `1` / all `1` | yes (hist) |
| `A4_nontriv` / `Z2Z6_nontriv` | 12 | `[[2,18],[3,48]]` / `[[2,18],[3,12],[6,36]]` | all `1` / all `1` | yes (hist) |

`A4_nontriv` and `Z2Z6_nontriv` have identical `I_12 = 0` and different LP
cycle-length histograms (`48` length-3 pairs vs `12`), so LP is the sole
in-lane separator for that previously open pair.

---

## 6. Separation ledger and full-rank singleton rigidity (`C07`)

> **Full-rank singleton rigidity (re-proved in-lane).**  If same-format
> `S,T` have singleton flattening ranks `d` and `S = (A_0 tensor ... tensor
> A_3) T`, then every `A_p` is invertible.  *Proof:* fix `p`, view the
> `p`-flattening as a full-row-rank `d x D` matrix `M_T` with right inverse
> `R`; `M_S = A_p M_T C` gives `d = rank(M_S) <= rank(A_p M_T) = rank(A_p)
> <= d`. ∎

Hence every single-copy restriction between two concise same-format records is
GL equivalence; a GL^4 invariant difference certifies non-GL and single-copy
restriction-incomparability in both directions.  The rigid argument does **not**
use the refuted balanced 1-uniform rigidity lemma (`R18AR-04`).

Among the 24 same-order pairs of the 19-record catalogue, **19 are separated by
in-lane invariants** (`I_d` zero locus, `R_d`, `LP`).  The five blind pairs and
their committed-sibling separators (cited text only, not recomputed here) are:

| blind pair | order | committed sibling separation (cited) |
|---|---|---|
| `Z2Z4_triv` / `Z2Z4_nontriv` | 8 | determinant pattern `[1^8]` vs `[2,2]`; PT `8` vs `32` (`R18GC2`/`R18AR`) |
| `A4_triv` / `A4_nontriv` | 12 | determinant pattern `[1,1,1,3]` vs `[2,2,2]`; PT `84` vs `48` (`R18GC2`) |
| `Z4Z4_triv` / `Z4Z4_wm1` | 16 | determinant pattern `[1^16]` vs `[2^4]`; PT `16` vs `64` (`R18GC2`) |
| `Z4Z4_triv` / `Z4Z4_wi` | 16 | determinant pattern `[1^16]` vs `[4]`; PT `16` vs `256` (`R18GC2`) |
| `Z4Z4_wm1` / `Z4Z4_wi` | 16 | determinant pattern `[2^4]` vs `[4]`; PT `64` vs `256` (`R18GC2`) |

All three pairs previously unseparated in the committed `R18GC2` catalogue
(`D4_triv/Q8_triv`, `Z2Z4_nontriv/D4_nontriv`, `A4_nontriv/Z2Z6_nontriv`) are
resolved by in-lane invariants; `C4_triv/F2_2_triv` is also separated
(reproducing `R18OD4` by a different invariant route and by LP).

---

## 7. Theorem GR-4 — all-`n` equal-copy separation (`C08`)

`T_{G,alpha}^{tensor n} = T_{G^n, alpha^{tensor n}}` (product group and product
cocycle); exact support-key closure for `n=2` is certified for `C4_triv` and
`F2_2_triv` (`16 -> 256` distinct keys, expected `d^4 = 256`).  Every tensor
power remains concise with singleton ranks `d^n`, so by full-rank singleton
rigidity any equal-copy restriction `S^{tensor n} <= T^{tensor n}` is a GL
equivalence at format `d^n`.

For any finite group `H` of order `D` and any normalised cocycle, the LP
permutation part of line pair `{g,h}` has cycle length `ord(h^{-1}g)`.  For a
prime `p`, the number of unordered pairs `{g,h}` with cycle length `p` is
`D * (#elements of order p)/2 = D * (|H[p]|^n - 1)/2` at `H = G^n`,
`D = d^n`, where `|H[p]| = |G[p]|^n`.  Thus:
`count_p(n) = d^n (|G[p]|^n - 1)/2`.

At `n=1` the formula exactly matches the computed LP histograms (§5).  The
torsion sizes differ for all four target pairs:
`D4` vs `Q8` (`p=2`: `6` vs `2`), `Z2Z4_nontriv` vs `D4_nontriv` (`p=2`:
`4` vs `6`), `A4_nontriv` vs `Z2Z6_nontriv` (`p=3`: `9` vs `3`),
`C4_triv` vs `F2_2_triv` (`p=2`: `2` vs `4`).  The counts `count_p(n)` differ
strictly for every `n >= 1`, so `LP` separates the `n`-th tensor powers for
**all** `n`, and no equal-copy restriction exists in either direction.

**Not claimed:** standard asymptotic restriction `S^{tensor n} <=
T^{tensor (n+o(n))}` has different formats and rectangular local maps; fixed
format `GL` invariants are not monotone under rectangular maps.  All four pairs
remain open in both directions for standard asymptotic restriction.

---

## 8. Scope correction: R17REG-07 is a different tensor (`C09`)

Committed sibling text (`round17_regular` `R17REG-07`, via later citations)
states an explicit local-unitary equivalence `D4 -> Q8` over `Q(sqrt(2),i)` for
the tensor
`T_G = sum_{a,b,c,d in G, abcd=e} |a,b,c,d> = sum_{a,b,c} |a,b,c,(abc)^{-1}>`
(support `d^3`: `64` entries at `d=4`, `512` at `d=8`; their proof uses the
four-linear form `coeff_e(x_1 x_2 x_3 x_4)`).  The lane tensor is
`T_{G,alpha} = sum_{a,b} alpha(a,b) |a,b,ab,(ab)^{-1}>` (support `d^2`: `16`
at `d=4`, `64` at `d=8`).  They are different tensors, and the cited LU
equivalence does not transfer.  In-lane exact invariants (`I_8`, `R_8`, `LP`)
separate `D4_triv` from `Q8_triv`.  This lane edits no sibling file; the
correction is recorded as a provenance/scope finding.

---

## 9. Spectral points, class-K blindness and no-gos (`C10`)

The target pairs are matched at the level of complete labelled flat profiles
`[d,d,d^2,d,d^2,d,d]` (committed sibling text).  Exact uniform log-rank tokens
for each matched order `d` are:
- seven bipartitions: `(9/7) log_2 d` (rank product `d^9`),
- three `2|2` cuts: `(5/3) log_2 d` (rank product `d^5`),
- four singletons: `log_2 d` (rank product `d`).
Gauge points evaluate to `d`, `R~ = d^2` exactly (support equals crossing
flattening rank at all powers), standard CVZ quantum functionals are
rank-determined and equal, and `Q~` is only bracketed in `[1,d]`.  No
constructive class-K spectral point separates any matched pair.

**No-go / non-promotion.**  `I_d`, `R_d` and `LP` are fixed-format GL-orbit
invariants, not universal spectral points: `I_d` depends on the format
dimension `d` and scales by the relative character `prod det(A_p)`; `R_d` is
defined only when `I_d != 0` and `X_{02|13}` is invertible; `LP` is a multiset
defined on the locus of tensors with exactly `d` rank-1 support lines and
invertible line slices.  None is asserted restriction-monotone for singular or
rectangular local maps, additive, multiplicative or normalized.  No exotic
universal spectral point value is constructed; no standard asymptotic
restriction separation is obtained.

---

## 10. Honest negatives, open ledger and residual risks

**Honest negatives.**
1. `I_12 = 0` on both `A4_nontriv` and `Z2Z6_nontriv`; `R_12` is undefined;
   only `LP` (cycle-length histogram) separates this pair in-lane.
2. `I_16`/`R_16` are not computed for order-16 records (cap `d <= 12`); those
   three pairs are separated by committed sibling determinant/PT text.
3. Five same-order pairs are blind to `I_d`, `R_d` and `LP`; they are not
   claimed equivalent and are separated by committed sibling determinant/PT.
4. `I_8` and `R_8` are equal on `Z2Z4_triv` and `Z2Z4_nontriv` (both
   `I_8 = -5160960`, `det X = 1`), so `R_8` does not separate that pair.
5. LP pairwise cycle-product ratios are all `1` in the declared catalogue; the
   weighted part is recorded but contributes no separation beyond the
   cycle-length histogram.
6. `R17REG-07` does not apply to `T_{G,alpha}` (support `d^2` vs `d^3`); the
   earlier sibling LU-equivalence citation for `D4/Q8` is withdrawn for this
   tensor family, but no sibling file is edited.
7. No standard asymptotic restriction separation, no `omega > 2` proof, no
   universal spectral point, no priority/novelty claim.

**Open problems.**
1. Standard asymptotic restriction (`n+o(n)` copies) between any matched pair:
   open in both directions; class-K values, `R~ = d^2`, rank products and
   `Q~ in [1,d]` agree.
2. Existence of a universal spectral point separating a matched pair (none
   constructed; ALP26 abstract existence is not evaluated).
3. Exact `Q~` of the four-party `T_{G,alpha}` tensors.
4. Exact `I_16`/`R_16` values and possible higher-degree `GL^4` invariants for
   order-16 and mixed-block pairs.
5. Whether `LP` (or an extension) can be made monotone under singular
   restrictions, or a no-go proved for the LP candidate.
6. Extension of `I_d`/`R_d` to rectangular local maps / different-format
   restriction.

**Residual risks.**
- Finite exact computations certify the 19 declared records only; the modular
  determinant reconstruction relies on the declared coefficient bound `d!`
  (satisfied for `d <= 12` and `p = 1000000009`).
- The symbolic identity `I_d = d! sgn(inv) [prod lambda] D_T` and GL covariance
  are proved in-lane; the direct product-term check is exact only for `d=4`.
- LP invariance is proved for tensors with finitely many rank-1 support lines
  and invertible line slices; other tensors are outside its domain.
- The cycle-length formula uses tensor-power closure and the group structure of
  `G^n`; it does not address rectangular maps or standard asymptotic
  restriction.
- External theorems (CVZ17, Yamaguchi14, Waldron18, Hall–Paige/Bray19) are
  cited, not reproved; finite certificates are in-lane.
- No `omega > 2`, priority, novelty, physics/quantum or completed-theory claim.

---

## 11. Reproducibility and test coverage

`python3 -m experiments.round18_group_restriction.run_all` writes deterministic
`data/results.json` (`sort_keys=True, indent=2`, trailing newline, exact
ints/strings/bools/lists/dicts only, no floats, no `Fraction(` text) and
`manifest.json` with SHA-256 of `results.json`, all owned source files,
`notes.md`, `claims.tsv` and the test file, plus `results_bytes`, `check_count =
11`, `claim_count`, `failures`.  Owned files: `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `notes.md`, `claims.tsv`, `manifest.json`,
`data/results.json`; test file `tests/test_round18_group_restriction.py`.

`tests/test_round18_group_restriction.py` checks: schema/prefix/owner/round;
manifest hashes against committed files; deterministic rebuild equality;
9-column `claims.tsv` with `R18GR-` prefix and allowed statuses; AST hygiene
(no floats/complex literals, no forbidden imports, no sibling imports, no
`Fraction(` / `float(` text, allowed stdlib only); all 11 checks passing and 0
failures; independent recomputation of group/cocycle/support ranks, exact
`I_d` for representative records including `C4 0 vs 192` and `D4/Q8`;
`R_d` ratio `6561`; LP cycle histograms for the target pairs; all-n formula
matches; scope correction support sizes; source/startup ids.

---

## 12. Primary sources (exact versions, URLs, labels, response ids)

Full machine-readable list (with declared ASCII snippet SHA-256 hashes) in
`data/results.json` `checks.C11_sources_and_provenance.primary_sources`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31–79; DOI `10.1090/jams/996`;
   <https://arxiv.org/abs/1709.07851>, <https://arxiv.org/html/1709.07851v3>;
   response `my1235z1d5knql` (abstract + HTML via `my122timh1ntt1` search).
   Used: Section 1.1 restriction/asymptotic restriction with `n+o(n)`,
   Theorem 1.1 spectral theorem, Example 1.4 gauge points, Proposition 1.6
   `Q~ = min xi`, `R~ = max xi`.
2. **YAMAGUCHI14** — N. Yamaguchi, *Factorization of group determinant in some
   group algebras*, `arXiv:1405.1900v1` (8 May 2014, 22 pp., preprint);
   <https://arxiv.org/abs/1405.1900>, <https://arxiv.org/html/1405.1900v1>;
   response `my1235z1d5knql`.  Used: Theorem 1 / Theorem 8 (Frobenius group
   determinant), Theorem 12 (abelian), Theorem 20 / Theorem 23 (`D_m`, `Q_m`)
   as context for the trivial-cocycle slice determinant.
3. **WALDRON18** — S. Waldron, *The Fourier transform of a projective group
   frame*, `arXiv:1806.06067v1` (14 Jun 2018, 26 pp., preprint);
   <https://arxiv.org/abs/1806.06067>, <https://arxiv.org/html/1806.06067v1>;
   response `my1238k8uq8nzj`.  Used: Theorem 4.1 eq. (4.15)/(4.16) projective
   coordinate orthogonality and Example 7.2 determinant factorisation as
   context; lane computes all invariants directly.
4. **HALL_PAIGE_BRAY19** — J. N. Bray, Q. Cai, P. J. Cameron, P. Spiga,
   H. Zhang, *The Hall–Paige conjecture, and synchronization for affine and
   diagonal groups*, `arXiv:1811.12671v2` (26 Feb 2019, 14 pp., preprint);
   <https://arxiv.org/pdf/1811.12671>; response `my1238k8uq8nzj`.  Used:
   Section 2.1 complete mapping definition and Theorem 2.1 (a finite group has
   a complete mapping iff its Sylow 2-subgroups are not cyclic) as context for
   vanishing of `I_d` on `C4`, `C6`, `S3`.
5. **Committed sibling lanes read as committed text only (no imports):**
   `round18_algebraic_restriction` (slice determinant pattern, full-rank
   singleton rigidity, refuted balanced rigidity), `round18_operator_algebra3`
   (dual slice invariants, `I` values for `OA`), `round18_operator_dual4`
   (`I(C4)=0`, `I(V4)=192`, `m0/m1`), `round18_group_cocycle2` (extended
   14-record catalogue, block ledger, PT ranks), `round18_algebraic_asymptotic`
   (`m0/m1` tuples, `Q~`/`R~` theorems), `round18_algebraic_asymptotic_sep`
   (class-K blindness, degenerations), `round17_regular` (`R17REG-07` scope
   check).
