# Lane 7 — Round 7: hardness and conditional lower bounds for compressed CA prediction

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  All computations in this lane are exact integer or
boolean arithmetic; there is no floating point, random sampling, wall-clock
claim, or heuristic search used as evidence.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round7_hardness.run_all
python3 -m pytest -q tests/test_round7_hardness.py
```

Artifacts:

- `experiments/round7_hardness/core.py` — exact ring/open-line CA dynamics,
  causal-cone query, binary-concatenation SLP (hash-consed builder, periodic
  doubling, queries, declared serialization bits, reversal/complement
  transforms), rule symmetries, periodic-row collapse, input-size and
  succinct-lift arithmetic.
- `experiments/round7_hardness/examples.py` — exact tables for symmetry orbits,
  explicit-to-SLP reduction, doubling chains, periodic-block SLP compression,
  constant-period collapse, unary/binary T scaling, succinct-lift arithmetic,
  model matrix, citation boundary table and reduction certificate table.
- `experiments/round7_hardness/checks.py` — bounded exact verification
  batteries (all 256 elementary rules on small instances).
- `experiments/round7_hardness/data/results.json` — deterministic results.
- `experiments/round7_hardness/manifest.json` — SHA-256 and parameters.
- `experiments/round7_hardness/claims.tsv` — claim ledger.

The run takes about 3.6 s on the development machine; the test suite takes
about 4 s.  Bounded finite checks are validation of the implemented instances
and arithmetic, not a substitute for the proofs below and not independent
replication.

---

## 1. Objective, models and conventions

We separate complexity statements by **initial-row representation**,
**time encoding**, **rule representation**, and **synchronous radius-one
model**.  All CA dynamics below are synchronous binary radius-one CA on a
periodic ring of length `N >= 1`:

```
x^{t+1}[i] = f_r(x^t[(i-1) mod N], x^t[i], x^t[(i+1) mod N]),
f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1,   r in {0,...,255}.
```

The open-line convention embeds a finite window in an all-zero infinite line;
in two-sided space-time, a cell `(i,T)` depends on initial cells only in
`[i-T, i+T]`, so the ring and open-line answers coincide whenever that
interval does not wrap around the ring cut (and the external cells agree).

### 1.1 Prediction problem and model variants

An instance asks for `Pred_r(x, i, T) = x^T[i]`.  We study these named models:

- **M1 — explicit row, unary T.**  `x` is an explicit `N`-bit word, `T` is
  written in unary `1^T`, `i` is explicit.  Input size includes `N + T + log i`.
- **M2 — SLP row, unary T.**  `x` is given by a binary-concatenation
  straight-line program (SLP) with `g` reachable nodes (terminals + `cat`
  nodes), `N` and `i` and unary `T`.  Input size includes
  `g + log N + T + log i`.
- **M3 — explicit row, binary T.**  `x` explicit, `N` explicit, `T` binary.
  Input size `N + log i + log T`.
- **M4 — SLP row, binary T.**  `x` by SLP size `g`, `N,i,T` binary.  Input
  size `g + log N + log i + log T`.
- **M5 — fixed small-period row, binary T.**  `x = u^{N/p}` for an explicit
  block `u` of a fixed period `p` (e.g., all-zero, all-one, the 14-cell Rule
  110 ether), with `N` and `i,T` binary.  Input size `p + log N + log i + log T`;
  for fixed `p` this is `O(log N + log T)`.
- **M6 — rule as input.**  `r in {0..255}` is part of the input instead of
  fixed.  There are only 256 elementary rules, so this is a constant-size
  lookup over fixed-rule problems (Section 4.4).

The rule is fixed for M1–M5 unless M6 is stated.  The main witness rule is
Rule 110; by the verified symmetry reduction its orbit is
`{110, 124, 137, 193}`.  Rule 30 is tracked separately and no hardness
reduction is claimed for it.

**Repeated/simple-row taxonomy.**  "Repeated row" can mean three different
objects; we keep them separate.  (i) A **pure p-periodic ring row**
`u^{N/p}` with fixed constant `p` is M5 and is in P for binary T by U1(5).
(ii) A **periodic background plus an input-dependent seed** (seed size
`poly(n)`, repetition counts binary) is a special SLP of size
`O(poly(n) + log t)`, covered by R4; this is the subclass relevant to the
SLP lift.  (iii) A **constant finite seed in an all-zero/periodic ring**
has no input-bearing seed and is not covered by the hardness reductions or
by the U1(5) collapse; we make no hardness claim for it.

### 1.2 SLP accounting

The hash-consed builder counts reachable nodes `g` (terminals included).
Declared bits: terminal 3 bits; `cat` node `2 + 2*ref` bits with
`ref = max(1, ceil_log2(g))`; root ref `ref` bits; length header
`ceil_log2(N+1)` bits.  A word of length `N` has a balanced SLP with at most
`2N - 1` nodes and depth at most `ceil_log2(N)+1`; a doubling chain with `g`
nodes attains `N = 2^{g-1}` and depth `g`.  Thus in M2/M4, `log N <= g` and
`N <= 2^{g-1}`.

---

## 2. Unconditional upper bounds (proved here)

### Lemma U0 (exact causal-cone counts)

For any rule `r`, ring width `N`, target `i`, horizon `T >= 0`, memoized
backward evaluation visits exactly

```
E(N,T) = sum_{j=0}^{T-1} min(N, 2*j + 1)
```

distinct nonzero-time cells (local rule evaluations) and
`I(N,T) = min(N, 2*T + 1)` distinct time-0 cells.  Moreover `E(N,T) <= T^2`
for every `N,T`; if `N >= 2*T + 1`, then `E(N,T) = T^2` and `I(N,T) = 2*T+1`.

**Proof.**  At time `T-j` (`j=0..T-1`) the cells influencing `(i,T)` are the
`2j+1` positions `i-j..i+j` modulo `N`, hence `min(N,2j+1)` distinct cells.
The j=0 term is 1 (the target itself); summing odd numbers up to `2T-1`
gives `T^2`, and every term is at most `2j+1`.  At time 0 the interval
`i-T..i+T` has `min(N,2T+1)` residues.  ∎

This exact equality is verified for `N=1..9, T=0..7` against the memoized
recursion (288 count checks) and the `T^2` no-wrap formula for `T=0..24`.

### Theorem U1 (upper bounds by model)

1. **M1 is in P for every fixed elementary rule.**  Direct simulation of the
   ring takes `O(N*T)` rule evaluations; with `T` unary and `N` explicit,
   this is polynomial in input size.  (Equivalently the causal cone takes
   `E(N,T) <= T^2` evaluations.)
2. **M2 is in P for every fixed elementary rule.**  Query only the
   `min(N,2T+1)` initial cells of the cone through the SLP (each query
   inspects at most `depth <= g <= input size` nodes), then evaluate the
   `E(N,T) <= T^2` cone cells.  Total work is
   `O(T^2 + g*min(N,2T+1))`, polynomial because `T` is unary and `g` is part
   of the input.
3. **M3 is in PSPACE and hence in EXPTIME.**  Store the current `N`-bit ring
   and a `log T`-bit counter, and iterate the local update `T` times:
   `O(N + log T)` space and `O(N*T)` time.  If `m` is input size, `N <= m`
   and `T < 2^m`, so space is `O(m)` and time `O(m 2^m) = 2^{O(m)}`.
4. **M4 is in EXPTIME for every fixed elementary rule.**  Let `m` be input
   size.  Then `T < 2^m`, `g <= m`, and a cone evaluation performs
   `E(N,T) <= T^2 < 2^{2m}` rule evaluations and at most `2T+1 < 2^{m+1}`
   SLP queries, each `O(g)` node visits.  Total time is `2^{O(m)}`.
5. **M5 is in P for every fixed constant period `p`.**  If
   `x = u^{N/p}` with `p | N` and explicit block `u`, then the ring is a
   `p`-cell ring repeated `N/p` times; shift invariance gives
   `F_r(u^{N/p}) = (F_r(u))^{N/p}`, so `Pred_r(x,i,T)` equals
   `(F_{r,p}^T(u))[i mod p]`.  The `p`-cell ring has at most `2^p` states;
   following its functional graph (or directly iterating after reducing
   `T` modulo the cycle) takes `O(p*2^p + log T)` time for fixed `p`,
   polynomial in `log N + log T`.  In particular, no EXPTIME-hardness is
   possible for M5 with fixed `p` unless `P = EXPTIME`.

**Consequences.**  The EXPTIME-hard regime cannot be reached by binary `T`
alone or by SLP input alone: M2 (SLP + unary T) is in P, M3 (explicit +
binary T) is in PSPACE, and M5 (fixed small-period + binary T) is in P.  A
succinct input-dependent representation (such as a general SLP with
input-bearing seed) plus binary `T` is needed for the EXPTIME jump, or a
space-efficient simulation argument (open).

**Verification evidence.**  All 256 rules, every row of length `N=1..4`,
`T=0..2`, every target: 75,264 explicit-vs-SLP predictions and 168,960 cone
formula checks, zero failures.  Focus rules `N=5..7` add 9,216 predictions.
Input-size arithmetic table: for `T=2^20`, unary encoding is 1,048,576 bits
versus 21 binary bits; the no-wrap ring needs 2,097,153 cells and
`E = 2^40` evaluations (~1.1e12), which is `2^{O(log T)}` not polynomial in
the binary input length.  Constant-period examples: Rule 110 on the 14-cell
ether has `(preperiod, period) = (0, 7)`; Rule 30 has `(51, 1428)`, both
within the `2^14 = 16,384` state bound; `T=2^20` and `T=2^40+12345` are
computed exactly by modular reduction.  All 256 rules were checked for
periodic collapse on blocks of period `p=1..3`, all blocks, steps
`{0,1,3,17}`, multiplicities `{1,2,5}` (278,528 checks, zero failures).

---

## 3. Cited hardness base and its exact scope

### 3.1 Neary–Woods (primary PDF read)

We read the primary preprint: Turlough Neary and Damien Woods,
*P-completeness of cellular automaton Rule 110*, BCRI preprint 04/2006.

- **Definition 1 (their model).**  Rule 110 on the infinite line
  `... p_{-1} p_0 p_1 ...`; input is an initial configuration, a cell index
  `i`, and a natural number `t` **written in unary**; decide whether `p_i` is
  `1` at time `t`.  They explicitly remark that only a **bounded initial
  configuration** is required.
- **Theorem 1.**  Rule 110 prediction is **logspace complete for P**.
- **Simulation chain.**  Turing machine → clockwise Turing machine (quadratic
  time overhead, Lemma 1) → cyclic tag system (time `O(|Q| T^2 log T)`,
  Lemma 2) → Rule 110 (Cook's simulation; Lemma 3 shows the reduction from
  GMSP to Rule 110 prediction is computable by a logspace transducer).
  Prediction is in P by `O(t^2)` explicit simulation.
- **Lemma 3 structural description (quoted in substance).**  The input
  `x_R` is written in `O(|<x_R>|)` contiguous cells; on the left a constant
  word (Cook's "ossifiers") is repeated `O(t)` times; on the right the cyclic
  tag system program (appendants and leaders) is written `O(t)` times.

**Important scope limits.**  Theorem 1 is *P-completeness with unary `t` and
an explicit bounded initial configuration*.  It does **not** assert
PSPACE-hardness or EXPTIME-hardness.  Their simulation is time-efficient but
not space-efficient: the cyclic tag system simulation in Lemma 2 uses
`O(|Q| T(n))` space, and the Rule 110 initial row has `O(t)` repeated blocks,
so writing it explicitly costs polynomial time only when `t` is unary.  For
binary `t = 2^{poly(n)}`, the explicit output row would have exponential
length; a naive appeal to "P-complete with unary T, therefore EXPTIME-hard
with binary T" would be invalid.  A succinct/SLP lift requires an additional
uniformity/compressibility condition (Section 5).

For our ring models, R3 connects the cited infinite-line prediction to a
finite periodic ring: Rule 110 has `f(0,0,0) = 0`, so an all-zero exterior is
quiescent; taking a ring of width at least `2T+1` around the target and
padding the finite initial row with zeros (or the corresponding periodic
blocks) places the whole backward cone inside the ring without wrap, so the
ring prediction equals the cited infinite-line prediction at that cell.

### 3.2 Cook's universal simulation and explicit compiler (primary PDFs read)

We also read Matthew Cook, *Universality in Elementary Cellular Automata*,
Complex Systems 15 (2004) 1–40, and *A Concrete View of Rule 110
Computation*, EPTCS 1 (2009) 31–55 (arXiv:0906.3248v1).  The 2009 paper gives
an explicit high-level compiler from Turing machines to Rule 110 initial
states through tag systems and cyclic tag systems; blocks A–L are 3-row or
30-row periodic bit tables, and the initial state is a repeated left pattern,
a central pattern, and a repeated right pattern.

**What is not locally verified.**  The glider-level compiler was **not**
re-implemented or re-verified in this lane.  In particular we did not check
the exact glider phase assembly, the exact output-cell/time formulas, or
that every repeated block is truly identical up to a phase computable in
`poly(log t)` bit operations.  These are precisely the gaps in hypothesis H1
below.  The structural block description is the best available evidence for
H1, not a local proof.

---

## 4. Local reductions and transfer theorems (proved and checked)

### 4.1 Reflection and complement symmetries

Define `r^rev(l,c,h) = r(h,c,l)` and `r^comp(l,c,h) = 1 - r(1-l,1-c,1-h)`.
For every row `x` and time `T`:

```
Pred_{r^rev}(reverse(x), i, T) = Pred_r(x, N-1-i, T),
Pred_{r^comp}(complement(x), i, T) = 1 - Pred_r(x, i, T).
```

Both follow by induction on `T` from the definitions.  The group generated by
reflection and complementation has orbits of size 1, 2, or 4.  Exhaustive
computation over all 256 rules gives 88 orbits: 8 of size 1, 36 of size 2,
44 of size 4.  The Rule 110 orbit is `{110, 124, 137, 193}`; the Rule 30
orbit is `{30, 86, 135, 149}`; they are disjoint.  Under the transformations,
an SLP can be reversed by swapping children at every `cat` node and
complemented by flipping terminal bits without increasing node count or
depth (verified on 8 transformed SLP cases; all expansions/query checks
matched).  Therefore any hardness result for Rule 110 transfers to all four
members of its orbit at the same representation size.

Exact checks: 1,024 involution/commutation checks, 75,264 reflection and
75,264 complement prediction comparisons over all rules, `N=1..4`, all rows,
`T=0..2`; zero failures.  (Rule 30's orbit has two left-permutive and two
right-permutive members under reflection; Rule 110's orbit members are
neither left- nor right-permutive.  These are structural facts only, not
complexity lower bounds.)

### 4.2 Explicit → SLP reduction (R1)

The balanced SLP construction maps an explicit `N`-bit row to an SLP of at
most `2N-1` nodes and depth `<= ceil_log2(N)+1`, preserving `Pred_r`.
Consequently:

- M1 reduces to M2 in polynomial time for every fixed rule.
- Since Rule 110 is P-complete in M1 (Neary–Woods Theorem 1), Rule 110 (and
  its orbit) is **P-hard in M2**; by U1(2), **M2 is P-complete** for Rule
  110/orbit.
- Doubling chain: with `g` nodes, length `2^{g-1}` is attained (exact table
  `g=1..12`; at `g=12`, length 2048, depth 12, 12 nodes, 129 declared bits,
  every query inspects 12 nodes).  Explicit-row examples: for an aperiodic
  16-bit word the balanced SLP has 13 nodes/depth 5/125 bits versus
  left-fold 17 nodes/depth 16/196 bits; a constant 16-bit word compresses to
  5 nodes/depth 5/43 bits.

Exact checks: every rule, every row `N=1..4`, `T=0..2`, every target
(75,264 predictions; plus 9,216 for focus rules `N=5..7`), all expansions,
node/depth bounds and cone counts matched; zero failures.

### 4.3 Window / padding lemma (R3) and periodic-block SLP (R4)

**Window lemma.**  If a ring has width `N >= 2T+1` and the target's interval
`[i-T, i+T]` does not wrap around the ring cut (equivalently, take a window
slice of length `2T+1` and target `T`), then `Pred_r(x,i,T)` depends only on
the initial bits in that interval and equals the open-line prediction with the
same window.  Flipping cells outside the interval cannot change the answer.
Thus:
- an infinite-line instance with a finite/periodic initial row reduces to a
  finite ring instance by taking the length-`2T+1` window around the target
  (or a larger ring containing it plus padding);
- conversely, a ring instance reduces to the window of length `2T+1` (with
  no wrap) without changing the answer.

**Periodic-block SLP lemma.**  A row of the form

```
b_1^{k_1} b_2^{k_2} ... s ... b_m^{k_m}
```

where each `b_j` and `s` is given explicitly (or by a small SLP) and each
`k_j` is given in binary has an SLP with `O(sum |b_j| + |s| + sum log k_j)`
nodes, built by binary doubling (`repeat_block`) and concatenation.  The
expansion length can be exponential in node count; point queries remain
`O(depth) = O(log(max k_j) + max |b_j|)`.

Exact checks: window/padding over all rules `N=5,T=2` and `N=7,T=1`
(40,960 ring-vs-window checks) plus 133,120 outside-cone flips and 864
periodic+seed window checks, zero failures.  Periodic-block SLP examples:
`b_10^{2^40}` has length 2,199,023,255,552 but 43 nodes / 628 declared bits
(queries verified at huge indices); the toy Neary–Woods-style row
`(010)^{2^30} · seed · (1101)^{2^20}` has length 3,225,419,781 but 61 nodes /
870 bits versus 3,225,419,781 explicit bits.  In `periodic_seed_slp`, all
expansions for `N <= 20000` and arithmetic queries for all sizes matched.

### 4.4 Rule as input (M6)

Because there are exactly 256 elementary rules and the rule field is 8 bits,
a fixed-rule algorithm for each rule gives a rule-as-input algorithm with a
finite lookup, and fixing `r=110` reduces any M1–M4 problem to M6.  Hence the
complexity classes of M6 and the maximum over fixed rules coincide, and
hardness of Rule 110 transfers to M6.  However, no uniform claim over all
nonlinear rules is warranted: the 8 GF(2)-linear elementary rules are
`{0,60,90,102,150,170,204,240}`, there are 16 affine rules (constant term
allowed), and none lies in the Rule 110 or Rule 30 orbit.  Round 6 lane 5
proves polynomial dyadic/DAG representations for additive rules; this lane
makes no hardness claim for them.  Rule 110 and Rule 30 are both non-affine
(`f(0,0,0)=0`), Rule 110 is not left-permutive, Rule 30 is left-permutive.

---

## 5. Succinct lift and conditional EXPTIME hardness

### 5.1 Hypothesis H1 (SLP-liftable Neary–Woods/Cook reduction)

We formulate an explicit, falsifiable property of the cited reduction.

**H1.**  For Rule 110 and a simulated Turing machine `M` with input `x`, the
Neary–Woods/Cook reduction can be constructed in time polynomial in
`|M| + |x| + log t` (where `t` is the simulated time bound in binary) and
produces:

1. a description of the infinite initial configuration restricted to the
   target light cone `[i(t)-T_CA(t), i(t)+T_CA(t)]` as a constant number of
   explicitly given periodic blocks (including a zero block if padding is
   needed) and one explicit seed, where every block and seed length is
   `poly(|M|,|x|)` and repetition counts are at most `poly(|M|,|x|)*t`
   (given in binary); equivalently, the ring instance may be taken as the
   window of length `2*T_CA(t)+1` with target at index `T_CA(t)`, or any
   larger ring containing that window plus periodic/zero padding;
2. binary integers `i(t)` and `T_CA(t)` with `T_CA(t)` polynomial in `t`
   and `|M|,|x|`, computable from the binary representations in
   `poly(|M|,|x|, log t)` bit operations (the window length and repetition
   counts then also have `poly(|M|,|x|, log t)`-bit encodings); and
3. the correctness guarantee
   `Pred_110(W(t), i(t), T_CA(t)) = 1` iff `M(x)` accepts within `t` steps
   (with the output convention of the cited reduction).

Parts (1) and the periodic-left/right/contiguous-input decomposition are
stated in substance by Neary–Woods Lemma 3 ("constant word ... repeated
`O(t)` times", "input ... `O(|<x_R>|)` contiguous cells", "program ...
written `O(t)` times"); part (2) is the uniformity/succinctness needed to
avoid running their unary-time logspace transducer for `poly(t)` steps; part
(3) is their reduction correctness.  H1 is a property of the *cited
construction*; we did not re-verify the glider-level compiler (Section 3.2).

### 5.2 Lifting theorem (proved here, conditional on H1)

**Theorem L.**  Suppose a fixed rule `r` satisfies H1 (with Rule 110
replaced by `r`).  Then M4 for `r` is EXPTIME-hard; together with U1(4), M4
for `r` is EXPTIME-complete.

**Proof.**  Let `L` be any language in EXPTIME and `M` a deterministic
machine deciding `L` within `T_M = 2^{p(n)}` steps on inputs of length `n`.
By H1(1–2), with simulated time bound `T_M`, we can produce in time
`poly(n + |M| + p(n))` an SLP for the length-`2*T_CA+1` target window
(equivalently, a padded ring containing it) of size

```
O(|seed| + sum |block_j| + sum log k_j)
  = O(poly(n) + log T_CA)
  = O(poly(n))
```

plus binary `N = 2*T_CA+1`, `i = T_CA` and `T_CA` of `poly(n)` bits
(since `log T_CA = O(log T_M + log n) = O(p(n))`).  The window/padding
lemma R3 ensures the ring prediction equals the infinite-line prediction
on the cited target slice.  The resulting instance of M4 has input size
`m = poly(n)`; by H1(3), its prediction equals `M(x)`.  Thus `L` reduces to
M4 for `r`.  Since `L` was an arbitrary EXPTIME language, M4 for `r` is
EXPTIME-hard.  U1(4) places M4 in EXPTIME.  ∎

The lifting step is explicitly a *succinct* version of the simulation: the
explicit Neary–Woods output would have length `poly(n) * T_M = poly(T_M)`
(hence exponential in `n`), so its explicit bit length is `poly(T_CA)`
(exponential in `n`); only the SLP periodic-block compression keeps the
reduction polynomial-time.  The exact polynomial degree of `T_CA(t)` does not
affect the class; the `lift_table` certifies the arithmetic for hypothetical
overhead degrees 4 and 6, `n=1..4`: e.g. at `n=4, degree=4`,
`T_CA` has 78 bits, the explicit row length would have a 91-bit binary
encoding, while the SLP node bound has 14 bits; all polynomial in `n`.  This table is arithmetic
validation of the theorem's scaling, not a simulation of the unknown
glider overhead.

**Status.**

- Theorem L (the implication H1 ⇒ EXPTIME-hardness/completeness) is
  **proved** in this lane.
- H1 itself is labeled **conjectural / cited-structural**: it is supported by
  the quoted Lemma 3 structure and Cook's explicit block compiler, but the
  glider-level phase/uniformity and target-cell formulas were not
  re-verified.  Accordingly, the unconditional statement "M4 Rule 110 is
  EXPTIME-complete" is **conditional on H1** and is recorded as such in
  `claims.tsv`.
- If H1 is verified (or if any other fixed rule is shown to satisfy it), the
  conditional theorem yields unconditional EXPTIME-completeness; the
  symmetry reduction then transfers it to the whole Rule 110 orbit.

### 5.3 Explicit row + binary T (M3): PSPACE upper bound, open hardness

U1(3) puts M3 in PSPACE and U1(2) makes it P-hard (via M1→M3).  If
`PSPACE != EXPTIME`, M3 cannot be EXPTIME-hard because it is in PSPACE.
We do **not** claim PSPACE-hardness for Rule 110 in M3.  A PSPACE-hardness
proof would need a *space-efficient* simulation: an arbitrary polynomial-space
machine with `S(n)` tape cells and `2^{poly(n)}` steps would have to be
encoded in an explicit Rule 110 ring of `O(S(n))` cells.  Neary–Woods's
simulation is time-efficient but uses `O(|Q| T)` space in Lemma 2, so it
does not directly supply such a reduction for `T = 2^{poly(n)}`.  We record
the conditional hypothesis **H_space** (a polynomial-space simulation of
PSPACE machines by Rule 110 on `O(S)`-cell rings with polynomial time
overhead) as open; no reduction is claimed.

---

## 6. Rule 30 and other nonlinear rules: what is not claimed

Rule 30 is non-affine, left-permutive (`l -> f(l,c,h)` is bijective for each
`c,h`), and its symmetry orbit is `{30, 86, 135, 149}` (two left- and two
right-permutive members), disjoint from the Rule 110 orbit.  Its 14-cell ether
evolution has preperiod 51 and period 1428, illustrating the bounded cycle
behaviour of fixed-period rows (not hardness).  Rule 30 obeys the same
unconditional upper bounds M1–M5 as every elementary rule.

We found **no** reduction from a known hard problem to Rule 30 prediction and
make **no** P-completeness, PSPACE-hardness, or EXPTIME-hardness claim for
Rule 30.  In particular:

- chaotic appearance, high entropy, left-permutivity, or failed heuristic
  prediction searches are not hardness evidence (context.md and GOALS.md
  prohibit that inference);
- Wolfram's Rule 30 universality question is not settled by anything in this
  lane;
- the explicit conditional statement is **H_sim30**: if Rule 30 can simulate
  an SLP-liftable universal CA (in the sense needed for Theorem L) with
  polynomial overhead, then M4 for Rule 30 would be EXPTIME-complete.  This
  is a conjectural sufficient condition, not a theorem.

More generally, the 240 non-affine elementary rules are not uniformly hard:
only the Rule 110 orbit is currently certified P-complete in M1/M2 by the
cited theorem plus local transfer, and only Rule 110 orbit has a route to
conditional M4 EXPTIME-hardness via H1.  Other rules remain unscreened for
hardness here (lane 6 covers structural screening).

---

## 7. Model comparison and negative results

| Model | Row | T | Upper bound | Hardness / lower bound | Status |
|---|---|---|---|---|---|
| M1 | explicit | unary | P | Rule 110 orbit P-complete (Neary–Woods Thm 1 + local transfer) | proved (base cited, transfer local) |
| M2 | SLP `g` | unary | P (U1(2)) | Rule 110 orbit P-complete (R1) | proved |
| M3 | explicit | binary | PSPACE ∩ EXPTIME (U1(3)) | P-hard; PSPACE-hard only under H_space; not EXPTIME-hard if PSPACE≠EXPTIME | upper proved; tight class open |
| M4 | SLP `g` | binary | EXPTIME (U1(4)) | Rule 110 orbit EXPTIME-complete **if H1**; conditional, not unconditional | conditional theorem proved; H1 conjectural |
| M5 | fixed period `p` | binary | P for fixed `p` (U1(5)) | none (cannot be EXPTIME-hard unless P=EXPTIME) | proved |
| M6 | any of above | any | same class as fixed rules | hardness of one fixed rule transfers; no uniform nonlinear claim | proved by finite lookup |

Key negative/structural results (all proved and/or exactly checked):

1. **Unary-T P-completeness does not lift to binary T by itself.**  The same
   function with binary `T` has a shorter input; M1/M2 are in P.  The binary
   encoding changes the class only with a succinctness condition.
2. **Binary T alone does not give hardness.**  M3 (explicit row) is in
   PSPACE; M5 (fixed constant period) is in P via a `2^p`-state functional
   graph.  The 14-cell ether with `T=2^40+12345` is predicted exactly from
   the small cycle in Rule 110 and Rule 30.
3. **SLP compression alone does not give hardness.**  M2 has `T` unary and is
   in P by cone evaluation; only `min(N,2T+1)` initial cells are queried.
4. **The EXPTIME jump needs both succinct input-dependent structure and
   binary T**, or an additional space-efficient simulation (open).
5. **Hardness is rule-specific.**  Additive/affine rules are outside the
   Rule 110 orbit; Rule 30 is not certified; fixed-rule and rule-as-input
   classes coincide only because the rule set is finite.

---

## 8. Open risks and next steps

- **H1 is the main unresolved premise.**  What would settle it: a direct
  re-implementation (or line-by-line verification) of Cook's compiler /
  Neary–Woods Lemma 3 showing (i) the initial row for time bound `t` is
  exactly a concatenation of `O(1)` periodic blocks and a `poly(n)` seed
  with repetition counts in `poly(n)*t`, (ii) the target cell/time are
  computable in `poly(log t)` bit operations, and (iii) the output bit
  convention is uniform.  Until then, M4 Rule 110 EXPTIME-completeness is
  conditional, not unconditional.
- **Rule 30** has no known reduction; do not infer hardness from its chaotic
  statistics or left-permutivity.  A positive simulation reduction or a
  P/NC algorithm would resolve it.
- **M3 PSPACE-hardness** is open in this lane; it requires a space-efficient
  simulation (H_space) or a different reduction.  The PSPACE upper bound is
  proved; if `PSPACE != EXPTIME` then M3 cannot be EXPTIME-hard.
- **SLP accounting** uses a declared serialization; changing node/opcode
  overheads changes small bit counts but not polynomial versus exponential
  claims.  The bounded checks cover all 256 rules only at small sizes and
  are self-verification, not independent replication.
- **Not covered:** larger radius/alphabet rules, asynchronous update,
  non-synchronous models, and exact constants in Cook's glider compiler.

---

## 9. Exact check summary

All checks have `failure_count = 0`:

- rule symmetry transfer: 1,024 involutions/commutations; 75,264 reflection
  and 75,264 complement comparisons;
- explicit → SLP: 75,264 all-rule predictions, 9,216 larger-case predictions,
  168,960 cone formula checks, 30 size-bound checks, 12 doubling-chain rows,
  8 SLP transform rows;
- window/padding: 40,960 ring-vs-window checks, 133,120 outside-cone flips,
  864 periodic+seed windows;
- periodic block SLP and collapse: 278,528 periodic-ring comparisons, 3,584
  cycle checks, 90 huge-`T` cycle checks, 99 SLP checks, 22 expansions;
- upper-bound arithmetic: 288 cone-count checks, 25 `T^2` no-wrap checks;
- lift arithmetic: 32 exact arithmetic checks, 5 window-node checks, 4 large
  SLP rows;
- structural guards: 23 checks (linear/affine/orbit/permutivity facts).
