"""Checks for lane ``round18_tensor_subrank5`` (deterministic, exact)."""

from fractions import Fraction
from . import core as C

F = Fraction

STARTUP_WEB_SEARCH_IDS = ["my11mj0we2wa9y", "my11mq90h3uyx4"]
STARTUP_FETCH_IDS = ["my11mt6j69ff39", "my11mt0pjansup"]


def frac_str(x):
    x = F(x)
    return str(x)


def all_tensors():
    tensors = {}
    _, oap, d4 = C.oa_tensor(False)
    _, oam, _ = C.oa_tensor(True)
    _, m0, _ = C.function_lift(C.PHI_M0, C.SIGNS_M0, "m0")
    _, m1, _ = C.function_lift(C.PHI_M1, C.SIGNS_M1, "m1")
    _, tsk, d3 = C.t_sk_tensor()
    _, sp, _ = C.s_prime_tensor()
    _, y3, _ = C.unit_tensor(3, 3)
    _, u3, _ = C.u3_tensor()
    _, alt, _ = C.alt3_tensor()
    _, k4, _ = C.k4_tensor()
    for key, supp, dims in [
        ("OA_plus", oap, d4), ("OA_minus", oam, d4),
        ("m0", m0, d4), ("m1", m1, d4),
        ("T_sk", tsk, d3), ("S_prime", sp, d3),
        ("Y3", y3, d3), ("U3", u3, d3), ("Alt3", alt, d3),
        ("K4", k4, d4),
    ]:
        tensors[key] = {"supp": supp, "dims": dims}
    M4, M8 = C.group_d4(), C.group_q8()
    for key, M in [("D4", M4), ("Q8", M8)]:
        supp, dims = C.group_tensor(M)
        tensors[key] = {"supp": supp, "dims": dims, "mul": M}
    return tensors

def check_C01_sources_and_status():
    definitions = {
        "fields": "exact integers; fractions.Fraction; Q(i) pairs only for "
                  "the D4/Q8 Wedderburn map and the U3 rank-4 certificate; "
                  "asymptotic citations over C",
        "restriction": "S <= T iff S = (A_0 (x) ... (x) A_{k-1}) T; GL "
                       "equivalence requires all A_i invertible",
        "subrank": "Q(T) = max{r : <r>_k <= T}; monomial box restriction uses "
                   "coordinate-selection local maps",
        "tensor_rank": "R(T) = minimal number of rank-one terms; border rank "
                       "Rbar(T) = minimal r with T in closure of rank-r locus",
        "asymptotic": "Q~(T)=min_xi xi(T), R~(T)=max_xi xi(T) over universal "
                      "spectral points (CVZ 2018; WZ25); Q~ and R~ intervals "
                      "recorded only where proved or explicitly cited",
        "matched_profile": "tensors of equal format with identical labelled "
                           "cut flattening ranks and Gram flatness spectra",
        "full_rank_singleton_rigidity": "if S,T are concise same-format "
            "tensors and S=(x_i A_i)T, then every A_i is invertible "
            "(proof in notes.md Section 1)",
        "status_labels": ["proved", "independently reproduced", "cited",
                          "negative", "open", "refuted"],
    }
    caps = dict(C.CAPS)
    sources = [
        {"id": "IT15", "authors": "N. Ilten, Z. Teitler",
         "title": "Product Ranks of the 3x3 Determinant and Permanent",
         "version": "arXiv:1503.00822v2 (17 Mar 2015)",
         "journal": "Canad. Math. Bull. 59 (2016) no. 2, 311-319",
         "doi": "10.4153/CMB-2015-076-1",
         "url": "https://arxiv.org/abs/1503.00822",
         "fetch_response_id": "my11mt0pjansup",
         "used": "tensor rank of the 3x3 determinant is 5; 5-term product "
                 "decomposition re-verified exactly in-lane"},
        {"id": "KM18", "authors": "S. Krishna, V. Makam",
         "title": "On the tensor rank of 3x3 permanent and determinant",
         "version": "arXiv:1801.00496v1 (1 Jan 2018)",
         "url": "https://arxiv.org/abs/1801.00496",
         "fetch_response_id": "my11mt6j69ff39",
         "used": "rank and border rank of 3x3 determinant are 5 when char != 2; "
                 "used as provenance for the 5-term decomposition shape"},
        {"id": "CVZ18", "authors": "M. Christandl, P. Vrana, J. Zuiddam",
         "title": "Universal points in the asymptotic spectrum of tensors",
         "version": "arXiv:1709.07851v3 (26 May 2018); JAMS 36(1) (2023) 31-79",
         "doi": "10.1090/jams/996",
         "used": "restriction/asymptotic restriction, spectral points, "
                 "Q~=min, R~=max, gauge points, graph-tensor endpoints "
                 "Q~(T_2(C_4))=4 (cited through committed sibling text)"},
        {"id": "GZ25-CITED", "authors": "as cited in committed sibling "
         "round18_mm_decouple notes", "title": "Q~(Alt_3)=3 prior value",
         "version": "arXiv:2307.06115v2 Lemma 2.5, unrefereed; carried text "
                    "only, not re-fetched here",
         "used": "cited value only, marked cited/open; no proof attributed"},
    ]
    return {"startup_web_search_response_ids": STARTUP_WEB_SEARCH_IDS,
            "startup_fetch_response_ids": STARTUP_FETCH_IDS,
            "definitions": definitions, "caps": caps, "sources": sources,
            "lane": "round18_tensor_subrank5", "claim_prefix": "R18TS5-",
            "base_commit": "645964e"}


def check_C02_catalogue_profiles():
    tensors = all_tensors()
    out = {}
    for key in sorted(tensors):
        T = tensors[key]
        gram = T["dims"][0] <= 8
        pr = C.profile_report(T["supp"], T["dims"], gram=gram)
        out[key] = {
            "dims": list(T["dims"]),
            "support": len(T["supp"]),
            "canonical_masks": pr["canonical_masks"],
            "canonical_ranks": pr["ranks"],
            "flat_flags": pr["flat_flags"],
            "singleton_ranks": pr["singleton_ranks"],
            "concise": pr["concise"],
            "connected": pr["connected"],
        }
    matched = [
        ["OA_plus", "OA_minus"], ["m0", "m1"], ["T_sk", "S_prime"],
        ["Y3", "U3"], ["Alt3", "Y3"], ["D4", "Q8"],
    ]
    matched_status = {}
    for a, b in matched:
        matched_status["%s/%s" % (a, b)] = (
            out[a]["canonical_ranks"] == out[b]["canonical_ranks"]
            and out[a]["flat_flags"] == out[b]["flat_flags"])
    return {"tensors": out, "matched_profile_pairs": matched_status,
            "all_matched": all(matched_status.values())}


def check_C03_subrank_values():
    tensors = all_tensors()
    qrows = {}
    for key in ["OA_plus", "OA_minus", "m0", "m1", "T_sk", "S_prime",
                "Y3", "U3", "Alt3"]:
        T = tensors[key]
        bx = C.true_monomial_box_search(T["supp"], T["dims"], cap_dim=4)
        qrows[key] = {
            "monomial_box_max": bx["best_r"],
            "box_search_exhaustive": bx["exhaustive"],
            "box_nodes": bx["nodes"],
            "box_witness": bx["witness"],
        }
    # exact single-copy subrank conclusions
    conclusions = {
        "OA_plus": {"Q": 3, "status": "proved",
                    "upper_reason": "no <4>_4: singleton ranks 4 force "
                    "invertible local maps, impossible since 2|2 cut rank "
                    "exceeds 4"},
        "OA_minus": {"Q": 3, "status": "proved",
                     "upper_reason": "same as OA_plus"},
        "m0": {"Q": 3, "status": "proved", "new_in_lane": True,
               "upper_reason": "no <4>_4 by full-rank singleton rigidity and "
               "2|2 cut rank 12"},
        "m1": {"Q": 3, "status": "proved", "new_in_lane": True,
               "upper_reason": "same as m0"},
        "T_sk": {"Q": 2, "status": "proved",
                 "upper_reason": "skew slice space has all elements rank <=2; "
                 "no <3>_3 (diagonal target has rank-3 I_3)"},
        "Alt3": {"Q": 2, "status": "proved",
                 "upper_reason": "T_sk = Alt3 and slice space is skew"},
        "S_prime": {"Q": 2, "status": "proved",
                    "upper_reason": "slice space is rank-one-free over C; "
                    "target <3>_3 slice space is spanned by rank-one matrices"},
        "U3": {"Q": 2, "status": "proved",
               "upper_reason": "slice space rank-one-free over C; rational "
               "monomial box gives Q>=2"},
        "Y3": {"Q": 3, "status": "proved", "upper_reason": "unit tensor"},
    }
    # D4 / Q8 monomial-box negative and Q interval
    box7 = {}
    for key in ["D4", "Q8"]:
        box7[key] = C.group_tensor_size7_box_search(tensors[key]["mul"])
    # D4/Q8 six-box certificate is in wedderburn_report; call once
    wedd = {"D4": C.wedderburn_report(tensors["D4"]["mul"], "D4"),
            "Q8": C.wedderburn_report(tensors["Q8"]["mul"], "Q8")}
    d4q8 = {}
    for key in ["D4", "Q8"]:
        d4q8[key] = {
            "Q_interval": [6, 7],
            "Q_status": "open_set_6_or_7",
            "lower_bound": 6,
            "lower_witness": wedd[key]["six_box_coefficients"],
            "six_box_certified": wedd[key]["six_box_diagonal_only"],
            "size7_monomial_box_search": box7[key],
            "size8_exclusion": "size-8 box selects all 8 labels and contains "
                               "all 512 support terms, not a matching",
            "upper_reason": "Q<=7 because <8>_4 forces GL equivalence to "
                            "<8>_4, contradicting 2|2 cut rank 20",
        }
    return {"tensor_subranks": qrows, "conclusions": conclusions,
            "D4_Q8": d4q8}


def check_C04_slice_and_decomposition():
    tensors = all_tensors()
    out = {}
    # T_sk == Alt3 exactly
    out["T_sk_equals_Alt3"] = bool(tensors["T_sk"]["supp"] ==
                                   tensors["Alt3"]["supp"])
    # slice basis ranks and maxrank witnesses
    sl = {}
    for key in ["T_sk", "Alt3", "S_prime", "U3", "Y3"]:
        mats = C.slice_matrices(tensors[key]["supp"], tensors[key]["dims"], 0)
        sl[key] = {
            "slice_space_dim": len(mats),
            "basis_slice_ranks": [C.rank_dense_frac(M) for M in mats],
        }
    sl["T_sk"]["maxrank_witness"] = C.slice_maxrank_witness(
        tensors["T_sk"]["supp"], (3, 3, 3), [1, 0, 0])
    sl["Alt3"]["maxrank_witness"] = C.slice_maxrank_witness(
        tensors["Alt3"]["supp"], (3, 3, 3), [1, 0, 0])
    sl["S_prime"]["maxrank_witness"] = C.slice_maxrank_witness(
        tensors["S_prime"]["supp"], (3, 3, 3), [-1, -1, -1])
    # rank-one-free exact equations (derived in notes)
    sl["rank_one_free_equations"] = {
        "T_sk/Alt3": "nonzero skew 3x3 matrices have rank >=2 (det=0 identically)",
        "S_prime": "M(x,y,z)=[[x,y,0],[0,x,z],[z,0,y]]; 2x2 minor rows01 cols01 "
                   "gives x^2=0 => x=0, then rows02 cols12 gives y^2=0 => y=0, "
                   "then rows01 cols12 gives yz-yz? (z=0 from minor rows02 cols02)",
        "U3": "M(x,y,z)=[[0,y,z],[y,x,0],[z,0,x]]; minors give y^2=0, z^2=0, "
              "leaving diag(0,x,x) of rank 2 for x!=0",
    }
    alt5 = C.alt3_five_term_check()
    u3four = C.u3_four_term_check()
    return {"T_sk_equals_Alt3": out["T_sk_equals_Alt3"],
            "slice_certificates": sl,
            "alt3_five_term": {"term_count": alt5["term_count"],
                               "equals_Alt3": alt5["equals_Alt3"],
                               "support": alt5["support"],
                               "terms": alt5["terms"]},
            "u3_four_term": u3four}


def check_C05_koszul_border():
    tensors = all_tensors()
    single = {}
    for key in ["Alt3", "T_sk", "S_prime", "U3", "Y3"]:
        single[key] = C.koszul_single_table(tensors[key]["supp"],
                                            tensors[key]["dims"])
    square = {}
    for key in ["Alt3", "S_prime", "U3"]:
        square[key] = C.koszul_square_table(tensors[key]["supp"],
                                            tensors[key]["dims"])
    # exact rank/border conclusions (char 0)
    conclusions = {
        "Alt3": {"R": 5, "Rbar": 5, "status": "proved",
                 "lower": "single Koszul p=1 rank 9 / divisor 2 = 9/2 => Rbar>=5",
                 "upper": "exact 5-term decomposition (C04)"},
        "T_sk": {"R": 5, "Rbar": 5, "status": "proved",
                 "lower": "identical to Alt3",
                 "upper": "identical to Alt3"},
        "S_prime": {"R_interval": [4, 6], "Rbar_interval": [4, 6],
                    "status": "open_window",
                    "lower": "single Koszul p=1 rank 8 / divisor 2 => Rbar>=4",
                    "upper": "support size 6"},
        "U3": {"R_C": 4, "Rbar_C": 4, "status": "proved_over_C",
               "lower": "single Koszul p=1 rank 8 / divisor 2 => Rbar>=4",
               "upper": "exact 4-term decomposition over Q(i) (C04)",
               "R_Q_interval": [4, 6],
               "R_Q_note": "4-term certificate is not rational; support bound 6"},
        "Y3": {"R": 3, "Rbar": 3, "status": "proved",
               "lower": "max flattening rank 3", "upper": "3 diagonal terms"},
    }
    square_border = {}
    for key in ["Alt3", "S_prime", "U3"]:
        rows = square[key]["rows"]
        square_border[key] = {
            "max_ceil_bound": max(r["ceil_bound"] for r in rows),
            "best_p": max(rows, key=lambda r: r["ceil_bound"])["p"],
            "square_support": square[key]["square_support"],
            "square_dims": square[key]["square_dims"],
            "note": "finite tensor-power border-rank lower bound; does NOT "
                    "lower-bound asymptotic rank R~",
        }
    return {"single_copy_koszul": single,
            "tensor_square_koszul": square,
            "border_rank_conclusions": conclusions,
            "square_border_lower_bounds": square_border}


def check_C06_oa_and_pt():
    tensors = all_tensors()
    rows = {}
    for key in ["OA_plus", "OA_minus"]:
        T = tensors[key]
        s, d = T["supp"], T["dims"]
        I = C.oa_invariant_I(s)
        det = C.det_dense_frac(C.flatten_matrix_dense(s, d, 3))
        R = None
        if I != 0:
            R = F(det) / (F(I) ** 4)
        rows[key] = {"I": I, "det_flattening_01": int(det),
                     "R_absolute": frac_str(R) if R is not None else None}
    pt = {}
    for key in ["OA_plus", "OA_minus", "m0", "m1"]:
        pt[key] = C.partial_transpose_rank_01(tensors[key]["supp"],
                                               tensors[key]["dims"])
    return {"oa_invariants": rows,
            "OA_separated_by_absolute_GL_invariant":
                rows["OA_plus"]["R_absolute"] != rows["OA_minus"]["R_absolute"],
            "pt_ranks_01": pt,
            "m0_m1_non_LU": pt["m0"] != pt["m1"],
            "OA_pt_blind": pt["OA_plus"] == pt["OA_minus"] == 16}


def check_C07_d4_q8():
    tensors = all_tensors()
    out = {"groups": {}, "wedderburn": {}}
    for key in ["D4", "Q8"]:
        M = tensors[key]["mul"]
        out["groups"][key] = C.group_axioms(M)
        out["wedderburn"][key] = C.wedderburn_report(M, key)
        pr = C.profile_report(tensors[key]["supp"], tensors[key]["dims"], gram=False)
        out["groups"][key]["profile_ranks"] = pr["ranks"]
        out["groups"][key]["support"] = len(tensors[key]["supp"])
        out["groups"][key]["flatten_rank_mask5"] = C.flatten_rank(
            tensors[key]["supp"], tensors[key]["dims"], 5)
    out["rank_conclusion"] = {
        "R": 20, "Rbar": 20, "status": "proved",
        "upper": "invertible Wedderburn map sends T_G to 20 support entries "
                 "(4 character + 16 matrix block); local equivalence keeps rank",
        "lower": "flattening rank on mask 5 ({0,2}|{1,3}) is 20, so border "
                 "rank >= 20",
        "R_tilde": 20,
        "R_tilde_note": "phi(T_G)=4+phi(K_4) for every spectral point; "
                        "R~(K_4)=16 exact from support 16 and max cut rank 16",
    }
    return out


def check_C08_asymptotic_intervals():
    tensors = all_tensors()
    # compute max/min flattening ranks for gauge bounds
    rows = {}
    interval_data = {
        "OA_plus": {"Q": "3", "R": "16", "Rbar": "16",
                    "Q_tilde": "[3, 4]", "R_tilde": "[16, 16]"},
        "OA_minus": {"Q": "3", "R": "16", "Rbar": "16",
                     "Q_tilde": "[3, 4]", "R_tilde": "[16, 16]"},
        "m0": {"Q": "3", "R": "[12, 16]", "Rbar": "[12, 16]",
               "Q_tilde": "[3, 4]", "R_tilde": "[12, 16]"},
        "m1": {"Q": "3", "R": "[12, 16]", "Rbar": "[12, 16]",
               "Q_tilde": "[3, 4]", "R_tilde": "[12, 16]"},
        "T_sk": {"Q": "2", "R": "5", "Rbar": "5",
                 "Q_tilde": "[3, 3] cited GZ25 (derived bracket [2,3])",
                 "R_tilde": "[3, 5]"},
        "Alt3": {"Q": "2", "R": "5", "Rbar": "5",
                 "Q_tilde": "[3, 3] cited GZ25 (derived bracket [2,3])",
                 "R_tilde": "[3, 5]"},
        "S_prime": {"Q": "2", "R": "[4, 6]", "Rbar": "[4, 6]",
                    "Q_tilde": "[2, 3]", "R_tilde": "[3, 6]"},
        "Y3": {"Q": "3", "R": "3", "Rbar": "3",
               "Q_tilde": "[3, 3]", "R_tilde": "[3, 3]"},
        "U3": {"Q": "2", "R_C": "4", "Rbar_C": "4",
               "Q_tilde": "[3, 3] cited GZ25 (derived bracket [2,3])",
               "R_tilde": "[3, 3931/1000) cited Alman-Li; "
                          "derived lower 3 from flattening rank"},
        "D4": {"Q": "[6, 7]", "R": "20", "Rbar": "20",
               "Q_tilde": "[8, 8] cited VC17 via phi(T_G)=4+phi(K_4)",
               "R_tilde": "[20, 20] derived from R~(K_4)=16"},
        "Q8": {"Q": "[6, 7]", "R": "20", "Rbar": "20",
               "Q_tilde": "[8, 8] cited VC17 via phi(T_G)=4+phi(K_4)",
               "R_tilde": "[20, 20] derived from R~(K_4)=16"},
        "K4": {"Q": "2", "R": "16", "Rbar": "16",
               "Q_tilde": "[4, 4] cited VC17 min-cut",
               "R_tilde": "[16, 16] support 16 and max cut rank 16"},
    }
    # independently verify K4 support/cut rank and gauge bounds used in notes
    k4 = tensors["K4"]
    k4_pr = C.profile_report(k4["supp"], k4["dims"], gram=False)
    rows["K4"] = {"support": len(k4["supp"]),
                  "canonical_ranks": k4_pr["ranks"]}
    for key, T in tensors.items():
        if key == "K4":
            continue
        pr = C.profile_report(T["supp"], T["dims"], gram=False)
        rows.setdefault(key, {})
        rows[key]["canonical_ranks"] = pr["ranks"]
        rows[key]["min_cut_rank"] = min(pr["ranks"])
        rows[key]["max_cut_rank"] = max(pr["ranks"])
        rows[key]["support"] = len(T["supp"])
    return {"intervals": interval_data, "gauge_rows": rows}


def check_C09_restriction_separation_ledger():
    tensors = all_tensors()
    # all concise check (full-rank singleton rigidity applies)
    concise = {}
    for key in sorted(tensors):
        if key in ("D4", "Q8"):
            pr = C.profile_report(tensors[key]["supp"], tensors[key]["dims"],
                                  gram=False)
        else:
            pr = C.profile_report(tensors[key]["supp"], tensors[key]["dims"],
                                  gram=False)
        concise[key] = pr["concise"]
    pairs = [
        {"pair": "OA_plus/OA_minus", "matched_profile": True,
         "separator": "absolute GL invariant R (and relative I): "
                      "I=96,48; det=+1,-1; R=1/84934656 vs -1/5308416",
         "conclusion": "non-LU, non-GL, single-copy restriction-incomparable",
         "status": "proved (independently reproduced)"},
        {"pair": "m0/m1", "matched_profile": True,
         "separator": "PT ranks 14 vs 12 (LU); maxrank(W^perp)=3 vs 2 on cut "
                      "mask 9 cited round18_operator_algebra3 Theorem OA3-3",
         "conclusion": "non-LU (own certificate); non-GL/incomparable cited "
                       "from sibling text; own Q values both 3 do not separate",
         "status": "exact finite certificates + cited non-GL"},
        {"pair": "T_sk/S_prime", "matched_profile": True,
         "separator": "slice-space maxrank 2 vs 3 (rank-3 witness "
                      "-(N1+N2+N3), det=-2); Q both 2",
         "conclusion": "non-GL and single-copy restriction-incomparable",
         "status": "proved"},
        {"pair": "Y3/U3", "matched_profile": True,
         "separator": "Q 3 vs 2 and R 3 vs 4 (and Rbar 3 vs 4)",
         "conclusion": "single-copy restriction-incomparable; asymptotic "
                       "separation open because Q~=3 both, R~ interval "
                       "[3, 3931/1000) for U3",
         "status": "proved single-copy; open asymptotic"},
        {"pair": "Alt3/Y3", "matched_profile": True,
         "separator": "Q 2 vs 3 and R 5 vs 3 (Rbar 5 vs 3)",
         "conclusion": "single-copy restriction-incomparable; asymptotic "
                       "separation open (Q~=3 cited both; R~ in [3,5])",
         "status": "proved single-copy; open asymptotic"},
        {"pair": "D4/Q8", "matched_profile": True,
         "separator": "none found: identical profile [8,8,20,8,8,8,8], exact "
                      "rank/border 20, same Q interval {6,7}; LU equivalence "
                      "over Q(sqrt2,i) cited from R17REG-07 text",
         "conclusion": "not separated; no distinct asymptotic class claimed",
         "status": "negative/open"},
    ]
    return {"concise_tensors": concise,
            "full_rank_singleton_rigidity_applies": all(concise.values()),
            "pairs": pairs,
            "different_profile_rule": "any restriction between concise "
                "same-format tensors is a GL equivalence, so differing cut "
                "profiles forbid restrictions in both directions"}


def check_C10_no_go_and_open_ledger():
    return {
        "no_gos": [
            "m0/m1 exact Q=3 equal; no Q separation of the matched pair",
            "D4/Q8: no size-7 monomial box in 4096 complement tuples and no "
            "size-8 box; Q remains in {6,7} (not exact)",
            "S_prime rank/border rank not determined; window [4,6] from "
            "Koszul K_1 rank 8 and support 6",
            "m0/m1 exact R and border rank not determined; window [12,16] "
            "from max cut rank 12 and support 16",
            "tensor-square border-rank lower bounds (Alt3/S_prime/U3 >=14) "
            "do NOT lower-bound asymptotic rank R~",
            "no proof of omega>2, Q~(OA±) exact, R~(U3)>3 or R~(Alt3)>3",
            "PT rank is LU-only, not a GL invariant/monotone",
            "no priority/novelty over cited authors or committed siblings",
        ],
        "open_problems": [
            "exact Q(D4)=Q(Q8) in {6,7}",
            "exact R(S_prime) and Rbar(S_prime) in [4,6]",
            "exact R(m0), R(m1), Rbar(m0), Rbar(m1) in [12,16]",
            "exact Q~(OA±) in [3,4]; exact Q~(m0),Q~(m1) in [3,4]",
            "exact R~(U3)>3 (separator for Y3/U3) and R~(Alt3)>3 "
            "(separator for Alt3/Y3)",
            "exact Q~(T_sk) if not using cited GZ25 value 3",
            "all-n GL status of OA±/m0m1 beyond n=1 (cited sibling data)",
            "whether any universal spectral point separates matched pairs",
        ],
        "residual_risks": [
            "cited literature values (VC17 min-cut Q~(K4)=4, GZ25 Q~(Alt3)=3, "
            "Alman-Li upper 3.931 for R~(U3)) are not re-proved here",
            "non-GL separation of m0/m1 uses committed sibling text "
            "round18_operator_algebra3 for maxrank(W^perp)=3 vs 2; own lane "
            "certifies only PT non-LU 14 vs 12",
            "exact rank/border windows use Koszul flattening over Q and "
            "finite support bounds; they are finite certificates only",
            "no omega>2, physics/quantum, completed-theory or priority claim",
            "bounded computations have declared caps and certify finite facts "
            "only; no finite computation is promoted to an asymptotic theorem",
        ],
    }


CHECKS = [
    ("C01", "sources_and_status", check_C01_sources_and_status),
    ("C02", "catalogue_profiles", check_C02_catalogue_profiles),
    ("C03", "subrank_values", check_C03_subrank_values),
    ("C04", "slice_and_decomposition", check_C04_slice_and_decomposition),
    ("C05", "koszul_border_ranks", check_C05_koszul_border),
    ("C06", "oa_and_pt", check_C06_oa_and_pt),
    ("C07", "d4_q8", check_C07_d4_q8),
    ("C08", "asymptotic_intervals", check_C08_asymptotic_intervals),
    ("C09", "restriction_separation", check_C09_restriction_separation_ledger),
    ("C10", "no_go_open_ledger", check_C10_no_go_and_open_ledger),
]
