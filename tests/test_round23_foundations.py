"""Tests for Round-23 foundations lane."""
from __future__ import annotations
from fractions import Fraction
from experiments.round23_foundations import core, sections


def test_model_and_c5_subadditivity():
    r = sections.build_results()
    assert r["summary"]["failed_checks"] == []
    assert r["checks"]["distributed_observation_demand_model_contract"]["passed"]
    sub = r["checks"]["c5_subadditivity_and_cut_calibration"]
    assert sub["passed"] and sub["row"]["t1_feasible"] and sub["row"]["t2_feasible"]
    assert sub["row"]["cost_additive"]
    assert sub["cut"]["max_unweighted_log_bound"] == Fraction(2)


def test_distributed_identity_and_entropy_tiers():
    r = sections.build_results()
    dx = r["checks"]["distributed_observation_cut_and_identity_code"]
    assert dx["passed"] and dx["feasibility"]["ok"] and dx["cost"] == 2
    tier = r["checks"]["shannon_polymatroid_and_non_shannon_tier_contract"]
    assert tier["passed"] and tier["zy_functional"] == "-1"
    assert tier["polymatroid"]["ok"]
    assert len(tier["tiers"]["tiers"]) == 5


def test_exact_feasibility_and_error_cases():
    inst = core.c5_instance()
    # Bad map: constant broadcast cannot decode C5.
    maps = {"broadcast": tuple(0 for _ in range(32))}
    res = core.check_feasible_maps(inst, 1, maps, {"broadcast": 2})
    assert not res["ok"] and "decoder ambiguity" in res["reason"]
    # Observer dependence violation.
    inst2 = core.make_instance(2, [{"name": "o", "obs": [0], "weight": 1}],
                               [{"id": "d", "target": [0], "side_info": [], "decoder_obs": ["o"]}])
    bad = {"o": (0, 0, 1, 1)}  # depends on bit1 not observed
    assert not core.check_feasible_maps(inst2, 1, bad, {"o": 2})["ok"]
