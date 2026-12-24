"""Round-18 Wave-8 lane `round18_ca_intrinsic2` (prefix ``R18CI2-``).

Sections:
  S1 declarations, refined coordinates (R_circ vs R_tw), caps
  S2 coordinate census and monomial formulas
  S3 s-window / AP-arc pair certificates (R_circ = R_tw on the family)
  S4 dilation functor: all-n embedded s-window pairs, Sigma^* scaling, spectra
  S5 intrinsic radius 1 classification and inverse radius
  S6 width-uncertainty sharpness census and communication-volume uncertainty
  S7 composition: non-subadditivity of every minimized/S_n-robust coordinate
  S8 repeated execution / Frobenius powers (all-n formula for P_n^{2^a})
  S9 range-capped intrinsic coordinates and the capped separation
  S10 obstruction register, sources

All arithmetic is exact Python integer / bit mask arithmetic.  Bounded scans
certify only their declared caps.
"""

from math import gcd

from . import core as C

# ---------------------------------------------------------------------------
# declared caps (small, deterministic; lane runner finishes in seconds)
# ---------------------------------------------------------------------------

CAPS = {
    "coordinate_census": {"n_max": 10},
    "s_window_family": {"s": [3, 5, 7], "n_max": 40},
    "rule150_n_list": [5, 7, 8, 10, 11, 13, 14, 16, 19, 23, 25, 32,
                       47, 53, 59, 64],
    "dilation": {"n_max": 60},
    "dilation_general_s": {"s": [3, 5, 7], "d_max": 16, "m_list": [2, 3]},
    "dilation_spectra": {"n": [12, 15, 20, 21, 24, 30],
                         "sides_small": [1, 2], "n_small_side2_max": 16},
    "radius1_census": {"n_max": 12},
    "uncertainty_min_table": {"n_min": 4, "n_max": 24},
    "uncertainty_all_units_checks": {"n_max": 10},
    "composition_exhaustive": {"n_max": 8},
    "composition_witness_n": [8, 10, 11, 12],
    "composition_positive_bounds": {"n_max": 9},
    "powers_table": {"n": [5, 7, 8, 10, 11, 13, 14, 16], "k_max": 6},
    "frobenius_formula": {
        "n_list": [5, 7, 8, 10, 11, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26,
                   32, 40, 47, 53, 59, 64],
        "a_max": 6,
    },
    "sigma_census": {"n_max": 10},
    "range_capped_n": [5, 7, 8, 10, 11, 13, 14, 16, 19, 23, 25, 32,
                       47, 53, 59, 64],
}


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------


def inv_mod(s, n):
    a, b = s % n, n
    x0, x1 = 1, 0
    while b:
        q = a // b
        a, b = b, a - q * b
        x0, x1 = x1, x0 - q * x1
    return x0 % n


def rule150_centered(n):
    """Symmetric Rule-150 mask 1 + S + S^{-1} in R_n."""
    return 1 | (1 << 1) | (1 << (n - 1))


def window_poly(s, n):
    a = 0
    for e in range(s):
        a |= 1 << e
    return a


def centered_window(s, n):
    k = (s - 1) // 2
    a = 0
    for e in range(-k, k + 1):
        a |= 1 << (e % n)
    return a


def tri(n):
    """ceil(n/2) in integers."""
    return (n + 1) // 2


def Sigma_star_pair(p, q, n):
    """min over common layouts m in U_n of rho(phi_m p) + rho(phi_m q)."""
    return min(C.rho(C.decimate(p, m, n), n)
               + C.rho(C.decimate(q, m, n), n) for m in C.units(n))


# ---------------------------------------------------------------------------
# S1 conventions and declarations
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "fields": {
            "rules_and_codes": "GF(2)",
            "boundary_tensors": "Q (0/1 indicator tensors, amplitudes 1)",
            "arithmetic": "Python int bit masks, math.gcd, exact extended "
                          "Euclid over GF(2)[S], exact integer enumeration",
        },
        "ring": "R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1), n >= 2; "
                "mask bit e is the coefficient of S^e; P[i][j] = p[(j-i) mod n]",
        "tensor": "T_P = sum_x |x>_{x_0..x_{n-1}} tensor |P x>_{y_0..y_{n-1}}",
        "model_G_costs": "declared deterministic layered translation-invariant "
                         "Boolean CA presentations on the n-ring; exact "
                         "integer costs tau, R, Sigma, A=R*tau, Omega=n*(2*Sigma"
                         "+tau), V=n*tau, peak memory n if tau>=2 else 0 "
                         "(inherited R18CA/R18CAA declarations, cited as prose)",
        "complete_profile_B": "for every nonempty proper labeled leg subset A "
                              "of the 2n legs, the exact eigenvalue multiset "
                              "of rho_A(T)=Tr_{A^c}|T><T|/<T,T>",
        "relabeling_groups": {
            "U_n": "(Z/n)^* unit decimations phi_m(S^e)=S^(m e) (ring "
                   "automorphisms; true tensor-orbit cell relabelings)",
            "Aff_n": "{i -> m i + t : m in U_n, t in Z_n}; translation part "
                     "acts trivially on circulant P by conjugation and "
                     "corresponds to an output-leg shift S^t of the rule",
            "S_n": "all cell permutations (used only for Lambda)",
        },
        "coordinates": {
            "rho": "max_{e in supp p} min(e, n-e) = causal dependency radius "
                   "of T_p in the fixed standard layout (rho(1)=0)",
            "R_circ": "min_{m in U_n} rho(phi_m(p)) = untwisted intrinsic "
                      "one-layer range = exact minimum causal radius over the "
                      "cell-relabeling orbit of T_p",
            "R_tw": "min_{m in U_n, t in Z_n} rho(S^t phi_m(p)) = "
                    "min_{m in U_n} ell(m*supp p)//2 = boundary-shift twisted "
                    "intrinsic range; equals the committed R18CAA R^*",
            "Lambda": "ceil((|supp p|-1)/2) = weight//2; invariant under all "
                      "of S_n (relabeling-robust lower bound)",
            "ell": "length (number of cells) of the shortest cyclic interval "
                   "containing a support; ell^* = min_m ell(m*supp p)",
            "sigma": "min over Aff_n (m,t) of the Model-T causal span "
                     "max(0,max signed)-min signed; sigma^* = ell^* - 1 "
                     "(certified for units n<=10)",
            "range_capped": {
                "D_star_R0_lower": "ceil(R_circ / R0)",
                "V_star_R0_lower": "n * ceil(R_circ / R0)",
                "Omega_star_R0_lower": "n * (2*R_circ + ceil(R_circ / R0))",
                "A_star_R0": "lower bound A >= R_circ for every R0 >= 1; "
                             "attained as A = R_circ (single layer of radius "
                             "R_circ) when R_circ <= R0; attainment for "
                             "R0 < R_circ is open (not claimed)",
            },
            "monomials": "for p = S^t: R_circ(S^t)=gcd(t,n) (0 if t=0), "
                         "R_tw(S^t)=0; only the identity p=1 has an empty "
                         "tau=0 presentation with all costs 0 in the "
                         "untwisted coordinate",
        },
        "dilation": "for d | n, M=n/d, phi_M(S^e)=S^(M e) is a ring "
                    "endomorphism R_n -> R_n and phi_M(S^d+1)=S^n+1; lifts "
                    "every polynomial identity mod S^d+1 to mod S^n+1",
        "uncertainty": {
            "width": "rho(phi_m p) + rho(phi_m q) >= ceil(n/2) for every "
                     "non-monomial inverse pair and every m in U_n (inherited "
                     "R18CAA-06, re-stated)",
            "common_layout": "Sigma^*(p,q) = min_m (rho_m(p)+rho_m(q))",
            "communication_volume": "Omega_m(p)+Omega_m(q) >= "
                                    "n*(2*ceil(n/2)+2) in any common layout",
        },
        "caps": CAPS,
        "no_floats_no_rng_no_clock_no_sibling_import": True,
        "startup_web_search_response_id": "my0zfjuy5h6hbh",
        "startup_fetch_response_id": "my0zfpf0cs3dw8",
    }


# ---------------------------------------------------------------------------
# S2 coordinate census: R_circ vs R_tw, Lambda, monomial formulas
# ---------------------------------------------------------------------------


def section_coordinates():
    rows = []
    failures = []
    for n in range(4, CAPS["coordinate_census"]["n_max"] + 1):
        units = C.units(n)
        tot = 0
        order_ok = True
        twist_formula_ok = True
        nonmono_diff = []
        diff_count = 0
        monomial_ok = True
        for t in range(n):
            m = 1 << t
            if C.R_circ(m, n) != (gcd(t, n) if t else 0):
                monomial_ok = False
            if C.R_tw(m, n) != 0:
                monomial_ok = False
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None:
                continue
            tot += 1
            rc = C.R_circ(a, n)
            rt = C.R_tw(a, n)
            la = C.Lambda(a, n)
            r0 = C.rho(a, n)
            if not (la <= rt <= rc <= r0):
                order_ok = False
            if rt != min(C.rho(C.shift_poly(C.decimate(a, m, n),
                                            C.support(C.decimate(a, m, n), n),
                                            tt, n), n)
                         for m in units for tt in range(n)):
                twist_formula_ok = False
            if rc != rt:
                diff_count += 1
                if C.weight(a) > 1 and len(nonmono_diff) < 4:
                    nonmono_diff.append({"p": a, "R_circ": rc, "R_tw": rt,
                                         "weight": C.weight(a)})
        row = {
            "n": n, "units": tot,
            "order_Lambda_le_Rtw_le_Rcirc_le_rho": order_ok,
            "twist_formula_ok": twist_formula_ok,
            "monomial_formulas_ok": monomial_ok,
            "R_circ_ne_R_tw_count": diff_count,
            "nonmonomial_difference_examples": nonmono_diff,
        }
        row["ok"] = (order_ok and twist_formula_ok and monomial_ok)
        if not row["ok"]:
            failures.append(row)
        rows.append(row)
    return {"theorem": "R18CI2-02", "status": "proved+certified",
            "rows": rows, "failures": failures, "all_ok": not failures}


# ---------------------------------------------------------------------------
# S3 s-window / AP-arc certificates and R_circ = R_tw coincidence
# ---------------------------------------------------------------------------


def section_s_window():
    rows = []
    failures = []
    for s in CAPS["s_window_family"]["s"]:
        for n in range(max(4, s), CAPS["s_window_family"]["n_max"] + 1):
            if gcd(s, n) != 1 or s > n:
                continue
            ps = window_poly(s, n)
            t = inv_mod(s, n)
            k = (s * t - 1) // n
            L = t if k % 2 == 0 else n - t
            q = C.inverse(ps, n)
            arc = 0
            for j in range(t):
                arc ^= 1 << ((s * j) % n)
            pred_q = arc if k % 2 == 0 else (arc ^ C.pmask(n))
            pc = centered_window(s, n)
            qc = C.inverse(pc, n)
            # R_circ == R_tw on both sides of the centred pair
            pc_ok = (C.R_circ(pc, n) == C.R_tw(pc, n) == (s - 1) // 2)
            qc_ok = (C.R_circ(qc, n) == C.R_tw(qc, n) == (L - 1) // 2)
            row = {
                "s": s, "n": n, "t": t, "k": k, "k_parity": k % 2,
                "L_predicted": L, "L_actual": C.weight(q),
                "unit": q is not None,
                "inverse_matches_arc_or_complement": q == pred_q,
                "complement_uses_full_mask": q == pred_q,
                "product_identity": C.pmul(ps, q, n) == 1,
                "annihilator_identity": C.pmul(q, 1 ^ (1 << s), n) == 3,
                "R_tw_p": C.R_tw(pc, n),
                "R_tw_q": C.R_tw(qc, n),
                "R_circ_p": C.R_circ(pc, n),
                "R_circ_q": C.R_circ(qc, n),
                "R_circ_equals_R_tw": pc_ok and qc_ok,
            }
            ok = (row["unit"] and row["inverse_matches_arc_or_complement"]
                  and row["product_identity"] and row["annihilator_identity"]
                  and row["L_actual"] == row["L_predicted"]
                  and row["R_tw_p"] == (s - 1) // 2
                  and row["R_tw_q"] == (L - 1) // 2
                  and row["R_circ_equals_R_tw"])
            row["ok"] = ok
            if not ok:
                failures.append(row)
            rows.append(row)
    r150 = []
    for n in CAPS["rule150_n_list"]:
        if n % 3 == 0:
            continue
        p = rule150_centered(n)
        q = C.inverse(p, n)
        rp = C.R_circ(p, n)
        rq = C.R_circ(q, n)
        r150.append({
            "n": n, "R_circ_P": rp, "R_tw_P": C.R_tw(p, n),
            "R_circ_Q": rq, "R_tw_Q": C.R_tw(q, n),
            "expected_P": 1, "expected_Q": (n - 1) // 3,
            "ok": (rp == 1 and rq == (n - 1) // 3
                   and C.R_tw(p, n) == rp and C.R_tw(q, n) == rq),
        })
    return {
        "theorem": "R18CI2-03 (s-window coincidence; HSMR2019 Theorem 1 "
                   "covers the inverse polynomial)",
        "status": "proved+certified",
        "rows": rows, "row_count": len(rows), "failures": failures,
        "rule150_rows": r150,
        "all_ok": not failures and all(r["ok"] for r in r150),
    }


# ---------------------------------------------------------------------------
# S4 dilation functor: all-n embedded s-window pairs + Sigma^* scaling
# ---------------------------------------------------------------------------


def section_dilation():
    rows = []
    failures = []
    nmax = CAPS["dilation"]["n_max"]
    for n in range(4, nmax + 1):
        for d in C.divisors(n):
            if d < 4 or d % 3 == 0:
                continue
            M = n // d
            pd = rule150_centered(d)
            qd = C.inverse(pd, d)
            P = C.dilate_from(pd, d, n)
            Q = C.dilate_from(qd, d, n)
            kd = (d - 1) // 3
            rcP = C.R_circ(P, n)
            rtP = C.R_tw(P, n)
            rcQ = C.R_circ(Q, n)
            rtQ = C.R_tw(Q, n)
            ellP = C.ell_star(P, n)
            ellQ = C.ell_star(Q, n)
            sig_d = Sigma_star_pair(pd, qd, d)
            sig_n = Sigma_star_pair(P, Q, n)
            row = {
                "n": n, "d": d, "M": M, "k_d": kd,
                "inverse_identity": C.pmul(P, Q, n) == 1,
                "P_symmetric": C.is_symmetric(P, n),
                "Q_symmetric": C.is_symmetric(Q, n),
                "R_circ_P": rcP, "R_tw_P": rtP,
                "R_circ_Q": rcQ, "R_tw_Q": rtQ,
                "expected_P": M, "expected_Q": M * kd,
                "ell_star_P": ellP, "ell_star_Q": ellQ,
                "ell_star_P_expected": 2 * M + 1,
                "ell_star_Q_expected": 2 * M * kd + 1,
                "Sigma_star_d": sig_d, "Sigma_star_n": sig_n,
                "Sigma_star_scaling": sig_n == M * sig_d,
                "Sigma_star_equals_ceil_n_over_2": sig_n == tri(n),
                "equality_predicted": M * tri(d) == tri(n),
            }
            ok = (row["inverse_identity"] and row["P_symmetric"]
                  and row["Q_symmetric"]
                  and rcP == rtP == M and rcQ == rtQ == M * kd
                  and ellP == 2 * M + 1 and ellQ == 2 * M * kd + 1
                  and row["Sigma_star_scaling"]
                  and (row["Sigma_star_equals_ceil_n_over_2"]
                       == row["equality_predicted"]))
            row["ok"] = ok
            if not ok:
                failures.append(row)
            rows.append(row)
    # general s-window dilation check (R_tw and ell^* formulas)
    gen = []
    for s in CAPS["dilation_general_s"]["s"]:
        for d in range(max(4, s), CAPS["dilation_general_s"]["d_max"] + 1):
            if gcd(s, d) != 1 or d % 3 == 0:
                continue
            pd = centered_window(s, d)
            qd = C.inverse(pd, d)
            if qd is None:
                continue
            for M in CAPS["dilation_general_s"]["m_list"]:
                n = d * M
                P = C.dilate_from(pd, d, n)
                Q = C.dilate_from(qd, d, n)
                ld = C.ell_star(pd, d)
                lqd = C.ell_star(qd, d)
                row = {
                    "s": s, "d": d, "M": M, "n": n,
                    "inverse_identity": C.pmul(P, Q, n) == 1,
                    "ell_star_P": C.ell_star(P, n),
                    "ell_star_P_expected": M * (ld - 1) + 1,
                    "ell_star_Q": C.ell_star(Q, n),
                    "ell_star_Q_expected": M * (lqd - 1) + 1,
                    "R_tw_P": C.R_tw(P, n),
                    "R_tw_P_expected": (M * (ld - 1) + 1) // 2,
                    "R_tw_Q": C.R_tw(Q, n),
                    "R_tw_Q_expected": (M * (lqd - 1) + 1) // 2,
                }
                row["ok"] = (row["inverse_identity"]
                             and row["ell_star_P"] == row["ell_star_P_expected"]
                             and row["ell_star_Q"] == row["ell_star_Q_expected"]
                             and row["R_tw_P"] == row["R_tw_P_expected"]
                             and row["R_tw_Q"] == row["R_tw_Q_expected"])
                if not row["ok"]:
                    failures.append(row)
                gen.append(row)
    # matched complete labeled spectra on sampled small-side cuts
    spec = []
    for n in CAPS["dilation_spectra"]["n"]:
        d = None
        for cand in C.divisors(n):
            if cand >= 4 and cand % 3 != 0 and cand < n:
                d = cand
        if d is None:
            continue
        M = n // d
        P = C.dilate_from(rule150_centered(d), d, n)
        Q = C.dilate_from(C.inverse(rule150_centered(d), d), d, n)
        sides = CAPS["dilation_spectra"]["sides_small"]
        if n > CAPS["dilation_spectra"]["n_small_side2_max"]:
            sides = [1]
        cp = C.lam_small_cuts(P, n, sides=sides)
        cq = C.lam_small_cuts(Q, n, sides=sides)
        mism = sum(1 for A in cp if cp[A] != cq.get(A))
        spec.append({"n": n, "d": d, "M": M, "sides": list(sides),
                     "cuts": len(cp), "lambda_mismatches": mism,
                     "ok": mism == 0})
        if mism:
            failures.append({"spectra": spec[-1]})
    # maximal dilation ratio per n
    ratios = []
    for n in range(4, nmax + 1):
        dmax = C.three_coprime_part(n)
        best = max([r["k_d"] for r in rows if r["n"] == n] or [0])
        pred = (dmax - 1) // 3 if dmax >= 4 else 0
        ratios.append({"n": n, "d_max": dmax, "max_k_d": best,
                       "predicted": pred, "ok": best == pred})
    return {
        "theorem": "R18CI2-04", "status": "proved+certified",
        "rows": rows, "general_s_rows": gen, "spectra_rows": spec,
        "max_ratio_rows": ratios, "failures": failures,
        "all_ok": not failures and all(r["ok"] for r in ratios),
    }


# ---------------------------------------------------------------------------
# S5 intrinsic radius 1 classification and inverse radius
# ---------------------------------------------------------------------------


def section_radius1():
    rows = []
    failures = []
    nmax = CAPS["radius1_census"]["n_max"]
    for n in range(4, nmax + 1):
        units = C.units(n)
        rcirc1 = []
        rtw1 = []
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None or C.weight(a) == 1:
                continue
            if C.R_circ(a, n) == 1:
                rcirc1.append(a)
            if C.R_tw(a, n) == 1:
                rtw1.append(a)
        exp_c = set()
        exp_tw = set()
        if n % 3 != 0:
            for m in units:
                base = 1 | (1 << m) | (1 << ((n - m) % n))
                exp_c.add(base)
                for t in range(n):
                    exp_tw.add(C.shift_poly(base, C.support(base, n), t, n))
        inv_ok = True
        for a in rcirc1:
            q = C.inverse(a, n)
            k = (n - 1) // 3
            if (C.R_circ(q, n) != k or C.R_tw(q, n) != k
                    or C.Lambda(q, n) != k):
                inv_ok = False
        pair_both_one = any(C.R_circ(C.inverse(a, n), n) == 1
                            for a in rcirc1)
        no_one_one = (not pair_both_one) if n >= 6 else True
        row = {
            "n": n,
            "R_circ_1_count": len(rcirc1),
            "R_circ_1_expected": len(exp_c),
            "R_circ_1_set_ok": sorted(rcirc1) == sorted(exp_c),
            "R_tw_1_count": len(rtw1),
            "R_tw_1_expected": len(exp_tw),
            "R_tw_1_set_ok": set(rtw1) == exp_tw,
            "inverse_radius_ok": inv_ok,
            "pair_both_1_exists": pair_both_one,
            "no_pair_both_1_for_n_ge_6": no_one_one,
            "exists": bool(rcirc1),
        }
        row["ok"] = (row["R_circ_1_set_ok"] and row["R_tw_1_set_ok"]
                     and row["inverse_radius_ok"] and no_one_one
                     and pair_both_one == (n in (4, 5))
                     and row["R_circ_1_count"] == row["R_circ_1_expected"]
                     and row["R_tw_1_count"] == row["R_tw_1_expected"])
        if not row["ok"]:
            failures.append(row)
        rows.append(row)
    deg = {}
    for n in (4, 5):
        p = rule150_centered(n)
        q = C.inverse(p, n)
        deg["n%d" % n] = {
            "P_equals_Q": p == q,
            "R_circ_P": C.R_circ(p, n), "R_circ_Q": C.R_circ(q, n),
            "R_circ_sum": C.R_circ(p, n) + C.R_circ(q, n),
            "sum_equals_1_plus_floor": (C.R_circ(p, n) + C.R_circ(q, n)
                                        == 1 + (n - 1) // 3),
        }
    return {"theorem": "R18CI2-05", "status": "proved+certified",
            "rows": rows, "degeneracies": deg, "failures": failures,
            "all_ok": not failures}


# ---------------------------------------------------------------------------
# S6 uncertainty sharpness census and communication-volume uncertainty
# ---------------------------------------------------------------------------


def section_uncertainty():
    nmax = CAPS["uncertainty_min_table"]["n_max"]
    rows = []
    failures = []
    for n in range(CAPS["uncertainty_min_table"]["n_min"], nmax + 1):
        best, wit = C.common_uncertainty_min(n, n // 2)
        target = tri(n)
        row = {
            "n": n, "min_Sigma_star_over_all_pairs": best,
            "ceil_n_over_2": target, "gap": best - target,
            "equality_attained": best == target,
            "witness": wit,
        }
        if best < target:
            failures.append(row)
        rows.append(row)
    fails = [r["n"] for r in rows if not r["equality_attained"]]
    # communication-volume uncertainty: Omega_m(p)+Omega_m(q) >= n(2*ceil(n/2)+2)
    checks = 0
    viol = 0
    for n in range(4, CAPS["uncertainty_all_units_checks"]["n_max"] + 1):
        bound = n * (2 * tri(n) + 2)
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None or C.weight(a) == 1:
                continue
            q = C.inverse(a, n)
            for m in C.units(n):
                checks += 1
                lhs = (n * (2 * C.rho(C.decimate(a, m, n), n) + 1)
                       + n * (2 * C.rho(C.decimate(q, m, n), n) + 1))
                if lhs < bound:
                    viol += 1
    # sharpness rows (Rule 150 standard layout and dilation n=12)
    sharp = []
    for n in CAPS["rule150_n_list"]:
        if n % 3 == 0:
            continue
        p = rule150_centered(n)
        q = C.inverse(p, n)
        lhs = (n * (2 * C.rho(p, n) + 1)
               + n * (2 * C.rho(q, n) + 1))
        sharp.append({"n": n, "lhs": lhs,
                      "bound": n * (2 * tri(n) + 2),
                      "attained": lhs == n * (2 * tri(n) + 2)})
    # dilation equality rows: n = M*d with d even, 4<=d, 3 not | d
    dil_eq = []
    for n in range(4, 61):
        if n % 3 != 0:
            continue
        dmax = C.three_coprime_part(n)
        pred = dmax >= 4 and dmax % 2 == 0
        if not pred:
            continue
        d = dmax
        M = n // d
        P = C.dilate_from(rule150_centered(d), d, n)
        Q = C.dilate_from(C.inverse(rule150_centered(d), d), d, n)
        val = Sigma_star_pair(P, Q, n)
        dil_eq.append({"n": n, "d": d, "M": M, "Sigma_star": val,
                       "ceil_n_over_2": tri(n),
                       "attained": val == tri(n)})
    ok = (not failures and viol == 0
          and all(s["attained"] for s in sharp)
          and all(d["attained"] for d in dil_eq))
    return {"theorem": "R18CI2-06", "status": "proved+bounded-certificate",
            "min_table_rows": rows, "failures": fails,
            "failure_count": len(fails),
            "communication_volume_checks": checks, "violations": viol,
            "communication_volume_bound_formula":
                "n*(2*ceil(n/2)+2) = n(n+2) even, n(n+3) odd",
            "sharpness_rows": sharp, "dilation_equality_rows": dil_eq,
            "all_ok": ok}


# ---------------------------------------------------------------------------
# S7 composition: non-subadditivity of intrinsic and robust coordinates
# ---------------------------------------------------------------------------


def section_composition():
    ex = []
    for n in range(4, CAPS["composition_exhaustive"]["n_max"] + 1):
        units = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
        fn = {"R_circ": C.R_circ, "R_tw": C.R_tw, "Lambda": C.Lambda,
              "sigma": C.sigma_star}
        cnt = {k: 0 for k in fn}
        cnt["Omega_circ"] = 0
        first = {}
        vals = {k: {a: f(a, n) for a in units} for k, f in fn.items()}
        for p in units:
            for q in units:
                pq = C.pmul(p, q, n)
                for k in fn:
                    v = vals[k]
                    if v[pq] > v[p] + v[q]:
                        cnt[k] += 1
                        if k not in first:
                            first[k] = {"p": p, "q": q, "pq": pq,
                                        "vp": v[p], "vq": v[q],
                                        "vpq": v[pq]}
                if pq != 1:
                    op = n * (2 * vals["R_circ"][pq] + 1)
                    os_ = (n * (2 * vals["R_circ"][p] + 1)
                           + n * (2 * vals["R_circ"][q] + 1))
                    if op > os_:
                        cnt["Omega_circ"] += 1
                        if "Omega_circ" not in first:
                            first["Omega_circ"] = {"p": p, "q": q, "pq": pq,
                                                   "Omega_pq": op,
                                                   "Omega_sum": os_}
        ex.append({"n": n, "pairs": len(units) ** 2, "violations": cnt,
                   "first": first})
    # explicit witnesses (all exact, re-verified here)
    spec = [
        ("universal_nonmonomial", 10, 7, 73),
        ("lambda_sigma", 8, 7, 37),
        ("Rcirc_Omega", 7, 2, 25),
        ("monomial_shift", 8, 2, 8),
    ]
    wits = []
    for (tag, n, p, q) in spec:
        pq = C.pmul(p, q, n)
        row = {
            "tag": tag, "n": n, "p": p, "q": q, "pq": pq,
            "weight_p": C.weight(p), "weight_q": C.weight(q),
            "weight_pq": C.weight(pq),
            "R_circ_p": C.R_circ(p, n), "R_circ_q": C.R_circ(q, n),
            "R_circ_pq": C.R_circ(pq, n),
            "R_tw_p": C.R_tw(p, n), "R_tw_q": C.R_tw(q, n),
            "R_tw_pq": C.R_tw(pq, n),
            "Lambda_p": C.Lambda(p, n), "Lambda_q": C.Lambda(q, n),
            "Lambda_pq": C.Lambda(pq, n),
            "rho_p": C.rho(p, n), "rho_q": C.rho(q, n),
            "rho_pq": C.rho(pq, n),
            "sigma_p": C.sigma_star(p, n), "sigma_q": C.sigma_star(q, n),
            "sigma_pq": C.sigma_star(pq, n),
            "Omega_circ_p": n * (2 * C.R_circ(p, n) + 1),
            "Omega_circ_q": n * (2 * C.R_circ(q, n) + 1),
            "Omega_circ_pq": n * (2 * C.R_circ(pq, n) + 1),
            "Omega_tw_p": n * (2 * C.R_tw(p, n) + 1),
            "Omega_tw_q": n * (2 * C.R_tw(q, n) + 1),
            "Omega_tw_pq": n * (2 * C.R_tw(pq, n) + 1),
        }
        row["R_circ_violation"] = (row["R_circ_pq"]
                                   > row["R_circ_p"] + row["R_circ_q"])
        row["R_tw_violation"] = (row["R_tw_pq"]
                                 > row["R_tw_p"] + row["R_tw_q"])
        row["Lambda_violation"] = (row["Lambda_pq"]
                                   > row["Lambda_p"] + row["Lambda_q"])
        row["sigma_violation"] = (row["sigma_pq"]
                                  > row["sigma_p"] + row["sigma_q"])
        row["Omega_circ_violation"] = (row["Omega_circ_pq"]
                                       > row["Omega_circ_p"]
                                       + row["Omega_circ_q"])
        row["Omega_tw_violation"] = (row["Omega_tw_pq"]
                                     > row["Omega_tw_p"]
                                     + row["Omega_tw_q"])
        wits.append(row)
    # positive support-product bounds (Lambda only; R_circ/R_tw have NO
    # weight-based upper bound: R_circ(S^4) = 4 > w//2 = 0 in R_8)
    pos_checks = 0
    pos_fail = 0
    for n in range(4, CAPS["composition_positive_bounds"]["n_max"] + 1):
        units = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
        la = {a: C.Lambda(a, n) for a in units}
        wt = {a: C.weight(a) for a in units}
        for p in units:
            for q in units:
                pq = C.pmul(p, q, n)
                pos_checks += 1
                if la[pq] > (wt[p] * wt[q]) // 2:
                    pos_fail += 1
                if la[pq] > ((2 * la[p] + 1) * (2 * la[q] + 1)) // 2:
                    pos_fail += 1
    # layout-wise subadditivity of rho_m
    lw_checks = 0
    lw_fail = 0
    for n in range(4, CAPS["composition_exhaustive"]["n_max"] + 1):
        units = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
        for p in units:
            for q in units:
                pq = C.pmul(p, q, n)
                for m in C.units(n):
                    lw_checks += 1
                    if C.rho(C.decimate(pq, m, n), n) > (
                            C.rho(C.decimate(p, m, n), n)
                            + C.rho(C.decimate(q, m, n), n)):
                        lw_fail += 1
    uni = wits[0]
    ok = (uni["R_circ_violation"] and uni["R_tw_violation"]
          and uni["Lambda_violation"] and uni["sigma_violation"]
          and uni["Omega_circ_violation"]
          and wits[1]["Lambda_violation"] and wits[1]["sigma_violation"]
          and wits[2]["R_circ_violation"] and wits[2]["Omega_circ_violation"]
          and wits[3]["R_circ_violation"]
          and pos_fail == 0 and lw_fail == 0)
    return {"theorem": "R18CI2-07", "status": "proved+bounded-certificate",
            "exhaustive_rows": ex, "witness_rows": wits,
            "positive_bound_checks": pos_checks,
            "positive_bound_failures": pos_fail,
            "weight_upper_bound_counterexample": {
                "n": 8, "p": 16, "mask": "S^4", "weight": 1,
                "R_circ": C.R_circ(16, 8), "weight_half": 0},
            "layoutwise_checks": lw_checks,
            "layoutwise_violations": lw_fail,
            "all_ok": ok}


# ---------------------------------------------------------------------------
# S8 repeated execution / Frobenius powers
# ---------------------------------------------------------------------------


def section_powers():
    frows = []
    failures = []
    for n in CAPS["frobenius_formula"]["n_list"]:
        if n % 3 == 0:
            continue
        e = C.valuation(n, 2)
        m_odd = n // (2 ** e)
        p = rule150_centered(n)
        q = C.inverse(p, n)
        row = {"n": n, "two_val": e, "odd_part": m_odd,
               "power_of_two": m_odd == 1, "a_rows": []}
        for a in range(CAPS["frobenius_formula"]["a_max"] + 1):
            k = 1 << a
            pk = C.ppow(p, k, n)
            # Frobenius identity check
            frob = 1 ^ (1 << (k % n)) ^ (1 << ((-k) % n))
            # P^{2^a} = 1 + S^{2^a} + S^{-2^a}
            frob_ok = (pk == frob)
            if m_odd == 1:
                pred = 0 if a >= e - 1 else (1 << a)
            else:
                pred = 1 << min(a, e)
            rc = C.R_circ(pk, n)
            rt = C.R_tw(pk, n)
            qk = C.ppow(q, k, n)
            qrc = C.R_circ(qk, n)
            qrt = C.R_tw(qk, n)
            q_pred = (n - 1) // 3 if n % 2 == 1 else None
            q_ok = (q_pred is None) or (qrc == qrt == q_pred)
            row["a_rows"].append({
                "a": a, "k": k, "frobenius_identity": frob_ok,
                "R_circ_P": rc, "R_tw_P": rt, "predicted_P": pred,
                "R_circ_Q": qrc, "R_tw_Q": qrt,
                "predicted_Q": q_pred, "Q_ok": q_ok,
                "P_ok": rc == rt == pred,
                "collapse_to_identity": pk == 1,
            })
            if not (frob_ok and rc == rt == pred and q_ok):
                failures.append({"n": n, "a": a})
        frows.append(row)
    # k <= 6 tables for the Rule-150 pair
    tab = []
    for n in CAPS["powers_table"]["n"]:
        if n % 3 == 0:
            continue
        p = rule150_centered(n)
        q = C.inverse(p, n)
        kmax = CAPS["powers_table"]["k_max"]
        rcp = []
        rtq = []
        for k in range(1, kmax + 1):
            pk = C.ppow(p, k, n)
            qk = C.ppow(q, k, n)
            rcp.append(C.R_circ(pk, n))
            rtq.append(C.R_circ(qk, n))
        tab.append({"n": n, "k": list(range(1, kmax + 1)),
                    "R_circ_P_powers": rcp,
                    "R_circ_Q_powers": rtq,
                    "non_monotone_P": any(rcp[i + 1] < rcp[i]
                                          for i in range(len(rcp) - 1)),
                    "non_monotone_Q": any(rtq[i + 1] < rtq[i]
                                          for i in range(len(rtq) - 1))})
    # collapse witness P_11^4 is a decimation of P_11
    p11 = rule150_centered(11)
    p11_4 = C.ppow(p11, 4, 11)
    collapse = {
        "n": 11, "P_pow4": p11_4,
        "R_circ_P": C.R_circ(p11, 11),
        "R_circ_P_pow4": C.R_circ(p11_4, 11),
        "is_decimation_of_P": any(C.decimate(p11, m, 11) == p11_4
                                  for m in C.units(11)),
    }
    return {"theorem": "R18CI2-08", "status": "proved+certified",
            "frobenius_rows": frows, "failures": failures,
            "power_table": tab, "collapse_witness": collapse,
            "all_ok": (not failures
                       and collapse["R_circ_P_pow4"] == 1
                       and collapse["is_decimation_of_P"])}


# ---------------------------------------------------------------------------
# S9 range-capped intrinsic coordinates
# ---------------------------------------------------------------------------


def section_range_capped():
    rows = []
    for n in CAPS["range_capped_n"]:
        if n % 3 == 0:
            continue
        p = rule150_centered(n)
        q = C.inverse(p, n)
        rp = C.R_circ(p, n)
        rq = C.R_circ(q, n)
        k = (n - 1) // 3
        assert rp == 1 and rq == k and rp == C.R_tw(p, n) and rq == C.R_tw(q, n)
        row = {
            "n": n, "R_P": rp, "R_Q": rq,
            "uncapped": {"depth_P": 1, "depth_Q": 1,
                         "spacetime_volume_P": n,
                         "spacetime_volume_Q": n,
                         "depth1_peak_memory": 0,
                         "ties": True},
            "capped_R0": {},
        }
        for R0 in (1, 2):
            dP_low = (rp + R0 - 1) // R0
            dQ_low = (rq + R0 - 1) // R0
            row["capped_R0"]["R0_%d" % R0] = {
                "D_lower_P": dP_low, "D_lower_Q": dQ_low,
                "D_exact_P": 1 if rp <= R0 else None,
                "V_lower_P": n * dP_low, "V_lower_Q": n * dQ_low,
                "Omega_lower_P": n * (2 * rp + dP_low),
                "Omega_lower_Q": n * (2 * rq + dQ_low),
                "Omega_exact_P": (n * (2 * rp + 1) if rp <= R0 else None),
                "separates_lower_bound": dQ_low > dP_low,
            }
        rows.append(row)
    return {
        "theorem": "R18CI2-09", "status": "proved (lower bounds; Q-side "
                                          "attainment open)",
        "rows": rows,
        "all_ok": all(r["uncapped"]["ties"] for r in rows)
        and all(r["capped_R0"]["R0_1"]["separates_lower_bound"]
                for r in rows if r["n"] >= 7),
    }


# ---------------------------------------------------------------------------
# S10 obstruction register, open questions, primary sources
# ---------------------------------------------------------------------------


def section_obstructions():
    return {
        "register": [
            {"id": "O1", "kind": "inherited no-go (cited R18CA-06)",
             "statement": "no function of the complete labeled boundary "
                          "spectrum B(T) separates matched pairs; all "
                          "coordinates below are support/geometry invariants"},
            {"id": "O2", "kind": "proved relabeling no-go",
             "statement": "Lambda(p) <= R_circ(p) and Lambda(p) <= R_tw(p) <= "
                          "R_circ(p) <= rho(p); no relabeling reduces the "
                          "causal dependency radius below Lambda"},
            {"id": "O3", "kind": "proved classification + correction",
             "statement": "R_circ(p)=1 iff p=1+S^m+S^(-m) (unit m), no "
                          "translate; R_tw(p)=1 iff a translate of such; both "
                          "exist iff 3 does not divide n; inverse radius is "
                          "floor((n-1)/3); no pair has both sides 1 for n>=6"},
            {"id": "O4", "kind": "bounded refutation of sharpness",
             "statement": "the width-uncertainty lower bound ceil(n/2) is NOT "
                          "attained at n in {6,9,15,18} (exact minima 4,6,9,10 "
                          "for n<=24); dilation gives an all-n equality family "
                          "for even d>=4, 3 not dividing d; n=21 attains "
                          "equality by a non-dilation pair; characterization "
                          "open"},
            {"id": "O5", "kind": "proved non-subadditivity (all coordinates)",
             "statement": "R_circ, R_tw, Lambda, Omega^* and sigma^*/states^* "
                          "all fail subadditivity under composition; only the "
                          "layout-wise rho_m is subadditive; positive "
                          "support-product laws survive"},
            {"id": "O6", "kind": "proved repeated-execution no-go",
             "statement": "for odd n, P_n^{2^a} and Q_n^{2^a} remain in the "
                          "same decimation orbits for all a: all intrinsic "
                          "coordinates are periodic along k=2^a; for n=2^e "
                          "P_n^{2^a}=1 for a>=e-1; no intrinsic linear "
                          "amplification theorem can hold"},
            {"id": "O7", "kind": "honest tie / capped separation",
             "statement": "uncapped depth (1), spacetime volume (n) and "
                          "depth-1 peak memory (0) tie; under a range cap R0 "
                          "the lower bounds n*ceil(R/R0) separate the "
                          "Rule-150 pair, with P-side attainment exact and "
                          "Q-side attainment open"},
            {"id": "O8", "kind": "scope warning",
             "statement": "no quantum/SR/physics claim; no static-to-causal "
                          "bridge through B; no nonlinear intrinsic matched "
                          "pair; no higher-dimensional/product-ring claim; "
                          "all bounded scans capped"},
        ],
        "open_questions": [
            "characterise all n where Sigma^* attains ceil(n/2) (bounded "
            "failures {6,9,15,18} up to 24; n=21 non-dilation equality)",
            "all-n formula for min over non-monomial inverse pairs of "
            "R_circ(p)+R_circ(p^-1) (Rule 150 not extremal at n=37, s=5 pair)",
            "complete classification of R_circ=2 and R_tw=2 masks and their "
            "inverse radii for all n",
            "exact range-capped depth D_R0 and spacetime volume V_R0 for Q_n "
            "(only lower bounds proved; single-layer depth 1 uncapped)",
            "closed form for R^*(P_n^k) at general k and even n",
            "higher-dimensional rings Z_n^d and product rings Z_a x Z_b "
            "(dilation/CRT structure)",
            "nonlinear / partitioned intrinsic matched pairs",
        ],
    }


def section_sources():
    return [
        {"id": "HSMR2019",
         "authors": "D. Hernandez Serrano, A. Martin del Rey",
         "title": "A closed formula for the inverse of a reversible cellular "
                  "automaton with (2R+1)-cyclic rule",
         "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
         "doi": "10.1016/j.amc.2019.03.060",
         "url": "https://gredos.usal.es/bitstream/handle/10366/161854/"
                "06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
         "retrieved_via": "fetch_content response my0zfpf0cs3dw8 (urlIndex 0, "
                          "full PDF text)",
         "theorems": {
             "Theorem 1": "For N=2R+1, n=Nk+r, r<=R, (N,n)=1, the inverse "
                          "transition dipolynomial is T~_n(x) = D^N_b(x^N) "
                          "mod x^n-1 with b=n+Nt-r r' from the CES algorithm "
                          "(general (2R+1)-cyclic rule inverse)",
             "Corollary 4": "for r=R,R+1: T~_n(x)=D_k(x^N)=1+sum_{l=1}^k"
                            "(x^{Nl}+x^{-Nl})",
             "Theorem 4": "when (n,3)=1, Rule 150 inverse is "
                          "D_{(n-r)/3}(x^3) = 1+sum_{i=1}^k(x^{3i}+x^{-3i})",
         },
         "used": "PRIOR-ART CORRECTION: Theorem 1 already gives a closed "
                 "formula for the inverse of every (2R+1)-cyclic rule, which "
                 "is our s-window p_s up to centering/translation. The "
                 "committed R18CAA novelty statement for the general s-window "
                 "inverse polynomial is narrowed accordingly; our new content "
                 "is the intrinsic radius/ell^* formulas, the R_circ/R_tw "
                 "coincidence, dilation, uncertainty sharpness and "
                 "composition/power results.",
         "caveat": "journal article, repository copy fetched in full; "
                   "Section 5.1 has an apparent n=0 mod 3 typo vs abstract/"
                   "Theorem 4 (n,3)=1; no proof here depends on the source"},
        {"id": "TAO2005", "authors": "Terence C. Tao",
         "title": "An uncertainty principle for cyclic groups of prime order",
         "venue": "Math. Res. Lett. 12 (2005) 121-127",
         "url": "https://arxiv.org/abs/math/0308286",
         "retrieved_via": "fetch_content response my0zfpf0cs3dw8 (urlIndex 1)",
         "used": "background only: complex Fourier support uncertainty; our "
                 "width/communication-volume relations are GF(2) inverse-unit "
                 "statements proved self-containedly; a naive support-product "
                 "bound |supp p||supp q| >= n is FALSE (n=12: 3*3=9<12)",
         "caveat": "complex field, prime order; no theorem imported"},
        {"id": "MOW1984",
         "authors": "O. Martin, A. M. Odlyzko, S. Wolfram",
         "title": "Algebraic Properties of Cellular Automata",
         "venue": "Comm. Math. Phys. 93(2) (1984) 219-258",
         "doi": "10.1007/BF01223745",
         "url": "https://content.wolfram.com/sw-publications/2020/07/"
                "algebraic-properties-cellular-automata.pdf",
         "retrieved_via": "web_search response my0zfjuy5h6hbh (queryIndex 0, "
                          "search snippets/metadata only; PDF exceeds the "
                          "20 MB fetch limit as recorded in the sibling lanes)",
         "used": "background for the GF(2)[x]/(x^n-1) polynomial "
                 "representation and gcd(f, x^n-1)=1 invertibility criterion; "
                 "all statements used here are proved self-containedly",
         "caveat": "snippet/metadata only, no theorem number claimed"},
        {"id": "RIVEST2011", "authors": "Ronald L. Rivest",
         "title": "On the invertibility of the XOR of rotations of a binary "
                  "word", "venue": "author preprint",
         "url": "https://people.csail.mit.edu/rivest/pubs/Riv11e.prepub.pdf",
         "retrieved_via": "cited as committed text from R18CAA sources; not "
                          "re-fetched here",
         "used": "background for odd-weight invertibility at n=2^m",
         "caveat": "preprint; no proof depends on it"},
        {"id": "HSMR_DELREY2013", "authors": "A. Martin del Rey",
         "title": "A Note on the Reversibility Of Elementary Cellular "
                  "Automaton 150 With Periodic Boundary Conditions",
         "venue": "Romanian J. Inform. Sci. Technol. 16(4) (2013) 365-372",
         "url": "https://www.romjist.ro/content/pdf/08-amdelrey.pdf",
         "retrieved_via": "web_search response my0zfjuy5h6hbh (queryIndex 2 "
                          "snippet)",
         "used": "background: ECA 150 reversible iff n != 0 mod 3",
         "caveat": "no DOI in the snippet; not fetched in full here"},
    ]
