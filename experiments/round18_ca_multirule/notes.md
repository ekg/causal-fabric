# Round-18 Wave-13 lane `round18_ca_multirule` — multi-rule / additive CA reachability, duality word gaps and intrinsic Aff(Z_n) cost tradeoffs

Owner `round18-ca-multirule` · Round 18 · claim prefix **`R18CMR-`** · base
commit **`ea9e198`** · owned paths `experiments/round18_ca_multirule/**` and
`tests/test_round18_ca_multirule.py`.

```
python3 -m experiments.round18_ca_multirule.run_all        # ~6 s, 12/12 checks
python3 -m pytest -q tests/test_round18_ca_multirule.py    # exact assertions
```

All central arithmetic is exact: Python integers, GF(2) bit-mask cyclic
polynomials in `R_n = GF(2)[S]/(S^n-1) = GF(2)[S]/(S^n+1)`, extended Euclid
over `GF(2)[S]`, exact GF(2) Gaussian elimination and cut ranks, exact integer
enumeration and exact finite group BFS. **No floating point, no randomness, no
wall clock, no third-party import, no sibling-lane import** (static AST scan,
check `C12`). Bounded scans certify only their declared caps
(`data/results.json["conventions"]["caps"]`); every all-`n` statement is proved
analytically below. Status labels: **proved**, **proved (analytic) + certified
(bounded)**, **certified**, **conditional**, **open**.

Startup web activity before lane edits:
* `web_search` response ids **`my10xucurl72so`** (three queries on invertible
  linear CA over GF(2)[x]/(x^n-1), Rule-150 order/group, HSMR closed-form
  inverse) and **`my10xo5h08gz0o`** (minimum word length in Cayley graphs of
  unit groups, self-dual graph codes/cut rank, AUTOMATA 2023 context);
* `fetch_content` response ids **`my10xzmo8yyqta`** (HSMR2019 repository PDF,
  full text) and **`my10xxhdjppula`** (del Rey 2013 PDF, full text).

Sibling lanes are read only as committed text (`notes.md`, `claims.tsv`,
`data/results.json`), never imported or edited.

---

## 0. Position: what this lane adds

Committed Round-18 CA lanes established the Rule-150 matched-spectrum pair
(`R18CA-`, `R18CAB-`, `R18CAA-`, `R18CI2-`, `R18CP2-`), the s-window inverse
family, layout-invariant radius/support/streaming coordinates, and partial
multi-rule reachability (`R18CAG-09`: for `3|n` radius-one unit layers are
shifts; for `3` not dividing `n`, `tau`-invariance forbids mixed finite/infinite
matched pairs; layout-min depth table `n<=14`; full radius-one semigroup sizes
for `n<=13` in `R18CAB-03`). Open points included the exact unit-group
structure and word metric, the exact gap between matched partners, decimation
invariance of reachability, and whether layout minimization of radius and of
radius-one depth can be achieved simultaneously.

This lane supplies:

1. **All-`n` order recurrence and trivial intersection** (`R18CMR-02/03`):
   for `3` not dividing `n`, writing `n=2^A m` (`m` odd),
   `ord(P_{2^A})=2^{A-1}` and `ord(P_{2^A m})=2^A ord(P_m)` for `m>1`;
   `<S> cap <P_n>={1}`, so `G_n=<S,P_n> ~= Z_n x Z_d`, `|G_n|=n d_n`, and
   every reachable unit has a unique canonical form `S^s P_n^j`.
2. **Exact radius-one word metric** (`R18CMR-04`):
   `D1(S^s P_n^j)=j+min(s,n-s)`, `D1(P_n^j)=j`, `max D1=d_n-1+floor(n/2)`;
   verified against independent BFS for all reachable units `n<=16`.
3. **Duality and the exact word-length asymmetry** (`R18CMR-05/07`):
   `tau(S^sP^j)=S^sP^{-j}` fixes `S`, inverts `P`, preserves `G_n` and hence
   reachability (no mixed finite/infinite matched pair), but
   `D1(tau p)-D1(p)=d_n-2j` for `1<=j<d_n` (independent of the shift `s`),
   maximum gap `d_n-2` attained at `(P_n,Q_n)`. Every `(P_n^j,P_n^{-j})` is a
   matched complete-labeled-spectrum pair with word gap `|d_n-2j|`; for
   `n=2^A` this is `n/2-2` (extensive linear in `n`).
4. **Good decimation set `D_n`** (`R18CMR-06`): `D_n={m: phi_m(G_n)=G_n} =
   {m: phi_m(P_n) in G_n}`; proved `+-<2> subset D_n` for odd `n` and
   `{1,n-1} subset D_n` for even `n`; certified exact classification
   `D_n=+-<2>` (odd) and `D_n={1,n-1}` (even) for all `n<=44` with `3` not
   dividing `n`. Reachability is invariant under translations, `tau` and
   decimations in `D_n`, but **not** under all of `Aff(Z_n)`.
5. **Intrinsic `Aff(Z_n)` cost tradeoffs** (`R18CMR-08/09/10/12`): exact chain
   `R_tw <= R_circ <= R_circ_G <= D_circ` and `R_tw <= D_tw <= D_circ`
   (`D_tw` and `R_circ` incomparable); all-`n` proof that
   `R_circ(P_n)=R_tw(P_n)=1` and `R_circ(Q_n)=R_tw(Q_n)=floor((n-1)/3)`;
   reachable-layout range `R_circ_G` can strictly exceed `R_circ` (the
   radius-optimal layout can be unreachable), and radius-optimal and
   word-optimal reachable layouts can be disjoint (word penalty up to 18 in
   the `n<=16` census and 224 for `Q_19`; radius penalty up to 3).
6. **Full radius-one semigroup BFS** (`R18CMR-11`, `n<=16`, declared 7-generator
   library) and **matched-pair gap distributions** (`n<=16`), plus exhaustive
   lambda-profile equality certificates for selected matched pairs at `n=5,7`.

**Honest central limits.** All coordinates are static support/word invariants;
no causal complexity identification through `B(T)` is claimed. The all-`n`
classification `D_n=+-<2>` (odd) / `{1,n-1}` (even) is not proved; only
inclusions are proved and the equality is certified up to `n=44`, so the
`D_circ(Q_n)` formula and the intrinsic extensive gap for `n=2^A` are stated
conditionally. No nonlinear/partitioned matched pair is constructed and no
quantum, special-relativity, physical-spacetime or matrix-multiplication
(`omega>2`) claim is made.

---

## 1. Declared conventions (`R18CMR-01`)

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n-1) = GF(2)[S]/(S^n+1)`, `n>=2`; mask bit `e` is the coefficient of `S^e` |
| Rule 150 | `P_n = 1 + S + S^{-1}`; unit iff `3` does not divide `n` (HSMR2019 Theorem 4 / del Rey 2013 Proposition 1, re-proved via `1+S+S^2 | S^n+1` iff `3|n`) |
| radius-one unit masks | `{1,S,S^{-1}}` if `3|n`; `{1,S,S^{-1},P_n}` if `3` does not divide `n` (the 8 masks supported in `{0,1,n-1}` fail unit criteria for the five others: `0`, `1+S`, `1+S^{-1}`, `S+S^{-1}` have root `1`, and `P_n` is the only possible order-3 unit) |
| full-semigroup generator library | the **7 nonzero** masks supported in `{0,1,n-1}` (3 for `n=2`); declaring `0` as an extra generator only adds the absorbing element `0` |
| word metric `D1` | shortest word length in the radius-one unit masks; `D1(p)=infinity` when `p not in G_n` |
| `tau` | `tau(p)=rev(p^{-1})=(rev p)^{-1}` (duality involution); `rev(S)=S^{-1}`, `rev(P_n)=P_n` |
| `G_n` | subgroup of units generated by radius-one unit masks |
| `D_n` | good decimation set `{m in U_n : phi_m(P_n) in G_n} = {m : phi_m(G_n)=G_n}` |
| coordinates (unit `p` with reachable orbit) | `R_circ=min_{m in U_n} rho(phi_m p)`, `R_circ_G=min_{m: phi_m p in G_n} rho(phi_m p)`, `R_tw=min_m ell(m supp p)//2`, `D_circ=min_{m: phi_m p in G_n} D1(phi_m p)`, `D_tw=min_{m: phi_m p in G_n} j(phi_m p)` |
| chain | `R_tw <= R_circ <= R_circ_G <= D_circ`, `R_tw <= D_tw <= D_circ`; `D_tw` and `R_circ` are incomparable |
| `rho` / `Lambda` | `rho(p)=max_{e in supp p} min(e,n-e)`; `Lambda(p)=ceil((|supp p|-1)/2)=weight//2` |
| `ell` | number of cells of the shortest cyclic interval containing a support |
| degeneracies | `n=2: P_2=1`; `n=3: P_3=1+S+S^2` non-unit; `n=4: P_4=Q_4` self-inverse (`d_4=2`); `n=5: Q_5=phi_2^{-1}(P_5)` same `Aff` orbit; `3|n` shifts-only collapse |
| arithmetic | Python `int` bit masks, `math.gcd`, extended Euclid over `GF(2)[S]`, exact GF(2) cut ranks, exact integer enumeration/BFS |

The graph-tensor complete labeled boundary profile `B(T_p)` and the
duality/flat-spectrum route are inherited from committed siblings (`R18CA-03`,
`R18CAB-03`) as text; this lane independently certifies exact cut-rank equality
`lambda_p(A)=lambda_{tau(p)}(A)` on selected matched pairs.

---

## 2. Lemma A (order recurrence) and Lemma B (trivial intersection)

**Lemma A (`R18CMR-02`, proved, all `n>=4`, `3` not dividing `n`).** Write
`n=2^A m` with `m` odd. Then:
* if `m=1` (`n=2^A`): `ord(P_n)=2^{A-1}` (so `d_4=2, d_8=4, d_{16}=8,
  d_{32}=16, d_{64}=32`);
* if `m>1`: `ord(P_n)=2^A * ord(P_m)`; in particular `ord(P_n)` is odd for odd
  `n`, and `v_2(ord(P_n))=A` for even `n` with `m>1`.

*Proof.* In `GF(2)[S]`, `S^n+1=(S^m+1)^{2^A}`. Since `m` is odd, `S^m+1` is
squarefree, so `S^n+1=prod_i Q_i^{2^A}` with distinct irreducible `Q_i` and
`R_n ~= prod_i GF(2)[S]/(Q_i^{2^A})`. Let `zeta_i` be a root of `Q_i` in
`GF(2^{k_i})`; the `i`-th local ring is `GF(2^{k_i})[eps]/(eps^{2^A})` with
`S = zeta_i(1+eps)`.
* For `zeta=1` (`Q=S+1`): `P_n = 1 + eps^2/(1+eps) = 1+u` with
  `v_eps(u)=2`. Since `(1+u)^{2^t}=1+u^{2^t}` in characteristic two,
  `v_eps(P^{2^t}-1)=2^{t+1}`, so the local order is `2^{A-1}` (and `0` when
  `A=1`, i.e. `P_2=1`).
* For `zeta != 1`: `Pbar=1+zeta+zeta^{-1} != 0` because `zeta != 1` and
  `zeta^2+zeta+1 != 0` (`3` does not divide `m`). Let `r_i` be the odd order of
  `Pbar` in `GF(2^{k_i})^x`. Since `P_n-Pbar=(zeta+zeta^{-1})eps+O(eps^2)` and
  `zeta+zeta^{-1}=(zeta^2+1)/zeta != 0`, `P_n^{r_i}=1+c eps+...` with `c != 0`
  (`r_i` odd), so the local order is `r_i * 2^A`.
* The order in `R_n` is the lcm of the local orders. For `m>1`, there is at
  least one `zeta != 1` component and the `(S+1)`-component order `2^{A-1}`
  divides `2^A`, hence `ord(P_n)=2^A * lcm_{zeta != 1} r_i = 2^A * ord(P_m)`.
  For `m=1` only the `(S+1)`-component remains, giving `2^{A-1}`. `square`

Certified for all 28 values `4<=n<=44` with `3` not dividing `n`:
recurrence and parity checks all true (`order_intersection.rows`).

**Lemma B (`R18CMR-03`, proved, all `n>=4`, `3` not dividing `n`).**
`<S> cap <P_n> = {1}` and consequently `G_n=<S,P_n> ~= Z_n x Z_d` has size
`n d_n` and unique canonical forms `S^s P_n^j` (`0<=s<n`, `0<=j<d_n`). If `3|n`
then `G_n=<S>` of size `n` and every non-monomial unit is unreachable.

*Proof.* `P_n` is symmetric (`rev(P_n)=P_n`), hence so is every `P_n^j`. If
`P_n^j=S^s`, then `S^s=S^{-s}`, so `S^{2s}=1`. For odd `n` this forces `s=0`,
hence `P_n^j=1` and `d_n | j`. For even `n`, `s in {0,n/2}`; `s=0` again
gives `j=0`, so suppose `P_n^j=S^{n/2}`. Then `P_n^{2j}=1`, `0<=j<d_n`, hence
`j=d_n/2` (so `d_n` is even) and `v_2(j)=v_2(d_n)-1`.

Set `A=v_2(n)>=1`. In `GF(2)[S]`, `v_{S+1}(S^{n/2}+1)=2^{A-1}` (because
`S^{n/2}+1=(S^m+1)^{2^{A-1}}` and `S^m+1=(S+1)(1+S+...+S^{m-1})` with the
second factor equal to `1` at `S=1`). Also
`P_n+1=S^{-1}(S+1)^2`, so with `u=S^{-1}(S+1)^2` (`v_{S+1}(u)=2`) we get
`P_n=1+u`. Writing `j=2^t q` with `q` odd gives
`P_n^j=(1+u^{2^t})^q=1+q u^{2^t}+O(u^{2^{t+1}})`, so
`v_{S+1}(P_n^j+1)=2^{t+1}`. Equality `P_n^j=S^{n/2}` therefore requires
`2^{t+1}=2^{A-1}`, i.e. `t=A-2` (so `A>=2`).
* If `m>1`, Lemma A gives `v_2(d_n)=A`, hence
  `v_2(j)=v_2(d_n)-1=A-1`, contradicting `t=A-2`.
* If `m=1` (`n=2^A`), `d_n=2^{A-1}` and `j=2^{A-2}`. Then
  `P_n^j = 1+S^{-2^{A-2}}(S+1)^{2^{A-1}}`, while
  `S^{n/2}=1+(S+1)^{2^{A-1}}` (since `n/2=2^{A-1}`). Equality would force
  `(S^{-2^{A-2}}+1)(S+1)^{2^{A-1}} = 0 mod (S+1)^{2^A}`; but the left side has
  `(S+1)`-valuation `2^{A-2}+2^{A-1}=3*2^{A-2}<2^A`, so it is nonzero in
  `GF(2)[S]/(S+1)^{2^A}`, contradiction.

Thus `<S> cap <P_n>={1}`; commutativity and the finite orders give a direct
product and unique canonical forms. For `3|n`, `1+S+S^2` divides `S^n+1`, so
`P_n` is not a unit and every radius-one unit mask is a shift (`{(1+S),(1+S^{-1}),
(S+S^{-1})}` have root `1`; `P_n` is not a unit); products are shifts and
`|G_n|=n`. `square`

---

## 3. Exact radius-one word metric (`R18CMR-04`)

**Theorem.** For `n>=4`, `3` not dividing `n`, and `p=S^s P_n^j` in canonical
form (`0<=s<n`, `0<=j<d_n`):
```
D1(p) = j + min(s, n-s),      D1(P_n^j) = j,      D1(S^s)=min(s,n-s).
```
Hence `D1(p)>=rho(p)`, `max_{p in G_n} D1(p)=d_n-1+floor(n/2)`. For `3|n`,
`G_n=<S>` and `D1(S^s)=min(s,n-s)`.

*Proof.* Since `G_n` is abelian with trivial `<S> cap <P_n>` (Lemma B), the
canonical form is unique. Any word in `{S,S^{-1},P_n}` with `a` copies of
`P_n` and `b` copies of `S^{+-1}` evaluates to `S^{sigma} P_n^a` with
`sigma in Z_n` a signed sum of `b` ones. To equal `S^s P_n^j` we need
`a == j (mod d_n)` and `sigma == s (mod n)`. Since `0<=j<d_n` and `a>=0`,
`a>=j`; and `b >= min(s,n-s)=|s|_n` because any signed `b`-step walk on the
`n`-cycle ending at `s` needs at least `|s|_n` steps. Thus
`a+b >= j+min(s,n-s)`. The word `P_n^j` followed by `min(s,n-s)` copies of
`S` (or `S^{-1}`) attains it. The remaining claims are immediate; `D1>=rho` is
the triangle inequality for the circular metric (`rho(ab)<=rho(a)+rho(b)` and
each generator has `rho<=1`). `square`

Independent exact BFS over the unit radius-one generating set verifies the
formula for every reachable unit at all `n in [4,16]` (`word_metric.rows`,
`formula_ok`, `set_ok`, `formula_max_ok`, `D1_ge_rho` all true; 9 rows with `3`
not dividing `n` and 4 shift-only rows).

---

## 4. Duality and matched pairs with differing minimal words (`R18CMR-05/07`)

**Duality involution.** Let `rev` be the ring automorphism `S -> S^{-1}` and
`tau(p)=rev(p^{-1})=(rev p)^{-1}`. On `G_n` (`3` not dividing `n`),
```
tau(S^s P_n^j) = rev(S^{-s} P_n^{-j}) = S^s P_n^{-j},
```
because `rev(S^{-s})=S^s` and `rev(P_n)=P_n`. So `tau` is the automorphism
fixing `S` and inverting `P_n`; it preserves `G_n` and reachability (and is a
group involution since `rev` and inversion commute). For `3|n`, `tau` fixes
every shift `S^s`.

**Word gap theorem.** For `p=S^s P_n^j in G_n` with `1<=j<=d_n-1`:
```
D1(p) = j + min(s,n-s),   D1(tau p) = (d_n - j) + min(s,n-s),
D1(tau p) - D1(p) = d_n - 2j,
```
independent of the shift `s`. For `j=0` (`p` a shift) `tau(p)=p` and the gap
is `0`. The maximum absolute gap over all matched pairs in `G_n` is
`d_n - 2`, attained at `(P_n,Q_n)` and at `(S^sP_n,S^sQ_n)` for every `s`.
The radius-one word metric is therefore **not** `tau`-invariant; the asymmetry
is a generator-library effect (`P_n` is radius-one, `Q_n=P_n^{d_n-1}` is not).

**Matched complete-label spectrum.** For a unit `p`, the graph code
`C_p={(x,Px)}` has dual `C_p^perp=C_{(P^T)^{-1}}=C_{rev(p^{-1})}=C_{tau(p)}`;
the code-duality cut-rank identity `lambda_{C^perp}(A)=lambda_C(A)` and the
flat-spectrum lemma (inherited as committed text from `R18CA-03`/`R18CAB-03`)
give `B(T_p)=B(T_{tau(p)})` on all labeled cuts. In particular for
`1<=j<=d_n-1`, `P_n^j` is symmetric, `tau(P_n^j)=P_n^{-j}`, so
`T_{P_n^j}` and `T_{P_n^{-j}}` are matched; `D1(P_n^j)=j` and
`D1(P_n^{-j})=d_n-j`; the pair is distinct unless `j=d_n/2` (even `d_n`,
self-inverse tensor). For `n=2^A`, `d_n=n/2`, giving a fixed-layout word gap
`n/2-2` (extensive linear in `n`).

**Certificates.** Gap distributions for `n in {4,5,7,8,10,11,13,14,16}`
match the analytic set `{0} union {|d_n-2j|: 1<=j<d_n}` and `max gap = d_n-2`
(`matched_pairs.rows`). Exhaustive `lambda`-profile equality on all labeled
cuts for pairs `(P_n,P_n^{-1})` at `n=5` (1022 cuts) and `(P_7,P_7^{-1})`,
`(P_7^2,P_7^{-2})`, `(P_7^3,P_7^{-3})` at `n=7` (3*16382 cuts) gives 50168
cuts and 0 mismatches (`matched_pairs.lambda_certificates`). Non-symmetric
units: equality holds for `p` versus `tau(p)`, not for `p` versus `p^{-1}`;
the shift-independent gap formula above covers the general `p`.

---

## 5. Good decimation set `D_n` (`R18CMR-06`)

Define `D_n={m in U_n : phi_m(P_n) in G_n}`. Since `phi_m(S)=S^m in <S> subset
G_n`, `m in D_n` implies `phi_m(G_n) subset G_n`; as `phi_m` is a bijection of
the finite unit group, `phi_m(G_n)=G_n`. Conversely `phi_m(G_n)=G_n` forces
`phi_m(P_n) in G_n`, so
```
D_n = {m in U_n : phi_m(G_n) = G_n}.
```
**Proved inclusions.**
* For `m=2^a`: characteristic-two Frobenius gives
  `phi_{2^a}(P_n)=P_n^{2^a} in G_n`.
* For `m=-2^a`: `phi_{-2^a}=rev o phi_{2^a}`; `rev(P_n)=P_n` and
  `P_n^{2^a}=1+S^{2^a}+S^{-2^a}` is symmetric, so `phi_{-2^a}(P_n)=P_n^{2^a} in G_n`.
  Hence `+-<2> subset D_n` (for odd `n`; for even `n` only odd `m` are units).
* For even `n`: `phi_1(P_n)=P_n` and `phi_{n-1}(P_n)=rev(P_n)=P_n`, so
  `{1,n-1} subset D_n`.

**Certified exact classification (`n<=44`, `3` not dividing `n`).** Every
`n in [4,44]` with `3` not dividing `n` (28 rows) satisfies:
```
D_n = +-<2> mod n        (n odd),
D_n = {1, n-1}           (n even).
```
Image invariance `phi_m(G_n)=G_n iff m in D_n` is verified for every unit
`m` at all `n<=16` (56 checks, 0 failures). Reachability is invariant under
translations `p -> S^t p`, under `tau`, and under decimations in `D_n`, but
not under all of `Aff(Z_n)` (for even `n` only the two decimations `+-1`
preserve the group; for odd `n` the orbit `+-<2>` can be proper, e.g. `n=17`
has `|D_17|=8` of `|U_17|=16`).

**Open:** proving the converse inclusion (no accidental power relation
`phi_m(P_n)=P_n^j`) for all `n`. This is a genuine open point; the bounded
classification is never promoted to an all-`n` theorem.

---

## 6. Intrinsic `Aff(Z_n)` coordinates and the Rule-150 radius theorem (`R18CMR-08`)

For a unit `p` with at least one reachable decimation, the exact census
coordinates satisfy the chain
```
R_tw <= R_circ <= R_circ_G <= D_circ,        R_tw <= D_tw <= D_circ.
```
`D_tw` and `R_circ` are incomparable (census counts below).

*Proof.*
* `R_tw <= R_circ`: `R_tw=min_{m,t} rho(S^t phi_m p) <= min_m rho(phi_m p)`.
* `R_circ <= R_circ_G`: minimum over a subset of decimations.
* `R_circ_G <= D_circ`: for every reachable `x`, `D1(x)>=rho(x)` (Section 3),
  then take the minimum over reachable decimations.
* `D_tw <= D_circ`: `D1(S^sP^j)=j+min(s,n-s)>=j`.
* `R_tw <= D_tw`: let `x=phi_m(p)=S^sP^j` be any reachable decimation. The
  decimation orbit of `x` is the same as that of `p`, and translations are
  allowed in `R_tw`, so `R_tw(p)=R_tw(x) <= rho(P^j)`. In the Laurent ring
  before reduction, `P^j=(S^{-1}+1+S)^j` has support in `[-j,j]`; reducing
  modulo `S^n-1` can only decrease circular distance, hence `rho(P^j)<=j`.
  Taking the minimum over reachable `m` gives `R_tw(p)<=D_tw(p)`. `square`

**All-`n` Rule-150 radius theorem (proved).** For every `n>=4` with `3` not
dividing `n`:
```
R_circ(P_n) = R_tw(P_n) = 1,
R_circ(Q_n) = R_tw(Q_n) = floor((n-1)/3) =: k.
```
*Proof.* `P_n` has support `{0,1,n-1}`, `rho=1`, `ell=3`; non-monomial, and
`Lambda(P_n)=floor(3/2)=1`, so both coordinates are `1`.
For `Q_n=P_n^{-1}`, write `n=3k+r`, `r in {1,2}`. The inverse support is
`supp(Q_n)={e in [0,n-1] : e mod 3 in {0,r}}` (equivalently the HSMR2019
Theorem 4 / del Rey 2013 residue formula; re-derived here by checking
`P_n * sum_{a=-k}^{k} S^{3a}=1` modulo `S^n-1`). Its weight is `L=2k+1`.
Let `m=3^{-1} mod n` (`m=2k+1` if `r=1`, `m=k+1` if `r=2`). For `r=1`,
`e=3a` (`0<=a<=k`) maps under `phi_m` to `a in {0,...,k}`, and `e=3a+1`
(`0<=a<k`) maps to `a+m in {2k+1,...,3k} = {-k,...,-1} mod n`; for `r=2`,
`e=3a` (`0<=a<=k`) maps to `{0,...,k}` and `e=3a+2` (`0<=a<k`) maps to
`a+2(k+1) in {2k+2,...,3k+1} = {-k,...,-1} mod n`. In both cases
`phi_m(supp Q_n) = {-k,...,k} mod n`, a centered interval of `L=2k+1` cells.
Hence `rho(phi_m Q_n)=k`, so `R_circ(Q_n)<=k`; any decimation preserves weight
`L` and a ball of radius `r` contains at most `2r+1` cells, so
`rho(phi_{m'} Q_n)>=floor(L/2)=k` for every `m'`, giving `R_circ(Q_n)=k`.
Similarly every cyclic interval containing `L` points has at least `L` cells,
so `R_tw(Q_n)>=floor(L/2)=k`, while the displayed decimation attains
`ell=L`, `ell//2=k`; hence `R_tw(Q_n)=k`. `square`

Certified on 22 rows `n<=64` (`rule150_tables.radius_rows`, 0 failures).

---

## 7. Reachable-layout tradeoffs and `D_circ(Q_n)` (`R18CMR-09/12`)

For `Q_n=P_n^{-1}` and `m in U_n`, `phi_m(Q_n)=phi_m(P_n)^{-1}`; since `G_n`
is a subgroup, `phi_m(Q_n) in G_n` iff `phi_m(P_n) in G_n`, i.e. iff
`m in D_n`. Hence the reachable decimations of `Q_n` are exactly `D_n`.

**Conditional theorems (on the open classification `D_n`).**
* Even `n`, `D_n={1,n-1}` certified `n<=44`: `phi_{+-1}(Q_n)=Q_n`
  (`Q_n` symmetric), so
  `R_circ_G(Q_n)=rho(Q_n)=floor((n-1)/2)`,
  `D_circ(Q_n)=D_tw(Q_n)=D1(Q_n)=d_n-1`.
* Odd `n`, `D_n=+-<2>` certified `n<=43`: `phi_{2^a}(P_n)=P_n^{2^a}` and
  `phi_{-2^a}(P_n)=P_n^{2^a}`, so `phi_m(Q_n)=P_n^{-2^a}` with canonical
  `(s=0, j=(-2^a mod d_n))`. Therefore
  ```
  D_circ(Q_n) = D_tw(Q_n) = min_{a>=0} (-2^a mod d_n)
                            = d_n - max_{a>=0} (2^a mod d_n),
  R_circ_G(Q_n) = min_{a>=0} rho(P_n^{-2^a}),
  ```
  `D_tw=D_circ` because all reachable decimations of `Q_n` have `s=0`.
* For `n=2^A`, `d_n=n/2`, so `D_circ(Q_n)=n/2-1` while `D_circ(P_n)=1`:
  a linear-in-`n` intrinsic word-depth gap, conditional on
  `D_{2^A}={1,2^A-1}` (certified for `A<=5`, i.e. `n<=32`, and `n=64` in the
  `n<=44` cap covers `n=32`; the unconditional fixed-layout gap is `n/2-2`).

Certified `D_circ(Q_n)` formula: 28 rows `n<=44`, 0 failures
(`dcirc_formula.rows`), e.g. `n=7:3, n=8:3, n=10:5, n=11:15, n=13:5, n=14:13,
n=16:7, n=17:7, n=19:255`. The actual values are computed directly from
symmetric canonical forms without assuming `D_n`; the formulas are shown to
match.

**Q_n layout tradeoff table** (`rule150_tables.qn_rows`):

| `n` | `R_circ` | `R_tw` | `R_circ_G` | `D_circ` | `D_tw` | word penalty | radius penalty | common optimum |
|---|---|---|---|---|---|---|---|---|
| 4 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | yes (`n=4` degenerate) |
| 5 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | yes (`n=5` same `Aff` orbit) |
| 7 | 2 | 2 | 2 | 3 | 3 | 2 | 1 | **no** |
| 8 | 2 | 2 | 3 | 3 | 3 | 0 | 0 | yes (radius-optimal layout unreachable) |
| 10 | 3 | 3 | 4 | 5 | 5 | 0 | 0 | yes (radius-optimal layout unreachable) |
| 11 | 3 | 3 | 3 | 15 | 15 | 12 | 1 | **no** |
| 13 | 4 | 4 | 4 | 5 | 5 | 12 | 1 | **no** |
| 14 | 4 | 4 | 6 | 13 | 13 | 0 | 0 | yes (radius-optimal layout unreachable) |
| 16 | 5 | 5 | 7 | 7 | 7 | 0 | 0 | yes (radius-optimal layout unreachable) |
| 17 | 5 | 5 | 7 | 7 | 7 | 0 | 0 | yes (radius-optimal layout unreachable) |
| 19 | 6 | 6 | 6 | 255 | 255 | 224 | 3 | **no** |

"word penalty" is `min{D1 at reachable layouts with rho=R_circ_G} - D_circ`
(how much depth is wasted by insisting on minimal reachable radius); "radius
penalty" is `min{rho at reachable layouts with D1=D_circ} - R_circ_G`.
Unreachable radius-optimal layouts (`R_circ_G>R_circ`) at `n=8,10,14,16,17`
are a reachability obstruction, not an optimization artifact. Conflicts
(`common_optimum=no`) at `n=7,11,13,19` show that no single reachable layout
simultaneously minimizes radius and radius-one depth.

---

## 8. Unit-orbit census `n<=16` (`R18CMR-10`)

Exact enumeration of every nonzero mask (unit membership by extended Euclid)
and all `U_n` decimations for `n=4..16`:

| `n` | units | orbit-reachable | `R_circ_G>R_circ` | conflicts | max word pen. | max radius pen. | `D_circ>D_tw` |
|---|---|---|---|---|---|---|---|
| 4 | 8 | 8 | 0 | 0 | 0 | 0 | 6 |
| 5 | 15 | 15 | 0 | 0 | 0 | 0 | 12 |
| 6 | 24 | 6 | 0 | 0 | 0 | 0 | 5 |
| 7 | 49 | 49 | 0 | 9 | 3 | 1 | 42 |
| 8 | 128 | 48 | 2 | 0 | 0 | 0 | 42 |
| 9 | 189 | 9 | 0 | 0 | 0 | 0 | 8 |
| 10 | 480 | 90 | 2 | 0 | 0 | 0 | 81 |
| 11 | 1023 | 341 | 0 | 125 | 18 | 1 | 310 |
| 12 | 1536 | 12 | 0 | 0 | 0 | 0 | 11 |
| 13 | 4095 | 273 | 0 | 81 | 15 | 1 | 252 |
| 14 | 6272 | 392 | 45 | 9 | 6 | 2 | 364 |
| 15 | 10125 | 15 | 0 | 0 | 0 | 0 | 14 |
| 16 | 32768 | 352 | 54 | 0 | 0 | 0 | 330 |

Totals: 56,712 units; 1,610 with reachable orbit; chain violations 0 in all
thirteen rows. Witnesses: `n=7` conflict mask `28=0b11100` (`R_circ_G=2`,
`D_circ=3`, arg-`rho` `{3,4}` vs arg-`D1` `{2,5}`, word penalty 3, radius
penalty 1); `n=11` max word penalty mask `505=0b111111001` (`R_circ_G=4`,
`D_circ=7`, penalty 18; arg-`rho` layouts have `D1 in {25,28}`), conflict mask
`42=0b101010`; `n=13` max word penalty mask `2044=0b11111111100` (penalty
15), conflict mask `42`; `n=14` mask `336` (penalty 6, radius penalty 2),
unreachable-radius witness `107` (`R_circ=5`, `R_circ_G=6`); `n=8` witness
`109` (`R_circ=2`, `R_circ_G=3`); `n=10` witness `731`; `n=16` witness `112`
(`R_circ=4`, `R_circ_G=6`).

`D_tw` versus `R_circ` is genuinely incomparable (counts in
`intrinsic_census.rows[*].dtw_vs_rcirc`): e.g. at `n=7` there are 24 units with
`D_tw<R_circ` and 3 with `D_tw>R_circ`; at `n=11` there are 110 and 170
respectively; at `n=8` there are 38 and 2. No conflict or penalty occurs at
`n=4,5,6,9,12,15` (small or `3|n` shift-only rows).

**Honest negative.** The layout invariant `D_circ` is not bounded by
`R_circ`; it is bounded below by `R_circ_G` (and `R_circ`), and the boundary
twist coordinate `D_tw` can be strictly smaller (`D_circ>D_tw` in the last
column), but `D_tw` can also exceed `R_circ`. There is no single scalar layout
optimization that simultaneously minimizes all coordinates.

---

## 9. Full radius-one multiplicative semigroup BFS (`R18CMR-11`)

BFS in the multiplicative semigroup generated by the 7 nonzero masks supported
in `{0,1,n-1}` (3 masks for `n=2`), exact integer arithmetic:

| `n` | semigroup size | max word | zero reachable | unit reachable / `|G_n|` |
|---|---|---|---|---|
| 2 | 4 | 2 | yes | 2/2 |
| 3 | 8 | 2 | yes | 3/3 |
| 4 | 16 | 3 | yes | 8/8 |
| 5 | 30 | 4 | no | 15/15 |
| 6 | 40 | 4 | yes | 6/6 |
| 7 | 98 | 9 | no | 49/49 |
| 8 | 112 | 7 | yes | 32/32 |
| 9 | 198 | 11 | no | 9/9 |
| 10 | 240 | 10 | no | 60/60 |
| 11 | 682 | 35 | no | 341/341 |
| 12 | 292 | 9 | yes | 12/12 |
| 13 | 1092 | 26 | no | 273/273 |
| 14 | 784 | 20 | no | 196/196 |
| 15 | 1140 | 22 | no | 15/15 |
| 16 | 880 | 16 | yes | 128/128 |

A product equal to a unit forces every factor to be a unit, so the unit part
of the full semigroup equals `G_n` (verified 0 failures). Sizes and max word
lengths for `n<=13` match the committed `R18CAB-03` table exactly under the same 7-generator
library (definitional dependence on the generator library is recorded
below). Including `0` as an eighth generator
only adds the absorbing element `0` (word length 1); the column "zero reachable"
records whether `0` is already a product of nonzero radius-one masks (`n in
{2,3,4,6,8,12,16}`).

---

## 10. Bounded exact certificates and reproducible checks

Runner `python3 -m experiments.round18_ca_multirule.run_all` executes 12 checks
(all `true`): `C01` conventions/caps/sources; `C02` order recurrence and
trivial intersection (28 rows `n<=44`); `C03` word metric BFS (13 rows
`n=4..16`); `C04` good decimations (28 rows `n<=44`, 56 image-invariance
checks `n<=16`); `C05` full semigroup (15 rows `n=2..16`); `C06` matched-pair
gaps (9 rows) plus exhaustive lambda equality (4 pairs, 50,168 cuts, 0
mismatches); `C07` Rule-150 radius rows (22 rows `n<=64`); `C08` `D_circ(Q_n)`
formula rows (28 rows `n<=44`, conditional); `C09` unit-orbit census (13 rows
`n=4..16`, 56,712 units, chain violations 0); `C10` `Q_n` layout table (11 rows
`n<=19`, conflicts and unreachable radius-optimal layouts present); `C11`
obstruction register; `C12` AST discipline scan (0 float literals, no
forbidden/sibling imports).

Declared caps (`data/results.json["conventions"]["caps"]`): order/intersection
`n<=44`; word-metric BFS `n<=16`; good-decimation `n<=44`; full semigroup
`n<=16`; matched-pair gaps `n in {4,5,7,8,10,11,13,14,16}`; lambda exhaustive
`n in {5,7}`; unit census `n<=16`; Rule-150 radius rows 22 values `n<=64`;
`D_circ` rows `n<=44`; `Q_n` layout table 11 values `n<=19`. Runner runtime
about 6 seconds (well under 120 s).

---

## 11. Obstruction, honest-negative and open register (`R18CMR-14`)

Machine-readable in `data/results.json["obstructions"]`.

* **O1 (proved no-go).** `tau(S^sP^j)=S^sP^{-j}` preserves `G_n` and
  reachability; no matched pair has mixed finite/infinite `D1` (both finite or
  both infinite).
* **O2 (proved negative).** The radius-one word metric is not `tau`-invariant:
  `D1(tau p)-D1(p)=d_n-2j`, maximum `d_n-2` at `(P_n,Q_n)`.
* **O3 (proved no-go, `3|n`).** Every radius-one unit mask is a shift,
  `G_n=<S>`, and every non-monomial unit has `D1=infinity` in every decimation.
* **O4 (proved obstruction).** Reachability is not `Aff(Z_n)`-invariant:
  only translations, `tau`, and decimations in `D_n` preserve `G_n`; for even
  `n`, `D_n={1,n-1}` (certified `n<=44`) leaves radius-optimal layouts
  unreachable (`R_circ_G>R_circ` at `n=8,10,14,16` in the census and at
  `n=8,10,14,16,17` in the `Q_n` table).
* **O5 (proved negative, layout conflict).** Radius-optimal and word-optimal
  reachable layouts can be disjoint: census conflicts at `n=7,11,13,14`;
  `Q_n` conflicts at `n=7,11,13,19` with word penalty `2,12,12,224` and
  radius penalty `1,1,1,3`; max census word penalty 18 at `n=11`.
* **O6 (proved chain + incomparability).** `R_tw <= R_circ <= R_circ_G <=
  D_circ` and `R_tw <= D_tw <= D_circ`; `D_tw` and `R_circ` are incomparable
  (both inequalities occur at `n=7,8,10,11`).
* **O7 (honest degeneracies).** `n=2` (`P_2=1`), `n=3` (`P_3` non-unit),
  `n=4` (`P_4=Q_4` self-inverse, 0 distinct matched pairs), `n=5` (`Q_5` a
  decimation of `P_5`, intrinsic values tie at 1), `3|n` (`n=6,9,12,15` no
  conflict/penalty in census).
* **O8 (scope warning / non-claims).** All intrinsic coordinates are static
  support/word invariants; no identification with causal complexity through
  `B(T)` is claimed; no nonlinear/partitioned matched pair is constructed; no
  quantum, special-relativity, physical-spacetime, biological/agency or
  matrix-multiplication (`omega>2`) claim is made.

**Open questions.** (1) all-`n` proof of `D_n=+-<2>` (odd) and
`D_n={1,n-1}` (even); (2) closed form for `ord(P_n)` (odd `n`); (3)
unconditional `D_circ(Q_n)` and `R_circ_G(Q_n)`; (4) asymptotic growth of the
maximum layout word/radius penalties; (5) whether the fixed-layout word gap
`d_n-2` is the largest achievable among intrinsic coordinates on the same
pair; (6) nonlinear/partitioned multi-rule reachability and a layout-invariant
causal separation theorem.

---

## 12. Sources and primary provenance

Startup `web_search` response ids: `my10xucurl72so`, `my10xo5h08gz0o`.
Primary `fetch_content` response ids: `my10xzmo8yyqta` (HSMR2019 repository
PDF full text), `my10xxhdjppula` (del Rey 2013 PDF full text).

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, *A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule*,
  Applied Mathematics and Computation 357 (2019) 23-34, DOI
  `10.1016/j.amc.2019.03.060`, fetched full text
  `https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf`.
  Theorem 1 gives the general `(2R+1)`-cyclic inverse dipolynomial; Theorem 4
  gives `Q_n=D_k(x^3)` for Rule 150 when `(n,3)=1`; Theorem 2 gives the
  explicit inverse sum. Quote hashes: Theorem 4
  `0a2e6c45932cee993f6eaf2b7f7582176546e58e992c048cf2ebb66ad7db1c46`,
  abstract
  `6787147f993ddc9dca42927a863f8a4ef238199d59d009452aa159892858a9fb`.
  Caveats: repository PDF copy; Section 5.1 has an apparent `n=0 mod 3` typo
  versus the abstract and Theorem 4; no novelty is claimed for the inverse
  formula or the reversibility criterion.
* **DELREY2013** — A. Martín del Rey, *A Note on the Reversibility Of
  Elementary Cellular Automaton 150 With Periodic Boundary Conditions*,
  Romanian J. Inform. Sci. Technol. 16(4) (2013) 365-372, no DOI recorded in the
  fetched PDF, `https://www.romjist.ro/content/pdf/08-amdelrey.pdf`.
  Proposition 1: ECA(150) reversible iff `n != 0 mod 3`; quote hash
  `60df4446b0637bd99ab3cde3707ade50cc72ef36a705274b9809ba88598b6932`.
  Used as background confirmation only.
* **Committed sibling text** (read-only, never imported): `R18CA-03` (graph
  codes, flat spectrum, duality), `R18CAB-03` (full radius-one semigroup BFS
  `N<=13`, Model K bridge formulas), `R18CAA-02/04` (s-window inverse,
  intrinsic radius), `R18CI2-01/05` (`R_circ` versus `R_tw`), `R18CAG-03/09`
  (`tau` duality, multi-rule radius-one reachability no-go, layout-min depth
  table). Our definitions and results are stated self-containedly; the full
  complete-profile matching steps rely on the committed flat-spectrum lemma,
  while cut-rank equality is independently certified here.

---

## 13. Residual risks and honest caveats

1. **All-`n` `D_n` classification open.** `D_n=+-<2>` (odd) and
   `D_n={1,n-1}` (even) are proved only as inclusions and certified up to
   `n=44`. Consequently `D_circ(Q_n)` formula (R18CMR-12) and the intrinsic
   extensive gap for `n=2^A` (`D_circ(Q)=n/2-1` vs `1`) are **conditional**;
   the unconditional fixed-layout gap is `d_n-2`.
2. **Odd-`n` order.** `ord(P_n)` for odd `n` has no closed form in this lane;
   `d_n` enters the gap `d_n-2` and the odd-`n` `D_circ(Q_n)` formula as an
   exact computed quantity (capped at `n<=44`).
3. **Complete-profile matching.** The step `B(T_p)=B(T_{tau(p)})` uses the
   code-duality and flat-spectrum lemma from committed sibling text; this lane
   independently certifies `lambda_p(A)=lambda_{tau(p)}(A)` exhaustively only
   for selected pairs at `n=5,7` (50,168 cuts), not the full Gram spectrum.
4. **Static coordinates only.** `R_circ`, `R_circ_G`, `D_circ`, `R_tw`,
   `D_tw` are support/word invariants. No `B`-factorizable or static-to-causal
   bridge is proved; no causal complexity claim is made. The layout conflicts
   are cost-coordinate conflicts, not physical/geometric-price separations.
5. **Generator-library dependence.** `D1`, `G_n`, `D_n`, `D_circ`, `D_tw` all
   depend on the declared radius-one library `{1,S,S^{-1},P_n}` (and
   `{1,S,S^{-1}}` when `3|n`). Admitting `Q_n` as an extra zero-cost generator
   would erase the duality word gap; the lane fixes the library explicitly.
6. **Bounds and scope.** All census/BFS/lambda results are bounded by the
   declared caps and are not asymptotic theorems; the only all-`n` statements
   are R18CMR-02/03/04/05/08 (analytically proved) plus conditional R18CMR-09
   formulas. No nonlinear, partitioned, higher-dimensional, product-ring,
   quantum, special-relativity or matrix-multiplication claims are made.
