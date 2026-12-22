# Lane A3 — Round 8: lower bounds and reductions for additive/affine SLP CA prediction

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`, `open`.

This lane works only in `experiments/round8_additive_bounds/` and
`tests/test_round8_additive_bounds.py`.  All computations here are exact
integer / GF(2) / Boolean arithmetic.  No floating point, wall-clock timing,
sampling, or random search is used.  Bounded checks support the proofs; they
do not replace the asymptotic reductions.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round8_additive_bounds.run_all
python3 -m pytest -q tests/test_round8_additive_bounds.py
```

Artifacts:

- `core.py` — SLP, additive CA algebra, exact support, rule reductions,
  Model-S interval/residue predictors, query masks, communication class
  computation, subset-sum SLP encoding and CNF->prediction reduction.
- `checks.py` — seven exact batteries, **37,471 checks / 0 failures**.
- `run_all.py` — deterministic `data/results.json` and `manifest.json`
  (SHA-256, byte count, command, caps).
- `claims.tsv` — lane-local claim ledger.
- `notes.md` — this report.

`run_all` takes about 1.1 s and the checks are deterministic (no state outside
the committed files).

---

## 1. Short answer

**Rules 60, 90, 102 (fixed additive rules, arbitrary binary SLP row, binary
`T`, single-cell output) are ⊕P-hard and, under the declared model, ⊕P-complete.**

The reduction is explicit and parsimonious:

> ⊕3SAT → (parsimonious, base-10 digit gadget) ⊕SubsetSum → (subset-sum SLP
> encoding of size `O(m(m+L))`) one Rule-60 query on a dyadic ring / infinite
> zero-padded line / open absorbing block of width `N=2^{m+L}` → Rule 90 /
> Rule 102 by exact target/time identities.

Consequently, **unless P = ⊕P (equivalently `P = #₂P`), there is no
`poly(g, log N, log T)`-time deterministic algorithm** for fixed Rule 60, 90,
or 102 on arbitrary SLPs.  This answers the arbitrary-SLP part of Track A for
the three binomial additive rules in the negative under a standard
complexity hypothesis.  The hardness instances use `T` with `popcount(T)=m`,
trailing ones 0, support size `2^m`, and a genuinely non-dyadic SLP; canonical
dyadic SLPs remain polynomial-time by Round 7.

**Rule 150 remains open.**  It is in ⊕P, it is Model-Q query-hard (`Θ(T)` at
`T=2^k-1`), but its maximum-support instances are Model-S tractable in
`O(g)` via a period-3 residue-range summary, exactly as the binomial rules are
tractable at `T=2^k-1`.  No polynomial algorithm and no hardness reduction is
established here; the 60/90/102 hardness encoding does not transfer because
Rule-150 masks at all-ones horizons are symmetric period-3 filters, not
subcube selectors (bounded scan in Section 9).

Other results in this lane:

- Exact Rule identities: Rule 102 and Rule 60 are target shifts; Rule 90 is
  Rule 60 at doubled time and shifted target; Rule 60 is at most two Rule-90
  queries.  Hence Rules 60, 90, 102 are equivalent under `O(1)` queries and
  `O(1)` extra time bits.  Affine complements inherit the linear-part
  complexity plus a known constant bit.
- Exact support/query lower bounds in Model Q (black-box cell queries):
  deterministic query complexity equals the number of support cells; this is
  reproduced independently and separated from Model S (grammar access).
- Matching time lower bounds at the extremes: explicit-row bit-probe time is
  exactly support size; Model-S all-ones horizons are `O(g)`; the two-model
  separation is explicit.
- Communication: one-way Alice(query)→Bob(SLP) complexity is characterized
  exactly by the number of distinct query masks (equivalently distinct linear
  functionals) realizable on a row of width `N`; one-way Alice(SLP)→Bob(query)
  is `Ω(g)` to `O(g log g)` bits.  Communication is polylog/linear and does
  not establish the ⊕P time barrier.
- Boundary audit: the reductions and hardness hold on dyadic rings, the
  infinite zero-padded line, and open absorbing blocks *when the backward cone
  is interior* (verified small); one-sided rules have open=line for every
  interior target, while two-sided rules (90,150) separate.  The reduction's SLP
  uses unequal splits; in the distinct-offset family it is not canonical dyadic,
  and for the subset-sum word `[1,2,4,8]` the general SLP has 14 nodes while
  there are 16 distinct aligned length-`B` blocks (50 distinct blocks over all
  dyadic levels, a canonical-dyadic node lower bound).

---

## 2. Declared models and hypotheses

### 2.1 Rule and field

- Fixed binary radius-one elementary CA rule `R in {0,...,255}` with
  `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Field GF(2); additive rules `{0,60,90,102,150,170,204,240}`; affine rules
  are the 16 combinations `f = linear part XOR e`.
- Local linear polynomial convention: `p(S) = sum_{d in D} S^d`,
  `y_i = XOR_{d in D} x_{i-d}`, so
  - Rule 60: `D={0,1}` (`y_i = x_i XOR x_{i-1}`),
  - Rule 90: `D={-1,1}` (`y_i = x_{i-1} XOR x_{i+1}`),
  - Rule 102: `D={-1,0}` (`y_i = x_i XOR x_{i+1}`),
  - Rule 150: `D={-1,0,1}`.
- No larger radius, no non-binary alphabet, and no q-ary rules are claimed.

### 2.2 Initial-row representation

Hash-consed binary-concatenation SLP over terminals `0,1`.  `g` is the number
of **distinct reachable** nodes including terminals.  Node lengths are
implicitly the sum of child lengths; in the bit-complexity model a length has
`O(log N)` bits.  `N` may be exponential in `g` (`N <= 2^{g-1}` as in
Round 6/7).  A zero block `0^k` is encoded with `O(log k)` nodes via repeated
squaring and concatenation; this is standard SLP compression, not an extra
resource.

Canonical dyadic SLP = root length a power of two and every `cat` has equal
power-of-two children.  The hardness reduction is for **arbitrary** SLPs and
uses unequal splits; Section 8 shows the word has exponential canonical-dyadic
size in the constructed family when blocks are distinct.

### 2.3 Horizon, output, boundaries

- `T >= 0` is supplied in **binary** (`O(log T)` bits); `i` is an integer
  target supplied in binary.
- Output is the **single cell** bit `x_T[i]`.  Whole-field output has `Ω(N)`
  output bits and is not claimed solvable in `poly(g,logN,logT)`.
- Boundaries:
  - `ring`: periodic width `N` (indices mod `N`);
  - `line`: infinite line, initial row supported on `[0,N)`, zero outside;
  - `open`: finite block `[0,N)`, cells outside fixed to zero at every step.
- The three boundaries are not conflated.  Section 8 gives witnesses and the
  scope of each theorem.

### 2.4 Complexity and reduction hypotheses

- Deterministic exact algorithm time `poly(g, log N, log T)` in the standard
  bit/RAM model with `O(log N)`-bit node-length arithmetic.
- Fixed rule: `R` is chosen from `{60,90,102}` (or `150`) and is not part of
  the input.  The reduction is polynomial-time computable from the source
  CNF/subset-sum bits, including all SLP nodes and query parameters.
- Conditional hypothesis: **P ≠ ⊕P** (equivalently `FP ≠ #₂P` / `⊕P` not in
  P).  `⊕P` is the class of parity-of-witness functions; `⊕3SAT` and parity
  subset sum are standard ⊕P-complete problems (Section 6 cites the standard
  parsimonious reductions and implements the second locally).
- Query models are named explicitly:
  - **Model Q**: black-box individual-cell queries to the initial row;
    arbitrary reasoning is free; cost is number of row-cell queries.
  - **Model S**: grammar-structure access; preprocessing `O(g)` allowed; cost
    is node inspections/time as declared.
  - **Model E**: explicit row with random access bit probes.
- No hardness is inferred from failed searches, unsupported support-size
  arguments, or finite caps.

---

## 3. Rule algebra, supports, and exact reductions

### Theorem 3.1 (Frobenius support formulas) — proved

For `p(S) = sum_{d in D} S^d` over GF(2),

`p(S)^T = product_{k: bit_k(T)=1} p(S^{2^k})`.

For the four non-monomial additive rules:

1. **Rule 60 (`1+S`):** `supp = {s : s submask of T}`,
   `x_T[i] = XOR_{s submask T} w_0[i-s]`, `|supp| = 2^{popcount(T)}`.
2. **Rule 102 (`1+S^{-1}`):** `supp = {-s : s submask of T}`,
   `x_T[i] = XOR_{s submask T} w_0[i+s]`.
3. **Rule 90 (`S^{-1}+S = S^{-1}(1+S)^2`):** `supp = {2s-T : s submask of T}`,
   `x_T[i] = XOR_{s submask T} w_0[i+T-2s]`.
4. **Rule 150 (`S^{-1}(1+S+S^2)`):** `supp(Q^T)` for
   `Q=1+S+S^2`; at `T=2^k` support is `{-2^k,0,2^k}` (3 terms); at
   `T=2^k-1=N-1` the line support size is
   `a_k = (4*2^k - (-1)^k)/3` with a period-3 zero pattern:
   - `k` even: zeros at `e in [0,N-1]` with `e ≡ 2 mod 3`, at `e=N`, and
     at `e in [N+1,2N-2]` with `e ≡ 1 mod 3`;
   - `k` odd: zeros at `e in [0,N-1]` with `e ≡ 2 mod 3` and at
     `e in [N,2N-2]` with `e ≡ 0 mod 3`;
   where the exponent shift is `e-T`.
   General upper bound `|supp| <= 3^{popcount(T)}`.

**Proof.** Characteristic 2 gives `p(S)^{2^k} = p(S^{2^k})`; for two-term
`p`, each set bit of `T` contributes two monomials with distinct binary
exponents.  For Rule 150 at `T=N-1`, `Q^N = 1+S^N+S^{2N}` and comparing
coefficients of `Q*Q^{N-1}` gives a Fibonacci recurrence over GF(2) with
period 3; boundary cases are checked directly (`k` even/odd).  The support
formulas are re-verified against exact Frobenius products for
`T < 64` (rules 60/90/102), Rule 150 `k <= 8`, and direct convolution
`T < 26` in `check_support_structural_battery`. ∎

### Theorem 3.2 (exact rule reductions) — proved on line and ring

For every row `w`, every `T >= 0`, and every target `i` (mod `N` on a ring):

1. `x^{102}_T(i) = x^{60}_T(i+T)`, equivalently
   `x^{60}_T(i) = x^{102}_T(i-T)`.
2. `x^{90}_T(i) = x^{60}_{2T}(i+T)`.
3. Conversely,
   - if `T=2m` even: `x^{60}_T(i) = x^{90}_m(i-m)`;
   - if `T=2m+1` odd:
     `x^{60}_T(i) = x^{90}_m(i-m) XOR x^{90}_m(i-m-1)`.

**Proof.** `P_102 = 1+S^{-1} = S^{-1} P_60`; `P_90 = S^{-1}+S =
S^{-1}(1+S)^2 = S^{-1}P_60^2`; these are Laurent-polynomial identities and
therefore hold modulo `S^N-1` on a ring and on the zero-padded line.  For the
converse, Rule 60 at time `T` equals Rule 60 one step after time `T-1`; using
the even reduction gives the even and odd formulas.  Verified exhaustively on
all words `N <= 5`, `T <= 4`, line/ring targets in
`check_rule_equivalence_battery` (22,491 checks). ∎

**Consequence.** Rules 60, 90, 102 are mutually reducible with at most two
oracle queries and at most one extra bit in `T` (time doubles/halves); hence
they have the same `poly(g,logN,logT)` solvability status and transfer
lower bounds to each other.

### Theorem 3.3 (affine complement reduction) — proved

Write an affine rule as `f = L XOR e` with linear part `L` and constant `e`.
Then for every row and `T >= 0`, on line or ring,

`x_T[i] = u_T[i] XOR c_T`, where `u` evolves under `L` and `c_T` is the known
scalar: `c_T = 0` if `T=0`; for `T>=1`, `c_T = 1` if `|D_L|` is even and
`c_T = T mod 2` if `|D_L|` is odd.

**Proof.** `L` maps the all-ones row to `(|D_L| mod 2)` times itself; solve
the scalar recurrence `c_{t+1} = (|D_L| mod 2) c_t XOR e`.  Verified for all
16 affine rules, all length-`N<=4` words, `T<=3` in
`check_rule_equivalence_battery`. ∎

Thus affine complements of Rules 60, 90, 102 (195, 165, 153) inherit the
hardness of their linear parts; Rule 105 inherits the open status of Rule 150.

### Theorem 3.4 (exact support cells and Model-Q query complexity) — proved

For an affine rule with linear part `L` and support offsets `S_T` of
`p_L(S)^T`, the output at `(i,T)` is

`x_T[i] = (XOR_{j in B} w_0[j]) XOR c_T`,

where `B` is the set of row cells with odd coefficient (offsets reduced mod
`N` on a ring; clipped to `[0,N-1]` on the line).  Therefore:

- **Model Q exact deterministic query complexity** is `|B|` if `B` nonempty,
  else `0`.  Lower bound: any unqueried cell in `B` can be flipped, changing
  the answer while all queried answers stay fixed.  Upper bound: query every
  cell of `B` and XOR.
- **Model E (explicit row) bit-probe complexity** is also exactly `|B|`.
- On a **wide row / line** (`N` large enough that offsets are distinct),
  `|B|` equals the wide-row support size:
  `2^{popcount(T)}` for Rules 60/90/102; `a_k` for Rule 150 at `T=2^k-1`;
  `3` for Rule 150 at `T=2^k`; `1` for monomial rules.

**Proof.** Linear algebra over GF(2) plus the adversary argument; exact
decision-tree depths on small truth tables (`N<=4`, `T<=2`) match `|B|` in
`check_support_structural_battery`.  This reproduces and extends Round-7
Theorem 14 / Corollary 14.1; the local derivation and checks are independent.
∎

---

## 4. Model-S tractability and the query/model separation

### Theorem 4.1 (trailing-ones interval decomposition: Rules 60/102) — proved

Let `rho = trailing_ones(T)` (number of low 1 bits of `T`; `rho=0` for `T=0`
or even `T`).  Write `T = T_hi * 2^rho + (2^rho - 1)`.  Then

`supp((1+S)^T) = disjoint union over h submask of T_hi of [h*2^rho, (h+1)*2^rho - 1]`.

The number of blocks is `I(T) = 2^{popcount(T)-rho}`.  Consequently Rule 60
on the line or ring is an XOR of `I(T)` contiguous interval parities (Rule
102 is the target shift; Rule 90 is `I(T)` stride-2 interval parities, using
mod-2 summaries).

**Proof.** `(1+S)^T = product_{k: bit_k(T)=1}(1+S^{2^k})`; the low `rho`
all-ones bits of `T` produce the full interval `[0,2^rho-1]`, and each higher
set bit concatenates two copies separated by its power of two.  Verified by
set equality for all `T<64` (`check_support_structural_battery`). ∎

**Model-S algorithm and cost.**  Precompute per-node XOR summaries by local
index residue mod `k` (`k=1` for Rules 60/102; `k=2` for Rule 90) in `O(kg)`
exact operations.  Any contiguous interval (or union of at most two segments
on a ring) is queried by canonical cover in `O(depth) <= O(g)` node visits.
Therefore Rules 60/90/102 admit:

- `O(g)` time for every all-ones horizon `T=2^k-1` (`I(T)=1`);
- `O(g * I(T))` time in general on line/ring (`O(g)` per block);
- `O(g * 2^{popcount(T)})` sparse-popcount baseline;
- in particular `poly(g, log N, log T)` whenever `popcount(T)-rho <= O(log(g log T))`.

### Theorem 4.2 (Rule 150 all-ones period-3 filter) — proved

For `T=2^k-1` on the line, Rule 150 output at target `i` is the base interval
parity over source range `[i-T,i+T]` XOR periodic residue-class range parities
over the zero `e`-classes of Theorem 3.1, mapped to `j = i+T-e`.  A mod-3
residue summary and canonical interval cover computes this in `O(g)` node
visits on the line.  On a dyadic ring `N=2^H (H>=2)`, the exact period
`N/2` reduces the effective horizon to `T_eff = (T mod (N/2))`, which for
`T=2^k-1` is `2^{min(k,H-1)}-1`; its support offsets are `<N`, so the same
residue-range computation applies without wrap collisions.  Also at
`T=2^k` Rule 150 is just three cell queries (`-2^k,0,2^k`).

**Proof.** Theorem 3.1 support; residue-class range summing is exact mod 2;
period `P_150^{N/2}=I` on a dyadic ring (Frobenius: `Q^{N/2}=S^{N/2}`
modulo `S^N-1`).  Verified against direct simulation for `k<=4`, line/ring
targets, and against support enumeration at `k=6,8` in
`check_model_s_algorithms_battery` / `check_negative_scope_battery`. ∎

### Corollary 4.3 (Model-Q vs Model-S separation; support size is not hardness) — proved

At `T=2^k-1` on a wide row:

- Model-Q / Model-E query complexity is `Θ(T)`:
  Rules 60/90/102 need `T+1=2^k` queries, Rule 150 needs
  `a_k=(4*2^k-(-1)^k)/3`.
- Model-S interval/residue algorithms answer in `O(g)` node visits+preprocessing
  for the SAME rule, row, and horizon.

Exact small cost fixture (`N=32`, balanced 32-bit row, `k=6`, `T=63`):
Rule 60 support 64 vs 13 summary visits; Rule 150 support 85 vs 27 visits
(`check_negative_scope_battery`).  At `k=5`, Rule 150 visits 51 vs support 43
is a small-`N` overhead crossing; at `k=6,8` visits 27 vs supports 85/341.
This proves that the `Θ(T)` black-box lower bound cannot be used to rule out
Model-S algorithms: the all-ones support is an interval/period-3 mask that a
grammar aggregates.  Hence any hardness reduction must avoid all-ones
horizons and produce a genuinely non-aggregable support (the reduction of
Section 6 does: `T=(2^m-1)2^L` has `rho=0`, so `I(T)=2^m=|supp|`).

### Lemma 4.4 (one-sided open=line; cone interior) — proved

1. For a one-sided additive rule (all `d in D` have the same sign, including
   Rules 60 and 102), on an open absorbing block the value at every interior
   target `0<=i<N` equals the infinite zero-padded line value for all `T`.
   Intuition: forward influence moves only one direction, so a dependency path
   that leaves `[0,N-1]` cannot re-enter.
2. For every additive rule, if the entire backward cone of `(i,T)` lies in
   `[0,N-1]` (`_cone_inside(rule,T,i,N)`), then open, line, and ring values
   agree.

Verified exhaustively for `N<=4`, `T<=3`, all one-sided additive rules and
for all cone-interior instances in `check_boundary_battery` (7,779 checks). ∎

### Theorem 4.5 (open-boundary failure of two-sided identities) — proved by witnesses

On the open absorbing block, the Rule 90/60 and Rule 60/Rule 90 identities can
fail with both queried cells inside the block:

- `N=3`, `w=(1,0,0)`, `T=2`, `i=0`: Rule 90 open = 1, Rule 60 open at
  `(4,2)` = 0.
- `N=3`, `w=(1,0,0)`, `T=4`, `i=2`: Rule 60 open = 0, Rule 90 open at
  `(2,0)` = 1.
- `N=4`, `w=(1,0,0,0)`, `T=5`, `i=3`: Rule 60 open = 0, two-query Rule 90
  expression = 1.

For Rule 102 = Rule 60 target shift, both queried targets must be interior;
it then holds by Lemma 4.4 and the line identity.  All witnesses are verified
in `check_rule_equivalence_battery` / `check_boundary_battery`. ∎

---

## 5. Communication lower bounds

### 5.1 Query-side one-way communication (Alice has `(i,T)`, Bob has SLP)

Protocol: Alice sends a message `m(i,T)` depending only on `(i,T)`; Bob also
knows the SLP `A` and must output `x_T[i]`.

**Exact characterization (proved).**  Define the mask vector
`v(i,T) in GF(2)^N` on row cells given by the linear functional (Theorem
3.4; affine constant known and can be fixed in Bob's output).  Two queries are
equivalent iff `v(i,T)=v(i',T')` on all rows of length `N`.  Then:

- the deterministic one-way Alice→Bob complexity is exactly
  `ceil(log2(#distinct masks))` **provided** SLPs of size `<= g` can realize
  a single 1 at any differing cell (delta-indistinguishability); otherwise it
  is the log of the number of distinct restrictions to the realizable row
  set;
- in particular, with `g >= G_delta(N)` (the max node count of
  `slp_delta(N,pos)`), the exact complexity is `ceil(log2(#distinct masks))`.

**Proof.**  If two queries have different masks, pick a cell in their
symmetric difference and use the delta SLP there; Bob's assumed equal messages
would give the same output on that SLP for both queries, contradiction.
Conversely, group queries with equal masks; the message tells the class and
Bob computes that class's linear functional (unbounded local computation).
∎

Consequences:

- For `T=0` the masks are the `N` identity basis vectors, so the exact
  query-side one-way complexity is `ceil(log2 N)` bits.  Upper bound: Alice
  sends `i`.
- In general `#distinct masks <= 2^N`; on a dyadic ring Rule 60 has effective
  `T` only up to `N-1` (higher bits give the zero operator), so the
  communication is `Θ(log N)` bits, not `logN + logT`.  Extra high bits of
  `T` collapse to the zero class; no additive `logT` lower bound is claimed.
- Small exact fixtures: `N=4` line, Rule 60, `T=0`: 4 masks -> 2 bits;
  mixed `i,T` tables are computed exactly in `check_communication_battery`
  (223 checks), including pairwise delta witnesses for Rules 60/90/102/150.
- Delta grammar sizes: `max_pos slp_delta(N,pos).node_count() <= 4*ceil_log2 N+6`
  for tested `N=4,8,16` (verified by expansion).

### 5.2 SLP-side one-way communication (Alice has SLP, Bob has query)

- Upper bound: Alice sends the SLP, `O(g log g)` bits (node refs of `log g`
  bits).
- Lower bound: `Ω(g)` bits.  For every binary word of length `g-1`, a
  left-fold SLP using at most `g` nodes (`<=2` terminals + `g-2` cats in the
  hash-consed representation) generates it.  With `T=0` and query position 0
  these `2^{g-1}` words require distinct messages.  Hence at least `g-1` bits
  (verified for `g=2..6` in `check_communication_battery`).
- Exact gap between `g-1` and `O(g log g)` remains; both are far below any
  superpolynomial hardness and do not obstruct `poly(g,logN,logT)`.

### 5.3 Communication vs time separation

On the hard instances, the query-side one-way communication is `O(log N)`
bits (a mask class description) while the time problem is ⊕P-hard.  Thus
communication complexity does **not** certify time hardness for this problem;
the ⊕P reduction is needed.

---

## 6. Conditional hardness: ⊕SubsetSum → Rules 60/90/102

### Lemma 6.1 (compressed subset-sum word) — proved

Let positive integers `a_1,...,a_m` and target `t` be given with
`B=2^L > sum_i a_i` and `0 <= t < B` (`L=ceil_log2(1+sum a_i)`, `L>=1`).
Construct an SLP word `w` of length `N=2^{m+L}` whose 1-positions are exactly

`{ q_S * B + w_S : S subset of {1,...,m} }`,

where `q_S = sum_{i in S} 2^{i-1}` and `w_S = sum_{i in S} a_i`.

**Construction.**  Start `w_0 = "1"` (length 1).  For `k=1..m` define
`D_k = 2^{k-1} B + a_k` and
`w_k = w_{k-1} · 0^{D_k - len(w_{k-1})} · w_{k-1}`.
The gap is nonnegative because
`D_k - len(w_{k-1}) = (B - 1 - sum_i a_i) + sum_{i>k} a_i + 2 a_k >= 0`.
Induction gives the 1-position formula.  Pad with trailing zeros to length
`N=2^{m+L}`.  Each zero block uses `O(log D_k) <= O(m+L)` nodes, so

`g = O(m(m+L))` distinct nodes,

which is polynomial in the input bit-length `O(m(L+log m))`.

**Query.**  Set `T=(2^m-1) * 2^L = (2^m-1)B` and target `i = T + t`.
Then Rule 60 at `(i,T)` is

`XOR_{q=0}^{2^m-1} w_0[(2^m-1-q)B + t]`,

because the submasks of `T` are exactly `qB`, `0<=q<2^m`.  This selects
exactly the positions with `j mod B = t`, i.e. the subset-sum positions with
`w_S=t`.  Hence the Rule-60 output equals the parity of the number of subsets
of `{a_i}` summing to `t`.

**Boundaries.**  All source positions lie in
`[t, (2^m-1)B+t] subset [0,N-1]`; the backward cone of `(i,T)` is exactly
this interval, hence is interior.  Therefore the same single-bit query works
on:
- the dyadic ring of width `N=2^{m+L}`;
- the infinite zero-padded line of row length `N`;
- the open absorbing block of width `N` (Lemma 4.4 cone-interior part).

Verified by expanding the word for small weights and comparing 1-positions
and direct ring/line/open simulations for weights `[1,1]`, `[1,2]`
(`check_hardness_reduction_battery`). ∎

### Lemma 6.2 (parsimonious 3SAT → SubsetSum in base 10) — proved/standard

Given a CNF with `n` variables and `m` clauses of size `<=3`:

- Use decimal digits 0..n-1 for variables and n..n+m-1 for clauses.
- For each variable `x_i`: number `X_i` has digit 1 in position i and 1 in
  every clause digit containing literal `x_i`; `¬X_i` similarly for `¬x_i`.
- For each clause `j`: add two slack numbers with digit 1 and digit 2 in
  clause digit n+j.
- Target has digit 1 in each variable position and digit 4 in each clause
  position.

All digit sums are `<10` (variables at most 2, clauses at most `3+1+2=6`), so
no carries occur.  A subset sums to target iff exactly one of `X_i, ¬X_i` is
selected per variable (satisfying assignment) and, in every clause, if `k in
{1,2,3}` true literals are selected then the slack numbers uniquely supply
`4-k in {3,2,1}`; `k=0` is impossible because `1+2=3<4`.  Thus the number of
subsets summing to target equals the number of satisfying assignments
exactly (parity preserving).  Verified exhaustively on 100+ small CNFs and
25 deterministic LCG CNFs in `check_hardness_reduction_battery`. ∎

(The standard ⊕P-completeness of ⊕3SAT is an external complexity fact used as
the source; ⊕SubsetSum is also standard ⊕P-complete.  No primary-source
claim is made here beyond the local parsimonious gadget.)

### Theorem 6.3 (⊕P-hardness of Rules 60, 90, 102) — proved, conditional time lower bound

Let `R in {60,90,102}` be fixed.  Consider arbitrary-SLP, binary-`T`,
single-cell prediction on a dyadic ring, the infinite zero-padded line, or an
open absorbing block (for R=90 the reduction's cone is interior).  Then
prediction for `R` is ⊕P-hard under polynomial-time many-one reductions.  In
fact all three are ⊕P-complete: an upper bound in ⊕P guesses a Frobenius
choice (for each set bit of `T`, a term `d in D`) and verifies the resulting
source cell's bit by SLP descent; the parity of accepting guesses equals the
prediction bit.

**Reduction chain and boundary verification:**

- ⊕3SAT → ⊕SubsetSum (Lemma 6.2).
- ⊕SubsetSum → Rule 60 (Lemma 6.1).
- Rule 60 → Rule 90: since `T` in the construction is even (`L>=1`),
  one Rule-90 query at `(T/2, T/2+t)` equals Rule 60 at `(T,T+t)`
  (Theorem 3.2(3) even case).
- Rule 60 → Rule 102: one Rule-102 query at `(T, t)` equals Rule 60 at
  `(T, T+t)` (Theorem 3.2(1)).
- All source positions and backward cones are interior; verified equality of
  the Rule 60/90/102 bits with SAT parity on named CNFs including a
  4-variable/3-clause instance with `g=178`, `N=2^37`, `m_weights=14`,
  support `2^14=16384` (265 checks in `check_hardness_reduction_battery`).

**Conditional time lower bound.**  If any of Rules 60/90/102 had a
deterministic `poly(g, log N, log T)` algorithm, composing with the
polynomial-time reduction would solve ⊕3SAT in polynomial time, implying
`P = ⊕P`.  Under the standard hypothesis `P ≠ ⊕P`, no such algorithm exists.

**Hardness instance properties:**

- `T` has binary length `m+L = O(m+L)`, `popcount(T)=m`, trailing ones 0,
  support size `2^{popcount(T)}=2^m`; the interval decomposition has
  `2^m` blocks, so all-ones interval shortcuts do not apply.
- SLP size `g=O(m(m+L))`; `N=2^{m+L}` is exponential in `g` when
  `L=Theta(m)` (e.g. CNF base-10 weights have `L=Theta(n+m)`).
- The row is not canonical dyadic in general: for the subset-sum word with
  distinct `w_S`, the `2^m` aligned length-`B` blocks are distinct strings, so
  any canonical dyadic grammar needs at least `2^m` distinct length-`B` nodes
  while the general SLP has `O(m(m+L))` nodes.  Finite witness:
  weights `[1,2,4,8]`, expanded word length 256, general SLP has 14 nodes,
  16 distinct length-`B` blocks (50 distinct blocks over all dyadic levels, a
  canonical-dyadic node lower bound), all 16 blocks distinct
  (`check_boundary_battery`).  This explains why the hardness does not
  contradict Round-7's `O(g+logN+logT)` canonical-dyadic algorithm.

### 6.4 Rule 150: open status (not a hardness claim)

Rule 150 is in ⊕P (same guess-and-verify argument) and is Model-Q hard at
all-ones horizons, but:

- at `T=2^k-1` its support is a symmetric interval minus a period-3 zero class
  (Theorem 3.1), computable in `O(g)` Model-S time (Theorem 4.2);
- at `T=2^k` support is 3 cells;
- a bounded scan (`H=2..5`, all `T<N`) found no nontrivial subcube support on
  dyadic rings (`check_negative_scope_battery`, 60 instances), unlike the
  translated-submask masks of Rule 60 at `i=T` that drive the hardness
  reduction;
- its all-ones support sizes are non-powers of two (`3,5,11,21,...,1365` at
  `k=1..10`), whereas Rules 60/90/102 always have power-of-two support on
  wide rows, so no simple exact single-query identity connects them.

**Status:** whether arbitrary-SLP Rule 150 prediction admits a
`poly(g,logN,logT)` algorithm is **open**.  No hardness reduction is claimed
from the bounded scan, support growth, or failed attempts; that would violate
the no-hardness-from-failed-search rule.  The next step is either an
SLP aggregation algorithm for trinomial supports or a separate reduction
(for example from a problem matched to period-3 / symmetric masks).

---

## 7. Conditional reductions and implication summary

- **Equivalence of 60/90/102:** any one has a `poly(g,logN,logT)` algorithm
  iff all three do; any one is ⊕P-hard iff all three are (by Theorem 3.2 and
  Theorem 6.3).
- **Rule 170/204/240 (and 0/255):** `O(log N)`/`O(g)` point query or constant;
  unconditionally in `poly(g,logN,logT)`.
- **Rule 60/102/150 at `T=0`:** identical to SLP random access; `O(depth)`.
- **Range parity → Rule 60:** at `T=2^k-1`, Rule 60 computes a contiguous
  interval parity; similarly Rule 90 computes stride-2 range parity, Rule 150
  computes period-3-filtered range parity.  These structured compressed-word
  problems are in `P` (O(g) summaries), so reductions *from* them cannot prove
  hardness; the source of hardness must be the non-aggregable submask mask.
- **⊕SubsetSum → Rule 60/90/102:** Theorem 6.3; conversely a prediction
  oracle solves ⊕SubsetSum on the constructed instances, so the reduction is
  a many-one equivalence on this family.
- **Rule 150:** equivalent to the named structured problem
  `SLP-Trinomial-Parity` (support of `Q^T`); no reduction to/from
  `SLP-Submask-Parity` established.

---

## 8. Boundaries and encoding audit

### 8.1 Ring vs line vs open

- The algebra reductions `102=60 shift`, `90=60 doubled time`, and
  `60 from 90` hold on rings (mod `S^N-1`) and on the zero-padded line.
- On an **open absorbing block**, two-sided rules can leave and re-enter the
  block: Rule 90/150 differ from line even at interior cells, and the Rule-90
  reductions fail (witnesses in Theorem 4.5).  One-sided additive rules
  (60,102,170,204,240) have open=line at every interior target (Lemma 4.4).
- If the entire backward cone lies inside `[0,N-1]`, all three boundaries
  agree for every additive rule.  The hardness reduction satisfies this, so
  Theorem 6.3 holds for all three boundaries.
- Ring wrap cancellation matters: Rule 90 is nilpotent at `T>=N/2` on dyadic
  ring `N=2^H`, Rules 60/102 at `T>=N`; Rule 150 has period `N/2` on dyadic
  rings.  Non-dyadic rings do not inherit these thresholds (e.g. Rule 90
  `N=5,T=5` is nonzero; `check_boundary_battery`).  The interval predictor in
  `core.py` aggregates full `N`-cycles by residue-shift parity, so it remains
  exact on small arbitrary rings, while the closed-form dyadic statements are
  restricted explicitly.

### 8.2 Encoding / output canonical dyadic

- Whole-field output has `Ω(N)` bits; all positive results and hardness are
  for the single-cell query.
- `N` is implicit in the SLP; node lengths and target arithmetic use
  `O(log N)` bits.  `T` is binary; no unary expansion is used anywhere in the
  reduction.
- Canonical dyadic SLPs are not equivalent to arbitrary SLPs: the subset-sum
  encoding uses unequal splits.  The distinct-block lower bound on canonical
  dyadic size gives an exponential gap for the hard family (proved in
  Section 6 and witnessed at `[1,2,4,8]`).

---

## 9. Bounded exact verification ledger

`python3 -m experiments.round8_additive_bounds.run_all` -> **37,471 checks, 0
failures**; manifest SHA-256 stored in `manifest.json`.

| battery | checks | what it verifies |
|---|---:|---|
| `rule_equivalence` | 22,491 | exhaustive words `N<=5`, `T<=4` line/ring identities for 60/90/102 and both directions via 90; all 16 affine rules; open-boundary witnesses |
| `support_structural` | 1,240 | support formulas `T<64`; Rule150 direct convolution `T<26`; Rule150 all-ones `k<=8`, power-of-two `k<=7`; monomials; ring nilpotence/period; exact decision-tree depth vs `|B|` |
| `model_s_algorithms` | 5,451 | interval/residue predictors vs direct simulation on LCG/explicit words `N<=8`, line/ring/open-cone; Rule150 all-ones `k<=4`; power-two; huge `T=255` vs support enumeration; cost separations |
| `hardness_reduction` | 265 | CNF->SubsetSum parity on 73 small formulas and 25 LCG 3CNFs; SLP one-hot positions; block distinctness; canonical dyadic gaps; end-to-end SAT parity = Rule60=90=102 on named (up to `N=2^37`, support 16384) and random CNFs; direct ring/line/open small subset-sum checks |
| `communication` | 223 | exact query-mask classes; `T=0` identity classes; delta grammar expansion and pairwise distinguishability; SLP-side left-fold word counts `g<=6` |
| `boundary` | 7,779 | line/ring and open/line witnesses; one-sided open=line exhaustive `N<=4`; cone-interior lemma exhaustive; interior 102=60 shift open; small ring nilpotence/period; non-dyadic witness; dyadic gap |
| `negative_scope` | 22 | Rule150 support sequence; Model-Q vs Model-S cost separation; hard horizon trailing ones 0; bounded Rule150 subcube scan (60 instances) recorded as negative evidence only |

Caps: CNF `nvars<=4`, clauses `<=3` (named 4-var instance and random 2-3
var instances); direct simulation words `<=8`; Rule150 subcube scan
`H<=5, T<N`; support formulas `T<64` except closed-form coefficient/sequence
fixtures.  Bounded checks do not prove arbitrary-size theorems; the proofs are
in Sections 3–6.

---

## 10. Strongest objections, limitations, and open risks

1. **Conditional not unconditional.**  The time lower bound rests on
   `P != ⊕P`.  No unconditional superpolynomial lower bound is proved; an
   unconditional one would be a major complexity separation.  If `P=⊕P`,
   this barrier disappears.
2. **⊕P-hardness is for arbitrary SLPs only.**  Canonical dyadic SLPs remain
   `O(g+logN+logT)` by Round 7.  The hard family is non-dyadic (distinct
   blocks lower bound); reviewers should not read the theorem as a statement
   about all compressed representations.
3. **Fixed radius-one GF(2) rule.**  The reduction relies on the Frobenius
   support of binomial rules and a submask selector; it does not transfer to
   Rule 150, larger radius, other fields, or non-binary alphabets.  Rule 150
   remains genuinely open after this lane.
4. **Query-model and communication bounds are separate resources.**  Model-Q
   and Model-E lower bounds (support size) do not lower-bound Model-S; the
   all-ones interval/residue algorithms explicitly separate them.
   Communication lower bounds are small and have no bearing on the time
   barrier.
5. **SLP encoding assumptions.**  Zero blocks are encoded by `O(log gap)`
   nodes via repeated squaring; if a different SLP convention charges length
   values as explicit unary strings, the reduction size would change.  Under
   the declared binary-concatenation SLP convention (terminal bits, child
   references, implicit lengths) `g=O(m(m+L))` is polynomial in the source
   input bits.
6. **Verification is self-verification.**  The 37,471 checks validate the
   implementation and small instances; independent adversarial replication
   and primary-source novelty audit (lane A5/S1/X1) are still required.
7. **Target-out-of-range and edge cases.**  Lemma 6.1 assumes
   `0<=t<B`.  Targets `t<0` or `t>sum a_i` give parity 0 and can be handled
   by a trivial constant instance; `t>=B` would require a different gadget
   and is not claimed.  `T=0`, `N=1`, and boundary conventions are handled
   explicitly in core.
8. **Rule150 mysterious status.**  The bounded subcube scan and support
   spectrum are negative evidence, not hardness.  A polynomial algorithm for
   Rule 150 could still exist; a reduction from a different ⊕P-hard problem
   matched to period-3/symmetric masks could still exist.

## 11. Recommended next steps

1. **Rule 150 resolution:** search for an SLP aggregation algorithm for
   trinomial supports (e.g. exploiting `Q=1+S+S^2` and period-3 structure) or
   construct a reduction to Rule 150 from a problem matched to its symmetric
   period-3 masks; do not infer hardness from the failed encoding or bounded
   scan.
2. **Independent adversarial replication:** rerun the reduction and check the
   SLP size convention, boundary cone claim, and the exact identities under
   another implementation; verify that the hard word has no short canonical
   dyadic SLP for larger `m,L`.
3. **Primary-source audit of ⊕P-completeness:** confirm the standard
   parsimonious ⊕3SAT→⊕SubsetSum citation wording and `P != ⊕P` convention;
   our local gadget proves the parsimonious step but ⊕3SAT completeness is
   external.
4. **Extend to affine/trivial classifications:** state in the final report
   that 195/165/153 inherit hardness and 170/204/240/0 are easy; Rule 105
   shares Rule 150's open status.
5. **Bridge to lanes A1/A2/A4/A5:** A1/A2 should reconcile any claimed
   polynomial algorithm with Theorem 6.3; A4 should reconcile boundary
   conventions; A5 should try to refute the reduction (the most likely error
   points are SLP node-size counting of huge zero gaps and the open-block
   cone-interior argument).


---

## 12. Integration edge-case correction (A5 follow-up)

The independent A5 replay (`experiments/round8_additive_adv/a3_audit.py`,
commit `ea868e4`) found two trivial-edge defects in the initial landed
`build_subset_sum_slp` / CNF reduction:

* `nvars=0, clauses=[[]]` gave weights `[1,2]`, target `4`, `B=4`, so
  `target >= B`; the mask/query implication and cone-interior claim failed
  (ring bits 1 vs subset parity 0).
* `nvars=0, clauses=[]` produced an empty weight list and raised instead of
  returning the parity-1 empty-formula value.

The implementation now chooses `B = 2^L > max(sum(weights), target)`, and
handles the empty weight list (empty formula) by the constant word with a 1
at position 0 (or all-zero for impossible target).  `hardness_instance_from_cnf`
is total on empty clauses and the empty formula; both witnesses now return
SAT parity = subset parity = Rule 60 = Rule 90 = Rule 102 with all cones
interior.  Standard nonempty-clause instances and all 37,471 pinned checks
are unchanged; manifests were regenerated after the fix.  A5/X1
independently reproduced the repaired reductions.
