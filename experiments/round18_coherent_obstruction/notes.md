# Round-18 lane `round18_coherent_obstruction` — upper/no-go and equivalence side of coherent extraction advantage

Owner: `round18-coherent-obstruction` · round 18 · claim prefix `R18COBS-` ·
directory `experiments/round18_coherent_obstruction/` ·
test file `tests/test_round18_coherent_obstruction.py`.

Commands:

```bash
python3 -m experiments.round18_coherent_obstruction.run_all
python3 -m pytest -q tests/test_round18_coherent_obstruction.py
```

All finite certificates are exact over `Q` (Python `int` and
`fractions.Fraction`, exact integer Hadamard and Pauli matrices). There is no
floating point, no randomness, no wall-clock dependency and no sibling-lane
import in the lane code or results. Bounded exact computations have declared
caps (`n=1` coordinate-box enumeration 65536; Fourier support entries at most
65536; `n<=2` Fourier/algebra certificates; target table `n<=8`; matrix rank
dimension at most 16) and certify finite facts only. Asymptotic/spectral
statements rest on symbolic proofs here and on cited primary theorems with
exact versions, URLs and theorem numbers.

**Startup web-search / fetch verification (executed before any lane edit).**
`web_search` was enabled and returned response ids `my0rqiiy4j7bac`,
`my0rqtm4dc8m0n`, `my0rryhdgzucff`, `my0rsltj54pbs2`. `fetch_content`
response ids: `my0rr8v4ivaacv` (ar5iv HTML of Christandl–Vrana–Zuiddam
arXiv:1709.07851), `my0rrdm5h1qsaa` (ar5iv HTML of Zuiddam
arXiv:2611.34664), `my0rruavw1o6qz` (PDF of Kopparty–Moshkovitz–Zuiddam CCC
2020), `my0rsd3lh2r6sb` (aiXiv:2612.07631 index page),
`my0rxtpskbcidq` (arXiv:1605.08416 abstract), `my0rxtub6va4vx`
(arXiv:1607.00047 abstract). Exact versions and theorem numbers are in
Section 11.

Status labels: **proved** (exact symbolic argument here, plus finite exact
certificates), **independently reproduced** (named external result or
committed prior certificate recomputed here with exact arithmetic and exact
source version), **conjectural/open**. No broad priority claim is made.
Committed sibling lanes are read as text only and never imported.

---

## 0. Short verdict

Let `T = T_trivial` or `T = T_pauli`, and let
`c = 2^{2H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3}` be the exact monomial
(tri-colored) lower bound on `Q~(T)` established in committed
`round17_tcsf`/`round17_coherent`. The requested finite witnesses
`13 (n=2), 46 (n=3), 163 (n=4), 582 (n=5)` are exactly the least integers
strictly above `c^n`:

```
target_n := min{r in Z_{>0} : 16^n r^3 > 729^n},
target_1..target_5 = 4, 13, 46, 163, 582.
```

1. **Exact witness equivalence (Theorem 1).**
   `Q~(T) > c` if and only if some finite `target_n` is attained:
   `Q(T^{tensor n}) >= target_n` for some `n >= 1`. Consequently
   `Q~(T) = c` if and only if no target is attained at any `n`.
2. **Target 13 at n=2 is IMPOSSIBLE for `T_pauli`.** A duplicate-output
   contraction (Lemma 2) gives
   `Q(T_pauli^{tensor n}) <= Q(M_{2^n})`, where `M_m` is the matrix
   multiplication tensor of `m x m` matrices (local dimension `m^2 = 4^n`).
   By Kopparty–Moshkovitz–Zuiddam (CCC 2020) `Theorem 1/6`, `Theorem 12` and
   `Theorem 17`,
   `Q(M_m) <= Q_bar(M_m) = GR(M_m) = ceil(3m^2/4) = 3*4^{n-1}`.
   At `n=2`, `Q(T_pauli^{tensor 2}) <= 12 < 13`.
3. **Targets 46, 163, 582 remain OPEN for both tensors.** For `T_pauli` the
   same bound gives `48, 192, 768`; exact integer arithmetic proves
   `3*4^{n-1} > c^n` for every `n >= 3` (checked at `n=3`:
   `27*1024^3 > 64*729^3`, and `1024/729>1`). For `T_trivial` the bound is
   the singleton flattening rank `4^n` (`64, 256, 1024`). At `n=2` the trivial
   target 13 lies in `[6,16]` and is open.
4. **All class-K spectral points are blind at value `4^n`.** For both tensors
   and every `n`, all gauge points, all singleton quantum functionals, all
   singleton-parameter Strassen upper support functionals and all bipartition
   flattening spectral points evaluate to `4^n` on `T^{tensor n}` (base value
   `4`); partition rank is `4^n`; asymptotic slice rank is `4` (CVZ
   Corollary 5.7). Since `4^n >= target_n` (equality at n=1, strict for n>=2), none of these invariants can
   obstruct any target.
5. **Exact spectral-point / monotone equivalence (Theorem 5).** For universal
   spectral points `Delta` (CVZ Proposition 1.6), `Q~(T) = min_phi phi(T)`.
   Every class-K point gives `4`, so:
   - `Q~(T) < 4` iff there exists a universal spectral point `phi` with
     `phi(T) < 4` (necessarily outside class K);
   - `Q~(T) > c` iff every universal spectral point satisfies `phi(T) > c`;
   - `Q~(T) = c` iff there exists a universal spectral point with
     `phi(T) = c` exactly (necessarily outside class K; by compactness).
   Thus a complete obstruction of all targets (`Q~=c`) cannot be obtained
   from class-K monotones and is equivalent to constructing a new universal
   spectral point of exact value `c` on `T`.
6. **Exact geometric-rank identities.** With the Section 2 higher-order
   extension of geometric rank, `GR_4(T_trivial^{tensor n}) = 4^n` and
   `GR_4(T_pauli^{tensor n}) = 3*4^{n-1}` for all `n>=1` (Theorem 4). The
   Pauli value independently reproduces the contraction bound; the n=2
   obstruction does not depend on the 4-tensor extension because the
   3-tensor contraction route uses only numbered KMZ theorems.
7. **Group algebra / representation / Fourier / partial-transpose
   certificates.** `C[F_2^{2n}] = C^{4^n}` (commutative, center dimension
   `4^n`, `4^n` one-dimensional irreps) versus the twisted algebra
   `C^{chi_n}[F_2^{2n}] = M_{2^n}(C)` (simple, center dimension `1`, one
   irrep of dimension `2^n`), certified exactly at `n=1` (Pauli matrices
   `I,X,Z,XZ`) and `n=2` (tensor-product character/cocycle identities).
   At `n=1`, partial-transpose ranks of `rho_{01}` are `4` (trivial) versus
   `16` (Pauli); `H_4^{tensor 4}` maps `T_trivial` to `16` times the
   `(C,D,A,B)`-permuted `T_trivial` (support 16, all coefficients 16) and
   `T_pauli` to support 64 with coefficients `+8` (48) and `-8` (16). `T_alt`
   is an exact diagonal coboundary twist of `T_trivial` and has identical
   subrank/target status.
8. **Degeneration and rank no-go.** Both powers are balanced (singleton
   marginals `4^n I_{4^n}`), hence polystable; no strict nonzero local-GL
   degeneration exists and `Q_bar = Q`. Exact tensor rank = border rank =
   `16^n` for every `n` (support `16^n` upper, crossing `{02}|{13}` cut rank
   `16^n` lower).
9. **Honest negatives.** Exact `Q~` of both tensors in `[c,4]`, equality
   between them, targets `n>=3`, `Q(T_trivial^{tensor 2})` in `[6,16]`, exact
   `Q(T_pauli) in {2,3}`, non-singleton support functional values, finite
   slice-rank dips, and exotic spectral points all remain open. An unverified
   secondary aiXiv entry claiming `Q(M_r) <= r(r+1)/2` is recorded with a
   caveat and is **not used**.

---

## 1. Definitions, fields, hypotheses, caps

- **Tensors.** Labels in `F_2^2` are `0,1,2,3` with addition bitwise XOR;
  `a=(a_1,a_2)` with `a_1=(a>>1)&1`, `a_2=a&1`.
  `T_trivial = sum_{a,b} |a,b,a^b,a^b>`;
  `T_pauli = sum_{a,b} (-1)^{a_1 b_2}|a,b,a^b,a^b>`;
  `T_alt = sum_{a,b} (-1)^{a_1 b_2 + a_2 b_1}|a,b,a^b,a^b>`.
  Tensor powers use base-4 concatenation so `G_n = F_2^{2n}`, local dimension
  `D = 4^n`, support `{(A,B,A^B,A^B)}` of size `16^n`.
  `T_pauli^{tensor n}` has coefficient
  `chi_n(A,B) = prod_{j=1}^n (-1)^{a^{(j)}_1 b^{(j)}_2} in {+1,-1}` with no
  cancellations.
- **Restriction / subrank / border subrank.**
  `S <= T` iff `S=(A_0 x A_1 x A_2 x A_3)T` for complex linear maps `A_i`;
  `<r>_4 = sum_{j=1}^r e_j^{tensor 4}`; `Q(T)=max{r:<r>_4<=T}`;
  `Q~(T)=lim_n Q(T^{tensor n})^{1/n}` (exists by supermultiplicativity);
  `Q_bar(T)` is the border subrank (largest `r` with `<r>_4` in the
  local-GL orbit closure / degeneration of `T`).
- **Matrix multiplication tensor.** `M_m = <m,m,m> = sum_{i,j,k=1}^m
  |E_{ij},E_{jk},E_{ki}>` in `M_m(C)^{tensor 3}`, local dimension `m^2`.
  With `m = 2^n`, local dimension is `4^n = D`.
- **Geometric rank (4-tensor extension, KMZ20 Section 2).**
  `GR_4(T) = codim{(x_0,x_1,x_2): T(x_0,x_1,x_2,x_3)=0 for all x_3}` over
  `C`. KMZ20 Section 2 defines this for `k`-tensors and states that the
  results extend naturally; `Q(T) <= GR(T)` (Theorem 1/6 for 3-tensors plus
  the prose extension).
- **Support/quantum functionals.** Strassen upper support functional for
  `theta in P([k])`:
  `rho^theta(f)=min_C H_theta(supp_C f)`,
  `zeta^theta(f)=2^{rho^theta(f)}`, where `H_theta(P)=sum_i theta(i) H(P_i)`
  and the minimum is over local bases `C` (CVZ Definitions 2.1–2.3); it is
  monotone, normalized, additive and submultiplicative with
  `zeta^theta(f) <= prod_i (dim V_i)^{theta(i)}` (Theorem 2.4).
  Singleton quantum functional:
  `F^theta(t)=2^{sup_{g_i in GL} sum_i theta(i) H(Tr_i((g_1,...,g_k)t))}`
  for `theta in P([k])`; for singleton weights
  `F^theta = F_theta` is a universal spectral point (CVZ Theorem 3.30,
  Corollary 3.31).
- **Universal spectral points.** Maps `phi` monotone under restriction,
  multiplicative under tensor product, additive under direct sum,
  `phi(<1>_k)=1`; `Delta` is compact with pointwise topology (CVZ Theorem 1.1,
  Definition 1.5) and `Q~(a)=min_phi phi(a)`, `R~(a)=max_phi phi(a)` (CVZ
  Proposition 1.6). `Delta(s)=[Q~(s),R~(s)]` (VZ26 Theorem 1.1, unrefereed
  2026 preprint used for interval context only).
- **Fields.** Exact finite certificates over `Q`; asymptotic/spectral
  statements over `C` via cited theorems.
- **Caps** (`results.json parameters.caps`): n=1 box enumeration 65536
  (actual 65536 checked); Fourier support entries max 65536 (`n<=2`);
  algebra certificates `n<=2`; target table `n<=8`; geometric rank n=1
  subsets 16; exact rank matrix dimension at most 16. Bounded computations
  certify finite facts only.

---

## 2. Theorem 1 — exact finite-witness equivalence

**Theorem 1.** Let `T in {T_trivial, T_pauli}` and
`c=(729/16)^{1/3}`. Define `target_n = min{r in Z_{>0}: 16^n r^3 > 729^n}`.
Then:

(i) `Q~(T) >= c` (from the exact monomial/tri-colored asymptotic subrank
`Q_M~(T)=c`, committed `round17_tcsf`/`round17_coherent`;
`Q~(T) >= Q_M~`).

(ii) `Q~(T) > c` iff `there exists n >= 1` with `Q(T^{tensor n}) >= target_n`.

(iii) `Q~(T) = c` iff for every `n >= 1`, `Q(T^{tensor n}) < target_n`.

*Proof.* `Q~(T) = sup_n Q(T^{tensor n})^{1/n}` (supermultiplicativity and
Fekete, equivalently the limit in CVZ Section 1.1). For an integer `r`,
`r > c^n` iff `r^3 > c^{3n} = (729/16)^n` iff `16^n r^3 > 729^n`; hence
`target_n` is the least integer strictly above `c^n`, i.e.
`Q(T^{tensor n}) >= target_n` iff `Q(T^{tensor n})^{1/n} > c`.
Therefore `sup_n Q(T^{tensor n})^{1/n} > c` iff some `n` has
`Q(T^{tensor n})^{1/n} > c`, giving (ii); (iii) is the negation. The exact
monomial lower bound `Q_M~(T)=c` is imported from committed `round17_tcsf`
(Kleinberg 2016 Theorem 1 and Section 3; KSS 2018 Theorem 1/2; `p=2`,
`m=2n`); this lane only uses it as a text/committed result and re-checks the
exact integer arithmetic `c^3=729/16`, `c^6=531441/256`, and
`c>3571/1000>5/2>sqrt(6)>sqrt(5)`. ∎

*Exact target values (`core.target_table`):* `target_1..target_8 =
4, 13, 46, 163, 582, 2076, 7415, 26483`, each verified by the exact integer
inequalities `16^n target_n^3 > 729^n` and
`16^n (target_n-1)^3 <= 729^n`. The requested witnesses
`13, 46, 163, 582` are exactly `target_2..target_5`.

*Remark.* The equivalence is exact and makes no assertion about whether any
target is attained; it converts the coherent-improvement question into four
finite integer threshold questions (plus `n>=6`).

---

## 3. Lemma 2 — duplicate-output contraction to matrix multiplication

**Lemma 2 (contraction).** Let `kind in {trivial, pauli}` and let
`T = T_kind^{tensor n}` on parties `0,1,2,3` with
`T = sum_{A,B in G_n} alpha_n(A,B) e_A x e_B x e_{A^B} x e_{A^B}`, where
`G_n=F_2^{2n}` and `alpha_n` is `1` (trivial) or the product Pauli cocycle
`chi_n`. Let `S = sum_{A,B} alpha_n(A,B) e_A x e_B x e_{A^B}` be the 3-party
algebra structure tensor. Then

```
Q_4(T) <= Q_3(S).
```

*Proof.* Suppose `<r>_4 = (A_0 x A_1 x A_2 x A_3)T` with
`A_i: C^D -> C^r`. Let `lambda: C^r -> C` be the all-ones covector
`lambda(e_j)=1` for all `j`, and apply `id x id x id x lambda` to party 3 of
both sides. The left side becomes
`sum_{j=1}^r lambda(e_j) e_j^{tensor 3} = <r>_3`. Writing
`mu = lambda o A_3 in (C^D)^*`, the right side is

```
(A_0 x A_1 x A_2 x mu) T = (A_0 x A_1 x A_2) S_mu,
S_mu := sum_{A,B} alpha_n(A,B) mu(e_{A^B}) e_A x e_B x e_{A^B}.
```

Hence `<r>_3 = (A_0 x A_1 x A_2) S_mu`, so `r <= Q_3(S_mu)`. Since
`S_mu = (id x id x D_mu) S` with the diagonal map `D_mu(e_C)=mu(e_C)e_C`,
`S_mu` is a restriction of `S`; monotonicity gives
`Q_3(S_mu) <= Q_3(S)`. Taking the maximum over `r` yields
`Q_4(T) <= Q_3(S)`. ∎

**Consequences.**

(a) *Trivial.* `S = sum_{A,B} e_A x e_B x e_{A^B}` is the convolution
structure tensor of `C[G_n]`. The integer Fourier matrix `H` on `G_n`
(entries `(-1)^{u.A}`) satisfies `H^{tensor 3} S = |G_n|^2 <D>_3`; since `H`
is invertible, `S` is GL^3-equivalent to `<D>_3` and
`Q_3(S) = D = 4^n`. This matches the singleton flattening bound; no
sharpening for `T_trivial`.

(b) *Pauli.* `S` is the structure tensor of the twisted group algebra
`C^{chi_n}[G_n]`. With `G = F_2^2` and cocycle `chi(a,b)=(-1)^{a_1 b_2}`,
the map `e_0 -> I, e_1 -> X, e_2 -> Z, e_3 -> XZ` is an explicit algebra
isomorphism `C^{chi}[G] -> M_2(C)` (all 16 products verified exactly in
`core.algebra_report_n1`); the cocycle `chi_n` is a product over `n` copies,
so by tensor-product induction
`C^{chi_n}[G_n] = (C^{chi}[G])^{tensor n} = M_2(C)^{tensor n} = M_{2^n}(C)`.
Thus `S` is GL^3-equivalent to the structure tensor of `M_{2^n}` in matrix
units, i.e. the matrix multiplication tensor `M_{2^n}` of local dimension
`(2^n)^2=4^n`. Hence `Q_4(T_pauli^{tensor n}) <= Q(M_{2^n})`.

(c) *Input-leg warning (honest scope).* The contraction argument uses a
duplicate output leg (party 2 or 3) because the contracted coordinate `C=A^B`
coincides with a remaining leg, so `S_mu` is a diagonal-map restriction of the
same fixed `S` for every `mu`. Contracting an input leg `0` or `1` would give
a tensor `sum_{A,B} alpha_n(A,B) mu(A) e_B x e_{A^B} x e_{A^B}`; for
`mu` varying, the weight `mu(A)=mu(B^C)` depends on two remaining legs and is
not a local-map restriction of the unweighted contraction. A naive version of
that argument would incorrectly give `Q_4(T_kind) <= 1` (for trivial) and
`<= 2` (for Pauli) at `n=1`, contradicting the certified `<2>_4` box; this
sanity check is recorded so the scope is not overstated.

---

## 4. Theorem 3 — target verdicts and the `n=2` Pauli obstruction

**Theorem 3.** (a) For all `n >= 1`,
`Q(T_pauli^{tensor n}) <= Q(M_{2^n}) <= Q_bar(M_{2^n}) = GR(M_{2^n}) =
ceil(3*(2^n)^2/4) = 3*4^{n-1}`.

(b) Hence `Q(T_pauli^{tensor 2}) <= 12 < 13 = target_2`: **target 13 at
`n=2` is impossible for `T_pauli`.**

(c) `Q(T_pauli) <= 3 < 4 = target_1` (n=1 target obstructed).

(d) `Q(T_trivial^{tensor n}) <= 4^n` for all `n` (singleton flattening
rank); `target_1=4` is obstructed for `T_trivial` using the committed exact
value `Q(T_trivial)=2` (R17K4-08, cited as text), while `target_2=13` lies
in `[6,16]` and is open.

(e) For every `n >= 3`, `3*4^{n-1} > c^n` (exact integer check:
`27*1024^n > 64*729^n`; at `n=3`, `27*1024^3 = 28991029248 >
24794911296 = 64*729^3`, and the ratio increases because `1024/729>1`).
Therefore the contraction/geometric-rank bound cannot obstruct any target
for `n >= 3`, and targets 46, 163, 582 are open for both tensors under the
currently proved bounds.

*Proof.* Part (a) is Lemma 2 plus the KMZ20 inequalities
`Q(M_m) <= Q_bar(M_m)` (ordinary subrank is bounded by border subrank) and
`Q_bar(M_m) = GR(M_m) = ceil(3m^2/4)`. In KMZ20: Theorem 1 (body Theorem 6)
gives `Q(T) <= GR(T)`; Theorem 2 (body Theorem 12) gives
`Q_bar(T) <= GR(T)`; Theorem 3 (body Theorem 17) computes
`Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` if `e+h>=l` else
`eh`; at `e=h=l=m` this is `ceil(3m^2/4)`. For `m=2^n` (even), `3m^2/4` is
an integer, `3*4^{n-1}`. Part (b) is exact integer comparison `12<13`.
Part (c) is the `n=1` case `3<4`. Part (d) uses the singleton cut rank `D=4^n`
(Theorem 5/claim 05) and committed `Q(T_trivial)=2`; the lower bound
`Q(T_trivial^{tensor 2}) >= 6` is certified by the explicit n=2 box
(Section 8). Part (e) is exact integer arithmetic. ∎

**Exact verdict table (`results.json verdict`).**

| n | target | Pauli upper | Trivial upper | Pauli status | Trivial status |
|---|---|---|---|---|---|
| 1 | 4 | 3 | 4 (Q=2 imported) | obstructed | obstructed |
| 2 | 13 | 12 | 16 | **obstructed (12<13)** | open (`[6,16]`) |
| 3 | 46 | 48 | 64 | open | open |
| 4 | 163 | 192 | 256 | open | open |
| 5 | 582 | 768 | 1024 | open | open |

**Honest note on KMZ20 notation.** The PDF text extraction loses overlining
and underlining. The statements used are cross-checked: Theorem 1/6 says
`Q <= GR <= SR`; Theorem 12 says the border subrank is at most `GR`; Theorem
17 (and its proof via `max_r er+(h-r)r+(h-r)l`) computes the border
subrank `= GR = ceil(3m^2/4)`. Remark 18 explicitly states this gives the
upper bound `Q(<m,m,m>) <= Q_bar(<m,m,m>) = ceil(3m^2/4)`. Ordinary
`Q(M_m)` is not claimed equal to `ceil(3m^2/4)`; it is only bounded above.

---

## 5. Theorem 4 — exact geometric-rank identities

Let `GR_4` be the 4-tensor geometric rank of KMZ20 Section 2:
`GR_4(T) = codim{(x_0,x_1,x_2) in (C^D)^3 : T(x_0,x_1,x_2,x_3)=0 for all
x_3}`; the ambient dimension is `3D`.

**Theorem 4.** For all `n>=1`, with `D=4^n`:

```
GR_4(T_trivial^{tensor n}) = D = 4^n,
GR_4(T_pauli^{tensor n})   = 3*4^{n-1} = 3D/4.
```

*Proof for trivial.* `T_trivial^{tensor n}` is the group tensor over
`G=F_2^{2n}` with `D=|G|`:
`T(X,Y,Z,W)=sum_{A,B} X_A Y_B Z_{A^B} W_{A^B}`. The zero-set condition for
`(X,Y,Z)` is `(X*Y)_C Z_C = 0` for all `C in G`, where `*` is the group
convolution. Stratify by the exact support `Ssubseteq G` of `Z`: on a stratum
with support `S`, `dim Z = |S|`, and the remaining equations are
`(X*Y)_C=0` for `C in S`. Under the invertible Fourier transform
`X,Y -> x,y` on the two input legs, `(X*Y)_C = (1/D) sum_u (-1)^{u.C} x_u y_u`.
The constraints for `C in S` are `|S|` independent linear equations on
`p=x odot y`, defining a subspace `V_S` of dimension `D-|S|`. The variety
`{(x,y): x odot y in V_S}` has dimension `D + dim V_S = 2D - |S|`: for a
generic `p in V_S` with support `C` equal to the union of coordinates not
identically zero on `V_S`, the coordinatewise-product fiber has dimension
`D` (choose one factor on `C`, determine the other; coordinates in
`A\C`, `B\C` free as in the notes' counting, with maximum `D`), and the open
set of such `p` has dimension `dim V_S`. Thus every stratum has component
dimension `|S| + (2D-|S|) = 2D`, so `dim V = 2D` and
`GR_4 = 3D-2D = D`. (For `S=G`, `V_S={0}`, the zero-product variety
`x_u y_u=0` has dimension `D`; total `|S|+D=2D`.) The exact `n=1`
subset/rank table is certified in
`core.geometric_rank_trivial_n1_certificate` (ambient 12, max component
dimension 8, `GR=4`). ∎

*Proof for Pauli.* Use the exact GL^3 equivalence with the twisted algebra
`M_m(C)` (`m=2^n`, `D=m^2`): in matrix units
`T(X,Y,Z,W)=sum_{i,k} (XY)_{ik} Z_{ki} W_{ki}`. The condition for
`(X,Y,Z)` is `(XY)_{ik} Z_{ki}=0` for all `i,k`. Stratify by the support `S`
of `Z` (with `s_k = |{i:(i,k) in S}|`). For fixed `X` of rank `r`, the
constraints `(XY)_{ik}=0` for `(i,k) in S` are linear in `Y` with rank
`sum_k min(s_k,r)` for generic `X` in the rank-`r` stratum (within each
column `k` the constraints are the rows of `X` indexed by `S`, independent
when `s_k<=r` and spanning `r` if `s_k>=r`); hence
`dim{Y: constraints} <= m^2 - sum_k min(s_k,r)`. For a fixed X-stratum with `rank X=r` and row-submatrix ranks
`rho_k=rank(X_k)`, a rank drop by `delta_k = min(s_k,r)-rho_k` imposes
codimension at least `delta_k` in the row-subspace dimension `r` (the
determinantal codim is `(s_k-rho_k)(r-rho_k) >= delta_k`), while increasing
the linear fiber of the corresponding column of `Y` by exactly `delta_k`;
the two contributions cancel in the total dimension. Hence in every stratum,
using `dim{X rank r} = r(2m-r)` and `|S|=sum_k s_k`, the component
dimension is bounded by

```
r(2m-r) + m^2 + sum_k (s_k - min(s_k,r)) <= r(2m-r) + m^2 + m(m-r)
= 2m^2 + rm - r^2.
```

The maximum over integer `r in [0,m]` is at `r=m/2` (for even `m`),
`2m^2 + m^2/4 = 9m^2/4`; it is achieved for `S` equal to the full support
(where `rank(X_k)=rank(X)=r` for generic rank-`r` `X`). Ambient `3m^2` gives
`GR_4 = 3m^2 - 9m^2/4 = 3m^2/4 = 3*4^{n-1}`. The exact `n=1` table
(`m=2`, rows `r=0,1,2` dimensions `8,9,8`) is in
`core.geometric_rank_pauli_n1_certificate`. ∎

**Scope.** `Q <= GR` for 4-tensors uses the Section 2 prose extension in
KMZ20; this identity reproduces the contraction bound but is not needed for
the n=2 obstruction, which follows from the 3-tensor KMZ theorems via
Lemma 2.

---

## 6. Theorem 5 — exact spectral-point / monotone equivalences

Let `T` be either twisted tensor and `Delta` the set of universal spectral
points of complex 4-tensors. Let class `K` be the union of: gauge points
(CVZ Example 1.4), singleton quantum functionals (CVZ Corollary 3.31),
singleton-theta upper support functionals (CVZ Definition 2.3), and all
bipartition flattening spectral points.

**Facts used.**
1. `Q~(T)=min_{phi in Delta} phi(T)`, `R~(T)=max_{phi in Delta} phi(T)`
   (CVZ Proposition 1.6). The spectrum `Delta` is compact and
   `phi -> phi(T)` is continuous (CVZ Definition 1.5, Theorem 1.1), so the
   minimum is attained.
2. Every `phi in K` takes value `4` on `T` (and `4^n` on `T^{tensor n}`);
   see claim 06 and below.
3. `R~(T)=16` exactly: upper by support `16^n`; lower by the crossing
   `{02}|{13}` cut rank `16^n` (gauge/flattening monotone).
4. `Delta(T)=[Q~(T),R~(T)]` (VZ26 Theorem 1.1; unrefereed 2026 preprint,
   interval context only).

**Theorem 5.** With the hypotheses above:

(a) `Q~(T) < 4` iff there exists a universal spectral point `phi` with
`phi(T) < 4`. Since all class-K points give `4`, any such `phi` lies outside
class K (a new spectral point/monotone).

(b) `Q~(T) = 4` iff every universal spectral point evaluates to `4` on `T`.

(c) `Q~(T) > c` iff every universal spectral point satisfies `phi(T) > c`.
Equivalently by Theorem 1, iff some `target_n` is attained.

(d) `Q~(T) = c` iff there exists a universal spectral point `phi` with
`phi(T) = c` exactly; necessarily `phi` is outside class K. Equivalently, iff
no `target_n` is attained for any `n`.

(e) *Finite monotone obstruction:* if `f` is normalized (`f(<r>_4)=r`),
monotone under restriction and submultiplicative (or a spectral point, which
also is multiplicative/additive), and `f(T^{tensor n}) < target_n`, then
target_n is obstructed because `Q(T^{tensor n}) <= f(T^{tensor n}) < target_n`.

*Proof.* (a),(b) follow from `Q~=min_phi phi(T)` and class-K value `4`.
(c): If `Q~>c`, then every `phi` has `phi(T)>=Q~>c`; conversely if
`Q~<=c`, compactness/attainment gives some `phi` with `phi(T)=Q~<=c`, by (4)
this point exists in Delta; so not every `phi` is `>c`. (d): if `Q~=c`,
attainment gives `phi(T)=c`; since class-K gives `4 != c`, `phi` is new.
Conversely `phi(T)=c` gives `Q~<=c`, and Theorem 1(i) gives `Q~>=c`.
(e) is monotonicity `Q<=f` and definition of normalized/multiplicative
bounds on tensor powers: normalized monotone spectral points satisfy
`Q(T^{tensor n})<=f(T^{tensor n})`; for submultiplicative normalized
monotone `f` the same holds for each fixed `n` because `<r>_4 <= T^{tensor n}`
implies `r = f(<r>_4) <= f(T^{tensor n})`. ∎

**Why class K evaluates to `4^n`.** Let `D=4^n` and `T_n=T^{tensor n}`.

- *Cut ranks / flattening spectral points.* For any bipartition `S|S^c`, the
  flattening rank of `T_n` is `rank(T_base,S)^n` by multiplicativity of
  ordinary matrix rank under Kronecker products. At `n=1`, exact rational
  ranks give the canonical profile `[4,4,16,4,16,4,4]` for both tensors
  (masks `1,3,5,7,9,11,13`); hence at `n` the rank is `4^n` for singleton and
  `{01}`,`{03}` cuts and `16^n` for `{02}`,`{13}` cuts. Minimum `=4^n`.
  Partition rank (minimum over bipartitions of flattening rank) `=4^n`.
- *Gauge points.* The four singleton gauge points are the singleton
  flattening ranks, equal to `4^n`; as spectral points on base tensors their
  value is `4`.
- *Singleton quantum functionals.* For any probability `theta` on `[4]`,
  `E^theta(T_n)=sup_{g_i} sum_i theta(i) H(rho_i(g.t))`. Each
  `H(rho_i) <= log_2 dim V_i = 2n` bits, so `E^theta <= 2n` and
  `F^theta <= 2^{2n} = 4^n`. At `g_i = identity`, each singleton marginal is
  `(1/D) I_D` (balanced; at base `4I_4` unnormalized, trace 16, normalized
  `I_4/4`), so `H(rho_i)=log_2 D=2n` for every `i`, and the weighted average
  equals `2n`. Together with `F^theta=F_theta` for singleton `theta` (CVZ
  Theorem 3.30/Corollary 3.31), this gives `F^theta(T_n)=F_theta(T_n)=4^n`
  for every singleton `theta`, and in particular
  `F^theta(T_n) = 4^n` as a universal spectral point value at `T_n`; base
  value `4`.
- *Singleton upper support functionals.* For `theta=e_i`, by Definition 2.2,
  `H_{e_i}(Phi)=max_{P on Phi} H(P_i)=log_2 |proj_i Phi|` (choose any
  distribution with uniform marginal on the projection). Every local basis
  support `Phi` of a concise tensor satisfies
  `|proj_i Phi| >= rank of flattening across party i = D` (the flattening
  matrix has zero rows outside the projection and rank `D`), and
  `|proj_i Phi| <= dim V_i = D`; hence `|proj_i Phi|=D` for every basis and
  `rho^{e_i}(T_n)=log_2 D=2n`, `zeta^{e_i}(T_n)=D=4^n`. Exact Fourier-basis
  projection sizes `[4,4,4,4]` at `n=1` confirm this for a non-coordinate
  basis.
- *Asymptotic slice rank.* CVZ Corollary 5.7 gives
  `SR~(t)=min_theta 2^{E^theta(t)}`; all singleton terms equal `4` for the
  base tensor, so `SR~(T)=4` (and for `T_n` the value is `4^n`). This is an
  asymptotic statement, not a finite obstruction.

**Open values.** For non-singleton `theta`, monopoly of the dimension bound
above gives only `zeta^theta(T_n) <= 4^n`; monotonicity from `Q~>=c` gives
`zeta^theta(T) >= c`, equivalently `zeta^theta(T_n) >= c^n` (since a fixed
`theta` gives a submultiplicative monotone upper bound on `Q~`). The exact
value of `zeta^theta(T_n)` in `[c^n,4^n]` is open; no basis making it
`<4^n` is constructed.

---

## 7. Group algebra, representations, Fourier and partial transpose

- **Exact `n=1` twisted algebra.** `e_a e_b = alpha(a,b) e_{a^b}`.
  Trivial: four characters `chi_u(a)=(-1)^{u.a}`, `u in F_2^2`, verify all 16
  products; commutator span rank 0; center dimension 4; irreps `[1,1,1,1]`.
  Pauli: matrices `I,X,Z,XZ` are linearly independent (rank 4), satisfy all
  16 products exactly, commutator span rank 3, center dimension 1; one
  irreducible representation of dimension 2 (`M_2(C)`).
- **Exact `n=2`.** Trivial: all 16 characters on `F_2^4` satisfy
  multiplicativity on all `16*16*16 = 4096` triples; center dimension 16.
  Pauli: base 16 products exact and the tensor-product cocycle formula
  `chi_2(A,B)=chi(a_0,b_0)chi(a_1,b_1)` exact on all 256 pairs; algebra
  `M_2(C)^{tensor 2}=M_4(C)`; center dimension 1; irrep dimension 4.
  General `n` follows by tensor-product induction (no finite enumeration
  claimed for `n>2`).
- **Coboundary `T_alt`.** With `f(a)=(-1)^{a_1 a_2}`,
  `alt(a,b)=f(a)f(b)f(a^b)` on all 16 pairs and
  `T_alt = (D_f x D_f x D_f x I)T_trivial` exactly, where
  `D_f=diag(f)` is invertible; hence `T_alt` has the same subrank, `Q~` and
  target status as `T_trivial`. The naming correction from committed
  `round17_pauli` is preserved: the alternating bilinear form `a_1b_2+a_2b_1`
  is a coboundary, not the `M_2(C)` cocycle; the genuine `M_2(C)` cocycle is
  `a_1b_2`.
- **Partial transpose (exact `n=1`).** For unnormalised
  `rho_{01}=Tr_{23}|T><T|`, `rho_{01}` has rank 4 for both tensors; the
  partial transpose on party 0 has rank 4 for `T_trivial`/`T_alt` and rank 16
  for `T_pauli`. By the committed balanced 1-uniform rigidity lemma this
  gives non-LU/non-GL and restriction incomparability; re-certified here by
  exact rational rank (`core.partial_transpose_rank_01`).
- **Fourier transform (exact integer).** `H_4` with entries `(-1)^{u.a}`
  satisfies `H_4^2=4I`. Exactly:
  `H_4^{tensor 4} T_trivial = 16 *` the `(C,D,A,B)`-permuted `T_trivial`
  (support 16, all coefficients 16); `H_4^{tensor 4} T_pauli` has support 64
  with coefficients `+8` (48 entries) and `-8` (16 entries); at `n=2` the
  Pauli transformed tensor has support `64^2=4096` with coefficient values
  products of `+/-8` (exact distribution recorded in results.json). These
  are exact basis-dependent certificates; they are not themselves GL
  invariants.

---

## 8. Degeneration, balancedness, rank and small finite certificates

- **Balanced and polystable.** Singleton marginals of `T_trivial` and
  `T_pauli` are exactly `4I_4` unnormalized (trace 16; normalized `I_4/4`);
  for `T^{tensor n}` they are `4^n I_{4^n}`. Hence both tensors are balanced.
  By Kempf–Ness (committed `round17_k4_subrank` Theorem 9, cited as text),
  balanced tensors are polystable for the `SL` action, their local-GL orbit
  is closed up to scalars, and there is no strict nonzero local-GL
  degeneration. Therefore border subrank equals ordinary subrank and
  degeneration methods cannot produce a different value or obstruction in
  this class.
- **Rank/border rank.** Support of `T^{tensor n}` is `16^n` (upper bound on
  tensor rank). The crossing `{02}|{13}` flattening rank is `16^n`, giving
  border rank `>=16^n`; since border rank `<=` rank `<=` support, both equal
  `16^n` exactly for every `n`.
- **Exact n=1 coordinate boxes.** Exhaustive enumeration of all `16^4 =
  65536` boxes (declared cap) gives maximum coordinate-matching size `2` for
  both tensors, with 48 optimal boxes of size 2; explicit boxes
  `A=[0,1], B=[0,2], C=D=[0,3]` restrict to `<2>_4` exactly after last-leg
  scaling (coefficients `+1` for both here).
- **Exact n=2 monomial box.** The box
  `A=[0,1,4,6,9,10]`, `B=[0,2,8,11,14,15]`, `C=D=[0,3,5,7,12,13]`
  has exactly 6 inside terms forming a matching; for `T_pauli` the
  coefficients are `[+1,+1,+1,-1,-1,+1]`, and last-leg rescaling by these
  values gives `<6>_4` exactly for both tensors. This certifies
  `Q(T_trivial^{tensor 2}), Q(T_pauli^{tensor 2}) >= 6` (the committed
  `round17_tcsf` monomial lower value), so the trivial n=2 interval is
  `[6,16]`.
- **Exact caps actually used.** n=1 box enumeration 65536 boxes; Fourier
  certificates `n=1` (support <=256 for alt) and `n=2` (support <=65536 for
  alt); algebra `n=1,2`; target table `n<=8`; n=1 geometric-rank subset
  table 16 subsets; all rank matrices at most 16x16 (plus n=1 4x4/16x16
  bases) -- no large characteristic polynomials and no unbounded scans.

---

## 9. Honest negatives, open ledger, residual risks

1. **Exact `Q~` open.** `Q~(T_trivial), Q~(T_pauli)` remain open inside
   `[c,4] = [3.571652..., 4]`; whether they are equal is open. Theorem 1
   converts a positive answer to `Q~>c` into attainment of some finite
   target, but no target for `n>=3` is attained or excluded.
2. **Target verdicts.** Target 13 at `n=2` is obstructed for `T_pauli`; the
   same target is open for `T_trivial` (in `[6,16]`). Targets 46, 163, 582
   are open for both tensors. This is not a proof that they are impossible.
3. **No sharper monotone.** All class-K spectral/monotone values on `T_n` are
   `4^n`; non-singleton support functionals have only the interval
   `[c^n,4^n]`; no new universal spectral point with value `<4` or exact
   value `c` is constructed. Theorem 5 shows any complete obstruction of all
   targets would require such a new spectral point of exact value `c`.
4. **Single-copy gaps.** `Q(T_pauli) in {2,3}` (upper bound 3 from M_2);
   exact ordinary `Q(M_m)` for `m=4,8,16,32` is open; only
   `ceil(3m^2/4) <= Q_bar(M_m)=GR(M_m)` and `Q(M_m)<=ceil(3m^2/4)` are used.
   `Q(T_trivial)=2` is imported from committed `R17K4-08` as text, not
   re-proved here.
5. **Finite slice rank.** Asymptotic slice rank root is 4 (CVZ Corollary
   5.7) and partition rank is `4^n`, but finite slice rank values of
   `T^{tensor n}` are not computed; a finite dip below `target_n` is not
   excluded (though it would only obstruct, not construct).
6. **Analytic rank scope.** Analytic rank is a finite-field invariant over
   `F_p` and is not an upper bound for complex subrank without a base-change
   argument; this lane does not use analytic rank. Geometric rank is used
   instead.
7. **Source caveats.** KMZ20 PDF text extraction lost overline/underline
   symbols; the exact inequality chain used is cross-checked in Section 4.
   The 4-tensor geometric-rank extension is prose in KMZ20 Section 2; the
   n=2 obstruction is independent of it. VZ26 is an unrefereed 2026
   preprint used only for interval context. The aiXiv:2612.07631 entry is an
   empty index page and its secondary web summary (claiming
   `Q(M_r)<=r(r+1)/2` while inconsistently reporting `Q_4=9` with
   `r(r+1)/2=10`) is unverified and not used; if true, it would give
   `Q(M_8)<=36<46`, `Q(M_16)<=136<163`, `Q(M_32)<=528<582`, obstructing
   targets n=3..5 for `T_pauli` (and still not touching `T_trivial`), but
   this is recorded only as an unverified caveat.
8. **No priority/novelty overclaim.** The definitions, KMZ geometric rank,
   CVZ quantum/support functionals, Kleinberg/KSS tri-colored rate, Strassen
   matrix multiplication bounds, and committed sibling certificates are
   prior literature or prior lane results. This lane contributes the exact
   finite-witness equivalence, the duplicate-output contraction and n=2
   Pauli obstruction, the exact geometric-rank identities, the class-K
   evaluation and spectral dichotomy, and the exact finite/representation
   certificates.

**Open ledger (`results.json open_ledger`).** Exact `Q~` and equality;
targets `n>=3`; `Q(T_trivial^{tensor 2})` in `[6,16]`; `Q(T_pauli)` in
`{2,3}`; exact `Q(M_m)`; non-singleton support functionals; finite slice
ranks; existence of a new universal spectral point of value `<4` or exact
`c`; exotic ALP26 values; unverified aiXiv claim.

---

## 10. Deterministic reproduction and tests

`python3 -m experiments.round18_coherent_obstruction.run_all` builds the
results dictionary from exact functions in `core.py`/`sections.py`, writes
`data/results.json` (canonical sorted JSON, exact ints/bools/strings only,
no floats or Fraction text) and `manifest.json` with SHA-256 hashes of
`results.json`, all lane source files, `notes.md`, `claims.tsv` and
`tests/test_round18_coherent_obstruction.py`. The test file independently
recomputes the critical certificates (targets/integer inequalities, profiles,
balancedness, partial transpose, Fourier counts, group-algebra tables,
geometric-rank n=1 tables, n=1 box enumeration and n=2 box witnesses),
checks schema/prefix/owner/round, the 14-claim ledger (9 columns, allowed
statuses), hygiene (no forbidden imports/tokens), manifest hashes and
deterministic rebuild equality. Bounded computations certify finite facts
only; every asymptotic claim is either proved symbolically here or cited with
exact version/URL/theorem number.

---

## 11. Sources with exact versions, URLs and theorem numbers

1. **Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam**, *Geometric Rank of
   Tensors and Subrank of Matrix Multiplication*, 35th Computational
   Complexity Conference (CCC 2020), LIPIcs vol. 169, Article No. 35,
   pp. 35:1–35:21, DOI `10.4230/LIPIcs.CCC.2020.35`, full version
   arXiv:2002.09472, URL
   <https://drops.dagstuhl.de/storage/00lipics/lipics-vol169-ccc2020/LIPIcs.CCC.2020.35/LIPIcs.CCC.2020.35.pdf>.
   Fetched response id `my0rruavw1o6qz`. Used: Theorem 1 (body Theorem 6)
   `Q(T) <= GR(T) <= SR(T)`; Theorem 2 (body Theorem 12) border subrank
   `<= GR`; Theorem 3 (body Theorem 17)
   `Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` if `e+h>=l`
   else `eh`, at `e=h=l=m`: `ceil(3m^2/4)`; Remark 18
   `Q(<m,m,m>) <= Q_bar(<m,m,m>) = ceil(3m^2/4)`; Section 2 (Higher-order
   tensors) definition of `GR` for `k`-tensors and prose that results extend
   naturally. Caveat: PDF text extraction loses overlining; numbering is
   intro Theorem 1/2/3 = body Theorem 6/12/17.
2. **Robert Kleinberg**, *A nearly tight upper bound on tri-colored
   sum-free sets in characteristic 2*, arXiv:1605.08416v1, submitted
   26 May 2016, DOI `10.48550/arXiv.1605.08416`,
   <https://arxiv.org/abs/1605.08416>. Fetched response id
   `my0rxtpskbcidq`. Used: definition and Theorem 1/abstract upper
   `6 C(n,floor(n/3))` and lower
   `C(n,floor(n/3)) 2^{-sqrt(16n/3)}` for all sufficiently large `n`
   (used through committed `round17_tcsf`/`round17_coherent` text for the
   exact limit `c=2^{2H_2(1/3)}`).
3. **Robert Kleinberg, Will Sawin, David E. Speyer**, *The Growth Rate of
   Tri-Colored Sum-Free Sets*, arXiv:1607.00047v3 (v1 30 Jun 2016; v3
   6 Jul 2018), Discrete Analysis 2018:12, DOI `10.19086/da.3734`,
   <https://arxiv.org/abs/1607.00047>. Fetched response id
   `my0rxtub6va4vx`. Used: `theta = min_{rho>0}(1+rho+...+rho^{q-1})
   rho^{-(q-1)/3}`; for `q=2`, `theta=3/2^{2/3}=2^{H_2(1/3)}`, so
   `c=theta^2=9/2^{4/3}=(729/16)^{1/3}` (abstract/Theorem 1-2).
4. **Matthias Christandl, Peter Vrana, Jeroen Zuiddam**, *Universal points
   in the asymptotic spectrum of tensors*, arXiv:1709.07851v3, J. Amer.
   Math. Soc. 36(1) (2023) 31–79, DOI `10.1090/jams/996`,
   <https://ar5iv.labs.arxiv.org/html/1709.07851>. Fetched response id
   `my0rr8v4ivaacv`. Used: Section 1.1 (`Q`, `Q~`);
   Theorem 1.1 (spectral theorem); Example 1.4 (gauge points);
   Proposition 1.6 (`Q~=min_phi phi`, `R~=max_phi phi`); Definitions
   2.1–2.3 and Theorem 2.4 (upper support functional `zeta^theta`,
   monotonicity, normalization, submultiplicativity, dimension bound);
   Proposition 2.6 (filtration characterisation); Theorem 3.30 and
   Corollary 3.31 (singleton quantum functionals are universal spectral
   points); Corollary 5.7 (asymptotic slice rank equals
   `min_theta 2^{E^theta(t)}`); Section 4.1 free-diagonal prose; Theorem
   4.4 tight formula (context only).
5. **Jeroen Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (2 Nov 2026),
   <https://ar5iv.labs.arxiv.org/html/2611.34664>. Fetched response id
   `my0rrdm5h1qsaa`. Used: Theorem 1.1 (contractible/path-connected;
   `Delta(s)=[Q~(s),R~(s)]` closed interval); Theorem 1.9 / Theorem 6.8
   (non-crossing upper quantum functionals are spectral points, context
   only). Condition: unrefereed 2026 preprint.
6. **aiXiv:2612.07631**, *A quadratic bound for the exact subrank of
   matrix multiplication*, aiXiv index entry from hexagonmath.org,
   <https://aixiv.online/abs/2612.07631>, fetched response id
   `my0rsd3lh2r6sb`. Fetch returned an almost empty index page; secondary
   web summary claims `Q(M_r)<=r(r+1)/2` and inconsistently `Q_4=9`. Not
   peer-reviewed, not independently verified, **not used** as evidence.
7. **Committed Round-17 lane text/data (read as text only, no imports):**
   `round17_coherent` (Theorem 2.1 coherent/monomial equivalence; interval
   and dense counterexample); `round17_tcsf` (exact monomial asymptotic
   subrank `c`, n=2 `<6>_4` box witness, exact endpoint arithmetic);
   `round17_pauli` (sign gauge; profiles; `C^4` vs `M_2(C)`; 16-cocycle
   classification; Fourier support 16 vs 64; partial-transpose ranks 4 vs
   16); `round17_k4_subrank` (`Q(T_trivial)=2`; `Q(T_pauli) in [2,3]`;
   balanced polystability; contraction/tightness context);
   `round17_endpoint_exact` (profiles, boxes, intervals).
8. **Bibliographic context cited through 1/4:** V. Strassen, *The asymptotic
   spectrum of tensors*, J. Reine Angew. Math. 384 (1988) 102–152;
   V. Strassen, *Degeneration and complexity of bilinear maps*, J. Reine
   Angew. Math. 413 (1991) 127–180; original articles not fetched.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

The balanced 1-uniform rigidity lemma is **refuted** (R18AR-04). PT rank 4 vs16 gives non-LU; non-GL/incomparability follows from R18AR-06/08 determinant GL invariant and full-rank singleton rigidity.
