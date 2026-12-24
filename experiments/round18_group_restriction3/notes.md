# Round-18 lane `round18_group_restriction3` — extended exact matched-spectrum group/cocycle restriction separation program

Owner: `round18-group-restriction3` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18GR3-` · directory `experiments/round18_group_restriction3/` ·
test file `tests/test_round18_group_restriction3.py`.

Commands:

```bash
python3 -m experiments.round18_group_restriction3.run_all
python3 -m pytest -q tests/test_round18_group_restriction3.py
```

All central arithmetic is exact: Python `int` and `fractions.Fraction`, a
universal root-of-unity modulus `MU = 24` (every supported group exponent
divides 24), and exact modular arithmetic modulo the fixed prime
`MOD = 41845579776097`, which satisfies `MOD = 1 mod 24` and
`2*16! = 41845579776000 < MOD`.  Primality of `MOD` is certified in-lane by
deterministic Miller–Rabin with the 12 bases `{2,...,37}` (exact for
`n < 3.317e24`, Sorenson–Webster 2015) plus trial division up to `199999`.
There is **no floating point, no randomness, no wall clock, no third-party
numerical library and no sibling-lane import** in `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Committed sibling lanes and root documents are read at most as committed text
for context; they are never imported or edited.  Bounded finite computations
carry declared caps (`data/results.json["parameters"]["caps"]`) and certify
finite facts only; no bounded scan is promoted to an unbounded or asymptotic
theorem.

**Startup primary-literature verification (executed before lane files were
finalised).**  `web_search` response id `my145z6m0w1qo6` (Hall–Paige
conjecture: finite group has a complete mapping iff its Sylow 2-subgroups are
trivial or non-cyclic; Wilcox 2009 reduction to sporadic groups plus work of
Evans and Bray).  `fetch_content` response id `my1461iefhiyen` (CVZ
`arXiv:1709.07851v3` abstract; Bray–Cai–Cameron–Spiga–Zhang
`arXiv:1811.12671v2` abstract).  Exact versions, URLs and used statements are
recorded in `data/results.json` `checks.C01_provenance_and_contract`.

Status labels: **proved** (exact symbolic argument and/or exact certificate in
this lane), **independently reproduced** (recomputed exact certificate agreeing
with a committed sibling value or a cited theorem), **conditional**, **open**,
**refuted**.

---

## 0. Short answer

1. **27-record exact catalogue (orders 4, 6, 8, 9, 12, 16), `C02`.**  New
   records beyond the committed sibling catalogues are `C8_triv`,
   `C2_3_triv`, `C2_3_k1`, `C12_triv`, `D6_triv`, `C4Z4_triv`, `C4Z4_wm1`,
   `C4Z4_wi`, `C2_4_triv`, `C2_4_rank2`, `C2_4_rank4`, `D8_triv`, `Q16_triv`
   (abelian twisted classes via biadditive bicharacter cocycles, nonabelian
   trivial cocycles via explicit irreducibles, and the nonabelian twisted
   `D4_nontriv` Schur class).  For every record: associativity/inverses over
   all triples, normalised cocycle identity over all `d^3` triples with **0
   violations**, support `d^2` distinct unit-modulus keys, concise,
   `det(X_{02|13}) = +-1`, and **explicit irreducible projective
   representations** `rho_i` verified pair-by-pair
   (`rho_i(g)rho_i(h) = alpha(g,h)rho_i(gh)` on all `d^2` pairs,
   `sum_i deg_i^2 = d`, regular character `sum_i deg_i tr rho_i(g) = d
   delta_{g,0}`).
2. **Exact alternating contraction `I_d`, reproducing all 14 committed
   sibling values (`C03`, `C04`).**  Both the inclusion–exclusion identity
   `c_top = [prod_g lambda_g] D_T = sum_{S subset G} (-1)^{d-|S|} D_T(1_S)` and
   the twisted Frobenius product evaluation of `D_T(1_S)` are implemented
   exactly; the reconstruction bound `2*16! < MOD` extends the sibling cap
   `d <= 12` to **`d <= 16`**.  All 14 sibling published values reproduce
   exactly (`C4_triv 0`, `F2_2_triv 192`, `F2_2_pauli 0`, `C6_triv 0`,
   `S3_triv 0`, `Z2Z4_triv = Z2Z4_nontriv = -5160960`, `D4_triv 5160960`,
   `D4_nontriv 0`, `Q8_triv -15482880`, `Z3_2_triv 734832000`,
   `Z3_2_nondeg -235146240`, `Z2Z6_triv 19865154355200`, `Z2Z6_nontriv 0`),
   and the **first exact order-16 values** are computed:
   `I_16(C4Z4_triv) = 501172122685538304000`,
   `I_16(C4Z4_wm1) = 18511145434349568000`,
   `I_16(C4Z4_wi) = 67874199925948416000`,
   `I_16(C2_4_triv) = 1060620073590325248000`,
   `I_16(C2_4_rank2) = 314689472383942656000`,
   `I_16(C2_4_rank4) = 215963363400744960000`,
   `I_16(D8_triv) = 44563868638248960000`,
   `I_16(Q16_triv) = -21253537350549504000`,
   plus `I_12(D6_triv) = 9932577177600`.  `c_top` is rational on all 27 records
   (all Galois conjugates agree); `I_d` vanishes on 8 records.
3. **Absolute invariant `R_d` (`C05`).**  Exact `Fraction` values on the 19
   records with `I_d != 0`, undefined on the zero locus
   (`C4_triv, F2_2_pauli, C6_triv, S3_triv, C8_triv, D4_nontriv, C12_triv,
   Z2Z6_nontriv`); `R_8(D4_triv)/R_8(Q8_triv) = 3^8 = 6561`.  `det(X_{02|13})`
   is `+-1` on every record and separates nothing in this catalogue.
4. **LP structural theorems (`C06`).**  (i) The cycle-length histogram of the
   rank-1 line pencil is exactly `count_L = (d/2) * #{g in G : ord(g) = L}`
   (unordered pairs), verified on all 27 records: **LP is determined by the
   element-order distribution of `G` and is cocycle-blind**; (ii) for abelian
   groups with bicharacter cocycle the cycle product of `M_g^{-1}M_h` over any
   cycle is exactly
   `(-L*B(h b^{-1}, k) + B(k,k)*L(L-1)/2) mod MU` with `k = h^{-1}g`,
   `L = ord(k)` (verified on every abelian record); (iii) all ratios of cycle
   products inside a pair are `1` on every record (products take values in
   `{1,-1}`), so the **projective weighted refinement of LP is trivial**.
5. **Slice-space rank spectrum and minrank (`C07`).**  With
   `W = L(T_{G,alpha}) = span{M_g}` and `C^alpha[G] = direct_sum_i M_{deg_i}`:
   `rank(M_lambda) = sum_i deg_i rank(rho_i(z_lambda))` (verified exactly on 3
   probes per record), the achievable rank spectrum of nonzero elements of `W`
   is `{sum_i deg_i r_i : 0 <= r_i <= deg_i}`, and
   **`minrank(W) = min_i deg_i`**, `maxrank(W) = d`; explicit `lambda`
   attaining `rank = min_i deg_i` are constructed by exact linear solve and
   verified for all 27 records.  Honest negative: `minrank` is determined by
   the Wedderburn block multiset and adds **no** separation beyond the
   determinant factor pattern.
6. **New GL^4-covariant invariant family `A_m` (`C08`).**
   `A_m(T) = (Lambda^m)^{tensor 4} T^{tensor m}` (`m = 2,3` computed): its
   vanishing locus, support and cut flattening ranks are GL^4 invariants, and
   `m = d` recovers `I_d`.  `A_2` is nonzero on all 27 records (its vanishing
   locus separates nothing here), `A_3` vanishes on `F2_2_pauli`, and the
   **`A_2` cut flattening ranks separate 64 of the 67 same-order pairs**,
   including all 13 pairs with identical block multisets where the
   determinant factor pattern is blind:
   `D4_triv/Q8_triv` (`01|23` rank 25 vs 25, `02|13` rank 400 vs 528),
   `C2_3_k1/Z2Z4_nontriv` (`336` vs `464`),
   `C4Z4_wi/C2_4_rank4` (`01|23` 120 vs 120, `02|13` 9792 vs 6720),
   `D8_triv/Q16_triv` (`01|23` 117 vs 117, `02|13` 8768 vs 10816),
   `C2_3_k1/D4_nontriv` (`336` vs `400`).
7. **Separation ledger and all-`n` equal-copy separation (`C09`).**  All 67
   same-order pairs of the catalogue are separated (usage: determinant factor
   pattern 54, LP histogram 55, `I_d` 61, `A_2` cut ranks 64, LP cycle products
   33, `det_X` 0).  For equal powers,
   `T_{G,alpha}^{tensor n} = T_{G^n, alpha^{tensor n}}`, the block multiset at
   power `n` is the `n`-fold product multiset `{d_i^n}` (equality at some `n`
   forces equality at `n=1`), and the LP histogram at power `n` is
   `count_L(n) = d^n * #{g in G^n : ord(g) = L}/2`; hence 54 pairs are all-`n`
   separated by the factor pattern and the remaining 13 by the torsion counts
   `|G[q]|`, so **all 67 pairs are separated at every equal-copy power `n >= 1`**
   (exact count tables for `n = 1,2,3` in `C09`).
8. **PT rank is LU-only, not a GL/a-symmetric invariant (`C10`).**  Exact
   rational certificate on `F2_2_triv`: PT rank `4` before and `16` after the
   invertible filter `diag(1,2,1,1)` on party 2 (`det = 2`), recomputed in-lane
   over `Q` (reproducing sibling `R18AR-04`).  The values
   `PT rank = sum_i deg_i^4` are tabulated for all 27 records.
9. **Honest negatives and open ledger (`C10`).**  LP is cocycle-blind and its
   weighted refinement trivial; the left-multiplier algebra
   `{X : X W subset W}` is conjugate to the twisted group algebra with
   dimension `d` for every record (constant, no separation); `minrank` is
   determined by the block multiset; `I_d` vanishes on 8 records; `A_2` is
   nonzero on all 27 records.  **Standard asymptotic restriction (`n+o(n)`
   copies) is OPEN in both directions for every matched pair; exact `Q~` is
   OPEN; `I_d` for orders `> 16` is OPEN** (blocked because `2*d!` exceeds any
   fixed modular prime).  No universal spectral point, no `omega > 2`, no
   priority/novelty claim; the `A_m` family is the natural
   `Lambda^m`-covariant family, and what is claimed as new is the exact
   `d = 16` computation, the LP structural theorems and the rank-spectrum
   theorem.

---

## 1. Definitions, fields, hypotheses, caps

- `T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a>_0 |b>_1 |ab>_2 |(ab)^{-1}>_3`
  (inverse-output convention, support `d^2`), for a finite group `G` of order
  `d <= 16` and a normalised unit-modulus 2-cocycle
  `alpha(a,b)alpha(ab,c) = alpha(b,c)alpha(a,bc)`, `alpha(e,b)=alpha(a,e)=1`.
- Cocycles are stored as exponents modulo `MU = 24` of a primitive 24th root.
  Abelian twisted classes use biadditive bicharacter cocycles
  `alpha(x,y) = zeta_M^{x^T B y}` (`B` integer biadditive, not necessarily
  alternating; the commutator form is `beta = B - B^T`).  `D4_nontriv` is the
  nonabelian Schur class pulled back from the double cover
  `D_16 -> D_4` (values `+-1`).
- `C^alpha[G] ~= direct_sum_i M_{deg_i}(C)` (semisimple, `char = 0`); the
  *block multiset* `[deg_i]` is the Wedderburn type and equals the determinant
  factor-degree pattern of the slice determinant polynomial `D_T`.
- `D_T(lambda) = det(M_lambda)`, `M_lambda[a,b] = lambda_{ab} alpha(a,b)`.
- `I_d(T)` = degree-`d` alternating contraction
  `sum_{x_1..x_d} prod_p eps_d(x_{1,p},...,x_{d,p}) prod_k T_{x_k}`; under
  local maps `A_p` it scales by `prod_p det(A_p)`.
- `R_d(T) = det(X_{02|13}) / I_d(T)^d` (absolute GL^4 invariant when
  `I_d != 0` and `X_{02|13}` invertible).
- `LP`: multiset over unordered line pairs `{i,j}` of the projective similarity
  class of `M_i^{-1}M_j`; recorded as the cycle-length histogram and the
  cycle-product ratio multiset.
- `A_m(T) = (Lambda^m)^{tensor 4} T^{tensor m}`: GL^4-covariant family; the
  vanishing locus, support size and cut flattening ranks are GL^4 invariants.
- `PT`: rank of `rho_{01}^{T_1}`; a local-unitary invariant only.
- **Fields**: `Q`, `Q(i)`, `Q(zeta_3)`, `Q(zeta_6)`, `Q(zeta_8)`, `Q(zeta_12)`;
  all central computations are exact mod `MOD` (with the exact bounds below) or
  exact integer/`Fraction` (`rank_Q` for the PT certificate).
- **Caps** (`parameters.caps`): 27 records; orders `<=16`; support `<=256`;
  `2^d <= 65536` inclusion–exclusion subsets; `d^2 <= 256` projective-rep
  pairs; LP pairs `<=120`; `A_2` for all records and `A_3` only for `d <= 9`
  (term cap `400000`); `|c_top| <= d!` and `2*16! < MOD`.

---

## 2. Exact catalogue (`C02`)

27 records: `C4_triv, F2_2_triv, F2_2_pauli` (order 4);
`C6_triv, S3_triv` (order 6);
`C8_triv, C2_3_triv, C2_3_k1, Z2Z4_triv, Z2Z4_nontriv, D4_triv, D4_nontriv,
Q8_triv` (order 8); `Z3_2_triv, Z3_2_nondeg` (order 9);
`C12_triv, D6_triv, Z2Z6_triv, Z2Z6_nontriv` (order 12);
`C4Z4_triv, C4Z4_wm1, C4Z4_wi, C2_4_triv, C2_4_rank2, C2_4_rank4, D8_triv,
Q16_triv` (order 16).

Exact block multisets (Wedderburn types):

| order | records (block multiset) |
|---|---|
| 4 | `C4_triv [1^4]`, `F2_2_triv [1^4]`, `F2_2_pauli [2]` |
| 6 | `C6_triv [1^6]`, `S3_triv [1,1,2]` |
| 8 | `C8_triv [1^8]`, `C2_3_triv [1^8]`, `C2_3_k1 [2,2]`, `Z2Z4_triv [1^8]`, `Z2Z4_nontriv [2,2]`, `D4_triv [1^4,2]`, `D4_nontriv [2,2]`, `Q8_triv [1^4,2]` |
| 9 | `Z3_2_triv [1^9]`, `Z3_2_nondeg [3]` |
| 12 | `C12_triv [1^12]`, `D6_triv [1^4,2,2]`, `Z2Z6_triv [1^12]`, `Z2Z6_nontriv [2,2,2]` |
| 16 | `C4Z4_triv [1^16]`, `C4Z4_wm1 [2^4]`, `C4Z4_wi [4]`, `C2_4_triv [1^16]`, `C2_4_rank2 [2^4]`, `C2_4_rank4 [4]`, `D8_triv [1^4,2,2,2]`, `Q16_triv [1^4,2,2,2]` |

All these match the committed sibling ledger where the record is shared.
`det(X_{02|13}) = +1` on every record of this catalogue (it is `+-1` in
general; `C6_triv, S3_triv` were `-1` in the sibling catalogue).

---

## 3. Theorem GR3-1 — exact top coefficient and `I_d` at a certified large prime (`C03`, `C04`)

> **Theorem GR3-1.**  For `T = T_{G,alpha}` with `D_T(lambda) = det(M_lambda)`:
> ```
> I_d(T) = d! * sgn(g -> g^{-1}) * c_top,   c_top = [prod_{g in G} lambda_g] D_T(lambda),
> c_top = sum_{S subset G} (-1)^{d-|S|} D_T(1_S).
> ```

*Inclusion–exclusion proof.*  `D_T` is homogeneous of degree `d` in `d`
variables.  For a monomial `prod_g lambda_g^{e_g}` of degree `d`,
`sum_{S >= supp} (-1)^{d-|S|} = [supp = G]`, and `supp = G` with `sum e_g = d`
forces `e_g = 1` for all `g`.  Hence the alternating sum over the `2^d` 0/1
specialisations extracts exactly the coefficient of `prod_g lambda_g`. ∎

*Evaluation of `D_T(1_S)`.*  By the twisted Frobenius product identity (sibling
`R18GC2` Theorem TD, re-verified here on 3 deterministic probes per record
against direct `det(M_lambda)` and complemented by explicit regular-character
certificates for the lane's projective irreducibles),
`D_T(lambda) = sgn(g->g^{-1}) * prod_b alpha(b,b^{-1}) * prod_i
det(rho_i(z_lambda))^{deg_i}` with `z_lambda = sum_g lambda_g u_g`.  Each
`det(rho_i(z_{1_S}))` is a `deg_i x deg_i` determinant (`deg_i <= 4`), so the
full `2^16`-subset evaluation is cheap (about 0.3–1.8 s per order-16 record;
runner total ≈ 21 s).

*Exact reconstruction.*  `c_top = sum_{<= d! complete mappings} sgn * zeta^e`
is a cyclotomic integer whose Galois conjugates satisfy `|c^{(t)}| <= d!`.
Since `MOD = 1 mod 24` splits `Phi_M` for every `M | 24` and
`2*16! = 41845579776000 < MOD`, each conjugate is reconstructed as a signed
integer from its residue; agreement of all conjugates certifies rationality
`c_top in Z`.  This **extends the committed sibling cap `d <= 12` to
`d <= 16`**.

Exact `I_d` table (`c_top` = top coefficient, `sgn` = inversion sign):

| record | d | blocks | `c_top` | sgn | `I_d` |
|---|---|---|---|---|---|
| `C4_triv` | 4 | `[1^4]` | `0` | -1 | `0` |
| `F2_2_triv` | 4 | `[1^4]` | `8` | 1 | `192` |
| `F2_2_pauli` | 4 | `[2]` | `0` | 1 | `0` |
| `C6_triv` | 6 | `[1^6]` | `0` | 1 | `0` |
| `S3_triv` | 6 | `[1,1,2]` | `0` | -1 | `0` |
| `C8_triv` | 8 | `[1^8]` | `0` | 1 | `0` |
| `C2_3_triv` | 8 | `[1^8]` | `384` | 1 | `15482880` |
| `C2_3_k1` | 8 | `[2,2]` | `384` | 1 | `15482880` |
| `Z2Z4_triv` | 8 | `[1^8]` | `-128` | 1 | `-5160960` |
| `Z2Z4_nontriv` | 8 | `[2,2]` | `-128` | 1 | `-5160960` |
| `D4_triv` | 8 | `[1^4,2]` | `-128` | -1 | `5160960` |
| `D4_nontriv` | 8 | `[2,2]` | `0` | -1 | `0` |
| `Q8_triv` | 8 | `[1^4,2]` | `384` | -1 | `-15482880` |
| `Z3_2_triv` | 9 | `[1^9]` | `2025` | 1 | `734832000` |
| `Z3_2_nondeg` | 9 | `[3]` | `-648` | 1 | `-235146240` |
| `C12_triv` | 12 | `[1^12]` | `0` | -1 | `0` |
| `D6_triv` | 12 | `[1^4,2,2]` | `20736` | 1 | `9932577177600` |
| `Z2Z6_triv` | 12 | `[1^12]` | `41472` | 1 | `19865154355200` |
| `Z2Z6_nontriv` | 12 | `[2,2,2]` | `0` | 1 | `0` |
| `C4Z4_triv` | 16 | `[1^16]` | `23953408` | 1 | `501172122685538304000` |
| `C4Z4_wm1` | 16 | `[2^4]` | `884736` | 1 | `18511145434349568000` |
| `C4Z4_wi` | 16 | `[4]` | `3244032` | 1 | `67874199925948416000` |
| `C2_4_triv` | 16 | `[1^16]` | `50692096` | 1 | `1060620073590325248000` |
| `C2_4_rank2` | 16 | `[2^4]` | `15040512` | 1 | `314689472383942656000` |
| `C2_4_rank4` | 16 | `[4]` | `10321920` | 1 | `215963363400744960000` |
| `D8_triv` | 16 | `[1^4,2^3]` | `-2129920` | -1 | `44563868638248960000` |
| `Q16_triv` | 16 | `[1^4,2^3]` | `1015808` | -1 | `-21253537350549504000` |

The 14 values shared with the committed sibling `round18_group_restriction`
catalogue agree exactly (`C04.sibling_cross_check.all_match = True`).

---

## 4. `R_d` (`C05`)

`R_d = det(X_{02|13}) / I_d^d` is absolute: `det X` scales by
`(prod_p det A_p)^d` and `I_d^d` by the same.  Defined on the 19 records with
`I_d != 0` (exact `Fraction` numerators/denominators in `C05`), undefined on
the 8-record zero locus.  `R_8(D4_triv)/R_8(Q8_triv) = 3^8 = 6561`.  Blind
where `I_d` is equal (`Z2Z4_triv`/`Z2Z4_nontriv`, `C2_3_triv`/`C2_3_k1` both
have equal `I_d`).

---

## 5. Theorem GR3-2 — LP is cocycle-blind and its weighted refinement trivial (`C06`)

> **Theorem GR3-2.**  For `T_{G,alpha}` and unordered line pairs `{g,h}` with
> `k = h^{-1}g`, every cycle of the permutation `b -> b k` has length
> `L = ord(k)` and there are `d/L` cycles per pair; hence
> `count_L = (d/2) * #{g in G : ord(g) = L}` and the LP cycle-length
> histogram depends only on the element-order distribution of `G`, not on
> `alpha`.  For abelian `G` with biadditive bicharacter cocycle
> `alpha(x,y) = zeta_M^{B(x,y)}` the cycle product of `M_g^{-1}M_h` over any
> cycle starting at `b` is
> ```
> zeta_M^{-L*B(h b^{-1}, k) + B(k,k)*L(L-1)/2}.
> ```

*Derivation.*  `M_g e_b = alpha(g b^{-1}, b) e_{g b^{-1}}`, hence
`(M_g^{-1}M_h) e_b = alpha(h b^{-1}, b)/alpha(h b^{-1}, bk) e_{bk}`.  Along the
cycle `b_i = b k^i` the exponent of the ratio is
`B(h b^{-1} - i k, b + i k) - B(h b^{-1} - i k, b + (i+1) k)
= -B(h b^{-1} - i k, k) = -B(h b^{-1}, k) + i B(k,k)`; summing over
`i = 0..L-1` gives `-L B(h b^{-1},k) + B(k,k) L(L-1)/2`. ∎

(The `B(k,k)` term is genuinely present for non-alternating biadditive `B`; it
was the source of earlier signed cycle products `+-1`.)

Consequences (exact, verified on all 27 records):
- the histogram formula holds on every record (all histogram tables in `C06`
  match; e.g. `C4_triv [[2,2],[4,4]]`, `F2_2_triv [[2,6]]`,
  `D4_triv [[2,20],[4,8]]`, `Q8_triv [[2,4],[4,24]]`,
  `Z2Z4_nontriv [[2,12],[4,16]]`, `D4_nontriv [[2,20],[4,8]]`,
  `A4`-type `[[2,18],[3,48]]`, `Z2Z6_nontriv [[2,18],[3,12],[6,36]]`,
  `C2_3_triv [[2,28]]`, `C2_4_triv [[2,120]]`,
  `C4Z4_triv [[2,24],[4,96]]`, `D8_triv [[2,72],[4,16],[8,32]]`,
  `Q16_triv [[2,8],[4,80],[8,32]]`);
- cycle products take values in `{1,-1}` and all ratios inside a pair are `1`
  on every record: **the weighted/projective part of LP is trivial**;
- LP can never separate two cocycles on the same group (it is cocycle-blind);
- nonabelian twisted `D4_nontriv` has all cycle products equal to `-1`
  (verified exactly, not covered by the abelian formula).

---

## 6. Theorem GR3-3 — slice-space rank spectrum and `minrank` (`C07`)

> **Theorem GR3-3.**  Let `W = L(T_{G,alpha}) = span{M_g}`.  Via the algebra
> isomorphism `C^alpha[G] ~= direct_sum_i M_{deg_i}`, `z_lambda <->
> (rho_i(z_lambda))_i`, the ranks satisfy
> `rank(M_lambda) = sum_i deg_i * rank(rho_i(z_lambda))`; the achievable ranks
> of nonzero elements of `W` are exactly `{sum_i deg_i r_i : 0 <= r_i <=
> deg_i}`; hence `minrank(W) = min_i deg_i` and `maxrank(W) = d`.

*Proof.*  `M_lambda` is a row/column permutation of the left-regular matrix of
`z_lambda` in `C^alpha[G]` (from `M_g e_b = alpha(gb^{-1},b)e_{gb^{-1}}` versus
`L_g e_b = alpha(g,b)e_{gb}`), so its rank equals the rank of `z_lambda` in the
regular representation `direct_sum_i rho_i^{oplus deg_i}`, which is
`sum_i deg_i rank(rho_i(z_lambda))`.  Since `z -> (rho_i(z))` is an
isomorphism onto `direct_sum_i M_{deg_i}` and ranks in each block range over
`{0,...,deg_i}`, all subset sums `sum_i deg_i r_i` are attained, the minimum
nonzero value being `min_i deg_i` (rank-1 component in a block of minimal
degree, zero elsewhere). ∎

Verified on all 27 records: rank identity on 3 deterministic probes each, and
an explicit `lambda` (by exact linear solve mod `MOD`) with
`rank(M_lambda) = min_i deg_i` (all 27 witnesses pass; e.g.
`C4Z4_wm1 minrank 2`, `C4Z4_wi minrank 4 = d`, `Q16_triv minrank 1`,
`C2_4_rank4 minrank 4`).  **Honest negative:** `minrank` is a function of the
block multiset only, so it cannot separate beyond the determinant factor
pattern.  Likewise the left-multiplier algebra
`{X : X W subset W}` is conjugate (under `W -> P W Q`) to the twisted group
algebra `C^{alpha'}[G]`, so its dimension is `d` for every record and its
Wedderburn type is the block multiset: no new separation.

---

## 7. New GL^4-covariant invariant family `A_m` (`C08`)

For `m >= 1`, `A_m(T) = (Lambda^m)^{tensor 4} T^{tensor m}`.  Under local
`GL(V_p)` maps, `A_m` transforms by `(Lambda^m A_0) tensor ... tensor (Lambda^m
A_3)`, hence the vanishing locus `A_m(T) = 0`, the number of nonzero
coefficients and all 7 cut flattening ranks of `A_m(T)` are GL^4 invariants.
`m = d` gives `Lambda^d V_p ~= C` and recovers the sibling `I_d`.

Exact computations: `A_2` for all 27 records (nonzero on every record; the
`01|23` / `02|13` / `03|12` flattening ranks are in `C08`), `A_3` for
`d <= 9` (vanishes on `F2_2_pauli`).  The `A_2` cut ranks separate 64 of the
67 same-order pairs and in particular separate **all 13** pairs with identical
block multisets (`D4_triv/Q8_triv` 400 vs 528 on `02|13`;
`C2_3_k1/Z2Z4_nontriv` 336 vs 464; `C4Z4_wi/C2_4_rank4` 9792 vs 6720;
`D8_triv/Q16_triv` 8768 vs 10816; `C2_3_k1/D4_nontriv` 336 vs 400).  The
three pairs not separated by `A_2` cut ranks (`Z3_2_triv/Z3_2_nondeg`,
`C4Z4_wm1/C4Z4_wi`, `C2_4_rank2/C2_4_rank4`) are separated by the block
multiset and `I_d`.

Honest scope: `A_m` is the natural `Lambda^m`-covariant family (classical
invariant theory); no novelty over the literature is claimed.  It is a
fixed-format GL invariant: not restriction-monotone for singular/rectangular
maps, not additive or multiplicative, and no asymptotic consequence is drawn.

---

## 8. Separation ledger and all-`n` equal-copy separation (`C09`)

All 67 same-order pairs are separated; separator usage over the 67 pairs:
determinant factor pattern 54, LP histogram 55, `I_d` 61, `A_2` cut ranks 64,
LP cycle products 33, `det_X` 0.

Equal tensor powers: `T_{G,alpha}^{tensor n} = T_{G^n, alpha^{tensor n}}`
(verified support closure in the sibling lanes; here used as the structural
input).  Then
- block multiset at power `n`: the `n`-fold product multiset of `{deg_i}`
  (`(C^alpha[G])^{tensor n}` decomposes into `M_{prod deg}` blocks); equality
  of the power-`n` multisets forces equality at `n = 1` (compare maximal
  elements, then induct), so 54 pairs are all-`n` separated by the
  determinant factor pattern;
- LP histogram at power `n`: `count_L(n) = d^n * #{g in G^n : ord(g) = L}/2`;
  the 13 remaining pairs have different torsion counts `|G[q]|` (for
  `q in {2,3}`), hence different all-`n` count tables (explicit `n = 1,2,3`
  tables in `C09.all_n.pairs`).
Hence **all 67 pairs are separated at every equal-copy power `n >= 1`**.

Not claimed: standard asymptotic restriction `S^{tensor n} <= T^{tensor
(n+o(n))}` (different formats, rectangular local maps) is **open in both
directions** for every pair.

---

## 9. PT rank caveat and spectral no-go (`C09`, `C10`)

Exact rational certificate on `F2_2_triv`: `rho_{01}` is block-diagonal with
rank `d`; `PT` rank `4` before and `16` after `diag(1,2,1,1)` on party 2
(`det = 2`), computed exactly over `Q` with Bareiss elimination, reproducing
sibling `R18AR-04`.  Hence PT rank is a **local-unitary** invariant only and
is never used as a GL/asymmetric separation invariant; the values
`sum_i deg_i^4` are tabulated for reference.

Spectral no-go (unchanged from the sibling lanes, cited not recomputed): every
record is concise with singleton flattening ranks `d` and canonical cut ranks
`[d,d,d^2,d,d^2,d,d]`; all gauge points evaluate to `d`, `R~ = d^2` exactly,
`Q~` is only bracketed in `[1,d]`; no class-K spectral point separates a
matched pair.  `I_d`, `R_d`, `A_m`, LP, minrank and the block multiset are
**fixed-format** GL-orbit invariants, not universal spectral points.

---

## 10. Honest negatives, open ledger and residual risks

**Honest negatives.**
1. LP is cocycle-blind (`count_L = (d/2) #{ord = L}`), and the projective
   weighted refinement (cycle-product ratios) is identically trivial.
2. The left-multiplier algebra dimension of the slice space is `d` on every
   record (constant).
3. `minrank` equals `min_i deg_i`: determined by the block multiset.
4. `I_d` vanishes on 8 of 27 records (`R_d` undefined there); the zero locus is
   coarse (`Z2Z4_triv` and `Z2Z4_nontriv` share `I_d = -5160960`, `det X = 1`).
5. `A_2` is nonzero on all 27 records: its vanishing locus separates nothing
   here; only its cut flattening ranks carry separation.
6. `A_3` is computed only for `d <= 9` (declared cap).
7. No standard asymptotic restriction separation, no `Q~` value, no universal
   spectral point, no `omega > 2` claim, no priority/novelty claim for the
   `Lambda^m` family.

**Open problems.**
1. Standard asymptotic restriction (`n+o(n)` copies) between any matched pair:
   open in both directions.
2. Exact `Q~` of the four-party `T_{G,alpha}` tensors.
3. `I_d` for orders `> 16` (`2*d!` exceeds any fixed modular prime; would need
   multi-prime CRT).
4. All-`n` equal-copy separation for pairs with equal block multisets AND
   equal torsion counts (none occurs in this 27-record catalogue).
5. Whether `A_m` cut ranks or `LP` can be made monotone under singular
   restrictions, or a no-go proved.
6. Extension of the invariants to rectangular local maps / differing formats.

**Residual risks.**
- Finite exact certificates cover only the 27 declared records; the modular
  reconstruction relies on `|c_top| <= d!`, `2*16! < MOD`, primality of `MOD`
  (deterministic Miller–Rabin `n < 3.317e24`, trial division to `199999`) and
  `24 | MOD-1`.
- The twisted Frobenius product identity is cited (sibling `R18GC2` Theorem TD)
  and verified on 3 probes per record plus explicit regular-character
  certificates for the constructed irreducibles; the inclusion–exclusion
  identity and the GL-covariance statements are proved in-lane.
- The projective irreducibles are constructed by a hyperbolic decomposition
  plus a coboundary correction solved by exact search over `Z_8^r x Z_3^r` and
  verified pair-by-pair; this is a certificate, not a general theorem.
- The abelian cycle-product formula is proved symbolically; the nonabelian
  `D4_nontriv` case is only verified by exact computation.
- External theorems (CVZ17, Bray et al. 19) are cited, not reproved.

---

## 11. Reproducibility and test coverage

`python3 -m experiments.round18_group_restriction3.run_all` writes
deterministic `data/results.json` (`sort_keys=True, indent=2`, trailing
newline, exact ints/strings/bools/lists/dicts only, no floats) and
`manifest.json` with SHA-256 of `results.json`, all owned source files,
`notes.md`, `claims.tsv` and the test file, plus `results_bytes`,
`check_count = 10`, `claim_count = 11`, `failures = []`.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_group_restriction3.py`.

`tests/test_round18_group_restriction3.py` checks: schema/prefix/owner/round;
manifest hashes against committed files; deterministic rebuild equality of
`results.json`; 9-column `claims.tsv` with `R18GR3-` prefix and allowed
statuses; AST hygiene (no floats/complex literals, no forbidden imports, no
sibling imports, allowed stdlib only); all 10 checks passing and 0 failures;
independent recomputation of group/cocycle axioms, exact `I_4` (`C4_triv 0`,
`F2_2_triv 192`), `I_8` (`D4_triv 5160960`, `Q8_triv -15482880`), `R_8` ratio
`6561`, LP histograms, minrank, `A_2` cut ranks and the PT filter certificate
`4 -> 16`; startup ids.

---

## 12. Primary sources

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3`;
   <https://arxiv.org/abs/1709.07851>; response `my1461iefhiyen` (abstract
   fetched; also `my145z6m0w1qo6` search).  Used: restriction/asymptotic
   restriction definitions and the spectral-point framework (Section 1.1,
   Theorem 1.1, Example 1.4, Proposition 1.6) as context for the no-go ledger.
2. **BRAY19** — J. N. Bray, Q. Cai, P. J. Cameron, P. Spiga, H. Zhang, *The
   Hall–Paige conjecture, and synchronization for affine and diagonal groups*,
   `arXiv:1811.12671v2`; <https://arxiv.org/abs/1811.12671>; response
   `my1461iefhiyen`.  Used: Hall–Paige statement (complete mapping iff Sylow
   2-subgroups are trivial or non-cyclic) as context for vanishing of `I_d` on
   `C4`, `C6`, `S3`, `C8`, `C12`; not used as a criterion for the signed sum.
3. **Committed sibling lanes read as committed text only (no imports):**
   `round18_group_restriction` (19-record catalogue, `I_d`, `R_d`, LP,
   all-`n` cycle formula), `round18_group_cocycle2` (twisted Frobenius
   determinant identity Theorem TD, 14-record catalogue, PT formula),
   `round18_algebraic_restriction` (determinant factor pattern, PT filter
   certificate `4 -> 16`, full-rank singleton rigidity),
   `round18_algebraic_asymptotic_sep` (class-K blindness, degeneration
   obstructions), `round18_operator_dual4` (dual slice space, `I(C4)=0`,
   `I(V4)=192`), `round18_operatorsystems` (`stab_dim` matrix-space
   invariants).
