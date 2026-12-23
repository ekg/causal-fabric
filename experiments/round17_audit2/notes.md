# Round-17 fresh adversarial post-remediation audit (`round17_audit2`)

Owner `round17-audit2` · round 17 · lane `round17_audit2` · claim prefix `R17AUDIT2-`.
Owned paths: `experiments/round17_audit2/`, `tests/test_round17_audit2.py`.
Command: `python3 -m experiments.round17_audit2.run_all`.
Test command: `python3 -m pytest -q tests/test_round17_audit2.py`.

This lane is a fresh independent adversarial audit of the Round-17
post-remediation results.  It imports only the Python standard library and its
own package; sibling-lane JSON/TSV/notes are parsed as data only.  All central
arithmetic is exact (`fractions.Fraction`, `Q(sqrt2)`, exact rational linear
forms `a + b log2(3)`, exact integer-power comparisons).  There is no floating
point, randomness or wall clock.

---

## 0. Startup and primary sources

`web_search` availability was verified at startup with test query
`quantum state distinguishability GHZ local filtering equivalence`
(response id `my05rqonvigone`).  Primary literature was fetched via
`fetch_content`/`get_search_content` and exact theorem numbers were checked
against the primary text:

* **CVZ** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
  asymptotic spectrum of tensors*, arXiv:1709.07851**v3** (2018-05-26),
  J. Amer. Math. Soc. **36(1)** (2023) 31–79, DOI 10.1090/jams/996.
  Fetched `https://arxiv.org/html/1709.07851v3` (response id
  `my05tj607qokkc`) and the author PDF
  `https://pure.uva.nl/ws/files/63847365/1709.07851.pdf` (response id
  `my05xrxudrxyte`).  Verified: Def. 3.15/3.16; Thm 3.19 including item **(5)**
  `0 <= F_theta(s) <= prod_{ {S,Sbar} in B } min{dim V_S, dim V_{Sbar}}^{theta({S,Sbar})}`;
  Thm 3.30 (`E^theta=E_theta` for `theta in P_s(B)`); Cor. 3.31 (universal
  spectral point); Prop. 2.6/2.14; Thm 2.15; Def. 4.17; Thm 4.20;
  Ex. 4.8; Ex. 4.22 (`E_theta(CW_q)=(2/3)log2 q + h(1/3)` for uniform
  `theta`, `CW_1=D_{(2,1)}=W`).
* **SWK** — A. Sawicki, M. Walter, M. Kuś, *When is a pure state of three
  qubits determined by its single-particle reduced density matrices?*,
  arXiv:1207.3849**v3** (2012-12-21), J. Phys. A **46** (2013) 055304, DOI
  10.1088/1751-8113/46/5/055304.  Fetched `https://arxiv.org/pdf/1207.3849`
  (response id `my05tmwdotbs1r`).  Verified Fact 6 (polygonal inequalities
  `p_i <= sum_{j != i} p_j`, `p_i <= 1/2`), Proposition 1
  (`Psi(X_W)=conv{v_SEP,v_B1,v_B2,v_B3}`), Theorem 2 (`mu_W` separates
  `K`-orbits inside `X_W`).
* **DVC/Acín** — Dür–Vidal–Cirac PRA 62 (2000) 062314, DOI
  10.1103/PhysRevA.62.062314; Acín et al. PRL 85 (2000) 1560, DOI
  10.1103/PhysRevLett.85.1560 (journal/DOI metadata confirmed via search,
  response id `my05xj5qu5jm31`).
* **Classical convex/integral geometry** — Goodey–Weil, *Centrally symmetric
  convex bodies and the spherical Radon transform*, J. Differential Geom. 35
  (1992) 675–688; Zhang, *Centered bodies and dual mixed volumes*, Trans. AMS
  345 (1994) no. 2, 777–801, DOI 10.1090/S0002-9947-1994-1254193-9; Quellmalz
  spherical Funk–Radon eigenvalue statement (search response ids
  `my05xjb99ylvm7`, `my05tpvpoofqft`).
* **Unverified source** — the OpenAI Euclidean tensor-geometry preprint (Nov
  24 2026 edition) remains an unverified source record only and is never
  assumed for the central claims.

---

## 1. Independent verdicts

1. **Central pre-remediation (`D_d/U_d`, conditional Euclidean `P_E`):
   replicated with qualification.**  The complete labeled profile equality
   `B(D_d)=B(U_d)`, `D_d = (diag(sqrt(d-1),sqrt2,...,sqrt2) ⊗ I ⊗ I) Y_d`, the
   slice-space non-GL-equivalence of `U_d` to `Y_d`, the exact CVZ functional
   separation for all `d >= 2, d != 3` (`4d^3 - 27(d-1)^2 = (d-3)^2(4d-3)`),
   and the explicit local-filtering loophole are all verified.  The specific
   source Euclidean price `P_E` is conditional on the unverified preprint and
   certified only for `d >= 25` (the sufficient wire-upper-bound inequality
   threshold); the actual threshold in `2 <= d <= 24` including `d = 3` is
   open.
2. **Central post-remediation (`D_2/U_2` and `P_theta`): replicated.**
   `D_2 = |000> + sqrt2|111>` and `U_2 = W = |011>+|101>+|110>` have identical
   one-body Grams `diag(1,2)`, normalized spectra `{1/3,2/3}`, charpoly
   `x^2 - x + 2/9` on all three labeled cuts; ranks 2 vs 3; `D_2` is locally
   GL-equivalent to `GHZ_3`, and `D_2`, `U_2` are GL-inequivalent
   (`Det=2` vs `0`).  At uniform `theta`, `F_theta(D_2)=2` and
   `F_theta(U_2)=3*2^(-2/3)=(27/4)^(1/3)` (cubes `8 > 27/4`, i.e. `32 > 27`).
   On the declared unit-equilateral 3-point metric (`L=3/2`) the CVZ-induced
   admissible price `P_theta` satisfies GP1–GP8 and gives
   `P_theta(D_2)=3/2`, `P_theta(U_2)=(3/2)log2 3 - 1`, exact gap
   `(1/2)log2(32/27) = 5/2 - (3/2)log2 3 = (3/2)(1-h(1/3)) > 0`.
   The universal determination statement is therefore **refuted unconditionally
   within the declared finite-metric GP1–GP8 class**.
   **Honest scope:** this is **not** an elimination of the local-filtering
   loophole.  `D_2` is locally GL-equivalent to `GHZ_3` (a GL-filtered GHZ
   representative), so the pair still uses local filtering; the balanced
   `d=3` `Y_3/U_3` rank separation is the Level-I filtering-free result (with
   no geometric-price separator).  Source `P_E`, balanced and connected
   4-party separations remain open.
3. **Higher-dimensional all-dimensional Conjecture F theorem: replicated with
   qualification.**  The H1–H5 proof chain is sound under the declared
   hypotheses A1 (translation invariance), A2 (Minkowski additivity), A5
   (segment law), TB (universal planar triangle bound) plus HL (sup-norm
   Lipschitz on the support-function span) or A6 (inclusion monotonicity, which
   implies HL with constant `f(B)`).  Independently verified:
   * A6 ⇒ HL (inclusion squeeze with rational/real positive homogeneity);
   * support functions are dense in `C(S^{n-1})` (smooth `g + C|v|` convex for
     large `C`, hence a support function);
   * cosine-transform injectivity on even measures with exact eigenvalue
     formula `I_l = -2 C_l^alpha(0)/[l(l+2alpha)-(2alpha+1)]`,
     `I_0=2/(2alpha+1)`, even-`l` denominator
     `(2m-1)(2m+2alpha+1)>0`, and `C_{2m}^alpha(0)=(-1)^m (alpha)_m/m! != 0`;
   * `n=2` Fourier coefficients `(4/pi)(-1)^m/(1-4m^2)` nonzero for all
     `m>=1`;
   * H4 weak-convergence delta approximation gives hyperplane vector moments
     `int_{S cap v^perp} u dnu = 0` by dominated convergence against the
     finite measure `|nu|` (the set `proj_P u = 0` contributes `u·w = 0`);
   * H5: `nu_i = u_i dnu` is even and has zero Funk transform, so even Funk
     injectivity gives `nu_i = 0`, and `sum_i u_i^2 = 1` gives `nu = 0`.
   Minor exposition qualifications (none affect the theorem): the real-scalar
   extension of `L_f` is standard but glossed; H3 writes
   `h_K(u)=h_K^P(proj_{P_0}u)` while the affine offset `u·x_0` is killed only
   after centering using A1/zero barycentre; for `n=2` the Funk transform on
   even functions is `f(w)+f(-w)=2f(w)` with `w ⊥ v` (the notes print
   `f(v)+f(-v)`); injectivity is unaffected.
   **Scope:** the theorem is genuinely an **abstract geometric-price
   characterization** (`f = W_2` on compact convex bodies in `R^n`), and it is
   explicitly **not** a tensor spectral-point existence result, not a proof of
   the unverified OpenAI Euclidean flat law, and not a causal realization.
4. **Coordinator repairs:** partially repaired with remaining contradictions
   (Section 3).

---

## 2. Exact checks and audit ledger

**Post-repair status.** The committed results now reflect the post-repair scan:
`data/results.json` records **97 exact checks, 0 failures**, **58 verdict
entries: 39 replicated, 15 replicated_with_qualification, 0 refuted,
4 underdetermined** (54 target claims + 4 external/conditional items). The
original snapshot audit findings against coordinator documents are retained
in the historical register below and were repaired at integration; the live
scan has 0 unresolved contradictions.

`data/results.json` records **97 exact checks, 0 failures**:
pair core (15), CVZ/log identities/polytope (14), finite spectral-space price
(13), normalization/free models/perimeter/polytope/two-rank/star (13),
determination/all-d/four-group/OA (15), higher-dimensional certificates and
proof-step audit, target-data crosscheck and coordinator-repair scan.

Independent recomputation highlights (all exact):

* `B(D_2)=B(U_2)` with grams `diag(1,2)`, charpoly `x^2-x+2/9`, flattening
  ranks 2; ranks 2 vs 3; slice quadratic `det(alpha M0+beta M1) = -beta^2` for
  `U_2` (unique rank-one line); `Det(D_2)=2`, `Det(U_2)=0`; 12 exact
  relative-invariance scaling checks; `diag(2^(1/6),1)^{⊗3}D_2 = sqrt(2)<2>`.
* `F_theta(D_2)^3 = 8 > 27/4 = F_theta(U_2)^3`; exact LF identities:
  `1 - h(1/3) = 5/3 - log2 3 = (1/3)log2(32/27)`;
  price gap `= 5/2 - (3/2)log2 3 = (1/2)log2(32/27) = (3/2)(1-h(1/3))`.
  The document equality `5/3 - log2 3 = (1/2)log2(32/27)` is **false**.
* `Psi(X_W)` equality on 343 rational grid points (0 mismatches); barycentric
  `(0,1/3,1/3,1/3)`; boundary sample `(1/2,1/4,1/4)` gives
  `3^9 = 19683 > 16384 = 2^14`.
* Unit triangle `P_theta(D_2)=3/2`, `P_theta(U_2)=(3/2)log2 3 - 1`; GP1–GP8
  verified; 3-point metric star scan 156/156; 4-point leg-1 star
  Cayley–Menger determinant `-32`.
* Free models: normalization model 8 base + 40 derived checks pass with
  `3^2=9 > 8=(2sqrt2)^2`; perimeter model 11+55 checks with pair-delta sum
  `3 != 2`; lower endpoint 10+50 checks with sum `3/2`; pair-delta polytope
  has exactly 5 vertices.
* Determination/families: `4d^3-27(d-1)^2=(d-3)^2(4d-3)` for `d=2..12`; D4/Q8
  group tables, 512 support, `64 I_8` Grams, all 14 cuts equal (12 rank-8 flat
  cuts, crossing masks `{0,2},{1,3}` rank 20 non-flat); Z8 crossing rank 8;
  GF(4) OA 16 rows, six column pairs bijective, T+/T- all 14 cuts equal and
  flat (ranks 4/16).
* Higherdim: 36 Gegenbauer rows (n=3..6, m=0..8), 36 ODE residuals zero, 9
  direct n=3 integrals (`1, 1/4, -1/24` for m=0,1,2), 20 n=2 Fourier rows, 20
  odd harmonics; odd measure barycentre 0 / segment 0 / triangle integral 3;
  n=3 Funk zonal `P_l(0)` nonzero for l=0,2,4,6,8.

**Verdict ledger (post-repair):** 58 entries = **39 replicated, 15
replicated_with_qualification, 0 refuted, 4 underdetermined**. All 54 target
claims across `round17_uncond` (22), `round17_geoexist` (22) and
`round17_higherdim` (10) are covered; the 4 underdetermined entries are
external/conditional inputs (unverified OpenAI preprint, Alman-Li/CHL/CGLV
asymptotic-rank inputs with corrected scope, 2025 GIT/AME preprints,
isospectral degree-4 LU invariant 256/208). The original snapshot ledger had
7 refuted coordinator-document entries, all repaired at integration.

---

## 3. Original snapshot contradictions / bugs (historical; all repaired)

All original findings are recorded in `results.json["coordinator_repairs_audit"]`
(grouped by issue with exact locations and required fixes) with the snapshot
HEAD `b9b0647`. They were repaired in the post-remediation integration; the
live post-repair scan reports 0 grouped findings. The bullets below preserve
the historical record.

1. **Arithmetic equality error (high).** `report_round17.md:38`,
   `GOAL_SPEC.md:215`, `manuscript_round17.md:180` assert
   `5/3 - log2 3 = (1/2)log2(32/27)`.  Correct:
   `5/3 - log2 3 = (1/3)log2(32/27)` (quantum-functional log gap);
   `(1/2)log2(32/27) = 5/2 - (3/2)log2 3` is the price gap
   `P_theta(D_2)-P_theta(U_2) = (3/2)(1-h(1/3))`.
   *Fix:* replace with the two correct identities (already correct in uncond
   claim 12 and geoexist claim 15).
2. **Local-filtering overclaim (high).** `report_round17.md:305-306` says
   "no local-filtering loophole because the price is GL-invariant and the pair
   is proved GL-inequivalent".  `D_2 = (diag(1,sqrt2)⊗I⊗I)GHZ_3` is locally
   GL-equivalent to `GHZ_3`; geoexist claim 15 and notes correctly say the
   finite-metric separation does **not** eliminate the loophole.
   `report_round17.md:7` intro "eliminates the local-filtering loophole"
   should also be qualified (medium).
   *Fix:* state the honest caveat; only balanced `d=3` avoids filtering at
   Level I.
3. **D6 stale line (high).** `report_round17.md:408` still says "D6 honest
   negative preserved (no unconditional geometric-price separation)", while
   `round17_adv` notes/claims/results D6 correctly record it as superseded.
   *Fix:* use the superseded wording.
4. **Central separation still called open (high).**
   `manuscript_round17.md:327` lists unconditional
   `B(T)=B(S) => P_X(T)=P_X(S)` as open, contradicting its own Theorem 4.2;
   `report_round17.md:450` P1 does not record the remediation finite-metric
   result.  *Fix:* qualify remaining open items as pinned source `P_E`,
   continuum/geodesic extension, balanced and connected 4-party; record
   GP1–GP8 refuted by `D_2/U_2` and `P_theta`.
5. **Stale higher-dimensional Conjecture F status (high/medium).**
   `report_round17.md:239,281,480`; `manuscript_round17.md:98-99,330`;
   `GOAL_SPEC.md:205,209` (Round-16 historical, medium), `220,227` (G12,
   high); and `report/manuscript/GOAL_SPEC G12/STATUS/README/coordinator
   notes` omit the post-Wave-1 `round17_higherdim` all-dimensional theorem.
   `experiments/round17_foundations/notes.md:328` and its results correctly
   mark the old n≥3 item superseded.
   *Fix:* record the all-dimensional abstract theorem and keep the tetrahedron
   cuboctahedron obstruction scoped only to the planar segment-decomposition
   proof route.
6. **Stale verification counts (medium).** `report_round17.md:495-503`,
   `STATUS.md:381-392`, `manuscript_round17.md:351-353`, `README.md:77` state
   2,761 tests / 99 Round-17 hashes / 13 manifests / claims 3,562 total, 287
   Round-17, 15 claim files.  Measured prior-integration snapshot (excluding
   audit2): **106** Round-17 manifest hashes across **14** manifests, **16**
   Round-17 claim files, `claims.tsv` **3,572** total / **297** Round-17.
   *Fix:* refresh after higherdim and audit2 integration.
7. **Uncond 3-qutrit Gram summary error (low).**
   `experiments/round17_uncond/notes.md:492-493` and `claims.tsv` claim 19 say
   all Grams are `2 I_3` (`norm^2=6`); the lane's own data and independent
   computation give `Delta_3` Gram `I_3` (`norm^2=3`, scalar 1) and `U_3,A_3`
   Gram `2 I_3` (`norm^2=6`).  Normalized marginals are all `I_3/3`; `B`
   equality and equal CVZ value 3 are unaffected.
   *Fix:* correct the prose/data summary.
8. **Minor GHZ hyperdeterminant normalisation (low).** Uncond claim 09 records
   `Det(GHZ_3)=1/4`, which uses the unit-normalized state; unnormalized `<2>`
   has `Det=1`, `D_2` has `Det=2`.  Nonzero conclusions unaffected; state the
   convention explicitly.

Scoped checks that pass: all `d=2` open statements are qualified to source
`P_E`/threshold/`H_E`; balanced, connected 4-party and source `P_E` limits are
preserved; central positive claims use only published literature and exact
algebra (no unverified OpenAI preprint).

---

## 4. Open risks

* Source Euclidean `P_E` at `d=2,3`, and the actual tensor-price threshold in
  `2 <= d <= 24`, remain open.
* Balanced `d=3` and connected 4+-party geometric-price separations remain
  open; CVZ quantum functionals are constant on balanced tripartite tensors.
* `D_2/U_2` does not eliminate the local-filtering loophole; `D_2` is locally
  GL-equivalent to `GHZ_3`.
* Finite 3-point metric `P_theta` extension to a geodesic/Hilbert continuum or
  general non-star finite metrics remains open.
* Higherdim theorem is an abstract convex geometry characterization, not a
  tensor spectral-point existence or causal-realization theorem.
* External classification/asymptotic inputs (SWK Thm 2, DVC/Acin, CHL/CGLV,
  2025 preprints, isospectral degree-4 invariant) are cited/parsed rather than
  re-proved.
* Coordinator documentation repairs in Section 3 remain.

---

## 5. Reproduction

```bash
python3 -m experiments.round17_audit2.run_all
python3 -m pytest -q tests/test_round17_audit2.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic canonical `data/results.json` and
`manifest.json` (SHA-256 of results and every owned source/test file).


## 6. Post-repair addendum

Integration repaired all nine original grouped coordinator-document findings:
the two logarithmic identities are separated (`(1/3)log2(32/27)` functional
vs `(1/2)log2(32/27)` price); the `no local-filtering loophole` overclaim is
replaced by the GL-filtered-GHZ caveat; D6, central-open, higherdim-open and
verification-count statements are updated; the uncond 3-qutrit Gram prose
and GHZ normalization convention are corrected. The live post-repair scan in
`data/results.json` reports **0 grouped findings**, and the verdict ledger has
**0 refuted entries**. The higherdim minor exposition notes (real-scalar
extension, affine centering, n=2 Funk formula) were also repaired in the
higherdim lane. This lane additionally notes the post-snapshot CW asymptotic
rank correction (`R~(U_3)` open in `[3,3.931)`, not `4`) and the realization
lane; those are recorded in the coordinator artifacts and their own tests.
