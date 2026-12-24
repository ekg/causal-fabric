"""Round-18 Wave-13 lane `round18_ca_multirule` (prefix ``R18CMR-``).

Sections S1-S11: declared conventions, the all-n order and intersection
lemmas, the exact radius-one word metric, reachability / good decimations,
the full radius-one multiplicative semigroup BFS, matched-spectrum pairs with
differing minimal words, intrinsic Aff(Z_n) radius/cost/min-word tradeoffs,
Rule-150 layout tables, the obstruction register and source provenance.

Everything here is exact integer / bit-mask arithmetic.  Bounded scans certify
only their declared caps.
"""

from . import core as C

# ---------------------------------------------------------------------------
# Declared caps (kept small; runner finishes in a few seconds)
# ---------------------------------------------------------------------------

CAPS = {
    "order_intersection": {"n_min": 4, "n_max": 44},
    "word_metric_bfs": {"n_min": 4, "n_max": 16},
    "good_decimation": {"n_min": 4, "n_max": 44},
    "full_semigroup_bfs": {"n_min": 2, "n_max": 16},
    "matched_pair_gap": {"n": [4, 5, 7, 8, 10, 11, 13, 14, 16]},
    "lambda_exhaustive": {"n": [5, 7]},
    "intrinsic_unit_census": {"n_min": 4, "n_max": 16},
    "rule150_radius_rows": {"n": [5, 7, 8, 10, 11, 13, 14, 16, 17, 19, 23,
                                  25, 29, 31, 32, 37, 41, 43, 47, 53, 59, 64]},
    "dcirc_q_formula_rows": {"n_min": 4, "n_max": 44},
    "qn_layout_table": {"n": [4, 5, 7, 8, 10, 11, 13, 14, 16, 17, 19]},
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def bin_str(mask, n):
    """Compact binary string of length n (bit n-1 leftmost)."""
    return "".join("1" if (mask >> e) & 1 else "0" for e in range(n - 1, -1, -1))


def v2(n):
    """2-adic valuation of a positive integer."""
    a = 0
    while n % 2 == 0:
        n //= 2
        a += 1
    return a


def max_2orbit_mod_d(d):
    """max of {2^a mod d} for odd d > 1 (last element not repeated)."""
    H = []
    seen = set()
    x = 1 % d
    while x not in seen:
        seen.add(x)
        H.append(x)
        x = (2 * x) % d
    return max(H)


def power_table_p(n, d):
    """mask -> j for 0 <= j < d, P_n^j."""
    p = C.rule150(n)
    powers = {1: 0}
    x = 1
    for j in range(1, d):
        x = C.pmul(x, p, n)
        powers[x] = j
    return powers


def symmetric_canonical(x, n, powers):
    """Canonical (s, j) for a *symmetric* element x known to lie in G_n.

    For odd n the only symmetric shift coordinate is s = 0; for even n
    s in {0, n/2}.  Returns None when x is not in G_n by this test.
    """
    if x in powers:
        return (0, powers[x])
    if n % 2 == 0:
        half = 1 << (n // 2)
        y = C.pmul(x, half, n)
        if y in powers:
            return (n // 2, powers[y])
    return None


# ---------------------------------------------------------------------------
# S1. Conventions
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "lane": "round18_ca_multirule",
        "prefix": "R18CMR-",
        "ring": "R_n = GF(2)[S]/(S^n-1) = GF(2)[S]/(S^n+1), n>=2; bit e = coeff of S^e",
        "rule150": "P_n = 1 + S + S^{-1}; unit iff 3 does not divide n",
        "radius_one_unit_masks": (
            "{1, S, S^{-1}} if 3|n; {1, S, S^{-1}, P_n} if 3 does not divide n; "
            "n>=4 (n=2 gives P_2=1; n=3 gives 1+S+S^2 non-unit)"),
        "radius_one_library_all": (
            "all nonzero masks supported in {0,1,n-1}: 7 masks for n>=3, "
            "3 masks for n=2 (declared full-semigroup generator library)"),
        "word_metric": "D1(p) = shortest word length of unit p in the radius-one unit masks",
        "duality_involution": (
            "tau(p) = rev(p^{-1}) = (rev p)^{-1}; on G_n (3 not dividing n): "
            "tau(S^s P^j) = S^s P^{-j}; tau fixes S and inverts P"),
        "intrinsic_coordinates": {
            "R_circ": "min_{m in U_n} rho(phi_m p) (untwisted tensor-orbit range)",
            "R_circ_G": "min_{m in U_n, phi_m p in G_n} rho(phi_m p) (reachable-layout range)",
            "R_tw": "min_{m in U_n, t in Z_n} rho(S^t phi_m p) = min_m ell(m supp p)//2",
            "D_circ": "min_{m in U_n, phi_m p in G_n} D1(phi_m p) (tensor-orbit depth)",
            "D_tw": "min_{m in U_n, phi_m p in G_n} j(phi_m p) (boundary-twist depth)",
            "note": ("D_circ and D_tw are minima over reachable layouts; "
                     "R_circ and R_tw are support invariants defined for every mask"),
        },
        "good_decimation_set": (
            "D_n = {m in U_n : phi_m(P_n) in G_n} = {m : phi_m(G_n) = G_n}"),
        "achievable_chain": (
            "R_tw <= R_circ <= R_circ_G <= D_circ and R_tw <= D_tw <= D_circ "
            "(D_tw and R_circ are in general incomparable)"),
        "complete_profile_B": (
            "inherited graph-tensor complete labeled boundary profile B(T_p); "
            "duality-plus-flat-spectrum lemma used as committed text "
            "(R18CA-03, R18CAB-03) and cut-rank equality certified here"),
        "arithmetic": (
            "Python int bit masks, math.gcd, extended Euclid over GF(2)[S], "
            "exact GF(2) cut ranks, exact integer enumeration"),
        "no_floats_no_rng_no_clock_no_sibling_import": True,
        "degeneracies": {
            "n2": "P_2 = 1 (Rule 150 collapses to identity on the 2-ring)",
            "n3": "P_3 = 1+S+S^2 = U is not a unit; 3|n",
            "n4": "P_4 = Q_4 self-inverse; d_4 = 2; all matched pairs are self-pairs",
            "n5": "Q_5 = phi_2^{-1}(P_5), same Aff orbit; R_circ = D_circ = 1 both sides",
            "three_divides_n": "P_n not a unit; unit radius-one masks are shifts only",
        },
        "caps": CAPS,
    }


# ---------------------------------------------------------------------------
# S2. All-n order recurrence and trivial intersection (bounded certificate)
# ---------------------------------------------------------------------------


def section_order_intersection():
    rows = []
    failures = []
    for n in range(CAPS["order_intersection"]["n_min"],
                   CAPS["order_intersection"]["n_max"] + 1):
        if n % 3 == 0:
            continue
        p = C.rule150(n)
        d = C.order_p(n)
        A = v2(n)
        m = n >> A
        if A >= 1:
            pred = (1 << (A - 1)) if m == 1 else (1 << A) * C.order_p(m)
        else:
            pred = d
        rec_ok = (d == pred)
        parity_ok = (n % 2 == 0) or (d % 2 == 1)
        # intersection <S> cap <P>: find smallest k>=1 with P^k a shift
        shifts = set(1 << s for s in range(n))
        x = 1
        min_k = None
        min_shift = None
        for k in range(1, d + 1):
            x = C.pmul(x, p, n)
            if x in shifts:
                min_k = k
                min_shift = x
                break
        inter_ok = (min_k == d and min_shift == 1)
        row = {
            "n": n, "two_adic": A, "odd_part": m, "d": d,
            "predicted_d": pred, "recurrence_ok": rec_ok,
            "odd_n_d_odd": parity_ok,
            "min_k_P_power_shift": min_k,
            "intersection_trivial": inter_ok,
            "ok": rec_ok and parity_ok and inter_ok,
        }
        rows.append(row)
        if not row["ok"]:
            failures.append(n)
    # even-n doubling table summary
    even_checks = [r for r in rows if r["n"] % 2 == 0]
    return {
        "theorem": "R18CMR-02/03 (order recurrence and trivial intersection)",
        "status": "proved (analytic) + certified (bounded n<=44)",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "even_checks": len(even_checks),
        "odd_checks": len(rows) - len(even_checks),
        "max_n": CAPS["order_intersection"]["n_max"],
    }


# ---------------------------------------------------------------------------
# S3. Exact radius-one word metric and duality gaps
# ---------------------------------------------------------------------------


def section_word_metric():
    rows = []
    failures = []
    for n in range(CAPS["word_metric_bfs"]["n_min"],
                   CAPS["word_metric_bfs"]["n_max"] + 1):
        G = C.build_G(n)
        bfs = C.bfs_word_metric(n)
        d = G["d"]
        canon = G["canonical"]
        # compare BFS with closed form on every reachable element
        form_ok = True
        rho_ok = True
        for mask, dist in bfs.items():
            if mask not in canon:
                form_ok = False
                break
            s, j = canon[mask]
            if dist != C.d1_formula(s, j, n):
                form_ok = False
            if dist < C.rho(mask, n):
                rho_ok = False
        set_ok = (set(bfs.keys()) == set(G["G"].keys()))
        max_bfs = max(bfs.values())
        max_form = max(C.d1_formula(s, j, n)
                       for (s, j) in canon.values())
        formula_max_ok = (max_bfs == max_form)
        # tau: reachability & exact gap formula
        tau_ok = True
        mixed = 0
        gap_ok = True
        max_gap = 0
        max_gap_witness = None
        distinct_pairs = 0
        if d is not None:
            for mask in bfs:
                t = C.tau(mask, n)
                if t not in bfs:
                    mixed += 1
                    continue
                s, j = canon[mask]
                expected_gap = 0 if j == 0 else d - 2 * j
                actual_gap = bfs[t] - bfs[mask]
                if actual_gap != expected_gap:
                    gap_ok = False
                if abs(actual_gap) > max_gap:
                    max_gap = abs(actual_gap)
                    max_gap_witness = {
                        "p": mask, "tau_p": t,
                        "D1_p": bfs[mask], "D1_tau_p": bfs[t],
                        "s": s, "j": j, "gap": actual_gap,
                    }
            max_gap_ok = (max_gap == d - 2)
            # count distinct matched pairs in G
            seen = set()
            for mask in bfs:
                t = C.tau(mask, n)
                key = (min(mask, t), max(mask, t))
                if key in seen:
                    continue
                seen.add(key)
                if mask != t:
                    distinct_pairs += 1
        else:
            max_gap_ok = True
            tau_ok = all(C.tau(mask, n) in bfs for mask in bfs)
        # shift-only check for 3|n
        shift_only = True
        if n % 3 == 0:
            shift_only = all((mask & (mask - 1)) == 0 for mask in bfs)
        row = {
            "n": n, "d": d, "G_size": len(bfs),
            "canonical_size": len(canon),
            "formula_ok": form_ok, "set_ok": set_ok,
            "max_D1_bfs": max_bfs, "max_D1_formula": max_form,
            "formula_max_ok": formula_max_ok,
            "D1_ge_rho": rho_ok, "tau_preserves_G": (mixed == 0 and tau_ok),
            "mixed_reachability_pairs": mixed,
            "gap_formula_ok": gap_ok, "max_abs_gap": max_gap,
            "max_gap_equals_d_minus_2": max_gap_ok,
            "max_gap_witness": max_gap_witness,
            "distinct_matched_pairs_in_G": distinct_pairs,
            "shift_only_when_3_divides": shift_only,
        }
        row["ok"] = (form_ok and set_ok and formula_max_ok and rho_ok
                     and row["tau_preserves_G"] and gap_ok and max_gap_ok
                     and shift_only and G["all_ok"])
        rows.append(row)
        if not row["ok"]:
            failures.append(n)
    return {
        "theorem": "R18CMR-04/05 (exact word metric and duality word gap)",
        "status": "proved (analytic) + certified (bounded n<=16)",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "all_ok": len(failures) == 0,
    }


# ---------------------------------------------------------------------------
# S4. Good decimation set D_n and decimation invariance of G_n
# ---------------------------------------------------------------------------


def section_decimation():
    rows = []
    failures = []
    for n in range(CAPS["good_decimation"]["n_min"],
                   CAPS["good_decimation"]["n_max"] + 1):
        if n % 3 == 0:
            continue
        d = C.order_p(n)
        D = C.good_decimations(n, d)
        if n % 2 == 1:
            pred = C.two_orbit_mod(n)
            kind = "odd: +-<2>"
        else:
            pred = sorted(set([1, n - 1]))
            kind = "even: {1,n-1}"
        eq = (D == pred)
        row = {
            "n": n, "d": d, "kind": kind,
            "D_n": D, "predicted": pred,
            "size_D": len(D), "equal": eq,
        }
        rows.append(row)
        if not eq:
            failures.append(n)
    # image invariance: phi_m(G_n) == G_n iff m in D_n (n <= 16)
    inv_rows = []
    inv_failures = []
    for n in range(4, 17):
        if n % 3 == 0:
            continue
        G = C.build_G(n)
        d = C.order_p(n)
        Dset = set(C.good_decimations(n, d))
        for m in C.units(n):
            img = set(C.decimate(x, m, n) for x in G["G"])
            invariant = (img == set(G["G"].keys()))
            pred = m in Dset
            ok = (invariant == pred)
            inv_rows.append({"n": n, "m": m, "invariant": invariant,
                             "m_in_D": pred, "ok": ok})
            if not ok:
                inv_failures.append((n, m))
    return {
        "theorem": "R18CMR-06 (good decimation set and decimation invariance)",
        "status": "proved inclusions + certified exact classification n<=44",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "image_invariance_rows": len(inv_rows),
        "image_invariance_failures": inv_failures,
        "image_invariance_ok": len(inv_failures) == 0,
        "note": ("D_n = {m : phi_m(G_n) = G_n}; translation and tau always "
                 "preserve G_n, general decimation does not"),
    }


# ---------------------------------------------------------------------------
# S5. Full radius-one multiplicative semigroup BFS (all masks)
# ---------------------------------------------------------------------------


def section_semigroup():
    rows = []
    failures = []
    for n in range(CAPS["full_semigroup_bfs"]["n_min"],
                   CAPS["full_semigroup_bfs"]["n_max"] + 1):
        res = C.semigroup_bfs(n)
        dist = res["dist"]
        unit_reach = sum(1 for a in dist if C.is_unit(a, n))
        G_size = len(C.build_G(n)["G"])
        # max word witness
        max_word = res["max_word"]
        witness = min(a for a, w in dist.items() if w == max_word)
        # weights distribution
        weights = {}
        for a in dist:
            w = C.weight(a)
            weights[w] = weights.get(w, 0) + 1
        row = {
            "n": n,
            "semigroup_size": res["size"],
            "library_size": res["library_size"],
            "max_word": max_word,
            "max_word_witness": witness,
            "max_word_witness_bin": bin_str(witness, n),
            "zero_reachable_from_nonzero": res["zero_reachable"],
            "size_if_zero_generator_added": res["size"] + (0 if res["zero_reachable"] else 1),
            "unit_reachable": unit_reach,
            "G_size": G_size,
            "unit_part_matches_G": unit_reach == G_size,
            "weight_distribution": dict(sorted(weights.items())),
        }
        row["ok"] = row["unit_part_matches_G"]
        rows.append(row)
        if not row["ok"]:
            failures.append(n)
    return {
        "theorem": "R18CMR-11 (full radius-one semigroup BFS, bounded)",
        "status": "certified (bounded n<=16)",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "committed_cross_check": (
            "semigroup_size and max_word for n<=13 match the committed "
            "R18CAB-03 table when the declared generator library is the 7 "
            "nonzero radius-one masks; values n=14,15,16 are new"),
    }


# ---------------------------------------------------------------------------
# S6. Matched-spectrum pairs with differing minimal words
# ---------------------------------------------------------------------------


def section_matched_pairs():
    rows = []
    failures = []
    for n in CAPS["matched_pair_gap"]["n"]:
        d = C.order_p(n)
        G = C.build_G(n)
        bfs = C.bfs_word_metric(n)
        pairs = []
        seen = set()
        for a in bfs:
            t = C.tau(a, n)
            key = (min(a, t), max(a, t))
            if key in seen:
                continue
            seen.add(key)
            pairs.append((a, t, bfs[a], bfs[t]))
        gaps = {}
        for a, t, da, dt in pairs:
            g = abs(da - dt)
            gaps[g] = gaps.get(g, 0) + 1
        gap_vals = sorted(gaps)
        maxg = max(gap_vals)
        # witness with max gap, lexicographically smallest
        wits = [p for p in pairs if abs(p[2] - p[3]) == maxg]
        wits.sort()
        wit = wits[0]
        diff_d1 = sum(1 for p in pairs if p[2] != p[3])
        distinct = sum(1 for p in pairs if p[0] != p[1])
        # analytic gap set: 0 for shifts (j=0), and |d-2j| for 1<=j<=d-1
        expected_vals = sorted(set([0] + [abs(d - 2 * j)
                                        for j in range(1, d)]))
        gap_set_ok = (gap_vals == expected_vals)
        max_ok = (maxg == d - 2)
        row = {
            "n": n, "d": d, "G_size": len(bfs),
            "total_matched_pairs_in_G": len(pairs),
            "distinct_pairs": distinct,
            "pairs_with_unequal_D1": diff_d1,
            "gap_distribution": {str(k): v for k, v in sorted(gaps.items())},
            "gap_values": gap_vals,
            "expected_gap_values": expected_vals,
            "gap_set_ok": gap_set_ok,
            "max_gap": maxg,
            "max_gap_equals_d_minus_2": max_ok,
            "max_gap_witness": {
                "p": wit[0], "tau_p": wit[1],
                "D1_p": wit[2], "D1_tau_p": wit[3],
                "p_bin": bin_str(wit[0], n),
                "tau_p_bin": bin_str(wit[1], n),
            },
            "rule150_pair_D1": [bfs[C.rule150(n)], bfs[C.inverse(C.rule150(n), n)]],
        }
        row["ok"] = gap_set_ok and max_ok and (len(pairs) * 2 >= len(bfs))
        rows.append(row)
        if not row["ok"]:
            failures.append(n)
    # exhaustive lambda-profile certificates for selected matched pairs
    lam_rows = []
    lam_failures = []
    for n in CAPS["lambda_exhaustive"]["n"]:
        d = C.order_p(n)
        for j in range(1, (d // 2) + 1):
            if j == d - j:
                continue
            p = C.ppow(C.rule150(n), j, n)
            q = C.ppow(C.rule150(n), d - j, n)
            cert = C.lam_equality_certificate(p, q, n)
            cert["j"] = j
            cert["pair_kind"] = "P^%d vs P^%d (symmetric inverse pair)" % (j, d - j)
            lam_rows.append(cert)
            if not cert["all_ok"]:
                lam_failures.append((n, j))
    return {
        "theorem": "R18CMR-07 (matched pairs with differing minimal words)",
        "status": "proved (analytic) + certified (bounded n<=16; lambda n=5,7)",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "all_ok": len(failures) == 0 and len(lam_failures) == 0,
        "lambda_certificates": lam_rows,
        "lambda_failures": lam_failures,
        "lambda_total_cuts": sum(r["cuts"] for r in lam_rows),
        "lambda_total_mismatches": sum(r["mismatches"] for r in lam_rows),
    }


# ---------------------------------------------------------------------------
# S7. Intrinsic Aff(Z_n) census and layout tradeoffs (all units)
# ---------------------------------------------------------------------------


def section_intrinsic_census():
    rows = []
    failures = []
    n_min = CAPS["intrinsic_unit_census"]["n_min"]
    n_max = CAPS["intrinsic_unit_census"]["n_max"]
    for n in range(n_min, n_max + 1):
        G = C.build_G(n)
        U = C.units(n)
        stats = {
            "n": n,
            "unit_count": 0,
            "orbit_reachable_count": 0,
            "orbit_unreachable_count": 0,
            "R_circ_G_gt_R_circ_count": 0,
            "R_circ_G_gt_R_circ_witness": None,
            "D_circ_gt_D_tw_count": 0,
            "conflict_count": 0,
            "conflict_witness": None,
            "max_word_penalty": 0,
            "max_word_penalty_witness": None,
            "max_radius_penalty": 0,
            "max_radius_penalty_witness": None,
            "chain_violations": {
                "D_circ_lt_R_circ": 0,
                "D_circ_lt_R_circ_G": 0,
                "D_tw_lt_R_tw": 0,
                "D_tw_gt_D_circ": 0,
                "R_circ_gt_R_circ_G": 0,
                "R_circ_G_gt_D_circ": 0,
            },
            "dtw_vs_rcirc": {"lt": 0, "eq": 0, "gt": 0},
        }
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None:
                continue
            stats["unit_count"] += 1
            prof = C.orbit_profile(a, n, G)
            ic = C.intrinsic_coordinates(prof)
            if ic is None:
                stats["orbit_unreachable_count"] += 1
                continue
            stats["orbit_reachable_count"] += 1
            reach = [r for r in prof if r["reachable"]]
            Rc = ic["R_circ"]
            Rcg = ic["R_circ_G"]
            Dc = ic["D_circ"]
            Dt = ic["D_tw"]
            Rtw = ic["R_tw"]
            if Rcg > Rc:
                stats["R_circ_G_gt_R_circ_count"] += 1
                if stats["R_circ_G_gt_R_circ_witness"] is None:
                    stats["R_circ_G_gt_R_circ_witness"] = {
                        "mask": a, "R_circ": Rc, "R_circ_G": Rcg}
            if Dc > Dt:
                stats["D_circ_gt_D_tw_count"] += 1
            if Dt < Rc:
                stats["dtw_vs_rcirc"]["lt"] += 1
            elif Dt == Rc:
                stats["dtw_vs_rcirc"]["eq"] += 1
            else:
                stats["dtw_vs_rcirc"]["gt"] += 1
            # chain violations (must all be 0)
            cv = stats["chain_violations"]
            if Dc < Rc:
                cv["D_circ_lt_R_circ"] += 1
            if Dc < Rcg:
                cv["D_circ_lt_R_circ_G"] += 1
            if Dt < Rtw:
                cv["D_tw_lt_R_tw"] += 1
            if Dt > Dc:
                cv["D_tw_gt_D_circ"] += 1
            if Rc > Rcg:
                cv["R_circ_gt_R_circ_G"] += 1
            if Rcg > Dc:
                cv["R_circ_G_gt_D_circ"] += 1
            # conflict: no single reachable layout attains both R_circ_G and D_circ
            if not any(r["rho"] == Rcg and r["D1"] == Dc for r in reach):
                stats["conflict_count"] += 1
                if stats["conflict_witness"] is None:
                    stats["conflict_witness"] = {
                        "mask": a, "R_circ_G": Rcg, "D_circ": Dc,
                        "arg_rho": [r["m"] for r in reach if r["rho"] == Rcg],
                        "arg_D1": [r["m"] for r in reach if r["D1"] == Dc],
                    }
            wp = min(r["D1"] for r in reach if r["rho"] == Rcg) - Dc
            if wp > stats["max_word_penalty"]:
                stats["max_word_penalty"] = wp
                stats["max_word_penalty_witness"] = {
                    "mask": a, "R_circ_G": Rcg, "D_circ": Dc,
                    "penalty": wp,
                    "arg_rho_D1": sorted(set(
                        r["D1"] for r in reach if r["rho"] == Rcg)),
                }
            rp = min(r["rho"] for r in reach if r["D1"] == Dc) - Rcg
            if rp > stats["max_radius_penalty"]:
                stats["max_radius_penalty"] = rp
                stats["max_radius_penalty_witness"] = {
                    "mask": a, "R_circ_G": Rcg, "D_circ": Dc,
                    "penalty": rp,
                    "arg_D1_rho": sorted(set(
                        r["rho"] for r in reach if r["D1"] == Dc)),
                }
        stats["ok"] = all(v == 0 for v in stats["chain_violations"].values())
        rows.append(stats)
        if not stats["ok"]:
            failures.append(n)
    return {
        "theorem": "R18CMR-08/10 (intrinsic coordinates, chain, layout tradeoffs)",
        "status": "proved chain (analytic) + certified census (bounded n<=16)",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "scope": ("all nonzero masks are tested for unit membership by exact "
                  "extended Euclid; only units whose decimation orbit meets "
                  "G_n have finite coordinates"),
    }


# ---------------------------------------------------------------------------
# S8. Rule-150 radius and Q_n layout tables
# ---------------------------------------------------------------------------


def section_rule150_tables():
    radius_rows = []
    radius_failures = []
    for n in CAPS["rule150_radius_rows"]["n"]:
        if n % 3 == 0:
            continue
        p = C.rule150(n)
        q = C.inverse(p, n)
        R_P = C.R_circ(p, n)
        R_Q = C.R_circ(q, n)
        Rtw_Q = C.R_tw(q, n)
        pred = (n - 1) // 3
        ok = (R_P == 1 and R_Q == pred and Rtw_Q == pred)
        radius_rows.append({
            "n": n, "R_circ_P": R_P, "R_circ_Q": R_Q,
            "R_tw_Q": Rtw_Q, "predicted": pred, "ok": ok,
        })
        if not ok:
            radius_failures.append(n)
    q_rows = []
    q_failures = []
    for n in CAPS["qn_layout_table"]["n"]:
        G = C.build_G(n)
        p = C.rule150(n)
        q = C.inverse(p, n)
        prof = C.orbit_profile(q, n, G)
        ic = C.intrinsic_coordinates(prof)
        reach = [r for r in prof if r["reachable"]]
        argR = [r for r in reach if r["rho"] == ic["R_circ_G"]]
        argRall = [r for r in prof if r["rho"] == ic["R_circ"]]
        argD = [r for r in reach if r["D1"] == ic["D_circ"]]
        common = any(r["rho"] == ic["R_circ_G"] and r["D1"] == ic["D_circ"]
                     for r in reach)
        wp = min(r["D1"] for r in argR) - ic["D_circ"]
        rp = min(r["rho"] for r in argD) - ic["R_circ_G"]
        std = [r for r in prof if r["m"] == 1][0]
        row = {
            "n": n, "d": G["d"],
            "standard_m1": {"rho": std["rho"], "D1": std["D1"],
                            "ell": std["ell"], "reachable": std["reachable"]},
            "R_circ": ic["R_circ"], "R_tw": ic["R_tw"],
            "R_circ_G": ic["R_circ_G"],
            "D_circ": ic["D_circ"], "D_tw": ic["D_tw"],
            "word_penalty_at_radius_optimal": wp,
            "radius_penalty_at_word_optimal": rp,
            "common_optimal_layout": common,
            "arg_R_circ_G_reachable": [
                {"m": r["m"], "rho": r["rho"], "D1": r["D1"]} for r in argR],
            "arg_R_circ_all": [
                {"m": r["m"], "rho": r["rho"], "reachable": r["reachable"],
                 "D1": r["D1"]} for r in argRall],
            "arg_D_circ_reachable": [
                {"m": r["m"], "rho": r["rho"], "D1": r["D1"]} for r in argD],
            "all_reachable_layouts": [
                {"m": r["m"], "rho": r["rho"], "ell": r["ell"],
                 "D1": r["D1"], "s": r["s"], "j": r["j"]} for r in reach],
        }
        row["ok"] = (wp >= 0 and rp >= 0
                     and ic["R_circ_G"] <= ic["D_circ"])
        q_rows.append(row)
        if not row["ok"]:
            q_failures.append(n)
    return {
        "radius_rows": radius_rows,
        "radius_row_count": len(radius_rows),
        "radius_failures": radius_failures,
        "radius_all_ok": len(radius_failures) == 0,
        "qn_rows": q_rows,
        "qn_row_count": len(q_rows),
        "qn_failures": q_failures,
        "qn_all_ok": len(q_failures) == 0,
        "theorem": "R18CMR-08/09/12 (R_circ(Q)=floor((n-1)/3), Q_n layout table)",
    }


# ---------------------------------------------------------------------------
# S9. D_circ(Q_n) formula check under good-decimation classification
# ---------------------------------------------------------------------------


def section_dcirc_formula():
    rows = []
    failures = []
    for n in range(CAPS["dcirc_q_formula_rows"]["n_min"],
                   CAPS["dcirc_q_formula_rows"]["n_max"] + 1):
        if n % 3 == 0:
            continue
        d = C.order_p(n)
        p = C.rule150(n)
        q = C.inverse(p, n)
        powers = power_table_p(n, d)
        best = None
        best_m = None
        for m in C.units(n):
            x = C.decimate(q, m, n)
            can = symmetric_canonical(x, n, powers)
            if can is None:
                continue
            s, j = can
            val = j + min(s, n - s)
            if best is None or val < best:
                best = val
                best_m = m
        if n % 2 == 0:
            pred = d - 1
            kind = "even: d-1"
        else:
            pred = d - max_2orbit_mod_d(d) if d > 1 else 0
            kind = "odd: d - max_{a>=0}(2^a mod d)"
        ok = (best == pred)
        rows.append({
            "n": n, "d": d, "kind": kind,
            "D_circ_Q_actual": best, "D_circ_Q_predicted": pred,
            "attaining_m": best_m, "ok": ok,
        })
        if not ok:
            failures.append(n)
    return {
        "theorem": "R18CMR-12 (D_circ(Q_n) conditional on D_n classification)",
        "status": "conditional theorem + certified rows n<=44",
        "rows": rows,
        "row_count": len(rows),
        "failures": failures,
        "all_ok": len(failures) == 0,
        "hypothesis": (
            "uses the good-decimation classification D_n = +-<2> (odd n) and "
            "D_n = {1,n-1} (even n), proved only as inclusions and certified "
            "exactly for n<=44; the all-n equality remains open"),
    }


# ---------------------------------------------------------------------------
# S10. Obstruction and open-question register
# ---------------------------------------------------------------------------


def section_obstructions():
    register = [
        {"id": "O1", "kind": "proved no-go (reachability/duality)",
         "statement": ("tau(S^s P^j)=S^s P^{-j} fixes S and inverts P, hence "
                       "preserves G_n and reachability; there is no mixed "
                       "finite/infinite-D1 matched pair (both finite or both "
                       "infinite) for every unit.")},
        {"id": "O2", "kind": "proved negative (word metric asymmetry)",
         "statement": ("The radius-one word metric is not tau-invariant: for "
                       "p=S^s P^j (1<=j<=d-1), D1(tau p)-D1(p)=d-2j "
                       "independent of the shift s; maximum gap d-2 is "
                       "attained at (P_n,Q_n) and at (S^sP_n,S^sQ_n).")},
        {"id": "O3", "kind": "proved no-go (3|n collapse)",
         "statement": ("If 3|n every radius-one unit mask is a shift, G_n=<S> "
                       "of size n, and every non-monomial unit has D1=infinity "
                       "at every depth; no non-monomial unit is reachable in "
                       "any decimation.")},
        {"id": "O4", "kind": "proved obstruction (reachability is not Aff-invariant)",
         "statement": ("Reachability is preserved by translations, by tau and "
                       "by decimations m in D_n, but not by all Aff(Z_n): for "
                       "even n the certified D_n={1,n-1} leaves radius-optimal "
                       "decimations unreachable (R_circ_G > R_circ witnesses).")},
        {"id": "O5", "kind": "proved negative (layout conflict)",
         "statement": ("Radius-optimal and word-optimal reachable layouts can "
                       "be disjoint: certified conflicts at n=7,11,13,14 "
                       "(census) and n=7,11,13,19 (Q_n table); word penalty up "
                       "to 18 in the n<=16 census and 224 for Q_19; radius "
                       "penalty up to 3 for Q_19.")},
        {"id": "O6", "kind": "proved chain + incomparability",
         "statement": ("R_tw <= R_circ <= R_circ_G <= D_circ and "
                       "R_tw <= D_tw <= D_circ; D_tw and R_circ are "
                       "incomparable (both D_tw<R_circ and D_tw>R_circ occur, "
                       "e.g. at n=7,8,10,11).")},
        {"id": "O7", "kind": "honest negative / degeneracies",
         "statement": ("n=4: P_4=Q_4 self-inverse, 0 distinct pairs; n=5: Q_5 "
                       "is a decimation of P_5 so intrinsic values tie at 1; "
                       "n=2: P_2=1; for n=6,9,12,15 (3|n) no conflict or "
                       "penalty occurs in the census.")},
        {"id": "O8", "kind": "scope warning / non-claims",
         "statement": ("All intrinsic coordinates are static support/word "
                       "invariants; no identification with causal complexity "
                       "through B(T) is claimed, no nonlinear or partitioned "
                       "matched pair is constructed, and no quantum, "
                       "special-relativity, physical-spacetime or "
                       "matrix-multiplication/omega>2 claim is made.")},
    ]
    open_questions = [
        "Prove the good-decimation classification D_n=+-<2> (odd n) and D_n={1,n-1} (even n) for all n (currently proved inclusions plus exact certification n<=44).",
        "Closed form for ord(P_n) for odd n (equivalently d_n) and hence for the anticlockwise gap d_n-2.",
        "Exact D_circ(Q_n) for arbitrary n without assuming the D_n classification; closed form for R_circ_G(Q_n).",
        "Asymptotic growth of the maximum layout word penalty and radius penalty over all units and over the Rule-150 family.",
        "Whether the fixed-layout matched-pair word gap d_n-2 is maximal among all intrinsic coordinates on the same pair.",
        "Nonlinear / partitioned multi-rule reachability and a layout-invariant causal separation theorem.",
    ]
    return {"register": register, "open_questions": open_questions}


# ---------------------------------------------------------------------------
# S11. Sources and startup web activity
# ---------------------------------------------------------------------------


def section_sources():
    return {
        "startup_web_search": {
            "search_response_ids": ["my10xucurl72so", "my10xo5h08gz0o"],
            "fetch_response_ids": ["my10xzmo8yyqta", "my10xxhdjppula"],
        },
        "sources": [
            {
                "id": "HSMR2019",
                "authors": "D. Hernandez Serrano, A. Martin del Rey",
                "title": ("A closed formula for the inverse of a reversible "
                          "cellular automaton with (2R+1)-cyclic rule"),
                "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
                "doi": "10.1016/j.amc.2019.03.060",
                "url": ("https://gredos.usal.es/bitstream/handle/10366/161854/"
                        "06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1"),
                "fetched_response_id": "my10xzmo8yyqta",
                "theorems": {
                    "Theorem 1": "general (2R+1)-cyclic inverse transition dipolynomial",
                    "Theorem 4": "Rule-150 inverse D_k(x^3) when (n,3)=1",
                },
                "quote_sha256": {
                    "Theorem 4": "0a2e6c45932cee993f6eaf2b7f7582176546e58e992c048cf2ebb66ad7db1c46",
                    "abstract": "6787147f993ddc9dca42927a863f8a4ef238199d59d009452aa159892858a9fb",
                },
                "caveats": ("journal article; repository PDF; Section 5.1 has an "
                            "apparent n=0 mod 3 typo vs abstract/Theorem 4; "
                            "no novelty is claimed for the inverse formula"),
                "used": ("Rule-150 reversibility iff 3 does not divide n and "
                         "the inverse dipolynomial; our word-metric, layout "
                         "and reachability results are proved self-containedly"),
            },
            {
                "id": "DELREY2013",
                "authors": "A. Martin del Rey",
                "title": ("A Note on the Reversibility Of Elementary Cellular "
                          "Automaton 150 With Periodic Boundary Conditions"),
                "venue": "Romanian J. Inform. Sci. Technol. 16(4) (2013) 365-372",
                "doi": None,
                "url": "https://www.romjist.ro/content/pdf/08-amdelrey.pdf",
                "fetched_response_id": "my10xxhdjppula",
                "theorems": {"Proposition 1": "ECA(150) reversible iff n != 0 mod 3"},
                "quote_sha256": {
                    "Proposition 1": "60df4446b0637bd99ab3cde3707ade50cc72ef36a705274b9809ba88598b6932",
                },
                "caveats": "journal article, no DOI recorded in the fetched PDF",
                "used": "background confirmation of the 3-divisibility criterion",
            },
            {
                "id": "SIBLING_TEXT",
                "caveats": ("committed sibling lanes read as text only, never "
                            "imported or edited"),
                "used": ("R18CA-02/03, R18CAB-02/03/04, R18CAG-03/09, "
                         "R18CAA-02/04, R18CI2-01/05 for conventions and "
                         "prior matched-spectrum / s-window facts"),
            },
        ],
    }
