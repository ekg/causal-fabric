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
| `round18_heterodox2` | 13/13 pass | 22 entries | 14 confirmed, 6 qualified, 1 refuted (R18COMP-18 OA balance), 1 open |
| `round18_heterodox3` | 12/12 pass | 33 entries | 18 confirmed, 8 qualified, 4 reframed, 3 refuted |
| `round18_heterodox4` | 12/12 pass | 17 claims | post-audit remediation verified; historical residual findings preserved |
| `round18_manuscript_audit` | 17/17 pass | 20 entries | 10 confirmed, 10 qualified; 17 discrepancies |
| `round18_source_novelty` | 15/15 pass | 17 verdicts | 12 version/theorem clashes, bounded provenance |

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

- Round-18 lanes: 27 lanes under `experiments/round18_*` with deterministic
  `run_all.py`, results, manifests, notes, claims, tests and independent
  audits.
- Final `bash tools/reproduce.sh --quick` after Round-18 integration is
  recorded in the commit message and `STATUS.md` (tests, Lean 65 jobs,
  manifests, claims counts). All manifests including `round18_hashes` are
  verified by `tools/verify_manifests.py`.
- Claims ledger: see `claims.tsv`; every promoted claim declares field,
  hypotheses, exact certificates or cited dependencies, and audit status.
