"""Sections, provenance and exact checks for Round-18 Wave-12 lane
``round18_mm_border3``.

All numeric content emitted to ``data/results.json`` is exact (integers,
rational strings, booleans); there is no floating point, randomness,
wall-clock value or sibling-lane import.  Bounded finite computations certify
finite facts only; the infinite-family theorem is proved symbolically in
``notes.md``.
"""

from __future__ import annotations

from fractions import Fraction

from . import core

LANE = core.LANE
OWNER = core.OWNER
ROUND = core.ROUND
PREFIX = core.PREFIX

STARTUP_WEB_SEARCH = {
    "web_search_response_ids": [
        "my10qdcngpu23d",   # provider rate-limit failure (Exa 429 / OpenAI blocked)
        "my10y3jnstl2mw",   # KMZ/hexagon sources; border vs exact subrank check
        "my10zcp0teeeuo",   # novelty check: rectangular exact subrank / <m,3,m>
    ],
    "fetch_content_response_ids": [
        "my10ypen49vy52",   # arXiv:1911.07981v1 CHL19 abstract (Rbar(M_3)>=17)
        "my10z0nbpm8mqi",   # KMZ20 Discrete Analysis 2023:1 PDF (Theorems 1,2,3)
        "my10z19fddesqa",   # WZ25 author PDF 5 Aug 2025 (Thm 4.13, 4.14, 4.22)
        "my10yzf1ur0tnb",   # HEXAGON26 via https://r.jina.ai/ proxy
        "my10yzydcpz6k6",   # Landsberg arXiv:math/0407224v3 abstract
    ],
    "failed_fetches": [
        "https://hexagonmath.org/2612.04515v1 direct fetch failed: getaddrinfo "
        "EAI_AGAIN (same failure recorded by committed siblings); text obtained "
        "through https://r.jina.ai/ proxy (response id my10yzf1ur0tnb).",
        "Two answer-mode fetches (arXiv:2002.09472 and the WZ25 PDF) returned "
        "empty model responses; readable-mode PDF fetches succeeded instead "
        "(my10z0nbpm8mqi, my10z19fddesqa).",
    ],
    "note": (
        "web_search/fetch_content executed before lane files were finalized; "
        "automated search summaries were never used as evidence.  One search "
        "summary miscomputed the quadratic upper bound at (3,4,4) as 10; the "
        "correct min over cyclic rotations is 8 (middle dimension 3), checked "
        "in core.quadratic_rotations."
    ),
}

SOURCES = [
    {
        "id": "KMZ20",
        "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
        "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
        "venue": "Discrete Analysis 2023:1, 25 pp. (published 27 Apr 2023); "
                 "arXiv:2002.09472v3 (26 Apr 2023)",
        "url": "https://arxiv.org/abs/2002.09472",
        "doi": "10.19086/da.73322",
        "response_id": "my10z0nbpm8mqi",
        "theorems": [
            "Theorem 1: Q(T) <= GR(T) <= SR(T)",
            "Theorem 2: Qbar(T) <= GR(T)",
            "Theorem 3: Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) "
            "if e+h >= l, else eh (e <= h <= l)",
        ],
        "use": "exact border subrank / geometric rank reference values "
               "Qbar_C(M_{m,3,m}) = 3m - 2 and Qbar_C(M_{3,4,4}) = 10; over C "
               "only, exact Qbar over Q remains open",
    },
    {
        "id": "WZ25",
        "title": "Asymptotic spectra: theory, applications and extensions",
        "authors": "Avi Wigderson, Jeroen Zuiddam",
        "venue": "Bull. Amer. Math. Soc. (author final PDF dated 5 Aug 2025)",
        "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
        "doi": "10.1090/bull/1880",
        "response_id": "my10z19fddesqa",
        "theorems": [
            "Theorem 4.13 (direct sum theorem, Strassen [Str88]): "
            "eR(sum_i MM_{n_i}) = sum_i eR(MM_{n_i})",
            "Lemma 4.14: phi(MM_m) = phi(MM_2)^{log_2 m}",
            "Theorem 4.22 (Strassen [Str87]): for every m in N, "
            "eQ(MM_m) = m^2; in particular eQ(MM_2) = 4",
        ],
        "use": "exact asymptotic subrank Q~(M_m) = m^2 used to bound "
               "Q~(M_{3,4,4}) >= Q(M_{3,4,4}) and Q~ windows for the family "
               "[2m, 3m]",
    },
    {
        "id": "CHL19",
        "title": "New lower bounds for matrix multiplication and the 3x3 determinant",
        "authors": "Austin Conner, Alicia Harper, Joseph M. Landsberg",
        "venue": "Forum of Mathematics, Pi 11 (2023) e17; arXiv:1911.07981v1 "
                 "(18 Nov 2019)",
        "url": "https://arxiv.org/abs/1911.07981",
        "doi": "10.1017/fmp.2023.14",
        "response_id": "my10ypen49vy52",
        "theorems": [
            "(ii) border rank Rbar(M_<223>) = 10 and Rbar(M_<233>) = 14",
            "(iii) Rbar(M_3) >= 17",
            "(i) first hand-checkable proof Rbar(M_2) = 7",
        ],
        "use": "cited border-rank lower bound Rbar(M_3) >= 17; not re-proved "
               "in this lane (rank target R(M_3) in [17,23] unchanged)",
    },
    {
        "id": "LANDSBERG06",
        "title": "The border rank of the multiplication of two by two matrices is seven",
        "authors": "Joseph M. Landsberg",
        "venue": "J. Amer. Math. Soc. 19(2) (2006) 447-459; arXiv:math/0407224v3 "
                 "(5 Apr 2006)",
        "url": "https://arxiv.org/abs/math/0407224",
        "doi": "10.1090/S0894-0347-05-00501-7",
        "response_id": "my10yzydcpz6k6",
        "theorems": ["title theorem: Rbar(M_2) = 7; Theorem 4.1 rank lower bound "
                     "R(M_A) >= 2 dim A - 1 for simple algebra A"],
        "use": "reference R(M_2) = Rbar(M_2) = 7; cited contextual rank "
               "lower bounds (M_3 >= 17, M_4 >= 31) left unchanged",
    },
    {
        "id": "HEXAGON26",
        "title": "A quadratic bound for the exact subrank of matrix multiplication",
        "authors": "George Vengrovski (submitting contributor; AI-generated, "
                   "OpenAI Codex, no separate human verification reported)",
        "venue": "hexagon:2612.04515v1, 7 pages, v1 20 Dec 2026 (unrefereed)",
        "url": "https://hexagonmath.org/2612.04515v1",
        "doi": None,
        "response_id": "my10yzf1ur0tnb",
        "theorems": [
            "Abstract/Theorems 1-2: over every field a b x a by a x c product "
            "yields at most (a+1)bc/(b+c) exactly recoverable scalar products; "
            "at square side r this gives r(r+1)/2 with equality precisely at "
            "r = 1,3; Q_4 = 9 over every field; the general exact subrank "
            "remains open",
        ],
        "use": "upper-bound Theorem 1 (audited and re-derived in committed "
               "round18_mm_rank_sandwich); its abstract states no rectangular "
               "equality example and the general exact subrank remains open",
        "caveat": "unrefereed AI-generated preprint; direct fetch failed "
                  "(DNS) and text came via r.jina.ai proxy",
    },
    {
        "id": "STRASSEN69",
        "title": "Gaussian elimination is not optimal",
        "authors": "Volker Strassen",
        "venue": "Numer. Math. 13 (1969) 354-356",
        "url": "https://doi.org/10.1007/BF02165411",
        "doi": "10.1007/BF02165411",
        "response_id": None,
        "theorems": ["7-term M_2 scheme, R(M_2) <= 7"],
        "use": "context only (R(M_2)=7 reference); not re-derived here (own "
               "certificate was verified in committed siblings)",
    },
]

SIBLINGS_READ_AS_TEXT = [
    "round18_mm_frontier2",
    "round18_mm_higher",
    "round18_mm_asymptotic2",
    "round18_mm_rank_sandwich",
    "round18_mm_connection",
    "round18_mm_audit",
    "round18_mm_decouple",
]

DEFINITIONS = {
    "field": (
        "All explicit restriction witnesses and scalar bounds are over Q "
        "(hence over C and every field of characteristic 0 after clearing "
        "denominators); the quadratic/integer-refinement upper bound holds "
        "over every field per committed round18_mm_rank_sandwich; KMZ border "
        "subrank/geometric rank values are over an algebraically closed "
        "field (C)."
    ),
    "tensor": (
        "M_{b,a,c} = sum_{i<b, j<a, k<c} E^{b x a}_{ij} (x) E^{a x c}_{jk} "
        "(x) E^{c x b}_{ki}; leg dimensions (b*a, a*c, c*b); X is b x a, Y "
        "is a x c, Z is c x b, trilinear form tr(Z X Y)."
    ),
    "restriction": (
        "<r>_3 <= M_{b,a,c} iff there exist X_0..X_{r-1} in Hom(B,A), "
        "Y_0..Y_{r-1} in Hom(C,B), Z_0..Z_{r-1} in Hom(A,C) with "
        "tr(Z_l X_i Y_j) = delta_{i j l}; equivalently the dual functionals "
        "phi_l(F) = sum_{ij} (X_l)_{ij} F_{ij} and cyclic analogues satisfy "
        "(phi (x) psi (x) chi)(M) = <r>_3."
    ),
    "quadratic_bound": (
        "Q(b,a,c) <= (a+1)bc/(b+c) over every field (minimized over the three "
        "cyclic rotations of (b,a,c)); integer refinement for s = a+1: "
        "s n <= b j(j+1) + c (s-j)(s-j-1) for every integer 0 <= j <= a. "
        "Proved in committed round18_mm_rank_sandwich (auditing HEXAGON26 "
        "Lemma 3); the arithmetic specialization is re-verified here."
    ),
    "asymptotic": (
        "R~ = lim_n R(T^{tensor n})^{1/n}, Q~ = lim_n Q(T^{tensor n})^{1/n}; "
        "non-square Q~ exact values remain open; min-cut upper Q~ <= "
        "min(ab,ac,bc) from gauge/flattening points."
    ),
    "caps": core.CAPS,
}

HONEST_NEGATIVES = [
    "No proof of omega > 2 is given or claimed; every asymptotic strictness "
    "statement is conditional on the open omega > 2.",
    "No improvement for Q(M_5) (still in [12,14], own unconditional [12,15]), "
    "R(M_3) (still [17,23]), R(M_4) (still [31,48]), or border ranks.  No "
    "size-13 M_5 witness and no new rank/border-rank certificate was found.",
    "The upper bound Q(M_{3,4,4}) <= 8 relies on the quadratic/integer-"
    "refinement theorem from committed round18_mm_rank_sandwich (auditing the "
    "unrefereed AI-generated HEXAGON26 note); the lower bound <8>_3 <= "
    "M_{3,4,4} is unconditional and self-contained.",
    "The family theorem Q(M_{m,3,m}) = 2m is proved for m >= 3; the diagonal "
    "ansatz is singular at m = 2 and indeed Q(M_{2,3,2}) = Q(M_{2,2,3}) = 3 "
    "< 4 = 2m (sharpness of the m >= 3 condition).  The m = 2 upper bound "
    "comes from a different cyclic rotation (18/5).",
    "The equality-case necessary conditions (all t_i = n/b, all u_i = n/c, "
    "rank-one Z_l, 3-subspace configuration, eigenvector compatibility) are "
    "established for the binding orientation (b,a,c) = (m,3,m); general "
    "rectangular equality cases with b != c remain open.",
    "Coordinate clean matchings cannot exceed size 7 at (3,4,4) (committed "
    "round18_mm_higher exhaustive search); our size-8 witness is genuinely "
    "non-coordinate, illustrating basis dependence of coordinate boxes.",
    "The KMZ border subrank / geometric rank values are over an algebraically "
    "closed field; exact Qbar over Q remains open (in [2,3] for M_2).",
    "No priority over the cited literature or committed sibling lanes is "
    "claimed; the only source we compare against that states the general "
    "exact subrank remains open is the unrefereed HEXAGON26 note.",
]

OPEN_LEDGER = {
    "open_items": [
        "omega > 2 (never claimed)",
        "exact Q(M_5) in [12,14]",
        "exact Q(M_7), Q(M_8), Q(M_r) for r >= 5",
        "exact Q(M_{3,3,5}) in [6,7]",
        "general rectangular equality cases with b != c for the quadratic bound",
        "exact Q~ of non-square matrix multiplication tensors (Q~(M_{3,4,4}) "
        "now in [8,12], lower improved from 7 to 8)",
        "exact R(M_3), R(M_4) and border ranks",
        "exact Qbar over Q",
        "whether equality in the quadratic bound for general b = c, a = 2k-1, "
        "k >= 3 is attainable (square odd r >= 5 is blocked by the committed "
        "odd-side obstruction)",
    ],
    "family_scope": (
        "k = 2 (a = 3) diagonal ansatz: Q(M_{m,3,m}) = 2m for all m >= 3.  "
        "Higher k (a = 2k-1) and b != c remain open."
    ),
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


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
        out = {}
        for k, v in obj.items():
            if str(k).startswith("_"):
                continue
            if str(k) in ("cap_fraction", "value_fraction"):
                continue
            out[str(k)] = _jsonable(v)
        return out
    if isinstance(obj, (list, tuple)):
        return [_jsonable(x) for x in obj]
    raise TypeError("non-exact type in results: %r" % (type(obj),))


def _strip_fraction_keys(obj):
    if isinstance(obj, dict):
        return {k: _strip_fraction_keys(v) for k, v in obj.items()
                if not str(k).startswith("_")}
    if isinstance(obj, list):
        return [_strip_fraction_keys(x) for x in obj]
    if isinstance(obj, Fraction):
        return core.frac_str(obj)
    return obj


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------


def family_section():
    ms = core.CAPS["family_witness_m"]
    rows = []
    for m in ms:
        w = core.family_witness(m)
        rows.append({
            "m": m,
            "n": 2 * m,
            "ok": bool(w.get("ok")),
            "delta_verified": bool(w.get("delta_verified")),
            "rank_one_bilinear_forms": bool(w.get("rank_one_bilinear_forms")),
            "Z_rank_one": bool(w.get("Z_rank_one")),
            "span_ranks": w.get("span_ranks"),
            "U_dims": w.get("U_dims"),
            "U_pair_sum_dims": w.get("U_pair_sum_dims"),
            "three_subspace_complementary": bool(w.get("three_subspace_complementary")),
            "s1": w.get("s1"),
            "s2": w.get("s2"),
            "mu": w.get("mu"),
            "lam1": w.get("lam1"),
            "lam2": w.get("lam2"),
            "pairs": w.get("pairs"),
            "cleared_diag_constants": w.get("cleared_diag_constants"),
        })
    canon = [core.family_restriction_certificate(m)
             for m in core.CAPS["family_canonical_contract_m"]]
    table = core.family_table(ms)
    return {
        "theorem": (
            "For every integer m >= 3, Q(M_{m,3,m}) = 2m over Q (hence over C "
            "and all characteristic-0 fields).  Upper bound: quadratic "
            "recovery-time bound gives (a+1)bc/(b+c) = 2m at (m,3,m).  Lower "
            "bound: explicit rational restriction <2m>_3 <= M_{m,3,m} from "
            "the diagonal equality-case ansatz (symbolic proof in notes.md; "
            "exact finite certificates m = 3..8).  By S3 leg symmetry all "
            "permutations of (m,3,m) have subrank 2m; for m = 4 this settles "
            "Q(M_{3,4,4}) = 8 exactly."
        ),
        "witness_rows": rows,
        "canonical_orientation_checks": canon,
        "table": table,
        "scope": "m >= 3; m = 2 is a genuine exception (Q = 3 < 4)",
    }


def m4_certificate_section():
    cert = core.family_exact_m4_integer_certificate()
    return {
        "statement": (
            "Explicit integer restriction certificate <8>_3 <= M_{3,4,4}: "
            "eight 3x4 maps X', eight 4x4 maps Y' and eight 4x3 maps Z' (dual "
            "leg maps) with canonical contraction equal to diag(8,1,2,2,4,20,"
            "35,56) times the diagonal tensor; each diagonal constant is "
            "nonzero, so the corresponding rescaled rational maps contract "
            "to <8>_3 over Q."
        ),
        "format": cert["format"],
        "size": cert["size"],
        "leg_dims": cert["leg_dims"],
        "canonical_contraction_ok": cert["canonical_contraction_ok"],
        "diag_constants": cert["diag_constants"],
        "diag_constants_nonzero": cert["diag_constants_nonzero"],
        "max_abs_entry": cert["max_abs_entry"],
        "maps": {
            "X_maps_3x4": cert["X_maps_3x4"],
            "Y_maps_4x4": cert["Y_maps_4x4"],
            "Z_maps_4x3": cert["Z_maps_4x3"],
        },
        "scales_X_Y_Z": cert["scales_X_Y_Z"],
        "note": (
            "The integer maps are per-index scalings of the exact rational "
            "witness; recovering the exact <8>_3 identity uses the inverse "
            "per-index scalars (all diagonal constants are nonzero in Q)."
        ),
    }


def equality_case_section():
    w = core.family_witness(4)
    return {
        "statement": (
            "Necessary structure of any size-8 restriction of M_{3,4,4} "
            "(binding rotation (b,a,c) = (4,3,4), n = 8, a = 3, b = c = 4): "
            "(i) equality in Cauchy-Schwarz forces t_i = u_i = n/b = n/c = 2 "
            "for all eight inputs; (ii) the three column subspaces U_1,U_2,U_3 "
            "of the X-leg are pairwise complementary m = 4 dimensional "
            "subspaces of the 8-dimensional dual space, so the X-space has "
            "the form {[P,Q,F_1 P + F_2 Q]} with F_1,F_2 invertible; (iii) "
            "the same holds for the Y-leg; (iv) every Z_l is rank one, "
            "Z_l = c_l alpha_l; (v) compatibility s_1 lambda_1 + s_2 "
            "lambda_2 = -1 between the common eigenvalues of F^* at alpha_l "
            "and of U^* at c_l.  The lane's witness satisfies (i)-(v)."
        ),
        "m": 4,
        "n": 8,
        "t_i": 2,
        "u_i": 2,
        "a": 3,
        "b": 4,
        "c": 4,
        "s1": w.get("s1"),
        "s2": w.get("s2"),
        "mu": w.get("mu"),
        "lam1": w.get("lam1"),
        "lam2": w.get("lam2"),
        "pairs": w.get("pairs"),
        "U_dims": w.get("U_dims"),
        "U_pair_sum_dims": w.get("U_pair_sum_dims"),
        "three_subspace_complementary": bool(w.get("three_subspace_complementary")),
        "Z_rank_one": bool(w.get("Z_rank_one")),
        "span_ranks": w.get("span_ranks"),
        "cleared_diag_constants": w.get("cleared_diag_constants"),
    }


def m2_section():
    return core.m2_exception_data()


def koszul_section():
    formats = [(2, 2, 2), (3, 3, 3), (4, 4, 4), (5, 5, 5),
               (3, 3, 4), (3, 4, 4), (4, 3, 4), (5, 3, 5)]
    caps = []
    known_truth = {
        (2, 2, 2): 7, (3, 3, 3): 17, (4, 4, 4): 31, (5, 5, 5): 49,
    }
    for fmt in formats:
        r = core.koszul_cap_format(*fmt)
        row = {
            "format": list(fmt),
            "leg_dims": r["leg_dims"],
            "orientations": r["orientations"],
            "best_orientation": r["best_orientation"],
            "best_cap": r["best_cap"],
            "best_cap_ceil": r["best_cap_ceil"],
        }
        if fmt in known_truth:
            row["elementary_rank_lower_2n2_minus_1"] = known_truth[fmt]
            row["cap_strictly_below_truth"] = bool(r["best_cap_fraction"] < known_truth[fmt])
        caps.append(row)
    asym = core.koszul_asymptotic_checks()
    return {
        "statement": (
            "Finite single-Koszul dimension caps (committed frontier2/higher "
            "framework re-computed exactly here) and an asymptotic obstruction: "
            "for any 3-tensor with source leg dim D0 and target leg dims "
            "D1,D2, at every tensor power k the single-Koszul bound satisfies "
            "min(C(d,p)D1^k, C(d,p+1)D2^k)/C(d-1,p) <= d(D1^k+D2^k)/(d+1) < "
            "D1^k+D2^k, so its k-th root is at most max(D1,D2); maximizing "
            "over the three source-leg orientations gives the largest leg "
            "dimension L_max.  For square M_n all legs are n^2, so no "
            "sequence of single-Koszul bounds at any tensor power certifies "
            "R~(M_n) > n^2, and in particular cannot prove omega > 2."
        ),
        "cap_catalogue": caps,
        "asymptotic": asym,
    }


def targets_section():
    return {
        "status": core.targets_status(),
        "permutation_orbit_344": {
            "distinct_permutations": [[3, 4, 4], [4, 3, 4], [4, 4, 3]],
            "exact_Q_all": 8,
            "Qtilde_window": [8, 12],
            "Qbar_C": 10,
            "before_window": [7, 8],
        },
        "q_tilde_family_windows": core.family_q_tilde_windows([3, 4, 5, 6]),
        "no_omega_proof": True,
    }


def provenance_section():
    return {
        "startup": STARTUP_WEB_SEARCH,
        "sources": SOURCES,
        "siblings_read_as_text_only": SIBLINGS_READ_AS_TEXT,
        "lane_prefix": PREFIX,
        "owner": OWNER,
        "round": ROUND,
    }


def honest_negatives_section():
    return {"items": HONEST_NEGATIVES, "open_ledger": OPEN_LEDGER}


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def run_checks(sections):
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    fam = sections["family"]
    w = fam["witness_rows"]
    add("family_witness_delta_m3_to_m8",
        all(r["ok"] and r["delta_verified"] and r["rank_one_bilinear_forms"]
            and r["Z_rank_one"] and r["span_ranks"] == [r["n"]] * 3
            and r["U_dims"] == [r["m"]] * 3
            and r["U_pair_sum_dims"] == [r["n"]] * 3
            and r["three_subspace_complementary"] for r in w),
        "delta and 3-subspace configuration verified for m = %s"
        % [r["m"] for r in w])

    canon = fam["canonical_orientation_checks"]
    add("family_canonical_restriction_m3_to_m6",
        all(c["ok"] and all(o["ok"] for o in c["orientations"]) for c in canon),
        "canonical contractions of all three leg permutations pass for m = %s"
        % [c["m"] for c in canon])

    cert = sections["m4_certificate"]
    add("m4_integer_restriction_certificate",
        cert["canonical_contraction_ok"] and cert["diag_constants_nonzero"]
        and cert["diag_constants"] == [8, 1, 2, 2, 4, 20, 35, 56]
        and cert["max_abs_entry"] == 42 and cert["size"] == 8,
        "canonical M_{3,4,4} contraction equals diag(8,1,2,2,4,20,35,56), "
        "max entry 42")

    tab = fam["table"]
    add("family_exact_Q_m3_to_m8",
        all(r["quadratic_is_integer_2m"]
            and r["integer_refinement_upper"] == 2 * r["m"]
            and r["witness_verified"] and r["exact_Q"] == 2 * r["m"]
            and r["Qbar_C"] == 3 * r["m"] - 2
            and r["Qtilde_upper_min_cut"] == 3 * r["m"]
            and r["strict_Q_lt_Qbar"] for r in tab),
        "Q(M_{m,3,m}) = 2m exact, Qbar_C = 3m-2, Q~ in [2m, 3m] for m = %s"
        % [r["m"] for r in tab])

    m2 = sections["m2_exception"]
    add("m2_exception_sharpness",
        m2["exact_Q"] == 3 and m2["two_m"] == 4 and m2["strictly_below_2m"]
        and m2["integer_refinement_bound"] == 3
        and m2["coordinate_matching_size"] == 3
        and m2["coordinate_witness"] is not None
        and m2["quadratic_min"] == "18/5",
        "Q(M_{2,3,2}) = 3 < 4 = 2m; min quadratic rotation 18/5")

    kos = sections["koszul"]
    cap_map = {tuple(r["format"]): r for r in kos["cap_catalogue"]}
    add("koszul_caps_match_committed_and_block_targets",
        cap_map[(2, 2, 2)]["best_cap"] == "6"
        and cap_map[(3, 3, 3)]["best_cap"] == "81/5"
        and cap_map[(4, 4, 4)]["best_cap"] == "30"
        and cap_map[(5, 5, 5)]["best_cap"] == "625/13"
        and cap_map[(3, 4, 4)]["best_cap"] == "176/7"
        and cap_map[(3, 3, 4)]["best_cap"] == "108/5"
        and cap_map[(4, 4, 4)]["cap_strictly_below_truth"] is True
        and cap_map[(3, 3, 3)]["best_cap_ceil"] == 17
        and cap_map[(5, 5, 5)]["best_cap_ceil"] == 49
        and cap_map[(3, 4, 4)]["best_cap_ceil"] == 26,
        "Koszul caps reproduce 6, 81/5, 30<31, 625/13, 176/7, 108/5")

    asym = kos["asymptotic"]
    add("asymptotic_koszul_cap",
        asym["algebraic_inequality_ok"] and asym["square_bound_ok"]
        and asym["square_asymptotic_cap"] == "n^2"
        and len(asym["square_rows"]) == 30,
        "single-Koszul bound <= (D1^k+D2^k)(d/(d+1)) and <= 2 n^{2k} for "
        "square M_n; asymptotic cap n^2")

    tgt = sections["targets"]["status"]
    add("targets_ledger_and_no_omega_claim",
        tgt["Q(M_{3,4,4})"]["changed"] is True
        and tgt["Q(M_{3,4,4})"]["after"] == "8 exact"
        and tgt["Q(M_5)"]["changed"] is False
        and tgt["Q(M_5)"]["after"] == "[12,14]"
        and tgt["R(M_3)"]["after"] == "[17,23]"
        and tgt["R(M_4)"]["after"] == "[31,48]"
        and tgt["omega_gt_2"]["proved"] is False
        and tgt["Qtilde(M_{3,4,4})"]["before"] == "[7,12]"
        and tgt["Qtilde(M_{3,4,4})"]["after"] == "[8,12]",
        "Q(M_{3,4,4}) = 8 exact (new); Q(M_5), R(M_3), R(M_4) unchanged; no "
        "omega>2 claim")

    prov = sections["provenance"]
    ids = prov["startup"]["fetch_content_response_ids"]
    add("provenance_and_hygiene",
        all(x in ids for x in ["my10z0nbpm8mqi", "my10z19fddesqa",
                               "my10ypen49vy52", "my10yzf1ur0tnb"])
        and len(prov["sources"]) >= 6
        and prov["lane_prefix"] == "R18MB3-",
        "primary source response ids and lane prefix recorded")

    return checks


def build_all():
    sections = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "definitions": DEFINITIONS,
        "family": family_section(),
        "m4_certificate": m4_certificate_section(),
        "equality_case": equality_case_section(),
        "m2_exception": m2_section(),
        "koszul": koszul_section(),
        "targets": targets_section(),
        "provenance": provenance_section(),
        "honest_negatives": honest_negatives_section(),
    }
    checks = run_checks(sections)
    sections["checks"] = checks
    sections["summary"] = {
        "check_count": len(checks),
        "all_checks_passed": all(c["ok"] for c in checks),
        "passed": sum(1 for c in checks if c["ok"]),
        "failed": [c["name"] for c in checks if not c["ok"]],
    }
    return _strip_fraction_keys(_jsonable(sections))
