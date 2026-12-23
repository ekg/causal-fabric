# Round-16 Stage-C lane C2 `spec-adv` — specification, axiom, no-substitution and schema audit

Owner `round16-spec-adv` · round 16 · command
`python3 -m experiments.round16_spec_adv.run_all` · test command
`python3 -m pytest -q tests/test_round16_spec_adv.py`.

This lane is a read-only adversarial audit of all merged Round-16 lanes:
8 experimental lanes (`tensor_foundations`, `euclidean_chart`,
`arithmetic_geom`, `ca_lab`, `invariants`, `inverse`, `separations`,
`competitive_discovery`), the Lean lane (`proofs/lean/Round16.lean`,
`proofs/lean/round16/`), and the source-audit lane (`sources/round16_*`).
It does not edit target lanes. Every sibling file is parsed as data only; no
sibling code is imported.

All audit arithmetic is exact (`int`, `fractions.Fraction`, GF(2) bitsets,
`F_p`, formal squarefree radicals). There is no floating point, randomness,
wall clock or sibling import. Bounded computations in the audited lanes remain
bounded; no audit verdict promotes a bounded scan to an asymptotic/unbounded
claim. All results are deterministic and reproduced in `data/results.json`.

> **Post-repair addendum (integration).** The original Stage-B snapshot audit
> recorded 12 `consistent_with_declared_scope` / 2 `needs_qualification`
> convention rows, reconciliation 17 consistent / 1 counterexample (R09) /
> 1 needs_qualification (R12), one contract violation (source ledger status
> vocabulary), and ledger counts 23/14/11/2 (consistent/scope/needs/conflict)
> over 50 entries. Integration repaired all reported findings: `invariants`
> claim 02 and `fourier_abs_cos` now record `I_1=pi/2` nonzero (symbolic),
> `all_odd_zero=false`, `odd_ge_3_zero=true`; `arithmetic_geom` added inert
> Gaussian integer `3` as a seventh `Z[i]` example and updated C06/notes;
> `inverse` claim 13 explicitly marks the tripod-separation component
> conditional on unverified 8/3 contact; source-ledger statuses were normalized
> to canonical labels with original audit descriptors preserved in evidence;
> and the Adelic theorem-number label mismatch (A.1 vs LaTeX Theorem 1.1
> `thm:Aprices`) is recorded in both source-audit and A4 notes. The refreshed
> audit therefore reports 14/0 convention rows (scope/needs), reconciliation
> 19/19 consistent, 0 contract violations, 4 hygiene deviations, and ledger
> counts consistent 27 / scope 19 / needs 4 / conflict 0 over 50 entries.
> Sections below retain the original audit findings for provenance.

---

## 0. What was audited and how

Read-only inputs: all `experiments/round16_*/data/results.json`, `notes.md`,
`claims.tsv`, `manifest.json`, `core.py`/`run_all.py` (AST import scan only);
`proofs/lean/Round16.lean`, `proofs/lean/round16/{claims.tsv,notes.md}`;
`sources/round16_{claims.tsv,findings.md,sources.md}`.

The audit has four parts:

1. **Convention/definition/axiom/field table** (`convention_table`): 14 concepts
   × all 10 audited lane/owner entries, with exact per-lane assessments using
   only `consistent`, `consistent_with_declared_scope`,
   `needs_qualification`, `conflict`.
2. **No-substitution/overclaim/priority audit**
   (`no_substitution_overclaim_priority_audit`): per-lane central-claim
   assessment, prohibited physics/SR/agency/biological/completed-theory phrase
   scan with disclaimer contexts, unconditional-modality scan, tripod/omega
   caveat presence, and priority checks against `sources/round16_findings.md`.
3. **Independent re-derivation and reconciliation**
   (`independent_reconciliation`): 19 exact items R01–R19 recomputed from
   scratch (planar mean widths, tripod algebra, calibration/null direction,
   cut incidence/reflection/triple-relation ranks, cut-decomposition
   coefficients on all 7 configurations, max-Mobius/reflection identities,
   four-party prices/profiles, cut-integral obstruction, Fourier `|cos|`,
   polygon support harmonics, binary-code enumeration/flat spectra, product
   formulas, SNF/adelic inequalities, quadratic tensor ranks, ECA SNF batch,
   CA linear formula/flat spectrum, CA BFG/locality/field witnesses, Lean
   inventory, and the `Y_d/U_d` upper-bound-certificate inequality threshold `d=25`
   (actual tensor-price separation threshold open for 2<=d<=24 including d=3)).
4. **Schema/path/integrity audit** (`schema_path_integrity_audit`): owned-path
   inventory, manifest results/source SHA-256 and bytes, claims 9-column
   headers/owners/rounds/status vocabulary/ids, sibling imports, Lean inventory.

Verdict ledger (`verdict_ledger`) aggregates all domains: 50 entries, verdict
counts `consistent` 23, `consistent_with_declared_scope` 14,
`needs_qualification` 11, `conflict` 2.

---

## 1. Convention/definition/field table

Audited concepts: C01 ECA rule and ring/boundary; C02 leg/basis ordering;
C03 fields/rings; C04 restriction preorder and gauges; C05 flattening vs
exact/border/asymptotic rank; C06 spectral points/support/quantum functionals;
C07 Euclidean mean-width normalization; C08 diagonal/shared-label prices; C09
tripod contact and omega conditionality; C10 arithmetic places/valuations/
two-error model; C11 CA boundary/readout/gauge/frames; C12 graph/boundary
tensors; C13 allowed-operation separation; C14 exact/numerical labels and caps.

Verdict counts: **12 `consistent_with_declared_scope`, 2
`needs_qualification`, 0 `conflict`**.

Key consistent declarations:

- ECA convention `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`, ring cell `i` bit `i`,
  neighbours `i±1 mod N`, ring legs `x0..xN-1,y0..yN-1`, open boundaries
  declared, is shared by `ca_lab`, `arithmetic_geom`, `inverse` notes,
  `competitive_discovery` and `tensor_foundations`; Lean separately declares
  the same rules 90/102/170 only on the infinite `Int` line.
- GF(2) support codes/transfer ranks are kept distinct from Q/C amplitudes and
  Q/C flattening ranks in `ca_lab`, `inverse`, `separations`, `arithmetic_geom`
  and `tensor_foundations`; `euclidean_chart` quadrature is labelled
  `numerically supported` only; `tensor_foundations` declares exact-Q tensors
  as a **declared scope specialisation**, not the source's most general field.
- Restriction preorder `S <= T iff S=(⊗ local linear maps)T` (local maps may be
  non-invertible), static free operations `G_GL` (invertible local maps), and
  `G_U < G_GL` are consistently separated; `inverse` declares
  `G_GL/G_U/G_H/G_perm`.
- `W(S)=sqrt(2π) E max<g,s>`, `W(singleton)=0`, `W(segment)=length`,
  `W_2=half perimeter`, `W_3(box)=a+b+c` agree across `euclidean_chart`,
  `tensor_foundations`, `sep`/`competitive` and `invariants`; the arithmetic
  lane uses the planar specialization `W=(1/2)∫h dθ`.
- `Delta_S(q)=∑|j..j>`, `H(Delta_S(q))=W(S)log2 q`, and shared-label product
  price `∑W(S_l)log2 q_l` agree across `euclidean_chart`,
  `tensor_foundations`, `separations`, `competitive_discovery`, `ca_lab`,
  `arithmetic_geom` and `inverse`.
- All lanes keep static tensor prices separate from physical/nearest-neighbour
  causal costs, observer access, entropy/amplitude conflations, protocols and
  runtime bounds; all lanes state bounded caps never prove asymptotic claims.
- Tripod `D_*(a)=∑a_i-(∑a_i^{-1})^{-1}`, `D_*(1,1,1)=8/3`; contact and
  `omega_F>=9/4` are conditional/unverified preprint claims in all lanes;
  `omega_F` is symbolic/parameterized.

The two `needs_qualification` rows:

1. **C09 (inverse claim 13)**: status is `proved`; its tripod-separation
   component depends on `D(1,1,1)=8/3`, which the assumptions/objections record
   as conditional on the unverified `omega_F<9/4` chain. The claim/status
   should mark the tripod component conditional/conjectural.
2. **C10 (arithmetic_geom C06 and A2/A4 Adelic theorem label)**: C06 says the
   six `Z[i]` product-formula examples cover ramified `p=2`, split `p=1 mod 4`
   and inert `p=3 mod 4`; the six committed examples have norms `2,5,13,5,5,16`
   and exercise only ramified/split places (inert branch exists in code but has
   zero committed examples). Separately, A2 source-audit calls the Dec-11
   Adelic comparison result “Theorem A.1” (following the Dec-14 citation/PDF),
   while A4 C02 records the Dec-11 LaTeX label `Theorem 1.1` (`thm:Aprices`);
   content agrees, so this is a label/version qualification.

---

## 2. No-substitution / overclaim / priority audit

- **Central claims are not finite-catalogue substitutes.** The 8 experimental
  lanes present, respectively: Stage-A reconstruction + proof-gap map; exact
  identities/obstructions (cut-integral additivity failure, convexity
  non-uniqueness, no-free-copy); arithmetic reconstruction + exact place-
  dependent rank gap + explicit negative Boolean-CA applicability; general
  additive-CA cut/localization theorems + BFG collapse; planar-price
  classification + A3 refutation + restriction obstructions; constructive
  identifiability/no-go theorems for declared boundary datasets; cut-collapse
  theorem + `Y_d/U_d` separation + conditional tripod separation; universal
  max-Mobius/reflection/cut theorem + matched-cut no-separation obstruction.
  Finite atlases/scans are labelled supporting evidence; no bounded scan is
  claimed as an asymptotic/unbounded theorem.
- **Prohibited-language scan.** 14 total hits across committed Round-16 text
  for physics/new-physics/physical energy/quantum physics/SR/agency/biological/
  thermodynamic phrases; **0 unresolved** (all are explicit disclaimers or the
  slice-rank `Q≤GR≤SR` notation).
- **Modality scan.** All `unconditional` occurrences are in negated/open/
  conditional contexts; 0 unresolved. All nine lanes touching `9/4` or `8/3`
  contain conditional/unverified/preprint/declared-parameter caveats.
- **Priority alignment with `sources/round16_findings.md`.** Prior finite-set
  mean-width/diversity geometry is attributed to Bryant–Tupper 2014 in
  `separations`, `competitive_discovery` and source-audit. `euclidean_chart`
  does not cite Bryant–Tupper in its notes but makes no new-diversity-theory or
  first-proof claim (its “new concise lemma” refers to its own blindness
  criterion, not literature priority). Lean claims partial scope only (45
  finite theorems, explicit non-coverage of spectral-flat/CAT(0)/contact/omega
  main results). No lane claims an operational prediction/simulation/sensor/
  control advantage; all claim ledgers preserve negative results.
- **Per-lane no-substitution verdicts**: 4 `consistent`
  (`ca_lab`, `separations`, `competitive_discovery`, Lean), 2
  `consistent_with_declared_scope` (`tensor_foundations`, `euclidean_chart`),
  4 `needs_qualification` (`arithmetic_geom` C06 coverage, `invariants` R09
  counterexample, `inverse` claim 13 conditionality, source-audit label
  mismatch/status vocabulary).
- **Status vocabulary**: all 8 experimental lanes and Lean use canonical
  Round-16 statuses; the source-audit ledger uses 32 noncanonical descriptive
  statuses (see §4).

---

## 3. Independent re-derivation and reconciliation

All 19 items are exact and deterministic; 17 `consistent`, 1 `counterexample`
(R09), 1 `needs_qualification` (R12).

| ID | Re-derived quantity | Recomputed exact result | Status |
|---|---|---|---|
| R01 | Planar mean widths | triangle 3-4-5 `W=6`, rectangle 3x4 `W=7`, collinear 0-2-5 `W=5`, unit equilateral `3/2`, side-2 equilateral `3`, box 1x2x3 `6` | consistent |
| R02 | Tripod `D_*` algebra | `D_*(1,1,1)=8/3`; defect `1/3`; homogeneity/symmetry/arm bounds on positive rational grid | consistent |
| R03 | Calibration pair & null direction | `(e+u,g-2u)` preserves `s_i` and Euclidean price; change `u(d_sum-2D)`; Rule 90/102 Euclidean `6t` at side-2 triangle; raw tripod gap `2t/3` | consistent |
| R04 | Cut/reflection/triple-relation ranks n=3..6 | edges 4,11,26,57; cut ranks 3,7,15,31; kernels 1,4,11,26; reflection nullities 3,7,15,31; triple spans 1,4,10,20; extra kernel 0,0,1,6 | consistent |
| R05 | Cut decompositions and coefficients | all 7 configurations `W(S)=∑λ_U c_U(S)` (0 mismatches); unique triangle coeffs `[1,3,2]`, rectangle `[1,2,0,1,1,1,1]` | consistent |
| R06 | Max-Mobius and reflection identities | exhaustive `{-1,0,1,2}^n` n=2,3,4 (336) + 7 fixed rational n=5,6 vectors = 343, 0 failures; reflection identity on 7 configs, 0 failures | consistent |
| R07 | Four-party rectangle | prices `7,6,10`; all-bipartition flattening rank profiles match | consistent |
| R08 | Cut-integral obstruction | prefix ranks `(2,4)`, `(4,2)`, direct sum `(6,6)`; `2^C` values `8,8,36` vs required direct-sum `32` | consistent |
| R09 | Fourier `|cos|` table | even `I_{2k}` and odd `n≥3` zero match; **n=1 gives `π/2 ≠ 0`** while table hardcodes `0`/`all_odd_zero=true` | **counterexample** |
| R10 | Polygon support harmonics | 3-4-5 `∫h=12`, `C3=18/25,S3=-24/25`, `C5=234/625,S5=88/625`, `C7..C11` match; rectangle odd harmonics 0; `f_eps(T)=159/25` | consistent |
| R11 | Binary-code enumeration/flat spectra | n=4,5,6: `67/374/2825` subspaces, `18/92/693` labeled λ functions, largest/zero-λ group `16/32/64`; flat certificates `rank_Q=2^λ`, `MM^T` scalar identity, trace `2^k` | consistent |
| R12 | Product formulas Q/Z[i]/F_p(z) | Q 5 examples, F_p(z) six examples exact; six Z[i] norm-squared products exact, but place kinds only `[ramified,split]`, inert example count 0 vs C06 wording | **needs_qualification** |
| R13 | SNF + adelic matrix inequalities | 10 matrices × λ=1..4 SNF/prime-ratios/prod/rhs all match; `diag(1,3^m)` growth ratios and mod-3 ranks match | consistent |
| R14 | Quadratic multiplication tensor rank | flattening ranks 2; slice-space criterion yields exact rank table `(3,3,2,3,3)`, `(3,3,3,2,3)`, `(3,3,3,3,2)` for d=-1,2,3 p=2,3,5,7,11; Karatsuba rank-3 reconstruction exact | consistent |
| R15 | ECA SNF atlas N=3,t=1 | 256 rules × 31 cuts = 7936 matrices: all invariant factors 1; histogram `{1:80,2:1634,3:762,4:3588,5:1062,6:468,7:216,8:126}` matches | consistent |
| R16 | CA additive cut formula | all 8 linear rules, N=3,4 T=1,2, all 3248 cuts `|U|≤N`: `rank_Q=rank_GF2=2^λ`, 0 mismatches; 328 N=3,T=1 flat Gram checks 0 mismatches | consistent |
| R17 | CA BFG/locality/field witnesses | t=1,2 BFG signatures `g=2t` vs `0`, `s=(2t,2t,2t)`, `e=(t,t,t)`; locality bound 0 violations on independently checked linear cuts; witness ranks `5>4`, `9>8` | consistent |
| R18 | Lean inventory | 45 public + 11 private theorems, 0 `sorry`/`admit`, import only `Contextual`; test expects 45 | consistent |
| R19 | `Y_d/U_d` upper-bound-certificate inequality threshold (actual price threshold open) | `d^3>27(d-1)^2` first at `d=25`, true for all `d≥25`, false for `2≤d≤24`; polynomial difference positive for `d≥17`; reclassified as sufficient ordinary-sum wire-upper-bound certificate inequality threshold only, NOT actual tensor-price separation threshold (open below 25, including `d=3`) | consistent |

### 3.1 The exact counterexample (R09)

`round16_invariants` claim 02 and `data/results.json:fourier_abs_cos` state
`I_n = ∫_{-π/2}^{π/2} cos(t)cos(nt) dt` and `I_n = 0` for odd `n`. For `n=1`
the integrand is `cos^2(t)`, so

    I_1 = ∫_{-π/2}^{π/2} cos^2(t) dt = π/2 ≠ 0.

The lane's proof uses the antiderivative
`sin((n+1)t)/(2(n+1)) + sin((n-1)t)/(2(n-1))`, which has a `0/0` term at
`n=1`; its code hardcodes `val = 0` for every odd `n` instead of computing the
integral. Odd `n≥3` do give 0 because both frequencies are even, and the even
coefficients `I_{2k}=(-1)^{k-1}2/(4k^2-1)` are correct. Therefore Theorem A's
even-part/injectivity proof (which only uses nonzero `I_{2k}`) survives; claim
02 and the table need correction to `I_n=0` for odd `n≥3` and a symbolic
record of `I_1=π/2`. This is a `conflict` verdict in the ledger and the sole
reconciliation counterexample.

### 3.2 Other exact reconciliation notes

- R05 coefficient solve used exact `M^T a = W` with C cuts as unknowns;
  rank(M)=C makes `a` unique (not underdetermined): triangle `[1,3,2]`,
  rectangle `[1,2,0,1,1,1,1]`, matching `separations` and
  `competitive_discovery`.
- R11 enumeration independently reproduces all counts in
  `inverse.boolean_matroid_reconstruction.enumeration_counts`, including the
  largest λ-group = `2^n` coordinate/product codes.
- R15 independently reproduces the complete N=3,t=1 arithmetic SNF batch;
  the remaining larger N=3,t=2,3 and N=4,t=1 batches were audited via manifest
  hashes/reported counts, not re-run in full.

---

## 4. Schema, path and integrity audit

- **Manifests:** all 8 have `results_file="data/results.json"`, commands/test
  commands correct, lane/owner/round correct, results SHA-256/bytes match
  committed bytes, all source SHA-256 entries match committed files, and all
  required source entries (core/run_all/notes/claims/test/init) are present.
  Results embedded provenance hashes (`ca_lab`, `competitive_discovery`,
  `euclidean_chart`, `invariants`, `inverse`, `separations`) also match.
- **Claims files (10):** all have exact 9-column header
  `id claim status evidence source assumptions strongest_objection owner round`,
  correct owner, round `16`, unique nonempty ids, no empty fields.
- **Lean:** 45 public theorems, 11 private, no `sorry`/`admit`, only
  `Contextual` import; `tests/test_round16_lean.py` expects 45.
- **Paths/imports:** all expected owned files exist; no unexpected files in
  owned experimental directories; AST scan finds no sibling-lane imports.
- **Contract violations (1):** `sources/round16_claims.tsv` uses 32
  noncanonical status strings (`proved (source)`, `missing evidence`,
  `preprint claim (unverified)`, `reported (metadata audit)`,
  `formalization scope (source)`, etc.) instead of the Round-16 canonical
  labels. Root `claims.tsv` already normalized analogous rows at integration.
- **Hygiene deviations (4):** mnemonic lane-local id prefixes in 4 claim files
  (tensor_foundations 17 `FOUND-*`, arithmetic_geom 15 `C*`, ca_lab 17 `B1-*`,
  source-audit 32 `SA*`; 81 rows), contrary to the “unprefixed ids” guidance
  though unique and parent-namespaced in root claims.

---

## 5. Verdict ledger summary

50 entries in four domains. Counts: `consistent` 23,
`consistent_with_declared_scope` 14, `needs_qualification` 11, `conflict` 2.
The two conflicts are:

1. `RECON-R09`: Fourier `|cos|` n=1 exact counterexample in `invariants`.
2. `SCHEMA-claims_noncanonical_status`: 32 source-ledger status strings outside
   the canonical label vocabulary.

No convention-table conflict was found (0/14 rows). No prohibited-phrase or
unconditional-modality unresolved hit was found.

---

## 6. Limitations and open questions

- Audit is read-only over committed artifacts at the worktree snapshot; it
  does not re-fetch sources or run sibling `run_all.py` (it verifies committed
  hashes/bytes instead).
- Independent re-derivation covers shared quantities and selected full finite
  batches (3248 CA cuts, 7936 N=3 ECA SNF matrices, n=4..6 code subspaces,
  quadratic rank table, SNF/adelic rows); it does not re-run every sibling
  atlas or inspect every line of long proofs.
- Regular-expression phrase/modality scans are deterministic heuristics with
  explicit context windows, not semantic proof of author intent.
- Novelty/priority judgments inherit the snapshot-bounded source audit; the
  concurrent 2026 preprint frontier is unrefereed.
- The R09 counterexample is localized to the odd-zero subclaim/row at n=1; it
  does not affect the even-part classification or restriction obstructions.

Prioritized follow-ups for integration:

1. Repair `round16_invariants` claim 02 / `fourier_abs_cos`: state
   `I_{2k+1}=0` for `k>=1` (`n>=3`), record `I_1=π/2` symbolically, and
   recompute `all_odd_zero` accordingly.
2. Repair `round16_arithmetic_geom` C06 wording or add an inert `p=3 mod 4`
   example (e.g. `x=[3,0]`, norm 9) and add its exact place table.
3. Decide whether `round16_inverse` claim 13 should be marked conditional/
   conjectural for its tripod component.
4. Reconcile the Adelic theorem-number label (A.1 vs 1.1) in source ledger vs
   arithmetic_geom and normalize source-ledger statuses while preserving their
   source-scope qualifiers.


## Round-17 correction addendum (lane `round16-corrections`)

Re-audit after applying the 27-item correction matrix from
`experiments/round17_foundations/data/results.json::correction_matrix`:

- **d=25:** R19 reconciliation row subject changed to the upper-bound-certificate
  inequality threshold; `_y_d_u_d_threshold_check` now requires
  `separation_certificate='ordinary_sum_upper_bound'`, `certified_d_range='d>=25'`
  and `actual_price_threshold_status='open'`; actual tensor-price separation
  threshold recorded open for `2<=d<=24` including `d=3`.
- **Entropy audit (new `entropy_audit` results block):** no erroneous 1-bit
  `U_2` claim existed in Round-16 text; the `d=2` direction is corrected to
  `U_2=(1/3,2/3)`, `H(U_2)=log2 3-2/3~0.918295834<1=H(Y_2)` (exact 27<32),
  `H(Y_d)>H(U_d)` for all `d>=2` except equality at `d=3`, with uniform
  spectra maximizing entropy; `Δ_4/M_2` local entropy `(2,2,2)` bits and
  `Y_2=1` bit preserved.
- **Functional classification:** theorem/converse hypotheses now explicit:
  A1,A2,A5 plus A6 monotonicity or sup-norm Lipschitz (HL); bare A3 Hausdorff
  continuity recorded as a proof gap; converse defines A1,A2,A3,A4,A5+(HL)
  with A6 iff `mu>=0`, signed `mu_9` witness `f_9(-T)=-12/25<0`.
- **Former Conjecture F:** promoted to proved for the abstract
  Minkowski-additive price class via Round-17 foundations F1–F6; finite
  odd-harmonic checks retained as supporting evidence only; abstract
  characterization separated from genuine spectral-point/Euclidean flat-law
  existence; higher-dimensional `n>=3` open/conditional (tetrahedron
  difference body not a zonotope). Convention-table C09 assessment updated.
- All 8 experimental manifests, source hashes, claims headers, reconciliation
  items and ledger counts re-verified after dependency-order refresh;
  no new counterexample or contract violation.
