# Round-18 lane `round18_coherent_n2_exact` — exactness and sharper bounds for the tensor squares of the twisted trivial/Pauli tensors

Owner: `round18-coherent-n2-exact` · round 18 · claim prefix `R18CN2E-` ·
directory `experiments/round18_coherent_n2_exact/` · test file
`tests/test_round18_coherent_n2_exact.py` · base commit `30b6ffb`.

Commands:

```bash
python3 -m experiments.round18_coherent_n2_exact.run_all
python3 -m pytest -q tests/test_round18_coherent_n2_exact.py
```

All central arithmetic is exact over `Q` (Python `int` and
`fractions.Fraction`, integer Hadamard and real Pauli matrices). There is no
floating point, no randomness, no wall clock and no sibling-lane import in the
lane code or results. Committed sibling lanes are read only as committed
text/JSON/TSV and are never imported or edited. Bounded exact computations
have declared caps (`results.json parameters.caps`: tensor powers certified
`n <= 2`; target table `n <= 8`; matrix/slice/Hadamard dimension `<= 16`;
Pauli algebra `n <= 2`; `N = 8` illustration; quadratic integer refinement
`r <= 64`; diagonal-slice bound table `N <= 256`) and certify finite facts
only. No brute-force box enumeration, no backtracking search, no black-box
optimization and no unbounded scan are used. No finite check is promoted to an
asymptotic theorem.

**Startup web-search / fetch verification (executed before lane edits).**
`web_search` response ids `my0yaflo0l3e94`, `my0yamh8bbfrgh`,
`my0ydzxn05ykjo`, `my0yp7qnrw4408`; `fetch_content` response ids
`my0yaly0pk5kz6` (arXiv:2604.19872 HTML) and `my0ypcgf9031bf`
(arXiv:2006.11206v3 HTML). Exact URLs, versions, theorem numbers and quote
SHA-256 hashes are in `results.json sources`/`quotes_sha256` and Section 9.

Status labels: **proved** (exact symbolic argument here plus exact finite
certificates), **independently reproduced** (named external result or
committed sibling certificate rebuilt here with exact arithmetic and exact
source version), **scoped_structured_no_go** (proved only for a declared
restricted family of local maps), and **conjectural/open** (explicit open
ledger). No priority or novelty claim beyond cited literature and committed
sibling lanes is made.

---

## 0. Short verdict

The task asks for exactness/sharper bounds on
`Q(T_trivial^{tensor 2}) in [6,16]` (target 13 open) and
`Q(T_pauli^{tensor 2}) in [6,12]` (target 13 impossible), plus `target_n` for
`n = 3..5`.

1. **Brackets are sharper than the stated ones.**
   - `Q(T_trivial^{tensor 2}) in [6,15]`: upper `15 = 4^2 - 1` from the
     in-lane trivial `D - 1` theorem (Theorem 4); lower `6` from re-certified
     exact boxes. Target 13 is open (`13 <= 15`).
   - `Q(T_pauli^{tensor 2}) in [6,9]`: lower `6` from the exact boxes; upper
     `9` from the duplicate-output contraction to `M_4` and the committed
     exact value `Q(M_4) = 9` (quadratic bound + explicit `<9>_3` witness).
     The conservative KMZ geometric-rank route gives `Q(T_pauli^{tensor 2})
     <= 12`. Target 13 is impossible (`9 < 13`, and unconditionally `12 <
     13`).
   - The stated `[6,16]` / `[6,12]` brackets are therefore superseded by
     `[6,15]` / `[6,9]` (with `[6,12]` retained as the unconditional KMZ-only
     bracket).
2. **New scoped structured no-go (diagonal output slices), Theorem 5.**
   If a restriction `<r>_4 <= T_omega^{tensor n}` on `G = F_2^{2n}` (`N=4^n`)
   has every output slice `w_c = A_2 E_cc A_3^T` **diagonal**, then
   `r <= N/2`. At `N = 16` this excludes `r = 9,...,16` and obstructs target
   13 (and every target `target_n` for `n = 1..6` using `N/2 =
   2,8,32,128,512,2048 < 4,13,46,163,582,2076`); it is sharp at `N = 8` where
   the exact rational character certificate attains `r = 4 = N/2`. The
   injective-slice case `K = 0` (`dim span{x_c} = N`) implies the
   diagonal-slice condition and is therefore covered. It does **not** bound
   general restrictions.
3. **New general structural lemmas** (Theorem 2-4, valid for all
   restrictions): coefficient identity, operator factorization, Fourier/Pauli
   slice normal forms, trivial diagonal preimage rank bound
   `rank(Lambda_j) <= 2N - 2r + 1` (Pauli `m rank(Z_j) <= 2N - 2r + 1`,
   reproducing committed `R18CTN2-05`), kernel support-locality, and the
   diagonal-Hadamard-product support lower bound from Donoho-Stark.
4. **Trivial `D - 1` upper bound for all powers** (Theorem 4):
   `Q(T_trivial^{tensor n}) <= 4^n - 1` for every `n >= 1`.
5. **Small-`n` targets.** Trivial: `n = 1` obstructed (`D - 1 = 3 < 4`, and
   committed exact `Q = 2`), `n = 2..8` open with upper `D - 1 =
   15,63,255,1023,4095,16383,65535 >=` targets `13,46,163,582,2076,7415,
   26483`; lower bounds `n = 1..5` are `2,6,16,36,96`. Pauli: `n = 1`
   obstructed (`2 < 4`), `n = 2` obstructed (`9 < 13`, KMZ `12 < 13`),
   `n = 3..5` obstructed under the cited committed quadratic bound
   (`35,135,527 < 46,163,582`) while KMZ-only bounds `48,192,768` leave them
   open, `n = 6` open with quadratic margin `2079` vs `2076` (gap 3), and
   `n >= 7` quadratic upper exceeds the target.
6. **Honest negatives.** No explicit coherent restriction with `r >= 7` into
   either square is constructed; lower bound stays `6`. No unconditional
   upper bound below `9` (Pauli) or `15` (trivial) at `n = 2` is proved
   outside the diagonal-slice family. Exact `Q(T_trivial^{tensor 2})` and
   `Q(T_pauli^{tensor 2})` inside the intervals, all targets beyond those
   listed, and exact `Q~` in `[9/2^{4/3},4]` remain open.

---

## 1. Definitions, fields, hypotheses, caps

- `G = F_2^{2n}` with bitwise XOR, `N = |G| = 4^n`; labels `A` have base-4
  digits `(A//4, A%4)` for the two tensor copies.
- `T_trivial = sum_{a,b in F_2^2} |a,b,a^b,a^b>`;
  `T_pauli = sum_{a,b} (-1)^{a_1 b_2} |a,b,a^b,a^b>` with
  `a_1 = (a>>1)&1`, `b_2 = b&1`; `T_omega^{tensor n}` has support
  `{(A,B,A^B,A^B)}` of size `16^n` and coefficient
  `omega_n(A,B) = prod_j (-1)^{a^{(j)}_1 b^{(j)}_2} in {+1,-1}` (no
  cancellations).
- Restriction `S <= T` iff `S = (A_0 (x) A_1 (x) A_2 (x) A_3) T` with
  `Q`-linear maps for finite certificates (`C` for the general definition);
  `<r>_4 = sum_{j=1}^r e_j^{(x)4}`; `Q(T) = max{r : <r>_4 <= T}`;
  `Q~(T) = lim_n Q(T^{tensor n})^{1/n}` (CVZ arXiv:1709.07851v3 Section 1.1).
- `c = 9/2^{4/3} = (729/16)^{1/3}`; `target_n = min{r in Z_{>0} : 16^n r^3 >
  729^n}`; `r > c^n` iff `16^n r^3 > 729^n`; `target_1..target_8 =
  4,13,46,163,582,2076,7415,26483`.
- Slices `S_c` (rows party 0, columns party 1) by `(S_c)_{a,b} =
  omega(a,b) delta_{a^b,c}`; `x_c = A_0 S_c A_1^T`, `u_c = A_2 e_c`,
  `v_c = A_3 e_c`, `w_c = u_c v_c^T`. The diagonal-output-slice family is
  `w_c` diagonal for every `c`.
- `M_m = <m,m,m>` matrix multiplication tensor in matrix units; local
  dimension `m^2`. KMZ Theorem 17: `Q_bar(<e,h,l>) = GR(<e,h,l>) = eh -
  floor((e+h-l)^2/4)` if `e+h >= l`, else `eh`; at `e=h=l=m` this is
  `ceil(3m^2/4)`.
- Fields: all finite certificates over `Q`; general/symbolic statements over
  `C`. Caps in `results.json parameters.caps`. No floats, no RNG, no clock,
  no sibling imports, no brute force/backtracking/black-box optimization.

---

## 2. Theorem 1 — coefficient identity and operator factorization

**Theorem 1.** Let `T = T_omega^{tensor n}` on `G = F_2^{2n}` of size `N` and
suppose `<r>_4 = (A_0 (x) A_1 (x) A_2 (x) A_3) T` with local linear maps of
rank `r`. With `x_c = A_0 S_c A_1^T` and `w_c = (A_2 e_c)(A_3 e_c)^T`:

(i) `sum_c x_c (x) w_c = sum_{j=1}^r E_jj (x) E_jj`; equivalently for all
`i,j in [r]`,

```
sum_c (w_c)_{ij} x_c = delta_{ij} E_ii.                              (*)
```

(ii) Define `X: Mat_r -> C^N`, `X(M) = (<M, x_c>)_c` (Frobenius pairing),
`W: C^N -> Mat_r`, `W(a) = A_2 diag(a) A_3^T = sum_c a_c w_c`, and the
diagonal projection `D_proj(M) = diag(M)`. Then

```
D_proj = W X.                                                         (**)
```

(iii) `rank(A_i) = r` for all `i = 0,1,2,3`, `rank(w_c) <= 1`, and
`D_r := span{E_jj} subseteq span{x_c}`.

*Proof.* Write `T = sum_c S_c (x) E_cc` (valid because the third and fourth
parties both carry `c = a+b`). Applying the four local maps gives
`sum_c x_c (x) w_c`, while `<r>_4 = sum_j E_jj (x) E_jj`; this is (i).
For (ii): pairing the first factor of (i) with `M` gives
`sum_c <M, x_c> w_c = sum_j <M, E_jj> E_jj = sum_j M_{jj} E_jj = diag(M)`,
i.e. `W(X(M)) = D_proj(M)`. For (iii): the singleton flattening rank of
`<r>_4` is `r` and cannot exceed `rank(A_0) <= r` (similarly other parties),
so `rank(A_i) = r`; each `w_c` is rank at most one; `D_r subseteq span{x_c}`
follows by taking the coefficient of `E_jj` in the second factor (or from
`WX = D_proj`). QED.

**Exact certificates.** `core.slice_identity_report` checks `(*)` entrywise
for all four exact box certificates (`r = 2` at `n = 1` and `r = 6` at
`n = 2`, both twists and both `n = 2` boxes) and for the `N = 8` character
certificate (`r = 4`), together with `rank(A_i) = r` and `rank(w_c) <= 1`.
All arithmetic is exact `Q`; no tolerance is used.

---

## 3. Theorem 2 — slice normal forms (Fourier and Pauli)

**Theorem 2.** (a) *Trivial.* Let `H_{p,a} = (-1)^{popcount(p & a)}` on
`G = F_2^{2n}` (`H^2 = N I`). Then `H S_c H = N Delta_c` with
`Delta_c = diag_p chi_p(c)`, and for every `c`

```
x_c = A_0 S_c A_1^T = (1/N) B_0 Delta_c B_1^T,   B_0 = A_0 H, B_1 = A_1 H.
```

(b) *Pauli.* With the exact integer `4 x 4` matrices `Q0, Q1s` of
`core.Q0_NORMAL, core.Q1S_NORMAL` (ranks 4) and the real matrices
`P'_c` (`c = 0..3`) equal to `I, Z, X, XZ`, one has at `n = 1`
`Q0^T S_c Q1s = 2 (P'_c (x) I_2)`, and at `n = 2`
`S_{(c1,c2)} = S_{c1} (x) S_{c2}`. Under the left-right equivalence the
`n = 2` slice space is `{(Z (x) I_4) : Z in M_4}` with basis
`B_c = P'_{c1} (x) P'_{c2}` (a basis of `M_4`, every `B_c` of rank 4).

*Proof.* `(H S_c H)_{p,q} = sum_{a^b=c} chi_p(a) chi_q(b) = sum_a
chi_{p+q}(a) chi_q(c) = N delta_{p,q} chi_p(c)`. For Pauli, the one-qubit
matrices `I,X,Z,XZ` satisfy `P_a P_b = (-1)^{a_1 b_2} P_{a^b}` (exact check);
the `n = 1` normal form is checked by exact integer multiplication, and
`n = 2` follows from the tensor-product identity for the cocycle. QED.

**Exact certificates.** `fourier_diagonal_certificate(4/16)` (entrywise),
`fourier_slice_formula_check` on both `n = 2` boxes,
`pauli_n1_algebra_certificate` (all 16 products, basis rank 4, trace Gram
diagonal), `pauli_normal_form_n1_certificate` (blocks `I,Z,X,XZ`, block ranks
2, block basis rank 4), `pauli_n2_certificate` (16 tensor-product slice
identities, block basis rank 16, all 16 blocks rank 4) and
`pauli_n2_products_check` (all 256 products of the `4 x 4` tensor-product
Pauli basis). All exact.

---

## 4. Theorem 3 — general preimage, kernel and support bounds

**Theorem 3.** For every restriction `<r>_4 <= T_omega^{tensor n}`, with
`N = 4^n`:

(a) *Trivial diagonal preimage bound.* `E_jj = sum_c (w_c)_{jj} x_c =
psi(w^(j))` where `w^(j)_c = (w_c)_{jj} = (A_2)_{j,c}(A_3)_{j,c}` and
`psi(a) = sum_c a_c x_c`. In Fourier `psi(a) = (1/N) B_0 diag(F(a)) B_1^T`.
Hence there is a diagonal matrix `Lambda_j = F(w^(j))` with
`B_0 Lambda_j B_1^T = N E_jj` and

```
rank(Lambda_j) <= 2N - 2r + 1.                                        (T3a)
```

(b) *Pauli preimage bound.* In the normal form `x_c = (1/N) A_0 ((P_c (x)
I_m)) A_1^T` (`m = 2^n`, `m^2 = N`), each `E_jj` has a preimage
`Z_j in M_m` with

```
m * rank(Z_j) <= 2N - 2r + 1.                                         (T3b)
```

At `N = 16` (`m = 4`) this is equivalent to `4 s + 2r - 32 <= 1`, i.e. the
committed `R18CTN2-05` bound (`s = floor((33 - 2r)/4)`): `r = 15,16` have
`s = 0` (excluded), `r = 13,14` have `s <= 1`.

(c) *Kernel support-locality.* Let `K = ker psi`. For `a in K`,
`rank(T(a)) <= 2(N - r)` where `T(a) = sum_c a_c S_c` has
`rank(T(a)) = |supp F(a)|`. Consequently `K` is contained in a fixed Fourier
coordinate subspace `{a : supp F(a) subseteq P_0}` with
`|P_0| <= min(N, 2(N - r))`, and `dim K <= N - r` (because
`dim span{x_c} = N - dim K >= r`).

(d) *Diagonal-Hadamard support bound (Donoho-Stark).* For the diagonal
coefficient vectors `w^(j)` of (a),

```
|supp(w^(j))| * rank(Lambda_j) >= N,   |supp(w^(j))| >= ceil(N/(2N-2r+1)).
```

*Proof.* (a) `(sum_c (w_c)_{jj} x_c) = E_jj` is the `i = j` case of `(*)`;
substituting the Fourier form of `x_c` gives `B_0 Lambda_j B_1^T = N E_jj`.
Sylvester twice: `rank(B_0 Lambda_j) >= r + rank(Lambda_j) - N` and
`rank(B_0 Lambda_j B_1^T) >= rank(B_0 Lambda_j) + r - N >= rank(Lambda_j) +
2r - 2N`; since `rank(E_jj) = 1`, (T3a) follows. (b) is identical with
`rank(Z_j (x) I_m) = m rank(Z_j)` replacing `rank(Lambda_j)`. (c) If
`psi(a) = 0`, then `A_0 T(a) A_1^T = 0`; Sylvester gives `0 >= rank(T(a)) +
2r - 2N`, hence `rank(T(a)) <= 2(N-r)`. Since `T(a)` is Fourier-diagonal,
`rank(T(a)) = |supp F(a)|`; for a linear subspace `K` all of whose elements
have Fourier support size `<= 2(N-r)`, a generic element of `K` is supported
on the union of the supports of a basis of `K`, so that union has size
`<= min(N, 2(N-r))` and contains the Fourier support of every element of
`K`. (d) The support uncertainty inequality on the finite abelian group
`G = F_2^{2n}` is the `k`-Hadamard inequality for `H`: entries of `H` are
`<= 1` in absolute value and `H^T H = N I`; for `f != 0`,
`||Hf||_inf <= ||f||_1` and `N ||f||_inf <= ||Hf||_1`, hence
`|supp f| |supp Ff| >= N` (Wigderson-Wigderson Theorem 2.3 / Donoho-Stark;
a self-contained 3-line proof is recorded here). Combining with (T3a) gives
(d). QED.

**Exact tables and certificates.** `preimage_bound_tables(16)` records, for
`r = 1..16`: trivial raw bound `2N - 2r + 1` capped at `N` (values `r = 9..16:
15,13,11,9,7,5,3,1`), diagonal coefficient support minimum
`ceil(16/(2N-2r+1))` (`r = 9..16: 2,2,2,2,3,4,6,16`), Pauli `max_Z_rank =
floor((2N-2r+1)/4)` (`r = 13..16: 1,1,0,0`); it reproduces `R18CTN2-05`.
`uncertainty_spot_checks` verifies the support inequality exactly on several
structured functions at `N = 4,16`. Box and `N = 8` certificates satisfy all
bounds exactly (`rank(Lambda) = 16` at singleton blocks at `N = 16`, bound
21; `rank(Lambda) = 4` at `N = 8` pair blocks, bound 9; Pauli `rank(Z) = 4`,
bound 5).

**Scope caveat.** These are necessary conditions only; (T3a)/(T3b) alone do
not exclude `r = 13,14,15` for arbitrary restrictions (`r = 15,16` are
excluded for Pauli directly; trivial `r = 16` is excluded by Theorem 4).

---

## 5. Theorem 4 — trivial D - 1 upper bound for all powers

**Theorem 4.** For every `n >= 1`, `Q(T_trivial^{tensor n}) <= 4^n - 1`.

*Proof.* Let `D = 4^n = N` and suppose `<D>_4 <= T` via maps
`A_i : C^D -> C^D`. The singleton flattening rank of `<D>_4` is `D`, and
`rank(A_0) >= D` forces `rank(A_0) = D` and invertibility; the same holds
for `A_1, A_2, A_3`. Hence `T` is `GL^4`-equivalent to `<D>_4`, so every
bipartition flattening of `T` has rank `D`. But for
`T = T_trivial^{tensor n} = sum_{A,B} e_A (x) e_B (x) e_{A^B} (x)
e_{A^B}`, the `{0,2}|{1,3}` flattening (rows `(A,C)`, columns `(B,D)`) is
block diagonal with blocks indexed by `C = D in G`; block `C` has entries
`(A,C) -> (A^C, C)`, a permutation matrix of size `D`. There are `D` blocks
of rank `D`, so the crossing flattening rank is `D^2 > D` for `D >= 2`
(`D = 4^n >= 4`). Contradiction. QED.

**Exact structural certificates.** `trivial_flattening_structure(n=1,2)`
constructs the support decomposition without large matrices: singleton
flattening rank `N`; crossing blocks `N`, each a verified permutation matrix
of size `N`; crossing rank `N^2 = 16, 256`; `<N>_4` crossing rank `N`;
integer check `N^2 > N`. Table for `n = 1..8`: `D - 1 =
3,15,63,255,1023,4095,16383,65535`, all `>= target_n` except `n = 1`
(`3 < 4`); hence this bound never obstructs any target for `n >= 2`.

---

## 6. Theorem 5 — diagonal output-slice no-go (`r <= N/2`)

**Theorem 5 (scoped structured no-go).** Let `omega` be trivial or Pauli on
`G = F_2^{2n}`, `N = 4^n`. Suppose `<r>_4 <= T_omega^{tensor n}` and every
output slice `w_c = A_2 E_cc A_3^T = u_c v_c^T` is diagonal. Then
`r <= N/2`.

*Proof.* A diagonal rank-`<= 1` matrix is either zero or `lambda_c E_{i_c i_c}`
for a unique `i_c`. Define `S_i = {c : w_c = lambda_c E_{ii}, lambda_c != 0}`.
The `D_r subseteq span{x_c}` / coefficient identity forces each `S_i` to be
nonempty: if `S_i = empty`, then the coefficient of `E_ii` in the second
factor of `(*)` gives `E_ii = sum_c (w_c)_{ii} x_c = 0`, contradiction. The
sets `S_i` are pairwise disjoint and `sum_i |S_i| <= N`. For each `i`,
`(w_c)_{ii} = 0` off `S_i`, so `(*)` at `i = j` gives

```
E_ii = sum_{c in S_i} lambda_c x_c.
```

Case A: all `|S_i| >= 2`. Then `2r <= sum_i |S_i| <= N`, so `r <= N/2`.

Case B: some `S_i = {c_0}` is a singleton. Then `lambda_{c_0} x_{c_0} =
E_ii`. For trivial `omega`, Theorem 2 gives `B_0 Delta_{c_0} B_1^T =
lambda_{c_0}^{-1} N E_ii`, where `Delta_{c_0} = diag_p chi_p(c_0)` has all
entries `±1`, hence rank `N`. Sylvester's inequality with `rank(B_0) =
rank(B_1) = r` gives

```
1 = rank(E_ii) >= rank(Delta_{c_0}) + 2r - 2N = 2r - N,
```

so `2r <= N + 1`; since `N` is even, `r <= N/2`. For the Pauli twist, the
singleton block means the preimage `Z_i in M_m` (`m = 2^n`) is a nonzero
scalar multiple of a single Pauli basis element `B_{c_0}`, which has full
rank `m`; under the normal form `rank(B_{c_0} (x) I_m) = m * m = N`, the
same Sylvester bound gives `1 >= N + 2r - 2N`, i.e. `2r <= N + 1`, hence
`r <= N/2`. QED.

**Consequences and sharpness.**
- At `N = 16`: `r <= 8`, excluding `r = 9,...,16`; target 13 is obstructed
  within this family (`8 < 13`). Target obstruction table for `n = 1..7`
  (`N/2` vs `target_n`): `2<4, 8<13, 32<46, 128<163, 512<582, 2048<2076`
  (obstructed for `n = 1..6`), and `8192 > 7415` (not obstructed at
  `n = 7`).
- **`K = 0` special case.** If `dim span{x_c} = N` (i.e. the `N` compressed
  slices are linearly independent, equivalently `psi` injective), then every
  off-diagonal coefficient vector satisfies `sum_c (w_c)_{ij} x_c = 0` and
  must vanish; hence every `w_c` is diagonal and the theorem applies. So the
  full-slice-dimension case also obeys `r <= N/2`.
- **Sharp at `N = 8`.** The exact rational character certificate
  (`P = Q` character matrix for `p = (3,5,6,7)` on `F_2^3`, `A_3, A_4` row
  selectors on the pairs `(0,4),(1,3),(6,7),(2,5)` with lambdas `±1/16`)
  contracts `T(G_3)` exactly to `<4>_4` (`core.n8_saturation_certificate`);
  its output slices are diagonal with four blocks of size 2, `r = 4 = N/2`,
  and `rank(Lambda_i) = 4 <= 9 = 2N - 2r + 1`. Thus the `N/2` bound is
  attained in the diagonal-slice family.
- **Known boxes.** Both `n = 2` boxes (and the `n = 1` box) satisfy the
  diagonal-slice condition with singleton blocks (`r = 6 <= 8`, `r = 2 <= 2`)
  and all Sylvester/rank bounds hold.

**Honest scope.** The theorem restricts the output maps `A_2, A_3` (all
`w_c` diagonal). It is a different family from the committed
character-diagonal ansatz `A_0 = A_1 = P` (`R18CTN2-04`, also `r <= 8` at
`N = 16`). General non-diagonal-output restrictions are not covered; no
general `r <= 8` claim is made. The `N/2` numbers overlap with the
conditional Theorem 2 of `round18_coherent_construction`, but here they are
unconditional inside the declared diagonal-slice family and the proof does
not use the refuted forward reduction.

---

## 7. Exact lower bounds, M_4 and small-n target verdicts

### 7.1 Exact lower-bound certificates and tensor-product closure

- `n = 1`: box `A = [0,1], B = [0,2], C = D = [0,3]` selects the two
  matching terms `(0,0,0,0)` and `(1,2,3,3)` with coefficient `+1` for both
  twists; last-leg rescaling gives `<2>_4`.
- `n = 2`: two independent exact boxes (construction lane and obstruction
  lane) each select 6 matching terms and contract exactly to `<6>_4` for both
  twists after last-leg rescaling by the inverse coefficient:
  - construction: `A = [0,1,2,4,8,15]`, `B = [0,6,9,14,13,12]`,
    `C = D = [0,3,5,7,10,11]`;
  - obstruction: `A = [0,1,4,6,9,10]`, `B = [0,2,8,11,14,15]`,
    `C = D = [0,3,5,7,12,13]`.
- `N = 8` (`F_2^3` trivial): exact rational character certificate
  `<4>_4 <= T(G_3)` (Section 6).
- Tensor-product closure: `<r>_4 (x) <s>_4` is isomorphic to `<rs>_4` by
  basis reindexing. Applying it to the exact boxes gives certified lower
  bounds:
  - trivial `n = 1..8`: `2, 6, 16, 36, 96, 256, 576, 1536`
    (`16 = 4^2` from `T(G_3)^{tensor 2} = T(F_2^6) = T_trivial^{tensor 3}`,
    `36 = 6^2`, `96 = 16 * 6`);
  - Pauli `n = 1..8`: `2, 6, 12, 36, 72, 216, 432, 1296`
    (`12 = 6 * 2`, `36 = 6^2`, `72 = 12 * 6`).

### 7.2 `M_4`: witness and upper bound

- Explicit `<9>_3 <= M_4` monomial box witness from the committed algebra
  lane, re-verified exactly here: triples
  `(0,1,1),(1,0,1),(1,2,0),(0,2,2),(2,0,2),(2,3,0),(0,3,3),(3,0,3),(3,1,0)`
  give 9 distinct indices on each of the three legs, and the coordinate box
  contains exactly these 9 terms; hence `<9>_3 <= M_4`.
- Committed quadratic bound (`R18CALG-03/04`, audit `R18W3AUD-13`):
  `Q(M_r) <= r(r+1)/2 - 1` for even `r`. Integer refinement
  `min_{0<=j<=r} floor(r(j(j+1)+(r+1-j)(r-j))/(r+1))` equals
  `2,6,9,35,135,527,2079` for `r = 2,3,4,8,16,32,64`. Thus `Q(M_4) = 9`
  exactly.
- Conservative KMZ Route: `Q(M_m) <= Q_bar(M_m) = GR(M_m) = ceil(3m^2/4) =
  3 * 4^{n-1}` for `m = 2^n` (Theorem 17); at `n = 2` this gives `12`.
- **Caveat.** The quadratic bound is quoted from committed
  `round18_coherent_algebra` (which gives a self-contained proof and
  reproduced the unrefereed AI-generated source
  `hexagon:2612.04515v1`, Vengrovski); it was independently checked in
  committed `round18_wave3_audit` (`R18W3AUD-13`). It is not re-proved in
  this lane. The target-13 obstruction for `T_pauli^{tensor 2}` is
  unconditional via KMZ (`12 < 13`).

### 7.3 Target table and small-n bounds

`target_n = min{r in Z_{>0}: 16^n r^3 > 729^n}`:

| n | N = 4^n | target_n | trivial lower | trivial upper `D-1` | trivial status | Pauli lower | Pauli upper (quad) | Pauli upper (KMZ) | Pauli status (quad) | Pauli status (KMZ only) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 4 | 2 | 3 (exact 2 committed) | obstructed | 2 | 2 | 3 (exact 2) | obstructed | obstructed |
| 2 | 16 | 13 | 6 | 15 | open | 6 | 9 | 12 | obstructed | obstructed |
| 3 | 64 | 46 | 16 | 63 | open | 12 | 35 | 48 | obstructed | open |
| 4 | 256 | 163 | 36 | 255 | open | 36 | 135 | 192 | obstructed | open |
| 5 | 1024 | 582 | 96 | 1023 | open | 72 | 527 | 768 | obstructed | open |
| 6 | 4096 | 2076 | 256 | 4095 | open | 216 | 2079 | 3072 | open (margin 3) | open |
| 7 | 16384 | 7415 | 576 | 16383 | open | 432 | 8255 | 12288 | open | open |
| 8 | 65536 | 26483 | 1536 | 65535 | open | 1296 | 32895 | 49152 | open | open |

Additional exact checks: `c^3 = 729/16`, `3 < c < 4` (`27*16 < 729 <
64*16`), `c^2 > 12` and `c^2 < 13` (`12^3*256 = 442368 < 729^2 = 531441 <
13^3*256 = 562432`), `3*4^{n-1} > c^n` for all `n >= 3` (`27*1024^3 >
64*729^3`), and the `n = 6` quadratic margin `2079 - 2076 = 3`.

Diagonal-slice family upper `N/2` (Theorem 5): `2,8,32,128,512,2048,8192`
for `n = 1..7`, obstructing targets at `n = 1..6` and failing at `n = 7`.

---

## 8. Honest negatives, open ledger, residual risks

1. **No new lower bound above 6.** No explicit coherent restriction
   `<7>_4`, `<8>_4`, ... into either square is constructed; the certified
   `n = 2` lower bound remains `6` from the boxes. Structured families
   (monomial boxes, character-diagonal ansatz, diagonal output slices) all
   yield at most `6` (constructive) or non-constructive bounds `<= 8`.
2. **No new general upper bound below 9 (Pauli) or 15 (trivial) at n = 2.**
   The Pauli `<= 9` uses the committed quadratic bound; the trivial `<= 15`
   is the `D - 1` theorem. Outside the diagonal-slice family no sharper
   unconditional upper bound is proved.
3. **Target 13 at n = 2.** Obstructed for `T_pauli` (`9 < 13`, also `12 <
   13`); open for `T_trivial` (`13 <= 15`).
4. **Small-n targets.** Pauli `n = 3..5` are obstructed only under the cited
   committed quadratic bound (`35,135,527 < 46,163,582`); under KMZ-only
   (`48,192,768`) they remain open. `n = 6` Pauli has margin 3 (`2079` vs
   `2076`, open); `n >= 7` upper exceeds target. All trivial targets
   `n = 2..8` are open under current bounds.
5. **Asymptotic `Q~`.** `Q~(T_trivial), Q~(T_pauli) in [9/2^{4/3}, 4]`,
   equality between them and whether coherent extraction beats the monomial
   rate remain open; no asymptotic improvement is claimed.
6. **Structural scope.** Theorem 5 is restricted to diagonal output slices
   (including `K = 0`); the general `K != 0`, non-diagonal-output case is
   open. The character-diagonal ansatz no-go is a separate committed
   structured bound.
7. **Source caveats.** The quadratic subrank bound originates in an
   unrefereed AI-generated preprint (`hexagon:2612.04515v1`); this lane uses
   it only through the committed self-contained reproof (`R18CALG-03/04`)
   and independent committed audit (`R18W3AUD-13`), and flags that human or
   formal audit is recommended. `CGZ2026` (arXiv:2604.19872) was consulted
   for context only: our duplicated-output tensor is not one of their `k`-fold
   algebra structure tensors, so no numerical bound from it is transplanted.
   CVZ exact text was not re-fetched in this run (definitions via committed
   Round-17/18 text). Kleinberg/KSS constant `c` is taken from committed
   Round-17 text.
8. **Finite facts only.** All finite certificates are bounded exact checks
   over `Q`; no finite check is promoted to an asymptotic theorem.

`results.json checks.no_go_and_open_ledger` records the same ledger and
residual risks in machine-readable form.

---

## 9. Sources: exact versions, URLs, theorem numbers, response ids

1. **Chia-Yu Chang, Fulvio Gesmundo, Jeroen Zuiddam**, *Border subrank of
   higher order tensors and algebras*, arXiv:2604.19872 (21 Apr 2026),
   <https://arxiv.org/html/2604.19872>. `fetch_content` response id
   `my0yaly0pk5kz6`; search ids `my0yaflo0l3e94`/`my0yamh8bbfrgh`. Consulted:
   Theorem 2.1 (flattening/Grassmannian degeneration), Theorem 2.6
   (propagation), Proposition 3.1 (socle degree). Context only: our tensor
   `T_omega = sum_c S_c (x) E_cc` has two input and two duplicated output
   parties and is not a `k`-fold algebra structure tensor `T_A^{(k)}`.
2. **Avi Wigderson, Yuval Wigderson**, *The uncertainty principle:
   variations on a theme*, Bull. Amer. Math. Soc. (N.S.) 58 (2021), no. 2;
   arXiv:2006.11206v3 (11 Sep 2020),
   <https://arxiv.org/html/2006.11206v3>; journal page
   <https://www.ams.org/journals/bull/2021-58-02/S0273-0979-2021-01715-0/viewer/>.
   `fetch_content` response id `my0ypcgf9031bf`. Used: Theorem 2.1 (Primary
   uncertainty principle), Theorem 2.3 (rephrased `k`-Hadamard form),
   Section 3.1 (Donoho-Stark). The support inequality is also reproved in
   three lines in Theorem 3(d).
3. **David L. Donoho, Philip B. Stark**, *Uncertainty principles and signal
   recovery*, SIAM J. Appl. Math. 49 (1989), no. 3, 906-931,
   <https://doi.org/10.1137/0149053>. Original finite-group support
   uncertainty source (cyclic groups; finite abelian extension as in
   WW2021).
4. **Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam**, *Geometric rank of
   tensors and subrank of matrix multiplication*, Discrete Analysis 2023,
   DOI `10.19086/da.73322`, arXiv:2002.09472v3 (26 Apr 2023),
   <https://arxiv.org/abs/2002.09472>; CCC 2020 version LIPIcs vol. 169,
   Article 35, DOI `10.4230/LIPIcs.CCC.2020.35`. Used: Theorem 17
   `Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` (if `e+h>=l`,
   else `eh`), at `e=h=l=m=2^n` giving `3*4^{n-1}`. Quote SHA-256 recorded
   in `results.json quotes_sha256`.
5. **Matthias Christandl, Peter Vrana, Jeroen Zuiddam**, *Universal points
   in the asymptotic spectrum of tensors*, J. Amer. Math. Soc. 36(1) (2023)
   31-79, DOI `10.1090/jams/996`, arXiv:1709.07851v3 (26 May 2018),
   <https://arxiv.org/abs/1709.07851>. Used: Section 1.1 definitions of
   restriction/`Q`/`Q~`, Proposition 1.6; text via committed Round-17/18
   records (not re-fetched this run).
6. **George Vengrovski** (AI-generated, unrefereed), *A quadratic bound for
   the exact subrank of matrix multiplication*, Hexagon 2612.04515v1 (20 Dec
   2026), <https://hexagonmath.org/2612.04515v1>. Used only via committed
   self-contained reproof `R18CALG-03/04` and committed audit `R18W3AUD-13`;
   no Lean archive or odd-side classification relied on; unrefereed caveat
   recorded.
7. **Robert Kleinberg**, arXiv:1605.08416v1; **Kleinberg-Sawin-Speyer**,
   arXiv:1607.00047v3 (Discrete Analysis 2018:12, DOI `10.19086/da.3734`):
   constant `c = 9/2^{4/3}` used only via committed Round-17 text.
8. **Committed sibling lane text (read only, never imported):**
   `round18_coherent_algebra` (`R18CALG-03/04/06/07/08`),
   `round18_coherent_trivial_n2` (`R18CTN2-01/03/05`),
   `round18_coherent_obstruction` (`R18COBS-03/04`),
   `round18_coherent_audit` (`R18COHAUD-03/07/08`),
   `round18_wave3_audit` (`R18W3AUD-13`),
   `round17_k4_subrank` (`R17K4-08`).

---

## 10. Deterministic reproduction, checks and test coverage

`python3 -m experiments.round18_coherent_n2_exact.run_all` builds
`data/results.json` (canonical sorted JSON, exact ints/booleans/strings/lists
only, no floats or `Fraction(` text) and `manifest.json` with SHA-256 hashes
of `results.json`, all six lane source/metadata files and
`tests/test_round18_coherent_n2_exact.py`.

Declared lane checks (all must pass; `failure_count` must be 0):
1. `support_balanced_and_boxes` — support/marginals `n = 1,2`; exact direct
   contraction of three boxes (2 at `n = 2`) for both twists; matching,
   last-leg rescaling, slice identity, map/w ranks and diagonal-slice bounds.
2. `fourier_and_pauli_normal_form` — `H S_c H = N Delta_c` at `N = 4,16`;
   `x_c = (1/N) B_0 Delta_c B_1^T` on both `n = 2` boxes; Pauli `n = 1`
   products/trace Gram/normal form blocks; `n = 2` slice tensor product,
   basis rank 16, block ranks 4, all 256 `4 x 4` products; box Pauli
   preimage ranks.
3. `diagonal_slice_no_go` — Theorem 5 bound table (`N = 4,8,16,64,256`,
   max `r = N/2`, excluded sets, `N = 16` excluded `9..16`), target
   obstruction `n = 1..7` (`N/2` vs targets), exact `N = 8` saturation
   certificate (`r = 4`, contraction to `<4>_4`), box certificates.
4. `general_preimage_and_kernel_bounds` — trivial/Pauli preimage tables
   `N = 16` (`r = 1..16`), reproduction of `R18CTN2-05`, kernel-locality
   table, Donoho-Stark spot checks, box preimage bounds.
5. `trivial_D_minus_1_upper_bound` — structural crossing/singleton
   flattening certificates `n = 1,2` (`rank 16, 256`, permutation blocks),
   `D - 1` table `n = 1..8` and target comparison.
6. `quadratic_bound_M4_and_witness` — integer refinement table
   `r = 2..64`, `<9>_3 <= M_4` exact box witness, `Q(M_4) = 9`, Pauli
   quadratic/KMZ upper rows, caveat.
7. `targets_and_small_n_bounds` — target table `n = 1..8`, exact `c`
   comparisons, lower-bound DP, small-`n` bounds/status table `n = 1..8`.
8. `sources_and_provenance` — startup response ids, seven sources, quote
   SHA-256 hashes.
9. `caps_fields_scope` — declared exact caps/fields and no-search flags.
10. `no_go_and_open_ledger` — proved results, scoped no-gos, negative
    findings, open ledger, residual risks.

`tests/test_round18_coherent_n2_exact.py` independently recomputes the
critical exact certificates (support/balanced, box contractions and slice
identities, Fourier diagonal/formula, Pauli `N=4/16` normal form/products,
`N = 8` saturation certificate, diagonal-slice bound table, trivial `D - 1`
crossing structure, `M_4` witness and refinement table, target table and
small-`n` bounds/DP), checks manifest hashes and deterministic rebuild
equality, claims schema (`R18CN2E-01..11`, 9 columns, allowed statuses), and
hygiene (no float/RNG/clock/numpy/scipy/sibling import in lane modules; no
float or `Fraction(` text in `results.json`).

---

## Post-merge supersession note (coordinator integration)

This lane was written against base `30b6ffb`, before `round18_coherent_n6`
was merged.  Its `[6,15]` trivial n=2 bound and `[6,9]` Pauli n=2 bound
remain valid explicitly proved bounds, but the statement that target 13 is
open for `T_trivial` at n=2 is superseded by `R18CN6-03/04`: the
crossing-cut Sylvester theorem gives `Q(T_trivial^{tensor 2}) <= 11 < 13`
and `Q(T_trivial^{tensor 3}) <= 45 < 46`.  The current unconditional
frontier is therefore `Q(T_trivial^2) in [6,11]` (target 13 impossible),
`Q(T_pauli^2) in [6,9]`, and open only at `T_trivial n>=4` / `T_pauli n>=6`.
See `claims.tsv` reconciled R18CN2E-03/09.  No published historical claim
about the base snapshot is erased; this addendum records the supersession.
