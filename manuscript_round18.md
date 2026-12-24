# Irreducible tensor and cellular-spacetime structure invisible to complete bipartite information

**Round-18 manuscript** · goal `my0rmxio-n1hkoc` · repository
`causal-fabric` (commit series from `a660db8`; sustained integration state
with 83 registered Round-18 lanes and independent audits). All finite arithmetic in the cited lanes is
exact; machine-readable certificates are under `experiments/round18_*` and
the integrated ledger `claims.tsv`. Proofs below are self-contained unless an
external theorem is explicitly cited with version and theorem number.

## Abstract

We report the independently audited results of the Round-18 campaigns on
whether the internal algebra and geometry of a multipartite tensor determine
costs invisible to its complete labeled bipartite spectra. We prove that the
Pauli-twisted copied-output tensor has exact single-copy subrank
`Q(T_pauli) = 2` over `C/Q` (four independent slice/rank proofs, upgraded from
the committed interval `[2,3]`), and re-prove and audit the exact value
`Q(M_2) = 2` for the `2 x 2` matrix multiplication tensor, with
`R(M_2) = border-rank(M_2) = 7`, `Q~(M_2) = 4`, and
`R~(M_2) = 2^omega`. We delimit the coherent extraction frontier with exact
witness thresholds `4,13,46,163,582,2076,7415,26483`: a quadratic subrank
bound `Q(b,a,c) <= (a+1)bc/(b+c)` and a new crossing-cut Sylvester bound
`2r^2-r <= N^2` make targets `n=1..5` impossible for `T_pauli`, while the
new crossing bound also makes targets `13` (`n=2`) and `46` (`n=3`)
impossible for `T_trivial`; targets `T_trivial n=4..8` and `T_pauli n>=6`
remain open, and a proposed general `Q(T_omega) <= N/2` proof is explicitly
refuted while the statement remains open. We prove a new Fourier/character
bound `Q(T_trivial^{(x)n}) <= 4^n-2` (char != 2) and audit the group-algebra,
four-party group-basis, partial-transpose, moment-polytope
`M(T)/Delta_T`, non-additive orbit-supremum, flat-majorisation-minimum /
Schur-concave maximisation and spectral-monotone no-go packages, introduce exact additive
non-multiplicative slice invariants (`maxrank`, `ncrank`) separating a new
matched all-cuts-flat pair, sharpen matrix-multiplication brackets (including
`Q(M_5) in [12,14]` and 61/64 exact rectangular formats), and prove extensive
cellular-spacetime causal-resource separations for cyclic/Rule-150 inverse
pairs, layout-minimized supports, nonlinear deterministic and
streaming-transducer processes, with independent source, heterodox,
manuscript and adversarial audits and preserved open problems.

---

## 1. Setting and notation

A `k`-party tensor is `T in V_1 (x) ... (x) V_k` over a declared field. The
restriction preorder is `S <= T` iff `S = (A_1 (x) ... (x) A_k) T` with
linear maps `A_i`; `<r>_k = sum_{j=1}^r e_j^{(x) k}`. The subrank is
`Q(T) = max{r : <r>_k <= T}`, and the asymptotic subrank is
`Q~(T) = lim_n Q(T^{(x) n})^{1/n}` (existence by Fekete/supermultiplicativity).
A universal spectral point is a normalized, restriction-monotone,
direct-sum-additive, tensor-multiplicative functional `phi`; the asymptotic
spectrum `Delta(T)` is the image of universal spectral points and equals the
interval `[Q~(T), R~(T)]` (Vrana-Zuiddam, Thm. 1.1). For a nonzero tensor,
`rho_A(T) = Tr_{A^c}|T><T| / <T,T>` and `B(T)` denotes the complete labeled
family `(Spec rho_A(T))_{empty != A proper}` including zeros and
multiplicities. `M(T) = closure B(GL(V_1)x...xGL(V_k) . T)` and
`Delta_T = pi(M(T))`, where `pi` retains the one-party spectra.

**Field/arithmetic convention.** Integer/Fraction arithmetic is used for all
tensor, Gram, charpoly, rank and box certificates; cyclotomic/Gaussian
rationals are used only where stated (`Q(i)` for roots of unity/group
algebras, `GF(2)/GF(3)` for code/rank-locus checks). Floats are exploratory
only and never lane evidence. Every bounded search has a declared cap and
certifies finite facts only.

---

## 2. Exact Pauli single-copy subrank `Q(T_pauli) = 2`

### 2.1 Tensors and slice normal form

Let `G = F_2^2 = {0,1,2,3}` with XOR addition and bit encoding
`(a_1,a_2)=((a>>1)&1,a&1)`, and
`omega(a,b) = (-1)^{a_1 b_2}`. Define

```
T_trivial = sum_{a,b in G} |a,b,a+b,a+b>,
T_pauli   = sum_{a,b in G} omega(a,b) |a,b,a+b,a+b>.
```

Both have support `{(a,b,a+b,a+b)}` of size 16, `norm^2 = 16`, balanced
singleton marginals `4 I_4`, and seven canonical flattening ranks
`[4,4,16,4,16,4,4]` (mask order `1,3,5,7,9,11,13`). Define the four
`4 x 4` slice matrices

```
S_c = sum_{a+b=c} omega(a,b) e_a (x) e_b ,    T_pauli = sum_{c in G} S_c (x) e_c (x) e_c .
```

Then `L = span{S_c}` has dimension 4 and `S_c` are signed permutation
matrices (`det S_c = +-1`). Define the explicit integer matrices

```
Q0 = [[1,0,0,1],[1,0,0,-1],[0,1,1,0],[0,1,-1,0]],       det Q0  = 4,
Q1s= [[1,0,0,1],[1,0,0,-1],[0,1,1,0],[0,-1,1,0]],       det Q1s = -4,
```

and Pauli matrices `X_c` as `I_2, Z=diag(1,-1), X=[[0,1],[1,0]],
ZX=[[0,1],[-1,0]] indexed by `c=0,1,2,3`. Exact integer multiplication gives
for every `c`:

```
Q0^T S_c Q1s = 2 (X_c (x) I_2).                              (1)
```

The `X_c` form a basis of `M_2(C)`, so `L` is left-right equivalent to the
four-dimensional subspace `M_2(C) (x) I_2` of `M_4(C)`.

**Lemma 2.1 (slice-space normal form).** Let `A_0,A_1: C^4 -> C^3` have rank
3. Then the compressed slice space is

```
span{A_0 S_c A_1^T : c in G} = {U (X (x) I_2) V : X in M_2(C)}
```

for rank-3 matrices `U in C^{3 x 4}`, `V in C^{4 x 3}`, and conversely every
rank-3 pair `U,V` arises from rank-3 `A_0,A_1`.

*Proof.* From (1), `S_c = 2 Q0^{-T} (X_c (x) I_2) Q1s^{-1}`. Set
`U = A_0 Q0^{-T}` and `V = Q1s^{-1} A_1^T`; both have rank 3 because
`A_0,A_1` have rank 3 and `Q0,Q1s` are invertible. Since `{X_c}` spans
`M_2(C)` and `I_2` is fixed, the span is `{U (X (x) I_2) V}`. Conversely
given rank-3 `U,V`, choose `A_0 = U Q0^T` and `A_1 = (Q1s V)^T`. QED

Note that a literal equality with `M_2 (x) I_2` in the raw basis is false;
the explicit `Q0,Q1s` left-right equivalence is essential (audit D-record in
`round18_q2_audit`).

### 2.2 Core obstruction lemmas

**Lemma 2.2 (2x2 orthogonality).** If nonzero `b_1,b_2,b_3,d_1,d_2,d_3 in
C^2` satisfy `b_p . d_q = 0` for all `p != q`, then all `b_p` lie in one
line `L` and all `d_q` lie in `L^perp`; in particular `b_p . d_q = 0` for
all `p,q`.

*Proof.* `b_1 != 0` makes `b_1^perp` one-dimensional, so nonzero `d_2,d_3`
are proportional. Then `b_2,b_3 in (d_2)^perp` is one-dimensional, so
`b_2,b_3` are proportional; `b_1,b_2 in d_3^perp` puts all `b_p` in the same
line `L`. Finally `d_1 in b_2^perp = L^perp` and `d_2,d_3 in L^perp`. QED

**Lemma 2.3 (no rank-three diagonal compression).** There do not exist
rank-3 maps `U in C^{3x4}`, `V in C^{4x3}` such that `U (X (x) I_2) V` is
diagonal for every `X in M_2(C)`.

*Proof.* Let `u_p` be the rows of `U` and `v_q` the columns of `V`, reshaped
into `2 x 2` matrices `U_p`, `W_q` in `M_2(C)` using `C^4 = C^2 (x) C^2`.
Then `(U (X (x) I_2) V)_{pq} = u_p (X (x) I_2) v_q = <X, U_p W_q^T>` for the
nondegenerate trace pairing. Diagonalness for all `X` gives
`U_p W_q^T = 0` for all `p != q` (`(2)`). Rank `3` of `U` gives linearly
independent nonzero `U_p`; rank `3` of `V` gives linearly independent nonzero
`W_q`. If `rank(U_p)=2`, `W_q=0` for `q != p`, impossible; hence
`rank(U_p)=1`, and similarly `rank(W_q)=1`. Write `U_p = a_p b_p^T`,
`W_q = c_q d_q^T` with all factors nonzero. Then `(2)` gives
`(b_p . d_q) a_p c_q^T = 0`, so `b_p . d_q = 0` for `p != q`. Lemma 2.2
places all `b_p` in one line `L`, so every `U_p = a_p b_p^T` lies in the
2-dimensional subspace `{a b^T : a in C^2}` (fixed `b in L`), contradicting
linear independence of `U_1,U_2,U_3`. QED

### 2.3 Main theorem and proof

**Theorem 2.4.** Over `C` (also `Q`), `Q(T_pauli) = 2`.

*Proof.* *Lower bound.* In the coordinate box `A={0,1}`, `B={0,2}`, `C=D={0,3}` the
inside support terms are exactly `(0,0,0,0)` (coefficient `+1`) and
`(1,2,3,3)` (coefficient `omega(1,2)=(-1)^{0}=+1`). The four projections have
size two and form a matching; coordinate selection restricts `T_pauli` to
`<2>_4`. So `Q(T_pauli) >= 2`.

*Upper bound.* Suppose `<3>_4 <= T_pauli`, with maps
`A_0,A_1,A_2,A_3: C^4 -> C^3`. The singleton flattening rank of `<3>_4` is
3; that of the image is at most `rank(A_i) <= 3`, hence every `A_i` has rank
3. Define

```
x_c = A_0 S_c A_1^T in C^3 (x) C^3,   w_c = (A_2 e_c) (x) (A_3 e_c) in C^3 (x) C^3,
```

so that

```
sum_{c in G} x_c (x) w_c = sum_{p=1}^3 delta_p (x) delta_p,   delta_p=e_p (x) e_p.  (3)
```

Let `W = span{w_c : c in G}`. The right mode support of the right side is
`D_3 = span{delta_1,delta_2,delta_3}` (dimension 3), and the left mode
support is contained in `W`; equality of tensors puts `D_3 subseteq W`.
There are four vectors `w_c`, so `dim W in {3,4}`.

*Case dim W = 3.* Then `W=D_3`. A nonzero product vector `u (x) v` in
`D_3` must have `u,v` proportional to the same `e_p` (cross terms vanish).
Thus each non-zero `w_c` is a non-zero scalar multiple `gamma_c delta_{p(c)}`;
the labels `p(c)` cover `{1,2,3}` because `W=D_3`. Among four indices and
three labels some label `p*` occurs exactly once, at `c*` (explicitly verified
over all 60 valid patterns). Comparing the `delta_{p*}` coefficient in (3)
gives `x_{c*} = gamma_{c*}^{-1} delta_{p*}`, rank 1. But each `S_{c*}` is
invertible (signed permutation matrix), and
`x_{c*} = (A_0 S_{c*}) A_1^T`; Sylvester's rank inequality yields
`rank(x_{c*}) >= rank(A_0 S_{c*}) + rank(A_1^T) - 4 = 3+3-4 = 2`,
a contradiction.

*Case dim W = 4.* Then the `w_c` are linearly independent. Expanding
`delta_p = sum_c T_{p,c} w_c` and comparing coefficients of `w_c` in (3)
gives `x_c = sum_p T_{p,c} delta_p in D_3` for every `c`; in fact
`span{x_c}=D_3`. By Lemma 2.1 there are rank-3 `U,V` with
`span{x_c} = {U (X (x) I_2) V : X in M_2(C)} subseteq D_3`, so
`U (X (x) I_2) V` is diagonal for all `X`, contradicting Lemma 2.3.

Both cases are impossible; hence `<3>_4 <= T_pauli` has no solution and
`Q(T_pauli) <= 2`. Together with the lower bound, `Q(T_pauli)=2`. QED

**Independent verification and audit.** Three further lanes prove the same
value: `round18_q2_adv` (rank-one collinearity plus a 72-case exact `Q(i)`
affine-coset enumeration), `round18_geometry_compression` (rank spectrum
`{0,2,4}` plus a GF(3) 1600-class compression classification), and
`round18_coherent_construction` (duplicate-output contraction to `M_2`).
`round18_q2_audit` reconciles them and records 10 confirmed components, 4
qualifications, 2 refuted overclaims (literal raw-basis equality and the
naive "all individual slices singular implies singular span" inference), and
3 open items. In particular the proposed compression sketch's normalization
to `E_11 (x) I_2` requires a left-right equivalence, not conjugation (nilpotent
`E_12` cannot be conjugated to `E_11`), and the standalone rank-one-spanning
inference is false (`E_01,E_10,E_11` are rank-one and span the 3-dimensional
top-left-zero space); the theorem is closed by Lemma 2.2/2.3 instead.

**Consequences.** The committed lower bound `Q~(T_pauli) >= 9/2^{4/3}`
satisfies `(9/2^{4/3})^3 = 729/16 > 27 = 3^3`, so `Q~(T_pauli)>3` and
`2 = Q(T_pauli) < Q~(T_pauli)` is a strict single-copy/asymptotic gap.
`Q(T_trivial)=2` is imported from committed `R17K4-08`; the exact coherent
`Q~` of either tensor remains open in `[9/2^{4/3},4]`.

---

## 3. Exact `Q(M_2)=2`, rank seven, and the omega barrier

Let `M_m = <m,m,m> = sum_{i,j,k=1}^m E_{ij} (x) E_{jk} (x) E_{ki}` be the
matrix multiplication tensor (local dimension `m^2`). For `m=2`, `M_2` is
locally bit-swap equivalent to the CVZ graph tensor `T_2(C_3)`; `K_4 =
T_2(C_4)`; `M_2 (x) M_2 = M_4` under the Kronecker label map
`((i_1,i_2),(j_1,j_2)) |-> (2i_1+i_2, 2j_1+j_2)`.

### 3.1 Slice block identity and the two-cover argument

**Lemma 3.1 (slice block identity).** Let `S_a` be the four `A`-slices of
`M_2`. For coefficients `c=(c_0,c_1,c_2,c_3)`, after the row permutation
`(0,2,1,3)`,

```
S(c) = blockdiag(N,N),     N = [[c_0,c_2],[c_1,c_3]] = I_2 (x) N,
rank S(c) = 2 rank(N) in {0,2,4}.
```

In particular the four-dimensional slice space contains no rank-one matrix,
so `R(M_2) >= 5` (a rank-4 decomposition would require a 4-dimensional
slice space spanned by four rank-one matrices).

*Proof.* Direct support check: the basis slice supports are
`S_0:{(0,0),(1,2)}`, `S_1:{(2,0),(3,2)}`, `S_2:{(0,1),(1,3)}`,
`S_3:{(2,1),(3,3)}`; row permutation `(0,2,1,3)` sends `S(c)` to
`blockdiag(N,N)`. Rank identity is immediate; no nonzero rank-one element
since every nonzero `N` has rank 1 or 2. If `M_2 = sum_{t=1}^4 a_t (x) b_t
(x) c_t`, the `A`-slice space lies in `span{b_t c_t^T}` (dimension ≤4),
which is spanned by rank-one matrices and would contain a nonzero rank-one
element unless zero; contradiction. QED

**Theorem 3.2.** Over any field, `Q(M_2)=2`.

*Proof.* *Lower bound.* Coordinate subsets `S_1=[0,1]`, `S_2=[0,3]`, `S_3=[0,2]`
select inside terms `(0,0,0)` and `(1,3,2)`, a size-2 matching; exact
exhaustive `n=1` monomial search over 3375 box families gives maximum 2
(16 maximizers).

*Upper bound.* Suppose `<3>_3 <= M_2`, with rank-3 maps `A,B,C` and
`(A (x) B (x) C) M_2 = sum_{p=1}^3 E_{pp}$ in the diagonal slice basis.
Let `S subset M_4(C)` be the slice space. Target slices are
`D=span{E_{11},E_{22},E_{33}}`, and `D subseteq B S C^T`. Since
`I_3=E_{11}+E_{22}+E_{33} in D subseteq B S C^T` has rank 3, both `B` and
`C` have rank 3. By Lemma 3.1, `S={P^{-1}(I_2 (x) N)}`; writing
`B'=B P^{-1}` and `V=C^T`, choose `N_p in M_2(C)` with
`B'(I_2 (x) N_p)V=E_{pp}` for `p=1,2,3`.

If `rank N_p=2`, then `I_2 (x) N_p` is invertible and
`(I_2 (x) N_p)(im V)` is 3-dimensional; for `B':C^4 -> C^3` with
`ker B'=span{b}`, `rank B'|_U = dim U - dim(U cap span b) >= 3-1 = 2`,
contradicting `rank E_{pp}=1`. Hence `rank N_p=1`; factor
`N_p=u_p v_p^T` and put `A_p=B'(I_2 (x) u_p)` (3x2) and
`C_p=(I_2 (x) v_p^T)V` (2x3), so `E_{pp}=A_p C_p`. Both factors are nonzero
and Sylvester gives `1 >= rank A_p+rank C_p - 2`, so at least one of
`rank A_p`, `rank C_p` is 1.

At most one `p` has `rank A_p=1`: with `Q(u)=im(I_2 (x) u)`, equality
`rank A_p=1` means `b in Q(u_p)` (a 2-plane); two such `p,q` force
`b in Q(u_p) cap Q(u_q)`, which is zero for independent `u_p,u_q`, so
`Q(u_p)=Q(u_q)` and `B'` maps this common 2-plane to a line; `A_p C_p=E_{pp}`
and `A_q C_q=E_{qq}` force that line to be both `span e_p` and `span e_q`,
contradiction. At most one `p` has `rank C_p=1`: with
`K(v)=ker(I_2 (x) v^T)=C^2 (x) v^perp` (a 2-plane), `rank C_p=1` means
`K(v_p) subseteq im V`; two such give a nonzero intersection of two 2-planes
in the 3-space `im V`, but `K(v_p) cap K(v_q)=0` for independent `v_p,v_q`;
hence `v_p,v_q` are dependent, so `C_p,C_q` are proportional and their row
spaces are both `span e_p^T` and `span e_q^T`, contradiction. Thus at most two
of the three indices `p=1,2,3` can be covered by the two rank-1 branches,
contradiction. QED

**Audit and literature.** `round18_mm_audit` (24 checks: 15 confirmed, 6
qualified, 1 novelty refuted) independently verifies every step, finite-field
corroboration (GF(2) 3375, GF(3) 64000, GF(5) reduced 48672 triples; none
with rank-3 image), Strassen's 7-term decomposition, and `R(M_2)=Rbar(M_2)=7`
over `C/Q` (Landsberg Thm. 4.1 / Alder-Strassen) plus `R(M_2)>=5` from
Lemma 3.1. Novelty of `Q(M_2)=2` is refuted: it is implied by CLVW20
Proposition 15 (arXiv:1809.08185v2); the KMZ20 geometric-rank theorem gives
only `Q(M_2)<=Qbar(M_2)=GR(M_2)=ceil(3m^2/4)=3`. Hence
`Q(M_2)=2 < 3 = Qbar(M_2)`.

**Asymptotic endpoints and decoupling.** `Q~(M_2)=4` (Strassen/CVZ graph
theorem) and `R~(M_2)=2^omega` (CVZ graph tensor definition/via
`M_2^{(x)N}=M_{2^N}`). Thus `Delta(M_2)=[4,2^omega]`, `Delta(Delta_4)=[4,4]`,
and a universal spectral point separates `Delta_4=<4>_3` from `M_2` iff
`2^omega>4`, i.e. iff `omega>2`; via the committed 3-party realization
theorem (`round17_realize`), GP1-GP7 finite-metric geometric-price
separation is equivalent to `omega>2`. At the single-copy non-multiplicative
level the pair already separates unconditionally:
`Q(Delta_4)=4>2=Q(M_2)`, `R(Delta_4)=4<7=R(M_2)`, border rank `4<7`.
Padding by `<1>` does not decouple the spectral question (identical padded
flat profile `[4,4,4,1,4,4,4]`, spectral values preserved); classical GP1-GP7
geometry remains equivalent to spectral points. No proof of `omega>2` is
claimed.

---

## 4. Coherent extraction and the quadratic subrank bound

### 4.1 Exact target thresholds

Let `c = 2^{2 H_2(1/3)} = (729/16)^{1/3} = 9/2^{4/3}`. The least integer
`r_n > c^n` is the least `r` with `16^n r^3 > 729^n`. Exact integer
certificates give

```
(r_1,...,r_8) = (4,13,46,163,582,2076,7415,26483).
```

`Q~(T)>c` iff some `r_n` is attained by `Q(T^{(x) n})` (given the committed
Kleinberg lower bound `Q~>=c`). Exact class-K values `4^n` equal `r_1=4` at
`n=1` and exceed `r_n` for `n>=2`; they cannot obstruct any target.

**Finite and crossing obstructions.** `round18_coherent_obstruction` proves
`Q(T_pauli^{(x)2}) <= Q(M_4) <= 12 < 13`, target 13 impossible at `n=2`; the
stronger quadratic and crossing-cut bounds of Sections 4.2-4.4 supersede the
pre-wave-4 `[6,16]` trivial bracket (see Section 4.4).

### 4.2 Quadratic exact-subrank theorem

**Theorem 4.1 (CALG-1).** For every field `F` and positive integers `a,b,c`,
`Q(b,a,c) <= (a+1)bc/(b+c)`. For square `r`, `Q_r <= r(r+1)/2`; for even `r`,
`Q_r <= r(r+1)/2 - 1`.

*Proof.* Let `n=Q(b,a,c)` with witness maps `X:F^n -> F^{b x a}`,
`Y:F^n -> F^{a x c}`, `L:F^{b x c} -> F^n` satisfying
`L(X(x)Y(y)) = (x_i y_i)`. Extend to `K=F(T)`, write
`X_i=X(e_i)`, `Y_j=Y(e_j)`, and write output functionals as
`M |-> tr(M Z_l)`. The identity is

```
tr(X_i Y_j Z_l) = 1{i=j=l}.                                  (4)
```

The `X_i`, `Y_j`, `Z_l` are each linearly independent: a relation among
`X_i` tested against `Y_j,Z_l` isolates `c_j=0`; symmetrically.

**Generic basis lemma.** There is a basis `v_1,...,v_a` of `B` (dual
`w_1,...,w_a`) such that for every subset `I subset [a]` and coordinate form
`eps_i` of `K^n`, the dimension `dim U_I` (`U_j` = span of the `b` entries of
`X(x)v_j` as linear forms in `x`) and the membership `eps_i in U_I` depend
only on `|I|` and `i`; analogously for the `c` entries of `w_jY(y)`.

*Proof of lemma.* For each subset and augmentation, the ranks of the
measurement matrix and augmented matrix are maximal-nonzero-minor conditions.
Each corresponding polynomial in the basis entries (with denominators cleared
for `V_j` by a power of `det`) is nonzero somewhere on `GL_a`, because some
basis attains the maximal rank. The product of these finitely many nonzero
polynomials with `det` is nonzero on the infinite field `K`; choosing a basis
there attains all maxima simultaneously. Permuting the basis makes each
`k`-subset equivalent, so for a fixed augmentation the attained ranks and
membership depend only on `k`; `eps_i in U_I` iff augmented rank equals
original rank. QED

Define `t_i` = least `k` such that `eps_i in U_I` for `|I|=k` (independent of
`I`), and `u_i` analogously from `V_I`. Injectivity of `X,Y` gives
`1<=t_i,u_i<=a`.

**Lemma A.** `sum_i 1/t_i <= b`, `sum_i 1/u_i <= c`.

*Proof.* Put `d_k=dim U_I` and `m_k=#{i:t_i<=k}`. Fix a `(k+1)`-set `J`
and quotient out the same `m_k` forms known to lie in every `U_{J\{p\}}`.
The `k+1` images of `U_{J\{p\}}`, each of dimension `d_k-m_k`, span
`U_J` (dimension `d_{k+1}-m_k`). Selecting a basis of the quotient from the
union, each vector lies in `U_{J\{p\}}` for at least `k` choices of `p`
(all except its source index); counting incidences yields
`(k+1)(d_k-m_k) >= k(d_{k+1}-m_k)`, i.e.
`m_k/(k(k+1)) <= d_k/k - d_{k+1}/(k+1)`. Summing with
`1/t = 1/a + sum_{k=t}^{a-1}1/(k(k+1))` and `m_a=n` gives
`sum_i 1/t_i <= n/a + d_1 <= d_1 <= b`. Symmetry gives the `u` bound. QED

**Lemma B.** `t_i+u_i <= a+1` for every `i`.

*Proof.* Take `I` of size `t_i-1` with `eps_i notin U_I`. Choose `x` with
`x_i != 0` and `X(x)v_j=0` for `j in I` (a functional vanishing on the
common kernel lies in the row span `U_I`). If `u_i > |I^c|`, choose `y`
with `y_i != 0` and `w_jY(y)=0` for `j notin I`; then
`X(x)Y(y)=sum_j (X(x)v_j)(w_jY(y))=0`, contradicting the `i`-th readout
`x_i y_i != 0`. Thus `u_i <= a+1-t_i`. QED

By Cauchy-Schwarz `sum_i t_i >= n^2/b` and `sum_i u_i >= n^2/c`; using
Lemma B,

```
n^2(1/b+1/c) <= sum_i(t_i+u_i) <= n(a+1),
```

so `n <= (a+1)bc/(b+c)`. For `a=b=c=r`, `n<=r(r+1)/2`. If `r` is even and
equality holds, AM-GM `1/t_i+1/u_i >= 4/(t_i+u_i) >= 4/(r+1)` and
`sum(1/t_i+1/u_i)<=2r` force equality throughout: `t_i=u_i=(r+1)/2`, which is
not an integer for even `r`. Hence `Q_r <= r(r+1)/2 -1` for even `r`. QED

*Provenance/audit.* The statement appears in an unrefereed AI-generated
Hexagon note `hexagon:2612.04515v1`; `round18_coherent_algebra` reproves it
self-containedly; `round18_wave2_audit` confirms the argument modulo the
standard Zariski generic-basis lemma and records the unrefereed-source
caveat. Exact integer refinement certifies the strict-even values used below.

### 4.3 Consequences and remaining open status

Explicit matching witnesses for `M_r` (`r>=3`: cyclic derangement
`pi(i)=1+(i mod (r-1))` on `{1,...,r-1}`, triples `(0,i,i),(i,0,i),
(i,pi(i),0)`) combined with Theorem 4.1 give

```
Q(M_2)=2,  Q(M_3)=6,  Q(M_4)=9  exact;
Q(M_8) in [21,35], Q(M_16) in [81,135], Q(M_32) in [189,527],
Q(M_64) in [729,2079].
```

Duplicate-output contraction (apply the all-ones covector to party 3) gives
`Q_4(T_pauli^{(x) n}) <= Q_3(S_n)`, where `S_n` is the twisted group-algebra
structure tensor of `G_n`; exact Pauli matrices `I,X,Z,ZX` verify
`C^{chi_n}[G_n] ~= M_{2^n}(C)` by induction, so
`Q(T_pauli^{(x)n}) <= Q(M_{2^n}) <= 2^{n-1}(2^n+1)-1`. For `n=1..5` these
upper bounds are `2,9,35,135,527`, strictly below the targets
`4,13,46,163,582`; hence the first five Pauli targets are impossible. At
`n=6` the quadratic upper bound is `2079` vs `target_6=2076` (open); for
`n>=7` that bound exceeds the target, while the crossing bound below is
still weaker than the target. For `T_trivial`, the committed crossing-cut
rank gives `Q(T_trivial^{(x)n}) <= 4^n-1`, and the new crossing-cut Sylvester
theorem in Section 4.4 sharpens the upper bounds to
`3,11,45,181,724,2896,11585,46341` for `n=1..8`. Thus `T_trivial` targets
`13` (`n=2`) and `46` (`n=3`) are now also impossible; `n=4..8` remain open.
Certified lower bounds from tensor products of `<2>_4`, `<6>_4` include
`Q(T_trivial^{(x)n}) >= 2,6,16,36,96` for `n=1..5`, and
`Q(T_pauli^{(x)n}) >= 2,6,12,36,72`; hence
`Q(T_trivial^{(x)2}) in [6,11]` and `Q(T_pauli^{(x)2}) in [6,9]` after the
quadratic/crossing improvements (historical bounds `[6,16]`/`[6,12]` remain
valid weaker bounds). Exact boxes `<2>_4`, `<6>_4`, `<4>_4<=T(G_3)` (rational
character certificate at `N=8`), `<16>_4<=T_trivial^{(x)3}`,
`<12>_4<=T_pauli^{(x)3}` are certified; `T(G_m)` is not tight in the CVZ
sense for any `m>=1`.

**Refuted/open proposed theorem.** The wave1 coherent-construction lane
proposed Theorem 1 (forward duplicate-output reduction) and Theorem 2
`Q(T_omega)<=N/2`. The independent `round18_coherent_audit` refuted the
forward proof lemma `span{u_c}=D_r` by the exact `Mat_2 (x) Mat_2`
counterexample `T_1=E_11,T_2=E_22,T_3=E_11`,
`u_1=E_11+E_12,u_2=E_22,u_3=-E_12`: `sum T_c (x) u_c =
E_11 (x) E_11 + E_22 (x) E_22` but `dim span{u_c}=3>2` and `u_1` is
non-diagonal. The converse of Theorem 1 remains proved/certified; Theorem 2
and all dependent upper bounds (`Q<=2^{2n-1}`, n=2 `[6,8]`, n<=6 witness
obstruction, exact `Q(T(G_3))=4`) are OPEN/removed from promoted claims.
All lane artifacts/manifest/notes were reconciled post-rejection.
Unconditional status: `Q~` open in `[9/2^{4/3},4]`; no coherent advantage
over the monomial rate is proved or refuted.

### 4.4 Crossing-cut Sylvester theorem, group-algebra bound, and reconciled frontier

**Theorem 4.2 (CN6-1 crossing-cut Sylvester bound; `round18_coherent_n6`).**
For every `m>=1`, `G=F_2^m`, `N=2^m`, and every phase
`omega:G x G -> K\{0}` with all entries nonzero, every restriction
`<r>_4 <= T_omega` satisfies

```
2 r^2 - r <= N^2,     Q(T_omega) <= r_max(N) = floor((1+sqrt(1+8N^2))/4).
```

*Proof.* Flatten `<r>_4 <= T_omega` across `{02}|{13}`. The unit tensor has
flattening rank `r`; the crossing flattening of `T_omega` is a weighted
permutation matrix (`(a,a+b) <-> (b,a+b)` with nonzero weights) of rank `N^2`;
singleton flattening rank `N` forces every local map `A_i:K^N -> K^r` to have
rank `r`, so `A_0 (x) A_2` and `A_1 (x) A_3` each have rank `r^2`. Sylvester's
inequality gives `r >= r^2+N^2+r^2-2N^2 = 2r^2-N^2`. QED

For `T_kind^{(x)n}` (`N=4^n`) this gives `r_max(1..8) =
3,11,45,181,724,2896,11585,46341`; in particular
`2*11^2-11=231<=256<276=2*12^2-12` and
`2*45^2-45=4005<=4096<4186=2*46^2-46` certify that targets 13 and 46 are
impossible for `T_trivial` at `n=2,3`. The class-structured (selector /
converse-reduction) family satisfies the tighter `r <= N/2` bound, tight at
`N=4,8`; the character-diagonal pair-class family satisfies
`r <= min(m+1,2^{m-1})` with `<4>_4<=T(F_2^3)` and `<5>_4<=T_trivial^{(x)2}`
certified, so the `N=8` certificate does not scale. `Q(M_5) in [12,14]` from
`round18_mm_rank_sandwich` improves the Pauli/target margins; the explicit
`Q(M_5)<=14` is from the quadratic formula and `Q(M_5)>=12` from coordinate
boxes. General `Q(T_omega)<=N/2` remains OPEN (not proved by the class
reduction; the forward lemma is refuted).

**Theorem 4.3 (CGA-1 Fourier/character bound; `round18_coherent_group_algebra`).**
Over every field `F` with `char F != 2` and every `n>=1`,
`Q_F(T_trivial^{(x)n}) <= 4^n-2`.

*Proof.* Exact Fourier-domain characterization:
`<r>_4 <= T_trivial^{(x)n}` iff spanning tuples give
`(1/D^2) sum_u R_u (x) T_u = sum_s E_ss (x) E_ss`, `D=4^n`,
`R_u=x_u y_u^T`, `T_u=sum_{v+w=u} z_v (x) w_w`; a rank/support analysis of
the WHT operator `Psi` (`rank Psi >= D-1`; rank `D-1` forces disjoint
supports `f_q` with Fourier support `<=3` hence support `>=D/2`, contradicting
`(D-1)D/2 > D`; rank `D` forces a coordinate partition `(2,1,...,1)` or one
extra coordinate, eliminated by exact `2x2` principal-minor character
coefficient identities). The same lane proves the asymptotically exact
no-go `lim_n Q(M_{2^n})^{1/n}=Q~(M_2)=4`, rank/border-rank/slice/cut
blindness for both twists at all `n`, and `p=3,5` analytic-rank comparisons.
For `n=2` this gives `[6,14]`, superseded here by `[6,11]` from Theorem 4.2. QED

**Reconciliation ledger.** Historical claims in
`coherent_obstruction`, `coherent_algebra`, `coherent_trivial_n2`,
`coherent_audit`, `coherent_construction`, `coherent_n2_exact`, and
`coherent_group_algebra` stated target 13 open for `T_trivial` at their
snapshots; these are explicitly superseded by `R18CN6-03/04` and retained as
historical bounds with update notes. Current unconditional verdicts:
`T_pauli` targets `n=1..5` obstructed (`2,9,35,135,527<4,13,46,163,582`),
`n=6..8` open (upper bounds `2079,8255,32895` all exceed targets `2076,7415,26483`);
`T_trivial` `n=1..3` obstructed (`2<4`, `11<13`, `45<46`), `n=4..8` open
with crossing uppers `181,724,2896,11585,46341` versus targets
`163,582,2076,7415,26483`. Exact `Q~(T_trivial/T_pauli)` remain in
`[9/2^{4/3},4]` and equality/coherent advantage remain open.

### 4.5 Exact `M_5`, rectangular formats and rank sandwiches

`round18_mm_rank_sandwich` proves the slice-space block theorem
`S(C)=blockdiag(C^T,...,C^T)` (`r` blocks), hence
`rank S(C)=r rank(C)` and `R(M_r)>=r^2+1` for `r>=2`; exact Kronecker
identities `M_r (x) M_s = M_{rs}`; and sharpens:

```
Q(M_5) in [12,14],  Q(M_7) in [18,27],  Q(M_8) in [21,35],
Q(M_16) in [81,135], Q(M_32) in [189,527],
Q(M_2)=2, Q(M_3)=6, Q(M_4)=9 exact;
17 <= R(M_3) <= 23,  31 <= R(M_4) <= 48,  Rbar(M_4) in [29,48],
R(T(G_3)) = Rbar(T(G_3)) = 64.
```

`round18_mm_frontier2` verifies 23-term `M_3` decompositions (Laderman and
Courtois–Bard–Hulme) and a rational 48-triad `M_4` decomposition over `Q`;
exact Koszul subspace ranks give `Rbar(M_n)>=2n^2-n` for `n=2,3,4,5`
(`6,15,28,45`) and `Rbar(M_{3,4,4})>=21`, with exact all-subspace
dimension-cap no-gos (`M_2:6<7`, `M_3:81/5` (ceil17), `M_4:30<31`,
`M_5:625/13` (ceil49), `(3,4,4):176/7`). Its own `Q(M_5)` interval is
`[12,15]` (explicit size-12 matching, integer-refinement upper 15; the cited
odd-side exclusion gives `[12,14]`), with `Q(M_{3,4,4})=8` exact by
`round18_mm_border3` (see below) and coordinate-box maxima `3,4,4,6,7,9,12`;
the rectangular table resolves all 64 formats with `1<=b,a,c<=4` exactly
(the snapshot's three open cyclic `(3,4,4)` windows `[7,8]` are closed in
Section 4.8); the `min(a,b,c)=1` family has exact
`Q=Qbar=min`, `R=Rbar=R~=abc`, `Delta=[min,abc]`. Squared bounds
`M_9 in [36,45]`, `M_16 in [81,135]`, `M_25 in [144,325]`; exact omega
brackets `2^omega<6`, `3^omega<14`, `4^omega<27`, `5^omega<46`,
`8^omega<139`; matched-pair separation iff `omega>2`, no proof of `omega>2`.
KRMs/Koszul/GR/Qbar no-gos: class K blind for `Delta_{n^2}/M_n` (`n=2..5`);
`GR` and `Qbar` fail spectral axioms (`3<4`, `9!=12`); normalized Koszul
functional fails at least normalization/raw-additivity; no matched diagonal
partner for non-square rectangular formats. `R(M_2)=Rbar=7` and
`Q~=4,R~=2^omega` remain; KMZ border/geometric-rank formulas give strict gaps
`2<3,6<7,9<12,14<19`.

`round18_mm_higher` closes the Koszul single-flattening dimension cap for
square `M_n` as `2n^2-2` (even `n`) and `2n^4/(n^2+1)` (odd `n`), verified
for `n=2..10` (reproducing `6,81/5,30,625/13`; ceiling `<2n^2-1` even,
`=2n^2-1` odd, never `2n^2`). An exhaustive 4096-projection check (2520
full-rank) gives `rank_GF2 K_1(P M_2)=12=min dim`, certifying
`Rbar(M_2)>=6`; a 16-format cap catalogue is recorded (e.g.
`(3,4,4)=176/7`, `(9,16,16)=35328/89`, `(3,3,5)=27`, `(4,4,9)=135/2`).
The asymptotic quadratic bound equals the gauge value:
`lim_k [quadratic on M_{b^k,a^k,c^k}]^{1/k}=abc/max(a,b,c)=min(ab,ac,bc)`,
so finite quadratic improvements are integrality-only. New exact subrank
values `Q(M_{2,2,5})=4`, `Q(M_{2,2,6})=4`, `Q(M_{2,3,5})=5`,
`Q(M_{2,3,6})=6`, `Q(M_{2,4,5})=6`; open windows `Q(M_{3,3,5}) in [6,7]` and
`Q(M_{3,4,4}) in [7,8]`. Tensor-power lower bounds sharpen
`Q(M_9) in [36,45]` (cited 44), `Q(M_16) in [81,135]`,
`Q(M_25) in [144,325]` (cited 324), `Q(M_32) in [189,527]`,
`Q(M_64) in [729,2079]`; the `M_64` lower improves the prior `189`. These
are exact finite bounds and no proof of `omega>2` is claimed.

**Rectangular catalogue and scoped `M_{3,3,5}` obstruction (`round18_mm_windows6`).**
All `216` formats in `[1..6]^3` are tabulated with exact quadratic-integer
refinement, flattening, min-cut and cited complex KMZ `Qbar=GR` values:
`105` rows are exact (91 min-dimension-one symbolic equalities, 9 own verified
clean coordinate witnesses, 5 cited committed lower bounds) and `111` remain
open with exact upper bounds and recorded lower bounds. `Q(M_{3,3,5})` stays
in `[6,7]`: a size-6 clean coordinate witness and binding refinement at
`s=4,n=7,j=2` (`28=3*6+5*2`) are certified, and equality forces exactly three
`(t,u)=(3,1)` plus four `(2,2)` indices. A single-row/column rank-one ansatz
exhausts all `C(15,7)=6435` cell subsets: all have clique number `>=4`, `1710`
have no complete directed `K4`, `930` match the equality profile, and `210`
of those contain a complete directed `K4` (infeasible in dimension 3); this
is a scoped ansatz no-go, not a general restriction impossibility. `Q(M_5)`
remains `[12,14]` (own upper `15`, upper `14` cited via unrefereed HEXAGON26
odd-side exclusion), and rank brackets `R(M_3) in [17,23]`,
`R(M_4) in [31,48]`, `Rbar(M_3) in [17,23]`, `Rbar(M_4) in [29,48]` are
unchanged; the reported rank-47 `F_2` result is explicitly not a Q/C result
and remains search-index-only provenance.

### 4.6 Diagonal-incidence and monomial no-gos (`round18_coherent_frontier2`)

**Theorem 4.4 (CF2-1 diagonal-sparsity no-go).** For `T_omega` on `G=F_2^m`
of order `N`, let `w_c=(A_2 e_c)(x)(A_3 e_c)` and
`t_c=#{i:(w_c)_{ii}!=0}`. Any restriction `<r>_4<=T_omega` satisfies
`r <= max((N+1)/2, (1/2) sum_c t_c)`; if every output slice has at most one
nonzero diagonal entry, then `r <= N/2` for even `N`.

*Proof.* The coefficient identity at `i=j` gives
`E_ii = sum_c (w_c)_{ii} x_c`, so `S_i={c:(w_c)_{ii}!=0}` is nonempty. If
`S_i={c_0}`, then `x_{c_0}` is a nonzero scalar multiple of `E_ii` (rank 1),
while `rank(S_{c_0})=N`; Sylvester applied twice gives
`1 >= r+N+r-2N = 2r-N`, so `r<=(N+1)/2`. Otherwise every `|S_i|>=2`, and
summing gives `2r <= sum_i|S_i| = sum_c t_c`, so `r<=(1/2)sum_c t_c`. Under
`t_c<=1` the sets `S_i` are disjoint, hence `sum_c t_c<=N` and the stated
`r<=N/2` follows (even `N`: `2r<=N+1` implies `2r<=N`). QED

The bound is tight at `N=8` (`r=4`, rational certificate) and `N=4` (`r=2`).
For open targets at `n=4,5,6` it forces `sum_c t_c >= 2r`, i.e. diagonal
excess `2r-N=70,140,56` and some slice with `t_c>=2`; it does not obstruct
the targets alone.

**Theorem 4.5 (CF2-2 monomial/coordinate-box bound).** Every coordinate-box /
monomial restriction `<r>_4<=T_omega` satisfies `r(r-1)<=r(N-r)`, hence
`r<=(N+1)/2` (`N/2` for even `N`).

*Proof.* Exact box maxima are 2 at `N=4` and
`N=8` (136,419 matchings checked at `m=3`). At `T(G_3)` (`N=8`) the exact
coordinate-box maximum is 2 while the coherent value is `4=N/2`, exhibiting a
coherent-over-monomial gap; combined with the Kleinberg bound
`K(n)=6 C(2n,floor(2n/3))`, the bound `min(N/2,K(n))` obstructs targets
`n=1..8` and `n=13..24` (exceptions only `n=9,12` in `1..24`). Every
linear-in-`N` bound (`r_max`, `N/2`, `D-1`) has base 4, so none can prove
`Q~=c<4`; the coherent endpoint remains in `[9/2^{4/3},4]`. `Q(M_5)` is
re-certified in `[12,14]`; the 64-format rectangular table has 61 exact and
only cyclic `(3,4,4)` open; squared bounds `M_9 in [36,45]`,
`M_16 in [81,135]`, `M_25 in [144,325]` are certified. No new general upper
bound for `T_trivial^{(x)4}` target 163 or `T_pauli^{(x)6}` target 2076 and no
new coherent lower bound is obtained. QED

### 4.7 Structured √N bounds and tight witnesses (`round18_coherent_structured`)

Three structured families have sharp exact upper bounds `r <= sqrt(N)`
(verified via Fourier-block rank/signature certificates): (CSTR-1)
coset-structured diagonal-output restrictions satisfy `r <= |H|`; (CSTR-2)
singleton-output subgroup family with trivial twist has `r <= sqrt(N)`;
(CSTR-3) affine-subspace character-diagonal family with trivial twist has
`r <= sqrt(N)`. Exact rational tight witnesses exist at `N=4,r=2` and
`N=16,r=4` for all three families (slice identity and full-support contraction
verified), giving tight tensor-power bounds `r=2^n=sqrt(4^n)`. Consequences:
all-`n` target no-go for the √N families (`c>2`) and pair-class character
family (`c>3`); the `N/2` obstruction table is exact for `n=1..6` and not
`n>=7`; exact certificates reproduce the `n=1 <2>_4`, `n=2 <6>_4`, `N=8,r=4`
character and `N=16,r=5` pair-class boxes. No structured witness `r>=7` at
`n=2` and no `n=3/4` lower-bound improvement (tight √N families give `4,8`
versus current lower bounds `16,36` for trivial; `12` Pauli at n=3). The
coherent-vs-monomial gap is exhibited at `T(F_2^3)` (box max 2 vs coherent
`4`), while at `N=16` the box maximum is exactly 6 (CRM-1), pair-character 5,
tight √N 4, diagonal upper 8, general upper 11 (trivial)/9 (Pauli).

### 4.8 Exponent-2 monomial and character-rowspace obstructions (`round18_coherent_rank_methods`)

**Theorem 4.6 (CRM-1 exponent-2 monomial bound).** For `T_omega^{⊗n}`
(`N=4^n`), every coordinate-box/monomial restriction satisfies
`3(r-1) <= N-1`, hence `r <= floor((N+2)/3)`. The bound is sharp at `N=4`
(`r=2`) and `N=16` (`r=6`, exact box contractions for both twists),
**settling the previously open `N=16` box maximum at 6**; it gives a new
monomial target obstruction at `n=9` (`floor((4^9+2)/3)=87382 < 94586 =
target_9`). *Proof:* the exact support-matching/box-intersection count in
`round18_coherent_rank_methods` (CRM-1) yields `3(r-1)<=N-1`. QED

**Theorem 4.7 (CRM-2/3 structured and single-cut caps).** For `T_trivial`,
every one-sided character-rowspace restriction satisfies `r<=(N+1)/2`
(`N/2` even), with exact `N=4,8` certificates and an `r=2` mixing-lemma grid
check; it obstructs structured target witnesses for `n=1..6`. The single-cut
Sylvester cap `r_max(N)` holds for all `n`, with exact `n=1` crossing ranks
and `n=1,2` bijection checks; it gives `181>163` at `n=4` and `2896>2076` at
`n=6` (not obstructing those targets). *Proof:* rowspace rank count and the
crossing-flattening Sylvester argument already used in Theorem 4.2. QED

Additional exact caps from the same lane: self-contained slice rank
`SR=N`, partition rank capped by `N`, contraction geometric-rank caps
`256` (trivial `n=4`) and `3072` (Pauli `n=6`), and Koszul/Young flattenings
are border-rank lower-bound methods under the determinantal/cactus barrier,
not `Q` upper bounds. Consequently `T_trivial^{⊗4}` target `163` requires a
non-monomial, non-character-rowspace restriction (diagonal excess 70), while
`T_pauli^{⊗6}` target `2076` lies in the window `[216,2079]` (margin 3,
diagonal excess 56) and the `CALG-1` feasible multiset of size `2079` has
`sum(1/t)=sum(1/u)=4223/66<64`. All open windows remain open.

**Exact `Q(M_{3,4,4})=8` and the infinite family `Q(M_{m,3,m})=2m`
(`round18_mm_border3`).** All three cyclic permutations of `(3,4,4)` have
subrank exactly 8, closing the last rectangular window: an explicit rational
restriction `<8>_3<=M_{3,4,4}` contracts canonically to
`diag(8,1,2,2,4,20,35,56)` (max entry 42, all constants nonzero), with upper
bound 8 from quadratic/integer refinement at `(4,3,4)`; the witness is
non-coordinate (coordinate box maximum remains 7). More generally
`Q(M_{m,3,m})=2m` for every `m>=3` (symbolic non-degeneracy/eigenvalue
compatibility plus exact witnesses `m=3..8`; all three leg orientations at
`m=3..6`), with the sharp exception `Q(M_{2,3,2})=Q(M_{2,2,3})=3<4`.
At `(4,3,4)` equality-case structure forces pairwise complementary 4-planes
(`U_dims=[4,4,4]`, pair sums `[8,8,8]`), rank-one `Z_l`, and
`s_1 lambda_1+s_2 lambda_2=-1`. Asymptotic windows improve:
`Q~(M_{3,4,4}) in [8,12]`, `Q~(M_{m,3,m}) in [2m,3m]` with
`Qbar_C=GR_C(M_{m,3,m})=3m-2` (`10` for `(3,4,4)`); `Q(M_{3,3,5}) in [6,7]`
remains open; no improvement for `Q(M_5)`, `R(M_3)`, `R(M_4)` or border
ranks, and no `omega>2` claim. The equality-case derivation uses the standard
generic-basis Zariski-density lemma and exact rational checks; the upper
bound uses the unrefereed Hexagon-derived quadratic bound while the witness is
unconditional.

**Monomial rate and support-functional pinning (`round18_coherent_asymptotic3`).**
Coordinate boxes of `T_omega(F_2^m)` are in exact bijection with
tri-colored sum-free sets for every all-nonzero phase, so the box maximum
`T(m)` is twist-independent. Exact values/ranges: `T(1)=1, T(2)=2, T(3)=2`
(bounded 630-case exhaustion, sharpening the CRM-1 bound), `T(4)=6`,
`T(5) in [6,11]`, `T(6) in [12,22]`; boxes `m=2 (r=2)` and `m=4 (r=6)` are
contracted exactly for both twists. By KSS+Kleinberg,
`lim_m T(m)^{1/m} = theta = 3/2^{2/3}` (exact certificate
`2^{m-k} C(m,k) <= 3^m`, `k=floor(m/3)`), so the tensor-power monomial rate is
`theta^2 = c = 9/2^{4/3}`. Thus **`c` is exactly the monomial rate**, and
`Q~ > c` iff coherent restrictions beat coordinate boxes at the exponential
rate. Strassen's upper support functional is pinned:
`rho^theta(T_omega^{(x)n}) = 2n` bits and
`zeta^theta(T_omega^{(x)n}) = 4^n` for every `theta in P([4])` and every
basis; hence `Q(T^{(x)n}) <= 4^n` and `Q~ <= 4`. Single-party marginals are
`rho_j=I/N`, so every CVZ quantum functional satisfies
`F_theta(T_trivial)=F_theta(T_pauli)=4` for all `theta in P_s(B)`, and all
four gauge points are 4; no explicit CVZ universal spectral point can
certify `Q~<4`. New scoped no-gos: the balanced coset-pair class-structured
family at `r=N/2` is empty for `N>=4` (Fourier inversion forces a diagonal
matrix of rank `r` vs rank `<=1`; the tight `N=8`/`N=4` certificates lie
outside), and two-sided character-spanned rowspaces with singleton diagonal
output classes require `t=|P cap P'| >= r+1` for `r>=2` (16 `r=2`, 512 `r=3`
sign matrices certified). Finally `Q~(T^{(x)k})=Q~(T)^k`; target attainment
iff `Q~>c`; `Q~(T_trivial)=theta_*^2`, `theta_*=lim a_m^{1/m}` with
`a_m=Q(T(F_2^m))`; best certified finite rates are
`theta_* >= 4^{1/3}=2^{2/3}`, `Q~ >= 2^{4/3}` (cubes `16<729/16`), strictly
below asymptotic `c`. Open targets `T_trivial n=4` (163 in `[36,181]`) and
`T_pauli n=6` (2076 in `[216,2079]`) are not closed; `Q~ in [c,4]` unchanged.

**Exact coherent witness search results (`round18_coherent_witness4`).**
No new rational coherent restriction above the committed boxes was
constructed; no improved finite rate above `theta_* >= 2^{2/3}` /
`Q~ >= 2^{4/3}` is certified, and the open targets `T_trivial^{x4}` (163 in
`[36,181]`) and `T_pauli^{x6}` (2076 in `[216,2079]`) remain unchanged. The
lane exactly re-certifies the `n=1` (`r=2`) and `n=2` (`r=6`, both twists)
boxes, the `N=8,r=4` character certificate, and the `n=1` tensor square
(`r=4`) with Fraction map strings and zero direct/compressed contraction
mismatches. It records the exact finite-rate threshold table
`m=2..10: 3,5,7,11,17,26,41,65,102` (tensor thresholds `r>=7,17,41,102` for
`n=2..5`), crossing/structured caps, slice-dimension certificates, and
candidate necessary-condition counts (`3,55,1176,23436`; Pauli
`55,45,21`). No numerical/optimization evidence is promoted; all arithmetic
is exact int/Fraction.

**Coherent output-slice and character-ansatz bounds (`round18_coherent_bounds5`).**
For a restriction `<r>_4 <= T_omega` on `G=F_2^m` with `N=2^m` and output
slice matrices `w_c=(A_2e_c)(A_3e_c)^T`, every nonzero `lambda in ker(lambda
|-> sum_c lambda_c w_c)` satisfies `|supp(lambda)|<=2(N-r)` (over an infinite
field `dim ker<=2(N-r)` and `d_w>=2r-N`), tight at `N=8,r=4`. Combined with
`d_x+d_w<=N+r` and `d_x>=2r-N` this package only yields `r<=N` and cannot
beat the trivial bound. On the one-sided character ansatz `A_0=C` times
character rows, `C` is forced to be monomial and with `t=dim span{p_i}`,
`s=N/2^t` one has `2r<=2^t+N/2^t`; at `N=8` the family caps at `r=4`, so it
cannot realize `<5>_4<=T(F_2^3)`. Exact boxes are re-certified for both
twists, and an in-lane pair-class certificate gives `<5>_4<=T_trivial^2`
(`p=[15,7,11,13,14]`, `delta=[15,8,4,2,1]`, `M=I_5+J_5` over `F_2`, pairs
`(0,15),(1,9),(2,6),(5,7),(10,11)`), escaping the character family (full
Fourier support). All frontier bounds and open targets are unchanged.

---

## 5. Algebraic separation, moment polytopes and spectral no-gos

### 5.1 Four-party group-basis tensors

For a finite group `G` of order `d>=2` and unit-modulus normalized 2-cocycle
`alpha`, define

```
T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab,(ab)^{-1}>.
```

**Theorem 5.1 (universal flat profile; `round18_algebraic_sep`).**
`T_{G,alpha}` is balanced, concise, connected, with support `d^2` and for
every nontrivial cut `A` the reduced Gram is flat with rank and eigenvalue:

| cut type | rank | nonzero eigenvalue |
|---|---|---|
| singleton | `d` | `1/d` |
| `{0,1}|{2,3}` and complement | `d` | `1/d` |
| `{0,2}|{1,3}` and `{0,3}|{1,2}` | `d^2` | `1/d^2` |
| three-party cuts | `d` | `1/d` |

*Proof.* All `d^2` amplitudes have modulus 1. For a singleton `{0}`, terms
with fixed `a` give distinct `(b,ab,(ab)^{-1})` disjoint across `a`, so the
reduced Gram is `d I_d`, normalized `I_d/d`. For `{0,1}|{2,3}`, row `(a,b)`
has unique nonzero column `(ab,(ab)^{-1})` and each of `d` columns has `d`
rows, giving rank `d`, flat `1/d`. For crossing `{0,2}|{1,3}`, row `(a,ab)`
determines `b=a^{-1}(ab)` and column `(b,(ab)^{-1})`; the flattening is a
weighted permutation matrix with unit moduli, so its Gram is a permutation of
`I_{d^2}` (rank `d^2`, flat `1/d^2`); `{0,3}|{1,2}` is symmetric. Complement
cuts have the same nonzero spectrum. All ranks exceed 1 for `d>=2`, giving
connectedness; singleton rank equals local dimension, giving conciseness and
balance. QED

**Theorem 5.2 (exact rank/asymptotic rank; `round18_algebraic_sep`).** For
every such tensor, `R = border-rank = R~ = d^2` over `C`.

*Proof.* Support size gives
the upper bound `d^2`; the crossing `{0,2}` flattening has rank `d^2` (and is
a weighted permutation), giving lower bounds for rank/border/asymptotic rank.
Tensor powers have support `d^{2n}` and crossing flattening a weighted
permutation of rank `d^{2n}` by the same unique-reconstruction calculation;
`R(T^{(x)n})=d^{2n}` and `R~=lim (d^{2n})^{1/n}=d^2`. Thus the 4-party
group-basis family cannot give a rank or asymptotic-rank separation. QED

**Twisted algebras and cocycles.** For normalized 2-cocycles the twisted group
algebra `C^alpha[G]` has basis `u_g u_h = alpha(g,h)u_{gh}`; over `C` it is
semisimple and Artin-Wedderburn decomposes as `sum_pi M_{d_pi}(C)` with
`sum d_pi^2=|G|`. For finite abelian `G`, with
`beta(a,b)=alpha(a,b) alpha(b,a)^{-1}` and `R=rad(beta)`,
`C^alpha[G] ~= bigoplus_{|R| copies} M_{sqrt(|G|/|R|)}(C)`; a nondegenerate
`beta` gives `M_{sqrt(|G|)}(C)`. Exact certificates verify all products for
`C_4`, `F_2^2`, `F_2^3`, `D_4`, `Q_8`, `F_2^4`, `Z_3^2`: e.g. `C^4` for
trivial `C_4`, `M_2(C)` for the Pauli cocycle `q=a_0 b_1` on `F_2^2`, `M_4`
for the nondegenerate `F_2^4` cocycle, `M_3` for `Z_3^2`. For `F_2^r`,
normalized `+-1` cocycles have exact counts/dimensions (`r=2`:16; `r=3`:1024;
`r=4`:2^21 counted via rank-6 `beta` map, not enumerated). Over `U(1)`
phases the 16 `+-1` cocycles on `F_2^2` collapse to two LU classes (8
trivial, 8 Pauli); the 8 `+-1` sign-gauge classes are finer than LU.

**Theorem 5.3 (partial-transpose rank; `round18_algebraic_sep`).** For finite
abelian `G` of order `d` and any unit-modulus 2-cocycle,
`rank(rho_{01}^{T_1}) = d^2/|R| = d * d_alg^2`, where `d_alg=sqrt(d/|R|)`.

*Proof.* Each of the `d` blocks indexed by `r=b-a` is a character matrix of the
nondegenerate alternating bicharacter on `G/R`, satisfying `K K^* =
(d/|R|) I`; `d` blocks give rank `d(d/|R|)=d^2/|R|`. Exact full-matrix
checks for `d<=8`, exact block ranks for `d=9,16` give e.g. PT ranks 4 for
`T_trivial`, 16 for `T_pauli`, 32 for `F_2^3` `k=1`, 256 for `F_2^4` `k=2`,
81 for nondegenerate `Z_3^2`, 20 for `D_4/Q_8`. QED

Eleven matched-profile pairs
with different PT ranks are non-LU (PT rank is LU-invariant); e.g. `C_4`
trivial (4) vs `F_2^2` Pauli (16), `F_2^3` trivial (8) vs `k=1` (32),
`F_2^4` classes (16,64,256), `Z_3^2` (9 vs81). The sibling balanced
1-uniform rigidity lemma (non-LU => non-GL on balanced tensors) is **refuted**
by exact GHZ_3/GHZ_4 nonunitary invertible stabilizers
`diag(1,2),diag(1,1/2),I` (`R18AR-04`). Non-GL and single-copy
restriction-incomparability of these 11 pairs are instead proved by the
GL-invariant slice-space determinant factor pattern (`R18AR-06`: squarefree
for abelian trivial cocycle, quadratic squares for F2^2 Pauli/F2^3 k1/F2^4 k1,
fourth power for F2^4 k2, cube for Z3^2 nondeg, four-linear times squared
irreducible quadratic for D4/Q8) and full-rank singleton restriction rigidity
(`R18AR-08`). The Fourier support diagnostic is basis-dependent and not used
as a GL invariant. No asymptotic restriction class separation or
spectral/geometric separator is obtained; standard asymptotic restriction
among these pairs remains open (equal-copy separation holds for 10 pairs at
all n and the 11th at n=1), and 11 directed same-format degeneration
obstructions follow from determinant semicontinuity.

**Extended cocycle catalogue and exact PT-rank theorem (`round18_group_cocycle2`).**
For every finite group `G` and unit-modulus normalized 2-cocycle `alpha`, with
twisted group algebra `C^alpha[G] ~= bigoplus_i M_{d_i}(C)`, the exact
partial-transpose rank on the (01)|(23) Gram matrix is
`rank(rho_{01}^{T_1}) = sum_i d_i^4`; this extends the abelian formula
`|G|^2/|R|` and is verified on 14 exact records over orders 6,8,12,16
(including nontrivial Schur classes on `D_4` and `A_4` and the complex
order-4 cocycle `i^{a_2 b_1}` on `Z_4^2`), with PT ranks
`6,18,8,32,20,32,20,84,48,12,48,16,64,256`. The twisted Frobenius determinant
identity
`D_T(lambda)=epsilon (prod_b alpha(b,b^{-1})) prod_{rho in Irr(C^{alpha^{-1}}[G])} det(rho(z_lambda))^{deg rho}`
is verified on 4 exact probes per record; factor-pattern consequences include
squarefree iff commutative for trivial cocycle, guaranteed exponent `gcd_i d_i`,
and irreducible-quadratic `M_2` blocks via symmetric rank 4. All 14 records
have universal flat profiles `[d,d,d^2,d,d^2,d,d]` (4-party) and `[d,d,d]`
(3-party), Wedderburn certificates, and zero cocycle/representation violations.

### 5.2 Gauge-correct moment polytope and orbit-supremum hierarchy

Let `S_1` be the one-party reduced spectra map. `B(T)` is only `G_U`/LU
invariant: exact witness `GHZ_3` has profile `(1/2,1/2)` at every party, while
`D_2=(diag(1,2^{1/6}))^{(x)3} GHZ_3=|000>+sqrt(2)|111>` has profile `{1/3,2/3}` and is
`B`-matched to `W_3`. In contrast `M(T)=closure B(GL.T)` and
`Delta_T=pi(M(T))` are `G_GL`-invariant; `M(T)` is nonempty compact;
`Delta_T=pi(M(T))` for every `n`; for `n=3`, `pi` is a bijection; for `n>=4`
`pi` is not injective on profile points (the product of two Bell pairs and
`GHZ_4` have identical one-party `(1/2,1/2)` spectra but 2|2 ranks
`[1,4,4]` vs `[2,2,2]`). On the compact profile space, distinct compact sets
are separated by continuous functions, so

```
M(T)=M(S) <=> sup_{mu in M(T)} psi = sup_{mu in M(S)} psi  for all continuous psi.
```

`Delta_T` is a bounded rational convex polytope (cited theorem
`arXiv:2503.22633v1` Thm 1.2), so equality of `Delta_T` is equivalent to
equality of rational support functionals. Every CVZ lower quantum functional
`E_theta` and singleton upper functional are orbit-suprema, hence
`M`-determined. Restriction monotonicity `S<=T => M(S) subseteq M(T)` holds,
strictness holds on an exact example (`S<=GHZ_3` with profile ranks
`[1,2,2]` and party-0 rank1 marginals vs `GHZ_3`), while the converse fails
(generic `GL`-orbits share Kronecker polytopes when `abc>a^2+b^2+c^2`).

For `n=2`, `Delta_T` is the diagonal majorisation polytope of the squared
Schmidt spectrum; `Delta_T=Delta_S` iff squared spectra agree iff `GL.T=GL.S`
iff mutual restriction; rank is the only universal spectral point. For `n=3`,
the strict hierarchy `B < CVZ vector < M/Delta` is witnessed by `D_2` vs
`W_3` (uniform CVZ values `1` bit vs `log2 3-2/3`; separating support
functional `w=-(1,1,1)` has supremum `-3/2` vs `-2`) and by the explicit
rational regions `P1={(1/2,1/2,1/2)}`, `P2=conv(P1,(1,1/2,1/2))`, `P3=[1/2,1]^3`
where all entropy-suprema equal 1 bit while `w=e_1` gives `1/2,1,1`.
At tensor level, `Delta_4` and `M_2` have matched flat `[4,4,4]` and all CVZ
quantum values 4; the exact 6-term rational squared-weight tensor with
diagonal Grams `((1/2,1/2,0,0),(1/3,1/3,1/3,0),(1/4,1/4,1/4,1/4))` gives
`p_4=(u_2|u_3|u_4) in Delta(Delta_4)`, while `p_4 notin Delta(M_2)` is cited
`arXiv:2503.22633v1` Thm 1.4 (conditional, unrefereed preprint). Under
`omega>2`, `M_2 <= Delta_4` fails etc. No unconditional spectral separator
for a balanced matched-B pair is constructed.

### 5.3 Slice algebras, operator/matroid invariants, and no-gos

`round18_geometry_monotones` computes exact slice algebras for the primary
slicing `(0,1)|(2,3)`. Corrected (after the GF(4) audit): `T_trivial`,
`T_alt`, `<4>_4`, and `M_2`-like 3-party unit give `C^4` (dim4, centre4,
PI1, degree1); `T_pauli`, `K_4`, and the true `OA_plus/OA_minus` give
`Mat_4` (dim16, centre1, PI4; degrees 2,2,1,1; word spans
`[4,16,16]` for T_pauli/K4 and `[16,16,16]` for OA±). `MM2(0,2|1)=M_2`;
`T_x` is nonsemisimple (dim2, trace-form rank1, `A''` dim4). For
`OA_plus/OA_minus` corrected GF(4) multiplication (`omega^2=omega+1`) gives
profile `[4,16,16,4,16,4,4]`, PT rank 16, and `Mat_4` slice algebra; the
pre-audit GF(4) bug (`1*1=3`, making OA_plus equal T_trivial) and its
dependent claims are recorded as refuted historical verdicts and corrected.
Polynomial identities: `s_2=0, s_4=0` on `T_trivial` (checked 16 and 256
tuples), `s_2!=0, s_4=0` on `M_2` (`MM2(0,2|1)`, Amitsur-Levitzki minimal
degree 4), `s_4(E01,E12,E23,E30)=diag(1,-1,1,-1)` in `Mat_4`. If
`span(word length m)=A(T)` for some `m`, then the Kronecker-slice theorem gives
`A(T^{(x)n})=A(T)^{(x)n}` for all `n`; exact hypotheses `m*=1` for
`T_trivial,T_alt,<4>_4,OA_±` and `m*=2` for `T_pauli,K4`, with direct `n=2`
checks. All candidate invariants (`dim A`, centre, PI-degree, commutator
dimension, `nu`, PT rank, stabilizer dimensions, support size, max/min
flattening rank, rank-product functionals) fail at least one of
normalization/monotonicity/multiplicativity/additivity, so no new universal
spectral point is obtained. `Q~` and `R~` themselves are not spectral points:
the rectangular factorization
`M_2=<2,1,1> (x) <1,2,1> (x) <1,1,2>` has one-leg factors `Q~=1,R~=2`
while `Q~(M_2)=4` and `R(M_2)<=7<8` (exact Strassen 7-term identity).

**`round18_operator_matroids`** introduces, for a slice space `W subset M_n`,
`maxrank(W)=max{rank X: X in W}` and the non-commutative rank `ncrank(W)`
(Fortin-Reutenauer/derksen-Makam shrinkable-subspace characterization
`ncrank(W)=max_d rank(W{×d})/d`). Both are normalized, GL-invariant,
restriction-monotone and additive, but not multiplicative: exact witnesses
`W_row` (rank1 rows) and `W_col` (rank1 columns) have `maxrank=ncrank=1` and
`W_row (x) W_col` has `maxrank=ncrank=2`. They are therefore not universal
spectral points, yet `maxrank` separates the new exact matched all-cuts-flat
pair `T_sk` and `S_prime` in `C^3(x)C^3(x)C^3`: both have singleton Grams
`2I_3`, balanced, concise, connected, and identical reduced Gram
characteristic polynomials on all masks (`(L-2)^3` singleton,
`L^6(L-2)^3` pair, `L^26(L-6)` full), while `maxrank(T_sk)=2` (all slices
skew-symmetric 3x3, determinant zero) and `maxrank(S_prime)=3` (witness
`-(N1+N2+N3)` with determinant `-2`). Singleton ranks equal local dimension
3 force any restriction between them to be GL-equivalence; maxrank is
GL-invariant, so they are restriction-incomparable in both directions.
`ncrank` equals 3 on both; `maxrank <= ncrank < 2 maxrank` holds, attaining
`3/2` on the skew space via an explicit rank-6 `d=2` blow-up element. Exact
no-gos: `minrank` is not monotone (1→2), rank-locus counts are not monotone
(0→8 under a rank-1 projection), sheaf kernel incidence `iota` increases
(0→2), and trace-orthogonal dual invariants are anti-monotone. No new
universal spectral point or balanced geometric-price separator follows.

`round18_geometry_compression` independently proves the Pauli slice normal
form and rational Wedderburn compression (`P^{-1}M_aP=I_2 (x) rho_a`,
`rank S(c)=2 rank N` structures), the rank spectrum `{0,2,4},` the rank-3
compression no-go (GF(3) exhaustive classification of 1600 projective classes
with zero `D_3`-type images; symbolic case proof over Q/C), exact GF(3/5/7)
rank-locus distributions, evaluation-matroid contraction identities, minrank
and orthogonal-complement duality, and the regularized invariant `nu` with
`nu(A_trivial)=1`, `nu(A_pauli)=2`; both `A_trivial` and `A_pauli` are
balanced (`4I_4`), corrected after heterodox2. Minrank fails normalization and
restriction monotonicity, so no spectral point.

### 5.4 Group-algebra asymptotics, moment-polytope dynamics, and spectral no-gos

**Theorem 5.4 (group-algebra asymptotic spectrum; `round18_algebraic_asymptotic`).**
For every finite group `G` of order `d>=2` and normalized unit-modulus
2-cocycle `alpha`, let
`A_{G,alpha}=sum_{a,b in G} alpha(a,b)|a,b,ab>` be the 3-party algebra
structure tensor. Then
`Q~(A_{G,alpha})=d` and `R~(A_{G,alpha})=sum_i n_i^omega` exactly.

*Proof.* Artin-Wedderburn gives
`A_{G,alpha} ~= bigoplus_{i=1}^s M_{n_i}(C)` at the algebra level with
`sum_i n_i^2=d`, and

```
Q~(A_{G,alpha}) = d  exactly,
R~(A_{G,alpha}) = sum_i n_i^omega  exactly,
d <= phi(A_{G,alpha}) <= sum_i n_i^omega
```

for every universal spectral point `phi`; `<d>_3 <~ A_{G,alpha}`
unconditionally, while the reverse asymptotic restriction holds iff `omega=2`
or all `n_i=1` (all `n_i=1` gives GL-equivalence to `<d>_3`; `omega=2` gives only the asymptotic reverse without GL-equivalence). For the
order-8 asymptotic chain `C^8 <~ C^4 oplus M_2 <~ M_2^2`, all three have
`Q~=8` and exact ranks `8,11,14`; this chain is NOT a matched-profile triple
(`C^4 oplus M_2` in the Wedderburn block basis has singleton spectrum
`{1/12 x4,1/6 x4}`, nonflat), whereas the order-16 triple
`Delta_16/M_2^{oplus 4}/M_4` is matched flat `[16,16,16]`; all reverse
restrictions are equivalent to `omega=2`.
This is the exact asymptotic counterpart of `round18_algebraic_sep`'s
4-party group-basis family (whose rank/border/asymptotic rank is flat `d^2`,
so no asymptotic rank separation occurs there): for 3-party algebra tensors
the asymptotic endpoint `R~=sum n_i^omega` separates from `d` exactly
conditionally on `omega>2`, while `Q~=d` is unconditional. Known constructive
spectral points are blind on all-cuts-flat matched pairs. The exact balanced
non-flat matched 4-party pair with identical complete profiles and PT ranks
`14` vs `12` is non-LU/non-GL/single-copy incomparable; its asymptotic status
remains open. A conditional moment-polytope ledger `U_{n^2}` vs `M_n`
(`n=2,3,4`, cited `arXiv:2503.22633v1` Theorem 1.4, exact rational `p_4`
certificate) is single-copy only and is not an asymptotic monotone. QED

**Exact operator/slice-algebra invariants (`round18_operator_algebra3`).**
For all 12 group/cocycle records the Wedderburn block determinant identity
holds (constant ratio `-1` for `C4`, `F_2^2` Pauli, `D4`, `Q8`; `+1`
otherwise; every 2-dimensional block determinant has symmetric rank 4 and is
irreducible over `C`). All-`n` factor-degree theorem: `{m^n}` for uniform
blocks and `{1,...,2^n}` for `D4/Q8`; this resolves the sibling OPEN-4 pair
`F_2^4` `k=1` vs `k=2` for all `n` (`{2^n}` vs `{4^n}`; at `n=2` multisets
`{4:64}` vs `{16:16}`; 11 of 13 matched pairs separated for all `n`). A new
GL^4 invariant `maxrank(W^perp)` (dual slice space) separates the non-group
pair `m0/m1`: cut `0,3|1,2` value 3 vs 2 (rank witnesses plus vanishing 4x4
minors for m0; 2-dimensional common kernel for m1); with singleton rigidity
this gives non-GL and single-copy restriction-incomparability, and PT ranks
14 vs 12 give non-LU. Another absolute GL^4 invariant
`R=det(flattening_{01|23})/I^4` from the degree-4 epsilon-contraction `I`
separates `OA_plus/OA_minus` (`1/84934656` vs `-1/5308416`, ratio -16),
giving non-GL and single-copy restriction-incomparability. Negatives preserved:
`maxrank(W^perp)` is not restriction-monotone (0->2 via
`(E_00⊗E_00⊗I⊗I)OA_plus`) and not normalized; slice factor-degree and `I` are
not normalized; no new spectral point or multiplicative invariant. `D4/Q8`
and `C4` vs `F_2^2` trivial remain unseparated by all in-lane invariants;
dual slice dimensions for `d=16` exceed the declared cap; no `omega>2` claim.

**Four-party cut-rank classification and slice-rank no-gos (`round18_monotone_frontier4`).**
Any normalized additive tensor-multiplicative function of the seven canonical
4-party cut-rank coordinates equals one of the seven single-cut flattening
ranks: seven tensors (`<1>_4` plus six rank-2 pair-GHZ) span `Q^7` with
determinant `-8`, all 49 basis-pair direct-sum/Kronecker rank-vector laws
hold, and the bilinear-form argument forces one-hot coefficients. Exact
nonlinear rank-candidate axiom failures: `mean7` `17/7 != 121/49`, `geom7`
`2592>2048`, `two_two_mean` `8/3!=25/9`, `min7` `3>2`, `prod22` `8!=2`
(`max7` unrefuted on 22 exact rank vectors, not promoted). Slice rank is
normalized, restriction-monotone and direct-sum additive (Gowers cited), but
**fails multiplicativity** on `Tx (x) Ty`: `sr(Tx)=sr(Ty)=1`,
`sr(Tx(x)Ty)=2` (dims `(4,4,4)`, flattening ranks `[2,2,4]`). Exact
slice-rank values: `Y_3=U_3=T_sk=S_prime=3`, `W_3=T_d=<2>_3=2`,
`Tx=Ty=1`, `<4>_3=Delta_4=4`, `M_2 in {3,4}`; slice rank is blind on
`Y_3/U_3` and `T_sk/S_prime`. Koszul `K_1` is not restriction-monotone
(`K_1(<2>_3)=2` but `K_1((A⊗B⊗C)<2>_3)=4`; `K_1(<1>_3)=0` but
`K_1(|000> in dims 3)=2`); ambient formula `K_1(<r>_3 in dims d)=r(d-1)`.
All 12 four-party groupings give OA± identical `[4,16,24,16]`, while
`T_trivial/T_pauli` differ in only 2/12 groupings; no new universal spectral
point or balanced matched-pair separator.

**Group-algebra endpoints, border subrank and chains (`round18_mm_asymptotic2`).**
Exact Wedderburn/projective-representation certificates are recorded for 11
group/cocycle records (`V4`, `Z2^3`, `F2^4`, `S3`, `D4`, `Q8`, `A4`). Exact
endpoints: `Q~(A_{G,alpha})=|G|`, `R~(A)=sum_i n_i^omega`, with product/power
laws `A_{G,alpha}(x)A_{H,beta}=A_{G×H,alpha×beta}` and 4-party
`R=Rbar=R~=d^2` squeeze on small records. Exact single-copy block ranks for
`{1,2}` are `4,7,9,11,11,8,14,16,28`; lanes record own windows `A_4 [20,30]`
and `M_4 [31,64]` (cited sharpening `[20,26]`, `[31,48]` noted as cited).
Exact border-subrank/geometric-rank formula
`Qbar(A)=GR(A)=sum_i ceil(3n_i^2/4)` gives strict chain
`Q <= Qbar < Q~=|G|` for every noncommutative block, with asymptotic rates
`lim GR(T^{(x)k})^{1/k}=Q~`; all 64 rectangular KMZ values and 37
min-dimension-1 equalities are verified. Unconditional chains
`Delta_8 <~ C^4 oplus M_2 <~ M_2^{oplus 2}` and
`Delta_16 <~ M_2^{oplus 4} <~ M_4` hold, with strict classes iff `omega>2`
via exact polynomial checks in `2^omega`; no proof of `omega>2`.

**Support/orbit-supremum evaluations and diagonal-filter witnesses (`round18_spectral_support2`).**
On all-cuts-flat tensors the elementary lower flat-evaluation theorem
`E_theta=R_theta=M^theta` holds for all `theta` (upper laminar equality
cited conditionally); the non-flat matched pair `m0/m1` has exact brackets
`7/2 <= E <= R <= log_2(12)`. Explicit rational orbit-suprema separate the
B-matched `D_2/W_3` pair: WDGC13 support functional `-3/2` vs `-2`, uniform
quantum functional `1` vs `log_2 3-2/3`, and purity-sum orbit-supremum
`-3/2` vs `-5/3`. Torus phase-blindness has zero differences on a 16-filter
grid, while the explicit rational diagonal filter `diag(1,2,4,8)` separates
the `m0/m1` party-0 spectra. Majorization/pure-corner no-gos and
rank-vector/candidate invariant no-gos (`det -5`, exact axiom failures) are
reproduced; exact GL-invariant separations include `T_sk/S_prime`
(`maxrank` 2 vs 3) and `m0/m1` dual slice `maxrank(W^perp)` (3 vs 2,
common-kernel-certified). Fourier/Wedderburn relations, the `p_4`
certificate and conditional `Delta_4/M_2` moment separation are recorded;
no new universal spectral point is constructed.

**Dual slice determinants and epsilon-contraction separations (`round18_operator_dual4`).**
On cut `01|23` the dual slice-space determinant is `-(c_0 c_2)^2` for `m0`
(a perfect square, multiplicities `(2,2)`, non-squarefree) and
`(c_0 c_3-c_1 c_2)(c_0 c_3+c_1 c_2)` for `m1` (two distinct rank-4
irreducible quadratics, squarefree); with concise singleton rank 4 this
proves `m0/m1` non-GL and single-copy restriction-incomparable (also dual
`maxrank(W^perp)` 3 vs 2 on cut `03|12`). The degree-4 epsilon contraction
`I` is a relative `GL^4` invariant (character `prod_p det A_p`; covariance
certified): `I(C_4 trivial)=0` vs `I(F_2^2 trivial)=192` (`T_alt=-192`,
`OA_plus=96`, `OA_minus=48`, `K_4=288`), resolving `C_4` vs `F_2^2 trivial`
in GL/single-copy restriction; `I` is format-specific (`4^4` only), fails
normalization (`0,0,0,24` on `<r>_4`) and is not defined under tensor product
or direct sum. A single-cut dual no-go (`P W(C_4) Q=W(V_4)` with explicit
`Q(i)` `P,Q`) shows all single-cut `W`/`W^perp` invariants coincide on
`C_4/V_4`; a separator must be multi-cut/full-party as `I` is. Dual
`maxrank(W^perp)=d` is exact for `d=8,9,16` (dual dims `56,72,240`), all 72
table rows exact; `T_sk/S_prime` dual invariants are blind (`maxrank=3`,
`minrank=1`, both dual cubics irreducible) while slice det `0` vs
`x_a(x_b^2+x_c^2)` recovers `maxrank(W)=2` vs 3. Complete candidate axiom
refutations: `maxrank(W^perp)` fails monotonicity (`OA_plus 0->S_abs 4`),
normalization (`<r>_4` all 4), multiplicativity (`1*1->4`) and additivity
(`1+1->4`); `dim W^perp` fails all four; `minrank(W^perp)` fails
normalization/multiplicativity/additivity (monotonicity open). No new
universal spectral point is constructed; `D_4/Q_8` and order-8/16 matched
pairs remain unseparated; `m0/m1` dual minrank on `02|13` is an open witness
bound.

**Operator-system/matrix-space invariants (`round18_operatorsystems`).**
For a slice space `W <= Mat_{m x n}(Q)`, the infinitesimal left-right
stabiliser dimension `stab_dim(W)=dim{(X,Y): XM+MY^T in W for all M in W}` is
invariant under `W -> P W Q` and slice basis changes. Explicit exact
separations on matched-profile pairs: `T_sk/S_prime` `10` vs `4`,
`m0/m1` `6` vs `5` (cut `01|23`), and `T_trivial/T_pauli` `8` vs `11`; via
full-rank singleton rigidity each gives non-GL and two-way single-copy
restriction incomparability. The dual identity
`stab_dim(W^perp)=stab_dim(W)` shows dual stabilisers add no separator.
Slice determinants are reproduced as mixed-character products: `T_trivial`
gives four distinct linear forms (squarefree `{1,1,1,1}`), while `T_pauli`
gives `-q(lambda)^2` with `q=lambda_0^2-lambda_1^2-lambda_2^2+lambda_3^2`
irreducible rank-4 quadratic (`{2,2}`); the identity `D_{PWQ^T}=det(P)det(Q^T)D`
is certified polynomially. Amitsur-Levitzki standard polynomials give `s_4=0`
on all 81 `{-1,0,1}^4` tuples for `Mat_2`, `s_4(E01,E12,E23,E30)=diag(1,-1,1,-1)`
in `Mat_4`, and the alternating `S_4(W)` covariant is not left-right invariant
on `T_trivial`. The coordinate matroid is basis-independent but not
left-right invariant (a shear changes 4/16 rank-table entries); rank-locus
and `minrank` monotonicity/no-go certificates are recorded. Normalized
complete spectra confirm `Y_3/U_3` are matched (both flat `(1/3,1/3,1/3)` on
every proper cut, rank profile `[3,3,3,3,3,3,1]`; the earlier raw-Gram
comparison `3` vs `6` is not `B`), correcting the prior non-matched wording.

**Alternating-contraction and rank-pencil separations for group/cocycle tensors (`round18_group_restriction`).**
Across a 19-record twisted group/cocycle catalogue (orders `4,6,8,9,12,16`),
the degree-`d` alternating contraction `I_d(T)` scales by
`prod_p det(A_p)` under local `GL` and equals
`d! sgn(g->g^{-1}) [prod_g lambda_g] D_T(lambda)` for `T_{G,alpha}`.
Exact values include `I_4(C_4)=0`, `I_4(F_2^2)=192`, `I_8(D_4)=5160960`, `I_8(Q_8)=-15482880`, `I_8(Z_2Z_4 nontriv)=-5160960`, and
`I_8(D_4 nontriv)=0`; the absolute invariant
`R_d=det(X_{02|13})/I_d^d` separates `D_4` vs `Q_8` by `R_8` ratio
`3^8=6561`, and its zero locus separates `Z_2Z_4 nontriv` vs `D_4 nontriv`.
The line-pencil invariant `LP` records the exact projective similarity
cycle-length histogram of `M_i^{-1}M_j`: it separates `D_4` vs `Q_8`
(`[[2,20],[4,8]]` vs `[[2,4],[4,24]]`), `Z_2Z_4 nontriv` vs `D_4 nontriv`
(`[[2,12],[4,16]]` vs `[[2,20],[4,8]]`), `A_4 nontriv` vs `Z_2Z_6 nontriv`
(`[[2,18],[3,48]]` vs `[[2,18],[3,12],[6,36]]`, both `I_{12}=0`), and
`C_4` vs `F_2^2` (`[[2,2],[4,4]]` vs `[[2,6]]`). Tensor powers preserve
concise singleton rank `d^n` and give the all-`n` line-pencil formula
`d^n(|G[p]|^n-1)/2` for prime `p`, proving equal-copy separation for all four
pairs by torsion sizes `6 vs 2`, `4 vs 6`, `9 vs 3`, `2 vs 4`. These remain
single-copy/equal-copy algebraic separations, not universal spectral points.

**Extended group/cocycle invariants through `d=16` (`round18_group_restriction3`).**
A 27-record catalogue (orders `4,6,8,9,12,16`) with explicit irreducible
projective representations and zero cocycle violations yields exact `I_d`
through `d=16` via inclusion-exclusion over `D_T` and twisted Frobenius
products, reconstructed modulo the certified prime
`MOD=41845579776097=1 mod 24>2*16!`; all 14 committed sibling values match
and new order-16 values include
`I_16(C4Z4_triv)=501172122685538304000` and
`I_16(Q16_triv)=-21253537350549504000`, with exact `R_d` and
`R_8(D4)/R_8(Q8)=3^8`. `LP` is proved cocycle-blind with exact cycle-count
formula `(d/2)*#{g: ord(g)=L}`, and the abelian cycle-product formula
`-L*B(hb^{-1},k)+B(k,k)L(L-1)/2` with all projective cycle-product ratios
`1`; `rank(M_lambda)=sum_i deg_i rank(rho_i(z_lambda))` has spectrum
`{sum deg_i r_i}` and `minrank=min deg_i`. The GL^4-covariant family
`A_m=(Lambda^m)^{tensor 4}T^{tensor m}` (`m=2,3`) has exact cut-flattening
ranks separating `64/67` pairs including all `13` same-block pairs (e.g.
`D8/Q16`: `8768` vs `10816`), and all `67/67` same-order pairs are separated
and all-n equal-copy separated. Asymptotic restriction, exact `Q~`, and any
universal spectral point remain open; PT rank is LU-only (`4->16` under
`diag(1,2,1,1)`).

**Four-party cocycle blindness and operator-axiom no-gos (`round18_spectral_no_go3`).**
Six four-party group/cocycle records are reconstructed with exact flat profiles
`[d,d,d^2,d,d^2,d,d]`; diagonal/torus cocycle-blindness is proved for all
unit-modulus cocycles on a fixed group, certified over `1296` filters ×3
cocycles on `F_2^2` and `16` filters ×2 on `F_2^3` (0 differences). Ambient-box
sandwich support-functional certificates validate `17` achievable vertex
tuples and prove `1516/4096` declared weight-grid functionals blind on
`F_2^2` (`2580` undecided), and `42` tuples with `976/4096` blind on `F_2^3`
(`3120` undecided). The corrected `2x2x2` rational separation `D_2/W_3`
(`Lambda_w=-3/2` vs `-2`, gap `1/2`, matched profile `(2/3,1/3)^3`) is
reproduced. Operator invariants fail universal spectral-point axioms:
`maxrank/ncrank` fail multiplicativity (`1*1!=2`), dual maxrank fails
normalization/anti-monotonicity/multiplicativity (`1*1!=4`), `stab_dim` fails
all four (`2,4,6,8` vs `r`, `4->6`, `7*7!=24`, `18!=14`) while separating
`T_trivial/T_pauli` (`8` vs `11`) and `F_2^3` trivial/k1 (`16` vs `22`);
`D_triv` has four linear factors, `D_pauli=-q^2`, `I_4=0,0,0,24` with scaling
`24->48`, and relative-character/domain/orthogonality no-gos show
`I_4`/`R_d`/`LP` cannot serve universally. No four-party spectral separator
and no new universal spectral point is obtained.

**Exact subrank/rank values for small matched tensors (`round18_tensor_subrank5`).**
Single-copy subranks: `Q(m0)=Q(m1)=3` (explicit size-3 boxes and no `<4>_4`
via full-rank singleton rigidity), `Q(OA_plus)=Q(OA_minus)=3`,
`Q(T_sk)=Q(Alt_3)=Q(S_prime)=Q(U_3)=2` (rational box for `U_3`, correcting
the earlier `{1,2}` wording), and `Q(Y_3)=3`. Exact identities/ranks:
`T_sk=Alt_3` with `R=Rbar=5` (Koszul lower 9/2 and 5-term rational
decomposition upper); `S_prime` has `Q=2`, Koszul border lower 4 and
`R,Rbar in [4,6]` open; `Q_Q(U_3)=2` while the exact `Q(i)` 4-term
decomposition gives `R_C=Rbar_C=4` (rational rank remains `[4,6]`).
`D_4/Q_8` have exact `R=Rbar=20` (Wedderburn transform support count 20;
mask-5 flattening rank 20), `Q(D_4)=Q(Q_8) in {6,7}` (`<6>_4` certificate;
exhaustive 4096-tuple search finds no size-7 monomial box; size-8 impossible).
`OA±` have `I=96/48`, flattening det `+1/-1`, absolute invariants
`1/84934656` vs `-1/5308416`, PT rank 16 both. `m0/m1` have PT ranks 14/12,
`R,Rbar in [12,16]`, `Q~ in [3,4]`, `R~ in [12,16]`. Tensor squares give
exhaustive Koszul border-rank lower `>=14` for `Alt_3^2`, `S_prime^2`,
`U_3^2` (no asymptotic-rank inference). `Q(D_4/Q_8)` in `{6,7}`, `S_prime`
and `m0/m1` rank windows, `rank_Q(U_3) in [4,6]`, `Q~(OA±)/Q~(m0m1) in [3,4]`
and `R~(U_3)>3`/`omega>2` remain open.

**Moment polytopes by 1PS limits and exact orbit separators (`round18_orbit_separator`).**
The exact 1PS-limit lemma gives a rational oracle: the top-weight sub-tensor of
`(x_i S_i)T` under integer exponents is a certified point of `M(T)`/`Delta_T`
(spectra by Faddeev–LeVerrier root extraction). Conditional on the cited
Nurmiev classification, polytope data and Kempf–Ness,
`Delta(Y_3)=Delta(Delta_3)=Delta(S_prime)=Delta(U_3^{cw_2})=Kronecker_{3x3x3}`
(33 vertices), while `Delta(T_sk)=Delta(D)` (21 vertices, `T_sk=e_0∧e_1∧e_2`);
the uniform point lies in exactly 4 of 29 cited polytopes (25 excluded: 11 LP
infeasibilities, 13 bounds, 1 empty), with exact chain
`D ⊊ D+e111 ⊊ D+W ⊊ Kronecker`. The det-cubic GL(C)-invariant
`F_{T'}=det A_1 det A_2 F_T(A_0^T x)` gives
`F_Sprime=x_1(x_0^2+x_2^2)`, `F_cw2=-x_0(x_1^2+x_2^2)` (three distinct lines
over `Q(i)`, squarefree) vs `F_Tsk=0`, `F_{D+e111}=x_0^3`,
`F_{D+W}=3x_0^2 x_1`. Since `n=3` gives `M=Delta`, this proves
`M(Y_3)=M(U_3^{cw_2})=M(S_prime)` equality and `M(T_sk) != M(S_prime)`.
Explicit rational orbit-supremum separators: `w=(-1,-1,1,-1,-1,1,1,-1,-1)`
gives `Lambda_w(T_sk)=-1` vs `Lambda_w(S_prime)=1/3` (gap 4/3), plus an exact
point outside `Delta(D)`; for `Delta_4/M_2`, `w=-h` with
`h=(-1,0,0,-1|0,0,1,1|1,1,0,0)` gives min on `M_2` 0 vs `-1/6` on Kronecker
(`Lambda_w=1/6` vs 0), and `p_4`/`p_paper` are Kronecker vertices provably
not in `Delta(M_2)`. Corrected 2-qubit polytopes from primary data:
Kronecker/`U_2` has 5 vertices and `Delta(W_3)` has 4 vertices (the sibling
"cube 8/pyramid 7" wording was too large; separator values -3/2 vs -2 stand).
`maxrank(W)` is GL-invariant, normalized, monotone and additive but fails
multiplicativity (`T,S` with maxrank 1, `T(x)S` maxrank 2), so it is not a CVZ
spectral point; values 2 (`T_sk`) vs 3 (others). No determination is obtained
for 4-party pairs `T_trivial/T_pauli`, `OA±`, `m0/m1` (diagonal catalogues
coincide for phase-blind pairs, differ for `m0/m1` by 418, Hadamard-extended
differences 9/5/1/428 as evidence only); no new universal spectral point and
no `omega>2` claim. The 33-vertex/21-vertex polytope equalities are conditional
on the cited Nurmiev/Kempf–Ness inputs and exact LP/vertex certificates.

**Moment/orbit-supremum results (`round18_moment_asymptotic`).**
(a) `M(T)` determines exactly the orbit-supremum functionals; `Delta_T` is a
rational polytope, so rational linear support functionals determine it; for
`n=3`, `M(T)!=M(S)` always admits a rational linear separator. Exact witness:
`p_0=(1/2,1/2,1/2) in Delta(D_2) \ Delta(W_3)` and
`w=(-1,-1,-1)` gives supremum `-3/2` vs `-2`.
(b) Orbit-suprema are closed under pointwise `max`, scaling and constants,
but are **not additive or multiplicative**: on `W_3` each single-cut entropy
orbit-supremum is 1 bit (`F=2`, product 8), while the joint orbit-supremum is
`3 log_2 3 - 2` bits (`F=27/4 < 8`, exact `27<32`); `D_2` attains the
joint 8. Thus multiplicative/additive structure of the CVZ functionals is
nontrivial, not a formal consequence of `M`.
(c) Flat-majorisation-minimum / Schur-concave theorem (direction corrected
from the lane snapshot): on an all-cuts-flat tensor every filtered cut
spectrum majorises the flat profile, so the flat profile is the unique
majorisation **minimum** of `M(T)` in product majorisation; the entropy/CVZ
Schur-concave suprema are nevertheless attained at this flat minimum, so
CVZ lower values, single-cut Renyi orbit-suprema and coordinatewise
Schur-concave orbit-suprema collapse to cut ranks
`sum theta_b log_2 r_b`; Schur-convex objectives maximize at the pure
corner. Matched flat pairs are blind to all such single-cut/quantum-flat
values and to pure-corner Schur-convex maxima.
(d) The matched-pair ledger records exact profiles and ranks for
`Delta_4/M_2`, `Y_3/U_3`, `OA_plus/OA_minus` and
`T_trivial/T_pauli/T_alt`, proves PT rank is LU-only via the exact spectator
filter `diag(1,2,1,1)` changing `T_trivial` `4 -> 16`, and proves
`rank(Y_3)=3`, `rank(U_3)>=4` by an exact 3-dimensional rank-one-free slice
space (with `rank(U_3)=4` over `C` cited). No universal spectral-point
separator is constructed.

**Spectral candidate no-gos (`round18_spectral_exotic2`,
`round18_spectral_monotones2`).** Exact Koszul flattening ranks on the
catalogue give `K_1(M_2)=16` vs `K_1(Delta_4)=12`,
`K_1(T_sk)=9` vs `K_1(S_prime)=8`, and grouped `K_1(T_trivial)=12` vs
`K_1(T_pauli)=16` (OA± equal `[4,16,24,16]`); raw `K_1` fails
normalization (`K_1(<4>_3)=12`), additivity (`W_3 oplus T_x: 12!=4`) and
multiplicativity (`W_3 (x) W_3: K_1=12!=4`); unit-normalized `phi_K=(1+sqrt(1+4K_1))/2`
takes 2,3,4 on units and `phi_K(W_3^{(x)2})=4=2*2`, so after fixing the lane's
`kron_tensor` mixed-radix indexing bug the old `3!=4` multiplicativity witness
is invalid and `phi_K` multiplicativity is not refuted/uncertified; `K_p` is
GL-natural but singular-restriction
monotonicity is not claimed. Exact commutator/111 dimensions across nine
targets are recorded (e.g. `T_trivial 0` vs `T_pauli 6`; `M_2 1` vs
`Delta_4 4` in the 111 algebra), but no candidate passes all spectral-point
axioms. Rank-vector classification no-go: any normalized additive
tensor-multiplicative functional of the 3-party cut-rank vector is one of
the three single-cut gauge ranks (witness vectors `(2,2,1),(2,1,2),(1,2,2)`,
coefficient determinant `-5`, forced equations `c_i=c_i^2`,
`c_0+c_1+c_2=1`). Support-only no-go: the all-ones rank-one tensor and
`(H(x)H(x)D)<2>_3` have the same support `{0,1}^3` but different values
`1` vs `2` (dets `-2,-2,2`), refuting every normalized GL-invariant
support-only functional. A full exact scan resolves all 235 canonical
slicing spaces (25 four-party + 6 three-party partitions) with
`maxrank`/`ncrank`; `dim W` equals the cut-rank gauge; `maxrank`/`ncrank`
fail multiplicativity `1*1 -> 2` on `W_row (x) W_col`; only
`T_sk/S_prime` is separated (`maxrank 2 vs 3`), and rank/locus/sheaf/support
monotonicity failures are exact. Finally `round18_mm_decouple` proves the
Wedderburn reduction `(Q^T (x) Q^T (x) Q^{-1}) A_{G,alpha}` to
`bigoplus_r algebra_mult(n_r)`, gives the unconditional single-copy
separation `Q(A)<=d-1<d<=R(A)-1` for `N=max n_r>=2`, and the exact
`Alt_3=det_3` template with profile `[3,3,3]`, `Q=2`, `R=Rbar=5`, exact
5-term decomposition and `maxrank=2<3`, separated from `Delta_3`;
`Q~(Alt_3)=3` is prior (Gesmundo–Zuiddam arXiv:2307.06115v2 Lemma 2.5 for
`D=e1∧e2∧e3`, attributed to CW90/CGLV22, unrefereed v2 corroborated), so the
asymptotic spectral-separator criterion reduces to `R~(Alt_3)>3` with
`R~ in [3,5]`.

**Further moment/orbit-supremum results (`round18_spectral_moment3`).**
Phase-blind diagonal/torus theorem (via exact rank-one-block phase isolation):
no diagonal-filter orbit-supremum separates `T_trivial/T_pauli`,
`OA_plus/OA_minus`, or the 16-cocycle family (exact 256-filter n=4 grid and
16-filter n=3 spot checks, zero differences). Two-corner no-go: every
one-party/spectrum profile majorises the flat profile and is majorised by the
pure profile, and the pure corner lies in the closure of every `M(T)`;
hence Schur-concave (flat) and Schur-convex (pure) orbit-suprema are blind on
matched flat pairs (correcting the majorisation direction: flat is the
minimiser). Exact single-cut Renyi/power-sum catalogue gives flat CVZ values
(T-family 18/7, 2, 10/3; OA± 20/7,2,4; Delta_4/M_2 2; Y_3/U_3 `log2 3`;
A-family 2), equal within matched pairs. Conditional on the cited WDGC13
polytopes, the purity-sum infimum gives a new exact rational orbit-supremum
separator for `D_2/W_3`: `G(D_2)=-3/2 > -5/3=G(W_3)` (equivalently
`5/3 > 3/2` iff `10>9`). Exact torus diagonal entropy orbit-suprema:
`W_3` value `3 log_2 3-2` bits `<3` (exact `27<32`), `D_2` value `3` bits,
all-cuts-flat tensors `sum_b log_2 r_b`; this supplies an exact rational
distinction for the B-matched pair `D_2/W_3` (conditional on the cited WDGC13
polytopes).

---

## 6. Cellular-spacetime separations and causal bridges

### 6.1 Cyclic Rule-150 inverse pairs and exact intrinsic costs

Let `R_n = GF(2)[S]/(S^n-1)` and `P_n = 1 + S + S^{-1}`.

**Theorem 6.1 (`round18_ca_spacetime`).** For `n>=4`, `3` not dividing `n`,
write `n=3k+r` (`r in {1,2}`). Then `P_n` is a unit in `R_n` with

```
P_n^{-1} = Q_n = D_k(S^3) = 1 + sum_{i=1}^k (S^{3i}+S^{-3i}),
supp(Q_n) = {e in [0,n-1] : e mod 3 in {0, n mod 3}} (size 2k+1),
rho(P_n)=1,  rho(Q_n)=floor((n-1)/2),
P_n != Q_n for n>=5,  P_4=Q_4=1+S^3+S.
```

Here `rho(P)=max_{e in supp P} min(e,n-e)` is the circular support radius.

*Proof.* `P_n D_k(S^3)` expands to `sum_{j=-(3k+1)}^{3k+1} S^j` because
three-term blocks `{3i-1,3i,3i+1}` are disjoint. If `n=3k+1`, the exponent
range is `[-n,n]`; modulo `n`, residue 0 occurs three times and every other
residue twice, so the sum is `S^0=1` in characteristic 2. If `n=3k+2`, the
range `[-(n-1),n-1]` has residue 0 once and all other residues twice, again
`1`. Thus `D_k(S^3)=P_n^{-1}`. The support residues are the two residue
classes `0` and `n (mod 3)` in `[0,n-1]` (disjoint since `3∤n`), giving
`2k+1` terms and `rho(P_n)=1`. For `rho(Q_n)`, `min(e,n-e)<=floor(n/2)`, with
the antipode `n/2` excluded when `n` is even because `n/2` is in the third
residue class; conversely for `n` odd two consecutive residues `r,r+1`
include a support residue at distance `r=(n-1)/2`, and for `n` even `m-1,m+1`
are the other two residue classes, giving `m-1=floor((n-1)/2)`. If
`P_n=P_n^{-1}`, then `P_n^2=1`, i.e. `1+S^2+S^{-2}=1`, so `S^4=1` in `R_n`,
i.e. `n|4`; among `n>=4,3∤n` only `n=4`, where `Q_4=P_4`. QED

**Theorem 6.2 (matched complete labeled boundary spectra).** For
`n>=4,3∤n` let `T_{P_n}` be the graph tensor of `P_n` on a periodic ring
(each party is one of `2n` input/output legs; support `{(x,P_n x)}`). Then
`C_{P_n}^perp = C_{Q_n}` and, pointwise on every nonempty proper labeled leg
subset `A`, `lambda_{P_n}(A)=lambda_{Q_n}(A)`; every reduced Gram is flat
with `2^{lambda(A)}` nonzero eigenvalues `2^{-lambda(A)}`, hence
`B(T_{P_n})=B(T_{Q_n})` exactly on all `2^{2n}-2` labeled cuts. For `n>=5`
the tensors are distinct.

*Proof.* For a binary linear code `C` and `A subset E`,
`(proj_A C^perp)^perp = {v in F_2^A : (v,0) in C}`; dimension counting gives
`lambda_{C^perp}(A)=lambda_C(A)`. The dual of the graph code `C_P` is
`C_{(P^T)^{-1}}` because `u·x+v·Px=0` for all `x` iff `u=P^T v`; since
`P_n,Q_n` are symmetric, `C_{P_n}^perp=C_{Q_n}`. For the equal-superposition
tensor of a graph code on `n+n` legs, the flattening `M_A` has
`M_A M_A^T = 2^{dim K_A} Q` for a block all-ones matrix `Q` satisfying
`Q^2 = 2^{dim K_{A^c}}Q`; hence `(M_A M_A^T)^2 = 2^{n-lambda} M_A M_A^T`,
rank `2^{lambda}`, nonzero eigenvalue `2^{n-lambda}`; normalizing by
`2^n` gives flat spectrum `2^{-lambda}` of multiplicity `2^{lambda}` and
zeros elsewhere. Thus `B` is determined by `lambda`, giving the equality.
Distinctness follows from `P_n!=Q_n` for `n>=5` (a graph code determines its
transfer matrix). QED

**Theorem 6.3 (intrinsic causal costs; `n>=5` for distinct pairs).** For any
deterministic layered presentation (linear or nonlinear, radius bounds
`R_s`) computing `F_P(x)=Px`, `sum_s R_s >= rho(P)`, `max_s R_s * tau >=
rho(P)`, `tau >= ceil(rho(P)/R0)` if every `R_s<=R0`, `max_s R_s >=
ceil(rho(P)/tau0)` if `tau<=tau0`, and `Omega(C)=n sum_s(2R_s+1) >=
n(2rho(P)+1)` for non-identity `P` or `tau>=1`. For non-identity `P`, the
intrinsic minima are exactly `A_min(T_P)=rho(P)`, one-layer radius `rho(P)`,
and `Omega_min(T_P)=n(2rho(P)+1)` (for identity `P=1`, the empty `tau=0`
presentation has `A_min=Omega_min=0`). For the distinct matched pair
`T_{P_n},T_{Q_n}` (`n>=5`), causal area `1 vs floor((n-1)/2)`, minimum
one-layer radius `1 vs floor((n-1)/2)`, range-capped depth
`D_R0(P_n)=1` vs `D_R0(Q_n) >= ceil(floor((n-1)/2)/R0)`, and communication
volume `3n vs n(2floor((n-1)/2)+1)`; ratios diverge as `n` grows.

*Proof.* By induction on layers, output `i` after layer `s` depends on inputs
within circular radius `sum_{t<s}R_t`; if `sum_s R_s < rho(P)`, an input
differing at maximal support distance `rho(P)` cannot affect the output
contradicting the dependency definition. This proves the lower bounds and
`max_s R_s*tau >= sum R_s`. Equality is attained by a single layer of radius
`rho(P)` implementing the rule on the circular window (and `tau=0` for
identity). The exact separation values follow by substituting `rho(P_n)=1`,
`rho(Q_n)=floor((n-1)/2)` from Theorem 6.1. QED

**Spectral blindness no-go.** If `F(T)=f(B(T))` for any function of the
complete labeled boundary spectrum, then `F(T_{P_n})=F(T_{Q_n})` for all
`n>=4,3∤n`; thus no `B`-based bound can certify causal area above `1` or below
`floor((n-1)/2)` on the pair. Flattening entropies, cut-determined prices,
CVZ functionals on additive tensors and fixed-order exact tensor-network bond
exponents are all matched. This is a no-go for `B`-factorizable costs, not for
the causal bridge `rho(P)` itself. Exact certificates: 38 `n` values in
`[4,60]` for formulas; exhaustive `lambda` equality on all 1022 cuts at
`n=5` and 16382 cuts at `n=7`; declared sampled cuts at `n=8..16`; 172 exact
Gram/charpoly spot cuts; bounded additive radius-one BFS depths for 13
declared `n` (e.g. `n=11:30`, `n=13:20`, `n=32:15`, `n=64:31`), with exact
pinning at `n in {5,8,16,32,64}` where additive depth equals `rho(Q_n)`.

### 6.2 Nonlinear, partitioned and transducer extensions (`round18_ca_nonlinear`)

For arbitrary deterministic translation-invariant Boolean boundary maps `f`
(linear or nonlinear), let `dep(f)=max_{j in D(f)} min(j,n-j)` be the
dependency radius. The same causal-cone induction proves for every
non-identity `f`:

```
sum_s R_s >= dep(f),  A(C) >= dep(f),  tau(C) >= ceil(dep(f)/R0),
max_s R_s >= ceil(dep(f)/tau0),  Omega(C) >= n(2dep(f)+1),
```

with equality in intrinsic `A_min`, one-layer radius and `Omega_min` by a
single radius-`dep(f)` layer; `dep(f o g)<=dep(f)+dep(g)`, and for the
identity `tau=0` presentation `Omega=0`. Local single-leg bit-flip (X) gates
preserve `B(T)` exactly on every labeled cut (left/right multiplication of
flattenings by permutation matrices), and the Klein four input/output
complement orbit preserves dependency sets and all `dep`-based intrinsic
costs. Thus no single-leg X-gauge pair can separate causal costs.

**Nonlinear streaming-transducer theorem.** For a GF(2)-linear local rule `p`
with signed support interval `[a,b]` and a causal deterministic stream
transducer with state set `Q`, transition/output and delay `d>=max(0,b)`
realizing `p` on bi-infinite streams, `|Q|>=2^{d-a}`; the sliding-window
transducer attains `|Q|=2^{d-a}`, so `q_min(p)=2^{max(0,b)-a}`. For the
matched Rule-150 pair `q_min(P_n)=4` and
`q_min(Q_n)=2^{2floor((n-1)/2)}` (exponential persistent-memory separation,
e.g. `2^{62}` vs 4 at `n=64`). *Proof of lower bound:* for the `L=d-a`
past-window states `w in {0,1}^L`, choose inputs equal to `w` on
`{-L,...,-1}` and zero at nonnegative times; if two distinct windows gave
the same state at time 0, take the rightmost differing window index; the
offset-`a` output at time `p` depends on that bit (coefficient 1) and all
other support offsets lie strictly to its right, so future inputs are equal
and determinism forces equal output — contradiction. The sliding window
attains the bound. Note `q_min` is rule-intrinsic (not ring-table state
count), causal (not a function of `B`), and distinct from fixed-layout
tensor-network bond dimension. For nonlinear rules the lower bound can fail:
ECA rules `1,127,128,254` (NOR, NAND, AND, OR) have exact delay-1
Myhill-Nerode state count 3 rather than `2^2=4`, while span-2 rules 45,150
need 4.

**Partitioned CA.** Every permutation of `{0,1}^2` is affine (all 24 checked;
`S_4=AGL(2,2)`), so every 2-block partitioned layer and every composition is
affine and cannot realize a non-affine boundary map; a `b`-block layer gives
causal-cone bound `dep(f)<=sum_t(b_t-1)` and `Omega_P(C)=n sum_t b_t >=
n(dep(f)+1)` for non-identity `f` or `tau>=1`. Exact bounded closure sizes
of 2-block linear group for `n=4,6,8,10` are `48,360,3072,24480`; `P_8,Q_8,
P_10,Q_10` lie outside the singleton-offset closure. Nonlinear radius-one
depth for `Q_n` is pinned to the additive depth at `n=5,7,8,10` (2,6,3,5);
at `n=11` the value remains open in `[10,30]`. Complete labeled spectra of
all 256 radius-one ECA rules at `n=3,4` have 72 and 68 classes; four
non-local-unitary nonlinear merges occur at `n=4`, and the matched power pair
`T_{24^2},T_{66^2}` has delay-2 state counts 10 vs 8 (finite witness only).

### 6.3 Model K, dependence radius and all-`m` bridge (`round18_ca_bridge`)

Model K declares periodic ring `Z_N`, uniform Boolean CA layers with
nonempty read-offset sets `O_s`, radii `R_s`, exact coordinates
`tau,R,V,G,W_R,W_a,delta,X_A,p,M_stream`, and exact composition algebra
(addition of `tau,V,G,W_R,W_a,X_A`; max for `R`; subadditive `delta,rho`).
Every Boolean CA presentation (linear or nonlinear) satisfies
`delta(Phi)<=sum_s R_s`, `W_R(C)>=2N(delta+tau)>=2N(delta+1)`, with
`W_R_min(T_Phi)=2N(delta(Phi)+1)` attained by a single window layer for
non-identity tensors. For additive ring CA with transfer polynomial `P`:
`delta=rho(P)`, `W_R_min=0` for identity and `2N(rho(P)+1)` for `P!=1`,
depth-conditioned `W_R_min(tau)=2N(rho(P)+tau)`, `tau*R>=rho(P)`, and (for
full-window contiguous-arc presentations) `X_A=sum_s2R_s(R_s+1)`,
`V*X_A>=2N rho(P)(rho(P)+1)`; `D_1` is the shortest word in the unit-radius
multiplicative semigroup `S_N`, exactly computed for `N<=13`. On `N=2^m`,
Rule 150 has order `d=N/2`, explicit inverse `P^{-1}=U+R_j`, `rho(P)=1`,
`rho(P^{-1})=d-1`, identical complete labeled spectra for all `2^{2N}-2`
cuts, and `D_1=1 vs d-1`, `W_R_min=4N vs N^2` (ratio `N/4 -> infinity`);
certificate checks `m=3..7` with exhaustive all-cut equality at `N=8` and
formula checks to `m=12`. Model K also gives a cut-determined no-go
(estimator error `>=Delta_c/2`), an unlabeled/leg-permutation transport no-go
with corrected regime `4*2^k<=N` and `P_60=I+S^{-1}` (earlier mislabeled
`P_102`), a transducer/streaming state bridge `2^{M_stream(T)}`, and
composition/repeated-execution closure. *Audit corrections:* the ca-bridge
audit refuted the claim that general reversible-linear circulants have no
separation: `N=8` Rule-150 masks 131/109 are involutive/non-permutation with
matched spectra, `D_1=1 vs3` and `W_R_min=32 vs64` (N=5 masks 19/13 give
`1 vs2`, `20 vs30`); the exact zero-gap statement is restricted to permutation
shifts `S^s` (singleton fibers, `D_1=rho=min(s,N-s)`). Sparse read-offset
sets violate the `X_A` formula (exact counterexamples `X_A=2 vs4`,
`V X_A=16<32`; `20 vs24`, `160<192`), so that formula is scoped to
full-window/class-W presentations. The `p` coordinate is explicitly the
declared per-layer contiguous read-patch count (P1=1,P2=q,P3=1, corrected in
results/claims), and the identity `tau=0` edge gives `Omega=0` (not `n`).
Heterodox3/layout analysis records that the standard circular radius of `Q_n`
is coordinate-dependent under cyclic relabelings (`n=5` conjugacy, `n=11`
ordering flip); the layout-robust cyclic-support radius is
`1 vs floor((n-1)/3)` with slope `1/3`, and no static-spectrum causal bridge
is claimed.

### 6.4 General cyclic CA, layout invariants, and repeated execution (`round18_ca_general`)

For `R_n = GF(2)[S]/(S^n+1)`, a polynomial `p` is a unit iff
`gcd(p,S^n+1)=1`, with inverse computed exactly by extended Euclid and
cross-checked by GF(2) linear solve (never by `2^n` inverse search). Exact
census `2<=n<=14`: 13,824 units, 538 `tau`-fixed, 6,643 distinct pairs, zero
failures. The duality involution `tau(p)=rev(p^{-1})` is an order-2 group
automorphism of the units commuting with every unit decimation
`sigma_m`; code duality gives `B(T_p)=B(T_{tau(p)})` pointwise on all
labelled cuts. Exhaustive lambda equality holds for every distinct pair at
`n=5,6,7` (186,848 cuts, zero mismatches); `n=2,3,4` have zero distinct
pairs, and at `n=4` all 8 units are fixed (`P_4=Q_4`). The identity `p=1` is
the `tau=0` cost-0 presentation.

Layout-invariant radii: let `rho_circ(p)` be the minimal circular support
radius over all cyclic relabelings/unit decimations and `rho_span(p)` the
layout-minimized span. Then `rho_circ(p)` and `rho_span(p)` are intrinsic
graph invariants, and the layout-minimized causal bridge gives
`A_min^circ=rho_circ`. For the Rule-150 pair for all `n>=5`, `3∤n`:
`rho_circ(P_n)=1`, `rho_circ(Q_n)=floor((n-1)/3)`, support sizes `3` vs
`2k+1`, an extensive slope-`1/3` separation (layout-robust, unlike the
fixed-layout radius which can change under relabeling). Shared-layout no-go:
simultaneously minimizing both members gives gap `0` for `n≡1 mod 3` and
`1` for `n≡2 mod 3`, with max gap `floor((n-1)/2)-1` at `m=1`; thus layout
minimization caps the shared-layout gap even though individual intrinsic
costs diverge. Fixed-layout repeated execution obeys
`rho(p^k)=k rho(p)` for `2k rho(p)<n` (9,834 exact checks), but
layout-invariant repeated execution collapses under Frobenius:
`p^{2^a}=sigma_{2^a}(p)` for odd `n` (183 strict reductions among 2,611
pairs), and can reverse gap ordering. For multi-rule radius-one depth: if
`3|n` only shifts are reachable, so every non-monomial unit has
`D_1=infinity`; if `3∤n`, `tau`-invariant reachability forbids a
matched-spectrum pair with one finite and one infinite `D_1`. These are
layout-invariant refinements of the declared coordinate separations in
Sections 6.1-6.3, not a physical or static-spectrum claim.

### 6.5 Intrinsic layout-invariant cost calculus and s-window inverses (`round18_ca_analytic`)

Costs of a tensor class `[T]` are minima over the declared relabeling group
`Aff(Z_n)={i -> m i + t : gcd(m,n)=1}` of exact model-G/T values:
`R^*(p)=min_m ceil((ell(m·supp p)-1)/2)` (intrinsic one-layer range = causal
area = radius sum), `Omega^*=n(2R^*+1)`, range-capped depth
`D^*_{R0}=ceil(R^*/R0)`, streaming memory `sigma^*=2R^*` for interval
supports (`states^*=2^{sigma^*}`), and a relabeling-robust bound
`Lambda=ceil((|supp p|-1)/2) <= dep(pi P pi^{-1})` for **every** cell
permutation `pi` (not only `Aff(Z_n)`). The refined calculus of
`round18_ca_intrinsic2` distinguishes the untwisted tensor-orbit range
`R_circ=min_m rho(phi_m p)` from the boundary-shift twisted range
`R_tw=min_{m,t} rho(S^t phi_m p)=min_m ell(m·supp p)//2` (the lane's `R^*`);
`Lambda <= R_tw <= R_circ <= rho`, `R_circ(S^t)=gcd(t,n)`, `R_tw(S^t)=0`,
only the identity has untwisted zero cost, and `R_circ != R_tw` on
`6,12,16,42,94,128,376` units for `n=4..10`; all s-window/dilation/Rule-150
matched pairs have `R_circ=R_tw`, so no separation conclusion changes.
Exact s-window inverse theorem: for odd `s>=3`, `gcd(s,n)=1`,
`p_s=1+S+...+S^{s-1}` is a unit with inverse `q_s=A=sum_{j<t}S^{sj}` for
even `k=(st-1)/n` and `q_s=A+U` (complement of `supp A` in `Z_n`) for odd
`k`, where `t=s^{-1} mod n`; `q_s` is an arithmetic-progression arc of length
`L=t` or `n-t`, and `R^*(p_s)=(s-1)/2`, `R^*(q_s)=(L-1)/2` exactly (both
equal `Lambda`); Rule 150 is `s=3`. HSMR2019 Theorem 1 already gives the
general `(2R+1)`-cyclic inverse dipolynomial, so the inverse formula itself is
prior art; the lane contributes the layout-invariant cost/Myhill-Nerode
analysis and exact arc/radius formulas. Range-0/1 classification: `R_tw=0`
for monomials; `R_circ=0` only for identity; `R_circ=1` iff
`p=1+S^m+S^{-m}` (no translate), `R_tw=1` iff a translate, and the inverse
radius `floor((n-1)/3)` is the sharp maximal separation at radius 1; no
`(1,1)` pair exists for `n>=6`.
Self-contained matched-spectrum theorem: for symmetric circulant units
`lambda_p=lambda_{p^{-1}}` on all `4^n-2` labelled cuts; exhaustive `n=4,5`
shows every non-symmetric unit fails labelled equality (duality partner is
matched only up to leg swap). Layout-wise uncertainty:
`rho_m(p)+rho_m(q) >= ceil(n/2)` for every non-monomial inverse pair and
every decimation `m`, saturated by Rule-150; common-layout
`Sigma^*(p,q)=min_m(rho_m(p)+rho_m(q))>=ceil(n/2)` is exact on Rule-150;
`round18_ca_intrinsic2` proves the general lower bound is **not sharp** at
`n in {6,9,15,18}` (exact minima `4,6,9,10` up to `n=24`) and exact at all
other declared values including dilation `12,21,24`; communication-volume
uncertainty `Omega_m(p)+Omega_m(q) >= n(2 ceil(n/2)+2)` is proved and sharp.
Independent minimization fails (`R^*(P_64)+R^*(Q_64)=22<32`). Honest
composition limits: layout-wise radius is subadditive (82,122 exact checks,
0 failures) but `R^*`, `R_circ`, `Lambda` and intrinsic `Omega` all fail
subadditivity, with universal non-monomial witness `n=10,(7,73,511)` and
monomial witness `S*S^3=S^4` in `R_8`; positive `Lambda` support-product
bounds hold (55,371 checks). Frobenius powers satisfy
`P_n^{2^a}=1+S^{2^a}+S^{-2^a}`; writing `n=2^e m`, `R=2^a` for `a<e`
stabilizes at `2^e` for `m>1,a>=e` and collapses to identity for `n=2^e`;
for odd `n`, `R(P^{2^a})=1` and `R(Q^{2^a})=floor((n-1)/3)` for all `a`, so
there is no intrinsic linear repeated-execution amplification. Range-capped
lower bounds `D>=ceil(R/R0)`, `V>=n ceil(R/R0)`,
`Omega>=n(2R+ceil(R/R0))` hold; P-side is exact `(1,n,3n)` for all `R0>=1`,
Q-side strictly larger for `n>=7`, exact Q-side attainment open. The
dilation functor `d|n, M=n/d` gives
`ell^*_n(phi_M x)=M(ell^*_d(x)-1)+1`, `R_circ_n=M R_circ_d`,
`R_tw_n=floor((M(ell^*_d-1)+1)/2)`, `Sigma^*_n=M Sigma^*_d`, and lifts
Rule-150 pairs with radii `(M, M floor((d-1)/3))` even when `3|n`. Intrinsic
streaming memory gives `4` vs `2^{2 floor((n-1)/3)}` for the Rule-150 pair
(nonlinear caveat: ECA 1/127/128/254 need only 3 states). Bounded exact
certificates: all-units census `n<=12`, `R^*` classification `n<=12`,
19,992 uncertainty checks, exhaustive lambda equality at `n=5,7,8`, 210..528
sampled cuts at `n=10,11,13,14,16`, 160 Gram/charpoly spots, 82 s-window rows
for `s in {3,5,7}`, `n<=40`, 0 failures. Intrinsic depth (1 for every
non-identity tensor), spacetime volume `n` and depth-1 peak memory `0` still
tie; the separations live in range/area, communication volume, range-capped
depth and streaming memory, and no `B(T)` function witnesses them.

### 6.6 Generalized (2h+1)-balanced ball family and layout-invariant cost vectors (`round18_ca_process2`)

For `h>=1`, `d=2h+1`, `n=dk+r` (`r in {h,h+1}`), let
`B_h=sum_{a=-h}^{h} S^a` in `GF(2)[S]/(S^n+1)`. Then `B_h` is a unit iff
`gcd(d,n)=1`, and its inverse is the residue-class polynomial
`B_h^{-1}=D_k(S^d)` with support sizes `2h+1` vs `2k+1` (Rule 150 is
`h=1`; `B_h=Q` only at `(h,k,n)=(1,1,4)`). Under the `Aff(Z_n)`-minimized
(intrinsic) layout-invariant coordinates the pair has exact cost vector

```
rho_circ : h vs k,       support : 2h+1 vs 2k+1,
span_circ: 2h vs 2k,     q_circ  : 2^{2h} vs 2^{2k},
A_circ  : h vs k,        Omega_circ: n d vs n(2k+1).
```

Thus for fixed `d` (or fixed `h`) the radius/support/communication ratios
diverge linearly and streaming memory exponentially in `k`/`h`, recovering
and extending the Rule-150 layout-robust separation to all odd `d=2h+1`.
Certificates: 156 family rows (`h=1..5`, `k=1..12`, plus Rule-150
`k=13..30`), 236 unit-criterion checks, 82,554 exhaustive canonical-cut
duality checks at `n in {4,5,7,8}` (0 mismatches), 30 shared-layout rows
(`h=1` gap 0/1; `h=2,n=12` shared minimum gap 3), 217 fixed-layout,
144 Frobenius and 72 inverse-power repeated-execution checks, 39 composition
rows plus exact non-subadditivity witnesses (`rho_circ` `n=7`: `1+1<3`;
`span_circ` `n=8`: `2+2<7`), and unit census `n<=12`: 3,457 units, 361
`tau`-fixed pairs, 1,548 distinct pairs, 0 failures. The shared-layout
no-go and the independent-minimization non-subadditivity show that the
separation is intrinsic to the declared layout-minimized coordinates, not
a static-spectrum or single-coordinate artifact.

### 6.7 Myhill–Nerode streaming memory and nonlinear ECA classification (`round18_ca_memory3`)

For every local rule `f` with signed dependency interval `[a,b]` and delay
`d>=max(0,b)`, let `q_f(d)` be the exact Myhill–Nerode state count of the
delay-`d` causal streaming transducer. Then `q_f(d+1)>=q_f(d)` (increasing
delay cannot buy memory), and `q_min(f)=q_f(max(0,b))`. For every
extreme-permutive nonlinear rule (in particular every GF(2)-linear rule and
the 10 left-permutive full-dependency radius-one ECA rules), the exact
theorem `q_f(d)=2^{d-a}` holds; causal direction matters (8 right-permutive-only
rules have `q_min=3`). The generalized `(2h+1)`-ball/inverse family has exact
streaming vector `q_min(B_h)=2^{2h}` vs `q_min(Q_{h,k})=2^{2floor((n-h)/2)}`
and layout-minimized `q_circ=2^{2h}` vs `2^{2k}` (100 exact rows, ratio
`2^{2(k-h)}`). Exhaustive exact classification of all 256 radius-one ECA
rules gives `q_min` distribution `{1:6, 2:22, 3:88, 4:140}` and full-dependency
decisions `3` (88) vs `4` (130). Composition is submultiplicative on the
infinite line; `q_min(B_h^m)=2^{2mh}` in the unwrapped regime, with fixed-layout
wrap failure (`n=4`: `1,1->2`) and layout-conflict failure (`n=8`: `4,4->128`);
odd-`n` Frobenius layout-invariant repeated execution is constant while
fixed-layout memory grows as `2^{2^{a+1}h}`. Exact finite nonlinear power
pairs `(24^k,66^k)` remain matched on all 127 canonical cuts at `n=4` with
minimal memory `10` vs `8` for `k=2,3,4` (`(36,126)` splits at `k=2`; at
`n=5`, `(24,66)` differs on 10/55 small-side cuts), and the estimator bound
`>=Delta/2` gives `Delta q_min=2`; partitioned 2-block layers are all affine,
periodic streaming counts at `d=1` are `{2:2,4:22}`, powers stay in `{2,4}`,
and representative 3-block nonlinear layers have `q=4` (identity) or `12`
(cyclic/Toffoli/Fredkin) at `d=2`, doubling at `d=3`. Layout-invariance limits
are explicit (`Q_5` standard `q_min=16` vs layout-minimized `4`); no `B(T)`
function determines these memory values.

### 6.8 Left-permutive composition, dilation asymmetry and full window classification (`round18_ca_nonlinear3`)

For local rules permutive in their minimal dependency offset, the exact
composition endpoints are `D(f∘g)=[a_f+a_g, b_f+b_g]`, `f∘g` stays
left-permutive, and
`q_min(f∘g)=2^{max(0,b_f+b_g)-a_f-a_g}`; submultiplicativity is equality iff
`max(0,b_f+b_g)=max(0,b_f)+max(0,b_g)` (strict defect only for mixed signs
with `b_f+b_g<0`), giving `q_min(f^m)=q_min(f)^m` for every left-permutive
rule and all `m` (484 ECA pairs, 762 triangular-power rows, 0 failures;
explicit strict witness `30∘(x_{i-2}⊕x_{i-1})`: 8<16). Two-offset theorem:
`|D|=2, max D>=0 => q_min=2^{b-a}` (170 rows, 0 failures); the boundary
counterexample `AND(x_{i-2},x_{i-1})` has `q_min=3<4`. One-sided-permutive
dilation theorem for all `u>=1`: `y_i=x_{i+u}⊕phi(x_{i-u},x_i)` has exact
`q_min=(f_0+f_1)^u` (`3^u` for the 8 one-sided-column `phi`, `4^u` for
XOR/XNOR), while the reflected orientation `y_i=x_{i-u}⊕phi(x_i,x_{i+u})`
has `4^u`: exact causal-orientation asymmetry `(4/3)^u` at identical
dependency offsets. Ring certificates `n in {5,7}` over all units and 10 ECA
rules (100 rows, 0 failures) give `rho(Phi_m)=circ(m^{-1})` and orbit
`q_min` values e.g. rule 30 on `n=5`: `4,9,16,3`. Exhaustive classification
of all 65,536 rules on the four-cell window `(-1,0,1,2)` gives `q_min`
distribution `{1:8, 2:32, 3:176, 4:1384, 5:4176, 6:11456, 7:27584, 8:20720}`;
permutivity is sufficient (0 violations) but 20,760 rules attain `2^W`
without it, and delay monotonicity has 0 violations. Obstructions O1-O6 and
six open questions are recorded; no `B(T)`-based cost or static-to-causal
bridge is claimed.

### 6.9 Two-dimensional cellular boxes and transfer algebra (`round18_ca_2d`)

For arbitrary deterministic layered maps on the `m x n` torus, a 2D box
dependency-cone bridge gives `Sigma_u >= rho_rows`, `Sigma_v >= rho_cols`,
exact `V_cone=(2 Sigma_u+1)(2 Sigma_v+1)` with minimum
`(2 rho_1+1)(2 rho_2+1)`, relabeling-robust bound
`(2 rho_1+1)(2 rho_2+1) >= |supp p|`, and the sharp communication-volume
minimum for product rules `Omega_min = N(2 rho_1+2 rho_2+2)`, attained by two
axis-aligned layers. Transfer algebra: `R_{m,n}=R_m (x) R_n`, product unit
criterion, projection and dilation-lift homomorphisms, `Aut(Z_m x Z_n)`
equivariance, CRT cyclic reduction when `gcd(m,n)=1`, and local-ring criterion
for 2-power sides. 2D matched complete labeled boundary spectra
(`lambda_{C^perp}=lambda_C` plus flat Gram charpoly) hold for every invertible
symmetric GF(2) matrix; row/column width uncertainty is sharp on the product
family. Extensive 2D separation with `Aut`-minimized coordinates:
`Vol_aut=|supp|` attained, and `R_aut_iso=1 vs floor((L-1)/3)` exact on
square tori; the dimension dichotomy gives 1D-reducible rules (explicit
diagonal dilation `phi(i,j)=(i,i+j)`) versus product rules (proved
irreducible by a generating-set argument), with `V_cone` separation
`Theta(sqrt N)` vs `Theta(N)`. Repeated execution obeys the product power law
and matched power spectra, with Frobenius-power intrinsic periodicity no-go for
odd sides. **Honest correction:** the draft claim
`Omega_min=N(2 rho_1+1)(2 rho_2+1)` and a quadratic `Omega` gain are false;
the axis split is strictly cheaper, so the intrinsic `Omega` ratio
`(2k+1)/3` coincides with the lifted 1D pair. The quadratic coordinate is
`V_cone/|supp|`. Uncapped depth, spacetime volume and peak memory tie; no
nonlinear 2D matched pair or 2D partitioned/radius-one-depth result is claimed;
exhaustive all-cut spectra are at `N=8` only.

### 6.10 Multi-rule radius-one semigroup, word metric and intrinsic tradeoffs (`round18_ca_multirule`)

For the radius-one Rule-150-like transfer `P_n=1+S+S^{-1}` on `3∤n`, the
all-`n` order recurrence is `ord(P_{2^A})=2^{A-1}` and
`ord(P_{2^A m})=2^A ord(P_m)` for odd `m>1` (`n<=44` certified), and
`<S> cap <P_n>={1}` for `n>=4, 3∤n`; hence `G_n ~= Z_n x Z_{d_n}` with
unique canonical form `S^s P_n^j`, `|G_n|=n d_n`, and exact word metric
`D_1(S^s P_n^j)=j+min(s,n-s)` with maximum `d_n-1+floor(n/2)` (independent
BFS `n<=16`). Duality `tau(S^s P^j)=S^s P^{-j}` preserves reachability (no
mixed finite/infinite matched pair) but
`D_1(tau p)-D_1(p)=d_n-2j`, maximum gap `d_n-2` at `(P_n,Q_n)`; matched
pairs `(P_n^j,P_n^{-j})` have gap `|d_n-2j|` (`n/2-2` for `n=2^A`);
exhaustive lambda equality holds on 50,168 cuts at `n=5,7` (0 mismatches).
Good decimation classification: `+-<2> subseteq D_n` for odd `n` and
`{1,n-1} subseteq D_n` for even `n`; exact equality is certified for
`n<=44` but is open all-`n`, and reachability is not `Aff(Z_n)`-invariant.
The intrinsic cost chain is
`R_tw <= R_circ <= R_circ_G <= D_circ` and
`R_tw <= D_tw <= D_circ`; all-`n` `R_circ(Q_n)=R_tw(Q_n)=floor((n-1)/3)`.
Census `n<=16` produces `R_circ_G>R_circ` witnesses and layout conflicts
(word penalty up to 18, 224 for `Q_19`; radius penalty up to 3).
`D_circ(Q_n)` and the intrinsic linear gap at `n=2^A` are conditional on the
open all-`n` `D_n` classification (certified `n<=44`). Full radius-one
semigroup BFS `n<=16` and obstruction/open register O1-O8 are recorded; no
quantum/SR/physics, `B`-from-static or `omega>2` claim is made.

### 6.11 Composition defects, layout conflicts and 2D product laws (`round18_ca_composition4`)

For canonical `p=S^s P_n^j`, `q=S^t P_n^k`, the radius-one word metric obeys
`D_1(pq)=D_1(p)+D_1(q)-d_n floor((j+k)/d_n)-(|s|_n+|t|_n-|s+t|_n)`, with
maximum additive defect `d_n+n` (even `n`) or `d_n+n-1` (odd `n`) for
`d_n>=2` (`n`/`n-1` when `3|n`), and repeated execution
`D_1(p^k)=(kj mod d_n)+|ks|_n` is periodic and bounded. For every
`n=0 mod 4`, `n>=8`, `3∤n`, the fixed weight-7 product
`P_n * phi_{n/2-1}(P_n)` has `R_circ=R_tw=1` on both factors but
`R_circ=R_tw` equal to `n/4+1` (`8|n`) or `n/4+2` (`n=4 mod 8`), giving an
unbounded linear subadditivity defect `n/4-1` or `n/4` and a weight-7 mask
with intrinsic radius `Theta(n)`. For odd `n>=7`, `3∤n`, `p=S^{(n-1)/2}P_n`
has twist-optimal decimations exactly `{1,n-1}` while every circular-radius
argmin lies outside this set, so twist and orbit-optimal layouts are
provably disjoint (communication optima `Omega_tw=3n` vs
`Omega_circ=n(2R_circ+1)`). Exact layout-wise maximum defects are `n` (even)
or `n-1` (odd) for `rho_m`, and `2n(n+1)`/`2n^2` for `Omega_m`;
`R_circ<=floor(n/2)-2` is sharp for `4|n` by `S*S^{n/2-1}=S^{n/2}`.
Reachable-layout tradeoffs and 2D product laws
`Vol_aut(P_m x P_n)=9`, `Vol_aut(Q_m x Q_n)=(2k_m+1)(2k_n+1)`,
`Omega_min(a)+Omega_min(b)-Omega_min(ab)=2N(delta_u+delta_v+1)>=2N`, and
linear-regime defect `2N` on every split are certified for the declared
families; the exact non-monomial `R_tw` maximum and general `D_n` remain open.

### 6.12 All-width nonlinear transducer-memory laws (`round18_ca_nonlinear4`)

For binary window rules on `[a,b]` with width `W=b-a` and streaming delay
`d>=max(0,b)`, `L=d-a`, the exact suffix-profile theorem gives
`q_min(f)=|{Sig(w)}|` with
`Sig(w)=((f(w_s..w_{s+W}))_{s<L-W},(P_r(suffix_r w))_{r=min(W,L)..1})`, proved
via sliding-window emission and Myhill–Nerode; it agrees with Mealy refinement
on all `65,808` rules of width `<=3` and all `16` past-window rules on
`[-2,-1]` (0 mismatches). For weight-symmetric rules, `q_min` is the exact
number of directed paths level `1->W` in the tail-class graph of truncated
tails `tau_r(k)=(F(k),...,F(k+W+1-r))` (0 mismatches on all 492 non-constant
symmetric rules `W<=6`), and `q_min=2^W` iff the weight sequence has no three
consecutive equal values, giving exactly `2F_{W+3}` attaining rules among
`2^{W+2}-2` non-constant ones (`6,10,16,26,42,68` for `W=1..6`), with
`2F_{W+3}-2` non-permutive attainments. Threshold rules obey the exact
all-`W`, all-`theta` formula
`q_min(W,theta)=C(W,theta-2)+C(W,theta-1)+C(W,theta)`
(`Theta(W^3)`, strictly below `2^W` for `W>=3`), proved by absorbing-class
ballot decomposition. Class-A single-point monomial rules
`z_W xor [z_0..z_{W-1}=pattern]` have `q_min=W+1` (`W<=4` all polarities,
AND/OR-shift `W<=6`), close under composition, and exhibit strict
submultiplicativity (`3,4->8<12`); a partial-subcube `psi` counterexample
(`W=4`, values `16,9,6,5`) and obstruction register O1–O8 are recorded.
Costs are rule-intrinsic, finite caps only, and never identified with `B(T)`.

### 6.13 Higher-dimensional cellular boxes, axis factorization and matched spectra (`round18_ca_higherdim`)

On the `d`-dimensional torus `Z_{n_1} x ... x Z_{n_d}` (`N=prod n_i`), the
exact dependency-cone bridge gives, after layers `u_1,...,u_s`, the Minkowski
box `B(sum_i u_i)` and `V_cone=prod_i(2 Sigma_i+1)`, with
`Sigma_i(C)>=rho_i(p_M)` for every presentation/layout. The refined inequality
`prod_i(2u_i+1)>=2 sum_i u_i+c(u)>=1+2 sum_i u_i` yields the exact fixed-layout
layered minimum `Omega_min(product mask)=N(2 sum_i rho_i+k)` where
`k=#{i: rho_i>=1}`, attained by `k` coordinate-axis layers; it reduces to
`N(2rho_r+2rho_c+2)` at `d=2`. One `d`-box layer costs
`N prod_i(2rho_i+1)`, strictly worse than `d` axis layers
`N(2 sum_i rho_i+d)` since `prod_i(2rho_i+1)>2 sum_i rho_i+d` for
`rho_i>=1,d>=2` (e.g. `(7,7,7): 9261>3087`). The transfer algebra is a tensor
product of 1D rings with coarsening and dilation homomorphisms, local-ring
odd-weight unit criterion on 2-power tori, CRT cyclic degeneration for
pairwise-coprime sides, and exact `Aut` equivariance (`|Aut|=(168,192,48)`
for `(2,2,2),(2,2,4),(2,3,3)`). For every invertible symmetric `N x N` GF(2)
matrix `P`, self-contained code duality `C_P^perp=C_{(P^T)^{-1}}` and
`lambda_C(A)=r_C(A)+r_C(A^c)-N` prove `B(T_P)=B(T_{P^{-1}})` in all
dimensions, with exhaustive `65,534`-cut certificates at `N=8`, sampled
matches at `N=20` (`820` cuts, symmetric non-involutive `13<->19` on
`(2,2,5)`) and `N=80` (`160` cuts); all units on `Z_2^3` are involutions,
so the first non-trivial 3-torus is `(2,2,5)`. Intrinsic volume obeys
`Vol_aut(p)>=|supp p|` with tight product masks and `228` layout
non-decomposable rows. Extensive separation is `Theta(N)` in `V_cone` but only
`Theta(N^{1/d})` in `Omega_min` (honest negative: no `Theta(N)` communication
volume claim); uncapped depth, spacetime volume and peak memory tie.
Repeated powers obey `(prod_i q_i)^k=prod_i q_i^k` with matched spectra at
every power, and Frobenius powers are `Aut`-images for odd sides (all-`d`
no-go for intrinsic amplification). Caps and open register `K1-K10/Q1-Q7`
(intrinsic all-`S_N` minima, non-product `Omega_min`, nonlinear matched pairs,
partitioned/reversible `d`-dimensional CA, radius law outside linear regime,
classification of tori with symmetric non-involutive units, capped Q-side
attainment) are preserved; no geometric-price, nonlinear, matrix-multiplication
or static-to-causal claim is made.

---

## 7. Heterodox critique, audits, and scope

`round18_heterodox` establishes that `B(T)` is only LU/G_U-invariant while
restriction-monotone prices are GL-invariant, so any `B`-fiber meeting
GL-inequivalent tensors refutes determination definitionally; the
gauge-correct object is `M(T)`/entanglement polytope `Delta_T`. It shows the
unconditional `D_2/U_2` separation is the classical GHZ/W dichotomy (Cayley
hyperdeterminant 2 vs0; three-tangle `8/9` vs0), that `P_theta` is a rescaling
of one CVZ point on star metrics (`H(T;x)=L log2 F_theta(iota_S T)`), and
that abstract Minkowski-additive prices satisfying A1,A2,A5,TB+HL/A6 are
rigid (`f=W_2`). It records that PT rank is LU-only (a spectator filter
changes 4→16). The attempted balanced 1-uniform rigidity upgrade to non-GL
was later **refuted** by `round18_algebraic_restriction` (GHZ_3/GHZ_4 admit
invertible nonunitary local stabilizers); non-GL/incomparability of specific
matched pairs is repaired by the slice-space determinant GL invariant and
full-rank singleton rigidity (`R18AR-06/08`).
`round18_heterodox2/3` independently confirm `Q(T_pauli)=Q(M_2)=2`, resolve
the literature conflict on `Q(M_2)` (CLVW20 Prop.15 vs secondary `Q=3`/`4`
confusions), discover the GF(4) OA bug (fixed), and critique CA
layout/definitional content. Independent wave audits: `round18_q2_audit`
(10 checks, 14 claims: 10 confirmed/4 qualified/2 overclaims refuted/3 open),
`round18_mm_audit` (24 checks, 15/6/1 novelty refuted), `round18_coherent_audit`
(14 checks, 26 entries 16/8/1 refuted/1 open), `round18_ca_bridge_audit` (41
checks, 23 claims 14/8/1 refuted), `round18_wave1_audit` (36 checks, 89
claims 68/20/0/1), `round18_wave2_audit` (19 checks, 41 components
24/14/3/0), `round18_wave3_audit` (17 checks, 65 entries 34/22/5/4), and
`round18_heterodox{,2,3,4}`, `round18_heterodox8`, and `round18_heterodox9`. `round18_heterodox9` performed the final integrated completion audit (11/11 checks; 16 verdicts 13 confirmed/2 qualified/0 refuted/1 open; 6 discrepancies 0 medium/2 low/4 informational) with independent exact spot recomputations of Pauli, `Q(M_2)`, `Q(M_{3,4,4})`, coherent critical arithmetic, group-restriction `I_8` ratio, CA Rule-150/memory/higher-dimensional duality and repro-log consistency; it found no blocker or required mathematical fix, and its editorial D01/D03 items were repaired. `round18_heterodox8`
audited all six wave-17 lanes by independent exact recomputation (11/11 checks;
18 historical verdicts 11 confirmed/5 qualified/1 refuted/1 open; 10
discrepancies D01-D10), finding one label/count error (`R18SNG3-04` 2580 vs
3120) and cap/id/count labels; the coordinator remediated D01-D08 (exact
grid/cap labels, prefixed MM ids, 65,812 CA rule count, five-label canonical
mapping, product-expansion wording) and `remediation_verification` passes
while the historical ledger is preserved. `round18_heterodox4` verified post-rejection
artifact synchronization and found residual stale text/subclaims; the
coordinator fixed all of them (CA bridge full-window/reversible scope,
geometry OA notes/claim06, moment D2 notation, CA spacetime identity displays,
coherent-construction labels), and the audit lane's current runner
`C04_post_audit_residual_remediation_confirmed` verifies all flags are false
while preserving the historical findings. `round18_manuscript_audit` checked
proofs, certificates, counts, provenance and bibliography at the pre-wave-4
snapshot; subsequent manuscript expansion (complete proof blocks, verified
bibliography and appendices) and new-lane integration were reconciled.
`round18_source_novelty` audited primary-source versions/DOIs/theorem labels
for Kleinberg/KSS, CLVW20, KMZ20, Landsberg, Hexagon and Wigderson–Zuiddam,
confirming prior values and flagging the unrefereed/AI-generated Hexagon note
and version clashes. `round18_heterodox5` (16 checks; 26 verdict entries:
11 confirmed, 11 qualified, 3 refuted, 1 open) caught and records the
`round18_spectral_exotic2` `kron_tensor` mixed-radix indexing bug
(`K1(W3^2)=12`, not 6; `phi_K=4=2*2`, invalidating the old `3!=4` witness;
raw `K1` multiplicative failure `12!=4` remains), stale snapshot counts/stale
claims, and an incorrect author attribution in the manuscript audit; all were
corrected and the audit lane's post-remediation verification records the
current flags. `round18_reconciliation_audit` (19 checks, 15 claims, 59-entry
discrepancy register at base) independently recomputed targets/crossing/
quadratic bounds, Rule-150 rows, layout radii and appendices with zero
mathematical mismatches and listed only documentation/ledger/manifest hygiene
discrepancies, which are reconciled in the final snapshot. `round18_moment_asymptotic`, `round18_spectral_exotic2`,
`round18_spectral_monotones2`, `round18_source_novelty`,
`round18_manuscript_audit`, `round18_heterodox4`, `round18_algebraic_asymptotic`,
`round18_spectral_exotic2`, `round18_ca_general`, `round18_mm_rank_sandwich`,
`round18_mm_decouple`, `round18_coherent_n2_exact`, `round18_coherent_n6`,
`round18_coherent_group_algebra` and `round18_ca_general` are integrated with
independent runners/tests; wave-7 `round18_heterodox5`, `round18_source_novelty2`,
`round18_coherent_frontier2`, `round18_spectral_moment3`, `round18_ca_process2`, `round18_mm_frontier2` are
audited in the final snapshot. Historical refuted/qualified verdicts are
retained in audit lanes; target lanes were corrected post-audit (coherent
construction Theorem 1/2 honesty, GF(4) OA values, CA identity/n>=5/n=4/layout
and reversible counterexample, coherent target-13/46 supersession). No
priority, completed-theory, quantum/SR/physics or unsupported novelty claim
is made.

---

## 8. Open problems

1. Exact coherent `Q~(T_trivial)`, `Q~(T_pauli)` in `[9/2^{4/3},4]`,
   equality/difference of the two, and whether coherent maps beat the
   tri-colored/monomial rate. Exact `Q(T_pauli^{(x)n})` for `n>=6` and
   `Q(T_trivial^{(x)n})` for `n>=4` (targets `n=2,3` are now obstructed by
   Theorem 4.2; open upper intervals are `181,724,2896,11585,46341` for
   `T_trivial n=4..8`); whether some finite target is attained. General
   `Q(T_omega)<=N/2` remains open; exact `Q(T(G_3))`, `Q(M_5)` in `[12,14]`,
   `Q(M_{3,3,5}) in [6,7]`, `Q(M_m)` for `m>=5` and exact `R(M_3),R(M_4)`
   remain open (`Q(M_{3,4,4})=8` is now exact).
2. `omega>2`; exact `R~(U_3)>3`; exact `Q~` of `OA±`, twisted, `K_4`-adjacent
   families; F~ multiplicity/additivity and spectral status outside `T_lq`;
   exotic universal spectral points and whether `M(T)` determines all
   universal spectral points/asymptotic restriction; determination/equality
   `M(T_trivial)=M(T_pauli)`, `M(OA_plus)=M(OA_minus)`, `M(Y_3)=M(U_3)`,
   `M(Delta_4)=M(M_2)` (conditional iff `omega>2`).
3. General-N fiber rigidity and layout-invariant causal costs for cellular
   automata (layout-minimized `rho_circ` separation 1 vs floor((n-1)/3);
   shared-layout gap is 0 or 1); nonlinear matched-spectrum separations beyond
   finite caps; whether exact intrinsic causal costs are layout-independent;
   any unconditional geometric-price separator for a balanced matched-B pair.
4. Source Euclidean `P_E` value/ordinary-sum threshold (`d=2..24`);
   higher-dimensional Conjecture F under weaker hypotheses; priority/novelty
   of all constructions bounded to fetched sources; open characteristics
   (`char 2`, arbitrary finite fields/cocycles) and formal Lean/line-by-line
   review of long symbolic case arguments.

---

## References

1. V. Strassen, *Gaussian elimination is not optimal*, Numerische Mathematik 13
   (1969) 354–356, DOI `10.1007/BF02165411` (7-term `M_2` algorithm).
2. S. Winograd, *On multiplication of 2 x 2 matrices*, Linear Algebra and its
   Applications 4 (1971) 381–388, DOI `10.1016/0024-3795(71)90009-7` (`R(M_2)>=7`;
   metadata verified via Crossref reference list, direct publisher fetch HTTP 429
   as recorded in lanes).
3. A. Alder, V. Strassen, *On the algorithmic complexity of associative
   algebras*, Theoretical Computer Science 15(2) (1981) 201–211, DOI
   `10.1016/0304-3975(81)90070-0` (`R(A)>=2 dim A - t(A)`).
4. J. M. Landsberg, *The border rank of the multiplication of two by two
   matrices is seven*, Journal of the American Mathematical Society 19(2)
   (2006) 447–459; arXiv:math/0407224v3, Theorem 4.1 and title theorem.
5. S. Kopparty, G. Moshkovitz, J. Zuiddam, *Geometric rank of tensors and
   subrank of matrix multiplication*, CCC 2020, LIPIcs 169, Article 35, 35:1–35:21,
   DOI `10.4230/LIPIcs.CCC.2020.35`; Discrete Analysis 2023:1, DOI
   `10.19086/da.73322`, arXiv:2002.09472v3, Theorems 1, 2, 3.
6. M. Christandl, P. Vrana, J. Zuiddam, *Asymptotic tensor rank of graph
   tensors: beyond matrix multiplication*, Journal of Computational Complexity
   28 (2019) 57–111, DOI `10.1007/s00037-018-0172-8`, arXiv:1609.07476v2
   (Definition 1.1.1, Examples 1.1.2/1.1.21, Definition 1.1.22, Theorems
   1.1.34 and 1.1.37).
7. P. Vrana, M. Christandl, *Entanglement distillation from
   Greenberger–Horne–Zeilinger shares*, Communications in Mathematical Physics
   352(2) (2017) 621–627, DOI `10.1007/s00220-017-2861-6`, arXiv:1603.03964v2,
   Theorem 1.
8. M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the asymptotic
   spectrum of tensors*, Journal of the American Mathematical Society 36(1)
   (2023) 31–79, DOI `10.1090/jams/996`, arXiv:1709.07851v3, Theorem 1.1,
   Example 1.4, Proposition 1.6, Remark 1.7, Theorem 3.30/Corollary 3.31,
   Corollary 5.7.
9. P. Vrana, J. Zuiddam, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026; unrefereed preprint), Theorem 1.1.
10. V. Strassen, *The asymptotic spectrum of tensors*, Journal für die reine
    und angewandte Mathematik 384 (1988) 102–152, DOI
    `10.1515/crll.1988.384.102`, Theorem 3.8 and Eq. (3.10).
11. V. Strassen, *Degeneration and complexity of bilinear maps: some asymptotic
    spectra*, Journal für die reine und angewandte Mathematik 413 (1991)
    127–180, DOI `10.1515/crll.1991.413.127`.
12. V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, *New bounds for matrix
    multiplication: from alpha to omega*, SODA 2024, DOI
    `10.1137/1.9781611977912.134`, arXiv:2307.07970v2 (abstract:
    `omega <= 2.371552 = 2371552/1000000`).
13. J. Alman, B. Li (listing and committed sibling text; arXiv listing author
    B. Li), *Asymptotic rank speedup theorems, revisited*, arXiv:2605.21738v2
    (23 Sep 2026; unrefereed preprint), Theorem 1.3 (`R~(cw_2) < 3.931`).
14. M. Christandl, A. Lucia, P. Vrana, A. H. Werner, *Tensor network
    representations from the geometry of entangled states*, SciPost Physics 9,
    042 (2020), DOI `10.21468/SciPostPhys.9.3.042`, arXiv:1809.08185v2,
    Proposition 15 (for `n=2`: `M_2` does not restrict to
    `<3>_3`, `Q(M_2)<=2`; also notes the strict gap to border rank 3).
15. R. Kleinberg, *A nearly tight upper bound on tri-colored sum-free sets in
    characteristic 2*, arXiv:1605.08416v1 (26 May 2016; unrefereed v1 only),
    Definition 1/2, Theorem 1/2, Section 3.
16. R. Kleinberg, N. Sawin, M. Speyer, *The growth rate of tri-colored
    sum-free sets*, Discrete Analysis 2018:12, DOI `10.19086/da.3734`,
    arXiv:1607.00047v3, Theorems 1, 2, 13.
17. M. Christandl, F. Gesmundo, J. Zuiddam, *A gap in the subrank of tensors*,
    SIAM Journal on Applied Algebra and Geometry 7(4) (2023) 742–767, DOI
    `10.1137/22M1543276`, arXiv:2212.01668v2 (context only).
18. D. Hernández Serrano, A. Martín del Rey, *A closed formula for the inverse
    of a reversible cellular automaton with (2R+1)-cyclic rule*, Applied
    Mathematics and Computation 357 (2019) 23–34, DOI
    `10.1016/j.amc.2019.03.060`, Theorem 4 (Rule-150 inverse
    `D_k(x^3)`).
19. O. Martin, A. M. Odlyzko, S. Wolfram, *Algebraic properties of cellular
    automata*, Communications in Mathematical Physics 93(2) (1984) 219–258,
    DOI `10.1007/BF01223745` (background additive CA polynomial representation).
20. G. A. Hedlund, *Endomorphisms and automorphisms of the shift dynamical
    system*, Mathematical Systems Theory 3(4) (1969) 320–375, DOI
    `10.1007/BF01691062` (reversible CA finite-radius shift-commuting context).
21. L. Piroli, J. I. Cirac, *Quantum cellular automata, tensor networks, and
    area laws*, Physical Review Letters 125, 190402 (2020), DOI
    `10.1103/PhysRevLett.125.190402`, arXiv:2007.15371v3 (background only; no
    quantum claim).
22. R. Derksen, V. Makam, *On non-commutative rank and tensor rank*, Linear and
    Multilinear Algebra 66(6) (2018) 1069–1084, DOI
    `10.1080/03081087.2017.1337058`, arXiv:1606.06701v1, Definition 1.3,
    Definition 1.5, Lemma 1.8, Definition 1.9, Example 1.6, Proposition 1.11.
23. G. Ivanyos, Y. Qiao, K. V. Subrahmanyam, *Constructive non-commutative
    rank computation is in deterministic polynomial time*, ITCS 2017, LIPIcs
    67, 55:1–55:19, DOI `10.4230/LIPIcs.ITCS.2017.55`, arXiv:1512.03531v6,
    Definition 1.1, Fortin–Reutenauer Theorem 1, Definition 1.2.
24. A. Gordienko, O. Schnabel, *On weak equivalences of gradings*,
    arXiv:1704.07170v2 (11 May 2018), Section 2.1 (normalized 2-cocycles and
    twisted group algebras).
25. M. van den Berg, M. Christandl, V. Lysikov et al., *The moment polytope
    of matrix multiplication is not maximal*, arXiv:2503.22633v1 (28 Mar 2025;
    unrefereed v1), Definition 1.1, Theorem 1.2, Theorem 1.4, Theorem 1.9, Example 4.4.
26. N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, *On
    quantum functionals for higher-order tensors*, arXiv:2604.18283v2 (18 Sep
    2026; unrefereed preprint), Theorem 3.14 / Claim D.3 (context only).
27. G. Vengrovski (AI-generated work), *A quadratic bound for the exact subrank
    of matrix multiplication*, `hexagon:2612.04515v1`, Version 1, 20 Dec 2026,
    7 pages, <https://hexagonmath.org/2612.04515v1> and
    <https://hexagonmath.org/pdf/2612.04515v1>. Direct DNS failed; fetched via
    `https://r.jina.ai/...`. AI-generated and unrefereed; used only as a
    provenance pointer, with an independent self-contained reproof in
    `round18_coherent_algebra`.
28. A. Wigderson, J. Zuiddam, *Asymptotic spectra: theory, applications and
    extensions*, Bulletin of the American Mathematical Society 63(2) (2026),
    DOI `10.1090/bull/1880`, Theorem 4.22 (author final 2025 PDF used as
    recorded in `round18_geometry_compression`/`round18_q2_audit`).

29. F. Gesmundo, J. Zuiddam, `arXiv:2307.06115v2` (12 May 2025; unrefereed v2),
    Lemma 2.5: `Q~(D)=3` for `D=e_1∧e_2∧e_3` (attributed to CW90/CGLV22;
    corroborated by Krishna–Makam; used for `Alt_3`).
30. J. Alman, R. Duan, V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, *More asymmetry yields faster matrix multiplication*, SODA 2025, arXiv:2404.16349v3 (19 Aug 2026; abstract `omega < 2.371177`, improved from `2.371552`; 2025 WZ25 snapshot quotes `2.371339`).

*The exact response ids, URLs, versions, quote hashes and theorem numbers are
stored in the cited lane `notes.md` and `data/results.json` provenance blocks.
2025–2026 preprints (`VZ26`, `2503.22633v1`, `2604.18283v2`, `2605.21738v2`,
`Hexagon 2612.04515v1`) are unrefereed and are explicitly caveated wherever
used. No priority or completed-theory claim is made.*

## Appendix A. Exact certificate/audit map

- **Pauli and matrix multiplication:** `round18_q2_proof`, `round18_q2_adv`,
  `round18_q2_audit` establish `Q(T_pauli)=2`; `round18_mm_connection`,
  `round18_mm_audit`, `round18_mm_rank_sandwich`, `round18_mm_frontier2`,
  `round18_mm_higher`, `round18_mm_border3`, `round18_mm_decouple`, `round18_mm_windows6`,
  `round18_mm_asymptotic2` give `Q(M_2)=2`, `R=Rbar=7`, `Q~=4`,
  `R~=2^omega`, rank/border windows, exact `Q(M_{3,4,4})=8` and
  `Q(M_{m,3,m})=2m`, Wedderburn endpoints and conditional `omega>2` chains.
- **Coherent frontier:** `round18_coherent_obstruction`,
  `round18_coherent_algebra`, `round18_coherent_trivial_n2`,
  `round18_coherent_construction` (post-audit), `round18_coherent_audit`,
  `round18_coherent_n6`, `round18_coherent_group_algebra`,
  `round18_coherent_n2_exact`, `round18_coherent_frontier2`,
  `round18_coherent_structured`, `round18_coherent_rank_methods`,
  `round18_coherent_target_n4`, `round18_coherent_asymptotic3`,
  `round18_coherent_witness4`, `round18_coherent_bounds5`: targets, crossing/quadratic/Fourier bounds,
  brackets, obstructions, exact finite-rate thresholds and open ledger.
- **Algebraic, group, operator and moment separation:**
  `round18_algebraic_sep`, `round18_gauge_reformulation`,
  `round18_moment_spectral`, `round18_algebraic_restriction`,
  `round18_algebraic_asymptotic_sep`, `round18_algebraic_asymptotic`,
  `round18_group_cocycle2`, `round18_group_restriction`, `round18_group_restriction3`, `round18_spectral_no_go3`,
  `round18_operator_algebra3`, `round18_operator_dual4`,
  `round18_operator_matroids`, `round18_operatorsystems`,
  `round18_tensor_subrank5`, `round18_orbit_separator`,
  `round18_geometry_compression`, `round18_geometry_monotones`,
  `round18_spectral_frontier`, `round18_spectral_monotones2`,
  `round18_monotone_frontier4`, `round18_spectral_exotic2`,
  `round18_spectral_moment3`, `round18_spectral_support2`,
  `round18_moment_asymptotic`: profiles, invariants, polytope/separator
  determinations and exact no-gos.
- **Cellular spacetime and causal bridges:** `round18_ca_spacetime`,
  `round18_ca_nonlinear`, `round18_ca_bridge`, `round18_ca_general`,
  `round18_ca_analytic`, `round18_ca_intrinsic2`, `round18_ca_process2`,
  `round18_ca_memory3`, `round18_ca_nonlinear3`, `round18_ca_2d`,
  `round18_ca_multirule`, `round18_ca_composition4`, `round18_ca_nonlinear4`, `round18_ca_higherdim`: Rule-150 and general
  cyclic costs, nonlinear/transducer memory, layout invariants, 2D cone
  transfer and composition-defect laws.
- **Independent audits:** `round18_q2_audit`, `round18_mm_audit`,
  `round18_coherent_audit`, `round18_ca_bridge_audit`,
  `round18_wave1_audit`, `round18_wave2_audit`, `round18_wave3_audit`,
  `round18_heterodox`, `round18_heterodox2`, `round18_heterodox3`,
  `round18_heterodox4`, `round18_heterodox5`, `round18_heterodox6`,
  `round18_heterodox7`, `round18_source_novelty`, `round18_source_novelty2`,
  `round18_manuscript_audit`, `round18_reconciliation_audit`: preserved
  confirmed/qualified/refuted/open ledgers and remediation record.

---

## Appendix B. Exact tables and certificates

### B.1 Coherent target thresholds, crossing and quadratic bounds

`target_n = min{r in Z_{>0}: 16^n r^3 > 729^n}`;
`C_n = r_max(4^n) = floor((1+sqrt(1+8*16^n))/4)` is the crossing-cut
Sylvester upper bound; `U_n = Q(M_{2^n}) <= 2^{n-1}(2^n+1)-1` is the
quadratic duplicate-output upper bound; `T_upper=min(4^n-1,C_n)`.

| n | N=4^n | target_n | C_n | T_upper | status T_trivial | U_n | status T_pauli |
|---:|---:|---:|---:|---:|---|---:|---|
| 1 | 4 | 4 | 3 | 3 | impossible (Q=2 exact) | 2 | impossible |
| 2 | 16 | 13 | 11 | 11 | impossible | 9 | impossible |
| 3 | 64 | 46 | 45 | 45 | impossible | 35 | impossible |
| 4 | 256 | 163 | 181 | 181 | open | 135 | impossible |
| 5 | 1024 | 582 | 724 | 724 | open | 527 | impossible |
| 6 | 4096 | 2076 | 2896 | 2896 | open | 2079 | open |
| 7 | 16384 | 7415 | 11585 | 11585 | open | 8255 | open |
| 8 | 65536 | 26483 | 46341 | 46341 | open | 32895 | open |

The historical `[6,16]`/`[6,12]`/`[6,14]`/`[6,15]` n=2 bounds remain valid
weaker bounds; current unconditional intervals are
`Q(T_trivial^{x2}) in [6,11]`, `Q(T_pauli^{x2}) in [6,9]`, and certified
lower bounds `2,6,16,36,96` for `T_trivial` and `2,6,12,36,72` for
`T_pauli` at n=1..5 (as recorded; higher n lower bounds from tensor
products are in R18CN6-09). The old contraction bound `3*4^{n-1}` is
strictly weaker for n>=3; the `<=12` n=2 certificate remains valid.

### B.2 Exact matrix-multiplication/quadratic ledger

| M_r | constructive lower | quadratic upper | exact/interval |
|---:|---:|---:|---|
| M_2 | 2 | 2 | 2 |
| M_3 | 6 | 6 | 6 |
| M_4 | 9 | 9 | 9 |
| M_8 | 21 | 35 | `[21,35]` |
| M_16 | 81 | 135 | `[81,135]` |
| M_32 | 189 | 527 | `[189,527]` |
| M_64 | 729 | 2079 | `[729,2079]` |

For `M_2`: `R(M_2)=Rbar(M_2)=7`, `Q~(M_2)=4`, `R~(M_2)=2^omega`,
`Q(M_2)=2 < 3=Qbar(M_2)=GR(M_2)`. Exact Strassen 7-term identity and the
slice block form `blockdiag(N,N)` are in `round18_mm_connection`/
`round18_mm_audit`; CLVW20 Proposition 15 already implies `Q(M_2)=2`.

### B.3 Group-basis profiles and PT ranks (`round18_algebraic_sep`)

All listed tensors have live profile `[d,d,d,d^2,d,d^2,d,d]` (with the
seven nontrivial cuts; e.g. `d=4`: `[4,4,16,4,16,4,4]`), singleton Gram
`d I_d`, rank=border=asymptotic rank `d^2`, and exact partial-transpose rank
`d^2/|R|`:

| G, cocycle class | d | profile | PT rank |
|---|---:|---|---:|
| C_4 trivial | 4 | `[4,4,16,4,16,4,4]` | 4 |
| F_2^2 trivial | 4 | `[4,4,16,4,16,4,4]` | 4 |
| F_2^2 Pauli (nondegenerate beta) | 4 | `[4,4,16,4,16,4,4]` | 16 |
| F_2^3 trivial | 8 | `[8,8,64,8,64,8,8]` | 8 |
| F_2^3 k=1 | 8 | `[8,8,64,8,64,8,8]` | 32 |
| F_2^4 classes | 16 | `[16,16,256,16,256,16,16]` | 16, 64, 256 |
| Z_3^2 trivial / nondegenerate | 9 | `[9,9,81,9,81,9,9]` | 9 / 81 |
| D_4 or Q_8 | 8 | `[8,8,64,8,64,8,8]` | 20 |

These give matched-profile non-LU/non-GL/non-restriction pairs; `OA_plus,
OA_minus` have the corrected profile `[4,16,16,4,16,4,4]`, PT rank 16, slice
algebra `Mat_4`. The matched all-cuts-flat `T_sk/S_prime` pair in
`C^3(x)C^3(x)C^3` has common Grams `2I_3` singleton and characteristic
polynomials `(L-2)^3` singleton, `L^6(L-2)^3` pair, `L^26(L-6)` full, with
`maxrank(T_sk)=2 < 3=maxrank(S_prime)` and `ncrank=3` on both.

Exact additional group/cocycle and operator invariants
(`round18_group_restriction`, `round18_operatorsystems`; `d=4/8` values):

| invariant | values / separation |
|---|---|
| `I_4` | `C_4=0`, `F_2^2=192`, `T_alt=-192`, `OA_+=96`, `OA_-=48`, `K_4=288` |
| `I_8` | `D_4=5160960`, `Q_8=-15482880`, `Z_2Z_4 nontriv=-5160960`, `D_4 nontriv=0` |
| `R_8` ratio | `D_4/Q_8=3^8=6561`; zero vs nonzero separates `D_4 nontriv`/`Z_2Z_4 nontriv` |
| `LP` histograms | `D_4 [[2,20],[4,8]]` vs `Q_8 [[2,4],[4,24]]`; `Z_2Z_4 nontriv [[2,12],[4,16]]` vs `D_4 nontriv [[2,20],[4,8]]`; `A_4 nontriv [[2,18],[3,48]]` vs `Z_2Z_6 nontriv [[2,18],[3,12],[6,36]]`; `C_4 [[2,2],[4,4]]` vs `F_2^2 [[2,6]]` |
| `stab_dim(W)` | `T_sk 10` vs `S_prime 4`; `m0 6` vs `m1 5`; `T_trivial 8` vs `T_pauli 11` |
| all-`n` `LP` prime-`p` count | `d^n(|G[p]|^n-1)/2`; torsion pairs `6 vs 2`, `4 vs 6`, `9 vs 3`, `2 vs 4` |

### B.4 Rule-150/cyclic CA exact separation values

For `n>=5`, `3∤n`, `P_n=1+S+S^{-1}`, `Q_n=P_n^{-1}=D_k(S^3)` with
`n=3k+r`, `r in {1,2}`: `rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`,
`A_min=rho`, `Omega_min=n(2rho+1)` (non-identity; identity has
`Omega_min=0`), Model-K `W_R_min=2n(delta+1)` with `delta=rho`,
`D_1(P_n)=1`, `D_R0(Q_n)>=ceil(rho(Q_n)/R0)`, transducer
`q_min(P_n)=4`, `q_min(Q_n)=2^{2 floor((n-1)/2)}`.

| n | rho(P) | rho(Q) | A_min(P/Q) | W_R_min(P/Q) | q_min(P/Q) |
|---:|---:|---:|---|---|---|
| 5 | 1 | 2 | 1 / 2 | 20 / 30 | 4 / 16 |
| 7 | 1 | 3 | 1 / 3 | 28 / 56 | 4 / 64 |
| 8 | 1 | 3 | 1 / 3 | 32 / 64 | 4 / 64 |
| 10 | 1 | 4 | 1 / 4 | 40 / 100 | 4 / 256 |
| 11 | 1 | 5 | 1 / 5 | 44 / 132 | 4 / 1024 |
| 13 | 1 | 6 | 1 / 6 | 52 / 182 | 4 / 4096 |
| 64 | 1 | 31 | 1 / 31 | 256 / 4096 | 4 / 2^{62} |

(The `q_min` columns use the exact linear-transducer theorem; `n=5,7,8,10,
11,13` `rho` identities are certified by exact GF(2) arithmetic in
`round18_ca_nonlinear/depth_certificates` and `round18_ca_spacetime`; the
`n=64` row is the analytic formula, with bounded additive depth certificates
at `n in {5,8,16,32,64}`. The layout-robust cyclic support distance is
`1 vs floor((n-1)/3)` and differs from the standard radius for n>=5 under
certain cyclic relabelings, as recorded in `heterodox3`.)

Composition and layout defects (`round18_ca_composition4`): for canonical
`p=S^s P_n^j`, `q=S^t P_n^k`,
`D_1(pq)=D_1(p)+D_1(q)-d_n floor((j+k)/d_n)-(|s|_n+|t|_n-|s+t|_n)`, with
maximum additive defect `d_n+n` (even `n`) or `d_n+n-1` (odd `n`) for
`d_n>=2`; the weight-7 product `P_n * phi_{n/2-1}(P_n)` on `4|n, n>=8, 3∤n`
has `R_circ=R_tw=1` on both factors and `n/4+1` (`8|n`) or `n/4+2`
(`n=4 mod 8`) on the product, giving linear defect `n/4-1`/`n/4`; the twist/orbit
layout sets are disjoint for `p=S^{(n-1)/2}P_n` (`n` odd `>=7`, `3∤n`);
exact layout-wise `rho_m` defect maxima are `n` (even) or `n-1` (odd), and
`Omega_m` maxima `2n(n+1)`/`2n^2`; `R_circ<=floor(n/2)-2` is sharp for `4|n`;
2D product law `Omega_min(a)+Omega_min(b)-Omega_min(ab)=2N(delta_u+delta_v+1)`.

### B.5 Audit verdict ledger

| lane | checks | verdict summary |
|---|---:|---|
| `round18_q2_audit` | 10/10 | 10 confirmed, 4 qualified, 2 overclaims refuted, 3 open |
| `round18_mm_audit` | 24/24 | 15 confirmed, 6 qualified, 1 novelty refuted |
| `round18_coherent_audit` | 14/14 | 16 confirmed, 8 qualified, 1 refuted, 1 open |
| `round18_ca_bridge_audit` | 41/41 | 14 confirmed, 8 qualified, 1 refuted |
| `round18_wave1_audit` | 36/36 | 68 confirmed, 20 qualified, 0 refuted, 1 open |
| `round18_wave2_audit` | 19/19 | 24 confirmed, 14 qualified, 3 refuted, 0 open |
| `round18_wave3_audit` | 17/17 | 34 confirmed, 22 qualified, 5 refuted, 4 open |
| `round18_heterodox` | 22/22 | 13 confirmed, 7 qualified, 2 reframed, 1 counterexample |
| `round18_heterodox2` | 13/13 | 10 confirmed + 1 counterexample, 4 qualified, 4 reframed, 1 outdated, 2 refuted (raw ledger) |
| `round18_heterodox3` | 12/12 | 18 confirmed, 8 qualified, 4 reframed, 3 refuted |
| `round18_heterodox4` | 12/12 | 17 claims; post-audit residual remediation verified, historical findings preserved |
| `round18_manuscript_audit` | 17/17 | 20-entry verdict ledger (10 confirmed/10 qualified), 17 discrepancies, 15 claims |
| `round18_source_novelty` | 15/15 | 17 novelty verdicts, 12 version/theorem clashes; bounded primary provenance |
| `round18_source_novelty2` | 14/14 | 30 sources, 21 novelty verdicts, 16 version/authorship clashes; reconciliation checks pass |
| `round18_heterodox5` | 16 checks | 15 discrepancies; Kron indexing bug and stale counts found; historical ledger preserved |
| `round18_heterodox6` | 14/14 | 13 confirmed, 5 qualified, 5 refuted, 1 open; balanced-rigidity/Alt3/CA scope audit |
| `round18_heterodox7` | 14/14 | 12 confirmed, 3 qualified, 4 refuted, 1 open; order-8/OA3/data-integrity corrections |
| `round18_heterodox8` | 11/11 | six wave-17 lanes: 18 historical verdicts (11/5/1/1), 10 discrepancies; D01-D08 remediation verified |
| `round18_heterodox9` | 11/11 | final integrated state: 16 verdicts (13 confirmed/2 qualified/0 refuted/1 open), 6 discrepancies (0 medium/2 low/4 informational); no blocker |
| `round18_reconciliation_audit` | 19/19 | 44 discrepancy entries; claim/manuscript/manifest/recomputation reconciliation |

All exact certificate files are deterministic JSON with canonical SHA-256
manifests; the final `tools/verify_manifests.py` snapshot verifies 537
Round-18 hashes across 86 `round18_*` lane manifests (the pre-wave-4 snapshot
had 174 Round-18 hashes), as also recorded in `STATUS.md`. Final integrated
snapshot: 5,150 claims total (1,140 Round-18: 810 proved, 216 independently
reproduced, 78 conjectural, 36 refuted); 4,318 tests across 341 files; Lake
65 jobs; clean pushed `origin/main`.
