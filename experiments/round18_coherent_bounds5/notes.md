# Round-18 lane `round18_coherent_bounds5`

**Coherent extraction bounds V: output-slice dependency support bound, monomial
mixing, and a character-spanning bound for the one-sided character ansatz.**

Base commit `fbaf7c8`.  Owner: `round18-coherent-bounds5`.  Prefix `R18CB5-`.
Runner `python3 -m experiments.round18_coherent_bounds5.run_all`,
tests `python3 -m pytest -q tests/test_round18_coherent_bounds5.py`.

All lane files are owned exclusively by this lane
(`experiments/round18_coherent_bounds5/**`,
`tests/test_round18_coherent_bounds5.py`).  Sibling lanes were read as
committed text/JSON/TSV only and never imported or edited.

---

## 1. Scope, field and definitions

`G = F_2^m` (labels are `int` bit patterns, group law `^`), `N = 2^m`.  For a
phase `omega : G x G -> {+1,-1}` with **all** entries nonzero,

    T_omega = sum_{a,b in G} omega(a,b) e_a (x) e_b (x) e_{a^b} (x) e_{a^b}

is a 4-party tensor on `C^N (x) C^N (x) C^N (x) C^N`.

* `m = 2n`, `omega == 1`: `T_trivial^{tensor n}`.
* `m = 2n`, `omega(a,b) = (-1)^{<a_high, b_low>}` on the split
  `a = (a_low,a_high)`, `b = (b_low,b_high)` of `n` bits each:
  `T_pauli^{tensor n}` (at `n = 1` this is the cocycle
  `P_A P_B = (-1)^{A_high B_low} P_{A^B}` of the committed group-algebra lane).
* `T(F_2^m)` denotes `T_omega` for the trivial phase on `F_2^m`; note
  `T(F_2^{2n}) = T_trivial^{tensor n}` and `T(F_2^3)^{tensor 2} = T(F_2^6)`.

A **restriction** `<r>_4 <= T_omega` is a quadruple of `r x N` matrices
`A_0..A_3` over a field `F` (rows are output coordinates) with

    sum_{a,b} omega(a,b) u_a (x) v_b (x) W_{a^b} (x) Y_{a^b}
        = sum_{j<r} e_j (x) e_j (x) e_j (x) e_j ,
    u_a = A_0 e_a, v_b = A_1 e_b, W_c = A_2 e_c, Y_c = A_3 e_c .       (R)

`Q` is the largest `r` with `<r>_4 <= T` (subrank), `Q~` the asymptotic
subrank.  `c = (729/16)^{1/3} = 9/2^{4/3}`; `target_n = min{r in Z_{>0} :
16^n r^3 > 729^n}` is the least `r` with `r > c^n`.

**Fields.**  All finite certificates are exact over `Q` (`int`,
`fractions.Fraction`) with `F_2` bit labels.  Rank/dimension statements
(Proposition 2.1, Lemma A, the method no-go) hold over **any** field.
Walsh/character statements (Lemmas B0, B1) require **char != 2**.
No floats, no RNG, no clock, no third-party or sibling-lane imports.

---

## 2. Slice reduction (used throughout)

**Proposition 2.1.**  Let (R) hold over any field `F`.

1. `rank(A_i) = r` for `i = 0,1,2,3`.
2. Writing `x_c := sum_{a^b = c} omega(a,b) u_a (x) v_b` (an `r x r` matrix)
   and `w_c := W_c Y_c^T = (A_2 e_c)(A_3 e_c)^T` (`rank w_c <= 1`),

       sum_c x_c (x) w_c = sum_j E_jj (x) E_jj ,
       equivalently  sum_c (x_c)_{ij} w_c = delta_{ij} E_ii   for all i,j.  (S)

3. `x_c = A_0 B_c A_1^T` with `B_c = sum_a omega(a, a^c) E_{a, a^c}` a weighted
   permutation matrix, `rank(B_c) = N`; hence `rank(x_c) >= 2r - N`.

*Proof.*  (1) the leg-0 flattening of `<r>_4` is `diag(1,...,1)` of rank `r`;
the leg-0 flattening of the restricted tensor has row space inside
`rowspace(A_0)`, so `r <= rank(A_0) <= r`; symmetrically for the other legs.
(2) grouping (R) by `c = a^b` gives `sum_c x_c (x) W_c (x) Y_c = sum_j
e_j^{x4}`; pairing the first two indices of `x_c` with the last two legs gives
(S).  (3) direct computation; `B_c` is a permutation matrix with all entries
nonzero.  Sylvester on `A_0 B_c A_1^T` gives
`rank(x_c) >= rank(A_0) + rank(B_c) + rank(A_1) - 2N = 2r - N`.  ∎

---

## 3. Exact frontier arithmetic (re-certified, no new bound)

`target_1..target_12 = 4, 13, 46, 163, 582, 2076, 7415, 26483, 94586, 337826,
1206594, 4309533`, each certified by `16^n r^3 > 729^n >= 16^n (r-1)^3`.
Exact endpoint checks: `27 < 729/16 < 64` (`3 < c < 4`), `729/16 > 16`
(`c > 2^{4/3}`), `12^3 < (729/16)^2 < 13^3` (`12 < c^2 < 13`).

Upper bounds used in the frontier table:

* crossing-cut Sylvester cap `r_max(N) = max{r : 2r^2 - r <= N^2}`
  (`n = 1..8`: `3, 11, 45, 181, 724, 2896, 11585, 46341`);
* group-algebra bound `Q(T_trivial^{tensor n}) <= N - 2`;
* quadratic bound `Q(T_pauli^{tensor n}) <= Q(M_{2^n}) <= 2^{n-1}(2^n+1) - 1`
  (committed; its provenance is an unrefereed 2026 note, see Section 8).

Lower bounds: exact max-product DP over the certified blocks trivial
`{1: 2, 2: 6, 3: 16}` and Pauli `{1: 2, 2: 6}` giving trivial
`2, 6, 16, 36, 96, 256, 576, 1536` and Pauli `2, 6, 12, 36, 72, 216, 432, 1296`.

Resulting exact intervals (no change from the committed frontier):

| n | N | target | trivial | Pauli |
|---|---|---|---|---|
| 1 | 4 | 4 | [2, 2] obstructed | [2, 2] obstructed |
| 2 | 16 | 13 | [6, 11] obstructed | [6, 9] obstructed |
| 3 | 64 | 46 | [16, 45] obstructed | [12, 35] obstructed |
| 4 | 256 | 163 | [36, 181] **open** | [36, 135] obstructed |
| 5 | 1024 | 582 | [96, 724] **open** | [72, 527] obstructed |
| 6 | 4096 | 2076 | [256, 2896] **open** | [216, 2079] **open** (margin 3) |
| 7 | 16384 | 7415 | [576, 11585] **open** | [432, 8255] **open** |
| 8 | 65536 | 26483 | [1536, 46341] **open** | [1296, 32895] **open** |

No new general upper bound below these uppers is proved in this lane, and no
new asymptotic statement: the exact window `Q~ in [(729/16)^{1/3}, 4]` is
preserved for both twists, and no twist separation is claimed.

---

## 4. NEW Lemma A: output-slice dependency support bound

**Lemma A.**  Let (R) hold over any field `F` for any nonzero phase `omega` on
`G = F_2^m`.  Let `psi : F^N -> F^{r x r}` be `lambda |-> sum_c lambda_c w_c`.
Then every nonzero `lambda in ker psi` satisfies

        |supp lambda| <= 2 (N - r).

Over an infinite field (e.g. `Q`):  `dim ker psi <= 2(N - r)`, hence

        d_w := dim span{w_c} >= 2r - N .

*Proof.*  Let `lambda in ker psi`, i.e. `sum_c lambda_c W_c Y_c^T = 0` as an
`r x r` matrix.  For every vector `beta in F^r`,

    0 = sum_c lambda_c W_c (Y_c^T beta) = sum_c (lambda_c Y_c^T beta) W_c ,

so `mu(beta) := (lambda_c Y_c^T beta)_c` lies in `ker(A_2)`, i.e.
`diag(lambda) . im(A_3^T) <= ker(A_2)`.  By Proposition 2.1(1) `rank(A_3^T) = r`
and `dim ker(A_2) = N - r`.  Since `ker(diag lambda)` has dimension
`N - |supp lambda|`, the restriction of `diag(lambda)` to the `r`-dimensional
space `im(A_3^T)` has kernel of dimension at most `N - |supp lambda|`, so

    r - (N - |supp lambda|) <= dim(diag(lambda).im(A_3^T)) <= N - r ,

i.e. `|supp lambda| <= 2(N - r)`.  For the corollary, if `lambda_1..lambda_k`
is a basis of `ker psi` then over an infinite field a generic linear
combination has support equal to the union of the basis supports (the set where
a coordinate cancels is a finite union of hyperplanes), which by the support
bound has size `<= 2(N-r)`; every basis vector is supported inside that union,
so `k <= 2(N-r)`.  ∎

**Exact certificates.**  `core.dep_kernel_report` computes `ker psi` exactly by
rational RREF on the `r^2 x N` slice matrix.

* `N = 8, r = 4` (pair-class certificate of Section 7): `dim ker = 4`,
  `d_w = 4`, basis supports `2, 2, 2, 2`, and the deterministic combination
  attains support `8 = 2(N - r)`: **Lemma A is tight** at `N = 8, r = 4`.
* `N = 16, r = 5` (pair-class certificate of Section 7): `dim ker = 11`,
  `d_w = 5`, generic combination support `16 <= 22 = 2(N - r)`.
* `d_w >= 2r - N` holds on both (0 and 0 respectively).

**Corollary A.2 (method no-go).**  Put `d_x := dim span{x_c}`.  The `r^2 x r^2`
slice matrix `M = sum_c vec(x_c) vec(w_c)^T = sum_j vec(E_jj) vec(E_jj)^T` has
rank exactly `r`; Sylvester gives `r >= d_x + d_w - N`, i.e.
`d_x + d_w <= N + r`.  With `d_x >= max_c rank(x_c) >= 2r - N`
(Proposition 2.1(3)) and `d_w >= 2r - N` (Lemma A),

    r >= d_x + d_w - N >= (2r - N) + (2r - N) - N = 4r - 3N  ==>  r <= N .

So the slice-dimension + slice-dependency + per-slice-rank package cannot
improve the trivial bound `r <= N` at any `N` (`core.slice_dimension_method_table`,
`n = 1..6`).  This is an honest no-go for that method, not a statement about `Q`.

---

## 5. NEW Lemma B0 and Theorem B1: the one-sided character ansatz

Throughout this section `char F != 2`, `omega == 1` (trivial twist),
`T = T_trivial` on `G = F_2^m`, `N = 2^m`.  `chi_p(a) = (-1)^{<p,a>}`.

**Definition (one-sided character ansatz).**  `<r>_4 <= T` is realized by
`A_0..A_3` with `rowspace(A_0) = span{chi_{p_1},...,chi_{p_r}}` for `r`
distinct characters `p_i in G`.  Equivalently `A_0 = C P` with `C in GL_r(F)`
and `P_{i,a} = chi_{p_i}(a)` (rank `r` of `A_0` gives equality of the two
spaces).  Put `V := span_{F_2}{p_1,...,p_r}`, `t := dim V`,
`H := V^perp = {c : chi_{p_i}(c) = 1 for all i}`, `s := |H| = N/2^t`.  The
**pattern** of `c` is `sigma(c) := (chi_{p_1}(c),...,chi_{p_r}(c)) in {+1,-1}^r`;
the pattern classes are the `2^t` cosets of `H`, each of size `s`.

**Lemma B0 (mixing is forced to be monomial).**  In the setting above, `C` is a
monomial matrix (exactly one nonzero entry per row and column).

*Proof.*  Write `u_a = A_0 e_a = sum_k C_{.k} chi_{p_k}(a)`.  Expand the rows of
`A_1` in the character basis: `(A_1)_{j,b} = sum_{l in G} Ghat_j(l) chi_l(b)`
(Walsh inversion, char != 2), and put `G_{jk} := Ghat_j(p_k)`.  For `c in G`,

    x_c = sum_{a^b=c} u_a (x) v_b
        = sum_{k,j} C_{.k} (x) e_j sum_a chi_{p_k}(a) (A_1)_{j,a^c}
        = N sum_k chi_{p_k}(c) C_{.k} (x) G_{.k} ,

using `sum_a chi_{p_k}(a) chi_l(a^c) = chi_l(c) sum_a chi_{p_k+l}(a)
= N delta_{l,p_k} chi_{p_k}(c)`.  Substituting into (S) and setting
`F_k := sum_c chi_{p_k}(c) w_c` gives

    N sum_k C_{.k} (x) G_{.k} (x) F_k = sum_j e_j^{x4} .             (T)

Apply `C^{-1}` to the first leg and put `f_j := C^{-1} e_j =
sum_k (C^{-1})_{kj} e_k`:

    N sum_k e_k (x) G_{.k} (x) F_k = sum_j f_j (x) E_jj ,
hence, comparing the coefficient of `e_k` and then of `e_i`,
    N (G_{.k})_i F_k = (C^{-1})_{ki} E_ii   for all i, k.            (U)

Because `C^{-1}` is invertible, row `k` of `C^{-1}` is nonzero; if `G_{.k} = 0`
then (U) forces row `k` of `C^{-1}` to vanish, a contradiction.  So
`G_{.k} != 0`, and then (U) forces `F_k != 0` as well.  Pick `i_0` with
`(G_{.k})_{i_0} != 0`; then `F_k = (C^{-1})_{k i_0} / (N (G_{.k})_{i_0}) .
E_{i_0 i_0}`.  For any `i != i_0` with `(C^{-1})_{ki} != 0`: if
`(G_{.k})_i = 0` then (U) reads `0 = (C^{-1})_{ki} E_ii`, impossible; otherwise
`F_k` is a nonzero multiple of both `E_{i_0 i_0}` and `E_ii`, forcing
`i = i_0`.  Hence row `k` of `C^{-1}` has exactly one nonzero entry; `k` was
arbitrary, so `C^{-1}` and therefore `C` is monomial.  ∎

**Theorem B1 (character spanning bound).**  If `<r>_4 <= T` is realized in the
one-sided character ansatz with `r` distinct characters spanning the `t`-fold
space `V`, then

        2r <= 2^t + N / 2^t  =  2^t + s ,   where s = |V^perp| .

*Proof.*  By Lemma B0, `C` is monomial; absorbing the column permutation into
the output relabelling (a local symmetry of `<r>_4`) and the nonzero scalars
into `G`, assume `C = I`, so `A_0 = P` and (T) reads
`N sum_k e_k (x) G_{.k} (x) F_k = sum_j e_j^{x4}`.  Comparing coefficients:
`G_{.k} = g_k e_k` and `F_k = a_k E_{kk}` with `a_k != 0` (since
`N G_{.k} (x) F_k = E_{kk} != 0`).

The 2^t patterns form a group isomorphic to `F_2^t` and the functions
`sigma |-> sigma_i` (`i = 1..r`) are `r` distinct characters of it (the `p_i`
are distinct, so the coordinate functionals differ on the image subgroup of
`c |-> (p_i.c)_i`), hence are orthogonal:
`sum_{sigma in Sigma} sigma_i sigma_j = 2^t delta_{ij}` (checked exactly for
all bounded character families in `core.orthogonality_check`).

Group the slice weights by pattern: `S_sigma := sum_{c in class sigma} w_c`, so
`rank S_sigma <= |class sigma| = s` and `F_i = sum_sigma sigma_i S_sigma`.
Multiplying `sum_sigma sigma_i S_sigma = a_i E_ii` by `sigma_j` and summing over
`sigma in Sigma` gives `2^t S_{sigma'} = sum_i (sigma')_i a_i E_ii`, i.e.

    S_sigma = (1/2^t) sum_i a_i sigma_i(sigma) E_ii   for every sigma. (*)

Now let `f_{ab}(sigma) := (S_sigma)_{ab}` be the `F^{r x r}`-valued function on
`Sigma`.  Its Fourier coefficients at the `r` prescribed characters are
`(F_i)_{ab} = a_i delta_{ab} delta_{ia}`; the remaining `2^t - r` characters
of `Sigma` carry the remaining coefficients.  Walsh inversion yields the exact
decomposition

    S_sigma = D(sigma) + G(sigma),    D(sigma) = (1/2^t) sum_i a_i sigma_i(sigma) E_ii ,

where `G(sigma)` is a linear combination of the `2^t - r` remaining Fourier
coefficient matrices, so `rank G(sigma) <= 2^t - r`, while `rank D(sigma) = r`
(all `a_i != 0`, diagonal).  Therefore

    r = rank D(sigma) <= rank S_sigma + rank G(sigma) <= s + (2^t - r) ,  ∎

**Corollaries.**

1. *`t = m` (characters span the whole dual, `s = 1`):* `2r <= N + 1`, i.e.
   `r <= (N+1)/2`.  This **recovers the committed one-sided character bound
   CRM-2** (round18_coherent_rank_methods) by an independent route.
2. *Perfect-pattern family `r = 2^t`:* `2r <= r + N/r`, i.e. `r^2 <= N`
   (so `r <= 4` at `N = 16` and `r <= 2` at `N = 8` in that subfamily).
3. *`N = 8` (`T(F_2^3)`, `t <= 3`):* effective caps per `t` are
   `t=1: 2`, `t=2: 3`, `t=3: 4`; the family cap is `4 = N/2`.  Therefore the
   one-sided character family **cannot** realize `<5>_4 <= T(F_2^3)`, so it
   cannot decide the open value `Q(T(F_2^3)) in {4,5}`.  This is a scoped
   no-go for a method, not a statement about `Q(T(F_2^3))`.
4. *`N = 16` (`T_trivial^{tensor 2}`, `t <= 4`):* effective caps
   `t=1: 2`, `t=2: 4`, `t=3: 5`, `t=4: 8`; the family cap `8` is attained only
   at `t = 4` (characters spanning all of the dual), i.e. any family member
   with `r >= 6` must have `t = 4`.
5. *Family caps for `n = 1..4` (N = 4, 16, 64, 256):* `2, 8, 32, 128`, equal to
   `floor((N+1)/2)`; they obstruct `target_n` for `n = 1..6` (as committed) and
   are **weaker** than the crossing cap for `n >= 2` (`11, 45, 181, 724`).

The bound is **strictly sharper than CRM-2 whenever `t < m`** and coincides
with it at `t = m`, so no numerical improvement over the committed
`(N+1)/2` family cap is claimed; the improvement is the `t`-dependence and the
`N = 8` method no-go.

**Bounded exact grid check of Lemma B0** (`core.cmom_lemma_grid`,
`r <= 3`, grid `{-1,0,1}`): every nonzero row `a` (26 rows) and every nonzero
`v = G_{.k}` (26 vectors) is enumerated, the `r^3`-equation system (U) is solved
exactly in the `r^2` entries of `F_k` over `Q` (676 systems).  **Zero
violations**: no row with two or more nonzero entries admits a nonzero `F_k`.
Coverage: every nonzero row vector on the grid extends to an invertible matrix
and all 48 invertible `2 x 2` matrices on the grid have their rows enumerated.

---

## 6. Method no-go ledger

| method | what it yields | reference |
|---|---|---|
| single-cut Sylvester | `r <= r_max(N) ~ N/sqrt(2)` | committed CRM-5 / CN6-03 |
| diagonal-slice / diagonal-sparsity | `r <= N/2` in those structured families | committed CF2-03 |
| monomial/coordinate box | `r <= floor((N+2)/3)` | committed CRM-1 |
| group algebra | `r <= N - 2` | committed CGA-1 |
| one-sided character ansatz | `2r <= 2^t + N/2^t` (cap `(N+1)/2` at `t=m`) | **Theorem B1 (this lane)** |
| slice dimension + Lemma A + per-slice rank | `r <= N` only (trivial) | **Corollary A.2 (this lane)** |

No method in this table closes the open targets `T_trivial^{tensor 4}` (163) or
`T_pauli^{tensor 6}` (2076).

---

## 7. Exact certificates rebuilt in this lane

All certificates are stored as exact `Fraction` maps and verified by two
independent exact computations: the compressed slice identity (S) and the
sparse direct 4-party contraction (R).  Every local map has rank exactly `r`.

1. **`n = 1` box, both twists, `r = 2`** (`N = 4`):
   `A = {0,1}`, `B = {0,2}`, `C = {0,3}`.  Slice identity and direct
   contraction both pass exactly for `trivial` and `pauli`
   (`<2>_4 <= T_trivial`, `<2>_4 <= T_pauli`).
2. **`n = 2` boxes, both twists, `r = 6`** (`N = 16`):
   identity box `A = [0,1,2,4,8,15]`, `B = [0,6,9,14,13,12]`,
   `C = {0,3,5,7,10,11}` and obstruction box
   `A = [0,1,4,6,9,10]`, `B = [0,2,8,11,14,15]`, `C = {0,3,5,7,12,13}`;
   matching `c_i = A_i ^ B_i`, tri-colored sum-free condition verified.
   Both contract exactly to `<6>_4` for `trivial` **and** `pauli` (the phase
   `omega(a_i,b_i)` is absorbed exactly in the last leg).
3. **`m = 3, r = 4` pair-class certificate** (`N = 8`, `T(F_2^3)`):
   `p = [3,5,6,7]`, pairs `[(0,4),(1,3),(6,7),(2,5)]`, weights
   `lambda = +-1/16` (committed parameters re-certified).  Exact contraction
   to `<4>_4`; `t = 3 = m`, `s = 1`, `rank G = 4 = 2^t - r` (**the rank bound
   in Theorem B1 is tight here**), `2r = 8 <= 9 = 2^t + s`.
4. **`m = 4, r = 5` pair-class certificate** (`N = 16`,
   `T_trivial^{tensor 2}`), derived in-lane:
   `p = [15,7,11,13,14]` (`1111, 0111, 1011, 1101, 1110`),
   `delta = [15,8,4,2,1]`, giving `M = I_5 + J_5` over `F_2`
   (`p_i . delta_j = 1 - delta_ij`, `rank_{F_2} M = 4 = m`);
   disjoint pairs `[(0,15),(1,9),(2,6),(5,7),(10,11)]` (deterministic greedy
   choice) and weights `lambda_{u_j} = lambda_{v_j} = 1/(2 N chi_{p_j}(u_j))`.
   Exact contraction to `<5>_4` verified; `t = 4`, `s = 1`, `rank G = 5 <= 11`,
   `2r = 10 <= 17`.  (This **reproduces** the committed `r = 5` lower bound at
   `N = 16`; it does not improve it — the box lower bound is already `6`.)
5. **Boxes are provably outside the character family:** each box row is a Dirac
   vector whose Walsh transform is a full-support character, so
   `rowspace(A_0)` needs `N` characters and cannot be spanned by `r = 6`
   characters (`core` check: `16/16` nonzero Fourier coefficients per row).
   Hence Theorem B1 does not bound the box certificates.

---

## 8. Honest negatives, open ledger and residual risks

**No new general upper bound** below the committed frontier and **no improved
lower bound**: no `<7>_4 <= T_trivial^{tensor 2}`, no `<7>_4 <=
T_pauli^{tensor 2}`, no `<5>_4 <= T(F_2^3)` is constructed in this lane; the
certified lower bounds are the committed boxes plus the `r = 5` re-certified
`N = 16` pair-class certificate (subsumed by the box bound 6).

**No asymptotic claim.**  `Q~(T_trivial)` and `Q~(T_pauli)` remain in
`[(729/16)^{1/3}, 4]`; no twist separation; no finite bound is promoted.

**Open ledger preserved.**  `T_trivial^{tensor 4}` target 163 in `[36, 181]`;
`T_trivial^{tensor 5}` target 582 in `[96, 724]`; `T_pauli^{tensor 6}` target
2076 in `[216, 2079]` (margin 3); `T_pauli^{tensor n>=7}` open;
`Q(T(F_2^3)) in [4,5]`; exact `Q(T_trivial^{tensor 2}) in [6,11]`,
`Q(T_pauli^{tensor 2}) in [6,9]`; general `Q <= N/2` conjecture open; exact
`Q(M_m)` for `m >= 8` open; `omega > 2` open.

**Residual risks.**

1. The symbolic proofs (Lemma A, Lemma B0, Theorem B1, Corollary A.2) are
   human-audited and supported by exact finite certificates and a bounded exact
   grid check; they are **not** machine-formalised.
2. Theorem B1's family cap equals the committed CRM-2 bound at `t = m`; the
   novelty is the `t`-dependence, the `C`-monomial reduction and the `N = 8`
   method no-go.  No priority or novelty over the cited literature or the
   committed siblings is claimed.
3. The `n = 2` Pauli interval `[6, 9]` relies on the committed quadratic bound
   `Q(M_4) <= 9`, which traces to an unrefereed 2026 note
   (`hexagon:2612.04515v1`) via committed sibling text; the crossing bound
   `11` is unconditional.
4. All finite computations are bounded by the caps declared in
   `results.json:parameters.caps` and certify finite facts only.
5. Lemma A's corollary (`dim ker <= 2(N-r)`) uses a generic-combination
   argument over an infinite field; the support bound for a single `lambda`
   holds over any field.

---

## 9. Provenance

Startup `web_search`/`fetch_content` were executed before any lane file was
created: `web_search` response ids `my146swxtth038`, `my1470o2zrfeok`;
`fetch_content` response id `my146uu3jrsamx`
(`https://arxiv.org/abs/1709.07851`, readable abstract, quoted verbatim in
`sections.QUOTES` with a normalised SHA-256 hash).

* **CVZ** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
  asymptotic spectrum of tensors*, arXiv:1709.07851v3 (submitted 2018-05-26),
  J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996.  Used for the
  restriction/asymptotic-subrank definitions and the open window `[c,4]`; no
  CVZ theorem is re-proved here.
* **Kleinberg** — arXiv:1605.08416v1, *A nearly tight upper bound on tri-colored
  sum-free sets in characteristic 2*.  The statement returned by `web_search`
  (`my1470o2zrfeok`) is an autogenerated summary and is **not** used as
  evidence; the Kleinberg numbers used in this lane are carried from committed
  sibling text (R18CF2-04/R18CF2-11, R18CRM-12).
* **KMZ** — arXiv:2002.09472v3 (Discrete Analysis 2023:1, DOI
  10.19086/da.73322), carried from committed text; the slice-rank value `N`
  used only inside the method table is re-derived symbolically.
* **Sibling lanes read as committed text/JSON/TSV only** (never imported or
  edited): `round18_coherent_n2_exact`, `round18_coherent_group_algebra`,
  `round18_coherent_frontier2`, `round18_coherent_witness4`,
  `round18_coherent_rank_methods`, `round18_coherent_n6`,
  `round18_coherent_asymptotic3`.

---

## 10. Caps and reproducibility

`python3 -m experiments.round18_coherent_bounds5.run_all` runs 13 exact checks
in ~2 s and writes `data/results.json` plus `manifest.json` (SHA-256 of
`data/results.json` and of every source file).
`python3 -m pytest -q tests/test_round18_coherent_bounds5.py` re-derives the
target/crossing/DP tables, the box and pair-class contractions (including the
`m = 4, r = 5` construction) and verifies the manifest hashes.
Declared caps: target table `n <= 12`, crossing/frontier/DP `n <= 8`, exact
contraction `r <= 6` (`r^4 <= 4000` for the direct path), character-family caps
`n <= 4`, rank checks per certificate `<= 64`, Lemma B0 grid `r <= 3` on
`{-1,0,1}` (676 exact systems), orthogonality `m <= 6` with `<= 40` character
sets per `(m,r)` (totals `1,6,28,77,174,250` for `m=1..6`), dependency kernel combinations `<= 64`, matrix dimension
`<= 16`.  No unbounded search, no brute force, no black-box optimisation.
