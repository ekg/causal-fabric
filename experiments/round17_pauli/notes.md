# Round-17 Wave-9 lane `round17_pauli` — the Pauli twist and tri-colored subrank

Owner: `round17-pauli` · round 17 · claim prefix `R17PAULI-` ·
directory `experiments/round17_pauli/` · test file
`tests/test_round17_pauli.py`.

Commands:

```bash
python3 -m experiments.round17_pauli.run_all
python3 -m pytest -q tests/test_round17_pauli.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, GF(2)
linear algebra on bit masks, and integer Hadamard matrices. There is **no
floating point, no randomness, no wall clock and no sibling-lane import** in
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded finite searches certify finite statements only; no bounded
computation is promoted to an unbounded or asymptotic claim.

**Startup web-search verification.** `web_search` and `fetch_content` were
executed before any lane file was edited. Search response ids:
`my0ohy9nwp721m`, `my0ohvopigk4or`, `my0olh329epq5w`, `my0olen446t9yn`,
`my0ols2faf1rj3`, `my0olxw38drifn`, `my0om9ert5dlg6`, `my0oph7dc9fzob`.
Fetch response ids: `my0oi73qumoq2a`, `my0oi6umwjayjh`, `my0oi6ybnxq853`,
`my0ol1mon1tv61`, `my0ol4t2uq8iwk`, `my0olzoggsrt0d`, `my0ombplpt06ss`,
`my0ombjm8qo9sn`, `my0omgtk3sbzmm`, `my0oqfs87s25em`, `my0oqfg4xu1m56`,
`my0oqfmajm73ms`, `my0opbt69akv78`, `my0oyar7h47zqd`, `my0oydbtlh51lg`. Exact versions, URLs and theorem numbers
are in Section 9.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem or prior-lane certificate
recomputed here with exact arithmetic and cited version), **conjectural/open**.
No priority over Kleinberg, Kleinberg–Sawin–Speyer, Pebody, Croot–Lev–Pach,
Ellenberg–Gijswijt, Blasiak et al., Strassen, CVZ or the cited 2026 preprints
is claimed. Committed sibling lanes are read as text only and never imported.

---

## 0. Short verdict

1. **The Pauli twist is invisible to monomial/diagonal/tri-colored box
   restrictions.** For any selected support subset with injective first-party
   projection — in particular every diagonal matching and every tri-colored
   matching — the local diagonal map on party 0 sending
   `|a_i> -> |a_i> / alpha(a_i,b_i)` removes every phase `alpha(a_i,b_i)`.
   Since the support `(a,b,a+b,a+b)` is identical, `T_trivial` and `T_pauli`
   have the same maximum box-diagonal size `tau(2n)` at every tensor power
   `n`, hence the same monomial subrank lower bounds and the same
   tri-colored combinatorial upper obstruction.
2. **Exact asymptotic monomial subrank.** A coordinate box diagonal matching
   of `T^{⊗n}` is exactly a tri-colored sum-free set in
   `G_n = (F_2^2)^n ≅ F_2^{2n}`. Applying Kleinberg's upper bound
   `6 C(m,⌊m/3⌋)` and lower bound
   `C(m,⌊m/3⌋) 2^{-√(16m/3)}` (arXiv:1605.08416v1, Theorem 1 and Section 3)
   with `m = 2n` gives
   `tau(2n)^{1/n} → 2^{2 H_2(1/3)} = 9 / 2^{4/3} = 3.571652...`
   for **both** tensors. Thus the asymptotic monomial/box subrank is exactly
   `2^{2H_2(1/3)}`, and
   `Q~(T_trivial), Q~(T_pauli) ∈ [2^{2H_2(1/3)}, 4]`,
   sharpening the committed `[√6,4]`. The upper bound `4` is the elementary
   singleton flattening-rank bound (also gauge/support/singleton-quantum
   value `4`). Exact `Q~` inside `[3.571652...,4]` and equality of the two
   values remain **open**.
3. **Exact sign-gauge scope.** On the full supports the diagonal gauge span
   `{f(a)+g(b)+s(a+b)}` has exact `F_2` rank `8` (`n=1`) and `42` (`n=2`);
   `q_pauli` is **not** in it (`q_alt` is). For a matching of size `r` the
   gauge rank is `r` and every sign pattern is removable. For the nine
   `2×2` rectangles in `F_2^2`, gauge rank is `4` when the four `a+b` labels
   are distinct and `3` when `d=d'` (two labels); only the diagonal rectangle
   `d=d'=(1,1)` has odd Pauli holonomy `1` and is non-gaugeable (1 of 9),
   while `q_alt` is gaugeable on all nine.
4. **Exact finite checks.** Exhaustive enumeration of all `16^4 = 65536`
   coordinate boxes at `n=1` gives maximum box diagonal `2` for both tensors
   (64 distinct matching sets: 16 of size 1, 48 of size 2). A bounded
   symmetry-exhaustive DFS at `n=2` (cap `2·10^6`, `15470` nodes, cap not hit)
   proves normalized solutions `672` at `r=6` and `0` at `r=7`, so the `n=2`
   maximum is `6` for both tensors, with explicit certified `<6>_4` boxes
   using party-0 sign scaling.
5. **The twist is visible to coherent invariants.** Exact partial transpose
   of `rho_{01}` has rank `4` and characteristic polynomial
   `λ^12(λ-4)^4` for `T_trivial` and `T_alternating`, but rank `16` and a
   distinct integral characteristic polynomial for `T_pauli`. Both tensors
   are balanced, have identical complete 14-cut flat profiles
   `[4,4,16,4,16,4,4]`, exact tensor rank = border rank = `16`, and exact
   asymptotic rank `R~ = 16`. The twisted algebra is `C^4` for `q_alt`
   (coboundary) and `M_2(C)` for `q_pauli`; integer Fourier transform has
   support `16` vs `64`. By the 1-uniform rigidity lemma, `T_trivial` and
   `T_pauli` are not LU-equivalent, not GL-equivalent and
   restriction-incomparable in both directions. Naming caveat preserved:
   `T_alternating` is LU-equivalent to `T_trivial` and its algebra is `C^4`,
   not `M_2(C)`.
6. **Spectral-point / geometric-price verdict.** Every constructive class-K
   spectral point evaluated here (gauge/flattening ranks, support
   functionals, singleton quantum functionals, asymptotic slice rank `4`,
   laminar upper quantum functionals) takes equal values on the two tensors;
   every spectral point factoring through the 14 labelled cut profiles is
   blind. Both have identical intervals `[2^{2H_2(1/3)},4]` for `Q~` and
   `R~=16`; under the committed Round-16 Euclidean price convention
   `H(T;x)=W(S) log2 F_S(T)`, any class-K choice of `F_S` gives equal
   prices. No unconditional spectral-point or geometric-price separator is
   obtained; exotic ALP26 spectral points have no explicit values here.

---

## 1. Definitions, fields, hypotheses, caps

- `G = F_2^2` with elements `0,1,2,3` and addition XOR. Element `x` has bits
  `(x_1,x_2)=((x>>1)&1, x&1)`. On `G_n = G^n`, a tuple
  `(x_0,...,x_{n-1})` is encoded by `Σ_j x_j 4^j` (copy 0 in the least
  significant two bits). Thus party labels run over `0..4^n-1`.
- Tensors:
  `T_trivial = Σ_{a,b∈G} |a,b,a+b,a+b>`,
  `T_pauli = Σ_{a,b∈G} (-1)^{a_1 b_2}|a,b,a+b,a+b>`,
  `T_alt = Σ_{a,b∈G} (-1)^{a_1 b_2 + a_2 b_1}|a,b,a+b,a+b>`.
  All have support `S={(a,b,a+b,a+b)}` of size 16. Tensor powers:
  `T_kind^{⊗ n}` has support `{(A,B,A^B,A^B) : A,B∈G_n}` of size `16^n`, and
  `T_pauli^{⊗ n}` coefficient `(-1)^{Σ_j a_{j,1} b_{j,2}}` where
  `a_j=(a_{j,1},a_{j,2})`.
- **Restriction:** `S <= T` iff `S = (A_0⊗A_1⊗A_2⊗A_3)T` for linear maps
  `A_i`. `<r>_4 = Σ_{j=1}^r e_j^{⊗4}` with local dimension `r`.
  `Q(T)=max{r : <r>_4 <= T}`; `Q~(T)=lim_n Q(T^{⊗n})^{1/n}` (exists by
  supermultiplicativity/Fekete); `R(T)=min{r: T <= <r>_4}`;
  `R~(T)=lim_n R(T^{⊗n})^{1/n}` (CVZ arXiv:1709.07851v3 Section 1.1).
- **Coordinate box diagonal matching:** subsets `A,B,C,D` of the local label
  set such that the support terms inside `A×B×C×D` are exactly `r` terms with
  all four projections of size `r` (a matching). Signs are removed by local
  diagonal scaling; this gives `<r>_4 <= T` over `Q`/`C`.
- **Fields:** exact certificates over `Q` (integers and `Fraction`), GF(2)
  arithmetic and bit masks; asymptotic spectral/subrank/slice-rank statements
  over `C` via cited theorem statements. No float is used anywhere.
- **Caps** (`results.json.parameters.caps`): `n=1` coordinate boxes
  enumerated `65536`; `n=2` tri-colored DFS node cap `2·10^6` (used `15470`,
  not hit); `512` bit assignments enumerated for normalized ±1 cocycles;
  `4096` triples at `n=2` for the cocycle identity; `9` rectangles; `96`
  support-preserving local permutation tuples. Bounded checks certify finite
  facts only.

---

## 2. Tensor powers, sign tables, cocycle identity

Exact support and coefficient distributions:

| tensor | support | coefficients |
|---|---|---|
| `T_trivial` | 16 | `+1` on 16 |
| `T_pauli` | 16 | `+1` on 12, `-1` on 4 |
| `T_trivial^{⊗2}` | 256 | `+1` on 256 |
| `T_pauli^{⊗2}` | 256 | `+1` on 160, `-1` on 96 |

The sign table `q(a,b)=a_1 b_2` on `n=1` has 4 ones; its `n=2` block-sum
table has 96 ones. Exact cocycle identity
`q_n(A,B)+q_n(A^B,C)=q_n(B,C)+q_n(A,B^C) mod 2` was verified on all `64`
(`n=1`) and `4096` (`n=2`) triples with 0 violations for trivial, Pauli and
alternating tables. For `q_alt(a,b)=a_1b_2+a_2b_1`, setting
`f(a)=(-1)^{a_1 a_2}` gives
`f(a)f(b)f(a+b)=(-1)^{a_1 a_2+b_1 b_2+(a_1+b_1)(a_2+b_2)}=(-1)^{a_1 b_2+a_2 b_1}`,
so `q_alt` is the nonzero `F_2` coboundary `δf` (`f(0)=0`). The tensor-power
formula was also checked against explicit tensor products with label
`x_1 + 4 x_2`.

---

## 3. Sign-gauge theorem and its exact scope

### 3.1 Matching sign cancellation (proved)

Let `S = {(a_i,b_i,a_i+b_i,a_i+b_i)}_{i=1}^r` be support terms with distinct
first-party labels `a_i` (distinctness of `c_i=a_i+b_i` is not needed on party 0, unlike D-leg rescaling). The party-0 diagonal map, extended by 1 on unselected coordinates,
`D_0 = diag(α(a_i,b_i)^{-1} on coordinate a_i, 1 elsewhere)` is invertible
over `Q` (entries `±1` here) and multiplies the `i`-th coefficient
`α(a_i,b_i)` to `1`; all other parties are left alone. If the box has no
other support terms (as for a coordinate diagonal matching or a tri-colored
matching), the restricted tensor is exactly `<r>_4`. The map is invertible,
so the restriction is exact.

Consequences:

- `T_trivial` and `T_pauli` have identical sets of valid coordinate box
  diagonal matchings at every `n`; the phase `(-1)^{a_1b_2}` cannot lower or
  raise the maximum box diagonal size `tau(2n)`.
- The same applies to any matching with repeated labels on other parties, as
  long as the first-party projection is injective. If instead the first-party
  projection is not injective, the gauge constraints are the exact linear
  system below.

### 3.2 General diagonal gauge and the cycle obstruction

Local diagonal signs on parties 0,1 and on the common label of parties 2,3
multiply the coefficient at `(a,b)` by `(-1)^{f(a)+g(b)+s(a+b)}`. On a
selected support subset `S`, the set of achievable sign patterns is the
`F_2` span of the vectors `f(a)`, `g(b)`, `s(a+b)` restricted to `S`. Exact
computation gives:

- Full `n=1` support (`16` edges): gauge rank `8`; `q_pauli` **not** in the
  span; `q_alt` in the span.
- Full `n=2` support (`256` edges): gauge rank `42`; `q_pauli` **not** in
  the span; `q_alt` in the span.
- Matching of size `r` (`r=2` at `n=1`, `r=6` at `n=2`): gauge rank `r` and
  `q_pauli` in the span.
- All nine `2×2` rectangles `(0,0),(0,d'),(d,0),(d,d')` with `d,d'∈{1,2,3}`:
  when the four `a+b` labels are distinct (`d≠d'`), gauge rank `4` (the
  `s`-variables alone are independent) and `q_pauli` is always gaugeable.
  When `d=d'`, the three coordinate label sets each have size `2`, gauge
  rank is `3`, and the holonomy is
  `Σ_{rectangle} q_pauli = d_1 d_2 mod 2`; it is `1` exactly for
  `d=d'=(1,1)` (1 of 9 rectangles), which is the unique non-gaugeable
  rectangle. For `q_alt` the holonomy is `d_1d_2+d_2d_1=0`, and all 9
  rectangles are gaugeable.

The rank-`8`/`42` full-support values agree with the counting formula
`rank = 3N - (2n+2)` for `N=4^n` (`n=1: 12-4=8`, `n=2: 48-6=42`), where the
kernel consists of affine homomorphisms `f=g=s` (with constants satisfying
the obvious relation). The obstruction is therefore genuinely a cycle/holonomy
obstruction; it does not affect a matching, whose incidence hypergraph is a
single matching and whose gauge rank is full.

---

## 4. Tri-colored sum-free sets and the sharp monomial constant

### 4.1 Exact correspondence

By Definition 1 of Kleinberg (arXiv:1605.08416v1), a tri-colored sum-free set
in an abelian group `H` is a collection of ordered triples
`{(a_i,b_i,c_i)}_{i=1}^m⊂H^3` such that `a_i+b_j+c_k=0` holds iff
`i=j=k`. Take `H=G_n=F_2^{2n}`. Since `x+x=0`, `c_i=a_i+b_i` and the
condition is: `a_i+b_j=c_k` iff `i=j=k`.

Given a tri-colored sum-free set of size `m` in `G_n`, the box
`A={a_i}`, `B={b_i}`, `C=D={c_i}` has inside support terms exactly
`(a_i,b_i,c_i,c_i)` for `i=1..m`: any other inside term would give
`a_i+b_j=c_k` with not all indices equal. Conversely, a coordinate box
diagonal matching of size `r` gives triples with `a_i+b_i=c_i`, distinct
projections and no cross relation `a_i+b_j=c_k` except `i=j=k`, i.e. a
tri-colored sum-free set. Thus the maximum box-diagonal size of `T^{⊗n}`
equals the maximum size `tau(2n)` of a tri-colored sum-free set in
`F_2^{2n}`, independent of the phase. By Section 3.1 the same `tau(2n)` is
achieved as a restriction `<tau(2n)>_4 <= T_kind^{⊗n}` for **both**
`T_trivial` and `T_pauli`.

### 4.2 Kleinberg's theorem applied at dimension `m=2n`

Kleinberg (`arXiv:1605.08416v1`, 26 May 2016) proves:

- Definition 1: tri-colored sum-free sets; Definition 2: perfectly matched
  sequences.
- Theorem 1: the target set of any perfectly matched sequence in `F_p^n` has
  at most `3 dim L_{n,d}` elements, `d=⌊(p-1)n/3⌋`. For `p=2`,
  `dim L_{m,⌊m/3⌋}=Σ_{k≤⌊m/3⌋} C(m,k) < 2 C(m,⌊m/3⌋)`, hence
  `tau(m) ≤ 6 C(m,⌊m/3⌋)`.
- Section 3 (lower bound via Fu–Kleinberg/Coppersmith–Winograd/Elkin): there
  exist tri-colored sum-free sets in `F_2^m` of size
  `> C(m,⌊m/3⌋) · 2^{-√(16m/3)}` for all sufficiently large `m`.

Set `m=2n`:
`C(2n,⌊2n/3⌋) · 2^{-√(32n/3)} < tau(2n) ≤ 6 C(2n,⌊2n/3⌋)`.
By the standard binomial asymptotic
`C(2n,⌊2n/3⌋)^{1/n} → 2^{2 H_2(1/3)}` (where
`H_2(1/3)=log_2 3 - 2/3`), and the subexponential factor
`2^{-√(32n/3)/n} → 1` and `6^{1/n}→1`, we obtain

```
lim_n tau(2n)^{1/n} = 2^{2 H_2(1/3)} = 9 / 2^{4/3} = (729/16)^{1/3} = 3.571652...
```

This is the exact asymptotic monomial/box subrank for both tensors. Since
`Q(T_kind^{⊗n}) ≥ tau(2n)`, supermultiplicativity gives

```
Q~(T_trivial) ≥ 2^{2H_2(1/3)},   Q~(T_pauli) ≥ 2^{2H_2(1/3)}.
```

### 4.3 Exact arithmetic certificates and upper bound `4`

Exact integer certificates in `results.json tri_colored_subrank.constant`:

- `(2^{2H_2(1/3)})^3 = 729/16`.
- `16·3571652^3 = 728999775321797116928 < 729·1000000^3 = 729000000000000000000 < 16·3571653^3`,
  so `3571652/1000000 < 2^{2H_2(1/3)} < 3571653/1000000`.
- `729^2 = 531441 > 216·16^2 = 55296`, i.e. `(2^{2H_2(1/3)})^6 > 6^3`, so
  the constant is strictly above `√6` (hence strictly sharpens the committed
  `[√6,4]`).
- `729 < 16·64 = 1024`, so the constant is strictly below `4`.
- Binomial diagnostics `n=1..12` satisfy the exact integer inequality
  `16^n C(2n,⌊2n/3⌋)^3 < 729^n`; finite values are below the limit and are
  not used as asymptotic evidence.

For the upper bound on `Q~`: for either kind, the singleton flattening of
`T_kind^{⊗n}` across party 0 has `4^n` independent rows: rows indexed by
`A` have disjoint supports `{(B,A^B,A^B)}`. Hence any `<r>_4 <= T_kind^{⊗n}`
forces `r ≤ rank = 4^n`, so `Q(T_kind^{⊗n}) ≤ 4^n` and
`Q~(T_kind) ≤ 4`. (Equivalently, the gauge point `ζ^{(0)}` and the support
functional both evaluate to `4`.) Thus

```
Q~(T_trivial), Q~(T_pauli) ∈ [2^{2H_2(1/3)}, 4] = [3.571652..., 4].
```

**Open:** the exact value(s) inside this interval, and whether they coincide.
No equality is claimed. The tri-colored upper bound `6C(2n,⌊2n/3⌋)` is a
combinatorial support bound on monomial box matchings; it does **not** bound
general coherent `Q~` over `C` (whose asymptotic slice-rank/gauge upper bound
is only `4`).

### 4.4 Finite checks (`n=1` exhaustive, `n=2` capped)

- **`n=1` exhaustive boxes.** All `16^4 = 65536` coordinate boxes in the
  4-label basis are enumerated. Valid diagonal matching sets number `64`:
  `16` of size `1` and `48` of size `2`; maximum `2`. The box
  `A=[0,1], B=[0,2], C=D=[0,3]` has inside terms `(0,0,0,0)` and
  `(1,2,3,3)` and certifies `<2>_4 <= T` for both tensors (Pauli coefficients
  `+1,+1`, so scaling is trivial here).
- **`n=2` symmetry-exhaustive DFS (cap `2·10^6`).** Translation by
  `G_2×G_2` moves a first matched triple to `(0,0,0)`; `GL(4,2)` moves the
  second triple's `a`-value to the fixed nonzero vector `1`; remaining
  `a`-values are chosen in increasing order and all unused `b`-values are
  enumerated. Exact results: `r=6` normalized solutions `672` at `15470`
  nodes; `r=7` normalized solutions `0` at `15470` nodes; cap not hit;
  exhaustive under the stated symmetry. Hence the `n=2` maximum is `6`.
  The first witness is
  `[(0,0,0),(1,2,3),(4,8,12),(6,11,13),(9,14,7),(10,15,5)]`, giving
  `A=[0,1,4,6,9,10]`, `B=[0,2,8,11,14,15]`,
  `C=D=[0,3,5,7,12,13]`. For `T_pauli` the matched coefficients are
  `[+1,+1,+1,-1,-1,+1]`; party-0 diagonal scaling by these reciprocals gives
  `<6>_4` exactly for both tensors. The normalized count `672` is not the
  total number of matchings (the symmetry quotient is fixed).
- This independently reproduces the committed Wave-8 `n=2` monomial box
  maximum `6` for both tensors.

---

## 5. Coherent invariants: what sees the twist and what does not

### 5.1 Complete labelled profiles, balancedness and rank

Exact Fraction computation (`core.full_labelled_cut_report`) for
`T_trivial` and `T_pauli` gives the identical canonical ranks
`[4,4,16,4,16,4,4]` in mask order `[1,3,5,7,9,11,13]`:

| cut | rank | flat | normalized nonzero eigenvalue |
|---|---|---|---|
| any singleton `i|rest` | 4 | yes | `1/4` |
| `{0,1}|{2,3}` and complement | 4 | yes | `1/4` |
| `{0,2}|{1,3}` and complement | 16 | yes | `1/16` |
| `{0,3}|{1,2}` and complement | 16 | yes | `1/16` |

All 14 labelled cuts are flat with complement pairs equal. Both tensors are
balanced: singleton Gram `4 I_4`, norm² `16`, normalized singleton eigenvalues
`1/4`; concise and connected (all cuts rank `>1`); exact tensor rank = border
rank = `16` (support size `16` upper bound equals crossing `2|2` flattening
rank `16` lower bound). The same profile holds for `T_alternating`.

### 5.2 Partial transpose separates `T_pauli`

For `rho_{01}=Tr_{23}|T><T|` (unnormalised, trace `16`), `rho_{01}` has
rank `4` for all three tensors. The partial transpose on party 0 or party 1
has:

- `T_trivial` and `T_alternating`: rank `4`, characteristic polynomial
  `λ^12(λ-4)^4 = λ^16 - 16λ^15 + 96λ^14 - 256λ^13 + 256λ^12`;
- `T_pauli`: rank `16`, distinct integral degree-16 characteristic polynomial
  (coefficients high to low in `results.json`:
  `[1,-16,96,-192,-576,3840,-5632,-11264,50688,-45056,-90112,245760,-147456,-196608,393216,-262144,65536]`).

The partial transpose rank/charpoly is invariant under local unitaries (up to
normalization), so `T_trivial` and `T_pauli` are not LU-equivalent up to
nonzero scalars. This independently reproduces the committed Wave-4
`R17FOUR2-06` certificates.

### 5.3 LU/GL/restriction incomparability and local-monomial check

**1-uniform restriction rigidity (restated).** If all singleton reductions of
nonzero tensors `S,T` are `I_{d_i}/d_i` and `S=(⊗A_i)T` with `A_i` invertible,
then tracing out all parties but `i` gives
`A_i ρ_i(T) A_i^† ∝ I`, so `A_i A_i^†` is a positive scalar multiple of `I`
and polar decomposition makes `A_i` a scalar times a unitary. Both tensors
here are balanced; since they are not LU-equivalent by Section 5.2, they are
not GL-equivalent and neither restricts to the other (**restriction
incomparability in both directions**). (The lemma is committed `R17ISO-02`,
cited as data; the short trace/polar proof is included here.)

**Local-monomial check (exact finite certificate).** Products of coordinate
permutations and invertible diagonal scalings are a subclass of local maps.
Since the support has full projection on parties 0 and 1, a support-preserving
local permutation tuple `(P_0,P_1,P_2,P_3)` must satisfy
`P_2(a+b)=P_0(a)+P_1(b)=P_3(a+b)` for all `a,b`; hence all four permutations
are affine with a common linear part `L∈GL(2,2)` and `P_2=P_3`
(`6·16=96` tuples, verified by exact enumeration). For none of the `96` does
`q_pauli(P_0(a),P_1(b))` lie in the full diagonal gauge span (0 of 96), so
`T_trivial` and `T_pauli` are not locally monomial-equivalent; all `96` do
gauge `q_alt`, consistent with the LU equivalence below. This is additional,
stronger-than-needed finite evidence (GL/restriction separation already follows
from PT + rigidity).

### 5.4 Twisted group algebras, cocycles and naming caveats

Define the associative twisted group algebra with basis `e_a` (`a∈G`) and
product `e_a e_b = α(a,b) e_{a+b}` for a normalized ±1 2-cocycle
`α(a,b)=(-1)^{q(a,b)}`. Exact computation (`core.algebra_report`) gives:

| cocycle | structure constants symmetric | commutative | centre dim | algebra | certificate |
|---|---|---|---|---|---|
| `q_alt(a,b)=a_1b_2+a_2b_1` | yes | yes | 4 | `C^4` | `e_a^2=e_0` for all `a`; 4 characters `e_1→s_1, e_2→s_2, e_3→-s_1s_2` (`s_i=±1`) verify all 16 products |
| `q_pauli(a,b)=a_1b_2` | no | no | 1 | `M_2(C)` | `e_0→I, e_1→X, e_2→Z, e_3→XZ` verifies all 16 products; matrix basis rank 4 |

**Naming caveats.** `q_alt` is a nondegenerate alternating *bilinear form*,
but as a normalized 2-cocycle it is the nonzero coboundary `δf` with
`f(a)=a_1a_2`. Therefore `T_alt = (D_f⊗D_f⊗D_f⊗I_4) T_trivial` with diagonal
unitary `D_f=diag(1,1,1,-1)`, so `T_alt` is LU-/GL-/restriction-equivalent to
`T_trivial`, and its algebra is `C^4`, not `M_2(C)`. This refutes the earlier
`round17_isospectral` description of `q_alt` as the nondegenerate alternating
cocycle with algebra `M_2(C)` (already corrected by Wave-4
`R17FOUR2-02/03/04`). The genuine `M_2(C)` cocycle is `q_pauli`; its transpose
`q_pauli^op` differs by the coboundary `q_alt`, so `a_1b_2` vs `a_2b_1` or
bit-order conventions represent the same algebra class and do not produce new
invariants.

**Exact ±1 cocycle enumeration.** Among normalized ±1 cocycles on
`Z_2×Z_2` (`q(0,b)=q(a,0)=0`):
- exactly `16` cocycles, an `F_2` space of rank `4`;
- the full diagonal gauge space `f(a)+g(b)+s(a+b)` has rank `8`, and its
  intersection with the normalized cocycle difference space has dimension `1`
  (the coboundary span `{0,q_alt}`);
- the `16` cocycles split into `8` gauge classes of size `2`;
- the partial-transpose rank splits them `8/8`: `8` cocycles rank `4`
  (`4` classes) and `8` cocycles rank `16` (`4` classes), constant on each
  class;
- `T_trivial` and `T_alternating` share a class; `T_pauli` is in a different
  class; `q_alt` is in the full gauge span and `q_pauli` is not.

This is a finite exact statement about ±1 normalized cocycles; no claim about
arbitrary complex cocycles or `H^2(G,C^*)` is inferred from the enumeration.

### 5.5 Fourier invariant

Let `H_4[x,y]=(-1)^{x_1 y_1+x_2 y_2}`. Exact integer computation gives
`H_4^2=4I_4`. Applying `H_4^{⊗4}`:

- `T_trivial` maps to support `16`, all coefficients `16`, equal to `16`
  times the `(C,D,A,B)` party-permuted `T_trivial`;
- `T_pauli` maps to support `64` with coefficients `+8` (48 entries) and
  `-8` (16 entries), not support `16`.

This is a basis-dependent Fourier/monomial invariant in the chosen Fourier
basis. It separates the two tensors in that basis but is not by itself a
general GL invariant; GL/restriction separation is established independently
in Section 5.3.

### 5.6 Slice rank, single-copy subrank, and asymptotic slice rank

- Both tensors have singleton flattening rank `4`; flattening across party 0
  gives a decomposition into `4` slices pure in party 0, so single-copy slice
  rank `≤4`.
- Over `C`, CVZ Corollary 5.7 (arXiv:1709.07851v3) gives asymptotic slice rank
  `min_θ 2^{E_θ(T)}`. For singleton `θ`, the singleton reductions are flat of
  rank `4`, so the quantum entropy is `log_2 4 = 2` and `2^{E_θ}=4`; the
  minimum over singleton `θ` is `4`. Hence the asymptotic slice rank over `C`
  is exactly `4` for both tensors.
- Support marginals: every party takes each of its `4` labels exactly `4`
  times in the 16 support terms; every support functional equals `2^2=4` for
  every `θ` (all party marginals uniform on 4 labels).
- Single-copy subrank: `<2>_4 <= T` is certified for both. Committed
  `R17K4-08` records `Q(T_trivial)=2` exactly and `Q(T_pauli)∈[2,3]` with a
  `d_B=3` product-pairing gap; these are cited as data, not re-proved here.
  Since `Q~≥3.571652...>3` for both, there is a strict single-copy/asymptotic
  gap for `T_trivial` (`2<Q~`) and from the lower bound for `T_pauli`.
- Gauge/flattening points and singleton quantum functionals (CVZ Theorem
  3.30/Corollary 3.31) all evaluate to `4`.

---

## 6. Spectral-point and geometric-price evaluation

Both tensors are balanced and have identical complete labelled 14-cut flat
profiles (Section 5.1). Therefore:

1. Any universal spectral point factoring through the labelled cut spectra
   (including all flattening/gauge rank points) is blind.
2. On the declared class `K` of constructive points, the evaluated values
   coincide: gauge points `4`; support functionals `4`; singleton quantum
   functionals `4`; asymptotic slice rank `4`; laminar upper quantum
   functionals are spectral (VZ26 Theorem 1.9/6.8) and on flat tensors are
   `≥4` (committed flat matched-pair theorem `R17FOUR2-08` cited as data), so
   they cannot separate the pair.
3. Intervals coincide:
   `Δ(T_trivial)=Δ(T_pauli)` both contain `[Q~,R~]` with
   `Q~∈[2^{2H_2(1/3)},4]` and `R~=16` exact (upper from support `16^{⊗n}`,
   lower from crossing `2|2` flattening rank `16^{⊗n}` in every tensor
   power). The interval theorem `Δ(T)=[Q~,R~]` is VZ26 Theorem 1.1 (abstract
   fetched; cited as committed/primary context). Hence no endpoint separator.
4. **Geometric price.** The committed Round-16 `round16_euclidean_chart`
   convention is `H(T;x)=W(S) log2 F_S(T)` with a universal spectral point
   `F_S` (read as committed data). For any class-`K` choice of `F_S`, the
   values on `T_trivial` and `T_pauli` are equal, so the prices coincide; a
   separating price would require a separating spectral point beyond `K`,
   which is not constructed here.
5. **Exotic points.** ALP26 (arXiv:2604.01386v2) gives abstract existence of
   spectral points beyond known classes for higher-mode tensors but no
   explicit values on these tensors. `T_trivial` and `T_pauli` are
   restriction-incomparable, so restriction monotonicity gives no ordering;
   a separating exotic point is not excluded, only not exhibited.

**Honest open status.** We do **not** claim `Q~(T_trivial)=Q~(T_pauli)`,
nor that either equals `4`; both are only bracketed by
`[2^{2H_2(1/3)},4]`. We do not claim an unconditional universal-spectral-point
or geometric-price separator.

---

## 7. Exact certificates and check map

`data/results.json` stores (all exact strings/ints/bools, no floats):

- `startup_web_search`, `sources`, `definitions`;
- `tensor_powers_and_sign_tables`: support counts, coefficient distributions,
  n=1 matrix and n=2 row-hex sign tables with SHA-256 of the bit string,
  cocycle identities on 64/4096 triples, q_alt coboundary;
- `sign_gauge`: matching gauge ranks `2`/`6` with q in gauge; full support
  gauge ranks `8`/`42` with q_pauli not in gauge; all 9 rectangle records and
  non-gaugeable count `1`;
- `box_restrictions`: n=1 exhaustive box counts (`65536`, 64 matching sets,
  sizes `{1:16,2:48}`, max `2`); n=2 capped DFS (`r=6`: 672 normalized
  solutions, 15470 nodes; `r=7`: 0, 15470 nodes; cap `2e6` not hit; witness
  triples); certified `<2>_4` and `<6>_4` boxes for both tensors with
  party-0 scaling factors;
- `tri_colored_subrank`: Kleinberg theorem record, exact algebraic constant,
  cube bracket with integer certificates, sqrt6/4 comparisons, binomial
  diagnostic table, Q~ interval ledger and monomial subrank equality;
- `coherent_invariants`: full 14-cut reports, balanced reports, rank/border,
  partial transpose ranks and characteristic polynomials for trivial/pauli
  and alternating;
- `group_algebras`: `C^4`/`M_2(C)` structure constants, centre dimensions,
  characters, Pauli matrix representation, 16-cocycle classification with
  8 classes of size 2 and PT split 8/8;
- `fourier_and_local_monomial`: H^2 check, Fourier support/coefficients,
  96 support-preserving local permutations with 0 Pauli gaugeable;
- `coherent_blind_and_slice`, `spectral_price`, `open_ledger`;
- `checks` (10 checks, all passing) and `summary`.

Check names (`results.json.checks`):
1. `startup_and_exact_contract`
2. `tensor_powers_and_sign_tables`
3. `sign_gauge_matching_full_support_rectangles`
4. `box_maxima_and_certificates`
5. `tri_colored_constant_and_bounds`
6. `profiles_balanced_rank_identical_and_PT_separation`
7. `group_algebras_and_cocycle_classification`
8. `fourier_and_local_monomial`
9. `coherent_blind_invariants_and_spectral_price`
10. `open_ledger_and_residual_risks`

`tests/test_round17_pauli.py` independently recomputes the critical
certificates (sign tables, cocycle identities, gauge ranks, rectangle table,
n=1 exhaustive max, n=2 capped DFS, box scaling, constant bracket, PT
ranks/charpolys, algebra characters/Pauli representation, cocycle classes,
Fourier supports, local monomial enumeration, spectral values) and checks
manifest hashes and deterministic rebuild.

---

## 8. Honest negatives, limitations and open ledger

1. **Exact `Q~` open.** `Q~(T_trivial), Q~(T_pauli)` remain open inside
   `[2^{2H_2(1/3)},4]=[3.571652...,4]`; whether they coincide is open. The
   tri-colored/Kleinberg constant is exact for the *monomial box* subrank,
   not for general coherent `Q~`.
2. **No non-monomial upper bound below 4.** General complex local maps could
   in principle exceed `2^{2H_2(1/3)}`. The combinatorial upper bound
   `6C(2n,⌊2n/3⌋)` is support-based and applies only to box matchings.
3. **Single-copy subrank gap open.** `Q(T_pauli)∈[2,3]` from committed data
   (product-pairing `d_B=3` gap); not settled or improved here.
4. **No spectral/price separator.** Class `K` is blind and intervals coincide;
   exotic ALP26 spectral points have no explicit values. Absence of a
   constructed separator is not a no-go theorem.
5. **Finite certificates only.** The n=1 exhaustive enumeration (`65536`
   boxes) and n=2 capped DFS (`cap=2e6`, `15470` nodes, cap not hit) certify
   n=1 and n=2 only; the asymptotic statement rests on Kleinberg's theorem.
6. **Gauge scope.** The sign-gauge theorem and rank tables cover diagonal
   local signs on selected support subsets. Arbitrary non-diagonal local maps
   are not covered by the gauge analysis; LU/GL separation for the two n=1
   tensors uses PT + balance rigidity instead.
7. **Cocycle scope.** The 16-cocycle classification is exact for normalized
   ±1 cocycles on `Z_2×Z_2`; arbitrary complex cocycles are not enumerated,
   and no general `H^2(G,C*)` theorem is inferred from a finite enumeration.
8. **Sources.** Some 2026 preprints (VZ26, ALP26, BCFLN26) are unrefereed;
   some auto-generated search summaries were not used (and the `Q~=|G|=4`
   summary assertion is unsupported; exact `Q~` remains open). `1607.00047`
   and `1608.05740` were fetched at abstract level for context only.
9. **Prior result defects preserved.** The earlier `round17_isospectral`
   label of `q_alt` as a nondegenerate alternating cocycle with algebra
   `M_2(C)` is refuted (coboundary, `C^4`, LU-equivalent); the committed
   Wave-4 corrections are independently reproduced here. Committed
   single-copy subrank statements are cited with their caveats, not
   re-proved.

**Open ledger:** exact `Q~` of both tensors and equality; exact
`Q(T_pauli)`; whether coherent maps exceed the box constant; a separating
universal spectral point or geometric-price functional; general non-monomial
classification; 2026 unrefereed sources; exact finite-n tri-colored values.

---

## 9. Sources with exact versions, URLs and theorem numbers

1. **R. Kleinberg**, *A nearly tight upper bound on tri-colored sum-free sets
   in characteristic 2*, arXiv:1605.08416v1 (26 May 2016),
   <https://arxiv.org/abs/1605.08416>. Fetched abstract and PDF text
   (response ids `my0oi73qumoq2a`, `my0ol1mon1tv61`). Used: Definition 1
   (tri-colored sum-free set), Definition 2 (perfectly matched sequence),
   Theorem 1 (`|T|≤3 dim L_{n,d}`, `d=⌊(p-1)n/3⌋`; at `p=2` gives
   `≤6 C(m,⌊m/3⌋)`), Section 3 lower-bound construction (Fu–Kleinberg 2014 /
   Coppersmith–Winograd 1990 / Elkin 2011), final lower bound
   `>C(m,⌊m/3⌋)2^{-√(16m/3)}` for sufficiently large `m`. This is the
   central external theorem for both the lower and upper monomial rates.
2. **R. Kleinberg, W. Sawin, D. E. Speyer**, *The Growth Rate of Tri-Colored
   Sum-Free Sets*, arXiv:1607.00047v3 (6 Jul 2018), Discrete Analysis 2018:12,
   DOI 10.19086/da.3734, <https://arxiv.org/abs/1607.00047>. Fetched abstract
   (response ids `my0oi6umwjayjh`, `my0opbt69akv78`); general-`q` background
   only, not used for the characteristic-2 constant.
3. **L. Pebody**, *Proof of a Conjecture of Kleinberg-Sawin-Speyer*,
   arXiv:1608.05740v3 (5 Jul 2018), <https://arxiv.org/abs/1608.05740>.
   Fetched abstract (response id `my0oi6ybnxq853`); context only.
4. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>. Fetched abstract and PDF text (response
   ids `my0ol4t2uq8iwk`, `my0omgtk3sbzmm`). Used: Section 1.1 restriction
   `f≥g`, subrank `Q`, asymptotic subrank `Q~=lim Q(t^{⊗n})^{1/n}`; Section
   1.2 Theorem 1.1 (spectral theorem), Example 1.4 (gauge points), Proposition
   1.6 (`Q~=min`, `R~=max`); Theorem 3.30/Corollary 3.31 (singleton quantum
   functionals are universal spectral points); Section 5 Corollary 5.7
   (`asymptotic slice rank = min_θ 2^{E_θ(t)}` over `C`).
5. **J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026), <https://arxiv.org/abs/2611.34664>.
   Fetched abstract (response id `my0oqfs87s25em`); used for the interval
   statement `Δ(T)` closed interval (Theorem 1.1/3.1 in the committed lane
   citation) and laminar/non-crossing quantum functionals being spectral
   (Theorem 1.9/6.8 as cited in committed sibling notes). Unrefereed preprint.
6. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026),
   <https://arxiv.org/abs/2604.01386>. Fetched abstract (response id
   `my0oqfg4xu1m56`); abstract context for exotic spectral points beyond
   known classes; no explicit values used. Unrefereed preprint.
7. **A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**,
   *On quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026), <https://arxiv.org/abs/2604.18283>. Fetched abstract
   (response id `my0oqfmajm73ms`); upper/lower quantum functional scope
   context only (cited committed sibling Theorem 3.14/Proposition 3.2 for
   non-spectrality outside singleton). Unrefereed preprint.
8. **S. Morier-Genoud, V. Ovsienko**, arXiv:1003.0429v4 (11 Feb 2011),
   <https://arxiv.org/abs/1003.0429>; fetched abstract (response id
   `my0olzoggsrt0d`), associated/cocycle background only; not used for
   associative twisted group algebra results.
9. **S. Öztop, E. Samei**, *Twisted Orlicz algebras, I*, arXiv:1711.06755v1
   (17 Nov 2017), <https://arxiv.org/abs/1711.06755>; fetched abstract
   (response id `my0ombjm8qo9sn`), standard 2-cocycle/twisted-convolution
   context only.
10. **S. Burciu, S. Natale**, *Fusion rules of equivariantizations of fusion
    categories*, arXiv:1206.6625v2 (16 Oct 2019), J. Math. Phys. 54, 013511
    (2013), DOI 10.1063/1.4774293, <https://arxiv.org/abs/1206.6625>. Fetched
    abstract and PDF text (response ids `my0oyar7h47zqd`, `my0oydbtlh51lg`).
    Appendix (p. 20) records the standard normalized 2-cocycle identity and
    twisted group algebra basis `u_g u_h=α(g,h)u_{gh}` with projective
    representations as modules. All algebra claims here are proved directly
    from these definitions with exact structure constants (no external theorem
    for the classification). A search-bounded secondary lecture-note summary
    was also recorded, but no result relies on it.
11. **Committed Round-17/16 lanes read as committed text only (no imports):**
    `round17_oa_subrank` (n=2 monomial box max 6, Fourier support 16/64,
    profiles, `T_trivial`/`T_pauli` interval `[√6,4]`),
    `round17_fourparty_nonflat` (`R17FOUR2-02..07`: PT rank 4/4/16, C^4 vs
    M_2(C), 16 cocycles, 8 classes of size 2, PT split 8/8, 1-uniform
    rigidity context), `round17_isospectral` (`R17ISO-02` rigidity lemma,
    original twisted family and naming caveat), `round17_endpoint_exact` and
    `round17_k4_subrank` (`Q(T_trivial)=2`, `Q(T_pauli)∈[2,3]`, prior
    endpoints), `round16_euclidean_chart` (geometric price convention
    `H(T;x)=W(S) log2 F_S(T)`).
12. **Elementary/standard arithmetic.** Standard Stirling/binomial asymptotic
    for `C(2n,⌊2n/3⌋)^{1/n} → 2^{2H_2(1/3)}`; exact integer cube comparisons
    and fractions in `core.py`; no floating point used.

**Bounded novelty.** The asymptotic-spectrum duality, weak duality and
slice-rank characterisation are cited from Strassen/CVZ/VZ26; the
tri-colored upper/lower bounds are Kleinberg's; the characteristic-2 lower
construction is Fu–Kleinberg/Coppersmith–Winograd/Elkin; the cocycle/algebra
and partial-transpose corrections were established in committed Wave-4 lanes.
This lane contributes the exact sign-gauge matching/cycle analysis for the
Pauli twist, the exact reduction showing the twist is invisible to monomial
tri-colored subrank, the exact algebraic constant and finite checks, and an
independent exact reproduction/consistency audit of the coherent-invariant
separation and spectral/price blindness. No broad priority claim is made.
