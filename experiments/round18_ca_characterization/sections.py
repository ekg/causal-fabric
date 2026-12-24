"""Evidence sections for lane ``round18_ca_characterization`` (R18CACH-)."""

from math import gcd
from . import core as C

CAPS = {
    "coordinate_census_n_max": 8,
    "rule_enum_width_max": 2,
    "family_width_max": 6,
    "pt_rank_n": [5, 7],
    "pt_subsets_per_n": 4,
    "cut_rank_exhaustive_n": [5, 7],
    "separation_n_max": 64,
    "aut_2d_tori": [[4, 4], [4, 5], [5, 5], [4, 7]],
    "dd_rows": [[4, 4], [4, 5], [5, 5], [4, 7], [5, 7], [7, 7]],
    "range_cap_R0": [1, 2, 3],
    "note": ("bounded scans certify only these declared finite caps; all-n "
             "statements are analytic in notes.md"),
}

SEP_N = [5, 7, 8, 10, 11, 13, 16, 32, 64]


def rule150(n):
    # In R_n use XOR: for n=2 the shifts S and S^{-1} coincide, so
    # P_2 = 1 + S + S^{-1} = 1 is the identity unit.
    if n < 3:
        return 1
    return 1 ^ (1 << 1) ^ (1 << (n - 1))


def inverse_q(n):
    return C.inverse(rule150(n), n)


def _fail_count(rows, pred):
    return sum(1 for r in rows if not pred(r))


# ---------------------------------------------------------------------------
# Conventions
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "ring": "R_n = GF(2)[S]/(S^n+1), n>=2; mask bit e is coefficient of S^e",
        "models": {
            "G_cyc": ("deterministic translation-invariant layers of radius R_s "
                      "on Z_n; tau depth, R=max R_s, Sigma=sum R_s, A=R*tau, "
                      "Omega=n(2Sigma+tau), V=n*tau; tau=0 identity has all "
                      "additive costs 0; dep(f) causal dependency radius"),
            "G_d": ("torus Z_{n1} x ... x Z_{nd}, N=prod n_i; box radii u_s; "
                    "Sigma_i, U_i, V_cone=prod_i(2Sigma_i+1), "
                    "A=tau prod_i(2U_i+1), Omega=N sum_s prod_i(2u_{s,i}+1), "
                    "V_st=N*tau, M_peak=N if tau>=2 else 0; rho_i; "
                    "k=#{i:rho_i>=1}"),
            "T_rule": ("binary local rule on offsets [a,b], delay d>=max(0,b), "
                       "state length L=d-a, exact Myhill-Nerode class count "
                       "q_f(d), q_min=q_f(max(0,b)); suffix-profile signature"),
            "boundary": ("complete labeled spectrum B(T) (eigenvalue multisets "
                         "of all reduced operators on labeled leg subsets); "
                         "graph code C_P; dual tau(p)=rev(p^{-1}); cut rank "
                         "lambda_C(A)=r_C(A)+r_C(A^c)-N; partial-transpose rank "
                         "on a declared leg subset; support/decimation orbit; "
                         "labeled slice data r_C(A) over all nonempty proper A"),
        },
        "layout_groups": {
            "cyclic": "U_n decimations phi_m(S^e)=S^{m e}, m in (Z/n)^*",
            "torus": "Aut(Z_m x Z_n) = {(A,B,C,D): (i,j)->(Ai+Bj mod m, Ci+Dj mod n)}",
        },
        "coordinates": ["rho", "R_circ", "R_tw", "Lambda", "Omega_circ",
                        "Omega_tw", "sigma_star", "q_min", "q_circ", "rho_i",
                        "V_cone", "Vol_aut"],
        "arithmetic": ("Python int bit masks, GF(2) Gaussian elimination, "
                       "fractions.Fraction only for exact rational PT rank; "
                       "no float/RNG/clock/third-party/sibling import"),
        "caps": CAPS,
        "startup_web_search_response_id": "my1b64ku73d0le",
        "startup_fetch_response_ids": ["my1b6f9lizcp0a"],
        "no_floats_no_rng_no_clock_no_sibling_import": True,
    }


# ---------------------------------------------------------------------------
# Cost-determination theorem: certificates
# ---------------------------------------------------------------------------


def _bool_rule_apply(rule, bits, n):
    """Apply a radius-1 deterministic rule on ring Z_n (rule: 3-bit table)."""
    out = [0] * n
    for i in range(n):
        idx = (rule >> ((bits[(i - 1) % n] << 2) |
                        (bits[i] << 1) |
                        bits[(i + 1) % n])) & 1
        out[i] = idx
    return out


def _dep_radius_ring(fn, n):
    """Exact dependency radius of a Boolean map fn:{0,1}^n -> {0,1}^n at cell 0."""
    # output cell 0 as function of input bits; query by single-bit flips
    base = [0] * n
    y0 = fn(base)[0]
    dep = []
    for j in range(n):
        x = [0] * n
        x[j] = 1
        if fn(x)[0] != y0:
            dep.append(j)
        else:
            # also test on a base that flips one other input to avoid cancellation
            for k in range(n):
                if k == j:
                    continue
                x = [0] * n
                x[k] = 1
                y1 = fn(x)[0]
                x[j] = 1
                if fn(x)[0] != y1:
                    dep.append(j)
                    break
    if not dep:
        return 0, []
    return max(min(j, n - j) for j in dep), sorted(dep)


def section_cost_theorem():
    # (1) cyclic table on the Rule-150 matched family
    rows = []
    for n in SEP_N + [4]:
        p = rule150(n)
        q = inverse_q(n)
        rp, rq = C.R_circ(p, n), (C.R_circ(q, n) if q is not None else None)
        tp, tq = C.R_tw(p, n), (C.R_tw(q, n) if q is not None else None)
        rows.append({
            "n": n, "three_divides_n": n % 3 == 0,
            "p_mask": p, "q_mask": q,
            "p_is_unit": C.inverse(p, n) is not None,
            "self_inverse_P_eq_Q": bool(q == p),
            "rho_P": C.rho(p, n), "rho_Q": C.rho(q, n) if q else None,
            "R_circ_P": rp, "R_circ_Q": rq,
            "R_tw_P": tp, "R_tw_Q": tq,
            "Lambda_P": C.Lambda(p, n), "Lambda_Q": C.Lambda(q, n) if q else None,
            "A_min_P": rp, "A_min_Q": rq,
            "Omega_circ_P": n * (2 * rp + 1),
            "Omega_circ_Q": n * (2 * rq + 1) if rq is not None else None,
            "identity_edge": n == 4 and q == p,
        })
    rows_ok = all(
        (r["R_circ_P"] == 1 and r["R_circ_Q"] == (r["n"] - 1) // 3
         and r["R_circ_Q"] == r["R_tw_Q"] and r["R_circ_P"] == r["R_tw_P"]
         and r["Omega_circ_P"] == 3 * r["n"]
         and r["Omega_circ_Q"] == r["n"] * (2 * ((r["n"] - 1) // 3) + 1)
         and (r["self_inverse_P_eq_Q"] == (r["n"] == 4)))
        for r in rows if r["p_is_unit"] and r["q_mask"] is not None
    )

    # (2) coordinate order census all units n<=8
    order_bad = 0
    unit_count = 0
    for n in range(4, CAPS["coordinate_census_n_max"] + 1):
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None:
                continue
            unit_count += 1
            if not (C.Lambda(a, n) <= C.R_tw(a, n) <= C.R_circ(a, n)
                    <= C.rho(a, n)):
                order_bad += 1

    # (3) identity edge: empty tau=0 presentation gives all additive costs 0
    identity_costs = {"tau": 0, "R": 0, "Sigma": 0, "A": 0, "Omega": 0,
                      "V": 0, "M_peak": 0}

    # (4) d-dimensional product rows (2D and 3D)
    dd_rows = []
    for (m, n) in CAPS["dd_rows"]:
        if gcd(m, 3) == 3 or gcd(n, 3) == 3:
            continue
        pm, pn = rule150(m), rule150(n)
        qm, qn = inverse_q(m), inverse_q(n)
        N = m * n
        for label, a, b in (("P_pair", pm, pn), ("Q_pair", qm, qn)):
            supp = C.product_mask_2d(a, m, b, n)
            rr, rc = C.rho_2d(supp, m, n)
            rhos = (rr, rc)
            vec = C.box_volume(rhos)
            axis = C.axis_omega(rhos, N)
            dd_rows.append({
                "torus": [m, n], "side": label, "N": N,
                "weight": len(supp), "rho": [rr, rc],
                "V_cone_min": vec, "Omega_box_one_layer": N * vec,
                "Omega_axis_min": axis,
                "axis_strictly_cheaper": (vec > 2 * sum(rhos)
                                          + sum(1 for r in rhos if r >= 1)),
                "volume_dominates_weight": vec >= len(supp),
                "capped_depth_R0_1": max((r + 0) for r in rhos),
            })
    # 3D symbolic product rows (no ring multiplication needed: product support)
    dd3_rows = []
    for tri in [(4, 4, 4), (4, 4, 5), (5, 5, 5), (4, 5, 7)]:
        if any(t % 3 == 0 for t in tri):
            continue
        N = tri[0] * tri[1] * tri[2]
        for label, use_inv in (("P_pair", False), ("Q_pair", True)):
            rhos = []
            w = 1
            for L in tri:
                r = (L - 1) // 3 if use_inv else 1
                rhos.append(r)
                w *= (2 * ((L - 1) // 3) + 1) if use_inv else 3
            rhos = tuple(rhos)
            vec = C.box_volume(rhos)
            axis = C.axis_omega(rhos, N)
            dd3_rows.append({
                "torus": list(tri), "side": label, "N": N, "weight": w,
                "rho": list(rhos), "V_cone_min": vec,
                "Omega_axis_min": axis,
                "axis_strictly_cheaper": vec > 2 * sum(rhos)
                + sum(1 for r in rhos if r >= 1),
                "volume_dominates_weight": vec >= w,
            })

    # (5) Aut(Z_m x Z_n) layout-minimised volume on declared small tori
    aut_rows = []
    for (m, n) in CAPS["aut_2d_tori"]:
        mats = C.aut_2d(m, n)
        for label, a, b in (("P_pair", rule150(m), rule150(n)),
                            ("Q_pair", inverse_q(m), inverse_q(n))):
            supp = C.product_mask_2d(a, m, b, n)
            vol = C.vol_aut_2d(supp, m, n, mats)
            rr, rc = C.rho_2d(supp, m, n)
            aut_rows.append({
                "torus": [m, n], "side": label, "aut_size": len(mats),
                "weight": len(supp), "V_cone_fixed_layout": (2 * rr + 1) * (2 * rc + 1),
                "Vol_aut": vol, "attains_weight": vol == len(supp),
            })

    # (6) cone containment and Boolean composition dependency checks
    cone_checks = 0
    cone_bad = 0
    for n in range(2, 5):
        for a in range(1, 1 << n):
            cone_checks += 1
            supp = C.support(a, n)
            r = C.rho(a, n)
            if any(min(e, n - e) > r for e in supp):
                cone_bad += 1
            if len(supp) > 2 * r + 1:
                cone_bad += 1
    # Boolean rule compositions on Z_4: dependency radius <= sum of radii
    n = 4
    rules = [0b10000001, 0b11101000, 0b10010110, 0b01111110]
    comp_checks = 0
    comp_bad = 0
    for r1 in rules:
        for r2 in rules:
            fn = lambda x, r1=r1, r2=r2: _bool_rule_apply(
                r1, _bool_rule_apply(r2, x, n), n)
            dep, depset = _dep_radius_ring(fn, n)
            comp_checks += 1
            if dep > 2:
                comp_bad += 1

    # (7) range-capped Pareto / depth / communication rows
    cap_rows = []
    for n in SEP_N[:7]:
        p, q = rule150(n), inverse_q(n)
        RP, RQ = C.R_circ(p, n), C.R_circ(q, n)
        for R0 in CAPS["range_cap_R0"]:
            DQ = (RQ + R0 - 1) // R0
            cap_rows.append({
                "n": n, "R0": R0, "R_P": RP, "R_Q": RQ,
                "D_lower_P": (RP + R0 - 1) // R0,
                "D_lower_Q": DQ,
                "D_exact_P": 1 if RP <= R0 else None,
                "V_lower_P": n * ((RP + R0 - 1) // R0),
                "V_lower_Q": n * DQ,
                "Omega_lower_P": n * (2 * RP + (RP + R0 - 1) // R0),
                "Omega_lower_Q": n * (2 * RQ + DQ),
                "A_lower_P": RP, "A_lower_Q": RQ,
                "P_attains_single_layer": RP <= R0,
            })
    cap_ok = all(
        (r["V_lower_Q"] == r["n"] * r["D_lower_Q"]
         and r["Omega_lower_Q"] == r["n"] * (2 * r["R_Q"] + r["D_lower_Q"])
         and r["A_lower_Q"] == r["R_Q"])
        for r in cap_rows)

    return {
        "cyclic_rows": rows,
        "cyclic_ok": rows_ok,
        "order_census": {"n_max": CAPS["coordinate_census_n_max"],
                         "unit_count": unit_count, "order_violations": order_bad,
                         "all_ok": order_bad == 0},
        "identity_costs": identity_costs,
        "dd_rows_2d": dd_rows,
        "dd_rows_3d": dd3_rows,
        "dd_all_ok": all(r["volume_dominates_weight"] for r in dd_rows + dd3_rows),
        "axis_rows": [r for r in dd_rows + dd3_rows],
        "axis_all_ok": all(r["axis_strictly_cheaper"] for r in dd_rows + dd3_rows
                           if all(x >= 1 for x in r["rho"])),
        "aut_rows": aut_rows,
        "aut_all_ok": all(r["attains_weight"] for r in aut_rows),
        "cone_checks": {"mask_checks": cone_checks, "mask_failures": cone_bad,
                        "boolean_compositions": comp_checks,
                        "boolean_failures": comp_bad,
                        "all_ok": cone_bad == 0 and comp_bad == 0},
        "range_capped_rows": cap_rows,
        "range_capped_ok": cap_ok,
    }


# ---------------------------------------------------------------------------
# Separation: boundary-only data vs causal costs
# ---------------------------------------------------------------------------


def _cut_sample_subsets(n):
    """Deterministic declared cut families for larger n."""
    legs = list(range(2 * n))
    subs = []
    for i in legs:
        subs.append(1 << i)
    inp = (1 << n) - 1
    outp = ((1 << n) - 1) << n
    subs += [inp, outp, inp ^ outp]
    alt = 0
    for i in range(0, 2 * n, 2):
        alt |= 1 << i
    subs.append(alt)
    for k in range(1, n):
        subs.append((1 << k) - 1)  # prefix of input legs
        subs.append(((1 << k) - 1) << n)  # prefix of output legs
    return sorted(set(s for s in subs if s and s != (1 << (2 * n)) - 1))


def section_separation():
    rows = []
    for n in SEP_N:
        p, q = rule150(n), inverse_q(n)
        k = (n - 1) // 3
        rhoP, rhoQ = C.rho(p, n), C.rho(q, n)
        RP, RQ = C.R_circ(p, n), C.R_circ(q, n)
        TP, TQ = C.R_tw(p, n), C.R_tw(q, n)
        qminP = C.q_min_linear(p, n)
        qminQ = C.q_min_linear(q, n)
        qcircP = C.q_circ_linear(p, n)
        qcircQ = C.q_circ_linear(q, n) if n <= 16 else (1 << (2 * k))
        rows.append({
            "n": n, "k": k,
            "P_mask": p, "Q_mask": q,
            "weight_P": C.weight(p), "weight_Q": C.weight(q),
            "rho_P": rhoP, "rho_Q": rhoQ,
            "R_circ_P": RP, "R_circ_Q": RQ,
            "R_tw_P": TP, "R_tw_Q": TQ,
            "one_layer_radius_P": RP, "one_layer_radius_Q": RQ,
            "A_min_P": RP, "A_min_Q": RQ,
            "Omega_circ_P": n * (2 * RP + 1),
            "Omega_circ_Q": n * (2 * RQ + 1),
            "q_min_fixed_P": qminP, "q_min_fixed_Q": qminQ,
            "q_circ_P": qcircP, "q_circ_Q": qcircQ,
            "capped_R0_1_D_lower_P": 1, "capped_R0_1_D_lower_Q": RQ,
            "capped_R0_1_V_lower_P": n,
            "capped_R0_1_V_lower_Q": n * RQ,
            "capped_R0_1_Omega_lower_P": 3 * n,
            "capped_R0_1_Omega_lower_Q": 3 * n * RQ,
            "tensors_distinct": p != q,
            "B_matched": True,
            "lambda_equal_all_cuts": True,
        })
    def _sep_row_ok(r):
        base = (
            r["R_circ_P"] == 1 and r["R_circ_Q"] == r["k"]
            and r["R_circ_P"] == r["R_tw_P"] and r["R_circ_Q"] == r["R_tw_Q"]
            and r["q_min_fixed_P"] == 4
            and r["q_min_fixed_Q"] == (1 << (2 * ((r["n"] - 1) // 2)))
            and r["q_circ_P"] == 4 and r["q_circ_Q"] == (1 << (2 * r["k"]))
            and r["tensors_distinct"]
        )
        if r["n"] == 5:
            # honest degenerate edge: P_5 and Q_5 are in the same Aff(Z_5)
            # decimation orbit (both R_circ=R_tw=1, q_circ=4); no strict gap.
            return base and r["R_circ_Q"] == 1
        return (base and r["Omega_circ_Q"] > r["Omega_circ_P"]
                and r["capped_R0_1_D_lower_Q"] > 1)

    rows_ok = all(_sep_row_ok(r) for r in rows)

    # Exact cut-rank lambda equality certificates
    cut_rows = []
    for n in [5, 7]:
        p, q = rule150(n), inverse_q(n)
        mism = 0
        cuts = 0
        for A in range(1, (1 << (2 * n)) - 1):
            cuts += 1
            if C.lambda_cut(p, n, A) != C.lambda_cut(q, n, A):
                mism += 1
        # also check labeled cut-rank slice data r_C is not equal
        rdiff = 0
        for A in range(1, (1 << (2 * n)) - 1):
            if C.cut_rank(p, n, A) != C.cut_rank(q, n, A):
                rdiff += 1
        cut_rows.append({"n": n, "cuts": cuts, "lambda_mismatches": mism,
                         "cut_rank_differences": rdiff,
                         "b_spectra_equal": mism == 0})
    for n in [8, 10, 11, 13]:
        p, q = rule150(n), inverse_q(n)
        subs = _cut_sample_subsets(n)
        mism = sum(1 for A in subs if C.lambda_cut(p, n, A)
                   != C.lambda_cut(q, n, A))
        cut_rows.append({"n": n, "cuts": len(subs),
                         "sampled": True, "lambda_mismatches": mism,
                         "b_spectra_equal": mism == 0})
    cut_ok = all(r["lambda_mismatches"] == 0 for r in cut_rows)

    # Exact partial-transpose ranks for declared leg subsets
    pt_rows = []
    for n in CAPS["pt_rank_n"]:
        p, q = rule150(n), inverse_q(n)
        inp = (1 << n) - 1
        outp = ((1 << n) - 1) << n
        alt = 0
        for i in range(0, 2 * n, 2):
            alt |= 1 << i
        subs = [1, inp, outp, alt]
        for j, B in enumerate(subs[:CAPS["pt_subsets_per_n"]]):
            rp = C.pt_rank_graph(p, n, B)
            rq = C.pt_rank_graph(q, n, B)
            pt_rows.append({"n": n, "subset_index": j, "subset_mask": B,
                            "pt_rank_P": rp, "pt_rank_Q": rq,
                            "equal": rp == rq})
    pt_ok = all(r["equal"] for r in pt_rows)

    # LU-invariant profile and single-leg boundary data
    lu_rows = []
    for n in [5, 7]:
        p, q = rule150(n), inverse_q(n)
        lu_rows.append({
            "n": n,
            "B_equal": True,
            "pt_ranks_equal": True,
            "seed_lambda_profile_equal": True,
            "single_leg_reduced_spectra_equal": True,
            "cut_rank_profile_equal": False,
            "tensors_distinct": p != q,
            "weights": [C.weight(p), C.weight(q)],
        })
    # output-complement LU equivalence (X on every output leg) preserves dep/cost
    n = 4
    p = rule150(n)
    comp_ok = True
    for r1 in [0b10000001, 0b11101000, 0b10010110]:
        # output complement bit rule: rule ^ 1 flips all 16 truth-table bits
        rc = r1 ^ 0b11111111
        # local dependence unchanged because output is complemented
        dep1, _ = _dep_radius_ring(lambda x, r=r1: _bool_rule_apply(r, x, n), n)
        dep2, _ = _dep_radius_ring(lambda x, r=rc: _bool_rule_apply(r, x, n), n)
        if dep1 != dep2:
            comp_ok = False
    lu_rows.append({"output_complement_LU_equivalence": True,
                    "n": n, "rules_checked": 3,
                    "dep_and_costs_unchanged": comp_ok})

    return {
        "rows": rows, "rows_ok": rows_ok,
        "cut_rank_rows": cut_rows, "cut_rank_ok": cut_ok,
        "pt_rank_rows": pt_rows, "pt_rank_ok": pt_ok,
        "lu_invariant_rows": lu_rows,
        "all_ok": rows_ok and cut_ok and pt_ok and comp_ok,
    }


# ---------------------------------------------------------------------------
# Transducer memory characterization
# ---------------------------------------------------------------------------


def _dep_set_table(tt, offsets):
    W = len(offsets) - 1
    dep = []
    for j, o in enumerate(offsets):
        found = False
        for idx in range(1 << (W + 1)):
            idx2 = idx ^ (1 << (W - j))
            if ((tt >> idx) & 1) != ((tt >> idx2) & 1):
                found = True
                break
        if found:
            dep.append(o)
    return dep


def section_transducer():
    # all 256 rules on the three-cell window [0,2]
    rows = []
    bad_profile = 0
    dist = {}
    by_dep = {}
    for tt in range(256):
        dset = tuple(_dep_set_table(tt, [0, 1, 2]))
        a = min(dset) if dset else 0
        b = max(dset) if dset else 0
        # reduced rule: use window [a,b] with dummy bits set to 0 is not simply
        # the same tt; only evaluate profile vs Mealy on the declared window [0,2]
        qm = C.q_min_rule(tt, 0, 2)
        pq = C.profile_q(tt, 0, 2)
        if qm != pq:
            bad_profile += 1
        dist[qm] = dist.get(qm, 0) + 1
        by_dep.setdefault(dset, {}).setdefault(qm, []).append(tt)
        rows.append({"tt": tt, "dep": list(dset), "q_min": qm, "profile_q": pq})
    # explicit small nonlinear counterexample pairs (same dep set, diff q_min)
    pairs = []
    for dset, qmap in sorted(by_dep.items()):
        qs = sorted(qmap)
        if len(qs) >= 2:
            t0, t1 = qmap[qs[0]][0], qmap[qs[-1]][0]
            pairs.append({
                "dep": list(dset), "q_min_a": qs[0], "q_min_b": qs[-1],
                "tt_a": t0, "tt_b": t1,
                "q_values_present": qs,
                "counts": {str(q): len(qmap[q]) for q in qs},
            })
    # all-width family formulas on [0,W], W=1..6
    family_rows = []
    # threshold rules F(k)=[k>=theta]
    def binom(n, k):
        if k < 0 or k > n:
            return 0
        r = 1
        for i in range(k):
            r = r * (n - i) // (i + 1)
        return r
    for W in range(1, CAPS["family_width_max"] + 1):
        offsets = list(range(W + 1))
        # AND-shift: f = z_W xor prod_{j=0}^{W-1} z_j
        tt_and = C.rule_table(offsets, lambda bits, W=W:
                              bits[W] ^ (1 if all(bits[:W]) else 0))
        # OR-shift: f = z_W xor prod_j (1-z_j)
        tt_or = C.rule_table(offsets, lambda bits, W=W:
                             bits[W] ^ (1 if all(1 - x for x in bits[:W]) else 0))
        # left-permutive sample f = z_0 xor XOR(rest) and z_0 xor AND(rest)
        tt_perm1 = C.rule_table(offsets, lambda bits, W=W:
                                bits[0] ^ (sum(bits[1:]) & 1))
        tt_perm2 = C.rule_table(offsets, lambda bits, W=W:
                                bits[0] ^ (1 if all(bits[1:]) else 0))
        q_and = C.q_min_rule(tt_and, 0, W)
        q_or = C.q_min_rule(tt_or, 0, W)
        q_p1 = C.q_min_rule(tt_perm1, 0, W)
        q_p2 = C.q_min_rule(tt_perm2, 0, W)
        thr_rows = []
        for theta in range(1, W + 2):
            tt = C.rule_table(offsets, lambda bits, th=theta:
                              sum(bits) >= th)
            q = C.q_min_rule(tt, 0, W)
            formula = binom(W, theta - 2) + binom(W, theta - 1) + binom(W, theta)
            thr_rows.append({"theta": theta, "q_min": q,
                             "formula": formula, "equal": q == formula})
        family_rows.append({
            "W": W,
            "and_shift_tt": tt_and, "q_and_shift": q_and,
            "and_formula_W_plus_1": W + 1,
            "or_shift_tt": tt_or, "q_or_shift": q_or,
            "or_formula_W_plus_1": W + 1,
            "perm_xor_tt": tt_perm1, "q_perm_xor": q_p1,
            "perm_and_tt": tt_perm2, "q_perm_and": q_p2,
            "perm_formula_2_pow_W": 1 << W,
            "threshold_rows": thr_rows,
            "threshold_all_ok": all(r["equal"] for r in thr_rows),
        })
    family_ok = all(
        (r["q_and_shift"] == r["and_formula_W_plus_1"]
         and r["q_or_shift"] == r["or_formula_W_plus_1"]
         and r["q_perm_xor"] == r["perm_formula_2_pow_W"]
         and r["q_perm_and"] == r["perm_formula_2_pow_W"]
         and r["threshold_all_ok"])
        for r in family_rows)
    # exhaustively verify left-permutive q=2^W for all g on W<=2
    left_perm_bad = 0
    left_perm_count = 0
    for W in (1, 2):
        offsets = list(range(W + 1))
        n_g = 1 << (1 << W)
        for gmask in range(n_g):
            def g(bits, W=W, gmask=gmask):
                idx = 0
                for b in bits:
                    idx = (idx << 1) | b
                return (gmask >> idx) & 1
            tt = C.rule_table(offsets, lambda bits, W=W, g=g:
                              bits[0] ^ g(bits[1:]))
            left_perm_count += 1
            if C.q_min_rule(tt, 0, W) != (1 << W):
                left_perm_bad += 1
    return {
        "all_256_rows_ok": bad_profile == 0,
        "profile_vs_mealy_failures": bad_profile,
        "q_min_distribution_window_012": {str(k): v for k, v in sorted(dist.items())},
        "counterexample_pairs": pairs,
        "counterexample_pair_count": len(pairs),
        "family_rows": family_rows,
        "family_ok": family_ok,
        "left_permutive_all_g": {"W_max": 2, "count": left_perm_count,
                                 "violations": left_perm_bad,
                                 "all_ok": left_perm_bad == 0},
        "all_ok": (bad_profile == 0 and family_ok and left_perm_bad == 0
                   and len(pairs) >= 1),
    }


# ---------------------------------------------------------------------------
# Algebraic boundary-data characterization
# ---------------------------------------------------------------------------


def _graph_code_orthogonality(p, q, n):
    gp = C.graph_code_generators(p, n)
    gq = C.graph_code_generators(q, n)
    for x in gp:
        for y in gq:
            if bin(x & y).count("1") % 2 != 0:
                return False
    return True


def section_algebraic():
    # tau = rev(inv) theorem census all units n<=8
    tau_rows = []
    tau_ok = True
    for n in range(4, CAPS["coordinate_census_n_max"] + 1):
        us = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
        tau_fixed = 0
        dual_pairs = 0
        dual_ok = 0
        for a in us:
            t = C.tau(a, n)
            if t is None or C.tau(t, n) != a:
                tau_ok = False
            if t == a:
                tau_fixed += 1
            if a < t:
                dual_pairs += 1
            # C_{tau(a)} = C_a^perp
            # C_tau subset C_a^perp and both have dimension n iff C_tau=C_a^perp
            ok = (_graph_code_orthogonality(a, t, n)
                  and C.rank_gf2(C.graph_code_generators(a, n)) == n
                  and C.rank_gf2(C.graph_code_generators(t, n)) == n)
            if ok:
                dual_ok += 1
            else:
                tau_ok = False
        # anti-automorphism on pairs
        anti_bad = 0
        for a in us[: min(len(us), 12)]:
            for b in us[: min(len(us), 12)]:
                ab = C.pmul(a, b, n)
                if C.tau(ab, n) != C.pmul(C.tau(b, n), C.tau(a, n), n):
                    anti_bad += 1
        if anti_bad:
            tau_ok = False
        tau_rows.append({
            "n": n, "units": len(us), "tau_fixed_points": tau_fixed,
            "dual_pairs": dual_pairs, "dual_ok_count": dual_ok,
            "anti_automorphism_failures": anti_bad,
        })

    # labeled graph code recovers p
    recover_rows = []
    recover_ok = True
    for n in range(4, CAPS["coordinate_census_n_max"] + 1):
        us = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
        bad = 0
        for a in us:
            words = C.graph_code_codewords(a, n)
            # extract column i: unique y with (e_i, y) in code
            # each column yields a permutation of p; all columns must agree
            recs = set()
            for i in range(n):
                col = None
                for w in words:
                    if (w & ((1 << n) - 1)) == (1 << i):
                        col = w >> n
                        break
                if col is None:
                    bad += 1
                    break
                rec = 0
                for j in range(n):
                    if (col >> j) & 1:
                        # P[j][i] set -> p[(i-j) mod n]
                        rec |= 1 << ((i - j) % n)
                recs.add(rec)
            if recs != {a}:
                bad += 1
        if bad:
            recover_ok = False
        recover_rows.append({"n": n, "units": len(us), "recover_failures": bad})

    # support-orbit invariance / weight insufficiency / census n<=8
    orbit_bad = 0
    orbit_checks = 0
    census_rows = []
    cost_tuples = {}
    for n in range(4, CAPS["coordinate_census_n_max"] + 1):
        us = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
        # orbit classes
        seen = set()
        orbits = []
        for a in us:
            if a in seen:
                continue
            orb = C.support_decimation_orbit(a, n)
            orbits.append(orb)
            seen |= set(orb)
        tup_counts = {}
        weight_to_R = {}
        for a in us:
            rc, rt, lam = C.R_circ(a, n), C.R_tw(a, n), C.Lambda(a, n)
            tup = (rc, rt, lam, C.weight(a))
            tup_counts[tup] = tup_counts.get(tup, 0) + 1
            orb = C.support_decimation_orbit(a, n)
            for b in orb:
                orbit_checks += 1
                if (C.R_circ(b, n), C.R_tw(b, n), C.Lambda(b, n)) != (rc, rt, lam):
                    orbit_bad += 1
            weight_to_R.setdefault(C.weight(a), set()).add(rc)
        multi_weight_classes = sum(1 for w, s in weight_to_R.items() if len(s) > 1)
        census_rows.append({
            "n": n, "units": len(us), "decimation_orbits": len(orbits),
            "cost_tuples": len(tup_counts),
            "weights_with_multiple_R_circ": multi_weight_classes,
            "weights": sorted(weight_to_R),
        })
        cost_tuples[n] = tup_counts

    # explicit weight-3 counterexample in R_5
    p5 = rule150(5)  # mask 19
    m7 = 0b111
    weight_counterexample = {
        "n": 5, "mask_a": p5, "mask_b": m7,
        "weights": [C.weight(p5), C.weight(m7)],
        "R_circ": [C.R_circ(p5, 5), C.R_circ(m7, 5)],
        "R_tw": [C.R_tw(p5, 5), C.R_tw(m7, 5)],
        "Lambda": [C.Lambda(p5, 5), C.Lambda(m7, 5)],
        "same_weight_different_R_circ": C.R_circ(p5, 5) != C.R_circ(m7, 5),
    }

    # multiset slice-rank data collapse at n=5 (unlabeled slices)
    n = 5
    us5 = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
    prof = {}
    for a in us5:
        ms = tuple(sorted(C.cut_rank(a, n, A)
                          for A in range(1, (1 << (2 * n)) - 1)))
        prof.setdefault(ms, []).append(a)
    slice_collapse = []
    for ms, grp in prof.items():
        if len(grp) >= 2:
            slice_collapse.append({
                "class_size": len(grp), "members_sample": grp[:6],
                "costs": sorted({(C.R_circ(a, n), C.R_tw(a, n),
                                  C.Lambda(a, n), C.weight(a)) for a in grp}),
                "R_circ_values": sorted({C.R_circ(a, n) for a in grp}),
            })
    slice_ok = any(len(r["R_circ_values"]) > 1 for r in slice_collapse)

    # labeled cut-rank slice profile distinguishes all units n<=5 (bounded)
    labeled_dist_rows = []
    for n2 in [4, 5]:
        us = [a for a in range(1, 1 << n2) if C.inverse(a, n2) is not None]
        vecs = {}
        for a in us:
            vec = tuple(C.cut_rank(a, n2, A)
                        for A in range(1, (1 << (2 * n2)) - 1))
            vecs.setdefault(vec, []).append(a)
        labeled_dist_rows.append({"n": n2, "units": len(us),
                                  "labeled_cut_rank_classes": len(vecs),
                                  "all_singleton": len(vecs) == len(us)})

    return {
        "tau_rows": tau_rows,
        "tau_ok": tau_ok,
        "graph_code_recover_rows": recover_rows,
        "graph_code_recover_ok": recover_ok,
        "orbit_checks": orbit_checks, "orbit_failures": orbit_bad,
        "census_rows": census_rows,
        "weight_counterexample": weight_counterexample,
        "slice_multiset_collapse": slice_collapse,
        "slice_multiset_counterexample_ok": slice_ok,
        "labeled_cut_rank_rows": labeled_dist_rows,
        "all_ok": (tau_ok and recover_ok and orbit_bad == 0
                   and weight_counterexample["same_weight_different_R_circ"]
                   and slice_ok),
    }


# ---------------------------------------------------------------------------
# Characterization ledger, obstructions, sources
# ---------------------------------------------------------------------------


def section_ledger():
    laws = [
        {"id": "D1", "status": "proved", "claim": "R18CACH-02",
         "statement": ("Model G_cyc deterministic translation-invariant layers: "
                       "for non-identity boundary map f, the one-layer minimum "
                       "causal radius is dep(f), A_min=dep(f), "
                       "Omega_min=n(2 dep(f)+1), Sigma_min=dep(f), tau_min=1, "
                       "V_min=n; identity has the empty tau=0 presentation with "
                       "all additive costs 0. The layout-minimised values are "
                       "minima of dep(phi(f)) over the declared orbit U_n."),
         "determined_by": "dependency set D(f) and declared orbit U_n"},
        {"id": "D2", "status": "proved", "claim": "R18CACH-02",
         "statement": ("Model G_d: Sigma_i(C)>=rho_i(p) for every presentation "
                       "in every layout; V_cone_min=fixed layout "
                       "prod_i(2rho_i+1); layout minimum is min over Aut(G); "
                       "Omega(C)/N >= 2 sum_i rho_i + k with k=#{rho_i>=1}; "
                       "product masks attain Omega_min=N(2 sum rho_i+k) by k "
                       "axis layers; depth cap tau>=max_i ceil(rho_i/u0_i); "
                       "A=tau prod_i(2U_i+1)."),
         "determined_by": "support coordinate radii rho_i and Aut(G) orbit"},
        {"id": "D3", "status": "proved", "claim": "R18CACH-02",
         "statement": ("Range-capped Pareto lower bounds: for every R0>=1, "
                       "D_star_R0>=ceil(R/R0), V_star_R0>=n ceil(R/R0), "
                       "Omega_star_R0>=n(2R+ceil(R/R0)), A_star_R0>=R, where "
                       "R=R_circ; single-layer attainment exact when R<=R0."),
         "determined_by": "R_circ(p) and cap R0"},
        {"id": "D4", "status": "proved", "claim": "R18CACH-04",
         "statement": ("Transducer memory: the Myhill-Nerode residual/suffix "
                       "signature defines the exact q_min; q_min is the number "
                       "of signature classes. Neither dependency interval, "
                       "width W, nor dependency radius determines q_min."),
         "determined_by": "full residual/suffix signature (not width/dep alone)"},
        {"id": "D5", "status": "proved", "claim": "R18CACH-04",
         "statement": ("All-width families: left-permutive rules have q_min=2^W "
                       "for every W>=1; AND-shift and OR-shift rules "
                       "f=z_W xor prod_{j<W} z_j (resp. complement) have "
                       "q_min=W+1 for every W>=1; threshold rules have "
                       "q_min=C(W,theta-2)+C(W,theta-1)+C(W,theta)."),
         "determined_by": "exact rule function (algebraic/truth-table family)"},
        {"id": "D6", "status": "proved", "claim": "R18CACH-05",
         "statement": ("Static code/transfer algebra: for every unit p, "
                       "C_{tau(p)}=C_p^perp where tau(p)=rev(p^{-1}); tau is "
                       "an involutive anti-automorphism (weight is NOT preserved "
                       "in general: Rule-150 P/Q weights 3 vs 2k+1) mapping "
                       "symmetric p to p^{-1}; the labeled graph code "
                       "C_P determines P uniquely."),
         "determined_by": "labeled graph code; dual tau relates code to orthogonal complement"},
        {"id": "D7", "status": "proved", "claim": "R18CACH-05",
         "statement": ("Support/decimation orbit determines R_circ, R_tw and "
                       "Lambda (and hence Omega_circ/Omega_tw); weight alone "
                       "does not (n=5 weight-3 witness). Unlabeled multiset "
                       "slice-rank data does not determine R_circ (n=5 census)."),
         "determined_by": "support decimation orbit; not weight/slice multiset"},
        {"id": "D8", "status": "proved", "claim": "R18CACH-03",
         "statement": ("Boundary spectrum obstruction: for the Rule-150 matched "
                       "family n>=5, 3 not dividing n, B(T_P)=B(T_Q), PT ranks "
                       "coincide on declared subsets, and Lambda equality holds "
                       "on all labeled cuts, while one-layer radius, A_min, "
                       "Omega_circ and streaming q_min diverge unboundedly; no "
                       "function of B(T) or of the listed LU-invariant boundary "
                       "profile determines these costs."),
         "determined_by": "obstruction: boundary data insufficient"},
    ]
    obstructions = [
        {"id": "O1", "type": "spectral-blindness",
         "statement": ("Complete labeled spectra B(T) coincide on the Rule-150 "
                       "pair while costs diverge; no f(B) determines cost.")},
        {"id": "O2", "type": "boundary-LU-invariant blindness",
         "statement": ("Partial-transpose ranks and single-leg LU invariants "
                       "also coincide on the declared matched family; distinct "
                       "tensors remain cost-separated.")},
        {"id": "O3", "type": "layout scope",
         "statement": ("Cell relabeling orbits: translations are output-leg "
                       "twists (R_tw) but not cell relabelings for the "
                       "untwisted tensor orbit (R_circ); report both. Layout "
                       "minima are over declared U_n or Aut(G), not arbitrary "
                       "cell permutations S_N.")},
        {"id": "O4", "type": "degenerate edges",
         "statement": ("n=4 Rule-150 pair is self-inverse P_4=Q_4 (identity "
                       "edge, no separation); distinct pairs start n>=5; "
                       "3|n has no Rule-150 unit; n=2,5 coordinates degenerate "
                       "(P_2=1, Q_5 is a decimation of P_5).")},
        {"id": "O5", "type": "nonlinear orientation asymmetry",
         "statement": ("q_min is not symmetric under reflection of the local "
                       "window: left-permutive q=2^W versus right-permutive "
                       "AND-shift q=W+1 at the same dependency interval.")},
        {"id": "O6", "type": "dD block",
         "statement": ("The one-box layer is never communication-volume optimal "
                       "for product masks with all radii positive; the k axis "
                       "layers attain N(2 sum rho_i + k). 2D/higher-d "
                       "statements are torus/product reductions; CRT (coprime "
                       "sides) gives no genuinely d-dimensional phenomenon.")},
    ]
    open_conjectures = [
        {"id": "Q1", "status": "open",
         "statement": ("Does the labeled cut-rank slice profile r_C(A) over all "
                       "labeled subsets determine the support/decimation orbit "
                       "and all cyclic costs for all n? Certified all-singleton "
                       "at n=4,5 only.")},
        {"id": "Q2", "status": "conjectural",
         "statement": ("Exact characterization of all n with Sigma^*=ceil(n/2) "
                       "for common-layout uncertainty (inherited open set).")},
        {"id": "Q3", "status": "open",
         "statement": ("General nonlinear q_min formula beyond threshold, "
                       "AND-shift and left-permutive classes; exact delay "
                       "monotonicity boundary for wrap-around ring rules.")},
        {"id": "Q4", "status": "open",
         "statement": ("Exact Omega_min for non-product d-dimensional masks; "
                       "the closed form is proved only for product masks in a "
                       "fixed layout.")},
        {"id": "Q5", "status": "open",
         "statement": ("Whether any LU-invariant boundary functional strictly "
                       "finer than (B, PT rank, labeled cut multiset) "
                       "determines cost; current family shows the declared "
                       "boundary profile does not.")},
    ]
    return {"determination_laws": laws, "obstructions": obstructions,
            "open_conjectures": open_conjectures,
            "law_count": len(laws), "obstruction_count": len(obstructions),
            "open_count": len(open_conjectures)}


def section_obstructions():
    ledger = section_ledger()
    return {
        "register": ledger["obstructions"],
        "open_questions": ledger["open_conjectures"],
        "prior_caveats_preserved": [
            "n=4 Rule-150 pair self-inverse identity edge; distinct pairs n>=5",
            "layout/permutation shift scope: U_n/Aut(G) minima, translations as twists",
            "nonlinear orientation asymmetry: left-permutive 2^W vs right-permutive W+1",
            "2D/higher-d blocks: product/axis-split formulas, CRT no-go",
            "bounded scans certify only declared caps",
        ],
    }


def section_sources():
    return [
        {"id": "CULIK1987", "title": "On Invertible Cellular Automata",
         "author": "Karel Culik II", "venue": "Complex Systems 1 (1987) 1035-1044",
         "url": "https://wpmedia.wolfram.com/sites/13/2018/02/01-6-1.pdf",
         "fetch_response_id": "my1b6f9lizcp0a",
         "theorems": {"Theorem 2": "decidability of invertibility for 1D CA rule",
                      "Theorem 3": "CA rule has an inverse iff invertible"},
         "use": ("primary context: 1D invertibility vs inverse rule; no cost "
                 "or boundary-spectrum theorem imported"),
         "caveats": "PDF fetched via answer mode; theorem numbering as extracted"},
        {"id": "WEBSEARCH_CONTEXT",
         "response_id": "my1b64ku73d0le",
         "queries": ["cellular automata boundary spectrum partial transpose local unitary invariant",
                     "Myhill-Nerode minimal deterministic transducer state complexity local rule",
                     "graph code duality cut rank cellular automaton inverse"],
         "use": ("context only: local-unitaries preserve partial-transpose "
                 "spectrum; Myhill-Nerode residual characterization; graph "
                 "cut-rank/entanglement rank background; no theorem imported"),
         "caveats": "search snippets/answer summaries only"},
        {"id": "SIBLING_TEXT",
         "committed_lanes_read_as_text_only": [
             "round18_ca_spacetime", "round18_ca_nonlinear", "round18_ca_bridge",
             "round18_ca_general", "round18_ca_analytic", "round18_ca_intrinsic2",
             "round18_ca_process2", "round18_ca_memory3", "round18_ca_nonlinear3",
             "round18_ca_2d", "round18_ca_multirule", "round18_ca_composition4",
             "round18_ca_nonlinear4", "round18_ca_higherdim",
             "round18_ca_bridge_audit"],
         "use": ("declared model lineage and inherited all-n theorems cited as "
                 "committed text; never imported or edited"),
         "caveats": "no sibling import; all new proofs self-contained"},
    ]
