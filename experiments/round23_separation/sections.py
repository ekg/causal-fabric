"""Deterministic exact checks for Round-23 Shannon-surviving separation."""
from __future__ import annotations
from . import core
BASELINE_COMMIT = "512b0ec"; PREFIX = "R23SEP-"; CAPS = core.CAPS

def check_instance_definition():
    return {
        "name": "operational_11_message_index_coding_instance",
        "passed": len(core.INTERFERENCE) == 11 and all(core.SIDE_INFO[i] == set(range(1,12)) - ({i} | set(core.INTERFERENCE[i])) for i in range(1,12)),
        "baseline_commit": BASELINE_COMMIT,
        "interference_sets": {str(k): sorted(v) for k, v in core.INTERFERENCE.items()},
        "specification": "one full-observation broadcast observer; receiver i knows SIDE_INFO[i] and demands W_i",
        "source": "Sun-Jafar arXiv:1303.7000 Fig.1(c) / Theorem 1",
        "caps": CAPS,
    }

def check_shannon_relaxation():
    r = core.verify_shannon_vector()
    tp = core.t_profile_checks()
    # all pair submodularity of h is the expensive exact check; keep in results.
    return {
        "name": "shannon_relaxation_witness_5_over_2",
        "passed": bool(r["ok"] and tp["ok"] and r["normalized_H_Y"] == "5/2"),
        "shannon_vector": r,
        "T_profile": tp,
        "note": "Explicit normalized entropy vector satisfies source independence, determinism, all decoder equalities, monotonicity and all submodularity pairs with H(Y)/H(W_i)=5/2.",
    }

def check_non_shannon_certificate():
    r = core.build_zy_certificate()
    return {
        "name": "zhang_yeung_exact_lower_bound_28_over_11",
        "passed": bool(r["ok"]),
        "certificate": r,
        "note": "Exact nonnegative linear combination of Shannon submodularity, monotonicity, decoder equalities and two Zhang-Yeung applications gives 11H(Y)-28H(W_i)>=0.",
    }

def check_operational_code_and_asymptotics():
    code = core.verify_operational_code()
    bounds = core.asymptotic_bounds()
    return {
        "name": "explicit_clique_code_and_asymptotic_gap",
        "passed": bool(code["ok"] and bounds["ok"]),
        "code": code,
        "bounds": bounds,
        "note": "Explicit 3-bit XOR clique cover verified on all 2048 states; block repetition gives C_infty<=3; exact non-Shannon lower gives >=28/11>5/2 with gap 1/22.",
    }

def build_results():
    checks = [check_instance_definition(), check_shannon_relaxation(),
              check_non_shannon_certificate(), check_operational_code_and_asymptotics()]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]]}}
