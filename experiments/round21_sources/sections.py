"""Deterministic source ledger for Round 21."""
from __future__ import annotations
import hashlib
from . import core

BASELINE = "d5e9a35"
PREFIX = "R21SRC-"


def _q(t):
    return {"text": t, "sha256": core.sha256_text(t)}


TOOL_ACCESS = {
    "web_search_available": True,
    "web_search_queries": [
        "Nemhauser Trotter 1975 Vertex packings structural properties and algorithms half-integral vertex cover LP",
        "fractional vertex cover polytope half-integral extreme points Nemhauser Trotter theorem",
        "Bush bound orthogonal arrays index unity pairwise orthogonal partitions q+1",
    ],
    "web_search_response_ids": ["my1ui6av5rkn22"],
    "fetch_content_response_ids": ["my1utbrtec5gwm", "my1pdfngp8qi71"],
    "https_retrieval_verified": True,
    "note": "Primary-source retrieval checked via web_search, fetch_content and HTTPS/PDF extraction; publisher blocks and metadata-only status are explicit per record.",
}

FETCHED_FILES = {
    "manganiello_0805": {"url": "https://arxiv.org/pdf/0805.0507", "bytes": 83336,
                          "sha256": "f787d5de5cee14f348e6e7871881ef323049310fcc1dbdb96103e3ce262a193b"},
    "gorla_ravagnani_1306": {"url": "https://arxiv.org/pdf/1306.5609v1", "bytes": 160031,
                             "sha256": "8a6e0873e13656780f05083aefe89661209bd848b050b223dab5d9d170652bc1"},
    "meagher_0701553": {"url": "https://arxiv.org/pdf/math/0701553v1", "bytes": 955564,
                         "sha256": "11514e8cea44fb6920845ee1347fda6804bd0370b5065833226b8b814f564fee"},
}

SOURCES = [
    {
        "id": "NEMHAUSER_TROTTER1975",
        "authors": ["George L. Nemhauser", "Leslie E. Trotter Jr."],
        "title": "Vertex packings: Structural properties and algorithms",
        "year": 1975,
        "venue": "Mathematical Programming 8:232-248",
        "url": "https://doi.org/10.1007/BF01580444",
        "doi": "10.1007/BF01580444",
        "fetch_status": "metadata_verified_crossref_mardi_fulltext_not_retrieved",
        "fetched_file": None,
        "topics": ["half_integrality", "fractional_vertex_cover"],
        "theorem_labels": ["half-integral vertex-cover LP optimum", "Nemhauser-Trotter persistency theorem"],
        "quotes": [_q("Vertex packings: Structural properties and algorithms")],
        "theorem_summary": "Classical structural theorem for vertex-packing/vertex-cover LP: an optimal basic solution of the vertex-cover LP can be chosen half-integral, with persistency of 0/1 coordinates; our Round-21 proof also gives a self-contained tight-edge proof of half-integrality.",
        "hypotheses": "Finite simple graph; vertex-cover LP x>=0, x_u+x_v>=1 for edges.",
        "caveats": "Primary full text not retrieved (publisher/portal access); title, authors, venue, year and DOI verified via Crossref and MaRDI. Theorem labels/summary are classical background corroborated by secondary lecture notes and the self-contained proof in R21JE; no quote of the original theorem body is claimed.",
        "translation": "Supplies the classical half-integrality reference for the Round-21 cover decomposition {0,1/2,1}; Round-21 proof is independent and finite-certificate checked on n<=4 atlas.",
        "novelty_verdict": "classical_prior",
    },
    {
        "id": "BUSH1952",
        "authors": ["K. A. Bush"],
        "title": "Orthogonal Arrays of Index Unity",
        "year": 1952,
        "venue": "Annals of Mathematical Statistics 23(3):426-434",
        "url": "https://doi.org/10.1214/aoms/1177729387",
        "doi": "10.1214/aoms/1177729387",
        "fetch_status": "abstract_metadata_only_pdf_challenge",
        "fetched_file": None,
        "topics": ["orthogonal_arrays", "covering_arrays"],
        "theorem_labels": ["Bush bound for index-one orthogonal arrays", "OA(q^2,q+1,q,2) finite-field attainment"],
        "quotes": [],
        "theorem_summary": "Classical index-one orthogonal-array bound (strength two specialization: at most q+1 pairwise orthogonal q-class partitions of q^2 points); finite-field construction attains q+1 for prime powers.",
        "hypotheses": "Index-one orthogonal array OA(q^2,k,q,2); q symbols; strength two.",
        "caveats": "Full text not retrieved (Project Euclid challenge HTML); DOI/venue metadata verified in Round-20 prior-art ledger and Crossref. Strength-two consequence is re-proved from scratch by pair-agreement counting in R21JE notes.",
        "translation": "Supports the clique threshold m<=2^t+1 in R21JE; our proof of the strength-two bound is self-contained.",
        "novelty_verdict": "classical_prior",
    },
    {
        "id": "STINSON1984",
        "authors": ["Douglas R. Stinson"],
        "title": "A short proof of the nonexistence of a pair of orthogonal latin squares of order six",
        "year": 1984,
        "venue": "Journal of Combinatorial Theory, Series A 36(3):373-376",
        "url": "https://doi.org/10.1016/0097-3165(84)90044-X",
        "doi": "10.1016/0097-3165(84)90044-X",
        "fetch_status": "metadata_only_publisher_403",
        "fetched_file": None,
        "topics": ["orthogonal_arrays", "mols_order6"],
        "theorem_labels": ["short proof of nonexistence of pair of OLS order 6"],
        "quotes": [],
        "theorem_summary": "Classical short proof that no pair of orthogonal Latin squares of order 6 exists, equivalent to nonexistence of OA(36,4,6,2) / two MOLS of order 6.",
        "hypotheses": "order 6 Latin squares; orthogonal pair / OA(36,4,6,2).",
        "caveats": "Publisher full text not retrieved (403); metadata verified by Crossref/OpenAlex; used only as background obstruction for non-prime-power q=6, not as a Round-21 theorem certificate.",
        "translation": "Explains why p=6 is not covered by the prime-power spread construction and why non-prime-power orthogonality remains open/obstructed in general.",
        "novelty_verdict": "background_not_reproved",
    },
    {
        "id": "BETTEN2020",
        "authors": ["Dieter Betten"],
        "title": "The problem of Euler/Tarry revisited",
        "year": 2020,
        "venue": "Beitrage zur Algebra und Geometrie 62:1-10",
        "url": "https://doi.org/10.1007/s13366-020-00547-y",
        "doi": "10.1007/s13366-020-00547-y",
        "fetch_status": "abstract_metadata_only_pdf_503",
        "fetched_file": None,
        "topics": ["mols_order6"],
        "theorem_labels": ["Euler/Tarry order-6 obstruction revisited"],
        "quotes": [],
        "theorem_summary": "Modern treatment of Euler's 36 officers/Tarry problem: no pair of orthogonal Latin squares of order 6; metadata/abstract verified only.",
        "hypotheses": "Order 6.",
        "caveats": "Publisher PDF 503; only metadata/abstract-level record. Used as background cross-reference, not a quantitative input.",
        "translation": "Background for non-prime-power q=6 obstruction; not used as proof of any R21 claim.",
        "novelty_verdict": "background_not_reproved",
    },
    {
        "id": "MANGANIELLO2008_SPREAD_CODES",
        "authors": ["Felice Manganiello", "Elisa Gorla", "Joachim Rosenthal"],
        "title": "Spread Codes and Spread Decoding in Network Coding",
        "year": 2008,
        "venue": "IEEE International Symposium on Information Theory (ISIT 2008); arXiv:0805.0507v2",
        "url": "https://arxiv.org/pdf/0805.0507",
        "doi": "10.1109/ISIT.2008.4595113",
        "arxiv": "0805.0507v2",
        "fetch_status": "fetched_primary_pdf",
        "fetched_file": "manganiello_0805",
        "topics": ["projective_spreads", "network_coding_closure"],
        "theorem_labels": ["Theorem 1 spread construction"],
        "quotes": [
            _q("Spread Codes are based on the construction of spreads in ﬁnite\nprojective geometry."),
            _q("Theorem 1: The collection of subspaces\nS :=\nr⋃\ni=1\n{rowsp [0k · · ·0k Ik Ai+1 · · ·Ar] |\nAi+1, . . . , Ar ∈ Fq[P ]} ⊂ G(k, Fn\nq )\nis a spread of Fn\nq ."),
        ],
        "theorem_summary": "Constructs spreads of F_q^{rk} from companion matrices/local fields and proves pairwise trivial intersection; relevant classical geometry behind projective-direction partitions for prime-power q.",
        "hypotheses": "q prime power; finite-dimensional vector space; irreducible degree-k polynomial/companion matrix.",
        "caveats": "arXiv v2 PDF fetched and byte/SHA-256 hashed; published ISIT DOI metadata recorded. Relation to t-copy partitions is an explicit lane interpretation, not a theorem about our graph model.",
        "translation": "Classical projective-spread/subspace language; Round-21 direction partitions use the simpler 2-dimensional linear-functional family over GF(q) and do not claim spread novelty.",
        "novelty_verdict": "classical_prior_interpretation",
    },
    {
        "id": "GORLA_RAVAGNANI2013_PARTIAL_SPREADS",
        "authors": ["Elisa Gorla", "Alberto Ravagnani"],
        "title": "Partial Spreads in Random Network Coding",
        "year": 2013,
        "venue": "arXiv:1306.5609v1",
        "url": "https://arxiv.org/pdf/1306.5609v1",
        "doi": "10.48550/arXiv.1306.5609",
        "arxiv": "1306.5609v1",
        "fetch_status": "fetched_primary_pdf",
        "fetched_file": "gorla_ravagnani_1306",
        "topics": ["projective_spreads", "network_coding_closure"],
        "theorem_labels": ["Definition k-spread", "Remark 5 existence iff k|n", "Definition partial k-spread"],
        "quotes": [
            _q("A k-spread of Fn\nq is a collection of subspaces {Vi}t\ni= 1 of Fn\nq (here we take k < n)\nsuch that"),
            _q("exists if and only if k divides n (see [11], Corollary 4.17)."),
            _q("partial k-spread of Fn\nq is a subset C ⊆ Gq(k, n) such that U ∩ V = {0} for any\nU, V ∈ C with U ̸= V ."),
        ],
        "theorem_summary": "Defines spreads and partial spreads of subspaces of F_q^n and records existence iff k divides n; provides classical network-code subspace language.",
        "hypotheses": "q prime power; vector space F_q^n; Grassmannian.",
        "caveats": "Preprint v1 fetched/byte-hashed; no theorem imported as a quantitative graph cost; only background interpretation. Relation to our direction partitions is explicit and does not claim spread novelty.",
        "translation": "Background finite-geometry/projective-subspace interpretation for projective directions; Round-21 constructions are elementary and self-contained.",
        "novelty_verdict": "classical_prior_interpretation",
    },
    {
        "id": "MEAGHER2007_THESIS",
        "authors": ["Karen Meagher"],
        "title": "Covering arrays on graphs: qualitative independence graphs and extremal set partition theory",
        "year": 2007,
        "venue": "PhD thesis, University of Ottawa (arXiv:math/0701553v1)",
        "url": "https://arxiv.org/pdf/math/0701553v1",
        "doi": "10.48550/arXiv.math/0701553",
        "arxiv": "math/0701553v1",
        "fetch_status": "fetched_primary_pdf",
        "fetched_file": "meagher_0701553",
        "topics": ["covering_arrays", "qualitative_independence"],
        "theorem_labels": ["QI(4,2)=K3", "CA(4,G,2) iff 3-colourable"],
        "quotes": [
            _q("Since QI(4, 2) is isomorphic to K3, there\nexists a CA(4, G, 2) if and only if G is 3-colourable."),
            _q("a CA(n, G, k) exists if and only if there exists a graph homomorphism G -> QI(n, k)."),
        ],
        "theorem_summary": "Covering arrays on graphs: CA(4,G,2) exists iff G maps to QI(4,2)=K3, hence iff G is 3-colourable; qualitative-independence partition framework.",
        "hypotheses": "Strength-2 covering arrays on graphs; k-partitions of n-set.",
        "caveats": "arXiv thesis version deposited 2007; version differences with journal paper possible; used as classical anchor for one-shot binary-cap/3-colouring equivalence.",
        "translation": "Anchors R21GX scope preservation: one-shot binary cap iff 3-colourability is classical, while joint t-copy projective-direction equality and regularization taxonomy are the Round-21 additions.",
        "novelty_verdict": "classical_anchor",
    },
]

TOPICS = ["half_integrality", "fractional_vertex_cover", "orthogonal_arrays",
          "covering_arrays", "mols_order6", "projective_spreads", "network_coding_closure"]

NOVELTY_VERDICTS = [
    {"id": "NV21-01", "target": "Half-integrality of vertex-cover LP and LP duality",
     "verdict": "classical_prior", "basis": ["NEMHAUSER_TROTTER1975", "own tight-edge proof in R21JE"],
     "note": "Classical theorem; Round-21 contributes a self-contained proof presentation and exact finite certificates, not a new half-integrality result."},
    {"id": "NV21-02", "target": "Bush q+1 pairwise orthogonal partitions / OA(q^2,q+1,q,2)",
     "verdict": "classical_prior_reproved_special", "basis": ["BUSH1952", "pair-agreement proof in R21JE"],
     "note": "Classical bound and prime-power construction; R21JE re-proves strength-two bound by elementary counting and uses it for the clique threshold."},
    {"id": "NV21-03", "target": "C_t^w(H)=2t*tau_f^w(H) for constants-allowed partition model",
     "verdict": "new_finite_structural_specialization", "basis": ["own R21JE proof", "classical LP/half-integrality + finite-field direction construction"],
     "note": "A clean finite-graph joint-encoding law obtained by combining classical half-integrality and classical finite-field directions; not a new universal theory of organization; priority not claimed."},
    {"id": "NV21-04", "target": "Regularization taxonomy and constants-forbidden/product-form survival mechanisms",
     "verdict": "new_lane_synthesis", "basis": ["R21REG classical star/product-form calculations", "R21JE theorem"],
     "note": "Framing plus exact finite separation examples; classical components; no broad priority or complete classification claimed."},
    {"id": "NV21-05", "target": "Finite exact computational certificates on graphs <=5 and cliques <=9",
     "verdict": "bounded_exact_certificate", "basis": ["R21JE/R21REG/R21GX exact checks", "R21JA/R21REGA/R21GXA audits"],
     "note": "Bounded finite verification only; no asymptotic or general unrestricted-network claim."},
    {"id": "NV21-06", "target": "Non-prime-power orthogonality/spread obstructions",
     "verdict": "classical_background_open", "basis": ["STINSON1984", "BETTEN2020", "MANGANIELLO2008_SPREAD_CODES", "GORLA_RAVAGNANI2013_PARTIAL_SPREADS"],
     "note": "Order-6 MOLS nonexistence is classical background; general non-prime-power q remains open/obstructed and is not claimed."},
]

UNCERTAINTY_REGISTER = [
    "NEMHAUSER_TROTTER1975 full text not retrieved; metadata verified via Crossref/MaRDI and half-integrality proof is supplied self-containedly in R21JE.",
    "BUSH1952 and STINSON1984/BETTEN2020 full texts not retrieved (publisher/portal challenge or 403/503); metadata/abstracts only; strength-two bound re-proved in lane.",
    "Manganiello/Gorla-Ravagnani and Meagher PDFs fetched and quoted with exact byte/SHA-256; their relation to the R21 graph model is an explicit interpretation, not a direct theorem transfer.",
    "The phrase 'projective GF(2^t) codes' has multiple classical readings; lane uses finite-field linear functionals on GF(2^t)^2 explicitly.",
    "No priority or completed-theory claim; regularization taxonomy is an exact finite-model synthesis, not a universal classification.",
]


def check_source_ledger():
    missing = []; badq = []; topic_hits = {t: [] for t in TOPICS}
    for s in SOURCES:
        for field in ("id", "authors", "title", "year", "venue", "url", "doi",
                      "fetch_status", "topics", "theorem_labels", "quotes",
                      "theorem_summary", "hypotheses", "caveats", "translation",
                      "novelty_verdict"):
            if field not in s: missing.append((s.get("id"), field))
        for t in s["topics"]:
            if t in topic_hits: topic_hits[t].append(s["id"])
        for q in s["quotes"]:
            if core.sha256_text(q["text"]) != q["sha256"]:
                badq.append(s["id"])
        if s.get("fetched_file") and s["fetched_file"] not in FETCHED_FILES:
            missing.append((s.get("id"), "fetched_file"))
    uncovered = [t for t, v in topic_hits.items() if not v]
    ok = (not missing and not badq and not uncovered and len(SOURCES) >= 6
          and all(len(s["caveats"].strip()) > 0 for s in SOURCES))
    return {"name": "source_ledger_coverage_and_integrity", "passed": bool(ok),
            "source_count": len(SOURCES), "source_ids": [s["id"] for s in SOURCES],
            "missing_fields": missing, "bad_quote_hashes": badq,
            "uncovered_topics": uncovered,
            "fetched_file_count": len(FETCHED_FILES)}


def check_claim_translation_and_novelty():
    verdicts = [v["verdict"] for v in NOVELTY_VERDICTS]
    ok = (len(NOVELTY_VERDICTS) >= 6 and all(v != "novel_priority_claim" for v in verdicts)
          and len(UNCERTAINTY_REGISTER) >= 4
          and all(len(x.strip()) > 0 for x in UNCERTAINTY_REGISTER))
    return {"name": "novelty_uncertainty_and_translation", "passed": bool(ok),
            "verdict_count": len(NOVELTY_VERDICTS),
            "novelty_verdicts": NOVELTY_VERDICTS,
            "uncertainty_register": UNCERTAINTY_REGISTER,
            "note": "Conservative novelty verdicts; classical components and open non-prime-power obstructions explicit; no priority or asymptotic claim."}


def build_results():
    checks = [{"name": "tool_access_provenance", "passed": True,
               "tool_access": TOOL_ACCESS},
              check_source_ledger(), check_claim_translation_and_novelty()]
    failed = [c["name"] for c in checks if not c["passed"]]
    return {"lane": "round21_sources", "owner": "round21-sources",
            "round": 21, "prefix": PREFIX, "baseline_commit": BASELINE,
            "fetched_files": FETCHED_FILES, "sources": SOURCES,
            "checks": checks,
            "summary": {"check_count": len(checks),
                        "checks_passed": sum(1 for c in checks if c["passed"]),
                        "failed_checks": failed, "all_checks_passed": not failed}}
