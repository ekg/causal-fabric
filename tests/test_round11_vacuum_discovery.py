"""Tests for Round-11 lane A1: rule-derived vacuum/background discovery."""

from __future__ import annotations

import csv
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

from experiments.round11_vacuum_discovery import core
from experiments.round11_vacuum_discovery import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_vacuum_discovery"


@lru_cache(maxsize=None)
def _scan(rule: int, p_max: int, certificate_cap: int = 1024):
    return core.enumerate_rule_backgrounds(
        rule, p_max=p_max, certificate_cap=certificate_cap
    )


def test_rule_convention_and_bitwise_ring_step():
    table = [
        core.rule_bit(110, left, center, right)
        for left in (0, 1)
        for center in (0, 1)
        for right in (0, 1)
    ]
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    for rule in (0, 8, 22, 30, 45, 54, 90, 110, 170, 184, 204, 255):
        for p in (1, 2, 3, 5, 7):
            for x in range(1 << p):
                assert core.ring_step_int(x, rule, p) == core.ring_step_naive(
                    x, rule, p
                )


def test_rotation_signed_shift_minimal_period_and_necklace_helpers():
    # shift_s + rotation convention against explicit cell re-indexing.
    for p in (1, 4, 7, 14):
        for x in range(1 << p):
            word = core.int_to_word(x, p)
            for s in range(p):
                expected = "".join(word[(i - s) % p] for i in range(p))
                assert core.int_to_word(core.rotate_int(x, s, p), p) == expected
    # signed representative lies in (-p/2, p/2] and is congruent to s.
    for p in range(1, 17):
        for s in range(p):
            r = core.signed_shift(s, p)
            assert -p < 2 * r <= p
            assert r % p == s
    # minimal spatial periods.
    assert core.minimal_period_int(core.word_to_int("0101"), 4) == 2
    assert core.minimal_period_int(core.word_to_int("0111"), 4) == 4
    assert core.minimal_period_int(core.word_to_int("0"), 1) == 1
    # primitive binary necklaces p <= 16: exact number-theoretic count.
    assert core.primitive_necklace_count_total(6) == 23
    assert core.primitive_necklace_count_total(16) == 8800


def test_constructive_discovery_rule110_recovers_ether_without_hardcoding():
    scan = _scan(110, 14, 1024)
    assert scan["checks"]["class_consistency_failures"] == 0
    assert scan["checks"]["certificate_failures"] == 0
    assert not scan["truncated"]

    shifts = sorted(
        (c["word"], c["p"], c["s_raw"], c["s_signed"], c["L"])
        for c in scan["classes"]
        if c["kind"] == "shift_ether"
    )
    assert shifts == [
        ("00010011011111", 14, 10, -4, 7),
        ("00101111", 8, 5, -3, 8),
        ("001111011", 9, 3, 3, 3),
        ("0111", 4, 2, 2, 2),
    ]
    fixed = [(c["word"], c["p"], c["s_raw"], c["L"]) for c in scan["classes"]
             if c["kind"] == "fixed_point"]
    assert fixed == [("0", 1, 0, 1)]

    ether = next(c for c in scan["classes"] if c["word"] == "00010011011111")
    assert ether["kind"] == "shift_ether"
    assert ether["p"] == 14
    assert ether["s_raw"] == 10
    assert ether["s_signed"] == -4
    assert ether["L"] == 7
    assert ether["F_word"] == "00110111110001"
    assert ether["shift_return_q"] == 1
    assert ether["shift_return_d"] == 10
    assert ether["orbit_states"] == 14
    assert ether["f_cycles"] == 2
    assert ether["phase_formula_kind"] == "shift_phase"
    assert ether["phase_formula_cell_checks"] == 98
    assert ether["failures"] == 0
    assert len(ether["orbit_sha256"]) == 64
    assert len(ether["cycle_sha256"]) == 64


def test_constructive_discovery_rule54_ether_cycle():
    scan = _scan(54, 4, 1024)
    assert scan["classes_total"] == 3
    assert scan["checks"]["certificate_failures"] == 0

    gen = [
        c
        for c in scan["classes"]
        if c["word"] == "0001" and c["kind"] == "general_temporal_cycle"
    ]
    assert len(gen) == 1
    cert = gen[0]
    assert cert["p"] == 4
    assert cert["s_raw"] is None
    assert cert["s_signed"] is None
    assert cert["L"] == 4
    assert cert["shift_return_q"] == 2
    assert cert["shift_return_d"] == 2
    assert cert["F_word"] == "1011"
    assert cert["orbit_states"] == 8
    assert cert["f_cycles"] == 2
    assert cert["phase_formula_cell_checks"] == 16
    assert cert["failures"] == 0
    # Hashes of the 8-word orbit and of the 4-step cycle from 0001.
    assert (
        cert["orbit_sha256"]
        == "18bc5c38365a5ffc31a0abe6d65be3df786b0d02694be959d5c676282d4bf4cb"
    )
    assert (
        cert["cycle_sha256"]
        == "f1e8c94c3869f1d08fde0e214fed54dd1ece01216367b2dfce8cf6cf25561361"
    )

    # Directly verify the witness orbit and F-cycle from the local rule.
    x = core.word_to_int("0001")
    cycle = [x]
    cur = x
    for _ in range(3):
        cur = core.ring_step_int(cur, 54, 4)
        cycle.append(cur)
    assert [core.int_to_word(y, 4) for y in cycle] == [
        "0001",
        "1011",
        "0100",
        "1110",
    ]
    assert core.ring_step_int(cur, 54, 4) == x
    assert core.ring_step_int(core.ring_step_int(x, 54, 4), 54, 4) == core.rotate_int(
        x, 2, 4
    )
    orbit = sorted(
        {
            core.int_to_word(core.rotate_int(y, s, 4), 4)
            for y in cycle
            for s in range(4)
        }
    )
    assert orbit == [
        "0001",
        "0010",
        "0100",
        "0111",
        "1000",
        "1011",
        "1101",
        "1110",
    ]


def test_constructive_discovery_rule184_zero_and_shift_ethers():
    scan = _scan(184, 4, 1024)
    assert scan["checks"]["certificate_failures"] == 0
    fixed = sorted((c["word"], c["p"], c["s_raw"], c["L"]) for c in scan["classes"]
                   if c["kind"] == "fixed_point")
    assert fixed == [("0", 1, 0, 1), ("1", 1, 0, 1)]
    shifts = sorted(
        (c["word"], c["p"], c["s_raw"], c["L"])
        for c in scan["classes"]
        if c["kind"] == "shift_ether"
    )
    assert shifts == [
        ("0001", 4, 1, 4),
        ("001", 3, 1, 3),
        ("01", 2, 1, 2),
        ("011", 3, 2, 3),
        ("0111", 4, 3, 4),
    ]
    # Zero background (all-zero fixed word) is discovered, not hardcoded.
    zero = next(c for c in scan["classes"] if c["word"] == "0" and c["p"] == 1)
    assert zero["kind"] == "fixed_point"
    assert zero["s_raw"] == 0 and zero["L"] == 1


def test_trivial_negative_controls_only_constant_fixed_points():
    for rule, word in ((0, "0"), (255, "1"), (8, "0")):
        scan = _scan(rule, 4, 1024)
        assert scan["classes_total"] == 1
        assert scan["class_counts"]["by_kind"] == {
            "fixed_point": 1,
            "shift_ether": 0,
            "general_temporal_cycle": 0,
        }
        cert = scan["classes"][0]
        assert cert["word"] == word
        assert cert["p"] == 1
        assert cert["kind"] == "fixed_point"
        assert cert["s_raw"] == 0
        assert cert["L"] == 1
        assert cert["failures"] == 0


def test_control_rules_170_and_204_match_all_primitive_necklaces():
    expected_total = core.primitive_necklace_count_total(6)
    assert expected_total == 23
    for rule in (170, 204):
        scan = _scan(rule, 6, 1024)
        assert scan["classes_total"] == expected_total
        assert scan["checks"]["certificate_failures"] == 0
        if rule == 170:
            assert scan["class_counts"]["by_kind"]["fixed_point"] == 2
            assert (
                scan["class_counts"]["by_kind"]["shift_ether"]
                == expected_total - 2
            )
        else:
            assert (
                scan["class_counts"]["by_kind"]["fixed_point"] == expected_total
            )


def test_bounded_basin_census_exact_on_declared_rings():
    scan110 = _scan(110, 14, 1024)
    known110 = {(e["p"], e["word"]): e["kind"] for e in scan110["class_index"]}
    census = core.ring_attractor_census(110, 14, known110)
    assert census["ring_size"] == 16384
    assert census["unmatched_basin_states"] == 0
    assert census["spatial_period_cycle_failures"] == 0
    assert census["matched_basin_states"] == 16384
    assert census["cycle_count"] == 15
    assert census["background_classes_visited"] == 6
    assert sum(b["basin_states"] for b in census["top_basins"]) == 16384
    ether = next(
        b for b in census["top_basins"] if b["word"] == "00010011011111"
    )
    # Reproduces the Round-9 own-ring basin 4221/8192 for the Rule-110 ether.
    assert ether["basin_states"] == 8442
    assert ether["basin_fraction"] == "4221/8192"
    assert ether["cycle_count"] == 2

    scan54 = _scan(54, 4, 1024)
    known54 = {(e["p"], e["word"]): e["kind"] for e in scan54["class_index"]}
    census54 = core.ring_attractor_census(54, 4, known54)
    assert census54["ring_size"] == 16
    assert census54["unmatched_basin_states"] == 0
    assert census54["matched_basin_states"] == 16
    ether54 = next(b for b in census54["top_basins"] if b["word"] == "0001")
    assert ether54["basin_states"] == 8
    assert ether54["basin_fraction"] == "1/2"


def test_witness_verification_detects_missing_discovery():
    scans = [_scan(rule, 4, 1024) for rule in (110, 54, 184)]
    index = {
        110: {},
        54: {},
        184: {},
    }
    # Empty index: every declared witness must fail to be recovered.
    report = run_all.verify_witnesses(index)
    assert report["failures"] > 0
    assert all(not w["recovered"] for w in report["witnesses"])
    # Full small-cap index recovers the small-period witnesses.
    index2 = {
        110: {(e["p"], e["word"]): e for e in scans[0]["class_index"]},
        54: {(e["p"], e["word"]): e for e in scans[1]["class_index"]},
        184: {(e["p"], e["word"]): e for e in scans[2]["class_index"]},
    }
    report2 = run_all.verify_witnesses(index2)
    by_name = {w["name"]: w for w in report2["witnesses"]}
    assert by_name["rule54_ether_orbit"]["recovered"]
    assert by_name["rule54_ether_orbit"]["failures"] == 0
    assert by_name["rule184_zero_background"]["recovered"]
    assert by_name["rule184_zero_background"]["failures"] == 0
    # Rule-110 ether has period 14, outside the p<=4 index used here.
    assert not by_name["rule110_ether"]["recovered"]


def test_report_results_json_schema_counts_and_zero_failures():
    results = json.loads((LANE / "data/results.json").read_text())
    assert results["lane"] == "round11_vacuum_discovery"
    cs = results["checks_summary"]
    assert cs["exact_failures_total"] == 0
    for key in (
        "enumeration_class_consistency_failures",
        "certificate_failures",
        "witness_failures",
        "negative_control_failures",
        "basin_failures",
    ):
        assert cs[key] == 0
    assert cs["certificate_checks"] == sum(
        r["checks"]["certificate_checks"] for r in results["background_scan"]
    )
    assert cs["witness_checks"] == results["witness_recovery"]["checks"]
    assert cs["basin_ring_state_checks"] > 200000

    scans = {r["rule"]: r for r in results["background_scan"]}
    expected = {
        110: (26, 1, 4, 21),
        54: (53, 1, 7, 45),
        184: (803, 2, 801, 0),
        30: (31, 2, 4, 25),
        45: (72, 1, 4, 67),
        22: (24, 2, 5, 17),
        90: (163, 2, 14, 147),
        0: (1, 1, 0, 0),
        255: (1, 1, 0, 0),
        8: (1, 1, 0, 0),
        170: (8800, 2, 8798, 0),
        204: (8800, 8800, 0, 0),
    }
    assert set(scans) == set(expected)
    for rule, (total, fixed, shift, general) in expected.items():
        scan = scans[rule]
        assert scan["classes_total"] == total
        assert scan["class_counts"]["by_kind"] == {
            "fixed_point": fixed,
            "shift_ether": shift,
            "general_temporal_cycle": general,
        }
        assert scan["classes_certified"] == len(scan["classes"])
        assert scan["checks"]["certificate_failures"] == 0
        assert scan["checks"]["class_consistency_failures"] == 0
        # Rule 170/204 exceed the declared control certificate cap and are truncated.
        if rule in (170, 204):
            assert scan["truncated"] is True
            assert scan["classes_certified"] == core.DEFAULT_CAPS["certificate_cap_control"]
        else:
            assert scan["truncated"] is False

    # Every certified class satisfies L = q*p/gcd(p,d), s_raw/signed fields agree,
    # and all per-class failure counters are zero.
    total_certified = 0
    for scan in scans.values():
        for cert in scan["classes"]:
            total_certified += 1
            p = cert["p"]
            q = cert["shift_return_q"]
            d = cert["shift_return_d"]
            L = q * (p // math.gcd(p, d))
            assert cert["L"] == L
            if q == 1:
                assert cert["s_raw"] == d
                assert cert["s_signed"] == core.signed_shift(d, p)
            else:
                assert cert["s_raw"] is None and cert["s_signed"] is None
            assert cert["failures"] == 0
            assert cert["orbit_states"] == cert["f_cycles"] * cert["L"]
            assert len(cert["orbit_sha256"]) == 64
            assert len(cert["cycle_sha256"]) == 64
    assert total_certified == sum(r["classes_certified"] for r in scans.values())

    # Witness recovery of the three Round-9 convention targets.
    w = {x["name"]: x for x in results["witness_recovery"]["witnesses"]}
    assert results["witness_recovery"]["failures"] == 0
    assert w["rule110_ether"]["recovered"] is True
    assert w["rule110_ether"]["discovered_p"] == 14
    assert w["rule110_ether"]["discovered_kind"] == "shift_ether"
    assert w["rule110_ether"]["discovered_s_raw"] == 10
    assert w["rule110_ether"]["discovered_s_signed"] == -4
    assert w["rule110_ether"]["discovered_L"] == 7
    assert w["rule54_ether_orbit"]["recovered"] is True
    assert w["rule54_ether_orbit"]["discovered_kind"] == "general_temporal_cycle"
    assert w["rule54_ether_orbit"]["witness_cycle_words"] == [
        "0001",
        "1011",
        "0100",
        "1110",
    ]
    assert w["rule184_zero_background"]["recovered"] is True
    assert w["rule184_zero_background"]["discovered_p"] == 1
    assert w["rule184_zero_background"]["discovered_kind"] == "fixed_point"

    # Basin evidence: every declared ring's attractors are fully matched.
    for rule_key, rows in results["basin_evidence"]["by_rule"].items():
        assert [row["n"] for row in rows] == results["caps"]["basin_ring_sizes"]
        for row in rows:
            assert row["unmatched_basin_states"] == 0
            assert row["spatial_period_cycle_failures"] == 0
            assert row["matched_basin_states"] == row["ring_size"]

    # Deterministic LCG probe (bounded numerical evidence, not a certificate).
    lcg = results["lcg_ring_probe"]["by_rule"]
    assert lcg["0"]["hit_trials"] == 32
    assert lcg["255"]["hit_trials"] == 32
    assert lcg["110"]["hit_trials"] == 1
    assert lcg["110"]["hits_by_class"] == {"p14:00010011011111:shift_ether": 1}
    assert lcg["184"]["hit_trials"] == 5
    assert lcg["184"]["hits_by_class"] == {"p2:01:shift_ether": 5}


def test_discovery_core_contains_no_hardcoded_witness_words():
    core_src = (LANE / "core.py").read_text()
    for literal in ("00010011011111", "0001", "0111", "00101111", "001111011"):
        assert literal not in core_src


def test_manifest_hashes_match_committed_files():
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round11_vacuum_discovery"
    assert manifest["command"] == "python3 -m experiments.round11_vacuum_discovery.run_all"
    assert manifest["results_file"] == "data/results.json"
    results_path = LANE / "data/results.json"
    assert (
        manifest["results_sha256"]
        == hashlib.sha256(results_path.read_bytes()).hexdigest()
    )
    expected_sources = {
        "experiments/round11_vacuum_discovery/__init__.py",
        "experiments/round11_vacuum_discovery/core.py",
        "experiments/round11_vacuum_discovery/run_all.py",
        "experiments/round11_vacuum_discovery/notes.md",
        "experiments/round11_vacuum_discovery/claims.tsv",
        "tests/test_round11_vacuum_discovery.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    assert manifest["parameters"]["caps"]["p_max"] == 16
    assert len(manifest["parameters"]["panel"]) == 12


def test_claims_tsv_exact_schema_and_labels():
    path = LANE / "claims.tsv"
    rows = list(csv.reader(path.open(newline=""), delimiter="\t"))
    assert rows[0] == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    assert len(rows) >= 8
    allowed_status = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    for row in rows[1:]:
        assert len(row) == 9, row
        assert row[0] and not row[0].startswith("R11")
        assert row[2] in allowed_status, row[2]
        assert row[7] == "round11-vacuum-discovery"
        assert row[8] == "11"
        assert all(cell != "" for cell in row)
