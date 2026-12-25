"""Deterministic checks for Round-23 characterization classes."""
from __future__ import annotations
from fractions import Fraction
from . import core
BASELINE_COMMIT = "512b0ec"; PREFIX = "R23CHR-"; CAPS = core.CAPS

def check_coverage_theorem_small():
    r = core.enumerate_small_coordinate_instances()
    return {
        "name": "coordinate_feasibility_iff_coverage_exhaustive_small",
        "passed": bool(r["ok"] and r["coverage_true"] > 0 and r["coverage_false"] > 0),
        "enumeration": r,
        "theorem": "For coordinate-target demands, a finite deterministic zero-error realization exists iff every target coordinate not in side info is observed by at least one decoder observer; sufficiency is raw forwarding, necessity is the indistinguishable-coordinate pair.",
        "baseline_commit": BASELINE_COMMIT,
    }

def check_single_demand_disjoint_exact():
    # Sample the exact cost formula on all disjoint observer configurations for n=2
    cases = []
    all_ok = True
    for mask_obs0 in range(1, 4):
        obs0 = frozenset(i for i in range(2) if (mask_obs0 >> i) & 1)
        for w0 in (1, 2, 3):
            inst = core.make_instance(2, [{"name": "o0", "obs": obs0, "weight": w0}],
                                      [{"id": "d", "target": [0, 1], "side_info": [], "decoder_obs": ["o0"]}])
            r = core.single_demand_disjoint_cost(inst, t=2)
            if r.get("disjoint") and set(obs0) == {0, 1}:
                ok = r["per_copy_cost"] == 2 * w0 and r["t_cost"] == 4 * w0
            elif r.get("disjoint"):
                ok = False  # target not fully covered
            else:
                ok = r.get("missing") == sorted({0, 1} - obs0)
            all_ok = all_ok and ok
            cases.append({"obs": sorted(obs0), "w": w0, "formula": r, "ok": ok})
    # two disjoint observers split target bits
    inst = core.make_instance(2, [{"name": "o0", "obs": [0], "weight": 2},
                                  {"name": "o1", "obs": [1], "weight": 3}],
                              [{"id": "d", "target": [0, 1], "side_info": [], "decoder_obs": ["o0", "o1"]}])
    r2 = core.single_demand_disjoint_cost(inst, t=2)
    all_ok = all_ok and r2.get("disjoint") and r2["per_copy_cost"] == 5 and r2["t_cost"] == 10
    return {"name": "single_demand_disjoint_observations_exact_cost",
            "passed": bool(all_ok), "cases": cases, "split_case": r2,
            "theorem": "If one coordinate demand has side info disjoint from target and every target coordinate is observed by a unique decoder observer, then C_t = t * sum_v w_v |T ∩ O_v|."}

def check_common_source_cycle3():
    r = core.common_source_cycle3_calibration()
    return {"name": "common_source_3cycle_fractional_cover_collapse",
            "passed": bool(r["ok"]), "row": r,
            "note": "Fractional cover 3/2 is asymptotically attained; integral cut bound 2 fails; t=2 and t=3 explicit codes verified."}

def check_xor_separation():
    r = core.distributed_xor_exact()
    return {"name": "distributed_xor_exact_2t_vs_common_t",
            "passed": bool(r["ok"]), "row": r,
            "note": "Two observers each see one t-bit source; per-copy XOR costs 2t exactly (each map injective on its t-bit observation) vs common-source cost t."}

def build_results():
    checks = [check_coverage_theorem_small(), check_single_demand_disjoint_exact(),
              check_common_source_cycle3(), check_xor_separation()]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "open_frontier": core.open_frontier(),
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]]}}
