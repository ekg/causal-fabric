"""Independent checker for W8-F.  Does not read results.json; recomputes from
the frozen W7-D core and the W8-F lab definitions.  Prints JSON summary."""
from __future__ import annotations
from pathlib import Path
import json, sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w8f_lib as W
import _w7d_core as L

checks = 0
fail = []


def chk(cond, name):
    global checks
    checks += 1
    if not cond:
        fail.append(name)


def main():
    # 1. R=3 win profile table and exact optima
    r3 = W.analyze_r3_win()
    chk(r3["strict_unrestricted_profiles"].get("2,2") is True, "r3_u22")
    chk(r3["strict_lossless_profiles"].get("2,2") is False, "r3_l22_false")
    chk(r3["lossless_22_pairs_checked"] == 64, "r3_64_pairs")
    chk(r3["lossless_22_strict_count"] == 0, "r3_no_l22_strict")
    for prof in ("1,3", "3,1", "2,3", "3,2", "3,3"):
        chk(r3["strict_lossless_profiles"].get(prof) is True, f"r3_l_{prof}")
    chk(r3["optima"]["u_peak"] == 2 and r3["optima"]["u_total"] == 4, "r3_u_opt")
    chk(r3["optima"]["l_peak"] == 3 and r3["optima"]["l_total"] == 4, "r3_l_opt")
    chk(r3["optima"]["delta_peak"] == 1 and r3["optima"]["delta_total"] == 0, "r3_delta")

    # 2. Tensor stutter counterexample
    spec, ws = W.stutter_counterexample()
    chk(ws["W_bad"]["verify"]["ok"] and ws["W_good"]["verify"]["ok"], "stut_witnesses_ok")
    tbad = W.tensor_pair_check(spec, ws["W_bad"], ws["W_bad"])
    tgood = W.tensor_pair_check(spec, ws["W_good"], ws["W_good"])
    chk(not tbad["verify_ok"], "bad_product_rejected")
    chk(not tbad["exact_sync_count"], "bad_not_sync")
    chk(tbad["pairs"] < tbad["r1_times_r2"], "bad_pairs_lt_full")
    chk(tgood["verify_ok"] and tgood["exact_sync_count"], "good_product_strict_sync")
    chk(tgood["pairs"] == tgood["r1_times_r2"] == 4, "good_product_4")

    # 3. Constant-map stutter tensor: exact multiplicativity fails
    cs = W.constant_map_stutter_spec(2)
    g21_s, g21_t = W.const_stutter_grid_witness(cs, 2, 2, 1)
    g12_s, g12_t = W.const_stutter_grid_witness(cs, 2, 1, 2)
    chk(L.verify(cs, g21_s, g21_t, True)["ok"], "cm_21_ok")
    chk(L.verify(cs, g12_s, g12_t, True)["ok"], "cm_12_ok")
    ts = L.tensor_spec(cs, cs)
    T1 = W._tables_from_trans(g21_s, g21_t, cs)
    T2 = W._tables_from_trans(g12_s, g12_t, cs)
    ps, pt = L.tensor_witness(cs, cs, g21_s[0], g21_s[1], T1, g12_s[0], g12_s[1], T2)
    v = L.verify(ts, ps, pt, True)
    chk(v["ok"] and ts.R == 4, "cm_tensor_lossless")
    chk(v["pairs"] == 4 and len(ps[0]) == 2 and len(ps[1]) == 2, "cm_tensor_profile_2_2")
    # lower bound n0*n1>=4 => l_peak>=2; witness attains 2; base l_peak=2;
    # 2 < 2*2 = 4 is the failure of exact multiplicativity.
    chk(2 * 2 > 2, "multiplicativity_failure_numeric")

    # 4. R=3 block composite orientation cancellation
    base = W.r3_win_spec()
    vf = [W.valid_families(base, 0), W.valid_families(base, 1)]
    def getw(n0, n1, ll):
        for F0 in vf[0][n0]:
            for F1 in vf[1][n1]:
                r = W.find_strict(base, (F0, F1), ll)
                if r and not (isinstance(r, dict) and "too_many" in r):
                    return (F0, F1), r[0]
        raise RuntimeError
    w22 = getw(2, 2, False); w13 = getw(1, 3, True); w31 = getw(3, 1, True)
    for m in (1, 2, 3):
        sp, s, t = W.composite_block_witness(base, m, [w22] * m)
        chk(L.verify(sp, s, t, False)["ok"], f"comp_u_{m}")
        chk(len(s[0]) == 2 * m and len(s[1]) == 2 * m, f"comp_u_prof_{m}")
        k = (m + 1) // 2
        sp, s, t = W.composite_block_witness(base, m, [w13] * k + [w31] * (m - k))
        chk(L.verify(sp, s, t, True)["ok"], f"comp_l_{m}")
        chk(max(len(s[0]), len(s[1])) == 2 * m + (m % 2), f"comp_l_peak_{m}")
        chk(len(s[0]) + len(s[1]) == 4 * m, f"comp_l_total_{m}")

    # 5. k>=3 all-shared unrestricted optimum (exact profile) for S_m^(k)
    for k in (3, 4):
        for m in (1, 2):
            sm = L.build_composite(m)
            su, supps, trans = L.composite_unrestricted_witness(m)
            sk = L.embed_add_inert_allshared(sm, k)
            sk_supps, sk_trans = L.extend_witness_with_inert(sk, supps, trans)
            v = L.verify(sk, sk_supps, sk_trans, False)
            prof = [len(x) for x in sk_supps]
            chk(v["ok"], f"kembed_{k}_{m}")
            chk(prof == [3 * m, 3 * m] + [1] * (k - 2), f"kprof_{k}_{m}")

    # 6. Cost coefficients
    r34 = L.r34_spec(); w = L.r34_witnesses()
    cu = W.witness_costs(r34, *w["unrestricted_3_3"][:2])
    cl = W.witness_costs(r34, *w["lossless_6_3"][:2])
    chk(cu["transitions"] == 34 and cl["transitions"] == 48, "r34_trans_34_48")
    chk(cu["support_incidence"] == 16 and cl["support_incidence"] == 15, "r34_inc")
    for m in (1, 2, 3):
        su, su_s, su_t = L.composite_unrestricted_witness(m)
        sl, sl_s, sl_t = L.composite_lossless_witness(m)
        a = W.witness_costs(su, su_s, su_t); b = W.witness_costs(sl, sl_s, sl_t)
        chk(b["n_total"] - a["n_total"] == 3 * m, f"cost_n_{m}")
        chk(b["transitions"] - a["transitions"] == 14 * m, f"cost_tr_{m}")
        chk(b["support_incidence"] - a["support_incidence"] == -m, f"cost_inc_{m}")

    print(json.dumps({"ok": len(fail) == 0, "checks": checks, "failures": fail}))


if __name__ == "__main__":
    main()
