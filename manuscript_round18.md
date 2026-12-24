# Round-18 manuscript: exact single-copy subrank, invisible algebraic structure, and cellular-spacetime separations

## Abstract

We report independently audited results from six Round-18 campaigns on
tensor geometry and cellular spacetime information invisible to complete
labeled bipartitions. We prove `Q(T_pauli)=2` over C/Q by several independent
slice-compression/rank-one routes, re-prove `Q(M_2)=2` and verify its
literature status, classify internal-algebra invariants for four-party
group-basis tensors, establish exact bilateral-spectrum blindness and no-gos
for natural monotones, and prove extensive cellular-spacetime cost
separations for cyclic Rule-150 inverse pairs and nonlinear local processes
within declared resource models. All proofs are paired with exact
arithmetic certificates, adversarial audits and explicit open problems.

## 1. The Pauli single-copy theorem

Let `T_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2}|a,b,a+b,a+b>` on four
parties of dimension 4. Its flattening profile is `[4,4,16,4,16,4,4]` and
its slice space across `(0,1)|(2,3)` is rationally equivalent to
`M_2(C)⊗I_2`: explicit integer matrices `Q_0,Q_1` satisfy
`Q_0^T S_c Q_1 = 2(X_c⊗I_2)` with determinants ±4 (respectively an
equivalent normal form `K W_i=T_i K` with `det K=4` and
`P^{-1}M_aP=I_2⊗ρ_a`). The rank spectrum of the slice space is `{0,2,4}`;
there is no rank-one or rank-three element and `det W=(a^2-b^2-c^2+d^2)^2`.
For any `<3>_4<=T_pauli`, compression of the first two legs to dimension 3
forces rank `3` maps and yields either a rank-one slice compression
contradiction (via the 2x2 orthogonality lemma / rank-one-factor
collinearity) or an exhaustive reduced `Q(i)` affine-coset contradiction
(72 configurations, all-invertible singleton cosets) / GF(3) 1600-class
rank-three compression no-go. Together with the coordinate box
`<2>_4<=T_pauli` (`[0,1],[0,2],[0,3],[0,3]`) this proves `Q(T_pauli)=2`.
The naive inference “each individual slice singular implies the span is
singular” and literal raw-basis equality with `M_2⊗I_2` are recorded as
refuted; the four independent proofs and the reconciliation audit agree.
The proposed `Q(T_omega)<=N/2` proof for general even group order is not
established (the forward reduction lemma is refuted by an exact
`Mat_2⊗Mat_2` counterexample), and all conditional consequences are labelled
accordingly.

## 2. Exact `Q(M_2)=2`, rank seven and omega

For the 3-party 2x2 matrix multiplication tensor `M_2=T_2(C_3)` (local
dims 4), the `A`-slice block identity `rank S(c)=2 rank([[c0,c2],[c1,c3]])`
gives rank spectrum `{0,2,4}` and no rank-one slice; a rank-one
factorization/two-cover contradiction rules out `<3>_3<=M_2`, while
`<2>_3<=M_2` is explicit. Hence `Q(M_2)=2` over any field. This was
independently audited and prior-art checked: CLVW20 Proposition 15 already
implies it, so novelty is explicitly refuted; the KMZ20 geometric-rank bound
gives `Q(M_2)<=Q_bar(M_2)=GR(M_2)=ceil(3m^2/4)=3`, and `Q=2<3=Q_bar`.
`R(M_2)=R_bar(M_2)=7` over C/Q (exact Strassen 7-term identity and
Landsberg/Alder-Strassen lower bound). Asymptotically `Q~(M_2)=4` and
`R~(M_2)=2^omega`, hence a universal spectral point separates
`Delta_4=<4>_3` from `M_2` iff `omega>2`; GP1-GP7 finite-metric price
separation is equivalent via the committed 3-party realization theorem.
Single-copy invariants already separate the pair unconditionally
(`Q(Delta_4)=4>2=Q(M_2)`, `R(Delta_4)=4<7=R(M_2)`), while party padding and
GP1-GP7 geometry do not decouple the spectral question from `omega>2`.

## 3. Coherent extraction and the quadratic subrank bound

For `T_trivial,T_pauli` tensor powers local dimension `N=4^n`, the least
diagonal-subrank witness exceeding `(9/2^{4/3})^n` is
`r_n=min{r: 16^n r^3>729^n}` = `4,13,46,163,582,2076,7415,26483`.
At n=2, duplicate-output contraction gives `Q(T_pauli^⊗2)<=Q(M_4)<=12<13`,
so target 13 is impossible for Pauli; `T_trivial^⊗2` remains in `[6,16]`.
A self-contained quadratic bound
`Q(b,a,c)<=((a+1)bc)/(b+c)` (with `Q(M_2)=2`, `Q(M_3)=6`, `Q(M_4)=9`)
rules out all Pauli targets at n=1..5 (`<=2,9,35,135,527`; n=6 open
`2079 vs 2076`) and T_trivial at n=1 (`D-1` obstruction); T_trivial n>=2
remains open. Exact boxes `<2>_4`, `<6>_4`, `<4>_4<=T(G_3)`,
`<16>_4<=T_trivial^⊗3`, `<12>_4<=T_pauli^⊗3` and exact non-tightness of
`T(G_m)` are certified. The proposed `Q(T_omega)<=N/2` theorem and its
finite-witness obstruction are open after audit; no coherent asymptotic
advantage over the tri-colored rate is proved or refuted.

## 4. Algebraic separation, moment polytopes and spectral no-gos

For a finite abelian group `G` of order `d` and cocycle `alpha`, the 4-party
tensor `T_{G,alpha}=sum alpha(a,b)|a,b,ab,(ab)^{-1}>` is balanced, concise,
connected, with complete labelled profile `[d,d,d^2,d,d^2,d,d]`, rank =
border rank = asymptotic rank `d^2`. For abelian `G`, the partial-transpose
rank of `rho_01` is `d·d_alg^2` (`d_alg` the Wedderburn block size; e.g. 4
vs16 for `C^4` vs `M_2`), giving 11 matched-profile non-LU/non-GL pairs;
single-copy internal-algebra ranks differ (`4 vs7`, `8 vs14`, `16 vs28`),
while all cut spectra, tensor rank and asymptotic rank coincide, so no
matroid-algebra asymptotic restriction or spectral-point separation is
obtained. The gauge-correct orbit-closure object `M(T)=closure B(GL·T)` and
`Delta_T=pi(M(T))` satisfy: `M(T)=M(S)` iff all continuous orbit-suprema
agree; `B` is only `G_U`-invariant; for n=3 `B < CVZ vector < M/Delta`
(e.g. `Delta_4/M_2` has identical flat `[4,4,4]` and all CVZ quantum values
4, while the p4 certificate lies in `Delta(Delta_4)` not `Delta(M_2)`,
conditional on `arXiv:2503.22633v1` Theorem 1.4); the noncommutative cocycle
family yields a conditional parallel separation invisible to `B`/CVZ.
Slice-algebra, polynomial-identity (`s_2,s_4`), rank-product Hölder,
evaluation-matroid, sheaf-incidence and duality candidates fail at least
one spectral axiom or are non-monotone; `maxrank` and `ncrank` are
restriction-monotone, normalized and additive but fail multiplicativity
(`(1,1)->2`), and separate the new matched all-cuts-flat pair `T_sk`
(`maxrank 2`) vs `S_prime` (`maxrank 3`) with identical reduced Gram
charpolys. `Q~` and `R~` are explicitly not spectral points (rectangular
factorization `M_2=<2,1,1>⊗<1,2,1>⊗<1,1,2>` with `Q~=1` factors and
`Q~(M_2)=4`). No new universal spectral point or unconditional balanced
price separator is constructed.

## 5. Cellular-spacetime separations and exact bridges

On the periodic ring `Z_n`, for `n>=4`, `3∤n`, `P_n=1+S+S^{-1}` is a unit
in `GF(2)[S]/(S^n-1)` with `Q_n=P_n^{-1}=D_k(S^3)`,
`supp(Q_n)={e:e mod 3 in {0,n mod 3}}`, `rho(P_n)=1`,
`rho(Q_n)=floor((n-1)/2)`, `P_n!=Q_n` for `n>=5` (`P_4=Q_4`). The graph
codes satisfy `C_{P_n}^\perp=C_{Q_n}`, so `lambda` equality is pointwise and
the complete labeled boundary spectra `B(T_{P_n})=B(T_{Q_n})` agree (flat
spectra, exact Gram/charpoly certificates, exhaustive n=5/7 cuts). For
non-identity maps, exact intrinsic minima are `A_min=rho(P)`, one-layer
radius `rho(P)`, `Omega_min=n(2rho(P)+1)` (identity `T_1` has empty
presentation `A_min=Omega_min=0`), with dependency-cone lower bounds for all
deterministic layered (linear or nonlinear) maps. Distinct pairs begin at
`n>=5` where causal area, one-layer radius, range-capped depth and
communication volume diverge (`1 vs floor((n-1)/2)` and
`3n vs n(2floor((n-1)/2)+1)`). `round18_ca_nonlinear` adds a transducer
memory theorem `q_min(p)=2^{max(0,b)-a}` for linear local rules (Rule-150
pair: `4` vs `2^{2floor((n-1)/2)}`), exact nonlinear 3-state counterexamples
(rules 1=NOR,127=NAND,128=AND,254=OR), `S_4=AGL(2,2)` affine collapse for
2-block partitioned layers, and bounded closure/depth pins. `round18_ca_bridge`
defines Model K and proves all-Boolean dependence-radius bounds
`delta<=sum R_s`, `W_R_min=2N(delta+1)`, additive bridge formulas and the
all-`m` Rule-150 `N=2^m` family (`D_1 1 vs N/2-1`, `W_R_min 4N vs N^2`).
Audits refuted the general reversible-linear no-separation claim
(`N=8` masks 131/109 give matched spectra and `D_1=1 vs3`,
`W_R_min=32 vs64`) and narrowed the exact zero-gap statement to permutation
shifts `S^s`; layout analysis records that the standard radius coordinate is
layout-dependent, leaving cyclic-layout-minimized support radii
(`1 vs floor((n-1)/3)`) and declared weighted/capped costs as the robust
separation statements. No static-spectrum-to-causal-complexity bridge or
geometric-price separator is claimed.

## 6. Proof and audit status

All claims carry field/ring declarations, quantifiers, assumptions, exact
caps and statuses in `claims.tsv`; targeted independent audits are
`round18_wave1_audit`, `round18_wave2_audit`, `round18_wave3_audit`,
`round18_q2_audit`, `round18_mm_audit`, `round18_ca_bridge_audit`,
`round18_coherent_audit`, and the standing heterodox lanes
`round18_heterodox{,2,3}`. Refuted historical claims (e.g. the GF(4) OA
bug, `Q(M_2)=2` novelty, the global reversible-linear no-separation claim,
naive Pauli proof inferences, the coherent construction forward lemma) are
preserved as refuted/qualified records together with their corrected
statements. Open problems (exact coherent `Q~`, `omega>2`, `R~(U_3)>3`,
exotic spectral points, general CA fibers, exact `F~` multiplicativity/
additivity and source `P_E`) remain open; no priority is claimed.
