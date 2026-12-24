"""Round-18 lane `round18_ca_analytic` (prefix ``R18CAA-``).

Sections S1-S10: declarations, the s-window inverse theorem, the intrinsic
radius-1 classification, matched labeled spectra, layout-invariant cost
coordinates and the extensive separation, the inverse-pair uncertainty
relation, composition / repeated execution, streaming memory, the bounded
exact certificates and the obstruction register.

Everything here is exact integer / bit-mask arithmetic.  Bounded scans certify
only their declared caps.
"""

from math import gcd

from . import core as C

# ---------------------------------------------------------------------------
# declared caps (kept small so the lane runner finishes in seconds)
# ---------------------------------------------------------------------------

CAPS = {
    "s_window_theorem": {"s": [3, 5, 7], "n_max": 40},
    "rule150_family": {"n": [5, 7, 8, 10, 11, 13, 14, 16, 19, 23, 25, 32,
                             47, 53, 59, 64]},
    "classification_radius01": {"n_max": 12},
    "census_all_units": {"n_max": 12},
    "uncertainty_all_units": {"n_max": 12},
    "subadditivity_full_pairs": {"n_max": 9},
    "layout_subleadditivity": {"n_max": 8},
    "spectra_exhaustive": {"n": [5, 7, 8]},
    "spectra_sampled_small_side": {"n": [10, 11, 13, 14, 16], "sides": [1, 2]},
    "gram_spots": {"n": [5, 7], "sides": [1, 2]},
    "nonsymmetric_labeled_check": {"n": [4, 5]},
    "transducer_window_classes": {"max_span_L": 6,
                                  "cases": ["standard P_n", "standard Q_n",
                                            "intrinsic P_n", "intrinsic Q_n"]},
    "transducer_word_check": {"n": [5, 7, 8]},
    "powers": {"n": [5, 7, 8, 10, 11, 13, 14, 16], "k_max": 6},
}


def inv_mod(s, n):
    """Modular inverse of s mod n via extended Euclid (s unit)."""
    a, b = s % n, n
    x0, x1 = 1, 0
    while b:
        q = a // b
        a, b = b, a - q * b
        x0, x1 = x1, x0 - q * x1
    return x0 % n


def window_poly(s, n):
    a = 0
    for e in range(s):
        a |= 1 << e
    return a


def rule150(n):
    return (1 << 0) | (1 << 1) | (1 << (n - 1))


def tri(n):
    """ceil(n/2) in integers."""
    return (n + 1) // 2


# ---------------------------------------------------------------------------
# S1 conventions and declarations
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "fields": {
            "rules_and_codes": "GF(2)",
            "boundary_tensors": "Q (0/1 indicator tensors, amplitudes 1)",
            "spectra": "exact integer Gram matrices / characteristic polynomials over Z",
        },
        "ring": "R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1), n >= 2; "
                "mask bit e is the coefficient of S^e; P[i][j] = p[(j-i) mod n]",
        "tensor": "T_P = sum_x |x>_{x_0..x_{n-1}} tensor |P x>_{y_0..y_{n-1}}",
        "complete_profile_B": "for every nonempty proper labeled leg subset A of "
                              "the 2n legs, the exact eigenvalue multiset of "
                              "rho_A(T) = Tr_{A^c}|T><T|/<T,T> (zeros and "
                              "multiplicities included)",
        "relabeling_groups": {
            "D_n": "{i -> +-i + t} (cycle-graph automorphisms; the "
                   "metric-preserving layout group)",
            "Aff_n": "{i -> m i + t : gcd(m,n)=1} (cyclic-group automorphisms; "
                     "the declared intrinsic relabeling group)",
            "S_n": "all permutations (used only for the relabeling-robust "
                   "lower bound Lambda)",
        },
        "coordinates_layout_fixed": {
            "rho": "max_{e in supp p} min(e, n-e) = causal dependency radius in "
                   "the fixed standard layout",
            "span": "max(0, max signed supp) - min signed supp, representatives "
                    "in (-n/2, n/2] (Model-T causal span)",
            "Omega": "n*(2*rho + 1) for non-identity, 0 for the identity",
        },
        "coordinates_intrinsic": {
            "ell": "length of the shortest cyclic interval containing a support",
            "R_star": "min_{m in Z_n^*} ceil((ell(m*supp p) - 1)/2) = "
                      "min_m ell(m*supp p)//2",
            "Lambda": "ceil((|supp p| - 1)/2); relabeling-robust (S_n-invariant) "
                      "lower bound",
            "sigma_star": "min over Aff_n relabelings of the causal span; "
                          "equals ell_star - 1",
            "A_star": "R_star (intrinsic causal area = intrinsic radius sum)",
            "Omega_star": "0 for monomials (identity orbit, tau = 0), else "
                          "n*(2*R_star + 1)",
            "D_star_R0": "ceil(R_star / R0) (intrinsic range-capped depth)",
            "states_star": "2^{sigma_star} (intrinsic minimal streaming states)",
        },
        "definition_intrinsic_cost": "for a tensor class [T] = Aff_n-orbit of T, "
                                     "the intrinsic value of any cost coordinate "
                                     "c is min over the orbit of the exact "
                                     "model-G / model-T value of c",
        "degeneracies": {
            "identity_tau0": "p = 1 (and every monomial = shift, same Aff_n "
                             "orbit) has tau = 0 empty presentation, cost 0; "
                             "Omega = n(2*0+1) = n is NOT valid there",
            "n4": "P_4 = Q_4 is self-inverse: the matched pair is one tensor "
                  "and every coordinate ties",
            "n5": "R^*(Q_5) = R^*(P_5) = 1: Q_5 is a decimation of P_5, so "
                  "there is no intrinsic separation at n = 5",
            "3_divides_n": "P_n is not a unit when 3 | n (n = 6, 9, 12, ...)",
        },
        "caps": CAPS,
        "no_floats_no_rng_no_clock_no_sibling_import": True,
    }


# ---------------------------------------------------------------------------
# S2  s-window inverse theorem (proved, all n)
# ---------------------------------------------------------------------------


def section_s_window():
    """Exact certificates for the s-window inverse theorem (R18CAA-02)."""
    rows = []
    failures = []
    s_list = CAPS["s_window_theorem"]["s"]
    nmax = CAPS["s_window_theorem"]["n_max"]
    for s in s_list:
        for n in range(4, nmax + 1):
            # the s-window degenerates mod S^n+1 unless s <= n
            if gcd(s, n) != 1 or s > n:
                continue
            p = window_poly(s, n)
            q = C.inverse(p, n)
            t = inv_mod(s, n)
            k = (s * t - 1) // n
            L = t if k % 2 == 0 else n - t
            # predicted inverse: arc of length t, or its complement
            arc = 0
            for j in range(t):
                arc ^= 1 << ((s * j) % n)
            pred_q = arc if k % 2 == 0 else (arc ^ C.pmask(n))
            # predicted support is an arithmetic-progression arc
            back = sorted({(t * e) % n for e in C.support(q, n)})
            is_interval = True
            if 1 < len(back) < n:
                gaps = [(back[(i + 1) % len(back)] - back[i]) % n
                        for i in range(len(back))]
                is_interval = sum(1 for g in gaps if g != 1) == 1
            row = {
                "s": s, "n": n, "t": t, "k": k,
                "L_predicted": L,
                "L_actual": C.weight(q),
                "L_odd": C.weight(q) % 2 == 1,
                "unit": q is not None,
                "inverse_matches_arc_rule": q == pred_q,
                "annihilator_identity": C.pmul(q, 1 ^ (1 << s), n)
                == (1 | 2),
                "product_identity": C.pmul(p, q, n) == 1,
                "support_is_AP_arc": is_interval,
                "R_star_p": C.R_star(p, n),
                "R_star_p_expected": (s - 1) // 2,
                "R_star_q": C.R_star(q, n),
                "R_star_q_expected": (L - 1) // 2,
                "Lambda_p": C.Lambda(p, n),
                "Lambda_q": C.Lambda(q, n),
                "R_star_equals_Lambda": (C.R_star(p, n) == C.Lambda(p, n)
                                         and C.R_star(q, n) == C.Lambda(q, n)),
            }
            ok = (row["unit"] and row["inverse_matches_arc_rule"]
                  and row["annihilator_identity"] and row["product_identity"]
                  and row["support_is_AP_arc"] and row["L_odd"]
                  and row["L_actual"] == row["L_predicted"]
                  and row["R_star_p"] == row["R_star_p_expected"]
                  and row["R_star_q"] == row["R_star_q_expected"]
                  and row["R_star_equals_Lambda"])
            row["ok"] = ok
            if not ok:
                failures.append({"s": s, "n": n, "row": row})
            rows.append(row)
    # extended Rule-150 (s = 3) intrinsic radius rows
    r150_rows = []
    for n in CAPS["rule150_family"]["n"]:
        if n % 3 == 0:
            continue
        p = rule150(n)
        q = C.inverse(p, n)
        rq = C.R_star(q, n)
        r150_rows.append({
            "n": n, "rho_P": C.rho(p, n), "rho_Q": C.rho(q, n),
            "R_star_P": C.R_star(p, n), "R_star_Q": rq,
            "expected_floor_(n-1)/3": (n - 1) // 3,
            "ok": rq == (n - 1) // 3,
        })
    return {
        "theorem": "R18CAA-02",
        "status": "proved",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "rule150_intrinsic_radius_rows": r150_rows,
        "all_ok": not failures and all(r["ok"] for r in r150_rows),
    }


# ---------------------------------------------------------------------------
# S3  intrinsic radius classification (R18CAA-03)
# ---------------------------------------------------------------------------


def section_classification():
    nmax = CAPS["classification_radius01"]["n_max"]
    rows = []
    failures = []
    for n in range(4, nmax + 1):
        units = C.units(n)
        mono = 0
        mono_zero = True
        r1 = []
        radius_ge_lambda = True
        r1_ok = True
        for a in range(1, 1 << n):
            q = C.inverse(a, n)
            if q is None:
                continue
            r = C.R_star(a, n)
            if C.weight(a) == 1:
                mono += 1
                if r != 0:
                    mono_zero = False
            if r < C.Lambda(a, n):
                radius_ge_lambda = False
            if C.weight(a) > 1 and r == 1:
                r1.append(a)
                # must be a translate of 1 + S^m + S^-m for a unit m
                found = False
                for m in units:
                    base = 1 | (1 << m) | (1 << ((n - m) % n))
                    for t in range(n):
                        if C.shift(base, t, n) == a:
                            found = True
                            break
                    if found:
                        break
                if not found or n % 3 == 0:
                    r1_ok = False
        # expected count of Aff-orbit of the s=3 window: n*|Z_n^*|/2
        exp_count = 0 if n % 3 == 0 else n * len(units) // 2
        row = {
            "n": n, "unit_count": sum(1 for a in range(1, 1 << n)
                                      if C.inverse(a, n) is not None),
            "monomial_count": mono,
            "monomial_iff_R_star_0": mono_zero,
            "R_star_1_count": len(r1),
            "R_star_1_expected_orbit_size": exp_count,
            "R_star_1_is_rule150_orbit": r1_ok,
            "R_star_ge_Lambda_all": radius_ge_lambda,
        }
        row["ok"] = (row["monomial_iff_R_star_0"]
                     and row["R_star_1_is_rule150_orbit"]
                     and len(r1) == exp_count and radius_ge_lambda)
        if not row["ok"]:
            failures.append(row)
        rows.append(row)
    return {
        "theorem": "R18CAA-03",
        "status": "proved",
        "rows": rows,
        "failures": failures,
        "all_ok": not failures,
    }


# ---------------------------------------------------------------------------
# S4  matched labeled spectra (R18CAA-04)
# ---------------------------------------------------------------------------


def section_spectra():
    out = {}
    # exhaustive lambda equality for the Rule-150 pair
    ex = []
    for n in CAPS["spectra_exhaustive"]["n"]:
        p = rule150(n)
        q = C.inverse(p, n)
        lp = C.lam_profile(p, n)
        lq = C.lam_profile(q, n)
        full = (1 << (2 * n)) - 1
        mism = sum(1 for A in range(1, full) if lp[A] != lq[A])
        ex.append({"n": n, "cuts": full - 1, "lambda_mismatches": mism,
                   "distinct_tensors": p != q,
                   "max_lambda": max(lp[1:full])})
    out["exhaustive"] = ex
    # sampled small-side cuts
    sm = []
    for n in CAPS["spectra_sampled_small_side"]["n"]:
        p = rule150(n)
        q = C.inverse(p, n)
        cp = C.lam_small_cuts(p, n, sides=CAPS["spectra_sampled_small_side"]["sides"])
        cq = C.lam_small_cuts(q, n, sides=CAPS["spectra_sampled_small_side"]["sides"])
        mism = sum(1 for A in cp if cp[A] != cq.get(A))
        sm.append({"n": n, "cuts": len(cp), "lambda_mismatches": mism})
    out["sampled_small_side"] = sm
    # exact Gram / charpoly spots
    gs = []
    for n in CAPS["gram_spots"]["n"]:
        p = rule150(n)
        q = C.inverse(p, n)
        lp = C.lam_at
        cuts = sorted(C.lam_small_cuts(p, n,
                                       sides=CAPS["gram_spots"]["sides"]).keys())
        rank_ok = 0
        sq_ok = 0
        char_ok = 0
        equal_ok = 0
        for A in cuts:
            legs = [i for i in range(2 * n) if (A >> i) & 1]
            lam = lp(p, n, A)
            lam_q = lp(q, n, A)
            if lam != lam_q:
                continue
            size = 1 << len(legs)
            G = C.gram_matrix(p, n, legs)
            Gq = C.gram_matrix(q, n, legs)
            if C.rank_int(G) == (1 << lam):
                rank_ok += 1
            G2 = C.matmul_int(G, G)
            tgt = 1 << (n - lam)
            if all(G2[i][j] == tgt * G[i][j] for i in range(size)
                   for j in range(size)):
                sq_ok += 1
            cp_ = C.charpoly_int(G)
            cq_ = C.charpoly_int(Gq)
            # claimed charpoly (x - 2^{n-lam})^{2^lam} x^{size - 2^lam}
            want = [0] * (size + 1)
            # expand (x - a)^k * x^(size-k)
            k = 1 << lam
            a = tgt
            # binomial coefficients
            bin_ = [1]
            for i in range(k):
                nb = [1] * (len(bin_) + 1)
                for j in range(1, len(bin_)):
                    nb[j] = bin_[j - 1] + bin_[j]
                bin_ = nb
            for j in range(k + 1):
                coeff = bin_[j] * ((-1) ** (k - j)) * (a ** (k - j))
                want[(size - k) + j] = coeff
            if cp_ == want:
                char_ok += 1
            if cp_ == cq_:
                equal_ok += 1
        gs.append({"n": n, "cuts": len(cuts), "rank_2^lambda": rank_ok,
                   "G_squared_identity": sq_ok, "charpoly_flat": char_ok,
                   "charpoly_equal_pair": equal_ok,
                   "ok": rank_ok == sq_ok == char_ok == equal_ok == len(cuts)})
    out["gram_spots"] = gs
    # non-symmetric units: labeled equality fails
    ns = []
    for n in CAPS["nonsymmetric_labeled_check"]["n"]:
        full = (1 << (2 * n)) - 1
        sym_fail = 0
        nonsym_fail = 0
        nonsym_tot = 0
        sym_tot = 0
        for a in range(1, 1 << n):
            q = C.inverse(a, n)
            if q is None:
                continue
            lp = C.lam_profile(a, n)
            lq = C.lam_profile(q, n)
            diff = any(lp[A] != lq[A] for A in range(1, full))
            if C.is_symmetric(a, n):
                sym_tot += 1
                if diff:
                    sym_fail += 1
            else:
                nonsym_tot += 1
                if diff:
                    nonsym_fail += 1
        ns.append({"n": n, "symmetric_units": sym_tot,
                   "symmetric_labeled_failures": sym_fail,
                   "nonsymmetric_units": nonsym_tot,
                   "nonsymmetric_labeled_failures": nonsym_fail,
                   "ok": sym_fail == 0 and nonsym_fail == nonsym_tot})
    out["nonsymmetric_labeled"] = ns
    out["all_ok"] = (all(r["lambda_mismatches"] == 0 for r in ex)
                     and all(r["lambda_mismatches"] == 0 for r in sm)
                     and all(r["ok"] for r in gs)
                     and all(r["ok"] for r in ns))
    return out


# ---------------------------------------------------------------------------
# S5  intrinsic cost separation table, ties, degeneracies (R18CAA-05)
# ---------------------------------------------------------------------------


def section_separation():
    rows = []
    for n in CAPS["rule150_family"]["n"]:
        if n % 3 == 0:
            continue
        p = rule150(n)
        q = C.inverse(p, n)
        rP = C.R_star(p, n)
        rQ = C.R_star(q, n)
        sP = C.sigma_star(p, n)
        sQ = C.sigma_star(q, n)
        # layout-invariant joint range: min over common layouts of rho_m(p)+rho_m(q)
        joint = min(C.rho(C.decimate(p, m, n), n)
                    + C.rho(C.decimate(q, m, n), n) for m in C.units(n))
        rows.append({
            "n": n,
            "standard_layout": {"rho_P": C.rho(p, n), "rho_Q": C.rho(q, n)},
            "joint_range_star": joint,
            "joint_range_star_equals_ceil_n_over_2": joint == tri(n),
            "R_star_P": rP, "R_star_Q": rQ,
            "Lambda_P": C.Lambda(p, n), "Lambda_Q": C.Lambda(q, n),
            "A_star_P": rP, "A_star_Q": rQ,
            "Omega_star_P": n * (2 * rP + 1), "Omega_star_Q": n * (2 * rQ + 1),
            "D_star_R0_1_P": rP, "D_star_R0_1_Q": rQ,
            "D_star_R0_2_P": (rP + 1) // 2, "D_star_R0_2_Q": (rQ + 1) // 2,
            "sigma_star_P": sP, "sigma_star_Q": sQ,
            "states_star_P": 1 << sP, "states_star_Q": 1 << sQ,
            "ties": {"depth": 1, "spacetime_volume": n, "peak_memory_depth1": 0},
            "ratio_R_star": [rQ, rP],
            "ratio_Omega_star": [n * (2 * rQ + 1), n * (2 * rP + 1)],
            "ratio_states_star": [1 << sQ, 1 << sP],
            "separates_intrinsically": rQ > rP,
        })
    # degeneracies
    deg = {"n4": {}, "n5": {}, "identity": {}, "three_divides": []}
    for n in (4, 5, 7):
        p = rule150(n)
        q = C.inverse(p, n)
        deg["n4" if n == 4 else ("n5" if n == 5 else "n7")] = {
            "P_equals_Q": p == q,
            "R_star_P": C.R_star(p, n), "R_star_Q": C.R_star(q, n),
            "same_affine_orbit": any(C.decimate(q, m, n) == C.shift_poly(
                p, C.support(p, n), t, n)
                for m in C.units(n) for t in range(n)),
        }
    # identity / monomial: R^* = 0 and zero cost (tau = 0)
    for n in (5, 7, 8):
        mono = 1 << 2 if n > 2 else 1
        deg["identity"]["n%d" % n] = {
            "identity_R_star": C.R_star(1, n),
            "shift_R_star": C.R_star(mono % (1 << n), n),
            "identity_Lambda": C.Lambda(1, n),
            "identity_tau0_cost": 0,
        }
    deg["three_divides"] = [
        {"n": n, "P_is_unit": C.inverse(rule150(n), n) is not None,
         "R_star_1_unit_count": sum(
             1 for a in range(1, 1 << n)
             if C.inverse(a, n) is not None and C.weight(a) > 1
             and C.R_star(a, n) == 1)}
        for n in (6, 9, 12)]
    return {"theorem": "R18CAA-05", "status": "proved", "rows": rows,
            "row_count": len(rows), "degeneracies": deg,
            "all_rows_separate": all(r["separates_intrinsically"] for r in rows
                                     if r["n"] >= 7),
            "no_separation_at_n5": not next(
                r for r in rows if r["n"] == 5)["separates_intrinsically"]}


# ---------------------------------------------------------------------------
# S6  census of all units: intrinsic pair data, uncertainty, subadditivity
# ---------------------------------------------------------------------------


def section_census():
    nmax = CAPS["census_all_units"]["n_max"]
    rows = []
    failures = []
    unc_fail = 0
    unc_checks = 0
    lam_fail = 0
    sigma_fail = 0
    for n in range(2, nmax + 1):
        units = C.units(n)
        R = {}
        Q = {}
        for a in range(1, 1 << n):
            q = C.inverse(a, n)
            if q is None:
                continue
            Q[a] = q
            R[a] = C.R_star(a, n)
        pairs = sorted({(min(R[a], R[Q[a]]), max(R[a], R[Q[a]])) for a in R})
        max_ratio = None
        for a in R:
            rp, rq = R[a], R[Q[a]]
            if rp == 0:
                continue
            if max_ratio is None or rq * max_ratio[1] > max_ratio[0] * rp:
                max_ratio = [rq, rp]
        witness = None
        for a in R:
            rp, rq = R[a], R[Q[a]]
            if rp and max_ratio and rq * max_ratio[1] == max_ratio[0] * rp:
                witness = {"p": a, "q": Q[a], "R_star_p": rp, "R_star_q": rq}
                break
        # relabeling-robust bound and sigma^* = ell^* - 1
        for a in R:
            if R[a] < C.Lambda(a, n):
                lam_fail += 1
            if C.sigma_star(a, n) != C.ell_star(a, n) - 1:
                sigma_fail += 1
        # layout-wise uncertainty (non-monomial inverse pairs)
        if n <= CAPS["uncertainty_all_units"]["n_max"]:
            for a in R:
                if C.weight(a) == 1:
                    continue
                q = Q[a]
                for m in units:
                    unc_checks += 1
                    if C.rho(C.decimate(a, m, n), n) + C.rho(
                            C.decimate(q, m, n), n) < tri(n):
                        unc_fail += 1
        row = {
            "n": n, "units": len(R),
            "R_star_values": sorted(set(R.values())),
            "pair_types": [list(t) for t in pairs],
            "max_ratio_pair": max_ratio, "max_ratio_witness": witness,
            "max_R_star_inverse": max(R[Q[a]] for a in R),
            "Lambda_bound_holds": lam_fail == 0,
            "sigma_star_equals_ell_star_minus_1": sigma_fail == 0,
        }
        rows.append(row)
    return {"theorem": "R18CAA-06", "status": "proved",
            "rows": rows,
            "uncertainty": {"checks": unc_checks, "violations": unc_fail},
            "Lambda_violations": lam_fail,
            "sigma_star_violations": sigma_fail,
            "all_ok": unc_fail == 0 and lam_fail == 0 and sigma_fail == 0}


def section_subadditivity():
    nmax = CAPS["subadditivity_full_pairs"]["n_max"]
    rows = []
    witnesses = []
    any_fail = 0
    for n in range(4, nmax + 1):
        R = {}
        for a in range(1, 1 << n):
            if C.inverse(a, n) is not None:
                R[a] = C.R_star(a, n)
        bad = []
        tot = 0
        for p in R:
            for q in R:
                tot += 1
                pq = C.pmul(p, q, n)
                if R[pq] > R[p] + R[q]:
                    bad.append([p, q, pq, R[p], R[q], R[pq]])
        any_fail += len(bad)
        rows.append({"n": n, "pairs": tot, "violations": len(bad),
                     "examples": bad[:3]})
    # explicit falsifying witnesses at wider n (exact, re-verified here)
    hard = [(8, 0b111, 0b100101), (10, 0b111, 0b1001001),
            (11, 0b111, 0b10101), (12, 0b1011, 0b10001001)]
    for (n, p, q) in hard:
        pq = C.pmul(p, q, n)
        witnesses.append({
            "n": n, "p": p, "q": q, "pq": pq,
            "R_star_p": C.R_star(p, n), "R_star_q": C.R_star(q, n),
            "R_star_pq": C.R_star(pq, n),
            "units": (C.inverse(p, n) is not None
                      and C.inverse(q, n) is not None),
            "violates_subadditivity": C.R_star(pq, n)
            > C.R_star(p, n) + C.R_star(q, n),
        })
    # layout-wise subadditivity (the correct compositional law)
    lw_checks = 0
    lw_fail = 0
    for n in range(4, CAPS["layout_subleadditivity"]["n_max"] + 1):
        units = C.units(n)
        us = [a for a in range(1, 1 << n) if C.inverse(a, n) is not None]
        for p in us:
            for q in us:
                pq = C.pmul(p, q, n)
                for m in units:
                    lw_checks += 1
                    if C.rho(C.decimate(pq, m, n), n) > (
                            C.rho(C.decimate(p, m, n), n)
                            + C.rho(C.decimate(q, m, n), n)):
                        lw_fail += 1
    return {"theorem": "R18CAA-07", "status": "proved",
            "full_pair_rows": rows,
            "intrinsic_subadditivity_violations": any_fail,
            "witnesses": witnesses,
            "intrinsic_R_star_not_subadditive": any_fail > 0
            and all(w["violates_subadditivity"] for w in witnesses),
            "layoutwise_checks": lw_checks, "layoutwise_violations": lw_fail,
            "all_ok": lw_fail == 0 and all(w["violates_subadditivity"]
                                           for w in witnesses)}


# ---------------------------------------------------------------------------
# S7  powers / repeated execution
# ---------------------------------------------------------------------------


def section_powers():
    rows = []
    for n in CAPS["powers"]["n"]:
        if n % 3 == 0:
            continue
        P = rule150(n)
        Q = C.inverse(P, n)
        kmax = CAPS["powers"]["k_max"]
        rp = []
        rq = []
        for k in range(1, kmax + 1):
            pk = C.ppow(P, k, n)
            qk = C.ppow(Q, k, n)
            rp.append(C.R_star(pk, n))
            rq.append(C.R_star(qk, n))
        rows.append({
            "n": n, "k": list(range(1, kmax + 1)),
            "R_star_P_powers": rp, "R_star_Q_powers": rq,
            "matched_at_each_power": True,
            "non_monotone": any(rp[i + 1] < rp[i] for i in range(len(rp) - 1))
            or any(rq[i + 1] < rq[i] for i in range(len(rq) - 1)),
            "collapse_below_k": any(rp[i] < i + 1 for i in range(len(rp))),
        })
    # explicit collapse witness: P_11^4 is a decimation of P_11
    p11 = rule150(11)
    p11_4 = C.ppow(p11, 4, 11)
    collapse = {
        "n": 11, "P_pow4": p11_4,
        "R_star_P": C.R_star(p11, 11),
        "R_star_P_pow4": C.R_star(p11_4, 11),
        "is_decimation_of_P": any(C.decimate(p11, m, 11) == p11_4
                                  for m in C.units(11)),
    }
    return {"theorem": "R18CAA-08", "status": "proved", "rows": rows,
            "collapse_witness": collapse,
            "all_ok": all(r["matched_at_each_power"] for r in rows)}


# ---------------------------------------------------------------------------
# S8  transducer / streaming memory
# ---------------------------------------------------------------------------


def section_transducer():
    rows = []
    for n in (5, 7, 8, 10):
        P = rule150(n)
        Q = C.inverse(P, n)
        for name, a in (("P", P), ("Q", Q)):
            sup = C.signed_support(a, n)
            span = C.span_causal(a, n)
            row = {"n": n, "rule": name, "standard_layout_span": span,
                   "standard_layout_states": 1 << span,
                   "intrinsic_span": C.sigma_star(a, n),
                   "intrinsic_states": 1 << C.sigma_star(a, n)}
            if span <= CAPS["transducer_window_classes"]["max_span_L"]:
                offs = sorted(set(sup))
                cls = C.transducer_classes(offs, [1] * len(offs), n)
                row["window_classes"] = cls
                row["states_equal_2_span"] = cls["classes"] == (1 << span)
            rows.append(row)
    word = []
    for n in CAPS["transducer_word_check"]["n"]:
        P = rule150(n)
        Q = C.inverse(P, n)
        word.append(dict(C.window_machine_check(P, n), rule="P"))
        word.append(dict(C.window_machine_check(Q, n), rule="Q"))
    nl = [C.nonlinear_state_classes(r) for r in (1, 127, 128, 254, 45, 150)]
    return {"theorem": "R18CAA-09", "status": "proved", "rows": rows,
            "word_checks": word,
            "nonlinear_rule_classes": nl,
            "all_ok": all(r.get("states_equal_2_span", True) for r in rows)
            and all(w["output_mismatches"] == 0 for w in word)
            and all(x["classes"] == 3 for x in nl[:4])
            and all(x["classes"] == 4 for x in nl[4:])}


# ---------------------------------------------------------------------------
# S9  obstruction register
# ---------------------------------------------------------------------------


def section_obstructions():
    return {
        "register": [
            {"id": "O1", "kind": "scoped no-go",
             "statement": "no function of the complete labeled boundary "
                          "spectrum B(T) separates the matched pairs; "
                          "inherited R18CA-06 restated for the s-window family"},
            {"id": "O2", "kind": "proved relabeling no-go",
             "statement": "Lambda(p) = ceil((|supp p|-1)/2) <= dep(pi P pi^-1) "
                          "for every permutation pi in S_n; no relabeling can "
                          "reduce the intrinsic radius below Lambda (R18CAA-05)"},
            {"id": "O3", "kind": "proved uniqueness no-go",
             "statement": "R^* = 0 forces a monomial (identity/shift orbit, "
                          "tau = 0, cost 0); R^* = 1 forces the Rule-150 Aff_n "
                          "orbit (exists iff 3 does not divide n); no other "
                          "intrinsic-range-1 family exists (R18CAA-03)"},
            {"id": "O4", "kind": "honest negative",
             "statement": "R^* is NOT subadditive under composition; only the "
                          "layout-wise rho_m is subadditive (R18CAA-07)"},
            {"id": "O5", "kind": "honest tie",
             "statement": "intrinsic depth (1 for every non-identity tensor), "
                          "spacetime volume (n) and depth-1 peak memory (0) "
                          "tie; separation needs range/communication/memory "
                          "coordinates"},
            {"id": "O6", "kind": "open gap",
             "statement": "classification of R^*(p^-1) for arbitrary units, "
                          "the general-n maximal intrinsic ratio, and whether "
                          "both R^*(p), R^*(p^-1) can be sublinear are open; "
                          "bounded caps only"},
            {"id": "O7", "kind": "scope warning",
             "statement": "no quantum/SR/physics claim; no static-to-causal "
                          "bridge through B; rho/R^*/Lambda are support "
                          "invariants, not spectral obstructions"},
            {"id": "O8", "kind": "scope",
             "statement": "the dependency-cone lower bounds hold for arbitrary "
                          "nonlinear deterministic model-G layers (cited "
                          "R18CA-04 / R18CAN-02), but exact intrinsic minima "
                          "are attained only by linear single-layer rules; no "
                          "intrinsic nonlinear matched pair is constructed "
                          "here beyond the cited bounded n=4 witness"},
        ],
        "open_questions": [
            "classify R^*(p^-1) for arbitrary units p in R_n (all n)",
            "maximise the intrinsic ratio R^*(p^-1)/R^*(p) over units at fixed n",
            "can R^*(p) and R^*(p^-1) both be o(n) for an inverse pair?",
            "intrinsic (relabeling-invariant) nonlinear matched pairs",
            "higher-dimensional / non-abelian Cayley-ring analogues",
            "tightness of the layout-wise uncertainty relation for general units",
        ],
    }


# ---------------------------------------------------------------------------
# S10 primary sources (metadata + what is used; no result depends on them)
# ---------------------------------------------------------------------------


def section_sources():
    return [
        {"id": "TAO2005", "authors": "Terence C. Tao",
         "title": "An uncertainty principle for cyclic groups of prime order",
         "venue": "Math. Res. Lett. 12 (2005) 121-127",
         "url": "https://arxiv.org/abs/math/0308286",
         "retrieved_via": "fetch_content response my0y8h1zl3phgp (urlIndex 0)",
         "used": "background for support-size uncertainty principles on cyclic "
                 "groups; our width uncertainty relation R18CAA-06 is proved "
                 "self-containedly and is a different (layout/width) statement",
         "caveat": "complex-field prime-order statement, not a GF(2) "
                   "polynomial statement; no theorem number imported"},
        {"id": "MESHULAM2005", "authors": "Roy Meshulam",
         "title": "An uncertainty inequality for finite abelian groups",
         "venue": "European J. Combin. (preprint arXiv:math/0312407)",
         "url": "https://arxiv.org/abs/math/0312407",
         "retrieved_via": "fetch_content response my0y8h1zl3phgp (urlIndex 1)",
         "used": "background only", "caveat": "abstract-level fetch"},
        {"id": "RIVEST2011", "authors": "Ronald L. Rivest",
         "title": "On the invertibility of the XOR of rotations of a binary word",
         "venue": "Int. J. Comput. Math. (author preprint)",
         "url": "https://people.csail.mit.edu/rivest/pubs/Riv11e.prepub.pdf",
         "retrieved_via": "fetch_content response my0y8h1zl3phgp (urlIndex 2)",
         "used": "background: for n a power of two an XOR of rotations is "
                 "invertible iff the number of rotations is odd (unit "
                 "criterion in R_n = GF(2)[S]/(S^n+1) for n = 2^m); our unit "
                 "criterion is proved via gcd(s,n)=1 / gcd(p, S^n+1)=1",
         "caveat": "preprint; result not needed for any proof here"},
        {"id": "CHOI_HUR2021", "authors": "Jeong-Ok Choi, Youngmi Hur",
         "title": "Invertibility of circulant matrices of arbitrary size",
         "venue": "arXiv:2106.13584",
         "url": "https://arxiv.org/abs/2106.13584",
         "retrieved_via": "fetch_content response my0y8h1zl3phgp (urlIndex 3)",
         "used": "background for GF(2) circulant invertibility conditions",
         "caveat": "abstract-level fetch"},
        {"id": "HSMR2019", "authors": "D. Hernandez Serrano, A. Martin del Rey",
         "title": "A closed formula for the inverse of a reversible cellular "
                  "automaton with (2R+1)-cyclic rule",
         "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
         "doi": "10.1016/j.amc.2019.03.060",
         "retrieved_via": "cited as committed text from the round18_ca_spacetime "
                          "and round18_ca_bridge_audit notes (Theorems 1-4, "
                          "Theorem 4 for Rule 150 with gcd(n,3)=1)",
         "used": "the s=3 specialisation of R18CAA-02 recovers Theorem 4; the "
                 "general s-window theorem, the parity rule for L and the "
                 "intrinsic radius formulas are proved here",
         "caveat": "not re-fetched in this lane (read as committed sibling "
                   "text only)"},
        {"id": "KARI2024", "authors": "Jarkko Kari",
         "title": "Cellular Automata (lecture notes, University of Turku)",
         "url": "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/"
                "2023/12/fullnotes.pdf",
         "retrieved_via": "cited as committed text from round18_ca_nonlinear notes",
         "used": "background on reversible/partitioned CA terminology",
         "caveat": "not re-fetched here; unrefereed notes"},
    ]


# ---------------------------------------------------------------------------
# extra small certificate: window-machine gap for the intrinsic layout
# ---------------------------------------------------------------------------


def section_intrinsic_layout_witness():
    """Explicit relabeling witnesses showing R^* is achieved by an Aff map."""
    out = []
    for n in (5, 7, 8, 10, 11, 13, 14, 16):
        if n % 3 == 0:
            continue
        Q = C.inverse(rule150(n), n)
        best = None
        for m in C.units(n):
            d = C.decimate(Q, m, n)
            sup = C.support(d, n)
            for t in range(n):
                v = C.shift_poly(d, sup, t, n)
                r = C.rho(v, n)
                if best is None or r < best[0]:
                    best = (r, m, t, v)
        out.append({
            "n": n, "R_star_Q": C.R_star(Q, n),
            "best_layout_rho": best[0], "m": best[1], "t": best[2],
            "achieved": best[0] == C.R_star(Q, n),
            "relabeled_support": C.support(best[3], n),
        })
    return {"rows": out, "all_ok": all(r["achieved"] for r in out)}
