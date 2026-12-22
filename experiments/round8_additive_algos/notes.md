# Lane A2 — Automatic-sequence / SLP-DP algorithms for additive/affine ECA on arbitrary SLPs (Round 8)

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. Everything in this lane is exact integer, boolean or
GF(2) arithmetic. No floating point, random sampling, or wall-clock timing is
used. All finite checks are bounded by explicit caps; asymptotic statements are
derived from the constructions and proofs below, not fitted to small tables.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round8_additive_algos.run_all
python3 -m pytest -q tests/test_round8_additive_algos.py
```

Artifacts:

- `experiments/round8_additive_algos/core.py` — automatic carry automata,
  exact offset-residue SLP DP, all-ones-time O(g) shortcuts, counterexample
  families, 2-kernel/span-rank measurement.
- `experiments/round8_additive_algos/checks.py` — bounded exact batteries.
- `experiments/round8_additive_algos/examples.py` — deterministic tables and
  exact ratios.
- `experiments/round8_additive_algos/data/results.json` — deterministic output
  (SHA-256 and byte count in `manifest.json`).
- `experiments/round8_additive_algos/manifest.json` — source/result hashes and
  pinned parameters.
- `experiments/round8_additive_algos/claims.tsv` — claim ledger.

`run_all` takes about 6–7 s; the test module has 10 tests and passes in about
6.4 s. All check `failures` fields are 0.

## 1. Models and declared cost units

This lane reuses the Round-7 SLP and affine-rule conventions
(`experiments.round7_slp_algorithms.core`):

- Binary-concatenation SLP of size `g`; expanded length `N <= 2^{g-1}`; depth
  `<= g`; program bits use the Round-7 encoding.
- `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`; 16 affine rules, 8 additive.
- Model `infinite`: infinite line, initial support `[0,N)`, zero outside.
- Model `ring`: periodic ring width `N`. The offset-residue DP implements only
  dyadic widths `N = 2^H`; non-dyadic rings are audited as a separate cyclic
  obstruction and use the exact Round-7 term/cone fallbacks.

Exact counted resources:

- SLP nodes/reachable nodes and declared program bits;
- 4x4 GF(2) matrix multiplications and matrix additions (tuple XORs);
- offset-DP memoized `(node, residue)` states, per-node states, and residue-key
  bits `h_u = ceil_log2(len(u))` plus 32 matrix bits per state;
- interval-cover node visits, cover nodes, node parity evaluations;
- distinct aligned dyadic blocks at each height;
- 2-kernel closure size and GF(2) span rank of periodic coefficient vectors;
- Frobenius support size, term updates, SLP queries and node visits.

Caps: offset DP `max_states=200000`,
`max_matrix_multiplications=5000000`; kernel closure cap 100000; canonical
dyadic expansion caps declared on each function; `ResourceLimitError` is raised
rather than running unbounded.

## 2. Exact automatic sequences / linear representations

### 2.1 Coefficient automata — proved/exact

`carry_coefficient_infinite(D,T,x)` is the standalone two-state (`c in {-1,0}`)
carry DP over the bits of `x` and `T`. `carry_coefficient_ring_dyadic` is the
same for `N = 2^H` (with the exact even-`|D|` high-time-bit zero rule), and the
4x4 layered matrices in the offset DP are the state-augmented (borrow, carry)
linear representation over GF(2).

Validation: `check_automatic_coefficients` (4,524 checks, 0 failures):

- all 8 additive rules, `T in {0,1,2,3,5,7,15,31}`, all `x in [-T-3,T+3]`
  (infinite line) — 2-state DP equals Round-7 scalar coefficients;
- all 8 additive rules, `N in {1,2,4,8,16}`, `T in {0,1,2,3,5,17}` — ring DP
  equals Round-7 dyadic coefficients;
- independent closed forms for 7 rules at small and 60/64-bit times;
- finite exact 2-kernel sizes at `T = 2^L - 1`:
  `60: 3,4,5,6,7`, `90: 5,6,7,8,9`, `102: 4,6,8,10,12`,
  `150: 5,7,10,13,16` for `L=1..5`. These are `O(L)` state sequences, not a
  source of exponential state growth on the infinite line.

### 2.2 Rule-150 all-ones support theorem — proved

Let `P_L(S) = prod_{j=0}^{L-1} (S^{-2^j} + 1 + S^{2^j})`, the linear operator
of Rule 150 at `T = 2^L - 1` (Frobenius over GF(2)). Let `H_L(x)` be the
coefficient of `S^x` in `P_L(S)`.

**Claim.** For `L >= 1`, `P_L` is symmetric (`H_L(-x)=H_L(x)`), and for
`0 < |x| <= 2^L - 1`: `H_L(x)=0` iff `|x| mod 3 = 2^L mod 3`
(`1` for even `L`, `2` for odd `L`). `H_L(0)=1`.

Proof by induction on `L`. Base `L=1`: `P_1 = S^{-1}+1+S`, support `x in
{-1,0,1}`, so `|x|=1 != 2 mod 3`. Recurrence
`P_{L+1} = (S^{-2^L}+1+S^{2^L}) P_L`, with `T_L=2^L-1`, gives for `x>0`:

- `1 <= x <= T_L`: `H_{L+1}(x) = H_L(x) XOR H_L(2^L - x)` (using symmetry and
  support bound);
- `x = 2^L`: `H_{L+1}(2^L) = H_L(0) = 1`;
- `2^L < x <= T_{L+1}`: `H_{L+1}(x) = H_L(x - 2^L)`.

Write `a = 2^L mod 3`, so `2^{L+1} mod 3 = 2a = -a mod 3`. For
`1 <= x <= T_L`, the residues of `x` and `2^L-x` are `x` and `a-x`; checking
the three residue classes gives `H_{L+1}(x)=0` iff `x == -a`, nonzero for
`x == a` and `x == 0`. For `x=2^L`, `x == a != -a`. For `x>2^L`, `y=x-2^L`
vanishes iff `y == a`, i.e. `x == 2a == -a`. Symmetry handles negative `x`. ∎

Verified for `L=1..8` over every exponent by `check_automatic_coefficients`.

## 3. Exact arbitrary-SLP offset-residue DP — proved/implemented

### 3.1 Definition and promotion recurrence

For a node `u` of length `L_u`, let `h_u = ceil_log2(L_u)`. For residue
`r in [0, 2^{h_u})`, the DP memoizes two 4x4 GF(2) matrices
`(L_u(r,0), L_u(r,1))` such that for any absolute offset
`O = q*2^{h_u} + r`:

```
sum_{t=0}^{L_u-1} w_u[t] * LowProd_h((r+t) mod 2^{h_u})
    = L_u(r,0) * HighProd(q) + L_u(r,1) * HighProd(q+1),
```

where `LowProd_h` is the product of level `0..h_u-1` transition matrices for
the low bits of `O+t`, and `HighProd` processes the remaining quotient bits.
The carry `floor((r+t)/2^{h_u})` is 0 or 1 because `r<2^{h_u}` and
`L_u <= 2^{h_u}`.

- Leaf: `h=0`; matrix is `I` for bit 1 in carry bucket 0, zero otherwise.
- `u = cat(v,z)` of length `L_v+L_z`, `h=ceil_log2(L_u)`:
  - left child `v` at `O`: read `(L_v(r_v,0), L_v(r_v,1))` with
    `r_v = r mod 2^{h_v}` and promote through middle bits
    `a_v = r >> h_v`; buckets are indexed by
    `cout = (a_v + c_v) >> (h-h_v)`.
  - right child `z` at `O+L_v`: `X = r+L_v = cshift*2^h + r_z_full`; read
    `(L_z(r_z,0), L_z(r_z,1))` with `r_z = r_z_full mod 2^{h_z}` and
    `a_z = r_z_full >> h_z`; promote and bucket by
    `ctot = cshift + ((a_z+c_z) >> (h-h_z))` (always 0 or 1).

Correctness follows by induction on the node: each child contribution is the
exact sum over its local positions, the middle-level product supplies the bits
between the child's own level and the parent's level, and the carry buckets
split positions by their quotient at the parent level. At the root `O=0` and
`h_root = H = ceil_log2(N)`, only carry bucket 0 is used; the Round-7 high
acceptance mask folds all levels `>=H`. For dyadic rings the even-`|D|` high
time-bit zero rule is applied as an exact shortcut (`shortcut_zero` with 0 DP
states). Non-dyadic ring widths are rejected with `ModelError`.

Validation:

- `check_offset_dp_small`: **58,240** exact comparisons, 0 failures:
  exhaustive binary words `N=1..6` with balanced and left-fold grammars, all
  16 affine rules, `T=0..3`, targets including interior/boundary; ring model
  for dyadic `N=1,2,4`; deterministic non-dyadic words `N=7,9,10,12` with
  balanced, left-fold and periodic grammars; canonical dyadic direct
  comparisons vs `predict_dyadic`.
- `check_offset_dp_huge`: 183 checks, 0 failures: canonical delta rows
  `H=16,32,64,128` and periodic-pattern rows `H=16,32,64,96` at huge `T` vs
  Round-7 dyadic and delta/periodic formulas; unaligned padded periodic family
  `k=2..8` vs canonical-dyadic contraction; ring high-time shortcut; caps and
  model errors.
- Fresh tests re-run small arbitrary grammars and `H=64` huge delta queries.

### 3.2 Cost on aligned canonical dyadic grammars

On a canonical dyadic grammar all occurrences of a node of length `2^h` are at
offsets divisible by `2^h`, so every requested residue is `r=0`; the memo
therefore contains exactly one state per reachable node. In the committed
tables `states_to_grammar_nodes = 1/1` for all canonical rows.

Representative exact huge comparison (`large_canonical_comparison_rows`):

| case | nodes | program bits | explicit bits | offset states | offset muls | dyadic muls | offset mem bits | dyadic mem bits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| delta H=128, rule 150, ring | 257 | 5,244 | `2^128` | 257 | 128 | 510 | 28,720 | 8,224 |
| delta H=128, rule 90, ring | 257 | 5,244 | `2^128` | 257 | 65 | 510 | 28,720 | 8,224 |
| periodic H=96, rule 150, 71-bit T | 99 | 1,662 | `2^96` | 99 | 193 | 194 | 10,913 | 4,672 |
| periodic H=64, rule 90, 71-bit T | 67 | 1,118 | `2^64` | 0 (shortcut) | 0 | 0 | 2,064 | 2,064 |

Offset-DP matrix counts can be lower than Round-7 on sparse delta grammars
because zero child matrices are pruned; on dense periodic grammars they are
within one operation (193/194). The offset-DP declared memory is larger than
Round-7 because each memo state stores two 4x4 matrices (32 bits) plus a
residue key of `h_u` bits; on canonical rows the residue is 0 but is still
charged in `declared_state_bits`. This overhead is explicit, not hidden.

## 4. Positive arbitrary-SLP O(g) results at all-ones T — proved

For `T = 2^L - 1` on the **infinite line**, `predict_all_ones_T` computes the
exact bit from any arbitrary SLP in `O(g)` SLP work for affine rules whose
linear part is one of Rules 60, 90, 102, 150 (8 affine rules including
complements). It stores per-node parities by local position modulo 1, 2 or 3
(`slp_residue_parities`, `O(g)`), then answers at most two clipped interval
queries by the canonical interval cover (`O(g)` visits, typically `O(depth)`).

Support reductions:

- Rule 60: `c_T(x)=1` for `x in [0,T]` → parity over `j in [i-T,i]`.
- Rule 102: `c_T(x)=1` for `x in [-T,0]` → parity over `j in [i,i+T]`.
- Rule 90: `c_T(x)=1` iff `|x|<=T` and `x` odd → parity over
  `j in [i-T,i+T]` with `j mod 2 != i mod 2`.
- Rule 150: theorem in §2.2 → two signed intervals with one excluded residue
  class modulo 3 each.

Validation: `check_all_ones_shortcut` **9,974** checks, 0 failures: exhaustive
binary words `N=1..5` with balanced/left-fold grammars, `L=1..4`; deterministic
`N=6,7,8` with periodic/unbalanced grammars; a separate delta grammar; huge
`L in {16,32,64,100}` vs the padded canonical-dyadic fast path on an arbitrary
left-fold SLP and balanced SLP. The committed table has 240 huge rows, all
agreeing; range visits range from 1 to 19 for `L` up to 128 and `N=7`, with
`node_parity_evaluations <= 2*g`. Tiny-row program bits can exceed the explicit
row (for example 60 program bits vs 7 explicit bits), reported not hidden.

This is a restricted positive result: it covers a `Theta(log T)`-bit family of
times `T = 2^L - 1`, not arbitrary binary `T`. Shift/constant rules 170, 204,
240, 0 are already point queries (`O(g)`) for every `T`.

## 5. Exact counterexamples to candidate polynomial methods

### 5.1 Candidate: recompress arbitrary SLP to canonical dyadic first

**Sparse separator family.** For `L=2^k`, let `v = 1 0^L` and
`W = v^L` of length `N = L(L+1) = 2^k(2^k+1)`. The hash-consed SLP has
`g = 2k+3` reachable nodes (`b.power2(b.cat(bit1, zero^L), k)`).

**Lower bound — proved.** Pad `W` with zeros to `2^{2k+1}`. At height `k`
(block length `L`), the aligned windows of length `L` are:
all-zero (starting at positions overlapping the zero tail/last period gap) and
for `m=0..L-1`, starts `mL` modulo the period `L+1` give `L` distinct single-1
positions in the window. Hence there are `L+1 = 2^k+1` distinct aligned blocks
at height `k` alone. Any canonical dyadic grammar must contain a distinct node
for each such block, so its size is `>= 2^k+1 = 2^{Omega(g)}`. A polynomial
normalization to canonical dyadic is impossible on this family.

Exact computed canonical DAG node counts (hash-consed distinct aligned blocks
at all levels, `k=1..8`):

| k | g | N | padded | dyadic nodes | level-k distinct |
|---:|---:|---:|---:|---:|---:|
| 1 | 5 | 6 | 8 | 8 | 3 |
| 2 | 7 | 20 | 32 | 16 | 5 |
| 3 | 9 | 72 | 128 | 30 | 9 |
| 4 | 11 | 272 | 512 | 56 | 17 |
| 5 | 13 | 1,056 | 2,048 | 106 | 33 |
| 6 | 15 | 4,160 | 8,192 | 204 | 65 |
| 7 | 17 | 16,512 | 32,768 | 398 | 129 |
| 8 | 19 | 65,792 | 131,072 | 784 | 257 |

The recompressed canonical grammar is itself exact: on `k=1..4` its dyadic
fast-path answers match brute/term reference at small `T` (checks).

**Rich separator family.** Replace `L` zeros by the Thue-Morse block `T_k`
(length `L`) and use `v = T_k 1`, same `W = v^L`. Hash-consed grammar size is
`g = 3k+2`; the macro `v` was verified primitive for `k=1..9` (and in checks
`k=1..6`). Exact computed canonical DAG nodes for `k=1..8`:
`9,19,37,75,154,310,630,1264`; level-k distinct blocks `4,6,10,18,34,66,130,258`.

### 5.2 Candidate: offset-residue SLP DP with polynomial state bound

The same families show that the exact offset-residue DP is not polynomial in
`g` in general.

**Lower bound — proved structural.** The macro node `v` has length `L+1` and
its `L` occurrences in the parse tree of `W = v^L` start at offsets
`m(L+1)` for `m=0..L-1`. Since `L+1` is odd and `gcd(L+1, 2L)=1`, these `L`
offsets have `L` distinct residues modulo `2^{k+1}=2L` (the `h_v` for
`v`). Any `(node, residue)` memoization of the exact promotion recurrence must
therefore hold `L=2^k` distinct states for node `v` alone, which is
`2^{Omega(g)}`.

Exact counts for this implementation, `k=1..10`
(`offset_state_growth_rows`):

| family | g | N | states | max per node | full-table upper bound |
|---|---:|---:|---:|---:|---:|
| sparse k=10 | 23 | 1,049,600 | 4,095 | 1,024 | 4,194,304 |
| rich k=10 | 32 | 1,049,600 | 5,117 | 1,024 | 4,195,326 |
| sparse k=8 | 19 | 65,792 | 1,023 | 256 | 262,144 |
| rich k=8 | 26 | 65,792 | 1,277 | 256 | 262,398 |
| sparse k=4 | 11 | 272 | 63 | 16 | 1,024 |
| rich k=4 | 14 | 272 | 77 | 16 | 1,038 |

Observed exact formulas for the implementation across `k=1..10`: sparse
`states = 2^{k+2}-1`, rich `states = 5*2^k-3`, `max per node = 2^k`; full
table upper bound is `>= 4^{k+1}`. Every offset-DP result was checked against
the O(g) all-ones shortcut at `T=2^{2k+1}-1` (64 checks, 0 failures). The
all-ones shortcut uses at most 19 visits for these rows versus thousands of
memo states.

### 5.3 Candidate: apply the canonical dyadic recurrence using node height only

`predict_naive_height_dp` applies `M_u = M_left A_{h-1}^0 + M_right A_{h-1}^1`
with `h=ceil_log2(len(u))` and no offset promotion. Refuted on small arbitrary
SLPs: **224 mismatches / 1,024 comparisons** (balanced and left-fold grammars,
`N=3..6`, Rules 90/150/60/102, `T=0..3`). First witness: `N=3`, word `(1,1,0)`,
balanced, Rule 90, `T=0`, `i=2`: candidate `1`, true `0`. On canonical dyadic
grammars the same recurrence is exact and agrees with Round-7 dyadic (36/36
checked). The failure is alignment, not the 4-state coefficient automaton.

### 5.4 Candidate: embed a non-dyadic ring into a padded dyadic ring

`predict_ring_via_dyadic_padding` pads an `N`-bit ring row with zeros to
`2^H`, builds the canonical dyadic grammar of the padded word and runs the
Round-7 dyadic-ring contraction on width `2^H`. This ignores `mod N` wrap and
is refuted: **172 mismatches / 672 comparisons** (non-dyadic
`N in {3,5,6,7,9,10,12}`, balanced/left-fold, Rules 60/90/102/150, `T=0..3`,
targets `0,1,N-1`). First witness: `N=3`, word `(1,0,0)`, Rule 60, `T=3`,
`i=0`: padded candidate `1`, true ring `0`. Also `N=3`, same word, Rule 90,
`T=1`, `i=2`: candidate `0`, true `1`.

### 5.5 Cyclic-offset / non-power-two ring blocker — exact 2-kernel data

For a periodic ring coefficient sequence, the exact 2-kernel is the closure
under `(Ef)(n)=f(2n)` and `(Of)(n)=f(2n+1)`; the GF(2) span rank is a lower
bound on the dimension of any fixed linear representation. Exact measurements
for Rule 90, `T=1` (`ring_kernel_contrast_rows`):

| group | N | odd part | kernel size | span rank |
|---|---:|---:|---:|---:|
| dyadic `2^k` | 4 | 1 | 3 | 2 |
| dyadic `2^k` | 8 | 1 | 6 | 4 |
| dyadic `2^k` | 16 | 1 | 8 | 6 |
| dyadic `2^k` | 32 | 1 | 10 | 8 |
| dyadic `2^k` | 64 | 1 | 12 | 10 |
| `3*2^k` | 3 | 3 | 3 | 2 |
| `3*2^k` | 6 | 3 | 5 | 3 |
| `3*2^k` | 12 | 3 | 6 | 5 |
| `3*2^k` | 24 | 3 | 8 | 7 |
| `3*2^k` | 48 | 3 | 10 | 9 |
| `3*2^k` | 96 | 3 | 12 | 11 |
| odd | 5 | 5 | 10 | 4 |
| odd | 7 | 7 | 21 | 6 |
| odd | 15 | 15 | 60 | 14 |
| odd | 17 | 17 | 68 | 16 |
| odd | 19 | 19 | 171 | 18 |
| odd | 31 | 31 | 155 | 30 |
| odd | 61 | 61 | 1,830 | 60 |

Extra contrast: Rule 150 `T=3,N=7` kernel 21/rank 7; Rule 150 `T=7,N=15`
kernel 60/rank 13.

Interpretation (exact finite data, asymptotic not claimed as a theorem here):

- Dyadic ring widths `N=2^k` have rank `2k-2` for `k>=1` in this table
  (e.g. 6 at `N=16`, 10 at `N=64`), consistent with the level-local 4-state
  carry automaton plus high-time folding.
- Odd prime-like widths give rank `N-1` in all tested odd cases (18 at `N=19`,
  30 at `N=31`, 60 at `N=61`), i.e. the cyclic offset `mod N` cannot be
  tracked by a constant/`log N`-state local carry automaton; the periodic mask
  has `Omega(N)` linear-representation dimension.
- The odd part `M` of `N=M*2^k` controls the growth: for `M=3` the rank grows
  as `2k+1 = O(log N)` while `k` increases, so widths `3*2^k` (the project's
  scaled test shape) are **not** a state-count blocker; arbitrary widths with
  large odd part `M` (e.g. odd primes, or the `L+1` period separator family)
  are. A boundary/encoding lane should distinguish these regimes.

## 6. Unaligned grammar vs cheap recompression — a second alignment witness

`unaligned_padded_periodic_family(k)` takes the period-4 pattern
`(1,0,0,1)`, a macro block `u` of length `L=2^k`, `v=u.pattern` of length
`L+4`, `M=L/4` copies of `v`, then zero-pads to a dyadic ring width
`N_pad=2^H`. The grammar is unbalanced (`cat` of non-power-of-two lengths) so
the supplied SLP reuses a long macro at unaligned offsets.

Exact table (`unaligned_padded_rows`, 70-bit dense `T=2^70+2^40+12345`,
Rule 150, ring and infinite agree with canonical dyadic baseline):

| k | grammar nodes = canonical nodes | padded N | offset states | max one node |
|---:|---:|---:|---:|---:|
| 2 | 6 | 8 | 6 | 1 |
| 3 | 12 | 32 | 14 | 2 |
| 4 | 17 | 128 | 25 | 4 |
| 5 | 22 | 512 | 44 | 8 |
| 6 | 27 | 2,048 | 79 | 16 |
| 7 | 32 | 8,192 | 146 | 32 |
| 8 | 37 | 32,768 | 277 | 64 |

Here canonical-dyadic recompression is cheap (`canonical_nodes = g = O(k)`),
but the offset-residue DP on the given unbalanced grammar requests
`max_states_one_node = 2^{k-2}` residues (64 at `k=8`, exponential in `g`).
So the two obstructions are genuinely different:

1. **Given-grammar alignment obstruction:** offset DP can be exponential even
   when the word has a small canonical dyadic grammar; a hybrid algorithm must
   recompress/align that grammar first.
2. **Recompression obstruction:** for the separator families, canonical dyadic
   recompression itself is exponential in `g` (§5.1), so the hybrid fails
   there.

## 7. Frobenius-term baseline resource counts

On the sparse separator family at all-ones `T=2^{2k+1}-1`, the exact Round-7
Frobenius-term method has the following committed resource counts
(`term_baseline_rows`, infinite line, target `123 mod N`, Rule 90/150):

| k | rule | grammar nodes | support size | SLP node visits |
|---:|---:|---:|---:|---:|
| 1 | 90 | 5 | 8 | 11 |
| 1 | 150 | 5 | 11 | 14 |
| 2 | 90 | 7 | 32 | 56 |
| 2 | 150 | 7 | 43 | 78 |
| 3 | 90 | 9 | 128 | 276 |
| 3 | 150 | 9 | 171 | 360 |
| 4 | 90 | 11 | 512 | 1,328 |
| 4 | 150 | 11 | 683 | 1,772 |

Support and visits are exponential in `k=Theta(g)`, matching the Round-7
worst-case `Theta(T)` support; all terms results agree with the O(g) all-ones
shortcut. This is a third candidate (term enumeration) that is exact but not
poly(g,log N,log T).

## 8. Blocker determination and strongest objection

**What is blocked and where.** For arbitrary SLP rows and arbitrary binary `T`:

- The 4-state (borrow, carry) coefficient automaton itself is constant-state
  and exact on the infinite line and dyadic rings; it is not the obstruction.
- **Alignment / offset residues** is the blocker for SLP DP: arbitrary
  concatenation shifts position bits; a shared node can be demanded at
  exponentially many residues (`separator` families; unaligned padded family
  even with cheap canonical recompression).
- **Non-dyadic period / recompression** is a second blocker: canonical dyadic
  normalization can require exponentially many distinct aligned blocks.
- **Cyclic wrap at non-power-of-two ring widths** is a third blocker: the
  modulo-`N` periodic mask has 2-kernel rank growing with the odd part `M`
  (exact measurements above); the level-local 4-state representation only
  works for `N=2^H`. Widths `N=3*2^k` have constant odd part and are not
  blocked in this way; arbitrary `N` with large odd part are.

**Positive side.** For arbitrary SLPs, exact `O(g)` algorithms are proved and
validated for:

- all shift/constant rules 170, 204, 240, 0 at any `T`;
- all-ones binary times `T=2^L-1` on the infinite line for affine rules with
  linear parts 60, 90, 102, 150 (including complements);
- `popcount(T)=O(1)` via exact Frobenius terms, and known small-period rows via
  the Round-7 periodic formula (not arbitrary SLP).

**Strongest objection.** The counterexamples refute specific candidate
algorithms (canonical recompression, offset-residue DP, height-only dyadic
recurrence, padded-dyadic embedding, explicit term enumeration on the observed
families). They are not a lower bound against all possible algorithms; a
specialized algorithm exploiting periodicity/Thue-Morse structure or a new
non-alignment representation could still exist. In particular the sparse
separator family has a very simple period `L+1` and sparse support; a
specialized solver for recognized sparse/periodic SLPs could beat the generic
candidates. No hardness reduction is claimed in this lane; that belongs to
A3/A1.

## 9. Exact verification summary

| battery | scope | checks | failures |
|---|---|---:|---:|
| `automatic_coefficients` | 2-state carry DP vs Round-7 scalar; ring dyadic; closed forms; Rule-150 all-ones formula `L=1..8`; infinite 2-kernel sizes | 4,524 | 0 |
| `offset_dp_small` | exhaustive `N=1..6` balanced/left-fold all 16 affine rules `T=0..3`; dyadic ring `N=1,2,4`; non-dyadic `N=7,9,10,12`; canonical dyadic direct | 58,240 | 0 |
| `all_ones_shortcut` | residue-parity interval helper; exhaustive `N=1..5` `L=1..4`; `N=6,7,8` periodic/delta; huge `L=16..100` vs padded canonical dyadic | 9,974 | 0 |
| `offset_dp_huge` | canonical delta `H=16..128`; periodic `H=16..96`; unaligned padded `k=2..8`; ring shortcut; caps/errors | 183 | 0 |
| `counterexamples` | separator canonical-dyadic growth; offset state counts/formulas; padded-ring and naive-DP mismatch batteries; recompressed canonical agreement | 226 | 0 |
| `kernel_representations` | ring polynomial vector vs terms; 2-kernel closure/rank table; pinned dyadic/odd contrasts | 1,745 | 0 |
| **total** | | **74,892** | **0** |

The `counterexamples` battery additionally records 1,696 candidate comparisons
whose mismatches are the intended refutations: padded-dyadic ring 672
comparisons / 172 mismatches; naive height DP 1,024 comparisons / 224
mismatches.

`manifest.json` pins result bytes/SHA-256, source SHA-256s, max separator `k`,
max canonical height 128, offset caps and kernel cap. The test module verifies
manifest hashes, pinned counts, fresh small/huge queries, cap/error behavior,
candidate witnesses, and exact ratio shapes.

## 10. Open risks / next steps

- No impossibility theorem for arbitrary-SLP additive prediction; only exact
  candidate refutations and structural blockers. A1/A3 should turn the
  alignment/cyclic-offset observations into a reduction or a new algorithm.
- The `N=3*2^k` odd-part-3 regime is not state-blocked; the report must not
  conflate it with arbitrary non-dyadic widths. A4 should classify boundary/
  encoding cases separately.
- All-ones shortcut is proved only for the infinite line; ring behavior has
  high-time-bit reductions (`|D|` even zero; Rule 150 reduces to
  `p^{N-1}`) and is not claimed here as an O(g) arbitrary-SLP ring theorem.
- Offset-DP declared memory includes residue keys `h_u` bits per state; this
  is an implementation storage choice, but any future implementation must
  continue charging `O(g log N)` or better and must disclose residue pruning.
- The exact state formulas `2^{k+2}-1` / `5*2^k-3` are verified for `k=1..10`
  for this implementation; the asymptotic lower bound `Omega(2^k)` is proved
  structurally for node `v`, but the exact constant formulas were not proven
  by induction in this lane.
- Everything here is exact finite verification and structural proofs from the
  stated recurrences; no wall-clock or floating-point evidence is used.
