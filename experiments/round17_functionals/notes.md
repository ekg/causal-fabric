# Round-17 Wave-1 lane `functionals`

Owner: `round17-functionals` · round 17 · claim prefix `R17FUNC-` ·
owned paths `experiments/round17_functionals/`,
`tests/test_round17_functionals.py` ·
command `python3 -m experiments.round17_functionals.run_all` ·
test command `python3 -m pytest -q tests/test_round17_functionals.py`.

All evidence in this lane is **exact**: `fractions.Fraction` for linear
algebra, ranks, rational geometry and finite spectra; integers for weights
and local dimensions; symbolic/rational statements for logarithms. **No
floating point, randomness, wall clock or sibling-lane imports are used.**
Bounded exact checks support the proofs and never replace the universal
arguments stated in this file.

Status labels: **proved**, **independently reproduced**, **numerically
supported** (unused), **conjectural**, **refuted**.

---

## 0. Summary of mathematical outcome

This lane asks exactly what complete labeled bipartition data determines
about geometric/spectral price functionals, and what escapes.

1. **Determination dichotomy for additive geometric/spectral prices
   (`proved`).** For shared-label products
   `T_w = tensor_{|S|>=2} Delta_S(2)^{tensor w_S}` on `n >= 2` parties,
   the complete labeled bipartition spectral profile `B(T_w)` depends on the
   weight vector `w` only through the cut profile `lambda_w = M w`
   (`M_{U,S} = 1[S crosses U]`). Every spectral point `F` defines a set
   function `f_F(S) = log2 F(Delta_S(2))`, and `F(T_w) = 2^{f_F dot w}`.
   Hence `F` (more generally any additive shared-label price
   `H_f(T_w)=sum_S w_S f(S)`) is determined by `B` on the shared-label class
   **iff `f` lies in the cut span `L_C = rowspace(M)`**, equivalently iff
   `f` satisfies all reflection (Möbius) identities
   `f(S) = sum_{empty != T subset S} (-1)^{|T|} f(T)`.
2. **Exact structural dimensions (`proved`, exact RREF n=3..6).**
   `rank M = 2^{n-1}-1`, `dim ker M = 2^{n-1}-n`; the reflection operator
   `(Tf)(S)=sum_{empty != T subset S} (-1)^{|T|}f(T)` satisfies `T^2=I`
   and has fixed space of dimension `2^{n-1}-1`, equal to `L_C`. The space
   of additive shared-label prices has dimension `2^n-1-n`; the quotient of
   additive price directions **not** determined by complete bipartition
   spectra has dimension `2^{n-1}-n` (n=3:1, n=4:4, n=5:11, n=6:26).
   Explicit same-`B` witness pairs with different additive prices are given
   for n=3,4,5,6 (explicit tensors and flat Gram certificates for n=3,4).
3. **n=3 reflection-defect classification and tripod conditional
   (`proved algebra`; spectral-point existence `conjectural`).** For n=3
   the quotient is one-dimensional, detected by
   `def(f)=f(AB)+f(AC)+f(BC)-2f(ABC)`. Euclidean half-perimeter and
   modular/singleton quantum weights have defect 0; the triple indicator has
   defect -2; the raw tripod-contact values `(2,2,2;8/3)` have defect
   `+2/3`. Thus **if** a spectral point attaining the unverified preprint
   tripod contact `D(1,1,1)=8/3` exists, it lies outside `L_C` and
   necessarily separates the same-`B` pair `T_1=M_2` (three binary EPR
   wires) and `T_2=Delta(4)` (two triple labels) with log-price gap `2/3`
   per copy; the Euclidean price is blind (defect 0).
4. **Euclidean mean width is cut-determined (`independently reproduced`).**
   For every finite Hilbert placement, `W_x` satisfies the reflection
   identity and admits a nonnegative cut decomposition (Round-16 B5
   Lemmas 2-3 / cut-collapse). Hence `f_x = W_x/W_x(J) in L_C`, and the
   Euclidean geometric price `H_x(T_w)=sum_S w_S W_x(S)` is determined by
   `B` on shared-label products. Exact rational triangle certificates are
   recorded.
5. **n=3 convex duality / separation (`proved`).** The cone of planar
   Euclidean mean-width set functions equals the nonnegative cut cone
   `Cone{c_A,c_B,c_C}`, equals the triangle-inequality cone, and every
   triangle-inequality triple is realized by a planar triangle. The cone
   `K_+` of **all** nonnegative cut-determined additive prices is strictly
   larger: `f0=(1,1,10,6)` satisfies reflection and positivity but has cut
   coefficients `(-4,5,5)` and violates `10 <= 1+1`. The Farkas functional
   `ell(f)=f(AB)+f(AC)-f(BC)` is nonnegative on every cut indicator
   (values `2,0,0`) and `ell(f0)=-8<0`, a strict separating hyperplane
   between `K_+` and the Euclidean mean-width cone.
6. **Logarithmic price vs exponentiated spectral functional (`proved`;
   candidate functionals `refuted`).** For scale `W>0`, `F=2^{H/W}` is a
   spectral point iff `H` is restriction-monotone, multiplicative-additive
   under tensor products, normalized `H(1)=0`, and satisfies the
   **direct-sum log-sum-exp law**
   `H(T direct-sum T')=W log2(2^{H(T)/W}+2^{H(T')/W})`.
   Plain direct-sum additivity is a law on `F`, not on `H`. Two natural
   candidates are refuted by exact direct-sum failures: the cut-integral
   exponentiated functional `F=2^{C/W}` gives exact `36 != 32` (`2^C` on
   `T direct-sum T'` vs `(F(T)+F(T'))^2`); the normalized-marginal entropy
   candidate `F_ent=2^{H}` gives exact `F_ent^3=27/2 < 27=(2+1)^3` on
   `EPR_2 direct-sum 2|00>`.
7. **Strict hierarchy beyond bipartite spectra (`proved`).**
   (L0) single-party marginal spectra are strictly weaker than (L1)
   complete labeled bipartition spectra (four-party example with equal
   flat local spectra `(1/2,1/2)` at all parties and cut ranks `1,4,2`);
   (L1) determines exactly the cut-span additive prices, leaving
   `2^{n-1}-n` independent directions undetermined for n>=3; (L1) still
   does not determine the restriction preorder/rank (`M_2` and `Delta(4)`
   have identical complete labeled spectra flat `1/4` with local dims 4,
   yet `rank(M_2)>=5 > 4=rank(Delta(4))`, with a self-contained slice-space
   no-rank-one certificate). Known explicit spectral points (flattening
   ranks, gauge points, singleton-supported quantum functionals, convex
   combinations of cut indicators) all have diagonal set functions in
   `L_C`, so none separates same-`B` shared-label products.
8. **Open equivalence on three parties (`proved conditional on classical
   Strassen facts`; truth value open).** With `T_1=M_2` (locally
   permutation-equivalent to the three-EPR-wire product, verified exactly)
   and `T_2=Delta(4)`, existence of a universal spectral point on 3 parties
   whose diagonal set function is outside `L_C` is equivalent to
   `R_asy(M_2)>4`, hence to `omega>2`, using classical
   `Q_asy(M_2)=4`, `R_asy(M_2)=2^omega` and Strassen duality. Since the best
   general lower bound is `omega>=2`, existence of a non-cut universal
   spectral point on three parties is open. This is a precise
   determination/impossibility link between "geometric information beyond
   bipartite spectra" and a major open problem.

---

## 1. Definitions, axioms and source reconstruction

### 1.1 Parties, cuts, shared labels

Party set `[n] = {0,...,n-1}`. A **hyperedge** is a subset `S subset [n]`
with `|S| >= 2`; there are `E = 2^n - 1 - n` of them. A **nontrivial
unordered cut** is `U | U^c` with `U` nonempty proper; we represent it by
the unique side containing party `0`; there are `C = 2^{n-1}-1` cuts.
`c_U(S) = 1` if `S` meets both `U` and `U^c`, else `0`.

The **cut-incidence matrix** `M^(n)` has `M_{U,S} = c_U(S)`; rows cuts,
columns hyperedges. For a nonnegative integer weight vector
`w = (w_S)` on hyperedges,

```
T_w = tensor_{|S|>=2} Delta_S(2)^{tensor w_S},
```

where `Delta_S(q) = sum_{j=1}^q tensor_{s in S} e_j` with one-dimensional
factors outside `S` (OpenAI `prices.tex` convention). `T_w` has weight
`w_S` on each hyperedge. Local dimension at party `i` is
`d_i(w) = 2^{sum_{S contains i} w_S}`.

### 1.2 Spectral points and prices (source-audited axioms)

From OpenAI `prices.tex` (fetched raw LaTeX, November 24, 2026 edition;
`Theorem 1.1`, label `thm:main`, and `sec:spectra`) and CVZ
arXiv:1709.07851v3/JAMS 36(1) 2023 31-79:

A **spectral point** `F` on a fixed finite party set `J` assigns a
nonnegative real number `F(T)` to every tensor, satisfies:

- normalization `F(0)=0`, `F(1)=1`;
- restriction monotonicity: `S <= T` (local linear maps take `T` to `S`)
  implies `F(S) <= F(T)`;
- tensor multiplicativity: `F(X tensor Y) = F(X) F(Y)`;
- direct-sum additivity: `F(X direct-sum Y) = F(X) + F(Y)`.

Consequently `F(Delta_J(r)) = r` (the diagonal unit tensor is the direct
sum of `r` copies of the unit). The **logarithmic price** is
`H(T) = log2 F(T)`; tensor products add prices, restriction can only
decrease them, and direct-sum additivity becomes the log-sum-exp law
`H(X direct-sum Y) = log2(2^{H(X)} + 2^{H(Y)})`.

For a subset `S subset J`, the paper explicitly warns (paragraph
"Normalization on subsets"): extending `Delta_S(q)` by trivial slots gives
`G(Delta_S(q)) = q^e` with `e = delta(S)` (the shared-label price), and
`G^{1/e}` is the spectral point on `S`. In particular a padded subset
diagonal is **not** in general the full diagonal `Delta_J(q)`, because its
direct-sum blocks share the trivial local spaces outside `S`; only
`F(Delta_J(q)) = q` is forced by the normalization.

### 1.3 The diagonal set function `f_F`

For a spectral point `F` on `J`, define

```
f_F(S) = log2 F(Delta_S(2))       (nonempty S subset J).
```

**Lemma 1 (`R17FUNC_Subset_diagonal_normalization`, proved).**
`f_F({i}) = 0`, `f_F(J) = 1`, `0 <= f_F(S) <= 1`, and for every integer
`q >= 0`, `F(Delta_S(q)) = q^{f_F(S)}`.

Proof. Any nonzero rank-one tensor is mutually restriction-equivalent to
the unit tensor `1` (local maps send a nonzero vector to the unit and back),
so `F = 1` on rank-one tensors; a singleton diagonal is a nonzero local
vector, hence `f_F({i})=0`. Collapsing the trivial legs maps
`Delta_J(2)` to `Delta_S(2)`, so restriction monotonicity gives
`F(Delta_S(2)) <= F(Delta_J(2)) = 2`, hence `f_F(S) <= 1`; nonnegativity is
built into `F`. For `q >= 1`, choose integers `a,b` with
`2^a <= q^b <= 2^{a+1}`; monotonicity of diagonal dimensions gives
`Delta_S(2^a) <= Delta_S(q^b) <= Delta_S(2^{a+1})` (here `Delta_S(q^b) =
Delta_S(q)^{tensor b}`). Multiplicativity yields `F(Delta_S(2^m)) =
F(Delta_S(2))^m = 2^{m f_F(S)}`, so
`2^{a f} <= F(Delta_S(q))^b <= 2^{(a+1)f}`. Taking `b`-th roots with
`a/b -> log2 q` as `b -> infinity` gives `F(Delta_S(q)) = q^{f_F(S)}`
(if `f=0`, the squeeze gives `1 <= F(Delta_S(q)) <= 1`). QED.

Thus every spectral point induces a singleton-zero set function on
hyperedges, with full-set value 1.

---

## 2. Structural theorem: cut span, rank, reflection space

### 2.1 Statement (`R17FUNC_Cut_incidence_rank_reflection_space`, proved)

For `n >= 2` (with `n>=3` for the non-trivial kernel):

1. `rank M^(n) = 2^{n-1} - 1`, `dim ker M^(n) = 2^{n-1} - n`.
2. The reflection operator on hyperedge set functions
   `(Tf)(S) = sum_{empty != T subset S} (-1)^{|T|} f(T)`
   satisfies `T^2 = I`; `dim Fix(T) = 2^{n-1} - 1`; and
   `Fix(T) = L_C := rowspace(M^(n))`.
3. Hence a set function `f` on hyperedges lies in `L_C`
   (`f(S) = sum_U alpha_U c_U(S)`) iff all **reflection identities**
   `f(S) = sum_{empty != T subset S} (-1)^{|T|} f(T)` hold.

### 2.2 Proof details

**Involution.** For hyperedges `U subset S`, the matrix entry is
`T_{S,T}=(-1)^{|T|}`. The `(S,U)` entry of `T^2` is

```
sum_{U subset T subset S} (-1)^{|T|}(-1)^{|U|}
 = (-1)^{|U|} sum_{W subset S\U} (-1)^{|W|}
 = delta_{U,S}.
```

Since `|U|>=2`, every intermediate `W subset S\U` keeps `|U|+|W|>=2`, so
no hyperedge is omitted; hence `T^2=I`.

**Dimension of the fixed space.** `T` is an involution, so it is
diagonalizable over `Q` with eigenvalues `+1,-1`. Its trace is the sum of
diagonal entries `(-1)^{|S|}` over hyperedges:
`(# nonempty even subsets) - (# odd subsets) = (2^{n-1}-1) - 2^{n-1} = -1`.
The total dimension is `E = 2^n - 1 - n`. Since the `+1` and `-1`
eigenspace dimensions sum to `E` and differ by `trace(T)=-1`,
`dim Fix(T) = (E - 1)/2 = (2^n - n - 2)/2 = 2^{n-1} - 1` (since `n>=2`
makes `2^n - 2` even).

**Cut indicators are reflection functions.** For nonempty `S` and a proper
nonempty cut `U`, `c_U(S) = 1 - 1[S subset U] - 1[S subset U^c]`. On
nonempty subsets, `T 1 = -1` (since `sum_{empty != T subset S}(-1)^{|T|}
= (1-1)^{|S|}-1 = -1`). For `g_A(S)=1[S subset A]`,

```
(T g_A)(S) = sum_{empty != T subset S, T subset A} (-1)^{|T|}
 = -1  if S intersects A, else 0.
```

Therefore `T c_U(S) = -1 + 1[S intersects U] + 1[S intersects U^c] = c_U(S)`
for every nonempty `S`. So `L_C subset Fix(T)`.

**Linearity independence of cuts.** Suppose
`sum_{unordered cuts U} alpha_U c_U(S) = 0` for all hyperedges `S`. Fix
one representative orientation of each cut and extend `alpha` symmetrically.
Set `mu_U = alpha_U/2` on both orientations. Then for all nonempty `S`,
`0 = sum_U mu_U (g_J(S) - g_U(S) - g_{U^c}(S))`, i.e. in the span of the
functions `g_A(S)=1[S subset A]` (`A` proper nonempty or `A=J`),
`(sum_U mu_U) g_J - sum_{proper U} mu_U(g_U+g_{U^c}) = 0` on hyperedges.

The functions `g_A` for `|A|>=2` are linearly independent on hyperedges:
if `sum β_A g_A = 0` and some `β_A != 0`, choose a maximal (by inclusion)
`A` with `β_A != 0`; evaluating at `S=A` leaves only `B superset A`, all
strict supersets having `β=0` by maximality, so `β_A=0`, contradiction.
`g_A` for singleton `A` is zero on hyperedges. Since `g_J` is distinct
from the proper `g_A`, all coefficients vanish: `mu_U=0` for every proper
non-singleton `U` directly, and for singleton `U={i}` its complement
`J\{i}` has size `n-1>=2` for `n>=3`, whose coefficient is `mu_{J\{i\}}`,
so `mu_{\{i\}}=0`; finally `sum mu_U=0` gives nothing further and all cuts
vanish. For n=2 there is one cut and independence is immediate. Thus
`dim L_C = C = 2^{n-1}-1`. Combined with `L_C subset Fix(T)` and
`dim Fix(T)=2^{n-1}-1`, equality holds. QED.

Exact rational RREF verifies all statements for n=2..6
(`results.json["structural_ranks"]`, 0 mismatches; e.g. n=6: E=57, C=31,
rank 31, kernel 26, reflection nullity 31, `T^2=I`, spaces equal).

---

## 3. Determination dichotomy and dimension of undetermined directions

### 3.1 Flat-spectrum lemma for shared-label products (`proved`)

For `T_w = tensor_S Delta_S(2)^{tensor w_S}` and a cut `U | U^c`:

- each binary bookkeeping label `S` crossing `U` contributes the two-term
  bipartite state `|0_{S cap U}>|0_{S cap U^c}> + |1>|1>` (after grouping
  the parties on each side), whose reduced density on either side has
  eigenvalues `(1/2,1/2)`;
- a label `S` wholly inside `U` contributes a rank-one pure factor on the
  `U` side; a label wholly inside `U^c` is traced out and contributes a
  scalar factor;
- tensor products multiply reduced density matrices, so the normalized
  reduced density matrix on `U` has rank
  `R_U(w) = 2^{lambda_w(U)}`, `lambda_w(U) = sum_{S crosses U} w_S`, and
  all `R_U` nonzero eigenvalues equal `1/R_U`.

Thus the complete labeled bipartition spectral profile is
`B(T_w) = (flat 1/2^{lambda_w(U)} on rank 2^{lambda_w(U)})_{U}` together
with local dimensions `d_i(w)=2^{sum_{S contains i}w_S}` (which are
recovered from singleton cuts since `c_{\{i\}}(S)=1[i in S]` for
`|S|>=2`). In particular

```
B(T_w) = B(T_w')  <=>  M w = M w'.
```

Exact Gram-matrix certificates for n=3,4 (`flat_gram_certificate`: verifies
`G^2 = c G` with `c=trace/rank` and exact `rank=2^{lambda}`) confirm the
lemma on the explicit tensors.

### 3.2 Determination theorem (`R17FUNC_Determination_dichotomy`, proved)

Let `F` be a spectral point on `J=[n]`. For `T_w`,

```
F(T_w) = prod_S F(Delta_S(2)^{tensor w_S})
       = prod_S (2^{f_F(S)})^{w_S} = 2^{sum_S w_S f_F(S)},
```

by tensor multiplicativity and Lemma 1. More generally an additive
shared-label price is `H_f(T_w)=sum_S w_S f(S)`.

Then `F(T_w)` (resp. `H_f(T_w)`) is a function of `B(T_w)` on the
nonnegative integer shared-label class iff

```
M w = M w'  =>  sum_S (w_S-w'_S) f(S) = 0,
```

i.e. iff `f` is orthogonal to `ker M`, i.e. iff `f in (ker M)^perp =
rowspace(M) = L_C`.

- **Sufficiency:** if `f = sum_U alpha_U c_U`, then
  `sum_S w_S f(S) = sum_U alpha_U (M w)_U`, a function of `lambda_w`, hence
  of `B`.
- **Impossibility/escape:** if `f not in L_C`, choose `w in ker M` with
  `f dot w != 0`. No column of `M` is zero (every hyperedge `|S|>=2` is
  crossed by some cut), so `w` has positive and negative entries; split
  `w = p - q` into nonnegative integer vectors `p,q`, both nonzero. Then
  `M p = M q`, so `T_p, T_q` have **identical complete labeled bipartition
  spectra** (same local dimensions and same flat spectra on every labeled
  cut), while `H_f(T_p)-H_f(T_q)=f dot w != 0`. For tensor powers
  `T_p^{tensor t}, T_q^{tensor t}`, `B` still agrees (`lambda` scales by
  `t`) and the additive log gap is `t(f dot w)`, hence unbounded linearly
  in `t`; for a multiplicative spectral point the ratio is
  `2^{t(f dot w)}`.

### 3.3 Dimension of the undetermined quotient (`R17FUNC_Undetermined_dimension_count`, proved)

Hyperedge space dimension `E=2^n-1-n`; determined subspace `L_C` dimension
`2^{n-1}-1`; quotient dimension

```
E - (2^{n-1}-1) = 2^{n-1}-n = dim ker M.
```

Values: n=3: `1`; n=4: `4`; n=5: `11`; n=6: `26` (exact RREF confirms).
For n=2 the quotient is 0 (one cut, one hyperedge, `M=[1]`).

Interpretation: the complete labeled bipartition spectral profile has
exactly `2^{n-1}-n` independent additive-price degrees of freedom that it
cannot see. These are not infinitely many; they are precisely the
hyperedge weight relations in `ker M`.

---

## 4. Explicit same-`B`, different-price witnesses

`results.json["kernel_and_determination_exhibits"]` records exact kernel
bases, triple-relation spans, extra quotient bases and canonical witnesses.

| n | E | C | ker dim | triple relations (span) | extra quotient | canonical witness |
|---|---:|---:|---:|---:|---:|---|
| 3 | 4 | 3 | 1 | 1 (1) | 0 | `k3=(+1,1,1 on AB,AC,BC; -2 on ABC)` |
| 4 | 11 | 7 | 4 | 4 (4) | 0 | local triple relation on `{0,1,2}` |
| 5 | 26 | 15 | 11 | 10 (10) | 1 | `k5`: +1 on all 10 triples, -3 on all 5 quads, +6 on full set |
| 6 | 57 | 31 | 26 | 20 (20) | 6 | six exact quotient vectors from RREF (values in -4..4) |

For every witness the positive/negative split `p,q` has:

- identical cut profile `M p = M q` (and identical local dimensions);
- identical normalized spectral signature (flat spectra on all labeled
  cuts, exact ranks);
- explicit tensor Gram certificates for n=3 and n=4 (all cuts flat with
  `G^2 = c G`, rank `2^{lambda_U}`);
- nonzero price gap for any `f` not in `L_C` pairing nontrivially with the
  witness.

Selected exact witness data:

- **n=3:** `p=(w_AB,w_AC,w_BC,w_ABC)=(1,1,1,0)` (product of three binary
  EPR wires) vs `q=(0,0,0,2)` (two binary triple labels, `Delta(4)`).
  Both have local dimensions `(4,4,4)`, cut profile `(2,2,2)`, flat
  normalized spectra `1/4` on rank 4 at every cut (explicit 4×4×4 tensors
  checked). Price gap under a set function `f` is
  `f(AB)+f(AC)+f(BC)-2f(ABC)=def(f)`.
- **n=4:** `p` = three pair labels on `{0,1,2}` vs `q` = two triple labels
  on `{0,1,2}`; local dimensions `(4,4,4,1)`, cut profile
  `(2,2,2,0,2,2,2)` on the 7 canonical cuts, flat spectra; explicit 4×4×4
  tensors (party 3 trivial) checked.
- **n=5:** `p` = all 10 triples weight 1 plus full 5-set weight 6 (16
  binary labels); `q` = all 5 quads weight 3 (15 binary labels); local
  dimensions `(2^12,...,2^12)`, cut profile entries 12 on singleton and
  4-set? cuts and 15 on 2|3 cuts (see results.json); `k5` verified in
  `ker M` and outside the 10-dimensional triple-relation span.
- **n=6:** kernel dimension 26 = 20 triple relations + 6 quotient vectors;
  each quotient vector splits into a nonnegative pair with identical cut
  profile and local dimensions, verified exact.

These are exact finite witnesses and also immediate instances of the
universal rank/kernel proof; no bounded scan is used to prove the general
statement.

---

## 5. n=3 reflection defect and the conditional tripod contact

For n=3, `Hyperedges = {AB,AC,BC,ABC}` and `ker M = span{k3}` with
`k3=(1,1,1,-2)`. Hence for any additive shared-label price `f`, the class
modulo cut-determined prices is completely detected by

```
def(f) = f(AB)+f(AC)+f(BC) - 2 f(ABC) = f dot k3.
```

Exact table (`results.json["reflection_defect_n3"]`):

| set function | values `(AB,AC,BC;ABC)` | `def(f)` | reflection? |
|---|---|---:|---|
| Euclidean 3-4-5 half-perimeter | `(3,4,5;6)` | 0 | yes |
| modular equal weights `(1/3,1/3,1/3)` | `(2/3,2/3,2/3;1)` | 0 | yes |
| cut indicator `c_A` | `(1,1,0;1)` | 0 | yes |
| triple indicator | `(0,0,0;1)` | -2 | no |
| tripod contact raw | `(2,2,2;8/3)` | `+2/3` | no |
| tripod contact normalized `f(J)=1` | `(3/4,3/4,3/4;1)` | `+1/4` | no |

The tripod contact value `8/3` comes from the Round-16 reconstruction of
the unverified preprint lower-bound chain (`D_*(1,1,1)=3-1/3=8/3`). It is
**not** proved here and is not used as a premise. The exact algebra shows:
if any spectral point `F` has `f_F(AB)=f_F(AC)=f_F(BC)=2`, `f_F(ABC)=8/3`
(or any values with `def != 0`), then by the determination dichotomy it must
separate the same-`B` calibration pair `T_1=M_2` and `T_2=Delta(4)` with
log-price difference `def(f)=2/3` per copy. Conversely the Euclidean
half-perimeter functional has `def=0` and is blind to the same pair. This
recovers structurally the Round-16 tripartite calibration separation,
without silently promoting the preprint contact value.

---

## 6. Euclidean mean width, n=3 convex duality and separation

### 6.1 Euclidean determination (`R17FUNC_Euclidean_mean_width_determined`, independently reproduced)

For a finite placement `x` in a real Hilbert space, Gaussian mean width
`W_x(S) = sqrt(2 pi) E max_{i in S} <g,x_i>` satisfies the reflection
identity `W_x(S) = sum_{empty != T subset S} (-1)^{|T|} W_x(T)` (Round-16
B5 Lemma 2) and the nonnegative cut decomposition
`W_x(S) = sum_U lambda_x(U) c_U(S)`, `lambda_x(U) >= 0` obtained from
integrating 1D width gap indicators (Round-16 B5 Lemma 3; cut-collapse).
Hence `f_x(S)=W_x(S)/W_x(J) in L_C` and the Euclidean price
`H_x(T_w)=sum_S w_S W_x(S)` is determined by `B(T_w)` on shared-label
products. This is the positive half of the Round-17 central problem for
Euclidean geometry on the shared-label class.

Exact rational polygon values recorded in `results.json`:
3-4-5 triangle sides `(3,4,5)` half-perimeter `6`; 5-5-6 triangle
sides `(5,5,6)` half-perimeter `8`; 13-14-15 triangle sides `(13,14,15)`
half-perimeter `21`; all have nonnegative cut coefficients and satisfy
reflection.

### 6.2 n=3 cone characterization (`R17FUNC_N3_convex_duality_separation`, proved)

For a reflection function on n=3 write `f = c_A c_A + c_B c_B + c_C c_C`;
inverting the 3×3 system gives

```
c_A = (f(AB)+f(AC)-f(BC))/2,  c_B=(f(AB)+f(BC)-f(AC))/2,
c_C = (f(AC)+f(BC)-f(AB))/2.
```

Thus `c_U >= 0` for all cuts is exactly the three triangle inequalities on
the pair values, and `f(ABC)=c_A+c_B+c_C=(f(AB)+f(AC)+f(BC))/2`.

- **K_E (planar Euclidean mean-width functions)** for n=3 is exactly
  `Cone{c_A,c_B,c_C}`: every such `f` has pair values satisfying triangle
  inequalities, hence is realized by a planar (possibly degenerate)
  triangle with those side lengths; the Cauchy half-perimeter formula gives
  `W_2({A,B,C})=(f(AB)+f(AC)+f(BC))/2=f(ABC)` and matches pairs. Exact
  rational realizations: 3-4-5 `(0,0),(3,0),(0,4)`; 5-5-6
  `(0,0),(6,0),(3,4)`; 13-14-15 `(0,0),(14,0),(5,12)`.
- **K_+ (positive cut-determined additive prices)** is
  `{f in L_C : f(S)>=0 for all hyperedges}`. Strictly larger: choose
  `f0=(f(AB),f(AC),f(BC),f(ABC))=(1,1,10,6)`. It satisfies reflection
  `1+1+10=2*6` and `f0>=0` on every hyperedge, but has cut coefficients
  `c_A=-4, c_B=5, c_C=5`, violating the triangle inequality `10<=1+1`.
- **Farkas separation.** `ell(f)=f(AB)+f(AC)-f(BC)` satisfies
  `ell(c_A)=2`, `ell(c_B)=0`, `ell(c_C)=0` (all `>=0`, and hence `>=0` on
  the whole cone `K_E`), while `ell(f0)=-8<0`. Therefore `ell` separates
  `K_+` from `K_E`: not every admissible positive cut-determined additive
  price is realizable as a Euclidean mean width on 3 parties.

The Euclidean determination theorem still holds for all `f in L_C`, so the
separation is about *geometric realizability*, not about determination by
`B`: `f0` is fully determined by `B` yet requires a non-Euclidean geometric
realization (or remains an abstract additive price).

---

## 7. Logarithmic prices vs exponentiated spectral functionals

### 7.1 Exact equivalence (`R17FUNC_Log_price_vs_exponentiated_spectral_point`, proved)

Let `H` be a positive real functional on nonzero tensors in a tensor
semiring and `W>0`. Put `F(T)=2^{H(T)/W}` (and `H(0)=-infinity`). Then
`F` satisfies `F(0)=0`, `F(1)=1`, restriction monotonicity, tensor
multiplicativity and direct-sum additivity iff `H` satisfies:

1. `H(1)=0`;
2. restriction monotonicity `H(S)<=H(T)` for `S<=T`;
3. tensor additivity `H(T tensor T')=H(T)+H(T')`;
4. direct-sum **log-sum-exp**:
   `H(T direct-sum T') = W log2(2^{H(T)/W}+2^{H(T')/W})`.

Proof: substitute `F=2^{H/W}` into the four axioms and take base-2
logarithms; each equation is equivalent termwise. In particular the
familiar "direct-sum additivity" axiom is on `F`, not plain additivity on
the log price `H`. Testing linear additivity `H(T direct-sum T')=H(T)+H(T')`
is a category error; it fails even for the diagonal family where the correct
law yields `log2(q1+q2)=log2(q1+q2)` (exact checked for `q1,q2 <= 8`).

### 7.2 Cut-integral candidate refuted (`R17FUNC_Direct_sum_counterexamples`, refuted)

The Round-16 cut-integral heuristic defines, for collinear sites
`0,1,2` with unit gaps and `W=2`,

```
C(T) = sum_{prefix cuts} log2 rank(flattening),     F_C(T) = 2^{C(T)/W}.
```

Exact recomputation on round-16 sparse tensors:

- `T` (dims `(2,2,4)`; support `(0,0,0),(0,1,1),(1,0,2),(1,1,3)`):
  prefix ranks `(2,4)`, `2^{C(T)}=8`;
- `T'` (dims `(4,2,2)`; support `(0,0,0),(1,0,1),(2,1,0),(3,1,1)`):
  prefix ranks `(4,2)`, `2^{C(T')}=8`;
- `T direct-sum T'` (dims `(6,4,6)`): prefix ranks `(6,6)`,
  `2^{C(T direct-sum T')}=36`.

Since `W=2`, `F_C(T)^2=2^{C(T)}=8`, `F_C(T')^2=8`, and direct-sum
additivity would require `(F_C(T)+F_C(T'))^2=4*8=32`, but the actual value
is `F_C(T direct-sum T')^2=2^{C(T direct-sum T')}=36`: exact mismatch
`36 != 32`. On the log side `C` is additive under the grouped tensor
product (ranks multiply) and monotone under restriction, but it violates
the log-sum-exp law required for a spectral point. Thus `F_C` is
normalized, tensor-multiplicative and restriction-monotone but fails
direct-sum additivity.

### 7.3 Entropy-exponential candidate refuted (`refuted`)

The normalized-marginal entropy candidate `F_ent(T)=2^{H(rho_1(T))}`
(party-1 marginal, normalized) is multiplicative under tensor products
(entropy additive) and normalized on rank-one tensors, but fails
direct-sum additivity and is not well-defined on semiring equivalence
classes if relative norms vary. Exact rational example:

- `T = EPR_2 = Delta_{\{1,2\}}(2)`: normalized marginal spectrum `(1/2,1/2)`,
  `H=1`, `F_ent(T)=2`;
- `T' = 2|00>` on 1-dimensional local spaces: spectrum `(1)`, `H=0`,
  `F_ent(T')=1`;
- `T direct-sum T'` has party-local dimension 3 and normalized marginal
  spectrum `(1/6,1/6,2/3)`, so
  `H = -2*(1/6)log2(1/6) - (2/3)log2(2/3) = log2 3 - 1/3` and
  `F_ent(direct sum) = 3 * 2^{-1/3}`. Cubing the exact positivity
  comparison: `F_ent^3 = 27/2 < 27 = (2+1)^3 = (F_ent(T)+F_ent(T'))^3`.
  Hence `F_ent(T direct-sum T') != F_ent(T)+F_ent(T')`.

Both counterexamples are exact rational/integer certificates; they show
why admissible spectral functionals must be checked against the
log-sum-exp/convexity law, not against naive additivity.

---

## 8. Hierarchy of geometric information beyond bipartite spectra

### 8.1 Levels

- **L0:** single-party marginal spectra (singleton cuts `{i}`).
- **L1:** complete labeled bipartition spectral profile
  `B(T)=(Spec rho_U(T))_{all nontrivial cuts U}` including multiplicities,
  zero eigenvalues and labels.
- **L2:** all additive prices on products of shared labels (`f` on
  hyperedges), with `B` determining exactly `L_C`.
- **L3:** all spectral points / restriction preorder / tensor rank on all
  tensors.

Proved strict separations (`R17FUNC_Hierarchy_beyond_bipartite`):

1. **L0 does not determine L1.** For n=4, the tensors
   `EPR_{01} tensor EPR_{23}`, `EPR_{02} tensor EPR_{13}` and
   `Delta_{0123}(2)` all have local dimensions `(2,2,2,2)` and flat
   normalized local spectra `(1/2,1/2)` at every party. Yet the cut
   `01 | 23` (canonical U=3) has ranks `1`, `4`, `2` respectively (exact
   profiles recorded).
2. **L1 determines L2 exactly modulo `2^{n-1}-n` directions.** By the
   determination dichotomy, the additive prices visible to `B` are exactly
   `L_C` (dimension `2^{n-1}-1`); the invisible quotient has dimension
   `2^{n-1}-n` (n=3:1, n=4:4, n=5:11, n=6:26), with explicit same-`B`
   witness pairs in §4. On n=3 this single invisible direction is the
   reflection defect (tripod/curvature direction).
3. **L1 does not determine L3.** `M_2` and `Delta(4)` have identical
   complete labeled bipartition spectra: local dims `(4,4,4)`, every cut
   rank 4 with flat normalized spectrum `1/4` (exact Gram certificates).
   Yet `rank(Delta(4))=4`, while the party-0 slice space of `M_2` has
   dimension 4 and contains **no nonzero rank-one matrix**: every linear
   combination of the four slices has a `2 x 2` scalar block
   `lambda_{s,p} I_2`, hence rank `>=2`; therefore
   `rank(M_2) >= 5 > 4`, so `M_2` is not a restriction of `Delta(4)`. (The
   exact rank 7 of matrix multiplication is classical and not needed.)
   Thus complete bipartition spectra are not a complete invariant of the
   restriction preorder, even in the flat local-spectrum class.

### 8.2 Known explicit spectral points are cut-determined

`results.json["known_functionals"]` verifies via exact rowspace membership
and zero reflection defect, for n=3,4, that the diagonal set functions of:

- flattening rank across cut `U`: `f(S)=c_U(S)`;
- gauge point `dim V_i`: `f(S)=1[i in S]=c_{i}(S)`;
- singleton-supported quantum functional with probability weights `theta`:
  `f_theta(S)=sum_{i in S} theta_i` (from CVZ
  `F_theta(t)=2^{E_theta(t)}`, `E_theta(t)=sup_g sum_i theta(i) H(Tr_i(g t))`;
  on `Delta_S(2)`, each party in `S` has maximally mixed marginal of
  entropy 1 bit and local filters cannot exceed local-dimension entropy;
  outside `S` entropy 0);
- any convex combination of cut indicators (including the flat bipartition
  entropy interpolation `sum_U theta_U c_U(S)`),

all lie in `L_C`. Hence none can separate two shared-label products with
identical complete labeled bipartition spectra. They can still separate
general tensors outside the shared-label class (e.g. W-like states or
partition-rank examples in Botero et al. arXiv:2604.18283v2); this is
consistent with our theorem, which only constrains the shared-label class.

---

## 9. Three-party open equivalence to `omega > 2`

Let `T_1 = M_2 = sum_{i,j,k} E_{ij}^{(A)} tensor E_{jk}^{(B)} tensor E_{ki}^{(C)}`
and `T_2 = Delta(4)=Delta_{ABC}(4)`. Exact checks
(`results.json["n3_open_equivalence"]`):

- `T_1` is locally permutation-equivalent to the product of three binary
  EPR wires: swapping basis indices `1 <-> 2` at party `B` maps the `M_2`
  support exactly to the EPR-triangle support (both size 8).
- `T_1` and `T_2` have identical complete labeled bipartition spectra:
  local dims `(4,4,4)`, cut profile `(2,2,2)`, flat `1/4` at every cut.
- For any universal spectral point `F` on 3 parties, `F(T_2)=4`, and
  `F(T_1)/4 = 2^{f_F dot k3} = 2^{def(f_F)}`. Thus `f_F not in L_C`
  iff `F(T_1) != 4`.

Using classical Strassen facts recorded in the Round-16 source audit:

- `Q_asy(M_2) = 4` (Strassen 1987 asymptotic subrank `Q_asy(MM_n)=n^2`;
  in particular `MM_2=4`), so every spectral point satisfies `F(M_2)>=4`;
- `R_asy(M_2) = 2^omega` (since `M_2^{tensor t}` is isomorphic to
  `M_{2^t}`);
- `R_asy(T) = max_{F universal spectral point} F(T)` (Strassen duality;
  Wigderson-Zuiddam Theorem 3.22).

Then the following are equivalent:

1. there exists a universal spectral point `F` on 3 parties with
   `f_F not in L_C`;
2. some universal spectral point has `F(M_2)>4`;
3. `R_asy(M_2)>4`;
4. `omega>2`.

The truth of these is **open**: the general lower bound on `omega` is only
`omega>=2` (the trivial flattening/entry lower bound). Thus determining
whether any non-cut universal spectral point exists already on three
parties is at least as hard as deciding `omega>2`. This is a rigorous
determination/impossibility obstruction for the Round-17 "beyond bipartite
spectra" program: Euclidean/mean-width, flattening, gauge and singleton
quantum functionals are all cut-determined, while escaping `L_C` on
shared-label products at n=3 is exactly a strong open lower-bound problem.

Conditionality is explicit: statements (1)-(4) are an equivalence proved
under the cited classical Strassen facts; the equivalence itself is a
theorem of this lane, while the truth value is open. The algebraic facts
(`B` equality, defect formula, local permutation equivalence) are
unconditional.

---

## 10. Source-audited novelty and positioning

Sources read/recorded (also structured in `results.json["sources"]`):

1. **OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors***,
   November 24, 2026 edition (community-revised December 10, 2026 per
   Round-16 source audit). Raw LaTeX fetched:
   `.../preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex`
   and `.../prices.tex`. Exact content used: `Theorem 1.1` (`thm:main`)
   shared-label formula `H(Delta_S(q))=W(S)log2 q`; definitions of spectral
   point `F` (preserves 0 and 1, monotone under restriction, multiplicative
   under tensor products, additive under direct sums), price `H=log2 F`,
   placement, and the "normalization on subsets" paragraph
   `G(Delta_S(q))=q^{delta(S)}`; ordinary-sum bound
   `H(sum_i T_i) <= log2 sum_i 2^{H(T_i)}`. The preprint is unrefereed; we
   do not claim to have line-by-line verified its full proofs. Our
   determination theorem and structural rank results are independent algebra
   valid for every spectral point satisfying those axioms.
2. **Christandl, Vrana, Zuiddam, *Universal points in the asymptotic
   spectrum of tensors***, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math.
   Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996. Fetched abstract and HTML
   §1.1-1.2. Exact content used: spectral point axioms (a)-(d);
   `F_theta(t)=2^{E_theta(t)}`,
   `E_theta(t)=sup_{g_i} sum_i theta(i) H(Tr_i(g_1,...,g_k) t)`; universal
   spectral points over `C`.
3. **Botero, Christandl, Fraser, Leigh, Nieuwboer, *On quantum functionals
   for higher-order tensors***, arXiv:2604.18283v2 (18 Sep 2026); fetched
   abstract and HTML §1.1-1.2. Exact content used: weightings are
   probability distributions over bipartitions `S|S^c`; singleton-supported
   distributions give universal spectral points; Theorem 3.1 separation of
   upper/lower for `theta in P_lam \ P_s`; Theorem 3.14 lower quantum
   functional not universal for `theta not in P_s`; new spectral points on
   laminar-quantum-robust sub-semiring (`T_lq`, includes graph tensors and
   `W_4`) extending via Strassen Prop. 3.3 / WZ Thm 4.16; non-laminar
   weightings caveats (Remark 3.15, Claim D.3). Unrefereed v2; read at
   theorem-statement level.
4. **Strassen classics and Wigderson-Zuiddam survey**, PDF Aug 5 2025
   (Bull. AMS 63(2) 2026 199-331, DOI 10.1090/bull/1880). Used as in
   Round-16 direct source audit: Theorem 3.22 duality, Theorem 4.1
   additivity iff multiplicativity. Strassen 1987 asymptotic subrank
   `Q_asy(MM_n)=n^2` (in particular `MM_2=4`) is recorded in
   `sources/lane4_sources.md` p.58 note; primary Strassen texts paywalled
   and not re-fetched.
5. **Bryant-Tupper, *Euclidean Tensor Geometry and Diversity Theory***,
   arXiv:2612.34058 (Dec 21 2026) and prior Round-16 B5 notes:
   diversity/reflection identity and nonnegative cut decomposition prior
   attribution. Concurrent arXiv source only at search/abstract level is
   used; the in-repo Round-16 B5 proofs are the concrete prior for
   Euclidean cut decomposition.

**Novelty position (honest).** The reflection identity for Gaussian mean
width and the L1/cut decomposition are prior diversity theory (Bryant-Tupper
2014 Example 10/Prop 7; reproved in Round-16 B5). The rank/kernel/reflection
involution algebra is elementary but the exact determination dichotomy for
additive shared-label prices and spectral points, the identification of
the determined subspace with `L_C=Fix(T)`, the dimension `2^{n-1}-n` of
undetermined price directions, the n=3 convex-duality separation `K_E ⊊
K_+` with Farkas witness, the log-sum-exp equivalence and the exact
cut-integral/entropy counterexamples, the explicit same-`B` witnesses, and
the conditional non-cut spectral point ⇔ `omega>2` equivalence are
lane-level original statements. The known spectral point examples
(flattening, gauge, singleton quantum, cut combinations) are
reconstructions/positioning against CVZ/OpenAI/Botero et al. No broad
priority claim over Strassen/CVZ/OpenAI or the concurrent diversity
literature is made.

---

## 11. Limitations, proof gaps and open questions

- **Not all prices are additive on shared labels.** The determination
  theorem covers additive shared-label prices / spectral points whose value
  on products is forced by multiplicativity and diagonal normalization. It
  does not claim that arbitrary non-additive functionals of `B` (or
  restriction-monotone spectral points on general tensors) are determined
  by `B`; indeed `M_2` vs `Delta(4)` shows `B` does not determine
  restriction/rank even with full flat spectra.
- **Tripod contact remains conditional.** The value `D(1,1,1)=8/3` is an
  unverified preprint claim from the Round-16 matrix-multiplication lower
  bound chain. The algebra `def=2/3` and the resulting separation *if* such
  a spectral point exists are proved; existence is not.
- **Non-cut universal spectral point existence is open.** The equivalence
  with `omega>2` on 3 parties is proved conditionally on classical Strassen
  duality and asymptotic-subrank facts. Over arbitrary fields the
  corresponding `omega_k>2` statement inherits the same conditionality;
  we state the equivalence over `C` explicitly and do not claim `omega>2`.
- **Convex duality only fully characterized for n=3.** For n>=4 the cone of
  Euclidean mean-width vectors is a proper subcone of `K_+` by the same
  triangle-inequality/Farkas witness included in a triple subset (extend by
  zero/partition arguments), but a full facet/duality characterization of
  the cut cone for n>=4 is classical-hard (hypermetric inequalities) and not
  proved here; only the n=3 exact characterization is claimed.
- **Higher-order quantum functionals on diagonals.** For singleton-supported
  quantum functionals the diagonal exponent `f_theta(S)=sum_{i in S}theta_i`
  is proved from the source definition. For general bipartition-supported
  weightings, we record the exact algebraic fact that if the upper quantum
  functional on flat diagonals equals the weighted sum of bipartition
  entropies `sum_U theta_U c_U(S)`, then `f_theta in L_C` automatically (as
  a convex combination of cut indicators); we do not claim to have derived
  the full upper functional definition for non-laminar weightings (the
  preprint itself notes ordering caveats).
- **Bounded checks:** RREF/certificates cover n<=6 and explicit tensors
  n<=4; they support, but do not replace, the universal proofs for all n.
- **Open questions.**
  1. Is there any universal spectral point on 3 parties with `def(f) != 0`
     (equivalently `omega>2`)? Or can one prove directly that every spectral
     point satisfies the reflection identity, which would yield `omega=2`?
  2. For n=5,6, do the extra quotient directions (`k5`, 6 vectors at n=6)
     correspond to any natural geometric construction (higher-order
     tripod/CAT(0) curvature) or are they purely formal additive prices?
  3. Characterize the full cone `K_+ ∩ {reflection}` for n>=4 and its
     relation to hypermetric/cut-cone inequalities.
  4. Determine whether the new spectral points of Botero et al.
     (`T_lq` sub-semiring, `W_4`) have non-cut diagonal set functions at
     n>=4, or whether they are cut-determined on all diagonals.
  5. Extend the determination dichotomy from `Delta_S(2)^{tensor w}` to
     arbitrary diagonal dimensions `Delta_S(q_S)` and to direct sums on the
     shared-label class (the log-sum-exp side).

---

## 12. Reproduction and verification

From repository root:

```bash
python3 -m experiments.round17_functionals.run_all
python3 -m pytest -q tests/test_round17_functionals.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic `data/results.json` and `manifest.json`
(SHA-256 of results and all owned source files). Tests verify schema,
manifest hashes, deterministic rerun, all exact structural ranks/exhibits,
reflection identities, convex-duality certificates, log-sum-exp
counterexamples, hierarchy witnesses, known functional cut-span membership,
and the conditional open equivalence algebra. No floating point, randomness,
wall clock or sibling-lane imports are used.
