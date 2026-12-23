# Round-17 Wave-9 lane `round17_balcon` — tri-colored/Kleinberg bound in the balanced matched-B / endpoint / geometric-price program

Owner: `round17-balcon` · round 17 · claim prefix `R17BALCON-` ·
directory `experiments/round17_balcon/` · test file
`tests/test_round17_balcon.py`.

Commands:

```bash
python3 -m experiments.round17_balcon.run_all
python3 -m pytest -q tests/test_round17_balcon.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`,
Gaussian rationals `Q(i)` as pairs of `Fraction`, and `GF(4)` as `F_2^2`
with an explicit multiplication table. There is no floating point, no
randomness, no wall clock and no sibling-lane import in `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded finite searches have declared node caps and certify finite
statements only.

**Startup web-search verification.** `web_search` and `fetch_content` were
executed before any lane file was edited. `web_search` response ids:
**`my0okn0up7bvjy`** (queries on tri-colored sum-free sets / Kleinberg /
2^{2H_2(1/3)}) and **`my0okfbkc4wree`** (Kleinberg/Sawin/Speyer and
characteristic-2 queries). `fetch_content` response ids:
**`my0on8qt4p7e9k`** (arXiv:1605.08416 abstract), **`my0on8jlxqdodn`**
(arXiv:1607.00047 abstract), **`my0oos108jmdxt`** (arXiv:2611.34664v1 HTML,
VZ26), **`my0oosk2j8ut7u`** (arXiv:1605.08416 PDF full text, Kleinberg).
Exact versions, URLs and theorem numbers are in Section 8.

Status labels: **proved** (symbolic proof in these notes plus exact
certificates), **independently reproduced** (named external theorem with
exact version / theorem number and exact finite certificate), **conjectural**
(open problems only), **refuted**. No priority over
Kleinberg/KSS/CVZ/CVZ_GRAPH/VC17/VZ26/Strassen/CGZ/ALP/BCFLN/SDW/Alman-Li/
Shitov or committed Round-17 lanes is claimed.

**Conditionality banner.** The tri-colored/Kleinberg bound is an external
premiss independently reproduced in the merged sibling lane `round17_tcsf` and verified in `round17_tcsf_audit`; the cited external theorem remains an explicit hypothesis.
This lane does **not** claim it as proved from a hint. It (i) proves from
primary definitions the exact combinatorial equivalence
`Q_M(T^{⊗n}) = tcsf(F_2^{2n})`, (ii) cites Kleinberg
arXiv:1605.08416v1 Definition 1 / Theorem 1 / Section 3 with its exact
statement, and (iii) marks every consequence that uses that theorem
**conditional on the tri-colored/Kleinberg premiss**. All finite
certificates and axiom refutations below are unconditional.

---

## 0. Short verdict

1. **Master table.** An exact compressed table of 22 declared
   tensors/pairs is built with own exact `Q(i)`/`Q`/`GF(4)` profiles, cut
   ranks, flatness, balancedness, conciseness, connectedness, single-copy
   and asymptotic endpoints, GL/LU status and restriction comparability.
   It distinguishes `T_trivial/T_pauli/T_alternating` (4-party dims 4,
   support `{(a,b,a+b,a+b)}`) from `A_trivial/A_pauli` (3-party dims 4,
   algebra tensors), `OA_plus/OA_minus` (`GF(4)` OA support), `K_4`,
   `D_4/Q_8`, `T1_m/T2_m` (arity `m+3`), `T_rect/T_rect_conj`, and the
   unit / matrix-multiplication / CW / W-tensor rows.
2. **Exact reduction (unconditional).** For every normalised `±1` 2-cocycle
   twist on `F_2^2` (in particular `T_trivial`, `T_pauli`, `T_alternating`)
   and every `n ≥ 1`: `Q_M(T^{⊗n}) = tcsf(F_2^{2n})`, the maximum size of a
   tri-colored sum-free set (Kleinberg Definition 1). Finite certificates:
   `tcsf(F_2^1)=1`, `tcsf(F_2^2)=2`, the committed `r=6` square box is a
   valid tri-colored sum-free set in `F_2^4` for both twisted tensors, and
   the exhaustive symmetry-reduced search gives `N=16, r=7`: 0 solutions at
   247 537 nodes (cap `10^6` not hit), so `Q_M(T^{⊗2})=6`.
3. **Conditional asymptotic monomial subrank (Kleinberg premiss).**
   `Q~_M(T_trivial) = Q~_M(T_pauli) = Q~_M(T_alternating) = 2^{2H_2(1/3)}
   = 9/2^{4/3} = (729/16)^{1/3} = 3.571652...`. Hence
   `Q~(T_trivial), Q~(T_pauli) ∈ [(729/16)^{1/3}, 4]`, strictly sharpening
   the committed `[sqrt(6),4]` (`(729/16)^2 = 531441/256 > 216 = 6^3`).
4. **Exact power identity and cluster square root.** From the definition
   and Fekete, `Q~(S^{⊗k}) = Q~(S)^k` for every `k ≥ 1` (and the same for
   `Q~_M`). Since `T_trivial = T(G_1)^{⊗2}` and `H_1 H_3 P4 = 4 T(G_1)`,
   `Q~(P4) = Q~(T(G_1)) = Q~(T_trivial)^{1/2} ∈ [3/2^{2/3}, 2] =
   [2^{H_2(1/3)}, 2]` conditionally, strictly above the committed
   `6^{1/4}` lower endpoint.
5. **Spectral-point axiom audit.** `Q~` satisfies restriction monotonicity,
   GL invariance, normalisation and power multiplicativity, but **fails
   multiplicativity**: `<2,2,2> = <2,1,1> ⊗ <1,2,1> ⊗ <1,1,2>` exactly,
   each factor has a 1-dimensional leg so `Q~=1, R~=2`, but `Q~(M_2)=4`
   (Strassen, cited) and `R~(M_2) ≤ R(M_2) ≤ 7` (own exact Strassen 7-term
   certificate) `< 8`. `Q_M` fails restriction monotonicity/GL invariance
   (`<4>_3 ~_GL A_trivial` but `Q_M(<4>_3)=4 > 2 = Q_M(A_trivial)`) and
   multiplicativity (`Q_M(K_4)=2`, `Q_M(K_4^{⊗2}) ≥ 5`); `Q~_M` also fails
   monotonicity/GL invariance. Therefore the tri-colored lower bound is a
   statement about the **minimum** `Q~`, constructs **no universal spectral
   point, no geometric price, and no separator**.
6. **Endpoint ledger.** The only updated row is `T_trivial/T_pauli`, whose
   conditional `Q~` bracket is **identical** for both members; no declared
   balanced matched-B pair has disjoint intervals; no GP1–GP7 criterion
   advances (`omega>2` and `R~(U_3)>3` unchanged; realization is 3-party
   only); balanced/intrinsic geometric-price separation is unchanged and
   open. The monomial/coherent gap `[(729/16)^{1/3},4]` and all open
   problems are preserved.

---

## 1. Definitions, fields, caps

- `k`-tensor `T ∈ V_1 ⊗ ... ⊗ V_k`; restriction `S ≤ T` iff
  `S = (A_1 ⊗ ... ⊗ A_k) T`. `<r>_k = Σ_{j=1}^r e_j^{⊗k}`.
- `Q(T)` single-copy subrank (largest `r` with `<r>_k ≤ T`), `R(T)` tensor
  rank, `Q~(T) = lim_n Q(T^{⊗n})^{1/n}`, `R~(T) = lim_n R(T^{⊗n})^{1/n}`
  (VZ26 Section 1; CVZ).
- `Q_M(T)` monomial (coordinate/monomial box) subrank: largest `r` with a
  coordinate-selection box `<r>_k ≤ T`; `Q~_M(T) = lim_n Q_M(T^{⊗n})^{1/n}`
  (the limit exists by supermultiplicativity of `Q_M` and Fekete).
- Tri-colored sum-free set in an abelian group `H`:
  `{(a_i,b_i,c_i)}_{i=1}^r ⊂ H^3` with `a_i + b_j + c_k = 0` iff
  `i = j = k` (Kleinberg arXiv:1605.08416v1 Definition 1). `tcsf(H)` =
  maximum size.
- Universal spectral points `phi`: restriction monotone, additive under
  direct sum, multiplicative under tensor product, normalised
  `phi(<r>_k)=r`; `Q~ = min_phi phi`, `R~ = max_phi phi` (CVZ Prop. 1.6;
  STR88 Thm 3.8); `Delta(T) = [Q~,R~]` (VZ26 Thm 1.1/3.1).
- Balanced: `rho_i = I/d_i` for every party. Concise: every singleton
  flattening rank equals the local dimension. Connected: every nontrivial
  bipartition flattening rank `> 1`. Flat cut: every nonzero eigenvalue of
  the cut marginal equals `1/rank`.
- **Concavity note.** The brief asks for "balanced/connected/concavity
  status". No concavity invariant exists in the committed Round-17
  notation (the standard status triple is balanced/concise/connected);
  the master table records conciseness and declares this interpretation in
  every row (`concavity_note`).
- Fields: exact certificates over `Q`, `Q(i)` and `GF(4)`; spectral
  statements over `C` via cited theorems.
- Caps (`results.json.parameters.caps`): 22 master-table tensors, 8 pair
  ledger rows, group-box search node cap `10^6` (247 537 nodes observed),
  10 n=1 monomial box instances, 512 support entries for `D_4/Q_8`,
  `T1_m/T2_m` profiles for `m ∈ {1,2}` (rank formula checked for `m=3`),
  binomial upper checks `n ≤ 30`. All bounded computations certify finite
  facts only.

---

## 2. Exact compressed master table

Canonical masks: 3-party `[1,3,5]`; 4-party `[1,3,5,7,9,11,13]`;
`T1_2/T2_2` (5-party) has 15 canonical masks (full list in
`data/results.json`). Every profile below was recomputed by this lane's own
exact code and matches the committed value in the cited lane.

| key | arity / dims | supp | profile (canonical masks) | flat | bal/conc/conn | Q | Q~ | R | R~ |
|---|---|---|---|---|---|---|---|---|---|
| `Delta_4 = <4>_3` | 3 / (4,4,4) | 4 | [4,4,4] | all | Y/Y/Y | 4 | [4,4] | 4 | [4,4] |
| `M_2 = <2,2,2>` | 3 / (4,4,4) | 8 | [4,4,4] | all | Y/Y/Y | [2,3] | [4,4] | [5,7] | 2^omega |
| `Y_3 = Delta_3 = <3>_3` | 3 / (3,3,3) | 3 | [3,3,3] | all | Y/Y/Y | 3 | [3,3] | 3 | [3,3] |
| `U_3 = cw_2` | 3 / (3,3,3) | 6 | [3,3,3] | all | Y/Y/Y | 2 | [3,3] | [4,6] (R_C=4) | [3,3931/1000) |
| `K_4 = tr(XYZW)` | 4 / (4,4,4,4) | 16 | [4,4,16,4,4,4,4] | all | Y/Y/Y | 2 | [4,4] | 16 | [16,16] |
| `D_4, Q_8` | 4 / (8,8,8,8) | 512 | [8,8,20,8,8,8,8] | mask 5 non-flat | Y/Y/Y | 6 or 7 | [8,8] | [20,512] | [20,20] |
| `OA_plus, OA_minus` | 4 / (4,4,4,4) | 16 | [4,16,16,4,16,4,4] | all | Y/Y/Y | 3 | [3,4] | 16 | [16,16] |
| `T_trivial, T_pauli, T_alternating` | 4 / (4,4,4,4) | 16 | [4,4,16,4,16,4,4] | all | Y/Y/Y | 2 (T_pauli [2,3]) | cond. [(729/16)^(1/3),4] | 16 | [16,16] |
| `T_rect, T_rect_conj` | 4 / (2,2,2,2) | 4 | [2,2,4,2,4,2,2] | masks 3,5,9 non-flat | Y/Y/Y | 1 | [4/3^(3/4),2] | 4 | [4,4] |
| `T1_1, T2_1` | 4 / (8,4,4,2) | 16 / 8 | [8,8,8,2,4,4,4] | all | Y/Y/Y | 2 | [2,2] | `4*2^m` / `[4*2^m+1,7*2^m]` | `4*2^m` / `[4*2^m, min(2^{ω+m},7*2^m)]` |
| `T1_2, T2_2` | 5 / (16,4,4,2,2) | 32 / 16 | 15-rank list in JSON | all | Y/Y/Y | 2 | [2,2] | `4*2^m` / `[4*2^m+1,7*2^m]` | `4*2^m` / `[4*2^m, min(2^{ω+m},7*2^m)]` |
| `W_4` | 4 / (2,2,2,2) | 4 | [2,2,2,2,2,2,2] | masks 1,7,11,13 flat | N/Y/Y | 2 | [4/3^(3/4),4/3^(3/4)] | 4 | not needed |
| `W_3` | 3 / (2,2,2) | 3 | [2,2,2] | none | N/Y/Y | 2 | [3/2^(2/3),3/2^(2/3)] | 3 | not needed |
| `A_trivial` | 3 / (4,4,4) | 16 | [4,4,4] | all | Y/Y/Y | 4 | [4,4] | 4 | [4,4] |
| `A_pauli` | 3 / (4,4,4) | 16 | [4,4,4] | all | Y/Y/Y | [2,4] | [4,4] | 7 | 2^omega |

Notes on selected rows:

- `T1_m/T2_m` (`n=m+3` parties, dims `(4·2^m,4,4,2,...,2)`):
  `Q~(T1_m)=Q~(T2_m)=2` exact; `R~(T2_m)=4·2^m` exact;
  `R~(T1_m) ∈ [4·2^m, min(2^{ω+m},7·2^m)]`; `R(T2_m)=4·2^m`,
  `R(T1_m) ∈ [4·2^m+1, 7·2^m]`; `T1_m = T_2(G_m)` (triangle plus `m`
  pendant edges at `A`; `maxcut=m+2`, `mincut=1`); `T1_m = (iota M_2) ⊗
  Bell^{⊗m}`, `T2_m = (iota Delta_4) ⊗ Bell^{⊗m}`. Support sizes differ
  (`8·2^m` vs `4·2^m`; e.g. 16 vs 8 for `m=1`) while all cut ranks match
  (e.g. `A|BCD` rank `8` for both at `m=1`). Rank formula
  `rank_S = r_0(S)·2^{#{r: A,D_r separated}}` re-checked for `m=1,2,3`.
- `D_4/Q_8`: exact `Delta = [8,20]` (Wave-7 `Q~(K_4)=4`, `R~(K_4)=16`
  with `phi(T_G)=4+phi(K_4)`), `Q(D4)=Q(Q8) ∈ {6,7}`, exact LU
  equivalence over `Q(sqrt2,i)`.
- `OA_plus/OA_minus`: all cuts maximal-rank flat; LU-inequivalent
  (degree-4 invariant 256 vs 208; Fourier supports 16 vs 256).
- `T_trivial/T_pauli/T_alternating`: all cuts flat; `T_alternating` is
  LU-equivalent to `T_trivial` via the diagonal unitary
  `f(a)=(-1)^{a_1a_2}`; `T_pauli` is non-LU and non-GL to `T_trivial`
  (partial-transpose rank 4 vs 16).
- `T_rect/T_rect_conj`: coefficients `(1+i,1,1,1+i)` and conjugate;
  non-LU/non-GL pair (degree-(3,3) invariant `42 ± 4i`); degeneration
  (not restriction) to `W_4` over `Q(i)`.
- **Restriction comparability lemma** (used throughout): if `S,T` have the
  same local dimensions and `S` is concise, then `S ≤ T` forces every
  local map `A_i` to have rank `≥` the `i`-th singleton flattening rank of
  `S`, i.e. `rank(A_i)=d_i` (invertible). Hence for concise tensors of
  equal dims, `S ≤ T` iff `S ≅_GL T`. Consequently all concise non-GL
  distinct tensors in a same-dim class are restriction-incomparable.
- **No conflation.** `T_trivial/T_pauli` are 4-party dims-4 copied-output
  tensors, not the 3-party algebra tensors `A_trivial/A_pauli`
  (`A_trivial ~ <4>_3` via Walsh–Hadamard; `A_pauli ~ M_2` over `Q`), not
  `OA±` (`GF(4)` support `(i,j,i+j,i+ωj)`), not `T1_m/T2_m`, not `K_4`,
  not `D_4/Q_8`.

---

## 3. Exact tri-colored sum-free reduction (unconditional)

**Theorem 1.** Let `T` be `T_trivial`, `T_pauli`, `T_alternating`, or more
generally any tensor with support `{(A,B,A^B,A^B): A,B ∈ F_2^{2n}}` and all
coefficients nonzero. Then for every `n ≥ 1`:

```
Q_M(T^{⊗n}) = tcsf(F_2^{2n}).
```

*Proof.* A monomial box restriction `<r>_4 ≤ T^{⊗n}` uses coordinate
projections (and nonzero scalings) on each leg, selecting subsets
`S_1,S_2,S_3,S_4 ⊂ F_2^{2n}` of size `r` such that the support terms inside
`S_1 × S_2 × S_3 × S_4` are exactly `r` terms forming a perfect matching
(and no other support term). A matched term `(A_i,B_i,C_i,D_i)` in the
support has `C_i = D_i = A_i ^ B_i`; distinctness on legs 3 and 4 forces
`S_3 = S_4 = {A_i^B_i}`. The off-diagonal condition "no support term
`(A_i,B_j,A_i^B_j,A_i^B_j)` inside the box" is therefore exactly
`A_i + B_j ∉ S_3` for `(i,j) ≠ (k,k)`, i.e. `{(A_i,B_i,A_i^B_i)}` is a
tri-colored sum-free set in `F_2^{2n}`. Conversely any tri-colored
sum-free set with `C_i = A_i^B_i` gives such a box, and if all
coefficients are nonzero they are normalised to `1` by rescaling one local
basis vector per matched index on one party (each appears in exactly one
matched term). ∎

Since the support of `T_trivial`, `T_pauli` and `T_alternating` is the same
and all coefficients are `±1`, Theorem 1 applies to all three.

**Finite certificates** (`results.json: tri_colored_reduction`):

| instance | result | own evidence |
|---|---|---|
| `tcsf(F_2^1)` | 1 | brute force over all triples |
| `tcsf(F_2^2)` | 2 | brute force; `T(G_2)` group-box search `N=4, r=2`: 8 sols, `r=3`: 0 sols |
| `T(G_1)` n=1 box max | 1 | group-box search `N=2, r=2`: 0 sols |
| `T_trivial/T_pauli/T_alternating` n=1 box max | 2 | exhaustive subset enumeration |
| `A_trivial`, `A_pauli` n=1 box max | 2 | exhaustive subset enumeration |
| `OA_plus/OA_minus` n=1 box max | 3 | exhaustive subset enumeration |
| `K_4` n=1 box max | 2 | exhaustive subset enumeration |
| `T_rect` n=1 box max | 1 | exhaustive subset enumeration |
| `T_trivial^{⊗2}`, `T_pauli^{⊗2}` `r=6` box | 6 | committed subsets `A=[0,1,2,4,8,15]`, `B=[0,6,9,12,13,14]`, `C=D=[0,3,5,7,10,11]` re-certified; coefficients `+1` (trivial) and `(1,1,-1,1,-1,-1)` (Pauli) normalised exactly; the six triples `(A_i,B_i,C_i)` verified tri-colored sum-free in `F_2^4` |
| `Q_M(T^{⊗2}) = 6` | 6 | exhaustive group-box search `N=16, r=6`: 10 752 sols; `r=7`: 0 sols, 247 537 nodes `< 10^6` cap (exhaustive); subset monotonicity excludes `r>7`. The unique ordered matching recovering `C` is `(0,0,0),(1,6,7),(2,9,11),(4,14,10),(8,13,5),(15,12,3)`; sorted zip is not a TCSF. The 10 752 count is 16 times the `b_1=0`-translation normalized count 672 (audit D5). |

---

## 4. The tri-colored/Kleinberg premiss and conditional consequences

### 4.1 Exact external premiss (cited, not re-proved)

**Kleinberg** (arXiv:1605.08416v1, 26 May 2016):
- Definition 1 (tri-colored sum-free set), Definition 2 (perfectly matched
  sequence);
- Theorem 1: the target set of any perfectly matched sequence in
  `F_p^m` has at most `3 dim L_{m,d}` elements with
  `d = floor((p-1)m/3)`; for `p=2`,
  `dim L_{m,d} = Σ_{k ≤ floor(m/3)} C(m,k) < 2 C(m, floor(m/3))`, giving
  `|T| < 6 C(m, floor(m/3))`;
- Section 3 lower bound (abstract): for all sufficiently large `m` there
  exist tri-colored sum-free sets in `F_2^m` of size
  `> C(m, floor(m/3)) · 2^{-sqrt(16m/3)}`.

The abstract and full PDF were fetched and read (ids above). This lane
does **not** reprove the theorem; the merged sibling lane `round17_tcsf`
independently reproduces the premiss and `round17_tcsf_audit` verifies it;
the derivation remains conditional on the cited external theorem. Status: **conditional** on
Kleinberg's theorem.

### 4.2 Conditional Theorem 2 — asymptotic monomial subrank

**Theorem 2** (conditional on Kleinberg). For `T ∈ {T_trivial, T_pauli,
T_alternating}`:

```
Q~_M(T) = lim_n Q_M(T^{⊗n})^{1/n} = 2^{2H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3}.
```

*Proof.* By Theorem 1, `Q_M(T^{⊗n}) = tcsf(F_2^{2n})`. With `m=2n`:

- Upper: `Q_M(T^{⊗n}) ≤ 6 C(2n, floor(2n/3))`. For every `k ≤ m`,
  `C(m,k) ≤ 2^{m H_2(k/m)}` and `H_2` is increasing on `[0,1/2]`, so
  `C(2n, floor(2n/3)) ≤ 2^{2n H_2(1/3)} = (729/16)^{n/3}`; hence
  `Q~_M(T) ≤ (729/16)^{1/3}`.
  (The exact integer inequality `16^n C(2n, floor(2n/3))^3 ≤ 729^n` is
  checked for `n=1..30`; it also follows from the entropy bound.)
- Lower: `Q_M(T^{⊗n}) > C(2n, floor(2n/3)) · 2^{-sqrt(32n/3)}`. Since
  `C(2n, floor(2n/3))^{1/n} → 2^{2H_2(1/3)}` (standard binomial entropy
  asymptotic with `H_2(1/3) = log_2 3 - 2/3`), taking `n`-th roots gives
  `liminf Q_M(T^{⊗n})^{1/n} ≥ 2^{2H_2(1/3)}`.
- The limit exists by supermultiplicativity of `Q_M` (product of boxes is
  a box) and Fekete. ∎

### 4.3 Conditional Theorem 2′ — subrank lower endpoint and exact comparisons

**Corollary** (conditional on Kleinberg):

```
(729/16)^{1/3} = 2^{2H_2(1/3)} ≤ Q~(T_trivial), Q~(T_pauli), Q~(T_alternating) ≤ 4.
```

Exact comparisons (all rational/integer certificates in
`core.radical_brackets`):

- `(729/16)^{1/3} > sqrt(6)` because `(729/16)^2 = 531441/256 > 216 = 6^3`.
- `(729/16)^{1/3} > 3` because `729/16 > 27` (`729 > 432`).
- `(729/16)^{1/3} < 4` because `729/16 < 64` (`729 < 1024`).
- Exact rational bracket:
  `3571652/1000000 < (729/16)^{1/3} < 3571653/1000000`, certified by
  `16·3571652^3 < 729·10^18 < 16·3571653^3`.
- `2^{H_2(1/3)} = 3/2^{2/3} ∈ (1889881/1000000, 1889882/1000000)`.

So the prior committed interval `[sqrt(6),4]` for the twisted pair is
sharpened to `[3.571652..., 4]` (conditional), and the new lower endpoint
equals the **asymptotic monomial subrank** `Q~_M(T)` exactly: the
improvement is saturated by monomial boxes.

### 4.4 Theorem 3 — exact power identity and `T(G_1)`/`P4` bracket

**Theorem 3 (exact, unconditional).** For every tensor `S` and every
integer `k ≥ 1`: `Q~(S^{⊗k}) = Q~(S)^k`, and likewise
`Q~_M(S^{⊗k}) = Q~_M(S)^k`.

*Proof.* `Q` is supermultiplicative: `Q(S^{⊗(j+l)}) ≥ Q(S^{⊗j}) Q(S^{⊗l})`
(if `<r> ≤ S^{⊗j}` and `<s> ≤ S^{⊗l}` then `<rs> ≤ S^{⊗(j+l)}`). Hence
`a_n = log Q(S^{⊗n})` is superadditive and Fekete gives
`L = lim_n a_n/n = sup_n a_n/n`, so `Q~(S) = exp(L)`. Then
`Q~(S^{⊗k}) = lim_n Q(S^{⊗kn})^{1/n} = lim_n exp(k a_{kn}/(kn)) = exp(kL)
= Q~(S)^k`. ∎

*Moreover*, `Q~` is supermultiplicative in general, not multiplicative
(Section 5).

**Exact identifications** (own certificates):
- `T(G_1)^{⊗2} = T_trivial` under the Kronecker relabeling
  `l_1 ⊗ l_2 ↦ 2 l_1 + l_2`: support and all coefficients match.
- `H_1 H_3 P4 = 4 T(G_1)` with the unnormalised integer Hadamard (0-indexed
  parties/qubits 1 and 3; applying H on 0,2 gives a party permutation)
  `H = [[1,1],[1,-1]]`, `H^2 = 2I`; the 4-qubit path graph state is
  `P4 = Σ_x (-1)^{x_0x_1+x_1x_2+x_2x_3}|x>`.
- `T_alternating = (D_f ⊗ D_f ⊗ D_f ⊗ I) T_trivial` with
  `f(a)=(-1)^{a_1 a_2}` (the alternating cocycle is the `F_2`-coboundary
  `f(a)f(b)f(a+b)`).

**Consequence (conditional on Kleinberg).**

```
Q~(T(G_1)) = Q~(P4) = Q~(T_trivial)^{1/2} ∈ [3/2^{2/3}, 2] = [2^{H_2(1/3)}, 2].
```

Exact comparisons: `3/2^{2/3} > 6^{1/4}` because
`(3/2^{2/3})^{12} = 3^{12}/2^8 = 531441/256 > 216 = 6^3`; `> sqrt(2)`
because `3^6/2^4 = 729/16 > 8`; `< 2` because `27 < 32`. The lower
endpoint strictly improves the committed `6^{1/4}` (from `Q~(T) ≥ sqrt(6)`).
The numerical coincidence `3/2^{2/3} = Q~(W_3)` (Strassen 1991 Thm 6.7 via
VZ26 Sec. 1) is recorded as a value coincidence only; no structural
relation between `P4` and `W_3` is claimed. Exact `Q~(P4)=2` is **open**.

---

## 5. Universal spectral point audit (unconditional except where noted)

### 5.1 Asymptotic subrank `Q~` is not a universal spectral point

`Q~` satisfies:
- restriction monotonicity: `S ≤ T ⇒ S^{⊗n} ≤ T^{⊗n} ⇒ Q(S^{⊗n}) ≤ Q(T^{⊗n}) ⇒ Q~(S) ≤ Q~(T)`;
- GL invariance (both directions of restriction);
- normalisation `Q~(<r>_k) = r`: `<r>_k^{⊗n} = <r^n>_k` up to relabeling, so
  `Q(<r>_k^{⊗n})=Q(<r^n>_k)=r^n`, hence `Q~(<r>_k)=r` (finite check `<2>_3^{⊗2}=<4>_3`);
- power multiplicativity `Q~(S^{⊗k}) = Q~(S)^k` (Theorem 3).

`Q~` **fails general multiplicativity**. Exact certificate:

- Rectangular matrix multiplication tensors satisfy
  `<2,2,2> = <2,1,1> ⊗ <1,2,1> ⊗ <1,1,2>` exactly (dims
  `(2,1,2),(2,2,1),(1,2,1+1)=(1,2,2)`; product dims `(4,4,4)`; entrywise
  equality with `M_2` under local label bijections).
- Each factor has a 1-dimensional leg, so no `<2>_3` restriction can exist
  (`Q = Q~ = 1`); support `2` and a rank-2 flattening give
  `R = R~ = 2` exactly.
- `Q~(M_2) = 4` (Strassen 1987/1988; CVZ; VZ26 Sec. 1). Hence
  `Q~(<2,2,2>) = 4 > 1 = 1·1·1`.
- Own exact integer verification of Strassen's 7-term decomposition gives
  `R(M_2) ≤ 7`, hence `R~(M_2) ≤ 7 < 8 = 2·2·2` (also non-multiplicative).

This matches VZ26 arXiv:2611.34664v1 Section 1, which records that
`R~` and `Q~` are not in the asymptotic spectrum for `k ≥ 3`, using the
same rectangular factorisation.

**Additivity** of `Q~` is **not settled here**: universal spectral points
are additive, so `Q~(T ⊕ S) = min_phi (phi(T)+phi(S)) ≥ Q~(T)+Q~(S)`
(superadditivity); no exact strict-superadditivity witness is certified.

### 5.2 Monomial subrank `Q_M` and `Q~_M` are not universal spectral points

- `Q_M` is normalised (`Q_M(<r>_k)=r`) but **fails restriction
  monotonicity and GL invariance**. Exact witness: `A_trivial` is
  GL-equivalent over `Q` to `<4>_3` (Walsh–Hadamard certificate
  `F^{⊗3} A_trivial = 16 <4>_3`, `F^2 = 4I`), so `<4>_3 ≤ A_trivial`, yet
  `Q_M(<4>_3) = 4 > 2 = Q_M(A_trivial)` (exhaustive n=1 box maxima;
  equivalently `tcsf(F_2^2)=2`).
- `Q_M` **fails multiplicativity**: `Q_M(K_4)=2` (exhaustive n=1) and
  `Q_M(K_4^{⊗2}) ≥ 5 > 4 = Q_M(K_4)^2` (exact `r=5` box subsets
  `[0,1,3,12,15], [0,3,6,12,15], [0,3,12,13,15], [0,3,10,12,15]`).
- `Q~_M` is normalised, supermultiplicative and power-multiplicative (so
  its limit exists), but inherits failure of monotonicity/GL invariance:
  conditionally `Q~_M(A_trivial) = 2^{2H_2(1/3)} < 4 = Q~_M(<4>_3)`, while
  `<4>_3 ≤ A_trivial`; the n=1 `Q_M` witness is unconditional.

### 5.3 Consequence for the tri-colored bound

`Q~` is the **minimum over all universal spectral points**, not a spectral
point itself. The tri-colored/Kleinberg construction is a monomial-box /
asymptotic-subrank lower bound; it proves
`phi(T) ≥ Q~(T) ≥ (729/16)^{1/3}` for every spectral point `phi` on
`T_trivial`/`T_pauli` (conditional), but it exhibits **no spectral point**,
**no separating functional** and **no geometric price**. Because
`Q~_M(T_trivial) = Q~_M(T_pauli)` and `Q_M(T_trivial^{⊗n}) =
Q_M(T_pauli^{⊗n})` for every `n`, the monomial/tri-colored method is blind
on the twisted pair.

**Class K scope.** Class `K` (cut ranks/gauge points; all CVZ lower
quantum functionals `E_theta` for every `theta ∈ P(B)` including crossing;
groupings; singleton Strassen support functionals over `C` per SDW26
Thm I.1; laminar/non-crossing upper quantum functionals where
maximal-rank flat per VZ26 Thm 1.9/6.8) is blind on every matched
all-cuts-flat pair. Exact log2-rank sums on the twisted pair
(ranks `[4,4,16,4,16,4,4]`, exponents `[2,2,4,2,4,2,2]`):
uniform over 7 bipartitions `18/7`; uniform over the three 2|2 cuts
`10/3`; uniform over the four singletons `2`. On `OA±`
(ranks `[4,16,16,4,16,4,4]`, exponents `[2,4,4,2,4,2,2]`):
`20/7` and `10/3`. Class `K` explicitly **excludes** crossing/non-laminar
upper quantum functionals (order-dependent, not spectral; committed
refutation `R17BALADV-12`/`R17SPEC2-03`) and exotic spectral points outside
the constructive classes (ALP26 Prop. 1.9 / Thm 3.22; no explicit values on
the declared pairs). Equal intervals do not imply spectral blindness; the
statement is scoped to the constructive class `K` and the matched
all-cuts-flat pairs.

---

## 6. Endpoint ledger, separator analysis, GP1–GP7

Updated ledger (`results.json: pair_ledger`, 8 rows):

| pair | arity | `Q~` | `R~` | separation condition | balcon effect |
|---|---|---|---|---|---|
| `Delta_4 / M_2` | 3 | `4 / 4` | `4 / 2^ω` | iff `ω>2` (open) | none |
| `Y_3 / U_3` | 3 | `3 / 3` | `3 / [3,3931/1000)` | iff `R~(U_3)>3` (open); `ω>2` sufficient | none |
| `OA_plus / OA_minus` | 4 | `[3,4] / [3,4]` | `16 / 16` | only via `Q~` inside `[3,4]` | none |
| `T_trivial / T_pauli` | 4 | `[(729/16)^{1/3},4] / [(729/16)^{1/3},4]` (conditional) | `16 / 16` | only via `Q~` inside `[(729/16)^{1/3},4]` | lower endpoint sharpened from `sqrt(6)`; identical both members |
| `T_rect / T_rect_conj` | 4 | `[4/3^{3/4},2]` both | `4 / 4` | impossible (conjugation invariance of `Delta`) | none |
| `T1_m / T2_m` | `m+3` | `2 / 2` | `[4·2^m, min(2^{ω+m},7·2^m)] / 4·2^m` | requires `R~(T1_m)>4·2^m` (implies `ω>2`; if `ω=2` equal) | none |
| `D_4 / Q_8` | 4 | `8 / 8` | `20 / 20` | impossible (exact LU equivalence) | none |
| `K_4` (single tensor) | 4 | `4` | `16` | `Delta(K_4)=[4,16]` exact | none |

**No separator verdict.** After the update no declared balanced matched-B
pair has provably disjoint `Q~` or `R~` intervals. In particular
`T_trivial` and `T_pauli` receive the same conditional interval and the
same `R~=16`; the tri-colored bound cannot separate them. Hence no
unconditional universal spectral-point separator and no GP1–GP7 price
separator is produced.

**Cross-pair threshold observation (general criterion, no declared-pair
match).** If a nonzero tensor `S` satisfies
`R~(S) < (729/16)^{1/3}`, then for every universal spectral point `phi`:
`phi(T_trivial) ≥ Q~(T_trivial) ≥ (729/16)^{1/3} > R~(S) ≥ phi(S)`, so
*every* spectral point separates `T_trivial` (and `T_pauli`) from `S`, and
the intervals are disjoint. Among the tensors appearing in the declared
endpoint ledger, the only one with `R~ < (729/16)^{1/3}` is
`Y_3 = Delta_3` (`R~=3`), which is 3-party dims 3 and is not a matched
partner of the 4-party twisted pair. No declared matched-B pair qualifies.

**GP1–GP7 scope.** The realization theorem (round17_realize Theorems 2–3)
is for 3-party tensors only; `T_trivial/T_pauli` are 4-party. The 3-party
criteria are untouched: `Delta_4/M_2` iff `ω>2`; `Y_3/U_3` iff
`R~(U_3)>3` (`ω>2` sufficient). No balanced or intrinsic geometric-price
separation advances; all such questions remain open.

---

## 7. Honest negatives and residual risks

1. **Conditional premiss.** All lower endpoints `(729/16)^{1/3}`,
   `Q~_M(T)`, `Q~(P4) ≥ 3/2^{2/3}` and `Q~_M(A_trivial)` depend on
   Kleinberg arXiv:1605.08416v1, independently reproduced in `round17_tcsf`
   and audited in `round17_tcsf_audit`; the bounds remain conditional on the
   cited external theorem. Without the premiss only the committed
   `[sqrt(6),4]` bounds and finite box certificates remain.
2. **Monomial vs coherent gap.** The improvement equals the asymptotic
   monomial subrank exactly; whether general (non-monomial) local maps
   push `Q~` above `(729/16)^{1/3}` or even to `4` is open. No coherent
   construction is given.
3. **No equality/exact claims.** We do not claim `Q~(T_trivial)` or
   `Q~(T_pauli)` equals `(729/16)^{1/3}`, `3.571...`, `4`, or each other.
4. **Additivity of `Q~`** is not settled (only superadditivity on direct
   sums).
5. **Finite certificates.** Bounded exact searches (node cap `10^6`;
   247 537 nodes observed) and `n≤2` boxes certify finite facts only and
   are never promoted to unbounded statements. The binomial limit is the
   standard entropy asymptotic with exact integer upper checks `n≤30`.
6. **Sources.** The 2016 Kleinberg note is an unrefereed arXiv note; several
   2026 preprints (VZ26, ALP26, BCFLN26, SDW26, AL26) are unrefereed.
   Only the Kleinberg abstract/PDF, KSS abstract and VZ26 HTML were
   fetched directly in this lane; other theorem numbers are cited from
   committed audited lanes.
7. **No priority claim** over any cited literature or committed lane.
8. **`concavity`.** Interpreted as conciseness; if a different invariant
   was intended it is not computed here.

---

## 8. Sources with exact versions, URLs, theorem numbers

1. **R. Kleinberg**, *A nearly tight upper bound on tri-colored sum-free
   sets in characteristic 2*, arXiv:1605.08416v1 (26 May 2016),
   <https://arxiv.org/abs/1605.08416>. Used: Definition 1 (tri-colored
   sum-free set), Definition 2 (perfectly matched sequence), Theorem 1
   (`|T| ≤ 3 dim L_{m,d}`, `p=2`: `< 6 C(m, floor(m/3))`), Section 3
   lower bound (`> C(m,floor(m/3))·2^{-sqrt(16m/3)}`, abstract; Theorem 2
   quotes Elkin 2011). Premiss of all conditional claims; sibling lane
   `round17_tcsf` audits. Unrefereed arXiv note.
2. **R. Kleinberg, W. Sawin, D. Speyer**, *The Growth Rate of Tri-Colored
   Sum-Free Sets*, arXiv:1607.00047v3 (6 Jul 2018), Discrete Analysis
   2018:12, DOI 10.19086/da.3734, <https://arxiv.org/abs/1607.00047>.
   Used: context only (odd-characteristic `C_q^n` rate
   `theta = min_{rho>0}(1+rho+...+rho^{q-1})rho^{-(q-1)/3}`).
3. **J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026), <https://arxiv.org/abs/2611.34664>.
   Used: Section 1 (definitions of `R~`, `Q~` as limits; non-multiplicativity
   of `R~`,`Q~` via `<2,2,2>=<2,1,1>⊗<1,2,1>⊗<1,1,2>`, `Q~(<2,2,2>)=4`,
   `R~(<2,1,1>)=2`, `Q~(<2,1,1>)=1`; `Q~(W)=3·2^{-2/3}`);
   Theorem 1.1/3.1 (interval `[Q~,R~]`); Theorem 1.9/6.8 (laminar upper
   quantum functionals are spectral).
4. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996.
   Used: Theorem 1.1; Proposition 1.6; Example 1.4; Remark 1.7;
   Theorem 3.30/Corollary 3.31; Corollary 5.7; Definition 4.1;
   Theorem 4.4/Corollary 4.5.
5. **M. Christandl, P. Vrana, J. Zuiddam**, *Asymptotic tensor rank of
   graph tensors: beyond matrix multiplication*, arXiv:1609.07476v2
   (10 Sep 2019), J. comput. complex. 28 (2019) 57–111. Used: Definition
   1.1.1; Example 1.1.21/Eq.(4); Theorem 1.1.37; Question 1.3.2.
6. **P. Vrana, M. Christandl**, *Entanglement distillation from
   Greenberger–Horne–Zeilinger shares*, arXiv:1603.03964v2 (30 Mar 2016),
   Commun. Math. Phys. 352(2) (2017) 621–627. Used: Theorem 1 (restated as
   CVZ_GRAPH Theorem 1.1.37).
7. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152, DOI 10.1515/crll.1988.384.102. Used:
   Theorem 3.8; Eq. (3.10); (1.3) `2^ω = R~(<2,2,2>)`; Corollaries
   6.7–6.8 (`[4,2^ω]` at `M_2`).
8. **V. Strassen**, *Gaussian elimination is not optimal*, Numer. Math. 13
   (1969) 354–356, DOI 10.1007/BF02165411. Used: 7-term decomposition
   `R(M_2)≤7`.
9. **V. Strassen**, *Degeneration and complexity of bilinear maps: some
   asymptotic spectra*, J. Reine Angew. Math. 413 (1991) 127–180. Used:
   Theorem 6.7 (`Q~(W_3)=3·2^{-2/3}`), quoted via VZ26 Section 1.
10. **M. Christandl, F. Gesmundo, J. Zuiddam**, *A gap in the subrank of
    tensors*, arXiv:2212.01668v2 (24 Nov 2023), SIAM J. Applied Alg. Geom.
    7(4) (2023) 742–767. Used: `Q~(W_n)=2^{h(1/n)}`, `Q~(W_4)=4/3^{3/4}`.
11. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
    tensors*, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026. Used:
    Proposition 1.9/Theorem 3.22 (exotic spectral points, no explicit
    values).
12. **A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**,
    *On quantum functionals for higher-order tensors*, arXiv:2604.18283v2
    (18 Sep 2026). Used: Theorem 3.1, Theorem 3.14, Claim D.3/Remark D.4,
    Definition 4.1 (`T_lq`).
13. **K. Sakabe, M. L. Doğan, M. Walter**, *Strassen's support functionals
    coincide with the quantum functionals*, arXiv:2601.21553v2
    (2 Oct 2026), FOCS 2026. Used: Theorem I.1 (singleton leg weightings).
14. **J. Alman, B. Li**, arXiv:2605.21738v2, CCC 2026 LIPIcs vol 383.
    Used: Theorems 1.2–1.3 (`R~(U_3) ∈ [3, 3.931)`; `R~(cw_2)=3 ⇒ ω=2`).
15. **Y. Shitov**, *A counterexample to Strassen's direct sum conjecture*,
    Acta Math. 223 (2019) 1–12. Used: `R(M_2)=7` context.
16. **Committed Round-17 lanes used as data/text only (no imports):**
    `round17_oa_subrank`, `round17_endpoint_exact`, `round17_k4_subrank`,
    `round17_fourparty_nonflat`, `round17_interval_subrank`,
    `round17_balanced_adv`, `round17_spec_adv`, `round17_realize`,
    `round17_fourparty`, `round17_cw`, `round17_isospectral`,
    `round17_exotic_regularized`, `round17_wave8_audit`.

---

## 9. Open ledger

1. `ω > 2` (`Delta_4/M_2`; GP1–GP7 iff `ω>2`).
2. `R~(U_3) > 3` and the converse implication from `ω>2`.
3. Exact `Q~(T_trivial)`, `Q~(T_pauli)` in `[(729/16)^{1/3}, 4]`, and
   whether they are equal; whether the exact value equals the monomial
   endpoint or `4`.
4. The monomial-vs-coherent gap between `(729/16)^{1/3}` and `4`.
5. Exact `Q~(OA_plus)`, `Q~(OA_minus)` in `[3,4]` and equality.
6. Exact `Q~(T_rect)` in `[4/3^{3/4},2]` (though `Delta` is equal by
   conjugation).
7. `R~(T1_m)` in `[4·2^m, min(2^{ω+m},7·2^m)]` and the converse
   `ω>2 ⇒ R~(T1_m)>4·2^m`.
8. Exotic spectral points (ALP26) with explicit values on declared pairs;
   non-coordinate local transformations beyond monomial boxes.
9. Independent audit resolution of the tri-colored/Kleinberg premiss by
   sibling lane `round17_tcsf`.

---

## 10. Deterministic reproduction and test coverage

`python3 -m experiments.round17_balcon.run_all` writes
`data/results.json` (canonical sorted JSON; strings/ints/bools only) and
`manifest.json` (SHA-256 of `results.json` and all six owned paths plus
`tests/test_round17_balcon.py`). `tests/test_round17_balcon.py` checks:
- schema/prefix/owner/round and manifest hashes against committed files;
- deterministic rebuild equality with the committed `results.json`;
- the 15-claim ledger (9 columns, allowed statuses, prefix/owner/round);
- no float / RNG / clock / numpy / scipy / sibling import in lane modules
  and no `Fraction(` text in the results JSON;
- the 15 checks (`summary.all_checks_passed`), including independent
  recomputation of master-table profiles/flags, n=1 and n=2 monomial boxes
  and the exhaustive `N=16, r=7` zero-solution search, cluster/square/
  alternating certificates, exact radical brackets, the rectangular
  factorisation and Strassen 7-term certificates, the `Q_M`/`Q~_M`
  non-monotonicity witnesses, the updated endpoint ledger and class `K`
  log2 rank sums, sources and open ledger.

Bounded exact computations are finite certificates only and never promote
a finite check to an asymptotic theorem; every asymptotic claim is either
proved symbolically in these notes or cited with exact version/theorem
number, and Kleinberg-dependent bounds remain explicitly conditional on the cited
external theorem, independently reproduced in `round17_tcsf` and audited in
`round17_tcsf_audit`.

- Field semantics (audit D8): `balanced_gram_scalars` stores `norm_sq/d` for every row; it is an actual scalar Gram eigenvalue only when `balanced=true` (the separate balanced flag is authoritative). For non-balanced rows (`W_3`, `W_4`) the actual singleton Grams are not scalar.
