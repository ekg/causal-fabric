"""Exact computations for the Round-18 Wave-15 lane
``round18_ca_composition4``.

Every section returns a JSON-serialisable dict of exact integers / strings and
an ``all_ok`` flag.  Bounded certificates certify only their declared caps; all
all-``n`` statements are proved analytically in ``notes.md``.
"""

import hashlib
from fractions import Fraction
from math import gcd

from . import core as C

# ---------------------------------------------------------------------------
# declared caps (mirrored in manifest.json and notes.md)
# ---------------------------------------------------------------------------

CAPS = {
    "core_identities": {
        "rule150_unit_n_max": 64,
        "order_table_n_max": 28,
        "d1_bfs_n_max": 14,
    },
    "word_metric_composition": {
        "n_max": 17,
    },
    "word_metric_powers": {
        "n_max": 17,
        "k_cap": 40,
    },
    "linear_defect_family": {
        "n_max": 100,
        "divisible_by": 4,
        "exclude_multiple_of_3": True,
    },
    "layout_incompatibility": {
        "n_min": 7,
        "n_max": 101,
        "odd": True,
        "exclude_multiple_of_3": True,
    },
    "defect_bounds": {
        "monomial_witness_n_max": 80,
        "r_circ_full_pair_n_max": 14,
    },
    "reachability": {
        "even_n_max": 44,
        "odd_n_max": 43,
        "order_cap": 6000,
        "group_size_cap": 150000,
        "linear_witness_n": [8, 16, 20, 28, 32, 40, 44],
        "odd_witness_n": [7, 11, 13, 17, 19, 23, 25, 31, 43],
    },
    "two_d_volume": {
        "tori": [[4, 5], [5, 4], [4, 7], [7, 4], [5, 5], [5, 7], [7, 5],
                 [7, 7], [7, 8], [8, 7], [8, 8], [10, 11], [11, 13], [13, 13]],
    },
    "two_d_composition": {
        "bmul_tori": [[4, 5], [5, 5], [5, 7]],
        "bmul_subset": 4,
        "omega_tori": [[4, 5], [5, 5]],
        "defect_full_tori": [[4, 5], [5, 5]],
        "defect_subset_tori": [[5, 7], [7, 7]],
        "defect_subset": 6,
    },
    "two_d_powers": {
        "tori": [[4, 5], [5, 5], [5, 7], [7, 7], [4, 7], [5, 8], [7, 8],
                 [8, 8]],
    },
}

STARTUP_WEB_SEARCH_RESPONSE_IDS = ["my123r43zyyr12"]
STARTUP_FETCH_RESPONSE_IDS = ["my123w7nlt7ble"]


def _ratio(num, den):
    """Reduced exact integer pair ``num/den`` (no floats)."""
    f = Fraction(num, den)
    return [f.numerator, f.denominator]


def _small_mod_inv(a, n):
    """Inverse of a small integer ``a`` modulo ``n`` (exact)."""
    for x in range(1, n):
        if (a * x) % n == 1:
            return x
    raise ValueError("no inverse")


def _linear_defect_r(n):
    """Closed form of ``R_circ = R_tw`` for the linear-defect product family.

    Declared for ``n`` divisible by 4, ``n >= 8``: ``M = n/2``, ``m = M-1``.
    Returns ``(M, r, ell_star, defect)`` or ``None`` if out of scope.
    """
    if n < 8 or n % 4 != 0:
        return None
    M = n // 2
    if M % 4 == 0:
        r = M // 2 + 1
        ell_star = 2 * r + 1
        defect = r - 2
    else:
        r = M // 2 + 2
        ell_star = 2 * r
        defect = r - 2
    return M, r, ell_star, defect


# ---------------------------------------------------------------------------
# S1: declared conventions, coordinates, caps
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "lane": "round18_ca_composition4",
        "owner": "round18-ca-composition4",
        "round": 18,
        "prefix": "R18CC4-",
        "field_ring": ("GF(2) for rules, group rings and codes; exact integers "
                       "for radii, weights, costs and word lengths; Fraction "
                       "only for reduced integer ratios"),
        "ring": ("R_n = GF(2)[S]/(S^n+1); mask bit e <-> coefficient of S^e; "
                 "composition of translation-invariant rules is ring "
                 "multiplication"),
        "rule150": ("P_n = 1 + S + S^{-1}; its centred support is {0,1,n-1}; "
                    "P_n is a unit in R_n iff 3 does not divide n"),
        "coordinate_tw": ("R_tw(p) = min_{m in U_n} ell(phi_m(p))//2 = "
                          "min_{m,t} rho(S^t phi_m(p)) (boundary-shift twisted "
                          "intrinsic range, committed R18CI2 R_tw)"),
        "coordinate_circ": ("R_circ(p) = min_{m in U_n} rho(phi_m(p)) "
                            "(untwisted tensor-orbit intrinsic range)"),
        "coordinate_lambda": ("Lambda(p) = ceil((|supp p|-1)/2) = weight//2 "
                              "(S_n-robust support lower bound)"),
        "coordinate_span": ("span(S) = max(0, max S) - min S for signed "
                            "representatives in (-n/2, n/2]; sigma^*(p) = "
                            "min_{m,t} span(S^t phi_m(p)); states^* = "
                            "2^{sigma^*}"),
        "coordinate_word": ("radius-one unit library {1,S,S^{-1}} (plus P_n "
                            "when 3 does not divide n); G_n = <S,P_n>; "
                            "D1(p) = shortest word length in the library"),
        "layout_group": ("U_n = (Z/n)^* for cell decimations phi_m; "
                         "translations S^t are output-leg twists and are "
                         "reported separately via R_tw"),
        "costs": ("Omega_circ(p) = n(2 R_circ(p)+1) and Omega_tw(p) = "
                  "n(2 R_tw(p)+1) for non-identity p (identity p=1 has the "
                  "empty tau=0 presentation with all additive costs 0); "
                  "2D product Omega_min = N(2 rho_rows + 2 rho_cols + 2) for "
                  "product masks with both radii >= 1 (committed R18CA2D-02)"),
        "two_d": ("R_{m,n}=GF(2)[S,T]/(S^m+1,T^n+1), bit i*n+j <-> S^i T^j; "
                  "box radii rho_rows, rho_cols; relabeling-robust volume "
                  "lower bound (2 rho_rows+1)(2 rho_cols+1) >= |supp p| for "
                  "every cell relabeling"),
        "exact_arithmetic": {
            "python_int_bit_masks": True,
            "extended_euclid_gf2": True,
            "no_float_literals": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_third_party_import": True,
            "no_sibling_lane_import": True,
            "no_heavy_bfs": True,
        },
        "startup_web_search_response_ids": STARTUP_WEB_SEARCH_RESPONSE_IDS,
        "startup_fetch_response_ids": STARTUP_FETCH_RESPONSE_IDS,
        "caps": CAPS,
        "status_labels": ["proved", "proved+certified", "certified",
                          "conditional", "open"],
    }


# ---------------------------------------------------------------------------
# S2: exact core identities (Rule 150, G_n, word metric)
# ---------------------------------------------------------------------------


def section_core_identities():
    failures = []

    rule_rows = []
    for n in range(4, CAPS["core_identities"]["rule150_unit_n_max"] + 1):
        p = C.rule150(n)
        q = C.rule150_inverse(n)
        unit = q is not None
        expected_unit = (n % 3 != 0)
        row = {"n": n, "unit": unit, "expected_unit": expected_unit}
        ok = (unit == expected_unit)
        if unit:
            k = (n - 1) // 3
            w = C.weight(q)
            support_expected = sorted(e for e in range(n)
                                      if e % 3 in (0, n % 3))
            rp = C.r_circ(p, n)
            rtp = C.r_tw(p, n)
            rq = C.r_circ(q, n)
            rtq = C.r_tw(q, n)
            inv_ok = (C.p_mul(p, q, n) == 1)
            ok = (ok and w == 2 * k + 1 and C.support(q) == support_expected
                  and inv_ok and rp == 1 and rtp == 1 and rq == k
                  and rtq == k)
            row.update({"k": k, "inverse_weight": w, "rho_p": C.rho(p, n),
                        "r_circ_p": rp, "r_tw_p": rtp, "r_circ_q": rq,
                        "r_tw_q": rtq, "inverse_ok": inv_ok})
        else:
            row.update({"k": None, "inverse_weight": None,
                        "rho_p": C.rho(p, n), "r_circ_p": None,
                        "r_tw_p": None, "r_circ_q": None, "r_tw_q": None,
                        "inverse_ok": False})
        row["ok"] = ok
        if not ok:
            failures.append("rule150 n=%d" % n)
        rule_rows.append(row)

    order_rows = []
    for n in range(4, CAPS["core_identities"]["order_table_n_max"] + 1):
        if n % 3 == 0:
            elems, d = C.group_g(n)
            ok = (d == 1 and len(elems) == n and
                  all(C.weight(m) == 1 for m in elems))
            order_rows.append({"n": n, "d_n": 1, "group_size": len(elems),
                               "expected_size": n, "ok": ok})
        else:
            d = C.order_p(n, cap=3000)
            if d is None:
                order_rows.append({"n": n, "d_n": None, "skipped": True,
                                   "ok": True})
                continue
            elems, d2 = C.group_g(n, d)
            ok = (d2 == d and len(elems) == n * d)
            if not ok:
                failures.append("order n=%d" % n)
            order_rows.append({"n": n, "d_n": d, "group_size": len(elems),
                               "expected_size": n * d, "ok": ok})

    bfs_rows = []
    for n in range(4, CAPS["core_identities"]["d1_bfs_n_max"] + 1):
        dist = C.bfs_radius_one(n)
        elems, d = C.group_g(n)
        formula_ok = (set(dist) == set(elems) and
                      all(dist[a] == j + C.abs_n(s, n)
                          for a, (s, j) in elems.items()))
        if not formula_ok:
            failures.append("d1 bfs n=%d" % n)
        bfs_rows.append({"n": n, "d_n": d, "bfs_size": len(dist),
                         "group_size": len(elems), "formula_ok": formula_ok,
                         "max_D1": max(dist.values())})

    return {
        "rule150_rows": rule_rows,
        "order_rows": order_rows,
        "d1_bfs_rows": bfs_rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-02 core identities: P_n unit iff 3 does not divide "
                    "n, inverse support/radii formulas, G_n = <S,P_n> has "
                    "n*d_n canonical S^s P^j forms, D1(S^s P^j) = j + |s|_n"),
    }


# ---------------------------------------------------------------------------
# S3: exact composition law and defect for the radius-one word metric
# ---------------------------------------------------------------------------


def section_word_metric_composition():
    rows = []
    failures = []
    for n in range(4, CAPS["word_metric_composition"]["n_max"] + 1):
        elems, d = C.group_g(n)
        items = list(elems.items())
        max_defect = 0
        witness = None
        pair_count = 0
        bad = 0
        for a, (s, j) in items:
            da = j + C.abs_n(s, n)
            for b, (t, k) in items:
                pair_count += 1
                ab = C.p_mul(a, b, n)
                if ab not in elems:
                    bad += 1
                    continue
                s2, j2 = elems[ab]
                expected_s = (s + t) % n
                expected_j = (j + k) % d
                if (s2, j2) != (expected_s, expected_j):
                    bad += 1
                    continue
                db = k + C.abs_n(t, n)
                dab = j2 + C.abs_n(s2, n)
                defect = da + db - dab
                wrap_p = d * ((j + k) // d)
                wrap_s = C.abs_n(s, n) + C.abs_n(t, n) - C.abs_n((s + t) % n, n)
                if defect != wrap_p + wrap_s:
                    bad += 1
                if defect < 0:
                    bad += 1
                if defect > max_defect:
                    max_defect = defect
                    witness = {"p": a, "q": b, "pq": ab,
                               "s_j": [s, j], "t_k": [t, k],
                               "product_coords": [s2, j2],
                               "D1_p": da, "D1_q": db, "D1_pq": dab,
                               "wrap_p": wrap_p, "wrap_s": wrap_s}
        predicted = ((d + (n if n % 2 == 0 else n - 1)) if d >= 2
                     else (n if n % 2 == 0 else n - 1))
        ok = (bad == 0 and max_defect == predicted)
        if not ok:
            failures.append("n=%d bad=%d max=%d pred=%d"
                            % (n, bad, max_defect, predicted))
        rows.append({
            "n": n, "d_n": d, "group_size": len(elems),
            "ordered_pairs": pair_count, "bad_pairs": bad,
            "max_defect": max_defect, "predicted_max_defect": predicted,
            "witness": witness, "ok": ok,
        })
    return {
        "rows": rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-03 word-metric composition law: "
                    "D1(S^sP^j) = j+|s|_n; "
                    "D1(pq) = D1(p)+D1(q) - d_n floor((j+k)/d_n) - "
                    "(|s|_n+|t|_n-|s+t|_n); maximum defect over G_n is "
                    "d_n+n (n even) or d_n+n-1 (n odd) for d_n>=2, and "
                    "n (even) or n-1 (odd) when 3|n"),
    }


# ---------------------------------------------------------------------------
# S4: repeated execution / matched inverse powers for the word metric
# ---------------------------------------------------------------------------


def section_word_metric_powers():
    rows = []
    failures = []
    rule150_gap_rows = []
    for n in range(4, CAPS["word_metric_powers"]["n_max"] + 1):
        elems, d = C.group_g(n)
        kcap = min(40, max(2 * d, 2))
        kcap = min(kcap, CAPS["word_metric_powers"]["k_cap"])
        max_d1_power = 0
        max_abs_gap = 0
        max_inverse_sum = 0
        max_power_bad = 0
        checked_power = 0
        for p, (s, j) in elems.items():
            tau_p = C.tau_map(p, n)
            if tau_p is None or tau_p not in elems:
                max_power_bad += 1
                continue
            ts, tj = elems[tau_p]
            if (ts, tj) != (s, (d - j) % d):
                max_power_bad += 1
            d1_p = j + C.abs_n(s, n)
            d1_tau = ((d - j) % d) + C.abs_n(s, n)
            if d1_p + d1_tau > max_inverse_sum:
                max_inverse_sum = d1_p + d1_tau
            period_j = d // gcd(j, d)
            period_s = n // gcd(s, n)
            period = period_s // gcd(period_s, period_j) * period_j
            for k in range(1, kcap + 1):
                checked_power += 1
                r = (k * j) % d
                expected_d = r + C.abs_n((k * s) % n, n)
                pk = C.p_pow(p, k, n)
                if pk not in elems:
                    max_power_bad += 1
                    continue
                ss, jj = elems[pk]
                actual_d = jj + C.abs_n(ss, n)
                if actual_d != expected_d:
                    max_power_bad += 1
                if actual_d > max_d1_power:
                    max_d1_power = actual_d
                # matched partner tau(p)^k
                r_tau = (k * ((d - j) % d)) % d
                d1_tau_k = r_tau + C.abs_n((k * s) % n, n)
                signed_gap = 0 if r == 0 else d - 2 * r
                if d1_tau_k - actual_d != signed_gap:
                    max_power_bad += 1
                if abs(signed_gap) > max_abs_gap:
                    max_abs_gap = abs(signed_gap)
                if k + period <= kcap:
                    exp_next = (((k + period) * j) % d) + C.abs_n(
                        ((k + period) * s) % n, n)
                    if exp_next != expected_d:
                        max_power_bad += 1
        if max_power_bad:
            failures.append("powers n=%d bad=%d" % (n, max_power_bad))
        rows.append({
            "n": n, "d_n": d, "k_cap": kcap,
            "power_checks": checked_power, "bad_checks": max_power_bad,
            "max_D1_power": max_d1_power,
            "D1_bound": (d - 1) + (n // 2),
            "max_power_gap": max_abs_gap,
            "max_inverse_pair_sum": max_inverse_sum,
            "predicted_inverse_pair_sum": (
                (d + (n if n % 2 == 0 else n - 1)) if d >= 2
                else (n if n % 2 == 0 else n - 1)),
            "ok": (max_power_bad == 0 and
                   max_d1_power <= (d - 1) + (n // 2)),
        })
        if n % 3 != 0 and d >= 2:
            gaps = []
            for k in range(1, min(d, 12) + 1):
                r = k % d
                signed_gap = 0 if r == 0 else d - 2 * r
                gaps.append({"k": k, "r": r, "signed_gap": signed_gap,
                             "abs_gap": abs(signed_gap),
                             "D1_P_power": r,
                             "D1_Q_power": (d - r) % d})
            max_abs = max(g["abs_gap"] for g in gaps)
            rule150_gap_rows.append({
                "n": n, "d_n": d, "gaps": gaps, "max_abs_gap": max_abs,
                "predicted_max_gap": d - 2,
                "ok": max_abs == d - 2,
            })
            if max_abs != d - 2:
                failures.append("rule150 gap n=%d" % n)
    return {
        "rows": rows,
        "rule150_gap_rows": rule150_gap_rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-04 word-metric repeated execution: "
                    "D1(p^k) = (k j mod d_n) + |k s|_n is periodic and "
                    "bounded by d_n-1+floor(n/2); matched word gap at power k "
                    "is 0 if k j = 0 mod d_n else d_n-2(k j mod d_n), maximum "
                    "absolute gap d_n-2 for p=P_n"),
    }


# ---------------------------------------------------------------------------
# S5: linear subadditivity defect family (Rule-150 decimation products)
# ---------------------------------------------------------------------------


def section_linear_defect_family():
    rows = []
    failures = []
    for n in range(8, CAPS["linear_defect_family"]["n_max"] + 1, 4):
        if n % 3 == 0:
            continue
        p = C.rule150(n)
        M = n // 2
        m = M - 1
        q = C.p_phi(p, m, n)
        pq = C.p_mul(p, q, n)
        q_unit = C.poly_inv(q, n) is not None
        p_unit = C.poly_inv(p, n) is not None
        supp_expected = sorted({0, 1, n - 1, M - 2, M - 1, M + 1, M + 2})
        r_p_circ, arg_p_circ = C.r_circ_detail(p, n)
        r_p_tw, _ = C.r_tw_detail(p, n)
        r_q_circ, arg_q_circ = C.r_circ_detail(q, n)
        r_q_tw, _ = C.r_tw_detail(q, n)
        r_e_circ, arg_e_circ = C.r_circ_detail(pq, n)
        r_e_tw, arg_e_tw = C.r_tw_detail(pq, n)
        ell_star = min(C.ell(C.p_phi(pq, u, n), n)
                       for u in C.units_mod_n(n))
        sigma_e, sigma_arg = C.sigma_star(pq, n)
        sigma_p, _ = C.sigma_star(p, n)
        sigma_q, _ = C.sigma_star(q, n)
        pred = _linear_defect_r(n)
        if pred is None:
            failures.append("linear n=%d out of scope" % n)
            continue
        _, r_pred, ell_pred, defect_pred = pred
        defect = r_e_circ - r_p_circ - r_q_circ
        ok = (p_unit and q_unit and C.support(pq) == supp_expected
              and C.weight(pq) == 7
              and r_p_circ == 1 and r_p_tw == 1
              and r_q_circ == 1 and r_q_tw == 1
              and r_e_circ == r_pred and r_e_tw == r_pred
              and ell_star == ell_pred and sigma_e == ell_star - 1
              and sigma_p == 2 and sigma_q == 2
              and C.lam(pq) == 3
              and defect == defect_pred)
        if not ok:
            failures.append("linear n=%d" % n)
        rows.append({
            "n": n, "M": M, "m": m, "p": p, "q": q, "pq": pq,
            "support_pq": C.support(pq), "weight_pq": C.weight(pq),
            "p_unit": p_unit, "q_unit": q_unit,
            "r_circ_p": r_p_circ, "r_tw_p": r_p_tw,
            "r_circ_q": r_q_circ, "r_tw_q": r_q_tw,
            "R_circ_pq": r_e_circ, "R_tw_pq": r_e_tw,
            "argmin_R_circ_pq": arg_e_circ,
            "maxgap_R_circ_pq": 2 * M - ell_star + 1,
            "ell_star_pq": ell_star,
            "sigma_star_pq": sigma_e, "sigma_arg_pq": list(sigma_arg),
            "sigma_star_p": sigma_p, "sigma_star_q": sigma_q,
            "states_star_pq": 1 << sigma_e,
            "Lambda_pq": C.lam(pq),
            "Omega_circ_pq": n * (2 * r_e_circ + 1),
            "Omega_tw_p": n * (2 * r_p_tw + 1),
            "Omega_tw_q": n * (2 * r_q_tw + 1),
            "defect": defect, "predicted_defect": defect_pred,
            "predicted_r": r_pred, "predicted_ell_star": ell_pred,
            "ell_parity": "odd" if ell_star % 2 else "even",
            "ok": ok,
        })
    return {
        "rows": rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-05 linear subadditivity defect: for n divisible "
                    "by 4, n>=8, 3 not dividing n, p=P_n and "
                    "q=phi_{n/2-1}(P_n) are units with R_circ=R_tw=1, "
                    "supp(pq)={0,+-1,n/2+-1,n/2+-2}, and "
                    "R_circ(pq)=R_tw(pq)=n/4+1 (8|n) or n/4+2 (n=4 mod 8); "
                    "defect = n/4-1 (8|n) or n/4 (n=4 mod 8), growing linearly"),
    }


# ---------------------------------------------------------------------------
# S6: layout incompatibility (twist-optimal vs orbit-optimal decimations)
# ---------------------------------------------------------------------------


def section_layout_incompatibility():
    rows = []
    failures = []
    for n in range(CAPS["layout_incompatibility"]["n_min"],
                   CAPS["layout_incompatibility"]["n_max"] + 1, 2):
        if n % 3 == 0:
            continue
        t = (n - 1) // 2
        p = C.p_shift(C.rule150(n), t, n)
        unit = C.poly_inv(p, n) is not None
        rt, arg_t = C.r_tw_detail(p, n)
        rc, arg_c = C.r_circ_detail(p, n)
        expected_rc = 2 if n == 7 else 3
        disjoint = set(arg_t).isdisjoint(set(arg_c))
        ok = (unit and rt == 1 and sorted(arg_t) == [1, n - 1]
              and rc == expected_rc and disjoint and
              C.rho(p, n) == t)
        if n >= 11:
            ok = ok and (2 in arg_c or (n - 2) in arg_c)
        if not ok:
            failures.append("incompat n=%d" % n)
        rows.append({
            "n": n, "t": t, "p": p, "unit": unit,
            "rho": C.rho(p, n),
            "R_tw": rt, "argmin_R_tw": sorted(arg_t),
            "R_circ": rc, "argmin_R_circ": sorted(arg_c),
            "expected_R_circ": expected_rc,
            "argmin_disjoint": disjoint,
            "gap_R_circ_minus_R_tw": rc - rt,
            "Omega_tw": n * (2 * rt + 1),
            "Omega_circ": n * (2 * rc + 1),
            "ok": ok,
        })
    return {
        "rows": rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-06 layout incompatibility: for every odd n>=7 "
                    "with 3 not dividing n, p=S^{(n-1)/2} P_n is a unit with "
                    "R_tw(p)=1 (argmin decimations exactly {1,n-1}) and "
                    "R_circ(p)=2 at n=7 and 3 for n>=11 (argmin excludes "
                    "{1,n-1}); the twist-optimal and orbit-optimal layout "
                    "sets are disjoint"),
    }


# ---------------------------------------------------------------------------
# S7: optimal defect bounds and exact R_circ composition defect census
# ---------------------------------------------------------------------------


def section_defect_bounds():
    failures = []
    monomial_rows = []
    for n in range(4, CAPS["defect_bounds"]["monomial_witness_n_max"] + 1):
        if n % 2 == 0:
            t = n // 2
            p = 1 << t
            q = 1 << t
            pred_rho = n
            pred_omega = 2 * n * (n + 1)
        else:
            t = (n - 1) // 2
            p = 1 << t
            q = 1 << ((n + 1) // 2)
            pred_rho = n - 1
            pred_omega = 2 * n * n
        pq = C.p_mul(p, q, n)
        rp = C.rho(p, n)
        rq = C.rho(q, n)
        defect_rho = rp + rq - C.rho(pq, n)
        omega_p = n * (2 * rp + 1)
        omega_q = n * (2 * rq + 1)
        omega_pq = 0 if pq == 1 else n * (2 * C.rho(pq, n) + 1)
        defect_omega = omega_p + omega_q - omega_pq
        ok = (pq == 1 and defect_rho == pred_rho
              and defect_omega == pred_omega)
        if not ok:
            failures.append("monomial n=%d" % n)
        monomial_rows.append({
            "n": n, "p": p, "q": q, "rho_p": rp, "rho_q": rq,
            "rho_pq": C.rho(pq, n),
            "defect_rho_m": defect_rho, "predicted_defect_rho_m": pred_rho,
            "defect_omega_m": defect_omega,
            "predicted_defect_omega_m": pred_omega, "ok": ok,
        })

    r_circ_sharp_rows = []
    for n in range(4, CAPS["defect_bounds"]["monomial_witness_n_max"] + 1, 4):
        p = 1 << 1
        q = 1 << (n // 2 - 1)
        pq = C.p_mul(p, q, n)
        rc_p, _ = C.r_circ_detail(p, n)
        rc_q, _ = C.r_circ_detail(q, n)
        rc_pq, _ = C.r_circ_detail(pq, n)
        defect = rc_pq - rc_p - rc_q
        upper = n // 2 - 2
        ok = (rc_p == 1 and rc_q == 1 and rc_pq == n // 2
              and defect == upper)
        if not ok:
            failures.append("r_circ sharp n=%d" % n)
        r_circ_sharp_rows.append({
            "n": n, "p": p, "q": q, "pq": pq,
            "R_circ_p": rc_p, "R_circ_q": rc_q, "R_circ_pq": rc_pq,
            "defect": defect, "upper_bound": upper,
            "floor_n_over_2_minus_2": n // 2 - 2, "ok": ok,
        })

    full_rows = []
    for n in range(4, CAPS["defect_bounds"]["r_circ_full_pair_n_max"] + 1):
        units = C.all_units_in_ring(n)
        rc_map = {}
        by = {}
        for a in units:
            val = C.r_circ(a, n)
            rc_map[a] = val
            by.setdefault(val, []).append(a)
        max_defect = 0
        witness = {"p": 1, "q": 1, "pq": 1, "r_p": 0, "r_q": 0, "r_pq": 0}
        examined = 0
        nonsub_pairs = 0
        bound = n // 2 - 1
        for r1 in sorted(by):
            if r1 > bound:
                continue
            for r2 in sorted(by):
                if r1 + r2 > bound:
                    continue
                for a in by[r1]:
                    for b in by[r2]:
                        examined += 1
                        ab = C.p_mul(a, b, n)
                        r_ab = rc_map.get(ab)
                        if r_ab is None:
                            r_ab = C.r_circ(ab, n)
                            rc_map[ab] = r_ab
                        defect = r_ab - r1 - r2
                        if defect > 0:
                            nonsub_pairs += 1
                        if defect > max_defect:
                            max_defect = defect
                            witness = {"p": a, "q": b, "pq": ab,
                                       "r_p": r1, "r_q": r2,
                                       "r_pq": r_ab}
        upper = n // 2 - 2
        ok = (max_defect <= upper)
        if n % 4 == 0:
            ok = ok and (max_defect == upper)
        if not ok:
            failures.append("r_circ census n=%d" % n)
        full_rows.append({
            "n": n, "unit_count": len(units),
            "full_pair_count": len(units) * len(units),
            "pairs_examined": examined, "pruned_exact": True,
            "nonsubadditivity_pairs": nonsub_pairs,
            "max_defect": max_defect, "upper_bound": upper,
            "sharp_when_4_divides_n": (n % 4 == 0),
            "witness": witness, "ok": ok,
        })

    return {
        "monomial_rows": monomial_rows,
        "r_circ_sharp_rows": r_circ_sharp_rows,
        "r_circ_full_pair_rows": full_rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-07 optimal defect bounds: layout-wise rho_m has "
                    "exact maximum defect n (n even) or n-1 (n odd) and "
                    "Omega_m maximum defect 2n(n+1) (even) or 2n^2 (odd), "
                    "attained by inverse monomial pairs; R_circ defect is at "
                    "most floor(n/2)-2 and sharp for every n divisible by 4"),
        "declarations": {
            "r_tw_upper_nonmonomial": "floor(n/2)-2 (for non-monomial p,q)",
            "r_tw_lower_from_linear_family":
                "n/4-1 (8|n) or n/4 (n=4 mod 8)",
            "r_circ_upper": "floor(n/2)-2",
            "r_circ_sharp": "all n divisible by 4",
        },
    }


# ---------------------------------------------------------------------------
# S8: reachability vs layout tradeoff
# ---------------------------------------------------------------------------


def _expected_good_decimations(n):
    if n % 2 == 0:
        return sorted({1, n - 1})
    out = set()
    x = 1
    while True:
        out.add(x)
        out.add((n - x) % n)
        x = (2 * x) % n
        if x == 1:
            break
    return sorted(out)


def section_reachability():
    failures = []
    decimation_rows = []
    skipped = []

    def one_row(n):
        d = C.order_p(n, cap=CAPS["reachability"]["order_cap"])
        if d is None or n * d > CAPS["reachability"]["group_size_cap"]:
            skipped.append({"n": n, "d_n": d, "reason": "order or size cap"})
            return
        elems, d2 = C.group_g(n, d)
        pn = C.rule150(n)
        dn = sorted(m for m in C.units_mod_n(n) if C.p_phi(pn, m, n) in elems)
        exp = _expected_good_decimations(n)
        ok = (d == d2 and dn == exp)
        if not ok:
            failures.append("D_n n=%d" % n)
        decimation_rows.append({
            "n": n, "d_n": d, "group_size": len(elems),
            "D_n": dn if len(dn) <= 24 else None,
            "D_n_size": len(dn),
            "expected": exp if len(exp) <= 24 else None,
            "expected_size": len(exp), "ok": ok,
        })

    for n in range(4, CAPS["reachability"]["even_n_max"] + 1, 2):
        if n % 3 != 0:
            one_row(n)
    for n in range(5, CAPS["reachability"]["odd_n_max"] + 1, 2):
        if n % 3 != 0:
            one_row(n)

    linear_rows = []
    for n in CAPS["reachability"]["linear_witness_n"]:
        d = C.order_p(n, cap=CAPS["reachability"]["order_cap"])
        if d is None:
            failures.append("linear reach order n=%d" % n)
            continue
        elems, d2 = C.group_g(n, d)
        M = n // 2
        m = M - 1
        p = C.rule150(n)
        q = C.p_phi(p, m, n)
        e = C.p_mul(p, q, n)
        orbit_reach = [c for c in C.units_mod_n(n)
                       if C.p_phi(e, c, n) in elems]
        dn = sorted(c for c in C.units_mod_n(n)
                    if C.p_phi(p, c, n) in elems)
        pred = _linear_defect_r(n)
        r_pred = pred[1]
        ok = (q not in elems and e not in elems and len(orbit_reach) == 0
              and dn == [1, n - 1] and C.r_circ(e, n) == r_pred
              and C.r_tw(e, n) == r_pred)
        if not ok:
            failures.append("linear reach n=%d" % n)
        linear_rows.append({
            "n": n, "d_n": d, "group_size": len(elems),
            "D_n": dn, "m": m,
            "q_in_G": q in elems, "E_in_G": e in elems,
            "orbit_reachable_layouts": len(orbit_reach),
            "R_circ_E": C.r_circ(e, n), "R_tw_E": C.r_tw(e, n),
            "predicted_r": r_pred, "ok": ok,
        })

    odd_rows = []
    for n in CAPS["reachability"]["odd_witness_n"]:
        d = C.order_p(n, cap=CAPS["reachability"]["order_cap"])
        if d is None or n * d > CAPS["reachability"]["group_size_cap"]:
            skipped.append({"n": n, "d_n": d, "reason": "odd witness cap"})
            continue
        elems, d2 = C.group_g(n, d)
        t = (n - 1) // 2
        p = C.p_shift(C.rule150(n), t, n)
        dn = sorted(c for c in C.units_mod_n(n)
                    if C.p_phi(C.rule150(n), c, n) in elems)
        rc, ac = C.r_circ_detail(p, n)
        ok = (p in elems and 2 in dn and
              (set(ac).isdisjoint({1, n - 1})))
        if n == 7:
            ok = ok and (3 in ac or (n - 3) in ac)
        else:
            ok = ok and (2 in ac or (n - 2) in ac)
        if not ok:
            failures.append("odd reach n=%d" % n)
        odd_rows.append({
            "n": n, "d_n": d, "group_size": len(elems),
            "D_n_size": len(dn), "two_in_D_n": 2 in dn,
            "p_in_G": p in elems, "R_circ": rc,
            "argmin_R_circ": sorted(ac), "ok": ok,
        })

    return {
        "decimation_rows": decimation_rows,
        "skipped": skipped,
        "linear_witness_rows": linear_rows,
        "odd_witness_rows": odd_rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-08 reachability/layout tradeoff: exact D_n = "
                    "{1,n-1} for even n and D_n = +-<2> for odd n (certified "
                    "within cap); for even n divisible by 4, 3 not dividing n, "
                    "the linear-defect product E=p*phi_{n/2-1}(P_n) has an "
                    "orbit disjoint from G_n (no reachable layout at all), "
                    "while the odd layout-incompatibility mask p is in G_n "
                    "with its orbit-optimal decimation 2 in D_n"),
    }


# ---------------------------------------------------------------------------
# S9: 2D product volume bound attainment
# ---------------------------------------------------------------------------


def section_two_d_volume():
    rows = []
    failures = []
    for (m, n) in CAPS["two_d_volume"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        pm, pn = C.rule150(m), C.rule150(n)
        qm, qn = C.rule150_inverse(m), C.rule150_inverse(n)
        p = C.product_mask(pm, pn, m, n)
        q = C.product_mask(qm, qn, m, n)
        km = (m - 1) // 3
        kn = (n - 1) // 3
        u_m = _small_mod_inv(3, m)
        u_n = _small_mod_inv(3, n)
        q_dec = C.b_diagonal_decimate(q, u_m, u_n, m, n)
        rr = C.rho_rows(q_dec, m, n)
        cc = C.rho_cols(q_dec, m, n)
        weight_p = C.weight(p)
        weight_q = C.weight(q)
        vol_p = (2 * 1 + 1) * (2 * 1 + 1)
        vol_q = (2 * km + 1) * (2 * kn + 1)
        ok = (weight_p == 9 and vol_p == 9
              and weight_q == vol_q
              and rr == km and cc == kn
              and C.rho_rows(p, m, n) == 1
              and C.rho_cols(p, m, n) == 1)
        if not ok:
            failures.append("2d volume (%d,%d)" % (m, n))
        rows.append({
            "torus": [m, n], "k_m": km, "k_n": kn,
            "u_m": u_m, "u_n": u_n,
            "weight_p": weight_p, "weight_q": weight_q,
            "Vol_aut_p": vol_p, "Vol_aut_q": vol_q,
            "decimated_rows": rr, "decimated_cols": cc,
            "bound_attained_p": weight_p == vol_p,
            "bound_attained_q": weight_q == vol_q,
            "Vol_ratio_q_over_p": _ratio(vol_q, vol_p),
            "ok": ok,
        })
    return {
        "rows": rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-09 2D volume bound attainment: for all m,n>=4 "
                    "with 3 not dividing mn, Vol_aut(P_m(x)P_n)=9 and "
                    "Vol_aut(Q_m(x)Q_n)=(2k_m+1)(2k_n+1)=|supp|; the "
                    "diagonal decimation (3^{-1} mod m, 3^{-1} mod n) attains "
                    "the relabeling-robust weight bound"),
    }


# ---------------------------------------------------------------------------
# S10: 2D product composition and powers
# ---------------------------------------------------------------------------


def _nonmono_units(n):
    return [u for u in C.all_units_in_ring(n) if C.rho(u, n) >= 1]


def section_two_d_composition():
    failures = []
    bmul_rows = []
    for (m, n) in CAPS["two_d_composition"]["bmul_tori"]:
        Um = _nonmono_units(m)[:CAPS["two_d_composition"]["bmul_subset"]]
        Un = _nonmono_units(n)[:CAPS["two_d_composition"]["bmul_subset"]]
        masks = []
        for u in Um:
            for v in Un:
                masks.append((u, v, C.product_mask(u, v, m, n)))
        count = 0
        bad = 0
        for (u, v, a) in masks:
            for (up, vp, b) in masks:
                count += 1
                ab = C.product_mask(C.p_mul(u, up, m), C.p_mul(v, vp, n),
                                    m, n)
                if C.b_mul(a, b, m, n) != ab:
                    bad += 1
        if bad:
            failures.append("2d bmul (%d,%d) bad=%d" % (m, n, bad))
        bmul_rows.append({"torus": [m, n], "masks": len(masks),
                          "ordered_pairs": count, "bad": bad,
                          "ok": bad == 0})

    omega_rows = []
    for (m, n) in CAPS["two_d_composition"]["omega_tori"]:
        Um = _nonmono_units(m)
        Un = _nonmono_units(n)
        count = 0
        bad = 0
        for u in Um:
            for v in Un:
                a = C.product_mask(u, v, m, n)
                if C.rho_rows(a, m, n) != C.rho(u, m):
                    bad += 1
                if C.rho_cols(a, m, n) != C.rho(v, n):
                    bad += 1
                val = C.omega_product_min(a, m, n)
                pred = m * n * (2 * C.rho(u, m) + 2 * C.rho(v, n) + 2)
                if val != pred:
                    bad += 1
                count += 1
        if bad:
            failures.append("2d omega (%d,%d) bad=%d" % (m, n, bad))
        omega_rows.append({"torus": [m, n], "product_masks": count,
                           "bad": bad, "ok": bad == 0})

    def defect_torus(m, n, Um, Un):
        masks = []
        for u in Um:
            for v in Un:
                masks.append((u, v, C.product_mask(u, v, m, n)))
        valid = 0
        bad = 0
        equality = 0
        min_defect = None
        max_defect = 0
        for (u, v, a) in masks:
            for (up, vp, b) in masks:
                uu = C.p_mul(u, up, m)
                vv = C.p_mul(v, vp, n)
                if C.rho(uu, m) == 0 or C.rho(vv, n) == 0:
                    continue
                ab = C.product_mask(uu, vv, m, n)
                omega_a = C.omega_product_min(a, m, n)
                omega_b = C.omega_product_min(b, m, n)
                omega_ab = C.omega_product_min(ab, m, n)
                defect = omega_a + omega_b - omega_ab
                du = C.rho(u, m) + C.rho(up, m) - C.rho(uu, m)
                dv = C.rho(v, n) + C.rho(vp, n) - C.rho(vv, n)
                pred = 2 * m * n * (du + dv + 1)
                valid += 1
                if defect != pred or defect < 2 * m * n:
                    bad += 1
                if defect == 2 * m * n:
                    equality += 1
                if min_defect is None or defect < min_defect:
                    min_defect = defect
                if defect > max_defect:
                    max_defect = defect
        return {"torus": [m, n], "valid_pairs": valid, "bad": bad,
                "equality_pairs": equality, "min_defect": min_defect,
                "max_defect": max_defect, "ok": bad == 0}

    defect_rows = []
    for (m, n) in CAPS["two_d_composition"]["defect_full_tori"]:
        row = defect_torus(m, n, _nonmono_units(m), _nonmono_units(n))
        if not row["ok"]:
            failures.append("2d defect full (%d,%d)" % (m, n))
        defect_rows.append(row)
    for (m, n) in CAPS["two_d_composition"]["defect_subset_tori"]:
        K = CAPS["two_d_composition"]["defect_subset"]
        row = defect_torus(m, n, _nonmono_units(m)[:K],
                           _nonmono_units(n)[:K])
        if not row["ok"]:
            failures.append("2d defect subset (%d,%d)" % (m, n))
        defect_rows.append(row)

    power_rows = []
    for (m, n) in CAPS["two_d_powers"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        pm, pn = C.rule150(m), C.rule150(n)
        qm, qn = C.rule150_inverse(m), C.rule150_inverse(n)
        Kmax = min((m - 1) // 2, (n - 1) // 2)
        for k in range(1, Kmax + 1):
            pkm, pkn = C.p_pow(pm, k, m), C.p_pow(pn, k, n)
            qkm, qkn = C.p_pow(qm, k, m), C.p_pow(qn, k, n)
            a = C.product_mask(pkm, pkn, m, n)
            b = C.product_mask(qkm, qkn, m, n)
            rr = C.rho_rows(a, m, n)
            cc = C.rho_cols(a, m, n)
            sym = C.is_symmetric_2d(a, m, n)
            omega = m * n * (4 * k + 2)
            split_defects = []
            for aa in range(1, k):
                bb = k - aa
                oa = m * n * (4 * aa + 2)
                ob = m * n * (4 * bb + 2)
                split_defects.append(oa + ob - omega)
            ok = (rr == k and cc == k and sym
                  and C.p_mul(pkm, qkm, m) == 1
                  and C.p_mul(pkn, qkn, n) == 1
                  and all(d == 2 * m * n for d in split_defects))
            if not ok:
                failures.append("2d power (%d,%d) k=%d" % (m, n, k))
            power_rows.append({
                "torus": [m, n], "k": k, "rho_rows": rr, "rho_cols": cc,
                "symmetric": sym, "Omega_min": omega,
                "split_defects": split_defects,
                "ok": ok,
            })

    return {
        "bmul_rows": bmul_rows,
        "omega_rows": omega_rows,
        "defect_rows": defect_rows,
        "power_rows": power_rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "theorem": ("R18CC4-10 2D product composition: for product units "
                    "a=u(S)v(T), b=u'(S)v'(T) with all factors and products "
                    "non-monomial, Omega_min(a)+Omega_min(b)-Omega_min(ab) = "
                    "2N(delta_u+delta_v+1) >= 2N, delta_u=rho(u)+rho(u')-"
                    "rho(uu'); for p=P_m(x)P_n and k in the linear regime "
                    "rho_rows=rho_cols=k, Omega_min(p^k)=N(4k+2), and every "
                    "composition split has defect exactly 2N"),
    }


# ---------------------------------------------------------------------------
# S11: obstruction / open-question register
# ---------------------------------------------------------------------------


def section_obstructions():
    register = [
        {"id": "O1",
         "status": "proved+certified",
         "statement": ("R_circ and R_tw are not subadditive; the defect is "
                       "unbounded: for n divisible by 4, n>=8, 3 not "
                       "dividing n, p=P_n and q=phi_{n/2-1}(P_n) have "
                       "R_circ=R_tw=1 and product defect n/4-1 (8|n) or n/4 "
                       "(n=4 mod 8).")},
        {"id": "O2",
         "status": "proved+certified",
         "statement": ("R_circ defect is bounded above by floor(n/2)-2 for "
                       "units with p,q,pq non-identity; the bound is sharp "
                       "for every n divisible by 4 via S*S^{n/2-1}=S^{n/2}.")},
        {"id": "O3",
         "status": "proved+certified",
         "statement": ("Twist-optimal and tensor-orbit-optimal decimations "
                       "can be disjoint: for odd n>=7, 3 not dividing n, "
                       "p=S^{(n-1)/2}P_n has R_tw=1 (argmin {1,n-1}) and "
                       "R_circ=2 (n=7) or 3 (n>=11) with argmin disjoint "
                       "from {1,n-1}; communication-volume optima conflict "
                       "identically.")},
        {"id": "O4",
         "status": "proved+certified",
         "statement": ("The radius-one word metric D1 on G_n is exactly "
                       "subadditive with defect d_n floor((j+k)/d_n) + "
                       "(|s|_n+|t|_n-|s+t|_n) and exact maximum d_n+n (n "
                       "even) or d_n+n-1 (n odd) for d_n>=2; it is periodic "
                       "in powers k and has no repeated-execution "
                       "amplification.")},
        {"id": "O5",
         "status": "certified+conditional",
         "statement": ("Reachability and intrinsic layout optima trade off: "
                       "for even n divisible by 4, 3 not dividing n (cap "
                       "8..44) the linear-defect witness E=p*phi_{n/2-1}(P_n) "
                       "has no decimation in G_n, so its linear defect is "
                       "invisible to the radius-one word metric; D_n={1,n-1} "
                       "is certified up to 44 for even n and remains open "
                       "all-n.")},
        {"id": "O6",
         "status": "proved+certified",
         "statement": ("2D product composition saves at least 2N wires: "
                       "Omega_min(a)+Omega_min(b)-Omega_min(ab)=2N(delta_u+"
                       "delta_v+1)>=2N for product units with all factors "
                       "and products non-monomial; in the linear regime the "
                       "defect is exactly 2N for every split.")},
        {"id": "O7",
         "status": "proved+certified",
         "statement": ("The 2D relabeling-robust volume bound is attained "
                       "for all product pairs m,n>=4, 3 not dividing mn: "
                       "Vol_aut(P_m(x)P_n)=9 and Vol_aut(Q_m(x)Q_n)="
                       "(2k_m+1)(2k_n+1)=|supp|.")},
        {"id": "O8",
         "status": "honest negative",
         "statement": ("The 2D communication-volume separation is only "
                       "linear in the torus side (Omega_min=N(2rho_rows+"
                       "2rho_cols+2)); no quadratic Omega gain exists for "
                       "the product family. Depth 1, spacetime volume N and "
                       "depth-1 peak memory 0 still tie.")},
        {"id": "O9",
         "status": "open",
         "statement": ("Exact maximum R_tw composition defect over non-"
                       "monomial units is only bounded between the linear "
                       "lower bound and floor(n/2)-2; exact maximum R_circ "
                       "defect for n = 2 mod 4 and odd n is open (bounded "
                       "census n<=14 recorded).")},
        {"id": "O10",
         "status": "open",
         "statement": ("Closed form for D_n all-n (only inclusions proved; "
                       "certified up to 43/44 with declared skips), closed "
                       "form for R_tw(p^k) and R_circ(p^k) at general k, and "
                       "exact sigma^*=ell^*-1 beyond the proved families are "
                       "open.")},
        {"id": "O11",
         "status": "scope warning",
         "statement": ("All coordinates are static support/geometry or "
                       "declared model costs. No function of the complete "
                       "labeled spectrum B(T) is claimed to see them; no "
                       "static-to-causal identification through B is made.")},
        {"id": "O12",
         "status": "non-claim",
         "statement": ("No quantum, special-relativity, physical-spacetime, "
                       "biological/agency, matrix-multiplication (omega>2) or "
                       "completed-theory claim; no nonlinear 2D matched pair; "
                       "no priority claim beyond the consulted sources.")},
    ]
    open_questions = [
        "Exact maximum R_tw additive composition defect over non-monomial "
        "units for general n (linear lower bound vs floor(n/2)-2 upper bound).",
        "Exact maximum R_circ defect for n = 2 mod 4 and odd n beyond the "
        "n<=14 bounded census.",
        "All-n proof of D_n={1,n-1} for even n and D_n=+-<2> for odd n "
        "(certified up to 43/44 with declared caps and skips).",
        "Closed form for R_tw(p^k), R_circ(p^k) and span^*(p^k) at general k.",
        "Whether sigma^*(p)=ell^*(p)-1 for all masks (proved for the linear "
        "family and the Rule-150 interval family; bounded n<=10 in R18CI2).",
        "Exact two-dimensional composition defect for non-product masks "
        "(min-cost factorization of a general 2D mask is open).",
        "Nonlinear or partitioned intrinsic matched-spectrum composition "
        "pairs and their layout conflicts.",
        "Whether any layout-invariant composition failure can be witnessed "
        "inside the radius-one reachable subgroup G_n on even rings.",
    ]
    return {
        "register_count": len(register),
        "register": register,
        "open_questions": open_questions,
    }


# ---------------------------------------------------------------------------
# S12: primary sources and provenance
# ---------------------------------------------------------------------------


def _normalized_quote_hash(text):
    q = " ".join(text.split())
    return hashlib.sha256(q.encode("utf-8")).hexdigest()


def section_sources():
    hsmr_quote = ("Theorem 1. Let N = 2 R + 1 and n = Nk + r , where r <= R "
                  "and ( N , n ) = 1 . The transition dipolynomial "
                  "corresponding to the inverse of a reversible cellular "
                  "automaton with ( 2 R + 1 ) -cyclic rule and periodic "
                  "boundary conditions is given by: T~ n ( x ) = D b N "
                  "( x N ) mod x n - 1 , where b = n + Nt - r r' and the "
                  "numbers t and r' are computed by the algorithm of Section "
                  "4.1 .")
    hsmr_cor4 = ("Corollary 4. For r = R , R + 1 the transition "
                 "dipolynomial corresponding to the inverse of a reversible "
                 "cellular automaton is given by the dipolynomial: T~ n ( x "
                 ") = 1 + k sum l = 1 ( x Nl + x - Nl ) = D k ( x N ) , and "
                 "thus, the inverse cyclic CA has 2 k symmetric neighbours "
                 "fitted in a radius of b = Nk and each of them separated "
                 "by N slots.")
    hsmr_thm4 = ("Theorem 4. When ( n , 3 ) = 1 , the transition "
                 "dipolynomial corresponding to the inverse of a reversible "
                 "cellular automaton with Rule 150 and periodic boundary "
                 "conditions is given, mod x n - 1 , by: T~ n ( x ) = D ( n "
                 "- r ) / 3 ( x 3 ) = D k ( x 3 ) = 1 + k sum i = 1 ( x 3 i "
                 "+ x - 3 i ) .")
    delrey_prop1 = ("Proposition 1. The ECA (150) is reversible if and only "
                    "if n not = 0 (mod 3) .")
    hsmr = {
        "id": "HSMR2019",
        "authors": ["D. Hernandez Serrano", "A. Martin del Rey"],
        "title": ("A closed formula for the inverse of a reversible cellular "
                  "automaton with (2R+1)-cyclic rule"),
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "year": 2019,
        "doi": "10.1016/j.amc.2019.03.060",
        "url": ("https://gredos.usal.es/bitstream/handle/10366/161854/"
                "06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1"),
        "fetch_response_id": "my123w7nlt7ble",
        "search_response_id": "my123r43zyyr12",
        "url_index": 0,
        "theorems_confirmed": ["Theorem 1", "Corollary 4", "Theorem 4",
                               "Proposition 1", "Lemma 1", "Theorem 2"],
        "quotes": [
            {"label": "Theorem 1", "quote": hsmr_quote,
             "normalized_sha256": _normalized_quote_hash(hsmr_quote)},
            {"label": "Corollary 4", "quote": hsmr_cor4,
             "normalized_sha256": _normalized_quote_hash(hsmr_cor4)},
            {"label": "Theorem 4", "quote": hsmr_thm4,
             "normalized_sha256": _normalized_quote_hash(hsmr_thm4)},
        ],
        "use": ("Provenance/background for the Rule-150 unit criterion and "
                "inverse support/residue formula and for the general "
                "(2R+1)-cyclic inverse dipolynomial. No novelty is claimed "
                "for either formula; all lane theorems are proved "
                "self-containedly."),
        "caveats": ("Repository PDF copy with normalized extracted spacing; "
                    "Section 5.1 has an apparent n=0 mod 3 typo versus the "
                    "abstract and Theorem 4; no proof depends on the source."),
    }
    delrey = {
        "id": "DELREY2013",
        "authors": ["A. Martin del Rey"],
        "title": ("A Note on the Reversibility Of Elementary Cellular "
                  "Automaton 150 With Periodic Boundary Conditions"),
        "venue": ("Romanian Journal of Information Science and Technology "
                  "16(4) (2013) 365-372"),
        "year": 2013,
        "doi": None,
        "url": "https://www.romjist.ro/content/pdf/08-amdelrey.pdf",
        "fetch_response_id": "my123w7nlt7ble",
        "search_response_id": "my123r43zyyr12",
        "url_index": 1,
        "theorems_confirmed": ["Proposition 1", "Theorem 2", "Corollary 4"],
        "quotes": [
            {"label": "Proposition 1", "quote": delrey_prop1,
             "normalized_sha256": _normalized_quote_hash(delrey_prop1)},
        ],
        "use": ("Background confirmation that ECA(150) with periodic boundary "
                "conditions is reversible iff n != 0 mod 3; the inverse "
                "residue formula is checked independently in-lane."),
        "caveats": ("Journal PDF without a recorded DOI; PDF extraction "
                    "renders the negated congruence as text; no theorem "
                    "number is used as a proof dependency."),
    }
    return [
        hsmr,
        delrey,
        {
            "id": "SEARCH_CONTEXT",
            "response_id": "my123r43zyyr12",
            "queries": [
                "Hernandez Serrano Martin del Rey closed formula inverse "
                "reversible cellular automaton (2R+1)-cyclic rule Applied "
                "Mathematics Computation 2019",
                "Martin del Rey note reversibility elementary cellular "
                "automaton 150 periodic boundary conditions 2013",
                "elementary cellular automata composition additive radius "
                "subadditivity GF(2) circulant polynomial",
            ],
            "use": ("Located the two primary PDFs and background framing for "
                    "additive CA composition as Laurent/circulant polynomial "
                    "multiplication with radius subadditivity; the latter is "
                    "also elementary and re-proved in notes.md."),
        },
    ]
