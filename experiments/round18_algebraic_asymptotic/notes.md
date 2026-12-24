# Round-18 lane `round18_algebraic_asymptotic` — asymptotic restriction classes from internal noncommutative group algebras

Owner: `round18-algebraic-asymptotic` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18ALAS-` · directory `experiments/round18_algebraic_asymptotic/` ·
test file `tests/test_round18_algebraic_asymptotic.py`.

Commands:

```bash
python3 -m experiments.round18_algebraic_asymptotic.run_all
python3 -m pytest -q tests/test_round18_algebraic_asymptotic.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` over `Q`,
and the cyclotomic field `Q(zeta_3) = {a + b*zeta_3 : a,b in Q}` with
`zeta_3^2 = -1 - zeta_3`. There is **no floating point, no randomness, no wall
clock, no third-party library, and no sibling-lane import** in `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded finite computations with declared caps certify finite facts only; no
finite computation is promoted to an unbounded or asymptotic theorem.

**Startup web-search / fetch verification (executed before any lane file was
written).** `web_search` response ids: `my0y5wjgue2tuw`, `my0y5qoy5ao0lr`,
`my0y64woyyz9j6`, `my0ym3s4xw81yg`. `fetch_content` response ids:
`my0y61ylsoy7sg` (CVZ abstract), `my0y61ud52pwtn` (VBCLNWZ25 abstract),
`my0y61pktrblul` (SDW26 abstract), `my0y64ll6xehnf` (VBCLNWZ25 v1 HTML full
text), `my0y7mfc6qsqeg` (ALP26 abstract), `my0y7pm4xyvch4` (ALP26 v2 HTML),
`my0yqmwz48jhoc` (2411.15789 abstract), `my0yqox7tiffeh` (WZ25 survey PDF),
`my0ym3oqwxi21j` (CVZ v3 abstract), `my0ystfj6zui2p` (Gordienko–Schnabel
abstract), `my0ysxhqw3c502` (CVZ v3 HTML). Exact versions, URLs, theorem
labels and ASCII-normalised snippet SHA-256 hashes are in
`data/results.json["checks"]["sources_and_provenance"]`.

Status labels: **proved** (symbolic argument and/or exact certificate here),
**independently reproduced** (recomputed exact certificate matching a committed
sibling value or a named external theorem), **conditional** (explicit external
premiss, flagged unrefereed where applicable), **open**, **refuted**.

---

## 0. Short answer

The lane asks for an actual asymptotic restriction-class separation between
connected balanced matched-spectrum tensors driven by internal noncommutative
algebra, or a rigorous scoped obstruction/equivalence.

1. **Exact asymptotic subrank is blind (Theorem Q).** For every finite group
   `G` of order `d` and every normalised unit-modulus 2-cocycle `alpha`, the
   3-party algebra tensor `A_{G,alpha} = sum alpha(a,b) |a,b,ab>` (multiplication
   tensor of `C^alpha[G]`) has exact asymptotic subrank `Q~(A_{G,alpha}) = d`.
   This uses Wedderburn `C^alpha[G] ~= bigoplus_i M_{d_i}(C)`,
   `sum d_i^2 = d`, Strassen's `Q~(MM_m)=m^2`, superadditivity of `Q~` under
   direct sum, and the quantum-functional upper bound `d` from the all-cuts-flat
   profile `[d,d,d]`. No group, cocycle or Wedderburn block type changes `Q~`.
2. **Exact asymptotic rank is determined by the Wedderburn blocks (Theorem R).**
   With the same blocks, `R~(A_{G,alpha}) = sum_i d_i^omega` exactly, using
   Strassen's direct-sum theorem `R~(direct_sum MM_{n_i}) = sum R~(MM_{n_i})`
   and `R~(MM_m)=m^omega` (equivalently `R~(MM_2)=2^omega` and Lemma 4.14 of
   WZ25). All 10 declared algebra records have exact forms in `2^omega`,
   `3^omega`, `4^omega`:
   `C^4:4`, `M_2:2^omega`, `C^8:8`, `M_2^2:2*2^omega`, `C^4+M_2:4+2^omega`,
   `C^16:16`, `M_2^4:4*2^omega`, `M_4:4^omega`, `C^9:9`, `M_3:3^omega`.
3. **Scoped equivalence/separation theorem (Theorem E).** For every finite
   `G,alpha`, `<|G|>_3 <~ A_{G,alpha}` holds unconditionally. The reverse
   direction `A_{G,alpha} <~ <|G|>_3` holds iff `R~(A_{G,alpha}) <= |G|`,
   which holds iff **`omega=2` or all Wedderburn blocks have size 1**. Thus:
   - if `omega=2`, every spectral point takes value `|G|` on `A_{G,alpha}` and
     `A_{G,alpha}` is asymptotically equivalent to the trivial diagonal tensor
     `<|G|>_3`;
   - if some block has size `d_i>=2` and `omega>2`, then `R~(A)>|G|` and
     `A_{G,alpha}` is **not** asymptotically equivalent to `<|G|>_3`.
   So within this entire semisimple twisted-group-algebra family, the existence
   of an asymptotic restriction-class separation driven by noncommutativity is
   **equivalent to `omega>2`**, which is open (`2 <= omega < 2.371339`; WZ25).
   No unconditional distinct asymptotic class is claimed.
4. **Order-8 three-class chain and single-copy gaps.** For the connected
   balanced matched-spectrum order-8 tensors
   `C^8`, `C^4+M_2` (`A_{D_4,trivial}`), `M_2^{oplus 2}` (`A_{F_2^3,k=1}`):
   `C^8 <~ C^4+M_2 <~ M_2^{oplus 2}` unconditionally; all have `Q~=8`; their
   `R~` are `8, 4+2^omega, 2*2^omega`; their exact single-copy ranks are
   `8, 11, 14` (Alder–Strassen tight). All reverse restrictions are equivalent
   to `omega=2`; if `omega>2` the chain has three distinct asymptotic classes,
   if `omega=2` all collapse to `<8>_3`. Single-copy rank gaps
   (`a+7b > a+4b` for `C^a+M_2^b`) are unconditional; asymptotic separation is
   not.
5. **Single-copy moment-polytope ledger (conditional).** For `n=2,3,4`, the
   matched flat pairs `(U_{n^2}, M_n)` correspond to declared group-basis pairs
   (`F_2^2` trivial/Pauli; `Z_3^2` trivial/nondeg; `F_2^4` trivial/k2). The
   points `p_c=(u_2|u_{c-1}|u_c)` for `c=n^2=4,9,16` satisfy
   `p_c in Delta(U_c)` and, conditional on the unrefereed arXiv:2503.22633v1
   Theorem 1.4, `p_c notin Delta(M_n)`. `p_4` membership is additionally
   certified here by an exact 6-term rational squared-weight Gram certificate.
   Conditional on Theorem 1.4 this gives single-copy restriction
   incomparability of `U_c` and `M_n`, but **not** asymptotic separation
   (Theorem 1.9 of the same paper: moment-polytope inclusion is not monotone
   under asymptotic restriction).
6. **Known spectral points are blind on matched flat pairs.** Standard CVZ
   quantum functionals (probability weights over the parties), grouped
   quantum functionals (flat rank tuples), gauge points, support functionals
   (`= quantum` by SDW26) and edge support functionals (ALP26) all take
   rank-determined equal values on matched all-cuts-flat pairs. No explicit
   exotic spectral point value is constructed; ALP26 Proposition 1.9 only
   proves abstract existence for `>=4`-mode tensors.
7. **Exact non-flat balanced matched pair (family enlargement).** Two
   4-party `F_2^2 x F_2^2` function-lift tensors `m0,m1` (support 16, `+-1`
   amplitudes) have identical complete labelled profiles (singletons/triples
   flat rank 4; all three `2|2` cuts rank 12 non-flat with exact diagonal Gram
   spectrum `2^4,1^8`), are balanced, concise and connected, and have exact
   partial-transpose ranks `14` vs `12` over `Q`. They are therefore non-LU,
   non-GL and single-copy restriction-incomparable. Their asymptotic/grouped
   spectral status remains open; no asymptotic separation is claimed.
8. **Four-party group-basis tensors cannot give a rank separation.** The
   4-party duplicated-output `T_{G,alpha}` tensors have support and crossing
   flattening rank both `d^2`, so `R=border-rank=R~=d^2` for all `G,alpha` and
   all powers remain in the family (support `d^{2n}`). Their exact `Q~` is not
   computed here and stays open.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and `parameters.caps`.

- Parties `[n]={0,...,n-1}`; canonical cuts contain party 0 (`n=3`: masks
  `1,3,5`; `n=4`: masks `1,3,5,7,9,11,13`); all proper cuts are used for
  balanced/concise/connected checks.
- `A_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,a*b>` (3-party,
  `dims=(d,d,d)`, support `d^2`). It is the multiplication tensor of the twisted
  group algebra `C^alpha[G]` with basis `u_a u_b = alpha(a,b) u_{ab}`.
- `T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,a*b,(a*b)^{-1}>` (4-party,
  support `d^2`); for `F_2^r` the inverse equals `a*b` and this is the
  duplicated-output tuple `(a,b,c,c)`.
- Cocycle convention used for `F_2^r`: bits little-endian,
  `alpha(a,b)=(-1)^{sum_{j<k} a_{2j} b_{2j+1}}`; `k=0` trivial, `k=1`
  Pauli-type on the first two bits, `k=2` (`r=4`) nondegenerate `M_4` block.
  For `Z_3^2`, elements `(a0,a1)`, nondegenerate cocycle
  `alpha(a,b)=zeta_3^{a1 b0}` matching the clock/shift representation.
- `D_4 = <r,s | r^4=s^2=1, s r = r^{-1} s>` with elements `r^i s^j`.
- Flattening Gram on a cut: exact matrix `M` over the declared field; Gram on
  the smaller of the two sides; `rank` by exact Gaussian elimination; `flat`
  certified by `G^2 = (tr/rank) G` entrywise; normalized flat eigenvalue
  `1/rank`.
- Balanced: every singleton cut flat of rank equal to the local dimension;
  concise: every singleton flattening rank equals the local dimension;
  connected: every proper nontrivial cut has flattening rank `>1`.
- Restriction `S <= T`: `S=(x_i A_i)T` with linear `A_i`; `GL` if all `A_i`
  invertible; asymptotic restriction `S <~ T` iff
  `S^{tensor n} <= T^{tensor (n+o(n))}`.
- Spectral point: normalised, restriction-monotone, additive under direct sum,
  multiplicative under tensor product (CVZ Sec. 1.2; WZ25 Def. 3.20).
  `Q~(X)=min_xi xi(X)`, `R~(X)=max_xi xi(X)` (Strassen duality; WZ25
  Theorem 3.22 and Corollary 3.30/3.31).
- `omega`: matrix multiplication exponent; `omega = log_2 R~(MM_2)`
  (WZ25 Example 2.21; Strassen 1988), `2 <= omega < 2.371339`, open whether
  `omega=2` or `omega>2` (WZ25 p. 59/60).
- Moment polytope `Delta(T)`: closure of one-party spectra along `GL.T`
  (VBCLNWZ25 Definition 1.1); `Delta(U_4)` equals the full four-dimensional
  Kronecker polytope (cited).
- **Caps** (`results.json parameters.caps`): groups `F_2^2, F_2^3, D_4,
  Z_3^2, F_2^4`; max order 16; max support 256 (3-party A) and 256 (4-party T);
  6/14 labelled cuts; algebra matrix size max 8; centre linear system rows max
  256; function-lift tensor support 16; partial-transpose matrix dim 16.
  Bounded certificates certify finite facts only.

---

## 2. Theorem 1 — tensor powers stay in the group-basis family (proved)

Let `G` be finite and `alpha` a normalised unit-modulus 2-cocycle. The tensor
power `A_{G,alpha}^{tensor n}` is indexed by concatenated `(a_1,b_1,...,
a_n,b_n)` with output `(a_1 b_1,...,a_n b_n)` and coefficient
`prod_t alpha(a_t,b_t)`. The product group `G^n` has multiplication
coordinatewise and `alpha^{tensor n}((a_t),(b_t)) = prod_t alpha(a_t,b_t)` is a
normalised 2-cocycle; hence
`A_{G,alpha}^{tensor n} = A_{G^n, alpha^{tensor n}}` exactly. The same
coordinatewise identity holds for `T_{G,alpha}^{tensor n}` because
`(a_t b_t)^{-1}` coordinatewise equals `(prod a_t b_t)^{-1}` in `G^n`.
For `G=F_2^2` and `n=2`, exact support dictionaries are built by iteration and
compared with the direct `(F_2^2)^2` construction:
`support_power = support_expected = 256`, `equal = True`, all coefficients
unit modulus, for both `A` and `T` and both trivial/Pauli cocycles
(`results.json checks.profiles_and_tensor_power_closure`).

Consequence: any invariant computed from support size, cut profiles or exact
rank on all powers is automatically identical across cocycles for a fixed
group and across groups with matching profile parameters; separations must use
asymptotic/spectral or other non-rank data.

---

## 3. Theorem 2 — universal flat profiles and balance (proved; exact certificates)

For `A_{G,alpha}`: the `d^2` terms `(a,b,ab)` have pairwise distinct left
projections `(a,b)`, right projections `(a,ab)` and `(b,ab)`; for any cut the
flattening is a weighted permutation/incidence matrix with each fibre having
`d` unit-modulus entries. Every cut Gram is a direct sum of `d` rank-1 blocks
of eigenvalue `d`, so rank `d`, trace `d^2`, flat normalized eigenvalue `1/d`;
profile `[d,d,d]`. For `T_{G,alpha}`: singleton cuts have `d` distinct
`(b,c,c^{-1})` per `a` -> diagonal Gram `d I_d`, rank `d` flat `1/d`; aligned
cut `{0,1}|{2,3}` has `d` columns each with `d` rows -> rank `d` flat `1/d`;
crossing cuts `{0,2}|{1,3}` and `{0,3}|{1,2}` are weighted permutations ->
rank `d^2` flat `1/d^2`; triple cuts complement singletons -> rank `d` flat
`1/d`; profile `[d,d,d^2,d,d^2,d,d]` on masks `[1,3,5,7,9,11,13]`.

Exact verification (`results.json checks.profiles_and_tensor_power_closure`):
10 three-party records `A_F2_2_trivial`, `A_F2_2_pauli`, `A_F2_3_trivial`,
`A_F2_3_k1`, `A_D4_trivial`, `A_Z3_2_trivial`, `A_Z3_2_nondeg`,
`A_F2_4_trivial`, `A_F2_4_k1`, `A_F2_4_k2`; 2 four-party records
`T_F2_2_trivial`, `T_F2_2_pauli`. Every record has exact expected ranks, all
cuts flat with exact normalized eigenvalue `1/rank`, and is concise, balanced
and connected (all 6/14 proper cut ranks `>1`). `Q(zeta_3)` Gram computations
use pairs of Fractions; traces convert exactly to rationals.

---

## 4. Theorem 3 — twisted group algebra Wedderburn certificates (exact)

`C^alpha[G]` is semisimple over `C` (`char C=0` does not divide `|G|`), so
Artin–Wedderburn gives `bigoplus_i M_{d_i}(C)` with `sum d_i^2 = |G|`. For
finite abelian `G`, setting `beta(a,b)=alpha(a,b)/alpha(b,a)` and
`R=rad(beta)` gives `C^alpha[G] ~= bigoplus_{|R|} M_{sqrt(|G|/|R|)}(C)`
(standard projective-representation theory; Gordienko–Schnabel Section 2.1
background). All decompositions used below are verified directly, not assumed
from the general theorem.

`data/results.json checks.wedderburn_algebra_certificates.records` (all 0
associativity violations over `d^3` triples, 0 representation violations,
`rep_basis_matrix_rank = sum d_i^2`):

| record | algebra | blocks `d_i` | centre dim | explicit exact representation | rep size / span rank |
|---|---|---|---|---|---|
| `alg_F2_2_trivial` | `C^4` | `1,1,1,1` | 4 | 4 Walsh characters as diagonal 4×4 matrices | 4 / 4 |
| `alg_F2_2_pauli` | `M_2(C)` | `2` | 1 | Pauli `P(a)=Z^{a_1}X^{a_0}`, `Z X=-X Z`, `P(a)P(b)=(-1)^{a_0 b_1}P(a+b)` | 2 / 4 |
| `alg_F2_3_trivial` | `C^8` | `1^8` | 8 | 8 Walsh characters | 8 / 8 |
| `alg_F2_3_k1` | `M_2^{oplus 2}` | `2,2` | 2 | two 2×2 Pauli blocks with central-bit sign `(-1)^{c·a_2}` | 4 / 8 |
| `alg_D4_trivial` | `C^4+M_2` | `1,1,1,1,2` | 5 | four 1-dim characters + 2-dim standard rep `R=[[0,-1],[1,0]]`, `S=[[0,1],[1,0]]` | 6 / 8 |
| `alg_F2_4_trivial` | `C^{16}` | `1^{16}` | 16 | 16 Walsh characters | 16 / 16 |
| `alg_F2_4_k1` | `M_2^{oplus 4}` | `2^4` | 4 | four 2×2 Pauli blocks with central signs | 8 / 16 |
| `alg_F2_4_k2` | `M_4(C)` | `4` | 1 | tensor product of two Pauli blocks `P(a_0,a_1)⊗P(a_2,a_3)` | 4 / 16 |
| `alg_Z3_2_trivial` | `C^9` | `1^9` | 9 | nine dual characters over `Q(zeta_3)` | 9 / 9 |
| `alg_Z3_2_nondeg` | `M_3(C)` | `3` | 1 | clock/shift `X` (cyclic shift), `Z=diag(1,zeta_3,zeta_3^2)`, `P(a)=X^{a_0}Z^{a_1}`, `Z X=zeta_3 X Z` gives `P(a)P(b)=zeta_3^{a_1 b_0}P(a+b)` | 3 / 9 |

Clock/shift cocycle is `alpha(a,b)=zeta_3^{a_1 b_0}`, nondegenerate; its
alternating part is non-zero. Gauge/cohomology classification of all cocycles
is not repeated here; the declared representatives suffice for the theorems.

---

## 5. Theorem Q — exact asymptotic subrank `Q~(A_{G,alpha}) = |G|` (proved)

**Statement.** Let `G` be finite, `alpha` normalised unit-modulus, and
`C^alpha[G] ~= bigoplus_{i=1}^t M_{d_i}(C)`. Then
`Q~(A_{G,alpha}) = sum_i d_i^2 = |G|`.

**Proof.**
1. Choose an algebra basis adapted to the Wedderburn blocks. The multiplication
   tensor in that basis is the direct sum of the multiplication tensors
   `MM_{d_i}` of `M_{d_i}(C)` (all factors on the three legs block diagonal).
   A change of basis on the algebra is local `GL` on the two input legs and the
   output leg, so `Q~` (a `GL`-invariant restriction monotone) is unchanged:
   `Q~(A_{G,alpha}) = Q~(direct_sum_i MM_{d_i})`.
2. **Lower bound.** `Q~` is superadditive under direct sum: for every spectral
   point `xi`, `xi(X)=min`-bound gives `xi(MM_{d_i}) >= Q~(MM_{d_i}) = d_i^2`,
   hence `xi(direct_sum_i MM_{d_i}) = sum_i xi(MM_{d_i}) >= sum_i d_i^2 = |G|`;
   taking `min_xi` gives `Q~ >= |G|`. (Direct subrank version: if
   `<q_i> <= MM_{d_i}`, then `<sum q_i> <= direct_sum_i MM_{d_i}`.)
3. **Upper bound.** The group-basis tensor `A_{G,alpha}` has flat profile
   `[d,d,d]` with `d=|G|` (Theorem 2). For every probability vector `theta`
   over the three parties, the CVZ quantum functional `E_theta = sup_{filters}
   sum_i theta_i H(rho_i)` equals `log_2 d` (identity attains the rank bound
   `log_2 d` at all three cuts); hence `F_theta = 2^{E_theta} = d` is a
   spectral point value and `Q~ <= F_theta = d`.
4. Equality: `d = sum_i d_i^2`. ∎

**Exact table** (`results.json checks.exact_asymptotic_subrank.rows`): all 10
algebra records have `sum d_i^2 = dim = Q~`: 4, 4, 8, 8, 8, 9, 9, 16, 16, 16.
The theorem is unconditional; only the finite algebra certificates use the
declared caps. It shows `Q~` cannot separate any 3-party group-algebra tensors.

Sources for ingredients: Strassen 1987 `Q~(MM_m)=m^2` (WZ25 Theorem 4.22,
quote hashed); CVZ17 quantum functionals are universal spectral points and
`Q~=min_xi xi` (CVZ Sec. 1.2; WZ25 Theorem 3.22/Corollaries 3.30–3.31).
Direct-sum superadditivity of `Q~` is immediate from the min formula (no
additivity of `Q~` is needed; only superadditivity).

---

## 6. Theorem R — exact asymptotic rank `R~(A_{G,alpha}) = sum_i d_i^omega` (proved)

**Statement.** With `C^alpha[G] ~= bigoplus_i M_{d_i}(C)`,
`R~(A_{G,alpha}) = sum_i d_i^omega`.

**Proof.** The multiplication tensor of a direct sum of algebras is the direct
sum `direct_sum_i MM_{d_i}` in an adapted basis (local `GL` equivalence). By
Strassen's direct sum theorem for asymptotic rank (WZ25 Theorem 4.13;
Strassen [Str88]),
`R~(direct_sum_i MM_{d_i}) = sum_i R~(MM_{d_i})`. By WZ25 Lemma 4.14 and the
definition of `omega` (`R~(MM_2)=2^omega`, `R~(MM_m)=m^omega`), each summand
is `d_i^omega`; hence the sum. ∎

**Declared exact forms** (`checks.exact_asymptotic_rank_and_omega.rows`):
`C^4 -> 4`, `M_2 -> 2^omega`, `C^8 -> 8`, `M_2^2 -> 2*2^omega`,
`C^4+M_2 -> 4+2^omega`, `C^16 -> 16`, `M_2^4 -> 4*2^omega`,
`M_4 -> 4^omega`, `C^9 -> 9`, `M_3 -> 3^omega`. At `omega=2` every form
equals `sum d_i^2 = |G|`. Exact symbolic comparisons for `omega=2` and
`omega>2` are recorded (`checks.exact_asymptotic_rank_and_omega.comparisons`):
all declared noncommutative algebra tensors have `R~=|G|` at `omega=2` and
`R~>|G|` under `omega>2`.

Note `R~(MM_2)=2^omega = 4` at `omega=2` and `>4` under `omega>2`;
`R~(MM_3)=3^omega`; `R~(MM_4)=R~(MM_2 tensor MM_2)=2^{2omega}=4^omega`
(using multiplicativity of asymptotic rank and `M_4 ~= M_2 tensor M_2`).
The values at `omega=2` are exact; strict inequalities for `omega>2` are
formal implications, not an assertion that `omega>2`.

---

## 7. Theorem E — asymptotic equivalence criterion and the open `omega` barrier

For every spectral point `xi` and every group-basis algebra tensor,
`xi(A_{G,alpha}) = sum_i xi(MM_{d_i}) >= sum_i Q~(MM_{d_i}) = sum_i d_i^2 = |G|`.
The diagonal tensor `<|G|>_3` satisfies `xi(<|G|>_3)=|G|` for every `xi`. By
Strassen duality (WZ25 Theorem 3.22; CVZ Theorem 1.1),
`<|G|>_3 <~ A_{G,alpha}` holds **unconditionally**.

Conversely `A_{G,alpha} <~ <|G|>_3` would require
`xi(A_{G,alpha}) <= |G|` for all `xi`, i.e. `R~(A_{G,alpha}) <= |G|`. Using
Theorem R:
- if all blocks have size 1 (the algebra is `C^{|G|}`, i.e. `G` abelian and
  `alpha` cohomologically trivial), `R~=|G|` and equivalence holds
  unconditionally;
- if some block has size `d_i>=2`, then `d_i^omega >= d_i^2 >= 4` with equality
  iff `omega=2`; hence `R~(A) <= |G|` iff `omega=2`.

Therefore:
* **If `omega=2`:** every spectral point takes value `|G|` on
  `A_{G,alpha}` (since `Q~=R~=|G|`), so by duality `A_{G,alpha} ~ <|G|>_3`
  for every finite `G` and `alpha`. Noncommutativity is asymptotically
  invisible on the whole 3-party group-basis family.
* **If `omega>2`:** for every `G,alpha` whose twisted algebra has a block
  `M_n` with `n>=2`, `R~(A_{G,alpha}) > |G|` and `A_{G,alpha} \not<~
  <|G|>_3`, while `<|G|>_3 <~ A_{G,alpha}` always holds. The pair is a
  connected balanced matched-spectrum pair with distinct asymptotic
  restriction classes.

Since `omega=2` versus `omega>2` is open (`2 <= omega < 2.371339`, WZ25
p. 59/60 quote), **no unconditional distinct asymptotic restriction class is
claimed**. The equivalence is a rigorous scoped obstruction: any proof of a
separation in this family proves `omega>2`, and `omega=2` would collapse all
these tensors to the trivial diagonal.

---

## 8. Order-8 chain, single-copy ranks, and the single-copy/asymptotic gap

**Order-8 family.** All three tensors are connected, balanced, concise with
flat profile `[8,8,8]` (Theorem 2):
- `C^8 = A_{F_2^3,trivial}` (blocks `1^8`), exact rank 8, `Q~=8`, `R~=8`;
- `C^4+M_2 = A_{D_4,trivial}` (blocks `1,1,1,1,2`), exact rank 11, `Q~=8`,
  `R~=4+2^omega`;
- `M_2^{oplus 2} = A_{F_2^3,k=1}` (blocks `2,2`), exact rank 14, `Q~=8`,
  `R~=2*2^omega`.

Unconditional asymptotic restrictions:
`C^8 <~ C^4+M_2 <~ M_2^{oplus 2}` because for every spectral point `xi`,
`xi(M_2) >= Q~(M_2)=4`, giving
`8 <= 4+xi(M_2) <= 2 xi(M_2)`. All reverse directions are equivalent to
`omega=2` (`4+R~(M_2)<=8`, `2R~(M_2)<=8`, or `2R~(M_2)<=4+R~(M_2)` are each
`2^omega<=4`). Under `omega>2`, the `R~` values are strictly increasing and
the three tensors lie in three distinct asymptotic classes; under `omega=2`
all three are asymptotically equivalent to `<8>_3`.

**Single-copy ranks.** Strassen 1969 gives `R(MM_2)<=7`; Winograd 1971 gives
`R(MM_2)>=7`, so `R(MM_2)=7` exact (the 7-term decomposition is verified
exactly in `core.strassen_7_term_check`, reconstructing all 8 support terms).
Alder–Strassen `R(A) >= 2 dim A - t(A)` (`t` = number of simple blocks) gives:
- `C^d`: `2d-d=d` exact (Fourier);
- `C^a + M_2^{oplus b}` (`dim=a+4b`, `t=a+b`): lower `2a+8b-a-b=a+7b`,
  upper `a*1+b*7=a+7b` exact; so `R(A)=a+7b` and `R(A)-dim=3b>0` for `b>=1`;
- `M_2^{oplus 4}` exact `28`; `C^4+M_2` exact `11`; `M_2^2` exact `14`;
- `M_3`: `17 <= R(M_3) <= 27` (Alder–Strassen lower; naive `3^3` upper);
- `M_4`: `31 <= R(M_4) <= 49` (Alder–Strassen lower; `M_4~=M_2⊗M_2`,
  `7^2=49` upper).

Thus **single-copy rank separates every noncommutative `C/M_2`-block algebra
from the trivial `<dim>` unconditionally** (`a+7b>a+4b`), while exact
asymptotic-subrank `Q~=|G|` is blind and asymptotic-rank/restriction
separation is equivalent to the open `omega>2`. This is the central
single-copy versus asymptotic/restriction distinction preserved by the lane.

---

## 9. Conditional moment-polytope ledger (VBCLNWZ25 Theorem 1.4)

Let `U_c = <c>_3 = sum_{i=1}^c e_i⊗e_i⊗e_i` and `M_n = MM_n`. For
`n=2,3,4`, `c=n^2=4,9,16` satisfies `n^2-n+1 < c <= n^2` (4>3, 9>7, 16>13).
The pairs `(U_c, M_n)` are connected balanced matched-spectrum tensors with
flat profile `[c,c,c]`; they correspond via exact Wedderburn GL types to group
tensors:
- `n=2`: `A_{F_2^2,trivial}` (`C^4 ~ U_4`) vs `A_{F_2^2,Pauli}` (`M_2`);
- `n=3`: `A_{Z_3^2,trivial}` (`C^9 ~ U_9`) vs `A_{Z_3^2,nondeg}` (`M_3`);
- `n=4`: `A_{F_2^4,trivial}` (`C^{16} ~ U_{16}`) vs `A_{F_2^4,k=2}` (`M_4`).

The points `p_c = (u_2 | u_{c-1} | u_c)` (padded to length `c`, exact rational
coordinates recorded by `core.uniform_point_ranks`) satisfy, by
arXiv:2503.22633v1 Theorem 1.4:
`p_c in Delta(U_c)` and `p_c notin Delta(M_n)` for every `c in
(n^2-n+1, n^2]`.
For `c=4` the membership side is independently certified here by an exact
6-term rational squared-weight tensor (`core.p4_weighted_certificate`):
keys/squared weights `(000):1/4, (011):1/6, (101):1/12, (022):1/12,
(112):1/6, (123):1/4`; weights sum to 1, all rest-fibres are unique so the
reduced Gram matrices are exactly diagonal with diagonals
`(1/2,1/2,0,0)`, `(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`. Using the cited
equality `Delta(U_4)=Delta(full)` gives `p_4 in Delta(U_4)`. For `c=9,16`,
membership in `Delta(U_c)` is part of the cited Theorem 1.4 (full-polytope
equality `Delta(U_c)=Delta(full)` is open for `c>4` and is not used).

**Conditional single-copy restriction separation.** For each pair:
- `R(U_c)=c=n^2`, while `R(M_n)>=7,17,31>n^2` (Alder–Strassen exact/lower
  windows), so `M_n \not<= U_c` by rank monotonicity.
- If `U_c <= M_n`, then `Delta(U_c) subseteq Delta(M_n)` by
  restriction/orbit-closure monotonicity (also Proposition 2.7 degeneration
  statement), contradicting `p_c in Delta(U_c) \ Delta(M_n)`.
Hence `U_c` and `M_n` are single-copy restriction-incomparable conditional on
Theorem 1.4.

**No asymptotic conclusion.** arXiv:2503.22633v1 Theorem 1.9 and Example 4.4
show that `Delta` inclusion is **not monotone under asymptotic restriction**
(`U_{m^2} <~ M_m` while `p_{m^2}` lies in `Delta(U_{m^2})` and not in
`Delta(M_m)`). Thus the moment-polytope difference is a single-copy geometric
separation only; it does not yield asymptotic restriction classes. Also
`p_c notin Delta(M_n)` is conditional on the unrefereed v1 preprint; no
independent proof for `p_9,p_16` is supplied.

---

## 10. Spectral-point obstruction on flat matched pairs

For `T_{G,alpha}` the complete labelled profile is flat
`[d,d,d^2,d,d^2,d,d]` (Theorem 2) for every `G,alpha` of order `d`.

- Standard CVZ quantum functionals use probability weights `theta` over the
  `k` parties and `E_theta = sup_{filters} sum_i theta_i H(rho_i)`. For
  `T_{G,alpha}`, all four one-party marginals are flat rank `d`, so every
  standard `F_theta = 2^{E_theta} = d` (here `d=4` for both `T_{F_2^2,triv}`
  and `T_{F_2^2,Pauli}`). In particular standard quantum functionals are blind
  to the cocycle.
- Grouped quantum functionals (viewing a 2-party block `B` as one factor, with
  the remaining two singleton parties) are flat 3-party tensors with cut ranks
  `(r_B, d, d)`, where `r_B` is the original `2|2` cut rank (`4` or `16` for
  `d=4`). Every grouped quantum functional is therefore rank-determined:
  `F_theta = r_B^{theta_grouped} d^{theta_other1+theta_other2}`. All six
  groupings agree between matched profiles.
- Support functionals equal quantum functionals over `C` (SDW26), and edge
  support functionals (ALP26) are spectral points determined by matrix
  multiplication behaviour / support; on these all-cuts-flat tensors they take
  rank-determined equal values. Gauge points are cut ranks.
- Exact class-K log2 rank sums for profile `[d,d,d^2,d,d^2,d,d]` (five cuts
  rank `d`, two cuts rank `d^2`): uniform over 7 bipartitions
  `(5 log_2 d + 4 log_2 d)/7 = 9/7 log_2 d` (`18/7` for `d=4`, `27/7` for
  `d=8`); uniform over the three `2|2` cuts `(log d + 4 log d)/3 = 5/3 log_2 d`
  (`10/3`, `5`); uniform over four singletons `log_2 d` (`2`, `3`).
- No exotic universal spectral point value is constructed; ALP26 Proposition
  1.9 proves abstract existence of higher-mode (`>=4`-mode) spectral points
  beyond quantum functionals with no explicit values on these tensors. Absence
  of a constructed separator is a scoped no-go over the known constructive
  families, not over all spectral points.

---

## 11. Family enlargement: exact matched non-flat balanced 4-party pair

Outside the group-basis cocycle family, consider the function-lift tensors
`T(phi,s) = sum_{a,b in F_2^2} s(a,b) |a,b,a+b,phi(a,b)>`, support 16 with
`+-1` amplitudes. Two exact instances (`core.PHI_M0/SIGNS_M0`,
`core.PHI_M1/SIGNS_M1`) have:

- **identical complete labelled spectra** on all 7 canonical cuts:
  singleton and triple-party cuts rank 4 flat with exact diagonal Gram `4^4`;
  all three `2|2` cuts rank 12 non-flat with exact diagonal Gram spectrum
  `2^4,1^8` (normalised eigenvalues `1/8` four times, `1/16` eight times);
- **balanced, concise and connected** (singleton ranks 4 = local dimensions;
  all cuts rank >1);
- **different exact partial-transpose ranks** of `rho_{01}^{T_1}`: `14` vs
  `12` (exact rational Gaussian elimination on the 16×16 partial transpose).

Hence the pair is non-LU; balanced 1-uniform rigidity (if all single-party
reductions are maximally mixed and `S=(x_i A_i)T` with invertible `A_i`, then
`A_i A_i^dag = c_i I`, so polar decomposition forces `A_i` to be scalar times
unitary) upgrades non-LU to non-GL and single-copy restriction
incomparability. This is a genuine connected balanced matched-spectrum pair
with non-flat `2|2` cuts.

**Honest scope.** No asymptotic restriction or spectral-point separation is
certified for this pair. Its `2|2` cuts are non-flat, so the profile alone does
not determine grouped/upper quantum functionals; computing their exact values
(rational/algebraic suprema over local filters) remains open. The example
shows that balanced non-flat matched pairs exist in a larger family, but the
lane does not promote numerical exploration or an unevaluated orbit supremum
to a separation claim.

---

## 12. Four-party group-basis tensors: no rank/asymptotic-rank separation

For `T_{G,alpha}` (duplicated output), support size `d^2` and crossing
flattening rank `d^2` coincide, so
`R(T_{G,alpha}) = border-rank(T_{G,alpha}) = R~(T_{G,alpha}) = d^2` exactly
(same argument for every power `T_{G,alpha}^{tensor n} = T_{G^n,alpha^{tensor n}}`,
support and crossing rank `d^{2n}`). Thus this 4-party family cannot supply a
rank or asymptotic-rank separation; its exact profile is blind to `G` and
`alpha` (Theorem 2). The associated 3-party algebra tensor `A_{G,alpha}` is a
grouping/linear image of `T_{G,alpha}`, not a 4-party restriction, and its
asymptotic rank theorem (Theorem R) is kept separate. Exact `Q~` of the
4-party `T_{G,alpha}` is not computed here and remains open (only flattening
rank upper bound `Q~ <= d^2` and sibling monomial lower bounds are available).

---

## 13. Open ledger and residual risks

**Open problems.**
1. `omega=2` or `omega>2`? (`2 <= omega < 2.371339`; open; equivalent to
   strictness of all noncommutative-block separations in Theorem E.)
2. Exact `R(M_3)` in `[17,27]` and `R(M_4)` in `[31,49]`.
3. Exact coherent `Q~` of the 4-party `T_{G,alpha}` tensors.
4. Independent proof of `p_c notin Delta(M_n)` (beyond unrefereed
   arXiv:2503.22633v1 Theorem 1.4), especially for `c=9,16`.
5. Explicit exotic universal spectral point values on matched flat or non-flat
   pairs (ALP26 gives abstract existence only).
6. Asymptotic/grouped spectral status of the exact non-flat pair `m0,m1`.
7. General nonabelian twisted group cocycle classification beyond the declared
   small groups; the general Wedderburn formulas for `Q~,R~` are symbolic.

**Residual risks.**
- External theorems (Strassen 1969/1987/1988, Alder–Strassen 1981, Winograd
  1971, WZ25, VBCLNWZ25, SDW26, ALP26, CVZ17, Gordienko–Schnabel 2017) are
  cited, not reproved; only exact statements and small consequences are used.
- VBCLNWZ25 is an unrefereed arXiv v1 preprint; all moment-polytope
  non-membership and conditional restriction claims depend on it.
- WZ25 theorem quotes are ASCII-normalised/hashed provenance snippets; the
  base-2 logarithm in Lemma 4.14 is normalized in the ASCII quote.
- Winograd 1971 and Alder–Strassen 1981 metadata are carried from committed
  sibling notes rather than re-fetched; Strassen 1987 metadata is from a
  search result and WZ25 reference list.
- SDW26 and ALP26 are 2026 preprints/FOCS accepted papers; ALP26 Proposition
  1.9 is context only.
- Symbolic statements for all finite groups rely on standard semisimple
  Wedderburn theory; finite computational certificates cover only the declared
  groups (orders 4,8,9,16) and cocycles.
- The function-lift pair `m0,m1` is outside the group-basis cocycle family;
  exact profile/PT certificates are finite facts and no asymptotic separation
  is claimed.
- No priority/novelty over cited literature or committed sibling lanes; no
  graph/quantum/SR/physics or completed-theory claim.

---

## 14. Primary sources with exact versions, URLs, theorem labels

All fetched before lane edits (except carried metadata explicitly flagged);
full metadata and ASCII-normalised snippet SHA-256 hashes in
`data/results.json["checks"]["sources_and_provenance"]["primary_sources"]`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018); J. Amer.
   Math. Soc. 36(1) (2023) 31–79; DOI `10.1090/jams/996`; fetched
   `my0y61ylsoy7sg`, `my0ym3oqwxi21j`, `my0ysxhqw3c502`. Used: Sec. 1.1–1.2
   restriction/asymptotic spectra/spectral points, Theorem 1.1 spectral
   theorem, Sec. 3 quantum functionals `F_theta=2^{E_theta}` and universality,
   `Q~=min`, `R~=max`, extended bipartition/grouped variants.
2. **WZ25** — A. Wigderson, J. Zuiddam, *Asymptotic spectra: theory,
   applications and extensions*, Bull. Amer. Math. Soc. DOI
   `10.1090/bull/1880` (2026), author PDF dated August 5, 2025, fetched
   `my0yqox7tiffeh`. Used: Theorem 4.22 (`Q~(MM_m)=m^2`, Strassen [Str87]);
   Theorem 4.13 direct sum theorem for asymptotic rank (Strassen [Str88]);
   Lemma 4.14 (`phi(MM_m)=phi(MM_2)^{log_2 m}`); Theorem 3.22 duality for
   asymptotic preorder; omega bounds `2 <= omega < 2.371339` and open
   `omega=2` versus `omega>2` (pp. 59–60).
3. **Strassen 1987** — V. Strassen, *Relative bilinear complexity and matrix
   multiplication*, J. reine angew. Math. 375/376 (1987) 406–443, EUDML
   <https://eudml.org/doc/152921>. Used via WZ25 Theorem 4.22 for
   `Q~(MM_m)=m^2`; metadata from `my0ym3s4xw81yg`.
4. **Strassen 1988** — V. Strassen, *The asymptotic spectrum of tensors*,
   J. reine angew. Math. 384 (1988) 102–152, DOI
   `10.1515/crll.1988.384.102`. Used for asymptotic spectrum, `R~(MM_2)=2^omega`,
   direct sum theorem.
5. **Strassen 1969** — V. Strassen, *Gaussian elimination is not optimal*,
   Numer. Math. 13 (1969) 354–356, DOI `10.1007/BF02165411`. Used:
   `R(MM_2)<=7` (explicit 7-term decomposition verified here).
6. **Winograd 1971** — S. Winograd, *On multiplication of 2 x 2 matrices*,
   Linear Algebra Appl. 4 (1971) 381–388, DOI `10.1016/0024-3795(71)90009-7`.
   Used: `R(MM_2)>=7`; metadata carried from committed notes.
7. **Alder–Strassen 1981** — A. Alder, V. Strassen, *On the algorithmic
   complexity of associative algebras*, Theoret. Comput. Sci. 15(2) (1981)
   201–211, DOI `10.1016/0304-3975(81)90070-0`. Used:
   `R(A) >= 2 dim A - t(A)`; metadata carried.
8. **VBCLNWZ25** — M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter,
   J. Zuiddam, *The moment polytope of matrix multiplication is not maximal*,
   arXiv:2503.22633v1 (28 Mar 2025), unrefereed v1 preprint, fetched
   `my0y61ud52pwtn`, `my0y64ll6xehnf`. Used: Definition 1.1, Theorem 1.4
   (`p_c in Delta(U_c)` and `p_c notin Delta(M_n)`), Theorem 1.9/Example 4.4
   (asymptotic restriction does not imply moment polytope inclusion),
   Proposition 2.7 (degeneration monotonicity), `Delta(U_4)=Delta(full)`.
9. **SDW26** — K. Sakabe, M. L. Doğan, M. Walter, *Strassen's support
   functionals coincide with the quantum functionals*, arXiv:2601.21553v2
   (2 Oct 2026), accepted FOCS 2026, fetched `my0y61pktrblul`. Used: support
   functionals equal quantum functionals over `C`.
10. **ALP26** — J. Alman, B. Li, K. Pratt, *The edge of the asymptotic
    spectrum of tensors*, arXiv:2604.01386v2 (27 Sep 2026), to appear FOCS
    2026, fetched `my0y7mfc6qsqeg`, `my0y7pm4xyvch4`. Used: edge support
    functionals as spectral points, Proposition 1.9 abstract higher-mode
    spectral points beyond quantum functionals (context only).
11. **Gordienko–Schnabel 2017** — A. Gordienko, O. Schnabel, *On weak
    equivalences of gradings*, arXiv:1704.07170v2 (11 May 2018); J. Algebra
    501 (2018) 435–495; DOI `10.1016/j.jalgebra.2018.01.009`, fetched
    `my0ystfj6zui2p`. Used: Sec. 2.1 normalised 2-cocycle and twisted group
    algebra definitions (background; all decompositions verified directly).
12. **Committed Round-17/18 sibling lanes read as committed text only (no
    imports):** `round18_algebraic_sep` (universal profiles, PT formula,
    Alder–Strassen windows, class-K log sums); `round18_gauge_reformulation`
    and `round18_moment_spectral` (gauge/moment polytope definitions, p4
    certificate, `Delta_4/M_2` context, `omega` equivalence); committed
    round17 notes (balanced rigidity lemma, `T_{G,alpha}` flat profiles).

---

## 15. Deterministic reproduction and test coverage

`python3 -m experiments.round18_algebraic_asymptotic.run_all` writes
`data/results.json` (canonical sorted JSON, no floats/Fraction text) and
`manifest.json` (SHA-256 of `results.json` and all owned source/test files).
`tests/test_round18_algebraic_asymptotic.py` checks:

- schema/prefix/owner/round/lane and manifest hashes against committed files;
- deterministic rebuild equality with committed `results.json`;
- claim ledger (9 columns, 16 claims, allowed statuses, prefix/owner/round);
- AST hygiene: no float/complex literals, no forbidden imports (numpy, scipy,
  random, time, torch, etc.), no sibling-lane imports, no `Fraction(` in
  results JSON;
- all 11 section checks pass (`summary.all_checks_passed`), including
  independent exact recomputation of flat profiles and balance/connectivity
  for all declared groups, tensor-power support closure, associativity/centre/
  explicit Wedderburn representations, Strassen 7-term decomposition,
  Alder–Strassen windows and exact ranks, `Q~` and `R~` formulas and omega
  comparisons, equivalence criteria, `p_4` rational certificate and
  moment-point coordinates, grouped quantum-functional rank table, exact
  matched non-flat profile/PT ranks `14/12`, and source/startup provenance.

Bounded exact computations are finite certificates only; every asymptotic
claim is either proved symbolically from exact statements in these notes or
cited with exact version/theorem label, and every moment/omega item is marked
conditional or open.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

For the non-flat matched pair m0,m1, PT ranks 14 vs12 prove non-LU, but the claimed non-GL/incomparability via balanced 1-uniform rigidity is withdrawn because that lemma is refuted by GHZ_3/GHZ_4 stabilizers (R18AR-04). Non-GL/incomparability for this non-group pair remain open.
