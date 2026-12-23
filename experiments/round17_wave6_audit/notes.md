# Round-17 Wave-6 independent audit lane (`R17W6AUD-`)

Fresh, time-bounded, independent proof/source/novelty audit of the two
committed Wave-6 lanes at HEAD `4a9585b`:

- `experiments/round17_endpoint_exact` (16 claims, 14 checks)
- `experiments/round17_spectral_status` (10 claims, 10 checks)

Owned paths of this audit lane are only
`experiments/round17_wave6_audit/` and `tests/test_round17_wave6_audit.py`.
Sibling lanes are read as committed JSON/TSV/manifest/notes/source text data
only; there are **no sibling imports**.  All arithmetic is exact (`int`,
`Fraction`, `Q(i)`, `Q(sqrt(2), i)`, exact polynomials in `eps` over `Q(i)`);
there are no floating-point literals, no numpy/scipy, no randomness and no
wall clock in this lane.

---

## 1. Provenance and primary sources

Startup `web_search` was executed before any lane edit: provider `openai`,
response ids `my0gcljtko67au` and `my0gcpyusbc89s`.  Follow-up search
`my0gi3nt6stkia` and primary-page fetches (recorded in `results.json`) were
performed before writing the lane files:

| source | exact version / URL | verified theorem statements |
|---|---|---|
| CVZ | arXiv:1709.07851v3 (26 May 2018), JAMS 36(1) (2023) 31-79, DOI 10.1090/jams/996; `https://arxiv.org/html/1709.07851v3` | Thm 1.1 (spectral theorem), Prop 1.6 (`Q~=min`, `R~=max`), Ex 1.4 (gauge points), Thm 3.19 (lower quantum functional superadditive/supermultiplicative and degeneration-monotone), Thm 3.30 / Cor 3.31 (singleton quantum functionals universal spectral points), Cor 5.7 |
| VZ26 | arXiv:2611.34664v1 (25 Nov 2026); `https://arxiv.org/html/2611.34664v1` | Thm 1.1 (=3.1) closed interval `Delta(T)=[Q~(T),R~(T)]`, Thm 1.3 (=2.10), Thm 1.9 (=6.8) laminar upper quantum functionals are spectral points, Def 2.3, Thm 2.4, Prop 5.1, Thm 5.4, Cor 6.12, Prop 2.15 (cites Strassen Prop 3.3), Section 1 non-multiplicativity of `R~`, `Q~` with `<2,2,2>=<2,1,1>x<1,2,1>x<1,1,2>`, `R~(2,2,2)<8`, `Q~(2,2,2)=4`, `Q~(2,1,1)=1` |
| BCFLN | arXiv:2604.18283v2 (18 Sep 2026); `https://arxiv.org/html/2604.18283v2` | Lemma 2.17, Prop 3.2 (`E_theta<=E^theta<=M^theta` laminar), Cor 3.5 (Kempf-Ness), Prop 3.8 (`S_p`), Lemma 3.9 determinant bound, Cor 3.10, Thm 3.1, Thm 3.14, Def 4.1 (`T_lq`), Prop 4.3 extension, Thm 4.24 (`W_4 in T_lq`), Prop A.1 Eq. (A.2), App B, Claim D.3 |
| CGZ | arXiv:2212.01668v2; SIAM J. Matrix Anal. Appl. (2023), DOI 10.1137/22M1543276; `https://arxiv.org/html/2212.01668v2` | Section 1.2 prose: `c_k=k/(k-1)^((k-1)/k)=2^{h(1/k)}`, `Q(W_k^{boxtimes N})=c_k^{N-o(N)}` (citing Strassen 1991); `c_4 approx 1.75477`.  This is prose, not a numbered theorem |
| SDW26 | arXiv:2601.21553v2 (2 Oct 2026, FOCS 2026); abs `my0ghonf69omva`, HTML `my0gi85e2xt9uv` | Theorem I.1 (PDF Thm 1.1): `F_theta(t)=zeta^theta(t)` for every complex tensor `t` and `theta in Theta=P([d])`; upper support functional equals the singleton quantum functional |
| ALP26 | arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026); `https://arxiv.org/html/2604.01386v2` | Prop 1.9 (informal) and Thm 3.22 (4-mode `T_{p,q}` spectral point outside quantum functionals even with grouping), Cor 8.7 (edge support functionals universal over arbitrary fields), Prop 8.15 (regularised lower support `tilde zeta_theta = zeta^theta` on edge `Theta(kappa)` for 3-mode tensors), Thm 1.1 |
| Alman-Li | arXiv:2605.21738v2 (CCC 2026, LIPIcs vol. 383); `https://arxiv.org/html/2605.21738v2` | Thm 1.1 asymptotic sum inequality, Thm 1.2 (`R~(cw_2)=3 => omega=2`, attributed to Coppersmith-Winograd), Thm 1.3 (`R~(cw_2)<3.931`), Thm 1.4 general `d>=3` bound |
| STR88 | J. Reine Angew. Math. 384 (1988) 102-152, DOI 10.1515/crll.1988.384.102 | paywalled original; Prop 3.3 extension cited by VZ26 Prop 2.15 (BCFLN Prop 4.3 text displays "Prop. 3.1.1"), Thm 3.8, Eq 3.10, Cor 6.6-6.8 cited via CVZ/VZ26 |

Source notes: (i) one web-search snippet misnumbered Alman-Li v2 Theorem 1.2;
the primary HTML confirms the lane's citations (`D8`).  (ii) BCFLN Prop 4.3
and VZ26 Prop 2.15 cite different Strassen numbers for the same extension
theorem (`D6`).  (iii) CGZ's `Q~(W_n)` formula is Section 1 prose relying on
Strassen 1991, not re-proved by CGZ.  (iv) 2026 preprints are unrefereed;
versions are pinned above.  (v) The novelty search is bounded and no priority
claim is made.

---

## 2. Audited target artifacts at HEAD `4a9585b`

Both target manifests are self-consistent: results SHA-256/byte lengths and
all `source_sha256` entries match the committed files; `claims.tsv` has a
9-column header, unique ids, allowed statuses, 16+10 rows, and manifests
record 14+10 passing checks.  Target results JSON contains no floats; AST
scans of target sources find no float/complex literals, no numpy/scipy, no
RNG/clock and no cross-lane imports.  Tasking counts (endpoint 16 claims /14
checks; spectral 10/10) match the committed artifacts.

---

## 3. Endpoint exact recomputation

All small certificates were rebuilt from independent tensor constructors in
`core.py` (no sibling import):

- `K_4_trace4`: support 16, profile `[4,4,16,4,4,4,4]`, max cut rank 16 =
  support giving `R~(K_4)=R(K_4)=16`; `<2>_4 <= K_4` verified both with the
  notes subsets `[[0,1],[0,3],[0,3],[0,2]]` and with `[[0,3]]^4` (the target
  results do not emit this box record, `D7`).
- `OA_plus/OA_minus`: support 16, profile `[4,16,16,4,16,4,4]`; the lane's
  `<3>_4` box subsets give exactly the three terms `(0,2,2,3)`, `(1,0,1,1)`,
  `(2,1,3,0)` with coefficient `+1` in both tensors; `2|2` cut rank 16 vs
  `<4>_4` `2|2` rank 4 certifies `<4>_4` impossible, so `Q(OA)=3` and
  `Q~ in [3,4]`; support = max cut rank = 16 gives `R~=16`.
- `T_trivial/T_pauli`: support 16, profiles `[4,4,16,4,16,4,4]`, `<2>_4`
  boxes, `R~=16`; `<4>_4` excluded by invertibility/cut-rank 16 argument, so
  single-copy `Q in {2,3}`.
- `T_rect/T_rect_conj`: support 4, profile `[2,2,4,2,4,2,2]`, min cut 2,
  max cut 4; no `<2>_4` restriction by the invertibility/cut-rank-4
  contradiction; `R~=4`, `Q=1`, `Q~ in [1,2]` sharpened by degeneration.
- `W_4`: profile `[2,2,2,2,2,2,2]`, flat at non-singleton masks `[3,5,9]`,
  non-flat at singleton masks, not balanced.
- Exact `Q(i)((eps))` polynomial degeneration recomputed for both rectangle
  conjugates with `A_1=A_2=A_3=[[1,1],[0,eps]]`,
  `A_4=[[1,-1],[0,-eps]]`: constant term vanishes; `eps^1` support is the
  four one-excitation coordinates with coefficients `-i,-i,-2-i,-2-i`
  (`T_rect`) and `i,i,-2+i,-2+i` (`conj`), diagonal scaling to `W_4` verified.
  Bracket `7/4 < 4/3^(3/4) < 9/5` certified by `7^4*27=64827 < 65536=256^2`
  and `9^4*27=177147 > 160000=5^4*256`.
- Exhaustive n=1 monomial box search reproduced `T_trivial 2`, `T_pauli 2`,
  `OA_plus 3`, `OA_minus 3`, `K_4 2`, `T_rect 1`.
- `D4`/`Q8`: support 512 each, profile `[8,8,20,8,8,8,8]`, mask 5 non-flat.
  Group axioms, one-dimensional character orthonormality, regular character
  decomposition, 2-dim irrep norm/span rank 4, homomorphism property, and the
  trace identity `sum_rho d_rho chi_rho(g)=8 delta_{g,e}` on all `8^4=4096`
  tuples were checked exactly.  This proves the Fourier/Wedderburn block
  identity: `T_G` is locally GL-equivalent to four 1-dim blocks and the
  2-dim block `(2/8)K_4`, so for every universal spectral point
  `phi(T_G)=4+phi(K_4)` (using local GL scalar invariance).  Consequently
  `R~(D4)=R~(Q8)=4+R~(K_4)=20` exact and
  `Q~(D4)=Q~(Q8)=4+Q~(K_4) in [6,8]`.  Independently, normalised Fourier
  matrices `F_G` over `Q(sqrt(2),i)` were constructed and verified unitary;
  `U=F_Q8^dag F_D4` is unitary (local unitary equivalence).
- GIT checks: `T_rect` and `<2>_4` are balanced (all singleton marginals
  `I/2`); their cut profiles differ; the external Kempf-Ness polystability
  no-go is valid over C.

### 3.1 Refutation of the monomial box packing bound (D1)

Target claim `R17EXACT-06` asserts that every monomial box restriction of
`T_trivial^{otimes n}` or `T_pauli^{otimes n}` has size `r<=2^n` (notes
Theorem D; `r^2<=4^n`).  This is **false**.  At `n=2` (local labels
`F_2^4`), the coordinate sets

- `S_1 = X = [0,1,2,4,8]`
- `S_2 = Y = [0,6,9,14,13]`
- `S_3 = S_4 = W = [0,7,11,10,5]`

contain exactly five support terms of `T_trivial^{otimes 2}` and of
`T_pauli^{otimes 2}`:

`(0,0,0,0)`, `(1,6,7,7)`, `(2,9,11,11)`, `(4,14,10,10)`, `(8,13,5,5)`

with all four coordinate projections of size 5 and nonzero coefficients.
Hence `<5>_4` is a restriction of both tensors and `r=5>2^2=4`;
`r^2=25>16=4^2`.  The lane proof fails because a collision `a+b=a'+b'` need
not have its sum in the chosen box `W` (and translate disjointness itself
fails for valid larger matchings).  Consequence:
`Q~(T)^2 = Q~(T^{otimes 2}) >= Q(T^{otimes 2}) >= 5`, so
`Q~(T) >= sqrt(5) > 2` for both `T_trivial` and `T_pauli`; the interval
`[2,4]` can be sharpened to at least `[sqrt(5),4]`.  The other clauses of
claim 06 (`Q~ in [2,4]`, `R~=16`, single-copy `Q in {2,3}`, n=1 max 2)
remain true.

### 3.2 Endpoint data-field bug (D2)

`results.json.git_no_go.T_rect_singleton_ranks` stores `ranks[:4] =
[2,2,4,2]`, which includes the `2|2` cut mask 3 (rank 4) and is not the
four singleton cuts.  The true singleton masks `[1,7,11,13]` have ranks
`[2,2,2,2]` and are flat.  The prose theorem is true; the stored field is
mislabeled/wrong.

---

## 4. Endpoint analytic verdicts (16 claims)

Replicated without material issue: `01,02,03,04,05,07,08,09,11,12,15`.
Replicated with qualification: `10` (external GIT; D2 data bug),
`13` (uses committed `U_3=cw_2` identification + Alman-Li Thm 1.2;
conditional), `14` (flat-entropy wording loose for unequal local dims),
`16` (STR88 paywalled; CGZ formula prose; D6).  Partially refuted: `06`
(D1; packing clause false, rest true).  No endpoint claim is fully refuted
and none is underdetermined at claim level.

---

## 5. Spectral status exact recomputation

- `k=3`: canonical masks `[1,3,5]` equal party masks; CVZ Thm 3.30/Cor 3.31
  gives `F~_theta=F_theta=F^theta` universal spectral point.
- Normalisation on `<r>_k` (k=3,4, r=1..4), `a1` profile `[1,4,4]`,
  `a1^{x2}` profile `[1,16,16]`, `a1+a2` profile `[5,5,8]`, `tx/ty/tz`,
  products and direct sums all recomputed exactly.
- `S_1_5`: profile `[2,4,2,2,4,2,2]`, balanced, flat masks `1,7,11,13`,
  non-flat `3,5,9`; mask 3 spectrum `(2/5,2/5,1/10,1/10)`; exact reduced
  `2^{10H}=5^{10}/64`; bracket `17/10 < H < 9/5` certified.  (`D5`: notes
  prose wrote unreduced `4^8=65536`; results store the correct `64`.)
- `Q_12_13`: profile `[2,4,4,2,4,2,2]`, balanced, mask 3 spectrum
  `(4/13,4/13,4/13,1/13)`, `2^{13H}=13^13/2^24`; bracket `9/5<H<19/10`.
- Determinant bounds: `S`: `det D=4`, `||S||^2=10`, `c=16/10^4=1/625`;
  `Q`: `det D=128`, `||Q||^2=52`, `c=128^2/52^4=64/13^4`; both `<1/256`.
  Q saturates BCFLN Prop A.1 Eq. (A.2) optimizer at `gamma=12/13`;
  `13^13=302875106592253<2^50=1125899906842624` proves
  `F_theta(Q)=13*2^{-24/13}<4=F^theta(Q)`.
- Finite powers: `c_n=c_1^{n d^{n-1}}`, `n=1,2` exact comparisons;
  `S^{x2}` profile `[4,16,4,4,16,4,4]`, rank 16, spectrum pairwise products,
  exact entropy additivity integer identity verified.
- Choi: `M=[[1,2],[2,1]]`, `M^{circ 2}=[[1,4],[4,1]]`, `det=-15`,
  ranks of powers `2,4,8`; `M1=[[1,1],[1,1]]` rank 1 and `T_{M1}` flat with
  spectrum `(1/4,1/4,1/4,1/4)`; `T_M` non-flat with `(2/5,2/5,1/10,1/10)`.
- Qualification counterexample to the unqualified Theorem 4 iff (`D3`):
  `M=[[1,0],[0,1]]` gives `T_M=|0000>+|1111>` locally `<2>_4`, flat AB
  marginal of rank 2/probs `(1/2,1/2)`, while `rank(M^{circ 2})=2`.
- Candidate no-gos recomputed: filter entropy monotonicity failure
  `H(4/5,1/5)<1 -> H(1/2,1/2)=1`; `sqrt(40)>6`; pointwise min/max defects;
  convex defect `-1/4`; `sqrt(12)>2+sqrt(2)` (`36>32`).
- Cyclotomic unitaries: `H_2` unitary over `Q(sqrt(2),i)`, normalised 4x4
  DFT and SWAP unitary over `Q(i)`.  Independent Fourier construction
  `F_G` over `Q(sqrt(2),i)` and `U=F_Q8^dag F_D4` unitary (D4/Q8 LU).
- Declared pairs: rebuilt T1/T2 m=1,2 profiles match committed data; uniform
  exponents `20/7`, `16/7`, `8/3`, `18/7`, `4` and `5242880^{1/7}>2^{18/7}`
  verified.  `Delta_4/M_2` 3-tensor profile remains cited Wave-4 data.

---

## 6. Spectral analytic verdicts (10 claims)

Replicated: `02` (Fekete/axioms/sandwich), `05` (determinant bounds and Q
tightness), `06` (finite-power strictness; limit open), `07` (candidate
no-gos), `10` (cyclotomic unitaries and open ledger).  Replicated with
qualification: `01` (source table; D4/D6), `03` (k=3 gap only, not spectrum
exhaustion), `04` (full-rank-flat qualifier required, D3; orbit-closure
limit sketch), `08` (item (vi) misattributes regularised support identity to
SDW26, D4), `09` (LU independent; Delta_4/M_2 cited data).  No spectral claim
is refuted or underdetermined at claim level.

---

## 7. Registers

Discrepancies `D1-D8` (see `results.json.discrepancy_register`): D1 packing
refutation, D2 T_rect singleton-ranks field, D3 Theorem 4 full-rank
qualifier, D4 regularised support attribution, D5 S entropy prose factor,
D6 Strassen Prop 3.1.1 vs 3.3, D7 missing K4 box in target results, D8
search-summary misnumbering (no lane error).

Qualifications `Q1-Q14` record proof scopes (symbolic Wedderburn vs 4096
expansion, squeeze inputs, degeneration monotonicity/external W_n theorem,
GIT externality, conditional `U_3=cw_2` reduction, Fekete/superadditivity
proof detail, orbit-closure sketch, determinant-bound inputs, finite-power
vs limit, independent D4/Q8 unitary, k=3 scope, uniform-theta rank products,
source-verification scope).

Open risks `R1-R8`: maximal monomial box sizes / true `Q~(T_trivial)` still
open above `sqrt(5)`; target lanes not edited; symbolic nature of Wedderburn
identity; orbit-closure argument; unrefereed 2026 preprints; external
theorems not re-proved; bounded novelty/no priority; cited Wave-4 profiles.

---

## 8. Verdict ledger and novelty

26 target claims audited: 16 `replicated`, 9 `replicated_with_qualification`,
1 `partially_refuted` (`R17EXACT-06`, D1), 0 `refuted`, 0 `underdetermined`
at claim level.  Every recomputed finite certificate matches the target
arithmetic except the documented data-field bug D2 and the refuted packing
clause D1.  Bounded novelty verdict: this lane is a verification/refutation
audit only; no priority is claimed, including for the elementary
`Q~>=sqrt(5)` lower-bound improvement; no new asymptotic theorem or
separator is produced.

## 9. No-substitution, static and determinism audit

Own sources import only stdlib and this package; AST scans find no
float/complex literals, no forbidden imports and no sibling imports.  Target
lanes are opened only for SHA-256, JSON/TSV parsing and AST text inspection.
Core recomputation is deterministic (two independent calls give identical
canonical JSON); `manifest.json` records results and owned-source hashes, and
`tests/test_round17_wave6_audit.py` re-checks hashes, determinism,
recomputations, registers and static properties.

## 10. Post-audit target remediation (after Wave-6 integration)

Target lanes repaired: endpoint `R17EXACT-06` packing clause replaced by the
n=2 exact `<5>_4` box counterexample (X=[0,1,2,4,8], Y=[0,6,9,14,13],
W=[0,7,11,10,5], S3=S4=W; r=5>4; Q(T^2)>=5; Q~ in [sqrt(5),4]); `sed`
T_rect singleton ranks corrected to [2,2,2,2] (mask list 1,7,11,13); K4
`<2>_4` box certificate added to results; notes/claims/table/open ledger
updated; spectral_status claim04 full-rank-flat qualifier added, claim08
support-functional scope corrected (SDW upper zeta=F_theta only for theta in
P([d]); ALP Prop 8.15 3-mode only), S entropy prose corrected to
`(5^10,4^3,10)`. Both target lanes rerun with 0 check failures and tests
passing; audit historical discrepancy register/pre-remediation verdict ledger
retained for provenance.
