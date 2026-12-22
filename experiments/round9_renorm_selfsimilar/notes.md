# Round-9 lane `renorm-selfsimilar`: H5 recurrence, dyadic Frobenius self-similarity and universality classes

Status labels used below: **proved** (structural proof stated here),
**independently reproduced** (exact recomputation of baseline conventions),
**numerically supported** (bounded exact scan only, no all-scale claim),
**conjectural**, **refuted** (exact finite witness).  All arithmetic is exact
GF(2) / integer / `Fraction`; there is no sampling, randomness, wall-clock or
floating-point input.  Bounded exact scans are supporting checks, not proofs of
asymptotic statements.  Cost coordinates (`state_dimension`, `state_bits`,
`state_count`, interface/table/clock costs) are kept separate; no scalar cost
is defined or ranked here.

Reproduce:

```bash
python3 -m experiments.round9_renorm_selfsimilar.run_all
python3 -m pytest -q tests/test_round9_renorm_selfsimilar.py
```

`run_all` writes `data/results.json` and `manifest.json` (SHA-256 of results and
of the owned source/notes/claims/test files).

---

## 1. Declared model and conventions

Inherited from `experiments/round9_coord_horizon` and the merged wave-1 lanes
`experiments/round9_renorm_additive` and `experiments/round9_renorm_horizon`:

* ECA rule convention `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* Affine rule `f(l,c,h) = e ^ (a&l) ^ (b&c) ^ (c&h)` over GF(2).  There are
  exactly 16 affine ECA rules.  Linear part `A = a L + b I + c R`,
  propagation rate `alpha = a + c in {0,1,2}` (ordinary integer sum), and
  parity `s = a+b+c mod 2` used for affine-constant transport.
* Classes by `alpha`:
  `0: {0,51,204,255}`, `1: {15,60,85,102,153,170,195,240}`,
  `2: {90,105,150,165}`.
* Operators are declared separately:
  1. **infinite line**: bilateral commuting shifts `L=S^{-1}`, `R=S` with
     `LR=RL=I` in the Laurent polynomial algebra over GF(2);
  2. **periodic ring** `GF(2)^N`: commuting cyclic shifts with wrap collision
     understood modulo `N` (if `N <= 2^k`, offsets collide);
  3. **finite open block** `GF(2)^w`: truncated shifts `L_w,R_w` (no wrap
     coupling).  When `a=c=1`, `L_w` and `R_w` do **not** commute.
* Finite open-block boundary transducer: state `x_t in GF(2)^w`, boundary input
  `u_t=(u_L,u_R) in GF(2)^2`, ghost cells `x_{t,-1}=u_L`, `x_{t,w}=u_R`,
  output current-edge pair `y_t=(x_{t,0}, x_{t,w-1})` (one effective bit at
  `w=1`), all rows initial set, horizon observations `t=0..T`, all input words.
* Rank convention (wave-1): `r(w,T) = rank(C,CA,...,CA^T)` and quotient state
  count `2^{r(w,T)}`.  `state_dimension` (number of observable/linear
  coordinates) and `state_count` (`2^{state_dimension}`) are distinct units.

---

## 2. Exact dyadic Frobenius identity (proved)

**Theorem F (Frobenius identity in a commuting-shift GF(2)-algebra).**
Let `K` be a commutative ring of characteristic 2 (here `K=GF(2)`), let `L,R`
be commuting `K`-linear endomorphisms with `LR=RL=I`, and let `a,b,c in K`.
For `A = aL + bI + cR` and every `k >= 0`:

```
A^{2^k} = a^{2^k} L^{2^k} + b^{2^k} I + c^{2^k} R^{2^k}
        = a L^{2^k} + b I + c R^{2^k}          (since x^2 = x in GF(2)).
```

In particular `A^{2^k}` carries only shifts in `{-2^k, 0, +2^k}`, with
coefficients `(a^{2^k}, b^{2^k}, c^{2^k}) = (a,b,c)`.

*Proof.*  In characteristic 2, for commuting `X,Y`,
`(X+Y)^2 = X^2 + XY + YX + Y^2 = X^2 + Y^2`; induction gives
`(X+Y)^{2^k} = X^{2^k} + Y^{2^k}`.  Since `L, R, I` pairwise commute, apply this
to the three terms; for scalars `x in GF(2)`, `x^{2^k}=x`.  QED.

**Named hypotheses.**  (i) coefficient field/ring has characteristic 2;
(ii) the shifts pairwise commute (and `LR=I` when shifts are invertible);
(iii) `a,b,c` are scalars in that ring.  Finite open blocks violate (ii) when
`a=c=1`; periodic rings satisfy (ii) only modulo `N`, so exponents are read
mod `N`.

**Exact finite checks (supporting).**
`frobenius_ring_checks`: all 16 affine rules, ring widths
`N in {2,3,4,5,6,7,8,9,12,16,17}`, `k=0..4` with `2^k<=N`: **608 exact matrix
checks, 0 failures**; coefficient checks `pow(x,2^k,2)==x` for `k=0..7`:
**128 checks, 0 failures**.  `frobenius_line_checks`: exact Laurent-polynomial
convolution for `T=2^k`, `k=0..6`, all 16 rules: **112 checks, 0 failures**
(support is exactly `{-2^k if a, 0 if b, +2^k if c}`).

**Ring-wrap corollary (proved).**  On a ring of width `N` dividing `2^k` (e.g.
`N=16, k=4`), `L^{2^k}=R^{2^k}=I`, so `A^{2^k}=(a+b+c mod 2) I`; the operator
identity remains true but the three offsets collide.  Exact check: all 16
rules, `N=16, k=4`, `A_16^{16}` equals the scalar `(a+b+c mod 2)` times `I`.
This is the ring-wrap caveat inherited from the effective-geometry lane.

---

## 3. Finite open-block boundary caveats (exact witnesses)

### 3.1 When the Frobenius identity survives on an open block (proved)

* `alpha=0` (`a=c=0`): `A=bI`; `A^{2^k}=bI` and the truncated target is also
  `bI`; anomaly is zero.
* `alpha=1` (one-sided): `A=bI + aL_w` (or `bI + cR_w`); `I` commutes with the
  single nilpotent truncated shift, so the Theorem F proof applies unchanged:
  `A^{2^k}=bI + a L_w^{2^k}` (or `bI+c R_w^{2^k}`), with the same truncation.
* `alpha=2` (`a=c=1`): `L_w` and `R_w` do **not** commute.  Over GF(2),
  `L_w R_w + R_w L_w = diag(1,0,...,0,1)` for `w>=2` (each bulk site gets both
  `LR` and `RL` = identity contributions which cancel mod 2; each end site has
  only one), and `bI` commutes with `L_w+R_w`.  Therefore

  ```
  A_w^2 = bI + L_w^2 + R_w^2 + diag(1,0,...,0,1)     (w >= 2),
  A_w^{2^k} = bI + (L_w + R_w)^{2^k},
  ```

  and the anomaly `Delta_k(w) = A_w^{2^k} + aL_w^{2^k}+bI+cR_w^{2^k}`
  `= (L_w+R_w)^{2^k}+L_w^{2^k}+R_w^{2^k}` is independent of `b` and `e` and
  non-zero.

Exact scan `open_block_anomaly_scan`: widths
`{2,3,4,5,6,7,8,9,10,12,16}`, `k=1..5` with `2^k<=w`:

* `alpha<=1` (12 rules): **312 checks, 0 anomalies**.
* `alpha=2` (4 rules): **104 checks** against the exact k=1 formula `Delta_1 =
  diag(1,0,...,0,1)` (**44 k=1 checks, 0 failures**), and against the
  observed corner anti-diagonal pattern (below): **0 failures**.

**Bounded exact pattern (numerically supported, not all-scale proved).**  For
`w >= d = 2^k`, the scanned anomaly is exactly the union of two corner
anti-diagonals of length `d-1`:

```
Delta_k(w) = sum_{r=0}^{d-2} ( E_{r, d-2-r} + E_{w-1-r, w-1-(d-2-r)} ).
```

Exact witnesses: Rule 90, `w=4,k=1`: support `{(0,0),(3,3)}`; Rule 90,
`w=8,k=2`: support `{(0,2),(1,1),(2,0),(5,7),(6,6),(7,5)}`; one-sided Rule 170
and alpha-0 Rule 204 at `w=4,k=1`: empty anomaly.  We do not claim an all-(w,k)
proof of the general corner formula.

### 3.2 Affine-constant transport (proved on line/ring; fails on open blocks)

For `x_{t+1} = A x_t + e*1`, after `d=2^k` steps

```
x_{t+d} = A^d x_t + e * (sum_{j=0}^{d-1} A^j) 1.
```

On an infinite line or periodic ring, `A 1 = s 1` with `s = a+b+c mod 2`; hence
`sum_{j=0}^{d-1} A^j 1 = (sum_{j<d} s^j) 1`, which is `1` if `s=0` and
`d mod 2 = 0` if `s=1` (for every `k>=1`).  Therefore the effective constant is

```
e'(k) = e       if k=0 or s=0,
        0       if k>=1 and s=1.
```

The four rules with `e=1,s=1` lose their constant under time doubling:
`15 -> 240`, `51 -> 204`, `85 -> 170`, `105 -> 150`.  Exact ring transition
scan (below) confirms 0 failures; naively assuming `e` is preserved gives
**28 cases and 3472 state mismatches** (exact witness Rule 15, `N=4, k=1`,
decimated state 0 vs naive prediction 3; rules `15,51,85,105` at `k>=1`).

On an **open block**, `1` is not an eigenvector of `A_w`: boundary rows are
truncated, so the offset is boundary-distorted.  `open_block_affine_offset_scan`
(16 rules, `w in {2,4,8}`, `k in {1,2}` with `2^k<=w`) has **80 checks**; all 40
`e=0` cases are zero and **29 of the 40 `e=1` cases mismatch** the ring uniform
prediction.  Exact witness: Rule 195 (`a=1,b=1,c=0,e=1,s=0`), `w=4,k=1`, open
offset bits (low to high) `[0,1,1,1]` versus ring uniform `[1,1,1,1]`.

---

## 4. H5 weak form: proved rank-profile recurrence (a)

### 4.1 Inherited exact rank formula (independently reproduced on a bounded grid)

For the declared open-block current-edge-pair transducer, the wave-1 formula
(proved in `experiments/round9_renorm_additive` and
`experiments/round9_renorm_horizon`) is

```
r(w,T) = min(w, alpha*T + 2),          alpha = a+c in {0,1,2}.
```

Our independent exact GF(2) row-span computation `observability_rank_open`
agrees on all 16 affine rules, `w=1..8`, `T=0..6`: **896 checks, 0 failures**.
The structural proof is not repeated here; this lane's contribution is the
dyadic Frobenius/self-similarity analysis below.

### 4.2 Scale-covariance defect under dyadic doubling (proved)

For any `w>=1, T>=0`, with `beta = alpha*T+2`:

```
r(2w,2T) = min(2w, 2*alpha*T + 2) = 2 * min(w, beta - 1),
defect(w,T) := r(w,T) - r(2w,2T)/2 = min(w,beta) - min(w,beta-1) in {0,1},
defect(w,T) = 1  iff  w >= alpha*T + 2,
defect(w,T) = 0  iff  w <= alpha*T + 1.
```

Consequently the exact normalized-profile gap is
`r(w,T)/w - r(2w,2T)/(2w) = defect(w,T)/w`, i.e. `1/w` in the saturated
regime and `0` otherwise.  This is an exact statement: the `+2` edge constant
is not doubled when width and horizon are doubled, so exact rank covariance
fails by at most one bit; the normalized profile is covariant only
asymptotically.  Proof: direct integer algebra from `r(2w,2T)=2 min(w,beta-1)`.

Exact checks `doubling_defect_scan`: all 16 rules, widths
`{1,2,3,4,5,6,8}`, `T in {0..4}`: **560 formula checks, 0 failures; 0
predicate failures; 1120 direct GF(2) rank checks, 0 failures**.
Witness defect 1: Rule 90, `w=4,T=1`: `r(4,1)=4`, `r(8,2)=6`, defect `4-3=1`.
Witness defect 0: Rule 90, `w=2,T=1`: `r(2,1)=2`, `r(4,2)=4`, defect `0`.

### 4.3 Scaled normalized profile (proved corollary)

For `w = 2^k` and `T = rho*w` (exact for dyadic `rho` once `rho*w` is integer):

```
r(w, rho*w)/w = min(1, alpha*rho + 2/w)  ->  min(1, alpha*rho)  as w -> infinity.
```

Exact finite-scale identity checked for all 16 rules, `rho in {1/4,1/2,1,2}`,
`k=0..10`: **656 checks, 0 failures**.  Tables (exact `Fraction` numerators/
denominators, no floats) are in `data/results.json`
`h5_weak.scaled_profile_tables`.  This gives three weak/rank-profile classes:
`alpha=0` (limit 0), `alpha=1` (limit `min(1,rho)`), `alpha=2` (limit
`min(1,2rho)`).  Status: **proved** (conditional on the wave-1 rank theorem,
which is independently checked here on the bounded grid).

---

## 5. H5 strong form: effective-dynamics recurrence (b)

### 5.1 Ring/infinite-line exact factor theorem (proved)

Let `N = m*d` with `d = 2^k`, and let `Phi_{N,k}: GF(2)^N -> GF(2)^m` retain
the coordinates `0, d, 2d, ..., (m-1)d`.  Let `T_N(x) = A_N x + e*1_N` be the
ring one-step map, and `T_m^{(e')}(z) = A_m z + e'*1_m` the same rule on the
decimated ring with `e'=e'(k)` from Section 3.2.  Then

```
Phi_{N,k} o T_N^{d} = T_m^{(e')} o Phi_{N,k}.
```

*Proof.*  By Theorem F on the commuting cyclic shifts,
`A_N^d = a S^{-d}+bI+cS^d`.  Under `Phi`, shifts by `d` on `N` sites become
unit shifts on the `m` retained sites, so `P A_N^d = A_m P` where `P` is the
row-mask matrix of `Phi`.  Applying this to `A_N^d x`, and using the affine
offset from Section 3.2 (`Phi(e' 1_N) = e' 1_m`), gives the identity.  QED.

**Interpretation.**  On the line/ring without boundaries the decimated
dynamics is the **same local rule** `(a,b,c)` (same `alpha`, `b`, and
orientation) with the effective constant `e'`; this is an exact equivariant
**factor** (surjective homomorphism onto the decimated state space), not a
bijection of the full `2^N`-state space: every fiber of `Phi` has exactly
`2^{N-m}` states and fibers map into fibers.  The induced quotient transition
table is the ring machine of width `m`.  An equivariant embedded section
exists when `e'=0` (zero-fill non-decimated coordinates); when `e'=1` the
uniform affine offset does not lie in the zero-filled section, so the safe
statement is the factor identity.

Exact finite certificates (`ring_decimation_operator_scan`,
`ring_decimation_transition_factor_scan`):

* Operator commutator `P A_N^{2^k} = A_m P`: all 16 rules, widths
  `{2,3,4,5,6,8,9,12,16}`, `k=0..4` with `2^k|N`: **352 checks, 0 failures**.
* Exhaustive transition factor on all states: all 16 rules, `N in {2,4,6,8}`,
  `k>=1` with `2^k|N` (112 rule/width/k cases): **13,888 state checks, 0
  failures; 112 fiber-partition checks (surjective, every fiber size
  `2^{N-m}`), 0 failures; 112 affine-offset checks, 0 failures**.
  The naive claim `e'=e` fails in 28 cases / 3472 state checks (Section 3.2).
* State-dimension sequence at `N=16`, `k=0..4`: decimated widths
  `[16,8,4,2,1]`, decimated state counts `[2^16,2^8,2^4,2^2,2^1]`, and exact
  rank identity `rank(A_N^{2^k}) = 2^k * rank(A_m)`: **80 checks, 0 failures**.

**Ring-wrap caveat (proved, exact witness).**  If the decimated ring has width
`m=1` or `m=2`, the two neighbours coincide (`S^{-1}=S` or both `=I`), so naive
class preservation fails at the operator level even though the formal rule
`(a,b,c)` is unchanged.  Example: Rule 90 on ring `N=2` has `A=0` (rank 0),
whereas the same rule on ring `N=3` has rank 2.  Decimated widths `m>=3` avoid
neighbour collision.

### 5.2 Open-block failure of strong recurrence (exact counterexamples)

The finite open block violates commuting shifts; for two-sided rules the
linear anomaly is non-zero (Section 3.1).  In addition, for `w = d*m` with
`d>=2` and `w>=2`, the right boundary port `w-1` is not on the decimated
lattice `{0,d,2d,...}`; e.g. Rule 90, `w=4,k=1` retains sites `{0,2}` and not
the right port `3`, while the time-doubled map has anomaly at `(0,0),(3,3)`.
One-sided (`alpha=1`) open blocks have zero linear anomaly, but their affine
offset is boundary-distorted (Rule 195 witness, Section 3.2).  Hence strong H5
(same normalized rule class under time doubling/decimation) holds on
line/ring models (as a factor with `e'` caveat) but is **refuted** as a naive
statement for the finite open-block boundary transducer.  We do not claim full
operational universality for the open-block quotient transducer across scales;
that remains **conjectural / not established**.

---

## 6. Universality classes: weak vs strong, and within-alpha distinctions

### 6.1 Between alpha classes (proved/type-level)

* Weak rank profile separates `alpha=0,1,2` (Section 4.3: limiting slopes 0,
  1, 2; saturation budgets `2`, `T+2`, `2T+2`).
* Strong decimation on line/ring preserves `(a,b,c)` exactly by Theorem F:
  one-sided `alpha=1` has shift support `{0,+d}` or `{0,-d}`, two-sided
  `alpha=2` has `{0,-d,+d}`; `alpha=0` has `{0}`.  Exact finite operator
  checks in Section 2 separate these support patterns; the two-sided open-block
  anomaly is also absent for `alpha<=1` and present for `alpha=2` (Section 3.1).
* `alpha=0` behaves as bounded/constant (rank saturates at `min(w,2)` and
  operator `bI`); not a propagation class in the H2/H3 sense.

### 6.2 Within-alpha distinctions: `b`, `e`, orientation (type-level evidence)

The weak rank formula depends only on `alpha`; it does **not** distinguish any
within-alpha pair.  Dynamics/transition tables do, with exact finite witnesses
(`within_alpha_evidence`; exact enumeration `N=3,4`, `stats` in
`data/results.json`):

* **`b` (self-coupling)**: changes the linear operator and transition table.
  * `alpha=1`: Rule 170 (`b=0`, pure shift, invertible) vs Rule 102 (`b=1`,
    `I+S`) on ring `N=4`: ranks `4` vs `3`, image sizes `16` vs `8`, zero
    indegree counts `0` vs `8` — not isomorphic under any state relabeling.
  * `alpha=2`: Rule 90 (`b=0`) vs Rule 150 (`b=1`) on ring `N=4`: ranks `2`
    vs `4`, image sizes `4` vs `16`, fixed points `1` vs `4`.
  * `alpha=0`: Rule 0 (`b=0`) vs Rule 204 (`b=1`) on ring `N=3`: image sizes
    `1` vs `8`.
  `b` is preserved by line/ring decimation (Theorem F) and by the open-block
  anomaly (independent of `b`), so it is a genuine within-alpha label.
* **`e` (affine constant)**: does not affect rank or the linear operator, but
  can change the affine transition table and is transformed by decimation
  according to `s = a+b+c mod 2` (Section 3.2).
  * Exact table witnesses (ring `N=3`): Rule 204 (`e=0`) vs Rule 51 (`e=1`),
    fixed points `8` vs `0`; Rule 170 vs Rule 85, fixed points `2` vs `0` and
    different cycle structures; Rule 150 vs Rule 105, fixed points `2` vs `0`
    and cycle structures `[[1,2]]` vs `[[2,1]]`.
  * `e` is not always distinguishable on every small ring (e.g. Rules 90 and
    165 had identical cycle statistics for `N<=6`), so we state "there exist
    exact witnesses", not "every e-pair differs on every ring".
  * Decimation subtypes: rules with `s=0` keep `e`; rules with `s=1` and `e=1`
    map to their `e=0` partner (`105->150`, `85->170`, `51->204`, `15->240`);
    rules with `e=0` are fixed by the effective-constant map.
* **Orientation `(a,c) <-> (c,a)`**: left-right reflection.  On rings, the
  reversal matrix `J` satisfies `J A_{rule1} J = A_{rule2}` for the pairs
  `(60,102),(240,170),(15,85),(195,153)` and equal `e`: **16 exact checks
  (N=3,4,5,8), 0 failures**.  On an open block reflection swaps left/right
  ports.  Thus orientation is a declared symmetry (dihedral), not an
  independent dynamical label unless ports/frames are fixed.

**How to read this without overclaiming.**  `alpha` labels the proved weak
rank-profile class.  On line/ring, strong decimation preserves the actual
local rule `(a,b,c)` (orientation up to reflection) and transports `e` by `s`;
so the effective decimated rule class is labeled by `(alpha, b, e, s)` (with
orientation a symmetry).  These are type-level exact statements about the
declared linear/affine operators and small exact transition tables, not a claim
of operational universality for arbitrary access/boundary models.

---

## 7. Refuted statements (exact finite witnesses)

All six are recorded with computed witnesses in `data/results.json`
`refutations`:

* **RF1 (refuted).**  "`A_w^{2^k}=aL_w^{2^k}+bI+cR_w^{2^k}` on every finite
  open block."  Rule 90, `w=4,k=1`: anomaly support `{(0,0),(3,3)}`.
  Holds for `alpha<=1`; fails for two-sided `alpha=2`.
* **RF2 (refuted).**  "The affine constant `e` is preserved by time doubling."
  Rule 15 (`a=1,b=0,c=0,e=1,s=1`) maps to Rule 240 after 2 steps on ring;
  naive `e`-preservation mismatches 3472 state checks / 28 cases.
* **RF3 (refuted).**  "Exact dyadic rank covariance `r(2w,2T)=2r(w,T)`."
  Rule 90, `w=4,T=1`: `r=4` but `r(8,2)=6`, defect 1 (exact predicate
  `defect=1 iff w>=alpha*T+2`).
* **RF4 (refuted).**  "Strong dynamics recurrence is the same rule on the
  decimated lattice for the finite open-block boundary transducer."
  Rule 90, `w=4,k=1`: anomaly at ends and right boundary port `3` not retained
  by decimation sites `{0,2}`.
* **RF5 (refuted).**  "All rules within one `alpha` class have isomorphic
  transition tables."  Rule 170 vs 102 on ring `N=4` (rank 4 vs 3, image 16 vs
  8); Rule 150 vs 105 on ring `N=3` (fixed points 2 vs 0).
* **RF6 (refuted).**  "Decimating a two-sided ring to any decimated width keeps
  its nondegenerate operator class."  Rule 90 on ring `N=2` has rank 0 (zero
  map) vs rank 2 at `N=3`; requires decimated width `m>=3`.

---

## 8. Scope, labels, open risks

* **Proved:** Theorem F (commuting-shift GF(2) Frobenius identity and
  coefficient identity); ring-wrap corollary; `alpha<=1` open-block identity;
  two-sided open-block k=1 anomaly formula and b-independence; affine-constant
  transport formula on line/ring; H5 weak rank formula as inherited and
  independently checked on bounded grid; dyadic doubling defect formula
  `defect in {0,1}`, `defect=1 iff w>=alpha*T+2`; scaled normalized profile
  limit and exact finite-scale identity; ring decimation factor theorem; exact
  ring-wrap witness and orientation reflection symmetry; all listed exact
  finite refutation witnesses.
* **Independently reproduced (bounded exact scans):** 896 rank-formula checks,
  1120 direct rank checks for doubling defect, 608 ring + 112 line Frobenius
  checks, 352 decimation operator checks, 13,888 transition-factor state
  checks, 112 fiber and 112 offset checks, 80 state-dimension checks.
* **Numerically supported (bounded exact only, no all-scale proof):** general
  corner anti-diagonal anomaly formula for two-sided open blocks (`w>=2^k`,
  scanned widths up to 16, `k<=5`); within-alpha small-ring table statistics
  (`N=3,4`); perception of decimation subtypes on bounded rings.
* **Conjectural / not established:** full operational universality of finite
  open-block quotient transducers across scales; any cost/description-length
  universality claim; any extension to nonlinear ECA rules; all-scale proof of
  the open-block corner anomaly formula; ring/reflecting/other boundary
  conventions beyond those explicitly scanned.
* **Open risks.**
  1. The corner anomaly formula is checked exactly only on the declared finite
     grid; it is not proved all-scale, and we label it bounded support.
  2. The ring decimation certificate is exact only for widths divisible by
     `2^k`; non-divisible widths have no decimation map and are not covered.
  3. Small decimated rings `m=1,2` suffer neighbour collision; claims of class
     preservation require the stated `m>=3` caveat.
  4. "Isomorphic transition table" for within-alpha witnesses is evidenced by
     relabeling invariants (rank, image/fixed/cycle structure) on small rings,
     not classified for all widths.
  5. The factor identity on rings is not a bijection of full state spaces and
     the embedded section only holds when `e'=0`; do not cite it as full state
     conjugacy.
  6. All weak H5 rank statements are conditional on the declared open-block
     current-edge model inherited from wave 1; other output/boundary
     conventions can fail (see wave-1 sensitivity results).
