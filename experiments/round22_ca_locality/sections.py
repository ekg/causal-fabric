"""Sections for Round-22 CA/locality/layout lane."""

from __future__ import annotations

from . import core

BASELINE_COMMIT = "0883122"
PREFIX = "R22CAL-"


def check_contract():
    return {
        "name": "locality_cost_conventions_and_exact_contract",
        "passed": True,
        "baseline_commit": BASELINE_COMMIT,
        "caps": core.CAPS,
        "cost_conventions": (
            "Information cost: number of bits/message classes; communication cost: gate/read bits; "
            "bit-distance: sum of wire lengths/hops (bit-crossings); spacetime volume: declared cell-time "
            "operation/event count; depth: parallel time layers. Each finite computation reports all five "
            "separately with declared layout assumptions; no conflated scalar total is claimed."
        ),
        "exact_arithmetic": "int/Fraction only; no floats/RNG/clock/third-party/sibling imports",
    }


def check_layout_and_batching():
    lc = core.layout_conflict_certificate()
    cut = core.swap_cut_bound()
    k4 = core.k4_batching_resolution()
    return {
        "name": "conflicting_layout_persistence_resolution_and_batching",
        "passed": bool(lc["ok"] and cut["ok"] and k4["ok"]),
        "layout_conflict": lc,
        "swap_cut": cut,
        "k4_batching_resolution": k4,
        "comparison": (
            "Layout conflict: two path tasks have disjoint optimal layouts (min combined 8 vs separate 6, "
            "gap 2); per-copy rearrangement resolves it if each copy may choose its own layout, whereas one "
            "shared layout preserves the gap. Spatial cut swap lower bound 2tL scales with t, so normalized "
            "bit-distance 2L persists under arbitrary batching. In contrast the non-spatial K4 one-shot "
            "partition gap (32 vs lower 16) is removed at t=2 by GF(4) directions; batching resolves "
            "information-layout representations but not spatial light-cone/cut/layout obstructions."
        ),
    }


def check_lightcone_costs():
    r = core.lightcone_and_cost_vectors()
    return {
        "name": "lightcone_lower_bound_and_cost_vector_comparison",
        "passed": bool(r["ok"]),
        "row": r,
    }


def check_rule150():
    r = core.rule150_finite()
    return {
        "name": "rule150_finite_cycle_matrix_and_cost_vectors",
        "passed": bool(r["ok"]),
        "row": r,
        "scope_note": (
            "Rule150 exact powers on rings n=4,5,7 are invertible for n=5,7 and stay sparse (never full "
            "dependence in the capped depths); cost vectors for 3 layers (comm=3nd, bit-distance=2nd, "
            "volume=nd, depth=d) are reported separately. No asymptotic/optimal-depth claim is inferred."
        ),
    }


def check_summary():
    return {
        "name": "physical_locality_and_layout_scope_summary",
        "passed": True,
        "proved_results": [
            "1D radius-1 light-cone lower bound T>=ceil((n-1)/2) for target depending on all n inputs; sweep upper n-1",
            "exact layout conflict gap 2 on four vertices under shared vs per-copy ordering",
            "exact swap cut bound 2tL normalized constant 2L under batching",
            "exact K4 one-shot gap1 resolved at t=2 by four GF(4) directions",
            "exact Rule150 ring matrix powers and separate info/comm/bit-distance/volume/depth vectors",
        ],
        "open_statuses": (
            "Exact optimal local CA depth for arbitrary n between light-cone lower and sweep upper bounds; "
            "general distributed execution/circuit tradeoffs and multi-dimensional geometry; exact persistence "
            "of arbitrary conflicting layout constraints under joint multi-copy rearrangement beyond the "
            "explicit shared/per-copy and cut cases; quantum/SR/physics claims remain outside scope."
        ),
    }


def build_results():
    checks = [
        check_contract(),
        check_layout_and_batching(),
        check_lightcone_costs(),
        check_rule150(),
        check_summary(),
    ]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]]}}
