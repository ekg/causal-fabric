import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import w7d_lib as L  # noqa: E402


def test_r34_witnesses_strict_and_incidence():
    spec = L.r34_spec()
    ws = L.r34_witnesses()
    inc = {}
    for name, (supps, trans, lossless) in ws.items():
        v = L.verify(spec, supps, trans, lossless)
        assert v["ok"], v["errors"]
        inc[name] = L.incidence(supps)
    assert inc == {"unrestricted_3_3": 16, "lossless_6_3": 15, "lossless_3_6": 15}


def test_composite_profiles_and_incidence():
    for m in (1, 2, 3):
        spec, supps, trans = L.composite_unrestricted_witness(m)
        v = L.verify(spec, supps, trans, False)
        assert v["ok"] and max(len(supps[0]), len(supps[1])) == 3 * m
        assert L.incidence(supps) == 16 * m
        spec, supps, trans = L.composite_lossless_witness(m)
        v = L.verify(spec, supps, trans, True)
        p = L.composite_profiles(m)
        assert v["ok"]
        assert max(len(supps[0]), len(supps[1])) == p["lossless_min_peak"]
        assert len(supps[0]) + len(supps[1]) == 9 * m
        assert L.incidence(supps) == 15 * m


def test_tensor_square_upper_bounds():
    base = L.r34_spec()
    ws = L.r34_witnesses()
    ts = L.tensor_spec(base, base)
    (F0, F1), _, _ = ws["unrestricted_3_3"]
    supps, trans = L.tensor_witness(base, base, F0, F1, (L.U_T0, L.U_T1),
                                    F0, F1, (L.U_T0, L.U_T1))
    v = L.verify(ts, supps, trans, False)
    assert v["ok"] and (len(supps[0]), len(supps[1])) == (9, 9)
    (F0a, F1a), _, _ = ws["lossless_6_3"]
    (F0b, F1b), _, _ = ws["lossless_3_6"]
    supps, trans = L.tensor_witness(base, base, F0a, F1a, (L.L63_T0, L.L63_T1),
                                    F0b, F1b, (L.L36_T0, L.L36_T1))
    v = L.verify(ts, supps, trans, True)
    assert v["ok"] and (len(supps[0]), len(supps[1])) == (18, 18)


def test_k_component_constant_map_zero_premium():
    s, dims = L.find_grid_dims(12, 3)
    spec = L.constant_map_spec_k(12, 3)
    supps, trans = L.grid_witness_k(spec, dims)
    v = L.verify(spec, supps, trans, True)
    assert v["ok"]
    assert s == 7 and max(len(x) for x in supps) == 3
    # R=49, k=3: exact min sum 12 strictly exceeds ceil(3*R^(1/3))=11
    s49, d49 = L.find_grid_dims(49, 3)
    assert s49 == 12
    spec = L.constant_map_spec_k(49, 3)
    supps, trans = L.grid_witness_k(spec, d49)
    assert L.verify(spec, supps, trans, True)["ok"]


def test_inert_component_embedding_preserves_profile():
    spec2, supps2, trans2 = L.composite_lossless_witness(2)
    spec3 = L.embed_add_inert_parts(spec2, 3)
    supps3, trans3 = L.extend_witness_with_inert(spec3, supps2, trans2)
    v = L.verify(spec3, supps3, trans3, True)
    assert v["ok"] and len(supps3[2]) == 1
    assert [len(supps3[0]), len(supps3[1])] == [len(supps2[0]), len(supps2[1])]


def test_tensor_product_unrestricted_counterexample_and_sync():
    # Adversarial-review counterexample S: S is lossless zero-premium, but S x S
    # has unreachable residual pairs, so its realization fiber is empty.
    s = L.two_comp_spec(2, 1, [1, 1], [[1], [1]], [(0, 0), (0, 0)], q0=0)
    supps = ((1, 2), (1, 2))
    trans = {(i, st, 0): 1 for i in range(2) for st in range(2)}
    v = L.verify(s, supps, trans, True)
    assert v["ok"] and v["pairs"] == 2 and v["join_loss"] == 0
    ts = L.tensor_spec(s, s)
    assert L.residual_reachable(ts) == {0, 3}
    T = ((1, 1),)
    tp_supps, tp_trans = L.tensor_witness(
        s, s, (1, 2), (1, 2), (T, T), (1, 2), (1, 2), (T, T))
    vt = L.verify(ts, tp_supps, tp_trans, True)
    assert not vt["ok"] and vt["pairs"] == 2
    assert any(e.startswith("exact_projection_fail") for e in vt["errors"])
    # R34 tensor-square witnesses satisfy the exact-synchronization pair count.
    base = L.r34_spec()
    ws = L.r34_witnesses()
    (F0, F1), _, _ = ws["unrestricted_3_3"]
    supps_p, trans_p = L.tensor_witness(base, base, F0, F1, (L.U_T0, L.U_T1),
                                        F0, F1, (L.U_T0, L.U_T1))
    vp = L.verify(L.tensor_spec(base, base), supps_p, trans_p, False)
    assert vp["ok"] and vp["pairs"] == 81 == 9 * 9


def test_independent_check_passes():
    p = HERE / "independent_check.py"
    out = subprocess.run([sys.executable, str(p)], capture_output=True, text=True,
                         timeout=90)
    assert out.returncode == 0, out.stderr
    data = json.loads(out.stdout.strip().splitlines()[-1])
    assert data["ok"], data
    assert data["checks"] > 50
