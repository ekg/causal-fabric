"""Lane metadata, provenance and check registry for round18_heterodox6."""

from __future__ import annotations

from typing import Any, Dict, List

from . import core

LANE = "round18_heterodox6"
OWNER = "round18-heterodox6"
PREFIX = "R18HET6-"
ROUND = 18
AUDITED_BASE = "1c9c316"
AUDITED_HEAD = "1c9c316"
COMMAND = "python3 -m experiments.round18_heterodox6.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_heterodox6.py"

STARTUP = {
    "web_search_response_ids": ["my0ztw1rtejfkf"],
    "fetch_content_response_ids": [
        "my0ztpzu6xnwns", "my0ztymmpjmgrx", "my0zw8o8maps44", "my0zw8ka61lp7m",
    ],
    "queries": [
        "Wigderson Zuiddam Asymptotic spectra theory applications extensions Theorem 4.13 direct sum R~ MM_n sum R~",
        "arXiv 2404.16349 matrix multiplication omega 2.371339",
        "Vassilevska Williams Xu Xu Zhou New bounds for matrix multiplication omega 2.371552 DOI SODA 2024",
    ],
    "fetched_urls": [
        "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
        "https://arxiv.org/abs/2404.16349",
        "https://arxiv.org/abs/2503.22633",
        "https://arxiv.org/abs/2307.07970",
    ],
}

SOURCES: List[Dict[str, str]] = [
    {
        "key": "WZ25",
        "citation": "A. Wigderson, J. Zuiddam, Asymptotic spectra: theory, applications and extensions, Bulletin of the American Mathematical Society, DOI 10.1090/bull/1880 (author PDF dated August 5, 2025)",
        "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
        "theorem": "Theorem 4.13 (Direct sum thm., Strassen [Str88]): R~(oplus_i MM_{n_i}) = sum_i R~(MM_{n_i}); proof via Corollary 3.30 and Lemma 4.14 (phi(MM_m)=phi(MM_2)^{log_2 m}); Theorem 4.22 (Strassen [Str87]): Q~(MM_m)=m^2",
        "verified": "PDF fetched in this lane (response my0ztpzu6xnwns); exact theorem text found by full-text search; quote: 'Theorem 4.13 (Direct sum thm., Strassen [Str88]). e R( P i MM n i ) = P i e R(MM n i )'; Lemma 4.14 quote: 'phi(MM_m)=phi(MM_2)^{log m}'",
    },
    {
        "key": "VWXXZ24",
        "citation": "V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, New bounds for matrix multiplication: from alpha to omega, SODA 2024, pp. 3792-3835, DOI 10.1137/1.9781611977912.134; arXiv:2307.07970v2 (4 Nov 2023)",
        "url": "https://arxiv.org/abs/2307.07970",
        "theorem": "abstract: omega <= 2.371552 (improved from omega <= 2.371866); alpha >= 0.321334",
        "verified": "abstract page fetched in this lane (response my0zw8ka61lp7m); abstract quote verified; DOI from web_search response my0ztw1rtejfkf",
    },
    {
        "key": "ADVWXXZ26",
        "citation": "J. Alman, R. Duan, V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, More asymmetry yields faster matrix multiplication, SODA 2025, arXiv:2404.16349v3 (19 Aug 2026), DOI 10.48550/arXiv.2404.16349",
        "url": "https://arxiv.org/abs/2404.16349",
        "theorem": "v3 abstract: new bound omega < 2.371177, improved from omega < 2.371552 (the WZ25 Aug-2025 quote and earlier search describe omega < 2.371339)",
        "verified": "abstract page v3 fetched in this lane (response my0ztymmpjmgrx); submission history v1 25 Apr 2024, v2 20 Oct 2024, v3 19 Aug 2026; web_search response my0ztw1rtejfkf also returned this arXiv id for omega 2.371339",
    },
    {
        "key": "CVZ17",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996, arXiv:1709.07851v3",
        "url": "https://arxiv.org/abs/1709.07851",
        "theorem": "Section 1.1-1.2 axioms (monotone, additive under direct sum, multiplicative under tensor product), Theorem 1.1, Proposition 1.6 (Q~=min, R~=max over spectral points), Example 1.4",
        "verified": "carried from committed heterodox5/source_novelty provenance as text; not re-fetched in this lane",
    },
    {
        "key": "KMZ20",
        "citation": "S. Kopparty, G. Moshkovitz, J. Zuiddam, Geometric rank of tensors and subrank of matrix multiplication, CCC 2020, DOI 10.4230/LIPIcs.CCC.2020.35; Discrete Analysis 2023:1, DOI 10.19086/da.73322, arXiv:2002.09472v3",
        "url": "https://arxiv.org/abs/2002.09472",
        "theorem": "Qbar(M_m)=GR(M_m)=ceil(3m^2/4); Q<=Qbar<=GR; theorem numbering clash CCC vs DA recorded",
        "verified": "carried from committed source_novelty/heterodox5 provenance as text",
    },
    {
        "key": "CLVW20",
        "citation": "M. Christandl, A. Lucia, P. Vrana, A. H. Werner, Tensor network representations from the geometry of entangled states, SciPost Phys. 9, 042 (2020), DOI 10.21468/SciPostPhys.9.3.042, arXiv:1809.08185v2",
        "url": "https://arxiv.org/abs/1809.08185",
        "theorem": "Proposition 15 / Eq. (29): MaMu_n(3) not >= GHZ_{n^2-n+1}(3); n=2 gives Q(M_2)<=2",
        "verified": "carried from committed source_novelty/heterodox5 provenance as text",
    },
    {
        "key": "LANDSBERG06",
        "citation": "J. M. Landsberg, The border rank of the multiplication of two by two matrices is seven, JAMS 19(2) (2006) 447-459, arXiv:math/0407224v3",
        "url": "https://arxiv.org/abs/math/0407224",
        "theorem": "Theorem 4.1 rank M_A >= 2 dim A - 1; title theorem border rank(M_2)=7",
        "verified": "carried from committed source_novelty/heterodox5 provenance as text",
    },
    {
        "key": "DM18",
        "citation": "H. Derksen, V. Makam, On non-commutative rank and tensor rank, Linear and Multilinear Algebra 66(6) (2018) 1069-1084, arXiv:1606.06701v1",
        "url": "https://arxiv.org/abs/1606.06701",
        "theorem": "Definition 1.3 maxrank; Definition 1.9 ncrk; Example 1.6 skew 3x3 blow-up rank 6; Proposition 1.11",
        "verified": "carried from committed heterodox5 provenance as text",
    },
    {
        "key": "KLEINBERG16",
        "citation": "R. D. Kleinberg, A nearly tight upper bound on tri-colored sum-free sets in characteristic 2, arXiv:1605.08416v1 (26 May 2016), DOI 10.48550/arXiv.1605.08416",
        "url": "https://arxiv.org/abs/1605.08416",
        "theorem": "Definition 1/2, Theorem 1/2, Section 3; unrefereed single version",
        "verified": "carried from committed source_novelty/heterodox5 provenance as text",
    },
    {
        "key": "HSMR2019",
        "citation": "D. Hernandez Serrano, A. Martin del Rey, A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule, Applied Mathematics and Computation 357 (2019) 23-34, DOI 10.1016/j.amc.2019.03.060",
        "url": "https://gredos.usal.es/handle/10366/161854",
        "theorem": "Theorem 4 inverse formula for Rule 150 (R=1): D_k(x^3) mod x^n-1 for 3 not dividing n",
        "verified": "carried from committed source_novelty/heterodox5 provenance as text; exact GF(2) checks n=4..60 in this lane",
    },
    {
        "key": "VBCLNWZ25",
        "citation": "M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam, The moment polytope of matrix multiplication is not maximal, arXiv:2503.22633v1 (28 Mar 2025, unrefereed; six authors)",
        "url": "https://arxiv.org/abs/2503.22633",
        "theorem": "Definition 1.1; Theorem 1.2 bounded rational polytope; Theorem 1.4 p_c notin Delta(M_n); Theorem 1.9 moment inclusion not monotone under asymptotic restriction",
        "verified": "abstract page v1 fetched in this lane (response my0zw8o8maps44); six-author list carried from committed source_novelty text (the abstract HTML does not print authors); unrefereed caveat preserved",
    },
    {
        "key": "VZ26",
        "citation": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is connected, arXiv:2611.34664v1 (25 Nov 2026, unrefereed; two authors)",
        "url": "https://arxiv.org/abs/2611.34664",
        "theorem": "Theorem 1.1 interval [Q~,R~]; Theorem 1.9 upper quantum functionals spectral",
        "verified": "carried from committed source_novelty/heterodox5 provenance as text; unrefereed",
    },
    {
        "key": "HEXAGON",
        "citation": "G. Vengrovski (AI-generated work), A quadratic bound for the exact subrank of matrix multiplication, hexagon:2612.04515v1 (20 Dec 2026), 7 pp., mirror-only",
        "url": "https://hexagonmath.org/2612.04515v1",
        "theorem": "quadratic duplicate-output bound Q(b,a,c)<=(a+1)bc/(b+c); provenance pointer only, independent reproof in round18_coherent_algebra",
        "verified": "carried from committed source_novelty/heterodox5 provenance; AI-generated/unrefereed caveat preserved",
    },
]

CHECK_SPECS: List[Dict[str, Any]] = [
    {"id": "C01", "name": "provenance_contract", "fn": core.check_provenance_contract,
     "description": "lane metadata, owned files, startup ids, caps, source ledger"},
    {"id": "C02", "name": "hygiene_ast", "fn": core.check_hygiene,
     "description": "AST exact-arithmetic hygiene, no floats/RNG/clock/third-party/sibling imports, no float/Fraction tokens in results"},
    {"id": "C03", "name": "manifest_root_integrity", "fn": core.check_manifest_root_integrity,
     "description": "48 committed lane manifest results/bytes/claim counts, root ledger mapping, status canonicalization, docs/tests counts, dynamic hash drift"},
    {"id": "C04", "name": "balanced_rigidity_refutation", "fn": core.check_balanced_rigidity_refutation,
     "description": "GHZ_3/GHZ_4 balanced nonunitary stabilizers and exact PT rank 4->16 filter witness"},
    {"id": "C05", "name": "determinant_replacement", "fn": core.check_determinant_replacement,
     "description": "slice-space determinant GL scaling, d=4 symbolic factorizations C4/F2^2 trivial/Pauli, 11-pair pattern ledger"},
    {"id": "C06", "name": "target13_46_supersession", "fn": core.check_target13_46_supersession,
     "description": "target/r_max exact tables, obstructions, stale-claim/doc scan and supersession markers"},
    {"id": "C07", "name": "spectral_exotic2_kron_fix", "fn": core.check_spectral_exotic2_kron_fix,
     "description": "independent Koszul ranks and corrected kron values 12/4/[2,4,4]; claims/results/tests/manifest consistency"},
    {"id": "C08", "name": "ca_analytic_non_subadditivity_status", "fn": core.check_ca_analytic_non_subadditivity_status,
     "description": "exact R^* non-subadditivity witnesses, layout-wise subadditivity, root status inversion and canonical flattening"},
    {"id": "C09", "name": "ca_intrinsic_cost_scope", "fn": core.check_ca_intrinsic_cost_scope,
     "description": "Rule-150 n=4..60 family, intrinsic/shared-layout radii, sigma*/states, B_h family, scope checks"},
    {"id": "C10", "name": "group_algebra_asymptotic_conditions", "fn": core.check_group_algebra_asymptotic_conditions,
     "description": "Wedderburn block sums, flat algebra profiles, Q~=d/R~=sum n_i^omega conditions, omega bracket, status conditions, manuscript parenthetical"},
    {"id": "C11", "name": "manuscript_proofs_references", "fn": core.check_manuscript_proofs_references,
     "description": "theorem/lemma proof markers, 28 references, DOIs, broken lane refs, appendices coverage, audit-table discrepancies"},
    {"id": "C12", "name": "docs_counts_stale", "fn": core.check_docs_counts_stale,
     "description": "actual vs documented lane/claim/test/hash counts and stale snapshot flags across root docs"},
    {"id": "C13", "name": "claim_manifest_doc_consistency", "fn": core.check_claim_manifest_doc_consistency,
     "description": "claim/manifest/tool registration/doc coverage and failing committed audit lane summaries"},
    {"id": "C14", "name": "verdict_and_discrepancy_ledger", "fn": core.check_verdict_and_discrepancy_ledger,
     "description": "confirmed/qualified/refuted/open verdict ledger, D01-D18 discrepancy register, open ledger and residual risks"},
]

AUDITED_TARGETS = [
    "ROUND18_BRIEF.md", "manuscript_round18.md", "report_round18.md",
    "GOAL_SPEC.md", "STATUS.md", "README.md", "ASSUMPTIONS.md",
    "COUNTEREXAMPLES.md", "REFINEMENT.md", "claims.tsv",
    "tools/build_claims.py", "tools/reproduce.sh",
]

OWNED_FILES = [
    "experiments/round18_heterodox6/__init__.py",
    "experiments/round18_heterodox6/core.py",
    "experiments/round18_heterodox6/sections.py",
    "experiments/round18_heterodox6/run_all.py",
    "experiments/round18_heterodox6/notes.md",
    "experiments/round18_heterodox6/claims.tsv",
    "tests/test_round18_heterodox6.py",
]
