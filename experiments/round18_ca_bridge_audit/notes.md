# Round-18 CA bridge audit (`R18CABA-`)

Owner `round18-ca-bridge-audit` · Round 18 · base commit **`a4a3a61`** · claim
prefix **`R18CABA-`** · owned paths `experiments/round18_ca_bridge_audit/**`
and `tests/test_round18_ca_bridge_audit.py`.

Audited targets (opened only as committed JSON/TSV/manifest/source text,
never imported, executed or edited):

| lane | committed claims | summary checks | prefix |
|---|---|---|---|
| `round18_ca_spacetime` | 11 | 10/10 passed | `R18CA-` |
| `round18_ca_bridge` | 12 | all check-summary flags true | `R18CAB-` |
| **total** | **23** | | |

Prior context read as text only: `round17_ca_level5` (not edited).

Commands:

```bash
python3 -m experiments.round18_ca_bridge_audit.run_all
python3 -m pytest -q tests/test_round18_ca_bridge_audit.py
```

All arithmetic in the lane is exact: Python integers, GF(2) bit-mask cyclic
polynomials in `GF(2)[S]/(S^N - 1)`, exact integer Gram matrices, exact
rational ranks (`fractions.Fraction`), integer characteristic polynomials
(Faddeev-LeVerrier over `Z`) and exact BFS over finite multiplicative
semigroups/unit subgroups. There is no floating point, no randomness, no
wall clock, no third-party library and no sibling-lane import in any owned
module (AST scan). Bounded scans certify declared caps only.

---

## 0. Result summary

**Verdict ledger (23/23 target claims adjudicated):**

* **confirmed: 14** (9 spacetime: `R18CA-01,02,03,06,07,08,09,10,11`;
  5 bridge: `R18CAB-02,05,06,10,11`);
* **qualified: 8** (2 spacetime: `R18CA-04,05`; 6 bridge:
  `R18CAB-01,03,04,07,09,12`);
* **refuted: 1** (`R18CAB-08` reversible-linear no-separation, together with
  K4's linear reversible characterisation and register O3).

**Three substantive audit defects:**

1. **D1 (major, bridge).** `R18CAB-08`/K4 equate "GF(2)-linear reversible"
   with "transfer matrix is a permutation matrix", and conclude that the
   reversible linear class has zero static-to-causal gap. This is false:
   any invertible circulant matrix `P` gives a bijective (reversible) linear
   CA. Concrete certificate: on `N=8`, Rule 150 `P = 1+S+S^{-1}` is mask
   `131`, rank `8`, inverse mask `109`, **not** a permutation matrix; the
   dual tensors `T_P` and `T_{P^{-1}}` are distinct, matched on all 32767
   canonical labelled cuts, and have `D_1 = 1 vs 3` and `W_R_min = 32 vs 64`
   (`N=5`: masks `19/13`, `D_1 = 1 vs 2`, `W_R_min = 20 vs 30`). Thus
   `R18CAB-04`'s own pair already lies in the reversible linear class. The
   narrow statement for permutation-matrix shifts `S^s` (singleton fibers,
   `D_1 = rho`, gap 0) is true and confirmed for `N=5,7,8`.
2. **D2 (major, bridge).** `R18CAB-03(iv)` states
   `X_A(C) = sum_s 2R_s(R_s+1)` and `V*X_A >= 2N rho(rho+1)` for "every
   presentation satisfying `R_s <= min(m,N-m)`". These silently require the
   full window `O_s = {-R_s..R_s}`. Model K permits arbitrary nonempty
   read-offset sets. Exact counterexamples:
   * `N=8`, `P = S^{-1}` mask `128`, `tau=1`, `O={-1}`, `R=1`, `rho=1`,
     contiguous `A={0}` (`m=1`): `X_A = 2` (formula 4), `V*X_A = 16 < 32`;
   * `N=8`, `Q = P_150^{-1}` mask `109`, `tau=1`, `O={0,+-2,+-3}`, `R=3`,
     `rho=3`, `m=4`: `X_A = 20` (formula 24), `V*X_A = 160 < 192` (the
     claimed asymptotic `Q` lower bound `N^2(N/2-1)`).
   Both sparse layers realize the stated transfer polynomial exactly. The
   formulas are true in the restricted window class W (target's 48-check
   certificate only tests full windows).
3. **D3 (moderate, bridge).** `R18CAB-09` p-coordinate is ambiguous and
   internally inconsistent. K5 defines `p` only as "number of connected
   components of the co-dependency graph on input cells". On the composite
   map all three presentations of `T_{150,N,q}` have `p = q`; `results.json`
   stores `P1 p=1` (hard-coded), `P2 p=q`, `P3 p=q`, whereas `claims.tsv`
   and the notes table state `P3 p=1`. Per-layer declared read-offset sets
   give `P1=1, P2=q, P3=1` (matching notes, not `results.json` P3). The
   coordinate-wise minima (`D_1, V_min, W_R_min, W_a_min`) are unaffected
   and confirmed.

Other recorded discrepancies (D4-D12) are listed in §10: `R18CAB-07`
hypothesis-string error and `P_102` rule-label mismatch (`I+S^{-1}` is ECA
rule 60 under the lane's own convention); notes-table max-word-length errors;
`R18CAB-03` claims-summary `W_R_min = 2N(T+1)` error (43/66 rows); identity
`Omega` edge case and `n=4` degeneracy in the spacetime lane; the misattributed
third author "G. Sierra" on Piroli–Cirac; stale caps metadata; an absent
`N=4` complete-spectrum re-check; and bare numeric target claim ids.

---

## 1. Provenance and primary-source verification (independent)

Response ids recorded in `data/results.json.startup_web_search`; exact quotes
with SHA-256 hashes in `sources[].quote_sha256`.

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, "A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic
  rule", *Applied Mathematics and Computation* **357** (2019) 23–34,
  DOI `10.1016/j.amc.2019.03.060`. Repository PDF fetched in full
  (`my0t1f8iuusz8v`; search `my0t19faw8rtbv`). Independently confirmed:
  Theorem 1 (`D_{b/N}(x^N)`), Theorem 2, Theorem 3, Corollary 4, **Theorem 4**
  ("when `(n,3)=1`, inverse transition dipolynomial
  `D_k(x^3)=1+sum_{i=1}^k(x^{3i}+x^{-3i})` mod `x^n-1`", `n=3k+r`), Table 2
  (`n=4,5,7,8,10,11,16,17`) and Example 2 (`n=10`). The target attribution of
  the closed form to HSMR2019 Theorem 4 is correct. The R=1 prior attribution
  to Encinas and del Rey (2007) was not independently fetched.
* **MOW1984** — O. Martin, A. M. Odlyzko, S. Wolfram, "Algebraic Properties
  of Cellular Automata", *Comm. Math. Phys.* **93**(2) (1984) 219–258, DOI
  `10.1007/BF01223745`. Full 43-page author-hosted PDF fetched
  (`my0t1dnclvt6kp`; search `my0t19faw8rtbv`); confirmed characteristic
  polynomial configuration encoding modulo `x^N-1`, additive multiplication
  by a fixed dipolynomial, Rule 90 polynomial `x+x^{-1}`, and bibliographic
  data. Target's metadata-only caveat is conservative (their fetch attempt
  failed on a different URL; no theorem depends on it).
* **Hedlund1969** — G. A. Hedlund, "Endomorphisms and automorphisms of the
  shift dynamical system", *Math. Systems Theory* **3**(4) (1969) 320–375,
  DOI `10.1007/BF01691062`; metadata/review only (`my0t11evuto3tw`). Used for
  terminology only by both lanes; no theorem number relied on.
* **PIROLI–CIRAC 2020** — exact author line is **Lorenzo Piroli, J. Ignacio
  Cirac** (two authors), arXiv:2007.15371v3 (13 Oct 2020; v1 30 Jul 2020),
  *Phys. Rev. Lett.* **125**, 190402 (2020), DOI
  `10.1103/PhysRevLett.125.190402` (`my0t1o5udj5a8o`, `my0t1rlra5nnvh`).
  The spacetime lane's `PIROLI2020` record wrongly adds "G. Sierra" and its
  notes heading says "Piroli–Cirac–Sierra" (D9); the bridge lane records the
  two authors correctly. Background only; no quantum/SR/physics claim.
* **Kashyap2007** — N. Kashyap, "Matroid pathwidth and code trellis
  complexity", arXiv:0705.1384v1 (10 May 2007; journal version *SIAM J.
  Discrete Math.* 2009, DOI `10.1137/070691152`); abstract confirms minimum
  trellis state complexity = matroid pathwidth and NP-hardness; target cites
  it as background without making a hardness claim (`my0t11evuto3tw`).

Morita–Harao (1989) and Morita–Imai (2001) remain unverified background
citations (not used for any claim); recorded as residual risk R5.

---

## 2. Target artifact integrity

At `a4a3a61` both target manifests match committed files: `results_sha256`
and `results_bytes` match, every `source_sha256` entry matches, `claim_count`
(11 and 12), prefix, owner, round 18 and 9-column claims schema are
consistent. Target core/sections/run_all modules contain no float/complex
literals and no forbidden imports (`numpy`, `scipy`, `random`, `sympy`,
`time`, `datetime`). Target `claims.tsv` ids are bare numeric (`01`..), while
manifests declare `R18CA-`/`R18CAB-` (D12; no missing/extra claim).

The audit runner compares every recomputed field against committed
`results.json` fields: **0 mismatches** over several hundred compared values
(`target_comparison.mismatch_count = 0`). Target claims/notes defects that are
not stored in `results.json` are recorded as discrepancy checks.

---

## 3. Spacetime lane: independently reproduced certificates

* **R18CA-02 / R18CA-07 closed form.** Recomputed exactly for all 132 `n` in
  `[4,200]` with `3` not dividing `n` (target cap `[4,60]` has 38 values):
  `P_n * Q_n = 1`, `Q_n = D_k(S^3)` equals the predicted residue support
  `{e : e mod 3 in {0, n mod 3}}`, size `2k+1`, `rho(P_n)=1`,
  `rho(Q_n)=floor((n-1)/2)`, symmetry, `P_n != Q_n` iff `n>=5`; 0 failures.
* **R18CA-03 / R18CA-08 spectra and Gram.** Using the independent code
  projection definition `lambda_C(A)=r_C(A)+r_C(A^c)-n` over GF(2):
  exhaustive `lambda` equality on all 1022 labelled cuts at `n=5` and all
  16382 at `n=7`; sampled small-side cuts at `n=8,10,11,13,14,16`
  (272/420/506/702/812/1056); total **21172** cuts, 0 mismatches. Exact
  integer Gram matrices on 172 canonical spot cuts (61 at `n=5`, 111 at
  `n=7`) satisfy `rank_Q = 2^lambda`, `G^2 = 2^{n-lambda} G`, and
  characteristic polynomial `(x-2^{n-lambda})^{2^lambda} x^{size-2^lambda}`
  for both `P_n` and `Q_n`; 0 failures.
* **R18CA-09 BFS depths.** Exact BFS in the unit subgroup generated by the
  invertible radius-one masks (equivalently `{S, S^{-1}, P_n}` for
  `3` not dividing `n`) for all 13 declared `n`:
  `n=5:2, 7:6, 8:3, 10:5, 11:30, 13:20, 14:13, 16:7, 17:14, 20:11, 31:30,
  32:15, 64:31` for `Q_n` (`P_n` depth 1). Every depth `>= rho(Q_n)`; exact
  all-deterministic pinning at `n in {5,8,16,32,64}` where equality holds.
* **R18CA-10 powers.** `rho(P_n^k)=k` for all declared `n` and
  `1 <= k <= floor((n-1)/2)`; first powers `rho(Q_n^k)` match target; 0
  mismatches.
* **R18CA-05 table.** All ten rows (`n=5,7,8,10,11,13,14,16,32,64`)
  recomputed exactly: `rho_Q=floor((n-1)/2)`, `A_min 1 vs rho_Q`,
  `Omega_min 3n vs n(2rho_Q+1)`, range-cap-1 lower bounds, cumulative memory
  and depth-by-range-cap dictionaries match target fields.

### Spacetime edge cases (D7, D8)

* **D7 identity.** Model G explicitly allows `tau=0` (empty presentation =
  identity). For `P=1` (`rho=0`), `Omega=0`, while `R18CA-04(v)` states
  `Omega(C) >= n(2rho+1) = n`, and `R18CA-05` states
  `Omega_min(T_P) = n(2rho+1) = n`. True `Omega_min(T_id)=0`. The proof
  parenthetical "for identity rho=0, tau=0, both sides 0" is arithmetically
  wrong (`n(2*0+1)=n`). `A_min` and one-layer-radius formulas are unaffected.
  Related boundary blemish: G5 `M_cum(C)=n(tau-1)` evaluates to `-n` at
  `tau=0`.
* **D8 `n=4`.** `P_4=1+S+S^{-1}` is self-inverse (`P_4=Q_4`, `rho=1`), so
  the `R18CA-05` "matched pair" at `n=4` is one tensor and all listed
  separation values tie. Distinct matched tensors start at `n>=5` (as
  `R18CA-02(iv)`/`R18CA-03` state).

The causal-cone bridge (R18CA-04(i)-(iv)) is valid for all deterministic
model-G layers because a radius-`R_s` translation-invariant layer expands
dependence by circular distance `<= R_s`; if `sum R_s < rho(P)`, the output
bit at an attaining support offset genuinely depends on an input outside the
cone. The bridge is not through `B(T)`: `rho` is a support invariant, and
`B`-matched pairs have different `rho`.

---

## 4. Bridge lane: dependence-radius theorem and additive bridge

* **R18CAB-02 universal theorem.** Proof checked line by line: induction on
  layers gives `delta(Phi) <= sum R_s`; `W_R = 2N(sum R_s + tau) >=
  2N(delta+tau) >= 2N(delta+1)`; a single radius-`delta` window layer is an
  admissible class-U presentation attaining `W_R = 2N(delta+1)` for every
  non-identity tensor; `tau R >= delta`; `W_a >= N(2tau+1)` for
  non-constant non-permutation maps (a unary layer is constant or a
  permutation). Exact scans reproduced: `N=3` (T=1..3) 768 pairs, 256 unique
  maps, min-depth `{1:256}`, delta `{0:76,1:692}`, 768/768 single-layer
  representations; `N=4` (T=1..2) 512 pairs, 457 unique maps, min-depth
  `{1:256,2:201}`, delta `{0:16,1:264,2:232}`, 512/512 reconstructions; 0
  bound failures.
* **R18CAB-03 additive formulas.** `delta = rho(P)`, `W_R_min=0` for `P=1`
  and `2N(rho(P)+1)` for `P!=1`, `W_R_min(tau)=2N(rho+tau)`, `tau R>=rho`,
  `D_1>=rho` all valid. Unit-radius semigroup BFS `N=2..13` reproduced:
  sizes `4,8,16,30,40,98,112,198,240,682,292,1092`, max word lengths
  `2,2,3,4,4,9,7,11,10,35,9,26`, unreachable units
  `0,0,0,0,18,0,96,180,420,682,1524,3822`, reversal-closed,
  unit-inversion-closed, 0 mixed duality pairs. Rule-150 families
  `N in {5,7,8,10,11,13}`: `D_1=T`, `rho` and `W_R_min=2N(rho+1)` all match
  for 66 rows; exhaustive canonical spectra at `N=5,7,8` (511/8191/32767)
  and 400 deterministic sampled cuts at `N=10,11,13` have 0 mismatches.
  **Caveats:** (iv) refuted as universal (D2); claims summary
  `W_R_min=2N(T+1)` fails on 43/66 rows where `rho(P^T) != T` (D6); notes
  max-word-length column wrong for `N=2,3,4,6,9,12` (D5).

### Sparse-offset counterexamples (D2)

`comm_reads(n, offsets, m)` over contiguous `A={0..m-1}`:

| example | `N` | mask | `rho` | offsets | `R_s` | `m` | `X_A` | `2R(R+1)` | `V*X_A` | claimed bound |
|---|---|---|---|---|---|---|---|---|---|---|
| a: `P=S^{-1}` | 8 | 128 | 1 | `{-1}` | 1 | 1 | 2 | 4 | 16 | 32 |
| b: `Q=P_150^{-1}` | 8 | 109 | 3 | `{0,+-2,+-3}` | 3 | 4 | 20 | 24 | 160 | 192 |

Both are legal class-A/class-U single-layer presentations (`tau=1`) realizing
the same transfer polynomial; sparse polynomial equality was checked. The
full-window presentations give `X_A = 4` and `24` (equality in the claimed
formulas). This refutes R18CAB-03(iv) and the R18CAB-04 `V*X_A` lower bound
as stated over class U/K; it is not a defect of the full-window subclass W.

---

## 5. Rule-150 `N=2^m` asymptotic separation and census

* **R18CAB-04.** For `m=3..7` (`N=8..128`): exact order `d=N/2`, explicit
  inverse `P^{-1}=U+R_j` (`j=2` for `m` even, `j=1` for odd), `rho(P)=1`,
  `rho(P^{-1})=d-1`, `rho(P^T)=T` for `1<=T<=d-1`, `P^d=1`,
  `P^T P^{d-T}=1`, distinct tensors, `D_1=1 vs d-1`, `W_R_min=4N vs N^2`
  (`N=8..128`: 32/64, 64/256, 128/1024, 256/4096, 512/16384). Exhaustive
  `lambda` equality on all 32767 canonical cuts at `N=8`: 0 mismatches;
  formula/order/rho also spot-checked to `m=12`. The `V*X_A` lower bound
  inherits D2. The notes wording "65536 labelled cuts (32767 canonical
  pairs)" should be "65534 nonempty proper labelled cuts".
* **R18CAB-05 census `N=2..7`.** All `2^N` circulant matrices per `N`
  classified by full canonical-cut connectivity profile: classes
  `4,8,16,27,58,107`; histograms `{1:4},{1:8},{1:16},{1:22,2:5},
  {1:52,2:6},{1:86,2:21}`; every size-2 fiber is a duality pair
  `{P, rev(P^{-1})}` (0 non-duality); every permutation mask is singleton;
  `Delta_W = 2N Delta_rho` exactly; max gaps match target (`N=5` 1/1/10,
  `N=6` 1/infinity/12, `N=7` 2/5/28); all six `N=6` pairs have both members
  unit-radius unreachable. Specific witnesses confirmed: `N=5 {7,26}`
  (`D_1 2 vs 3`), `{11,28}` (`rho 2,2` but `D_1 4 vs 3`), `N=7 {14,110}`
  (`rho 3,3`, `D_1 3 vs 8`), `{67,91}` (Rule 150 vs dual: `rho 1,3`,
  `D_1 1,6`, `W gap 28`). General-`N` fiber rigidity remains conjectural.
* **Reversible permutation shifts.** For permutation matrices `S^s`,
  profiles are pairwise distinct on all canonical cuts at `N=5,7,8`
  (511/8191/32767; witness cut index 32/128/256 with lambdas 0 vs 2), and
  `D_1=rho=min(s,N-s)`; the analytic cut `{x_0, y_{-s}}` separates shift `s`
  (lambda 0) from every other shift (lambda 2).

---

## 6. No-gos, reversible-linear refutation, transducer, composition

* **R18CAB-06 cut-determined no-go.** Estimator worst-case error `>= Delta_c/2`
  follows from the triangle inequality and `F(T_A)=F(T_B)`; quantitative
  table values match (`D_1` halves 1,3,7,15,31; `W_R` halves
  16,96,448,1920,7936). Affine output-complement coset: 16 affine rules x 31
  canonical cuts = 496 exact characteristic-polynomial comparisons vs linear
  parts, 0 mismatches; identity vs complement `B` difference 0 on 7,21,36,
  55,78,105,136 cuts for `N=2..8`; `Delta_W=2N`. Scope is cut-determined /
  `B`-factorizable functionals; CVZ identification is inherited.
* **R18CAB-07 unlabeled/transport no-go.** `P_90^q = S^q P_102^{2q}` holds
  for `P_90=S+S^{-1}`, `P_102=1+S^{-1}`; 12 rows `N=8..13, k=0,1` have
  matrix identity true, equal unlabeled `lambda` multisets on side-`<=3`
  cuts (696..2951 cuts), labeled differing counts 32,36,40,44,48,52,
  `rho/D_1 = 1 vs 2` (`k=0`) and `2 vs 4` (`k=1`). **D4:** the
  `theorem_statements` hypotheses contain a wrong/contradictory weaker
  clause `2^{k+1} <= N`; exact factor 2 requires `4*2^k <= N`
  (`N=6,k=1`: both `rho=2`, counterexample). Also `P_102=I+S^{-1}` is ECA
  rule 60 under the lane's own `(4l+2c+h)` convention (rule 102 is
  `c xor h = I+S`).
* **R18CAB-08 — REFUTED as stated (D1).** The general reversible linear
  class is all invertible circulant matrices, not only permutation matrices.
  Explicit exact certificate: `N=8` mask `131` (Rule 150) is invertible
  (rank 8, inverse `109`) and is not a permutation matrix; exhaustive
  canonical-cut `lambda` profiles of `131` and `109` match (0 mismatches),
  tensors distinct, `D_1 1 vs 3`, `W_R_min 32 vs 64`. `N=5` masks `19/13`
  similarly `D_1 1 vs 2`, `W_R 20 vs 30`. The permutation-matrix subclass
  result remains confirmed.
* **R18CAB-09 partitioned tradeoff.** 32 Frobenius matrix/tensor
  factorisation checks (`N=4,6,8`, 8 masks) 0 failures. For
  `(N,k)=(6,1),(10,1),(12,1),(12,2)`, `P2` offsets `{0,+-q}` realizes the
  same polynomial `P_150^q` as `P1`, and `P3` window radius `q` can realize
  the same linear map; cost formulas match:
  `P1 (tau=q,R=1,arity=3,V=Nq,W_R=W_a=4Nq)`,
  `P2 (1,q,3,N,2N(q+1),4N)`, `P3 (1,q,2q+1,N,2N(q+1),N(2q+2))`,
  minima `D_1=q, V_min=N, W_R_min=2N(q+1), W_a_min=4N` not simultaneously
  attained. `p` values inconsistent (D3); stale caps metadata (D10).
* **R18CAB-10 transducer.** 15/15 exact prefix-rank certificates at `N=5`
  (cell subsets side `<=2`), rank of Gram flattening `=2^lambda`. Exact
  subset-DP `M_stream`: Rule-150 pairs have equal `M_stream=4` at
  `N=5,7,8,10,11,13` with `sum_stream_min=12,20,24,32,36,44`; `N=7` shift
  has `M_stream=2` vs max cell-cut lambda 6 and max all-leg lambda 7;
  Rule-150 `N=5` max all-leg lambda 5, `N=7` 7; strict coarsening counts by
  `N=2..7` (vs all-leg) `1,6,10,25,51,105` and (vs cell) `0,0,8,8,47,91`.
  Positive bridge for state dimension only under standard sequential exact
  realization semantics; delay/depth/wire not claimed `B`-determined.
* **R18CAB-11 composition/repeated execution.** Composition laws exact;
  duality closure `rev((PQ)^{-1}) = rev(P^{-1})rev(Q^{-1})` and `rho`/`W_R`
  subadditivity checked on all 249 capped pairs (0 failures), plus profile
  closure on all 225 `N=5` invertible pairs (0 failures). Repeated execution
  `m=3..6`: `rho=T`, `D_1=T`, `W_R_min=2N(T+1)`; `N=8` exhaustive static
  folding `B(T)=B(d-T)` over 32767 canonical cuts x 3 values of `T`, 0
  mismatches.
* **Nonlinear / affine coset.** `N=3,T=1` complete labelled spectra for all
  256 ECA rules: 72 classes with histogram `{2:16,4:56}`; exactly one class
  `{51,204}` (identity vs output complement) has differing causal
  coordinates (`delta=0,0`; `D_1=0,1`; `W_R_min=0,6`); all other matched
  pairs share coordinates. No nonlinear matched-spectrum separation beyond
  this affine coset is found; `N=3,T=1` identity class verified rule 204 =
  identity, rule 51 = bitwise complement.

---

## 7. Discrepancy register (D1-D12)

| id | severity | lane | summary |
|---|---|---|---|
| D1 | major | bridge | R18CAB-08/K4 reversible-linear mischaracterisation and false no-gap; invertible non-permutation Rule 150 counterexamples N=5,8 |
| D2 | major | bridge | R18CAB-03(iv)/R18CAB-04 sparse-offset counterexamples (N=8 P=S^{-1}: X_A 2 vs 4, V*X 16<32; N=8 Q=109: 20 vs 24, 160<192) |
| D3 | moderate | bridge | p-coordinate ambiguity: results.json P3 p=q vs claims/notes p=1; P1 hardcoded 1 vs composite functional q; partitioned_cases caps stale (D10) |
| D4 | moderate | bridge | R18CAB-07 wrong/contradictory `2^{k+1}<=N` hypothesis (need 4*2^k<=N; N=6,k=1 refutes); P_102=I+S^{-1} is rule 60 |
| D5 | minor | bridge | notes.md max_word_length wrong for N=2,3,4,6,9,12 (1,1,1,5,7,7 vs 2,2,3,4,11,9) |
| D6 | moderate | bridge | claims.tsv W_R_min=2N(T+1) wrong on 43/66 rows (correct 2N(rho(P^T)+1)) |
| D7 | minor | spacetime | identity Omega=0 < n: R18CA-04(v) and Omega_min(T_id)=n false at P=1; "both sides 0" slip; G5 M_cum=-n at tau=0 |
| D8 | minor | spacetime | n=4 P_4=Q_4 self-inverse: n>=4 matched-pair separation claim degenerate at n=4 |
| D9 | minor | spacetime | Piroli–Cirac source record adds nonexistent third author G. Sierra (actual: L. Piroli, J. I. Cirac) |
| D10 | minor | bridge | conventions/manifest caps partitioned_cases wrong list; composition_pair_samples 80 vs 249 actual |
| D11 | minor | bridge | O7 "N=4 T<=2 re-checked" has no complete-spectrum artifact in results.json |
| D12 | minor | both | target claims.tsv ids bare numeric vs manifest prefixes (convention only; 23/23 covered) |

Qualification register Q1–Q8 and open-risk register R1–R7 are stored in
`data/results.json`. Key open risks: general-`N` fiber rigidity; no
geometric-price separator; nonlinear exact depths above `rho`; nonlinear
matched spectra beyond affine coset; metadata-level background sources;
bounded caps never promoted to unbounded statements.

---

## 8. Honest negatives and scope preserved

* Depth without a range budget is trivial (`=1` for every non-identity
  uniform CA tensor); only `D_1`, `D_R`, `W_R`, `W_a`, `X_A` carry content.
* Unconstrained spacetime volume `V_min=N` and peak memory `0` tie for the
  matched non-identity pair (recorded as tie coordinates); the extensive
  separation is in causal area, one-layer radius, range-capped depth and
  communication volume.
* Exact radius-one BFS depths are additive-linear; nonlinear shorter
  presentations above `rho` are not excluded.
* Reversible **permutation-shift** linear subclass has zero gap; the full
  reversible linear class does not (D1).
* No geometric-price separator; no quantum/SR/physics, biological/agency or
  completed-theory claim; all target lanes were read-only.

---

## 9. Reproduction and caps

```bash
python3 -m experiments.round18_ca_bridge_audit.run_all
python3 -m pytest -q tests/test_round18_ca_bridge_audit.py
```

Declared audit caps: `rho` formula `[4,200]` (target cap 38 values in
`[4,60]` rechecked); spectra exhaustive `n=5,7`, sampled small-side `n<=16`;
Gram spots 172; BFS `n in {5,7,8,10,11,13,14,16,17,20,31,32,64}`; unit
semigroup `N=2..13`; fiber census `N=2..7`; frame depth `N=8..13,k=0,1`;
streaming Rule 150 `N=5,7,8,10,11,13`; asymptotic `m=3..7`; repeated
execution `m=3..6`; partitioned `(N,k)=(6,1),(10,1),(12,1),(12,2)`;
Frobenius `(4,1),(6,1),(8,1),(8,2)`; affine coset `N=2..8`.

`manifest.json` records claim count (11), check count, verdict counts,
results SHA-256/bytes and SHA-256 hashes of every owned source plus the test
and all audited target artifacts. Deterministic reruns reproduce
`data/results.json` byte for byte; `data/results.json` contains no
floating-point values (recursive scan).

**Residual risks.** (1) Bounded exact scans certify declared caps only; the
all-`n`/all-`m` target statements were verified against their written proofs
and representative exact certificates, not re-proved in a proof assistant.
(2) The `N=4,T<=2` "no cross-depth matched complete spectrum" subclaim is
inherited and was not recomputed (D11). (3) CVZ functional identification
and Morita/Encinas background references were not independently re-proved or
fetched. (4) The sparse-offset counterexamples (D2) are model-dependent:
under a class-W/window-only reading of R18CAB-03(iv) the target formulas are
exact. (5) The target `results.json` values themselves all matched our
independent recomputation; defects are in prose/claims/edge-case
quantification and in the reversible-linear theorem, not in the finite
certificate arrays.
