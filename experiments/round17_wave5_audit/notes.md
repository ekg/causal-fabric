# Round-17 Wave-5 independent audit lane `round17_wave5_audit`

Owner `round17-wave5-audit` · round 17 · claim prefix `R17W5AUD-` ·
directory `experiments/round17_wave5_audit/` · test file
`tests/test_round17_wave5_audit.py`.

Commands (from repo root):

```bash
python3 -m experiments.round17_wave5_audit.run_all
python3 -m pytest -q tests/test_round17_wave5_audit.py
python3 tools/verify_manifests.py
```

Charge: fresh, time-bounded, independent audit of the two committed Round-17
Wave-5 lanes `experiments/round17_exotic_regularized` (12 claims, prefix
R17EXOT-) and `experiments/round17_interval_subrank` (15 committed claims,
prefix R17INTV-) at HEAD `00a13bd`.  Owned paths are only this lane directory
and `tests/test_round17_wave5_audit.py`; sibling lanes are read as committed
JSON/TSV/notes data only (no imports).  All arithmetic is exact: Python
integers, `fractions.Fraction`, Gaussian rationals `Q(i)`, the biquadratic
field `Q(sqrt(2), i)` and `GF(4)`.  No floating point, randomness, wall clock
or sibling import enters this lane.  Bounded finite computations certify
finite identities and orderings only.

Large tensor squares (for example `T1_m1^{otimes 2}` of dimensions
`64 x 16 x 16 x 4`) were deliberately **not** recomputed by Gaussian
elimination; the symbolic Kronecker rank-multiplicativity identity and small
declared base/support certificates were used instead, and only the small
`T_rect^{otimes 2}` (dims `4^4`) and `T_rect` profiles were computed directly.

Status labels: **replicated**, **replicated_with_qualification**,
**partially_refuted**, **refuted**, **underdetermined**.

---

## 0. Short verdict

All independently recomputed exact certificates agree with the committed
target values: **294/294** cross-check comparisons match (no arithmetic,
profile, Gram, box, identity, unitary or support discrepancy).  Over the
**27 committed target claims** (12 exotic + 15 interval; the tasking headline
"12/16/28" is off by one relative to the committed `claims.tsv` files and
manifests, recorded as metadata discrepancy D8) the verdict ledger records
**11 replicated, 15 replicated_with_qualification, 1 partially_refuted,
0 refuted, 0 underdetermined**.

The audit found **8 discrepancies (D1-D8)**, **10 qualifications (Q1-Q10)**
and **7 open risks (R1-R7)**.  The substantive findings are prose/logic-level,
not arithmetic:

* **Critical adversarial check (D7, invalid refinement).**  The `D -> C^1`
  all-ones covector projection maps `T_trivial` and `T_pauli` exactly to the
  embedded 3-party multiplication tensors `iota(A_trivial)` and `iota(A_pauli)`
  (verified on all 16 support terms).  However the proposed refinement
  `Q~(T_trivial) = Q~(T_pauli) = 4` from Q~ restriction monotonicity +
  `Q~(A)=4` + cut-rank upper 4 is **invalid**: `Q~(A)=4` is the 3-party
  asymptotic subrank, whereas `iota(A)` is a 4-party tensor with a
  1-dimensional leg whose 4-party asymptotic subrank is exactly **1**
  (the `{4}|{123}` cut rank is a universal spectral point of value 1, and
  `<r>_4 <= iota(A)` fails for `r >= 2`).  Restriction monotonicity therefore
  transfers `Q~=1`, weaker than the lane's box lower bound 2.  The lane's
  interval `[2,4]` stands and is **not** refined.  OA_plus/OA_minus bounds
  `Q~ in [2,4]`, `R~ = 16` exact are confirmed.
* **D5 (partially_refuted claim R17INTV-11).**  The interval lane claims that
  "for 4-party non-singleton laminar weightings upper quantum functionals are
  not universal spectral points (BCFLN Theorem 3.1 and Theorem 3.14)".  This
  is false: VZ26 Theorem 6.8 (= Theorem 1.9) proves laminar upper quantum
  functionals **are** spectral points of complex `k`-tensors; BCFLN Theorem
  3.14 is about the **lower** quantum functionals and BCFLN Theorem 3.1 gives
  `E_theta < E^theta` somewhere.  The numerical conclusion (on all-cuts-flat
  tensors the value is `prod R_b^{theta_b} >= min_b R_b = 4`, no sharper Q~
  upper bound) remains correct.
* **D6.**  `round17_interval_subrank` `results.json`/notes prose states
  "`Q(T^{otimes n}) = 4^n` for every n" for `OA_plus`, `OA_minus`,
  `T_trivial`, `T_pauli`.  This is false: if `<4^n>_4 <= T^{otimes n}` then
  the four local maps are invertible (dims `4^n`, singleton cut rank `4^n`),
  forcing every cut rank of `T^{otimes n}` to be `4^n`, contradicting the
  `2|2` cut rank `16^n`.  Hence `Q(T^{otimes n}) < 4^n` for every finite `n`
  (already at `n=1`, consistent with the lane's own `Q(T) in {2,3}`).  Claim
  10 itself does not assert this equality.
* **D1 (sign), D2 (unproved strict gap), D3 (reversed inequality in a proof
  sketch), D4 (D4/Q8 M^theta vs E_theta wording)** are minor documentation /
  proof-detail issues in `round17_exotic_regularized`; conclusions stand.

---

## 1. Startup verification and primary sources

Startup `web_search` was executed before any lane edit: provider `openai`,
response id **`my0f3vuv5iwmai`**.  Follow-up verification searches/fetches
recorded in `results.json`:

* **`my0f6r8f80w97v`** (search): VZ26 A-good weights / Theorem 6.8; BCFLN
  Proposition 3.6 / Corollary 3.7 / Proposition 3.8; Alman-Li CCC 2026
  Theorems 1.2-1.3; SDW Theorem 1.1.
* **`my0f6bvurumdof`** (fetch): arXiv abstract pages for metadata of
  2611.34664, 2604.18283, 2604.01386, 2605.21738, 2601.21553, 1709.07851.
* **`my0f6znjciihl1`** (fetch): full HTML text of VZ 2611.34664v1, BCFLN
  2604.18283v2, ALP 2604.01386v2.
* **`my0f78mqwurh1d`** (fetch): full HTML text of CVZ 1709.07851v3.

| source | exact version / URL | verified in this audit | not independently verified |
|---|---|---|---|
| CVZ | arXiv:1709.07851v3 (JAMS 36(1) 31-79) | Thm 1.1, Prop 1.6, Ex 1.4, Def 3.3, Thm 3.5, 3.19, 3.24, 3.30, Cor 3.31, Thm 4.4/Cor 4.5, Ex 5.2, Cor 5.7 | no proof re-derivation |
| BCFLN | arXiv:2604.18283v2 (18 Sep 2026) | Lemma 2.17, Def 2.12, Prop 3.2, Prop 3.6, Cor 3.7, Prop 3.8, Thm 3.1, Thm 3.14, Claim D.3, Remark D.4, footnote-10 rank-bound chain | Def 4.1, Prop 4.3, Thm 4.6 (cited) |
| VZ26 | arXiv:2611.34664v1 (25 Nov 2026) | Thm 1.1 (=3.1), Thm 1.3 (=2.10), Thm 1.8 (=Cor 5.2/Thm 5.4), Thm 1.9 (=Thm 6.8), Def 2.3, Thm 2.4, Prop 5.1, Cor 6.12, Section 1 rectangular factorisation / non-multiplicativity / [4, 2^omega] | full contractibility proof text |
| SDW26 | arXiv:2601.21553v2 (FOCS 2026) | Thm 1.1 (`F_theta = zeta^theta`) | corollaries/proof |
| ALP26 | arXiv:2604.01386v2 (FOCS 2026) | metadata/title/version fetched; Prop 1.9/Thm 3.22 numbers re-used from Wave-4 audit | statements not re-extracted from fetched HTML this session |
| AL26 | arXiv:2605.21738v2 (CCC 2026, LIPIcs vol 383) | Thm 1.2 (`R~(cw_2)=3 => omega=2`), Thm 1.3 (`R~(cw_2)<3.931`) via CCC HTML search | proof text |
| STR88 | Crelle 384 (1988) 102-152 | cited via VZ26/CVZ: Cor 6.7-6.8, Thm 3.8, Eq 3.10 | original text not fetched |
| STR69 / WIN71 / SH19 | Numer. Math. 13 (1969); LAA 4 (1971); Acta Math. 223 (2019) | seven-term decomposition of `M_2` re-verified exactly; `R(M_2)=7` lower bound cited | Winograd/Shitov proofs |
| CHNVZ25 | STOC 2025, ir.cwi.nl/pub/36100 | cited by exotic lane for Zariski-closed sublevel sets | not re-fetched |
| committed lanes | `round17_cw`, `round17_realize`, `round17_balanced_adv`, `round17_spectral_exotic/spectral_adv2` (HEAD 00a13bd) | read as committed JSON data only (`U_3` invariants, GP Theorem 2, R17SPEC3-07/08) | prior-lane certificates not re-derived except D4/Q8 LU (re-verified here) |

---

## 2. Artifact, schema and static audit

`results.json: audited_targets` records, for both lanes: results SHA-256 and
byte size match the manifest; all 7 `source_sha256` entries match committed
files; claims tables have 9-column headers, unique ids, 0 malformed rows and
allowed statuses; manifest `claim_count` matches row count (12 and 15); static
AST scan of lane `.py` files and tests gives 0 float literals, 0 complex
literals, no forbidden (RNG/clock/numpy/scipy) imports and no cross-lane
imports; parsed results JSON contains no floats.

Committed target claim counts: `round17_exotic_regularized` = **12**
(statuses: 8 proved, 4 independently reproduced); `round17_interval_subrank`
= **15** committed rows (10 proved, 4 independently reproduced, 1
conjectural).  The tasking prompt mentions 16 interval claims and 28 target
claims; the committed `claims.tsv` files, their manifests and root
`claims.tsv` all agree on 12 + 15 = 27 (D8).

---

## 3. Audit of `round17_exotic_regularized` (12 claims)

### 3.1 Independent recomputation

`results.json: recomputed.exotic`.  Catalogue (19 tensors/profiles, exact
integer Gram flatness `r G^2 = tr G`): `tx` ranks `(1,2,2)`, `tz` party ranks
`(2,2,1)`, `ty` `(2,1,2)` (mask order), `M2` ranks `[4,4,4]` all flat,
`p322`/`p223` party ranks `(3,2,2)`/`(2,2,3)`, `p233flat`/`p332flat`
all-cuts-flat `(2,3,3)`/`(3,3,2)`, `a1`/`a2`/`a1+a2` party ranks
`(1,4,4)`/`(4,4,1)`/`(5,8,5)`, `S15` ranks `[2,4,2,2,4,2,2]` balanced not
all-cuts-flat, `D4`/`Q8` profiles `[8,8,20,8,8,8,8]`, mask 5 non-flat,
support 512.

Identities re-verified exactly: `M_2 = <2,1,1> (x) <1,2,1> (x) <1,1,2>` (with
`<n1,n2,n3>` the matrix multiplication tensor), Strassen seven-term
decomposition of `M_2`, one-slice certificates for `T_x`, `T_z`, two-slice
decomposition of `T_x (x) T_z` (party ranks `(2,4,2)`), two-term partition
decomposition of `W_3` (party ranks `(2,2,2)`), rank multiplicativity/additivity
samples.

`S15` (integer representative of BCFLN `S_p`, `p = 1/5`): `rho_AB` spectrum
`(2/5, 2/5, 1/10, 1/10)`; exact `(2^{H})^10 = 9,765,625/64`, hence
`9,765,625 > 8,388,608 = 2^{17}\cdot 64` gives `H > 17/10` and
`9,765,625 < 16,777,216 = 2^{18}\cdot 64` gives `H < 9/5 < 2 = log_2 4`;
singleton cuts flat rank 2 (`(1/2,1/2)`); `R_{AB|CD}(S)=4 = R_A R_B = R_C R_D`;
`det S_{AB|CD} = 4 != 0`.  BCFLN Prop 3.6/Cor 3.7/Prop 3.8 give
`F_{AB}(S) < 4 = F^{AB}(S)`.

Weight witness: `w_theta(a1)^2 = 4`, `w_theta(a2)^2 = 4`,
`w_theta(a1+a2)^2 = 25`; so `w(a1)=w(a2)=2` but `w(a1+a2)=5 > 4`; and
`M^theta(a1+a2) = log_2 5 > log_2 4`.  Weighted AM-GM direct sum identity
`(27/4)*4 = 27`.

Pointwise operation certificates on `(R_1,R_3) = (party 0, party 2)`:
`T_x=(1,2)`, `T_y=(2,2)`, `T_z=(2,1)`, `<2>_3=(2,2)`, `T_x x T_z=(2,2)`,
`T_x x T_x=(1,4)`, `T_x x T_y=(2,4)`, `T_x + <2>_3=(3,4)`; max/min fail
multiplicativity (`2 != 4`, `2 != 1`), sum/product fail normalisation (`4 !=
2`), product defect `12 - 6 = 6`, inverse `1/R_1` fails monotonicity on the
verified restriction `(pi^3) M_2 = <2>_3` (`R_1` ranks `4 > 2`), RMS
`L2^2(T_x)=5/2`, `L2^2(T_x x T_x)=17/2` with `34 > 25`, convex
`h(T_x)=h(T_z)=3/2`, `h(T_x x T_z)=2 < 9/4` (defect `-1/4`), geometric
`g^2` values `2, 4, 12` with `36 > 32`.  Rank-pair achievable pairs
`(1,2),(2,1)`, `det = -3`, cross difference `-1`, defects
`0, -3/16, -1/4, -3/16, 0`.  Support witness: `A^{x3}|000> = (e0+e1)^{x3}`,
support `8 > 1`.

Declared pairs rebuilt from our own tensor constructors (no Wave-4 citation
needed): five all-cuts-flat matched pairs with rank products
`64 = 2^6`, `2^20`, `2^16`, `2^40`, `2^18` and uniform exponents
`2, 20/7, 16/7, 8/3, 18/7`; `D4/Q8` profile `[8,8,20,8,8,8,8]`, mask 5
non-flat, balanced, rank product `5242880 = 2^18 * 20`.

### 3.2 Claim-by-claim findings

* **R17EXOT-01 (replicated_with_qualification, D4):** flat-evaluation proof
  sound.  For every `theta in P(B)` and all-cuts-flat `T`,
  `E_theta = R_theta = M^theta`; for laminar `theta`, `E^theta = M^theta`
  (BCFLN Prop 3.2 + CVZ Thm 3.24 + VZ26 Thm 6.8).  Qualification D4: the
  sixth exact value `(2^18*20)^{1/7}` is only the uniform `M^theta`
  rank-product bound on D4/Q8 (non-flat mask 5), not an `E_theta`/`F_theta`
  value; D4/Q8 blindness is by local-unitary equivalence.
* **R17EXOT-02 (replicated_with_qualification, D3):** all axioms and the
  sandwich `F_theta <= F~_theta <= M^theta`, `F~_theta <= F^theta` (laminar)
  verified.  The direct-sum flat test cannot refute additivity (weighted
  AM-GM).  D3: the displayed inequality `F_theta(S^{x k}) >= F~_theta(S)^k`
  in the Theorem 2(3) superadditivity proof is reversed; the conclusion is
  true via the standard convergence/epsilon argument.
* **R17EXOT-03 (replicated):** VZ26 Thm 6.8 (=1.9) verified; laminar
  `F^theta` is spectral, so `R^theta = E^theta`; singleton CVZ case and SDW
  Thm 1.1 verified; non-laminar upper non-normalisation on `<2>_4` (BCFLN
  Claim D.3/Remark D.4) verified.
* **R17EXOT-04 (replicated):** VZ26 Def 2.3/Thm 2.4/Prop 5.1/Cor 6.12
  verified; `a1/a2` witness exact.  `A`-good requires the irreducible-set
  restriction; the rank-product weight is not subadditive over all tensors.
* **R17EXOT-05 (replicated_with_qualification, D2):** S15 exact certificates
  and `F_AB(S) < 4 = F^AB(S)` verified.  D2: the claimed strict
  `F_theta(S) < F~_theta(S)` is not implied; only
  `F_theta(S) <= F~_theta(S) <= 4` with `F_theta(S) < 4`.
* **R17EXOT-06 (replicated):** max-flattening, slice/partition/asymptotic
  slice, asymptotic rank/subrank no-go certificates all exact.  Note
  `<2,2,2>` is the matrix multiplication tensor `M_2`, matching VZ26's
  definition; every factor has rank/asymptotic rank 2 and subrank/asymptotic
  subrank 1.
* **R17EXOT-07 (replicated_with_qualification, Q3):** lattice proof and
  defects recomputed.  The proof requires the achievable-pair monoid to
  generate a rank-2 group and contain pairs `(1,2),(2,1)`; certified for the
  `k=3` party pair `(1,3)`, not for arbitrary bipartition pairs.
* **R17EXOT-08 (replicated_with_qualification, D1):** conclusions and exact
  certificates verified; Holder equality condition re-derived.  D1: the
  displayed convex defect has the wrong sign; the correct identity is
  `+lambda(1-lambda)(phi_1(S)-phi_2(S))(phi_1(T)-phi_2(T))`, which produces
  the certified `-1/4` on `(T_x,T_z)` at `lambda=1/2`.
* **R17EXOT-09 (replicated):** all pointwise operation certificates exact,
  including the restriction `(pi^3) M_2 = <2>_3`.
* **R17EXOT-10 (replicated):** support-size witness exact; GL-orbit-minimal
  support left open.
* **R17EXOT-11 (replicated_with_qualification, Q5):** flat-saturation lemma
  sound; candidates and exact failures verified.  The geometric-entropy
  witness uses the two-cut `(R_1,R_3)` mean (`m=2`).
* **R17EXOT-12 (replicated_with_qualification, D4, Q4):** six declared pairs
  rebuilt; D4/Q8 blindness by committed R17SPEC3-08 (independently
  re-verified here); open ledger preserved.

---

## 4. Audit of `round17_interval_subrank` (15 committed claims)

### 4.1 Independent recomputation

`results.json: recomputed.interval`.  Profiles recomputed for all 16 catalog
tensors (exact `Q(i)` for the rectangle pair): `Delta_3 [3,3,3]`,
`Delta_4/M_2 [4,4,4]`, `U_3 [3,3,3]`, `OA_plus/OA_minus
[4,16,16,4,16,4,4]`, `T_trivial/T_pauli [4,4,16,4,16,4,4]`, `T_rect/conj
[2,2,4,2,4,2,2]` with the three `2|2` cuts non-flat, `T1/T2 m=1
[8,8,8,2,4,4,4]`, `T1/T2 m=2 [16,16,16,4,8,8,8,2,8,8,8,2,4,4,4]`,
`D4/Q8 [8,8,20,8,8,8,8]` with mask 5 non-flat; all 8 declared pairs
profile-matched and balanced.

Box restriction certificates: all 11 verified with our own coordinate maps
(`M_2`, `OA_plus`, `OA_minus` coefficients `-1,1`, `T_trivial`, `T_pauli`,
`D4`, `Q8`, `T1_m1`, `T2_m1`, `T1_m2`, `T2_m2`).  Exhaustive 16-map search of
2-label coordinate boxes for `T_rect` finds none.  The `<2>_4 not <= T_rect`
argument uses the cut-rank obstruction: a restriction `<2>_4 <= T_rect` with
all local dims 2 forces invertible local maps and all cut ranks 2, but
`T_rect` has `2|2` cut rank 4.

Algebra identities: `(F^3) A_trivial = 16 <4>_3` (Hadamard 4x4 invertible);
`(P x P x (P S)) M_2 = 2 A_pauli` (Pauli change and leg-3 swap invertible);
Strassen seven-term decomposition reconstructs `M_2`; leg-4 contraction of
`T_trivial`/`T_pauli` with `(1,1,1,1)` gives `iota(A_trivial)`/`iota(A_pauli)`
on all 16 support terms.

Tensor powers: small `T_rect^{x2}` profile recomputed `[4,4,16,4,16,4,4]`,
support 16, max cut rank 16 -> `R=16`.  For `T1_m1`/`T2_m1` the base profiles
and supports (`16`, `8`) were computed; support squares `256`, `64` verified
by explicit support enumeration; squared ranks `[64,64,64,4,16,16,16]` and
`Q(square)=4` (supermultiplicativity `2^2=4` and min cut rank 4),
`R(T2_m1^{x2})=64` (max cut rank = support = 64) derived symbolically.  **No
64x16 Gaussian elimination was run.**

D4/Q8 exact local-unitary certificate: group axioms verified for both tables;
Fourier unitaries `U_D4`, `U_Q8`, `W = U_Q8^dagger U_D4` all unitary over
`Q(sqrt(2), i)`; `W^{x4} T_D4 = T_Q8` on all **512** entries (0 mismatches).

Derived intervals (`results.json: recomputed.interval.derived_intervals`)
and pair table are internally consistent with the profiles:
`OA_plus/OA_minus/T_trivial/T_pauli`: `Q~ in [2,4]`, `R~ = 16`;
`T_rect/conj`: `Q~ in [1,2]`, `R~ = 4`; `D4/Q8`: `Q~ in [2,8]`,
`R~ in [20,512]`; `T1/T2`: `Q~ = 2`; `Delta_3/4`: `Q~=R~=3/4`;
`M_2`: `Q~=4`, `R~ in [4, 2^omega]`; `U_3`: `Q~=3`, `R~ in [3, 3931/1000)`.

### 4.2 Claim-by-claim findings

* **R17INTV-01 (replicated):** VZ26 Thm 1.1 and CVZ Prop 1.6 verified.
* **R17INTV-02 (replicated_with_qualification, Q6):** bounds re-derived;
  singleton quantum values verified; 1-dim embedding preserves `R~` but not
  `Q~` (lane states `R~` only, correct).
* **R17INTV-03 (replicated):** 11 box certificates and `T_rect` non-box
  argument verified.
* **R17INTV-04 (replicated_with_qualification, Q7):** `R~` squeezes verified;
  `T1_m` upper bound uses external `omega` and symbolic embedding.
* **R17INTV-05 (replicated_with_qualification, Q7):** Alman-Li Thm 1.2/1.3
  and VZ26 Section 1 verified; `U_3 = cw_2` relies on committed
  `round17_cw`.
* **R17INTV-06 (replicated_with_qualification, Q7):** exact Q~ values follow
  from box/unit/Fourier plus cited `R(M_2)=7` (Winograd/Shitov) for
  `Q(M_2) <= 3`.
* **R17INTV-07 (replicated_with_qualification, Q7):** `A_pauli ~ M_2`
  verified in-lane; `Q~(M_2)=4`, `Q~(U_3)=3` (CVZ Cor 4.5 + committed
  `round17_cw`), `Q(U_3)=2` are cited/committed.
* **R17INTV-08 (replicated_with_qualification, D7):** intervals recomputed
  and preserved; critical refinement to `Q~=4` invalid (see Section 5).
* **R17INTV-09 (replicated):** exact Fourier/Pauli/Strassen7/contraction
  identities; algebra-type conclusion consistent.
* **R17INTV-10 (replicated_with_qualification, D6, Q10):** claim statement
  verified symbolically with small certificates; the prose
  `Q(T^{x n}) = 4^n` for OA/twisted is false (D6).
* **R17INTV-11 (partially_refuted, D5):** singleton value formula and
  matched-pair equality verified; the laminar-upper non-spectrality clause is
  false per VZ26 Thm 6.8 (=1.9); numerical flat-value conclusion stands.
* **R17INTV-12 (replicated_with_qualification, Q9):** separator criterion
  sound; GP1-GP7 relies on committed `round17_realize` Theorem 2; `k>=4`
  scope honest.
* **R17INTV-13 (replicated):** eight-pair table consistent; reductions
  valid; no endpoint difference proved.
* **R17INTV-14 (replicated):** D4/Q8 LU recomputed independently (512
  entries).
* **R17INTV-15 (replicated):** open ledger honest.

---

## 5. Critical adversarial check (D7)

Question audited: does restricting/projecting `D -> C^1` map
`T_trivial`/`T_pauli` to embedded 3-party multiplication tensors
`A_trivial`/`A_pauli`, and does `Q~` restriction monotonicity + `Q~(A)=4` +
cut-rank upper 4 force `Q~(T_trivial)=Q~(T_pauli)=4` (versus the lane's
`[2,4]`)?

1. **Contraction identities verified exactly.**  Applying the all-ones
   covector `(1,1,1,1)` on leg 4 of
   `T_omega = sum_{a,b} omega(a,b) |a,b,a+b,a+b>` gives
   `sum_{a,b} omega(a,b) |a,b,a+b,0> = iota(A_omega)` for both cocycles
   (`equals_iota_A = True` for `T_trivial` and `T_pauli` on all 16 terms).
2. **The refinement is invalid.**  `Q~(A_omega)=4` is the **3-party**
   asymptotic subrank of `A_omega`.  The projected tensor `iota(A_omega)` is
   a **4-party** tensor with dims `(4,4,4,1)`.  Its 4-party flattening rank
   across `{4}|{1,2,3}` is 1, and the cut-rank functional `R_{4|123}` is a
   universal 4-party spectral point with value 1 on `iota(A_omega)`.
   Therefore `Q~(iota(A_omega)) = 1`: every universal spectral point
   `psi` evaluates `psi(iota(A)) >= Q~(iota(A)) = 1`, and equality is
   attained, while `<r>_4 <= iota(A_omega)` is impossible for `r >= 2`
   because `<r>_4` has `{4}|rest` flattening rank `r` and
   `iota(A_omega)` has flattening rank 1.  Restriction monotonicity (for
   `S <= T`, `Q~(S) <= Q~(T)`) therefore gives only
   `Q~(T_omega) >= Q~(iota(A_omega)) = 1`, which is weaker than the box
   lower bound 2.  It does **not** give `Q~(T_omega) >= 4`.
3. **Valid observation (no improvement).**  The map
   `phi -> phi o (id^3 tensor ones)` sends 3-party universal spectral points
   to 4-party universal spectral points (restriction monotonicity,
   additivity, normalisation `<r>_4 -> <r>_3`; multiplicativity because the
   all-ones covector on `C^4 tensor C^4` is the tensor product of all-ones
   covectors).  Hence `psi(T_omega) = phi(A_omega)` and maximizing gives
   `R~(T_omega) >= R~(A_omega) = 4` (weaker than `R~=16` from max cut rank
   = support), while minimizing only gives `Q~(T_omega) <= Q~(A_omega) = 4`
   (the existing cut-rank/min-cut upper bound).  No lower bound on `Q~`
   improves.
4. **OA_plus/OA_minus bounds confirmed.**  For each: min cut rank 4, max cut
   rank 16, support 16, box lower bound 2 -> `Q~ in [2,4]` and
   `R~ = 16` exact (max cut rank = support).  Single-copy `Q <= 3` by the
   invertibility lemma (if `<4>_4 <= T`, all four 4x4 local maps are
   invertible, forcing all cut ranks 4, contradicting the `2|2` cut rank 16),
   and `Q(T^{x n}) < 4^n` for every finite `n` by the same argument on
   `T^{x n}` (D6).
5. **Conclusion:** the lane's interval `[2,4]` is preserved and not refined;
   the exact value of `Q~(T_trivial)`, `Q~(T_pauli)`, `Q~(OA_plus)`,
   `Q~(OA_minus)` remains open.

---

## 6. Discrepancy register D1-D8

| id | severity | affected | detail |
|---|---|---|---|
| D1 | symbolic sign error | R17EXOT-08 | convex defect displayed as `-lambda(1-lambda)(...)`; correct sign is `+`; certificate `-1/4` matches the `+` formula; conclusion unaffected |
| D2 | logical gap / overclaim | R17EXOT-05, R17EXOT-12 | strict `F_theta(S) < F~_theta(S)` not implied; only `F_theta(S) <= F~_theta(S) <= 4` with `F_theta(S) < 4` |
| D3 | proof detail | R17EXOT-02 | displayed `F_theta(S^{x k}) >= F~_theta(S)^k` direction reversed; superadditivity still true via standard limit/epsilon argument |
| D4 | documentation | R17EXOT-01 | `(2^18*20)^{1/7}` is the uniform `M^theta` bound on D4/Q8 (non-flat mask 5), not a flat `E_theta`/`F_theta` value |
| D5 | conceptual error in prose/scope | R17INTV-11 | laminar non-singleton upper quantum functionals ARE spectral points (VZ26 Thm 6.8); BCFLN Thm 3.14 is about lower functionals; flat-value conclusion stands |
| D6 | false consequence prose | R17INTV-10 | `Q(T^{x n})=4^n` for OA/twisted false; `Q(T^{x n}) < 4^n` for every finite `n`; claim 10 statement unaffected |
| D7 | invalid proposed refinement | R17INTV-08, R17INTV-09 | contraction to `iota(A)` gives 4-party `Q~=1`, not 4; `[2,4]` preserved |
| D8 | metadata/tasking count | R17INTV-*, R17EXOT-* | tasking headline 16/28 vs committed 12 + 15 = 27 |

Sibling artifacts were **not edited** (owned paths restricted to this audit
lane); all discrepancies are reported here for the parent/lane owners.

---

## 7. Qualifications, open risks, underdetermined findings

**Qualifications Q1-Q10** are recorded in `results.json`
(`qualification_register`); highlights: flat-evaluation proof conditional on
BCFLN Lemma 2.17/footnote-10 bound; exotic rank-pair rigidity certified only
for `k=3` party pair `(1,3)`; D4/Q8 blindness relies on committed R17SPEC3-08
(re-verified here); geometric-entropy test is a two-cut witness; interval
cut-rank bounds use bipartition gauge points; external/committed inputs
listed per claim; GP1-GP7 scope `k=3` only; large tensor squares symbolic.

**Open risks R1-R7** (`open_risk_register`): bounded finite certificates,
unrefereed 2026 preprints, open `omega>2`/`R~(U_3)>3`, target runners not
re-executed, D4/Q8 64x64 Gaussians, static checks vs prose correctness,
bounded novelty search.

**Underdetermined findings:** exact `Q~` of the four flat 4-party tensors in
`[2,4]`, `Q~(T_rect)` in `[1,2]`, `R~(D4)` in `[20,512]`, `F~_theta(S)`
value/spectral status, general-`k` rank-only classification, exotic
separators.

---

## 8. Independent verdict ledger (27 committed claims)

| claim | verdict | claim | verdict |
|---|---|---|---|
| R17EXOT-01 | replicated_with_qualification (D4) | R17INTV-01 | replicated |
| R17EXOT-02 | replicated_with_qualification (D3) | R17INTV-02 | replicated_with_qualification (Q6) |
| R17EXOT-03 | replicated | R17INTV-03 | replicated |
| R17EXOT-04 | replicated | R17INTV-04 | replicated_with_qualification (Q7) |
| R17EXOT-05 | replicated_with_qualification (D2) | R17INTV-05 | replicated_with_qualification (Q7) |
| R17EXOT-06 | replicated | R17INTV-06 | replicated_with_qualification (Q7) |
| R17EXOT-07 | replicated_with_qualification (Q3) | R17INTV-07 | replicated_with_qualification (Q7) |
| R17EXOT-08 | replicated_with_qualification (D1) | R17INTV-08 | replicated_with_qualification (D7) |
| R17EXOT-09 | replicated | R17INTV-09 | replicated |
| R17EXOT-10 | replicated | R17INTV-10 | replicated_with_qualification (D6, Q10) |
| R17EXOT-11 | replicated_with_qualification (Q5) | R17INTV-11 | **partially_refuted (D5)** |
| R17EXOT-12 | replicated_with_qualification (D4, Q4) | R17INTV-12 | replicated_with_qualification (Q9) |
| | | R17INTV-13 | replicated |
| | | R17INTV-14 | replicated |
| | | R17INTV-15 | replicated |

Counts: **replicated 11, replicated_with_qualification 15,
partially_refuted 1, refuted 0, underdetermined 0**.

---

## 9. No-substitution, static and determinism

`results.json: no_substitution_audit` scans all owned `.py` files and the test
file: imports are only stdlib (`ast`, `fractions`, `hashlib`, `itertools`,
`json`, `pathlib`, `typing`) and the own package; 0 float literals, 0 complex
literals, no forbidden modules, no sibling-lane imports.  Sibling lanes are
opened only as committed JSON/TSV/manifest data.  `determinism_audit` records
that target runners were not re-executed, and `build_results()` is
deterministic: the test rebuilds the canonical JSON and compares it to the
committed `results.json` and manifest SHA-256.

`manifest.json` records results SHA-256/bytes, all owned source hashes, claims
and notes hashes, test file hash, check count, verdict counts and audited
claim counts.

---

## 10. Reproduction and test coverage

`python3 -m experiments.round17_wave5_audit.run_all` writes `results.json` and
`manifest.json` deterministically.  `tests/test_round17_wave5_audit.py` checks
manifest/schema/static properties, own claims schema, target artifact/schema/
static audit, independent recomputation spot checks (exotic S15 / pointwise /
rank-pair, interval box certificates / Fourier / Pauli / Strassen7 /
contraction / T_rect box search / D4-Q8 unitaries and 512-entry map),
critical adversarial check, cross-check agreement, 27-claim verdict ledger,
registers, own static scan and deterministic rebuild equality.

## 10. Post-audit target remediation (after Wave-5 integration)

Target lanes were repaired after this audit. `round17_exotic_regularized`:
D1 convex-combination defect sign corrected to `+lambda(1-lambda)(...)`
(`-1/4` on T_x,T_z at lambda=1/2); D2 strict gap changed to
`F_theta(S)<=F~_theta(S)<=4` with `F_theta(S)<4`; D3 superadditivity proof
detail replaced by convergence/epsilon-binomial argument; D4 D4/Q8 value
labelled only as rank-product `M^theta` bound, not flat evaluation.
`round17_interval_subrank`: D5 corrected to state laminar upper quantum
functionals ARE spectral (VZ26 Thm 6.8/1.9), lower functionals not spectral
(BCFLN Thm 3.14); D6 replaced false `Q(T^⊗n)=4^n` by
`Q(T^⊗n)<4^n` (invertibility/cut-rank obstruction) with `R(T^⊗n)=16^n`
and Q~∈[2,4] unchanged; D7 critical check confirms contraction to embedded
A gives only Q~≥1, so [2,4] stands. D8 counts are 12 exotic + 15 interval =27.
Both target lanes rerun deterministically with 0 check failures and tests
passing; audit results/manifest refreshed; historical discrepancy register and
pre-remediation verdict ledger retained for provenance.
