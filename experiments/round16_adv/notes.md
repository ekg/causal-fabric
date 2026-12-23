# Round-16 Stage-C lane C1 `tensor-adv` — independent adversarial audit

Owner `round16-tensor-adv`, round 16, lane `round16_adv`.
Command: `python3 -m experiments.round16_adv.run_all`.
Test command: `python3 -m pytest -q tests/test_round16_adv.py`.
Owned paths: `experiments/round16_adv/`, `tests/test_round16_adv.py`.

This lane independently attacks and replicates the merged Round-16 Stage-A/B
lanes (A1 `tensor-foundations`, A2 `source-audit`, A3 `euclidean-chart`,
A4 `arithmetic-geom`, B1 `ca-lab`, B2 `invariants`, B3 `inverse`,
B4 `separations`, B5 `competitive-discovery`, B6 `lean-tensor-geometry`).

> **Post-repair addendum (integration).** The original Stage-A/B snapshot audit
> recorded 47 `replicated_with_qualification`, 2 `refuted` and 39
> `underdetermined` claims, and flagged B2 Theorem A's converse, A4 C15(i)
> persistence, cut-count conventions, A1 FOUND-02 evidence, and source-ledger
> status vocabulary. Integration repaired the target claims: B2 Theorem A
> converse now requires `mu_e=(1/2)dtheta` (`mu=(1/2)dtheta+nu`, `nu` odd
> zero-barycentre) with the `cos(3theta)dtheta` witness preserved; A4 C15/C14
> record the Rule 22 `N=4,T=2` SNF `[1^8,2]` counterexample and the
> linear-code all-ones SNF proof; B1-12/A4 C12 cut-count conventions are
> labelled explicitly; source-ledger statuses were normalized to canonical
> labels; and the Adelic theorem-label mismatch is documented in both lanes.
> Refreshed audit (Round-17 corrections applied): 123 checks, 0 failures;
> ledger 84 replicated / 50 replicated_with_qualification / 1 refuted
> (A3 conjecture refutation) / 38 underdetermined. Additional Round-17
> corrections: `d=25` reclassified as the sufficient ordinary-sum
> wire-upper-bound certificate inequality threshold only (actual tensor-price
> separation threshold open for 2<=d<=24 including d=3); entropy direction
> corrected (`U_2=(1/3,2/3)` entropy `log2 3-2/3~0.918296<1=H(Y_2)`, no 1-bit
> `U_2` claim found in Round-16 text); functional hypotheses A6/(HL) and the
> A3 proof gap plus signed `mu_9` converse witness recorded; former
> Conjecture F promoted to proved for the abstract Minkowski-additive price
> class via Round-17 foundations F1-F6 (finite harmonics supporting only;
> spectral-point existence separate; `n>=3` open/conditional). Original
> findings are retained below for provenance.

## 1. Independence, provenance and evidence rules

* The audit core (`core.py`) imports only the Python standard library and
  `experiments.round16_adv`; it never imports a target lane.  AST audit of
  `core.py`, `run_all.py`, `__init__.py` reports **0 disallowed imports and 0
  dynamic `eval`/`exec`/`__import__`/`import_module` calls**.
* Target lane `results.json`, `claims.tsv`, `notes.md`, `manifest.json`,
  `core.py`, `run_all.py`, `sources/round16_*` and `proofs/lean/Round16.lean`
  are parsed **as data only** and bound by SHA-256 in
  `results.json["provenance"]["sha256"]` (72 authenticated paths: 61 Round-16
  target paths plus this lane's own files).
* AST import scan of all target lane `__init__.py`/`core.py`/`run_all.py`
  finds **0 foreign sibling-lane imports**.
* All checks use exact integers, `Fraction`, GF(2) bit vectors, exact rational
  planar geometry, and exact integer SNF; no floating point, randomness or wall
  clock.  The current run executes **123 audit checks with 0 failures** and
  **301891 per-item weighted field checks** across tagged claims.

## 2. Independent reconstructions and exact checks

### 2.1 Stage-A geometry / foundations (A1, A3, A4)

* Exact planar mean-width values: 3-4-5 triangle `W=6`, 3x4 rectangle `W=7`,
  collinear `0,2,5` `W=5`, segment `(0,0)-(3,4)` `W=5`, equilateral side 2
  `W=3`, unit equilateral side 1 `W=3/2`.
* Intersecting submodularity of mean width is proved by the pointwise
  support-function inequality
  `max_{A∪B} u·x + max_{A∩B} u·x <= max_A u·x + max_B u·x`; verified exactly on
  rational directions for the triangle/rectangle configurations.
* Exact support-function harmonics on the 3-4-5 triangle:
  `C3=18/25`, `S3=-24/25`, `C5=234/625`, `S5=88/625`, `C7=1638/15625`,
  `S7=616/15625`, `C9=-9954/1953125`, `S9=130872/1953125`,
  `C11=203346/48828125`, `S11=-2673528/48828125`; rectangle odd harmonics 0.
* Tripod `D_*(1,1,1)=8/3`, Euclidean defect `1/3`, homogeneity, symmetry,
  two-largest-arm lower bound and decoder chain verified over a 125-point
  rational arm grid.
* Normal-form price identity
  `sum e_ij d_ij + g(d_AB+d_BC+d_CA)/2 = sum d_ij(s_i+s_j-s_k)/2` and the
  null-direction blindness criterion verified on all 256 count grids, three
  distance triples and general `(p,c)` rates; calibration table `t=1..16`
  gives raw gap `2t/3`, normalized gap `t/4`, normalized `2t` vs `9t/4`.
* Rule 90/102 local normal forms and explicit Strassen 7-term `M_2`
  decomposition reproduced exactly; party Grams are scalar identities.
* Direct-sum cut-integral obstruction reproduced with explicit tensors
  `T,T'`: prefix ranks `(2,4),(4,2)`, direct sum `(6,6)`, `2^C` values
  `8,8,36`, additivity would require 32 (`36 != 32`).
* Four-party 3x4 rectangle: prices `7,6,10` with identical local ranks 2 and
  `AC|BD` ranks `(2,4,1)`; symmetric four-point pair formula refuted by
  `c=3/10` vs `(2-sqrt(2))/2` iff `50>49`; convexity obstruction exact
  ordering `4<9<12` and 3-4-5 Steiner squared `25+12sqrt(3)>36` iff
  `432>121`; all 14 triangle-extraction finite cases reproduced.

### 2.2 Arithmetic/adèlic (A4)

* Product formula: independent Q checks for `2,6,12,-15,7/12`; target Q,
  Z[i] (all 6 rows norm/squared arithmetic) and F2(z) (6 rows, p=2 and p=3,
  exact polynomial divisibility) rows are internally exact.
* All 10 Smith/adelic matrix inequalities for `lambda=1..4` recomputed with an
  independent integer SNF; 1875 brute-force 2x2/entries-in-`[-2,2]` checks all pass.
* Exhaustive rank<=2 membership for the quadratic multiplication tensors over
  `F_p`, `p=2,3,5,7,11` reproduces the split/local rank table
  (e.g. `d=-1` ranks `3,3,2,3,3`; `d=2`: `3,3,3,2,3`; `d=3`: `3,3,3,3,2`).
* Full independent SNF scan of all 56320 ECA flattenings (`N=3,t=1,2,3`;
  `N=4,t=1`, all 256 rules, all 31/127 unique cuts) gives **0 non-unit invariant
  factors** and exact rank histograms identical to committed JSON.  Party cuts
  at `N=6,t=2` selected rules all SNF-one (Rule 110 rank 14, others 16).
* Laurent polynomial multipliers, Frobenius `Rule90^{2^k}=S^{2^k}+S^{-2^k}`
  and `z^3+1=(z+1)(z^2+z+1)` verified; 32-element group-average projection
  `d=2`; Theorem 6.1 rank-one `L^{i-j}` example `m=1..4`; divisibility block
  `det B=2=2^{q(s-R)-bR}`.

### 2.3 CA spacetime (B1)

* Additive-CA formula `rank_Q=rank_GF2=2^lambda` and locality bound verified
  over **all 2528 linear-rule cuts** (8 linear rules, `N=3,4`, `T=1,2`);
  affine rules share linear-part ranks; flat spectrum Gram projection identity
  verified on 248 cuts.
* Open-spacetime boundary formula and causal reach sets verified for `M=2,3`
  and linear rules.
* Calibration family reproduced at `t=1,2,4` for all 8 linear rules with an
  independently implemented GF(2) stabilizer-kernel BFG count
  (`g=dim S - dim union(kernels)`, `e=(dim kernel-g)/2` when local ranks are
  full): `90,150` give `g=2t,e=0`; `102,170,60,240` give `e=(t,t,t),g=0`;
  `0,204` give `s=0`.  B5's `t=3` profiles (6,6,6) and Rule 90 `g=6` also
  reproduced (outside the `t=2^k` proof range, but from the same code).
* Leg-cut multisets at `N=3,t=1`: `90/102` both `{6 rank2, 19 rank4, 6 rank8}`
  and differ on exactly 6 unordered cuts; witness `{x0,y0,x1}` rank 8 vs 4;
  Rule 170 `{3 rank1, 12 rank2, 12 rank4, 4 rank8}`.
* Key witnesses: causal-cone Rule 110 `T=2` 8x8 cut has
  `rank_GF2=4`, `rank_Q=5`, modular ranks 5 at 1000003/1000033; ring Rule 22
  `N=4,T=2` cut has `rank_GF2=8`, `rank_Q=9`, dense determinant 0 (rank
  deficient >9x9), reduced/dense SNF `[1^8,2]`.
* Modular screens reproduced under ca_lab's `|U|<=n/2` convention:
  `N=3,T=2`: 10496 cuts, 0 separated; `N=4,T=1`: 41472 cuts, 0 separated;
  cone `T=2`: 10496 cuts, 28 separated rules including 110.

### 2.4 Invariants, inverse, separations, competitive discovery (B2–B5)

* Fourier `I_{2k}=(-1)^{k-1}2/(4k^2-1)`, `I_{2k+1}=0` verified exactly for
  `n<=16`; `f_{1/2}(T)=159/25`, `C3(-T)=-18/25`, atomic odd measure
  `F_nu(T)=3`, `F_nu(-T)=-3`, segment `0 > -3`; `M_2` slice blockdiag
  `(Lambda,Lambda)` and W slice determinant `-lambda0^2`; spectra
  Delta4/M2 flat `1/4`, GHZ `(1/2,1/2)`, W `(2/3,1/3)`; Minkowski additivity
  `W(T+R)=6+7=13`; concise rank-2 rigidity map to Delta2.
* Flat-spectrum identity checked on all 67 subspaces of `F_2^4` and all cuts
  (rank `2^lambda`, Gram projection identity); matroid reconstruction
  algorithm checked on all `67/374/2825` subspaces `n=4,5,6` with max queries
  `9/12/16`; lambda counts `18/92/693`, largest groups `16/32/64`.
* Local-H orbit check: 0 multi-orbit groups at `n=4` (15 nontrivial groups),
  `n=5` (92), and independently extended to `n=6` (678 nontrivial groups).
* Graph reconstruction under promise checked on all 64/1024 simple graphs
  `m=4/5` and all 729 weighted `m=4` graphs weights `{0,1,2}`.
* Open-spacetime h=1 decoder all 256 rules for `w=1,2,3`; h=2,3 collision scans
  all 256 distinct for `w=1,2,3`; depth non-identifiability `P170^3=P204`
  on ring 3; Boolean Hadamard duality `H^{⊗n}T_C=2^kT_{C^perp}` samples.
* Cut-incidence ranks/kernels for `n=3..6` exactly match B4/B5; reflection
  nullity `2^{n-1}-1` exact for `n=3..7`; B4 n5 vector (sum 1, 16 nonzeros),
  B5 n5 vector (sum 4), committed n6 vector (21 nonzeros, sum 1, values
  `-5..6`) are in the kernel and annihilate W on rectangle-center/collinear6.
* Cut decompositions on all 8 configurations; rectangle `[1,2,0,1,1,1,1]`,
  triangle `[1,3,2]`; all 2048 rectangle binary products satisfy direct price
  = cut-profile price.
* `Y_d/U_d`: ranks `d` and Grams `I_d` vs `diag(d-1,2,...,2)` for `d=2..8`;
  spectra coincide exactly at `d=3`; the ordinary-sum wire-upper-bound
  certificate inequality `d^3>27(d-1)^2` first holds at integer `d=25`,
  `g(d+1)-g(d)=3d^2-51d+28>0` for `d>=17`, and this is reclassified as an
  inequality/certificate threshold only (actual tensor-price separation
  threshold open for 2<=d<=24 including d=3); tensor-power sample ranks and
  `(25^3)^t>(27*24^2)^t` for `t=1,2,3`.
* Entropy audit: normalized squared spectra `Y_d=(1/d)`×d vs
  `U_d=(1/3,2/(3(d-1)))`×(d-1); corrected direction `U_2=(1/3,2/3)`,
  `H(U_2)=log2 3-2/3~0.918295834<1=H(Y_2)` (exact 32>27); `H(Y_d)>H(U_d)` for
  all d>=2 except equality at d=3; factorization
  `4d^3-27(d-1)^2=(d-3)^2(4d-3)` checked d=2..64; uniform maximizes entropy;
  no erroneous 1-bit `U_2` claim found in Round-16 text; `Delta_4/M_2` local
  entropy `(2,2,2)` bits and `Y_2=1` bit preserved.
* B5 max-Mobius identity 336 grid vectors x subsets; reflection-identity/cut
  decomposition on all 7 configurations; triple defect `-2/3` and stabilizer
  gap `-g/3`.

### 2.5 Lean static audit (B6)

`proofs/lean/Round16.lean` has exactly **45 public theorems**, **11 private
helper theorems**, imports only `Contextual`, and contains no `sorry`/`admit`.
All cited public theorem names in `proofs/lean/round16/claims.tsv` are present.
The separate validation command `python3 -m pytest -q tests/test_round16_lean.py`
passed **3 tests** (compile with Lean 4.37.1, #check/#print axioms probes).
`run_all` itself stays stdlib-only and does not invoke Lean; the static parse
verifies inventory/no-sorry and the external test verifies compilation.

## 3. Verdict ledger summary (all 173 merged claims)

`results.json["verdict_ledger"]` has one entry per merged claim (173 total:
17+18+15+17+16+16+16+14+12 experimental/Lean claims plus 32 source-audit
claims), with per-claim field-check weights (301891 total weighted items).

| verdict | count |
|---|---:|
| replicated | 84 |
| replicated_with_qualification | 50 |
| refuted | 1 |
| underdetermined | 38 |

All five committed-data crosschecks pass: arithmetic SNF atlas/histograms,
inverse enumeration counts, CA field witnesses, separations cut kernel,
competitive structural ranks.

## 4. Discrepancies, counterexamples and qualifications (preserved)

1. **B2 Theorem A converse is false as stated; hypotheses and A3 gap now explicit.**
   `mu = cos(3 theta) dtheta` is a signed Radon measure with zero barycentre but
   `f(segment)=0 != |v|` (e.g. segment `(0,0)-(3,4)` has length 5). Only measures
   with even part `(1/2)dtheta` (and monotone ones with `mu>=0`) satisfy the
   segment law / monotonicity. Round-17 correction states exact hypotheses
   A1,A2,A5 plus A6 monotonicity or support-span Lipschitz (HL); bare A3
   Hausdorff continuity is a proof gap (support-function cone empty sup-norm
   interior; `h_n=2+(1/n^2)cos(nt)` with curvature min `1+1/n^2>0`). The
   converse defines A1,A2,A3,A4,A5+(HL) with A6 iff `mu>=0`; signed
   `mu_9=(1/2+9cos3theta)dtheta` has density `-17/2<0`, `f_9(T)=312/25`,
   `f_9(-T)=-12/25<0` while `{0} subseteq -T` has value 0. Forward
   classification and Theorem B `f_eps` refutation are sound. Verdict:
   `replicated_with_qualification` for `round16_invariants:01`.
2. **A4 C15(i) persistence is refuted by B1-11.**  Nonlinear ECA flattenings
   have non-unit Smith factors: ring Rule 22 `N=4,T=2` gives SNF
   `[1,1,1,1,1,1,1,1,2]` (`rank_Q=9`, `rank_GF2=8`); cone Rule 110 `T=2` has
   an even invariant factor (`rank_Q=5`, `rank_GF2=4`).  A4 C14 must stay scoped
   to its bounded atlas.  Conversely, for **all** additive/linear CA graph
   tensors (binary linear codes) the flattening SNF is all ones: after ordering
   columns by cosets of the kernel and eliminating duplicate rows, the matrix
   is `I_{2^lambda} ⊗ 1_{1×2^{k-r_U}}`, whose SNF has `2^lambda` ones.  This
   proves the linear part of persistence for all N,T and exposes the nonlinear
   witness as the true boundary.  Verdict: `refuted` for `C15`, qualification
   for `C14`.
3. **Cut-count convention mismatch (B1-12 vs A4 C12).**  ca_lab's screen count
   `10496 = 256*41` at `N=3,T=2` and `41472 = 256*162` at `N=4,T=1` includes
   masks `|U|<=n/2`, double-counting balanced bipartitions; A4's canonical
   unordered counts are `7936 = 256*31` and `32512 = 256*127`.  Both negative
   screens agree; headline counts need convention labels.
4. **Conditionality/status labels.**  Many claims marked `proved`/`refuted` in
   merged lanes are conditional on unverified OpenAI preprint results
   (Euclidean Theorem 1.1/5.3, ordinary-sum bound, tripod contact `8/3`,
   `omega_F>=9/4`).  They are recorded as `replicated_with_qualification` in
   the ledger with conditionality stated explicitly; the algebraic
   certificates themselves are exact.
5. **A1 FOUND-02 evidence gap.**  The claim is `proved`, while the lane's
   evidence checks intersecting submodularity on one explicit configuration.
   The audit supplies the general pointwise support-function inequality proof;
   actuality confirmed, evidence label needs qualification.
6. **B3-15 bounded orbit.**  Merged lane verified single local-H orbits for
   `n=4,5`; audit independently extends to `n=6` (0 multi-orbit groups among
   678 nontrivial lambda groups).  The general-n statement remains open.
7. **Source-audit status vocabulary.**  `sources/round16_claims.tsv` is 9-column
   with correct owner/round, but uses 14 distinct non-mandated status strings
   (`missing evidence`, `reported (metadata audit)`, `proved (source)`,
   `formalization scope (source)`, etc.).  External primary sources are not in
   the worktree, so its 32 claims are marked `underdetermined` except for
   internal-consistency checks (SA10, SA11, SA21, SA23, SA25, SA29 qualified).
   Priority/novelty verdicts are consistent with lane evidence on
   Bryant-Tupper prior diversity, no operational bridge and calibration
   provenance; no unsupported lane uniqueness claim was found.
8. **`d=25` overclaim corrected everywhere.** `d^3>27(d-1)^2` is only the
   sufficient ordinary-sum wire-upper-bound certificate inequality (first
   integer d=25; certified separation range d>=25), NOT the actual
   tensor-price separation threshold, which is open for 2<=d<=24 including d=3.
   Both separations and arithmetic target lanes were relabelled; audit
   `separations_audit.d25_threshold_reclassification` records
   `actual_price_threshold_status='open'`.
9. **Former Conjecture F promoted (scope-separated).** Round-17 foundations
   F1-F6 prove `f=W_2` on triangles and convex polygons under A1,A2,A5 plus the
   universal triangle bound, and on all compact convex bodies with A3 or A6
   added. Finite odd-harmonic checks remain supporting evidence only; this is an
   abstract convex-geometry characterization and does not construct a genuine
   tensor spectral point or verify the source flat law; higher-dimensional
   `n>=3` stays open/conditional (tetrahedron difference body not a zonotope).
   Verdict `round16_invariants:14` moved from underdetermined to
   `replicated_with_qualification`.
10. **Entropy direction corrected, no 1-bit `U_2` claim found.** Round-16 text
   contained no erroneous `U_2 = 1 bit` statement, but the `d=2` comparison
   direction was wrong; corrected `U_2=(1/3,2/3)` has entropy
   `log2 3-2/3~0.918295834<1=H(Y_2)` (exact 32>27), and `H(Y_d)>H(U_d)` for all
   d>=2 except equality at d=3. `Delta_4/M_2` local entropy `(2,2,2)` bits and
   `Y_2=1` bit are preserved.

## 5. No-substitution audit

Full list in `results.json["no_substitution_audit"]`.  Outcome: no merged
central positive result relies solely on a finite catalogue, engineered
singleton, definitional consequence or verification volume as a substitute for
a general theorem.  Qualification items: A1 FOUND-02 (one-config evidence,
general proof supplied), A3 triangle-extraction asymptotic (external Behrend),
A4 C11 general rank law (Alder-Strassen-type bound not spelled out), A4
C14/C15 (bounded scan vs persistence, C15(i) refuted), A4 C07 (`d=25` is only
wire-upper-bound certificate inequality threshold; actual price threshold open),
B1 B1-12/B1-13 (screens/conjecture), B3-15 (bounded orbit), B2-14 (former
Conjecture F proved in abstract Minkowski-additive class via Round-17 F1-F6;
spectral-point existence separate, `n>=3` open/conditional), and
source-reconstruction / arithmetic preprint claims that are external
`underdetermined`.  Single
explicit counterexamples (A3 direct-sum obstruction, four-party rectangle,
convexity non-uniqueness, B2 `f_eps` and atomic odd measure) legitimately
settle the stated universal claims.

## 6. Limitations and open questions

* Source preprints (OpenAI Euclidean/MM/arithmetic/adelic and concurrent
  literature) remain unverified here; all Euclidean/tripod price consequences
  carry their conditionality.  A4 C01-C04, A1 FOUND-05/07/13/15 and source
  priority claims cannot be settled from worktree data.
* The `n`-general local-H orbit conjecture (B3-15) is open; audit extends
  bounded evidence to `n=6`.
* B5 general-tensor spectral characterization and B3/B5 open questions remain
  open.
* Count conventions for cuts/screens should be normalized in the parent report
  before comparing weighted counts across lanes.
* Next decisive steps: (i) normalize ca_lab/A4 cut-count conventions and add
  the linear-vs-nonlinear SNF theorem to the arithmetic report; (ii) correct
  B2 Theorem A converse wording and add the support-function submodularity
  proof to A1; (iii) attach explicit "conditional on source preprint" status
  tags in claims.tsv for Euclidean/tripod-derived claims; (iv) normalize
  source-audit status vocabulary to the mandated five labels.

## 7. Reproduction and expected counts

```
python3 -m experiments.round16_adv.run_all
python3 -m pytest -q tests/test_round16_adv.py
```

Expected: `audit checks=123 failures=0`; verdict ledger total 173 claims,
counts `replicated=84`, `replicated_with_qualification=50`, `refuted=1`,
`underdetermined=38`; deterministic re-run byte-identical to
`experiments/round16_adv/data/results.json`.
