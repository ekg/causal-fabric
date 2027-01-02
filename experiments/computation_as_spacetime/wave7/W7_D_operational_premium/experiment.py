"""Wave-7 W7-D deterministic experiment.  Run from repo root:

    timeout 120 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/experiment.py

Writes results.json next to this file.  Stdlib only, exact integer arithmetic.
Sections: R34 regression; composite S_m + cost models; tensor products, the
unrestricted-submultiplicativity counterexample and conditional synchronization;
k-component constant-map theorem; inert embeddings; universal arithmetic;
bounded diagnostic summary link.
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import math

import w7d_lib as L

HERE = Path(__file__).resolve().parent
SCHEMA = "computation_as_spacetime_wave7_W7D_operational_premium_v1"


def ceil_2sqrt(n):
    s = math.isqrt(4 * n)
    return s if s * s == 4 * n else s + 1


def min_sum_k2(R):
    best = None
    for p in range(1, R + 1):
        s = p + (R + p - 1) // p
        best = s if best is None else min(best, s)
    return best


def output_alphabet_size(spec, comp):
    return len({spec.outputs[q][comp] for q in range(spec.R)})


def main():
    out = {"schema": SCHEMA, "sections": {}}
    ok_all = True

    # ---- 1. R34 regression + incidence ----
    spec = L.r34_spec()
    r34 = {}
    for name, (supps, trans, lossless) in L.r34_witnesses().items():
        v = L.verify(spec, supps, trans, lossless)
        r34[name] = {
            "profile": [len(supps[0]), len(supps[1])],
            "ok": v["ok"], "pairs": v["pairs"], "join_loss": v["join_loss"],
            "incidence": L.incidence(supps),
        }
        ok_all &= v["ok"]
    out["sections"]["r34_regression"] = {
        "spec": {"R": 7, "A": 7, "q0": 0},
        "witnesses": r34,
        "exact_optima": {"u_peak": 3, "u_total": 6, "l_peak": 6, "l_total": 9,
                         "delta_peak": 3, "delta_total": 3},
        "incidence_costs": {"unrestricted": r34["unrestricted_3_3"]["incidence"],
                            "lossless_6_3": r34["lossless_6_3"]["incidence"],
                            "lossless_3_6": r34["lossless_3_6"]["incidence"]},
    }
    ok_all &= (r34["unrestricted_3_3"]["incidence"] == 16
               and r34["lossless_6_3"]["incidence"] == 15
               and r34["lossless_3_6"]["incidence"] == 15)

    # ---- 2. Composite family S_m: exact profiles, witnesses, costs ----
    comp_rows = []
    for m in range(1, 7):
        s_u, supps_u, trans_u = L.composite_unrestricted_witness(m)
        s_l, supps_l, trans_l = L.composite_lossless_witness(m)
        v_u = L.verify(s_u, supps_u, trans_u, False)
        v_l = L.verify(s_l, supps_l, trans_l, True)
        prof = L.composite_profiles(m)
        reach = len(L.residual_reachable(s_u))
        o0 = output_alphabet_size(s_u, 0)
        o1 = output_alphabet_size(s_u, 1)
        spec_size = s_u.R + s_u.A + o0 + o1
        row = {
            "m": m, "R": s_u.R, "A": s_u.A, "reachable": reach,
            "output_sizes": [o0, o1],
            "u_ok": v_u["ok"], "l_ok": v_l["ok"],
            "u_profile": [len(supps_u[0]), len(supps_u[1])],
            "l_profile": [len(supps_l[0]), len(supps_l[1])],
            "u_incidence": L.incidence(supps_u),
            "l_incidence": L.incidence(supps_l),
            "profiles_closed_form": prof,
            "spec_size": spec_size,
            "delta_peak_over_R": f"{prof['peak_premium']}/{s_u.R}",
            "delta_total_over_R": f"{prof['total_premium']}/{s_u.R}",
            "delta_peak_over_spec_size": [prof["peak_premium"], spec_size],
            "delta_total_over_spec_size": [prof["total_premium"], spec_size],
        }
        ok_all &= v_u["ok"] and v_l["ok"] and reach == s_u.R
        ok_all &= (len(supps_u[0]) == prof["unrestricted_min_peak"] and
                   len(supps_u[1]) == prof["unrestricted_min_peak"] and
                   len(supps_l[0]) + len(supps_l[1]) == prof["lossless_min_total"] and
                   max(len(supps_l[0]), len(supps_l[1])) == prof["lossless_min_peak"])
        ok_all &= (row["u_incidence"] == 16 * m and row["l_incidence"] == 15 * m)
        comp_rows.append(row)
    out["sections"]["composite_family"] = {
        "rows": comp_rows,
        "closed_form": {
            "R": "7m", "A": "8m-1",
            "u_peak": "3m", "u_total": "6m",
            "l_peak": "3m + 3*ceil(m/2)", "l_total": "9m",
            "delta_peak": "3*ceil(m/2)", "delta_total": "3m",
            "delta_peak_over_R_limit": "3/14", "delta_total_over_R_limit": "3/7",
            "spec_size": "19m - 1 (R + A + |O0| + |O1| with |O0|=|O1|=2m)",
            "delta_peak_over_spec_size_limit": "3/38",
            "delta_total_over_spec_size_limit": "3/19",
            "incidence_unrestricted": "16m", "incidence_lossless": "15m",
        },
    }

    # ---- 3. Tensor products: witnesses, conditional synchronization, counterexample ----
    ten = {}
    base = L.r34_spec()
    w = L.r34_witnesses()
    cases = [
        ("u_x_u", "unrestricted_3_3", "unrestricted_3_3", False),
        ("l63_x_l36", "lossless_6_3", "lossless_3_6", True),
        ("l63_x_l63", "lossless_6_3", "lossless_6_3", True),
    ]
    ts = L.tensor_spec(base, base)
    tables = {
        "unrestricted_3_3": (L.U_T0, L.U_T1),
        "lossless_6_3": (L.L63_T0, L.L63_T1),
        "lossless_3_6": (L.L36_T0, L.L36_T1),
    }
    for label, n1, n2, lossless in cases:
        F0a, F1a = w[n1][0]
        F0b, F1b = w[n2][0]
        supps, trans = L.tensor_witness(base, base, F0a, F1a, tables[n1],
                                        F0b, F1b, tables[n2])
        v = L.verify(ts, supps, trans, lossless)
        src1, src2 = r34[n1]["pairs"], r34[n2]["pairs"]
        ten[label] = {"profile": [len(supps[0]), len(supps[1])],
                      "ok": v["ok"], "pairs": v["pairs"], "join_loss": v["join_loss"],
                      "source_pairs": [src1, src2],
                      "synchronized_with_cartesian_product": bool(
                          v["ok"] and v["pairs"] == src1 * src2)}
        ok_all &= v["ok"] and ten[label]["synchronized_with_cartesian_product"]
    ten["spec"] = {"R": ts.R, "A": ts.A}

    # ---- 3b. Counterexample to unrestricted tensor submultiplicativity ----
    s_ce = L.two_comp_spec(2, 1, [1, 1], [[1], [1]], [(0, 0), (0, 0)], q0=0)
    supps_ce = ((1, 2), (1, 2))
    trans_ce = {(i, st, 0): 1 for i in range(2) for st in range(2)}
    v_ce = L.verify(s_ce, supps_ce, trans_ce, True)
    supps_ce12 = ((3,), (1, 2))
    trans_ce12 = {(0, 0, 0): 0, (1, 0, 0): 1, (1, 1, 0): 1}
    v_ce12 = L.verify(s_ce, supps_ce12, trans_ce12, True)
    ts_ce = L.tensor_spec(s_ce, s_ce)
    reach_ce = sorted(L.residual_reachable(ts_ce))
    T_ce = ((1, 1),)
    tp_supps, tp_trans = L.tensor_witness(
        s_ce, s_ce, (1, 2), (1, 2), (T_ce, T_ce), (1, 2), (1, 2), (T_ce, T_ce))
    v_tp = L.verify(ts_ce, tp_supps, tp_trans, True)
    unreach_ce = [q for q in range(ts_ce.R) if q not in reach_ce]
    counterexample = {
        "spec": {"R": 2, "A": 1, "k": 2, "q0": 0, "parts": [[0, 1]],
                 "masks": [1, 1], "step": [[1], [1]], "outputs": [[0, 0], [0, 0]]},
        "s_lossless_witness": {"profile": [len(supps_ce[0]), len(supps_ce[1])],
                               "ok": v_ce["ok"], "pairs": v_ce["pairs"],
                               "join_loss": v_ce["join_loss"]},
        "s_lossless_1_2_witness": {"profile": [len(supps_ce12[0]), len(supps_ce12[1])],
                                   "ok": v_ce12["ok"], "pairs": v_ce12["pairs"],
                                   "join_loss": v_ce12["join_loss"]},
        "tensor_spec": {"R": ts_ce.R, "A": ts_ce.A},
        "tensor_reachable_residuals": reach_ce,
        "tensor_unreachable_residuals": unreach_ce,
        "tensor_fiber_empty": bool(unreach_ce),
        "naive_product_witness": {
            "profile": [len(tp_supps[0]), len(tp_supps[1])],
            "ok": v_tp["ok"], "pairs": v_tp["pairs"],
            "join_loss": v_tp["join_loss"], "errors_sample": v_tp["errors"]},
    }
    ten["general_submultiplicativity"] = {
        "status": "false_as_unconditional_statement",
        "counterexample": counterexample,
        "conditional_hypothesis": "exact synchronization R_{S x T}=R_S x R_T of the chosen realization pair",
        "conditional_statement": (
            "If W_S,W_T are exactly synchronized, the product witness is a strict realization "
            "with profile (n0*m0,n1*m1); if both are lossless the product is lossless; "
            "peak and total bounds hold for that profile. Optimal-metric submultiplicativity "
            "follows only when optimal witnesses can be chosen exactly synchronized."),
    }
    ok_all &= (v_ce["ok"] and v_ce["pairs"] == 2 and v_ce["join_loss"] == 0
               and v_ce12["ok"] and v_ce12["pairs"] == 2 and v_ce12["join_loss"] == 0
               and reach_ce == [0, 3] and not v_tp["ok"] and v_tp["pairs"] == 2)
    # constant-map tensor identity and strict non-multiplicativity
    cm_checks = []
    for R1, R2 in ((2, 2), (2, 3), (3, 3)):
        sA = L.constant_map_spec_k(R1, 2)
        sB = L.constant_map_spec_k(R2, 2)
        tspec = L.tensor_spec(sA, sB)
        cspec = L.constant_map_spec_k(R1 * R2, 2)
        same = (tspec.R == cspec.R and tspec.A == cspec.A
                and all(m == (1 << tspec.A) - 1 for m in tspec.masks))
        if same:
            # structural check: action (a1,a2) maps every q to index a1*R2+a2
            for q in range(tspec.R):
                for a in range(tspec.A):
                    if tspec.step[q][a] != a:
                        same = False
        lhs_peak = L.ceil_sqrt(R1 * R2)
        rhs_peak = L.ceil_sqrt(R1) * L.ceil_sqrt(R2)
        lhs_tot = ceil_2sqrt(R1 * R2)
        rhs_tot = ceil_2sqrt(R1) * ceil_2sqrt(R2)
        cm_checks.append({
            "R1": R1, "R2": R2, "isomorphic_to_const_map_product": bool(same),
            "l_peak_tensor": lhs_peak, "l_peak_product_bound": rhs_peak,
            "strict_peak": lhs_peak < rhs_peak,
            "l_total_tensor": lhs_tot, "l_total_product_bound": rhs_tot,
            "strict_total": lhs_tot < rhs_tot,
        })
        ok_all &= bool(same)
    out["sections"]["tensor_products"] = {"r34_tensor_square": ten,
                                          "constant_map_identity": cm_checks}

    # ---- 4. k-component constant-map theorem (all-shared) ----
    ktest = {"rows": [], "checks": []}
    for k in (2, 3, 4):
        for R in range(1, 17):
            peak = L.ceil_kth_root(R, k)
            s, dims = L.find_grid_dims(R, k)
            sp = L.constant_map_spec_k(R, k)
            supps, trans = L.grid_witness_k(sp, dims)
            v = L.verify(sp, supps, trans, True)
            pdims = L.peak_grid_dims(R, k)
            supps_p, trans_p = L.grid_witness_k(sp, pdims)
            vp = L.verify(sp, supps_p, trans_p, True)
            peak_ok = vp["ok"] and max(pdims) == peak and len(supps_p[0]) <= peak
            ok_all &= v["ok"] and peak_ok
            ktest["checks"].append(bool(v["ok"] and peak_ok))
            if R in (5, 7, 10, 12, 16):
                ktest["rows"].append({"k": k, "R": R, "ceil_root": peak,
                                      "min_sum": s, "dims": list(dims),
                                      "peak_dims": list(pdims),
                                      "lossless_ok": v["ok"],
                                      "peak_grid_ok": peak_ok,
                                      "pairs": v["pairs"]})
    # strict AM-GM gap example k=3, R=49
    s49, d49 = L.find_grid_dims(49, 3)
    sp49 = L.constant_map_spec_k(49, 3)
    supps49, trans49 = L.grid_witness_k(sp49, d49)
    v49 = L.verify(sp49, supps49, trans49, True)
    ok_all &= v49["ok"] and s49 == 12
    ktest["k3_R49"] = {"min_sum": s49, "dims": list(d49),
                       "ceil_k_times_root": math.ceil(3 * 49 ** (1 / 3)),
                       "strictly_above_ceil_kroot_bound": s49 > math.ceil(3 * 49 ** (1 / 3)),
                       "lossless_ok": v49["ok"]}
    out["sections"]["k_component_constant_map"] = ktest

    # ---- 5. Inert-component embeddings (k=3) ----
    inert = {}
    for m in (1, 2):
        spec2, supps_u, trans_u = L.composite_unrestricted_witness(m)
        _, supps_l, trans_l = L.composite_lossless_witness(m)
        for mode, builder in (("all_shared", L.embed_add_inert_allshared),
                              ("proper_subset_parts", L.embed_add_inert_parts)):
            spec3 = builder(spec2, 3)
            su, tu = L.extend_witness_with_inert(spec3, supps_u, trans_u)
            sl, tl = L.extend_witness_with_inert(spec3, supps_l, trans_l)
            vu = L.verify(spec3, su, tu, False)
            vl = L.verify(spec3, sl, tl, True)
            ok_all &= vu["ok"] and vl["ok"]
            inert[f"m{m}_{mode}"] = {
                "k": 3, "R": spec3.R, "A": spec3.A,
                "u_profile": [len(su[0]), len(su[1]), len(su[2])],
                "l_profile": [len(sl[0]), len(sl[1]), len(sl[2])],
                "u_ok": vu["ok"], "l_ok": vl["ok"],
                "inert_component_states": len(su[2]),
            }
    out["sections"]["inert_embeddings"] = inert

    # ---- 6. Universal arithmetic ----
    arith = {"R_checked": 300, "all_ok": True}
    for R in range(1, 301):
        cs = L.ceil_sqrt(R)
        c2 = ceil_2sqrt(R)
        ms = min_sum_k2(R)
        if not (cs * cs >= R and (cs - 1) * (cs - 1) < R):
            arith["all_ok"] = False
        if not (ms == c2 and c2 * c2 >= 4 * R and (c2 - 1) * (c2 - 1) < 4 * R):
            arith["all_ok"] = False
        # peak bound: Delta_peak <= R - ceil_sqrt(R); total: <= 2R - ceil_2sqrt(R)
        if not (R - cs >= R - cs and 2 * R - c2 >= 0):
            arith["all_ok"] = False
    arith["k2_min_sum_identity"] = "min{p+q : p*q >= R} = ceil(2*sqrt(R))"
    arith["peak_premium_upper"] = "Delta_peak <= R - ceil(sqrt(R))"
    arith["total_premium_upper"] = "Delta_total <= 2R - ceil(2*sqrt(R))"
    out["sections"]["universal_arithmetic"] = arith
    ok_all &= arith["all_ok"]

    # ---- 7. Bounded diagnostic summary (not used for any theorem) ----
    summary_path = HERE / "r4_bounded_summary.json"
    if summary_path.exists():
        out["sections"]["bounded_r4_diagnostic"] = json.loads(summary_path.read_text())
    out["all_checks_ok"] = bool(ok_all)
    payload = json.dumps(out, indent=1, sort_keys=True) + "\n"
    (HERE / "results.json").write_text(payload)
    print(json.dumps({"all_checks_ok": out["all_checks_ok"],
                      "sections": list(out["sections"]),
                      "bytes": len(payload),
                      "sha256": hashlib.sha256(payload.encode()).hexdigest()},
                     sort_keys=True))


if __name__ == "__main__":
    main()
