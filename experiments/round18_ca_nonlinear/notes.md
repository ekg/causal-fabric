# Round-18 lane `ca_nonlinear` — nonlinear, partitioned and finite-state-transducer CA-spacetime resources

Owner: `round18-ca-nonlinear` (claim prefix `R18CAN-`). Owned paths:
`experiments/round18_ca_nonlinear/`, `tests/test_round18_ca_nonlinear.py`.
Runner: `python3 -m experiments.round18_ca_nonlinear.run_all`.
Test: `python3 -m pytest -q tests/test_round18_ca_nonlinear.py`.

All central arithmetic is exact: Python integers, GF(2) bit-mask cyclic
polynomials and ANF, exact integer Gram matrices and characteristic polynomials
(Faddeev-LeVerrier over `Z`), exact finite-map composition/inversion, exact BFS
in finite matrix groups, and exact Myhill-Nerode window equivalence classes.
**No floating point, no randomness, no wall clock, no sibling-lane import.**
Bounded scans certify only their declared caps; every all-`n` statement is
proved analytically. Status labels: **proved**, **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**.

Web-search startup response id: `my0sjwf1u20wdt`.
Follow-up search response id: `my0szdxrphrsup`.
Primary source fetch response ids: `my0szki6ueg5os` (Kari 2024 notes, Marcus
handbook chapter, Hernandez Serrano & Martin del Rey 2019 PDF),
`my0t13t6n4wl85` (Manada-Kashyap arXiv:cs/0604104, arXiv:1208.2768).

---

## 0. What is new relative to `round18_ca_spacetime` and Round-17 CA lanes

`round18_ca_spacetime` (`R18CA-`) proved an all-`n` extensive causal-cost
separation for the matched complete-spectrum Rule-150 pair
`T_{P_n}`, `T_{Q_n}` with `P_n=1+S+S^{-1}`, `Q_n=P_n^{-1}`, within additive
and general deterministic layered presentations, with exact causal area
`A_min=rho(P)`, communication volume `n(2rho+1)`, range-capped depth lower
bound, and a scoped spectral-blindness no-go. Its main scope limits were:
exact radius-one depths were additive-linear only; nonlinear layers were only
lower-bounded by `rho`; peak memory and unbounded-range spacetime volume tied;
and no nonlinear/partitioned/transducer processes were treated.

This lane extends the campaign in four directions:

1. **Nonlinear model and exact intrinsic costs (R18CAN-02).** For *every*
   translation-invariant deterministic boundary map `f` (arbitrary Boolean
   layers, linear or nonlinear), the dependency-cone bridge gives
   `Sigma(C) >= dep(f)`, exact intrinsic minima `A_min=dep(f)`, one-layer
   radius `dep(f)`, `Omega_min=n(2dep(f)+1)` for non-identity f (identity has empty tau=0 giving 0), and subadditivity
   `dep(f o g) <= dep(f)+dep(g)`. This generalizes `R18CA-04/05 Part A` from
   graph tensors `T_P` to all nonlinear translation-invariant processes.
2. **Local-unitary gauge no-go (R18CAN-03).** Single-leg X gates (bit flips on
   arbitrary input/output legs) preserve `B(T)` on every labeled cut exactly;
   within translation-invariant CA maps the Klein four input/output complement
   orbit preserves `dep(f)` and all intrinsic costs. This scopes which matched
   pairs can ever separate costs.
3. **Finite-state-transducer and causal tensor-network memory theorem
   (R18CAN-04).** For a GF(2)-linear local rule `p` with signed support
   interval `[a,b]`, the minimal causal streaming-transducer state count is
   exactly `q_min(p)=2^{max(0,b)-a}` (Myhill-Nerode lower bound + sliding-window
   upper construction). For the matched pair, `q_min(P_n)=4` while
   `q_min(Q_n)=2^{2 floor((n-1)/2)}` — an **exponential separation in
   persistent memory**, a coordinate that tied in `R18CA`. Nonlinear rules can
   need fewer states than `2^{span}` (exact 3-state counterexample R18CAN-05).
4. **Partitioned CA (Margolus/block) no-go and bridge (R18CAN-06/07/08).**
   Every bijection of `{0,1}^2` is affine (`S_4=AGL(2,2)`), so 2-block
   partitioned layers collapse to affine maps and cannot realize any
   non-affine tensor at any depth; a causal-cone bridge holds for arbitrary
   block sizes; exact finite closure of translation-invariant 2-block linear
   layers shows `P_8,Q_8,P_10,Q_10` are outside the closure (block size at
   least 3 required on those rings).

In addition, exact bounded certificates settle several concrete questions:
nonlinear radius-one depth for Rule-150 inverse (pins `n=7` to 6 and `n=10` to
5; `n=11` lower bound 10 vs additive 30), complete boundary spectra of
radius-one ECA at `n=3,4` (including genuinely non-local-unitary nonlinear
matched pairs at `n=4`), and a bounded nonlinear matched power pair
`T_{24^2}`, `T_{66^2}` with delay-2 state counts 10 vs 8.

---

## 1. Declared models N, T, P and exact conventions

Machine-readable in `data/results.json["conventions"]`.

### Model N (deterministic nonlinear ring CA presentations)

| axiom | declaration |
|---|---|
| N1 | periodic ring `Z_n`, `n >= 2` binary cells, indices mod `n` |
| N2 | presentation `C=(n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1})`, `tau >= 0` synchronous layers, each `f_s` an arbitrary deterministic Boolean map on the circular interval `{i-R_s,...,i+R_s} mod n` applied translation-invariantly; `0 <= R_s <= floor(n/2)` |
| N3 | boundary tensor `T(C)=sum_x |x>|Phi_C(x)>` over `Q`, amplitudes `1`, `Phi_C=f_{tau-1} o ... o f_0`, `tau=0` identity |
| N4 | dependency set `D(f)`: output cell 0 depends on input `j` iff `exists x: f(x)_0 != f(x xor e_j)_0`; dependency radius `dep(f)=max_{j in D(f)} min(j,n-j)` (`0` if empty) |
| N5 | exact integer costs: depth `tau`; max radius `R(C)=max_s R_s`; radius sum `Sigma=sum_s R_s`; causal area `A=R(C) tau`; communication volume `Omega=n sum_s(2R_s+1)`; spacetime volume `V=n tau`; peak interlayer memory `n` if `tau>=2` else `0`; cumulative storage `n(tau-1)` |
| N6 | minima `A_min(T_f)=min_C A(C)`, one-layer minimum radius `min{R(C):tau=1}`, `Omega_min(T_f)=min_C Omega(C)` over all model-N presentations |
| N7 | `B(T)`: for every nonempty proper labeled leg subset `A` of the `2n` legs, the exact eigenvalue multiset of `rho_A(T)=Tr_{A^c}|T><T|/<T,T>` over `Q`, including zeros/multiplicities |

### Model T (causal streaming finite-state transducers)

| axiom | declaration |
|---|---|
| T1 | bi-infinite binary input stream `x in {0,1}^Z`; finite state set `Q`, transition `delta: Q x {0,1} -> Q`, output `g: Q x {0,1} -> {0,1}`, declared causal delay `d >= 0` |
| T2 | state trajectory `q_i` with `q_{i+1}=delta(q_i,x_i)` emits `e_i=g(q_i,x_i)`; realizes a translation-invariant local rule `f` if `e_i=f(x)_{i-d}` |
| T3 | cost is `|Q|` (rule-intrinsic, independent of ring size); `q_min` is the minimum over realizations and declared delays |
| T4 | causality forces `d >= max(0,b)` for maximal dependency offset `b`; fixed `d` lower bound is Myhill-Nerode distinguishability of `L=d-a` bit past windows where `a` is the minimal dependency offset |

### Model P (translation-invariant partitioned / block CA layers)

| axiom | declaration |
|---|---|
| P1 | periodic ring `Z_n`, `b | n` for a `b`-block partition |
| P2 | a `b`-block layer with offset `s in {0,...,b-1}` partitions `Z_n` into blocks `B_j={s+jb,...,s+jb+b-1} mod n` and applies one fixed bijection `pi:{0,1}^b -> {0,1}^b` to every block (one-dimensional translation-invariant Margolus/block layer, Kari 2024 Section 4.2) |
| P3 | a partitioned presentation is a finite sequence of block layers (possibly varying `b_t`, offsets, `pi_t`); every layer is a bijection on `{0,1}^n` |
| P4 | exact integer costs: depth `tau`; max block size `B(C)=max_t b_t`; block-radius sum `Sigma_b=sum_t (b_t-1)`; communication volume `Omega_P=n sum_t b_t`; partitioned causal area `A_P=B(C) tau` |
| P5 | `b`-block layers exist only for `b | n`; for prime `n` the only nontrivial block size is `b=n` (one global permutation) |

Fields: GF(2) for rules/polynomials/ANF; `Q` for Gram matrices/charpolys/spectra.
Conventions: polynomial bit `e` is the coefficient of `S^e` in
`GF(2)[S]/(S^n-1)`; circulant row `i` bit `j` iff bit `(j-i) mod n` set; Rule-150
polynomial `P_n=1+S+S^{-1}`; ECA rule bit `4l+2c+h` is the output for
left/centre/right bits `(l,c,h)`, local ANF masks `1=h,2=c,4=l`; for `3 not
dividing n`, `Q_n=P_n^{-1}=D_k(S^3)` (HSMR2019 Theorem 4).

Declared caps (`data/results.json["conventions"]["caps"]`): inverse identity
`4 <= n <= 60` (`3∤n`); nonlinear radius-one depth exact `n in {5,7,8,10}`
(cap 6), `n=11` cap 9; complete spectra `n in {3,4}`; power pair `n=4`, k=2;
delays `{2,3,4}`; transducer formula `n in {5,7,8,10,11,13,14,16,32,64}` with
period-`n` enumeration for `n in {5,7,8,10,11}`; partitioned affine checks
`n in {4,6}`; partitioned group BFS `n in {4,6,8,10}`; nonlinear state example
rules `{1,127,128,254}`; structure `n in {5,7,8,10,11}`.

---

## 2. Theorem R18CAN-02 (proved, all `n`): nonlinear dependency-cone bridge and exact intrinsic costs

**Statement.** Let `f: {0,1}^n -> {0,1}^n` be any deterministic
translation-invariant boundary map (induced by arbitrary Boolean local layers,
linear or nonlinear) with dependency radius `dep(f)`. For every model-N
presentation `C=(n;R_s;f_s)` computing `f` pointwise:

```
(i)    Sigma(C) = sum_s R_s >= dep(f) ;
(ii)   A(C) = max_s R_s * tau(C) >= dep(f) ;
(iii)  if every R_s <= R0 then tau(C) >= ceil(dep(f)/R0) ;
(iv)   if tau(C) <= tau0 then max_s R_s >= ceil(dep(f)/tau0) ;
(v)    Omega(C) = n * sum_s (2 R_s + 1) >= n * (2 dep(f) + 1) for f non-identity or tau>=1 (identity tau=0 gives Omega=0<n).
```

Moreover the intrinsic minima are exact:
`A_min(T_f)=dep(f)`, the minimum one-layer radius is `dep(f)`, and
`Omega_min(T_f)=n(2dep(f)+1)` for non-identity f (and 0 for identity via empty presentation). Finally `dep(f o g) <= dep(f)+dep(g)` for
translation-invariant `f,g`.

**Proof.** By induction on layers, after `s` layers output cell `i` depends
only on input cells at circular distance `<= S_s := sum_{t<s} R_t` (`S_0=0`).
Suppose a presentation computes `f` with `S=Sigma(C) < dep(f)`. By definition
of `dep(f)` there is `j in D(f)` with circular distance `d=min(j,n-j)=dep(f)`,
so some configuration has `f(x)_0 != f(x xor e_j)_0`. But `dep(f) > S` means
the circular ball of radius `S` around `0` does not contain `j` (if `S >= floor(n/2)` then `S >= dep(f)`, contradiction; otherwise distances are direct).
Hence the output bit at cell `0` after the presentation depends only on inputs
inside that ball, and flipping `x_j` cannot change it — contradiction. Thus
(i). Then `max_s R_s * tau >= sum_s R_s` because each radius is at most the
maximum, giving (ii); (iii) and (iv) follow by bounding the radius sum by
`tau R0` or `tau0 max R`; (v) uses `Sigma >= dep(f)` and `tau >= 1` for a
non-identity map. For attainment, let `R=dep(f)` and define a single layer of
radius `R` by `g(z_{-R..R}) = f(x)_0` for any `x` with window `z` (well-defined
because `f_0` depends only on coordinates in `D(f)`, all within distance `R`);
it computes `f` by translation invariance, so all three minima are attained
and the lower bounds are equalities. Subadditivity: an output of `f o g` at
cell 0 depends on cells in `D(f)` of the intermediate configuration, each of
which depends on inputs within distance `dep(g)`; the circular triangle
inequality gives distance `<= dep(f)+dep(g)`. `square`

**Bridge status and scope.** This is an explicit bridge from the rule-level
dependency radius `dep(f)` to causal costs, valid for arbitrary nonlinear
deterministic layers. It is *not* a bridge through `B(T)`: `dep(f)` is not
determined by `B(T)`, as the matched pair `P_n,Q_n` shows. Static restriction
obstructions are never identified with causal complexity.

**Spot certificate** (`data/results.json["bridge_spot_certificates"]`): for
rules `{1,23,24,66,150,45}` on declared small rings, dependency sets are
computed exactly from global truth tables; for rule 150 `dep(f)=rho(P_n)`;
exact integer formula values recorded; 0 failures.

---

## 3. Theorem R18CAN-03 (proved, all `n`): local bit-flip gauge lemma

**Statement.**

1. Let `T` be any classical 0/1 boundary tensor on `2n` labeled legs. Apply
   any product of single-leg bit-flip (X) gates on any subset of input and/or
   output legs, obtaining `T'`. Then `B(T')=B(T)` exactly on every labeled cut.
2. For translation-invariant Boolean CA maps, the Klein four orbit
   `{f, NOT o f, f o NOT, NOT o f o NOT}` (global input and/or output
   complement, where NOT flips all cells) preserves the dependency set `D(f)`,
   hence `dep(f)`, `A_min`, one-layer minimum radius and `Omega_min`.

**Proof.** A single-leg X gate on leg `i` inside `A` multiplies the flattening
matrix `M_A` on the left by a permutation matrix (preserving `M_A M_A^T` up to
conjugacy); on a leg in `A^c` it multiplies on the right by a permutation
matrix (leaving `M_A M_A^T` unchanged). Hence all singular values, and the
exact normalized spectrum including multiplicities, are unchanged. Composition
of single-leg X gates gives (1). For (2), complementing all input bits is a
bijection of the input cube; `f_i` depends on input `j` iff `NOT o f o NOT`
(at cell `i`) depends on input `j` (replace `x` by `NOT x`); output complement
does not change any dependency. Thus `D(f)` is invariant and all intrinsic
costs depending only on `D(f)` or `dep(f)` are invariant. `square`

**Consequence.** No matched-spectrum pair related by single-leg X gates can
provide a causal cost separation in any of our declared models. In particular
the output-complement pairs of Round-17 (`R17CA-14` as committed text) and the
De Morgan dual pairs (`AND`/`OR`, `NAND`/`NOR`) have identical costs.

---

## 4. Theorem R18CAN-04 (proved, all `n`): exact streaming-transducer state complexity and exponential memory separation

**Statement.** Let `p` be a GF(2)-linear local rule on bi-infinite streams with
signed support interval `[a,b]` (representatives in `(-n/2, n/2]`; `a=min`,
`b=max` of the support). Let a causal deterministic streaming transducer have
state set `Q`, transition `delta:Q x {0,1} -> Q`, output `g:Q x {0,1} -> {0,1}`
and delay `d >= max(0,b)`, and realize `p` on all bi-infinite inputs. Then

```
(i)   |Q| >= 2^{d-a} ;
(ii)  the sliding-window transducer of width L=d-a attains |Q| = 2^{d-a} ;
(iii) therefore q_min(p) = 2^{max(0,b)-a} .
```

For the matched-spectrum pair `T_{P_n}`, `T_{Q_n}` (`n>=4`, `3` not dividing
`n`, matched complete labeled spectra inherited from `R18CA-03` as committed
text):

```
q_min(P_n) = 4 ,
q_min(Q_n) = 2^{2 floor((n-1)/2)}  (= 2^{n-1} for odd n, 2^{n-2} for even n).
```

**Proof.** (i) Let `L=d-a`. Fix time `i=0`. Let `w` range over the `2^L`
windows of the `L` past input bits `x_{-L},...,x_{-1}`. For each `w` choose
the bi-infinite input `x_w` with that window and with all bits at positions
`>=0` equal to `0`, and pick a realizing state trajectory; let `q(w)` be its
state at time `0`. Suppose `q(w)=q(w')` for two distinct windows. Let `p` be
the **rightmost** (largest) window-array index at which `w,w'` differ; window
array index `p` corresponds to the absolute input position `pos = p-L`. Let
`j = pos-a`; the required output `y_j` has offset-`a` input `x_{j+a}=x_pos`.
Its emission time is `t = j+d = (p-L)-a+d = p-(d-a)-a+d = p`, which is in
`[0,L-1]`. For every other support offset `off>a`, the input position
`j+off = pos+(off-a) > pos`: if it is `<0` its window-array index is `>p`, so
it agrees between `w,w'` (by rightmostness of `p`); if it is `>=0` it is `0`
for both inputs (and no support offset is `<a` by minimality of `a`). The
coefficient of offset `a` is `1`, so the required outputs at time `t=p>=0`
differ between `w,w'`. But the two inputs have identical bits from time `0`
onward and equal state at time `0`; determinism forces identical emitted
outputs for all `t>=0` -- contradiction. Hence `w -> q(w)` is injective and
`|Q|>=2^L`.

(ii) Store the last `L` input bits in a register `Q={0,1}^L`, shift on each
step, and at time `t` emit `y_{t-d}` computed from the register and current
input; causality `d>=b` ensures only bits up to time `t` are used, and `a` is
the minimal offset so all needed past bits are within the `L`-bit register.

(iii) Minimality over causal delays `d>=max(0,b)` follows because
`2^{d-a}` is minimized at `d=max(0,b)`. `square`

**All-`n` consequences for the matched pair.** By `R18CA-02` (HSMR2019
Theorem 4 plus the self-contained signed-support proof), `P_n` has signed
support `{-1,0,1}`, so `q_min(P_n)=2^{1-(-1)}=4`; `Q_n` has signed support
`[-r,r]` with `r=floor((n-1)/2)`, so `q_min(Q_n)=2^{2r}`. The ratio
`q_min(Q_n)/q_min(P_n)=2^{2r-2}` diverges exponentially in `n`; for example
`n=5` gives 16 vs 4, `n=7` and `n=8` give 64 vs 4, `n=11` gives 1024 vs 4,
`n=16` gives 16384 vs 4, `n=64` gives `2^{62}` vs 4.

**Scope warning.** (a) `q_min` is a **rule-intrinsic** streaming state cost of
the lifted local rule, independent of ring size; it is not the minimal number
of states of an arbitrary ring-specific transition table. (b) It is a
*causal/representational* cost, not a function of `B(T)`: the two tensors have
identical complete labeled spectra. (c) It is not the fixed-layout MPS/tree
cut bond dimension, which is spectral and matches (inherited `R18CA-06`); it is
the sequential causal tensor-network/transducer state dimension. (d) For
nonlinear local rules the lower bound can fail (R18CAN-05).

**Exact certificates** (`data/results.json["transducer_certificates"]`):
closed-form `q_min` rows for `n in {5,7,8,10,11,13,14,16,32,64}`; exact
verification of the sliding-window machine on all `2^n` period-`n` words at
`n in {5,7,8,10,11}` (0 output failures); exact explicit pairwise window
distinguishability for `L<=6` (all `2^L` windows; 0 failures) and algebraic
extreme-coefficient checks for all declared `n`. All checks pass.

---

## 5. Non-linear streaming-state caveat: exact 3-state counterexample (R18CAN-05)

For a general (nonlinear) local rule, the `2^{span}` upper bound with
`span=max(D)-min(D)` still holds by the sliding-window construction, but the
lower bound of R18CAN-04 uses *unconditional* dependence on the minimal offset
`a` (coefficient 1 in the linear case). With conditional dependence some past
bits are irrelevant in some contexts and classes merge.

**Exact example.** ECA rule 1 is the local rule `g(l,c,h)=NOT(l OR c OR h)`
(NOR; offsets `[-1,1]`, span 2). With declared causal delay `d=1`, the window
equivalence classes of the 2-bit past windows are

```
{00}, {01, 11}, {10}          (3 classes)
```

with well-defined transition/output tables and all three classes pairwise
distinguished by explicit continuations. The same 3-state count holds on the
local-unitary Klein orbit rules `127` (NAND), `128` (AND), `254` (OR); in
contrast the span-2 rules `45` (nonlinear) and `150` (linear) need `2^2=4`
states.

**Certificate** (`data/results.json["nonlinear_state_example_certificate"]`):
exact continuation-signature enumeration, transition/output well-definedness
and pairwise distinction checks; 0 failures.

**Scope.** This is a bounded exact counterexample establishing the boundary of
R18CAN-04; no general closed form for nonlinear `q_min` is claimed (open O6).

---

## 6. Theorem R18CAN-06 (proved, all even `n`): two-block partitioned CA collapse to affine maps

**Statement.** Every bijection of `{0,1}^2` is an affine map over GF(2)
(`S_4 = AGL(2,2)`). Hence for every even `n`, every 2-block partitioned layer
(Model P, b=2) computes an affine map `{0,1}^n -> {0,1}^n`; every composition
of 2-block partitioned layers is affine. Consequently no non-affine boundary
tensor (for example the ECA rules 1=NOR, 128=AND, 30, 110) is realizable by a
2-block partitioned presentation at any depth.

**Proof.** The number of permutations of `{0,1}^2` is `4! = 24`. The affine
group `AGL(2,2)` has size `|GF(2)^2| * |GL(2,2)| = 4 * 6 = 24`, so it equals
`S_4`. A 2-block layer applies the same 2-bit affine permutation to disjoint
blocks; each output bit is an affine function of the two block input bits, so
the global map is block-diagonal affine. Composition of affine maps is affine.
A non-affine target has no such realization. `square`

**Exact certificate** (`data/results.json["partitioned_certificates"]`): all
24 two-bit permutations checked affine (algebraic representation found for
all); all 24×2 layer global maps affine at `n=4,6`; all 576 depth-2 products at
`n=4` affine; 0 failures.

---

## 7. Theorem R18CAN-07 (proved, all `n`): partitioned causal-cone resource bridge

**Statement.** Let `C` be a partitioned presentation on the `n`-ring with
block sizes `b_t` (`b_t | n`) and arbitrary local bijections (possibly
nonlinear for `b_t>=3`) realizing a translation-invariant boundary map `f`.
Then

```
dep(f) <= sum_t (b_t - 1) ,
A_P(C) = (max_t b_t) * tau(C) >= dep(f) ,
Omega_P(C) = n * sum_t b_t >= n * (dep(f) + 1) .
```

If all `b_t <= B0` with `B0 >= 2`, then `tau >= ceil(dep(f)/(B0-1))`. If
`tau <= tau0` and `dep(f)>=1`, then `max_t b_t >= ceil(dep(f)/tau0) + 1`.
For `tau=0` (identity) the empty presentation has `Omega=0` and `Omega_P=0`; the display inequalities are therefore stated for non-identity f or tau>=1.

**Proof.** A `b`-block layer partitions the ring into disjoint contiguous
blocks of size `b`; the new content of a cell in a block is a function of the
`b` cells of that block, whose circular diameter is `b-1`. By causal-cone
induction, after layers with block sizes `b_0,...,b_{tau-1}` output cell 0
depends only on inputs within circular distance `<= sum_t (b_t-1)`. The
dependency-cone argument of R18CAN-02 then gives `dep(f) <= sum_t (b_t-1)` and
the remaining bounds by `b_t-1 <= b_t <= max b_t`. `square`

**Scope.** This is a causal bridge for arbitrary local bijections, not through
`B(T)`; it does not claim that arbitrary boundary maps are partitioned
realizable at their `dep`-implied block sizes.

---

## 8. Bounded exact two-block partitioned linear closure (R18CAN-08)

Translation-invariant 2-block layers on even `n` have linear parts that are
block-diagonal with the same `GL(2,2)` matrix (6 choices) on every block, for
offsets `0` and `1` (11 unique generators after deduplication; originally 12 listed). Exact closure of the generated subgroup of
`GL(n,2)` (BFS in the finite group; `partitioned_linear_closure`):

| `n` | group size | diameter | `P_n` / `Q_n` in group | notes |
|---|---|---|---|---|
| 4 | 48 | 3 | both, depth 3 | `P_4=Q_4` self-inverse |
| 6 | 360 | 5 | `3 | 6`, `P_6,Q_6` not units | `P_n,Q_n` not defined as units |
| 8 | 3072 | 8 | neither | matched pair needs block size `>=3` |
| 10 | 24480 | 11 | neither | matched pair needs block size `>=3` |

**Reading.** All 2-bit local bijections are affine (R18CAN-06), so the
"linear part" computation covers *all* 2-block layers (including constants:
affine constants do not change the linear part; a composition whose linear part
is not the target's linear part cannot realize the linear target `P_n`).
For `n=8,10` (`3` not dividing `n`), neither `P_n` nor `Q_n` lies in the
2-block closure: **no presentation of `T_{P_n}` or `T_{Q_n}` using only
2-block partitioned layers exists at any depth** on those rings. Since block
sizes must divide `n`, available nontrivial sizes for `n=8` are `2,4,8` and for
`n=10` are `2,5,10`; thus `T_{P_8},T_{Q_8},T_{P_{10}},T_{Q_{10}}` require
block size at least 3 (in fact `>=4` for `n=8`, `>=5` for `n=10` given
divisibility). This is a bounded exact negative; no general-`n` group theorem
is claimed (O3, O6).

---

## 9. Exact nonlinear radius-one depth for Rule-150 inverse (R18CAN-09)

For the target `T_{Q_n}` the global map `Q_n` is bijective, so in any
composition of deterministic maps on the finite ring every layer map must be
bijective (`f o g` bijective => `f` and `g` bijective). Thus only the 16 (odd
`n`) or 8 (even `n`) bijective ECA rules can appear. Exhaustive
meet-in-the-middle over the finite balls `B` (layers), `C=B*B`, `D2=C*C` gives:

| `n` | `rho(Q_n)` | additive radius-one depth | nonlinear radius-one exact / bound | ball sizes `|B|,|C|,|D2|` |
|---|---|---|---|---|
| 5 | 2 | 2 | **2 exact** (witness verified) | 16, 90, – |
| 7 | 3 | 6 | **6 exact** (witness verified) | 16, 90, 2326 |
| 8 | 3 | 3 | **3 exact** (witness verified) | 8, 18, – |
| 10 | 4 | 5 | **5 exact** (witness verified) | 8, 18, – |
| 11 | 5 | 30 | lower bound **10** (cap 9, nothing found) | 16, 90, 2338 |

**New pins.** `R18CA-09` pinned the all-deterministic radius-one minimum depth
exactly only where additive depth equals `rho` (`n in {5,8,16,32,64}`); for
`n=7` it had `[3,6]` and for `n=10` `[4,5]`. The exact searches above prove
that **nonlinear radius-one layers do not shorten the additive depth at
`n=7` (6) and `n=10` (5)**, pinning `[3,6]->6` and `[4,5]->5`. At `n=11` the
gap narrows from `R18CA`'s `[5,30]` to `[10,30]`.

**Method notes.** Every found depth has an explicit chronological rule list
that is re-composed and checked equal to `Q_n`'s global map
(`witness_verified: true`). The meet-in-the-middle checks all compositions of
bijective radius-one layers of the declared lengths via spherical
decompositions `C o B`, `C o C`, `C o B o C`, `D2 o C`, `D2 o C o B`,
`D2 o D2`, `D2 o D2 o B`; truncation only affects `n=11` (cap 9). Bounded
only: no all-`n` theorem that nonlinear layers never shorten additive depth
(O6).

---

## 10. Structure of bijective radius-one ECA rules (R18CAN-10, bounded)

For each declared `n`, exact enumeration of all 256 ECA global maps shows:

* the bijective rules are always exactly the 8 affine rules
  `{15,51,85,105,150,170,204,240}` (linear parts from
  `{I,S,S^{-1},P_n}` × output complement);
* for odd `n` (`5,7,11`) there are exactly 8 further bijective rules
  `{45,75,89,101,154,166,180,210}`, all with global algebraic degree 2 and
  each possessing an *unconditional* dependence on exactly one extreme
  variable (`l` or `h`) in its local ANF (one-sided permutive);
* for even `n=8,10` there are no nonlinear bijective radius-one ECA rules.

Exhaustive products of length `<=3` over the 16 bijective rules at `n=7,11`
yield an affine global map only when all three factors are affine (0 hits with
any nonlinear factor; affine-only products give 224 counted triples). This is
a bounded depth-3 statement, not a lower bound for all depths.

---

## 11. Complete boundary spectra of radius-one ECA at `n=3,4` (R18CAN-11, bounded)

Exact complete labeled spectra are computed as the tuple of integer Gram
characteristic polynomials over all canonical cuts (complement pairs have the
same nonzero spectrum). At `n=3` there are 31 canonical cuts; at `n=4` 127
canonical cuts (92 with min side `<=3`, 35 with min side `4`).

* **`n=3`:** exactly **72** complete-B classes, matching exactly the **72
  Klein local-unitary orbits** (16 of size 2, 56 of size 4); no
  non-local-unitary merge.
* **`n=4`:** side<=3 charpolys give 68 classes; these contain exactly 4
  candidate classes with two Klein orbits each. Refining on all side-4 cuts
  keeps each candidate as a single complete-B class (the two orbits merge), so
  there are exactly **68** complete-B classes and **four non-local-unitary
  matched pairs**:

```
{23,232} ~ {77,178},   {24,231} ~ {66,189},
{36,219} ~ {126,129},  {43,212} ~ {113,142}.
```

Thus `n=4` already has genuinely nonlinear matched complete-spectrum pairs not
explained by local bit flips. Nevertheless, all radius-one ECA tensors have
depth 1 and radius 1 (`dep=1`), and the eight representative nonlinear rules
of the four merged pairs (`23,77,24,66,36,126,43,113`) have delay-1 streaming
state count 4 (full dependency offsets `[-1,1]` with unconditional extreme
dependencies), so **no causal cost separation** appears among them within our
declared coordinates at `n<=4`. Note: `n=3` agrees with the `R17CA-11`
complete-spectrum histogram `{2:16,4:56}` (as committed text); `n=4`
refines the rank-profile picture.

---

## 12. Matched nonlinear power pair with differing streaming memory (R18CAN-12, bounded)

On the 4-ring, take the four merged pairs above and iterate the ECA rules
twice (`f^2 = f o f`, as a local rule on the infinite line lifted to the ring).
Exact complete-spectrum signatures on all 127 canonical cuts at `k=2` give:

| pair | `B(T_{f^2}) = B(T_{g^2})`? |
|---|---|
| `(23,77)` | yes |
| `(24,66)` | yes |
| `(36,126)` | **no** (splits) |
| `(43,113)` | yes |

For the matched nonlinear pair `T_{24^2}`, `T_{66^2}` both iterated ring maps
have algebraic degree 3 (`>1`) and dependency radius 2. Computing exact
Myhill-Nerode window equivalence classes of the infinite-line iterated local
rules (offsets `[-2,2]`, declared causal delays `d in {2,3,4}`):

| delay `d` | `q` for `24^2` | `q` for `66^2` |
|---|---|---|
| 2 | **10** | **8** |
| 3 | 14 | 10 |
| 4 | 20 | 14 |

At `d=2` the transition and output maps on classes are well-defined
(`automaton_valid: true`), and every pair of class representatives is
distinguished by an explicit finite continuation. Hence this is a bounded
exact **nonlinear matched-spectrum pair with differing declared-delay
streaming state count (10 vs 8)**, alongside the all-`n` linear theorem
R18CAN-04. Scope: `n=4`, `k=2`, delays `{2,3,4}` only; no minimality claim
over all delays, no all-`n` generalisation (O7).

---

## 13. Honest negatives, ties, spectral blindness and non-claims

1. **Ties in existing coordinates.** The matched linear pair
   `T_{P_n}, T_{Q_n}` still ties in minimum depth (1 at radii `1` and
   `floor((n-1)/2)`), unbounded-range spacetime volume (`n`), and unbounded-
   range peak interlayer memory (`0`) — inherited `R18CA-05` ties. Its
   fixed-order tensor-network cut bond exponents `max_k lambda(prefix_k)` are
   functions of `B` and matched (`R18CA-06`, inherited). The new resource
   coordinate is **persistent streaming transducer state memory** (R18CAN-04),
   which separates exponentially.
2. **No general nonlinear cost-separating pair.** All bounded nonlinear
   matched pairs we found at `n<=4` have equal costs except the single
   `k=2`, delay-`d=2` power pair `(24^2,66^2)`; no all-`n` nonlinear matched
   pair with a differing causal cost is constructed (O7).
3. **Nonlinear radius-one depth.** Nonlinear layers did not shorten the
   additive depth at `n=5,7,8,10`; at `n=11` we only have `[10,30]`. No
   all-`n` theorem is proved (O6).
4. **Partitioned CA limits.** `b=2` layers are affine-only (all-n no-go);
   for `n=8,10` even the linear pair `P_n,Q_n` is outside the 2-block linear
   closure (bounded exact BFS), but we did not test `n>=12` or block sizes
   `>=3` (O3, O6). On prime rings, equal block partitions have only sizes
   `1` and `n`, so partitioned dynamics is trivial there (declared, not
   claimed as a theorem about overlapping covers).
5. **No static-causal identification.** `B(T)` alone cannot witness any of
   the delivered separations; the causal-cone and Myhill-Nerode bridges are
   explicit rule-level inequalities. No geometric price separator is
   delivered, and no quantum/SR/physics, biological/agency or
   completed-theory claim is made.
6. **No inversion of nonlinear rules.** We did not classify nonlinear
   invertible CA or their inverse radii; the nonlinear depth statements are
   finite exact checks only.

---

## 14. Obstruction and gap register (O1–O8)

Machine-readable in `data/results.json["obstruction_register"]`.

* **O1 (proved scoped no-go).** No function of `B(T)` separates the matched
  linear pair; fixed-order tensor-network cut bond exponents are matched.
* **O2 (proved bridges, not through `B`).** R18CAN-02 dependency-cone bridge
  and R18CAN-04 Myhill-Nerode transducer bridge.
* **O3 (proved no-go all even n + bounded group no-go).** 2-block partitioned
  layers are affine; `P_8,Q_8,P_10,Q_10` outside 2-block linear closure.
* **O4 (honest tie / bounded negative).** Unbounded-range depth/spacetime
  volume/peak memory tie; n<=4 radius-one nonlinear matched pairs have equal
  causal costs.
* **O5 (bounded caps).** All finite scans capped as declared; no bounded
  enumeration promoted to an all-`n` theorem.
* **O6 (open gap).** Exact all-deterministic `n=11` depth in `[10,30]`; no
  general nonlinear state-count formula; no all-`n` nonlinear depth lower
  bound; partitioned `b>=3` open.
* **O7 (open gap).** No all-`n` nonlinear matched pair with differing causal
  cost; the n=4 power pair is a finite witness at declared delay `d=2`.
* **O8 (scope warning).** No geometric-price separation, no quantum/SR/physics
  claim, no Euclidean/GP price evaluation.

Open questions are in `obstruction_register["open_questions"]` (6 entries).

---

## 15. Primary sources and provenance

Exact records are in `data/results.json["sources"]`.

* **HSMR2019** — D. Hernandez Serrano, A. Martin del Rey, "A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
  *Applied Mathematics and Computation* **357** (2019) 23–34,
  DOI `10.1016/j.amc.2019.03.060`, repository PDF fetched in full (response
  `my0szki6ueg5os`). Theorem 4: when `(n,3)=1`, the inverse transition
  dipolynomial mod `x^n-1` is `D_k(x^3)=1+sum_{i=1}^k(x^{3i}+x^{-3i})`
  (`n=3k+r`); Corollary 4 gives `D_k(x^N)`. Caveats: repository PDF copy;
  attribution of the `R=1` formula to Encinas and del Rey (2007) not
  independently fetched; the paper's Section 5.1 has an apparent typo
  (`n ≡ 0 mod 3`) while its abstract and Theorem 4 use `(n,3)=1`.
* **KARI2024** — Jarkko Kari, "Cellular Automata" lecture notes, University of
  Turku, Spring 2024, URL
  `https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf`
  (response `my0szki6ueg5os`). Used: Section 4.1 partitioned CA definition and
  Proposition 51 (PCA reversible); Proposition 53 (1D reversible CA has a
  `2n`-block presentation isomorphic to a radius-1/2 PCA); Section 4.2
  Margolus neighborhood (1D segments of length 2 with shifted partitioning and
  generalizations); Section 2.2 reversible CA definition and Proposition 9
  (bijective CA reversible on the full shift). Caveat: unrefereed notes in the
  infinite-shift setting; finite-ring scope is declared separately.
* **MANADA_KASHYAP2006** — A. Manada, N. Kashyap, "On the Shannon Covers of
  Certain Irreducible Constrained Systems of Finite Type",
  arXiv:cs/0604104v1 (2006), URL `https://arxiv.org/pdf/cs/0604104` (response
  `my0t13t6n4wl85`). Used: definitions of deterministic presentation and
  Shannon cover (smallest number of states), follower-set state merging.
  Caveat: unrefereed preprint; constrained systems, not local-rule
  transducers; our Myhill-Nerode proof is self-contained.
* **MARCUS_HANDBOOK_CH2** — B. Marcus, "Chapter 2: Finite-State Codes"
  (Handbook of Coding Theory chapter draft), URL
  `https://personal.math.ubc.ca/~marcus/Handbook/chapter2.pdf` (response
  `my0szki6ueg5os`). Background only; extracted PDF text was garbled and no
  theorem/quote is attributed.
* **KARI_SURVEY2005** — J. Kari, "Theory of cellular automata: A survey",
  *TCS* **334**(1–3) (2005) 3–33, DOI `10.1016/j.tcs.2004.11.021`
  (search response `my0szdxrphrsup`). Background on reversible CA and inverse
  neighborhoods; metadata/snippets only, no theorem number imported.
* **ELORANTA1993** — K. Eloranta, "Partially permutive cellular automata",
  *Nonlinearity* **6**(6) (1993) 1009–1025, DOI `10.1088/0951-7715/6/6/010`
  (search response `my0szdxrphrsup`). Background on permutivity; our
  structural counts are computed in-lane and do not use that paper's counts.

**Novelty statement.** The literature search found standard definitions of
reversible/partitioned CA and deterministic finite-state presentations, and
the Rule-150 inverse closed form (HSMR2019 Theorem 4), but no source reporting
the exact nonlinear dependency-cone intrinsic cost theorem, the streaming
transducer `q_min=2^{max(0,b)-a}` theorem, the 3-state nonlinear counterexample,
the 2-block partitioned affine collapse/no-go, the exact nonlinear radius-one
depth pins, or the n=4 nonlinear power memory witness. We make no priority
claim beyond "not found in the consulted sources".

**Internal lineage (committed text, never imported):**
`experiments/round18_ca_spacetime/notes.md` and `claims.tsv` (model G,
`R18CA-02/03/04/05/06/09`, matched Rule-150 pair and inherited ties);
`experiments/round17_ca/notes.md` (flat spectra, `R17CA-14` output complement);
`experiments/round17_ca_level5/notes.md` (support-spread/wire bound, nonlinear
`N<=4` scan); `experiments/round17_inverse/notes.md` (cut bounds).

---

## 16. Reproduction, caps, residual risks

```
python3 -m experiments.round18_ca_nonlinear.run_all          # writes data/results.json (~30 s)
python3 -m pytest -q tests/test_round18_ca_nonlinear.py      # exact assertions
```

`manifest.json` records lane, owner, round, prefix, command, test command,
results file/sha256/bytes, `source_sha256` over every owned file plus the test,
claim count, check count and caps. Deterministic reruns reproduce
`data/results.json` byte for byte.

**Residual risks.**
1. Bounded certificates cover only declared caps; all-`n` theorems
   (R18CAN-02/03/04/06/07) are analytic and kept separate in claims/notes.
2. The transducer `q_min` theorem is for GF(2)-linear local rules; nonlinear
   state complexity can be smaller (R18CAN-05) and no general formula is known.
3. The n=4 nonlinear matched power pair (24^2,66^2) differing state count
   (10 vs 8) is an exact finite witness at declared delays `{2,3,4}`, not an
   all-delay or all-`n` theorem.
4. Exact nonlinear radius-one depth pins are finite (`n=5,7,8,10`); `n=11`
   remains in `[10,30]`; no all-`n` nonlinear depth lower bound is proved.
5. Partitioned no-go is complete for `b=2` (all even `n`) but `b>=3` and
   `n>=12` group closures were not computed; prime rings have only trivial
   equal-block partitions.
6. No geometric-price separation, no quantum/SR/physics claim, no static
   boundary-spectrum-to-causal-complexity identification without a bridge.
