# Lane 4 — Compressed spacetime prediction theory (Round 7)

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything computed in this lane is exact integer,
Boolean or GF(2) arithmetic: no floating point, random sampling, numerical
SVD or wall-clock claim is used.  Finite checks are bounded verification with
explicit caps, not proofs beyond those caps and not empirical fits used to
infer exponents.

Reproduce with

```bash
python3 -m experiments.round7_compressed_theory.run_all
python3 -m pytest -q tests/test_round7_compressed_theory.py
```

`run_all` writes `data/results.json` (deterministic; SHA-256 in
`manifest.json`) and executes 11 check batteries totalling **283,065 checks,
0 failures** (table in Section 10).  The exact symbolic results are the
numbered theorems and lemmas below; the finite checks validate small
certificates and caps.

---

## 0. Scope and relationship to prior rounds

Round 6 lane 5 analysed additive CA from a **delta seed** (one nonzero initial
cell) and proved Frobenius/dyadic shift-XOR DAG compression and Rule-90
closed-form queries.  Round 6 lane 6 proved SLP random-access/depth bounds
and finite-state evaluation costs on an SLP-compressed **word**.  This lane
formalises the combined problem asked in the Round-7 brief:

* fixed radius-one binary CA rule `R`;
* an initial row `w0` of length `N` represented by a straight-line program
  (SLP) of size `g`;
* a cell index `i` and time `T` in binary;
* predict the single bit `w_T[i]` in time polynomial in `g, log N, log T`.

This lane supplies the model, exact hypotheses, a complete structural
classification of all 256 elementary rules, proved positive classes, exact
black-box query bounds, counterexamples, and an explicit list of what remains
conjectural.  Algorithms for affine/additive rules on compressed rows are
implemented and exercised in lane 5; this lane supplies the exact algebra and
complexity statements they instantiate.  External source/novelty auditing is
owned by lane 8; no external theorem is used as a premise below except
elementary Boolean algebra and the Frobenius identity in characteristic 2.

---

## 1. Formal model

### 1.1 Rule and boundary convention

For `R in {0,...,255}` and `(l,c,h) in {0,1}^3`,

    f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1.

The primary model is the **infinite line with zero-padded initial row**: `w0`
is a word of length `N >= 1`, extended by `w0[j]=0` for `j not in [0,N-1]`,
and `w_{t+1}[i] = f_R(w_t[i-1], w_t[i], w_t[i+1])` for all `i in Z` and
`t >= 0`.  This is well-defined even when `f_R(0,0,0)=1` (the support may
become infinite, but every single cell `w_T[i]` has a finite causal cone).

**Boundary matters.**  On a ring of length `N` with indices mod `N`, exact
line formulas can fail.  Exact witnesses (checked):

| rule | word `w0` | N | T | i | zero-padded line | ring mod N |
|---|---|---:|---:|---:|---:|---:|
| 170 (`h`) | `[1,0,0]` | 3 | 1 | 2 | 0 (`w0[3]=0`) | 1 (`w0[0]=1`) |
| 90 (`l xor h`) | `[1,0]` | 2 | 1 | 1 | 1 | 0 (both neighbours alias cell 0) |

All theorems below are for the zero-padded line unless explicitly stated.
Ring/periodic variants are not proved here (Section 12).

### 1.2 Straight-line programs

An SLP `G` is a topological list of nodes, each either `bit(v)` (`v in
{0,1}`) or `cat(a,b)` with `a,b` earlier indices, and a root.  Its expansion
is `w0`; its size `g` is the number of distinct nodes (terminals included;
hash-consing is allowed and used by the implementation).  Let `N = |w0|`.

**Lemma 1.1 (proved; SLP bounds).**  For every SLP of size `g >= 1`:

1. `1 <= N <= 2^(g-1)`; equality is achieved by the self-concatenation chain
   `u_0=bit(0), u_{j+1}=cat(u_j,u_j)` of `g` nodes.
2. Every node has expansion length `<= 2^(g-1)`; root-to-leaf depth is at
   most `g`, and a point query inspects at most `g` nodes.
3. The chain has depth exactly `g` and every point query inspects exactly
   `g` nodes (all `g=1..10`, `b in {0,1}` checked, 40 checks).

**Proof.**  By topological induction on node index `k`: a terminal has
length 1 = 2^0; a concat of earlier nodes `a,b < k` has length
`L_a+L_b <= 2^(k-1)+2^(k-1)=2^k`.  The root is index `<= g-1`.  Depth is 1
plus the max of strictly smaller child indices, hence `<= g`.  A point query
follows one child per level; the chain has one child at each level equal to
the previous node, so the unique path length is `g`.  ∎

**Cost notes.**  SLP input bit length is `Theta(g log g + log N + log T)`
(references need `log g` bits); the task parameter `g` is polynomial
equivalent to input length up to `log g`.  Since `log N <= g-1 <= g`,
`poly(g, log N, log T)` is the same polynomial class as `poly(g, log T)`.

### 1.3 Prediction instance, target, and output notions

An instance is `(G, i, T)` (plus `R` if `R` is input rather than fixed) and
the required answer is the single bit `w_T[i] in {0,1}`.

1. **Output-only:** one bit `w_T[i]`.  This is the target of this lane.
2. **Whole row:** the vector `(w_T[0],...,w_T[N-1])`, `N` bits.  Any explicit
   output needs `Omega(N)` bits; when `N=2^(g-1)` this is exponential in `g`,
   so no `poly(g, log N, log T)` algorithm can explicitly materialise it.
3. **Causal light-cone field:** the triangle
   `C(i,T) = {(j,t) : 0<=t<=T, |j-i|<=T-t}`.  It has exactly
   `sum_{t=0}^T (2(T-t)+1) = (T+1)^2` cells.  Filling it bottom-up from the
   initial width `2T+1` performs exactly
   `sum_{t=0}^{T-1} (2(T-t)-1) = T^2` local rule evaluations.  Explicit
   output therefore requires `Omega(T^2)` cells, which is impossible in
   `poly(g, log N, log T)` when `T` is super-polylog.
4. **Rectangle spacetime field:** rows `0..T` and positions `i-T..i+T` have
   `(T+1)(2T+1)` cells; even larger output.

**Theorem 1 (proved; exact naive cone costs).**  Let
`M(N,i,T) = |[i-T,i+T] intersect [0,N-1]|`.  The direct light-cone algorithm
computes `w_T[i]` exactly with `T^2` rule evaluations and `M(N,i,T)` initial
row-cell accesses (plus `2T+1` initial positions if outside-row zeros are
also read, or just `M` if outside values are supplied as constant 0).  Its
time is `O(g*M + T^2)` on an SLP row.  Moreover:
`M <= min(N, 2T+1)`, and for fixed `i in [0,N-1]`, `M=N` whenever
`T >= max(i, N-1-i)`, in particular whenever `T >= N-1`.

**Proof.**  Induct on `t`: the cells at time `t` that can influence
`(i,T)` are `[i-(T-t), i+(T-t)]`, width `2(T-t)+1`.  To compute time `t+1`
from time `t` requires the inner `2(T-t)-1` positions; summing gives
`T^2`.  The light cone intersects the initial row exactly in
`[i-T,i+T] intersect [0,N-1]`, size `M`.  A single SLP cell query costs
`<= g` node visits by Lemma 1.1.  ∎

**Immediate corollary (proved).**  Naive cone expansion is polynomial in
`N`, `T`, `g`, but not in `g, log N, log T` uniformly: e.g. `T = 2^L` gives
`T^2 = 2^{2L}` rule evaluations with `L = log T` bits of input.  The rest of
this lane characterises exactly which rules admit algorithms avoiding this
expansion in the stated access models.

### 1.4 Uniformity hypotheses (R fixed vs R input)

* **R-fixed:** a separate algorithm per rule `R`, with runtime bounded by a
  polynomial `p_R(g, log N, log T)` whose degree/constants may depend on `R`.
* **R-uniform:** one algorithm taking `R` (8 bits for ECA) as input, runtime
  `poly(|R|, g, log N, log T)` or a single polynomial independent of `R`.

**Theorem 2 (proved; uniformity collapse for ECA).**  For radius-one binary
rules the two notions coincide: there are only 256 rules, so if `p_R` is a
polynomial for each rule, then `p(n)=max_R p_R(n)` is a polynomial (finite
maximum of polynomials) and bounds all 256 rules with the same algorithm
dispatching on `R`.  Hence `R` fixed vs `R` input changes only constants,
not polynomial complexity, for the 256 ECA.  (For parameterised rules where
the radius/symbol alphabet grows, this equivalence need not hold and no
claim is made here.)

For lower-bound statements in this lane, per-rule (`R` fixed) statements are
used whenever possible; they are logically stronger than uniform ones.

### 1.5 Coefficient field and characteristic hypotheses

The additive/affine analysis is over the field **GF(2)**, identifying the
Boolean rule with its algebraic normal form (ANF) over GF(2).  The Frobenius
identity `p(S)^{2^k}=p(S^{2^k})` and the mod-2 cancellations are
characteristic-2 facts.  Over `Q` or characteristic `0`, `p^T` has integer /
rational binomial coefficients with no mod-2 cancellation and non-monomial
support is typically dense; no theorem below is claimed there.  For finite
fields of characteristic `p>2` an analogous base-`p` Frobenius/digit DP exists
with carry bounded by `(p-1)*deg p`, but is not implemented or claimed here.
We have deliberately covered both readings of "field": the **coefficient
field** is GF(2), and the **spacetime field/output** distinction is Section
1.3.

---

## 2. Complete structural classification of the 256 elementary rules

**Theorem 3 (proved by exhaustive exact enumeration).**  All 256 radius-one
binary rules decompose disjointly as follows (lists from
`core.classify_rules()`; checked in `check_rule_classification`):

| class | count | exact rules |
|---|---:|---|
| constants | 2 | 0, 255 |
| literals / shifts / complements | 6 | 15, 51, 85, 170, 204, 240 |
| affine non-monomial | 8 | 60, 90, 102, 105, 150, 153, 165, 195 |
| associative AND/OR cone rules | 8 | 128, 136, 160, 192, 238, 250, 252, 254 |
| nilpotent-by-two nonlinear | 4 | 8, 64, 239, 253 |
| remaining nonlinear rules | 228 | complement of the above (list in `data/results.json`) |

Checks: `2+6+8+8+4+228 = 256`.

Other exact predicates (same enumeration):

* **Affine rules (16):** `0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165,
  170, 195, 204, 240, 255`.
  **Linear/additive rules (8):** `0, 60, 90, 102, 150, 170, 204, 240`.
  **Affine with constant term 1 (8):** `15, 51, 85, 105, 153, 165, 195, 255`
  (exactly the bitwise complements `R_lin xor 255` of the 8 linear rules).
* **Variable dependence classes:** none `2` (`0,255`); `l` `2` (`15,240`);
  `c` `2` (`51,204`); `h` `2` (`85,170`); `lc` `10` (`3,12,48,60,63,192,
  195,207,243,252`); `lh` `10` (`5,10,80,90,95,160,165,175,245,250`); `ch`
  `10` (`17,34,68,102,119,136,153,187,221,238`); `lch` `218`.
* **Local algebraic degree over GF(2):** degree 0: 2 rules; degree 1: 14;
  degree 2: 112; degree 3: 128.  (Affine = degree `<=1`: 2+14=16.)
* **Permutivity:** left 16, right 16, center 16; both left and right exactly
  `{90,105,150,165}` (all affine); nonlinear permutive rules: 8 left, 8
  right, 8 center (exact lists in `data/results.json`).
* **Monotone:** 20 rules; **self-dual:** 16; **zero-preserving:** 128;
  **one-preserving:** 128.
* **Raw local black-box decision-tree depth** (3-input truth table, exact
  values in `{0,1,2,3}`): depth 0: 2; depth 1: 6 (exactly the literals);
  depth 2: 54 (= 30 two-variable-dependent + 24 three-variable-dependent
  multiplexer-like rules); depth 3: 194.

**Proof/evidence.**  For each rule the truth table, ANF Möbius transform,
essential-variable test, permutivity/monotonicity/self-duality tests and
exact decision-tree recursion are evaluated on a finite 8-entry object; the
counts and lists are exact.  These are finite exhaustive facts about the
256 rules, not asymptotic claims.  The distinction between dependence size
and decision-tree depth matters at `T=1`: e.g. a multiplexer function depends
on 3 variables but has decision-tree depth 2; the exact lists are in
`data/results.json` under `local_decision_tree_depth_lists`.  ∎

---

## 3. Trivial and literal rules (8 rules, all T)

**Theorem 4 (proved; exact formulas).**  Let `w0[j]=0` outside `[0,N-1]`.
For `T=0`, `w_0[i]=w0[i]` for every rule.  For `T>=1`, the 8 rules
independent of at least two input variables are exactly:

| rule | local `f` | exact `w_T[i]` | SLP cell queries |
|---:|---|---|---:|
| 0 | `0` | `0` | 0 |
| 255 | `1` | `1` | 0 |
| 204 | `c` | `w0[i]` | 1 |
| 51 | `not c` | `w0[i] xor (T mod 2)` | 1 |
| 240 | `l` | `w0[i-T]` | 1 (0 if outside) |
| 15 | `not l` | `w0[i-T] xor (T mod 2)` | 1 |
| 170 | `h` | `w0[i+T]` | 1 (0 if outside) |
| 85 | `not h` | `w0[i+T] xor (T mod 2)` | 1 |

**Proof.**  Constants are immediate.  `f=c` and `f=not c` fix I or toggle
every cell each step, giving `w0[i]` and `w0[i] xor (T mod 2)`.
`f=l` gives `w_t[i]=w_{t-1}[i-1]`, so by induction `w_T[i]=w0[i-T]`;
`f=not l` toggles each step and shifts, giving `w0[i-T] xor (T mod 2)`.
`h` / `not h` are mirror images.  Each formula needs at most one SLP random
access (`<= g` node visits) by Lemma 1.1, plus `O(log T)` bit arithmetic for
`i+-T` and `T mod 2`.  Runtime `O(g + log T)` per query, i.e.
`poly(g, log N, log T)` for all `N,T,i`.  ∎

Finite check: exhaustive comparison with triangular simulation on 21 small
words (all 16 length-4 words plus 5 patterns), `T=0..6`, `i=-4..7`, all 8
rules: 14,112 checks, 0 failures (`check_trivial_literal_forms`).

---

## 4. Associative AND/OR nonlinear cone rules (8 rules)

These are the 8 nonlinear rules whose local polynomial in the Boolean
semiring is an associative `AND`/`OR` of 2 or 3 variables.  They are
zero-preserving (`f(0,0,0)=0`), so finite-support configurations remain
finite on the zero-padded line.

**Theorem 5 (proved; exact cone/parity formulas).**  With zero-padded `w0`:

| rule | local `f` | exact `w_T[i]` |
|---:|---|---|
| 128 | `l AND c AND h` | `AND_{j=i-T}^{i+T} w0[j]` |
| 254 | `l OR c OR h` | `OR_{j=i-T}^{i+T} w0[j]` |
| 192 | `l AND c` | `AND_{j=i-T}^{i} w0[j]` |
| 252 | `l OR c` | `OR_{j=i-T}^{i} w0[j]` |
| 136 | `c AND h` | `AND_{j=i}^{i+T} w0[j]` |
| 238 | `c OR h` | `OR_{j=i}^{i+T} w0[j]` |
| 160 | `l AND h` | `AND_{s=0}^{T} w0[i-T+2s]` |
| 250 | `l OR h` | `OR_{s=0}^{T} w0[i-T+2s]` |

All formulas hold for every `T>=0`, including `T=0` (they reduce to
`w0[i]`), with out-of-row positions taking value 0.

**Proof.**  Induct on `T`.  For rule 128, assume
`w_t[k]=AND_{j=k-t}^{k+t}w0[j]`.  Then
`w_{t+1}[i]=w_t[i-1] AND w_t[i] AND w_t[i+1]`; the intersection of the
three intervals `[i-1-t,i-1+t]`, `[i-t,i+t]`, `[i+1-t,i+1+t]` is
`[i-(t+1),i+(t+1)]` and `AND` is idempotent/associative, so duplicate
positions do not matter.  Rule 254 is the dual with `OR`.  For rule 192,
`w_t[i-1] AND w_t[i]` has intervals `[i-1-t,i-1]` and `[i-t,i]`, whose union
is `[i-(t+1),i]`; rule 252 dual.  Rule 136 uses `w_t[i] AND w_t[i+1]` with
union `[i,i+t+1]`; rule 238 dual.  For rule 160,
`w_t[i-1] AND w_t[i+1]` is the union of two step-2 progressions
`{i-t-1, i-t+1,...,i+t-1}` and `{i-t+1,...,i+t+1}`, which is exactly
`{i-(t+1)+2s : s=0..t+1}`; rule 250 dual.  Out-of-row values are the
zero-padded constants.  ∎

### 4.1 SLP range-summary algebra and complexity

**Lemma 6 (proved; finite-state range summaries on an SLP).**  Precompute for
every grammar node `u`:

* `len[u]`;
* `AND/OR/XOR` of all bits in `expand(u)`;
* for each parity `p in {0,1}`, `AND/OR/XOR` of bits at local positions
  `r == p (mod 2)` (empty-set identities `AND=True`, `OR=False`, `XOR=0`).

For `u=cat(a,b)`, if `len[a]` is odd the right child's local parities are
flipped; otherwise they are unchanged.  This computes all summaries in
`O(g)` sequential operations.  For any interval `[lo,hi)` and optional
absolute parity `p`, `slp_range_query` returns the exact aggregate using at
most **`4g+1`** inspected grammar-node occurrences; the query visits at most
two boundary nodes per tree level (each enters at most two children), and
full subtrees return their precomputed summary immediately.

**Theorem 7 (proved; nonlinear compressed prediction).**  Each of the 8
AND/OR rules can be evaluated in `O(g)` node visits plus `O(log T)` word
arithmetic for endpoints, for **all** `N>=1`, all `T>=0`, all `i in Z`.
Explicitly:

* AND rules: if the required interval/progression contains any out-of-row
  position, return `0` (zero padding); otherwise perform one range query with
  `op="and"` (and parity `(i+T) mod 2` for rule 160).
* OR rules: clamp the interval/progression to `[0,N-1]`, return `0` if empty,
  otherwise perform one range query with `op="or"`.

Thus these 8 **nonlinear** rules satisfy the `poly(g, log N, log T)` target
(on the zero-padded line), including at huge `T` such as `10^18` and `2^60`.
This is a genuine nontrivial nonlinear family beyond shifts/literals.

**Proof.**  The closed forms are Theorem 5.  Applying Lemma 6 to the
interval/progression gives `O(g)` visits; checking endpoint conditions and
computing `i+-T`, parity uses `O(log T)` bit operations.  ∎

Finite checks: all 8 rules against triangular simulation on 21 words,
`T=0..6`, `i=-4..7` (28,224 checks, 0 failures); SLP range summaries against
expanded words on all intervals for small grammars and all three ops/parities
(153,187 checks, 0 failures; max observed range-query visits **33** against
bound `4g+1 <= 41`); compressed AND/OR predictions on grammar fixtures (9,936
checks) and 480 huge-`T` checks, 0 failures.

### 4.2 Black-box query complexity of AND/OR rules

Let `m` be the number of distinct row variables in the cone intersection
(after zero-padding: outside zeros make AND rules constant 0; they are
ignored by OR).

**Lemma 8 (proved).**  The deterministic decision-tree complexity of AND (or
OR) of `m >= 1` variables is exactly `m`: the all-ones input (AND) or
all-zeros input (OR) forces every variable to be queried before the output
is certified; querying all `m` variables suffices.  If `m=0`, the function is
constant and complexity is 0.

**Corollary 8.1.**  For the 8 AND/OR rules, exact black-box query counts are:
rule 128: `2T+1` if `[i-T,i+T] subset [0,N-1]`, else 0; rule 192/136:
`T+1` if the one-sided interval is inside row, else 0; rule 160: `T+1` if the
step-2 progression lies inside row, else 0; rule 254: size of
`[i-T,i+T] intersect [0,N-1]`; rule 252/238: size of clamped one-sided
interval; rule 250: number of progression positions in row.  Hence for
`T < N/2` and interior `i`, worst-case black-box queries are `Theta(T)`, not
`O(poly(log T))`.

**Access-model separation:** rule 128 on the all-ones doubling chain
`N=2^(g-1)` at an interior cell with `T=N/2` needs `2T+1=Theta(N)` black-box
cell queries and `Theta(N^2)` direct cone evaluations, but the SLP range
summary answers in `O(g)` visits.  "Can be evaluated without expanding the
light cone" is therefore a statement about the access model, not only the
rule.

---

## 5. Nilpotent-by-two finite-memory class (6 rules)

**Theorem 9 (proved; constant after two steps).**  Exactly six elementary
rules become spatially constant on every configuration after at most two
updates:

| rule | local `f` | constant value | first constant time |
|---:|---|---:|---:|
| 0 | `0` | 0 | 1 |
| 255 | `1` | 1 | 1 |
| 8 | `not l AND c AND h` | 0 | 2 |
| 64 | `l AND c AND not h` | 0 | 2 |
| 239 | `not (l AND not c AND not h)` | 1 | 2 |
| 253 | `not (not l AND not c AND h)` | 1 | 2 |

**Proof.**  Rules 0 and 255 are immediate.  For rule 8 (`f=1` only at
`(l,c,h)=(0,1,1)`), `w_1[i]=not x_{i-1} AND x_i AND x_{i+1}` and
`w_1[i+1]=not x_i AND x_{i+1} AND x_{i+2}`; requiring both to be 1 (necessary
for `w_2[i]=1` at center position `i`) forces `x_i=1` and `x_i=0`,
impossible; hence `w_2=0`.  For rule 64 (`l AND c AND not h`), `w_1[i-1]`
requires `x_i=0` while `w_1[i]` requires `x_i=1`; both cannot be 1, so
`w_2=0`.
For rule 239 (`not(l AND not c AND not h)`), a zero at time 2 requires
`(w_1[i-1],w_1[i],w_1[i+1])=(1,0,0)`.  `w_1[i]=0` forces
`(x_{i-1},x_i,x_{i+1})=(1,0,0)`, in particular `x_i=0`; `w_1[i+1]=0` forces
`(x_i,x_{i+1},x_{i+2})=(1,0,0)`, in particular `x_i=1`, contradiction; hence
`w_2=1`.  For rule 253 (`not(not l AND not c AND h)`), a zero at time 2
requires `(w_1[i-1],w_1[i],w_1[i+1])=(0,0,1)`.  `w_1[i]=0` forces `x_i=0`,
while `w_1[i-1]=0` forces `x_i=1`, contradiction; hence `w_2=1`.  The four
nonlinear cases are also exhaustively verified on all 32 five-variable cone
assignments (`cell_truth_table_analysis(r,2)`: degree 0, constant values
above).  ∎

**Prediction algorithm.**  For `T>=2`, output the constant.  For `T=1`, query
`w0[i-1],w0[i],w0[i+1]` (3 SLP queries `<=3g` visits) and apply `f_R`;
for `T=0`, query `w0[i]`.  Time `O(g)` / `O(1)` independent of `N,T`.

**Exact bounded certificate.**  An exhaustive truth-table scan of all 256
rules at `T=2` shows exactly these six rules have degree 0 (constant)
output, with the constant values in the table; the same scan at `T=3` and
`T=4` produces the same six rules and values, so no additional rule becomes
constant by time 4.  A complete all-`T` nilpotence classification is not
claimed beyond this bounded certificate (`check_nilpotent_two`: 6,444 checks,
0 failures).  The four non-affine nilpotent-in-2 rules are a finite-memory
subclass distinct from literals.

---

## 6. Affine rules and the constant-offset reduction

**Theorem 10 (proved; affine offset).**  Let `R` be one of the 16 affine
rules, so `f_R = L(l,c,h) xor 1` where the linear part `L` is one of the 8
linear rules (or `f_R=L` if the constant term is 0).  For every initial
configuration and every `T>=0`:

    w_T[i] = u_T[i] xor c_T,

where `u_t` evolves under the linear rule `L` from `u_0=w0`, and
`c_0=0`, `c_{t+1} = lambda*c_t xor 1` with `lambda = L(1,1,1) in {0,1}`.
Closed form:

* `lambda=0`: `c_0=0`, `c_T=1` for all `T>=1`;
* `lambda=1`: `c_T = T mod 2`.

Explicit partition of the 8 affine rules with constant term 1:

| linear part `L` | `lambda` | affine rule `R=L xor 255` | offset `c_T` |
|---:|---:|---:|---|
| 0 | 0 | 255 | 0 at T=0, 1 for T>=1 |
| 60 | 0 | 195 | 0 at T=0, 1 for T>=1 |
| 90 | 0 | 165 | 0 at T=0, 1 for T>=1 |
| 102 | 0 | 153 | 0 at T=0, 1 for T>=1 |
| 150 | 1 | 105 | `T mod 2` |
| 170 | 1 | 85 | `T mod 2` |
| 204 | 1 | 51 | `T mod 2` |
| 240 | 1 | 15 | `T mod 2` |

**Proof.**  Induction on `t`: substituting the ansatz into the affine rule
gives `u_{t+1} xor (lambda c_t xor 1)`.  Since `L` is GF(2)-linear and
`L(1,1,1)=lambda`, the constant vector `1` is an eigenvector of `L` with
eigenvalue `lambda`, so the recurrence only depends on `lambda`.  Solving the
scalar recurrence gives the stated closed forms.  ∎

Finite checks: recurrence vs closed form for all 16 affine rules `T=0..64`;
exhaustive simulation comparison on all 16 length-4 words, `T=0..5`,
`i=-2..6` (14,880 checks, 0 failures).

**Corollary 10.1.**  Affine prediction reduces to linear prediction plus
`O(log T)` (indeed `O(1)`) offset arithmetic.  Consequently every
algorithm/query bound for the linear part applies unchanged to the affine
rule with constant term 1 (the offset does not change the dependency set or
black-box query complexity; if the linear part is zero, the output is
constant for `T>=1`).

---

## 7. Additive rules: Frobenius/shift polynomials, coefficients, support

### 7.1 Polynomial representation and Frobenius

For a linear rule with exponent set `D subset {-1,0,1}`
(`rule 60: {0,1}`, `90: {-1,1}`, `102: {-1,0}`, `150: {-1,0,1}`, `170:
{-1}`, `204: {0}`, `240: {1}`, `0: empty`),

    p(S) = sum_{d in D} S^d  in GF(2)[S,S^-1],
    W_t(S) = sum_{j in Z} w_t[j] S^j = p(S)^t W_0(S),

so `w_T[i] = XOR_{d in Z} c_T(d) w0[i-d]` with
`c_T(d) = [S^d] p(S)^T` (finite sum; zero-padded `w0`).

**Theorem 11 (proved; Frobenius factorization).**  For all `T>=0`,
`p(S)^{2^k}=p(S^{2^k})` over GF(2), hence

    p(S)^T = product_{k: bit_k(T)=1} p(S^{2^k}).

**Proof.**  Characteristic 2: `(sum a_d S^d)^{2^k} = sum a_d^{2^k}
S^{d 2^k} = sum a_d S^{d 2^k}` because cross terms cancel and `a_d in
GF(2)`.  Grouping the binary expansion of `T` gives the product.  ∎

### 7.2 Exact coefficient automaton (all additive rules)

**Theorem 12 (proved; 2-state carry digit DP).**  Let `D` be a nonempty
subset of `{-1,0,1}`, `m0 = min(D)`, `q(S)=S^{-m0} p(S)` (exponents in
`{0,1,2}`), and `q = sum q_e S^e`.  Then for every `T>=0` and integer `d`,
`c_T(d)` equals the parity of choices `e_k in supp(q)` for each set bit
`T_k=1` (and `e_k=0` when `T_k=0`) satisfying
`sum_k e_k 2^k = d - m0*T`.  This parity is computed by a deterministic
digit DP over bits `k=0,1,...` with carry state in `{0,1}` and transitions

    (carry, e_k) -> carry' = (carry + e_k - target_bit_k)/2
    when carry + e_k == target_bit_k (mod 2).

The number of bit steps is `max(bitlen(T), bitlen(target)) + 2`, so any single
coefficient is computable in `O(log T)` word/bit operations (the transition
table has at most 3*2 entries; constant size for radius-one rules).

**Proof.**  `q(S)^T = prod_{k:T_k=1} (sum_e q_e S^{e 2^k})`.  Expanding an
arbitrary subset of choices yields exponent `sum_k e_k 2^k`; coefficient is
the parity of the number of such choices.  Reading bits from least
significant, `e_k + carry` must match the target bit, and the outgoing carry
is the quotient by 2.  Because `e_k <= 2`, starting from carry 0 the carry
never exceeds 1 (induction: `(1+2)/2 = 1`), so the state set is exactly
`{0,1}`.  Flushing with leading zero bits accepts iff final carry is 0.  ∎

Exact checks: digit DP equals sparse GF(2) polynomial power for all 8 linear
rules, all `T <= 127`, all offsets in the support box (`64,019` checks
including support formulas, 0 failures), plus large-`T` cases
`T in {255,256,511,1023}` for the four non-monomial linear rules (all support
offsets verified 1 and deterministic near-support zeros verified 0).

### 7.3 Closed-form supports for two-term rules and Rule 150

**Theorem 13 (proved; exact supports).**

1. **Monomial rules** (`p=S^d`, `d in {-1,0,1}`: rules 170, 204, 240) have
   `supp(p^T)` singleton `{dT}` for every `T>=0`; the zero rule (`D=empty`)
   has empty support for `T>=1` and `{0}` for `T=0`.
2. **Two-term rules** `60 (1+S)`, `90 (S^-1+S)`, `102 (1+S^-1)` have
   `|supp(p^T)| = 2^{popcount(T)}` for every `T>=0`:
   * rule 60: `supp = {s : s submask of T}`,
     `w_T[i] = XOR_{s submask T} w0[i-s]`;
   * rule 102: `supp = {-s : s submask of T}`,
     `w_T[i] = XOR_{s submask T} w0[i+s]`;
   * rule 90: `supp = {2s-T : s submask of T}`,
     `w_T[i] = XOR_{s submask T} w0[i+T-2s]`.
3. **Rule 150** (`p=S^{-1}+1+S`, `q=1+S+S^2`):
   * for `T=2^k` (`k>=0`), `supp(p^T)` has exactly 3 elements
     `{-2^k,0,2^k}` (Frobenius);
   * for the full dyadic block `T=2^k-1`, the support size is exactly

         a_k = (4*2^k - (-1)^k) / 3  =  (2^{k+2} - (-1)^k)/3.

**Proof.**

1. Monomial: `(S^d)^T=S^{dT}`; zero rule immediate.
2. By Theorem 11, for a two-term `p` each set bit of `T` contributes a factor
   with two monomials; monomials are `S^{sum_{k in K} d_k 2^k}`.  For rule 60
   (`d in {0,1}`) each subset of bits of `T` gives a distinct exponent
   (binary expansion uniqueness), so exactly `2^{popcount T}`.  Rules 102 and
   90 are shifts/scalings of the same set: `(1+S^{-1})^T` and
   `S^{-T}(1+S^2)^T`; for rule 90 exponents `2s-T`, `s` submask of `T`, are
   distinct because `2` is invertible on integers.  The explicit sums follow
   from convolution `W_T=p^T W_0`.
3. For `T=2^k`, Frobenius gives `p^{2^k}=S^{-2^k}+1+S^{2^k}`, three distinct
   terms.  For `T=2^k-1=N-1` with `N=2^k`, let `Q_k=q^{N-1}`.  Since
   `q^N=(1+S+S^2)^N=1+S^N+S^{2N}` by Frobenius, `q Q_k=1+S^N+S^{2N}`.
   Write `Q_k=sum_n c_n S^n` (`0<=n<=2N-2`).  Comparing coefficients:
   `c_0=1`, `c_1=1`, and for `2<=n<=N-1`, `c_n=c_{n-1}+c_{n-2}` over GF(2),
   so `c_n=0` iff `n == 2 (mod 3)` in this range.  At `n=N`,
   `c_N=1+c_{N-1}+c_{N-2}`:
   * if `k` even (`N == 1 mod 3`): `c_{N-1}=1, c_{N-2}=0`, so `c_N=0`, and
     for `n>N` the recurrence `c_n=c_{n-1}+c_{n-2}` has period 3 with zeros
     at `n == 1 (mod 3)`;
   * if `k` odd (`N == 2 mod 3`): `c_{N-1}=1, c_{N-2}=1`, so `c_N=1`, and
     zeros for `n>N` occur at `n == 0 (mod 3)`.

   Counting zeros:
   * `k` even: zeros before `N`: `(N-1)/3`; zeros in `[N,2N-2]`:
     `(N-1)/3`; total `m_k=2(N-1)/3`, support
     `(2N-1)-m_k=(4N-1)/3`;
   * `k` odd: zeros before `N`: `(N-2)/3`; zeros in `[N,2N-2]`:
     `(N-2)/3`; total `m_k=2(N-2)/3`, support `(4N+1)/3`.

   Since `4N - (-1)^k = 4N-1` for even `k` and `4N+1` for odd `k`, the
   formula follows.  `k=0` is trivial (`N=1`, support 1) and matches.  ∎

Exact checks: support formulas for all 8 linear rules `T=0..255`; Rule 150
block formula verified for `k=0..12` (at `k=12`, `T=4095`, support 5,461);
power-of-two support 3 verified `k=0..10`; exact match to digit DP.

### 7.4 Exact black-box query complexity of affine rules

**Theorem 14 (proved; linear decision-tree complexity).**  Regard `w_T[i]` as
a Boolean function of the row variables `x_0,...,x_{N-1}`.  For an affine
rule `f=L xor 1` (or linear `L`), let

    S_T(i) = { j in [0,N-1] : c_T(i-j) = 1 },

where `c_T=[S^d]p_L(S)^T`.  Then the exact deterministic black-box query
complexity is

    Q_T(i) = |S_T(i)| if S_T(i) nonempty, and 0 otherwise.

**Proof.**  By Corollary 10.1, `w_T[i] = (XOR_{j in S_T(i)} x_j) xor c_T`,
where `c_T` is a known constant (also when the linear part is zero:
`S_T(i)=empty`).  If `m=|S_T(i)| >= 1`, consider the all-zero input: if a
variable `j in S_T(i)` is not queried, flipping it leaves all queried
answers unchanged but flips the output, so every algorithm must query all `m`
variables; querying all `m` suffices.  If `m=0`, the function is constant and
needs 0 queries.  ∎

**Corollary 14.1 (exact query counts on wide rows).**  Take wide row
`N=2T+1` and `i=T`, so every nonzero coefficient offset in `[-T,T]` maps to a
distinct row cell and `|S_T(i)|=support size`.

* Monomial/trivial linear rules: `Q<=1`.
* Two-term rules 60,90,102: `|S_T(i)|=2^{popcount(T)}`.  For `T=2^k-1`,
  `Q=2^k=T+1=Theta(T)`; for `T=2^k`, `Q=2`.  Exact fixtures: `T=7 -> 8`,
  `T=255 -> 256`, `T=1023 -> 1024`.
* Rule 150: at `T=2^k-1`, `Q=a_k=(4*2^k-(-1)^k)/3 ~ (4/3)T=Theta(T)`;
  exact fixtures `T=7 -> 11`, `T=255 -> 341`, `T=1023 -> 1365`; for
  `T=2^k`, `Q=3`.
* General upper bound for Rule 150: `|supp(p^T)| <= 3^{popcount(T)} <=
  3^{|T|}` (at most 3 choices per set bit).

Consequently no non-monomial additive/affine rule has `poly(log T)` worst-case
black-box query complexity: `Q_T(i)` is exponential in the bit length `|T|`
at `T=2^{|T|}-1`, and varies from 2 or 3 at powers of two to `Theta(T)` at
all-ones lengths.  The binary representation of `T`, not just `log T` or `T`,
controls the exact support.

**Row-explicit / SLP-random-access algorithms.**  The exact convolution
formula gives an algorithm using one SLP cell query per row cell in the
dependency interval:

    cost=O(g * M + M * log T),  M=|dependency interval intersect [0,N-1]|,

or, by enumerating only nonzero offsets (possible for two-term rules and for
Rule 150 via the digit automaton), `O(g * Q_T(i) + Q_T(i) log T)` SLP visits.
For explicit rows (`N` input bits), this is `O(N log T)`; for SLPs it is
`poly(g, M, log T)` which is `poly(g, log N, log T)` only when the support /
cone is small.  Whether **general** SLP rows allow non-monomial additive
prediction in `poly(g, log N, log T)` without enumerating the support is left
open (Section 12); the black-box theorem above is the exact query-model
obstruction and does not by itself rule out SLP-aggregation algorithms.

---

## 8. Light-cone-free evaluation, access models, and degree bounds

### 8.1 What "without expanding the light cone" can mean

Two distinct access models are used:

* **Model Q (black-box cell queries):** the algorithm may query individual
  initial cells `w0[j]` and computes the answer with arbitrary logic; cost is
  the number of queries (equivalently `O(g)` time each on an SLP).  Here a
  query lower bound is unconditional but ignores grammar sharing.
* **Model S (SLP-structure access):** the algorithm may inspect grammar nodes
  and use precomputed summaries; preprocessing `O(g)` is allowed.  This is
  the model of the prediction problem's `poly(g, log N, log T)` target.

The separation is real: AND3 rule 128 needs `2T+1=Theta(N)` queries in Model
Q at an interior cell with `T=N/2`, but `O(g)` node visits in Model S using
the range summary.  Conversely, additive non-monomial rules have closed
coefficient automata (Theorem 12) but are still `Theta(T)` in Model Q at
`T=2^{|T|}-1`; whether Model S can aggregate them for arbitrary SLP rows is
open.

### 8.2 T=1 exact query classification for all 256 rules

**Theorem 15 (proved; exact local query complexity).**  At `T=1`, the output
`w_1[i]` is the 3-input local function `f_R(w0[i-1],w0[i],w0[i+1])` on the
row variables (with out-of-row zeros constants).  Over all 256 rules, the
exact deterministic decision-tree depths are:

| depth | count | rules |
|---:|---:|---|
| 0 | 2 | 0, 255 |
| 1 | 6 | 15, 51, 85, 170, 204, 240 |
| 2 | 54 | 30 two-variable-dependent + 24 three-variable-dependent; full lists in `data/results.json` |
| 3 | 194 | remaining rules (includes Rule 30, 110, 128, 232, ...) |

In particular:

* the only rules with `Q_1 <= 1` are exactly the 8 trivial/literal rules;
* every other 248 rules requires at least 2 queries already at `T=1`;
* 24 rules depend essentially on all three local variables yet admit a
  depth-2 query strategy (multiplexer structure), so **dependency support size
  is not the same as decision-tree depth**; only for linear/affine and
  AND/OR functions do the two coincide.

**Proof/evidence.**  Exact recursive decision-tree computation on each of the
256 8-entry truth tables (`core.local_decision_tree_depth`); the assertion
`depth_lists[0]=[0,255]`, `depth_lists[1]=literal rules`, and the count table
are checked in `check_rule_classification`.  For `T=1` the 3 variables are
independent row variables (when `i` has both neighbours inside the row), so
local decision-tree depth equals exact black-box query complexity; boundary
`i` can only reduce it by fixing variables to 0.  Upper/lower bounds are
exhaustive over 3 variables.  ∎

### 8.3 Algebraic degree lower bounds and measured degree growth

**Lemma 16 (standard, proved).**  Any GF(2) decision tree of depth `d`
computes a polynomial of algebraic degree at most `d`.  Hence deterministic
black-box query complexity `Q >= deg(w_T[i])` (as a function of the cone
variables), for any rule and `T`.

Proof sketch: induction on depth; `if x then g else h = h + x(g+h)` over
GF(2) increases degree by at most 1.

Exact finite degree table (`check_truth_table_degrees`, bit-parallel truth
tables over all `2^(2T+1)` cone assignments):

| T | degree distribution across all 256 rules |
|---:|---|
| 0 | `{1: 256}` |
| 1 | `{0: 2, 1: 14, 2: 112, 3: 128}` |
| 2 | `{0: 6, 1: 14, 2: 12, 3: 54, 4: 90, 5: 80}` |
| 3 | `{0: 6, 1: 14, 2: 20, 3: 20, 4: 34, 5: 56, 6: 68, 7: 38}` |
| 4 | `{0: 6, 1: 14, 2: 12, 3: 26, 4: 16, 5: 16, 6: 32, 7: 36, 8: 50, 9: 48}` |

For `T>=1`, degree-0 rules are exactly the 6 nilpotent-by-two rules
(constant values as in Theorem 9); degree-1 rules are exactly the 14 affine
rules other than `0,255`; every nonlinear rule has degree `>=2` (checked
`T<=4`).

**Proved exact degrees for structured classes.**

* Every nonconstant affine rule has degree 1 for all `T>=0` (Theorem 14);
  constant rules `0,255` have degree 0 for `T>=1`.
* Every AND/OR rule has algebraic degree equal to the number of cone
  variables in its formula: `2T+1` for rules 128/254, and `T+1` for rules
  192/252/136/238/160/250, for all `T>=0` (AND is a single monomial; OR of
  `m` variables equals `1+prod_j(1+x_j)` and contains the full product
  monomial of degree `m`).  This gives `Q >= 2T+1` or `Q >= T+1`, matching
  Lemma 8 exactly.
* Selected nonlinear probe degree sequences for `T=0..6` (exact finite
  certificate; `selected_t_max=6`, each cell truth table has at most
  `2^13=8192` bits):

| rule | degree sequence `T=0..6` | local class |
|---:|---|---|
| 30 | `1,2,3,5,7,9,11` | left-permutive nonlinear, `f=l xor c xor h xor ch` |
| 110 | `1,3,5,6,8,10,11` | neither left/right permutive, nonlinear |
| 128 | `1,3,5,7,9,11,13` | AND3 (proved `2T+1`) |
| 150 | `1,1,1,1,1,1,1` | affine linear (proved degree 1) |
| 160 | `1,2,3,4,5,6,7` | l AND h (proved `T+1`) |
| 192 | `1,2,3,4,5,6,7` | l AND c (proved `T+1`) |
| 232 | `1,2,4,6,8,10,12` | majority, monotone self-dual |

The linear-looking tails in the table are exact only up to the stated cap
except for the classes with proofs above; general formulas for rules 30, 110,
232 are not claimed as proved (Section 12).

---

## 9. Permutive and other candidate classes

**Theorem 17 (proved; permutive structure and insufficiency).**

1. A radius-one binary rule is left-permutive iff there exists a Boolean
   `g(c,h)` with `f(l,c,h)=l xor g(c,h)`; right-permutive iff
   `f(l,c,h)=h xor g(l,c)`; center-permutive iff
   `f(l,c,h)=c xor g(l,h)`.  Hence a permutive rule is affine in the
   permutive variable but may be nonlinear in the other two.
2. Counts are 16 left, 16 right, 16 center; both-left-and-right is exactly
   `{90,105,150,165}` (all affine).  Among the 16 left-permutive rules, 8 are
   globally affine and 8 nonlinear: `{30,45,75,120,135,180,210,225}`.
   Right-permutive nonlinear: `{86,89,101,106,149,154,166,169}`;
   center-permutive nonlinear: `{54,57,99,108,147,156,198,201}`.
3. Rule 30 is left-permutive nonlinear with
   `f_30(l,c,h)=l xor (c OR h)=l xor c xor h xor ch` (degree 2).  Rule 110 is
   neither left- nor right-permutive and is nonlinear.
4. **Permutivity does not imply cheap compressed prediction.**  The only
   implication proved here is local variable invertibility; there is no
   Frobenius/shift decomposition for nonlinear permutive rules (degree is 2
   at `T=1`, whereas affine rules have degree 1).  Rule 30/110 compressed
   prediction hardness is **conjectural**, not proved (Section 12); their
   degree lower bounds at `T<=6` (Lemma 16) do prove growing black-box query
   lower bounds at those finite horizons (e.g. rule 30 at `T=6` has degree 11,
   so any black-box algorithm needs at least 11 cell queries; rule 110 needs
   at least 11).

**Other screening facts (exact enumeration).**  Monotone rules: 20;
self-dual: 16; zero-preserving: 128; one-preserving: 128.  The majority rule
232 is monotone and self-dual; its exact degree sequence `T=0..6` is
`1,2,4,6,8,10,12`, but no closed-form compressed prediction algorithm is
proved here.  Rule 110/Rule 30 universality/chaos is a classical structural
label, not used as a complexity proof; compressed hardness requires its own
reduction (lane 7 / future work).

---

## 10. Exact finite validation summary

All checks are deterministic and exact; caps are the declared limits.

| check battery | scope / cap | checks | failures |
|---|---|---:|---:|
| `check_rule_classification` | all 256 rules, predicates/lists/DT depth | 69 | 0 |
| `check_truth_table_degrees` | all 256 rules `T<=4`; 7 probes `T<=6` | 1,350 | 0 |
| `check_trivial_literal_forms` | 8 rules, 21 words, `T<=6`, `i in [-4,7]` | 14,112 | 0 |
| `check_and_or_forms` | 8 rules, 21 words, `T<=6`, `i in [-4,7]` | 28,224 | 0 |
| `check_nilpotent_two` | all 256 at `T=2,3,4`; 6 rules x 21 words | 6,444 | 0 |
| `check_affine_rules_and_offset` | 16 rules offset recurrence `T<=64`; sim `T<=5` | 14,880 | 0 |
| `check_additive_algebra` | 8 linear rules `T<=255`; digit DP `T<=127`; Rule150 blocks `k<=12` | 64,019 | 0 |
| `check_blackbox_query_certificates` | affine wide-row support/query counts; AND/OR cases | 436 | 0 |
| `check_slp_bounds_and_range` | doubling `g<=10`, alternating/Fibonacci, range queries, compressed/huge-T predictions | 153,187 | 0 |
| `check_slp_point_bound` | doubling chain `g=1..10`, both terminal bits | 40 | 0 |
| `check_boundary_and_cost_formulas` | cone cost formulas and line-vs-ring witnesses | 304 | 0 |
| **total** | 11 batteries | **283,065** | **0** |

Key concrete fixtures:

* SLP chain bound tight: `g=10 -> N=512=2^9`, every queried cell visits
  exactly 10 nodes.
* Range query max observed visits over grammar fixtures: **33** (bound
  `4g+1 <= 41`); all interval/op/parity results match expanded-word brute
  force.
* Compressed AND/OR predictions: 9,936 small-fixture checks and 480 huge-`T`
  checks (`T=10^18+7`, `2^60-1`, `2^61+12345`) all agree with independent
  closed-form endpoint checks.
* Rule 150 full-block supports: `k=8 -> T=255 -> 341`; `k=10 -> T=1023 ->
  1365`; `k=12 -> T=4095 -> 5461`, all matching
  `(4*2^k-(-1)^k)/3`; power-of-two rows `T=1,2,4,...,1024` have 3 terms.
* Two-term supports: `T=255 -> 256`, `T=1023 -> 1024`, `T=2^k -> 2`.
* Boundary witnesses: rule 170 line 0 vs ring 1; rule 90 `N=2` line 1 vs ring
  0.

---

## 11. Negative results, counterexamples, limitations

1. **Output-field impossibility is a lower bound, not an algorithm obstacle.**
   The causal cone has `(T+1)^2` cells and requires `T^2` rule evaluations to
   fill; the whole row has `N` bits.  No output-only target can materialise
   them in `poly(g, log N, log T)` when `T` or `N` is super-polylog.  All
   positive theorems in this lane are output-only.
2. **Naive SLP random access is not the target for general additive rules.**
   The exact convolution formula gives `O(g*M + M log T)` where
   `M=|[i-T,i+T] intersect [0,N-1]|`; `M` can be `Theta(N)` or `Theta(T)`,
   exponential in `g` / `log T`.  The coefficient automaton computes one
   coefficient in `O(log T)` but does not eliminate the sum over up to
   `2^{popcount T}` support positions.
3. **Black-box complexity vs SLP summaries.**  AND/OR rules are `Theta(T)` in
   Model Q yet `O(g)` in Model S (rule 128/orthogonal example).  Additive
   non-monomial rules are `Theta(T)` in Model Q at `T=2^{|T|}-1`.  No single
   access-model-free answer exists; the model must be stated.
4. **Small-instance reversals / binary dependence.**  Rule 90 at `T=2^k` has
   support 2, at `T=2^k-1` support `2^k`; Rule 150 at `T=2^k` has support 3,
   at `T=2^k-1` support `(4*2^k-(-1)^k)/3`.  A formula depending only on
   `T` as a magnitude or on `log T` cannot describe the exact query cost;
   binary digits matter.
5. **Boundary model changes predictions.**  Zero-padded line vs ring N=3
   rule 170 and N=2 rule 90 are exact witnesses (Section 1.1).  Ring results
   are not claimed.
6. **Permutivity is not enough.**  8 nonlinear rules are left-permutive,
   including Rule 30 whose algebraic degree grows at least through `T=6`;
   permutation implies local invertibility in one variable, not linearity,
   Frobenius structure, or compressed evaluation.
7. **Uniformity is not a complexity separator for ECA.**  R-fixed and
   R-uniform polynomial classes coincide because there are only 256 rules
   (Theorem 2); asymptotic exponent differences cannot be inferred from the
   finite ECA table.  For larger alphabets/radii the question is open.
8. **Characteristic 2 is essential.**  Frobenius cancellation and the
   2-state carry automaton are mod-2 facts; no rational/characteristic-0
   support or digit-DP claim is made.
9. **Non-commutativity of `T=1` dependence and decision-tree depth.**  24
   three-variable-dependent rules have decision-tree depth 2 (multiplexer
   pattern); only affine and AND/OR functions have query count equal to
   support size in our proved classes.  This refutes any automatic
   "dependencies = queries" claim for general nonlinear rules.
10. **Bound on finite-stage nilpotence is a bounded certificate only.**  We
    prove exactly 6 rules are constant by time 2; exhaustive checks at
    `T=3,4` find no additional constant rules, but no all-`T` nilpotence
    classification for the other 250 rules is claimed.
11. **No universal algorithmic classification of the 228 remaining nonlinear
    rules.**  Only T=1 exact query depths, T<=4 degree distributions, and
    selected T<=6 degree sequences are certified; no claim that all are hard
    in a general computational model is proved.

---

## 12. Proof vs conjecture / open problems

### Proved in this lane

* Model formalisation, SLP bounds `N<=2^{g-1}`, point query `<=g`, cone costs
  `(T+1)^2`, `T^2`, output-field lower bounds (Theorems 1, 2, Lemma 1.1).
* Complete exact structural classification of all 256 rules (Theorem 3) and
  exact local decision-tree depth distribution at `T=1` (Theorem 15).
* Closed forms and SLP algorithms for the 8 trivial/literal rules (Theorem
  4), 8 AND/OR nonlinear rules (Theorems 5, 7, Lemmas 6, 8), 6
  nilpotent-by-two rules (Theorem 9).
* Affine offset reduction (Theorem 10).
* Additive Frobenius factorization (Theorem 11), two-state coefficient digit
  DP (Theorem 12), exact support formulas for two-term rules and Rule 150
  dyadic blocks (Theorem 13), exact black-box affine query complexity
  (Theorem 14).
* Permutive structural characterisation and nonsufficiency (Theorem 17),
  algebraic degree lower bound (Lemma 16), exact degree tables/probes as
  bounded certificates.

### Conjectural / open (not proved)

* **Open problem A (general SLP additive prediction):** Is there an algorithm
  computing `w_T[i]` for a non-monomial additive rule (60,90,102,150 or affine
  complements) on an **arbitrary** SLP-compressed initial row in time
  `poly(g, log N, log T)`?  The coefficient sequence is 2-automatic with a
  constant-state carry automaton (Theorem 12), so this is equivalent to
  evaluating an inner product of an SLP word with a 2-automatic mask.  We have
  the exact query-based `O(g*M + M log T)` bound and the black-box
  `Theta(T)` lower bound; no unconditional SLP lower bound or general
  aggregation algorithm is proved here.  This is the main gap between the
  black-box additive results and the compressed target.
* **Conjecture B (nonlinear black-box growth):** For every nonlinear rule
  outside the proved trivial/AND-OR/nilpotent classes, worst-case black-box
  query complexity over `T` grows super-polylogarithmically (in particular is
  unbounded).  Proved for AND/OR rules (`Theta(T)`) and for non-monomial
  additive rules only; checked degrees for `T<=4` all 256 and selected
  `T<=6`; not proved for the remaining 228 nonlinear rules.
* **Conjecture C (Rule 30/Rule 110 compressed hardness):** No
  `poly(g, log N, log T)` compressed prediction algorithm for Rule 30 or Rule
  110.  This is plausible from universality/chaos and from the T<=6 degree
  growth (`11` at `T=6`), but no reduction is proved in this lane; explicit
  CA prediction P-completeness alone does not imply compressed hardness
  because explicit `N` is allowed to be polynomial in `g`.  Lane 7 owns
  reductions/conditional lower bounds.
* **Conjecture D (exact degree formulas):** Observed finite sequences for
  rules 30 (`2T-1` for `T>=2`?), 110, 232 (`2T`?) may persist; only the
  printed `T<=6` values and the proved affine/AND-OR/nilpotent formulas are
  established.
* **Open problem E (ring / periodic boundary):** Characterise compressed
  prediction on a length-`N` ring, where polynomial exponents reduce mod
  `S^N-1`, wrap-around cancellation can occur, and shift rules wrap.  The
  exact line theorems do not automatically transfer (Section 1.1 witnesses).
* **Open problem F (larger radius/alphabet and uniformity):** For
  parameterised rule families where `R` is part of a growing input, R-fixed vs
  R-uniform may differ; characteristic `p>2` Frobenius/carry bounds and
  non-binary alphabets are not analysed here.

---

## 13. Internal relation and what lane 5/7 can use

* Lane 5 (affine/additive SLP algorithms) can instantiate Theorem 12's
  coefficient automaton, Theorem 10's affine offset, and Theorem 13's supports;
  if it finds a general SLP aggregation algorithm for 2-automatic masks it
  resolves Open Problem A and upgrades Theorem 14's Model-Q bounds to a Model
  S tradeoff.  The `O(g*M + M log T)` baseline is exact and should be
  compared against any claimed `poly(g, log N, log T)` algorithm.
* Lane 7 (hardness reductions) should target the remaining nonlinear rules
  under a stated model (e.g. compressed word problem / SLP inner product) rather
  than infer hardness from this lane's finite degree caps.  The AND/OR and
  trivial/nilpotent classes are exact Model-S baselines; the non-monomial
  additive rules (60,90,102,150 and affine complements) are exact Model-Q and
  explicit-row baselines.  Any conditional lower bound must not accidentally
  contradict these baselines; general-SLP additive prediction remains Open
  Problem A.
* Lane 6 (nonlinear ECA screening) receives the exhaustive structural
  predicate table (Section 2) as exact input; no scalar complexity score is
  assigned to rules here.
* Lane 8 (source/novelty audit) should check classical anchors: Frobenius in
  `GF(2)[S,S^-1]`, Lucas's theorem/binomial parity, SLP random access/depth
  bounds, range aggregates on grammars, Boolean decision-tree degree lower
  bound, and automatic sequences/digit DP.  The lane's contribution is the
  exact instantiation, the full 256-rule classification, the exact affine/
  AND-OR/nilpotent and black-box theorems, and the explicit proof/conjecture
  boundary.
