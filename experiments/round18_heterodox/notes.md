# Round-18 lane `round18_heterodox` — independent heterodox audit

Owner: `round18-heterodox` · prefix `R18HET-` · round 18 ·
directory `experiments/round18_heterodox/` ·
runner `python3 -m experiments.round18_heterodox.run_all` ·
tests `python3 -m pytest -q tests/test_round18_heterodox.py` ·
base/audited head `fe1be4a`.

This lane is the standing independent heterodox auditor for goal
`my0rmxio-n1hkoc`. It owns only `experiments/round18_heterodox/**` and
`tests/test_round18_heterodox.py`. Committed sibling lanes and root documents
are read at most as text/JSON/TSV for provenance hashing; they are never
imported, executed or edited. All lane arithmetic is exact (`int`,
`Fraction`, `Q(sqrt(2))`, `GF(2)` bit masks, exact two-term logarithm lattice
`a + b*log_2(3)`); there are no floats, RNG, clocks, third-party libraries or
sibling imports. Bounded searches certify finite facts only.

---

## 0. Executive summary — why the program may be asking the wrong question

The Round-17/Wave-9 program is careful and largely correct as a body of exact
finite certificates. The heterodox verdict is nevertheless that its *central
framing question* — "does the complete labeled bipartition spectral profile
`B(T)` determine geometric tensor prices / asymptotic restriction?" — is the
wrong question, for five structural reasons that this lane states sharply and
backs with exact counterexamples:

1. **Gauge mismatch (definitional).** `B(T)` is only `G_U`-invariant
   (local-unitary). Restriction-monotone spectral points and geometric prices
   are `G_GL`-invariant. Once `B`-fibers contain `GL`-inequivalent tensors,
   determination by `B` fails *by definition*. For `n >= 3` such fibers are
   generic (for 3 qubits `B` carries 3 real marginal-spectrum parameters while
   the local-unitary moduli space is 5-dimensional; Acín et al.
   `quant-ph/0003050`). The "unconditional separation" is therefore a
   gauge-mismatch illustration, not an irreducible-structure theorem.
2. **The unconditional example is the classical GHZ/W dichotomy.** The exact
   `B`-matched pair `D_2 = |000> + sqrt(2)|111>` and
   `W = |011> + |101> + |110>` is separated by the Cayley `2x2x2`
   hyperdeterminant (1845): `Det(D_2) = 2 != 0`, `Det(W) = 0` (normalised
   three-tangles `8/9` vs `0`, Coffman-Kundu-Wootters 2000), and therefore by
   the CVZ quantum functional (`F_theta(D_2) = 2` vs
   `F_theta(W) = (27/4)^{1/3}`). This is the textbook GHZ-vs-W SLOCC/LU
   distinction, not a new geometric phenomenon.
3. **`P_theta` is a scalar multiple of one CVZ spectral point.** On every
   3-point star metric `D_ab = p_a + p_b`, `L = sum p`, `theta = p/L`, the
   declared geometric price satisfies exactly
   `H(T;x) = delta_X(S) log_2 F_{theta|_S/e_S}(T_S) = L log_2 F_theta(iota_S T)`.
   The geometry contributes only the scale `L` and the weights `theta`; the
   invariant content is one CVZ quantum functional. The "unconditional
   finite-metric geometric-price separation" adds nothing beyond the CVZ
   GHZ/W separation.
4. **Abstract geometric prices are rigid.** Under `A1, A2, A5, TB + HL/A6`
   every abstract Minkowski-additive price equals mean width `W_2` (the
   program's Conjecture-F theorem). The abstract price class is a
   1-dimensional cone, so there is no room for an independent family of
   geometric prices. Combined with (3), the "geometric price" programme is
   exhausted by mean-width rigidity and CVZ/support spectral points.
5. **The bounded/balanced campaign has already reduced to `omega > 2`.** On
   the balanced all-cuts-flat locus every constructive spectral point (CVZ
   quantum, cut-rank/gauge, support, slice) is provably blind. The certified
   separations there are exact tensor rank (`Y_3 = 3` vs `U_3 = 4`;
   `T2_m = 2^{n-1}` vs `T1_m >= 2^{n-1}+1`), i.e. orbit-level GL invariants
   that are monotone but not spectral points. The only spectral-point / GP
   separator for `Delta_4/M_2` exists iff `omega > 2` (Round-17 `realize`);
   continuing finite `B`-matched searches will keep producing orbit
   inequivalence rather than price/resource separations.

High-value redirected question: **treat the locally filtered spectral region
`M(T) = closure B(GL.T)` (equivalently the entanglement polytope `Delta_T`) as
the gauge-correct object, and ask whether `Delta_T` determines all universal
spectral points / the asymptotic restriction preorder.** On the central
balanced pair that question is equivalent to `omega > 2`.

---

## 1. Audit scope, method and provenance

Scope: `ROUND18_BRIEF.md`, `GOAL_SPEC.md` (G1–G13),
`report_round17.md`, `manuscript_round17.md`, `claims.tsv`; key lanes
`round17_pauli`, `round17_tcsf`, `round17_coherent`, `round17_balcon`,
`round17_wave9_audit`; supporting lanes `round17_geoexist`, `round17_uncond`,
`round17_ca`, `round17_ca_level5`, `round17_realize`, `round17_fourparty`.
Read-only SHA-256 hashes of 25 target artifacts are recorded in
`data/results.json.audited_target_sha256` and `manifest.json`.

Startup primary-literature search/fetch response ids (obtained before any
edit): search `my0rr66j0gdjzk`, fetch `my0rr9k0n89mla`, CVZ HTML
`my0rrj3g99tt13`. Exact source versions/URLs/theorem labels and quote
SHA-256s are in `data/results.json.primary_sources`.

Exact method: all concrete counterexamples and identities are recomputed in
`core.py` from definitions; 22 deterministic checks (`C01`–`C22`) run in
`run_all.py` with 0 failures.

---

## 2. Definition audit and the gauge mismatch

`B(T) = (Spec rho_A(T))` over all nonempty proper labeled cuts; `rho_A =
Tr_{A^c}|T><T|/<T,T>`; `G_U = prod U(V_i)` acts by local unitaries;
`G_GL = prod GL(V_i)` by local invertible maps; `M(T) = closure{B((A_1 x ...
x A_n)T) : A_i in GL}`; spectral point `F` is restriction-monotone,
tensor-multiplicative, direct-sum-additive, normalised `F(<n>) = n`; price
`H = log_2 F`.

Key structural facts (certified or elementary):

- `B(T)` is `G_U`-invariant, **not** `G_GL`-invariant. Under an invertible
  filter `A_i`, `rho_i((x_j A_j)T) = A_i rho_i(T) A_i^dag / tr`, whose
  spectrum generally changes.
- All restriction-monotone prices/spectral points are `G_GL`-invariant
  (because `S <= T` and `T <= S` by invertible local maps force equality).
- Thus whenever a `B`-fiber contains `GL`-inequivalent tensors, there exist
  `GL`-invariant quantities that differ on the fiber. The program's
  unconditional counterexample uses exactly such a fiber.
- For `n = 2` `B` is the Schmidt spectrum, which does determine the `LU` class
  and (since every 2-party spectral point is matrix rank) all prices; so the
  determination statement is true in the trivial bipartite endpoint and the
  failure is a genuine `n >= 3` phenomenon.
- For `n = 3` (three parties) `B` is exactly the triple of one-party marginal
  spectra: 3 real parameters (one eigenvalue per party's 2x2 reduced state).
  The local-unitary moduli space of generic pure 3-qubit states is
  5-dimensional (Acín-Andrianov-Costa-Jané-Latorre-Tarrach 2000, five
  entanglement parameters). Hence `B` is incomplete by construction; it omits
  relative alignment/phase data such as the Cayley hyperdeterminant and the
  CKW three-tangle. (`n=3` `B` is "complete over bipartitions" only in the
  literal sense; it is not complete entanglement data.)

Consequence: the determination question is ill-posed unless the observable is
taken to be `M(T)` (or `Delta_T = closure{(r_1(s),...,r_k(s)) : s in
closure(G.T)}`, the entanglement polytope). CVZ quantum functionals are
suprema over `Delta_T`; `B(T)` is one point of `Delta_T` (the identity
filter). Asking whether one point of a polytope determines a maximum over the
polytope has a generically negative answer by definition. In the exact
`LogF` computation (`C07`), for `D_2` the polytope maximum is `1` bit while
the `B`-point gives only `h(1/3) = log_2 3 - 2/3`; for `W` the `B`-point
already attains the maximum `h(1/3)`.

---

## 3. The unconditional separation is the classical GHZ/W dichotomy

Exact recomputation (`core.hyperdeterminant_report`, check `C02`):

| tensor | `Det` (Cayley hyperdeterminant, unnormalised) | norm^2 | `Det_norm` | three-tangle `tau = 4 Det_norm` |
|---|---|---|---|---|
| `GHZ_3 = |000>+|111>` | `1` | `2` | `1/4` | `1` |
| `W = |011>+|101>+|110>` | `0` | `3` | `0` | `0` |
| `D_2 = |000> + sqrt(2)|111>` | `2` | `3` | `2/9` | `8/9` |

`Det` is the degree-4 `2x2x2` Cayley hyperdeterminant; under local filters it
transforms as `Det((A x B x C)T) = (det A det B det C)^2 Det(T)`, so
`Det != 0` vs `Det = 0` is the `SLOCC`/`GL` orbit dichotomy between the GHZ
and W classes. `D_2 = (diag(1, sqrt(2)) x I x I) GHZ_3` is a `GL`-filtered GHZ
representative chosen so that its marginal spectrum `{1/3, 2/3}` matches
`W`'s (`core.b_profile_report_3qubit`, check `C03`; normalised marginal
spectra: `D_2` and `W` both `{1/3, 2/3}`, `GHZ_3` `{1/2, 1/2}`).

CVZ quantum functional values (exact `LogF`, check `C05`):
`log_2 F_theta(D_2) = 1`, `log_2 F_theta(W) = h(1/3) = log_2 3 - 2/3`, so
`F_theta(D_2) = 2 > (27/4)^{1/3} = F_theta(W)`, log gap
`1 - h(1/3) = 5/3 - log_2 3 = (1/3) log_2(32/27) > 0` (witness `32 > 27`).
The same functional already separates GHZ from W in the CVZ universal-points
framework (CVZ arXiv:1709.07851v3, Theorem 3.30 / Corollary 3.31).

Exact tensor ranks (`core.rank_D2_W_report`, check `C04`): `R(D_2) = 2`
(2-term decomposition and flattening lower bound 2); `R(W) = 3` (party-0
slice space `span{M_0, M_1}` with `M_0 = diag(0,1)`, `M_1 = [[0,1],[1,0]]`,
`det(alpha M_0 + beta M_1) = -beta^2`; the rank-one locus is the single line
`span(M_0)`, so no rank-2 decomposition spans the 2-dimensional slice space;
explicit 3-term decomposition gives `R(W) = 3`). Tensor rank difference proves
non-`GL`-equivalence (rank is `GL`-invariant and restriction-monotone), but
rank is not a spectral point (not multiplicative/additive).

Heterodox conclusion: the "unconditional separation" is fully explained by
the classical GHZ/W hyperdeterminant/three-tangle dichotomy. The program
records `Det(D_2) = 2`, `Det(W) = 0` in `round17_uncond` claim 04, so this is
not a gap; the heterodox point is that the headline "irreducible structure
invisible to complete bipartite information" is an over-description of a
classical invariant that `B` cannot see because `B` is phase-blind marginal
data.

---

## 4. `P_theta` is a rescaling of one CVZ spectral point

`round17_geoexist`/`round17_uncond` declare: for a 3-point metric `D_ab = p_a
+ p_b` (`p_a >= 0`, half-perimeter `L = sum_i p_i`), `theta_i = p_i/L`,
`delta_X(S) = sum_{i in S} p_i`, and
`H(T;x) = delta_X(S) log_2 F_{theta|_S/e_S}(T_S)` with `e_S = sum_{i in S}
theta_i`. Using the CVZ identity `E_theta(iota_S T) = e_S
E_{theta|_S/e_S}(T)` (for 3 parties every cut is a singleton cut), we obtain
`F_{theta|_S/e_S}(T_S) = F_theta(iota_S T)^{1/e_S}`, hence

```
H(T;x) = delta_X(S) * (1/e_S) * log_2 F_theta(iota_S T)
       = (L e_S / e_S) * log_2 F_theta(iota_S T)
       = L * log_2 F_theta(iota_S T).
```

`core.p_theta_rescaling_report` (check `C06`) certifies
`delta_X(S) == L e_S` on all 7 nonempty subsets `S` for four rational star
metrics (`L = 1, 3/2, 2`, and a degenerate boundary metric) and certifies
`H(D_2) = L`, `H(W) = L (log_2 3 - 2/3)`. On the unit equilateral triangle
(`L = 3/2`): `P_theta(D_2) = 3/2`, `P_theta(W) = (3/2) log_2 3 - 1`, gap
`(1/2) log_2(32/27) > 0`. On the smaller `L = 1` triangle (side `2/3`):
`P_theta(D_2) = 1`, `P_theta(W) = log_2 3 - 2/3`, gap `(1/3) log_2(32/27) > 0`.

So the "geometry" contributes exactly the scale `L` and the choice of weights
`theta = p/L`; the invariant content is the single CVZ spectral point
`log_2 F_theta`. The GP1–GP8 axioms are satisfied only because a scalar
multiple of one fixed CVZ point does; no new geometric-price mechanism is
constructed. This is a direct **reduce/encode triviality**.

---

## 5. Abstract geometric prices are rigid (mean width)

The Round-17 Conjecture-F theorem proves: if `f` is a translation-invariant
(A1), Minkowski-additive (A2), segment-law (A5) functional on compact convex
sets in `R^n` (`n >= 2`) with the universal triangle bound (TB) and either
Hausdorff/Lipschitz support-span continuity (HL) or inclusion monotonicity
(A6), then `f = W_2` (normalised mean width). Hence the abstract geometric-price
class is a 1-dimensional cone. There is no independent "geometry" axis on
which `B`-determination could fail beyond `W_2` itself.

Combined with §4: the programme's "geometric price" content decomposes into
(i) the abstract rigidity theorem `f = W_2` (a no-go, not a new family), and
(ii) spectral points such as CVZ `log_2 F_theta` rescaled by geometric factors
`L`. Neither supplies a new invariant of "irreducible structure invisible to
bipartite information".

---

## 6. Asymptotic subrank / restriction: monomial vs coherent, and `Q~` is not a spectral point

Wave-9 headline: for
`T_trivial = sum_{a,b in F_2^2} |a,b,a+b,a+b>` and its Pauli twist
`T_pauli = sum (-1)^{a_1 b_2}|a,b,a+b,a+b>`, coordinate boxes at power `n` are
in bijection with tri-coloured sum-free sets in `F_2^{2n}`; Kleinberg
`arXiv:1605.08416v1` (upper `6 C(m, floor(m/3))`, lower
`C(m, floor(m/3)) * 2^{-sqrt(16 m/3)}` for sufficiently large `m`) gives the
exact displayed-basis asymptotic **monomial** subrank
`Q_M~(T_trivial) = Q_M~(T_pauli) = 2^{2 H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3}`.
Exact recomputation (`C09`): `(729/16)^{1/3}` bracketed by
`3571652/10^6 < c < 3571653/10^6` (integer cubes), `c^3 = 729/16`,
`c = theta^2` with `theta = 3/2^{2/3}`, `c > sqrt(6)`, `c > 3`, `c < 4`;
`theta^2 = c` exact; binomial diagnostic `C(2n, floor(2n/3))^{1/n} < c`
(`16^n C^3 < 729^n`) for `n = 1..12`. The `n = 2`, `r = 6` witness
`A = [0,1,4,6,9,10]`, `B = [0,2,8,11,14,15]`, `C = D = [0,3,5,7,12,13]` is a
valid tri-coloured sum-free set with Pauli coefficients `[1,1,1,-1,-1,1]`
(`C10`).

Heterodox critique:

- `Q_M` is a coordinate-box (monomial) quantity. `round17_coherent` claim 04
  gives an exact counterexample to its invariance: with
  `A = [[1,1],[1,2]]`, `A^{-1} = [[2,-1],[-1,1]]`,
  `T = (A^{x3})<2>_3` has full support with positive entries
  `2,3,3,3,5,5,5,9`, `Q_M(T) = 1` in the standard basis, yet
  `(A^{-1})^{x3} T = <2>_3`, so coherent `Q(T) = 2`
  (`core.coherent_counterexample_report`, check `C11`). Thus `Q_M`—and hence
  `Q_M~`—is **basis-dependent and not even restriction-monotone**.
- Therefore the exact value `9/2^{4/3}` is a theorem about a **combinatorial
  constant of tri-coloured sum-free sets in `F_2^{2n}`**, not about a tensor
  invariant. It is one lower-bound inequality `Q~ >= Q_M~`; the coherent gap
  `[9/2^{4/3}, 4]` is untouched.
- The program itself records that asymptotic subrank `Q~` **fails
  multiplicativity** (`R17BALCON-09`, witness `M_2 = <2,1,1> x <1,2,1> x
  <1,1,2>`, `Q~(M_2) = 4 > 1`), so `Q~` is not a universal spectral point.
  Hence the Round-18 campaign target "attack `Q~ > 9/2^{4/3}`" does not target
  a spectral point or geometric price: even an exact `Q~` would not by itself
  yield a price separator.

---

## 7. Noncommutativity and twisted pairs: orbit inequivalence is not a cost

`T_trivial` and `T_pauli` (`core.twisted_invariants_report`, checks `C12`–`C14`):

- both have identical complete labeled 14-cut profiles
  `[4,4,16,4,16,4,4]` for canonical masks `[1,3,5,7,9,11,13]`, complement
  pairs equal, balanced (`rho_i = I_4/4`, singleton Gram `4 I_4`);
- `rho_01 = Tr_{23}|T><T|` has rank `4`, trace `16` for both; partial
  transpose of `rho_01` on party 0 or 1 has rank `4` (trivial) vs `16`
  (Pauli), certifying non-`LU`;
- twisted group algebras: `C^4` (trivial/alternating) vs `M_2(C)` (Pauli),
  i.e. the classical Brauer class of the `Z_2 x Z_2` cocycle.

New exact witness (`C14`): partial-transpose rank is **not** a `G_GL`
invariant in the 4-party setting. Applying an invertible filter
`diag(1,2,1,1)` (or `diag(1,1,3,1)`, etc.) on spectator party 2 to
`T_trivial` changes `PT-rank(rho_01)` from `4` to `16`, the same value as for
`T_pauli`. So PT rank is only an `LU` invariant; it is not a restriction
monotone or resource cost. The program's non-`GL` claim is valid only via the
1-uniform rigidity lemma (balanced tensors: any local invertible map between
them is a scalar times a local unitary), and even then it is **orbit
inequivalence**, not a monotone/price separation. On this pair `R = R~ = 16`
for both and every constructive class-K spectral point takes equal values, so
the "noncommutativity resource cost" campaign is vacuous on this witness.

---

## 8. Balanced/flat locus, `Delta_4/M_2`, and the `omega > 2` reduction

On balanced all-cuts-flat matched-`B` pairs (`Delta_4/M_2`, `Y_3/U_3`,
`T_trivial/T_pauli`, `T1_m/T2_m`) every CVZ quantum functional equals
`sum_b theta_b log_2 r_b` (because the identity filter attains the maximal
entropy `log_2 d_i` on every marginal and entropy is bounded above; e.g. the
program's `R17GEO-16` balanced constancy and `R17BALCON-11` class-K
blindness). Exact class-K values recorded by the program: twisted uniform-7
`18/7`, `2|2` `10/3`, singletons `2`; `OA` uniform-7 `20/7`, `2|2` `4`,
singletons `2`.

Certified separations on the balanced locus are orbit-level:
`Y_3` vs `U_3` exact ranks `3` vs `4`; `Delta_4` vs `M_2` ranks `4` vs
`[5,7]`; the all-`n` family `T2_m` vs `T1_m` ranks `2^{n-1}` vs
`[2^{n-1}+1, 2^n]`. Tensor rank is monotone but not a spectral point.
`round17_realize` proves existence of a GP1–GP7 balanced matched-`B`
separator for `Delta_4/M_2` iff `omega > 2`; `Y_3/U_3` under `omega > 2`;
`T1_m/T2_m` is a controlled shared-party Bell lift of the 3-party `M2/Delta_4`
seed (`A` splits), so it inherits the condition and is not an irreducibly
`n`-party phenomenon.

Heterodox consequence: the bounded matched-`B` separation campaign has
reached the boundary of what is provable without `omega > 2` or an explicit
exotic universal spectral point (no construction exists; only abstract 2026
preprint existence is cited). Repeated finite searches will keep finding
orbit inequivalence, not price/resource separation.

---

## 9. Cellular-spacetime observables and resource costs

Exact N=5 recomputation (`core.ca_static_causal_report`, check `C15`):
Rule-150 transfer polynomial `P = 1 + S + S^{-1}` has order `d(5) = 3`.
`T_{150,5,1}` and `T_{150,5,2}` are **distinct tensors** (both support size
32) whose labeled matroid connectivity `lambda(A)` agrees on all `1022`
nonempty proper cuts of the 10 spacetime legs (`B <-> lambda`). Minimising
radius-one presentation depth over all `256` radius-one ECA rules (depths
`0..4`, cap not hit) gives minimal depth `1` for `T_{150,5,1}` and `2` for
`T_{150,5,2}`.

Heterodox critique:

- The two tensors are different; matched `B` does not force matched tensor.
- Minimal depth is a minimum over the declared layered radius-one CA
  presentation class, not a property of the spacetime tensor. A different
  radius, circuit model or presentation class can change the cost. Without a
  static-to-causal bridge (proved absent in the additive ring-CA class, since
  `B <-> lambda` forces every `B`-factorizable price to match), the
  Rule-150 "separation" is a **presentation-complexity** statement, not
  "structure invisible to bipartite information".
- Campaign 4 (cellular spacetime) is therefore substantive only if re-scoped
  as a circuit/presentation complexity question with an explicit bridge, or
  extended outside the additive/cut-determined class where `B` is not
  equivalent to `lambda`.

---

## 10. Hidden-assumption census

- **H1** `B` is treated as complete bipartite information for a `G_GL`-invariant
  question; `B` is only `G_U`-invariant.
- **H2** for `n = 3`, `B` is treated as complete; it is 3 marginal spectra vs
  5-dimensional LU moduli and omits the hyperdeterminant/three-tangle.
- **H3** `P_theta` is treated as an independent geometric-price construction;
  it equals `L log_2 F_theta`.
- **H4** non-`GL`/non-`LU` orbit inequivalence is treated as a resource cost;
  a monotone/spectral point must still be exhibited.
- **H5** displayed-basis monomial box maxima are treated as coherent `Q~`;
  `Q_M` fails `GL` invariance and monotonicity.
- **H6** the abstract geometric-price axioms are assumed to leave room for
  many prices; they force `W_2`.
- **H7** minimal CA depth/volume are treated as intrinsic spacetime-tensor
  costs; they are minima over a declared presentation class.
- **H8** balanced `Delta_4/M_2` geometric-price separation is treated as an
  independent geometric question; it is equivalent to `omega > 2`.
- **H9** the all-`n` `T1_m/T2_m` family is treated as irreducibly `n`-party;
  it is a controlled Bell lift of the 3-party `M2/Delta_4` seed.
- **H10** finite exact scans are assumed to constrain asymptotic invariants;
  they certify finite facts only.

## 11. Conflation-risk register

- **C1** `B(T)` vs `M(T)` (one marginal point vs whole filtered region /
  entanglement polytope).
- **C2** `Q_M~` vs `Q~` (basis-dependent monomial constant vs coherent
  asymptotic subrank).
- **C3** orbit inequivalence vs monotone separation.
- **C4** LU invariant vs GL invariant vs spectral point (PT rank is not
  `GL`-invariant; exact spectator-filter witness).
- **C5** geometric price `P_theta` vs CVZ spectral point `F_theta`.
- **C6** abstract mean-width `W_2` vs source Euclidean price `P_E`
  (existential/non-canonical).
- **C7** presentation-class cost vs tensor invariant.
- **C8** labeled cut-count conventions (7 unordered canonical masks vs 14
  ordered complement pairs).

## 12. Redirected questions (high-value)

- **Q1** Is `M(T) = closure B(GL.T)` (or `Delta_T`) a complete invariant for
  all universal spectral points / asymptotic restriction? (Gauge-correct
  replacement for `B`; open on the balanced locus and reduces to `omega > 2`
  for `Delta_4/M_2`.)
- **Q2** Does `Delta_T` determine the asymptotic restriction preorder?
  (Classical GIT-flavoured moment-polytope question.)
- **Q3** Find an explicit universal spectral point (or prove none exists)
  separating `Delta_4` from `M_2` inside the all-cuts-flat balanced locus;
  equivalent to `omega > 2`.
- **Q4** Does noncommutativity of `C^omega[G]` produce a restriction-monotone
  cost, or only LU/GL orbit inequivalence? (No monotone known; classical
  Brauer-class invariant.)
- **Q5** Is there a genuine static-to-causal bridge (a restriction-monotone
  quantity equal to a realization cost asymptotically)? (Open; current costs
  are presentation-relative.)
- **Q6** For `Q~`, find a coherent construction beating the monomial rate
  `9/2^{4/3}`, or prove equality; separate from the spectral-point question
  because `Q~` is not multiplicative.
- **Q7** The 3-qubit classification is classically closed (AAJT 5 parameters,
  CKW three-tangle, Cayley hyperdeterminant); the open frontier starts at
  balanced `d = 3` or `n >= 4`.

## 13. Campaign classification (substantive vs vacuous/conditional)

| Round-18 campaign | verdict | reason |
|---|---|---|
| 1. Coherent extraction / `Q(T_pauli)=2`, `Q~>9/2^{4/3}` | partially substantive, low ceiling | finite subrank bounds valid; headline exact value is monomial `Q_M~`, coherent `Q~` open; strict `>` needs coherent improvement |
| 2. Algebraic separation (connected balanced distinct asymptotic classes) | partially substantive, conditional | orbit/rank separation real; distinct asymptotic restriction classes and "noncommutativity cost" not established; all constructive points blind |
| 3. New tensor geometry / monotones / spectral points | substantive only as no-go or moment-polytope question | abstract prices collapse to `W_2`; constructive points blind on flat balanced pairs; `Q_M~` not invariant |
| 4. Cellular spacetime matched-spectra different costs | substantive only as presentation complexity | Rule-150 depth/volume separations exact but presentation-relative; `B <-> lambda` no-go; no static-to-causal bridge |
| 5. Matrix multiplication `omega > 2` | substantive, load-bearing open problem | balanced GP1–GP7 separator for `Delta_4/M_2` iff `omega > 2` |
| 6. Independent heterodox audit | substantive at meta level | gauge-correct definitions, classical priors, exact counterexamples, redirected-question ledger |

## 14. Primary-source and novelty verification

Fetched and verified in this lane (exact URLs/versions/theorem labels and
quote SHA-256 in `data/results.json.primary_sources`):

- **CVZ17** Christandl-Vrana-Zuiddam, `arXiv:1709.07851v3` (26 May 2018),
  JAMS 36(1) (2023) 31–79, DOI 10.1090/jams/996. Verified labels: Example 1.4
  (gauge points `zeta_(i)(f) = dim V_i`), Proposition 1.6
  (`Q~(a) = min_xi xi(a)`, `R~(a) = max_xi xi(a)`), Definition 3.32 (quantum
  simplex), Theorem 3.30 (`E^theta = E_theta`), Corollary 3.31 (`F^theta =
  F_theta` universal spectral point), Corollary 5.7 (asymptotic slice rank),
  and `D_{(k-1,1)}` as the generalised W state. The quantum functionals are
  suprema over the entanglement polytope `Delta_t`.
- **KLEINBERG16** Robert Kleinberg, `arXiv:1605.08416v1` (single v1,
  26 May 2016, no journal reference shown, DOI 10.48550/arXiv.1605.08416):
  upper `6 C(n, floor(n/3))`, lower `C(n, floor(n/3)) 2^{-sqrt(16n/3)}` for
  sufficiently large `n`. Unrefereed preprint; threshold unspecified.
- **AAJT00** Acín-Andrianov-Costa-Jané-Latorre-Tarrach,
  `arXiv:quant-ph/0003050v3`, PRL 85 (2000) 1560, DOI
  10.1103/PhysRevLett.85.1560: canonical form uniquely characterized by five
  entanglement parameters; complete 3-qubit classification.
- **CKW00** Coffman-Kundu-Wootters, `arXiv:quant-ph/9907047v2`, PRA 61
  (2000) 052306, DOI 10.1103/PhysRevA.61.052306: three-way tangle invariant
  under qubit permutations; GHZ nonzero, W zero.
- Not re-fetched: Strassen 1988/1991 (quoted via CVZ17), and the 2026
  preprints (VZ26/ALP26/BCFLN26/SDW26 etc.) relied on for asymptotic-rank /
  exotic spectral-point statements. Recorded honestly as carried/unverified.

Novelty verdict: the load-bearing mechanisms of the audited program are prior
or classical (Cayley hyperdeterminant 1845; GHZ/W SLOCC classes DVC 2000 /
AAJT 2000 / CKW 2000; CVZ quantum functionals 2017/2023; Kleinberg/KSS
tri-coloured sum-free rate 2016/2018; classical support-function convex
geometry). The program's novelty is at most in exact finite certificates,
packaging and carefully scoped negative results; no priority is claimed by
this lane.

## 15. Audit verdict ledger

23 audited target claims (`data/results.json.verdict_ledger`): all are
`confirmed` or `confirmed_with_qualification` / `confirmed_with_reframing` /
`confirmed_with_counterexample`; **0 refuted**. The heterodox content is
re-framing plus exact counterexamples/clarifications; the program's own
scoped claims are not refuted. Notable qualifications: `P_theta` is a
rescaling of CVZ `F_theta`; the unconditional `D_2/W` separation is the
classical GHZ/W dichotomy; `Q_M~` is basis-dependent monomial; PT rank is not
`GL`-invariant (spectator-filter witness); Rule-150 costs are
presentation-class relative.

## 16. Honest limits and residual risks (of this audit)

- 2026 preprints not re-fetched; statements resting on them are carried.
- Strassen 1988/1991 verified only through CVZ17.
- The 3-param vs 5-dim incompleteness uses the AAJT theorem statement rather
  than a symbolic Jacobian rank computation in this lane.
- The audit does not refute the program's scoped claims; some of the
  qualifications (local-filtering loophole, class-K blindness, no
  static-to-causal bridge) are already stated by the program itself; this
  lane sharpens and consolidates them with exact witnesses.
- CA check is N=5 only; finite bounded enumeration.
- `Q~`, `omega > 2`, `R~(U_3) > 3`, `R~(T1_m)`, source `P_E` and exotic
  spectral points remain open; no separator is claimed here.

## 17. Reproducibility

```
python3 -m experiments.round18_heterodox.run_all     # writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_heterodox.py  # lane tests
```

Deterministic (`sorted keys`, `indent=2`, trailing newline), 22 checks, 0
failures; results hash/bytes recorded in `manifest.json`. Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; tests
`tests/test_round18_heterodox.py`.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

The balanced 1-uniform rigidity lemma is **refuted** by GHZ_3/GHZ_4 nonunitary stabilizers (R18AR-04); PT rank is LU-only. T_trivial/T_pauli non-GL uses R18AR-06/08 determinant and full-rank singleton rigidity.
