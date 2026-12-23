# Round-18 lane `round18_q2_proof` — independent verification and repair of the slice-space compression proof of `Q(T_pauli) = 2`

Owner: `round18-q2-proof` · round 18 · claim prefix `R18Q2P-` · lane directory
`experiments/round18_q2_proof/` · test file `tests/test_round18_q2_proof.py`.

Commands:

```bash
python3 -m experiments.round18_q2_proof.run_all
python3 -m pytest -q tests/test_round18_q2_proof.py
```

All central arithmetic is exact: Python integers and `fractions.Fraction`
internally; the stored `data/results.json` contains only integers, strings,
booleans, lists and dicts. There is **no floating point, no randomness, no
wall clock and no sibling-lane import** in `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`. Bounded finite
computations certify finite identities, ranks and dimensions only; the
nonexistence of a rank-3 restriction is a symbolic proof over `C` in Section 4
below, not a finite search promoted to a theorem.

**Startup web-search verification.** `web_search` and `fetch_content` were
executed before any lane file was created or edited. Search response ids:
`my0rz6ah88av3y`, `my0rz9f7y7lrfj`, `my0rz8nknx7su6`, `my0rzk4k93ggg6`,
`my0rztjgh5k1ur`. Fetch response ids: `my0rzcf39j4r3w` (CVZ abstract),
`my0rzo1cgu5ld1` (CVZ PDF text, sha256
`88bba3bce34f8d4ed85264fa6cc0693cdc2f1f57195762c237331ee2a1642ac6`),
`my0rzmgcotm7fc` (CGS abstract, context only). One attempted fetch of
`https://toc.cs.uchicago.edu/articles/v017a002/v017a002.pdf` failed DNS and is
recorded as unused. Exact URLs, versions, theorem/definition numbers and quote
hashes are in Section 8.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external definition/theorem with exact
version and exact finite certificate), **conjectural/open**, **refuted**. No
priority over CVZ, Strassen, Christandl–Gesmundo–Zuiddam or committed
Round-17 lanes is claimed. Committed sibling lanes were read as
text/JSON/TSV data only and never imported or edited.

---

## 0. Short verdict

1. **`Q(T_pauli) = 2` is proved** (Section 4), improving the committed
   interval `Q(T_pauli) in [2,3]` (committed `R17K4-08` / `R17PAULI-16`, cited
   as data only). The proof is a repaired and self-contained version of the
   proposed slice-space compression argument: the four-dimensional Pauli slice
   space is left-right equivalent to `M_2(C) tensor I_2` (explicit invertible
   integer matrices `Q0, Q1s` with determinants `4` and `-4`), and both
   possible dimensions (`3` and `4`) of the span of the remaining-leg product
   vectors lead to contradictions.
2. **Every lemma and case was attacked.** The dim-3 case is eliminated by a
   singleton diagonal label and the rank bound `rank(A_0 S_c A_1^T) >= 2` for
   an invertible slice. The dim-4 case forces all compressed slices into the
   diagonal space and, via the slice-space normal form, gives rank-3 `U,V`
   with `U (X tensor I_2) V` diagonal for every `X in M_2(C)`; a 2x2
   rank/orthogonality lemma shows this is impossible.
3. **`Q(T_pauli) = 2` is compatible with and strictly improves committed
   data.** Committed `Q(T_trivial)=2` is cited as data, not re-proved here.
   Committed `Q~(T_pauli) >= 9/2^{4/3} > 3` gives the strict single-copy /
   asymptotic gap `2 = Q(T_pauli) < Q~(T_pauli)`. Exact `Q~` remains open.
4. **The proposed Case-B sketch is qualified, not accepted verbatim.** Its
   valid reduction steps are verified. Two gaps are recorded:
   - the normalization to `E_11 tensor I_2` requires a left-right equivalence
     preserving `M_2 tensor I_2`, not conjugation (a rank-one nilpotent
     `E_12` has trace `0` and cannot be conjugated to `E_11` of trace `1`);
   - the final inference "every rank-one element must annihilate that
     coefficient, so rank-one elements cannot span the space" is not
     rigorously specified and is false as a standalone statement about the
     natural 3-dimensional space `{M in M_2 : M_00 = 0}`: the rank-one
     matrices `E_01, E_10, E_11` annihilate the top-left coefficient and span
     that entire 3-dimensional space (exact counterexample in Section 5).
   The theorem is nevertheless proved by replacing that final step with the
   core obstruction lemma of Section 3.
5. **Honest negatives.** Exact `Q~(T_pauli)` and `Q~(T_trivial)` inside
   `[9/2^{4/3},4]` remain open; extension of this proof to other tensors is
   not claimed; the finite `F_2` enumeration is only a sanity check of the
   field-independent 2x2 orthogonality core; one external fetch failed DNS and
   an inconsistent search summary about `Q(M_2)` was not used.

---

## 1. Definitions, fields, caps

- `G = F_2^2 = {0,1,2,3}` with bit encoding `(a_1,a_2)=((a>>1)&1,a&1)` and
  addition `a+b = a XOR b` (in particular `a+a=0`).
- `omega(a,b) = (-1)^{a_1 b_2}` and
  `T_pauli = sum_{a,b in G} omega(a,b) |a,b,a+b,a+b>`. This is the exact
  committed Round-17 convention; support size `16`, coefficients `+1` on
  `12` terms and `-1` on `4` terms.
- `T_trivial = sum_{a,b in G} |a,b,a+b,a+b>` (same support, all coefficients
  `+1`); used only for the structural comparison and as committed data.
- Restriction `S <= T` iff `S = (A_0 tensor A_1 tensor A_2 tensor A_3) T` for
  linear maps `A_i` (CVZ arXiv:1709.07851v3 Section 1.1, `f >= g`).
  `<r>_4 = sum_{j=1}^r e_j^{tensor 4}`.
  `Q(T) = max{r in N : <r>_4 <= T}` and
  `Q~(T) = lim_n Q(T^{tensor n})^{1/n}` (CVZ Section 1.1).
- Slices: `S_c = sum_{a+b=c} omega(a,b) e_a tensor e_b`, viewed as a 4x4
  matrix in the basis `{e_a}`; `T_pauli = sum_c S_c tensor (e_c tensor e_c)`.
  `L = span{S_c : c in G}` has dimension `4`.
- Under a local compression `(A_0 tensor A_1)` on the first two legs,
  `S_c` maps to the 3x3 matrix `x_c = A_0 S_c A_1^T` (rows indexed by the
  first leg, columns by the second). The remaining two legs give the four
  product vectors `w_c = A_2 e_c tensor A_3 e_c in C^3 tensor C^3`.
- `D_3 = span{delta_1,delta_2,delta_3}` with `delta_p = e_p tensor e_p`,
  the diagonal subspace of `C^3 tensor C^3`.
- Field: the theorem is over `C`; the proof uses only rank/dimension
  identities valid over `C` (indeed over fields of characteristic not `2`
  after the return to the slice convention; see Section 6). All exact
  certificates are over `Q` (integer matrices) and the lower-bound box is over
  `Q`. `Q(i)` is not needed because the Wedderburn map is realised by real
  integer matrices `{I_2, diag(1,-1), [[0,1],[1,0]], [[0,1],[-1,0]]}`.
- Caps (`results.json parameters.caps`): 4 slice matrices, 16 Wedderburn
  basis product pairs, 64 cocycle triples, 256 label patterns in Case A, 729
  `F_2` assignments in the Case-B sanity check. All bounded computations
  certify finite facts only.

---

## 2. Structural facts and the Wedderburn certificate

Direct exact computation (`core.structural_report`, `core.wedderburn_report`)
gives:

- `T_pauli` support: `{(a,b,a+b,a+b) : a,b in G}` of size `16`, coefficients
  `+1` on 12 terms and `-1` on the four terms
  `(2,1,3,3),(2,3,1,1),(3,1,2,2),(3,3,0,0)`.
- All seven canonical flattening ranks of both `T_pauli` and `T_trivial` are
  `[4,4,16,4,16,4,4]` in mask order `[1,3,5,7,9,11,13]`; in particular every
  singleton flattening rank is `4`. `<3>_4` has singleton flattening ranks
  `[3,3,3,3]`.
- **Rank-3 local-map lemma.** If
  `(A_0 tensor A_1 tensor A_2 tensor A_3) T_pauli = <3>_4` with
  `A_i: C^4 -> C^3`, then `rank(A_i) = 3` for every `i`. Indeed the singleton
  flattening rank of `<3>_4` is `3`, while that of the left side is at most
  `rank(A_i) <= 3`; hence `rank(A_i) >= 3` and so `rank(A_i)=3`.

**Wedderburn certificate.** Define
`phi(e_0)=I_2`, `phi(e_1)=Z=diag(1,-1)`, `phi(e_2)=X=[[0,1],[1,0]]`,
`phi(e_3)=ZX=[[0,1],[-1,0]]`. Exact verification of all `16` products gives
`phi(e_a) phi(e_b) = omega(a,b) phi(e_{a+b})`, and the four matrices are
linearly independent (rank `4`), so `phi` is a unital `Q`-algebra
isomorphism `C^omega[G] -> M_2(Q)`. The normalized cocycle identity
`omega(a,b) omega(a+b,c) = omega(b,c) omega(a,b+c)` holds on all `64`
triples. The coordinate matrix of `phi` in the row-major matrix-unit basis
has determinant `4` (nonzero over `Q`).

Let `L_c` be the matrix of left multiplication by `e_c` on `A = C^omega[G]`
in the group basis `{e_a}`: `(L_c)_{c+b,b} = omega(c,b)`. Let
`P = diag(omega(b,b))_{b=0..3}`. Exact check gives `S_c = L_c P` for all
`c`. Under `phi`, left multiplication by `e_c` becomes `Y |-> X_c Y` on
`M_2(Q)`, which in the row-major vectorised matrix-unit basis is the
Kronecker matrix `X_c tensor I_2`.

---

## 3. Slice-space normal form and the core obstruction lemma

### 3.1 Slice-space normal form (certified by explicit integer matrices)

Define the integer matrices

```
Q0 = [[1, 0, 0, 1],
      [1, 0, 0,-1],
      [0, 1, 1, 0],
      [0, 1,-1, 0]],      det(Q0) = 4,

Q1s= [[1, 0, 0, 1],
      [1, 0, 0,-1],
      [0, 1, 1, 0],
      [0,-1, 1, 0]],      det(Q1s) = -4.
```

Exact integer computation (`core.slice_space_report`, certificate
`identity_Q0T_S_c_Q1scaled_equals_2_Xc_tensor_I2`) gives, for every
`c in G`,

```
Q0^T S_c Q1s = 2 (X_c tensor I_2).
```

In particular `L` is left-right equivalent to the four-dimensional subspace
`M_2(C) tensor I_2 = {X tensor I_2 : X in M_2(C)}` of `M_4(C)`. The four
`X_c` (`I_2, Z, X, ZX`) form a basis of `M_2`, and
`span{X_c tensor I_2} = M_2 tensor I_2` (combined rank `4`, exact check).

**Lemma 1 (compression normal form).** Let `A_0, A_1: C^4 -> C^3` have
rank `3`. Then the compressed slice space satisfies

```
span{ A_0 S_c A_1^T : c in G } = { U (X tensor I_2) V : X in M_2(C) }
```

for some rank-3 matrices `U in C^{3x4}` and `V in C^{4x3}`. Conversely every
pair of rank-3 matrices `U,V` arises from some rank-3 `A_0,A_1`.

*Proof.* From the certified identity and invertibility of `Q0,Q1s`,
`S_c = 2 Q0^{-T} (X_c tensor I_2) Q1s^{-1}`. Hence
`A_0 S_c A_1^T = U (2 X_c tensor I_2) V` with `U = A_0 Q0^{-T}` and
`V = Q1s^{-1} A_1^T`. Both have rank `3` because `A_0,A_1` have rank `3`
and `Q0,Q1s` are invertible. Since `{2 X_c}` spans `M_2`, the first
equality follows. Conversely, given rank-3 `U,V`, put `A_0 = U Q0^T` and
`A_1 = (Q1s V)^T`; both have rank `3`, proving the converse. ∎

This is the exact formal content of the statement "the relevant slice space is
equivalent to `M_2(C) tensor I_2`".

### 3.2 Core obstruction lemma

**Lemma 2 (2x2 orthogonality).** Let `b_1,b_2,b_3,d_1,d_2,d_3 in C^2` be
non-zero vectors with `b_p . d_q = 0` for all `p != q` (standard nondegenerate
bilinear pairing). Then there is a line `L subset C^2` such that all `b_p`
lie in `L` and all `d_q` lie in `L^perp`; in particular `b_p . d_q = 0` for
all `p,q`.

*Proof.* Since `b_1 != 0`, the orthogonal complement `b_1^perp` is
1-dimensional; `d_2,d_3` are non-zero vectors in it, hence `d_2 = lambda d_3`
for some `lambda != 0`. Now `b_2 . d_3 = 0` and `b_3 . d_2 = 0`, so
`b_2,b_3 in d_3^perp`, a 1-dimensional subspace; hence `b_2 = mu b_3` for
some `mu != 0`. Also `b_1 . d_3 = 0` and `b_2 . d_3 = 0`, so `b_1,b_2`
lie in the same 1-dimensional `d_3^perp`; hence all `b_p` lie in a line `L`.
Finally, `b_2 . d_1 = b_3 . d_1 = 0` and `b_2,b_3` span `L`, while
`b_1 . d_2 = b_1 . d_3 = 0` gives `d_2,d_3 in L^perp`; since `L^perp` is
1-dimensional, all `d_q` lie in `L^perp`. ∎

**Lemma 3 (no rank-3 diagonal compression).** There are no matrices
`U in C^{3x4}` and `V in C^{4x3}` of rank `3` such that
`U (X tensor I_2) V` is a diagonal 3x3 matrix for every `X in M_2(C)`.

*Proof.* Write the rows of `U` as `u_1,u_2,u_3 in C^4` and the columns of `V`
as `v_1,v_2,v_3 in C^4`, and reshape them into 2x2 matrices `U_p, W_q` under
the identification `C^4 = C^2 tensor C^2` (first factor acts by `X`, second by
`I_2`). For `X in M_2`,

```
(U (X tensor I_2) V)_{pq} = u_p (X tensor I_2) v_q
                             = <X, U_p W_q^T>,
```

where the pairing on `M_2` is `(X,M) |-> tr(X^T M)`. Diagonalness for all `X`
means `<X, U_p W_q^T> = 0` for all `X` and all `p != q`; nondegeneracy gives

```
U_p W_q^T = 0        for all p != q.       (1)
```

Because `U` has rank `3`, `U_1,U_2,U_3` are linearly independent and
non-zero; because `V` has rank `3`, `W_1,W_2,W_3` are linearly independent
and non-zero. If `rank(U_p) = 2` for some `p`, then `rowspace(U_p) = C^2`, and
(1) for any `q != p` forces every row of `W_q` to be orthogonal to `C^2`,
hence `W_q=0`, contradiction. Thus `rank(U_p) <= 1`; non-zero gives
`rank(U_p)=1`. Similarly `rank(W_q)=1`. Write `U_p = a_p b_p^T` and
`W_q = c_q d_q^T` with all vectors non-zero. Then (1) gives

```
0 = U_p W_q^T = (b_p . d_q) a_p c_q^T,   hence b_p . d_q = 0  (p != q).
```

Lemma 2 puts all `b_p` in a line `L`. Therefore each `U_p = a_p b_p^T` lies
in the 2-dimensional subspace `{a b^T : a in C^2}` of `M_2(C)` (for a fixed
non-zero `b in L`), so `U_1,U_2,U_3` are linearly dependent, contradicting
`rank(U)=3`. ∎

*Finite sanity check.* Over `F_2`, enumerating the `3^6 = 729` assignments of
non-zero `b_p,d_q in F_2^2` gives exactly `3` assignments with off-diagonal
orthogonality and all `3` also have all cross products zero (`0` exceptions);
this is a finite-field sanity check of the field-independent combinatorial
core of Lemma 2, not a proof over `C`. The proof over `C` is the symbolic
argument above.

---

## 4. Main theorem: `Q(T_pauli) = 2`

**Theorem (R18Q2P-07).** Over `C`, `Q(T_pauli) = 2`.

### 4.1 Upper bound: `<3>_4 <= T_pauli` is impossible

Suppose for contradiction that `<3>_4 <= T_pauli`. Then there exist linear
maps `A_0,A_1,A_2,A_3: C^4 -> C^3` with

```
(A_0 tensor A_1 tensor A_2 tensor A_3) T_pauli = sum_{p=1}^3 delta_p tensor delta_p
```

where the first `delta_p = e_p tensor e_p` lives in parties `0,1` and the
second in parties `2,3`. By the rank-3 local-map lemma, each `A_i` has rank
exactly `3`.

Decompose `T_pauli = sum_{c in G} S_c tensor (e_c tensor e_c)` and define

```
x_c = A_0 S_c A_1^T in C^3 tensor C^3,     w_c = A_2 e_c tensor A_3 e_c in C^3 tensor C^3.
```

The tensor equation becomes

```
sum_{c in G} x_c tensor w_c = sum_{p=1}^3 delta_p tensor delta_p.     (2)
```

Let `W = span{w_c : c in G}`. For a tensor `Z in P tensor Q`, define
its mode-2 (right-factor) support as the smallest subspace `Q' subseteq Q`
with `Z in P tensor Q'` (equivalently the orthogonal complement of
`{phi in Q* : (id tensor phi) Z = 0}`). The mode-2 support of the
right-hand side of (2) is `D_3 = span{delta_1,delta_2,delta_3}` of dimension
`3`, and the mode-2 support of the left-hand side is contained in `W`; by
equality of the tensors, `D_3 subseteq W`. Since there are four vectors
`w_c`, `dim W in {3,4}`.

**Case A: `dim W = 3`.** Then `W = D_3`. Each `w_c` is a product vector
`A_2 e_c tensor A_3 e_c`. A non-zero product vector `u tensor v` lying in
`D_3 = span{e_p tensor e_p}` must have `u` and `v` both proportional to the
same `e_p` (comparing components in the basis `e_p tensor e_q` gives
`u_p v_q = lambda_p delta_{pq}`, so cross terms vanish and only one index
survives). Thus each non-zero `w_c` is a non-zero scalar multiple
`gamma_c delta_{p(c)}`. Because `W=D_3`, the labels `p(c)` of the non-zero
`w_c` cover all three labels `{1,2,3}`. Among four indices and three labels,
some label `p*` is attained exactly once, say at `c*` (exact enumeration of
all `60` valid patterns: `24` with a zero `w_c`, `36` with all four non-zero;
every valid pattern has a singleton label).

In (2), the coefficient of `delta_{p*}` in the right factor is
`gamma_{c*} x_{c*}` on the left and `delta_{p*}` on the right, so
`x_{c*} = gamma_{c*}^{-1} delta_{p*}`, which has matrix rank `1`. On the
other hand `x_{c*} = A_0 S_{c*} A_1^T`. Each `S_c` is a signed permutation
matrix and hence invertible (exact determinants `+-1`). Since `A_0,A_1`
have rank `3`, Sylvester's rank inequality gives

```
rank(x_{c*}) = rank((A_0 S_{c*}) A_1^T)
             >= rank(A_0 S_{c*}) + rank(A_1^T) - 4
             = 3 + 3 - 4 = 2,
```

a contradiction. (A deterministic example with coordinate projections gives
compression ranks `[3,2,2,2]`, all `>= 2`; the general bound is the symbolic
Sylvester argument.)

**Case B: `dim W = 4`.** Then `w_0,w_1,w_2,w_3` are linearly independent.
Since `D_3 subseteq W`, expand each `delta_p = sum_c T_{p,c} w_c` in this
basis. Substituting into the right-hand side of (2) and comparing coefficients
of the independent vectors `w_c` gives

```
x_c = sum_p T_{p,c} delta_p in D_3        for every c in G.
```

Hence the entire compressed slice space `span{x_c} = B(L)` (where
`B(S)=A_0 S A_1^T`) is contained in `D_3`. (In fact `span{x_c}=D_3`: the
mode-1 support of the right-hand side of (2) is `D_3`, while for independent
`w_c` the mode-1 support of the left-hand side is `span{x_c}`, using
functionals `phi_c` with `phi_c(w_{c'}) = delta_{cc'}` to extract each
`x_c`.) By Lemma 1, there are rank-3
matrices `U,V` such that

```
B(L) = { U (X tensor I_2) V : X in M_2(C) } subseteq D_3.
```

Thus `U (X tensor I_2) V` is diagonal for every `X in M_2(C)`, contradicting
Lemma 3. (The proof of Lemma 3 in fact yields `b_p . d_q = 0` for all
`p,q`, so all products `U_p W_q^T` vanish and the whole compression
`U (X tensor I_2) V` is zero; already the three matrices `U_p` lying in a
2-dimensional space contradict `rank(U)=3`.)

Both cases are impossible, so `<3>_4 <= T_pauli` has no solution. Hence
`Q(T_pauli) <= 2`.

### 4.2 Lower bound: certified box `<2>_4 <= T_pauli`

Take the coordinate box `A={0,1}`, `B={0,2}`, `C=D={0,3}`. The support terms
inside `A x B x C x D` are exactly

```
(0,0,0,0)  with coefficient omega(0,0)=+1,
(1,2,3,3)  with coefficient omega(1,2)=+1.
```

All four party projections have size `2` and each selected label is used
exactly once, so this is a matching box; all coefficients are `+1`, so the
coordinate-selection local maps restrict `T_pauli` exactly to `<2>_4`.
Hence `Q(T_pauli) >= 2`.

Combining the upper and lower bounds gives **`Q(T_pauli) = 2`**. ∎

### 4.3 Remark on the proof structure

The proof is self-contained and does not use any external theorem beyond the
definition of restriction/subrank (CVZ Section 1.1). The only finite
identities used in the algebra are the explicit `Q0,Q1s` normal-form identity
and the `F_2` sanity check; all universal steps are symbolic rank/dimension
arguments. The proof does not rely on the proposed Case-B kernel/block
argument; see Section 5.

---

## 5. Audit of the proposed Case-B sketch

The goal-described sketch for the `dim W = 4` case says: the compressed Pauli
slice space must be the 3-dimensional diagonal space; its compression kernel
contains a non-zero singular matrix; normalize to `E_11 tensor I_2`; the
resulting compressed space has a 2-dimensional block proportional to the
remaining bottom-right coefficient; every rank-one element must annihilate
that coefficient, so rank-one elements cannot span the space.

**Validated parts.**

1. In the dim-4 case, independence of `w_c` and coefficient matching indeed
   force `x_c in D_3` for all `c`, and in fact `span{x_c}=D_3` (the mode-1
   support of the right-hand side of (2) is `D_3`; the mode-1 support of the
   left-hand side is `span{x_c}` because the `w_c` are independent).
2. The compression map `B|_L: L -> M_3` has 1-dimensional kernel
   (`dim L = 4`, image `D_3` has dimension `3`).
3. Any non-zero element of that kernel is singular: if `M in L` were
   invertible, then `rank(A_0 M A_1^T) >= 2` by Sylvester, contradicting
   `B(M)=0`.
4. Under the slice-space normal form, a non-zero singular element of `L`
   corresponds to `X tensor I_2` with `rank(X)=1`; this follows from the
   spectrum of ranks in `{Y tensor I_2}`: `rank(Y tensor I_2)=2 rank(Y)`.

**Gaps.**

1. **Coordinate-normalization gap.** "Normalize to `E_11 tensor I_2`" is not
   justified by conjugation: rank-one `2x2` matrices split into two
   conjugation orbits, diagonalizable (trace non-zero, e.g. `E_11`, trace
   `1`) and nilpotent (trace zero, e.g. `E_12`). Since trace is a
   conjugation invariant, `E_12 tensor I_2` cannot be conjugated to
   `E_11 tensor I_2`. The normalization is however valid if one uses the
   left-right equivalence preserving `M_2 tensor I_2`: transformations
   `(A tensor B)^T (X tensor I_2) (C tensor (B^T)^{-1}) =
   (A^T X C) tensor I_2`, with `A,C in GL_2`, act transitively on non-zero
   rank-one `X`. This is a repairable but real gap in the sketch.
2. **Final rank-one spanning inference is not valid as stated.** The sketch
   does not specify which "2-dimensional block" or which coefficient is
   meant. As a standalone statement about the natural 3-dimensional space
   `{M in M_2(C) : M_00 = 0}` (the orthogonal complement of `E_11` under the
   trace pairing), the inference "every rank-one element annihilates the
   `(0,0)` coefficient, so rank-one elements cannot span" is **false**:
   `E_01, E_10, E_11` are rank-one matrices, all have `(0,0)` entry `0`, and
   they are linearly independent and span the whole 3-dimensional space
   (exact certificate in `results.json`). `E_0,0`-annihilation is not an
   obstruction to rank-one spanning.

**Repair used here.** Instead of the kernel/block sketch, we use Lemma 1 +
Lemma 3: `B(L) subseteq D_3` directly contradicts the nonexistence of rank-3
`U,V` with `U (X tensor I_2) V` diagonal for all `X`. This closes Case B
without normalization or rank-one spanning claims. The audit verdict is
recorded in `results.json proposed_case_B_audit`.

---

## 6. Comparison with committed results, scope, and honest negatives

- Committed `R17K4-08` / `R17PAULI-16` record `Q(T_trivial)=2` exactly and
  `Q(T_pauli) in [2,3]`, the upper bound `<=3` coming from a product-pairing
  argument with a recorded `d_B=3` gap. This lane proves `Q(T_pauli)=2`,
  strictly improving the interval while remaining inside it; no committed
  value is contradicted.
- **Relation to committed `round17_k4_subrank` Theorems 4/5.** Committed
  Theorem 4 (`<r>_4 <= K^{(N)}` iff trace-slice families with
  `tr(M_1^p M_2^q M_3^{r'} M_4^s)=delta_{pqrs}`) is the slice characterization
  for the untwisted trace tensor `K^{(N)}`; committed Theorem 5 is the
  product-pairing single-copy theorem whose `d_B=3` gap is the reason the
  committed claim leaves `Q(T_pauli) in [2,3]`. The present lane does not use
  Theorem 5: it proves the twisted slice-space normal form directly
  (`Q0^T S_c Q1s = 2(X_c tensor I_2)`) and closes the value at `2` by the core
  obstruction lemma. The two slice characterizations share only the general
  slice viewpoint; no sibling module is imported.
- Committed `R17PAULI-05/06` give `Q~(T_pauli) >= 2^{2H_2(1/3)} = 9/2^{4/3}`.
  The exact integer cube check `9^3 = 729 > 432 = 27*16` proves
  `(9/2^{4/3})^3 = 729/16 > 27 = 3^3`, so this lower bound is `>3`.
  Therefore `2 = Q(T_pauli) < Q~(T_pauli)` is a strict single-copy /
  asymptotic gap.
- **Field scope.** The proof is over `C`; the rank/dimension arguments use
  only characteristic-zero linear algebra (the explicit `Q0,Q1s` have
  determinants `4,-4`, so the normal form is valid over `Q` and `C`). The
  finite `F_2` check is not the proof and no claim in characteristic `2` is
  made (over `F_2` the phase `omega` is trivial and `C^omega[G]` is not
  semisimple `M_2`).
- **Not claimed.** Exact `Q~` of `T_pauli` or `T_trivial`; equality
  `Q~(T_trivial)=Q~(T_pauli)`; extension to `OA_±`, `K_4` or other cocycles;
  re-proof of `Q(T_trivial)=2`; any separation or matrix-multiplication
  consequence; any priority over CVZ/Strassen/committed lanes.
- **Search-summary caveat.** A web search summary about `Q(M_2)` contained
  internally inconsistent statements (both `3` and `4` were suggested) and was
  not used; the failed fetch of the TOC PDF is recorded unused. Only the CVZ
  definitions were relied upon, with exact version, response ids and PDF text
  hash recorded in Section 8.

---

## 7. Exact certificates and check map

`data/results.json` contains (all exact integers/strings/bools/lists/dicts):

- `startup_web_search`: response ids and fetch records (including failed DNS).
- `definitions`, `parameters` (caps, field, exact-arithmetic flags).
- `structural`: support terms, coefficient counts `{+1:12,-1:4}`, negative
  positions, seven canonical flattening ranks of `T_pauli`/`T_trivial`, unit
  `<3>_4` flattening ranks, rank-3 local-map lemma record.
- `wedderburn`: `omega` table, four basis matrices, all `16` products
  verified, basis rank `4`, `64` cocycle triples with `0` violations,
  coordinate matrix determinant `4`, `S_c = L_c P` identity.
- `slice_space`: four `S_c` matrices and determinants `+-1`, span dimension
  `4`, explicit `Q0,Q1s` with determinants `4,-4`, identity
  `Q0^T S_c Q1s = 2 (X_c tensor I_2)`, `M_2 tensor I_2` basis/rank `4`,
  normal-form lemma record.
- `case_A`: label-pattern enumeration (`60` valid, `24` with a zero `w_c`,
  `36` all non-zero, all have a singleton label), compression-rank example
  `[3,2,2,2]`, Sylvester bound record.
- `case_B`: `F_2` orthogonality enumeration (`729` assignments, `3` good,
  `3` all-cross-zero, `0` exceptions), core obstruction lemma, rank-one
  spanning counterexample (`E_01,E_10,E_11`), nilpotent normalization caveat.
- `box_lower_bound`: box, inside terms, projections, matching, restricted
  dense tensor equals `<2>_4`.
- `theorem`: statement, upper/lower bound methods, verdict `proved`, exact
  value `2`.
- `proposed_case_B_audit`: valid parts, gaps, repair, verdict on sketch.
- `comparison`: committed data and exact cube certificate for
  `9/2^{4/3} > 3`.
- `sources`: CVZ v3 record (URL/version/DOI/Section 1.1/response ids/pdf hash/
  quote hash), CGS abstract context, failed fetch, committed sibling list.
- `open_ledger`: open problems and residual risks.
- `checks`: 10 checks, all `ok: true`.

Check names:
1. `startup_and_exact_contract`
2. `structural_support_coefficients_and_ranks`
3. `wedderburn_and_pauli_slices`
4. `slice_space_normal_form_M2_tensor_I2`
5. `case_A_elimination`
6. `case_B_elimination_and_counterexample`
7. `box_lower_bound_unit_2`
8. `theorem_Q_T_pauli_equals_2`
9. `proposed_case_B_audit`
10. `sources_and_open_ledger`

`tests/test_round18_q2_proof.py` independently recomputes the cardinal
certificates (support/coefficients/flattening ranks, Wedderburn product table
and basis rank, slice determinants and `Q0,Q1s` identity, `M_2 tensor I_2`
span, Case-A label patterns and compression rank example, `F_2` orthogonality
counts, rank-one spanning counterexample, box restriction, comparison cube
inequality) and checks schema, manifest hashes, deterministic rebuild and
hygiene (no floats/RNG/clock/sibling imports).

---

## 8. Sources with exact versions, URLs and theorem/definition numbers

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018), J. Amer.
   Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>, PDF
   <https://arxiv.org/pdf/1709.07851>. Fetched response ids:
   `my0rzcf39j4r3w` (abstract), `my0rzo1cgu5ld1` (PDF text; local text
   sha256 `88bba3bce34f8d4ed85264fa6cc0693cdc2f1f57195762c237331ee2a1642ac6`).
   Used: **Section 1.1** definitions of restriction `f >= g`, tensor product,
   unit tensor `<n>`, subrank `Q(f)=max{s: <s> <= f}`, and asymptotic subrank
   `Q~(f)=lim_n Q(f^{tensor n})^{1/n}`. Normalized quote:
   "subrank `Q(f) = max{s in N | <s> <= f}`, asymptotic subrank
   `Q~(f) = lim_{n->infty} Q(f^{tensor n})^{1/n}`", quote sha256 recorded in
   `results.json sources.primary[0].normalized_quote_sha256`.
2. **M. Christandl, F. Gesmundo, J. Zuiddam**, *A Gap in the Subrank of
   Tensors*, arXiv:2212.01668v2 (24 Nov 2023), SIAM J. Applied Alg. Geom.
   7(4) (2023) 742–767, DOI 10.1137/22M1543276,
   <https://arxiv.org/abs/2212.01668>. Fetched abstract response id
   `my0rzmgcotm7fc`; **context only, not used for the proof**.
3. **Failed/unused fetches.** `https://toc.cs.uchicago.edu/articles/v017a002/v017a002.pdf`
   failed DNS and is recorded unused. A search summary about `Q(M_2)` was
   internally inconsistent and was not used for any claim.
4. **Committed Round-17 lanes read as text/JSON/TSV data only (no imports):**
   `experiments/round17_k4_subrank/{notes.md,claims.tsv}` (claims `R17K4-08`
   and `R17K4-07`, `R17K4-09`, `R17K4-10` context), and
   `experiments/round17_pauli/{notes.md,claims.tsv}` (claims `R17PAULI-05`,
   `R17PAULI-06`, `R17PAULI-16`). No sibling module was imported or edited.

**Novelty note.** The definition of restriction/subrank and the asymptotic
spectrum framework are from CVZ/Strassen; the exact slice-space normal form,
the two case eliminations, the core obstruction lemma and the audit of the
proposed Case-B sketch are proved/verified independently in this lane. No
priority claim is made, and no quantum/physics/biology/theory-of-everything
claim is asserted.

---

## 9. Reproduction, deterministic checks, residual risks

`python3 -m experiments.round18_q2_proof.run_all` writes
`data/results.json` and `manifest.json` containing SHA-256 hashes of the
results, of the seven owned files (`__init__.py`, `claims.tsv`, `core.py`,
`notes.md`, `run_all.py`, `sections.py`, `tests/test_round18_q2_proof.py`),
results bytes and the declared caps. `tests/test_round18_q2_proof.py` checks
schema/prefix/owner/round, the 11-claim ledger, allowed statuses, absence of
floats/RNG/clock/sibling imports in the lane modules and of float or
`Fraction(` text in results JSON, manifest hashes, deterministic rebuild
equality, and independent recomputation of the cardinal exact certificates.

Residual risks / open ledger are recorded in `results.json open_ledger` and
summarized in Section 0.5 and Section 6. The most important are: exact `Q~`
remains open; the upgrade from committed `[2,3]` to exact `2` should be
independently audited before a manuscript promotion; the proof is in
characteristic zero and not claimed in characteristic `2`; the proposed
Case-B kernel/block argument is not accepted as written (a replacement lemma
is used); and one external fetch failed DNS while an inconsistent secondary
search summary was discarded.
