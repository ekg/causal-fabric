"""Checks for Round-23 calibration campaigns."""
from __future__ import annotations
from . import core
BASELINE_COMMIT = "512b0ec"; PREFIX = "R23CAL-"; CAPS = core.CAPS

def check_c5():
    r = core.c5_calibration()
    return {"name": "c5_scalar_vector_mais_shannon_calibration", "passed": bool(r["ok"]),
            "row": r, "note": "Independent exact recomputation of C5 scalar 3-bit code, t=2 vector rate 5/2, MAIS 2, and Shannon certificate 2H(Y)-5t>=0."}

def check_xor_triangle():
    x = core.xor_calibration(); tr = core.triangle_calibration()
    return {"name": "distributed_xor_and_directed_undirected_triangle", "passed": bool(x["ok"] and tr["ok"]),
            "xor": x, "triangle": tr,
            "note": "Exact XOR 2t vs t and directed 3-cycle rate2 vs undirected K3 rate1 with entropy identity."}

def check_non_shannon_and_vamos():
    r = core.zy_witness_and_vamos()
    return {"name": "zhang_yeung_and_vamos_ingleton_calibration", "passed": bool(r["ok"]),
            "row": r,
            "note": "4-variable Shannon polymatroid with ZY=-1 and V8 matroid with Ingleton defect -1; ZY cited to Zhang-Yeung 1998, Ingleton cited in source lane."}

def check_locality():
    r = core.locality_calibration()
    return {"name": "locality_swap_cut_and_layout_conflict", "passed": bool(r["ok"]),
            "row": r,
            "note": "Model-level adjacent-swap schedules verify initial/final sites and exactly 2tL bit-crossings across L cuts, plus exhaustive 24-permutation layout conflict gap2."}

def build_results():
    checks = [check_c5(), check_xor_triangle(), check_non_shannon_and_vamos(), check_locality()]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]]}}
