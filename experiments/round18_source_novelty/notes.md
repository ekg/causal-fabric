# Round-18 Wave-4 independent source/novelty audit (`round18_source_novelty`)

Goal `my0rmxio-n1hkoc`; base commit `d34c40d`. This lane owns only
`experiments/round18_source_novelty/**` and `tests/test_round18_source_novelty.py`.
Committed sibling lanes are read **only as text/JSON/TSV** (never imported,
executed or edited); their snapshot sha256 hashes and selected text markers are
recorded in `data/results.json`.

Commands:

```bash
python3 -m experiments.round18_source_novelty.run_all
python3 -m pytest -q tests/test_round18_source_novelty.py
```

All lane arithmetic is exact: Python `int`, `fractions.Fraction` (Q), GF(2)
cyclic polynomial bit masks, and exact 2x2 integer matrices. There are no
floats, RNG, wall clock, third-party libraries or sibling imports in
`core.py`, `sections.py`, `run_all.py` or the JSON outputs. Bounded
computations have declared caps (`data/results.json["parameters"]["caps"]`)
and certify finite facts only.

**Quote-hash convention.** Quotes are declared ASCII transcriptions
(whitespace collapsed; math symbols ASCII-transliterated) of fetched text;
`sha256` is computed over the declared ASCII string, not over remote PDF
bytes. Every source record also has a deterministic `record_sha256` over its
canonical JSON fields (including quote hashes).

## 1. Startup primary searches and fetches

`web_search` response ids (executed before writing lane files):
`my0y2ugguqmcqw` (initial primary search), `my0y4b04ryyqlv` (HSMR/Kari/
Manada-Kashyap), `my0y6954bgjwob` (authors/DOIs/GS), `my0ybgnbygc00i`
(Strassen/Winograd/SciPost).

`fetch_content` response ids (34 records in `FETCH_RECORDS`):
`my0y2nyc3aer3r`, `my0y39al1b1wag`, `my0y3hp9z8mpti`,
`my0y4ffx704bku`, `my0y54cmvlygc8`, `my0y6e7x91zq5u`,
`my0y7yan7la583`, `my0y9xvklqnn8n`, `my0yatqgbqxqiv`.

Notable fetch outcomes:

- `hexagonmath.org/2612.04515v1` and `/pdf/2612.04515v1`:
  **DNS failure** `getaddrinfo EAI_AGAIN hexagonmath.org`.
- `https://r.jina.ai/https://hexagonmath.org/pdf/2612.04515v1`: success,
  15908 chars of full 7-page note text.
- `https://scipost.org/SciPostPhys.9.3.042`: direct fetch failed;
  `r.jina.ai` mirror returned an Anubis bot challenge (1156 chars). SciPost
  metadata was verified via search result and KMZ bibliography plus the
  arXiv v2 PDF header (`SciPost Physics Submission`), not by direct SciPost
  fetch.
- `https://arxiv.org/abs/2612.04515` resolves to an unrelated hep-ph review
  ("Machine learning for polarisation tagging of hadronic boosted bosons:
  a community roadmap"); `https://arxiv.org/abs/2612.07631` resolves to an
  unrelated nucl-th paper ("Relativistic Viscous Hydrodynamics coupled to
  Electromagnetic Fields..."). Do not cite these arXiv IDs for the Vengrovski
  note; cite `hexagon:2612.04515v1`.
- `https://export.arxiv.org/api/query?...` returned authoritative atom
  metadata (authors, dates, DOIs, journal refs) for ten arXiv sources.

## 2. Primary source ledger (exact versions/DOIs/theorem labels)

Full URLs, authors, versions, DOIs, response ids, theorem labels, quotes and
quote hashes are in `data/results.json["sources"]` (17 records). Summary:

1. **KLEINBERG16** — Robert Kleinberg, *A nearly tight upper bound on
   tri-colored sum-free sets in characteristic 2*, **arXiv:1605.08416v1**
   [math.CO], 26 May 2016 (PDF header dated September 10, 2018; single
   unrefereed version), DOI `10.48550/arXiv.1605.08416`. Fetched abstract +
   5-page PDF (`my0y2nyc3aer3r`, `my0y39al1b1wag`). Definition 1
   (tri-colored sum-free set), Definition 2 (perfectly matched sequence),
   Theorem 1 (`<= 3 dim L_{n,d}`, `d = floor((p-1)n/3)`), p=2 corollary
   `dim L_{n,d} = sum_{k<=floor(n/3)} C(n,k) < 2 C(n,floor(n/3))`, hence
   upper `6 C(n,floor(n/3))`; Section 3 lower bound
   `C(n,floor(n/3)) 2^{-sqrt(16n/3)}`. Exact binomial inequality checked for
   n=1..40. Attribution inside the note: Croot-Lev-Pach variant; Blasiak et
   al. 2016 proposed the tri-colored problem.
2. **CLVW20** — Matthias Christandl, Angelo Lucia, Peter Vrana, Albert H.
   Werner, *Tensor network representations from the geometry of entangled
   states*, **arXiv:1809.08185v2** (29 Apr 2020; v3 3 Sep 2020), **SciPost
   Phys. 9, 042 (2020)** (published 30 Sep 2020), DOI
   `10.21468/SciPostPhys.9.3.042`. Fetched v2 PDF/HTML
   (`my0y39al1b1wag`, `my0y7yan7la583`). **Proposition 15 / Eqs. (28)-(29)**:
   `MaMu_n(3) not>= GHZ_{n^2-n+1}(3)`; at n=2 this is
   `MaMu_2(3) not>= GHZ_3(3)`, i.e. `M_2 not>= <3>_3`, giving
   `Q(M_2) <= 2`; the same passage notes `2 2 2 trianglerighteq 3` and
   `bond(GHZ_3(3)) > 2`.
3. **HEXAGON2612_04515V1** — George Vengrovski (submitting contributor;
   **AI-generated work**), *A quadratic bound for the exact subrank of matrix
   multiplication*, **hexagon:2612.04515v1**, Version 1, 20 Dec 2026, 7 pp.
   Direct DNS failed; full text fetched via r.jina.ai mirror
   (`my0y3hp9z8mpti`). **Theorem 1**: for every field and positive dimensions
   `Q(b,a,c) <= (a+1)bc/(b+c)`, `Q_r <= r(r+1)/2`. **Theorem 2**:
   equality `Q_r = r(r+1)/2` iff `r in {1,3}`; `(Q_1,Q_2,Q_3,Q_4) =
   (1,2,6,9)`, `12 <= Q_5 <= 14`. Disclosure: "AI systems developed the
   arguments, wrote the manuscript and formalizations... No separate human
   verification is reported." Section 7 claims CLVW Prop 15 Eq. (29) gives
   `Q_r <= r^2-r`; also claims Theorem 1 appeared in an earlier note
   `[T, Section 8]` and a companion Lean 4 archive verifies parts. The
   reference list was not captured by the mirror; `[T]` and the Lean archive
   were **not** independently verified.
4. **KMZ20V3** — Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam,
   *Geometric rank of tensors and subrank of matrix multiplication*,
   **arXiv:2002.09472v3** (26 Apr 2023), **Discrete Analysis 2023:1**, 25 pp.,
   DOI `10.19086/da.73322`. Fetched abstract, HTML (`my0y39al1b1wag`) and DA
   landing page (`my0y54cmvlygc8`). Theorems 1/2/3 (body Theorem 4.1/5.1/6.1):
   `Q(T) <= GR(T) <= SR(T)`; `Q_bar(T) <= GR(T)`;
   `Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` if `e+h>=l`, else
   `eh`; at `m=e=h=l`, `Q_bar(M_m)=GR(M_m)=ceil(3m^2/4)`. Field scope:
   coefficients in an algebraically closed field `F` (e.g. C); arbitrary
   fields via embedding in algebraic closure. Intro cites prior CLVW bound
   `m^2 - m`.
5. **KMZ20CCC** — Same authors/title, **LIPIcs CCC 2020 vol. 169, Article 35,
   pp. 35:1-35:21**, DOI `10.4230/LIPIcs.CCC.2020.35`. Fetched PDF
   (`my0y54cmvlygc8`). Main Theorems 1/2/3 shared, but body numbers are
   Theorem 6/12/17. **Remark 18** quotes the prior CLVW bound as
   `m^2 - m + 1`, contrasting with DA v3/CLVW Prop 15 (`m^2 - m`).
6. **LANDSBERG06** — J. M. Landsberg, *The border rank of the multiplication of
   two by two matrices is seven*, **arXiv:math/0407224v3** (5 Apr 2006),
   **J. Amer. Math. Soc. 19(2) (2006) 447-459**, DOI
   `10.1090/S0894-0347-05-00506-0`; arXiv comment "version published in JAMS
   plus expanded erratum". Title/abstract theorem: `M_2 not in sigma_6(P^3 x
   P^3 x P^3)` (border rank 7). **Theorem 4.1**: for a simple `k`-algebra A,
   `rank(M_A) >= 2 dim A - 1`; for `A=M_2(C)` (`dim A=4`) gives `>=7`.
   Intro records Hopcroft-Kerr and Winograd proved 6 multiplications
   impossible. Section 5 treats cases overlooked in an earlier version
   (expanded erratum). No numbered Theorem 1/1.1 for the title result.
7. **CVZ18** — Matthias Christandl, Peter Vrana, Jeroen Zuiddam, *Universal
   points in the asymptotic spectrum of tensors*, **arXiv:1709.07851v3** (26
   May 2018), **J. Amer. Math. Soc. 36(1) (2023) 31-79**, DOI
   `10.1090/jams/996`. Fetched PDF/HTML (`my0y9xvklqnn8n`, `my0y39al1b1wag`).
   Verified labels: Theorem 1.1 spectral theorem; Example 1.4 gauge points;
   Definition 1.5; Proposition 1.6 (`Q~=min`, `R~=max`); Remark 1.7
   (`Q~,R~` not universal spectral points; nonmultiplicativity via 3 factors
   whose tensor product is `M_2`); Theorem 3.30 (`E^theta=E_theta`);
   Corollary 3.31 (singleton quantum functionals are universal spectral
   points); Theorem 3.35 (regularisation of upper support functional equals
   `E^theta`); Corollary 5.7 (asymptotic slice rank over C).
8. **VZ26** — **Peter Vrana and Jeroen Zuiddam**, *The asymptotic spectrum of
   tensors is connected*, **arXiv:2611.34664v1** (25 Nov 2026; manuscript
   dated Nov 2 2026), 65 pp., DOI `10.48550/arXiv.2611.34664` (pending),
   unrefereed single version. Fetched PDF/HTML/API (`my0y4ffx704bku`,
   `my0y39al1b1wag`, `my0y6e7x91zq5u`). Theorem 1.1 (Theorem 3.1) states
   `k >= 2`, paths to flattening ranks, `{f(s)}` a closed interval and
   contractibility; abstract states `k >= 3` (internal discrepancy). By
   Strassen duality the interval is `[Q~(s), R~(s)]`. Theorem 1.9 (Theorem
   6.8) upper quantum functionals are spectral points. Section 1 records
   `Q~,R~` nonmultiplicativity via `<2,2,2> = <2,1,1> (x) <1,2,1> (x)
   <1,1,2>`.
9. **VBCLNWZ25** — Maxim van den Berg, Matthias Christandl, Vladimir Lysikov,
   Harold Nieuwboer, Michael Walter, Jeroen Zuiddam, *The moment polytope of
   matrix multiplication is not maximal*, **arXiv:2503.22633v1** (28 Mar
   2025), DOI `10.48550/arXiv.2503.22633`, single unrefereed version.
   Fetched HTML/abstract (`my0y39al1b1wag`). Definition 1.1; Theorem 1.2
   (bounded convex polytope with rational vertices); Theorem 1.4
   (`Delta(U_{n^2}) not subseteq Delta(M_n)`; for `n^2-n+1 < c <= n^2`,
   `p_c=(u_2|u_{c-1}|u_c) in Delta(U_c)` but not in `Delta(M_n)`); p_4
   paragraph `p_4=(1/2,1/2,0,0 | 1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4) in
   Delta(C^4^3)` but not in `Delta(M_2)`, and `Delta(U_4)=Delta(C^4^3)`;
   Theorem 1.9 (asymptotic restriction does not imply moment polytope
   inclusion); Proposition 2.7 (degeneration implies inclusion); Example 4.4
   (`S=U_{m^2}`, `T=M_m`).
10. **HSMR2019** — D. Hernandez Serrano, A. Martin del Rey, *A closed formula
    for the inverse of a reversible cellular automaton with
    (2R+1)-cyclic rule*, **Applied Mathematics and Computation 357 (2019)
    23-34**, DOI `10.1016/j.amc.2019.03.060`. Repository PDF fetched
    (`my0y54cmvlygc8`). **Theorem 4**: when `(n,3)=1`, inverse transition
    dipolynomial mod `x^n-1` is `D_k(x^3) = 1 + sum_{i=1}^k (x^{3i} +
    x^{-3i})` (`n=3k+r`); Corollary 4 gives `D_k(x^N)`. Abstract attributes
    R=1 case to Encinas and del Rey (2007) (not independently fetched).
    Section 5.1 contains apparent typo `n == 0 (modulo 3)`, contradicted by
    abstract/Theorem 4 and by exact computation.
11. **KARI2024** — Jarkko Kari, *Cellular Automata* lecture notes, University
    of Turku, Spring 2024, URL
    `https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf`
    (`my0y4ffx704bku`). Unrefereed infinite-shift notes: Proposition 9
    (bijective CA reversible), Proposition 51 (partitioned CA reversible),
    Proposition 53 (2n-block radius-1/2 PCA presentation), Section 4.2
    Margolus neighborhood 1D length-two segments with shifted partition.
12. **MANADA_KASHYAP06** — Akiko Manada, Navin Kashyap, *On the Shannon
    Covers of Certain Irreducible Constrained Systems of Finite Type*,
    **arXiv:cs/0604104v1** (26 Apr 2006), ISIT 2006 pp. 1477-1481, DOI
    `10.48550/arXiv.cs/0604104` (`my0y4ffx704bku`, `my0y6e7x91zq5u`).
    Deterministic presentation/Shannon cover (minimal deterministic
    presentation), uniqueness up to labeled graph isomorphism for irreducible
    systems, follower-set state merging. Constrained systems, not local-rule
    streaming transducers.
13. **PIROLI_CIRAC20** — Lorenzo Piroli, J. Ignacio Cirac, *Quantum Cellular
    Automata, Tensor Networks, and Area Laws*, **arXiv:2007.15371v3** (13 Oct
    2020), **Phys. Rev. Lett. 125, 190402 (2020)**, DOI
    `10.1103/PhysRevLett.125.190402`. Exact two-author list from API/PDF.
    Abstract background only (QCA as PEPU; area laws).
14. **GORDIENKO_SCHNABEL18** — Alexey Gordienko, Ofir Schnabel, *On weak
    equivalences of gradings*, **arXiv:1704.07170v2** (11 May 2018),
    **J. Algebra 501 (2018) 435-457**, DOI `10.1016/j.jalgebra.2018.01.009`
    (`my0y6e7x91zq5u`). Section 2.1: 2-cocycle identity
    `sigma(u,v)sigma(uv,w)=sigma(u,vw)sigma(v,w)`; twisted group algebra
    `F^sigma G` with `u_g u_h = sigma(g,h) u_{gh}`; finite group,
    `char F` not dividing `|G|`, algebraically closed `F` -> Artin-Wedderburn
    direct sum of matrix algebras; for abelian `G`, alternating bicharacter
    `beta(g,h)=sigma(g,h)sigma(h,g)^{-1}`. Note: GS defines a **general**
    2-cocycle; the word "normalised" is not in the quoted GS definition.
15. **BURCIU_NATALE13** — Sebastian Burciu, Sonia Natale, *Fusion rules of
    equivariantizations of fusion categories*, **arXiv:1206.6625v2** (16 Oct
    2019), **J. Math. Phys. 54, 013511 (2013)**, DOI `10.1063/1.4774293`
    (`my0yatqgbqxqiv`). Appendix states `(normalized) 2-cocycle`,
    projective representation with factor set, and twisted group algebra
    convention used by `round18_q2_adv`. Standard background.
16. **STRASSEN69** — Volker Strassen, *Gaussian elimination is not optimal*,
    **Numerische Mathematik 13 (1969) 354-356**, DOI
    `10.1007/BF02165411`; metadata-only search (`my0ybgnbygc00i`), exact
    7-term decomposition independently recomputed in-lane.
17. **WINOGRAD71** — Shmuel Winograd, *On multiplication of 2 x 2 matrices*,
    **Linear Algebra and its Applications 4(4) (1971) 381-388**, DOI
    `10.1016/0024-3795(71)90009-7`; metadata-only search; 6-multiplication
    impossibility also quoted in fetched Landsberg intro.

## 3. Exact arithmetic consequences checked in-lane

All computations are exact and bounded (`core.py`):

- **Kleinberg**: `dim L_{n,floor(n/3)} < 2 C(n,floor(n/3))` for n=1..40
  (hence `3 dim < 6 C`); exact rate cubes `(2^{rH_2(1/3)})^3 = (27/4)^r`;
  brackets: `(27/4)^{1/3} in [1889881,1889882]/10^6`,
  `(729/16)^{1/3} in [3571652,3571653]/10^6`, `27/4` exact at r=3,
  `(531441/256)^{1/3} in [12756700,12756701]/10^6`; `v_2 > sqrt(6)` and
  `v_2 < 4` via `(729/16)^2 > 216` and `729/16 < 64`.
- **Q(M_2)**: box `[[0,1],[0,3],[0,2]]` restricts `M_2` exactly to
  `<2>_3` with inside terms `(0,0,0),(1,3,2)`; all 64 size-3 coordinate boxes
  fail to give `<3>_3` (max diagonal terms < 3). CLVW Prop 15 gives
  `Q(M_2) <= 2`; box gives `>= 2`; hence `Q(M_2)=2`. Strict gap vs
  `Q_bar(M_2)=3` over C. Exact 7-term Strassen decomposition equals `M_2`.
- **Hexagon**: rectangular bound at `(2,2,2)` = 3; strict even r=2 bound = 2;
  exact `(Q1,Q2,Q3,Q4)=(1,2,6,9)`; `Q5 in [12,14]`; derangement witnesses
  r=2..5 have sizes 2,6,9,12, all pair projections distinct, zero off-diagonal
  composite terms. Prior comparison: CLVW `r^2-r` = 2,6,12 at r=2,3,4;
  generic quadratic upper `r(r+1)/2` = 3,6,10; strict-even/exact values
  2,6,9; so Hexagon ties CLVW at r=2,3 and improves at r=4 (9<12).
- **KMZ**: formula `m^2 - floor(m^2/4) = ceil(3m^2/4)` for m=1..6
  (1,3,7,12,19,27); prior `m^2-m` (0,2,6,12,20,30) vs CCC Remark 18
  `m^2-m+1` (1,3,7,13,21,31).
- **HSMR2019**: for all n in [4,60] with `3` not dividing `n` (38 values),
  `P_n * D_{floor(n/3)}(x^3) = 1 mod x^n-1` over GF(2), support size
  `2 floor(n/3)+1`, max cyclic radius `floor((n-1)/2)`. For n in [3,60]
  divisible by 3, `gcd(P_n, x^n+1) != 1` (not invertible). `n=4` is
  invertible, contradicting Section 5.1's `n == 0 (mod 3)`.
- **Cocycle/group algebra**: on `F_2^2` with `sigma(a,b)=(-1)^{a1 b2}`,
  the 2-cocycle identity holds on all 64 triples; twisted algebra is
  associative; `beta(a,b)=sigma(a,b)sigma(b,a)` is an alternating bicharacter
  with trivial radical; center dimension is 4 for trivial `sigma` (`C^4`) and
  1 for Pauli `sigma` (`M_2(C)`); explicit `I, Z, X, ZX` integer matrices
  realize all 16 products `U(a)U(b)=sigma(a,b)U(a+b)`.
- **p_4**: six rational squared weights
  `(1/4,1/6,1/12,1/12,1/6,1/4)` sum to 1 and give exact party marginals
  `(1/2,1/2,0,0)`, `(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`; `n=2,c=4`
  satisfies `2^2-2+1 < 4 <= 2^2`.
- **CVZ Remark 1.7 / VZ26**: the 3-factor product in Remark 1.7 and the
  rectangular factorization `<2,2,2>=<2,1,1>(x)<1,2,1>(x)<1,1,2>` both
  equal `M_2` exactly after declared local label swaps (parties 0 and 2
  swap `(0,2,1,3)` for Remark 1.7; party 2 swap for rectangular).

## 4. Clash register (SRC-C01..C12)

Full structured entries are in `data/results.json["clash_register"]`:

- **C01 (moderate)**: KMZ CCC 2020 vs DA 2023 theorem numbering
  (body 6/12/17 vs 4.1/5.1/6.1) and prior-bound quote `m^2-m+1` vs
  `m^2-m`. Main Theorems 1/2/3 shared; formula value unaffected.
- **C02 (moderate)**: Hexagon direct DNS failure/mirror-only fetch,
  AI-generated/unrefereed/no human verification, truncated reference list,
  unverified `[T, Section 8]` and Lean archive; arXiv:2612.04515 and
  arXiv:2612.07631 are unrelated physics papers.
- **C03 (moderate)**: VZ26 has two authors (Peter Vrana, Jeroen Zuiddam)
  while committed mm_connection/algebraic_sep/spectral_frontier source
  records list only Zuiddam; abstract `k>=3` vs Theorem 1.1 `k>=2`.
- **C04 (minor)**: Landsberg "rank=7" conflates border rank (title theorem)
  and exact rank (Strassen/Winograd + Thm 4.1); no numbered Theorem 1/1.1;
  expanded erratum Section 5.
- **C05 (minor)**: HSMR2019 Section 5.1 typo `n == 0 (mod 3)` vs Theorem 4
  `(n,3)=1`; exact GF(2) checks confirm the theorem.
- **C06 (minor)**: Kleinberg arXiv title is "...in characteristic 2";
  gauge_reformulation carries wrong title "...in groups of even order";
  PDF header date 2018 vs arXiv v1 2016; unrefereed v1.
- **C07 (minor)**: Piroli-Cirac current committed spacetime record has the
  correct two authors and no `Sierra`; historical third-author error appears
  only in ca_bridge_audit D9 notes.
- **C08 (minor)**: CVZ Theorem 3.30 and 3.35 both exist and are distinct
  (not a numbering clash); SciPost direct fetch blocked (Anubis), metadata
  from search/KMZ bibliography/arXiv header.
- **C09 (minor)**: GS defines general 2-cocycle; BN explicitly
  "(normalized) 2-cocycle"; normalisation is an added convention.
- **C10 (minor)**: 2503.22633v1 is a single unrefereed v1; all moment
  polytope separation results are in it; lanes use them conditionally.
- **C11 (minor)**: full six-author list for 2503.22633v1 recorded.
- **C12 (minor)**: Hexagon prior-work arithmetic comparison with CLVW
  `r^2-r` consistent (ties at r=2,3; strict-even improvement at r=4).

No clash is rated major; central values/inequalities are unaffected.

## 5. Novelty verdict ledger (17 entries)

`data/results.json["novelty_verdicts"]` (counts: **prior** 14,
**prior_or_concurrent_unrefereed** 2, **unrefereed_ai_generated_claim** 1):

- **Prior**: Kleinberg16 (tri-colored bounds/rate); CLVW20 (Q(M_2)<=2 and
  strict gap); KMZ20 (border subrank/geometric rank); Landsberg06 (border
  rank 7, rank lower bound 7); CVZ18 (spectral theorem/quantum functionals/
  Remark 1.7); HSMR2019 (Rule-150 inverse closed form); Kari2024,
  Manada-Kashyap06, Piroli-Cirac20 (background definitions/reversibility);
  Gordienko-Schnabel18, Burciu-Natale13 (cocycle/twisted group algebra
  definitions); Strassen69, Winograd71 (classical rank data).
- **Prior or concurrent unrefereed**: VZ26 (interval/path-connectedness,
  nonmultiplicativity); VBCLNWZ25 (moment polytope separations p_4,
  Thm 1.9, etc.).
- **Unrefereed AI-generated claim**: Hexagon 2612.04515v1 (quadratic bound;
  independently reproved elementary argument in coherent_algebra, but no
  priority or human/Lean verification claimed here).

Bounded positive novelty statements: none of the strongest Round-18 values
or theorems establishes new primary priority over the fetched literature.
The lane-specific exact applications/certificates (e.g. cocycle-blind
tri-colored subrank specialization, sparse causal support-radius/cost
theorems, finite Pauli/cocycle certificates) are not found in the consulted
sources (search-bounded), but no broad priority is asserted.

## 6. Residual risks and open ledger

See `data/results.json["residual_risks"]` (12) and
`data/results.json["open_ledger"]` (7). Key residual risks: Hexagon
mirror-only/AI-generated and unverified Lean/reference list; SciPost Anubis
block; unrefereed VZ26/VBCLNWZ25; KMZ field scope (C vs Q); KMZ CCC/DA
numbering and bound clash; committed VZ26 author omission and gauge Kleinberg
title; metadata-only Strassen/Winograd; search-bounded absence; HSMR2019
typo/attribution; historical Piroli-Cirac `Sierra` only in audit notes.

## 7. Reproducibility

`python3 -m experiments.round18_source_novelty.run_all` writes canonical sorted
JSON `data/results.json` and `manifest.json` with SHA-256/byte counts for the
results file, all owned source files and `tests/test_round18_source_novelty.py`.
15/15 checks pass with 0 failures; a deterministic rebuild reproduces the
results byte for byte; no floats, `Fraction(` objects, RNG, clock or sibling
imports occur in lane modules/results.
