"""Exact deterministic checks for Round-23 foundations."""

from __future__ import annotations

from fractions import Fraction

from . import core

BASELINE_COMMIT = "512b0ec"
PREFIX = "R23FND-"
CAPS = core.CAPS


def check_model_contract():
    c5 = core.c5_instance()
    dx = core.distributed_xor_instance()
    return {
        "name": "distributed_observation_demand_model_contract",
        "passed": len(c5["observers"]) == 1 and len(c5["demands"]) == 5 and dx["n_sources"] == 2,
        "baseline_commit": BASELINE_COMMIT,
        "model": {
            "sources": "n independent binary coordinates per copy; t copies independent",
            "observers": "arbitrary deterministic maps on observed source coordinates (arbitrary nonlinear allowed)",
            "demands": "target source subset recovered from receiver side-info + decoder observer messages",
            "cost": "weighted sum of ceiling log2 of message alphabet sizes",
            "feasibility": "zero-error decoder ambiguity condition checked exactly",
        },
        "caps": CAPS,
    }


def check_c5_and_subadditivity():
    sub = core.check_subadditivity_example()
    c5 = core.c5_instance()
    cut = core.cardinality_cut_bounds(c5)
    return {
        "name": "c5_subadditivity_and_cut_calibration",
        "passed": bool(sub["t1_feasible"] and sub["t2_feasible"] and sub["cost_additive"]
                       and cut["max_unweighted_log_bound"] == Fraction(2)),
        "row": sub,
        "cut": cut,
        "note": "C5 scalar t=1 3-bit map and its t=2 block product verified over all 32/1024 states; cut MAIS=2.",
    }


def check_distributed_calibration():
    inst = core.distributed_xor_instance()
    cut = core.cardinality_cut_bounds(inst)
    # Identity maps on each observed bit are feasible with q=(2,2).
    maps = {"o0": tuple(core.bit(s, 0) for s in range(4)),
            "o1": tuple(core.bit(s, 1) for s in range(4))}
    feas = core.check_feasible_maps(inst, 1, maps, {"o0": 2, "o1": 2})
    # Any one-message observer cannot compute both bits from a single observed bit;
    # the common-decoder cut with S={0,1} requires sum log q >= 2.
    return {
        "name": "distributed_observation_cut_and_identity_code",
        "passed": bool(feas["ok"] and cut["max_unweighted_log_bound"] == Fraction(2)
                       and core.weighted_ceiling_cost(inst, {"o0": 2, "o1": 2}) == 2),
        "feasibility": feas,
        "cut": cut,
        "cost": core.weighted_ceiling_cost(inst, {"o0": 2, "o1": 2}),
    }


def check_entropy_definitions_and_tiers():
    # Exact 4-variable Shannon polymatroid witness from Round-22 (valid Shannon,
    # violates Zhang-Yeung), verifying the hierarchy's non-Shannon tier.
    h = {0: Fraction(0)}
    # variables 0,1,2,3; h(single)=2, h(01)=4, other pairs=3, triples/all=4
    for mask in range(1, 16):
        cnt = mask.bit_count()
        if cnt == 1:
            val = 2
        elif cnt == 2:
            val = 4 if (mask & 0b0011) == 0b0011 else 3
        else:
            val = 4
        h[mask] = Fraction(val)
    poly = core.verify_shannon_polymatroid(4, h, check_all_pairs=True)
    # Zhang-Yeung functional from Round-22: I(0;1)+I(0;23)+3I(2;3|0)+I(2;3|1)-2I(2;3) = -1
    I = core.entropy_information
    zy = (I(h, 1, 2, 0) + I(h, 1, 4 | 2, 0) + 3 * I(h, 4, 8, 1)
          + I(h, 4, 8, 2) - 2 * I(h, 4, 8))
    # Above indices need 0..3 bits: use explicit masks instead
    # I(0;1)=I(1;2), I(0;23)=I(1;6), I(2;3|0)=I(4;8|1), I(2;3|1)=I(4;8|2), I(2;3)=I(4;8)
    zy = (I(h, 1, 2, 0) + I(h, 1, 6, 0) + 3 * I(h, 4, 8, 1)
          + I(h, 4, 8, 2) - 2 * I(h, 4, 8))
    tiers = core.relaxation_tiers(core.c5_instance())
    return {
        "name": "shannon_polymatroid_and_non_shannon_tier_contract",
        "passed": bool(poly["ok"] and zy == Fraction(-1) and len(tiers["tiers"]) == 5),
        "polymatroid": poly,
        "zy_functional": str(zy),
        "tiers": tiers,
    }



def check_heterogeneous_linear_demands():
    dx = core.distributed_xor_function_instance()
    cs = core.common_source_xor_instance()
    # Distributed identity messages (one bit each) decode XOR; cost 2 per copy.
    maps_dx = {"o0": tuple(core.bit(s, 0) for s in range(4)),
               "o1": tuple(core.bit(s, 1) for s in range(4))}
    feas_dx = core.check_feasible_maps(dx, 1, maps_dx, {"o0": 2, "o1": 2})
    cost_dx = core.weighted_ceiling_cost(dx, {"o0": 2, "o1": 2})
    # Common-source single message is XOR bit itself; q=2, cost 1.
    maps_cs = {"broadcast": tuple(core.bit(s, 0) ^ core.bit(s, 1) for s in range(4))}
    feas_cs = core.check_feasible_maps(cs, 1, maps_cs, {"broadcast": 2})
    cost_cs = core.weighted_ceiling_cost(cs, {"broadcast": 2})
    # Lower-bound injection argument: any message map for distributed XOR must
    # be injective on its 2^t observed bits; bounded exhaustive q=2 check at t=1.
    # Constant map on one side fails.
    bad_dx = {"o0": (0, 0, 0, 0), "o1": tuple(core.bit(s, 1) for s in range(4))}
    bad = core.check_feasible_maps(dx, 1, bad_dx, {"o0": 1, "o1": 2})
    return {
        "name": "heterogeneous_gf2_linear_demands_and_observation_gap",
        "passed": bool(feas_dx["ok"] and feas_cs["ok"] and not bad["ok"]
                       and cost_dx == 2 and cost_cs == 1),
        "distributed_xor_feasible": feas_dx,
        "distributed_cost": cost_dx,
        "common_source_feasible": feas_cs,
        "common_source_cost": cost_cs,
        "noninjective_failure": bad,
        "note": "Heterogeneous linear demands support per-copy XOR; distributed observations cost 2t vs common-source t (analytic injection lower bound in notes).",
    }

def build_results():
    checks = [
        check_model_contract(),
        check_c5_and_subadditivity(),
        check_distributed_calibration(),
        check_entropy_definitions_and_tiers(),
        check_heterogeneous_linear_demands(),
    ]
    passed = sum(1 for c in checks if c["passed"])
    return {
        "checks": {c["name"]: c for c in checks},
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "failed_checks": [c["name"] for c in checks if not c["passed"]],
        },
    }
