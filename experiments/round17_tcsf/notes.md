# Round-17 Wave-9 lane `round17_tcsf` — tri-colored sum-free / Kleinberg frontier

Owner: `round17-tcsf` · round 17 · claim prefix `R17TCSF-` ·
directory `experiments/round17_tcsf/` · test file
`tests/test_round17_tcsf.py`.

Commands:

```bash
python3 -m experiments.round17_tcsf.run_all
python3 -m pytest -q tests/test_round17_tcsf.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`
internally for exact ranks and rescaling, and GF(2) bitwise-xor label
arithmetic. There is **no floating point, no randomness, no wall clock and
no sibling-lane import** in `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`. Bounded exact searches have declared
node caps (`10^6`) and certify finite statements only; no bounded
computation is promoted to an unbounded or asymptotic claim.

**Startup web-search verification.** `web_search` / `fetch_content` were
executed before any lane file was edited. Search response ids:
`my0ohkuvxsnlfb`, `my0ohj9jpt6zss`. Fetch response ids:
`my0oi1edme6k8u` (arXiv abs 1605.08416), `my0oi3xgofxygn` (ar5iv
1605.08416), `my0oj07stno4pa` (ar5iv 1709.07851), `my0oikaum07h62` (ar5iv
1607.00047). Two answer-mode fetch attempts on
`https://arxiv.org/abs/1607.00047` returned empty responses; content was
obtained from the ar5iv readable fetch and from the arXiv e-print source.
Exact versions, URLs, theorem numbers and SHA-256 hashes are in §8 and in
`results.json.sources` / `results.json.startup_web_search`.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem with exact version /
theorem number and exact finite certificate), **conjectural/open**,
**refuted** (used once for a stronger global-Pauli reading). No priority
over Kleinberg, Kleinberg–Sawin–Speyer, Strassen, Christandl–Vrana–Zuiddam,
Elkin, Fu–Kleinberg, Blasiak et al. or Pebody is claimed.

---

## 0. Short verdict

The reported tri-colored sum-free / Kleinberg claim is **verified with a
precise scope** for both tensors

```
T_trivial = sum_{a,b in F_2^2} |a,b,a+b,a+b>,
T_pauli   = sum_{a,b in F_2^2} (-1)^{a_1 b_2}|a,b,a+b,a+b>
```

and their tensor powers:

1. **Support/indexing.** Under the label convention `(x_1,x_2) -> 2*x_1+x_2`
   and base-4 concatenation of copies, `supp(T^{x n})` is exactly
   `{(A,B,A^B,A^B) : A,B in F_2^{2n}}`, of cardinality `16^n = 4^{2n}`;
   each coordinate value appears `4^n` times; the fourth coordinate
   duplicates the third; `T_pauli^{x n}` has coefficients
   `(-1)^{sum_j a^(j)_1 b^(j)_2} in {+-1}` on this support with no
   cancellations. Verified by exact dictionary equality for `n=1,2,3`
   and by tensor-product induction for all `n`.
2. **Tri-colored sum-free = free diagonal.** For
   `Phi_m = supp(T(G_m)) = {(a,b,a^b,a^b) : a,b in F_2^m}`, free diagonals
   of `Phi_m` are exactly tri-colored sum-free triples (Kleinberg 2016,
   Definition 1). Therefore `Q(Phi_m) = tau(m)`, the maximum size of a
   tri-colored sum-free set in `F_2^m`, and `Q(Phi^{x n}) = tau(2n)`.
3. **Asymptotic monomial subrank is exact.** Kleinberg's matching upper and
   lower exponential bounds give
   `lim_m tau(m)^{1/m} = 2^{H_2(1/3)} = 3/2^{2/3}`. Hence
   `Q~(Phi) = lim_n tau(2n)^{1/n} = 2^{2 H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3}`
   **exactly** for the asymptotic monomial subrank (M-restriction) of
   **both** `T_trivial` and `T_pauli` in the displayed basis — not merely a
   lower bound for that monomial invariant.
4. **Coherent interval.** `Q~(Phi) <= Q~(T)` and the exact party-0
   flattening rank `4^n` give

   ```
   9/2^{4/3} <= Q~(T_trivial), Q~(T_pauli) <= 4,
   ```

   strictly improving the committed `sqrt(6) <= Q~(T) <= 4` since
   `9/2^{4/3} > sqrt(6)` (exact: `x^6 = 531441/256 > 216`), while keeping
   the upper endpoint `4`.
5. **Pauli signs rescale only on selected diagonals.** On any free diagonal
   of `Phi^{x n}`, coefficients are nonzero `+-1` with pairwise distinct
   fourth coordinates, so local monomial matrices with last-leg weights
   `c_j^{-1}` give `<r>_4` exactly. They cannot be removed globally:
   committed Wave-4 evidence gives partial-transpose ranks `4` vs `16`, so
   `T_trivial` and `T_pauli` are not LU/GL-equivalent.
6. **Honest negatives.** Exact coherent `Q~(T_trivial)` and `Q~(T_pauli)`
   inside `[9/2^{4/3},4]` remain **open**; `9/2^{4/3}` is exact only for the
   displayed-basis asymptotic monomial subrank, and the upper bound `4` is
   not proved tight. No claim `Q~(T)=9/2^{4/3}` or `Q~(T)=4` is made.
   Finite `n=1,2` boxes/maxima reproduce `2`, `6` and lie below the
   asymptotic value; the committed OA maximum `9` concerns a different
   tensor.

---

## 1. Definitions, fields, hypotheses, caps

- **Labels.** `F_2^2` element `(x_1,x_2)` is encoded as `2*x_1+x_2`
  (`x_1` high bit, `x_2` low bit); addition is bitwise xor. The `n`-th
  tensor power has local dimension `4^n = 2^{2n}`; a party label is the
  base-4 concatenation `k^(1)*4^{n-1} + ... + k^(n)` of the `n` copies.
  This identifies `(F_2^2)^n` with `F_2^{2n}` and bitwise xor with addition.
- **Tensors.** `T_trivial`, `T_pauli` as displayed above; `T_pauli` phase
  `(-1)^{a_1 b_2}` with `a_1 = (a>>1)&1` and `b_2 = b&1`.
- **Restriction / subrank.** `S <= T` iff `S = (A_1 x A_2 x A_3 x A_4) T`
  for linear maps `A_i`; `<r>_4 = sum_{j=1}^r e_j otimes e_j otimes e_j
  otimes e_j`; `Q(T) = max{r : <r>_4 <= T}`;
  `Q~(T) = lim_{n->inf} Q(T^{x n})^{1/n}` (CVZ17 Section 1.1).
- **Monomial subrank.** Local matrices with at most one nonzero entry in
  each row and each column ("M-restriction", CVZ17 Section 4.1 prose citing
  Strassen 1987 Section 6; CVZ_GRAPH introduction and definition of
  monomial subrank). For a support set `Phi` in the displayed basis,
  `Q(Phi)` is the largest free-diagonal size and `Q~(Phi) = lim_n
  Q(Phi^{x n})^{1/n}`; CVZ17 Section 4.1 states `Q(Phi) <= Q(T)` and
  `Q~(Phi) <= Q~(T)` for any `T` with support `Phi` (unnumbered prose).
- **Tri-colored sum-free set (Kleinberg 2016, Definition 1).** A collection
  `{(a_i,b_i,c_i)}_{i=1}^m subset H^3` with `a_i+b_j+c_k=0` iff `i=j=k`.
  In characteristic two, `c_i = a_i+b_i` and the condition is
  `a_i^b_j = c_k` iff `i=j=k`; it forces all `a_i`, all `b_i`, all `c_i`
  to be pairwise distinct.
- **Fields and limits.** Exact certificates over `Q`/`GF(2)` via integers
  and `Fraction`; the only real-algebraic inputs are the cited Kleinberg/KSS
  exponential bounds and the standard Stirling/binomial limit
  `C(m, floor(m/3))^{1/m} -> 2^{H_2(1/3)}`.
- **Caps** (`results.json.parameters.caps`): support certificates for
  `n in {1,2,3}`; brute-force box/TCS equivalence for `m in {1,2}`;
  six bounded exact TCS searches `(m,r)` with node cap `10^6` (no cap hit;
  `m=4,r=6` and `m=4,r=7` each 247537 nodes); 8 explicit box certificates;
  flattening ranks for `n in {1,2}`. All bounded computations certify finite
  facts only.

---

## 2. Exact support, indexing and Pauli phase

**Claim R17TCSF-02 (proved).** For all `n >= 1`,

```
supp(T_trivial^{x n}) = supp(T_pauli^{x n})
  = Phi_n := {(A,B,A^B,A^B) : A,B in F_2^{2n}},
|Phi_n| = 16^n = 4^{2n},
```

each party coordinate attains every value in `F_2^{2n}` exactly `4^n` times,
and `A,B` determine the term; `T_pauli^{x n}` has coefficient
`chi_n(A,B) = (-1)^{sum_{j=1}^n a^(j)_1 b^(j)_2}` on the term `(A,B)`.

*Proof.* For `n=1` this is the definition. For `n+1`, the product label
concatenates one more base-4 digit; the support condition on each digit is
`c_j = a_j + b_j`, which is equivalent to `C = A^B` bitwise; the coefficient
is the product of the copy coefficients, giving `chi_n`. The map
`(A,B) -> (A,B,A^B,A^B)` is injective (`A` and `B` are the first two
coordinates), so all `(4^n)^2 = 16^n` terms are distinct and no
cancellation occurs. Each value of a coordinate appears once for each choice
of the other free coordinate (`4^n` choices). QED.

**Exact finite certification.** `core.support_certificate(n)` builds the
tensor powers by base-4 tensor products and compares entrywise with the
predicted set and phase formula for `n=1,2,3` (sizes 16, 256, 4096). It also
checks zero/nonzero coefficients, `{+-1}` values, coordinate 3 = coordinate
4, marginal counts and xor-closure (n=1,2). Both tensors give all-true
results. `T_trivial` has all coefficients `+1`; `T_pauli` has both signs for
`n=1,2`.

---

## 3. Tri-colored sum-free sets and free diagonals: `<r>_4 <= T^{x n}`

Let `Phi_m = {(a,b,a^b,a^b) : a,b in F_2^m}` be the support of the group
tensor `T(G_m) = sum_{a,b in F_2^m} |a,b,a^b,a^b>` of local dimension
`2^m`. A **free diagonal** (CVZ17 Section 4.1) is a diagonal
`D subset (F_2^m)^4` with `D = Phi_m cap (D_1 x D_2 x D_3 x D_4)`, where
`D_i` are the coordinate projections. Since every element of `Phi_m` has
`alpha_3 = alpha_4`, any `D subset Phi_m` has `D_3 = D_4 =: C`; writing
`A=D_1`, `B=D_2`, a free diagonal of size `r` is exactly a box `A x B x C x C`
whose inside terms `{(a,b,a^b,a^b) : a in A, b in B, a^b in C}` form a
matching of size `r` (each coordinate projection of size `r`).

**Claim R17TCSF-03 (proved).** Free diagonals of `Phi_m` of size `r` are in
bijection with tri-colored sum-free sets `{(a_i,b_i,c_i)}_{i=1}^r` in
`F_2^m`. Hence `Q(Phi_m) = tau(m) := max{|Gamma| : Gamma TCS in F_2^m}`.

*Proof.* (`=>`) Let `D = {(a_i,b_i,c_i,c_i)}_{i=1}^r` be a free diagonal,
with `A={a_i}`, `B={b_i}`, `C={c_i}`, all of size `r` because `D` is a
diagonal. Since `D` is free, the only pairs `(a,b) in A x B` with
`a^b in C` are the `r` matching pairs. For indices `i,j,k`,
`a_i^b_j = c_k` iff `(a_i,b_j,a_i^b_j,a_i^b_j) in Phi_m cap (A x B x C x C)
= D`; since `D` is a diagonal, this element equals `(a_\ell,b_\ell,c_\ell,c_\ell)`
for some `\ell`; injectivity of the `a`-values gives `\ell=i`, injectivity of
the `b`-values gives `\ell=j`, so `i=j`, and then injectivity of `c` gives
`\ell=k`; hence `i=j=k`. Also `a_i^b_i=c_i` holds because `D subset Phi_m`.
So `{(a_i,b_i,c_i)}` is tri-colored sum-free. (`<=`) Conversely, given a
TCS triple of size `r`, the `a_i`, `b_i`, `c_i` are pairwise distinct (if
`a_i=a_{i'}` with `i != i'`, then `a_{i'}^b_i=c_i` violates the iff
condition, similarly for `b,c`). Set `D = {(a_i,b_i,c_i,c_i)}`. Every
`(a,b,a^b,a^b) in Phi_m cap (D_1 x D_2 x D_3 x D_4)` has `a=a_i`, `b=b_j`,
`a^b=c_k`, so TCS forces `i=j=k`; hence the intersection equals `D`, a free
diagonal. QED.

**Duplicated fourth coordinate.** The fourth coordinate `x_4 = a+b` equals
the third, so (i) the diagonal condition in coordinate 4 is identical to
coordinate 3 and imposes no extra constraint, and (ii) choosing `D_4 = D_3`
adds no support terms beyond those with `a+b in D_3`. Thus the matching
condition is exactly the three-colour condition; a fourth independent colour
would give a different (generally smaller) obstruction.

**Restriction extraction (Claim R17TCSF-04, proved).** Let `D` be any free
diagonal of `Phi_n` of size `r`, ordered as terms
`alpha^(j) = (a_j,b_j,c_j,c_j)` (for `T(G_{2n})`; `n=1,2` in finite checks).
Because `D` is a diagonal and the support of `T_trivial^{x n}` /
`T_pauli^{x n}` is `Phi_n` with nonzero coefficients `c_j` (`c_j=1` for
trivial, `c_j in {+-1}` for Pauli), define local matrices
`A_i = sum_{j=1}^r w_i^(j) e_{d_i^(j)}^*` with `d_i^(j)=alpha^(j)_i`,
`w_1^(j)=w_2^(j)=w_3^(j)=1`, `w_4^(j)=c_j^{-1}`. Each `A_i` is an
`r x 4^n` matrix with exactly one nonzero entry in each row and column
(a monomial M-restriction matrix). Applying `A_1 x A_2 x A_3 x A_4` to the
term `alpha^(k)` of the tensor: for it to survive, each `A_i` must select
`d_i^(j_i)` equal to `alpha^(k)_i`; since within `D` any one coordinate
value determines the diagonal term (`D` is a diagonal), `j_i = k` for all
`i`. The resulting tensor is

```
sum_{j=1}^r ( w_1^(j) w_2^(j) w_3^(j) w_4^(j) c_j ) e_j^{otimes 4}
  = sum_{j=1}^r (1 * 1 * 1 * c_j^{-1} * c_j) e_j^{otimes 4} = <r>_4.
```

No other support term survives because `D = Phi_n cap box`, so the box
contains no off-diagonal support terms. Therefore
`<r>_4 <= T_trivial^{x n}` and `<r>_4 <= T_pauli^{x n}` by monomial
restrictions. Since `c_j in {+-1}`, the rescaling weights are also `+-1`.
This proves `Q_M(T_trivial^{x n}) = Q_M(T_pauli^{x n}) = tau(2n)` (using the
support equivalence `Phi^{x n} = Phi_{2n}` in the base-4 basis).

**Exact finite certificates.**
- `core.brute_force_box_tcs_equivalence(m)` for `m=1` (10 equal-size subset
  triples) and `m=2` (346 triples): 0 mismatches between the free-diagonal
  box condition and the TCS iff condition.
- Single-copy signed box `A=[0,2], B=[0,1], C=[0,3]`: terms `(0,0,0,0)`
  coefficient `+1` and `(2,1,3,3)` coefficient `-1` in `T_pauli`; last-leg
  rescaling `+1,-1` maps the restriction to `<2>_4` exactly. (The unsigned
  box `A=[0,1],B=[0,2],C=[0,3]` is a cross-check with all `+1` coefficients.)
- Square r=6 box `A=[0,1,4,6,9,10], B=[0,2,8,11,14,15],
  C=[0,3,5,7,12,13]` (ours, also the committed prior search witness): terms
  `(0,0,0,0),(1,2,3,3),(4,8,12,12),(6,11,13,13),(9,14,7,7),(10,15,5,5)`;
  `T_pauli^{x 2}` coefficients `+1,+1,+1,-1,+1,-1` (2 negative), last-leg
  weights `+1,+1,+1,-1,+1,-1`; exact restriction equals `<6>_4`. The prior
  explicit box `A=[0,1,2,4,8,15], B=[0,6,9,12,13,14],
  C=[0,3,5,7,10,11]` is also certified for both tensors (Pauli has 3
  negative coefficients).
- Over all 10752 normalized r=6 solutions in `F_2^4` (and all 8 r=2
  solutions in `F_2^2`) the `T_pauli` coefficients are nonzero `+-1` with
  distinct last-leg values: 18432 minus and 46080 plus coefficients at r=6.

**Scope note on Q_M.** `Q_M` here denotes the displayed-basis monomial
subrank (free-diagonal size); arbitrary local GL maps may increase it in
another basis. This is the precise sense in which the value below is exact.

---

## 4. Asymptotic normalization `m=2n` and exact endpoint arithmetic

For `T = T_trivial` or `T_pauli`, `Phi = Phi_2` in `[4]^4`. The `n`-th
tensor power has local dimension `4^n = 2^{2n}` and support
`Phi^{x n} = Phi_{2n}` (`m = 2n`), so

```
Q(Phi^{x n}) = tau(2n),     Q~(Phi) = lim_{n->inf} tau(2n)^{1/n}.
```

**Kleinberg 2016 exact bounds** (arXiv:1605.08416v1; full quotes in §8):
- Definition 1 = tri-colored sum-free set; Definition 2 = perfectly matched
  sequence and target set; Theorem 1 (`thm:pms`): target set of any
  perfectly matched sequence in `F_p^m` has at most `3 dim L_{m,d}` elements
  with `d = floor((p-1)m/3)`. At `p=2`, `d = floor(m/3)` and
  `dim L_{m,d} = sum_{k=0}^{floor(m/3)} C(m,k) < 2 C(m, floor(m/3))` (the
  binomial ratios are `< 1/2` below `m/3`), hence

  ```
  tau(m) < 6 * C(m, floor(m/3)).
  ```

- Section 3 (Theorem 2 = Elkin 2011, Fu–Kleinberg 2014 construction): for
  all sufficiently large `m`, a TCS in `F_2^m` of size greater than
  `C(m', floor(m'/3)) * 2^{-sqrt(16 m'/3)}` with `m' = 3 floor(m/3)`
  (the proof assumes `m` divisible by 3 and pads with zeros otherwise).

Using `C(m, floor(m/3)) <= 2^{m H_2(1/3)}` and the standard lower bound
`C(m, floor(m/3)) >= 2^{m H_2(floor(m/3)/m)} / (m+1)` (Stirling), plus
`floor(m/3)/m -> 1/3` and continuity of `H_2`, we get

```
lim_{m->inf} tau(m)^{1/m} = 2^{H_2(1/3)} = 3/2^{2/3} =: theta.
```

KSS arXiv:1607.00047v3 independently gives (for `C_q^m`, `q=2`):
Theorem 1 (`[BCCGNSU, Thm 4.14]`) `size <= 3 theta^m` and Theorem 2
`size >= theta^m exp(-2 sqrt((2 log 2 log theta) m) - O_q(log m))`, with
`theta = min_{beta>0}(1+beta) beta^{-1/3}` for `q=2`. Exact calculus:
`f(beta) = (1+beta) beta^{-1/3}`, `f'(beta) = (1/3) beta^{-4/3}(2 beta - 1)`
vanishes at `beta=1/2` (sign `-` below, `+` above), and
`f(1/2)^3 = (3/2)^3 / (1/2) = 27/4`, so `theta = 3/2^{2/3}`. (KSS's
lower-bound proof uses Pebody arXiv:1608.05740 for its Theorem 4; not needed
for our conclusion because Kleinberg 2016 supplies a lower bound directly.)

Therefore

```
Q~(Phi) = lim_{n->inf} tau(2n)^{1/n}
  = (lim_{m->inf} tau(m)^{1/m})^2
  = 2^{2 H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3}.
```

**Exact endpoint arithmetic (no floats).** `core.endpoint_arithmetic_certificate`
uses `x = 9/2^{4/3}`, hence `x^3 = 729/16` and `x^6 = 531441/256`:

| comparison | exact check | result |
|---|---|---|
| `x > sqrt(6)` | `531441/256 > 6^3 = 216` | true |
| `x > sqrt(5)` | `531441/256 > 5^3 = 125` | true |
| `x > 5/2` | `729/16 > 125/8` | true |
| `x < 4` | `729/16 < 1024/16` | true |
| `x < 6` | `729/16 < 16*216` | true |
| `sqrt(6) < 5/2` | `6*4 < 25` | true |
| `6 < x^2` | `216*256 < 531441` | true |
| `x^2 < 16` | `531441 < 4096*256` | true |
| bracket | `3571652/10^6 < x < 3571653/10^6` via cubes | true |

Thus `x = 9/2^{4/3}` is strictly above `sqrt(6)` and `5/2`, strictly below
`4` and `6`, and lies in `[3.571652, 3.571653)`.

---

## 5. Q~ versus asymptotic monomial subrank; finite small cases; prior comparison

**Coherent interval (Claim R17TCSF-07, proved).**

- Lower: monomial restrictions are restrictions, so
  `Q(T^{x n}) >= Q_M(T^{x n}) = Q(Phi^{x n}) = tau(2n)`; taking `n`-th
  roots and limits gives `Q~(T) >= Q~(Phi) = 9/2^{4/3}` for both tensors.
- Upper: the party-0 flattening of `T^{x n}` (mask `{1}`) has rows indexed
  by the `4^n` values of `A` and columns by `(B,C,D)`. Each column has at
  most one nonzero entry (the third coordinate `c` and second coordinate
  `b` determine `a = b^c`), and every row has a nonzero entry (take any `b`
  and `c=b`). Hence the rows are linearly independent and the flattening
  rank is exactly `4^n` (certified structurally for `n=1,2`; the argument
  is uniform). Since the flattening rank cannot increase under restriction,
  `Q(T^{x n}) <= 4^n`, so `Q~(T) <= 4`.

Hence `9/2^{4/3} <= Q~(T_trivial), Q~(T_pauli) <= 4`. This strictly
improves the committed `sqrt(6) <= Q~ <= 4` from
`experiments/round17_oa_subrank` while preserving the upper endpoint.

**Exact n=1,2 small cases (Claim R17TCSF-08, bounded finite).**
Symmetry-reduced exhaustive DFS (`core.search_tcs`, exact translation
`a_1=0` and, for `r>=2`, `GL(m,2)` normalization `a_2=1`, cap `10^6`):

| `(m,r)` | normalized solutions | nodes | cap hit | exhaustive | meaning |
|---|---|---|---|---|---|
| (1,2) | 0 | 3 | no | yes | `tau(1)=1` (single triple exists) |
| (2,2) | 8 | 13 | no | yes | `tau(2)>=2` |
| (2,3) | 0 | 13 | no | yes | `tau(2)=2` |
| (4,2) | 224 | 241 | no | yes | `tau(4)>=2` |
| (4,6) | 10752 | 247537 | no | yes | `tau(4)>=6` |
| (4,7) | 0 | 247537 | no | yes | `tau(4)=6` |

By subset monotonicity (`r=7` none implies no larger), `tau(4)=6` exactly.
The n=2 search witness equals the committed sibling search witness
`A=[0,1,4,6,9,10], B=[0,2,8,11,14,15], C=[0,3,5,7,12,13]`. This
reproduces the committed `Q_M(T_trivial^{x2})=Q_M(T_pauli^{x2})=6`; the
committed `Q_M(OA_plus^{x2})=9` is for the orthogonal-array tensor and is
imported for comparison only (not used in any bound here). The single-copy
boxes give `<2>_4`, consistent with `tau(2)=2`. Finite values lie below the
asymptotic monomial limit: `tau(2)=2 < x` and `tau(4)=6 < x^2` (exact
checks).

**Precise status of `Q~`.** `Q~(Phi) = 9/2^{4/3}` is an exact equality for
the displayed-basis asymptotic monomial subrank (M-restriction), because
both the Kleinberg upper and lower exponential bounds are used. It is
**not** proved equal to `Q~(T)`; coherent/arbitrary local linear maps could
give a strictly larger value up to the flattening bound `4`. Likewise, `4`
is only an upper bound (not proved tight). See §7 for the open ledger.

---

## 6. Scope checks: graph tensors and global Pauli rescaling

- **Graph/hypergraph tensor theorems do not determine Q~ here.** CVZ_GRAPH
  defines graph tensors `T_n(G)` with local dimension `n^{deg(v)}`; VC17
  Theorem 1 concerns hypergraph states `GHZ^H` with bipartite log-ranks
  equal to crossing-edge counts. Our `T_trivial`/`T_pauli` have local
  dimension 4 and profile `[4,4,16,4,16,4,4]`. The 2-colour `C_4` graph
  tensor (dims 4 each, support 16) has exact profile `[4,4,16,4,4,4,4]`
  (mask 9 rank 16 vs 4), and the committed 46-profile hypergraph
  enumeration excludes both twisted profiles. So those theorems are not
  inputs here and do not supply an upper or lower bound on our `Q~`.
- **Global Pauli rescaling refuted.** Our last-leg rescaling is only on
  selected free diagonals. Committed Wave-4 evidence
  (`round17_fourparty_nonflat` claim R17FOUR2-06, imported as data only)
  gives exact partial-transpose ranks `4` for `T_trivial` and `16` for
  `T_pauli` (local-unitary invariant; balanced 1-uniform rigidity then
  gives non-GL and restriction-incomparability). Hence no global local
  rescaling can remove the Pauli signs; the stronger reading is refuted.

---

## 7. Honest negatives, open ledger, residual risks

1. Exact `Q~(T_trivial)` in `[9/2^{4/3}, 4]` is **open**; whether it is
   `9/2^{4/3}`, `4`, or intermediate is not determined.
2. Exact `Q~(T_pauli)` in `[9/2^{4/3}, 4]` is **open**; whether it differs
   from `Q~(T_trivial)` is open (their displayed-basis monomial subranks
   and cut profiles coincide, and they are known non-LU/non-GL).
3. Whether non-monomial local basis changes improve the asymptotic
   monomial subrank in another basis is open; the displayed-basis value is
   exact.
4. Whether the flattening upper bound `4` is tight is open; no construction
   achieving `4` is proved here.
5. Exotic spectral points or non-monomial asymptotic restrictions inside
   `[9/2^{4/3},4]` are not excluded.
6. Kleinberg's lower bound is asymptotic (`sufficiently large m`, proof for
   `m` divisible by 3 plus padding) and uses Elkin's theorem; KSS's lower
   bound uses Pebody. No explicit small-`m` asymptotic construction is
   produced beyond the probabilistic method.
7. CVZ17's `Q~(Phi) <= Q~(t)` is unnumbered prose in Section 4.1; recorded
   honestly. Bounded searches certify finite facts only. No claim
   `Q~=9/2^{4/3}` or `Q~=4` is made.

---

## 8. Sources: exact versions, URLs, theorem numbers, hashes

Downloaded arXiv e-print sources and abstract pages (SHA-256 of the exact
downloaded files; theorem labels checked in the LaTeX source):

1. **Robert Kleinberg**, *A nearly tight upper bound on tri-colored
   sum-free sets in characteristic 2*, arXiv:1605.08416v1 [math.CO],
   submitted 26 May 2016 (v1 only; no journal reference shown on arXiv),
   DOI 10.48550/arXiv.1605.08416, <https://arxiv.org/abs/1605.08416>;
   e-print <https://arxiv.org/e-print/1605.08416>, archive SHA-256
   `4a098cb69e9a9bf22d8a62e34c879376e2ce108619f3ac055b5ebc4ebfe349d3`;
   abs HTML SHA-256
   `1e595265c1f9deaef7e295ab73fee8e4ec63895e00204157eeaf510f6e289785`.
   Verified in LaTeX source:
   - **Definition 1** (`def:tcsfs`): "A tri-colored sum-free set in an
     abelian group `H` is a collection `{(a_i,b_i,c_i)}_{i=1}^m` of ordered
     triples in `H^3` such that the equation `a_i+b_j+c_k=0` holds if and
     only if `i=j=k`."
   - **Definition 2** (`def:pms`): "A perfectly matched sequence in an
     abelian group `H` is a sequence of ordered pairs `{(a_i,b_i)}_{i=1}^m`
     in `H^2` such that the equation `a_i+b_i=a_j+b_k` has no solutions
     with `j != k`. The set `T = {a_i+b_i | i=1,...,m}` is called the
     target set..." (used via the diagonal matrix `M_{i,j}=f(a_i+b_j)`;
     equivalently `a_i+b_j not in T` for `i != j`).
   - **Theorem 1** (`thm:pms`): "The target set of any perfectly matched
     sequence in `F_p^n` has at most `3 dim L_{n,d}` elements, where
     `d = floor((1/3)(p-1)n)`."
   - p=2 step: "`dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n,
     floor(n/3))`", giving `< 6 C(n, floor(n/3))`.
   - **Theorem 2** (`thm:elkin`, Elkin 2011): "For all sufficiently large
     `M`, the group `Z/MZ` has a subset of size greater than
     `log^{1/4}(M) * 2^{-sqrt(8 log M)} * M` which contains no three
     distinct elements in arithmetic progression." Used in **Section 3**
     (Lower Bound) with the Fu–Kleinberg 2014 construction to get
     `> C(n, floor(n/3)) * 2^{-sqrt(16 n / 3)}` for all sufficiently large
     `n`.
2. **Robert Kleinberg, Will Sawin, David E. Speyer**, *The Growth Rate of
   Tri-Colored Sum-Free Sets*, arXiv:1607.00047v3 [math.CO], submitted
   30 Jun 2016 (v1), last revised 6 Jul 2018 (v3); *Discrete Analysis*
   2018:12, DOI 10.19086/da.3734, <https://arxiv.org/abs/1607.00047>;
   e-print archive SHA-256
   `bdacf162607306e4a8c16936f0d6cf816c35532df49a514eb95abd082bc00ce6`;
   abs HTML SHA-256
   `382c22ca61601084b8db177c46a3c2c6ecb2074c3b67f0a5f16fe2bef9b9e10c`.
   - **Theorem 1** (`[BCCGNSU, Theorem 4.14]`): "If `q` is a prime power,
     then sum-free sets in `C_q^n` have size at most `3 theta^n`," where
     `theta = min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3}`.
   - **Theorem 2**: "Fix an integer `q >= 2`. Define `theta` as above. For
     `n` sufficiently large, there are sum-free sets in `C_q^n` with size
     `>= theta^n exp(-2 sqrt((2 log 2 log theta) n) - O_q(log n))`."
   - v3 footnote: "In [20] Pebody will verify Theorem 4, completing the
     proof of Theorem 2." Pebody = arXiv:1608.05740 [math.CO].
   - At `q=2` (`C_2^n = F_2^n`), exact calculus gives
     `theta = 3/2^{2/3} = 2^{H_2(1/3)}`.
3. **Matthias Christandl, Péter Vrana, Jeroen Zuiddam**, *Universal points
   in the asymptotic spectrum of tensors*, arXiv:1709.07851v3, submitted
   22 Sep 2017, last revised 26 May 2018; *J. Amer. Math. Soc.* 36(1)
   (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>; e-print archive SHA-256
   `97dc30e0baf6f90d051a2d6a31f5dba564013a765cd3d910fd2a104a197a57e1`;
   abs HTML SHA-256
   `561aa68bac084e1005951dce12b3d63e89d1c3fce844a3dafb40774917e7ea03`.
   - Section 1.1: `Q(f)=max{s in N | <s> <= f}`,
     `Q~(f)=lim_n Q(f^{x n})^{1/n}`.
   - Section 4.1 (Tight tensors), **unnumbered prose** after Definition
     4.1 (Definition 4.1 is Tight; Theorem 4.4 is the tight-tensor
     formula): diagonal, free diagonal
     `D = Phi cap (D_1 x ... x D_k)`, `Q(Phi)` = largest free diagonal,
     `Q~(Phi)=lim_n Q(Phi^{x n})^{1/n}`, and "Then `Q(Phi) <= Q(t)` and
     `Q~(Phi) <= Q~(t)`." Also: "The number `Q(Phi)` may be interpreted as
     the largest number `n` such that `<n>` can be obtained from `t` using
     a restriction that consists of matrices that have at most one nonzero
     entry in each row and in each column. (This is called M-restriction
     in [Strassen 1987, Section 6] which stands for monomial restriction.)"
     No numbered theorem number exists for this inequality in v3.
   - Section 4.2.2 (unnumbered definitions): tricolored sum-free set and
     the equivalence with a free diagonal in
     `{alpha | alpha_1+alpha_2+alpha_3=0}`.
   - **Lemma 4.12**: "If `S` is a free diagonal in `T`, then `S^{x n}` is
     a free diagonal in `T^{x n}`."
4. **Matthias Christandl, Péter Vrana, Jeroen Zuiddam**, *Asymptotic tensor
   rank of graph tensors: beyond matrix multiplication*,
   arXiv:1609.07476v2, submitted 23 Sep 2016, revised 10 Sep 2019;
   *J. comput. complex.* (2019) 28: 57 (arXiv journal reference),
   <https://arxiv.org/abs/1609.07476>;
   e-print archive SHA-256
   `a919fda2733bfeb98b0b6b1b8ef8c4858d18a48e86e088c7f78c5ac77070dbfb`;
   abs HTML SHA-256
   `e977afd49dd0f7d458252266cf15eaa9f7ace698e8946d24fd08814d8dda6aaa`.
   Used for: Definition (`tensdef`) of graph tensor `T_n(G)` with local
   dimension `n^{deg(v)}`; introductory definition of monomial matrix and
   monomial subrank `q_M(phi)`; theorem (label `hyper`) `q_M~(T(G)) =
   q~(T(G)) = g(G)`; only as scope clarification, not as an input.
5. **Péter Vrana, Matthias Christandl**, *Entanglement distillation from
   Greenberger–Horne–Zeilinger shares*, arXiv:1603.03964v2, submitted
   12 Mar 2016, revised 30 Mar 2016; *Commun. Math. Phys.* 352(2) (2017)
   621–627, <https://arxiv.org/abs/1603.03964>; e-print archive SHA-256
   `6764349fedaabc7b298e12e1e704613b802247eee940448867da64d1b3736932`;
   abs HTML SHA-256
   `963d95950525f9ea087a91c32a3f42d122705453716c79d6f6fa26cde7a921d4`.
   **Theorem 1** (label `thm:mainres`): `omega(GHZ^H, GHZ) = 1/lambda(H)`
   (`lambda(H)` edge-connectivity); scope caveat only.
6. Bibliographic-only citations taken from the fetched `.bbl` files (not
   independently fetched): **Strassen 1987**, *Relative bilinear complexity
   and matrix multiplication*, J. Reine Angew. Math. 375/376 (1987) 406–443,
   DOI 10.1515/crll.1987.375-376.406 (M-restriction, Section 6); **Strassen
   1988**, *The asymptotic spectrum of tensors*, J. Reine Angew. Math. 384
   (1988) 102–152, DOI 10.1515/crll.1988.384.102; **Strassen 1991**,
   *Degeneration and complexity of bilinear maps: some asymptotic spectra*,
   J. Reine Angew. Math. 413 (1991) 127–180, DOI 10.1515/crll.1991.413.127
   (subrank of sets, Section 5); **Elkin 2011**, *An improved construction
   of progression-free sets*, Israel J. Math. 184(1) (2011) 93–128;
   **Fu–Kleinberg 2014**, APPROX/RANDOM 2014, arXiv:1308.1643 [cs.CC];
   **Blasiak–Church–Cohn–Grochow–Naslund–Sawin–Umans 2017**, *On cap sets
   and the group-theoretic approach to matrix multiplication*,
   arXiv:1605.06702 [math.CO], Discrete Analysis 2017; **Pebody 2016**,
   *Proof of a conjecture of Kleinberg–Sawin–Speyer*, arXiv:1608.05740
   [math.CO].
7. **Imported committed sibling data (read as text only, no imports):**
   `experiments/round17_oa_subrank` claims 03/04/12 and data (prior box
   `<6>_4`, interval `[sqrt(6),4]`, n=2 monomial maxima twisted 6 / OA 9,
   committed search witness); `experiments/round17_fourparty_nonflat`
   claim R17FOUR2-06 (partial-transpose ranks 4 vs 16, non-LU/non-GL).

---

## 9. Deterministic reproduction and test coverage

`python3 -m experiments.round17_tcsf.run_all` writes `data/results.json`
(canonical sorted JSON, exact arithmetic only) and `manifest.json` with
SHA-256 hashes of results and all owned source files plus
`tests/test_round17_tcsf.py`. The lane has 14 declared checks and 0
failures. `tests/test_round17_tcsf.py` independently verifies:
schema/prefix/owner/round; 13 claims with 9 columns and allowed statuses;
hygiene (no float, RNG, clock, numpy/scipy, sibling import in lane modules;
no float or `Fraction(` in results JSON); manifest hashes and deterministic
rebuild; exact support/phase certificates; cut profiles and flattening
rank certificates; brute-force box/TCS equivalence for m=1,2; the bounded
exact TCS searches (result counts, nodes, cap not hit); explicit box and
Pauli rescaling certificates; Kleinberg finite bound checks; exact endpoint
and KSS q=2 arithmetic comparisons; asymptotic interval and open-ledger
scope; source metadata, theorem references and SHA-256 strings. Bounded
finite checks are never promoted to asymptotic statements; every asymptotic
claim is either proved symbolically here or rests on a cited primary
theorem with exact version and theorem number.
