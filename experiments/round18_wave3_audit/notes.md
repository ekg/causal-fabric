# Round-18 Wave-3 independent adversarial audit (`round18_wave3_audit`)

Goal `my0rmxio-n1hkoc`; base commit `6909f78`.  This lane owns only
`experiments/round18_wave3_audit/**` and `tests/test_round18_wave3_audit.py`.
Committed target lanes are read **only as text / JSON / TSV** (never imported,
executed or edited); their sha256 hashes and manifest result-hash checks are
recorded in `data/results.json` (`audited_target_sha256`,
`manifest_results_hash_checks`).

## 1. Scope and method

Primary audited targets (Wave-3 / Round-18):

- `round18_operator_matroids`
- `round18_coherent_trivial_n2`
- `round18_moment_spectral`
- `round18_heterodox3`

Cross-checks: post-audit corrected `round18_geometry_monotones`, plus
`round18_coherent_algebra` and `round18_q2_audit` where needed for the
single-copy/quadratic/square-bound reconciliation.

All central numbers come from an in-lane exact implementation (`core.py`), not
from target imports.  Arithmetic is exact over `Q` (`int`, `fractions.Fraction`),
GF(2) bit masks / cyclic polynomials, exact GF(3) and GF(4) tables, and exact
prime-factorised `log2` comparisons.  No floats, RNG, clock or sibling imports.
Bounded computations have declared caps (`data/results.json parameters.caps`)
and certify finite facts only.

**Startup primary-literature searches/fetches (before any lane edit).**
`web_search` response id `my0uqfchkh3pru`; `fetch_content` response ids
`my0uqeqkle5l80` (CVZ abstract), `my0uqkryr0924j` (CVZ HTML), `my0uqetyo35y5n`
(2503.22633 abstract), `my0uqiwfr08s2i` (2503.22633 HTML), `my0uqibpt49tis`
(KMZ HTML), `my0uqpt6ywqrbo` (Derksen–Makam PDF).

Primary facts verified directly from fetched pages/PDF:

- **DM18** Derksen–Makam, *On non-commutative rank and tensor rank*, Linear and
  Multilinear Algebra 66(6) (2018) 1069–1084, DOI
  `10.1080/03081087.2017.1337058`: Definition 1.3 maximal rank; Definition
  1.5/1.9 blow-up nc-rank; Example 1.6 skew-symmetric 3x3 rank 2, explicit
  `d=2` blow-up element of rank 6; Proposition 1.11 `ncrk(X) < 2 rk(X)`.
- **CVZ17** Christandl–Vrana–Zuiddam, arXiv:1709.07851v3 (26 May 2018), JAMS
  36(1) (2023) 31–79, DOI `10.1090/jams/996`: Theorem 1.1 spectral theorem;
  Example 1.4 gauge points `dim V_i`; Proposition 1.6 `Q~=min xi`,
  `R~=max xi`; Theorem 3.30; `E_theta = sup_{GL} sum theta H(...)` equals the
  entanglement-polytope optimisation.
- **KMZ20** Kopparty–Moshkovitz–Zuiddam, arXiv:2002.09472v3 (26 Apr 2023),
  Discrete Analysis 2023:1, DOI `10.19086/da.73322`: Theorems 1,2,3;
  `Q(〈m,m,m〉) ≤ Q̄(〈m,m,m〉)=GR(〈m,m,m〉)=ceil(3m²/4)`.
- **VBCLNWZ25** van den Berg–Christandl–Lysikov–Nieuwboer–Walter–Zuiddam,
  arXiv:2503.22633v1 (28 Mar 2025; **unrefereed v1**): Definition 1.1,
  Theorem 1.2 rational polytope, Theorem 1.4 `p_4 notin Δ(M_2)`,
  `Δ(U_4)=full Kronecker polytope`, Theorem 1.9, Proposition 2.7, Example 4.4,
  Corollary 4.7.  All tensor-level `M/Δ` strictness claims remain conditional
  on this unrefereed source.

Status labels: **proved**, **independently reproduced**, **qualified**,
**refuted**, **open**, **conditional**.

## 2. Operator/matroids (`round18_operator_matroids`)

Independently reproduced (exact `Q`, `GF(3)`):

- `dim W`, `maxrank`, `ncrank` are normalized (`D_r → r`), GL-invariant,
  restriction-monotone and additive; `maxrank`/`ncrank` fail multiplicativity
  with `W_row=span{E11,E12}`, `W_col=span{E11,E21}` (`1,1 → 2`); explicit rank-2
  product element `(1,1,1,-1)` has a `2x2` block determinant `-2` (full `4x4`
  determinant 0), and the 2-shrunk subspace defect is 2.  `minrank` fails
  normalization (`1` on all `D_r`) and monotonicity (`Td → Tx`, `1 → 2`).
- `T_sk/S_prime`: identical reduced Gram charpolys on all 7 labelled masks,
  all cuts flat, norm²=6, proper cut ranks 3; full Gram matrices differ on
  masks 3,5,6,7.  `maxrank 2` (all skew elements det 0; witness rank 2) vs
  `maxrank 3` (`-(N1+N2+N3)` det `-2`).  `ncrank = 3` on both (skew `d=2`
  blow-up rank 6; `S_prime` ambient).  Class-K gauge value 3 on both.
  Restriction-incomparable by full-rank singleton flattenings + GL-invariance
  of `maxrank`.  DM inequality `maxrank ≤ ncrank < 2 maxrank` holds.
- No-gos: exact `GF(3)` rank distributions and nonmonotone rank-1 count
  `0 → 8` (`W_sk → W_Ssk`); sheaf `iota` values `Td 0, Tx 2, single 2,
  T_trivial4 0, T_sk 0, S_prime 0`, GL finite check unchanged at 2, rises
  `0 → 2`; dual invariants anti-monotone `1 → 2` with `I_2 in W(S)^⊥`.

**Discrepancy / overreach (W3D-01):** `operator_matroids/core.py` contains the
same buggy GF(4) multiplication as pre-audit `geometry_monotones`
(`1*1=3, 2*2=2, i*2=i`).  Consequently its `OA_plus` is literally `T_trivial`
and its reported catalogue `dim_W = 4` for `OA_plus/OA_minus` is wrong for the
true GF(4) tensors, whose slice space spans `Mat_4` (`dim_W = 16`; `maxrank=4`,
`ncrank=4` are correct).  The other 12 catalogue rows and the central
`T_sk/S_prime` theorem are unaffected.  Minor prose labels: `S` in the dual
witness is support `(0,1,0)` under standard key ordering (target writes
`|110>`), and the `det -2` is a `2x2` block minor.  None of this overreaches the
central matched-spectrum separation theorem or claims a spectral point.

## 3. Coherent trivial/Pauli square (`round18_coherent_trivial_n2`)

Exact independent checks:

- Boxes `n=1` and `n=2` select 2 and 6 matching terms and contract exactly to
  `〈2〉_4` and `〈6〉_4` for both twists.  Theorem 1 identity
  `Σ_c x_c ⊗ w_c = Σ_j E_jj ⊗ E_jj` holds entrywise on all four boxes, with
  map ranks `r`, rank-one `w_c`, and `D_r ⊆ span{x_c}`.
- Fourier `H S_c H = N diag χ` and rank-one decomposition at `N=4,16`.
  Pauli matrices satisfy all 16 cocycle products, trace Gram `(2,2,2,-2)`;
  `n=1` normal form `Q0^T S_c Q1s = 2(X_c ⊗ I_2)` (rank 4 blocks); `n=2`
  slice tensor-product identity for all 16 pairs; rank spectrum
  `{0,4,8,12,16}` by induction.
- Character-diagonal ansatz no-go: `r ≤ 2` at `N=4` and `r ≤ 8` at `N=16`
  (excluded sets verified).  Pauli preimage table:
  `rank(Z_j)=0` at `r=15,16`, `≤1` at `r=13,14`, `≤3,3,2,2` at `r=9..12`.
- Targets `n=1..8`: `4,13,46,163,582,2076,7415,26483` with minimality.
  At `n=2`: target 13 impossible for `T_pauli` (`12<13`; also `9<13` via
  coherent_algebra), open for `T_trivial` in `[6,16]` at lane base.

**Discrepancy (W3D-03):** `coherent_algebra` supersedes the square bounds:
`Q(T_trivial^{⊗2}) ∈ [6,15]`, `Q(T_pauli^{⊗2}) ∈ [6,9]`; its quadratic upper
bounds `35,135,527 < 46,163,582` also obstruct Pauli targets at `n=3,4,5`.
Target-13 statuses are unchanged (trivial open, Pauli impossible).  The `n=2`
slice normal form/rank spectrum is by induction from the exact `n=1`
certificate (target records this; W3D-08).

## 4. Moment polytope versus spectral points (`round18_moment_spectral`)

Independently checked:

- `B` is only `G_U`-invariant: `GHZ_3` flat ranks `[2,2,2]`; weighted
  `D_2=|000>+√2|111>` has profile `(2/3,1/3)` on all 3 cuts; `W_3` matched
  non-flat.  `M(T)` compact, `Δ_T=π(M(T))`; `M(T)=M(S)` iff all continuous
  orbit-suprema agree (compact-Hausdorff separation); `Δ` equality iff
  rational support functionals agree (conditional on cited rational-polytope
  theorem).
- `π` noninjectivity: product of Bell states ranks `[2,1,4,2,4,2,2]` vs
  `GHZ_4` `[2,2,2,2,2,2,2]`, identical one-party spectra.
- Single-cut Rényi/H/R2/Rinf/R0 and power-sum inequalities exact on flat and
  non-flat spectra; restriction `GHZ_3 → |0⟩⊗(|00⟩+|11⟩)` exact with ranks
  `[1,2,2]` vs `[2,2,2]`; `n=2` completeness proof and filter certificate
  exact.
- `D_2/W_3`: CVZ uniform values `1` vs `log2 3 - 2/3` bits (gap positive via
  `32>27`); `(1/2,1/2,1/2)` fails W-pyramid `3/2<2`; 49-theta region grid all
  give 1 bit while `e1/e2` support functionals separate; `p_4` six-term
  squared weights exact with diagonal marginals `(1/2,1/2,0,0)`,
  `(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`.
- `F_2^2` cocycles: 16 normalized cocycles, coboundary image 2 (dim 1),
  `H^2` dim 3, 16 achievable gauge masks, two orbits of size 8, twisted
  algebra centre dimensions 4 on 8 and 1 on 8; exact GL matrices `F, Φ, P`
  and diagonal gauge verified.  Profiles `[4,4,16,4,16,4,4]` for
  `T_trivial/T_pauli/T_alt`, `[4,16,16,4,16,4,4]` for `OA±`, K4
  `[4,4,16,4,4,4,4]`.  PT ranks `4,16,4`; spectator filter changes trivial
  `4→16`.  `Y_3` rank 3; `U_3` slice space dim 3, determinant
  `-α(β²+γ²)`, no rank-one member, `rank(U_3)≥4` (upper 4 cited).

**Discrepancy (W3D-04):** `R18MOM-02` writes
`D_2=(diag(1,√2))^{⊗3} GHZ_3`; all-legs filtering gives squared weights
`1:8` (spectrum `1/9,8/9`), not `1:3`.  The actual certificate is the weighted
state `|000>+√2|111>` (squared weights `1:2`).

**Conditional caveats (W3D-06):** tensor-level `Δ_4/M_2` strictness,
`p_4 notin Δ(M_2)`, `Δ(U_4)=full`, Theorem 1.9/Example 4.4 and Corollary 4.7
depend on unrefereed `arXiv:2503.22633v1`; carried Strassen values and the
WDGC13 pyramid inequality were not re-derived.  The 49-theta region
certificate is region-level, not a realised tensor pair.

## 5. Heterodox3 (`round18_heterodox3`)

- **GF(4) bug refutation confirmed:** buggy table not a field
  (`1*1=3, 2*2=2, i*2=i`), `tensor_OA(False)=T_trivial`, `OA_minus` differs
  only at `(0,0,0,0)`.  True GF(4) `OA_plus/OA_minus` in both conventions:
  profile `[4,16,16,4,16,4,4]` flat, PT rank 16 both, slice algebra `Mat_4`
  (`dim_L=dim_A=16, centre=1, semisimple, wordspans [16,16,16], gen degree 1`).
  Post-audit `geometry_monotones` results/core/notes-appendix match; see
  W3D-02 below.
- **Q2 robustness and quadratic bound:** `〈2〉_4 ≤ T_pauli` and `〈2〉_3 ≤ M_2`
  boxes exact; Pauli `GL^3` to cyclic `M_2`; `M_2` slice block identity and
  rank formula on all 80 nonzero `{-1,0,1}^4` tuples; quadratic integer
  refinement; matching witnesses sizes `2,6,9,12,21,45,93`; exact
  `Q(M_2)=2, Q(M_3)=6, Q(M_4)=9`; Pauli upper bounds
  `2,9,35,135,527,2079,8255,32895` vs targets; obstructions at `n≤5`, margin
  3 at `n=6`; cyclic asymmetry `101` vs `100/17`; Theorem-1 forward lemma
  counterexample exact.  Five committed Q2 routes are consistent.
- **CA layout:** all 38 `n∈[4,60]`, `3∤n`, satisfy `P_nQ_n=1`, residue support
  size `2k+1`, `ρ(P_n)=1`, `ρ(Q_n)=floor((n-1)/2)`, symmetry, `P_4=Q_4`,
  `P_n≠Q_n` iff `n≥5`; unit decimation `m=k` or `k+1` (unit mod `n`) maps
  `supp(Q_n)` to the radius-`k` ball for all declared `n` and `n=64`;
  layout-min radii `1` vs `k`; `n=5` decimation by 2 maps `P5→Q5` (standard
  radii 1,2; layout-min 1,1); `n=11` ordering flips (4 vs 3); two-power shared
  gaps `[1,0,1,0]`, separate `[1,4,9,20]`.  Only static support-radius slope
  `1/3` survives; no operational depth/memory bridge.
- **Verdict ledger:** heterodox3 33 entries `V01..V33` with counts
  `{confirmed:18, confirmed_with_qualification:8, confirmed_with_reframing:4,
  refuted:3}` and refuted set `{R18GEOM-02, R18GEOM-03, R18GEOM-10}` verified.
  CA bridge sparse/reversible-linear counterexample numbers (R18HET3-09) and
  3-party operator-algebra table (R18HET3-12) were not independently
  recomputed; those entries are qualified/open in our ledger (W3D-07).

## 6. Geometry post-audit correction and cross-lanes

**W3D-02 (major reconciliation gap):** commit `6909f78` corrected
`geometry_monotones/core.py`, `sections.py`, `data/results.json`,
`manifest.json` and appended a correction note; our independent check confirms
corrected results: isospectral group `{T_trivial,T_pauli,T_alt}`, OA profile
`[4,16,16,4,16,4,4]`, PT rank 16 both, `Mat_4` slice algebra for both OA.
However `experiments/round18_geometry_monotones/claims.tsv`, root `claims.tsv`
and parts of `notes.md` body still contain the old refuted OA statements
(five-tensor isospectrality, `OA_plus=C^4`, `OA_minus` PT rank 10/degree 3).
Coordinator must reconcile claims/docs.  `operator_matroids` also contains the
buggy GF(4) formula (W3D-01).

Cross-check: `coherent_algebra` Q(M2/M3/M4)=2/6/9 and improved square bounds
confirmed; `q2_audit` 19-entry ledger counts sum to 19 and ≥3 route comparison
entries; all audited lane manifest `results_sha256` match their `results.json`.
No blocker found for `Q(T_pauli)=2` or `Q(M_2)=2`.

## 7. Own verdict ledger, discrepancies and residual risks

Our ledger (`results.json verdict_ledger`) has 65 entries using
`confirmed / qualified / refuted / open`:
`confirmed=34, qualified=22, refuted=5, open=4` (computed by check
`own_ledger_and_discrepancies`).  The five refuted entries are the committed
old `geometry_monotones` OA claim texts (02/03/06/10) and the
`operator_matroids` OA `dim_W=4` row.  Discrepancies `W3D-01..W3D-09` cover
the two GF(4) artifacts, geometry stale text, coherent square-bound
supersession, D2 notation, S label/det phrasing, unrefereed 2503.22633v1
dependence, heterodox ledger category/CVZ provenance, n=2 Pauli normal-form
induction, and MS-3 closure/conditional items.

Residual risks and open items are recorded in `results.json residual_risks`
and `open_ledger`: unrefereed `2503.22633v1` premisses; carried Strassen
`Q~(M_2)=4`, `R~(M_2)=2^ω`, WDGC13 pyramid, `rank_C(U_3)=4`, D4/Q8 unitary;
OA GF(4) artifacts and stale claims; coherent bounds updating; CA static
radius vs operational cost; OPEN-M1 universal spectral points versus
orbit-suprema; exact `Q~` and `Q(M_m)` windows; unformalized symbolic proofs.

## 8. Reproducibility

```bash
python3 -m experiments.round18_wave3_audit.run_all
python3 -m pytest -q tests/test_round18_wave3_audit.py
```

17 checks, 0 failures.  `data/results.json` is canonical sorted JSON
(`sort_keys=True, indent=2`, trailing newline, only ints/bools/strings/lists/
dicts; Fractions stringified); `manifest.json` records `results_sha256`,
`results_bytes`, source hashes and audited target provenance.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_wave3_audit.py`.
