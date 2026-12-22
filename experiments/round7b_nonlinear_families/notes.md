# Lane 6 — Nonlinear CA candidate families for compressed prediction (Round 7B)

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  All computations in this lane are exact integer,
Boolean and finite-monoid computations with explicit caps.  No floating point,
random sampling, wall-clock timing or asymptotic fit is used.  Claims are in
`claims.tsv`.

## 0. Files and reproduction

From the repository root:

```bash
python3 -m experiments.round7b_nonlinear_families.run_all
python3 -m pytest -q tests/test_round7b_nonlinear_families.py
```

`run_all` writes `experiments/round7b_nonlinear_families/data/results.json`
(42,722 bytes) and `data/manifest.json` with result and source SHA-256 hashes.
The committed pytest file passes 10 tests in about 6.5 s.

- `slp.py` — hash-consed binary-concatenation SLP, point query, reverse,
  complement, bounded expansion, declared program-bit accounting.
- `monoids.py` — exact associative monoids: `BitSummary` (range AND/OR/XOR,
  parity-class counts, prefix-score maximum), `AnchorSummary` (adjacent-equal
  edges), 3x3 max-plus chain matrices, `finite_range_summary`,
  `periodic_summary`, `monoid_power`.
- `rules.py` — ECA convention, exact local classification of all 256 rules
  (affine, monotone, antitone, one-sided, permutive, self-dual,
  number-conserving, bounded nilpotence), exact transforms (input/output
  complement, reflection, complement-dual), primary-method accounting.
- `queries.py` — `RulePredictionEngine` and exact query algorithms.
- `block_ca.py` — aligned block CA constructions, nonlinear block bijection
  rules, additive-equivalent block CA, pair-bijection/Margolus finite checks.
- `checks.py` — bounded exact verification batteries.
- `run_all.py` — deterministic driver.

## 1. Model, indices and encoding

### 1.1 Rule and boundary

- Rule convention is identical to `context.md`:
  \[
  f_r(l,c,h)=(r\gg(4l+2c+h))\mathbin{\&}1,\qquad r\in\{0,\dots,255\}.
  \]
  Thus Rule 90 is \(l\oplus h\), Rule 102 is \(c\oplus h\), Rule 170 is \(h\).
- The initial row \(w_0\in\{0,1\}^N\) is interpreted on a **periodic ring**
  of width \(N\); all positions in formulas are taken modulo \(N\).  The
  target is the bit \(w_T[i]\), with \(i\in\mathbb Z/N\mathbb Z\), \(T\ge0\).
- All query algorithms are for a **fixed rule** \(R\).  Rule classification
  scans all 256 rules as a finite constant-size object; no algorithm whose
  running time varies with the rule description is claimed.  Claim labels
  always distinguish fixed rule from rule-as-input.
- Open (finite non-periodic) boundaries are not the primary model; statements
  are for the periodic ring.  Local formulas derived on \(\mathbb Z\) are
  evaluated by substituting \(x_{i+d \bmod N}\); this is exact because the
  formulas are polynomial identities in the finite initial window.

### 1.2 SLP size and query cost accounting

- An SLP has \(g\) stored nodes including terminals (`bit`) and binary
  concatenations (`cat`); hash-consing shares identical subterms.  The root
  expands to length \(N\).  A point query descends root-to-leaf and costs the
  number of inspected nodes (at most depth \(\le g\); counted exactly).
- Declared serialization (reporting only): terminal 3 bits; `cat`
  \(2+2\max(1,\lceil\log_2 g\rceil)\) bits; root reference
  \(\max(1,\lceil\log_2 g\rceil)\) bits; length header \(\lceil\log_2(N+1)\rceil\)
  bits.  This is the Round-6 lane-6 convention.
- Time \(T\) is an arbitrary exact integer.  Complexity statements are
  parameterized by the binary lengths of \(N,T\) and by \(g\); operations on
  integers of \(O(\log N+\log T)\) bits are counted separately from node
  inspections.  SLP size \(g\) is never conflated with expanded \(N\).
- **No asymptotic claim is inferred from finite runs.**  The finite checks
  support the stated formulas at declaring caps; symbolic claims are proved
  in the sections below.

## 2. One-sided rules (complete classification of the 28 rules)

Define left-independent rules by \(f_r(l,c,h)=g(c,h)\); right-independent
rules by \(f_r(l,c,h)=g(l,c)\).  The union has \(16+16-4=28\) rules.  Of
these, 12 are affine and 16 are non-affine.  By spatial reflection
\(R\mapsto R^{\mathrm{ref}}\), \(f_{R^{\mathrm{ref}}}(l,c,h)=f_R(h,c,l)\),
a right-independent rule on row \(w\) at \(i\) equals the reflected
left-independent rule on the reversed row at \((N-1-i)\bmod N\).  Reversing an
SLP builds at most \(O(g)\) new nodes (`SLP.reverse`).  Hence it suffices to
list the 16 left-independent functions \(g(c,h)\).

Let \(x_j=w_0[(i+j)\bmod N]\).  For \(T=0\) every rule returns \(x_0\); the
table below states \(T\ge1\).  Bit `tt` indexes \(g(c,h)\) with
\(((c\ll1)|h)\).

| tt | \(g(c,h)\) | ECA rule | exact value at \((i,T)\), \(T\ge1\) | method |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | local |
| 1 | NOR(c,h) | 17 | odd \(T=2m+1\): \(\mathrm{NOR}(x_m,x_{m+1})\); even \(T=2m\ge2\): \(x_m\lor(x_{m-1}\land x_{m+1})\) | 3 point queries |
| 2 | \(\neg c\land h\) | 34 | \(\neg x_{T-1}\land x_T\) | 2 point queries |
| 3 | \(\neg c\) | 51 | \(x_0\oplus(T\bmod2)\) | affine |
| 4 | \(c\land\neg h\) | 68 | \(x_0\land\neg x_1\) | 2 point queries |
| 5 | \(\neg h\) | 85 | \(x_T\oplus(T\bmod2)\) | affine |
| 6 | \(c\oplus h\) | 102 | \(\bigoplus_{j\subseteq T} x_j\) | affine/support |
| 7 | NAND(c,h) | 119 | odd \(T=2m+1\): \(\neg(x_m\land x_{m+1})\); even \(T=2m\ge2\): \(x_m\land(x_{m-1}\lor x_{m+1})\) | 3 point queries |
| 8 | \(c\land h\) | 136 | \(\bigwedge_{j=0}^{T}x_j\) | range monoid |
| 9 | XNOR(c,h) | 153 | \(1\oplus\bigoplus_{j\subseteq T}x_j\) | affine/support |
| 10 | \(h\) | 170 | \(x_T\) | 1 point query |
| 11 | \(h\lor\neg c\) | 187 | \(\neg x_{T-1}\lor x_T\) | 2 point queries |
| 12 | \(c\) | 204 | \(x_0\) | 1 point query |
| 13 | \(c\lor\neg h\) | 221 | \(x_0\lor\neg x_1\) | 2 point queries |
| 14 | \(c\lor h\) | 238 | \(\bigvee_{j=0}^{T}x_j\) | range monoid |
| 15 | 1 | 255 | 1 | local |

The eight non-affine left-independent rules are tt \(\in
\{1,2,4,7,8,11,13,14\}\), and reflection gives the eight non-affine
right-independent rules.  The formulas are direct inductions on \(T\) from
the local recurrence.  For example, for tt=2,
\[
x_i(T+1)=\neg x_i(T)\land x_{i+1}(T)
=\neg(\neg x_{i+T-1}\land x_{i+T})\land(\neg x_{i+T}\land x_{i+T+1})
=\neg x_{i+T}\land x_{i+T+1}.
\]
For tt=4 the map is idempotent after one step because \(x_i\land\neg x_{i+1}\)
forces the next cell's value to 0 at time 1; the NOR/NAND rows follow from
the same two-step case analysis, and the AND/OR rows from induction on the
expanding dependency interval.

**Consequence.** Every non-affine one-sided rule is an exact \(O(1)\)-point
query (hence \(O(g)\) SLP node visits) except the AND/OR rows (tt=8,14), which
need one exact range AND/OR monoid query in \(O(g)\) combines plus periodic
powering.  The affine one-sided rules 51,85,102,153 use the affine engine of
§5.  Thus all 28 one-sided rules have exact queries, with the caveat that the
general affine rule 102 support enumeration is not poly(\(\log T\)) (see §5).

## 3. Monotone rules (all 20) and antitone rules

### 3.1 Complete monotone classification

The 20 monotone increasing ECA rules are

`0,128,136,160,168,170,192,200,204,224,232,234,236,238,240,248,250,252,254,255`.

They split into disjoint exact query families:

| rules | rule form | exact time-\(T\) formula | query cost |
|---|---|---|---|
| 0, 255 | constant | 0 / 1 | O(1) |
| 170, 204, 240 | shift/projection | \(x_{i+T}, x_i, x_{i-T}\) | 1 point query |
| 128, 254 | AND3 / OR3 | \(\bigwedge / \bigvee_{j=-T}^{T} x_{i+j}\) | BitSummary range |
| 136, 238 | \(c\land h\) / \(c\lor h\) | \(\bigwedge / \bigvee_{j=0}^{T} x_{i+j}\) | BitSummary range |
| 192, 252 | \(l\land c\) / \(l\lor c\) | \(\bigwedge / \bigvee_{j=-T}^{0} x_{i+j}\) | BitSummary range |
| 160, 250 | \(l\land h\) / \(l\lor h\) | \(\bigwedge / \bigvee_{j=-T,-T+2,\dots,T} x_{i+j}\) | parity-0 BitSummary |
| 200, 236 | \(c\land(l\lor h)\) / \(c\lor(l\land h)\) | \(T\ge1\): one local step at \(i\) | 3 point queries |
| 232 | majority\((l,c,h)\) | nearest adjacent-equal anchor value or alternating flip | anchor search |
| 168, 224, 234, 248 | chain rules | max-plus chain DP (below) | 3x3 matrix monoid |

The AND/OR rows follow from dependency support interval induction:
\(f=l\land c\land h\) gives all offsets \([-T,T]\); \(f=c\land h\) gives
\([0,T]\); \(f=l\land c\) gives \([-T,0]\); \(f=l\land h\) gives offsets of one
parity.  Rules 200 and 236 remove isolated bits and are idempotent after one
step: remaining runs have length at least 2 and are fixed.

### 3.2 Majority rule 232: nearest-anchor exact algorithm

**Lemma (majority anchors).** Call a cell \(j\) an anchor cell if it is part
of an adjacent equal pair: \(w_0[j]=w_0[j\pm1]\).  Under Rule 232:

1. An equal pair \(x_j=x_{j+1}=v\) is stable forever: cell \(j\) has two
   neighbours with value \(v\) counting itself, and likewise \(j+1\).
2. Let \(d\) be the cyclic distance from the target cell \(i\) to the nearest
   anchor cell.  If \(T\ge d\), then \(w_T[i]\) equals that anchor's value.
   If no anchor cell is within cyclic distance \(T\), then the whole radius-\(T\)
   cone is alternating and \(w_T[i]=w_0[i]\oplus(T\bmod2)\).
3. Two nearest anchors at the same minimal distance (when they occur) have
   the same value; along the alternating segment the value difference parity
   equals the distance parity, so an equal-distance tie forces equal values.

The lemma is proved by induction on \(T\): anchor cells stay fixed; every
non-anchor cell in an alternating segment flips unless it is adjacent to an
anchor front moving inward at one cell per step.  An exploratory exact run
outside the committed battery also matched on all rings \(N\le9\), all
states, \(T\le9\); the committed small-ring/huge-periodic batteries cover
the declared instances in Table 10.

**Exact query.** `AnchorSummary` stores length, first/last bit, first/last
equal-adjacent edge and its value, and supports exact concatenation.  For a
radius \(d\), the predicate "there is an anchor cell within cyclic distance
\(d\) of \(i\)" equals "the window
\([i-d-1,\,i+d+1]\) contains an adjacent-equal edge" (edges touching the ball
are exactly edges with one endpoint in the ball).  Binary search
\(d\in[0,\min(T,\lfloor N/2\rfloor)]\) on this monotone predicate finds the
minimal distance; at \(d>0\), check the two positions \(i-d,i+d\) (constant
point queries) for anchor membership/value.  The query uses
\(O(\log\min(T,N))\) periodic anchor summaries, each \(O(g)\) combines, so
\(O(g\log N)\) combines/node inspections (poly in \(g,\log N,\log T\)) plus
\(O(1)\) point queries.  It handles arbitrary binary \(T\), including
\(T\gg N\).

**Counterexample consequence.** Majority is not nilpotent and not
eventually local/fixed: on an even ring with alternating initial row it
swaps to its complement every step (even ring \(N=2\), state `01`; likewise
even \(N\)).  Yet it has the exact compressed query above.  Thus
nilpotence/local stabilization is not necessary for fast compressed
prediction.

### 3.3 Monotone chain rules 168,224,234,248: max-plus monoid

For Rule 168 (\(f=h\land(l\lor c)\)), with \(x_j=w_0[(i+j)\bmod N]\):

\[
w_T^{168}[i]=1
\iff
\exists\, p_0<p_1<\dots<p_T=i+T
\quad\text{with } p_{j+1}-p_j\in\{1,2\}
\text{ and } x_{p_j}=1\ \forall j .
\]

That is, a chain of \(T+1\) ones ending at the rightmost cone cell with
steps 1 or 2.  Proof is by induction on \(T\) using
\(x_0(T+1)=x_1(T)\land(x_{-1}(T)\lor x_0(T))\) and the recurrence for
maximal chain length.  Under spatial reflection, Rule 224 is
\(R^{224}(x)_i=R^{168}(\mathrm{rev}\,x)_{N-1-i}\).  Under input+output
complement conjugation \(C(f)(l,c,h)=1-f(1-l,1-c,1-h)\), Rule 234 is the
complement of Rule 168 (and 248 is the reflection of 234).  Since
\(C R C\) iterates as \(C R^T C\), Rule 234's output is the complement of
the ones-chain condition applied to complemented initial bits; 248 is
obtained by reflection.

**Algorithm.** Scan the logical window \([i-T,i+T]\) (length \(2T+1\), on
the periodic extension) with the max-plus recurrence
\[
dp[j]=\begin{cases}1+\max(dp[j-1],dp[j-2],0),&x_j=\text{selected},\\-\infty,&x_j\ne\text{selected}.\end{cases}
\]
The answer is \(dp\) at the final window position \(\ge T+1\) (for 168; negated
for 234).  Each bit has a fixed 3x3 max-plus transition matrix; a block is
summarized by the product of its matrices (`chain_summary_precomputed`), and
`periodic_summary` composes O(g) range pieces plus O(log T) matrix powers for
the periodic ring window.  Entries are at most \(O(T)\), i.e.
\(O(\log T)\)-bit integers.  Query cost is \(O(g+\log T)\) constant-size 3x3
max-plus multiplications after \(O(g)\) summary precomputation.  This covers
all four rules with binary \(T\).

### 3.4 Antitone rules: exact reductions and local-periodic subset

The 20 antitone (monotone decreasing) ECA rules are
`0,1,3,5,7,15,17,19,21,23,31,51,55,63,85,87,95,119,127,255`.
They should not be confused with a single-step complement reduction: for an
antitone \(R\), both `input_complement_rule(r)` \(M(l,c,h)=f_r(1-l,1-c,1-h)\)
and `output_complement_rule(r)=255-r` are monotone local rules (exact check
for all 20), but \(R^T\) is not simply \(M^T\) on the complemented row unless
\(M\) is self-dual.  This lane uses three exact mechanisms:

1. **Self-dual monotone reduction.**  The self-dual monotone rules are
   `170,204,232,240` (`is_self_dual`).  For self-dual \(M\), its output
   complement \(R=255-M=C M\) satisfies \(C M=M C\), hence
   \(R^T=C^{T\bmod2}M^T\).  For Rule 23 (complement of majority 232), query
   majority on the original row when \(T\) is even and on the complemented
   row when \(T\) is odd.  Rules 15,51,85 are affine/self-dual shifts or
   negation already handled by the affine engine.
2. **Exact eventual local period 2.**  For rules \(1,5,19,51,55,95,127\)
   (`ANTITONE_PERIODIC_LOCAL`), the identities
   \(F^{q+p}=F^q\) and \(F^{q+p+1}=F^{q+1}\) (with \(p=2\)) were verified on
   **all** window assignments of radius \(q+p+1\) (512-2048 assignments per
   rule; exact finite certificate).  Since the CA is radius 1, this proves
   \(F^{T}=F^{q+((T-q)\bmod2)}\) for all \(T\ge q\) by induction.  Query
   reduces to simulating at most \(q+p-1\le3\) local steps in a shrinking
   cone, using \(O(1)\) point queries (\(O(g)\) visits).
3. **One-sided / affine / constants** cover rules
   `0,3,15,17,51,63,85,119,255` as above.  The remaining four
   **antitone rules 7,21,31,87 are left uncovered** by our primary method
   table; they are the output complements of the chain rules 248,234,224,168
   respectively, but their even powers are not monotone radius-1 ECA rules
   (exact finite check) and we do not claim a fast query for them.  They use
   the generic cone baseline for small T only.

Thus 16 of the 20 antitone rules have exact polynomial compressed queries in
our dispatch; the four chain-complements are stated as an open case.

## 4. Number-conserving traffic family: Rule 184 / 226

Exact integer local flux test: \(f_r(l,c,h)=c+J(l,c)-J(c,h)\) for some
integer \(J\) on the four pairs.  Enumerating all 256 rules yields exactly

`170, 184, 204, 226, 240`

(the shifts/identity plus the two traffic directions).  The local flux
identity telescopes on every finite ring, and a bounded ring scan
\(N=3,\dots,7\) agrees.

### 4.1 Particle formula for Rule 184

Rule 184 is \(f(l,c,h)=(c\land h)\lor(l\land\neg c)\): particles (`1`s) move
right by one site if the next site is empty.  Index particles on the
periodic lift by \(p_j(t)\in\mathbb Z\) increasing with \(j\).  Conservation
and the traffic rule give
\[
p_j(t+1)=\min(p_j(t)+1,\ p_{j+1}(t)-1).
\]
Unrolling \(T\) steps gives
\[
p_j(T)=\min_{0\le k\le T}\bigl(p_{j+k}(0)+T-2k\bigr).
\]
Let \(P_i(t)\) be the regularized cumulative particle count, with
\(P_i-P_{i-1}=w_t[i]\) (periodic lift).  The particle inequality
\(p_j(T)\le i\) holds iff \(\exists k\in[0,T]: p_{j+k}(0)\le i-T+2k\), i.e.
iff \(j\le P_{i-T+2k}(0)-k\).  Taking the maximum over \(k\):
\[
P_i(T)=\max_{0\le k\le T}\bigl(P_{i-T+2k}(0)-k\bigr),
\qquad
w_T[i]=P_i(T)-P_{i-1}(T).
\]
An exploratory exact run outside the committed battery checked this identity
on rings \(N=2,\dots,8\), all states, \(T=0,\dots,7\) (28,672 formula
checks); the committed family, large-time and huge periodic SLP batteries
cover the declared instances in Table 10, including huge binary \(T\)
\((2^{40},2^{60}-1,2^{80})\) for periodic compressed SLP rows.

### 4.2 Prefix-score monoid query

Rewrite the maximum with positions \(p=i-T+2k\):
\[
P_i(T)=\frac{i-T}{2}+\frac12\max_{\substack{p\in[i-T,i+T]\\p\equiv i-T\ (2)}}(2P(p)-p).
\]
`BitSummary` stores for each local parity the maximum of \(2c(q)-q\),
where \(c(q)\) is the inclusive prefix count within a block; concatenation
adds the shift \(2\cdot\mathrm{ones}(A)-|A|\) to the right block's score and
flips parity by \(|A|\bmod2\).  A query decomposes the logical window
length \(2T+1\) (periodic extension) into O(g) finite range pieces plus
O(log T) powers of the full-period summary, then adds the regularized prefix
count at the start.  Therefore Rule 184 has exact query cost
\(O(g+\log T)\) monoid combines plus \(O(g)\) prefix range inspection,
poly in \(g,\log N,\log T\).  Rule 226 is the spatial reflection of 184
(verified algebraically and on all rings \(N\le7\)), so it uses the reversed
SLP at \(N-1-i\).

Rule 184 is nonlinear and **not monotone** (increasing \(c\) can destroy the
\(l\land\neg c\) term), so it is an exact nonlinear fast family outside the
monotone list.

## 5. Affine rules and additive-equivalent nonlinearities

### 5.1 The 16 affine rules

`AFFINE_RULES` = `0,15,51,60,85,90,102,105,150,153,165,170,195,204,240,255`.
Write \(f=a_0\oplus a_l l\oplus a_c c\oplus a_h h\), linear taps
\(D=\{-1\ (a_l),\,0\ (a_c),\,+1\ (a_h)\}\).  Over GF(2), Frobenius gives
\[
p(S)^{2^k}=p(S^{2^k}),\qquad
p(S)^T=\prod_{b:T_b=1}p(S^{2^b}).
\]
All 8 rules with 0 or 1 linear tap are exact O(1) point queries, including
negations 51,85 via constant correction.  For the 8 multi-tap rules the
linear query is an XOR of initial cells at the support offsets of \(p(S)^T\);
if \(a_0=1\) and \(T\ge1\), the constant contribution is
\(1\) when \(|D|\) is even, and \(T\bmod2\) when \(|D|\) is odd (since
\(A\mathbf1=(|D|\bmod2)\mathbf1\)).

Exact support facts:

- Rules 60, 90, 102 have exactly \(2^{\mathrm{popcount}(T)}\) distinct support
  offsets for \(T\ge1\) (and one offset at \(T=0\)); this is proved by the
  distinct submask/signed-power sums.  Rule 90 offsets are
  \(-T,-T+2,\dots,T\); Rule 60 offsets \(0,\dots,T\); Rule 102 offsets
  \(-T,\dots,0\).
- Rule 150 (\(D=\{-1,0,1\}\)) has cancellations: exact table for
  \(T=0..15\) gives e.g. \(T=3\): 9 raw combinations, 5 distinct offsets;
  \(T=7\): 27 raw, 11 distinct; \(T=15\): 81 raw, 21 distinct.
  No closed formula for its support is claimed; only the exact capped
  enumeration.
- Exact shortcuts: \(T=2^k\) costs \(|D|\le3\) point queries for every affine
  rule.  For \(T=2^k-1\), rules 60, 90, 102 collapse to range/parity XOR
  queries over length \(T+1\) or \(2T+1\) and use `BitSummary` in
  \(O(g+\log T)\) combines.  Rule 150 does **not** collapse to a simple
  parity range (its \(T=15\) support is 21 > 16), so it still enumerates.

### 5.2 Declared boundary — no poly(\(\log T\)) claim for general affine SLP

For arbitrary binary \(T\) with many 1-bits, the implemented exact affine
query enumerates the support and issues one SLP point query per offset.  Its
cost is \(O((|D|^{\mathrm{popcount}(T)})\cdot g)\) node visits (before
cancellations), which is polynomial in \(T\) but **exponential in
\(\log T\)** when \(\mathrm{popcount}(T)=\Theta(\log T)\).  A hard cap
`max_terms=20000` (and a test cap 1000) stops enumeration and raises
`AffineEnumerationCapExceeded`; no unbounded loop or silent approximation
exists.  For example \(T=2^{14}-1\) caps at raw terms 2187 under cap 1000.
A small-ring circulant power would cost \(O(N\log T)\) and depends on \(N\);
we do not claim a poly(\(g,\log N,\log T\)) algorithm for general affine
rules from an arbitrary SLP.  This is an explicit open gap/boundary, not an
impossibility theorem.

## 6. Nilpotent and finite-memory rules

Bounded exact local-window search (all \(2^{2k+1}\) initial windows, cap
\(k\le4\)) finds nilpotence orders

| rule | order | exact query |
|---|---|---|
| 0 | 1 | \(T\ge1\Rightarrow0\) |
| 8 | 2 | \(T\ge2\Rightarrow0\); \(T=1\) local step |
| 64 | 2 | \(T\ge2\Rightarrow0\); \(T=1\) local step |

No other rule has nilpotence order \(\le4\) in this bounded search; no claim
is made about larger orders or a full analytic classification.  These three
rules are exact O(1) point-query rules for all binary \(T\).

## 7. Block CA family (aligned blocks, nonlinear block encodings)

A \(b\)-bit block CA has alphabet \(Q=\{0,1\}^b\), \(M\) blocks on a ring,
and local block rule \(G(L,C,R)\).  Target bit \(i\) is block \(\lfloor i/b\rfloor\),
intra-block offset \(i\bmod b\).

- **Pair blocks are necessarily affine.**  Every permutation of
  \(\{0,1\}^2\) is affine over GF(2)^2: the affine group
  \(\mathrm{AGL}(2,2)\) has \(4\cdot|\mathrm{GL}(2,2)|=4\cdot6=24\)
  elements, equal to all \(4!=24\) permutations.  Exhaustive check: 24/24
  affine.  Therefore no nonlinear 2-bit block encoding exists; a nonlinear
  block encoding requires \(b\ge3\).
- **Centre-bijection block CA, \(b=3\):** choose the nonlinear permutation
  \(\phi=(0,1,2,4,3,5,6,7)\) (swap 3 and 4; not affine).  The rule
  \(G(L,C,R)=\phi(C)\) is nonlinear (ANF degree 2 in all three output bits,
  computed over all \(2^9\) local inputs) and is conjugate to the identity
  block CA.  Exact query: fetch the initial block with 3 point queries,
  compute \(\phi^T\) by permutation exponentiation/cycles (8-element table),
  return the target bit.  Cost \(O(b)\) point queries + \(O(\log T)\)
  constant-size permutation compositions.
- **Additive-equivalent nonlinear block CA, \(b=3\):** define
  \(G(L,C,R)=\phi^{-1}(\phi(L)\oplus\phi(R))\); its bit-level local rule is
  nonlinear (ANF degree 2) but in \(y=\phi(x)\) block coordinates it is the
  additive rule \(y'_k=y_{k-1}\oplus y_{k+1}\).  Time-\(T\) support is the
  block offsets \(-T+2a\) for all submasks \(a\) of \(T\), so exact query
  transforms each fetched block by \(\phi\), XORs over those block offsets,
  and applies \(\phi^{-1}\).  It has exactly the same support-size
  limitation as the affine engine: \(2^{\mathrm{popcount}(T)}\) block
  queries (capped at 4096), **not** poly(\(\log T\)) general.  Enumerating
  8-element block values is constant-factor overhead; the additive boundary
  persists under nonlinear block conjugacy.
- **Margolus pair-block finite negative check:** for all 24 pair bijections
  \(\phi\), compose even-pair then odd-pair application on a ring of width 8
  and test whether the composed map is a radius-1 ECA rule on all 256
  states.  Exactly 4/24 maps are ECA, yielding only rules 204 (2 maps) and
  51 (2 maps); the remaining 20 are not radius-1 ECA on the tested ring.
  This is a finite exact certificate, not a general theorem about all
  Margolus rules.

Block CA validation: exhaustive \(N=6\) (all 64 rows, \(T\le6\)) and \(N=9\)
(all 512 rows, \(T\le3\)) for both families; large periodic compressed SLP
with \(N=9\cdot2^{18}=2{,}359{,}296\), blocks \((2,5,7)\), \(T\) up to
\(2^{60}-1\) for centre bijection and \(T=2^{40}\) for additive-equivalent
(96 checks, 0 failures).

## 8. Permutivity and the chaos boundary (counterexample to a structural guess)

There are 16 left-permutive, 16 right-permutive, 16 middle-permutive ECA
rules.  Rule 30 is left-permutive:
\[
f_{30}(l,c,h)=l\oplus(c\lor h),
\]
since toggling \(l\) toggles the output, and it is non-affine.  It is **not**
in any exact fast dispatcher in this lane (`method_for_rule(30) =
"uncovered_generic_cone"`).  Exact finite dependency checks for \(T=1,\dots,4\)
show \(w_T[0]\) depends on the full radius-\(T\) window
\(\{-T,\dots,T\}\) (minimal true certificates use both extremes at
\(T\le4\)); this is a finite check, not an impossibility proof.  The generic
memoized causal cone query performs \(O(T\min(N,2T+1))\) rule evaluations and
at most \(\min(N,2T+1)\) base SLP point queries; for \(N=4,T=3,i=0\) it
performs 8 rule evals, 4 base queries, 12 SLP visits, 12 memo states.
Permutivity alone is therefore not sufficient to place a rule in our exact
poly(\(g,\log N,\log T\)) list.  Unconditional hardness/reduction claims are
left to the dedicated hardness lane; this lane does not infer impossibility
from failed search.

## 9. Exact counterexamples and boundary summary

1. **Majority (232)** has genuine period-2 alternating configurations
   (even rings) so it is not nilpotent or finite-memory, yet has exact
   \(O(g\log N)\) anchor query.  Refutes "fast compressed prediction requires
   nilpotence/local stabilization" as a necessary condition (within the
   tested families).
2. **Chain rules 168/234** require a chain of \(T+1\) ones/zeros (unbounded
   minimal certificate length) and have unbounded dependency radius, yet
   exact max-plus monoid queries exist.  Refutes "unbounded dependency
   radius implies no efficient query".
3. **Rule 184/226** are nonlinear, non-monotone and number-conserving with
   exact prefix-max queries; they are outside both affine and monotone
   classes.
4. **Rule 150** at \(T=15\) has 21 distinct support offsets from 81 raw
   combinations; raw support is exponential in \(\mathrm{popcount}(T)\) and
   cap is hit at \(T=16383\) under caps 1000/20000.  This is an exact
   boundary for the implemented generic affine enumeration; no general
   poly-log additive SLP algorithm is claimed.
5. **One-sided nonlinear vs affine one-sided:** all 16 non-affine one-sided
   rules have O(1)-local formulas, while the one-sided affine rule 102 has
   \(2^{\mathrm{popcount}(T)}\) support and no local formula.  Structural
   terms like "one-sided" or "nonlinear" do not align monotonically with
   query difficulty.
6. **Rule 30 is left-permutive** and chaotic-looking; permutivity is not a
   sufficient structural certificate.  Only generic cone cost is available
   here; no hardness theorem is proved in this lane.
7. **Pair block bijections are all affine** (24/24), so no nonlinear 2-bit
   block encoding exists; nonlinear block CA needs \(b\ge3\).  Among 24
   Margolus pair maps only 4 are radius-1 ECA (rules 51/204).
8. **Antitone leftovers 7,21,31,87** are output complements of the four
   chain rules; no local eventual period 2 is found in the bounded checks and
   their small powers are not ECA; they are explicitly left uncovered.
9. **Bounded nilpotence only:** only rules 0,8,64 have nilpotence order
   \(\le4\); ring scan \(N=3..7\) agrees, but no claim is made for larger
   orders.

## 10. Finite validation summary

All checks are exact and bounded; 0 failures across **279,512** checks:

| battery | checks | scope / cap |
|---|---:|---|
| SLP/monoid exactness | 9,864 | 10 words; ranges, periodic, chain DP |
| rule classification | 1,026 | all 256 rules; transforms; nilpotence \(\le4\) |
| eventual-period/nilpotence witnesses | 6,644 | all radius-\((q+p+1)\) windows; Rule 23 rings |
| family battery | 89,784 | 58 family rules; rings \(N=1..5\), \(T\le5\), all states/cells |
| larger-width selected | 105,984 | 46 representative rules; \(N=6\) all states, \(T\le5\) |
| large time small rings | 2,232 | 44 rules; \(N=3..6\); \(T=10^{18}+12345,2^{40}-1,2^{61}+7\); 144 capped affine skips |
| large compressed periodic SLP | 2,340 | 44 rules; 3 patterns repeated \(2^{30}\); \(N\) up to \(7.5\times10^9\); \(T\) up to \(2^{80}+9\); 36 capped affine skips |
| affine support/shortcuts | 15,937 | \(T=0..15\) support table; 15,872 shortcut instances |
| block CA / Margolus | 42,340 | pair affine; Margolus; \(b=3\) exhaustive; huge periodic SLP |
| uncovered/permutivity baseline | 3,361 | Rule 30 dependencies \(T\le4\); 3,360 generic cone checks |

The large compressed rows use \(g=34,36,38\) SLP nodes and depth \(33,34,34\)
to represent \(N=3{,}221{,}225{,}472;\ 5{,}368{,}709{,}120;\ 7{,}516{,}192{,}768\)
bits, and are compared against exact small-period ring cycle ground truth.
Capped affine skips are explicit exceptional cases where enumeration would
exceed the declared term cap; they are not counted as passes.

## 11. Coverage and open risks

- Primary exact algorithm methods cover **54/256** rules:
  affine 15 (Rule 0 routed to nilpotent first), nilpotent 3, monotone range 8,
  monotone local-one-step 2, monotone majority 1, monotone chain 4,
  antitone-majority reduction 1, antitone periodic-local 6, one-sided
  local/reflected 12, traffic prefix-max 2.  The other **202** rules have only
  the generic cone baseline in this lane.
- **Open:** (a) general additive/affine query from arbitrary SLP in
  poly(\(g,\log N,\log T\)) — submask support can be exponential in
  \(\log T\), and our cap is an algorithmic boundary, not a lower bound;
  (b) unconditional hardness / matching lower bounds for Rule 30/110 and the
  other 202 uncovered rules (dedicated lane; no claim here); (c) the four
  antitone chain-complements 7,21,31,87; (d) exact analytic nilpotence
  classification beyond the \(k\le4\) bounded search; (e) wider nonlinear
  block CA (beyond centre-bijection/conjugate-additive) and Margolus rules
  beyond pair blocks; (f) whether the majority anchor query and chain
  max-plus query are optimal in any query model.
- **Strongest objection:** all fast algorithms are proved only for the
  declared periodic-ring/point-query/compressed-word model and the listed
  rules; the 54/256 coverage is a finite classification, not a universal
  complexity classification.  The majority and chain formulas were verified
  exhaustively only at small widths/horizons (and huge periodic instances),
  not formally in a proof assistant; their symbolic inductions are sketched
  in this note.  No asymptotic exponent is inferred from any finite fit.
