# Round-18 research report: irreducible tensor and cellular-spacetime structure invisible to bipartite information

Goal id `my0rmxio-n1hkoc`; base after Round-17 Wave-9 `a660db8`. This report
records only results surviving the independent campaign audits at the state
of the Round-18 integration. Full machine-readable ledgers are in
`claims.tsv`, per-lane `claims.tsv`/`data/results.json`/`manifest.json`, and
`experiments/round18_*`.

## 1. Executive summary

Round 18 ran six parallel campaigns (coherent extraction, algebraic
separation, new tensor geometry/monotones, cellular spacetime, matrix
multiplication/omega, and standing heterodox audit) with independent audits
of every research wave. Key verified advances:

1. **Exact Pauli single-copy subrank `Q(T_pauli)=2` over C/Q.** Four
   independent lanes (`round18_q2_proof`, `round18_q2_adv`,
   `round18_geometry_compression`, `round18_coherent_construction`) and the
   reconciling audit `round18_q2_audit` (10 checks, 14 claims: 10 confirmed,
   4 qualified, 2 overclaims refuted, 3 open) establish `Q(T_pauli)=2`,
   upgrading the committed `[2,3]`; the proposed compression proof's naive
   singular-span inference and raw-basis equality were recorded as refuted,
   and the theorem is closed by repaired exact arguments. `Q(T_trivial)=2`
   remains imported from R17K4-08.
2. **Exact `Q(M_2)=2` re-proved and audited.** `round18_mm_connection`
   proves the slice block identity `rank S(c)=2 rank([[c0,c2],[c1,c3]])` and a
   two-cover contradiction ruling out `<3>_3<=M_2`; `round18_mm_audit`
   (24 checks, 15 confirmed/6 qualified/1 refuted novelty) confirms the
   proof/value and CLVW20 Proposition 15/Hexagon prior art, refuting novelty
   of `Q(M_2)=2`. `R(M_2)=border rank Rbar=7` over C/Q and exact
   `Q~(M_2)=4`, `R~(M_2)=2^omega` are recorded with dependencies. The
   phenomena `Q(Delta_4)=4>2=Q(M_2)`, `R(Delta_4)=4<7=R(M_2)` separate
   unconditionally at single-copy level while spectral/GP1-GP7 separation
   remains equivalent to `omega>2`.
3. **Coherent extraction frontier made precise, with false route refuted.**
   `round18_coherent_obstruction` gives exact witness targets
   `4,13,46,163,582,2076,7415,26483` (least `r` with `16^n r^3 > 729^n`)
   and proves target 13 impossible at n=2 for `T_pauli^2` via
   `Q(T_pauli^2)<=12<13`. `round18_coherent_algebra` supplies a self-contained
   quadratic subrank bound `Q(b,a,c)<=(a+1)bc/(b+c)` (confirmed by wave2 audit
   modulo a Zariski generic-basis lemma, unrefereed Hexagon origin) giving
   `Q(M_2)=2`, `Q(M_3)=6`, `Q(M_4)=9` and Pauli obstructions at n=1..5
   (n=6 open: 2079 vs 2076). Later `round18_coherent_n6` proves the new
   crossing-cut Sylvester bound `2r^2-r<=N^2`, giving `T_trivial` upper
   bounds `3,11,45,181,724,2896,11585,46341` for n=1..8: targets 13 and 46
   at n=2,3 are now also impossible (`Q(T_trivial^2)<=11<13`,
   `Q(T_trivial^3)<=45<46`), while n=4..8 remain open. `round18_coherent_group_algebra`
   adds the Fourier/character bound `Q(T_trivial^{⊗n})<=4^n-2` (char != 2);
   `round18_coherent_n2_exact` proves `[6,15]`/`[6,9]` brackets and diagonal
   output-slice no-gos; `round18_mm_rank_sandwich` sharpens `Q(M_5)` to
   `[12,14]`. The wave1-coherent construction's Theorem 1 forward lemma was
   refuted by an exact `Mat_2⊗Mat_2` counterexample, and its proposed
   `Q(T_omega)<=N/2` is explicitly OPEN; all dependent upper bounds were
   removed from promoted claims by post-audit remediation. No coherent
   improvement over the monomial rate is proved or refuted; `Q~` remains in
   `[9/2^{4/3},4]`.
4. **Algebraic separation classifications and obstructions.**
   `round18_algebraic_sep` classifies four-party group-basis tensors
   `T_{G,alpha}=sum alpha(a,b)|a,b,ab,(ab)^{-1}>` (all balanced, concise,
   connected, complete live profile `[d,d,d^2,d,d^2,d,d]`, rank=border
   rank=asymptotic rank `d^2`); proves partial-transpose rank formula
   `d·d_alg^2` across abelian groups and 11 matched-profile non-LU/non-GL
   pairs; records single-copy internal-algebra rank gaps (4 vs7, 8 vs14,
   16 vs28) but zero measured cost in cut spectra, rank and asymptotic rank,
   and no constructed spectral/geometric separator. `round18_gauge_reformulation`
   and `round18_moment_spectral` establish the gauge/orbit-supremum theorem
   for `M(T)=closure B(GL·T)` and `Delta_T=pi(M(T))`, the strict hierarchy
   `B < CVZ vector < M/Delta` for selected n=3 pairs, an exact p4 certificate
   (conditional on `arXiv:2503.22633v1`), the noncommutative cocycle family
   analog, and the equivalence/reduction framing of the remaining questions.
5. **New tensor geometry invariants and exact no-gos.**
   `round18_geometry_monotones` supplies an exact slice-algebra catalogue,
   Amitsur-Levitzki/`s_2,s_4` polynomial identities, a Kronecker slice-closed
   tensor-power theorem, and a no-go package (every tested invariant fails
   monotonicity/multiplicativity/additivity/normalization; no new spectral
   point). A heterodox3/wave2 audit found and the coordinator fixed a GF(4)
   multiplication bug affecting OA tensors: corrected `OA_plus/OA_minus`
   have profile `[4,16,16,4,16,4,4]`, PT rank16, slice algebra `Mat_4`; the
   corrected isospectral family is `{T_trivial,T_pauli,T_alt}` with
   `{OA_plus,OA_minus}` a separate matched pair. `round18_spectral_frontier`
   gives class-K blindness, a spectral-pinning lemma, a Hölder rigidity
   no-go for cut-rank products, refutations of `Q~`/`R~` as spectral points,
   exact 2x2x2 invariant obstructions and a declared-pair ledger.
   `round18_operator_matroids` introduces exact restriction-monotone,
   normalized, additive _non-multiplicative_ slice invariants `maxrank` and
   `ncrank`, separates the matched all-cuts-flat pair `T_sk` (`maxrank 2`) vs
   `S_prime` (`maxrank 3`) with identical reduced Gram charpolys, and records
   minrank/rank-locus/sheaf/duality no-gos. `round18_geometry_compression`
   gives the Pauli slice normal form/rank spectrum `{0,2,4}` and rank-three
   compression no-go, exact GF(3) local classification and non-monotonicity
   of minrank; its OA-balance claim was corrected (both OA tensors are
   balanced, `4I_4` singleton Grams).
6. **Cellular-spacetime extensive separation and exact causal bridge.**
   `round18_ca_spacetime` proves for all `n>=4, 3∤n` the cyclic Rule-150
   inverse `Q_n=P_n^{-1}`, matched complete labeled boundary spectra and
   exact intrinsic costs (`A_min=rho(P)`, one-layer radius, `Omega_min`) with
   identity edge (`Omega_min(T_1)=0`) and n=4 degeneracy (`P_4=Q_4`)
   corrected; distinct matched pairs start at `n>=5`, where causal area,
   range-capped depth and communication ratios diverge (e.g. area
   `1 vs floor((n-1)/2)`). `round18_ca_nonlinear` extends the dependency-cone
   bridge to all Boolean nonlinear layers (for non-identity maps), gives an
   exponential streaming-memory separation `q_min(P_n)=4` vs
   `q_min(Q_n)=2^{2 floor((n-1)/2)}` for linear local rules, exact nonlinear
   state counterexamples (rules 1,127,128,254 -> 3 states, names corrected),
   `S_4=AGL(2,2)` affine collapse for 2-block partitioned layers, bounded
   closure no-gos, and nonlinear depth pins. `round18_ca_bridge` gives Model
   K, all-Boolean dependence-radius theorem `delta<=sum R_s`,
   `W_R_min=2N(delta+1)`, additive bridge formulas, all-`m` Rule-150 `N=2^m`
   separation, circulant censuses, transducers and composition algebra; the
   ca-bridge audit refuted the earlier general reversible-linear
   no-separation claim (N=8 Rule-150 masks 131/109 have matched spectra and
   `D_1=1 vs3`, `W_R_min=32 vs64`), narrowed it to permutation shifts, and
   recorded/fixed other scope/hypothesis discrepancies. Independent
   heterodox3/layout analysis notes that the standard radius coordinate is
   layout-dependent; only cyclic-layout-minimized support radii
   (`1 vs floor((n-1)/3)`) and weighted/capped costs give layout-robust
   separations; no static-to-causal bridge through `B` is claimed.
7. **Heterodox and adversarial findings.** `round18_heterodox` records the
   gauge mismatch (`B` is LU/G_U-invariant while prices are GL-invariant),
   the `P_theta` rescaling of one CVZ point, the rigidity of abstract
   Minkowski-additive prices (A1,A2,A5,TB+HL/A6 force `W_2`), the rank-4-vs-16
   PT invariant as LU-only, and the load-bearing openness of `omega>2`.
   `round18_heterodox2/3` confirm `Q(T_pauli)=Q(M_2)=2`, resolve the `Q(M_2)`
   literature conflict, find the GF(4) OA bug, critique CA layout/gauge and
   definitional content, and redirect toward moment polytopes/asymptotic
   restriction. `round18_algebraic_restriction` refutes the sibling balanced
   1-uniform rigidity lemma by exact GHZ_3/GHZ_4 nonunitary invertible
   stabilizers, repairs matched-pair non-GL/incomparability via the
   slice-space determinant GL invariant plus full-rank singleton rigidity,
   and records the exact determinant factor-pattern ledger. No priority or
   completed-theory claim is made.
8. **Wave-4/5/6 additions.** `round18_moment_asymptotic` proves the
   determination hierarchy, nonadditivity of orbit-suprema (`W_3` joint
   `27/4<8`), flat-majorisation-minimum / Schur-concave maximisation on all-cuts-flat profiles (direction corrected), and the exact PT/
   rank ledger; `round18_algebraic_asymptotic` proves exact
   `Q~(A_{G,alpha})=|G|`, `R~(A_{G,alpha})=sum n_i^omega`, and the
   asymptotic criterion `<d>_3 <~ A` reverse iff `omega=2` or all blocks size
   1; `round18_mm_decouple` gives the Wedderburn reduction and Alt3 template (`Q~(Alt_3)=3` prior via GZ25 Lemma 2.5; separator iff `R~(Alt_3)>3`);
   `round18_spectral_exotic2` and `round18_spectral_monotones2` provide
   exact Koszul/commutator/111 data and rank-vector/support-only/full-partition
   no-gos with no new spectral point; `round18_ca_general` proves cyclic
   unit duality `tau(p)=rev(p^{-1})`, layout-minimized radii
   `rho_circ(P_n)=1` vs `floor((n-1)/3)`, shared-layout no-go and repeated-
   execution collapse; `round18_ca_analytic` supplies the intrinsic
   `Aff(Z_n)` cost calculus, s-window inverse theorem, range-0/1
   classification, uncertainty relation, and non-subadditivity certificates;
   `round18_source_novelty`/`round18_manuscript_audit`/`round18_heterodox4`
   audit primary sources, certificates, counts and stale artifacts.

## 2. Independent audit ledger

| Audit lane | Checks | Target claims/entries | Verdict summary |
|---|---:|---|---|
| `round18_wave1_audit` | 36/36 pass | 89 claims | 68 confirmed, 20 qualified, 0 refuted, 1 open |
| `round18_wave2_audit` | 19/19 pass | 41 components | 24 confirmed, 14 qualified, 3 refuted, 0 open |
| `round18_wave3_audit` | 17/17 pass | 65 entries | 34 confirmed, 22 qualified, 5 refuted, 4 open |
| `round18_q2_audit` | 10/10 pass | 14 claims | 10 confirmed, 4 qualified, 2 overclaims refuted, 3 open |
| `round18_mm_audit` | 24/24 pass | 22 verdicts | 15 confirmed, 6 qualified, 1 novelty refuted |
| `round18_ca_bridge_audit` | 41/41 pass | 23 claims | 14 confirmed, 8 qualified, 1 refuted |
| `round18_coherent_audit` | 14/14 pass | 26 entries | 16 confirmed, 8 qualified, 1 refuted, 1 open |
| `round18_heterodox` | 22/22 pass | 23 verdicts | 13 confirmed, 7 qualified, 2 reframed, 1 counterexample, 0 target refuted |
| `round18_heterodox2` | 13/13 pass | 22 entries | 10 confirmed, 1 confirmed_with_counterexample, 4 qualified, 4 reframed, 1 outdated, 2 refuted (raw ledger) |
| `round18_heterodox3` | 12/12 pass | 33 entries | 18 confirmed, 8 qualified, 4 reframed, 3 refuted |
| `round18_heterodox4` | 12/12 pass | 17 claims | post-audit remediation verified; historical residual findings preserved |
| `round18_manuscript_audit` | 17/17 pass | 20 entries | 10 confirmed, 10 qualified; 17 discrepancies |
| `round18_source_novelty` | 15/15 pass | 17 verdicts | 12 version/theorem clashes, bounded provenance |
| `round18_source_novelty2` | 14/14 pass | 30 sources | 21 novelty verdicts, 16 version/authorship clashes; reconciliation pass |
| `round18_heterodox5` | 16 checks | wave-9/10 residual scan | 15 discrepancies; Kron indexing bug and stale counts found; historical ledger preserved |
| `round18_heterodox6` | 14/14 pass | 18 claims | 13 confirmed, 5 qualified, 5 refuted, 1 open; balanced-rigidity/Alt3/CA scope audit |
| `round18_heterodox7` | 14/14 pass | 16 claims | 12 confirmed, 3 qualified, 4 refuted, 1 open; order-8/OA3/data-integrity corrections |
| `round18_reconciliation_audit` | 19/19 pass | integrated ledger | 44 discrepancy entries; dynamic claim/manuscript/manifest reconciliation |
| `round18_manuscript_audit` | 17/17 pass | 20 statements/30 refs | 17-entry discrepancy ledger; active checks refreshed |
| `round18_heterodox8` | 11/11 pass | six wave-17 lanes | 18 verdicts (11 confirmed/5 qualified/1 refuted/1 open); D01-D08 historical findings; remediation verified |
| `round18_heterodox9` | 11/11 pass | final integrated state | 16 verdicts (13 confirmed/2 qualified/0 refuted/1 open); 6 discrepancies (0 medium/2 low/4 informational); no blocker or required mathematical fix; D01 editorial/D03 snapshot-token repaired |

All audit discrepancies were reconciled in target lanes or preserved as
historical refuted/qualified verdicts; post-audit target corrections include
the OA GF(4) fix (`geometry_monotones`, `operator_matroids`), CA identity
edges and n=4/n>=5 wording (`ca_spacetime`, `ca_nonlinear`, `ca_bridge`),
coherent-construction Theorem 1/2 honesty, and moment/spectral wording.

## 3. Open frontiers preserved

- Exact coherent `Q~(T_trivial), Q~(T_pauli)` in `[9/2^{4/3},4]`, equality
  of the two values, and whether coherent maps beat the monomial rate; exact
  `Q(T_pauli^⊗n)` at n>=6 and `Q(T_trivial^⊗n)` at n>=4 (targets n=2,3 are
  now obstructed by the crossing bound).
- `omega>2`; exact `R~(U_3)>3`; exact `Q~` of OA±/twisted/K4-adjacent
  families; F~ multiplicativity/additivity and spectral status outside T_lq;
  exotic universal spectral points and moment-polytope determination of all
  spectral points; `M(T_trivial)=M(T_pauli)`, `M(OA_plus)=M(OA_minus)`,
  `M(Y_3)=M(U_3)`, `M(Delta_4)=M(M_2)` (conditional iff `omega>2`).
- General-N fibers/rigidity in CA, layout-invariant intrinsic costs (s-window
  and general-unit classifications, composition tradeoffs, nonlinear beyond
  finite caps), and any geometric-price separator for a balanced matched-B
  pair.
- Source Euclidean `P_E` thresholds/value d=2..24; general higher-dimensional
  tensor geometry; priority/novelty of all constructions remains bounded.

## 4. Reproduction and verification (Round-18 integration snapshot)

- Round-18 lanes: 86 lanes under `experiments/round18_*` with deterministic
  `run_all.py`, results, manifests, notes, claims, tests and independent
  audits.
- Final `bash tools/reproduce.sh --quick` after Round-18 integration is
  recorded in the commit message and `STATUS.md` (tests, Lean 65 jobs,
  manifests, claims counts). All manifests including `round18_hashes` are
  verified by `tools/verify_manifests.py`.
- Claims ledger: see `claims.tsv`; every promoted claim declares field,
  hypotheses, exact certificates or cited dependencies, and audit status.

## 5. Extended wave ledger (post-rejection sustained research)

After the initial six campaigns, the sustained research program continued through
independent research and adversarial-audit waves. All promoted entries below
have exact certificates under `experiments/round18_*`, are registered in
`tools/build_claims.py`/`tools/reproduce.sh`, and are reconciled with the
manuscript (`manuscript_round18.md`) and the claim ledger.

- **Coherent frontier.** `round18_coherent_n6` proved the crossing-cut Sylvester
  bound `2r^2-r<=N^2` (`r_max(1..8)=3,11,45,181,724,2896,11585,46341`) and
  ruled out `T_trivial` targets 13 and 46 (`Q(T_trivial^2)<=11`,
  `Q(T_trivial^3)<=45`). `round18_coherent_group_algebra` proved
  `Q(T_trivial^{x n})<=4^n-2` (char !=2) and the contraction no-go
  `lim Q(M_{2^n})^{1/n}=4`. `round18_coherent_n2_exact` and
  `round18_coherent_frontier2` added `[6,15]`/`[6,9]` brackets, diagonal-slice
  and total-diagonal-incidence no-gos (`d+d'<=N+r` notes), and the
  exponent-2 box bound `3(r-1)<=N-1` (`r<=floor((N+2)/3)`, exact N=16 box
  maximum 6; monomial target obstruction at n=9). `round18_coherent_structured`
  proved sharp sqrt(N) bounds on three structured families with tight witnesses,
  and `round18_coherent_asymptotic3` pinned the monomial rate
  `lim T(m)^{1/m}=3/2^{2/3}`, hence `theta^2=c=9/2^{4/3}`, and showed `c` is
  exactly the monomial rate, with best certified finite rate `2^{4/3}<c`.
  `round18_coherent_target_n4` added slice-dimension/Fourier/character-rowspace
  obstructions and reduced `Q(T(F_2^3))` to `[4,5]`; open targets remain
  `T_trivial n=4` (target 163 in `[36,181]`) and `T_pauli n=6` (target 2076
  in `[216,2079]`).

- **Matrix multiplication and algebra tensors.** `round18_mm_rank_sandwich`
  proved `Q(M_5) in [12,14]`, 61/64 exact rectangular formats,
  `17<=R(M_3)<=23`, `31<=R(M_4)<=48`, and the rest of the rank/border ledger.
  `round18_mm_frontier2` verified 23-term `M_3` and rational 48-triad `M_4`
  decompositions, exact Koszul lower bounds `Rbar(M_n)>=2n^2-n`, and all-64
  rectangular/squared caps. `round18_mm_higher` proved the Koszul cap closed
  form `2n^2-2` (even n)/`2n^4/(n^2+1)` (odd n), exact `Q(M_{2,2,5})=4`,
  `Q(M_{2,2,6})=4`, `Q(M_{2,3,5})=5`, `Q(M_{2,3,6})=6`, `Q(M_{2,4,5})=6`, and
  quadratic asymptotic = gauge identity. `round18_mm_asymptotic2` proved exact
  `Q~(A_{G,alpha})=|G|`, `R~(A)=sum n_i^omega`, `Qbar=GR=sum ceil(3n_i^2/4)`,
  strict chains, and order-16 matched triple; it also corrected that the
  order-8 chain `Delta_8/C^4+M_2/M_2^{oplus2}` is NOT a matched-profile triple
  in the Wedderburn basis (`C^4+M_2` singleton spectrum `{1/12 x4,1/6 x4}`).
  `round18_mm_border3` proved exact `Q(M_{3,4,4})=8` (closing the last
  rectangular window), the infinite family `Q(M_{m,3,m})=2m` for `m>=3`, and
  the sharp `m=2` exception `Q(M_{2,3,2})=3<4`; `round18_algebraic_asymptotic_sep`
  proved 13/15 single-copy incomparabilities, 11 all-n determinant-factor
  separations, and 17 directed degeneration obstructions. `round18_group_cocycle2`
  proved the exact PT rank formula `rank(rho_{01}^{T_1})=sum d_i^4` for every
  finite group and unit-modulus cocycle (14 records over orders 6,8,12,16) and
  a twisted Frobenius determinant identity.

- **Operator algebra, spectral points and moment dynamics.**
  `round18_operator_algebra3` proved All-n factor-degree separation for 11/13
  matched pairs (including `F_2^4 k1` vs `k2`), dual slice-space `maxrank`
  separating `m0/m1`, and the absolute GL^4 invariant
  `R=det(flattening_{01|23})/I^4` separating `OA_plus/OA_minus`.
  `round18_operator_dual4` further separated `C_4` vs `F_2^2 trivial`
  (`I=0 vs 192`), proved dual slice determinants distinguish `m0/m1`, exact
  single-cut dual no-go for `C_4/V_4`, dual `maxrank=d` at d=8,9,16, and full
  candidate axiom refutations (no new universal spectral point).
  `round18_spectral_monotones2`/`round18_monotone_frontier4` proved rank-vector
  classification no-gos (4- and 7-cut), support-only/slice-rank/Koszul no-gos,
  and exact slice-rank non-multiplicativity. `round18_spectral_exotic2` supplied
  exact Koszul/commutator/111 data and recorded the corrected `kron_tensor`
  indexing fix (`K1(W3^2)=12`; old `phi_K=3` witness invalid).
  `round18_moment_asymptotic` proved the determination hierarchy,
  orbit-supremum nonadditivity (`W_3` joint `27/4<8`), and the corrected
  flat-majorisation-minimum/Schur-concave theorem (flat is the majorisation
  minimum, entropy maximum). `round18_spectral_moment3` added the torus
  two-corner no-go and the rational purity-sum separator `-3/2>-5/3` on
  `D_2/W_3`; `round18_spectral_support2` added exact support/orbit evaluations
  and a rational diagonal filter `diag(1,2,4,8)` separating `m0/m1`; no new
  universal spectral point is constructed.

- **Cellular-spacetime realization costs.** `round18_ca_general` proved unit
  duality `tau(p)=rev(p^{-1})`, exhaustive n<=7 spectral matching, layout
  invariants `rho_circ`, shared-layout gap 0/1, repeated-execution Frobenius
  collapse. `round18_ca_analytic` supplied the intrinsic `Aff(Z_n)` cost
  calculus, s-window inverse theorem (HSMR2019 Theorem 1 prior for the inverse
  formula; contribution is the intrinsic-cost/Myhill-Nerode proof), range-0/1
  classification, and uncertainty/non-subadditivity certificates.
  `round18_ca_intrinsic2` refined `R_circ` vs `R_tw`, the dilation functor,
  exact uncertainty minima (`ceil(n/2)` fails at n=6,9,15,18), and composition
  negatives. `round18_ca_process2` proved the generalized `(2h+1)`-ball family
  `B_h` with exact layout cost vector `rho^circ h vs k`, support `2h+1 vs
  2k+1`, streaming memory `2^{2h} vs 2^{2k}`, shared-layout no-go and
  non-subadditivity witnesses. `round18_ca_memory3` proved the delay
  monotonicity/Myhill-Nerode theorem, extreme-permutive nonlinear theorem,
  exact all-256 ECA distribution `{1:6,2:22,3:88,4:140}`, and nonlinear power
  pairs. `round18_ca_nonlinear3` proved the left-permutive composition law
  `q_min(f^m)=q_min(f)^m`, two-offset theorem, one-sided dilation asymmetry
  `(4/3)^u`, and exhaustive 65,536-rule window classification.
  `round18_ca_2d` proved the 2D dependency-cone bridge, `V_cone`/product-rule
  communication minimum, transfer algebra, and corrected its draft quadratic
  `Omega` claim (axis split is cheaper). `round18_ca_multirule` proved all-n
  order recurrence, exact word metric `D1(S^sP^j)=j+min(s,n-s)`, duality word
  gap, good-decimation classification up to n<=44, and intrinsic cost chains.

- **Wave-13 -- Wave-16 tensor, operator and CA refinements.**
  `round18_coherent_trivial_n2`/`round18_coherent_rank_methods`/`round18_coherent_witness4`
  supplied exact finite brackets, exponent-2 monomial and character-rowspace
  obstructions, exact witness re-certification and honest finite-rate cap
  thresholds; `round18_tensor_subrank5` proved `Q(m0)=Q(m1)=Q(OA±)=3`,
  `Q(T_sk)=Q(U3)=2`, `Q(Y3)=3`, `R=Rbar=5` for `T_sk=Alt3`,
  `R=Rbar=20` for `D4/Q8` with `Q in {6,7}`, `R/Rbar in [4,6]` for `S_prime`
  and tensor-square Koszul border lower `>=14`; `round18_orbit_separator`
  proved the exact 1PS-limit oracle, conditional 3-party polytope
  determination (`M(Y3)=M(U3)=M(S_prime)`, `M(T_sk)!=M(S_prime)`, rational
  separators `Lambda_w(T_sk)=-1` vs `1/3`, `1/6` vs `0` on `Delta4/M2`) and
  corrected the 2-qubit vertex counts; `round18_operatorsystems` proved
  `stab_dim(W)` separations (10/4, 6/5, 8/11), dual identity, determinant
  factor patterns, Amitsur-Levitzki certificates, matroid non-invariance and
  normalized `Y3/U3` matching; `round18_group_restriction` proved exact
  `I_d`, `R_d` (`3^8` D4/Q8 ratio), rank-pencil histograms and all-n
  equal-copy torsion formulas; `round18_ca_composition4` proved exact word
  metric composition/defect laws, unbounded linear `R_circ/R_tw`
  subadditivity defects, disjoint twist/orbit layouts, `rho_m`/`Omega_m`
  defect bounds and 2D product composition laws.

- **Adversarial, source and reconciliation audits.** `round18_heterodox4`
  verified post-rejection remediation and preserved residual stale findings;
  `round18_heterodox5` caught the `spectral_exotic2` Kron indexing bug and
  stale root counts; `round18_heterodox6` confirmed the balanced-rigidity
  refutation, supersessions and intrinsic scope; `round18_heterodox7` refuted
  the order-8 matched-triple sentence, corrected the OA3 unit-I claim, and
  audited wave-9/10 lanes. `round18_source_novelty` and `round18_source_novelty2`
  recorded exact sources/DOIs/theorem labels, the CLVW20 `Q(M_2)<=2` prior,
  `Q~(Alt_3)=3` prior (GZ25 Lemma 2.5), the unrefereed Hexagon caveat, the
  Bremner–Bickis–Soltanifar citation correction, and 16 version/authorship
  clashes. `round18_manuscript_audit` and `round18_reconciliation_audit`
  audited proofs, certificates, bibliography, counts and manifests; their
  active checks were refreshed to the post-remediation state while preserving
  historical discrepancy ledgers. `round18_heterodox3`/`heterodox2` preserved
  the GF(4) OA bug, CA layout critique and PT LU-only distinctions. No priority
  or completed-theory claim is made.

- **Wave-17 exact windows, group/operator no-gos, coherent bounds and nonlinear transducer laws.**
  `round18_mm_windows6` tabulates all 216 rectangular formats `[1..6]^3`
  (105 exact, 111 open), keeps `Q(M_{3,3,5}) in [6,7]` with an equality-profile
  proof and scoped `C(15,7)=6435` single-row/column ansatz no-go, keeps
  `Q(M_5) in [12,14]`, and records rank-47 `F_2` as non-transferable search
  provenance. `round18_coherent_bounds5` proves the output-slice dependency
  support bound `|supp lambda|<=2(N-r)` and its method no-go `r<=N`, plus
  monomial-one-sided-character lemma `2r<=2^t+N/2^t` capping the `N=8` family
  at `r=4`, and re-certifies exact boxes including `<5>_4<=T_trivial^2`.
  `round18_group_restriction3` extends the 27-record catalogue through `d=16`
  with exact `I_d`, proves `LP` cocycle-blindness and cycle formulas, the rank
  spectrum/minrank theorem, and the `A_m` family separating `64/67` pairs
  (all 13 same-block) with all `67/67` all-n equal-copy separations.
  `round18_spectral_no_go3` proves four-party cocycle-blind grids
  (`1296x3`, `16x2`), gives ambient-box sandwich certificates
  (`1516/4096`, `976/4096` blind), reproduces `D_2/W_3`, and gives exact
  axiom failures for `maxrank/ncrank`, dual maxrank, `stab_dim`, slice
  determinants, `I_4`, `R_d`, `LP`. `round18_ca_nonlinear4` proves the
  all-width suffix-profile theorem, symmetric path-count and Fibonacci
  attainment law `2F_{W+3}`, threshold formula
  `C(W,theta-2)+C(W,theta-1)+C(W,theta)`, and class-A `q_min=W+1` with
  strict submultiplicativity. `round18_ca_higherdim` proves the all-`d`
  dependency-cone bridge `V_cone=prod_i(2Sigma_i+1)`, exact fixed-layout
  layered minimum `Omega_min=N(2sum rho_i+k)` for product masks, strict
  box-versus-axis communication inequality, tensor-product transfer algebra
  and automorphism equivariance, dimension-independent matched labeled
  spectra via `C_P^perp=C_{(P^T)^{-1}}` (65,534 cuts at N=8; sampled N=20/80),
  `Vol_aut>=|supp|`, `Theta(N)` vs `Theta(N^{1/d})` separation, and
  Frobenius Aut no-go. All finite caps and open frontiers preserved.

## 6. Final open frontiers

Exact coherent `Q~(T_trivial/T_pauli)` in `[9/2^{4/3},4]`, coherent rate and
finite targets `T_trivial n=4` (163) / `T_pauli n=6` (2076); `omega>2` and
exact `R~(U_3)>3`; exact `Q(M_5)`, `Q(M_{3,3,5})`, `Q(M_m)` m>=5, exact
`R(M_3/4)` and rectangular asymptotic values; exotic universal spectral points
and `M(T_trivial)=M(T_pauli)`, `M(OA_plus)=M(OA_minus)`, `M(Y_3)=M(U_3)`;
general layout-free CA costs, 3D/higher-dimensional CA, nonlinear matched
pairs beyond declared caps, and source Euclidean `P_E`/Conjecture F extensions.
