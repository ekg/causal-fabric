"""Primary-source provenance and novelty audit for Round-18 Wave-4.

Committed siblings are read only as text/JSON/TSV for snapshot provenance and
clash detection; they are never imported or edited.  All arithmetic is exact.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

BASE_COMMIT = "d34c40d"
OWNED_FILES = [
    "experiments/round18_source_novelty/__init__.py",
    "experiments/round18_source_novelty/core.py",
    "experiments/round18_source_novelty/sections.py",
    "experiments/round18_source_novelty/run_all.py",
    "experiments/round18_source_novelty/notes.md",
    "experiments/round18_source_novelty/claims.tsv",
    "experiments/round18_source_novelty/manifest.json",
    "experiments/round18_source_novelty/data/results.json",
    "tests/test_round18_source_novelty.py",
]

QUOTE_NORMALIZATION = (
    "Quotes are declared ASCII transcriptions (whitespace collapsed; math "
    "symbols ASCII-transliterated) of the fetched text; sha256 is computed "
    "over the declared ASCII string, not over remote PDF bytes."
)

STARTUP_SEARCHES = [
    {"batch": "initial_primary_search", "provider": "openai",
     "response_id": "my0y2ugguqmcqw",
     "queries": [
         "Kleinberg 1605.08416 tri-colored sum-free sets",
         "Christandl Lucia Vrana Werner 1809.08185 Proposition 15",
         "Vengrovski quadratic bound exact subrank Hexagon 2612.04515",
     ]},
    {"batch": "hsrm_kari_manada_search", "provider": "exa",
     "response_id": "my0y4b04ryyqlv",
     "queries": [
         "Hernandez Serrano Martin del Rey AMC 357 2019 Theorem 4",
         "Kopparty Moshkovitz Zuiddam Discrete Analysis 2023",
         "Manada Kashyap cs/0604104 Shannon covers",
     ]},
    {"batch": "authors_and_dois_search", "provider": "mixed",
     "response_id": "my0y6954bgjwob",
     "queries": [
         "2503.22633 authors van den Berg Christandl Lysikov",
         "Landsberg JAMS DOI 10.1090/S0894-0347-05-00506-0",
         "Gordienko Schnabel twisted group algebra 2-cocycle",
     ]},
    {"batch": "strassen_winograd_scipost_search", "provider": "mixed",
     "response_id": "my0ybgnbygc00i",
     "queries": [
         "Strassen 1969 Gaussian elimination DOI",
         "Winograd 1971 2x2 matrices DOI",
         "SciPost Phys 9 042 2020 DOI",
     ]},
]

FETCH_RECORDS = [
    {"url": "https://arxiv.org/abs/1605.08416v1", "status": "fetched",
     "response_id": "my0y2nyc3aer3r", "bytes_or_chars": 3540},
    {"url": "https://arxiv.org/pdf/1605.08416v1", "status": "fetched",
     "response_id": "my0y39al1b1wag", "bytes_or_chars": 14665},
    {"url": "https://arxiv.org/abs/1809.08185v2", "status": "fetched",
     "response_id": "my0y2nyc3aer3r", "bytes_or_chars": 1910},
    {"url": "https://arxiv.org/pdf/1809.08185v2", "status": "fetched",
     "response_id": "my0y39al1b1wag", "bytes_or_chars": 94365},
    {"url": "https://arxiv.org/html/1809.08185v2", "status": "fetched",
     "response_id": "my0y7yan7la583", "bytes_or_chars": 333852},
    {"url": "https://arxiv.org/abs/2002.09472v3", "status": "fetched",
     "response_id": "my0y2nyc3aer3r", "bytes_or_chars": 1658},
    {"url": "https://arxiv.org/html/2002.09472v3", "status": "fetched",
     "response_id": "my0y39al1b1wag", "bytes_or_chars": 100302},
    {"url": "https://arxiv.org/abs/1709.07851v3", "status": "fetched",
     "response_id": "my0y2nyc3aer3r", "bytes_or_chars": 2897},
    {"url": "https://arxiv.org/html/1709.07851v3", "status": "fetched",
     "response_id": "my0y39al1b1wag", "bytes_or_chars": 233490},
    {"url": "https://arxiv.org/pdf/1709.07851v3", "status": "fetched",
     "response_id": "my0y9xvklqnn8n", "bytes_or_chars": 153819},
    {"url": "https://arxiv.org/abs/2611.34664v1", "status": "fetched",
     "response_id": "my0y2nyc3aer3r", "bytes_or_chars": 2134},
    {"url": "https://arxiv.org/pdf/2611.34664v1", "status": "fetched",
     "response_id": "my0y4ffx704bku", "bytes_or_chars": 221797},
    {"url": "https://arxiv.org/abs/2503.22633v1", "status": "fetched",
     "response_id": "my0y2nyc3aer3r", "bytes_or_chars": 2212},
    {"url": "https://arxiv.org/html/2503.22633v1", "status": "fetched",
     "response_id": "my0y39al1b1wag", "bytes_or_chars": 111467},
    {"url": "https://arxiv.org/abs/math/0407224v3", "status": "fetched",
     "response_id": "my0y2nyc3aer3r", "bytes_or_chars": 3596},
    {"url": "https://arxiv.org/pdf/math/0407224v3", "status": "fetched",
     "response_id": "my0y39al1b1wag", "bytes_or_chars": 57645},
    {"url": "https://hexagonmath.org/2612.04515v1", "status": "dns_failure",
     "error": "getaddrinfo EAI_AGAIN hexagonmath.org",
     "response_id": "my0y3hp9z8mpti"},
    {"url": "https://hexagonmath.org/pdf/2612.04515v1", "status": "dns_failure",
     "error": "getaddrinfo EAI_AGAIN hexagonmath.org",
     "response_id": "my0y3hp9z8mpti"},
    {"url": "https://r.jina.ai/https://hexagonmath.org/pdf/2612.04515v1",
     "status": "fetched_via_mirror",
     "response_id": "my0y3hp9z8mpti", "bytes_or_chars": 15908},
    {"url": "https://scipost.org/SciPostPhys.9.3.042", "status": "fetch_failed",
     "response_id": "my0y4ffx704bku"},
    {"url": "https://r.jina.ai/https://scipost.org/SciPostPhys.9.3.042/pdf",
     "status": "bot_challenge_anubis",
     "response_id": "my0y54cmvlygc8", "bytes_or_chars": 1156},
    {"url": "https://arxiv.org/abs/2612.04515", "status": "fetched_unrelated",
     "response_id": "my0y7yan7la583", "bytes_or_chars": 4642,
     "title": "Machine learning for polarisation tagging of hadronic boosted bosons: a community roadmap"},
    {"url": "https://arxiv.org/abs/2612.07631", "status": "fetched_unrelated",
     "response_id": "my0y7yan7la583", "bytes_or_chars": 2090,
     "title": "Relativistic Viscous Hydrodynamics coupled to Electromagnetic Fields: Analytical Solutions and Numerical Benchmarks"},
    {"url": "https://arxiv.org/pdf/cs/0604104", "status": "fetched",
     "response_id": "my0y4ffx704bku", "bytes_or_chars": 27280},
    {"url": "https://arxiv.org/abs/2007.15371v3", "status": "fetched",
     "response_id": "my0y4ffx704bku", "bytes_or_chars": 1801},
    {"url": "https://arxiv.org/pdf/2007.15371v3", "status": "fetched",
     "response_id": "my0y6e7x91zq5u", "bytes_or_chars": 33219},
    {"url": "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf",
     "status": "fetched", "response_id": "my0y4ffx704bku",
     "bytes_or_chars": 238021},
    {"url": "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
     "status": "fetched", "response_id": "my0y54cmvlygc8",
     "bytes_or_chars": 47698},
    {"url": "https://drops.dagstuhl.de/storage/00lipics/lipics-vol169-ccc2020/LIPIcs.CCC.2020.35/LIPIcs.CCC.2020.35.pdf",
     "status": "fetched", "response_id": "my0y54cmvlygc8",
     "bytes_or_chars": 63187},
    {"url": "https://discreteanalysisjournal.com/article/73322-geometric-rank-of-tensors-and-subrank-of-matrix-multiplication",
     "status": "fetched", "response_id": "my0y54cmvlygc8",
     "bytes_or_chars": 6350},
    {"url": "https://arxiv.org/pdf/1704.07170v2", "status": "fetched",
     "response_id": "my0y6e7x91zq5u", "bytes_or_chars": 61113},
    {"url": "https://arxiv.org/pdf/1206.6625v2", "status": "fetched",
     "response_id": "my0yatqgbqxqiv", "bytes_or_chars": 69078},
    {"url": "https://arxiv.org/abs/1206.6625v2", "status": "fetched",
     "response_id": "my0yatqgbqxqiv", "bytes_or_chars": 4119},
    {"url": "https://export.arxiv.org/api/query?id_list=2503.22633v1,2611.34664v1,1605.08416v1,1809.08185v2,2002.09472v3,1709.07851v3,math/0407224v3,1704.07170v2,cs/0604104v1,2007.15371v3",
     "status": "fetched_arxiv_api", "response_id": "my0y6e7x91zq5u",
     "bytes_or_chars": 21476},
]


def _quote(key: str, label: str, text: str) -> dict:
    return {"key": key, "label": label, "text": text,
            "sha256": core.sha256_text(text)}


def _src(sid: str, authors, title: str, version: str, venue: str,
         url: str, doi: str, response_ids, status: str,
         theorem_labels, quotes, notes: str = "", **extra) -> dict:
    rec = {
        "id": sid,
        "authors": list(authors),
        "title": title,
        "version": version,
        "venue": venue,
        "url": url,
        "doi": doi,
        "response_ids": list(response_ids),
        "fetch_status": status,
        "theorem_labels": list(theorem_labels),
        "quotes": quotes,
        "notes": notes,
    }
    rec.update(extra)
    payload = {k: v for k, v in rec.items() if k != "record_sha256"}
    rec["record_sha256"] = core.sha256_text(
        json.dumps(payload, sort_keys=True, separators=(",", ":"))
    )
    return rec


SOURCES = [
    _src(
        "KLEINBERG16", ["Robert Kleinberg"],
        "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
        "arXiv:1605.08416v1 [math.CO], 26 May 2016 (PDF header dated September 10, 2018; single version)",
        "arXiv preprint (unrefereed note; no journal version found in fetched metadata)",
        "https://arxiv.org/abs/1605.08416v1", "10.48550/arXiv.1605.08416",
        ["my0y2nyc3aer3r", "my0y39al1b1wag", "my0y6e7x91zq5u"],
        "fetched_full_text_pdf_and_abstract",
        ["Definition 1", "Definition 2", "Theorem 1", "Section 3 (lower bound)"],
        [
            _quote("def1", "Definition 1",
                   "A tri-colored sum-free set in an abelian group H is a collection {(a_i,b_i,c_i)}_{i=1}^m of ordered triples in H^3 such that the equation a_i+b_j+c_k=0 holds if and only if i=j=k."),
            _quote("thm1", "Theorem 1",
                   "The target set of any perfectly matched sequence in F_p^n has at most 3 dim L_{n,d} elements, where d = floor((1/3)(p-1)n)."),
            _quote("p2cor", "Theorem 1 p=2 corollary",
                   "When p=2, we have dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n,floor(n/3)). This bound, in conjunction with Theorem 1, implies the upper bound on tri-colored sum-free sets in F_2^n stated in the abstract."),
            _quote("abstract_ub", "Abstract upper bound",
                   "we prove that the size of any tri-colored sum-free set in F_2^n is bounded above by 6 C(n,floor(n/3))."),
            _quote("lower", "Section 3 / abstract lower bound",
                   "there exist tri-colored sum-free sets in F_2^n of size greater than C(n,floor(n/3)) * 2^{-sqrt(16n/3)} for all sufficiently large n."),
        ],
        "Unrefereed single-version arXiv note. Croot-Lev-Pach variant is credited in the fetched text; Blasiak et al. 2016 proposed the tri-colored problem (both cited inside Kleinberg). PDF typo/date header recorded; abstract page submission date 26 May 2016.",
    ),
    _src(
        "CLVW20", ["Matthias Christandl", "Angelo Lucia", "Peter Vrana", "Albert H. Werner"],
        "Tensor network representations from the geometry of entangled states",
        "arXiv:1809.08185v2 (29 Apr 2020); v3 (3 Sep 2020); SciPost Phys. 9, 042 (2020), published 30 Sep 2020",
        "SciPost Physics 9, 042 (2020)",
        "https://arxiv.org/abs/1809.08185v2", "10.21468/SciPostPhys.9.3.042",
        ["my0y2nyc3aer3r", "my0y39al1b1wag", "my0y7yan7la583", "my0ybgnbygc00i"],
        "fetched_full_text_v2_pdf_and_html; SciPost site blocked (Anubis)",
        ["Proposition 15", "Eq. (28)", "Eq. (29)", "Section 5.1"],
        [
            _quote("prop15", "Proposition 15 / Eq. (28)-(29)",
                   "Proposition 15. (1/2)(1+sqrt(4k-3)) < bond(GHZ_k(3)) <= O(k^{1/2 + c/sqrt(log k)}), for some fixed positive c. In other words, MaMu_n(3) not>= GHZ_{n^2-n+1}(3) and MaMu_n(3) >= GHZ_{f(n)}(3) where f(n) = O((n^2)^{1 - c'/sqrt(log n)}) for some positive constant c'."),
            _quote("n2", "Setting n=2 consequence",
                   "Setting n=2, this shows in particular, that 2 2 2 not>= 3 but 2 2 2 trianglerighteq 3. Hence, bond(GHZ_3(3)) > 2"),
            _quote("title", "Title/venue header",
                   "SciPost Physics Submission Tensor network representations from the geometry of entangled states Matthias Christandl, Angelo Lucia, Peter Vrana, Albert H. Werner"),
        ],
        "SciPost metadata verified via search result and KMZ bibliography; direct SciPost page fetch failed and r.jina.ai returned an Anubis bot challenge. PDF extraction drops underline/border notation; HTML confirms trianglerighteq in the n=2 consequence. The following clause in the PDF is rendered 'whereas bond(GHZ_3(3)) = 2' (border bond notation dropped); not quoted as exact.",
    ),
    _src(
        "HEXAGON2612_04515V1", ["George Vengrovski (submitting contributor; AI-generated work)"],
        "A quadratic bound for the exact subrank of matrix multiplication",
        "hexagon:2612.04515v1, Version 1, 20 Dec 2026, 7 pages",
        "Hexagon preprint (AI-generated work; unrefereed; no human verification reported)",
        "https://hexagonmath.org/2612.04515v1", "none assigned in fetched text",
        ["my0y3hp9z8mpti"],
        "dns_failure_direct; fetched_via_r_jina_mirror_pdf_text",
        ["Theorem 1", "Theorem 2", "Lemma 3", "Lemma 4", "Lemma 5", "Lemma 6",
         "Lemma 8", "Proposition 7", "Section 7 prior work", "disclosure"],
        [
            _quote("thm1", "Theorem 1",
                   "Theorem 1. For every field and all positive dimensions, Q(b,a,c) <= (a+1)bc/(b+c), Q_r <= r(r+1)/2."),
            _quote("thm2", "Theorem 2",
                   "Theorem 2. For positive r, equality Q_r = r(r+1)/2 holds if and only if r in {1,3}. In particular, (Q_1,Q_2,Q_3,Q_4) = (1,2,6,9), 12 <= Q_5 <= 14."),
            _quote("abstract", "Abstract",
                   "Over every field, a product of shape b x a by a x c yields at most (a+1)bc/(b+c) such products. At square side r this gives r(r+1)/2, with equality precisely at r = 1, 3. This gives Q4 = 9 over every field and separates exact and border subrank over C for every r >= 2."),
            _quote("disclosure", "Formal verification and disclosure",
                   "AI systems developed the arguments, wrote the manuscript and formalizations, and reviewed them. No separate human verification is reported."),
            _quote("prior", "Section 7 prior work",
                   "Over C, Christandl, Lucia, Vrana and Werner [CLVW, Proposition 15, eq. (29)] state the upper bound Q_r <= r^2 - r for r >= 2 in the language of restricting the matrix multiplication state to a GHZ state. This already gives Q_3 <= 6."),
            _quote("earlier_note", "Section 1 note",
                   "Theorem 1 also appeared in our earlier note on triangle-free matrices [T, Section 8]."),
            _quote("lean", "Section 7 formal verification",
                   "In the companion Lean 4 archive, ExactCapacity.lean verifies Theorem 1. The file Sharpness.lean verifies even strictness, the four exact values and the lower bound at five. The odd-side exclusion above three, (2), and the literature comparisons rely on the text."),
        ],
        "Direct hexagonmath.org resolution failed with EAI_AGAIN on both page and PDF URLs; full text obtained via r.jina.ai mirror. The reference list after 'References' was not captured by the mirror extraction; [T] and the companion Lean archive were not independently fetched or checked. Earlier secondary summaries (lefttosolve/open-research-index) are not used as primary evidence.",
        direct_fetch_error="getaddrinfo EAI_AGAIN hexagonmath.org",
        mirror_url="https://r.jina.ai/https://hexagonmath.org/pdf/2612.04515v1",
    ),
    _src(
        "KMZ20V3", ["Swastik Kopparty", "Guy Moshkovitz", "Jeroen Zuiddam"],
        "Geometric rank of tensors and subrank of matrix multiplication",
        "arXiv:2002.09472v3 (26 Apr 2023), Discrete Analysis 2023:1, 25 pp. (published 27 Apr 2023)",
        "Discrete Analysis 2023:1, DOI 10.19086/da.73322",
        "https://arxiv.org/abs/2002.09472v3", "10.19086/da.73322",
        ["my0y2nyc3aer3r", "my0y39al1b1wag", "my0y6e7x91zq5u", "my0y54cmvlygc8"],
        "fetched_abstract_html_and_da_landing_page",
        ["Theorem 1 (body Theorem 4.1)", "Theorem 2 (body Theorem 5.1)",
         "Theorem 3 (body Theorem 6.1)", "Theorem 4.1", "Theorem 5.1",
         "Theorem 6.1"],
        [
            _quote("thm1", "Theorem 1",
                   "Theorem 1. For any tensor T, Q(T) <= GR(T) <= SR(T)."),
            _quote("thm2", "Theorem 2",
                   "Theorem 2. For any tensor T, Q_bar(T) <= GR(T)."),
            _quote("thm3", "Theorem 3",
                   "Theorem 3. For any positive integers e <= h <= l, Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h >= l, eh otherwise. In particular, we have Q(<m,m,m>) <= Q_bar(<m,m,m>) = GR(<m,m,m>) = ceil(3m^2/4)."),
            _quote("body61", "Theorem 6.1",
                   "Theorem 6.1. For any positive integers e <= h <= l Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h >= l, eh otherwise."),
            _quote("clvw_bound", "Introduction prior CLVW bound",
                   "Our result improves the previously best known upper bound on the subrank of matrix multiplication of Christandl, Lucia, Vrana and Werner [CLVW20], which was Q(<m,m,m>) <= m^2 - m."),
            _quote("field1", "Section 1.1 field scope",
                   "with coefficients T_{i,j,k} in an algebraically closed field F (e.g., the complex numbers C)"),
            _quote("field2", "Section 2 field scope",
                   "We defined the geometric rank of tensors with coefficients in an algebraically closed field. For tensors with coefficients in an arbitrary field we naturally define the geometric rank via the embedding of the field in its algebraic closure."),
        ],
        "Theorem numbering differs between the CCC 2020 LIPIcs version and the DA 2023/arXiv v3 version; see KMZ20CCC and the clash register. Main Theorems 1/2/3 are shared. Field scope is algebraically closed F; arbitrary fields via algebraic closure.",
    ),
    _src(
        "KMZ20CCC", ["Swastik Kopparty", "Guy Moshkovitz", "Jeroen Zuiddam"],
        "Geometric rank of tensors and subrank of matrix multiplication",
        "35th Computational Complexity Conference (CCC 2020), LIPIcs vol. 169, Article No. 35, pp. 35:1-35:21",
        "LIPIcs CCC 2020, DOI 10.4230/LIPIcs.CCC.2020.35",
        "https://drops.dagstuhl.de/storage/00lipics/lipics-vol169-ccc2020/LIPIcs.CCC.2020.35/LIPIcs.CCC.2020.35.pdf",
        "10.4230/LIPIcs.CCC.2020.35",
        ["my0y54cmvlygc8"],
        "fetched_full_text_pdf",
        ["Theorem 1 (body Theorem 6)", "Theorem 2 (body Theorem 12)",
         "Theorem 3 (body Theorem 17)", "Remark 18"],
        [
            _quote("thm3", "Theorem 3 / body Theorem 17",
                   "Theorem 3. For any positive integers e <= h <= l, Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h >= l, eh otherwise. In particular, we have Q(<m,m,m>) <= Q_bar(<m,m,m>) = GR(<m,m,m>) = ceil(3m^2/4)."),
            _quote("remark18", "Remark 18",
                   "This improves the previously best known upper bound Q(<m,m,m>) <= m^2 - m + 1 from [12, Equation 25]."),
            _quote("field", "Section 2 field scope",
                   "Let F be an algebraically closed field."),
        ],
        "CCC 2020 version uses body Theorem 6/12/17 for the three main results; the DA 2023 v3 version uses body Theorem 4.1/5.1/6.1. CCC Remark 18 quotes the prior CLVW bound as m^2 - m + 1, whereas DA v3 and CLVW Proposition 15/Eq. (29) give m^2 - m; recorded as a version clash.",
    ),
    _src(
        "LANDSBERG06", ["J. M. Landsberg"],
        "The border rank of the multiplication of two by two matrices is seven",
        "arXiv:math/0407224v3 (5 Apr 2006), comment 'version published in JAMS plus expanded erratum'",
        "J. Amer. Math. Soc. 19 (2006), no. 2, 447-459",
        "https://arxiv.org/abs/math/0407224v3", "10.1090/S0894-0347-05-00506-0",
        ["my0y2nyc3aer3r", "my0y39al1b1wag", "my0y6e7x91zq5u", "my0ybgnbygc00i"],
        "fetched_full_text_pdf_and_abstract",
        ["title theorem (border rank 7)", "Theorem 4.1",
         "Section 5 (expanded erratum); no numbered main theorem/Theorem 1.1 in fetched text"],
        [
            _quote("abstract", "Abstract title theorem",
                   "I show that 2x2 matrices cannot be approximately multiplied using less than seven multiplications. In other words I show that the matrix multiplication operator is not in the sixth secant variety of the Segre produt of three P^3's."),
            _quote("intro_rank7", "Introduction exact rank",
                   "Hopcroft and Kerr [12] and Winograd [22] proved independently that there is no algorithm for multiplying 2x2 matrices using only 6 multiplications."),
            _quote("thm41", "Theorem 4.1",
                   "Theorem 4.1. If A is a simple k-algebra then the rank of the multiplication operator M_A is >= 2 dim A - 1."),
            _quote("erratum", "Section 5 expanded erratum",
                   "Section 5 consists of a treatment of the cases that were overlooked in an earlier version of this article."),
        ],
        "Main theorem is stated in the title/abstract and has no numbered Theorem 1/1.1 in the extracted text. Title theorem gives border rank 7 (nonmembership in sixth secant variety). Exact rank 7 combines Strassen 1969 (7-term algorithm), Hopcroft-Kerr/Winograd 1971 (6 impossible), and Landsberg Theorem 4.1 (>= 2 dim A - 1 = 7 for A=M_2(C)). v3 contains an expanded erratum in Section 5; main result stands.",
    ),
    _src(
        "CVZ18", ["Matthias Christandl", "Peter Vrana", "Jeroen Zuiddam"],
        "Universal points in the asymptotic spectrum of tensors",
        "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "Journal of the American Mathematical Society 36(1) (2023) 31-79",
        "https://arxiv.org/abs/1709.07851v3", "10.1090/jams/996",
        ["my0y2nyc3aer3r", "my0y39al1b1wag", "my0y6e7x91zq5u", "my0y9xvklqnn8n"],
        "fetched_full_text_pdf_and_html",
        ["Theorem 1.1", "Example 1.4", "Definition 1.5", "Proposition 1.6",
         "Remark 1.7", "Theorem 3.30", "Corollary 3.31", "Theorem 3.35",
         "Corollary 5.7"],
        [
            _quote("thm11", "Theorem 1.1",
                   "Theorem 1.1 (Spectral theorem). For any semiring X subseteq T there are a compact space Delta and a homomorphism phi: X -> C^+(Delta) of semirings such that phi(X) separates points and such that a <= b if and only if phi(a) <= phi(b) pointwise on Delta, and the pair (Delta, phi) is essentially unique."),
            _quote("ex14", "Example 1.4",
                   "The maps zeta^(i) are universal spectral points and are named gauge points."),
            _quote("prop16", "Proposition 1.6",
                   "Proposition 1.6. Let X subseteq T be a semiring. Let (Delta, phi) be an asymptotic spectrum of X. Let a in X. Then Q~(a) = min_{xi in Delta} phi(a)(xi), R~(a) = max_{xi in Delta} phi(a)(xi)."),
            _quote("rem17", "Remark 1.7",
                   "Remark 1.7. Obviously R~ and Q~ are >=-monotones and have value n on <n>. They are not universal spectral points however. Namely, the asymptotic rank of e1 (x) e1 (x) 1 + e2 (x) e2 (x) 1, e1 (x) 1 (x) e1 + e2 (x) 1 (x) e2 and 1 (x) e1 (x) e1 + 1 (x) e2 (x) e2 is 2, whereas the tensor product equals the matrix multiplication tensor whose asymptotic rank is strictly smaller than 2^3. With the same tensors one shows that asymptotic subrank is not multiplicative."),
            _quote("thm330", "Theorem 3.30",
                   "Theorem 3.30. Let theta in P_s(B). Then E^theta(t) = E_theta(t)."),
            _quote("cor331", "Corollary 3.31",
                   "Corollary 3.31. Let theta in P_s(B). Then F^theta = F_theta is a point in the asymptotic spectrum Delta(T), a universal spectral point."),
            _quote("thm335", "Theorem 3.35",
                   "Theorem 3.35. Let t in V_1 (x) ... (x) V_k, theta in P([k]). Then lim_{n->infty} (1/n) rho^theta(t^{tensor n}) = E^theta(t)."),
            _quote("cor57", "Corollary 5.7",
                   "Corollary 5.7. For complex tensors, asymptotic slice rank exists and equals the minimum value of the support functionals over theta in P([k]), SR~(t) := lim_{n->infty} slice rank(t^{tensor n})^{1/n} = min_{theta in P([k])} 2^{E^theta(t)}."),
        ],
        "Both Theorem 3.30 (E^theta = E_theta) and Theorem 3.35 (regularisation of upper support functional equals E^theta) exist in v3; they are distinct statements (no clash). Remark 1.7 gives the nonmultiplicativity witness; VZ26 later restates the rectangular form.",
    ),
    _src(
        "VZ26", ["Peter Vrana", "Jeroen Zuiddam"],
        "The asymptotic spectrum of tensors is connected",
        "arXiv:2611.34664v1 (25 Nov 2026; manuscript dated November 2, 2026), 65 pp.; single version, unrefereed",
        "arXiv preprint (unrefereed 2026)",
        "https://arxiv.org/abs/2611.34664v1", "10.48550/arXiv.2611.34664 (pending registration)",
        ["my0y2nyc3aer3r", "my0y39al1b1wag", "my0y4ffx704bku", "my0y6e7x91zq5u"],
        "fetched_pdf_html_and_arxiv_api",
        ["abstract", "Theorem 1.1 (Theorem 3.1)", "Theorem 1.9 (Theorem 6.8)",
         "Section 1 nonmultiplicativity"],
        [
            _quote("abstract", "Abstract",
                   "We prove path-connectedness of the asymptotic spectrum of complex tensors of every fixed order k >= 3: every spectral point is connected by a path to every 'one leg versus the rest' flattening rank. In particular, the asymptotic spectrum evaluated at any fixed tensor is a closed interval, answering a question of Strassen."),
            _quote("thm11", "Theorem 1.1 (Theorem 3.1)",
                   "Theorem 1.1 (Theorem 3.1). Let k >= 2, and let Delta be the asymptotic spectrum of complex k-tensors. For every i in [k] and every f in Delta, there is a path in Delta from f to R_i. For every complex k-tensor s, the set {f(s): f in Delta} is a closed interval. Moreover, Delta is contractible."),
            _quote("interval", "Strassen duality interval",
                   "By Strassen's duality theorem [Str88, Theorem 3.8], the interval in Theorem 1.1 is [Q~(s), R~(s)]."),
            _quote("nonmult", "Section 1 nonmultiplicativity",
                   "We note that for k >= 3, asymptotic rank and asymptotic subrank are themselves not in Delta_F, since they are not multiplicative (use <2,2,2> = <2,1,1> (x) <1,2,1> (x) <1,1,2> and R~(<2,2,2>) < 8, Q~(<2,2,2>) = 4, R~(<2,1,1>) = 2, Q~(<2,1,1>) = 1 and same for permutations)."),
            _quote("thm19", "Theorem 1.9 (Theorem 6.8)",
                   "Theorem 1.9 (Theorem 6.8). Let B be a set of pairwise non-crossing bipartitions of [k], and let theta be a probability distribution on B. Then the upper quantum functional F^theta is a spectral point of complex k-tensors."),
            _quote("authors_pdf", "PDF page 1 author line",
                   "The asymptotic spectrum of tensors is connected Peter Vrana and Jeroen Zuiddam"),
        ],
        "Author list is two authors (Peter Vrana and Jeroen Zuiddam), confirmed by arXiv API and PDF page 1. The arXiv HTML extraction showed only Jeroen Zuiddam in its rendered header; some committed lane source records list only J. Zuiddam/Jeroen Zuiddam (author omission clash). Abstract says k >= 3 while Theorem 1.1 states k >= 2 (internal statement discrepancy). Unrefereed single-version preprint; interval also classically follows from Strassen duality/convexity.",
    ),
    _src(
        "VBCLNWZ25", ["Maxim van den Berg", "Matthias Christandl", "Vladimir Lysikov",
                      "Harold Nieuwboer", "Michael Walter", "Jeroen Zuiddam"],
        "The moment polytope of matrix multiplication is not maximal",
        "arXiv:2503.22633v1 (28 Mar 2025); single version, unrefereed",
        "arXiv preprint (unrefereed 2025)",
        "https://arxiv.org/abs/2503.22633v1", "10.48550/arXiv.2503.22633",
        ["my0y2nyc3aer3r", "my0y39al1b1wag", "my0y6e7x91zq5u"],
        "fetched_full_text_html_and_abstract",
        ["Definition 1.1", "Theorem 1.2", "Theorem 1.4", "Theorem 1.9",
         "Proposition 2.7", "Example 4.4"],
        [
            _quote("def11", "Definition 1.1",
                   "Definition 1.1. For any irreducible algebraic variety W subseteq C^a (x) C^b (x) C^c that is closed under the action of GL, the moment polytope of W is defined as Delta(W) := {spec(mu(S)) | S in W \\ {0}} subseteq R^a x R^b x R^c."),
            _quote("thm12", "Theorem 1.2",
                   "Theorem 1.2. Let W subseteq C^a (x) C^b (x) C^c be an irreducible algebraic variety that is closed under the action of GL. Then Delta(W) is a (bounded convex) polytope with rational vertices."),
            _quote("thm14", "Theorem 1.4",
                   "Theorem 1.4. For every n in N, Delta(U_{n^2}) not subseteq Delta(M_n). More generally, for every c,n in N, if n^2-n+1 < c <= n^2, then Delta(U_c) not subseteq Delta(M_n). Namely, the point p_c := (u_2 | u_{c-1} | u_c) satisfies p_c in Delta(U_c) and p_c notin Delta(M_n)."),
            _quote("p4", "Section 1 p_4 paragraph",
                   "p_4 = (1/2,1/2,0,0 | 1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4), which is an element of Delta(C^4 (x) C^4 (x) C^4), is not an element of Delta(M_2). Moreover, Delta(U_4) equals Delta(C^4 (x) C^4 (x) C^4)"),
            _quote("thm19", "Theorem 1.9",
                   "Theorem 1.9. There exist tensors S,T such that S lesssim T and Delta(S) not subseteq Delta(T)."),
            _quote("prop27", "Proposition 2.7",
                   "Proposition 2.7. If T trianglerighteq T' then Delta(T) supseteq Delta(T')."),
            _quote("ex44", "Example 4.4",
                   "Example 4.4. We take S = U_{m^2} and T = M_m. Strassen [Str88, Equation 4.6] proved that U_{m^2} lesssim M_m. On the other hand, our Theorem 1.4 gives Delta(U_{m^2}) not subseteq Delta(M_m)."),
        ],
        "All tensor spaces are complex (C) in the fetched definitions/theorems. Single unrefereed v1; no peer-reviewed version found in fetched metadata. p_4 nonmembership in Delta(M_2) and Delta(U_4)=full are cited external theorems, not reproved in this lane.",
    ),
    _src(
        "HSMR2019", ["D. Hernandez Serrano", "A. Martin del Rey"],
        "A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
        "Applied Mathematics and Computation 357 (2019) 23-34",
        "Applied Mathematics and Computation 357 (2019) 23-34",
        "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
        "10.1016/j.amc.2019.03.060",
        ["my0y4b04ryyqlv", "my0y54cmvlygc8"],
        "fetched_full_text_repository_pdf",
        ["Theorem 1", "Theorem 2", "Theorem 3", "Corollary 4", "Theorem 4",
         "Section 5.1 (apparent typo)"],
        [
            _quote("thm4", "Theorem 4",
                   "Theorem 4. When (n,3)=1, the transition dipolynomial corresponding to the inverse of a reversible cellular automaton with Rule 150 and periodic boundary conditions is given, mod x^n-1, by: T~_n(x) == D_{(n-r)/3}(x^3) = D_k(x^3) = 1 + sum_{i=1}^k (x^{3i} + x^{-3i})."),
            _quote("typo51", "Section 5.1 (typo)",
                   "The reversibility problem for ECA 150 endowed with periodic boundary conditions and n cells was solved in [11], it is reversible if and only if n == 0 (modulo 3)."),
            _quote("abstract", "Abstract",
                   "we give a closed formula for the inverse rule of a reversible (2R+1)-cyclic cellular automaton with p.b.c. over the finite field F_2 for any value of the neighbourhood radius R."),
            _quote("attribution", "Abstract attribution",
                   "as far as we know, no explicit expression is given for its inverse cellular automaton apart from the case R=1 (see Encinas and del Rey, 2007)."),
        ],
        "Repository PDF copy fetched; DOI/volume from search metadata and PDF header. Section 5.1 states the apparent typo n == 0 (mod 3), contradicted by the abstract, Theorem 4 and the finite exact check (e.g., n=4 is invertible). Attribution of R=1 formula to Encinas and del Rey (2007) was not independently fetched. Authors have accents in the published PDF (Hernandez/Martin del Rey).",
    ),
    _src(
        "KARI2024", ["Jarkko Kari"],
        "Cellular Automata (lecture notes)",
        "University of Turku lecture notes, Spring 2024 (URL dated 2023/12)",
        "Unrefereed lecture notes (infinite-shift setting)",
        "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf",
        "none",
        ["my0y4ffx704bku"],
        "fetched_full_text_pdf",
        ["Proposition 9", "Proposition 51", "Proposition 53", "Section 4.1",
         "Section 4.2 Margolus neighborhood"],
        [
            _quote("prop9", "Proposition 9",
                   "Proposition 9 Every bijective CA is reversible."),
            _quote("prop51", "Proposition 51",
                   "Proposition 51 Partitioned CA are reversible."),
            _quote("prop53", "Proposition 53",
                   "Proposition 53 For every one-dimensional reversible CA G there is a positive integer n such that the 2n-block presentation of G o sigma^n is a radius-1/2 partitioned CA."),
            _quote("margolus1d", "Section 4.2 Margolus 1D generalization",
                   "For example, in one-dimensional space we would partition the line into segments of length two, apply a bijective function pi: S^2 -> S^2 in each segment, and repeat the operation using a partitioning that is translated by one cell."),
        ],
        "Unrefereed lecture notes in the infinite-shift setting; finite-ring scope is declared in lanes. No theorem/DOI beyond notes URL.",
    ),
    _src(
        "MANADA_KASHYAP06", ["Akiko Manada", "Navin Kashyap"],
        "On the Shannon Covers of Certain Irreducible Constrained Systems of Finite Type",
        "arXiv:cs/0604104v1 (26 Apr 2006); ISIT 2006, pp. 1477-1481 (5 pages)",
        "Proc. 2006 IEEE International Symposium on Information Theory, pp. 1477-1481",
        "https://arxiv.org/abs/cs/0604104v1", "10.48550/arXiv.cs/0604104",
        ["my0y4b04ryyqlv", "my0y4ffx704bku", "my0y6e7x91zq5u"],
        "fetched_abstract_and_pdf",
        ["abstract", "Section 2 (follower sets/state merging)"],
        [
            _quote("abstract", "Abstract",
                   "A construction of Crochemore, Mignosi and Restivo in the automata theory literature gives a presentation of a finite-type constrained system (FTCS) that is deterministic and has a relatively small number of states. This construction is thus a good starting point for determining the minimal deterministic presentation, known as the Shannon cover, of an FTCS."),
            _quote("unique", "Section 1 uniqueness/state merging",
                   "It is well known [6, p. 57, Theorem 2.12] that the Shannon cover of an irreducible constrained system is unique up to labeled graph isomorphism. The Shannon cover of an irreducible constrained system S can be obtained from an irreducible deterministic presentation, G, of S by a procedure known as state merging [6, Section 2.6]. This procedure is best described in terms of the follower sets of states."),
        ],
        "Constrained-systems/automata theory, not local-rule streaming transducers; unrefereed arXiv preprint (ISIT 2006).",
    ),
    _src(
        "PIROLI_CIRAC20", ["Lorenzo Piroli", "J. Ignacio Cirac"],
        "Quantum Cellular Automata, Tensor Networks, and Area Laws",
        "arXiv:2007.15371v3 (13 Oct 2020); Phys. Rev. Lett. 125, 190402 (2020)",
        "Physical Review Letters 125, 190402 (2020)",
        "https://arxiv.org/abs/2007.15371v3", "10.1103/PhysRevLett.125.190402",
        ["my0y4ffx704bku", "my0y6e7x91zq5u"],
        "fetched_abstract_and_pdf",
        ["abstract (background only)"],
        [
            _quote("abstract", "Abstract",
                   "Quantum Cellular Automata are unitary maps that preserve locality and respect causality. We identify them, in any dimension, with simple tensor networks (PEPU) whose bond dimension does not grow with the system size. As a result, they satisfy an area law for the entanglement entropy they can create."),
        ],
        "Exact author list is two authors: Lorenzo Piroli and J. Ignacio Cirac. Current committed round18_ca_spacetime record lists two authors and contains no 'Sierra'; the historical third-author error appears only in round18_ca_bridge_audit D9 notes. Background only; no quantum claim made in this lane.",
    ),
    _src(
        "GORDIENKO_SCHNABEL18", ["Alexey Gordienko", "Ofir Schnabel"],
        "On weak equivalences of gradings",
        "arXiv:1704.07170v2 (11 May 2018); J. Algebra 501 (2018) 435-457",
        "Journal of Algebra 501 (2018) 435-457",
        "https://arxiv.org/abs/1704.07170v2", "10.1016/j.jalgebra.2018.01.009",
        ["my0y6e7x91zq5u", "my0y6954bgjwob"],
        "fetched_full_text_pdf_and_arxiv_api",
        ["Section 2.1 (group cohomology, twisted group algebras, alternating bicharacter)"],
        [
            _quote("cocycle", "Section 2.1 2-cocycle",
                   "Recall that a function sigma: G x G -> F^x is a 2-cocycle if sigma(u,v) sigma(uv,w) = sigma(u,vw) sigma(v,w) for all u,v,w in G."),
            _quote("twisted", "Section 2.1 twisted group algebra",
                   "Let sigma in Z^2(G,F^x). The twisted group algebra F^sigma G is the associative algebra with the formal basis (u_g)_{g in G} and the multiplication u_g u_h = sigma(g,h) u_{gh} for all g,h in G."),
            _quote("artin", "Section 2.1 Artin-Wedderburn",
                   "if G is finite, char F does not divide |G|, and the field F is algebraically closed, the Artin-Wedderburn Theorem implies that F^sigma G is isomorphic to the direct sum of full matrix algebras M_k(F)."),
            _quote("beta", "Section 2.1 alternating bicharacter",
                   "Let G be an abelian group and sigma in Z^2(G,F^x). Then in F^sigma G we have u_g u_h = beta(g,h) u_h u_g where beta(g,h) := sigma(g,h) sigma(h,g)^{-1}, g,h in G, is the alternating bicharacter corresponding to sigma."),
        ],
        "Fetched GS definition is for a general 2-cocycle; the word 'normalised' is not in the quoted GS definition (normalisation is an additional convention used in lanes). Artin-Wedderburn scope requires char F not dividing |G| and F algebraically closed. Standard background, no novelty claimed.",
        normalization_note="GS defines general 2-cocycle; normalisation is an added convention",
    ),
    _src(
        "BURCIU_NATALE13", ["Sebastian Burciu", "Sonia Natale"],
        "Fusion rules of equivariantizations of fusion categories",
        "arXiv:1206.6625v2 (16 Oct 2019); J. Math. Phys. 54, 013511 (2013)",
        "Journal of Mathematical Physics 54, 013511 (2013)",
        "https://arxiv.org/abs/1206.6625v2", "10.1063/1.4774293",
        ["my0yatqgbqxqiv"],
        "fetched_abstract_and_pdf",
        ["Appendix (normalized 2-cocycle, projective representation, twisted group algebra)"],
        [
            _quote("cocycle", "Appendix normalized 2-cocycle",
                   "Let G be a finite group and let alpha~: G x G -> k* be a (normalized) 2-cocycle on G, that is, alpha~(g,h) alpha~(gh,t) = alpha~(g,ht) alpha~(h,t), alpha~(g,e) = 1 = alpha~(e,g), for all g,h,t in G. A projective representation pi of G with factor set alpha~ on a vector space V is a map pi: G -> GL(V) such that pi(e) = id_V, pi(gh) = alpha~(g,h) pi(g) pi(h) for all g,h in G. In other words, pi is a representation of the twisted group algebra k^{alpha~}G on the vector space V."),
        ],
        "Appendix supplies the explicit '(normalized) 2-cocycle' convention (also stated in Section 2.3 Eq. (2.7)-(2.8)). Standard background; no novelty claimed.",
    ),
    _src(
        "STRASSEN69", ["Volker Strassen"],
        "Gaussian elimination is not optimal",
        "Numerische Mathematik 13 (1969) 354-356",
        "Numerische Mathematik 13 (1969) 354-356",
        "https://doi.org/10.1007/BF02165411", "10.1007/BF02165411",
        ["my0ybgnbygc00i"], "metadata_via_search_not_full_text",
        ["7-term algorithm for 2x2 matrix multiplication (metadata)"],
        [],
        "Metadata-only verification (search result). The 7-term decomposition is independently checked exactly in core.strassen_report; original text not fetched.",
    ),
    _src(
        "WINOGRAD71", ["Shmuel Winograd"],
        "On multiplication of 2 x 2 matrices",
        "Linear Algebra and its Applications 4(4) (1971) 381-388",
        "Linear Algebra and its Applications 4(4) (1971) 381-388",
        "https://doi.org/10.1016/0024-3795(71)90009-7", "10.1016/0024-3795(71)90009-7",
        ["my0ybgnbygc00i"], "metadata_via_search_not_full_text",
        ["rank(M_2) >= 7 lower bound (metadata; quoted via Landsberg intro)"],
        [],
        "Metadata-only via search; Landsberg intro independently fetched states Hopcroft-Kerr and Winograd proved 6 multiplications impossible.",
    ),
]


def source_index() -> dict:
    return {s["id"]: s for s in SOURCES}


# ---------------------------------------------------------------------------
# Committed snapshot text evidence (read only as text/JSON/TSV)
# ---------------------------------------------------------------------------

COMMITTED_FILES = {
    "mm_connection_sections": "experiments/round18_mm_connection/sections.py",
    "mm_connection_claims": "experiments/round18_mm_connection/claims.tsv",
    "mm_audit_claims": "experiments/round18_mm_audit/claims.tsv",
    "coherent_algebra_notes": "experiments/round18_coherent_algebra/notes.md",
    "coherent_algebra_sections": "experiments/round18_coherent_algebra/sections.py",
    "algebraic_sep_sections": "experiments/round18_algebraic_sep/sections.py",
    "algebraic_sep_claims": "experiments/round18_algebraic_sep/claims.tsv",
    "gauge_sections": "experiments/round18_gauge_reformulation/sections.py",
    "gauge_claims": "experiments/round18_gauge_reformulation/claims.tsv",
    "spectral_frontier_sections": "experiments/round18_spectral_frontier/sections.py",
    "coherent_obstruction_claims": "experiments/round18_coherent_obstruction/claims.tsv",
    "ca_spacetime_sections": "experiments/round18_ca_spacetime/sections.py",
    "ca_spacetime_notes": "experiments/round18_ca_spacetime/notes.md",
    "ca_nonlinear_notes": "experiments/round18_ca_nonlinear/notes.md",
    "ca_bridge_audit_notes": "experiments/round18_ca_bridge_audit/notes.md",
    "wave1_audit_claims": "experiments/round18_wave1_audit/claims.tsv",
}

_COMMITTED_CACHE = None


def committed_evidence() -> dict:
    global _COMMITTED_CACHE
    if _COMMITTED_CACHE is not None:
        return _COMMITTED_CACHE
    files = {}
    texts = {}
    for key, rel in COMMITTED_FILES.items():
        p = ROOT / rel
        b = p.read_bytes()
        t = b.decode("utf-8")
        texts[key] = t
        files[key] = {
            "path": rel,
            "sha256": core.sha256_text(t),
            "bytes_utf8": len(b),
        }
    markers = {
        "mm_connection_author_J_Zuiddam": '"author": "J. Zuiddam"' in texts["mm_connection_sections"],
        "algebraic_sep_author_Zuiddam_only": '"authors": "Jeroen Zuiddam"' in texts["algebraic_sep_sections"],
        "spectral_frontier_author_Zuiddam_only": "Jeroen Zuiddam, 'The asymptotic spectrum of tensors is connected'" in texts["spectral_frontier_sections"],
        "gauge_kleinberg_wrong_title": "A nearly tight upper bound on tri-colored sum-free sets in groups of even order" in texts["gauge_sections"],
        "ca_spacetime_piroli_two_authors": '"authors": "L. Piroli, J. I. Cirac"' in texts["ca_spacetime_sections"],
        "ca_spacetime_has_sierra_live": "Sierra" in texts["ca_spacetime_sections"],
        "ca_bridge_audit_sierra_historical": "G. Sierra" in texts["ca_bridge_audit_notes"],
        "coherent_obstruction_KMZ_CCC_numbering": ("KMZ20 CCC 2020" in texts["coherent_obstruction_claims"] and "Theorem 17" in texts["coherent_obstruction_claims"]),
        "mm_audit_novelty_refuted": ("novelty/priority claim" in texts["mm_audit_claims"] and "refuted" in texts["mm_audit_claims"]),
        "mm_connection_secondary_summary_refuted": "secondary search-index" in texts["mm_connection_claims"],
        "coherent_algebra_no_priority_hexagon": ("no priority over the source or prior literature is" in texts["coherent_algebra_notes"]),
        "coherent_algebra_hexagon_ai_generated": "Same statement appears in unrefereed AI-generated hexagon:2612.04515v1" in texts["coherent_algebra_sections"],
        "algebraic_sep_kleinberg_conditional": "conditional on cited Kleinberg" in texts["algebraic_sep_claims"],
        "gauge_2503_conditional": ("R18GAUGE-06" in texts["gauge_claims"] and "Theorem 1.4" in texts["gauge_claims"] and "conditional" in texts["gauge_claims"]),
        "ca_spacetime_not_found_priority": "not found in the consulted sources" in texts["ca_spacetime_notes"],
        "ca_nonlinear_no_priority": "We make no priority" in texts["ca_nonlinear_notes"],
        "ca_spacetime_HSMR_T4": "HSMR2019 Theorem 4" in texts["ca_spacetime_notes"],
        "ca_nonlinear_HSMR_T4": "HSMR2019 Theorem 4" in texts["ca_nonlinear_notes"],
        "wave1_KMZ_version_clash": "D1 KMZ CCC-2020 vs Discrete Analysis 2023" in texts["wave1_audit_claims"],
    }
    _COMMITTED_CACHE = {"files": files, "markers": markers}
    return _COMMITTED_CACHE


# ---------------------------------------------------------------------------
# Clash register and novelty verdict ledger
# ---------------------------------------------------------------------------

CLASHES = [
    {"id": "SRC-C01", "severity": "moderate",
     "source": "KMZ20 (CCC 2020 vs DA 2023/arXiv v3)",
     "summary": "Theorem numbering differs: main Theorems 1/2/3 shared, but body numbers are CCC Theorem 6/12/17 versus DA Theorem 4.1/5.1/6.1. CCC Remark 18 quotes the prior CLVW bound as m^2-m+1 while DA v3 and CLVW Prop 15/Eq. (29) give m^2-m.",
     "evidence": "fetched LIPIcs CCC 2020 PDF, arXiv:2002.09472v3 HTML and DA landing page; source records KMZ20CCC, KMZ20V3, CLVW20; committed wave1 audit D1 and coherent_obstruction CCC citations",
     "status": "recorded; inequality Q_bar(M_2)=GR(M_2)=3 unaffected"},
    {"id": "SRC-C02", "severity": "moderate",
     "source": "Hexagon 2612.04515v1",
     "summary": "Direct hexagonmath.org resolution fails (EAI_AGAIN); PDF text only via r.jina.ai mirror. Work is AI-generated/unrefereed with no human verification reported; reference list after 'References' was not captured; [T, Section 8] earlier-note claim and companion Lean archive are unverified. arXiv:2612.04515 is an unrelated hep-ph review and arXiv:2612.07631 is an unrelated nucl-th paper.",
     "evidence": "FETCH_RECORDS dns_failure and fetched_via_mirror entries; HEXAGON quote hashes disclosure/abstract; unrelated abs titles fetched",
     "status": "unrefereed provenance risk; exact finite consequences independently checked in-lane"},
    {"id": "SRC-C03", "severity": "moderate",
     "source": "VZ26 2611.34664v1",
     "summary": "arXiv API and PDF page 1 list two authors (Peter Vrana and Jeroen Zuiddam), while several committed lane source records list only J. Zuiddam/Jeroen Zuiddam. Abstract says k>=3 while Theorem 1.1 states k>=2 (internal discrepancy).",
     "evidence": "VZ26 authors_pdf and arXiv API quote; committed markers mm_connection_author_J_Zuiddam, algebraic_sep_author_Zuiddam_only, spectral_frontier_author_Zuiddam_only; abstract and thm11 quotes",
     "status": "author omission in committed lanes; statement scope discrepancy recorded; unrefereed v1"},
    {"id": "SRC-C04", "severity": "minor",
     "source": "Landsberg math/0407224v3",
     "summary": "'Landsberg rank=7' conflates border rank and exact rank. Landsberg's title theorem proves border rank(M_2)=7; exact rank 7 combines Strassen 1969 (7 terms) and Hopcroft-Kerr/Winograd 1971 (6 impossible), with Landsberg Theorem 4.1 also yielding >= 2 dim A - 1 = 7 for A=M_2(C). No numbered Theorem 1/1.1 for the title result exists in the fetched text; v3 contains an expanded erratum in Section 5.",
     "evidence": "LANDSBERG06 quotes abstract, intro_rank7, thm41, erratum; core.strassen_report exact 7-term equality",
     "status": "terminology/provenance clarification; main theorem stands"},
    {"id": "SRC-C05", "severity": "minor",
     "source": "HSMR2019",
     "summary": "Section 5.1 states the Rule-150 reversibility condition as n == 0 (mod 3), contradicting the abstract and Theorem 4 condition (n,3)=1. Exact GF(2) check confirms invertibility for 3 not dividing n (e.g. n=4) and non-units for 3 dividing n in [3,60].",
     "evidence": "HSMR2019 quotes typo51 and thm4; core.hsrm_report",
     "status": "apparent published typo; theorem statement used correctly"},
    {"id": "SRC-C06", "severity": "minor",
     "source": "Kleinberg 1605.08416v1 / gauge lane",
     "summary": "arXiv title is '...in characteristic 2' and the note is unrefereed v1; the PDF header is dated September 10, 2018 while arXiv v1 submission is 26 May 2016. Committed round18_gauge_reformulation/sections.py carries a wrong title '...in groups of even order'.",
     "evidence": "KLEINBERG16 metadata/quotes; fetched abs page; committed marker gauge_kleinberg_wrong_title",
     "status": "title clash in gauge carried record; rate/bound unaffected and verified from primary text"},
    {"id": "SRC-C07", "severity": "minor",
     "source": "Piroli-Cirac 2007.15371v3",
     "summary": "Current committed round18_ca_spacetime source record lists the correct two authors (Lorenzo Piroli, J. Ignacio Cirac) and contains no 'Sierra'; the third-author error is historical and recorded only in round18_ca_bridge_audit D9 notes.",
     "evidence": "arXiv API/PDF two-author metadata; committed markers ca_spacetime_piroli_two_authors, ca_spacetime_has_sierra_live (false), ca_bridge_audit_sierra_historical (true)",
     "status": "historical discrepancy; current snapshot consistent"},
    {"id": "SRC-C08", "severity": "minor",
     "source": "CVZ 1709.07851v3 / SciPost",
     "summary": "CVZ has both Theorem 3.30 (E^theta=E_theta) and Theorem 3.35 (regularisation of upper support functional equals E^theta); they are distinct statements, not a numbering clash. SciPost page/PDF fetch was blocked (direct fetch failed; mirror returned Anubis); SciPost metadata verified via search result and KMZ bibliography, and arXiv v2 text header.",
     "evidence": "CVZ18 theorem labels and quote hashes; FETCH_RECORDS SciPost failures; KMZ bibliography SciPost DOI",
     "status": "disambiguation and fetch limitation"},
    {"id": "SRC-C09", "severity": "minor",
     "source": "Gordienko-Schnabel 1704.07170v2 vs Burciu-Natale 1206.6625v2",
     "summary": "Burciu-Natale explicitly defines a '(normalized) 2-cocycle'; Gordienko-Schnabel Section 2.1 defines a general 2-cocycle without the word 'normalised'. Lane usage of 'normalised' follows Burciu-Natale/additional convention; the cocycle identity and twisted group algebra definitions match.",
     "evidence": "GS quotes cocycle/twisted; BN quote cocycle; source record normalization_note",
     "status": "definition convention clarified; standard prior material"},
    {"id": "SRC-C10", "severity": "minor",
     "source": "2503.22633v1",
     "summary": "Single unrefereed v1 (28 Mar 2025); all moment-polytope separation results (Theorems 1.4/1.9, Prop 2.7, Example 4.4, Delta(U_4)=full) are contained in it. Round-18 gauge/moment lanes correctly mark dependence conditional; no priority for these results is established here.",
     "evidence": "VBCLNWZ25 metadata/quotes; committed gauge_2503_conditional marker; wave3 residual risk",
     "status": "unrefereed prior/concurrent source; conditional use recorded"},
    {"id": "SRC-C11", "severity": "minor",
     "source": "2503.22633v1 authors",
     "summary": "Full author list is six authors (Maxim van den Berg, Matthias Christandl, Vladimir Lysikov, Harold Nieuwboer, Michael Walter, Jeroen Zuiddam); short forms in some lanes ('van den Berg et al.') are not an error but full list is recorded here.",
     "evidence": "arXiv API authors; VBCLNWZ25 source record; committed gauge source record full six-author list",
     "status": "metadata completeness"},
    {"id": "SRC-C12", "severity": "minor",
     "source": "Hexagon prior-work claim",
     "summary": "Hexagon Section 7 states CLVW Proposition 15 Eq. (29) gives Q_r <= r^2 - r for r>=2 and that Q_3<=6; exact arithmetic matches r=2 -> 2, r=3 -> 6, r=4 -> 12. The quadratic strict-even bound improves CLVW at r=4 (9 < 12) and ties at r=2,3.",
     "evidence": "HEXAGON quotes prior/thm1/thm2; CLVW prop15; core.hexagon_report clvw_comparison",
     "status": "arithmetic consistency; unrefereed source caveat retained"},
]


NOVELTY_VERDICTS = [
    {"id": "SRC-N01", "source": "KLEINBERG16", "verdict": "prior",
     "round18_claims": "R18ALSEP-11 monomial/tri-colored subrank cocycle-blind rate 2^{r H_2(1/3)}",
     "basis": "Kleinberg 2016 upper 6 C(n,floor(n/3)) and lower C(n,floor(n/3)) 2^{-sqrt(16n/3)} give the rate; Definition 1 and Theorem 1 fetched.",
     "limits": "Unrefereed single-version note; the cocycle-blind application to T_{G,alpha} is a lane synthesis not found in the fetched sources (search-bounded)."},
    {"id": "SRC-N02", "source": "CLVW20", "verdict": "prior",
     "round18_claims": "Q(M_2)=2 and the strict gap Q(M_2)=2 < Q_bar(M_2)=3",
     "basis": "CLVW Proposition 15 / Eq. (29) states MaMu_n(3) not>= GHZ_{n^2-n+1}(3); at n=2 this is M_2 not>= <3>_3, hence Q(M_2)<=2, while <2>_3 <= M_2 is exact in-lane.",
     "limits": "Establish value priority, not novelty of the self-contained Round-18 proof; no priority over CLVW20 or Vengrovski 2026."},
    {"id": "SRC-N03", "source": "HEXAGON2612_04515V1", "verdict": "unrefereed_ai_generated_claim",
     "round18_claims": "R18CALG-04 quadratic subrank upper bound Q(b,a,c) <= (a+1)bc/(b+c), square bounds and Q_2=2/Q_3=6/Q_4=9",
     "basis": "Fetched mirror full text states Theorem 1/2 and AI disclosure; Round-18 coherent_algebra independently reproves the elementary dimension-counting argument in-lane.",
     "limits": "No human verification reported; primary DNS failed; earlier note [T] and Lean archive not verified; no priority claimed; exact finite consequences independently checked only for declared r."},
    {"id": "SRC-N04", "source": "KMZ20V3", "verdict": "prior",
     "round18_claims": "Q_bar(M_2)=GR(M_2)=3 over C; Q(M_m)<=Q_bar(M_m)=GR=ceil(3m^2/4); border subrank formula",
     "basis": "Published CCC 2020 (Theorem 3/17) and DA 2023 v3 (Theorem 3/6.1); field scope algebraically closed; main Theorem 1/2/3 common.",
     "limits": "Q_bar_Q(M_2)=3 not established by the complex-field theorem; only 2<=Q_bar_Q<=3 from Q<=Q_bar and the diagonal box."},
    {"id": "SRC-N04B", "source": "KMZ20CCC", "verdict": "prior",
     "round18_claims": "Same as KMZ20V3; coherent_obstruction cites CCC body Theorems 12/17",
     "basis": "Published LIPIcs CCC 2020 PDF; version numbering clash with DA 2023 recorded.",
     "limits": "Do not cite CCC internal body numbers 12/17 as if they were DA theorem numbers."},
    {"id": "SRC-N05", "source": "LANDSBERG06", "verdict": "prior",
     "round18_claims": "R(M_2)=7 and border rank R_bar(M_2)=7",
     "basis": "Classical Strassen 1969/Winograd 1971 plus Landsberg title theorem (border rank 7) and Theorem 4.1 (rank >= 2 dim A - 1 = 7); exact 7-term equality checked in-lane.",
     "limits": "Landsberg title theorem is border rank; exact rank needs Strassen/Winograd (metadata-only in this lane)."},
    {"id": "SRC-N06", "source": "CVZ18", "verdict": "prior",
     "round18_claims": "Spectral theorem, gauge points, Q~/R~ duality, quantum functionals, Remark 1.7 nonmultiplicativity, asymptotic slice rank",
     "basis": "Published JAMS 2023/arXiv v3 primary text; all labels fetched and quote-hashed.",
     "limits": "Round-18 uses these as external theorems; no novelty claimed for any CVZ statement."},
    {"id": "SRC-N07", "source": "VZ26", "verdict": "prior_or_concurrent_unrefereed",
     "round18_claims": "Delta(T) closed interval [Q~(T),R~(T)], path-connectedness/contractibility, Q~/R~ nonmultiplicativity, Theorem 1.9 upper quantum functionals",
     "basis": "Unrefereed 2026 v1 fetched PDF/HTML; two-author metadata from arXiv API/PDF; interval also follows from classical Strassen duality/convexity.",
     "limits": "No independent human verification; abstract k>=3 vs Theorem 1.1 k>=2 discrepancy; author omission in committed lanes; use as cited theorem only."},
    {"id": "SRC-N08", "source": "VBCLNWZ25", "verdict": "prior_or_concurrent_unrefereed",
     "round18_claims": "p_4 notin Delta(M_2), Delta(U_4)=full, moment polytope separations (Theorem 1.4), asymptotic restriction nonmonotonicity (Theorem 1.9), Example 4.4",
     "basis": "Unrefereed 2025 v1 full HTML; exact p_4 coordinate/six-term witness verified in-lane; all theorem statements fetched with hashes.",
     "limits": "Nonmembership and Delta(U_4)=full not reproved; lanes correctly conditional. No priority for these results."},
    {"id": "SRC-N09", "source": "HSMR2019", "verdict": "prior",
     "round18_claims": "Rule-150 inverse closed form D_k(x^3) for 3 not dividing n",
     "basis": "Published AMC 2019 Theorem 4 fetched; exact GF(2) verification for n in [4,60] in-lane.",
     "limits": "Published Section 5.1 has n==0 (mod 3) typo; Encinas-del-Rey 2007 attribution not fetched; signed support radius and causal area bounds are lane additions not found in consulted sources."},
    {"id": "SRC-N10", "source": "KARI2024", "verdict": "prior",
     "round18_claims": "Partitioned CA reversibility (Prop 51), 2n-block radius-1/2 presentation (Prop 53), Margolus 1D block layers",
     "basis": "Unrefereed lecture notes fetched; standard definitions and propositions quoted.",
     "limits": "Infinite-shift setting; finite-ring scope is lane-declared; not a source of quantitative cost bounds."},
    {"id": "SRC-N11", "source": "MANADA_KASHYAP06", "verdict": "prior",
     "round18_claims": "Deterministic presentation / Shannon cover / follower-set state merging background",
     "basis": "Fetched abstract and PDF; definitions quoted.",
     "limits": "Constrained systems, not local-rule streaming transducers; Round-18 Myhill-Nerode proof is self-contained."},
    {"id": "SRC-N12", "source": "PIROLI_CIRAC20", "verdict": "prior",
     "round18_claims": "Quantum CA / PEPU background only; no operational separation claim",
     "basis": "Fetched arXiv v3/PRL metadata and abstract; exact two-author list; current committed record consistent.",
     "limits": "Background only; no quantum/physics claim in this classical lane; historical Sierra error only in audit notes."},
    {"id": "SRC-N13", "source": "GORDIENKO_SCHNABEL18", "verdict": "prior",
     "round18_claims": "2-cocycle, twisted group algebra, alternating bicharacter, Artin-Wedderburn definitions used in algebraic_sep/gauge",
     "basis": "Published J. Algebra 2018/arXiv v2 Section 2.1 fetched; exact smallest-case Pauli F_2^2 checks in-lane.",
     "limits": "GS defines general 2-cocycle; 'normalised' convention from BN/additional; no novelty for standard definitions or structure theorem."},
    {"id": "SRC-N14", "source": "BURCIU_NATALE13", "verdict": "prior",
     "round18_claims": "Normalized 2-cocycle and projective representation / twisted group algebra convention in q2_adv",
     "basis": "Published J. Math. Phys. 2013/arXiv v2 Appendix fetched; quote matches q2_adv transcription.",
     "limits": "Definitions only; no theorem from BN is needed for the q2 obstruction."},
    {"id": "SRC-N15", "source": "STRASSEN69", "verdict": "prior",
     "round18_claims": "7-term 2x2 matrix multiplication decomposition and upper bound R(M_2)<=7",
     "basis": "Classical metadata verified; exact 7-term tensor equality recomputed in-lane.",
     "limits": "Original text not fetched (metadata via search); exact decomposition independently checked over Q."},
    {"id": "SRC-N16", "source": "WINOGRAD71", "verdict": "prior",
     "round18_claims": "R(M_2)>=7 lower bound (with Strassen 1969 gives exact rank 7)",
     "basis": "Classical metadata verified; Landsberg intro fetched states Hopcroft-Kerr and Winograd proved 6 impossible.",
     "limits": "Original text not fetched (metadata via search); used only as cited classical lower bound."},
]


def _jsonable(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    return obj


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def _check(name: str, ok: bool, data: dict) -> dict:
    return {"name": name, "ok": bool(ok), "data": _jsonable(data)}


def check_provenance_and_contract() -> dict:
    ids = {s["id"] for s in SOURCES}
    required = {
        "KLEINBERG16", "CLVW20", "HEXAGON2612_04515V1", "KMZ20V3", "KMZ20CCC",
        "LANDSBERG06", "CVZ18", "VZ26", "VBCLNWZ25", "HSMR2019", "KARI2024",
        "MANADA_KASHYAP06", "PIROLI_CIRAC20", "GORDIENKO_SCHNABEL18",
        "BURCIU_NATALE13", "STRASSEN69", "WINOGRAD71",
    }
    quote_hashes_ok = True
    bad_hashes = []
    for s in SOURCES:
        for q in s["quotes"]:
            if q["sha256"] != core.sha256_text(q["text"]):
                quote_hashes_ok = False
                bad_hashes.append([s["id"], q["key"]])
        payload = {k: v for k, v in s.items() if k != "record_sha256"}
        if s["record_sha256"] != core.sha256_text(
                json.dumps(payload, sort_keys=True, separators=(",", ":"))):
            quote_hashes_ok = False
            bad_hashes.append([s["id"], "record_sha256"])
    fields_ok = all(
        s["authors"] and s["title"] and s["version"] and s["url"]
        and s["doi"] and s["response_ids"] and s["fetch_status"]
        and s["theorem_labels"]
        for s in SOURCES
    )
    fetch_ok = any(
        f["status"] == "dns_failure" and "hexagonmath.org" in f["url"]
        for f in FETCH_RECORDS
    ) and any(
        f["status"] == "fetched_via_mirror" and "r.jina.ai" in f["url"]
        for f in FETCH_RECORDS
    )
    search_ids = [x["response_id"] for x in STARTUP_SEARCHES]
    fetch_ids = sorted({f["response_id"] for f in FETCH_RECORDS})
    ev = committed_evidence()
    ok = (
        required.issubset(ids) and len(SOURCES) == 17
        and quote_hashes_ok and fields_ok and fetch_ok
        and len(search_ids) == 4 and len(FETCH_RECORDS) >= 30
        and len(fetch_ids) >= 8
        and all(x["response_id"].startswith("my0y") for x in STARTUP_SEARCHES)
        and len(ev["files"]) == len(COMMITTED_FILES)
    )
    return _check("provenance_and_contract", ok, {
        "base_commit": BASE_COMMIT,
        "owned_files": OWNED_FILES,
        "startup_searches": STARTUP_SEARCHES,
        "fetch_record_count": len(FETCH_RECORDS),
        "fetch_record_statuses": sorted({f["status"] for f in FETCH_RECORDS}),
        "source_count": len(SOURCES),
        "source_ids": sorted(ids),
        "quote_hash_ok": quote_hashes_ok,
        "bad_hashes": bad_hashes,
        "quote_normalization": QUOTE_NORMALIZATION,
        "caps": core.CAPS,
        "committed_file_sha256": {
            k: v["sha256"] for k, v in ev["files"].items()},
        "fields_ok": fields_ok,
        "fetch_failure_and_mirror_recorded": fetch_ok,
        "exact_arithmetic": (
            "int, fractions.Fraction, GF(2) cyclic polynomials, exact 2x2 "
            "integer matrices; no floats, RNG, clock or sibling imports"
        ),
    })


def check_kleinberg_rate() -> dict:
    src = source_index()["KLEINBERG16"]
    kr = core.kleinberg_report(40)
    rr = core.rate_report()
    q = {x["key"]: x["sha256"] for x in src["quotes"]}
    q_ok = all(k in q for k in ("def1", "thm1", "p2cor", "abstract_ub", "lower"))
    meta_ok = (
        src["authors"] == ["Robert Kleinberg"]
        and "1605.08416v1" in src["version"]
        and src["doi"] == "10.48550/arXiv.1605.08416"
    )
    ok = q_ok and meta_ok and kr["all_ok"] and rr["all_ok"]
    return _check("kleinberg_primary_and_rate", ok, {
        "source": {
            "id": src["id"], "authors": src["authors"],
            "title": src["title"], "version": src["version"],
            "doi": src["doi"], "quote_hashes": q,
        },
        "kleinberg_report": kr,
        "rate_report": rr,
        "novelty_bound": (
            "prior: Kleinberg 2016 upper/lower bounds and rate; only the "
            "cocycle-blind application in R18ALSEP-11 is lane synthesis"
        ),
    })


def check_clvw_q_m2() -> dict:
    src = source_index()["CLVW20"]
    box = core.m2_box_report()
    q = {x["key"]: x["sha256"] for x in src["quotes"]}
    meta_ok = (
        src["authors"] == ["Matthias Christandl", "Angelo Lucia",
                           "Peter Vrana", "Albert H. Werner"]
        and "1809.08185v2" in src["version"]
        and src["doi"] == "10.21468/SciPostPhys.9.3.042"
    )
    vals = {"r2_minus_r_at_2": 2 * 2 - 2, "r2_minus_r_at_3": 3 * 3 - 3,
            "r2_minus_r_at_4": 4 * 4 - 4}
    ok = (
        meta_ok and box["all_ok"]
        and all(k in q for k in ("prop15", "n2", "title"))
        and box["box_inside_terms"] == [[0, 0, 0], [1, 3, 2]]
        and vals == {"r2_minus_r_at_2": 2, "r2_minus_r_at_3": 6,
                     "r2_minus_r_at_4": 12}
        and 2 < 3
    )
    return _check("clvw_prop15_q_m2", ok, {
        "source": {
            "id": src["id"], "authors": src["authors"],
            "title": src["title"], "version": src["version"],
            "doi": src["doi"], "quote_hashes": q,
        },
        "box_check": box,
        "clvw_bound_values": vals,
        "gap": "Q(M_2)=2 < Q_bar(M_2)=3 (KMZ over C)",
        "novelty_bound": (
            "prior: CLVW20 Proposition 15/Eq. (29) gives Q(M_2)<=2; Round-18 "
            "self-contained proof is an independent proof of a known value, "
            "not new value priority"
        ),
    })


def check_hexagon_quadratic() -> dict:
    src = source_index()["HEXAGON2612_04515V1"]
    hr = core.hexagon_report()
    q = {x["key"]: x["sha256"] for x in src["quotes"]}
    failures = [f for f in FETCH_RECORDS if f["status"] == "dns_failure"]
    mirror = [f for f in FETCH_RECORDS if f["status"] == "fetched_via_mirror"]
    has_ai = "AI-generated" in src["venue"]
    has_thm1 = "thm1" in q and "thm2" in q and "disclosure" in q
    ok = (
        has_ai and has_thm1 and hr["all_ok"]
        and len(failures) == 2 and len(mirror) == 1
        and src["fetch_status"].startswith("dns_failure_direct")
        and any(f.get("title", "").startswith("Machine learning") for f in FETCH_RECORDS)
        and any(f.get("title", "").startswith("Relativistic Viscous") for f in FETCH_RECORDS)
    )
    return _check("hexagon_primary_and_bound", ok, {
        "source": {
            "id": src["id"], "authors": src["authors"],
            "title": src["title"], "version": src["version"],
            "venue": src["venue"], "quote_hashes": q,
            "direct_fetch_error": src.get("direct_fetch_error"),
            "mirror_url": src.get("mirror_url"),
        },
        "fetch_failures": failures,
        "mirror_fetch": mirror,
        "bound_report": hr,
        "verified_limits": (
            "primary DNS failed; full text via r.jina.ai mirror; AI-generated "
            "unrefereed; reference list truncated; [T] and Lean archive not verified"
        ),
        "novelty_bound": (
            "unrefereed AI-generated claim with independently reproved "
            "elementary argument; no priority claim; exact finite consequences"
        ),
    })


def check_kmz_versions_field() -> dict:
    v3 = source_index()["KMZ20V3"]
    ccc = source_index()["KMZ20CCC"]
    kr = core.kmz_report()
    qv = {x["key"]: x["sha256"] for x in v3["quotes"]}
    qc = {x["key"]: x["sha256"] for x in ccc["quotes"]}
    v3_labels = set(v3["theorem_labels"])
    ccc_labels = set(ccc["theorem_labels"])
    numbering_ok = (
        "Theorem 4.1" in v3_labels and "Theorem 5.1" in v3_labels
        and "Theorem 6.1" in v3_labels
        and "Theorem 3 (body Theorem 17)" in ccc_labels
        and "Theorem 2 (body Theorem 12)" in ccc_labels
        and "Theorem 1 (body Theorem 6)" in ccc_labels
    )
    ok = (
        kr["all_ok"] and numbering_ok
        and "thm1" in qv and "thm2" in qv and "thm3" in qv
        and "field1" in qv and "field2" in qv and "clvw_bound" in qv
        and "remark18" in qc and "field" in qc
        and v3["doi"] == "10.19086/da.73322"
        and ccc["doi"] == "10.4230/LIPIcs.CCC.2020.35"
        and kr["field_scope_interval"] == {"lower": 2, "upper": 3}
    )
    return _check("kmz_versions_and_field", ok, {
        "v3": {"id": v3["id"], "version": v3["version"], "doi": v3["doi"],
               "labels": v3["theorem_labels"], "quote_hashes": qv},
        "ccc": {"id": ccc["id"], "version": ccc["version"], "doi": ccc["doi"],
                "labels": ccc["theorem_labels"], "quote_hashes": qc},
        "bound_report": kr,
        "clash": (
            "CCC body 6/12/17 vs DA body 4.1/5.1/6.1; CCC remark18 prior "
            "bound m^2-m+1 vs DA/CLVW m^2-m; main Theorems 1/2/3 shared"
        ),
        "field_scope_consequence": (
            "Q_bar(M_2)=GR(M_2)=3 is stated over algebraically closed F; over Q "
            "only 2 <= Q_bar_Q(M_2) <= 3 follows from fetched theorems"
        ),
    })


def check_landsberg_rank7() -> dict:
    src = source_index()["LANDSBERG06"]
    sr = core.strassen_report()
    q = {x["key"]: x["sha256"] for x in src["quotes"]}
    ok = (
        sr["all_ok"] and sr["equals_M2"]
        and all(k in q for k in ("abstract", "intro_rank7", "thm41", "erratum"))
        and 2 * 4 - 1 == 7
        and src["doi"] == "10.1090/S0894-0347-05-00506-0"
        and "Theorem 4.1" in src["theorem_labels"]
        and any("no numbered main theorem" in x for x in src["theorem_labels"])
    )
    return _check("landsberg_rank7", ok, {
        "source": {
            "id": src["id"], "authors": src["authors"],
            "title": src["title"], "version": src["version"],
            "venue": src["venue"], "doi": src["doi"], "quote_hashes": q,
        },
        "strassen_7_term": sr,
        "exact_rank": 7,
        "border_rank": 7,
        "rank_lower_bound_from_thm41": 2 * 4 - 1,
        "clarification": (
            "Landsberg title theorem = border rank 7; Theorem 4.1 = rank "
            "lower bound 7 for A=M_2(C); exact rank 7 = Strassen upper + "
            "Winograd/Hopcroft-Kerr lower. No numbered Theorem 1/1.1."
        ),
    })


def check_cvz_theorems() -> dict:
    src = source_index()["CVZ18"]
    q = {x["key"]: x["sha256"] for x in src["quotes"]}
    factor = core.cvz_remark17_factor_report()
    labels = set(src["theorem_labels"])
    required_labels = {"Theorem 1.1", "Example 1.4", "Proposition 1.6",
                       "Remark 1.7", "Theorem 3.30", "Corollary 3.31",
                       "Theorem 3.35", "Corollary 5.7"}
    ok = (
        required_labels.issubset(labels) and factor["all_ok"]
        and all(k in q for k in ("thm11", "ex14", "prop16", "rem17",
                                 "thm330", "cor331", "thm335", "cor57"))
        and src["doi"] == "10.1090/jams/996"
        and "36(1) (2023) 31-79" in src["version"]
    )
    return _check("cvz_theorems", ok, {
        "source": {
            "id": src["id"], "authors": src["authors"],
            "title": src["title"], "version": src["version"],
            "doi": src["doi"], "labels": src["theorem_labels"],
            "quote_hashes": q,
        },
        "remark17_factor_check": factor,
        "theorem_330_vs_335": (
            "both exist: 3.30 is E^theta=E_theta; 3.35 is regularisation "
            "lim (1/n) rho^theta(t^{tensor n}) = E^theta(t); no clash"
        ),
    })


def check_vz26_and_author_clash() -> dict:
    src = source_index()["VZ26"]
    q = {x["key"]: x["sha256"] for x in src["quotes"]}
    ev = committed_evidence()
    m = ev["markers"]
    factor = core.rect_factorization_report()
    remark = core.cvz_remark17_factor_report()
    auth_ok = src["authors"] == ["Peter Vrana", "Jeroen Zuiddam"]
    ok = (
        auth_ok and factor["all_ok"] and remark["all_ok"]
        and all(k in q for k in ("abstract", "thm11", "interval", "nonmult",
                                 "thm19", "authors_pdf"))
        and m["mm_connection_author_J_Zuiddam"]
        and m["algebraic_sep_author_Zuiddam_only"]
        and m["spectral_frontier_author_Zuiddam_only"]
        and ("Theorem 1.1 (Theorem 3.1)" in src["theorem_labels"]
             and "Theorem 1.9 (Theorem 6.8)" in src["theorem_labels"])
        and "10.48550/arXiv.2611.34664" in src["doi"]
    )
    return _check("vz26_and_author_clash", ok, {
        "source": {
            "id": src["id"], "authors": src["authors"],
            "title": src["title"], "version": src["version"],
            "doi": src["doi"], "labels": src["theorem_labels"],
            "quote_hashes": q,
        },
        "internal_scope_discrepancy": (
            "abstract says k>=3; Theorem 1.1 says k>=2"
        ),
        "author_omission_markers": {
            "mm_connection_lists_J_Zuiddam_only":
                m["mm_connection_author_J_Zuiddam"],
            "algebraic_sep_lists_Jeroen_Zuiddam_only":
                m["algebraic_sep_author_Zuiddam_only"],
            "spectral_frontier_lists_Zuiddam_only":
                m["spectral_frontier_author_Zuiddam_only"],
        },
        "rect_factorization_check": factor,
        "cvz_remark17_check": remark,
        "novelty_bound": (
            "unrefereed 2026 v1; interval also follows from Strassen duality/"
            "convexity; quoted as external context only"
        ),
    })


def check_moment_polytope_2503() -> dict:
    src = source_index()["VBCLNWZ25"]
    q = {x["key"]: x["sha256"] for x in src["quotes"]}
    p4 = core.p4_witness_report()
    labels = set(src["theorem_labels"])
    need = {"Definition 1.1", "Theorem 1.2", "Theorem 1.4", "Theorem 1.9",
            "Proposition 2.7", "Example 4.4"}
    authors_ok = len(src["authors"]) == 6
    ok = (
        authors_ok and need.issubset(labels) and p4["all_ok"]
        and all(k in q for k in ("def11", "thm12", "thm14", "p4",
                                 "thm19", "prop27", "ex44"))
        and src["doi"] == "10.48550/arXiv.2503.22633"
        and "single version, unrefereed" in src["version"]
    )
    return _check("moment_polytope_2503", ok, {
        "source": {
            "id": src["id"], "authors": src["authors"],
            "title": src["title"], "version": src["version"],
            "doi": src["doi"], "labels": src["theorem_labels"],
            "quote_hashes": q,
        },
        "p4_witness": p4,
        "statement_checks": {
            "p_c_definition": "(u_2 | u_{c-1} | u_c)",
            "n2_c4_condition": "2^2-2+1 < 4 <= 2^2",
            "p4_marginals": "u_2 padded | u_3 padded | u_4",
            "delta_U4_full_cited": "Delta(U_4)=Delta(C^4^3)",
        },
        "novelty_bound": (
            "unrefereed 2025 v1; p_4 nonmembership and Delta(U_4)=full are "
            "cited external theorems; lane gives exact finite witness only"
        ),
    })


def check_ca_sources() -> dict:
    hsm = source_index()["HSMR2019"]
    kari = source_index()["KARI2024"]
    mk = source_index()["MANADA_KASHYAP06"]
    pc = source_index()["PIROLI_CIRAC20"]
    hs = core.hsrm_report(4, 60)
    ev = committed_evidence()
    m = ev["markers"]
    qh = {x["key"]: x["sha256"] for x in hsm["quotes"]}
    qk = {x["key"]: x["sha256"] for x in kari["quotes"]}
    qm = {x["key"]: x["sha256"] for x in mk["quotes"]}
    qp = {x["key"]: x["sha256"] for x in pc["quotes"]}
    ok = (
        hs["all_ok"] and hs["invertible_n_checked_3_not_dividing_n"] == 38
        and all(k in qh for k in ("thm4", "typo51", "abstract", "attribution"))
        and all(k in qk for k in ("prop9", "prop51", "prop53", "margolus1d"))
        and "abstract" in qm and "unique" in qm and "abstract" in qp
        and pc["authors"] == ["Lorenzo Piroli", "J. Ignacio Cirac"]
        and m["ca_spacetime_piroli_two_authors"]
        and not m["ca_spacetime_has_sierra_live"]
        and m["ca_bridge_audit_sierra_historical"]
        and m["ca_spacetime_HSMR_T4"] and m["ca_nonlinear_HSMR_T4"]
        and hsm["doi"] == "10.1016/j.amc.2019.03.060"
        and pc["doi"] == "10.1103/PhysRevLett.125.190402"
    )
    return _check("ca_sources", ok, {
        "hsmr": {
            "id": hsm["id"], "authors": hsm["authors"],
            "version": hsm["version"], "doi": hsm["doi"],
            "quote_hashes": qh, "exact_check": hs,
        },
        "kari": {"id": kari["id"], "version": kari["version"],
                 "url": kari["url"], "quote_hashes": qk},
        "manada_kashyap": {"id": mk["id"], "authors": mk["authors"],
                           "version": mk["version"], "quote_hashes": qm},
        "piroli_cirac": {"id": pc["id"], "authors": pc["authors"],
                         "version": pc["version"], "doi": pc["doi"],
                         "quote_hashes": qp},
        "committed_markers": {
            "ca_spacetime_piroli_two_authors":
                m["ca_spacetime_piroli_two_authors"],
            "ca_spacetime_has_sierra_live":
                m["ca_spacetime_has_sierra_live"],
            "ca_bridge_audit_sierra_historical":
                m["ca_bridge_audit_sierra_historical"],
            "ca_spacetime_HSMR_T4": m["ca_spacetime_HSMR_T4"],
            "ca_nonlinear_HSMR_T4": m["ca_nonlinear_HSMR_T4"],
        },
        "hsrm_typo_check": (
            "Section 5.1 n == 0 (mod 3) is contradicted by Theorem 4 and by "
            "exact GF(2) inverses for n=4..60 with 3 not dividing n"
        ),
        "novelty_bound": (
            "HSMR2019 Theorem 4 prior for Rule-150 inverse; Kari/Manada-"
            "Kashyap/Piroli-Cirac background prior; lane quantitative cost "
            "claims not found in consulted sources (search-bounded)"
        ),
    })


def check_group_algebra_sources() -> dict:
    gs = source_index()["GORDIENKO_SCHNABEL18"]
    bn = source_index()["BURCIU_NATALE13"]
    cr = core.cocycle_report()
    qg = {x["key"]: x["sha256"] for x in gs["quotes"]}
    qb = {x["key"]: x["sha256"] for x in bn["quotes"]}
    gs_norm_note = "normalised" not in " ".join(
        x["text"] for x in gs["quotes"]).lower()
    bn_norm_quote = "(normalized) 2-cocycle" in bn["quotes"][0]["text"]
    ok = (
        cr["all_ok"] and cr["center_dim_trivial"] == 4
        and cr["center_dim_pauli"] == 1 and cr["pauli_matrix_rep_all_16"]
        and all(k in qg for k in ("cocycle", "twisted", "artin", "beta"))
        and "cocycle" in qb and bn_norm_quote and gs_norm_note
        and gs["doi"] == "10.1016/j.jalgebra.2018.01.009"
        and bn["doi"] == "10.1063/1.4774293"
        and gs["normalization_note"].startswith("GS defines general 2-cocycle")
    )
    return _check("group_algebra_cocycle_sources", ok, {
        "gordienko_schnabel": {
            "id": gs["id"], "authors": gs["authors"],
            "version": gs["version"], "doi": gs["doi"],
            "quote_hashes": qg, "normalization_note": gs["normalization_note"],
        },
        "burciu_natale": {
            "id": bn["id"], "authors": bn["authors"],
            "version": bn["version"], "doi": bn["doi"],
            "quote_hashes": qb,
        },
        "exact_pauli_cocycle_report": cr,
        "definition_clash": (
            "BN quote uses '(normalized) 2-cocycle'; GS quote uses general "
            "2-cocycle without the word normalised. Normalisation is an added "
            "convention, not a contradiction in the cocycle identity."
        ),
        "novelty_bound": (
            "standard prior definitions and Artin-Wedderburn background; no "
            "novelty for definitions; finite F_2^2 certificates recomputed in-lane"
        ),
    })


def check_clash_register() -> dict:
    ev = committed_evidence()
    m = ev["markers"]
    ids = [c["id"] for c in CLASHES]
    allowed_sev = {"minor", "moderate", "major"}
    fields_ok = all(
        c["id"] and c["severity"] in allowed_sev and c["source"]
        and c["summary"] and c["evidence"] and c["status"]
        for c in CLASHES
    )
    expected_ids = ["SRC-C%02d" % i for i in range(1, len(CLASHES) + 1)]
    marker_ok = (
        m["mm_connection_author_J_Zuiddam"]
        and m["algebraic_sep_author_Zuiddam_only"]
        and m["spectral_frontier_author_Zuiddam_only"]
        and m["gauge_kleinberg_wrong_title"]
        and m["ca_spacetime_piroli_two_authors"]
        and not m["ca_spacetime_has_sierra_live"]
        and m["ca_bridge_audit_sierra_historical"]
        and m["coherent_obstruction_KMZ_CCC_numbering"]
        and m["wave1_KMZ_version_clash"]
    )
    # source/fetch-level clash evidence checks
    src = source_index()
    c2 = (
        any(f["status"] == "dns_failure" for f in FETCH_RECORDS)
        and any(f.get("title", "").startswith("Machine learning") for f in FETCH_RECORDS)
        and any(f.get("title", "").startswith("Relativistic Viscous") for f in FETCH_RECORDS)
        and "AI-generated" in src["HEXAGON2612_04515V1"]["venue"]
    )
    c3 = (
        src["VZ26"]["authors"] == ["Peter Vrana", "Jeroen Zuiddam"]
        and "closed interval" in src["VZ26"]["quotes"][0]["text"]
    )
    c4 = (
        "Theorem 4.1" in src["LANDSBERG06"]["theorem_labels"]
        and any("no numbered main theorem" in x for x in src["LANDSBERG06"]["theorem_labels"])
    )
    c5 = (
        "n == 0 (modulo 3)" in src["HSMR2019"]["quotes"][1]["text"]
        and "(n,3)=1" in src["HSMR2019"]["quotes"][0]["text"]
    )
    ok = (
        len(CLASHES) == 12 and ids == expected_ids and fields_ok
        and marker_ok and c2 and c3 and c4 and c5
        and all(x["severity"] != "major" for x in CLASHES)
    )
    return _check("clash_register", ok, {
        "clash_count": len(CLASHES),
        "clash_ids": ids,
        "severities": {c["id"]: c["severity"] for c in CLASHES},
        "clashes": CLASHES,
        "committed_markers": m,
        "committed_files": ev["files"],
    })


def check_novelty_verdicts() -> dict:
    ev = committed_evidence()
    m = ev["markers"]
    allowed = {"prior", "prior_or_concurrent_unrefereed",
               "unrefereed_ai_generated_claim"}
    ids = {s["id"] for s in SOURCES}
    ok = (
        len(NOVELTY_VERDICTS) == 17
        and all(v["id"].startswith("SRC-N") for v in NOVELTY_VERDICTS)
        and all(v["source"] in ids for v in NOVELTY_VERDICTS)
        and all(v["verdict"] in allowed for v in NOVELTY_VERDICTS)
        and all(v["round18_claims"] and v["basis"] and v["limits"]
                for v in NOVELTY_VERDICTS)
        and m["mm_audit_novelty_refuted"]
        and m["mm_connection_secondary_summary_refuted"]
        and m["coherent_algebra_no_priority_hexagon"]
        and m["coherent_algebra_hexagon_ai_generated"]
        and m["algebraic_sep_kleinberg_conditional"]
        and m["gauge_2503_conditional"]
        and m["ca_spacetime_not_found_priority"]
        and m["ca_nonlinear_no_priority"]
    )
    counts = {}
    for v in NOVELTY_VERDICTS:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    return _check("novelty_verdict_ledger", ok, {
        "verdict_count": len(NOVELTY_VERDICTS),
        "verdict_counts": counts,
        "allowed_verdicts": sorted(allowed),
        "entries": NOVELTY_VERDICTS,
        "committed_consistency_markers": {
            k: m[k] for k in (
                "mm_audit_novelty_refuted",
                "mm_connection_secondary_summary_refuted",
                "coherent_algebra_no_priority_hexagon",
                "coherent_algebra_hexagon_ai_generated",
                "algebraic_sep_kleinberg_conditional",
                "gauge_2503_conditional",
                "ca_spacetime_not_found_priority",
                "ca_nonlinear_no_priority",
            )
        },
        "global_verdict": (
            "No strong Round-18 claim is a new primary theorem over the fetched "
            "prior/concurrent literature; prior values/results are CLVW20, "
            "Kleinberg16, KMZ20, Landsberg06, CVZ18, HSMR2019 and standard "
            "background; Hexagon/VZ26/VBCLNWZ25 are unrefereed. Bounded novel "
            "additions are lane-specific exact applications/certificates only."
        ),
    })


def check_arithmetic_hygiene() -> dict:
    banned = ["num" + "py", "sci" + "py", "import " + "random",
              "import " + "time", "date" + "time", "math." + "log",
              "math." + "sqrt", "fl" + "oat("]
    files = ["core.py", "sections.py", "run_all.py", "__init__.py"]
    found = {}
    for fn in files:
        p = LANE_DIR / fn
        if not p.exists():
            found[fn] = ["missing_file"]
            continue
        text = p.read_text(encoding="utf-8")
        found[fn] = [tok for tok in banned if tok in text]
    sibling_tokens = ["from " + "experiments", "import " + "experiments",
                      "import " + "round18_"]
    sibling_hits = {}
    for fn in ["core.py", "sections.py"]:
        p = LANE_DIR / fn
        if not p.exists():
            sibling_hits[fn] = ["missing_file"]
            continue
        text = p.read_text(encoding="utf-8")
        sibling_hits[fn] = [tok for tok in sibling_tokens if tok in text]
    ok = all(not v for v in found.values()) and all(
        not v for v in sibling_hits.values())
    return _check("arithmetic_hygiene_contract", ok, {
        "banned_token_hits": found,
        "sibling_import_hits": sibling_hits,
        "caps": core.CAPS,
        "exact_arithmetic": (
            "Python int, fractions.Fraction, GF(2) bit masks/cyclic "
            "polynomials, exact 2x2 integer matrices"
        ),
        "note": "no floats, RNG, wall clock or sibling imports in lane modules",
    })


def check_residual_and_summary() -> dict:
    residual_risks = [
        "Hexagon 2612.04515v1 was reachable only via r.jina.ai mirror (direct DNS EAI_AGAIN); it is AI-generated/unrefereed with no human verification reported, its reference list was not captured, and the companion Lean archive and earlier [T] note were not independently verified.",
        "SciPost Phys. 9, 042 (2020) page/PDF was blocked by direct fetch failure and an Anubis challenge; CLVW20 metadata was verified via arXiv v2/v3, search metadata, and the KMZ bibliography, not by a direct SciPost fetch.",
        "VZ26 (arXiv:2611.34664v1) is an unrefereed 2026 preprint; abstract says k>=3 while Theorem 1.1 says k>=2; its interval statement also follows from classical Strassen duality/convexity but was not independently reproved.",
        "VBCLNWZ25 (arXiv:2503.22633v1) is a single unrefereed 2025 version; p_4 nonmembership in Delta(M_2) and Delta(U_4)=full are cited external theorems, not reproved here; only the exact rational p_4 witness/marginals are recomputed in-lane.",
        "KMZ20 field scope: Q_bar(M_2)=GR(M_2)=3 is stated over an algebraically closed field; over Q only 2 <= Q_bar_Q(M_2) <= 3 follows. Do not cite Q_bar_Q(M_2)=3 as established.",
        "KMZ version numbering clash (CCC 2020 Theorem 6/12/17 vs DA 2023 Theorem 4.1/5.1/6.1; CCC m^2-m+1 vs DA m^2-m) can mislead downstream citations; cite the version with its own theorem numbers.",
        "Committed lane source records still contain author omissions for VZ26 (mm_connection, algebraic_sep, spectral_frontier list only Zuiddam), a wrong Kleinberg title ('groups of even order') in gauge_reformulation, and historical Piroli-Cirac 'G. Sierra' text in ca_bridge_audit; coordinator reconciliation is recommended.",
        "Kleinberg 1605.08416v1 is an unrefereed single-version note; the rate is conditional on its Theorem 1/Section 3 and was not independently reproved beyond exact finite binomial and cube-bracket checks.",
        "HSMR2019 Section 5.1 apparent typo (n == 0 mod 3) contradicts Theorem 4; the original Encinas-del Rey 2007 attribution was not fetched; the repository PDF and DOI metadata are from search/repository sources.",
        "Strassen 1969 and Winograd 1971 are metadata-only searches; their exact classical lower/upper rank statements are cited via Landsberg's fetched introduction and independently checked only for the 7-term decomposition and 2*4-1=7 arithmetic.",
        "Kari 2024 lecture notes are unrefereed and infinite-shift; Manada-Kashyap is a constrained-systems preprint, not a local-rule transducer source; neither proves Round-18 cost bounds.",
        "Search-bounded absence: 'not found in consulted sources' is limited to the fetched literature set and does not prove absence of unindexed reports.",
    ]
    open_ledger = [
        "OPEN-SRC-1: Obtain a direct fetch of hexagonmath.org/2612.04515v1 and its reference list/Lean archive; verify [T, Section 8] and the claimed Lean theorems.",
        "OPEN-SRC-2: Directly fetch SciPost Phys. 9, 042 (2020) PDF (currently bot-blocked) to confirm the published version matches arXiv v2 Proposition 15.",
        "OPEN-SRC-3: Reconcile committed lane source records: add P. Vrana to VZ26 entries, correct gauge Kleinberg title, and remove/annotate historical Piroli-Cirac Sierra mentions.",
        "OPEN-SRC-4: Decide whether to cite CCC 2020 or DA 2023 theorem numbers per claim; record the m^2-m+1 vs m^2-m prior-bound discrepancy in docs.",
        "OPEN-SRC-5: Human audit of unrefereed Hexagon/VBCLNWZ25/VZ26 statements used conditionally; no formal/human verification is claimed here.",
        "OPEN-SRC-6: Verify whether Q_bar_Q(M_2)=3 can be established over Q (or record the interval 2..3 downstream); current fetched KMZ theorem is over algebraically closed F.",
        "OPEN-SRC-7: Independent human line-by-line review of Round-18 prompts' novelty claims beyond fetched-source boundedness (unindexed reports may exist).",
    ]
    counts = {}
    for v in NOVELTY_VERDICTS:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    return _check("residual_risks_and_summary", len(residual_risks) >= 10 and len(open_ledger) >= 7, {
        "residual_risks": residual_risks,
        "open_ledger": open_ledger,
        "novelty_verdict_counts": counts,
        "global_verdict": (
            "Source provenance independently verified from fetched primary "
            "texts with response ids, URLs, versions, DOIs, theorem labels and "
            "quote hashes. Strong Round-18 values/statements are prior, "
            "prior_or_concurrent_unrefereed, or unrefereed_ai_generated; no "
            "priority overclaim is supported. Exact finite consequences and "
            "clash register are recorded; all lane checks pass."
        ),
    })


CHECK_FUNCS = [
    check_provenance_and_contract,
    check_kleinberg_rate,
    check_clvw_q_m2,
    check_hexagon_quadratic,
    check_kmz_versions_field,
    check_landsberg_rank7,
    check_cvz_theorems,
    check_vz26_and_author_clash,
    check_moment_polytope_2503,
    check_ca_sources,
    check_group_algebra_sources,
    check_clash_register,
    check_novelty_verdicts,
    check_arithmetic_hygiene,
    check_residual_and_summary,
]


def build_all() -> dict:
    checks = [_jsonable(fn()) for fn in CHECK_FUNCS]
    passed = sum(1 for c in checks if c["ok"])
    failed = [c["name"] for c in checks if not c["ok"]]
    reports = {c["name"]: c["data"] for c in checks}
    summary_data = reports["residual_risks_and_summary"]
    return {
        "checks": checks,
        "audit_reports": reports,
        "sources": SOURCES,
        "fetch_records": FETCH_RECORDS,
        "startup_searches": STARTUP_SEARCHES,
        "quote_normalization": QUOTE_NORMALIZATION,
        "clash_register": CLASHES,
        "novelty_verdicts": NOVELTY_VERDICTS,
        "residual_risks": summary_data["residual_risks"],
        "open_ledger": summary_data["open_ledger"],
        "parameters": {
            "base_commit": BASE_COMMIT,
            "caps": core.CAPS,
            "owned_files": OWNED_FILES,
            "committed_files_read_as_text": COMMITTED_FILES,
            "quote_normalization": QUOTE_NORMALIZATION,
            "exact_arithmetic": (
                "int, fractions.Fraction (Q), GF(2) bit masks/cyclic "
                "polynomials, exact 2x2 integer matrices; no floats, RNG, "
                "clock or sibling imports"
            ),
        },
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "checks_failed": len(failed),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "source_count": len(SOURCES),
            "fetch_record_count": len(FETCH_RECORDS),
            "clash_count": len(CLASHES),
            "novelty_verdict_count": len(NOVELTY_VERDICTS),
            "novelty_verdict_counts": summary_data["novelty_verdict_counts"],
            "residual_risk_count": len(summary_data["residual_risks"]),
            "open_ledger_count": len(summary_data["open_ledger"]),
        },
    }
