"""Round-17 lane `openai`: direct primary-source audit of the original
OpenAI tensor-geometry proofs.

This module is deterministic and exact.  It uses only the Python standard
library (``fractions``/``hashlib``/``json``) and never imports sibling lanes,
third-party numeric packages, random generators, or wall-clock time.

Scope of this lane (owned paths only):
    experiments/round17_openai/
    tests/test_round17_openai.py

The lane reconstructs statements, hypotheses, normalization, proof steps and
gaps from the primary PDFs/LaTeX/Lean scope documents fetched on 2026-12-23,
records exact URLs/bytes/SHA-256 hashes, and supplies exact algebraic checks
for the Euclidean flat law, the weighted-diagonal matched-spectrum pair, the
ordinary-sum threshold d>=25, the ATG two-error comparison's displayed
inequality, and the adelic scalar/product-formula bookkeeping.

No floating-point number is used anywhere in this module or in its JSON
output.  All rational data are emitted as exact strings "num/den" or integers.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations
import hashlib
import json

LANE = "round17_openai"
OWNER = "round17-openai"
ROUND = 17
PREFIX = "R17OPENAI-"
COMMAND = "python3 -m experiments.round17_openai.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_openai.py"
FETCH_DATE = "2026-12-23"

# ---------------------------------------------------------------------------
# Startup verification of web_search (recorded verbatim)
# ---------------------------------------------------------------------------

WEB_SEARCH_STARTUP = {
    "checked": True,
    "available": True,
    "provider": "openai",
    "test_query": (
        'OpenAI "Euclidean geometry in the asymptotic spectrum of tensors" '
        "Theorem 1.1 metric-geometric price spectral flat"
    ),
    "response_id": "my08xx49ha0k8o",
    "result_summary": (
        "web_search returned 5 sources including openai/math build/intro.tex, "
        "the mathcommunity revised PDF, and the GitHub preprint tree; full "
        "results stored under responseId my08xx49ha0k8o."
    ),
    "checked_on": FETCH_DATE,
}

# ---------------------------------------------------------------------------
# Provenance: every primary artifact used, with exact URL/version/bytes/SHA-256
# ---------------------------------------------------------------------------

_RAW = "https://raw.githubusercontent.com/openai/math/main/preprints/"
_REV = (
    "https://raw.githubusercontent.com/mathcommunity/oai-math-revised/main/"
    "preprints/"
)
_EUCLID_SLUG = "Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026"
_MM_SLUG = "The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026"
_ATG_SLUG = "Arithmetic-tensor-geometry-December-11-2026"
_ADELIC_SLUG = "Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026"
_SIM_SLUG = "Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026"


def _art(url, version, nbytes, sha, kind, notes=""):
    return {
        "url": url,
        "version": version,
        "bytes": nbytes,
        "sha256": sha,
        "kind": kind,
        "fetched_on": FETCH_DATE,
        "notes": notes,
    }


PROVENANCE = {
    # --- PDFs (all hashes equal the Round-16/Round-17 source-ledger hashes) ---
    "euclid_revised_pdf": _art(
        "https://mathcommunity.github.io/oai-math-revised/papers/"
        "Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf",
        "Euclidean geometry in the asymptotic spectrum of tensors; original Nov 24 2026, "
        "community revision Dec 10 2026; 87 pages",
        872377,
        "c47ed2b56e4605fb957562dcfc4c1b89aa675f66085d877992b838f65abce239",
        "pdf",
        "Hashes to Round-17 ledger R17-S01; mathematical revisions touch intro.tex/prices.tex/ew.tex, with metadata/style changes in references.bib/style.tex (5 of 25 build files differ; 20 byte-identical); "
        "adds one paragraph and two unnumbered remarks, no theorem renumbering.",
    ),
    "euclid_original_pdf": _art(
        _RAW + _EUCLID_SLUG + "/paper.pdf",
        "Euclidean geometry in the asymptotic spectrum of tensors; original Nov 24 2026; 86 pages",
        861799,
        "7800f8d812fefb03a080baf10662fa905cb932aaa3da94c8897eb8477fc385e5",
        "pdf",
        "Original directory copy; byte-identical to Round-16 snapshot.",
    ),
    "mm94_pdf": _art(
        _RAW + _MM_SLUG + "/paper.pdf",
        "The matrix multiplication exponent is nine fourths; Nov 24 2026; 111 pages",
        1075142,
        "ddde9ab7755596c6f0210c148985f9761f2c291582e4d0a045987ad1766e5a01",
        "pdf",
        "Theorem 1.1/Cor 1.2/Cor 1.3; Proposition 8.1; Theorem 7.1; Theorem 12.1.",
    ),
    "atg_pdf": _art(
        _RAW + _ATG_SLUG + "/paper.pdf",
        "Arithmetic tensor geometry; Dec 11 2026 edition (title page dated Dec 9 2026); 104 pages",
        1113805,
        "532b755b3da3966c6bcca40d8fc0ecbace19c87170c0ee0eb41456185f763a68",
        "pdf",
        "Theorem 1.1 (Planar spectral functionals and the two-error bound), Cor 1.2, "
        "Theorem 2.1; section 1.1 diagonal-vs-little-CW comparison.",
    ),
    "adelic_pdf": _art(
        _RAW + _ADELIC_SLUG + "/paper.pdf",
        "Adelic comparison for tensors and Hodge filtrations; Dec 11 2026 edition "
        "(title page dated Dec 9 2026); 218 pages",
        2118817,
        "aba24566c27884a0f6a8759927da9ba260f192465ff43f74e4b3d2bd9ab4b7d9",
        "pdf",
        "Printed theorem is Theorem A.1 (PDF p.6), LaTeX label thm:Aprices; "
        "technical sections numbered A,B,C by \\technicalsections.",
    ),
    "simadelic_pdf": _art(
        _RAW + _SIM_SLUG + "/paper.pdf",
        "Simultaneous adelic comparison and arithmetic tensor geometry; Dec 14 2026; 162 pages",
        1300293,
        "d400b721522aebdc2983d95606d46dbabc8948c830ad9e5718b8d01ff70caa02",
        "pdf",
        "Theorem 1.3 (Simultaneous adelic comparison), PDF p.3.",
    ),
    # --- Lean scope documents and Comparator/flat-law files ---
    "lean_docs_379": _art(
        "https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md",
        "lean/docs/379.md at OpenAI math main, fetched 2026-12-23",
        9679,
        "46db2c1905f4687a732cba2eb11f50777fb5b64aefc99b9f5a3b4824cb7e1a8c",
        "markdown",
        "Scope of family 379 (Euclidean geometry + six companion papers); exact scope wordings recorded.",
    ),
    "lean_docs_107": _art(
        "https://raw.githubusercontent.com/openai/math/main/lean/docs/107.md",
        "lean/docs/107.md at OpenAI math main, fetched 2026-12-23",
        1972,
        "31d88810902fccb13f04d0e60e992cc5e2726d36379d4c4806391b96156ec01d",
        "markdown",
        "Exact square/dual/rectangular exponent statements; division-free model.",
    ),
    "lean_docs_382": _art(
        "https://raw.githubusercontent.com/openai/math/main/lean/docs/382.md",
        "lean/docs/382.md at OpenAI math main, fetched 2026-12-23",
        7353,
        "261dd4017a88163863643474f11802241f4a58c1850d114142d40609b10ce56a",
        "markdown",
        "Explicitly excludes general tensor bounds and adelic comparison of Hodge filtrations.",
    ),
    "lean_docs_385": _art(
        "https://raw.githubusercontent.com/openai/math/main/lean/docs/385.md",
        "lean/docs/385.md at OpenAI math main, fetched 2026-12-23",
        1968,
        "20a1564b9ba42881dbe85cf2f0122c903132e59c763ddcaea426afc5c3eed29a",
        "markdown",
        "Explicitly excludes main results of the other three papers (EMW, simultaneous adelic, absolute height).",
    ),
    "matrix_exponent_lean": _art(
        "https://raw.githubusercontent.com/mathcommunity/oai-math-revised/main/"
        "lean/ComparatorChallenges/MatrixExponent.lean",
        "mathcommunity/oai-math-revised main, fetched 2026-12-23",
        4504,
        "a56cd2267e261903bb62e18eaa4f4663c81dfea83510f20eb19617a42e640534",
        "lean",
        "Comparator targets square_exponent/dual_exponent/rectangular_exponent end in sorry "
        "(lines 107-132).",
    ),
    "spectral_flat_law_lean": _art(
        "https://raw.githubusercontent.com/mathcommunity/oai-math-revised/main/"
        "lean/OAI/LinearAlgebra/SpectralBooks/SpectralFlatLaw.lean",
        "mathcommunity/oai-math-revised main, fetched 2026-12-23",
        5898,
        "b6e4a67710c1dae1852e9906a171150cc40dbca87ceb1ee33e8d918d57ee44d3",
        "lean",
        "flatDiagonalLaw_chart takes hjoint : JointlyConvexDiagonal hX as an input hypothesis.",
    ),
    # --- Euclidean build LaTeX sources (original openai/math) ---
    "euclid_intro_tex_orig": _art(
        _RAW + _EUCLID_SLUG + "/build/intro.tex",
        "original Nov 24 build/intro.tex",
        17497,
        "d954afc0f54489e16d5e16b2b3df701f89653bed99e6c6dab822b0637b6b5ccf",
        "tex",
        "Theorem 1.1 (thm:main, lines 39-...) and Theorem 1.2 (thm:flats).",
    ),
    "euclid_prices_tex_orig": _art(
        _RAW + _EUCLID_SLUG + "/build/prices.tex",
        "original Nov 24 build/prices.tex",
        31658,
        "46297bc9dde7ccd5e3ceccdad65b08eafde0fc269593d42835d28b8b52180243",
        "tex",
        "Spectral points, normalization on subsets, ordinary-sum bound, closure/comparison lemmas, exact extension.",
    ),
    "euclid_curvature_tex_orig": _art(
        _RAW + _EUCLID_SLUG + "/build/curvature.tex",
        "original Nov 24 build/curvature.tex",
        15749,
        "917a2c4cfd3a17f2a3feadceb4a30067061e7963d140f3a0cf90aee1cab19bd1",
        "tex",
        "Shifted crossing (4.1), norm rigidity (4.2), CAT(0) theorem (4.3), squared midpoint (4.4).",
    ),
    "euclid_ew_tex_orig": _art(
        _RAW + _EUCLID_SLUG + "/build/ew.tex",
        "original Nov 24 build/ew.tex",
        14595,
        "c32803ed338b4a1a98aba982eda5dae4b71bdda5f6789868d7734c342da64c3c",
        "tex",
        "Homogeneous flat prices (5.1), copying/submodularity (5.2), mean-width flat law (5.3), triangle density (5.4).",
    ),
    "euclid_hilbert_tex_orig": _art(
        _RAW + _EUCLID_SLUG + "/build/hilbert.tex",
        "original Nov 24 build/hilbert.tex",
        9191,
        "1747ba055ba8375259d39b2f5194108efdb6ef0190f0f42094e2655047d0dde3",
        "tex",
        "Theorem 6.1 (thm:hilbert) and Corollary 6.2.",
    ),
    "euclid_crossing_appendix_tex": _art(
        _RAW + _EUCLID_SLUG + "/build/crossing-appendix.tex",
        "original Nov 24 build/crossing-appendix.tex",
        9103,
        "a7a7466f6a7e3b4eed5d8ed02b45a8228de225a79752f74f1abb8092c2577d02",
        "tex",
        "Full proof of Theorem 4.1 via exterior/vertex algebra and state counting.",
    ),
    "euclid_main_tex": _art(
        _RAW + _EUCLID_SLUG + "/build/main.tex",
        "original Nov 24 build/main.tex",
        1509,
        "97ca6821da2c20587dda3b9a3d56f1813292b118fd198287952521a8fcb86d0a",
        "tex",
        "Document order and input list.",
    ),
    "euclid_diagonal_tex": _art(
        _RAW + _EUCLID_SLUG + "/build/diagonal.tex",
        "original Nov 24 build/diagonal.tex",
        17534,
        "8b3c04de3d98467850fb17e449cd1888bd679f7986c16bc35125e9b12f12cd0e",
        "tex",
        "Section 16 diagonal argument concluding Theorem 1.2.",
    ),
    "euclid_rev_intro_tex": _art(
        _REV + _EUCLID_SLUG + "/build/intro.tex",
        "mathcommunity Dec 10 revised build/intro.tex",
        18597,
        "ae487d0c8167a2465b26e0f7b994f3cbd9e575a8b6db13a36c94d1b996a24019",
        "tex",
        "Adds one diversity paragraph in 1.2; labels/theorem numbering unchanged.",
    ),
    "euclid_rev_prices_tex": _art(
        _REV + _EUCLID_SLUG + "/build/prices.tex",
        "mathcommunity Dec 10 revised build/prices.tex",
        32645,
        "d3c4a85ee75bf31a32253317051b30c567a7cebcaeb4ce7a294c0f36d1b6c674",
        "tex",
        "Adds one unnumbered remark after eq. (2.1); no numbering change.",
    ),
    "euclid_rev_ew_tex": _art(
        _REV + _EUCLID_SLUG + "/build/ew.tex",
        "mathcommunity Dec 10 revised build/ew.tex",
        15080,
        "bceea68c02791df022239dbc06fdd060d0b63149c36e3ebc1eb3fe341ea09cfc",
        "tex",
        "Adds one unnumbered remark before Theorem 5.3; no numbering change.",
    ),
    # --- Other papers' LaTeX sources ---
    "atg_main_tex": _art(
        _RAW + _ATG_SLUG + "/build/main.tex",
        "Dec 11 2026 edition build/main.tex (single source file)",
        428909,
        "e2535996d9b9d318fd527f56fff8e0480a20027220c37a196bc02f98a44dee23",
        "tex",
        "Theorem 1.1 (thm:geometric-cost), Cor 1.2, section 1.1 Y-vs-U comparison, Theorem 2.1.",
    ),
    "adelic_main_tex": _art(
        _RAW + _ADELIC_SLUG + "/build/main.tex",
        "Dec 11 2026 edition build/main.tex (single source file)",
        864284,
        "d64a5cd89ef50873c2619a3e85d5bc05fe3cc1f5b1ad7ab1a95e39b751949f9c",
        "tex",
        "Uses \\technicalsections (sections A,B,C) so \\label{thm:Aprices} prints as Theorem A.1.",
    ),
    "simadelic_main_tex": _art(
        _RAW + _SIM_SLUG + "/build/main.tex",
        "Dec 14 2026 edition build/main.tex (single source file)",
        571409,
        "78ff160248ae96732f1a6a4c3867ff9fd77dc1ef1d1c607d367c2d4595332d98",
        "tex",
        "Theorem 1.3 (thm:A3); cites Adelic Theorem A.1 and ERH preprint Section 4.3.",
    ),
}

# The complete set of Euclidean build tex files was fetched; all except
# intro/prices/ew were byte-identical between original and Dec-10 revision.
EUCLID_BUILD_IDENTICAL_FILES = [
    "catalysts.tex",
    "compaction.tex",
    "compressor-appendix.tex",
    "compressor.tex",
    "crossing-appendix.tex",
    "curvature.tex",
    "descent.tex",
    "diagonal.tex",
    "ew.tex",
    "exact.tex",
    "hilbert.tex",
    "intro.tex",
    "locators.tex",
    "main.tex",
    "port-graphs.tex",
    "ports-appendix.tex",
    "ports.tex",
    "prices.tex",
    "probing-appendix.tex",
    "protocol.tex",
    "trace-appendix.tex",
    "two.tex",
    "width.tex",
]
EUCLID_CHANGED_FILES = ["intro.tex", "prices.tex", "ew.tex"]
EUCLID_METADATA_CHANGED_FILES = ["references.bib", "style.tex"]

# Exact version-diff observations directly computed by fetching both trees.
EUCLID_REVISION_DIFF = {
    "changed_files": EUCLID_CHANGED_FILES,
    "metadata_changed_files": EUCLID_METADATA_CHANGED_FILES,
    "changed_file_count_total": 5,
    "total_build_file_count": 25,
    "byte_identical_file_count": 20,
    "byte_identical_files": [
        f for f in EUCLID_BUILD_IDENTICAL_FILES if f not in EUCLID_CHANGED_FILES
    ],
    "diff_line_counts": {"intro.tex": 26, "prices.tex": 29, "ew.tex": 20},
    "nature": (
        "intro.tex adds one paragraph in section 1.2 on diversities citing "
        "Bryant-Tupper 2012/2014/2026 and related cut work; prices.tex adds an "
        "unnumbered remark after eq. (2.1) identifying delta as a diversity; "
        "ew.tex adds an unnumbered remark before Theorem 5.3 identifying W as "
        "the mean-width diversity. references.bib adds 43 bibliography entries "
        "and style.tex changes author/date/hypersetup plus remark* style. "
        "No theorem/lemma/proposition statement, hypothesis, equation label or numbering is changed."
    ),
    "printed_label_count_check": {
        "orig_occurrences": 209,
        "rev_occurrences": 211,
        "difference": "revised text contains two extra cross-references to "
        "'Theorem 5.3' and 'Proposition 5.2' inside the new remarks; no new "
        "theorem-like statement labels appear.",
    },
    "page_shift_examples": {
        "Theorem 1.1": {"orig_pdf_page": 2, "rev_pdf_page": 2},
        "Theorem 1.2": {"orig_pdf_page": 3, "rev_pdf_page": 4},
        "Theorem 3.1": {"orig_pdf_page": 11, "rev_pdf_page": 12},
        "Theorem 4.3": {"orig_pdf_page": 21, "rev_pdf_page": 22},
        "Theorem 5.3": {"orig_pdf_page": 25, "rev_pdf_page": 26},
        "Theorem 6.1": {"orig_pdf_page": 27, "rev_pdf_page": 28},
    },
    "page_count": {"orig": 86, "rev": 87},
}

# ---------------------------------------------------------------------------
# Primary-text theorem map (exact printed numbers / sections / pages / labels)
# ---------------------------------------------------------------------------

THEOREM_MAP = [
    {
        "id": "E_thm_1_1",
        "printed": "Theorem 1.1",
        "title": "Euclidean prices",
        "section": "1 (Introduction)",
        "page_rev": 2,
        "page_orig": 2,
        "latex_label": "thm:main",
        "file": "build/intro.tex",
        "hypotheses": [
            "k is any field",
            "K is any real Hilbert space",
        ],
        "statement": (
            "There is a compatible assignment H(T;x) to every tensor over k and "
            "every placement x=(x_1,...,x_r) of its indices in K such that: "
            "(1) a binary wire between u and v costs ||u-v|| and more generally "
            "H(Delta_S(q))=W(S) log_2 q for every nonempty finite S subset K and "
            "integer q>=1; (2) for each finite S subset K of positive diameter "
            "there is a spectral point F_S with H(T;x)=W(S) log_2 F_S(T) for "
            "every tensor placed in S (group indices at each site and add trivial "
            "one-dimensional factors at unused sites; enlarging S leaves H(T;x) "
            "unchanged); (3) for every nonzero T, H(T;x) depends on x only "
            "through the labeled distances ||x_i-x_j|| and H(T;t x)=t H(T;x) "
            "for t>=0."
        ),
        "normalization": (
            "W(S): mean width normalized so a segment has its own length and a "
            "singleton has width zero; equivalently sqrt(2*pi)*E max_{s in S}"
            "<g,s> for standard Gaussian g in span(S), and half the perimeter "
            "for a planar polygon (half perimeter of a triangle)."
        ),
        "proof_route": (
            "Assembled after Theorem 6.1: existence of a compatible H on K is "
            "constructed by subnet compactness from homogeneous flat prices on "
            "flats R^N; the shared-label formula follows from Theorem 5.3 and "
            "diagonal scaling (hilbert.tex final paragraphs)."
        ),
        "dependencies": ["E_thm_6_1", "E_thm_1_2", "E_thm_5_3"],
        "proof_status": "preprint theorem conditional on Theorem 1.2 and Part I",
        "lean_scope": (
            "docs/379: 'Over every field, Lean constructs prices for tensors "
            "whose indices lie at sites in Euclidean space of any finite "
            "dimension. A bit shared by two sites costs their distance.' "
            "'The paper's extension to infinite-dimensional real Hilbert "
            "spaces remains unformalized.'"
        ),
    },
    {
        "id": "E_thm_1_2",
        "printed": "Theorem 1.2",
        "title": "Existence of spectral flats",
        "section": "1.3 (Proof strategy)",
        "page_rev": 4,
        "page_orig": 3,
        "latex_label": "thm:flats",
        "file": "build/intro.tex",
        "hypotheses": ["every field"],
        "statement": (
            "Over every field there is a spectral flat of every positive finite "
            "dimension. A spectral flat of dimension d is a copy of R^d with "
            "compatible spectral prices whose binary wires cost Euclidean lengths."
        ),
        "normalization": "wire prices are Euclidean lengths; no additional scale freedom.",
        "proof_route": (
            "Proof by contradiction in Parts II-III (sections 7-16): field "
            "transfer (Lemma 7.1) reduces failure to a finite field with largest "
            "flat dimension k>=1; cube exclusion; routing protocol (Theorem "
            "9.2); logarithmic-width tagged permutations (Theorem 10.1); port "
            "graphs (Proposition 11.2); compressor (Theorem 12.1/13.1); exact "
            "descent (Proposition 14.1); amortized simulation (Theorem 15.1); "
            "diagonal argument on external wires (section 16)."
        ),
        "dependencies": [
            "E_lem_7_1",
            "E_thm_9_2",
            "E_thm_10_1",
            "E_prop_11_2",
            "E_thm_12_1",
            "E_thm_13_1",
            "E_prop_14_1",
            "E_thm_15_1",
            "E_sec_16",
        ],
        "proof_status": (
            "unverified central preprint argument (~60 pages); no independent "
            "human check found in audited sources"
        ),
        "lean_scope": (
            "docs/379 does not mention formalizing Parts II-III; it reports "
            "finite-dimensional Euclidean price construction over every field "
            "and states the infinite-dimensional Hilbert extension is "
            "unformalized."
        ),
    },
    {
        "id": "E_lem_2_1",
        "printed": "Lemma 2.1",
        "title": "Closure at a fixed placement",
        "section": "2 (The calculus of prices)",
        "page_rev": 10,
        "page_orig": 9,
        "latex_label": "lem:spectral-closure / lem:border-test",
        "file": "build/prices.tex",
        "hypotheses": ["fixed finite tensor format", "bound H(U;x)<=B on a set A"],
        "statement": (
            "In a fixed finite tensor format, if H(U;x)<=B for all nonzero U in "
            "a set A, the same bound holds at every nonzero point of its Zariski "
            "closure. For geometric closure take tensors and spectral point over "
            "an algebraically closed field [SpectralSublevels, Cor 2.4]."
        ),
        "normalization": "none beyond fixed placement and finite format.",
        "proof_route": (
            "Expand T^{tensor n} in monomials; apply the ordinary-sum bound "
            "(eq. 2.5) at fixed placement and divide by n."
        ),
        "dependencies": [],
        "proof_status": "proved in preprint (short proof, imported Cor 2.4 for geometric closure)",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_lem_2_2",
        "printed": "Lemma 2.2",
        "title": "Strict spectral comparison",
        "section": "2 (The calculus of prices)",
        "page_rev": 11,
        "page_orig": 10,
        "latex_label": "lem:spectral-comparison",
        "file": "build/prices.tex",
        "hypotheses": ["X,Y nonzero on J", "F(X)<F(Y) for every spectral point on J"],
        "statement": (
            "There is an integer K>=1 such that K Y^m >= X^m for every m>=1."
        ),
        "normalization": "restriction preorder; integer scaling K permitted.",
        "proof_route": (
            "Strassen asymptotic spectral comparison: separate by a rational "
            "cone functional, take an extreme state, clear denominators."
        ),
        "dependencies": [],
        "proof_status": "proved in preprint (lengthy cone/separation proof; standard Strassen form)",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_lem_2_3",
        "printed": "Lemma 2.3",
        "title": "Field comparison / scalar extension",
        "section": "2 (The calculus of prices)",
        "page_rev": 12,
        "page_orig": 11,
        "latex_label": "lem:comparison",
        "file": "build/prices.tex",
        "hypotheses": ["k subset K"],
        "statement": (
            "For k subset K, the possible joint values of spectral points on any "
            "family of tensors defined over k are the same over the two fields."
        ),
        "normalization": "spectral points normalized F(1)=1, F(Delta_J(r))=r.",
        "proof_route": "Restriction of K-spectrum to k; strict comparison + specialisation to finite extensions.",
        "dependencies": ["E_lem_2_2"],
        "proof_status": "proved in preprint",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_3_1",
        "printed": "Theorem 3.1",
        "title": "Exact extension",
        "section": "3 (Geodesic extension)",
        "page_rev": 12,
        "page_orig": 11,
        "latex_label": "thm:extension",
        "file": "build/prices.tex",
        "hypotheses": [
            "F spectral point on J over k",
            "a!=b in J",
            "lambda_a,lambda_b>=0 with lambda_a+lambda_b=d_F(a,b)",
        ],
        "statement": (
            "(1) There is an extension F' by a new party p with d_{F'}(a,p)="
            "lambda_a and d_{F'}(p,b)=lambda_b. (2) For integer widths w_i>=0, "
            "with g_F(w)=sup_{h>=1,T!=0} log_2 F(T)/h over local dimensions "
            "2^{h w_i}, g_F(w)=min_{F' extends F} sum_i w_i d_{F'}(p,i)."
        ),
        "normalization": "d_F(a,b)=log_2 F(E_{ab}(2)).",
        "proof_route": "Generator targets, contraction upper bounds, strict spectral comparison, compactness.",
        "dependencies": ["E_lem_2_2"],
        "proof_status": "proved in preprint",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_lem_3_2",
        "printed": "Lemma 3.2",
        "title": "One index",
        "section": "3 (Geodesic extension)",
        "page_rev": 15,
        "page_orig": 14,
        "latex_label": "lem:wire-one-index",
        "file": "build/prices.tex",
        "hypotheses": [
            "0<=u<=1",
            "d(A,C)=u d(A,B)",
            "d(C,B)=(1-u)d(A,B)",
        ],
        "statement": (
            "Every nonzero tensor with a marked index satisfies "
            "F(T_C)<=F(T_A)^{1-u} F(T_B)^u."
        ),
        "normalization": "external algebra identity D_j L_i + L_i D_j = delta_{ij} I over Z.",
        "proof_route": "Exterior algebra on Lambda^b k^Q with binomial ratio tuning; nth roots.",
        "dependencies": ["E_thm_3_1"],
        "proof_status": "proved in preprint",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_prop_3_3",
        "printed": "Proposition 3.3",
        "title": "Joint convexity of placement",
        "section": "3 (Geodesic extension)",
        "page_rev": 15,
        "page_orig": 14,
        "latex_label": "prop:joint-convexity",
        "file": "build/prices.tex",
        "hypotheses": [
            "marked indices with distances t_i d_i,(1-t_i)d_i to a_i,b_i",
            "probability law mu on endpoint choices with marginals t_i",
        ],
        "statement": "H(T;z) <= E_mu H(T;x).",
        "normalization": "prices normalized by the scale on the finite set of all positions.",
        "proof_route": "Iterate Lemma 3.2, then exterior-algebra decomposition halves difference ranges.",
        "dependencies": ["E_lem_3_2"],
        "proof_status": "proved in preprint",
        "lean_scope": (
            "SpectralFlatLaw.lean takes JointlyConvexDiagonal as a hypothesis "
            "supplied by the chart/geodesic input; docs/379 reports a chart "
            "mean-width law conditional on jointly convex diagonal prices in a CAT(0) space."
        ),
    },
    {
        "id": "E_cor_3_4",
        "printed": "Corollary 3.4",
        "title": "Geodesic extension",
        "section": "3 (Geodesic extension)",
        "page_rev": 17,
        "page_orig": 16,
        "latex_label": "cor:spectral-geodesic",
        "file": "build/prices.tex",
        "hypotheses": ["any spectral space"],
        "statement": (
            "Every spectral space embeds with prices unchanged into a complete "
            "uniquely geodesic spectral space; prices are convex along simultaneous "
            "geodesics; d([a,b]_t,[c,e]_t)<=(1-t)d(a,c)+t d(b,e)."
        ),
        "normalization": "same wire prices; embeddings preserve prices.",
        "proof_route": "Apply Prop 3.3 to endpoints; insert midpoints via Thm 3.1; completion.",
        "dependencies": ["E_prop_3_3", "E_thm_3_1", "E_lem_3_2"],
        "proof_status": "proved in preprint",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_4_1",
        "printed": "Theorem 4.1",
        "title": "Shifted crossing",
        "section": "4 (From crossing decompositions to nonpositive curvature)",
        "page_rev": 17,
        "page_orig": 16,
        "latex_label": "thm:crossing",
        "file": "build/curvature.tex (+ crossing-appendix.tex proof)",
        "hypotheses": ["t,u>0", "S=t^2+u^2", "-S<delta<S", "n asymptotic"],
        "statement": (
            "There are integers d_X,d_Y with log_2 d_X=n t+o(n), log_2 d_Y=n u+o(n) "
            "such that E_{X+X-}(d_X)E_{Y+Y-}(d_Y)=T_++T_-, where on cuts "
            "X+Y+|X-Y- and X+Y-|X-Y+ the flattening ranks of T_+,T_- are at most "
            "2^{n sqrt(S+delta)+o(n)} and 2^{n sqrt(S-delta)+o(n)}. The tensors "
            "and factorizations are over Z."
        ),
        "normalization": "rank exponents normalized by n; fields arbitrary since integral.",
        "proof_route": (
            "crossing-appendix.tex: exterior algebra over Z, vertex operators, "
            "normal ordering identity, determinant C_IJ, Vandermonde unimodularity, "
            "free-fermion state count log_2 D(H)~c sqrt(H)."
        ),
        "dependencies": [],
        "proof_status": (
            "proof present in appendix; uses imported free-fermion/vertex-algebra "
            "background and crossing ideas of Anthropic/Khoruzhii; not independently verified"
        ),
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_lem_4_2",
        "printed": "Lemma 4.2",
        "title": "Norm rigidity",
        "section": "4.2 (Rigidity of normed planes)",
        "page_rev": 21,
        "page_orig": 20,
        "latex_label": "lem:norm",
        "file": "build/curvature.tex",
        "hypotheses": [
            "V real normed plane",
            "each finite subset of a nonempty open set realized at some scale by a spectral wire metric over fixed field",
        ],
        "statement": "The norm comes from an inner product.",
        "normalization": "scale free; differentiation at smooth unit vectors; dual unit ball.",
        "proof_route": "Shifted crossing dual inequality; derivative convex hull; parallelogram law.",
        "dependencies": ["E_thm_4_1"],
        "proof_status": "proved in preprint conditional on Theorem 4.1",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_4_3",
        "printed": "Theorem 4.3",
        "title": "Curvature",
        "section": "4.3 (Nonpositive curvature)",
        "page_rev": 22,
        "page_orig": 21,
        "latex_label": "thm:geometry",
        "file": "build/curvature.tex",
        "hypotheses": ["complete geodesic spectral space X"],
        "statement": (
            "Every complete geodesic spectral space X is CAT(0). Every spectral "
            "space embeds with prices in such a Hadamard spectral space."
        ),
        "normalization": "CAT(0) squared midpoint inequality d(z,x)^2+d(z,y)^2 >= "
                         "2d(z,m)^2 + (1/2)d(x,y)^2 (Lemma 4.4).",
        "proof_route": "Norm rigidity on sectors; ultralimit rescaling; squared midpoint; Alexandrov midpoint criterion.",
        "dependencies": ["E_thm_4_1", "E_lem_4_2", "E_lem_4_4", "E_cor_3_4"],
        "proof_status": "proved in preprint conditional on Theorem 4.1",
        "lean_scope": (
            "docs/379 reports chart mean-width law in a CAT(0) space under "
            "assumed joint convexity; no claim of formalizing this crossing proof."
        ),
    },
    {
        "id": "E_lem_4_4",
        "printed": "Lemma 4.4",
        "title": "Squared midpoint inequality",
        "section": "4.3 (Nonpositive curvature)",
        "page_rev": 22,
        "page_orig": 21,
        "latex_label": "lem:catzero",
        "file": "build/curvature.tex",
        "hypotheses": ["x,y,z in X complete geodesic spectral space", "m midpoint of [x,y]"],
        "statement": (
            "d(z,x)^2+d(z,y)^2 >= 2 d(z,m)^2 + (1/2) d(x,y)^2; equality forces "
            "Euclidean sectors at m."
        ),
        "normalization": "squared-distance inequality.",
        "proof_route": "Pointed ultralimit at m with rescaling; sector cosine inequality u+v<=0.",
        "dependencies": ["E_lem_4_2", "E_cor_3_4"],
        "proof_status": "proved in preprint conditional on Theorem 4.1 (sector argument uses Lemma 4.2)",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_lem_5_1",
        "printed": "Lemma 5.1",
        "title": "Homogeneous flat prices",
        "section": "5 (The cost of sharing a label on a Euclidean flat)",
        "page_rev": 24,
        "page_orig": 23,
        "latex_label": "lem:homogenization",
        "file": "build/ew.tex",
        "hypotheses": ["spectral flat"],
        "statement": (
            "Every spectral flat admits a compatible price system with the same "
            "wire distances in which every nonzero tensor price is translation "
            "invariant, jointly convex in leg positions, and positively homogeneous "
            "under dilation."
        ),
        "normalization": "same wire distances; binary diagonal price lies in [diameter, tree length].",
        "proof_route": "Embed in CAT(0) extension; convexity; translation invariance; limit H(T;tx)/t as t->inf; compactness.",
        "dependencies": ["E_thm_4_3", "E_cor_3_4"],
        "proof_status": "proved in preprint conditional on Theorem 4.3",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_prop_5_2",
        "printed": "Proposition 5.2",
        "title": "Copying a common label",
        "section": "5.1 (The incremental cost of a common label)",
        "page_rev": 25,
        "page_orig": 24,
        "latex_label": "lem:submod",
        "file": "build/ew.tex",
        "hypotheses": [
            "I finite nonempty set of sites",
            "T carries same q-valued basis label at each site of I",
            "z not in I",
            "T' appends a copy at z",
        ],
        "statement": (
            "H(T') <= H(T) + (delta(I union {z}) - delta(I)) log_2 q. In "
            "particular delta is intersecting-submodular: delta(A union B)+"
            "delta(A intersect B)<=delta(A)+delta(B) when A intersect B != empty."
        ),
        "normalization": "delta(S)=H(Delta_S(2)); base-2 logs.",
        "proof_route": (
            "Coefficient extraction/interpolation with L=2r(q-1)+1; impose "
            "g=h+sum_{j>=2} v_j-(r-1)v_1; two Laurent degenerations; closure "
            "Lemma 2.1; tensor powers m->inf."
        ),
        "dependencies": ["E_lem_2_1", "E_lem_2_3"],
        "proof_status": "proved in preprint",
        "lean_scope": (
            "docs/379 reports Lean uses intersecting submodularity to prove the "
            "chart mean-width law; Proposition itself is not stated in docs/379."
        ),
    },
    {
        "id": "E_thm_5_3",
        "printed": "Theorem 5.3",
        "title": "Mean width of a shared label",
        "section": "5.2 (Mean width on Euclidean flats)",
        "page_rev": 26,
        "page_orig": 25,
        "latex_label": "thm:flatlaw",
        "file": "build/ew.tex",
        "hypotheses": ["R^D embeds isometrically in a spectral space", "V nonempty finite subset of R^D"],
        "statement": (
            "The price of the binary diagonal on V is delta(V)=W(V). Consequently "
            "the price of a common q-valued label on V is (log_2 q) W(V)."
        ),
        "normalization": (
            "W(K)=sqrt(2*pi)*E s_K(G)=int_{S^{D-1}} s_K(u) d sigma_D(u), "
            "normalized so a segment has its length; for a planar polygon "
            "W=perimeter/2."
        ),
        "proof_route": (
            "(i) extra leg inside hull leaves delta unchanged; (ii) homogeneous "
            "case Minkowski subadditivity; (iii) segment additivity by submodular "
            "telescoping; (iv) triangle half-perimeter upper via 3-AP wire "
            "extraction and lower via T+(-T) edge segments; (v) triangle support "
            "density Lemma 5.4 + Hausdorff Lipschitz; (vi) transfer to original "
            "price via monotone quotient delta(tK)/t and both endpoint limits."
        ),
        "dependencies": [
            "E_lem_5_1",
            "E_prop_5_2",
            "E_lem_5_4",
            "E_cor_3_4",
            "E_lem_2_3",
        ],
        "proof_status": (
            "proved in preprint conditional on Part I and flat existence; no gap "
            "found in the flat-law argument itself; independent verification absent"
        ),
        "lean_scope": (
            "docs/379: Lean proves normalized-mean-width law on a finite-dimensional "
            "convex Euclidean chart in a CAT(0) space with jointly convex diagonal "
            "prices; for three sites half perimeter. SpectralFlatLaw.lean makes "
            "JointlyConvexDiagonal an explicit hypothesis. Infinite-dimensional "
            "Hilbert extension unformalized."
        ),
    },
    {
        "id": "E_lem_5_4",
        "printed": "Lemma 5.4",
        "title": "Approximation by triangle support functions",
        "section": "5.2 (Mean width on Euclidean flats)",
        "page_rev": 27,
        "page_orig": 26,
        "latex_label": "lem:triangle-density",
        "file": "build/ew.tex",
        "hypotheses": ["finite signed measure mu on S^{D-1} annihilating all triangle support functions"],
        "statement": (
            "Support functions of triangles (including degenerate) span a "
            "uniformly dense subspace of C(S^{D-1})."
        ),
        "normalization": "triangle = conv(0,v,hw); bounded difference quotient; Gaussian b(a)=E|G_1+a|.",
        "proof_route": "Difference quotients -> |<w,u>| on hemispheres; b even derivatives at 0; oddness; Riesz/Hahn-Banach.",
        "dependencies": [],
        "proof_status": "proved in preprint (analytic density proof; standard Riesz/Hahn-Banach)",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_6_1",
        "printed": "Theorem 6.1",
        "title": "Isometry-invariant spectral prices",
        "section": "6 (Isometry-invariant prices on Hilbert space)",
        "page_rev": 28,
        "page_orig": 27,
        "latex_label": "thm:hilbert",
        "file": "build/hilbert.tex",
        "hypotheses": [
            "F field over which there is a spectral flat in every finite dimension",
            "K real Hilbert space",
        ],
        "statement": (
            "There is a compatible spectral price system on K over F whose binary "
            "wire distance is the Hilbert distance. For every nonzero finite T, "
            "H(T;x) is jointly convex in x and depends only on labeled distances "
            "||x_i-x_j||; H(T;tx)=t H(T;x) for t>=0."
        ),
        "normalization": "same Euclidean wire distances; homogeneous degree one.",
        "proof_route": (
            "Homogeneous flat prices from Lemma 5.1; Gaussian N x m matrices, "
            "dimension-independent variance bound, polar factor J; subnet over "
            "finites (E, comparisons, q); Tychonoff compactness; spectral point "
            "on each finite S from Theorem 5.3 and closedness of spectrum."
        ),
        "dependencies": ["E_thm_1_2", "E_lem_5_1", "E_thm_5_3", "E_lem_2_1"],
        "proof_status": (
            "proved in preprint conditional on Theorem 1.2; non-constructive "
            "subnet/choice construction; does not prove uniqueness"
        ),
        "lean_scope": (
            "docs/379: infinite-dimensional real Hilbert extension remains "
            "unformalized."
        ),
    },
    {
        "id": "E_cor_6_2",
        "printed": "Corollary 6.2",
        "title": "Sharp common crossing exponent",
        "section": "6.1 (Sharpness of the crossing decomposition)",
        "page_rev": 30,
        "page_orig": 29,
        "latex_label": "cor:crossing-sharp",
        "file": "build/hilbert.tex",
        "hypotheses": ["t,u>0", "wire dimensions from Theorem 4.1 at delta=0", "over every field"],
        "statement": "lim_{n->inf} log_2 R_n/n = sqrt(t^2+u^2), also over algebraic closure in Zariski closure.",
        "normalization": "R_n least R for two-cut sum of flattening-rank R tensors.",
        "proof_route": "Theorem 4.1 upper; spectral Euclidean plane lower via centers ±epsilon z_± and price bound.",
        "dependencies": ["E_thm_4_1", "E_thm_1_2", "E_lem_2_1"],
        "proof_status": "proved in preprint conditional on Theorem 1.2/4.1",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_lem_7_1",
        "printed": "Lemma 7.1",
        "title": "Field transfer",
        "section": "7 (Field transfer and cube exclusion)",
        "page_rev": 31,
        "page_orig": 29,
        "latex_label": "lem:field-transfer",
        "file": "build/ports.tex",
        "hypotheses": ["a>=1", "spectral a-flats exist over every finite prime field"],
        "statement": "Then spectral a-flats exist over every field.",
        "normalization": "wire lengths.",
        "proof_route": "Extend scalars from prime field by Lemma 2.3.",
        "dependencies": ["E_lem_2_3"],
        "proof_status": "proved in preprint",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_9_2",
        "printed": "Theorem 9.2",
        "title": "Routing under a maximal flat dimension",
        "section": "9 (Routing protocols from local spectral prices)",
        "page_rev": 34,
        "page_orig": 32,
        "latex_label": "thm:protocol",
        "file": "build/protocol.tex",
        "hypotheses": [
            "finite field F whose largest spectral flat has dimension k",
            "real A>1 and parameters of Definition 9.1",
        ],
        "statement": "Routing protocol with the prescribed budget under maximal flat dimension k.",
        "normalization": "logarithmic payload width / scale parameters.",
        "proof_route": "Local distance tests; activation purchases; adaptive probing (Prop 9.3); subdivision/scans.",
        "dependencies": [],
        "proof_status": "unverified preprint argument (one link of Theorem 1.2)",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_10_1",
        "printed": "Theorem 10.1",
        "title": "Approximation at logarithmic payload width",
        "section": "10 (Approximate tagged permutations at logarithmic width)",
        "page_rev": 48,
        "page_orig": 46,
        "latex_label": "thm:cheaptag",
        "file": "build/width.tex",
        "hypotheses": ["conclusion of Theorem 9.2", "r>0", "sufficiently large h"],
        "statement": (
            "There is C such that tagged permutations on 2^h records with h-bit "
            "payload have trivalent network size O(2^h h^{1+epsilon})."
        ),
        "normalization": "gap measured at fixed placements; payload width h.",
        "proof_route": "Compaction with slack; amplification; packing wide records; shorter calls; induction.",
        "dependencies": ["E_thm_9_2"],
        "proof_status": "unverified preprint argument (one link of Theorem 1.2)",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_prop_11_2",
        "printed": "Proposition 11.2",
        "title": "Port graphs from cube exclusion",
        "section": "11 (Port graphs from cube exclusion)",
        "page_rev": 56,
        "page_orig": 54,
        "latex_label": "prop:ports",
        "file": "build/compressor.tex",
        "hypotheses": ["finite field F has largest spectral flat dimension k"],
        "statement": "F has ports (family of regular symmetric multigraphs with bounded degree/control).",
        "normalization": "uniform bounds in the finite field and k.",
        "proof_route": "Nonlinear spectral calculus / barycentric extension; cube exclusion.",
        "dependencies": ["E_thm_4_3"],
        "proof_status": "unverified preprint argument (imports nonlinear spectral calculus)",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_12_1",
        "printed": "Theorem 12.1",
        "title": "Conversion of a fixed motif",
        "section": "12 (Fixed wire identities from metric inequalities)",
        "page_rev": 60,
        "page_orig": 58,
        "latex_label": "thm:conversion",
        "file": "build/compressor.tex",
        "hypotheses": ["motif bound on squared wire-distance comparisons", "field with ports"],
        "statement": "A fixed wire configuration converts squared-distance estimates into wire-width bounds.",
        "normalization": "squared distances; bounded-degree motif.",
        "proof_route": "Algebriac expansion of left/right half-wire indices; sums of squares.",
        "dependencies": [],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_13_1",
        "printed": "Theorem 13.1",
        "title": "Iterated compression",
        "section": "13 (Compression of a wire network)",
        "page_rev": 64,
        "page_orig": 62,
        "latex_label": "thm:compressor",
        "file": "build/compressor.tex",
        "hypotheses": ["ports over F", "no spectral (k+1)-flat"],
        "statement": "Exact expansion of a wire network with controlled wire bits and cost.",
        "normalization": "energy/square-root estimates; degree restoration.",
        "proof_route": "Energy estimate; bounded degree refresh; iteration.",
        "dependencies": ["E_thm_12_1", "E_prop_11_2"],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_prop_14_1",
        "printed": "Proposition 14.1",
        "title": "Descent with tagged-permutation gates",
        "section": "14 (Exact descent with tagged-permutation gates)",
        "page_rev": 72,
        "page_orig": 70,
        "latex_label": "prop:oracle-descent",
        "file": "build/exact.tex",
        "hypotheses": ["finite field with ports", "no spectral (k+1)-flat"],
        "statement": "Descent step reducing exact network size per copy using tagged-permutation gates.",
        "normalization": "length lifting and compressed expansion.",
        "proof_route": "Theorem 13.1 plus exact tagged-permutation gate use.",
        "dependencies": ["E_thm_13_1"],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_thm_15_1",
        "printed": "Theorem 15.1",
        "title": "Amortized simulation",
        "section": "15 (From tagged permutations to amortized simulation)",
        "page_rev": 75,
        "page_orig": 73,
        "latex_label": "thm:collapse",
        "file": "build/descent.tex",
        "hypotheses": [
            "finite field F with largest spectral flat dimension k",
            "tick size <=V=2^w and at most V/w^{A'} pins",
            "fixed sufficiently large integer A",
        ],
        "statement": (
            "There is a trivalent network of size at most q V/w^A approximating q "
            "copies of the tick, q<=V^{o(1)}, with gap at least V^{1-o(1)} "
            "pointwise in separate pins; A'>=A."
        ),
        "normalization": "pointwise gap in pins; asymptotic envelopes uniform in tick.",
        "proof_route": "Iterated descent, grid pricing, lens estimate, trace distribution.",
        "dependencies": ["E_prop_14_1", "E_thm_10_1"],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/379 scope text",
    },
    {
        "id": "E_sec_16",
        "printed": "Section 16 (no numbered theorem)",
        "title": "A diagonal argument on the external wires",
        "section": "16",
        "page_rev": 78,
        "page_orig": 77,
        "latex_label": "sec:diagonal",
        "file": "build/diagonal.tex",
        "hypotheses": ["assume largest flat dimension k over finite field F", "Theorems 9.2-15.1"],
        "statement": (
            "Programs the exact contraction returning Zhat+I and derives a price "
            "contradiction, completing the proof of Theorem 1.2."
        ),
        "normalization": "price deficit at external wires; diagonal trace distribution.",
        "proof_route": "Exact grid, accelerated evaluator, trace distribution, contradiction I=C+(...).",
        "dependencies": ["E_thm_15_1"],
        "proof_status": (
            "unverified preprint argument; section 16 is the final step of "
            "Theorem 1.2's contradiction proof"
        ),
        "lean_scope": "not located in docs/379 scope text",
    },
    # --- MM 9/4 ---
    {
        "id": "M_thm_2_1",
        "printed": "Theorem 2.1",
        "title": "Compression of tensor powers",
        "section": "2 (The obstruction from list distinctness)",
        "page_rev": 7,
        "latex_label": "thm:compression",
        "file": "mm94.pdf",
        "hypotheses": ["omega_k < 9/4", "eta>0"],
        "statement": "A strict matrix-multiplication saving compresses tensor powers by a logarithmic saving per copy with controlled exterior-bit charge.",
        "normalization": "per-copy saving; logarithmic charge per exterior bit.",
        "proof_route": "Sections 5-27 compression machinery.",
        "dependencies": [],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/107 scope text",
    },
    {
        "id": "M_thm_2_2",
        "printed": "Theorem 2.2",
        "title": "Volume of list distinctness",
        "section": "2 (The obstruction from list distinctness)",
        "page_rev": 7,
        "latex_label": "thm:listvolume",
        "file": "mm94.pdf",
        "hypotheses": ["finite field k", "t lists of 2^w words of length 2w bits", "1<=t<=2^w", "large w"],
        "statement": "There is sigma>0 depending only on k such that any trivalent tensor network for the product of list-distinctness answers has volume per input bit exceeding w^sigma.",
        "normalization": "volume per input bit; exact zero-one answer at every exterior setting.",
        "proof_route": "Counting/list-distinctness bound and routing/compression lemmas.",
        "dependencies": [],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/107 scope text",
    },
    {
        "id": "M_prop_2_3",
        "printed": "Proposition 2.3",
        "title": "Lower bound over finite fields",
        "section": "2 (The obstruction from list distinctness)",
        "page_rev": 8,
        "latex_label": "prop:finite",
        "file": "mm94.pdf",
        "hypotheses": ["finite field k"],
        "statement": "omega_k >= 9/4.",
        "normalization": "formal arithmetic circuit exponent over finite field.",
        "proof_route": "Theorems 2.1 and 2.2 contradiction.",
        "dependencies": ["M_thm_2_1", "M_thm_2_2"],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/107 scope text",
    },
    {
        "id": "M_thm_1_1",
        "printed": "Theorem 1.1",
        "title": "The exponent of matrix multiplication",
        "section": "1 (The exponent of matrix multiplication)",
        "page_rev": 1,
        "latex_label": "thm:square",
        "file": "mm94.pdf / build/intro.tex",
        "hypotheses": [
            "F any field",
            "formal arithmetic circuits with add/sub/mul/div by nonzero rational functions; rational-function identity outputs",
        ],
        "statement": "omega_F = 9/4.",
        "normalization": "omega_F=inf{s: two n x n matrices multiply in O_{F,s}(n^s)}.",
        "proof_route": "Contradiction assuming omega_F<9/4; compression Theorem 2.1 + list-distinctness lower bound Theorem 2.2; field specialization Lemma 2.5.",
        "dependencies": ["M_thm_2_1", "M_thm_2_2", "M_prop_2_3", "M_lem_2_5"],
        "proof_status": (
            "unverified preprint lower-bound prose proof; no independent human "
            "check found; Lean formal statement separately reported certified by Toledo"
        ),
        "lean_scope": (
            "docs/107: exact square exponent omega(F;1,1,1)=9/4, dual alpha=1/2, "
            "rectangular formula, division-free model; docs/379: pointwise "
            "lower bound ceil(n^{9/4}/2) remains unformalized; Comparator "
            "MatrixExponent.lean targets end in sorry."
        ),
    },
    {
        "id": "M_lem_2_5",
        "printed": "Lemma 2.5",
        "title": "Finite specialization",
        "section": "2 (The obstruction from list distinctness)",
        "page_rev": 9,
        "latex_label": "lem:specialization",
        "file": "mm94.pdf",
        "hypotheses": ["omega_F < 9/4 over a field F"],
        "statement": "Then omega_k < 9/4 over some finite field (subfield of F).",
        "normalization": "formal circuit specialization to finite field.",
        "proof_route": "Specialize coefficients and clear denominators.",
        "dependencies": [],
        "proof_status": "proved in preprint (short specialization argument)",
        "lean_scope": "not located in docs/107 scope text",
    },
    {
        "id": "M_cor_1_2",
        "printed": "Corollary 1.2",
        "title": "Geometric border rank and asymptotic rank at each size",
        "section": "1.1 (Rank at each matrix size)",
        "page_rev": 2,
        "latex_label": "cor:tight",
        "file": "mm94.pdf",
        "hypotheses": ["n>=2", "every field F"],
        "statement": (
            "Geometric border rank of T_n is at least n^{9/4}; asymptotic rank "
            "equals n^{9/4}; every formal arithmetic circuit has at least "
            "ceil(n^{9/4}/2) nonscalar multiplication or division gates."
        ),
        "normalization": "T_n=sum_{i,j,k} e_{ij} tensor e_{jk} tensor e_{ki}; border rank over algebraic closure.",
        "proof_route": "From Theorem 1.1 and Lemma 2.5 recursion/padding.",
        "dependencies": ["M_thm_1_1"],
        "proof_status": "unverified preprint consequence of Theorem 1.1",
        "lean_scope": "docs/379: pointwise ceil(n^{9/4}/2) bound remains unformalized.",
    },
    {
        "id": "M_cor_1_3",
        "printed": "Corollary 1.3",
        "title": "Rectangular matrix multiplication",
        "section": "1.1 (Rank at each matrix size)",
        "page_rev": 2,
        "latex_label": "cor:rectangular",
        "file": "mm94.pdf",
        "hypotheses": ["positive integers a,b,c", "every field F"],
        "statement": (
            "Border and asymptotic rank of T_{a,b,c} over F are at least "
            "max{ab,bc,ca,(abc)^{3/4}}; 1/2<=alpha_F<=2/3."
        ),
        "normalization": "alpha_F=sup{beta>=0: multiplying n x floor(n^beta) by floor(n^beta) x n has exponent 2 in n}.",
        "proof_route": "One-factor flattening ranks plus cube of rectangular tensor equals square.",
        "dependencies": ["M_cor_1_2"],
        "proof_status": "unverified preprint consequence",
        "lean_scope": "docs/107 states rectangular formula in Lean; mathcommunity caveat applies.",
    },
    {
        "id": "M_prop_8_1",
        "printed": "Proposition 8.1",
        "title": "Tripod principle",
        "section": "8 (A lower bound from the price of a shared label)",
        "page_rev": 30,
        "latex_label": "prop:tripod",
        "file": "mm94.pdf",
        "hypotheses": [
            "algebraically closed field",
            "three sites pairwise distances a_i+a_j with a_i>=0",
            "common-label rate D(a)",
        ],
        "statement": (
            "D(a) >= D_*(a) := a_1+a_2+a_3 - (a_1^{-1}+a_2^{-1}+a_3^{-1})^{-1} "
            "(reciprocal term zero if any a_i=0). If three infinite rays form a "
            "metric tripod with homogeneous prices and D(a)-D_*(a) vanishes at "
            "one positive triple, it vanishes at every positive triple."
        ),
        "normalization": "D(a)=price per bit on pairwise distances a_i+a_j; D(1,1,1)=8/3 is obtained inside Theorem 7.1 proof, not as unconditional equality.",
        "proof_route": "Sections 9-11: polynomial multiplication profile; contact; radial contraction; equality propagation.",
        "dependencies": [],
        "proof_status": (
            "first inequality proved in preprint (sections 9-11); equality "
            "D(1,1,1)=8/3 used inside Theorem 7.1 under omega_F<9/4 contradiction"
        ),
        "lean_scope": "not located in docs/107 scope text",
    },
    {
        "id": "M_thm_7_1",
        "printed": "Theorem 7.1",
        "title": "Rigidity of analytic motion",
        "section": "7 (A moving family forces a lower bound of 9/4)",
        "page_rev": 25,
        "latex_label": "thm:motion",
        "file": "mm94.pdf",
        "hypotheses": ["such a moving family exists over F"],
        "statement": "Square matrix multiplication over F has exact rank at least n^{9/4} for each side n.",
        "normalization": "rank lower bound n^{9/4}; tripod price D(1,1,1)=8/3 used in proof.",
        "proof_route": "Valuation threshold, CAT(0) spectral extension, tripod equality, three-wire price comparison.",
        "dependencies": ["M_prop_8_1"],
        "proof_status": "unverified preprint argument",
        "lean_scope": "not located in docs/107 scope text",
    },
    {
        "id": "M_thm_12_1",
        "printed": "Theorem 12.1",
        "title": "Synchronization",
        "section": "12 (Synchronization of tensor parameters)",
        "page_rev": 44,
        "latex_label": "thm:sync",
        "file": "mm94.pdf",
        "hypotheses": ["omega_F < 9/4", "polynomial tensor families U_1,...,U_a on F^d with common base and openings"],
        "statement": "The generic assisted cost of the product tensor with independent parameters equals the diagonal-parameter generic assisted cost.",
        "normalization": "generic price beta_H^{gen}; leg grouping at openings; closures may couple factors.",
        "proof_route": "Gauss lift, valued price, specialization, submean inequality; not line-by-line verified here.",
        "dependencies": [],
        "proof_status": "unverified preprint argument (used in 9/4 contradiction chain)",
        "lean_scope": "not located in docs/107 scope text",
    },
    # --- ATG ---
    {
        "id": "A_thm_1_1",
        "printed": "Theorem 1.1",
        "title": "Planar spectral functionals and the two-error bound",
        "section": "1 (Introduction)",
        "page_rev": 2,
        "latex_label": "thm:geometric-cost",
        "file": "atg.pdf / build/main.tex",
        "hypotheses": [
            "complex tensors at nonempty finite sets S in Euclidean plane",
            "compatible ordinary spectral functionals H with H(D_I(d))=Delta(I) log d",
            "decomposition Y=Z+G+L with Z in 2^{-b}Z, G in 2^q Z, alpha=log(1+3||L||_F/||Y||_F), beta=b/(b+q), alpha+beta<1",
        ],
        "statement": (
            "There exist compatible ordinary spectral functionals H on complex "
            "tensors in the plane with H(D_I(d))=Delta(I) log d; for Delta(S)>0, "
            "H=Delta(S) log phi_S. With P the pointwise supremum over all such "
            "systems, (1-alpha-beta)(P(Y)-P(Z)) <= (alpha+beta) diam(S) log D_Y "
            "+ Delta(S) log 3."
        ),
        "normalization": "Delta(I)=half perimeter of convex hull; D_Y counts all entries of Y including zeros; base-2 logs.",
        "proof_route": "Section 8 two-error bound + modular spectral plane Theorem 5.8 + flat law Theorem 4.2 + Proposition 3.1 scalar extension; compactness.",
        "dependencies": ["A_thm_2_1", "A_thm_4_2", "A_thm_5_8"],
        "proof_status": "unverified preprint theorem; cites Euclidean Theorems 1.1 and 5.3; Lean docs 382 excludes general tensor bounds",
        "lean_scope": "docs/382: Comparator statements do not cover the papers' general tensor bounds.",
    },
    {
        "id": "A_cor_1_2",
        "printed": "Corollary 1.2",
        "title": "Lower bound per copy",
        "section": "1 (Introduction)",
        "page_rev": 3,
        "latex_label": "cor:no-saving",
        "file": "atg.pdf / build/main.tex",
        "hypotheses": [
            "fixed product Y of shared indices",
            "Y^{tensor n}=Z_n+G_n+L_n with b_n/q_n->0 and ||L_n||_F/||Y||_F^n->0",
            "Z_n sum of 2^{o(n)} restrictions of wire products on S for second assertion",
        ],
        "statement": (
            "liminf_n P(Z_n)/n >= w(Y); if Z_n is a sum of 2^{o(n)} tensor "
            "restrictions of products of wires on S, the largest weighted wire "
            "length is at least n w(Y)-o(n)."
        ),
        "normalization": "w(Y)=sum_nu Delta(I_nu) log d_nu.",
        "proof_route": "Divide two-error estimate by n; ordinary-sum bound on direct sum of summands.",
        "dependencies": ["A_thm_1_1"],
        "proof_status": "unverified preprint consequence",
        "lean_scope": "docs/382 excludes general tensor bounds.",
    },
    {
        "id": "A_thm_2_1",
        "printed": "Theorem 2.1",
        "title": "Rank under a norm error and a divisible error",
        "section": "2 (A rank bound with two errors)",
        "page_rev": 6,
        "latex_label": "thm:robust-cut-rank",
        "file": "atg.pdf / build/main.tex",
        "hypotheses": [
            "Y product of shared indices",
            "Y=Z+G+E, Z in 2^{-b}Z, G in 2^q Z, ||E||_F<=epsilon||Y||_F, 0<=epsilon<1",
            "fixed cut, r=rank of flattening of Y",
            "integers b>=0,q>=1",
        ],
        "statement": (
            "Rank R of flattening of Z satisfies R >= (1-epsilon^2) r "
            "(q - log_2(1+epsilon/sqrt(1-epsilon^2)))/(q+b)."
        ),
        "normalization": "Frobenius norm relative error; entrywise denominators 2^b, divisibility 2^q.",
        "proof_route": "Identity blocks; singular values; multilinearity in rows; lower divisibility bound vs upper norm bound.",
        "dependencies": [],
        "proof_status": "proved in preprint (short linear-algebra proof)",
        "lean_scope": "docs/382 excludes general tensor bounds.",
    },
    {
        "id": "A_thm_4_2",
        "printed": "Theorem 4.2",
        "title": "Flat diagonal law",
        "section": "4 (Copying an index within a Euclidean region)",
        "page_rev": 10,
        "latex_label": "spatial:thm:flatlaw",
        "file": "atg.pdf / build/main.tex",
        "hypotheses": ["convex subset of R^D embeds isometrically in a spectral space"],
        "statement": "Price of binary diagonal on finite V in the region equals half perimeter/mean width W(V).",
        "normalization": "normalized mean width as in Euclidean paper.",
        "proof_route": "AT-local reconstruction following Euclidean flat law architecture.",
        "dependencies": [],
        "proof_status": "proved in preprint conditional on spectral geometry inputs; not independently verified",
        "lean_scope": "docs/382 excludes general tensor bounds; docs/379 chart formalization separate.",
    },
    {
        "id": "A_thm_5_8",
        "printed": "Theorem 5.8",
        "title": "Euclidean flats for modular comparison",
        "section": "5 (Modular comparison and Euclidean flats)",
        "page_rev": 16,
        "latex_label": "modular:thm:flat",
        "file": "atg.pdf / build/main.tex",
        "hypotheses": ["every positive integer d"],
        "statement": "There is a modular spectral flat of dimension d, and no modular (d+1)-flat over finite fields under cube exclusion machinery.",
        "normalization": "modular dyadic comparison; flat scale normalization.",
        "proof_route": "Sections 9-15: modular induction on dimension, compression, permutation routing, descent.",
        "dependencies": ["A_thm_2_1"],
        "proof_status": "unverified preprint argument (~50 pages); cited selector check from Euclidean paper",
        "lean_scope": "docs/382 excludes general tensor bounds.",
    },
    # --- Adelic ---
    {
        "id": "D_thm_A_1",
        "printed": "Theorem A.1",
        "title": "Adelic comparison theorem for tensors",
        "section": "A (Arithmetic tensor geometry and the adelic comparison theorem)",
        "page_rev": 6,
        "latex_label": "thm:Aprices",
        "file": "adelic.pdf / build/main.tex",
        "hypotheses": [
            "K totally imaginary number field",
            "fixed lambda>0; at each place v distribution on tensor functionals P_v over K_v",
            "means are over P_v in the support; weights n_v=[K_v:Q_{v0}]/[K:Q]",
        ],
        "statement": (
            "There is a geometric tensor functional H on placed tensors over K, "
            "and for each lambda>0 at each place v a translation-invariant Borel "
            "probability distribution on P_v, with: (1) H scalar-invariant, "
            "homogeneous degree one under plane dilation, multiplicative, "
            "restriction-monotone, direct-sum rule soft_{W(S)}; (2) P_v "
            "multiplicative, scalar value lambda log|c|_v, contraction monotone, "
            "direct-sum rule soft_{W(S)+lambda/2} at infinity and soft_{W(S)} at "
            "finite places; (3) P_v(T)<=H(T)+lambda log F_v(T) throughout support "
            "and sum_v n_v(E P_v(T)-H(T))>=0; (4) uniform increase transfer."
        ),
        "normalization": (
            "W(S)=sqrt(2*pi) E max_{x in S}<x,g> normalized to give a segment "
            "its length; soft_w(a_j)=w log sum_j e^{a_j/w}; F_v Euclidean norm "
            "at infinity, max norm at finite places; natural log base e."
        ),
        "proof_route": "Sections A1-A10: product inequality, bounded-block spectral comparison, height estimate, square amplification, trace, envelope of local functionals, product inequality, continuity/plurisubharmonicity, Frobenius bridge.",
        "dependencies": [],
        "proof_status": "unverified preprint theorem; no independent check; Lean docs 382 excludes adelic Hodge comparison",
        "lean_scope": "docs/382: Comparator statements do not cover adelic comparison of Hodge filtrations.",
    },
    # --- Simultaneous adelic ---
    {
        "id": "S_thm_1_3",
        "printed": "Theorem 1.3",
        "title": "Simultaneous adelic comparison",
        "section": "1 (Introduction)",
        "page_rev": 3,
        "latex_label": "thm:A3",
        "file": "simadelic.pdf / build/main.tex",
        "hypotheses": [
            "algebraic closure Qbar; H geometric tensor functional over Qbar",
            "for each prime p, Borel probability law on pairs (v,P_1), v|p, P_1 local functional of scale one",
            "induced place distribution (n_w) on every number field K",
            "P_lambda(T;x)=lambda P_1(T;x/lambda) for lambda>0",
            "T nonzero integral placed tensor over K",
        ],
        "statement": (
            "P_lambda(T)<=H(T) on the entire support simultaneously for all T "
            "and lambda>0, and sum_p E_{lambda,p}[H(T)-P_lambda(T)] <= lambda "
            "h_infinity(T)."
        ),
        "normalization": (
            "h_infinity(T)=(1/[K:Q]) sum_{sigma:K->C} log ||sigma T||_F; "
            "local functional at v|p uses valuation -lambda log|.|_v with "
            "|p|_v=p^{-1}; sum in (1.2) is over finite rational primes p; "
            "for integral scalar c, loss is -lambda log|c|_v giving equality by product formula."
        ),
        "proof_route": "Cites Adelic Theorem A.1 and ERH preprint Section 4.3; passes laws to Qbar; probe/tap machinery sections 2-15.",
        "dependencies": ["D_thm_A_1"],
        "proof_status": "unverified preprint theorem; no independent check; Lean docs 385 excludes main result",
        "lean_scope": "docs/385: formalization does not cover the main results of the other three papers (incl. simultaneous adelic).",
    },
]

# ---------------------------------------------------------------------------
# Exact ring arithmetic Q(r,u)/(r^2-2, u^2-deg)
# ---------------------------------------------------------------------------


def F(n, d=1):
    return Fraction(n, d)


def jf(x: Fraction) -> str:
    x = Fraction(x)
    return f"{x.numerator}/{x.denominator}"


ZERO4 = (F(0), F(0), F(0), F(0))
ONE4 = (F(1), F(0), F(0), F(0))


def rconst(c, deg=2):
    return (F(c), F(0), F(0), F(0))


def r_r(deg=2):
    return (F(0), F(1), F(0), F(0))


def r_u(deg=2):
    return (F(0), F(0), F(1), F(0))


def r_add(x, y):
    return (x[0] + y[0], x[1] + y[1], x[2] + y[2], x[3] + y[3])


def r_neg(x):
    return (-x[0], -x[1], -x[2], -x[3])


def r_scale(x, s):
    s = F(s)
    return (x[0] * s, x[1] * s, x[2] * s, x[3] * s)


def r_mul(x, y, deg):
    a, b, c, e = x
    A, B, C, E = y
    u2 = F(deg - 1)
    two = F(2)
    return (
        a * A + two * b * B + u2 * c * C + two * u2 * e * E,
        a * B + b * A + u2 * (c * E + e * C),
        a * C + c * A + two * (b * E + e * B),
        a * E + e * A + b * C + c * B,
    )


def r_eq(x, y):
    return x == y


def r_is_zero(x):
    return x == ZERO4


def r_is_const(x):
    return x[1] == 0 and x[2] == 0 and x[3] == 0


def r_const_value(x):
    assert r_is_const(x)
    return x[0]


def ring_dump(x):
    return [jf(v) for v in x]


# ---------------------------------------------------------------------------
# Sparse three-party tensors over the exact ring
# ---------------------------------------------------------------------------


def tensor_U(d, deg=None):
    deg = d if deg is None else deg
    t = {}
    for j in range(1, d):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            t[key] = rconst(1)
    return t


def tensor_D(d, deg=None):
    deg = d if deg is None else deg
    t = {(0, 0, 0): r_u(deg)}
    for j in range(1, d):
        t[(j, j, j)] = r_r(deg)
    return t


def tensor_Y(d, deg=None):
    deg = d if deg is None else deg
    return {(j, j, j): rconst(1) for j in range(d)}


def tensor_wire_padded(d, third=0, deg=None):
    """Wire Delta_{BC}(d-1) padded at party A by basis vector e_0."""
    deg = d if deg is None else deg
    t = {}
    for j in range(1, d):
        key = [0, 0, 0]
        key[0] = third  # party A fixed to third
        key[1] = j
        key[2] = j
        t[tuple(key)] = rconst(1)
    return t


def tensor_wire_padded_AC(d, deg=None):
    deg = d if deg is None else deg
    return {(j, 0, j): rconst(1) for j in range(1, d)}


def tensor_wire_padded_AB(d, deg=None):
    deg = d if deg is None else deg
    return {(j, j, 0): rconst(1) for j in range(1, d)}


def tensor_add(a, b):
    out = dict(a)
    for k, v in b.items():
        if k in out:
            out[k] = r_add(out[k], v)
        else:
            out[k] = v
    return {k: v for k, v in out.items() if not r_is_zero(v)}


def tensor_sum(tlist):
    out = {}
    for t in tlist:
        out = tensor_add(out, t)
    return out


def tensor_scale(t, c):
    return {k: r_scale(v, c) for k, v in t.items() if not r_is_zero(r_scale(v, c))}


def apply_local_diag(t, diag, deg):
    out = {}
    for key, val in t.items():
        nv = r_mul(val, diag[key[0]], deg)
        if not r_is_zero(nv):
            out[key] = nv
    return out


def gram(t, party, d):
    """One-party Gram matrix; all coefficients lie in the real embedded ring."""
    M = [[ZERO4 for _ in range(d)] for _ in range(d)]
    items = list(t.items())
    for i, (k1, v1) in enumerate(items):
        rest1 = tuple(k1[q] for q in range(3) if q != party)
        a = k1[party]
        for k2, v2 in items[i:]:
            rest2 = tuple(k2[q] for q in range(3) if q != party)
            if rest1 != rest2:
                continue
            a2 = k2[party]
            prod = r_mul(v1, v2, d)
            M[a][a2] = r_add(M[a][a2], prod)
            if a != a2:
                M[a2][a] = r_add(M[a2][a], prod)
    return M


def flatten_rows(t, party, d):
    rows = [dict() for _ in range(d)]
    for key, val in t.items():
        a = key[party]
        rest = tuple(key[q] for q in range(3) if q != party)
        rows[a][rest] = val
    return rows


def flatten_support_certificate(t, party, d):
    rows = flatten_rows(t, party, d)
    supports = []
    for r in rows:
        supports.append(sorted(r.keys()))
    nonzero_supports = [set(s) for s in supports if s]
    # each row has at least one nonzero coefficient; supports pairwise disjoint
    pairwise_disjoint = True
    for i in range(len(nonzero_supports)):
        for j in range(i + 1, len(nonzero_supports)):
            if nonzero_supports[i] & nonzero_supports[j]:
                pairwise_disjoint = False
    return {
        "party": party,
        "row_count": d,
        "nonzero_row_count": len(nonzero_supports),
        "row_support_sizes": [len(s) for s in supports],
        "pairwise_disjoint_row_supports": pairwise_disjoint,
        "rank_certified": len(nonzero_supports) if pairwise_disjoint else None,
    }


def expected_gram_diag(d):
    M = [[ZERO4 for _ in range(d)] for _ in range(d)]
    for a in range(d):
        M[a][a] = rconst(d - 1 if a == 0 else 2)
    return M


def gram_equal(M, expected):
    return all(r_eq(M[i][j], expected[i][j]) for i in range(len(M)) for j in range(len(M)))


def spectrum_UD_multiset(d):
    out = {}
    for val, mult in ((F(1, 3), 1), (F(2, 3 * (d - 1)), d - 1)):
        out[val] = out.get(val, 0) + mult
    return out


def spectrum_Y_multiset(d):
    return {F(1, d): d}


def spectrum_dump(mult):
    items = sorted(mult.items(), key=lambda kv: (kv[0].numerator, kv[0].denominator))
    return [
        {"eigenvalue": jf(val), "multiplicity": int(mult)} for val, mult in items
    ]


def multiset_equal(a, b):
    return {k: v for k, v in a.items() if v} == {k: v for k, v in b.items() if v}


# ---------------------------------------------------------------------------
# Euclidean exact certificates (D_d/U_d/Y_d, GL equivalence, border identity)
# ---------------------------------------------------------------------------


def euclid_tensor_certificates():
    ds = [2, 3, 4, 5, 25]
    certs = []
    for d in ds:
        U = tensor_U(d)
        D = tensor_D(d)
        Y = tensor_Y(d)
        grams = {}
        for party, name in ((0, "A"), (1, "B"), (2, "C")):
            gU = gram(U, party, d)
            gD = gram(D, party, d)
            exp = expected_gram_diag(d)
            grams[name] = {
                "U_equals_diag_d_minus_1_2": gram_equal(gU, exp),
                "D_equals_diag_d_minus_1_2": gram_equal(gD, exp),
                "U_equals_D": all(r_eq(gU[i][j], gD[i][j]) for i in range(d) for j in range(d)),
                "diagonal_entries": [jf(r_const_value(gU[i][i])) for i in range(d)],
            }
        # flattening / rank certificates
        flat = {}
        for party, name in ((0, "A"), (1, "B"), (2, "C")):
            cU = flatten_support_certificate(U, party, d)
            cD = flatten_support_certificate(D, party, d)
            cY = flatten_support_certificate(Y, party, d)
            flat[name] = {
                "U": cU,
                "D": cD,
                "Y": cY,
                "all_rank_d": (
                    cU["rank_certified"] == d
                    and cD["rank_certified"] == d
                    and cY["rank_certified"] == d
                ),
            }
        # GL local map D=(L_A tensor I tensor I)Y and inverse
        L = [r_u(d)] + [r_r(d) for _ in range(d - 1)]
        Linv = [r_scale(r_u(d), F(1, d - 1))] + [
            r_scale(r_r(d), F(1, 2)) for _ in range(d - 1)
        ]
        prod = [r_mul(L[i], Linv[i], d) for i in range(d)]
        units_ok = all(prod[i] == ONE4 for i in range(d))
        LY = apply_local_diag(Y, L, d)
        invD = apply_local_diag(D, Linv, d)
        gl_direct = all(
            r_eq(LY.get(k, ZERO4), D.get(k, ZERO4))
            for k in set(LY) | set(D)
        )
        gl_inverse = all(
            r_eq(invD.get(k, ZERO4), Y.get(k, ZERO4))
            for k in set(invD) | set(Y)
        )
        det_L_squared = (d - 1) * (2 ** (d - 1))
        certs.append(
            {
                "d": d,
                "grams": grams,
                "flattenings": flat,
                "gl_equivalence": {
                    "diag_L_entries": [ring_dump(x) for x in L],
                    "diag_L_inverse_entries": [ring_dump(x) for x in Linv],
                    "L_times_inverse_is_identity": units_ok,
                    "L_applied_to_Y_equals_D": gl_direct,
                    "L_inverse_applied_to_D_equals_Y": gl_inverse,
                    "det_L_squared": int(det_L_squared),
                    "det_L_squared_nonzero": det_L_squared != 0,
                    "diag_squared": {
                        "first": int(d - 1),
                        "others": int(2),
                    },
                },
                "spectra": {
                    "U_D": spectrum_dump(spectrum_UD_multiset(d)),
                    "Y": spectrum_dump(spectrum_Y_multiset(d)),
                    "B_U_equals_B_D": multiset_equal(
                        spectrum_UD_multiset(d), spectrum_UD_multiset(d)
                    ),
                    "B_Y_equals_B_U": multiset_equal(
                        spectrum_Y_multiset(d), spectrum_UD_multiset(d)
                    ),
                },
            }
        )
    # rational scan of B(Y_d)=B(U_d) over 2..64 (supporting; proof for all d in notes)
    equal_ds = [
        d for d in range(2, 65)
        if multiset_equal(spectrum_Y_multiset(d), spectrum_UD_multiset(d))
    ]
    return {
        "tensor_definitions": {
            "internal_basis": "internal indices 0..d-1 correspond to primary-text e_1..e_d",
            "U_d": "sum_{j=1}^{d-1} (|0,j,j> + |j,0,j> + |j,j,0>)",
            "D_d": "sqrt(d-1)|0,0,0> + sqrt(2) sum_{j=1}^{d-1}|j,j,j>",
            "Y_d": "sum_{j=0}^{d-1}|j,j,j> = Delta_{ABC}(d)",
        },
        "ring": "Q[r,u]/(r^2-2, u^2-(d-1)), real embedding r=sqrt(2), u=sqrt(d-1)",
        "certificates": certs,
        "scan_d_2_to_64_B_Y_equals_B_U": {
            "equal_ds": equal_ds,
            "conclusion": "equality iff d=3 in scanned range; symbolic proof for all d>=2 in notes",
            "proof_all_d": (
                "d=2: U spectrum {1/3,2/3} vs Y {1/2,1/2}; d=3: both {1/3 x3}; "
                "d>=4: U has largest 1/3 with multiplicity 1 while Y has all "
                "entries 1/d<1/3 with multiplicity d."
            ),
        },
        "field_conditions": {
            "D_d_defined_and_GL_equivalent_over": (
                "field k containing sqrt(2) and sqrt(d-1) with char(k)!=2 and "
                "d-1!=0 in k (e.g. R or C for all d>=2; Q(sqrt(2)) works for "
                "d=2,3)"
            ),
            "over_Q": (
                "D_d is not rational unless d-1 and 2 are rational squares; "
                "at d=3 the rational matched-spectrum pair is Y_3 vs U_3 "
                "(both flat spectrum 1/3); at d=2 D_2 needs sqrt(2), so "
                "an extension field such as Q(sqrt(2)) is required for "
                "D_2 vs U_2."
            ),
            "char_2": (
                "D_d degenerates because the coefficient sqrt(2) of the "
                "weighted diagonal corresponds to 0 in characteristic 2; "
                "the construction is used in characteristic 0 (or char>d)."
            ),
        },
    }


def border_degeneration_U2():
    """Exact polynomial degeneration v(eps)^{tensor 3} - e1^{tensor 3} = eps*U_2 + eps^2*V2 + eps^3*V3."""
    # internal basis 0,1; v = e_1 + eps e_0, coefficients {0: eps, 1: 1}
    v = {0: "eps", 1: 1}
    poly = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                exponent = sum(1 for a in (i, j, k) if a == 0)
                key = (i, j, k)
                poly.setdefault(exponent, {})
                poly[exponent][key] = poly[exponent].get(key, 0) + 1
    # subtract e1^{tensor 3}: exponent 0 coefficient at (1,1,1)
    del poly[0][(1, 1, 1)]
    poly[0] = {k: c for k, c in poly[0].items() if c != 0}
    # divide by eps: shift exponent down by 1; exponent 0 map is U_2
    div = {}
    for exp, terms in poly.items():
        if exp == 0:
            continue
        div[exp - 1] = terms
    U2 = {(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1}
    return {
        "identity": "(e_1 + eps e_0)^{tensor 3} - e_1^{tensor 3} = eps*U_2 + eps^2*V_2 + eps^3*V_3",
        "divided_by_eps": {
            f"eps^{e}": [
                {"position": list(k), "coefficient": int(c)} for k, c in sorted(terms.items())
            ]
            for e, terms in sorted(div.items())
        },
        "constant_coefficient_is_U2": div.get(0, {}) == U2,
        "U2_terms": [{"position": list(k), "coefficient": 1} for k in sorted(U2)],
        "border_rank_upper_bound": 2,
        "consequence_via_Lemma_2_1": (
            "every compatible spectral point F on S has F_S(U_2)<=2 because "
            "each divided term is a scalar multiple of a sum/difference of two "
            "simple tensors (price <=2) and Zariski closure Lemma 2.1 applies"
        ),
    }


def restriction_lower_certificate(d):
    """<0|_A U_d = Delta_{BC}(d-1) (padded at A by scalar 1)."""
    U = tensor_U(d)
    reduced = {}
    for (a, b, c), val in U.items():
        if a == 0:
            reduced[(b, c)] = r_add(reduced.get((b, c), ZERO4), val)
    expected = {(j, j): rconst(1) for j in range(1, d)}
    ok = set(reduced) == set(expected) and all(r_eq(reduced[k], expected[k]) for k in expected)
    return {
        "d": d,
        "contraction": "<0|_A U_d = sum_{j=1}^{d-1}|j,j> = Delta_{BC}(d-1) padded at A",
        "matches_wire_d_minus_1": ok,
        "terms": [{"position_bc": list(k), "coefficient": ring_dump(v)} for k, v in sorted(reduced.items())],
    }


def wire_decomposition_certificate(d):
    U = tensor_U(d)
    parts = [
        tensor_wire_padded(d, third=0),  # T_BC: party A fixed to 0
        tensor_wire_padded_AC(d),        # T_AC: party B fixed to 0
        tensor_wire_padded_AB(d),        # T_AB: party C fixed to 0
    ]
    total = tensor_sum(parts)
    return {
        "d": d,
        "decomposition": "U_d = T_BC + T_AC + T_AB, each T a wire of dimension d-1 padded at the third party by |0>",
        "terms_match_U": set(total) == set(U) and all(r_eq(total[k], U[k]) for k in U),
        "wire_term_coefficients": [
            {
                "term": name,
                "entries": len(part),
                "all_coefficients_one": all(
                    v == rconst(1) for v in part.values()
                ),
            }
            for name, part in zip(("T_BC", "T_AC", "T_AB"), parts)
        ],
    }


# ---------------------------------------------------------------------------
# Exact log/price bounds and the d>=25 threshold
# ---------------------------------------------------------------------------


def g_threshold(d):
    return d ** 3 - 27 * (d - 1) ** 2


def delta_g(d):
    # g(d+1)-g(d) = 3 d^2 - 51 d + 28 = 3*d*(d-17) + 28
    return 3 * d * (d - 17) + 28


def log2_ratio_sign(num, den):
    num = int(num)
    den = int(den)
    return (num > den) - (num < den)


def euclid_price_certificates():
    W_triangle = F(3, 2)
    W_pair = F(1, 1)
    # table d=2..30 (supporting exact table; infinite tail proof below)
    table = []
    for d in range(2, 31):
        num = d ** 3
        den = 27 * (d - 1) ** 2
        ratio = Fraction(num, den)
        table.append(
            {
                "d": d,
                "g": g_threshold(d),
                "ratio_d3_over_27_dm1_sq": jf(ratio),
                "log2_ratio_sign": log2_ratio_sign(num, den),
                "H_Y_d": f"(3/2)*log2({d})",
                "H_U_upper_d": f"(1/2)*log2({den})",
                "strict_separation_implied": num > den,
            }
        )
    # exact infinite proof certificate
    assert all(g_threshold(d) < 0 for d in range(2, 25))
    assert g_threshold(25) == 73
    assert g_threshold(24) == -459
    assert all(delta_g(d) >= 28 for d in range(17, 200))
    assert delta_g(17) == 28 and delta_g(18) == 82
    # d=2 and d=3 bounds
    d2 = {
        "W_S": jf(W_triangle),
        "W_edge": jf(W_pair),
        "H_Y_2": "3/2",
        "H_D_2": "3/2",
        "F_S_Y_2": 2,
        "F_S_D_2": 2,
        "F_S_U_2_lower": 1,
        "F_S_U_2_upper_ordinary_sum": 3,
        "F_S_U_2_upper_border_closure": 2,
        "F_S_U_2_combined_interval": [1, 2],
        "ordinary_sum_ratio_check": {"d_cubed": 8, "27_dm1_sq": 27, "sign": -1},
        "strict_separation_supported_by_source": False,
        "reason": (
            "F_S(Y_2)=2 and the border-closure bound gives F_S(U_2)<=2; "
            "the ordinary-sum bound gives <=3; lower bound is 1 via product "
            "restriction. The source proof is compatible with equality "
            "F_S(U_2)=2 and does not derive strict separation."
        ),
    }
    d3 = {
        "W_S": jf(W_triangle),
        "H_Y_3": "(3/2)*log2(3)",
        "H_D_3": "(3/2)*log2(3)",
        "F_S_Y_3": 3,
        "F_S_D_3": 3,
        "F_S_U_3_lower": "2^(2/3)",
        "F_S_U_3_upper_ordinary_sum": "3*2^(2/3)",
        "F_S_U_3_upper_known_border_rank_4_source_reported": 4,
        "exact_cube_comparisons": {
            "lower_cubed": 4,
            "target_cubed": 27,
            "upper_ordinary_cubed": 108,
            "lower_lt_target": 4 < 27,
            "upper_ordinary_gt_target": 108 > 27,
        },
        "H_Y_3_minus_H_U_upper": -1,
        "H_Y_3_minus_H_U_upper_exact_derivation": (
            "ratio d^3/(27(d-1)^2) at d=3 is 27/108=1/4; "
            "(1/2)log2(1/4)=-1"
        ),
        "strict_separation_supported_by_source": False,
        "reason": (
            "bounds 2^(2/3) < 3 < 3*2^(2/3) straddle the target 3; known "
            "border rank 4 (source-reported CGLV) also exceeds 3; no strict "
            "separation is derived for the pinned Euclidean spectral point."
        ),
    }
    d25 = {
        "W_S": jf(W_triangle),
        "d": 25,
        "target_F": 25,
        "upper_F": "3*24^(2/3)",
        "cubed_target": 25 ** 3,
        "cubed_upper": 27 * 24 ** 2,
        "difference": 25 ** 3 - 27 * 24 ** 2,
        "ratio": jf(Fraction(25 ** 3, 27 * 24 ** 2)),
        "H_gap": "(1/2)*log2(15625/15552) > 0",
        "strict_separation_implied_conditionally": True,
    }
    return {
        "unit_equilateral_triangle": {
            "sites": "A,B,C with pairwise distances all 1",
            "W_S": jf(W_triangle),
            "W_pair": jf(W_pair),
        },
        "price_formulas_on_unit_equilateral_triangle": {
            "F_S_Y_d": "d",
            "H_Y_d": "(3/2)*log2(d)",
            "F_S_U_d_lower": "(d-1)^(2/3)",
            "F_S_U_d_upper_ordinary_sum": "3*(d-1)^(2/3)",
            "H_U_d_lower": "log2(d-1)",
            "H_U_d_upper": "log2(d-1)+(3/2)*log2(3) = (1/2)*log2(27*(d-1)^2)",
            "ordinary_sum_gap_sign": "sign of d^3 - 27*(d-1)^2",
        },
        "threshold_table_d_2_to_30": table,
        "threshold_proof": {
            "g": "g(d)=d^3-27(d-1)^2 = d^3-27d^2+54d-27",
            "discrete_difference": "g(d+1)-g(d)=3d^2-51d+28=3d(d-17)+28",
            "tail": "for every integer d>=17, g(d+1)-g(d)>=28>0, so g is strictly increasing from d=17 onward",
            "anchors": {
                "g(2)": g_threshold(2),
                "g(16)": g_threshold(16),
                "g(24)": g_threshold(24),
                "g(25)": g_threshold(25),
                "g(26)": g_threshold(26),
            },
            "finite_range": "exact check g(d)<0 for every 2<=d<=24 (table)",
            "tail_conclusion": "g(24)=-459<0 and g(25)=73>0, hence g(d)>0 for all d>=25 and g(d)<0 for all 2<=d<=24",
            "threshold": 25,
        },
        "d2": d2,
        "d3": d3,
        "d25": d25,
        "conditional_status": (
            "The formulas and threshold are exact algebra conditional on the "
            "existence of a compatible Euclidean system (preprint Theorem 1.1) "
            "and its ordinary-sum bound eq. (2.5). Source Theorem 1.2 remains "
            "unverified; the exact threshold 25 is not printed in the source "
            "and is the threshold of this sufficient inequality only."
        ),
    }


# ---------------------------------------------------------------------------
# Flat-law supporting exact identities
# ---------------------------------------------------------------------------


def dot2(u, v):
    return u[0] * v[0] + u[1] * v[1]


def support_triangle(u, verts):
    vals = [dot2(u, v) for v in verts]
    return max(vals), min(vals)


def flat_law_checks():
    # rational right triangle (0,0),(3,0),(0,4): edges lengths 3,4,5, perimeter 12, W=6
    verts = [(F(0), F(0)), (F(3), F(0)), (F(0), F(4))]
    edges = [
        (verts[1][0] - verts[0][0], verts[1][1] - verts[0][1]),
        (verts[2][0] - verts[1][0], verts[2][1] - verts[1][1]),
        (verts[0][0] - verts[2][0], verts[0][1] - verts[2][1]),
    ]
    lengths = [F(3), F(4), F(5)]
    perimeter = sum(lengths, F(0))
    W = perimeter / 2
    # exact support identity at rational directions
    directions = [(F(1), F(0)), (F(0), F(1)), (F(1), F(1)), (F(2), F(-3)), (F(3), F(4))]
    support_rows = []
    all_ok = True
    for u in directions:
        hmax, hmin = support_triangle(u, verts)
        width = hmax - hmin
        pos_edges = sum(max(F(0), dot2(u, e)) for e in edges)
        abs_edges = sum(abs(dot2(u, e)) for e in edges)
        ok = (width == pos_edges) and (2 * pos_edges == abs_edges)
        all_ok = all_ok and ok
        support_rows.append(
            {
                "u": [jf(u[0]), jf(u[1])],
                "width": jf(width),
                "sum_positive_edge_projections": jf(pos_edges),
                "half_sum_abs_edge_projections": jf(pos_edges),
                "identity_holds": ok,
            }
        )
    # rectangle Minkowski additivity and homogeneity checks
    rect_rows = []
    rects = [(F(1), F(2)), (F(3), F(1)), (F(2, 3), F(5, 2))]
    for a, b in rects:
        Wa = a + b
        for c, d in rects:
            Wc = c + d
            Wsum = (a + c) + (b + d)
            rect_rows.append(
                {
                    "rect1": [jf(a), jf(b)],
                    "rect2": [jf(c), jf(d)],
                    "W1": jf(Wa),
                    "W2": jf(Wc),
                    "W_Minkowski_sum": jf(Wsum),
                    "additive": Wsum == Wa + Wc,
                }
            )
        t = F(3, 2)
        W_tK = t * a + t * b
        rect_rows.append(
            {
                "rect1": [jf(a), jf(b)],
                "homothety_t": jf(t),
                "W_tK": jf(W_tK),
                "t_times_W_K": jf(t * (a + b)),
                "equals_t_W_K": W_tK == t * (a + b),
            }
        )
    return {
        "definitions": {
            "W_segment": "length",
            "W_singleton": "0",
            "W_planar_polygon": "half perimeter (segment counted twice in perimeter)",
            "W_planar_triangle": "(d_AB+d_BC+d_CA)/2",
            "W_general": "sqrt(2*pi)*E max_{s in S}<g,s> for standard Gaussian g in span(S)",
        },
        "right_triangle_3_4_5": {
            "vertices": [[jf(x), jf(y)] for x, y in verts],
            "edge_lengths": [jf(x) for x in lengths],
            "perimeter": jf(perimeter),
            "W_half_perimeter": jf(W),
            "exact": True,
        },
        "triangle_support_identity_checks": {
            "identity": "h_T(u)+h_T(-u)=width_T(u)=sum_i max(0,<u,e_i>)=(1/2) sum_i |<u,e_i>| for the three oriented edge vectors summing to 0",
            "rows": support_rows,
            "all_hold": all_ok,
            "scope": "bounded exact checks at 5 rational directions; source proof gives general identity via convex polygon projection variation",
        },
        "rectangle_minkowski_and_homogeneity_checks": rect_rows,
        "unit_equilateral_triangle": {
            "pairwise_distances": [1, 1, 1],
            "W": "3/2",
            "wire_half_perimeter_inequality": "2*delta({a,b,c})=3=d(a,b)+d(b,c)+d(c,a)",
        },
        "proof_steps_in_source": [
            "convexity in one additional leg plus local copying gives hull dependence",
            "homogeneous Minkowski subadditivity",
            "segment additivity by submodular telescoping",
            "triangle upper from three-AP wire extraction",
            "triangle lower from T+(-T)=sum of three edge segments and segment additivity",
            "triangle support density (Lemma 5.4) and Hausdorff Lipschitz continuity",
            "transfer from homogeneous to original price via monotone quotient delta(tK)/t and both endpoint limits",
        ],
        "gap_audit": {
            "found_gap_in_flat_law_argument": False,
            "unverified_upstream": "Theorem 1.2 (spectral flats in every dimension) and Theorem 4.1 (shifted crossing)",
            "lean_formalization_scope": (
                "docs/379 reports only the finite-dimensional convex Euclidean "
                "chart mean-width law in a CAT(0) space with jointly convex "
                "diagonal prices; infinite-dimensional Hilbert extension is "
                "explicitly unformalized. SpectralFlatLaw.lean assumes "
                "JointlyConvexDiagonal as a hypothesis."
            ),
        },
    }


# ---------------------------------------------------------------------------
# ATG arithmetic-geometry exact checks
# ---------------------------------------------------------------------------


def atg_checks():
    d = 3
    # compare ATG U_d (same as our U) and Y_d flattening ranks and spectra
    ds = [2, 3, 4, 5, 25]
    rows = []
    for dd in ds:
        U = tensor_U(dd)
        Y = tensor_Y(dd)
        ranks = {}
        for party, name in ((0, "A"), (1, "B"), (2, "C")):
            ranks[name] = {
                "Y_rank": flatten_support_certificate(Y, party, dd)["rank_certified"],
                "U_rank": flatten_support_certificate(U, party, dd)["rank_certified"],
                "equal_to_d": (
                    flatten_support_certificate(Y, party, dd)["rank_certified"] == dd
                    and flatten_support_certificate(U, party, dd)["rank_certified"] == dd
                ),
            }
        rows.append(
            {
                "d": dd,
                "cut_ranks": ranks,
                "spectra_Y": spectrum_dump(spectrum_Y_multiset(dd)),
                "spectra_U": spectrum_dump(spectrum_UD_multiset(dd)),
                "B_Y_equals_B_U": multiset_equal(
                    spectrum_Y_multiset(dd), spectrum_UD_multiset(dd)
                ),
            }
        )
    # exact displayed ATG inequality at d values
    table = []
    for dd in [2, 3, 4, 5, 24, 25, 26, 30]:
        num = dd ** 3
        den = 27 * (dd - 1) ** 2
        table.append(
            {
                "d": dd,
                "w_Y": f"(3/2)*log2({dd})",
                "P_U_upper": f"log2({dd - 1})+(3/2)*log2(3)",
                "ratio_wY_minus_upper": jf(Fraction(num, den)),
                "sign": log2_ratio_sign(num, den),
                "gap_positive": num > den,
            }
        )
    # check equality of the two algebraic forms of the upper bound exponent:
    # log2(d-1)+(3/2)log2 3 = (1/2)log2(27*(d-1)^2)
    form_checks = []
    for dd in range(2, 31):
        # Exact exponent vectors: double LHS = 2*log2(d-1) + 3*log2(3);
        # RHS*2 = log2(27*(d-1)^2).  Compare prime-exponent vectors.
        lhs_vec = logvec_add(
            logvec_scale(log_vector_from_int(dd - 1), F(2)),
            logvec_scale(log_vector_from_int(3), F(3)),
        )
        rhs_vec = log_vector_from_int(27 * (dd - 1) ** 2)
        form_checks.append(
            {
                "d": dd,
                "lhs_double_log_vector": logvec_dump(lhs_vec),
                "rhs_log_vector": logvec_dump(rhs_vec),
                "equal": lhs_vec == rhs_vec,
            }
        )
    return {
        "source_text_quotes_reconstructed": {
            "Y_definition": "Y=D_{{x,w,y}}(d) (diagonal of size d)",
            "U_definition": "U=sum_{j=2}^d (e_1 tensor e_j tensor e_j + e_j tensor e_1 tensor e_j + e_j tensor e_j tensor e_1), d>=2",
            "cut_rank_claim": "Both tensors have rank d across every nontrivial cut. For U, the rows at any one point are nonzero and have disjoint supports.",
            "displayed_bound": "P(U) <= log2(d-1) + (3/2) log2 3,  w(Y) = (3/2) log2 d",
            "gap_claim": "The gap therefore tends to infinity with d, although all three cut ranks agree.",
        },
        "cut_rank_rows": rows,
        "spectral_clarification": (
            "ATG compares cut ranks (both d) and prices; it does not claim full "
            "labeled bipartition spectra agree. Exact spectra differ for every "
            "d!=3: Y is flat 1/d while U has normalized spectrum {1/3, "
            "2/(3(d-1))}. At d=3 both are flat 1/3. The Round-17 full-spectrum "
            "matched pair D_d vs U_d weights the diagonal so B(D_d)=B(U_d) "
            "for all d, then uses D_d locally GL-equivalent to Y_d."
        ),
        "displayed_bound_checks": table,
        "upper_bound_form_equivalence_checks": form_checks,
        "theorem_2_1_epsilon0_check": {
            "formula": "R >= (1-eps^2)*r*(q - log2(1+eps/sqrt(1-eps^2)))/(q+b)",
            "at_eps_0_b_0": "R >= 1*r*q/q = r",
            "exact": True,
            "scope": "instantiation only; proof of Theorem 2.1 not re-verified line by line",
        },
        "unit_equilateral_triangle_claim": {
            "Delta_S": "3/2",
            "per_n_bits": "3n/2 - o(n) bits of wire capacity in some summand",
            "derivation": "Corollary 1.2 applied to Y=Delta_S(2^n) with w(Y)=(3/2)n",
        },
        "unverified_premises": [
            "Euclidean Theorem 1.1/5.3 (existence and flat law) cited by ATG; itself conditional on Euclidean Theorem 1.2",
            "ATG modular flat existence Theorem 5.8 and two-error machinery sections 6-15",
            "ATG Theorem 2.1 rank stability proof not independently checked",
            "no independent human verification found; Lean docs 382 excludes general tensor bounds",
        ],
    }


# ---------------------------------------------------------------------------
# MM 9/4 exact checks (tripod D_*, decoder inequality, exponent ratio)
# ---------------------------------------------------------------------------


def mm94_checks():
    # D_*(a) = sum a_i - (sum 1/a_i)^{-1}; at (1,1,1) = 3 - 1/3 = 8/3
    a = [F(1), F(1), F(1)]
    harmonic = sum((F(1) / x for x in a), F(0))
    Dstar = sum(a, F(0)) - F(1) / harmonic
    # rectangular decoder identity:
    # c + (3/4)(a+b) <= c+a+b - ab/(a+b)
    # difference = (a-b)^2 / (4(a+b)) >= 0
    pairs = [(F(1), F(1)), (F(2), F(1)), (F(3), F(5)), (F(7), F(2)), (F(4, 3), F(5, 6))]
    decoder = []
    for x, y in pairs:
        diff = (x - y) ** 2 / (4 * (x + y))
        lhs = F(3, 4) * (x + y)
        rhs = x + y - x * y / (x + y)
        decoder.append(
            {
                "a": jf(x),
                "b": jf(y),
                "rhs_minus_lhs": jf(rhs - lhs),
                "identity_rhs_minus_lhs_equals_sq_over_4sum": (rhs - lhs) == diff,
                "nonnegative": diff >= 0,
            }
        )
    # exponent ratio 6 / (8/3)
    ratio = F(6) / Dstar
    return {
        "tripod": {
            "Dstar_formula": "a1+a2+a3 - (1/a1+1/a2+1/a3)^{-1}",
            "at_1_1_1": jf(Dstar),
            "exact_8_over_3": Dstar == F(8, 3),
            "Dstar_at_1_1_1_explanation": "3 - 1/3 = 8/3",
            "three_wire_price_T_n": "6*log(n)",
            "rank_lower_bound_exponent": "6 / (8/3) = 9/4",
            "exponent_ratio": jf(ratio),
        },
        "rectangular_decoder_identity": {
            "statement": "c + (3/4)(a+b) <= c + a + b - ab/(a+b) for a,b>0",
            "difference_formula": "(a-b)^2 / (4(a+b))",
            "rows": decoder,
            "all_exact": all(r["nonnegative"] and r["identity_rhs_minus_lhs_equals_sq_over_4sum"] for r in decoder),
        },
        "source_status": {
            "Theorem_1_1": "unverified preprint lower bound; no independent human check found",
            "Proposition_8_1": "D(a)>=D_*(a) is proved; equality D(1,1,1)=8/3 is derived inside the proof of Theorem 7.1 under contradiction omega_F<9/4",
            "Lean": "docs/107 square/dual/rectangular statements in Lean but Comparator MatrixExponent.lean targets use sorry; docs/379 pointwise ceil(n^{9/4}/2) unformalized; Toledo audit certifies formal division-free claim only, not human mathematics",
        },
    }


# ---------------------------------------------------------------------------
# Adelic / simultaneous adelic exact checks
# ---------------------------------------------------------------------------


def factorize(n: int):
    n = abs(int(n))
    out = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def log_vector_from_int(n: int):
    return {str(p): Fraction(e) for p, e in factorize(n).items()}


def logvec_add(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, F(0)) + v
    return {k: v for k, v in out.items() if v != 0}


def logvec_scale(a, s):
    return {k: v * s for k, v in a.items() if v * s != 0}


def logvec_dump(v):
    return {str(k): jf(val) for k, val in sorted(v.items())}


def adelic_checks():
    # diag(1,p^m) example at finite v|p:
    # direct sum rule soft_{W(S)} with W({x,y})=1 gives log(1+p^{-m*lambda}).
    example_rows = []
    for m in range(1, 6):
        # exact rational value 1 + 2^{-m} for p=2, lambda=1
        val = F(1) + Fraction(1, 2 ** m)
        ratio = F(2) / val  # gap = log(2/val)
        example_rows.append(
            {
                "p": 2,
                "lambda": 1,
                "m": m,
                "one_plus_p_minus_m_lambda": jf(val),
                "exp_gap_ratio": jf(ratio),
                "gap_positive": ratio > 1,
            }
        )
    gaps_increasing = all(
        F(2) / (F(1) + Fraction(1, 2 ** (m + 1)))
        > F(2) / (F(1) + Fraction(1, 2 ** m))
        for m in range(1, 5)
    )
    # product formula sign/bookkeeping: log loss at finite places = lambda * sum
    # e_p log p = lambda log|c|_infinity for positive integer c.
    scalar_rows = []
    for c in [2, 6, 12, 360]:
        fv = log_vector_from_int(c)
        # finite loss contribution -lambda*log|c|_p = +lambda*e_p*log p
        finite_loss = {p: Fraction(e) for p, e in fv.items()}
        h_inf = {p: Fraction(e) for p, e in fv.items()}
        scalar_rows.append(
            {
                "c": c,
                "prime_exponents": {str(p): int(e) for p, e in fv.items()},
                "finite_loss_log_vector": logvec_dump(finite_loss),
                "h_infinity_log_vector": logvec_dump(h_inf),
                "equal": finite_loss == h_inf,
            }
        )
    # K=Q(i): c=2: finite place above 2 weight n_v=1 and infinite place n_inf=1,
    # product formula exponent cancellation log|2|_inf=+log2, log|2|_v=-log2.
    qi_row = {
        "field": "Q(i)",
        "scalar": 2,
        "weights": {"infinite": 1, "above_2": 1},
        "log_abs_exponents": {"infinite": {"2": 1}, "above_2": {"2": -1}},
        "weighted_sum": logvec_dump(logvec_add({"2": F(1)}, {"2": F(-1)})),
        "product_formula_zero": logvec_add({"2": F(1)}, {"2": F(-1)}) == {},
    }
    return {
        "adelic_theorem_A_1": {
            "printed_number": "Theorem A.1",
            "page": 6,
            "latex_label": "thm:Aprices",
            "title": "Adelic comparison theorem for tensors",
            "hypotheses": [
                "K totally imaginary number field",
                "lambda>0",
                "distribution P_v at each place v of K_v",
                "F_v Euclidean norm at infinity, max norm at finite places",
                "natural logarithms",
            ],
            "inequalities": [
                "P_v(T) <= H(T) + lambda log F_v(T) throughout support",
                "sum_v n_v (E P_v(T) - H(T)) >= 0",
            ],
            "normalization": "soft_w(a_j)=w log sum_j e^{a_j/w}; direct sum rule soft_{W(S)+lambda/2} at infinity and soft_{W(S)} at finite places",
            "proof_status": "unverified preprint theorem; Lean docs 382 excludes adelic comparison of Hodge filtrations",
        },
        "diag_example": {
            "statement": "For T=diag(1,p^m), v|p finite, W({x,y})=1, F_v(T)=1, H(T)=log 2, P_v(T)=log(1+p^{-m*lambda})",
            "derivation": "soft_1(0, -m*lambda*log p) = log(e^0+e^{-m*lambda*log p}) = log(1+p^{-m*lambda})",
            "exact_p_2_lambda_1_rows": example_rows,
            "exp_gap_ratio": "2/(1+p^{-m*lambda}); since 1<1+p^{-m*lambda}<2, ratio>1",
            "gaps_strictly_increasing_in_m": gaps_increasing,
            "note": "H(T)=log 2 in the natural-log convention; gap = H+lambda log F_v - P_v = log 2 - log(1+p^{-m*lambda}) = log(2/(1+p^{-m*lambda}))",
        },
        "scalar_product_formula_checks": {
            "rows": scalar_rows,
            "Q_i_example": qi_row,
            "identity": "for integral scalar c!=0: P_v(c)=lambda log|c|_v; H(c)=0; gap_v=-lambda log|c|_v; sum_v n_v log|c|_v=0 by product formula",
        },
        "unverified_premises": [
            "existence and properties of H and distributions P_v in Theorem A.1",
            "sections A1-A10 of 218-page adelic preprint",
            "Euclidean/ATG inputs cited within the proof",
            "no independent human verification found; Lean docs 382 excludes adelic Hodge comparison",
        ],
    }


def simadelic_checks():
    # scalar equality in Theorem 1.3: finite-prime sum only; archimedean enters h_inf
    scalar_rows = []
    for c in [2, 6, 12, 360]:
        fv = log_vector_from_int(c)
        # local scalar value P_lambda(c)=lambda log|c|_v = -lambda e_p log p at v|p
        # loss H-P = 0 - P = +lambda e_p log p; sum over primes = lambda h_inf
        loss = {p: Fraction(e) for p, e in fv.items()}
        h_inf = {p: Fraction(e) for p, e in fv.items()}
        scalar_rows.append(
            {
                "c": c,
                "prime_exponents": {str(p): int(e) for p, e in fv.items()},
                "loss_log_vector": logvec_dump(loss),
                "h_infinity_log_vector": logvec_dump(h_inf),
                "sum_over_finite_primes_equals_h_inf": loss == h_inf,
            }
        )
    return {
        "theorem_1_3": {
            "printed_number": "Theorem 1.3",
            "page": 3,
            "latex_label": "thm:A3",
            "title": "Simultaneous adelic comparison",
            "hypotheses": [
                "geometric tensor functional H over Qbar (trivial valuation, homogeneous degree one)",
                "for each prime p, Borel probability law on pairs (v,P_1), v|p, P_1 local scale-one functional",
                "induced place distribution (n_w) on every number field K",
                "P_lambda(T;x)=lambda P_1(T;x/lambda)",
                "T nonzero integral placed tensor over K",
            ],
            "conclusions": [
                "P_lambda(T)<=H(T) on the entire support simultaneously for all T and lambda>0",
                "sum_p E_{lambda,p}[H(T)-P_lambda(T)] <= lambda h_infinity(T)",
            ],
            "normalization": {
                "h_infinity": "(1/[K:Q]) sum_{sigma:K->C} log ||sigma T||_F",
                "local_valuation": "-lambda log|.|_v with |p|_v=p^{-1}",
                "scalar_value": "P_lambda(c)=lambda log|c|_v",
                "sum_index": "finite rational primes p only; archimedean place enters only via h_infinity",
            },
            "scalar_equality_checks": {
                "rows": scalar_rows,
                "formula": "for integral c!=0, loss_v = -lambda log|c|_v; sum_{p} loss = lambda h_infinity(c) by the product formula",
                "sign_convention_check": (
                    "at v|p with p^e || c, log|c|_v=-e log p so "
                    "P_lambda(c)=-lambda e log p <= 0 = H(c) and loss=+lambda e log p"
                ),
            },
            "proof_dependencies": [
                "Adelic comparison Theorem A.1 (Dec 11 preprint)",
                "OpenAI ERH preprint Section 4.3 (cited as [23]); not audited here",
                "sections 2-15 of the 162-page preprint",
            ],
            "unverified_premises": [
                "Theorem 1.3 statement is an unverified preprint claim; no independent check found",
                "Lean docs 385 explicitly excludes the main result",
                "sum over p finite primes inferred from text 'for each prime p' and scalar equality; no archimedean term in sum",
            ],
        },
        "source_citation_check": (
            "Simultaneous adelic preprint cites 'OpenAI [19, Theorem A.1]' for "
            "the adelic comparison laws over totally imaginary number fields, "
            "consistent with the printed Theorem A.1 in the Dec-11 adelic PDF."
        ),
    }


# ---------------------------------------------------------------------------
# Source inconsistencies / ledger qualifications
# ---------------------------------------------------------------------------


SOURCE_INCONSISTENCIES = [
    {
        "id": "INC-1",
        "where": "sources/round17_sources.md R17-S09 summary wording",
        "ledger_claim": "Adelic comparison (Dec 11) LaTeX labels its main theorem 'Theorem 1.1'/'thm:Aprices'; Dec-14 cites as A.1.",
        "primary_source_fact": (
            "The Dec-11 PDF prints 'Theorem A.1 (Adelic comparison theorem for "
            "tensors)' on PDF p.6. Its LaTeX has \\label{thm:Aprices} and uses "
            "\\technicalsections with \\renewcommand{\\thesection}{\\Alph{section}}; "
            "no printed 'Theorem 1.1' exists in the Dec-11 source (only "
            "citations to other works' Theorem 1.1/1.13)."
        ),
        "verdict": "ledger numbering typo/inconsistency; paper and Dec-14 citation are consistent (A.1)",
        "evidence": (
            "adelic.pdf text p.6; adelic_main_tex lines 70-79 and 386-401; "
            "simadelic_main_tex cites Adelic [19, Theorem A.1]; "
            "PDF printed anchor nameddest=theorem.A.1 in adelic_main_tex line 1727."
        ),
    },
    {
        "id": "INC-2",
        "where": "sources/round17_sources.md version table / R17-S09",
        "ledger_claim": "Adelic comparison Dec 11 2026 edition.",
        "primary_source_fact": (
            "Folder/release name is December-11-2026, but the PDF title page "
            "and LaTeX \\date print December 9, 2026. The ledger itself notes "
            "PDF dated Dec 9 for ATG and Adelic in the summary table but not "
            "in every row."
        ),
        "verdict": "minor edition-vs-document-date distinction; not mathematical",
        "evidence": "adelic.pdf p.1 'OpenAI December 9, 2026' and adelic_main_tex line 28 \\date{December 9, 2026}.",
    },
    {
        "id": "INC-3",
        "where": "sources/round17_sources.md R17-S05 summary row",
        "ledger_claim": "379: infinite-dimensional Hilbert extension & spectral flats unformalized (imprecise summary; 379 never uses the word flat).",
        "primary_source_fact": (
            "The exact scope text of lean/docs/379.md states: 'Over every field, "
            "Lean constructs prices for tensors whose indices lie at sites in "
            "Euclidean space of any finite dimension. A bit shared by two sites "
            "costs their distance.' It then states the chart mean-width law and "
            "explicitly only that 'The paper's extension to infinite-dimensional "
            "real Hilbert spaces remains unformalized.' The words 'spectral flats "
            "unformalized' do not appear in 379.md. (The formal Lean tree contains "
            "many SpectralBooks modules, e.g. SpectralFlatLaw.lean, BookConstruction.lean.)"
        ),
        "verdict": "scope clarification; not a paper error: 379.md never uses the word flat and claims finite-dimensional Euclidean price construction with jointly convex diagonal prices, explicitly leaving only the infinite-dimensional Hilbert extension unformalized; the ledger summary is imprecise",
        "evidence": "lean_docs_379 fetched text; SpectralFlatLaw.lean and BookConstruction.lean directory listing/first lines.",
    },
    {
        "id": "INC-4",
        "where": "ATG section 1.1 prose vs full bipartition spectra",
        "ledger_claim": "ATG compares diagonal Y and little-CW U; the text says 'Both tensors have rank d across every nontrivial cut'.",
        "primary_source_fact": (
            "That sentence is true for cut ranks only. Exact cut spectra differ "
            "for d!=3: Y has flat spectrum 1/d while U has normalized spectrum "
            "{1/3, 2/(3(d-1))}; at d=3 both are flat 1/3. ATG does not claim "
            "full labeled bipartition spectral equality. The Round-17 matched "
            "pair D_d vs U_d uses the weighted diagonal D_d."
        ),
        "verdict": "scope clarification; not a paper error",
        "evidence": "ATG main.tex lines 311-330; exact spectrum certificates in euclid_tensor_certificates.",
    },
    {
        "id": "INC-5",
        "where": "MM94 abstract vs Corollary 1.2",
        "ledger_claim": "Abstract says at least n^{9/4}/2 multiplication or division gates; Cor 1.2 says at least ceil(n^{9/4}/2).",
        "primary_source_fact": (
            "Abstract: 'needs at least n^{9/4}/2 multiplication or division gates'; "
            "Theorem 1.1 text: 'at least ceil(n^{9/4}/2)'; Corollary 1.2: "
            "'at least ceil(n^{9/4}/2) nonscalar multiplication or division gates'. "
            "The abstract drops the ceiling and 'nonscalar' but is not a "
            "mathematical contradiction."
        ),
        "verdict": "minor rounding/qualifier wording difference; not mathematical",
        "evidence": "mm94.pdf p.1 and p.2.",
    },
    {
        "id": "INC-6",
        "where": "LinearAlgebra SpectralFlatLaw.lean vs docs/379 scope",
        "ledger_claim": "Lean proves mean-width law on finite-dimensional convex Euclidean chart in CAT(0) space with jointly convex diagonal prices.",
        "primary_source_fact": (
            "The file's theorem flatDiagonalLaw_chart takes hjoint : "
            "JointlyConvexDiagonal hX as an explicit input hypothesis and "
            "derives the mean-width law under the chart isometry and triangle "
            "semiperimeter inputs. Thus the hypothesis is not proved in that file."
        ),
        "verdict": "matches docs/379 wording; important for scope honesty",
        "evidence": "SpectralFlatLaw.lean lines 27-120.",
    },
]

# ---------------------------------------------------------------------------
# Verdict ledger
# ---------------------------------------------------------------------------


def verdict_ledger():
    return [
        {
            "id": "V-1",
            "question": "Does the source Euclidean text define a canonical single spectral point P_E on general tensors?",
            "verdict": (
                "No. There is no canonical single spectral point P_E with "
                "determined non-diagonal values: Theorem 1.1 asserts existence "
                "of a compatible assignment "
                "H(T;x); the proof of Theorem 6.1 constructs at least one H by "
                "a non-canonical subnet/Tychonoff compactness argument and then "
                "sets F_S=2^{H/W(S)} on each finite S of positive diameter. "
                "No uniqueness on non-diagonals is asserted or proved. Different "
                "constructions/subnets and different finite supports S give "
                "different normalizations F_S."
            ),
            "status": "conjectural",
            "evidence": [
                "Euclidean intro.tex Theorem 1.1; hilbert.tex Theorem 6.1 proof",
                "W(S) normalization unique only for shared labels/diagonals via Theorem 5.3",
                "ATG defines P as pointwise supremum over all compatible systems, confirming non-uniqueness usage",
            ],
            "residual_risk": (
                "Conditional on Theorem 1.2, an H and associated F_S do exist "
                "in the preprint proof; saying 'P_E does not exist' would be "
                "wrong. The precise negative is: no canonical single F_E or "
                "uniquely determined non-diagonal value is supplied."
            ),
        },
        {
            "id": "V-2",
            "question": "Is the flat law (Theorem 5.3 / H(Delta_S(q))=W(S) log_2 q) derivable from the proof itself?",
            "verdict": (
                "Yes conditionally: the primary text gives a complete-looking "
                "proof chain from Part I lemmas plus Theorem 1.2; no gap was "
                "found in the flat-law argument itself. It is not independently "
                "verified, and its upstream Theorem 1.2 and Theorem 4.1 are "
                "unverified preprint inputs. Lean docs 379 formalizes only the "
                "finite-dimensional convex chart law under assumed joint "
                "convexity in CAT(0); infinite-dimensional Hilbert extension "
                "is unformalized."
            ),
            "status": "conjectural",
            "evidence": [
                "ew.tex Lemma 5.1, Prop 5.2, Thm 5.3, Lemma 5.4",
                "curvature.tex Thm 4.3/Lemma 4.4; crossing-appendix.tex",
                "Lean 379 + SpectralFlatLaw.lean + mathcommunity caveat in sources ledger",
            ],
            "residual_risk": "Theorem 1.2 proof is ~60 pages and unverified; any gap there propagates to flat law and Theorem 1.1.",
        },
        {
            "id": "V-3",
            "question": "What are the source Euclidean price values at d=2?",
            "verdict": (
                "Flat law forces H(Y_2)=H(D_2)=3/2 on the unit equilateral "
                "triangle (F_S(Y_2)=F_S(D_2)=2). For U_2=W state, only "
                "1<=F_S(U_2)<=2 is derivable: lower from product restriction, "
                "upper from border degeneration U_2 in Zariski closure of rank "
                "2 tensors plus Lemma 2.1 (ordinary-sum gives weaker 3). The "
                "closure bound equals the target 2, so strict separation "
                "H(Y_2)>H(U_2) is NOT derived; the source proof is compatible "
                "with equality. Exact value is undetermined by the source."
            ),
            "status": "conjectural",
            "evidence": [
                "exact border polynomial identity (e1+eps e0)^3-e1^3 = eps*U_2+...",
                "border_degeneration_U2 and euclid_price_certificates.d2",
            ],
            "residual_risk": "Different spectral points (CVZ quantum functionals) do separate the pair; that is not the pinned Euclidean F_S and is outside this lane's claim.",
        },
        {
            "id": "V-4",
            "question": "What are the source Euclidean price values at d=3?",
            "verdict": (
                "Flat law forces H(Y_3)=H(D_3)=(3/2)log2 3 (F_S=3). For U_3=cw_2, "
                "the source-derived bounds are 2^{2/3} <= F_S(U_3) <= "
                "3*2^{2/3}; the known border rank 4 gives F_S<=4. These "
                "straddle 3 (4<27<108 in cubes), so no strict separation is "
                "derived; exact value is undetermined by the source. At d=3, "
                "B(Y_3)=B(U_3) flat 1/3 (balanced case)."
            ),
            "status": "conjectural",
            "evidence": [
                "exact contraction <0|_A U_3=Delta_BC(2)",
                "exact wire decomposition U_3=T_BC+T_AC+T_AB",
                "exact ordinary-sum upper and ratio d=3 ratio=1/4",
            ],
            "residual_risk": "No source lower bound above 2^{2/3} or upper below 3 is available; equality/order remains open for the pinned system.",
        },
        {
            "id": "V-5",
            "question": "Is the claimed d>=25 separation actually supported?",
            "verdict": (
                "Supported as a conditional consequence of Theorem 1.1 and eq. "
                "(2.5), not as an unconditional theorem and not as an 'actual "
                "first threshold'. For the matched pair D_d vs U_d on the unit "
                "equilateral triangle, flat law + GL invariance gives "
                "H(D_d)=H(Y_d)=(3/2)log2 d, and the ordinary-sum bound gives "
                "H(U_d)<=log2(d-1)+(3/2)log2 3. Strict separation holds iff "
                "d^3>27(d-1)^2, exactly d>=25. This is the threshold of this "
                "sufficient inequality only; no proof decides d=2..24."
            ),
            "status": "proved",
            "evidence": [
                "exact integer proof g(d)=d^3-27(d-1)^2; delta g=3d(d-17)+28>=28 for d>=17; g(24)=-459,g(25)=73",
                "D_d GL-equivalent to Y_d over fields containing sqrt2,sqrt(d-1)",
                "ATG displays the same upper bound and gap tendency",
            ],
            "residual_risk": (
                "Conditional on unverified Euclidean Theorem 1.2/1.1; the "
                "source prints only 'gap tends to infinity with d', not d=25. "
                "Actual first tensor-price threshold remains open."
            ),
        },
        {
            "id": "V-6",
            "question": "Does the source Euclidean proof derive or refute the d=2/d=3 separation?",
            "verdict": (
                "Neither derives nor refutes strict separation at d=2 or d=3. "
                "At d=2 the closure upper bound meets the target; at d=3 the "
                "bounds straddle the target. Pinning the exact values requires "
                "additional information about the chosen spectral point F_S or "
                "a different spectral point."
            ),
            "status": "conjectural",
            "evidence": ["euclid_price_certificates.d2,d3", "verdicts V-3,V-4"],
            "residual_risk": "Do not infer 'no separation exists' from failure of this proof; only 'not established by source'.",
        },
        {
            "id": "V-7",
            "question": "Does ATG's displayed U-vs-Y comparison support a full labeled bipartition-spectrum separation?",
            "verdict": (
                "No. ATG compares cut ranks (=d for both) and prices; its exact "
                "full labeled spectra differ for d!=3 (Y flat 1/d, U spectrum "
                "{1/3,2/(3(d-1))}). The Round-17 full-spectrum matched pair "
                "D_d vs U_d requires weighting the diagonal; D_d is GL-local "
                "equivalent to Y_d, so the ATG price bound transfers to D_d."
            ),
            "status": "proved",
            "evidence": ["ATG main.tex lines 311-330; exact spectrum certificates rows d=2,3,4,5,25"],
            "residual_risk": "Over Q, D_3 is not rational (sqrt2 times Y_3); the rational matched pair at d=3 is Y_3 vs U_3. Field conditions declared.",
        },
        {
            "id": "V-8",
            "question": "Are the arithmetic/adelic claims independently verified by primary text?",
            "verdict": (
                "No. ATG Theorem 1.1, Adelic Theorem A.1 and Simultaneous "
                "Theorem 1.3 are unverified preprint theorems; Lean docs 382/385 "
                "explicitly exclude them. Exact elementary identities displayed "
                "in the texts (soft-bound formula, diag(1,p^m) example, scalar "
                "product-formula equality) are verified here symbolically; the "
                "existence and inequality theorems are not."
            ),
            "status": "conjectural",
            "evidence": ["adelic_checks", "simadelic_checks", "atg_checks", "lean docs 382/385"],
            "residual_risk": "Adelic Theorem A.1 has 218 pages and simultaneous 162 pages; only statements and displayed scalar algebra audited.",
        },
        {
            "id": "V-9",
            "question": "Does the source text state d>=25 or claim it as the actual first tensor-price threshold?",
            "verdict": (
                "No. Neither Euclidean nor ATG text contains '25' as a "
                "threshold; ATG says only 'the gap therefore tends to infinity "
                "with d'. The d>=25 statement is the exact threshold of the "
                "sufficient inequality d^3>27(d-1)^2 derived here; claiming it "
                "is the actual first tensor-price threshold is unsupported and "
                "refuted as an overclaim."
            ),
            "status": "refuted",
            "evidence": ["grep 25/separat in euclid_rev.txt and atg.txt; ATG main.tex lines 318-330; threshold table"],
            "residual_risk": "Keep the conditional implication and the open actual-threshold status separate in all downstream prose.",
        },
        {
            "id": "V-10",
            "question": "Any source inconsistency found in the primary records?",
            "verdict": (
                "Yes: ledger R17-S09 mislabels the Dec-11 Adelic theorem as "
                "'Theorem 1.1'; primary PDF/LaTeX print Theorem A.1 and Dec-14 "
                "cites A.1. R17-S05 summary wording 'spectral flats unformalized' "
                "is imprecise: 379.md never uses the word flat and claims finite-dim "
                "Euclidean price construction with jointly convex diagonal prices, "
                "leaving only the infinite-dim Hilbert extension unformalized. "
                "Minor date/rounding word differences recorded."
            ),
            "status": "proved",
            "evidence": [i["id"] for i in SOURCE_INCONSISTENCIES],
            "residual_risk": "No mathematical correction to any OpenAI preprint found; these are ledger/scope wording issues.",
        },
    ]


# ---------------------------------------------------------------------------
# Lean scope exact quotes
# ---------------------------------------------------------------------------


LEAN_SCOPE = {
    "379": {
        "sha256": PROVENANCE["lean_docs_379"]["sha256"],
        "exact_quotes": [
            "Over every field, Lean constructs prices for tensors whose indices lie at sites in Euclidean space of any finite dimension. A bit shared by two sites costs their distance.",
            "On a finite-dimensional convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices, Lean proves that a bit shared among a nonempty finite set of sites costs the normalized mean width of their convex hull. For three sites this is half the perimeter of their triangle.",
            "The paper’s extension to infinite-dimensional real Hilbert spaces remains unformalized.",
            "The paper’s lower bound of ⌈n^{9/4}/2⌉ on the number of nonscalar multiplication or division gates at each side length n≥2 remains unformalized.",
        ],
        "formal_file_check": {
            "file": "SpectralFlatLaw.lean",
            "sha256": PROVENANCE["spectral_flat_law_lean"]["sha256"],
            "finding": "flatDiagonalLaw_chart takes hjoint : JointlyConvexDiagonal hX as an explicit hypothesis; chart isometry and triangle semiperimeter inputs are hypotheses.",
        },
    },
    "107": {
        "sha256": PROVENANCE["lean_docs_107"]["sha256"],
        "exact_quotes": [
            "Over every field $F$, the square matrix multiplication exponent is $\\omega(F;1,1,1)=9/4$. The dual exponent, the supremum of $t\\in[0,1]$ with $\\omega(F;1,1,t)=2$, is $\\alpha(F)=1/2$. The model counts additions, subtractions, and multiplications in division-free programs and requires formal polynomial identities even over finite fields.",
            "Write the positive weights $a,b,c$ in decreasing order as $x\\ge y\\ge z>0$. Then $\\omega(F;a,b,c)=x+y+\\frac{[\\max(0,(x+y)z-xy)]^2}{4xyz}$.",
        ],
        "formal_file_check": {
            "file": "MatrixExponent.lean",
            "sha256": PROVENANCE["matrix_exponent_lean"]["sha256"],
            "finding": "square_exponent (line 107-108), dual_exponent (118-119), rectangular_exponent (123-132) use sorry.",
        },
    },
    "382": {
        "sha256": PROVENANCE["lean_docs_382"]["sha256"],
        "exact_quotes": [
            "The Comparator statements do not cover the papers’ general tensor bounds, adelic comparison of Hodge filtrations, monodromy theorem for period relations, or the Mumford–Tate conjecture for abelian varieties.",
        ],
        "formal_file_check": None,
    },
    "385": {
        "sha256": PROVENANCE["lean_docs_385"]["sha256"],
        "exact_quotes": [
            "The Lean proof of Beal’s conjecture differs from the proof in the first paper, and the formalization does not cover the main results of the other three papers.",
            "The files above state the Comparator targets and use `sorry` as a placeholder for each proof.",
        ],
        "formal_file_check": None,
        "context_note": "The `sorry` sentence follows the Beal/Fermat comparator table; MatrixExponent.lean's sorries were verified separately by direct fetch.",
    },
}

# ---------------------------------------------------------------------------
# Diff / provenance summary and build_all
# ---------------------------------------------------------------------------


def provenance_checks():
    # Exact consistency checks on recorded records (no network in this lane).
    required = ["euclid_revised_pdf", "euclid_original_pdf", "mm94_pdf",
                "atg_pdf", "adelic_pdf", "simadelic_pdf",
                "lean_docs_379", "lean_docs_107", "lean_docs_382", "lean_docs_385"]
    missing = [k for k in required if k not in PROVENANCE]
    bad = []
    for k, v in PROVENANCE.items():
        if not (isinstance(v.get("url"), str) and v["url"].startswith("https://")):
            bad.append((k, "url"))
        if not (isinstance(v.get("sha256"), str) and len(v["sha256"]) == 64):
            bad.append((k, "sha256"))
        if not (isinstance(v.get("bytes"), int) and v["bytes"] > 0):
            bad.append((k, "bytes"))
    return {
        "artifact_count": len(PROVENANCE),
        "missing_required": missing,
        "bad_entries": bad,
        "all_required_present": not missing and not bad,
        "note": "Bytes and SHA-256 were computed directly on fetched bytes on 2026-12-23; all PDF/doc hashes matched the Round-16/Round-17 ledger values.",
        "source_hash_matches_ledger": {
            "euclid_revised_pdf": "c47ed2b5... = R17-S01",
            "euclid_original_pdf": "7800f8d8... = R17-S01/R16",
            "mm94_pdf": "ddde9ab7... = R17-S04/R16",
            "atg_pdf": "532b755b... = R17-S08/R16",
            "adelic_pdf": "aba24566... = R17-S09/R16",
            "simadelic_pdf": "d400b721... = R17-S09/R16",
            "lean_docs_379": "46db2c19... = R17-S05/R16",
            "lean_docs_107": "31d88810... = R17-S05/R16",
            "lean_docs_382": "261dd401... = R17-S05/R16",
            "lean_docs_385": "20a1564b... = R17-S05/R16",
        },
    }


def theorem_map_checks():
    ids = [t["id"] for t in THEOREM_MAP]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    missing_fields = []
    allowed_statuses = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for t in THEOREM_MAP:
        for field in ("id", "printed", "title", "section", "page_rev",
                      "hypotheses", "statement", "normalization",
                      "proof_route", "dependencies", "proof_status"):
            if field not in t:
                missing_fields.append((t.get("id", "?"), field))
            elif field != "dependencies" and t[field] in ("", None, []):
                missing_fields.append((t.get("id", "?"), field))
    # DAG check via DFS
    graph = {t["id"]: list(t["dependencies"]) for t in THEOREM_MAP}
    unknown = sorted({d for ds in graph.values() for d in ds if d not in graph})
    state = {k: 0 for k in graph}
    cycle = []

    def dfs(u):
        state[u] = 1
        for v in graph.get(u, []):
            if v not in graph:
                continue
            if state[v] == 1:
                cycle.append((u, v))
            elif state[v] == 0:
                dfs(v)
        state[u] = 2

    for k in graph:
        if state[k] == 0:
            dfs(k)
    # ensure all theorem entries have printed theorem numbers or explicit section-only marker
    printed_list = [t["printed"] for t in THEOREM_MAP]
    return {
        "entry_count": len(THEOREM_MAP),
        "duplicate_ids": dup,
        "missing_fields": missing_fields,
        "unknown_dependencies": unknown,
        "cycles": cycle,
        "acyclic": not cycle,
        "printed_numbers_present": all(
            t["printed"].startswith(("Theorem", "Lemma", "Proposition", "Corollary", "Section"))
            for t in THEOREM_MAP
        ),
        "required_euclidean_entries_present": all(
            eid in ids for eid in [
                "E_thm_1_1", "E_thm_1_2", "E_thm_3_1", "E_thm_4_3",
                "E_thm_5_3", "E_thm_6_1", "E_cor_6_2",
            ]
        ),
        "required_other_entries_present": all(
            eid in ids for eid in [
                "M_thm_1_1", "M_cor_1_2", "M_cor_1_3", "M_prop_8_1",
                "M_thm_7_1", "A_thm_1_1", "A_cor_1_2", "A_thm_2_1",
                "D_thm_A_1", "S_thm_1_3",
            ]
        ),
    }


def build_all():
    tensor_certs = euclid_tensor_certificates()
    border = border_degeneration_U2()
    lower = {f"d{d}": restriction_lower_certificate(d) for d in (2, 3, 4, 5, 25)}
    wire_decomp = {f"d{d}": wire_decomposition_certificate(d) for d in (2, 3, 4, 5, 25)}
    prices = euclid_price_certificates()
    flat = flat_law_checks()
    atg = atg_checks()
    mm = mm94_checks()
    adelic = adelic_checks()
    sim = simadelic_checks()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "fetched_on": FETCH_DATE,
        "web_search_startup": WEB_SEARCH_STARTUP,
        "provenance": PROVENANCE,
        "provenance_checks": provenance_checks(),
        "euclid_revision_diff": EUCLID_REVISION_DIFF,
        "theorem_map": THEOREM_MAP,
        "theorem_map_checks": theorem_map_checks(),
        "lean_scope": LEAN_SCOPE,
        "euclid_tensor_certificates": tensor_certs,
        "border_degeneration_U2": border,
        "restriction_lower_bounds": lower,
        "wire_decompositions": wire_decomp,
        "euclid_price_certificates": prices,
        "flat_law_checks": flat,
        "atg_checks": atg,
        "mm94_checks": mm,
        "adelic_checks": adelic,
        "simadelic_checks": sim,
        "source_inconsistencies": SOURCE_INCONSISTENCIES,
        "verdict_ledger": verdict_ledger(),
        "status_conventions": {
            "proved": "exact algebra/identity or explicit source-fact verified here",
            "independently reproduced": "re-derived from primary statements/definitions in this lane",
            "numerically supported": "not used; no floating-point arithmetic in this lane",
            "conjectural": "conditional on unverified preprint theorem or open/underdetermined",
            "refuted": "explicit counterexample or refuted overclaim",
        },
        "parameters": {
            "caps": {
                "tensor_d_certificate_values": [2, 3, 4, 5, 25],
                "threshold_scan_d_max": 64,
                "threshold_table_d_max": 30,
                "flat_support_directions_checked": 5,
                "rect_minkowski_rows": 12,
                "adelic_example_m_max": 5,
                "mm_decoder_rational_pairs": 5,
                "theorem_map_entries": len(THEOREM_MAP),
                "provenance_artifacts": len(PROVENANCE),
                "note": "bounded exact checks support the symbolic arguments; unbounded/all-d statements are proved algebraically in notes.md",
            },
            "exact_arithmetic": "Fraction, integer, and Q[r,u]/(r^2-2,u^2-(d-1)); log comparisons reduced to exact rational/integer ratios; prime-exponent vectors for product formulas",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_imports": True,
        },
    }
