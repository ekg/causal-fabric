# Round-17 coordinator notes (`my00tti9-z7em1j`)

Goal: establish whether the complete labeled bipartition singular-value
spectral profile `B(T)` determines geometric tensor prices; construct rigorous
counterexamples or determination theorems; eliminate local-filtering artifacts
via balanced/intrinsic/filtered-region formulations; use CA spacetime as exact
laboratory; complete/correct Round 16 first.

## Status

- Round-16 checkpoint `a8c74b1` (2,524 tests, Lake 61 jobs, 70 Round-16
  manifest hashes, 3,274 claims / 209 Round-16).
- Round-17 scaffolding committed at `88b3067`: `ROUND17_BRIEF.md`,
  `LANE_BOARD_ROUND17.md`, claim prefixes (`R17*`), `verify_round17`,
  `reproduce.sh --full` Round-17 waves, project agent `round17-worker`.
- `web_search` availability verified at startup for background
  `round17-worker`: `web_search`, `fetch_content`, `get_search_content`,
  `source_check` all available; test query on tensor-geometry asymptotic
  spectrum returned 5 sources with stored content (`my00vkk4vwtump`).
- Wave 1 dispatched in isolated worktrees (workflow
  `f0c5fd58-d1bf-441b-ab59-d34234dfcf7e`): `foundations`, `diagonal`,
  `balanced`, `cw`, `stabilizer`, `isospectral`, `functionals`, `inverse`,
  `ca`, `source`. Wave 2 prompts prepared (`lean17`, `adv`, `spec_adv`) to run
  after Wave-1 merge/reconciliation.

## Coordinator mathematical checks (to be reconciled with lanes)

### Conjecture F proposed proof — provisional verification

- For `T=conv{0,u,v}`, `T+(-T)` equals (up to translation by `-u`)
  `[0,u]+[0,v]+[0,u-v]`: for linear coordinates `a=u·x,b=v·x,c=(u-v)·x=a-b`,
  `max(0,±a,±b,±c) = max(|a|,|b|,|a-b|) = (|a|+|b|+|a-b|)/2`, while
  `max(0,a)+max(0,b)+max(0,a-b)-a = (|a|+|b|+|a-b|)/2`; hence translation
  invariance + Minkowski additivity + segment law give
  `f(T)+f(-T)=f(T+(-T))=|u|+|v|+|v-u|=perimeter(T)`.
- Triangle upper bound on `T` and `-T` gives both ≤ half perimeter and sum
  equals perimeter, forcing equality for every triangle.
- Convex-union support identity: for convex `K=A∪B` with nonempty convex
  `D=A∩B`, `h_A+h_B=h_K+h_D` (proof: `h_{A+B}=h_A+h_B`; let
  `x_A,x_B` maximize `u` on `A,B`; if `h_A≤h_B`, segment `[x_A,x_B]⊂K`
  meets `D` at a point with support equal to `h_A`, and `h_D≤h_A`, giving
  `h_D=h_A=min(h_A,h_B)`); hence `A+B=K+D` and
  `f(K)=f(A)+f(B)-f(D)`.
- Triangulation induction yields `f(K)=perimeter(K)/2` for every convex
  polygon; monotonicity (plus Minkowski additivity/segment law) implies
  Lipschitz/Hausdorff continuity and squeezes `f` on arbitrary convex bodies
  between inscribed/circumscribed polygons, yielding `f=W_2` in the plane.
- **Higher-dimensional provisional route:** planar-subspace restriction gives
  `f=W` on every planar convex body in every 2-plane. For general `n`,
  continuity+Minkowski additivity gives a signed Radon measure `μ` on
  `S^{n-1}` with `f(K)=∫h_K dμ`; vanishing of `g=f-W` on all planar bodies
  implies every 2-plane pushforward of `μ` annihilates all support functions
  (which span a dense subspace of continuous functions), hence is zero; the
  Fourier slice theorem over all planes forces `μ=0`, so `f=W` in every
  dimension under continuity (and monotonicity supplies continuity). Need
  lanes to check the support-function-span density and exact weakest
  hypotheses; analytic/existence steps separate from Lean finite core.

### Corrected readings

- `d=25` is the first integer satisfying the *sufficient inequality*
  `d^3>27(d-1)^2`; it is not proved to be the actual tensor-price separation
  threshold. Actual threshold in `[?,25]`, with `d=3` open (all normalized
  bipartite spectra coincide there). Must correct all Round-16
  claims/report/spec/ledgers.
- `U_2` normalized squared Schmidt spectrum `(1/3,2/3)`, entropy
  `-1/3 log2(1/3) - 2/3 log2(2/3) ≈ 0.918295834` bits < 1 bit for `Y_2`;
  uniform maximizes entropy at fixed dimension.
- Functional classification: need exact hypotheses for signed Radon
  representation (continuity/Lipschitz/homogeneity/additivity/segment law/
  translation invariance); avoid silently equating arbitrary continuous
  Minkowski-additive with monotone/support-function-span Lipschitz classes.

### Weighted diagonal construction and balanced observation

- `D_d=√(d-1)|000>+√2 Σ_{j=1}^{d-1}|jjj>` has all three one-party Gram
  matrices `diag(d-1,2,…,2)` normalized by `3(d-1)`, identical to `U_d`; for
  3 parties complete labeled bipartition spectra are exactly single-party
  Gram spectra, so `B(D_d)=B(U_d)` for all `d≥2`.
- `D_d=(A⊗A⊗A)Y_d` with diagonal `A=diag((d-1)^{1/6}, 2^{1/6},…)` over C
  (literal cube-root check), so `D_d` and `Y_d` are locally `GL`-equivalent;
  restriction-monotone prices satisfy `P(D_d)=P(Y_d)`. Combined with Round-16
  Euclidean upper-bound certificate gives conditional `P_E(D_d)>P_E(U_d)` for
  `d≥25`; actual threshold open. This resolves the *literal* full-spectrum
  question relative to the conditional Euclidean framework, but uses the
  local-filtering loophole (ordinary Schmidt spectra are `LU`-invariant, not
  `GL`-invariant, while prices are `GL`-invariant).
- **Balanced `d=3` observation (coordinator candidate):** `Y_3` and `U_3` are
  both balanced (`ρ_i=I_3/3`) and have identical complete bipartition spectra
  (all cuts single-party vs rest). `Y_3` has tensor rank 3 (diagonal
  lower bound flattening rank 3 + 3-term expression); `U_3=cw_2` has known
  tensor rank `q+2=4` (must be independently proven/verified). Hence a
  balanced pair with identical complete bipartition spectra and different exact tensor rank
  `R_C=3` vs `4` and restriction orbit exists already at `d=3` (Level I
  intrinsic structural separation), without local-filtering loophole; border-rank and single-copy subrank differences are certified; asymptotic rank
  R~(U_3) is open in [3,3.931) (not 4; CHL square border rank 16 is not a lower
  bound; R~=3 implies ω=2); geometric-price separation at d=3 remains open. Reconcile with `cw`, `balanced`, `diagonal`,
  `adv`.

## Integration plan

- Merge Wave-1 branches (owned paths disjoint), reconcile any conflicting
  claims; refresh claims/manifests; apply Round-16 corrections in main and
  refresh provenance for lanes that hashed Round-16 files.
- Launch Wave-2 Lean, adversarial and spec audits; repair findings; add
  `Round17` Lake target if feasible and build.
- Write `report_round17.md`, GOAL_SPEC G12, docs/status/README, standalone
  manuscript if a result survives; run `bash tools/reproduce.sh --quick`,
  commit/push clean, update tasks and goal.

## Final integration status

- Wave-1 lanes (foundations, diagonal, balanced, cw, stabilizer, isospectral,
  functionals, inverse, ca, source) + Round16 corrections + Lean17 (41 public
  theorems, 4 tests, lakefile Round17 target) + adv/spec_adv all integrated.
- Post-repair audits: `round17_adv` 94 checks 0 failures; 216-claim ledger
  100 replicated/75 qualified/0 refuted/41 underdetermined; 27 R16 corrections
  verified; provenance stale 0. `round17_spec_adv` 243 checks 0 failures;
  20 claims; 0 contract violations; 2 hygiene records; convention counts
  consistent 2/scope 12/needs 0/conflict 0; discrepancy 3/13/0/0;
  ledger 25/27/0/0; reconciliation 11/11; prohibited/unconditional/targeted/
  broad scans 0 unresolved; Lean Round17 present 41 theorem keywords, 0 sorry,
  Lake target present.
- Final claims: 3,516 total / 241 Round-17 (192 proved, 22 conjectural, 21
  independently reproduced, 6 refuted), 13 R17 claim files. Final quick:
  2,723 passed / 218 files in 87.9s; Lake 65 jobs; round16_hashes=70,
  round17_hashes=85. Report §6/§8, manuscript_round17.md, GOAL_SPEC G12,
  ASSUMPTIONS/COUNTEREXAMPLES/REFINEMENT/STATUS/README updated; clean
  commit/push to origin/main; task ledger and goal completed.

## Post-rejection remediation (auditor response)

- Lean: `proofs/lean/Round17.lean` extended to **43 public theorems** with
  `support_union_min_identity` (abstract convex-union minimum-support identity)
  and `square_split_support_identity` (explicit unit-square diagonal split in
  four integer directions); tests updated, Lake build 65 jobs, no sorry/admit.
- Corrected conditional summaries (balanced d=3 exact rank unconditional;
  border/asymptotic/subrank dependencies explicit) in README/STATUS/GOAL_SPEC/
  report/manuscript; scoped CA O1 to cut-determined/cut-collapse prices while
  general additive-price separation stays open; fixed U3/W3 notation; added full
  exact D4/Q8 characteristic polynomials on all 14 cuts and a dedicated test.
- New remediation lanes merged: `round17_geoexist` (22 claims, 15 tests;
  CVZ-induced admissible geometric price on every 3-point metric, normalization
  obstruction, two-party rank uniqueness, perimeter identity, 4-point non-planar
  star, unconditional D2/U2 separation, 3-qubit dichotomy) and
  `round17_uncond` (22 claims, 22 tests, 41 checks; D2/U2 ranks, CVZ quantum
  functional separation F_theta(D2)=2 vs (27/4)^{1/3}, finite spectral-space
  realization, all-d≠3 F_theta separation, balanced/4-party blind negatives).
- Unconditional resolution within GP1–GP8: `B(D_2)=B(U_2)` and
  `P_theta(D_2)-P_theta(U_2)=1/2 log_2(32/27)>0` (entropy log gap
  `5/3−log2 3=(1/3)log2(32/27)>0`); source Euclidean `P_E` at d=2,3 and
  balanced/4-party cases remain open; D_2 is GL-equivalent to GHZ_3 so the
  local-filtering loophole persists. These lanes address the central finite-
  metric objective without assuming unverified preprints; a fresh independent
  adversarial audit `round17_audit2` is launched to check the new central
  result and the all-dimensional Conjecture F lane `round17_higherdim`.
- All-dimensional Conjecture F (`round17_higherdim`): A1,A2,A5,TB+HL/A6
  force f=W_2 for every n≥2; cosine/Funk injectivity on even measures,
  hyperplane moment annihilation, and planar F1–F6; tetrahedral non-zonotope
  obstruction only against direct segment-decomposition proof route.

- 3-party spectral-point realization (`round17_realize`): every universal spectral
  point F satisfies `F(iota_ab M)=rank(M)^{e_ab}` and induces a GP1–GP7
  finite-metric price on `X={0,1,2}` (full-set `log2 F(T)`; GP8 iff pair-delta
  sum 2); conversely GP3 factorization gives a full-set spectral point. Hence
  GP1–GP7 separation is equivalent to universal spectral-point separation;
  balanced Δ4/M2 GP1–GP7 separator exists iff ω>2 (open), and ω>2 implies one
  for Y3/U3 via corrected `R~(cw_2)=3 ⇒ ω=2` and `R~(U_3)∈[3,3.931)` (not 4;
  CHL square border rank 16 is not a lower bound on asymptotic rank).

- New research lanes integrated from second wave: `round17_openai` (direct
  primary-source OpenAI proof audit; P_E existential/noncanonical; flat law
  conditional; d=2 [1,2], d=3 straddling, d>=25 conditional); `round17_spectral`
  (balanced CVZ blindness, SDW support=quantum, edge gamma rigidity,
  diagonal-pair criterion, graph T_lq obstruction); `round17_regular` (M^∞
  compactness/entropy/bipartite classification/strict enlargement, D4/Q8 exact
  LU equivalence, OA/AME rank16/QF20/7, additive-CA λ-QF no-go/Rule150 depth);
  `round17_fourparty` (connected balanced all-n>=4 matched-B family with exact
  rank 2^{n−1} vs >=2^{n−1}+1, restriction-incomparable, laminar-blind,
  controlled Bell-lift). Fourparty and research audits launched/merged as
  independent checks; geometric-price separation and source P_E limits remain
  open.

- Independent audits merged and remediated: `round17_fourparty_audit`
  (follow-up commit 2b9c89b; 10 claims, 16 exact checks 0 failures; all-n
  family, laminar blindness, D1-D4 resolved, D5 wording fixed, 0 refutations;
  Houlberg prior caution); `round17_research_audit` (commit 1fc4ec6;
  14 claims, 63 checks 0 failures; 26/26 artifact refetch, 58 quote windows;
  nine qualifications applied to target lanes; post-remediation 38 confirmed +
  5 qualified, current citation/provenance clean, 0 refuted). Final quick:
  2,877 tests/229 files, Lake 65, 70 R16 + 166 R17 hashes/22 manifests, claims
  3671 total/396 R17 (310/44/34/8).

- Wave-3 merged and audited: `round17_balanced_adv` (12 claims; scoped flat
  quantum evaluation; U2^4 crossing-upper refutation preserved as R17BALADV-12;
  class K; reductions; T1/T2 ratio), `round17_spectral_adv2` (10 claims;
  maximal-rank all-theta, non-laminar upper no-go, support/grouping/D4Q8/T_lq),
  `round17_minfty_adv` (13 claims; M∞ rank mass/U_d/tensor-power non-invariance/
  entropy transfer/Rθ monotonicity/single-copy/determination), `round17_ca_level5`
  (11 claims; L5 spread/wire, causal bridge B1-B5, Rule150 table, B-factorizable
  no-go, bounded censuses), and independent `round17_wave3_audit` (12 claims,
  32 checks 0 failures; 46 claims post-remediation 29 replicated/16 qualified/
  1 historical refuted R17BALADV-12/0 underdetermined; 11 primary sources).
  Final quick: 2956 tests/234 files, Lake 65, 70 R16 + 205 R17 hashes/27
  manifests, claims 3729 total/454 R17 (356/49/39/10).

- Wave-4 merged and audited: `round17_fourparty_nonflat` (18 claims; alternating
  twisted pair LU/C4 correction, Pauli M2(C) connected balanced all-flat
  non-LU/non-GL/restriction-incomparable pair, nonflat conjugate non-LU pair,
  cocycle enumeration, bounded scans), `round17_spectral_exotic` (12 claims;
  rank-only classification k=3,4, operation/algebra refutations, U2^4/W
  intervals, ALP T36,25 witness, QG4/collapse no-go), `round17_wave4_audit`
  (12 claims, 33 checks 0 failures; 30 claims 20/10/0/0 + corrected
  isospectral note; documentation fixes applied). Final quick: 3005 tests/237
  files, Lake 65, 70 R16 + 230 R17 hashes/30 manifests, claims 3771 total/496
  R17 (391/53/41/11).

- Wave-5 merged and audited: `round17_exotic_regularized` (12 claims;
  regularized lower/upper candidates, flat evaluation, operation/algebra/
  slice/support entropy no-gos, exact S15 gap), `round17_interval_subrank`
  (15 claims; VZ interval Q~/R~ exact/bounds, box restrictions, algebra C4 vs
  M2, tensor-power rank multiplicativity, endpoint/GP scope, pair no-go),
  `round17_wave5_audit` (12 claims, 21 checks 0 failures; 27 claims 11/15/
  1 historical partially-refuted R17INTV-11 corrected/0/0; D1-D8 repairs;
  D7 validates [2,4]). Final quick: 3044 tests/240 files, Lake 65, 70 R16 +
  256 R17 hashes/33 manifests, claims 3810 total/535 R17 (420/62/42/11).

- Wave-6 merged and audited: `round17_endpoint_exact` (16 claims; R~(D4)=
  R~(Q8)=20, Q~D4/Q8∈[6,8], OA± Q=3/Q~∈[3,4], rect Q=1/Q~∈[4/3^(3/4),2],
  twisted Q~∈[sqrt(5),4] after n=2 <5>_4 box refuted packing r≤2^n, K4
  box/GIT), `round17_spectral_status` (10 claims; F~_theta axioms only
  mult/add open, Choi/determinant/finite-power/no-gos), `round17_wave6_audit`
  (9 claims,14 checks 0 failures; 26 claims 16/9/1 historical partially-
  refuted R17EXACT-06 corrected/0/0; D1-D8 repairs). Final quick: 3081
  tests/243 files, Lake65, 70 R16+279 R17 hashes/36 manifests, claims 3845
  total/570 R17 (446/69/43/12).

- Wave-7 merged and audited: `round17_ftilde_axioms` (12 claims; F~ axioms,
  retracted superadditivity, deficit, corrected 2^R additive criterion,
  Psi reduction/sufficiency), `round17_k4_subrank` (18 claims; K4=T2(C4)
  up to bit swap, Q~(K4)=4, Q~(D4/Q8)=8, R~=20, intervals [8,20],
  Q(K4)=2 via slice+box, Q(Tpauli)∈[2,3], boxes/tightness/stabilizer),
  `round17_wave7_audit` (8 claims,14 checks 0 failures; 30 claims 16/10/
  3 historical not_established/1 historical partially_refuted/0; all fixed
  post-audit). Final quick: 3114 tests/246 files, Lake65, 70 R16+302 R17
  hashes/39 manifests, claims 3887 total/612 R17 (480/74/44/14).

- Wave-8 merged and audited: `round17_ftilde_status` (12 claims; minimal
  spectral envelope, localization, dichotomy, deficit/2^R criteria, S filter
  bracket, toy no-go, exponential rate), `round17_oa_subrank` (14 claims;
  twisted <6>_4 boxes Q~∈[sqrt6,4], n=2 monomial maxima 6/9, P4 cluster,
  Fourier/hypergraph46/F2 quotient/tightness obstructions, T1_m graph Q~=2,
  OA [3,4], no endpoint separator), `round17_wave8_audit` (6 claims,20 checks
  0 failures; 26 claims 18/7/1 historical partially_refuted R17FSTAT-10
  corrected/0/0; D1-D7 fixes). Final quick: 3138 tests/249 files, Lake65,
  70 R16+325 R17 hashes/42 manifests, claims 3925 total/650 R17 (510/77/47/16).

- Wave-9 merged and audited: `round17_tcsf` (13 claims; support/TSC box
  equivalence, Kleinberg arXiv:1605.08416v1 Def1/2 Thm1/2 Sec3 + KSS/BCCGNU/
  Pebody, exact `Q_M~=2^{2H_2(1/3)}=9/2^{4/3}=(729/16)^{1/3}`, coherent
  `Q~ in [3.571652...,4]`), `round17_tcsf_audit` (12 claims,7 checks 0; 3
  qualified/0 core refuted), `round17_coherent` (13 claims; `Q=max_B Q_M`
  theorem, exact counterexample Q_M=1<Q=2, n=1 bounds, P4 bracket),
  `round17_pauli` (19 claims; party-0/D-leg gauge scope, identical monomial
  boxes, PT/algebra/Fourier separation, no spectral separation),
  `round17_balcon` (15 claims; 22-row master table/8-pair ledger, power
  identity, Q_M/Q_M~ spectral refutations, class-K blindness, no new
  endpoint/GP1–GP7 separator), `round17_wave9_audit` (13 claims,31 checks 0
  failures; 72 target claims 52 confirmed/14 qualified/6 open/0 refuted;
  D1-D12/Q1-Q12, actionable fixes applied post-audit). Final quick: 3196
  tests/255 files, Lake 65, 70 R16+373 R17 hashes/48 manifests, claims 4010
  total/735 R17 (570/94/54/17). Open: exact coherent Q~ in [3.571652...,4],
  coherent improvement over monomial rate, exotic points, omega>2,
  R~(U3)>3, source P_E.

- Round-18 goal `my0rmxio-n1hkoc` integrated 27 lanes across six campaigns and wave audits:
  exact Q(T_pauli)=2 (4 routes + reconciliation), exact Q(M_2)=2 (audited, novelty refuted),
  coherent targets/quadratic bound/open Q<=N/2, algebraic group-basis/gauge/moment results,
  corrected GF(4) OA catalogue, slice/polynomial/spectral/operator no-gos, Rule-150/nonlinear CA
  extensive separations and CA bridge/audit corrections, heterodox critiques. Final snapshot:
  4397 claims (387 R18: 255 proved/98 indep reproduced/22 conjectural/12 refuted), 3491 tests/282 files,
  70 R16+373 R17+174 R18 hashes/27 R18 manifests, Lake 65; docs report_round18.md/manuscript_round18.md.
