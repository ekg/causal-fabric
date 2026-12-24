"""Exact checks (C01-C11) for lane ``round18_operator_algebra3``.

Every function returns a deterministic JSON-serialisable dict of exact values
(``int``, ``str``, ``bool``, ``list``, ``dict``).  No floats, no randomness and
no sibling imports occur.
"""

from fractions import Fraction as F

from . import core as C

CAPS = {
    "records": 12,
    "max_group_order": 16,
    "max_support": 256,
    "labelled_cuts_per_tensor": 14,
    "max_gram_block": 16,
    "slice_space_matrix_order_cap_for_dual": 8,
    "slice_cuts": 3,
    "minors_rank_cap": 3,
    "blowup_witness_combo_cap": 120,
    "deterministic_probes_per_record": {"4": 5, "8": 4, "9": 2, "16": 3},
    "matched_pair_count": 13,
    "power_ledger_powers": [1, 2, 3],
    "epsilon_invariant_support_cap": 256,
    "charpoly_cut": "01",
    "charpoly_tensor_cap": 7,
}

# ---------------------------------------------------------------------------
# Tensor catalogue used by the invariant checks
# ---------------------------------------------------------------------------

SMALL_RATIONAL_RECORDS = (
    "T_C4_trivial",
    "T_F2_2_trivial", "T_F2_2_pauli",
    "T_F2_3_trivial", "T_F2_3_k1",
    "T_D4_trivial", "T_Q8_trivial",
)


def small_tensors():
    t = {k: C.group_basis_tensor(k) for k in SMALL_RATIONAL_RECORDS}
    t["OA_plus"] = C.oa_tensor(False)
    t["OA_minus"] = C.oa_tensor(True)
    t["m0"] = C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")
    t["m1"] = C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1")
    return t


def d4_tensors():
    t = {k: C.group_basis_tensor(k) for k in
         ("T_C4_trivial", "T_F2_2_trivial", "T_F2_2_pauli")}
    t["OA_plus"] = C.oa_tensor(False)
    t["OA_minus"] = C.oa_tensor(True)
    t["m0"] = C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")
    t["m1"] = C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1")
    return t


# ---------------------------------------------------------------------------
# C01 records and cocycle certificates
# ---------------------------------------------------------------------------

def c01_records_and_cocycles():
    recs = [C.verify_group_and_cocycle(k) for k in C.RECORD_KEYS]
    total = sum(r["total_violations"] for r in recs)
    return {"records": recs, "total_violations": total,
            "all_clean": total == 0,
            "n_records": len(recs)}


# ---------------------------------------------------------------------------
# C02 all-cut flat profiles
# ---------------------------------------------------------------------------

def c02_all_cut_profiles():
    out = {}
    for key in C.RECORD_KEYS:
        t = C.group_basis_tensor(key)
        rep = C.profile_report(t)
        d = t["dims"][0]
        out[key] = {
            "d": d, "field": t["field"],
            "canonical_ranks": rep["canonical_ranks"],
            "expected_canonical": rep["expected_canonical"],
            "canonical_ranks_match": rep["canonical_ranks"] ==
            rep["expected_canonical"],
            "all_flat": rep["all_flat"],
            "balanced": rep["balanced"], "concise": rep["concise"],
            "connected": rep["connected"],
            "max_gram_block": max(v["max_gram_block"]
                                  for v in rep["cuts"].values()),
            "cut_count": len(rep["cuts"]),
            "eigenvalue_distribution_cut01":
                rep["cuts"]["3"]["eigenvalue_distribution"],
        }
    for name, t in (("OA_plus", C.oa_tensor(False)),
                    ("OA_minus", C.oa_tensor(True)),
                    ("m0", C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")),
                    ("m1", C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1"))):
        rep = C.profile_report(t)
        out[name] = {
            "d": 4, "field": "Q",
            "canonical_ranks": rep["canonical_ranks"],
            "all_flat": rep["all_flat"], "balanced": rep["balanced"],
            "concise": rep["concise"], "connected": rep["connected"],
            "max_gram_block": max(v["max_gram_block"]
                                  for v in rep["cuts"].values()),
            "cut_count": len(rep["cuts"]),
            "eigenvalue_distribution_cut01":
                rep["cuts"]["3"]["eigenvalue_distribution"],
        }
    # matched-profile pairs (identical canonical ranks + eigenvalue structure)
    pairs = []
    names = list(out)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            if out[a]["d"] != out[b]["d"]:
                continue
            same = (out[a]["canonical_ranks"] == out[b]["canonical_ranks"]
                    and out[a]["all_flat"] == out[b]["all_flat"]
                    and out[a]["eigenvalue_distribution_cut01"] ==
                    out[b]["eigenvalue_distribution_cut01"])
            if same:
                pairs.append([a, b])
    return {"tensors": out, "matched_profile_pairs": pairs,
            "n_matched_profile_pairs": len(pairs)}


# ---------------------------------------------------------------------------
# C03 slice-space / dual-space / ncrank invariant table
# ---------------------------------------------------------------------------

def _slice_table_for(tensors, with_minors=True, blowup_for_dim4=True):
    out = {}
    for name, t in tensors.items():
        rep = C.slice_invariant_report(t, with_minors=with_minors)
        entry = {}
        for cut, rec in rep.items():
            keep = {k: v for k, v in rec.items() if "witness" not in k}
            if (blowup_for_dim4 and rec.get("dim_Wperp") is not None
                    and 0 < rec["dim_Wperp"] <= 4):
                row = int(cut[0])
                col = int(cut[1])
                fixed = (int(cut[3]), int(cut[4]))
                ss = C.slice_space(t, row, col, fixed)
                Wp = C.dual_slice_space(ss["basis"], t["field"])
                bw = C.blowup_witness(Wp, t["field"],
                                      max_combos=CAPS["blowup_witness_combo_cap"])
                keep["ncrank_Wperp_lower"] = bw["ncrank_lower_bound"]
                keep["ncrank_Wperp_upper"] = rec.get("ncrank_Wperp_upper")
                keep["ncrank_Wperp_exact"] = (
                    bw["ncrank_lower_bound"] == rec.get("ncrank_Wperp_upper"))
            entry[cut] = keep
        out[name] = entry
    return out


def c03_slice_dual_invariant_table():
    tensors = small_tensors()
    table = _slice_table_for(tensors)
    # a small d=16 sanity row (slice space only; dual space exceeds the cap)
    f24 = C.slice_invariant_report(C.group_basis_tensor("T_F2_4_k1"),
                                   with_minors=False)
    f24_row = {cut: {"n_slices": r["n_slices"], "dim_W": r["dim_W"],
                     "maxrank_W_lower": r["maxrank_W_lower"],
                     "dim_Wperp": r.get("dim_Wperp")}
               for cut, r in f24.items()}
    return {"table": table,
            "d16_cap_note": ("dual slice spaces for d = 16 have dimension "
                             "d^2 - d = 240 and exceed the declared cap "
                             "cap_dual_dim <= 8; only dim W, maxrank W and "
                             "dim W^perp are recorded"),
            "T_F2_4_k1_slice_row": f24_row,
            "caps": {"dual_space_cap_d": CAPS["slice_space_matrix_order_cap_for_dual"]}}


# ---------------------------------------------------------------------------
# C04 exact m0/m1 separation certificates
# ---------------------------------------------------------------------------

def c04_function_lift_separation():
    m0 = C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")
    m1 = C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1")
    rep0 = C.slice_invariant_report(m0)
    rep1 = C.slice_invariant_report(m1)
    prof0 = C.profile_report(m0)
    prof1 = C.profile_report(m1)
    vectors = {}
    for name, rep in (("m0", rep0), ("m1", rep1)):
        vectors[name] = {
            "dim_W": [rep[c]["dim_W"] for c in ("01|23", "02|13", "03|12")],
            "maxrank_W": [rep[c]["maxrank_W_lower"]
                          for c in ("01|23", "02|13", "03|12")],
            "dim_Wperp": [rep[c].get("dim_Wperp")
                          for c in ("01|23", "02|13", "03|12")],
            "maxrank_Wperp_exact": [rep[c].get("maxrank_Wperp_exact")
                                    for c in ("01|23", "02|13", "03|12")],
            "maxrank_Wperp_lower": [rep[c].get("maxrank_Wperp_lower")
                                    for c in ("01|23", "02|13", "03|12")],
            "nonzero_4x4_minors": [rep[c].get("nonzero_4x4_minors")
                                   for c in ("01|23", "02|13", "03|12")],
            "ncrank_Wperp_upper": [rep[c].get("ncrank_Wperp_upper")
                                   for c in ("01|23", "02|13", "03|12")],
            "common_kernel_dim_Wperp": [rep[c].get("common_kernel_dim_Wperp")
                                        for c in ("01|23", "02|13", "03|12")],
        }
    return {
        "slice_vectors": vectors,
        "separating_cut": "03|12",
        "separator": {"invariant": "maxrank(W^perp) on cut 0,3|1,2",
                      "m0": 3, "m1": 2,
                      "certificates_m0": (
                          "explicit rank-3 witness + vanishing 4x4 minors "
                          "(maxrank <= 3)"),
                      "certificates_m1": (
                          "explicit rank-2 witness + 2-dim common kernel of W^perp "
                          "(all elements rank <= 2)")},
        "singleton_flattening_ranks": {"m0": prof0["singleton_ranks"],
                                       "m1": prof1["singleton_ranks"]},
        "concise": {"m0": prof0["concise"], "m1": prof1["concise"]},
        "profiles_identical": (prof0["canonical_ranks"] ==
                               prof1["canonical_ranks"]),
        "profile": prof0["canonical_ranks"],
        "eigenvalue_distribution_cut01": {
            "m0": prof0["cuts"]["3"]["eigenvalue_distribution"],
            "m1": prof1["cuts"]["3"]["eigenvalue_distribution"]},
        "pt_ranks": {"m0": {k: v["rank"] for k, v in
                            C.pt_ledger(m0).items()},
                     "m1": {k: v["rank"] for k, v in
                            C.pt_ledger(m1).items()}},
        "conclusion": ("maxrank(W^perp) is a GL^4 invariant; m0 and m1 are "
                       "concise with singleton flattening ranks equal to 4, so "
                       "full-rank singleton rigidity forces any restriction "
                       "between them to be a GL equivalence; hence m0 and m1 "
                       "are non-GL and single-copy restriction-incomparable in "
                       "both directions"),
    }


# ---------------------------------------------------------------------------
# C05 Wedderburn block-product determinant identity and factor-degree ledger
# ---------------------------------------------------------------------------

def c05_wedderburn_determinant_identity():
    blocks = {}
    identity = {}
    quads = {}
    ledger = {}
    for key in C.RECORD_KEYS:
        rep = C.block_det_report(key)
        blocks[key] = {k: rep[k] for k in
                       ("d", "block_sizes", "n_blocks", "sum_size_sq",
                        "block_image_spans", "expected_spans", "block_field",
                        "block_multiplication_ok", "uniform_block_size",
                        "guaranteed_power_exponents")}
        idr = C.block_det_identity_report(key)
        identity[key] = {k: idr[k] for k in
                         ("ambient_field", "probes", "ratios",
                          "zero_probes_both_sides", "distinct_nonzero_ratios",
                          "constant_ratio", "constant_ratio_value")}
        # quadratic block irreducibility certificates
        qlist = []
        bl = C.block_decomposition(key)
        for bi, b in enumerate(bl):
            if b["size"] == 2:
                qr = C.quadratic_form_rank(key, bi)
                qlist.append({"block_index": bi, "n_monomials":
                              qr["n_monomials"],
                              "symmetric_matrix_rank":
                              qr["symmetric_matrix_rank"],
                              "irreducible_over_C":
                              qr["irreducible_over_C"]})
        if qlist:
            quads[key] = qlist
        led = C.power_factor_degree_ledger(key, 1)
        ledger[key] = {"block_sizes": rep["block_sizes"],
                       "factor_degree_multiset":
                       led["factor_degree_multiset"],
                       "degree_set": led["degree_set"],
                       "total_degree": led["sum_block_squares"],
                       "d": rep["d"],
                       "degree_matches_d": led["degree_matches_d_power_n"]}
    all_spans_ok = all(
        all(s == e for s, e in zip(blocks[k]["block_image_spans"],
                                   blocks[k]["expected_spans"]))
        for k in C.RECORD_KEYS)
    all_mul_ok = all(blocks[k]["block_multiplication_ok"]
                     for k in C.RECORD_KEYS)
    all_identity = all(identity[k]["constant_ratio"] for k in C.RECORD_KEYS)
    all_quad_irred = all(q["irreducible_over_C"] for k in quads
                         for q in quads[k])
    return {"block_decomposition": blocks,
            "block_product_determinant_identity": identity,
            "quadratic_block_irreducibility": quads,
            "factor_degree_ledger_n1": ledger,
            "all_block_spans_full": all_spans_ok,
            "all_block_multiplications_ok": all_mul_ok,
            "all_probe_ratios_constant": all_identity,
            "all_quadratic_blocks_irreducible": all_quad_irred,
            "constant_ratio_values": {k: identity[k]["constant_ratio_value"]
                                      for k in C.RECORD_KEYS}}


# ---------------------------------------------------------------------------
# C06 tensor powers: block multisets, determinant degree ledger, all-n pairs
# ---------------------------------------------------------------------------

def _degree_set(multiset):
    return sorted(multiset)


def c06_power_ledger_and_all_n_separation():
    ledgers = {}
    for key in C.RECORD_KEYS:
        rows = []
        for n in CAPS["power_ledger_powers"]:
            led = C.power_factor_degree_ledger(key, n)
            rows.append({"n": n, "d_power_n": led["d_power_n"],
                         "block_multiset": led["block_multiset"],
                         "factor_degree_multiset":
                         led["factor_degree_multiset"],
                         "degree_set": led["degree_set"],
                         "degree_matches_d_power_n":
                         led["degree_matches_d_power_n"]})
        ledgers[key] = rows
    # matched pairs by order (d) and their n=1 / all-n separation by the
    # irreducible factor degree multiset of the slice determinant
    by_d = {}
    for key in C.RECORD_KEYS:
        d = C.record_multiplication_table(key)[0]
        by_d.setdefault(d, []).append(key)
    pairs = []
    for d, keys in sorted(by_d.items()):
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                a, b = keys[i], keys[j]
                l1a = C.power_factor_degree_ledger(a, 1)
                l1b = C.power_factor_degree_ledger(b, 1)
                sep1 = l1a["factor_degree_multiset"] != l1b["factor_degree_multiset"]
                # all-n: degree SETS are {m^n} for uniform m and {1,2,...,2^n}
                # for the mixed block multiset {1,1,1,1,2}
                def desc(key):
                    ms = C.block_size_multiset(key)
                    if len(set(ms)) == 1:
                        return ("uniform", ms[0])
                    return ("mixed", tuple(sorted(set(ms))))
                da, db = desc(a), desc(b)
                if da[0] == "uniform" and db[0] == "uniform":
                    sep_all = da[1] != db[1]
                    reason = "uniform block sizes m_A^n vs m_B^n"
                elif da[0] == "mixed" and db[0] == "mixed":
                    sep_all = False
                    reason = "identical mixed block multisets for every n"
                else:
                    other = da[1] if da[0] == "uniform" else db[1]
                    sep_all = True
                    reason = ("mixed degree set {1,2,...,2^n} vs uniform "
                              "{%d^n} differ for every n" % other)
                pairs.append({"pair": [a, b], "d": d,
                              "separated_at_n1": sep1,
                              "degree_multiset_n1": {
                                  a: l1a["factor_degree_multiset"],
                                  b: l1b["factor_degree_multiset"]},
                              "separated_for_all_n": sep_all,
                              "reason": reason})
    # tensor power structure certificates
    power_checks = []
    for a, b in ((C.group_basis_tensor("T_F2_2_trivial"), "T_F2_4_trivial"),
                 (C.group_basis_tensor("T_F2_2_pauli"), "T_F2_4_k2")):
        P = C.tensor_power(a, 2)
        B = C.group_basis_tensor(b)
        power_checks.append({
            "source": a["key"], "target": b,
            "dims_match": P["dims"] == B["dims"],
            "support_size": len(P["supp"]),
            "coefficients_identical": P["supp"] == B["supp"]})
    # block multisets of the two n=2 records previously left open
    open_pair_n2 = {
        "T_F2_4_k1": C.power_factor_degree_ledger("T_F2_4_k1", 2),
        "T_F2_4_k2": C.power_factor_degree_ledger("T_F2_4_k2", 2)}
    n_sep = sum(1 for p in pairs if p["separated_for_all_n"])
    n1_sep = sum(1 for p in pairs if p["separated_at_n1"])
    return {"power_ledgers": ledgers,
            "matched_pairs": pairs,
            "n_pairs": len(pairs),
            "n_separated_n1": n1_sep,
            "n_separated_all_n": n_sep,
            "tensor_power_identities": power_checks,
            "F2_4_k1_k2_power2": open_pair_n2}


# ---------------------------------------------------------------------------
# C07 degree-4 epsilon invariant I and the absolute GL invariant R
# ---------------------------------------------------------------------------

def _fixed_gl_maps():
    I4 = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    D2 = [[2 if i == j == 0 else (1 if i == j else 0) for j in range(4)]
          for i in range(4)]
    Sh = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    return {"I": I4, "D2": D2, "shear": Sh}


def _det4(M):
    return C.mat_det([[F(x) for x in r] for r in M], "Q")


def c07_epsilon_invariant_and_absolute_R():
    vals = {}
    tensors = d4_tensors()
    tensors["K4"] = C.k4_tensor()
    tensors["<2>_4"] = C.unit_tensor(2, 4, 4)
    for name, t in tensors.items():
        vals[name] = C.absolute_gl_invariant_R(t)
        vals[name]["det_02"] = str(C.flattening_det(t, (0, 2)))
        vals[name]["det_03"] = str(C.flattening_det(t, (0, 3)))
    # covariance certificates with explicit integer GL maps
    maps = _fixed_gl_maps()
    cov = []
    for name in ("OA_minus", "T_F2_2_trivial"):
        t = tensors[name]
        I0 = C.epsilon4_invariant(t)
        dets0 = {p: C.flattening_det(t, p) for p in ((0, 1), (0, 2), (0, 3))}
        for label, spec in (
                ("D2 on legs 0,1 + shear on legs 2,3",
                 [maps["D2"], maps["D2"], maps["shear"], maps["shear"]]),
                ("shear on legs 0,1 + D2 on legs 2,3",
                 [maps["shear"], maps["shear"], maps["D2"], maps["D2"]])):
            chi = F(1)
            for M in spec:
                chi *= _det4(M)
            S = C.apply_local_maps(t, spec)
            I1 = C.epsilon4_invariant(S) if len(S["supp"]) <= \
                CAPS["epsilon_invariant_support_cap"] else None
            dets1 = {p: C.flattening_det(S, p) for p in ((0, 1), (0, 2), (0, 3))}
            rec = {"tensor": name, "map": label, "chi": str(chi),
                   "support_after": len(S["supp"]),
                   "I_before": str(I0), "I_after": str(I1),
                   "I_scaling_ok": (I1 is not None and I1 == chi * I0),
                   "det_scaling_ok": all(
                       dets1[p] == (chi ** 4) * dets0[p] for p in dets0)}
            if I0 != 0 and I1 is not None:
                rec["R_before"] = str(dets0[(0, 1)] / I0 ** 4)
                rec["R_after"] = str(dets1[(0, 1)] / I1 ** 4)
                rec["R_invariant"] = rec["R_before"] == rec["R_after"]
            cov.append(rec)
    return {"values": vals, "covariance_certificates": cov,
            "all_covariance_ok": all(r["I_scaling_ok"] and r["det_scaling_ok"]
                                     for r in cov),
            "all_R_invariant": all(r.get("R_invariant", True) for r in cov)}


# ---------------------------------------------------------------------------
# C08 OA_plus vs OA_minus status
# ---------------------------------------------------------------------------

def c08_oa_plus_minus_status():
    tp = C.oa_tensor(False)
    tm = C.oa_tensor(True)
    Rp = C.absolute_gl_invariant_R(tp)
    Rm = C.absolute_gl_invariant_R(tm)
    rows, rhs = C.diagonal_sign_system(tm)
    sol = C.gf2_solve(rows, rhs, 16)
    profp = C.profile_report(tp)
    profm = C.profile_report(tm)
    return {
        "I_plus": Rp["I"], "I_minus": Rm["I"],
        "det01_plus": Rp["det_01"], "det01_minus": Rm["det_01"],
        "R_plus": Rp["R_01"], "R_minus": Rm["R_01"],
        "R_differs": Rp["R_01"] != Rm["R_01"],
        "R_ratio_minus_over_plus": str(F(int(Rm["R_01_num"]),
                                         int(Rm["R_01_den"])) /
                                       F(int(Rp["R_01_num"]),
                                         int(Rp["R_01_den"]))),
        "flattening_det_ratios_blind": (
            C.flattening_det(tp, (0, 1)) * C.flattening_det(tm, (0, 2)) ==
            C.flattening_det(tp, (0, 2)) * C.flattening_det(tm, (0, 1))),
        "diagonal_sign_space_rank": C.sign_space_rank(tm),
        "delta_00_in_diagonal_sign_span": sol["consistent"],
        "singleton_flattening_ranks": {"OA_plus": profp["singleton_ranks"],
                                       "OA_minus": profm["singleton_ranks"]},
        "canonical_ranks": {"OA_plus": profp["canonical_ranks"],
                            "OA_minus": profm["canonical_ranks"]},
        "pt_ranks": {"OA_plus": {k: v["rank"] for k, v in
                                 C.pt_ledger(tp).items()},
                     "OA_minus": {k: v["rank"] for k, v in
                                  C.pt_ledger(tm).items()}},
        "conclusion": ("R(OA_plus) != R(OA_minus) with R an absolute GL^4 "
                       "invariant, so the pair is not GL equivalent (hence not "
                       "LU equivalent); both tensors are concise with singleton "
                       "flattening rank 4, so full-rank singleton rigidity makes "
                       "them single-copy restriction-incomparable in both "
                       "directions.  Diagonal +-1 local maps do not relate them "
                       "(delta_(0,0) is outside the 13-dimensional diagonal sign "
                       "span), and all three flattening determinants flip sign "
                       "together so their ratios are blind."),
    }


# ---------------------------------------------------------------------------
# C09 partial-transpose ledger
# ---------------------------------------------------------------------------

def c09_partial_transpose_ledger():
    ranks = {}
    for name, t in small_tensors().items():
        ranks[name] = {k: v["rank"] for k, v in C.pt_ledger(t).items()}
    charpolys = {}
    for name, t in d4_tensors().items():
        led = C.pt_ledger(t, with_charpoly=True)
        charpolys[name] = {k: {"rank": v["rank"], "tr_P2": v.get("tr_P2"),
                              "tr_P3": v.get("tr_P3"),
                              "charpoly": v.get("charpoly")}
                           for k, v in led.items() if k == "01"}[ "01"]
    return {"pt_ranks_all_cuts": ranks,
            "pt_cut01_charpolys_d4": charpolys,
            "cap": ("charpolys computed for the seven rational d = 4 tensors on "
                    "cut 01 only; d = 8 charpolys exceed the declared cap")}


# ---------------------------------------------------------------------------
# C10 monotonicity and spectral-point no-gos
# ---------------------------------------------------------------------------

def c10_no_gos():
    I4 = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    E00 = [[1 if (i == 0 and j == 0) else 0 for j in range(4)] for i in range(4)]
    T = C.oa_tensor(False)
    S = C.apply_local_maps(T, [E00, E00, I4, I4])
    repT = C.slice_invariant_report(T, with_minors=False)
    repS = C.slice_invariant_report(S, with_minors=False)
    mon = {
        "candidate": "maxrank(W^perp) on cut 01|23",
        "T": {"name": "OA_plus", "dim_W": repT["01|23"]["dim_W"],
              "dim_Wperp": repT["01|23"].get("dim_Wperp"),
              "maxrank_Wperp": repT["01|23"].get("maxrank_Wperp_lower")},
        "S": {"name": "(E00 x E00 x I x I) OA_plus",
              "support": len(S["supp"]),
              "dim_W": repS["01|23"]["dim_W"],
              "dim_Wperp": repS["01|23"].get("dim_Wperp"),
              "maxrank_Wperp": repS["01|23"].get("maxrank_Wperp_lower")},
        "restriction_witness": ("S = (E_00 x E_00 x I x I) T is a restriction "
                               "of T (singular local maps)"),
        "monotone": not (repS["01|23"].get("maxrank_Wperp_lower", 0) >
                         repT["01|23"].get("maxrank_Wperp_lower", 0)),
    }
    # normalization failures on unit tensors <r>_4 with local dimension r
    unit = {}
    for r in (1, 2, 3, 4):
        t = C.unit_tensor(r, 4, r)
        rep = C.slice_invariant_report(t, with_minors=False)
        dimw = rep["01|23"]["dim_W"]
        ss = C.slice_space(t, 0, 1, (2, 3))
        form = C.determinant_form(ss["basis"], "Q", dimw) if dimw > 0 else {}
        squarefree_mono = bool(form) and all(
            all(e <= 1 for e in mono) for mono in form)
        unit["<%d>_4" % r] = {
            "local_dim": r,
            "dim_W": dimw,
            "maxrank_Wperp_lower": rep["01|23"].get("maxrank_Wperp_lower"),
            "slice_det_monomials": len(form),
            "slice_det_degree": (max(sum(m) for m in form) if form else None),
            "slice_det_all_monomials_squarefree": squarefree_mono,
            "slice_det_max_factor_degree_lower_bound": 1 if squarefree_mono
            else None,
        }
    norm_failures = {
        "maxrank_Wperp": {
            "values": {k: v["maxrank_Wperp_lower"] for k, v in unit.items()},
            "required": "phi(<r>_4) = r",
            "refuted": any(v["maxrank_Wperp_lower"] != v["local_dim"]
                           for v in unit.values())},
        "slice_det_max_factor_degree": {
            "values": {k: v["slice_det_max_factor_degree_lower_bound"]
                       for k, v in unit.items()},
            "required": "phi(<r>_4) = r",
            "refuted": any(
                v["slice_det_max_factor_degree_lower_bound"] is not None and
                v["slice_det_max_factor_degree_lower_bound"] != v["local_dim"]
                for v in unit.values())},
    }
    return {"maxrank_Wperp_non_monotone": mon,
            "unit_tensor_normalization": unit,
            "normalization_failures": norm_failures,
            "note": ("maxrank(W^perp) and the slice determinant factor-degree "
                     "multiset are GL-orbit invariants of a fixed format; they "
                     "are not normalized and not restriction-monotone under "
                     "singular local maps, so they are not universal spectral "
                     "points")}


# ---------------------------------------------------------------------------
# C11 sources, definitions, caps, claim statuses
# ---------------------------------------------------------------------------

SOURCES = [
    {"id": "CVZ18",
     "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in "
                 "the asymptotic spectrum of tensors, arXiv:1709.07851v3 "
                 "(26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79; "
                 "DOI 10.1090/jams/996",
     "url": "https://arxiv.org/abs/1709.07851",
     "used": "restriction preorder, asymptotic restriction with n+o(n) copies, "
             "universal spectral point axioms (S1)-(S4), gauge points "
             "Example 1.4, Q~ = min_xi, R~ = max_xi (Proposition 1.6)",
     "provenance": "cited in committed sibling text (round18_algebraic_"
                   "restriction, round18_spectral_monotones2); not refetched "
                   "in this wave"},
    {"id": "FROBENIUS_YAMAGUCHI14",
     "citation": "N. Yamaguchi, Factorization of group determinant in some "
                 "group algebras, arXiv:1405.1900v1 (8 May 2014), math.RT",
     "url": "https://arxiv.org/abs/1405.1900",
     "used": "Frobenius group determinant factorization Theorem 8; dihedral/"
             "quaternion group determinant Theorem 20",
     "provenance": "cited in committed sibling text (round18_algebraic_"
                   "restriction); not refetched in this wave"},
    {"id": "DM18",
     "citation": "H. Derksen, V. Makam, Polynomial identity testing and "
                 "non-commutative rank over C, arXiv:1606.06701 (2016); "
                 "J. Algebra 492 (2017)",
     "url": "https://arxiv.org/abs/1606.06701",
     "used": "commutative rank rk(X) (Definition 1.3), non-commutative rank "
             "(Definition 1.9, Lemma 1.8), inequality rk < ncrank < 2 rk "
             "(Proposition 1.11)",
     "provenance": "cited in committed sibling text (round18_operator_"
                   "matroids, round18_spectral_monotones2); not refetched in "
                   "this wave"},
    {"id": "FROBENIUS_WEDDERBURN",
     "citation": "Wedderburn/Artin-Wedderburn semisimplicity of twisted group "
                 "algebras of finite groups over C; generic determinant "
                 "irreducibility det_m in C[x_ij]",
     "url": "n/a (standard textbook facts)",
     "used": "block decomposition C^alpha[G] = bigoplus M_m; irreducibility of "
             "the generic determinant",
     "provenance": "standard; the block decompositions used here are verified "
                   "explicitly in-lane (C05)"},
    {"id": "R17REG",
     "citation": "committed lane round17_regular (notes.md R17REG-07, "
                 "R17REG-08): explicit D4 -> Q8 Fourier unitary over "
                 "Q(sqrt2,i); degree-4 LU invariant 256 vs 208 for OA_+/OA_-",
     "url": "experiments/round17_regular/notes.md",
     "used": "context only: D4/Q8 LU equivalence and OA_+/OA_- non-LU; not "
             "recomputed in this lane",
     "provenance": "read as committed text only"},
    {"id": "STARTUP_SEARCH",
     "citation": "startup web_search executed before lane files were finalised: "
                 "response id my10dxtfkjuws3 (queries: CVZ arXiv:1709.07851 "
                 "spectral point axioms; Yamaguchi arXiv:1405.1900 group "
                 "determinant factorization; irreducibility of the generic "
                 "determinant / hyperdeterminant epsilon contractions)",
     "url": "https://arxiv.org/abs/1709.07851 ; https://arxiv.org/abs/1405.1900 ; "
            "https://en.wikipedia.org/wiki/Determinantal_variety",
     "used": "confirmation of the four spectral-point axioms (restriction "
             "monotonicity, additivity, multiplicativity, normalization), of "
             "the Yamaguchi 1405.1900 Frobenius group-determinant "
             "factorization, and of irreducibility of the generic determinant "
             "via the irreducible determinantal variety of rank <= n-1 "
             "matrices",
     "provenance": "web_search response my10dxtfkjuws3 (openai provider); no "
                   "answer-mode fetch used in this wave"},
    {"id": "SIBLINGS",
     "citation": "committed sibling lanes read as text: "
                 "round18_algebraic_restriction (slice determinant pattern, "
                 "Lemma AR-2 full-rank singleton rigidity, OPEN-4), "
                 "round18_algebraic_asymptotic (function-lift pair m0/m1), "
                 "round18_geometry_monotones (slice-algebra catalogue, GF(4) "
                 "OA correction), round18_operator_matroids / "
                 "round18_spectral_monotones2 (maxrank/ncrank audits)",
     "url": "experiments/round18_*/notes.md",
     "used": "context, definitions of the matched families and the rigidity "
             "lemma (re-proved in-lane as Lemma OA3-2)",
     "provenance": "read as committed text only; never imported or edited"},
]


def c11_definitions_sources_open():
    return {
        "definitions": {
            "records": "T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab,ab> "
                       "(support d^2); inverse-output convention differs by a "
                       "local permutation on party 3 (GL-equivalent)",
            "OA": "OA_pm = sum_{i,j in GF(4)} (+-1) |i,j,i+j,i*omega+j> "
                  "(support 16, GF(4) with omega^2 = omega+1)",
            "function_lift": "m_phi,s = sum_{a,b in F_2^2} s(4a+b) |a,b,a+b,"
                             "phi(4a+b)> (support 16, +-1 amplitudes; phi, s "
                             "are the declared integer tuples)",
            "slice_space": "W(T) = span of the (row,col) slice matrices of T on "
                           "a labelled 2|2 cut; dim W equals the cut flattening "
                           "rank",
            "dual_slice_space": "W^perp = {Y : tr(Y^T M) = 0 for all M in W}; "
                                "under local GL maps (P,Q) on the cut legs "
                                "W -> P W Q^T and W^perp -> P^{-T} W^perp Q^{-T}",
            "maxrank": "max{rank M : M in W} (Derksen-Makam commutative rank)",
            "ncrank": "non-commutative rank of a matrix space, certified here "
                      "only by explicit shrunk subspaces (upper bounds) and "
                      "explicit M_2-blow-up witnesses (lower bounds)",
            "slice_determinant": "D_T(lambda) = det(sum_g lambda_g M_g) for the "
                                 "cut 0,1|2,3 slice pencil",
            "epsilon_invariant": "I(T) = sum_{a,b,c,d} T_a T_b T_c T_d "
                                 "prod_k eps[a_k,b_k,c_k,d_k] (degree-4 "
                                 "relative GL^4 invariant with character "
                                 "prod_k det A_k)",
            "absolute_R": "R(T) = det(flattening_{01|23}) / I(T)^4, an "
                          "absolute GL^4 invariant where defined",
            "balanced_concise_connected": "balanced: every singleton reduced "
                                          "state flat of rank d; concise: "
                                          "singleton flattening ranks equal d; "
                                          "connected: every cut rank > 1",
        },
        "sources": SOURCES,
        "caps": CAPS,
        "claims_status": [
            {"id": "R18OA3-01", "status": "proved",
             "text": "lane provenance, exact arithmetic, declared caps"},
            {"id": "R18OA3-02", "status": "independently reproduced",
             "text": "group/cocycle certificates and all-14-cut flat profiles "
                     "for 12 records plus OA_+/OA_- and m0/m1"},
            {"id": "R18OA3-03", "status": "proved",
             "text": "slice-space and dual slice-space invariant package on the "
                     "three 2|2 cuts"},
            {"id": "R18OA3-04", "status": "proved",
             "text": "maxrank(W^perp) = 3 vs 2 separates m0 from m1; non-GL and "
                     "single-copy restriction-incomparable"},
            {"id": "R18OA3-05", "status": "proved",
             "text": "absolute GL^4 invariant R separates OA_+ from OA_- "
                     "(1/84934656 vs -1/5308416)"},
            {"id": "R18OA3-06", "status": "proved",
             "text": "Wedderburn block determinant identity and n=1 factor-"
                     "degree ledger for all 12 records"},
            {"id": "R18OA3-07", "status": "proved",
             "text": "all-n factor-degree theorem; F_2^4 k1 vs k2 separated for "
                     "all n; 11 of 13 matched pairs separated for all n"},
            {"id": "R18OA3-08", "status": "refuted",
             "text": "maxrank(W^perp), slice factor-degree and I are not "
                     "spectral points (normalization/monotonicity failures)"},
            {"id": "R18OA3-09", "status": "negative",
             "text": "D_4 vs Q_8 and C_4 vs F_2^2 trivial unseparated by every "
                     "in-lane invariant"},
            {"id": "R18OA3-10", "status": "open",
             "text": "open ledger and residual risks"},
        ],
        "open": [
            "OPEN-1: standard asymptotic restriction (n+o(n) copies) between "
            "matched-profile pairs remains open in both directions",
            "OPEN-2: exact Q~ and R~ of the matched 4-party tensors (R~ = d^2 "
            "for group-basis tensors by support = crossing rank)",
            "OPEN-3: all-n GL non-equivalence of D4 vs Q8 and C4 vs F_2^2-"
            "trivial is not decided here (sibling text cites LU equivalence "
            "for D4/Q8)",
            "OPEN-4: dual slice-space invariants for d = 16 records (dim "
            "W^perp = 240) exceed the lane cap",
            "OPEN-5: ncrank of the d >= 8 slice spaces is only bracketed "
            "(exact where shrink upper bound meets blow-up lower bound)",
            "OPEN-6: no witness found that I(T) is non-monotone; the degree-4 "
            "relative invariant is only refuted as a spectral point by "
            "normalization",
        ],
        "residual_risks": [
            "Wedderburn block decompositions are declared and verified "
            "in-lane (multiplication, spans, probe determinant identity), but "
            "the general block formula is the standard Artin-Wedderburn "
            "statement, not reproved from first principles",
            "the factor-degree multiset statement relies on irreducibility of "
            "generic determinants (standard) plus the block formula; exact "
            "factorization is certified symbolically only for d = 4 quadratic "
            "blocks (symmetric rank 4) and for the unit tensors",
            "deterministic probe checks are finite certificates, not proofs of "
            "the general identity",
            "R is defined only where I != 0 and the (0,1)|(2,3) flattening is "
            "invertible; it is not a spectral point and not monotone",
            "no omega > 2, priority or novelty claim is made anywhere",
        ],
    }


CHECKS = (
    ("C01", "records_and_cocycles", c01_records_and_cocycles),
    ("C02", "all_cut_flat_profiles", c02_all_cut_profiles),
    ("C03", "slice_dual_invariant_table", c03_slice_dual_invariant_table),
    ("C04", "function_lift_separation", c04_function_lift_separation),
    ("C05", "wedderburn_determinant_identity",
     c05_wedderburn_determinant_identity),
    ("C06", "power_ledger_all_n_separation",
     c06_power_ledger_and_all_n_separation),
    ("C07", "epsilon_invariant_absolute_R", c07_epsilon_invariant_and_absolute_R),
    ("C08", "oa_plus_minus_status", c08_oa_plus_minus_status),
    ("C09", "partial_transpose_ledger", c09_partial_transpose_ledger),
    ("C10", "no_gos", c10_no_gos),
    ("C11", "definitions_sources_open", c11_definitions_sources_open),
)
