# Round-18 wave-3 lane `round18_heterodox3` — independent heterodox/adversarial audit

Owner: `round18-heterodox3` · prefix `R18HET3-` · round 18 ·
directory `experiments/round18_heterodox3/` ·
runner `python3 -m experiments.round18_heterodox3.run_all` ·
tests `python3 -m pytest -q tests/test_round18_heterodox3.py` ·
base/audited head `c1ff9c7`.

This is the continuing standing independent heterodox auditor for goal
`my0rmxio-n1hkoc`.  It owns only `experiments/round18_heterodox3/**` and
`tests/test_round18_heterodox3.py`.  Committed sibling lanes and root
documents are read at most as text/JSON/TSV (hashed in `manifest.json`),
never imported, executed or edited.  All central arithmetic is exact:
Python `int` and `fractions.Fraction`, GF(2) bit-mask cyclic polynomials,
exact GF(4) arithmetic tables and exact rational matrix ranks/Gram matrices.
There are no floats, RNG, clocks, third-party libraries or sibling imports.
Bounded finite computations certify finite facts only and carry declared
caps.

---

## 0. Short verdict

The Round-18 Wave-1/2/3 program contains substantial finite mathematics and
several honest no-gos, and one **major new error** was found in a newly
integrated lane:

1. **Major refutation: `geometry_monotones` OA tensors are wrong.**  Its
   `core._gf4_mul` is not a field multiplication: `1*1=3`, `2*2=2`, and
   `omega*i = i` for every `i`, so `tensor_OA(False)` is literally
   `T_trivial` (`(i,j,i^j,i^j)` with all +1 coefficients).  Consequences:
   - standard GF(4) `OA_plus` and `OA_minus` have canonical profile
     `[4,16,16,4,16,4,4]` (all flat), **not** `[4,4,16,4,16,4,4]`;
   - `R18GEOM-03` ("five-tensor labelled bipartite blindness") is **refuted**
     for the standard OA tensors;
   - `R18GEOM-02` OA slice-algebra table is **refuted**: both true OA tensors
     have slicing `(0,1|2,3)` `dim L = 16`, `dim A = 16`, centre 1, trace-form
     rank 16, generation degree 1 (`Mat_4`), not `C^4` vs `Mat_4`/degree 3;
   - true OA partial-transpose rank is `16` for both (the claimed "new exact
     PT rank `10` for OA_minus" is a bug artifact);
   - `R18GEOM-10` (N3/isospectral ledger) and the OA entries of
     `R18GEOM-07/11/12` are infected; the non-OA parts survive.
   This conflicts directly with `R18MM-13`, `R18GAUGE-11` and
   `R18SPF-02/03`, which correctly use `[4,16,16,4,16,4,4]` for OA.
2. **`Q(T_pauli)=2` and `Q(M_2)=2` are robust.**  All five committed routes
   agree; the minimal-gap route is the contraction route:
   `Q(M_2)=2` by the two-cover rank/Sylvester argument (elementary linear
   algebra over any field, no compression case split), plus the exact Pauli
   algebra GL^3-equivalence `S_pauli ~ M_2` and the certified box
   `<2>_4 <= T_pauli`.  The new quadratic-bound route is an independent
   minimal-external-dependency route; its only soft step is the standard
   Zariski-density generic-basis lemma over `F(T)`.
3. **Quadratic exact-subrank bound and `Q(M_r)` audited.**  The elementary
   proof of `Q(b,a,c) <= (a+1)bc/(b+c)` and `Q_r <= r(r+1)/2` (strict `-1`
   for even `r`) is sound modulo the standard generic-basis lemma.  Exact
   matching witnesses verify `Q(M_2)=2`, `Q(M_3)=6`, `Q(M_4)=9` with no
   extra support terms inside selected subsets; `Q(M_8)` in `[21,35]`,
   `Q(M_16)` in `[45,135]`, etc.  The bound is not cyclic-symmetric in
   rectangular format: for `(b,a,c)=(2,100,2)` it gives `101`, while the
   minimum over cyclic rotations is `100/17`.
4. **Coherent construction / Theorem 2.**  The `coherent_audit` counterexample
   to the forward proof lemma is exact; Theorem 1 converse and both `n=2`
   boxes (size 6) are exact.  Proposed Theorem 2 (`Q(T_omega)<=N/2`) is open,
   and **endangered at `N=16`**: the quadratic bound gives
   `Q(T_pauli^{x2}) <= 9 > 8 = N/2`; constructing `<9>_4` would refute
   Theorem 2, current lower bound is 6.
5. **CA spacetime separations are coordinate/presentation statements.**
   `B(T_P)=B(T_Q)` is a duality identity; all displayed cost formulas
   (`rho`, range-capped depth, `Omega`, `W_R`, `X_A`, `D_1`) are
   generator-dependent and range-weighted.  Unit decimation maps
   `supp(Q_n)` to the radius `floor((n-1)/3)` ball; at `n=5` the matched pair
   is the same abstract boundary tensor under cell relabeling (both min radii
   1; standard 1 vs 2 is artifact); at `n=11` ordering flips; for
   `N=8,16,32,64` shared Q-optimal gaps are `[1,0,1,0]`.  Separately
   minimizing over cyclic generators leaves only the **static support-radius**
   divergence `1` vs `floor((n-1)/3)` (slope `1/3`), with no operational
   bridge; `V_min=n`, unconstrained depth 1 and depth-1 memory 0 tie.
   Strongest honest statement: a presentation-complexity benchmark, not an
   intrinsic causal-complexity separation.
6. **`Q~`/moment-polytope/operator-algebra: mixed.**  Exact `Q(M_2)=2`,
   `Q(M_3)=6`, `Q(M_4)=9` and Pauli obstructions `n<=5` are genuine finite
   content.  `Q~(T)>c iff target_n attained` and `E_theta` determined by
   `M/Delta` are **definitional/CVZ identity**; `M/Delta` strictness is
   conditional on unrefereed `arXiv:2503.22633v1` Theorem 1.4; slice-algebra
   and 111-algebra invariants are diagnostic/no-go only (non-monotone,
   non-GL-invariant; type-functionals forced to value 4 on the catalogue).
7. **Verdict ledger:** 33 committed target claims adjudicated; refutations
   `R18GEOM-02/03/10` (plus stale root entries qualified/outdated);
   confirmations for the two-cover/quadratic `Q(M_2)=2` and contraction
   `Q(T_pauli)=2` routes, CA unit decimation, sparse/reversible-linear
   audits, Theorem 1 lemma refutation, moment certificates and operator
   values.

---

## 1. Scope, exact arithmetic, primary provenance

Audited committed artifacts (read-only text/JSON/TSV, SHA-256 in
`manifest.json`): `ROUND18_BRIEF.md`, `round18_heterodox`,
`round18_heterodox2`, `round18_wave1_audit`, `round18_coherent_audit`,
`round18_ca_bridge_audit`, `round18_coherent_algebra`,
`round18_gauge_reformulation`, `round18_spectral_frontier`,
`round18_geometry_monotones`, post-audit `round18_coherent_construction`,
`round18_mm_connection`, `round18_q2_proof`, `round18_q2_adv`,
`round18_geometry_compression`, `round18_algebraic_sep`,
`round18_ca_spacetime`, `round18_ca_bridge`,
`round18_coherent_obstruction`, and root `claims.tsv`.

Startup web activity (before lane edits): `web_search` response ids
`my0ttk8ynsbqno` (KMZ/subrank), `my0ttk9ekltjbo` (moment polytope),
`my0ttk9jmcmagx` (CVZ); `fetch_content` response ids `my0tuwm6v0km1p`
(CVZ ar5iv), `my0ttnzj35v27s` (KMZ ar5iv v3), `my0ttncltgyt19`
(2503.22633v1 HTML).  Exact URLs, versions, DOIs, theorem labels and quote
SHA-256 in `results.json.primary_sources`.

Primary facts verified directly:

- **CVZ17** `arXiv:1709.07851v3` (26 May 2018), JAMS 36(1) (2023) 31-79,
  DOI `10.1090/jams/996`: Example 1.4 gauge points `zeta_(i)(f)=dim V_i`;
  Proposition 1.6 `Q~(a)=min xi(a)`, `R~(a)=max xi(a)`; and explicitly
  `E_theta(t)=sup_{g in GL} sum theta H(Tr_i g.t)` equals
  `sup{sum theta H(lambda^(i)) : lambda in Delta_t}` (entanglement-polytope
  optimisation, Section 1.3).  This supports the definitional critique of
  `R18GAUGE-02`.
- **KMZ20** `arXiv:2002.09472v3` (26 Apr 2023), Discrete Analysis 2023:1,
  DOI `10.19086/da.73322`: Theorem 1 `Q(T)<=GR(T)<=SR(T)`, Theorem 2
  `Q_bar<=GR`, Theorem 3 formula for `Q_bar(<e,h,l>)=GR(<e,h,l>)`; fetched
  v3 states the prior CLVW bound is `Q(<m,m,m>)<=m^2-m` (a CCC 2020 search
  snippet showed `m^2-m+1`, recorded as version note).
- **VBCLNWZ25** `arXiv:2503.22633v1` (28 Mar 2025; unrefereed v1, no
  journal reference): Theorem 1.4 `p_c=(u_2|u_{c-1}|u_c) in Delta(U_c)`
  and `notin Delta(M_n)` for `n^2-n+1<c<=n^2`; for `n=2,c=4`
  `p_4=(1/2,1/2,0,0|1/3,1/3,1/3,0|1/4,1/4,1/4,1/4) notin Delta(M_2)`;
  Section 1 states `Delta(U_4)` equals the full Kronecker polytope using
  tensor scaling and VW17 vertices; Theorem 1.9 and Proposition 2.7 also
  present.  All `M/Delta` strictness claims remain conditional on this
  unrefereed source.
- **Unfetched/carried:** Hexagon `2612.04515v1` (provenance pointer only,
  not used), VZ26 `arXiv:2611.34664v1`, BCFLN26 `arXiv:2604.18283v2`,
  Kleinberg `arXiv:1605.08416v1`, Strassen 1988/1991 via CVZ17.

---

## 2. `Q(T_pauli)=2`, `Q(M_2)=2`: route audit and minimal gaps

Exact in-lane certificates (`reports.q2_routes`, check C03):

- Pauli matrices `I,Z,X,ZX`: all 16 products `P_aP_b=omega(a,b)P_{a^b}`,
  all 64 trace identities `tr(P_aP_bP_c)=2 omega(a,b)omega(a^b,a^b)
  delta_{c,a^b}`, basis rank 4; contraction of `T_trivial`/`T_pauli`
  on leg 3 by the all-ones covector gives exactly `S_trivial`/`S_pauli`.
- Boxes: `<2>_4 <= T_trivial, T_pauli` and `<2>_3 <= M_2` (bijective
  matching in all legs); both `n=2` boxes (construction/obstruction) give
  size-6 matchings with Pauli coefficients `+1,+1,-1,+1,-1,-1` and
  `+1,+1,+1,-1,-1,+1` respectively.
- `M_2` slice block rank formula `rank S(c)=2 rank N` verified on all 81
  coefficient tuples `{-1,0,1}^4`; nonzero slice ranks `{2,4}`.
- `T_trivial/T_pauli` exact tensor rank is 16 by support size 16 and max
  cut rank 16; profiles `[4,4,16,4,16,4,4]`.
- `coherent_audit` Theorem-1-forward-lemma counterexample recomputed:
  `T_1=E11,T_2=E22,T_3=E11`, `u_1=E11+E12,u_2=E22,u_3=-E12`; sum equals
  `E11xE11+E22xE22`, `dim span{u_c}=3>2=dim D_2`, `u_1` non-diagonal.
- Theorem 2 arithmetic: `2^{10n-3}<729^n` true for `n=1..6` and false at
  `n=7`.

Minimal-gap ranking:

| route | ingredients | gap assessment |
|---|---|---|
| `q2_proof` compression Case A/B | slice normal form + rank-3 diagonal compression lemma | audited; char != 2; bookkeeping case split; two sketch gaps repaired |
| `q2_adv` cover/coset | rank-3 map split + 72-case `Q(i)` coset enumeration | audited; char != 2; medium case split |
| `geometry_compression` Thm 2 | all-field symbolic compression + GF(3) 1600 finite classes | finite class check is finite only; relies on symbolic proof |
| **mm_connection two-cover + contraction** | slice block + rank-1 factorization + Sylvester two-cover; Pauli algebra GL^3; box | **minimal gaps**: no diagonal-compression case split; `Q(M_2)=2` elementary over any field; char != 2 only for Pauli algebra |
| coherent_algebra quadratic + contraction | Theorem CALG-1 (Zariski generic basis) + Pauli algebra + box | independent; only soft generic-basis lemma; gives all-`m` bounds |

Conclusion: `Q(M_2)=2` is robust (two-cover proof best, quadratic bound
second independent); `Q(T_pauli)=2` is robust via contraction.

---

## 3. Quadratic exact-subrank bound and `Q(M_r)` audit

`core.quadratic_bound_report` (check C02):

- Integer refinement for even `r=2,4,8,16,32,64`: minimum of
  `floor(r[j(j+1)+(r+1-j)(r-j)]/(r+1))` equals `r(r+1)/2 - 1` in every
  case.
- Exact matching witnesses for `r=2,3,4,5,8,16,32`: sizes
  `2,6,9,12,21,45,93 = 3(r-1)` (r>=3), pairwise distinct matrix units in
  each leg, **zero extra support terms** inside selected coordinate sets.
- `Q(M_2)=2`, `Q(M_3)=6`, `Q(M_4)=9` exact; windows for `r=5,8,16,32,64`
  as recorded.
- Cyclic asymmetry: `Q(b,a,c) <= (a+1)bc/(b+c)` is not cyclic-symmetric;
  for `(b,a,c)=(2,100,2)`, fixed bound `101` vs cyclic minimum `100/17`.
  Taking the min over the three cyclic rotations is a free sharpening for
  rectangular formats (square unaffected).
- Target obstructions: Pauli upper bounds for `n=1..8` are
  `2,9,35,135,527,2079,8255,32895`; targets are
  `4,13,46,163,582,2076,7415,26483`; `n<=5` obstructed, at `n=6` upper
  exceeds target by 3 (`2079-2076`), so any Pauli witness of coherent
  advantage needs `n>=6`.

Caveats: proof is audited in text, not formalized; generic-basis lemma
uses Zariski density over `F(T)`; source note is unrefereed/AI-generated
and not fetched; no priority claimed.

---

## 4. Major refutation: `geometry_monotones` GF(4) OA bug

`core.oa_bug_report` (check C07), reading `geometry_monotones/core.py` as
committed text:

- `_gf4_mul` table (rows `x=0..3`):
  `[[0,0,0,0],[0,3,1,2],[0,1,2,3],[0,2,3,1]]` — not commutative/identity
  (`1*1=3`, `2*2=2`, `i*2=i` for all `i`).  Correct GF(4) table (with
  `x^2=x+1`) is `[[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]]`.
- `geometry tensor_OA(False)` key `(i,j,i^j,_gf4_mul(i,2)^j)` equals
  `(i,j,i^j,i^j)` with all +1: literally `T_trivial` (support and
  coefficients exact).  `OA_minus` differs from `T_trivial` only by -1 at
  `(0,0,0,0)`.
- True OA tensors (both `i+omega j` and `omega i+j` conventions, correct
  multiplication) both have profile `[4,16,16,4,16,4,4]` all flat;
  geometry buggy OA_plus/OA_minus have `[4,4,16,4,16,4,4]`.
- PT rank leg 0: `T_trivial 4`, `T_pauli 16`, buggy OA_plus `4`, buggy
  OA_minus `10`, **true OA_plus 16, true OA_minus 16**.
- Slice algebra (scheme `(0,1|2,3)`): true OA_plus and OA_minus both
  `dim L=16, dim A=16, centre=1, trace-form rank=16, semisimple,
  wordspans [16,16,16], generation degree 1` (Mat_4).  Buggy geometry
  gave OA_plus `C^4` (dim4/centre4) and OA_minus `Mat_4` gen degree3.
- Therefore `R18GEOM-02`, `R18GEOM-03`, `R18GEOM-10` are **refuted** as
  stated; OA rows of `R18GEOM-07` and OA/open-ledger entries
  `R18GEOM-11/12` are qualified.  Non-OA claims (`T_trivial`, `T_pauli`,
  `K4`, `<4>_4` values, conditional type no-go, candidate monotone
  audit, slice-closed tensor-power theorem) survive.
- Root claims `R18MM-13`, `R18GAUGE-11`, `R18SPF-02/03` are consistent
  with the corrected OA profile and should be treated as authoritative
  over `R18GEOM-03`.

---

## 5. CA spacetime: layout, unit decimation and strongest honest statement

Exact in-lane (`reports.ca_inverse`, `reports.ca_layout`,
`reports.ca_cost_ties`, `reports.ca_bridge_counterexamples`; checks
C04-C06):

- 38 declared `n in [4,60]`, `3` not dividing `n`: `P_n Q_n=1`, residue
  support size `2k+1`, `rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`, symmetric,
  `P_4=Q_4`, `P_n != Q_n` iff `n>=5`; 0 failures.
- Unit decimation: for every such `n` (and `n=64`), `m=k` if
  `n=3k+1`, `m=k+1` if `n=3k+2`; `gcd(m,n)=1`; `m supp(Q_n)` equals the
  ball of radius `k=floor((n-1)/3)`.  Cyclic-generator-minimum radius:
  `P_n: 1`, `Q_n: k`, with support-size lower bound `R>=k` (ball has
  `2R+1` elements).
- Tables: `n=5` standard `(1,2)`, layout-min `(1,1)`; `n=11` standard
  `(1,5)`, under `m=4` `(4,3)` (ordering flips); `n=16` standard
  `(1,7)`, under `m=5` `(5,5)`; `n=32` `(1,15)` -> `(11,10)`; `n=64`
  `(1,31)` -> `(21,21)`; `N=8,16,32,64` shared-coordinate gaps
  `[1,0,1,0]`, separate-layout gaps `[1,4,9,20]` (= `k-1`).
- `n=5` exact conjugacy: permutation `pi(i)=2i mod 5` gives
  `Pi P_5 Pi^{-1}=Q_5` (matrix conjugation verified); same abstract
  tensor, both layout-min radii 1.  Standard row `1 vs 2` is pure
  coordinate artifact.
- Cost ties for every declared `n`: `V_min=n`, unconstrained depth 1,
  depth-1 peak memory 0; shared-coordinate minimum gap histogram
  over the 38 `n`: 19 values at gap 0, 19 at gap 1.  Only
  range-weighted / generator-dependent coordinates separate.
- CA bridge audit retentions recomputed: sparse offsets (`P=S^{-1}`
  `X_A=2` vs formula 4, `V*X_A=16<32`; `Q=109` `X_A=20` vs 24,
  `160<192`); reversible-linear counterexample `N=5` masks `19/13`,
  `N=8` masks `131/109`, non-permutation, `D_1=1 vs 2/3`.
- **Strongest honest statement.**  (i) `B(T_P)=B(T_Q)` is a theorem
  about a linear map and its inverse (duality/code projection), not about
  equal processes.  (ii) Fixed-generator radius/cost rows are genuine in
  the declared model but not invariant: constants, ties and even ordering
  change under unit decimation.  (iii) The only coordinate-independent
  cyclic-layout statement is the static support-radius slope separation
  `1` vs `floor((n-1)/3)`, which is a graph-range/bandwidth-type property
  of the boundary tensor, not an operational causal depth/memory cost.
  (iv) No bridge theorem equates it to such a cost; unweighted resources
  tie.  A meaningful causal theorem needs a layout-invariant operational
  cost definition and a lower-bound theorem there.

---

## 6. `Q~`, moment polytope, operator algebra: substantive vs definitional

`reports.coherent_targets`, `p4_certificate`, `d2_w3`, `flat_cvz`,
`operator_algebra`, `m2_factorization`; checks C08-C10.

- **Definitional/Fekete:** `Q~(T)>c iff some n has Q(T^{x n})>=target_n`
  given `Q~(T)>=c`; `E_theta` (and every orbit-supremum `F_psi`)
  determined by `M/Delta` — CVZ defines `E_theta(t)=sup_{GL}
  sum theta H(Tr_i g.t)` and explicitly states equality with the
  entanglement-polytope optimisation.  On all-cuts-flat balanced tensors
  every class-K/CVZ value is `log D` because identity attains the entropy
  maximum.  `Q~=c iff a spectral point attains c` uses only CVZ
  Proposition 1.6 plus compactness and the known lower bound `c`.
- **Exact certificates:** `p4` six-term tensor weights sum 1,
  rest-fibres unique, diagonal marginals exact `(1/2,1/2,0,0)`,
  `(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`; `D_2`/`W_3` matched profile
  `(1/3,2/3)`, charpoly `t^2-t+2/9`, CVZ values `1` vs `log_2 3-2/3`
  (certificate `32>27`), `lambda=(1/2,1/2,1/2)` not in W pyramid
  (`3/2<2`); `Delta_4`/`M_2` flat balanced `[4,4,4]`, all CVZ values 2
  bits.  `p4 notin Delta(M_2)` and `Delta(U_4)=full` are external to
  unrefereed `2503.22633v1` Theorem 1.4 (fetched v1 text confirms).
- **Substantive finite content:** the quadratic bound and exact
  `Q(M_2)=2,Q(M_3)=6,Q(M_4)=9`; Pauli target obstructions `n<=5`.
- **Operator algebra:** exact values with leg-0 slicing
  `Delta_4 (4,0,4,111=4)`, `M_2 (4,3,4,1)`, `<2>_3 (2,0,2,2)`,
  `W_3 (2,1,4,2)`, `U_3 (3,3,9,1)`; commutator/111 separate `M_2` from
  `Delta_4` but fail monotonicity (`<2>_3<=M_2`, 111 dim 2>1; invertible
  filter `I x [[1,1],[1,2]] x I` changes `<2>_3` from `(0,2)` to `(1,4)`).
  Type no-go witness: `U2.<4>_4` has `dimA=16, centre=1` like `T_pauli`,
  while `<4>_4`/`T_trivial` have `dimA=4, centre=4`, so any spectral
  point factoring through slice-algebra type equals 4 on the catalogue.
  `T_trivial/T_pauli` 4-party exact ranks both 16.  Verdict: descriptive
  diagnostics/no-go, no conceptual spectral content.
- `M_2` rectangular factorization
  `<2,1,1>(x)<1,2,1>(x)<1,1,2>` verified exactly after party-2 transpose;
  factors dims `(2,1,2),(2,2,1),(1,2,2)` (notes typos corrected), `Q~=1`
  and `R~=2` per factor; 7-term Strassen certificate for spectral
  convention matches; hence `Q~` and `R~` nonmultiplicative and not
  spectral points.

---

## 7. Verdict ledger summary, discrepancies, assumptions, redirected questions

- `results.json.verdict_ledger`: 33 entries `V01..V33`; counts in
  `verdict_counts` (confirmed / confirmed_with_qualification /
  confirmed_with_reframing / refuted).  Refuted: `R18GEOM-02`,
  `R18GEOM-03`, `R18GEOM-10` (plus OA premises).  Qualified/reframed:
  `R18CALG-03/12`, `R18COHAUD-09`, `R18HET2-07/11`, `R18GAUGE-02/05`,
  `R18SPF-07/13`, `R18HET2-12`.  No target theorem other than the
  geometry OA claims was refuted.
- Discrepancy register D1-D9: OA GF(4) bug (major), CLVW bound version
  note, SPF factor-dim typo, stale root `R17K4-08` open entry vs
  `Q(T_pauli)=2`, PT rank 10 artifact, OA separation-table artifacts,
  Theorem-2 N=16 tension (D7), CA edge cases, coherent_audit stale
  brackets.
- Hidden assumptions H1-H10, conflations C1-C8, definitional audit,
  campaign assessment (focus areas (a)-(d)).
- Redirected questions Q1-Q10; highest priority Q1 (decide
  `Q(T_pauli^{x2})` in `[6,9]` against `N/2=8`, falsifiable test of
  Theorem 2), Q2 (correct OA re-audit), Q3 (self-contained `p4`), Q4
  (layout-invariant operational cost), Q5 (exact `Q(M_5)` and optimum),
  Q6 (formalize minimal-gap proofs), Q7 (char 2/general cocycles),
  Q8 (`Q~` endpoints), Q9 (operator-algebra monotone/no-go), Q10
  (nonlinear/partitioned CA bridge).

---

## 8. Reproducibility, owned files, residual risks

```
python3 -m experiments.round18_heterodox3.run_all
python3 -m pytest -q tests/test_round18_heterodox3.py
```

Runner writes deterministic `data/results.json` (sorted keys, indent 2,
trailing newline, no floats/Fractions) and `manifest.json` with SHA-256
of all owned sources, audited targets, primary-source quote hashes, results
bytes and 12 checks (0 failures).  Owned files: `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `notes.md`, `claims.tsv`, `manifest.json`,
`data/results.json`; tests `tests/test_round18_heterodox3.py`.

Residual risks: no proof-assistant formalization; quadratic bound generic
basis step unformalized and source unrefereed; `2503.22633v1` unrefereed;
VZ26/BCFLN26/Kleinberg carried unfetched; CA model restricted to
one-dimensional additive ring CA and cyclic-generator relabeling;
layout-minimised radius is static support range with no operational
bridge; geometry OA bug requires downstream reconciliation; open problems
(`omega>2`, `Q~` in `[c,4]`, exact `Q(M_m)` `m>=5`, `R~(U_3)>3`, truth of
proposed Theorem 2, exotic spectral points, layout-invariant causal cost)
remain open.  No priority or novelty is claimed.
