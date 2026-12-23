# Round-17 Wave-2 lane `spec_adv` — post-merge specification, axiom, field, quantifier, caps, asymptotic, overclaim and schema audit

Owner: `round17-spec-adv`. Owned paths: `experiments/round17_spec_adv/`,
`tests/test_round17_spec_adv.py`. Command:
`python3 -m experiments.round17_spec_adv.run_all`. Tests:
`python3 -m pytest -q tests/test_round17_spec_adv.py`.

This lane is **read-only** over sibling artifacts: sibling JSON/TSV/Markdown/
Lean/source files are parsed as data only; no sibling-lane code is imported.
Sibling/source/corrected-Round-16 files are read as committed `git show HEAD`
blobs (with worktree fallback outside git) so the audit stays pinned to the
merged commit even if another lane's determinism test rewrites its results
file. No floating point, RNG or wall clock is used in central checks. Bounded
exact checks are certificates supporting audit verdicts, never proofs of
unbounded or asymptotic statements.

## 0. Short answer

- **243 audit checks, 0 failures** (`data/results.json: checks`). All central
  arithmetic is exact (`int`, `Fractions.Fraction`, GF(2) bit masks, `Q(i)`
  pairs, rational multiple-angle trigonometric integration).
- **Schema/path integrity: 0 contract violations.** All 9 Wave-1 manifests
  have the 8 required keys (`results_file`, `results_sha256`,
  `results_bytes`, `source_sha256`, `command`, `test_command`, `lane`,
  `parameters`), all manifest hashes match committed files (67 Round-17 hash
  entries as in `tools/verify_manifests.py::verify_round17`; 70 Round-16 hash
  entries independently rechecked), and all 10 claims ledgers (9 lanes +
  `sources/round17_claims.tsv`) have the exact canonical 9-column header,
  canonical five-status vocabulary, unique ids, correct owners and round 17.
  `claims.tsv` snapshot has 3,464 rows: 210 Round-16 (161 proved / 26
  conjectural / 14 independently reproduced / 9 refuted) and 189 Round-17
  before this lane's `R17SPEC-` rows are integrated.
- **Hygiene deviations: 4 grouped records / 44 items.** `round17_stabilizer`
  manifest `lane` is `"stabilizer"` rather than directory `"round17_stabilizer"`;
  `round17_inverse` includes its own `data/results.json` in `source_sha256`;
  `round17_ca`, `round17_foundations`, `round17_functionals`, `round17_inverse`
  omit optional manifest metadata (`check_count`/`claim_count`/`evidence_type`
  and/or `notes_file`); 7 lanes carry stale `provenance_sha256` entries.
- **Major integrity finding (non-contract):** 28 stale `provenance_sha256`
  entries in the results JSON of 7 lanes (`balanced`, `ca`, `diagonal`,
  `functionals`, `inverse`, `isospectral`, `stabilizer`) after the Round-16
  correction commit `16118c0` changed `GOAL_SPEC.md`, `report_round16.md` and
  several Round-16 lane files. Manifest hashes still match committed files, but
  5 committed determinism tests fail on a clean checkout:
  `tests/test_round17_{balanced,diagonal,functionals,inverse,isospectral}.py`
  (`python3 -m pytest -q tests/test_round17_*.py`: **166 passed / 5 failed**).
  Running those tests also rewrites sibling results/manifests; we restored the
  worktree with `git checkout` before committing this lane.
- **Caps defect:** `round17_inverse` manifest `parameters.caps` is stale
  (`lp_max_constraints=12`, `lp_max_variables=6`,
  `network_cut_bound_networks=36`, `network_vertices_max=5`) relative to its
  own `results.json` caps (`64, 8, 64, 8`), and both understate observed data:
  `double_star_6` has **127** LP constraints and 7 variables; network cut data
  has 64 networks and 6 vertices. Five cap observations are violated.
- **Convention table:** 14 concepts × 11 audit subjects. Verdict counts:
  `consistent` 2, `consistent_with_declared_scope` 10,
  `needs_qualification` 2, `conflict` 0. The two qualifications are C08
  cross-lane tensor-symbol collision (`U_4 = Δ_4` in `balanced` vs
  `U_d =` little Coppersmith–Winograd in `diagonal`/`cw`/`foundations`) and C13
  the inverse caps declaration defect. No hidden field/preorder/rank/CA
  convention conflict was found.
- **Independent reconciliation:** 11/11 items consistent, 0 mismatches:
  D_d/U_d/Y_d Grams/spectra/GL orbit; entropy/threshold; Conjecture F F1–F6
  formulas and tetrahedron obstruction; functional counterexamples/harmonics;
  balanced/marginal/symmetric invariants; CA flattening ranks/counts/rule-150
  orders/reversible-rule prices; CW U_2/U_3 ranks and Q(i) decompositions;
  functionals cut-incidence/reflection/kernel witnesses; stabilizer code/graph
  profile counts; conditional d=3 price interval.
- **No-substitution/overclaim/priority:** 0 unresolved prohibited phrases,
  0 unresolved unconditional-modality hits, 0 unresolved targeted overclaim
  phrases, 0 unresolved broad-novelty hits; all 11 lane/source subjects carry
  explicit prior-literature markers and no bounded scan is treated as an
  asymptotic statement.
- **Source-ledger conflict:** 6 stale occurrences in
  `sources/round17_findings.md` (lines 50, 98), `sources/round17_sources.md`
  (line 290) and `sources/round17_claims.tsv` (SA41) say Conjecture F / the
  triangle-bound forcing step **remains open**, conflicting with the merged
  Round-17 `foundations` proof F1–F6 and the corrected `report_round16.md` /
  `GOAL_SPEC.md` G11 which promote former Conjecture F to proved for the
  abstract Minkowski-additive price class (spectral-point existence separate).
  This is the only `conflict` in the 16-entry discrepancy register.
- **Verdict ledger:** 52 entries: consistent 19,
  consistent_with_declared_scope 16, needs_qualification 15, conflict 2.
- **Round-16 corrections:** 27-entry matrix present (areas: d=25 14,
  functional 5, entropy 4, Conjecture F 2, higher_dim 1,
  spectral_realization 1); corrected claims and synthesis docs contain no
  unresolved stale phrase in correction contexts; 210 Round-16 claim statuses
  match `161/26/14/9`.
- **Wave-2 Lean17** is not merged in this state (`proofs/lean/Round17.lean`
  absent; `proofs/lean/lakefile.toml` has no `Round17` target); `Round16.lean`
  is present with 0 `sorry`/`admit`. This is recorded as an open item, not a
  defect in Wave-1 lanes.

## 1. Scope, method and caps

Audited subjects: the 9 merged experimental Wave-1 lanes
(`round17_foundations`, `round17_diagonal`, `round17_balanced`,
`round17_cw`, `round17_stabilizer`, `round17_isospectral`,
`round17_functionals`, `round17_inverse`, `round17_ca`), the source ledger
(`sources/round17_claims.tsv`, `sources/round17_sources.md`,
`sources/round17_findings.md`) and the corrected Round-16 artifacts
(`report_round16.md`, `GOAL_SPEC.md` G11, `STATUS.md`, `README.md`,
`ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`,
`notes/coordinator_round16.md`, the corrected Round-16 lane notes/claims and
`experiments/round16_spec_adv`, plus the 27-item
`foundations.correction_matrix`).

Exact arithmetic conventions used here:

- Tensors are sparse exact dicts over `Q` (or squared amplitudes for D_d).
- Gram matrices `G_A = M M^T` are computed exactly by `Fraction` elimination;
  flatness of a reduced spectrum is tested by the exact matrix identity
  `G^2 = (Tr G / rank) G`, not by floating eigenvalues.
- Q(i) certificates use `Fraction` pairs; rank-one degeneration uses exact
  `eps`-polynomial coefficient expansion.
- CA graph-code flattening ranks use GF(2) row reduction; flatness uses exact
  integer Gram overlap `G^2 = (norm^2/rank) G`.
- Rational support harmonics use the polygon edge-normal fan and exact multiple
  angle formulas at rational `(cos θ, sin θ)` endpoints.
- Caps are declared in `manifest.json: parameters.caps`; bounded ranges are
  listed explicitly in `data/results.json: parameters.caps`.

## 2. Schema, path and integrity audit

Manifest/result/source integrity details are in
`data/results.json: schema_integrity_audit`. All 9 manifests:

| lane | required keys | results hash/bytes | source hash entries | owned paths | claims rows | test AST functions |
|---|---|---|---|---|---|---|
| round17_foundations | ok | ok | 6 | complete | 16 | 17 |
| round17_diagonal | ok | ok | 6 | complete | 18 | 16 |
| round17_balanced | ok | ok | 6 | complete | 15 | 20 |
| round17_cw | ok | ok | 6 | complete | 15 | 18 |
| round17_stabilizer | ok | ok | 6 | complete | 14 | 16 |
| round17_isospectral | ok | ok | 6 | complete | 16 | 13 |
| round17_functionals | ok | ok | 6 | complete | 14 | 19 |
| round17_inverse | ok | ok | 7 (includes results.json) | complete | 16 | 19 |
| round17_ca | ok | ok | 6 | complete | 16 | 31 |

(`pytest --collect-only` collects 171 tests across the 9 files; stabilizer's
file collects 18 due to class/nested test definitions.)

- Claims schema: all 10 ledgers have exactly
  `id claim status evidence source assumptions strongest_objection owner round`,
  no duplicate ids, no empty required cells, statuses all in
  `{proved, independently reproduced, numerically supported, conjectural,
  refuted}`, owners `round17-*`, round `"17"`.
- Source ledger: 49 claim rows `SA01..SA49`, 46 source entries
  `R17-S01..R17-S46`; all `R17-Sxx` references in claims resolve to
  `sources/round17_sources.md`.
- Manifests verified: 67 Round-17 hash entries reproduced independently
  (corresponding to `verify_round17`), 70 Round-16 hash entries reproduced
  with 0 mismatches.
- Sibling-lane imports: none in any lane `core.py`/`run_all.py`; third-party
  numeric imports: none.
- Results JSON float literals: 0 across all 9 lanes. `round17_foundations`
  uses `math.log2` only in fields explicitly named `*decimal_support_only*`;
  `round17_balanced` has a `to_float` helper not used in committed results;
  `round17_inverse` uses `random.Random` with declared seeds only.
- Hygiene deviations (4 grouped records, 44 items):
  1. `round17_stabilizer` manifest/results `lane` is `"stabilizer"` whereas
     directory and lane board are `round17_stabilizer`.
  2. `round17_inverse` `source_sha256` includes its own results file.
  3. Missing optional metadata: `ca` lacks `check_count`/`claim_count`;
     `foundations`/`functionals`/`inverse` lack
     `check_count`/`claim_count`/`evidence_type`; `foundations`/`functionals`/
     `inverse` use a `notes` summary string rather than `notes_file`.
  4. 28 stale `provenance_sha256` entries across 7 lanes (below).
- **Integrity defect INT-01:** stale `provenance_sha256` entries in
  `results.json` for `balanced` (2), `ca` (5), `diagonal` (6),
  `functionals` (4), `inverse` (4), `isospectral` (4), `stabilizer` (3):
  recorded `GOAL_SPEC.md` hash `37d9a209...` vs current `c5d1b513...`;
  recorded `report_round16.md` `0807e9ef...` vs current `204e3766...`; plus
  changed Round-16 lane notes/results after correction integration. Manifest
  hashes of committed files still match. Clean-checkout sibling tests:
  **166 passed / 5 failed** (balanced, diagonal, functionals, inverse,
  isospectral determinism tests).
- **Lean:** `proofs/lean/Round17.lean` absent and no `Round17` Lake target;
  `proofs/lean/Round16.lean` present, 0 `sorry`/`admit`/`sorryAx`.

## 3. Caps audit

`data/results.json: caps_audit` records all declared-vs-observed cap checks and
5 violations:

| lane | cap | manifest | results | observed | verdict |
|---|---|---|---|---|---|
| inverse | lp_max_constraints | 12 | 64 | **127** | violated by both |
| inverse | lp_max_variables | 6 | 8 | 7 | manifest violated |
| inverse | network_cut_bound_networks | 36 | 64 | 64 | manifest violated |
| inverse | network_vertices_max | 5 | 8 | 6 | manifest violated |
| inverse | network_edge_dims_max | 3 | 3 | 3 | ok |
| inverse | circuit_matching_n/R_max | - | 8 / 3 | 8 / 3 | ok |
| balanced | charpoly_matrix_size_max | 16 | - | 16 | ok |
| balanced | tensor_local_dim_max | 4 | - | 4 | ok |
| ca | census N/T, spectral configs, frame/rule150/min-depth N sets | declared | - | exact match | ok |
| cw | scan/spectra/support/equivalence d maxima | 200/8/10/8 | - | 200/8/10/8 | ok |
| diagonal | tiny_d, symmetric scan max | {2,3,4,5,25}, 40 | - | exact, 40 | ok |
| foundations | convex_union 8, directions 14, rectangles 3, scan 64, entropy d 30 | declared | - | exact | ok |
| functionals | structural/reflection n 6, cases 4, log q 8 | declared | - | exact | ok |
| isospectral | cyclotomic tuples 4096, OA supports 9/16, groups order 8 | declared | - | exact | ok |
| stabilizer | graph n 6, qutrit computed n 3, code n 5/4 | declared | - | exact (n=4 qutrit explicitly not computed) | ok |

The inverse manifest cap mismatch is a stale-manifest defect; the results cap
`lp_max_constraints=64` is also inconsistent with observed 127 (notes say
"constraints <= 63 after deduplication", which does not hold for
`double_star_6`).

## 4. Convention / definition / field audit table

Full table `convention_table` has 14 rows × 11 subjects with evidence. Summary:

| id | concept | verdict | key evidence |
|---|---|---|---|
| C01 | fields/rings | consistent_with_declared_scope | R/Euclidean, Q, C, GF(2), GF(3), Q(sqrt2/3), cyclotomic Q[z]/(z^4+1) all declared; Q specialisations explicit |
| C02 | leg/basis ordering | consistent_with_declared_scope | lexicographic A-words, CA x0..xN-1,y0..yN-1, 4-party labeled cuts; symmetric cases declared |
| C03 | restriction preorder; GL vs LU gauges | consistent_with_declared_scope | `S<=T iff S=(⊗ local linear maps)T`; balanced/stabilizer explicitly separate G_GL (ranks/prices) from G_U (B) |
| C04 | exact/border/asymptotic rank | consistent_with_declared_scope | cw/distinct hierarchy; isospectral says border rank not claimed for group tensors; CA separates GF(2) λ from Q rank |
| C05 | spectral points/support/quantum functionals | consistent_with_declared_scope | Strassen/CVZ axioms, support/quantum functional values, normalization; no conflation with rank |
| C06 | Euclidean mean-width normalization | consistent | segment length; half-perimeter; unit equilateral W({A,B,C})=3/2; triangles 6,8,21; collinear CA prices 5,13,19,23,25; box W3=a+b+c |
| C07 | balanced/filtered regions | consistent_with_declared_scope | M(T)=closure B(GL·T); moment polytope projection prior; 1-uniform restriction rigidity; perfect-class constant B |
| C08 | tensor-family symbols | **needs_qualification** | balanced `U_4 = Δ_4` collides with little-CW `U_d` at d=4 (D01); all other names distinct |
| C09 | tripod/omega conditional status | consistent_with_declared_scope | 11/11 subjects with omega/tripod/9/4/8/3 mention carry conditional/unverified/open caveats; omega kept symbolic in balanced/functionals |
| C10 | CA rule/boundary/readout/gauge | consistent_with_declared_scope | rule `f_R(l,c,h)=(R>>(4l+2c+h))&1`, periodic ring, full leg readout, port/frame/output-complement gauges declared |
| C11 | arithmetic places/norms | consistent_with_declared_scope | no new adelic/place claim in Round 17; Round-16 arithmetic/adelic preprints remain conjectural/unverified; no Boolean CA model claimed |
| C12 | exact vs numerical labels | consistent | 0 float literals in results; decimal fields labelled support; stabilizer discards floating search |
| C13 | caps and bounded scans | **needs_qualification** | inverse caps defect; other lanes' bounded claims explicitly labelled |
| C14 | quantifier/claim status conventions | consistent_with_declared_scope | claims declare hypotheses/quantifiers/status; 0 bounded-to-unbounded promotion candidates found by the exact heuristic |

Additional conventions findings:
- **D01 symbol collision:** `experiments/round17_balanced/notes.md:322` defines
  `U_4 = Δ_4` (unit tensor rank 4), while `round17_diagonal`/`cw`/`foundations`
  define `U_d = Σ_{j=1}^{d-1}(|0,j,j>+|j,0,j>+|j,j,0>)` (little CW). At d=4
  these differ (rank 4 vs `cw_3`). All local definitions are declared; no
  mathematical result is refuted.
- **D10 CA direction labels:** `round17_ca/core.py::evolve_ring` uses
  `l=x_{i-1}, h=x_{i+1}`; rule 170=f=h maps `y_i=x_{i+1}` and rule 240=f=l
  maps `y_i=x_{i-1}`. Notes table lines 401–402 say the reverse. Computed
  pairings/prices in `results.json` agree exactly with our recomputation.
- **D14 notation:** CA notes/claims write `3 |/ N` for `3 ∤ N`.

## 5. Independent reconciliation (11/11 consistent)

All recomputations and mismatches are in
`data/results.json: independent_reconciliation`.

1. **R01 D_d/U_d/Y_d.** Explicit sparse `U_d,Y_d` and squared-support `D_d`
   for d=2..6: one-party Gram `diag(d-1,2,…,2)`, trace `3(d-1)`, flattening
   rank `d`, normalized spectra `(1/3, 2/(3(d-1))×(d-1))`; D_d equals U_d for
   every d; Y_d flat `1/d`; `B(Y_d)=B(U_d)` iff d=3 (exact rational functions);
   d=2=(1/3,2/3), d=3=(1/3,1/3,1/3). Matches cw d=2..8, diagonal tiny d=2,3,4,
   5,25, foundations entropy rows.
2. **R02 entropy/threshold.** Exact identity
   `4d^3-27(d-1)^2=(d-3)^2(4d-3)` checked d=2..30; sign positive except d=3;
   `27<32` at d=2; exact threshold scan d=2..200: first positive d=25,
   `g(24)=-459`, `g(25)=73`, difference `3d^2-51d+28>0` for d≥17. Matches
   foundations/cw/diagonal; `first_strict_support_d=2` is the strict support
   functional (not the Euclidean threshold), consistent with open Euclidean
   threshold.
3. **R03 Conjecture F formulas.** Support identity
   `max(0,x)+max(0,y)+max(0,y-x)=max(|x|,|y|,|x-y|)+y` checked on a 49-point
   rational grid and exact polygon set equality `Z=(T-T)+v` on the six
   committed triangles (perimeters 12,30,40,32,6,8; half-perimeters
   6,15,20,16,3,4); convex-union support identity on 5 non-trivial rational
   unions ×24 directions; triangulation rectangle identity 3×4=7, 5×12=17,
   8×15=23; regular tetrahedron difference body has 13 distinct vectors,
   support [-4,4], exposed face `{(0,2,2),(2,0,2),(2,2,0)}` (centroid
   `(4/3,4/3,4/3)`), reflection of first vertex `(8/3,2/3,2/3)` absent =>
   non-centrally symmetric, affinely independent; not a zonotope.
4. **R04 functional counterexamples/support harmonics.** Exact polygon
   integration on 3-4-5: `C3=18/25`, `S3=-24/25`, `C5=234/625`, `S5=88/625`;
   `f_{1/2}(T)=159/25`, `f_9(-T)=-12/25`, density min `-17/2`; atomic odd
   witness `F_ν(T)=3`. Support-cone witness finding: committed
   `h_n=2+(1/n²)cos(nθ)` has `h_n''+h_n≥1+1/n²>0` and is **inside** the cone;
   corrected outside witness `g_n=2+(3/n²)cos(nθ)` has
   `g_n''+g_n=-1+3/n²<0` at cos=1 for n≥2 and sup-norm distance `3/n²→0`.
5. **R05 balanced/marginal/symmetric invariants.** GHZ one-party `(1/2,1/2)`
   vs W `(1/3,2/3)` (weighted GHZ equals W spectra; source SA33 refutation
   confirmed); Δ_3, A_3, U_3 all balanced with normalized flat `1/3` rank 3
   on all six cuts (zeros 0 singleton, 6 pair; traces differ 3 vs 6 as expected
   for unnormalized tensors); Δ_4 and M_2 grouped identical normalized flat
   `1/4` rank 4 (zeros 0 singleton, 12 pair), matching inverse/functionals;
   M_2 slice space dim 4, base slices rank 2, all 80 ternary linear
   combinations rank ≠1; `D=diag(1,2,3)` filtered Δ_3 charpoly
   `[1,-1,47449/630436,-5832/62570773]` matches balanced; balanced quantum
   functional values equal local dimension for each named format.
6. **R06 CA/BFG/cut counts.** Direct GF(2) flattening ranks for
   N=3,T=1 six rules all 62 cuts + N=2,T=1 eight rules all 14 cuts = **484**
   cuts: every rank equals `2^{rank_F2 P[J,I^c]+rank_F2 P[J^c,I]}` and flat
   (integer Gram `G²=(norm²/rank)G`); N=3 party-regrouped profiles
   `[2,2,2,2,2,2]` vs mixed leg cut λ=3 (90,60), 2 (102,150), 1 (170), 0
   (204 party); spectral cut count **3248** and `|A|>N` count **1136**
   reproduced exactly (Round-16 half-cut count coincidentally also 3248:
   `8×(2·41+2·162)`; Round-17 all-cut per rule `2·14+2·62+254=406`); rule-150
   transfer orders d(5)=3, d(7)=7, d(8)=4; reversible ECA set
   `{15,51,85,170,204,240}` exactly.
7. **R07 reversible CA EPR prices.** All 54 rows (6 rules × N∈{3,4,5} ×
   T∈{1,2,3}) pairing arrays and exact integer prices recomputed from transfer
   matrices and collinear positions `x_j=2j,y_j=2j+1`; N=5 price table
   `204:T1/T2/T3=5,5,5`, `170:T1/T2/T3=13,23,25`, `240:T1/T2/T3=19,25,23`
   (for 170/240 direction notes see D10).
8. **R08 CW ranks.** U_2 slice-space det `-β²`, rank-one locus 1 line,
   3-term decomposition, border-rank upper 2 polynomial expansion; U_3
   exact Q(i) 4-term decomposition verified coefficientwise, D_(1,1,1)
   isomorphism `(M^T)^⊗3 D=2U_3` verified, slice space dim 3 with no rank-one
   sample; general slice spaces d=2..6. Matches cw small_rank: U2 rank 3 /
   border 2; U3 rank_C 4 / border 4 / Q,R bounds [4,6]; U4 border 5 / rank
   bounds [5,6].
9. **R09 functionals.** Cut-incidence ranks/kernel/reflection fixed space
   n=2..6 exact: rank M 1,3,7,15,31; kernels 0,1,4,11,26; fix(T) equal
   rowspace(M) with dims 1,3,7,15,31. n=3 kernel witness p=(AB,AC,BC), q=2·ABC:
   explicit shared-label tensors both local dims (4,4,4), normalized profiles
   identical flat `1/4` rank4 on all cuts; `Mp=Mq`, vector `(1,1,1,-2)`.
   Rational triangles W2=6,8,21 and cut coefficients `{1,2,3}`, `{2,3,3}`,
   `{6,7,8}`; Farkas `ell(f0)=-8`, `ell(cuts)={2,0,0}`; reflection defects raw
   tripod `+2/3`, normalized `+1/4`, triple `-2`, others 0; T1=M_2/T2=Δ_4
   profiles equal; direct-sum counterexamples `36≠32` and `27/2<27`.
10. **R10 stabilizer/CSS/codes.** Subspace enumeration over GF(2): codes
    n=2..5 counts **5/16/67/374**, distinct labeled lambda profiles
    **2/5/18/92**; graph enumeration n=2..5 graphs **2/8/64/1024**, profiles
    **2/5/18/93**; direct GF(2) flattening rank =2^λ for all 88 codes n=2..4
    over 10+96+938=1044 cuts; symplectic cut count 31664 = 8·6+64·14+1024·30;
    direct graph checks n3/4/5/6 = 24/448/1920/496. Matches stabilizer results
    and Round-16 code profile counts 18/92/693 (n=4/5/6).
11. **R11 conditional price/d=3.** All 29 threshold table rows d=2..30 match
    integer tests; lower bound `max(1,log2(d-1))` strictly below `H_E(Y_d)`
    for all d≥2; `(1/2)log2(108)=(3/2)log2 3+1` via `108=4·27`; d=3 spectra
    coincide flat `(1/3,1/3,1/3)`; interval `[1,(3/2)log2 3+1]` vs
    `(3/2)log2 3` remains open.

## 6. No-substitution / overclaim / priority audit

Details in `no_substitution_overclaim_priority_audit`.

- Prohibited phrase scan (physical energy/new physics/quantum mechanics/
  quantum physics/special relativity/SR/agency/biological/completed theory/
  physical constant/thermodynamic/first thermostat) over Round-17 lanes,
  source ledger, corrected Round-16 report/G11/corrected lanes: **26 hits,
  0 unresolved** (all disclaimer/meta/notation contexts; e.g. Round-16
  `spec_adv` meta-audit text and slice-rank GR/SR notation).
- Unconditional modality scan: **56 hits, 0 unresolved**; every occurrence is
  in conditional/open/negated/algebraic/scope context.
- Targeted overclaim scan for d=25 actual-threshold, U_2 larger/1-bit, and
  unconditional omega/contact phrases: **15 hits, 0 unresolved** (the one
  quoted old U_2 phrase in `foundations/results.json` is explicitly marked
  erroneous/false).
- Broad novelty phrases: **2 hits, 0 unresolved** (all negated/meta).
- Priority markers: all 11 subjects carry explicit prior-literature citations;
  source findings say `partially novel at most`; cw/diagonal/balanced/
  functionals/stabilizer/isospectral/inverse/foundations/ca all cite prior
  work; no bounded scan is promoted as asymptotic.
- **Stale Conjecture-F status hits:** 6 occurrences in the source ledger
  (`round17_findings.md` 50, 98; `round17_sources.md` 290;
  `round17_claims.tsv` SA41 twice), classified as `conflict` D04 (not an
  overclaim of the Round-17 lanes).
- **Source coverage gaps:** source ledger has no rows for CW
  Landsberg–Michalek arXiv:1504.03732 / Landsberg book Prop 5.5.1.1,
  Carlini et al Waring-rank Prop 4.4, or Bläser–Lysikov degeneration (Alman–Li
  CCC 2026 and Coppersmith–Winograd 1990 are present; all cited by cw lane),
  and no rows for Bouchet 1991/1993, Van den Nest–Dehaene–De Moor 2004, or
  arXiv:2507.02185 (cited by stabilizer lane). Source C7 priority verdict is not reconciled with CW15's refuted
  source claim. Source SA20/SA23 remain source-literature snapshots and omit
  CW03's self-contained `rank_C(U_3)=4` (consistent_with_declared_scope, D11).

## 7. Round-16 correction audit

`data/results.json: round16_correction_audit` verifies:

- 27 correction-matrix entries, area counts d=25 14, functional 5, entropy 4,
  Conjecture F 2, higher_dim 1, spectral_realization 1.
- `claims.tsv` 210 Round-16 rows: 161 proved / 26 conjectural / 14
  independently reproduced / 9 refuted.
- Corrected statements present: d=25 relabelled certificate-only/open below
  25; entropy `U_2` `log2 3-2/3≈0.918296<1=H(Y_2)` and
  `H(Y_d)>H(U_d)` except d=3; functional hypotheses A1,A2,A5 + A6/(HL) with
  bare A3 gap and `μ_9`; R16INV-14 proved via F1–F6 with spectral-point
  existence separate; higher-dimensional tetrahedron not a zonotope; corrected
  `round16_separations/notes.md` direction.
- 70 Round-16 manifest hash entries reproduced with 0 errors.
- Corrected-file stale phrase scan: hits all in correction/quotation contexts,
  **0 unresolved**.

## 8. Source ledger and exact external provenance relied on

This lane performed a **read-only snapshot audit**; it did not fetch external
primary documents. Exact versions/URLs/theorems are those recorded in
`sources/round17_sources.md` (R17-S01..R17-S46) and lane literature sections,
including: OpenAI Euclidean geometry revised PDF (Nov 24 2026, community-revised
Dec 10 2026, 87 pp., Theorem 1.1 `thm:main`, Thm 1.2/4.3/5.3/6.1; URL
`https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf`);
CVZ arXiv:1709.07851v3 / JAMS 36(1) 2023 (Thms 1.1, 3.30, 3.35, 4.19,
Cor 4.5); BFGOWW arXiv:1804.04739v2 FOCS 2018 (Thms 1.7/1.13/2.4, Cor 1.8);
CGLV arXiv:1909.04785v2 `comput. complex.` 31(1) 2022 Theorem 1.2; CHL
arXiv:2009.11391v1 Theorem 1.1; Coppersmith–Winograd 1990 Section 11;
Alman–Li arXiv:2605.21738v2 CCC 2026 Thms 1.1–1.4; Alder–Strassen 1981;
Strassen 1969 / Winograd 1971; Rather et al arXiv:2212.06737v2 Eqs.
(19)–(22); Goyeneche–Zyczkowski arXiv:1404.3586; Bouchet 1991/1993;
Van den Nest–Dehaene–De Moor 2004 PRA 69 022316; Bravyi–Fattal–Gottesman
quant-ph/0504208 Eq. (2); Oum–Seymour rank-width/cut-rank; arXiv:2503.22633v1
Thm 1.4/1.9; arXiv:2507.02185. All such external statements remain
**conjectural/conditional** from worktree data alone; their hypotheses and
unverified-preprint status are preserved.

## 9. Discrepancy register (16 entries)

| id | domain | subject | verdict |
|---|---|---|---|
| D01 | convention | U_4=Δ_4 vs little-CW U_d symbol collision | needs_qualification |
| D02 | integrity | 28 stale provenance hashes / 5 failing determinism tests | needs_qualification |
| D03 | caps | inverse manifest/results/observed cap mismatch (127 constraints) | needs_qualification |
| D04 | source | source ledger says Conjecture F remains open (6 hits) | **conflict** |
| D05 | source | CW/stabilizer primary-source coverage gaps; C7 vs CW15 | needs_qualification |
| D06 | proof gap | h_n support-cone witness is inside the cone; g_n correction | needs_qualification |
| D07 | quantifier | diagonal claim 15 "over Q only d=3" overbroad | needs_qualification |
| D08 | rank field | balanced U_3 rank [4,6] vs CW rank_C=4 | needs_qualification |
| D09 | claim text | inverse claim 08 zero-eigenvalue count wording | needs_qualification |
| D10 | CA convention | notes rule170/240 direction labels swapped | needs_qualification |
| D11 | source scope | SA20/SA23 omit CW03 rank_C=4 self-contained proof | consistent_with_declared_scope |
| D12 | convention | balanced U_4/functionals T2 equivalent omega pair | consistent_with_declared_scope |
| D13 | quantifier | diagonal log2(d-1) vs sharper max(1,log2(d-1)) | consistent_with_declared_scope |
| D14 | CA convention | `3 |/ N` ambiguous notation | needs_qualification |
| D15 | integrity | determinism tests rewrite sibling files | needs_qualification |
| D16 | Lean | Lean17 not merged / no Round17 Lake target | consistent_with_declared_scope |

Verdict ledger: 52 entries (19 consistent, 16 consistent_with_declared_scope,
15 needs_qualification, 2 conflict — D04 and the SOURCE-priority aggregate).

## 10. Open risks and honest limits

1. Stale provenance hashes + 5 failing sibling determinism tests must be
   repaired at integration (or provenance made informational).
2. Source-ledger Conjecture-F status conflict must be repaired before claims
   integration; source coverage gaps for CW/stabilizer sources should be added.
3. Inverse caps declaration defects (manifest and results) must be fixed.
4. Notation/quantifier qualifications D01, D06–D10, D14 should be applied to
   the affected lane claims/notes during integration.
5. Lean17 is absent; no Round-17 result is yet formally kernel-checked.
6. External preprint dependencies (Euclidean Thm 1.1/5.3, ordinary-sum bound,
   omega≥9/4, tripod contact 8/3, arXiv:2503.22633v1 Thm 1.4, arXiv:2507.02185)
   remain conditional and were not re-fetched here.
7. Phrase/modality/novelty scans are deterministic regex/context heuristics,
   not semantic proofs; disclaimer windows are recorded for manual review.
8. Caps audit covers data-exposed maxima; it does not recount every internal
   loop iteration in every lane.
9. Bounded exact certificates (e.g. 484 CA cuts, 1,044 code flattenings,
   5×24 convex-union directions) support audit verdicts only and do not prove
   unbounded/asymptotic statements.
10. Running sibling determinism tests mutates sibling files; we restored the
    worktree before commit (`git status` clean except this lane's owned files).

## 11. Reproduction

```
python3 -m experiments.round17_spec_adv.run_all
python3 -m pytest -q tests/test_round17_spec_adv.py
python3 tools/verify_manifests.py
python3 -m pytest -q tests/test_round17_*.py   # sibling snapshot: 166 passed, 5 failed (see D02)
```

Owned outputs: `core.py`, `run_all.py`, `data/results.json`, `manifest.json`,
`notes.md`, `claims.tsv`, `tests/test_round17_spec_adv.py`.


> **Post-repair addendum (integration).** The original Wave-2 audit recorded 16 discrepancies
> (D01–D16), including stale provenance (28 entries in 7 lanes), inverse caps mismatch
> (LP constraints 127 > 64 > 12), balanced U_4 notation collision, source-ledger stale
> Conjecture-F-open statements and CW/stabilizer coverage gaps, support-cone witness wording,
> diagonal/balanced/inverse/CA notation fixes, Lean17 not yet merged, and non-hermetic
> determinism tests. Integration repaired all contract/notation/caps/provenance issues:
> all lane provenance refreshed (0 stale), caps aligned to 128/8/64/8 with 0 violations,
> balanced uses Delta_4 (no U_4 collision), source ledger records Conjecture F as proved
> abstractly by foundations F1–F6 with spectral existence separate plus supplemental CW/
> stabilizer sources, support-cone witness corrected with outside-cone g_n, Round-17 Lean
> merged (41 public theorems, 4 tests, Lake target, 65 jobs), and Round-17 tests grouped
> sequentially. Refreshed audit: **243 checks 0 failures**, 0 contract violations, 2 hygiene
> records, convention counts consistent 2 / scope 12 / needs 0 / conflict 0, discrepancy
> counts consistent 3 / scope 13 / needs 0 / conflict 0, verdict ledger 52 entries with
> consistent 25 / scope 27 / needs 0 / conflict 0. Original findings are retained in the
> discrepancy register with `original_verdict` and `post_repair_resolution` fields.

> **Post-remediation note.** The Wave-1 specification audit above predates the
> remediation lanes `round17_geoexist` and `round17_uncond` (and the post-merge
> `round17_higherdim` lane). Those lanes are audited independently in
> `round17_audit2`; the Wave-1 result that its own 9 lanes established no
> unconditional geometric-price separation remains true, and is superseded for
> the declared finite-metric GP1–GP8 class by the remediation `D_2/U_2`
> `P_theta` separation.
