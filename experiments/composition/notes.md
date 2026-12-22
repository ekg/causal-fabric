# Lane 8 — Replacement under composition (Experiment D)

Status labels follow the repository protocol (`proved`, `independently reproduced`,
`numerically supported`, `conjectural`, `refuted`). Every numeric table below is
backed by exact integer/rational arithmetic; the committed JSON has the exact
strings. No SVD or floating-point tolerance is used as a certificate.

## 1. Scope, conventions, and exactness

- `seed.py` is unchanged and still passes (`python3 seed.py`).
- All tensor entries are integers. Ranks are exact ranks over Q (Fraction
  Gaussian elimination). Party-cut spectra are certified by the exact Gram
  characteristic polynomial; for a 2x2 Gram matrix this is
  `lambda^2 - trace(G) lambda + det(G)`. No numerical SVD is used.
- Ring states are little-endian bit tuples: cell `i` is bit `i` of the state
  integer. The block uses `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`.
- The basic block for the summary witness is an abstract tripartite boundary
  tensor with three one-bit ports `A,B,C`. Gluing identifies port `C` of the
  block with port `C` of a neighbor block. This is the smallest boundary tensor
  that carries the three-party summary; it is not claimed to be a spatial CA
  rectangle (see risks).
- Finite domains are stated explicitly below. Every exhaustive claim is a
  finite certificate over the listed domain, not a claim about larger sizes.

## 2. Proposed summary and gluing counterexample

### 2.1 Summary definition and `g` where it is defined

For a tripartite block `T` on parties `A,B,C`, define the proposed summary

\[
S(T)=\big((\mathrm{rank}_A,\|T\|_2^2,\chi_A),\;(\mathrm{rank}_B,\|T\|_2^2,\chi_B),\;(\mathrm{rank}_C,\|T\|_2^2,\chi_C)\big),
\]

where `rank_X` is the exact flattening rank for party `X` versus the other two
parties and `chi_X` is the characteristic polynomial of the party-side Gram
matrix (certifying the normalized squared singular spectrum). When the block is
a pure tripartite stabilizer/graph tensor, we additionally include

\[
g=\dim L-\dim(\hat L_A+\hat L_B+\hat L_C),\qquad
e_{ij}=(s_i+s_j-s_k-g)/2,
\]

with `L` the binary stabilizer generator space ignoring phases and `s_i` the
log2 party cut rank.

Calibration graph tensors on the 3-cell ring (six qubits, parties `(x_i,y_i)`):

| rule | party cut ranks | Gram charpoly (all 3 parties) | `g` | `s_i` (bits) |
|---|---|---|---|---|
| 90 | `[4,4,4]` | `[1,-8,24,-32,16]` | 2 | `[2,2,2]` |
| 102 | `[4,4,4]` | `[1,-8,24,-32,16]` | 0 | `[2,2,2]` |
| 170 | `[4,4,4]` | `[1,-8,24,-32,16]` | 0 | `[2,2,2]` |

This reproduces the calibration fact: Rules 90 and 102 have identical party
cut ranks and flat spectra, and `g` separates them when `g` is relevant.
**Scope:** the `g` checker is implemented only for these 3-site, 6-qubit graph
tensors, not for general stabilizer codes.

### 2.2 Minimal SLOCC-separated gluing witness

Search domain: all nonzero integer amplitude vectors in `{0,1,2}^8` for a
tripartite 2x2x2 tensor (ordered by `(000,001,010,011,100,101,110,111)`).
There are `6560` tensors, `745` distinct summaries, and `744` collision
classes. Collision classes by minimum support:
`{1: 2, 2: 15, 3: 50, 4: 128, 5: 172, 6: 221, 7: 114, 8: 42}`.

Within this domain, the minimum pair with equal `S` and **different SLOCC
class** has total support `5+5`, total L1 amplitude `6+6`, maximum amplitude `2`:

- `T1` amplitudes `(0,0,1,1,1,1,0,2)`: SLOCC class **W**, 3-tangle normalized `0`
- `T2` amplitudes `(0,1,1,0,1,0,2,1)`: SLOCC class **GHZ**, 3-tangle normalized `1/2`
- Both have all three exact party cut ranks `2`, norm squared `8`, and Gram
  characteristic polynomial `lambda^2 - 8 lambda + 8` for every party. The
  normalized squared party-cut spectrum is the exact pair
  `(1/2 + sqrt(2)/4, 1/2 - sqrt(2)/4)` (approximately `0.853553, 0.146447`),
  which is not dyadic; therefore neither tensor is a stabilizer state and `g`
  is not defined for them. This is why a SLOCC-separated witness lies outside
  the tripartite stabilizer class where `(s_i,g)` is complete up to local
  Clifford equivalence.

Because `T1` is W-class and `T2` is GHZ-class (all local ranks 2, tangle zero
versus nonzero), no local invertible map relates them; the collision is not
merely a local basis/frame choice on the three parties.

**Explicit gluing tables.** Neighbor `N_parity(C,D,E) = delta_{C, D xor E}`
(even parity support `{000,011,101,110}`). Contract port `C` of `T` with `C`
of the neighbor; the composite has parties `A,B,D,E`.

| composite cut | T1 rank | T1 Gram charpoly | T2 rank | T2 Gram charpoly | same |
|---|---|---|---|---|---|
| A | 2 | `[1,-16,32]` | 2 | `[1,-16,32]` | yes |
| B | 2 | `[1,-16,32]` | 2 | `[1,-16,32]` | yes |
| D | 2 | `[1,-16,48]` | 2 | `[1,-16,48]` | yes |
| E | 2 | `[1,-16,48]` | 2 | `[1,-16,48]` | yes |
| AB | 2 | `[1,-16,32,0,0]` | 2 | `[1,-16,32,0,0]` | yes |
| AD | 3 | `[1,-16,64,-64,0]` | 4 | `[1,-16,56,-64,16]` | **no** |
| AE | 3 | `[1,-16,64,-64,0]` | 4 | `[1,-16,56,-64,16]` | **no** |

Notes: all four single-party cuts and the two-party cut `AB|DE` remain
identical after gluing; the 2-vs-2 cuts `AD|BE` and `AE|BD` separate the blocks
(rank 3 versus 4 and different exact spectra). Thus even the party-cut profile
of the composite is insufficient; a pair-cut summary is needed.

**Boundary-choice control.** Gluing the same blocks to the copy neighbor
`N_copy(C,D,E) = delta_{E,C}` (D free) gives identical ranks and charpolys on
all seven listed cuts. The witness therefore depends explicitly on the neighbor
boundary tensor; a copy/fan-out neighbor does not reveal the difference.

**Minimality label.** Proved by exhaustive exact enumeration in `{0,1,2}^8`
for the equal-summary/different-SLOCC criterion. Smaller summary-collision
pairs with the same SLOCC class were not exhaustively classified for local
unitary equivalence, and the result is not claimed to be minimal over
arbitrary complex amplitudes, higher local dimensions, or four-party boundary
tensors.

### 2.3 A support-4 equal-weight collision is a local-frame artifact

A representative support-4 equal-weight collision (all party ranks 2, non-flat
spectrum) is:

- `F1` amplitudes `(0,1,1,1,1,0,0,0)`, support `{001,010,011,100}`
- `F2` amplitudes `(0,1,1,0,1,0,1,0)`, support `{001,010,100,110}`

Both have party ranks `[2,2,2]`, norm squared `4`, Gram charpoly
`lambda^2 - 4 lambda + 3`, normalized squared spectrum `(3/4, 1/4)` on every
party. Gluing `F1` and `F2` to `N_parity` differs on cuts `D,E,AD,AE` (for
example `D`: `[1,-8,12]` versus `[1,-8,16]`, normalized spectra `(3/4,1/4)`
versus `(1/2,1/2)`), while the copy neighbor again gives identical cuts.

However, this collision is exactly an interface-frame effect. With integer
matrices

\[
A_0=\begin{pmatrix}1&-1\\1&1\end{pmatrix},\quad
A_2=\begin{pmatrix}1&1\\-1&1\end{pmatrix},
\]

applying `A_0` on party `A`, identity on `B`, and `A_2` on party `C` maps `F1`
to `2*F2` exactly. Normalized unitaries `A_0/sqrt(2)` and `A_2/sqrt(2)` map
`F1` to `F2`. If the interface map `A_2^{-T}` is inserted on the neighbor's
`C` port (and `A_0` on external `A`), the glued composite coincides exactly
with the original composite up to the external local map; our rational test
checks this tensor equality exactly. Therefore this smaller collision is
removed once the local interface map is accounted for. It is reported as the
smallest support-4 frame witness, not as a non-frame counterexample.

## 3. Exact coarse-graining on the finite ring domain

### 3.1 Domain and exact condition

- Ring `N=3`, state space all `8` configurations, periodic boundary, all
  elementary rules `0..255`, `k in {1,2}`.
- All `Bell(8)=4140` set partitions `P` of the 8 configurations were tested.
  Proper nontrivial quotients have image size `c in {2,...,7}`; the constant
  partition (`c=1`) is excluded by nonconstancy, and the discrete identity
  partition (`c=8`) is nonconstant but gives no compression and is not counted
  as a proper quotient.
- Retained observables tested separately: global parity `O(x)=x0 xor x1 xor x2`
  and site-0 bit `O(x)=x0`.
- Exact condition checked on all `8` configurations: `P(F^k(x)) = G(P(x))` for
  all `x`, with `G` well defined iff `P` is a congruence of `F^k`; `O` must be
  constant on `P` classes so that a decoder `h` with `O = h o P` exists.

All `256` rules and both `k=1,2` have at least one proper exact quotient
retaining parity; the full per-rule counts are in `data/results.json`.

Selected exact counts (parity observable):

| rule:k | proper exact count | minimum `c` | counts by `c` | quotients cheaper total bits | cheaper state bits |
|---|---|---|---|---|---|
| `90:1` | 59 | 2 | `{2:1,3:7,4:13,5:19,6:13,7:6}` | 21 | 21 |
| `90:2` | 59 | 2 | same | 21 | 21 |
| `45:1` | 9 | 4 | `{4:1,5:3,6:2,7:3}` | 1 | 1 |
| `45:2` | 44 | 2 | `{2:1,3:8,4:13,5:8,6:8,7:6}` | 22 | 22 |
| `30:1` | 11 | 4 | `{4:1,5:3,6:4,7:3}` | 1 | 1 |
| `30:2` | 74 | 3 | `{3:1,4:10,5:28,6:26,7:9}` | 11 | 11 |
| `110:1` | 11 | 4 | same as `30:1` | 1 | 1 |
| `204:1` | 224 | 2 | `{2:1,3:14,4:61,5:86,6:50,7:12}` | 76 | 76 |

For `site0`, Rule 90 has `8` proper exact quotients (minimum `c=4`), while
Rules 30, 45, 110 each have only `1` (minimum `c=7`, not cheaper after
interface maps).

### 3.2 Rule 90 parity quotient and cost accounting

On the `N=3` ring, `P(x)=parity(x)` is the partition
`(0,1,1,0,1,0,0,1)` into even/odd parity classes. For Rule 90, every output
has even parity, so `G=(0,0)` and `h=(0,1)`. Exhaustive check on all 8 states:
`P(F(x)) = 0 = G(P(x))`, and the same holds for `k=2`. This is an exact
coarse-graining with `c=2` classes.

Cost model (table-bit accounting, stated explicitly):
full block table on `2^N=8` states is `N*2^N = 24` bits plus `8` observable bits
(`32` total); a quotient replacement stores `G` (`c*ceil_log2(c)` bits), the
encoder `P` on all full states (`8*ceil_log2(c)` bits), and decoder `h`
(`c` bits). Persistent state bits are `ceil_log2(c)` versus `N=3`.

| `c` | quotient state bits | G bits | P bits | h bits | quotient total bits | full bits | cheaper total? |
|---|---|---|---|---|---|---|---|
| 2 | 1 | 2 | 8 | 2 | 12 | 32 | **yes** |
| 3 | 2 | 6 | 16 | 3 | 25 | 32 | yes |
| 4 | 2 | 8 | 16 | 4 | 28 | 32 | yes |
| 5 | 3 | 15 | 24 | 5 | 44 | 32 | **no** |
| 6 | 3 | 18 | 24 | 6 | 48 | 32 | **no** |
| 7 | 3 | 21 | 24 | 7 | 52 | 32 | **no** |

So a smaller quotient table `G` alone does not imply a cheaper representation:
for `c >= 5`, the encoder/decoder interface tables make the total description
more expensive than storing the full map, and persistent state bits are not
reduced. This is proved exactly for the stated table-bit cost model, not for
arbitrary circuit complexity.

## 4. Interface-aware replacement under composition

A closed-ring quotient does not automatically survive gluing into neighbors.
The open block domain is width `w=3`, height `h=1`: internal state
`x in {0,1}^3` (8 states), exogenous boundary stream `u=(L,R)` at the single
step (4 streams). At time 0 the block outputs its internal endpoint traces
`tL=x0`, `tR=x2`, and after one step the final internal state `y in {0,1}^3`.
Output variants are:

- `traces+final`: `(tL,tR,y)`, the full boundary behavior needed for spatial
  gluing;
- `traces`: `(tL,tR)`;
- `final`: `y` only.

An exact compositional replacement `P` must satisfy, for every internal state
`x` and every boundary stream `u`, both output factorization
`O(x,u)=O'(P(x),u)` and transition congruence
`P(delta_u(x))=G_u(P(x))`. We tested all `4140` partitions (proper `c=2..7`)
for every rule `0..255`.

Selected counts (full counts in `data/results.json`):

| rule | traces+final (count, min c) | traces (count, min c) | final (count, min c) |
|---|---|---|---|
| 0 | 15, 4 | 15, 4 | 4138, 2 |
| 18 | 1, 7 | 1, 7 | 1, 7 |
| 90 | **0, none** | **0, none** | 15, 4 |
| 204 | 0, none | 15, 4 | 0, none |
| 255 | 15, 4 | 15, 4 | 4138, 2 |
| 30 | 0, none | 0, none | 0, none |
| 45 | 0, none | 0, none | 0, none |
| 110 | 0, none | 0, none | 0, none |

Across all 256 rules, `42` rules have a proper input-aware quotient for
`traces+final`, `54` for `traces`, and `164` for `final` only. Minimum image
sizes among rules that have one are `{4,7}` for `traces+final`, `{4,6,7}` for
`traces`, and `{2,4,5,6,7}` for `final`.

**Rule 90 interface obstruction.** The closed-ring `c=2` parity quotient does
not survive gluing: Rule 90 has zero nontrivial input-aware quotients for
`traces+final` and for `traces`. Explicit failure: `x=000` and `x=110`
(little-endian bits `(0,1,1)`) both have parity `0`, but with boundary stream
`u=(0,0)` their endpoint traces differ (`tR=0` versus `tR=1`; final states also
differ). Thus no function of parity alone can produce the boundary trace. The
cheaper 1-bit representation is not cheaper after accounting for the interface:
the interface-aware exact replacement must retain all 3 state bits (no
nontrivial quotient). If the final interior is not returned and only final-state
behavior is required (`final` variant), Rule 90 has 15 nontrivial quotients with
minimum `c=4`; that is a different boundary task and still does not recover the
`c=2` parity quotient.

This separates static closed-domain quotient cost from compositional cost:
the closed `12`-bit vs `32`-bit saving is real on the isolated ring domain, but
the replacement is invalid once neighbor traces are part of the interface.

## 5. Exact, distributional, and approximate claims

The three notions are kept separate:

- **Exact** `P F^k = G P` on every configuration in the finite domain.
- **Distributional** equality of the retained observable distribution under a
  stated input law at horizon `L`, without pointwise equality.
- **Approximate** pointwise mismatch under a stated error metric, input law,
  and horizon, including accumulation under repeated reuse `G^L` versus `F^L`.

Stated input law for the approximate tables: uniform over all `8`
configurations of the `N=3` ring. Error metric: count/fraction of configurations
whose retained observable differs from the truth, plus total variation (TV)
distance between the true and predicted observable distributions. Horizon `L`
is the number of repeated reduced applications `G` replacing `F`. The reduced
map `G` for each observable is the majority predictor per parity class (tie
broken toward the smaller value).

Parity observable, Rule 45 (nonlinear): `G` is the identity on parity, and
the one-step exact relation fails (`2/8` mismatches), yet:

| horizon L | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| pointwise errors / 8 | 2 | 0 | 2 | 0 | 2 | 0 | 2 | 0 |
| TV distance | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The error count remains bounded and periodic under reuse; TV is exactly `0`
for all checked horizons `L=1..32`. In addition, Rule 45 parity is exactly a
`k=2` quotient on the ring (`45:2` has minimum `c=2`, and the error is `0` at
even `L`). Thus pointwise failure at `k=1` does not imply distributional
failure, and a distributionally exact replacement can still fail pointwise.

Rules 30 and 54 (parity) show accumulating error under reuse:

| horizon L | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| pointwise errors / 8 | 2 | 5 | 8 | 8 | 8 | 8 | 8 | 8 |
| TV distance | 1/4 | 5/8 | 1 | 1 | 1 | 1 | 1 | 1 |

Rule 110 (parity):

| horizon L | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| pointwise errors / 8 | 1 | 1 | 4 | 4 | 4 | 4 | 4 | 4 |
| TV distance | 1/8 | 1/8 | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 |

Rule 90 (parity) is the exact control: one-step errors `0`, TV `0`, and error
`0` for all horizons `L=1..8`. Site-0 observable reports for Rules 45 and 30
are included in the JSON data and show different saturation behavior; they are
not needed for the parity claims above.

## 6. What is proved, refuted, and limited

**Proved (finite exact certificates):**

- Party-cut rank/spectrum summary is insufficient for compositional
  replacement: the exact `T1/T2` witness has identical three-party cut
  summaries and different SLOCC class (W versus GHZ), and after gluing to the
  identical parity neighbor their composite cuts `AD|BE` and `AE|BD` have ranks
  `3` vs `4` and different exact Gram characteristic polynomials.
- In `{0,1,2}^8`, the minimal equal-summary/different-SLOCC pair has support
  `5+5`, total L1 `6+6`, maximum amplitude `2`.
- The support-4 equal-weight collision is a local-frame artifact with an exact
  local matrix map and exact interface-map correction.
- Calibration Rules 90 and 102 have identical party cut ranks/spectra; `g`
  separates them (`2` versus `0`) in the implemented 3-site graph-tensor scope.
- Rule 90 ring parity is an exact `c=2` quotient for `k=1,2`; included
  encoder/decoder table bits are `12 < 32` for `c=2`, but quotients with
  `c=5,6,7` have `44,48,52 > 32` total bits and no state-bit reduction.
- Rule 90 open `w=3,h=1` block has no nontrivial input-aware quotient for
  `traces+final` or `traces`; the closed `c=2` saving does not survive the
  interface. Boundary choice changes the count (`final`-only gives `15`
  quotients, min `c=4`).
- Rule 45 parity fails exactness at `k=1` (`2/8` mismatches) but has TV `0` at
  all checked horizons `L=1..32` and is exact at `k=2`; Rules 30/54/110 show
  explicit bounded/accumulating error tables above.

**Refuted hypotheses (negative results preserved):**

- "Identical party cut ranks/spectra (and `g` where defined) determine
  composite behavior under gluing to identical neighbors": refuted by the
  `T1/T2` witness (non-stabilizer; `g` not defined).
- "A closed-domain cheaper quotient remains a valid cheaper replacement after
  gluing when neighbor boundary traces are required": refuted for the Rule 90
  `c=2` parity quotient on the `w=3,h=1` block.
- "Pointwise exactness is necessary for distributional equality": refuted by
  Rule 45 parity at `k=1`.

**Risks and open limitations:**

- Minimality of the SLOCC-separated witness is only over the finite integer
  domain `{0,1,2}^8`; larger amplitudes, complex phases, party dimensions >2,
  and four-party boundary blocks were not searched, and smaller same-SLOCC
  collision pairs were not exhaustively classified for local unitary
  equivalence. The abstract boundary tensor witness is not a spatial
  spacetime rectangle; extending it to CA rectangles is open.
- The tripartite stabilizer classification (local Clifford determined by
  `s_i,g`) is taken from the program's documented background; our `g` code
  checks only the 3-site calibration graph tensors. The SLOCC-separated
  witness spectra are non-dyadic, so `g` is not applicable rather than tested
  there.
- The cost model is table-bit accounting with class labels. Different circuit
  or runtime cost models could shift the `c=3,4` break-even; the `c>=5`
  encoder overhead and the interface-aware Rule 90 obstruction are robust to
  the stated model but not claimed for arbitrary compilation models.
- Open-block search is exhaustive only for `w=3,h=1` and all partitions of the
  8 internal states; widths/heights with more states were not enumerated.
- Approximate error tables use the uniform input law over the 8 ring
  configurations at horizon `L`; no worst-case bound over arbitrary or
  adversarial laws is claimed. Rule 45 TV equality was checked to `L=32`, not
  proved for all `L`.
- All results concern static relational/tensor replacement and finite-domain
  coarse-graining; no physical energy or CA runtime bound is implied.

## 7. Reproduction

```bash
python3 seed.py
python3 -m experiments.composition.run_all
python3 -m pytest -q tests/test_composition.py
```

Generated artifacts: `experiments/composition/data/results.json` and
`experiments/composition/data/summary_tables.md`. The JSON records parameters,
code hashes, resource log, full per-rule coverage tables, exact gluing tables,
cost tables, and approximate horizon tables.
