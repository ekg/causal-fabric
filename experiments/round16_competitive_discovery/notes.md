# Round-16 Stage-B lane B5 — Competitive discovery: cut decomposition of Euclidean mean-width prices on shared-label tensor products

Owner: `round16-competitive-discovery` (lane B5, independent competitive-discovery
attempt from the graph-tensor / metric-geometry angle).
Owned paths: `experiments/round16_competitive_discovery/`,
`tests/test_round16_competitive_discovery.py`.

Command:
`python3 -m experiments.round16_competitive_discovery.run_all`
Test command:
`python3 -m pytest -q tests/test_round16_competitive_discovery.py`

All arithmetic in `core.py` is exact `fractions.Fraction` or integer GF(2)
elimination; no floating point, randomness or sibling-lane imports.  Finite
computations below support the algebra and never substitute for it.

**Status labels.** `proved` = exact identity with proof here (and exact finite
verification); `independently reproduced` = re-derived from definitions/prior
provenance; `conjectural` = open or conditional; `refuted` = explicit
obstruction/counterexample.  Source statements (Euclidean Theorem 1.1/5.3,
tripod contact `D(1,1,1)=8/3`) remain labelled as cited source/preprint claims;
the tripod algebra is conditional on the contact value.

---

## 0. Executive summary

We asked whether Euclidean mean-width geometry yields a tensor-price invariant
that separates shared-label / graph tensors beyond all-bipartition flattening
ranks, especially at `n >= 5` where local entropies are known not to determine
Euclidean prices (Stage-A A3 rectangle, `n=4`).  The answer is **no**:

> **Theorem (proved).** For every finite placement `x` of `n >= 2` sites in a
> real Hilbert space and every tensor `T` locally equivalent (under invertible
> local maps) to a finite product of shared labels
> `T = tensor_l Delta_{S_l}(q_l)`, the Euclidean price satisfies
> `H_x(T) = sum_{unordered nontrivial cuts {U,U^c}} lambda_x(U) log2 rank_Q(flat_U(T))`
> with `lambda_x(U) >= 0` depending only on the Euclidean configuration.
> Hence the Euclidean price lies in the nonnegative conic hull of the
> all-bipartition flattening log-ranks, and **cannot separate any two such
> tensors with identical all-bipartition flattening ranks**, for any `n`.

This refutes the natural matched-cut separation conjecture (including our own
initial `n=5` kernel-vector attempt) on this class.  The algebraic mechanism is
an exact max-Mobius reflection identity for Gaussian mean width, equivalent to
the L1-embeddability of mean-width diversity (prior diversity theory:
Bryant–Tupper 2014 Prop 7, recorded by source-audit lane A2; our contribution
is the elementary gap proof, explicit tensor-price corollary, no-separation
obstruction and non-cut criterion).  The escape route to genuinely non-cut
prices is the tripod/real-tree geometry: on three sites, cut-cone membership
forces `2 delta(ABC) = delta(AB)+delta(BC)+delta(CA)`; the Euclidean flat obeys
it, while the conditional tripod contact value `D(1,1,1)=8/3` violates it with
defect `2/3`, producing exactly the `g/3` tripod-vs-Euclidean gap on
tripartite stabilizer products.

---

## 1. Definitions and conventions

- Sites `[n] = {0,...,n-1}` placed at points `x_i` of a real Hilbert space `H`
  (`R^d` suffices for finite configurations).  `g` is a standard Gaussian in
  `H`.
- **Normalized mean width** of a nonempty `S subset [n]`:
  `W_x(S) = sqrt(2*pi) * E_g [ max_{i in S} <g,x_i> ]`, `W_x(singleton)=0`.
  In `R^2` this is half the perimeter of `conv{x_i : i in S}`; on a line it is
  the diameter; the following proof is dimension-independent and does not use
  planarity.
- **Cut functions.** For a nontrivial bipartition `U | U^c` (unordered, one
  representative with site 0 in `U`), `c_U(S) = 1` iff `S` meets both `U` and
  `U^c`, else `0`.
- **Shared-label product.** A tensor on party set `[n]` of the form
  `T = tensor_{l=1}^m Delta_{S_l}(q_l)`, where `2 <= |S_l| <= n`,
  `q_l >= 2`, `Delta_S(q) = sum_{j<q} |j,...,j>` on the sites of `S` with
  one-dimensional factors elsewhere.  Weights `w_S = sum_{l:S_l=S} log2 q_l`.
  This class includes hypergraph/graph tensors and the tripartite GHZ/EPR
  normal forms used in the calibration pair.
- **Euclidean price** on this class (source Euclidean Theorem 1.1 diagonal law
  plus additivity under grouped tensor products):
  `H_x(T) = sum_l W_x(S_l) log2 q_l`.  Local invertible maps preserve rank
  flattenings and prices in both directions (mutual restriction), so the
  theorem extends to all tensors locally equivalent to a member of the class.
- **All-bipartition cut profile.** `c_w(U) = sum_{S crossing U} w_S`
  `= log2 rank_Q(flatten_U(T)) = log2 rank_Q(flatten_{U^c}(T))`.  For a support
  code, this equals the binary-matroid connectivity `lambda_M(U)` across the
  party bipartition (A1 notes; `log2` flattening rank of a linear-subspace 0/1
  tensor is `dim proj_U C + dim proj_{U^c} C - dim C`).
- Field distinctions: Euclidean geometry/mean-width values are real
  (our exact checks use rational coordinates/distances and `Fraction`); tensor
  amplitudes in the shared-label class are rational/real and the flattening
  ranks are integer ranks (equivalently dimension exponents over `Q`); CA
  support codes are `GF(2)` linear.  No GF(2) support is conflated with complex
  amplitudes.

---

## 2. The theorem and its proof

### Lemma 1 (pointwise max-Mobius identity, proved)

For any real numbers `a_1,...,a_n` and every nonempty `S subset [n]`,
```
max_{i in S} a_i = sum_{empty != T subset S} (-1)^{|T|-1} min_{i in T} a_i.
```
*Proof.* For nonnegative values write `max_{i in S} a_i = integral_0^infty
1[max_S >= t] dt` and use the inclusion-exclusion identity
`1[max_S >= t] = 1 - prod_{i in S}(1 - 1[a_i >= t]) = sum_{empty != T subset S}
(-1)^{|T|-1} 1[min_T >= t]`; integrating termwise gives the formula.  Adding a
constant `c` to every `a_i` shifts both sides by `c` (the coefficient sum is
`sum_{empty != T subset S}(-1)^{|T|-1} = 1`), so the identity holds for all real
values.  The `m=2` case is `max(b_1,b_2)=b_1+b_2-min(b_1,b_2)`.
`core.pointwise_max_mobius_check` verifies it exactly on the exhaustive
`{-1,0,1,2}^n` grid for `n=2,3,4` and fixed rational samples for `n=5,6`. ∎

### Lemma 2 (reflection identity for Gaussian mean width, proved)

For every nonempty `S subset [n]`,
```
W_x(S) = sum_{empty != T subset S} (-1)^{|T|} W_x(T).
```
*Proof.* Pointwise, `min_{i in T} <g,x_i> = - max_{i in T} <-g,x_i>`.  Since
`-g` has the same law as `g`, taking expectations in Lemma 1 gives
`W_x(S)/sqrt(2*pi) = sum_{empty != T subset S} (-1)^{|T|-1} (-W_x(T)/sqrt(2*pi))`;
multiply by `sqrt(2*pi)`. ∎

Consequences: `W_x(singleton)=0`; for `|S|=2` the identity is tautological;
for `|S|=3` it forces `2 W_x(ABC) = W_x(AB)+W_x(BC)+W_x(CA)` (Euclidean half
perimeter); for even `|S|` it is a constraint on proper subsets.  Equivalently,
odd-cardinality values are determined by even-cardinality values, so the space
of reflection functions on hyperedges has dimension at most the number of
nonempty even subsets, `2^{n-1}-1`.

### Lemma 3 (cut decomposition with explicit nonnegative coefficients, proved)

For a nontrivial cut `{U,U^c}`, set
```
lambda_x(U) := sum_{V: U subset V subset [n]} (-1)^{|V|-|U|+1} W_x(V)
```
(with `W_x(V)` for nonempty `V`, singletons zero).  Then:

1. `lambda_x(U) = lambda_x(U^c) >= 0` for every placement `x`.
2. For every nonempty `S subset [n]`,
   ```
   W_x(S) = sum_{unordered cuts {U,U^c}} lambda_x(U) c_U(S).
   ```
3. Pointwise, for fixed `g` and `a_i = <g,x_i>`,
   ```
   sum_{V superset U} (-1)^{|V|-|U|+1} max_{i in V} a_i
     = max(0, min_{j notin U} a_j - max_{i in U} a_i) >= 0,
   ```
   hence
   ```
   lambda_x(U) = sqrt(2*pi) * E_g [ max(0, min_{j notin U} <g,x_j>
                                          - max_{i in U} <g,x_i>) ].
   ```

*Proof.*
(3) Write `m = max_{i in U} a_i`, `C = U^c` and `V = U union T`, `T subset C`.
The left side is `-sum_{T subset C} (-1)^{|T|} max(m, max_{j in T} a_j)`.
Let `c_1 <= ... <= c_r` be the values on `C`.  The alternating sum of
`max(m, max_{j in T} c_j)` over `T subset C` vanishes if all `c_j <= m`
(binomial cancellation) and otherwise equals `-(c_1 - m)` where `c_1` is the
smallest value above `m` (only the first crossing of the threshold survives).
Hence the left side is `max(0, c_1 - m) >= 0`.  Taking expectations and using
`W_x(V)=sqrt(2*pi) E max_V` gives the integral formula and nonnegativity.

(1) `lambda_x(U)=lambda_x(U^c)` follows from the expectation formula and
`g -> -g`: the gap for `U` at `-g` equals the gap for `U^c` at `g`.

(2) Let the cut functions `c_U` be represented by unordered cuts.  We need the
linear span of cut functions to equal the reflection space of Lemma 2.  Each
`c_U` satisfies the reflection identity directly: using
`c_U(S) = 1 - 1[S subset U] - 1[S subset U^c]` for nonempty `S`,
```
sum_{empty != T subset S} (-1)^{|T|} c_U(T)
  = -1 + 1[S intersects U] + 1[S intersects U^c] = c_U(S).
```
The `2^{n-1}-1` cut functions are linearly independent on hyperedges: for a
linear relation, extend coefficients symmetrically to all `U subset [n]` with
zero coefficients at `empty` and `[n]`; in the basis
`g_A(S)=1[S subset A]` (`|A|>=2`) the relation reads
`Lambda g_{[n]} - 2 sum_A alpha_A g_A = 0`, so every proper `alpha_A` with
`|A|>=2` is zero, `Lambda=0`, and complements of singletons (of size `n-1>=2`
for `n>=3`; the `n=2` case is immediate) give the remaining vanishing.  By
Lemma 2 the reflection space has dimension at most `2^{n-1}-1` (number of
nonempty even subsets), so it equals the cut span.

Now assume the representation `W(S)=sum_{unordered U} lambda_U c_U(S)` with
symmetric `lambda_U=lambda_{U^c}`.  Put `mu_U=lambda_U/2` on both orientations
of each proper cut and `mu_empty=mu_[n]=0`, so
`W(S)=sum_{U subset [n]} mu_U c_U(S)`.  With `Lambda=sum_U mu_U`, using
`c_U(S)=1 - 1[S subset U] - 1[S subset U^c]` and `mu_U=mu_{U^c}` gives
`W(S)=Lambda - 2 sum_{U superset S} mu_U`.  Setting
`Phi(S)=sum_{U superset S} mu_U=(Lambda-W(S))/2`, upper Mobius inversion on the
subset lattice gives, for every nonempty proper `U` (where the constant-term
sum vanishes because `U != [n]`),
`mu_U = -(1/2) sum_{V superset U} (-1)^{|V|-|U|} W(V)
     = (1/2) sum_{V superset U} (-1)^{|V|-|U|+1} W(V)`.
Thus the unordered coefficient is `lambda_U=2 mu_U`, the stated alternating
sum without the `1/2`.  Uniqueness of coefficients follows from cut
independence. ∎

### Lemma 4 (exact dimension/kernel counts, proved + exact rank checks)

On the hyperedge space (subsets of size `>=2`), for `n >= 3`:

- the cut-incidence map has rank `2^{n-1}-1` and kernel dimension
  `2^{n-1}-n`;
- the reflection-equation matrix has nullity `2^{n-1}-1`, so cut span =
  reflection space;
- every cut row lies in the kernel of the reflection equations.

`core.structural_rank_section(n_max=7)` computes exact `Q`-ranks and verifies
all four statements for `n=3,...,7` (all boolean checks true; e.g. `n=5`:
26 hyperedges, 15 cuts, rank 15, kernel 11, reflection nullity 15; `n=7`:
120 hyperedges, 63 cuts, rank 63, kernel 57).  The general rank formulas are
proved by the independence + dimension argument in Lemma 3.

### Theorem (Euclidean price is a nonnegative cut combination on shared-label products, proved)

Let `x` place `n >= 2` sites in a real Hilbert space and let `T` be locally
equivalent under invertible local maps to a product of shared labels with
nonnegative weights `w_S` on subsets `|S|>=2`.  Then
```
H_x(T) = sum_{unordered cuts {U,U^c}} lambda_x(U) c_w(U)
       = sum_{unordered cuts {U,U^c}} lambda_x(U) log2 rank_Q(flatten_U(T)),
```
where every `lambda_x(U) >= 0` depends only on `x`, not on `T`.  In particular:

1. `H_x(T)` lies in the nonnegative conic hull of the all-bipartition
   flattening log-ranks of `T`.
2. If two tensors in this local-equivalence class have identical
   all-bipartition flattening ranks, then `H_x(T_1)=H_x(T_2)` for every
   placement `x`.
3. `lambda_x(U) > 0` only if `conv{x_i : i in U}` and `conv{x_j : j notin U}`
   are strictly separated by a hyperplane; if the two hulls intersect, the
   expected positive gap is zero, so `lambda_x(U)=0`.

*Proof.* Price additivity gives `H_x(T)=sum_l W_x(S_l) log2 q_l = sum_S w_S W_x(S)`.
Apply Lemma 3(2) and exchange the finite sums:
`H_x(T)=sum_cuts lambda_x(U) sum_{S crossing U} w_S = sum_cuts lambda_x(U) c_w(U)`.
The flattening rank across `U` of a product of shared labels is
`prod_{S crossing U} q_S`, so its `log2` is `c_w(U)`.  Invariance under
invertible local maps (mutual restriction) transfers the equality.  Positivity
is Lemma 3(1); (3) is hyperplane separation because the expected gap is
positive iff there is a direction with strict separation with positive
probability. ∎

---

## 3. Consequences: the attempted separation is refuted on the shared-label class

### 3.1 Matched-cut conjecture refuted (`refuted`)

The natural hope after Stage-A A3 (four-party rectangle prices 6,7,10 with
equal local entropies) was that at `n=5` the extra kernel of the cut map would
allow two product-of-shared-label tensors with **identical all-bipartition
flattening ranks** but different Euclidean prices.  The `n=5` cut kernel has
dimension `11`; ten basis vectors are triple-null vectors
(`pairs of a triple +1, triple -2`), and one extra vector is
`k_5 = sum_{pairs} e_pair - 2 sum_{quads} e_quad + 4 e_{[5]}` (zero cut
function).  Exact computation confirmed `k_5` lies in the cut kernel, and
`sum_S k_5(S) W_x(S) = 0` for every tested configuration.  Lemma 2 explains
the universality: the reflection identity forces `k_5` to be annihilated by
mean width (it is the `n=5` odd-size recursion).  In fact all cut-kernel
vectors pair to zero with `W_x` for every `n` by the theorem above.  Hence:

> **No two products of shared labels (or local-invertible equivalents) with
> equal all-bipartition flattening ranks can have different Euclidean prices
> at any placement and any number of parties.**

This is a clean negative/obstruction result for "Euclidean separation beyond
cut/entropy/rank" on the graph/stabilizer/shared-label class.  It does not
assert that no other invariant can separate such tensors (tensor rank already
does); it asserts that **Euclidean geometry does not add a new direction**
beyond the full party-cut flattening profile.

### 3.2 Local entropies are strictly weaker than the full cut profile

The four-party rectangle configuration `A(0,0), B(3,0), C(3,4), D(0,4)` has
exact cut coefficients (canonical cuts containing site `A`):
`lambda = 1,2,0,1,1,1,1` for cuts `A, AB, AC, ABC|D, AD, ABD|C, ACD|B`;
the diagonal cut `AC|BD` has `lambda=0` because the two diagonals intersect.
The three tensors

| tensor | local entropies `c({i})` | full cut profile differs | Euclidean price |
|---|---|---|---|
| `Delta_ABCD(2)` | `(1,1,1,1)` | yes | `7` |
| `EPR_AB tensor EPR_CD` | `(1,1,1,1)` | yes | `6` |
| `EPR_AC tensor EPR_BD` | `(1,1,1,1)` | yes | `10` |

All exact `H_raw = sum w_S W(S)` equal `H_cut = sum lambda_U c_w(U)` (checked
in `tensor_prices`).  Thus the exact dividing line is: local entropies alone
do not determine Euclidean price; the **full all-bipartition flattening
profile** does.

### 3.3 Destination of a genuinely non-cut price: the tripod

On three sites, the cut span is `2^{2}-1 = 3`-dimensional (pairs plus the
forced triple value).  A diagonal price `delta` with symmetric pair prices
`delta(AB)=delta(BC)=delta(CA)=2` is cut-determinate iff
`2 delta(ABC) = 6`, i.e. `delta(ABC)=3`; then `lambda_A=lambda_B=lambda_C=1`.
The Euclidean flat has `W(ABC)=3` and satisfies reflection exactly.  The
conditional tripod contact value `D(1,1,1)=8/3` (source MM preprint
`prop:tripod`/`sec:contact`, conditional on the `omega_F<9/4` contradiction
architecture) gives:

- reflection defect `2 delta(ABC) - sum pairs = 16/3 - 6 = -2/3`;
- reflection residual `delta - sum_{nonempty T subset ABC} (-1)^{|T|} delta(T)
  = 8/3 - 10/3 = -2/3`;
- pair-forced cut prediction `3` vs actual `8/3`, gap `1/3` (half the defect);
- on tripartite stabilizer products with counts `(e_AB,e_BC,e_CA; g)`,
  `H_Euclid = 2 sum e + 3g`, `H_tripod = 2 sum e + (8/3)g`, so
  `H_tripod - H_Euclid = -g/3` exactly (grid `e,g in {0,1,2,3}`, 256/256
  checks).

Thus the entire calibration separation between tripod and Euclidean prices is
controlled by the number `g` of genuine three-body labels and is exactly the
failure of the reflection identity.  It is not a cut functional; but its
numerical value `8/3` is not independently established here (conditional
source claim).

---

## 4. Exact CA spacetime laboratory checks (independent, GF(2))

Using the mandated convention `f_R(l,c,h)=(R>>(4l+2c+h))&1`, ring `N=3t`, and
three contiguous party blocks of `t` cells paired input/output, we built the
one-step matrix over GF(2), raised it to `t`, formed the support code
`C={(x,F^t x)}` of dimension `N`, and computed party-cut log2 flattening ranks
`dim proj_U C + dim proj_{U^c} C - N` exactly.  For lab frames:

| rule | `t=1`, `N=3` | `t=2`, `N=6` | `t=3`, `N=9` |
|---|---|---|---|
| Rule 90 | `(2,2,2)` price 6 | `(4,4,4)` price 12 | `(6,6,6)` price 18 |
| Rule 102 | `(2,2,2)` price 6 | `(4,4,4)` price 12 | `(6,6,6)` price 18 |

The `t=3` Rule 90 lab profile `(6,6,6)` matches prior-round provenance
(`g=6,e=0`); the `t=1` pair is the calibration pair (Rule 90 `GHZ^2` vs Rule
102 EPR triangle) with identical all-party cuts and identical Euclidean price
`6` at symmetric leaf distances `2`.  Their normal-form counts differ
(`g=2` vs `e=(1,1,1)`), so they are separated by the conditional tripod price
(`16/3` vs `6`), exactly by the `g/3` gap.  The theorem applies to every
tripartite shared-label normal form (and any local orbit thereof); for larger
tripartite linear CA tensors the exact cut profiles are reported, and the
Euclidean price predicted by the theorem is `sum_i lambda_i c_i` with
`lambda_A=(d_AB+d_AC-d_BC)/2` etc. (for symmetric leaf distances `2`,
`sum_i c_i`).

Honest scope: these are exact finite checks at `t<=3`; they are not a general
CA runtime or asymptotic statement, and no claim is made about nonlinear CA
tensors outside the shared-label/local-equivalence class.

---

## 5. Positioning, novelty and prior art (source-audited)

- **Prior diversity theory.** Mean-width diversity and its L1-embeddability
  (nonnegative cut combination) are prior: Bryant–Tupper 2014 Example 10 and
  Proposition 7 (source-audit findings F3, F8).  Our Lemma 3's set-function
  content is therefore **prior / independently reproduced**, not a new
  diversity axiom.  The explicit gap formula
  `lambda_x(U)=sqrt(2*pi)E(max(0,min_{U^c}-max_U))` and the elementary
  max-Mobius proof are a self-contained exact derivation/verification, not a
  claim to priority over BT Proposition 7.
- **New in this lane (relative to audited Round-16 sources).**
  1. The tensor-price corollary: on products of shared labels / local orbits
     the Euclidean price is a nonnegative combination of all-bipartition
     flattening log-ranks for **every** number of parties `n`, with the
     geometry-dependent coefficients `lambda_x(U)` independent of `T`.
  2. The sharp no-separation obstruction for tensors with identical
     all-bipartition cuts in this class, and the refutation of the `n=5`
     matched-cut kernel conjecture (the extra kernel vector is universally
     annihilated by `W`).
  3. The triple cut-defect criterion and the exact statement that the
     tripod-vs-Euclidean price gap is `-g/3` on stabilizer products, isolating
     the failure of the reflection identity as the mechanism of the
     calibration separation.
  4. Exact rank/kernel tables `n=3..7` and exact rational CA profiles
     `t<=3` supporting the theorem.
- **Concurrent frontier.** Zhou arXiv:2611.38525v3 (geometric median vs
  fractional matching; equality iff real tree) and Bryant–Tupper 2612.34058
  reformulate related spectral-diversity geometry; our theorem is compatible
  with and sharpens the tensor-side interpretation: Euclidean (Hilbert)
  prices are cut-functional, while real-tree/tripod geometries are exactly
  where non-cut prices can arise.  We do not claim a new general geometric
  invariant beyond the cut profile on the shared-label class.

---

## 6. Limitations, gaps and prioritized next questions

**Limitations / non-claims.**
- The theorem is for finite Gaussian mean width and products of shared labels
  (and local-invertible or direct-sum? no: local-invertible only; direct sums
  of tensors are not linear in weights and are outside the argument).
- It does not compute `F_S(T)` for a general tensor; outside the shared-label
  class the Euclidean price involves an unspecified spectral point
  `F_S(T)` (source Theorem 1.1(2), reconstruction gap G1).
- The tripod contact value `8/3` is conditional on the preprint's
  `omega_F<9/4` contradiction architecture; no unconditional non-cut spectral
  point is established here.
- No claim about nonlinear CA, operational advantages, matrix multiplication
  algorithms, or physical/quantum/relativity/agency interpretations.
- Exact finite rank/CA checks support but do not prove universal statements;
  the universal statements rest on the proofs in §2.

**Prioritized open questions / next decisive steps.**
1. **General tensors outside the shared-label class.** Compute the Euclidean
   price `W(S) log2 F_S(T)` on an explicit non-shared-label tensor (e.g., the
   three-party W-state, tensor rank 3, local ranks 2) and test whether it can
   violate the conic cut combination.  First decisive step: construct/restrict
   a computable spectral point or prove bounds `H(W) in [..., W(S)log2 3]`
   using `W <= Delta_3` and restrictions; check whether the reflection identity
   can be extended to arbitrary tensors via the unspecified `F_S`.
2. **Characterize spectral diagonal prices satisfying the reflection identity.**
   Is the Euclidean mean-width law the unique symmetric Hilbertian spectral
   price with `W(pair)=distance` and reflection?  Are there non-Euclidean
   centrally-symmetric-distribution mean widths that are valid spectral spaces?
   Tripod/real-tree metrics violate reflection at triples; classify which CAT(0)
   / spectral diversities can be non-cut.
3. **Unconditional tripod contact / non-cut spectral point.** Determine
   whether `D(1,1,1)=8/3` can be proved without the `omega_F<9/4`
   contradiction, or construct another explicit non-cut spectral geometry
   (e.g., a non-Euclidean normed-space mean width satisfying spectral axioms)
   and determine the smallest witness separating beyond all party cuts.
4. **Nonlinear CA / general tensor-network locality.** For nonlinear CA
   spacetime boundary tensors or non-stabilizer graph tensors, determine
   whether Euclidean prices (if computable) lie outside the conic hull of
   party-cut flattening ranks; if all natural classes are cut-determined, prove
   a general no-go for Euclidean mean-width invariants.
5. **Reconstruct the spectral point from cut data.** Given the theorem, the
   Euclidean price is determined by the full all-party cut profile; the
   remaining inverse question is whether the *coefficients* `lambda_x(U)`
   reconstruct the site geometry up to isometry from price data alone
   (a Hilbert/chordal distance reconstruction problem), and how it behaves
   under port bundling/frame changes.

---

## 7. Exact evidence map (`data/results.json`)

- `pointwise_identities`: exhaustive `{-1,0,1,2}^n` for `n=2,3,4` plus fixed
  rational vectors for `n=5,6`; all max-Mobius and gap identities pass
  (`total_vectors_checked=343`).
- `structural_ranks`: exact `Q` ranks/nullities for `n=3..7`; cut rank
  `2^{n-1}-1`, kernel `2^{n-1}-n`, reflection nullity `2^{n-1}-1`, cut rows
  satisfy reflection; all pass.
- `configurations`: exact `Fraction` reflection identity, cut decomposition,
  complement symmetry and `lambda>=0` for collinear `n=5,6`, right triangle
  3-4-5, equilateral side 2, 3x4 rectangle, and rational unit-circle
  configurations `n=5,6`; all pass.
- `kernel_n5`: explicit `n=5` extra kernel vector, zero cut function, and
  `sum k_5 W=0` on both exact `n=5` configurations.
- `tensor_prices`: exact `H_raw = H_cut` for calibration tensors on two
  triangles, rectangle tensors with equal local entropies and distinct prices
  `7,6,10`, and matched-cut kernel tests on four configurations; all pass.
- `tripod_noncut`: exact reflection defect `-2/3`, cut gap `1/3`, and
  `H_tripod-H_Euclid=-g/3` on the 256-point `(e,g)` grid.
- `ca_lab`: exact GF(2) party-cut profiles for Rules 90/102 at `t=1,2,3`.
- `provenance_sha256`: SHA-256 of the read-only repository context files used
  as provenance.

## 8. Reproduction

From repository root:
```bash
python3 -m experiments.round16_competitive_discovery.run_all
python3 -m pytest -q tests/test_round16_competitive_discovery.py
python3 tools/verify_manifests.py
```
Observed expected: `run_all` deterministic; tests green; manifest hashes match
committed files; `git status` clean after commit.
