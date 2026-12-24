# Round-18 lane `round18_mm_decouple` — decoupling matrix multiplication / `omega` from spectral, geometric and restriction separation

Owner `round18-mm-decouple` · round 18 · goal `my0rmxio-n1hkoc` · claim prefix
`R18MMD-` · lane directory `experiments/round18_mm_decouple/` · test file
`tests/test_round18_mm_decouple.py`.

Commands:

```bash
python3 -m experiments.round18_mm_decouple.run_all
python3 -m pytest -q tests/test_round18_mm_decouple.py
```

All central arithmetic is exact: Python integers and `fractions.Fraction`.
There is no floating point, no randomness, no wall clock, no third-party library
and no sibling-lane import in `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`. Committed sibling lanes
and root documents are read at most as text for provenance/context; they are
never imported or edited. Bounded exact computations have declared caps
(`monomial_box_cap = 8000` but only 343 boxes used for `Alt_3`; `max_gram_side
= 16`; 4 small graphs; group orders `<= 8`) and certify finite facts only.
Every asymptotic statement below is either a symbolic proof of this lane or an
explicitly cited theorem; **no proof of `omega > 2` is given or claimed**.

**Startup primary-literature verification.** `web_search` / `fetch_content`
were executed before lane files were finalized. Startup `web_search` response
id: `my0y7h751b0sp4` (queries on 3x3 determinant rank, group-algebra
multiplication tensor / Wedderburn, and border rank of det_3). `fetch_content`
response ids: `my0y7w11tci4pd` (Ilten–Teitler abstract), `my0y7vuw8jvbly`
(Cohn–Umans abstract), `my0y7yr58fbfyr` (full HTML: Ilten–Teitler v2 and
Cohn–Umans v2), `my0y7yv5ogzxvj` (KMZ20 and VBCLNWZ25 abstracts),
`my0y83b2foqorr` (Conner–Harper–Landsberg abstract, scope check: `det_3 in
(C^9)^{tensor 3}` symmetric determinant is a different tensor),
`my0y879ps210je` (Krishna–Makam full PDF), `my0y866p5wswrl` (CVZ_GRAPH v2
abstract). Exact versions, URLs and theorem numbers are in
`data/results.json["sources"]` and Section 10.

Status labels: **proved** (symbolic argument plus exact in-lane certificates),
**independently reproduced** (recomputed exact certificate matching a cited
theorem), **conditional** (explicit external/ open premiss), **open**,
**refuted/negative**.

---

## 0. Short verdict

1. **Group/cocycle family (Theorems D1–D2).** For every finite group `G` of
   order `d` and normalised unit-modulus 2-cocycle `alpha`, the twisted group
   algebra `C^alpha[G]` is semisimple and Wedderburn-decomposes into matrix
   blocks of degrees `n_r` with `sum n_r^2 = d`. Under invertible linear maps
   `(Q^T x Q^T x Q^{-1})`, `A_{G,alpha} = sum alpha(a,b)|a,b,ab>` equals the
   direct sum of matrix-algebra multiplication tensors of block sizes `n_r`.
   Exact rational `Q` certificates are verified for `V_4` (trivial, Pauli,
   alternating gauge), `S_3`, `D_4` and `Z_2^3` with Pauli cocycle. Every
   `A_{G,alpha}` and `Delta_d = <d>_3` have matched complete labelled bipartite
   profile `[d,d,d]` flat and balanced (supports `d^2` vs `d`).
2. **Asymptotic dichotomy (Theorem D3).** `Q~(A_{G,alpha}) = d` exactly for all
   `(G,alpha)`. With `N = max n_r`, every universal spectral point satisfies
   `d <= phi(A) <= sum_r n_r^omega`, and `R~(A) >= d + (N^omega - N^2)` if
   `N >= 2`. Hence (i) if `omega = 2`, `phi(A) = d` for **every** universal
   spectral point and every `(G,alpha)`; (ii) if `N >= 2`, a universal spectral
   point separates `A` from `Delta_d` **iff `omega > 2`**; (iii) if `N = 1`
   then `A` is GL-equivalent to `Delta_d`. Changing the group/cocycle family
   does **not** decouple spectral separation from `omega > 2`.
3. **Unconditional single-copy decoupling (Theorems D4).** If `N >= 2`, the
   `A`-slice space `W(A)` has `dim W = d` and `maxrank(W) = d`, but the linear
   span of its rank-one matrices has dimension `t_1 = #{r : n_r = 1} < d`.
   Consequently `Q(A) <= d - 1 < d = Q(Delta_d)` and
   `R(A) >= d + 1 > d = R(Delta_d)`, and `A` is concise balanced, non-GL and
   restriction-incomparable to `Delta_d`. Gauge/class-K value `dim W` and the
   monotone `maxrank` are both `d` on both sides (blind).
4. **Alternating/determinant template (Theorems D5).** `Alt_3 = det_3` (the
   Levi-Civita / `so(3)` structure tensor) has flat profile `[3,3,3]` matching
   `Delta_3`, slice space of skew-symmetric `3x3` matrices (`dim 3`,
   `maxrank 2`, rank-one-free, `rho_1 = 0`), exact `Q(Alt_3) = 2` (exhaustive
   `n=1` monomial box search over 343 boxes has maximum 2; `<3>_3 <= Alt_3` is
   impossible by the slice-space rank argument), `R = R_bar = 5`
   (`char 0`; `char != 2` for border rank), and `maxrank = 2 < 3`. Thus
   `Alt_3/Delta_3` is a matched complete-bipartite-spectrum pair separated
   unconditionally by single-copy `Q`, single-copy `R` and monotone `maxrank`
   with **no `omega` hypothesis**. Asymptotic spectral separation is open:
   `Q~(Alt_3) in [2,3]`, `R~(Alt_3) in [3,5]`, separator iff
   `Q~ < 3` or `R~ > 3`; no relation to `omega > 2` is known.
5. **`k=4` matched pairs (Theorem D6).** `T_trivial/T_pauli` profile
   `[4,4,16,4,16,4,4]` and `OA_+/OA_-` profile `[4,16,16,4,16,4,4]`; all flat
   and balanced, `R~ = 16` exactly (max cut rank = support = 16). `Q~` remains
   open (cited intervals `[sqrt(5),4]` twisted and `[3,4]` OA); no spectral
   separator and no `omega` implication is claimed.
6. **Geometric/orbit-supremum decoupling (Theorem D8, conditional).** The
   exact rational-squared-weight certificate for
   `p_4 = (u_2|u_3|u_4)` (weights sum `1`, diagonal marginals
   `(1/2,1/2,0,0)`, `(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`, unique rest
   fibres) lies in `Delta(C^4 x C^4 x C^4) = Delta(Delta_4)` (cited equality).
   Conditional on VBCLNWZ25 arXiv:2503.22633v1 Theorem 1.4 (`p_4 notin
   Delta(M_2)`), `M(Delta_4) != M(M_2)`, so an orbit-supremum monotone
   `F_psi(T) = sup_{g in GL} psi(B(gT))` separates `Delta_4` from `M_2`
   **without** `omega > 2` (conditional only on Thm 1.4). Multiplicative
   universal-spectral and 3-party GP1–GP7 separation still require `omega > 2`.
7. **Resource-model no-decouple (Theorem D7).** For nonzero same-arity `T,S,X`
   and universal spectral points `phi`, `phi(X) >= phi(<1>_k) = 1 > 0`.
   Therefore spectral separability of `T,S` is equivalent to that of
   `T tensor X` vs `S tensor X`, `T direct_sum X` vs `S direct_sum X`, and
   `T^{tensor m}` vs `S^{tensor m}`. Unit-tensor party padding preserves
   separability in both directions by grouping/restriction. Common additive/
   multiplicative resources and powers cannot create or destroy spectral
   separation.
8. **Graph tensors (Theorem D9).** For `C_3,C_4,P_4,K_{1,3}` every canonical
   cut has flat rank `2^{#crossing edges}`; bipartite `C_4,P_4,K_{1,3}` have
   exact `Q~ = 2^{g}`, `R~ = 2^{f}`; `C_3 = M_2` has `Q~ = 4` and
   `R~ = 2^omega`, so strictness beyond the max-cut gauge 4 is exactly
   `omega > 2`. Non-bipartite `C_5`, complete `K_4`, and matched graph-pair
   searches were not computed (timeboxed) and are recorded open.
9. **Exact `omega` bracket (claim R18MMD-14).** `omega <= 2371552/1000000 =
   74111/31250 < 3`; used only to certify `2^omega < 8`, never as a proof of
   `omega > 2`. Threshold `N^omega > N^2` for integer `N >= 2` is equivalent to
   `omega > 2`; exact rational witness `2^{5/2} > 2^2` via `2^5 = 32 > 16`.

---

## 1. Definitions, fields, hypotheses, caps

- `A_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab>` for a finite group `G` of
  order `d` and normalised 2-cocycle `alpha: G x G -> {+1,-1}` (or unit
  modulus over `C`); `Delta_d = <d>_3 = sum_{j=0}^{d-1} |j,j,j>`.
- `M_n = T_n(C_3) = sum_{i,j,k} |(i,j),(j,k),(k,i)>` (CVZ_GRAPH Definition
  1.1.2); `algebra_mult(degrees)` is the direct sum over blocks `n_r` of
  `((i,j),(j,k),(i,k))` in block coordinates, GL-equivalent to
  `direct_sum M_{n_r}` by transposing the third party labels.
- Universal spectral point `phi`: normalised `phi(<r>_k)=r`,
  restriction-monotone, tensor-multiplicative, direct-sum-additive (CVZ
  arXiv:1709.07851v3 Section 1.1). `Q~(T)=min_phi phi(T)`,
  `R~(T)=max_phi phi(T)` (CVZ Proposition 1.6).
- `matched complete-bipartite-spectrum pair`: `T,S` have equal complete
  labelled bipartite spectra (all cuts flat with identical ranks) and are
  balanced.
- Slice space `W(T)` across party 0 for a 3-party tensor; `maxrank(W)` =
  maximal matrix rank in `W`; `rho_1(W)` = dimension of the linear span of
  rank-one matrices in `W`; `GAUGE = dim W`.
- Fields: exact finite certificates over `Q`; Wedderburn/semisimple
  representation theory and asymptotic/spectral statements over `C` via cited
  theorems. `Alt_3` rank/border rank cited over `Q`/char not 2 as stated.
- Caps (`data/results.json["parameters"]["caps"]`): `monomial_box_cap=8000`
  (actual `Alt_3` exhaustive search 343 boxes), `max_gram_side=16` (Gram
  flatness computed only when smaller flattening side `<=16`), 4 small graphs
  (`<=4` vertices), group orders `<=8`, no heavy exhaustive graph-pair search.
  Bounded computations certify finite facts only and are never promoted to
  asymptotic theorems.

---

## 2. Theorem D1 — Wedderburn reduction of group/cocycle tensors

**Statement (proved, explicit finite certificates plus standard Wedderburn).**
Let `G` be a finite group of order `d` and `alpha` a normalised unit-modulus
2-cocycle. The twisted group algebra `C^alpha[G]` is semisimple (Maschke) and
Wedderburn-decomposes as `direct_sum_{r=1}^t M_{n_r}(C)` with
`sum_r n_r^2 = d`. There exists an invertible `d x d` matrix `Q` (columns
`vec Phi(e_g)` for an algebra isomorphism `Phi: C^alpha[G] -> direct_sum
M_{n_r}(C)`) such that

```
(Q^T (x) Q^T (x) Q^{-1}) algebra_mult(n_1,...,n_t) = A_{G,alpha}
```

exactly. Equivalently `A_{G,alpha}` is GL-equivalent to `direct_sum_r M_{n_r}`
(after the standard output-transpose permutation between the `(i,k)` algebra
output and the CVZ `(k,i)` convention).

**Proof sketch.** `A_{G,alpha}` are the structure constants of the twisted
group algebra in the basis `{e_g}`: `e_g e_h = alpha(g,h) e_{gh}`. Under the
basis change `u_g = vec Phi(e_g) = Q e_g` in standard block coordinates, the
structure constants transform by `Q^T` on the two input parties and `Q^{-1}`
on the output party, yielding the direct sum of matrix-algebra multiplication
tensors. Complete proof is the standard structure-constant transformation
(same as tensor basis change `(Q^T x Q^T x Q^{-1})`). ∎

**Exact in-lane certificates** (`results.json: group_cocycle_family.wedderburn`):

- `V_4` trivial (`degrees [1,1,1,1]`, `det Q = 16`), `V_4` Pauli
  (`degrees [2]`, `det Q = 4`), `V_4` alternating (diagonal sign gauge
  `D = diag((-1)^{a_1 a_2})` maps `A_alt` exactly to `A_triv`, `det D != 0`),
- `S_3` trivial (`degrees [1,1,2]`, `det Q = 54`, rep homomorphism checked),
- `D_4` trivial (`degrees [1,1,1,1,2]`, `det Q = 1024`, rep hom checked),
- `Z_2^3` with Pauli cocycle `alpha(a,b)=(-1)^{a_1 b_2}`
  (`degrees [2,2]`, `det Q = 256`, rep hom checked).

All equalities `(Q^T x Q^T x Q^{-1}) algebra_mult(degrees) = A_{G,alpha}` are
exact rational tensor equalities (`algebra_mult_equals_A = true` for all seven
certificates), and `A_{G,alpha}` equality to `twisted_4party` duplicated
construction is exact for `V_4` trivial/Pauli. For general `(G,alpha)` the
same reduction is the standard Wedderburn theorem over `C` (Cohn–Umans
arXiv:math/0307321v2 Section 1.3 states `C[G] = direct product of matrix
algebras` and `|G|=sum d_i^2`). `Q_8` over `Q` would require the Hamilton
quaternion division algebra; we do not claim an in-lane `Q(i)` map for `Q_8`
and rely on the cited Wedderburn theorem for its block degrees
`[1,1,1,1,2]`.

---

## 3. Theorem D2 — matched complete bipartite spectrum `[d,d,d]`

**Statement (proved).** For every finite group `G` of order `d >= 2` and
unit-modulus normalised 2-cocycle `alpha`, `A_{G,alpha}` has flat labelled
bipartite profile `[d,d,d]`, support `d^2`, and balanced one-party marginals
`I_d/d`; `Delta_d` has the same profile `[d,d,d]` flat, support `d`, balanced.
Thus `(A_{G,alpha}, Delta_d)` is a matched complete-bipartite-spectrum pair.

**Proof.** For each cut `{party i}|{other two}`, the support triples `(a,b,ab)`
have unique projections onto the remaining two coordinates (e.g. `(a,ab)`
determines `b`, `(b,ab)` determines `a`, and `(a,b)` determines `ab`); with
`|alpha(a,b)| = 1` the reduced Gram matrix is diagonal with `d` equal entries
`d`, rank `d`, normalized eigenvalue `1/d`, hence flat; the same holds for
`Delta_d`. ∎

**Exact certificates.** `profile_report` on `V_4` trivial/Pauli/alternating,
`Z_3`, `Z_4`, `S_3`, `D_4`, `Q_8`, `Z_2^3_Pauli` all give ranks `[d,d,d]`,
`all_flat = true`, matched against `Delta_d` (`sections.py:
group_family_certificate`). Note flatness is in the group basis and is not
GL-invariant; `B` profiles are compared in their declared bases, while all
spectral points are GL-invariant and are evaluated on the block normal form.

---

## 4. Theorem D3 — asymptotic subrank and the `omega > 2` dichotomy

**Statement.** Let `A = A_{G,alpha}`, `d = |G|`; let `n_1,...,n_t` be the
twisted Wedderburn degrees (`sum n_r^2 = d`) and `N = max_r n_r`.

1. `Q~(A) = d = Q~(Delta_d)`.
2. For every universal spectral point `phi`:
   `d <= phi(A) <= sum_r n_r^omega`; more sharply
   `n_r^2 <= phi(M_{n_r}) <= n_r^omega`, summing gives the bounds.
3. If `N >= 2`, then
   `R~(A) >= N^omega + (d - N^2)`.
4. Consequently:
   - (`omega = 2`) for every `(G,alpha)` and every `phi`, `phi(A) = d`;
   - (`N >= 2`) `exists phi : phi(A) != phi(Delta_d)` iff `omega > 2`;
   - (`N = 1`) `A` is GL-equivalent to `Delta_d` (commutative twisted group
     algebra, Fourier/Wedderburn), so every invariant agrees.

**Proof.**

1. `Q~(M_n) = n^2` (VC17 arXiv:1603.03964v2 Theorem 1 / CVZ_GRAPH Theorem
   1.1.37 with `T_n(C_3)=M_n`, mincut `g(C_3)=2`, so `n^2`). By CVZ
   Proposition 1.6, `phi(M_n) >= Q~(M_n) = n^2` for every `phi`. Spectral
   points are additive under direct sum, so
   `phi(A) = sum_r phi(M_{n_r}) >= sum_r n_r^2 = d`; hence
   `Q~(A) = min_phi phi(A) >= d`. The uniform singleton quantum functional is
   a universal spectral point (CVZ Theorem 3.30/Corollary 3.31); on the
   balanced tensor `M_n` of local dimension `n^2`, the identity filter attains
   the rank upper bound `log_2 n^2` bits, so `phi_unif(M_n) = n^2`, and by
   additivity `phi_unif(A) = sum_r n_r^2 = d`. Therefore `Q~(A) <= d` and
   `Q~(A) = d`.
2. `R~(M_n) = n^omega` by definition of `omega` (CVZ_GRAPH Definition 1.1.22
   and Proposition 1.1.16: `M_n = T_n(C_3)`, `M_n^{tensor k} = M_{n^k}`, so
   `lim R(M_n^{tensor k})^{1/k} = n^omega`), and `phi(M_n) <= max_psi psi(M_n)
   = n^omega`. Additivity gives the sum upper bound.
3. Choose a spectral point `phi` attaining the maximum on the block `M_N`
   (`phi(M_N) = N^omega`, CVZ Proposition 1.6 compactness/max); all other
   blocks contribute at least `n_r^2`, so
   `phi(A) >= N^omega + sum_{r != r*} n_r^2 = N^omega + (d - N^2)`.
4. If `omega = 2`, then `n_r^2 <= phi(M_{n_r}) <= n_r^2` for every `r`,
   forcing `phi(A) = sum n_r^2 = d`. If `N >= 2` and `omega > 2`,
   `N^omega > N^2` (strict monotonicity of `x -> N^x`), so
   `R~(A) >= d + (N^omega - N^2) > d = Q~(A)` and some `phi` takes value
   `> d = phi(Delta_d)`. Conversely if `omega = 2` no `phi` separates. If
   `N = 1`, all blocks are 1x1, `C^alpha[G]` is commutative and by the
   Fourier/Wedderburn transform `A` is GL-equivalent to `Delta_d`. ∎

**No `omega > 2` claim.** All statements are conditional/parametric in
`omega`; the lane never assumes `omega > 2`.

**Arithmetic certificates.** `omega_bracket_exact`: exact rational
`omega <= 2371552/1000000 = 74111/31250 < 3` (used only to certify
`2^omega < 8`; `2371552 < 3000000` exact). Threshold algebra:
`N^omega > N^2` for integer `N >= 2` iff `omega > 2`; exact rational witness
`N=2, omega=5/2`: `2^5 = 32 > 16 = 4^2`. Degree rows verify
`sum n_r^2 = d` and `N >= 2` iff `t_1 < d`.

**Interpretation.** This generalizes the committed `Delta_4/M_2` equivalence
(`V_4` Pauli has `[2]`, `d=4`; `V_4` trivial has `[1,1,1,1]`) to every finite
group/cocycle pair. It gives a family-level no-decouple result: changing the
group or cocycle cannot move the thresholds away from `omega > 2` within the
multiplicative universal-spectral resource model.

---

## 5. Theorem D4 — unconditional single-copy and monotone separation

**Statement.** Let `A` be GL-equivalent to `direct_sum_r M_{n_r}` with
`d = sum n_r^2`, and `t_1 = #{r : n_r = 1}`. Then in the party-0 slice space
`W(A)`:

1. `dim W(A) = d` and `maxrank(W(A)) = d`;
2. the linear span of the rank-one matrices in `W(A)` has dimension
   `rho_1(W(A)) = t_1`;
3. if some `n_r >= 2` (so `t_1 < d`), then
   - `Q(A) <= d - 1 < d = Q(Delta_d)`,
   - `R(A) >= d + 1 > d = R(Delta_d)`,
   - `A` and `Delta_d` are concise balanced, non-GL and restriction-incomparable;
4. `maxrank(W(A)) = maxrank(W(Delta_d)) = d` and `dim W(A) = dim W(Delta_d) =
   d` (class-K gauge and `maxrank` blind).

**Proof.**

- `W(M_n)` in the algebra-output coordinates has support `S_{ij}` with row
  `(j,k)` and column `(i,k)` nonzero for all `k`: `S_{ij}` is permutation-
  similar to `E_{ji} (x) I_n`; the slice space is `{C (x) I_n}` up to
  permutation. Every nonzero element has rank `n * rank(C)`, a multiple of `n`;
  rank-one elements exist only for `n=1`, where they are the 1x1 block. For a
  direct sum of blocks embedded block-diagonally, `W(A)` is the block-diagonal
  direct sum of these spaces: `dim W = sum n_r^2 = d`; a block-diagonal matrix
  has rank the sum of its block ranks, so `maxrank = sum n_r^2 = d` (take
  `C = I_n` in every block, giving `I_d`); rank-one elements exist only in
  `n_r=1` blocks and span exactly their `t_1`-dimensional direct sum, so
  `rho_1 = t_1`.
- If `<d>_3 <= A`, then `D_d = span{E_{ii}}` (dimension `d`) is contained in
  `B W(A) C^T` for local maps `B,C`. Since `dim W(A)=d` and `dim D_d=d`, we
  must have equality `B W(A) C^T = D_d`; `D_d` contains rank-3 matrices
  (e.g. `I_d`), so `rank B = rank C = d` (invertible) and `B W(A) C^T` is
  left-right equivalent to `W(A)`, preserving the dimension of the rank-one
  span. `D_d` has rank-one span dimension `d`, but `W(A)` has `t_1 < d`,
  contradiction. Hence `<d>_3` is not a restriction and `Q(A) <= d-1`.
- If `R(A) = L <= d`, a rank decomposition of length `L` spans `W(A)` by `L`
  rank-one matrices (containment `W(A) subset span{b_t c_t^T}` with
  `dim W(A)=d`); `L <= d` forces `L=d` and `span = W(A)`, so the rank-one
  matrices in `W(A)` span a space of dimension `d > t_1`, contradiction.
  Hence `R(A) >= d+1`.
- `A` and `Delta_d` are concise and balanced (all singleton flattening ranks
  are `d`); any restriction between concise balanced tensors of equal local
  dimension `d` forces every local map invertible (rank of each factor at
  least `d` from the singleton flattenings and `<=d`), hence any restriction
  is a GL equivalence; since `R` differs (`d+1>d`), they are non-GL and
  restriction-incomparable. ∎

**Certificates.** `slice_space_block_certificate` for degree patterns
`[1,1,1,1]`, `[2]`, `[1,1,2]`, `[1,1,1,1,2]`, `[2,2]` verifies exact
`dim W = d`, identity rank `= d` (= maxrank), basis slice ranks, and
`rho_1 = t_1 < d` iff noncommutative. Thus for `V_4` Pauli (`M_2`, `d=4`)
we get `Q<=3, R>=5` (sharpened by cited sibling constants `Q=2, R=7`);
for `S_3` (`d=6`) `Q<=5, R>=7`; for `D_4` (`d=8`) `Q<=7, R>=9`; for
`Z_2^3_Pauli` (`d=8`) `Q<=7, R>=9`. Gauge value `dim W = d` and `maxrank = d`
agree on `A` and `Delta_d` for every pattern: class-K/maxrank blind.

---

## 6. Theorem D5 — `Alt_3 = det_3` and an `omega`-independent decoupling template

**Tensor.** `Alt_3 = sum_{sigma in S_3} sgn(sigma) e_{sigma(1)} (x)
e_{sigma(2)} (x) e_{sigma(3)}` in `(C^3)^{tensor 3}` (the Levi-Civita /
`det_3` tensor; also the `so(3)` structure tensor up to relabeling, cf.
Krishna–Makam Section 1/3.1).

**Exact facts.**

- Profile: cuts `{0}|{0,1}`, `{0,1}|{2}`, `{0,2}|{1}` each rank `3`, all flat
  (`G^2 = 2 G`), balanced; matches `Delta_3 = <3>_3` profile `[3,3,3]`.
- Slice space `W(Alt_3)`: the 3-dimensional space of skew-symmetric `3x3`
  matrices; basis slices `E_{23}-E_{32}`, `E_{31}-E_{13}`, `E_{12}-E_{21}`
  (skew, rank 2 each); `dim W = 3`, `maxrank = 2`, no rank-one element over
  `Q` (`char != 2`), `rho_1 = 0`.
- `Q(Alt_3) = 2` exactly: the monomial box `S_1={0,1}`, `S_2={1,2}`,
  `S_3={0,2}` certifies `<2>_3 <= Alt_3`; exhaustive `n=1` monomial box
  search over all 343 subset families has maximum 2 (6 maximisers).
  `<3>_3 <= Alt_3` is impossible: if `(B (x) C) W(Alt_3) ... ` contains the
  diagonal rank-3 slice space `D_3` of `<3>_3`, dimension equality forces
  invertible `B,C` and left-right equivalence to `W(Alt_3)`, contradicting
  the rank-3 element `I_3` of `D_3` versus `maxrank(W)=2`.
- `R(Alt_3) = 5` over `Q/C` and all fields (cited Ilten–Teitler Theorem 3.1
  char 0; Krishna–Makam Theorem 1.3 all fields); `R_bar(Alt_3) = 5` when
  `char != 2` (Krishna–Makam Proposition 3.5). The characteristic-free 5-term
  decomposition of Krishna–Makam Section 2 is verified exactly over `Q`
  in-lane (`five_term_decomposition_matches = true`).
- Asymptotic intervals: `2 <= Q~(Alt_3) <= 3` (lower `Q=2`; upper flat gauge
  point value 3), `3 <= R~(Alt_3) <= 5` (lower gauge point/max? maximal
  gauge value 3, so `R~ >= 3`; upper `R=5`). Exact values and relation to
  `omega` are open.

**Separation consequences.**

- Unconditional separators between `Alt_3` and `Delta_3`: single-copy
  `Q` (`2<3`), single-copy `R` (`5>3`), monotone `maxrank` (`2<3`); all exact
  and independent of `omega`.
- Universal spectral separator exists iff `Q~(Alt_3) < 3` or
  `R~(Alt_3) > 3` (since `Q~ = min_phi phi`, `R~ = max_phi phi`, and
  `Q~(Delta_3)=R~(Delta_3)=3`).
- If `Q~(Alt_3)=R~(Alt_3)=3`, then **every** universal spectral point is
  blind on the matched complete-bipartite-spectrum pair `Alt_3/Delta_3`, yet
  single-copy `Q,R` and monotone `maxrank` separate them: an
  `omega`-independent decoupling of restriction-geometric separation from the
  universal spectral model. Conversely if `Q~<3` or `R~>3` a spectral
  separator exists; whether this forces `omega>2` is open and no relation is
  claimed.

---

## 7. Theorem D6 — `k=4` matched pairs (`OA±`, `T_trivial/T_pauli`)

**Exact profiles** (`profile_report`, all cuts flat, balanced):

| tensor | dims | support | profile ranks (canonical masks) | `R~` |
|---|---|---|---|---|
| `T_trivial` | 4,4,4,4 | 16 | `[4,4,16,4,16,4,4]` | `16` |
| `T_pauli` | 4,4,4,4 | 16 | `[4,4,16,4,16,4,4]` | `16` |
| `OA_plus` | 4,4,4,4 | 16 | `[4,16,16,4,16,4,4]` | `16` |
| `OA_minus` | 4,4,4,4 | 16 | `[4,16,16,4,16,4,4]` | `16` |

`R~ = 16` exactly: the maximal cut rank is 16 and support is 16, so the
gauge point (a universal spectral point) gives `phi(T) >= 16`, while tensor
rank/support gives `R(T) <= 16` and hence `R~ <= 16`; squeeze gives
`R~ = 16`. Exact equality of the `duplicated_output_tensor` construction
`sum alpha(a,b)|a,b,ab,ab>` with `twisted_4party_tensor` is checked for `V_4`
trivial/Pauli. `Q~` is open: committed sibling text records `[sqrt(5),4]`
for twisted (conditional Kleinberg sharpening `[(729/16)^{1/3},4]`) and
`[3,4]` for OA. All gauge/CVZ values are equal within each pair; no spectral
separator or implication to/from `omega>2` is established. These are genuine
open decoupling routes, recorded honestly.

---

## 8. Theorem D7 — resource operations and party padding do not decouple

**Statement.** For nonzero `k`-party tensors `T,S` and `X`, and universal
spectral points `phi` on `k` parties:

- `phi(X) >= phi(<1>_k) = 1 > 0` since `<1>_k <= X` by projecting any nonzero
  coefficient (monotonicity and normalization);
- `phi(T tensor X) = phi(T) phi(X)` and
  `phi(T direct_sum X) = phi(T) + phi(X)`; since `phi(X)>0`, the difference
  test is unchanged; in particular
  `exists phi: phi(T)!=phi(S)` iff `exists phi: phi(T tensor X)!=phi(S tensor X)`
  iff `exists phi: phi(T direct_sum X)!=phi(S direct_sum X)`;
- `phi(T^{tensor m}) = phi(T)^m`, and `x -> x^m` is injective on positive
  reals, so spectral separability is invariant under tensor powers;
- unit padding (`T tensor <1>` on `k+l` parties): grouping the extra
  1-dimensional legs with party 0 gives a universal spectral point on `k`
  parties whose value on the padded tensor equals `phi(T)`, and restricting a
  `k+l`-party spectral point to `k`-party tensors by padding with `<1>_l`
  gives a spectral point; hence spectral separability of `T,S` is equivalent
  to that of `T tensor <1>_l, S tensor <1>_l` in both directions.

*Proof.* Spectral positivity, multiplicativity, additivity, normalization, and
the grouping/restriction functoriality of restriction monotonicity (grouping
maps local restriction maps to local restriction maps and commutes with
tensor product and direct sum). Exact finite rational arithmetic examples for
`a,b,x,m` are in `results.json: single_copy_and_resource`.

**Limits.** This no-decouple theorem is for the multiplicative/additive
model; non-multiplicative quantities (`Q`, `R`, `maxrank`) and
orbit-supremum geometry (`M/Delta`) are not constrained by it (Theorems D4,
D5, D8). Lifting with Bell pairs (`T1_m,T2_m` committed sibling text) gives
`omega=2` blindness for every `m`, consistent with this theorem; it is cited
as context only.

---

## 9. Theorem D8 — geometric decoupling conditional on `p_4 notin Delta(M_2)`

**Exact `p_4` certificate** (`results.json: geometry_decoupling.p4`). The
6-term tensor in `C^4 x C^4 x C^4` with key -> rational squared weight:
`(0,0,0) -> 1/4`, `(0,1,1) -> 1/6`, `(1,0,1) -> 1/12`,
`(0,2,2) -> 1/12`, `(1,1,2) -> 1/6`, `(1,2,3) -> 1/4`.
Weights sum to `1`, every party projection of the remaining coordinates
occurs at most once (unique rest-fibres), so the exact reduced Gram matrices
are diagonal with rational diagonals `(1/2,1/2,0,0)`,
`(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`. Hence `p_4` lies in the full
3-party moment polytope `Delta(C^4 x C^4 x C^4)`. By the cited equality
`Delta(U_4) = Delta(full)` (VBCLNWZ25 Section 1), `p_4 in Delta(Delta_4)`.

**Conditional nonmembership.** VBCLNWZ25 arXiv:2503.22633v1 Theorem 1.4
(`n=2,c=4`) states `p_4 notin Delta(M_2)`. Therefore, conditional on this
(unrefereed 2025 preprint) theorem, `Delta(Delta_4) != Delta(M_2)` and for 3
parties `M(Delta_4) != M(M_2)`. Since `M(T) = closure B(GL.T)` is a compact
restriction-monotone invariant (any local filter of a restriction factors
through the original), there is a continuous `psi` and orbit-supremum
functional `F_psi(T) = sup_{g in GL} psi(B(gT))` separating `Delta_4` from
`M_2` **without any assumption on `omega`**. This is a genuine decoupling of
*orbit-supremum / moment-polytope geometric* separation from `omega > 2`.
In contrast, multiplicative universal-spectral separation and 3-party
GP1–GP7 price separation remain equivalent to `omega > 2` (committed
`round17_realize` Theorems 3–4, read as text). GP8 (Euclidean perimeter
identity `e_01+e_02+e_12=2`) remains open.

---

## 10. Theorem D9 — small graph tensors

For `T_2(G)` (CVZ_GRAPH Definition 1.1.1) on four declared small graphs:

| graph | dims | cut sizes | ranks | flat | mincut `g` | maxcut `f` | `Q~` | `R~` |
|---|---|---|---|---|---|---|---|---|
| `C_3` | 4,4,4 | `[2,2,2]` | `[4,4,4]` | yes | 2 | 2 | `4` | `2^omega` open |
| `C_4` | 4,4,4,4 | computed | `2^{cut}` | yes | 2 | 4 | `4` | `16` |
| `P_4` | 2,4,4,2 | computed | `2^{cut}` | yes | 1 | 3 | `2` | `8` |
| `K_{1,3}` | 8,2,2,2 | computed | `2^{cut}` | yes | 1 | 3 | `2` | `8` |

Every canonical cut has flat rank `2^{#crossing edges}` (exact profiles).
For bipartite graphs `C_4,P_4,K_{1,3}`, `Q~ = 2^{g}` and `R~ = 2^{f}` exactly
(VC17 Theorem 1 / CVZ_GRAPH Theorem 1.1.37; bipartite max-cut equality in
CVZ_GRAPH Question 1.3.2 context). For `C_3 = T_2(C_3) = M_2`, `Q~=4` and
`R~=2^omega`, so strictness beyond the max-cut gauge 4 is exactly `omega>2`.
Non-bipartite `C_5`, complete `K_4` and matched graph-pair searches were not
run (timebox per coordinator guidance); they are open ledger items, not
evidence.

---

## 11. Honest negatives, open ledger, residual risks

**Honest negatives.**

1. No proof of `omega > 2`; the lane never assumes it.
2. No unconditional universal-spectral or 3-party GP1–GP7 separator on any
   matched complete-bipartite-spectrum pair is constructed.
3. The `omega > 2` equivalence for group/cocycle pairs is conditional on the
   cited spectral theorems (`Q~(M_n)=n^2`, `R~(M_n)=n^omega`, `Q~=min`,
   `R~=max`); no new proof of these foundational facts is given.
4. `Q_8` explicit `Q(i)` Wedderburn map was not built; block degrees
   `[1,1,1,1,2]` are cited standard representation theory.
5. `Alt_3` asymptotic invariants are open (`Q~ in [2,3]`, `R~ in [3,5]`); the
   decoupling template is conditional on the open case `Q~=R~=3` or a
   spectral separator.
6. `Q~` on `k=4` matched pairs is open; no spectral separator or `omega`
   implication is claimed.
7. Geometric decoupling `M(Delta_4) != M(M_2)` is conditional on an unrefereed
   preprint Theorem 1.4; only `p_4` membership is computed in-lane.
8. Non-bipartite graph tensors `C_5`, complete `K_4` and matched graph-pair
   searches were deliberately not computed in this timeboxed lane.
9. `VBCLNWZ25`, `Ilten–Teitler`, `Krishna–Makam`, `Cohn–Umans` and
   `VVWXZ24` are cited with exact versions/URLs; the full `Q_8`/general
   Wedderburn representation theory is standard background rather than
   re-proved in full.
10. Bounded exact computations certify declared finite tensors/cuts only; no
    finite scan is promoted to an asymptotic theorem.

**Open ledger.**

- `omega > 2`; equivalently a universal spectral / 3-party GP1–GP7 separator
  for `A_{G,alpha}` vs `Delta_d` with `N >= 2` (in particular `Delta_4/M_2`).
- Exact `Q~, R~` of `Alt_3`; whether `Alt_3/Delta_3` realizes the spectral
  blind / single-copy separated template.
- Exact `Q~` on `T_trivial/T_pauli` (`[sqrt(5),4]`) and `OA±` (`[3,4]`);
  `M/Delta` equality and spectral separation on those pairs.
- GP8 perimeter separator existence.
- Non-bipartite graph tensors and matched graph-pair decoupling.
- Whether `M/Delta` equality characterizes asymptotic restriction on balanced
  matched pairs.

**Residual risks.** Finite exact maps cover declared groups; general group
Wedderburn uses standard algebra. The asymptotic `omega` threshold uses
cited spectral duality and `Q~(M_n)=n^2`, `R~(M_n)=n^omega`. The geometric
decoupling is conditional on an unrefereed 2025 preprint. `Alt_3` rank and
border rank rely on cited literature (with exact 5-term upper certificate
in-lane). No priority/novelty over the cited authors or committed sibling
lanes is claimed. No claim outside the declared definitions/hypotheses.

---

## 12. Deterministic reproduction and test coverage

`python3 -m experiments.round18_mm_decouple.run_all` writes canonical sorted
`data/results.json` (ints/strings/lists/dicts/bools only; no floats, no
`Fraction(` text) and `manifest.json` with SHA-256 of `results.json`, all six
owned source files and `tests/test_round18_mm_decouple.py`. The runner takes
under one second (declared caps small). `tests/test_round18_mm_decouple.py`
checks schema/prefix/owner/round, manifest hashes, deterministic rebuild,
claims schema/statuses, no floats/RNG/clock/sibling imports and no `Fraction(`
text in results, all declared checks passing, and independent recomputation of
the Wedderburn equalities, group/cocycle profiles, slice-space rank-one-span
constraints, `Alt_3` 5-term/profile/box/slice certificates, OA/twisted
profiles, `p_4` rational marginals, omega arithmetic, resource algebra, and
small graph cut-rank profiles.

---

## Post-audit Alt_3 correction (coordinator, from round18_source_novelty2)

Gesmundo–Zuiddam, arXiv:2307.06115v2, Lemma 2.5 proves `Q~(D)=3` for `D=e1∧e2∧e3`, which is the alternating/determinant tensor `Alt_3` (same identification noted by Krishna–Makam and attributed to CW90/CGLV22; unrefereed v2 but corroborated).  Thus `Q~(Alt_3)=3` is prior, not open in `[2,3]`; the spectral-separator criterion reduces to `R~(Alt_3)>3` with `R~ in [3,5]`.  `Q(Alt_3)=2`, `R=5` are prior/immediate (Krishna–Makam Theorem 1.3/Prop 3.5; Ilten–Teitler Theorem 3.1).  No relation to `omega>2` is known.
