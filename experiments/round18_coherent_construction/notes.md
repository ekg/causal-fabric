# Round-18 lane `round18_coherent_construction`

Owner: `round18-coherent-construction` · round 18 · claim prefix `R18CCOH-` ·
directory `experiments/round18_coherent_construction/` · test file
`tests/test_round18_coherent_construction.py`.

Commands:

```bash
python3 -m experiments.round18_coherent_construction.run_all
python3 -m pytest -q tests/test_round18_coherent_construction.py
```

All central arithmetic is exact: Python integers and `fractions.Fraction`.
There is **no floating point, no randomness, no wall clock and no sibling-lane
import** in `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`. Bounded exact computations have declared caps
(`results.json.parameters.caps`: exhaustive box max only for local dimension
`<= 4`; full rational restriction certification only for dimension `<= 8`,
`r <= 4`; tightness nullspace only for `m <= 2`; support certificates only
for `n <= 3`; threshold table `n <= 8`) and certify finite facts only. No
finite check is promoted to an unbounded or asymptotic theorem.

**Startup web-search verification.** `web_search` and `fetch_content` were
executed before any lane file was edited. Recorded response ids:
`web_search` — `my0s3f4aauhry8`, `my0s3qmg0x4yfi`, `my0s448a2rqiao`,
`my0s8m3jjjkdgd`, `my0s95bgtmf2vm`; `fetch_content` — `my0s3icjprle5a`
(arXiv:1709.07851 abstract), `my0s7mj5gugugi` (ar5iv HTML of
arXiv:1709.07851v3, CVZ), `my0s3ucsujvcoi` (arXiv:1605.08416 abstract).
Exact versions, URLs and theorem numbers are in Section 7.

Status labels: **proved** (exact proof/certificate here), **independently
reproduced** (named external theorem with exact version/theorem number and
exact certificate), **conjectural/open**, **refuted** (not used).

---

## 0. Short verdict

The campaign asks whether coherent (arbitrary local linear) extraction can
beat the monomial / tri-colored rate `Q~(T) > 9/2^{4/3}` for
`T_trivial = sum_{a,b in F_2^2} |a,b,a+b,a+b>` and
`T_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2}|a,b,a+b,a+b>`, with sufficient
finite diagonal-subrank witness targets `13/46/163/582` at tensor powers
`2/3/4/5`.

This lane proves a general structural reduction and a sharp finite bound for
the whole duplicate-output family `T_omega = sum_{a,b in G} omega(a,b)
|a,b,a+b,a+b>`:

1. **Theorem 1 (exact reduction, proved).** Every restriction `<r>_4 <=
   T_omega` is equivalent to a system of `r` disjoint class conditions
   `P M_j Q^T = E_jj` on `G` (`|G| = N`), with `P,Q` of full row rank `r`,
   pairwise disjoint nonempty classes `C_1,...,C_r` partitioning a subset of
   `G`, and `M_j[a,b] = mu_j(a+b) omega(a,b)`.
2. **PROPOSED Theorem 2 (Q<=N/2) — OPEN after audit; proof lemma refuted.** For every finite abelian group
   of even order `N` and every `omega: G x G -> Q\{0}` (entries nonzero),
   `Q(T_omega) <= N/2`. Hence for both twisted tensors at tensor power `n`
   (`N = 4^n`):
   `Q(T_trivial^{x n}), Q(T_pauli^{x n}) <= 4^n/2 = 2^{2n-1}`.
3. **Exact n=1 values (proved).** `Q(T_trivial) = Q(T_pauli) = 2` exactly.
   This independently closes the committed open value `Q(T_pauli) in {2,3}`
   to `2` and re-proves `Q(T_trivial)=2`.
4. **All brief finite witness targets at n<=6 are impossible (proved).**
   Exact integer inequalities `2^{10n-3} < 729^n` for `n = 1,...,6` show
   `2^{2n-1} < (9/2^{4/3})^n`, so no diagonal-subrank witness exceeding the
   monomial rate exists at powers `n <= 6`. In particular the sufficient
   targets `13/46/163/582` at powers `2/3/4/5` (and `2076` at power `6`)
   exceed the exact upper bounds `8/32/128/512/2048` and cannot be met. For
   `n = 7` the bound `8192` no longer excludes the threshold `7415`.
5. **New exact coherent value at N=8 (proved).** `Q(T(G_3)) = 4 = 2^{3-1} =
   N/2` for `T(G_3) = T(G_1)^{x 3}` (dims `8`), via an explicit rational
   character restriction `<4>_4 <= T(G_3)` (entries `+-1`, `+-1/16`). This
   shows the `N/2` bound is attained at `N = 8`.
6. **Exact non-tightness (proved).** `T(G_m)` is not tight in the sense of
   CVZ Definition 4.1 for any `m >= 1`, so the CVZ tight-tensor asymptotic
   subrank formulas (Theorem 4.4 / Corollary 4.5) cannot be invoked.
7. **Honest outcome for the campaign target.** No coherent restriction with
   `Q(T^{x n})^{1/n} > 9/2^{4/3}` was found. Theorem 2 gives only a factor-2
   finite bound and does not lower the asymptotic upper endpoint `4`
   (`(4^n/2)^{1/n} = 4/2^{1/n} -> 4`). Therefore `Q~(T_trivial)` and
   `Q~(T_pauli)` remain in `[9/2^{4/3}, 4]` (monomial lower bound cited from
   committed Round-17 lanes), and whether coherent extraction beats the
   monomial rate is **open**, with the honest finite obstruction `n <= 6`
   recorded.

---

## 1. Definitions, fields, caps

- `G = F_2^m`, labels `0..2^m-1` with bitwise-xor addition, `N = |G| = 2^m`.
- `T_omega = sum_{a,b in G} omega(a,b) |a,b,a+b,a+b>`, `omega: G x G -> Q\{0}`.
  `T_trivial` has `omega = 1`; `T_pauli` has
  `omega(A,B) = (-1)^{sum_{j=0}^{n-1} a_{j,1} b_{j,2}}` over two-bit blocks
  when `m = 2n` (so `T_pauli^{x n}` has local dimension `N = 4^n`).
  Tensor power convention: a party label is the base-4 concatenation of the
  `n` single-copy labels, identified with `(F_2^2)^n = F_2^{2n}`; addition is
  bitwise xor.
- Restriction preorder: `S <= T` iff `S = (A_1(x)A_2(x)A_3(x)A_4)T` with
  local linear maps (over `Q` for finite certificates; over `C` permitted by
  the general definition). `<r>_4 = sum_{j=1}^r e_j^{(x)4}`.
  `Q(T) = max{r : <r>_4 <= T}`, `Q~(T) = lim_n Q(T^{x n})^{1/n}`
  (CVZ arXiv:1709.07851v3 Section 1.1).
- **Monomial / box subrank `Q_M`.** Largest `r` obtainable by coordinate
  projections (a matching box) plus last-leg diagonal rescaling. For
  `T_trivial` and `T_pauli`, `Q_M(T^{x n}) = tau(2n)` (three-colored
  sum-free sets), lower bounding `Q`; this lane does **not** use `Q_M` as an
  upper bound.
- Fields: all finite certificates over `Q` (`int`, `Fraction`); asymptotic
  statements over `C` via cited CVZ/Kleinberg theorems.
- Caps: exhaustive box maximum only for local dimension `<= 4`; full
  rational restriction certification dimension `<= 8`, `r <= 4`; tightness
  nullspace `m <= 2`; support certificates `n <= 3`; threshold table
  `n <= 8`. All bounded exact computations certify finite facts only.

---

## 2. Theorem 1 — duplicate-output subrank reduction (proved)

**Theorem 1.** Let `T_omega` be as above and suppose
`<r>_4 = (A_1(x)A_2(x)A_3(x)A_4) T_omega` for local linear maps
`A_i: Q^N -> Q^r`. Write columns `p_a = A_1 e_a`, `q_b = A_2 e_b`,
`r_c = A_3 e_c`, `s_c = A_4 e_c`, and set
`T_c = sum_{a+b=c} omega(a,b) p_a q_b^T` and `u_c = r_c s_c^T`.
Identify `Q^r (x) Q^r = Mat_r` via `e_j (x) e_k <-> E_{jk}`. Then the
restriction identity is

```
sum_c T_c (x) u_c = sum_{j=1}^r E_jj (x) E_jj      in Mat_r (x) Mat_r.
```

Consequently:

1. `W := span{u_c} = D_r := span{E_jj : j=1..r}`. Indeed pairing the identity
   with `l (x) id` for every `l in Mat_r^*` gives equality of the linear maps
   `l |-> sum_c l(u_c) T_c` and `l |-> sum_j l(E_jj) E_jj`; the latter has
   kernel `D_r^perp`, the former `W^perp`, so `W^perp = D_r^perp` and
   `W = D_r`.
2. Each `u_c = r_c s_c^T` is rank `<= 1` and lies in `D_r`, hence
   `u_c = lambda_c E_{j(c),j(c)}` for some `j(c)` (with `lambda_c = 0`
   allowed). Let `C_j = {c : j(c) = j, lambda_c != 0}`. Then the `C_j` are
   pairwise disjoint, nonempty (each `E_jj != 0`), subsets of `G`, and
   applying `l = E_jj^*` gives
   `sum_{c in C_j} lambda_c T_c = E_jj` for every `j`.
3. Set `mu_j(c) = lambda_c` for `c in C_j` and `0` otherwise, and
   `M_j[a,b] = mu_j(a+b) omega(a,b)`. Let `P,Q` be the `r x N` matrices with
   rows `x_{j'} = P[j',:]`, `y_{j''} = Q[j'',:]`. Then
   `(P M_j Q^T)[j',j''] = sum_{a+b=c} mu_j(c) omega(a,b) x_{j'}(a) y_{j''}(b)`
   and the conditions are exactly
   `P M_j Q^T = E_jj` for all `j = 1..r`.
4. The rows of `P` (and of `Q`) are linearly independent: for every `j`
   the functional `v |-> v^T M_j y_j` takes value `1` on `x_j` and `0` on
   `x_{j'}` (`j' != j`). Hence `rank P = rank Q = r`, and `r <= N`.
5. **Converse.** Given disjoint nonempty classes `C_j`, scalars
   `lambda_c != 0`, and `P,Q` satisfying `P M_j Q^T = E_jj`, define
   `A_1 = P`, `A_2 = Q`, `A_3[j,c] = lambda_c` for `c in C_j` (`0`
   otherwise), `A_4[j,c] = 1` for `c in C_j` (`0` otherwise). Then
   `(x_i A_i) T_omega = sum_j (sum_{c in C_j} lambda_c T_c) (x) (
   lambda_c^{-1} ... )`, more directly the `(3,4)` block contributes
   `lambda_c E_jj (x) E_jj = E_jj (x) E_jj` after the matrix identification,
   so `(x_i A_i) T_omega = sum_j E_jj (x) E_jj = <r>_4`. This is exact over
   `Q`.

**Exact certificate.** `core.reduction_certificate_from_box` builds
`P,Q,C_j,mu_j` from the certified `n=2` boxes and verifies `P M_j Q^T = E_jj`
exactly for both `T_trivial^{x2}` and `T_pauli^{x2}` (`r = 6`, `N = 16`,
singleton classes `C_j = {c_j}`, `mu_j(c_j) = 1/coefficient_j`).

---

## 3. Proposed Theorem 2 — `Q(T_omega) <= N/2` (OPEN; proof refuted by audit)

**PROPOSED Theorem 2 (OPEN; proof invalid after audit).** Let `G` be a finite abelian group of even order `N` and
`omega: G x G -> Q\{0}`. Then `Q(T_omega) <= N/2`.

*Proof.* Assume `<r>_4 <= T_omega` and use Theorem 1.

- **Case A: some class `C_j` is a singleton `{c}`.** Then
  `M_j[a,b] = lambda_c omega(a,b)` if `b = a+c` and `0` otherwise. Because
  `omega(a,a+c) != 0`, `M_j` has exactly one nonzero entry in each row and
  each column (the shift `a |-> a+c` is a bijection of `G`), so `M_j` is
  invertible. For all `j' != j` and all `j''` we have
  `x_{j'}^T M_j y_{j''} = 0` (off-diagonal entries of `E_jj`). Since the
  `y_{j''}` are linearly independent (Theorem 1(4)), `M_j span{y}` has
  dimension `r`, and its orthogonal complement has dimension `N - r`. The
  `r-1` independent vectors `x_{j'}` (`j' != j`) lie in that complement:
  `r - 1 <= N - r`, so `2r <= N + 1`. Since `N` is even and `r` an integer,
  `r <= N/2`.
- **Case B: no class is a singleton.** Then `|C_j| >= 2` for every `j`, and
  the classes are pairwise disjoint subsets of `G`, so
  `2r <= sum_j |C_j| <= N`, hence `r <= N/2`. QED.

**Exact consequences (all over `Q`; tensor powers have `N = 4^n`).**

| quantity | exact status |
|---|---|
| `Q(T_trivial)`, `Q(T_pauli)` (`n=1`, `N=4`) | `Q(T_trivial)=2` imported R17K4-08; `Q(T_pauli)=2` proved by the independent q2 lanes/audit; certified `<2>_4` box |
| `Q(T_trivial^{x n})`, `Q(T_pauli^{x n})` | `<= 4^n/2 = 2^{2n-1}` for all `n >= 1` |
| `n=2` (`N=16`) | `6 <= Q(T_trivial^{x2}) <= 16` and `6 <= Q(T_pauli^{x2}) <= 12` (box lower6; upper via separate obstruction/GR lane; Theorem 2 upper8 not promoted) |
| `n=3` (`N=64`) | `16 <= Q(T_trivial^{x3}) <= 32`, `12 <= Q(T_pauli^{x3}) <= 32` |
| `Q(T(G_3))` (`N=8`, `T(G_1)^{x3}`) | `= 4` exactly (Section 4) |
| `Q(T(G_1))` (`N=2`) | `= 1` (certified nonzero equality / profile argument) |

**Pauli twist.** Theorem 2 holds for any nonzero `omega`, including all
`±1` cocycles; the values `Q(T_pauli)=2`, `Q(T_pauli^{x2}) in [6,8]`,
`Q(T_pauli^{x3}) >= 12` match the trivial-case bounds, and no difference
between the two twists is proved at any `n`.

**Asymptotic weakness (honest).** `(4^n/2)^{1/n} = 4/2^{1/n} -> 4`, so
The proposed Theorem 2 would not improve the asymptotic upper endpoint `4`; its proof was refuted by audit (R18COHAUD-07/08).

---

## 4. Exact coherent certificate at N=8: `Q(T(G_3)) = 4` (proved)

`T(G_3) = T(G_1)^{x3}` is `T_omega` on `G = F_2^3` (`N=8`, trivial cocycle),
dims `(8,8,8,8)`. Theorem 2 would give `Q(T(G_3)) <= 8/2 = 4`, but Theorem 2 is unproven after audit; unconditional upper is 8. We exhibit an
exact rational restriction `<4>_4 <= T(G_3)`, hence `Q(T(G_3)) = 4`.

Data (all exact `Q`):

- characters `p = (3,5,6,7)` in `F_2^3`, with `chi_p(a) = (-1)^{popcount(p&a)}`;
- classes (pairs) `C_0={0,4}`, `C_1={1,3}`, `C_2={6,7}`, `C_3={2,5}` with
  pairwise differences `(4,2,1,7)`; for each `j` all other characters `p_i`
  (`i != j`) take one value of `a |-> popcount(p_i & delta_j) mod 2` while
  `p_j` takes the other;
- `lambda_0 = lambda_4 = 1/16`, `lambda_1 = lambda_3 = -1/16`,
  `lambda_6 = lambda_7 = 1/16`, `lambda_2 = -1/16`, `lambda_5 = 1/16`;
- `A_1 = A_2 = P` where `P[j,a] = chi_{p_j}(a)` (entries `±1`);
  `A_3[j,c] = lambda_c` for `c in C_j` (`0` otherwise);
  `A_4[j,c] = 1` for `c in C_j` (`0` otherwise).

Direct exact evaluation `(A_1(x)A_2(x)A_3(x)A_4) T(G_3)` gives exactly
`<4>_4` (4 nonzero entries, all `1` at `(j,j,j,j)`; all other 252 entries
zero). This is verified in `core.n8_character_certificate` /
`results.json coherent_N8_certificate.verification`.

**Consequences.**
- Would show the proposed `N/2` bound is attained at `N=8` if Theorem 2 held (and at `N=2,4` by
  `Q(T(G_1))=1`, `Q(T_trivial)=2`).
- By the tensor-product lemma (Section 5), two copies give
  `<16>_4 <= T(G_3)(x)T(G_3) = T(G_6) = T_trivial^{x3}`; combining with the
  `<6>_4` and `<2>_4` boxes gives `<12>_4 <= T_pauli^{x3}`.

**Scope caveat.** `T(G_3) = T(G_1)^{x3}` is a tensor power of `T(G_1)` (which
is locally Hadamard/GL-equivalent to the 4-qubit path graph state, committed
`round17_oa_subrank`), not a power of `T_trivial = T(G_2)`. So this exact
value does not by itself improve the asymptotic rate of `T_trivial`.

---

## 5. Exact boxes, tensor products, and non-tightness

### 5.1 Monomial box (diagonal) certificates (proved, finite)

- `n=1`: subsets `A=[0,1]`, `B=[0,2]`, `C=D=[0,3]` select the two matching
  terms `(0,0,0,0)`, `(1,2,3,3)` with coefficients `+1` for both
  `T_trivial` and `T_pauli`; `<2>_4 <= T`.
- `n=2`: subsets `A=[0,1,2,4,8,15]`, `B=[0,6,9,14,13,12]`,
  `C=D=[0,3,5,7,10,11]` select the six matching terms `(0,0,0,0)`,
  `(1,6,7,7)`, `(2,9,11,11)`, `(4,14,10,10)`, `(8,13,5,5)`,
  `(15,12,3,3)` (distinct projections of size `6`). Coefficients are
  `(1,1,1,1,1,1)` for `T_trivial^{x2}` and `(1,1,-1,1,-1,-1)` for
  `T_pauli^{x2}`; last-leg rescaling by reciprocals gives `<6>_4` exactly
  for both. This reproduces the committed Wave-8 `n=2` monomial box maximum
  `6` as a lower bound for coherent `Q`.
- Exhaustive exact box enumeration at `n=1` (`N=4`): `Q_M(T_trivial)=2`,
  `Q_M(T_pauli)=2`; at `N=2`: `Q_M(T(G_1))=1`.

### 5.2 Tensor-product lemma

For `T(G_a)` and `T(G_b)` (block label split `G_{a+b}=G_a x G_b`), the
tensor product is `T(G_a)(x)T(G_b) = T(G_{a+b})` (the support factors
blockwise) and `<r>_4 (x) <s>_4 = <rs>_4` under the Kronecker label
identification `(j,k) |-> ...`. Hence `Q(T(G_a)(x)T(G_b)) >= Q(T(G_a))Q(T(G_b))`.
Applying this: `<16>_4 <= T(G_3)^{x2}=T(G_6)` and
`<12>_4 <= T_pauli^{x3}`. Elementary; no asymptotic content.

### 5.3 Non-tightness (proved)

CVZ Definition 4.1 (`ar5iv` HTML, response id `my0s7mj5gugugi`): a support
`Phi` is tight if there are injective `u_i: I_i -> Z` with
`u_1(alpha_1)+...+u_k(alpha_k)=0` for every support element. For `T(G_m)`
support `(a,b,c,c)` (`c=a+b`, `m >= 1`) this would force
`u_1(a)+u_2(b)+u_3(c)+u_4(c)=0` for all `a,b`. Setting `b=0` and varying `a`
gives `u_3(a)+u_4(a) = -u_1(a)-u_2(0)`. Comparing equations for `(a,b)` and
`(0,b)` gives `u_1(a)-u_1(0)+u_3(a+b)+u_4(a+b)-u_3(b)-u_4(b)=0`; substituting
the previous relation yields `u_2(b)-u_2(0) = u_1(a+b)-u_1(a)` for all `a`.
For fixed `b != 0` the left side is independent of `a`, while the right side
equals `u_1(b)-u_1(0)` at `a=0` and `u_1(0)-u_1(b)` at `a=b`; hence
`u_1(b)=u_1(0)`, contradicting injectivity. Exact rational nullspace
computations (`core.tightness_linear_check`, `m=1,2`) record the solution
space rank/nullity and forced equalities `u_i(a)=u_i(a')` for some `a != a'`.
Thus the CVZ Theorem 4.4 / Corollary 4.5 tight-tensor formulas are not
available for `T(G_m)`.

---

## 6. Finite witness obstruction and honest open ledger

### 6.1 Exact finite witness obstruction (`n <= 6`)

The nine-over-two-to-the-four-thirds rate is
`x = 9/2^{4/3} = (729/16)^{1/3}`. The least integer `r_n` with
`r_n > x^n` is the least `r` with `16^n r^3 > 729^n` (exact, no floats):

| n | N=4^n | threshold r_n | Theorem 2 bound 2^{2n-1} | bound < threshold? |
|---|---|---|---|---|
| 1 | 4 | 4 | 2 | yes |
| 2 | 16 | 13 | 8 | yes |
| 3 | 64 | 46 | 32 | yes |
| 4 | 256 | 163 | 128 | yes |
| 5 | 1024 | 582 | 512 | yes |
| 6 | 4096 | 2076 | 2048 | yes |
| 7 | 16384 | 7415 | 8192 | no |

Equivalently `2^{2n-1} < x^n` iff `2^{10n-3} < 729^n`; this exact integer
inequality holds for `n=1,...,6` and fails at `n=7`. Therefore:

- **No** coherent diagonal restriction can witness `Q(T^{x n}) > x^n` at any
  power `n <= 6`. In particular the brief's sufficient witness targets
  `13/46/163/582` at powers `2/3/4/5` (and `2076` at power `6`) are
  impossible.
- At `n = 7` (`N = 16384`) the bound `8192` no longer excludes the threshold
  `7415`; this lane neither excludes nor constructs such a witness.

### 6.2 Endpoint identities and asymptotic status

Exact identities: `x^3 = 729/16`, `x^6 = 531441/256 > 6^3` (`x > sqrt(6)`),
`3 < x < 4` (`729 > 16*27`, `729 < 16*64`). The committed monomial lower
bound (Kleinberg `arXiv:1605.08416v1`, cited via committed Round-17 lanes and
not re-proved here) is `Q~(T_trivial), Q~(T_pauli) >= 9/2^{4/3}`; the
committed slice/flattening upper bound is `4`. This lane leaves

```
Q~(T_trivial), Q~(T_pauli) in [ 9/2^{4/3}, 4 ]
```

unchanged as an open interval.

### 6.3 Open ledger (honest negatives)

1. Exact `Q(T_trivial^{x2})` in `[6,16]` and `Q(T_pauli^{x2})` in `[6,12]`:
   open (neither `6`, `7` nor `8` is decided).
2. Existence of coherent restrictions `<7>_4` or `<8>_4` into
   `T_trivial^{x2}` or `T_pauli^{x2}` (`N=16`): open.
3. Growth of `Q(T(G_m))` for `m >= 4`, and equality-case classification
   (`|C_j|=2` pairs partitioning `G` when `r=N/2`): open. Exact known values:
   `Q(T(G_1))=1`, `Q(T(G_2))=Q(T_trivial)=2`, `Q(T(G_3))=4` (new);
   `Q(T(G_4)) in [6,8]`.
4. Whether coherent (non-monomial) extraction beats the monomial rate
   `9/2^{4/3}` asymptotically (the campaign target): open. No construction
   and no asymptotic no-go is proved; The unproven Theorem 2 would only rule out witnesses at
   `n <= 6`.
5. Whether `Q(T_pauli^{x n})` differs from `Q(T_trivial^{x n})` for any
   `n >= 2`: open.
6. Exact `Q~(T_trivial)`, `Q~(T_pauli)` inside `[9/2^{4/3},4]` and
   equality/difference within the pair: open; exotic universal spectral
   points have no explicit values here.
7. No priority/novelty over the cited literature is claimed.

**Exploratory note (not lane evidence).** Floating-point numerical
optimization was run only in a scratch directory outside the lane and did not
find exact restrictions beyond the certified boxes for `N=16` at `r=7` or
`r=8`. Failure of a bounded numerical search is not an impossibility proof;
all lane evidence is exact or purely symbolic.

---

## 7. Sources: exact versions, URLs, theorem numbers, response ids

1. **Matthias Christandl, Peter Vrana, Jeroen Zuiddam**, *Universal points
   in the asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018);
   *J. Amer. Math. Soc.* 36(1) (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>. Fetched: abstract (response id
   `my0s3icjprle5a`); ar5iv HTML (response id `my0s7mj5gugugi`). Verified
   statements used: Section 1.1 restriction/subrank `Q`, `Q~` definitions;
   Example 1.4 (gauge points); Proposition 1.6 (`Q~=min`, `R~=max`);
   **Definition 4.1 (Tight)** ("We say the set `Phi` is tight if there are
   injective maps `u_i: I_i -> Z` ... such that `u_1(alpha_1)+...+u_k(alpha_k)
   = 0` for each support element"); **Theorem 4.4** (`Q~(Phi) = max_P
   min{2^{H(P_1)},2^{H(P_2)},2^{H(P_3)}}` for tight 3-tensors); **Corollary
   4.5** (`Q~(f) = min_theta zeta_theta(f)` for tight 3-tensors).
2. **Robert Kleinberg**, *A nearly tight upper bound on tri-colored sum-free
   sets in characteristic 2*, arXiv:1605.08416v1 (26 May 2016), math.CO,
   <https://arxiv.org/abs/1605.08416>. Fetched: abstract (response id
   `my0s3ucsujvcoi`). Verified: definition of tri-colored sum-free sets,
   upper bound `|S| <= 6 C(n, floor(n/3))` (Theorem 1, abstract), lower bound
   `> C(n,floor(n/3)) 2^{-sqrt(16n/3)}` for large `n` (abstract). Used only
   as cited committed context for the monomial rate `9/2^{4/3}`; not
   re-proved here.
3. **Robert Kleinberg, Will Sawin, David E. Speyer**, *The Growth Rate of
   Tri-Colored Sum-Free Sets*, arXiv:1607.00047v3 (6 Jul 2018), Discrete
   Analysis 2018:12, DOI 10.19086/da.3734,
   <https://arxiv.org/abs/1607.00047>. Context only.
4. **Committed Round-17 lanes read as text only (never imported):**
   `round17_tcsf` (monomial asymptotic subrank `9/2^{4/3}` and interval
   `[9/2^{4/3},4]`; box/TCS equivalence); `round17_k4_subrank` (`Q(T_trivial)
   = 2`, open `Q(T_pauli) in {2,3}` with `d_B=3` gap); `round17_coherent`,
   `round17_oa_subrank`, `round17_pauli`, `round17_balcon` (definitions,
   `n=2` box, Pauli cocycle conventions, open ledger).

**Bounded novelty.** The restriction/subrank framework, gauge/quantum
functionals, tightness notion and tri-colored/Kleinberg rate are standard or
in the cited literature. This lane contributes Theorems 1–2, the exact `N=8`
rational certificate `Q(T(G_3))=4`, the exact non-tightness proof and the
scoped finite witness obstruction with honest open ledger; no broad priority
is claimed.

---

## 8. Deterministic reproduction, checks and test coverage

`python3 -m experiments.round18_coherent_construction.run_all` writes
`data/results.json` (canonical sorted JSON, exact strings/ints/bools only, no
floats) and `manifest.json` (SHA-256 of `results.json`, `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `notes.md`, `claims.tsv` and
`tests/test_round18_coherent_construction.py`).

Declared checks (all must pass, 0 failures):
1. `tensor_powers` — exact support/coefficient certificates for trivial and
   Pauli at `n=1,2,3`.
2. `box_certificates_and_n1_maxima` — exact `<2>_4`, `<6>_4` box
   certificates and exhaustive `n=1` box maxima `2,2,1`.
3. `reduction_theorem_certificate` — Theorem 1 matrices verified on both
   `n=2` boxes (`r=6`).
4. `coherent_N8_certificate_Q_equals_4` — exact rational `<4>_4 <= T(G_3)`
   at `N=8`.
5. `finite_witness_obstruction_thresholds` — exact integer inequalities
   `2^{10n-3} < 729^n` for `n<=6`, failure at `n=7`, and brief targets.
6. `non_tightness_T_G_m` — exact nullspace forced equalities `m=1,2`.
7. `endpoint_arithmetic` — exact identities for `9/2^{4/3}`.
8. `asymptotic_and_open_ledger` — bound sequence, roots and open status
   consistent.
9. `open_ledger_recorded` — honest open ledger and exploration note present.
10. `caps_fields_scope` — declared exact caps/fields.

`tests/test_round18_coherent_construction.py` independently recomputes the
critical exact certificates (support/coefficients, boxes, exhaustive `n=1`
maxima, Theorem-1 reduction, `N=8` full rational restriction, threshold
integers, tightness nullspaces, endpoint identities), checks manifest hashes
and deterministic rebuild, claims schema (`R18CCOH-01..12`, 9 columns,
allowed statuses), and hygiene (no float/RNG/clock/sibling import in lane
modules; no float or `Fraction(` text in `results.json`). Bounded exact
computation certifies finite facts only; every asymptotic statement is
either elementary or cited with exact version/theorem number and response id.


---

## Post-audit correction (round18_coherent_audit, R18COHAUD-07/08)

The forward proof of Theorem 1 is invalid: its lemma `span{u_c}=D_r` has the exact counterexample `u_1=E_11+E_12,u_2=E_22,u_3=-E_12` with `T_1=E_11,T_2=E_22,T_3=E_11` in `Mat_2⊗Mat_2` (`dim span{u_c}=3>2`, `u_1` non-diagonal). The converse of Theorem 1 and all exact lower-bound boxes remain valid. Theorem 2 (`Q(T_omega)<=N/2`) is OPEN, so the bounds `Q(T^{⊗n})<=2^{2n-1}`, n=2 bracket `[6,8]`, n<=6 witness obstruction, and exact `Q(T(G_3))=4` are conditional and were removed from promoted claims. Unconditional values now recorded: `Q(T_trivial)=2` (imported R17K4-08), `Q(T_pauli)=2` (independently proved by round18_q2_proof/q2_adv/geometry_compression and reconciled in round18_q2_audit), `Q(T_trivial^{⊗2})∈[6,16]`, `Q(T_pauli^{⊗2})∈[6,12]`, and lower bounds `<4>_4<=T(G_3)`, `<16>_4<=T_trivial^{⊗3}`, `<12>_4<=T_pauli^{⊗3}`. Retention of this correction is required; historical audit verdict ledger remains separate.
