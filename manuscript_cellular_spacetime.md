# Cellular spacetime realization costs concealed by complete bipartite spectra

**Standalone cellular-spacetime manuscript** · extracted from the verified
Round-18 cellular-automata programme at base `c90de8a` (clean `origin/main`).
This manuscript is intentionally separate from the broad integrated
`manuscript_round18.md`: it develops only the classical cellular-spacetime /
boundary-transducer theory, with exact definitions, proofs, caps and
certificates. Extracted scope and deviations are recorded in
`notes/cellular_spacetime_paper_extraction.md`.

## Abstract

Complete labeled bipartite spectra and even local-unitary equivalence of
boundary tensors can conceal unbounded differences in the spacetime cost of
classical cellular processes. For the periodic binary ring of size
`n>=5` with `3` not dividing `n`, the Rule-150 transfer matrix
`P_n=1+S+S^{-1}` and its inverse `Q_n=1+∑_{i=1}^k(S^{3i}+S^{-3i})`
(`n=3k+r`, `r in {1,2}`) define graph tensors with identical complete labeled
spectra on all `2^{2n}-2` cuts: their binary graph codes are dual, so a
product of local Hadamard unitaries maps one boundary tensor to the other.
Nevertheless their minimum one-layer causal radius is `1` versus
`floor((n-1)/2)`, their range-capped nearest-neighbor depth is `Omega(n)`, their fixed-layout
communication volume is `3n` versus `Theta(n^2)`, and their causal streaming
memory is `4` versus `2^{2 floor((n-1)/2)}`. Layout-minimized coordinates
(`rho_circ`) retain an unbounded `1` versus `floor((n-1)/3)` separation, while
their communication-volume ratio is only linear in the ring side; we state
both scopes precisely. We give exact fixed-layout and orbit-minimized cost
calculus, generalize the pair to every odd-ball family `B_h`, classify
nonlinear and streaming-transducer memory via Myhill–Nerode residues (including
all-width suffix-profile, symmetric/Fibonacci attainment, threshold-binomial
and class-A laws), extend the dependency-cone/transfer-algebra theory to
two- and arbitrary-dimensional tori, and establish exact composition,
layout-conflict and repetition costs. Finally we separate what boundary data
and presentation data determine: one-layer intrinsic costs are governed exactly
by the rule's dependency radius (and its declared orbit minimum), streaming
memory by residual-state equivalence, while complete labeled boundary spectra
and local-unitary orbits determine neither. The general characterization
question is stated precisely as an open programme with proved determination
laws and explicit obstructions.

---

## 1. Introduction and results

A classical cellular process on a finite periodic box is specified by a local
rule, or equivalently by a transfer object and a boundary tensor. Two natural
questions are:

1. when do two boundary tensors have the same complete labeled bipartite
   information, and
2. what minimal causal spacetime resources are needed to realize their
   process?

The Round-18 programme answered both in exact finite models. The strongest
conceptual outcome is a family of matched-spectrum pairs with arbitrarily
divergent causal realization costs: complete local boundary spectra, and in
fact an explicit product-local-unitary equivalence, do not determine the
causal spacetime cost of realizing the boundary process. This paper states the
verified classical CA theory in one place, separates fixed-layout from
layout-minimized coordinates, and states the exact scope of what is and is not
determined by boundary versus presentation data.

For `n>=5`, `3` not dividing `n`, and `n=3k+r` (`r in {1,2}`):

| coordinate | `P_n=1+S+S^{-1}` | `Q_n=P_n^{-1}` | scope |
|---|---:|---:|---|
| complete labeled spectrum `B(T)` | identical | identical | every one of `2^{2n}-2` cuts |
| local unitary relation | `H^{⊗2n}` | maps `P_n` to `Q_n` | product local Hadamard |
| standard circular support radius | `1` | `floor((n-1)/2)` | fixed layout `Z_n` |
| layout-minimized `rho_circ` | `1` | `floor((n-1)/3)` | `Aff(Z_n)` orbit minimum |
| nearest-neighbor depth (`R0=1`) | `1` | `>=floor((n-1)/2)` | range-capped |
| uncapped intrinsic depth | `1` | `1` | one wide layer suffices |
| fixed-layout communication `Omega` | `3n` | `n(2floor((n-1)/2)+1)` | `Theta(n^2)` |
| layout-minimized `Omega_circ` | `3n` | `n(2floor((n-1)/3)+1)` | ratio `Theta(n)`, not `Theta(n^2)` |
| streaming transducer memory `q_min` | `4` | `2^{2floor((n-1)/2)}` | causal streaming model T4 |

The distinction between fixed-layout radius and layout-minimized radius is
essential: cyclic relabeling can shrink the inverse mask radius from
`floor((n-1)/2)` to `floor((n-1)/3)`, and the communication ratio changes
accordingly. The exact results include:

- **Cyclic algebraic pairs and matched spectra** (`round18_ca_spacetime`,
  `round18_ca_general`, `round18_ca_intrinsic2`, `round18_ca_analytic`):
  inverse formula `P_n Q_n=1`; duality involution `tau(p)=rev(p^{-1})`;
  complete-label flat Gram formula; exhaustive small-`n` censuses; shared-layout
  gaps and `rho_circ`/`R_tw` calculus; s-window inverse theorem (with prior-art
  caveat to HSMR2019 Theorem 1) and generalized ball family `B_h`
  (`round18_ca_process2`).
- **Nonlinear and transducer laws** (`round18_ca_nonlinear`,
  `round18_ca_memory3`, `round18_ca_nonlinear3`, `round18_ca_nonlinear4`):
  dependency-cone inequalities for arbitrary deterministic Boolean layers;
  Myhill–Nerode streaming memory `q_min`; all-256 ECA classification;
  left-permutive composition and one-sided dilation asymmetry; exhaustive
  four-cell-window distribution; all-width suffix-profile theorem; symmetric
  path/Fibonacci attainment law; threshold binomial formula; class-A `W+1`
  law.
- **Geometry, transfer algebra and dimensions** (`round18_ca_2d`,
  `round18_ca_higherdim`): product-ring decomposition
  `R_{n_1..n_d}=⊗_i R_{n_i}`, Minkowski dependency cone
  `V_cone=∏_i(2Sigma_i+1)`, exact fixed-layout layered minimum
  `Omega_min=N(2sum rho_i+k)` for product masks, strict box-versus-axis
  inequality, matched spectra for every invertible symmetric GF(2) matrix in
  all dimensions, `Vol_aut>=|supp p|`, and honest scaling limits.
- **Composition, layout and repetition** (`round18_ca_bridge`,
  `round18_ca_multirule`, `round18_ca_composition4`, repaired in
  `round20_ca_repair`): Model K dependence bridge, word metric
  `D_1(S^s P_n^j)=j+|s|_n` with the piecewise duality gap
  `((-j) mod d_n)-j`, exact composition defect laws, unbounded linear
  `R_circ/R_tw` subadditivity defects (with the unit-admissibility and
  largest-gap proof), disjoint twist/orbit optimal layouts, and
  Frobenius/repetition no-gos.

No claim about quantum mechanics, special relativity, physics, biology or
agency is made. No claim of a complete general characterization of causal
costs is made; Section 7 gives exact determination laws for declared models and
the precise open question.

---

## 2. Models, fields and notation

### 2.1 Rings, supports and layouts

Let `GF(2)` be the binary field and

```
R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)
```

for a periodic ring of `n` cells (the sign is identical in characteristic 2).
A mask `p in R_n` is identified with a subset `supp(p) subset [0,n-1]`; write
`p=∑_{i in supp(p)} S^i`. Multiplication is cyclic convolution. The
circular support radius and span are

```
rho(p) = max_{i in supp p} min(i, n-i),
ell(p) = max supp p - min supp p  (on an interval lift),
Lambda(p) = ceil((|supp p|-1)/2),
```

and the unit decimation action is `phi_m(p)(i)=p(m^{-1}i mod n)` for
`m in Z_n^*`; for odd `n`, `Aff(Z_n)={i -> m i + t : m in Z_n^*, t in Z_n}`.
For `d>=2` and side lengths `n_1,...,n_d`, set

```
R_{n_1..n_d}=GF(2)[S_1,...,S_d]/(S_1^{n_1}+1,...,S_d^{n_d}+1), N=prod n_i.
```

A `d`-dimensional box support has coordinate radii `rho_i(p)=max_{a in supp p}
min(a_i,n_i-a_i)`; standard `Aut(Z_{n_1} x ... x Z_{n_d})` acts by group
automorphisms, and layout-minimized quantities are minima over the declared
orbit.

### 2.2 Transfer maps, boundary tensors and complete labeled spectra

A deterministic translation-invariant map on a periodic ring has boundary
function `F_p: GF(2)^n -> GF(2)^n` induced by multiplication by `p` in `R_n`
(or an arbitrary Boolean translation-invariant local rule when stated
nonlinear). Its equal-superposition graph tensor on `2n` labeled parties
(input/output legs) is

```
T_p = ∑_{x in GF(2)^n} |x>_{in} ⊗ |F_p(x)>_{out}.
```

More generally, for any binary linear code `C <= GF(2)^E` of length `|E|=2n`
and `dim C=n`, define `T_C = ∑_{x in C} |x>` with amplitudes `1` over `Q`.
For every nonempty proper labeled subset `A subset E`, let

```
rho_A(T_C) = Tr_{A^c}|T_C><T_C| / <T_C,T_C>
```

and let `B(T_C)` be the tuple over all `2^{2n}-2` labeled cuts of the exact
normalized nonzero eigenvalue multiset of `rho_A(T_C)`, multiplicities and
zeros included. Two tensors are **complete-labeled-spectrum matched** if
`B(T_1)=B(T_2)` for every labeled cut. Local unitary or local invertible
`GL` changes of the `2n` parties act on the boundary tensor; a product local
Hadamard `H^{⊗2n}` is a local unitary over `R`.

For a linear transfer matrix `P in Mat_{n x n}(GF(2))` whose graph code is
`C_P={(x,Px):x in GF(2)^n}`, the code rank function is
`r_C(A)=dim proj_A(C)` and the cut parameter is

```
lambda_C(A) = r_C(A) + r_C(A^c) - dim C.
```

For a graph code `dim C=n`; all cuts are flat: `rho_A(T_C)` has
`2^{lambda_C(A)}` nonzero eigenvalues each equal to `2^{-lambda_C(A)}`.
For a general definition, `r_C(A)=dim proj_A(C)` and `lambda` may be
computed from the exact Gram matrix; all cited bounded certificates compute
exact integer Gram matrices, characteristic polynomials and ranks over `Q`.

### 2.3 Causal realization models and cost coordinates

We use the following declared models; each theorem below states its model.

- **Fixed-layout deterministic layered model (M1).** On `Z_n` or `Z_{n_1} x
  ... x Z_{n_d}`, `tau` synchronous layers; layer `s` has box radii
  `u_s=(u_{s,1},...,u_{s,d})` and an arbitrary Boolean local rule reading
  the box of that radius. For `d=1`, `R_s=u_s`, `R(C)=max_s R_s` and
  `A(C)=R(C)*tau`; in the `d`-dimensional box model with maximum radii
  `U_i=max_s u_{s,i}`, the box-time area variant is
  `A_box(C)=tau*∏_i(2U_i+1)`, reported separately. Coordinates:
  `Sigma_i=∑_s u_{s,i}`, `tau`, `Omega=N ∑_s ∏_i(2u_{s,i}+1)`,
  `V_cone=∏_i(2Sigma_i+1)`, `V_st=N tau`, `M_peak=N` if `tau>=2` else `0`.
- **Range-capped depth:** `D_{R0}(F)=min{tau: some presentation has all layer
  radii <=R0}`; `D_R0` is `infinity` if none exists.
- **Layout-minimized / intrinsic model (M2).** Minimize M1 coordinates over the
  declared layout group `G` (cyclic/decimation or `Aut` of the torus). In
  particular `R_circ(p)=min_m rho(phi_m p)`, and the twisted range
  `R_tw(p)=min_{m,t} rho(S^t phi_m p)`, with accompanying `Omega_circ`,
  `Omega_tw`, `Vol_aut`, etc.
- **Model K / dependence-radius model (M3).** `round18_ca_bridge`: uniform
  Boolean CA layers with nonempty read-offset sets `O_s` and radii `R_s`;
  `delta(Phi)=∑_s R_s`; communication coordinate
  `W_R_min=2N(delta+1)` for non-identity tensors, and
  `W_R_min(tau)=2N(rho(P)+tau)` in the linear fixed-depth case. The sparse
  read-offset coordinate `X_A` is scoped to full-window contiguous-arc
  presentations (see Section 3.6).
- **Causal streaming transducer T4 (M4).** A local rule with signed dependency
  interval `[a,b]` (`a<=0<=b`, `W=b-a`) and delay `d>=max(0,b)` is realized by
  a deterministic causal Mealy/streaming machine with state set `Q`, output
  at time `t` depending on past inputs and delay; `q_f(d)` is the minimum
  exact Myhill–Nerode state count and `q_min(f)=q_f(max(0,b))`. This is a
  causal streaming cost, not a fixed-layout tensor-network bond dimension.
- **Partitioned CA (M5).** A layer partitions the ring into `b`-cell blocks
  and applies a block-local rule; `Omega_P(C)=n ∑_t b_t`; `2`-block rules
  are affine in the binary case.

All central statements use exact `int`, `Fraction`, `GF(2)` linear algebra,
`Q(i)`/cyclotomic fields where stated, and exact integer Gram/characteristic
polynomials. No floats, randomisation, clocks, third-party numerical libraries
or sibling imports occur in the evidence modules; finite scans have declared
caps and certify only finite facts. The exact lane-level certificate map is in
Section 8.

---

## 3. Cyclic algebraic boundary transducers and Rule 150

### 3.1 The Rule-150 inverse pair

**Theorem 3.1 (inverse formula; `round18_ca_spacetime`, R18CA-01).** Let
`n>=4`, `3` not dividing `n`, and write `n=3k+r` with `r in {1,2}`. In `R_n`,
`P_n=1+S+S^{-1}` is a unit with

```
Q_n = P_n^{-1} = D_k(S^3) = 1 + ∑_{i=1}^k (S^{3i}+S^{-3i}).
```

The support of `Q_n` is
`{e in [0,n-1] : e mod 3 in {0, n mod 3}}`, of size `2k+1`, and

```
rho(P_n)=1,    rho(Q_n)=floor((n-1)/2).
```

Moreover `P_n != Q_n` for `n>=5`, while at `n=4`,
`P_4=Q_4=1+S^3+S` (since `S^{-1}=S^3` and `P_4^2=1`).

*Proof.* Expand `P_n D_k(S^3)`. Each factor contributes three exponents
`3i-1,3i,3i+1`; these intervals are disjoint for `i=0,...,k`, so the product
is `∑_{j=-(3k+1)}^{3k+1} S^j` in characteristic 2. If `n=3k+1`, the range
`[-n,n]` contains residue `0 mod n` three times and every other residue twice,
hence reduces to `S^0=1`. If `n=3k+2`, the range `[-(n-1),n-1]` contains
residue `0` once and every other residue twice, again giving `1`. The support
statement gives `2k+1` terms. For `rho(Q_n)`, `min(e,n-e)<=floor(n/2)`; the
antipode `n/2` for even `n` lies in the third residue class, while for odd
`n` two consecutive residues `r,r+1` include a support residue at distance
`(n-1)/2`, and for even `n` the residues adjacent to `n/2` give
`n/2-1=floor((n-1)/2)`. Finally `P_n=P_n^{-1}` implies `P_n^2=1`, i.e.
`1+S^2+S^{-2}=1`, so `S^4=1` in `R_n`, hence `n|4`; among `n>=4,3∤n` only
`n=4`, where `Q_4=P_4`. QED

The exhaustive exact certificate checks 38 values `n in [4,60]` by cyclic
polynomial arithmetic; the unit/order census for all `2<=n<=14` (`13,824`
units) is in `round18_ca_general`.

### 3.2 Complete labeled spectra, code duality and local unitaries

**Theorem 3.2 (matched complete labeled spectra; `round18_ca_spacetime`
R18CA-02, `round18_ca_general` R18CAG-02/03, `round18_ca_higherdim`
R18CAHD-04).** Let `C <= GF(2)^E` be a binary linear code with `|E|=2n`,
`dim C=n`, and let `C^perp` be its dual. Then:

1. `lambda_{C^perp}(A)=lambda_C(A)` for every labeled subset `A subset E`;
2. the reduced Gram `rho_A(T_C)` is flat with `2^{lambda_C(A)}` nonzero
   eigenvalues equal to `2^{-lambda_C(A)}`, so `B(T_C)` is determined by
   `lambda_C`;
3. consequently `B(T_C)=B(T_{C^perp})`.

For an invertible transfer matrix `P` on `GF(2)^n`,
`C_P^perp = C_{(P^T)^{-1}}`; if `P` is symmetric, then
`C_P^perp=C_{P^{-1}}`. In particular, for every `n>=4`, `3∤n`,
`B(T_{P_n})=B(T_{Q_n})` on all `2^{2n}-2` labeled cuts, and for `n>=5` the
tensors are distinct.

*Proof.* For a code `C` on `E=A union A^c`, write
`K_A=C cap F_2^{A^c}` and `r_C(A)=dim proj_A(C)`. The projector identity
`(proj_A C^perp)^perp = {v in F_2^A : (v,0) in C}` gives the standard dual
rank identity
`r_{C^perp}(A)=|A|-dim K_{A^c}(C)`, where
`dim K_{A^c}(C)=dim C-r_C(A^c)`, so `r_{C^perp}(A)=|A|-dim C+r_C(A^c)`.
Adding the formulas for `A` and `A^c` and subtracting
`dim C^perp=|E|-dim C` gives
`|A|+|A^c|-2dim C+r_C(A)+r_C(A^c)-|E|+dim C
 = r_C(A)+r_C(A^c)-dim C = lambda_C(A)`. The flattening
`M_A(x_A,x_{A^c})=1_C(x_A,x_{A^c})` satisfies `M_A M_A^T = 2^{dim K_A} J`
where `J` is a block all-ones matrix, and `J^2=2^{dim K_{A^c}}J`; hence
`(M_A M_A^T)^2=2^{n-lambda_C(A)}M_A M_A^T`. Its rank is
`2^{lambda_C(A)}` and its unique nonzero eigenvalue is
`2^{n-lambda_C(A)}`; normalizing `<T_C,T_C>=2^n` gives the flat eigenvalues
`2^{-lambda_C(A)}` of multiplicity `2^{lambda_C(A)}`. For the graph code,
`(u,v) in C_P^perp` iff `u·x+v·Px=0` for all `x`, which in characteristic 2
means `u=P^T v`, so `C_P^perp=C_{(P^T)^{-1}}`. Distinctness: a graph code
determines its transfer matrix, and `P_n!=Q_n` for `n>=5` by Theorem 3.1.
QED

**Proposition 3.3 (product local Hadamard maps dual graph tensors).** Let
`P` be invertible over `GF(2)` and let `H=(1/sqrt(2))[[1,1],[1,-1]]` be the
normalized Hadamard gate. Then

```
H^{⊗2n} (2^{-n/2} T_P) = 2^{-n/2} T_{(P^T)^{-1}}
```

as a unitary identity over `R`; if `P` is symmetric this maps `T_P` to
`T_{P^{-1}}`. Consequently matched graph tensors from `n>=5` are not merely
spectrum-matched but product-local-unitary equivalent, while their causal cost
coordinates below differ without bound.

*Proof.* For `T_P=∑_x |x,Px>` with normalized state
`2^{-n/2}T_P`, applying `H^{⊗2n}` gives coefficient at `(u,v)`:

```
2^{-n/2} 2^{-n} sum_x (-1)^{u·x + v·Px}
= 2^{-n/2} [u=P^T v].
```

Writing `v` in place of `u=P^T v` and using invertibility of `P` gives the
normalized equal superposition over `C_{(P^T)^{-1}}`. QED

Exact certificates: the code subspace identity for all `128` units at `N=8`
and all `65,534` labeled cuts at `N=8`; `820` sampled cuts at `N=20` for the
symmetric non-involutive pair `13<->19` on `(2,2,5)`; `160` sampled cuts at
`N=80`; `148` exact integer Gram rows; `1022` and `16,382` exhaustive cuts at
`n=5,7`; and exhaustive `n=5,6,7` matched pairs (`186,848` cuts) in
`round18_ca_general`/`round18_ca_spacetime`.

### 3.3 Fixed-layout causal determination by dependency radius

**Theorem 3.4 (dependency-radius determination; `round18_ca_spacetime`
R18CA-03, `round18_ca_nonlinear` R18CAN-01/02).** Let `f` be any deterministic
translation-invariant Boolean map on `Z_n` (`n` cells) with dependency support
`D(f)` and circular dependency radius

```
dep(f)=max_{j in D(f)} min(j,n-j).
```

For every presentation `C` by `tau` deterministic Boolean layers of radii
`R_1,...,R_tau` computing `f`:

```
sum_s R_s >= dep(f),       max_s R_s * tau >= dep(f),
tau >= ceil(dep(f)/R0) if all R_s<=R0,
max_s R_s >= ceil(dep(f)/tau0) if tau<=tau0,
Omega(C)= n sum_s (2R_s+1) >= n(2 dep(f)+1)  (for f!=1 or tau>=1).
```

For non-identity `f`, the intrinsic minimum one-layer radius, causal area and
communication volume are exactly

```
A_min(T_f)=rho_min(f)=dep(f),
Omega_min(T_f)=n(2 dep(f)+1),
```

attained by a single layer of radius `dep(f)` (and the empty `tau=0`
presentation gives `0` for the identity map). In particular for the distinct
Rule-150 pair (`n>=5,3∤n`):

```
rho_min(P_n)=1, rho_min(Q_n)=floor((n-1)/2),
Omega_min(P_n)=3n, Omega_min(Q_n)=n(2 floor((n-1)/2)+1),
D_R0(P_n)=1, D_R0(Q_n)>=ceil(floor((n-1)/2)/R0).
```

*Proof.* By induction on layers, output cell `i` after `s` layers depends only
on input cells within circular distance `∑_{t<s}R_t`. If `sum_s R_s<dep(f)`,
an input bit at the maximal support offset cannot affect output `0`, contrary
to the definition of the dependency set. The same cone argument gives
`max_s R_s*tau>=sum_s R_s>=dep(f)` and the range-capped bounds. Summing
`n(2R_s+1)` gives the communication lower bound. A single layer of radius
`dep(f)` on a circular window of that radius implements the rule, giving
equality for non-identity `f`. Substituting Theorem 3.1 gives the final
values. QED

**Corollary 3.5 (local bit-flip/Klein orbit no-go; `round18_ca_nonlinear`
R18CAN-03).** Any product of single-leg bit-flip `X` gates on arbitrary
input/output legs preserves `B(T)` on every labeled cut. For
translation-invariant Boolean maps the Klein four global input/output
complement orbit preserves `D(f)`, hence `dep(f)`, `A_min`, one-layer minimum
radius and `Omega_min`; no causal separation can arise inside this orbit.

*Proof.* A single-leg bit-flip acts on the boundary tensor by a permutation
matrix on that leg; on every cut it conjugates the reduced Gram matrix by a
permutation matrix and leaves its spectrum unchanged. For a translation-
invariant Boolean rule, complementing all input and/or output bits preserves
the dependency offsets (because it composes the rule with affine bijections),
hence preserves `D(f)`, `dep(f)` and all formulas of Theorem 3.4. QED

### 3.4 Layout-minimized costs and the genuine cyclic invariants

A cyclic relabeling/unit decimation minimizes the standard circular radius;
this changes the sharp slopes and must be kept separate from fixed-layout
statements. Define for a unit `p`

```
rho_circ(p) = min_{m in Z_n^*} rho(phi_m p),
R_circ(p)   = rho_circ(p),
R_tw(p)     = min_{m in Z_n^*, t in Z_n} rho(S^t phi_m p),
Lambda(p)   = ceil((|supp p|-1)/2).
```

**Theorem 3.6 (layout-minimized Rule-150 pair; `round18_ca_general`
R18CAG-04/06, `round18_ca_intrinsic2` R18CI2-03/04).** For all `n>=5`,
`3` not dividing `n`:

```
rho_circ(P_n)=R_tw(P_n)=1,
rho_circ(Q_n)=R_tw(Q_n)=floor((n-1)/3),
Omega_circ(P_n)=3n,
Omega_circ(Q_n)=n(2 floor((n-1)/3)+1).
```

Thus `rho_circ` has extensive slope `1/3 |supp(Q_n)|` (support size
`2 floor((n-1)/3)+1`), whereas the fixed-layout radius has slope `1/2`.
The communication-volume ratio is `(2floor((n-1)/3)+1)/3 = Theta(n)` (only
linear in `n`, not quadratic). The universal relabeling-robust lower bound is
`Lambda(p)<=dep(pi P pi^{-1})` for every permutation `pi` of the `n` cells;
the shared-layout gap is `0` when `n≡1 mod 3` and `1` when `n≡2 mod 3`, with
maximum fixed-layout vs minimized gap `floor((n-1)/2)-1`. For repeated
execution, fixed-layout powers satisfy `rho(p^k)=k rho(p)` when
`2k rho(p)<n`, but under Frobenius `p^{2^a}=sigma_{2^a}(p)` for odd `n` and
every `Aut`-invariant coordinate is constant along Frobenius powers
(`round18_ca_general`/`round18_ca_higherdim`). Layout-wise width uncertainty
satisfies `rho_m(p)+rho_m(q)>=ceil(n/2)` and communication uncertainty
`Omega_m(p)+Omega_m(q)>=n(2ceil(n/2)+2)` (sharp on Rule-150), while universal
independent-minimization subadditivity fails: `R^*(P_64)+R^*(Q_64)=22<32`
(`round18_ca_analytic`/`R18CI2`).

*Proof.* For `Q_n`, its support has size `2k+1` with `k=floor((n-1)/3)`,
so `Lambda(Q_n)=k`; any circular radius `r` of a decimated copy satisfies
`2r+1>=|supp|=2k+1`, while the explicit unit selection `3m≡1 mod n` maps the
two residue classes `{0,n mod 3}` onto a consecutive arc of length `2k+1`,
attaining `rho_circ=k`; the same support calculation gives `span_circ=2k` and
`Omega_circ(Q_n)=n(2k+1)`. `P_n` has support `{−1,0,1}`, hence radius and
span `1`, and no non-monomial unit has radius `0`. The shared-layout gap and
width-uncertainty inequalities follow by minimizing `rho_m(p)+rho_m(q)` over
units `m`; the certified maximum gap and `n=1,2 mod 3` values are exact
substitutions from the residue-class supports. The Frobenius and
non-subadditivity statements follow from the decimation identity and the
exact small-`n` witnesses of the cited lanes. QED

The exact `Aff(Z_n)` cost calculus in `round18_ca_analytic` packages these
coordinates as

```
R^*(p)=min_m ceil((ell(m·supp p)-1)/2),  Omega^*=n(2R^*+1),
D^*_{R0}=ceil(R^*/R0),  sigma^*=2R^* (interval supports),
states^*=2^{sigma^*}.
```

For interval supports `Lambda=R^*`; the general `Lambda<=R_tw<=R_circ<=rho`
chain is exact. `R_tw=0` exactly for monomials (`S^t`); `R_circ=0` only for
the identity; `R_circ=1` iff `p=1+S^m+S^{-m}` (no translate), and `R_tw=1`
iff a translate of that form. The exact s-window inverse theorem for odd
`s>=3`, `gcd(s,n)=1` gives `p_s=1+...+S^{s-1}` with inverse `q_s` an
arithmetic-progression arc of length `L=t` or `n-t` (`t=s^{-1} mod n`),
`R^*(p_s)=(s-1)/2`, `R^*(q_s)=(L-1)/2`; the inverse formula is prior art
(HSMR2019 Theorem 1), while the layout-invariant cost/Myhill–Nerode proof is
the lane's contribution. These are exact, but no claim of novelty over the
classical general cyclic inverse is made.

### 3.5 Generalized odd-ball family `B_h`

**Theorem 3.7 (`round18_ca_process2` R18CP2-02/03).** For `h>=1`, odd
`d=2h+1`, write `n=dk+r` with `r in {h,h+1}`. In `R_n`,

```
B_h = ∑_{a=-h}^h S^a
```

is a unit iff `gcd(d,n)=1`; its inverse is
`B_h^{-1}=D_k(S^d)`, with support sizes `2h+1` vs `2k+1`. Under the
`Aff(Z_n)`-minimized cost vector:

```
rho_circ : h vs k,           support : 2h+1 vs 2k+1,
span_circ: 2h vs 2k,         q_circ  : 2^{2h} vs 2^{2k},
A_circ   : h vs k,           Omega_circ: n d vs n(2k+1).
```

Thus for fixed `d` (or fixed `h`) the radius/support/communication ratios
diverge linearly and streaming memory exponentially in `k`/`h`. Rule 150 is
`h=1`. Exact certificates: 156 family rows (`h=1..5`, `k=1..12`, plus
Rule-150 `k=13..30`), 236 unit-criterion checks, 82,554 exhaustive canonical
cuts at `n in {4,5,7,8}`, 30 shared-layout rows, 217 fixed-layout, 144
Frobenius, 72 inverse-power and 39 composition checks, and the unit census
`n<=12` with 3,457 units/1,548 distinct pairs. Shared-layout no-go and
non-subadditivity witnesses (`rho_circ` `n=7`: `1+1<3`; `span_circ` `n=8`:
`2+2<7`) are certified.

*Proof.* The unit/inverse formula repeats the block argument of Theorem 3.1
with block width `d=2h+1`: `B_h D_k(S^d)` expands to the constant-1 sum over
the contiguous interval `[-(dk+h),dk+h]`; for `n=dk+r` with `r=h` the interval
is `[-n,n]` (residue `0` occurs three times, all others twice), and for
`r=h+1` it is `[-(n-1),n-1]` (residue `0` once, all others twice), hence the
sum reduces to `1` in characteristic 2. The condition `gcd(d,n)=1` is the
separate unit criterion obtained by the same gcd computation as for `P_n`.
QED

### 3.6 Model K dependence bridge and the `N=2^m` family

**Theorem 3.8 (Model K dependence-radius bridge).** For a Model-K presentation
`Phi` with nonempty read-offset sets `O_s`, exact
radii `R_s`, and dependency radius `delta(Phi)=∑_s R_s`, induction on layers
gives `delta(Phi)<=sum_s R_s`, linear for additive maps
`delta=rho(P)`, and the exact communication minimum
`W_R_min(T_Phi)=2N(delta(Phi)+1)` for non-identity `T_Phi`, attained by one
window layer. For additive ring CA with transfer polynomial `P`,

```
delta=rho(P),  W_R_min=0 if P=1,  W_R_min=2N(rho(P)+1) if P!=1,
W_R_min(tau)=2N(rho(P)+tau),  tau R>=rho(P).
```

For full-window contiguous-arc presentations, `X_A=sum_s 2R_s(R_s+1)` and
`V X_A>=2N rho(P)(rho(P)+1)`. This `X_A` formula is refuted outside the
full-window scope by sparse-offset examples (`N=8` Rule-150 inverse mask109,
offsets `{0,±2,±3}`, `m=4`: `X_A=20` vs `24`, `V X_A=160<192`); it is not
claimed for arbitrary presentations. On `N=2^m`, Rule 150 has order `d=N/2`,
explicit inverse `P^{-1}=U+R_j`, `rho(P)=1`, `rho(P^{-1})=d-1`, identical
complete labeled spectra on all `2^{2N}-2` cuts, and

```
D_1 = 1 vs d-1,      W_R_min = 4N vs N^2   (ratio N/4 -> infinity).
```

The bridge has a cut-determined no-go (estimated causal coordinate error
`>=Delta_c/2`), an unlabeled/leg-permutation transport no-go with corrected
regime `4*2^k<=N` and `P_60=I+S^{-1}` (not `P_102`), and a
transducer/streaming state bridge `2^{M_stream(T)}`. Audit corrections are
retained: general reversible-linear circulants do **not** have zero gap; at
`N=8`, Rule-150 masks 131/109 (involutive/non-permutation) have matched
spectra, `D_1=1` vs `3`, `W_R_min=32` vs `64`; at `N=5`, masks 19/13 give
`1` vs `2`, `20` vs `30`. Only permutation shifts `S^s` have the exact
shift-zero-gap statement (`D_1=rho=min(s,N-s)`). This is a presentation-level
scope correction, not a static-spectrum bridge.

*Proof.* The inequality `delta(Phi)<=sum_s R_s` follows by induction on
layers: a read-offset set `O_s` of radius `R_s` expands the dependency
interval by at most `R_s`, and for additive maps `delta=rho(P)`. A single
window layer attains `W_R_min=2N(delta+1)` for non-identity tensors; the
fixed-depth formula substitutes `delta+tau` into the two-layer bound. The
full-window `X_A` identity is the sum over layers of the contiguous-arc
count `2R_s(R_s+1)`; the sparse-offset counterexamples show why its scope is
restricted to full-window presentations. The `N=2^m` formulas follow by
substituting the explicit cyclic inverse of Rule 150. QED

---

## 4. Nonlinear processes, streaming memory and all-width laws

### 4.1 Streaming-transducer Myhill–Nerode theorem

Let a local rule `f` have signed dependency interval `[a,b]` (`a<=0<=b`) and
let a deterministic causal streaming transducer with state set `Q`, output
delay `d>=max(0,b)` realize `f` on bi-infinite streams.

**Theorem 4.1 (`round18_ca_spacetime` R18CA-06, `round18_ca_memory3`
R18CM3-02).** For every rule and every delay `d>=max(0,b)`:

```
q_f(d+1) >= q_f(d),      q_min(f)=q_f(max(0,b)).
```

For extreme-permutive rules (in particular every GF(2)-linear rule and the 10
left-permutive full-dependency radius-one ECA rules), the exact formula
`q_f(d)=2^{d-a}` holds. Causal direction matters: the 8 right-permutive-only
radius-one ECA rules have `q_min=3`, not `4`. In particular for Rule 150 and
its inverse (`n>=5,3∤n`):

```
q_min(P_n)=4,      q_min(Q_n)=2^{2 floor((n-1)/2)}.
```

*Proof.* Delay monotonicity follows because a machine of delay `d+1` can be
simulated with delay `d` by discarding one future symbol; the lower bound
below applies at delay `d`. Let `L=d-a`; for any `w in {0,1}^L`, choose input
equal to `w` on `{-L,...,-1}` and zero at nonnegative times. Suppose two
distinct past windows gave the same state at time 0. Let `p<0` be the
rightmost differing input index. The offset-`a` output at time `p` depends on
that bit with coefficient 1 and all other support offsets lie strictly to its
right, so future inputs are equal and determinism forces equal output, a
contradiction. Thus `|Q|>=2^L`, and the sliding-window transducer attains it.
QED

`q_min` is rule-intrinsic (not ring-table state count), causal, and distinct
from a fixed-layout tensor-network bond dimension. For nonlinear rules the
`2^L` bound can fail: ECA rules `1,127,128,254` (NOR, NAND, AND, OR) have exact
delay-1 Myhill–Nerode state count `3` rather than `2^2=4`, while span-2 rules
45 and 150 need `4`.

### 4.2 All-width suffix-profile theorem and exact families

**Theorem 4.2 (`round18_ca_nonlinear4` R18CNL4-02).** For a binary reduced
rule `f` on `[a,b]` with `W=b-a`, `d0=max(0,b)`, `L=d0-a>=W`, define for a
past window `w` the signature

```
Sig(w) = ( (f(w_s,...,w_{s+W}))_{s<L-W},
           (P_r(suffix_r w))_{r=min(W,L),...,1} ),
```

where `P_r(alpha)(u)=f(alpha.u)` is the cofactor profile over
`u in {0,1}^{W+1-r}`. Two states are Myhill–Nerode equivalent iff their
signatures coincide; hence

```
q_min(f) = |{Sig(w) : w in {0,1}^L}|.
```

For `b>=0` one has `L=W` and `q_min` depends only on the reduced rule and
`W`, with `q_min<=2^W` and equality iff `Sig` is injective. For `b<0`,
`q_min` is not determined by the reduced rule (AND on `{-2,-1}` has `q_min=3`
vs `4=2^W`). The formula agrees with exact Mealy refinement on all `65,812`
rules of width `W<=3` (4 at `W=0` plus `65,808` at `W=1..3`) and all 16
past-window rules on `[-2,-1]`, with zero mismatches.

*Proof.* In the canonical sliding-window Mealy machine for delay `d`, a state
is the length-`L` past window `w`. Two such states are Myhill–Nerode
equivalent iff they produce identical outputs for every future continuation.
For a translation-invariant rule, the first output after time 0 is determined
by the window ending at time 0; outputs at offsets `s<L-W` evaluate recent
past bits, while later outputs leave only a suffix of `w` interacting with
future inputs, captured by the cofactor profiles `P_r`. Equality of all these
values for every continuation is equivalent to equality of `Sig(w)`, giving
`q_min=number of distinct signatures`; when `b>=0`, `L=W` and the signature
is determined by the single window rule of width `W`, with injectivity giving
the `2^W` bound. QED

**Theorem 4.3 (symmetric rules and Fibonacci attainment; `round18_ca_nonlinear4`
R18CNL4-03/04).** For weight-symmetric rules `W>=1`, `q_min` is the number of
directed paths from level `1` to level `W` in the tail-class graph of truncated
tails `tau_r(k)=(F(k),...,F(k+W+1-r))` (`0` mismatches on all 492
non-constant symmetric rules `W<=6`). Moreover

```
q_min = 2^W  iff  the weight sequence has no three consecutive equal values.
```

Hence exactly `2F_{W+3}` of the `2^{W+2}-2` non-constant symmetric rules attain
the window bound (`6,10,16,26,42,68` for `W=1..6`), of which `2F_{W+3}-2` are
non-permutive.

*Proof.* For a weight-symmetric rule, the residual output depends only on the
Hamming weight `k` of the sliding window; truncated tails at level `r` are
classified by the weight sequence `tau_r(k)` seen from the tail. The number of
distinct residual classes is therefore the number of directed paths through
the lattice of weights `k -> k or k+1` from level `1` to `W` in the
tail-class graph, counting distinct truncated-tail sequences. A violation of
`2^W` injectivity occurs exactly when two paths merge at a repeated adjacent
pair of equal weight values, which occurs iff three consecutive weight values
coincide; conversely avoiding three equal consecutive values makes every
lattice path carry a distinct weight-transition sequence, giving `q_min=2^W`.
The number of binary sequences of length `W+3` with no three equal
consecutive values is `2F_{W+3}`; excluding the two constant sequences gives
the stated non-constant count, and the non-permutive count removes the
`2F_{W+3}-2` boundary sequences. QED

**Theorem 4.4 (threshold rules; `round18_ca_nonlinear4` R18CNL4-05).** For
`W>=0` and threshold `theta in {0,...,W+1}`,

```
q_min(W,theta) = C(W,theta-2)+C(W,theta-1)+C(W,theta),
```

with convention `C(n,k)=0` off range. In particular, for `W>=1`,
`q_min(W,0)=1`, `q_min(W,1)=q_min(W,W+1)=W+1`, and
`q_min(W,2)=W(W+1)/2+1`; the value is bounded by a cubic polynomial in `W`
and `max_theta q_min(W,theta)=Theta(W^3)`, strictly below `2^W` for `W>=3`
(the boundary thetas `1` and `W+1` take value `W+1`). The proof uses
absorbing-class decomposition and hockey-stick ballot counts with exact
counts `N_exact=C(W,theta-1)`, `N_L=...+C(W,theta-2)`,
`N_H=...+C(W,theta)`. Verified against the class graph for `W<=10` all
`theta` and Mealy refinement for `W<=6`.

*Proof.* For a threshold rule, every window of weight `<theta` is absorbing
low and every window of weight `>=theta` is absorbing high; the only residual
information needed in the non-absorbing band is how far the current suffix is
from falling into the low state and how close it is to reaching the high
state. Splitting paths by their last exit from the low band (`L`), last entry
to the high band (`H`), and exact threshold crossing (`exact`) and applying
the hockey-stick binomial identity gives the three binomial terms; empty
ranges are handled by the convention `C(n,k)=0` off range. The bounds follow
from the closed form. QED

**Theorem 4.5 (class-A single-point monomials; `round18_ca_nonlinear4`
R18CNL4-06/07).** Let `f=z_W xor [z_0,...,z_{W-1}=pattern]`; then
`q_min(f)=W+1` for all `W` and patterns (including AND-shift/OR-shift), even
when the Boolean ANF degree is `W` and the dependency interval is full.
Class A is closed under composition and coefficients satisfy bounded exact
composition/power certificates (`AND-shift q=W+1,3W+1,7W+1,2(7W+1)` for
`W<=4`, strict submultiplicativity `3,4 -> 8 < 12`, `W=1` tie). A partial-subcube
`psi` fails the `W+1` law (`W=4` values `16,9,6,5`), and threshold rules never
attain `2^W` for `W>=3`. Obstruction register O1–O8 and open questions are
recorded; caps certify finite statements only.

*Proof.* Rule `f=z_W xor [z_0..z_{W-1}=pattern]` differs from the shift
`z_W` only when the `W`-bit prefix equals the single pattern; a causal
transducer tracks the longest suffix of the past state that is a prefix of
`pattern`, giving `W+1` residual states (including mismatch state 0 and full
match state W), and all must be distinguished by future continuation. Closure
and the composition formulas follow by composing the shift toggle with the
reset pattern; the partial-subcube values are exact finite Mealy residuals
inside the declared cap. QED

**Theorem 4.6 (left-permutive composition and one-sided asymmetry;
`round18_ca_nonlinear3` R18CNL3-02/03/05).** For local rules permutive in
their minimal dependency offset, the exact composition endpoints are
`D(f o g)=[a_f+a_g,b_f+b_g]`, `f o g` is left-permutive, and

```
q_min(f o g) = 2^{max(0,b_f+b_g)-a_f-a_g};
```

submultiplicativity is equality iff
`max(0,b_f+b_g)=max(0,b_f)+max(0,b_g)` (strict defect only for mixed signs
with `b_f+b_g<0`), giving `q_min(f^m)=q_min(f)^m` for all `m`. The two-offset
theorem gives `|D|=2, max D>=0 => q_min=2^{b-a}`, with boundary exception
`AND(x_{i-2},x_{i-1})` at `3<4`. For the one-sided-permutive family
`y_i=x_{i+u} xor phi(x_{i-u},x_i)` (`u>=1`),

```
q_min = (f_0+f_1)^u   (3^u for the eight one-sided-column phi, 4^u for XOR/XNOR),
```

while the reflected orientation `y_i=x_{i-u} xor phi(x_i,x_{i+u})` has
`4^u`; the exact causal-orientation asymmetry is `(4/3)^u` at identical
dependency offsets. Exhaustive classification of all `65,536` bit truth tables
on the four-cell window `(-1,0,1,2)` gives `q_min` distribution
`{1:8, 2:32, 3:176, 4:1384, 5:4176, 6:11456, 7:27584, 8:20720}`; all 20,760
attaining `2^W` without permutivity satisfy delay monotonicity and the
left-permutive laws are verified on 484 ECA pairs/762 triangular powers and
100 ring unit certificates.

*Proof.* Permutivity in the minimal dependency offset makes the state
transition injective on the oldest bit; hence the dependency interval adds
under composition and the residual state count is exactly the number of
possible windows `2^{max(0,b_f+b_g)-a_f-a_g}` when the upper endpoint is
allowed to be negative or nonnegative as stated (the mixed-sign strict case
has a smaller reachable window). For the one-sided family, the `u` future
offsets contribute `f_0+f_1` independent choices per step while the reflected
orientation always leaves the two extreme outputs free, giving `(f_0+f_1)^u`
versus `4^u`; the exhaustive four-cell distribution is the exact finite
residual count over all truth tables and is not promoted to an all-width law.
QED

Exact all-256 ECA delay-1 distribution is `{1:6, 2:22, 3:88, 4:140}`;
full-dependency decisions split `3` (88) versus `4` (130). At `n=3,4`, the
complete labeled spectra of all radius-one ECA rules have 72 and 68 classes;
there are four non-local-unitary nonlinear merges at `n=4`, while all these
radius-one rules have depth 1 and radius 1 (so that bounded pair does not
separate costs). Partitioned 2-block layers are all affine (every permutation
of `{0,1}^2` is in `AGL(2,2)`), with closure sizes `48,360,3072,24480` at
`n=4,6,8,10`; `P_8,Q_8,P_10,Q_10` lie outside the singleton-offset closure.

---

## 5. Two- and higher-dimensional cellular boxes

### 5.1 Minkowski cone, layered minimum and axis factorization

**Theorem 5.1 (d-dimensional dependency-cone bridge; `round18_ca_2d`
R18CA2D-02, `round18_ca_higherdim` R18CAHD-02/06).** On the `d`-dimensional
torus `Z_{n_1} x ... x Z_{n_d}` with `N=prod n_i`, let a deterministic
layered Boolean presentation have box radii `u_s=(u_{s,1},...,u_{s,d})`.
After layers `u_1,...,u_s` the output depends only on the Minkowski box
`B(sum_t u_t)` of size

```
V_cone = ∏_i (2 Sigma_i+1),   Sigma_i=∑_s u_{s,i}.
```

For every presentation of a translation-invariant map with box radii `rho_i`
and layout `M`, `Sigma_i(C)>=rho_i(p_M)`, and

```
Omega(C) = N sum_s ∏_i (2 u_{s,i}+1)
         >= N (2 sum_i rho_i(p_M) + k(p_M)),
k(p_M) = #{i : rho_i(p_M)>=1}.
```

For a product mask `p=∏_i q_i(S_i)`, the `k` coordinate-axis layers
composing to `p` attain equality, so the exact fixed-layout layered minimum is

```
Omega_min(product mask) = N(2 sum_i rho_i + k).
```

The single `d`-box layer has cost `N ∏_i(2rho_i+1)`, strictly more than
`d` axis layers `N(2sum_i rho_i+d)` when all `rho_i>=1`:

```
∏_i(2rho_i+1) > 2 sum_i rho_i + d   (d>=2, rho_i>=1),
```

proved by `∏_i(1+2rho_i)>=1+2sum_i rho_i+4C(d,2)` and
`(2d-1)(d-1)>0`; e.g. `(7,7,7): 9261>3087`. The `d=2` case reduces to
`Omega_min=N(2rho_r+2rho_c+2)` and refutes the earlier draft claim that the
single box volume `N(2rho_r+1)(2rho_c+1)` is optimal.

*Proof.* Induct on layers: a layer of box `u` maps a dependency set inside
`B(Sigma)` into `B(Sigma+u)` (the Minkowski sum of boxes), since the circular
distance obeys the triangle inequality coordinatewise. If some coordinate
`Sigma_i<rho_i`, an input at a maximal support coordinate cannot influence
output `0`, contradiction. The layer-volume inequality
`∏_i(2u_i+1)>=2sum_i u_i+c(u)>=1+2sum_i u_i` sums to the lower bound.
Axis layers `q_i(S_i)` have box radius `1` in coordinate `i` and cost
`N(2rho_i+1)` each (or `k` nonzero axes), and their product is `p`; the
product expansion yields the strict box inequality. QED

Exact certificates: `4,657` weight/box checks, `192` box subadditivity
checks and `192` GF(2) box-product checks (`90` equalities, `102` strict
cancellations), `5` nonlinear truth-table layer compositions, `16` cost rows, DP
layered minima on `25/64/81` radius vectors in `d=2,3,4`, and `12` axis
comparison rows; 2D transfer/cone certificates in `round18_ca_2d`.

### 5.2 Transfer algebra, layouts and intrinsic volume

**Theorem 5.2 (`round18_ca_2d` R18CA2D-03, `round18_ca_higherdim`
R18CAHD-03/05).** For a torus box ring,

```
R_{n_1..n_d} = ⊗_i R_{n_i},
```

with product unit criterion: `∏_i q_i(S_i)` is a unit iff every `q_i` is a
unit, with inverse `∏_i q_i^{-1}`, support product, and
`rho_i(p)=rho(q_i)` (the 1D circular radius of `q_i` in `R_{n_i}`). Every group homomorphism `phi:G->Z_m` gives a
coarsening GF(2)-algebra homomorphism preserving units/inverses; every
dilation lift `iota: Z_{m_0}->G`, `e -> (a_1 e,...,a_d e)` (well-defined iff
`n_i | m_0 a_i`) is a GF(2)-algebra homomorphism preserving units, inverses and
weight. If all `n_i` are powers of two, `R` is local and `p` is a unit iff
`weight(p)` is odd; if the `n_i` are pairwise coprime, `R~=R_N` (CRT) so no
genuinely `d`-dimensional phenomenon occurs. `Aut(G)` acts by weight/unit/
inverse-preserving GF(2)-algebra automorphisms.

For every mask `p` and every `M in Aut(G)`,

```
∏_i(2 rho_i(Mp)+1) >= |supp p|,   hence  Vol_aut(p)>=|supp p|;
```

equality is attained by full-box product masks (`Vol_aut(P)=3^d` for the
Rule-150 product; the inverse has `Vol_aut=∏_i(2k_i+1)=weight`). The
fixed-layout inverse cone volume is
`∏_i(2floor((n_i-1)/2)+1)>=weight`; the gap is the layout dependence.
Exact census: `168/192/48` automorphisms on `(2,2,2)/(2,2,4)/(2,3,3)`,
`399` masks with `Vol_aut>=weight`, 3 tight rows and 228 layout
non-decomposable rows.

*Proof.* The tensor-product ring decomposition follows from
`GF(2)[S_1..S_d]/(S_i^{n_i}+1) ~= tensor_i GF(2)[S_i]/(S_i^{n_i}+1)`;
product units and supports multiply coordinatewise, coarsening/dilation maps
are induced by group homomorphisms, and the local-ring criterion is the
standard residue-field test for 2-power cyclic groups. Every `Aut(G)` map
induces a ring automorphism because it is a group automorphism. Support
containment in the coordinate bounding box gives
`|supp p|<=prod_i(2rho_i+1)`; taking minima over `Aut(G)` yields
`Vol_aut>=|supp|`, with equality for full product boxes. QED

### 5.3 Matched spectra in arbitrary dimension

**Theorem 5.3 (`round18_ca_higherdim` R18CAHD-04).** For every invertible
symmetric `N x N` matrix `P` over `GF(2)`, on any `d`-dimensional torus of
size `N`:

```
C_P^perp = C_{(P^T)^{-1}} = C_{P^{-1}},
lambda_{C^perp}(A) = lambda_C(A)  on every labeled cut A,
B(T_P) = B(T_{P^{-1}}),
```

and by Proposition 3.3 localized to `N` legs (each cell's input/output) the
two graph tensors are product-local-unitary equivalent under Hadamard on all
`2N` legs. For the `d`-dimensional Rule-150 product pair `p=∏_i P_{n_i}`,
`p^{-1}=∏_i Q_{n_i}`, so spectra match at every power
`(∏_i q_i)^k=∏_i q_i^k` as well. Certificates: exhaustive `65,534` cuts
at `N=8` (torus `(2,2,2)`), `820` sampled cuts at `N=20` (`13<->19` on
`(2,2,5)`), `160` cuts at `N=80` (`(4,4,5)`), `148` exact Gram rows. All 128
units on `Z_2^3` are involutions, so the first non-involutive symmetric
3-torus pair is `(2,2,5)`. The proof is dimension-independent, using only the
code-duality rank identity and flat Gram spectral formula of Theorem 3.2.

*Proof.* Apply Theorem 3.2 with `E` the `2N` input/output legs of the torus
and `C=C_P={(x,Px)}`; `C_P^perp=C_{(P^T)^{-1}}=C_{P^{-1}}` by the same
orthogonality calculation, so the `lambda` functions and flat spectra agree
on every labeled cut. Proposition 3.3 applied to the `2N` binary legs gives
the product-Hadamard local-unitary equivalence, and tensor powers preserve the
graph-code form with `P^{⊗k}`; the finite certificates are exact evaluations
of these identities. QED

### 5.4 Extensive scaling, repeated execution and honest limits

**Theorem 5.4 (higher-dimensional scaling and power limits).** For `d>=2`,
`n_i>=4`, `3∤n_i`, the matched product pair has
`weight(P)=3^d`, `V_cone(P)=3^d`, `V_cone(Q)=∏_i(2floor((n_i-1)/2)+1)`
(ratio `Theta(N)` on cube tori), while communication volume has

```
Omega_min(P)=3dN,  Omega_min(Q)=N(2 sum_i rho_i + d),
ratio = (2 sum_i rho_i + d)/(3d) = Theta(N^{1/d}),  rho_i=floor((n_i-1)/2).
```

Thus the cone coordinate gives a `Theta(N)` separation but communication
volume is only `Theta(N^{1/d})` (linear in the torus side); uncapped depth
`d`, spacetime volume `N` and depth-1 peak interlayer memory `0` tie. A
dimension dichotomy distinguishes 1D-reducible rules (including diagonal
dilations) from product rules (proved irreducible by a generating-set
argument), with `V_cone` separation `Theta(sqrt N)` vs `Theta(N)` in 2D.
Frobenius powers are `Aut`-images for odd sides, giving an all-`d` no-go for
intrinsic linear repeated-execution amplification. Caps and open register
`K1-K10/Q1-Q7` (intrinsic all-`S_N` minima, non-product `Omega_min`,
nonlinear matched pairs, partitioned/reversible d-dim CA, radius law beyond
linear regime, classification of tori with symmetric non-involutive units,
capped Q-side attainment) are preserved.

*Proof.* The values `weight(P)=3^d`, `V_cone(P)=3^d` and the inverse
support/volume formula are direct products of the 1D Rule-150 support
formulas; the ratio is `(2sum_i floor((n_i-1)/2)+d)/(3d)`, which is
`Theta(N^{1/d})` on cube tori by Theorem 5.1 and the axis-split lower bound.
The dimension dichotomy follows from the generating-set criterion in the
2D/d-dimensional transfer ring; Frobenius powers equal decimations in
characteristic 2 and are `Aut`-images for odd sides, so `Aut`-invariant
coordinates are constant. QED

---

## 6. Composition, layout conflicts and repetition

### 6.1 Radius-one word metric and composition defects

**Proposition 6.1 (radius-one word metric and duality gap; repaired in
`round20_ca_repair` R20CAR-02/03/04).** For `n>=4` and
`P_n=1+S+S^{-1}` in `R_n=GF(2)[S]/(S^n+1)`, `P_n` is a unit iff `3∤n`. For
`3∤n`, let `G_n=<S,P_n>` and `d_n=ord(P_n)`. Then
`<S> cap <P_n>={1}`, so `G_n~=Z_n x Z_{d_n}` has unique canonical form
`S^s P_n^j` (`0<=s<n`, `0<=j<d_n`), and the exact radius-one word metric is

```
D_1(S^s P_n^j) = j + |s|_n,        |s|_n = min(s,n-s).
```

The maximum word length is `d_n-1+floor(n/2)`. Duality
`tau(S^s P_n^j)=S^s P_n^{-j}` preserves reachability (no mixed finite/infinite
matched pair) and

```
D_1(tau p)-D_1(p) = ((-j) mod d_n)-j
                 = 0                    if j=0,
                 = d_n-2j               if 0<j<d_n.
```

Matched gaps are therefore `0` at `j=0` and `|d_n-2j|` for `j>0`; the
maximum absolute gap is `0` for `d_n<=2` and `d_n-2` for `d_n>=3` (attained
at `(P_n,Q_n)` when `d_n>=3`). Degenerate cases are handled explicitly:
`n=4` has `d_4=2`, `P_4=Q_4` self-inverse and gap `0` (maximum word length
`3`); for `3|n`, `P_n` is not a unit, `G_n=<S>` has size `n`, `d_n:=1` is
only an exponent-range convention, `D_1(S^s)=|s|_n`, every gap is `0`, and
non-monomial units are unreachable (`D_1=infinity`).

For canonical `p=S^sP_n^j`, `q=S^tP_n^k` (`round18_ca_composition4`
R18CC4-03/04):

```
D_1(pq)=D_1(p)+D_1(q)-d_n floor((j+k)/d_n)
                   -(|s|_n+|t|_n-|s+t|_n),
```

with maximum additive defect `d_n+n` (even `n`) or `d_n+n-1` (odd `n`) for
`d_n>=2` (`n`/`n-1` when `3|n`), and repeated execution
`D_1(p^k)=(k j mod d_n)+|k s|_n` is periodic and bounded by
`d_n-1+floor(n/2)` (no amplification); matched word gaps are `0` if
`kj=0 mod d_n` else `d_n-2(kj mod d_n)`, with maximum `max(0,d_n-2)` (at
`P_n` when `d_n>=3`). Good decimation sets satisfy `+-<2> subseteq D_n` for
odd `n` and `{1,n-1} subseteq D_n` for even `n`; equality is certified
`n<=44` but open all-`n`, and reachability is not `Aff(Z_n)`-invariant.

**Scope of `D_1`.** `D_1` is the exact minimum depth only in the declared
class of radius-one GF(2)-linear reversible layers (unit masks
`{S,S^{-1},P_n}`, or `{S,S^{-1}}` when `3|n`). It is not the minimum depth
over arbitrary deterministic radius-one layers: ECA rule 105 (affine but not
GF(2)-linear, `f(0,0,0)=1`) has depth `1` on the 5-ring outside `G_5`, where
`D_1` is undefined. Committed finite meet-in-the-middle pins
(`R18CAN-09`/`R19CA-10`) give exact all-deterministic radius-one depth for
`Q_n` equal to `D_1` at `n=5,7,8,10` (`2,6,3,5`), strictly above `rho(Q_n)`
at `n=7,10`, and open in `[10,30]` at `n=11` (`D_1(Q_11)=30`, `rho=5`). No
all-`n` nonlinear no-shortening theorem is proved; unrestricted-radius layers
trivially give depth `1` for any non-identity rule.

*Proof.* First `P_n` is a unit iff `3∤n`: in `GF(2)[S]`,
`(S^2+S)P_n=S^3+1`, so `gcd(P_n,S^n+1) != 1` iff `S^2+S+1` divides `S^n+1`
iff `3|n`.

Both `S` and `P_n` are polynomials in `S` and hence commute, but
commutativity alone does not give a direct product; the required input is
`<S> cap <P_n>={1}`. Since `rev(P_n)=P_n` and `rev` is a ring automorphism,
`rev(P_n^j)=P_n^j`. If `P_n^j=S^s`, applying `rev` gives `S^s=S^{-s}`, so
`S^{2s}=1`; as `S` has exact order `n`, either `s=0` or `n` is even and
`s=n/2`. For `s=0`, `P_n^j=1` and `0<=j<d_n` force `j=0`. For even `n` and
`s=n/2`, write `n=2^A m` with `m` odd and `3∤m`; then
`v_{S+1}(S^n+1)=2^A` and `v_{S+1}(S^{n/2}+1)=2^{A-1}`. With
`u=S^{-1}(S+1)^2` (`v_{S+1}(u)=2`), `P_n=1+u`. Writing `j=2^t q` (`q` odd)
gives `v_{S+1}(P_n^j+1)=2^{t+1}` while below `2^A` (and `>=2^A` otherwise).
Equality `P_n^j=S^{n/2}` in `R_n` means `(S+1)^{2^A}` divides
`(P_n^j+1)+(S^{n/2}+1)`, so cancellation can occur only when
`2^{t+1}=2^{A-1}`, i.e. `t=A-2` (`A>=2`). Then the leading coefficient of
`P_n^j+1` is `S^{-2^{A-2}}(S+1)^{2^{A-1}}`, while that of
`S^{n/2}+1` is `(1+S+...+S^{m-1})^{2^{A-1}}`, equal to `1` at `S=1`; their
sum has leading coefficient `(S^{-2^{A-2}}+1)(S+1)^{2^{A-1}}` and
`(S+1)`-valuation `2^{A-2}+2^{A-1}=3*2^{A-2}<2^A`, contradiction. Thus
`<S> cap <P_n>={1}`, and the map `(s,j) |-> S^sP_n^j` on `n d_n` pairs is
injective; since both generators are commuting units it is a group
isomorphism `G_n~=Z_n x Z_{d_n}` with unique canonical forms.

A word with `a` copies of `P_n` and `b` copies of `S^{+-1}` evaluates to
`S^sigma P_n^a`; canonical uniqueness forces `a==j (mod d_n)` and
`sigma==s (mod n)`. Since `0<=j<d_n` and `a>=0`, `a>=j`; a signed walk of
`b` unit steps on the `n`-cycle ending at `s` needs `b>=|s|_n`, so
`a+b>=j+|s|_n`, attained by `P_n^j` followed by `|s|_n` shifts. For `3|n`,
`P_n` is not a unit, so no word with `a>=1` copies can equal a shift; only
shifts occur and the same argument gives `D_1(S^s)=|s|_n`. The duality gap
is the difference of the normal forms under `j -> (-j) mod d_n`, proving the
piecewise formula and maxima. The composition defect records the carries in
adding the shift and exponent coordinates and reducing into
`0<=s<n`, `0<=j<d_n`. Exact BFS certificates verify `D_1` for `n<=16`,
canonical-form uniqueness and the trivial intersection `n<=28`, and the
duality formula pointwise for `n<=28` (`round20_ca_repair` checks C02-C03).
QED

### 6.2 Unbounded subadditivity defects and disjoint layouts

**Theorem 6.2 (composition defects; `round18_ca_composition4`
R18CC4-04/05/06/07; linear-family proof repaired in `round20_ca_repair`
R20CAR-05/06/07/08).** For every `n=4k>=8` with `3∤n` (equivalently
`k>=2`, `3∤k`), let `p=P_n` and `q=phi_{2k-1}(P_n)`. Both are units with
`R_circ(p)=R_tw(p)=R_circ(q)=R_tw(q)=1`; their product has exact support
`{0,+-1,2k+-1,2k+-2}` (weight `7`, `Lambda=3`), and

```
R_circ(pq)=R_tw(pq)= k+1 = n/4+1   if k is even (8|n),
                    = k+2 = n/4+2   if k is odd  (n=4 mod 8),
```

with `ell*(pq)=2R+1` when `8|n` and `ell*(pq)=2R` when `n=4 mod 8`. The
exact additive defect is

```
R(pq)-R(p)-R(q) = k-1 = n/4-1   if k is even (8|n),
                = k   = n/4     if k is odd  (n=4 mod 8),
```

for both `R_circ` and `R_tw`, growing linearly in `n`. Thus `R_circ` and
`R_tw` are not subadditive by an unbounded amount, and a fixed weight-7 mask
has intrinsic radius `Theta(n)` (no weight-only upper bound). Support
expansion alone yields only the universal bound `Lambda=3` and is
insufficient; the unit admissibility and largest-gap arguments below are
required. For odd `n>=7`, `3∤n`, `p=S^{(n-1)/2}P_n` has twist-optimal
decimations exactly `{1,n-1}` while every circular-radius argmin lies outside
`{1,n-1}`, so twist and orbit-optimal layouts are disjoint and
`Omega_tw=3n` vs `Omega_circ=n(2R_circ+1)`. Exact layout-wise defects:
`rho_m` max `n` (even) / `n-1` (odd); `Omega_m` max `2n(n+1)` / `2n^2`;
`R_circ<=floor(n/2)-2`, sharp for `4|n` via `S*S^{n/2-1}=S^{n/2}`.
Exact `R_circ` maxima for unit pairs `n<=14` are `0,0,0,1,2,1,2,2,4,3,4`
(`n=2..12`). In 2D product units, all factors/products non-monomial
(`round18_ca_composition4` R18CC4-09/10):

```
Vol_aut(P_m x P_n)=9,  Vol_aut(Q_m x Q_n)=(2k_m+1)(2k_n+1)=|supp|,
Omega_min(a)+Omega_min(b)-Omega_min(ab)=2N(delta_u+delta_v+1)>=2N,
Omega_min(p^k)=N(4k+2) in the linear regime with every split defect 2N.
```

The exact non-monomial `R_tw` maximum and general `D_n` remain open. The
corrections ledger for the repaired statements above is recorded as C1-C5 in
`round20_ca_repair`; the historical root entries `R18CC4-05` and `R18CMR-05`
(and the other `R18CC4-*`/`R18CMR-*` claims) remain unchanged in `claims.tsv`.

*Proof.* The composition law for `D_1` follows from the canonical forms
`S^sP^j` and the direct-product proof of Proposition 6.1; `S` and `P_n`
commute, `G_n=Z_n x Z_{d_n}`, and canonical forms multiply by adding shifts
modulo `n` and exponents modulo `d_n`, the defect being the floor and
cyclic-shift carry. For the linear subadditivity witness set `n=4k`. The
integer `2k-1` is odd and `2k-1 == -1 (mod l)` for every prime `l|k`, so
`gcd(2k-1,4k)=1`; hence `p` and `q=phi_{2k-1}(P_n)` are units. Expanding
`(1+S+S^{-1})(1+S^{2k-1}+S^{-(2k-1)})` cancels the two `S^{2k}` terms and
leaves exactly `{0,+-1,2k+-1,2k+-2}` (seven distinct residues for `k>=2`),
so `|supp(pq)|=7` and `Lambda=3`. Each factor is a decimation of the radius-1
ball `{-1,0,1}`, hence has `R_circ=R_tw=1`.

For a unit `u mod 4k`, put `E_u=u*supp(pq)`; the symmetries `u -> -u`,
`u -> u+2k` and `u -> 2k-u` (the last exchanges `2k+-u` with `+-u` and
`2k+-2u` with `2k-+2u`) give `E_u=E_x` with
`x=min(u mod 2k, 2k-(u mod 2k))`. The endpoint `x=k` would force
`u in {k,3k}`, not coprime to `4k` for `k>=2`; thus `1<=x<=k-1` and every
admissible `x` (odd and coprime to `4k`) occurs. For such `x`,

```
rho(E_x)=max(x,2k-x,|2k-2x|)=2k-x,
```

since `2k-x>x` and `2k-x>2k-2x` for `x>=1`. On admissible units this is
decreasing in `x`, so `R_circ` is attained at the largest admissible unit
`<=k`: `k-1` if `k` is even (`k-1` odd and coprime to `4k`) and `k-2` if
`k` is odd (`k-1` even; `k-2` odd and coprime to `4k`; also `k>=5` because
`3∤k` and `k>=2`). This gives `R_circ=k+1` for even `k` and `k+2` for odd
`k`.

For `R_tw`, let `g(x)` be the largest cyclic gap between consecutive points
of `E_x`; the shortest covering interval has `ell=4k-g+1` cells and
`R_tw=min_x floor(ell/2)=min_x floor((4k-g+1)/2)`. The floor rounding is the
correct gap-to-radius convention (`floor(ell/2)=ceil((ell-1)/2)` is the least
integer radius of `ell` consecutive cells; `ceil(ell/2)` would overcount odd
`ell`). Sorting `E_x` changes order at `x=2k/3`, which is never an integer
because `3∤k`: for `1<=x<2k/3` the order is
`0<x<2k-2x<2k-x<2k+x<2k+2x<4k-x` with gaps
`x,2k-3x,x,2x,x,2k-3x,x`, so `g(x)=max(2x,2k-3x)`; for
`2k/3<x<=k-1` the order is
`0<2k-2x<x<2k-x<2k+x<4k-x<2k+2x` with gaps
`2k-2x,3x-2k,2k-2x,2x,2k-2x,3x-2k,2k-2x`, so
`g(x)=max(2x,2k-2x)=2x`.

If `k` is even, `x=k-1` (`k>=4`; for `k=2` the only admissible `x=1` gives
`g=2=2k-2`) lies in the second branch and gives `g=2k-2`; the first branch
has `g<=max(4k/3,2k-3)<=2k-2` (with strictness below `2k-2`; `k=4,x=1`
gives `5`), so `g*=2k-2`, `ell*=2k+3=2(k+1)+1` and `R_tw=floor(ell*/2)=k+1`.
If `k` is odd, every admissible `x` is at most `k-2`; the second branch has
`g=2x<=2k-4`, while the first branch has `g<=2k-3` and `x=1` attains
`g=2k-3=max(2,2k-3)` for `k>=5`. Hence `g*=2k-3`, `ell*=2k+4=2(k+2)` and
`R_tw=k+2`. Endpoint check `k=5`: the largest unit `k-2=3` still lies in
the first branch (`3<10/3`) with `g=6`, `ell=15`, `floor(15/2)=7`, while
`x=1` has `g=7`, `ell=14`, also `floor=7` (the two `ell` parities tie under
floor rounding); for odd `k>=7`, `x=k-2` lies in the second branch with
`ell=2R+1` and also floors to `k+2`. Thus `R_circ=R_tw` as stated and the
`ell*` formulas follow. Since `R(p)=R(q)=1`, both additive defects equal
`R-2=k-1=n/4-1` (`8|n`) or `k=n/4` (`n=4 mod 8`). The disjoint-layout
statement follows by comparing the two residue-class forms of the
twist-optimal and cyclic-radius minimizers; the 2D product law follows from
Theorem 5.1 applied to `p_m⊗p_n` and its axis factorization. QED

**Theorem 6.3 (repeated execution and Frobenius).** For powers of
translation-invariant rules, fixed-layout radii obey
`rho(p^k)=k rho(p)` for `2k rho(p)<n`; `(∏_i q_i)^k=∏_i q_i^k`; in
characteristic 2, `p^{2^a}=sigma_{2^a}(p)` on odd `n` and Frobenius powers
are `Aut`-images, so every `Aut`-invariant coordinate is constant along
Frobenius powers (all-`d` intrinsic amplification no-go). For Rule-150
`P_n^{2^a}=1+S^{2^a}+S^{-2^a}`; writing `n=2^e m`, layout radius stabilizes
at `2^e` for `m>1,a>=e` and collapses to identity for `n=2^e`; for odd `n`,
`R_circ(P^{2^a})=1` and `R_circ(Q^{2^a})=floor((n-1)/3)` for all `a`, so no
intrinsic repeated-execution amplification is obtained.

*Proof.* In characteristic 2, `(sum a_i S^i)^{2^a}=sum a_i S^{2^a i}`, so
`p^{2^a}=sigma_{2^a}(p)` is a decimation; for odd `n`, `gcd(2^a,n)=1`, and
decimation is an `Aut`-orbit operation, so every `Aut`-invariant coordinate is
constant. Fixed-layout radius multiplies under multiplication of supports
until wrap-around; multiplying the support by `k` gives the linear regime
`2k rho(p)<n`. The formulas are exact substitutions of these identities. QED

---

## 7. What determines the minimum spacetime cost?

The preceding theorems isolate a precise determination/obstruction structure.
Let a **boundary transducer** mean the pair `(T, F)` of the boundary tensor
`T` on `2n` labeled input/output legs and the transfer rule/matrix `P`
(or nonlinear rule `f`) inducing it. The boundary tensor alone carries the
complete labeled spectrum `B(T)` and its local-unitary/`GL` orbit; the
transfer rule carries the named dependency set and presentation class.

### 7.1 Proved determination laws for declared classes

1. **One-layer fixed-layout costs are determined by the dependency radius.**
   For every deterministic translation-invariant Boolean map `f` on `Z_n` and
   every deterministic layered presentation,
   `A_min=dep(f)` and `Omega_min=n(2dep(f)+1)` for non-identity `f`, with
   empty presentation `0` for the identity (Theorems 3.4 and 5.1). The entire
   depth-radius frontier for a fixed radius cap is determined by the same
   cone inequality (`tau>=ceil(dep(f)/R0)` and `D_R0=ceil(dep(f)/R0)` in the
   one-layer-attainable regime).
2. **Layout-minimized costs are determined by the allowed orbit of the rule.**
   For a declared layout group `G`, `A_min^G(f)=min_{g in G} dep(g·f)`, and
   its communication partner is `n(2 A_min^G+1)`; the twisted and untwisted
   variants `R_tw,R_circ` differ by the allowed output shifts (Theorem 3.6).
   Certificates show `R_circ(Q_n)=R_tw(Q_n)=floor((n-1)/3)` for Rule-150 and
   `R_circ`/`R_tw` can differ on other units, so the layout/presentation
   equivalence relation is part of the answer.
3. **In `d` dimensions**, the dependency-cone volume is determined by the
   coordinate radii and Minkowski sums (`V_cone=∏_i(2Sigma_i+1)`); for
   product masks the exact fixed-layout layered communication minimum is
   determined by the `rho_i` and number `k` of non-monomial coordinates
   (Theorem 5.1). For non-product masks the minimum is a min-cost box
   factorization; that general factorization problem is open.
4. **Causal streaming memory is determined by Myhill–Nerode residual
   equivalence**, not by radius/width/dep alone. For a local rule with
   dependency interval `[a,b]`, `q_min(f)=q_f(max(0,b))` is the number of
   residual equivalence classes (Theorem 4.1); the all-width signature formula
   (Theorem 4.2), symmetric/Fibonacci path law (Theorem 4.3), threshold
   binomial law (Theorem 4.4) and class-A `W+1` law (Theorem 4.5) give exact
   closed forms for declared rule families. Dependency radius and width do
   not determine `q_min`: rules `1,127,128,254` have `q_min=3` while rule 45
   has `q_min=4` at the same declared dependency/window parameters; class-A
   rules have `q_min=W+1` while symmetric generic rules reach `2^W`.
5. **Composition/local costs of a declared presentation class** are
   determined by the corresponding min-plus/word metric and its exact defect
   laws (Theorem 6.2); the radius-one unit word metric (exact minimum depth
   only in the declared GF(2)-linear reversible radius-one layer class) and
   good decimation set are explicitly part of the presentation data; arbitrary
   deterministic radius-one layers are a separate coordinate (Proposition 6.1
   scope).

### 7.2 Obstructions: static boundary data do not determine causal cost

**Theorem 7.1 (boundary-spectrum no-go; `round18_ca_spacetime` R18CA-07,
`round18_ca_nonlinear` R18CAN-03).** In the declared deterministic layered
models, for every `n>=5` with `3` not dividing `n`, the distinct tensors
`T_{P_n}` and `T_{Q_n}` satisfy:

- `B(T_{P_n})=B(T_{Q_n})` on all `2^{2n}-2` labeled cuts (and the same holds
  for the generalized odd-ball family `B_h` and `d`-dimensional product
  pairs);
- the two boundary tensors are product-local-unitary equivalent by
  `H^{⊗2n}` (Proposition 3.3);
- yet their fixed-layout intrinsic one-layer radii are `1` versus
  `floor((n-1)/2)` (difference unbounded), their fixed-layout communication
  volumes are `3n` versus `n(2floor((n-1)/2)+1)` (ratio `Theta(n)`), their
  range-capped nearest-neighbor depths are `1` versus
  `>=ceil(floor((n-1)/2)/R0)`, and their streaming memories are `4` versus
  `2^{2floor((n-1)/2)}` (exponential ratio). These are fixed-layout
  coordinates `(rho, ell, signed span, Omega_fixed)`; under layout
  minimization over `U_n` (`R18CACH-03`), the strict separation uses
  `R_circ=R_tw=1` versus `k=floor((n-1)/3)` (and `Omega_circ=3n` versus
  `n(2k+1)`), beginning at `n=7`; at `n=5` the layout-minimized pair ties
  with `k=1` (`Q_5` lies in the decimation orbit of `P_5`).

Consequently **no function `F(T)=f(B(T))` of the complete labeled boundary
spectrum can determine any of these causal costs**, and no function constant
on the local-unitary orbit can determine them. Flattening entropies,
partial-transpose ranks and cut-determined prices are likewise blind on the
pair (for the linear graph-code states all reduced spectra are flat of rank
`2^{lambda(A)}` and partial-transpose ranks coincide because local unitaries
preserve them). This is a no-go for boundary-only determination, not a no-go
for determining costs from the transfer rule or from presentation data; the
latter is achieved by Theorems 3.4–6.1.

*Proof.* The equality `B(T_{P_n})=B(T_{Q_n})` is Theorem 3.2; the local
Hadamard relation is Proposition 3.3. The cost values are Theorems 3.4, 3.6
and 4.1. If a cost were `f(B(T))`, the two tensors would receive the same
value, contradicting the strict unbounded differences; similarly any
function constant on local-unitary orbits must agree on every local unitary
image and cannot separate the pair. Partial-transpose ranks and flattened
entropies are invariant under local unitaries and hence coincide as well. QED

### 7.3 Precise open characterization problem

The general characterization question is now well posed:

> **Open Problem Q.** For an arbitrary declared class `C` of classical cellular
> realizations (specified by allowed local layer shapes, causal/streaming
> model, layout group and cost vector), characterize the invariant of a
> boundary transducer `(T,F)` (or rule/transfer object) that determines each
> Pareto-optimal coordinate of its minimum spacetime cost. In particular,
> determine the exact equivalence relation on rules induced by equality of
> the cost vector, and decide whether it is generated by the declared
> layout/dilation symmetries together with a finite family of exact
> presentation-level invariants.

Known answers for declared subclasses (ledger `R18CACH-06`,
`round18_ca_characterization`): dependency radius and its declared `U_n`/
`Aut(G)` orbit minima determine one-layer area, radius, range-capped depth
bounds and communication (R18CACH-02; Theorems 3.4, 5.1); the Myhill–Nerode
residual/suffix signature determines `q_min` (R18CACH-04; Theorems 4.1–4.5);
radius-one unit word metric and exact defect laws determine the composition
coordinates for `G_n=<S,P_n>` within the declared GF(2)-linear radius-one
layer class (Proposition 6.1); and the labeled graph code
determines `P` uniquely (`224/224` units checked), while the algebraic
involution `tau(p)=rev(p^{-1})` is an anti-automorphism with
`C_{tau(p)}=C_p^perp` and does **not** preserve weight (Rule-150 weights
`3` vs `2k+1`) (R18CACH-05). Support/decimation orbits determine
`R_circ,R_tw,Lambda` and the associated communication costs, whereas weight
alone fails (`n=5` weight-3 masks `19` vs `7` have `R_circ=1` vs `2`) and
unlabeled multiset cut-rank data fails (`n=5` class size `10` has
`R_circ in {1,2}`); the labeled cut-rank vector is all-singleton at `n=4,5`
(bounded observation only). The sharp boundary-spectrum separation is strict
with `R_circ=R_tw=1` vs `k=floor((n-1)/3)`, `Omega_circ=3n` vs `n(2k+1)`,
capped `R0=1` bounds `(1,n,3n)` vs `(k,nk,3nk)`, `q_min=4` vs
`2^{2floor((n-1)/2)}`, and layout-minimized `q_circ=4` vs `2^{2k}` for all
`n>=7`, `3∤n`; the labeled slice function `r_C(A)` does separate the pair,
so the obstruction is specifically for `B`, `lambda`, PT/LU profile and
multiset slice data. Small nonlinear counterexamples show width/dependency
radius alone do not determine `q_min`: on `[0,2]`, NOR3 `tt=1` gives `q=3`
while `tt=6` gives `q=4` (full dependency `[0,1,2]`); on `[0,1]`, `tt=3`
gives `q=3` vs `tt=60` `q=4`; all 256 rules on `[0,2]` distribute as
`{1:4,2:12,3:96,4:144}`. Unknown/open (Q1–Q5): whether the full labeled
cut-rank slice profile `r_C(A)` determines the support/decimation orbit and
all cyclic costs for all `n` (certified all-singleton only at `n=4,5`);
exact `Omega_min` for non-product masks in `d>=2`; intrinsic all-`S_N`
minima; general nonlinear `q_min` beyond threshold/AND-shift/left-permutive
classes and exact wrap-around delay monotonicity; full equivalence classes
under joint cost vectors; partitioned/reversible `d`-dimensional costs;
nonlinear matched-spectrum pairs outside finite caps; classification of all
tori admitting symmetric non-involutive units and of good decimation sets
all-`n`. These are honest mathematical frontiers, not claimed resolved; see
Section 8 for lane open registers.

---

## 8. Verification, certificate map and source provenance

All central arithmetic is exact (`int`, `Fraction`, `GF(2)` bit-mask linear
algebra, integer Gram/characteristic polynomials, exact symbolic case
arguments; `Q(i)`/cyclotomic fields only where explicitly used by cited
non-CA lanes). Finite computations are bounded and certify only finite facts;
the universal theorems are the analytical proofs in the cited lanes and above.
No float, RNG, clock, third-party numerical library or sibling-lane import is
used in lane evidence modules.

**Primary-source provenance.** `HSMR2019` (general `(2R+1)`-cyclic inverse
theorem, prior art), `KARI2024` (d-dimensional Moore-neighborhood notation,
metadata/background), and `BEAURKARI2020` (group CA decidability background,
MFCS 2020 LIPIcs 170 Art. 12, DOI 10.4230/LIPIcs.MFCS.2020.12) are recorded
with exact versions/URLs/theorem labels and response ids in the corresponding
`round18_ca_*` results/notes. No priority claim is made; the exact infinite
Rule-150 inverse formula and finite certificates are presented with these
prior-art caveats where applicable.

**Lane certificate map (extracted; all committed under `experiments/`).**

- `round18_ca_spacetime`: Rule-150 inverse/matched-spectrum/cost theorems;
  exact n=4..60 formula checks, n=5/7 exhaustive cuts, sampled n=8..16,
  bounded additive depth pins; audit corrections (`n>=5`, identity `tau=0`).
- `round18_ca_bridge_audit` and `round18_ca_bridge`: Model K dependence
  bridge, `N=2^m` family, sparse-offset counterexamples, reversible-linear
  correction, permutation-shift scope, leg-permutation scope.
- `round18_ca_general`: unit census `n<=14`, duality `tau`, exact
  `n=5,6,7` matched-pair census, layout `rho_circ`/`rho_span`, shared-layout
  gap, Frobenius degeneracy.
- `round18_ca_analytic` and `round18_ca_intrinsic2`: `Aff(Z_n)` cost calculus,
  `R_circ` vs `R_tw`, s-window inverse, range-0/1 classification, uncertainty
  and non-subadditivity, exact minima to `n=24`, dilation functor.
- `round18_ca_process2`: odd-ball family `B_h` and cost-vector/shared-layout/
  repeated-execution/composition certificates.
- `round18_ca_memory3` and `round18_ca_nonlinear3`: Myhill–Nerode delay
  monotonicity, all-256 ECA distribution, left-permutive/two-offset/dilation
  laws, exhaustive four-cell-window distribution; `round18_ca_nonlinear4`:
  all-width suffix-profile, symmetric path/Fibonacci, threshold binomial,
  class-A and partial-subcube register.
- `round18_ca_2d`, `round18_ca_higherdim`: box cone bridge, transfer algebra,
  `Aut` census, d-dim matched spectra and code-duality cuts, axis
  factorization, intrinsic volume, repeated powers, obstruction registers.
- `round18_ca_multirule`, `round18_ca_composition4`: word metric, order
  recurrence, decimation classification `n<=44`, exact defect laws, disjoint
  layouts, 2D product composition laws.
- `round20_ca_repair`: independent exact repair of Proposition 6.1 (direct-
  product intersection proof, piecewise duality gap, `d_n=1,2` and
  `n=4`/`3|n` degeneracies, nonlinear-layer scope) and Theorem 6.2 (support
  and unit-decimation normalization, circular admissibility optimum,
  sorted-point largest-gap/endpoint/rounding calculation, exact defect
  wording), with corrections ledger C1-C5 preserving historical Round-18
  claims; 6/6 checks, 33 Theorem-6.2 rows `k<=50`.
- `round18_ca_characterization`: `R18CACH-01..09` cost-determination
  theorem, sharp boundary/PT/LU-profile separation, Myhill–Nerode small
  nonlinear pairs, algebraic graph-code/`tau`/orbit characterization, and
  machine-readable determination/obstruction/open ledger (8 D laws, 6 O
  obstructions, 5 Q open conjectures).
- `round18_heterodox9`: independent final completion audit (11/11 checks;
  13 confirmed/2 qualified/0 refuted/1 open = 16 verdicts; no
  blocker/required mathematical fix) with independent spot recomputations of Rule-150/memory/higher-dim
  code duality.

**Standalone separation.** This paper excludes the broad tensor-coherent,
matrix-multiplication, algebraic group-basis, operator-system,
spectral-point and moment programmes of `manuscript_round18.md`. It makes no
claim beyond the exact classical CA/boundary transducer results stated or
cited here. All open problems and negative/scoped results of Rounds 1–18 are
preserved in the integrated ledger `claims.tsv` and companion report.


## 9. References

1. D. Hernandez Serrano and A. Martin del Rey, *A closed formula for the
   inverse of a reversible cellular automaton with (2R+1)-cyclic rule*,
   Applied Mathematics and Computation 357 (2019) 23–34,
   DOI `10.1016/j.amc.2019.03.060`. (General cyclic inverse formula;
   prior art for the inverse statement, with Rule-150 as the `R=1`
   specialization; lane provenance and theorem mapping are in
   `round18_ca_analytic`/`round18_ca_spacetime`.)
2. J. Kari, *Cellular Automata* (lecture notes, University of Turku, 2024),
   `https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf`.
   (Background notation for reversible/partitioned CA and Moore
   neighborhoods; unrefereed course notes.)
3. P. Beaur and J. Kari, *Decidability in Group Shifts and Group Cellular
   Automata*, MFCS 2020, LIPIcs vol. 170, Art. No. 12, pp. 12:1–12:13,
   DOI `10.4230/LIPIcs.MFCS.2020.12`. (Background only; startup retrieval ids
   `my143c2lkithhf`, `my143fuzy0c9pm` in `round18_ca_higherdim`.)
4. All internal lane notes/results listed in Section 8:
   `round18_ca_spacetime`, `round18_ca_bridge`, `round18_ca_bridge_audit`,
   `round18_ca_general`, `round18_ca_analytic`, `round18_ca_intrinsic2`,
   `round18_ca_process2`, `round18_ca_memory3`, `round18_ca_nonlinear`,
   `round18_ca_nonlinear3`, `round18_ca_nonlinear4`, `round18_ca_2d`,
   `round18_ca_multirule`, `round18_ca_composition4`, `round20_ca_repair`,
   `round18_ca_higherdim`, `round18_heterodox9` (committed deterministic
   results/manifests and audit ledgers under `experiments/`).
