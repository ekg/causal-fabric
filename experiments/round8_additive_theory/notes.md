# Lane A1 — Additive/affine compressed prediction: 2-automatic masks, a conditional lower bound, and representation obstructions (Round 8)

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything in this lane is exact boolean, GF(2) or
integer arithmetic.  Bounded checks are declared finite verification with
caps; they are not used as asymptotic evidence.

Reproduce with

```bash
python3 -m experiments.round8_additive_theory.run_all
python3 -m pytest -q tests/test_round8_additive_theory.py
```

`run_all` writes `experiments/round8_additive_theory/data/results.json` and
`manifest.json` (SHA-256 of results and source files, bytes, parameters).

---

## 0. Short answer

Target (A) asked for a genuine `poly(g, log N, log T)` algorithm for a fixed
additive/affine radius-one CA with SLP-compressed initial row of size `g`,
length `N`, query cell `i`, and binary time `T`, or a matching lower
bound/reduction.

**Result.**  For the fixed additive rule Rule 102 on the zero-padded infinite
line with binary `T`, binary `i` and an arbitrary binary-concatenation SLP:

1. **Proved positive structure:** the query is exactly a GF(2) inner product
   between the input SLP word and a **2-automatic mask word** of length
   `2^H`; the mask word has an explicit SLP of size `O(2^4 H) = O(log N)`
   obtained by transposing a 4-state LSB-first carry/borrow automaton.  For a
   canonical dyadic input SLP the contraction is the Round-7 `O(g+H+log T)`
   algorithm; for arbitrary SLPs the problem is exactly the inner product of
   an arbitrary SLP with this constant-width dyadic mask SLP.
2. **Proved conditional lower bound:** arbitrary-SLP Rule-102 prediction is
   **⊕P-hard**: a polynomial-time reduction maps any Boolean circuit `C` of
   size `m` to an SLP `G` of size `g = poly(m)` and length `N` with
   `log N = poly(m)`, an index `i` and binary time `T` with `log T = poly(m)`,
   such that the Rule-102 query equals the parity of the number of satisfying
   assignments of `C`.  Consequently, a `poly(g, log N, log T)` algorithm for
   arbitrary-SLP Rule-102 prediction would imply `P = ⊕P`.  Under the
   standard conjecture `P != ⊕P`, no such algorithm exists.
3. **Proved representation obstructions:** the cyclic shift span of the
   subcube mask `m_T(j)=[j subseteq T]` on `N=2^H` has dimension exactly
   `N - T` over GF(2) (`M_T(x) = (1+x)^T` in `GF(2)[x]/(x^N-1)`), and an
   explicit SLP family of size `O(k^2)` has a node of length `L=2^k` occurring
   at all `L` residues mod `L`.  These refute natural constant-width
   shift-invariant and offset-residue DP proposals; they are obstruction
   theorems for those DP classes, while Theorem 3 is the universal
   conditional lower bound.

The lower bound is for the **fixed rule** Rule 102 and the zero-padded
infinite line; ring/open boundaries, unary `T`, canonical dyadic grammars and
input-rule uniformity are separate models and are **not** claimed to inherit
this lower bound (canonical dyadic additive prediction is in `O(g+log N+log T)`
by Round-7 Theorem 4.1).

---

## 1. Precise model and encoding assumptions

### 1.1 Rule convention

Same calibration convention as Rounds 6–7:

```
f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1.
```

Rule 102 has `D = {-1, 0}` in the Round-7 polynomial notation
`y_i = XOR_{d in D} x_{i-d}`, i.e. `y_i = x_i XOR x_{i+1}`.  Rule 60 is its
left/right mirror (`y_i = x_i XOR x_{i-1}`); Rules 170/204 are monomial
(trivial random access) and Rules 90/150 are the remaining non-monomial
additive rules.  Affine rules add the constant bit `E = f_r(0,0,0)`; on the
infinite line/ring the affine constant is the known scalar
`s_T(D) = sum_{k=0}^{T-1} (|D| mod 2)^k` (Round 7 Theorem 1.2).

### 1.2 Boundary models

Three models are kept distinct; this lane's lower-bound theorem is stated
only for the first:

* **`infinite` (zero-padded line, primary):** initial row `w0` is supported
  on `[0, N)` and zero outside; the local rule is applied on all of `Z`.  For
  a fixed cell `i` at time `T` only the finite causal cone matters.
* **`ring`:** indices mod `N` (periodic ring); wrap-around changes the
  coefficient set and is not equivalent to the infinite line.
* **`open`:** cells outside `[0, N)` are fixed to zero at every step
  (absorbing zero boundary); this differs from `infinite` when a causal path
  leaves and re-enters `[0, N)`.

No ring/open claim is made here.  Round-7 counterexamples showing boundary
dependence (`Rule 170`, `N=3`, `T=1`, `i=2`; `Rule 90`, `N=2`, `T=1`, `i=1`)
remain in force.

### 1.3 SLP encoding and query model

* A **binary-concatenation SLP** is a topological list of nodes:
  terminal `bit(v)` (`v in {0,1}`, length 1) or concatenation `cat(a,b)`
  (length `len(a)+len(b)`), with a designated root.  Terminals and identical
  `cat` pairs are hash-consed; `g` is the number of distinct reachable nodes
  and `N = len(root) >= 1`.  (Without hash-consing only the two terminals
  can duplicate, changing `g` by at most a constant; the reduction remains
  polynomial.)
* The input instance is `(G, i, T)` for fixed rule `R`; `N = |w0|`, `i` and
  `T` are given in **binary**; the required output is the single bit
  `w_T[i]`.
* Target cost is time `poly(g, log N, log T)` in exact bit/word operations,
  with no preprocessing and one query.  Since `N <= 2^{g-1}` (Round-7
  Lemma 1.1), `poly(g, log N, log T) = poly(g, log T)` up to constants.
* `P != ⊕P` means the standard complexity-theoretic conjecture that parity
  of accepting paths of polynomial-time nondeterministic machines is not
  computable in polynomial time, equivalently `⊕CircuitSAT ∉ P` (indeed
  `⊕P` is closed under complement and contains `P`).  No statement here
  assumes a stronger unproved separation.

### 1.4 Cost/evidence conventions

All computations are exact.  Reported counts are SLP distinct nodes, GF(2)
matrix/vector operations, Frobenius submask sizes, and subset-sum items.
No floating point, random sampling, numerical SVD, wall-clock timing or
fitted exponent is used as a certificate.

---

## 2. Positive structure: Frobenius submask form and 4-state mask SLP

### Theorem 1 (Rule-102 Frobenius submask formula) — proved

Let `w0` be zero-padded to the infinite line and let `w_t` be the Rule-102
evolution.  For every `T >= 0` and every `i in Z`,

```
w_T[i] = XOR_{a : a & ~T = 0} w0[i + a],
```

where the XOR is over all bitwise submasks `a` of `T` (equivalently
`p(S)^T = sum_{a subseteq T} S^{-a}` in `GF(2)[S,S^{-1}]`).

**Proof.**  Rule 102 is `p(S) = 1 + S^{-1}` acting as
`(p(S)x)_i = x_i + x_{i+1}`.  In characteristic 2, Frobenius gives
`p(S)^{2^r} = 1 + S^{-2^r}` and hence
`p(S)^T = product_{r: T_r=1}(1 + S^{-2^r})`.
Expanding the product gives exactly the sum over subsets of the set bits of
`T`, i.e. over bitwise submasks `a` of `T`.  The coefficient of `S^{-a}`
applied to `w0` reads `w0[i+a]`; terms outside `[0,N)` are zero because the
initial row is zero-padded. ∎

This matches Round-7 Theorem 11/12; the new content used below is the
mask-SLP corollary and the reduction in Section 3.

### Theorem 2 (4-state mask DFA and mask SLP of size O(log N)) — proved

Fix `H >= 1`, `0 <= i,T < 2^H`, and define for `j in [0,2^H)`

```
m_{i,T}(j) = 1  iff  j >= i and (j - i) is a bitwise submask of T.
```

(a) **LSB-first 4-state DFA.**  Reading bits of `j` from `0` to `H-1`, the
state is `(borrow, bad) in {0,1}^2` starting at `(0,0)`.  At level `r`, with
bits `j_r, i_r, T_r` and
`t = j_r - i_r - borrow`, update `(borrow', bad')` where
`y_r = t mod 2`, `borrow' = 1[t < 0]`,
`bad' = bad OR (y_r = 1 AND T_r = 0)`.  After `H` levels accept iff
`borrow = bad = 0`.  This computes `m_{i,T}(j)` exactly.

(b) **GF(2) transition matrices.**  Let `A_r^{(b)}` be the 4x4 GF(2) matrix
with `A_r^{(b)}[s, s'] = 1` iff the level-`r` transition on bit `b` sends
state `s` to `s'`.  Determinism gives one 1 per row, and

```
m_{i,T}(j) = e_start^T A_0^{(j_0)} A_1^{(j_1)} ... A_{H-1}^{(j_{H-1})} e_accept,
```

with `e_start = e_{(0,0)}` and `e_accept = e_{(0,0)}` under the state
encoding `2*borrow + bad`.

(c) **Transpose to MSB-first and mask SLP.**  Transposing the scalar
product gives

```
m_{i,T}(j) = e_accept^T B_{H-1}^{(j_{H-1})} ... B_0^{(j_0)} e_start,
B_r^{(b)} = (A_r^{(b)})^T.
```

This is an MSB-first linear representation of dimension 4 with level-dependent
matrices.  For a row vector `alpha in GF(2)^4` and `ell >= 0`, let `W(ell,alpha)`
be the length-`2^ell` word of outputs over all `ell`-bit suffixes, in natural
order.  Then `W(0,alpha) = alpha · e_start` (one bit) and

```
W(ell, alpha) = cat( W(ell-1, alpha B_{ell-1}^{(0)}),
                     W(ell-1, alpha B_{ell-1}^{(1)}) ).
```

There are at most `16` row vectors per level, so memoizing `(ell, alpha)`
creates at most `16(H+1)` terminal/cat nodes plus a constant; the root is
`W(H, e_accept^T)`.  The expansion is exactly the mask word
`(m_{i,T}(0),...,m_{i,T}(2^H-1))`.

(d) **Query as two-SLP inner product.**  Pad the input SLP word `w0` on
`[0,N)` with `2^H - N` zeros on the right (using `O(H)` shared zero-block
nodes).  Then

```
w_T[i] = XOR_{j=0}^{2^H-1} w0_padded[j] * m_{i,T}(j),
```

which is the GF(2) inner product of two SLPs of sizes `O(g + H)` and
`O(16H)`.  Thus:

* on the canonical dyadic input class (Round-7 Theorem 4.1), the same
  4-state matrix contraction computes the inner product in `O(g + log N +
  log T)`;
* for arbitrary SLPs, arbitrary-SLP additive prediction is exactly the
  special case of **inner product of an arbitrary SLP with a constant-width
  dyadic level-dependent SLP** (a 2-automatic mask), not the general
  two-arbitrary-SLP inner-product problem.

**General additive rules.**  Round-7 Theorem 3/12 gives a 4-state LSB-first
carry/borrow DP `(borrow in {0,1}, carry in {-1,0})` for the coefficient
`c_T(i-j)` of any additive rule `D subset {-1,0,1}`; the same transposition
argument produces a 4-dimensional MSB-first linear representation and an
`O(16H)` mask SLP after folding high bits `>= H` (cost `O(H+log T)`) into
the acceptance vector.  Affine complements add the known scalar `s_T(D)`.
The exact implementation and finite batteries in this lane instantiate
Rule 102; the general-rule statement is by this transposition argument and
Round-7's checked carry DP (label: proved, with implementation validation
only for Rule 102 in this lane; see open risks).

**Verification.**  `check_mask_representations`: 10,040 exact checks, 0
failures (all `H=1..4`, all `i,T in [0,2^H)`, all `j`; DFA, GF(2) transition
matrices, and mask-SLP expansion all agree with the direct definition).
`check_two_slp_query`: 2,028 checks, 0 failures (mask-SLP dot product agrees
with Frobenius submask query on all words `N<=4` and selected `N=5..8`).
Mask SLP node-creation counts stayed below `16(H+1)+4` for all checked
instances.

---

## 3. Conditional lower bound: arbitrary-SLP Rule-102 prediction is ⊕P-hard

### Theorem 3 (⊕P-hardness of fixed Rule-102 prediction on the infinite line) — proved

There is a polynomial-time reduction that, given a Boolean circuit `C` with
`n` input bits and `m` gates of fan-in at most 2 (types NOT/AND/OR/XOR),
produces an SLP `G` of size `g = poly(m)`, length `N` with
`log N = poly(m)`, indices `i`, binary time `T` with `log T = poly(m)`, such
that for fixed Rule 102 on the zero-padded infinite line,

```
w_T[i] = parity of the number of input assignments x in {0,1}^n
         for which C(x) = 1.
```

Consequently, `poly(g, log N, log T)` arbitrary-SLP Rule-102 prediction
implies `P = ⊕P`.  Under the standard conjecture `P != ⊕P`, no such
algorithm exists.

The proof has four lemmas.

### Lemma 3.1 (Rule-102 query with `T = 2^H - 2^k` selects one residue class) — proved

Let `L = 2^k`, `0 <= B < L`, `N >= 1`, and choose `H` with
`2^H >= N + L + 1`.  Set `T = 2^H - L` and query cell `i = B` at time `T`.
For any finite word `x` of length `N` embedded by zero padding on the
infinite line,

```
Rule102_T(x)[B] = XOR_{j in [0,N), j == B (mod L)} x[j].
```

**Proof.**  The bits of `T = 2^H - 2^k` are `1` exactly at positions
`k, k+1, ..., H-1`.  By Theorem 1 the Rule-102 query XORs `x[B+a]` over all
submasks `a` of `T`.  A submask of `T` has bits `< k` zero and bits
`k..H-1` free, so `a = q*2^k` with `0 <= q < 2^{H-k}`.  Hence the selected
positions are `B + qL`.  Since `N <= 2^H - L - 1` and `0 <= B < L`, every
`j < N` with `j == B mod L` has `j = B + qL` with `q < 2^{H-k}`, so it is
selected; positions outside `[0,N)` are zero. ∎

### Lemma 3.2 (subset-sum gadget SLP) — proved

Given `q` nonnegative integers `a_1,...,a_q` and `L = 2^k`, one can construct
an SLP `G` of size `g = O(qk)` and length `N` with
`log N = O(q + k)` whose expansion `w` has `w[j] = 1` exactly at

```
P_q = { sum_{t in S} s_t : S subseteq [q] },
```

where the shifts `s_t` are superincreasing (`s_t >= len(v_{t-1})`) and
`s_t == a_t (mod L)` for all `t`.

**Construction.**  Set `v_0 = bit(1)`, `len(v_0)=1`.  For `t=1..q`, let
`s_t` be the smallest integer `>= len(v_{t-1})` with `s_t == a_t (mod L)`,
and let `p_t = s_t - len(v_{t-1}) in [0, L)`.  Build a zero block `Z_t` of
length `p_t` using shared power-of-two zero nodes, then set
`A_t = cat(v_{t-1}, Z_t)` and `v_t = cat(A_t, v_{t-1})`.  Let `G` have root
`v_q` (padding zero blocks are built in the same SLP).

**Proof.**  By induction, the 1-positions of `v_{t-1}` are
`P_{t-1} subset [0, len(v_{t-1}))`, and `s_t >= len(v_{t-1}) > max P_{t-1}`.
The left child `A_t` contains the 1s of `v_{t-1}` at the same offsets
`P_{t-1}` (followed by zeros).  The right child `v_{t-1}` starts at offset
`len(A_t) = s_t`, contributing `s_t + P_{t-1}`.  Since
`s_t > max P_{t-1}`, these sets are disjoint, so the 1-positions of `v_t` are
`P_t = P_{t-1} union (s_t + P_{t-1})`, which is exactly the subset-sum set
of `s_1,...,s_t` (all `2^t` sums distinct).  The residue of any such
position modulo `L` is `sum_{t in S} s_t mod L = sum_{t in S} a_t mod L`.
For grammar size: each stage adds `A_t`, `v_t` and at most `O(k)` zero-block
nodes; shared powers of two have total `O(k)` nodes, so `g = O(qk)`.  The
length recurrence is `L_t = s_t + L_{t-1} = 2 L_{t-1} + p_t < 2 L_{t-1} + L`
with `L_0=1`, hence `L_q < 2^q(1+L) = 2^{q+k+1}`, so
`log_2 N = O(q+k)`. ∎

### Lemma 3.3 (circuit -> 0/1 linear system, parsimoniously) — proved

Given a Boolean circuit `C` with `n` inputs, `m` gates (NOT/AND/OR/XOR) and
a designated output variable `z_out`, there is a 0/1 integer linear system
with `O(n+m)` binary variables and `O(n+m)` equations whose solutions are in
bijection with input assignments `x` satisfying `C(x)=1`.

**Construction.**  Variables are the `n` input bits and one output variable
per gate.  For each binary gate with inputs `x,y`, output `z`, and truth
table `f` on `{0,1}^2`, introduce four fresh selector variables
`s_{00},s_{01},s_{10},s_{11}` and equations

```
sum_{t in {00,01,10,11}} s_t = 1,
x = sum_{t: t_x = 1} s_t,
y = sum_{t: t_y = 1} s_t,
z = sum_{t: f(t) = 1} s_t.
```

For a NOT gate with input `x`, output `z`, introduce two selectors
`s_0,s_1`, with `s_0+s_1=1`, `x=s_1`, `z=s_0`.  Add the output equation
`z_out = 1`.

**Proof.**  Over 0/1 variables, `sum s_t = 1` forces exactly one selector to
be 1.  Then `x=sum_{t_x=1}s_t` and `y=sum_{t_y=1}s_t` force the selected
selector's index to equal `(x,y)`, so selectors are uniquely determined by
`(x,y)`, and `z` is forced to `f(x,y)`.  Since the circuit is acyclic, every
input assignment determines all gate and selector variables uniquely; the
system is satisfiable exactly when the output bit is 1.  Conversely any
solution gives a consistent gate evaluation. ∎

### Lemma 3.4 (0/1 linear system -> exact subset sum, parsimoniously) — proved

Given a 0/1 integer linear system with `V` variables and `E` equations
`sum_v c_{e,v} v = t_e` (`c_{e,v} in Z`), there is a subset-sum instance
with `2V` nonnegative integer weights `W_u`, target `W*`, and base `B`, such
that subsets summing to `W*` are in bijection with solutions of the system.
All weights have `O(E log B)` bits and `B` can be chosen constant when
coefficients are bounded.

**Construction.**  For each variable `v` add a complement variable `v'` and
the equation `v + v' = 1`.  In every original equation replace each negative
term `-a v` (`a>0`) by `+a v'` and add `a` to the right-hand side.  All
coefficients and right-hand sides are now nonnegative.  Let the resulting
system be `E'` equations; choose
`B > max_e (sum_v coeff(e,v))` and `B > max_e t_e`.  For each variable/item
`u` define `W_u = sum_{e=0}^{E'-1} coeff(e,u) B^e`, and define
`W* = sum_{e=0}^{E'-1} t_e B^e`.

**Proof.**  `v+v'=1` gives `v' = 1-v`; substituting proves the
nonnegative system is equivalent to the original one and has the same
solutions on the original variables (each variable pair independently has
exactly one selected).  For any subset `S` of items,
`sum_{u in S} W_u = sum_e D_e B^e` with `D_e = sum_{u in S} coeff(e,u)`.
Because every `D_e <= sum_u coeff(e,u) < B` and every `t_e < B`, there is no
carry between base-`B` digits.  Hence integer equality to `W*` holds iff
`D_e = t_e` for all `e`, i.e. iff the selected 0/1 variables satisfy all
equations. ∎

### Proof of Theorem 3 and parameters

Apply Lemma 3.3 to `C` to obtain a 0/1 linear system with
`V = O(n+m)` variables and `E = O(n+m)` equations; all coefficients are
small (at most 4 in the selector equation, at most 3 in the input equations,
at most 2 in complement/output equations), so `B <= 5`.  Apply Lemma 3.4 to
obtain `q = 2V = O(n+m)` weights `a_1,...,a_q` and target `W0`, each having
`O(E log B) = O(n+m)` bits; let `k` be one more than
`max(bitlength(W0), bitlength(sum a_t))`, so `L = 2^k > sum a_t` and
`L > W0`.  Apply Lemma 3.2 to construct the SLP `G` of size
`g = O(qk) = poly(m)` and length `N` with `log N = O(q+k) = poly(m)`.
Choose `H` with `2^H >= N + L + 1` (so `log T = H = O(q+k) = poly(m)`), set
`T = 2^H - L`, and query cell `i = W0` (binary length `k = poly(m)`).

By Lemma 3.1 the query XORs the word bits at all positions `j < N` with
`j == W0 (mod L)`.  The only 1-bits of the SLP word occur at the subset-sum
positions from Lemma 3.2, whose residues mod `L` are the subset sums of the
weights `a_t`.  Since every subset sum is `< L` and `W0 < L`, congruence
`sum_{t in S} a_t == W0 (mod L)` is equivalent to exact equality
`sum_{t in S} a_t = W0`.  By Lemma 3.4 these subsets are in bijection with
solutions of the 0/1 system, and by Lemma 3.3 with input assignments
satisfying `C`.  Thus the query bit is the parity of satisfying assignments
of `C`.  Every construction step is polynomial-time and the resulting
`g, log N, log T, log i` are polynomial in the circuit size. ∎

**Corollaries.**

* **No poly algorithm under `P != ⊕P`.**  If an algorithm solves fixed
  Rule-102 prediction in time `poly(g, log N, log T)`, composing with the
  reduction gives a polynomial-time algorithm for `⊕CircuitSAT` (parity of
  satisfying assignments of Boolean circuits), a `⊕P`-complete problem.
  Hence `P = ⊕P`.  Contradiction under the standard conjecture.
* **Affine complements.**  Rule 153 = `255 - 102` is the affine complement
  of Rule 102 with the same linear part (we should verify the complement
  convention; in Round 7 complement of linear rule 102 is 153, and the
  affine constant is `s_T(D)` with `|D|=2` even, so `s_T(D)=1` for all
  `T>=1`).  On the infinite line, affine output = linear output XOR known
  `s_T(D)`, so hardness carries over to Rule 153 by flipping the answer for
  `T>=1`.  Rule 60/195 are the left/right mirrors and inherit hardness by
  reflecting positions/query index.
* **Why canonical dyadic does not contradict this.**  The SLP constructed in
  Lemma 3.2 has shifts `s_t >= len(v_{t-1})` and arbitrary padding; its
  lengths are not powers of two and its root is not canonical dyadic
  (`is_canonical_dyadic_slp` false on the all-residues members and the
  gadget has `cat` nodes with unequal children).  Round-7 Theorem 4.1's
  `O(g + H + log T)` algorithm applies only to canonical dyadic grammars
  and is therefore untouched.
* **Model sensitivity.**  The reduction uses binary `T` (bit pattern
  `2^H - L` has `H-k` ones; if `T` were unary, enumeration of `T` positions
  is polynomial in the input size and the hardness disappears); it uses the
  zero-padded infinite line so that positions outside `[0,N)` are zero; it
  uses a fixed rule, so even `R`-fixed prediction is hard.  No ring or open
  boundary claim is made.

---

## 4. Obstructions to natural shift-invariant and offset-residue DPs

These results explain *why* the natural automatic-kernel / linear-
representation DP that succeeds for canonical dyadic grammars does not
extend to arbitrary SLP offsets.  They are obstruction theorems for stated
DP classes; the universal conditional lower bound is Theorem 3.

### Theorem 4 (cyclic shift-span dimension of the subcube mask) — proved

Let `N = 2^H`, `0 <= T < N`, and let `m_T in GF(2)^N` be the subcube mask
`m_T(j) = 1` iff `j` is a bitwise submask of `T`.  The dimension over GF(2)
of the span of all cyclic shifts of `m_T` is exactly `N - T`.

**Proof.**  Identify `m_T` with the polynomial
`M_T(x) = sum_{j=0}^{N-1} m_T(j) x^j in R = GF(2)[x]/(x^N - 1)`.  The cyclic
shift span is the principal ideal `(M_T)` in `R`, so its dimension is
`N - deg(gcd(M_T, x^N - 1))`.  Since `N=2^H` and the field has
characteristic 2, `x^N - 1 = x^N + 1 = (x+1)^N`.  Also

```
M_T(x) = sum_{a subseteq T} x^a
       = product_{r: T_r=1}(1 + x^{2^r})
       = product_{r: T_r=1}(1 + x)^{2^r}
       = (1+x)^{sum_{r:T_r=1} 2^r}
       = (1+x)^T
```

in `R` (Frobenius `(1+x)^{2^r} = 1 + x^{2^r}`).  For `T < N`,
`gcd((1+x)^T, (1+x)^N) = (1+x)^T`, of degree `T`; hence the shift span has
dimension `N-T`. ∎

**Consequence (linear-representation obstruction).**  For any fixed linear
representation that is closed under all translates of the mask (the natural
bottom-up DP state for handling arbitrary SLP offsets by a shift-invariant
monoid/linear summary), the state dimension must be at least the shift-span
dimension `N-T`.  At `T = N/2` this is `N/2`, exponential in `g` for a
polylog-size mask SLP.  Thus the Round-7 canonical-dyadic 4-state
contraction cannot be extended to arbitrary offsets by any fixed-`D`
translate-closed linear summary with `D < N-T`.  (This does not exclude
algorithms that use the grammar structure in a non-shift-invariant way; that
is the role of Theorem 3.)

**Exact verification.**  `check_obstructions` verified
`cyclic_shift_span_rank(subcube_indicator_word(H,T)) == N-T` for all
`H=1..4` and all `T in [0,2^H)` (30 rank checks), 0 failures; sample rows
are in `examples.shift_span_table`.

### Theorem 5 (all-residues node family) — proved for the construction; exact table for k<=5

For every `k >= 1`, `L = 2^k`, there is an SLP of size `g = O(k^2)` and
length `N = O(L^2)` containing a node `u` of length `L` that occurs at
offsets covering **all `L` residues modulo `L`**.

**Construction.**  Let `u = cat(bit(1), zero_block(L-1))`, length `L`, with
its unique 1 at offset 0.  Set `v_0 = u` and `cur_len = L`.  For
`t = 1..k`, let `r_t = 2^{t-1} mod L`, let `s_t` be the smallest integer
`>= cur_len` with `s_t == r_t (mod L)`, and set
`v_t = cat(cat(v_{t-1}, zero_block(s_t - cur_len)), v_{t-1})`.  Update
`cur_len = s_t + cur_len`.

**Proof.**  By induction the occurrences of `u` in `v_{t-1}` have offsets
`P_{t-1}` all distinct and `< cur_len`.  In `v_t`, the left child contributes
`P_{t-1}` and the right child contributes `s_t + P_{t-1}`; since
`s_t >= cur_len > max P_{t-1}`, the union is disjoint and has twice as many
elements.  Modulo `L`, `P_t = P_{t-1} union (r_t + P_{t-1})`.  Since
`r_t = 2^{t-1}` for `t=1..k`, the subset sums of `{2^{0},...,2^{k-1}}`
modulo `2^k` cover all residues, so `P_k` covers all residues mod `L`.  Each
stage uses `O(1)` graph nodes plus a zero block of length `< L`, which uses
`O(k)` nodes with shared powers of two; the base node uses `O(k)` nodes, so
`g = O(k^2)` (the observed exact sizes for `k=1..5` are `5,9,13,17,21`, i.e.
`4k+1`).  The length recurrence gives `N = O(2^{2k}) = O(L^2)`. ∎

**Obstruction consequence.**  A bottom-up DP that assigns each grammar node
a state per offset residue mod `len(node)` needs `L = 2^k` states for this
node, while `g = O(k^2)`; i.e. `2^{Theta(sqrt(g))}` states, not poly(g).
Combined with Theorem 4 this shows why neither a fixed shift representation
nor a polynomial offset-residue table suffices.  The family is explicitly
non-canonical-dyadic (`is_canonical_dyadic_slp` false for all checked `k`),
as expected from the canonical-dyadic positive theorem.  Again this is not a
universal lower bound; Theorem 3 supplies the conditional universal one.

**Exact verification.**  `check_obstructions` for `k=1..5` verified:
occurrence count equals `L`, all `L` residues attained, a node of length `L`
exists, the grammar is not canonical dyadic, and `g <= 8k+8`
(5 witness rows, 25 checks), 0 failures.

---

## 5. Exact bounded verification summary

`python3 -m experiments.round8_additive_theory.run_all` reproduces
`data/results.json` and `manifest.json` deterministically (SHA-256 of
results and source files recorded; tests verify hashes and check counts).
All batteries are exact integer/GF(2)/boolean computations with declared
caps:

| battery | scope / cap | checks | failures |
|---|---|---:|---:|
| `rule102_submask_formula` | all words `N=1..5`, `T=0..6`, `i=-1..N` vs direct cone | 2,674 | 0 |
| `mask_representations` | `H=1..4`, all `i,T,j`; 4-state DFA, GF(2) matrices, transposed mask SLP vs direct mask | 10,040 | 0 |
| `two_slp_query` | all words `N<=4`, selected words `N=5..8`, `T=0..5`, `i=0..N`; mask-SLP dot product vs Frobenius query | 2,028 | 0 |
| `subset_sum_slp_gadget` | `k=1..3`, small weight multisets incl. repeated weights; positions/residues/shift inequalities + Rule-102 query reduction vs brute subset parity | 333 | 0 |
| `circuit_surrogate` | tiny circuits NOT/AND/XOR/NOT-NOT, exact parity and exact solution counts vs subset counts, plus buggy-vs-corrected allocator witness | 14 | 0 |
| `obstructions` | shift-span rank formula for `H=1..4`, all `T`; all-residues family `k=1..5` | 55 | 0 |
| **total** | | **15,144** | **0** |

Representative exact example (`examples.circuit_reduction_example`): a
1-input NOT circuit with output=1 produces `k=14`, `8` linear variables,
`8` subset items, target `3280`, SLP size `g=71`, SLP length `N=252,294`
(`log2 N` bit length 18), `H=19`, binary `T=2^H-2^k` with bit length 19,
Frobenius support size `32`; the independent point-query evaluation gives
Rule-102 query `1`, matching circuit parity `1` and subset parity `1`.
This illustrates the reduction's blow-up: `g` and `log N` are small
(polynomial) while `N` is exponential in the circuit size, exactly the
regime where a `poly(g, log N, log T)` algorithm would be surprisingly
strong.

Representative subset-sum reduction example (`weights=[1,1,2]`, `k=3`,
`L=8`): the gadget SLP has `g=11`, length `N=29`, shifts `[1,9,18]` with
pads `[0,7,7]` and residues `[1,1,2] mod 8`; the 8 one-positions have
residues `[0,1,1,2,2,3,3,4]` (residues 0..4 with multiplicities 1,2,2,2,1),
and the queried parities match brute subset parity for all `B=0..7`:
parities are `1` at `B=0,4` and `0` elsewhere (see `results.json`).
Repeated weights exercise non-injective subset sums modulo `L`; distinctness
of positions is maintained by the superincreasing shifts.

The exact examples also include:
* `surrogate_collision_witness`: the two-NOT circuit
  `NOT(x1)->2; NOT(x0)->3, out=3` has circuit parity `0`; the **buggy**
  prototype allocator gave subset parity `1` (a mismatch), while the
  corrected allocator gives `0`.  This is preserved as a refuted candidate
  counterexample (see Section 6).
* `all_residues_table`: `k=1..5` rows `(L,g,length) = (2,5,5), (4,9,19),
  (8,13,71), (16,17,271), (32,21,1055)` with all residues covered and
  `canonical_dyadic=false`.

---

## 6. Negative results, corrections, and rejected candidates

1. **Initial surrogate-encoding mismatch was an implementation bug, not a
   counterexample.**  An early inline prototype of the
   circuit -> 0/1 linear system -> subset-sum surrogate allocated selector
   ids starting at `next_var = n_inputs` while gate output variables were
   already pre-assigned ids `2,3`.  On the circuit
   `NOT(x1)->2; NOT(x0)->3, output=3` this collided selectors with outputs
   and produced subset-sum parity `1` against brute circuit parity `0`.
   Fixing allocation to `next_var = max_var + 1` removes the collision:
   circuit parity `0`, subset parity `0` (16 items; exact count match).
   This is recorded in `core.linear_system_from_circuit` comments,
   `examples.surrogate_collision_witness`, and `checks.check_circuit_surrogate`.
   No theorem relies on the buggy encoding; the corrected encoding is
   validated by exact parity and count checks on NOT, AND, XOR and NOT-NOT
   circuits.
2. **No ring/open-boundary claim.**  The lower bound uses the zero-padded
   infinite line.  Ring wrap-around and absorbing-zero open boundaries are
   different query functions; Round-7 boundary witnesses already show line
   formulas can fail there.  Whether ring/open variants are also ⊕P-hard is
   left open.
3. **No unary-`T` hardness.**  If `T` is unary in the input, enumerating
   submasks/support is polynomial in `|T|`; the reduction's binary time
   `T = 2^H - 2^k` has exponentially large value with polynomial bit length,
   so binary `T` is essential.  This matches Round-7/7B's distinction
   between unary P-completeness and binary-`T` compressed hardness.
4. **The all-residues and shift-span results are not universal lower
   bounds.**  They show that two natural polynomial-state DP families
   (fixed translate-closed linear summaries, and per-offset-residue tables)
   must have super-polynomial state for these inputs.  They do not exclude
   all algorithms; only Theorem 3 (conditional on `P != ⊕P`) does.
5. **Finite checks are bounded evidence.**  The 15,144 checks validate small
   instances and the surrogate reduction; they do not establish asymptotic
   claims by fitting.  All asymptotic statements (`g=O(qk)`,
   `log N=O(q+k)`, `g=O(k^2)`, `N=O(L^2)`, shift-span dimension `N-T`) are
   proved structurally in Sections 2–4.
6. **Mask-SLP construction general-additive scope.**  The transposed 4-state
   argument applies to all additive rules via Round-7's 4-state carry/borrow
   automaton, but this lane's exact mask-SLP code and finite batteries
   instantiate Rule 102 only.  General-rule mask DFA/SLP implementation and
   exhaustive validation remain an open implementation risk (the proof is
   by the transposition argument).

---

## 7. Strongest objection, open risks, and next steps

**Strongest objection.**  The main negative theorem is conditional on
`P != ⊕P`.  It is not an unconditional time lower bound, and it does not
rule out special-case algorithms outside its model: canonical dyadic SLPs
(Round-7 positive theorem), bounded-support/time regimes, periodic rows,
monomial rules (170/204), or other boundaries.  Conversely, the positive
mask-SLP theorem does not yield an algorithm for arbitrary SLP inner
product; it isolates the exact open algorithmic question and shows (by
Theorem 3) that a polynomial algorithm for it would collapse `P` and `⊕P`.
A reader who rejects `P != ⊕P` as a hypothesis should read Theorem 3 as a
parsimonious reduction showing arbitrary-SLP Rule-102 prediction is
`⊕P`-hard, not as an unconditional impossibility theorem.

**Other open risks.**
* Verify the reduction's implementation end-to-end on a circuit with
  multiple gates/levels (this lane checked tiny circuits and the NOT full
  chain via point queries; the general reduction proof is symbolic).
* Determine whether the `⊕P`-hardness holds for ring and open boundaries,
  and whether it holds for every non-monomial additive rule (60/90/102/150)
  via explicit position/coefficient reflections rather than only Rule 102.
* Implement and exhaustively check the general-additive 4-state mask SLP
  (all 8 additive rules, affine constants) to close the implementation gap
  left by the proof-level transposition statement.
* Check whether there is a finer unconditional lower bound in a natural
  restricted model (e.g., pointer-inspection with preprocessing, or
  algebraic linear-summary algorithms) matching Theorem 4/5.
* Cross-check novelty/source status: Round-7 source audit found no prior
  theorem for SLP-compressed CA prediction; the `⊕P`-hardness reduction here
  is self-contained, and an independent source audit should search for
  prior `⊕P`/parsimonious reductions to subset-sum and SLP-position masks.

**Next experiments (other lanes).**
* A2: implement exact algorithms for the regimes not excluded (canonical
  dyadic, periodic, bounded support, monomial) and compare operation counts
  against the new lower-bound instance sizes.
* A3: independently verify the circuit -> linear system -> subset-sum ->
  Rule-102 reduction and explore ring/open/rule-60 mirrors.
* A4: boundary/encoding audit: binary vs unary `T`, ring vs zero-padded
  line, hash-consing/serialization, fixed vs uniform rule, and affine
  complement constant.
* A5: adversarial replay of the 15,144 checks and the surrogate collision
  correction; challenge whether Theorem 3's use of base-`B` no-carry packing
  and selector uniqueness has any edge cases (e.g., zero-input circuits,
  unused input variables, fan-out, constant outputs).


---

## 8. Integration edge-case correction (A5 follow-up)

The independent A5 replay (`experiments/round8_additive_adv/a1_audit.py`,
commit `ea868e4`) found one no-gate edge defect in the initial landed
`linear_system_from_circuit`: when `gates=[]`, the variable count was
`output_var + 1`, omitting higher-indexed inputs (witness
`n_inputs=2, gates=[], output_var=0`: circuit parity 0/count 2 vs landed
subset parity 1/count 1).  The implementation now requires a no-gate output
to be an input variable and uses `num_vars = n_inputs`; the witness gives
subset parity 0 / count 2, matching the circuit.  All other reduction
statements, the 15,144 pinned checks, and the manifest were regenerated
after this fix; A5/X1 independently reproduced the repaired replay.
