# Round-18 Wave-9 lane `round18_ca_memory3` — exact streaming / Myhill-Nerode memory and intrinsic layout-invariant costs for cellular processes

Owner `round18-ca-memory3` · Round 18 · claim prefix **`R18CM3-`** · base
commit `1c9c316` · owned paths `experiments/round18_ca_memory3/**` and
`tests/test_round18_ca_memory3.py`.

```
python3 -m experiments.round18_ca_memory3.run_all      # ~8 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_ca_memory3.py  # exact assertions on results and core
```

All central arithmetic is exact: Python integers, GF(2) bit-mask polynomials
in `R_n = GF(2)[S]/(S^n+1)`, extended Euclid over `GF(2)[S]`, exact integer
Gram matrices and Faddeev-LeVerrier characteristic polynomials over `Z`,
exact Myhill-Nerode partition refinement for binary local rules and periodic
block layers, and exact finite permutation enumeration. **No floating point,
no randomness, no wall clock, no third-party library, no sibling-lane import**
(static AST scan in the test). Bounded computations certify only their
declared caps (`data/results.json["conventions"]["caps"]`); every all-`n`
statement is proved analytically below. Status labels: **proved**,
**independently reproduced**, **conjectural**, **refuted**.

Web-search startup response ids: `my0zvbys585ju8`, `my0zv8ldlyvd6n`,
`my0zv8wqq5rlch`, `my0zvp650cpiyx`, `my0zvprti39a6j`. Primary
`fetch_content` response ids: `my0zvfg1sv5c6e` (Manada-Kashyap abstract),
`my0zw0gi4bag1r` (Manada-Kashyap PDF), `my0zvx7f9ck7ir` (Kari 2024 notes),
`my0zvtvcb6qwlp` (Wolfram `CATransducerGraph`), `my0zw6t708kpor` (HSMR2019
PDF). One metadata page (`research.aalto.fi` Eloranta landing page) returned
HTTP 403; Eloranta is used as terminology background only from the search
snippet. Exact URLs/DOIs/quotes/caveats are in `data/results.json["sources"]`.
Sibling lanes are read only as committed text and hashed read-only in
`data/results.json["provenance_sha256"]`.

---

## 0. Position: what this lane adds

The committed Round-18 CA lanes established: fixed-layout and intrinsic
Rule-150/`(2h+1)`-ball separations (`R18CA-`, `R18CP2-`, `R18CAA-`), the
GF(2)-linear streaming formula `q_min(p)=2^W` (`R18CAN-04`, `R18CP2-05`), the
existence of a 3-state nonlinear counterexample (`R18CAN-05`), the
2-block-partitioned affine collapse (`R18CAN-06`), a bounded `n=4,k=2`
nonlinear power pair with state counts 10 vs 8 at declared delays
(`R18CAN-12`), and layout/generator critiques (`round18_ca_bridge_audit`,
`round18_heterodox3`). What remained open or undecided:

1. whether minimization over delay is actually necessary (and whether delay
   can reduce memory);
2. whether the exact `2^{span}` state count survives **nonlinear** local rules
   (beyond the single 3-state counterexample);
3. an exact, complete radius-one classification rather than spot examples;
4. exact composition/repeated-execution memory laws versus layout-minimised
   no-gos;
5. partitioned-CA streaming state counts (beyond affine collapse);
6. an exact all-delay separation for a finite-power matched nonlinear pair;
7. an honest statement of what is and is not layout-invariant.

This lane addresses all seven with exact arithmetic and explicit scope limits.

**New results in one paragraph.** `R18CM3-02` proves **delay monotonicity**
for every local rule (linear or nonlinear, any radius): `q_f(d+1) >= q_f(d)`,
so the minimal state count is always attained at the minimal causal delay
`d0=max(0,b)`; increasing delay can never buy memory. `R18CM3-03` proves the
**extreme-permutive theorem**: any local rule permutive in its minimal
dependency offset `a` has exact `q_f(d)=2^{d-a}`, covering all GF(2)-linear
rules and nonlinear one-sided permutive rules (with causal direction
mattering: right-permutive-only ECA rules can drop to `q_min=3`).
`R18CM3-05` gives the **complete exact classification of all 256 radius-one
binary ECA rules** (`q_min` distribution `{1:6, 2:22, 3:88, 4:140}`; full
dependency decisions `3` vs `4`). `R18CM3-04` records the exact generalized
`(2h+1)`-ball / inverse state counts and layout-minimised exponential memory
ratio. `R18CM3-06/07` prove composition submultiplicativity on the infinite
line, exact `q_min(B_h^m)=2^{2mh}` growth in the unwrapped regime, the
Frobenius **layout-invariant repeated-execution no-go** for odd `n`, and two
exact failures of ring submultiplicativity (wrap/orientation and layout
conflict). `R18CM3-08` classifies the streaming state counts of all 24
2-block partitioned layers and four 3-block representatives under a declared
periodic phase-augmented transducer model. `R18CM3-09` upgrades the `n=4`
nonlinear power witness to **exact `q_min` over all delays** (10 vs 8 for
`(24^k,66^k)` at `k=2,3,4`) and records the honest `n=5` negative.
`R18CM3-10` states the spectral-blindness estimator bound (including
`Delta q_min=2` for the nonlinear witness) and the layout-invariance limits.

---

## 1. Declared model T3, model PT and exact conventions

Machine-readable in `data/results.json["conventions"]`; caps in
`data/results.json["conventions"]["caps"]`.

### 1.1 Binary local rules on bi-infinite streams

| item | declaration |
|---|---|
| rule | a pair `(S, f)` with finite integer offsets `S` and a Boolean truth table `f:{0,1}^S -> {0,1}`; `y_i = f(x)_{i} = f((x_{i+o})_{o in S})` |
| reduction | remove dummy offsets: `D = D(f) = {o : exists x with f(x)` changes when the bit at offset `o` is flipped`}`; the reduced rule uses only `D` |
| interval | `a=min D`, `b=max D` (if `D` empty the rule is constant); `d0=max(0,b)`, streaming window `W=d0-a` |
| ECA | radius-one binary rules with `S={-1,0,1}` and standard Wolfram numbering: bit index `4*l+2*c+h`, i.e. `f(111)` is bit 7 and `f(000)` bit 0 (matching Kari 2024 §1.5; 256 rules) |
| local composition | `(f o g)` at cell 0 is `f` applied to the intermediate field `g(x)`; offset window is the sum of dependencies |
| ring lift | a rule is lifted to `Z_n` by evaluating offsets modulo `n`; for the family rows the signed supports never wrap (`2h<n`, `rho(Q)<n/2`) |

### 1.2 Model T3 (causal deterministic streaming transducers)

A **causal deterministic streaming transducer** is `(Q, delta, g)` with finite
state set `Q`, `delta: Q x {0,1} -> Q`, `g: Q x {0,1} -> {0,1}`, and a
declared causal delay `d >= 0`. On a bi-infinite input `x in {0,1}^Z`, the
state trajectory satisfies `q_{t+1}=delta(q_t,x_t)` and the emitted bit is
`e_t = g(q_t,x_t)`. It **realizes** local rule `f` at delay `d` iff for all
`x` and all `t`, `e_t = y_{t-d}` where `y=f(x)`.

Causality forces `d >= max(0,b)`: output `y_{t-d}` may depend on inputs at
positions `t-d+off` with `off<=b`, which must be `<= t`. For fixed `d`, put
`L = d-a`; two past windows `w,w' in {0,1}^L` are **Myhill-Nerode equivalent**
iff for every common future continuation `z=(x_0,x_1,...)` the emitted output
sequences `(e_0,e_1,...)` coincide. `q_f(d)` is the number of these classes;
`q_min(f) = min_{d >= max(0,b)} q_f(d)`. Exact proof of the class count is in
§3.

### 1.3 Model PT (periodic streaming transducers for b-block layers)

A `b`-periodic local layer applies a fixed bijection `pi:{0,1}^b -> {0,1}^b`
to blocks `B_j = {s+jb,...,s+jb+b-1}` (offset `s in {0,...,b-1}`; Kari 2024
§4.1/4.2 one-dimensional Margolus segmentation). The output at cell `i`
depends only on the cells of the block containing `i`, with a phase-dependent
read window. In model **PT** a time-homogeneous transducer must track the
phase `p = t mod b`; states are `(p,w)` with `w` the last `L=d+b-1` bits,
`d >= b-1` is the canonical block delay, and the transition is
`(p,w) -> (p+1, shift(w,x_t))`. Two states `(p,w),(p',w')` are equivalent iff
every common future input gives the same output sequence from time 0; `q^per(d)`
is the exact number of classes.

### 1.4 Fields, spectra, cuts

- Ring: `R_n = GF(2)[S]/(S^n+1)`, bit `e` = coefficient of `S^e`.
- Layout group: `U_n = (Z/n)^*`, `sigma_m: e -> m e mod n`, `rev: e -> -e`.
- Signed representatives in `(-n/2,n/2]` (antipode `n/2` maps to `+n/2`);
  `W(p)=max(0,b)-a`, `span^circ(P)=min_{m in U_n} W(sigma_m(P))`,
  `q_circ(P)=2^{span^circ(P)}`.
- Boundary tensor `T_f = sum_x |x>_{x_0..x_{n-1}} tensor |f(x)>_{y_0..y_{n-1}}`
  over `Q`; `B(T)` is the exact eigenvalue multiset of
  `rho_A(T)=Tr_{A^c}|T><T|/<T,T>` on every nonempty proper labeled leg subset
  `A` of the `2n` legs. For graph tensors, `B(T)` is determined by the exact
  characteristic polynomial of `M_A M_A^T` on every cut (zeros/multiplicities
  included). Complement pairs have the same nonzero charpoly, so at `n=4` we
  check all `2^{2n-1}-1=127` canonical cuts and at `n=5` we check all
  `2n + C(2n,2)=55` cuts of side `<=2`.

### 1.5 Declared caps

Family `h=1..4`, `k=1..10`, plus Rule-150 extension `h=1`, `k=11..20`, both
`r in {h,h+1}` (100 rows). ECA classification all 256 rules, delays
`d0..d0+3`. Local composition: all ordered pairs of 16 ECA rules (256 rows).
Periodic partitioned: all 24 b=2 permutations at `s in {0,1}`, delays
`{1,2}`, powers `t=1..4`; four b=3 representative bijections at `s in
{0,1,2}`, delays `{2,3}`, powers `t=1..3`. Nonlinear power pair `n=4`,
powers `k=1..4`, all 127 canonical cuts; `n=5` negative on 55 small-side
cuts. Frobenius rows `h<=3, k<=5, a<=3` for both `B_h` and `Q_{h,k}` (90
rows); fixed-power rows `h<=3, k<=6, m<=4` with `2mh<n` (117 rows).

---

## 2. Lemma (exact Myhill-Nerode characterization at fixed delay)

**Lemma.** Fix a local rule `f` with nonempty dependency set `D`, `a=min D`,
`b=max D`, and `d >= max(0,b)`. Let `L=d-a`. Define the de Bruijn Mealy
machine on states `w in {0,1}^L` with input `x_0 in {0,1}`, transition
`w -> shift(w,x_0)` and output `g_w(x_0) = f` evaluated at relative positions
`-d+off` (`off in D`) using `w` for positions `[-L,-1]` and `x_0` at position
`0`. Then:

1. every causal deterministic transducer realizing `f` at delay `d` has at
   least `q_f(d)` states, and
2. the minimized Mealy machine above realizes `f` with exactly `q_f(d)`
   states.

**Proof.** (1) For each past window `w` choose a bi-infinite input whose last
`L` bits are `w` and whose bits before `-L` are `0`; let `q(w)` be the state
at time `0` along a realizing trajectory (well-defined for a chosen far past
because the transducer is deterministic). If `q(w)=q(w')` for two distinct
windows, then they are equivalent at time `0` (same state, same future input
gives same future outputs), so their classes coincide; hence distinct classes
require distinct states. (2) The window machine has states `w`; the state at
time `t` is the last `L` bits of the input. Output `e_t = g_{w}(x_t)` by
construction equals `y_{t-d}` because all dependency positions
`t-d+off` lie in `[t-L,t]` (`off>=a` gives `>= t-d+a=t-L`; `off<=b` and
`d>=b` gives `<=t`). The minimal Mealy machine has one state per class. `square`

---

## 3. Theorem R18CM3-02 (proved, all local rules, all radii): delay monotonicity and minimal-delay attainment

**Statement.** Let `f` be any binary local rule with finite dependency set
`D`, `a=min D`, `b=max D` (if `D=empty`, `q_f(d)=1` for all `d>=0`). For
every `d >= max(0,b)`:

```
(i)   q_f(d) is the exact minimum number of states of a causal deterministic
      streaming transducer of delay d realizing f;
(ii)  q_f(d+1) >= q_f(d);
(iii) hence q_min(f) = q_f(max(0,b)), attained at the minimal causal delay.
```

The same monotonicity holds in model PT for a `b`-periodic layer at
`d >= b-1`.

**Proof.** (i) is the Lemma. For (ii), write `L=d-a`. Any `(L+1)`-bit window
`W=(x_{-L-1},...,x_{-1})` projects to the suffix `w=(x_{-L},...,x_{-1})`.
Suppose two extended windows `W,W'` are equivalent at delay `d+1`: for every
future continuation `z=(x_0,x_1,...)`, the output sequences
`(y_{-d-1},y_{-d},...)` coincide. Drop the leading output; for every `s>=0`
the output `y_{s-d}` is the `(s+1)`-st output of the delay-`d+1` run, hence
coincides. The values `y_{s-d}` depend on inputs at positions
`s-d+off` for `off in [a,b]`, all in `[-L, s]` (since `s-d+a = s-L >= -L`
and `s-d+b <= s`), so they depend only on the projected window `w` and the
future `z`; hence `w,w'` are equivalent at delay `d`. The projection therefore
induces a well-defined map from delay-`(d+1)` classes onto delay-`d` classes.
It is surjective: every `L`-bit window `w` has the extension `(0,w)` whose
class maps to the class of `w`. Hence `q_f(d+1) >= q_f(d)`. For a constant
rule both sides are `1`. The PT proof is identical with states `(p,w)` because
the phase `p=t mod b` is the same on both sides of the projection and
transitions advance `p` deterministically; `d>=b-1` ensures the output block
lies in `[-L,0]` with `L=d+b-1`. `square`

**Consequences.** (a) Searching over delays is unnecessary for exact minimality;
all certificates below evaluate `q_f(d0)`. (b) Delay is **not** a free memory
resource: exact certificate over all 256 ECA rules gives `q_f(d)` nondecreasing
at `d0..d0+3`, strictly increasing for every non-constant rule (254) and
constant only for the two constant rules. For example rule 1 has
`q=(3,4,6,10)`, rule 45 has `(4,8,16,32)`, rule 150 has `(4,8,16,32)`.

---

## 4. Theorem R18CM3-03 (proved, all n, all radii): extreme-permutive nonlinear streaming memory

**Statement.** Let `f` be a binary local rule with dependency interval `[a,b]`
and suppose `f` is **permutive in the minimal offset `a`**: for every fixed
assignment of the other dependency bits and both values of `x_a`, flipping
`x_a` flips the output. Then for every causal delay `d >= max(0,b)`:

```
q_f(d) = 2^{d-a} ,        q_min(f) = 2^{max(0,b)-a} .
```

In particular:

- every nonzero GF(2)-linear local rule with support interval `[a,b]` has
  `q_min=2^{max(0,b)-a}` (the GF(2)-linear formula independently reproduced);
- every nonlinear one-sided permutive rule in its leftmost (earliest)
  dependency variable attains `2^W`; this includes the 10 left-permutive
  full-dependency ECA rules `{30,45,75,105,120,135,150,180,210,225}` (for
  which `q_min=4` at `d=1`);
- permutivity in the **maximal** dependency offset is not equivalent in the
  left-to-right causal model: the 8 right-permutive-only full-dependency ECA
  rules `{86,89,101,106,149,154,166,169}` have `q_min=3 < 4`;
- permutivity is sufficient but not necessary: 144 non-permutive ECA rules
  still attain their `2^W`.

**Proof.** The lower bound `q_f(d) >= 2^{d-a}` is an injection of all `L=d-a`
past windows into states. Fix time `0`; for each `L`-bit window `w` choose a
bi-infinite input with that window and with all bits from time `0` onward
equal to `0`, and let `q(w)` be the state at time `0`. Suppose `q(w)=q(w')`
for distinct `w,w'`. Let `j` be the **rightmost** window index at which they
differ (`0<=j<L`), corresponding to absolute position `pos=j-L`. Put
`t = j` (emission time). The required output at time `t` is `y_{t-d}`. Its
local rule reads positions `t-d+off` for `off in [a,b]`. For `off=a` this
position is `t-d+a = j-(d-a) = j-L = pos`, whose bit differs between the two
inputs. For every `off>a`, the position `pos+(off-a)>pos` is either a later
window bit (index `>j`, hence equal by rightmostness of `j`) or a bit at
position `>=0` (equal to `0` for both inputs). By permutivity in `x_a`, with
all other dependency inputs fixed, the two required output bits at time `t>=0`
differ. But both runs have the same state at time `0` and identical future
inputs, so determinism forces identical emitted outputs for all `t>=0`,
contradiction. Hence `w -> q(w)` is injective and `q_f(d)>=2^L`. For the
upper bound, the sliding-window machine storing the last `L` bits and emitting
`y_{t-d}` from the window and current input has `2^L` states and realizes
`f`; hence equality, and minimizing `2^{d-a}` over `d>=max(0,b)` gives
`d=max(0,b)`. `square`

**Exact certificates** (`eca_classification_certificate`, checks C03/C05):
all 256 ECA rules evaluated on the full 8-row truth table; dependency sets,
permutivity in each offset, `q_f(d)` at `d0..d0+3`, and `q_min` recorded;
0 failures.

---

## 5. Theorem R18CM3-04 (proved, all h>=1, declared family rows): generalized `(2h+1)`-ball / inverse exact streaming memory

**Setting.** `h>=1`, `d=2h+1`, `B_h = sum_{a=-h}^{h} S^a`, and for `k>=1`
`Q_{h,k} = D_k(S^d) = sum_{i=-k}^{k} S^{d i}` in `R_n`, with declared
`n=dk+r`, `r in {h,h+1}`.

**Statement.** For every family row:

```
(i)    B_h Q_{h,k} = 1 in R_n, so Q_{h,k}=B_h^{-1};
(ii)   |supp B_h|=2h+1, |supp Q|=2k+1; both supports are rev-symmetric;
(iii)  standard layout: rho(B_h)=h, rho(Q)=floor((n-h)/2),
       W(B_h)=2h, W(Q)=2 floor((n-h)/2);
(iv)   layout-min over U_n: span^circ(B_h)=2h, span^circ(Q)=2k,
       attained for Q by the decimation m0 = d^{-1} mod n mapping
       Q to the ball of radius k;
(v)    q_min(B_h)=2^{2h}, q_min(Q)=2^{2 floor((n-h)/2)},
       q_circ(B_h)=2^{2h}, q_circ(Q)=2^{2k};
(vi)   for fixed h, k -> infinity gives exact layout-min memory ratio
       q_circ(Q)/q_circ(B_h)=2^{2(k-h)} -> infinity.
```

**Proof.** (i) Consecutive blocks `{di-h,...,di+h}` for `i in [-k,k]` are
adjacent intervals of length `d`, so their GF(2) sum telescopes to
`sum_{j=-L}^{L} S^j` with `L=dk+h`. If `r=h` then `L=n`; if `r=h+1` then
`L=n-1`; the standard interval-sum lemma over `GF(2)[S]/(S^n+1)` gives `1`
in both cases (residue parity counts: `L=qn` gives residue 0 odd, others even;
`L=qn+n-1` gives `S^n=1`). Exponents `di mod n` for `|i|<=k` are distinct
since `gcd(d,n)=1` and `n=dk+r>2k`; so supports have sizes `2k+1` and
`2h+1`. Symmetry `e -> -e` is immediate. (iii) `rho(B_h)=h` as `supp B_h
subset [-h,h]` with `2h<n`; for symmetric `Q` the maximum circular distance
`rho(Q)=max_{1<=i<=k} min(di,n-di)=floor((n-h)/2)` by the exact parity case
analysis on `k=2m`/`k=2m+1` (recorded in the 100-row certificate; all rows
match). Signed windows of symmetric supports give `W(B_h)=2h` and
`W(Q)=2rho(Q)`. (iv) The support-radius lower bound: a support of `s` points
in a ball of radius `R` has `s <= 2R+1`, so any layout has
`span^circ >= s-1` (`W >= max-min >= s-1` for distinct signed representatives);
hence `span^circ(B_h)>=2h` and `span^circ(Q)>=2k`. Equality for `B_h` is
attained in the standard layout. For `Q`, `m0=d^{-1} mod n` maps `di -> i`,
so `sigma_{m0}(Q)=` the ball `{-k,...,k}` of radius `k`, attaining
`span^circ(Q)=2k`. (v) The linear rules are permutive in both extreme offsets,
so R18CM3-03 gives `q=2^W` in each layout; taking the minimum over `U_n`
gives `q_circ=2^{span^circ}`. (vi) `2^{2k}/2^{2h}=2^{2(k-h)}`; fixed `h`
implies `n=dk+r -> infinity` and `k-h -> infinity`. `square`

**Primary provenance.** HSMR2019 Corollary 4 states exactly (for
`N=2R+1`, residues `r=R,R+1`) that the inverse transition dipolynomial is
`D_k(x^N)=1+sum_{l=1}^k (x^{Nl}+x^{-Nl})`; Theorem 4 is `h=1` Rule 150. Our
block-tiling proof is self-contained and adds the exact state-count vector.
This overlaps the committed `R18CP2-03/05` family results (read as text, not
imported); the new content of this lane is the nonlinear/delay framework and
the exact streaming-memory certificate.

**Exact certificate** (`family_certificate`, check C02/C14): 100 rows
(`h=1..4,k=1..10` plus `h=1,k=11..20`, `r in {h,h+1}`), each verifying the
inverse, support sizes, symmetry, `rho`, `W`, `span_circ`, `q_min`, `q_circ`,
the explicit decimation `m0` to the ball, and `gcd(d,n)=1`; **0 failures**.
Selected rows (from `rows`):

| h | k | r | n | W B/Q | span^circ B/Q | q^circ B/Q |
|---|---|---|---|---|---|---|
| 1 | 2 | 1 | 7 | 2 / 4 | 2 / 4 | 4 / 16 |
| 1 | 4 | 1 | 13 | 2 / 8 | 2 / 8 | 4 / 256 |
| 1 | 10 | 1 | 31 | 2 / 20 | 2 / 20 | 4 / 2^20 |
| 2 | 3 | 2 | 17 | 4 / 6 | 4 / 6 | 16 / 64 |
| 3 | 4 | 3 | 31 | 6 / 8 | 6 / 8 | 64 / 256 |
| 4 | 5 | 4 | 49 | 8 / 10 | 8 / 10 | 256 / 1024 |

---

## 6. Theorem R18CM3-05 (proved finite exhaustive classification): all 256 radius-one binary local rules

Using R18CM3-02 (so `q_min=q_f(d0)`) and exact Myhill-Nerode refinement on
the 8-row truth table of every ECA rule, all 256 rules were classified
exactly (`eca_classification_certificate`, checks C03/C04/C05, 0 failures).

**State-count distribution (all 256 rules):**

| `q_min` | rules |
|---|---|
| 1 | 6 |
| 2 | 22 |
| 3 | 88 |
| 4 | 140 |

**Dependency-set distribution and joint `q_min` counts:**

| `D` | count | `q_min` values (counts) |
|---|---|---|
| `{}` (constant) | 2 | 1 (2) |
| `{-1}` | 2 | 2 (2) |
| `{0}` | 2 | 1 (2) |
| `{1}` | 2 | 1 (2) |
| `{-1,0}` | 10 | 2 (10) |
| `{0,1}` | 10 | 2 (10) |
| `{-1,1}` | 10 | 4 (10) |
| `{-1,0,1}` | 218 | 3 (88), 4 (130) |

**Structural facts (exact, finite class):**

1. **Left-permutive full-dependency rules** (10):
   `{30,45,75,105,120,135,150,180,210,225}`; all have `q_min=4=2^W`.
2. **Right-permutive-only full-dependency rules of `q_min=3`** (8):
   `{86,89,101,106,149,154,166,169}`. They show that causal direction matters:
   the same rule read in the reversed direction would have different memory.
3. **Sufficiency not necessity:** 144 non-permutive rules attain `2^W`.
4. **Delay:** `q_f(d0..d0+3)` is nondecreasing for all 256; strictly
   increasing for all 254 non-constant rules; constant for the two constant
   rules. Distinct delay-sequence patterns are recorded in
   `eca_classification_certificate["delay_sequence_patterns"]`.
5. `q_min=1` rules: `{0, 51, 85, 170, 204, 255}` (constants, centre-only,
   right-only). `q_min=2` rules: 22 listed in the certificate.

**Scope.** This is an exhaustive finite proof for the 256 binary radius-one
rules (not a capped sample, and not promoted to radius `>=2`); for radius `>=2`
only R18CM3-03 (extreme permutive) and the finite nonlinear witnesses of
R18CM3-09 are available.

---

## 7. Theorem R18CM3-06 (proved): composition and repeated-execution memory algebra; exact ring/layout non-submultiplicativity

**(a) Transducer composition (all causal local rules).** If transducers
`(Q_f,delta_f,g_f)` at delay `d_f` and `(Q_g,delta_g,g_g)` at delay `d_g`
realize `f` and `g`, then running `g` on the input stream, feeding its
emitted output stream to `f`, and delaying the final output by `d_f+d_g`
realizes `f o g` with state set `Q_f x Q_g` (if `g` outputs one bit per step,
as here). The composed delay satisfies `d_f+d_g >= max(0,b_{f o g})`
(`b_{f o g} <= b_f+b_g`, and `max(0,b_f)+max(0,b_g) >= max(0,b_f+b_g)`), so

```
q_min(f o g) <= q_min(f) * q_min(g) .
```

**Certificate** (`composition_certificate`): all 256 ordered pairs from a
declared 16-rule ECA set satisfy the inequality (0 failures; max product
`q<=4*4=16`); moreover on the infinite line `W(f o g) <= W(f)+W(g)` for all
256 pairs (0 window failures).

**(b) GF(2)-linear infinite-line window bound.** If linear local rules `p,q`
have supports in intervals `[a_p,b_p]`, `[a_q,b_q]`, then the Laurent product
has support in `[a_p+a_q,b_p+b_q]`, so
`W(pq) <= (b_p+b_q) - (a_p+a_q) = W(p)+W(q)` (no wrap). Combined with
extreme permutivity, `q_min(pq) <= q_min(p)q_min(q)`.

**(c) Exact repeated memory in the unwrapped family regime.** For every
`m>=1` with `2mh<n`, the product `B_h^m` has constant term and extreme
coefficient `1` at `-mh` and `mh`, and no exponents wrap; hence

```
W(B_h^m) = 2 m h ,       q_min(B_h^m) = 2^{2 m h} = q_min(B_h)^m .
```

**Certificate:** 117 fixed-power rows (`h<=3,k<=6,m<=4` with `2mh<n`), 0
failures. Example: `h=1,n=7,m=2`: `W=4, q_min=16=(q_min(B_1)=4)^2`.

**(d) Ring wrap/orientation failure (fixed layout).** The ring lift uses
signed representatives in `(-n/2,n/2]`, so a product can wrap and alter the
causal window. Exact witness `n=4`: `a=S^1` (`mask 2`), `b=S^2` (`mask 4`),
`ab=S^3 = S^{-1}` (`mask 8`);

```
W(a)=0, W(b)=0, W(ab)=1 ;   q_min: 1, 1 -> 2 > 1*1 .
```

Thus even fixed-layout ring memory is not submultiplicative in general (the
wrap makes a right-shift `+3` look like a left-shift `-1` with one bit of
causal memory). This is a scope limitation of the signed-window lift, not a
counterexample to the transducer product bound (which composes infinite-line
rules, where `S^1 o S^2 = S^3` has `W=0`).

**(e) Layout-conflict amplification (layout-minimised).** Exact witness `n=8`,
masks `a=7` (`1+S+S^2`), `b=37` (`1+S^2+S^5`), `ab=251`:

```
span_circ(a)=2, span_circ(b)=2, span_circ(ab)=7 ;
q_circ: 4, 4 -> 128 > 16 = 4*4 .
```

So minimizing layouts independently for the two factors creates a factor-8
memory penalty; `q_circ` is not a compositional resource monotone. (This is
the streaming-memory counterpart of the committed `R18CP2-07` radius witness.)

---

## 8. Theorem R18CM3-07 (proved, all odd n): repeated-execution / Frobenius layout no-go

**Statement.** In characteristic 2, for every polynomial `p` in `R_n` and
every `a>=0`,

```
p^{2^a} = sigma_{2^a}(p) in R_n .
```

If `n` is odd, `2^a in U_n`, so `sigma_{2^a}` permutes `U_n`; consequently for
every ring mask `p` (in particular `B_h` and `Q_{h,k}`):

```
span_circ(p^{2^a}) = span_circ(p),  q_circ(p^{2^a}) = q_circ(p),
|supp(p^{2^a})| = |supp(p)| .
```

In contrast, in the standard layout whenever `2^{a+1}h < n` (no wrap),

```
W(B_h^{2^a}) = 2^{a+1} h ,       q_min(B_h^{2^a}) = 2^{2^{a+1} h} ,
```

which grows doubly exponentially in `a`, while `q_circ(B_h^{2^a}) = 2^{2h}`
is constant. This is an all-`n`, all-`h` no-go for layout-invariant memory
amplification by repeated squaring.

**Proof.** Frobenius: `(sum p_e S^e)^{2^a} = sum p_e S^{2^a e}` over GF(2).
For odd `n`, `sigma_{2^a}` is a ring automorphism, so the `U_n`-orbit of
`p^{2^a}` equals that of `p` (applying `sigma_m` to `p^{2^a}` gives
`sigma_{m2^a}(p)` and `m -> m 2^a` permutes `U_n`); the minimum defining
`span_circ` and the support size are therefore invariant. For the standard
layout, if `2^{a+1}h<n` then the exponents `{2^a e : |e|<=h}` lie in
`[-2^a h,2^a h]` with no wrap and the extreme coefficients are `1`, so
`W=2^{a+1}h`, and the rule is linear permutive so `q_min=2^W`. `square`

**Certificate** (`frobenius_repeated_certificate`, check C07): 90 exact
Frobenius rows on both `B_h` and `Q_{h,k}` (`h<=3,k<=5,r in {h,h+1}, a=1..3`,
odd `n` only), verifying `p^{2^a}=sigma_{2^a}(p)`, orbit invariants and the
fixed-layout no-wrap value; 0 failures. No finite ECA Frobenius analogue is asserted here because nonlinear composition is not an F_2-linear Frobenius map.

---

## 9. Theorem R18CM3-08 (proved bounded exact): partitioned-CA periodic streaming memory

**Model PT** is defined in §1.3. Every `b`-block partitioned layer is a
`b`-periodic local rule with canonical block delay `d>=b-1`; R18CM3-02's
projection argument applies with phase `p`, so `q^per(d)` is nondecreasing in
`d` and the minimum is at `d=b-1`.

**b=2 complete classification (all 24 bijections `pi:{0,1}^2->{0,1}^2`).**
All 24 are affine over GF(2) (`|AGL(2,2)|=24=4!`, independently recomputed in
lane; matches committed `R18CAN-06` as text). Exact phase-augmented
Myhill-Nerode counts at `d=1`:

```
q^per(1) = 2  for 2 permutations: identity (0,1,2,3) and bitwise complement (3,2,1,0);
q^per(1) = 4  for the other 22 permutations.
```

At `d=2`, counts are `q^per(2)=4` for those 2 and `8` for the other 22 (so
increasing delay doubles them). Block offset `s in {0,1}` gives identical
counts for all 24 permutations (phase-shift invariance). Under repeated
execution `pi^t`, `t=1..4`, the state count is always in `{2,4}` and can drop
from 4 to 2 (histograms: t=1 `{2:2,4:22}`; t=2 `{2:12,4:12}`; t=3
`{2:10,4:14}`; t=4 `{2:16,4:8}`); it never exceeds 4 and never amplifies.

**b=3 representative samples** (identity, block-cyclic, Toffoli, Fredkin) at
`d=2` and `d=3`:

| layer | `q^per(2)` | `q^per(3)` | powers `t=1,2,3` at d=2 |
|---|---|---|---|
| identity | 4 | 8 | 4, 4, 4 |
| block-cyclic | 12 | 24 | 12, 12, 4 |
| Toffoli (nonlinear) | 12 | 24 | 12, 4, 12 |
| Fredkin (nonlinear) | 12 | 24 | 12, 4, 12 |

All offsets `s in {0,1,2}` tie for each row; `q <= b*2^{2b-2}` (upper bound
`3*16=48`); `d=3` doubles counts. Toffoli/Fredkin are non-affine bijections
and show partitioned nonlinear layers exist for `b>=3` (consistent with the
`b=2` affine no-go), with state counts exceeding the `b=2` bound repeatedly.

**Presentation-independent lower bound.** If a partitioned presentation
computes a *translation-invariant* boundary map `f`, then any causal streaming
transducer realizing the same process is a transducer for `f`; hence
`q_min(f)` from R18CM3-02/03 is a lower bound across uniform, partitioned and
arbitrary layered presentations. Partitioned layouts do not evade the
rule-intrinsic memory lower bound.

**Certificate** (`partitioned_certificate`, check C08): 24 b=2 rows with
affine representations, both offsets, delays and powers; 4 b=3 rows; 0
failures.

---

## 10. Theorem R18CM3-09 (bounded exact): finite-power matched nonlinear pairs with exact separation

**n=4 complete-B pairs.** Exact characteristic-polynomial signatures on all
`127` canonical cuts (`2n=8` legs, complement pairs) reproduce the four
non-local-unitary merged pairs of committed `R18CAN-11`:

```
(23,77), (24,66), (36,126), (43,113)      (matched at k=1)
```

(Each base rule is nonlinear; the underlying `B`-class sizes at `n=4` are 4
and there are 68 classes total — not re-listed here, but the four pairs are
the only candidate merged pairs used.)

**Power table (exact `q_min` over all causal delays by R18CM3-02):**

| pair | k=1 | k=2 | k=3 | k=4 |
|---|---|---|---|---|
| (23,77) | matched `q=4,4` | matched `8,8` | matched `14,14` | matched `22,22` |
| (24,66) | matched `4,4` | **matched `10,8`** | **matched `10,8`** | **matched `10,8`** |
| (36,126) | matched `4,4` | split (B differs) `8,10` | split `8,26` | split `8,62` |
| (43,113) | matched `4,4` | matched `10,10` | matched `26,26` | matched `68,68` |

Dependency intervals of the iterated local rules for the separating pair:

```
24^k: k=2 [-2,2], k=3 [-3,1], k=4 [-4,0],  W=4 each, q_min=10
66^k: k=2 [-2,2], k=3 [-1,3], k=4 [0,4],   W=4 each, q_min=8
```

So `(24^k,66^k)` is an exact matched complete-spectrum nonlinear pair with
**exact minimal streaming-memory separation 10 vs 8 (delta 2) for every
`k=2,3,4`**, not merely at one declared delay. Note `24` and `66` are spatial
reflections of each other, but at `n=5` reflection is not a B-equivalence:
the pair already differs on 10 of 55 small-side cuts (check C09). Hence the
match at `n=4` is a small-ring coincidence, not an all-`n` theorem.

**Certificate** (`nonlinear_power_certificate`, check C09): 16 pair/power
rows on all 127 cuts (matched flags, signature SHA-256 digests, first
differing cut for splits), 16 iterated local-rule rows, and the `n=5`
sampled-cut negative (10/55 differences for `(24,66)`, 0/55 for `(43,113)`
on those cuts only); 0 failures.

---

## 11. Spectral blindness, layout invariance and honest negative findings

### 11.1 Spectral-blindness no-go and estimator bound

For any matched pair `(T1,T2)` with `B(T1)=B(T2)` and any cost `c` with
`c(T1)=c1`, `c(T2)=c2`, any estimator `g(F(T))` with `F=f(B(T))` satisfies
(by the triangle inequality on the reals)

```
|c1 - g(F)| + |c2 - g(F)| >= |c1 - c2| ,
```

so the worst-case error on the pair is at least `|c1-c2|/2`. Exact integer
rows (`spectral_blindness_table`, check C10): linear family `h=1,k=2..5` at
`n=3k+1` with `delta q_circ=2^{2k}-2` and `delta A_circ=k-1`; nonlinear
`(24^2,66^2)` with `delta q_min=2` (error `>=1`). No estimator of the
complete labeled boundary spectrum can resolve these separations.

### 11.2 Layout invariance: what is and is not invariant

- **Fixed-layout `q_min` is not layout invariant.** Exact witness `Q_5`
  (`h=1,k=1`, `n=5`): standard signed support has `W=4`, `q_min=16`; the
  decimation `m0=3^{-1}=2 mod 5` maps `Q_5` to the radius-1 ball with `W=2`,
  `q_min=q_circ=4`. The standard row is not intrinsic; layout minimisation
  lowers memory by a factor 4 (and exponentially in `n` for the family).
- **`q_circ` is invariant over `U_n` by definition**, but it is not a
  compositional resource monotone (layout conflict `n=8`: `4*4 -> 128`) and
  it is constant along Frobenius powers for odd `n` (`R18CM3-07`).
- **Wrap ambiguity.** A ring mask's signed support in `(-n/2,n/2]` is a
  convention; when a product wraps (`n=4`, `S^1*S^2=S^3=S^{-1}`), the induced
  local rule on the infinite line is not uniquely determined by the ring map.
  Fixed-layout memory statements are scoped to the declared signed-window lift.
- **Partitioned offset.** In the declared phase-augmented periodic model,
  block offset `s` does not alter exact state counts (all 24 b=2 permutations
  and b=3 representatives tie across `s`). This is an honest layout-invariance
  finding for PT; it is not claimed for arbitrary ring-specific transition
  tables.

### 11.3 Honest negatives, ties and scope

1. **Ties:** (23^k,77^k), (43^k,113^k) are matched but tie in `q_min` for
   `k<=4`; the linear family ties in unconstrained depth (`1`), spacetime
   volume (`n`) and depth-1 memory (`0`) (inherited; not re-claimed as new).
2. **No all-`n` nonlinear pair:** the only exact separation in a matched
   nonlinear pair is the bounded `n=4,k=2,3,4` witness `(24^k,66^k)`; no
   all-`n` construction or no-go is proved.
3. **Finite radius-one classification:** exhaustive for 256 rules only; no
   radius-2 complete classification.
4. **Partitioned b>=3:** only four representative bijections computed; the
   full `8!=40320`-element class is not enumerated.
5. **No static-to-causal identification:** `B(T)` alone cannot witness any
   separation; the bridges are explicit transducer/delay inequalities.
6. **No geometric-price separator, no quantum/SR/physics, biological/agency
   or completed-theory claim; no matrix-multiplication/`omega>2` claim.**
7. **Source limits:** HSMR2019 is a repository PDF with normalized extracted
   spacing; general CES residues outside `{R,R+1}` are not used. Kari 2024 is
   unrefereed lecture notes. Manada-Kashyap is an unrefereed arXiv v1. The
   Wolfram `CATransducerGraph` resource function is non-peer-reviewed
   documentation (Moore/FST context only). Eloranta was metadata-only
   (Aalto landing page 403).

---

## 12. Obstruction and gap register (O1-O10)

Machine-readable in `data/results.json["obstruction_register"]`.

* **O1 (proved no-go).** No function of complete `B(T)` separates matched
  pairs; estimator worst-case error `>= Delta_c/2` (with `Delta=2` for the
  nonlinear power witness).
* **O2 (proved no-go).** Delay cannot buy memory: `q_f(d+1)>=q_f(d)` for
  every local rule and periodic block layer; minimum at minimal causal delay.
* **O3 (proved no-go).** Layout-invariant repeated execution is Frobenius-bounded
  for all odd `n` (constant `q_circ` along `2^a` powers) while fixed-layout
  `q_min(B_h^{2^a})=2^{2^{a+1}h}` grows.
* **O4 (proved negative).** Neither fixed-layout ring memory nor `q_circ` is
  submultiplicative: `n=4` wrap witness `1,1->2` and `n=8` layout-conflict
  witness `4,4->128`.
* **O5 (honest scope).** Fixed-layout `q_min` is not layout invariant (`Q_5`
  16 vs 4); signed-window lift is ambiguous under wrap; only `q_circ` is
  `U_n`-invariant by definition.
* **O6 (proved scope).** b=2 partitioned layers are affine (24=AGL(2,2)) and
  `q^per` is offset-invariant, bounded by 4 at d=1; b=3 representatives show
  nonlinear layers exist with counts up to 24 at d=3.
* **O7 (bounded negative).** The `n=4` matched nonlinear pair `(24,66)` is
  not all-`n`: it differs on 10/55 small-side cuts at `n=5`.
* **O8 (open gap).** No all-`n` nonlinear matched-spectrum separation; no
  general nonlinear `q_min` formula beyond extreme permutive and the radius-1
  exhaustive class; no b>=3 exhaustive periodic classification; no closed form
  for general `q_circ(B_h^m)` at non-Frobenius `m` or wrapped masks.
* **O9 (caps).** Bounded certificates cover only declared caps; the 256-rule
  ECA classification is exhaustive for that finite class only.
* **O10 (non-claim).** No geometric-price, quantum/SR/physics, biological/
  agency, matrix-multiplication or completed-theory claim; no static-to-causal
  identification through `B`.

Open questions are listed in `obstruction_register["open_questions"]` (6 entries).

---

## 13. Bounded exact certificates, checks and reproducibility

The runner executes **16 checks** (`data/results.json["summary"]`, all true):

| check | contents |
|---|---|
| C01 | declarations, exact-arithmetic flags, startup/fetch ids, source records and quote hashes |
| C02 | family theorem certificate: 100 rows, inverse/support/rho/W/span/q, 0 failures |
| C03 | complete 256-rule ECA classification: q distribution, full-D counts, 0 failures |
| C04 | delay monotonicity across all 256 ECA rules (254 strict, 2 constant) |
| C05 | extreme-permutive checks and structural rule lists |
| C06 | 256 ECA composition products, ring-wrap and layout-conflict witnesses |
| C07 | 90 Frobenius rows and 117 fixed-power rows, 0 failures |
| C08 | 24 b=2 affine permutations, offsets/delays/powers; 4 b=3 representatives |
| C09 | 127 canonical cuts x 16 nonlinear pair/power rows, 3 separating rows, n=5 negative |
| C10 | spectral-blindness table (5 rows) |
| C11 | layout-sensitivity certificate `Q_5` 16 vs 4 |
| C12 | SHA-256 of 9 read-only lineage files |
| C13 | obstruction register O1-O10 and 6 open questions |
| C14 | 20 Rule-150 extension rows `k=11..20` |
| C15 | 11 theorem statements `R18CM3-01..11` |
| C16 | recursive no-float walk and canonical JSON round-trip |

```
python3 -m experiments.round18_ca_memory3.run_all          # ~8 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_ca_memory3.py      # exact assertions on results and core
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `base_commit`,
`command`, `test_command`, `results_file`, `results_sha256`, `results_bytes`,
`source_sha256` over every owned source plus the test, `claim_count`,
`check_count`, `checks_passed`, `all_checks_passed`, `caps` and
`theorem_index`. Deterministic reruns reproduce `data/results.json` byte for
byte; `data/results.json` contains no floating-point values (tested).

---

## 14. Primary sources, provenance and novelty statement

Exact URLs/DOIs/quote hashes/caveats are in `data/results.json["sources"]`.
Read-only lineage files are SHA-256 hashed in
`data/results.json["provenance_sha256"]`.

* **HSMR2019** (fetched full PDF, response `my0zw6t708kpor`) — Corollary 4
  gives the inverse `D_k(x^N)=1+sum_{l=1}^k(x^{Nl}+x^{-Nl})` for `N=2R+1` and
  residues `r in {R,R+1}`, exactly our declared uniform family; Theorem 4 is
  the `h=1` Rule-150 formula. Caveats: repository PDF copy, normalized quote
  spacing; general CES residues outside `{R,R+1}` not used.
* **KARI2024** (fetched notes, response `my0zvx7f9ck7ir`) — partitioned CA
  definition and Proposition 51 (PCA reversible), one-dimensional Margolus
  segmentation into length-two blocks translated by one cell, and the 256 ECA
  count. Caveats: unrefereed infinite-shift lecture notes; finite-ring PT is
  declared separately.
* **MANADA_KASHYAP2006** (fetched arXiv PDF, response `my0zw0gi4bag1r`) —
  Shannon cover as minimal deterministic presentation, follower-set
  equivalence and state merging. Caveat: unrefereed ISIT/arXiv v1 preprint on
  constrained systems, not local-rule transducers; our Myhill-Nerode proof is
  self-contained.
* **WOLFRAM_CATRANSDUCERGRAPH** (fetched resource page, response
  `my0zvtvcb6qwlp`, version 1.0.0 07 June 2024) — public Moore-machine/FST
  description of a CA row as a de Bruijn sliding-window transducer and the
  read-direction caveat for asymmetric ECA 30. Caveat: non-peer-reviewed
  contributed documentation; no theorem imported.
* **ELORANTA1993** (metadata only from search `my0zv8ldlyvd6n`) — permutivity
  terminology; full text not fetched (Aalto page HTTP 403), DOI
  `10.1088/0951-7715/6/6/010`.
* **Search context** (`my0zvprti39a6j`, `my0zvp650cpiyx`) — standard
  sliding-window upper bound `q^{m-1}` and residual-state Myhill-Nerode
  characterization for subsequential transducers; not used as theorem
  sources, only to confirm the general framing.

**Novelty statement.** The consulted sources contain the `(2R+1)`-cyclic
inverse closed form (HSMR2019 Corollary 4/Theorem 4), PCA/Margolus definitions
and reversibility (Kari 2024), minimal deterministic presentation
state-merging (Manada-Kashyap), Moore/FST CA transducer diagrams (Wolfram
resource function), and standard permutivity terminology (Eloranta). We found
no source reporting: delay monotonicity/minimal-delay attainment for arbitrary
nonlinear local rules, the extreme-permutive nonlinear `q_min=2^{d-a}` theorem
with causal-direction examples, the complete 256-rule ECA `q_min`
classification, the exact fixed-layout vs layout-minimised repeated-execution
memory contrast `2^{2^{a+1}h}` vs `2^{2h}`, the b=2/b=3 periodic partitioned
streaming counts, or the exact all-delay `10 vs 8` nonlinear power separation.
We make no priority claim beyond "not found in the consulted sources".

**Internal lineage (committed text, never imported).**
`round18_ca_spacetime` (`R18CA-` Rule-150 fixed-layout separation, bridge,
spectral blindness); `round18_ca_nonlinear` (`R18CAN-04` linear streaming
formula, `R18CAN-05` 3-state counterexample, `R18CAN-06` affine collapse,
`R18CAN-11/12` n=4 complete spectra and k=2 witness); `round18_ca_general`
(`R18CAG-` tau, layout invariants, Frobenius no-go); `round18_ca_analytic`
(`R18CAA-` intrinsic costs, s-window family, layout non-subadditivity);
`round18_ca_process2` (`R18CP2-` generalized family cost vector, `q_min=2^W`,
composition/Frobenius); `round18_ca_bridge`/`_audit` (Model K, dependence
radius, D1/D2/D7 corrections); `round18_heterodox3` §5 (unit decimation,
layout critique, call for layout-invariant operational cost). No prior claim
is corrected or refuted; R18CM3-08's offset-invariance and R18CM3-02's
delay-monotonicity refine the open scope of the earlier transducer statements.

---

## 15. Residual risks and open gaps

1. Bounded certificates certify only declared caps; the all-256 ECA
   classification is exhaustive for that finite radius-1 class and is not
   promoted to radius `>=2`.
2. R18CM3-02/03/04/07 are analytic all-`n`/all-radii theorems, but R18CM3-08
   (b>=3) and R18CM3-09 (`n=4`, `k<=4`) are bounded exact statements.
3. The fixed-layout streaming formula uses signed representatives in
   `(-n/2,n/2]`; under wrap (product support exceeding the window) the induced
   infinite-line rule is convention-dependent, as witnessed by `n=4`
   `S^1*S^2`.
4. `q_circ` is a declared coordinate-wise `U_n`-minimised cost; it is not a
   layout-free operational cost, is not submultiplicative, and collapses along
   Frobenius powers for odd `n`.
5. The nonlinear power separation 10 vs 8 is a small finite witness and not
   an all-`n` phenomenon (n=5 split on sampled cuts); no all-`n` nonlinear
   matched pair is constructed.
6. The periodic partitioned model PT includes phase in the state and uses
   canonical block delay `d>=b-1`; it is not an arbitrary ring-specific
   transition table and b>=3 is not exhaustive.
7. Primary-source caveats: HSMR2019 repository PDF spacing; Kari unrefereed
   notes; Manada-Kashyap unrefereed ISIT/arXiv v1; Wolfram documentation
   non-peer-reviewed; Eloranta full text unfetched (403). No theorem from
   these sources is used beyond the explicitly self-contained proofs.
8. No geometric-price, quantum/SR/physics, biological/agency,
   matrix-multiplication or completed-theory claim; no static `B`-to-causal
   identification without an explicit bridge.
