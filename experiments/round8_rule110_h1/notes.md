# Lane B1 — Round 8: H1 / H110-ring lift for fixed binary Rule 110

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. Every computation in this lane is exact
integer/boolean/tuple arithmetic. There is no floating point, random sampling,
wall-clock claim, or bounded search used as proof of an asymptotic statement.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round8_rule110_h1.run_all
python3 -m pytest -q tests/test_round8_rule110_h1.py
```

Artifacts:

- `experiments/round8_rule110_h1/core.py` — exact binary radius-one ring/open
  dynamics, Rule-110 structure predicates, window/cone helpers, hash-consed
  binary SLP, periodic-block SLP builder/random access, periodic collapse,
  single-pad form searches, block-dilation geometry, and a minimal
  deterministic single-tape TM plus q-ary radius-one compiler.
- `experiments/round8_rule110_h1/hypotheses.py` — machine-readable models,
  upper bounds, core lemmas, hypotheses H1_block/H1_smallring/H110-ring,
  conditional theorems, obstructions, refuted variants, required conditions and
  the model/encoding table.
- `experiments/round8_rule110_h1/checks.py` — ten bounded exact batteries
  (126,192 checks, 0 failures).
- `experiments/round8_rule110_h1/data/results.json` — deterministic results.
- `experiments/round8_rule110_h1/manifest.json` — SHA-256 and parameters.
- `experiments/round8_rule110_h1/claims.tsv` — claim ledger.

The bounded checks validate wrappers, SLP arithmetic, rule tables, finite
instances and the q-ary template. They do **not** verify Cook's Rule-110 glider
gadget and are **not** independent replication (lane B4 owns that).

---

## 1. Question, model distinctions and short answer

We attack target (B) of `ROUND8_BRIEF.md`: formalize the H1/H110-ring lift for
fixed binary radius-one Rule 110 with SLP-compressed initial row and binary
`T`, and either prove the lift with explicit hypotheses/gadgets and derive
hardness, or find a precise obstruction.

### 1.1 What is proved locally

1. **The conditional implication theorems are proved**:
   - `H1_block(r)` (uniform periodic-block window lift) implies `M4(r)`
     (SLP row, binary `T`) is **EXPTIME-complete** for any fixed binary
     radius-one rule `r` whose prediction upper bound is EXPTIME (all 256 do).
   - `H1_smallring(r)` (uniform polynomial-width explicit-ring long-horizon
     lift) implies `M3(r)` (explicit row, binary `T`) is **PSPACE-complete**.
2. **The two hypotheses are distinct and are not equivalent**:
   - `H1_block` produces a window of length `2T+1`, exponential in the
     reduction input size; it is not an explicit-row `M3` instance.
   - `H1_smallring` produces polynomial-width rings and simulates polynomial-
     space machines for exponential time; it does not produce exponential-width
     SLP rows for exponential-space machines.
3. **The naive formulations are refuted as lifts** (precise obstructions):
   - purely periodic rows collapse to the `p`-ring (P for fixed `p`, PSPACE
     for arbitrary `p`), so a non-periodic input-bearing seed is necessary;
   - a literal `seed || pad^k` single-symbol/single-block-pad SLP cannot
     represent the two-sided periodic window needed by Rule 110; the correct
     normal form is **O(1) periodic blocks + seed**;
   - `N < 2T+1` is not generally window-equivalent; small polynomial rings
     with exponential `T` are a separate model;
   - a `poly(t)`-time or nonuniform construction is vacuous for EXPTIME
     hardness;
   - q-ary rule-in-input hardness does not transfer for free to fixed binary
     radius-one: binary block encoding has a real causal dilation lower bound
     (`>= 2b-1` steps for rules depending on all `3b` input bits under fixed
     block alignment), and binary radius-one rule-in-input is only 256 rules.

### 1.2 What remains conjectural

For fixed binary radius-one Rule 110:

- **M1/M2** (unary `T`): P-complete unconditionally (Neary–Woods citation plus
  local explicit->SLP wrapper and cone upper bound).
- **M4** (SLP row, binary `T`): EXPTIME-complete **conditional on
  `H1_block(110)`**. `H1_block(110)` is **not verified locally**.
- **M3** (explicit row, binary `T`): PSPACE-complete **conditional on
  `H1_smallring(110)`**. This is a strictly additional finite-ring simulation
  assumption; it is **not** implied by `H1_block(110)`.
- Neither `H1_block(110)` nor `H1_smallring(110)` is proved or refuted here.
  The glider-level Rule-110 construction (Cook / Neary–Woods) is cited
  structurally; verifying it is lane B2's task and auditing it is lane B4's.

### 1.3 Model axes kept separate

Everything below is indexed by:

- **rule**: fixed binary radius-one `r` (8-bit rule number; 256 tables) vs
  fixed q-ary universal rule `R_U` (constant table from a fixed universal TM)
  vs q-ary rule-in-input (table size `q^3` grows with the instance);
- **row**: explicit polynomial row vs SLP row vs purely periodic row vs
  O(1)-periodic-blocks+seed row;
- **horizon**: unary `T` vs binary `T`;
- **width**: finite ring of polynomial width vs window of width `2T+1` (which
  is exponential in the reduction input size when `T` is exponential);
- **reduction**: uniform `poly(|M|+|x|+log t)` vs `poly(t)` vs
  nonuniform existence;
- **encoding**: `N`, `i`, `T` in binary vs unary.

The model table is in `hypotheses.py` (`MODEL_DEFINITIONS`,
`complexity_table()`).

---

## 2. Models and unconditional upper bounds

Let `f_r(l,c,h) = (r >> (4l+2c+h)) & 1`. On a ring of width `N`, the
synchronous update is

```
x^{t+1}[j] = f_r(x^t[(j-1) mod N], x^t[j], x^t[(j+1) mod N]).
```

`Pred_r^ring(w,i,T) = x^T[i]`; the zero-padded open-line prediction
`Pred_r^open(w,i,T)` embeds `w` in the all-zero infinite line.

Named models (as in Round 7/7B, repeated here for the fixed binary vs q-ary
distinction):

| model | row | `T` | `N` | input size | upper bound |
|---|---|---|---|---|---|
| M1 | explicit | unary | explicit | `N + T + log i` | P |
| M2 | SLP (`g` nodes) | unary | binary | `g + log N + T + log i` | P |
| M3 | explicit poly | binary | binary | `N + log i + log T` | PSPACE |
| M4 | SLP (`g` nodes) | binary | binary (binary `N`) | `g + log N + log i + log T` | EXPTIME |
| M5 | pure fixed-period `u^{N/p}` | binary | binary | `p + log N + log i + log T` | P for fixed `p` |
| M6 | any of M1–M5 | any | any | as above + rule | same as max fixed rule (binary 8-bit) |

### Lemma U1 (causal cone upper bounds) — proved

For every fixed rule `r`, ring width `N`, target `i`, horizon `T`, the exact
number of nonzero-time local rule evaluations in the memoized backward cone is

```
E(N,T) = sum_{j=0}^{T-1} min(N, 2j+1) <= T^2,
```

and the number of time-0 cells read is `min(N, 2T+1)`. If `N >= 2T+1`,
`E(N,T) = T^2`. Proof by induction on remaining time: at depth `j` there are
`min(N,2j+1)` distinct residues influencing the target. Consequences:

- M1, M2 are in P: `T` unary means `T <= input size`; cone work is `O(T^2)`
  plus `O(g * min(N,2T+1))` SLP point-query work.
- M3 is in PSPACE: store `N` ring bits and a `ceil_log2(T+1)`-bit counter.
- M4 is in EXPTIME: with input size `m`, `g <= m`, `N <= 2^(g-1)`,
  `T < 2^m`, so cone width `min(N,2T+1) < 2^(m+1)`, and time/space are
  `2^O(m)`.
- M5 is in P for fixed `p` (Lemma P1 below).

Exact cone counts are checked for small `N,T` (battery `block_dilation`).

---

## 3. Proved core lemmas

### Lemma 1 (window normal form) — proved

Let `r` be any binary radius-one rule, `w` a row of length `N`, `i` a target,
`T >= 0`, and `N >= 2T+1`. Define the cyclic window

```
W[d] = w[(i - T + d) mod N],   d = 0..2T.
```

Then

```
Pred_r^ring_N(w, i, T) = Pred_r^ring_{2T+1}(W, T, T).
```

In particular, with `N = 2T+1` and target at the center `i = T`, the ring
prediction equals the infinite-line prediction on `W` with **no exterior
condition at all**.

**Proof.** By induction on `s`, the value at position `p` at time `s` depends
only on the time-0 values at positions `p-s, ..., p+s` (consecutive integers,
or their residues mod `N`). For the target `(i,T)`, the offsets are
`i+d` for `|d| <= T`. Since `N >= 2T+1`, the residues of these `2T+1` integers
are all distinct (if `N = 2T+1`, they are a complete residue system; if
`N > 2T+1`, the span `2T` is `< N`). Hence the recursion never identifies two
different window coordinates and never needs a cell outside the window to
compute a boundary value: at distance `s` from the target, the needed cells at
time `T-s` are `i + d` with `|d| <= s <= T`, all inside the window. The
smaller ring of width `2T+1` with the window centered at `T` has the same
neighbor relations on these coordinates, so the two recursions agree at every
node. ∎

**Open-line corollary.** If in addition `T <= i <= N-1-T`, then
`Pred_r^ring_N(w,i,T) = Pred_r^open(w,i,T)`, because the whole cone lies in
`[0,N-1]` and the zero exterior is never read.

**Tightness / non-implication for `N < 2T+1`.** The condition `N >= 2T+1` is
sufficient for every row and every rule. It is not generally necessary for a
specific row (e.g., an all-zero row is trivially the same on any ring), but it
cannot be dropped uniformly: for Rule 110 and every pair `(N,T)` with
`N <= 7`, `T <= 7`, `N < 2T+1`, a single-1 row at position 0 has a target
where the ring prediction differs from the zero-padded open-line prediction
(40/40 pairs in battery `window_normal_form`; e.g., `N=1,T=1`: ring `[1]`
evolves to `0` because `f(1,1,1)=0`, while the open center is
`f(0,1,0)=1`). This is bounded supporting evidence for the condition, not a
universal proof for all `N,T`; the universal statement proved is the
direction above.

**Consequence for hypotheses.** A lift that uses the infinite-line Rule-110
construction can output the exact window of length `2T+1` centered at the
target. It does not need to construct or reason about a periodic ring exterior
beyond the window. Conversely, an instance with `N = poly(n)` and exponential
`T` cannot be obtained by this window reduction, because `2T+1` is exponential.

### Lemma 2 (periodic-block SLP) — proved

Let

```
W = B_1^{k_1} ... B_p^{k_p} · S · C_1^{m_1} ... C_q^{m_q}
```

where each `B_j, C_j, S` is an explicit nonempty binary word, `p+q = O(1)`,
and each count is a nonnegative integer given in binary. Let

```
L = |S| + sum_j |B_j| + sum_j |C_j|,
Kbits = sum_j ceil_log2(k_j+1) + sum_j ceil_log2(m_j+1).
```

Then `W` has a hash-consed binary-concatenation SLP with

- at most `2L + 2Kbits + 2(p+q+1)` reachable nodes;
- depth at most `ceil_log2(max_word_length+1) + 1 + 2Kbits + (p+q) + 1`;
- declared serialization `O(g log g)` bits for `g` reachable nodes (terminals
  3 bits, concatenations `2+2*ref` bits with `ref=max(1,ceil_log2 g)`, root
  `ref` bits, length header `ceil_log2(N+1)` bits);
- point queries visiting at most `depth` nodes (root-to-leaf descent).

**Proof.** Build a balanced binary tree for each word: at most `2|word|-1`
nodes and depth `<= ceil_log2(|word|+1)`. Build `B^k` by binary doubling: one
doubling concatenation per bit of `k` except the last, and one accumulation
concatenation per set bit, so at most `2*bit_length(k)` concatenations and
depth at most `depth(B) + 2*bit_length(k)`. Concatenate the `p+q+1` segments:
at most `p+q` additional nodes. Hash-consing can only reduce the node count.
Summing the node bounds gives the stated `2L + 2Kbits + 2(p+q+1)`. Declared
bits follow from the serialization: `3*terminals + (2+2*ref)*cats + ref +
length_header = O(g log g)`. A point query follows one root-to-leaf path, so
visits `<= depth`. ∎

**Checks.** Battery `periodic_block_slp` builds six configurations, including
two-sided blocks with counts up to `2^40`, and verifies length, node/depth
bounds, sampled random-access queries, declared bits, and bounded expansions
(all 38 checks pass). For example `B_L=(1,1,0)^{2^40} · (1,0,0,1,1) ·
(0,1,0,1)^{2^30}` has length `3,302,829,850,629` but 81 SLP nodes / 1,319
declared bits; all queries are exact.

### Lemma 3 (pure periodic collapse; seed necessity) — proved

Let `w` of length `N = p*k` satisfy `w[i] = u[i mod p]` (the `p`-periodic
repetition of `u`). For every radius-one rule `r`, the map
`phi(y)[i] = y[i mod p]` commutes with the update:
`F_N(phi(y)) = phi(F_p(y))`. Hence

```
Pred_r^ring_N(phi(u), i, T) = (F_p^T(u))[i mod p].
```

So prediction reduces to the orbit of a `p`-bit state under `F_p`. The orbit has
preperiod plus period `<= 2^p`; for fixed `p` cycle detection is `O(p 2^p)`
time (P for binary `T`), and for arbitrary `p` storing the `p`-bit state plus a
`log T` counter is space `O(p + log T)` (PSPACE). Therefore a pure periodic row
with binary `T` cannot be EXPTIME-hard unless PSPACE = EXPTIME. In particular,
an input-bearing non-periodic seed/defect is necessary for an EXPTIME lift.

**Proof.** For all `i`,
`(F_N phi(y))[i] = f_r(y[(i-1) mod p], y[i mod p], y[(i+1) mod p]) =
phi(F_p(y))[i]`
because `(i ± 1) mod N` reduced mod `p` is `(i mod p ± 1) mod p` when `p | N`.
Induction on `T`. ∎

**Checks.** Battery `pure_periodic_collapse` verifies the collapse exactly for
9 rules, 8 blocks, `k=1..5`, `T=0..3`, all indices (12,455 checks); verifies
the Rule-110 ether cycle `(0,7)` and Rule-30 ether cycle `(51,1428)` on the
14-cell block; verifies huge-`T` orbit predictions at `2^20` and `2^40+12345`;
and confirms three two-sided block rows are not pure periodic.

### Lemma 4 (single-pad / single-block-pad obstruction) — proved

The **two-sided row** `0^L S 1^R` with nonempty `S` and `L >= 1`, `R >= 1`
has the following property:

1. Any representation `W = S' b^m` with `b in {0,1}`, `m >= 2` (literal
   seed + constant pad) has `|S'| >= L`.
2. Any representation `W = S' P^m` with `m >= 2` (seed + single repeated
   block pad) and `R >= L + |S|` has `|S'| >= L`.

**Proof.** (1) The last symbol of `W` is `1`, so `b = 1`; the suffix
`W[|S'|:]` is all `1`s. If `|S'| < L` then the suffix starts with `0`
(`W[|S'|] = 0`), contradiction.

(2) Suppose `|S'| <= L-1` and `W[|S'|:] = P^m`, `p = |P|`, `m >= 2`. The
suffix `v = W[|S'|:]` has length `a + |S| + R` with `a = L - |S'| >= 1`; its
first symbol is `0` and its last `R` symbols are `1`. Since `m >= 2`,
`p <= |v|/2 = (a+|S|+R)/2 <= (L+|S|+R)/2 <= R` using `R >= L+|S|`. Hence the
last `p` symbols of the `p`-periodic word `v` are all `1`, so `P = 1^p` and
`v` is all `1`s, contradicting its first symbol `0`. ∎

**Consequence for hypotheses.** A literal `seed || pad^k` SLP (the Round-7B
`slp_seed_padding` shape, where `pad` is a single symbol, or even a single
repeated block) with polynomial seed length **cannot represent** a window with
`L` (left periodic region length) larger than the seed and a long different
right periodic region. Rule 110's Cook construction has a periodic left
ossifier region and a periodic right program/ether region around the input
seed, and the window centered at the target contains both. Therefore the
correct lift hypothesis is **O(1) periodic blocks + explicit seed**, not
literal seed+padding. (Round-7B Theorem 5 for the fixed q-ary universal rule
does not have this problem: its background is one uniform blank symbol on both
sides of the ring, and its target may be off-center; see the off-center
blank-tail check in battery `qary_wrapper_pipeline`, 216 checks.)

**Checks.** Battery `single_pad_obstruction` enumerates `0^L S 1^R` for
`L=2..6`, four seeds ending in 0, `R=L+|S|..L+|S|+2`, and confirms no constant
pad or single-block pad representation with seed length `<= L-1`, while the
O(1)-block+seed SLP represents it with 9–14 nodes (444 checks). It also checks
the centered-seed padding arithmetic: `0^a || seed || 0^b` needs literal seed
length `a+|seed|` when both sides are nonempty.

### Lemma 5 (binary block dilation lower bound) — proved

Suppose a q-ary radius-one CA with alphabet `q <= 2^b` is simulated by a
binary radius-one CA using a fixed block alignment: the q-ary symbol at site
`k` is encoded in binary positions `[kb, (k+1)b-1]`, and the decoded output
symbol is read from the same positions after `t` binary steps. Consider a
q-ary rule whose every output bit depends on all `3b` bits of the three input
symbols (for example, all `b` output bits are the parity of all `3b` input
bits). Output cell at position `p in [0,b-1]` at time `t` depends only on
input positions `[p-t, p+t]`. To depend on the extreme input positions `-b`
and `2b-1`, its radius must satisfy

```
t >= max(p + b, 2b - 1 - p).
```

For the extreme output cells `p = 0` and `p = b-1`, this is `t >= 2b-1`.
Hence any fixed-alignment binary radius-one simulation of all q-ary rules
requires at least `2b-1` binary steps per simulated q-ary step. (The union of
all `b` output cones covers all `3b` input positions already at radius `b`, so
`b` is a lower bound for mere information reachability; `2b-1` is the
per-output-bit lower bound for a rule whose output bits depend on every input
bit.)

**Proof.** Locality of radius-one update: a cell at position `p` at time `t`
depends only on initial positions within distance `t`. The distance from `p`
to the farthest input position is `max(p-(-b), (2b-1)-p)`. Evaluating at
`p=0` gives `2b-1`. ∎

**Scope/assumption.** Fixed block alignment and same-position decoding; block
permutations/moving encodings need a separate layout argument. The result is
only a lower bound showing that q-ary hardness does not transfer to binary
radius-one for free; it does not refute any specific block simulation gadget.

**Checks.** Battery `block_dilation` computes exact `min`/`max` cell radii for
`b=1..8`, confirms `max = 2b-1`, union radius `b`, and exact causal-cone counts
(139 checks).

### Lemma 6 (uniformity obstruction) — proved

Let `L in EXPTIME` have decider `M` running in time `t(n) = 2^{q(n)}`. If a
reduction is allowed time `poly(t)` instead of `poly(|M|+|x|+log t)`, it can
simulate `M` on `x` for `t(n)` steps, obtain the answer bit `b`, and output a
constant-size CA instance whose prediction is `b` (for example the 1-cell ring
`(b)` at `T=0`). This "reduction" exists for every EXPTIME language and
trivializes hardness. Likewise, a nonuniform family of block descriptions
(one description for each `t`, not computable in `poly(|M|+|x|+log t)`) gives
no many-one reduction. Therefore H1_block must (and does) require both:

- computability in `poly(|M|+|x|+log t)` bit operations, and
- an explicit output description, not a nonuniform existence promise.

**Checks.** Battery `lifting_arithmetic` records exact bit lengths for
`t=2^q` versus unary `2^q` and `poly(n+q)` versus `poly(t)` samples; for
`n>=2` the single polynomial-time reduction proxy is strictly smaller than
`t^2`.

### Lemma 7 (arithmetic necessities for the SLP lift) — proved

Let `t` be the simulated time bound in binary and let the reduction input size
be `m = |M| + |x| + log t`. For the lift to produce an `M4` instance of size
`poly(m)`:

1. Each block/seed word length must be `poly(|M|,|x|)` or the SLP has that many
   nodes.
2. Each repetition count `k_j` must have binary length `poly(m)`; for example
   `k_j <= 2^{poly(m)}`, so `log k_j = poly(m)`.
3. The simulation horizon `T_CA` must satisfy `log T_CA <= poly(m)`; if
   `T_CA` is polynomial in `t`, this holds since `log poly(t) = O(log t)`.
   If `T_CA = 2^t`, then `log T_CA = t = 2^{q(n)}` is exponential in `n`, and
   the binary description of `T_CA` (and the window length `2T_CA+1`, and the
   SLP repetition counts) already has exponential size.
4. `N = 2T_CA+1` must be encoded in binary (input size counts `log N`), not
   unary; otherwise the input itself is exponential.
5. Segment count must be `O(1)` (or polynomial with bounded words; H1 uses
   `O(1)` for Rule 110).

**Checks.** Battery `lifting_arithmetic` evaluates `n=1..4`, `q(n)=2n`,
overhead degrees `1,2,3`, and checks:
`t_ca_bits <= degree*qexp + O(log qexp)`, node bound poly, declared bits poly,
`T_CA` binary bits `<` unary bits, target-at-center safety, and the
doubly-exponential bad-growth case where count bits become `t_m+1` exponential
(100 checks).

---

## 4. The hypotheses

### 4.1 H1_block(r): periodic-block window lift

**Definition (H1_block(r)).** There is a deterministic algorithm that, given a
deterministic single-tape machine `M`, input `x`, and a time bound `t` written
in binary, runs in time `poly(|M| + |x| + log t)` bit operations and outputs:

1. binary integers `T` and `N = 2T+1` with `log T <= poly(|M|,|x|,log t)`;
2. a description of a length-`N` row `W` as `O(1)` segments, each either an
   explicit binary word of length `<= poly(|M|,|x|)` or a repetition `B^k` of
   such a word with `k` given in binary and `ceil_log2(k+1) <=
   poly(|M|,|x|,log t)`;
3. target index `i = T` (the window center);

such that

```
Pred_r^ring(W, T, T) = 1   iff   M(x) accepts within t steps
```

(with an absorbing halt state and a designated output convention).

**Equivalent infinite-line form.** If the cited simulation of `M` on the
infinite line has a target cell at position `i_inf(t)` and horizon `T_CA(t)`,
then the restriction of its initial configuration to
`[i_inf - T_CA, i_inf + T_CA]` is exactly `W` up to a cyclic shift, provided
the restriction has the O(1)-segment form. Lemma 1 then converts the
infinite-line prediction to the ring prediction on `W`. The algorithm must be
able to compute the slice boundaries in `poly(log t)` bit operations.

**For Rule 110 (`r=110`), H1_block is conjectural.** Its unverified components
are:

- Cook/Neary–Woods glider-level correctness for all `M,x,t`;
- the exact block words, phases and repetition counts as closed-form
  functions of binary `t` computable in `poly(|M|,|x|,log t)`;
- the exact target-cell index and simulation horizon formulas;
- polynomial simulation-time overhead `T_CA(t) = poly(t)` (the cited
  structural descriptions have nested polynomial overheads);
- the decomposition of the target light-cone window into `O(1)` periodic
  blocks of length `poly(|M|,|x|)` plus a polynomial seed.

Neary–Woods Lemma 3 states the structural shape in substance: a constant word
repeated `O(t)` times on the left, an `O(|<x_R>|)` contiguous input, and the
program repeated `O(t)` times on the right. This is the best available support
for H1_block, but it was not re-verified at the glider level in this lane.

### 4.2 H1_smallring(r): polynomial-width long-horizon lift

**Definition (H1_smallring(r)).** There is a deterministic algorithm that,
given a deterministic space-`S` machine `M` with absorbing halt/designated
answer convention, input `x`, and binary time bound `T` (exponential in the
simulated space/configurations), runs in `poly(|M| + |x| + log T)` time and
outputs an explicit row `W` of length `N = poly(|M|,|x|,log T)`, a target
index `i in [0,N)`, and binary `T`, such that

```
Pred_r^ring(W, i, T) = accept(M, x).
```

Here `N` is polynomial while `T` is exponential, so `N << 2T+1` and Lemma 1
does **not** apply. The ring wraps many times during the exponential
computation. A construction must implement valid finite-ring boundary/end-
marker behavior and preserve the simulated computation for long horizons
(e.g., by a cyclic-tape encoding, boundary markers, or a dedicated
finite-ring simulation).

**Relation to Round-7B H110-ring.** Round-7B bundled two clauses:

- clause (i): polynomial-space TM on a finite ring of width polynomial in its
  tape space with binary exponential `T` — this is `H1_smallring(110)`;
- clause (ii): exponential-space/time TM using a seed in a periodic background
  with an SLP seed+padding row.

Clause (ii) must be read in the **O(1) periodic blocks + seed** form of
H1_block, not as literal seed+single-pad (Lemma 4). Moreover clause (i) is
not implied by clause (ii) (Theorem C below). Round-7B's transfer statement
"under H110-ring, Theorems 4 and 5 lift" is therefore valid only with both
separate clauses; H1_block alone lifts only the M4/EXPTIME theorem.

---

## 5. Conditional lift theorems (proved)

### Theorem A (H1_block ⇒ M4 EXPTIME-completeness) — proved

Let `r` be any fixed binary radius-one rule satisfying H1_block(r). Then
`M4(r)` (SLP row, binary `T`) is EXPTIME-complete.

**Proof.** Membership is Lemma U1. For hardness, let `L in EXPTIME` and let
`M` decide `L` in time `t(n) = 2^{q(n)}` on inputs of length `n`, with `q`
polynomial. Given `x` of length `n`, write `t = t(n)` in binary (this has
`q(n)+1` bits, computable in `poly(n)` time). Apply H1_block(r) to
`(M,x,t)`. Its running time is `poly(|M| + n + q(n)) = poly(n)` (for a fixed
machine `M`, `|M|` is constant; if `M` is part of the input, still
polynomial). It outputs `T`, `N=2T+1`, O(1) segments/seed describing `W`, and
target `T`, with all word lengths, count bit-lengths and `log T` bounded by
`poly(n)`. By Lemma 2 build a hash-consed SLP `root` for `W`. The number of
nodes is

```
O( sum |words| + sum ceil_log2(counts+1) + #segments ) = poly(n),
```

declared serialization is `O(g log g) = poly(n)` bits, and `N,i,T` have
`poly(n)`-bit encodings. Thus the SLP instance has size `poly(n)` and is
constructed in `poly(n)` time. By H1_block correctness and Lemma 1 (with
`N=2T+1`, target at `T`, the ring prediction is the simulation answer),

```
Pred_r^ring(W, T, T) = 1 iff M(x) accepts iff x in L.
```

So `L <=_p M4(r)`. Since `L` was arbitrary in EXPTIME, `M4(r)` is
EXPTIME-hard; with U1 it is EXPTIME-complete. ∎

### Theorem B (H1_smallring ⇒ M3 PSPACE-completeness) — proved

Let `r` be any fixed binary radius-one rule satisfying H1_smallring(r). Then
`M3(r)` (explicit polynomial row, binary `T`) is PSPACE-complete.

**Proof.** Membership is Lemma U1(3). Let `L in PSPACE`, decided by a machine
`M` using space `S(n) = poly(n)`. A halting computation on an input of length
`n` can be assumed to halt within `2^{q(n)}` steps for a polynomial `q` (the
number of configurations is at most `2^{O(S(n))}`; one may add a
`2^{q(n)}`-step counter and an absorbing reject/accept convention if needed).
Given `x` of length `n`, compute binary `T = 2^{q(n)}` in `poly(n)` time and
apply H1_smallring(r) to `(M,x,T)`. It runs in `poly(|M|+n+log T) = poly(n)`
time and outputs an explicit row `W` of length `N = poly(n)`, target `i`, and
binary `T`. The resulting `M3(r)` instance has size `N + log i + log T =
poly(n)`. Correctness gives `Pred_r^ring(W,i,T) = accept(M,x)`, so
`L <=_p M3(r)`. With U1(3), `M3(r)` is PSPACE-complete. ∎

### Theorem C (hypothesis separation) — proved

1. **H1_block does not give the M3/PSPACE lift by the window route.**
   For the EXPTIME reduction of Theorem A, `T` is exponential in `n`, so the
   window `N = 2T+1` is exponential in `n`. An `M3(r)` instance must write the
   row explicitly in its input, so this would be an exponential-size instance,
   not a polynomial-time reduction. Any proof that H1_block(r) implies
   `M3(r)` is EXPTIME-hard would, together with the unconditional upper bound
   `M3(r) in PSPACE`, yield `PSPACE = EXPTIME` under H1_block(r) (a major
   collapse). Thus a valid PSPACE lift must produce an additional
   polynomial-width simulation (H1_smallring).
2. **H1_smallring does not supply the M4/EXPTIME lift.** H1_smallring
   simulates polynomial-space machines on polynomial-width rings; it does not
   describe exponential-space machines or exponential-width rows. Theorem A
   requires H1_block's exponential-width periodic-block window SLP. No
   implication `H1_smallring => H1_block` is claimed or proved.

**Proof.** Part 1 is the width argument plus U1(3). Part 2 is the machine
space/row width scope distinction. ∎

### Theorem D (orbit transfer) — proved

For `r^rev(l,c,h) = r(h,c,l)` and
`r^comp(l,c,h) = 1 - r(1-l,1-c,1-h)`:

```
Pred_{r^rev}^ring(rev(w), N-1-i, T) = Pred_r^ring(w, i, T),
Pred_{r^comp}^ring(comp(w), i, T) = 1 - Pred_r^ring(w, i, T).
```

Consequently, if H1_block(r) or H1_smallring(r) holds for `r=110`, it holds
for each rule in the orbit `{110,124,137,193}`: reflect/complement the
periodic blocks and seed (reversing block order for reflection), map the
target index `i` accordingly, and invert the answer bit if needed. The number
of segments, word lengths and O(g log g) SLP cost are preserved up to a
constant. Hence Theorems A/B transfer to all four rules.

**Proof.** Both identities follow by induction on `T` from the definitions of
`r^rev` and `r^comp`. For periodic-block rows, reversal maps
`B_1^{k_1} ... S ... C_s^{m_s}` to the reverse concatenation with reversed
words and counts, and complement maps every word to its bitwise complement;
neither changes segment count, word lengths or count bit-lengths. ∎

**Checks.** Battery `orbit_transfer` verifies the reflection/complement
identities for all rows `N=1..4`, `T=0..2`, the orbit set, and periodic-block
SLP transforms (969 checks).

### Theorem E (binary rule-in-input is a finite union) — proved

For the binary radius-one models, the rule is an 8-bit number and there are
exactly 256 tables. For each row/T model, the rule-in-input problem is a
finite disjoint union over `r in {0,...,255}` with a constant-size tag. Hence:

- if any fixed binary rule `r0` is C-hard under polynomial-time many-one
  reductions, then binary rule-in-input is C-hard (fix the tag `r0`);
- if every fixed binary rule is in C (as for P, PSPACE, EXPTIME), then binary
  rule-in-input is in C.

So hardness of fixed Rule 110 transfers to binary rule-in-input for the same
row/T model, and binary rule-in-input cannot encode a growing transition table
the way q-ary rule-in-input with `q^3` entries can. In contrast, the fixed
q-ary universal rule `R_U` (constant table) already yields unconditional
PSPACE/EXPTIME hardness (Round-7B Theorems 4/5), as does q-ary rule-in-input
whose table is polynomial in the circuit size.

**Proof.** Constant-size tag lookup / finite union; `q^3` table enumeration. ∎

### Theorem F (rule specificity of H1_block) — proved

Consider the eight rules `{0,15,51,85,170,204,240,255}` (constant 0/1,
identity, three single-variable negations, two shifts). For each of them,
`Pred_r^ring(w,i,T)` is either a constant or one initial symbol (possibly
complemented) at `i + s*T mod N` with `s in {-1,0,1}`; an SLP point query is
`O(g)`, so `M4(r)` is in P for these rules. If H1_block(r) held for one of
them, Theorem A would make `M4(r)` EXPTIME-hard, so P = EXPTIME. Therefore,
assuming P != EXPTIME, H1_block fails for these eight rules. H1_block is a
rule-specific hypothesis, not a generic consequence of nonlinearity or
universality.

**Proof.** Direct iteration of the eight truth tables; single SLP point query.
∎

**Checks.** Battery `rule110_structure` verifies the eight formulas on small
rings/horizons (42 checks).

### Rule-110 status summary

| statement | status | dependency |
|---|---|---|
| M1/M2 Rule 110 P-complete | proved (modulo cited Neary–Woods) | source citation; local wrapper |
| M4 Rule 110 EXPTIME-complete | conditional | H1_block(110) (conjectural) |
| M3 Rule 110 PSPACE-complete | conditional | H1_smallring(110) (conjectural) |
| pure periodic lift | refuted | Lemma 3 |
| literal seed+single-pad lift | refuted | Lemma 4 |
| q-ary hardness ⇒ fixed binary Rule 110 | refuted as a direct implication | Lemma 5 + 256-rule count |

---

## 6. Obstructions and refuted naive variants

1. **No seed (O1).** Pure periodic rows collapse to a small ring (Lemma 3).
   Exponential repetition of a constant/short block is not exponential
   workspace. This refutes `H1_pure_periodic_only`.
2. **Literal seed+padding (O2).** A two-sided window `0^L S 1^R` needs seed
   length at least `L` in literal single-pad form (Lemma 4); the Cook
   construction has two different periodic backgrounds around the input seed.
   The correct form is O(1) periodic blocks + seed. This refutes
   `H1_literal_seed_padding_only`. The q-ary Round-7B seed+blank theorem is
   unaffected because its background is uniform blank on both sides.
3. **Window tightness (O3).** `N < 2T+1` allows ring wrap to change the
   prediction; bounded Rule-110 witnesses cover all `N<=7, T<=7` with
   `N<2T+1`, and `N=1,T=1` is an explicit analytic witness. A polynomial-width
   ring with exponential `T` is a different problem requiring H1_smallring.
4. **Uniformity (O4).** `poly(t)`-time reductions trivialize EXPTIME
   hardness; nonuniform descriptions give no reduction (Lemma 6).
5. **Block dilation (O5).** Encoding a q-ary rule in binary blocks costs at
   least `2b-1` binary steps per q-ary step for rules whose output bits depend
   on all `3b` input bits (Lemma 5). Fixed binary radius-one also has only 256
   rules, so the q-ary compiler cannot simply be cited as a fixed binary
   result.
6. **Growth (O6).** If `log T_CA` or repetition-count bit-lengths are super-
   polynomial in `|M|+|x|+log t` (e.g. `T_CA = 2^t`), the SLP/instance size is
   exponential and the lift fails (Lemma 7).
7. **Rule-specificity (O7).** H1_block fails for the eight trivial rules
   unless P = EXPTIME (Theorem F); it cannot be assumed uniformly for all
   nonlinear rules.
8. **Small-ring wrap risk (O8, open risk, not a refutation).** H1_smallring
   demands a finite-ring long-horizon simulation; gliders/signals wrapping
   around an `N`-cell ring can re-enter the computation region after `O(N)`
   steps, whereas the infinite-line window construction only needs `T` steps
   and a width-`2T+1` window. No explicit finite-ring Rule-110 construction
   was verified in this lane.

---

## 7. Rule 110: what would settle the hypotheses

### 7.1 H1_block(110) — B2 verification checklist

For a candidate Cook/Neary–Woods compiler, verify for each small `(M,x,t)` and
then structurally:

1. **Segment structure**: the target window is `B_1^{k_1} ... S ... C_s^{m_s}`
   with `s = O(1)`, explicit word lengths polynomial in `|M|+|x|`, and counts
   whose binary lengths are polynomial in `|M|+|x|+log t`.
2. **Phase/offset formulas**: the exact block words (ether, ossifiers,
   program encodings), alignment phases, and target-cell offset are computable
   from `(M,x,t)` in `poly(|M|+|x|+log t)` bit operations; target index inside
   the window is `T` after centering.
3. **Horizon**: `T_CA(t)` is polynomial in `t` (or at least
   `log T_CA = O(poly(|M|,|x|,log t))`), with a declared polynomial overhead
   bound.
4. **Bounded correctness**: expand the actual Rule-110 row for small instances
   and compare `Pred_110^ring(W,T,T)` with direct TM acceptance; repeat for
   random/structured `M` and small `t` up to a declared cap.
5. **No hidden data**: the seed contains the only input-dependent data; the
   periodic blocks are either constant (ossifier/ether) or poly-length
   encoding of the TM program/input, repeated `O(t)` times.
6. **Output convention**: a designated cell equals `1` iff `M` accepts within
   `t`, with absorbing halt so the value at exact horizon `T` is well defined.

For the PSPACE statement, additionally verify **H1_smallring(110)**:
finite-ring boundary/end-marker behavior, long-horizon (exponential `T`)
stability on an `N=poly(n)` ring, and absence of harmful wrap-around signals.
This is not supplied by H1_block.

### 7.2 What is NOT a proof

- The q-ary universal-rule theorems do not prove fixed binary Rule-110
  statements (Lemma 5 / Theorem E).
- Unary-`T` P-completeness (Neary–Woods) does not lift to binary `T`:
  M1/M2 are in P by cone evaluation.
- Cook's universality on the infinite line, or a picture of gliders, does not
  by itself give a uniform periodic-block SLP description with poly(log t)
  target/time formulas.
- Finite checks of small instances are not a proof of an asymptotic theorem.

---

## 8. Bounded exact checks

All batteries pass with `failure_count = 0`; total **126,192 checks**:

| battery | checks | what is checked |
|---|---:|---|
| `rule110_structure` | 42 | Rule 110 table, nonlinearity, non-permutivity, orbit; 256-rule linear/affine/permutive counts; 8 simple-P-rule formulas |
| `window_normal_form` | 107,176 | all 256 rules `N=1..4,T=0..2` and 9 focus rules `N=5,6`: window shrink equality and open-line agreement; 40/40 narrow `(N,T)` pairs have single-1 Rule-110 mismatch witnesses |
| `periodic_block_slp` | 38 | six periodic-block configurations up to counts `2^40`: lengths, node/depth bounds, queries, expansions, declared bits |
| `pure_periodic_collapse` | 12,455 | 9 rules × 8 blocks × `k=1..5` × `T=0..3` all indices; ether cycles `(0,7)`/`(51,1428)`; huge-`T` orbit predictions; two-sided rows not pure periodic |
| `single_pad_obstruction` | 444 | `0^L S 1^R` (`L=2..6`) has no literal single-pad/single-block-pad rep with seed `<L`; multiblock SLP compact; centered padding arithmetic |
| `block_dilation` | 139 | exact `2b-1` dilation table `b=1..8`; exact cone count formulas |
| `lifting_arithmetic` | 100 | EXPTIME lift bit/node bounds `n=1..4`, degrees 1–3; target/window safety; bad doubly-exponential growth |
| `models_and_counts` | 91 | model matrix fields, 256 binary rules, `q^3` tables, hypothesis/theorem ledger structure |
| `orbit_transfer` | 969 | reflection/complement identities on small rings; periodic-block SLP transforms and predictions |
| `qary_wrapper_pipeline` | 4,738 | TM→q-ary CA traces (2 TMs, tapes 4–5, steps 0–3); centered window `2T+1` target `T` wrapper; off-center blank-tail lemma |

Reproduction command: `python3 -m experiments.round8_rule110_h1.run_all`. The
committed `data/results.json` and `manifest.json` reproduce exactly.

---

## 9. Open risks and recommended next steps

1. **`H1_block(110)` is the central open premise.** Verify the Cook /
   Neary–Woods compiler's periodic-block decomposition, phase/offset closed
   forms, target/time formulas and polynomial horizon (lane B2). Until then,
   fixed binary Rule-110 M4 EXPTIME-completeness is conditional.
2. **`H1_smallring(110)` is separate and stronger.** It requires a verified
   finite-ring long-horizon Rule-110 simulation; do not infer it from
   H1_block or claim M3 PSPACE-completeness without it. If a finite-ring
   construction exists, verify boundary markers and long-horizon wrap
   behavior explicitly.
3. **Round-7B wording correction.** Replace "SLP seed+padding row" in
   H110-ring clause (ii) with "O(1) periodic blocks + seed" (or a generalized
   SLP seed with a repeated prefix block); literal seed+single-pad cannot
   represent the two-sided Rule-110 window (Lemma 4). Keep clause (i) and
   clause (ii) as separate hypotheses.
4. **Adversarial audit (B4)** should: re-derive the window/SLP lemmas
   independently; test the SLP node bound on adversarial block/count
   distributions; check the single-pad obstruction with alternate two-sided
   words; and audit whether any published statement already implies H1_block
   for Rule 110 (e.g., exact compiler uniformity), which would upgrade the
   conditional theorem.
5. **If H1_block(110) fails**, record the exact failing ingredient (likely the
   poly(log t) closed-form uniformity or the O(1)-block decomposition) and
   consider whether a weaker non-periodic SLP lift or a different binary
   nonlinear rule has an unconditional reduction.
6. **Bounded checks are self-verification only.** Independent replication and
   primary-source audit are mandatory before any unconditional claim.
