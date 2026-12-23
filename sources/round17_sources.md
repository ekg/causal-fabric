# Round 17 — Source and priority ledger (lane `source`)

Scope: primary/current-source and priority audit for Round 17, *Beyond bipartite information (tensor geometry of intrinsic computational complexity)*, active goal `my00tti9-z7em1j`. Owned files: this ledger, `sources/round17_findings.md`, `sources/round17_claims.tsv`. Read-only on experiments; no experiment manifest/test for this lane. Reused Round-16 entries are cited by their `R16-Sxx` ids and are not recounted.

Snapshot boundary: all network fetches and hash computations were made on **2026-12-23** (UTC; system clock `Wed Dec 23 11:06 UTC 2026`) from the isolated worktree. Tools used: `web_search` (Exa/OpenAI/Exa providers), `fetch_content`, `curl`, arXiv export API, GitHub REST API (`api.github.com`), and `fitz`/`pypdf` text extraction of PDFs. `hexagonmath.org` did not resolve from the worktree (`EAI_AGAIN`); ECCC was not re-fetched. No claim below depends on a theorem's mathematical truth unless explicitly labelled in `sources/round17_claims.tsv`; source-fact rows assert what a fetched document states, with exact location/hypotheses.

## Reading-status labels

- **Direct** — primary text (PDF/LaTeX/HTML/Markdown) fetched, hashed, and relevant theorem statements inspected in the fetched text (not necessarily every proof line of a long paper).
- **Abstract** — abstract plus bibliographic metadata inspected; theorem numbers not verified from full text.
- **Metadata** — bibliographic/DOI/API record only; no abstract or full text inspected.
- **Reported** — cited as a reported result in a primary/secondary source inspected here, without independent inspection of the target document.

## Provenance hashes (fetched primary artefacts, 2026-12-23)

All hashes are SHA-256 of the exact bytes fetched. `unchanged-R16` means the byte hash equals the Round-16 ledger hash (so the file did not change between the two snapshots).

| Artefact | URL fetched | Bytes | SHA-256 |
|---|---|---|---|
| Euclidean revised PDF (community rev. Dec 10; unchanged-R16) | `https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf` | 872377 | `c47ed2b56e4605fb957562dcfc4c1b89aa675f66085d877992b838f65abce239` |
| Euclidean original PDF (Nov 24; unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf` | 861799 | `7800f8d812fefb03a080baf10662fa905cb932aaa3da94c8897eb8477fc385e5` |
| Matrix multiplication `nine fourths` PDF (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf` | 1075142 | `ddde9ab7755596c6f0210c148985f9761f2c291582e4d0a045987ad1766e5a01` |
| Arithmetic tensor geometry PDF (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf` | 1113805 | `532b755b3da3966c6bcca40d8fc0ecbace19c87170c0ee0eb41456185f763a68` |
| Adelic comparison PDF (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/paper.pdf` | 2118817 | `aba24566c27884a0f6a8759927da9ba260f192465ff43f74e4b3d2bd9ab4b7d9` |
| Simultaneous adelic comparison PDF (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf` | 1300293 | `d400b721522aebdc2983d95606d46dbabc8948c830ad9e5718b8d01ff70caa02` |
| `lean/docs/379.md` (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md` | 9679 | `46db2c1905f4687a732cba2eb11f50777fb5b64aefc99b9f5a3b4824cb7e1a8c` |
| `lean/docs/107.md` (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/lean/docs/107.md` | 1972 | `31d88810902fccb13f04d0e60e992cc5e2726d36379d4c4806391b96156ec01d` |
| `lean/docs/382.md` (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/lean/docs/382.md` | 7353 | `261dd4017a88163863643474f11802241f4a58c1850d114142d40609b10ce56a` |
| `lean/docs/385.md` (unchanged-R16) | `https://raw.githubusercontent.com/openai/math/main/lean/docs/385.md` | 1968 | `20a1564b9ba42881dbe85cf2f0122c903132e59c763ddcaea426afc5c3eed29a` |
| Bryant–Tupper 2612.34058v1 PDF | `https://arxiv.org/pdf/2612.34058v1` | 338654 | `3f07c9422b389cfabba20120f7232779a6d01378bc265b70436f29529bd15eed` |
| Bryant–Tupper slides (Otago) | `https://www.maths.otago.ac.nz/~dbryant/EuclideanTensorSlides.pdf` | 948023 | `8f3281306ecce3dbed2d674f699aedd59715562b7734b91afd917200292f1e35` |
| Feng 2612.21913v1 PDF | `https://arxiv.org/pdf/2612.21913v1` | 2444850 | `efc54248830090023930bbb33fc92927fe510fd76ee56b890243058721bf5e4c` |
| Toledo sealed audit HTML (2026-11-25) | `https://carlostoledo.co/omega/` | 322121 | `76ec8237a417369bfb53a80d039f2f8e59185f049ae5456a6dcbf94eab38ae33` |
| Alman–Li 2605.21738v2 PDF (CCC 2026) | `https://arxiv.org/pdf/2605.21738v2` | 754235 | `15827dbb7efdf35d5a5326b4019ac02b807ab75e056edd506c2c028c2f40ea1c` |
| CGLV 1909.04785v2 PDF | `https://arxiv.org/pdf/1909.04785v2` | 390335 | `888000f67cdd0917af08ff2642cc32a072e6b11246b371db35f6fa18772ed684` |
| BFGOWW 1804.04739v2 PDF | `https://arxiv.org/pdf/1804.04739v2` | 980293 | `062f886c212ef4d7a51a6367f781a7b53f73f1a2104326bcc4cc0efb37c107ee` |
| Entanglement polytopes 1208.0365v4 PDF | `https://arxiv.org/pdf/1208.0365v4` | 1889496 | `b3338609af5337f1412b0f1c3ec1bca1231367b76d845dd106c937f88e1eccc3` |
| Sawicki–Walter–Kuś 1207.3849v3 PDF | `https://arxiv.org/pdf/1207.3849v3` | 313805 | `5eb1ef53d243428f8a2597ee0656385df5910111957eba5a589ba1ae05c23c91` |
| CVZ 1709.07851v3 PDF | `https://arxiv.org/pdf/1709.07851v3` | 935202 | `80da2b563058bfc7d478fc0f47a510692192e0381ab546a09f723801342daf5c` |
| CVZ graph tensors 1609.07476v2 PDF | `https://arxiv.org/pdf/1609.07476v2` | 774644 | `3e9111461964fb292b5fb149a13eb7a1761e440082da925dd99a913e434611dc` |
| Yu 1208.1091v2 PDF | `https://arxiv.org/pdf/1208.1091` | 88958 | `eda8d867e91d8fdf2bb53b17636146a6c38b6cb6c4dd4f443119fcb89ff45578` |
| Complete hierarchy 2008.02124 PDF | `https://arxiv.org/pdf/2008.02124` | 609060 | `4b5e42e6aa0b95a64f9d45fe7e2fc2bc00d3a05b6c956db085870b4f210914ef` |
| Generic tomography 1711.10878 PDF | `https://arxiv.org/pdf/1711.10878` | 141360 | `960fcd7adf4235d640599c9f1fe2f15fd0969352ab56483f3ecfe2b1e8842d33` |
| Liu–Zhou 2612.02236v1 PDF (unchanged-R16) | `https://arxiv.org/pdf/2612.02236v1` | 421972 | `5d457747643cb6ca5af4b7873fc8541633f97446f04c07fb7af26248929082b4` |
| Zhou 2611.38525v3 PDF (unchanged-R16) | `https://arxiv.org/pdf/2611.38525v3` | 1394803 | `dbc53915b333e4c2ba8bc45d7ba3105b0a2acdb0eb8974955b04b2f41cc8fe03` |
| Vrana–Zuiddam 2611.34664v1 PDF | `https://arxiv.org/pdf/2611.34664v1` | 781546 | `9ae1e15f878453c91fa54d7f4ca16d34bec4d8831e4dc2613acda173688d5027` |

## Version and correction-status summary

| Work / release | Version read | Identifier / URL | Corrections / status found |
|---|---|---|---|
| OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors* | Original Nov 24 2026; community-revised Dec 10 2026; 87 pp. | mathcommunity revised PDF (hash above); openai/math tree | Unchanged since R16 snapshot. Issue #99 (`mathcommunity/oai-math-revised`) **closed 2026-12-17T20:21:30Z** (`state_reason: completed`); PR #100 merged 2026-12-10T20:20:09Z; courtesy citation-only revision, numbering unchanged (aux labels identical); PR body states a human has not yet checked new wording/set-triangle remark. **No mathematical correction found.** |
| OpenAI, *The matrix multiplication exponent is nine fourths* | Nov 24 2026; 111 pp. | openai/math tree (hash above) | No community notes/contributions on mathcommunity page. Lower bound prose proof: **no independent human check found**; Toledo sealed audit certifies the Lean *formal* claim only; Sun's conflicting M_32 construction undecidable as printed (X1). |
| OpenAI, *Arithmetic tensor geometry* | Dec 11 2026 edition (PDF dated Dec 9); 104 pp. | openai/math tree (hash above) | No community revision; Lean docs 382 exclude general tensor bounds; concurrent derivative Feng 2612.21913v1. |
| OpenAI, *Adelic comparison for tensors and Hodge filtrations* | Dec 11 2026 edition; 218 pp. | openai/math tree (hash above) | Theorem label mismatch persists (Dec-11 LaTeX `Theorem 1.1`/`thm:Aprices`; Dec-14 cites as A.1); Lean 382/385 exclude. |
| OpenAI, *Simultaneous adelic comparison and arithmetic tensor geometry* | Dec 14 2026; 162 pp. | openai/math tree (hash above) | Lean 385 excludes main result; no independent check. |
| OpenAI Lean docs 379/107/382/385 | main, 2026-12-23 (hashes above) | `openai/math/main/lean/docs/` | Unchanged since R16. 379: infinite-dimensional Hilbert extension & spectral flats unformalized; 107/379: pointwise `⌈n^{9/4}/2⌉` bound unformalized; Comparator square/dual/rectangular statements use `sorry`; 382/385 exclude arithmetic/adelic main theorems. |
| Toledo sealed audit of the Lean 9/4 claim | 2026-11-25 (report HTML + Zenodo DOI 10.5281/zenodo.24537370/24537369) | `https://carlostoledo.co/omega/` | **CERTIFIED** formal division-free square exponent claim (Lean 4.34.1/Mathlib d13f23b7, release `openai/math@92b516ef`), 3 kernels, 3 axioms, 3 planted controls refused, clean-room replay; explicitly **not** a human check of mathematics; corrections C-1..C-4 incl. census missed rectangular-with-division theorem; Sun's M_32 construction NEEDS DATA (X1). |
| OpenAI `math` repo history (Dec 2026) | `history.md`, 2026-12-23 | `https://raw.githubusercontent.com/openai/math/main/history.md` | Dec 12/14/19 releases add families 382/383/384/385/386; Oct 7 2026 withdrawals are three algebraic-geometry papers (sign error in *Algebraicity of Weil classes on split abelian eightfolds*), unrelated to tensor geometry; no tensor-geometry erratum/withdrawal found. |
| Bryant–Tupper, *Euclidean Tensor Geometry and Diversity Theory* | arXiv:2612.34058v1 (Dec 21 2026; 19 pp.) | `https://arxiv.org/abs/2612.34058` | Reformulation via spectral diversities; connection "made only implicitly … confirmed only afterwards"; Theorem 5 matrix-multiplication exponent as sup over 3-point spectral semidiversities; §7 reports Korten CAT(0) non-Strassen finite subset; no math error claimed. |
| Korten, *A CAT(0) space with a non-Strassen finite subset* | Hexagon 2612.01475v1 (reported) | `hexagonmath.org/pdf/2612.01475v1` (unreachable here) | **Reported** via Bryant–Tupper 2612.34058 §7 and search snippet; note arXiv ID 2612.01475 resolves to an unrelated robotics benchmark (ID-collision trap). |
| Feng, *Arithmetic Tensor Geometry and the Cost of Sharing Information* | arXiv:2612.21913v1 (Dec 14 2026; 142 pp.) | `https://arxiv.org/abs/2612.21913` | Unrefereed derivative of OpenAI ATG; claims triangle 3/2 bits, memory-retrieval determinant bounds ρ+σ<2, ρ²+σ²<4, heat-equation averaging; no new proof of ATG axioms. |
| Alman–Li, *Asymptotic Rank Speedup Theorems, Revisited* | arXiv:2605.21738v2 (Sep 23 2026); CCC 2026 | LIPIcs vol 383 art. 36; DOI 10.4230/LIPIcs.CCC.2026.36 | Theorem 1.3 `\tilde R(cw_2)<3.931`; `\tilde R(cw_q)<q+2−δ_q`; Theorem 1.4 improvement below `d^{2ω/3}`; Theorem 1.1 ASI; Theorem 1.2 CW90 `\tilde R(cw_2)=3 ⇒ ω=2`. |
| CGLV, *Rank and border rank of Kronecker powers …* | arXiv:1909.04785v2; comput. complex. 31(1) (2022) | DOI 10.1007/s00037-021-00217-y | Theorem 1.2: border rank of `cw_q` square = `(q+2)²` for `q>2`; `15 ≤ border rank(cw_2^{⊠2}) ≤ 16`; cube = `(q+2)³` for `q>4`. Uses **border** rank `\underline R`, not exact rank. |
| Kawabe, *Some concerns on the border rank of Kronecker products …* | arXiv:2507.13126v1 (Jul 17 2025) | `https://arxiv.org/abs/2507.13126` | Comment field: note "remains unfinished and partly inaccurate for m=3 and m≥4"; treats `rank(T_{cw,q})=q+2` loosely (should be border rank); not independent verification of m≥3. |
| CVZ, *Universal points in the asymptotic spectrum of tensors* | arXiv:1709.07851v3; JAMS 36(1) (2023) 31–79 | DOI 10.1090/jams/996 | Direct read: quantum functionals `F_θ(t)=2^{E_θ(t)}`, `E_θ(t)=sup_{g_i∈GL} Σ θ_i H(Tr_i(g·t))`; Theorem 3.30/3.35; Prop 1.6. |
| BFGOWW, *Efficient algorithms for tensor scaling …* | arXiv:1804.04739v2; FOCS 2018 pp. 883–897 | DOI 10.1109/FOCS.2018.00088 | Theorem 1.7/1.13 (tensor scaling to prescribed marginals), Cor 1.8, Thm 1.11 (MPS input), Thm 2.4 ([NM84] highest-weight criterion). |
| Sawicki–Walter–Kuś | arXiv:1207.3849v3; J. Phys. A 46 (2013) 055304 | DOI 10.1088/1751-8113/46/5/055304 | Theorem 1, Corollary 1 (interior Kirwan polytope never determined by reduced spectra; 2 real parameters mod LU), Theorem 2 (W class determined by reduced spectra). |
| Walter–Doran–Gross–Christandl | arXiv:1208.0365v4; Science 340 (2013) 1205–1208 | DOI 10.1126/science.1232957 | Theorem 1/Theorem 2: entanglement polytope = moment polytope of orbit closure = convex hull of weights of nonvanishing covariants. |
| Yu, *Multi-partite W-type state is determined by its single particle reduced density matrices* | arXiv:1208.1091v2 (2012) | `https://arxiv.org/abs/1208.1091` | Theorem 1 + Lemma 2; short complete proof; W-class LU determined by one-body spectra. |
| Bennett–Popescu–Rohrlich–Smolin–Thapliyal | quant-ph/9908073v3 (2000) | `https://arxiv.org/abs/quant-ph/9908073` | States with equal one-party entropies are either LU-equivalent or LOCC-incomparable; 3EPR vs 2GHZ example (p. 10). |
| Dür–Vidal–Cirac | quant-ph/0005115v2; PRA 62, 062314 (2000) | `https://arxiv.org/abs/quant-ph/0005115` | GHZ vs W SLOCC classes for three qubits. |
| BFG | quant-ph/0504208v1; J. Math. Phys. 47, 062106 (2006) | DOI 10.1063/1.2203431 | Local Clifford normal form (singlets + GHZ + local states); Eq. (2) GHZ yield `p = dim(S) − dim(S_loc)`. |
| Rather et al., AME(4,6) | arXiv:2104.05122v2; PRL 128, 080507 (2022) | DOI 10.1103/PhysRevLett.128.080507 | Orthogonal quantum Latin squares of order 6; AME(4,6) exists. |
| Pastawski–Yoshida–Harlow–Preskill | arXiv:1503.06237v2; JHEP 06 (2015) 149 | `https://arxiv.org/abs/1503.06237` | Perfect tensors and holographic QEC (HaPPY). |
| Ludwig–Mussnig, *Valuations on Convex Bodies and Functions* | arXiv:2302.00416 (2023) | `https://arxiv.org/abs/2302.00416` | Theorem 4.2 (McMullen homogeneous decomposition); §5.1 mean-width/intrinsic volume `V_1` integral formula; Goodey–Weil classification of 1-homogeneous valuations (cited there). |
| Zhou, *Asymptotic Spectral Geometry …* | arXiv:2611.38525v3 (Dec 7 2026; 160 pp.) | unchanged-R16 hash | Theorems 1.1–1.6 verified in text; σ_k formulas; complete-graph `q^{k²/4}`; third-order spectrahedron; real-tree equality. |
| Vrana–Zuiddam, *The asymptotic spectrum of tensors is connected* | arXiv:2611.34664v1 (Nov 25 2026) | hash above | Path-connectedness of complex spectrum for k≥3; interpolation method; answers Strassen interval question. |
| Alman–Li references: Coppersmith–Winograd 1990 | J. Symbolic Comput. 9(3) (1990) 251–280 | DOI 10.1016/S0747-7171(08)80013-2 | Metadata + reported statements via CGLV/Alman–Li; laser method; `ω<2.376`. |
| Schönhage 1981 Asymptotic Sum Inequality | SIAM J. Comput. 10(3) (1981) 434–455 | reported via Alman–Li Thm 1.1 / Bläser notes | Metadata/reported; statement verified in Alman–Li Thm 1.1. |
| Zuiddam, *A note on the gap between rank and border rank* | arXiv:1504.05597v2 | `https://arxiv.org/abs/1504.05597` | Exact rank `rank(W^{⊗3})=16`; lower bounds on rank of tensor powers of generalized W-state. |
| Bläser–Christandl–Zuiddam, border support rank `M_2` | arXiv:1705.09652v1 | `https://arxiv.org/abs/1705.09652` | Border support rank 7 over C, support rank 7 any field (prior R16-S34). |

---

## A. OpenAI tensor-geometry ecosystem, formalization, and corrections

### R17-S01. OpenAI — *Euclidean geometry in the asymptotic spectrum of tensors* (revised PDF + original PDF) — **Direct**
- **Version/URLs/hashes:** original Nov 24 2026 (`7800f8d8…`), community-revised Dec 10 2026 (`c47ed2b5…`, 87 pp.); both byte-identical to the Round-16 snapshot. URLs in the provenance table.
- **State at snapshot:** mathcommunity page shows only the Dec 10 diversity contribution; `Notes`: "No other notes yet." No new correction after Dec 10 found.
- **Theorem map (completed in R16-S01, re-verified unchanged):** Theorem 1.1 (Euclidean prices, any field `k` and real Hilbert space `K`); Theorem 1.2 (spectral flats every positive finite dimension over every field; Parts II–III); Theorem 3.1 (exact extension); Theorem 4.3 (complete geodesic spectral space is CAT(0)); Proposition 5.2 (copying common basis label / intersecting submodularity); Theorem 5.3 (mean-width flat law, `R^D` isometrically embedded); Theorem 6.1 (isometry-invariant Hilbert-space prices).
- **Round-17 relevance:** the Euclidean price `P_E` is the spectral point `F_S` of a Euclidean spectral flat; Theorem 1.1(2) provides only an unspecified spectral point for general `T`; closed-form wire/mean-width law holds for diagonals/shared labels and products by additivity.

### R17-S02. mathcommunity issue #99, PR #100; correction status — **Direct**
- **URLs:** `https://api.github.com/repos/mathcommunity/oai-math-revised/issues/99`, `/issues/100`, `/pulls/100`, commit `7711c1056b3f1aa05e00e7ed2db2d25c0c98cf41`.
- **Verified state (2026-12-23):** issue #99 state `closed`, created 2026-12-10T15:31:33Z, **closed 2026-12-17T20:21:30Z**, `state_reason: completed`. PR #100 merged 2026-12-10T20:20:09Z. Changes: §1.2 paragraph citing five diversity references; unnumbered remarks after (2.1) and before Thm 5.3; references; recompiled PDF. "Theorem, section and equation numbering is unchanged (the label numbers in `main.aux` are identical before and after)." The PR body states: "A human has not yet checked the wording of the new paragraph and remarks or the short argument for the set triangle inequality in the Section 2 remark."
- **Attribution content:** Bryant–Tupper identify `δ(S)=H(Δ_S(2))` as a semidiversity; Eq. (2.1) as their 2014 Theorem 4 comparison `diam ≤ δ ≤ δ_St`; mean-width diversity as 2014 §2.1/Prop 7; intersecting submodularity as 2026 work. They also allege Part I could be cleaner in diversity language. **No mathematical correction to a theorem was requested or made.**

### R17-S03. OpenAI `math` repository history and withdrawals — **Direct**
- **URL:** `https://raw.githubusercontent.com/openai/math/main/history.md` (14599 bytes).
- **Read:** releases Dec 19 (family 386), Dec 14 (family 385: Beal, EMW, simultaneous adelic, absolute spectral height), Dec 12 (family 382 Transcendence incl. Arithmetic tensor geometry, Adelic comparison; family 383 abc; family 384 ERH), Dec 4 (family 381), Nov 24 (family 379: Euclidean, paths/trees/grids, Hamiltonian/permanent, Fourier, integer multiplication on tapes, nine fourths, sunflowers), Nov 23 (VP≠VNP).
- **Corrections:** Oct 7 2026 withdrawals: three algebraic-geometry manuscripts (*Algebraicity of Weil classes on split abelian eightfolds* sign error; two dependent papers) plus 14 revised manuscripts (Lipschitz heights/Ashkin–Teller, Kähler MMP/abundance, taming/hypersymplectic, box transport, BSD low Selmer corank) and 13 citation updates. **None of the tensor-geometry preprints (families 379/382/385) was withdrawn or listed as revised.** No erratum to the Euclidean/MM/arithmetic/adelic tensor preprints found in history or mathcommunity snapshots.

### R17-S04. OpenAI — *The matrix multiplication exponent is nine fourths* — **Direct**
- **Version/URL/hash:** Nov 24 2026, 111 pp., `ddde9ab7…` (unchanged since R16).
- **Statements (verified in PDF/LaTeX, R16-S09):** Theorem 1.1 (`thm:square`): over every field `F`, `ω_F = 9/4` in formal arithmetic circuits with add/sub/mul/div by nonzero rational functions and rational-function identity outputs, lower bound `≥ ⌈n^{9/4}/2⌉` multiplication/division gates; Corollary 1.2 (`cor:tight`, geometric border rank `≥ n^{9/4}`, asymptotic rank `= n^{9/4}`); Corollary 1.3 (`cor:rectangular`, `max{ab,bc,ca,(abc)^{3/4}}`); Proposition 8.1 (`prop:tripod`, `D(a) ≥ D_*(a) = Σa_i − (Σ a_i^{-1})^{-1}` with radial-homogeneity equality propagation); Theorem 7.1 (`thm:motion`); Theorem 12.1 (`thm:sync`, assumes `ω_F < 9/4`). Contact `D(1,1,1)=8/3` appears inside the proof of Theorem 7.1 (end of §8), not as a standalone unconditional theorem.
- **Round-17 relevance:** every Round-17 claim using `P_tripod`/`8/3`/`9/4` remains conditional on this unverified lower-bound chain (or on `ω` as a free parameter).

### R17-S05. OpenAI Lean scope documents 379/107/382/385 — **Direct**
- **URLs/hashes:** provenance table (all unchanged since R16).
- **Verified scope text:** docs 379: finite-dimensional Euclidean prices over every field; mean-width law on a finite-dimensional convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices; "The paper's extension to infinite-dimensional real Hilbert spaces remains unformalized." docs 107: division-free square exponent, dual and rectangular exponents; Comparator `MatrixExponent.lean` square/dual/rectangular targets use `sorry` (R16-S04); docs 379: "The paper's lower bound of ⌈n^{9/4}/2⌉ on the number of nonscalar multiplication or division gates at each side length n≥2 remains unformalized." docs 382: "The Comparator statements do not cover the papers' general tensor bounds, adelic comparison of Hodge filtrations, …"; docs 385: "the formalization does not cover the main results of the other three papers." Mathcommunity warning: "Nobody has checked whether the Lean statements say what the paper claims."

### R17-S06. Carlos Toledo — sealed independent audit of OpenAI's Lean 9/4 proof — **Direct**
- **URL:** `https://carlostoledo.co/omega/` (hash `76ec8237…`; final report built 22:36 UTC 2026-11-25; Zenodo DOIs 10.5281/zenodo.24537370 for records, 10.5281/zenodo.24537369 for exported proofs; release pinned at `openai/math@92b516ef8e2abf66c3db7aa31438d3010bc7956f`).
- **Verdict:** **CERTIFIED** (27 of 31 pre-registered/added rows passed; 3 read; 1 open). The formal claim — over every field, the division-free straight-line square exponent is `9/4`, dual exponent `1/2`, stated rectangular formula — is proved in Lean 4.34.1 / Mathlib `d13f23b7` using only `propext`, `Classical.choice`, `Quot.sound`, checked by three kernels (Lean, nanoda at two versions, independently written `con-leche`), replayed on a clean second machine never running the release code; 3 planted controls (9/4→2.24 & 1/2→0.49; theorem re-typed `False`; multiplication cost 2) refused.
- **Explicit non-claims / gaps (G1–G7):** G1 one kernel in the release's own bar (`enable_nanoda: false`); G2 Lean model is division-free whereas paper Thm 1.1 allows division (Phase 5 afterwards proves paper α bounds and `α=1/2` with division, outside verdict); G3 per-`n` headline `⌈n^{9/4}/2⌉` and Cor. 1.2 not in challenge (Phase 4 afterwards proves them from release theorems, clean-room replay; Phase 5 proves Cor. 1.3 all rectangular formats); G4 Lean states `α=1/2` and exact rectangular formula (more than paper's `1/2≤α_F≤2/3`); G5 DeepMind notebook 2026-11-04 (`ω<2.371339`) is stale (C-3: seven outside write-ups, four outside Lean developments incl. code-independent `qit-lmu/omega`); G6 27 patch files, 0 patched packages in the closure of the three theorems (C-1); G7 `formalOmega` as `sInf` needs nonempty/lower-bound proofs (anchors F3 passed).
- **Explicit caveats:** "**No person checks the mathematics here.**" The author notes an OpenAI model (GPT-6.2-astra) sat on the panel; independence is procedural. P1: two blind AI readings of the lower-bound proof found no counterexample and both flag the imported list-distinctness bound as the first place to challenge. **X1 open:** Sun's printed border-rank bound for 32×32 matrices undecidable as printed (reconstruction A: three maps behind its Theorem 1.3(a) not printed, 27/33 checks pass; reconstruction B: tables disagree on 50/128 retained supports).
- **Own corrections C-1..C-4** (incl. C-4: census missed the release's rectangular-with-division theorem).

### R17-S07. Independent upper-bound expositions; lower-bound review status — **Abstract / Reported**
- **arXiv abstracts inspected (2026-12-23; R16-S10):** Lü 2610.18914v1 (characteristic-free shared-leg; `ω≤9/4`); Amanov–van den Berg–Zuiddam 2610.30054v1 (every field; operational barrier); Pass 2610.28627v2 (constructive `O(n^{9/4+γ})`); Doğan–Lysikov–Sakabe–Walter 2611.09716v1 (tensor value); Li 2611.04175v1 / ECCC TR26-298. ECCC report 2026/281 (Shpilka, *Exposition of OpenAI's Matrix Multiplication in Exponent 9/4 (and an explicit algorithm)*) appears in search results as an elementary self-contained **upper-bound** exposition (title/ECCC URL only).
- **Review status:** search results include a 2026-12-03 independent analysis (newruntime.com) stating that the matching lower bound has "a machine-checked proof only for division-free circuits, and no complexity theorist has publicly checked the prose proof"; a 2026-11-28 news summary (pondero.ai) reports the Nov 24 lower bound but gives no expert verification. No referee report, published erratum, or expert line-by-line verification of the lower-bound prose proof was found.
- **Conclusion:** the upper bound `ω≤9/4` (over every field) is independently exposited; the lower bound remains an **unverified preprint claim**, with only its Lean formal corollary machine-certified (R17-S06).

### R17-S08. OpenAI — *Arithmetic tensor geometry* — **Direct (statements); Abstract-level for concurrent derivative**
- **Version/URL/hash:** Dec 11 2026 edition (PDF dated Dec 9), 104 pp., `532b755b…` (unchanged).
- **Statements (R16-S43):** Theorem 1.1: compatible planar spectral functionals with `H(D_I(d))=Δ(I) log d` and two-error estimate `(1−α−β)(P(Y)−P(Z)) ≤ (α+β) diam(S) log D_Y + Δ(S) log 3`; Corollary 1.2: `liminf P(Z_n)/n ≥ w(Y)` and wire-product `≥ n w(Y) − o(n)` under `b_n/q_n → 0` and relative norm error `→ 0`; unit equilateral triangle requires `3n/2 − o(n)` bits. Hypotheses: shared-label `Y`; `Y^{⊗n}=Z_n+G_n+L_n`, `Z_n` sum of `2^{o(n)}` restrictions of wire products on `S`, `Z_n` entries integer multiples of `2^{−b_n}`, `G_n` entries in `2^{q_n}Z`, `‖L_n‖_F/‖Y‖_F^n→0`.
- **Formalization/verification:** Lean docs 382 exclude general tensor bounds; no independent proof check found; no Boolean/GF(2) CA model (R16-S21).

### R17-S09. OpenAI — *Adelic comparison for tensors and Hodge filtrations* and *Simultaneous adelic comparison and arithmetic tensor geometry* — **Direct (statements)**
- **Hashes:** `aba24566…` (Dec 11, 218 pp.) and `d400b721…` (Dec 14, 162 pp.; unchanged).
- **Statements (R16-S44/S45):** Adelic Theorem A.1 (Dec-11 LaTeX labels it `Theorem 1.1`, `thm:Aprices`; Dec-14 cites as A.1): over totally imaginary `K`, single geometric `H` and local distributions `P_v` with `P_v(T) ≤ H(T) + λ log F_v(T)` and `Σ n_v(E P_v(T)−H(T)) ≥ 0`. Simultaneous Theorem 1.3: over `Q`, one `H` and for each prime `p` a Borel law, `P_λ(T;x)=λP_1(T;x/λ)`, `P_λ(T)≤H(T)` on entire support, `Σ_p E[H(T)−P_λ(T)] ≤ λ h_∞(T)`, product formula equality for scalars. Lean 382/385 exclude these main results. **Not independently verified.**

### R17-S10. Bryant–Tupper — *Euclidean Tensor Geometry and Diversity Theory* (arXiv:2612.34058v1) — **Direct**
- **URL/hash:** `https://arxiv.org/abs/2612.34058`, 19 pp., `3f07c942…`.
- **Verified text:** spectral systems `{φ_A},{δ(A)}` (Definition 1); Lemma 1: `δ(A)=log₂ φ(pad_X(Δ_A))` is a semidiversity; Theorem 5 quoted in abstract: matrix-multiplication exponent is the supremum over nontrivial three-point spectral semidiversities of `(δ12+δ23+δ13)/δ123`; §7 future directions: OpenAI Prop 5.2 implies intersecting submodularity of spectral diversity but BT "have not found a direct proof"; necessary and sufficient condition for a diversity to be spectral open; **Korten** gives a CAT(0) space not induced by any spectral diversity. Abstract states the connection with diversity theory "was made only implicitly in the November manuscript and confirmed only afterwards", and lists downstream conjecture claims (VNP≠VP, ERH, abc, Schanuel) as context, not endorsement by the authors.
- **Slides (`8f328130…`):** title "You won't believe the new theory that ChatGPT invented!!"; attribution critique; reported.

### R17-S11. Korten — *A CAT(0) space with a non-Strassen finite subset* (Hexagon 2612.01475v1) — **Reported**
- **Source:** cited in Bryant–Tupper 2612.34058 §7 and in web search result metadata pointing to `https://hexagonmath.org/pdf/2612.01475v1` (page 1 claim: a finite subset of a compact finite-dimensional CAT(0) space whose distance pattern cannot be represented up to scale as log-values of shared-wire tensors at one Strassen spectral point over any field).
- **Access:** `hexagonmath.org` did not resolve from the worktree on 2026-12-23 (`EAI_AGAIN`); not fetched directly.
- **Trap:** `https://arxiv.org/abs/2612.01475` resolves to an unrelated robotics benchmark (*PersonaRobotBench*). Do not cite the arXiv ID for Korten.

### R17-S12. Feng — *Arithmetic Tensor Geometry and the Cost of Sharing Information* (arXiv:2612.21913v1) — **Abstract**
- **URL/hash:** `https://arxiv.org/abs/2612.21913`, 142 pp., 27 figures, 21 tables, `efc54248…`, Dec 14 2026, primary stat.AP, AI/independent derivative.
- **Abstract claims:** triangle shared-bit cost approaches half perimeter `3/2` per bit; memory retrieval with two fixed input pairings: determinant argument gives best relative error → 1 when width exponents `ρ+σ<2`, extended by tensor powers to `ρ²+σ²<4`; averaging over paths leads to heat equation; gap above tangent to price curve proportional to excess log-loss. These are **unrefereed consequences/exercises** built on OpenAI ATG, not independent verification of the ATG axioms.

### R17-S13. Post-publication community notes and activity snapshot — **Direct**
- **URL:** `https://mathcommunity.github.io/oai-math-revised/activity/` (fetched 2026-12-23) and GitHub issue list.
- **Findings:** Activity Page filtered for tensor geometry shows only the Euclidean Dec 10 diversity contribution. Among 100 recent issues, only #99/#100 (Euclidean diversity) and #138 (closed 2026-12-21) concern family 379/382 tensor papers: #138 adds a **CC0 expository/open-problem note** ("semiring and presheaf dictionary follow-up note for EGT and ATG", `github.com/leonaci/tensor-spectrum-semiring-notes`, Viro/Maslov dequantized semirings, Fritz Vergleichsstellensätze, presheaf descent of compact Hausdorff character fibers, four open questions, AI-assisted) under Follow-up works, not changing the papers. #128 (closed 2026-12-21) is a revised precedence note about **family 384** (ERH) that explicitly withdraws its four originally proposed correspondences; not a tensor-geometry mathematical correction. No note on MM/Arithmetic/Adelic/Simultaneous mathcommunity pages.

---

## B. Asymptotic spectrum, support functionals, CVZ quantum functionals, and the 2026 frontier

### R17-S14. Strassen asymptotic spectrum and support functionals — **Metadata / Reported (via CVZ/WZ)**
- Strassen 1986 FOCS (`10.1109/SFCS.1986.52`), 1987 Crelle 375/376 (`10.1515/crll.1987.375-376.406`), 1988 Crelle 384 (`10.1515/crll.1988.384.102`), 1991 Crelle 413 (`10.1515/crll.1991.413.127`, *Degeneration and complexity of bilinear maps: some asymptotic spectra*, pp. 127–180). Full texts paywalled; statements via CVZ 1709.07851v3 §1–2 and Wigderson–Zuiddam survey (R16-S29): spectral points = restriction-monotone, direct-sum-additive, tensor-multiplicative, normalized on diagonal tensors; support functionals `ζ^θ` are spectral points for **oblique** tensors only (a strict subfamily of all tensors).

### R17-S15. Christandl–Vrana–Zuiddam — *Universal points in the asymptotic spectrum of tensors* — **Direct**
- **Version/URL/hash:** arXiv:1709.07851v3; JAMS 36(1) (2023) 31–79, DOI 10.1090/jams/996; PDF `80da2b56…`.
- **Verified definitions/theorems:** Theorem 1.1 (Strassen spectral theorem: asymptotic spectrum `Δ(X)` characterizing asymptotic restriction); Proposition 1.6 (`Q̃(a)=min_Δ φ(a)`, `R̃(a)=max_Δ φ(a)`). **Quantum functionals:** `F_θ(t)=2^{E_θ(t)}` with `E_θ(t)=sup_{g_i∈GL(C^{n_i})} Σ_i θ_i H(Tr_i((g_1,…,g_k)·t))`, `θ∈Θ` simplex, `H` von Neumann entropy (verified in §3). **Theorem 3.30:** for rational `θ`, `E_θ(t)=max{Σ θ_i H(r_i) : (r_1,…,r_k)∈Δ_t}` where `Δ_t` is the entanglement/moment polytope. **Theorem 3.35:** `lim_n (1/n) ρ_θ(t^{⊗n}) = E_θ(t)` (regularized upper support functional = upper quantum functional). Quantum functionals characterize asymptotic slice rank for complex tensors (abstract).
- **Round-17 relevance:** `E_θ` is a supremum over **all local invertible filters** `g_i∈GL`; it is determined by the moment polytope `Δ_t` (GL orbit closure), not by the single point `B(t)`.

### R17-S16. Christandl–Vrana–Zuiddam — *Asymptotic tensor rank of graph tensors: beyond matrix multiplication* — **Direct (abstract/PDF header)**
- **Version/URL/hash:** arXiv:1609.07476v2; Computational Complexity 28(1) (2019) 57–111, DOI 10.1007/s00037-018-0172-8; PDF `3e911146…`.
- **Statements:** complete-graph `k`-vertex graph tensor asymptotic rank exponent per edge ≤0.77 for `k≥4`, beating matrix multiplication (`k=3`, ~0.79); 0.772943 per-edge bound and Question 1.3.1 (R16-S29); graph tensors are the natural weighted-graph family resumed by Zhou 2611.38525 and Alman–Li.

### R17-S17. Vrana–Zuiddam — *The asymptotic spectrum of tensors is connected* — **Direct (abstract)**
- **URL/hash:** arXiv:2611.34664v1, `9ae1e15f…`.
- **Claims:** path-connectedness of the asymptotic spectrum of complex tensors of every fixed order `k≥3`; every spectral point connected by a path to every one-leg-vs-rest flattening rank; asymptotic spectrum evaluated at a fixed tensor is a closed interval (answering Strassen); interpolation method for decomposable Strassen semirings (method of types, cover property); applications to rectangular/polynomial multiplication/non-crossing quantum functionals.

### R17-S18. Zhou — *Asymptotic Spectral Geometry and the Complexity of Tensors* — **Direct (abstract + Theorems 1.1–1.6 extracted)**
- **URL/hash:** arXiv:2611.38525v3 (160 pp.), `dbc53915…`.
- **Verified statements:** Theorem 1.1 `n ≤ C̃_F(T) ≤ R̃_F(T) ≤ C̃_F(T)^{⌊k/2⌋}` for concise `T`, strengthening for even `k`; Theorem 1.2 (metric and spectral set-weight constraints: pseudometric `P(φ)` on `[k]`, monotone intersecting-submodular `h_φ`); Theorem 1.3 (exact extension and network elimination: `β_φ(U)=min d_φ`; graph weights minimized over points in `X_φ`); Theorem 1.4 (geometric median vs fractional matching optima `F_φ, F_φ^{GT}`, equality for all budgets iff `X_φ` is a real tree); Theorem 1.5 (spectral point construction/topology); Theorem 1.6 (third-order edge-weight region is compact spectrahedron `{P∈S³ : P_ii=0, J−2P⪰0, ΣP_ij≥2}` independent of field). Abstract: `σ_{2m}=σ_{2m}^{GT}=m`; `m+1/(8(2m−1))=σ_{2m+1}^{GT} < m²/√(m²−1/4) ≤ σ_{2m+1} ≤ m+O(m^{-1/3})`; complete-graph `q^{k²/4}` refuting maximum-cut equality for odd `k`; `Ω(√k)≤γ_k^{GT}≤γ_k≤O(k/√log₂k)`; VP≠VNP and ETH refutation claimed. Unrefereed, AI-assisted, builds on OpenAI preprints.

### R17-S19. Alman–Li — *Asymptotic Rank Speedup Theorems, Revisited* (CCC 2026) — **Direct**
- **Version/URL/hash:** arXiv:2605.21738v2 (v1 May 20 2026; v2 Sep 23 2026), 43 pp.; LIPIcs CCC 2026 vol. 383 art. 36, DOI 10.4230/LIPIcs.CCC.2026.36; PDF `15827dbb…`.
- **Verified theorem statements:** Theorem 1.1 (Asymptotic Sum Inequality [Sch81]): if `\underline R(⊕_{i=1}^ℓ ⟨n_i,m_i,p_i⟩) ≤ r` and nontrivial, `τ` unique solution `Σ (n_im_ip_i)^τ = r`, then `ω ≤ 3τ`. Theorem 1.2 ([CW90, §11]): if `\tilde R(cw_2)=3` then `ω=2`. Theorem 1.3: `\tilde R(cw_2) < 3.931`; ∀`q≥2` ∃`δ_q>0` with `\tilde R(cw_q) < q+2−δ_q` (table for `2≤q≤10`). Theorem 1.4: ∀`d≥3` any `d×d×d` `T` satisfies `\tilde R(T) ≤ sqrt(d^{4ω/3} − ⌊d/3⌋(2^{ω/3}−1)d^{2ω/3}) < d^{2ω/3}`. Corollary 4.1: any `3×3×3` `T` has `\tilde R(T) ≤ 3 + 2ω/3 < 4.7297`. Also Theorem 7.3 (general direct-sum identity), and the remark that `\tilde R(cw_q) ≥ q+1` from dimensions and `≤ q+2` from [CW90].
- **Notation:** the paper consistently writes `\tilde R` for asymptotic rank and `\underline R` for border rank; `cw_q = Σ_{i=1}^q x_0y_iz_i+x_iy_0z_i+x_iy_iz_0 ∈ (k^{q+1})^{⊗3}` (q≥2 in Alman–Li).

### R17-S20. Conner–Gesmundo–Landsberg–Ventura — *Rank and border rank of Kronecker powers of tensors and Strassen's laser method* — **Direct**
- **Version/URL/hash:** arXiv:1909.04785v2; computational complexity 31(1) (2022), DOI 10.1007/s00037-021-00217-y; PDF `888000f6…`.
- **Verified statements:** Theorem 1.1 (Coppersmith–Winograd [CW90]): for all `k,q`, `ω ≤ log_q((4/27)(\underline R(T_{cw,q}^{⊠k}))^{3/k})`; `\underline R(T_{cw,q}) = q+2`, "which is one more than minimal" (i.e., border rank, not exact rank; the formula is used for `q≥2`; `q=1` is the W tensor with border rank 2). Theorem 1.2: for all `q>2`, `\underline R(T_{cw,q}^{⊠2})=(q+2)²`; moreover `15 ≤ \underline R(T_{cw,2}^{⊠2}) ≤ 16`; for all `q>4`, `\underline R(T_{cw,q}^{⊠3})=(q+2)³`; for `q=3,4`, `\underline R(T_{cw,q}^{⊠3}) ≥ (q+2)²(q+1)`; for `q=2`, `\underline R(T_{cw,2}^{⊠3}) ≥ 15·3`; general-`N` lower bounds. Conclusion: square/cube of little `cw` cannot improve `ω` for those `q`.
- **Caution:** extract text of some PDFs drops the underline; the HTML confirms `\underline{\mathbf{R}}` = border rank. Do not attribute `rank(T_{cw,q})=q+2` to CGLV.

### R17-S21. Kawabe — *Some concerns on the border rank of Kronecker products of the Coppersmith–Winograd tensor* — **Direct (abstract + metadata)**
- **URL/hash:** arXiv:2507.13126v1 (Jul 17 2025), 11 KB, math.AG.
- **Verified content:** abstract claims a detailed proof of CGLV's `(q+2)²` square bound and sketches extension to cube (`(q+2)^m`, `m≥4`, conjectural); **Comments:** "Although the note remains unfinished and partly inaccurate for m=3 and m≥4, it is being released for the seminar presentation." The note also states "rank(T_{cw,q}) = q+2" where CGLV's theorem is border rank. Treat as an **unfinished caveated note**, not independent verification.

### R17-S22. Liu–Zhou — *Exponential lower bounds on exact stabilizer rank of magic states* — **Direct (abstract/PDF hash)**
- **URL/hash:** arXiv:2612.02236v1 (Dec 1 2026), `5d457747…` (unchanged since R16).
- **Claims:** for `|T⟩=(|0⟩+e^{iπ/4}|1⟩)/√2`, exact stabilizer rank of `|T⟩^{⊗n}` ≥ `2^{n/384}` for every `n≥1`; improved to `2^{0.0656n}>2^{n/16}` for products of pure non-stabilizer states, using tripartite BFG normal form + compatible spectral points from OpenAI Euclidean preprint + semidirect sums/rectangular exponents from OpenAI MM preprints. Unrefereed; conditional on the OpenAI preprint chain.

### R17-S23. Conner–Huang–Landsberg — *Bad and Good News for Strassen's Laser Method* — **Abstract / Reported**
- **URL:** arXiv:2009.11391v2 (published 2022). Abstract: the Kronecker square of the small `q=2` CW tensor equals the `3×3` permanent; they prove `\underline R(T_{cw,2}^{⊠2}) = 16` (Theorem 1.1 in the PDF snippet seen in search), a negative result for the laser method (strict submultiplicativity of `Perm_3`). **Reported**; consistent with CGLV's `15≤·≤16`, sharpening the upper bound to 16.

### R17-S24. Coppersmith–Winograd 1990; Schönhage 1981 — **Metadata / Reported**
- **Coppersmith–Winograd**, *Matrix multiplication via arithmetic progressions*, J. Symbolic Comput. 9(3) (1990) 251–280, DOI `10.1016/S0747-7171(08)80013-2`: little CW tensor definition, `\underline R(T_{cw,q})=q+2`, laser method, `ω<2.376`. **Schönhage 1981** Asymptotic Sum Inequality (`ω≤3τ`), statement verified in Alman–Li Theorem 1.1 and Bläser notes (Theorem 3.1). Search summaries report Coppersmith–Winograd proved the inequality strict (`ω<3τ`) in the nontrivial regime; full primary text not fetched (reported).

---

## C. Entanglement polytopes, GIT/Kempf–Ness, moment polytopes, quantum marginals

### R17-S25. Walter–Doran–Gross–Christandl — *Entanglement Polytopes* — **Direct**
- **Version/URL/hash:** arXiv:1208.0365v4; Science 340(6137) (2013) 1205–1208, DOI 10.1126/science.1232957; PDF `b3338609…`.
- **Verified statements:** **Theorem 1:** entanglement polytope of class `C=G·ρ` equals `Δ_C = {(1/n)(μ⃗^{(1)},…,μ⃗^{(N)}) : ∃ covariant of degree n and weights μ⃗^{(k)} non-zero at ρ}`; equals moment polytope of `G`-orbit closure `C`. **Theorem 2:** `Δ_C = conv{(1/n_j)(μ⃗^{(1)}_j,…,μ⃗^{(N)}_j) : P_j(ρ)≠0}` over a generating set of covariants; compact convex polytope; finite algorithmic computation via invariant theory.
- **Round-17 relevance:** `Δ_C` is the projection of the GL-orbit closure onto one-body spectra; it is a **class invariant** (constant on SLOCC/GL orbit), unlike `B(T)`.

### R17-S26. Sawicki–Walter–Kuś — *When is a pure state of three qubits determined by its single-particle reduced density matrices?* — **Direct**
- **Version/URL/hash:** arXiv:1207.3849v3; J. Phys. A: Math. Theor. 46 (2013) 055304, DOI 10.1088/1751-8113/46/5/055304; PDF `5eb1ef53…`.
- **Verified statements:** **Theorem 1:** for `α` in the interior of the Kirwan polytope there exists `x∈M_max` with `α=μ(x)`; `μ^{−1}(α)∩M_max` is 5-dimensional with 3-dimensional `T`-orbits; `Ψ^{−1}(α)∩M_max` is 11-dimensional with 9-dimensional `K`-orbits; symplectic quotient `M_α` has dimension 2. **Corollary 1:** `K`-orbits whose momentum map image lies in the interior cannot be separated by the momentum map: a pure three-qubit state with non-degenerate spectrum satisfying strict polygon inequalities is never determined up to local unitaries by its reduced spectra. **Theorem 2:** the momentum map separates all `K`-orbits inside the `W` SLOCC class (W-type states up to LU uniquely determined by reduced spectra).
- **Round-17 relevance:** already for three qubits the one-body spectra (= complete labeled bipartition spectra for pure three-party states) have a 2-real-parameter `LU`-fiber in the interior; only boundary/Kirwan or non-GHZ (W-class) cases are rigid.

### R17-S27. Yu — *Multi-partite W-type state is determined by its single particle reduced density matrices* — **Direct**
- **URL/hash:** arXiv:1208.1091v2 (2012), 88 KB, `eda8d867…`.
- **Verified statements:** **Theorem 1:** if two `W`-type `n`-partite states have single-particle reduced density matrices with the same spectra then they are LU-equivalent; **Lemma 2** (positive solutions of `a_k Σ_{j≠k}a_j = b_k Σ_{j≠k}b_j` coincide for `n≥3`). Short complete proof.

### R17-S28. Bürgisser–Franks–Garg–Oliveira–Walter–Wigderson — *Efficient algorithms for tensor scaling, quantum marginals and moment polytopes* — **Direct**
- **Version/URL/hash:** arXiv:1804.04739v2 (Apr 17 2018); FOCS 2018 pp. 883–897, DOI 10.1109/FOCS.2018.00088; PDF `062f886c…`.
- **Verified statements:** **Theorem 1.7** (randomized `poly(N,1/ε)` algorithm, Gaussian-integer tensors, either correctly identifies `p∉Δ(X)` or outputs scaling); **Theorem 1.13** (tensor scaling analysis); **Corollary 1.8** (weak membership oracle for moment polytopes); **Theorem 1.11** (informal MPS/tensor-train input variant); **Theorem 2.4 ([NM84])**: `p∈Δ(X)` iff some `k>0` with `λ=kp` integral and a highest-weight vector `P` of weight `λ*` nonvanishing at some `g·X`. Moment polytope `Δ(X)` = closure of marginals of the `G=∏SL` orbit; applications include entanglement polytopes and the one-body quantum marginal problem; `N = 2n_0n_1⋯n_d b + 2(p_1+⋯+p_d)b`.
- **Round-17 relevance:** the one-body marginal projection of the locally filtered region `M(T)` is exactly `Δ(T)`; balanced representatives (`ρ_i=I/d_i`) are the moment-map-zero orbit representatives governed by Kempf–Ness/GIT.

### R17-S29. Klyachko — *Quantum marginal problem and N-representability* — **Direct (abstract + Theorem 3.4.1 excerpt)**
- **URL/DOI:** arXiv:quant-ph/0511102 (2005); J. Phys.: Conf. Ser. 36 (2006) 72, DOI 10.1088/1742-6596/36/1/014.
- **Claim:** general solution of the quantum marginal problem via geometric invariant theory (Klyachko 2004); **Theorem 3.4.1:** for the two-component `m×n` system all constraints on spectra `λ^{AB},λ^A,λ^B` are linear inequalities `Σ_i a_i λ^A_{u(i)} + Σ_j b_j λ^B_{ν(j)} ≤ Σ_k (a+b)↓_k λ^{AB}_{w(k)}` subject to a topological condition.

### R17-S30. Complete hierarchy and generic tomography — **Abstract**
- **2008.02124** (hash `4b5e42e6…`): Xiao-Dong Yu, Timo Simnacher, Nikolai Wyderka, H. Chau Nguyen, Otfried Gühne, *A complete hierarchy for the pure state marginal problem in quantum mechanics* — infinite SDP hierarchy, necessary and sufficient, no finite level suffices in general (abstract/search summary).
- **1711.10878** (hash `960fcd7a…`): Shilin Huang, Jianxin Chen, Youning Li, Bei Zeng, *Quantum State Tomography for Generic Pure States* — generic pure states determined by certain two-body/larger marginals; two-body marginals not a universal guarantee for all `N`.

### R17-S31. Equal-entropy LOCC incomparability; 3EPR vs 2GHZ; GHZ vs W — **Direct (abstract + reported p. 10)**
- **Bennett–Popescu–Rohrlich–Smolin–Thapliyal**, *Exact and Asymptotic Measures of Multipartite Pure State Entanglement*, arXiv:quant-ph/9908073v3 (2000): states whose one-party entropies agree are either LU-equivalent or LOCC-incomparable; the paper's p. 10 discusses 3EPR vs 2GHZ as LOCC-incomparable with equal bipartite entropy.
- **Dür–Vidal–Cirac**, *Three qubits can be entangled in two inequivalent ways*, arXiv:quant-ph/0005115v2, PRA 62, 062314 (2000): GHZ and W are the two SLOCC classes.
- **Elementary exact check (this lane):** with party dimension 4, `3EPR = Bell_{12}⊗Bell_{23}⊗Bell_{31}` and `2GHZ = GHZ_{123}⊗GHZ_{123}` have identical complete labeled bipartition spectra: every nontrivial cut (`|A|=1` or `2`) has flat squared spectrum `(1/4,1/4,1/4,1/4)` (rank 4). Both are `AME(3,4)`: every single-party marginal is `I_4/4`. They are not LU/SLOCC-equivalent (R17-S31) and are LOCC-incomparable; hence `B(3EPR)=B(2GHZ)` while the two are GL-inequivalent balanced representatives.

---

## D. AME, Latin/orthogonal-array/design tensors, perfect tensors

### R17-S32. AME and combinatorial designs — **Abstract / Reported**
- **Goyeneche–Alsina–Latorre–Riera–Życzkowski**, arXiv:1506.08857v1, PRA 92, 032316 (2015): AME states, combinatorial designs and multi-unitary matrices.
- **Bernal Serrano**, arXiv:1807.00218 (2019), *On the Existence of Absolutely Maximally Entangled States of Minimal Support II*, Theorem 4: an `AME(n,d)` state of minimal support exists iff there are `⌈n/2⌉` mutually orthogonal Latin `⌊n/2⌋`-hypercubes of order `d` (reported via search snippet).
- **Goyeneche–Raissi–Di Martino–et al.**, arXiv:1708.05946 (2017): `AME(4,d)` exists for any `d≠2,6`; `AME(4,6)` the lowest open case at that time.
- **Rather–Burchardt–Bruzda–Rajchel-Mieldzioć–Lakshminarayan–Życzkowski**, arXiv:2104.05122v2, PRL 128, 080507 (2022), DOI 10.1103/PhysRevLett.128.080507: orthogonal quantum Latin squares of size 6 construct `AME(4,6)` (classically impossible 36 officers).
- **Rather–Ramadas–Kodiyalam–Lakshminarayan**, arXiv:2212.06737v2, PRA 108, 032412 (2023): AME equivalence and infinite quantum solutions to 36 officers.
- **Ramadas–Lakshminarayan**, arXiv:2411.04096v1 (2024): LU equivalence of AME states constructed from orthogonal arrays; search snippet reports `AME(6,2)` and `AME(4,3)` each have a single LU class (also 2025 J. Phys. A article reporting four-qubit critical states). **Reported**.
- **Round-17 relevance:** every `AME(N,d)` for fixed `(N,d)` has the same flat complete labeled bipartition spectra (`1/d^{N/2}` on the relevant cuts); any two LU- or GL-inequivalent AME states of the same format are an isospectral family. Whether nontrivial GL-inequivalent AME families exist for fixed `(N,d)` is not settled by audited sources (the `AME(4,3)`/`AME(6,2)` uniqueness reports and continuous/classified deformations need separate checking).

### R17-S33. Pastawski–Yoshida–Harlow–Preskill — *Holographic quantum error-correcting codes* — **Direct (abstract)**
- **URL/version:** arXiv:1503.06237v2; JHEP 06 (2015) 149.
- **Relevance:** "perfect tensors" (e.g. 6-leg AME(6,2)) and tensor-network holographic codes (HaPPY); cut/entanglement structure as a geometric code; antecedent for inverse geometry/cut baselines and for perfect-tensor stabilizer/AME families.

---

## E. Stabilizer, graph-state cut-rank, CSS/linear codes, matroids

### R17-S34. Bravyi–Fattal–Gottesman — *GHZ extraction yield for multipartite stabilizer states* — **Direct (abstract/text snippet)**
- **URL/version:** arXiv:quant-ph/0504208v1; J. Math. Phys. 47, 062106 (2006), DOI 10.1063/1.2203431.
- **Verified statements:** any tripartite stabilizer state is LU-convertible to a collection of singlets, GHZ states and local one-qubit states; **Eq. (2):** maximal number of `m`-party GHZ states extractable by local unitaries is `p = dim(S) − dim(S_loc)` (`m≥3`); connection with graph-state stabilizer formalism.

### R17-S35. Graph-state cut-rank and bipartite Schmidt rank — **Direct (abstract/snippet) + Reported**
- **Hein–Eisert–Briegel**, *Multi-party entanglement in graph states*, arXiv:quant-ph/0307130: for a graph `G` with adjacency matrix `Γ`, cut-rank `ρ_G(X)=rank_{F2} Γ[X,V∖X]` gives bipartite Schmidt rank `2^{ρ_G(X)}` across `X|V∖X`; used as Schmidt measure across bipartitions.
- **Pettersson–Heller–Sartor et al.**, *Bipartitioning of graph states for distributed Measurement-Based Quantum Computing*, DOI 10.1088/1402-4896/aeba4c (2026): QPU partitioning minimizes cut rank `ρ`, Schmidt rank `χ=2^ρ` (reported).
- **Fajardo–Paraschiv**, *Restriction-Based Certificate of Bipartite Schmidt Rank in Hypergraph States*, PRA DOI 10.1103/mkv9-kjw3 (2026): cross-cut phase matrix `Γ_{AB}` and cut-rank-style certificate for hypergraph states (reported).
- **Relevance:** for graph/CSS stabilizer tensors, complete labeled cut spectra are determined by `ρ_G(X)` (flat spectra `2^{-ρ}`); any two graphs with same labeled cut-rank function have identical complete labeled bipartition spectra. Rank/cut-collapse beyond shared labels is not settled in the audited sources.

### R17-S36. Oum–Seymour rank-width / cut-rank theory — **Direct (definitions/theorems verified via survey/abstracts)**
- **Oum**, *Rank-width and vertex-minors*, JCTB (2005), DOI 10.1016/j.jctb.2005.03.003; **Oum–Seymour**, *Approximating clique-width and branch-width*, JCTB (2006), DOI 10.1016/j.jctb.2005.10.006; **Oum**, *Rank-width: algorithmic and structural results* (survey, 2016).
- **Verified statements:** cut-rank function `ρ_G(X)=rk_{GF(2)} A(G)[X,V∖X]` is symmetric and submodular (`ρ(X)+ρ(Y) ≥ ρ(X∩Y)+ρ(X∪Y)`); rank-width = minimum over subcubic trees of maximum cut-rank = branch-width of the symmetric submodular cut-rank function; polynomial-time `(3k+1)`-approximation; rank-width bounded iff clique-width bounded (vertex-minors).
- **Relevance:** baseline for `rankwidth/branchwidth` lower-bound comparisons and for graph-state labeled cut-rank functions.

### R17-S37. CSS/linear codes/matroids — **Abstract / Reported**
- **Sarvepalli**, *Quantum Codes and Symplectic Matroids*, arXiv:1104.1171v1 (2011): graph states correspond to **Lagrangian matroids**, CSS codes to a special homogeneous class of symplectic matroids (search snippet; abstract-level).
- **Classical matroid facts (prior repo L4-S7):** a linear code gives a representable matroid via column ranks; matroid connectivity `λ(X)=r(X)+r(E∖X)−r(E)`; representable matroids satisfy Ingleton inequalities; Vámos matroid is non-representable. Stabilizer/CSS states therefore inherit matroid cut/connectivity structure; no audited theorem establishes cut-collapse beyond shared-label products or for all CSS/linear-code tensors.

---

## F. Classical convex valuation theory, mixed volumes, support functions, cosine transform

### R17-S38. Hadwiger, McMullen, Alesker — valuation classification — **Direct (secondary surveys/abstracts) / Metadata**
- **Hadwiger's characterization theorem:** continuous rigid-motion-invariant valuations on `K^n` are `Σ_{j=0}^n c_j V_j` (intrinsic volumes); in the plane `Φ(K)=a·area(K)+b·perimeter(K)+c·χ(K)` (Hadwiger; short proof Klain, *A short proof of Hadwiger's characterization theorem*, Mathematika 42 (1995) 329–339, DOI 10.1112/S0025579300014625).
- **McMullen homogeneous decomposition:** continuous translation-invariant valuations decompose into homogeneous pieces; proved by McMullen (1977/1980) and surveyed in Alesker, *On P. McMullen's Conjecture on Translation Invariant Valuations*, Adv. Math. (2000), DOI 10.1006/aima.2000.1918; Alesker, *Description of translation invariant valuations on convex sets with solution of P. McMullen's conjecture*, GAFA 11 (2001) 244–272, DOI 10.1007/PL00001675.
- **Alesker–Bernig**, *Harmonic analysis of translation invariant valuations* (decomposition into `SO(n)`-irreps); Alesker, *A Fourier-type transform on translation-invariant valuations on convex sets*, arXiv:math/0702842 (2011).
- **Ludwig–Mussnig**, *Valuations on Convex Bodies and Functions*, arXiv:2302.00416 (2023): Theorem 4.2 (McMullen), §5.1 formula for `V_1` (mean width) as `(1/(2κ_{n−1}))∫_{S^{n−1}}(h_K(u)+h_K(−u)) dH^{n−1}(u)`; notes classification of continuous translation-invariant 1-homogeneous valuations by Goodey–Weil [37]; Alesker's classification density theorem (Theorem 4.12).
- **Round-17 relevance:** Round-16 Theorem A (continuous translation-invariant Minkowski-additive planar prices = `f(K)=∫h_K dμ`, unique signed Radon `μ` with zero barycentre; even part `(1/2)dθ`) sits inside the classical mixed-area/support-function valuation framework once Minkowski additivity is imposed; the tensor-spectral realization is the OpenAI-preprint part, not the valuation classification.

### R17-S39. Cosine transform injectivity; zonoids; mean width and perimeter — **Direct (snippets from published/lecture sources)**
- **Cosine transform:** `(Cμ)(u)=∫_{S^{n−1}}|⟨u,v⟩|dμ(v)` is injective on finite **even** Borel measures on `S^{n−1}` (`n≥2`); the kernel is even in `v`, so odd parts are invisible (Handbook of Zonoid Calculus pp. 34–36; Koldobsky, *Fourier Analysis in Convex Geometry*, AMS 2005; University of Vienna lecture notes "Blaschke valuations" p. 4). A centered zonoid has `h_Z=Cμ_Z` for a nonnegative even generating measure.
- **Mean width/perimeter:** planar normalized mean width equals half the perimeter (Cauchy's formula; Bryant–Tupper 2014 Example 10/Prop 7; OpenAI Thm 5.3); width `w_K(u)=h_K(u)+h_K(−u)` is the support function of the difference body `K+(−K)`; `∫_0^π w_K(θ)dθ = perimeter(K)` is Cauchy's surface-area formula.
- **Round-17 relevance (Conjecture F audit):** the difference-body step `f(K)+f(−K)=perimeter(K)` and the even-part pinning/cosine-transform injectivity used in Round-16's Conjecture F/Theorem A are classical convex geometry; the triangle-bound forcing step (former Conjecture F) is proved abstractly in Round-17 foundations F1-F6 under A1,A2,A5+TB (+A3/A6 for all bodies); higher-dimensional n≥3 is unresolved/obstructed (tetrahedral non-zonotope obstruction); genuine tensor spectral-point existence remains conditional.

### R17-S40. Minkowski additive valuations / support-function measures — **Direct (snippets)**
- Ludwig, *Minkowski valuations* (`dmg.tuwien.ac.at/ludwig/minkval.pdf`): `Z(K_1+K_2)=ZK_1+ZK_2`; every Minkowski additive operator is a Minkowski valuation (converse false in general); continuous rigid-motion-commuting Minkowski additive operators classified in the literature.
- Schuster–Wannerer, *Even Minkowski valuations*, arXiv:1411.1934 (2015): even Minkowski valuations and support-function representations.
- "Minkowski valuations and generalized valuations" (EMS Press): `K↦∫h_K dμ` with `μ∈M_o(S^{n−1})` (signed measure with centre of mass 0) appears as the natural support-function representation.
- **Relevance:** signed-Radon-measure representation of Minkowski-additive continuous prices is standard; any Round-17 claim of a "new" representation theorem must be stated relative to this classical classification.

---

## G. Inverse network geometry, tensor-network cost/treewidth, CA/MPO spacetime

### R17-S41. Markov–Shi tensor-network simulation and line-graph treewidth — **Reused (R16-S39) / Direct in R16**
- arXiv:quant-ph/0511069v7; SIAM J. Comput. DOI 10.1137/050644756. Theorem 1.1/4.6: `T^{O(1)} exp[O(tw)]` simulation from gate treewidth; Proposition 4.2: contraction complexity `cc(G)=tw(G*)` (line graph) with NP-hardness of treewidth for that class explicitly unknown in the paper.

### R17-S42. Austrin–Kaski–Kubjas — *Tensor Network Complexity of Multilinear Maps* — **Abstract / Reported**
- **URL:** Theory of Computing 18 (2022), article 16 (`https://theoryofcomputing.org/articles/v018a016/`); ITCS 2019 LIPIcs 124 art. 7 (conference version "Tensor Network Complexity of Multilinear Maps").
- **Statement:** Theorem 1.2: `Ω(n^{bw(P)})` arithmetic-complexity lower bounds via tensor-network branch-width `bw(P)` for `P`-homomorphism counting and multilinear forms (matching upper bound if `ω=2`; `v`-clique gives `Ω(n^{⌈2v/3⌉})`); tensor networks parameterized by branch-width.

### R17-S43. Contraction-cost parameterizations and planar hardness — **Abstract**
- **O'Gorman**, *Parameterization of tensor network contraction*, arXiv:1906.00013v1 (2019), Theorem 1: contraction in time `n2^{vc(G)+1}`/space `n2^{vc(G)+1}` or time `2^{1.5ec(G)+1}`/space `2^{ec(G)+1}`; exact minimization over contraction trees `(T,b)` of `Σ_t 2^{vc(t)}`; space = minimum weighted directed modified cutwidth.
- **Liu**, *The Complexity of Contracting Planar Tensor Networks*, arXiv:2001.10204, Theorem 13: if #ETH holds, no `2^{ε√N}` contraction for planar tensor networks over `{=₂,=₃,≠₂,OR₃}`.
- **Reuse:** these are the exact contraction-cost baselines against which any inverse-geometry/spacetime-volume lower bound must be compared.

### R17-S44. CA/MPO spacetime antecedents — **Direct (abstract/snippet) + Reused**
- **Merbis–Bakker**, *Operator entanglement growth quantifies complexity of cellular automata*, arXiv:2406.04895v1 (2024; ICCS 2024, Springer ch. DOI 10.1007/978-3-031-63749-0_3): one-step CA update as an MPO on the transition matrix; **Eq. (5)** operator entanglement `S_{L/2}(t)=−Σ_i s_i² log₂ s_i²` from middle-bond MPO singular values; empirically evaluated for 88 ECA rules with open boundary (R16-S39).
- **Merbis–Bakker code** `github.com/calvinbakker/catnip` (reported metadata).
- **2026 extension:** *Structure and Classification of Matrix Product Quantum Channels*, arXiv:2603.19866 (2026, reported in search results): extends matrix-product framework from unitary automata to quantum channels.
- **Reused prior entries (R16-S39):** Israeli–Goldenfeld 2006 Eq. (5) exact coarse-graining (240/256; failures 30/45/106/154); Goles et al. 2011 Cor. 2–3 (linear rules 90/102/170 not intrinsically universal); Shalizi–Crutchfield 2001 causal states Thms 1–3.
- **Relevance:** MPO/operator-entanglement and exact bond dimensions (= flattening ranks for fixed order) are established baselines; no audited source ties geometric tensor prices to a CA causal resource (R16-S25).

---

## H. Round-17 isospectral/negative/priority checks performed in this lane

### R17-S45. Exact isospectral/tensor-rank checks (elementary, exact arithmetic) — **Direct computation (this lane)**
- **`D_d` vs `U_d`, `n=3`:** `D_d=√(d−1)|000⟩+√2 Σ_{j=1}^{d−1}|jjj⟩` and `U_d=Σ_{j=1}^{d−1}(|0jj⟩+|j0j⟩+|jj0⟩)` both have one-party reduced Gram matrix `diag(d−1,2,…,2)` (trace `3(d−1)`) and identical complete labeled bipartition spectra for `n=3` (complement identifies the other cuts).
  - `d=2`: `D_2=|000⟩+√2|111⟩` (rank 2, GHZ class), `U_2=|011⟩+|101⟩+|110⟩` (the W tensor, rank 3, border rank 2); normalized squared spectrum `(1/3,2/3)` for both, entropy `log₂3 − 2/3 = 0.918295834…` bits `< 1` bit of `(1/2,1/2)` (`Y_2`). `\tilde R(D_2)=\tilde R(U_2)=2` (flattening lower bound 2; border-rank upper bound 2 for W).
  - `d=3`: `D_3=√2(|000⟩+|111⟩+|222⟩)` is GL-equivalent to the diagonal `⟨3⟩`, exact rank 3, border rank 3, `\tilde R(D_3)=3`; `U_3=cw_2` has flattening rank 3, border rank `q+2=4`, so exact rank `≥4`, `\tilde R(U_3)∈[3,3.931)` (Alman–Li Thm 1.3; `\tilde R=3` open and implies `ω=2`). Normalized one-party spectra of both are `(1/3,1/3,1/3)` (coincide at `d=3`). Thus at `d=3`, `B(D_3)=B(U_3)` while exact/border ranks differ (`3` vs `≥4`/`4`).
  - `d=2` weighted-GHZ vs W is the standard three-qubit pair with equal one-body spectra `(2/3,1/3)` and different SLOCC class/rank (R17-S26/S31 context; GHZ and W themselves do **not** have equal one-body spectra: `(1/2,1/2)` vs `(2/3,1/3)`).
- **3EPR vs 2GHZ:** see R17-S31 (all labeled cuts flat `1/4`, rank 4).
- **Threshold arithmetic:** `d³>27(d−1)²` first holds at `d=25` (`25³=15625 > 27·24²=15552`, gap 73); it is a sufficient inequality only, not the actual geometric-price separation threshold.

### R17-S46. Negative/obstruction/correction findings from audited sources — **Direct/Reported**
- **CAT(0) is not sufficient** for a spectral diversity (Korten, R17-S11; Bryant–Tupper §7).
- **Entanglement polytopes / one-body marginals are not complete invariants of a state or even of its SLOCC class**: entanglement polytope is constant on a class and only a necessary condition (`B(T)∈Δ_C`); for three qubits generic `LU`-fibers are 2-dimensional (R17-S26); `B` matching does not imply `LU` or `SLOCC` equivalence (3EPR/2GHZ; weighted GHZ vs W).
- **Flattening spectra do not determine tensor rank in general**: the weighted-GHZ/W pair and GHZ/W pair are elementary three-party examples; the literature (e.g. secant-variety/flattening lower bounds) confirms flattenings give lower bounds only.
- **Kawabe note** self-declared unfinished/inaccurate for `m=3, m≥4` (R17-S21); **Sun's M_32** construction undecidable as printed (R17-S06); **DeepMind notebook** bound stale (R17-S06 C-3); **no independent human review** of the MM lower-bound prose proof found.
- **Attribution/priority:** Euclidean finite-set geometry/mean width/intersecting submodularity predates OpenAI (Bryant–Tupper 2012/2014/2024/2026; issue #99; R17-S02/S10); the OpenAI Nov 24 Euclidean paper is a preprint with only partial Lean coverage; the lower-bound prose proof is unverified.

---

## Reused prior sources and internal results (not recounted)

Reused Round-16 entries: R16-S01–S49 as relevant (especially R16-S01 Euclidean theorem map, R16-S02 issue #99/PR #100, R16-S03/S04/S05 Lean scope, R16-S09 MM architecture, R16-S10 upper-bound expositions, R16-S13 Zenodo/community certificates, R16-S14 Bryant–Tupper 2612.34058, R16-S15 BT 2014, R16-S19 Zhou 2611.38525v3, R16-S20 Vrana–Zuiddam, R16-S28 Korten reported, R16-S29 Strassen/CVZ/WZ, R16-S34 landsberg/border support rank, R16-S39 CA/MPO antecedents, R16-S40 network/cut baselines, R16-S43/S44/S45 arithmetic/adelic, R16-S46 prior arithmetic heights, R16-S48 Alder–Strassen, R16-S49 unrefereed ecosystem). Reused Round-4/3 entries: L4-S1 BFG, L4-S4/S5 matroid/rank-width, L4-S7 representability/Ingleton, L4-S10 OpenAI Oct 2, L4-S17/S27/S29, L4-S24/S25/S26 ranks, L4-S30/S31/S32 network coding/QMF, L4-S34/S35/S36/S39 CA antecedents, R3-S11/S15–S25 automata/causal states. Internal prior results: report_round16.md, GOAL_SPEC G11, Round-16 lane ledgers (`round16_invariants`, `round16_euclidean_chart`, `round16_inverse`, `round16_ca_lab`, `round16_tensor_foundations`, `round16_adv`, `round16_spec_adv`).


## Supplemental primary-source references added at integration (coverage for CW/stabilizer lanes)

- **Landsberg–Michałek**, *Abelian tensors*, arXiv:1504.03732, Proposition 7.1 (and Landsberg book §5.5.1 Prop. 5.5.1.1): claims `rank(T_{cw,q})=2q+1`; refuted at `q=2` by the exact `Q(i)` rank-4 decomposition of `U_3=T_{cw,2}` in Round-17 CW03/CW15.
- **Carlini–Catalisano–Chiantini–Geramita–Woo**, Waring rank bounds, Proposition 4.4: `rank_C(U_{q+1})≤2q`; cited in CW05 (source status: external theorem, not independently re-proved).
- **Bläser–Lysikov**, MFCS 2016, eq. (2): projected degeneration giving `\underline R(U_d)≤q+2`; independently checked algebraically in `Q(ε)` in CW04.
- **Bouchet**, *Recognizing locally equivalent graphs* (1991) and *Graphic presentations of isotropic systems* (1993): cut-rank/LC rigidity inputs for qubit stabilizer cut-collapse (conditional on cited theorem; n≤6 machine-verified).
- **Van den Nest–Dehaene–De Moor**, *Graphical description of the action of local Clifford transformations on graph states* (2004): graph-state LC action and cut-rank=Schmidt-rank antecedent.
- **AME(5,2) LU classification**, arXiv:2507.02185 (2025 preprint): conditional source for multiple LU classes with constant `B`; not re-proved.
