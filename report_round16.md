# Round 16 — Tensor geometry of intrinsic computational complexity

Goal id `mxztma9n-5mt5sl` (continuation of Rounds 1–15; Round-15 checkpoint
`485e5ba`). This is a mathematics-first round: exact fields/rings and
quantifiers are declared per theorem; floating point is not used in central
claims; computational checks are supporting certificates only, never substitutes
for mathematical discovery. Status labels: **proved**, **independently
reproduced**, **numerically supported**, **conjectural**, **refuted**.

## 1. Short answer (strongest defensible result)

**Round 16 reconstructed the Euclidean and arithmetic tensor-geometry proofs
and constructions in depth, and produced new exact theorems, refutations and
obstructions rather than a catalogue: a complete classification of
translation-invariant Minkowski-additive planar tensor prices (and a refutation
of the natural conjecture that Minkowski additivity forces mean width), a
cut-collapse theorem showing the Euclidean price is a nonnegative linear
combination of all-bipartition flattening log-ranks on shared-label product
tensors (with a matching-cut obstruction), an exact additive-CA flattening-rank
theorem with locality bounds and field-rank separation witnesses, inverse
identifiability/no-go theorems for boundary tensors, a provable `diag_d` family
separation from cut-rank baselines with exact threshold d=25, and a 45-theorem
Lean core. The original preprint pillars (tripod contact 8/3 and `ω≥9/4`,
spectral-flat existence/infinite-dimensional Hilbert extension) remain
conditional/unverified and are not used as unqualified premises.**

1. **Dedicated understanding phase — Euclidean, arithmetic and adelic tensor
   geometry reconstructions** (`round16_tensor_foundations`,
   `round16_euclidean_chart`, `round16_arithmetic_geom`,
   `round16_source_audit`):
   - Reconstructed asymptotic-spectrum/restriction definitions, spectral
     points/prices, flattening/matroid connectivity, Euclidean Theorems
     1.1/1.2/3.1/4.3, Lemma 5.1, Prop 5.2 and Theorem 5.3, and the distinction
     between finite CAT(0)-chart Lean-379 scope and the unformalized
     infinite-dimensional Hilbert extension.
   - Verified exact relative internals: planar Cauchy half-perimeter and
     mean-width formulas (segment/singleton/box W3=a+b+c), normalized-mean-width
     geometry, EPR/GHZ calibration normal forms and blindness criterion; tripod
     `D_*(1,1,1)=8/3` vs Euclidean 3, unit-arm pair price 2, `P_tripod =
     s_sum − g/3`, conditional structure of `ω_F<9/4` contradiction chain (sync/
     motion/boundary/contact); arithmetic tensor geometry / simultaneous adelic
     comparison theorem statements and hypotheses reconstructed from retrieved
     LaTeX sources (including one bibliographic mismatch `[Adelic, Theorem A.1]`
     vs `Theorem 1.1` and preprint/unverified status).
   - Flywheel gaps: 12-entry invariant inventory, 12-entry proof-gap register,
     18 prioritized open problems P1–P18; source audit: 51 new entries (21
     Direct, 17 Abstract, 7 Metadata, 6 Reported), 32 claims, exact theorem
     numbers/hypotheses, Dec-10 2026 attribution-only revision, Lean docs
     379/107 scope (weak/comparator Lean uses `sorry`; no pointwise
     `⌈n^{9/4}/2⌉` gate bound formalized; docs 382/385 exclude arithmetic/adelic
     main theorems), no independent verification of the `ω≥9/4` lower bound
     found.
2. **New invariant classification and refutation of a natural conjecture**
   (`round16_invariants`): **Theorem A (proved):** continuous
   translation-invariant Minkowski-additive planar geometric prices satisfying
   the segment law are exactly `f(K)=∫h_K dμ` for a unique signed Radon measure
   `μ` on `S¹` with zero barycentre; the even part is forced to `(1/2)dθ`, so
   `f=W_2+L_ν` with `ν` odd zero-barycentre; monotonicity ⇔ `μ≥0`.
   **Theorem B (refuted A3 conjecture):** adding Minkowski additivity does not
   force normalized mean width; explicit positive-family counterexamples
   `μ_ε=(1/2+ε cos 3θ)dθ` (`0<|ε|≤1/2`) satisfy all A3 axioms including
   Minkowski additivity, yet on the 3-4-5 triangle `W_2=6` while
   `f_{1/2}=159/25≠6`. **Corollary A2 (proved):** central-reflection or rotation
   invariance uniquely forces `f=W_2` even for signed measures — the corrected
   minimal symmetry axiom. **Theorem C:** exact rational Fourier certificate
   `I_{2k}=(-1)^{k-1}2/(4k²−1)`, `I_{2k+1}=0` (cosine transform injective on
   even measures). **Theorem D/Lemma E:** rank-profile rigidity; party-cut
   flattening-rank profiles are incomplete for restriction (`W` vs `GHZ` both
   `(2,2,2)` but `rank(W)=3>2`), and even full party-cut spectra/entropies are
   incomplete (`Δ_4` vs `M_2`: ranks `(4,4,4)`, flat spectra `1/4`, entropy
   `(2,2,2)` bits, yet `M_2≰Δ_4` via self-contained `rank(M_2)≥5`). **Conjecture
   F:** universal spectral-space triple bound `f({a,b,c})≤half-perimeter` would
   force `f=W_2`; reduced to odd triangle-harmonic nonvanishing, certified for
   `m=3,5,7,9,11` on the 3-4-5 triangle (open in general).
3. **Cut-collapse theorem, matched-cut obstruction and separations**
   (`round16_separations`, `round16_competitive_discovery`):
   - **Cut-collapse theorem (proved, conditional on source Euclidean Thm 1.1):**
     for every finite Euclidean placement and product of shared labels,
     `H_E(Y)=Σ_U a_U(S) λ_Y(U)` with geometry-only nonnegative coefficients
     `a_U(S)≥0` (via `width_u(I)=Σ_k gap_k·1[I crosses U_k(u)]` and Cauchy
     integration); exact rational certificates on four configurations
     (3-4-5 triangle, 3×4 rectangle, rectangle+center, 6 collinear) and 2,209
     weighted products 0 mismatches; rectangle solution `[1,2,0,1,1,1,1]` is
     separable-supported.
   - **Matched-cut obstruction (proved):** the pointwise max-Möbius identity and
     Gaussian mean-width reflection identity
     `W(S)=Σ_{∅≠T⊆S}(−1)^{|T|}W(T)` yield an explicit nonnegative cut
     decomposition `W_x(S)=Σ_{cuts}λ_x(U)c_U(S)`, `λ_x(U)≥0`; hence on every
     tensor locally equivalent to a product of shared labels the Euclidean price
     is a nonnegative linear combination of all-bipartition flattening
     log-ranks — so no two such tensors with identical all-bipartition cut
     profiles can have different Euclidean prices at any party count. This
     refutes the natural matched-cut separation conjecture (including the `n=5`
     extra-kernel-vector attempt).
   - **`diag_d` vs `W_d` family separation:** all three party-cut flattening
     ranks equal `d` for every `d≥2`, while Euclidean price separates strictly
     iff `d³>27(d−1)²`, exact threshold **d=25** and all `d≥25` (monotonicity
     proof `g(25)=73`, `g(d+1)−g(d)>0` for `d≥17`); `(d,t)` tensor powers grow
     gap linearly in `t`; full spectra/entropy differ for `d≠3` (coincide only
     at `d=3`, open). Exact cut-kernel structure `n≤6` (ranks 3,7,15,31;
     kernels 1,4,11,26; extra kernel dimension 0,0,1,6) with explicit n=5/n=6
     null witnesses; tripod/Euclidean normal-form gap `2u/3` conditional on
     8/3 contact; cut-determination dichotomy `c=3p/2`; constructive exact
     algorithms with cost bounds (direct `O(E n log n)`, dense exact solve
     `O(C³)`, profile evaluation `O(C)`).
4. **CA spacetime laboratory** (`round16_ca_lab`): exact CA-derived boundary/
   network/transfer tensors; **additive-CA flattening theorem** for every
   linear/affine radius-one ECA, ring N, depth T, bipartition U=(I,J):
   `rank_Q = rank_GF2 = 2^{rank_GF2 P[J,I^c] + rank_GF2 P[J^c,I]}` (3,248 cuts
   0 mismatches; affine extension 328 cuts 0 mismatches); flat nonzero singular
   spectra `1/2^λ` (328 checks); locality bound `λ≤min(|J|,|I^c∩N_T(J)|)+
   min(|I|,|J^c∩N_T(I)|)` (211,440 cuts 0 violations); open-boundary transfer
   formula (1,624 cuts); calibration Frobenius/factorization theorem for
   `t=2^k` (Rules 90/150 pure GHZ `g=2t`; 102/170/60/240 pure EPR `e=(t,t,t)`;
   0/204 trivial); Euclidean price/party-subset entropy blindness (mixed
   individual-leg cut separates 90/102, λ=3 vs 2); BFG spectral-collapse no-go
   conditional on cited BFG classification; frame-orbit equivalence and
   `P_90=S^t P_102=S^{2t}P_60`; **field-rank separation witnesses**: causal
   cone Rule 110 T=2 (8×8, GF2 rank 4 vs Q rank 5), ring Rule 22 N=4,T=2 (9×9,
   GF2 rank 8 vs Q rank 9, det −2); exact contiguous MPO bond dims = prefix
   flattening ranks; finite screens (`N=3,T=2` 10,496 cuts; `N=4,T=1` 41,472
   cuts; causal cone 10,496 cuts with 110 separating cuts across 28 rules);
   conjectures B1-13 open.
5. **Inverse problem: boundary tensors → computational geometry**
   (`round16_inverse`): Thm 1 flat-spectrum/connectivity identity
   `rank_Q(flattening U|V)=2^{λ_M(U)}` with flat normalized spectra `2^{-λ}`
   (146 exact certificates; so on CWS/stabilizer boundaries spectrum adds
   nothing beyond rank); Thm 2 gauge lemma (`G_GL`-invariance of spectral
   points/ranks; Schmidt spectra only `G_U`-invariant, exact GHZ filter
   `(1/2,1/2)→(1/5,4/5)`); Thm 3 labeled matroid rank oracle determines support
   code in `1+n+⌊n²/4⌋` queries (verified all 67/374/2825 subspaces for
   `n=4/5/6`); Thm 4 `λ≡0` iff product tensor iff coordinate subspace (`2^n`
   codes) and port-coarsening monotonicity; Thm 5 no-go (`GHZ_3` vs `W_3` have
   identical all-cut ranks including leg level, but tensor rank 2 vs 3,
   hyperdeterminant 1 vs 0; self-contained W rank-3/product-line certificate);
   Thm 6 weighted graph reconstruction `deg(u)=λ({u})`,
   `c_uv=(deg u+deg v−λ({u,v}))/2` on 64/1024 simple graphs (m=4/5) and 729
   weighted graphs (m=4); CA calibration pair 90/102/170 at N=3,t=1 share party
   λ=(2,2,2)/flat spectra but differ `g=2` vs `e=(1,1,1)`, labeled leg-cut
   witness `{x0,y0,x1}` rank 8 vs 4 (12 ordered cuts), N=6,t=2 g=4 vs
   e=(2,2,2), open spacetime h=1 decoder recovers all 256 ECA rules for
   w=1,2,3, depth no-go `Rule 170^3≡Rule 204^1` on N=3; price identifiability
   (Euclidean blind to null direction, tripod needs g).
6. **Lean core, benchmark/lab notes, source audit** (`proofs/lean/Round16.lean`,
   `round16/`, `sources/round16_*`): 45 public kernel-checked theorems + 11
   private helpers, no `sorry`/`admit`, import `Contextual` only; covers
   declared restriction-price spectral algebra, EPR/GHZ calibration/null-
   direction blindness, tripod `D_*` algebra and `8/3`-vs-`3`/`9/4` rational
   relations (conditional parameters), 4-party/cut-integral countermodels,
   finite-set valuations, Boolean CA linear/Frobenius/shift lemmas, `2×2`
   `rankLE` flattening-rank certificate; Lake `Round16` target, 61 jobs; 12
   claims, 3 tests. Source audit 51 entries/32 claims (see §1.1); priority
   verdicts position new results against Strassen/CVZ/quantum functionals/
   slice-rank/graph tensors/network-coding/CA-MPO literature; no positive
   broad novelty claim, and `ω=9/4` remains unverified preprint.
7. **Adversarial proof audit and specification audit** (`round16_adv`,
   `round16_spec_adv`): 122-check fresh non-importing proof/counterexample
   audit (0 failures; 301,891 weighted field checks; 173-claim ledger 85
   replicated/48 qualified/1 refuted/39 underdetermined) and 36-check
   specification/no-substitution/schema audit post-repair (14/14 concepts
   `consistent_with_declared_scope`, 19/19 reconciliation consistent, 0
   contract violations, 4 hygiene deviations). Original audit findings were
   localized and repaired at integration (Theorem A converse scope, A4 C15
   persistence refuted by Rule 22 SNF `[1^8,2]` and linear-code all-ones SNF
   proof, cut-count convention labels, Fourier `I_1=π/2`, inert `Z[i]`
   example `3`, inverse claim-13 conditional marker, source ledger status
   normalization, Adelic label reconciliation); see §6 for the exact ledger.

## 2. Worked example: two exact new mathematical outcomes

**(a) Refuting Minkowski-additive rigidity of mean width.** A natural conjecture
after Round-16's Euclidean-chart reconstruction was that requiring a
translation-invariant planar geometric price to be both jointly convex and
Minkowski-additive would force normalized mean width `W_2`. `round16_invariants`
proves the exact classification: every such continuous price is
`f(K)=∫ h_K dμ` for a signed Radon measure `μ` on `S¹` with zero barycentre,
with even part forced to `(1/2)dθ`, hence `f=W_2+L_ν` for odd zero-barycentre
`ν`; monotonicity holds iff `μ≥0`. The explicit positive test family
`μ_ε=(1/2+ε cos 3θ)dθ` (`0<|ε|≤1/2`) satisfies all declared axioms including
Minkowski additivity and joint convexity, yet on the 3-4-5 triangle `W_2=6`
while `f_{1/2}=159/25`. Central reflection or rotation invariance kills all
odd modes and uniquely forces `W_2`, identifying the corrected minimal symmetry
axiom; exact rational Fourier identities certify injectivity of the cosine
transform. This is a classification theorem plus an explicit refutation, not a
catalogue.

**(b) Cut-collapse and matched-cut obstruction.** For any product of shared
labels (and local-invertible orbits thereof), the Euclidean price decomposes as
a nonnegative linear combination of all-bipartition flattening log-ranks
`H_E(Y)=Σ_U a_U(S) λ_Y(U)` with geometry-only coefficients
`a_U(S)≥0`, derived from the support-function identity
`width_u(I)=Σ_k gap_k·1[I crosses U_k(u)]` and Cauchy's mean-width formula.
Exact rational certificates verify the decomposition on four placements
(3-4-5 triangle, 3×4 rectangle, rectangle+center, 6 collinear points); the
rectangle's unique coefficient vector `[1,2,0,1,1,1,1]` is separable-supported.
Consequently two shared-label products with identical all-bipartition cut
profiles cannot be separated by Euclidean price at any party count — refuting
the natural matched-cut separation program (including the n=5 kernel-vector
attempt, whose vector is universally annihilated by the Möbius identity
`W(S)=Σ_{∅≠T⊆S}(−1)^{|T|}W(T)`). A genuine rank-level separation survives on
the `diag_d` vs `W_d` family: all party-cut ranks equal `d` yet Euclidean price
separates strictly iff `d³>27(d−1)²`, i.e. first at **d=25** (and all `d≥25`,
with tensor powers growing the gap linearly in `t`); full spectra/entropy
separate for `d≠3`.

## 3. Strongest results vs. honest limitations and sustained failure

- **Genuinely new mathematics delivered:** complete Minkowski-additive price
  classification + A3 conjecture refutation (Theorem A/B/A2/C); cut-collapse
  theorem + matched-cut obstruction (nonnegative all-cut decomposition);
  `diag_d`/`W_d` exact threshold separation d=25; additive-CA exact
  flattening-rank theorem (`rank_Q=rank_GF2=2^λ`) and locality bound with field
  separation witnesses; inverse identifiability/no-go theorems (matroid oracle
  query bound, graph cut-rank reconstruction promise, GHZ/W all-cut-rank no-go);
  exact rational/Fourier/rank certificates and Lean core. These are theorems,
  refutations and general constructions — not finite catalogues, single
  engineered examples, definitional consequences or verification volume.
- **Honest gaps/sustained failure recorded:** Proposition 5.2 has a proof gap
  (a no-free-copy lemma shows a trivial `z`-leg has `z`-flattening rank ≤1 and
  zero-increment interior appending cannot be a restriction construction);
  the cut-integral candidate spectral point `F=2^{C/W}` fails direct-sum
  additivity (`(2,4)⊕(4,2)=(6,6)` gives `36≠32`); four-party rectangle 3×4
  exhibits three tensors with identical local ranks `(2,2,2,2)` and distances
  but Euclidean prices `7,6,10` (naive pair-sum/symmetric pairwise formulas
  refuted); convexity+homogeneity+translation+monotonicity+pair values do not
  force `W` (diameter 2 and conical gauge `2√3` bracket `W=3`); full general-
  tensor spectral point beyond shared-label products remains unspecified;
  tripod contact 8/3 and `ω≥9/4` remain conditional on the unverified preprint
  chain (no unconditional contact theorem; upper bound independently exposited);
  arithmetic/adelic main theorems are unrefereed preprints with no Boolean-CA
  model (an exact place-dependent tensor-rank gap on quadratic multiplication
  tensors and an all-unit-Smith-factor ECA flattening atlas are supporting
  finite algebra, not instances of the nonconstructive adelic laws); B1-13
  nonlinear field-separation conjecture, Conjecture F all-m odd-harmonic
  nonvanishing, `d=3` `W_3`/`U_3` price, and local-H orbit/identifiability
  questions remain open.
- **Conditional/cited dependencies kept explicit:** BFG tripartite stabilizer
  classification, Winograd/Strassen/ Landsberg `M_2=7` rank, source Euclidean
  theorem/mean-width machinery, Roth/Behrend 3-AP-free extraction rate; these
  are named as cited/conditional inputs, not reproved locally.

## 4. Deepest counterexamples and obstructions

- **A3 conjecture refuted:** `μ_ε=(1/2+ε cos 3θ)dθ` is Minkowski-additive and
  jointly convex with zero barycentre, but `f_{1/2}(3-4-5)=159/25` vs `W_2=6`;
  central symmetry uniquely forces `W_2`.
- **Matched-cut obstruction:** nonnegative cut decomposition of Euclidean price
  means identical all-bipartition cut profiles force identical price on all
  shared-label products; n=5 extra kernel vector universally annihilated.
- **Cut-integral direct-sum failure:** `F=2^{C/W}` gives exact `36≠32` on
  `(2,4)⊕(4,2)`.
- **Four-party indistinguishability:** rectangle 3×4, local ranks `(2,2,2,2)`
  and site distances identical, prices `7,6,10`; naive pair-sum formulas
  refuted.
- **Proposition 5.2 proof gap:** no-free-copy lemma (trivial z-leg
  z-flattening rank ≤1; zero-increment interior appending not a restriction
  construction).
- **Convexity non-uniqueness:** equilateral leaves `W=3` bracketed by diameter
  `2` and conical gauge `2√3`; declared axioms do not force `W`.
- **Inverse no-go:** `GHZ_3` vs `W_3` identical all-cut ranks (even leg-level)
  but tensor rank 2 vs 3 and hyperdeterminant 1 vs 0; `M_2` vs `Δ_4` same local
  ranks/flat spectra/entropies but `M_2≰Δ_4` (rank `M_2≥5`).
- **CA calibration pair:** Rules 90/102/170 identical party λ `(2,2,2)` and
  flat party spectra at N=3,t=1 but `g=2` vs `e=(1,1,1)`; labeled leg cut
  `{x0,y0,x1}` rank 8 vs 4; frame translation collapses at orbit level.
- **Field-rank separations:** Rule 110 causal cone T=2 GF2 rank 4 vs Q rank 5;
  Rule 22 ring N=4,T=2 GF2 rank 8 vs Q rank 9 (`det=-2`); screens confirm no
  separation at N=3,T=2 or N=4,T=1 across all 256 rules (bounded).
- **Tripod/Euclidean null direction:** `(e,u;g-2u)` preserves `s_i`, flat
  spectra, entropies, ranks and Euclidean price `6t`; tripod price changes by
  `2u/3` (`16t/3` vs `6t`, normalized `2t` vs `9t/4`) but only conditional on
  8/3 contact/ω chain.
- **No-substitution checks:** every central result is a theorem/refutation/
  obstruction with proof; exact finite atlases (e.g. SNF scan, CA screens) are
  explicitly bounded supporting evidence, not claimed as universal.

## 5. Exact assumptions and conventions

- ECA rule `f_R(l,c,h)=(R>>(4l+2c+h))&1`; ring cell `i` bit `i`, cell 0
  leftmost; ring neighbours `i-1,i+1 mod N`; declared boundary/readout/gauge;
  pure-shift background unless explicitly declared general temporal cycle.
- Tensors: declared leg ordering/dimension and field/ring (`R/Euclidean`, `Q`,
  `F_p`, `GF(2)`, number fields); restriction preorder `S≤T` iff
  `S=(⊗ local linear maps)T`; flattening ranks; exact vs border vs asymptotic
  rank distinguished; spectral points/support/quantum functionals; calibration
  normal forms `(e_ij,g)` and Schmidt ranks `s_i`; Euclidean chart normalized
  mean width `W_2`; tripod/metric `D_*(a)` and conditional contact 8/3.
- Exact rational/integer/modular/algebraic arithmetic for central claims;
  symbolic proofs + deterministic certificates; bounded enumeration/search
  never proves asymptotic/unbounded/universal statements; finite computations
  supporting only.
- Labels: proved / independently reproduced / numerically supported /
  conjectural / refuted; preserve negative/obstruction/gap results; no
  quantum/SR/physics, agency/biological, physical-constant or completed-theory
  overclaims; source-audited priority.

## 6. Adversarial proof audit and specification audit

(Stage C: `round16_tensor-adv` fresh independent mathematical/proof/
counterexample audit and `round16_spec-adv` specification/axiom/no-substitution/
schema audit. Final verdicts, field-check counts, discrepancies, repairs and
qualifications are recorded here after merge; both are integrated in `--full`
reproduce waves.)

**C1 `tensor-adv` (fresh non-importing proof/counterexample audit).** Own
`experiments/round16_adv/` + `tests/test_round16_adv.py`; stdlib-only core
(self AST audit 0 disallowed imports/0 dynamic calls), 72 authenticated
provenance paths, **122 audit checks 0 failures**, **301,891 weighted field
checks** across 173 target claims. Independent reconstructions cover planar
mean width/harmonics, tripod `D_*`/grid, normal-form/null-direction, Strassen
`M_2` 7-term, cut-integral direct-sum obstruction `36≠32`, four-party prices
`7/6/10`, arithmetic product formulas/SNF atlas (56,320 ECA flattenings at
`N=3,t=1,2,3` and `N=4,t=1`; 0 nonunit factors; exact histograms), quadratic
rank tables `p≤11`, CA additive formula over 2,528 linear cuts, calibration
`t=1,2,4` and `t=3` profiles, leg-cut witnesses, field witnesses (Rule 110
causal cone `rank_GF2=4/rank_Q=5`; Rule 22 ring `N=4,T=2` `rank_GF2=8`,
`rank_Q=9`, SNF `[1^8,2]`), inverse enumeration `67/374/2825`, graph
reconstruction `64/1024/729`, cut kernels `n=3..6`, cut decompositions 8
configurations, `Y_d/U_d` threshold d=25 through d=64, max-Möbius/reflection
identities, and Lean static/external validation (45 public/11 private, 0
sorry/admit, 3 tests passed).

*Verdict ledger (173 original Stage-A/B claims):* **85 replicated, 48
replicated_with_qualification, 1 refuted (A3 conjecture refutation A3:18), 39
underdetermined** (external primary-source/preprint claims absent from the
worktree); all five committed-data crosschecks pass. Original audit findings
and integration repairs:

- **Theorem A converse (B2:01) — repaired:** original audit exhibited
  `μ=cos(3θ)dθ` with zero barycentre but segment integral `0≠5`; the stated
  converse (zero barycentre alone) was false. Integration corrected
  `round16_invariants` theorem statement/claim/notes so the converse requires
  even part `μ_e=(1/2)dθ`, i.e. `μ=(1/2)dθ+ν` with `ν` odd zero-barycentre;
  forward classification, even-part pinning and `f_ε` A3 refutation remain
  valid. The counterexample is preserved as a scope witness.
- **A4 C15(i) persistence — refuted, C14 bounded scope — qualified:** ring Rule
  22 `N=4,T=2` dense flattening has SNF `[1^8,2]` (`rank_Q=9`, `rank_GF2=8`)
  and causal-cone Rule 110 `T=2` has an even invariant factor (`rank_Q=5`,
  `rank_GF2=4`), refuting universal nonlinear persistence; conversely the
  audit proves all additive/linear CA graph tensors (binary linear codes) have
  all-ones flattening SNF for all `N,T` via coset-ordered
  `I_{2^λ}⊗1_{1×q}`. Integration updated A4 C14/C15/notes to record the
  resolved negative and the linear-code proof; remaining C15 parts (ii)–(iv)
  are open.
- **Cut-count conventions — reconciled:** `round16_ca_lab` B1-12's
  `10496/41472` counts bipartition masks `|U|≤N/2` (double-counting balanced
  cuts), while A4 C12 counts `31/127` unique unordered cuts per rule
  (`7936/32512` matrices). Integration labelled both conventions explicitly;
  both negative screens and the 28-rule cone-`T=2` list reproduce.
- **A1 FOUND-02 evidence gap — qualification:** submodularity was labelled
  proved while lane evidence checked one configuration; audit supplies the
  general pointwise support-function inequality
  `max_{A∪B} u·x + max_{A∩B} u·x ≤ max_A u·x + max_B u·x`.
- **B3-15 bounded orbit extension:** independently extended local-H orbit
  check to `n=6` (0 multi-orbit groups among 678 nontrivial lambda groups;
  also 0 at n=4,5 with 15/92 groups); general-n remains open.
- **Conditionality/no-substitution:** 48 claims depending on unverified
  preprints/source theorems (Euclidean Thm 1.1/5.3, ordinary-sum bound,
  tripod contact 8/3, `ω_F≥9/4`, external sources) are
  `replicated_with_qualification` or `underdetermined`; no central positive
  result relies solely on a finite catalogue, engineered singleton,
  definitional consequence or verification volume. Explicit counterexamples
  legitimately refute the universal claims they target (A3 `f_ε`, direct-sum
  cut-integral, four-party prices, convexity non-uniqueness).
- **Source audit:** original audit flagged 14 distinct non-mandated status
  strings; integration normalized all 32 rows to canonical
  proved/conjectural/refuted labels (original descriptors preserved in
  evidence) and reconciled the Adelic `A.1` vs LaTeX Theorem 1.1
  (`thm:Aprices`) label mismatch in both source-audit and A4 notes. External
  primary documents are absent from the worktree, so external priority claims
  remain `underdetermined` from repo data alone; no inconsistency with merged
  lane novelty positions was found.

**C2 `spec-adv` (post-repair specification/no-substitution/schema audit).**
Own `experiments/round16_spec_adv/` + `tests/test_round16_spec_adv.py`;
**36 checks 0 failures**, 14 concepts × 10 audited lanes/owners, all 14 rows
`consistent_with_declared_scope` (0 `needs_qualification`, 0 conflict);
independent reconciliation **19/19 consistent** (0 counterexamples; original
R09 Fourier `I_1` counterexample and R12 inert-example qualification
repaired); all 8 experimental manifests match results/source hashes and all
10 claims files have exact 9-column headers/owners/rounds/unique ids (0
contract violations); 4 hygiene deviations (mnemonic lane-local prefixes in
81 rows); prohibited-phrase scan 0 unresolved hits; unconditional-modality
scan 0 unresolved; Lean inventory 45 public + 11 private, 0 sorry/admit,
imports `Contextual` only. Verdict ledger 50 entries: consistent 27,
`consistent_with_declared_scope` 19, `needs_qualification` 4, conflict 0.
Repairs applied at integration: `round16_invariants` claim 02/table now
records `I_1=π/2` symbolic/nonzero, `all_odd_zero=false`,
`odd_ge_3_zero=true`; `round16_arithmetic_geom` added inert Gaussian integer
`3` as a seventh `Z[i]` example and updated C06/notes; `round16_inverse` claim
13 explicitly marks the tripod-separation component conditional on unverified
8/3 contact; source-ledger statuses normalized and Adelic labels reconciled;
pycache excluded from owned-dir hygiene; all affected manifests refreshed.

## 7. Open map and next decisive experiment

- **Open high-value mathematical questions:** constructive spectral points in
  Euclidean/real-Hilbert or CAT(0) charts and whether Euclidean axioms uniquely
  determine the spectral point (P1–P3); unconditional tripod contact
  `D(1,1,1)=8/3` / independent verification or refutation of the `ω≥9/4` lower
  bound chain; graph-tripod generalization and higher-party Euclidean
  geometry beyond half-perimeter; full odd-harmonic nonvanishing for the 3-4-5
  triangle (Conjecture F) and `d=3` `W_3`/`U_3` price; non-cut spectral points
  that separate general tensors beyond shared-label products (including W-state
  and four-party cases); nonlinear field-rank separation conjecture B1-13;
  inverse identifiability beyond labeled matroid/graph promise and depth/
  locality reconstruction; arithmetic/adelic applicability to any natural
  computational model; charged nearest-neighbour moving-frame wiring tradeoff.
- **Next decisive experiment:** (i) try to prove or refute the all-m
  odd-harmonic bound / Conjecture F and the `d=3` equality question with exact
  convex-analytic/Fourier methods; (ii) implement a concrete charged
  nearest-neighbour output-translation/wiring model for Rules 90/102 and
  recompute lab/best/worst frame costs; (iii) test whether any non-cut spectral
  point separates `W_3` from other tensors with matching all-cut spectra; (iv)
  attempt a proof or counterexample to B1-13 (nonlinear ECA field-rank gap) and
  audit the unverified `ω≥9/4`/tripod proof chain line-by-line.

## 8. Reproduction and verification

- Integrated lane tests: `tests/test_round16_*.py`; Lean `Round16` target
  (default `lake build`, 61 jobs); manifests checked by
  `tools/verify_manifests.py` (`round16_hashes`); claims rebuilt by
  `tools/build_claims.py` (`R16*` prefixes); `bash tools/reproduce.sh --quick`
  runs the full suite, Lean build and manifest verification; `--full` includes
  Round-16 Stage A/B/C waves.
- All Round-16 lane results are deterministic exact outputs of their
  `python3 -m experiments.round16_<lane>.run_all` commands; source/results
  SHA-256 hashes are in each lane `manifest.json`.
- Final integrated counts at the Round-16 checkpoint: **`bash tools/reproduce.sh --quick` passed —
  2,524 tests across 206 files in 84.1 s, 0 failures;** Round-16 lane tests include Stage A/B
  (148 tests), `round16_spec_adv` (9 tests) and `round16_adv` (6 tests); Lake
  `Round16` target (61 jobs); manifests verified (**70 Round-16 hashes** across
  10 Round-16 manifests); `claims.tsv` **3,274 claims, 209 Round-16** (159
  proved, 27 conjectural, 14 independently reproduced, 9 refuted);
  `report_round16.md`, `GOAL_SPEC.md` G11, docs/notes updated; clean commit
  pushed to `origin/main`.
