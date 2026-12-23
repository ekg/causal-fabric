# Round-16 coordinator notes (`mxztma9n-5mt5sl`)

## Scope and mathematics-first policy

Round 16 extends tensor geometry into a geometric theory of intrinsic
computational complexity: dedicated reconstruction of Euclidean/arithmetic
tensor geometry and dequantized/nonnegative-rank theory, new exact
invariants/theorems linking multilinear dependence/asymptotic spectra to
network geometry, inverse boundary-tensor reconstruction, CA spacetime exact
laboratory, separations/algorithms, Lean core, source audit, and independent
adversarial/spec audits. Standards: exact fields/rings and quantifiers, exact
arithmetic for central claims, bounded finite checks only as support, status
labels (proved/independently reproduced/numerically supported/conjectural/
refuted), preserve negative/obstruction/gap results, no catalogue/engineered-
example/definitional-consequence/verification-volume substitution. Positive
conditional pillars (`ω_F<9/4`, tripod contact 8/3) stay conditional; sustained
failure allowed and recorded with rigorous obstructions/sharpened questions.

## Stages and lanes

- **Stage A (understanding phase), merged at `44a2620`, `b81e9a5`, `78c213d`,
  `ee8c5e5`; integration `b6327f8`:**
  - A1 `tensor-foundations` (`66af57d`): `experiments/round16_tensor_foundations`;
    reconstructed Euclidean Thms 1.1/1.2/3.1/4.3/5.1/5.2/5.3, spectral-point
    definitions, tripod, arithmetic/adelic statements; 12-entry invariant
    inventory, 12 proof gaps, 18 open problems P1–P18; 17 claims, 13 tests,
    31 checks 0 failures.
  - A2 `source-audit` (`a6254f7`): `sources/round16_sources.md`,
    `round16_findings.md`, `round16_claims.tsv`; 51 entries (21 Direct, 17
    Abstract, 7 Metadata, 6 Reported), 32 claims; theorem-number/Dec-10
    attribution, Lean 379 scope/no pointwise gate, unverified ω chain; open
    questions.
  - A3 `euclidean-chart` (`db66188`): `experiments/round16_euclidean_chart`;
    calibration EPR/GHZ negative control, null-direction `(e_ij+u,g-2u)`,
    tripod shifts `2u/3`, conditional `D_*=8/3` vs 3/`ω<9/4`, cut-integral
    `36≠32` failure, 4-party rectangle prices 7/6/10, convexity non-uniqueness;
    18 claims, 25 tests.
  - A4 `arithmetic-geom` (`a146080`): `experiments/round16_arithmetic_geom`;
    arithmetic/adelic reconstruction from full LaTeX sources, exact SNF atlas
    (41 rules/1477 entries), place-dependent quadratic-multiplication rank gap,
    no CA/adelic instance applicability; 15 claims, 19 tests.
  - Stage-A verification: 57 round16 tests passed; claims 3,147 (82 R16:
    59 proved/19 conjectural/3 refuted/1 independently reproduced);
    `round16_hashes=21`.

- **Stage B, merged at `a34ebd8` (individual merges B1–B6):**
  - B1 `ca-lab` (`c411743`): additive-CA flattening-rank theorem
    `rank_Q=rank_GF2=2^λ` (3248 cuts 0 mismatches; affine 328), flat spectra
    (328), locality bound (211,440 cuts), open-boundary formula (1624),
    Frobenius calibration family t=2^k, BFG spectral-collapse no-go conditional,
    frame-orbit equivalence `P_90=S^tP_102=S^{2t}P_60`, field-rank separations
    Rule 110 T=2 (GF2 4/Q 5), Rule 22 N=4,T=2 (GF2 8/Q 9 det −2), finite
    screens, MPO baseline; 17 claims, 19 tests.
  - B2 `invariants` (`7e42302`): complete classification of continuous
    translation-invariant Minkowski-additive planar segment-law prices
    `f=W_2+L_ν`; refuted A3 conjecture via `μ_ε=(1/2+ε cos3θ)dθ`
    (`W_2=6`, `f_{1/2}=159/25`); central/rotation symmetry forces `W_2`;
    exact rational Fourier certificate; party-cut rank-profile/spectrum
    restriction obstructions `W` vs `GHZ`, `Δ_4` vs `M_2`; Conjecture F;
    16 claims, 19 tests.
  - B3 `inverse` (`1ed3645`): flat-spectrum/connectivity `2^λ`; gauge lemma;
    matroid rank-oracle reconstruction `1+n+⌊n²/4⌋`; `λ≡0` characterization;
    GHZ_3 vs W_3 all-cut-rank no-go; graph cut-rank reconstruction on
    64/1024/729 graphs; CA calibration pair 90/102/170 and leg witness rank
    8 vs 4; open spacetime decoder all 256 rules; depth no-go
    `Rule170^3≡Rule204^1`; price identifiability; 16 claims, 21 tests.
  - B4 `separations` (`294667c`): cut-collapse theorem `H_E(Y)=Σ_U
    a_U(S)λ_Y(U)` `a_U≥0` (conditional source Thm 1.1), exact rational
    certificates 4 configs/2209 products; `diag_d` vs `W_d` separation iff
    `d³>27(d−1)²` first at d=25/all d≥25; tripod conditional gap `2u/3`;
    cut-kernel n≤6 (3,7,15,31; kernels 1,4,11,26; extra 0,0,1,6); dichotomy
    `c=3p/2`; algorithms; 16 claims, 21 tests, 27 checks 0 failures.
  - B5 `competitive-discovery` (`0407336`): pointwise max-Möbius and Gaussian
    mean-width reflection identity; explicit nonnegative cut decomposition
    `W_x(S)=Σ_cuts λ_x(U)c_U(S)`; matched-cut obstruction on shared-label
    products; triple cut-cone/tripod non-cut defect; exact GF(2) CA party-cut
    profiles 90/102; 14 claims, 8 tests, 343 pointwise vectors.
  - B6 `lean-tensor-geometry` (`41ef3ab`): `proofs/lean/Round16.lean` 45
    public + 11 private kernel-checked theorems, no sorry/admit, import
    `Contextual`; spectral-point algebra, EPR/GHZ calibration/null-direction,
    tripod D_* and 8/3 vs 3/9-4 rational relations, four-party/cut-integral
    countermodels, finite-set valuations, Boolean CA linear/Frobenius/shift,
    `2×2` rankLE certificate; 12 claims, 3 tests; Lake `Round16` target added to
    `lakefile.toml` defaultTargets; Lake build 61 jobs.
  - Integration at `a34ebd8`: added `Round16` Lake target, rebuilt claims
    (**3,238 total, 173 R16: 137 proved/26 conjectural/6 refuted/4
    independently reproduced**), verified manifests (`round16_hashes=56`),
    round16 tests **148 passed in 43.76s**.

- **Stage C (dispatched after Stage B integration, workflow
  `a458c0c9-1ae0-4a98-b444-6e417848b597`):**
  - C1 `tensor-adv` prompt `/tmp/round16_prompts/tensor-adv.md` -> owned
    `experiments/round16_adv/`, `tests/test_round16_adv.py`.
  - C2 `spec-adv` prompt `/tmp/round16_prompts/spec-adv.md` -> owned
    `experiments/round16_spec_adv/`, `tests/test_round16_spec_adv.py`.
  - Both fresh, non-importing audits with exact field checks/verdicts/
    discrepancy ledgers, no-substitution checks, schema/axiom/conditionality
    audit; merge/repairs/re-audit after completion.

## Key Stage-B technical outcomes / reconciliation notes

- B2 invariants refutes the "Minkowski additivity forces mean width" A3
  conjecture and gives complete classification `f=W_2+L_ν`; this supersedes any
  tentative A3 wording that treated additivity as forcing normalized mean
  width.
- B4 cut-collapse theorem requires stated source Euclidean Thm 1.1 (and exact
  placement/shared-label hypotheses); all coefficient positivity/certificates
  are exact Q; matched-cut separation refuted by B5 Möbius decomposition, while
  the `diag_d`/`W_d` rank-level separation is genuine only for
  `d≥25` (threshold) and is not claimed for full spectra (`d≠3` separate).
- B1 additive-CA theorem distinguishes linear/affine; strict GF(2)/Q field gap
  is declared on the 0/1 graph tensor, not local-orbit invariant; finite
  screens bounded only; B1-13 open.
- B3 inverse theorems are promise/labeled: GHZ/W and CA pair are exact no-gos;
  graph reconstruction assumes labeled party cut ranks of a weighted wire
  graph; non-stabilizer full spectra and general depth/locality/treewidth
  remain open.
- Lean Round16 scope note preserved: conditional rational/Boolean core only;
  does not formalize spectral-flat existence, CAT(0)/analytic mean-width,
  unconditional 8/3 contact or ω=9/4 pillars.
- Source audit (A2) remains authoritative for priority/conditional status;
  all novel claims scoped `partially novel at most` where appropriate, with
  source-audited conditional architecture (ω_F<9/4 unverified preprint, Lean
  379 finite CAT(0) only).

## Open items / next steps (tracked)

- Read Stage-C results, merge both lanes, repair discrepancies, refresh each
  lane manifest/results if edited, rebuild claims, rerun Round-16 tests.
- Fill `report_round16.md` §6 adversarial/spec verdicts and §8 final counts;
  update STATUS.md / README.md Round-16 sections.
- Run `bash tools/reproduce.sh --quick` 0 failures, Lake jobs, manifests,
  clean commit/push to origin/main; mark remaining tasks
  (`adversarial-proof-audit`, `synthesis-verification`) complete; final
  `update_goal(status="complete")` (retry on stale-goal error if needed).

## Open mathematical map (Round 16)

P1–P18 from `experiments/round16_tensor_foundations/notes.md` (see report §7):
constructive spectral points in Euclidean/CAT(0) charts, optimal support
functionals, quadratic/periodic boundary tensors, graph/tripod gap beyond
half-perimeter, 4-party/5-party general placements, cut-integral realization,
tensor/restriction/convexity gap, calibration superactivation, AC/PC set
inclusion, exact 2^R vs 2^n, permanental separations, entropic/spectral
asymptotic equivalence, quantum functional/Ramsey dependence, local-invariant
completeness, recursive doubling synthesis, convolution/endpoint rank stark,
finite-CAT(0) proof-gap formalization. Additional new open items: Theorem B
general symmetric price characterization, cut-kernel general-n rank formula,
graph-tripod general-n Euclidean factory cost, decisive four-party rectangle
{E1,E2,E3} selection, tripod non-zero-correlation vertex test, arithmetic
factorization, universal Martin/Martin–Shamir normalization/explanation,
rational-rank continuity/conservation, proof-gap list 1–8. See lane notes.

## Stage C completion, reconciliation and final verification

- C1 `round16_adv` merged from branch `pi-subagents/task-1-b3afeaf-d858-s0-t0`
  (commit `5b42f4a`): 122 checks 0 failures, 301,891 weighted field checks,
  173-claim ledger **85 replicated / 48 replicated_with_qualification / 1
  refuted (A3 conjecture refutation) / 39 underdetermined**; independent
  reconstructions incl. 56,320 ECA flattenings (0 nonunit), 2,528 CA linear
  cuts, field witnesses, 67/374/2825 inverse enumeration, n=6 local-H orbit
  (678 groups/0 multi-orbit), cut-kernel/decomposition, Lean inventory.
- C2 `round16_spec_adv` merged from branch `pi-subagents/task-2-3e83fa8-76ea-s0-t0`
  (commit `b47e040`): original audit found R09 Fourier `I_1` counterexample
  and R12 inert-example coverage gap plus source-ledger status vocabulary,
  inverse claim-13 conditionality and Adelic label mismatch. Integration
  repairs applied and re-audited:
  - `round16_invariants`: `I_1=π/2` symbolic/nonzero, `all_odd_zero=false`,
    `odd_ge_3_zero=true`, claim 02/Theorem C/notes/tests updated; converse of
    Theorem A scoped to even part `1/2 dθ` (`μ=1/2 dθ+ν`, ν odd
    zero-barycentre) after tensor-adv counterexample `ν=cos3θdθ` (segment 0 vs
    5); forward classification/f_ε refutation preserved.
  - `round16_arithmetic_geom`: added inert Gaussian `3` as seventh `Z[i]`
    example (`p=3,N=9,f=2,v_v=1`), C06/C14/C15/notes updated; C15(i) nonlinear
    persistence recorded as refuted by Rule 22 `N=4,T=2` SNF `[1^8,2]`
    (`rank_Q=9`, `rank_GF2=8`), linear-code all-ones SNF proof; C12/C14
    conventions clarified.
  - `round16_ca_lab`: B1-12 cut-count convention labelled (`10496/41472`
    masks `|U|≤N/2` double-count balanced cuts vs unique unordered
    `7936/32512`/31/127 per rule).
  - `round16_inverse`: claim 13 explicit conditional marker for unverified 8/3
    tripod contact.
  - `sources/round16_claims.tsv`: 32 statuses normalized to canonical labels
    (original descriptors in evidence); SA19/notes document Adelic Theorem A.1
    citation vs LaTeX Theorem 1.1 (`thm:Aprices`).
  - Manifests/provenance refreshed across affected lanes; spec-adv post-repair
    **36 checks 0 failures**, 14/14 convention rows
    `consistent_with_declared_scope`, reconciliation 19/19 consistent, 0
    contract violations, 4 hygiene deviations, 50-entry ledger consistent 27 /
    scope 19 / needs 4 / conflict 0; tensor-adv refreshed ledger 85/48/1/39.
- `tools/run_tests_parallel.py` now groups Round-16 non-Lean test files in one
  sequential pytest process to prevent concurrent `run_all` writers racing the
  adversarial provenance hashes.
- Final `bash tools/reproduce.sh --quick`: **2,524 passed across 206 files in
  84.1 s** (Round-16 non-Lean 160 + 3 Lean tests = 163), Lake **61 jobs**,
  manifests verified (**70 Round-16 hashes**, 10 manifests), claims **3,274
  total / 209 Round-16** (159 proved, 27 conjectural, 14 independently
  reproduced, 9 refuted), 12 Round-16 claim files. Report/G11/docs/status
  updated; clean commit/push to `origin/main`; tasks 8/9 and 9/9 complete.
