# Round-17 Wave-8 independent audit lane (`R17W8AUD-`)

Owner: `round17-wave8-audit` · round 17 · claim prefix `R17W8AUD-` ·
owned paths `experiments/round17_wave8_audit/` and
`tests/test_round17_wave8_audit.py`.

Audited HEAD: **`5a915fd`** (Round 17 Wave-8 integration).
Audited lanes:

* `experiments/round17_ftilde_status` (12 claims, 8 checks, prefix `R17FSTAT-`)
* `experiments/round17_oa_subrank` (14 claims, 13 checks, prefix `R17OASUB-`)

Commands:

```bash
python3 -m experiments.round17_wave8_audit.run_all
python3 -m pytest -q tests/test_round17_wave8_audit.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python `int`, `fractions.Fraction`, GF(2)
ranks, GF(4) support arithmetic, and exact integer powers for entropy
comparisons. No floating point, randomness, wall clock, third-party numerical
library or sibling-lane import is used in this lane. Sibling lanes are opened
only as committed JSON/TSV/manifest/notes/source text for hashes and static
inspection; they are never imported or executed.

**Startup web-search verification.** A `web_search` was executed before any
lane file was written. Main response id: **`my0kinkwdqnoh3`** (provider
OpenAI; 6 queries on CVZ 1709.07851, CVZ_GRAPH 1609.07476, VC17 1603.03964,
VZ26 2611.34664, BCFLN 2604.18283, STR88). `fetch_content` abstract ids:
`my0kobeazucilk`, `my0kob4j3swo96`, `my0kob99vyrcmz`. Raw HTML ids:
`my0kodctdenp5c`, `my0kodbk8vfyz7`, `my0koded0emsns`. PDF-text ids:
`my0kokh6ly2kzw`, `my0kokdq67a0xw`, `my0kp9kgt8v5js`.

---

## 1. Primary sources verified in this audit

| key | exact version / URL | statements independently checked |
|---|---|---|
| CVZ | arXiv:1709.07851v3 (26 May 2018); JAMS 36(1) (2023) 31-79; <https://arxiv.org/abs/1709.07851> | Def 3.3 (`E^θ` via isotypic projectors `P_{V_b}^{λ}`), Def 3.15/3.16 (`E_θ`), Thm 3.19(1)-(5), Thm 3.24 (`E^θ ≥ E_θ`), Thm 3.30 and Cor 3.31 (singleton quantum functionals are universal spectral points), Cor 5.7 (asymptotic slice rank = min singleton quantum functionals), Prop 1.6, Ex 1.4, Remark 1.2 |
| CVZ_GRAPH | arXiv:1609.07476v2 (10 Sep 2019); J. comput. complex. 28 (2019) 57-111; <https://arxiv.org/abs/1609.07476> | Def 1.1.1 (graph tensor, parties = vertices), Ex 1.1.21 Eq (4) (`q(T(G)) ≤ g(G) ≤ f(G) ≤ ω(T(G))`), Thm 1.1.37 (`q_M(T(G)) = q(T(G)) = g(G)`), Question 1.3.2 (`ω(T(G)) = f(G)`) |
| BCFLN | arXiv:2604.18283v2 (18 Sep 2026); A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer; <https://arxiv.org/abs/2604.18283> | Thm 3.1/3.14 (laminar lower non-universal for `θ ∈ P \ P_s`), Def 4.1 (`T_lq^k`), Prop 4.2 (`T_lq` unital sub-semiring), Thm 4.6, Lemma 3.9, Cor 3.10, Lemma 3.11 (`c_ψ < d^{-d} ⇒ Ẽ < log_2 d`), Prop A.1/Eq A.2, App B `Q_γ` with equilibrium `γ ∈ [3/4,1]` |
| VZ26 | arXiv:2611.34664v1 (25 Nov 2026); J. Zuiddam; <https://arxiv.org/abs/2611.34664> | Def 2.2 (`A`-good requires multiplicativity), Lemma 2.5, Thm 2.4, Thm 1.9/6.8 (non-crossing upper quantum functionals are spectral points) |
| VC17 | arXiv:1603.03964v2 (30 Mar 2016); CMP 352(2) (2017) 621-627; <https://arxiv.org/abs/1603.03964> | Thm 1 (asymptotic GHZ distillation rate = minimum bipartite log-rank), as cited via CVZ_GRAPH Thm 1.1.37 |
| STR88 / STR69 | J. Reine Angew. Math. 384 (1988) 102-152; Numer. Math. 13 (1969) 354-356 | Prop 3.3 extension (quoted via BCFLN/VZ26); 7-term rank decomposition `R(M_2) ≤ 7`, `ω ≤ log_2 7 < 3` |
| SDW26, ALP26, BV25, STR91 | arXiv:2601.21553v2, arXiv:2604.01386v2, arXiv:2208.14438, J. Reine Angew. Math. 413 (1991) | **not individually refetched** in this audit; cited secondarily via target/BCFLN; 2026 preprints unrefereed |

**Source-numbering check.** A `web_search` summary asserted that the
graph-tensor min-cut theorem is "Theorem 1.44, not 1.37". Direct inspection of
the arXiv:1609.07476v2 PDF confirms that **Theorem 1.1.37** is
`q_M(T(G)) = q(T(G)) = g(G)` and that **Question 1.3.2** is
`ω(T(G)) = f(G)`; the target lane's citations are correct.

**Author metadata.** BCFLN's fourth author is **Itai Leigh** (`I. Leigh`), not
"S. Leigh" as printed in the `round17_oa_subrank` source metadata (D5).

---

## 2. Analytic conventions confirmed

* `E^θ` (upper quantum functional) for a single bipartition `θ = δ_b` evaluates
  to `log_2` of the flattening rank across `b` (CVZ Def 3.3). Thus for the
  4-party tensors below `E^{δ_{AB|CD}}(S) = E^{δ_{AB|CD}}(Q) = log_2 4 = 2`,
  while `E_θ` (lower, CVZ Def 3.16) is the supremum over local GL of the
  relevant marginal entropy. This is consistent with
  `Δ_1(Q) = 2 - (log_2 13 - 24/13) = 50/13 - log_2 13`.
* `T_lq^k` is the set of tensors where `F_θ = F^θ` for all laminar `θ`
  (BCFLN Def 4.1); it is a unital sub-semiring (Prop 4.2). The target's
  `T_{delta_3}` notation (D7) is not defined in BCFLN but context indicates
  the `θ = δ_{AB|CD}` robust class.
* The BCFLN App B family at `γ = 12/13` gives normalized eigenvalues
  `(1/13, 4/13, 4/13, 4/13)` for `AB|CD`, product `64/13^4`, and
  `E_θ(Q) = log_2 13 - 24/13` exactly (saturation of Prop A.1 in the
  `γ ∈ [3/4,1]` regime).

---

## 3. Independent recomputation — `round17_ftilde_status`

All values in `results.json.ftilde_recomputation` were recomputed from own
constructors in this lane's `core.py`.

* **Envelope checks.** `<r>_4` for `r = 2,3,5` has profile `[r^7]` and is
  all-cuts-flat; `<2>_4 (+) <3>_4 = <5>_4` exactly; `<2>_4 (x) <3>_4` has 6
  support terms, is all-cuts-flat and has profile `[6^7]`.
* **`S_{1/5}`.** Integer representative `|0000>+|1111>+2|0101>+2|1010>`,
  `‖S‖² = 10`, profile `[2,4,2,2,4,2,2]`, not all-cuts-flat. All seven
  canonical cut spectra are Charpoly-certified over `Q` on their small Grams
  (2×2, 4×4, 8×8); mask-3 spectrum `(2/5,2/5,1/10,1/10)`.
  `2^{10H} = 5^{10}/64`, `17/10 < H < 9/5`; Choi `[[1,2],[2,1]]` entrywise
  square has det `-15` and rank 2, powers ranks `2,4,8`; `c_1 = 1/625 < 1/256`.
* **`Q_{12/13}`.** Bell-product representative amplitudes `4,4,3,3,1,1`,
  `‖Q‖² = 52`, profile `[2,4,4,2,4,2,2]`, mask-3 spectrum
  `(4/13,4/13,4/13,1/13)`; all seven spectra Charpoly-certified.
  `2^{13H} = 13^{13}/2^{24}`, `c_Q = 64/13^4 < 1/256` with optimizer
  saturation; `Δ_1(Q) = 50/13 - log_2 13` and
  `13^{13} < 2^{50}`, `13^{65} > 2^{237}`.
* **Diagonal filter.** `diag(1,√2)` on `A,B` transforms mask-3 squared weights
  `[1,4,4,1] → [1,8,8,4]`; `2^{21H_after} = 21^{21}/2^{56}`;
  `H_after = log_2 21 - 8/3 > H_before`; `21^{30} > 2^{131}` and
  `21^{15} < 2^{67}` bracket `17/10 < H_after < 9/5`.
* **Deficit/Pinsker ladders.** `d_n = 4^n`, `c_n = c_1^{n4^{n-1}}`,
  `eps_n = c_n d_n^{d_n} = (256c_1)^{n4^{n-1}}`,
  `g_n = (1-eps_n)^2/(8·16^n)`. Exact Fractions for `n=1,2` match target:
  `eps_1 = 256/625` (S), `16384/28561` (Q), `eps_2 = ·^8`; all `0 < eps_n < 1`
  and `g_n > 0`.
* **Toy semiring.** `w(a,b) = 2^{a+min(a,b)}` on `N[s,t]`:
  `w(s)=2, w(t)=1, w(st)=4`; grid supermultiplicativity and `w ≤ v` for
  `a,b ≤ 3`; `w((s+t)^3) = 45 > 27`; `w((s+t)^n) ≤ 4^n` for `n ≤ 8`;
  one-generator `w_1(s)=2, w_1(s²)=8, w_1(s³)=16`, and
  `F_{w_1}(Σ c_i s^i) = Σ c_i F_{w_1}(s)^i` (linear, hence multiplicative and
  additive).
* **Declared flat pairs (independent profiles).** Using own constructors:
  * `Δ_4/M_2`: profiles `[4,4,4]`, exponent `2` (product `64 = 2^6`);
  * `OA_+/OA_-`: `[4,16,16,4,16,4,4]`, exponent `20/7` (product `2^20`);
  * `T1_m1/T2_m1`: `[8,8,8,2,4,4,4]`, exponent `16/7` (product `2^16`);
  * `T1_m2/T2_m2`: 15 masks, exponent `40/15 = 8/3` (product `2^40`);
  * `twisted`: `[4,4,16,4,16,4,4]`, exponent `18/7` (product `2^18`);
  * `D4/Q8` restated committed profile `[8,8,20,8,8,8,8]`:
    `5242880 = 20·2^18` and `5242880^{1/7} > 2^{18/7}`.
  These confirm the claim-text uniform values and expose D1 in the target
  results.json.

### Discrepancy findings on `ftilde_status`

* **D1 (evidence data).** `round17_ftilde_status/data/results.json`
  `checks.declared_pairs_and_localization.flat_pairs` records:
  `OA_+/OA_-` rank profile `[2,2,2,2,2,2,2]` (product `128`) alongside
  `uniform_value = 2^{20/7}` — internally inconsistent (true profile
  `[4,16,16,4,16,4,4]`, product `2^20`); `Δ_4/M_2` as a 7-entry profile
  `[4^7]` although both are 3-tensors (true `[4,4,4]`); `T1_m1/T2_m1`,
  `T1_m2/T2_m2`, `twisted` profiles `null`; four `flat_pair_checks`
  (`OA_exponent_20_over_7`, `T1_m1_exponent_16_over_7`,
  `T1_m2_exponent_40_over_15_equals_8_over_3`, `twisted_exponent_18_over_7`)
  are tautologies `F(x,y) == F(x,y)`. The claim-text uniform values are
  independently correct, so claims 03/11 conclusions stand.
* **D2 (rate misstatement).** Claim 10 states `g_n/n → 0 double-exponentially`.
  In fact `g_n = (1-eps_n)^2/(8·16^n) ~ 1/(8·16^n)`, so `g_n/n → 0`
  **exponentially**; only `eps_n = (256c_1)^{n4^{n-1}}` decays
  double-exponentially. The Wave-7 lane correctly said "exponentially".
  Exact ladders and the non-decidability conclusion are unaffected.
* **D3 (endpoint overstatement).** Claim 08 says the `S_{1/5}` bracket is
  "strictly inside `(log_2 21 - 8/3, 2)`"; only
  `E_θ(S) ≥ log_2 21 - 8/3` and `E_θ(S) ≤ S_4(1/625) < 2` are proved. The
  bracket is `[log_2 21 - 8/3, 2)`. `notes.md` correctly writes `<=`.
* **D7 (notation).** `T_{delta_3}` is not defined in BCFLN; context is the
  `θ = δ_{AB|CD}` robust class.

---

## 4. Independent recomputation — `round17_oa_subrank`

* **Profiles/flatness/balanced.** `OA_+`, `OA_-` profile
  `[4,16,16,4,16,4,4]`; `T_trivial`, `T_pauli` profile
  `[4,4,16,4,16,4,4]`; all four are all-cuts-flat and balanced (singleton
  Grams `4I_4`, `‖·‖² = 16`, normalized eigenvalues `1/4`).
* **Identities.** `T(G_1)^2 = T_trivial` under pair labels `2a+b`;
  `T_trivial^{⊗2}` has support exactly `{(A,B,A^B,A^B)}` on 16 labels;
  `H_1 H_3 P4 = 4·T(G_1)` entrywise; `T(G_1)` profile `[2,2,4,2,4,2,2]`.
* **Boxes.** Single-copy `<3>_4` for `OA±` (terms `(0,2,2,3),(1,0,1,1),
  (2,1,3,0)`); single-copy `<2>_4` for twisted; `<6>_4` in `T_trivial²`
  (all `+1`) and `T_pauli²` (coefficients `+1,+1,-1,+1,-1,-1`, rescalable on
  leg 4); `<9>_4` Cartesian box in `OA±²`; `<4>_4 ≤ OA` impossible because
  singleton cut ranks 4 force all four local maps invertible, contradicting
  mask-3 rank 16 vs 4 for `<4>_4`.
* **Bounded searches.** Deterministic small-N DFS:
  `N=2 r=2 → 0 sols / 3 nodes`; `N=4 r=2 → 8 / 13`, `r=3 → 0 / 13`;
  `N=8 r=2 → 48 / 57`, `r=3 → 0 / 57`; maxima `m=1,2,3 → 1,2,2`.
  In this session the audit worker also re-executed the four `N=16` searches
  with cap `10^6`: twisted `r=6 → 10752 sols / 247537 nodes`, `r=7 → 0 /
  247537`; OA `r=9 → 3072 / 106695`, `r=10 → 0 / 819722`, all exhaustive and
  matching the target counts exactly. The deterministic runner does not repeat
  those four searches (time bound); it re-checks witnesses and small-N only.
* **Fourier.** `H_4² = 4I`; supports `16 (OA+), 256 (OA-), 16 (T_trivial),
  64 (T_pauli)`; coefficients `16`; `OA-` has `14` on 16 dual points and
  `-2` on 240; `T_pauli` has `+8` on 48 and `-8` on 16; `OA+` and
  `T_trivial` equal `16×` the `(C,D,A,B)`-permuted tensors.
* **Hypergraph profiles.** Exactly 46 profiles; OA and twisted profiles
  absent; `C4` profile `[4,4,16,4,4,4,4]` present once.
* **GF(2) party-variable ranks.** OA: all pairs rank 4 (`n=1`) and 8 (`n=2`);
  twisted: only `CD` drops to 2 (`n=1`) and 4 (`n=2`); dual weight-2 vectors
  0 (OA) and 2 (twisted); weight-3 relation `A^B^C = 0` holds for OA.
* **Tightness/balanced.** OA tightness rank 13/dim 3 with all four party
  projections constant; twisted rank 10/dim 6 with A,B constant; hence no
  injective tight maps in the standard basis.
* **Graph family.** `T1_m = T_2(G_m)` exact for `m=1,2,3`;
  `maxcut = m+2`, `mincut = 1`; `m=1` profile `[8,8,8,2,4,4,4]` equals
  `2^{|δ(S)|}`; `T2_m` profile matches `T1_m` for m=1,2,3; supports
  `16,32,64`.
* **Endpoint arithmetic.** `Q~(T1_m) = 2`; `R~ ∈ [4·2^m, min(2^{ω+m}, 7·2^m)]`;
  `R~(T1_m) > 4·2^m ⇒ ω > 2` (converse open).

### Discrepancy findings on `oa_subrank`

* **D4 (typo).** `notes.md` Section 3.1 line 267 writes `2^ω <= 7 < 3`
  (false inequality); should be `2^ω <= 7 < 8 = 2^3` (`ω < 3`). The same
  document later and `claims.tsv` correctly state `ω ≤ log_2 7 < 3`.
* **D5 (citation).** BCFLN fourth author is **Itai Leigh** (`I. Leigh`),
  written "S. Leigh" in the oa source metadata.
* **D6 (wording).** Claim 08's "separated/mincut-1 support codes": twisted
  quotients only couple `C,D`, leaving `A,B` isolated (overall min-cut 0; the
  coupled block is a single `C-D` edge). The qualitative no-connected-
  high-min-cut conclusion is sound.

---

## 5. Verdict ledger over all 26 target claims

Counts (`results.json.verdict_counts`):

* **replicated: 18**
  (`R17FSTAT-01/02/04/06/07/09/12`, `R17OASUB-01/02/03/04/05/06/07/09/10/13/14`)
* **replicated_with_qualification: 7**
  (`R17FSTAT-03/05/08/11`, `R17OASUB-08/11/12`)
* **partially_refuted: 1** (`R17FSTAT-10`: false "double-exponential" rate in
  an otherwise correct claim)
* **not_established: 0**

No target claim is unsupported on its central mathematical content. The
qualifications/refutations concern evidence-record inconsistencies (D1),
decay-rate language (D2), endpoint strictness (D3), typos/metadata/wording
(D4-D6) and notation (D7).

---

## 6. Which parts of the target lanes this audit did and did not reproduce

**Independently reproduced exactly:** all small profiles/ranks/flatness/
balancedness; S/Q cut spectra on small Grams; entropy integer powers and
brackets; Choi determinant/rank; diagonal filter weights and entropy;
n=1,2 determinant/Pinsker ladders; toy semiring values; declared flat-pair
profiles and uniform exponents; OA/twisted square supports; cluster
equivalence; all box certificates; small-N box searches and maxima; the four
N=16 box searches (session-only); Fourier certificate; 46-profile hypergraph
classification; GF(2) party-variable ranks and dual weight-2 counts;
tightness nullspaces; graph-tensor identity and cut profiles; endpoint
arithmetic.

**Read only as committed data / not re-derived:** D4/Q8 exact LU equivalence
`R17SPEC3-08`; `T_rect` conjugation equality; `Δ_3/U_3` committed interval;
`R~(T2_m)` committed endpoint; `Delta_4/M_2` committed `ω`-link; target
startup response ids (recorded as metadata). No sibling module was imported.

**Not run (deliberate scope/time bound):** no 16×16 Gaussian charpoly was
computed; all selected spectra are on 2×2, 4×4, 8×8 Grams. Analytic/quantifier
audit is manual, not machine-checked.

---

## 7. Bounded novelty verdict

All asymptotic/deterministic statements rely on the cited primary theorems.
This audit's contribution is: independent exact recomputations of the Wave-8
small certificates and bounded box searches, the 26-claim verdict ledger,
discrepancies D1-D7 (including the wrong/missing `flat_pairs` profile records
and the Pinsker decay-rate correction), and explicit scope/open-risk registers.
No priority over CVZ/BCFLN/VZ26/VC17/Strassen/SDW/ALP/BV25 is claimed.

---

## 8. Honest open limits and residual risks

1. `F~_θ` spectrality, multiplicativity and additivity remain open; no proof
   or counterexample is supplied by this audit.
2. Exact `Q~(OA±) ∈ [3,4]`, `Q~(T_trivial/T_pauli) ∈ [√6,4]`,
   `R~(T1_m) ∈ [4·2^m, 2^{ω+m}]`, `ω > 2`, `R~(U_3) > 3`, `Q~(K_4)`,
   `Q~(T_rect)` and D4/Q8 exact rank remain open.
3. Exotic ALP26 spectral points, arbitrary non-coordinate local maps,
   non-standard-basis tightness and non-balanced degenerations are not
   excluded.
4. Finite bounded searches/certificates never promote to unbounded or
   asymptotic theorems; node caps (10^6) were reported not hit.
5. The D1 evidence records in `round17_ftilde_status` should be corrected
   (profiles for OA/T1_m/twisted/Delta_4/M_2 and non-tautological exponent
   checks) before reuse; D2/D3/D4-D7 are wording/rate/notation corrections.
6. Several 2026 primary sources (BCFLN, VZ26) are unrefereed preprints;
   SDW26/ALP26/BV25/STR91 are cited secondarily and were not refetched here.

## 10. Post-audit target remediation (after Wave-8 integration)

Target lanes repaired: ftilde_status declared-pair table now stores the true
profiles/products (Delta4/M2 3-party [4,4,4] product2^6; OA [4,16,16,4,16,4,4]
product2^20; T1_m1 [8,8,8,2,4,4,4]/2^16; T1_m2 15-cut/2^40; twisted
[4,4,16,4,16,4,4]/2^18) with non-tautological checks; rate wording corrected
to exponential g_n/n and double-exponential eps_n; S bracket lower endpoint
non-strict; T_theta notation fixed. oa_subrank fixed the typo
`2^omega<=7<8=2^3`, author `I. Leigh`, and F2 quotient wording (A,B isolated,
overall mincut0, no connected high-mincut conclusion). Target lanes rerun with
0 failures; audit results/manifest refreshed; historical register retained.
