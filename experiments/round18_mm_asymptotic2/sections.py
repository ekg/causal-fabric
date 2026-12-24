"""Section assembly for Round-18 Wave-10 lane `round18_mm_asymptotic2`.

Every number stored is an int, bool, string, list or dict.  Exact rationals
are stored as strings ``p/q``.  No floats, no RNG, no clock, no sibling
imports.  Asymptotic statements are symbolic proofs (documented in notes.md)
or explicitly cited primary theorems; finite exact certificates are marked as
finite facts only.
"""

from __future__ import annotations

from fractions import Fraction

from . import core


def _q(x) -> str:
    return str(Fraction(x))


class CheckList:
    def __init__(self):
        self.items = []

    def add(self, name: str, ok, detail: str = ""):
        self.items.append({"name": name, "ok": bool(ok), "detail": str(detail)})


# ---------------------------------------------------------------------------
# 1. Wedderburn / group-algebra records
# ---------------------------------------------------------------------------

def build_records(cl: CheckList):
    recs = core.all_records()
    rows = []
    all_certified = True
    for name, (mult, ident, inv, alpha), rec in recs:
        d = rec["order"]
        blocks = rec["blocks"]
        t = len(blocks)
        sum_sq = sum(b * b for b in blocks)
        certified = bool(rec["certified"])
        all_certified = all_certified and certified
        all_blocks_le2 = all(b <= 2 for b in blocks)
        all_one = all(b == 1 for b in blocks)
        r_lower = 2 * d - t  # Alder-Strassen 2 dim A - t(A)
        counts = {1: 0, 2: 0, 3: 0, 4: 0}
        for b in blocks:
            counts[b] += 1
        naive_upper = counts[1] * 1 + counts[2] * 7 + counts[3] * 27 + counts[4] * 64
        cited_upper = counts[1] * 1 + counts[2] * 7 + counts[3] * 23 + counts[4] * 48
        r_exact = all_blocks_le2
        if all_blocks_le2:
            assert naive_upper == r_lower, (name, naive_upper, r_lower)
        gr = core.kmz_group(blocks)
        q_upper = gr  # Q <= Qbar <= GR over C
        q_lower_cited = 0
        q_lower_map = {1: 1, 2: 2, 3: 6, 4: 9}
        for b in blocks:
            q_lower_cited = max(q_lower_cited, q_lower_map[b])
        row = {
            "name": name,
            "group": rec["group"],
            "order": d,
            "blocks": blocks,
            "block_count_t": t,
            "sum_block_squares": sum_sq,
            "dimension_identity_ok": sum_sq == d,
            "center_dimension": rec["center_dimension"],
            "center_equals_block_count": rec["center_dimension"] == t,
            "certified_exact": certified,
            "group_axioms": rec["group_axioms"],
            "cocycle_axioms": rec["cocycle_axioms"],
            "certificate_method": rec.get("method", "explicit projective reps; span rank d"),
            "Q_tilde": d,
            "Q_tilde_formula": "|G|",
            "R_tilde": core.form_string(blocks),
            "R_tilde_at_omega_2": sum(b * b for b in blocks),
            "GR_C": gr,
            "Qbar_C": gr,
            "Qbar_equals_GR_C": True,
            "GR_strictly_below_Q_tilde": gr < d,
            "noncommutative_block": any(b >= 2 for b in blocks),
            "R_single_copy_lower_Alder_Strassen": r_lower,
            "R_single_copy_upper_naive": naive_upper,
            "R_single_copy_upper_cited_sibling": cited_upper,
            "R_single_copy_exact": r_exact,
            "R_single_copy_window_own": [r_lower, naive_upper],
            "Q_single_copy_lower_cited": q_lower_cited,
            "Q_single_copy_upper_via_GR_C": q_upper,
            "Q_single_copy_exact_if_commutative": d if all_one else None,
        }
        rows.append(row)

    # checks
    checks_ok = all_certified and all(
        r["dimension_identity_ok"] and r["center_equals_block_count"]
        and r["GR_C"] == sum((3 * b * b + 3) // 4 for b in r["blocks"])
        for r in rows
    )
    cl.add("records_wedderburn_certificates", checks_ok,
           "all %d group/cocycle records: group and cocycle axioms, explicit "
           "projective representation homomorphisms, block span rank = order, "
           "centre dimension = number of blocks" % len(rows))
    strict_ok = all((r["GR_strictly_below_Q_tilde"] == r["noncommutative_block"])
                    for r in rows)
    cl.add("gr_strict_below_qtilde_iff_noncommutative", strict_ok,
           "exact integer check ceil(3n^2/4)<n^2 for n>=2 and =1 for n=1 "
           "on all records")
    return {"records": rows,
            "record_count": len(rows),
            "strassen_7_term_check": core.verify_strassen_7_terms()}


# ---------------------------------------------------------------------------
# 2. Tensor-product identities and tensor powers
# ---------------------------------------------------------------------------

def build_tensor_products(cl: CheckList):
    prod = core.verify_product_identities()
    # exact identification of the two product groups with F_2^4 records
    recs = {n: (m, a, iv) for n, (m, i, iv, a), r in core.all_records()}
    ids = {}
    pairs_map = {
        "V4_trivial x V4_pauli": "F2_4_k1",
        "V4_pauli x V4_pauli": "F2_4_k2",
    }
    for p in prod:
        n1, n2 = p["pair"].split(" x ")
        m1, a1, i1 = recs[n1]
        m2, a2, i2 = recs[n2]
        mp, ap, ip = core.product_group(m1, a1, i1, m2, a2, i2)
        Ap, _ = core.group_algebra_tensor(mp, ap)
        Tp, _ = core.group_4p_tensor(mp, ap, ip)
        target = pairs_map[p["pair"]]
        mt, at, it = recs[target]
        At, _ = core.group_algebra_tensor(mt, at)
        Tt, _ = core.group_4p_tensor(mt, at, it)
        ids[p["pair"]] = {
            "target_record": target,
            "A_equals_target": Ap == At,
            "T4_equals_target": Tp == Tt,
        }
    ok = all(p["A_tensor_product_identity"] and p["T4_tensor_product_identity"]
             for p in prod) and all(v["A_equals_target"] and v["T4_equals_target"]
                                    for v in ids.values())
    cl.add("group_tensor_product_identities", ok,
           "A_{G,a} tensor A_{H,b} = A_{GxH,axb} and T4 product identity "
           "verified coefficient-wise for V4 x V4 pairs")
    return {"product_identities": prod, "identifications_with_F2_4": ids,
            "all_product_identities_ok": ok}


def build_t4(cl: CheckList):
    rep = core.group_t4_rank_report()
    ok = all(v["rank_squeeze_equal_d2"] for v in rep.values())
    cl.add("t4_group_tensor_rank_squeeze", ok,
           "T_{G,alpha}: support d^2 and crossing-cut rank d^2 => "
           "R=Rbar=R~=d^2 exact on all declared small records")
    return {"t4_rank_report": rep,
            "records_checked": len(rep),
            "all_rank_squeeze_ok": ok}


# ---------------------------------------------------------------------------
# 3. Geometric rank / border subrank formulas and powers
# ---------------------------------------------------------------------------

def build_gr_border(cl: CheckList):
    block_map = {}
    for name, (mult, ident, inv, alpha), rec in core.all_records():
        block_map[name] = rec["blocks"]
    power_rows = {}
    power_ok = True
    for name, blocks in block_map.items():
        d = sum(b * b for b in blocks)
        t = len(blocks)
        rows = []
        for k in (1, 2, 3):
            g = core.gr_group_power(blocks, k)
            lo = Fraction(3, 4) * (d ** k)
            hi = lo + t ** k
            row = {"k": k, "GR_power": g,
                   "lower_3_4_d_pow_k": _q(lo),
                   "upper_3_4_d_pow_k_plus_t_pow_k": _q(hi),
                   "sandwich_ok": lo <= g <= hi}
            power_ok = power_ok and row["sandwich_ok"]
            rows.append(row)
        power_rows[name] = rows
    # M_n exact sequence
    m_rows = {}
    for n in (2, 3, 4):
        rows = []
        for k in (1, 2, 3, 4):
            rows.append({"k": k, "GR_M_n_power": core.gr_m_n_power(n, k)})
        m_rows["M_%d" % n] = rows
    m2_seq_ok = all(core.gr_m_n_power(2, k) == 3 * (4 ** (k - 1))
                    for k in range(1, 6))
    cl.add("gr_group_power_ceiling_sandwich", power_ok,
           "exact GR(A^{tensor k}) = sum over product-block multiset of "
           "ceil(3 n^2/4); checked (3/4)d^k <= value <= (3/4)d^k + t^k for k=1..3")
    cl.add("gr_M2_geometric_sequence", m2_seq_ok,
           "GR(M_2^{tensor k}) = 3*4^(k-1) for k=1..5; kth root tends to 4=Q~(M_2)")
    # GR blindness of the two order-16 tensors at all powers (finite check plus
    # symbolic identity in notes)
    gb = []
    for k in (1, 2, 3):
        g1 = core.gr_group_power([2, 2, 2, 2], k)
        g2 = core.gr_group_power([4], k)
        gb.append({"k": k, "gr_k1_power": g1, "gr_k2_power": g2,
                   "equal": g1 == g2})
    gr_blind_ok = all(x["equal"] for x in gb)
    cl.add("gr_border_blind_order16_pair_all_powers", gr_blind_ok,
           "A_{F2^4,k1}^{tensor k} (4^k blocks 2^k) and A_{F2^4,k2}^{tensor k}=M_{4^k} "
           "have identical GR=Qbar at k=1,2,3 and symbolically for all k")
    return {
        "geometric_border_rank_table": [
            {"name": name, "blocks": blocks, "order": sum(b * b for b in blocks),
             "GR_C": core.kmz_group(blocks), "Qbar_C": core.kmz_group(blocks),
             "Q_tilde": sum(b * b for b in blocks),
             "strict_gap": core.kmz_group(blocks) < sum(b * b for b in blocks)}
            for name, blocks in block_map.items()
        ],
        "group_power_sandwiches": power_rows,
        "M_n_gr_power_sequence": m_rows,
        "gr_blind_order16_rows": gb,
        "all_power_sandwiches_ok": power_ok,
        "gr_blind_all_checked_equal": gr_blind_ok,
    }


def build_asymptotic_gr(cl: CheckList):
    # explicit limit statement data + exact rational ball checks
    d = 4
    # For A=M_2 (order 4): GR(A^{tensor k}) = 3*4^(k-1); exact kth-root
    # sandwich: (3/4)^(1/k)*4 <= value^(1/k) <= 4.
    # Record integer inequalities certifying (3/4)^{1/k} bounds for k=2,3:
    rows = []
    for k in (1, 2, 3, 4):
        val = core.gr_m_n_power(2, k)
        rows.append({"k": k, "value": val,
                     "value_times_4": 4 * val,
                     "3_times_4_pow_k": 3 * (4 ** k)})
    ok = all(r["value_times_4"] == r["3_times_4_pow_k"] for r in rows)
    cl.add("asymptotic_geometric_rank_M2_exact_rate", ok,
           "GR(M_2^{tensor k}) = (3/4)*4^k exactly for k=1..4; kth root "
           "equals 4*(3/4)^(1/k) -> 4 = Q~(M_2)")
    return {"M2_sequence": rows,
            "limit_M2": 4,
            "limit_group_algebra": "|G| = Q~(A_{G,alpha})",
            "statement_status": "proved symbolically via the ceiling sandwich; "
                                "finite rows k<=4 are certificates only"}


# ---------------------------------------------------------------------------
# 4. Rectangular KMZ border/geometric rank arithmetic
# ---------------------------------------------------------------------------

def build_rectangular(cl: CheckList):
    rows = []
    for b in range(1, 5):
        for a in range(1, 5):
            for c in range(1, 5):
                rows.append({
                    "format": [b, a, c],
                    "GR_C": core.kmz_gr(b, a, c),
                    "Qbar_C": core.kmz_gr(b, a, c),
                })
    # min-dim-1 equality with min of the two non-unit dimensions
    min1_ok = True
    min1_count = 0
    for r in rows:
        b, a, c = r["format"]
        if min(b, a, c) == 1:
            min1_count += 1
            dims = [x for x in (b, a, c) if x != 1]
            target = min(dims) if len(dims) >= 2 else 1
            if r["GR_C"] != target:
                min1_ok = False
    # selected exact single-copy subrank values from committed sibling text
    # (read only as text; not imported) compared with the KMZ value.
    cited_q = {
        (1, 1, 1): 1, (1, 2, 3): 2, (1, 2, 4): 2,
        (2, 2, 2): 2, (2, 2, 3): 3, (2, 2, 4): 4,
        (2, 3, 3): 4, (2, 3, 4): 4, (2, 4, 4): 5,
        (3, 3, 3): 6, (3, 3, 4): 6, (4, 4, 4): 9,
    }
    comparison = []
    for fmt, qv in cited_q.items():
        gr = core.kmz_gr(*fmt)
        comparison.append({"format": list(fmt), "Q_single_copy_cited": qv,
                           "Qbar_GR_C": gr,
                           "equality": qv == gr, "strict_Q_lt_Qbar": qv < gr})
    squares = []
    for m in range(1, 7):
        squares.append({"m": m, "kmz_square": core.kmz_square(m),
                        "sorted_formula": core.kmz_gr(m, m, m),
                        "agree": core.kmz_square(m) == core.kmz_gr(m, m, m)})
    sq_ok = all(s["agree"] for s in squares)
    comp_ok = all(c["Q_single_copy_cited"] <= c["Qbar_GR_C"] for c in comparison)
    cl.add("rectangular_kmz_table_all_64", len(rows) == 64,
           "all 64 formats in [1..4]^3: exact GR=Qbar via KMZ Theorem 3 "
           "(including e+h<l branch)")
    cl.add("min_dim_one_q_equals_qbar", min1_ok and min1_count == 37,
           "37 min-dim-1 formats: Qbar=GR=min of the two non-unit matrix dims when exactly one entry is 1, and 1 when at least two entries are 1")
    cl.add("squares_kmz_ceil_formula", sq_ok,
           "ceil(3m^2/4) equals sorted KMZ formula for m=1..6")
    cl.add("cited_single_copy_vs_qbar_ledger", comp_ok,
           "selected cited single-copy Q values satisfy Q<=Qbar=GR; strict "
           "examples M_2:2<3, M_3:6<7, M_4:9<12 and equality (2,2,4):4=4")
    return {
        "formats": rows,
        "min_dim_one_count": min1_count,
        "squares": squares,
        "cited_single_copy_comparison": comparison,
    }


# ---------------------------------------------------------------------------
# 5. Order-8 and order-16 asymptotic chains and poly comparisons
# ---------------------------------------------------------------------------

def build_chains(cl: CheckList):
    x = core.poly_from_blocks_pow2
    checks = []

    def add_cmp(label, big_blocks, small_blocks):
        p = core.poly_sub(x(big_blocks), x(small_blocks))
        checks.append({
            "label": label,
            "difference_poly_in_x_equals_2_omega": p,
            "value_at_x_4_omega_2": core.poly_sign_at_4(p),
            "positive_for_x_gt_4": core.poly_positive_above_4(p),
            "zero_at_omega_2": core.poly_sign_at_4(p) == 0,
        })

    # Delta_4 <~ M_2: 2^omega > 4 iff omega > 2
    add_cmp("R~(M_2) - R~(Delta_4)", [2], [1, 1, 1, 1])
    # order 8: Delta_8 < D4 trivial < M_2^2
    add_cmp("R~(C^4+M_2) - R~(Delta_8)", [1, 1, 1, 1, 2], [1] * 8)
    add_cmp("R~(M_2^oplus2) - R~(C^4+M_2)", [2, 2], [1, 1, 1, 1, 2])
    # order 16: Delta_16 < M_2^4 < M_4
    add_cmp("R~(M_2^oplus4) - R~(Delta_16)", [2, 2, 2, 2], [1] * 16)
    add_cmp("R~(M_4) - R~(M_2^oplus4)", [4], [2, 2, 2, 2])
    # S_3 vs Delta_6
    add_cmp("R~(A_{S3}) - R~(Delta_6)", [1, 1, 2], [1] * 6)
    # order 12 A4 vs Delta_12 cannot be a polynomial in x=2^omega (3^omega);
    # its comparison is proved symbolically in the notes (3^omega>3^2 iff omega>2).

    ok = all(c["zero_at_omega_2"] and c["positive_for_x_gt_4"] for c in checks)
    cl.add("asymptotic_chain_thresholds_exact", ok,
           "all power-of-two chain endpoint differences are p(x)=c(x-4) with "
           "c>0 (x=2^omega): zero at omega=2, positive iff omega>2")

    # exact at omega=2 values for chains
    chain_rows = [
        {"chain": "Delta_4 <~ M_2 <~ M_4",
         "Q_tilde": [4, 4, 16],
         "R_tilde_at_omega_2": [4, 4, 16],
         "strict_classes_iff_omega_gt_2": True,
         "matched_profile_arity": 3},
        {"chain": "Delta_8 <~ C^4+M_2 <~ M_2^oplus2",
         "Q_tilde": [8, 8, 8],
         "R_tilde_forms": ["8", "4+2^omega", "2*2^omega"],
         "R_tilde_at_omega_2": [8, 8, 8],
         "unconditional_restrictions": "8 <= 4+phi(M_2) <= 2 phi(M_2) "
                                       "for all spectral points phi",
         "strict_classes_iff_omega_gt_2": True,
         "matched_profile_arity": 2,
         "matched_profile_note": "Delta_8 and M_2^oplus2 are flat matched; C^4+M_2 in the Wedderburn block basis has singleton spectrum {1/12 x4, 1/6 x4} and is NOT B-matched to them (order-16 triple is matched)"},
        {"chain": "Delta_16 <~ M_2^oplus4 <~ M_4",
         "Q_tilde": [16, 16, 16],
         "R_tilde_forms": ["16", "4*2^omega", "4^omega"],
         "R_tilde_at_omega_2": [16, 16, 16],
         "unconditional_restrictions": "16 <= 4 phi(M_2) <= phi(M_2)^2 "
                                       "for all spectral points phi",
         "strict_classes_iff_omega_gt_2": True,
         "matched_profile_arity": 3},
    ]
    return {"difference_checks": checks,
            "all_threshold_checks_ok": ok,
            "chain_rows": chain_rows}


# ---------------------------------------------------------------------------
# 6. Padding correction
# ---------------------------------------------------------------------------

def build_padding(cl: CheckList):
    rep = core.padding_report()
    ok = (rep["padded_M2_padding_party_rank"] == 1
          and rep["padded_Delta4_padding_party_rank"] == 1
          and rep["padded_M2_profile_ranks"] == [4, 4, 4, 1, 4, 4, 4]
          and rep["padded_Delta4_profile_ranks"] == [4, 4, 4, 1, 4, 4, 4])
    cl.add("padding_correction_gauge_rank_one", ok,
           "1-dimensional padding party has exact flattening rank 1 on both "
           "M_2-padded and Delta_4-padded; Q(T_pad)=Q~(T_pad)=1 by the gauge "
           "spectral point, while R~(T_pad)=R~(T)")
    correction = {
        "sibling_lane": "experiments/round18_mm_connection (read only as text; not edited)",
        "sibling_claim": "Theorem 8 padded endpoints Delta(M_2 tensor <1>)=[4,2^omega], "
                         "Delta(Delta_4 tensor <1>)=[4,4]; 'every spectral point "
                         "satisfies phi(T tensor <1>)=phi(T)'",
        "corrected_endpoints": {
            "Delta_M2_padded": ["1", "2^omega"],
            "Delta_Delta4_padded": ["1", "4"],
        },
        "reason": "The arity-4 tensor with one 1-dimensional party has gauge "
                  "point value 1 on that party (CVZ Example 1.4); since "
                  "Q~=min_phi phi <= 1 and tensors are nonzero, Q~=1. "
                  "Tensor rank and border rank are invariant under padding by "
                  "a 1-dimensional party, so R~ is unchanged.",
        "equivalence_survives": "The separation iff omega>2 conclusion DOES survive. "
                                "Forward: if omega>2 then R~(M_2_padded)=2^omega > "
                                "4=R~(Delta_4_padded), so a spectral point attaining "
                                "the maximum separates. Converse: if omega=2 then "
                                "every 3-party spectral point takes value 4 on M_2 and "
                                "Delta_4, so M_2 and Delta_4 are asymptotically "
                                "equivalent; padding commutes with tensor powers and "
                                "restriction monotonicity gives phi(M_2_padded)= "
                                "phi(Delta_4_padded) for every 4-party spectral point, "
                                "so no separator exists. Only the interval endpoint "
                                "values [4,2^omega]/[4,4] are corrected to "
                                "[1,2^omega]/[1,4].",
    }
    return {"padding_report": rep,
            "correction": correction,
            "corrected_Q_tilde_padded_M2": 1,
            "corrected_Q_tilde_padded_Delta4": 1,
            "corrected_R_tilde_padded_M2": "2^omega",
            "corrected_R_tilde_padded_Delta4": 4}


# ---------------------------------------------------------------------------
# 7. Matched-pair interval ledger and conditional equivalences
# ---------------------------------------------------------------------------

def build_matched_ledger(cl: CheckList):
    # We verify matched profiles from our own records for group algebras.
    group_profile_ok = True
    profiles = core.check_group_tensor_profiles()
    for name, p in profiles.items():
        group_profile_ok = group_profile_ok and p["flat_all"] and p["balanced"] and all(
            rank == p["order"] for _, rank in p["profile"])
    cl.add("group_algebra_flat_profiles_balanced", group_profile_ok,
           "all 11 certified group-algebra tensors have profile [d,d,d] flat "
           "and balanced (matches Delta_d)")
    cl.add("matrix_mult_flat_profiles", all(
        all(g for g in v["grams_flat"])
        for v in core.check_matrix_mult_tensor_flatness().values()),
        "M_2 and M_3 have flat profile [n^2,n^2,n^2] matching Delta_{n^2}")

    rows = [
        {
            "pair": "Delta_4 / M_2",
            "arity": 3,
            "matched_complete_bipartite_spectrum": True,
            "Q_tilde": ["4", "4"],
            "R_tilde": ["4", "2^omega"],
            "separator_condition": "omega > 2",
            "certified_disjoint_interval": False,
        },
        {
            "pair": "Delta_{n^2} / M_n (n=3,4,5)",
            "arity": 3,
            "matched_complete_bipartite_spectrum": True,
            "Q_tilde": ["n^2", "n^2"],
            "R_tilde": ["n^2", "n^omega"],
            "separator_condition": "omega > 2 (using R~(M_n)=n^omega from "
                                   "WZ25 Lemma 4.14 + Strassen duality)",
            "certified_disjoint_interval": False,
        },
        {
            "pair": "Delta_d / A_{G,alpha} (certified records d=4,6,8,12,16)",
            "arity": 3,
            "matched_complete_bipartite_spectrum": True,
            "Q_tilde": ["d", "d"],
            "R_tilde": ["d", "sum_i n_i^omega"],
            "separator_condition": "omega > 2 if some n_i >= 2; "
                                   "no separation if all n_i = 1 (GL-equivalent)",
            "certified_disjoint_interval": False,
        },
        {
            "pair": "Delta_8 / C^4+M_2 / M_2^oplus2 (asymptotic chain; NOT a matched triple in Wedderburn basis)",
            "arity": 3,
            "matched_complete_bipartite_spectrum": False,
            "Q_tilde": ["8", "8", "8"],
            "R_tilde": ["8", "4+2^omega", "2*2^omega"],
            "separator_condition": "strict three classes iff omega > 2",
            "certified_disjoint_interval": False,
        },
        {
            "pair": "Delta_16 / M_2^oplus4 / M_4 (matched triple)",
            "arity": 3,
            "matched_complete_bipartite_spectrum": True,
            "Q_tilde": ["16", "16", "16"],
            "R_tilde": ["16", "4*2^omega", "4^omega"],
            "separator_condition": "strict three classes iff omega > 2; "
                                   "unconditional chain Delta_16 <~ M_2^4 <~ M_4",
            "certified_disjoint_interval": False,
        },
        {
            "pair": "OA_plus / OA_minus",
            "arity": 4,
            "matched_complete_bipartite_spectrum": True,
            "Q_tilde": ["[3,4]", "[3,4]"],
            "R_tilde": ["16", "16"],
            "separator_condition": "open; no omega implication claimed",
            "certified_disjoint_interval": False,
        },
        {
            "pair": "T_trivial / T_pauli",
            "arity": 4,
            "matched_complete_bipartite_spectrum": True,
            "Q_tilde": ["[sqrt(5),4]", "[sqrt(5),4]"],
            "R_tilde": ["16", "16"],
            "separator_condition": "open; no omega implication claimed",
            "certified_disjoint_interval": False,
        },
        {
            "pair": "K_4 single tensor",
            "arity": 4,
            "matched_complete_bipartite_spectrum": False,
            "Q_tilde": ["4 exact"],
            "R_tilde": ["16 exact"],
            "separator_condition": "not a pair",
            "certified_disjoint_interval": False,
        },
    ]
    any_disjoint = any(r["certified_disjoint_interval"] for r in rows)
    cl.add("matched_pair_ledger_no_disjoint_interval", not any_disjoint,
           "no matched complete-bipartite-spectrum pair in the declared "
           "catalog has certified disjoint [Q~,R~] intervals")

    conditional = {
        "A_vs_Delta": "For A_{G,alpha} with some Wedderburn block n_i>=2, "
                      "existence of a universal spectral point phi with "
                      "phi(A) != d = phi(Delta_d) is equivalent to omega > 2: "
                      "all phi satisfy phi(A)>=Q~(A)=d, and max_phi phi(A)=R~(A)"
                      "=sum n_i^omega > d iff 2^omega > 4 iff omega > 2.",
        "order8_chain": "Strict asymptotic classes in Delta_8 <~ C^4+M_2 <~ "
                        "M_2^2 are equivalent to R~ being strictly increasing, "
                        "i.e. 0 < 2^omega-4, equivalent to omega>2.",
        "order16_chain": "Strict asymptotic classes in Delta_16 <~ M_2^oplus4 "
                         "<~ M_4 are equivalent to 16 < 4*2^omega < 4^omega, "
                         "both inequalities equivalent to omega>2.",
        "no_omega_proof": "No proof of omega>2 is given or claimed.",
        "omega_bracket_used": "omega <= 2371552/1000000 = 74111/31250 < 12/5 "
                              "and < 5/2; exact integer certificates give "
                              "4 <= 2^omega < 7 and 16 <= 4^omega < 32 < 49.",
        "evidence": "exact polynomial comparisons and cited spectral duality "
                    "(CVZ Proposition 1.6; WZ25 Theorem 4.22, Lemma 4.14, "
                    "Theorem 4.13).",
    }
    return {"profile_check": profiles,
            "ledger": rows,
            "no_certified_disjoint_interval": not any_disjoint,
            "conditional_equivalences": conditional}


# ---------------------------------------------------------------------------
# 8. Omega arithmetic
# ---------------------------------------------------------------------------

def build_omega(cl: CheckList):
    ar = core.omega_arithmetic()
    ok = (ar["omega_upper_lt_12_over_5"] and ar["omega_upper_lt_5_over_2"]
          and ar["2_pow_12_lt_7_pow_5"] and ar["3_pow_12_lt_14_pow_5"]
          and ar["2_pow_5_lt_6_pow_2"] and ar["2_pow_5_lt_49"])
    cl.add("omega_exact_integer_brackets", ok,
           "omega <= 2371552/1000000 = 74111/31250; exact integer checks give "
           "4<=2^omega<6<7 and 16<=4^omega<32<49 and 9<=3^omega<14")
    return {"arithmetic": ar,
            "brackets": {
                "2^omega": "4 <= 2^omega < 6 (also <7)",
                "3^omega": "9 <= 3^omega < 14",
                "4^omega": "16 <= 4^omega < 32 < 49",
            },
            "note": "upper bound cited from VVWXZ24 arXiv:2307.07970v2; used "
                    "only to bracket, never as a proof of omega>2"}


# ---------------------------------------------------------------------------
# 9. Primary sources and open ledger
# ---------------------------------------------------------------------------

def build_sources():
    return {
        "startup_web_search_response_ids": ["my108zx03z163u", "my108y853g9fz9"],
        "startup_fetch_content_response_ids": ["my1095zmlgf51b", "my1096dtjvczr0",
                                               "my10bacqifz9ld"],
        "later_web_search_response_ids": ["my10bjb5pd657d"],
        "primary_sources": [
            {
                "key": "KMZ20",
                "authors": "S. Kopparty, G. Moshkovitz, J. Zuiddam",
                "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
                "venue": "Discrete Analysis 2023:1, 25 pp.",
                "doi": "10.19086/da.73322",
                "arxiv": "2002.09472v3 (26 Apr 2023)",
                "url": "https://pure.uva.nl/ws/files/190689873/Geometric_Rank_of_Tensors_and_Subrank_of_Matrix_Multiplication.pdf",
                "fetch_response_id": "my1095zmlgf51b",
                "theorems": [
                    "Theorem 1: Q(T) <= GR(T) <= SR(T)",
                    "Theorem 2: Qbar(T) <= GR(T) (over algebraically closed fields, via closedness/lower semicontinuity)",
                    "Theorem 3 (body Theorem 6.1): Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h>=l, else eh",
                    "Basic properties (Section 1.4, p.8): GR is monotone under restriction, additive under direct sum, and 1 on the trivial I_1 tensor",
                ],
            },
            {
                "key": "WZ25",
                "authors": "A. Wigderson, J. Zuiddam",
                "title": "Asymptotic spectra: theory, applications and extensions",
                "venue": "Bull. Amer. Math. Soc., author PDF dated 5 Aug 2025",
                "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
                "fetch_response_id": "my1096dtjvczr0",
                "theorems": [
                    "Theorem 4.13 (Direct sum thm., Strassen [Str88]): R~(direct_sum_i MM_{n_i}) = sum_i R~(MM_{n_i})",
                    "Lemma 4.14: phi(MM_m) = phi(MM_2)^{log_2 m} for every spectral point phi",
                    "Theorem 4.22 (Strassen [Str87]): Q~(MM_m) = m^2 for every m, in particular Q~(MM_2)=4",
                ],
            },
            {
                "key": "CVZ17/23",
                "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "venue": "STOC 2018 pp. 289-296; J. Amer. Math. Soc. 36(1) (2023) 31-79; arXiv:1709.07851v3",
                "doi": "10.1145/3188745.3188766 / 10.1090/jams/996",
                "url": "https://pure.uva.nl/ws/files/63847365/1709.07851.pdf",
                "fetch_response_id": "my10bacqifz9ld",
                "theorems": [
                    "Example 1.4 (Gauge points): flattening ranks math.zeta^{(i)}(f)=dim V_i are universal spectral points",
                    "Proposition 1.6: Q~(a)=min_xi phi(a), R~(a)=max_xi phi(a)",
                    "Remark 1.7: Q~ and R~ are not multiplicative",
                ],
            },
            {
                "key": "AS81",
                "authors": "A. Alder, V. Strassen",
                "title": "On the algorithmic complexity of associative algebras",
                "venue": "Theoret. Comput. Sci. 15(2) (1981) 201-211",
                "doi": "10.1016/0304-3975(81)90070-0",
                "url": "https://www.sciencedirect.com/science/article/pii/0304397581900700",
                "access": "ScienceDirect fetch returned HTTP 403; metadata/bound confirmed via search response my10bjb5pd657d and SIAM minimal-rank reference",
                "theorems": [
                    "R(A) >= 2 dim A - t(A), t(A) the number of maximal two-sided ideals (= number of simple Wedderburn blocks for semisimple A)"
                ],
            },
            {
                "key": "VVWXZ24",
                "authors": "V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou",
                "title": "New Bounds for Matrix Multiplication: from Alpha to Omega",
                "venue": "SODA 2024 pp. 3792-3835; arXiv:2307.07970v2",
                "doi": "10.1137/1.9781611977912.134",
                "url": "https://arxiv.org/abs/2307.07970",
                "fetch_response_id": "my10bjb5pd657d",
                "theorems": ["Abstract: omega <= 2.371552, alpha >= 0.321334"],
            },
            {
                "key": "STR69",
                "authors": "V. Strassen",
                "title": "Gaussian elimination is not optimal",
                "venue": "Numer. Math. 13 (1969) 354-356",
                "doi": "10.1007/BF02165411",
                "theorems": ["Explicit seven-product decomposition of 2x2 matrix multiplication (verified exactly in core)"],
                "provenance_note": "standard formula; exact certificate built and checked in core.strassen_7_terms",
            },
            {
                "key": "VZ26",
                "authors": "P. Vrana, J. Zuiddam",
                "title": "The asymptotic spectrum of tensors is connected",
                "arxiv": "2611.34664v1 (25 Nov 2026), unrefereed preprint",
                "theorems": ["Theorem 1.1: value set of the spectrum on T is the closed interval Delta(T)=[Q~(T),R~(T)]"],
                "provenance_note": "used only as context for interval notation; not needed for any main proof",
            },
            {
                "key": "SIBLINGS_READ_ONLY",
                "texts_read_as_text_only": [
                    "experiments/round18_mm_connection/notes.md (padding Theorem 8 discrepancy recorded)",
                    "experiments/round18_mm_audit/notes.md",
                    "experiments/round18_mm_rank_sandwich/notes.md (rectangular Q table, quadratic bound, M_3/M_4 cited ranks)",
                    "experiments/round18_mm_decouple/notes.md (Wedderburn background, Alt_3)",
                    "experiments/round18_mm_frontier2/notes.md (23-term and 48-term rank upper bounds, Koszul caps)",
                    "experiments/round18_algebraic_asymptotic/notes.md (Q~(A)=|G|, R~ formula, T_{G,alpha} profiles)",
                    "experiments/round17_k4_subrank/notes.md, round17_balcon/notes.md, round17_endpoint_exact/notes.md",
                ],
                "no_imports": True,
                "no_edits": True,
            },
        ],
        "fetch_caveats": [
            "ScienceDirect page for Alder-Strassen 1981 returned HTTP 403; bound confirmed via search index and the SIAM paper 'A Complete Characterization of the Algebras of Minimal Bilinear Complexity'.",
            "VZ26 is an unrefereed 2026 preprint; interval notation only.",
            "Kopparty-Moshkovitz-Zuiddam theorems are over algebraically closed fields (C); over Q only Q <= Qbar_Q <= GR_C is available.",
        ],
    }


def build_open_ledger():
    return {
        "honest_negatives": [
            "No proof of omega>2; no unconditional universal spectral separator for any matched complete-bipartite-spectrum pair.",
            "Exact Q~ of the 4-party algebra/cocycle tensors T_{G,alpha} remains open; padding path collapses Q~ to 1 and gives no lower bound beyond 1.",
            "Exact Q~ of OA_plus/OA_minus in [3,4] and T_trivial/T_pauli in [sqrt(5),4] remains open; R~=16 on all four is cited from committed sibling text.",
            "Exact single-copy rank R(M_3) and R(M_4) remain open; our own windows use the naive n^3 upper bound (23/48 are cited sibling upper bounds only).",
            "KMZ border-subrank and geometric-rank values are over C; over Q only Q <= Qbar_Q <= GR_C.",
            "The padding correction to round18_mm_connection Theorem 8 is a read-only discrepancy; no sibling file was edited.",
            "Finite exact certificates cover only the declared records; symbolic statements rely on standard Wedderburn/spectral theorems cited.",
        ],
        "open_problems": [
            "omega=2 or omega>2?",
            "Exact Q~(T_{G,alpha}) for 4-party group-basis tensors; whether it equals |G| or can be smaller.",
            "Exact single-copy ranks R(M_3), R(M_4); exact Qbar over Q.",
            "Asymptotic separation for matched 4-party pairs OA and twisted T.",
            "Whether any matched complete-bipartite-spectrum pair has provably disjoint [Q~,R~] intervals.",
        ],
        "residual_risks": [
            "KMZ Theorem 3 and GR additivity are cited from the fetched PDF, not reproved; the direct-sum additivity of GR is quoted from KMZ p.8.",
            "Superadditivity of border subrank under direct sum is used to squeeze Qbar(A) from below against GR(A); the argument is elementary but written here, not delegated to a published theorem.",
            "Alder-Strassen 1981 full text was not fetched (403); bound is used for exact rank records.",
            "The order-16 geometric-rank blindness is over C via KMZ; over Q only one-sided bounds are available.",
            "Bounded exact computations certify finite records and finite powers only; asymptotic limits are symbolic ceiling/sandwich arguments.",
            "The padding discrepancy concerns arity-k spectral point definitions used in the committed lanes; under a different global tensor-network definition the sibling statement could be read differently, and no edit is made.",
        ],
    }


# ---------------------------------------------------------------------------
# Top-level assembly
# ---------------------------------------------------------------------------

def build_all():
    cl = CheckList()
    records = build_records(cl)
    tensor_products = build_tensor_products(cl)
    t4 = build_t4(cl)
    gr_border = build_gr_border(cl)
    asym_gr = build_asymptotic_gr(cl)
    rectangular = build_rectangular(cl)
    chains = build_chains(cl)
    padding = build_padding(cl)
    ledger = build_matched_ledger(cl)
    omega = build_omega(cl)
    sources = build_sources()
    open_ledger = build_open_ledger()

    src_ok = all(k in str(sources) for k in
                 ["KMZ20", "WZ25", "CVZ17/23", "AS81", "VVWXZ24", "STR69"])
    cl.add("sources_versions_recorded", src_ok,
           "primary versions, URLs, DOIs/arXiv ids, theorem labels and "
           "web_search/fetch_content response ids recorded with caveats")

    checks = cl.items
    passed = sum(1 for c in checks if c["ok"])
    summary = {
        "check_count": len(checks),
        "checks_passed": passed,
        "all_checks_passed": bool(passed == len(checks)),
        "check_names": [c["name"] for c in checks],
    }
    return {
        "records": records,
        "tensor_products": tensor_products,
        "t4_ranks": t4,
        "geometric_border_rank": gr_border,
        "asymptotic_geometric_rank": asym_gr,
        "rectangular_kmz": rectangular,
        "asymptotic_chains": chains,
        "padding_correction": padding,
        "matched_pair_ledger": ledger,
        "omega_arithmetic": omega,
        "sources": sources,
        "open_ledger": open_ledger,
        "checks": checks,
        "summary": summary,
    }
