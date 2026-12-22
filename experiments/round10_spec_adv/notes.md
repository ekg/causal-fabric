# Round-10 lane W16 `qca-spec-adv` — adversarial specification / axiom audit

Owner: `round10-qca-spec-adv` (`experiments/round10_spec_adv/`,
`tests/test_round10_spec_adv.py`).  Labels used: **proved**,
**independently reproduced**, **numerically supported**, **conjectural**,
**refuted**.

This lane audits the eleven merged Round-10 wave-1 lanes (`qca-model`,
`qca-nosignal`, `sr-discrete-boost`, `sr-continuum-limit`, `qca-dirac`,
`qca-doubling`, `qm-hilbert-born`, `qm-stabilizer-clifford`,
`qca-entanglement-geometry`, `relativistic-objects`, `qca-bench`).  It is
**read-only** with respect to every other lane: no other lane's files are
modified, and no certificate below is obtained by calling an audited lane's
code.  Every audited quantity is recomputed with this lane's own exact
implementations.

Arithmetic: exact `Q` (`fractions.Fraction`), exact `Q(i)`, exact small
quadratic fields `Q(sqrt(d))` (used for `Q(sqrt(369/625))` and `Q(sqrt2)`),
exact truncated univariate and bivariate formal power series over `Q`, and
exact `GF(2)` linear algebra.  No floating point appears in any certificate.

## 1. Definitions and audit method

* **Declaration table** (Section 2 of `core.audit_conventions`): for each
  wave-1 lane the seven declared model fields (local dimension, lattice and
  boundary, locality, Fourier/symbol convention, units, arithmetic field) are
  recorded together with a whitespace-normalised evidence anchor that is
  machine-checked to occur in the lane's own `notes.md` / `claims.tsv` /
  `manifest.json` / `*.py`.  All anchors resolve (`convention_anchor_missing
  = 0`); fields marked `declared: false` are genuinely absent from that lane
  (`qca-nosignal` symbol and units, `qm-stabilizer-clifford` units).
* **Verdict vocabulary** (lanes, exactly one per audited item):
  * `consistent` — the two lanes' statements agree exactly after the declared
    identifications;
  * `needs_qualification` — internally consistent but a reader must not
    compare numbers/statements across lanes (or read a formula at fixed
    parameters) without the stated correction;
  * `counterexample_found` — an audited statement is false as written, with an
    exact witness.
* **Independent re-derivation** (Section 4): each audited formula is derived
  again from its defining equation (e.g. the dispersion `cos(omega tau) =
  cos(theta) cos(k)` gives `omega'(k) = cos(theta) sin(k) / sqrt(1 -
  cos^2(theta) cos^2(k))`, integrated as an exact rational series), and
  compared coefficient-by-coefficient against the audited claim.  Obstruction
  arguments are re-run as exact eliminations (finite-field style Gaussian
  elimination or exact `Q(sqrt(d))` arithmetic) and exact bounded
  enumerations are used where the claim is finite.

## 2. Schema / path compliance (read-only report)

`core.audit_schema()` runs 220 checks over the eleven lanes: manifest parse
and required keys; `results_file == "data/results.json"`; `results_sha256`
match; every `source_sha256` entry exists and matches; the source map covers
`run_all.py`, `notes.md`, `claims.tsv`, the test file and at least one
implementation module; the exact 9-column `claims.tsv` header; 9 fields per
row; non-empty required fields (`id`, `claim`, `status`, `evidence`,
`source`, `assumptions`, `strongest_objection`); allowed status labels; unique
unprefixed ids; `owner` equals the canonical `round10-<lane>` string;
`round == "10"`; the test file exists; the `command` equals
`python3 -m experiments.<dir>.run_all`.

**Result: 0 contract violations, 6 hygiene deviations** (recorded in
`results.json` → `sections.schema_compliance.deviations`):

1. `round10_sr_discrete_boost`, `round10_qca_entanglement_geometry`,
   `round10_qca_bench`: the manifest `lane` field keeps the directory
   underscore spelling (`round10_qca_bench`) while `claims.tsv` owner uses the
   hyphenated canonical form (`round10-qca-bench`).  Cosmetic, but a
   coordinator keyed on `manifest.lane` sees two different identifiers.
2. `round10_qca_dirac` and `round10_sr_continuum_limit`: the source map omits
   `__init__.py` although the file exists (other lanes include it).
3. `round10_qca_bench`: no `core.py`; its implementation modules are
   `algebras.py`, `checks.py`, `dispersion.py`, `fields.py`,
   `observables.py`, `panel.py`, `primitives.py` (all hashed).  Structural, not
   a violation.

All assumption-identifier references (`HQ-*`, `ADD-C1`, `QB-01`) resolve in
the owning lane or in the cited Round-9 source (`_dangling_refs`).

## 3. Convention consistency (Section 2, 8 exact witnesses)

Verdict counts: 3 `consistent`, 5 `needs_qualification`.

| witness | lanes | verdict | exact evidence |
|---|---|---|---|
| W1 site and local gate index | qca-model, qca-nosignal, qm-hilbert-born, qm-stabilizer-clifford, qca-bench | needs_qualification | global index is site-0-*least*-significant in qca-model/nosignal/bench/msc and site-0-*most*-significant in qm-hilbert-born; the local 2-site gate index is first-site-LSB in nosignal (`CNOT(0->1)` swaps basis 1 and 3) but first-site-MSB in qca-bench (swaps 2 and 3); the two 4x4 matrices are conjugate by the 2-qubit SWAP and are not equal |
| W2 Fourier / momentum-label sign | qca-model, qca-dirac, relativistic-objects, qca-bench vs qca-doubling | needs_qualification | at `z = i`: model convention right-shift symbol `z^{-1} = -i`, doubling convention `z = +i`; `z^{-1} z = 1`, i.e. the labels differ by `k -> -k`; even dispersions are unaffected, odd-in-`k` quantities (Weyl velocity, chirality) flip sign |
| W3 null-coordinate sign | sr-discrete-boost vs relativistic-objects | needs_qualification | both use `B(u,v) = (lambda u, v/lambda)` and `beta(lambda) = (lambda^2-1)/(lambda^2+1)`, but `u = c t + x` vs `u = x - c t`; a rest point `(ct,x) = (1,0)` gets `x'/t' = +4/5` vs `-4/5` at `lambda = 3` (both `|x'/t'| = beta = 4/5`) |
| W4 boost parameterisations | sr-discrete-boost, relativistic-objects, sr-continuum-limit | consistent | `beta(lambda) = (lambda^2-1)/(lambda^2+1) = 2s/(1+s^2)` with `s = (lambda-1)/(lambda+1)`, and `beta(l1 l2) = (b1+b2)/(1+b1 b2)` verified on declared rational pairs (0 failures) |
| W5 arithmetic fields | qca-model, qca-nosignal, qca-dirac, qm-hilbert-born, qm-stabilizer-clifford, qca-doubling, sr-continuum-limit, qca-bench | consistent | exact polynomial arithmetic mod `Phi_8(x) = x^4 + 1` and `Phi_24(x) = x^8 - x^4 + 1`: in `Q[x]/(Phi_8)`, `(x^2)^2 = -1` (`i = x^2`) and `(x - x^3)^2 = 2` (`sqrt2 = x + x^{-1}`); in `Q[x]/(Phi_24)`, `x^12 = -1`, `(x^6)^2 = -1` (`i = zeta_24^6`), `x^3` has fourth power `-1` and square `i` (`zeta_8 = zeta_24^3`), `(x^3 + x^{-3})^2 = 2`, `(x^2 + x^{-2})^2 = 3` (`sqrt3 ∈ Q(zeta_24)`); `sqrt3 ∉ Q(zeta_8)` because the quadratic subfields of `Q(zeta_8)` are `Q(i)`, `Q(sqrt2)`, `Q(sqrt(-2))` and 3 is not a square in any of them |
| W6 gate radius = diameter | qca-nosignal, qca-model, qca-dirac | needs_qualification | `diameter({0,1,2}) = 2 > 1 =` max displacement per layer; the cone bound stays valid but is loose by a factor 2 for `k`-site gates with `k >= 3` |
| W7 mass/gap parameter | qca-dirac, relativistic-objects, sr-continuum-limit, qca-doubling | consistent | single-coin `k^2` coefficient `3/8` and split-step `r2 = 3/16`; ratio `2` equals the gap ratio `y0_split / y0_single = 2 arcsin(mu)/theta = 2` at equal physical mass (`mu = theta/2`) |
| W8 shift symbols | qca-model, qca-dirac, relativistic-objects, qca-doubling, qca-bench | needs_qualification | at `z = i`: `diag(z^{-1},z) = diag(-i,i)`, `diag(z,z^{-1}) = diag(i,-i)`, `z I_2 = i I_2`; no two equal; traces `0, 0, 2i`, determinants `1, 1, -1` |

Qualification on model fields (Section 2, `undeclared_fields`): `qca-nosignal`
declares neither a Bloch symbol nor `a, tau, c = a/tau`;
`qm-stabilizer-clifford` declares no `a, tau, c = a/tau`.  Both lanes state
their finite/discrete scope explicitly, so this is a scope declaration, not a
silent gap; a one-line "no continuum parameters declared" note would make the
absence machine-readable.  `qca-nosignal` also gives no clean anchor for a
"symbol convention" because it has no symbol sector at all (`TP-QCA` only).

## 4. Axiom-vs-derived discipline (Section 3, five named lanes)

* All five lanes have non-empty `assumptions` and `evidence` on every claim row;
  status labels are drawn from the allowed set.
* **Overclaim scan**: 0 overclaim candidates.  All 10 pattern matches of
  "Born rule is …", "completed theory of nature", "physical constants",
  "experimental predictions" occur inside explicit disclaimers (negation word
  within 140 chars before or 45 chars after the match) and are counted as
  disclaimers.
* **Axiom census cross-check** (read-only import):
  * `qm-hilbert-born`: 6 axioms `A1..A6`, all marked *assumed*; 8 derived
    items `D1..D8`, all marked *derived*; the Born rule is `A4` (assumed) and
    no derived item is a Born-rule derivation (`born_rule_is_assumed_not_derived
    = true`).
  * `qca-model`: 10 axiom entries (`AX-HILBERT`, `AX-BORN`, …) and 12 named
    hypotheses `HQ-ARITH-1`, `HQ-QCA-1..5`, `HQ-QM-1/2`, `HQ-SR-1`,
    `HQ-BRIDGE-1/2`, `HQ-MODEL-1`.
* **Adjudicated findings (4, all `needs_qualification`, machine-checked in
  `core._adjudicate_axioms`)**:
  1. `S1` `qca-dirac` `DIA-02` states "mass gap at `k = 0` is `2 theta/tau`
     (continuum `2 m c^2`)", using the identification `theta = m c^2 tau/hbar`
     that is declared only in `DIA-04`; the `DIA-02` assumptions row declares
     the branch and `c = a/tau` only.
  2. `S2` `sr-continuum-limit` `C04`/`C10` (positive branch, analyticity) and
     `C06` (`m = 2 beta/c`) rely on declarations made in `C02`/`C06` evidence
     rather than in their own assumptions rows.
  3. `S3` `qm-hilbert-born` cites the global axioms `A1..A6` in only 4 of 16
     assumption rows (`HB04`, `HB05`, `HB06`, `HB07`); the rest rely on the
     global census in `HB05`.
  4. `S4` 9 declaration / convention / scope rows carry the label `proved`
     (`qca-model` 01, 11, 12; `qca-nosignal` N01, N09; `qm-hilbert-born`
     HB05, HB16; `sr-continuum-limit` C01; `qca-dirac` DIA-05).  Definitional
     statements are not proved theorems; the mathematical content of those rows
     is fine, the label conflates assumed with derived.
* 45 keyword-heuristic "silent assumption" candidates were generated and
  adjudicated; the significant ones are the four above, the rest are benign
  (the concept is disclosed in the same row's assumptions in different words,
  or is a conclusion rather than an assumption).  No lane silently assumes a
  Born rule, complex Hilbert space, tensor factorisation, smoothness/analyticity
  band branch, mass parameter, locality radius or continuum limit without
  either declaring it or naming the hypothesis that declares it.

## 5. Independent re-derivations (Section 4)

All recomputations below are exact (`Fraction` / formal series / GF(2)); the
claim value and the recomputed value agree unless stated.

### 5.1 Dispersion series

* Single coin `cos(omega tau) = cos(theta) cos(k)` at `(cos,sin) = (3/5,4/5)`:
  `g(k) = omega tau - theta = (3/8)k^2 - (43/512)k^4 + (8221/245760)k^6 -
  (3822463/220200960)k^8` and `v_g/c = (3/4)k - (43/128)k^3 + (8221/40960)k^5
  - (3822463/27525120)k^7` — all 8 coefficients match
  (`relativistic-objects` 02).
* `qca-dirac` `DIA-03`: `omega^2 = F(y,z)` with `y = theta^2`, `z = k^2`:
  `y + z - (1/3)yz - (1/45)yz^2 - (1/45)y^2 z - (2/945)(yz^3 + y^3 z) +
  (4/945)y^2 z^2` — all 8 displayed terms match and there are no further terms
  through total degree 8.
* Split step `cos(y) = nu^2 cos(x) - mu^2` at `(mu,nu) = (4/5,3/5)`:
  `r2 = 3/16`, `r4 = -43/4096`, `r6 = 8221/7864320`, `r8 =
  -3822463/28185722880`, `r10 = 3186307321/162349763788800`, `r12 =
  -4178362872883/1371530804487782400` — all 6 match (`sr-continuum-limit`
  C03), and `c2 = (3/8)y0`, `c4 = 9/256 - (43/2048)y0`, `c6 = -129/32768 +
  (8221/3932160)y0` hold exactly.
* Bivariate `y^2 = G(F(x,mu))` through total degree 8
  (`sr-continuum-limit` C04): all 11 displayed monomials match, no extra terms.
* Scaling schedule (`relativistic-objects` 11/12/16): at `q = 3/4`
  (`gamma = 5/4`, `beta = 3/5`) the series give `omega tau = gamma eps -
  (3/40) eps^3 + ...` and `v_g/c = 3/5 - (41/250) eps^2 + ...`; for
  `q in {4/3, 3/4, 35/12}` the `eps^2` velocity coefficients are `-68/375`,
  `-41/250`, `-52955/303918`; the composed-frame correction is `-3283/41070`
  and `a(35/12) - (-3283/41070) = -23884/253265`; the boost residual
  `cos(u') - cos(eps) cos(w')` has first nonzero degree 4 with coefficient
  `3/32`.  All exact and matching.
* `sr-continuum-limit` C05/C06 constants: `sinh(1/2) < 21/40`,
  `|F| <= 29569/40000 < 3/4 <= 49/64`, `arcsin(7/8) <= 107/100`,
  `M_G <= 11449/2500`, `2 M_G = 11449/1250 <= 10`, `C_sin_truncation = 32/135`,
  `C_tail = 80`, `C_E + 32/135 + 80 = 761580037/8847360 = C6` exactly.

### 5.2 Qualification (not a counterexample)

`qca-doubling` D08 states `omega^2 tau^2 = theta_c^2 + (ka)^2 -
(1/3) theta_c^2 (ka)^2 + O(6)`.  Exact joint expansion confirms the three
displayed terms, but the coefficient of `(ka)^2` **at fixed `theta_c`** is
`theta_c cot(theta_c) = 1 - theta_c^2/3 - theta_c^4/45 - 2 theta_c^6/945 -
...`, not 1 (at `cos theta_c = 3/5` it is `(3/4) arccos(3/5)`, transcendental).
"`O(6)`" must be read as *total degree 6 in `(theta_c, ka)`*.

### 5.3 Boost algebra and lattice / modular obstructions

All matching (`sr-discrete-boost` B02, B07–B12; `relativistic-objects` 08):

* brute force over all integer `2 x 2` matrices with entries in `[-2,2]`:
  the exact integral Lorentz group is `{I, -I, S, -S}` (Klein four-group),
  every solution preserves `q(u,v) = uv` on the grid, group closure holds;
* `B_lambda = diag(lambda, lambda^{-1})` maps `Z^2` onto itself iff
  `lambda in {+1, -1}` (46 coprime rational pairs scanned);
* modular counts: `2(p-1)` for odd primes `p = 3, 5, 7`; `N = 4`: 4; `N = 6`:
  8 including exactly 4 extra non-diagonal solutions; matches B11;
* `B_{p/q}` maps `qZ x pZ` bijectively onto `pZ x qZ` for `(p,q) in
  {(2,3),(3,2),(2,1),(1,2)}`;
* Galilean shear deviation formula `u'v' - uv = (beta/2)(u^2-v^2) -
  (beta^2/4)(u^2+v^2) - (beta^2/2)uv` matches on the declared grid and
  `(1,0)` maps to future-timelike `(3/4, 1/4)` at `beta = 1/2`.

### 5.4 Obstruction theorems

* `sr-continuum-limit` C11 (no continuous linear symmetry): re-derived as the
  exact elimination `d = 0`, `b = 0`, `c = nu^2 a / s` (in `Q(sqrt(369/625))`),
  `c = 0`, `a = 0`; the force steps use `sin y0 = 24/25 != 0`,
  `cos y0 = -7/25 < 0` (`y0 in (pi/2, pi)`), `cos y1 = -16/25 < 0`.  Slopes:
  `y'(0) = 0`, `(y'(pi/2))^2 = 9/41` exactly.
* C09 infinitesimal boost residual
  `G(x) = -nu^2 y(x) sin x + x sin y(x)`: exact series
  `(24/25 - (9/25) y0) x + (-3/25 + (3/50) y0) x^3 + ...` — rational parts
  `24/25`, `-3/25` and `y0` coefficients `-9/25`, `+3/50` all match.
* C08 `Delta(x) = (y^2)'/2 - x`: coefficients `-1 + (3/8)y0`,
  `9/128 - (43/1024)y0`, `-387/32768 + (8221/1310720)y0` all match.
* C10: `c4 = 9/256 - (43/2048) y0` with `y0 = arccos(-7/25)`
  transcendental (`e^{i y0} = -7/25 + (24/25) i` algebraic), so `c4 != 0`
  exactly; massless `mu = 0` symbol is `diag(z, z^{-1})`.
* C12: bounded exact enumeration in `d = 2` over all Hermitian
  `a I + v.sigma` with entries in `{-1,0,1}`: the only solutions of
  `[P,H] = 0`, `[K,P] = iH`, `[K,H] = iP` have `P = H = 0`.
* O1 net chirality: naive `d = 1` (2 simple zeros, chiralities `+1, -1`, net 0)
  and the general topological parity argument; Wilson at `m = 0, r = 1` has one
  zero corner with net chirality `+1`.

### 5.5 Counterexample: `sr-continuum-limit` C13 at `x = pi`

C13 and `results.json` → `naive_finite_difference_counterexamples.
central_difference_kg.exact_point_x_pi` state `y(pi)^2 = mu^2` for the
central-difference Klein-Gordon scheme `y^2 = mu^2 + 4 sin^2(x/2)`.
**Exact value: `y(pi)^2 = mu^2 + 4 sin^2(pi/2) = mu^2 + 4`, not `mu^2`**
(`4 sin^2(pi/2) = 4`; for the forward scheme `sin^2(pi) = 0` so `mu^2` is
correct there).  The forward-difference and quarter-Laplacian entries, and all
other Taylor coefficients of C13 (`-1/12`, `-1/3`, `1/360`, `2/45`,
`-1/20160`), are correct.  The refutation conclusion is unaffected:
`mu^2 + 4 != mu^2 + pi^2` because `pi^2 > 9 > 4`.

### 5.6 Doubling counts and gap-closing classification

* Naive symbol identities proved as exact multivariate polynomial identities
  over `Q(i)`: `H^2 = (sum_j sin^2 theta_j + m^2) I` for the 2-component
  `d = 1`, `d = 2` and 4-component `d = 3` chiral symbols, and
  `H^2 = (sum_j sin^2 theta_j) I_2` for the 3D 2-component Weyl symbol.
* Zero modes at `m = 0`: `2^d` corners (`d = 1, 2, 3` → 2, 4, 8), kernel
  dimensions `2` (2-component) / `4` (4-component), chiralities
  `chi = (-1)^{sum n_j}` with equal positive and negative counts, net 0.
* Wilson `M(theta) = m + r sum_j (1 - cos theta_j)`: tuned masses
  `m = -2 r K`, net chirality along the mass axis `sum_K C(d,K)(-1)^K = 0` for
  `d = 1, 2, 3`; at fixed `m = 0, r = 1` exactly one zero corner (theta = 0)
  with net chirality `+1` (counterexample to the constant-mass hypothesis H4
  only).
* Coined walk `U = S C(t)`: `det(lam I - S C) = lam^2 - c(z+z^{-1}) lam + 1`;
  cleared gap polynomials `-c z^2 + 2z - c` (lambda = +1) and `c z^2 + 2z + c`
  (lambda = -1); exact rational roots `r_+ = (1+s)/c`, `r_- = (1-s)/c`
  (`t = 1/2`: `3, 1/3, -3, -1/3`); `0` gap closings for finite `t not in
  {0, 1, -1}`; `t = +-1` (`c = 0`) gives `P = 2z`, no root on the unit
  circle.
* Hadamard walk `U_H = S H` over `Q(sqrt2)`: `det = -1`, `Tr = (z - z^{-1}) /
  sqrt2`, `det(U_H - I) = (z^{-1} - z)/sqrt2`, `det(U_H + I) = (z - z^{-1}) /
  sqrt2`, and the exact eigenvectors `(1, sqrt2 - 1)` (eigenvalue `+1`) and
  `(1, -1 - sqrt2)` (eigenvalue `-1`).
* Staggered antiperiodicity `U(theta + pi) = -U(theta)` for any
  momentum-independent coin in one-step `S C` and `C S C`.

**Qualification**: `qca-doubling` D07 states "`|r_+|^2 - 1 = 0` iff `t = 0`".
This is true for finite rational `t` (`|r_+|^2 - 1 = 2 s (1+s)/c^2`), but the
separately declared antipodal point `t = infinity` (`C = -I`) has
`r_+ = -1` and `|r_+|^2 - 1 = 0`; the lane's own table correctly lists 2
gap-closing pairs there, so only the wording needs "for finite `t`".

### 5.7 GF(2) bridge, light cone and no-signaling

* Frobenius identity `A^{2^k} = a L^{2^k} + b I + c R^{2^k}` over `GF(2)`:
  320/320 checks (all 8 linear parts, `N = 2..9`, `k = 0..4`).
* Observability rank formula `r(w,T) = min(w, (a+c)T + 2)` (with the `w = 1`
  special case when `a = c = 0`): 448/448 checks (all 8 linear parts,
  `w = 1..8`, `T = 0..6`).
* Structural-vs-exact cone, 16 affine rules x `w in {1,2,3,4,6,8}` x
  `T in {0,1,2,3}`: 384 rows, **104 strict, 280 equal** — matches
  `qca-entanglement-geometry` EG-03 exactly.
* Graph tensors `N = 3`: `r_A, r_R, lambda = r_A + r_R - N`; for rules 90,
  102, 150, 170 all cuts have `lambda = 2` and flattening rank `4 = 2^2`; for
  rules 90, 102, 170 the single-site cut has `r_A = 2, r_R = 3` (matches
  `qm-hilbert-born` HB14 and `qca-model` 09).
* Independent Pauli-conjugation light-cone check on ring/open circuits
  (432 checks, 0 failures); tightness witness reaching distance
  `r*D = 2`; hypothesis-violation witness: two overlapping radius-1 gates
  `CNOT(0,1)`, `CNOT(1,2)` treated as one layer give `supp(X_0) = {0,1,2}`
  outside the declared `C_1({0},1) = {0,1}` — the pairwise-disjoint layer
  hypothesis (and the sequential depth) are necessary.
* Exact no-signaling witnesses reproduced independently in `Q(i)`
  (`qca-nosignal` N08): nonlocal circuit `16/25 -> 9/25` (delta `-7/25`);
  local circuit `337/625` before and after `X_3`; `[phi_1(Z_0), X_3] != 0`
  for the nonlocal circuit (`supp phi_1(Z_0) = {0,3}`) and `= 0` for the local
  one; `SWAP(0,3)` on `Z_5` sends `X_0` to `{3}` outside `C_1({0},1)`.

### 5.8 Entanglement ranks and cluster entropy

* Operator Schmidt rank (exact reshuffled rank, flat spectrum): `CNOT` 2,
  `CZ` 2, `SWAP` 4 — matches `qca-entanglement-geometry` EG-04 and
  `qca-model` 09.
* Bell pairs `m = 1..4`: rank `2^m` flat, entropy `m` bits; maximally
  entangled qudit `chi = 3`: rank 3 flat, entropy `log2 3`.
* Cycle cluster state: `S(A) = min(|A|, N - |A|, 2)` for all contiguous
  intervals, `N = 4..10`, 322 checks with 0 failures; `N = 6` spot values
  `[0] -> rank 2`, `[0,1]`, `[0,1,2]`, `[0,1,2,3]`, `[1,2] -> rank 4`
  (matches `qm-stabilizer-clifford` S07/S08); GHZ `n = 3, 4` first-qubit
  entropy 1.

### 5.9 Symbol spot certificates (qca-dirac, qca-model)

* `qca-dirac` DIA-01: at `(cos,sin) = (3/5,4/5)` and `z in {1, i, -1, -i}` the
  symbol `diag(z^{-1}, z)(cos theta I - i sin theta sigma_x)` satisfies
  `U^dag U = I`, `det U = 1` and `tr U = cos theta (z + z^{-1})`.
* `qca-model` claim 03: the claimed eigenvalues `(3/5 +/- 4i/5)` at `z = 1`,
  `(-3/5 +/- 4i/5)` at `z = -1` and `+/- i` at `z = +/-i` satisfy the exact
  characteristic polynomial with distinct eigenvalues (traces `6/5`, `-6/5`,
  `0`; determinant `1`).
* `qca-dirac` DIA-08: at the four corners `(kx,ky) in {0,pi}^2` the 2+1D Weyl
  symbol `exp(-i kx sigma_x) exp(-i ky sigma_y)` equals `+I, -I, -I, +I`, and
  the local velocity Jacobian determinant
  `(cos kx cos ky)^2 - (sin kx sin ky)^2` equals `+1` at every corner.

## 6. Cross-lane numeric reconciliation (Section 5)

8 items, 7 reconciled as consistent and 1 qualification:

* X1 coin `(3/5, 4/5)`; X2 dispersion leading coefficients (`3/8` single coin
  vs `3/16` split step, ratio exactly the gap ratio 2, plus `-(1/3) yz` in
  `qca-dirac` `DIA-03`); X3 doubling counts (`2^d` zero momenta vs
  `2^d - 1` doublers); X4 operator Schmidt ranks; X5 additive rank formula and
  Frobenius; X6 cluster entropy; X7 no-signaling invariants — all consistent.
* **X8 (needs qualification)**: the *same textual* local-circuit setup gives
  `P(bit0 = 1) = 337/625` under the site-0-least-significant convention
  (`qca-nosignal`) and `16/25` under the site-0-most-significant convention
  (`qm-hilbert-born`).  Cross-lane transfer of exact rationals requires the
  declared site-order map.

## 7. Verdict ledger

`results.json` → `verdict_ledger`: 20 entries, **1 `counterexample_found`**
(L01, `sr-continuum-limit` C13 `x = pi` central-difference evaluation),
**19 `needs_qualification`** (L02–L04 re-derivation qualifications, 5
convention witnesses, 4 axiom findings, 1 cross-lane item, 6 schema hygiene
deviations).  **0 lane contract violations.**  No lane's central theorem or
obstruction was refuted; every re-derived central formula matched exactly.

## 8. Limitations

* The audit covers the eleven wave-1 lanes as committed at the base commit of
  this worktree; later edits to those lanes are not tracked.
* The schema audit is read-only and does not re-run other lanes' `run_all`;
  it checks declared hashes against the committed files.
* Silent-assumption candidates are keyword-heuristic and are adjudicated
  manually; the adjudicated list is the auditable artifact.
* The overclaim scan is a pattern scan over claim text and `notes.md` only
  (not other lanes' `core.py` comments); a far-fetched overclaim phrased
  outside the scanned patterns would not be caught.
* The symbol spot certificates (Section 5.9) are finite root/corner checks, not
  full Brillouin-zone proofs.
* Some `qca-bench` gap-closing certificates (e.g. `d4_dirac_phase_walk` with
  3 momenta and multiplicity 4) were not independently reconstructed because
  the primitive stencil description was not re-derived here; its naive-scheme
  counts and `shift_d2` counts were.
* The topological alternating-sign argument for O1 in `d >= 2` is not
  finite-checkable and is recorded as an argument plus exact declared-family
  certificates.

## 9. Next step

The coordinator should (i) correct `sr-continuum-limit` C13 and
`results.json` `central_difference_kg.exact_point_x_pi` to `y(pi)^2 = mu^2 + 4`;
(ii) add the three wording qualifications (D08 joint-expansion reading, D07
`t = infinity`, `qca-nosignal` layer hypothesis); (iii) align the manifest
`lane` field spelling with the canonical hyphenated owner; (iv) cite `A4`/the
mass identification in the affected assumption rows.  None of these blocks
wave-1 integration.
