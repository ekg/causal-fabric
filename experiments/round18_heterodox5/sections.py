"""Lane metadata, provenance and check registry for round18_heterodox5."""

from __future__ import annotations

from typing import Any, Callable, Dict, List

from . import core

LANE = "round18_heterodox5"
OWNER = "round18-heterodox5"
PREFIX = "R18HET5-"
ROUND = 18
AUDITED_BASE = "d82f2b9"
AUDITED_HEAD = "d82f2b9"
COMMAND = "python3 -m experiments.round18_heterodox5.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_heterodox5.py"

STARTUP = {
    "web_search_response_ids": ["my0zb2bngu053d", "my0zb2m1atdq1v", "my0zit1veiza2m"],
    "fetch_content_response_ids": ["my0zb5w0ch4nkd", "my0zb60cz90lg1", "my0zilbt3ora7b"],
    "queries": [
        "Derksen-Makam Example 1.6 skew 3x3 blow-up rank 6",
        "Landsberg border rank M_2 seven / Theorem 4.1 rank lower bound",
        "CVZ Proposition 1.6 Q~=min, R~=max",
        "Kleinberg arXiv:1605.08416 tri-colored sum-free",
        "KMZ arXiv:2002.09472 geometric rank / matrix multiplication",
        "HSMR2019 cyclic CA inverse formula",
    ],
}

SOURCES: List[Dict[str, str]] = [
    {
        "key": "DERKSEN_MAKAM18",
        "citation": "H. Derksen, V. Makam, On non-commutative rank and tensor rank, Linear and Multilinear Algebra 66(6) (2018) 1069-1084, arXiv:1606.06701v1",
        "url": "https://arxiv.org/abs/1606.06701",
        "theorem": "Definition 1.3 maxrank; Definition 1.9 ncrk; Example 1.6 skew 3x3 blow-up rank 6; Proposition 1.11",
        "verified": "abstract page fetched (response my0zb5w0ch4nkd); Example 1.6 witness confirmed by search response my0zb2bngu053d",
    },
    {
        "key": "KMZ20",
        "citation": "S. Kopparty, G. Moshkovitz, J. Zuiddam, Geometric rank of tensors and subrank of matrix multiplication, arXiv:2002.09472v3; Discrete Analysis 2023:1 DOI 10.19086/da.73322; CCC 2020 DOI 10.4230/LIPIcs.CCC.2020.35",
        "url": "https://arxiv.org/abs/2002.09472",
        "theorem": "Qbar(M_m)=GR(M_m)=ceil(3m^2/4); Q<=Qbar<=GR; theorem numbering clash CCC vs DA recorded in source_novelty",
        "verified": "abstract page fetched (response my0zb60cz90lg1); search response my0zb2m1atdq1v",
    },
    {
        "key": "LANDSBERG06",
        "citation": "J. M. Landsberg, The border rank of the multiplication of two by two matrices is seven, JAMS 19(2) (2006) 447-459, arXiv:math/0407224v3",
        "url": "https://arxiv.org/abs/math/0407224",
        "theorem": "Theorem 4.1 rank M_A >= 2 dim A - 1 for simple A; title theorem border rank(M_2)=7",
        "verified": "search response my0zb2bngu053d; rank vs border rank distinction recorded",
    },
    {
        "key": "CVZ18",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, JAMS 36(1) (2023) 31-79 DOI 10.1090/jams/996, arXiv:1709.07851v3",
        "url": "https://arxiv.org/abs/1709.07851",
        "theorem": "Section 1.1 axioms; Theorem 1.1; Example 1.4 gauge; Proposition 1.6 Q~=min, R~=max; Remark 1.7 nonmultiplicativity; Corollary 5.7",
        "verified": "search response my0zb2bngu053d; exact text also recorded in committed lanes read as text",
    },
    {
        "key": "KLEINBERG16",
        "citation": "R. D. Kleinberg, A nearly tight upper bound on tri-colored sum-free sets in characteristic 2, arXiv:1605.08416v1 (26 May 2016), DOI 10.48550/arXiv.1605.08416",
        "url": "https://arxiv.org/abs/1605.08416",
        "theorem": "Definition 1/2, Theorem 1/2, Section 3; unrefereed single version",
        "verified": "search response my0zb2m1atdq1v",
    },
    {
        "key": "HSMR2019",
        "citation": "D. Hernandez Serrano, A. Martin del Rey, A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule, Applied Mathematics and Computation 357 (2019) 23-34, DOI 10.1016/j.amc.2019.03.060",
        "url": "https://gredos.usal.es/handle/10366/161854",
        "theorem": "Theorem 4 inverse formula for Rule 150 (R=1): D_k(x^3) mod x^n-1 for 3 not dividing n",
        "verified": "search response my0zb2m1atdq1v; exact GF(2) checks n=4..60 in lane",
    },
    {
        "key": "CLVW20",
        "citation": "M. Christandl, A. Lucia, P. Vrana, A. H. Werner, Tensor network representations from the geometry of entangled states, SciPost Phys. 9, 042 (2020), DOI 10.21468/SciPostPhys.9.3.042, arXiv:1809.08185v2",
        "url": "https://arxiv.org/abs/1809.08185",
        "theorem": "Proposition 15 / Eq. (29): MaMu_n(3) not >= GHZ_{n^2-n+1}(3), n=2 gives Q(M_2)<=2",
        "verified": "recorded via committed source_novelty/manuscript_audit text; not re-fetched this run",
    },
    {
        "key": "VBCLNWZ25",
        "citation": "M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam, The moment polytope of matrix multiplication is not maximal, arXiv:2503.22633v1 (28 Mar 2025, unrefereed)",
        "url": "https://arxiv.org/abs/2503.22633",
        "theorem": "Definition 1.1; Theorem 1.2 bounded rational polytope; Theorem 1.4 p_4 notin Delta(M_2); Theorem 1.9; Example 4.4",
        "verified": "committed source_novelty/manuscript_audit provenance; conditional premiss recorded",
    },
    {
        "key": "VZ26",
        "citation": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is connected, arXiv:2611.34664v1 (25 Nov 2026, unrefereed; two authors)",
        "url": "https://arxiv.org/abs/2611.34664",
        "theorem": "Theorem 1.1 interval [Q~,R~]; Theorem 1.9 upper quantum functionals spectral",
        "verified": "committed source_novelty/manuscript_audit provenance; author omission caveat in older lanes retained",
    },
]

CHECK_SPECS: List[Dict[str, Any]] = [
    {"id": "C01", "name": "manifest_and_root_integrity", "fn": core.check_manifests_and_root,
     "description": "39 round18 manifests/results/claims/notes integrity, root docs hashes, root claim counts"},
    {"id": "C02", "name": "hygiene_and_contract", "fn": core.check_hygiene,
     "description": "AST hygiene: no float/complex literals, no RNG/clock/third-party/sibling imports; caps declared"},
    {"id": "C03", "name": "crossing_sylvester_exact", "fn": core.check_crossing_sylvester,
     "description": "cut ranks, crossing bijection, r_max table, target table, trivial target 13/46 obstructions, N/2 table"},
    {"id": "C04", "name": "coherent_bounds_ledger", "fn": core.check_coherent_bounds,
     "description": "combined trivial/Pauli upper/lower bound ledger and stale R18CN2E-08 flag"},
    {"id": "C05", "name": "cga1_theorem_certificates", "fn": core.check_cga1_theorem,
     "description": "Fourier/Pauli/structure tensor certificates and CGA-1 proof-step exact checks"},
    {"id": "C06", "name": "moment_asymptotic_exact", "fn": core.check_moment_asymptotic,
     "description": "W3/D2 profiles, exact entropy grid, nonadditivity 27/4<8, p4, cocycle census, omega threshold"},
    {"id": "C07", "name": "mm_rank_sandwich_exact", "fn": core.check_mm_rank_sandwich,
     "description": "slice block rank, Strassen 7-term, M2^2=M4, matchings, rectangular table, T(G3) profile and contraction"},
    {"id": "C08", "name": "spectral_monotones_exact", "fn": core.check_spectral_monotones,
     "description": "rank-vector no-go, candidate axioms, support-only no-go, minrank witnesses, T_sk/S_prime separation and blowup rank6"},
    {"id": "C09", "name": "spectral_exotic2_no_gos", "fn": core.check_spectral_exotic,
     "description": "commutator non-GL witness, Koszul K_p ranks, K1 axiom failures, rank-product nonadditivity, matroid GL variance"},
    {"id": "C10", "name": "ca_general_exact", "fn": core.check_ca_general,
     "description": "unit/tau census, Rule-150 38 rows, layout radii, shared gaps, power law, Frobenius, BFS, non-subadditivity"},
    {"id": "C11", "name": "mm_decouple_exact", "fn": core.check_mm_decouple,
     "description": "group/cocycle profiles, slice block patterns, Alt3 profile/box/5-term decomposition, p4, omega"},
    {"id": "C12", "name": "coherent_n2_exact", "fn": core.check_coherent_n2_exact,
     "description": "targets, c^2 bracket, 2/6-term boxes, flattening structure, diagonal-slice/preimage tables, N=8 saturation"},
    {"id": "C13", "name": "source_novelty_checks", "fn": core.check_sources_and_novelty,
     "description": "Kleinberg binomial inequality n<=40, rate arithmetic, CLVW M2 box max2, p4, source metadata presence"},
    {"id": "C14", "name": "manuscript_docs_counts", "fn": core.check_manuscript_docs,
     "description": "actual vs documented counts, stale manuscript/report/GOAL_SPEC/STATUS flags, bibliography and proof structure"},
    {"id": "C15", "name": "claim_supersession_scan", "fn": core.check_claim_supersession,
     "description": "scan root/lane claims for stale unqualified target-13/46 open text; status normalization; preserved refuted rows"},
    {"id": "C16", "name": "verdict_ledger_and_discrepancies", "fn": core.check_verdict_ledger,
     "description": "confirmed/qualified/refuted/open verdict ledger, discrepancy register D01-D13, open risks"},
]

AUDITED_TARGETS = [
    "ROUND18_BRIEF.md", "manuscript_round18.md", "report_round18.md",
    "GOAL_SPEC.md", "STATUS.md", "claims.tsv",
]
NEW_LANE_FILES = []
for lane in core.NEW_LANES:
    NEW_LANE_FILES.append("experiments/%s/manifest.json" % lane)
    NEW_LANE_FILES.append("experiments/%s/data/results.json" % lane)
    NEW_LANE_FILES.append("experiments/%s/claims.tsv" % lane)
    NEW_LANE_FILES.append("experiments/%s/notes.md" % lane)

OWNED_FILES = [
    "experiments/round18_heterodox5/__init__.py",
    "experiments/round18_heterodox5/core.py",
    "experiments/round18_heterodox5/sections.py",
    "experiments/round18_heterodox5/run_all.py",
    "experiments/round18_heterodox5/notes.md",
    "experiments/round18_heterodox5/claims.tsv",
    "tests/test_round18_heterodox5.py",
]
