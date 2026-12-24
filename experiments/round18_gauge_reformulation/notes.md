# Round-18 lane `round18_gauge_reformulation` — `B(T)` versus `M(T)`/entanglement polytope `Delta_T` versus universal spectral points and asymptotic restriction

Owner: `round18-gauge-reformulation` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18GAUGE-` · directory `experiments/round18_gauge_reformulation/` ·
test file `tests/test_round18_gauge_reformulation.py`.

Commands:

```bash
python3 -m experiments.round18_gauge_reformulation.run_all
python3 -m pytest -q tests/test_round18_gauge_reformulation.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` over `Q`,
and exact prime-factorised logarithm expressions in `Q[log_2 p]`. Weighted-support
moment-polytope certificates use rational squared weights and exact diagonal Gram
matrices (entries are positive square roots of declared rational weights, so every
Gram matrix is exactly diagonal over `Q`). There is **no floating point, no
randomness, no wall clock, no third-party library and no sibling-lane import** in
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`. Bounded exact computations have declared caps and certify finite
facts only. Committed sibling lanes and root documents are read at most as text
for provenance/context; they are never imported or edited.

**Startup web-search / fetch verification (executed before any lane file was
written).** `web_search` response ids: `my0sinvjs7nb94`, `my0sish4ezsg7w`,
`my0sit66efhjfq`, `my0sn0whzrcsd0`. `fetch_content` response ids:
`my0sixfgfxjzsv` (CVZ ar5iv HTML), `my0sivk9kpmly4` (2503.22633 abstract),
`my0sivo3x38rsw` (BCFLN v2 abstract), `my0sixjqlxulfo` (VZ26 v1 abstract),
`my0sn4bp94ztem` (WDGC13 abstract), `my0sn4untt22rb` (WDGC13 ar5iv HTML),
`my0sizo1nmixe4` (2503.22633v1 HTML full text). Exact versions, URLs, theorem
labels and declared ASCII snippet SHA-256 hashes are in
`data/results.json["primary_sources"]` and Section 10.

Status labels: **proved** (exact argument/certificate in this lane),
**independently reproduced** (recomputed exact certificate matching a committed
lane's stated value), **conditional** (explicit external theorem premiss),
**open**, **refuted/negative**.

---

## 0. Short answer

The heterodox redirect is right: the gauge-correct observable is not the single
profile `B(T)` but the locally filtered region `M(T)=closure B(GL.T)` and its
one-party moment-polytope shadow `Delta_T = pi(M(T))`. This lane proves the
following exact/conditional statements:

1. **Gauge and orbit-supremum theorem (R18GAUGE-02).** `B` is only `G_U`-invariant
   (exact filter witness `D_2=(diag(1,sqrt2))^{x3}GHZ_3` changes `B`), while
   `M` and `Delta_T` are `G_GL`-invariant and `Delta_T=pi(M)` (`pi` is a bijection
   for `n=3`). Every continuous orbit-supremum functional
   `F_psi(T)=sup_{g in GL} psi(B(gT))` — in particular every CVZ lower quantum
   functional `E_theta` for all `theta`, and singleton upper `E^theta=E_theta`
   (all `theta` for `n=3`) — depends only on `M(T)` (CVZ Theorem 3.30).
2. **Strict hierarchy `B < CVZ vector < M/Delta` for `n=3`
   (R18GAUGE-03/04/05/06).**
   - `B` does not determine CVZ or `M`: `D_2` and `W_3` have matched profile
     `{1/3,2/3}`, while the uniform CVZ value is `1` bit for `D_2` versus
     `log_2 3 - 2/3` bits for `W_3`, and
     `lambda=(1/2,1/2,1/2) in Delta(D_2)` but `notin Delta(W_3)`
     (`lambda_1+lambda_2+lambda_3=3/2<2`; WDGC13 W upper pyramid).
   - The vector of **all** CVZ quantum functionals does not determine `M/Delta`:
     `Delta_4=U_4` and `M_2` have matched flat profile `[4,4,4]` and every CVZ
     quantum functional equals `2` bits (`F=4`), yet
     `p_4=(u_2|u_3|u_4)` is in `Delta(Delta_4)` and not in `Delta(M_2)`
     (conditional on `2503.22633v1` Theorem 1.4; membership in the full moment
     polytope is certified here by an exact 6-term rational squared-weight
     tensor).
3. **Exact `p_4` certificate (R18GAUGE-06).** Squared weights
   `(1/4,1/6,1/12,1/12,1/6,1/4)` on keys
   `(0,0,0),(0,1,1),(1,0,1),(0,2,2),(1,1,2),(1,2,3)` give exact diagonal
   singleton Gram marginals
   `((1/2,1/2,0,0),(1/3,1/3,1/3,0),(1/4,1/4,1/4,1/4))`; weights sum to `1`.
4. **Noncommutativity (R18GAUGE-07/08).** For every finite group `G` of order
   `d` and unit-modulus 2-cocycle `alpha`,
   `A_{G,alpha}=sum alpha(a,b)|a,b,ab>` has flat profile `[d,d,d]`. Exact
   `Q`-matrices: Walsh-Hadamard `F` (`F^2=4I`, `det F=16`) maps `A_trivial` to
   `16 Delta_4`; Wedderburn `Phi` (`det Phi=4`) composed with the transpose
   permutation `P` (`det P=-1`) maps `A_pauli` to `4 M_2`; diagonal sign gauge
   maps `A_alternating` to `A_trivial`. Thus the Pauli twist
   (`C^4` vs `M_2(C)`) produces a strict `M/Delta` difference (conditional on
   Theorem 1.4) invisible to `B` and all CVZ quantum functionals.
5. **Asymptotic restriction is not determined by `Delta/M` (R18GAUGE-09).**
   Degeneration implies moment-polytope inclusion
   (`S trianglelefteq T => Delta(S) subseteq Delta(T)`, `2503.22633v1`
   Proposition 2.7), but the inclusion is not sufficient (non-equivalent generic
   `C^3 x C^3 x C^3` tensors share the full polytope), and **asymptotic
   restriction does not imply inclusion** (`Theorem 1.9`). Explicitly, Example
   4.4 is our pair: `Delta_4 lesssim M_2` (Strassen `Q~(M_2)=4`) while
   `p_4 in Delta(Delta_4) minus Delta(M_2)`. Conditionally on `omega>2`,
   `Delta(M_2) subsetneq Delta(Delta_4)` holds while `M_2 lesssim Delta_4` fails
   (`R~(M_2)=2^omega <= 4` would force `omega=2`).
6. **Balanced matched-flat pairs, no separator (R18GAUGE-10/11/12).**
   `T_trivial/T_pauli` profile `[4,4,16,4,16,4,4]` (uniform CVZ `18/7` bits,
   singleton `2`, two-two `10/3`), PT-rank `4` vs `16` (balanced), `M/Delta`
   equality **open**. `OA_plus/OA_minus` profile `[4,16,16,4,16,4,4]`,
   maximal-rank flat, uniform CVZ `20/7` bits, `M/Delta` equality **open**.
   `Y_3/U_3` profile `[3,3,3]`, all CVZ values `log_2 3` bits, `M/Delta`
   equality **open** (separator iff `R~(U_3)>3`, inherited; `omega>2`
   sufficient). `K_4` profile `[4,4,16,4,4,4,4]` (uniform `16/7` bits). The
   support-512 group tensors `T_{D4}`, `T_{Q8}` have profile
   `[8,8,20,8,8,8,8]` with mask 5 non-flat and are **LU-equivalent** by the
   committed `Q(sqrt2,i)` unitary: equal `B`, equal `M`, equal all spectral
   values — a negative result, and a different family from the support-`d^2`
   duplicated-output `T_{G,alpha}` tensors.
7. **`omega>2` and coherent extraction (R18GAUGE-13/14).** On `Delta_4/M_2`, a
   universal spectral point separator exists iff `omega>2` (inherited Round-17
   reduction). `Q, Q~` are not spectral points (`Q~` fails multiplicativity);
   exact integer-cube bracket `3571652/10^6 < (729/16)^{1/3} < 3571653/10^6`,
   `c^2>6` (`531441>55296`). On `T_trivial/T_pauli` all constructive spectral
   values and the committed `Q=2` agree; no coherent-vs-monomial separation is
   obtained; coherent `Q~` in `[9/2^{4/3},4]` remains open.

No unconditional universal spectral point separator is constructed on any
balanced matched-flat pair. All conditional and open items are listed in
Sections 7 and 11.

---

## 1. Exact definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]`.

- Parties `[n] = {0,...,n-1}`; labeled cuts `A` are nonempty proper subsets;
  `rho_A(T)=Tr_{A^c}|T><T|/<T,T>`; complementary nonzero spectra agree for pure
  tensors; canonical masks choose the side containing party `0`:
  `n=3: [1,3,5]`, `n=4: [1,3,5,7,9,11,13]`.
- `B(T)` = complete labeled bipartition profile (probability measures of
  eigenvalues on every cut).
- `M(T)=closure{ B((A_1 (x) ... (x) A_n)T) : A_i in GL(V_i) }`; compact in the
  product of probability-measure spaces.
- `Delta_T` = entanglement/moment polytope
  `closure{(spec rho_1(s),...,spec rho_n(s)) : s in closure(GL.T)}`
  (CVZ arXiv:1709.07851v3 Sec. 1.3; 2503.22633v1 Definition 1.1, Theorem 1.2:
  bounded convex polytope with rational vertices).
- `pi: M(T) -> Delta_T` forgets non-singleton cuts; `Delta_T=pi(M(T))`; for
  `n=3` every bipartition is a singleton, so `pi` is a bijection.
- Universal spectral point: normalized, restriction-monotone, multiplicative,
  direct-sum-additive map (CVZ Sec. 1.1-1.2). CVZ lower quantum functional
  `E_theta(T)=sup_{A_i in GL} H_theta((x A_i)T)`; upper `E^theta`; equality
  `E^theta=E_theta` for singleton `theta` (CVZ Theorem 3.30, Corollary 3.31),
  hence for all `theta` when `n=3`.
- `G_U = prod U(V_i)`, `G_GL = prod GL(V_i)`.
- Restricted/cited status: all finite lane certificates over `Q` and exact
  `Q[log_2 p]`; asymptotic/spectral statements over `C` via cited theorems.
- Caps (`parameters.caps`): tensor support `<=512`, Gram side `<=64`, local
  dim `<=8`, small charpoly dim `<=4`, `p_4` 6 terms, PT matrix dim `16`;
  bounded finite certificates only.

---

## 2. Theorem G1 — gauge invariance and orbit-supremum determination

**Statement (proved).** `B(T)` is `G_U`-invariant. It is not `G_GL`-invariant:
`D_2=(diag(1,sqrt2))^{x3}GHZ_3` has non-flat profile `{1/3,2/3}` while `GHZ_3`
has flat profile `{1/2,1/2}`. `M` and `Delta_T` are `G_GL`-invariant, `B(T) in
M(T)`, and `Delta_T=pi(M(T))`.

For every continuous `psi` on profile space,
```
F_psi(T) := sup_{g in GL} psi(B(gT)) = sup_{mu in M(T)} psi(mu),
```
so `M(T)=M(S)` implies `F_psi(T)=F_psi(S)`. In particular, all CVZ lower
quantum functionals `E_theta(T)=sup_{mu in M(T)} H_theta(mu)` (all `theta`) are
determined by `M(T)`; for singleton `theta` (all `theta` when `n=3`), the upper
quantum functionals coincide with the lower ones and are determined by
`Delta_T`.

*Proof.* `G_U` preserves eigenvalue spectra; an invertible filter `A_i` sends
`rho_i` to `A_i rho_i A_i^* / tr`, which changes eigenvalues in general (exact
`D_2` witness). `M` is by definition invariant under invertible local filters.
For `mu in M(T)`, `F_psi(T)=sup psi(mu)` depends only on the set `M(T)`.
`E_theta(T)=sup H_theta(mu)` is the CVZ Definition 3.16 written as an
optimisation over profiles; `H_theta` is linear in the cut probability measures.
For singleton `theta`, CVZ Theorem 3.30 identifies `E^theta=E_theta` and the
entanglement-polytope formula in CVZ Sec. 1.3 / Theorem 3.30 proof shows the
value depends only on `Delta_T`. ∎

---

## 3. Theorem G2 — strict hierarchy `B < CVZ vector < M/Delta` for `n=3`

### 3.1 `B` fails at CVZ and at `M/Delta`: `D_2` versus `W_3` (R18GAUGE-03/04)

- `D_2 = |000> + sqrt(2)|111>` and `W_3 = |011>+|101>+|110>` both have
  one-party reduced eigenvalues `(1/3,2/3)` (exact rational-weighted support
  certificate; normalized charpoly `x^2 - x + 2/9` at all three parties).
- `GHZ_3=|000>+|111>` is `(diag(1,1/sqrt2))^{x3} D_2`, hence `GHZ_3 in GL.D_2`
  and `lambda=(1/2,1/2,1/2) in Delta(D_2)`.
- WDGC13 three-qubit classification: the W-class polytope is the upper pyramid
  `lambda_1+lambda_2+lambda_3 >= 2` (largest eigenvalues in `[1/2,1]`), while
  the GHZ-class polytope is the entire three-qubit polytope. Since
  `3/2 < 2`, `lambda notin Delta(W_3)`.
- Uniform CVZ values (exact log lattice): `D_2` has value `1` bit (all three
  marginals `(1/2,1/2)` at `GHZ_3` attain the rank-2 upper bound), while `W_3`
  has value `H(1/3)=log_2 3 - 2/3` bits (concavity of `h` over the W polytope,
  attained by `W_3` itself); the gap is positive since `32>27` (equivalently
  `2 > (27/4)^{1/3}`).

So `B(D_2)=B(W_3)` does not determine either CVZ values or `Delta_T`.

### 3.2 All CVZ quantum functionals fail to determine `M/Delta`: `Delta_4` versus `M_2` (R18GAUGE-05/06)

- Both `Delta_4=U_4` and `M_2=<2,2,2>` (dims `(4,4,4)`) have exact flat profile
  `[4,4,4]`; every cut rank is `4`, identity attains maximal entropy `2` bits,
  and every filter is bounded by `log_2 4=2` bits. Since `n=3` all bipartitions
  are singleton, `P(B)=P_s(B)`; CVZ Theorem 3.30 gives `E^theta=E_theta` for
  every `theta`, so **every CVZ quantum functional equals 2 bits (F=4)** on both.
- Exact `p_4` weight certificate (Section 4) gives
  `p_4=(u_2|u_3|u_4) in Delta(C^4 x C^4 x C^4)`. The cited identity from
  `2503.22633v1` Sec. 1: `Delta(U_4)=Delta(C^4 x C^4 x C^4)` (using VW17
  vertices and tensor scaling [BFG+18]), so `p_4 in Delta(Delta_4)`.
- `2503.22633v1` Theorem 1.4 (`n=2,c=4`) states `p_4 notin Delta(M_2)`.
  Therefore `Delta(Delta_4) != Delta(M_2)`, and for `n=3` `M(Delta_4) != M(M_2)`.
- Consequently the complete vector of all CVZ quantum functionals is identical
  on a pair whose `M/Delta` differs: `M/Delta` is strictly finer.

*Conditionality.* Nonmembership `p_4 notin Delta(M_2)` is the external unrefereed
Theorem 1.4; the membership `p_4 in` the full polytope and all values are exact
in-lane.

---

## 4. Exact `p_4` moment-polytope witness (R18GAUGE-06)

Define the 6-term real tensor in `C^4 x C^4 x C^4` with amplitudes equal to the
positive square roots of rational squared weights:

| key `(i,j,k)` | squared weight |
|---|---|
| `(0,0,0)` | `1/4` |
| `(0,1,1)` | `1/6` |
| `(1,0,1)` | `1/12` |
| `(0,2,2)` | `1/12` |
| `(1,1,2)` | `1/6` |
| `(1,2,3)` | `1/4` |

For each party, every rest-fibre `(other two coordinates)` occurs at most once,
so the exact reduced Gram matrix is diagonal with diagonal entries equal to the
sums of squared weights per party value:
- party 0: `(1/2,1/2,0,0)` (rows 0,1);
- party 1: `(1/3,1/3,1/3,0)` (cols 0,1,2);
- party 2: `(1/4,1/4,1/4,1/4)` (levels 0,1,2,3).
Weights sum to `1`; all entries are exact rationals; the diagonal Gram
certificate is exact over `Q`. Thus `p_4=(u_2 padded|u_3 padded|u_4) in
Delta(C^4 x C^4 x C^4)`. By the cited equality `Delta(U_4)=Delta(full)`,
`p_4 in Delta(Delta_4)`. By `2503.22633v1` Theorem 1.4, `p_4 notin Delta(M_2)`.

---

## 5. Theorem G6 — cocycle family and exact GL relations (R18GAUGE-07/08)

**Universal flat profile (proved).** Let `G` be a finite group of order `d>=2`,
`alpha` a normalised unit-modulus 2-cocycle, and
`A_{G,alpha}=sum_{a,b in G} alpha(a,b)|a,b,ab>` (3-party dims `d`). For any cut,
the support pairs `(a,b,ab)` have unique projections onto the other two
coordinates (given `b,ab` determines `a`; given `a,ab` determines `b`; given
`a,b` determines `ab`), so each reduced Gram matrix is diagonal with `d` equal
entries (`d` on the support), rank `d`, normalized eigenvalue `1/d`: flat
profile `[d,d,d]`.

Exact certificates for `G=F_2^2` (`d=4`) and three unit-modulus cocycles:
`trivial`, `pauli` (`(-1)^{a_1 b_2}`), `alternating` (`(-1)^{a_1 b_2+a_2 b_1}`);
all have rank `[4,4,4]`, all flat.

Exact invertible matrices over `Q`:
- Walsh-Hadamard `F[x][a]=(-1)^{popcount(x&a)}`, `F^2=4I`, `det F=16`;
  `(F x F x F) A_trivial = 16 Delta_4`.
- Wedderburn `Phi` (columns `vec(phi(e_a))` row-major with
  `phi(e_0)=I`, `phi(e_1)=diag(1,-1)`, `phi(e_2)=X`, `phi(e_3)=ZX`),
  `det Phi=4`; `(Phi x Phi x Phi) A_pauli = 4 M_2^{mult}`; composing party 2
  with the transpose permutation `P` (`E_{ij}->E_{ji}`, `det P=-1`) maps
  `4 M_2^{mult}` to `4 M_2` (2503.22633 convention).
- Diagonal sign gauge `f(a)=(-1)^{a_1 a_2}` maps `A_alternating` to
  `A_trivial`.

Consequence: `A_trivial` and `A_pauli` are GL-equivalent to `Delta_4` and
`M_2` respectively; their `B` and all CVZ values agree (`2` bits), while their
`M/Delta` differ conditionally on Theorem 1.4. This is a precise sense in which
a noncommutative twist (`C^4` versus `M_2(C)`) creates a strict `M/Delta`
difference invisible to `B` and CVZ entropy functionals; no universal spectral
point or asymptotic restriction separator follows without `omega>2`.

For the 4-party duplicated-output `T_{G,alpha}` (`F_2^2`):
`T_trivial/T_pauli/T_alternating` have matched flat profile
`[4,4,16,4,16,4,4]`, exact CVZ values uniform `18/7`, singleton `2`, two-two
`10/3` bits; `M(T_trivial)=M(T_pauli)` is open.

---

## 6. Theorem G3 — `Delta/M` does not determine asymptotic restriction (R18GAUGE-09)

Cited primary source `2503.22633v1`:
- **Proposition 2.7:** `T trianglelefteq T' => Delta(T) ⊇ Delta(T')`
  (degeneration/restriction monotone).
- **Section 4.3 intro:** the reverse `Delta(S) subseteq Delta(T) => S
  trianglelefteq T` is known false (non-equivalent generic tensors in
  `C^3 x C^3 x C^3`; Section 1 footnote 5: generic tensors have the full
  Kronecker polytope).
- **Theorem 1.9:** there exist tensors `S,T` with `S lesssim T` and
  `Delta(S) not subseteq Delta(T)`. Thus `Delta` is not monotone under
  asymptotic restriction and cannot be a necessary condition/complete invariant
  for it.
- **Example 4.4:** exactly `S=U_{m^2}=Delta_4` (`m=2`) and `T=M_m=M_2`:
  Strassen's `Q~(M_2)=4` gives `Delta_4 lesssim M_2`, while Theorem 1.4 gives
  `p_4 in Delta(Delta_4) minus Delta(M_2)`.
- Conditional converse: if `omega>2`, `M_2 lesssim Delta_4` would imply
  `2^omega=R~(M_2) <= R~(Delta_4)=4`, so `omega=2`, contradiction. Hence
  conditionally on `omega>2`, `Delta(M_2) subsetneq Delta(Delta_4)` holds while
  `M_2 lesssim Delta_4` fails: inclusion of moment polytopes is not sufficient
  for asymptotic restriction.
- For `n=3`, generic full-polytope tensors give `M(T)=M(S)` for GL-inequivalent
  generic `T,S`; whether `M(T)=M(S)` implies asymptotic equivalence is open
  (and not claimed).

---

## 7. Balanced matched-flat pairs and exact table (R18GAUGE-10/11/12)

**Balanced 1-uniform rigidity (proved).** If `T,S` are balanced
(`rho_i=I_{d_i}/d_i`) and `S=(x A_i)T` with `A_i in GL`, tracing out all
parties but `i` gives `A_i I A_i^* = c_i I`, i.e. `A_i A_i^* = c_i I`; polar
decomposition makes every `A_i` a nonzero scalar times a unitary. Thus on
balanced tensors GL-equivalence equals LU-equivalence up to scalar; non-LU
implies non-GL and (for concise equal-dim tensors) single-copy
restriction-incomparability.

Exact PT-rank certificates: `T_trivial` and `T_pauli` are balanced; partial
transpose rank of `rho_{01}` is `4` vs `16` (so not LU, hence not GL). PT rank
is **not** GL-invariant: the spectator filter `diag(1,2,1,1)` on party 2 of
`T_trivial` changes PT-rank(`rho_{01}`) from `4` to `16`; thus rigidity, not PT
alone, supplies non-GL. (D4/Q8 LU equivalence is cited from committed
`R17REG-07`; D4/Q8 is a negative result, not a separation.)

Master table (all profiles exact in-lane; `CVZ` values are lower quantum
functionals and, on flat pairs, also laminar upper values; for `n=3` all `theta`):

| tensor/pair | arity/dims | support | profile ranks | all flat | CVZ uniform-all bits | `M/Delta` status | spectral status |
|---|---|---|---|---|---|---|---|
| `Delta_4=U_4` | 3/(4,4,4) | 4 | `[4,4,4]` | yes | `2` | `p4 in Delta(Delta_4)`; paired with `M_2` | separator iff `omega>2` (inherited) |
| `M_2` | 3/(4,4,4) | 8 | `[4,4,4]` | yes | `2` | `p4 notin Delta(M_2)` (cited Thm 1.4) | iff `omega>2` |
| `A_trivial` | 3/(4,4,4) | 16 | `[4,4,4]` | yes | `2` | GL to `Delta_4` (Fourier) | inherits |
| `A_pauli` | 3/(4,4,4) | 16 | `[4,4,4]` | yes | `2` | GL to `M_2` (Wedderburn) | inherits |
| `Y_3=Delta_3` | 3/(3,3,3) | 3 | `[3,3,3]` | yes | `log2(3)` | paired `U_3`, equality open | iff `R~(U_3)>3` (inherited) |
| `U_3=cw_2` | 3/(3,3,3) | 6 | `[3,3,3]` | yes | `log2(3)` | equality open | iff `R~(U_3)>3` |
| `D_2` | 3/(2,2,2) | 2 | `[2,2,2]` | no (`{1/3,2/3}`) | `1` | `lambda=(1/2,1/2,1/2) in Delta(D_2)` | separated from `W_3` by uniform CVZ |
| `W_3` | 3/(2,2,2) | 3 | `[2,2,2]` | no (`{1/3,2/3}`) | `log2(3)-2/3` | `lambda notin Delta(W_3)` (WDGC13) | separated |
| `T_trivial/T_pauli` | 4/(4,4,4,4) | 16 | `[4,4,16,4,16,4,4]` | yes | `18/7` | equality open; PT rank 4 vs 16 | all CVZ values equal; no known separator |
| `OA_plus/OA_minus` | 4/(4,4,4,4) | 16 | `[4,16,16,4,16,4,4]` | yes | `20/7` | equality open; non-LU 256 vs 208 cited | all CVZ equal; no known separator |
| `K_4` | 4/(4,4,4,4) | 16 | `[4,4,16,4,4,4,4]` | yes | `16/7` | not matched to D4/Q8 | `Q~=4, R~=16` cited |
| `D_4/Q_8` group tensors | 4/(8,8,8,8) | 512 | `[8,8,20,8,8,8,8]` | no (mask 5) | n/a non-flat | LU-equivalent (cited): equal `B,M`, all spectral | negative, no separation |

Additional exact values on `T_trivial/T_pauli`: uniform singleton CVZ `2` bits,
uniform two-two CVZ `10/3` bits; `OA+/-`: singleton `2`, two-two `4` bits.
For `n=4`, crossing non-laminar upper quantum functionals are order-dependent
and not spectral points (known BCFLN/CVZ); the table's "all CVZ equal" refers to
lower functionals all `theta` and upper functionals for laminar `theta`, which
are the spectral ones.

---

## 8. Negative results and open/conditional distinctions

- **D4/Q8 (negative):** support-512 group tensors are LU-equivalent (committed
  exact `Q(sqrt2,i)` unitary), so equality of profiles is explained by LU
  equivalence; no `M`-vs-spectral separation. Distinct from Round-18
  `algebraic_sep` support-`d^2` duplicated-output `T_{G,alpha}` family.
- **OA± (open):** matched maximal-rank flat profiles, exact CVZ equality
  `20/7` bits, cited non-LU degree-4 invariant `256` vs `208`; `M(OA+)=M(OA-)`
  is open and no spectral separator is known.
- **Y3/U3 (open):** matched flat `[3,3,3]`; all CVZ values equal `log_2 3`;
  separator iff `R~(U_3)>3` (inherited; `omega>2` sufficient); no claim.
- **T_trivial/T_pauli (open):** matched flat profile and equal CVZ values;
  non-GL by PT+rigidity; `M/Delta` equality open; no spectral separator.
- **Delta4/M2 (conditional):** `M/Delta` differ conditional on external
  Theorem 1.4; no spectral separator unless `omega>2`; if `omega=2`, all
  universal spectral points agree while `M/Delta` differ, so at this pair `M`
  is strictly finer than the asymptotic-spectrum value vector.

---

## 9. Connections to `omega>2`, orbit-supremum functionals, balanced pairs, coherent extraction

- **`omega>2` (R18GAUGE-13):** On `Delta_4/M_2`, universal spectral point
  separator iff `omega>2` (inherited Round-17 reduction; gap `2^{omega-2}`).
  `Delta_4 lesssim M_2` (Strassen `Q~(M_2)=4`) holds; reverse implies
  `2^omega <= 4`, so `omega=2`. Conditionally on `omega>2`, `M_2 lesssim
  Delta_4` fails while `Delta(M_2) subsetneq Delta(Delta_4)` holds.
- **Orbit-supremum functionals (R18GAUGE-02):** all continuous
  `F_psi(T)=sup_{g in GL} psi(B(gT))` are `M`-determined; CVZ lower `E_theta`
  (all `theta`) and singleton upper are orbit-supremum; upper non-singleton
  laminar quantum functionals are spectral but not shown orbit-supremum, and
  crossing upper functionals are non-spectral/order-dependent. Whether `M(T)=M(S)`
  forces equality at **all** universal spectral points is OPEN-G1 (true for
  `n=2` via rank; conditional on the quantum-simplex equality for general `n`).
- **Balanced/matched pairs:** all constructive spectral values (cut ranks/gauge
  points, all lower CVZ, laminar upper CVZ on flat pairs) are blind on
  `Delta_4/M_2`, `T_trivial/T_pauli`, `OA+/-`, `Y3/U3`; certified separations
  are orbit inequivalence/rank or `M/Delta` (conditional on external Thm 1.4).
- **Coherent extraction (R18GAUGE-14):** `Q` and `Q~` are not spectral points
  (`Q~` fails multiplicativity, witness `M_2`); `Q_M` is basis-dependent and
  not restriction-monotone. Exact cube bracket for `c=(729/16)^{1/3}`:
  `3571652/10^6 < c < 3571653/10^6`, `c^2>6` (`531441>55296`). On
  `T_trivial/T_pauli`, committed siblings prove `Q(T_pauli)=2`,
  `Q(T_trivial)=2`, and conditional on Kleinberg `arXiv:1605.08416v1` both have
  `Q~_M=c` and `Q~ in [c,4]`. On the 3-party algebra pair `A_trivial~Delta_4`
  vs `A_pauli~M_2`, `Q` differs (`4` vs at most `3`) and `M/Delta` differs,
  but no `Q~` separation follows. `M/Delta` determining `Q~` is not claimed.

---

## 10. Primary sources with exact versions, URLs and theorem labels

All fetched before lane edits; full metadata/response ids/snippet hashes in
`data/results.json["primary_sources"]`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31-79; DOI `10.1090/jams/996`;
   `https://arxiv.org/abs/1709.07851`; fetched ar5iv HTML response
   `my0sixfgfxjzsv`. Used: Theorem 1.1, Example 1.4, Proposition 1.6, Sec. 1.3,
   Definition 3.15/3.16, Theorem 3.30, Corollary 3.31.
2. **VBCLNWZ25** — M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer,
   M. Walter, J. Zuiddam, *The moment polytope of matrix multiplication is not
   maximal*, `arXiv:2503.22633v1` (28 Mar 2025); DOI
   `10.48550/arXiv.2503.22633`; `https://arxiv.org/abs/2503.22633`; fetched HTML
   response `my0sizo1nmixe4`. Used: Definition 1.1, Theorem 1.2, Theorem 1.4,
   Theorem 1.9, Proposition 2.7, Example 4.4, Corollary 4.7, Sec. 1 statements
   `Delta(U_4)=Delta(full)`, generic full polytope, reverse implication false.
   Unrefereed v1 preprint; `p4 notin Delta(M_2)` is conditional on it.
3. **WDGC13** — M. Walter, B. Doran, D. Gross, M. Christandl, *Entanglement
   Polytopes: Multiparticle Entanglement from Single-Particle Information*,
   `arXiv:1208.0365v4` (14 Nov 2014); Science 340(6137) (2013) 1205-1208; DOI
   `10.1126/science.1232957`; `https://arxiv.org/abs/1208.0365`; fetched ar5iv
   HTML response `my0sn4untt22rb`. Used: three-qubit polytopes (W upper pyramid,
   GHZ entire polytope), supplementary criterion (S4), lower/upper pyramid
   discussion. Inequality `lambda_1+lambda_2+lambda_3>=2` read from the
   published classification; not re-proved here.
4. **BCFLN26** — M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer,
   *On quantum functionals for higher-order tensors*, `arXiv:2604.18283v2`
   (18 Sep 2026); DOI `10.48550/arXiv.2604.18283`; abstract response
   `my0sivo3x38rsw`. Context only (laminar/non-crossing spectral extensions);
   not a proof premiss.
5. **VZ26** — J. Zuiddam, *The asymptotic spectrum of tensors is connected*,
   `arXiv:2611.34664v1` (25 Nov 2026); DOI `10.48550/arXiv.2611.34664`; abstract
   response `my0sixjqlxulfo`. Context only.
6. **Carried/unrefetched:** Strassen 1988/1987 (`Q~(M_2)=4`, `R~(M_2)=2^omega`)
   and Kleinberg `arXiv:1605.08416v1` (`Q~_M=9/2^{4/3}`) are carried via
   committed Round-17/18 text and secondary citations; recorded as unverified
   primary metadata in this lane.

Quote hashes in results are SHA-256 over the declared ASCII snippets listed in
`primary_sources[*].verified_ascii_snippet_sha256`; they are provenance checks
for the lane's recorded snippets, not full-document hashes.

---

## 11. Open ledger and residual risks

Open:
- **OPEN-G1** Does `M(T)=M(S)` imply `F(T)=F(S)` for every universal spectral
  point? (`n=2` yes; `n=3` conditional on quantum-simplex equality; general
  open.)
- **OPEN-G2** Is `Delta(S) subseteq Delta(T) => S lesssim T`? (Necessary
  direction false by Theorem 1.9; sufficiency open and fails conditionally on
  `omega>2` for `Delta_4/M_2`.)
- **OPEN-G3** `M(T_trivial)=M(T_pauli)`? (B/CVZ equal, orbit non-LU, no exact
  `M` point separates them.)
- **OPEN-G4** `M(OA_plus)=M(OA_minus)`?
- **OPEN-G5** `M(Y_3)=M(U_3)`? (iff `R~(U_3)>3`, `omega>2` sufficient.)
- **OPEN-G6** Construct a universal spectral point separating `Delta_4/M_2`
  (equiv. `omega>2`) or prove none.
- **OPEN-G7** Does `M/Delta` determine `Q~`/asymptotic restriction on balanced
  classes?
- **OPEN-G8** Exact coherent `Q~(T_pauli), Q~(T_trivial)` in `[9/2^{4/3},4]`;
  non-cut spectral points.

Residual risks are recorded in `data/results.json["residual_risks"]`, notably:
unrefereed `2503.22633v1` Theorem 1.4; WDGC13 classification input; carried
Strassen/Kleinberg values; cited D4/Q8 LU unitary not recomputed; crossing upper
quantum functionals excluded (non-spectral); finite caps only; no priority or
novelty over CVZ, Strassen, VBCLNWZ25, WDGC13, BCFLN, VZ26 or committed sibling
lanes is claimed.

---

## 12. Reproducibility

```
python3 -m experiments.round18_gauge_reformulation.run_all
python3 -m pytest -q tests/test_round18_gauge_reformulation.py
```

Runner writes deterministic `data/results.json` and `manifest.json`
(`sort_keys=True`, `indent=2`, trailing newline), 20 checks (`C01`–`C20`),
0 failures, no floats in results, source/result SHA-256 and byte counts in
`manifest.json`. Owned files: `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`, `manifest.json`, `data/results.json`;
tests `tests/test_round18_gauge_reformulation.py`.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

The balanced 1-uniform rigidity lemma in Section 7 is **refuted**: GHZ_3/GHZ_4 have invertible nonunitary local stabilizers (R18AR-04). Use R18AR-06 determinant factor pattern and R18AR-08 full-rank singleton rigidity for non-GL/incomparability of specific matched pairs; PT rank remains LU-only and not GL-invariant.
