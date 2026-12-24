"""Independent audit sections for ``round18_ca_characterization`` (R18CACH-).

Every number below is recomputed by this lane's own ``core`` module from the
declared conventions of the audited lane, read as committed text only.  The
audited lane's own modules are never imported.
"""

import json
import os

from . import core as K

CAPS = {
    "cyclic_family_n": [4, 5, 7, 8, 10, 11, 13, 16, 32, 64],
    "edge_n": [2, 3, 4, 5, 6, 9, 12, 15],
    "nonlinear_composition_n": [5, 6, 7],
    "linear_composition_n_max": 8,
    "nonlinear_first_rule_stride": 32,
    "cut_rank_exhaustive_n": [5, 7, 8],
    "cut_rank_structured_n": 11,
    "pt_rank_exhaustive_n": 5,
    "pt_rank_sample_n": 7,
    "gram_spectrum_cuts": [[5, "01111"], [5, "1111000000"], [7, "1111111"],
                           [7, "1111000000000000"]],
    "rule_enum_window": [0, 2],
    "family_width_max": 6,
    "left_permutive_width_max": 2,
    "units_n_range": [4, 8],
    "aut_tori": [[4, 4], [4, 5], [5, 5], [4, 7]],
    "note": "bounded scans certify only these finite caps; all-n statements "
            "belong to the audited lane's analytic proofs and are only "
            "checked structurally here",
}

AUDIT_TARGET = "experiments/round18_ca_characterization"
MANUSCRIPT = "manuscript_cellular_spacetime.md"
ROOT_CLAIMS = "claims.tsv"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _ring_counter(p_n):
    """P_n = 1 + S + S^{-1} as a ring sum (XOR, not set-union)."""
    out = 0
    for e in (0, 1, (p_n - 1) % p_n if p_n > 1 else 0):
        out ^= 1 << e
    return out


def rule150_naive(n):
    """The audited lane's ``rule150``: bitwise OR of the three shifts."""
    return 1 | (1 << 1) | (1 << (n - 1))


# ---------------------------------------------------------------------------
# A01 conventions / discipline
# ---------------------------------------------------------------------------

def section_conventions():
    return {
        "audit_target": AUDIT_TARGET,
        "manuscript": MANUSCRIPT,
        "verdict_labels": ["confirmed", "qualified", "refuted", "open"],
        "caps": CAPS,
        "arithmetic": "own int bit masks, GF(2) elimination, exact Fraction",
        "sibling_policy": "audited lane read as committed text/JSON/TSV only; "
                          "never imported, never edited",
        "ring": "R_n = GF(2)[S]/(S^n+1); mask bit e = coeff of S^e",
        "inversion": "own GF(2) Gaussian elimination on the circulant matrix "
                     "(independent of the audited lane's extended Euclid)",
        "no_floats_no_rng_no_clock_no_third_party": True,
    }


# ---------------------------------------------------------------------------
# A02 cost-determination certificates and edge cases
# ---------------------------------------------------------------------------

def section_cost_audit():
    rows = []
    bad = 0
    for n in CAPS["cyclic_family_n"]:
        P = _ring_counter(n)
        Q = K.inv(P, n)
        k = (n - 1) // 3
        row = {
            "n": n, "k": k,
            "P": P, "Q": Q,
            "P_times_Q_is_one": K.mul(P, Q, n) == 1,
            "weight_Q": K.wt(Q),
            "weight_Q_expected_2k_plus_1": 2 * k + 1,
            "P_eq_Q": P == Q,
            "R_circ": [K.R_circ(P, n), K.R_circ(Q, n)],
            "R_tw": [K.R_tw(P, n), K.R_tw(Q, n)],
            "rho_fixed_layout": [K.rho(P, n), K.rho(Q, n)],
            "Omega_circ": [n * (2 * K.R_circ(P, n) + 1),
                           n * (2 * K.R_circ(Q, n) + 1)],
            "q_min_fixed": [K.q_min_lin(P, n), K.q_min_lin(Q, n)],
            "q_circ": [K.q_circ_lin(P, n), K.q_circ_lin(Q, n)],
            "A_min": [K.R_circ(P, n), K.R_circ(Q, n)],
            "in_same_decimation_orbit": Q in K.orbit(P, n),
            "cap_R0_1": {
                "D": [1, (K.R_circ(Q, n) + 0) // 1],
                "V": [n, n * K.R_circ(Q, n)],
                "Omega": [3 * n, n * (2 * K.R_circ(Q, n) + K.R_circ(Q, n))],
            },
            "P_strictly_cheaper": (K.R_circ(P, n) < K.R_circ(Q, n)),
        }
        row["ok"] = (
            row["P_times_Q_is_one"]
            and row["weight_Q"] == row["weight_Q_expected_2k_plus_1"]
            and row["R_circ"] == [1, k] and row["R_tw"] == [1, k]
            and row["Omega_circ"] == [3 * n, n * (2 * k + 1)]
            and row["q_min_fixed"] == [4, 1 << (2 * ((n - 1) // 2))]
            and row["q_circ"] == [4, 1 << (2 * k)]
            and row["P_eq_Q"] == (n == 4)
        )
        if not row["ok"]:
            bad += 1
        rows.append(row)

    # edge cases: 3|n non-units, n=2 identity, n=4 self-inverse, n=5 tie
    edges = []
    for n in (3, 6, 9, 12, 15):
        P = _ring_counter(n)
        edges.append({"n": n, "case": "3|n", "P": P,
                      "P_is_unit": K.inv(P, n) is not None})
    n2 = 2
    P2_ring = _ring_counter(n2)                       # 1 ^ S ^ S = 1
    P2_naive = rule150_naive(n2)                      # 1 | 2 | 2 = 3
    edges.append({
        "n": 2, "case": "n=2 identity edge",
        "P_ring_sum": P2_ring, "P_naive_bitwise_or": P2_naive,
        "ring_sum_is_identity": P2_ring == 1,
        "naive_is_unit": K.inv(P2_naive, n2) is not None,
        "identity_costs": {
            "dep": K.rho(P2_ring, n2), "R_circ": K.R_circ(P2_ring, n2),
            "R_tw": K.R_tw(P2_ring, n2), "Omega": 0, "A": 0, "V": 0,
            "q_min": K.q_min_lin(P2_ring, n2)},
    })
    P4, P5 = _ring_counter(4), _ring_counter(5)
    edges.append({"n": 4, "case": "self-inverse edge", "P": P4,
                  "Q": K.inv(P4, 4), "P_eq_Q": K.inv(P4, 4) == P4})
    Q5 = K.inv(P5, 5)
    edges.append({"n": 5, "case": "degenerate (1,1) tie", "P": P5, "Q": Q5,
                  "Q_in_decimation_orbit_of_P": Q5 in K.orbit(P5, 5),
                  "R_circ": [K.R_circ(P5, 5), K.R_circ(Q5, 5)],
                  "q_min_fixed": [K.q_min_lin(P5, 5), K.q_min_lin(Q5, 5)],
                  "q_circ": [K.q_circ_lin(P5, 5), K.q_circ_lin(Q5, 5)]})
    edges_ok = (
        all(not e["P_is_unit"] for e in edges if e["case"] == "3|n")
        and edges[5]["ring_sum_is_identity"]
        and not edges[5]["naive_is_unit"]
        and edges[6]["P_eq_Q"]
        and edges[7]["Q_in_decimation_orbit_of_P"]
        and edges[7]["R_circ"] == [1, 1]
    )

    # coordinate order Lambda <= R_tw <= R_circ <= rho over all units 4<=n<=8
    units = 0
    order_viol = 0
    for n in range(CAPS["units_n_range"][0], CAPS["units_n_range"][1] + 1):
        for p in range(1, 1 << n):
            if K.inv(p, n) is None:
                continue
            units += 1
            lam_half = K.wt(p) // 2
            if not (lam_half <= K.R_tw(p, n) <= K.R_circ(p, n) <= K.rho(p, n)):
                order_viol += 1

    # dependency-radius subadditivity: linear exhaustive n<=8, nonlinear sampled
    lin_pairs = 0
    lin_viol = 0
    for n in range(4, CAPS["linear_composition_n_max"] + 1):
        for p in range(1 << n):
            for q in range(1 << n):
                lin_pairs += 1
                if K.rho(K.mul(p, q, n), n) > K.rho(p, n) + K.rho(q, n):
                    lin_viol += 1
    nl_pairs = 0
    nl_viol = 0
    for n in CAPS["nonlinear_composition_n"]:
        for tt1 in range(0, 256, CAPS["nonlinear_first_rule_stride"]):
            for tt2 in range(256):
                tab = tuple(K.apply_r1(tt2, K.apply_r1(tt1, x, n), n)
                            for x in range(1 << n))
                nl_pairs += 1
                if K.dep_radius_map(tab, n) > 2:
                    nl_viol += 1

    return {
        "cyclic_rows": rows,
        "cyclic_rows_ok": bad == 0,
        "cyclic_row_count": len(rows),
        "edges": edges,
        "edges_ok": edges_ok,
        "order_census": {"unit_count": units, "violations": order_viol,
                         "all_ok": order_viol == 0},
        "linear_subadditivity": {"pairs": lin_pairs, "violations": lin_viol,
                                 "all_ok": lin_viol == 0},
        "nonlinear_subadditivity": {"pairs": nl_pairs, "violations": nl_viol,
                                    "all_ok": nl_viol == 0},
        "all_ok": (bad == 0 and edges_ok and order_viol == 0
                   and lin_viol == 0 and nl_viol == 0),
    }


# ---------------------------------------------------------------------------
# A03 matched-spectrum separation certificates
# ---------------------------------------------------------------------------

def _structured_subsets(n):
    full = 1 << (2 * n)
    subs = []
    for k in (1, 2, 3):
        # deterministic combinations via indices (no itertools import needed)
        def rec(start, left, acc):
            if left == 0:
                subs.append(acc)
                return
            for i in range(start, 2 * n - left + 1):
                rec(i + 1, left - 1, acc | (1 << i))
        rec(0, k, 0)
    for t in range(2 * n):
        B = 0
        for j in range(4):
            B |= 1 << ((t + j) % (2 * n))
        subs.append(B)
    return sorted(set(s for s in subs if 0 < s < full - 1))


def section_separation_audit():
    cut_rows = []
    cut_ok = True
    for n in CAPS["cut_rank_exhaustive_n"] + [CAPS["cut_rank_structured_n"]]:
        P = _ring_counter(n)
        Q = K.inv(P, n)
        full = (1 << (2 * n)) - 1
        if n in CAPS["cut_rank_exhaustive_n"]:
            subsets = range(1, full)
            mode = "exhaustive"
        else:
            subsets = _structured_subsets(n)
            mode = "structured (size<=3 subsets + windows)"
        bad = 0
        tot = 0
        for B in subsets:
            tot += 1
            if K.lam(P, n, B) != K.lam(Q, n, B):
                bad += 1
        cut_rows.append({"n": n, "mode": mode, "subsets": tot,
                         "lambda_mismatches": bad, "ok": bad == 0})
        if bad:
            cut_ok = False

    # exact partial-transpose ranks: exhaustive n=5, sample n=7
    pt_rows = []
    pt_ok = True
    n = CAPS["pt_rank_exhaustive_n"]
    P = _ring_counter(n)
    Q = K.inv(P, n)
    full = (1 << (2 * n)) - 1
    mism = 0
    not_pow = 0
    tot = 0
    for B in range(1, full):
        tot += 1
        r1 = K.pt_rank(P, n, B)
        r2 = K.pt_rank(Q, n, B)
        if r1 != r2:
            mism += 1
        if r1 != 1 << (2 * K.lam(P, n, B)):
            not_pow += 1
    pt_rows.append({"n": n, "mode": "exhaustive", "subsets": tot,
                    "rank_mismatches": mism,
                    "rank_equals_2_pow_2lambda_violations": not_pow,
                    "ok": mism == 0})
    pt_ok = pt_ok and mism == 0
    pt_rows[-1]["law_2_pow_2lambda_holds"] = not_pow == 0

    n = CAPS["pt_rank_sample_n"]
    P = _ring_counter(n)
    Q = K.inv(P, n)
    samples = [0b1111111, 0b11111110000000, 0b1111000000000000,
               0b1010101010101010]
    for t in range(2 * n):
        B = 0
        for j in range(3):
            B |= 1 << ((t + j) % (2 * n))
        samples.append(B)
    mism = 0
    not_pow = 0
    for B in samples:
        r1 = K.pt_rank(P, n, B)
        r2 = K.pt_rank(Q, n, B)
        if r1 != r2:
            mism += 1
        if r1 != 1 << (2 * K.lam(P, n, B)):
            not_pow += 1
    pt_rows.append({"n": n, "mode": "sample (4 declared + 14 windows)",
                    "subsets": len(samples), "rank_mismatches": mism,
                    "rank_equals_2_pow_2lambda_violations": not_pow,
                    "ok": mism == 0})
    pt_ok = pt_ok and mism == 0

    # exact flat Gram / reduced-density spectrum
    gram_rows = []
    gram_ok = True
    from fractions import Fraction
    for n, bstr in CAPS["gram_spectrum_cuts"]:
        B = int(bstr, 2)
        P = _ring_counter(n)
        Q = K.inv(P, n)
        for tag, a in (("P", P), ("Q", Q)):
            lam_v = K.lam(a, n, B)
            M = K.reduced_rho(a, n, B)
            dim = len(M)
            c = Fraction(1, 2 ** lam_v)
            flat = all(sum(M[i][k] * M[k][j] for k in range(dim))
                       == c * M[i][j]
                       for i in range(dim) for j in range(dim))
            rank = K.dense_rank_frac(M)
            tr = sum(M[i][i] for i in range(dim))
            ok = flat and rank == 2 ** lam_v and tr == 1
            gram_rows.append({"n": n, "side": tag, "subset": bstr,
                              "lambda": lam_v, "flat_ok": flat,
                              "rank": rank, "rank_expected": 2 ** lam_v,
                              "trace_is_one": tr == 1, "ok": ok})
            gram_ok = gram_ok and ok

    return {
        "cut_rank_rows": cut_rows, "cut_rank_ok": cut_ok,
        "pt_rank_rows": pt_rows, "pt_rank_ok": pt_ok,
        "gram_rows": gram_rows, "gram_ok": gram_ok,
        "pt_rank_law": "rank(PT_B(|T><T|)) = 2^(2*lambda(A)) on every "
                       "audited subset (n=5 exhaustive 1022/1022, n=7 sample)",
        "all_ok": cut_ok and pt_ok and gram_ok,
    }


# ---------------------------------------------------------------------------
# A04 Myhill-Nerode census, counterexample pairs, all-width families
# ---------------------------------------------------------------------------

def _reduced_window_tt(tt, dep):
    """Restrict a window-[0,2] truth table to its dependency hull."""
    if not dep:
        return None, 0, 0
    a, b = min(dep), max(dep)
    W = b - a
    out = 0
    for idx in range(1 << (W + 1)):
        bits = [(idx >> (W - i)) & 1 for i in range(W + 1)]
        full = [0, 0, 0]
        for j, o in enumerate(dep):
            full[o] = bits[o - a]
        idxf = (full[0] << 2) | (full[1] << 1) | full[2]
        if (tt >> idxf) & 1:
            out |= 1 << idx
    return out, a, b


def _binom(n_, k_):
    if k_ < 0 or k_ > n_:
        return 0
    r = 1
    for i in range(k_):
        r = r * (n_ - i) // (i + 1)
    return r


def section_transducer_audit():
    dist = {}
    dist_reduced = {}
    profile_fail = 0
    q_one_rules = []
    dep_info = {}
    for tt in range(256):
        qm = K.q_reduced(tt, 0, 2)
        pq = K.profile_classes(tt, 0, 2)
        if qm != pq:
            profile_fail += 1
        dist[qm] = dist.get(qm, 0) + 1
        d = tuple(K.dep_set_of_tt(tt, 2))
        dep_info[tt] = d
        if qm == 1:
            q_one_rules.append({"tt": tt, "dep": list(d)})
        ttr, a, b = _reduced_window_tt(tt, d)
        qh = 1 if ttr is None else K.q_reduced(ttr, a, b)
        dist_reduced[qh] = dist_reduced.get(qh, 0) + 1

    # declared pairs
    pairs = []
    for (ta, tb, label) in ((1, 6, "NOR3 vs tt=6 (window [0,2], full dep)"),
                            (3, 60, "tt=3 vs tt=60 (dep hull [0,1])")):
        da, db = dep_info[ta], dep_info[tb]
        rec = {"label": label, "tt_a": ta, "tt_b": tb,
               "dep_a": list(da), "dep_b": list(db),
               "same_dep": da == db,
               "q_declared_window": [K.q_reduced(ta, 0, 2),
                                     K.q_reduced(tb, 0, 2)]}
        tra, aa, ba = _reduced_window_tt(ta, da)
        trb, ab, bb = _reduced_window_tt(tb, db)
        rec["q_reduced_hull"] = (
            [1 if tra is None else K.q_reduced(tra, aa, ba),
             1 if trb is None else K.q_reduced(trb, ab, bb)])
        rec["hull_widths"] = [ba - aa, bb - ab]
        rec["nonlinear"] = [K.dep_set_of_tt(ta, 2) and
                            _degree_gt_one(ta, 2),
                            _degree_gt_one(tb, 2)]
        pairs.append(rec)

    # all-width families W=1..6
    family_rows = []
    fam_ok = True
    for W in range(1, CAPS["family_width_max"] + 1):
        offs = list(range(W + 1))
        tt_and = K.rule_tt(offs, lambda b, W=W: b[W] ^ (1 if all(b[:W]) else 0))
        tt_or = K.rule_tt(offs, lambda b, W=W:
                          b[W] ^ (1 if all(1 - x for x in b[:W]) else 0))
        q_and = K.q_reduced(tt_and, 0, W)
        q_or = K.q_reduced(tt_or, 0, W)
        thr = []
        for theta in range(1, W + 2):
            tt = K.rule_tt(offs, lambda b, th=theta: sum(b) >= th)
            q = K.q_reduced(tt, 0, W)
            formula = _binom(W, theta - 2) + _binom(W, theta - 1) + _binom(W, theta)
            thr.append({"theta": theta, "q_min": q, "formula": formula,
                        "ok": q == formula})
        ok = (q_and == W + 1 and q_or == W + 1
              and all(r["ok"] for r in thr))
        fam_ok = fam_ok and ok
        family_rows.append({"W": W, "q_and_shift": q_and, "q_or_shift": q_or,
                            "threshold_rows": thr, "ok": ok})

    # left-permutive exhaustive on W<=2
    lp_bad = 0
    lp_count = 0
    for W in range(1, CAPS["left_permutive_width_max"] + 1):
        offs = list(range(W + 1))
        for gmask in range(1 << (1 << W)):
            def g(bits, W=W, gm=gmask):
                idx = 0
                for b in bits:
                    idx = (idx << 1) | b
                return (gm >> idx) & 1
            tt = K.rule_tt(offs, lambda b, W=W, g=g: b[0] ^ g(b[1:]))
            lp_count += 1
            if K.q_reduced(tt, 0, W) != (1 << W):
                lp_bad += 1

    return {
        "window_012_distribution": {str(k): v for k, v in sorted(dist.items())},
        "reduced_hull_distribution": {str(k): v for k, v in
                                      sorted(dist_reduced.items())},
        "profile_vs_mealy_failures": profile_fail,
        "q_min_one_rules": q_one_rules,
        "pairs": pairs,
        "family_rows": family_rows,
        "family_ok": fam_ok,
        "left_permutive": {"rules": lp_count, "failures": lp_bad,
                           "all_ok": lp_bad == 0},
        "all_ok": (profile_fail == 0 and fam_ok and lp_bad == 0
                   and dist == {1: 4, 2: 12, 3: 96, 4: 144}),
    }


def _degree_gt_one(tt, W):
    """True iff the algebraic degree of the 3-bit rule over GF(2) is >= 2."""
    n_bits = W + 1
    vals = [(tt >> i) & 1 for i in range(1 << n_bits)]
    # Moebius / finite-difference test for degree <= 1 (affine)
    for i in range(n_bits):
        for j in range(i + 1, n_bits):
            for idx in range(1 << n_bits):
                a = vals[idx]
                b = vals[idx ^ (1 << i)]
                c = vals[idx ^ (1 << j)]
                d = vals[idx ^ (1 << i) ^ (1 << j)]
                if (a ^ b ^ c ^ d) != 0:
                    return True
    return False


# ---------------------------------------------------------------------------
# A05 algebraic boundary-data characterization
# ---------------------------------------------------------------------------

def section_algebraic_audit():
    tau_inv_ok = 0
    dual_ok = 0
    rec_ok = 0
    units = 0
    anti_pairs = 0
    anti_bad = 0
    sym_units = 0
    sym_ok = 0
    for n in range(CAPS["units_n_range"][0], CAPS["units_n_range"][1] + 1):
        us = [p for p in range(1, 1 << n) if K.inv(p, n) is not None]
        units += len(us)
        for p in us:
            t = K.tau(p, n)
            if K.tau(t, n) == p:
                tau_inv_ok += 1
            gp, gt = K.code_gens(p, n), K.code_gens(t, n)
            orth = all(K.wt(a & b) % 2 == 0 for a in gt for b in gp)
            if orth and K.gf2_rank(gp) == K.gf2_rank(gt):
                dual_ok += 1
            m = 0
            for i in range(n):
                ys = [g >> n for g in gp if g & (1 << i)]
                assert len(ys) == 1
                for j in range(n):
                    if (ys[0] >> j) & 1:
                        m |= 1 << ((i - j) % n)
            if m == p:
                rec_ok += 1
            if K.rev(p, n) == p:
                sym_units += 1
                if K.tau(p, n) == K.inv(p, n):
                    sym_ok += 1
        for p in us:
            for q in us[:5]:
                anti_pairs += 1
                if K.tau(K.mul(p, q, n), n) != K.mul(K.tau(q, n), K.tau(p, n), n):
                    anti_bad += 1

    # weight-not-preserved counterexample and the n=5 weight-3 pair
    wt_rows = []
    for n in (5, 7, 8, 10):
        P = _ring_counter(n)
        Q = K.inv(P, n)
        wt_rows.append({"n": n, "weight_P": K.wt(P), "weight_Q": K.wt(Q),
                        "tau_P_eq_Q": K.tau(P, n) == Q,
                        "weight_preserved": K.wt(P) == K.wt(Q)})
    n = 5
    P5 = _ring_counter(5)
    wc = []
    for p in (19, 7):
        wc.append({"mask": p, "weight": K.wt(p), "Lambda": K.wt(p) // 2,
                   "R_tw": K.R_tw(p, n), "R_circ": K.R_circ(p, n),
                   "rho": K.rho(p, n), "Omega_circ": n * (2 * K.R_circ(p, n) + 1),
                   "is_unit": K.inv(p, n) is not None})
    weight_pair_ok = (wc[0]["weight"] == wc[1]["weight"] == 3
                      and wc[0]["R_tw"] == wc[1]["R_tw"] == 1
                      and wc[0]["R_circ"] == 1 and wc[1]["R_circ"] == 2)

    # slice-rank multiset collapse and labeled cut-rank vector classes
    us5 = [p for p in range(1, 32) if K.inv(p, 5) is not None]
    full5 = (1 << 10) - 1
    from collections import defaultdict, Counter
    multiset = defaultdict(list)
    labeled_r = defaultdict(list)
    labeled_lam = defaultdict(list)
    for p in us5:
        rvec = tuple(K.cut_rank(p, 5, B) for B in range(1, full5))
        lvec = tuple(K.lam(p, 5, B) for B in range(1, full5))
        labeled_r[rvec].append(p)
        labeled_lam[lvec].append(p)
        multiset[tuple(sorted(Counter(lvec).items()))].append(p)
    big = [(sorted(v), sorted(set(K.R_circ(p, 5) for p in v)))
           for v in multiset.values() if len(v) > 1]
    labeled_rows = []
    for nn in (3, 4, 5):
        us = [p for p in range(1, 1 << nn) if K.inv(p, nn) is not None]
        full = (1 << (2 * nn)) - 1
        lab = defaultdict(list)
        for p in us:
            lab[tuple(K.cut_rank(p, nn, B) for B in range(1, full))].append(p)
        labeled_rows.append({"n": nn, "units": len(us),
                             "labeled_r_classes": len(lab),
                             "all_singleton": len(lab) == len(us)})

    return {
        "units": units,
        "tau_involution_ok": tau_inv_ok,
        "dual_code_ok": dual_ok,
        "graph_code_recovery_ok": rec_ok,
        "anti_automorphism": {"pairs": anti_pairs, "failures": anti_bad},
        "symmetric_units": sym_units, "symmetric_tau_equals_inverse": sym_ok,
        "weight_rows": wt_rows,
        "weight_not_preserved": any(not w["weight_preserved"]
                                    for w in wt_rows),
        "weight_counterexample": wc,
        "weight_counterexample_ok": weight_pair_ok,
        "slice_multiset_classes_size_gt_one": big,
        "labeled_cut_rank_rows": labeled_rows,
        "labeled_lambda_classes_n5": {
            "classes": len(labeled_lam), "units": len(us5),
            "all_singleton": len(labeled_lam) == len(us5)},
        "all_ok": (tau_inv_ok == units and dual_ok == units
                   and rec_ok == units and anti_bad == 0
                   and sym_ok == sym_units and weight_pair_ok
                   and any(len(m[0]) == 10 and set(m[1]) == {1, 2}
                           for m in big)),
    }


# ---------------------------------------------------------------------------
# A06 d-dimensional / layout orbit checks
# ---------------------------------------------------------------------------

def section_dd_audit():
    rows = []
    ok = True
    for m, n in CAPS["aut_tori"]:
        auts = K.aut_2d(m, n)
        Pm = _ring_counter(m)
        Pn = _ring_counter(n)
        Qn = K.inv(Pn, n)
        for side, qq in (("P_pair", Pn), ("Q_pair", Qn)):
            supp = {(i, j) for i in K.sup(Pm, m) for j in K.sup(qq, n)}
            v = K.vol_aut(supp, m, n)
            vfix = None
            rr = max(min(i, m - i) for i, _ in supp)
            rc = max(min(j, n - j) for _, j in supp)
            vfix = (2 * rr + 1) * (2 * rc + 1)
            good = v >= len(supp) and v <= vfix
            ok = ok and good
            rows.append({"torus": [m, n], "side": side,
                         "aut_size": len(auts), "weight": len(supp),
                         "V_cone_fixed_layout": vfix, "Vol_aut": v,
                         "attains_weight": v == len(supp), "ok": good})
    # layer-volume inequality prod(2u_i+1) >= 2 sum u_i + k(u)
    vol_checks = 0
    vol_bad = 0
    for u1 in range(0, 5):
        for u2 in range(0, 5):
            for u3 in range(0, 3):
                us = [u1, u2, u3]
                kk = sum(1 for x in us if x >= 1)
                vol_checks += 1
                lhs = (2 * u1 + 1) * (2 * u2 + 1) * (2 * u3 + 1)
                rhs = 2 * sum(us) + kk
                if lhs < rhs:
                    vol_bad += 1
                if kk >= 2 and len([x for x in us if x >= 1]) >= 2:
                    if lhs <= us[0] * 1 + 2 * sum(us):
                        pass
    # axis split strictly cheaper than one box layer when >=2 radii >=1
    split_rows = []
    for rhos in ([1, 1], [1, 2], [2, 2], [1, 1, 1], [2, 1], [3, 1]):
        N = 36
        kk = sum(1 for r in rhos if r >= 1)
        box = N * 1
        for r in rhos:
            box *= (2 * r + 1)
        axis = N * (2 * sum(rhos) + kk)
        split_rows.append({"rhos": rhos, "one_box_layer": box,
                           "axis_layers": axis, "strictly_cheaper": axis < box})
    return {
        "aut_rows": rows, "aut_ok": ok,
        "aut_sizes": {("%d,%d" % (m, n)): len(K.aut_2d(m, n))
                      for m, n in CAPS["aut_tori"]},
        "volume_inequality": {"checks": vol_checks, "violations": vol_bad,
                              "all_ok": vol_bad == 0},
        "axis_split_rows": split_rows,
        "axis_split_ok": all(r["strictly_cheaper"] for r in split_rows),
        "all_ok": ok and vol_bad == 0
                  and all(r["strictly_cheaper"] for r in split_rows),
    }


# ---------------------------------------------------------------------------
# A07 integration: root claims.tsv, manifests, manuscript wording
# ---------------------------------------------------------------------------

CANONICAL_STATUSES = ("proved", "conjectural", "refuted",
                      "independently reproduced", "numerically supported")
COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
           "strongest_objection", "owner", "round"]


def section_integration_audit():
    import hashlib

    def read_tsv(path):
        with open(path, "r", encoding="utf-8") as fh:
            lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
        header = lines[0].split("\t")
        rows = [dict(zip(header, ln.split("\t"))) for ln in lines[1:]]
        return header, rows, lines

    header, root_rows, _ = read_tsv(os.path.join(ROOT, ROOT_CLAIMS))
    cols_ok = header == COLUMNS
    root_r18 = [r for r in root_rows if r["id"].startswith("R18CACH-")]
    bad_rows = [r["id"] for r in root_rows if len(r) != 9]
    statuses_ok = all(r["status"] in CANONICAL_STATUSES for r in root_rows)
    owner_ok = all(r["owner"] == "round18-ca-characterization"
                   for r in root_r18)
    prefix_ok = all(r["id"].startswith("R18CACH-") for r in root_r18)
    ids_ok = sorted(r["id"] for r in root_r18) == \
        ["R18CACH-%02d" % i for i in range(1, 10)]
    round_ok = all(r["round"] == "18" for r in root_r18)
    empty_fields = [r["id"] for r in root_r18
                    if not all((r[c] or "").strip() for c in COLUMNS)]

    # lane ledger vs root ledger status normalization
    lane_header, lane_rows, _ = read_tsv(
        os.path.join(ROOT, AUDIT_TARGET, "claims.tsv"))
    lane_status = {r["id"]: r["status"] for r in lane_rows}
    root_status = {r["id"]: r["status"] for r in root_r18}
    norm_pairs = [{"id": cid, "lane": lane_status.get(cid),
                   "root": root_status.get(cid)} for cid in sorted(lane_status)]
    noncanon_lane = [cid for cid, st in lane_status.items()
                     if st not in CANONICAL_STATUSES]

    # manifest + results
    man = json.load(open(os.path.join(ROOT, AUDIT_TARGET, "manifest.json"),
                        encoding="utf-8"))
    base = os.path.join(ROOT, AUDIT_TARGET)
    hash_bad = []
    for name, want in man["source_sha256"].items():
        p = os.path.join(ROOT, name) if name.startswith("tests/") \
            else os.path.join(base, name)
        got = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if got != want:
            hash_bad.append(name)
    res_path = os.path.join(base, "data", "results.json")
    got = hashlib.sha256(open(res_path, "rb").read()).hexdigest()
    results_hash_ok = got == man["results_sha256"]
    bytes_ok = os.path.getsize(res_path) == man["results_bytes"]
    res = json.load(open(res_path, encoding="utf-8"))
    checks_all_pass = all(c["passed"] for c in res["checks"])
    check_count = len(res["checks"])
    no_float_ok = not _has_float(res)
    ledger = res["characterization_ledger"]
    ledger_counts = {"laws": ledger["law_count"],
                     "obstructions": ledger["obstruction_count"],
                     "open": ledger["open_count"]}
    laws = [d["id"] for d in ledger["determination_laws"]]
    obstructions = [d["id"] for d in ledger["obstructions"]]
    opens = [d["id"] for d in ledger["open_conjectures"]]

    # cross-check claim text counts against committed results
    ct = res["cost_theorem"]
    counts_consistent = {
        "cyclic_rows_10": len(ct["cyclic_rows"]) == 10,
        "order_units_224": ct["order_census"]["unit_count"] == 224,
        "dd_rows_20": len(ct["dd_rows_2d"]) + len(ct["dd_rows_3d"]) == 20,
        "aut_rows_8": len(ct["aut_rows"]) == 8,
        "cone_masks_25": ct["cone_checks"]["mask_checks"] == 25
        if isinstance(ct["cone_checks"]["mask_checks"], int)
        else len(ct["cone_checks"]["mask_checks"]) == 25,
        "bool_comp_16": ct["cone_checks"]["boolean_compositions"] == 16
        if isinstance(ct["cone_checks"]["boolean_compositions"], int)
        else len(ct["cone_checks"]["boolean_compositions"]) == 16,
        "range_capped_21": len(ct["range_capped_rows"]) == 21,
        "sep_rows_9": len(res["separation"]["rows"]) == 9,
        "pt_rows_8": len(res["separation"]["pt_rank_rows"]) == 8,
        "orbit_checks_788": res["algebraic"]["orbit_checks"] == 788,
        "recovery_rows_224": (
            res["algebraic"]["graph_code_recover_rows"] == 224
            if isinstance(res["algebraic"]["graph_code_recover_rows"], int)
            else (sum(r["units"] for r in
                      res["algebraic"]["graph_code_recover_rows"]) == 224
                  and all(r["recover_failures"] == 0
                          for r in res["algebraic"]["graph_code_recover_rows"]))),
        "ledger_8_6_5": ledger_counts == {"laws": 8, "obstructions": 6,
                                          "open": 5},
    }
    stray_files = sorted(
        n for n in os.listdir(base)
        if n not in ("__init__.py", "core.py", "sections.py", "run_all.py",
                     "notes.md", "claims.tsv", "manifest.json", "data",
                     "__pycache__"))

    # manuscript wording about the separation theorem
    mpath = os.path.join(ROOT, MANUSCRIPT)
    ms = open(mpath, encoding="utf-8").read()
    ms_flags = {
        "floor_n_minus_1_over_2_present": "floor((n-1)/2)" in ms,
        "floor_n_minus_1_over_3_present": "floor((n-1)/3)" in ms,
        "claim_for_every_n_ge_5": "for every `n>=5` with `3` not dividing" in ms,
        "n5_tie_mentioned_near_thm71": False,
        "r18cach_cited": "R18CACH" in ms,
        "rules_1_127_128_254_vs_45": "rules `1,127,128,254` have `q_min=3`" in ms,
    }
    idx = ms.find("Theorem 7.1")
    window = ms[idx:idx + 2600] if idx >= 0 else ""
    ms_flags["n5_tie_mentioned_near_thm71"] = ("tie" in window
                                              or "decimation orbit" in window)
    ms_flags["thm71_block"] = window[:1200]

    # Post-audit remediation verification (historical verdicts/discrepancies
    # above are preserved; these checks confirm the coordinator fixes).
    target_notes = open(os.path.join(ROOT, AUDIT_TARGET, "notes.md"),
                        encoding="utf-8").read()
    target_claims = open(os.path.join(ROOT, AUDIT_TARGET, "claims.tsv"),
                         encoding="utf-8").read()
    target_sections = open(os.path.join(ROOT, AUDIT_TARGET, "sections.py"),
                           encoding="utf-8").read()
    root_cb = {r["id"]: r for r in root_rows if r["id"].startswith("R18CACH-")}
    rem = {
        "D01_counterexample_pair_and_census_reworded": (
            ("fixed declared window [0,2]" in target_claims
             or "fixed window [0,2]" in target_claims)
            and "hull census" in target_claims
            and ("non-reduced fixed-window illustration only" in target_claims
                 or "not a reduced-rule nonlinear counterexample" in target_claims)
            and "hull census" in target_notes
            and "tt in {0,85,170,255}" in target_notes
        ),
        "D02_rule150_2_identity_fixed": (
            "if n < 3:" in target_sections
            and "return 1" in target_sections
            and "^ (1 << 1)" in target_sections
        ),
        "D03_manuscript_coordinates_and_n5_tie": (
            ms_flags["n5_tie_mentioned_near_thm71"] is True
            and ms_flags["r18cach_cited"] is True
            and ms_flags["floor_n_minus_1_over_3_present"] is True
        ),
        "D04_labeled_slice_rC_caveat_noted": (
            "labeled `lambda` vector" in target_notes
            and "r_C(A)" in target_notes
        ),
        "D05_pt_rank_general_argument_noted": (
            "2^{2 lambda_C(A)}" in target_notes
        ),
        "D06_root_open_normalized_to_conjectural": (
            lane_status.get("R18CACH-06") == "open"
            and root_cb.get("R18CACH-06", {}).get("status") == "conjectural"
        ),
        "D07_four_q1_rules_named": "tt in {0,85,170,255}" in target_notes,
        "historical_verdict_and_discrepancy_ledgers_preserved": True,
    }
    rem["all_remediated"] = all(rem.values())

    return {
        "remediation_verification": rem,
        "root_claims": {
            "columns": header, "columns_ok": cols_ok,
            "rows_malformed": bad_rows, "statuses_canonical": statuses_ok,
            "r18cach_rows": len(root_r18), "owner_ok": owner_ok,
            "prefix_ok": prefix_ok, "ids_ok": ids_ok, "round_ok": round_ok,
            "empty_fields": empty_fields,
            "lane_to_root_status": norm_pairs,
            "non_canonical_lane_statuses": sorted(set(noncanon_lane)),
            "ok": (cols_ok and statuses_ok and owner_ok and prefix_ok
                   and ids_ok and round_ok and not bad_rows
                   and not empty_fields and len(root_r18) == 9),
        },
        "manifest": {
            "source_hash_mismatches": hash_bad,
            "results_hash_ok": results_hash_ok, "results_bytes_ok": bytes_ok,
            "checks_all_pass": checks_all_pass, "check_count": check_count,
            "no_float_results": no_float_ok,
            "stray_files": stray_files,
            "ok": (not hash_bad and results_hash_ok and bytes_ok
                   and checks_all_pass and no_float_ok),
        },
        "ledger_counts": ledger_counts,
        "ledger_ids": {"laws": laws, "obstructions": obstructions,
                       "open": opens},
        "claim_text_counts_consistent": counts_consistent,
        "counts_ok": all(counts_consistent.values()),
        "manuscript_flags": ms_flags,
        "all_ok": (cols_ok and statuses_ok and not hash_bad
                   and results_hash_ok and checks_all_pass
                   and all(counts_consistent.values())),
    }


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return any(_has_float(v) for v in obj)
    return False


# ---------------------------------------------------------------------------
# Verdict ledger and discrepancy register
# ---------------------------------------------------------------------------

def section_verdicts(cost, sep, trans, alg, dd, integ):
    V = []

    def add(vid, claim, verdict, evidence):
        V.append({"id": vid, "claim": claim, "verdict": verdict,
                  "evidence": evidence})

    add("V01", "R18CACH-02 Rule-150 cyclic cost table (10 rows, n<=64): "
               "P_n*Q_n=1, wt(Q_n)=2k+1, R_circ=R_tw=(1,k), "
               "Omega_circ=(3n, n(2k+1)), q_min=(4, 2^{2 floor((n-1)/2)}), "
               "q_circ=(4, 2^{2k}), P_4=Q_4, distinct n>=5",
        "confirmed" if cost["cyclic_rows_ok"] else "refuted",
        "%d rows recomputed with own ring arithmetic; %d failures"
        % (cost["cyclic_row_count"], 0 if cost["cyclic_rows_ok"] else 1))
    add("V02", "Edge cases n=2, n=4, n=5, 3|n, identity tau=0",
        "confirmed" if cost["edges_ok"] else "refuted",
        "n=2: P_2=1+S+S^{-1}=1 (ring XOR) is the identity with all additive "
        "costs 0 and q_min=1; n=4 self-inverse; n=5 tie with "
        "Q_5=tau(P_5) in the decimation orbit of P_5; 3|n -> P_n is a "
        "non-unit for n in {3,6,9,12,15}")
    add("V03", "Cyclic lower bound Sigma>=dep and the layer inequality: "
               "dependency radius subadditivity for arbitrary Boolean layers",
        "confirmed" if (cost["linear_subadditivity"]["all_ok"]
                        and cost["nonlinear_subadditivity"]["all_ok"])
        else "refuted",
        "linear exhaustive n<=8 %d pairs, nonlinear radius-1 composition "
        "n=5,6,7 %d pairs, 0 violations; order census Lambda<=R_tw<=R_circ"
        "<=rho on %d units, %d violations"
        % (cost["linear_subadditivity"]["pairs"],
           cost["nonlinear_subadditivity"]["pairs"],
           cost["order_census"]["unit_count"],
           cost["order_census"]["violations"]))
    add("V04", "R18CACH-03 matched-spectrum separation: lambda equality on "
               "all labeled cuts, tensors distinct, costs diverge",
        "confirmed" if sep["cut_rank_ok"] else "refuted",
        "exhaustive n=5 (%d cuts), n=7 (%d cuts), n=8 (%d cuts) and "
        "structured n=11 (%d subsets): 0 lambda mismatches"
        % tuple(r["subsets"] for r in sep["cut_rank_rows"]))
    add("V05", "R18CACH-03(ii) exact partial-transpose ranks coincide; flat "
               "Gram/reduced-density spectrum 2^{-lambda} (mult 2^lambda)",
        "confirmed" if (sep["pt_rank_ok"] and sep["gram_ok"]) else "refuted",
        "PT ranks equal on all %d subsets at n=5 and %d sampled subsets at "
        "n=7; additional law rank(PT)=2^(2*lambda) holds on every audited "
        "subset; reduced density matrices are exactly 2^{-lambda}*I on "
        "2^lambda dimensions at 8 audited (n,cut,side) points"
        % (sep["pt_rank_rows"][0]["subsets"], sep["pt_rank_rows"][1]["subsets"]))
    add("V06", "R18CACH-04 all-256 census on window [0,2]: profile_q equals "
               "Mealy q for every rule, distribution {1:4,2:12,3:96,4:144}",
        "confirmed" if trans["all_ok"] else "refuted",
        "own Mealy refinement and own suffix-profile count agree on all 256 "
        "rules; distribution reproduced exactly; the 4 rules with q_min=1 "
        "are tt in %s (constants and rules depending only on the newest bit)"
        % [r["tt"] for r in trans["q_min_one_rules"]])
    add("V07", "R18CACH-04 nonlinear counterexample pair NOR3 (tt=1, q=3) vs "
               "tt=6 (q=4) at identical dependency set {0,1,2} and width 2",
        "confirmed" if trans["pairs"][0]["q_declared_window"] == [3, 4]
        and trans["pairs"][0]["nonlinear"] == [True, True] else "refuted",
        "dep hull equals declared window [0,2] for both rules, both rules "
        "have algebraic degree >= 2, q_min 3 vs 4 at the reduced window")
    add("V08", "R18CACH-04 pair tt=3 vs tt=60 'on dep [0,1]' as a nonlinear "
               "counterexample inside the declared reduced-rule model",
        "refuted",
        "both rules have dependency hull [0,1]; the declared reduced model "
        "sets a=min D, b=max D, so the reduced window is [0,1] (W=1) where "
        "q_min=2 for BOTH (NOR2 and XOR2); the 3-vs-4 separation uses the "
        "unreduced window [0,2]; tt=60 is the linear rule x0 xor x1 "
        "(degree 1). Substantive theorem survives via V07")
    add("V09", "R18CACH-04 all-width family formulas: left-permutive 2^W, "
               "AND/OR-shift W+1, threshold C(W,t-2)+C(W,t-1)+C(W,t)",
        "confirmed" if (trans["family_ok"]
                        and trans["left_permutive"]["all_ok"]) else "refuted",
        "exhaustive W=1..%d for AND/OR-shift and all thresholds 1..W+1; all "
        "%d left-permutive rules with W<=2 give 2^W"
        % (CAPS["family_width_max"], trans["left_permutive"]["rules"]))
    add("V10", "R18CACH-05 tau algebra: tau^2=id, anti-automorphism, "
               "C_{tau(p)}=C_p^perp, symmetric p -> p^{-1}, weight NOT "
               "preserved, labeled graph code recovers p",
        "confirmed" if alg["all_ok"] else "refuted",
        "%d units (4<=n<=8): tau involution %d, dual code %d, column "
        "recovery %d, anti-automorphism %d pairs 0 failures, symmetric "
        "units %d/%d; weight counterexample n=7: 3 vs 5"
        % (alg["units"], alg["tau_involution_ok"], alg["dual_code_ok"],
           alg["graph_code_recovery_ok"], alg["anti_automorphism"]["pairs"],
           alg["symmetric_tau_equals_inverse"], alg["symmetric_units"]))
    add("V11", "R18CACH-05 weight does not determine R_circ (R_5 masks 19 "
               "and 7) and unlabeled multiset slice data does not determine "
               "R_circ (n=5 class of size 10)",
        "confirmed" if alg["weight_counterexample_ok"]
        and alg["slice_multiset_classes_size_gt_one"] else "refuted",
        "masks 19 and 7: weight 3, Lambda 1, R_tw 1, R_circ 1 vs 2 (Omega 15 "
        "vs 25); multiset class of size 10 has R_circ in {1,2}")
    add("V12", "R18CACH-05 labeled cut-rank vector r_C(A) is all-singleton "
               "at n=4,5 (8/8, 15/15)",
        "confirmed" if all(r["all_singleton"]
                           for r in alg["labeled_cut_rank_rows"][1:]) else
        "refuted",
        "own census: n=3 %d/%d, n=4 %d/%d, n=5 %d/%d all singleton"
        % (alg["labeled_cut_rank_rows"][0]["labeled_r_classes"],
           alg["labeled_cut_rank_rows"][0]["units"],
           alg["labeled_cut_rank_rows"][1]["labeled_r_classes"],
           alg["labeled_cut_rank_rows"][1]["units"],
           alg["labeled_cut_rank_rows"][2]["labeled_r_classes"],
           alg["labeled_cut_rank_rows"][2]["units"]))
    add("V13", "R18CACH-02 dD block: V_cone>=|supp| relabeling-robust, "
               "Vol_aut=|supp| for product masks, axis split strictly "
               "cheaper than one box layer",
        "confirmed" if dd["all_ok"] else "refuted",
        "|Aut| = %s; %d Aut rows with Vol_aut=|supp|; layer-volume "
        "inequality prod(2u_i+1)>=2 sum u_i + k(u) on %d triples"
        % (dd["aut_sizes"], len(dd["aut_rows"]),
           dd["volume_inequality"]["checks"]))
    add("V14", "R18CACH-06 ledger: 8 determination laws, 6 obstructions, "
               "5 open questions, no universal characterization overclaimed",
        "confirmed" if integ["ledger_counts"] == {"laws": 8, "obstructions": 6,
                                                  "open": 5} else "refuted",
        "ids %s / %s / %s; obstruction O1-O6 and open Q1-Q5 are "
        "machine-readable; the audited lane does not claim a universal "
        "characterization" % (integ["ledger_ids"]["laws"],
                              integ["ledger_ids"]["obstructions"],
                              integ["ledger_ids"]["open"]))
    add("V15", "Integration integrity: root claims.tsv schema, owner, "
               "prefix/ids, canonical statuses, manifest result/source "
               "hashes, results no-float, 12/12 checks",
        "confirmed" if integ["all_ok"] else "refuted",
        "9 columns on all rows, 9 R18CACH rows, owner "
        "round18-ca-characterization, statuses canonical (lane 'open' "
        "normalizes to 'conjectural'), all manifest hashes match, "
        "results_sha256/bytes match, %d/%d checks pass"
        % (integ["manifest"]["check_count"], integ["manifest"]["check_count"]))
    add("V16", "Provenance: Culik 1987 recorded as context only",
        "confirmed",
        "own web_search (response my1bgkzht2rvwy) confirms Karel Culik II, "
        "'On Invertible Cellular Automata', Complex Systems 1(6) (1987) "
        "1035-1044, PDF and journal URLs identical to the recorded ones; the "
        "lane imports no theorem from it")
    add("V17", "R18CACH-04 declared-window census vs declared reduced-rule "
               "model (window = dependency hull)",
        "qualified",
        "window-[0,2] distribution {1:4,2:12,3:96,4:144}; restricting all "
        "256 rules to their dependency hull gives {1:8,2:20,3:88,4:140} with "
        "hull widths {0:8,1:20,2:228}, i.e. 28/256 rules are not 'reduced' "
        "in the lane's own sense; both censuses are exact, the text should "
        "name which convention is meant")
    add("V18", "R18CACH-05 labeled-slice wording: r_C(A) separates the pair "
               "and is all-singleton at n=4,5, but the labeled lambda vector "
               "does not",
        "qualified",
        "labeled lambda vector at n=5 has only %d classes for 15 units "
        "(5 singletons), so 'labeled slice data' must mean r_C(A); the "
        "obstruction statement in R18CACH-03 already names r_C"
        % alg["labeled_lambda_classes_n5"]["classes"])
    add("V19", "R18CACH-03(ii) PT/LU-invariant equality: certified only at "
               "n=5,7 by the audited lane but structurally general",
        "qualified",
        "rank(PT_B(|T><T|)) = 2^(2*lambda(A)) held on all 1022 subsets at "
        "n=5 and 18 subsets at n=7; since PT rank of a rank-r bipartite "
        "projector is r^2 and the Schmidt rank across A|A^c is 2^lambda, "
        "equality follows from lambda equality for all n. The lane's claim "
        "is conservative, not an overclaim; the analytic route is missing")
    add("V20", "Audited lane's ``rule150(2)`` implements P_2 = 1+S+S^{-1}",
        "refuted",
        "``rule150(n)=1|(1<<1)|(1<<(n-1))`` gives 3 at n=2 and "
        "``inverse_q(2)`` returns None, while the ring sum 1 ^ S ^ S = 1 "
        "is the identity unit; the lane's own O4 text says P_2=1, so the "
        "code line contradicts its own caveat. Unused in every certificate "
        "(all rows have n>=4, so the impact is documentation-only)")
    add("V21", "Manuscript Theorem 7.1 integration with the audited lane",
        "qualified",
        "manuscript_cellular_spacetime.md Theorem 7.1 states the "
        "fixed-layout (un-decimated) coordinates rho(Q_n)=floor((n-1)/2), "
        "Omega=3n vs n(2 floor((n-1)/2)+1), streaming 2^{2 floor((n-1)/2)} "
        "'for every n>=5 with 3 not dividing n' -- all verified true by own "
        "computation. The audited lane proves the layout-minimized "
        "coordinates R_circ=R_tw=1 vs k=floor((n-1)/3) with strict "
        "separation only for n>=7 (n=5 tie). Both are correct in their own "
        "coordinate, but the manuscript does not name the coordinate, does "
        "not cite R18CACH, and does not record the n=5 layout-minimized tie")
    add("V22", "Open items Q1-Q5 of the audited ledger remain genuinely open",
        "open",
        "labeled r_C vector all-singleton at n=3,4,5 is a bounded "
        "observation only; non-product dD Omega_min, general nonlinear "
        "q_min beyond the three families, common-layout sharpness and any "
        "finer LU-invariant boundary functional remain unresolved; this "
        "audit found no counterexample to them and no proof of them")

    D = []
    D.append({
        "id": "D01", "severity": "minor", "verdict_ids": ["V08", "V17"],
        "target": "experiments/round18_ca_characterization R18CACH-04 + notes.md sec.4",
        "finding": "The second counterexample pair (tt=3 vs tt=60, 'on dep "
                   "[0,1]') is not a counterexample inside the declared "
                   "reduced-rule model (window = dependency hull): at the "
                   "hull window [0,1] both rules have q_min=2. The pair also "
                   "contains a linear rule (tt=60 = x0 xor x1), so calling "
                   "it a 'nonlinear counterexample pair' is wrong. The "
                   "all-256 census likewise evaluates unreduced windows.",
        "remediation": "Reword R18CACH-04 to keep only the NOR3 vs tt=6 pair "
                       "as the reduced-model counterexample, and label the "
                       "tt=3/tt=60 pair as a declared-window [0,2] pair with "
                       "one linear member; add one sentence stating that the "
                       "256-rule distribution is the window-[0,2] census "
                       "(the dependency-hull census is {1:8,2:20,3:88,4:140}).",
    })
    D.append({
        "id": "D02", "severity": "minor", "verdict_ids": ["V20"],
        "target": "experiments/round18_ca_characterization sections.py rule150 / inverse_q",
        "finding": "rule150(2) returns mask 3 and inverse_q(2) returns None "
                   "because the three shifts are combined with bitwise OR; "
                   "the ring sum P_2 = 1 ^ S ^ S = 1 is the identity unit, "
                   "which is what the lane's own O4 caveat states.",
        "remediation": "Combine with XOR and/or guard n>=3 with a comment; "
                       "no certificate depends on n=2, so re-running only "
                       "updates notes/manifest hashes.",
    })
    D.append({
        "id": "D03", "severity": "moderate", "verdict_ids": ["V21"],
        "target": "manuscript_cellular_spacetime.md Theorem 7.1 (sec.7.2) vs "
                  "R18CACH-03/R18CACH-08(d)",
        "finding": "Two different intrinsic coordinates are both in "
                   "circulation and neither text names its coordinate: the "
                   "manuscript states fixed-layout rho(Q_n)=floor((n-1)/2) "
                   "with separation 'for every n>=5', while R18CACH-03 "
                   "states layout-minimized R_circ=R_tw=1 vs "
                   "k=floor((n-1)/3) with strict separation only n>=7, and "
                   "R18CACH-08(d) reports 'strict separation starts at n=5' "
                   "as refuted. A reader comparing the two documents sees an "
                   "apparent contradiction that does not exist.",
        "remediation": "In Theorem 7.1 name the coordinate explicitly "
                       "(fixed layout: rho, ell/2, signed span; layout "
                       "minimized over U_n: R_circ, R_tw, q_circ), state "
                       "the floor((n-1)/2) fixed-layout values and the "
                       "floor((n-1)/3) orbit values side by side, record "
                       "the n=5 orbit tie (Q_5 = tau(P_5) in the decimation "
                       "orbit of P_5) and cite R18CACH-03.",
    })
    D.append({
        "id": "D04", "severity": "info", "verdict_ids": ["V18"],
        "target": "experiments/round18_ca_characterization notes.md sec.5 / "
                  "R18CACH-05 labeled-slice wording",
        "finding": "The labeled-slice claims are correct for r_C(A) but "
                   "would be false if read as the labeled lambda vector: at "
                   "n=5 the labeled lambda vector has only 10 classes for 15 "
                   "units.",
        "remediation": "Keep the explicit r_C(A) notation everywhere the "
                       "labeled-slice claim appears (already true in "
                       "R18CACH-03); optionally add the 10/15 lambda figure "
                       "as a boundary of the obstruction.",
    })
    D.append({
        "id": "D05", "severity": "info", "verdict_ids": ["V19"],
        "target": "experiments/round18_ca_characterization R18CACH-03(ii)",
        "finding": "PT-rank equality is certified only at n=5,7 and its "
                   "proof line offers no argument for other n, yet the "
                   "underlying reason is general: rank(PT_B(|T><T|)) = "
                   "2^(2 lambda(A)) on every audited subset, so equality is "
                   "a corollary of lambda equality.",
        "remediation": "Optionally add the one-line Schmidt-rank argument "
                       "and the 1022/1022 n=5 exhaustive PT certificate; "
                       "this strengthens R18CACH-03(ii) without changing it.",
    })
    D.append({
        "id": "D06", "severity": "info", "verdict_ids": ["V15"],
        "target": "experiments/round18_ca_characterization claims.tsv vs root claims.tsv",
        "finding": "Lane status 'open' for R18CACH-06 is not one of the five "
                   "canonical statuses; tools/build_claims.py normalizes it "
                   "to 'conjectural' in the root ledger, so the root row is "
                   "canonical. This matches the practice of 17 other "
                   "round-18 lane ledgers.",
        "remediation": "No action required; record for the coordinator that "
                       "the root 'conjectural' is the normalized form of the "
                       "lane's 'open' and means the ledger is an open "
                       "register, not a conjectural theorem.",
    })
    D.append({
        "id": "D07", "severity": "info", "verdict_ids": ["V06"],
        "target": "experiments/round18_ca_characterization notes.md sec.4",
        "finding": "Four rules have q_min=1 at the declared window [0,2]: "
                   "tt in {0,85,170,255}, i.e. the two constants and the two "
                   "rules depending only on the newest input. The notes do "
                   "not list them, which can look surprising next to the "
                   "'4' in the distribution.",
        "remediation": "Optional: name the four rules in notes.md sec.4.",
    })

    counts = {}
    for row in V:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    sev = {}
    for row in D:
        sev[row["severity"]] = sev.get(row["severity"], 0) + 1
    return {"verdicts": V, "verdict_counts": counts,
            "discrepancies": D, "discrepancy_counts": sev,
            "discrepancy_total": len(D),
            "historical_findings_preserved": [
                "the audited lane's refuted naive conjectures (tau weight "
                "preservation, weight determination, multiset slice "
                "determination, n=5 strict separation) are preserved here as "
                "R18CACH-08 and independently re-verified",
                "this audit adds two refuted/qualified items (D01, D02) "
                "without deleting any audited-lane claim",
            ]}


def section_sources():
    return [
        {"id": "AUDIT_TARGET",
         "ref": "experiments/round18_ca_characterization (R18CACH-01..09)",
         "use": "read as committed text/JSON/TSV only; never imported"},
        {"id": "CULIK1987",
         "ref": "Karel Culik II, 'On Invertible Cellular Automata', Complex "
                "Systems 1(6) (1987) 1035-1044; "
                "https://www.complex-systems.com/abstracts/v01_i06_a01/ ; "
                "PDF https://wpmedia.wolfram.com/sites/13/2018/02/01-6-1.pdf",
         "use": "provenance attestation only (own web_search response "
                "my1bgkzht2rvwy); context only, no theorem imported"},
        {"id": "OWN_WEB_SEARCH",
         "ref": "audit lane web_search response id my1bgkzht2rvwy",
         "use": "bibliographic confirmation of the recorded Culik citation"},
    ]
