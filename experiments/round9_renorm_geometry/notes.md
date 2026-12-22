# Round-9 lane `renorm-geometry`: effective computational geometry across scales and frames

Status labels used: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything reported here is exact integer / GF(2)
arithmetic produced by deterministic code; there are no floating-point or
random computations.  Bounded scans are finite exact verifications with
declared caps; they are supporting evidence only and are never used as
asymptotic proof.

Reproduce with

```bash
python3 -m experiments.round9_renorm_geometry.run_all
python3 -m pytest -q tests/test_round9_renorm_geometry.py
```

`run_all` writes `experiments/round9_renorm_geometry/data/results.json` and
`manifest.json` (SHA-256 of `data/results.json` and of all owned source/test
files).  Machine-readable parameters are in `manifest.json` /
`results.json["parameters"]`.

---

## 0. Model and conventions

Rule convention (same as Rounds 1–8):

```
f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1,   l = x_{i-1}, c = x_i, h = x_{i+1}.
```

**Block transducer** `T_R(w)` (open absorbing block, explicit boundary
inputs): state `x in {0,1}^w`; per-step boundary input `u = (u_L,u_R)` with
`x_{-1} = u_L`, `x_w = u_R`; deterministic transition
`x'_i = f_R(x_{i-1}, x_i, x_{i+1})`; Moore output `omega(x) = (x_0, x_{w-1})`
(current edge pair, encoded `x_0 + 2 x_{w-1}`).  Input alphabet size 4,
output alphabet has at most 4 symbols.  Minimization is the persistent
Myhill–Nerode quotient of this finite deterministic Moore machine (state
equivalence for all future input words), computed by exact Moore refinement.

**Cost vector is kept separate.**  This lane reports structural geometry
(cones, distances, cut patterns, state counts) and, when state counts are
reported, both `state_bits = log2(minimal_states)` and `minimal_states`; it
does not collapse them with program bits, interface bits, encoder costs or
clock costs, and it does not interpret any geometric quantity as physical
energy or causal protocol cost.

Scan caps: nonlinear transducer/cut scans use width `w <= 5` and horizon
`T <= 3`; linear boundary-source scans use `w <= 8`; block-metric scans use
`b <= 8`; exact nonlinear Boolean influence uses `w + 2T <= 14`; exact
algebra covers all 16 affine rules and all 256 rules for structural cones.
See §7.

---

## 1. Induced causal reachability: structural cones and exact additive cones

### 1.1 Structural dependency offsets

For rule `R`, `D(R) subset {-1,0,+1}` is the set of argument slots that
actually change the local output (Boolean sensitivity, computed by exhaustive
8-case check).  Counts over all 256 ECA rules:

| `D(R)` | rule count |
|---|---|
| empty (constant rules 0, 255) | 2 |
| `{-1}` / `{0}` / `{+1}` | 2 / 2 / 2 |
| `{-1,0}` / `{-1,+1}` / `{0,+1}` | 10 / 10 / 10 |
| `{-1,0,+1}` | 218 |

`+1` means the rule reads the right neighbour `h = x_{i+1}` (signal moves
left); `-1` reads `l = x_{i-1}` (signal moves right).

### 1.2 Structural light cone (proved)

The structural influence set of site `i` at time `T` is the `T`-fold sumset of
`D(R)`: offsets `d` with site `i+d` at time 0 reaching site `i` at time `T`
(`{0}` for `T = 0`; empty for `T >= 1` if `D = empty`).  If `D` is non-empty,
`min = T*min(D)`, `max = T*max(D)` and span `= T*(max(D)-min(D))`, so the
exact structural cone width for radius-one CA is
`2T+1` sites when `D = {-1,0,+1}`, `T+1` sites when `|D| = 2` (two-sided
parity cone or one-sided), `1` site when `|D| = 1` (translation).  Verified
for all 256 rules, `T = 0..6` (1792 checks, 0 failures in
`results.json["section_structural_cones"]`).

### 1.3 Exact observable cone for additive/affine rules (proved)

For the 16 affine rules `x'_i = a x_{i-1} + b x_i + c x_{i+1} + e (mod 2)`,
on the infinite line

```
(L^T x)_i = sum_{d in S_T} x_{i+d},
S_T = support over GF(2) of (a S^{-1} + b I + c S^{+1})^T.
```

**Frobenius identity.**  Over GF(2), for any Laurent polynomial `P`,
`P^{2^k}` carries every offset `d` to `d*2^k`.  For `T = sum_j 2^{k_j}`,
`S_T` is the GF(2) support of `prod_j P^{2^{k_j}}`; this gives a logarithmic
evaluation algorithm and proves `S_{2^k} = a·{-2^k} ∪ b·{0} ∪ c·{2^k}`.
Independent cross-check: `additive_support` (Frobenius) equals direct repeated
convolution for all 16 affine rules, `T = 0..16` (272 rule-T pairs, 0
failures; 0 Frobenius-doubling failures).

**Strict cancellation (proved + exact witnesses).**  The exact observable
cone is always a subset of the structural cone, and is strict whenever paths
cancel mod 2 (102 of 272 rule-T pairs at `T <= 16`; up to 30 holes for Rule
150 at `T = 16`).  Exact witnesses:

- Rule 90 (`l XOR h`), `T = 2`: structural `{-2,0,2}`, exact `{-2,2}`
  (the centre path has multiplicity `C(2,1) = 2 = 0 mod 2`).
- Rule 90, `T = 4`: structural `{-4,-2,0,2,4}`, exact `{-4,4}`.  In general
  for Rule 90, `S_T = {-T + 2k : k bitwise submask of T}`, `|S_T| = 2^{popcount(T)}`.
- Rule 150 (`l XOR c XOR h`), `T = 3`: structural `{-3,-2,-1,0,1,2,3}`,
  exact `{-3,-2,0,2,3}` (holes at `±1`); at `T = 2^k`, exact `{-T,0,T}`.
- Rule 102 (`c XOR h`), `T = 2`: structural `{0,1,2}`, exact `{0,2}`;
  at `T = 2^k`, exact `{0,T}`.  Rule 170 (`h`): exact `{T}` (translation).

**Width is unaffected by cancellation (proved + exact check).**  The extreme
offsets `min = T*min(D)`, `max = T*max(D)` each arise from a unique path and
therefore have coefficient 1; thus `span(S_T) = span(structural_T)` for all
16 affine rules and `T = 0..16` (272 pairs, 0 failures).  The *interior* of
the cone can be sparse or empty, which is the scale-geometry content.

---

## 2. Boundary influence sets and boundary-to-site depth

### 2.1 Structural source maps (proved)

For the block transducer, `structural_source_map(R,w,T)[i]` is the set of
sources among initial cells `("init",j)` and boundary input events
`("bL",t)`, `("bR",t)` structurally able to influence site `i` at time `T`.
Exact structural depth from the left boundary at width 8 (symmetrically from
the right):

| rule | T=1 | T=2 | T=3 | T=4 |
|---|---|---|---|---|
| 90 | 0 | 1 | 2 | 3 |
| 102 / 170 | none (L) | none | none | none |
| 170 (R side) | 0 | 1 | 2 | 3 |

Rule 102 (`c XOR h`) has `a = 0`, so `u_L` never enters the block: left
boundary depth is "none" (`-1`); Rule 170 (`h`) has `b = 0, c = 1`, also
`a = 0`, and its right-boundary depth grows as `T-1`.

### 2.2 Exact GF(2) boundary influence (proved for affine rules)

`linear_source_map` propagates the exact GF(2) coefficient of every source.
For all 16 affine rules, `w in {6,8}`, `T = 0..6`: exact supports are subsets
of structural supports (0 failures), but there are 460 strict site losses
(cancellation removes a structural source).  Witness (Rule 90, `w = 6`,
`T = 2`, site 1): structural sources `{("bL",0), ("init",1), ("init",3)}`,
exact sources `{("bL",0), ("init",3)}` (`x_1` cancels).  Boundary-depth is
unchanged by cancellation in these scans (0 depth differences).

Independent cross-check: for affine rules the exact Boolean derivative
(`exact_influence_small`) equals the GF(2) linear coefficient support at
`(w,T) in {(4,2),(5,2),(4,3)}` (208 site checks, 0 failures).

### 2.3 Bounded exact influence cones for general (nonlinear) rules

`exact_influence_small(R,w,T)` computes the exact Boolean-derivative
dependency of every site at time `T` on initial cells and per-step boundary
bits, using bit-parallel truth tables (exact; requires `w+2T <= 14`).
Results for all 256 rules:

| config `(w,T)` | site checks | exact strict subset of structural | exact `not subset` of structural | rules with any strict loss |
|---|---|---|---|---|
| `(4,2)` | 1024 | 184 | 0 | 64 |
| `(5,3)` | 1280 | 384 | 0 | 124 |
| `(6,3)` | 1536 | 488 | 0 | 124 |

Exact witnesses (Rule 90, `w=4`, `T=2`): site 1 depends on `{init_3, bL(0)}`
only, structural also lists `init_1`.  Rule 150, `w=5`, `T=2`, site 0 depends
on `init_2` (structural: `init_0, init_1, init_2, init_4, init_6` plus
boundary).  Thus effective nonlinear cones can be strictly thinner than the
radius-one light cone at bounded horizons; this is exact for the listed
finite configs only.

---

## 3. Scale-dependent effective laws and coarse-graining vs minimization

### 3.1 Induced coarse transducer (definition and exact condition)

Let `T = (X, I, O, delta, omega)` be a finite deterministic Moore transducer
and let `pi: X -> A` be a surjective state map.  Together with a compatible
coarse output map `pi_O: O -> B`, `pi` **induces an effective transducer**
`T_pi = (A, I, B, delta_pi, omega_pi)` iff

- (forward lumpability) for all `x, x'` with `pi(x) = pi(x')` and all
  `u in I`: `pi(delta(x,u)) = pi(delta(x',u))` (so `delta_pi` is well defined);
- (output factoring) for all `x` in a `pi`-class, `pi_O(omega(x))` depends
  only on `pi(x)`.

For a fixed `pi`, the **finest** compatible coarse output map is canonical:
merge two fine outputs iff they occur in the same `pi`-class (transitive
closure).  `induced_coarse_transducer` constructs exactly this map and returns
`None` if lumpability fails.  A natural local-block example: a coarse-graining
on `w = 4` induced by a product of local maps `{0,1}^2 -> alphabet` on the two
2-cell blocks (15 local partitions, §5).

### 3.2 Order of operations: theorem (proved)

Let `~` be persistent behavioral equivalence on `T`, `~_pi` on `T_pi`, and
`M(T)` the minimal realization (`Q = X/~`, size `m_min`; `Q_pi = A/~_pi`,
size `m_cgmin`).

1. **Monotonicity of behavior.**  `x ~ x'  =>  pi(x) ~_pi pi(x')`.
   *Proof:* for every input word `u`, `omega_pi(delta_pi^t(pi(x),u)) =
   pi_O(omega(delta^t(x,u)))`; replacing `x` by `x'` leaves every fine output
   unchanged.  Hence `[x] |-> [pi(x)]` is a well-defined map
   `M(T) -> M(T_pi)`.
2. **State-count inequality.**  The map of (1) is surjective onto `Q_pi`
   (every `a in A` has a preimage `x`, and `a` is its own coarse behavior
   representative), so `m_cgmin <= m_min`.  Equality holds iff `pi` is
   **behavior-reflecting**: `pi(x) ~_pi pi(x') => x ~ x'` (injective map).
3. **Commutation.**  Say `pi` **descends to the minimal quotient** iff `pi`
   is constant on `~`-classes (equivalently `pi = pi_Q o q` for a map
   `pi_Q: Q -> A`).  If `pi` induces `T_pi` and descends, then
   `T_pi = CG(M(T))` literally (same state set `A`, same transition and
   output), so `min(CG(T)) = min(CG(M(T)))`; the two pipelines commute **up to
   the final minimization**.  If additionally `pi` is behavior-reflecting,
   then `m_cgmin = m_min = |A|` and `M(T_pi) ~= CG(M(T))` with no state-count
   loss.  Conversely, if `pi` does not descend, `CG(M(T))` is not defined on
   minimal states: the same behavior class has two different coarse symbols,
   while `M(T_pi)` is still well defined.  If `pi` descends but is not
   behavior-reflecting, `CG(M(T)) = T_pi` has `|A|` states but
   `M(T_pi)` has strictly fewer (`m_cgmin < m_min`), so coarse-graining
   strictly collapses the minimal realization.

All three statements are verified in every scan of §4–§5: 0 state-count
violations and 0 commutation count mismatches.

### 3.3 Exact counterexamples (independently reproduced)

- **Lumpable but does not descend (non-commutation).**  Rule 3, `w = 3`,
  `pi = (0,1,2,3,0,1,2,3)` (ignores `x_2`): `pi` is forward lumpable and
  induces a coarse output map merging outputs `{0,2}` and `{1,3}`; `m_min = 7`,
  `m_cgmin = 2`, `|A| = 4`, `descends = false`.  So `min(CG(T))` is defined
  (2 states), while `CG(min(T))` is undefined because two behaviorally
  equivalent microstates receive different coarse symbols.  The same
  phenomenon appears in the linear coarse-graining of Rule 0, `w = 3`,
  kernel `span{010}` (`[0,2]`): lumpable, `r_micro = 2`, `r_coarse = 2`,
  `descends = false`.
- **Descends but still strict collapse (state counts do not commute).**  Rule 3,
  `w = 3`, natural partition `pi = (0,1,0,1,0,1,0,1)` (reads `x_0`):
  `descends = true`, `reflecting = false`, `m_min = 7`, `m_cgmin = 2`,
  `|A| = 2`, coarse outputs `[0,1]`: even though `pi` descends, the coarse
  minimal realization collapses `7 -> 2` states.  Rule 60, `w = 3`,
  `pi = (0,1,2,3,0,1,2,3)` (ignores `x_2`): `descends = true`,
  `m_min = 8`, `|A| = 4`, `m_cgmin = 2`, coarse outputs `[0,1,0,1]`, so
  `CG(M(T)) = T_pi` has 4 states while `M(T_pi)` has 2 — the two pipelines
  differ in state count unless the final minimization is applied.  (Rule 1,
  `w = 3`, constant `pi` gives the extreme `m_min = 7 -> m_cgmin = 1`; Rule 12,
  `w = 4`, blockwise
  `pi = [0,0,1,2,0,0,1,2,3,3,4,5,6,6,7,8]` has `m_min = 6`, `m_cgmin = 3`,
  `|A| = 9`, `descends = false`.)
- **Commutation witness (nontrivial, non-identity).**  Rule 0, `w = 4`,
  natural partition `pi` grouping states by `(x_0, x_3)` (the output pair):
  `descends = true`, `reflecting = true`, `m_min = m_cgmin = |A| = 4`.
  Rule 1, `w = 3`, `pi = (0,1,2,3,4,5,6,5)` (non-injective):
  `m_min = m_cgmin = |A| = 7`, `descends = reflecting = true`.
  At `w = 2` the `witness_commutes_nontrivial` slot is empty because the only
  partition with `m_cgmin = m_min = 4` is the discrete one (output pair is the
  full 2-bit state).

### 3.4 Exhaustive nonlinear coarse-graining scans (exact counts)

All `(rule, pi)` pairs passing lumpability; `cases_checked` counts induced
coarse transducers.  Scans: `w=2` all 15 partitions of 4 states for all 256
rules; `w=3` natural 10-partition family for all 256 rules; `w=3` **all 4140
partitions** for the 54 rules whose persistent quotient at `w=3` has
`m_min < 8` (all others have discrete quotient at `w=3`, where no nontrivial
non-descends case can exist); `w=4` natural 14-partition family for all 256
rules; `w=4` blockwise products of the 15 local 2-bit partitions, all 256
rules.

| scan | cases | descends | not descends | non-inj. not descends | reflecting | commutes | strict reduction when descends | violations |
|---|---|---|---|---|---|---|---|---|
| w=2, all parts, all rules | 814 | 814 | 0 | 0 | 256 | 256 | 558 | 0 |
| w=3, natural, all rules | 592 | 502 | 90 | 36 | 260 | 206 | 296 | 0 |
| w=3, all 4140 parts, 54 merged rules | 17654 | 1946 | 15708 | 15654 | 164 | 54 | 1892 | 0 |
| w=4, natural, all rules | 608 | 458 | 150 | 52 | 260 | 162 | 296 | 0 |
| w=4, blockwise 2x2, all rules | 598 | 426 | 172 | 74 | 256 | 158 | 268 | 0 |

Note the structural reason `w=2` never has a non-descends case: at `w=2` the
output pair `(x_0,x_1)` is the whole state, so `~` is discrete and every
`pi` descends.  The `w=3` all-partition scan shows that when the minimal
quotient merges states, most lumpable coarse maps fail to descend; this is
the generic non-commutation regime.

---

## 4. Linear coarse-graining algebra over GF(2) (proved for additive rules)

For an affine rule, state map `x -> A x + B u`, output `C x` with
`C = [e_0; e_{w-1}]`.  A linear coarse-graining is a surjection
`P: GF(2)^w -> GF(2)^k` with kernel `K`; it induces a linear coarse
transducer iff `P A` factors through `P`, i.e.
`rowspace(P A) subset rowspace(P)` (`ker P subset ker(P A)`), with
`M P = P A`; the coarse output rows are a basis of
`rowspace(P) ∩ rowspace(C)` expressed in coarse coordinates.  Persistent
observability rank is `r = dim span{C, CA, ...} = dim O_micro`; minimal state
count is `2^r`.

**Exact conditions.**

- `descends  <=>  rowspace(P) subset O_micro` (every coarse state coordinate
  is a function of the micro observable behavior);
- `reflecting  <=>  r_coarse == r_micro` (coarse behavior separates no more
  and no fewer states than micro behavior);
- `commutes  <=>  descends and r_coarse == r_micro` (and then
  `r_coarse = r_micro` with `M(T_pi) ~= CG(M(T))`);
- always `r_coarse <= r_micro` after lumpability.

**Persistent observability rank across widths.**  For all 16 affine rules at
`w = 3,4,5` (and cross-checked `w = 2..5` against brute-force minimization,
64 checks, 0 failures):

- the 12 affine rules with `(a,c) != (0,0)` (all rules except 0, 51, 204, 255)
  have `r(w) = w` for `w >= 1`;
- the 4 rules with `a = c = 0` (Rules 0, 51, 204, 255) have
  `r(w) = min(w, 2)`.

**Exhaustive linear scan** (all subspaces `K` of `GF(2)^w`, `w = 3,4,5`, all
16 affine rules): 7312 cases; 2016 lumpable; 248 descends; 1768 not descends
(1756 with `0 < dim K < w`); 128 reflecting; 48 commutes (12 with nontrivial
kernel); 1888 strict reductions; **0 violations** of `r_coarse <= r_micro`.

Consequences (proved, exact):

1. For the 12 full-rank rules (`r_micro = w`), `descends` is automatic
   (`rowspace(P) subset GF(2)^w`), and any nonzero kernel forces
   `r_coarse < w = r_micro` (coarse observability drops by at least the
   kernel dimension unless the kernel lies in the unobservable space, which
   is `{0}`).  Hence **no nontrivial linear coarse-graining commutes** with
   minimization for these 12 rules; the only commuting case is `K = {0}`
   (identity coarse-graining).  Exact witness (Rule 90, `w = 3`,
   `K = span{101}` = `[0,5]`): lumpable, `r_micro = 3`, `r_coarse = 1`,
   `descends = true`, `reflecting = false`.
2. For the rank-deficient family `a = c = 0` (Rules 0, 51, 204, 255),
   nontrivial commuting kernels exist exactly when `rowspace(P) = O_micro`
   (the coarse-graining is the minimal-quotient map itself).  Exact witness:
   Rule 0, `w = 3`, `K = span{010} = {0,2}`: `r_micro = r_coarse = 2`,
   `coarse_bits = 2`, `descends = reflecting = true`; and `K = span{001}`
   (`{0,1}`) is lumpable but `descends = false` (reads an unobservable
   interior coordinate).

This is a clean collapse/negative result: for additive block transducers with
full persistent observability, coarse-graining and minimization commute only
trivially; for the rank-deficient family the only commuting coarse-grainings
are the minimal-quotient maps themselves.

---

## 5. Scale geometry: Frobenius self-similarity, distance distortion, speed

### 5.1 Block-scale `2^k` decimation (proved)

For an affine rule `L = a S^{-1} + b I + c S^{+1}`, Frobenius gives
`L^{2^k} = a S^{-2^k} + b I + c S^{+2^k}` as an operator identity over GF(2)
(offset identity `S_T = {d*2^k : d in S_1}` for `T = 2^k`).  Exact check on a
ring of width `N = 17` (offsets `±16` distinct from `0 mod 17`), all 16
affine rules, `k = 0..4`: 80 rule-k checks (1360 basis evaluations), **0
failures**.  Consequence: sampling a ring of width `N` divisible by `2^k` at
every `2^k`-th site and every `2^k`-th time step gives the **same local rule**
`(a,b,c)` on the decimated ring of size `N/2^k` — exact spacetime
self-similarity of additive rules.  The affine constant `e` accumulates
separately and is not part of the linear geometry claim.

**Ring-wrap caveat (proved, exact witness).**  On a ring with `N <= 2^k` the
three offsets collide modulo `N`: for `N = 8, k = 3 (T = 8)`, offsets
`{-8,0,8} mod 8 = {0}` all coincide.  The operator identity still holds with
`L^8 = (a+b+c mod 2) I`: Rule 90 (`a+b+c = 0`) becomes the zero map and Rule
150/204 (`= 1`) the identity on the whole ring.  Thus the decimation claim
must be stated on the quotient ring `N/2^k`, not on a fixed microscopic ring
smaller than `2^k`; boundary/wrap effects genuinely distort scale geometry.

### 5.2 Distance distortion under coarse-graining (proved + exact check)

Block map `i -> floor(i/b)` on `0..N-1` with micro metric `|i-j|` and coarse
metric `|I-J|`:

- additive deviation `|b*|I-J| - |i-j|| <= b-1` (attained; exact check
  `N=8`, `b=1,2,4`: max deviations 0, 1, 3; block collisions 0, 8, 24);
- micro/coarse ratio is unbounded when two sites fall in the same block
  (`|I-J| = 0`); within distinct blocks the maximum observed ratio at `N=8`
  is `2b-1` (3 for `b=2`, 7 for `b=4`), attained by the two end sites of
  adjacent blocks.

### 5.3 Effective cone radius (proved + exact check)

For structural radius-one cones, the maximum coarse block displacement per
micro time `tau` is `ceil(tau/b)` (exact table for `b,tau in {1,2,4,8}`, 0
formula failures).  In particular, aligned spacetime rescaling
`b = tau = 2^k` preserves the coarse cone radius `1` (speed 1), whereas
spatial-only coarse-graining (`b > tau`) shrinks the cone to `ceil(tau/b)`
and time-only coarse-graining (`tau > b`) increases it.  Distortion and cone
radius are geometric statements about the declared line/block metric; they
are not claims about tensor rank or physical signal speed.

---

## 6. Natural subsystem boundaries: interior cuts

Two exact, deliberately distinct notions of "equivalent induced boundary
behavior" of an interior cut `k in {1..w-1}` are computed.

### 6.1 Local horizon-`T` induced boundary behavior (primary)

A cut `k` between cells `k-1` and `k` is observed through the two adjacent
cell streams over times `t = 0..T` (plus boundary events in their backward
cones).  Align the two cells at offsets `0, 1` relative to cell `k-1`.
The **aligned dependency pattern** is
`(init offsets, left-boundary event times, right-boundary event times)`.
Two cuts are **translation-equivalent** iff these patterns are identical and
**dihedrally equivalent** iff one pattern equals the mirror of the other
(`d -> 1-d`, swap left/right labels).  For affine rules the pattern is exact
GF(2) dependence; for all rules it is also computed structurally.

Exact results (all 256 rules, `w in {4,5}`, `T in {1,2}`):

| config | rules all cuts translation-eq. | all cuts distinct | with bulk cuts | bulk not single class | translation vs dihedral differ | exact vs structural differ (affine) |
|---|---|---|---|---|---|---|
| w4,T1 | 4 | 228 | 256 | 0 | 228 | 0 |
| w4,T2 | 4 | 252 | 28 | 0 | 228 | 0 |
| w5,T1 | 4 | 0 | 256 | 0 | 228 | 0 |
| w5,T2 | 4 | 228 | 28 | 0 | 228 | 0 |

**Bulk-class theorem (proved by pattern computation).**  A cut is *bulk* if
its backward cone contains no outer-boundary event.  All bulk cuts have the
same aligned pattern `(offsets in [-T, T+1]`, no boundary events) and form a
single translation class (0 failures across all scans).  Hence for radius-one
CA the bulk cuts at horizon `T` are exactly those at distance `> T` (in the
appropriate structural/observable sense) from both outer boundaries, and they
all induce the same finite-horizon boundary behavior as the infinite line.
Exact witnesses:

- Rule 90, `w=5`, `T=1`: translation classes `[[1],[2,3],[4]]` (bulk `[2,3]`);
  `T=2`: `[[1],[2],[3],[4]]`, bulk empty.  Dihedral classes (`T=1` and `T=2`):
  `[[1,4],[2,3]]` — reflection-symmetric rule makes mirror-image cuts
  equivalent up to reflection even when boundary exposure differs.
- Rule 102 (`c XOR h`, `a=0`), `w=5`, `T=2`: translation classes
  `[[1,2],[3],[4]]`: left boundary never enters, so cuts 1 and 2 remain
  identical bulk patterns; dihedral classes equal the translation classes
  (`102` is not isomorphic to its mirror `60`).
- Rule 170 (`h`), `w=5`, `T=1`: `[[1,2,3],[4]]` (only the right boundary is
  live; bulk `[1,2,3]`).
- Rule 0 / 204 / 255: all cuts translation-equivalent for `w=4,5`, `T=1,2`
  (constant/identity dynamics make the horizon pattern independent of `k`).

The affine exact-vs-structural comparison is 0 differences: although
interior cancellations shrink site cones, the union over the two cut streams
and times `0..T` still exposes the same boundary events.

### 6.2 Persistent sub-block minimal transducer isomorphism (secondary)

For cut `k` in a block of width `w`, the left sub-block is `T_R(k)` and the
right sub-block is `T_R(w-k)`.  Two cuts are equivalent iff both their left
and right persistent minimal Moore machines are isomorphic (exact
isomorphism test; output and input labels fixed, state permutation allowed).
For all 256 rules, `w in {4,5}`:

- only 4 rules (0, 51, 204, 255; the `a=c=0` family) have any two distinct
  cuts equivalent; at `w=5` cuts `2` and `3` are equivalent (their sub-block
  minimal quotient has `2` states at width 1 and `4` states for all widths
  `>= 2`: `T_R(2) ~= T_R(3) ~= T_R(4)`);
- all other 252 rules have all interior cuts distinct at `w=4,5` (e.g.
  Rule 102 has sub-block minimal state counts `2, 4, 8, 16` for widths
  `1..4`; Rule 90 likewise `2, 4, 8, 16`).  Rule 60 (the spatial mirror of 102) is not
  isomorphic to Rule 102 at width 3 under the exact labeled Moore
  isomorphism test (their edge-output labelings differ).

This is a negative result for generic persistence-based natural boundaries:
for almost all ECA rules no two interior cuts have isomorphic persistent
sub-block boundary behavior at `w <= 5`; the local horizon-`T` notion in
§6.1 is the one that identifies robust bulk cuts.

---

## 7. Claim labels, negative results, and limitations

### Labels

- **proved** (with structural argument in §1–§6): structural cone formulas and
  span; Frobenius additive observable cone and width preservation; coarse-
  graining/minimization monotonicity and commutation criterion; linear
  coarse-graining conditions; Frobenius operator identity; distance/cone
  bounds; bulk-cut pattern identity.
- **independently reproduced** (exact finite verification, not asymptotic):
  all finite scan counts in §1.3, §2, §3.4, §4, §5, §6 (exact checks listed
  in `data/results.json`).
- **conjectural**: none required; no asymptotic claim is made from bounded
  scans.
- **refuted / negative results preserved**:
  - exact additive observable cones strictly smaller than the structural
    light cone at 102 of 272 rule-`T` pairs (`T <= 16`);
  - coarse-graining and minimization do not commute as state-space maps:
    15708 non-descends cases in the `w=3` all-partition scan, 1756 in the
    linear scan;
  - no nontrivial linear coarse-graining commutes for the 12 full-rank affine
    rules;
  - persistent sub-block minimal transducers are pairwise non-isomorphic for
    all 252 non-`a=c=0` rules at `w=4,5`; and
  - ring wrap/offset collision at `N <= 2^k` breaks the naive decimation
    stencil (Rule 90 `N=8,k=3` maps to zero).

### Limitations and strongest objections

1. **Finite caps.** All nonlinear scans cap `w <= 4` (coarse-graining) or
   `w <= 6, T <= 3` (exact Boolean influence).  Bounded exact verification is
   not an asymptotic statement; no exponent or scaling law is claimed.
2. **Persistent vs finite-horizon minimization.** §3–§6 use the persistent
   (all-future-input) behavioral quotient of the block transducer, not the
   finite-horizon quotient of the coordinator additive certificate.  The two
   agree for affine rules only in the limit `r(w,T) -> r(w)`; state counts
   here are therefore not directly comparable to finite-horizon `2^{r(w,T)}`
   state counts.  Both are declared cost vectors and are not conflated.
3. **Boundary and interface convention.** Results are for the open block with
   per-step `(u_L,u_R)` inputs and current-edge-pair output; ring, zero-
   padded infinite line, next-edge output convention, or fixed-background
   initial sets are different models and not claimed.
4. **Coarse-graining class.** Nonlinear scans test all partitions only at
   `w=2` and `w=3` (all 4140 for the 54 merged-quotient rules) and a
   declared natural partition family at `w=4`; they are not exhaustive over
   all partitions at `w >= 4`.  Linear scans are exhaustive over all kernels
   at `w <= 5` for affine rules only.
5. **Cut equivalence is definition-relative.** §6.1 equivalence depends on the
   declared two-cell observation window, alignment, and reflection
   convention; §6.2 depends on exact Moore isomorphism with fixed input/output
   labels.  Different observation conventions (e.g., observing one cell or
   next-step streams) can merge or split classes; no claim of a canonical
   "true" subsystem boundary follows without declaring the interface.
6. **No physical or protocol claim.** Distortion, cone radius, state bits and
   table sizes are geometric/algebraic quantities; no energy, runtime or
   causal-protocol price is inferred.  The linear `r_micro` is an
   observability dimension, not a tensor rank or MPO bond dimension.
7. **Independent replication pending.** This lane's finite counts and
   witnesses await the Round-9 adversarial-replication lane.
