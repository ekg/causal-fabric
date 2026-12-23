# Round-17 Wave-2 lane `adv` — independent adversarial audit

Owner `round17-tensor-adv` · round 17 · wave 2 · prefix `R17ADV-`
Command: `python3 -m experiments.round17_adv.run_all`
Test command: `python3 -m pytest -q tests/test_round17_adv.py`
Owned paths: `experiments/round17_adv/`, `tests/test_round17_adv.py`.

This lane is a fresh, independent, non-importing adversarial proof/counterexample
audit of every merged Round-17 Wave-1 lane (`foundations`, `diagonal`, `balanced`,
`cw`, `stabilizer`, `isospectral`, `functionals`, `inverse`, `ca`, `source`) and
of the Round-16 correction matrix. It does not import any target lane: all target
JSON/TSV/notes/manifests/code are read as data only and bound by SHA-256. The
lane uses exact integers, `Fraction`, GF(2)/GF(3), `Q(i)` and
`Q(sqrt2,sqrt3)` arithmetic; no floating point, randomness or wall clock.

## 1. What was audited and what was found

* **Harness / provenance.** Own-lane AST audit: stdlib-only + own package,
  0 disallowed imports, 0 dynamic `eval`/`exec`/`__import__`/`import_module`.
  Target AST scan of 27 lane source files: 0 sibling-lane imports. All target
  source/data files plus 19 corrected Round-16 files are authenticated by
  SHA-256 in `results.json["provenance"]["provenance_sha256"]`.
* **Exact audit checks:** **94 checks, 0 failures** (`check_summary`), with
  independent exact reconstructions across all ten lanes (see §2).
* **Verdict ledger:** **216 entries** = 189 Wave-1 claims (16 foundations,
  18 diagonal, 15 balanced, 15 cw, 14 stabilizer, 16 isospectral, 14 functionals,
  16 inverse, 16 ca, 49 source) + 27 Round-16 correction entries.
  Fresh verdict counts: **replicated 100, replicated_with_qualification 75,
  refuted 0, underdetermined 41** (the 41 are external source-lane claims not
  verifiable from worktree data; 8 source claims are internally exact or
  qualified).
* **Source crosschecks:** 14 committed-data crosschecks all pass (`CA 3248 cuts`,
  stabilizer counts/n=6 profile 760, inverse GF2 25/9/18 plus 432 code cuts,
  functionals structural ranks, balanced 41/18 graph counts, CW threshold 25,
  OA gauge ranks, field witnesses, etc.).

## 2. Independent reconstructions (selected exact certificates)

### Foundations (`foundations`)

* F1 difference-body/support identity: verified on six rational triangles over 14
  directions, including degenerate collinear cases; the brief's
  `[0,u]+[0,v]+[0,v-u]` is a translate by `v`, so **A1 is essential**.
* F2–F3 perimeter/triangle-bound equality; F4 convex-union support identity
  `h_A+h_B=h_K+h_D` on 8 convex-union cases; F5 Pythagorean rectangle
  triangulation; F6 square Lipschitz and support-cone witness
  `h_n=2+(1/n^2)cos(n theta)` with `h_n''+h_n >= 1+1/n^2 > 0`.
  Qualification: F6 uses rational homogeneity `f(delta B)=delta f(B)` which
  follows from A2 + A6 monotonicity squeeze but the step is not spelled out.
* Higher-dimensional obstruction: the regular-tetrahedron difference body has
  exposed face `{(0,2,2),(2,0,2),(2,2,0)}` in direction `(1,1,1)`, centroid
  `(4/3,4/3,4/3)`, not centrally symmetric, so `T-T` is not a zonotope; 3D
  classification remains open.
* `d^3 > 27(d-1)^2`: exact scan d=2..200, first positive **d=25**
  (`g(24)=-459`, `g(25)=73`), difference `3d^2-51d+28>0` for d>=17; this is
  only the wire-upper-bound certificate inequality; actual threshold open.
* Entropy: `4d^3-27(d-1)^2=(d-3)^2(4d-3)`; `U_2=(1/3,2/3)` exact `27<32`;
  uniform maximizes entropy.
* Exact 3-4-5 support harmonics via rational sector integration:
  `I0=12`, `C3=18/25`, `S3=-24/25`, `C5=234/625`, `S5=88/625`,
  `C7=1638/15625`, `S7=616/15625`; `f_{1/2}=159/25`, `f_9(T)=312/25`,
  `f_9(-T)=-12/25`, density at `cos3θ=-1` is `-17/2`.

### Diagonal (`diagonal`)

* `U_d` Gram = `diag(d-1,2,...,2)`; normalized spectrum
  `(1/3, 2/(3(d-1)) x d-1)`, rank d on all three cuts; `Y_d` flat `1/d`;
  `B(U_d)=B(D_d)` and equality with `Y_d` iff **d=3**.
* `D_d` is GL(R)-equivalent to `Y_d` by positive diagonal scaling
  (`det^2=(d-1)2^{d-1}`); `P(D_d)=P(Y_d)` is a definitional consequence of
  mutual restriction, not an independent computation of `P(U_d)`.
* `U_d` non-equivalence: A-slice space `[[0,lam^T],[lam,mu I_{d-1}]]` has
  `det=-mu^{d-2} sum lam_j^2`; no rank-one element for d>=3, one rank-one line
  at d=2, hence `R(U_d)>=d+1>d`; exact slice minors checked d=2..7.
* Unequal diagonal-filter witness exact eigenvalues
  `(37/50,13/50)`, `(9/10,1/10)`, `(4/5,1/5)` (all Gram charpolys matched);
  `diag(2,1)` changes `(1/2,1/2)` to `(4/5,1/5)` while rational orthogonal `Q`
  preserves `(1/2,1/2)` — explains the local-filtering loophole.
* `d=3` balanced pair `U_3` vs `D_3=sqrt(2)Y_3` has identical flat spectra
  `(1/3,1/3,1/3)`; Euclidean price separation is **open**.
* Fields/preorder: `U_d,Y_d` over Q; `D_d` needs positive radicals (Q only when
  rational); Euclidean price conditional on unverified source Thm 1.1.

### Balanced (`balanced`)

* Partial-trace covariance identity exact on 10 filter triples; `diag(1,2,3)`
  sends `Delta_3` to marginal `(1/794, 32/397, 729/794)` with charpoly
  `[1,-1,47449/630436,-5832/62570773]`; `A_3` scales by `det(D)=6`.
* Bipartite balanced iff `M M^T=cI`; generic 2x2 fails.
* 3-qubit Acin diagonal balance identities verified on 20 rational samples;
  GHZ hyperdet 1, W hyperdet 0; hyperdet scaling law on 12 filter triples.
* 3-qutrit `Delta_3,A_3,U_3` all have identical flat 1/3 profiles; `R(Delta_3)=3`;
  `R(A_3)` verified by the core 5-term decomposition and skew slice principal
  minors `a^2,b^2,c^2`; `U_3` slice minors rule out rank one (4<=R<=6).
  **Documentation discrepancy D2:** `notes.md` prints a different 5-term formula
  which does **not** rebuild `A_3`; the core certificate does.
* Moment polytope: exact `P4=(A⊗B⊗C)U_4` map matches committed P4 slices;
  `minrank(P4)=3`; `P'_4=(I⊗D_B⊗D_C)P_4` is balanced in `Q(sqrt2,sqrt3)` with
  Gram scalars `6 I_2, 4 I_3, 3 I_4`; `Delta_4` and `M_2` share flat 1/4 profile;
  non-membership `p_4 notin Delta(M_2)` remains conditional on
  arXiv:2503.22633v1 Thm 1.4.
* Bounded 4-qubit graph states: 64 graphs, **41 balanced** iff no isolated vertex,
  **18 profile classes = 18 LC orbits**; star and path profiles differ.
* Any balanced matched-spectrum price separation is conditional (`omega>2`);
  none unconditional.

### Coppersmith–Winograd (`cw`)

* `U_d=cw_{d-1}` identification exact; `U_2` bit-flips to canonical W; symmetric
  polynomial support multiplicity 3 per `x0 x_j^2`.
* `U_2`: rank 3, border rank 2; exact 2-term degeneration.
* `U_3` over `Q(i)`: `(M^T)^tensor3 D_{(1,1,1)} = 2 U_3` (permanent D111, all
  +1 coefficients) and exact rank-4 decomposition
  `(1/8) sum_{eps1 eps2 eps3=1} L_eps^tensor3`; slice space has no rank-one.
* General border degeneration `sum eps(e0+eps e_j)^3 - (e0+eps^2 sum e_j)^3
  + (1-q eps)e0^3` has `eps^3` coefficient exactly `U_{q+1}` for q=1..4.
* Balanced d=3: both `U_3,D_3` flat 1/3; exact rank 4 vs 3, border rank 4
  vs 3 and subrank 2 vs 3; asymptotic rank `R~(U_3)` is OPEN in `[3,3.931)`
  (not 4: CHL's square border rank 16 is not a lower bound on the
  asymptotic-rank limit; Alman-Li Thm 1.3); Euclidean price open
  (`H_E(U_3)<=H_E(D_3)+1`).
* Ordinary-sum wire bound: first strict d=25; actual threshold open.
* **Primary-source discrepancy verified (2026-12-23):**
  Landsberg–Michalek arXiv:1504.03732v2 Proposition 7.1 (also Landsberg book
  Prop 5.5.1.1) claims `R(T_{q,CW})=2q+1`; q=2 gives 5, refuted by the explicit
  exact `Q(i)` rank-4 decomposition of `U_3`; Carlini et al. arXiv:1506.03176v2
  Prop 4.4 Waring rank `2q` independently contradicts `2q+1` for every q>=2.

### Stabilizer (`stabilizer`)

* All binary linear codes n=2..5 (5/16/67/374; 6654 cut certificates) satisfy
  `rank_Q=rank_GF2=2^lambda` and flat `2^{-lambda}` spectrum, 0 mismatches.
* Labeled graph cut-rank profiles equal LC orbits for n=2..6 with counts
  `2,5,18,93,760`; n=6 full 32768-graph enumeration gives 760 profiles/760 orbits.
* Symplectic stabilizer-group formula matches cut-rank on all n=3,4 graphs.
* Repetition/even-weight codes share B and `H^{tensor n}` maps even to
  `2^{n-1}` repetition exactly.
* `AME(4,3)` ranks 3/9 flat; `[[5,1,3]]` logical family (16+16 support,
  norm^2 `(1+c^2)/16`) has identical 30-cut perfect flat profile for all six c.
* GF(3) weighted graphs n=2,3 give 3 and 27 graphs with 2 and 5 profiles; n=4
  scan remains a declared gap.
* Cut-collapse is conditional on cited L1/L2; no stabilizer price separation;
  SLOCC invariants parsed but not re-derived.

### Isospectral (`isospectral`)

* Group tables Z8,D4,Q8 verified associative, identity, directly indecomposable;
  support 512 each.
* D4/Q8 match on all 14 cuts in rank/trace/trace^2/flatness/zeros; crossing
  2|2 cut rank 20 non-flat (44 zeros) vs Z8 rank 8 flat -> Z8 vs D4/Q8
  **non-isospectral refutation**; full 64x64 characteristic polynomials were not
  recomputed (qualification).
* Z8 Fourier character identity checked on all 4096 tuples in `Q[z]/(z^4+1)`.
* OA(9,4,3,2) and GF(4) OA(16,4,4,2) profiles flat 1/3/1/9 and 1/4/1/16; gauge
  ranks 9 (d3) and 13 (d4), augmented single-row flip rank 14.
* Twisted Z2xZ2 trivial vs alternating cocycle same B, rank 16, Eq.(21)=256 both
  (no separation; LU open).
* 3-party `M_C4` (Fourier rank 4) vs `M_M2` flat 1/4 isospectral; both split
  and duplicate 4-party extensions fail isospectrality. No unconditional price
  separation on any connected 4-party family.
* Linkages: OA arbitrary-phase construction and Eq.(21)-(22) invariant are
  published primary results (Goyeneche-Zyczkowski arXiv:1404.3586;
  Rather et al. arXiv:2212.06737v2); Eq.(21) values 256 vs 208 (difference
  3/4096 normalized) arithmetic-consistent; formula not re-derived from source.

### Functionals (`functionals`)

* `rank M=2^{n-1}-1`, `ker M=2^{n-1}-n` for n=2..6; reflection `T^2=I`,
  `Fix(T)=rowspace(M)`; committed kernel vectors annihilate M.
* n=3 same-B pair `p=(AB,AC,BC)` vs `q=(2*ABC)` gives identical flat 1/4 rank-4
  profiles; `Mp=Mq`; tensor dims/supports match.
* Reflection defects 0,0,-2,+2/3,+1/4 exact; convex-duality Farkas `ell(f0)=-8`
  with cut coefficients `(-4,5,5)`.
* Cut-integral candidate `2^C`: `8,8,36 -> 36 != 32`; entropy candidate
  `F^3=27/2<27`.
* Four-party EPR product example: local flat 1/2, cut 01|23 ranks 1,4,2.
  `M_2` vs `Delta(4)` same flat 1/4; `M_2` slice dim 4 with even slice ranks.
* `omega>2` equivalence conditional on classical Strassen facts; no new spectral
  point constructed.

### Inverse (`inverse`)

* Exhaustive 65535 nonzero 4-party dim-2 GF(2) tensors: **25** labeled profiles,
  **9** rank-normalised submodularity failures (all only at empty/full boundary),
  **18** power-of-two profiles with **0** log-normalised failures.
* 8-code catalogue: exactly **432** cut rank=2^lambda checks, chain memory costs
  `3,3,2,3,5,8,11,11`; `code6_a` lambda_max 3 but min max-prefix 2 (refutes naive
  identity), path 8 vs star 6.
* `W_3`: cut ranks 2, slice ranks [2,1], determinant `-lambda^2`, tensor rank 3;
  bus cost 2 vs cut bound 1 bit.
* Two-party and bus costs exact; determinacy table 13 rows = 8/3/2
  (determined/not/open). Network cut bound and LP summaries consistent (proofs
  inspected; optima parsed). Submodularity failure is a normalisation artifact
  admitted by the lane.

### CA (`ca`)

* 3248 cuts (8 linear rules; N=2,3 T=1,2 and N=4 T=1 all cuts): rank_Q=rank_GF2
  =2^lambda, flatness and transfer formula 0 mismatches (matches target count).
* 1216 affine/linear profile comparisons; 174 invertible graph codes n=2,3
  pointwise duality; depth-1 output complement all 256 rules N=2..5.
* Port regroup profiles `[2,2,2,2,2,2]` common, mixed leg cuts 3/2/1.
* Rule-150 periodicity: N=5 (d=3, 1022 cuts) and N=7 (d=7, 16382 cuts) all cuts
  matched, tensors distinct.
* Field witnesses reproduced: Rule110 cone T=2 ranks GF2 4 / Q 5; Rule22 ring
  N=4 T=2 ranks 8/9; both non-flat.
* Frobenius N=4 k=1 parity decoupling and blocks equal N=2; reversible rules
  `{15,51,85,170,204,240}` and lambda = #split pairs; n=2/3 lambda classes
  14/413 (12+2, 314+99); minimal depth exhaustive 256 rules depths 1..6 gives
  N=5,T=1 1 vs 2 and N=7,T=1 1 vs 6.
* **Honest negative O3:** no CA pair with matched complete spectra and differing
  geometric price found; the Rule-150 infinite family is duality-explained.

## 3. Discrepancies, repairs and refutations

`results.json["discrepancies_and_repairs"]` records D1–D6:

* **D1 stale provenance snapshots:** seven merged Wave-1 lane results
  (`balanced`, `ca`, `diagonal`, `functionals`, `inverse`, `isospectral`,
  `stabilizer`) contain **28 stale provenance hashes** versus current HEAD docs /
  Round-16 corrected files. Committed manifests still match committed results
  (`verify_manifests.py` passes), but rerunning a target `run_all` regenerates
  hashes and mutates target-owned files. On clean HEAD,
  `pytest tests/test_round17_*.py` gave **5 failures** (deterministic rerun tests
  in balanced, diagonal, functionals, inverse, isospectral) and 166 passed.
  Modified target files were immediately `git checkout`-restored and never staged.
  Repair: integration must regenerate the five lane outputs/manifests or exclude
  volatile doc hashes from results provenance.
* **D2 balanced notes formula:** wrong displayed A_3 5-term formula; core
  certificate correct, rank-5 claim valid.
* **D3 stale correction line refs:** foundations claim 11/15 refer to
  pre-integration line numbers; all 27 corrections verified applied in HEAD.
* **D4 conditionality wording:** functionals claims 02/04/07/09 cite OpenAI axioms
  in source/evidence; add explicit unrefereed-source qualification in assumptions.
* **D5 source verifiability:** 41/49 source claims underdetermined from worktree.
  LM15 Prop 7.1 was verified via primary web retrieval and refuted by our exact
  `Q(i)` certificate; source-lane ledger omits arXiv:1504.03732, arXiv:1506.03176,
  arXiv:2503.22633, arXiv:1404.3586 (coverage gaps recorded).
* **D6 honest negative (Wave-1 scope; superseded at post-remediation integration):**
  no Wave-1 lane alone established an unconditional `B(T)=B(S) => P_X(T)=P_X(S)`
  geometric-price separation. The later remediation lanes `round17_geoexist` and
  `round17_uncond` establish the finite-metric GP1-GP8 separation for `D_2/U_2`
  (`P_theta` values `3/2` vs `(3/2)log2 3-1`, exact gap `(1/2)log2(32/27)>0`);
  that new central result is audited independently in `round17_audit2`. Balanced,
  four-party, source-`P_E`, CA and stabilizer price separations remain open.

No target Wave-1 claim was refuted by the fresh audit; `refuted` ledger count is
0. The only mathematical refutation is the external source claim
`rank(T_{q,CW})=2q+1` at q=2, which confirms the `cw` lane's CW15.

## 4. No-substitution / simplest established-mathematics audit

24 entries (`results.json["no_substitution_audit"]`). Summary:

* Most central Wave-1 outputs reduce to prior/elementary/definitional facts:
  `U_d=cw_{d-1}` (prior CW90/CGLV/Alman–Li); `B(D_d)=B(U_d)` 2-line Gram;
  `D_d~Y_d` diagonal scaling; GL price invariance definitional; Conjecture F
  classical convex-geometry ingredients; cut-incidence rank-nullity; binary-code
  flat spectrum (Round-16); graph cut-rank = log2 Schmidt rank + LC orbits
  (Bouchet/BFG/Hein–Eisert–Briegel); OA/Eq.(21) published primary results;
  network/MPS/communication baselines standard; CA additive theorem Round-16 and
  duality explains isospectral pairs.
* No finite catalogue, engineered singleton, definitional consequence or
  verification volume is presented as an unconditional central geometric-price
  discovery.
* Genuine positive/falsifying outputs: exact LM15 Prop 7.1 refutation at q=2;
  self-contained A_3 rank-5 proof (with notes formula error); 3-to-4 isospectral
  obstruction; Rule-150 infinite analytic isospectral family; honest negative
  records for d=3, actual threshold, CA/stabilizer/isospectral price separation.
* Open conditional/negative record preserved: Wave-1 alone had no unconditional
  separating geometric price and no constructed spectral point (remediation
  lanes add the declared finite-metric `P_theta` pair; audited in
  `round17_audit2`), and no `omega>2` or `8/3` contact claim is made.

## 5. Primary sources and versions used in this audit

* Landsberg–Michałek, *Abelian Tensors*, arXiv:1504.03732v2 (submitted
  2015-04-14, revised 2016-09-06; to appear JMPA), Prop. 7.1:
  `R(T_{q,CW})=2q+1`, `R(\tilde T_{q,CW})=2q+3`;
  URL https://arxiv.org/abs/1504.03732 (verified 2026-12-23).
* Carlini–Catalisano–Chiantini–Geramita–Woo, arXiv:1506.03176v2, Prop. 4.4
  (with `a=1,b=2,n=q` gives Waring rank `2q` of
  `x_0(x_1^2+...+x_q^2)`); URL https://arxiv.org/abs/1506.03176.
* Rather et al., arXiv:2212.06737v2 (PRL 128, 080507 (2022)), Theorems 1–2 and
  Eq.(19)–(22) (degree-4 LU invariant polynomial); URL
  https://arxiv.org/abs/2212.06737v2.
* OpenAI Euclidean revised PDF (community rev. Dec 10 2026) Theorem 1.1/5.3 and
  ordinary-sum bound; treated as unverified preprint throughout, exact URL in
  `sources/round17_sources.md`.
* All other source URLs/versions/theorem numbers are those recorded in
  `sources/round17_sources.md` / `sources/round17_claims.tsv` (snapshot
  2026-12-23).

## 6. Open risks and limitations

1. Unverified OpenAI preprint chain keeps all Euclidean price claims conditional.
2. Full 64x64 characteristic polynomials for order-8 group tensors were not
   recomputed (rank/trace/trace^2/flatness/zeros matched on all 14 cuts).
3. 5-qubit SLOCC invariants, Eq.(21) formula derivation and several source-lane
   metadata claims are parsed/arithmetic-checked, not independently re-derived.
4. Stale provenance snapshots in seven merged lanes cause 5 target deterministic
   rerun test failures on clean HEAD until integration refreshes them.
5. Actual threshold `{2,...,25}`, d=3 balanced price, non-cut/general-tensor
   spectral points, wrapped-ring minimal depth, GF(3) n=4 rigidity, Rule-150
   ratio unboundedness and the central `B(T)=B(S) => P_X(T)=P_X(S)` question
   remain open.
6. Source priority claims are search-bounded, not impossibility proofs.

## 7. Reproduction

```bash
python3 -m experiments.round17_adv.run_all
python3 -m pytest -q tests/test_round17_adv.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic canonical `data/results.json` and `manifest.json`
with results SHA-256/bytes and own-source SHA-256 hashes.
