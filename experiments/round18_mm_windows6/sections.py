"""Sections, provenance and exact checks for lane ``round18_mm_windows6``."""

from __future__ import annotations

from fractions import Fraction

from . import core

LANE = core.LANE
OWNER = core.OWNER
ROUND = core.ROUND
PREFIX = core.PREFIX

STARTUP_WEB_SEARCH = {
    "web_search_response_ids": [
        "my1432si4k8lrx",   # exact subrank M_{3,3,5}, Q(M_5) window search
        "my14316bbcfohc",   # rank-47 4x4x4 over F_2 vs ordinary matrices
    ],
    "fetch_content_response_ids": [
        "my14apdcdc4uri",   # arXiv:1911.07981v1 CHL19 abstract (fetched)
    ],
    "failed_fetches": [
        "No direct hexagonmath.org fetch was attempted in this time-boxed "
        "lane; the unrefereed HEXAGON26 note is cited only through committed "
        "sibling text (round18_mm_rank_sandwich, round18_mm_border3).",
    ],
    "note": (
        "web_search/fetch_content were executed before the lane files were "
        "finalized; automated search summaries were used only to locate "
        "sources and never as mathematical evidence."
    ),
}

SOURCES = [
    {
        "id": "CHL19",
        "title": "New lower bounds for matrix multiplication and the 3x3 determinant",
        "authors": "Austin Conner, Alicia Harper, Joseph M. Landsberg",
        "venue": "Forum of Mathematics, Pi 11 (2023) e17; arXiv:1911.07981v1 (18 Nov 2019)",
        "url": "https://arxiv.org/abs/1911.07981",
        "doi": "10.48550/arXiv.1911.07981",
        "response_id": "my14apdcdc4uri",
        "theorems": [
            "abstract item (iii): border rank Rbar(M_3) >= 17",
            "abstract item (i): hand-checkable proof Rbar(M_2) = 7",
        ],
        "use": "cited lower bound Rbar(M_3)>=17 and reference Rbar(M_2)=7; "
               "not re-proved in this lane",
    },
    {
        "id": "KMZ20",
        "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
        "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
        "venue": "Discrete Analysis 2023:1; arXiv:2002.09472v3 (26 Apr 2023)",
        "url": "https://arxiv.org/abs/2002.09472",
        "doi": "10.19086/da.73322",
        "response_id": None,
        "theorems": [
            "Theorem 3: Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) "
            "if e+h >= l else eh (e <= h <= l), over an algebraically closed field",
        ],
        "use": "cited complex-field border-subrank / geometric-rank catalogue "
               "column Qbar_C_KMZ; not re-proved here",
    },
    {
        "id": "WZ25",
        "title": "Asymptotic spectra: theory, applications and extensions",
        "authors": "Avi Wigderson, Jeroen Zuiddam",
        "venue": "Bull. Amer. Math. Soc. (author final PDF dated 5 Aug 2025)",
        "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
        "doi": "10.1090/bull/1880",
        "response_id": None,
        "theorems": [
            "Theorem 4.22 (Strassen): Q~(M_m) = m^2 for every m",
        ],
        "use": "cited asymptotic subrank endpoint only; no asymptotic claim is "
               "made beyond citation",
    },
    {
        "id": "LANDSBERG06",
        "title": "The border rank of the multiplication of two by two matrices is seven",
        "authors": "Joseph M. Landsberg",
        "venue": "J. Amer. Math. Soc. 19(2) (2006) 447-459; arXiv:math/0407224v3",
        "url": "https://arxiv.org/abs/math/0407224",
        "doi": "10.1090/S0894-0347-05-00501-7",
        "response_id": None,
        "theorems": [
            "title theorem: Rbar(M_2)=7; Theorem 4.1: rank(M_A) >= 2 dim A - 1",
        ],
        "use": "cited lower bound R(M_4)>=31 and reference R(M_2)=7",
    },
    {
        "id": "HEXAGON26",
        "title": "A quadratic bound for the exact subrank of matrix multiplication",
        "authors": "George Vengrovski (AI-generated note, no separate human verification reported)",
        "venue": "hexagon:2612.04515v1, 20 Dec 2026 (unrefereed)",
        "url": "https://hexagonmath.org/2612.04515v1",
        "doi": None,
        "response_id": None,
        "theorems": [
            "Theorem 1 quadratic bound (a+1)bc/(b+c); Theorem 2 odd-side "
            "equality exclusion (strict for odd r>=5)",
        ],
        "use": "cited only through committed sibling round18_mm_rank_sandwich; "
               "unrefereed preprint caveat preserved",
        "caveat": "unrefereed AI-generated preprint; not fetched directly in "
                  "this lane (DNS failure recorded by siblings)",
    },
    {
        "id": "DPS25",
        "title": "Fast matrix multiplication catalogue (rational 48-term 4x4x4)",
        "authors": "Dumas, Pernet, Sedoglavic and contributors",
        "venue": "fmm.univ-lille.fr catalogue; arXiv:2506.13242v7",
        "url": "https://arxiv.org/abs/2506.13242",
        "doi": None,
        "response_id": None,
        "theorems": ["rational 48-term M_4 decomposition"],
        "use": "cited R(M_4)<=48 over Q through committed sibling text",
    },
    {
        "id": "RANK47",
        "title": "Rank-47 local optimality for 4x4 matrix multiplication over F_2 / survey",
        "authors": "AlphaTensor line and local-optimality literature; Kauers-Moosbauer survey",
        "venue": "search-index records (mefyi.com; algebra.uni-linz.ac.at)",
        "url": "https://www.mefyi.com/papers/rank-47-local-optimality/",
        "doi": None,
        "response_id": "my14316bbcfohc",
        "theorems": [],
        "use": "caveat only: rank-47 is a characteristic-2 scheme and does not "
               "give an ordinary-matrix decomposition over Q/C",
        "caveat": "search-index summary only; no primary PDF fetched and no "
                  "certificate re-verified in this lane",
    },
]

SIBLINGS_READ_AS_TEXT = [
    "round18_mm_border3",
    "round18_mm_frontier2",
    "round18_mm_rank_sandwich",
    "round18_mm_higher",
    "round18_mm_connection",
    "round18_mm_decouple",
    "round18_mm_asymptotic2",
    "round18_mm_audit",
]

DEFINITIONS = {
    "field": (
        "Explicit coordinate witnesses and scalar arithmetic are over Q "
        "(hence every field of characteristic 0); the quadratic and integer-"
        "refinement upper bounds hold over every field (cited committed "
        "round18_mm_rank_sandwich proof auditing HEXAGON26 Lemma 3); KMZ "
        "border-subrank/geometric-rank values are over an algebraically "
        "closed field (C)."
    ),
    "tensor": (
        "M_{b,a,c} = sum_{i<b,j<a,k<c} E^{b x a}_{ij} (x) E^{a x c}_{jk} "
        "(x) E^{c x b}_{ki}; leg dimensions (ba, ac, cb); X is b x a, Y is "
        "a x c, Z is c x b, trilinear form tr(Z X Y)."
    ),
    "restriction": (
        "<r>_3 <= M_{b,a,c} iff there exist X_0..X_{r-1} in Hom(B,A), "
        "Y_0..Y_{r-1} in Hom(C,B), Z_0..Z_{r-1} in Hom(A,C) with "
        "tr(Z_l X_i Y_j) = delta_{i j l}."
    ),
    "coordinate_witness": (
        "A clean coordinate witness is a set T of triples (i,j,k) whose three "
        "pair projections P0,P1,P2 each have size |T| and whose only "
        "surviving support triples are the elements of T; it certifies "
        "<|T|>_3 <= M_{b,a,c} exactly by canonical contraction."
    ),
    "bounds": (
        "Q(b,a,c) <= min over cyclic rotations of (a+1)bc/(b+c) "
        "(quadratic bound) and of the integer refinement "
        "s n <= b j(j+1) + c (s-j)(s-j-1), s=a+1, 0<=j<=a; also "
        "Q <= min leg dimension (flattening rank). KMZ formula gives "
        "Qbar_C and GR_C for sorted e<=h<=l."
    ),
    "caps": core.CAPS,
}

HONEST_NEGATIVES = [
    "No closure of Q(M_{3,3,5}) in [6,7]: no rational or coordinate size-7 "
    "witness was constructed; the exact equality-case profile is recorded "
    "and the single-row/column rank-one ansatz is obstructed only on a "
    "declared finite 3x5 cell family (not a general impossibility proof).",
    "No proof of Q(M_5) <= 13: the own unconditional window is [12,15]; the "
    "upper 14 is the cited committed odd-side equality exclusion auditing "
    "the unrefereed HEXAGON26 note.",
    "No smaller exact rank decomposition than R(M_3)<=23 or R(M_4)<=48 was "
    "found or claimed; rank-47 schemes are characteristic-2 only and do not "
    "transfer to Q/C.",
    "No omega > 2 proof and no asymptotic rank closure is given or claimed.",
    "KMZ border-subrank / geometric-rank values are complex-field statements; "
    "exact Qbar over Q remains open.",
    "No priority or novelty over cited literature or committed sibling lanes "
    "is claimed; the catalogue re-verifies arithmetic bounds and explicit "
    "small witnesses only.",
]

OPEN_LEDGER = {
    "open_items": [
        "exact Q(M_{3,3,5}) in [6,7]",
        "exact Q(M_5) in [12,14] (upper 13 not proved; upper 14 cited odd exclusion)",
        "exact Q(M_6) and general square Q(M_r) for r>=5",
        "exact Q(M_{3,4,4}) = 8 is cited from committed round18_mm_border3, "
        "not re-proved here",
        "exact Qbar over Q (only Q <= Qbar_Q <= KMZ complex value)",
        "exact R(M_3) in [17,23] and R(M_4) in [31,48]; border ranks",
        "exact non-square Q~ values (only min-cut/gauge sandwiches and cited WZ25 squares)",
        "omega > 2",
    ],
    "window_brackets": {
        "Q(M_{3,3,5})": "[6,7]",
        "Q(M_5)": "[12,14]",
        "R(M_3)": "[17,23]",
        "R(M_4)": "[31,48]",
        "Rbar(M_3)": "[17,23]",
        "Rbar(M_4)": "[29,48]",
        "Q(M_{3,4,4})": "8 (cited R18MB3-02)",
        "Q(M_{m,3,m})": "2m for m>=3 (cited sibling theorem, m=2 exception 3)",
    },
}


def _jsonable(obj):
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, int):
        return obj
    if isinstance(obj, str):
        return obj
    if obj is None:
        return None
    if isinstance(obj, Fraction):
        return core.frac_str(obj)
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()
                if not str(k).startswith("_")}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(x) for x in obj]
    raise TypeError("non-exact type in results: %r" % (type(obj),))


def catalogue_section():
    rows = core.rectangular_catalogue()
    summary = core.catalogue_summary(rows)
    sym = core.kmz_bound_symmetry_check()
    return {
        "rows": rows,
        "summary": summary,
        "symmetry": sym,
        "parameters": core.CAPS,
    }


def witness_section():
    rows = []
    all_ok = True
    for (b, a, c), T in sorted(core.OWN_WITNESSES.items()):
        cert = core.verify_coordinate_witness(b, a, c, T)
        all_ok = all_ok and cert["ok"]
        rows.append({
            "format": [b, a, c],
            "size": cert["size"],
            "clean": cert["clean"],
            "ok": cert["ok"],
            "triples": cert["triples"],
        })
    return {"witnesses": rows, "all_ok": bool(all_ok),
            "witness_count": len(rows)}


def targets_section():
    return {
        "Q(M_{3,3,5})": core.target_335_arithmetic(),
        "ansatz_nogo_3x5": core.cell_ansatz_nogo_3x5(),
        "Q(M_5)": core.target_m5_arithmetic(),
        "rank_brackets": core.rank_brackets(),
        "kmz_and_asymptotic": core.kmz_and_asymptotic(),
        "status_after_lane": {
            "Q(M_{3,3,5})": {"before": "[6,7]", "after": "[6,7]",
                             "changed": False},
            "Q(M_5)": {"before": "[12,14]", "after": "[12,14]",
                       "changed": False},
            "R(M_3)": {"before": "[17,23]", "after": "[17,23]",
                       "changed": False},
            "R(M_4)": {"before": "[31,48]", "after": "[31,48]",
                       "changed": False},
            "Q(M_{3,4,4})": {"before": "8 exact (cited sibling)",
                             "after": "8 exact (cited sibling)",
                             "changed": False},
            "omega_gt_2": {"proved": False},
        },
    }


def build_all():
    catalogue = catalogue_section()
    witnesses = witness_section()
    targets = targets_section()

    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add(
        "catalogue_216_formats",
        catalogue["summary"]["format_count"] == 216
        and catalogue["summary"]["exact_count"] > 0,
        "formats=%d exact=%d status=%s" % (
            catalogue["summary"]["format_count"],
            catalogue["summary"]["exact_count"],
            catalogue["summary"]["status_counts"],
        ),
    )
    add(
        "s3_bound_invariance",
        catalogue["symmetry"]["all_invariant"],
        "formats=%d permutations=6 all_invariant=%s" % (
            catalogue["symmetry"]["formats_checked"],
            catalogue["symmetry"]["all_invariant"],
        ),
    )
    min1_ok = all(
        r["exact"] and r["lower"] == r["Q_upper"]
        for r in catalogue["rows"] if min(r["format"]) == 1
    )
    add(
        "min_dim_one_exact",
        min1_ok and catalogue["summary"]["min_dim_one_formats"] == 91,
        "min_dim_one_formats=%d all_exact=%s" % (
            catalogue["summary"]["min_dim_one_formats"], min1_ok
        ),
    )
    add(
        "coordinate_witnesses",
        witnesses["all_ok"] and witnesses["witness_count"] == 10,
        "witness_count=%d all_ok=%s" % (
            witnesses["witness_count"], witnesses["all_ok"]
        ),
    )
    t335 = targets["Q(M_{3,3,5})"]
    add(
        "target_335_bracket",
        t335["witness_ok"] and t335["integer_refinement_bound"] == 7
        and t335["window"] == [6, 7]
        and t335["equality_consistent_with_b3_c5"],
        "witness=%d int_bound=%d window=%s equality_ok=%s" % (
            t335["witness_size"], t335["integer_refinement_bound"],
            t335["window"], t335["equality_consistent_with_b3_c5"]
        ),
    )
    nogo = targets["ansatz_nogo_3x5"]
    add(
        "ansatz_3x5_finite_obstruction",
        nogo["subsets_checked"] == 6435
        and nogo["underlying_graph_clique_ge4"] == 6435
        and nogo["no_complete_directed_K4"] == 1710
        and nogo["equality_profile_cell_sets"] == 930
        and nogo["equality_profile_with_complete_directed_K4"] == 210,
        "subsets=%d clique_ge4=%d no_complete_K4=%d profile=%d profile_K4=%d" % (
            nogo["subsets_checked"], nogo["underlying_graph_clique_ge4"],
            nogo["no_complete_directed_K4"], nogo["equality_profile_cell_sets"],
            nogo["equality_profile_with_complete_directed_K4"],
        ),
    )
    t5 = targets["Q(M_5)"]
    add(
        "target_m5_bracket",
        t5["window"] == [12, 14]
        and t5["integer_refinement_upper"] == 15
        and t5["improved_upper_13"] is False,
        "window=%s own_upper=%d cited_upper=%d" % (
            t5["window"], t5["integer_refinement_upper"],
            t5["cited_odd_side_upper"]
        ),
    )
    rb = targets["rank_brackets"]
    add(
        "strassen_m2_and_rank_brackets",
        rb["own_certificate"]["equal_to_M2"] is True
        and rb["own_certificate"]["terms"] == 7
        and rb["R_M3_window"] == [17, 23]
        and rb["R_M4_window"] == [31, 48],
        "strassen_ok=%s M3=%s M4=%s" % (
            rb["own_certificate"]["equal_to_M2"], rb["R_M3_window"],
            rb["R_M4_window"]
        ),
    )
    kmz = targets["kmz_and_asymptotic"]
    kmz_ok = (
        kmz["squares"]["2"]["Qbar_C_KMZ"] == 3
        and kmz["squares"]["3"]["Qbar_C_KMZ"] == 7
        and kmz["squares"]["4"]["Qbar_C_KMZ"] == 12
        and kmz["squares"]["5"]["Qbar_C_KMZ"] == 19
        and kmz["omega_gt_2_proved"] is False
    )
    add(
        "kmz_catalogue_and_no_omega",
        kmz_ok,
        "Qbar_C(2..5)=%s omega_gt_2=%s" % (
            [kmz["squares"][str(r)]["Qbar_C_KMZ"] for r in (2, 3, 4, 5)],
            kmz["omega_gt_2_proved"]
        ),
    )
    add(
        "honest_negatives_and_ledger",
        len(HONEST_NEGATIVES) >= 5 and len(OPEN_LEDGER["open_items"]) >= 7
        and "omega > 2" in OPEN_LEDGER["open_items"],
        "negatives=%d open_items=%d" % (
            len(HONEST_NEGATIVES), len(OPEN_LEDGER["open_items"])
        ),
    )

    summary = {
        "check_count": len(checks),
        "all_checks_passed": all(c["ok"] for c in checks),
        "failed_checks": [c["name"] for c in checks if not c["ok"]],
    }

    return _jsonable({
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "definitions": DEFINITIONS,
        "catalogue": catalogue,
        "witnesses": witnesses,
        "targets": targets,
        "provenance": {
            "startup": STARTUP_WEB_SEARCH,
            "sources": SOURCES,
            "siblings_read_as_text": SIBLINGS_READ_AS_TEXT,
            "lane_prefix": PREFIX,
        },
        "honest_negatives": {"items": HONEST_NEGATIVES},
        "open_ledger": OPEN_LEDGER,
        "checks": checks,
        "summary": summary,
    })
