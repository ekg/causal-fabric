# Round-17 lane `research_audit` — fresh independent source / proof / novelty audit

Owner `round17-research-audit` · Round 17 · claim prefix `R17RESAUD-` ·
owned paths `experiments/round17_research_audit/`,
`tests/test_round17_research_audit.py` ·
command `python3 -m experiments.round17_research_audit.run_all` ·
tests `python3 -m pytest -q tests/test_round17_research_audit.py` ·
network evidence refresh (only network-touching file)
`python3 -m experiments.round17_research_audit.fetch_primary`.

This lane is a **fresh independent audit** of four sibling Round-17 lanes:
`round17_openai`, `round17_spectral`, `round17_regular` and `round17_realize`.
Sibling lanes are parsed **as committed data only** (`results.json`,
`manifest.json`, `claims.tsv`, `notes.md`); nothing from a sibling lane is
imported. Every algebraic certificate below was recomputed from scratch with
exact arithmetic: `fractions.Fraction`, Python integers, GF(2) bit-masks, the
Gaussian rationals `Q(i)` and the biquadratic ring `Q(sqrt 2, i)` and the
monomial ring `Q[r,u]/(r^2-2, u^2-(d-1))`. There is no floating point, no
randomness, no wall clock and no network access in `core.py`, `run_all.py`, the
committed `results.json` or the tests.

Bounded finite computations certify only the finite statements they cover.
The audit's judgements about unbounded/asymptotic statements rest on the cited
primary theorems (checked against the captured primary text) and never on a
finite scan.

---

## 0. Startup `web_search` and the network-evidence snapshot

`web_search` was verified at startup (before any file edit):

```
CVZ quantum functionals tensor asymptotic spectrum arXiv 1709.07851 Strassen support functional flat tensor
```

It returned provider `openai`, 5 sources (arXiv:1709.07851, three PDF pages, and
arXiv:2601.21553) with response id **`my09eniy5a1akg`**, recorded in
`results.json["web_search_startup"]` and asserted by the tests. The sibling
lanes' self-reported response ids (`my08xx49ha0k8o`, `my08xr0nkbmq4s`,
`my08xuk2ualsf6`) are metadata from other sessions and are **not**
independently verifiable here; they are recorded as self-reported only.

`fetch_primary.py` then performed a fresh, independent fetch on **2026-12-23**
(not reusing sibling downloads) and wrote two committed snapshots:

| snapshot | contents |
|---|---|
| `data/primary_evidence.json` | 26 OpenAI tensor-geometry artifacts (6 PDFs, 17 LaTeX build files, 4 Lean docs, 1 Comparator file, 1 flat-law Lean file) with URL, byte count, SHA-256, whitespace-normalised quote windows, PDF page locations, printed-label counts, absence scans; plus the full 25-file Euclidean `build/` directory diff between `openai/math` and `mathcommunity/oai-math-revised` |
| `data/literature_evidence.json` | the 8 cited arXiv papers: id, authors, version list, per-version dates, comments, HTML byte count and SHA-256, plain-text SHA-256 and 58 theorem/statement quote windows |

`core.py` audits these snapshots **offline**: it checks every one of the 26
hashes against the `openai` lane's committed provenance, the internal
consistency of every quote window (`window_text[phrase_start-window_start : …]`
equals the normalised phrase), every PDF page location, the build-diff facts,
and every arXiv metadata/citation comparison. A re-run of `fetch_primary.py`
re-verifies all of it live; the tests never touch the network.

Result of the offline audit (63 checks, 0 failures):

* **26/26** re-fetched artifacts match the `openai` lane's byte counts and
  SHA-256 (the `locators.tex` build file is legitimately 0 bytes).
* **27** printed Euclidean results (Theorem 1.1 … Theorem 15.1, plus Lemmas
  2.1–2.3, 3.2, 4.2, 4.4, 5.1, 5.4, 7.1, Propositions 3.3, 5.2, 11.2, 14.1,
  Corollaries 3.4, 6.2, Theorems 3.1, 4.1, 4.3, 5.3, 6.1, 9.2, 10.1, 12.1,
  13.1) sit on exactly the pages recorded in the `openai` lane's theorem map;
  §16 is on page 78 of the 87-page revised PDF (86 pages original).
* ATG: Theorem 1.1 p.2, Corollary 1.2 p.3, Theorem 2.1 p.6, Theorem 4.2 p.10,
  Theorem 5.8 p.16 (104 pp., PDF title date December 9, 2026);
  Adelic: printed **Theorem A.1** p.6 (`\technicalsections`,
  `\renewcommand{\thesection}{\Alph{section}}`, `\label{thm:Aprices}`), 218 pp.,
  PDF date December 9, 2026; SimAdelic: Theorem 1.3 p.3, 162 pp., December 14,
  2026; MM 9/4: Theorem 1.1 p.1, Corollaries 1.2/1.3 p.2, Lemma 2.5 p.9,
  Theorem 7.1 p.25, Proposition 8.1 p.30, Theorem 12.1 p.44, 111 pp.
* **58/58** arXiv theorem/statement quotes present and window-consistent; venue
  comments confirm FOCS 2026 (SDW arXiv:2601.21553v2, ALP arXiv:2604.01386v2)
  and CCC 2026 (Alman–Li arXiv:2605.21738v2).

---

## 1. Verdict vocabulary

`confirmed` · `confirmed_with_qualification` · `not_confirmed` · `refuted`.
Initial audit result: **37 confirmed, 6 confirmed-with-qualification, 0 not
confirmed, 0 refuted** (43 ledger rows). After target-lane remediation of the
nine qualifications and the V-62 provenance staleness, the current rerun is
**38 confirmed, 5 confirmed-with-qualification** with all 63 audit checks
passing and zero current citation issues; historical findings remain in the
ledger and qualification register. Novelty taxonomy: `established_literature`,
`independently_reproduced`, `original_reduction`, `original_theorem`,
`conditional`, `open`.

---

## 2. Audit of `round17_openai` (primary-source audit)

### 2.1 Provenance and revision diff

* All 26 provenance hashes/bytes reproduce exactly (V-01 confirmed).
* The Dec-10 community revision of the Euclidean preprint adds exactly one
  paragraph in §1.2 (diversities, Bryant–Tupper 2012/2014/2024/2026 +
  Jozefiak–Shepherd) and two **unnumbered** `remark*` blocks (`prices.tex`
  after eq. (2.1), `ew.tex` before Theorem 5.3). No theorem statement,
  hypothesis or label changes. The new printed labels are exactly
  `Theorem 5.3` and `Proposition 5.2`: counting
  `\b(Theorem|Lemma|Proposition|Corollary|Definition) \d+\.\d+` on the extracted
  PDF text gives **209 → 211** (reproducing the lane's count exactly), and
  `diff -u` gives **26 / 29 / 20** total output lines for `intro.tex` /
  `prices.tex` / `ew.tex` (17 / 20 / 11 added lines), reproducing the lane's
  `diff_line_counts` under the unified-diff convention.
* **Finding (Q-01):** the full 25-file `build/` directory diff shows **5**
  changed files, not 3: `intro.tex`, `prices.tex`, `ew.tex`, **plus
  `references.bib`** (+43 bibliography entries) and **`style.tex`**
  (+author/date/hypersetup, `\newtheorem*{remark*}`). 20 of 25 files are
  byte-identical. The two omitted files are metadata/style only, but the lane's
  wording "exactly three differ … the other 20 build files are
  byte-identical" is arithmetically inconsistent (3 + 20 ≠ 25).

### 2.2 Source statements and the four headline verdicts

Verified directly from the captured primary text:

* **Theorem 1.1 is existential:** "There is a compatible assignment H(T;x) to
  every tensor over k …", and clause (2) says "there is a spectral point F_S".
  No uniqueness is asserted.
* **Theorem 1.2 is an independent existence statement** ("Over every field there
  is a spectral flat of every positive finite dimension"); its proof occupies
  Parts II–III (§7–16).
* **Theorem 5.3 is conditional:** "Suppose R^D embeds isometrically in a
  spectral space. For every nonempty finite set V ⊆ R^D, the price of its
  binary diagonal is δ(V)=W(V)."
* **Theorem 6.1 is conditional:** "Let F be a field over which there is a
  spectral flat in every finite dimension …"; its proof uses a compactness
  subnet ("Compactness of the product of these intervals gives a subnet on
  which…").
* ATG defines `P` as the **pointwise supremum** over all compatible systems,
  compares `Y` and `U` only through cut ranks ("Both tensors have rank d across
  every nontrivial cut"), states `P(U) ≤ log₂(d−1)+3/2·log₂3` and
  `w(Y)=3/2·log₂d`, and says only "The gap therefore tends to infinity with d".
  All 7 occurrences of `25` in ATG are non-threshold (0.25 spacing, "pp. 24--25",
  0.25 constant, picture coordinates); the Euclidean `intro.tex` and `ew.tex`
  contain no `25` at all.

Hence the lane's verdicts are **confirmed**: V-1 (no canonical single source
`P_E` with determined non-diagonal values; conditional existence only),
V-2 (flat law conditional on the unverified Theorem 1.2 and Theorem 4.1),
V-5/claim 08 (`d ≥ 25` as the exact threshold of the *sufficient* ordinary-sum
inequality), and claim 09 (refutation of "d ≥ 25 is the actual first threshold"
— the source texts never state it).

### 2.3 Independent exact mathematics

Recomputed from scratch (all checks pass):

* `U_d`, `D_d`, `Y_d` for `d = 2,3,4,5,25` in `Q[r,u]/(r²−2, u²−(d−1))`:
  one-party Gram matrices are exactly `diag(d−1, 2, …, 2)` at all three parties,
  `‖·‖² = 3(d−1)`, `U_d` and `D_d` have identical normalised spectra
  `{1/3 (×1), 2/(3(d−1)) (×(d−1))}`, flattening ranks are `d` at all six cuts,
  and `L = diag(√(d−1), √2, …, √2)` satisfies `L·L⁻¹ = 1`,
  `D_d = L_A Y_d`, `det(L)² = (d−1)·2^{d−1}` (2, 8, 24, 64, 402653184).
* Profile scan `2 ≤ d ≤ 64`: `B(Y_d) = B(U_d)` **only** at `d = 3`.
* `d = 2` border identity: `(e₁+εe₀)^{⊗3} − e₁^{⊗3} = εU₂ + ε²V₂ + ε³V₃`
  verified coefficientwise (degree-1 support = `{011,101,110}`); two simple
  tensors of value 1 plus the ordinary-sum bound give `H ≤ 3/2`, hence
  `F_S(U₂) ≤ 2` by Lemma 2.1 (`lem:spectral-closure`: a bound valid on a set
  holds on its Zariski closure — verified in `prices.tex`), while the
  contraction `<0|_A U₂ = Δ_{BC}(1)` gives `F_S(U₂) ≥ 1`. Since the flat law
  gives `F_S(Y₂) = 2`, the closure bound meets the target and **strict
  separation is not derived** at `d = 2`.
* `d = 3`: `<0|_A U_3 = Δ_{BC}(2)` and `U_3 = T_{BC}+T_{AC}+T_{AB}` verified
  exactly; the bounds give `F_S(U_3)³ ∈ [4, 108]` (and `[4, 64]` with the
  border-rank-4 bound) against the target `27`: **straddle**, log gap
  `½log₂(27/108) = −1`.
* `g(d) = d³ − 27(d−1)²`: `g(24) = −459`, `g(25) = 73 = 15625 − 15552`,
  `g(d+1) − g(d) = 3d² − 51d + 28 > 0` for `d ≥ 17`; first positive `d = 25`.
* MM 9/4: Proposition 8.1 defines `D_*(a) = Σaᵢ − (Σaᵢ⁻¹)⁻¹`; at `(1,1,1)`
  this gives `3 − 1/3 = 8/3` and the paper's ratio is `6/(8/3) = 9/4`; the
  decoder inequality on p.31 holds with exact slack `(a−b)²/(4(a+b))` (5
  rational pairs). The abstract says `n^{9/4}/2` while Corollary 1.2 says
  `⌈n^{9/4}/2⌉ nonscalar` (INC-5 confirmed); `docs/379` states that the ceiling
  bound "remains unformalized" and `MatrixExponent.lean` has exactly 3 `sorry`.
* Adelic algebra: `soft₁(0, −mλ log p) = log(1+p^{−mλ})` gives binary gap
  `2/(1+p^{−mλ})`, recomputed strictly increasing for `p=2, λ=1, m=1..5`;
  prime-exponent bookkeeping reproduces `c ∈ {2,6,12,360}`.

### 2.4 Source/ledger inconsistencies

INC-1 confirmed (sources ledger `SA12` says the Dec-11 LaTeX labels the main
theorem "Theorem 1.1"; the PDF prints **Theorem A.1** and the LaTeX uses
technical sections A/B/C). INC-2 (edition date Dec 11 vs printed Dec 9), INC-4
(ATG cut-rank only), INC-5 (abstract rounding) confirmed.

**Q-02:** INC-3 is confirmed only with a qualification. `lean/docs/379.md`
contains no occurrence of the word "flat" (verified: 0 hits), but it *does*
state "Over every field, Lean constructs prices for tensors whose indices lie at
sites in Euclidean space of any finite dimension", so the ledger summary
"spectral-flat existence excluded" is imprecise rather than baseless. The
lane's reading (finite-dimensional prices formalized; infinite-dimensional
Hilbert extension unformalized; `JointlyConvexDiagonal` an input hypothesis of
`flatDiagonalLaw_chart`) is accurate.

---

## 3. Audit of `round17_spectral`

### 3.1 Literature checks (arXiv snapshot)

All quoted theorems are present verbatim in the captured full-text HTML:

| citation | verified statement |
|---|---|
| CVZ arXiv:1709.07851v3 | Prop 1.6 (`Q̃ = min_ξ ξ(a)`, `R̃ = max_ξ ξ(a)`), Def 3.15/3.16, Thm 3.19(5) `F_θ(s) ≤ ∏_{S∈B} min{dim V_S, dim V_{S̄}}^{θ(S)}`, Thm 3.30 (`E^θ = E_θ` for `θ ∈ P_s`), Cor 3.31, Def 3.32 quantum simplex, Thm 4.4 (tight `Q̃(Φ) = max_P min_i 2^{H(P_i)}`), Cor 4.5 (`Q̃(f) = min_θ ζ^θ(f)` for tight `f`), Def 4.1 tightness (injective `u_i` with `Σu_i(α_i) = 0`) |
| SDW arXiv:2601.21553v2 (FOCS 2026) | Theorem I.1: "For every tensor t and every θ ∈ Θ, F_θ(t) = ζ^θ(t)" |
| ALP arXiv:2604.01386v2 (FOCS 2026) | Thm 1.1 (`ζ^θ` universal over every field for `θ ∈ Θ_(κ)`), Thm 1.2 HN formula `Σ_u n_u^ρ m_u^{1−ρ}`, Thm 1.5 (matrix-multiplication extraction), Thm 1.6 (`φ(⟨1,n,1⟩)=n ⇒ φ = ζ^θ`), Prop 2.3 (unique `γ(φ)`), Fact 2.5 (`Δ_MM ⊆ [0,1]³`, min `γ₁+γ₂+γ₃ = 2`, max `= ω`), Prop 8.1 (`γ₂=1 ⇒ γ₁+γ₃=1`), Prop 1.9 (higher-mode non-quantum points for `d ≥ 4`), `ζ^θ(⟨E,H,L⟩) = E^ρ H L^{1−ρ}`, `AQ(⟨n,n,n⟩)=n² [Str87 Thm 6.6]` |
| Vrana–Zuiddam arXiv:2611.34664 | Thm 1.3/2.10 (interpolation path `F_t^{f_0}(s) = sup{(f_0(a)^{1−t}f_1(a)^t)^{1/n} : a ≤ s^n}` and `F_t(a) = f_0(a)^{1−t}f_1(a)^t` for `a ∈ A`), Thm 1.9/6.8 (non-crossing upper quantum functionals are spectral points), non-crossing definition |
| Botero et al. arXiv:2604.18283v2 | Thm 3.1 (upper/lower separation for `θ ∈ P_lam \ P_s`, `k ≥ 4`), Thm 3.14 (lower quantum functional is not a spectral point for non-singleton `θ`), Prop 4.2 (`T_lq` sub-semiring), graph tensors lie in `T_lq` |
| Alman–Li arXiv:2605.21738v2 (CCC 2026) | Thm 1.2 "If AR(cw₂) = 3 then ω = 2", Thm 1.3 (improved AR(cw₂)), `cw_q = Σ_{i=1}^q x_0y_iz_i + x_iy_0z_i + x_iy_iz_0`, Table 1 row `q=2`: `γ′₂ = 3.930872` |
| CHL arXiv:2009.11391v1 | Thm 1.1 `R̲(T_{cw,2}^{⊠2}) = 16`, submultiplicativity of rank and border rank |
| vdBCLNWZ arXiv:2503.22633v1 | Thm 1.4 `Δ(U_{n²}) ⊄ Δ(M_n)`, Thm 1.9 (asymptotic restriction does not imply polytope inclusion), `p₄ = (½,½,0,0 | ⅓,⅓,⅓,0 | ¼,¼,¼,¼)`, Prop 2.7 (`S ⊴ T ⇒ Δ(S) ⊆ Δ(T)`) |

### 3.2 Independent exact recomputations

* **Tensor catalogue** (`Δ₂, Δ₃, U₃, A₃, Δ₄, M₂`): dims, `‖·‖²` (2, 3, 6, 6,
  4, 8), one-party Grams (`I, I, 2I, 2I, I, 2I`), balancedness, all six cut
  flattening ranks and flatness (`G² = (tr/r)G`), normalised charpolys
  (`t³−t²+t/3−1/27` for `Δ₃, U₃, A₃`; `t⁴−t³+3t²/8−t/16+1/256` for `Δ₄, M₂`)
  — **0 mismatches** against the sibling's recorded `tensor_catalog`.
* **`Q̃(U₃) = 3` chain** (the one non-self-contained dependency): I verified
  over `Q(i)` that `(M^T)^{⊗3} D_{(1,1,1)} = 2U₃` with
  `M = [[1,0,0],[0,1,i],[0,1,−i]]`, that the `D_{(1,1,1)}` support (the 6
  permutations of `(0,1,2)`) is **tight** (`u₁(x)=u₂(x)=x`, `u₃(x)=x−6` on
  `{1,2,3}`), and therefore CVZ Thm 4.4/Cor 4.5 give `Q̃(D)=max_P min_i 2^{H(P_i)}=3`.
  I also verified that `U₃`'s **standard-basis support is not tight**: the
  6×9 system over `Q` has `a₂ ≡ a₁` identically on its nullspace, so no
  injective maps exist. The 4-term `Q(i)` rank decomposition of `U₃` is exact.
* **γ grid** (denominator 6): 28 points, 18 boundary / 10 interior,
  `γ = (θ₁+θ₃, θ₁+θ₂, θ₂+θ₃)`, `Σγ = 2`, all equivalences
  `γ₁=1 ⟺ θ₂=0`, `γ₂=1 ⟺ θ₃=0`, `γ₃=1 ⟺ θ₁=0` hold; all interior points have
  `γ_i < 1`.
* **Graph tensors**: 4-cycle with `n_e = 2`: dims `(4,4,4,4)`, support 16,
  `‖·‖² = 16`, balanced, all 14 cut ranks equal the sibling's record and the
  formula `r(S) = ∏_{e∈δ(S)} n_e`, all cuts flat. Reconstruction
  `log n_{ij} = (log r({i}) + log r({j}) − log r({i,j}))/2` verified with
  prime-exponent arithmetic on the unit/weighted 4-cycle, `K₄`+diagonal and a
  `K₅` pattern.
* **Non-crossing counts**: `k=3` → 3 bipartitions, 3 pairs, **0** crossing
  pairs, 8 laminar / 0 non-laminar subsets; `k=4` → 7 bipartitions, 21 pairs,
  **3** crossing pairs, 64 laminar / 64 non-laminar subsets.
* **Boundary rigidity**: canonical `(2,2,4)`, `(2,3,6)`, `(3,2,6)`, `(3,3,9)`
  tensors are balanced; the Hadamard `H` has `det H = −16`, `HH^T = H² = 4I`,
  `(I⊗I⊗H)` maps the canonical `(2,2,4)` tensor to a balanced tensor of norm²
  16, and `(I⊗I⊗H/4)` returns the original exactly.
* **Interpolation grid**: for `t ∈ {0, ¼, ⅓, ½, ⅔, ¾, 1}` the exact identities
  `2(1−t)+2t = 2` and `(1−t)+t = 1` hold.
* **Diagonal-pair criterion**: derived independently as an immediate
  consequence of CVZ Prop 1.6 (compactness of the asymptotic spectrum attains
  min/max): a spectral point with `F(T) ≠ d` exists iff `Q̃(T) < d` or
  `R̃(T) > d`. Flattening ranks `M₂: 4`, `Δ₄: 4`, `U₃: 3`, `Δ₃: 3`.
  `2² = 4` and `3000 < 3931 < 4000`.

### 3.3 Findings

* **Q-03 (citation):** `arXiv:2611.34664` is by **Péter Vrana and Jeroen
  Zuiddam** (v1 **25 Nov 2026**). The spectral sources list writes
  "**J. Zuiddam**, … arXiv:2611.34664 (2026-11-02)" — missing first author and
  wrong date. Theorem numbers 1.3/1.9 are nonetheless correct.
* **Q-04 (notation):** in the boundary-rigidity proof the identity is written
  `M₃M₃† = P₃(T)`; for `M₃ : C^{d₃} → C^{d₁}⊗C^{d₂}` the correct identity is
  `M₃†M₃ = P₃` (equivalently `M₃M₃†` on the bipartite space). Since `M₃` is
  square on the boundary chamber (`d₃ = d₁d₂`), `M₃MM₃† = cI ⟺ M₃†M₃ = cI` and
  the conclusion (M₃ is a scalar times a unitary, hence a single LU orbit) is
  unaffected.
* **Q-05 (dependency):** `Q̃(U₃) = 3` is not proved inside the spectral lane; it
  cites the `cw` lane's isomorphism `U₃ ≅ D_{(1,1,1)}` and tightness. Both were
  verified here; the tightness step is essential because `U₃`'s standard
  support is not tight.
* **Q-06 (optional sharpening):** the open interval `R̃(U₃) ∈ [3, 3931/1000)` is
  valid, but Alman–Li Table 1 gives `γ′₂ = 3.930872`, so `[3, 3.930872]` is
  available.
* The JAMS 36(1) 2023 / DOI 10.1090/jams/996 detail for CVZ is not present on
  the arXiv abs-page snapshot used here (not contradicted; recorded as
  unverified external metadata).

No overclaim was found: `ω > 2`, the exact `R̃(U₃)`, the converse implication
`R̃(U₃) > 3 ⇒ ω > 2`, and the quantum-simplex conjecture are all left open and
labelled so in the claims ledger.

---

## 4. Audit of `round17_regular`

* **Definition consistency:** the regular lane's measure pushforward
  `r_t: δ_λ ↦ δ_{λ^{1/t}}` (weights kept) is faithful to the balanced lane's
  `M^∞(T) = closure(∪_t (M^{(t)}(T))^{1/t})` with entrywise root; the
  contractivity/GL-invariance/monotonicity argument re-derives cleanly.
* **Entropy scaling:** recomputed exactly on `(1/25, 4/25, 4/25, 16/25)`:
  `H = (−16/5)log₂2 + 2log₂5`, rooted `H = (−8/5)log₂2 + log₂5 = ½H`
  (exact match with the recorded symbolic strings).
* **Bipartite profiles:** charpolys `x²−x+1/4` (`Δ₂`, non-diagonal rank-2),
  `x²−x+4/25` (`diag(1,2)`), `x²−x` (rank-1 outer), `x³−x²+x/3−1/27` (`Δ₃`)
  recomputed; same rank does not fix `B`, while `M` and `M^∞` depend only on
  rank.
* **Mass-bound separation:** `ε = 1/12`, outer `[1/4, 5/12]`, inner
  `[7/24, 3/8]`, `2(1/3+1/12) = 5/6 < 1`; hence `δ_{1/3} ∉ M^∞(Δ₂)` although
  `δ_{1/3} ∈ M(Δ₃)`.
* **Rooted `t=2` refutation of naive regularisation transfer:** filtering `Δ₄`
  by `diag(1,2,2,0)` gives normalised spectrum `(1/9,4/9,4/9)`; rooting gives
  `μ = (1/9)δ_{1/3} + (8/9)δ_{2/3}`, whose weights are **not** its atoms, so
  `μ ∉ M(Δ₂)` (every measure in `M(Δ₂)` has weights equal to atoms and at most
  two atoms). The counterexample is exact.
* **Group-tensor LU collapse (independently reconstructed):** Fourier unitaries
  over `Q(i)` for `Z₄` and `Z₂×Z₂` and over `Q(sqrt2,i)` for `D₄` and `Q₈`
  (four 1-d characters plus the 2-d irreps) are unitary; `U = U_H†U_G` is
  unitary, is an algebra isomorphism on all 64 products, preserves the
  coefficient-of-identity functional, maps `T_{Z₄}` to `T_{Z₂×Z₂}` on all
  **64** support entries and `T_{D₄}` to `T_{Q₈}` on all **512** entries. The
  Wedderburn + regular-trace proof is valid (`Tr L_z = Σ_ρ d_ρ tr ρ(z) =
  |G|·coeff_e(z)`). This resolves the isospectral lane's D4/Q8 LU status
  affirmatively and is an honest negative for that family.
* **OA/AME(4,4):** rebuilt over `GF(4)`: 16 support entries, distinct phase
  tensors, all 14 labelled cuts flat with ranks `4` (1|3) and `16` (2|2);
  profiles identical; support 16 plus a 2|2 flattening rank 16 force
  `rank = border rank = 16` (matrix rank is lower semicontinuous, so border
  rank ≥ any flattening rank); uniform-θ quantum functional `(4·2+3·4)/7 = 20/7`
  bits.
* **Additive CA / Rule 150 at N=5:** `P = I+S+S⁻¹` on the 5-ring satisfies
  `P³ = I`, `P ≠ I`, `P² ≠ I` (`d(5) = 3`); for all **1022** cuts the
  flattening ranks of the depth-1 and depth-2 tensors coincide (**0
  mismatches**), all cut spectra are flat with rank `2^{λ}` where
  `λ = rank P[J,I^c] + rank P[J^c,I]`, and the distribution is exactly
  `{1:20, 2:90, 3:300, 4:540, 5:72}`. Exhausting all **256** radius-one rules
  at depth 1 yields **no** rule realising `P²`; rule 150 at depth 2 realises
  `P²` on all 32 inputs. The unwrapped-spread argument (`N = 5 > 2(d−T) = 4`)
  is valid: the exponent supports `{−1,0,1}` and `{−2,0,2}` are disjoint mod 5.
* **Honest open status:** general `n ≥ 3` determination of all universal
  spectral points from `M^∞` remains conditional on the quantum-simplex
  equality; the lane says so in `R17REG-05/12` and in notes §8.

---

## 5. Audit of `round17_realize`

* **Axioms parsed as data:** `geoexist` notes contain GP1–GP8 verbatim, the
  transport Theorem 9, the definitions `delta_F(S) = log₂ F(iota_S Δ_S(2))`,
  `G_S(T) = F(iota_S T)`, and padding Proposition 1 (including
  `G_S(Δ_S(q)) = q^{delta_F(S)}`, proved there by the `2^a ≤ q^b ≤ 2^{a+1}`
  squeeze, which I re-derived independently).
* **Pair-restriction power formula:** rank normal form gives mutual local GL
  equivalence, hence `F(iota_S M) = rank(M)^{e_S}`; `E_{ab}(2) ≤ E_{ac}(2)⊗E_{cb}(2)`
  and `Δ_J(2) ≤ E_{ab}(2)⊗E_{bc}(2)` give the triangle inequality and
  `d_{ab}+d_{bc} ≥ 1`. Exact rational samples: for CVZ quantum functionals on
  balanced 3-party tensors `e_{ab} = 1 − θ_c`, perimeter `= 2` exactly, e.g.
  `(1/3,1/3,1/3) → (2/3,2/3,2/3)`, `(1/5,2/5,2/5) → (3/5,3/5,4/5)`,
  `(1/2,1/4,1/4) → (3/4,3/4,1/2)` — all matching the lane's recorded rows
  (`sum_d = 2`).
* **Realisation/GP checks:** GP1 (wire), GP2 (padding/grouping compatibility),
  GP3 (site factorization with `F_J = F` and `F_{ab} = matrix rank`, which is a
  spectral point: additive under block-diagonal direct sum — 16/16 exact
  rank-additivity pairs — multiplicative and monotone), GP4 (normalisation),
  GP5 (multiplicativity/homothety), GP6 (ordinary-sum bound from additivity +
  monotonicity `T+S ≤ T⊕S`) and GP7 (geoexist Theorem 9) hold. GP8 holds iff
  `e₀₁+e₀₂+e₁₂ = 2`, matching the recorded rows (`3/2` ✗, `2` ✓, `3` ✗).
* **Conditional reductions:** `2^ω > 4 ⟺ ω > 2` checked exactly on rationals;
  `Δ₄/M₂` GP1–GP7 separability `⟺ ω > 2` (forward: `F_J(M₂) > 4 = F_J(Δ₄)`
  forces `2^ω > 4`; reverse: a spectral point with `F(M₂) > 4` realises a
  price). `Y₃/U₃`: `R̃(cw₂) = 3 ⇒ ω = 2` (Alman–Li Thm 1.2, one-directional),
  so `ω > 2 ⇒ R̃(U₃) > 3`, refined by the spectral lane to the exact criterion
  `R̃(U₃) > 3`. No converse is claimed, correctly.
* **Corrected CW scope:** `R̃(U₃)` open in `[3, 3.931)` (flattening lower 3;
  Alman–Li Thm 1.3/Table 1 upper; exact rank 4 only gives ≤ 4); CHL Thm 1.1
  `R̲(cw₂^{⊠2}) = 16 = 4²` is an **upper** constraint on the submultiplicative
  border-rank limit and not a lower bound on `R̃`; square border ranks are not
  lower bounds on asymptotic rank. All confirmed against the primary text.
* **Documentation gap (Q-08):** the `realize` sources block omits arXiv version
  dates for 1709.07851 and 2009.11391, records no URL, and expands neither
  `CVZ` nor `CHL`. Theorem numbers and the mathematical content are correct.

---

## 6. Cross-cutting hygiene and manifest audit

* All four sibling manifests: `results_sha256`, `results_bytes` and every
  `source_sha256` entry match the committed files (6 source entries each);
  claims ledgers have the exact 9 columns, allowed status vocabulary, unique
  ids, correct owner (`round17-<lane>`) and round 17.
* **Finding:** the `round17_regular` manifest has no `prefix` key (its prefix
  `R17REG-` appears only in the claim ids) and no `notes`/`notes_file`; optional
  metadata only, no contract impact. The `openai` and `realize` manifests also
  omit `claim_count`/`evidence_type`.
* No `results.json` of the four lanes contains a float value; no sibling
  `core.py`/`run_all.py` imports another Round-17 lane; no RNG/clock usage.
* A heuristic modality scan confirms that every occurrence of the headline
  open/conditional terms (`d ≥ 25`, `ω > 2`, quantum simplex, `M^∞`) has at
  least one caveat window nearby; the scan is heuristic and not decisive.
* **Provenance-staleness finding (V-62):** only the `regular` lane records
  `results.json["provenance_sha256"]` (6 entries). 5 match the current files; 1
  is **stale**: `tools/build_claims.py` was recorded as `ed0810eb…`, but the
  prefix-registration commit `4830f1d` edited that file afterwards (current
  hash `633bad3b…`). Consequence: at this snapshot
  `python3 -m pytest -q tests/test_round17_regular.py::test_results_deterministic_rebuild`
  fails (1 of 72 round-17 tests when the four sibling suites plus this one are
  run); the repair is the regular lane's (regenerate `results.json`), and this
  audit does not modify sibling files. The regular manifest hashes still match
  its committed files.
* **No sibling file was modified** by this lane.

---

## 7. Novelty assessment

| lane | result | classification |
|---|---|---|
| openai | 26-artifact provenance + theorem map | independently reproduced (audit evidence) |
| openai | refutation of "d ≥ 25 is the actual threshold" | original reduction (overclaim refutation) |
| openai | `P_E` non-canonicity, conditional flat law | open / conditional reading |
| spectral | balanced evaluation (Thm 1) | independently reproduced from CVZ 3.19(5)+3.30 (same as balanced-lane claim 01) |
| spectral | rect MM balancedness and `γ(F_θ)` (Thm 2) | established literature (ALP Prop 2.3, Strassen 1988) |
| spectral | support = quantum, edge collapse (Thm 3) | established literature (SDW I.1, ALP 1.1/1.2/1.5) |
| spectral | edge rigidity `γ_i(F)=1` (Thm 4) | original reduction of ALP Prop 8.1 + Cor 8.10 + SDW |
| spectral | diagonal-pair criterion (Thm 5) | original reduction (immediate from CVZ Prop 1.6) |
| spectral | interpolation stability (Thm 6) | original theorem (elementary corollary of Vrana–Zuiddam Thm 1.3) |
| spectral | boundary single LU orbit (Thm 7) | original theorem (elementary; likely quantum-information folklore) |
| spectral | graph-tensor reconstruction, `T_lq` negative (Thm 8) | original reduction (cut-rank formula standard; Botero et al. Prop 4.2) |
| spectral | non-crossing collapse at `k=3` | independently reproduced (Vrana–Zuiddam Thm 1.9, `P_s³=P_lam³=P³`) |
| spectral | conditional quantum-simplex determination | conditional (implication recorded in vdBCLNWZ §1.4) |
| regular | `M^∞` properties, entropy scaling, regularised values | original theorem (elementary; definition from balanced lane) |
| regular | bipartite `M^∞` classification, mass bound | original theorem (elementary exact bound) |
| regular | rooted `t=2` counterexample | original theorem (exact negative) |
| regular | group-tensor LU collapse incl. D4/Q8 | original theorem (Wedderburn + Fourier + regular trace); resolves an open LU status |
| regular | OA/AME(4,4) obstruction | independently reproduced (standard AME construction; exact rank/20/7) |
| regular | additive-CA no-go + Rule-150 N=5 | original reduction (entropy ≤ log rank; finite instance of R17CA-06) |
| regular | `n ≥ 3` determination | open |
| regular | `results.json` provenance staleness (`tools/build_claims.py`) | audit finding (provenance, not mathematics) |
| realize | pair-restriction power formula | independently reproduced (geoexist Prop 1(3) + rank normal form) |
| realize | GP1–GP7 realisation and converse | original theorem (clean equivalence; axioms from geoexist) |
| realize | conditional Δ₄/M₂ ⟺ ω>2 and Y₃/U₃ | conditional |
| realize | corrected CW asymptotic-rank scope | established literature (Alman–Li 1.2/1.3, CHL 1.1) |
| all | universal spectral point / unconditional balanced separator | open |

---

## 8. Qualification register (no promoted claim needs refutation)

**No promoted mathematical claim of the four lanes is refuted.** Nine
qualifications are recorded (`results.json["qualification_register"]`):

| id | lane | item | action |
|---|---|---|---|
| Q-01 | openai | "exactly three build files differ" | 5 of 25 differ (plus `references.bib`, `style.tex`); 20 identical |
| Q-02 | openai | INC-3 against the source ledger | `docs/379` never says "flat" but does claim finite-dimensional Euclidean price construction; ledger wording imprecise, not contradicted |
| Q-03 | spectral | `arXiv:2611.34664` citation | add coauthor Vrana; date 25 Nov 2026 (not 2026-11-02) |
| Q-04 | spectral | boundary-rigidity proof | `M₃†M₃ = P₃` (dagger order); conclusion unaffected |
| Q-05 | spectral | `Q̃(U₃) = 3` | state the `U₃ ≅ D_{(1,1,1)}` isomorphism + tightness; `U₃`'s standard support is not tight |
| Q-06 | spectral/realize | `R̃(U₃)` interval | valid `[3, 3.931)`; sharper `[3, 3.930872]` from Alman–Li Table 1 |
| Q-07 | regular | CVZ citation | "(2021; JAMS 36(1) 2023, 31–79)" mixes a 2021 year with arXiv v3 dated 2018-05-26 |
| Q-08 | realize | sources block | add version dates/URLs and expand CVZ, CHL |
| Q-09 | all | sibling `web_search` response ids | self-reported metadata; only `my09eniy5a1akg` is live-verified here |

---

## 9. Residual risks and limits

1. **Theorem 1.2 and the companion preprint proofs remain unverified.** This
   audit checks statements, pages, labels, displayed algebra and exact
   certificates; it does not verify the ~60-page flat-existence proof, the
   104-page ATG proof, or the 218/162-page adelic proofs. Everything conditional
   on them stays conditional.
2. **Exact certificates are finite.** `d ≤ 64` profile scans, `d ≤ 5` (plus 25)
   tensor certificates, the `θ` grid of denominator 6, `k ≤ 5` graph tensors,
   `N = 5` CA and group order ≤ 8 certify only the stated finite identities.
   The all-`d` arguments (e.g. `B(Y_d)=B(U_d) ⟺ d=3`, graph reconstruction,
   group LU) are symbolic and were re-derived, not merely scanned.
3. **Evidence snapshot is a point in time (2026-12-23).** Preprints can change;
   `fetch_primary.py` re-verifies live (it fails loudly if any phrase or page
   moves). The offline audit cannot detect a later upstream change.
4. **Citation comparisons are keyword-level.** Author surnames, version tags
   and dates are matched by string; an unusual naming variant could be flagged
   spuriously or missed. The nine findings reported here were inspected
   manually.
5. **Novelty judgements are conservative attributions**, not a literature
   search guarantee. In particular the elementary originals (interpolation
   stability, boundary rigidity, group-tensor LU collapse, graph reconstruction)
   may exist as folklore; the attribution table lists the closest primary source
   found.
6. **Heuristic modality scan.** Phrase-window scans can miss rephrased
   overclaims; they complement, and do not replace, the manual reading of the
   four notes files and claims ledgers.
7. **Sibling `web_search` response ids are unverifiable here** (other
   sessions). Only this lane's own id was live-verified.

---

## 10. Reproduction

```bash
# optional live re-verification of the evidence snapshot (network)
python3 -m experiments.round17_research_audit.fetch_primary
# deterministic offline audit
python3 -m experiments.round17_research_audit.run_all
python3 -m pytest -q tests/test_round17_research_audit.py
python3 tools/verify_manifests.py
```

`run_all.py` writes `data/results.json` and `manifest.json` (SHA-256 of
`results.json` and of every owned source file, including the two evidence
snapshots). Deterministic re-runs are byte-identical.

Primary URLs used by `fetch_primary.py` (recorded per artifact in
`data/primary_evidence.json`): `https://raw.githubusercontent.com/openai/math/main/preprints/…`
(Euclidean Nov 24, MM 9/4 Nov 24, ATG Dec 11, Adelic Dec 11, SimAdelic Dec 14
`paper.pdf` and `build/*.tex`), `https://raw.githubusercontent.com/openai/math/main/lean/docs/{107,379,382,385}.md`,
`https://raw.githubusercontent.com/mathcommunity/oai-math-revised/main/preprints/…`,
`https://raw.githubusercontent.com/mathcommunity/oai-math-revised/main/lean/ComparatorChallenges/MatrixExponent.lean`,
`https://raw.githubusercontent.com/mathcommunity/oai-math-revised/main/lean/OAI/LinearAlgebra/SpectralBooks/SpectralFlatLaw.lean`,
`https://mathcommunity.github.io/oai-math-revised/papers/…/paper.pdf`, and
`https://arxiv.org/abs/<id>` / `https://arxiv.org/html/<id>` for the eight
papers.
