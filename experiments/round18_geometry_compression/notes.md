# Round-18 Wave-1 lane `round18_geometry_compression` — simultaneous tensor compression, slice-space geometry, low-rank slice loci, matroid contractions and regularized slice invariants

Owner: `round18-geometry-compression` · round 18 · claim prefix `R18COMP-` ·
directory `experiments/round18_geometry_compression/` · test file
`tests/test_round18_geometry_compression.py`.

Commands:

```bash
python3 -m experiments.round18_geometry_compression.run_all
python3 -m pytest -q tests/test_round18_geometry_compression.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` over
`Q`, and modular arithmetic over the declared finite prime fields `GF(3)`,
`GF(5)`, `GF(7)`. There is **no floating point, no randomness, no wall clock
and no sibling-lane import** anywhere in `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`. Bounded finite computations have
declared caps and certify finite facts only; no finite search is promoted to an
unbounded or asymptotic theorem. Committed sibling lanes are read as text only
and never imported or edited.

**Startup web-search / fetch verification.** Executed before any lane file was
edited. `web_search` response ids: **`my0s2c9hkvzrrr`** (Strassen / matrix
multiplication subrank, CVZ, matroid contraction queries), **`my0s2y20ye81kf`**
(Wigderson–Zuiddam survey metadata), **`my0s3ih64byt2n`** (Strassen 1987
bibliographic metadata). `fetch_content` response ids: **`my0s2rkknq2x5x`**
(CVZ arXiv abstract), **`my0s3bxgol8mo4`** (CVZ HTML full text),
**`my0s2to0a96hjv`** (Henselman-Petrusek matroid notes), **`my0s31vtnk9f8t`**
(Wigderson–Zuiddam survey PDF). One mis-fetch **`my0s2fuqisiayo`**
(arXiv:2204.02733, an unrelated photovoltaic paper) was recorded and not used.
Exact URLs, versions, theorem numbers and DOIs are in Section 9.

Status labels: **proved** (symbolic proof and/or exact certificates in this
lane), **independently reproduced** (named external theorem with exact version
/ theorem number and exact in-lane certificate), **conjectural/open**,
**refuted** (not used). No priority over Strassen / CVZ / Wigderson–Zuiddam /
Henselman-Petrusek / Oxley or committed sibling lanes is claimed.

---

## 0. Short verdict

1. **Exact Pauli slice-space compression (Theorem 1).** The A-slice space
   `W_pauli = span{M_a}` of the twisted group-algebra tensor
   `A_pauli = sum_{a,b in F_2^2} (-1)^{a1 b2} |a,b,a^b>` (equivalently the
   diagonal-slice space of the four-party copied-output tensor `T_pauli`) is
   4-dimensional and over `Q` is conjugated by an explicit matrix `P`
   (`det P = -4`) to `I_2 (x) M_2(Q)`:
   `P^{-1} M_a P = I_2 (x) rho_a`. Symbolic `Z`-polynomial identities on
   `B(c) = I_2 (x) X(c)` give `det B(c) = (c0^2-c1^2-c2^2+c3^2)^2`, all 16
   `3 x 3` minors divisible by `det X` (8 nonzero), and four cross-block
   `2 x 2` minors equal to `X_ab^2`. Hence every nonzero element of `W_pauli`
   has rank **2 or 4**; `minrank(W_pauli) = 2`, `maxrank = 4`, and there are no
   rank-one or rank-three elements.
2. **No rank-three diagonal compression (Theorem 2).** Over any field of
   characteristic `!= 2`, for any rank-3 linear maps `P,Q: k^4 -> k^3`, the
   image `P W_std Q^T` contains no 3-dimensional subspace spanned by three
   rank-one matrices with both left factors and right factors linearly
   independent; in particular no subspace left-right equivalent to
   `D_3 = span{E_11, E_22, E_33}`. The symbolic proof is a complete case
   analysis on the kernel/image geometry of `P,Q`; an independent exhaustive
   `GF(3)` check covers all 1600 projective classes of rank-3 pairs
   (`dim histogram {3:64, 4:1536}`, maximum diagonal batch histogram
   `{0:576, 1:768, 2:256}`, `D_3`-classes = **0**).
3. **Resolution of `Q(T_pauli)` (Theorem 3).** The exact certified coordinate
   box `A=[0,1], B=[0,2], C=[0,3], D=[0,3]` contains the matching terms
   `(0,0,0,0)` and `(1,2,3,3)` with coefficients `+1`, giving
   `<2>_4 <= T_pauli`. Conversely, `<3>_4 <= T_pauli` would force all four
   local maps to have rank 3 (flattening ranks `4,4,4,4` vs `3,3,3,3`), and
   projecting the resulting 3-dimensional A-slice space of `<3>_4` onto the
   copied leg would place `D_3` inside `P W_pauli Q^T` (forcing rank-3 `P,Q`
   because `D_3` contains rank-3 matrices), contradicting Theorem 2. Hence **`Q(T_pauli) = 2` exactly over `C` (also `Q` and every
   `GF(p)`, `p != 2`)**, repairing the committed sibling open bracket `[2,3]`
   (`R17K4-08`, read as text only). This is a single-copy statement; the
   asymptotic interval of `Q~(T_pauli)` is unchanged.
4. **Sharp finite `GF(3)` classification of compression images (Theorem 4).**
   Modulo left `GL_3` on `P` and on `Q`, rank-3 pairs are classified by kernel
   lines in `P^3(F_3)` (40 lines each, 1600 classes); exact enumeration records
   image dimensions, rank-one batches, and evaluation-matroid loop /
   parallel-class histograms. A rational negative control shows that a
   4-dimensional image can contain three linearly independent rank-one
   matrices while having left-factor rank 2, so the diagonal condition
   genuinely needs independence on both sides.
5. **Rank loci and local-to-global minor incidence (Theorems 5–6).** Exact
   `GF(3)`, `GF(5)`, `GF(7)` rank distributions match closed forms: for
   `W_pauli`/`W_std`, `#rank0=1`, `#rank2=(p-1)(p+1)^2`,
   `#rank4=p^4-1-(p-1)(p+1)^2`; for `W_triv`/`W_alt`, `C(4,k)(p-1)^k`; for
   `D_3`, `C(3,k)(p-1)^k`; for `D_4`, `C(4,k)(p-1)^k`. The local-to-global
   `2 x 2` minor constraint system (rank-`<=1` locus) has `0` nonzero global
   sections on `W_pauli`/`W_std` over `GF(3),GF(5)`, versus `4(p-1)` on
   `W_triv`/`W_alt` and `3(p-1)` on `D_3`. The pulled-back quadratic form
   system has rank `10/10` for Pauli versus `6/10` for trivial at `GF(3)`.
6. **Matroid contractions from slice families (Theorem 7).** The evaluation
   matroid `M_eval(W)` on matrix cells is represented by coordinate
   functionals `f_ij in W^*`; for a cell set `D`, the slice hyperplane
   `W_D = {X in W : X_e = 0 for e in D}` represents the contraction
   `M_eval(W)/D` on the remaining cells. Verified exhaustively on 8-cell
   ground sets (`6561` disjoint `(D,X)` pairs each for `W_std` and `W_triv`)
   and a 6-cell ground set for `D_3` (`729` pairs). Catalogue types:
   `W_pauli` natural = 4 classes of size 4, no loops; `W_triv` natural =
   same; `W_alt` natural = same; `W_std` = 8 loops + 4 classes of size 2;
   `D_4` diagonal = 12 loops + 4 classes of size 1; `D_3` = 6 loops + 3
   classes of size 1. The evaluation matroid is therefore **not** left-right
   GL invariant (explicit counterexample `W_pauli` natural vs `W_std`).
   Rank generating polynomials `R(x,y) = (1+y)^loops prod_j (x + sum_{s=1}^{m_j}
   C(m_j,s) y^{s-1})` are exact and verified against brute force on small models.
   Over `GF(3)`, all **212 subspaces of `M_2(F_3)`** (`1+40+130+40+1`) are
   classified by dimension, minrank/maxrank, dual invariants, evaluation
   matroid type and rank-1/rank-2 element counts; the trace-orthogonal
   complement involution holds on all 211 nonzero subspaces.
7. **Regularized slice invariant, duality and a no-go (Theorems 8–10).**
   `minrank`/`maxrank` table over `Q`: `W_pauli 2/4`, `W_triv 1/4`,
   `W_alt 1/4`, `W_std 2/4`, `D_3 1/3`, `D_4 1/4`, with exact witnesses.
   Trace-orthogonal complements have dimension `16 - dim W` in `M_4`
   (`12` for the 4-dimensional slice spaces; `6` for `D_3^perp` in `M_3`) and
   explicit rank-one and full-rank witnesses. The annihilator lemma
   `W_A(T)^perp = {Phi in (B (x) C)^* : Phi(T) = 0 in A}` gives dimension
   `dim(B)dim(C) - rank(flattening_A(T))` (`12` for `A_triv` and `A_pauli`).
   The regularized invariant `nu(T) = lim_n minrank(W_A(T^{x n}))^{1/n}` takes
   exact values **`nu(A_triv)=1`** and **`nu(A_pauli)=2`** (proved via
   `W_std^{x2} = I_4 (x) M_4` and Fourier-diagonal `W_triv^{x2}`).
   `A_triv` and `A_pauli` have identical flattening ranks `[4,4,4]` and both
   have `Q~ = 4` (the latter independently reproduced from Strassen 1987 via
   Wigderson–Zuiddam Theorem 4.22, with exact rational local GL certificates:
   `A_pauli ~ MM_2`, `A_triv ~ <4>_3`), yet they are not locally
   GL-equivalent (minrank 1 vs 2).
   **Honest negative:** `minrank` is not a universal spectral point — it
   fails normalization (`D_r` has minrank 1 `!= r`) and restriction
   monotonicity (exact `S <= T` with slice minrank `1 -> 3`). Hence it yields
   no `Q~`/`R~` bound; no new spectral point, no endpoint separator and no new
   asymptotic value is obtained. All committed sibling intervals and honest
   negatives are preserved. `A_triv`/`A_pauli` are both balanced (singleton
   Gram matrices `4I_4`, flat profile `[4,4,4]`) and do form a balanced
   matched pair; the equal `Q~=4`/different-minrank phenomenon shows minrank
   is not a spectral/monotone invariant, not a balanced-pair counterexample.

---

## 1. Definitions, fields, hypotheses and caps

- `G = F_2^2`, labels `0..3`, addition XOR, bits `(x1,x2)=((x>>1)&1,x&1)`.
- `omega(a,b) = (-1)^{a1 b2}` (Pauli cocycle); `omega_alt(a,b) =
  (-1)^{a1 b2 + a2 b1}` (alternating; coboundary, Section 2.3).
- Four-party copied-output tensors:
  `T_pauli = sum_{a,b} omega(a,b)|a,b,a^b,a^b>`,
  `T_trivial = sum_{a,b}|a,b,a^b,a^b>`,
  `T_alternating = sum_{a,b} omega_alt(a,b)|a,b,a^b,a^b>`.
- Three-party algebra tensors:
  `A_kind = sum_{a,b} omega_kind(a,b)|a,b,a^b>` (dims `4,4,4`), and
  `MM_2 = sum_{i,j,k in {0,1}} |(i,j),(j,k),(i,k)>` (Strassen's 2x2 matrix
  multiplication tensor, labels `2i+j`).
- Restriction `S <= T`: `S = (A_1 (x) ... (x) A_k) T` for linear maps `A_i`
  (CVZ arXiv:1709.07851v3 Section 1.1); `<r>_k = sum_{j=1}^r e_j^{(x) k}`.
  `Q(T)=max{r: <r>_k <= T}`, `Q~(T)=lim_n Q(T^{x n})^{1/n}`;
  `R, R~` similarly; `Q~=min` and `R~=max` over universal spectral points
  (CVZ Proposition 1.6, restating Strassen).
- **Slice space.** For a 3-party tensor `T in A (x) B (x) C`, the A-slice
  space is `W_A(T) = span{ (alpha (x) id (x) id)T : alpha in A^* } subset B (x)
  C`. With basis labels `B=(b), C=(c)` it is a subspace of `M_4`; the matrices
  `M_a` of `A_pauli` have `(M_a)_{b,c} = omega(a,b) delta_{c,a^b}`. For the
  4-party `T_pauli`, fixing party A and identifying the copied `C,D` legs on
  the diagonal `|c>_C|c>_D` gives the same matrices; this diagonal
  identification is a declared convention of the lane.
- **Rank invariants of a matrix space:** `minrank(W) = min{rank X : 0 != X in
  W}`, `maxrank(W) = max{rank X : X in W}`;
  `W^perp = {Y : tr(XY)=0 for all X in W}` under the trace pairing.
- **Evaluation matroid (coordinate-dependent):** ground set `E = {(i,j)}` of
  matrix cells; vector representation `f_ij in W^*`, `f_ij(X) = X_ij`.
  Contraction by `D subset E`: `M_eval(W)/D` represented on `E\D` by the
  restrictions of `f_e` to the slice hyperplane `W_D = {X in W : X_e = 0 for
  all e in D}` (Henselman-Petrusek Definition 17 / Theorem 12).
- **Fields:** exact `Q` certificates (`int`, `Fraction`), `GF(3)`, `GF(5)`,
  `GF(7)` finite linear algebra; asymptotic/spectral statements over `C` via
  cited primary theorems. All rational division is in `Fraction`; no float is
  constructed anywhere.
- **Caps** (`results.json parameters.caps`): GF(3) compression classes 1600
  (40 kernel lines per side); GF(3) `M_2` nonzero subspaces 211 (total 212);
  rank distributions over `p in {3,5,7}`; minor constraint systems over
  `p in {3,5}`; contraction identity `6561` disjoint `(D,X)` pairs on 8-cell
  ground sets (`729` on the 6-cell D3 ground set); rational negative control
  grid `9^4 = 6561` coefficient tuples; 6 evaluation-matroid catalogue spaces;
  2 rank-generating brute-force models. Bounded checks certify finite facts
  only.

---

## 2. Slice spaces, Wedderburn compression and rank spectra

### 2.1 The Pauli slice space and its rational compression (Theorem 1)

Let `M_a` be the A-slice matrices of `A_pauli`: rows `b`, columns `c=a^b`,
entry `omega(a,b) = +-1`. The four matrices are supported on four disjoint
perfect matchings of the `4 x 4` matrix (`(b,c)` determines `a=b^c`), hence
are linearly independent and each has rank 4.

Define

```
P = [[1, 0, 0, 1],
     [1, 0, 0,-1],
     [0, 1, 1, 0],
     [0,-1, 1, 0]]
```

with columns `v=(1,1,0,0)`, `w=(0,0,1,-1)`, `w'=(0,0,1,1)`, `v'=(1,-1,0,0)`.
Exact rational arithmetic gives `det P = -4` and

```
P^{-1} M_a P = I_2 (x) rho_a,
rho_0 = I_2, rho_1 = diag(1,-1),
rho_2 = [[0,1],[1,0]], rho_3 = [[0,-1],[1,0]].
```

Since `det P = -4` is nonzero over `Q` and over every field of characteristic
`!= 2`, `W_pauli` is left-right equivalent to `I_2 (x) M_2(k)` over those
fields. This is the precise meaning of "the T_pauli slice space is equivalent
to `M_2 (x) I_2`".

**Rank spectrum (Theorem 1).** Write a general element of
`I_2 (x) M_2(k)` as `B(c) = I_2 (x) X(c)` with

```
X(c) = [[c0+c1, c2-c3],
        [c2+c3, c0-c1]].
```

Exact `Z`-polynomial arithmetic verifies:

- `det X = c0^2 - c1^2 - c2^2 + c3^2`;
- `det B(c) = det(X)^2` (computed as a `4 x 4` permutation determinant);
- every one of the 16 `3 x 3` minors of `B(c)` is a polynomial multiple of
  `det X` (8 are nonzero; exact polynomial division checked);
- for each `a,b in {0,1}`, the `2 x 2` minor on rows `{a, 2+a}` and columns
  `{b, 2+b}` equals `X_{ab}^2`.

Consequences: if `X(c) != 0`, some entry `X_{ab} != 0`, hence that `2 x 2`
minor is nonzero and `rank B(c) >= 2`. If `det X = 0`, all `3 x 3` minors
vanish, so `rank B(c) <= 2` and therefore `rank B(c) = 2`. If `det X != 0`,
`det B(c) = det(X)^2 != 0`, so `rank B(c) = 4`. Thus nonzero elements have
rank exactly `2` or `4`: **no rank-one or rank-three element exists**;
`minrank(W_pauli) = maxrank` are `2` and `4`.

### 2.2 The trivial slice space: Fourier diagonalisation (Theorem 1b)

For `T_trivial`, the slice matrices `P_a` are permutation matrices
`(P_a)_{b, a^b} = 1`. With `H_2 = [[1,1],[1,-1]]` and `F = H_2 (x) H_2`
over `Q`, exact computation gives `F P_a F^{-1}` diagonal for every `a`.
Hence `W_triv` is conjugate to the diagonal algebra `D_4` of all diagonal
`4 x 4` matrices: ranks `1,2,3,4` all occur (rank `k` for diagonal entries
with exactly `k` nonzeros), `minrank(W_triv)=1`, `maxrank=4`. An explicit
rank-one element `F^{-1} E_{00} F` is verified to lie in `W_triv` with rank 1.
Thus the noncommutative Pauli deformation changes the slice-space rank
spectrum from `{0,1,2,3,4}` to `{0,2,4}`.

### 2.3 The alternating slice space

With `q_alt(a,b)=a1b2+a2b1` and `s(a)=(-1)^{a1 a2}` one has the `F_2`
coboundary identity `q_alt(a,b)=f(a)+f(b)+f(a^b)` for `f(a)=a1 a2` (checked in
the committed sibling `round17_pauli`; here we verify the resulting matrix
identity). Exact computation gives `M_a^alt = s(a) D P_a D` with
`D = diag(s(0),...,s(3))`, hence `W_alt = D W_triv D`; it is left-right
equivalent to `W_triv`, with `minrank 1`, `maxrank 4`, and ranks `1..4`
present. This is a slice-space statement; no new four-party local-GL claim is
made beyond the committed sibling LU analysis.

---

## 3. The rank-three diagonal compression obstruction (Theorem 2)

**Theorem 2.** Let `k` be a field with `char(k) != 2` and let
`W_std = {I_2 (x) X : X in M_2(k)} subset M_4(k)`. For any linear maps
`P,Q : k^4 -> k^3` of rank 3, the image `P W_std Q^T subset M_3(k)` does not
contain a 3-dimensional subspace spanned by three rank-one matrices
`u_i v_i^T` (`i=1,2,3`) with both `{u_1,u_2,u_3}` and `{v_1,v_2,v_3}`
linearly independent. In particular it contains no subspace left-right
equivalent to `D_3 = span{E_11,E_22,E_33}`. By Theorem 1 the same holds for
`W_pauli` over `Q` and every `GF(p)`, `p != 2`.

**Proof.** Recall from Theorem 1 that every nonzero element of `W_std` is
`X = I_2 (x) x` with `rank x in {1,2}`, hence `rank X = 2 rank x in {2,4}`.
Assume for contradiction that `D_3 subset P W_std Q^T` (after absorbing
left/right `GL_3` changes of the target into `P,Q`; left-right equivalence
preserves the hypotheses and the conclusion). Then there exist
`X_1, X_2, X_3 in W_std` with `P X_i Q^T = E_ii`. Write `K = ker P` (a line
in `k^4`), `H = im Q^T` (a 3-space), and `L_i = P^{-1}(span e_i)` (a 2-space
containing `K`). Then `X_i(H)` maps under `P` onto `span e_i`; in particular
`X_i(H)` is not contained in `K`, `dim X_i(H) <= dim L_i = 2`, and `X_i`
cannot have rank 4 (an invertible `X_i` would send the 3-space `H` to a
3-space not contained in the 2-space `L_i`). Hence `rank X_i = 2` and
`X_i = I_2 (x) x_i` with `x_i = a_i phi_i^T` rank one (`a_i in k^2`,
`phi_i in (k^2)^*`). Its kernel is `N_i = k^2 (x) ker phi_i` (a 2-space) and
its image is `B_i = k^2 (x) a_i` (a 2-space). Notice that two such 2-spaces
`k^2 (x) a`, `k^2 (x) a'` either coincide (`a` parallel `a'`) or intersect
trivially (`k^2 (x) (a cap a') = 0`).

For each `i`, `dim X_i(H) = dim H - dim(H cap N_i) <= 2`, so
`dim(H cap N_i) >= 1`. Put

- Case A: `dim(H cap N_i) = 2`, i.e. `N_i subset H` (then `dim X_i(H) = 1`);
- Case B: `dim(H cap N_i) = 1` (then `dim X_i(H) = 2`, so `X_i(H) = L_i`,
  and `B_i = L_i = P^{-1}(span e_i)` contains `K`).

**At most one Case B index.** If `i != j` are both Case B, then
`B_i = L_i` and `B_j = L_j`. The 2-spaces `L_i = P^{-1}(span e_i)` and
`L_j = P^{-1}(span e_j)` intersect exactly in `P^{-1}(0) = K` (a line).
However two special 2-spaces `B_i = k^2 (x) a_i`, `B_j = k^2 (x) a_j`
intersect either in dimension 2 (if parallel) or in dimension 0, never in a
line. Contradiction. (This argument also shows a single Case B index can only
occur when `k^2 (x) a_i = L_i`; it is used below.)

Since there are three indices, at least two are Case A. If `i` and `j` are
both Case A with distinct kernel lines `ker phi_i != ker phi_j`, then
`N_i + N_j = k^2 (x) k^2 = k^4` would have to be contained in the 3-space
`H`, impossible. Hence all Case A indices share a common line
`L' = ker phi_i` and a common 2-space `N = k^2 (x) L' subset H`. Write
`H = N + span{h_0}` with `h_0 = w (x) z_0` where `z_0` is a complement of
`L'` and `w in k^2` (`w != 0` since `H` is 3-dimensional). For a Case A index
`i`, `X_i` vanishes on `N` and maps `h_0` to `w (x) x_i(z_0)` (up to a
nonzero scalar), so `X_i(H) = span{w (x) a_i}` and
`P(w (x) a_i) = span{e_i}`.

Now consider the third index `k`.

- If all three are Case A: the three lines `w (x) a_1, w (x) a_2, w (x) a_3`
  lie in the 2-dimensional space `w (x) k^2`, so their `P`-images cannot be
  three linearly independent lines `span e_1, span e_2, span e_3`.
- If `k` is Case A with the common `L'`: same contradiction (all three images
  in `P(w (x) k^2)`, dimension at most 2). If `k` is Case A with a different
  line, then `N_k + N = k^4 subset H`, impossible.
- Therefore `k` must be the unique Case B index (with a different kernel of
  `phi_k`). In particular the three lines `a_i, a_j, a_k` in `k^2` are
  pairwise nonparallel: `a_i, a_j` are nonparallel because
  `P(w (x) a_i) = span e_i` and `P(w (x) a_j) = span e_j` are distinct lines;
  and `a_k` is nonparallel to `a_i` because `B_k = k^2 (x) a_k = L_k` has
  `P(B_k) = span e_k`, so if `a_i` were parallel to `a_k` then
  `w (x) a_i in B_k` would give `span e_i = P(w (x) a_i) subset span e_k`,
  impossible (`i != k`). Hence `a_i, a_j` form a basis of `k^2` and
  `a_k = alpha a_i + beta a_j` with `alpha, beta != 0`.

  Now `w (x) a_k = alpha w (x) a_i + beta w (x) a_j in B_k`, so its `P`-image
  must lie in `P(B_k) = span e_k`. On the other hand exact linearity gives
  `P(w (x) a_k) = alpha P(w (x) a_i) + beta P(w (x) a_j)`, a nonzero linear
  combination of the independent vectors in `span e_i` and `span e_j`, which
  is not in `span e_k`. Contradiction. `square`

The proof uses only `rank X_i in {2,4}`, the kernel/image structure of
`I_2 (x) x_i`, and the `k^2` line geometry; it is independent of the field
except for `char != 2` (needed for `det P = -4` to identify `W_pauli` with
`W_std`). Notice that a weaker property — "the image contains three linearly
independent rank-one matrices" — is **not** enough: the rational negative
control of Section 3.2 has image dimension 4 with three independent rank-one
matrices whose left factors have rank 2.

### 3.1 Exhaustive GF(3) classification (Theorem 4)

Over `GF(3)`, `P` (a `3 x 4` rank-3 matrix) is determined up to left `GL_3` by
its kernel line in `F_3^4` (40 projective lines); `Q` is likewise determined
by its kernel line (equivalently by the 3-subspace `im Q^T`). The
left-right-equivalence property "the image contains a `D_3`-type 3-space" is
invariant under `P -> A P`, `Q -> B Q` (`A,B in GL_3`), so checking all 1600
projective line pairs is exhaustive for rank-3 `(P,Q)` over `GF(3)`. Exact
enumeration gives (results.json `compression.gf3_exhaustive_classification`):

| quantity | value |
|---|---:|
| kernel lines in `P^3(F_3)` | 40 |
| rank-3 pair classes checked | 1600 |
| image dimension 3 / 4 | 64 / 1536 |
| max independent diagonal-type rank-one batch 0 / 1 / 2 | 576 / 768 / 256 |
| classes containing a `D_3`-type 3-space | **0** |

Also verified: `M_a P = P B_a` mod 3 and `det P = -4 = 2 mod 3 != 0`; image
evaluation-matroid loop and parallel-class histograms are recorded in
`matroids.gf3_compression_image_matroid_stats`. This is a finite bounded
certificate over `GF(3)` only, corroborating the general symbolic Theorem 2.

### 3.2 Rational negative control

With `P = [[1,2,-1,2],[1,-1,2,-2],[1,2,0,1]]` and
`Q = [[-2,0,-1,-1],[-2,0,-2,-2],[0,0,-1,1]]` (both rank 3 over `Q`), exact
computation over the declared coefficient grid `{-4,...,4}^4` (`9^4 = 6561`
tuples) finds `dim(P W_std Q^T) = 4` and three linearly independent rank-one
matrices in the image, but their left factors have rank 2 and right factors
rank 2, so no `D_3`-type 3-space is present. This shows the exact hypothesis
in Theorem 2 cannot be weakened to "three independent rank-one matrices".

---

## 4. Exact single-copy subrank `Q(T_pauli) = 2` (Theorem 3)

**Lower bound.** The coordinate box `A=[0,1]`, `B=[0,2]`, `C=[0,3]`,
`D=[0,3]` (labels in `F_2^2`) contains exactly the support terms
`(a,b,a^b,a^b)` with `a in {0,1}`, `b in {0,2}`, `a^b in {0,3}`:
`(0,0,0,0)` with coefficient `omega(0,0)=+1` and `(1,2,3,3)` with coefficient
`omega(1,2)=+1`. Each party projection has size 2, so the selected terms form
a matching; the coordinate selection maps with party-0 scaling `1/1` give
exactly `<2>_4`. Verified exactly by `box_restriction_certificate` (`ok=True`,
`r=2`). Hence `Q(T_pauli) >= 2`.

**Upper bound.** Suppose `<3>_4 <= T_pauli` over `C` (or `Q`). Write
`<3>_4 = (A (x) B (x) C (x) D) T_pauli` with local maps `k^4 -> k^3`.
The singleton flattening ranks are `[4,4,4,4]` for `T_pauli` (exact
computation; every singleton flattening has rank equal to local dimension 4)
and `[3,3,3,3]` for `<3>_4`. Since a flattening rank can drop by at most the
rank of the corresponding local map, each of `A,B,C,D` has rank at least 3;
being `3 x 4` maps they have rank exactly 3.

The A-slice space of `T_pauli` is the 4-dimensional space of 3-party tensors
`S_a = sum_b omega(a,b) |b>_B |a^b>_C |a^b>_D`, which under the diagonal
identification `C=D` is the matrix space `W_pauli` (Theorem 1). The A-slice
space of `<3>_4` is `U_3 = span{e_p (x) e_p (x) e_p : p=1,2,3}`.
As `alpha` ranges over `(k^3)^*`, the coefficient vectors `alpha o A` range
over the 3-dimensional row space `H_A` of `A`; hence
`(B (x) C (x) D)(H_A . W~) = U_3`, where `W~ = span{S_a} ≅ W_pauli` and
`H_A . W~` is a 3-dimensional subspace of `W~`.

Choose a linear functional `lambda in ((k^3)^*)^*` with `lambda(e_p)=1` for
`p=1,2,3` (over `C` or `Q` such a functional exists). Applying
`id (x) id (x) lambda` on the D-output sends `U_3` isomorphically onto
`D_3 = span{e_p (x) e_p} subset M_3`. On the tensor side, for a coefficient
vector `c` in `H_A`,

```
(id (x) id (x) lambda) (B (x) C (x) D)(sum_a c_a S_a)
  = B (sum_a c_a M_a) (C diag(lambda o D))^T   in M_3(k),
```

i.e. a matrix compression `X |-> B X Q^T` with `P = B` and
`Q = C diag(lambda o D)`. Because the image of the 3-dimensional subspace
`H_A . W_pauli` equals the 3-dimensional space `D_3`, the image of the full
4-dimensional `W_pauli` under this compression contains `D_3`. Moreover
`D_3` contains the rank-3 matrix `I_3`, while every element of `P W_pauli Q^T`
has rank at most `min(rank P, rank Q)`; hence the containment
`D_3 subset B W_pauli (C diag(lambda o D))^T` forces `rank B = 3` and
`rank (C diag(lambda o D)) = 3`. Theorem 2 for `W_pauli` then says no such
rank-3 compression can contain `D_3`, a contradiction. Therefore `<3>_4 <= T_pauli` is impossible and
`Q(T_pauli) <= 2`.

Combining the bounds: **`Q(T_pauli) = 2` over `C` (and `Q`, and `GF(p)` for
`p != 2`)**. The proof is independent of the committed sibling open status
`Q(T_pauli) in [2,3]` (`R17K4-08`, read as text only) and repairs it without
using the sibling product-pairing argument. No asymptotic claim follows: the
committed `Q~(T_pauli)` interval `[(729/16)^(1/3),4]` (conditional on the
tri-colored/Kleinberg premiss) is unchanged.

---

## 5. Rank loci and local-to-global minor incidence (Theorems 5–6)

### 5.1 Finite-field rank distributions and closed forms

Exact enumeration of all `p^4` elements of each 4-dimensional slice space over
`GF(p)`, `p=3,5,7`, gives:

| space | closed form (rank `k`) | `p=3` counts | `p=5` counts |
|---|---|---|---|
| `W_pauli`, `W_std` | `#0=1`, `#2=(p-1)(p+1)^2`, `#4=p^4-1-#2` | `1,32,48` | `1,144,480` |
| `W_triv`, `W_alt` | `#k=C(4,k)(p-1)^k` | `1,8,24,32,16` | `1,16,96,256,256` |
| `D_3` | `#k=C(3,k)(p-1)^k` | `1,6,12,8` | `1,12,48,64` |
| `D_4` | `#k=C(4,k)(p-1)^k` | `1,8,24,32,16` | `1,16,96,256,256` |

All closed forms are verified at `p=3,5,7` (`rank_distribution_closed_forms`).
For `W_pauli`, the rank-`<=2` locus `L_2` is exactly the quadric `det X=0` in
the `X(c)` coordinates (Theorem 1), i.e. the rank-one determinantal quadric in
`M_2`; `L_1 = {0}`.

### 5.2 Local-to-global `2 x 2` minor constraint system

View a matrix space `W subset M_n` as a local-to-global incidence problem:
patches are the `2 x 2` submatrices (choose 2 rows and 2 columns); the local
constraint is that the `2 x 2` determinant vanish (rank `<=1` on that patch);
a global section is an element of `W` satisfying every patch constraint.
Global sections are therefore the rank-`<=1` elements of `W` (including 0).
Exact enumeration over `GF(3)` and `GF(5)` gives:

| space | total patches | nonzero rank-one global sections | total global sections | quadratic form rank (GF(3)) |
|---|---:|---:|---:|---:|
| `W_pauli` | 36 | `0` | `1` | `10 / 10` |
| `W_std` | 36 | `0` | `1` | `10 / 10` |
| `W_triv` | 36 | `4(p-1)` (`8`, `16`) | `1+4(p-1)` | `6 / 10` |
| `W_alt` | 36 | `4(p-1)` (`8`, `16`) | `1+4(p-1)` | `6 / 10` |
| `D_3` | 9 | `3(p-1)` (`6`, `12`) | `1+3(p-1)` | `3 / 6` |

The pulled-back quadratic form matrix has rank 10 (saturating all quadratic
forms in 4 variables) for the Pauli space at `GF(3)`, versus rank 6 for the
trivial space, an exact incidence-rank contrast. The "sheaf-like"
interpretation is only the finite local-to-global constraint system described
above; no general sheaf-cohomology theorem is claimed.

---

## 6. Matroids from slice/contraction families (Theorems 7–8)

### 6.1 Evaluation matroids and contraction identity

For `W subset M_n(F)`, the evaluation matroid `M_eval(W)` has ground set
`E={(i,j)}` and representation `f_ij in W^*`, `f_ij(X)=X_ij`. Standard
matroid theory (Henselman-Petrusek Definition 17 and Theorem 12) gives:
contracting `D subset E` projects `{f_e : e not in D}` into
`V / span{f_d : d in D}`. The dual of this quotient is
`{X in W : f_d(X)=0 for all d in D} = W_D`; therefore the restricted
coordinate functionals on `W_D` represent `M_eval(W)/D` on `E\D`. Equivalently
for disjoint `D,X`:

```
r_M(X union D) - r_M(D) = dim W_D - dim W_{D union X}.
```

The symbolic proof is this elementary annihilator duality. Exhaustively
verified on declared ground sets:

- `W_std` on 8 cells `{(i,j): i in {0,1}, j in {0,1,2,3}}`: 6561 disjoint
  `(D,X)` pairs, all identities hold;
- `W_triv` natural on the same 8 cells: 6561 pairs, all hold;
- `D_3` on 6 cells `{(i,j): i in {0,1,2}, j in {0,1}}`: 729 pairs, all hold.

Catalogue types (`matroids.evaluation_matroid_catalog`):

| space | ground | loops | parallel class sizes | rank |
|---|---:|---:|---|---:|
| `W_pauli` natural | 16 | 0 | `[4,4,4,4]` | 4 |
| `W_triv` natural | 16 | 0 | `[4,4,4,4]` | 4 |
| `W_alt` natural | 16 | 0 | `[4,4,4,4]` | 4 |
| `W_std` (Wedderburn coords) | 16 | 8 | `[2,2,2,2]` | 4 |
| `D_4` diagonal slice | 16 | 12 | `[1,1,1,1]` | 4 |
| `D_3` | 9 | 6 | `[1,1,1]` | 3 |

Thus `M_eval` is **not** left-right GL invariant: `W_pauli` and `W_std` are
left-right equivalent by `P`, but their evaluation matroids differ (0 loops
and classes of size 4 vs 8 loops and classes of size 2). For example,
contracting the non-loop cell `(0,0)` of `W_std` produces dimension 3 with 10
loops and three classes `[2,2,2]` (exact `contraction_example`), illustrating
how a slice hyperplane contraction creates loops and parallel classes.

### 6.2 Rank generating polynomials

For a parallel-class matroid with `l` loops and class sizes `m_j`, the rank
generating polynomial

```
R(x,y) = sum_{S subset E} x^{r(E)-r(S)} y^{|S|-r(S)}
       = (1+y)^l prod_j ( x + sum_{s=1}^{m_j} C(m_j,s) y^{s-1} )
```

has exact integer coefficients; verified against direct subset enumeration on
8-element models (`[2,2]` plus 4 loops, and `[4,4]`). For `W_pauli` natural
(`[4,4,4,4]`, no loops), `R(x,y)` has 35 nonzero terms, e.g.
`[x^4] = 1`, `[y^12] = 1`, and total `R(1,1)=2^{16}=65536`. These polynomials
are exact invariants of the coordinate incidence matroids.

### 6.3 Sharp `GF(3)` classification of all subspaces of `M_2(F_3)`

There are `212` subspaces of the 4-dimensional vector space `M_2(F_3)`:
`1` zero + `40` dim-1 + `130` dim-2 + `40` dim-3 + `1` dim-4 (Gaussian
binomials). Exact enumeration of all 211 nonzero subspaces records for each:
dimension, minrank, maxrank, dual subspace dimension, dual minrank/maxrank,
evaluation-matroid loops and parallel class sizes, and counts of nonzero
rank-1 and rank-2 elements; the tally has 25 distinct invariant rows
(`matroids.gf3_M2_subspace_classification`). The trace-orthogonal complement
involution `(W^perp)^perp = W` is verified on all 211 nonzero subspaces. This
is a finite calibration classification of the `minrank`/`maxrank`/evaluation
matroid/duality invariants on 2x2 spaces, not a classification of 4x4 slice
spaces or tensors.

---

## 7. Regularized slice invariant, duality and a spectral no-go

### 7.1 Minrank/maxrank and trace-orthogonal duality (Theorem 8)

Exact table over `Q` (`regularized_duality.minrank_table`); every entry is
backed by an explicit witness matrix verified to lie in the space and to have
the claimed rank:

| space | dim | minrank | maxrank | witness min | witness max |
|---|---:|---:|---:|---|---|
| `W_pauli` | 4 | 2 | 4 | `P(I_2 (x) E_11)P^{-1}` | `P(I_2 (x) I_2)P^{-1}` |
| `W_triv` | 4 | 1 | 4 | `F^{-1}E_{00}F` | permutation `P_0` |
| `W_alt` | 4 | 1 | 4 | `D W_triv_min D` | `M_0^alt` |
| `W_std` | 4 | 2 | 4 | `I_2 (x) E_11` | `I_2 (x) I_2` |
| `D_3` | 3 | 1 | 3 | `E_11` | `I_3` |
| `D_4` | 4 | 1 | 4 | `E_11` | `I_4` |

Trace-orthogonal complements (`W^perp = {Y : tr(XY)=0 for all X in W}`) are
computed by exact rational nullspace. `dim W + dim W^perp = n^2` and the
pairing vanishes on all pairs; `(W_std^perp)^perp` recovers `W_std` with equal
dimension. All complements have explicit rank-one and full-rank witnesses, so
their `minrank/maxrank` are exact:

| complement | ambient `n` | dim | minrank | maxrank |
|---|---:|---:|---:|---:|
| `W_pauli^perp` | 4 | 12 | 1 | 4 |
| `W_triv^perp` | 4 | 12 | 1 | 4 |
| `W_alt^perp` | 4 | 12 | 1 | 4 |
| `W_std^perp` | 4 | 12 | 1 | 4 |
| `D_3^perp` | 3 | 6 | 1 | 3 |
| `D_4^perp` | 4 | 12 | 1 | 4 |

The **annihilator duality lemma** identifies `W_A(T)^perp` with the space of
local `(B,C)`-functionals `Phi` with `Phi(T)=0` in `A`; its dimension is
`dim(B)dim(C) - rank(flattening_A(T))`. For `A_triv` and `A_pauli` the
flattening rank is 4, so the annihilator has dimension `16-4=12`. The Pauli
slice space has no nonzero rank-one elements (`minrank 2`) while its
12-dimensional annihilator has rank-one elements (`minrank 1`), an exact
asymmetry between the slice space and its annihilator.

### 7.2 Tensor powers and the regularized invariant (Theorem 9)

For `W_std = I_2 (x) M_2`, exact Kronecker computation verifies that after the
fixed tensor-factor reorder `(copy1, coord1, copy2, coord2) ->
(copy1, copy2, coord1, coord2)`,

```
W_std^{x2} = { I_4 (x) X : X in M_4 } subset M_16,
```

with the 16 basis matrices `I_4 (x) E_ij` all of rank 4. Since
`rank(I_{2^n} (x) X) = 2^n rank(X)` (kernel dimension argument), the nonzero
ranks of `W_std^{x n}` are `2^n * r` (`r=1,...,2^n`); in particular
`minrank(W_std^{x n}) = 2^n` for all `n >= 1` (verified exactly for `n=1,2`).
For `W_triv`, Fourier conjugation maps `W_triv^{x2}` to the full 16-dimensional
diagonal matrix space, whose minimal nonzero rank is 1 (explicit rank-one
element `(F (x) F)^{-1} E_{00} (F (x) F)` verified in the span); hence
`minrank(W_triv^{x n}) = 1` for all `n >= 1`.

Define the regularized slice invariant

```
nu(T) = lim_n minrank(W_A(T^{x n}))^{1/n}.
```

The exact tensor-power formulas give `nu(A_triv) = 1` and `nu(A_pauli) = 2`.
This distinguishes `A_triv` and `A_pauli` — both have identical flattening
ranks `[4,4,4]` and both have `Q~ = 4` — while `A_pauli` is locally
GL-equivalent to Strassen's `MM_2` via exact rational local maps
`(S^{-1}, S^T, S^T)` (with `S` columns `vec(R_a)` for the exact algebra
isomorphism `R_a R_b = omega(a,b) R_{a^b}`, `R_0=I`,
`R_1=diag(1,-1)`, `R_2=[[0,1],[1,0]]`, `R_3=[[0,1],[-1,0]]`), and `A_triv`
is GL-equivalent to `<4>_3` via `F=H_2 (x) H_2`:
`(F (x) F (x) F) A_triv = 16 <4>_3`.

`Q~(A_pauli) = 4` is **independently reproduced** from Strassen 1987 (as
stated in Wigderson–Zuiddam Theorem 4.22: `Q~(MM_m)=m^2`, so
`Q~(MM_2)=4`); `Q~(A_triv)=4` is elementary from GL-equivalence to `<4>_3`
(whose subrank is 4). Both `A_pauli` and `A_triv` are balanced (singleton
Gram matrices `4I_4`, complete flat profile `[4,4,4]`) and form a balanced
matched-B pair; corrected post-audit against heterodox2 (the earlier claim that
`A_pauli` had zero marginals was false).

### 7.3 Spectral-point no-go (Theorem 10)

`minrank` is **not** a universal spectral point:

- **Normalization fails:** `<r>_3` has A-slice space `D_r = span{E_11,...,E_rr}`
  with `minrank = 1 != r` for `r=2,3,4`.
- **Restriction monotonicity fails:** let
  `T = |0>_A (x) E_{00} + |1>_A (x) diag(0,1,1,1)` on
  `A(2) x B(4) x C(4)`. Its A-slice space is
  `W = span{E_{00}, diag(0,1,1,1)}` with `minrank(W)=1`. Restricting with the
  local map `P = diag(0,1,1,1)` on party `B` gives `S <= T` with A-slice
  space `P W = span{0, diag(0,1,1,1)}` of `minrank = 3 > 1`.

Hence `minrank`/`nu` cannot bound `Q~` or `R~` and produce no spectral point,
no endpoint separator and no new asymptotic value. The only positive
geometric use is as an exact local-GL invariant of slice spaces (which
distinguishes `A_triv` from `A_pauli` and `T_trivial` from `T_pauli` at the
3-party algebra level).

---

## 8. Honest negatives, scope limits and open problems

1. **No asymptotic advance.** The committed `Q~(T_pauli)` interval
   `[(729/16)^(1/3),4]` (conditional on the tri-colored/Kleinberg premiss) and
   the sibling equalities/open questions are preserved; this lane proves only
   the exact single-copy `Q(T_pauli)=2`.
2. **No universal spectral point / endpoint separator.** `minrank` and `nu`
   fail normalization and restriction monotonicity; evaluation matroids are
   coordinate-dependent; the `A_triv`/`A_pauli` pair is balanced but separated
   only by non-spectral minrank. No
   balanced matched-`B` pair has disjoint endpoint intervals as a result of
   this lane.
3. **Finite-field certificates are finite.** The GF(3) compression
   classification (1600 classes), the GF(3/5/7) rank distributions, the
   GF(3/5) minor constraint counts and the GF(3) `M_2` subspace classification
   are bounded exact computations and are never promoted to unbounded or
   asymptotic theorems. The general compression statement rests on the
   symbolic case proof of Theorem 2, not on GF(3).
4. **Characteristic restriction.** The identification of `W_pauli` with
   `I_2 (x) M_2` uses `det P = -4`, hence requires `char != 2`; the
   characteristic-2 case is not covered.
5. **Weak condition counterexample.** The rational negative control shows a
   proof checking only "three independent rank-one matrices" would be invalid;
   independence on both left and right factors is necessary.
6. **Open problems.** Exact `Q~(T_pauli)=Q~(T_trivial)` inside the committed
   interval; exact `Q~`/`R~` of `MM_2` beyond `Q~(MM_2)=4` and asymptotic
   rank `2^omega` (`omega` symbolic); whether some normalized,
   restriction-monotone regularized geometric invariant separates
   `T_trivial` from `T_pauli`; classification of `D_3`-type compressions over
   larger fields/dimensions.
7. **No overclaims.** No priority/novelty over Strassen, CVZ,
   Wigderson–Zuiddam, Henselman-Petrusek, Oxley or committed sibling lanes is
   claimed; no quantum/SR/physics, biological/agency or completed-theory claims
   are made.

---

## 9. Sources (exact versions, URLs, theorem numbers, response ids)

Startup web-search verification ids: `my0s2c9hkvzrrr`, `my0s2y20ye81kf`,
`my0s3ih64byt2n`. Fetch ids: `my0s2rkknq2x5x`, `my0s3bxgol8mo4`,
`my0s2to0a96hjv`, `my0s31vtnk9f8t`. Unused mis-fetch: `my0s2fuqisiayo`
(arXiv:2204.02733, unrelated photovoltaic paper; not used).

1. **CVZ18** — Matthias Christandl, Péter Vrana, Jeroen Zuiddam,
   *Universal points in the asymptotic spectrum of tensors*.
   arXiv:1709.07851v3 (26 May 2018); Journal of the American Mathematical
   Society 36(1) (2023) 31–79, DOI 10.1090/jams/996.
   URLs: https://arxiv.org/abs/1709.07851 ,
   https://arxiv.org/html/1709.07851v3 .
   Used: Section 1.1 definitions of restriction, tensor product, asymptotic
   restriction, `Q`, `Q~`, `R`, `R~`, spectral points; Theorem 1.1 (spectral
   theorem); Example 1.4 (gauge points); Proposition 1.6
   `Q~(a)=min_xi phi(a)(xi)`, `R~(a)=max_xi phi(a)(xi)`; Theorem 3.30 and
   Corollary 5.7 (quantum functionals and asymptotic slice rank). Definitions
   and theorem statements independently reproduced; no theorem is proved here
   from the paper.
2. **WZ26** — Avi Wigderson, Jeroen Zuiddam,
   *Asymptotic spectra: theory, applications and extensions*.
   Bulletin of the American Mathematical Society 63(2) (2026),
   DOI 10.1090/bull/1880; author PDF
   https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf .
   Used: **Theorem 4.22 (Strassen [Str87])**: "For every `m in N`,
   `Q~(MM_m) = m^2`. In particular `Q~(MM_2) = 4`." Also the overview of
   Strassen duality and subrank/asymptotic rank.
3. **Str87** — Volker Strassen, *Relative bilinear complexity and matrix
   multiplication*, Journal für die reine und angewandte Mathematik 375–376
   (1987) 406–443, DOI 10.1515/crll.1987.375-376.406. Original source of
   `Q~(MM_m)=m^2`; cited via WZ26 Theorem 4.22. **Caveat:** the original 1987
   paper was not directly fetched; only its bibliographic metadata/DOI and the
   statement via WZ26 were verified.
4. **HP21** — Gregory Henselman-Petrusek, *Invitation to Matroid Theory*,
   short-course notes (University of Oxford Centre for TDA), January 21 2021,
   27 pages. URL:
   https://gregoryhenselman.org/ewExternalFiles/henselmanpetrusek_shortcourse_matroid.pdf .
   Used: Definition 17 (contraction), Theorem 12 (contraction represented by
   quotient vector configuration), Definition 18 (deletion/restriction),
   Theorem 13 (order invariance of minors); Oxley, *Matroid Theory* cited
   therein as standard reference.
5. **Committed sibling text only (base fe1be4a).** `experiments/round17_k4_subrank/notes.md`
   and `claims.tsv` (R17K4-07/08: `Q(T_pauli) in [2,3]` open; Q~ intervals),
   `experiments/round17_pauli/notes.md` (twist/gauge/coherent slice data),
   `experiments/round17_oa_subrank/notes.md`, `experiments/round17_balcon/notes.md`
   (tri-colored/Kleinberg conditional interval). Read as committed text only;
   never imported or edited. The historical open bracket is quoted for context;
   our `Q(T_pauli)=2` proof does not use any sibling result as a premise.
6. **Matroid strong maps / quotients.** Search result snippets (Cambridge
   *Theory of Matroids* chapter "Strong Maps"; ScienceDirect module-theoretic
   matroids) were inspected for terminology; the lane's contraction lemma is
   proved directly by linear algebra and cited to HP21 Theorem 12, so no
   theorem numbering from the search snippets is relied upon.
