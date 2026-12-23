# Round-17 Wave-1 lane `diagonal` — exact audit of the weighted-diagonal full-spectrum construction and the local-filtering loophole

Owner: `round17-diagonal` · round 17 · claim prefix `R17DIAG-`.
Owned paths: `experiments/round17_diagonal/`, `tests/test_round17_diagonal.py`.
Command: `python3 -m experiments.round17_diagonal.run_all`.
Test command: `python3 -m pytest -q tests/test_round17_diagonal.py`.

All central statements below are exact: `int`, `fractions.Fraction`, and a small
multiquadratic radical field `Q(sqrt(squarefree integers))` used only for the
positive diagonal local filters. There is **no floating point, no randomness, no
wall clock, and no sibling-lane import** in the core. Bounded exact scans
support proofs only and never establish asymptotic/unbounded statements.

Status labels: **proved** (exact symbolic/rational proof or identity here),
**independently reproduced**, **numerically supported** (not used),
**conjectural**, **refuted**.

---

## 0. One-paragraph answer

The pair
`D_d = sqrt(d-1)|000> + sqrt(2) sum_{j=1}^{d-1}|jjj>` and
`U_d = sum_{j=1}^{d-1}(|0,j,j>+|j,0,j>+|j,j,0>)`
has **identical complete labeled bipartition spectral profiles for every d>=2**
(one-party Grams both `diag(d-1,2,...,2)`; all three labeled cuts rank d; same
multiplicities; no zero eigenvalues; squared norm `3(d-1)`), while
`D_d = (diag(sqrt(d-1),sqrt(2),...,sqrt(2)) (x) I (x) I) Y_d` is **GL-local
equivalent to the diagonal** `Y_d=sum_{j=0}^{d-1}|jjj>` over `C`/`R`. Hence every
restriction-monotone price satisfies `P(D_d)=P(Y_d)` unconditionally. Conditional
on the unverified source Euclidean Theorem 1.1, `H_E(Y_d)=H_E(D_d)=(3/2)log2 d`
and `H_E(U_d) <= (1/2)log2(27(d-1)^2)`; strict separation follows for **all
d>=25** (the exact threshold of the sufficient inequality `d^3>27(d-1)^2`), while
the **actual separation threshold is OPEN** (d in `{2,...,24}` undecided; d=3 is
the balanced GHZ_3-vs-U_3=cw_2 open case; note U_2 is the three-qubit W state while U_3 is 3-qutrit cw_2). `U_d` is **not** GL-local equivalent to
`Y_d`: its A-slice space has at most one rank-1 line (d=2) or none (d>=3), and
`R(U_d)>=d+1>d=R(Y_d)`. The construction is exactly the local-filtering loophole:
bipartition (Schmidt) spectra are **not** GL-local invariant, whereas prices are;
the diagonal GL orbit realizes every equal full-rank spectrum shape `(p,p,p)`.

---

## 1. Definitions, fields, quantifiers, caps

- Parties `A,B,C`, one leg each, local dimension `d>=2`, Hilbert space `V=(C^d)^{(x)3}`
  (also over `R`). Field of amplitudes: `C` (all exact entries in `Q` or in
  `Q(sqrt(2),sqrt(d-1))`); `U_d,Y_d in Q^{d^3}`. `D_d` is rational only when
  `d-1` and `2` are squares, so over `Q` the matched-spectrum pair is `Y_3` vs
  `U_3` (`d=3`); over `C`/`R` it is available for all `d>=2`.
- `Y_d = sum_{j=0}^{d-1}|j,j,j>` (diagonal/shared label `Delta_{ABC}(d)`),
  `U_d = sum_{j=1}^{d-1}(|0,j,j>+|j,0,j>+|j,j,0>)` (little Coppersmith–Winograd
  / generalized-W tensor; this form is the "little Coppersmith–Winograd
  comparison" of the OpenAI *Arithmetic tensor geometry* paper, Section 1;
  source audit R16-S02/R16-S01), and `D_d = sqrt(d-1)|000> + sqrt(2) sum_{j=1}^{d-1}|jjj>`.
- Normalized reduced density `rho_A(T)=Tr_{BC}|T><T|/<T,T>`; one-party Gram
  `G_A(T)[a,a']=sum_{b,c} T[a,b,c] conj(T[a',b,c])`; spectrum of `rho_A` is
  `Spec G_A / Tr G_A`.
- **Complete labeled bipartition spectral profile** `B(T) = (Spec rho_P(T))_{P in {A,B,C}}`:
  for each of the three labeled bipartitions `A|BC`, `B|AC`, `C|AB` the sorted
  multiset of normalized squared Schmidt coefficients (eigenvalues of `rho_P`),
  with multiplicities, zero eigenvalues, and cut labels retained. (For
  tripartite pure tensors `Spec rho_P` equals the squared singular values of
  the flattening across `P|P^c` divided by `<T,T>`.)
- Restriction preorder: `S <= T` iff `S = (tensor_i L_i) T` for local linear
  maps `L_i`; `S` and `T` are GL-local equivalent iff both `S<=T` and `T<=S`
  (equivalently `S = (tensor_i L_i) T` with all `L_i` invertible).
- A restriction-monotone price `P` assigns reals to nonzero tensors with
  `P(S)<=P(T)` when `S<=T`; the Euclidean spectral price is
  `H_E(T;x)=W(S) log2 F_S(T)` for a spectral point `F_S` (monotone,
  multiplicative, direct-sum additive, normalized `F_S(Delta_all(q))=q`,
  source Thm 1.1(2)), `W(S)` normalized mean width.
- Exact caps (`parameters.caps`): tiny-d certificates `d in {2,3,4,5,25}`;
  threshold scan `d=2..64`; rank/Gram `d<=25`; tensor powers
  `(d,t) in {(2,2),(2,3),(3,2),(4,2)}`; `d=25` power inequalities `t<=3`;
  symmetric constraint scan `d=2..40`.

Exact conventions: floor-style `log2` inequalities are decided by exact integer
powers only (`log2_gt`, no floating approximations); all square roots are kept
symbolically in the radical field.

---

## 2. Unconditional exact results (proved)

### 2.1 One-party Gram matrices and complete labeled profile equality

For **every** `d>=2`, symbolically (exact polynomial/rational-function
identities in `d` verified in `results.json["symbolic_all_d"]`):

- `G_A(U_d)=G_A(D_d)=diag(d-1,2,...,2)` and cyclically for `B,C` (verified
  exactly for `d=2,3,4,5,25` and by the symmetric formulas).
- `Tr G = (d-1)+2(d-1)=3(d-1)=<T,T>`; thus normalized squared spectra are
  `{1/3 (multiplicity 1), 2/(3(d-1)) (multiplicity d-1)}` for all three labeled
  cuts, for both `U_d` and `D_d`. Zero eigenvalue multiplicity is 0 (full rank
  `d`). Hence `B(U_d)=B(D_d)` for all `d>=2` including multiplicities, zeros
  and labels.
- `G_A(Y_d)=I_d` and `||Y_d||^2=d`, so `B(Y_d)` is flat `1/d` (multiplicity `d`). Exact
  rational-function comparison gives `B(Y_d)=B(U_d)` **iff d=3** (at `d=3`,
  `1/3` and `2/(3*2)=1/3` with total multiplicity `1+2=3=d`; for `d!=3`,
  `1/3-1/d=(d-3)/(3d)` and `2/(3(d-1))-1/d=(3-d)/(3d(d-1))` are nonzero).
- Flattening ranks: across every labeled cut, `rank(U_d)=rank(D_d)=rank(Y_d)=d`
  (disjoint nonempty row supports for `U_d`; diagonal supports for `D_d,Y_d`),
  exact for `d=2,3,4,5,25` and structurally for all `d`. Flattening `M M^dagger`
  equals the one-party Gram exactly (`row_gram_equals_gram=true` on all
  certificates).
- Squared norms: `||U_d||^2=||D_d||^2=3(d-1)>0` and `||Y_d||^2=d` (normalization denominators differ; `B` is always computed from normalized `rho_i`).

Exact certificates (including dense `3x9` flattenings at `d=2,3`, sparse tensors,
diagonal Grams, row supports/ranks, normalized multisets and zeros at
`d=2,3,4,5,25`) are in `results.json["tiny_d_certificates"]`.

### 2.2 GL-local equivalence `D_d <-> Y_d` and price invariance

Explicit maps over `C` (in fact positive diagonal over `R`):
`D_d = (L_A (x) I_B (x) I_C) Y_d` with
`L_A = diag(sqrt(d-1), sqrt(2), ..., sqrt(2))`, and
`Y_d = (L_A^{-1} (x) I_B (x) I_C) D_d`,
`L_A^{-1} = diag(1/sqrt(d-1), 1/sqrt(2), ..., 1/sqrt(2))`.
`det(L_A)^2 = (d-1) 2^{d-1} > 0`, so `L_A` is invertible. Exact verifications
of all coefficients and inverse products are in `results.json["gl_equivalence"]`.

Consequently `D_d <= Y_d` and `Y_d <= D_d`; for **every** restriction-monotone
price `P`, `P(D_d)=P(Y_d)` (order-theoretic, unconditional; it does not require
the existence of any particular price beyond assuming a price exists). This is
also true for nonzero scalar multiples, since scalars are invertible local maps.

### 2.3 `U_d` is not GL-local equivalent to `Y_d`; exact rank separation

Let `W_A(T)` be the slice space of `T` across `A` (`d x d` slices
`M_x[b,c]=T[x,b,c]`). For `U_d`,
`W_A(U_d) = span{M_0,M_1,...,M_{d-1}}` with `M_0=diag(0,1,...,1)` and
`M_j=E_{0j}+E_{j0}` (`j>=1`), i.e.
`M(mu,lam) = [[0, lam^T],[lam, mu I_{d-1}]]` (`d`-dimensional).

Exact rank analysis (over `C`, also `R`): rank `0` iff `mu=lam=0`; if `mu=0`,
`lam!=0` rank `=2`; if `mu!=0`, rank `=d-1` if `lam=0` or `lam^T lam=0`, else
`d`. Hence:
- for `d>=3` there is **no rank-1 element** of `W_A(U_d)` (minimum nonzero rank
  is 2);
- for `d=2` the only rank-1 elements are nonzero multiples of `E_{11}` (one
  rank-1 line). Exact structured rank samples are recorded for `d=2,3,4,5,25`.

If `U_d=(A(x)B(x)C)Y_d` with all maps invertible, then the `A`-slice space of
`U_d` equals `span{(B e_j)(x)(C e_j)}_{j<d}`, which is spanned by `d` linearly
independent rank-1 matrices (as `{B e_j}`, `{C e_j}` are bases). This contradicts
"no rank-1 element" (d>=3) or "at most one rank-1 line" (d=2). Therefore
**`U_d` is not GL-local equivalent to `Y_d` for every d>=2** (`proved`,
unconditional). Corollary: `R(U_d) >= d+1 > d = R(Y_d)` (restriction-monotone
rank is GL-orbit invariant; if `R(U_d)=d`, all three factor families are bases
by the flattening lower bound `d`, forcing `W_A(U_d)` to be spanned by `d`
independent rank-1 matrices, contradiction). At `d=2`, `R(U_2)=3` exactly
(3 terms and slice lower bound 3; `U_2` is the W-state class). Exact bounds
`d+1 <= R(U_d) <= 3(d-1)`.

The generic slice `M(1,ones)=[[0,1^T],[1,I]]` has exact determinant `-(d-1)`
and rank `d` for every `d>=2` (verified `d=2,3,4,5,25`), used in §5.

These results show the separation is **not** a trivial GL-renaming: the two
tensors with identical `B` lie in genuinely distinct restriction/GL orbits.

---

## 3. Conditional Euclidean price statements (explicit dependency)

Source inputs (all **unverified preprint**, preserved conditional):
Euclidean Theorem 1.1 (`thm:main`) in OpenAI *Euclidean geometry in the
asymptotic spectrum of tensors*, revised community PDF 87 pp. (Dec 10 2026),
`https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf`
(original `https://github.com/openai/math/tree/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026`),
depends on Theorem 1.2 (`thm:flats`), Theorem 4.3 (`thm:geometry`), Lemma 5.1,
Theorem 5.3 (`thm:flatlaw`), Theorem 6.1 (`thm:hilbert`); ordinary-sum bound
`eq:price-ordinary-sum`; little CW comparison in *Arithmetic tensor geometry*
(Dec 11 2026) Section 1; source audit entries R16-S01/R16-S02 in
`sources/round16_sources.md`. Lean docs 379/107/382/385: only the
finite-dimensional convex CAT(0) chart mean-width law is formalized; the
infinite-dimensional Hilbert extension is unformalized and the Lean statements
are not checked against the paper claims.

Placement (`geometry` in results): unit equilateral triangle in `R^2`,
`A=(0,0)`, `B=(1,0)`, `C=(1/2,sqrt(3)/2)`; pairwise squared distances all 1;
`W({A,B,C})=3/2`, `W({B,C})=1` (exact). General 3-point Euclidean placement has
`W=(x+y+z)/2`; equilateral side `a>0` scales all prices by `a` and leaves the
threshold unchanged.

Using `H(Delta_S(q))=W(S) log2 q` (source Thm 1.1(1)/5.3):
- `H_E(Y_d) = (3/2) log2 d` exactly;
- `H_E(D_d) = H_E(Y_d) = (3/2) log2 d` (GL invariance, §2.2);
- `U_d = T_AB + T_AC + T_BC` with each `T` a wire of dimension `d-1` and price
  `log2(d-1)`; ordinary-sum inequality (derived from spectral-point
  monotonicity + direct-sum additivity: `sum_i T_i <= (+)_i T_i`) gives
  `F_S(U_d) <= 3 (d-1)^{2/3}` and
  `H_E(U_d) <= (3/2) log2(3(d-1)^{2/3}) = (1/2) log2(27(d-1)^2)`;
- lower bound: contracting party `A` with `<0|` maps `U_d` to the wire
  `Delta_{BC}(d-1)`, so `F_S(U_d) >= (d-1)^{2/3}` and
  `H_E(U_d) >= log2(d-1)` (restriction monotonicity; exact map verified).

**Exact sufficient threshold.** `H_E(Y_d) > H_E(U_d)` is implied whenever
`(3/2)log2 d > (1/2)log2(27(d-1)^2) <=> d^3 > 27(d-1)^2`
(decided by exact integer powers). Let `g(d)=d^3-27(d-1)^2=d^3-27d^2+54d-27`.
Exact scan `d=2..64` (0 mismatches between integer sign and exact log
comparison): `g(2)=-19`, `g(17)=-1999`, `g(24)=-459`, `g(25)=73`,
`g(26)=701`; first positive `d=25`, negative for all `2<=d<=24`, positive for
all `d>=25`. Proof: `g'(x)=3x^2-54x+54=3((x-9)^2-63)` is `<0` on `[2,16]` and
`>0` on `[17,24]`, with `g(2),g(24)<0`; and
`g(d+1)-g(d)=3d^2-51d+28 >= 28 >0` for `d>=17` (second difference `6d-48>0`
for `d>=9`), with `g(25)=73>0`. Therefore the strict separation is proved for
**every `d>=25`** (conditional on Euclidean Thm 1.1).

**Equilateral placement is optimal for this bound.** Any 3-point placement has
exponents `alpha_i=x_i/W(S)` with `sum alpha_i=2` and `0<=alpha_i<=1`; the bound
is `sum_i (d-1)^{alpha_i} >= 3 (d-1)^{2/3}` by Jensen convexity of
`t -> q^t` (`q=d-1>0`), with equality iff `alpha_1=alpha_2=alpha_3=2/3` iff
equilateral. Exact sample checks (`q=4`: `8^3>=27*16`; `q=8`: `14^3>=27*64`).
Thus no non-equilateral geometry improves the ordinary-sum threshold.

**Sharpened two-sided elementary bounds.** For `d>=3`,
`(d-1)^{2/3} <= F_S(U_d) <= 3(d-1)^{2/3}` (and `F_S(U_d)<=R(U_d)<=3(d-1)`,
the rank bound being weaker for `d>=3`); target `F_S(Y_d)=d`. Strict separation
from these elementary bounds holds exactly for `d>=25`.

**Tensor powers.** For every `t>=1`, `B(U_d^{(x)t})=B(D_d^{(x)t})` (Kronecker
multiplicativity of the squared-singular-value multiset; exact checks
`(d,t)=(2,2),(2,3),(3,2),(4,2)`, flattening rank `d^t`), and conditional price
gap `>= t*(1/2)log2(d^3/(27(d-1)^2))` (exact integer inequalities
`(25^3)^t > (27*24^2)^t` for `t=1,2,3`). The additive gap grows linearly in `t`.

---

## 4. Local-filtering loophole audit; balanced/intrinsic targets

**Why Schmidt spectra are not GL-invariant while prices are.**
For `T'=(A(x)B(x)C)T`,
`rho_A(T') = A [Tr_{BC}((I(x)B(x)C)|T><T|(I(x)B^dagger(x)C^dagger))] A^dagger / <T',T'>`:
the one-party spectrum transforms by congruence/partial-trace filtering, not by
similarity; only local unitaries (or rather `A^dagger A ∝ I` at the party;
local unitaries act as `rho_A -> U_A rho_A U_A^dagger`) preserve eigenvalues.
Exact certificates: `A=diag(2,1)` on `Y_2` changes `(1/2,1/2)` to `(4/5,1/5)`;
the rational orthogonal `Q=[[3/5,-4/5],[4/5,3/5]]` (in `SO(2,Q)`) preserves
`(1/2,1/2)`. In contrast, the restriction preorder identifies GL-equivalent
tensors (mutual restriction), so **every restriction-monotone price is constant
on each GL-local orbit**. Prices are functions of the orbit; `B` is not.

**What the construction proves (conditional on Thm 1.1 for the price value):**
- `B(D_d)=B(U_d)` with `H_E(D_d)>H_E(U_d)` for all `d>=25`: a full labeled
  bipartition-spectral-profile separation (all multiplicities, zeros,
  normalization, cut labels identical).
- No local-invertible explanation: `U_d` is not GL-local equivalent to `Y_d`
  (and `R(U_d)>=d+1>d=R(D_d)`).
- Robustness: `U_d` and `D_d` are `S_3`-symmetric (port-relabeling invariant);
  threshold independent of equilateral scale; all flattening ranks `d>1` and
  local dimensions equal flattening ranks `d` (genuinely 3-party connected,
  concise, no product-factor padding).
- Extreme scaling: tensor powers retain equality of `B` and linear price gap.
- Locally filtered spectral region `M(T)=closure{B((tensor A_i)T)}`:
  `B(U_d) in M(Y_d)` exactly (because `D_d` is in the orbit of `Y_d`), and
  `B(U_d^{(x)t}) in M(Y_d^{(x)t})` for all `t`. So `M(Y_d)` does **not**
  determine `P(Y_d)`; the region containment is unconditional, the price
  inequality conditional.

**Does not prove (honest limits):**
- **Balanced target:** `rho_i=I/d` at every party iff the spectrum is flat
  `1/d`. For `U_d,D_d` this happens **iff d=3** (exact check: `1/3=1/d` and
  `2/(3(d-1))=1/d` iff `d=3`). At `d=3`, `D_3=sqrt(2)Y_3` is `GHZ_3` and `U_3`
  is `U_3=cw_2` (3-qutrit; not the three-qubit W state `W_3`, which is local-X equivalent to `U_2`); both `Y_3` and `U_3` are balanced and `B`-identical, and the price separation is
  **open** (`H_E(Y_3)=(3/2)log2 3`, `H_E(U_3)` in `[1, (3/2)log2 3 + 1]`). For
  `d>=4` the pair is unbalanced, so the construction does not answer the
  balanced target for `d>=4`.
- Not a "balanced orbit" construction: inside the diagonal GL orbit of `Y_d`,
  flat `p=(1/d,...,1/d)` forces all filter coefficients equal, i.e. a scalar
  multiple of `Y_d` (no nontrivial balanced diagonal filter).
- Not an entropy/von-Neumann separation (spectra are equal by construction),
  not unconditional (Euclidean Thm 1.1 unverified), not a general theorem that
  every `B`-fiber separates, and no 4-party/AME claim.

---

## 5. Spectrum-shape universality on the diagonal GL orbit; threshold investigation

**Equal-triple universality (proved, all d>=2).** For every strictly positive
probability vector `p=(p_0,...,p_{d-1})` (`sum p_j=1`, `p_j>0`),
`T_p = sum_j sqrt(p_j) e_j(x)e_j(x)e_j = (diag(sqrt(p_j)) (x) I (x) I) Y_d`
is GL-local equivalent to `Y_d` (positive diagonal filter, determinant squared
`prod p_j>0`), and `G_A(T_p)=G_B(T_p)=G_C(T_p)=diag(p_j)`; hence
`B(T_p)=(p,p,p)` on all three labeled cuts. Exact rational examples: `d=2`
`p=(1/3,2/3)`; `d=3` `p=(1/2,1/4,1/4)`; `d=4` `p=(1/2,1/6,1/6,1/6)`. `D_d` is
the special case `p=(1/3, 2/(3(d-1)),...,2/(3(d-1)))`. Thus **every full-rank
spectrum shape shared identically by the three labeled cuts is realized on the
GL-local orbit of the diagonal**, with price fixed at `P(Y_d)`.

**Unequal labeled spectra** are also realized on the GL orbit of `Y_d` (so the
diagonal orbit is not confined to equal triples). Exact rational `d=2` witness:
`A=[[1/2,-1/2],[1/2,1/2]]`, `B=[[3/2,-3/2],[1/2,1/2]]`,
`C=[[3/2,-1/2],[1/2,-3/2]]` (all invertible), `T=(A(x)B(x)C)Y_2`, with exact
normalized spectra `(37/50,13/50)`, `(9/10,1/10)`, `(4/5,1/5)` on `A|BC`,
`B|AC`, `C|AB`. General characterization: for `T=sum_j a_j(x)b_j(x)c_j`, the
three spectra are the eigenvalues of `(G_B o G_C)G_A`, `(G_A o G_C)G_B`,
`(G_A o G_B)G_C` (`o` entrywise/Hadamard product; `G_P` Gram matrices),
verified exactly on the witness. Full characterization of achievable labeled
triples for general `d` is **open**. Zero eigenvalues cannot arise on the GL
orbit of `Y_d` (`flattening rank d` invariant).

**Integer-bound obstruction (proved).** For any spectral point `F`,
`F(T)<=R(T)` (since `T <= Delta_all(R(T))`), and by the spectral closure lemma
`F(T)<=border_rank(T)`; but `border_rank(U_d) >= flattening rank = d = F_S(Y_d)`.
Hence **no rank/border-rank/closure upper bound can ever certify strict
separation `F_S(U_d)<d`**, for any `d`. Only fractional-normalized
(diagonal-subset) bounds can cross below `d`.

**Slice-space lemma for diagonal direct-sum dominating tensors (proved).**
Let `T = Delta_ABC(q0) (+) Delta_AB(q1) (+) Delta_AC(q2) (+) Delta_BC(q3)`
restricted by local maps. If `U_d <= T`, then necessarily:
`q0+q_i+2 >= d` for each pair index `i` (generic slice rank `d`: the slice
`M(1,ones)` has determinant `-(d-1)` and rank `d`; a diagonal summand
contributes slice rank `<=q0` (full diagonal), `<=q_i` (pair opposite the
contraction), `<=1` (each remaining pair));
`q0+q_i+q_j+1 >= d` for `i!=j` (flattening ranks); and
`q0+q1+q2+q3 >= d+1` (tensor rank, since `R(U_d)>=d+1`).
Known construction: `q0=0`, `q1=q2=q3=d-1`, cost `3(d-1)^{2/3}`, threshold 25.
Necessary constraints alone allow the symmetric tuple `q0=0`, `q_i=d-2`
(exact integer scan `d=2..40`: symmetric constraint tuples can satisfy
`27 q^2 < (d-q0)^3` only for `d>=23`, first at `d=23`; `h(d)=d^3-27(d-2)^2`
has `h(22)=-152<0<h(23)=260`), which would give threshold `23` **iff**
`U_d <= Phi_{d-2}` is realized by local maps. That attainability is **open**
(and asymmetric tuples were not exhaustively ruled out). Do **not** claim 23 or
25 as the actual tensor-price threshold.

**d=3 balanced case (open).** Target `F_S(Y_3)=3`, `H_E(Y_3)=(3/2)log2 3`.
Bounds `F_S(U_3) in [2^{2/3}, 3*2^{2/3}]`, i.e.
`H_E(U_3) in [1, (3/2)log2 3 + 1]` (exact identities:
`(1/2)log2 108 = (3/2)log2 3 + 1`, `1 < (3/2)log2 3 < 108^{1/2}` in log2
units). No strict conclusion; the ordinary-sum bound is `H_E(Y_3)+1` exactly.

**d=2 case (open for the pinned Euclidean spectrum `F_S`; unconditional
separation for CVZ `F_theta`/`P_theta` in remediation lanes).** `U_2` is the
local-X flip of `W_3`; exact polynomial identity
`[(e_0+eps e_1)^{(x)3}-e_0^{(x)3}]/eps -> |100>+|010>+|001|` gives
`border_rank(W_3)<=2`, hence `F_S(U_2)<=2=F_S(Y_2)` (conditional on
spectral-point axioms + closure lemma). Bounds `F_S(U_2) in [1,2]`; no strict
`F_S` separation established here. However, the uniform CVZ quantum
functional `F_theta` gives `F_theta(D_2)=2 > F_theta(U_2)=(27/4)^{1/3}` and
the CVZ-induced finite-metric price `P_theta` separates the pair
unconditionally (`round17_uncond`, `round17_geoexist`); that is a different
spectral point from the pinned Euclidean source `P_E`.

---

## 6. Explicitly conditional vs unconditional ledger

- **Unconditional (exact algebra/order theory):** Gram matrices and profiles
  (§2.1), GL equivalence and price invariance (§2.2), GL non-equivalence and
  rank separation (§2.3), threshold of `d^3>27(d-1)^2` (`d>=25`, §3),
  equilateral Jensen optimality (§3), power-profile equality (§3), loophole
  congruence facts and balanced table (§4), spectrum-shape equal-triple
  universality and unequal witness (§5), integer-bound obstruction and
  slice-space lemma (§5), d=2 border degeneration identity (§5).
- **Conditional on unverified source Euclidean Theorem 1.1** (Thm 1.2/4.3/5.3/6.1
  architecture; ordinary-sum `eq:price-ordinary-sum` is derived from the
  spectral-point axioms): existence of `H_E/F_S`; values
  `H_E(Y_d)=H_E(D_d)=(3/2)log2 d`; upper bound `H_E(U_d)<=(1/2)log2(27(d-1)^2)`;
  strict separation for all `d>=25`; `F_S(U_2)<=2` and all closure bounds;
  tensor-power price gap.
- **Open:** actual first threshold (at least d=3, at most d=25);
  balanced d=3 GHZ_3 vs U_3=cw_2 (3-qutrit; not the 3-qubit W state); attainability `U_d<=Phi_{d-2}`; full spectrum-shape
  characterization for unequal labeled triples; 4-party/AME analogues.

---

## 7. Reproduction

```bash
python3 -m experiments.round17_diagonal.run_all
python3 -m pytest -q tests/test_round17_diagonal.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic canonical `data/results.json` and `manifest.json`
(SHA-256 of results and of every owned source file, including `notes.md`,
`claims.tsv` and `tests/test_round17_diagonal.py`). Re-running reproduces the
same bytes; the test suite checks schema, hashes, determinism, no-float
hygiene, and every exact mathematical certificate above.
