# Round-18 lane `round18_coherent_n6` — crossing-cut obstructions, class-structured `N/2`, pair-class no-go and the `n >= 6` frontier

Owner `round18-coherent-n6` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18CN6-` · directory `experiments/round18_coherent_n6/` ·
test file `tests/test_round18_coherent_n6.py` · base commit `d34c40d`.

Commands:

```bash
python3 -m experiments.round18_coherent_n6.run_all
python3 -m pytest -q tests/test_round18_coherent_n6.py
```

All central arithmetic is exact over `Q` (Python `int` and
`fractions.Fraction`) with `F_2` bit labels for characters. There is **no
floating point, no randomness, no wall clock and no sibling-lane import** in
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`. Bounded exact computations have declared caps
(`results.json.parameters.caps`) and certify finite facts only; no finite
search is promoted to an asymptotic theorem. Committed sibling lanes are read
as committed text only and never imported or edited.

**Startup web-search / fetch verification (executed before lane edits).**
`web_search` response id `my0y6azmqtr1vo` (three queries: CVZ support/quantum
functionals and bipartitions; subrank of matrix multiplication tensor;
tri-colored sum-free growth rate). `fetch_content` response ids
`my0y6az90gnj2j` (arXiv:1709.07851 abstract), `my0y6oayph4ybg`
(arXiv:2002.09472v3 HTML, Theorem 6.1), `my0y6t6i285zw7` (ar5iv full HTML of
arXiv:1709.07851). Exact versions, URLs, theorem numbers, normalised quotes
and SHA-256 hashes are in Section 11 and `results.json`.

Status labels: **proved** (self-contained symbolic argument here plus exact
finite certificates), **independently reproduced** (named external or
committed statement with exact version/provenance), **conjectural/open**,
**refuted** (explicit exact counterexample), **scoped structured no-go**
(proved only for a declared restricted family).

---

## 0. Short verdict

Let `c = (729/16)^{1/3} = 9/2^{4/3}` and
`target_n = min{r in Z_{>0} : 16^n r^3 > 729^n}` with
`target_1..target_8 = 4, 13, 46, 163, 582, 2076, 7415, 26483`. Let
`T_omega = sum_{a,b in G} omega(a,b) e_a e_b e_{a+b} e_{a+b}` on
`G = F_2^m` (`N = |G| = 2^m`), `T_trivial = T_omega` with `omega = 1`,
`T_pauli` with `omega(a,b) = (-1)^{a_1 b_2}`, and
`T_trivial^{tensor n} = T(F_2^{2n})` (`N = 4^n`, `N^2 = 16^n`).

1. **New unconditional crossing-cut Sylvester theorem.** For every `m >= 1`,
   every phase `omega: G x G -> K \ {0}` with all entries nonzero, and
   `N = 2^m`, any restriction `<r>_4 <= T_omega` satisfies

   ```
   2 r^2 - r <= N^2 .
   ```

   Hence `Q(T_omega) <= r_max(N) := max{r : 2r^2 - r <= N^2} =
   floor((1 + sqrt(1 + 8 N^2))/4)`. For `T_kind^{tensor n}` (`N = 4^n`):

   ```
   r_max(1..8) = 3, 11, 45, 181, 724, 2896, 11585, 46341 .
   ```

   *Proof (one paragraph).* Flatten `<r>_4 <= T_omega` across `{02}|{13}`.
   The unit tensor flattens to a diagonal matrix of rank `r`. The crossing
   flattening of `T_omega` is a weighted permutation matrix of full rank
   `N^2` (support `{(a,b,a+b,a+b)}` gives a bijection
   `(a, a+b) <-> (b, a+b)` and all coefficients `omega(a,b)` are nonzero).
   Singleton flattening rank `N` forces every local map `A_i: K^N -> K^r` to
   have rank `r`, so `A_0 x A_2` and `A_1 x A_3` have rank `r^2`. Sylvester's
   inequality gives `r >= r^2 + N^2 + r^2 - 2 N^2 = 2r^2 - N^2`. QED.

2. **NEW obstructions for `T_trivial`.** `r_max(2) = 11 < 13 = target_2` and
   `r_max(3) = 45 < 46 = target_3`. Therefore **target 13 at `n=2` and target
   46 at `n=3` are IMPOSSIBLE for `T_trivial`** (previously open in committed
   `round18_coherent_algebra`). The updated unconditional verdict table is:

   | n | target | trivial upper | trivial status | pauli upper | pauli status |
   |---|---|---|---|---|---|
   | 1 | 4 | 3 (exact `Q=2` committed) | obstructed | 2 | obstructed |
   | 2 | 13 | **11** | **obstructed (new)** | 9 | obstructed |
   | 3 | 46 | **45** | **obstructed (new)** | 35 | obstructed |
   | 4 | 163 | 181 | open | 135 | obstructed |
   | 5 | 582 | 724 | open | 527 | obstructed |
   | 6 | 2076 | 2896 | open | 2079 | open |
   | 7 | 7415 | 11585 | open | 8255 | open |
   | 8 | 26483 | 46341 | open | 32895 | open |

   Here trivial upper is `min(4^n - 1, r_max(n))` and Pauli upper is
   `min(4^n - 1, r_max(n), 2^{n-1}(2^n+1)-1)` (the last from committed
   `R18CALG` Theorem CALG-1 via `Q(T_pauli^{tensor n}) <= Q(M_{2^n})`).

3. **Class-structured `N/2` theorem (proved for the selector/converse family).**
   Let `C_1,...,C_r` be disjoint nonempty classes in the output label set `G`
   (`N = |G| = 4^n` even) and suppose the restriction `<r>_4 <= T_omega`
   factors through the converse reduction, i.e. `P M_j Q^T = E_jj` with
   `M_j = sum_{c in C_j} lambda_c S_c` and `P,Q` full-row-rank `r x N`. Then

   ```
   r <= (N+1)/2,  and hence  r <= N/2  for even N .
   ```

   *Proof.* If some `|C_j| = 1`, then `M_j = lambda_c S_c` is a nonzero scalar
   multiple of a weighted permutation matrix, so `rank(M_j) = N`; Sylvester
   gives `1 = rank(P M_j Q^T) >= 2r + N - 2N`, i.e. `r <= (N+1)/2`. If all
   `|C_j| >= 2`, disjointness gives `2r <= sum_j |C_j| <= N`, i.e. `r <= N/2`.
   In both cases `r <= N/2` for even `N`. QED.

   This proves the proposed `Q <= N/2` bound for the entire class-structured
   family (all coordinate boxes and the committed `N=8` `<4>_4` certificate).
   It is **tight**: the `N=8` pair-class certificate has `r = 4 = N/2`, and
   the `N=4` box has `r = 2 = N/2`. The general conjectured `Q <= N/2` remains
   OPEN because the forward passage from an arbitrary restriction to classes
   is false (reproduced counterexample, Section 7).

4. **Pair-class character `no-go` and the `N=8` non-scaling.** For the
   character-diagonal pair-class family (`A_0 = A_1 =` character matrix of `r`
   distinct characters; disjoint pair classes; `A_2` carries `lambda`, `A_3`
   indicators), the restriction identity forces `M = I_r + 1 t^T` over `F_2`
   where `M_{ij} = p_i . delta_j`, so `rank_{F_2}(M) <= m`; with disjointness
   `2r <= N = 2^m` this yields

   ```
   r <= min(m+1, 2^{m-1}) .
   ```

   At `m=3` (`N=8`) this is `4 = m+1 = 2^{m-1}` (the committed `<4>_4 <=
   T(G_3)` certificate is extremal). At `m=4` (`N=16`,
   `T_trivial^{tensor 2}`) this is only `5 < 6` (the box lower bound). An
   explicit exact `<5>_4 <= T_trivial^{tensor 2}` certificate is built here;
   the `N=8` certificate does not scale to improve `n=2`.

5. **Proposed `Q <= N/2` (open) — conditionality and gap.** If
   `Q(T_omega^{tensor n}) <= N/2 = 2^{2n-1}` held for all `n`, then targets are
   obstructed exactly for `n = 1..6` (`2<4, 8<13, 32<46, 128<163, 512<582,
   2048<2076`) and NOT for `n >= 7` (`8192 > 7415, 32768 > 26483`). It gives
   the same asymptotic upper endpoint `Q~ <= 4` (`(N/2)^{1/n} -> 4`) and does
   **not** prove `Q~ = c`. The unconditional crossing bound `r_max(n) ~
   N/sqrt(2) = 0.707 N` is strictly weaker than `N/2` and does not settle the
   conjecture.

6. **`T_pauli^{tensor n}` for `n >= 6` (target 2076 etc.).** At `n=6` the exact
   window is `[216, 2079]` versus target `2076`: lower `216` from tensor
   products of the certified `n=2` `<6>_4` box; upper `2079 = 2^{5}(2^6+1)-1`
   from the committed CALG-1 quadratic bound on `Q(M_64)`. The crossing bound
   `r_max(6) = 2896` and `D-1 = 4095` are weaker. **The CALG-1 necessary
   conditions admit an explicit feasible multiset of size `2079` for `r=64`**
   (`(33,32)^1039, (32,33)^1039, (32,32)^1`, exact `Fraction` budget checks),
   equal to the analytic bound `r(r+1)/2 - 1 = 2079`; hence the quadratic
   method provably cannot exclude `Q(M_64) = 2079` and cannot obstruct target
   `2076`. Any improvement must use genuinely new rank/structural input. For
   `n=7,8` the best upper bounds `8255, 32895` still exceed targets
   `7415, 26483`.

7. **Reproduced counterexample and character-diagonal ansatz.** The committed
   construction-lane forward lemma `span{u_c} = D_r` is false: the exact
   `Mat_2 x Mat_2` data `T_1=E_11, T_2=E_22, T_3=E_11` and
   `u_1=E_11+E_12, u_2=E_22, u_3=-E_12` satisfy
   `sum_c T_c (x) u_c = E_11 (x) E_11 + E_22 (x) E_22` but
   `dim span{u_c} = 3 > 2 = dim D_2` and `u_1` is non-diagonal. The
   character-diagonal ansatz satisfies `r <= (N+1)/2` (Sylvester), excluding
   `r = 3,4` at `N=4`, `r = 5..8` at `N=8`, and `r = 9..16` at `N=16`.

8. **Honest negatives / open ledger.** `Q(T_trivial^{tensor n})` for
   `n = 4..8` (targets `163,582,2076,7415,26483`) and
   `Q(T_pauli^{tensor n})` for `n >= 6` remain open; exact `Q~` stays in
   `[c,4]`; the general `Q <= N/2` conjecture is open; no `<7>_4` or higher
   restriction into `T_trivial^{tensor 2}` is constructed; no asymptotic
   improvement results (endpoint still `4`).

---

## 1. Definitions, fields, hypotheses, caps

- **Groups and tensors.** `G = F_2^m`, `N = |G| = 2^m`, addition bitwise XOR.
  `T_omega = sum_{a,b in G} omega(a,b) e_a x e_b x e_{a+b} x e_{a+b}` with
  `omega: G x G -> K \ {0}` all entries nonzero. `T_trivial` has `omega = 1`;
  `T_pauli` has `omega(a,b) = (-1)^{a_1 b_2}` on each two-bit block.
  `T_trivial^{tensor n} = T(F_2^{2n})` and `T_pauli^{tensor n}` are the
  `n`-fold tensor powers (`N = 4^n`, support size `N^2 = 16^n`).
- **Restriction / subrank.** `S <= T` iff `S = (A_0 x A_1 x A_2 x A_3) T`
  for linear maps `A_i`; `<r>_4 = sum_{j=1}^r e_j^{tensor 4}`;
  `Q(T) = max{r : <r>_4 <= T}`; `Q~(T) = lim_n Q(T^{tensor n})^{1/n}`
  (CVZ arXiv:1709.07851v3 Section 1.1).
- **Slices.** `S_c[a,b] = omega(a,b)` if `a+b = c`, else `0`; with
  `x_c = A_0 S_c A_1^T`, `w_c = (A_2 e_c)(A_3 e_c)^T`, the restriction
  identity is `sum_c x_c (x) w_c = sum_{j=1}^r E_jj (x) E_jj` (committed
  `R18CTN2` Theorem 1), forcing `rank(A_i) = r` and
  `D_r = span{E_jj} subseteq span{x_c}`.
- **Matrix multiplication tensor.** `M_m = <m,m,m>` in matrix units, local
  dimension `m^2`; `Q(b,a,c)` rectangular subrank; `Q_r = Q(r,r,r)`.
  `Q(T_pauli^{tensor n}) <= Q(M_{2^n})` (duplicate-output contraction,
  committed `R18COBS`/`R18CALG`). KMZ Theorem 6.1 gives
  `Q_bar(<m,m,m>) = GR(<m,m,m>) = ceil(3m^2/4)`; committed `R18CALG`
  Theorem CALG-1 gives `Q_r <= r(r+1)/2` and `<= r(r+1)/2 - 1` for even `r`.
- **Targets.** `c = 9/2^{4/3} = (729/16)^{1/3}` (committed Round-17
  Kleinberg/KSS text); `target_n = min{r in Z_{>0} : 16^n r^3 > 729^n}`
  (`r > c^n` iff `16^n r^3 > 729^n`).
- **Fields.** Finite certificates over `Q` and `F_2` labels; the crossing-cut
  and class-structured arguments use only rank/dimension and hold over any
  field; asymptotic statements over `C` via cited theorems.
- **Caps** (`results.json.parameters.caps`): tensor powers `n <= 2` for dense
  box contractions; box dim `<= 16`; crossing bijection `n <= 3`; crossing
  arithmetic table `n <= 8`; pair-class constructions `m <= 4`; CALG-1 ILP
  witness `r <= 64`; target/combined tables `n <= 8`. No unbounded search and
  no heavy black-box optimization.

---

## 2. Crossing-cut Sylvester theorem (new)

**Theorem CN6-1.** Let `m >= 1`, `N = 2^m`, and let
`omega: G x G -> K \ {0}` have all entries nonzero. Then every restriction
`<r>_4 <= T_omega` satisfies `2 r^2 - r <= N^2`; equivalently

```
Q(T_omega) <= r_max(N) := max{r in Z_{>=0} : 2r^2 - r <= N^2}
            = floor((1 + sqrt(1 + 8 N^2)) / 4).
```

In particular, for `T_trivial^{tensor n}` and `T_pauli^{tensor n}`
(`N = 4^n`, `N^2 = 16^n`), `Q(T_kind^{tensor n}) <= r_max(n)` with
`r_max(1..8) = 3, 11, 45, 181, 724, 2896, 11585, 46341`.

*Proof.* Let `A_i: K^N -> K^r` satisfy `<r>_4 = (A_0 x A_1 x A_2 x A_3) T_omega`.
**Singleton ranks.** For each party `i`, the singleton flattening of
`T_omega` has `N` rows with pairwise disjoint nonempty column supports (the
support is a graph over `G` in each coordinate), hence rank `N`; the singleton
flattening of `<r>_4` has rank `r`. Therefore `r = rank(A_i . ) <= rank(A_i)
<= r`, so `rank(A_i) = r`. **Crossing flattening.** Flatten across the
bipartition `{02}|{13}`. The flattening of `<r>_4` is the `r^2 x r^2` diagonal
matrix `sum_{j=1}^r E_{(j,j),(j,j)}` of rank `r`. The flattening of
`T_omega` is the `N^2 x N^2` matrix `M` with
`M[(a,c),(b,d)] = omega(a,b)` if `c = d = a+b` (else `0`). Since
`(a,c) = (a, a+b)` determines `(b,d) = (a+c, a+c)` uniquely, and vice versa,
`M` is a weighted permutation matrix with all weights `omega(a,b) != 0`,
hence invertible of rank `N^2`. **Local maps.** On the `{02}` row space
`A_0 x A_2` has rank `rank(A_0) rank(A_2) = r^2`; on the `{13}` column space
`A_1 x A_3` has rank `r^2`. Thus

```
U_r = (A_0 x A_2) M (A_1 x A_3)^T ,   rank(U_r) = r .
```

Sylvester (twice) gives
`rank(U_r) >= rank(A_0 x A_2) + rank(M) + rank(A_1 x A_3) - 2 N^2 =
r^2 + N^2 + r^2 - 2 N^2 = 2r^2 - N^2`. Therefore `r >= 2r^2 - N^2`, i.e.
`2r^2 - r <= N^2`. QED.

**Exact finite certificates** (`core.py`): dense `Q`-rank flattening profile at
`n=1` gives `[4,4,4,4,4,16,16]` for masks `(0),(1),(2),(3),(01),(02),(03)`
for both twists; the structural `{02}|{13}` weighted-permutation bijection is
certified exactly for `n = 1,2,3` and both twists; the singleton
"full and disjoint rows" certificate is checked for `n = 1,2`; the boundary
integers `2 r_max^2 - r_max <= 16^n < 2(r_max+1)^2 - (r_max+1)` are verified
for `n = 1..8`. The Sylvester arithmetic table evaluates
`lb(r) = 2r^2 - N^2` against `r`: at `n=2`, `lb(11) = -14 <= 11` (feasible)
and `lb(12) = 32 > 12` (infeasible); at `n=3`, `lb(45) = -46 <= 45` and
`lb(46) = 140 > 46`.

**Scope.** The bound uses only one flattening rank and singleton conciseness;
it is exact and holds for all nonzero `omega` over any field, but it is not
tight (`r_max(1) = 3` versus the exact `Q = 2`). It does not improve the
asymptotic endpoint: `r_max(n)^{1/n} -> 4`. The two crossing cuts `{02}|{13}`
and `{03}|{12}` have identical rank `N^2` and give the same bound; the cut
`{01}|{23}` (rank `N`) only gives `r <= N`.

---

## 3. New obstructions at `n = 2` and `n = 3` for `T_trivial`

From `r_max(2) = 11` and `r_max(3) = 45` (Theorem CN6-1):

```
2*11^2 - 11 = 231 <= 256 < 276 = 2*12^2 - 12   => Q(T_trivial^{tensor 2}) <= 11 < 13 = target_2
2*45^2 - 45 = 4005 <= 4096 < 4186 = 2*46^2 - 46 => Q(T_trivial^{tensor 3}) <= 45 < 46 = target_3
```

Thus target 13 (`n=2`) and target 46 (`n=3`) are impossible for `T_trivial`.
This is new relative to committed `round18_coherent_algebra`, which had only
`T_trivial` target `4` at `n=1` obstructed and `n=2..5` open. The committed
value `Q(T_trivial) = 2` (`R17K4-08`, text) and `Q(T_pauli) = 2` (q2 lanes)
are preserved; `T_pauli` targets `13, 46, 163, 582` were already obstructed
by `Q(M_{2^n})` (`9, 35, 135, 527`).

Updated unconditional verdict table (`results.json` check
`combined_bound_tables`):

| n | target | trivial lower | trivial upper | trivial status | pauli lower | pauli upper | pauli status |
|---|---|---|---|---|---|---|---|
| 1 | 4 | 2 | 3 (exact `Q=2`) | obstructed | 2 | 2 | obstructed |
| 2 | 13 | 6 | **11** | **obstructed** | 6 | 9 | obstructed |
| 3 | 46 | 12 | **45** | **obstructed** | 12 | 35 | obstructed |
| 4 | 163 | 36 | 181 | open | 36 | 135 | obstructed |
| 5 | 582 | 72 | 724 | open | 72 | 527 | obstructed |
| 6 | 2076 | 216 | 2896 | open | 216 | 2079 | open |
| 7 | 7415 | 432 | 11585 | open | 432 | 8255 | open |
| 8 | 26483 | 1296 | 46341 | open | 1296 | 32895 | open |

Lower bounds are re-certified in-lane from the `n=1` `<2>_4` and `n=2`
`<6>_4` boxes and tensor products (Section 6). The committed sibling lower
bound `<16>_4 <= T_trivial^{tensor 3}` (text) would raise the trivial `n=3`
interval to `[16, 45]`.

---

## 4. Class-structured `(N/2)` theorem (selector / converse family)

**Theorem CN6-2.** Suppose `<r>_4 <= T_omega` is obtained through the
converse reduction with disjoint nonempty classes `C_1,...,C_r` of the output
label set `G` (`|G| = N`), scalars `lambda_c != 0`, and full-row-rank
`P, Q: K^N -> K^r` satisfying `P M_j Q^T = E_jj` for all `j`, where
`M_j = sum_{c in C_j} lambda_c S_c` and `(S_c)[a,b] = omega(a,b) 1_{a+b=c}`.
Then

```
r <= (N+1)/2,   and therefore   r <= N/2   for even N.
```

*Proof.* If some class `C_j` is a singleton `{c_j}`, then
`M_j = lambda_{c_j} S_{c_j}`; since every `omega(a,b) != 0`, `S_{c_j}` is a
weighted permutation matrix (bijection `a <-> a+c_j`), so `rank(M_j) = N`.
Sylvester gives `1 = rank(P M_j Q^T) >= rank(P) + rank(M_j) + rank(Q) - 2N =
r + N + r - 2N`, i.e. `2r <= N + 1`, so `r <= (N+1)/2 <= N/2`. Otherwise all
`|C_j| >= 2`; disjointness yields `2r <= sum_j |C_j| <= |G| = N`, so
`r <= N/2`. QED.

**Consequences.**

- This proves the proposed `Q(T_omega) <= N/2` bound for the entire
  class-structured (selector/converse) family, including all coordinate boxes
  and the committed `N=8` `<4>_4` certificate.
- It is **tight**: `N=8` pair-class certificate `r=4=N/2` (Section 5);
  `N=4` box `r=2=N/2`.
- It does **not** settle the general conjecture because not every restriction
  is class-structured: the forward passage is false (Section 7 counterexample)
  and the general character-diagonal ansatz with arbitrary `A_2, A_3` is not
  proved to be class-structured either (only bounded `r <= (N+1)/2`, which is
  again `N/2` for even `N`).

**Exact certificates.** `results.json` check `class_structured_n_half_theorem`
verifies: the arithmetic `claimed_max_r = N/2` for `N = 4^n` (`n=1..8`);
the `N=8` pair-class restriction contracts to `<4>_4` with all classes of
size `2` and `r = N/2` (tight); the `N=4` and `N=16` boxes are members with
`r = 2 <= 2` and `r = 6 <= 8`.

---

## 5. Pair-class character `no-go` and the `N=8` non-scaling

**Setup.** `A_0 = A_1 = P` where `P` has rows the `r` distinct characters
`chi_{p_1},...,chi_{p_r}` of `G = F_2^m`; classes are disjoint pairs
`C_j = {u_j, v_j}` with `delta_j = u_j + v_j != 0`; `A_2` row `j` has weight
`lambda_c` on `C_j`; `A_3` row `j` is the indicator of `C_j`.

**Theorem CN6-3.** The restriction identity forces
`N sum_{c in C_j} lambda_c chi_{p_i}(c) = delta_{ij}` for all `i,j`. If
`M_{ij} = p_i . delta_j` in `F_2`, then

```
M = I_r + 1 t^T   (t_j = p_i . delta_j for any i != j),
rank_{F_2}(M) <= m,
r <= m + 1,
2r <= N = 2^m  =>  r <= 2^{m-1},
```

hence `r <= min(m+1, 2^{m-1})`.

*Proof.* For `i != j`, `lambda_{u_j} chi_{p_i}(u_j) + lambda_{v_j}
chi_{p_i}(v_j) = 0` gives `chi_{p_i}(delta_j) = -lambda_{u_j}/lambda_{v_j} =
: s_j`, independent of `i != j`; thus all `p_i` (`i != j`) have the same
`F_2` inner product `t_j` with `delta_j`. For `i = j` a nonvanishing solution
requires `chi_{p_j}(delta_j) != s_j`, i.e. `p_j . delta_j != t_j`. So column
`j` of `M` equals `t_j * 1 + e_j`, i.e. `M = I_r + 1 t^T`. Since
`M = P D` (`P` is `r x m` rows `p_i`, `D` is `m x r` columns `delta_j`),
`rank_{F_2}(M) <= m`. Now `rank(I_r + 1 t^T) = r` if `t . 1 = 0` and `r - 1`
if `t . 1 = 1`; either way `r - 1 <= m`, so `r <= m + 1`. Disjointness of
`r` pairs gives `2r <= N = 2^m`, so `r <= 2^{m-1}`. QED.

**Exact certificates** (`results.json` check `pair_class_character_bound`):

- `N = 8` (`m = 3`), `r = 4`: characters `p = (3,5,6,7)`, pairs
  `{0,4},{1,3},{6,7},{2,5}`, `M` mod 2 = `[[0,1,1,0],[1,0,1,0],
  [1,1,0,0],[1,1,1,1]]` of rank `3 = m`, contraction equals `<4>_4`. This is
  the extremal case `m+1 = 2^{m-1} = 4` (reproduces committed `R18CCOH`
  `<4>_4 <= T(G_3)`).
- `N = 16` (`m = 4`), `r = 5`: characters `p = (0,1,2,4,8)`, deltas
  `(15,1,2,4,8)`, pairs `{0,15},{2,3},{4,6},{8,12},{1,9}`, `M` of rank
  `4 = m`, contraction equals `<5>_4 <= T_trivial^{tensor 2}` exactly.
- Table `r_max_pair_class(m) = min(m+1, 2^{m-1})` for `m=1..8`:
  `1, 2, 4, 5, 6, 7, 8, 9`.

**Consequence.** At `N=16` (`T_trivial^{tensor 2}`) the pair-class character
family reaches at most `r = 5`, strictly below the box lower bound `6`. The
`N=8` certificate is a small-`m` extremal artefact (`m+1 = 2^{m-1}` only at
`m=3`) and cannot be squared to improve `n=2`.

---

## 6. Lower bounds, tensor products and the upper/lower tables

**Re-certified boxes** (`results.json` check `combined_bound_tables`):

- `n=1`: `A={0,1}, B={0,2}, C=D={0,3}` selects `(0,0,0,0)` and `(1,2,3,3)`,
  both coefficient `+1` for both twists, and contracts to `<2>_4`.
- `n=2`: `A=[0,1,2,4,8,15]`, `B=[0,6,9,14,13,12]`, `C=D=[0,3,5,7,10,11]`
  selects six terms forming a party-wise matching and contracts to `<6>_4`
  after absorbing coefficients into the last leg. For `T_trivial` all
  coefficients are `+1`; for `T_pauli` the inside terms are
  `(0,0,0,0,+1), (1,6,7,7,+1), (2,9,11,11,-1), (4,14,10,10,+1),
  (8,13,5,5,-1), (15,12,3,3,-1)`.

**Tensor-product lemma.** `<a>_4 (x) <b>_4 = <ab>_4` and restriction is
compatible with tensor product, so `Q(T^{tensor (n+m)}) >= Q(T^{tensor n})
Q(T^{tensor m})`. From the certified `R(1)=2` and `R(2)=6`:
`R(1..8) = 2, 6, 12, 36, 72, 216, 432, 1296` (maximizing `2^a 6^b` over
`a + 2b = n`). The committed sibling lower bound `<16>_4 <=
T_trivial^{tensor 3}` (text) would give trivial `n=3` lower `16`.

**Upper bounds.** For `T_trivial^{tensor n}`: `min(4^n - 1, r_max(n))`.
For `T_pauli^{tensor n}`: `min(4^n - 1, r_max(n), 2^{n-1}(2^n+1)-1)`, where
the last term is the committed CALG-1 quadratic bound on `Q(M_{2^n})`
(`2^{n-1}(2^n+1) - 1` for even `2^n`). The binding term at large `n`:
trivial is `r_max(n) ~ 0.707 N`; Pauli is the quadratic `~ N/2 + 2^{n-1}`.
The full table is Section 3.

---

## 7. Reproduced counterexample and character-diagonal ansatz

**Forward-lemma counterexample** (`core.forward_lemma_counterexample`,
exact over `Q`): `T_1 = E_11, T_2 = E_22, T_3 = E_11` and
`u_1 = E_11 + E_12, u_2 = E_22, u_3 = -E_12` satisfy
`sum_c T_c (x) u_c = E_11 (x) E_11 + E_22 (x) E_22`, while
`dim span{u_c} = 3 > 2 = dim D_2` and `u_1` is non-diagonal. This refutes the
construction-lane forward lemma `span{u_c} = D_r` (reproducing committed
`round18_coherent_audit` `R18COHAUD-07`). It is why Theorem CN6-2 does not
imply the general `Q <= N/2` conjecture.

**Character-diagonal ansatz.** If `A_0 = A_1 = P` has `r` distinct character
rows, then `x_c = N diag_j(chi_{p_j}(c))` and the restriction identity gives
`N R D^{(j)} S^T = E_jj` with `rank(R) = rank(S) = r` and `D^{(j)}`
invertible diagonal. Sylvester gives `1 >= 2r - N`, i.e. `r <= (N+1)/2`.
Exact tables: `N=4` excludes `r=3,4` (`max 2`); `N=8` excludes `r=5..8`
(`max 4`); `N=16` excludes `r=9..16` (`max 8`). This is `N/2` for even `N`.

---

## 8. `T_pauli^{tensor n}` for `n >= 6` and the CALG-1 method limit

At `n = 6` (`N = 4096`, `m = 2^n = 64`):

- lower bound `216` (`= 6^3` from three certified `n=2` `<6>_4` boxes);
- Pauli quadratic upper `Q(T_pauli^{tensor 6}) <= Q(M_64) <=
  2^5 (2^6+1) - 1 = 2079`;
- crossing upper `r_max(6) = 2896`; `D-1 = 4095`; best upper `2079`;
- target `2076`; window `[216, 2079]`; target lies inside the window, so
  target `2076` is **open**.

**CALG-1 method cannot close `n=6`.** The CALG-1 proof derives the necessary
conditions: integers `t_i, u_i in [1, r]` with `t_i + u_i <= r + 1`,
`sum_i 1/t_i <= r`, `sum_i 1/u_i <= r`. For `r = 64` the explicit multiset
`{(33,32) x 1039, (32,33) x 1039, (32,32) x 1}` has size `2079`, satisfies
`t_i + u_i <= 65`, and has exact `Fraction` sums `sum 1/t_i = sum 1/u_i =
63.9848... <= 64`. This equals the analytic bound `r(r+1)/2 - 1 = 2079`.
Hence these necessary conditions alone cannot exclude `Q(M_64) = 2079`, and
the quadratic method cannot obstruct target `2076`. Analogous witnesses exist
at `r = 2, 4, 8, 16` (all attaining `r(r+1)/2 - 1`). Any refinement must use
genuinely new rank/structural information about `M_{64}` or about the
contraction `T_pauli^{tensor 6} -> M_{64}`.

Higher `n`: best upper bounds `8255` (`n=7`) and `32895` (`n=8`) exceed
targets `7415` and `26483`. For `n >= 7` the quadratic upper bound exceeds
targets; the crossing bound is also weaker than the quadratic for Pauli.

---

## 9. Proposed `Q <= N/2` — conditionality and scope

- **Conditional finite payoff.** If `Q(T_omega^{tensor n}) <= N/2 = 2^{2n-1}`
  for all `n`, targets are obstructed exactly for `n = 1..6` and not for
  `n >= 7`: exact comparisons `2<4, 8<13, 32<46, 128<163, 512<582, 2048<2076,
  8192>7415, 32768>26483` (`results.json` check
  `proposed_n_half_conditionality`).
- **No asymptotic gain.** `(N/2)^{1/n} = 4 * 2^{-1/(2n)} -> 4`, so
  `Q <= N/2` gives `Q~ <= 4` and does not prove `Q~ = c`.
- **Gap to the unconditional bound.** `r_max(n) ~ N/sqrt(2) = 0.707 N > 0.5 N`
  for every `n`; so Theorem CN6-1 does not prove the conjecture.
- **What is proved.** `Q <= N/2` holds for (i) the class-structured /
  selector family (Theorem CN6-2) and (ii) the character-diagonal ansatz
  (Section 7). The general conjecture is open.
- **Scope caveat.** Committed `round18_coherent_construction` states the
  conjecture for "even `N` and nonzero `omega`". For arbitrary non-cocycle
  `omega` the conjecture is not addressed here; Theorem CN6-1 (crossing bound)
  holds for all nonzero `omega`, while the class-structured theorem also holds
  for all nonzero `omega`.

---

## 10. Honest negatives, open ledger, residual risks

**Negatives / scoped no-go.**
1. The crossing bound is not tight (`r_max(1)=3` vs exact `Q=2`) and does not
   improve the asymptotic endpoint `4`.
2. Only the class-structured / selector family (and the character-diagonal
   ansatz) is proved to obey `N/2`; the general conjecture is open and the
   forward reduction is refuted.
3. The pair-class character family cannot exceed `min(m+1, 2^{m-1})`; at
   `N=16` this is `5 < 6`, so the `N=8` certificate does not scale.
4. The CALG-1 necessary conditions provably admit `2079` at `r=64`, so this
   route cannot obstruct target `2076`.
5. `T_trivial` targets `n=4..8` (`163,582,2076,7415,26483`) remain open (upper
   `181,724,2896,11585,46341` all exceed the targets).
6. `T_pauli` targets `n>=6` remain open (`n=6` window `[216,2079]` vs `2076`).

**Open ledger** (`results.json.summary.no_go_and_open_ledger.open_ledger`):
exact `Q(T_trivial^{tensor n})` for `n>=4`; exact `Q(T_pauli^{tensor n})` for
`n>=6`; general `Q <= N/2`; exact `Q(M_m)` for `m=5,8,...,64` and any bound
below `2079` at `m=64`; exact coherent `Q~` in `[c,4]` and equality/separation;
whether any `<9>_4 <= T_trivial^{tensor 2}` exists (would refute `N/2` at
`n=2` while consistent with the crossing bound `11`); coherent lower bounds
above `6` at `n=2`.

**Residual risks.**
- The crossing-cut Sylvester bound uses one flattening rank; it is exact but
  not tight.
- The class-structured theorem covers only the selector family.
- The quadratic bound CALG-1 is taken from committed `round18_coherent_algebra`
  text (traced there to the unrefereed `hexagon:2612.04515v1`); the ILP-witness
  argument only uses the explicitly stated necessary conditions.
- Committed `Q(T_trivial)=Q(T_pauli)=2`, the Kleinberg/KSS constant `c`, and
  the committed `n=3` lower bound `16` are cited as committed text and not
  re-proved here.
- All finite certificates are bounded (`n<=2` box contractions, `n<=3`
  crossing bijections, `m<=4` pair-class constructions, `r<=64` ILP witness);
  no unbounded search is used or claimed.
- The proposed `Q <= N/2` conjecture's exact generality ("even `N`, nonzero
  `omega`") is not settled for non-cocycle `omega`.

---

## 11. Sources: exact versions, URLs, theorem numbers, response ids

1. **Matthias Christandl, Peter Vrana, Jeroen Zuiddam**, *Universal points in
   the asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   *J. Amer. Math. Soc.* 36(1) (2023) 31-79, DOI `10.1090/jams/996`,
   <https://arxiv.org/abs/1709.07851>. Fetched abstract `my0y6az90gnj2j`,
   ar5iv HTML `my0y6t6i285zw7`. Used: Section 1.1 restriction/subrank/`Q~`
   definitions; Proposition 1.6 (`Q~=min_phi`); Definitions 2.2-2.3
   (Strassen upper support functionals `zeta^theta`, `theta in P([k])`);
   Theorem 2.4 (monotone, normalized, submultiplicative, dimension bound);
   Definition 3.15 and Theorem 3.30/Corollary 3.31 (`theta in P_s(B)`
   particle weights give universal spectral points `F^theta=F_theta`);
   Definition 4.1 (tight tensors). Note: `zeta^theta` is indexed by
   `theta in P([k])`; the extension to bipartitions concerns the quantum
   functionals `F^theta/F_theta`.
2. **Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam**, *Geometric rank of
   tensors and subrank of matrix multiplication*, arXiv:2002.09472v3
   (26 Apr 2023), *Discrete Analysis* 2023:1, DOI `10.19086/da.73322`,
   <https://arxiv.org/abs/2002.09472>. Fetched HTML `my0y6oayph4ybg`. Used:
   Theorem 1 (`Q <= GR <= SR`); Theorem 6.1
   (`Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` if `e+h>=l` else
   `eh`; `Q_bar(<m,m,m>) = GR = ceil(3m^2/4)`); Theorem 2 (border subrank).
   CCC 2020 version: LIPIcs vol. 169, Article 35, DOI
   `10.4230/LIPIcs.CCC.2020.35` (Theorem 17 same formula).
3. **Robert Kleinberg**, *A nearly tight upper bound on tri-colored sum-free
   sets in characteristic 2*, arXiv:1605.08416v1 (26 May 2016), DOI
   `10.48550/arXiv.1605.08416`, <https://arxiv.org/abs/1605.08416>; via
   `web_search` `my0y6azmqtr1vo` and committed Round-17 text. Used for the
   asymptotic constant `c` only.
4. **Robert Kleinberg, Will Sawin, David E. Speyer**, *The Growth Rate of
   Tri-Colored Sum-Free Sets*, arXiv:1607.00047v3, *Discrete Analysis* 2018:12,
   DOI `10.19086/da.3734`, <https://arxiv.org/abs/1607.00047>; via
   `web_search` `my0y6azmqtr1vo` and committed Round-17 text. Used:
   `theta = min_{rho>0}(1+rho+...+rho^{q-1}) rho^{-(q-1)/3}`; for `q=2`,
   `theta = 3/2^{2/3}`, `c = theta^2 = 9/2^{4/3} = (729/16)^{1/3}`.
5. **Committed `round18_coherent_algebra` text** (`Theorem CALG-1`, read as
   committed text only, never imported): quadratic exact-subrank bound
   `Q(b,a,c) <= (a+1)bc/(b+c)`, square `Q_r <= r(r+1)/2` and `<= r(r+1)/2 - 1`
   for even `r`, plus its integer refinement; traced there to the unrefereed
   2026 preprint `hexagon:2612.04515v1` (AI-generated, no human verification).
   Used for the `T_pauli` upper bound and the `r=64` ILP-witness discussion.
6. **Committed sibling lanes read as committed text only (never imported or
   edited):** `round18_coherent_algebra` (targets, quadratic bound, class-K
   blindness, `[6,9]`/`[6,15]` intervals, `n=6` Pauli window `[2076,2079]`);
   `round18_coherent_obstruction` (contraction to `M_{2^n}`, KMZ bound,
   target equivalence, geometric rank); `round18_coherent_construction`
   (converse reduction, `<2>_4`/`<6>_4` boxes, `N=8` `<4>_4` certificate,
   non-tightness, open `Q<=N/2` theorem); `round18_coherent_audit`
   (refutation of the forward lemma, counterexample); `round18_coherent_trivial_n2`
   (contraction/Fourier/Sylvester structure, character-diagonal ansatz,
   `Q(T_trivial)=2` import); `round17_k4_subrank` (`Q(T_trivial)=2`),
   `round17_tcsf`/`round17_coherent` (constant `c`, boxes).

**Bounded novelty.** The definitions, contraction, KMZ/geometric rank, CVZ
support/quantum functionals, tri-colored constant, quadratic bound statement
and the class-structured converse reduction are prior literature or committed
lane results. This lane contributes: (i) the unconditional crossing-cut
Sylvester theorem `Q(T_omega^{tensor n}) <= r_max(n)` with `2r^2 - r <= 16^n`
and its new obstructions of `T_trivial` targets `13` (`n=2`) and `46` (`n=3`);
(ii) the class-structured / selector `N/2` theorem and its tightness at `N=8`;
(iii) the pair-class character bound `min(m+1, 2^{m-1})` with exact
constructions at `N=8` (`r=4`) and `N=16` (`r=5`) and the non-scaling
consequence; (iv) the conditional finite payoff of `Q<=N/2` and the exact
CALG-1 ILP witness showing the quadratic method cannot close `n=6`. No broad
priority claim is made.
