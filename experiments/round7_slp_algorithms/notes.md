# Lane 5 — Exact compressed initial-row SLP random access and additive/affine ECA prediction (Round 7)

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything in this lane is exact integer, boolean,
or GF(2) arithmetic.  No floating point, random sampling, numerical SVD, or
wall-clock timing is used.  All tables and check counts below are reproduced
deterministically by

```
python3 -m experiments.round7_slp_algorithms.run_all
python3 -m pytest -q tests/test_round7_slp_algorithms.py
```

`run_all` writes `experiments/round7_slp_algorithms/data/results.json` and
`experiments/round7_slp_algorithms/manifest.json` (SHA-256 of results and
source files, bytes, parameters).  Finite checks are bounded verification with
explicit caps; asymptotic statements are proved structural formulas from the
algorithms below, not fits to the finite tables.

---

## 0. Object, models, and declared cost units

### 0.1 Initial-row straight-line programs

A binary-concatenation SLP has terminal nodes (`bit`, length 1) and
concatenation nodes (`cat(a,b)`, length `len(a)+len(b)`), with all references
to earlier nodes and a root.  Grammar nodes are hash-consed by `(op, bit)` or
`(op, left, right)` when convenient; sharing is program-level.  The declared
serialization convention (matching Round-6 lane 6 for direct comparability) is:

- terminal: 2-bit opcode + 1 value bit = 3 bits;
- `cat`: 2-bit opcode + two child references of `R = max(1, ceil_log2(g))` bits
  where `g` is the number of reachable nodes (dead nodes are renumbered out);
- root reference: `R` bits;
- length header: `ceil_log2(N+1)` bits;
- total `program_bits = node_bits + R + length_header`; the expanded row's
  explicit bits are `N` (plus the same length header when comparing tables).

A grammar is **canonical dyadic** iff the root length is `N = 2^H` and every
`cat` has two equal-length power-of-two children.  A dyadic node of length
`2^h` is aligned to a dyadic interval of positions and has height `h` (leaf
height 0).  A root of non-power-of-two length can never be canonical dyadic.
An arbitrary SLP need be neither balanced nor dyadic: the left-fold grammar
on an `N`-bit word has depth `N`, while the balanced builder has depth
`ceil_log2(N)+1`; the balanced builder is canonical dyadic only when `N` is a
power of two.  Balancing arbitrary SLPs to `O(log N)` depth is cited prior
work (Ganardi–Jeż–Lohrey, FOCS 2019; Round-6 lane-6 notes) and is **not**
implemented or claimed here.

### 0.2 Additive and affine elementary CA

Calibration convention: `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`.
A rule is **affine** iff `f_r(l,c,h) = A*l XOR B*c XOR C*h XOR E` for bits
`A,B,C,E`; **additive** means `E=0`.  Exactly 16 of the 256 elementary rules
are affine: the 8 additive rules `{0,60,90,102,150,170,204,240}` and their
complements (the 8 affine non-linear rules)
`{15,51,85,105,153,165,195,255}`.  This is checked exhaustively
(`rule_classification`: 394 checks, 0 failures).

For an additive rule let `p(S) = sum_{d in D} S^d` with
`D subset {-1,0,1}`; one update is `y_i = XOR_{d in D} x_{i-d}`.  The
coefficient-to-exponent convention is `d=-1` for the right neighbour
`x_{i+1}`, `d=0` for centre, `d=1` for left neighbour.  The mapping is:

| rule | `D` | rule | `D` |
|---|---|---|---|
| 0 | empty | 150 | `{-1,0,1}` |
| 60 | `{0,1}` | 170 | `{-1}` |
| 90 | `{-1,1}` | 204 | `{0}` |
| 102 | `{-1,0}` | 240 | `{1}` |

An affine rule has update `x' = p(S)x + 1` (constant bit 1 added at every
updated cell), using its linear part `D`.  The affine complement of rule `r`
has linear part rule `255 - r` (`r XOR 255`).

### 0.3 Boundary models and query problem

- **`ring`**: finite periodic ring of width `N`; indices mod `N`.
- **`infinite`**: infinite line, initial row supported on `[0,N)` and zero
  outside; local rule applied everywhere (so an affine constant creates the
  uniform background after one step).
- **`open`**: finite block `[0,N)` with cells outside the block fixed to zero
  at every time step (absorbing zero boundary).

Query: given a fixed affine rule `r`, a time `T >= 0` (binary input in the
general problem; here Python big integers), target cell `i`, and an initial
row given by an SLP of size `g` and length `N`, determine the exact output bit.
The central positive algorithm additionally requires a canonical dyadic
grammar and applies to `ring` with `N=2^H` or to `infinite` with a dyadic row
of length `2^H`.

### 0.4 Cost units and caps

We count, exactly and separately:

- SLP node inspections (root-to-leaf descent visits, including the leaf);
- declared program/table/transition/matrix memory bits;
- GF(2) 4x4 matrix multiplications and selected-row operations;
- Frobenius support size, pair updates, SLP point queries, SLP node visits,
  and XOR operations;
- explicit expansion row bits and local rule evaluations for the baseline;
- generic cone computed cells / rule evaluations / base queries;
- `(p+1)x(p+1)` matrix multiplications for the periodic-row formula.

No wall-clock time is used in any certificate.  Deterministic caps:
`max_terms` (default 200,000), `max_updates` (20,000,000), cone
`max_cells` (with `T+1 <= max_cells` checked up front), baseline
`max_len/max_steps`; exceeding a cap raises `ResourceLimitError` explicitly.
The `T+1 <= max_cells` cone check also prevents Python recursion overflow.

---

## 1. Classification and affine constant accumulation (proved)

**Theorem 1.1 (affine classification).**  For the 256 elementary rules under
`f_r(l,c,h) = (r >> (4l+2c+h)) & 1`, exactly 16 are affine: the 8 additive
rules and their complements.  For each affine rule the coefficients `(A,B,C,E)`
are uniquely `E=f(0,0,0)`, `A=f(1,0,0) XOR E`, `B=f(0,1,0) XOR E`,
`C=f(0,0,1) XOR E`, and affineity is equivalent to matching all 8 inputs.
The polynomial terms `D` are recovered from `(A,B,C,E)` as
`d=-1` iff `C=1`, `d=0` iff `B=1`, `d=1` iff `A=1`; for the 8 additive rules
this matches the Round-6 lane-5 table exactly.

**Theorem 1.2 (affine constant on ring/infinite line).**  Let `m = |D| mod 2`.
On a ring (or on the infinite line with the uniform all-ones background `U`),
`p(S)U = m U` because every shift of `U` is `U`.  For the affine update
`x_{t+1} = p(S)x_t + U`,
\[
x_T = p(S)^T x_0 + s_T(D)\,U,\qquad
s_T(D) = \sum_{k=0}^{T-1} m^k =
\begin{cases}
0 & T=0,\\
1 & m=0,\ T\ge 1,\\
T \bmod 2 & m=1.
\end{cases}
\]
Thus affine prediction on `ring`/`infinite` reduces exactly to the linear
prediction plus the known scalar `s_T(D)`.  On the `open` block, `p(S)` is not
circulant: `L(1)` is not `m*1` at the boundaries, so `s_T(D)` is not uniform;
no closed affine-constant formula is claimed for `open`.  The open model is
handled exactly by the bounded generic cone reference.

Evidence: `rule_classification` 394 checks, 0 failures; affine constant
formula checked against brute difference (linear vs affine) for all 16 affine
rules and `T=0..5` inside the small exhaustive batteries; `edge_case_rows`
records `(rule, D, |D| mod 2, T, s_T)` witnesses.

---

## 2. SLP random access and canonical shapes (proved/exact)

For any binary SLP, a point query descends from the root, comparing the target
position with the left child length and subtracting on right moves.  It
inspects exactly the root-to-leaf path length (including the terminal leaf),
at most the unfolded parse-tree depth `<= g` (and at most `g` nodes; worst case
attained by a doubling/left-chain grammar), and does not expand the row.
Hash-consed DAG reuse does not change the query path count of a single query.
Declared program bits use the encoding of §0.1.

A canonical dyadic grammar root has height `H` and every query visits exactly
`H+1` nodes; balanced `slp_from_word` on a power-of-two length is canonical
dyadic, while left-fold and arbitrary `slp_delta` grammars on the same row can
be non-dyadic and have larger depth/visits.  Selected exact shape fixtures:

| `N` | grammar | nodes | depth | program bits | max query visits | canonical |
|---:|---|---:|---:|---:|---:|---|
| 4 | balanced | 5 | 3 | 36 | 3 | yes |
| 4 | left_fold | 5 | 4 | 36 | 4 | no |
| 4 | arbitrary_delta_last | 5 | 4 | 36 | 4 | no |
| 5 | balanced | 6 | 4 | 44 | 4 | no |
| 5 | left_fold | 6 | 5 | 44 | 5 | no |
| 8 | balanced | 8 | 4 | 61 | 4 | yes |
| 8 | left_fold | 9 | 8 | 84 | 8 | no |
| 12 | balanced | 12 | 5 | 114 | 5 | no |
| 12 | left_fold | 13 | 12 | 124 | 12 | no |
| 16 | balanced | 13 | 5 | 125 | 5 | yes |

For small rows the declared program bits exceed explicit row bits (e.g., 36
vs 4 at `N=4`, 44 vs 5 at `N=5`); that small-instance overhead is real and
reported.  For the canonical dyadic delta grammar `dyadic_delta(H,pos)` the
first height where program bits are smaller than the explicit row is `H=8`
(200 vs 256 bits; `H=16` 463 vs 65,536 bits).

Evidence: `slp_random_access` 1,301 checks, 0 failures (expansion equality for
all cells, builder semantics, visit bounds, canonical flag conditions,
program-bit sum identities); `grammar_shapes` and `non_dyadic_boundary_rows`
record exact fixtures.

---

## 3. Exact coefficient carry automaton and large-N/T delta formulas (proved)

Fix an additive rule `D subset {-1,0,1}` and time `T`.  By Frobenius over
GF(2), `p(S)^T = product_{j: bit_j(T)=1} p(S^{2^j})`; the coefficient
`c_T(x)` of `S^x` is the parity of choices `d_j in D` (or `d_j=0` when `T_j=0`)
such that `sum_j d_j 2^j = x` on the integer line (and modulo `N` on a
dyadic ring).  Process bits from least significant upward, matching the bits
`x_r` of `x`.  Maintain the integer carry `c` of
`S_r = x_{<r} + c 2^r`; a choice `d_r` is valid iff
`(c + d_r) mod 2 = x_r`, and updates `c' = (c + d_r - x_r)/2`.  Because
`D subset {-1,0,1}` and `x_r in {0,1}`, starting from `c=0` the reachable
carry set is exactly `{-1,0}`:
\[
c\in\{-1,0\},\ d\in\{-1,0,1\} \implies c'\in\{-1,0\}
\]
for every parity-valid transition.  Thus the coefficient computation is a
parity DP over two carry states, equivalently a 4-state automaton when the
borrow bit of the subtraction `x = i - j` is carried along for a position
query.

- **Infinite line:** iterate through all bits of `T` and the two's-complement
  bits of `x` (length `L = max(bitlen(T), bitlen(|x|)+2) + O(1)`); accept when
  the final carry equals `-sign(x)`.  Cost `O(log T + log |x|)` bit steps.
- **Dyadic ring `N=2^H`:** process the low `H` bits matching `x mod N`, then
  sum over all final carries (all exponents `x + cN` are congruent mod N).
  For `j >= H`, `d 2^j` is a multiple of `N`, so `p(S^{2^j})` acts as the
  scalar `m = |D| mod 2`: if `m=0` and `T` has any bit `>= H`, the ring
  polynomial is identically zero; if `m=1`, those bits act as the identity.
  Cost `O(H + log T)` bit steps (`O(H)` after reading the needed bits).

Independent closed forms implemented and compared on huge times for six
additive rules (no independent subcube closed form is claimed here for Rule
150; Rule 150 is cross-checked against term enumeration at moderate `T` and
against the dyadic matrix path):

- Rule 90 infinite line: `c_T(x)=1` iff `|x|<=T`, `T-x` even,
  `s=(T-x)/2 in [0,T]`, and `(s & ~T)==0` (Lucas/signed-binary criterion).
- Rule 60: `0<=x<=T` and `(x & ~T)==0`; Rule 102: `-T<=x<=0` and
  `((-x) & ~T)==0`.
- Rules 170/204/240/0: `x=-T`, `x=0`, `x=T`, and `(T=0 and x=0)`.

**Delta-row formula.**  For an initial delta at `seed_pos` on a ring
`N=2^H` or on the infinite line, linear output at `i` is
`c_T(i-seed_pos)` (ring: modulo `N` representative) and affine output adds
`s_T(D)`.  This gives an `O(log T + log N)` exact prediction for huge `N,T`
where expansion is impossible.  `predict_delta_formula` implements it.

Evidence: `large_formulas` 8,701 checks, 0 failures (closed forms vs scalar
carry DP at times up to ~96 bits, Rule 150 scalar vs terms, periodic formulas,
affine delta formulas vs brute at small sizes, huge dyadic closed-form
comparisons for `T < N/2`).

---

## 4. Canonical dyadic matrix contraction: positive `poly(g, log N, log T)` result (proved)

**Theorem 4.1 (canonical dyadic exact query).**  Let `r` be an affine
radius-one elementary rule with linear polynomial terms `D subset {-1,0,1}`.
Let the initial row be given by a canonical dyadic grammar of size `g` with
root length `N=2^H`, interpreted as a ring (or as an infinite-line row
supported on `[0,2^H)` with zero padding).  Then the exact query bit at any
`i` and any binary `T` is computable in
\[
O(g + H + \log T) = O(g + \log N + \log T)
\]
GF(2) row operations with 4x4 matrices (constant state count), without
expanding the row or the CA cone.  Declared working memory is
`16 g + 32 H + 16` bits (one 4x4 GF(2) matrix per reachable grammar node, two
transition matrices per low bit level, plus a small folded acceptance vector).
The additive/affine constant is added by Theorem 1.2.

**Construction.**  Use the four states `(b,c)` with borrow `b in {0,1}` and
carry `c in {-1,0}` of §3.

1. For each low bit level `r=0,...,H-1`, target bit `i_r`, time bit `T_r`, and
   variable position bit `j_r in {0,1}`, build the 4x4 GF(2) transition matrix
   `A_r^{j_r}`.  The subtraction `x = i - j` gives
   `t = i_r - j_r - b`, `x_r = t mod 2`, `b' = 1[t<0]`; for each `d in D`
   (or `d=0` if `T_r=0`) with `(c+d-x_r)` even, add the transition to
   `(b', (c+d-x_r)/2)`.  Multiple digits to the same destination cancel mod 2.
2. For a **ring**, the acceptance vector after the `H` low bits is the all-ones
   vector over the 4 states (all final carries and borrows are summed), and
   the high-time-bit factor of §3 is applied as a scalar multiplier.  If the
   factor is zero (`|D|` even and `T>>H != 0`), the linear result is zero
   immediately.
3. For the **infinite line**, build the high-level transitions for bits
   `r = H,...,L-1` with `j_r=0` and the fixed bits of `i`, using a large
   enough `L = max(H, bitlen(T)+1, bitlen(|i|+2^H)+1) + 4`.  At level `L`
   accept states with final carry `c = -sign(x)`, where
   `sign(x)=1` if `i<0` else final borrow `b`; fold these transitions
   backwards from `r=L-1` down to `H` into a 4-state column vector `v`.
4. For each reachable grammar node `u`, compute a 4x4 GF(2) matrix `M_u`.
   A terminal bit `value` has `M_u = value * I_4`.  For a canonical `cat` node
   of height `h` with left/right children `u_L,u_R`, positions in the left
   child have the top low bit `j_{h-1}=0` and right child `j_{h-1}=1`; hence
   \[
   M_u = M_{u_L} A_{h-1}^{0} + M_{u_R} A_{h-1}^{1}
   \]
   over GF(2).  The root matrix sums over all positions; the answer is the
   scalar `e_start^T M_root v` with start state `(0,0)`.  Hash-consed grammar
   nodes are processed once in topological order; each `cat` costs two 4x4
   GF(2) multiplications.

**Correctness proof sketch.**  By induction on `h`, `M_u[p,q]` is the parity
of positions `j` in the dyadic block of `u` whose expansion bit is 1 and whose
low `h` bits send automaton state `p` to `q` through the level-specific
transitions.  At the root, `e_start` is the state before reading position bits
and `v` is the acceptance predicate of §3 after all remaining high bits; the
contraction is exactly the parity of positions with nonzero coefficient
`c_T(i-j)`, i.e. the CA output bit.  All operations are GF(2), so this is
exact.  The cost is one terminal matrix per terminal, two 4x4 matmuls per
`cat` node, `O(H)` transition construction, and `O(log T + H)` high-level
folding; constants are independent of `N` and `T`.

### 4.1 Huge-`N/T` validation (expansion impossible)

Canonical dyadic delta rows of height `H=16..128` and times with 15..127 bits
were compared against the exact delta formula (`predict_delta_formula`) and
independent closed forms where available.  Representative exact rows:

| H | rule | T bits | grammar nodes | program bits | explicit row bits | fast node evals | fast matmuls | declared mem bits | agrees |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 16 | 90 | 15 | 33 | 463 | 65,536 | 33 | 62 | 1,056 | yes |
| 32 | 90 | 31 | 65 | 1,054 | 4,294,967,296 | 65 | 126 | 2,080 | yes |
| 64 | 90 | 63 | 129 | 2,365 | 18,446,744,073,709,551,616 | 129 | 254 | 4,128 | yes |
| 64 | 150 | 63 | 129 | 2,365 | 18,446,744,073,709,551,616 | 129 | 254 | 4,128 | yes |
| 96 | 60 | 95 | 193 | 3,549 | 79,228,162,514,264,337,593,543,950,336 | 193 | 382 | 6,176 | yes |
| 128 | 204 | 127 | 257 | 5,244 | 340,282,366,920,938,463,463,374,607,431,768,211,456 | 257 | 510 | 8,224 | yes |

The declared memory bits follow the formula exactly (`16*g + 32H + 16`); the
fast node evaluations equal the reachable grammar nodes and matrix
multiplications equal `2 * cat_nodes`.  Expansion simulation would require
`N*T` local rule evaluations (e.g. about `2.89e76` for the `H=128` row with
127-bit `T`), while the grammar has 257 nodes and 5,244 declared bits.  The
exact ratios are stored as reduced integer fractions in `results.json`; they
are comparisons of proved cost formulas at declared sizes, not fitted
exponents.

### 4.2 Periodic-row canonical validation at huge `T`

For a pattern of power-of-two period `p` repeated to `N=2^H`, the canonical
dyadic periodic grammar has only `O(p + H)` nodes.  `predict_dyadic` is
compared against the independent augmented-matrix formula of §6 at times with
80..121 bits:

| period | rule | H | T bits | nodes | program bits | fast node evals | shortcut zero | formula dim / matmuls | agrees |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 2 | 90 | 32 | 81 | 34 | 493 | 0 | yes | 3 / 87 | yes |
| 2 | 15 | 64 | 100 | 65 | 1,099 | 65 | no | 3 / 199 | yes |
| 4 | 150 | 64 | 101 | 67 | 1,118 | 67 | no | 5 / 105 | yes |
| 8 | 150 | 32 | 80 | 37 | 535 | 37 | no | 9 / 159 | yes |
| 8 | 255 | 40 | 91 | 45 | 655 | 0 | yes | 9 / 93 | yes |
| 4 | 102 | 96 | 121 | 99 | 1,662 | 0 | yes | 5 / 123 | yes |

The `shortcut_zero` rows are the exact even-`|D|` high-time-bit vanishing
case (rule 255 adds its affine constant afterwards, giving output 1 at
`T>=1`); the nonzero rows use the full matrix contraction.

### 4.3 Comparison with expansion and the term baseline at small sizes

Small exact comparison rows (`N=16..32`, `T=4..6`, all five methods agree:
expanded simulation, Frobenius terms on balanced, generic cone, fast dyadic,
and terms on left-fold):

| N | rule | T | expansion rule evals | expanded row bits | terms support | terms SLP visits | cone cells | fast node evals | fast matmuls |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | 90 | 4 | 64 | 16 | 2 | 10 | 25 | 12 | 20 |
| 16 | 150 | 5 | 80 | 16 | 9 | 45 | 36 | 13 | 22 |
| 32 | 150 | 6 | 192 | 32 | 5 | 30 | 49 | 20 | 36 |
| 32 | 60 | 5 | 160 | 32 | 4 | 24 | 36 | 19 | 34 |
| 32 | 204 | 4 | 128 | 32 | 1 | 6 | 25 | 18 | 32 |
| 12 | 90 | 4 | 48 | 12 | 2 | 9 | 25 | n/a | n/a |
| 23 | 150 | 4 | 92 | 23 | 3 | 17 | 25 | n/a | n/a |

At tiny sizes the 4x4 matrix contraction is **not** cheaper in raw counted
operations than term enumeration (e.g. `N=16, rule 150, T=5`: 9 support terms
and 45 SLP visits vs 22 matrix multiplications); its advantage is structural:
the term baseline grows with `|D|^popcount(T)` and SLP depth while the dyadic
fast path grows with `g + H + log T` and is the only path validated at huge
`T` where expansion/terms are impossible.  For non-dyadic `N=12,23`, the
fast dyadic path rejects correctly and terms/cone/expanded agree.  No
threshold/crossover claim is fitted from these small rows.

---

## 5. Arbitrary SLP exact Frobenius term method (exact; complexity scope stated)

For an arbitrary binary SLP (any shape, any `N`, canonical or not) and an
affine rule, `predict_slp_terms` computes the exact output on `ring` or
`infinite` by enumerating the support of `p(S)^T`.

**Algorithm.**  Start with support `{0}`.  For each set bit `j` of `T`, XOR
the current support with `{e + d*2^j : d in D}` in a parity dictionary (and
reduce exponents modulo `N` on a ring; duplicate exponents cancel).  For a
dyadic ring, bits `j>=H` contribute the scalar `|D| mod 2` as in §3 and are
collapsed instead of enumerated.  Then XOR the initial-row bit at
`i - x` (ring: mod `N`; infinite line: skip positions outside `[0,N)`) over
support exponents `x` with coefficient 1; add the affine constant `s_T(D)`.
Caps `max_terms`/`max_updates` bound every run and raise `ResourceLimitError`.

**Exact cost.**  Let `S(T,D)` be the support size after cancellation (on a
ring `S <= min(N, |D|^popcount(T))`; on the infinite line
`S <= |D|^popcount(T)` even with cancellations).  Term enumeration performs
`O(sum_j S_j)` pair updates and the query phase performs `O(S)` SLP point
queries, each inspecting at most the SLP depth `<= g` nodes.  Worst-case query
node visits are `O(g * S(T,D))`; ring dyadic high bits are collapsed, but a
non-dyadic ring or alternating-bit time can make `S` exponential in `log T`.
This method is therefore exact and polynomial in `g` and in the *enumerated
support / T*, but **not** claimed polynomial in `g, log N, log T` in general.
No lower bound proving impossibility for arbitrary SLP is established in this
lane; the alignment obstruction is discussed in §7.

**Evidence.**  `terms_vs_brute` (163,968 checks) compares terms vs explicit
brute simulation across all affine rules, `N=1..12` (including non-dyadic
rings), `T=0..5`, both `ring` and `infinite`, balanced and left-fold SLPs;
`term_cancellation_and_caps` (1,989 checks) checks Rule-150 collisions
(e.g. `T=3`: unfolded 9 terms, support 5; `T=7`: 27 vs 11; `T=31`: 243 vs
43), non-dyadic ring wrap collisions for rules 60/90/150/170/102 at
`N=3,5,6,7,9,10,12`, and deterministic cap enforcement.  All 0 failures.

---

## 6. Periodic-row exact reduction and augmented matrix formula (proved)

**Theorem 6.1.**  Let `pattern` have period `p` and suppose `p | N` on a ring
of width `N`.  The local update preserves `p`-periodicity and the cell at
`i` at time `T` equals the cell at `i mod p` of the same CA run on the ring of
width `p` (linear and affine rules).  The affine ring-`p` transition is a
linear map on `p+1` bits `(x_0,...,x_{p-1},1)` over GF(2): row `j` has a 1 at
input `(j-d) mod p` for each `d in D`, plus the constant column iff the rule
has `E=1`; the final row keeps the constant bit 1.  Binary exponentiation of
this `(p+1)x(p+1)` matrix gives the exact state at any binary `T` in
`O(p^3 log T)` field bit operations, independent of `N` and `T` value.

This formula applies to **non-dyadic** `N` that are multiples of `p` (e.g.
`N=3*2^k`, `5*2^k`) and to arbitrary huge `T`, and it includes affine
constants uniformly.  It requires the period `p` to be known/shown; detecting
a small period from an arbitrary SLP is not solved here.

Evidence: `large_formulas` compares the formula against brute ring evolution
for `p in {1,2,3,4,5,7,8}`, all 16 affine rules, `T in {0,1,2,3,7,12}`
(0 failures), and against the canonical dyadic fast path at huge `p=4`
instances; `non_dyadic_boundary_rows` compares period-3 formula, term method
and expanded baseline for `N=3,6,12,24` periodic rows.  The `large_periodic`
table in §4.2 has 80..121-bit times.

---

## 7. Edge cases, negative results, limitations, and open risks

1. **Canonical dyadic vs arbitrary SLP is a real separation for this lane.**
   The `O(g + log N + log T)` matrix contraction is proved only for canonical
   dyadic grammars.  For an arbitrary non-dyadic or unbalanced SLP the exact
   fallback is Frobenius term enumeration (`O(g * S(T,D))` node visits), which
   can be exponential in `log T` (e.g. alternating-bit `T` with a non-dyadic
   ring).  We do **not** claim a polynomial-in-`(g, log N, log T)` algorithm
   for arbitrary SLP, nor a lower bound proving none exists.  The structural
   obstruction is alignment: the 4-state coefficient mask is a
   bond-dimension-constant tensor network over the *bits* of the position
   index, while an arbitrary SLP splits the position order at arbitrary
   non-dyadic lengths; converting such an SLP to canonical dyadic form can
   require exponentially many distinct dyadic blocks (e.g. Sturmian/Fibonacci
   words have small SLPs but many distinct blocks).  Finding a genuinely
   general compressed-SLP query algorithm or an explicit hardness reduction
   remains open (Round-7 lane 4/7 territory).
2. **`N` not dyadic.**  A ring of non-power-of-two width has no canonical
   dyadic grammar; `predict_dyadic` raises `ValueError` (tested for
   `N=3,5,6,7,9,12`).  Arbitrary-SLP term enumeration, generic cone, expanded
   baseline, and the periodic formula (when the row is periodic with known
   period dividing `N`) remain exact.  For an infinite-line row, a canonical
   dyadic grammar of padded root length `2^H` with zero padding outside the
   support can represent non-dyadic support lengths in the padded universe;
   the padding zeros contribute zero to the contraction.
3. **Boundaries.**  Ring, infinite-line zero background, and open
   absorbing-zero block are distinct.  In particular open vs infinite can
   differ once a causal path leaves and re-enters the finite block; this is
   observed in `edge_cases` and checked against brute force for 18,080
   instances.  Affine constants are uniform on ring/infinite (`s_T(D)`) but
   not on the open block; the open model uses only the exact bounded generic
   cone reference.  Infinite-line queries at negative/out-of-support indices
   and far-right boundaries are handled by the two's-complement high-bit
   folding and validated against brute force.
4. **`N=1`, `T=0`, constants, high time bits.**  `N=1` exercises the empty
   low-bit path and high-time-bit factors; `T=0` must be identity at all
   cells including out-of-support positions; Rule 0 outputs 0 and Rule 255
   outputs 1 for `T>=1`; dyadic-ring high time bits vanish for even `|D|`
   and are ignored for odd `|D|`, with affine constants still accumulated.
   All are checked (`edge_cases`: 3,710 checks, 0 failures).
5. **Rule 150 differs from Rule 90.**  Shifted copies collide (`T=3` support
   5 vs 9 unfolded terms; `T=31` support 43 vs 243), so there is no simple
   `2^popcount` support formula; the scalar carry DP and 4-state matrix path
   handle it exactly.  Only six additive rules have independent subcube
   closed forms here; Rule 150's scalar DP is cross-checked against term
   enumeration at moderate `T` and against the dyadic matrix contraction.
6. **Non-affine rules rejected.**  Rules such as 30, 110, 225, 1, 22 are not
   affine; affine-only methods raise `NotAffineRuleError` (checked).  No
   claim is made for nonlinear prediction; Round-7 lane 6 screens those.
7. **Small-size overhead is reported, not hidden.**  SLP program bits exceed
   explicit bits for tiny rows, and the fast matrix path can have more raw
   operations than term enumeration at small `T`.  The advantage is
   asymptotic/structural and validated where expansion/terms cannot run
   (huge `N,T`).
8. **No asymptotic extrapolation from finite tables.**  All
   `O(g+H+log T)`, `O(g*S)`, `O(p^3 log T)`, `O(N*T)` statements are derived
   from the constructions/proofs in §§2–6; the tables are exact counted
   instances, not fits.  No claim is made about radius > 1 (the carry-state
   set would grow with `D` magnitude), nonlinear rules, wall-clock runtime,
   or lower bounds against all possible algorithms.
9. **Caps and bounded computation.**  Every potentially explosive routine
   (`frobenius_terms`, `predict_slp_terms`, generic cone, expansion baseline)
   has explicit caps and raises `ResourceLimitError` rather than running
   unbounded; tests exercise cap failures.
10. **Manifest/source reproduction.**  `manifest.json` records results bytes,
    SHA-256, parameters, and SHA-256 of `core.py`, `checks.py`, `examples.py`,
    `run_all.py`; tests verify these hashes and exact check counts.

---

## 8. Exact bounded verification summary

| battery | scope / cap | checks | failures |
|---|---|---:|---:|
| `rule_classification` | all 256 rules affine test + 8 additive mappings + complements | 394 | 0 |
| `slp_random_access` | words `N=1..16`, 5 grammar builders, all-cell expansion/visits/bits/canonical flags | 1,301 | 0 |
| `terms_vs_brute` | all 16 affine rules, `N=1..12`, `T=0..5`, ring+infinite, balanced+left-fold | 163,968 | 0 |
| `dyadic_vs_brute` | all 16 affine rules, canonical dyadic `H=0..5`, `T in {0,1,2,3,5,6,9,17}`, ring all cells + infinite boundaries | 53,504 | 0 |
| `open_boundary` | all 16 affine rules, `N=1..7`, `T=0..4`, open vs brute | 18,080 | 0 |
| `term_cancellation_and_caps` | Rule-150 collisions, non-dyadic ring wrap `N=3..12`, caps | 1,989 | 0 |
| `large_formulas` | closed forms vs carry DP at huge `T` up to ~96 bits, Rule-150 scalar vs terms, affine delta vs brute, periodic formula vs brute, huge dyadic closed forms, non-dyadic period formula | 8,701 | 0 |
| `edge_cases` | `N=1`, `T=0`, infinite boundaries, affine constants, non-dyadic rejection, non-affine rejection, high ring time bits, open/infinite separation, rules 0/255 | 3,710 | 0 |
| **total** | | **251,647** | **0** |

Selected check counts are pinned in `tests/test_round7_slp_algorithms.py`; the
tests also verify the committed results/manifest hashes and re-run several
huge queries freshly.  `run_all` reproduces `data/results.json` and
`manifest.json` deterministically; the manifest records exact bytes/SHA-256.
No random samples and no floating-point certificates are used anywhere.

---

## 9. Strongest objection and next steps

**Strongest objection.**  The headline target asked for query complexity
polynomial in `g, log N, log T` for compressed initial rows.  This lane proves
that only for canonical dyadic grammars (Theorem 4.1) and for delta/periodic
rows (Theorem 3/6 formulas); for arbitrary SLP rows the implemented exact
method is term enumeration with `O(g*|D|^popcount(T))` worst-case and no
policy claim.  A reviewer should not read Theorem 4.1 as a theorem about
arbitrary SLP inputs.  Conversely, the finite validation is exact and dense
for small `N,T` and huge `N,T` formulas, but it is self-verification, not an
independent replication.

**Next steps.**  (a) Ask Round-7 lane 4/7 whether arbitrary-SLP affine
prediction can be reduced to inner product of two SLPs / whether a hardness
result exists for non-dyadic or unbalanced SLP; (b) investigate balancing /
recompression from arbitrary SLP to dyadic-block summaries without expanding
distinct blocks (a possible middle ground with bounded block multiplicity);
(c) extend the carry-state method to radius > 1 (state set grows with support
magnitude) and to open-boundary affine constants; (d) add an independent
adversarial audit of the matrix contraction and of the term/cap boundaries.
