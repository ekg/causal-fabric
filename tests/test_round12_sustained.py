"""Tests for the Round-12 `round12_sustained` lane.

The heavy certificate generation (Rule-54 long horizon direct evolution to
T=10000 on N=48000) is executed by ``run_all``; tests verify the committed
result/manifest and independently recompute the lightweight exact components
(core primitives, Rule-110 table audit and the Rule-110 sustained recurrence
prefix through t_verify=2000, which is fast).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round12_sustained import core, rule110, rule54

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round12_sustained"


def _committed():
    return json.loads((BASE / "data/results.json").read_text(encoding="utf-8"))


def test_core_primitives():
    # ECA convention checks on known truth tables
    assert core.rule_bit(110, 1, 1, 1) == 0 and core.rule_bit(110, 1, 1, 0) == 1
    assert core.rule_bit(110, 0, 0, 0) == 0 and core.rule_bit(110, 0, 1, 0) == 1
    assert core.rule_bit(54, 0, 0, 1) == 1 and core.rule_bit(54, 1, 1, 1) == 0
    assert core.rule_bit(184, 1, 0, 0) == 1 and core.rule_bit(184, 0, 1, 0) == 0
    # ring step shifts a single 1 on Rule 170-like? check Rule 110 basic invariance
    x = core.word_to_int("0001000", 7)
    assert core.int_to_word(x, 7) == "0001000"
    assert core.minimal_spatial_period("0001") == 4
    assert core.minimal_spatial_period("0101") == 2
    # Rule 54 ether cycle: F(0001)=1011 under cell-0-leftmost convention
    assert core.step_ring(core.word_to_int("0001", 4), 54, 4) == core.word_to_int("1011", 4)
    assert core.step_ring(core.word_to_int("1011", 4), 54, 4) == core.word_to_int("0100", 4)
    assert core.step_ring(core.word_to_int("0100", 4), 54, 4) == core.word_to_int("1110", 4)
    assert core.step_ring(core.word_to_int("1110", 4), 54, 4) == core.word_to_int("0001", 4)


def test_rule110_committed_table_audit():
    audit = rule110.committed_rule110_table_obstruction()
    so = audit["structural_obstruction"]
    assert so["rule"] == 110
    assert so["entries"] == 544
    assert so["outcome_counts"] == {"emergent_resolved": 238, "annihilation": 96, "unresolved": 210}
    assert so["resolved_known_elastic_entries"] == 0
    assert so["resolved_entities_with_more_than_one_outgoing"] == 0
    assert audit["source_sha256"]


def test_rule110_sustained_prefix_recurrence():
    cert = rule110.sustained_domain_interface_certificate(run_direct_horizon=False)
    assert cert["declared"]["rule"] == 110
    assert cert["declared"]["ring_n"] == 1120
    assert cert["initial_hash_matches_committed"] is True
    assert cert["recurrence"]["failures"] == 0
    assert cert["recurrence"]["period"] == 4
    assert cert["recurrence"]["displacement"] == -2
    assert cert["recurrence"]["base_cuts_match_declared_at_r0"] is True
    assert cert["direct_verification"]["exact"] is True
    assert cert["direct_verification"]["mismatches"] == 0
    assert cert["direct_verification"]["t_verify"] == 2000
    assert cert["interface_schedule"]["events"] == 0
    assert cert["interface_schedule"]["collisions_per_period"] == 0
    assert cert["interface_schedule"]["sustained"] is True
    assert cert["interface_schedule"]["collision_recurrent"] is False
    assert cert["negative_control_flip_575"] is not None


def test_rule54_species_catalogue_bounded():
    # Light bounded check: enumerate Rule-54 ether cycle and known species shape
    cycles = core.enumerate_cycles(54, 4, 4)
    words = [c["words"] for c in cycles]
    assert ["0001", "1011", "0100", "1110"] in words


def test_committed_results_and_obstruction_honesty():
    res = _committed()
    assert res["lane"] == "round12_sustained"
    r54 = res["rule54"]
    cert = r54["collision_certificate"]
    assert cert["entry_count"] == 36
    assert cert["kind_counts"] == {"absorption": 6, "unresolved_or_other": 20,
                                   "creation": 8, "annihilation": 2}
    w = cert["witnesses"]
    assert w["regenerative_S12_plus_L"]["kind"] == "creation"
    assert w["regenerative_S12_plus_L"]["outgoing_multiset"] == ["L", "R", "R"]
    assert w["mirror_S12m_plus_R"]["kind"] == "creation"
    assert w["mirror_S12m_plus_R"]["outgoing_multiset"] == ["L", "L", "R"]
    assert w["annihilation_R_plus_L"]["kind"] == "annihilation"
    assert w["absorption_example"]["kind"] == "absorption"
    lh = r54["long_horizon"]
    assert lh["ring_n"] == 48000
    assert lh["direct_verification"]["exact"] is True
    assert lh["direct_verification"]["mismatches"] == 0
    assert lh["direct_verification"]["t_verify"] == 300
    assert lh["direct_verification"]["rows_compared_outside_collision_window"] == 213
    assert all(s["match"] for s in lh["spot_checks"])
    assert [s["t"] for s in lh["spot_checks"]] == [1000, 5000, 10000]
    nc = lh["negative_controls"]
    assert nc["far_cell_flip_first_mismatch"]["t"] == 1
    assert nc["declared_placement_mask_overlap_bits"] == 0
    assert nc["overlapping_placement_mask_overlap_bits"] > 0
    assert nc["overlapping_placement_rejected"] is True
    assert lh["cost"]["direct_horizon_cell_steps_used"] == 480000000
    assert lh["cost"]["direct_verification_cell_steps"] == 14400000
    assert lh["cost"]["hypothetical_direct_cell_steps"] == 480000000
    assert lh["cost"]["event_driven_collision_lookups"] == 1
    assert lh["cost"]["event_driven_particle_advances"] == 11
    assert lh["cost"]["predictor_base_lattice_steps"] == 0
    assert lh["collision_schedule"]["event_count"] == 1
    assert lh["collision_schedule"]["collision_recurrent"] is False
    assert lh["collision_schedule"]["collisions_per_period"] == 0
    r110 = res["rule110"]
    assert r110["table_obstruction"]["structural_obstruction"]["rule"] == 110
    assert r110["table_obstruction"]["structural_obstruction"]["entries"] == 544
    samp = r110["extended_10species_sample"]["summary"]
    assert samp["species_count"] == 10
    assert samp["pairs_sampled"] == 35
    assert samp["multi_outgoing_resolved"] == 0
    assert samp["kinds"] == {"free0": 8, "free1": 5, "unresolved_or_other": 22}
    s = r110["sustained_domain_interface"]
    assert s["recurrence"]["checks"] == 5
    assert s["negative_control_flip_575"]["t"] == 1
    assert s["cost"]["direct_horizon_cell_steps_used"] == 112000000
    assert s["cost"]["direct_verification_cell_steps"] == 2240000
    assert s["cost"]["hypothetical_direct_cell_steps"] == 112000000
    assert s["cost"]["event_driven_interface_operations"] == 700000
    assert s["cost"]["predictor_base_lattice_steps"] == 3
    assert all(s["committed_spot_hash_match"].values())
    assert s["recurrence"]["failures"] == 0
    assert s["direct_verification"]["exact"] is True
    assert s["direct_verification"]["mismatches"] == 0
    assert s["interface_schedule"]["events"] == 0
    assert s["interface_schedule"]["collisions_per_period"] == 0
    assert all(x["match"] for x in s["spot_checks"])
    assert [x["t"] for x in s["spot_checks"]] == [3000, 10000, 50000, 100000]
    obs = res["obstruction_summary"]
    assert obs["periodic_collision_schedule"] == "not achieved in either declared construction; reported as explicit obstruction"
    assert "collision-free" in obs["rule110"]
    assert "one certified prelude" in obs["rule54"]


def test_manifest_hashes():
    man = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    assert man["lane"] == "round12_sustained"
    assert man["results_file"] == "data/results.json"
    rp = BASE / "data/results.json"
    assert man["results_sha256"] == hashlib.sha256(rp.read_bytes()).hexdigest()
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    assert "tests/test_round12_sustained.py" in man["source_sha256"]
