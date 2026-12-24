# Round-18 lane `round18_coherent_algebra` — algebraic attack on coherent extraction advantage

Owner: `round18-coherent-algebra` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18CALG-` · directory `experiments/round18_coherent_algebra/` ·
test file `tests/test_round18_coherent_algebra.py`.

Commands:

```bash
python3 -m experiments.round18_coherent_algebra.run_all
python3 -m pytest -q tests/test_round18_coherent_algebra.py
```

All central arithmetic is exact: Python `int`, `fractions.Fraction` over `Q`,
GF(2) bitwise-XOR group labels, and integer Hadamard/Pauli matrices. There is
**no floating point, no randomness, no wall clock and no sibling-lane import**
in `__init__.py`, `core.py`, `sections.py`, `run_all.py`, `data/results.json`
or `manifest.json`. Bounded finite computations have declared caps
(`results.json.parameters.caps`) and certify finite facts only; no finite
search is promoted to an asymptotic theorem. Committed sibling lanes are read
as committed text only and never imported or edited.

**Startup web-search / fetch verification.** Executed before any lane file was
created or edited. `web_search` response ids: `my0sqp5heshvhh`,
`my0suu8oc1pq9x`, `my0sv2jc1gxv2r`, `my0swfkw1lrnjq`, `my0t3ktdyvlpjb`.
`fetch_content` response ids: `my0srcra3u0kkd` (ar5iv HTML of
arXiv:1709.07851), `my0sraob3k7jqa` (arXiv:2503.22633 abstract),
`my0swextrbpa30` and `my0swkygiofi9x` (arXiv:2212.01668 abstract and HTML),
`my0sv1xsptfuxp` (arXiv:2604.19872 abstract), `my0sv1u9tgi103`
(arXiv:2612.09548 abstract), `my0sxjfsmcj2tx` (Hexagon hexagon:2612.04515v1
PDF text via `r.jina.ai`), `my0sx87xlrlhuj` (Hexagon abstract page via
`r.jina.ai`), `my0t3ksypw2pon` (arXiv:2002.09472 abstract), `my0t3mld25jxqz`
(ar5iv HTML of arXiv:2002.09472), `my0t3kmc9bc61e` (arXiv:1605.08416 abstract).
Direct DNS resolution of `hexagonmath.org` failed (`EAI_AGAIN`); both failed
attempts and the `r.jina.ai` route are recorded in `results.json`. Exact
versions, URLs and theorem numbers are in Section 11.

Status labels: **proved** (self-contained symbolic argument here plus exact
finite certificates), **independently reproduced** (named external statement
with exact version and independent finite certificate), **conjectural/open**,
**refuted**. No priority over the cited literature or committed sibling lanes
is claimed.

---

## 0. Short verdict

Let `c = 2^{2 H_2(1/3)} = (729/16)^{1/3} = 9/2^{4/3}`, and
`target_n = min{r in Z_{>0} : 16^n r^3 > 729^n}` be the least integer strictly
above `c^n`. Then `target_1..target_8 = 4, 13, 46, 163, 582, 2076, 7415, 26483`.

1. **Quadratic exact-subrank bound (independently audited and reproved).**
   For every field `F` and positive integers `a,b,c`,
   `Q(b,a,c) <= (a+1)bc/(b+c)`. For square `r`,
   `Q_r <= r(r+1)/2`, and strictly `Q_r <= r(r+1)/2 - 1` for even `r`.
   Exact small consequences: `Q(M_2)=2`, `Q(M_3)=6`, `Q(M_4)=9` exactly;
   `21 <= Q(M_8) <= 35`, `45 <= Q(M_16) <= 135`,
   `93 <= Q(M_32) <= 527`, `189 <= Q(M_64) <= 2079`.
   The same statement appears in an unrefereed AI-generated preprint
   `hexagon:2612.04515v1`; our lane supplies a self-contained symbolic audit
   and proof (Section 3) and exact finite certificates, and does not rely on
   the source's Lean archive or odd-side classification.

2. **All requested finite witness targets `n=1..5` are IMPOSSIBLE for
   `T_pauli`.** The duplicate-output contraction gives
   `Q(T_pauli^{tensor n}) <= Q(M_{2^n})`. With `m=2^n` even, the strict even
   quadratic bound gives
   `Q(T_pauli^{tensor n}) <= 2^{n-1}(2^n+1)-1`, equal to
   `2, 9, 35, 135, 527` for `n=1..5`, strictly below
   `target_n = 4, 13, 46, 163, 582`. This independently improves the
   committed Wave-1 geometric-rank obstruction (which gave only `12<13` at
   `n=2` and `48,192,768` at `n=3..5`) and rules out targets 4, 13, 46, 163,
   582 for `T_pauli` (over `Q/C`; the quadratic bound holds over every field).
   At `n=6` the Pauli upper bound is `2079` and `target_6=2076` (gap 3); for
   `n>=7` the bound exceeds `target_n`. Thus `Q~(T_pauli)>c` would require
   attainment of `target_n` at some `n>=6`.

3. **`T_trivial` remains open at `n=2..5`.** From the crossing-cut rank
   `D^2 > D` (`D=4^n`) no `<D>_4` restriction exists, so
   `Q(T_trivial^{tensor n}) <= D-1 = 4^n-1`: `3,15,63,255,1023` at `n=1..5`.
   `target_1=4` is obstructed (`3<4`, and committed exact `Q=2`), while
   targets `13,46,163,582` at `n=2..5` remain open. Certified lower bounds
   from tensor products of the exact boxes `<2>_4` (`n=1`) and `<6>_4`
   (`n=2`) are `2,6,12,36,72,216,432,1296` for `n=1..8`; in particular
   `Q(T_trivial^{tensor 2}) in [6,15]` and
   `Q(T_pauli^{tensor 2}) in [6,9]`.

4. **Single-copy Pauli `Q(T_pauli)=2` independently reproved.** The
   contraction at `n=1` gives `Q(T_pauli) <= Q(M_2) <= 2`; the explicit box
   `<2>_4 <= T_pauli` gives the matching lower bound, so `Q(T_pauli)=2` over
   `Q/C` (reproducing committed `R18Q2P`/`R18Q2A` by a different route).
   Committed `Q(T_trivial)=2` is cited as text; this lane alone gives
   `Q(T_trivial) in [2,3]` (our weaker upper `D-1=3`).

5. **Class-K blindness extended to all particle weights.** Both tensor powers
   are concise (singleton flattening rank `D`) and balanced (unnormalised
   singleton marginal `D I_D`). Hence for **every** `theta in P([4])`:
   Strassen upper support functional `zeta^theta(T_n)=D=4^n` and CVZ quantum
   functional `F_theta(T_n)=D`. At `n=1`, `D=4` **equals** `target_1=4`, so
   this value alone does not obstruct `target_1` (correction of a loose
   strict-inequality phrasing in committed obstruction notes); for `n>=2`,
   `D>target_n` exactly, so class-K values cannot obstruct any target.
   Crossing bipartition distributions `theta in P(B)` and exotic spectral
   points are outside this claim.

6. **Structured basis diagnostics (honest negatives).** Exact integer
   Walsh-Hadamard transforms give `H_4^2=4I`; at `n=1`, `H_4^{tensor 4}`
   maps `T_trivial` to support 16 with all coefficients 16 and `T_pauli` to
   support 64 (`+8` on 48, `-8` on 16); at `n=2` tensor-square distributions
   give supports 256 and 4096. Exhaustive `n=1` coordinate-box enumeration
   (65536 boxes per basis) gives maximum matching 2 for standard
   trivial/Pauli and Fourier trivial (432 raw / 48 reduced optimal boxes),
   but maximum 1 for Fourier Pauli (4992 raw / 64 reduced). Fourier/Pauli
   representation-basis diagnostics are basis-dependent and cannot replace GL
   invariants.

7. **Honest open ledger.** Exact `Q~(T_trivial), Q~(T_pauli)` inside `[c,4]`,
   equality/separation of the two values, targets `n>=6` for `T_pauli`, and
   targets `n>=2` for `T_trivial` remain open. No larger finite coherent
   restriction, non-monomial box witness, exotic spectral point or asymptotic
   improvement was constructed. The quadratic bound is asymptotically only
   `m(m+1)/2`, so it gives `Q~(T_pauli)<=4` and no improvement to the
   asymptotic upper endpoint.

---

## 1. Definitions, fields, hypotheses, caps

- **Labels.** `G=F_2^2={0,1,2,3}`; `a=(a_1,a_2)=((a>>1)&1,a&1)`, addition
  bitwise XOR. `T^{tensor n}` lives on `G_n=(F_2^2)^n = F_2^{2n}` with local
  dim `D=4^n`; copy `j` occupies bits `2j,2j+1`; support is
  `{(A,B,A^B,A^B)}` of size `D^2=16^n`.
- **Tensors.**
  `T_trivial = sum_{a,b} |a,b,a^b,a^b>`;
  `T_pauli = sum_{a,b} (-1)^{a_1 b_2}|a,b,a^b,a^b>`;
  `T_pauli^{tensor n}` has coefficient
  `chi_n(A,B)=prod_{j=1}^n (-1)^{a^{(j)}_1 b^{(j)}_2}` with no cancellations.
- **Restriction / subrank.** `S <= T` iff `S=(A_0 tensor A_1 tensor A_2
  tensor A_3)T` for linear maps; `<r>_4=sum_{j=1}^r e_j^{tensor 4}`;
  `Q(T)=max{r:<r>_4<=T}`; `Q~(T)=lim_n Q(T^{tensor n})^{1/n}` (exists by
  supermultiplicativity/Fekete).
- **Matrix multiplication tensor.**
  `M_m=<m,m,m>=sum_{i,j,k=1}^m E_{ij} tensor E_{jk} tensor E_{ki}` with local
  dimension `m^2`. Rectangular `Q(b,a,c)` is the largest `n` with maps
  `X:F^n->F^{b x a}`, `Y:F^n->F^{a x c}`, `L:F^{b x c}->F^n` satisfying
  `L(X(x)Y(y))=(x_i y_i)_{i=1}^n`; `Q_r=Q(r,r,r)`.
- **Fields.** Finite certificates over `Q` (int/Fraction) and GF(2) labels.
  The quadratic bound is proved over an arbitrary field by base change to
  `F(T)`. Contraction to `M_{2^n}` is over `Q/C` (`char != 2`).
- **Class-K scope.** Particle-weight Strassen upper support functionals
  `zeta^theta` (`theta in P([4])`), particle-weight CVZ quantum functionals
  `F_theta` (`theta in P([4])`), and cut/gauge points. Crossing bipartition
  distributions `theta in P(B)` are outside this lane's spectral claim.
- **Caps** (`results.json.parameters.caps`): target table `n<=8`; sparse
  support `n<=3`; `n=1` box enumeration `65536` per basis (4 bases);
  Fourier local dim `4` directly (n=2 counts from tensor-square product
  distribution); Pauli algebra `n<=2` (16/256 products, max matrix dim 4,
  rank matrix dim 16); MM witness matching `r<=32`; sparse MM restriction
  verification `r<=8`; quadratic integer refinement `r<=64`. Bounded
  computations certify finite facts only.

---

## 2. Target arithmetic and exact finite-witness equivalence

**Claim R18CALG-02.** With `c=(729/16)^{1/3}` and
`target_n=min{r in Z_{>0}:16^n r^3>729^n}`:

(i) `target_1..target_8 = 4,13,46,163,582,2076,7415,26483`, each certified
by the exact integer inequalities `16^n target_n^3 > 729^n` and
`16^n (target_n-1)^3 <= 729^n`.

(ii) Since `r>c^n` iff `r^3>c^{3n}=(729/16)^n` iff `16^n r^3>729^n`,
`Q(T^{tensor n})>=target_n` iff `Q(T^{tensor n})^{1/n}>c`; therefore with
`Q~(T)>=c` (committed monomial/Kleinberg lower bound, read as text),
`Q~(T)>c` iff some `n` has `Q(T^{tensor n})>=target_n`.

(iii) Exact comparison with `D=4^n`: `D=target_1=4` at `n=1` and
`D>target_n` for `n=2..8`. This corrects a loose phrase in committed
`round18_coherent_obstruction` notes asserting `4^n>target_n` for all `n`;
at `n=1` the class-K bound `D=4` equals `target_1` and cannot alone obstruct
`target_1` (the exact `Q=2` and our `D-1=3` bounds do).

---

## 3. Quadratic exact-subrank upper bound: self-contained proof and audit

The following elementary theorem was found stated (without human
verification) in the unrefereed AI-generated note `hexagon:2612.04515v1`.
We audited every step and give a self-contained proof here; all finite
consequences are independently certified.

**Theorem CALG-1.** For every field `F` and positive integers `a,b,c`,
`Q(b,a,c) <= (a+1)bc/(b+c)`. For square `r`, `Q_r <= r(r+1)/2`, and for
even `r`, `Q_r <= r(r+1)/2 - 1`.

*Proof.* Let `n=Q(b,a,c)>=1` with witness maps `X:F^n->F^{b x a}`,
`Y:F^n->F^{a x c}`, `L:F^{b x c}->F^n`, `L(X(x)Y(y))=(x_i y_i)_{i=1}^n`.
Extend scalars to the infinite field `K=F(T)`; the witness persists entrywise.
Write `X_i=X(e_i) in Hom(B,A)`, `Y_j=Y(e_j) in Hom(C,B)` with
`dim A=b, dim B=a, dim C=c`. Output functionals have the form
`M -> tr(M Z_l)` for unique `Z_l in Hom(A,C)` (trace pairing with opposite
matrix units). The identity is equivalent to

```
tr(X_i Y_j Z_l) = 1{i=j=l}   (i,j,l in [n]).          (1)
```

The `X_i`, `Y_j`, `Z_l` are each linearly independent: a relation
`sum_i c_i X_i=0` tested against `Y_j,Z_l` gives `c_j=0` for `j=l`; similarly
for the others.

**Generic basis lemma.** There is a basis `v_1,...,v_a` of `B` (with dual
basis `w_1,...,w_a`) such that, for every subset `I subset [a]` and every
coordinate form `eps_i` of `K^n`,

- `dim U_I` depends only on `|I|=k`, where `U_j` is the span in `(K^n)^*`
  of the `b` entries of `X(x)v_j` (as linear forms in `x`) and
  `U_I=sum_{j in I}U_j`;
- whether `eps_i in U_I` depends only on `i` and `|I|`;
- the analogous statements hold for `V_j` defined from the `c` entries of
  `w_j Y(y)` as forms in `y`.

*Proof of lemma.* For each subset `I` and augmentation `eps_i`, the ranks of
the measurement matrix and its augmentation by `eps_i` are determined by
maximal nonzero minors. These minors are polynomials in the entries of the
basis (for `V_j`, multiply by a power of `det` to clear dual-basis
denominators). Each polynomial is nonzero somewhere on `GL_a` because some
basis attains the corresponding maximal rank. Over the infinite field `K`
the product of these finitely many nonzero polynomials with `det` is nonzero
somewhere; choosing a basis there attains all maxima simultaneously.
Permuting the basis maps any `k`-subset to any other `k`-subset, so for each
fixed augmentation the attained maximal ranks depend only on `k`. Membership
`eps_i in U_I` is equivalent to equality of the augmented and original ranks,
hence depends only on `i` and `k`. (This is the standard Zariski-density
argument; it is explicit here and is not machine-formalized.)

Define `t_i` = least `k` such that `eps_i in U_I` for a `k`-element `I`;
by the lemma every `k`-set works. Similarly define `u_i` from `V_I`.
Injectivity of `X` and `Y` gives `1<=t_i,u_i<=a` (at `k=a`, `U_[a]` contains
all entries of `X(x)`, hence all `eps_i` because `X` is injective; same for
`Y`).

**Lemma A.** `sum_i 1/t_i <= b`, and symmetrically `sum_i 1/u_i <= c`.

*Proof.* Put `d_k=dim U_I` (`|I|=k`) and `m_k=#{i:t_i<=k}`; the same `m_k`
independent coordinate forms lie in every such `U_I`. Fix a `(k+1)`-set `J`
and, modulo the span of those `m_k` forms, consider the `k+1` quotients of
`U_{J\{p\}}` (each of dimension `d_k-m_k`) whose sum is `U_J` (dimension
`d_{k+1}-m_k`). Choose a basis of `U_J` from the union of the `U_j` and keep
a basis of the quotient; each surviving vector lies in `U_{J\{p\}}` for at
least `k` choices of `p` (all `p` except its source index). Counting
incidences gives `(k+1)(d_k-m_k) >= k(d_{k+1}-m_k)`, i.e.
`m_k/(k(k+1)) <= d_k/k - d_{k+1}/(k+1)`. Using
`1/t = 1/a + sum_{k=t}^{a-1} 1/(k(k+1))` and `m_a=n`

```
sum_i 1/t_i = n/a + sum_{k=1}^{a-1} m_k/(k(k+1))
            <= n/a + sum_{k=1}^{a-1} (d_k/k - d_{k+1}/(k+1))
            = d_1 <= b,
```

since `U_j` is spanned by `b` entries. The `u_i` bound is identical with `c`.

**Lemma B.** `t_i+u_i <= a+1` for every `i`.

*Proof.* Take `I` of size `t_i-1` with `eps_i not in U_I`; choose `x` with
`x_i != 0` and `X(x)v_j=0` for `j in I` (a functional vanishing on the
common kernel lies in the row span `U_I`). If `u_i > |I^c|`, then
`eps_i not in V_{I^c}`, so choose `y` with `y_i != 0` and `w_jY(y)=0` for
`j not in I`. Then
`X(x)Y(y)=sum_{j=1}^a (X(x)v_j)(w_jY(y))=0`, contradicting the `i`-th
readout `x_i y_i != 0`. Hence `u_i <= |I^c|=a+1-t_i`.

Finally, by Cauchy-Schwarz `sum_i t_i >= n^2/b` (since `sum 1/t_i <= b`),
and `sum_i u_i >= n^2/c`. Therefore

```
n^2(1/b+1/c) <= sum_i (t_i+u_i) <= n(a+1),
```

so `n <= (a+1)bc/(b+c)`. At `a=b=c=r` this is `n<=r(r+1)/2`.

**Strictness for even `r`.** Since `t_i,u_i<=r`, we have
`sum_i(1/t_i+1/u_i)<=2r`. Also by AM-GM and `t_i+u_i<=r+1`,

```
1/t_i+1/u_i = (t_i+u_i)/(t_i u_i) >= 4/(t_i+u_i) >= 4/(r+1),
```

so `2r >= 4n/(r+1)`, i.e. `n<=r(r+1)/2`. If `r` is even and equality
`n=r(r+1)/2` held, equality would be required throughout: `t_i=u_i` and
`t_i+u_i=r+1` for every `i`, hence `t_i=u_i=(r+1)/2`, impossible for
integer `t_i` when `r` is even. Thus `Q_r <= r(r+1)/2 -1` for even `r`.

**Integer refinement certificate.** For `s=a+1` and any integer
`0<=j<=a`, the same lemma gives

```
s n <= b j(j+1) + c (s-j)(s-j-1).                     (2)
```

For square `r` we evaluate `min_{0<=j<=r} floor(r[j(j+1)+(r+1-j)(r-j)]/(r+1))`
exactly; for `r=2,4,8,16,32,64` this equals `r(r+1)/2-1`, independently
certifying every strict-even bound used below (`results.json
quadratic_subrank_bound.refinement_table`).

*Audit notes.* The only non-algebraic input is the generic basis lemma over
the infinite extension `F(T)`; it uses finite polynomial nonvanishing and
permutation symmetry. No characteristic restriction enters. The source note's
odd-side equality classification and Lean formalization are not used.

---

## 4. Explicit matching witnesses and small exact `Q(M_r)`

For `M_r=sum_{i,j,k} E_{ij} tensor E_{jk} tensor E_{ki}`, a coordinate
matching of size `R` (distinct matrix units in each leg) restricts exactly to
`<R>_3` by coordinate projections plus scalar last-leg rescaling (all
selected coefficients are 1).

- `r=1`: triple `(0,0,0)` gives `<1>_3`.
- `r=2`: diagonal triples `(0,0,0),(1,1,1)` give `<2>_3`.
- `r>=3`: let `m=r-1` and choose the cyclic derangement `pi(i)=1+(i mod m)`
  on `{1,...,m}`; the `3(r-1)` triples
  `(0,i,i), (i,0,i), (i,pi(i),0)` (`1<=i<=r-1`) have pairwise distinct
  matrix units in each leg. Indeed, the leg-0 units are `E_{0i}`, `E_{i0}`,
  `E_{i,pi(i)}` with `i>=1` and `pi(i)>=1`: the three families are distinct
  from each other (first/second/zero pattern) and within each family; the
  other legs are analogous. Hence `<3(r-1)>_3 <= M_r`.

Exact matching and sparse-restriction checks (for `r=2,3,4,8,16,32` matching;
for `r=2,3,4,8` direct diagonal verification) are in `core.py`.

Combining with Theorem CALG-1:

| `r` | upper (int refinement) | constructive lower | status |
|---|---|---|---|
| 2 | 2 | 2 | exact `Q(M_2)=2` |
| 3 | 6 | 6 | exact `Q(M_3)=6` |
| 4 | 9 | 9 | exact `Q(M_4)=9` |
| 8 | 35 | 21 | in `[21,35]` |
| 16 | 135 | 45 | in `[45,135]` |
| 32 | 527 | 93 | in `[93,527]` |
| 64 | 2079 | 189 | in `[189,2079]` |

The prior bounds for context: KMZ geometric rank gives
`Q(M_m)<=Qbar(M_m)=GR(M_m)=ceil(3m^2/4)` (12, 48, 192, 768 for
`m=4,8,16,32`); the CLVW bound recorded in KMZ's introduction is
`Q(M_m)<=m^2-m`; the quadratic bound is strictly stronger for even `m>=4`
and asymptotically only improves the constant in front of `m^2`, leaving
`Q~(M_m)` root `m^2` unchanged.

---

## 5. Duplicate-output contraction and exact Pauli algebra

Let `T_pauli^{tensor n}=sum_{A,B in G_n} chi_n(A,B) e_A tensor e_B tensor
e_{A^B} tensor e_{A^B}` and define the 3-party structure tensor
`S_n=sum chi_n(A,B) e_A tensor e_B tensor e_{A^B}`. Suppose
`<r>_4=(A_0 tensor A_1 tensor A_2 tensor A_3)T`. Applying the all-ones
covector `lambda(e_j)=1` on the output `C^r` of party 3 yields
`<r>_3 = (A_0 tensor A_1 tensor A_2) S_{mu}` with `mu=lambda o A_3`. Because
party 2 and party 3 indices coincide on the support, `S_{mu}` is obtained
from `S_n` by a local map on party 2 (diagonal on the `e_C` basis); hence it
is a restriction of `S_n`, and `r <= Q_3(S_{mu}) <= Q_3(S_n)`. Therefore

```
Q_4(T_pauli^{tensor n}) <= Q_3(S_n).
```

Now `S_n` is the structure tensor of the twisted group algebra
`C^{chi_n}[G_n]`. For `n=1`, mapping
`e_0->I_2, e_1->Z, e_2->X, e_3->ZX` (with `X=[[0,1],[1,0]]`,
`Z=diag(1,-1)`, `ZX=[[0,1],[-1,0]]`) satisfies all 16 products
`P_a P_b = chi_1(a,b) P_{a^b}`, the normalized cocycle identity on all 64
triples, and the four matrices are linearly independent (exact rank 4).
Expanding `S_1` in matrix units gives exactly `4` times
`sum_{i,j,k} E_{ij} tensor E_{jk} tensor E_{ik}`; transposing the third leg
maps this to `4 M_2`, and the scalar 4 is absorbed by a local scaling, so
`S_1` is `GL^3`-equivalent to `M_2`. For `n=2`, tensor products
`P_{a_0} tensor P_{a_1}` (16 matrices of size 4) satisfy all 256 products
and have exact rank 16, giving `C^{chi_2}[F_2^4] ~= M_4(C)`; tensor-product
induction gives `C^{chi_n}[G_n] ~= M_2(C)^{tensor n}=M_{2^n}(C)` and
`Q_3(S_n)=Q(M_{2^n})`. Hence

```
Q(T_pauli^{tensor n}) <= Q(M_{2^n}) <= 2^{n-1}(2^n+1)-1   (n>=1).
```

The last inequality is Theorem CALG-1 with `m=2^n` even.

For the **trivial** cocycle, `S_n` is the multiplication tensor of the
commutative group algebra `C[G_n] ~= C^D`; the exact integer Fourier matrix
is invertible and linearizes convolution, so `S_n` is `GL^3`-equivalent to
`<D>_3` with `Q_3(S_n)=D=4^n`. Any covector `mu` with all nonzero entries
gives `S_{mu}` which is diagonally equivalent to `S_1`, hence also
`Q_3(S_{mu})=D` and the same geometric rank `D`; weighted contractions with
all-nonzero `mu` therefore cannot improve the trivial obstruction. (Covectors
with some zero entries cannot be used for a uniform upper bound because
`S_{mu'}` need not be a restriction of `S_{mu}` when `mu` vanishes on a
basis vector.)

---

## 6. Target verdicts: Pauli obstruction at `n=1..5`

Using `Q(T_pauli^{tensor n}) <= 2^{n-1}(2^n+1)-1` and exact integer target
values:

| `n` | `target_n` | `T_pauli` upper | margin | `T_pauli` status | `T_trivial` upper | `T_trivial` status |
|---|---|---|---|---|---|---|
| 1 | 4 | 2 | -2 | obstructed | 3 | obstructed |
| 2 | 13 | 9 | -4 | obstructed | 15 | open |
| 3 | 46 | 35 | -11 | obstructed | 63 | open |
| 4 | 163 | 135 | -28 | obstructed | 255 | open |
| 5 | 582 | 527 | -55 | obstructed | 1023 | open |
| 6 | 2076 | 2079 | +3 | open | 4095 | open |
| 7 | 7415 | 8255 | +840 | open | 16383 | open |
| 8 | 26483 | 32895 | +6412 | open | 65535 | open |

Thus the four requested finite witness targets at `n=2,3,4,5` (13,46,163,582)
and the `n=1` target 4 are all **impossible for `T_pauli`**. Because
`Q~>c` iff some target is attained, any Pauli witness of coherent extraction
advantage must lie at `n>=6`; at `n=6` the allowed window is `[target_6,
upper] = [2076, 2079]`. For `n>=7` the quadratic upper bound is far above the
target, so this method gives no obstruction there. The asymptotic bound still
only yields `Q~(T_pauli)<=4`.

For `T_trivial`, only `n=1` is obstructed (`D-1=3<4`, plus committed exact
`Q=2`); the upper bound `D-1` is far above `c^n` for all `n>=2` (ratio
`D/c^n=(4/c)^n` grows), so no asymptotic improvement.

---

## 7. `T_trivial` finite upper bound and single-copy values

**`T_trivial` upper `D-1`.** Suppose `<D>_4 <= T_n`. The flattening rank of
`<D>_4` across any cut is `D`; if `A_i:C^D->C^D` are the local maps, then
`rank(A_i)>=D` (otherwise the singleton flattening rank would be `<D`), so
each `A_i` is invertible. Then `T_n` is locally `GL`-equivalent to `<D>_4`,
whose every cut flattening rank equals `D`. But for `T_n` the crossing cut
`{0,2}|{1,3}` flattening is a weighted permutation matrix of size `D^2`
(row `(A,C)` determines `B=A^C` and `D=C` uniquely, and every row/column has
one nonzero), so its rank is `D^2 > D` for `D>=4`. Contradiction. Hence
`Q(T_n)<=D-1`. The same flattening certificates for n=1,2,3 also certify
singleton rank `D`, cut `{01}|{23}` rank `D`, crossing rank `D^2`.

**Single-copy Pauli.** At `n=1`, contraction gives `Q(T_pauli)<=Q(M_2)=2`,
and the exact box `A=[0,1],B=[0,2],C=D=[0,3]` gives `<2>_4<=T_pauli`; hence
`Q(T_pauli)=2` over `Q/C`, an independent route to committed
`R18Q2P`/`R18Q2A`. Committed `Q(T_trivial)=2` (R17K4-08) is cited as text;
our lane alone gives `Q(T_trivial) in [2,3]`.

**Certified lower bounds.** Exact boxes:
- `n=1`: `A=[0,1], B=[0,2], C=D=[0,3]` has inside terms `(0,0,0,0)` and
  `(1,2,3,3)`, coefficients `+1` for both tensors; last-leg scaling is
  trivial; `<2>_4`.
- `n=2`: `A=[0,1,4,6,9,10]`, `B=[0,2,8,11,14,15]`,
  `C=D=[0,3,5,7,12,13]` has inside terms
  `(0,0,0,0),(1,2,3,3),(4,8,12,12),(6,11,13,13),(9,14,7,7),(10,15,5,5)`.
  For `T_trivial` all coefficients `+1`; for `T_pauli` coefficients
  `[+1,+1,+1,-1,-1,+1]`, and last-leg rescaling by these values gives `<6>_4`
  exactly.

Tensor products `<r>_4 tensor <s>_4 = <rs>_4` of valid restrictions are valid
restrictions, so from the certified `n=1` (`2`) and `n=2` (`6`) boxes we get
lower bounds `2,6,12,36,72,216,432,1296` for `n=1..8` (maximizing
`2^a 6^b` over `a+2b=n`). Thus
`Q(T_trivial^{tensor 2}) in [6,15]`, `Q(T_pauli^{tensor 2}) in [6,9]`,
`Q(T_pauli^{tensor 3}) in [12,35]`.

---

## 8. Class-K blindness extended to all particle weights

For `T_n=T_kind^{tensor n}` (`D=4^n`):

- **Concise.** Singleton flattening rank is `D`: each coordinate value occurs
  `D` times in the `D^2`-term support, and rows are disjoint (structural
  certificate for n=1,2,3).
- **Balanced.** Unnormalised singleton marginal is `D I_D` (each value
  occurs `D` times; trace `D^2`); normalized marginal `I_D/D`. Certified
  exactly n=1,2.

**Upper support functionals.** Let `theta in P([4])` with `sum_i theta_i=1`.
For any local bases `C=(C_0,...,C_3)`, let `Phi=supp_C T_n` and let
`P in P(Phi)` be any probability distribution. The projection of `Phi` onto
party `i` has size at least the flattening rank `D` (rows outside the
projection vanish) and at most `dim V_i=D`, hence exactly `D`; therefore
`H(P_i)<=log_2 D` and `H_theta(P)=sum_i theta_i H(P_i)<=log_2 D`. Taking
the maximum over `P` gives `H_theta(Phi)<=log_2 D` for every basis, so
`rho^theta(T_n)<=log_2 D`. In the standard basis, each party label occurs
`D` times in the support, so the uniform distribution on the support has
uniform marginals on `D` labels, giving `H_theta=log_2 D`; hence
`rho^theta(T_n)=log_2 D` and `zeta^theta(T_n)=D` for every `theta in P([4])`.
Exact projection-size checks in standard, Fourier and Pauli bases at `n=1`
all give 4 (`class_k_blindness.projection_sizes_by_basis_n1`).

**Quantum functionals.** `E_theta(T_n)=sup_{g_i in GL} sum_i theta_i
H(Tr_i(g.t))`. Each normalized singleton reduced state lives on a
`D`-dimensional space, so each entropy is at most `log_2 D` and
`E_theta(T_n)<=log_2 D`. At `g_i=identity`, balancedness gives
`Tr_i(T_n)=I_D/D`, entropy `log_2 D`, so the weighted sum equals `log_2 D`;
hence `E_theta(T_n)=log_2 D` and `F_theta(T_n)=D` for every `theta in P([4])`.
By CVZ Theorem 3.30/Corollary 3.31 (particle-weight/singleton bipartition
regime `theta in P_s(B)`), `F_theta=F^theta` is a universal spectral point
when `theta` is a particle weight in `P([4])`; all such points take value
`D=4^n` on both tensors.

**Consequence.** At `n=1`, `D=4=target_1=4`, so this upper bound alone does
not obstruct `target_1`; at `n>=2`, `D>target_n` exactly, so no class-K point
can obstruct any target. Crossing bipartition distributions in `P(B)`,
upper quantum functionals outside the particle-weight/singleton regime
(which are not known universal spectral points), exotic spectral points and
non-K monotones are outside this claim; see the open ledger.

---

## 9. Structured local basis diagnostics at `n=1` and `n=2`

All transforms are exact integer/rational local invertible maps; their
support sizes and coordinate-box maxima are **basis-dependent diagnostics**,
not GL invariants. They are recorded to document that coherent basis changes
can change monomial data dramatically without changing `Q`.

- **Hadamard/Fourier.** `H_4[u][a]=(-1)^{u.a}` has `H_4^2=4I` (exact).
  `H_4^{tensor 4}T_trivial`: support 16, all coefficients `16`, equal to
  `16` times the `(C,D,A,B)`-permuted `T_trivial`. `H_4^{tensor 4}T_pauli`:
  support 64, coefficients `+8` (48) and `-8` (16). At `n=2`, the transform
  is the tensor square of the `n=1` transform (`H_{16}=H_4 tensor H_4`), so
  distributions are products: trivial support 256 all `256`; Pauli support
  4096 with `+64` on `48^2+16^2=2560` entries and `-64` on `2*48*16=1536`
  entries. (Exact check of the `n=1` arrays; `n=2` counts are exact
  combinatorial products, not a dense 65536-entry transform.)
- **Exhaustive `n=1` coordinate-box maxima** (65536 subset quadruples per
  basis, exact): standard `T_trivial` and `T_pauli` both max 2 (432 raw
  optimal boxes, 48 reduced optimal boxes); Fourier `T_trivial` max 2 (432
  raw / 48 reduced); Fourier `T_pauli` max **1** (4992 raw / 64 reduced).
  This is an explicit coherent basis where the monomial box maximum drops
  from 2 to 1 while `Q` remains 2, complementing the committed dense
  coherent counterexample.
- **Pauli/representation basis.** The transition matrix `B` with columns
  vectorised `P_a` in `(E_{00},E_{01},E_{10},E_{11})` is invertible over `Q`;
  transforming the `n=1` four-party tensor by `B^{-1}` gives support 16
  (trivial) and support 64 with coefficients `+1/8` (48) and `-1/8` (16)
  (Pauli). The three-party structure tensor in the Pauli basis expands to
  `4` times `sum E_{ij} tensor E_{jk} tensor E_{ik}` (support 8), giving the
  exact `GL^3`-equivalence to `M_2` used in the contraction.
- **General `n`.** For any invertible local bases of `T_n`, concise-ness
  forces every support projection to have size `D`, so no coherent basis can
  reduce the support-functional value below `D`. This is the only
  basis-independent conclusion we draw.

### Degeneration and slice/partition scope

- **Degeneration.** `T_n` is balanced (unnormalised singleton marginal
  `D I_D`).  By Kempf–Ness (committed `round17_k4_subrank` /
  `round18_coherent_obstruction` result, cited as text) balanced tensors are
  polystable for the `SL` action, their local-`GL` orbit is closed up to
  scalars, and there is no strict nonzero local-`GL` degeneration.  Hence
  border subrank equals ordinary subrank, `Qbar(T_n)=Q(T_n)`, so degeneration
  methods cannot improve or evade the exact restriction bounds above.
- **Partition/slice rank.** The minimum flattening rank over all bipartitions
  of `T_n` is `D=4^n` (singleton and `{01}|{23}` cuts rank `D`; crossing cuts
  rank `D^2`).  Partition rank equals `D`; slice rank is at least partition
  rank and at most `D` (slice party 0 into `D` terms), so slice rank equals
  `D`.  For `n>=2`, `D>target_n`, so neither obstructs any target; at `n=1`,
  `D=target_1=4` is an equality and does not obstruct by itself.
- **Asymptotic slice rank.** The quantum functionals equal `D` for all
  particle-weight `theta in P([4])`; CVZ Corollary 5.7 gives asymptotic slice
  rank root `4` for both tensors, so no finite dip below `D` is obtained here.
- **Tightness scope (CVZ Definition 4.1).** `T_trivial` and `T_pauli` are
  *not* tight in the sense of CVZ Definition 4.1: tightness would require
  injective maps `u_i:I_i->Z` with `u_1(a)+u_2(b)+u_3(a^b)+u_4(a^b)=0` on the
  support.  For each `c=a^b`, `u_1(a)+u_2(b)` would be independent of `a`,
  forcing `u_1(a+c)-u_1(a)` to depend only on `c`; since `G_n` has exponent
  two, `u_1` is constant, contradicting injectivity for `D>=4`.  Hence the
  CVZ tight-tensor equality asymptotic subrank = asymptotic slice rank is not
  available here.
- **Exact reconstruction.** The committed `n=2` search witness box is
  reconstructed exactly (six terms, Pauli coefficients `[+1,+1,+1,-1,-1,+1]`,
  last-leg scaling to `<6>_4`); no new numerical search or optimization is
  run.

---

## 10. Honest negatives, open ledger, residual risks

**Negatives / no-go results (scoped).**
1. `T_pauli` finite targets `4,13,46,163,582` at `n=1..5` are obstructed;
   the geometric-rank contraction bound `3*4^{n-1}` is weaker and only
   obstructed `n=2`.
2. `T_trivial` target `4` at `n=1` is obstructed; no finite witness at
   `n=2..5` is constructed or excluded.
3. Contraction and weighted contractions with all-nonzero covectors are
   GL-equivalent to `<D>_3` (trivial) or `M_{2^n}` (Pauli); they cannot give
   a bound below `D` for trivial or below `Q(M_{2^n})` for Pauli.
4. Class-K values (all particle-weight `theta in P([4])`) equal `D` and are
   blind for `n>=2`; no class-K universal spectral point or geometric-price
   separator is constructed.
5. Fourier/Pauli basis diagnostics are basis-dependent; e.g. Fourier reduces
   the `n=1` Pauli monomial box maximum to 1 while `Q=2`.
6. Exact asymptotic `Q~` remains in `[c,4]` for both tensors; the quadratic
   bound does not improve the asymptotic root (`(m(m+1)/2)^{1/n}->4`).

**Open ledger (`results.json.open_ledger`).**
- Exact `Q~(T_trivial), Q~(T_pauli)` in `[c,4]` and equality/separation.
- `T_pauli` targets `n>=6` (equivalently `Q~(T_pauli)>c` needs some
  `n>=6` with `Q(T_pauli^{tensor n})>=target_n`; at `n=6` the window is
  `[2076,2079]`; for `n>=7` the quadratic margin grows).
- `T_trivial` targets `n=2..5` (`13,46,163,582`) and exact
  `Q(T_trivial^{tensor 2}) in [6,15]`.
- Exact `Q(T_pauli^{tensor n})` for `n=2,3,...` (known `[6,9]`, `[12,35]`).
- Exact `Q(M_5), Q(M_8), Q(M_16), Q(M_32), Q(M_64)`; odd-side equality
  classification of Theorem CALG-1; exact rectangular `Q(b,a,c)`.
- Exotic universal spectral points outside particle-weight class K; crossing
  bipartition upper quantum functionals (not known spectral); non-K
  geometric-price functionals.
- No larger finite coherent restriction, non-monomial box witness or exact
  reconstruction of a numerical search beyond the certified boxes was found.
- `T_pauli` contraction and `Q(T_pauli)=2` are over `Q/C` (`char != 2`);
  characteristic-2 versions are not claimed.

**Residual risks.**
- The quadratic bound theorem is stated in an **unrefereed AI-generated**
  preprint (`hexagon:2612.04515v1`, no human verification reported). We
  audited and reproved the elementary argument self-containedly here and
  certified all finite consequences, but independent human or formal audit is
  still recommended; no priority over the source or prior literature is
  claimed.
- The generic basis lemma uses standard Zariski-density/finite polynomial
  nonvanishing over the infinite extension `F(T)`; the proof is written out
  but not machine-formalized.
- Bounded finite computations only; no finite cap is promoted to an
  unbounded/asymptotic statement.
- Exact `Q~` values, equality of the two tensors, and targets `n>=6`
  (`T_pauli`) / `n>=2` (`T_trivial`) remain open; absence of a witness is not
  a proof of impossibility beyond the stated upper bounds.
- Source caveats: 2026 preprints are unrefereed; Hexagon direct DNS failed
  and text was obtained via `r.jina.ai`; some sources are context only.

---

## 11. Sources: exact versions, URLs, theorem numbers, response ids

1. **Matthias Christandl, Peter Vrana, Jeroen Zuiddam**, *Universal points
   in the asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   *J. Amer. Math. Soc.* 36(1) (2023) 31–79, DOI `10.1090/jams/996`,
   <https://arxiv.org/abs/1709.07851>; fetched ar5iv HTML
   <https://ar5iv.labs.arxiv.org/html/1709.07851>, response id
   `my0srcra3u0kkd`. Used: Section 1.1 definitions (restriction, `<n>`,
   `Q`, `Q~`); Theorem 1.1 (spectral theorem); Example 1.4 (gauge points);
   Proposition 1.6 (`Q~=min_phi`, `R~=max_phi`); Definitions 2.1–2.3,
   Theorem 2.4 (upper support functional `zeta^theta`: monotone, normalized,
   submultiplicative, dimension bound); Proposition 2.6 (filtration form);
   Theorem 3.30 and Corollary 3.31 (`F_theta=F^theta` universal spectral
   point for `theta in P_s(B)` / particle weights on `[k]`); Definition 4.1
   (tight tensors); Corollary 5.7 (asymptotic slice rank over `C`).
2. **Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam**, *Geometric Rank of
   Tensors and Subrank of Matrix Multiplication*, arXiv:2002.09472v3
   (26 Apr 2023), *Discrete Analysis* 2023:1, DOI `10.19086/da.73322`;
   CCC 2020 LIPIcs 169 Article 35, DOI `10.4230/LIPIcs.CCC.2020.35`,
   <https://arxiv.org/abs/2002.09472>; fetched abstract and ar5iv HTML
   response ids `my0t3ksypw2pon`, `my0t3mld25jxqz`. Used: Theorem 1
   `Q(T)<=GR(T)<=SR(T)`; Theorem 2 `Qbar(T)<=GR(T)`; Theorem 3
   `Qbar(<e,h,l>)=GR(<e,h,l>)` formula and consequence
   `Q(M_m)<=Qbar(M_m)=GR=ceil(3m^2/4)`; introduction records the prior CLVW
   bound `Q(M_m)<=m^2-m`.
3. **Robert Kleinberg**, *A nearly tight upper bound on tri-colored sum-free
   sets in characteristic 2*, arXiv:1605.08416v1 (26 May 2016), DOI
   `10.48550/arXiv.1605.08416`, <https://arxiv.org/abs/1605.08416>; fetched
   response id `my0t3kmc9bc61e`. Used only as conditional asymptotic
   context through committed `round17_tcsf`/`round17_coherent` text:
   `6 C(m,floor(m/3))` upper and `C(m,floor(m/3)) 2^{-sqrt(16m/3)}` lower,
   giving `c=2^{2H_2(1/3)}=(729/16)^{1/3}` for both tensors. No finite bound
   in this lane relies on it.
4. **George Vengrovski (AI-generated work)**, *A quadratic bound for the
   exact subrank of matrix multiplication*, `hexagon:2612.04515v1`, Version 1,
   20 Dec 2026, 7 pages, <https://hexagonmath.org/2612.04515v1> and PDF
   <https://hexagonmath.org/pdf/2612.04515v1>. Direct DNS failed; fetched via
   `https://r.jina.ai/...` response ids `my0sxjfsmcj2tx` (PDF text) and
   `my0sx87xlrlhuj` (page). Provenance: "AI systems developed the
   mathematical arguments... No separate human verification is reported."
   Used as a provenance pointer for the statement of Theorem 1/2; our lane
   independently audits and reproves the elementary argument of its Sections
   2–3 in Section 3 above, and does not rely on its Lean archive, its
   odd-side exclusion, or its literature comparisons.
5. **Matthias Christandl, Fulvio Gesmundo, Jeroen Zuiddam**, *A Gap in the
   Subrank of Tensors*, arXiv:2212.01668v2 (24 Nov 2023), *SIAM J. Applied
   Alg. Geom.* 7(4) 742–767 (2023), DOI `10.1137/22M1543276`,
   <https://arxiv.org/abs/2212.01668>; fetched abstract and HTML response ids
   `my0swextrbpa30`, `my0swkygiofi9x`. Context only: subrank gap constants
   `c_k`, balanced-tensor lower bound context (Strassen 1988 Proposition
   3.6); not used for any upper bound here.
6. **Maxim van den Berg, Matthias Christandl, Vladimir Lysikov et al.**,
   *The moment polytope of matrix multiplication is not maximal*,
   arXiv:2503.22633v1 (28 Mar 2025), <https://arxiv.org/abs/2503.22633>;
   fetched abstract response id `my0sraob3k7jqa`. Context only; not used.
7. **Chia-Yu Chang, Fulvio Gesmundo, Jeroen Zuiddam**, *Border subrank of
   higher order tensors and algebras*, arXiv:2604.19872v1 (21 Apr 2026),
   <https://arxiv.org/abs/2604.19872>; fetched abstract response id
   `my0sv1xsptfuxp`. Context only; not used.
8. **arXiv:2612.09548v1** (Shuyang Fan, Ze Wang; boundary of matrix
   multiplication), fetched abstract response id `my0sv1u9tgi103`. Context
   only; not used.
9. **Committed Round-17/18 sibling lanes read as committed text/data only
   (never imported or edited):** `round18_coherent_obstruction` (target
   equivalence, contraction lemma, GR bound, class-K blindness; loose
   `4^n>target_n` phrase corrected here at n=1);
   `round18_algebraic_sep` (class-K/representation context);
   `round18_q2_proof` and `round18_q2_adv` (`Q(T_pauli)=2`, slice-space and
   field scope; our independent contraction proof gives the same over Q/C);
   `round17_tcsf`/`round17_coherent` (monomial/Kleinberg constant and
   boxes); `round17_pauli` (Pauli matrices/profiles).
10. **Elementary arithmetic:** exact integer/Fraction operations in
    `core.py`; no decimal arithmetic, floating point or external library.

**Bounded novelty.** The definitions, asymptotic spectrum/quantum/support
functionals, geometric rank, tri-colored sum-free growth rate and the
unrefereed quadratic-bound statement are prior literature or the cited
Hexagon source. This lane contributes: an independent self-contained audit
and proof of the quadratic subrank bound, exact small `Q(M_2)=2,Q(M_3)=6,
Q(M_4)=9` certificates with explicit matching witnesses, the resulting
Pauli finite-witness obstruction for targets `n=1..5` (4,13,46,163,582),
improved intervals `[6,9]`/`[6,15]`, the `D-1` trivial obstruction,
all-particle-weight class-K blindness, the `n=1` equality correction, and
exact structured-basis diagnostics. No broad priority claim is made.
