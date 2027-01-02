"""W8-F deterministic experiment.  Run from repo root:

    timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_F_operational_premium/experiment.py

Stdlib only, exact integer arithmetic; writes results.json next to this file.
"""
from __future__ import annotations
from pathlib import Path
import hashlib, json, sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w8f_lib as W
import _w7d_core as L

SCHEMA = "computation_as_spacetime_wave8_W8F_operational_premium_v1"


def main():
    out = {"schema": SCHEMA, "sections": {}}
    ok = True

    # 1. Minimal R=3 positive peak-premium spec (exact profile table)
    r3 = W.analyze_r3_win()
    out["sections"]["r3_minimal_peak_premium"] = r3
    ok &= r3["optima"] == {"u_peak": 2, "u_total": 4, "l_peak": 3,
                           "l_total": 4, "delta_peak": 1, "delta_total": 0}
    ok &= r3["lossless_22_strict_count"] == 0 and r3["lossless_22_pairs_checked"] == 64

    # 2. Tensor: common stutter does not force local stutter; good vs bad product
    spec, ws = W.stutter_counterexample()
    tbad = W.tensor_pair_check(spec, ws["W_bad"], ws["W_bad"])
    tgood = W.tensor_pair_check(spec, ws["W_good"], ws["W_good"])
    ten = {
        "spec": {"R": 2, "A": 2, "masks": spec.masks, "step": spec.step,
                 "outputs": spec.outputs, "q0": 0,
                 "actions": "a: 0->1,1->1; e: identity; full masks, constant outputs"},
        "W_bad_verify": {"ok": ws["W_bad"]["verify"]["ok"],
                         "profile": [len(ws["W_bad"]["supps"][0]), len(ws["W_bad"]["supps"][1])],
                         "pairs": ws["W_bad"]["verify"]["pairs"],
                         "join_loss": ws["W_bad"]["verify"]["join_loss"]},
        "W_good_verify": {"ok": ws["W_good"]["verify"]["ok"],
                          "profile": [len(ws["W_good"]["supps"][0]), len(ws["W_good"]["supps"][1])],
                          "pairs": ws["W_good"]["verify"]["pairs"],
                          "join_loss": ws["W_good"]["verify"]["join_loss"]},
        "product_bad": tbad,
        "product_good": tgood,
    }
    out["sections"]["tensor_common_stutter"] = ten
    ok &= ws["W_bad"]["verify"]["ok"] and ws["W_good"]["verify"]["ok"]
    ok &= not tbad["verify_ok"] and not tbad["exact_sync_count"]
    ok &= tgood["verify_ok"] and tgood["exact_sync_count"]

    # 3. Exact multiplicativity fails; submultiplicativity holds conditionally
    cs = W.constant_map_stutter_spec(2)
    g21_s, g21_t = W.const_stutter_grid_witness(cs, 2, 2, 1)
    g12_s, g12_t = W.const_stutter_grid_witness(cs, 2, 1, 2)
    v21 = L.verify(cs, g21_s, g21_t, True)
    v12 = L.verify(cs, g12_s, g12_t, True)
    ts = L.tensor_spec(cs, cs)
    T21 = W._tables_from_trans(g21_s, g21_t, cs)
    T12 = W._tables_from_trans(g12_s, g12_t, cs)
    ps, pt = L.tensor_witness(cs, cs, g21_s[0], g21_s[1], T21, g12_s[0], g12_s[1], T12)
    vten = L.verify(ts, ps, pt, True)
    mult = {
        "base_spec": "C_2(2) plus full-mask identity action (R=2,A=3)",
        "l_peak_base_theorem": 2,
        "witness_21_ok": v21["ok"], "witness_12_ok": v12["ok"],
        "tensor_spec_R": ts.R, "tensor_witness_profile": [len(ps[0]), len(ps[1])],
        "tensor_witness_ok": vten["ok"], "tensor_witness_pairs": vten["pairs"],
        "product_of_l_peaks": 4, "tensor_l_peak_theorem": 2,
        "exact_multiplicativity": False,
        "conditional_submultiplicativity": True,
    }
    out["sections"]["tensor_multiplicativity_failure"] = mult
    ok &= v21["ok"] and v12["ok"] and v10_ok(vten, ts)

    # 4. Composite R=3 block family: orientation mixing cancels peak premium
    base = W.r3_win_spec()
    vf = [W.valid_families(base, 0), W.valid_families(base, 1)]

    def getw(n0, n1, lossless):
        for F0 in vf[0][n0]:
            for F1 in vf[1][n1]:
                r = W.find_strict(base, (F0, F1), lossless)
                if r and not (isinstance(r, dict) and "too_many" in r):
                    return (F0, F1), r[0]
        raise RuntimeError("witness not found")

    w22 = getw(2, 2, False)
    w13 = getw(1, 3, True)
    w31 = getw(3, 1, True)
    rows = []
    for m in range(1, 5):
        su_sp, su_s, su_t = W.composite_block_witness(base, m, [w22] * m)
        k = (m + 1) // 2
        sl_sp, sl_s, sl_t = W.composite_block_witness(base, m, [w13] * k + [w31] * (m - k))
        vu = L.verify(su_sp, su_s, su_t, False)
        vl = L.verify(sl_sp, sl_s, sl_t, True)
        rows.append({
            "m": m, "R": su_sp.R, "A": su_sp.A,
            "u_profile": [len(su_s[0]), len(su_s[1])], "u_ok": vu["ok"],
            "l_profile": [len(sl_s[0]), len(sl_s[1])], "l_ok": vl["ok"],
            "u_pairs": vu["pairs"], "l_pairs": vl["pairs"],
            "formula_u_peak": 2 * m, "formula_u_total": 4 * m,
            "formula_l_peak": 2 * m + (m % 2), "formula_l_total": 4 * m,
            "formula_delta_peak": m % 2, "formula_delta_total": 0,
        })
        ok &= vu["ok"] and vl["ok"]
        ok &= len(su_s[0]) == 2 * m and len(su_s[1]) == 2 * m
        ok &= max(len(sl_s[0]), len(sl_s[1])) == 2 * m + (m % 2)
        ok &= len(sl_s[0]) + len(sl_s[1]) == 4 * m
    out["sections"]["r3_block_composite"] = {
        "base": r3["spec"], "rows": rows,
        "asymptotic": {"delta_peak_over_R_limit": "0 (<=1/m)",
                       "delta_total_over_R_limit": "0"},
        "note": "orientation mixing of lossless (1,3)/(3,1) cancels the single-block peak premium",
    }

    # 5. k>=3 all-shared unrestricted optima for the R34 block family S_m^(k)
    krows = []
    for k in (3, 4):
        for m in (1, 2):
            sm = L.build_composite(m)
            su, supps, trans = L.composite_unrestricted_witness(m)
            sk = L.embed_add_inert_allshared(sm, k)
            sk_supps, sk_trans = L.extend_witness_with_inert(sk, supps, trans)
            v = L.verify(sk, sk_supps, sk_trans, False)
            prof = [len(x) for x in sk_supps]
            krows.append({
                "k": k, "m": m, "R": sk.R, "A": sk.A,
                "profile": prof, "verify_ok": v["ok"],
                "exact_unrestricted_optima": {
                    "u_peak": 3 * m, "u_total": 6 * m + (k - 2),
                    "lower_bounds": "components 0,1 blockwise valid-cover B1: n_i>=3m; inert n_j>=1",
                },
            })
            ok &= v["ok"] and prof == [3 * m, 3 * m] + [1] * (k - 2)
    out["sections"]["k_component_all_shared"] = {"rows": krows}

    # 6. Cost coefficients on certified R34 / S_m witnesses
    r34 = L.r34_spec()
    w = L.r34_witnesses()
    r34c = {}
    for name, (supps, trans, ll) in w.items():
        r34c[name] = W.witness_costs(r34, supps, trans)
    smc = []
    for m in range(1, 5):
        su, su_s, su_t = L.composite_unrestricted_witness(m)
        sl, sl_s, sl_t = L.composite_lossless_witness(m)
        cu = W.witness_costs(su, su_s, su_t)
        cl = W.witness_costs(sl, sl_s, sl_t)
        smc.append({"m": m, "unrestricted": cu, "lossless": cl,
                    "diff": {"n_total": cl["n_total"] - cu["n_total"],
                             "transitions": cl["transitions"] - cu["transitions"],
                             "support_incidence": cl["support_incidence"] - cu["support_incidence"]}})
    out["sections"]["cost_coefficients"] = {
        "r34": r34c,
        "composite": smc,
        "per_block_diff": {"n_total": 3, "transitions": 14, "support_incidence": -1},
    }
    ok &= all(r["diff"] == {"n_total": 3 * r["m"], "transitions": 14 * r["m"],
                            "support_incidence": -1 * r["m"]} for r in smc)

    out["all_checks_ok"] = bool(ok)
    raw = json.dumps(out, indent=1, sort_keys=True).encode()
    out["sha256"] = hashlib.sha256(
        json.dumps({k: v for k, v in out.items() if k != "sha256"},
                   indent=1, sort_keys=True).encode()).hexdigest()
    (HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"all_checks_ok": out["all_checks_ok"], "sha256": out["sha256"],
                      "bytes": len((HERE / "results.json").read_bytes())}))


def v10_ok(vten, ts):
    # product witness is (2,2) lossless on R=4; lower bound n0*n1>=4 gives peak 2
    return vten["ok"] and vten["pairs"] == 4


if __name__ == "__main__":
    main()
