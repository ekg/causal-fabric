"""W9-F deterministic experiment.  Run from repo root:

    timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/experiment.py

Stdlib only, exact integer arithmetic; writes results.json next to this file.
"""
from __future__ import annotations
from pathlib import Path
import hashlib, json, sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w9f_lib as N

SCHEMA = "computation_as_spacetime_wave9_W9F_premium_coding_v1"


def main():
    out = {"schema": SCHEMA, "sections": {}}
    ok = True

    # 1. Complete multipartite family: exhaustive P1 checks + exact layer bound
    mp_rows = []
    for (m, f) in [(2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
                   (2, 2), (3, 2), (4, 2),
                   (2, 3), (3, 3), (2, 4)]:
        row = N.check_p1_multipartite(m, f)
        mp_rows.append(row)
        ok &= row["ok"] and row["codewords"] == 1 << (m - 1)
    layer = []
    for m in range(1, 13):
        val = N.max_nonconsecutive_layer_sum(m)
        layer.append({"m": m, "max_layer_sum": val,
                      "two_pow_m_minus_1": 1 << (m - 1),
                      "ok": val == (1 << (m - 1))})
        ok &= val == (1 << (m - 1))
    out["sections"]["multipartite_countblind_1slr"] = {
        "rows": mp_rows,
        "layer_bound": layer,
    }

    # 2. Bridge interface: f>=3 unported cells allowed; f=2 collision; f=1 R1
    adj3, bs3 = N.two_block_bridge_carrier(3, [0, 1])
    blocks3 = [list(range(bs3)), list(range(bs3, 2 * bs3))]
    b3 = N.check_p1_carrier(adj3, blocks3, 3, N.rule_bridge_f3)
    adj4, bs4 = N.two_block_bridge_carrier(4, [0, 1])
    blocks4 = [list(range(bs4)), list(range(bs4, 2 * bs4))]
    b4 = N.check_p1_carrier(adj4, blocks4, 4, N.rule_bridge_f3)
    adj1, bs1 = N.two_block_bridge_carrier(1, [0])
    blocks1 = [list(range(bs1)), list(range(bs1, 2 * bs1))]
    b1 = N.check_p1_carrier(adj1, blocks1, 1, N.rule_R1_bridge)
    coll = N.f2_unported_collision()
    out["sections"]["bridge_port_necessity"] = {
        "f3_unported_rule": b3, "f4_unported_rule": b4,
        "f1_unported_R1": b1, "f2_unported_collision": coll,
    }
    ok &= b3["ok"] and b4["ok"] and b1["ok"] and coll["identical"]

    # 3. Exact tensor optima
    tex = N.stutter_tensor_exact()
    out["sections"]["tensor_stutter_exact"] = tex
    ok &= (tex["lossless_22_witness"] is not None
           and tex["lossless_22_witness"]["verify"]["ok"]
           and tex["lossless_22_witness"]["verify"]["pairs"] == 4)
    ok &= tex["w8f_product_good"]["verify_ok"]
    ok &= tex["w8f_product_good"]["profile"] == [4, 4]
    if tex["balanced_product"] is not None:
        ok &= tex["balanced_product"]["verify_ok"]
        ok &= tex["balanced_product"]["profile"] == [2, 2]

    grid_rows = []
    for (R, p, q) in [(2, 2, 1), (2, 1, 2), (5, 2, 3), (5, 3, 2),
                      (7, 2, 4), (7, 4, 2)]:
        row = N.const_stutter_exact(R, p, q)
        grid_rows.append(row)
        ok &= row["verify_ok"] and row["pairs"] == R
    csq = N.const_stutter_tensor_square()
    out["sections"]["constant_map_stutter"] = {
        "grid_rows": grid_rows, "tensor_square": csq,
        "exact_optima_R2": {"peak": 2, "total": 4},
        "exact_optima_R5": {"peak": 3, "total": 5},
        "exact_optima_R7": {"peak": 3, "total": 6},
    }
    ok &= csq["base_21_ok"] and csq["base_12_ok"] and csq["tensor_witness_ok"]
    ok &= csq["tensor_profile"] == [2, 2]

    # 4. Bounded R34 output-partition scan (exact for declared finite box)
    scan = N.r34_partition_scan()
    out["sections"]["r34_partition_scan_type_3_4"] = scan
    ok &= scan["partitions_type_3_4"] == 35
    ok &= scan["min_cover_size_histogram"].get("3") == 2

    out["all_checks_ok"] = bool(ok)
    out["sha256"] = hashlib.sha256(
        json.dumps({k: v for k, v in out.items() if k != "sha256"},
                   indent=1, sort_keys=True).encode()).hexdigest()
    (HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"all_checks_ok": out["all_checks_ok"],
                      "sha256": out["sha256"],
                      "bytes": len((HERE / "results.json").read_bytes())}))


if __name__ == "__main__":
    main()
