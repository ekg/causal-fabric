# Round 8 lane A4 — additive SLP prediction: boundary and encoding accounting

Owner: lane A4 (`experiments/round8_additive_boundary/`,
`tests/test_round8_additive_boundary.py`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Everything computed here is exact
integer, Boolean or GF(2) arithmetic; no floating point, random sampling,
numerical SVD, wall-clock timing or asymptotic fit is used.  Bounded exhaustive
checks certify only the declared finite boxes; structural statements below are
proved for the stated radius-one GF(2) models.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round8_additive_boundary.run_all
python3 -m pytest -q tests/test_round8_additive_boundary.py
```

Artifacts:

- `core.py` — exact SLP, boundary models, bitmask reference evolution, ring
  polynomial exponentiation, infinite carry DP and term/cell SLP queries, open
  augmented-matrix exponentiation, reflection reduction, canonical dyadic 4x4
  contraction, periodic-row reduction.
- `audit.py` — seven bounded exact audit batteries and minimal-witness
  searches.
- `run_all.py` — deterministic driver; writes `data/results.json` and
  `manifest.json` (results SHA-256, bytes, parameters, source SHA-256).
- `claims.tsv` — claim ledger.
- `data/results.json`, `manifest.json` — exact machine-readable results.
- `tests/test_round8_additive_boundary.py` — deterministic tests, including
  fresh recomputation of key witnesses and committed result/manifest checks.

`run_all` runs in about 3 s, writes **374,526 checks with 0 failures**, and
the committed test module verifies the results/manifest hashes.

## 1. Models, encodings and declared cost units

Elementary CA convention (same as prior rounds):

    f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1.

The 16 affine rules are the 8 additive rules
`{0,60,90,102,150,170,204,240}` and their complements
`{15,51,85,105,153,165,195,255}`.  For the linear part of an affine rule write
`D subset {-1,0,1}` with

    y_i = XOR_{d in D} x_{i-d} (+) E,      p(S) = sum_{d in D} S^d

(`E=0` additive, `E=1` affine constant).  The table is
`0:()`, `60:(0,1)`, `90:(-1,1)`, `102:(-1,0)`, `150:(-1,0,1)`,
`170:(-1,)`, `204:(0,)`, `240:(1,)`.  Bitmask word index 0 is the first tuple
entry; index `i` is cell `i`.

Boundary models are defined separately and are not interchangeable:

1. **`ring`**: finite periodic ring of width `N`; indices modulo `N`.
2. **`infinite`**: infinite line; initial word supported on `[0,N)` and zero
   outside; the local rule is applied at every integer cell.  Affine constants
   create a uniform background outside the initial support; every single cell
   still has a finite causal cone.
3. **`open`**: fixed-zero (absorbing) block `[0,N)`: cells outside the block
   are clamped to zero at **every** time step and only cells `0..N-1` are
   updated.  A query outside the block returns 0 by convention.
4. **`padded_ring(M)` / `padded_open(M)`**: encodings, not new physical
   models: embed the word into width `M >= N` with initial zeros and run the
   ring/open update on width `M`.

Declared cost units (reported separately, never mixed into a scalar):

- SLP node inspections (root-to-leaf visits including terminal leaf) and SLP
  queries;
- GF(2) `4x4` matrix multiplications, row-XOR operations, declared matrix
  memory bits;
- ring polynomial cyclic multiplications, cyclic XOR operations, support size
  and raw unfolded term count `|D|^popcount(T)`;
- open augmented matrix dimension `N+1`, matrix multiplications, row-XOR
  operations;
- direct `T`-step baseline rule evaluations `N*T`;
- binary encoding length `T.bit_length()` and numeric value `T`.

Caps are declared per routine: expansion and cone routines have explicit
`max_len`/`max_cells` caps; SLP enumeration is capped at `g<=6`; boundary
minimal searches use the declared bounded boxes below.  No routine iterates
numeric `T` unless it is the small brute-force reference.

A **minimal witness** is minimal in the declared lexicographic order
`(N, T, [M], rule, word bitmask, target)` over the stated bounded box; no
unbounded backtracking is performed.

## 2. Boundary-model separations (proved + bounded exact)

### 2.1 Ring versus infinite zero-background

Ring and infinite differ even when `N > 2T`, because `N > 2T` only prevents
collisions among the support offsets `[-T,T]` modulo `N`; block boundary
targets can still wrap an in-support cell into the cone.  Exhaustive
`N<=4,T<=4` over all affine rules and all words/targets in `[0,N)` gives 1,584
mismatches.  Minimal witnesses in the declared order:

| class | N | T | rule | word | target | ring | infinite |
|---|---:|---:|---:|---|---:|---:|---:|
| all affine | 1 | 1 | 15 | [1] | 0 | 0 | 1 |
| additive | 1 | 1 | 60 | [1] | 0 | 0 | 1 |

On the box `N<=5, T<=3` restricted to `N > 2T`, there are 960 mismatches
(minimal all-affine `N=3,T=1,rule=15,word=[0,0,1],target=0`: ring 0 vs
infinite 1; additive `rule=60`: ring 1 vs infinite 0).  With the additional
cone-inside condition `T <= i <= N-1-T`, the same box has **0 mismatches**
(`interior_mismatches = 0`).

**Proof sketch.**  On a ring of width `N`, output at `(i,T)` is a GF(2)
combination of initial positions `(i-x) mod N` over support offsets `|x|<=T`
(plus an affine constant).  On the infinite line the same combination reads
zero wherever `i-x` is outside `[0,N)`.  If `[i-T, i+T] subset [0,N-1]`
(equivalently `T <= i <= N-1-T`), no position wraps and both reads coincide.
`N > 2T` alone is insufficient because `i` can be near a block boundary.

At `T=0`, ring and infinite/open already differ outside the block: for
`N=1, word=[1], target=-1`, ring wraps to cell 0 (output 1) while infinite and
open return 0.  Query target domains must therefore be stated with the model.

### 2.2 Open fixed-zero block versus infinite zero-background

For all affine rules over all words and block targets in the exhaustive box
`N<=4,T<=4`, there are 960 open/infinite mismatches.  Minimal witnesses:

| class | N | T | rule | word | target | open | infinite |
|---|---:|---:|---:|---|---:|---:|---:|
| all affine | 1 | 2 | 15 | [0] | 0 | 1 | 0 |
| additive | 2 | 2 | 90 | [1,0] | 0 | 1 | 0 |

The complete per-rule first-witness classification in the box is:

| rule | first mismatch (N,T,word,target; open vs infinite) | rule | first mismatch |
|---:|---|---:|---|
| 0 | none | 90 | N=2,T=2,[1,0],0: 1 vs 0 |
| 15 | N=1,T=2,[0],0: 1 vs 0 | 102 | none |
| 51 | none | 105 | N=2,T=2,[0,0],0: 1 vs 0 |
| 60 | none | 150 | N=2,T=2,[1,0],0: 0 vs 1 |
| 85 | N=1,T=2,[0],0: 1 vs 0 | 153 | N=1,T=2,[0],0: 0 vs 1 |
| 165 | N=2,T=2,[0,0],0: 0 vs 1 | 170 | none |
| 195 | N=1,T=2,[0],0: 0 vs 1 | 204 | none |
| 240 | none | 255 | none |

**Proved equality class.**  For linear rules `0, 60, 102, 170, 204, 240` and
for affine rules `51, 255`, the open block and infinite line agree on block
targets for all `N,T,i in [0,N)`:

- `0` (zero) and `204` (identity) are immediate; `51 = not center` and
  `255 = constant 1` depend on no neighbour, so boundary clamping is
  irrelevant for block cells.
- `60` (`y_i = x_i XOR x_{i-1}`) and `240` (`y_i = x_{i-1}`) have rightward
  information flow: output at `i<N` depends only on initial positions
  `j<=i<N`; the infinite line outside left is zero forever (flow cannot enter
  from the left into block cells except through initial left values, which are
  zero), and any nonzero values the infinite line creates to the right of the
  block cannot flow back left.
- `102` (`y_i = x_i XOR x_{i+1}`) and `170` (`y_i = x_{i+1}`) are mirror
  images with leftward flow.

The audit box `N<=5,T<=5` for these six linear rules has 9,288 comparisons and
0 failures.  The affine complements of these one-sided rules differ because
the uniform affine background created outside the block can flow into it
(explicit witnesses in the table); symmetric non-monomial linear rules
`90,150` differ by boundary reflection/wrap of paths (next sections).

### 2.3 Exact open vs infinite structural witness at N=2,T=2

For Rule 90 on an open block `N=2`, let `L` and `R` be the truncated
left/right neighbour shifts:

    L = [[0,0],[1,0]],  R = [[0,1],[0,0]]   (row-mask convention: rows [0,1] and [2,0])
    LR = [[0,0],[0,1]], RL = [[1,0],[0,0]]
    LR + RL = I_2,     L^2 = R^2 = 0
    (L+R)^2 = I_2  !=  L^2 + R^2 = 0.

Thus the open Rule 90 evolution at `N=2` is the swap/identity at `T=2` on
every row (open `word=[1,0]` gives cell 0=1), while the infinite-line formula
uses `L^2+R^2=0` (gives 0).  This exact matrix table is stored under
`ring_wrap_and_cancellation.truncated_shift_noncommutation`.

## 3. Padding encodings (refuted claims and a positive sufficiency theorem)

### 3.1 Next-power-of-two dyadic ring padding is not semantics-preserving

Padding the word to `M = next_power_of_two(N)` and running a dyadic ring of
width `M` gives a different model.  Exhaustive boxes `N=2..6, T<=3` (only
`N=3,5,6` have `M>N`; all affine rules and all words/targets in `[0,N)`):

| comparison | mismatches | first all-affine witness | first additive witness |
|---|---:|---|---|
| padded ring M vs ring N | 4,856 | N=3,M=4,T=1,rule=15,mask=4,target=0; padded 1 vs ring 0 | rule=60 mask=4; padded 0 vs ring 1 |
| padded ring M vs infinite | 688 | N=3,M=4,T=2,rule=15,mask=4,target=0; padded 1 vs infinite 0 | rule=60 mask=4; padded 1 vs infinite 0 |
| padded ring M vs open | 2,336 | N=3,M=4,T=2,rule=15,mask=0,target=0; padded 0 vs open 1 | rule=60 mask=4; padded 1 vs open 0 |
| padded open M vs open | 1,056 | N=3,M=4,T=2,rule=85,mask=0,target=2; padded_open 0 vs open 1 | rule=90 mask=4,target=2; padded_open 0 vs open 1 |

### 3.2 Sufficiency of M >= N + T for padded ring == infinite

**Theorem (proved).**  Let a word be supported on `[0,N)` and initially zero on
`N..M-1`; let `M >= N+T` and query targets `i in [0,N)` at time `T`.  For every
affine radius-one rule, the ring-M output equals the infinite-line
zero-background output at `(i,T)`.

**Proof.**  For a linear rule, the output at `(i,T)` is a GF(2) combination
of initial positions `j = (i-x) mod M` over support offsets `|x|<=T`
(`x` is in the support of `p(S)^T`; every such `x` lies in `[-T,T]`).  The
infinite line reads `x0[i-x]` if `i-x in [0,N)` and 0 otherwise.  Since
`i-x in [-T, N-1+T]`, a shifted copy of `[0,N)` modulo `M` could be hit only
if `M <= N-1+T` (positive shift) or `-M+N-1 >= -T` (negative shift, i.e.
`M <= N-1+T`).  Thus `M >= N+T` excludes all noncentral shifted copies, and
the two reads agree term by term.  For affine rules the linear part is
handled identically and both ring and infinite line add the same uniform
affine constant `s_T(D)` (Section 4); alternatively the local dependency cone
does not cross the padded boundary.  ∎

Exhaustive check: `N<=4, T<=4, M in {N+T, N+T+1}`, all 16 affine rules, all
words, targets in `[0,N)`: **15,680 checks, 0 failures**.

The condition is sufficient, not necessary for individual instances.  It is
violated by explicit counterexamples: minimal with `N < M < N+T` is
`N=2,T=2,M=3,Rule 15,mask=2,word=[0,1],target=0` (padded 1 vs infinite 0;
additive Rule 60 mask=2 same values).  Note that `M=N` (no padding) already
fails at `T=1`.

### 3.3 Initial zero padding does not implement fixed-zero boundary

For open blocks, padding cells are **not clamped** to zero at later times.
A boundary-adjacent padding cell can become nonzero at `t=1` (e.g. Rule 90
from the block edge) and feed back into the block at `t=2`, unlike the
fixed-zero block where that cell is always zero.

- Minimal arbitrary padding: `N=2, M=3, T=2`, Rule 85, mask=0 (word [0,0]),
  target=1: padded_open=0 vs open=1; additive Rule 90 mask=2 (word [0,1]),
  target=1: padded_open=0 vs open=1.
- Minimal next-power padding: `N=3, M=4, T=2` as in the table above.

## 4. Frobenius factorization, truncation, and why open fails

For additive rules over GF(2), Frobenius gives

    p(S)^{2^j} = p(S^{2^j}),     p(S)^T = product_{j: bit_j(T)=1} p(S^{2^j}).

On the ring (`S^N=1`) and on the infinite line (bilateral shifts commute), the
offsets of `p(S)^T` are well defined and exact; replacing out-of-range initial
positions by zero is valid for the infinite zero-background model.  For the
fixed-zero **open** block, the truncated shift operators `L,R` do not commute
(`LR != RL`, Section 2.3), so

    (L+R)^{2^k} != L^{2^k} + R^{2^k}

and `p(S)^T` is not given by dropping out-of-range final offsets.  Minimal
counterexample: `N=2, T=2`, Rule 90, `word=[1,0]`, target 0: open = 1 while
naive truncation (infinite formula) = 0.  Exhaustive box `N<=8,T<=6` in prior
Round-7 audit counted 4,602 such mismatches; this lane independently
certifies the structural matrix reason and the minimal witness.  The exact
open fallback is the `(N+1)x(N+1)` augmented matrix of Section 6/8.

## 5. Affine constant accumulation: ring/infinite versus open

For an affine rule with linear part `D` and constant `E=1`, let
`m = |D| mod 2`.  On a ring (or infinite line with uniform all-ones background
`U`), `p(S)U = m U` and therefore

    x_T = p(S)^T x_0 + s_T(D) U,
    s_T(D) = 0                  if T=0,
             1                  if m=0 and T>=1,
             T mod 2            if m=1.

This is exact on ring/infinite: exhaustive check `N<=4,T<=4`, all 16 affine
rules, all words, ring and infinite targets (`-1..N`): **20,480 checks,
0 failures**.

On the **open** block `p(S)` is not circulant; the all-ones block vector is
not mapped uniformly at the boundary, and outside the block is clamped to
zero.  Therefore the uniform `s_T(D)` formula fails.  Exhaustive box
`N<=4,T<=4` records 872 mismatches.  Minimal witness:
`N=1,T=2,Rule 15,word=[0],target=0`: open affine = 1, while
open-linear(240) xor `s_2(D={1})=0` gives 0.  First failures among `E=1`
rules in the box:

| rule | first failure (N,T,word,target; open vs linear^s_T) |
|---:|---|
| 15 | N=1,T=2,[0],0: 1 vs 0 |
| 85 | N=1,T=2,[0],0: 1 vs 0 |
| 105 | N=2,T=2,[0,0],0: 1 vs 0 |
| 153 | N=1,T=2,[0],0: 0 vs 1 |
| 165 | N=2,T=2,[0,0],0: 0 vs 1 |
| 195 | N=1,T=2,[0],0: 0 vs 1 |

Rules 51 (`not center`) and 255 (`constant 1`) do not fail inside the block;
their update depends on no neighbours, so open and infinite agree on block
targets (Section 2.2).

## 6. Reflection reduction for open symmetric blocks (exact structure)

Define `Ext(w)` on a ring of width `M = 2N+2` by

    Ext(w) = [w_0,...,w_{N-1}, 0, w_{N-1},...,w_0, 0]

(bits `0..N-1 = w`, `N = 0`, `N+1..2N = reverse(w)`, `2N+1 = 0`).

**Theorem (proved).**  If the linear offset set `D` is symmetric under
negation (`D = -D`, i.e. `{-1 in D} = {1 in D}`; rules 0,90,150,204), then

    Ext(A_N x) = A_M Ext(x)

where `A_N` is the fixed-zero open linear update and `A_M` is the ring-M
update; hence open evolution on block cells equals ring-M evolution of
`Ext(w)` at all `T`.  For affine symmetric-stencil rules (`linear part in
{0,90,150,204}`, `E` arbitrary), the same intertwining holds with the
nonuniform constant injection `Ext(1_N)` (equal to 1 on block and reflected
block, 0 at the two boundary sites), not with the uniform all-ones vector.

**Proof.**  Inside the block, each local neighbourhood agrees with the open
block.  At boundary site `N`, the ring update is
`(1[-1 in D] + 1[1 in D]) * x_{N-1} = 0` exactly when `D=-D` (and similarly
at `2N+1` for `x_0`); the two zero sites are fixed.  Linearity gives the
induction over `T`.  For affine rules, local block cells receive constant `1`
while boundary sites must stay 0, which is precisely injection `Ext(1_N)`.
∎

Evidence:

- linear symmetric rules 0,90,150,204: all words `N<=5`, `T<=5`: 6,192
  checks, 0 failures;
- affine injection for all 8 symmetric-stencil affine rules: all words
  `N<=5`, `T<=4`: 10,320 checks, 0 failures;
- reflected SLP construction `[w,0,rev(w),0]` (O(g) nodes via recursive
  reversal) and exact ring-polynomial query on it: all words `N<=5`, target
  checks `T<=5`: 5,222 checks, 0 failures;
- asymmetric reflection failure is explicit: 1,052 mismatches in the
  `N<=4,T=1..5` box.  First failures at `N=1,T=2,mask=1,target=0`: Rules
  15,60,85,102,153,195 give reflected 0 vs open 1; Rules 170,240 give
  reflected 1 vs open 0.  Rules 0,51,90,105,150,165,204,255 have no failures
  in the box (symmetric-stencil rules plus no-neighbour rules).

The reflected SLP gives an exact binary-T open algorithm for symmetric linear
rules via the ring polynomial exponentiation; the general open algorithm for
all affine rules is the augmented matrix in Section 8.

## 7. Ring wrap/cancellation, nilpotence and non-dyadic widths

Exact ring support is computed by `p(S)^T mod (S^N-1)` via GF(2) polynomial
exponentiation (`ring_poly_power`).  It handles arbitrary `N`, including
non-powers of two, and binary `T`; query cost is `O(N^2 log T)` bit operations
plus `O(g * |support|)` SLP visits (and `O(|support|)` XOR operations).  The
map is verified against brute evolution for all additive rules, `N=1..8`,
`T=0..8`, all rows (36,720 checks) and structured rows `N=9..12`, `T<=20`
(1,760 checks), 0 failures.

### 7.1 Wrap and cancellation witnesses

- `N=1,T=1`: Rules 60/90/102 have empty support from 2 raw terms; Rule 150
  has support `{0}` from 3 raw terms.
- `N=2,T=1`: Rule 90 has empty support from 2 raw terms (the two neighbours
  alias at the same ring cell and cancel); Rule 150 has support `{0}` from 3
  raw terms.
- Non-dyadic wrap cancellation: `N=3,T=3`, Rule 60 has support `[1,2]` from
  4 raw unfolded terms.  Exact support tables for `N in {1,2,3,4,5,8,12}` and
  `T=0..12` are stored in `results.json`.

Support size tables (`T=0..12`) for `N=8`:

| rule | support sizes `|p(S)^T|` for T=0..12 |
|---:|---|
| 0 | 1,0,0,0,0,0,0,0,0,0,0,0,0 |
| 60 | 1,2,2,4,2,4,4,8,0,0,0,0,0 |
| 90 | 1,2,2,4,0,0,0,0,0,0,0,0,0 |
| 102 | 1,2,2,4,2,4,4,8,0,0,0,0,0 |
| 150 | 1,3,3,5,1,3,3,5,1,3,3,5,1 |
| 170,204,240 | all 1 (shift/identity) |

(The exact `N=8` table is in `results.json`; entries above are the verified
values; `N=8,T=8` collisions give zero for 60/90/102 and identity for
150/170/204/240, matching prior Round-7B work.)

### 7.2 Nilpotence and dyadic formulas

Nilpotence index (first `T>=1` with zero map; `None` if not nilpotent; exact
by testing `T=1..N`, since an `N x N` nilpotent matrix has index at most `N`):

| rule | N=1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 16 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 60 | 1 | 2 | - | 4 | - | - | - | 8 | - | - | - | - | 16 |
| 90 | 1 | 1 | - | 2 | - | - | - | 4 | - | - | - | - | 8 |
| 102 | 1 | 2 | - | 4 | - | - | - | 8 | - | - | - | - | 16 |
| 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 150,170,204,240 | - | - | - | - | - | - | - | - | - | - | - | - | - |

Dyadic specific claims verified for `N in {1,2,4,8,16}`:

- Rule 90 nilpotency index `max(1,N/2)` (1,1,2,4,8);
- Rule 102 nilpotency index `N`;
- Rule 150 period `1` at `N=2`, `N/2` for `N=4,8,16`, verified by exact
  support equality across `T=0..2N`.

**High-bit shortcut.**  For `N=2^H`, `S^{2^H}=1` in
`GF(2)[S]/(S^N-1)`, so for any set bit `j>=H`,
`p(S)^{2^j}=p(S^{2^j})=p(1)=|D| mod 2`: even-`|D|` maps vanish once `T` has a
bit `>=H`, odd-`|D|` maps drop those high bits.  Verified for H=0..4 all
additive rules.  It fails for non-dyadic `N`: minimal counterexample
`N=3, T=4, Rule 60` (`|D|=2`, `ceil_log2(3)=2`, high bit set) has support
`[0,1]` (nonzero), while the shortcut predicts zero.

Non-dyadic ring behaviors differ sharply from dyadic formulas:

- Rule 90 at `N=3, T=2` has support `[1,2]` (nonzero), so `T>=N/2` does not
  imply zero map; concrete `word=[1,0,0],target=1` gives ring 1, infinite 0,
  padded ring N=4 0.
- Rule 150 at `N=3` has `p = 1+S+S^2` and `p^2=p`; it is idempotent from
  `T=1` (support `[0,1,2]` for `T=1,2,3`), not identity with period `N/2`.
- Nilpotence table shows non-dyadic even widths e.g. `N=6` are not nilpotent
  for Rule 90 despite `N` being even.

## 8. Binary T versus unary T: exact huge-T algorithms

### 8.1 Exact algorithms and scope

| model | exact algorithm | cost (declared) | input restriction |
|---|---|---|---|
| ring, all `N`, arbitrary SLP | `predict_ring_slp`: cyclic polynomial exponentiation + SLP queries | `O(N^2 log T)` bit ops + `O(g*|support|)` visits; support `<=N` | none (`N` may be exponential in `g`; exact but not polylog in `N`) |
| infinite, arbitrary SLP | `predict_infinite_slp_terms` (Frobenius terms) or `predict_infinite_slp_cells` (carry DP per initial cell) | terms `O(g*|support in range|)`, `|support|<=|D|^popcount(T)`; cells `O(log T * min(N,2T+1))` bounded | explicit caps; not polylog for wide dense-support T |
| open, all `N`, arbitrary SLP | `predict_open_matrix_slp`: `(N+1)x(N+1)` augmented matrix power | `O(N^3 log T)` row ops + `O(N g)` SLP visits (row nonzero positions) | none (polynomial in `N`, not polylog in `N`) |
| ring/infinite, canonical dyadic SLP | `predict_dyadic`: 4x4 GF(2) matrix contraction | `O(g + H + log T)` 4x4 ops, `O(g + H)` memory | root `N=2^H`, every cat splits equal powers of two; ring/infinite only |
| ring, known period `p|N` | `periodic_row_formula`: `(p+1)x(p+1)` augmented matrix power | `O(p^3 log T)` bit ops | row must be `p`-periodic with `p|N` |
| open, symmetric linear/affine-stencil, arbitrary SLP | reflection `Ext(w)` + ring polynomial/matrix | ring width `2N+2`, `O(N^2 log T)` + `O(g*|support|)` | `D=-D` (linear) or symmetric linear part with `Ext(1_N)` injection |

### 8.2 Huge-T evidence (exact integers)

Ring polynomial exponentiation vs direct orbit reduction for all additive
rules, `N=1..5`, `T in {2^20, 2^20-1, 2^20+1, 2^64-1}`, all rows:
**1,984 checks, 0 failures**.

Infinite carry DP vs independent closed forms for Rules `0,60,90,102,170,204,
240` at 64/70/80-bit times: **261 checks, 0 failures**.

Canonical dyadic contraction vs exact coefficient formulas at huge sizes:

| H | rule | T bits | nodes | node evals | matrix mults | declared memory bits | checks | failures |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 60/90/150/170 | 31 | 65 | 65 | 126 | 3,136 | 10 each | 0 |
| 64 | 90/150 | 61 | 129 | 129 | 254 | 6,208 | 10 each | 0 |
| 128 | 90/150 | 120 | 257 | 257 | 510 | 12,352 | 10 each | 0 |

Open augmented matrix vs direct orbit reduction for all 16 affine rules,
`N=1..4`, same huge times: **1,920 checks, 0 failures**.  Open matrix vs SLP
queries for balanced/left-fold grammars `N in {3,4,5,8}`: **3,840 checks,
0 failures**.

Operation-count comparison (exact integers stored in
`encoding_operation_rows`):

| model | N | rule | T | binary bits | direct `N*T` rule evals | fast ops |
|---|---:|---:|---:|---:|---:|---|
| ring | 4 | 90 | 2^20 | 21 | 4,194,304 | 21 polynomial mults, 3 cyclic XORs, support 0 |
| ring | 6 | 150 | 2^20-1 | 20 | 6,291,450 | 39 polynomial mults, 115 cyclic XORs, support 3 |
| ring | 7 | 60 | 2^64 | 65 | 129,127,208,515,966,861,312 | 65 polynomial mults, 129 cyclic XORs, support 2 |
| open | 4 | 90 | 2^20 | 21 | 4,194,304 | 21 matrix mults, 145 row XORs, matrix bits 25 |
| open | 6 | 60 | 2^64 | 65 | 110,680,464,442,257,309,696 | 65 matrix mults, 466 row XORs, matrix bits 49 |

Direct `T` iteration is polynomial in unary input length `T` but exponential
in binary input length; the fast algorithms above are exact and use only
`O(log T)` iterations.  No asymptotic exponent is fitted from these tables.

### 8.3 Explicit term-enumeration scaling (binary vs unary contrast)

On a wide ring `N=4*2^L > 2T` for Rule 90 at `T=2^L-1` (L=1..10), exact
support size is `2^L = T+1` with no cancellation, while the binary encoding
length is only `L`; at L=10, support is 1024 for a 10-bit `T`.  At `T=2^L`
(single set bit) support is 2.  Thus explicit Frobenius term enumeration is
exponential in `log T` even without ring collisions; cyclic polynomial
exponentiation is still exact and fast in `log T` for fixed small `N`, but
its support can be `Theta(N)` and it is not a polylog-in-`N` SLP algorithm in
general.

## 9. General SLP versus canonical dyadic

### 9.1 Canonical dyadic 4x4 contraction

`predict_dyadic` implements the exact 4-state (borrow, carry) automaton:

- states `(b,c)` with `b in {0,1}`, `c in {-1,0}`;
- for each low bit `r<H`, transition matrices `A_r^{j_r}` for target bit,
  time bit and position bit `j_r`, with GF(2) cancellation of multiple digits
  reaching the same state;
- for a canonical dyadic grammar node of height `h`: terminal `M = bit * I_4`;
  cat node `M = M_left A_{h-1}^0 + M_right A_{h-1}^1`; root scalar is
  `e_start^T M_root accept`;
- ring accept is all four states with the dyadic high-bit factor; infinite
  accept folds the high bits above `H` with final carry `c=-sign(x)`.

Validated exhaustively for all 16 affine rules:

- small: `H=0..2` all words plus 4 sampled `N=8` words, `T in
  {0,1,2,3,5,6,9,17}`, ring all cells and infinite targets: **38,400 checks,
  0 failures**;
- huge: 80 checks at H=32,64,128 vs exact coefficient formulas (table in
  Section 8.2), 0 failures.

Rejection checks (8 checks, 0 failures): non-dyadic root length (`N=3,5,6,7`
balanced) raises `ValueError`, non-canonical left-fold on `N=4` raises
`ValueError`, `model="open"` raises `ModelError`, non-affine rules 30/110/1
raise `NotAffineRuleError`.

### 9.2 Canonical dyadic grammar can be larger than an arbitrary SLP

Exhaustive enumeration of the same declared canonical reachable hash-consed
binary SLP class as Round 7B up to `g=6` gives counts

| g | 1 | 2 | 3 | 4 | 5 | 6 | total |
|---:|---:|---:|---:|---:|---:|---:|---:|
| grammars | 2 | 2 | 8 | 44 | 368 | 4,468 | **4,892** |

For every word of length 8 representable with `g<=6`, compare the minimum
`g` against the size of the canonical dyadic hash-consed grammar of the same
word:

- `N=4`: no gaps (all 16 words match).
- `N=8`: **26 words** have an arbitrary SLP with `g<=6` strictly smaller than
  the canonical dyadic grammar.  Minimal witness:
  `word = [1,0,0,1,0,0,0,0]` (mask 9), arbitrary SLP `g=6` with nodes
  `bit0, bit1, cat(0,0), cat(1,2), cat(3,2), cat(3,4)`, versus canonical
  dyadic grammar **8 nodes**.
- Canonical dyadic grammar size distribution for all 256 length-8 words:
  sizes 4:2, 5:2, 6:12, 7:72, 8:144, 9:24.

Thus requiring a canonical dyadic grammar is not a size-neutral re-encoding
of an arbitrary SLP: it can be larger, and for non-dyadic `N` it does not
exist at all (root length must be `2^H`).  In addition, grammar shape affects
cost even when `g` and `N` match: `word=[0,0,0,1]`, `N=4`, balanced and
left-fold both have `g=5`, but depths 3 vs 4 (and max point-query visits 3 vs
4); balanced is canonical dyadic, left-fold is not.

### 9.3 Padding non-dyadic words to canonical dyadic

A non-dyadic word can be embedded in a dyadic grammar by padding zeros to
`M=2^H`, e.g. `N=3, M=4` padded grammar is canonical dyadic.  Exhaustive
checks over `N in {3,5,6,7}`, two words each, all 16 affine rules, `T<=5`:

- infinite model: padded dyadic prediction matches the true infinite
  zero-background prediction (0 failures);
- ring model: padded ring prediction disagrees with the true ring-`N`
  prediction (612 mismatches; first witness `N=3,M=4,rule=15,T=1,target=0`,
  word `[1,0,1]`, padded ring 1 vs ring N 0).

The padded grammar route is sound only for the infinite model (or for a ring
whose true width is the padded width `M`), and building a canonical padded
grammar from an arbitrary SLP is not size-preserving.

## 10. Periodic-row reduction (exact positive non-dyadic fallback)

If the row has known period `p` and `p|N`, the ring-N evolution is exactly the
`p`-cell ring evolution, including the affine constant; the augmented
`(p+1)x(p+1)` GF(2) transition matrix power gives exact binary-T queries in
`O(p^3 log T)` bit operations.  Verified against brute for patterns of length
1..5, all 16 affine rules, `T in {0,1,2,3,5,8,12}` and at huge
`T in {2^20,2^20-1,2^64-1}` for non-dyadic `N` multiples of `p`:
**4,960 checks (3,168 huge), 0 failures**.  The period must be known and
divide `N`; this does not solve arbitrary-SLP period detection.

## 11. Verification totals and negative results

All exact batteries have `failures == 0`:

| battery | checks | failures |
|---|---:|---:|
| `rule_and_affine_accumulation` | 25,643 | 0 |
| `boundary_separations` | 209,628 | 0 |
| `reflection_and_open_algorithms` | 47,982 | 0 |
| `ring_wrap_and_cancellation` | 38,800 | 0 |
| `time_encoding` | 2,355 | 0 |
| `periodic_reduction` | 4,960 | 0 |
| `dyadic_scope_and_grammar_shapes` | 45,158 | 0 |
| **total** | **374,526** | **0** |

Negative results / scope limits preserved:

1. **No arbitrary-SLP polylog theorem.**  Ring polynomial exponentiation is
   `O(N^2 log T)` and its support can be `Theta(N)`; infinite term enumeration
   is exponential in `popcount(T)`; open augmented matrix is `O(N^3 log T)`;
   canonical dyadic contraction needs canonical dyadic input and ring/infinite
   translation invariance.  No lower bound is claimed.
2. **Boundary model cannot be inferred from words like "zero-padded".**
   Ring, infinite zero-background, fixed-zero open, padded ring and padded
   open are five distinct semantics; explicit minimal witnesses separate all
   pairs except the proved equivalence classes (one-sided linear rules and
   padding `M>=N+T` for ring vs infinite).
3. **Padding to next power of two is not a semantics-preserving dyadic
   reduction** for ring-N, infinite, or open models; only the infinite model
   (with the padded word represented canonically) or a padded-ring model of
   width `M` is computed.
4. **Canonical dyadic size can exceed arbitrary SLP size** at `N=8` (bounded
   `g<=6` enumeration); no conversion of arbitrary SLP to canonical dyadic
   with polynomial size overhead is proved or implemented.
5. **Non-dyadic ring formulas fail** (Rule 90 nilpotence, Rule 150 period,
   high-bit shortcut); exact polynomial exponentiation remains valid.
6. **Bounded exact checks are not independent replication**; a separate
   adversarial lane is needed.  All witness minimality claims are relative to
   the declared lexicographic order and bounded boxes; structural proofs are
   provided only for the stated radius-one GF(2) statements.

## 12. Strongest objection and next steps

**Strongest objection.**  The lane resolves boundary/encoding accounting and
exact fallbacks but does not resolve the frontier theorem for arbitrary SLP:
for non-dyadic widths, unbalanced grammars, or open boundaries there is no
`poly(g, log N, log T)` algorithm, only exact algorithms polynomial in `N` or
in the enumerated support.  In addition, the canonical dyadic positive path is
strictly narrower than "additive SLP prediction" (canonical grammar, dyadic
root length, ring/infinite model).

**Next steps.**  (a) Feed these boundary constraints to the arbitrary-SLP
algorithm/lower-bound lanes: any hardness reduction must fix a boundary model
(ring vs infinite vs open) and a grammar class, because exact values and
support sets differ.  (b) Investigate whether the reflection extension can be
combined with a dyadic contraction after padding to a power-of-two ring
(starting with `M=2N+2`; the boundary zeros break direct canonical alignment).
(c) Extend exact open algorithms to huge `N` via a boundary-aware digit DP or
prove an obstruction.  (d) Independent adversarial replay of this lane should
prioritize the padding `M>=N+T` condition, reflection affine injection, and
the SLP size-gap enumeration counts.
