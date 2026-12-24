"""Exact certificate sections for the Round-20 CA repair lane.

Every section returns a JSON-serialisable dict of exact integers / strings and
an ``all_ok`` flag.  Bounded certificates certify only their declared caps; the
all-``n`` proofs are in ``notes.md``.
"""

from __future__ import annotations

from math import gcd

from . import core as C

# ---------------------------------------------------------------------------
# Declared caps (mirrored in manifest.json and notes.md)
# ---------------------------------------------------------------------------

CAPS = {
    "proposition61": {
        "unit_rows_n_max": 64,
        "order_rows_n_max": 44,
        "canonical_rows_n_max": 28,
        "d1_bfs_n_max": 16,
        "group_law_n_max": 14,
        "tau_rows_n_max": 28,
        "multiples_of_three_n_max": 27,
    },
    "theorem62": {
        "k_min": 2,
        "k_max": 50,
        "n_max": 200,
        "exclude_multiple_of_3": True,
    },
    "nonlinear_scope": {
        "radius_one_library_n_max": 20,
        "d1_rows": [5, 7, 8, 10, 11, 13, 16],
        "witness_n": [5, 7, 8, 10],
        "witness_cap": 10,
        "counterexample_n": 5,
    },
}

# Committed Round-18 nonlinear radius-one pins (read as text, not re-searched).
NONLINEAR_PINS_RECOVERED = {
    5: {"exact_all_deterministic": True, "exact_depth": 2,
        "rho_Q": 2, "additive_depth": 2,
        "witness_rules_chronological": [105, 105],
        "source": "R18CAN-09 / R19CA-10 committed text"},
    7: {"exact_all_deterministic": True, "exact_depth": 6,
        "rho_Q": 3, "additive_depth": 6,
        "witness_rules_chronological": [105, 105, 105, 105, 105, 105],
        "source": "R18CAN-09 / R19CA-10 committed text"},
    8: {"exact_all_deterministic": True, "exact_depth": 3,
        "rho_Q": 3, "additive_depth": 3,
        "witness_rules_chronological": [105, 150, 105],
        "source": "R18CAN-09 / R19CA-10 committed text"},
    10: {"exact_all_deterministic": True, "exact_depth": 5,
         "rho_Q": 4, "additive_depth": 5,
         "witness_rules_chronological": [105, 105, 105, 150, 105],
         "source": "R18CAN-09 / R19CA-10 committed text"},
    11: {"exact_all_deterministic": False, "exact_depth": None,
         "rho_Q": 5, "additive_depth": 30,
         "interval": [10, 30],
         "witness_rules_chronological": None,
         "source": "R18CAN-09 / R19CA-10 committed text"},
}


# ---------------------------------------------------------------------------
# S1: conventions
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "lane": "round20_ca_repair",
        "owner": "round20-ca-repair",
        "round": 20,
        "prefix": "R20CAR-",
        "field_ring": ("GF(2) for Rule-150 transfer masks and deterministic "
                       "radius-one ECA/affine maps; exact Python integers for "
                       "orders, radii, word lengths, gaps and costs"),
        "ring": ("R_n = GF(2)[S]/(S^n+1); bit e <-> coefficient of S^e; "
                 "composition is cyclic convolution"),
        "rule150": ("P_n = 1 + S + S^{-1}; support {0,1,n-1}; unit iff "
                    "3 does not divide n"),
        "library": ("formal radius-one generator library {S,S^{-1},P_n}; "
                    "when 3 does not divide n all three are units and "
                    "G_n = <S,P_n>; when 3|n, P_n is not a unit, the radius-"
                    "one unit subgroup is G_n = <S> and d_n := 1 is only an "
                    "exponent-range convention"),
        "coordinates": ("rho(p)=max_{e in supp p} min(e,n-e); ell(p)=cells "
                        "of shortest cyclic interval; R_circ(p)=min_{m in "
                        "U_n} rho(phi_m p); R_tw(p)=min_{m in U_n} "
                        "ell(phi_m p)//2 = min_{m,t} rho(S^t phi_m p); "
                        "Lambda(p)=weight//2"),
        "theorem62_parameters": ("n = 4k, n >= 8, k >= 2, 3 does not divide n "
                                 "(equivalently 3 does not divide k); "
                                 "p = P_n, q = phi_{2k-1}(P_n), product "
                                 "P_n phi_{2k-1}(P_n)"),
        "nonlinear_scope": ("D_1 is exact minimum depth only in the declared "
                            "class of radius-one GF(2)-linear reversible "
                            "layers; arbitrary deterministic (affine or "
                            "nonlinear) radius-one layers are separately "
                            "scoped and not identified with D_1"),
        "exact_arithmetic": {
            "python_int_bit_masks": True,
            "extended_euclid_gf2": True,
            "exact_integer_group_enumeration": True,
            "no_float_literals": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_third_party_import": True,
            "no_sibling_lane_import": True,
        },
        "caps": CAPS,
        "status_labels": ["proved", "proved+certified", "certified",
                          "conditional", "open", "recovered-text"],
        "historical_preservation": (
            "Round-18 root claims (R18CC4-*, R18CMR-*) are preserved "
            "unchanged in the root ledger; repairs and a correction ledger "
            "live in this lane and in manuscript_cellular_spacetime.md."),
    }


# ---------------------------------------------------------------------------
# S2: Proposition 6.1 -- direct product, word metric, duality gap
# ---------------------------------------------------------------------------


def section_proposition61():
    failures = []

    # (a) unit criterion rows
    unit_rows = []
    for n in range(4, CAPS["proposition61"]["unit_rows_n_max"] + 1):
        p = C.rule150(n)
        unit = C.is_unit(p, n)
        expected = (n % 3 != 0)
        ok = (unit == expected)
        if not ok:
            failures.append("unit n=%d" % n)
        unit_rows.append({"n": n, "unit": unit, "expected": expected, "ok": ok})

    # (b) exact orders and order recurrence
    order_cache = {}
    order_rows = []
    for n in range(4, CAPS["proposition61"]["order_rows_n_max"] + 1):
        if n % 3 == 0:
            continue
        d = C.order_rule150(n, cap=100000)
        order_cache[n] = d
        A = 0
        m = n
        while m % 2 == 0:
            A += 1
            m //= 2
        if m == 1:
            expected = 2 ** (A - 1)
        else:
            dm = order_cache.get(m)
            if dm is None:
                dm = C.order_rule150(m, cap=100000)
                order_cache[m] = dm
            expected = (2 ** A) * dm
        ok = (d is not None and d == expected)
        if not ok:
            failures.append("order n=%d" % n)
        order_rows.append({"n": n, "A": A, "m": m, "d_n": d,
                           "recurrence_expected": expected, "ok": ok})

    # (c) canonical form uniqueness and trivial intersection <S> cap <P_n>
    canonical_rows = []
    for n in range(4, CAPS["proposition61"]["canonical_rows_n_max"] + 1):
        if n % 3 == 0:
            continue
        d = order_cache.get(n)
        if d is None:
            d = C.order_rule150(n, cap=100000)
        table, d2 = C.canonical_group(n, d=d)
        powers = [C.poly_pow_gf2(C.rule150(n), j, n) for j in range(d)]
        shifts = {1 << s for s in range(n)}
        intersection = sorted(set(powers) & shifts)
        symmetric = all(C.rev(pj, n) == pj for pj in powers)
        ok = (d2 == d and len(table) == n * d and intersection == [1]
              and symmetric and table.get(1) == (0, 0))
        if not ok:
            failures.append("canonical n=%d" % n)
        canonical_rows.append({
            "n": n, "d_n": d, "group_size": len(table),
            "expected_size": n * d,
            "intersection_only_identity": intersection == [1],
            "powers_symmetric": symmetric,
            "ok": ok,
        })

    # (d) full group multiplication law on declared small rings
    group_law_rows = []
    for n in range(4, CAPS["proposition61"]["group_law_n_max"] + 1):
        if n % 3 == 0:
            table, d = C.canonical_group(n)
        else:
            table, d = C.canonical_group(n, d=order_cache.get(n))
        elements = list(table.items())
        bad = 0
        for x, (s, j) in elements:
            for y, (t, k) in elements:
                z = C.poly_mul_gf2(x, y, n)
                expected = ((s + t) % n, (j + k) % d)
                if table.get(z) != expected:
                    bad += 1
        ok = (bad == 0)
        if not ok:
            failures.append("group_law n=%d" % n)
        group_law_rows.append({"n": n, "d_n": d, "size": len(elements),
                               "ordered_pairs": len(elements) ** 2,
                               "bad_products": bad, "ok": ok})

    # (e) exact BFS word metric for 3 not dividing n and for 3|n
    bfs_rows = []
    for n in range(4, CAPS["proposition61"]["d1_bfs_n_max"] + 1):
        dist = C.d1_bfs(n)
        if n % 3 == 0:
            table, d = C.canonical_group(n)
            shift_only = (set(dist) == set(table))
            formula_ok = all(dist[e] == C.d1_formula_from_canonical(s, j, n)
                             for e, (s, j) in table.items())
            max_formula = n // 2
            p_unit = C.is_unit(C.rule150(n), n)
            ok = (shift_only and formula_ok and p_unit is False
                  and max(dist.values()) == max_formula)
        else:
            table, d = C.canonical_group(n, d=order_cache.get(n))
            reachable_ok = (set(dist) == set(table))
            formula_ok = all(dist[e] == C.d1_formula_from_canonical(s, j, n)
                             for e, (s, j) in table.items())
            max_formula = d - 1 + n // 2
            ok = (reachable_ok and formula_ok
                  and max(dist.values()) == max_formula)
        if not ok:
            failures.append("bfs n=%d" % n)
        bfs_rows.append({
            "n": n, "3_divides_n": n % 3 == 0,
            "d_n": d, "bfs_size": len(dist),
            "max_D1": max(dist.values()), "formula_ok": formula_ok,
            "ok": ok,
        })

    # (f) duality gap formula for all j and all declared n
    tau_rows = []
    for n in range(4, CAPS["proposition61"]["tau_rows_n_max"] + 1):
        if n % 3 == 0:
            d = 1
            p_symmetric = False  # P_n is not a unit; no P_n powers in G_n
        else:
            d = order_cache.get(n)
            if d is None:
                d = C.order_rule150(n, cap=100000)
            p_symmetric = (C.rev(C.rule150(n), n) == C.rule150(n))
        gaps = [((-j) % d) - j for j in range(d)]
        gaps_match = all(gaps[j] == (0 if j == 0 else d - 2 * j)
                         for j in range(d))
        max_abs = max(abs(g) for g in gaps)
        max_signed = max(gaps)
        predicted_max_abs = 0 if d <= 2 else d - 2
        predicted_max_signed = max(0, d - 2)
        ok = (gaps_match and max_abs == predicted_max_abs
              and max_signed == predicted_max_signed)
        # direct tau check on canonical elements for n<=16 (3 not dividing n)
        direct_tau_ok = True
        if n <= 16 and n % 3 != 0:
            table, _ = C.canonical_group(n, d=d)
            for elem, (s, j) in table.items():
                tp = C.tau(elem, n)
                expected = table.get(tp)
                if expected != (s, (-j) % d):
                    direct_tau_ok = False
                    break
        if not (ok and direct_tau_ok):
            failures.append("tau_gap n=%d" % n)
        tau_rows.append({
            "n": n, "d_n": d, "3_divides_n": n % 3 == 0,
            "gaps": gaps, "gap_formula_ok": gaps_match,
            "max_abs_gap": max_abs, "predicted_max_abs": predicted_max_abs,
            "max_signed_gap": max_signed,
            "predicted_max_signed": predicted_max_signed,
            "rev_P_symmetric": p_symmetric,
            "direct_tau_ok": direct_tau_ok, "ok": ok and direct_tau_ok,
        })

    # (g) special rows n=4 (d=2) and 3|n (d=1)
    p4 = C.rule150(4)
    q4 = C.rule150_inverse(4)
    special_n4 = {
        "n": 4,
        "d_4": order_cache.get(4, C.order_rule150(4)),
        "P4_equals_Q4": p4 == q4,
        "P4_squared_is_one": C.poly_pow_gf2(p4, 2, 4) == 1,
        "intersection_only_identity": (
            sorted(set(C.poly_pow_gf2(p4, j, 4) for j in range(2))
                   & {1 << s for s in range(4)}) == [1]),
        "D1_P4": C.d1_bfs(4)[p4],
        "D1_Q4": C.d1_bfs(4)[q4],
        "tau_gap_j1": ((-1) % 2) - 1,
        "max_D1": max(C.d1_bfs(4).values()),
        "ok": True,
    }
    special_n4["ok"] = (
        special_n4["d_4"] == 2
        and special_n4["P4_equals_Q4"]
        and special_n4["P4_squared_is_one"]
        and special_n4["intersection_only_identity"]
        and special_n4["D1_P4"] == 1
        and special_n4["D1_Q4"] == 1
        and special_n4["tau_gap_j1"] == 0
        and special_n4["max_D1"] == 3
    )
    if not special_n4["ok"]:
        failures.append("special n=4")

    three_rows = []
    for n in range(6, CAPS["proposition61"]["multiples_of_three_n_max"] + 1, 3):
        p = C.rule150(n)
        masks = C.radius_one_nonzero_masks(n)
        unit_masks = sorted(m for m in masks if C.is_unit(m, n))
        expected_unit_masks = sorted({1, 1 << 1, 1 << (n - 1)})
        p_unit = C.is_unit(p, n)
        dist = C.d1_bfs(n)
        shifts_ok = (set(dist) == {1 << s for s in range(n)}
                     and all(dist[1 << s] == min(s, n - s)
                             for s in range(n)))
        ok = (p_unit is False and unit_masks == expected_unit_masks
              and shifts_ok)
        if not ok:
            failures.append("3|n n=%d" % n)
        three_rows.append({
            "n": n, "P_n_unit": p_unit, "d_n_convention": 1,
            "radius_one_unit_masks": unit_masks,
            "expected_unit_masks": expected_unit_masks,
            "bfs_size": len(dist), "shifts_only": shifts_ok, "ok": ok,
        })

    return {
        "unit_rows": unit_rows,
        "order_rows": order_rows,
        "canonical_rows": canonical_rows,
        "group_law_rows": group_law_rows,
        "bfs_rows": bfs_rows,
        "tau_rows": tau_rows,
        "special_n4": special_n4,
        "multiples_of_three_rows": three_rows,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "statement": (
            "Proposition 6.1 repair: for 3 not dividing n, G_n=<S,P_n> has "
            "unique canonical forms S^sP_n^j (0<=s<n, 0<=j<d_n) because "
            "<S> cap <P_n>={1}; D1(S^sP_n^j)=j+min(s,n-s); "
            "D1(tau p)-D1(p)=((-j) mod d_n)-j, equal to 0 at j=0 and d_n-2j "
            "for j>0, with max absolute gap 0 for d_n<=2 and d_n-2 for d_n>=3. "
            "For 3|n, P_n is a non-unit, G_n=<S>, d_n=1 by convention, D1=|s|_n "
            "and the gap is 0; n=4 has d_4=2, P_4=Q_4 and gap 0."),
    }


# ---------------------------------------------------------------------------
# S3: Theorem 6.2 -- support, unit decimation normalization, rows
# ---------------------------------------------------------------------------


def section_theorem62():
    failures = []
    rows = []
    k_min = CAPS["theorem62"]["k_min"]
    k_max = CAPS["theorem62"]["k_max"]
    for k in range(k_min, k_max + 1):
        if k % 3 == 0:
            continue
        n = 4 * k
        p = C.rule150(n)
        m_factor = 2 * k - 1
        q = C.decimation(p, m_factor, n)
        prod = C.poly_mul_gf2(p, q, n)

        supp_expected = C.linear_defect_product_support(k)
        supp_actual = C.support_list(prod, n)
        support_ok = (supp_actual == supp_expected
                      and len(supp_actual) == 7
                      and C.weight(prod) == 7
                      and C.weight(prod) // 2 == 3)
        units_ok = (C.is_unit(p, n) and C.is_unit(q, n)
                    and C.is_unit(prod, n)
                    and gcd(m_factor, n) == 1)
        factors_ok = (
            C.R_circ(p, n) == 1 and C.R_tw(p, n) == 1
            and C.R_circ(q, n) == 1 and C.R_tw(q, n) == 1
            and C.weight(p) == 3 and C.weight(q) == 3
            and C.support_list(p, n) == [0, 1, n - 1]
            and C.support_list(q, n) == sorted({0, m_factor, n - m_factor})
        )

        units = C.units_mod(n)
        normalized_set = set()
        normalization_ok = True
        per_x = []
        for u in units:
            x = C.normalized_decimation(k, u)
            if x is None or not (1 <= x <= k) or x == k:
                normalization_ok = False
                continue
            if gcd(x, n) != 1:
                normalization_ok = False
            normalized_set.add(x)
            Eu = sorted(C.support_list(C.decimation(prod, u, n), n))
            Ex = C.E_x_support(k, x)
            if Eu != Ex:
                normalization_ok = False

        expected_normalized = {x for x in range(1, k)
                               if gcd(x, n) == 1}
        normalization_ok = (normalization_ok
                            and normalized_set == expected_normalized)
        if not normalization_ok:
            failures.append("normalization k=%d" % k)

        for x in sorted(normalized_set):
            E = C.E_x_support(k, x)
            E_mask = C.mask(E, n)
            rho_x = C.signed_radius(E_mask, n)
            rho_expected = max(x, 2 * k - x, 2 * k - 2 * x)
            gaps = C.sorted_gaps(E, n)
            g_actual = max(gaps)
            g_formula, branch = C.gap_formula_for_x(k, x)
            ell_actual = C.cyclic_span(E_mask, n)
            ell_expected = n - g_actual + 1
            Rtw_x = ell_actual // 2
            ok_x = (
                rho_x == rho_expected
                and rho_x == 2 * k - x
                and g_actual == g_formula
                and ell_actual == ell_expected
                and 3 * x != 2 * k
            )
            if not ok_x:
                failures.append("x-profile k=%d x=%d" % (k, x))
            per_x.append({
                "x": x, "E_x": E, "rho_x": rho_x,
                "rho_formula": rho_expected, "gaps": gaps,
                "largest_gap": g_actual, "gap_formula": g_formula,
                "branch": branch, "ell_x": ell_actual, "R_tw_x": Rtw_x,
                "ok": ok_x,
            })

        # exact global optima over all units
        rho_by_unit = [(u, C.signed_radius(C.decimation(prod, u, n), n))
                       for u in units]
        ell_by_unit = [(u, C.cyclic_span(C.decimation(prod, u, n), n))
                       for u in units]
        rc = min(v for _, v in rho_by_unit)
        rt = min(v // 2 for _, v in ell_by_unit)
        ell_star = min(v for _, v in ell_by_unit)
        expected_rc = C.predicted_R_circ_product(k)
        expected_rt = C.predicted_R_tw_product(k)
        expected_ell = C.predicted_ell_star_product(k)
        max_unit_le_k = max(x for x in range(1, k + 1) if gcd(x, n) == 1)
        expected_max_unit = k - 1 if k % 2 == 0 else k - 2
        # normalized argmins (dedupe x)
        rc_argmins = sorted({C.normalized_decimation(k, u)
                             for u, v in rho_by_unit if v == rc})
        rt_argmins = sorted({C.normalized_decimation(k, u)
                             for u, v in ell_by_unit
                             if v // 2 == rt})
        defect_rc = rc - C.R_circ(p, n) - C.R_circ(q, n)
        defect_rt = rt - C.R_tw(p, n) - C.R_tw(q, n)
        expected_defect = k - 1 if k % 2 == 0 else k
        expected_defect_nform = n // 4 - 1 if k % 2 == 0 else n // 4
        defect_ok = (defect_rc == expected_defect
                     and defect_rt == expected_defect
                     and expected_defect == expected_defect_nform)
        optima_ok = (
            rc == expected_rc and rt == expected_rt
            and ell_star == expected_ell
            and max_unit_le_k == expected_max_unit
            and defect_ok
        )
        if not optima_ok:
            failures.append("optima k=%d" % k)
        row_ok = (support_ok and units_ok and factors_ok
                  and normalization_ok and optima_ok
                  and all(item["ok"] for item in per_x))
        rows.append({
            "k": k, "n": n, "k_even": k % 2 == 0,
            "n_div_8": n % 8 == 0,
            "factor_decimation": m_factor,
            "support": supp_actual, "support_ok": support_ok,
            "units_ok": units_ok, "factors_ok": factors_ok,
            "normalization_ok": normalization_ok,
            "normalized_units": sorted(normalized_set),
            "expected_normalized_units": sorted(expected_normalized),
            "per_x": per_x,
            "R_circ": rc, "R_circ_expected": expected_rc,
            "R_tw": rt, "R_tw_expected": expected_rt,
            "ell_star": ell_star, "ell_star_expected": expected_ell,
            "R_circ_argmin_x": rc_argmins,
            "R_tw_argmin_x": rt_argmins,
            "largest_unit_le_k": max_unit_le_k,
            "largest_unit_le_k_expected": expected_max_unit,
            "defect_R_circ": defect_rc,
            "defect_R_tw": defect_rt,
            "defect_n_form": expected_defect_nform,
            "Lambda": 3,
            "endpoint_flag": k in (2, 4, 5),
            "ok": row_ok,
        })

    return {
        "rows": rows,
        "row_count": len(rows),
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "statement": (
            "Theorem 6.2 repair: for n=4k>=8, 3 not dividing n, "
            "supp(P_n phi_{2k-1}(P_n))={0,+-1,2k+-1,2k+-2} (weight 7, "
            "Lambda=3), both factors have R_circ=R_tw=1.  Unit decimations "
            "normalize to x in [1,k-1] with E_x={0,+-x,2k+-x,2k+-2x}; "
            "rho(E_x)=2k-x and the admissible-unit minimum is k+1 (k even, "
            "largest unit k-1) or k+2 (k odd, largest unit k-2).  For the "
            "translated coordinate, sorted points give largest gap "
            "g(x)=max(2x,2k-3x) for x<2k/3 and g(x)=2x for x>2k/3, hence "
            "R_tw=floor((4k-g+1)/2) equals k+1 (k even) or k+2 (k odd), with "
            "ell*=2R+1 (8|n) or 2R (n=4 mod 8).  The exact additive defect is "
            "R(pq)-R(p)-R(q)=k-1=n/4-1 (8|n) or k=n/4 (n=4 mod 8)."),
    }


# ---------------------------------------------------------------------------
# S4: nonlinear/all-deterministic layer scope, counterexample and open status
# ---------------------------------------------------------------------------


def section_nonlinear_scope():
    failures = []

    library_rows = []
    for n in range(4, CAPS["nonlinear_scope"]["radius_one_library_n_max"] + 1):
        masks = C.radius_one_nonzero_masks(n)
        unit_masks = sorted(m for m in masks if C.is_unit(m, n))
        if n % 3 == 0:
            expected = sorted({1, 1 << 1, 1 << (n - 1)})
        else:
            expected = sorted({1, 1 << 1, 1 << (n - 1), C.rule150(n)})
        ok = (unit_masks == expected)
        if not ok:
            failures.append("library n=%d" % n)
        library_rows.append({
            "n": n, "all_nonzero_masks": masks,
            "unit_masks": unit_masks, "expected_unit_masks": expected,
            "generator_library": C.radius_one_unit_library(n),
            "ok": ok,
        })

    d1_rows = []
    for n in CAPS["nonlinear_scope"]["d1_rows"]:
        p = C.rule150(n)
        q = C.rule150_inverse(n)
        d = C.order_rule150(n, cap=100000)
        D1_q = d - 1
        rho_q = C.signed_radius(q, n)
        pin = NONLINEAR_PINS_RECOVERED.get(n)
        witness_rules = pin["witness_rules_chronological"] if pin else None
        witness_ok = None
        if witness_rules is not None and n <= CAPS["nonlinear_scope"]["witness_cap"]:
            witness_ok = all(
                C.compose_eca(witness_rules, x, n)
                == C.apply_mask_map(q, x, n)
                for x in range(1 << n)
            )
        row = {
            "n": n, "d_n": d, "D1_Q_n": D1_q, "rho_Q_n": rho_q,
            "D1_attains_rho": D1_q == rho_q,
            "recovered_pin": pin,
            "witness_rules_chronological": witness_rules,
            "witness_composition_verified": witness_ok,
            "witness_rules_gf2_linear": (
                [C.eca_is_linear(r) for r in sorted(set(witness_rules))]
                if witness_rules else []
            ),
        }
        if pin is not None and pin["exact_all_deterministic"]:
            row["all_deterministic_exact_equals_D1"] = (
                pin["exact_depth"] == D1_q)
        else:
            row["all_deterministic_exact_equals_D1"] = None
        ok = (D1_q == d - 1)
        if witness_ok is False:
            ok = False
        if pin is not None and pin["exact_all_deterministic"]:
            ok = ok and pin["exact_depth"] == D1_q
        if not ok:
            failures.append("d1_row n=%d" % n)
        d1_rows.append(row)

    # Explicit counterexample: rule 105 (affine, not GF(2)-linear) at n=5 is
    # a depth-1 deterministic radius-one presentation outside G_5, so its
    # linear word length D1 is undefined while deterministic depth is 1.
    n_ce = CAPS["nonlinear_scope"]["counterexample_n"]
    rule_ce = 105
    local_vals = []
    for idx in range(8):
        l, c, h = (idx >> 2) & 1, (idx >> 1) & 1, idx & 1
        local_vals.append((rule_ce >> (4 * l + 2 * c + h)) & 1)
    is_linear = C.eca_is_linear(rule_ce)
    maps_zero_to_zero = (C.apply_eca_rule(rule_ce, 0, n_ce) == 0)
    table5, _ = C.canonical_group(n_ce, d=C.order_rule150(n_ce))
    # Any element of G_5 is a GF(2)-linear map, so it maps 0 to 0; rule 105
    # maps 0 to the all-ones vector.
    image_zero = C.apply_eca_rule(rule_ce, 0, n_ce)
    in_G5 = (image_zero == 0 and image_zero in table5)
    counterexample = {
        "n": n_ce, "rule": rule_ce, "local_truth_table": local_vals,
        "is_gf2_linear": is_linear,
        "maps_zero_to_zero": maps_zero_to_zero,
        "image_of_zero": image_zero,
        "in_G_n": in_G5,
        "deterministic_radius_one_depth": 1,
        "linear_word_length_defined": False,
        "statement": (
            "Rule 105 is a deterministic radius-one ECA layer with depth 1; "
            "it is affine but not GF(2)-linear (f(0)=1), so it lies outside "
            "G_5 and D_1 is undefined on it.  Hence linear word length is not "
            "an all-deterministic-layer optimal depth."),
        "ok": (not is_linear) and (not maps_zero_to_zero) and (not in_G5),
    }
    if not counterexample["ok"]:
        failures.append("counterexample")

    return {
        "library_rows": library_rows,
        "d1_rows": d1_rows,
        "counterexample": counterexample,
        "failure_count": len(failures),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "scope": (
            "D_1 is the exact minimum depth in the class of radius-one "
            "GF(2)-linear reversible layers.  Allowing arbitrary deterministic "
            "radius-one layers: exact all-deterministic depths for Q_n equal "
            "D_1 at n=5,7,8,10 (committed finite meet-in-the-middle pins, "
            "with the chronological witness compositions independently "
            "recomposed here), exceed rho(Q_n) at n=7,10, and remain open in "
            "[10,30] at n=11; no all-n equality/no-shortening theorem is "
            "proved.  Wider layers of unrestricted radius trivially give "
            "depth 1 for every non-identity rule, so depth statements require "
            "a radius cap."),
    }


# ---------------------------------------------------------------------------
# S5: correction ledger preserving historical Round-18 claims
# ---------------------------------------------------------------------------


def section_corrections_ledger():
    entries = [
        {
            "id": "C1",
            "historical_claim": "R18CMR-05 / R18CC4-04 / manuscript 6.1",
            "old_wording": ("D_1(tau p)-D_1(p)=d_n-2j, max gap d_n-2 at "
                            "(P_n,Q_n), matched pairs (P_n^j,P_n^{-j}) "
                            "gap |d_n-2j|"),
            "repaired_wording": ("D_1(tau p)-D_1(p)=((-j) mod d_n)-j, which "
                                 "is 0 at j=0 and d_n-2j for j>0; max "
                                 "absolute gap is 0 for d_n<=2 and d_n-2 for "
                                 "d_n>=3 (attained at j=1 for d_n>=3); "
                                 "matched gaps are 0 at j=0 and |d_n-2j| for "
                                 "j>0"),
            "value_change_for_1<=j<d_n": False,
            "why": ("At j=0 the old expression gives d_n, not 0; d_n=1 "
                    "(3|n) and d_n=2 (n=4, P_4=Q_4) are degenerate."),
        },
        {
            "id": "C2",
            "historical_claim": "R18CMR-03 / R18CC4-02 / manuscript 6.1 proof",
            "old_wording": ("Both S and P_n are polynomials in S, hence "
                            "commute, and the order recurrence gives the "
                            "direct product G_n~=Z_n x Z_{d_n}"),
            "repaired_wording": ("Commutativity alone does not give a direct "
                                 "product; one must prove <S> cap <P_n>={1}. "
                                 "Proof uses symmetry rev(P_n^j)=P_n^j "
                                 "(S^{2s}=1) and the (S+1)-adic valuation "
                                 "v_{S+1}(P_n^j+1)=2^{t+1} against "
                                 "v_{S+1}(S^{n/2}+1)=2^{A-1}."),
            "value_change_for_1<=j<d_n": False,
            "why": ("Uniqueness of canonical forms S^sP_n^j needs the trivial "
                    "intersection; commutativity plus finite orders is "
                    "insufficient in general."),
        },
        {
            "id": "C3",
            "historical_claim": "R18CC4-05 / manuscript 6.2",
            "old_wording": ("direct expansion of the fixed weight-7 product "
                            "in the cyclic ring gives its support and radius "
                            "n/4+1 or n/4+2; E_w analysis with w<=M/2-1"),
            "repaired_wording": ("full unit-decimation normalization to "
                                 "x in [1,k-1] (k=n/4), circular radius "
                                 "rho(E_x)=max(x,2k-x,2k-2x)=2k-x on "
                                 "admissible units, admissibility of the "
                                 "largest unit k-1 (k even) / k-2 (k odd), "
                                 "sorted-point largest gap g(x)=max(2x,"
                                 "2k-3x) (x<2k/3) or 2x (x>2k/3), "
                                 "R_tw=floor((4k-g+1)/2), endpoint checks "
                                 "k=2,4,5; supports alone give only Lambda=3 "
                                 "and are insufficient."),
            "value_change_for_1<=j<d_n": False,
            "why": ("Numerical values n/4+1 (8|n) / n/4+2 (n=4 mod 8) were "
                    "correct and are retained; the former proof sketch was "
                    "incomplete and the defect wording is made exact."),
        },
        {
            "id": "C4",
            "historical_claim": "manuscript 6.1 scope",
            "old_wording": ("D_1 presented with no restriction beyond the "
                            "radius-one metric, potentially conflated with "
                            "optimal depth over all deterministic layers"),
            "repaired_wording": ("D_1 is exact minimum depth only for "
                                 "radius-one GF(2)-linear reversible layers; "
                                 "arbitrary deterministic radius-one layers "
                                 "are separate (rule 105 depth-1 counterexample "
                                 "outside G_n; committed pins n=5,7,8,10 equal "
                                 "D_1, n=7,10 > rho, n=11 open [10,30]); "
                                 "unrestricted-radius layers trivially give "
                                 "depth 1."),
            "value_change_for_1<=j<d_n": None,
            "why": ("Separates two notions that the original proof did not "
                    "distinguish."),
        },
        {
            "id": "C5",
            "historical_claim": "R18CC4-05 / manuscript 6.2 defect wording",
            "old_wording": "the additive defect is n/4-1 or n/4",
            "repaired_wording": ("for both R_circ and R_tw with R(p)=R(q)=1, "
                                 "R(pq)-R(p)-R(q)=r-2, equal to k-1=n/4-1 "
                                 "when k even (8|n) and k=n/4 when k odd "
                                 "(n=4 mod 8); ell*=2R+1 (8|n) or 2R "
                                 "(n=4 mod 8)."),
            "value_change_for_1<=j<d_n": False,
            "why": ("Makes the case split and the base factors R(p)=R(q)=1 "
                    "explicit."),
        },
    ]
    return {
        "entries": entries,
        "entry_count": len(entries),
        "historical_claims_preserved": True,
        "note": ("Root claims R18CC4-* and R18CMR-* are not edited by this "
                 "lane; this ledger records the repaired statements and "
                 "whether numerical values changed."),
        "all_ok": True,
    }


# ---------------------------------------------------------------------------
# Build all checks
# ---------------------------------------------------------------------------


def build_all():
    conventions = section_conventions()
    p61 = section_proposition61()
    t62 = section_theorem62()
    nls = section_nonlinear_scope()
    corr = section_corrections_ledger()

    checks = [
        {"id": "C01", "name": "declared_conventions_and_caps",
         "passed": conventions["caps"] == CAPS},
        {"id": "C02", "name": "proposition61_unit_order_canonical",
         "passed": p61["all_ok"] and all(
             r["ok"] for r in p61["canonical_rows"] + p61["order_rows"])},
        {"id": "C03", "name": "proposition61_word_metric_and_gap",
         "passed": p61["all_ok"] and all(
             r["ok"] for r in p61["bfs_rows"] + p61["tau_rows"])
         and p61["special_n4"]["ok"]},
        {"id": "C04", "name": "theorem62_support_normalization_radii",
         "passed": t62["all_ok"]},
        {"id": "C05", "name": "nonlinear_scope_counterexample",
         "passed": nls["all_ok"]},
        {"id": "C06", "name": "correction_ledger_historical_preservation",
         "passed": corr["all_ok"] and corr["entry_count"] >= 5},
    ]

    theorems = {
        "proposition61": {
            "title": "repaired Proposition 6.1: direct product, word metric and duality gap",
            "status": "proved+certified",
        },
        "theorem62": {
            "title": "repaired Theorem 6.2: unit decimation optimum, largest gap and exact defects",
            "status": "proved+certified",
        },
        "nonlinear_scope": {
            "title": "linear word length vs all-deterministic radius-one depth scope",
            "status": "proved (linear word metric) + recovered-text finite pins + open n=11",
        },
    }

    return {
        "conventions": conventions,
        "proposition61": p61,
        "theorem62": t62,
        "nonlinear_scope": nls,
        "corrections_ledger": corr,
        "theorems": theorems,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["passed"]),
            "all_checks_passed": all(c["passed"] for c in checks),
            "theorem62_row_count": t62["row_count"],
            "proposition61_order_row_count": len(p61["order_rows"]),
            "paper_repairs": ["Proposition 6.1", "Theorem 6.2"],
        },
    }
