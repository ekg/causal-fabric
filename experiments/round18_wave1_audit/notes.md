# Round-18 Wave-1 independent adversarial audit (`round18_wave1_audit`)

Goal `my0rmxio-n1hkoc`; base commit `2bbe63a`.  This lane owns only
`experiments/round18_wave1_audit/**` and `tests/test_round18_wave1_audit.py`.
Committed target lanes are read **only as text / JSON / TSV** (never imported,
never edited); their sha256 hashes are recorded in `data/results.json`
(`audited_target_sha256`).

## 1. Scope and method

Target lanes audited (Wave-1, committed at `2bbe63a`):

- `round18_heterodox`
- `round18_coherent_obstruction`
- `round18_algebraic_sep`
- `round18_ca_spacetime`
- `round18_mm_connection`
- `round18_geometry_compression`
- cross-check: `round18_q2_proof`, `round18_q2_adv`

Independence discipline: every central number in `data/results.json` comes from
an in-lane exact implementation (`core.py`), not from importing a target lane.
Arithmetic is exact over `Q` (`int`, `fractions.Fraction`), `GF(2)` bit masks,
`GF(3)`/`GF(5)`/`GF(7)` residues, `Q(sqrt2)` pairs, `Q(zeta_3)` pairs and the
exact lattice `a + b*log_2(3)`.  No floats, RNG, wall clock or sibling imports.
All bounded computations have declared caps and certify finite facts only.

The lane runner and pytest are the only commands run inside the lane.

## 2. Recomputation summary (all checks pass, 0 failures)

### 2.1 Heterodox lane

- Cayley 2x2x2 hyperdeterminant: `Det(GHZ_3)=1`, `Det(W)=0`, `Det(D_2)=2`;
  normalised three-tangles `1, 0, 8/9`; ranks `R(D_2)=2` (explicit 2-term and
  flattening rank 2) and `R(W)=3` (slice rank-one locus is the single line
  `beta=0`, `det(alpha M0+beta M1) = -beta^2`).
- 3-qubit profiles: `D_2` and `W` both have singleton Gram `diag(1,2)`;
  `GHZ` has `diag(1,1)` (matched B for D_2/W, separated from GHZ).
- `P_theta` rescaling: on all 4 declared rational star metrics and all 7
  nonempty subsets, `delta_X(S) = L e_S` exactly.  Exact log-lattice values:
  `P_theta(D_2)=3/2`, `P_theta(W)=(3/2)log2 3 - 1`, gap
  `(1/2)log2(32/27) > 0` (witness `32>27`); for `L=1` values `1` vs
  `log2 3 - 2/3` and gap `(1/3)log2(32/27) > 0`.  `D_2` is GL-filtered `GHZ_3`
  (entanglement-polytope max `F_theta(D_2)=2`).
- Twisted pair: identical canonical profiles `[4,4,16,4,16,4,4]`, all 14
  ordered cuts complement-equal, singleton Grams `4I_4`, `rho_01` rank 4 trace
  16 for both, `PT_01` rank `4` (trivial) vs `16` (Pauli).  Invertible
  spectator filters `diag(1,2,1,1)`, `diag(1,1,3,1)` on party 2 change trivial
  `PT_01` rank from `4` to `16`; PT rank is an LU invariant, not a GL
  invariant or monotone.
- Coherent/monomial counterexample: `A=[[1,1],[1,2]]`,
  `T=(A^{x3})<2>_3` has full support 8 with values
  `[2,3,3,3,5,5,5,9]`, standard-basis `Q_M=1`; `(A^{-1})^{x3}T=<2>_3` so
  coherent `Q(T)=2`.  `Q_M` is not GL-invariant and not restriction-monotone.
- Wave-9 constants: `c^3=729/16`, bracket
  `3571652/10^6 < c < 3571653/10^6`, `c>3`, `c<4`, `c>sqrt(6)`,
  `theta^2=c`; binomial diagnostic `16^n C(2n,floor(2n/3))^3 < 729^n` for
  `n=1..12`; n=2 r=6 tri-colored sum-free witness valid with Pauli
  coefficients `[1,1,1,-1,-1,1]`.
- CA N=5 static/causal: Rule-150 polynomial order 3 (`P^3=1`); `T_1,T_2`
  distinct (support 32 each) with identical labelled matroid connectivity on
  all 1022 cuts; minimum depth over all 256 radius-one ECA rules is `1` vs `2`
  (cap 4 not hit).
- Moment-polytope gap: at the B-point both D_2 and W give `h(1/3)`; the
  polytope maximum for D_2 is `1 > h(1/3)`; identity
  `4d^3 - 27(d-1)^2 = (d-3)^2(4d-3)` verified for `d=1..60`.

### 2.2 Coherent obstruction lane

- Target table exact: `target_1..8 = 4,13,46,163,582,2076,7415,26483`
  (minimality checked on both sides); `27*1024^n > 64*729^n` for `n=3..8`, so
  `3*4^{n-1} > c^n` for every `n>=3` and the contraction/GR method cannot
  obstruct `n>=3` targets.
- Contraction lemma: for `T=T_kind^{x n}` contracting a duplicate output leg
  gives `Q_4(T) <= Q_3(S_kind,n)`; proof audited valid.  At `n=1`, contraction
  gives the algebra tensor; `H^{x3} S_trivial = 16<4>_3` and `S_pauli` is
  GL^3-equivalent to `M_2` (explicit Pauli representation verified on all 16
  products).  At `n=2`, `Q(T_pauli^{x2}) <= Q(M_4) <= 12 < 13`: target 13 is
  impossible for `T_pauli`.
- Base profiles `[4,4,16,4,16,4,4]`, support 16, singleton `4I_4`; crossing cut
  rank 16 equals support so rank = border rank = 16 (and `16^n` in powers).
- Geometric rank n=1 recomputed independently by exact dimension
  stratification over the 16 coordinate subsets: max component dimension 9
  for `T_pauli` (`GR=3`), 8 for `T_trivial` (`GR=4`), matching
  `GR_4(T_pauli^{x n})=3*4^{n-1}`, `GR_4(T_trivial^{x n})=4^n`; all-`n`
  dimension count verified for `n=1,2,3`.
- Fourier and PT certificates: Walsh support 16 with all coefficients 16
  (trivial) and 64 with `+8` (48) and `-8` (16) (Pauli); PT rank 4 vs 16.

### 2.3 Algebraic separation lane

- Universal profile `[d,d,d^2,d,d^2,d,d]` and all 14 cuts flat/balanced/
  concise/connected recomputed for 12 models (`C4`, `F_2^2` trivial/Pauli,
  `F_2^3` trivial/k1, `F_2^4` trivial/k1/k2, `Z_3^2` trivial/nondeg, `D4`,
  `Q8`, max order 16).  `Q`/`QZ3` fields handled exactly.
- Abelian PT rank block formula `rank(P) = d*d_alg^2 = d^2/|R|` with block rank
  `d/|R|` recomputed: C4 4; F_2^2 4 vs 16; F_2^3 8 vs 32; F_2^4 16,64,256;
  Z_3^2 9 vs 81.  Direct PT rank for nonabelian `D4` and `Q8` is 20 each.
- 11 same-order/same-profile pairs with distinct PT rank recomputed; PT
  charpoly first coefficients for `F_2^2` trivial are
  `1,-16,96,-256,256` and Pauli's polynomial differs.
- GF(2) cocycle classification: dimensions 4/10/21, beta-map ranks 1/3/6,
  kernels 8/128/32768; alternating form counts `{0:1,2:1}`, `{0:1,2:7}`,
  `{0:1,2:35,4:28}`; cocycle counts match exactly.
- Q(i) diagonal-unitary reduction at `F_2^2`: all 16 cocycles solved (8 beta=0
  to trivial, 8 beta-rank-2 to Pauli).  Walsh support distribution across all
  16 cocycles `{16:1, 64:9, 256:6}`; all 8 beta=0 cocycles have supports
  `{16,64,256}`, confirming +-1 gauge classes are finer than LU classes.
- 3-party algebra profiles `[d,d,d]` verified; rank-window arithmetic
  (`M_2^{oplus m}` exact `7m`, `C^4+M_2` exact 11, `M_3 in [17,27]`,
  `M_4 in [31,49]`) confirmed; class-K log sums `9r/7`, `5r/3`, `r` verified.

### 2.4 CA spacetime lane

- All 38 admissible `n in [4,60]` (`3` not dividing `n`): `P_n Q_n = 1` mod
  `S^n-1`, inverse residue mask, support `2k+1`, `rho(P_n)=1`,
  `rho(Q_n)=floor((n-1)/2)`, symmetry, `P_4=P_4^{-1}`, `P_n != Q_n` iff `n>=5`.
- Matched labelled spectra: `lambda_{P_n}(A)=lambda_{Q_n}(A)` on all 1022 cuts
  at `n=5` and all 16382 cuts at `n=7`; 172 declared Gram spot cuts (small side
  <=2 plus six size-3 cuts per `n`) satisfy flat rank/eigenvalue identities,
  0 failures.
- Resource separation and repeated execution: `rho(P_n^k)=k` for
  `1<=k<=min(6, floor((n-1)/2))` on declared `n`; extensive separation
  `A_min: 1 vs floor((n-1)/2)`, `Omega_min: 3n` vs `n(2 floor((n-1)/2)+1)`,
  ties without range cap honestly preserved.
- Additive radius-one BFS depths recomputed: `n=11:30, 13:20, 31:30, 32:15,
  64:31`; pinned all-deterministic `n={5,8,16,32,64}` where depth equals
  `rho(Q_n)`; exact only in the additive-linear radius-one class.

### 2.5 Matrix-multiplication connection lane

- Structural identities: `M_2 = T_2(C_3)` up to local maps, `K_4 = T_2(C_4)`
  up to party-0 bit swap, `M_2 x M_2 = M_4` exact under the Kronecker label
  reorder; `M_2` support 8, flattening ranks `[4,4,4]`.
- Slice block identity: rows permuted by `[0,2,1,3]` give `blockdiag(N,N)` with
  `N=[[c0,c2],[c1,c3]]`; `rank=2 rank(N)`, nonzero slice ranks 2 or 4, hence
  `R(M_2)>=5`.
- `Q(M_2)=2`: box `<2>_3 <= M_2` at subsets `[0,1],[0,3],[0,2]`; exhaustive
  n=1 monomial box search over all 3375 box families has maximum 2 (16 optimal
  boxes).  The rank-one slice argument for `<3>_3 <= M_2` impossibility was
  audited and is valid (at most one p covered by each of the A-rank-1 and
  C-rank-1 branches, insufficient for 3 indices).  `Q_bar(M_2)=3` cited KMZ.
- Strassen 7-term decomposition equals `M_2` exactly (`R<=7`); rank lower bound
  7 and border rank 7 cited from classical literature (Alder-Strassen /
  Strassen-Winograd / Landsberg).
- `omega` bracket `2 <= 74111/31250 < 3`; `2^omega < 8`.  Rectangular
  factorization `M_2 = <2,1,1> x <1,2,1> x <1,1,2>` exact after party-2 swap;
  `Q, Q~, R, R~` fail multiplicativity (`2>1, 4>1, 7<8, 2^omega<8`).
- Padding `M_2 x <1>` vs `Delta_4 x <1>`: both profile `[4,4,4,1,4,4,4]`,
  supports 8 vs 4.  GP8 `e_ab=2/3`, uniform class-K value 4 blind.
- Graph catalogue: `rank_S(T_2(G)) = 2^{#cut edges}` on 6 small graphs;
  mincut/maxcut/bipartiteness; `K_4` profile `[4,4,16,4,4,4,4]`; `D4,Q8`
  profile `[8,8,20,8,8,8,8]` with support 512; `U_3` profile `[3,3,3]`.

### 2.6 Geometry compression lane

- Slice spaces `W_pauli, W_triv, W_alt, W_std` all dimension 4 with all basis
  elements rank 4; Wedderburn `det P=-4`, `P^{-1} M_a P = I_2 x rho_a`.
- Symbolic rank identities: `det B(c) = (c0^2-c1^2-c2^2+c3^2)^2`; all 16 3x3
  minors divisible by `det X` with 8 nonzero; four cross-block 2x2 minors
  equal `X_ab^2`.  Rank sets: Pauli/std `{2,4}`, trivial/alt `{1,2,3,4}`.
- Fourier diagonalises `W_triv`; explicit rank-one element in `W_triv`;
  alternating twist `M_a^alt = s(a) D P_a D`, `W_alt = D W_triv D`.
- GF(3) compression classification over all 40x40 = 1600 kernel-line pairs:
  image dimension histogram `{3:64, 4:1536}`; max independent rank-one
  histogram `{0:576, 1:768, 2:256}`; D_3-type 3-space count **0**.
  The symbolic no-rank-three diagonal compression proof (Case A/B, char != 2)
  was audited line by line and is valid.
- `Q(T_pauli)=2`: box `<2>_4` terms `(0,0,0,0)` and `(1,2,3,3)` both +1;
  upper bound via rank forcing + compression obstruction.
- Rank loci for p=3,5,7 match closed forms
  `#rank2=(p-1)(p+1)^2`, `#rank4=p^4-1-#rank2`; minor constraint systems
  GF(3),GF(5) counts and quadratic-form ranks (10 for Pauli/std, 6 for
  trivial/alt, 3 for D3) recomputed.
- Matroid contraction identity exhaustive: 6561/6561/729 pairs all hold;
  evaluation-matroid catalogue types match; rank-generating polynomial formula
  brute-verified on `[2,2]+4 loops` and `[4,4]`.
- All 212 subspaces of `M_2(F_3)` (40/130/40/1 nonzero by dim), 25 distinct
  invariant rows and trace-orthogonal dual involution recomputed.
- Minrank/maxrank table recomputed (`2/4, 1/4, 1/4, 2/4, 1/3, 1/4`).
- Tensor-power minrank: `W_std^{x2}` equals `{I_4 x M_4}` after the fixed
  factor reorder (span equality, `I_4 x E_ij` rank 4); `W_triv^{x2}` is
  Fourier-conjugate to the full 16-dim diagonal space; minrank `2^n` vs `1`,
  regularised `nu(A_pauli)=2`, `nu(A_triv)=1`.
- `A_pauli` local equivalence `(S^{-1},S^T,S^T) M_2 = A_pauli` and
  `(F,F,F) A_triv = 16<4>_3` verified exactly.
- Minrank non-monotonicity witness: `T=|0>_A x E_00 + |1>_A x diag(0,1,1,1)`
  has A-slice minrank 1; restriction by `diag(0,1,1,1)` on party B has slice
  minrank 3; minrank fails normalization on `D_r`; no new spectral point.

### 2.7 Q2 cross-check

- Slice normal form `Q0^T S_c Q1s = 2 (X_c x I_2)` for all four c verified
  exactly (with the q2_proof Pauli `ZX=[[0,1],[-1,0]]` convention); `det Q0`,
  `det Q1s` nonzero; box `<2>_4 <= T_pauli` terms verified.
- Naive singular-span inference refuted exactly: rank-one `A0,A1,A2` are
  independent but `A0+A1+A2=[[1,1],[1,0]]` has determinant `-1`.
- `Q(T_pauli)=2` is now supported by four converging routes: q2_proof Case
  A/B, q2_adv dim-B/rank(R) split, geometry_compression compression theorem,
  and mm_connection `Q(M_2)=2` + coherent_obstruction contraction lemma.

## 3. Verdict ledger summary

The ledger (`results.json -> verdict_ledger`) covers committed Wave-1 target
claims across the six audited lanes plus q2 cross-checks.  Counts are reported
in `summary.verdict_counts` (confirmed / qualified / refuted / open).

No committed target claim was refuted.  `refuted = 0`; non-primary
search-index summaries claiming `Q(M_2)=3` or `4` were already refuted inside
the target lanes and are confirmed as refuted here.  Qualified entries record
external-theorem dependence (KMZ/Strassen/Winograd/Landsberg/WZ/Kleinberg),
unrefereed preprints (VZ26, Alman-Li), finite-cap scope, or claims not
independently recomputed in this lane (e.g. R18COMP-08, R18COMP-15).  Open
entries preserve the k=4 matched-pair route.

## 4. Discrepancies and qualifications

1. **KMZ version numbering** (D1): coherent_obstruction cites CCC 2020 LIPIcs
   169 Article 35 Theorem 17/12; the final published version is Discrete
   Analysis 2023:1 (arXiv:2002.09472v3, DOI 10.19086/da.73322), where the
   same facts are Theorems 1, 2, 3, 5.  The inequality is confirmed.
2. **Q(T_pauli) open item resolved** (D2): coherent_obstruction lists
   `Q(T_pauli) in {2,3}` open.  mm_connection proves `Q(M_2)=2`, and
   coherent_obstruction's own Lemma 2 gives `Q(T_pauli)<=Q(M_2)=2`; box gives
   `>=2`.  Consistent with geometry_compression and both q2 lanes.
3. **q2_adv reconciliation** (D3): q2_adv's D1 (q2_proof uncommitted) and D4
   (search summary claiming subrank 3) are reconciled: q2_proof is committed
   and agrees; `Q(M_2)=2` is now proved while KMZ gives only `Q_bar(M_2)=3`.
4. **M_2 label convention** (D4): mm_connection uses third label `2k+i`;
   geometry_compression uses `2i+k`.  Related by a local transpose/permutation
   on party 2 (GL^3-equivalent); ranks, profiles and subrank agree.
5. **Omega freshness** (D5): `omega < 2.371552` (VVWXZ24) confirmed; a 2025
   SODA bound `omega < 2.371339` supersedes the numeric upper only; the
   bracket `2 <= omega < 3` and `2^omega < 8` is unchanged.
6. **Kleinberg premiss** (D8): arXiv:1605.08416v1 is a single unrefereed
   version titled "in characteristic 2"; the monomial rate is conditional.
7. **Unrefereed 2026 preprints** (D9): VZ26 and Alman-Li recorded as such.
8. **Finite-field projective normalisation** (D7): the 25-row invariant tally
   of `M_2(F_3)` subspaces reproduces only with projective proportionality
   over `F_3`, not over `Q`.

## 5. Primary-source provenance checks

Exact URLs, versions, DOIs and theorem numbers are recorded in
`results.json -> primary_sources`.  Highlights:

- CVZ `arXiv:1709.07851v3` (26 May 2018; JAMS 36(1) 2023 31-79, DOI
  10.1090/jams/996): Theorem 1.1, Example 1.4, Definition 1.5, Proposition
  1.6, Theorem 3.30, Corollary 3.31, Corollary 5.7, Example 4.8 (fetched HTML
  response `my0smksfybu0a1`).  W value `(27/4)^{1/3}` and entanglement-polytope
  formula confirmed from the primary text.
- KMZ `arXiv:2002.09472v3` / Discrete Analysis 2023:1 (DOI 10.19086/da.73322),
  Theorems 1, 2, 3, 5; CCC 2020 version DOI 10.4230/LIPIcs.CCC.2020.35 has
  different theorem numbers (fetched PDF response `my0skirxlp5eje`).
- Kleinberg `arXiv:1605.08416v1`: upper `6*C(n,floor(n/3))` (search response
  `my0smcl2vwh0m5`); unrefereed v1.
- Landsberg `arXiv:math/0407224v3`, JAMS 19(2) 2006 447-459, DOI
  10.1090/S0894-0347-05-00506-0: border rank of 2x2 matrix multiplication is
  seven (search response `my0smrfhzwu7hr`).
- VVWXZ24 `arXiv:2307.07970`, SODA 2024 DOI 10.1137/1.9781611977912.134:
  `omega < 2.371552` (search response `my0sn3yt6yjzn8`).
- Wigderson-Zuiddam, Bulletin AMS (2026) DOI 10.1090/bull/1880, Theorem 4.22:
  `Q~(MM_m)=m^2` (search response `my0smeom1h5xb3`; original Strassen 1987 not
  directly fetched).
- CVZ_GRAPH `arXiv:1609.07476`: `q(T(G)) = mincut(G)` (search response
  `my0sn7ffqnbimm`).
- AAJT/CKW metadata: accepted from committed `round18_heterodox`; not
  refetched in this lane (qualified).

## 6. Open risks and honest negatives

- Symbolic proofs were read and finite certificates recomputed, not formalized;
  human review of the compression theorem, q2 case analyses and all-`n`
  dimension counts remains advisable.
- External literature theorems are not reproved; unrefereed preprints and
  search-index summaries are not adjudicated.
- Bounded caps certify finite facts only (`d<=16`, 1600 GF(3) classes, 212
  `M_2(F_3)` subspaces, CA spectra n=5,7 exhaustive and BFS `n<=64`, p=3,5,7
  rank loci, target table `n<=8`).
- No new mathematical result is claimed by this lane; it is an independent
  verification and verdict-ledger audit.  Any promotion of the audited claims
  remains subject to the coordinator's integration and human review.
