# Round-20 CA repair lane `round20_ca_repair`

Owner `round20-ca-repair` · Round 20 · claim prefix **`R20CAR-`** · owned
paths `experiments/round20_ca_repair/**`, `tests/test_round20_ca_repair.py`
and `manuscript_cellular_spacetime.md`.

```
python3 -m experiments.round20_ca_repair.run_all       # ~3 s, 6/6 checks
python3 -m pytest -q tests/test_round20_ca_repair.py   # exact assertions
```

All central arithmetic is exact: Python integers, GF(2) cyclic bit-mask
polynomials in `R_n = GF(2)[S]/(S^n+1)`, extended Euclid over `GF(2)[S]`,
exact orders/group enumeration, exact radii/gaps/cyclic spans and exact
radius-one ECA composition. **No floating point, no randomness, no wall
clock, no third-party import, no sibling-lane import.** Bounded scans certify
only their declared caps (`data/results.json["conventions"]["caps"]`); the
all-`n` statements are proved analytically below.

This lane repairs two Round-18 manuscript statements independently:
Proposition 6.1 (radius-one word metric and duality gap) and Theorem 6.2
(unbounded linear subadditivity defect family and its exact proof). Root
Round-18 claims are preserved unchanged; §5 is the correction ledger.

---

## 1. Declared conventions and caps (`R20CAR-01`)

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n+1)`, `n>=4`; bit `e` is coefficient of `S^e` |
| Rule 150 | `P_n = 1+S+S^{-1}` support `{0,1,n-1}`; a unit iff `3` does not divide `n` (proof below) |
| formal word library | `{S,S^{-1},P_n}` |
| `3` not dividing `n` | all three generators are units; `G_n=<S,P_n>`; `d_n=ord(P_n)` |
| `3` dividing `n` | `P_n` is a non-unit; radius-one unit subgroup is `G_n=<S>`; `d_n:=1` is an exponent-range convention, not an order |
| canonical form | unique `S^sP_n^j` with `0<=s<n`, `0<=j<d_n` (for `3|n`, `j=0` only) |
| word metric | `D_1(p)` shortest word length in the radius-one unit library; `D_1(p)=infinity` outside the reachable unit group |
| duality | `rev(S)=S^{-1}`, `tau(p)=rev(p^{-1})=(rev p)^{-1}` |
| coordinates | `rho(p)=max_{e in supp p} min(e,n-e)`; `ell(p)` shortest cyclic interval cells; `Lambda(p)=weight(p)//2`; `R_circ(p)=min_{m in U_n} rho(phi_m p)`; `R_tw(p)=min_{m in U_n} ell(phi_m p)//2 = min_{m,t} rho(S^t phi_m p)` |
| Theorem 6.2 scope | `n=4k>=8`, `3` not dividing `n` (equiv. `k>=2`, `3` not dividing `k`), `p=P_n`, `q=phi_{2k-1}(P_n)` |
| exact arithmetic | Python `int`, GF(2) bit masks, exact integer enumeration; no floats/RNG/clock/third-party/sibling import |

**Declared caps** (`results.json["conventions"]["caps"]`): unit-criterion rows
`n<=64`; exact order/recurrence rows `n<=44`; canonical-form/intersection rows
`n<=28`; full group-product rows `n<=14`; exact BFS word metric `n<=16`;
tau-gap rows `n<=28`; `3|n` rows `n<=27`; Theorem 6.2 rows `2<=k<=50`
(`n<=200`, `3` not dividing `k`, 33 rows); radius-one deterministic-layer
library rows `n<=4..20`; nonlinear depth pins `n in {5,7,8,10,11,13,16}` with
witness recomposition `n<=10` and counterexample `n=5`. Runner ~3 s.

---

## 2. Repaired Proposition 6.1 (`R20CAR-02`, `R20CAR-03`, `R20CAR-04`)

### 2.1 Unit criterion and inverse (background, re-proved)

In `GF(2)[S]`, `(S^2+S)P_n = S^3+1`, so
`gcd(P_n, S^n+1) != 1` iff `gcd(S^2+S+1, S^n+1) != 1` iff `3|n` (the roots of
`S^2+S+1` are primitive cube roots). Because `S` is a unit and `S+1` is
coprime to `P_n`, this gives the unit criterion `3` not dividing `n`. When
`3` does not divide `n`, `Q_n=P_n^{-1}` is the centred arithmetic progression
`sum_{i=-k}^k S^{3i}` modulo `n`, `k=floor((n-1)/3)`, as in committed
`R18CA-01`/`R18CC4-02`; we only need `n=4`, where `P_4=Q_4`, and `3|n`, where
`P_n` is not a unit.

### 2.2 Exact intersection `<S> cap <P_n> = {1}` and direct-product uniqueness

Commutativity of `S` and `P_n` alone does **not** imply that
`G_n=<S,P_n>` is the direct product `Z_n x Z_{d_n}` or that canonical forms
`S^sP_n^j` are unique. We prove the needed intersection explicitly.

`P_n` is symmetric: `rev(P_n)=P_n`. Hence every power `P_n^j` is symmetric.
Suppose `P_n^j=S^s` in `R_n`. Applying `rev` gives
`P_n^j=rev(P_n^j)=S^{-s}`, so `S^{2s}=1`. Since `S` has exact order `n` in
`R_n` (`S^a=1` iff `n|a`, as the monomials `1,S,...,S^{n-1}` are linearly
independent), either `s=0`, or `n` is even and `s=n/2`.

* `s=0`: `P_n^j=1`; since `d_n=ord(P_n)` and `0<=j<d_n`, `j=0`.
* `n` even, `s=n/2`: we must rule out `P_n^j=S^{n/2}` for `0<=j<d_n`.
   Write `n=2^A m` with `m` odd and `A>=1`. Because `3` does not divide `n`,
   `3` does not divide `m`. In `GF(2)[S]`, `S^n+1=(S^m+1)^{2^A}`, and
   `S^m+1=(S+1)(1+S+...+S^{m-1})` with the second factor evaluating to
   `m mod 2=1` at `S=1`; thus `v_{S+1}(S^n+1)=2^A`, and
   `v_{S+1}(S^{n/2}+1)=2^{A-1}`.
   Put `u=S^{-1}(S+1)^2`, so `v_{S+1}(u)=2` and
   `P_n=1+S^{-1}(S+1)^2=1+u`. Write `j=2^t q` with `q` odd. In characteristic
   two `P_n^j=(1+u)^{2^t q}=(1+u^{2^t})^q=1+q u^{2^t}+O(u^{2^{t+1}})`; since
   `q` is odd, `v_{S+1}(P_n^j+1)=2^{t+1}` (or `>=2^A` when the leading term
   vanishes modulo `(S+1)^{2^A}`).
   Equality `P_n^j=S^{n/2}` in `R_n` means `(S+1)^{2^A}` divides
   `P_n^j+S^{n/2} = (P_n^j+1)+(S^{n/2}+1)`. Since the two valuations are
   powers of two (capped at `2^A`) and `v(S^{n/2}+1)=2^{A-1}`, the only
   possible cancellation is `2^{t+1}=2^{A-1}`, i.e. `t=A-2` (requiring
   `A>=2`). Then the leading coefficient of `P_n^j+1` is
   `u^{2^{A-2}}=S^{-2^{A-2}}(S+1)^{2^{A-1}}`, while the leading coefficient
   of `S^{n/2}+1` is `(1+S+...+S^{m-1})^{2^{A-1}}`, equal to `1` at `S=1`.
   Thus the sum has leading coefficient
   `(S^{-2^{A-2}}+1)(S+1)^{2^{A-1}}` and valuation
   `2^{A-2}+2^{A-1}=3*2^{A-2}<2^A`, since
   `S^{-2^{A-2}}+1` has `(S+1)`-valuation `2^{A-2}` (expand
   `(1+(S+1))^{-2^{A-2}}` in characteristic two). Contradiction. Hence
   `s=n/2` is impossible.

Therefore `<S> cap <P_n>={1}` for every `n>=4` with `3` not dividing `n`.
Consequently the map `Z_n x Z_{d_n} -> G_n`, `(s,j) |-> S^sP_n^j`, is a
bijection onto a set of size `n d_n`: if
`S^sP_n^j=S^tP_n^k`, then `S^{s-t}=P_n^{k-j}` lies in the intersection, so
`s=t mod n` and `k=j mod d_n`; with `0<=s,t<n` and `0<=j,k<d_n` this gives
`s=t` and `j=k`. Since both generators are units and commute, `G_n` is the
direct product `Z_n x Z_{d_n}` with unique canonical forms. This is the
missing direct-product argument; commutativity alone would only give a
quotient of `Z x Z` with possible relations, and indeed the valuation step
is the substantive nontrivial input.

Certificates (`canonical_rows`, `group_law_rows`, check C02): for every `n<=28` with
`3` not dividing `n`, all `n d_n` canonical masks are exactly `n d_n` distinct
elements; the power set `{P_n^j:0<=j<d_n}` meets the shift set
`{S^s:0<=s<n}` exactly in `{1}`; all `P_n^j` are symmetric (`rev(P_n^j)=P_n^j`);
and the full multiplication table on `n<=14` satisfies
`S^sP_n^j * S^tP_n^k = S^{(s+t) mod n}P_n^{(j+k) mod d_n}` with zero bad
products. Exact order rows `n<=44` verify `P_n^{d_n}=1` and the order
recurrence `ord(P_{2^A})=2^{A-1}`, `ord(P_{2^A m})=2^A ord(P_m)` (`m>1`
odd); orders are computed by exact repeated multiplication, not a formula.

### 2.3 Exact word metric `D_1`

**Statement.** For `3` not dividing `n` and `p=S^sP_n^j` canonical
(`0<=s<n`, `0<=j<d_n`),

```
D_1(S^sP_n^j) = j + |s|_n,        |s|_n = min(s,n-s).
```

For `3|n` (shift-only group, `d_n=1`, `j=0`), `D_1(S^s)=|s|_n` for
`S^s in G_n`, and any non-monomial unit has `D_1=infinity`.

*Proof.* Both `S^{+-1}` and `P_n` commute (all are polynomials in `S`), so a
word with `a` copies of `P_n` and `b` copies of `S^{+-1}` evaluates to
`S^sigma P_n^a` with `sigma` a signed sum of `b` units in `Z_n`. If it equals
`S^sP_n^j`, canonical uniqueness from §2.2 gives `a === j (mod d_n)` and
`sigma === s (mod n)`. Because `0<=j<d_n` and `a>=0`, the least nonnegative
solution is `a=j`; hence `a>=j`. Any signed walk of `b` unit steps on the
`n`-cycle ending at `s` needs `b>=|s|_n` steps (the circular norm is a
graph distance). Thus `a+b>=j+|s|_n`. Conversely `P_n^j` followed by
`|s|_n` copies of `S` (if `s<=n/2`) or `S^{-1}` attains length `j+|s|_n`.
The `3|n` statement follows because `P_n` is not a unit: if a word with
`a>=1` copies of `P_n` equalled a shift `S^s`, then `P_n^a` (a product of
non-units) would be a unit, impossible; hence `a=0` and `b>=|s|_n`, attained
by shifts. `square`

The maximum word length over `G_n` is `d_n-1+floor(n/2)` for `3` not dividing
`n` (attained at `j=d_n-1`, `s=floor(n/2)`), and `floor(n/2)` for the
shift-only `3|n` group (with `d_n=1`). Exact BFS over the radius-one unit
library for `n<=16` agrees on every reachable element (`bfs_rows`, check
C03): `D_1` formula, reachable set equals `n d_n` canonical forms, and max
matches.

### 2.4 Corrected duality gap

`rev(P_n)=P_n` and `rev(S)=S^{-1}`; hence for canonical `p=S^sP_n^j`
(`3` not dividing `n`),

```
p^{-1}=S^{-s}P_n^{-j},   tau(p)=rev(p^{-1})=S^{s}P_n^{-j},
```

so `tau(p)` has canonical coordinates `(s, (-j) mod d_n)` and
`D_1(tau p) = ((-j) mod d_n) + |s|_n`. Therefore

```
D_1(tau p) - D_1(p) = ((-j) mod d_n) - j
                    = 0                  if j=0,
                    = d_n - 2j           if 0<j<d_n.
```

The historical formula `d_n-2j` was stated without the `j=0` exception;
at `j=0` it would wrongly give `d_n` instead of `0`. The correct matched
gaps are `0` at `j=0` and `|d_n-2j|` for `j>0`. For `0<=j<d_n`,

```
max_j |gap(j)| = 0        if d_n<=2,
               = d_n-2    if d_n>=3,
```

attained at `j=1` for `d_n>=3` (for `d_n=2` the only nonzero exponent is
`j=1` with `d_2-2=0`, and for `d_n=1` only `j=0` exists). The maximum signed
gap is `max(0,d_n-2)`. All rows `n<=28` check the pointwise formula and
maxima (`tau_rows`, check C03); for `n<=16` the direct ring involution
`tau(elem)=rev(poly_inv(elem))` is computed for every group element and
matches `(s,(-j) mod d_n)`.

**Degenerate cases handled explicitly.**

* `d_n=1` (`3|n`): `P_n` is not a unit, so there are no nonzero powers in the
  canonical rectangle; `G_n=<S>`, `D_1(S^s)=|s|_n`, `tau(S^s)=S^s`, and every
  gap is `0`. `d_n=1` is a convention for the exponent bound, not an order.
* `d_n=2` (`n=4`): `d_4=2`, `P_4=1+S+S^3=Q_4` is self-inverse, so
  `D_1(P_4)=D_1(Q_4)=1` and the gap at the only nonzero exponent `j=1` is
  `d_4-2=0`. Canonical forms `{S^sP_4^j}` are 8 distinct elements; the
  intersection is trivial; max word length is `1+2=3` (`S^2P_4`).
  Certificates `special_n4` and `multiples_of_three_rows` check these rows
  directly (including that the radius-one unit masks for `3|n` are exactly
  `{1,S,S^{-1}}` and no non-monomial unit is reachable).

### 2.5 Linear word length vs optimal depth allowing nonlinear layers

`D_1` is exact minimum depth in the declared class of **radius-one
GF(2)-linear reversible layers** whose masks are units in the radius-one
library (`{S,S^{-1},P_n}`, or `{S,S^{-1}}` when `3|n`). It must not be
identified with minimum depth over arbitrary deterministic radius-one layers:

* **Counterexample (scope).** ECA rule 105 has truth table
  `[1,0,0,1,0,1,1,0]` on `(l,c,h)` order and is affine but not GF(2)-linear
  (`f(0,0,0)=1`). On the 5-ring it maps `0` to the all-ones vector, so it
  is not in `G_5` (every element of `G_5` is GF(2)-linear and sends `0` to
  `0`). Its deterministic radius-one depth is `1`, while its linear word
  length `D_1` is undefined. Thus all-deterministic depth is a different
  coordinate (certificate `counterexample`, check C05).
* **Attainment and recovered exact pins.** For the inverse target `Q_n`,
  exact exhaustive meet-in-the-middle over all deterministic radius-one
  layers (committed `R18CAN-09` / read via `R19CA-10`) gives exact depth equal
  to the additive linear depth at `n=5,7,8,10`: `2,6,3,5`; at `n=11` the
  committed search only gives `[10,30]` (`D_1(Q_11)=30`, `rho(Q_11)=5`). We do
  not re-run the exhaustive search; we independently recompose the committed
  chronological witness lists `[105,105]`, `[105]*6`, `[105,150,105]` and
  `[105,105,105,150,105]` on all `2^n` inputs and verify they equal the global
  map of `Q_n` (`witness_composition_verified=true` for `n=5,7,8,10`). Note
  these witnesses use rule 105, which is affine but not GF(2)-linear, so they
  are genuine all-deterministic radius-one presentations.
* **Causal bound is not attained by nonlinear layers at `n=7,10`.** Since the
  committed exact all-deterministic radii-one depths at `n=7` and `n=10` are
  `6` and `5`, while `rho(Q_7)=3` and `rho(Q_10)=4`, the causal-cone lower
  bound is strictly unattainable even with arbitrary deterministic
  radius-one layers there. This refutes any claim that `rho` is always the
  all-layer optimal depth.
* **Open.** No all-`n` theorem that nonlinear/affine radius-one layers never
  shorten the additive depth is proved; `n=11` exact all-deterministic depth
  is open in `[10,30]`. If layers of unrestricted radius are allowed, any
  non-identity translation-invariant rule has depth 1 (one layer of radius
  `dep`), so all depth statements must be read with the radius cap.

---

## 3. Repaired Theorem 6.2 (`R20CAR-05`, `R20CAR-06`, `R20CAR-07`, `R20CAR-08`)

### 3.1 Setting, exact support and factor coordinates

Let `n=4k`, `k>=2`, `3` not dividing `k` (equivalent to `3` not dividing
`n=4k`). Put `M=2k=n/2`, `p=P_n=1+S+S^{-1}` and
`q=phi_{2k-1}(P_n)=1+S^{2k-1}+S^{-(2k-1)}`. The matrix `2k-1` is a unit mod
`4k`: it is odd, and any prime `l|k` has `2k-1 === -1 (mod l)`, so
`gcd(2k-1,4k)=1`. Both `p` and `q` are therefore units (`phi_m` is a ring
automorphism for `m in U_n`).

Expand the product in `R_n`:

```
supp(pq) = {0, +-1, 2k+-1, 2k+-2} mod 4k.
```

Indeed the nine sums from `{0,1,-1}+{0,2k-1,-(2k-1)}` are
`{0, 2k-1, 4k-(2k-1)=2k+1, 1, 2k, 2k+2, 4k-1, 2k-2, 2k}`, where the two
`2k` terms cancel in characteristic two. For `k>=2`, the remaining seven
residues are distinct (`2k-2>=2`, `2k+2<=4k-2`, and `4k>4`), so
`|supp(pq)|=7`, `Lambda(pq)=7//2=3`.

Each factor has `R_circ=R_tw=1`: `p` has support `{-1,0,1}` (a radius-1 ball),
and `q=phi_{2k-1}(p)` is a decimation of `p`, while `R_circ` and `R_tw` are
already minima over all unit decimations of the mask orbit. Exact rows
`2<=k<=50` (`theorem62.rows`, check C04) verify support, weights, unit status
and both factor radii.

**Support expansion alone is insufficient.** `|supp(pq)|=7` only gives the
universal lower bound `R_circ,R_tw >= Lambda(pq)=3` (a radius-`r` ball has at
most `2r+1` cells), and raw expansion of the support without minimizing over
admissible unit decimations gives no linear-in-`n` bound. The actual
radius is `Theta(n)` only because the unit decimation orbit has a discrete
admissibility constraint (`x=k` is not a unit) and the translated optimum is
controlled by the largest cyclic gap.

### 3.2 Unit-decimation normalization

For a unit `u in U_{4k}`, let

```
E_u = u * supp(pq) = {0, +-u, 2k+-u, 2k+-2u} mod 4k.
```

Because the support is invariant under `u -> -u`, and because multiplying by
`S^{2k}` shifts `u` by `2k` without changing the set, `E_u` depends only on
`u mod 2k` up to sign. Moreover `E_{2k-x}=E_x`: using `2k+2k-x = 4k-x === -x`,
`2k-(2k-x)=x`, `2k+2(2k-x) = 6k-2x === 2k-2x (mod 4k)` and
`2k-2(2k-x) = -2k+2x === 2k+2x (mod 4k)`, and
`{+- (2k-x)} = {2k+-x}`. Thus every `E_u` has a representative

```
E_x = {0, +-x, 2k+-x, 2k+-2x},    x = min(v, 2k-v), v = u mod 2k,
```

with `1<=x<=k`. The endpoint `x=k` would require `u === k (mod 2k)`, i.e.
`u=k` or `u=3k`, neither coprime to `4k` for `k>=2` (`gcd(k,4k)=k>=2`);
hence `x in {1,...,k-1}` for every unit. Conversely every `x in [1,k-1]`
with `gcd(x,4k)=1` is itself a unit and occurs. Moreover `gcd(x,4k)=1`
is equivalent to `x` odd and coprime to `k`; since `u` is a unit, both sign
choices `x` and `2k-x` are congruent to `+-u mod k` and are odd, so `x` is
automatically a unit. The certificate checks for every row `k<=50` that the
set of normalized representatives equals
`{x in [1,k-1]: gcd(x,4k)=1}` and that `E_u=E_x` for every unit `u`.

### 3.3 Circular optimum `R_circ`

For `1<=x<=k-1`, the circular norms of the points of `E_x` are:

* `0`: `0`;
* `+-x`: `x`;
* `2k+-x`: `2k-x` (both `2k-x` and `2k+x`, since
  `4k-(2k+x)=2k-x`);
* `2k+-2x`: `2k-2x` (both `2k-2x>=2` and `2k+2x`, since
  `4k-(2k+2x)=2k-2x`).

Because `1<=x<=k-1`, `2k-x > x` and `2k-x > 2k-2x` (difference `x>0`), so

```
rho(E_x) = max(x, 2k-x, |2k-2x|) = 2k-x      (1<=x<=k-1).
```

If the non-unit endpoint `x=k` were allowed, the displayed expression would
give `k`, but `x=k` is inadmissible. On admissible units the objective `2k-x`
is strictly decreasing in `x`, so `R_circ` is attained at the largest unit
`x` in `[1,k]`:

* `k` even: `k-1` is odd and `gcd(k-1,4k)=1` (any common prime with `k`
  would divide `1`; `k-1` is odd), so `x_max=k-1` and
  `R_circ(pq)=2k-(k-1)=k+1`.
* `k` odd: `k-1` is even and not a unit; `k-2` is odd and
  `gcd(k-2,4k)=1` (a common prime with `k` would divide `2`, impossible as
  `k` is odd; `k-2` has no factor 2). Since `3` does not divide `k` and
  `k>=2`, `k>=5`, so `k-2>=3`; hence `x_max=k-2` and
  `R_circ(pq)=2k-(k-2)=k+2`.

The exact enumeration over all units in each row confirms
`R_circ=k+1` (`k` even, equivalently `8|n`) or `k+2` (`k` odd, equivalently
`n=4 mod 8`), with `R_circ` attained at normalized `x=k-1` or `x=k-2`
respectively. This supplies the unit-admissibility argument the Round-18
sketch omitted.

### 3.4 Translated optimum `R_tw`, sorted points and largest gap

For a seven-element support on the `4k`-cycle, let `g(x)` be the largest gap
between consecutive occupied residues in cyclic order (a difference of
positions, so the gaps sum to `4k`). The shortest cyclic interval covering
the support has `ell(x)=4k-g(x)+1` cells. The boundary-shift twisted range is

```
R_tw(pq) = min_{x admissible} floor(ell(x)/2)
         = min_x floor((4k - g(x) + 1)/2).
```

This is the correct gap-to-radius rounding convention: `floor(ell/2)` is the
least integer radius of an interval of `ell` consecutive cells
(`floor(ell/2)=ceil((ell-1)/2)`), not `ceil(ell/2)`; using `ceil(ell/2)` would
overcount odd `ell`. Equivalently
`min_m floor(ell_m/2)=floor(min_m ell_m/2)` because `floor` is monotone and
both are integer minima; hence minimizing `R_tw` is the same as minimizing
`ell`, and since `ell=4k-g+1`, the same as maximizing `g` over admissible
`x`.

Sort the residues of `E_x` in `[0,4k)`. The order changes exactly when
`x=2k/3` (where `3x=2k`); because `3` does not divide `k`, `2k/3` is not an
integer, so no row hits the boundary. For `1<=x<=k-1`:

* **Branch A (`x<2k/3`, i.e. `3x<2k`)**:
  `0 < x < 2k-2x < 2k-x < 2k+x < 2k+2x < 4k-x < 4k`
  with gaps
  `x, 2k-3x, x, 2x, x, 2k-3x, x`, hence

  ```
  g(x) = max(2x, 2k-3x).
  ```

* **Branch B (`x>2k/3`, i.e. `3x>2k`)**:
  `0 < 2k-2x < x < 2k-x < 2k+x < 4k-x < 2k+2x < 4k`
  with gaps
  `2k-2x, 3x-2k, 2k-2x, 2x, 2k-2x, 3x-2k, 2k-2x`. Since
  `3x-2k<2x` (as `x<2k`) and `x>2k/3>k/2` gives `2x>2k-2x`,
  `g(x)=max(2x,2k-2x)=2x`.

The certificate checks both pointwise gap formulas and sorted orders against
the actual masks for every row `k<=50`.

**Maximizing the gap over admissible units.**

* `k` even. For `k=2` (`n=8`) the only admissible `x` is `1` (`x<2k/3`) and
  `g(1)=max(2,4-3)=2=2k-2`. For `k>=4`, `x=k-1` is an admissible unit and
  lies in Branch B (`k-1>2k/3`), giving `g(k-1)=2k-2`. Branch B has
  `g(x)=2x<=2(k-1)=2k-2`. Branch A has, for `x>=1`,
  `2k-3x<=2k-3` and `2x<4k/3<=2k-3` for `k>=5` (for `k=4`, `x=1` gives
  `g=5=2k-3`), so Branch A contributes at most `2k-3<2k-2`. Hence
  `g*=2k-2`, attained at `x=k-1`, and
  `ell*=4k-(2k-2)+1=2k+3=2(k+1)+1`, so

  ```
  R_tw(pq) = floor((2k+3)/2) = k+1 = n/4+1     (k even, 8|n).
  ```

* `k` odd. Here `k>=5` (since `k=1` is excluded by `n>=8` and `k=3` by
  `3|n`), and every admissible `x` is odd, so `x<=k-2`. Branch B has
  `g(x)=2x<=2k-4`. Branch A has `2k-3x<=2k-3` and
  `2x<4k/3<=2k-3` for `k>=5`, so `g(x)<=2k-3`; `x=1` is admissible and in
  Branch A, with `g(1)=max(2,2k-3)=2k-3` (for `k>=5`, `2k-3>=7`). Hence
  `g*=2k-3`, attained at `x=1`, and
  `ell*=4k-(2k-3)+1=2k+4=2(k+2)`, so

  ```
  R_tw(pq) = floor((2k+4)/2) = k+2 = n/4+2     (k odd, n=4 mod 8).
  ```

  Endpoint check for `k=5` (`n=20`): the largest admissible unit is `3=k-2`,
  but `3<2k/3=10/3` so `x=k-2` still lies in Branch A, with
  `g(3)=max(6,10-9)=6`, giving `ell=15` and `floor(15/2)=7=k+2`; `x=1`
  gives `g=7`, `ell=14`, `floor(14/2)=7`. Both attain `R_tw=7` (the
  `floor` rounding makes `ell=2R` and `ell=2R+1` tie), and our row records
  both argmins `{1,3}`. For odd `k>=7`, `x=k-2` lies in Branch B with
  `g=2k-4` and `ell=2k+5=2R+1`, also tying `x=1` at `floor=k+2`; the
  minimum is still `k+2`. This is the rounding-convention subtlety: both
  `ell=2R` and `ell=2R+1` produce `R_tw=R`.

Thus in all cases `R_circ(pq)=R_tw(pq)` with exact value

```
R = k+1 = n/4+1   if k even (8|n),
R = k+2 = n/4+2   if k odd  (n=4 mod 8),
```

and `ell*=2R+1` when `8|n`, `ell*=2R` when `n=4 mod 8`. Exact enumeration
over all units for all 33 rows `k<=50` verifies `R_circ`, `R_tw`, `ell*`,
all argmin layouts and the factor radii (`theorem62.rows`, check C04).

### 3.5 Exact additive defect wording

Both factors have `R_circ(p)=R_tw(p)=1` and `R_circ(q)=R_tw(q)=1`.
Therefore the additive defects are equal and exact:

```
R_circ(pq) - R_circ(p) - R_circ(q) = R_tw(pq) - R_tw(p) - R_tw(q)
    = R - 2
    = k-1 = n/4-1     if k even (8|n),
    = k   = n/4       if k odd  (n=4 mod 8).
```

Both grow linearly in `n`; thus neither `R_circ` nor `R_tw` is subadditive by
an unbounded amount, and a fixed weight-7 mask has intrinsic radius `Theta(n)`
(`R_circ,R_tw` are not bounded by a function of weight). The defect is taken
relative to `R(p)+R(q)=2`; stating only the product value `n/4+1`/`n/4+2`
would omit the factor values and the case split. The values agree with the
historical R18CC4-05 numerical results; the repaired proof supplies the full
unit normalization and sorted-gap argument and records the endpoint and
rounding conventions.

---

## 4. Certificates, caps and reproducibility (`R20CAR-09`)

`data/results.json` (canonical sorted JSON, no floats) contains:

* `proposition61`: unit rows `n<=64`, exact order/recurrence rows `n<=44`,
  canonical/intersection rows `n<=28`, full group-product rows `n<=14`, exact
  BFS rows `n<=16`, tau-gap rows `n<=28` with direct tau checks `n<=16`,
  `special_n4`, `multiples_of_three_rows` `n<=27`; `failure_count=0`.
* `theorem62`: 33 rows `k=2..50`, `3` not dividing `k`; each row records
  support, normalized units, per-`x` `E_x`/gaps/branch/`rho`/`ell`/`R_tw`,
  argmins, exact `R_circ`/`R_tw`/`ell*`, largest admissible unit, defects and
  endpoint flags; `failure_count=0`.
* `nonlinear_scope`: radius-one unit-mask library rows `n=4..20`, `D_1(Q_n)`
  rows with recovered pins and witness recompositions, explicit rule-105
  counterexample; `failure_count=0`.
* `corrections_ledger`: five entries preserving historical Round-18 claims and
  recording old vs repaired wording and whether numerical values changed.

`manifest.json` contains SHA-256 of `data/results.json` and all owned source
files plus the test. `python3 -m experiments.round20_ca_repair.run_all` is
deterministic and finishes in ~3 s; reruns are byte-identical.
`python3 -m pytest -q tests/test_round20_ca_repair.py` runs lane-local exact
assertions only.

Bounded certificates certify finite facts only; all all-`n` statements are
the analytic proofs of §§2–3. No finite scan is promoted to an asymptotic
theorem.

---

## 5. Corrections ledger preserving historical Round-18 claims

Root Round-18 claims (`claims.tsv` entries `R18CC4-*`, `R18CMR-*`) are **not
edited by this lane**; they remain historical records. This lane and the
patched manuscript state the repaired wording. The mapping is:

| id | historical source | old wording (abbreviated) | repaired wording | numeric change? |
|---|---|---|---|---|
| C1 | R18CMR-05 / R18CC4-04 / manuscript §6.1 | `D_1(tau p)-D_1(p)=d_n-2j`; max gap `d_n-2`; matched gaps `|d_n-2j|` | `((-j) mod d_n)-j`; `0` at `j=0`, `d_n-2j` for `j>0`; max absolute gap `0` if `d_n<=2`, `d_n-2` if `d_n>=3`; matched gaps `0` at `j=0`, `|d_n-2j|` for `j>0` | no for `1<=j<d_n`; fixes `j=0`, `d_n=1,2` |
| C2 | R18CMR-03 / R18CC4-02 / manuscript §6.1 proof | "both are polynomials in `S`, hence commute, and the order recurrence gives the direct product" | commutativity alone insufficient; prove `<S> cap <P_n>={1}` via symmetry `rev(P_n^j)=P_n^j` and `(S+1)`-adic valuations | no |
| C3 | R18CC4-05 / manuscript §6.2 | "direct expansion of the fixed weight-7 product ... gives its support and radius" | full unit-decimation normalization to `x in [1,k-1]`; circular `rho=2k-x` with admissible largest unit `k-1`/`k-2`; sorted points/largest gap `max(2x,2k-3x)` (branch A) or `2x` (branch B), split at `2k/3`; `R_tw=floor((4k-g+1)/2)`; endpoint checks `k=2,4,5`; support expansion alone gives only `Lambda=3` | no; values and `ell*` unchanged |
| C4 | manuscript §6.1 scope | `D_1` presented without a nonlinear-layer scope distinction | `D_1` exact only for radius-one GF(2)-linear reversible layers; all-deterministic radius-one pins (n=5,7,8,10 equal `D_1`; n=7,10 exceed `rho`; n=11 open `[10,30]`), rule-105 depth-1 counterexample outside `G_n`, unrestricted-radius depth 1 trivial | new scope statement |
| C5 | R18CC4-05 / manuscript §6.2 defect wording | "additive defect is `n/4-1` or `n/4`" | for both `R_circ` and `R_tw`, with `R(p)=R(q)=1`: `R(pq)-R(p)-R(q)=k-1=n/4-1` (`8|n`) or `k=n/4` (`n=4 mod 8`); `ell*=2R+1` (`8|n`) or `2R` (`n=4 mod 8`) | no; wording made case-explicit |

---

## 6. Honest limits and open questions (`R20CAR-10`)

* All certificates are bounded (`k<=50`, `n<=44/28/16`, etc.); the all-`n`
  proofs are analytic. The `k<=50` rows cover the endpoint cases `k=2,4,5`
  and representative even/odd `k`, not all `k`.
* The order `d_n=ord(P_n)` has no closed form for odd `n`; this lane only
  computes exact orders within `n<=44` and cites/proves the recurrence for
  even factors as background.
* The all-deterministic radius-one depth for `Q_n` is open at `n=11` (`[10,30]`)
  and no all-`n` nonlinear no-shortening theorem is proved. The committed
  exact pins at `n=5,7,8,10` are not re-searched here; only their witness
  compositions are independently recomputed.
* The exact non-monomial `R_tw` maximum and general good-decimation set `D_n`
  remain open from Round 18 and are untouched here.
* No new primary-source, priority or novelty claim is made; primary
  provenance for the Rule-150 inverse is inherited from the committed
  Round-18 lanes as text, and all repaired statements are proved
  self-containedly.
