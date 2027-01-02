import sys
from pathlib import Path
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import w8f_lib as W
import _w7d_core as L


def test_r3_win_exact_profiles():
    r = W.analyze_r3_win()
    assert r["optima"] == {"u_peak": 2, "u_total": 4, "l_peak": 3,
                           "l_total": 4, "delta_peak": 1, "delta_total": 0}
    assert r["strict_lossless_profiles"]["2,2"] is False
    assert r["lossless_22_pairs_checked"] == 64
    assert r["lossless_22_strict_count"] == 0


def test_stutter_spec_does_not_force_local_stutter():
    spec, ws = W.stutter_counterexample()
    assert ws["W_bad"]["verify"]["ok"] and ws["W_good"]["verify"]["ok"]
    bad = W.tensor_pair_check(spec, ws["W_bad"], ws["W_bad"])
    good = W.tensor_pair_check(spec, ws["W_good"], ws["W_good"])
    assert not bad["verify_ok"] and not bad["exact_sync_count"]
    assert good["verify_ok"] and good["exact_sync_count"]


def test_constant_map_stutter_multiplicativity_fails():
    cs = W.constant_map_stutter_spec(2)
    s21, t21 = W.const_stutter_grid_witness(cs, 2, 2, 1)
    s12, t12 = W.const_stutter_grid_witness(cs, 2, 1, 2)
    assert L.verify(cs, s21, t21, True)["ok"]
    assert L.verify(cs, s12, t12, True)["ok"]
    ts = L.tensor_spec(cs, cs)
    T1 = W._tables_from_trans(s21, t21, cs)
    T2 = W._tables_from_trans(s12, t12, cs)
    ps, pt = L.tensor_witness(cs, cs, s21[0], s21[1], T1, s12[0], s12[1], T2)
    v = L.verify(ts, ps, pt, True)
    assert v["ok"] and len(ps[0]) == 2 and len(ps[1]) == 2


def test_r3_block_composite_orientation_cancellation():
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
        assert L.verify(sp, s, t, False)["ok"]
        k = (m + 1) // 2
        sp, s, t = W.composite_block_witness(base, m, [w13] * k + [w31] * (m - k))
        assert L.verify(sp, s, t, True)["ok"]
        assert max(len(s[0]), len(s[1])) == 2 * m + (m % 2)


def test_k_component_unrestricted_optimum():
    sm = L.build_composite(1)
    su, supps, trans = L.composite_unrestricted_witness(1)
    sk = L.embed_add_inert_allshared(sm, 3)
    sk_supps, sk_trans = L.extend_witness_with_inert(sk, supps, trans)
    v = L.verify(sk, sk_supps, sk_trans, False)
    assert v["ok"] and [len(x) for x in sk_supps] == [3, 3, 1]
