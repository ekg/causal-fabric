# Lane 5 — Additive/linear CA grammar compression theorem (Round 6)

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything in this lane is exact integer, GF(2),
boolean or rational arithmetic: no floating point, numerical SVD, sampling or
wall-clock timing is used.  All tables and check counts below are reproduced
deterministically by

```
python3 -m experiments.round6_linear_grammar.run_all
python3 -m pytest -q tests/test_round6_linear_grammar.py
```

`run_all` writes `experiments/round6_linear_grammar/data/results.json`
(157 KB).  The exact symbolic claims are in Theorems 1-6; finite checks are
bounded verification evidence with explicit caps, not proofs beyond those
caps and not an empirical fit used to infer an exponent.

---

## 0. Object and cost model

### 0.1 Additive CA over GF(2)

A finite-support configuration on the infinite line is a Laurent polynomial

    P(S) = sum_i x_i S^i  in  GF(2)[S, S^-1].

An additive (linear) radius-`r` local rule is a finite non-empty Laurent
polynomial `p(S) = sum_{d in D} S^d` with `D subset {-r,...,r}`; one update
is `P' = p(S) P`, i.e. `x'_i = XOR_{d in D} x_{i-d}`.  The initial state is
the single-seed delta `P_0 = 1` (cell `x=0` is 1, all others 0).

Under the calibration convention `f_r(l,c,h) = (r >> (4*l+2*c+h)) & 1`, the
linear elementary rules (all 8 additive functions of the three local bits;
`0` is the zero rule) are exactly:

| rule | `p(S)` | `D` | `m` |
|---|---|---|---|
| 0 | 0 | empty | 0 |
| 60 | `1 + S` | `{0,1}` | 2 |
| 90 | `S + S^-1` | `{-1,1}` | 2 |
| 102 | `1 + S^-1` | `{-1,0}` | 2 |
| 150 | `1 + S + S^-1` | `{-1,0,1}` | 3 |
| 170 | `S^-1` | `{-1}` | 1 |
| 204 | `1` | `{0}` | 1 |
| 240 | `S` | `{1}` | 1 |

The primary query/compression family is Rule 90 (`p(S)=S+S^-1`) from the
delta seed.  The dyadic storage theorem (Theorem 2) holds for every additive
rule with fixed `p(S)`.

### 0.2 Shift-XOR DAG grammar

A **shift-XOR DAG** is a finite topological DAG over finitely supported
GF(2) functions of `(x,t)` (equivalently formal Laurent polynomials in
`X,T`).  Nodes and semantics:

| node | payload | semantics | node bits (declared encoding) |
|---|---|---|---|
| `Delta` | none | 1 at `(x,t)=(0,0)` | 2 (tag) |
| `Shift(child,dx,dt)` | `dx,dt` integers | translate child support by `(dx,dt)` | `2 + R + Cx + Ct` |
| `Xor(children)` | `a >= 2` child refs | GF(2) pointwise sum / XOR | `2 + A + a*R` |

All child indices are strictly earlier than the parent (a straight-line
grammar/DAG).  Sharing is **program-level only**: an occurrence count in the
unfolded tree counts every child reference separately, including repeated
references to the same node.  The unfolded tree has a constructor occurrence
for every node reference and `Delta` leaves; its size is not the DAG size.

Declared exact bit encoding (`core.program_bits_breakdown`), for a program
with `m_nodes` reachable nodes and no dead nodes:

- `R = ceil_log2(m_nodes)` bits per node reference (0 when `m_nodes=1`);
- `Bx = max |dx|`, `Bt = max |dt|` over Shift nodes; the header stores the
  nonnegative bounds `Bx,Bt` in `ceil_log2(Bx+1)` and `ceil_log2(Bt+1)`
  bits; a coordinate is offset-encoded in `[-B,B]` with `ceil_log2(2B+1)`
  bits (`Cx` or `Ct`, 0 bits when `B=0`);
- `A = ceil_log2(max_xor_arity + 1)` bits for the Xor arity field in the
  header and in every Xor node;
- header = `8` format bits + node-count field `ceil_log2(m_nodes+1)` +
  root reference `R` + bound fields + arity field;
- node tag = 2 bits (`Delta=0`, `Shift=1`, `Xor=2`);
- total = header + sum of node fields.

The 8 format bits and 2-bit tags are declared fixed constants; changing
them changes small-instance overheads but cannot change any polynomial-vs-
exponential comparison.  Node counts are convention-free and reported
separately from declared bit counts.

### 0.3 Explicit tables and arithmetic-shift evaluation

- **Dense spacetime table** for a rectangle of height `H` and width `W`: one
  bit per cell, header `4 + ceil_log2(H+1) + ceil_log2(W+1)` bits.
- **Sparse coordinate list** for a list of `points` ones in box
  `x in [-bx,bx]`, `t in [0,bt]`: header `4 + ceil_log2(points+1)` plus
  coordinate widths, and `points*(coord_x_bits+coord_t_bits)` payload bits
  (all listed points are ones).
- **Row table** `R_t`: dense table with `H=1`, `W=2t+1` (row positions
  `x in [-t,t]`).
- **Arithmetic-shift bitboard evaluation** of a DAG: choose a canvas of
  `width` columns and `height` rows; represent cell `(x,t)` by bit
  `t*width + (x + origin_x)`.  A `Shift(dx,dt)` becomes one integer shift by
  `dt*width + dx`; an `Xor` of `a` children becomes `a-1` integer XORs.
  Memoising each DAG node means shared children are evaluated once.  The
  declared cost unit is **one big-integer shift or XOR on the declared
  operand width** (not a unit-cost scalar operation).  We report the exact
  operation counts and operand widths separately so word/bit-model costs are
  not confused with wall-clock time.
- **Point query without expansion**: recursively descend the DAG; at an Xor
  node, visit a child only if the query point lies in the child's exact
  bounding box.  Counters record `node_entries`, `child_bbox_tests` and
  `leaf_entries`.

---

## 1. Theorem 1 — Frobenius factorization and dyadic product identity

**Theorem 1 (proved).**  Let `p(S)` be a Laurent polynomial over GF(2).

1. (Frobenius) `p(S)^{2^j} = p(S^{2^j})` for every `j >= 0`: squaring is
   additive in characteristic 2 and `a^{2^j}=a` for `a in GF(2)`.
2. The row at time `t` from the delta seed is

       P_t(S) = p(S)^t = product_{j: bit_j(t)=1} p(S^{2^j}).

3. Define the dyadic spacetime polynomial

       B_{p,k}(S,T) = product_{j=0}^{k-1} (1 + T^{2^j} p(S^{2^j})).

   Then for every `0 <= t < 2^k`,

       [T^t] B_{p,k}(S,T) = p(S)^t = P_t(S).

**Proof.**  (1) In GF(2)[S,S^-1], `(sum c_d S^d)^{2^j} = sum c_d^{2^j}
S^{d 2^j} = sum c_d S^{d 2^j}` because cross terms occur in pairs and cancel
and `c_d in {0,1}`.  (2) Write `t = sum_j bit_j(t) 2^j`; then
`p^t = product_j (p^{2^j})^{bit_j(t)}` and apply (1).  (3) Expanding the
product over subsets `J subset {0,...,k-1}` gives

    B_{p,k} = sum_{J} T^{sum_{j in J} 2^j} product_{j in J} p(S^{2^j}).

The map `J -> sum_{j in J}2^j` is a bijection onto `{0,...,2^k-1}` (binary
expansion), so the coefficient of `T^t` is the product over the set bits of
`t`, which equals `p(S)^t` by (2).  ∎

Exact checks: `check_frobenius_identity(4)` verifies `p(S)^{2^j}=p(S^{2^j})`
for all 8 linear elementary rules and `j=1..4` (32 checks, 0 failures);
`check_dyadic_product_identity(4)` expands the product in GF(2) and verifies
all coefficients for all 8 rules and `k<=4` (248 checks, 0 failures).

---

## 2. Theorem 2 — polynomial-size dyadic spacetime DAG

**Theorem 2 (proved).**  Let `p` have `m = |supp(p)|` nonzero terms and
`r = max_{d in D} |d|`.  For every `k >= 0` the dyadic spacetime block
`B_{p,k}` has a shift-XOR DAG `D_k` with exactly `1 + k(m+1)` nodes
(n-ary Xor), built recursively by

    D_0 = Delta,
    D_{j+1} = Xor( D_j, Shift(D_j, d*2^j, 2^j) for d in D ).

Under the declared encoding of §0.2, for `k >= 1` its bit size is

    header = 8 + ceil_log2(1+k(m+1)+1) + R
               + ceil_log2(r*2^{k-1}+1) + ceil_log2(2^{k-1}+1)
               + ceil_log2(m+2),
    node_bits = 2 + k*m*(2 + R + Cx + Ct)
                  + k*(2 + A + (m+1)*R),
    R = ceil_log2(1+k(m+1)),
    Cx = ceil_log2(2*r*2^{k-1}+1), Ct = ceil_log2(2^k+1),
    A = ceil_log2(m+2),

so for fixed `p` the bit size is `O(k^2)` (nodes `O(k)`), polynomial in
`k = log2(time)`.

**Proof.**  By induction on `j`, `D_j` denotes `B_{p,j}`: `D_0 = Delta`
denotes `T^0 = 1`; assuming `D_j` denotes `B_{p,j}`, the children of `D_{j+1}`
denote `B_{p,j}` and `T^d S^{d 2^j} B_{p,j}` for `d in D`, whose sum is
`(1 + T^{2^j} p(S^{2^j})) B_{p,j} = B_{p,j+1}`.  Node count adds `m` Shift
nodes and one `m+1`-ary Xor per level, plus the initial Delta:
`1 + k(m+1)`.  The bit-size formula is the exact sum of the fields in §0.2;
with fixed `m,r`, `R=O(log k)`, coordinate fields `O(k)` and there are
`k*m` shift nodes, giving `O(k^2)` bits.  ∎

**Corollary 2.1 (exponential storage compression, proved).**  For a fixed
additive rule of radius `r`, the dense spacetime rectangle for rows
`0 <= t < 2^k` has height `H=2^k` and width `W = 2r(2^k-1)+1`, hence

    dense payload cells = H*W = 2^k (2r(2^k - 1) + 1) = Theta_r(4^k),

while `D_k` has `1+k(m+1)` nodes and `O(k^2)` declared bits.  Therefore the
dense-table-to-program bit ratio is `Theta(4^k/k^2)` for every fixed additive
rule.  This is a proved formula comparison; no exponent is fitted from small
data.

**Corollary 2.2 (Rule 90 exact no-cancellation).**  For Rule 90
(`m=2, D={-1,+1}`) the `3^k` monomials in the expansion of
`product_{j=0}^{k-1}(1 + T^{2^j}(S^{2^j}+S^{-2^j}))` are all distinct (see
Theorem 3), so the number of nonzero spacetime cells is exactly `3^k`; for
rules whose shifted copies overlap (e.g. Rule 150), support can be smaller
than the unfolded leaf count and XOR cancellations are real.  Exact witness:
Rule 150 at `k=2` has 12 support points vs 16 unfolded Delta leaves (and 40
vs 64 at `k=3`); all 7 nonzero linear elementary rules match explicit
simulation for `k<=5` (294 checks, 0 failures).

The general node-count formula is also checked for all 7 nonzero linear
elementary rules at `k=5`: `m=1` rules (170,204,240) have 11 nodes;
`m=2` rules (60,90,102) have 16 nodes; `m=3` Rule 150 has 21 nodes.

---

## 3. Theorem 3 — Rule-90 dyadic block: exact counts and compression

**Theorem 3 (proved).**  For Rule 90 from the delta seed and every `k >= 0`:

1. `D_k` has exactly `1+3k` DAG nodes; its unfolded tree has
   `(5*3^k - 3)/2` constructor occurrences and `3^k` Delta leaves.
2. The spacetime block has exactly `3^k` nonzero cells, each with value 1;
   there are no XOR cancellations.  Its dense canvas is `H=2^k` rows by
   `W=2^{k+1}-1` columns, `H*W = 2^k(2^{k+1}-1)` payload bits.
3. Exact declared program bits and table bits (selected rows; full `k=0..16`
   in `data/results.json`):

| k | nodes | program bits | dense bits | sparse bits | ones | unfolded tree | dense/program |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 12 | 7 | 5 | 1 | 1 | 7/12 |
| 1 | 4 | 45 | 14 | 18 | 3 | 6 | 14/45 |
| 2 | 7 | 92 | 38 | 58 | 9 | 21 | 38/92 |
| 3 | 10 | 158 | 132 | 205 | 27 | 66 | 132/158 |
| 4 | 13 | 220 | 510 | 749 | 81 | 201 | 510/220 |
| 6 | 19 | 400 | 8146 | 9504 | 729 | 1821 | 8146/400 |
| 8 | 25 | 590 | 130838 | 111571 | 6561 | 16401 | 130838/590 |
| 10 | 31 | 812 | 2096154 | 1240070 | 59049 | 147621 | 2096154/812 |
| 12 | 37 | 1128 | 33550366 | 13286074 | 531441 | 1328601 | 33550366/1128 |
| 16 | 49 | 1752 | 8589869094 | 1420541856 | 43046721 | 107616801 | 8589869094/1752 |

The first dense-table win is at `k=4` (programs at `k=0..3` are larger:
12>7, 45>14, 92>38, 158>132).  The sparse coordinate-list encoding first
loses at `k=3` (158<205) because coordinate lists benefit at small `k`; both
encodings have exponential ratio in `k` asymptotically:
dense/program `Theta(4^k/k^2)`, sparse/program `Theta(3^k/k)` (since each of
`3^k` points needs `2k+1` coordinate bits).

**Proof.**  Node count and unfolded counts follow immediately from the
recurrence `D_{j+1}=Xor(D_j, Shift(D_j,+d,d), Shift(D_j,-d,d))` with
`d=2^j`: tree size `T_j = 1 + 3 T_{j-1}` (one unshifted child plus two
shifted children each wrapping `T_{j-1}`) with `T_0=1`, giving
`T_j=(5*3^j-3)/2`; leaves triple each level giving `3^j`.  For nonzero
cells, recall from Theorem 1 that row `t` has support
`{t - 2s : s submask of t}`.  Here the spacetime product expands to monomials
`T^t S^x` indexed by choosing, for each level `j`, one of
`{nothing, +S^{2^j} with T^{2^j}, -S^{2^j} with T^{2^j}}`.  The time
exponent `t` is the sum of the chosen `2^j` (binary expansion, hence unique
choice of which levels are nonzero), and given `t` the sign choices give
`x = sum_{j in bits(t)} eps_j 2^j`, which is unique by dominance of the
largest power of two (`2^{j_max} > sum_{i<j_max} 2^i`).  Thus every choice
gives a distinct `(x,t)`: exactly `3^k` distinct monomials, no cancellation.
The exact bit values are the declared encoding sum in §0.2.  ∎

Exact checks: `verify_dyadic_rule90(8)` compares DAG support dictionary and
bitset arithmetic-shift bitboard against explicit row simulation for
`k=0..8` (90 checks, 0 failures; support and Delta leaves `3^k`, unfolded
tree `(5*3^k-3)/2`, bitboard set bits `3^k`, shift/XOR ops `2k/2k`).  Larger
rows `k=9..16` use the proved formulas; no unverified simulation claim is
made for them.

---

## 4. Theorem 4 — Rule-90 row arithmetic-shift program

**Theorem 4 (proved).**  For any `t >= 0` with `s = popcount(t)` set bits,
the row program `R_t` built from `Delta` by processing set bits
`2^j` in increasing order,

    R <- Xor( Shift(R, +2^j, 0), Shift(R, -2^j, 0) ),

has:

1. exactly `1+3s` DAG nodes, support size `2^s`, unfolded tree size
   `4*2^s - 3` and `2^s` Delta leaves;
2. declared bit size `O(s(log t + log s)) = O((log t)^2)` (with
   `s <= log t`), versus the dense row table of width `2t+1` and
   `2t+O(log t)` bits;
3. for `t=2^k-1` (`s=k`), program bits `O(k^2)` vs dense row table
   `Theta(2^k)` bits, ratio `Theta(2^k/k^2)`.

Exact selected rows (all rows in `data/results.json`; `verified` means
checked against explicit row simulation up to `t<=255`):

| t | popcount | nodes | program bits | row table bits | support bits | unfolded tree | row-table/program |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 4 | 38 | 10 | 2 | 5 | 10/38 |
| 7 | 3 | 10 | 119 | 24 | 8 | 29 | 24/119 |
| 31 | 5 | 16 | 206 | 74 | 32 | 125 | 74/206 |
| 63 | 6 | 19 | 280 | 139 | 64 | 253 | 139/280 |
| 127 | 7 | 22 | 337 | 268 | 128 | 509 | 268/337 |
| 255 | 8 | 25 | 398 | 525 | 256 | 1021 | 525/398 |
| 1023 | 10 | 31 | 532 | 2063 | 1024 | 4093 | 2063/532 |
| 4095 | 12 | 37 | 732 | 8209 | 4096 | 16381 | 8209/732 |
| 65535 | 16 | 49 | 1096 | 131093 | 65536 | 262141 | 131093/1096 |

The row program loses to its explicit row table for all checked
`t <= 127` (e.g. `t=127`: 337 > 268) and first wins at `t=255`
(398 < 525); the encoding overhead is explicit and reported.

**Proof.**  Node count: `Delta` plus three nodes (two Shifts, one Xor) per
set bit.  By Theorem 1, the row polynomial is
`prod_{j in bits(t)}(S^{2^j}+S^{-2^j})`; processing bits in increasing order
yields the recurrence, and by signed-binary uniqueness (Theorem 3) the
support has `2^s` distinct positions.  Tree recurrence
`L_s = 1 + 2(1+L_{s-1}) = 3 + 2L_{s-1}` with `L_0=1` gives
`L_s=4*2^s-3`; leaves double each level giving `2^s`.  Declared bits follow
from §0.2 with max shift `B=2^{floor log2 t}` (for `t>=1`), so
`Cx=O(log t)`, `R=O(log s)`, and there are `2s` Shift nodes and `s` Xor
nodes; for `t=0` the program is a single Delta (12 bits).  ∎

Exact checks: `verify_row_program(255)` compares bitmask evaluation with
explicit simulation, support count `2^s`, unfolded formulas and operation
counts for every `t=0..255` (2048 checks, 0 failures).  Rows `t>255` in the
table use the proved formulas; `verified_against_simulation` is false for
them and the JSON labels this explicitly.

---

## 5. Theorem 5 — exact query without expansion

### 5.1 Closed-form Rule-90 cell query

**Theorem 5.1 (proved).**  For Rule 90 from the delta seed, cell `(x,t)` is
1 iff

    t - x is even,
    s = (t - x)/2 satisfies 0 <= s <= t,
    (s & ~t) == 0   (s is a bit-submask of t).

The test uses a constant number `<= 9` of declared word operations
(subtraction, parity bit-and, shift, two range comparisons, bit-not, mask
and equality) on `O(log t)`-bit integers, independent of `t` and of any
table/grid size.

**Proof.**  From Theorem 1, `P_t(S)=prod_{j in bits(t)}(S^{2^j}+S^{-2^j})`.
Expanding picks a sign `eps_j in {+1,-1}` for each set bit, giving
`x = sum eps_j 2^j`.  Taking `s = sum_{j: eps_j=-1} 2^j` (a submask of `t`)
gives `x = t - 2s`.  The signed representation is unique by dominance of the
largest power of two, so coefficient 1 occurs exactly when
`(t-x)/2` is a submask of `t` in `[0,t]`; all other `x` have coefficient 0.
This is the classical Lucas-theorem parity criterion for `binom(t,s)` in
disguise (`binom(t,s)` odd iff `s` is a submask of `t`).  ∎

The criterion is genuinely sparse inside the cone: `t=5` (`bits {0,2}`) has
support `{-5,-3,3,5}`, not `{-1,1}`; `t=3` has `{-3,-1,1,3}`; `t=7` has all
8 odd positions in `[-7,7]`; `t=15` has all 16.

### 5.2 Exact DAG path query

**Theorem 5.2 (proved).**  In `R_t`, each level adds shifted copies of radius
`rho` with shift `d=2^j` satisfying `rho < d` (the lower processed bits sum
to at most `d-1`).  The two shifted boxes `[d-rho,d+rho]` and
`[-d-rho,-d+rho]` are disjoint, so any query point lies in at most one
child bbox at each Xor node.  Therefore a point query without expansion
follows one root-to-leaf path; for every nonzero supported cell it enters
exactly `2*popcount(t)+1` DAG nodes, performs `2*popcount(t)` child-bbox
tests, and enters exactly one `Delta` leaf.

Similarly, in `D_k` the three children of each Xor node have pairwise
disjoint spacetime boxes (top `t < d`, shifted bottom `t >= d` with positive
vs negative `x`), so dyadic point queries also follow one branch: at most
`2k+1` node entries and `3k` child-bbox tests are needed (observed exact
maxima at `k<=5`).

Exact checks:
`verify_cell_queries(127)` checks both the formula and DAG query against
explicit simulation for all `t<=127` and `x in [-t-3,t+3]`: 17152 formula
checks + 17152 DAG query checks, 0 failures; 2187 nonzero cells; every
nonzero cell has exactly `2*popcount(t)+1` entries, `2*popcount(t)` tests
and 1 leaf (`bad_valid_cost_count=0`).  `verify_dyadic_point_queries(5)`
checks all cells of the square canvases for `k<=5`: 2666 checks, 0 failures,
max entries `2k+1` (11 at `k=5`), max tests `3k` (15 at `k=5`).  These are
bounded exact checks; the path bound itself is the symbolic argument above.

---

## 6. Theorem 6 — arithmetic-shift evaluation and storage/runtime split

**Theorem 6 (proved).**  With memoised DAG node evaluation:

1. **Single row `R_t`** evaluates by arithmetic-shift bitboard operations on
   a `(2t+1)`-bit integer in exactly:
   - `1+3s` node evaluations (`s=popcount(t)`),
   - `2s` big-integer shifts (the two Shift nodes per level),
   - `s` big-integer XORs (the Xor node per level),
   producing the dense row bitmask of length `2t+1` with `2^s` one-bits.
2. **Rule-90 full dyadic block `D_k`** evaluates on an
   `H*W = 2^k(2^{k+1}-1)`-bit bitboard in exactly:
   - `1+3k` node evaluations,
   - `2k` big-integer shifts,
   - `2k` big-integer XORs (two per 3-ary Xor node),
   producing the full dense canvas with `3^k` one-bits.  The shared
   `B_{j-1}` child is reused by memoisation (`2k` memo hits).
3. **Storage vs runtime/query are distinct:**
   - storage: `D_k` program is `O(k^2)` bits, `R_t` program is
     `O((log t)^2)` bits versus `Theta(4^k)` / `2t+O(log t)` table bits;
   - single-cell query: `O(log t)` word ops by the closed formula, or
     `O(popcount(t))` DAG entries (Theorem 5), touching no grid/table;
   - single-row evaluation: `O(s)` big-integer ops whose operand width is
     `Theta(t)` bits (output size `Theta(t)`), not `O(s)` scalar ops;
   - full-spacetime evaluation/materialisation: output itself has `H*W =
     Theta(4^k)` bits (dense) and `3^k` one-cells, so it cannot be sublinear
     in output size; the arithmetic-shift bitboard evaluator still uses
     `O(k)` big-integer ops but each operates on a `Theta(4^k)`-bit integer,
     i.e. `Theta(k*H*W / word)` word-level work in a word model.  The
     compression is a description/storage compression, not a free full-grid
     runtime speedup and not a replacement for `O(1)` precomputed lookup
     after paying the table storage.

**Proof.**  Count the nodes of `R_t` and `D_k` as in Theorems 3-4.  Each
Shift node is one integer shift; each Xor of `a` children is `a-1` integer
XORs; memoisation visits each node once.  Operand bounds are exactly the
canvas widths because supports stay inside the declared box (verified
against explicit simulation for the stated caps).  The rest is accounting of
operand widths and output sizes.  ∎

Exact operation-count checks: `verify_row_program(255)` reports exact
`node_evals=1+3s`, `bigint_shift_ops=2s`, `bigint_xor_ops=s` for every
`t<=255` (2048 checks, 0 failures); `verify_dyadic_rule90(8)` reports
`1+3k`, `2k`, `2k` and bitboard equality for `k<=8` (90 checks, 0 failures);
for example at `k=8` the canvas is 130,816 bits and the evaluation uses 25
node evals / 16 shifts / 16 XORs, producing 6,561 set bits.

---

## 7. Exact bounded verification summary

All counts below are exact finite comparisons with the stated caps; no
random samples are used.

| check | cap / scope | checks | failures |
|---|---|---:|---:|
| `check_frobenius_identity` | 8 linear rules, `j<=4` | 32 | 0 |
| `check_dyadic_product_identity` | 8 linear rules, `k<=4`, all `t<2^k` | 248 | 0 |
| `verify_dyadic_rule90` | Rule 90, `k<=8`, support/bitboard/formulas | 90 | 0 |
| `verify_general_additive_rules` | all 7 nonzero linear rules, `k<=5` | 294 | 0 |
| `verify_row_program` | Rule 90, all `t<=255` | 2048 | 0 |
| `verify_cell_queries` | `t<=127`, `x in [-t-3,t+3]` formula + DAG | 17152 + 17152 | 0 |
| `verify_dyadic_point_queries` | all square-canvas cells, `k<=5` | 2666 | 0 |
| `verify_program_bit_accounting` | bit sums, nodes, reachability caps | 539 | 0 |

Total returned check comparisons: 40,221, **0 failures**.  The cell-query
row contributes 17,152 formula checks plus 17,152 DAG query checks, both
included in that total; `data/results.json` stores the two counters
separately.  Explicit caps: `j<=4`, `k<=8` dyadic simulation, `k<=5`
general rules/dyadic point queries, `t<=255` row simulation, `t<=127` cell
queries; larger table rows use proved formulas only.

---

## 8. Negative results, limitations, scope

- **Small-instance reversals are real and stated.**  `D_k` program bits
  exceed dense table bits for `k=0,1,2,3` (12>7, 45>14, 92>38, 158>132) and
  first win at `k=4`; the sparse coordinate-list encoding wins earlier at
  `k=3`.  `R_t` program bits exceed row-table bits for every checked
  `t<=127` (e.g. `t=127: 337>268`) and first win at `t=255` (398<525).
  Compression is not universal at small size and depends on the declared
  encoding.
- **The closed-form query is special to Rule 90 from a delta seed.**  For
  general additive rules or arbitrary initial configurations the row is a
  linear combination/sum with possible overlaps; the `O(1)` word formula
  does not transfer.  Even for Rule 150, shifted copies collide (`k=2`:
  12 support points vs 16 unfolded leaves), so the simple `2^s` support
  formula is Rule-90-specific.  The storage DAG theorem (Theorem 2) still
  applies to every fixed additive rule, and its exact simulated agreement
  is checked only for the linear elementary rules at `k<=5`.
- **Storage is not runtime.**  The full dense spacetime table has
  `Theta(4^k)` output bits and `3^k` one-cells for Rule 90; materialising it
  requires output-proportional work (and the bitboard evaluator's big-int
  operands are `Theta(4^k)` bits wide).  Row evaluation produces `Theta(t)`
  bits; cell query avoids that output but is not a lower bound against all
  algorithms.  A precomputed explicit table gives `O(1)` query after paying
  the table storage and build; this lane reports the exact tradeoff and
  makes no universal optimality claim.
- **No asymptotic claim from finite fits.**  All asymptotic statements
  (`1+3k`, `1+k(m+1)`, `Theta(4^k/k^2)`, `Theta(3^k/k)`, `Theta(2^k/k^2)`,
  exact op counts) follow from the proved recurrences/encodings; small
  tables are exact verification only.  Larger row/table entries (`k>8`,
  `t>255`) are labelled as formula/proof values, not simulated data.
- **Not covered.**  Periodic rings/folding, nonlinear or non-additive rules,
  arbitrary initial seeds, infinite-support initial configurations, zero
  rule (`p=0`), physical/wall-clock runtime, tensor/network rank, and
  general query lower bounds.  The additive storage theorem is stated on the
  infinite line for fixed finite-support `p`; the query theorem is for
  Rule 90 single-seed on the infinite line.
- **Encoding dependence.**  Program bits use the explicit rules in §0.2
  (8-bit header, tags, offset coordinate fields, arity field, reference
  widths); table bits use §0.3 headers.  Node counts are convention-free and
  reported alongside bits.  Changing fixed tags/headers moves small
  crossover thresholds but not the proved exponential-vs-polynomial
  comparison for fixed rules.
- **Relation to prior art (conceptual anchors; no external theorem used as a
  premise).**  The identities underlying this lane are classical: Frobenius
  in GF(2)[S,S^-1], Lucas's theorem / Pascal's triangle mod 2, Sierpinski
  gasket self-similarity of Rule 90, additive/linear cellular automata.
  Shift-XOR DAGs/circuits and straight-line grammars are standard compact
  representations, and dyadic self-similarity is the idea behind quadtree/
  HashLife-style memoisation (not formalised here).  The narrow contribution
  here is the exact typed shift-XOR DAG encoding with explicit bit
  accounting, the exact Rule-90 support/query/path-cost formulas, and the
  bounded exact crossover/operation-count fixtures; lane 10 owns adversarial
  replication and source/novelty audit of closer prior work.
