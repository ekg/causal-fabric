# Round 17 — Beyond bipartite information

Goal id `my00tti9-z7em1j` (Round-16 checkpoint `a8c74b1`; Round-17
scaffolding `88b3067`). This round tests whether the complete labeled
bipartition singular-value spectral profile `B(T)` of a tensor determines its
geometric tensor prices, constructs exact separation or determination results,
attacks the local-filtering loophole via balanced/intrinsic/filtered-region
formulations (recording where it persists), and extends tensor geometry with
cellular-automaton spacetime as an exact laboratory. Labels: **proved**, **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**. Exact arithmetic is
used for all central claims; floating point appears only as labelled support.

## 1. Short answer

**The universal determination question is answered negatively
unconditionally within the declared finite-metric geometric-price axiom class
GP1–GP8: the explicit `B`-matched pair `D_2=|000>+√2|111>` and
`U_2=|011>+|101>+|110>` is separated both by the uniform CVZ quantum
functional (`F_theta(D_2)=2 > F_theta(U_2)=(27/4)^{1/3}`) and by an explicitly
constructed CVZ-induced admissible geometric price `P_theta` on the finite
unit-equilateral 3-point metric (`P_theta(D_2)=3/2`,
`P_theta(U_2)=(3/2)log_2 3−1`, exact gap
`(1/2)log_2(32/27)>0`). The specific source Euclidean spectral-flat price
`P_E` of the unverified preprint is not computed at `d=2,3` (its `d≥25`
separation remains conditional), and no balanced or connected four-party
geometric-price separator is proved. In detail:**

0. **Unconditional central counterexample and determination results**
   (`round17_uncond`, `round17_geoexist`): `D_2=|000>+√2|111>` and
   `U_2=W=|011>+|101>+|110>` have identical one-party Grams `diag(1,2)`,
   normalized spectra `{1/3,2/3}`, characteristic polynomial `x²−x+2/9` on
   all three labeled cuts, hence `B(D_2)=B(U_2)`; `D_2` is locally
   `GL`-equivalent to `GHZ_3` and has tensor rank 2, while W has rank 3, so
   they lie in distinct `GL` orbits. For uniform `θ`, the CVZ quantum
   functional gives `F_theta(D_2)=2` (balanced GHZ entropy bound) and
   `F_theta(U_2)=h(1/3)=log_2 3−2/3=(27/4)^{1/3}<2` (support-functional
   sandwich and W-class moment polytope `x_i≤x_j+x_k`, `Σx_i≤1`), exact log
   entropy log gap `1−h(1/3)=5/3−log_2 3=(1/3)log_2(32/27)>0`
   (price gap `(1/2)log_2(32/27)>0`). Normalizing the CVZ integration over
   a 3-point star metric gives an admissible geometric price `P_theta`
   satisfying all declared GP1–GP8 axioms (wire distances, trivial slots,
   placement factorization, tensor powers, ordinary-sum, transport and
   Euclidean mean-width refinement) on every 3-point metric; on the unit
   equilateral triangle `L=3/2`, `P_theta(D_2)=3/2`,
   `P_theta(U_2)=(3/2)log_2 3−1`, same positive gap. Thus the universal
   statement "`B(T)=B(S)` implies equal price for every admissible geometric
   price/placement/geometry" is **refuted unconditionally within GP1–GP8**.
   The gap is extensive under tensor powers: `B(D_2^{\otimes t})=B(U_2^{\otimes t})`
   and `P_theta(D_2^{\otimes t})-P_theta(U_2^{\otimes t}) = t(1/2)log_2(32/27)>0`
   for every `t>=1` (GP5 multiplicativity); this is extensive scaling inside the
   finite-metric class, not balanced/intrinsic elimination of local filtering.
   We also prove: `F^{1/e}` normalization fails direct-sum additivity except
   under an extra power identity (exact free-semiring countermodels); CVZ
   satisfies it; every 2-party spectral point is matrix rank; Euclidean
   3-point realization requires perimeter identity `Σ delta_F(pairs)=2`;
   every 3-point metric is a star metric; the 4-point 3-leg star is not
   Euclidean-planar; normalized 3-qubit B-fibers are LU/GL-equivalent or in
   the mixed GHZ/W dichotomy; and `F_theta` separates `D_d/U_d` for every
   `d≥2, d≠3` (`4d^3−27(d−1)^2=(d−3)^2(4d−3)`). CVZ quantum functionals are
   constant on balanced tripartite tensors, so balanced `Y_3/U_3`,
   `Δ_4/M_2`, and `D_4/Q_8` remain blind to these prices; the source
   Euclidean `P_E` at `d=2,3` and actual threshold below 25 remain open.
   **All-dimensional Conjecture F (`round17_higherdim`):** under A1,A2,A5,
   universal planar triangle bound TB, and HL (or A6, which implies HL),
   every translation-invariant Minkowski-additive functional on compact convex
   bodies in `R^n` (`n≥2`) equals normalized mean width `W_2`; the proof uses
   signed-support representation, cosine and Funk injectivity on even
   measures, hyperplane moments and the planar F1–F6 theorem. The tetrahedral
   cuboctahedron non-zonotope fact remains only an obstruction to the direct
   segment-decomposition proof route.
   **Spectral-point realization and conditional balanced separators
   (`round17_realize`):** for any universal spectral point `F` on 3 parties and
   pair `{a,b}`, `e_ab=log2 F(iota_ab Delta_ab(2)) in [0,1]` satisfies
   `F(iota_ab M)=rank(M)^{e_ab}` and the `e_ab` form a pseudometric with
   `e_ab+e_bc>=1`. Conversely every 3-party spectral point yields an
   admissible GP1–GP7 finite-metric geometric price on `X={0,1,2}` with
   `d_ab=e_ab`, full-set price `log2 F(T)`, and pair prices rank; GP8
   Euclidean mean-width holds iff `e_01+e_02+e_12=2`. Consequently existence
   of a GP1–GP7 finite-metric price separator for two 3-party tensors is
   equivalent to existence of a separating universal spectral point, and a
   balanced matched-`B` GP1–GP7 separator for `Delta_4/M_2` exists iff
   `omega>2` (using `Q~(M_2)=4`, `R~(M_2)=2^omega`; `omega>2` is open).
   Conditional on the open hypothesis `omega>2`, a GP1–GP7 balanced separator
   also exists for `Y_3/U_3` (via `R~(cw_2)=3 => omega=2`, corrected
   asymptotic-rank scope `R~(U_3) in [3,3.931)`, not 4). These are GP1–GP7
   finite-metric results; optional GP8 and source `P_E` remain open.
   **Direct OpenAI proof audit and new research lanes (`round17_openai`,
   `round17_spectral`, `round17_regular`, `round17_fourparty`):** the original
   OpenAI PDFs/LaTeX/Lean docs were fetched and hashed directly. Source
   Theorem 1.1 constructs an existential, non-canonical Euclidean assignment
   `H` (subnet/Tychonoff choices), not a unique canonical spectral point
   `P_E`; the flat law is conditional on unverified Theorem 1.2/auxiliary
   Theorems 4.1/6.1; `d=2` values are bounded in `[1,2]` (border closure meets
   target 2) and `d=3` bounds straddle 3; `d≥25` is only the conditional
   ordinary-sum wire-bound threshold (exact `g(d)` certificate, actual
   threshold open in 2..24). Source-ledger metadata corrections recorded.
   Every CVZ quantum functional is constant on balanced tripartite tensors;
   SDW Theorem I.1 identifies Strassen upper support functionals with the
   quantum simplex over C, and edge rigidity forces any balanced separator to
   satisfy `gamma_i(F)<1` for all `i`; diagonal-pair separation criterion is
   `Q~(T)<d or R~(T)>d` (Δ4/M2 iff `ω>2`, Δ3/U3 iff `R~(U3)>3`).
   `M^∞` is compact, determines regularized quantum values, has complete
   bipartite classification (`rank`), and strictly enlarges `M`; naive
   regularization transfer is refuted. `D4/Q8` four-party group tensors are
   exactly LU-equivalent over `Q(√2,i)` (explicit unitary map on all 512
   entries), resolving their LU status and ruling out rank/price separation
   there; the OA/AME(4,4) phase pair has exact rank/border 16 and uniform
   quantum-functional value 20/7 bits; additive-CA quantum functionals are
   determined by the labeled profile, and Rule-150 at N=5 separates minimal
   radius-one depths 1 vs 2 on matched complete spectra (causal depth only,
   no static-to-causal bridge). **Connected balanced n-party rank separation
   (`round17_fourparty`):** for every `n=m+3≥4`, let
   `T1_m=M2(A1,B,C)⊗Bell(A2,D1)⊗...⊗Bell(A_{m+1},D_m)` and
   `T2_m=Delta_4⊗same Bells`, grouping `A=A1⊗...⊗A_{m+1}`. Both are balanced,
   concise, connected, all labeled cuts flat and matched, with exact
   `R(T2_m)=4·2^m=2^{n-1}` and `R(T1_m)∈[2^{n-1}+1,2^n]` by a row-space
   rank-one obstruction; they are restriction-incomparable, GL/LU-inequivalent,
   and blind to all laminar quantum functionals on `T_lq` (both lie in
   `T_lq`). The construction is a controlled shared-party Bell lift of the
   3-party `M2/Δ4` seed (`A` splits into seed+Bell subsystems); it gives no
   geometric-price separation, and the geometric-price local-filtering
   loophole remains open.
1. **Round 16 completed and corrected** (`round17_foundations`,
   `round16-corrections`): every step of the proposed Conjecture F proof is
   verified and the theorem is proved for the stated abstract
   Minkowski-additive price class: translation invariance (A1), Minkowski
   additivity (A2), segment law (A5), and universal triangle bound (TB) force
   `f=W_2` on all planar triangles/polygons; adding A3 Hausdorff continuity or
   A6 monotonicity extends the equality to all planar compact convex bodies,
   and `round17_higherdim` extends the result to every dimension `n≥2` under
   HL/A6 using cosine/Funk injectivity on even measures.
   The `d=25` overclaim is corrected everywhere: `d^3>27(d-1)^2` is only the
   sufficient ordinary-sum wire-bound certificate inequality (first integer
   `d=25`, certified range `d≥25`), not the actual tensor-price separation
   threshold; the actual threshold remains open in `2≤d≤24`, including `d=3`.
   The entropy statement is corrected: `U_2` has normalized squared spectrum
   `(1/3,2/3)`, entropy `log_2 3−2/3≈0.918295834<1=H(Y_2)`, and
   `4d^3−27(d-1)^2=(d-3)^2(4d-3)` proves `H(Y_d)>H(U_d)` for all `d≥2` except
   equality at `d=3`. The functional classification now states exact
   hypotheses: signed-Radon representation follows under A1,A2,A5 plus A6
   monotonicity (or sup-norm Lipschitz on the support-function span); bare
   A3 Hausdorff continuity alone is explicitly a proof gap, and the converse
   yields A1,A2,A3,A4,A5+(HL) with A6 iff `μ≥0`.
2. **Literal full-spectrum separation, conditionally affirmative:**
   for `U_d=Σ_{j=1}^{d-1}(|0,j,j>+|j,0,j>+|j,j,0>)` and
   `D_d=√(d-1)|000>+√2Σ_{j=1}^{d-1}|jjj>`, all `d≥2` have identical one-party
   Grams `diag(d-1,2,…,2)`, hence identical complete labeled bipartition
   profiles `B(D_d)=B(U_d)` (three-party pure tensors: all cuts are single-party
   vs rest). `D_d=(diag(√(d-1),√2,…,√2)⊗I⊗I)Y_d` over `C`/`R`, so `D_d` and
   `Y_d` are locally `GL`-equivalent and every restriction-monotone price obeys
   `P(D_d)=P(Y_d)` unconditionally. In the conditional Euclidean framework
   (`round16` Thm 1.1 + ordinary-sum bound), `H_E(D_d)=H_E(Y_d)=(3/2)log_2 d`
   and `H_E(U_d)≤(1/2)log_2(27(d-1)^2)`, giving strict separation for all
   `d≥25` (sufficient inequality threshold). `U_d` is **not** locally
   GL-equivalent to `Y_d` for any `d≥2` (slice-space rank-one-line
   obstruction), so the separation is not a trivial identity. This resolves the
   *literal* question relative to the cited Euclidean framework (and the
   uniform CVZ quantum functional already separates `D_d` from `U_d` for every
   `d≠3`, with exact threshold `d=2` via `4d^3−27(d−1)^2=(d−3)^2(4d−3)`),
   though the `P_E` price below 25 uses the local-filtering loophole: ordinary
   Schmidt spectra are `LU`-invariant only, while prices are `GL`-invariant.
3. **Eliminate the local-filtering loophole — balanced representatives:**
   at `d=3`, `Y_3` (equivalently `D_3=√2Y_3`) and `U_3=cw_2` are both balanced
   (`ρ_i=I_3/3`) and have identical complete labeled bipartition spectra
   `(1/3,1/3,1/3)`, yet differ unconditionally in exact tensor rank
   (`R_C(Y_3)=3`, `R_C(U_3)=4` via an explicit `Q(i)` 4-term decomposition and
   a self-contained slice-space rank-one-span lower bound). Border rank
   (`3` vs `4`; U3 upper by explicit degeneration, lower bound cited from
   Bläser–Lysikov/Landsberg–Ottaviani) and single-copy subrank (`3` vs `2`, per
   CW10) carry the declared dependencies in the CW ledger. Asymptotic rank is
   NOT a certified separator: `R~(U_3)` is open in `[3,3.931)` (flattening
   lower 3; Alman-Li CCC 2026 Thm 1.3 upper; CHL square border rank 16 is not
   a lower bound on the asymptotic-rank limit), and open `R~(U_3)=3` implies
   `ω=2`; the earlier `R~=4` claim is corrected. Thus a balanced
   intrinsic **Level I structural separation** exists without local filtering;
   singleton support/quantum functionals, entropies and flattening ranks all
   agree. No balanced geometric-price separation is proved: at `d=3`,
   `H_E(Y_3)=(3/2)log_2 3` while `H_E(U_3)∈[1, (3/2)log_2 3+1]` is open;
   `Δ_3,U_3,A_3` give a three-qutrit balanced matched-spectrum family with
   ranks `3, 4≤R(U_3)≤6, 5` and equal quantum functionals `3`.
4. **Complete locally filtered regions and asymptotic data:**
   `M(T)=closure{B((A_1⊗…⊗A_n)T):A_i∈GL(V_i)}` generalizes the moment/entanglement
   polytope; single-party projection is the prior moment polytope (CVZ quantum
   functionals are already `sup_{GL}Σθ_iH`). For balanced four-qutrit
   `B(U_4)=B(M_2)` yet `M(U_4)≠M(M_2)` via an exact certified witness
   `p_4∈Δ(U_4)\Δ(M_2)` (conditional on a 2025 GIT/pencil/minrank preprint);
   a spectral point separates `(U_4,M_2)` iff `ω>2` (since `Q̃(M_2)=4`,
   `R̃(M_2)=2^ω`, all quantum functionals equal 4), and `U_4≲M_2` while
   `Δ(U_3)`/`Δ(M_2)` differ. No unconditional geometric price separator is
   established.
5. **Connected four-or-more-party isospectral families:** the group tensors
   `T_G=Σ_{abcd=e}|abcd>` for `G=D_4` and `G=Q_8` (order 8) are genuinely
   connected four-party tensors with identical complete labeled spectra on all
   14 cuts (1|3 and aligned 2|2 cuts flat `1/8` rank 8; crossing cut
   `{0,2}|{1,3}` non-flat rank 20), no product padding. An `OA/AME(4,4)` phase
   pair `T_+`/`T_-` has all cuts maximally mixed and identical spectra but a
   degree-4 LU invariant taking exact values `256` vs `208` (normalized
   `1/256` vs `13/4096`), proving non-LU and restriction-incomparability; a
   twisted group-basis family has spectra independent of unit phases. A
   1-uniform restriction rigidity lemma is proved; naive abelian-vs-nonabelian
   rank separation is refuted (`Z_8` vs `D_4/Q_8` not isospectral). No geometric
   price separation is proved for these families.
6. **Stabilizer/graph-state/matroid cut-collapse:** for every binary
   linear-code (hence qubit stabilizer/CSS) tensor `T_C`, nonzero spectra are
   flat with log-rank equal to the labeled binary-matroid connectivity
   `λ_M(A)=r(A)+r(A^c)−k`, and `B(T_C)` determines `λ_M` on all cuts.
   A **qubit stabilizer cut-collapse theorem** is proved: `B(T)=B(S)` iff
   local-Clifford equivalent (=> local-unitary equivalent => equal tensor rank,
   border rank, flattening ranks, orbit closures, restriction relations and
   network realization costs). Exhaustive `n≤6` graph-state certification
   (46,032 labeled graphs) finds profile class = LC orbit with 0 exceptions
   (`B`-class counts `2,5,18,93,760`; connected LC classes up to iso
   `1,1,2,4,11`). Code/matroid non-identifiability does not lift: repetition and
   even-weight codes have identical `B` (λ≡1) yet `H^{⊗n}T_even=2^{n-1}T_rep`
   is local-unitary. Perfect/AME/holographic tensors have constant `B`
   (`λ(A)=min(|A|,n−|A|)`) and restriction between perfect tensors forces
   invertible local maps; `B` does not determine LU orbit on perfect tensors
   (conditional on a 2025 `AME(5,2)` classification) and does not separate
   them by geometric price in this lane. Bounded GF(3) `n=2,3` profiles
   determine `SL(2,3)^n` orbits; `n=4` open.
7. **Functionals and determination/impossibility theory:** the cut-incidence
   matrix `M` has rank `2^{n-1}−1` and kernel dimension `2^{n-1}−n`
   (`1,4,11,26` for `n=3..6`); the reflection operator fixes `L_C` of dimension
   `2^{n-1}−1`; shared-label products with the same `B` leave a
   `2^{n-1}−n`-dimensional undetermined additive-price quotient, with explicit
   same-spectrum/different-price witnesses at `n=3`. At `n=3`, the Euclidean
   mean-width cone equals the nonnegative cut cone, triangle-inequality cone
   and planar-realizable triples, strictly inside the positive cut-determined
   cone (exact Farkas witness `f_0=(1,1,10,6)`, `ℓ(f_0)=−8`, `ℓ(c_U)≥0`).
   Log-price/exponentiated spectral-point equivalence requires the direct-sum
   log-sum-exp law; cut-integral (`36≠32`) and entropy-exponential
   (`27/2<27`) candidates are refuted. A strict hierarchy `L0<L1<L2/L3` is
   proved; `B(Δ_4)=B(M_2)` (flat rank 4) yet `R(Δ_4)=4<5≤R(M_2)` and
   `M_2≰Δ_4`; existence of a universal non-cut spectral point on `M_2` is
   conditionally equivalent to `R_asy(M_2)>4` and `ω>2` (open).
8. **Small Coppersmith–Winograd tensor theory:** `U_d=T_{cw,d-1}` exactly
   (`U_2=W`; `U_3` is `Q(i)`-isomorphic to tight `D_{(1,1,1)}`); exact
   `rank_C(U_3)=4` via a `Q(i)` 4-term decomposition and border rank `4`;
   general border rank `R_(U_d)=d+1` (`d≥3`), `R_(U_2)=2`; exact `rank(U_2)=3`;
   bounds `q+2≤rank_C(U_{q+1})≤2q` (open for `q≥3`); asymptotic rank is
   OPEN: `R~(U_3)∈[3,3.931)` (Alman-Li upper; `R~=3` implies `ω=2`) and
   `R~(U_d)∈[d,d+1−δ_d)` for `d≥4` — the CHL/CGLV square border ranks are
   NOT lower bounds on the asymptotic-rank limit (earlier exact-value claim
   corrected);
   asymptotic subrank `Q̃(U_3)=3` exact, `U_2` `(27/4)^{1/3}`, open bounds for
   `d≥4`; singleton support/quantum functionals equal flattening rank `d` at
   vertices and uniform value `3((d-1)/2)^{2/3}`, equal `d` iff `d=3`
   (`4d^3−27(d-1)^2=(d-3)^2(4d-3)`). The Round-16 ordinary-sum comparison is
   exact only as an upper bound; support functional is strict for all `d≠3`
   and equal at `d=3`; the actual Euclidean threshold remains open. The
   published claim `rank(T_{cw,q})=2q+1` (Landsberg–Michałek/Landsberg book)
   is refuted at `q=2` by the exact `U_3` rank-4 decomposition.
9. **Inverse computational geometry and network resources:**
   cut-rank lower bound `rank_{A(S)}(T)≤∏_{e∈δ(S)}D_e` (1,132 exact checks,
   0 violations, 6 tight all trees); exact cut-LP optima for path/star/cycle/
   complete and 6-vertex shapes with self-certified primal/dual solutions;
   exact path/prefix, star/single-party and 4-party double-star/induced-cut
   attainability; geometry ranking is tensor-dependent; bus/broadcast cost
   `⌈log_2 R(T)⌉` and two-party one-way `⌈log_2 rank⌉`;
   `W_3` has `max_A rank_A=2` yet `R(W_3)=3` (cut bound not tight);
   `B(Δ_4)=B(M_2)` but `R(Δ_4)=4<5≤R(M_2)` and bus cost differs; range-depth
   trade-off `τ≥⌈log_q rank_A/(2R)⌉` verified; refuted natural prefix-layout
   identity (`code6_a`: λ_max 3, natural order prefixes `(1,2,2,2,1)` → 2);
   rank-normalized vs log-normalized submodularity differ; determinacy table
   shows `B` determines cut-rank-based path/star/double-star bond dims,
   optimal chain memory and cut-LP bounds, but not exact rank, bus cost or
   restriction order.
10. **Cellular-automaton spacetime laboratory:** every flattening of an
    additive-CA spacetime tensor has flat spectrum determined by the labeled
    matroid connectivity `λ(A)=r(A)+r(A^c)−r(E)=rank_F2 P[J,I^c]+rank_F2 P[J^c,I]`
    (all cuts, 3,248+ checks); affine rules share their linear part's
    spectrum; code duality `λ_{C^⊥}=λ_C` gives infinite matched-spectrum
    families; `B(T_{150,N,T})=B(T_{150,N,d(N)−T})` for all `N` with `3∤N` and
    all `T`, while minimal radius-one CA depth differs `T` vs `d(N)−T`
    (unwrapped regime `N>2(d−T)`, exhaustive 256-rule depth 1..6 certificates)
    — analytic infinite Level I/V separation by realization geometry; Frobenius
    decimation `T_{R,N,2^k}=⊗_aT_{R,m,1}`; frame/depth tradeoff
    `P_90^{(2^k)}=S^{2^k}P_102^{(2^{k+1})}`; reversible ECA Euclidean prices
    conditional; graph-code `λ`-class size ≤2 for `n≤3` with 12 singular-core
    coincidences refuting naive code/dual-pair classification; GF(2)/Q field
    witnesses reproduced (Rule 110 cone T=2 rank 4 vs 5; Rule 22 N=4,T=2 rank
    8 vs 9) with non-flat spectra and party vs leg-cut coarsening. **Honest
    obstruction:** in the additive ring-CA class `B↔λ`, so matched spectra
    force matched cut-collapse prices; no CA pair with matched complete spectra
    and differing geometric price exists in this lane — delivered separations
    are realization-geometry/cost ones only.
11. **Primary-source and priority audit** (`sources/round17_*`): 46 entries,
    49 claims; OpenAI tensor-geometry files byte-identical to Round 16;
    attribution-only PR #100; Toledo sealed audit certifies only the Lean
    formal division-free 9/4 claim (gaps G1–G7, no human proof check; lower
    bound unverified); `U_d=cw_{d-1}` prior; moment polytopes/CVZ quantum
    functionals already `sup_{GL}`; classical convex valuation/difference-body/
    cosine-transform machinery prior; all candidate claims scoped `prior` or
    `partially novel at most`; no broad novelty claim.

   **Wave-3 balanced/spectral/M∞/CA progress and independent audit
   (`round17_balanced_adv`, `round17_spectral_adv2`, `round17_minfty_adv`,
   `round17_ca_level5`, `round17_wave3_audit`):** for matched all-cuts-flat
   pairs, every CVZ lower quantum functional satisfies
   `E_theta=sum_b theta_b log2 r_b` for all theta (crossing included); every
   upper functional equals the same for laminar/noncrossing theta and for
   maximal-rank flat tensors all theta including crossing. The unqualified
   all-theta crossing-upper value formula is **refuted** by the exact U2^4
   crossing witness `E^theta>=5/4>1` (ordered product nonzero, reverse zero;
   CVZ fixed-order product; preserved as R17BALADV-12; repaired R17BALADV-01
   replicated). Constructive class K (lower quantum, cut ranks/gauge,
   groupings, singleton support, laminar T_lq) is blind on matched flat pairs;
   Δ4/M2 separator iff ω>2, Y3/U3 iff R~(U3)>3; the connected T1_m/T2_m family
   obeys `xi(T1_m)/xi(T2_m)=eta_xi(M2)/4^{a_xi}`, so ω=2 implies total
   spectral blindness for all m; OA/AME maximal-rank flat is blind to all
   quantum functionals at all theta; GL/balance boundary has D2/U2 gap 32>27.
   M∞ gains a rank mass bound, exact U_d monotonicity, tensor-power
   non-invariance `M∞(U2^2)=M∞(U4)⊋M∞(U2)`, entropy-point transfer,
   asymptotic monotonicity of every R_theta, single-copy/degeneration
   monotonicity, and an open/conditional asymptotic-restriction reduction.
   CA Level V gains the L5 model, all-N additive spread/wire theorem, causal
   bridge functional B1–B5, exact Rule-150 resource table/ties, B-factorizable
   no-go and bounded circulant N≤7/nonlinear N≤4 censuses. The independent
   Wave-3 audit has 32 checks 0 failures over 46 target claims post-remediation
   (29 replicated, 16 qualified, 1 historical refutation R17BALADV-12; 0
   underdetermined at claim level) and verifies 11 primary sources. No
   unconditional balanced geometric-price separation or new spectral point
   separating the flat pairs is claimed.

   **Wave-4 connected four-party and spectral-exotic research (`round17_fourparty_nonflat`, `round17_spectral_exotic`, `round17_wave4_audit`):**
   the prior twisted order-4 alternating pair is resolved as LU-equivalent
   (`alpha(a,b)=f(a)f(b)f(a+b)` with `f(a)=(-1)^{a1 a2}`; algebra `C^4`,
   correcting the prior `M_2(C)` label); the genuine Pauli cocycle
   `omega=(-1)^{a1 b2}` gives `M_2(C)` and a connected balanced all-cuts-flat
   matched-`B` pair `T_trivial/T_pauli` non-LU/non-GL/restriction-incomparable
   (partial-transpose rank 4 vs16 + 1-uniform rigidity; exact rank=border=16;
   all cuts flat, non-maximal aligned 2|2); the non-flat balanced conjugate
   pair `(1+i,1,1,1+i)` vs `conj(T)` is non-LU/non-GL via `I_33=42±4i`, rank4
   both; exact 16-cocycle enumeration (8 classes, PT split 8/8), rectangle
   balance lemma and bounded Gaussian rectangle/symmetric scans. Rank-only
   universal spectral points are classified for k=3,4 (constraint ranks 3/3,
   21/21); operation candidates (geometric mean/max/min/sum/product/convex/
   inverse) and algebra functionals are refuted; exact intervals `U_2^4=2`,
   `W∈[3·2^{-2/3},2]`; smaller ALP `T_{36,25}` witness `25>22`/`674<1586`;
   declared-pair/QG4 no-go/collapse criteria preserved. Wave-4 audit has 33
   checks 0 failures over 30 claims (20 replicated, 10 qualified, 0 refuted,
   0 underdetermined) plus corrected isospectral note; no unconditional
   balanced geometric-price separation or new spectral point separating
   declared pairs is proved.

   **Wave-5 regularized/interval spectral research (`round17_exotic_regularized`, `round17_interval_subrank`, `round17_wave5_audit`):**
   exact flat evaluation `E_theta=R_theta=M^theta=Σθ_b log2 R_b` for all θ
   (upper laminar) on all-cuts-flat tensors; regularized lower quantum
   `F~_theta` properties, sandwich/no-go for max-rank/slice/asymptotic-slice/
   partition regularizations, rank-pair rigidity, convex/geometric
   interpolation/pointwise/RMS/support-size no-gos, exact S15 entropy bracket
   `17/10<H_AB<9/5<2` with `F_theta(S)<=F~_theta(S)<=4` and `F_theta(S)<4`;
   VZ interval duality `[Q~,R~]`, exact endpoint bounds, box restrictions,
   exact `R~` for Delta3/4, OA±16, twisted16, rect4, T2_m=4·2^m, bounds
   D4/Q8∈[20,512], T1_m∈[4·2^m,2^{ω+m}], exact `Q~` Delta3/4/T1_m/T2_m=2,
   A_trivial=4, OA±/twisted∈[2,4] (invalid 4-refinement rejected), rect=1,
   algebra C4 vs M2 comparison, tensor-power rank multiplicativity,
   endpoint-separator/GP scope and pair-by-pair no-go. Wave-5 audit has 21
   checks 0 failures over 27 claims (11 replicated, 15 qualified, 1 historical
   partially-refuted R17INTV-11 corrected post-audit, 0 refuted/underdetermined);
   documentation/sign/scope fixes D1-D6 applied; no new spectral point or
   unconditional balanced geometric-price separator.

   **Wave-6 endpoint/spectral-status research (`round17_endpoint_exact`, `round17_spectral_status`, `round17_wave6_audit`):**
   exact `R~(D4)=R~(Q8)=20` and `Q~(D4)=Q~(Q8)=4+Q~(K4)∈[6,8]`
   via Wedderburn `phi(T_G)=4+phi(K4)` (`K4` profile `[4,4,16,4,4,4,4]`,
   `R~=16`); OA± exact single-copy `Q=3`, `Q~∈[3,4]`; rectangle `Q=1`,
   `Q~∈[4/3^{3/4},2]` via W4 degeneration, `R~=4`; twisted interval
   sharpened from `[2,4]` to `[sqrt(5),4]` after exact n=2 `<5>_4` box
   counterexample refuted the earlier packing bound `r≤2^n`; GIT polystability
   and K4 box. `F~_theta` axioms: Fekete/power-homogeneity/sandwich proved,
   only multiplicativity/additivity open for k≥4 laminar non-singleton, k=3
   positive; Choi flat-marginal obstruction/full-rank qualifier,
   determinant-bound S/Q certificates, finite-power strictness, construction-
   class verdicts and wide no-gos, declared-pair evaluations. Wave-6 audit has
   14 checks 0 failures over 26 claims (16 replicated, 9 qualified, 1
   historical partially-refuted R17EXACT-06 corrected post-audit, 0
   refuted/underdetermined); n=2 counterexample and documentation/source fixes
   applied. Still no unconditional balanced separator or new spectral point.

   **Wave-7 `F~`-axioms and K4 endpoint research (`round17_ftilde_axioms`, `round17_k4_subrank`, `round17_wave7_audit`):**
   `F~_theta` is Fekete well-defined, monotone, normalized, power-homogeneous,
   supermultiplicative and sandwiched `F_theta<=F~<=M^theta` (and <=F^theta
   laminar), with single-copy `E_theta` product/direct-sum inequalities;
   `F~` superadditivity is retracted (nth-root/sup gives max not sum). Deficit
   formalism `Delta_n` subadditive, `epsilon=inf Delta_n/n`,
   `F~=F^theta iff Delta_n=o(n)`; additive criterion corrected to
   `2^{R(A+B)}` additive, with exact counterexample `<2>_4,<3>_4`; test-class
   `Psi<=F~<=F^theta`, `Psi=F^theta` on `T_theta`, sufficiency of
   `T_theta`-decomposability. `K4=T2(C4)` up to local bit swap (CVZ parties
   vertices), `K4^n=K^(2^n)`, exact `Q~(K4)=4` via VC17 min-cut, `R~=16`;
   exact `Q~(D4)=Q~(Q8)=8`, `R~=20`, intervals `[8,20]`;
   `Q(K4)=2` via slice bound N=2 + box (product-pairing d_B=3 gap recorded),
   `Q(Ttrivial)=2`, `Q(Tpauli)∈[2,3]`, `Q(K^(N))<=N²−N`; boxes/tightness/
   stabilizer/Wedderburn/D4Q8 single-copy in `{6,7}`; OA `Q~∈[3,4]`,
   twisted `Q~∈[sqrt5,4]`, no disjoint endpoints. Wave-7 audit has 14 checks
   0 failures over 30 claims (16 replicated, 10 qualified, 3 historical
   not_established, 1 historical partially_refuted R17FTILDE-03; all corrected
   post-audit, 0 underdetermined); D1-D8 repairs applied. No unconditional
   separator/new spectral point.

   **Wave-8 `F~`-status and OA-subrank research (`round17_ftilde_status`, `round17_oa_subrank`, `round17_wave8_audit`):**
   minimal spectral envelope `F~<=inf_{F>=F_theta}F<=F^theta`, strict
   `epsilon/F<F^theta` witnesses, localization outside `T_lq` and spectrality
   dichotomy; deficit criteria and corrected `2^R` additive criterion; exact
   S/Q catalogues/spectra/entropies and diagonal filter improvement
   `E_theta(S_{1/5}) in [log2 21−8/3,2)`; toy axiom insufficiency; `g_n/n`
   exponential while only `eps_n` double-exponential; declared pairs blind.
   Twisted-square exact `<6>_4` boxes sharpen
   `Q~(T_trivial/T_pauli)∈[sqrt6,4]`; n=2 monomial maxima twisted6/OA9;
   `T_trivial^2=T(G1)^2` and P4 cluster identity; exact Fourier/permutation
   structures; 46-profile hypergraph obstruction; F2-linear quotient no-go;
   tightness/polystability; `T1_m=T2(G_m)` graph tensor min-cut `Q~=2` exact
   with R~ bounds `[4·2^m,2^{ω+m}]`; OA `Q~∈[3,4]`, endpoint ledger no
   separator; secondary `Q~OA=4` refuted. Wave-8 audit: 20 checks 0 failures,
   26 claims 18 replicated/7 qualified/1 historical partially-refuted
   R17FSTAT-10 (rate wording) corrected, 0 not_established/refuted; D1-D7
   data/profile/rate/bracket/typo/citation/wording fixes applied. No new
   universal spectral point or unconditional balanced separator.

   **Wave-9 tri-colored sum-free/Kleinberg research (`round17_tcsf`, `round17_coherent`, `round17_pauli`, `round17_balcon`, `round17_tcsf_audit`, `round17_wave9_audit`):**
   support of `T_trivial/T_pauli` tensor powers is `{(A,B,A+B,A+B)}` in
   `F_2^{2n}`; coordinate boxes are exactly Kleinberg tri-colored sum-free
   families, giving exact displayed-basis asymptotic monomial subrank
   `Q_M~(T_trivial)=Q_M~(T_pauli)=2^{2H_2(1/3)}=9/2^{4/3}=(729/16)^{1/3}=3.571652...`
   and coherent `Q~∈[2^{2H_2(1/3)},4]` (upper 4 from singleton flattening/gauge;
   Kleinberg alone does not imply it), strictly sharpening `[sqrt6,4]`.
   Primary Kleinberg arXiv:1605.08416v1 Def1/2 Thm1/2 Sec3 (with KSS/BCCGNU/
   Pebody cross-checks, preprint-date/padding/threshold caveats) audited.
   Pauli signs gauge away per matched diagonal (party-0 injective-a or D-leg
   distinct-c; repeated-label obstruction), so monomial boxes agree for both
   twists; coherent invariants still separate them (PT rank 4 vs16, C^4 vs
   M_2(C), Fourier 16 vs64). Exact theorem `Q(T)=max_{B_i∈GL} Q_M((×B_i)T)`,
   counterexample `(A^{×3})<2>_3` with `Q_M=1<Q=2`; `Q(T_trivial)=2` imported,
   `Q(T_pauli)∈{2,3}` open; `Q~(P4)=Q~(T(G_1))∈[3/2^{2/3},2]`. Monomial/
   asymptotic-monomial subrank refuted as universal spectral points; no new
   disjoint balanced endpoint, no GP1–GP7 price advance, no separator.
   Wave-9 audit: 31 checks 0 failures over 72 target claims (52 confirmed,
   14 qualified, 6 open, 0 refuted); D1-D12/Q1-Q12 recorded and actionable
   typo/scope/witness/field-semantics fixes applied post-audit, historical
   ledger retained.

## 2. Worked examples

**(a) Conjecture F and the convex-union support identity.** For
`T=conv{0,u,v}`, put `Z=[0,u]+[0,v]+[0,v-u]`. For linear coordinates
`x=u·w,y=v·w`, the support identity
`max(0,x)+max(0,y)+max(0,y-x)=h_{T-T}(w)+y·w` is proved by complete sign case
split; hence `Z=(T-T)+v` up to translation and
`f(T)+f(-T)=f(Z)=|u|+|v|+|v-u|=perimeter(T)`. The triangle bound applied to
`T` and `-T` gives both `≤perimeter/2` and sum `perimeter`, forcing equality
for every triangle. For a convex union `K=A∪B` with segment `D=A∩B`, the
minimum-support identity `h_A+h_B=h_K+h_D` is proved via the segment joining
maximizers; `A+B=K+D` then gives the valuation identity
`f(K)=f(A)+f(B)−f(D)`. Triangulation induction cancels internal diagonals,
and monotonicity gives a perimeter squeeze for arbitrary convex bodies.
The direct `R^3` segment-decomposition extension fails: the tetrahedron
difference body is a cuboctahedron with non-centrally-symmetric triangular
facets, not a zonotope; however `round17_higherdim` proves the all-dimensional
theorem `f=W_2` for all `n≥2` by a cosine/Funk-injectivity argument under
HL/A6, so the higher-dimensional classification is no longer open.

**(b) From `D_d/U_d` to balanced `d=3`.** `D_d` and `U_d` have identical
one-party Gram matrices `diag(d-1,2,…,2)` (normalized by `3(d-1)`); since
three-party pure cuts are single-party marginals, `B(D_d)=B(U_d)`. Local
diagonal scaling with cube roots maps `Y_d` to `D_d`, so `P(D_d)=P(Y_d)` for
any restriction-monotone price; `U_d` is not GL-equivalent to `Y_d`. At `d=3`
the diagonal spectra become uniform `(1/3,1/3,1/3)` and both `Y_3` and `U_3`
are balanced. `R(Y_3)=3`; `R(U_3)≥4` because the slice space
`span{M_0,M_1,M_2}` has no nonzero rank-one matrix (any rank-3 decomposition
would span it by three rank-one matrices), while a explicit 4-term `Q(i)`
decomposition gives `R(U_3)=4`. Thus balanced identical complete bipartition
spectra with different tensor rank exist at local dimension 3.

## 3. Strongest results vs. honest limitations and sustained failure

- **Genuinely new/proved results (within declared hypotheses/conditionals):**
  Conjecture F abstract characterization and full proof audit; explicit
  all-dimensional Conjecture F theorem (`f=W_2` for every `n≥2` under
  A1,A2,A5,TB+HL/A6); 3-party spectral-point realization theorem and exact
  GP1–GP7 separation equivalence, with conditional balanced Δ4/M2 iff ω>2
  and Y3/U3 under ω>2; `D_d/U_d` full-profile equality plus GL-equivalence and
  conditional Euclidean separation for `d≥25`; balanced `d=3` structural separation and
  `Δ_3/U_3/A_3` matched family; balanced no-go for 3 qubits; filtered-region
  witness `M(U_4)≠M(M_2)` and conditional `ω>2` equivalence; four-party
  connected `D_4/Q_8` and OA/AME isospectral families with exact LU invariant;
  qubit stabilizer cut-collapse theorem and exhaustive `n≤6` LC/profile
  certification; cut-incidence determination dichotomy (`rank 2^{n-1}−1`,
  `ker dim 2^{n-1}−n`) and n=3 convex duality/Farkas witness; exact `U_3`
  rank/border rank 4 and `cw` bounds/refutation of a published rank formula;
  network cut-LP/tree/star attainability and isospectral resource separation
  `Δ_4/M_2`; connected balanced all-n≥4 matched-B rank family (controlled
  Bell lift, exact rank 2^{n−1} vs ≥2^{n−1}+1, restriction-
  incomparable, laminar-blind); D4/Q8 exact LU collapse, OA/AME rank16/QF
  20/7, M^∞ properties/bipartite classification; additive-CA complete-spectrum matroid-connectivity theorem,
  infinite code-duality family and Rule-150 depth separation; primary-source
  priority audit; Round-16 correction matrix applied. Wave-3 adds scoped
  flat quantum evaluation plus preserved crossing-upper refutation, class-K
  blindness, exact reductions/T1_m ratio, M∞ monotonicity/non-invariance
  theorems and L5 CA spread/wire/causal bridge results, all independently
  audited (32 checks 0 failures; 46 claims 29/16/1/0). Wave-4 adds the
  twisted Pauli M2(C) non-GL connected balanced pair, non-flat conjugate pair,
  rank-only classification/operation refutations and ALP interval witness,
  independently audited (33 checks 0 failures; 30 claims 20/10/0/0). Wave-5
  adds exact regularized/flat evaluation, no-go for natural point
  regularizations/operations and interval Q~/R~ calculations, independently
  audited (21 checks 0 failures; 27 claims 11/15/1 historical/0/0). Wave-6
  adds exact D4/Q8 R~=20, OA/twisted/rect endpoint sharpenings, packing
  refutation, and F~_theta/Choi/determinant spectral-status results
  (14 checks 0 failures; 26 claims 16/9/1 historical/0/0). Wave-7 adds F~_theta
  axiom/deficit corrections and exact K4/D4/Q8 subrank endpoints (14 checks
  0 failures; 30 claims 16/10/3+1 historical, 0 underdetermined).
- **Honest limitations/sustained failure:** the universal geometric-price
  determination statement is **unconditionally refuted within the declared
  finite-metric GP1–GP8 axiom class** by `D_2/U_2` and `P_theta`; the
  conditional Euclidean `P_E` for `D_d/U_d` at `d≥25` and the unconditional
  CVZ `F_theta` separation for all `d≠3` are independent results. What
  remains open/limited: **no balanced or connected four-party pair with
  unconditionally different geometric price is established** (for 3 sites the
  balanced Δ4/M2 GP1–GP7 separation is equivalent to the open ω>2, and Y3/U3
  follows from ω>2); the `D_2/U_2`
  pair uses a locally `GL`-filtered GHZ representative (`D_2~GHZ_3`), so it
  refutes the universal finite-metric statement but does not eliminate the
  local-filtering loophole; actual source
  Euclidean `P_E` threshold for `Y_d/U_d` below 25 (incl. d=3) is open; `H_E(U_3)` is bounded
  only in `[1, (3/2)log_2 3+1]`; `M(U_4)≠M(M_2)` depends on a 2025 preprint;
  `ω>2` equivalence conditional; asymptotic rank `R~(U_3)` open in `[3,3.931)` (not 4; CHL square border rank 16 is not a lower bound; `R~=3` implies `ω=2`);
  perfect-tensor LU nonuniqueness conditional on a 2025 classification;
  higher-dimensional Conjecture F now proved in `round17_higherdim` (tetrahedral
  non-zonotope obstruction retained only against the direct proof route); additive-CA
  matched spectra force cut-collapse price equality (no price separator);
  CF(2) CA Code λ-classification only n≤3; GF(3) stabilizer n=4 not computed;
  inverse cyclic cut-LP attainability open; exact ranks `q≥3` CW open;
  unverified preprints (`ω=9/4`, tripod `8/3`, Euclidean Thm 1.1, arithmetic/
  adelic truth) remain conditional; no operational advantage over
  cut/treewidth/branchwidth/matroid/communication baselines is proved; no
  static-to-causal bridge established.
- **No-substitution discipline:** finite catalogues (`d` scans, `n≤6` graphs/
  codes, 300 checks, 46k graphs) are explicit supporting certificates only;
  central positive results are general theorems/constructions or exact
  witnesses that legitimately refute universal claims. The `D_d` construction
  is explicitly identified as a local-filtering/GL artifact; the balanced d=3
  pair avoids that loophole. No definitional consequence is promoted as a
  discovery; no source priority is overstated.

## 4. Deepest counterexamples and obstructions

- **Twisted Pauli cocycle non-LU pair (`round17_fourparty_nonflat`):**
  on `G=Z2×Z2`, the alternating cocycle `(-1)^(a1 b2+a2 b1)` is a coboundary
  `f(a)f(b)f(a+b)` with `f(a)=(-1)^(a1 a2)` and its tensor is LU-equivalent to
  trivial (both `C^4`); the genuine Pauli cocycle `omega=(-1)^(a1 b2)` gives
  `M_2(C)` and `T_trivial/T_pauli` have identical complete 14-cut all-flat
  profiles (balanced/concise/connected, rank=border=16) but partial-transpose
  rank of `rho_01` 4 vs16, hence non-LU/non-GL/restriction-incomparable.
- **Non-flat balanced conjugate pair (`round17_fourparty_nonflat`):**
  `T=(1+i)|0000>+|0011>+|1100>+(1+i)|1111>` and `conj(T)` are balanced
  matched-B concisely nonflat on all three 2|2 cuts (ranks 2,4,4; charpolys
  `x²−6x+5`, `x⁴−6x³+13x²−12x+4`); `I_33=42+4i` vs `42−4i` proves non-LU,
  hence non-GL/restriction-incomparable; both rank4 and class-K blind.
- **Rank-only spectral points classified; natural operations fail
  (`round17_spectral_exotic`):** k=3/4 profile constraint matrices have full
  ranks 3/3 and 21/21, forcing rank-only spectral points to be cut-rank gauge
  points; geometric mean fails additivity (`48 > (4^{1/3}+2)^3`), max/min fail
  multiplicativity, sum/product normalization, inverse monotonicity on
  `<2>_3≤M_2`, and algebra block-degree/Alder-Strassen candidates fail;
  `W∈[3·2^{-2/3},2]` with `R~(W)=2`; ALP `T_{36,25}` gives `25>22`, `674<1586`.
- **F~ spectral status and OA/twisted subrank (`round17_ftilde_status`,
  `round17_oa_subrank`):** minimal envelope `F~<=inf_{F>=F_theta}F<=F^theta`,
  localization outside `T_lq`, strict epsilon witness, corrected 2^R additive
  criterion; S diagonal filter exceeds H_S with bracket `[log2 21−8/3,2)`;
  twisted-square boxes `<6>_4` yield `Q~∈[sqrt6,4]`, n=2 monomial maxima
  twisted6/OA9, P4 cluster identity, Fourier/hypergraph/F2-quotient
  obstructions, `T1_m` graph-tensor min-cut `Q~=2` exact; OA `[3,4]`,
  secondary `Q~OA=4` refuted; no endpoint separation.
- **K4/D4/Q8 endpoint exactness and product-pairing gap (`round17_k4_subrank`):**
  `K4=T2(C4)` up to local bit swap, `Q~(K4)=4` exact via VC17 graph min-cut,
  `R~=16`; `phi(T_G)=4+phi(K4)` gives exact `Q~(D4)=Q~(Q8)=8`, `R~=20`,
  `Delta=[8,20]`; `Q(K4)=2` via slice bound N=2 + `<2>_4` box (product-
  pairing d_B=3 proof gap recorded); `Q(Ttrivial)=2`, `Q(Tpauli)∈[2,3]`;
  `Q(K^(N))<=N²−N`; D4/Q8 single-copy in `{6,7}`; OA/twisted intervals
  `[3,4]`/`[sqrt5,4]`; no disjoint endpoints.
- **F~_theta axiom/deficit status (`round17_ftilde_axioms`):** F~ superadditivity
  retracted; single-copy `E_theta` inequalities sound; deficit subadditivity
  and `F~=F^theta iff Delta_n=o(n)`; additive criterion is `2^{R(A+B)}`
  additive (not R-additive), refuted R-additive version via `<2>_4,<3>_4`;
  `Psi<=F~<=F^theta`, `Psi=F^theta` on `T_theta`, sufficiency of
  `T_theta`-decomposability; multiplicitiy/additivity still open.
- **Endpoint sharpenings and packing refutation (`round17_endpoint_exact`):**
  `phi(T_G)=4+phi(K4)` gives `R~(D4)=R~(Q8)=20` and
  `Q~(D4/Q8)=4+Q~(K4)∈[6,8]`; OA± `Q=3`, `Q~∈[3,4]`; rect `Q=1`,
  `Q~∈[4/3^{3/4},2]` via W4 degeneration; twisted n=2 `<5>_4` box
  `X=[0,1,2,4,8],Y=[0,6,9,14,13],W=[0,7,11,10,5]` refutes `r≤2^n` and yields
  `Q~≥sqrt(5)>2` (interval `[sqrt(5),4]`), `R~=16` both.
- **Spectral-status regularization (`round17_spectral_status`):** `F~_theta`
  satisfies all spectral-point axioms except multiplicativity/additivity
  (open for k≥4 laminar non-singleton; k=3 positive); Choi-family flat-marginal
  obstruction `rank(M^{∘2})^n=1` requires full-rank-flat qualifier; S_{1/5}
  determinant bound `1/625<1/256`, Q_{12/13} `64/13^4<1/256` tight,
  finite-power strictness `E(T^n)<nE^θ(T)`; support/slice/regularized-upper/
  operation candidates no-go; no new point.
- **Regularized/interval obstructions (`round17_exotic_regularized`,
  `round17_interval_subrank`):** on all-cuts-flat tensors every lower and
  regularized quantum functional equals `Σθ_b log2 R_b`; `R_theta` sandwich
  bounds and S15 strict gap `F_theta(S)<4` exact entropy `17/10<H_AB<9/5<2`;
  natural pointwise/regeometric/slice/partition/max-rank/algebra/interpolation/
  support-size candidates fail an axiom; VZ interval `[Q~,R~]` has exact
  endpoints for Delta3/4, OA±16, twisted16, rect4, T2_m=4·2^m, D4/Q8 bounds
  [20,512], `Q~` Delta3/4/T1_m/T2_m=2, A_trivial=4, OA±/twisted [2,4] (with
  the embedded-A contraction only giving Q~≥1 because of the trivial-leg cut),
  rect=1; no pair has provably disjoint intervals; endpoint difference iff
  omega>2 for Delta4/M2 and R~(U3)>3 for Y3/U3.
- **Crossing-upper flat formula refuted (Wave-3, R17BALADV-12):** for
  `T=<2>_4=U_2^4` (all 7 cuts flat rank2, balanced), crossing
  `theta=(1/2,1/2)` on `AB|CD,BC|AD` gives
  `P^AB_(2,1,1)P^BC_(2,2)T^{tensor4}≠0` (support 16→36→384, norm² 1/4),
  reverse order 0, hence `E^theta≥5/4>1=sum theta_b log2 r_b`. Non-laminar
  upper quantum functionals are order-dependent and not spectral points;
  lower all-theta, upper laminar/noncrossing, and maximal-rank all-theta
  equalities remain valid.
- **Tensor-power non-invariance of `M∞` (`round17_minfty_adv`):**
  `M∞(U_2^{⊗2})=M∞(U_4)⊋M∞(U_2)`; all-cuts `δ_{1/3}` is an `ε→0` filtered
  `U_4` limit with exact charpolys `(x−1/(3+ε²))³(x−ε²/(3+ε²))`, while rank
  mass bound `μ([0,2/5])≤(4/5)^t<1` excludes it from `M∞(U_2)`. Naive
  tensor-power transfer is invalid.
- **CA Level-V resource separation/no-go (`round17_ca_level5`):** Rule-150
  matched-spectrum pairs at N=5 (T=1 vs2) have exact `C(T)=(1,5,1,20)` vs
  `(2,10,4,30)`; N=7 T=1 vs6 gives `(1,7,1,28)` vs `(6,42,36,56)`; ties at
  N=7 T=2 vs5 (`W=42` both) preserved; B-factorizable/cut-determined prices
  are matched, so any causal bridge must depend on presentation beyond `B`.
- **Unconditional full-spectrum counterexample `D_2/U_2`:** `B(D_2)=B(U_2)`
  (`diag(1,2)`, spectrum `{1/3,2/3}`, charpoly `x²−x+2/9`), tensor ranks
  `2` vs `3` (slice-space determinant `−β²`), `D_2∼GHZ_3`; uniform CVZ
  quantum functional `F_theta(D_2)=2` vs `F_theta(U_2)=(27/4)^{1/3}`, and
  CVZ-induced GP1–GP8 geometric price on the unit equilateral triangle
  `P_theta(D_2)=3/2` vs `P_theta(U_2)=(3/2)log_2 3−1`, exact gap
  `(1/2)log_2(32/27)>0`; this still does **not** eliminate the local-filtering
  loophole because `D_2` is locally `GL`-equivalent to `GHZ_3` (the separating
  price is GL-invariant and the pair is GL-inequivalent, but one member is a
  GL-filtered GHZ representative). Balanced/intrinsic geometric-price
  separation remains open.
- **Normalization obstruction:** `G_S^{1/e}` fails direct-sum additivity
  unless power identity `(*)` holds; free-semiring countermodel with
  `e=1/2`, `F(u)=F(v)=2`, `F(z)=3` gives `(2²+2²)^{1/2}=2√2<3` contradiction;
  CVZ quantum functionals satisfy `(*)` exactly, and Euclidean 3-point
  realizability adds perimeter identity `Σ delta_F(pairs)=2`.
- **Conjecture F higher-dimensional obstruction scoped:** the tetrahedron
  difference body is a cuboctahedron with a non-centrally-symmetric triangular
  facet `{(0,2,2),(2,0,2),(2,2,0)}`, hence not a zonotope; this blocks the
  direct planar segment-decomposition proof but not the theorem. `round17_higherdim`
  proves `f=W_2` for all `n≥2` under A1,A2,A5,TB+HL/A6 via signed measures,
  cosine/Funk injectivity on even measures and hyperplane moment annihilation.
- **`d=25` overclaim refuted:** `g(24)=−459`, `g(25)=73`; inequality holds
  for `d≥25` only as wire-bound certificate; actual price separation below
  25 not excluded. Entropy direction at `d=2` refuted: `H(U_2)=log_2 3−2/3
  <1=H(Y_2)` (exact via `27<32`); equality only `d=3`.
- **Local-filtering loophole:** `GL` filters act by congruence/partial trace on
  Schmidt spectra (`(1/2,1/2)→(4/5,1/5)` under `diag(2,1)`), while prices are
  GL-invariant; `D_d` matches spectra only by GL-equivalent representative.
- **Balanced 3-qubit no-go:** every balanced 3-qubit tensor is LU-equivalent
  to GHZ_3; fpqc Acín normal-form proof; no `(3,2)` separation.
- **Cut-incidence kernel/reflection obstruction:** `ker M` dim `2^{n-1}−n`;
  n=3 reflection defect `−2` (Euclidean) vs `+2/3` raw tripod; Farkas witness
  `f_0=(1,1,10,6)` with `ℓ(f_0)=−8`, `ℓ(c_U)≥0`; log-integral direct-sum
  `36≠32`; entropy-exponential `27/2<27`.
- **`M_2` vs `Δ_4`:** identical complete flat bipartition spectra `(1/4×4)`
  rank 4, but `R(Δ_4)=4<5≤R(M_2)`, `M_2≰Δ_4`, bus cost differs; conditional
  separation by a universal non-cut spectral point iff `ω>2`.
- **`U_3`/`Y_3` invariants:** rank 4 vs 3 (slice-space rank-one-span
  obstruction + explicit 4-term decomposition), border rank 4 vs 3,
  single-copy subrank 2 vs 3; asymptotic rank `R~(U_3)` is open in `[3,3.931)`
  (not 4; CHL square border rank 16 is not a lower bound on the
  asymptotic-rank limit; open `R~=3` implies `ω=2`); singleton
  support/quantum functionals, entropies/flattenings all equal.
- **CW rank formula refuted:** Landsberg–Michałek Prop 7.1 / Landsberg book
  Prop 5.5.1.1 claim rank `2q+1`; at `q=2` exact rank-4 `U_3` decomposition
  refutes `5`.
- **Four-party/isospectral negatives:** naive abelian vs nonabelian rank
  separation `Z_8` vs `D_4/Q_8` refuted (not isospectral); `D_4/Q_8` ranks
  bounded `[11,36]`; twisted cocycles not separated by spectra; LU invariant
  separates OA/AME(4,4) pair.
- **Stabilizer/code non-identifiability:** repetition vs even-weight codes
  have same `B` (λ≡1) and different codes/matroids, yet are LU-equivalent via
  Hadamard (`H^{⊗n}T_even=2^{n-1}T_rep`); perfect tensors have constant `B`
  across multiple LU classes (conditional 2025 AME(5,2) classification).
- **Inverse/geometric negatives:** `W_3` cut bound non-tight (`max rank_A=2`
  vs `R=3`); natural prefix max-layout identity refuted (`code6_a` 2 vs 3);
  rank-normalized submodularity fails, log-normalized passes bounded scan;
  cyclic cut-LP attainability open; no general-n tree achievability claimed.
- **CA obstruction:** additive ring-CA `B↔λ` means matched spectra force
  matched cut-collapse price; no CA geometric-price separator; Rule-150
  duality gives depth/geometry separation only; 12 singular-core λ-class
  coincidences at n=3 refute "classes=code/dual pairs"; Rule 41 output
  complement non-isospectral.
- **Source/foundation risks:** OpenAI preprints unverified; Toledo audit is
  Lean-formal 9/4 only, no human proof check, lower bound unverified; classical
  convex geometry priority; Korten CAT(0) reported only; arXiv ID collisions
  and PDF underline traps recorded.

## 5. Exact assumptions and conventions

- Tensor profiles `B(T)`: nonzero complex tensors `T∈V_1⊗…⊗V_n`, labeled local
  dimensions, `ρ_A(T)=Tr_{A^c}|T><T|/<T,T>`, `B(T)=(Spec ρ_A(T))_{∅≠A⊊[n]}`
  with multiplicities, zero eigenvalues and labeled cuts; `G_GL` vs `G_U`
  gauges explicit; exact/border/asymptotic rank, subrank, support/quantum
  functionals distinguished; `Y_d,U_d,D_d` over `Q`/`C`/`R` declared per row;
  `M(T)=closure{B((⊗A_i)T):A_i∈GL}`.
- Geometric prices: abstract Minkowski-additive class (A1) translation
  invariance, (A2) Minkowski additivity, (A5) segment law, (TB) universal
  triangle bound, A3 Hausdorff continuity or A6 monotonicity (implies HL);
  Euclidean half-perimeter normalization; tripod contact `8/3` and `ω=9/4`
  conditional/unverified, kept symbolic; conditional dependency chain explicit.
- Stabilizer/CA: binary linear codes over `GF(2)`, qudit bounded GF(3) table;
  graph-state cut-rank `λ_G(A)=rank_GF2 A(G)[A,A^c]`, LC orbits via local
  Cliffords; CA rule/ring/boundary/readout/gauge conventions from Round 16;
  additive/affine CA rank formula; finite scans explicitly bounded.
- Network/inverse: graph vertices/edges, edge dimensions `D_e`, cut identity
  `|ψ>_E=C|GHZ>_A⊗|ψ>_{A^c}`, cut-LP over nonnegative edge/rank valuations
  declared; circuit range/depth model declared; all finite optima certified by
  primal/dual exact fractions.
- Exact arithmetic for central claims (Q/Fraction/GF(2)/GF(3)/cyclotomic);
  floating point only labelled support; bounded computation never proves
  unbounded/asymptotic statements; no quantum/SR/physics or agency/biology
  overclaim.

## 6. Independent adversarial proof audit and specification audit

(Wave-2 `round17_adv` and `round17_spec_adv`: final verdicts, field checks,
discrepancies, repairs and qualifications are recorded here after merge. Both
are integrated in `tools/reproduce.sh --full`; no result is promoted above
audited evidence.)

### 6.1 Finalized audit results

**C1 `round17_adv` (fresh non-importing proof/counterexample/simplest-explanation audit).**
Own `experiments/round17_adv/` + `tests/test_round17_adv.py`; stdlib-only audit
code with AST self-audit and provenance binding; **94 checks 0 failures**, 14/14
target-data crosschecks, **216-entry verdict ledger: 100 replicated, 75
replicated_with_qualification, 0 refuted, 41 underdetermined** (189 Wave-1
claims + 27 Round-16 correction entries); 27/27 Round-16 corrections verified
applied; 24 no-substitution/simplest-explanation items classified. Original
findings and integration status: D1 28 stale provenance entries/5 determinism
failures → refreshed to **0 stale**, tests grouped sequentially; D2 balanced
A₃ 5-term note formula → corrected; D3 foundations correction line refs →
applied; D4 functionals claims 02/04/07/09 → explicit unverified-preprint
qualification added; D5 source coverage/M15 refutation → supplemental primary
sources + SA20/SA23 cross-reference added; D6 original Wave-1 honest negative
is updated at post-remediation integration: Wave-1 lanes alone had no
unconditional geometric-price separation, while the later `geoexist/uncond`
lanes establish the finite-metric GP1–GP8 `P_theta` counterexample (audited
independently in `round17_audit2`). Key audit qualifications: Euclidean
price arguments conditional on unrefreshed OpenAI preprints; full 64×64
group-tensor charpolys checked via rank/trace/flatness invariants; external
SLOCC/invariant formulas parsed/arithmetically checked, not re-derived; actual
threshold, balanced d=3 price, general-tensor spectral points, CA/stabilizer
price separation remain open; source priority search-bounded. This lane is a
Wave-1 audit; remediation/higherdim are audited in `round17_audit2`.

**C2 `round17_spec_adv` (post-repair specification/axiom/no-substitution/schema audit).**
Own `experiments/round17_spec_adv/` + `tests/test_round17_spec_adv.py`;
**243 checks 0 failures**, 20 claims, 0 contract violations, 2 hygiene records
(15 items: stabilizer manifest lane name, optional manifest metadata); 14
convention rows: 2 `consistent`, 12 `consistent_with_declared_scope`, 0
`needs_qualification`, 0 conflict; 11/11 independent reconciliation items
consistent; 16-entry discrepancy register post-repair: 3 `consistent`, 13
`consistent_with_declared_scope`, 0 needs, 0 conflict (original findings kept
with `original_verdict` and `post_repair_resolution`); 52-entry verdict ledger:
25 `consistent`, 27 `consistent_with_declared_scope`, 0 needs, 0 conflict;
prohibited/unconditional/targeted-overclaim/broad-novelty scans 26/63/15/2
hits all 0 unresolved; Lean inventory: Round17 present, 43 theorem keyword
count (incl. minimum-support identity and square-split instance), 0 sorry/admit, Lake Round17 target; Round16 45 theorems, 0 sorry;
Round16 claim counts 210 (161/26/14/9); all manifests/claims/headers/source
refs verified. Original findings repaired at integration: stale provenance
28→0, inverse caps 12/6/36/5→128/8/64/8 with observed maxima 127/7/64/6 and 0
violations, balanced U_4→Delta_4 symbol collision removed, source Conjecture-F
stale hits 6→0, CW/stabilizer source coverage missing→[], support-cone witness
corrected with outside-cone g_n, diagonal/balanced/inverse/CA notation fixes,
Lean17 merged, determinism tests grouped sequentially. Final spec-adv tests
15 passed. Post-rejection remediation: added Lean formalization of the
minimum-support identity (`support_union_min_identity`) and concrete square
split instance (`square_split_support_identity`), committed full exact
characteristic polynomials for all 14 D4/Q8 cuts, corrected U3/W3 and
conditional-scope wording, and scoped CA O1 to cut-determined/cut-collapse
prices. Added remediation lanes `round17_geoexist` (22 claims, 15 tests) and
`round17_uncond` (22 claims, 22 tests, 41 checks) establishing the
unconditional finite-metric `P_theta` separation and normalization/
realizability theorems; their exact tests pass and the main `D_2/U_2`
spectrum/rank/price computations were independently re-derived in the
coordinator audit.

**C3 `round17_audit2` (fresh independent adversarial/spec audit of post-remediation results).**
Own `experiments/round17_audit2/` + `tests/test_round17_audit2.py`; stdlib-only
non-importing exact arithmetic; startup `web_search` response id
`my05rqonvigone`; CVZ arXiv:1709.07851v3/JAMS 36(1) 2023 31-79 Thm 3.19(5),
3.30, Cor 3.31, Thm 4.20, Ex 4.22 and SWK arXiv:1207.3849v3 Fact 6/Prop 1/Thm
2 verified in primary fetched texts. **97 exact checks 0 failures; 12 tests
passed;** verdict ledger (post-repair) **58 entries: 39 replicated, 15
replicated_with_qualification, 0 refuted, 4 underdetermined**, covering all 54
target claims of `round17_uncond` (22), `round17_geoexist` (22) and
`round17_higherdim` (10). Central `D_2/U_2`/`P_theta` replicated; central
pre-remediation `D_d/U_d` replicated_with_qualification (source `P_E`
conditional/actual threshold open); all-dimensional Conjecture F
replicated_with_qualification (H1–H5 sound; minor exposition notes on
real-scalar extension, affine centering and n=2 Funk formula repaired, none
affecting the theorem). Original snapshot (HEAD `b9b0647`) coordinator findings
were arithmetic identity wording, local-filtering overclaim, stale
D6/central-open/higherdim-open statements, pre-higherdim counts,
uncond 3-qutrit Gram prose and GHZ normalization convention; all repaired at
integration and the live post-repair scan reports **0 unresolved
contradictions**. The audit also records the corrected CW asymptotic-rank
scope (`R~(U_3)` open in `[3,3.931)`, not 4) and scope limits (source `P_E`,
balanced/4-party separators, continuum/geodesic extension, local filtering for
`D_2`).

### C4. Independent four-party audit (`round17_fourparty_audit`)

Fresh non-importing exact int/Fraction audit of the original five target claims
plus follow-up audit of claims 06–07 and post-audit reconciliation:

- 14 ordered / 7 unordered cut spectra independently reconstructed (dims
  `(8,4,4,2)`, ranks `[8,4,8,4,8,4,2]`, D rank 2, flat, both-side zeros),
  balanced (`rho_A=I8/8`, etc.), connected, concise; zero refutations.
- `R(T2)=8` exact; row-space polynomial square-minor certificate `x_ij^2` /
  `det C` proves no rank-one row-space element and `R(T1)≥9`; explicit exact
  Strassen 7-term `M2` decomposition × Bell gives a 14-term decomposition
  (tightening `[9,16]` to `[9,14]`); general `R(T1_m)∈[4·2^m+1,7·2^m]`.
- T1 is the exact weighted graph tensor (triangle+Bell edges), T2 non-graph;
  both in `T_lq`; flat-cut lemma + n=4 enumeration (7 bipartitions, 3 crossing
  pairs, 64 laminar subsets) proves all-m laminar-quantum-functional blindness
  (and universal extensions of laminar points); no exotic `X(T_lq)`/outside
  point claimed.
- Findings D1 (cap 32→128), D2 (cut count wording), D3 (both-side zeros),
  D4 (upper 14), D5 (claim 07 scope wording) were all fixed in the target;
  current independent crosscheck has 0 discrepancies/refutations, 16 exact
  checks 0 failures. Novelty verdict: low/incremental controlled Bell lift;
  closest prior Houlberg v1.1.0 (unrefereed/AI packet, Zenodo DOI
  10.5281/zenodo.25205987; arXiv ID collides with unrelated PINN paper) has a
  different non-flat connected balanced 4-party matched-spectra family.
- Honest limits: exact `R(T1)` in `[9,14]` (general `[4·2^m+1,7·2^m]`) open;
  no geometric-price or spectral-point separator; `A` splits into seed+Bell.

### C5. Independent research-lane audit (`round17_research_audit`)

Fresh independent source/proof/novelty audit of `round17_openai`,
`round17_spectral`, `round17_regular`, `round17_realize` (14 claims; 63 exact
checks; offline on committed snapshots plus a live 2026-12-23 refetch):

- 26/26 OpenAI artifacts re-fetched with exact byte/SHA-256 match; 27 printed
  Euclidean results on recorded pages; 58 theorem/statement quote windows across
  8 arXiv papers verified; 25-file Euclidean build diff shows **5** changed
  files (intro/prices/ew + `references.bib` and `style.tex`; 20 byte-identical),
  correcting the initial "3 files" wording Q-01.
- Confirms `P_E` existential/noncanonical, flat law conditional on unverified
  Theorem 1.2/4.1/6.1, `d=2` [1,2], `d=3` straddling, `d≥25` only the
  conditional ordinary-sum inequality threshold; INC-3 `379.md` wording
  corrected (never says "flat"; finite-dimensional chart law with
  `JointlyConvexDiagonal` hypothesis, infinite-dimensional Hilbert extension
  unformalized).
- Independently recomputes spectral catalog/charpolys, balanced values,
  diagonal-pair criterion and `Q~(U3)=3` via `U3≅D_(1,1,1)` tightness
  (qualification Q-05: imported isomorphism; standard `U3` support not tight);
  validates interpolation, boundary balance rigidity (dagger-order Q-04 fixed),
  graph reconstruction and non-crossing counts; confirms `M^∞` theory,
  rooted-t2 strict enlargement, D4/Q8 unitary map (512 entries), OA/AME rank16
  and uniform QF 20/7, Rule-150 depth separation, and realize-lane GP1–GP7
  realization/converse and conditional ω>2 logic; Q-06 interval sharpening
  `[3,3.930872]` recorded.
- Initial verdict ledger 43 rows = 37 confirmed + 6 confirmed-with-qualification,
  0 not-confirmed/refuted; nine qualifications Q-01..Q-09 registered and all
  mathematical target fixes applied (Q-01..Q-08; Q-09 self-reported sibling
  web_search IDs). Current post-remediation rerun: 63 checks pass, 38 confirmed
  + 5 confirmed-with-qualification, current citation scan 0 issues, V-62
  regular provenance staleness resolved (6/6 entries match), no refutations.
- Current open problems unchanged: Theorem 1.2, actual source `P_E` d=2..24,
  ω>2, `R~(U3)=3`, quantum-simplex equality, general `n≥3` `M^∞`
  determination, universal spectral-point separator, CA static-to-causal bridge.


### C6. Independent Wave-3 audit (`round17_wave3_audit`)

Fresh non-importing audit of the four Wave-3 lanes (12 claims, 32 checks 0
failures), 11 primary sources verified (CVZ, SDW, ALP, BCFLN, VZ, Alman-Li,
arXiv:2503.22633v1 and CA sources), exact recomputations of catalogue/rank/
projector/support/grouping/D4Q8/M∞/CA tables. Critical adjudication:
R17BALADV-01's original all-theta crossing-upper claim and R17SPEC2-03 cannot
coexist; independent U2^4 projector certificate confirms `E^theta≥5/4>1`.
Target remediation rewrote R17BALADV-01 to the scoped theorem, preserved the
false statement as R17BALADV-12, excluded crossing upper points from K,
scoped SDW to singleton leg weightings, labeled rank-sum scans, added manifest
claim_count=12, and updated the open ledger. Post-remediation ledger over 46
claims: 29 replicated, 16 replicated_with_qualification, 1 refuted historical
(R17BALADV-12), 0 underdetermined at claim level; repaired R17BALADV-01
replicated. Remaining open risks: distinct-pair crossing-theta blindness
underdetermined; epsilon_*∈M∞(M2) and M∞ equality open; external 2026
preprints unrefereed; CA N>7 sampled/tie cost coordinate-specific.


### C7. Independent Wave-4 audit (`round17_wave4_audit`)

Fresh non-importing audit of `round17_fourparty_nonflat` (18 claims) and
`round17_spectral_exotic` (12 claims): 12 audit claims, 33 checks 0 failures;
independent recomputation of coboundary/LU map, alternating C4 vs Pauli M2(C)
algebras, 14-cut profiles/charpolys, PT ranks 4/4/16, cocycle enumeration,
rectangle balance lemma, non-flat conjugate pair profiles/I_33=42±4i/rank4,
bounded scans (4096/1024/6/4/4 and 242/38/6/5/0), rank-only constraint ranks
(3 and 21/21, 66 nonzero rows of 91 pairs), operation/algebra refutations,
U2^4/W intervals, ALP T36,25 big-int bounds (25>22; 674<1586), six-pair
values, D4/Q8 512-entry LU, collapse criteria, plus post-remediation
isospectral twisted correction. Verdict ledger over 30 target claims: 20
replicated, 10 replicated_with_qualification, 0 refuted, 0 underdetermined;
1 corrected isospectral note. Discrepancies D1-D6 were documentation/metadata
(prose profiles, twisted LU note, claim ID prefixes/doubled root prefix, k=4
shape/general-k scope, source theorem-number verification); target wording
and root prefix builder were repaired. Primary sources verified (CVZ, ALP,
BCFLN, VZ, SDW, 2503.22633v1, Rather, Goyeneche-Zyczkowski, Verstraete,
Alder-Strassen/Winograd; some cited theorem numbers remain source-bounded).


### C8. Independent Wave-5 audit (`round17_wave5_audit`)

Fresh non-importing exact audit of `round17_exotic_regularized` (12 claims) and
`round17_interval_subrank` (15 claims): 12 audit claims, 21 checks 0 failures;
294/294 committed cross-checks match; small tensor profiles/box restrictions/
Fourier-Pauli-Strassen7/contraction/S15 bracket/pointwise witnesses/interval
bounds/D4Q8 512-entry LU recomputed; no floats/numpy/slice. Verdict ledger
over 27 claims pre-remediation: 11 replicated, 15 qualified, 1 partially_refuted
(R17INTV-11 false statement that laminar upper quantum functionals are not
spectral; corrected post-audit), 0 refuted/underdetermined. Critical D7 check
showed D→C^1 contracts T_alpha to embedded 3-party A_alpha, but the embedded
4-party tensor has Q~=1 (trivial-leg cut rank), so Q~ restriction only gives
≥1 and the interval [2,4] stands (OA± same). Documentation/sign/scope fixes
D1-D6 applied (convex sign, non-strict sandwich, proof detail, D4/Q8
rank-product bound label, laminar-upper spectral correction, Q(T^n)<4^n);
target lanes rerun with 0 failures. Open: exact Q~ OA±/twisted, F~_theta
spectral status, exotic points, omega>2, R~(U3)>3, source P_E.


### C9. Independent Wave-6 audit (`round17_wave6_audit`)

Fresh exact audit of `round17_endpoint_exact` (16 claims, 14 checks) and
`round17_spectral_status` (10 claims, 10 checks): 9 audit claims, 14 checks
0 failures; small exact reconstructions (K4/OA/twisted/rect/D4/Q8 profiles,
boxes, Wedderburn character orthogonality/trace on 4096 tuples, Q(i)((eps))
rectangle degeneration, S/Q/W4 spectra/entropy bounds/determinant bounds/Choi
Gram ranks 2,4,8, unitary checks). Initial verdict ledger over 26 claims:
16 replicated, 9 qualified, 1 partially_refuted (`R17EXACT-06` packing bound
`r≤2^n` false: n=2 `<5>_4` box on T_trivial/T_pauli^2 with r=5>4, r²=25>16,
giving `Q~≥sqrt(5)>2`), 0 refuted/underdetermined. Discrepancies D1-D8 also
covered T_rect singleton-rank field, full-rank-flat qualifier, support-
functional attribution (SDW upper vs regularized lower; ALP Prop 8.15
3-mode), S entropy prose typo, K4 box evidence gap, source numbering notes.
Target lanes were remediated (R17EXACT-06 rewritten with n=2 counterexample
and `[sqrt(5),4]`; singleton ranks/K4 box; full-rank qualifier/support scope/
S prose fixed), rerun 0 failures. No unconditional separator/new point;
omega>2, R~(U3)>3, exact Q~ K4/OA/twisted, R~(T1_m), F~_theta mult/add,
exotic ALP points, P_E remain open.


### C10. Independent Wave-7 audit (`round17_wave7_audit`)

Fresh exact audit of `round17_ftilde_axioms` (12 claims, 9 checks) and
`round17_k4_subrank` (18 claims, 33 checks): 8 audit claims, 14 checks 0
failures; exact recomputations of K4/K4²/K^(4)/boxes/slices/tightness/
stabilizer/Wedderburn/D4Q8 and F~ S/Q/W4/a1/a2/determinant/declared-pair
certificates. Initial verdict ledger over 30 claims: 16 replicated, 10
qualified, 3 not_established (`R17FTILDE-02` F~ superadditivity invalid
root/sup; `R17FTILDE-06` Psi equivalence chain unproved; `R17K4-07`
product-pairing d_B=3 gap), 1 partially_refuted (`R17FTILDE-03` R-additive
criterion false; `A=<2>_4,B=<3>_4` gives F~ additive but R(A+B)=log2 5 !=
log2 6), 0 underdetermined/refuted. D1-D8 also covered graph-tensor party
convention/bit swap, balanced table masks/flatness, Ttrivial/Tpauli PT
justification, M-theta/SDW/SWAP/support-value qualifications. Targets
remediated post-audit: superadditivity retracted; additive criterion
`2^R`-additive; Psi chain restricted; K4 graph tensor vertex convention +
local swap; Q(K4)=2 via slice bound N=2+box; Q(Tpauli)∈[2,3]; balanced table
and support wording fixed; actual SWAP unitary. Both target lanes rerun with
0 failures. Open: F~ multiplicities/additivity, exact Q~ OA/twisted,
exotic spectral points, omega>2, R~(U3)>3, source P_E.


### C11. Independent Wave-8 audit (`round17_wave8_audit`)

Fresh exact audit of `round17_ftilde_status` (12 claims, 8 checks) and
`round17_oa_subrank` (14 claims, 13 checks): 6 audit claims, 20 checks
0 failures; small exact reconstructions of S/Q profiles/chosen spectra/
entropy powers/diagonal filter/toy/pinsker ladders, OA/twisted boxes, P4
cluster identity, Fourier and hypergraph checks, F2 party ranks, tightness,
T1_m graph-tensor min-cut, endpoint arithmetic. Verdict ledger over 26 claims:
18 replicated, 7 qualified, 1 historical partially_refuted R17FSTAT-10
(`g_n/n` decays exponentially, only `eps_n` double-exponentially; corrected
post-audit), 0 not_established/refuted. D1-D7: declared-pair table true
profiles/products fixed and tautological checks removed, S bracket lower
endpoint non-strict, T_theta notation corrected, OA `2^ω<=7<8` typo,
`I. Leigh` author, F2 quotient mincut-0 wording. Targets rerun with 0
failures. Open: Q~ OA/twisted exact, F~ mult/add, exotic ALP points, ω>2,
R~(U3)>3, source P_E.

### C12. Independent Wave-9 audit (`round17_wave9_audit`)

Independent exact audit of the six Wave-9 lanes (72 committed claims; 13 audit
claims, 31 checks 0 failures): primary Kleinberg/KSS/BCCGNU/Pebody provenance
with quote hashes; independent support/sign/cocycle/TCS/box/enumeration
recomputations (10752 vs 672 factor-16 b-translation reconciliation; node
count convention 15470 vs 15472); 65536-box n=1 and r=7 DFS; endpoint integer
brackets; full-support gauge ranks 8/42 and rectangle holonomy; PT rank 4 vs16
and integral charpolys; C^4 vs M_2(C); 16-cocycle classification; coherent
`Q=max_B Q_M` counterexample; cluster/P4/alternating; spectral-axis
refutations; all 22 balcon master-table rows with 0 mismatches; class-K
rank-log sums and endpoint ledger. Verdict ledger: 52 confirmed, 14 qualified,
6 open, 0 refuted. Discrepancies D1-D12 and qualifications Q1-Q12 recorded;
actionable fixes applied post-audit: coherent `3571/2>2500` typo, non-standard
4-party geometric-rank subclaim dropped/qualified, coherent single-copy
`Q(T_trivial)=2` imported from R17K4-08, party-0 vs D-leg gauge hypotheses,
ordered r=6 triples, balcon field-semantics note, Kleinberg padding caveat,
0-indexed qubit convention, conditional cross-pair threshold wording. Open:
exact coherent `Q~` in `[3.571652...,4]` and equality/difference, coherent
improvement over monomial rate, exotic spectral points, `omega>2`,
`R~(U3)>3`, `R~(T1_m)>4·2^m`, source `P_E`.



## 7. Open map and next decisive experiments

- **P1 central separation:** the universal statement is already refuted
  unconditionally within the declared finite-metric GP1–GP8 class by `D_2/U_2`
  and `P_theta`; still open are the source-Euclidean `P_E` value at `d=2,3`,
  balanced/intrinsic `d=3` `Y_3/U_3`, and a balanced or connected 4+-party
  pair with proved geometric-price difference (the `D_2/U_2` pair uses a
  locally `GL`-filtered GHZ representative; Houlberg v1.1.0 prior records a
  different non-flat connected balanced four-party isospectral family, so the
  Bell-lift family here is incremental/rank-only).
- **P2 actual threshold:** determine exact first `d` with `H_E(Y_d)>H_E(U_d)`
  at unit equilateral placement, including `d=2,3`; improve ordinary-sum bound
  or prove tightness; compute/ bound `H_E(U_3)` exactly inside `[1,3.377]`.
- **P3 filtered regions:** `round17_regular` + `round17_minfty_adv` establish
  compactness, entropy scaling, bipartite classification, strict enlargement,
  rank mass bound, U_d monotonicity, tensor-power non-invariance, entropy-point
  transfer and asymptotic monotonicity of every R_theta; still open:
  asymptotic-restriction monotonicity of M∞ as a set inclusion, full `M(T)`
  beyond moment polytope, epsilon_* membership, and n≥3 universal spectral
  determination.
- **P4 balanced/isospectral 4+:** `round17_fourparty` gives connected balanced
  n≥4 matched-B exact rank/restriction separation (controlled Bell lift);
  `round17_regular`/`round17_spectral_adv2` prove D4/Q8 LU; Wave-4 resolves
  the twisted alternating pair as LU (C4) and gives the Pauli M2(C) non-GL
  connected balanced all-flat pair plus non-flat conjugate non-GL pair; still
  find a balanced pair with geometric-price or exotic non-T_lq spectral-point
  separation, and resolve AME(5,2) SLOCC invariants. Wave-3 adds class-K
  blindness and maximal-rank all-theta blindness (OA/AME), plus preserved U2^4
  crossing-upper refutation.
- **P5 stabilizer/GIT:** prove general-field cut-rank rigidity beyond n≤6 /
  GF(3) n=4; settle perfect-tensor price equality; extend cut-collapse to CSS/
  graph/CSS-matroid classes outside qubit stabilizer.
- **P6 CW/support:** exact rank `cw_q` for q≥3; exact asymptotic rank/subrank
  `cw_2`; relate CW support/quantum functionals to geometric prices; determine
  whether any spectral point separates `cw_2` from `⟨3⟩` (would need
  `R_asy(cw_2)>3`).
- **P7 functionals:** 3-party GP1–GP7 realizability/determination is resolved
  by `round17_realize`; Wave-3/4 classify flat quantum evaluations, rank-only
  spectral points (k=3,4), refute natural operations/algebra functionals and
  prove QG4/collapse no-go; Wave-5 classifies regularized/interval candidates
  and exact Q~/R~ endpoints; Wave-9 sharpens `Q~(T_trivial/T_pauli)` to
  `[3.571652...,4]` (exact asymptotic monomial subrank `(729/16)^{1/3}`),
  gives coherent-vs-monomial theorem/counterexample and Pauli gauge/invariant
  contrast; remaining open: explicit exotic separator outside QG4, full k≥4
  rank-only classification, F~_theta spectral status (mult/add open), exact
  coherent Q~ OA/twisted/T_trivial/T_pauli, whether coherent maps beat the
  monomial rate `2^{2H_2(1/3)}`, R~(T1_m), GP8 perimeter/every placement,
  settle `ω>2` and unconditional balanced pairs (K4/D4/Q8 endpoints exact:
  [4,16]/[8,20]).
- **P8 inverse geometry:** cyclic/2D-grid cut-LP attainability; general-n
  tree/star/double-star achievability; spatial dimension/interaction-range/
  congestion/spacetime-volume lower bounds; causal bridge for code tensors.
- **P9 CA:** `round17_ca_level5` gives the L5 model, all-N additive spread/wire
  theorem, causal bridge B1–B5, Rule-150 exact values/ties, B-factorizable
  no-go and bounded N≤7/N≤4 scans; still open: non-B-factorizable admissible
  geometric-price separator, nonlinear N≥5 matched pairs, general-N circulant
  class rigidity, nonuniform wire-bound attainment.
- **P10 Conjecture F higher dimensions (resolved, `round17_higherdim`):**
  prove/refute is settled affirmatively for all `n≥2` under A1,A2,A5,TB+HL/A6
  via signed-support representation, cosine/Funk injectivity on even measures
  and hyperplane moments; the tetrahedral non-zonotope obstruction applies
  only to the direct segment-decomposition proof. Remaining open question is
  the bare-A3 proof gap and any spectral-point/Euclidean-flat-law existence
  question, which is separate.
- **P11 sources/priority:** human audit of MM lower-bound prose and 9/4;
  resolve Euclid/arithmetic/adelic truth; fetch Korten/Hexagon; verify AME LU
  classifications and 2025 GIT/minrank claims.

## 8. Reproduction and verification

- Round-17 lanes: `experiments/round17_*` with deterministic `run_all.py`,
  results, manifests, notes, claims ledgers, tests; source ledger
  `sources/round17_*`; Lean `proofs/lean/Round17.lean` (43 public
  kernel-checked theorems + private helpers, no sorry/admit, import
  `Contextual` only, 4 tests, Lake `Round17` target added, 65 jobs total).
- Final integrated verification: `bash tools/reproduce.sh --quick` →
  **3,196 passed across 255 test files, 0 failures**; Lake build **65
  jobs** (including `Round17`); manifests verified (**70 Round-16 hashes**,
  **373 Round-17 hashes** across 48 Round-17 manifests).
- `claims.tsv`: **4010 integrated claims, 735 Round-17** (570 proved, 94
  independently reproduced, 54 conjectural, 17 refuted), 50 Round-17 claim
  files (including Wave-3/4/5/6/7/8/9 research and audit lanes, source and Lean).
- Standalone manuscript: `manuscript_round17.md` (surviving proofs,
  dependencies, counterexamples, reproducible-artifact pointers).
- All central exact certificates (Fraction/GF(2)/GF(3)/cyclotomic/Lean)
  reproduce from committed code; manifests verify SHA-256; clean commit pushed
  to `origin/main` with no untracked/modified files.
