"""Tests for Round-14 lane A2 (org-discovery)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round14_org_discovery import core
from experiments.round14_org_discovery import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_org_discovery"
R13_PATH = ROOT / "experiments/round13_closure_chemistry/data/results.json"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]
STATUS_LABELS = {"proved", "independently reproduced", "numerically supported",
                 "conjectural", "refuted"}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _r13() -> dict:
    return json.loads(R13_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _rule110_discovery():
    bg = core.select_background(110, 14, "max_p")
    caps = dict(run_all.CAPS)
    disc = core.discover_elementary_species(110, bg, caps)
    filt = core.filter_decomposable_species(110, bg, disc["molecules"], disc["interfaces"])
    species = filt["molecules"] + filt["interfaces"]
    line = core.LineBackground(110, bg, caps["line_n"], caps["line_center"])
    for sp in species:
        sp["alignments"] = core.compute_alignments(
            sp, line, caps["align_horizon"], caps["align_min_checks"], caps["line_margin"]
        )
    return bg, disc, filt, species, caps


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_eca_rule_and_shift_conventions():
    # Exhaustive local rule table for rule numbers used in this lane.
    for rule in (0, 30, 54, 90, 110, 184, 255):
        for l in (0, 1):
            for c in (0, 1):
                for h in (0, 1):
                    expected = (rule >> (4 * l + 2 * c + h)) & 1
                    assert core.rule_bit(rule, l, c, h) == expected
    # Ring and line update agree away from the boundaries.
    x = core.word_to_int("00010011011111")
    y_ring = core.ring_step(x, 110, 14)
    rows = core.LineBackground(
        110, core.select_background(110, 14, "max_p"), 60, 30
    )
    assert rows.p == 14 and rows.s == 10
    # shift_s convention: output bit i = input bit (i-s) mod p.
    w = core.word_to_int("1000")
    assert core.int_to_word(core.rotate_int(w, 1, 4), 4) == "0100"
    assert core.int_to_word(core.rotate_int(w, 3, 4), 4) == "0001"
    assert y_ring == core.ring_step(x, 110, 14)


def test_background_census_and_selection():
    r110 = core.select_background(110, 14, "max_p")
    assert (r110["word"], r110["p"], r110["s"], r110["signed_s"], r110["L"]) == (
        "00010011011111", 14, 10, -4, 7
    )
    assert r110["pure_shift_classes_within_p_max"] == 5
    r54 = core.select_background(54, 8, "max_p")
    assert (r54["word"], r54["p"], r54["s"], r54["signed_s"], r54["L"]) == (
        "00010111", 8, 5, -3, 8
    )
    assert r54["pure_shift_classes_within_p_max"] == 4
    r184 = core.select_background(184, 8, "declared", "01")
    assert (r184["word"], r184["p"], r184["s"], r184["L"]) == ("01", 2, 1, 2)
    assert r184["pure_shift_classes_within_p_max"] == 33
    # Exact phase evolution F_R(phase_r) = phase_{r+s} on the selected Rule-110 ether.
    w = r110["word_int"]
    for r in range(14):
        phase_r = core.rotate_int(w, r, 14)
        phase_next = core.rotate_int(w, (r + r110["s"]) % 14, 14)
        assert core.ring_step(phase_r, 110, 14) == phase_next


def test_rule110_seed_discovery_matches_round13_elementary():
    bg, disc, filt, species, caps = _rule110_discovery()
    assert disc["stats"] == {
        "line_seed_simulations": 2590,
        "rigid_checks": 11728,
        "molecules": 6,
        "interfaces": 13,
        "species_total": 19,
    }
    assert filt["stats"]["species_kept_total"] == 19
    assert filt["stats"]["molecules_removed"] == 0
    assert filt["stats"]["interfaces_removed"] == 0
    ours = {s["species_id"] for s in species}
    r13_primary = _r13()["primary_rule110"]
    expected = {s["species_id"] for s in r13_primary["species"] if s["origin"] == "seed"}
    assert len(expected) == 19
    assert ours == expected
    # Alignment sets also match the committed elementary species records.
    r13_by_id = {s["species_id"]: s for s in r13_primary["species"]}
    for sp in species:
        assert sorted(map(tuple, sp["alignments"])) == sorted(
            map(tuple, r13_by_id[sp["species_id"]]["alignments"])
        )


def test_decomposability_filter_controls_and_negative_rules():
    caps = dict(run_all.CAPS)
    # Rule 54 on selected pure-shift background.
    bg54 = core.select_background(54, 8, "max_p")
    d54 = core.discover_elementary_species(54, bg54, caps)
    f54 = core.filter_decomposable_species(54, bg54, d54["molecules"], d54["interfaces"])
    assert d54["stats"] == {
        "line_seed_simulations": 1240,
        "rigid_checks": 32269,
        "molecules": 9,
        "interfaces": 3,
        "species_total": 12,
    }
    assert f54["stats"] == {
        "molecules_kept": 1,
        "interfaces_kept": 3,
        "molecules_removed": 8,
        "interfaces_removed": 0,
        "species_kept_total": 4,
    }
    # Rule 184 on declared alternating 01 background.
    bg184 = core.select_background(184, 8, "declared", "01")
    d184 = core.discover_elementary_species(184, bg184, caps)
    f184 = core.filter_decomposable_species(184, bg184, d184["molecules"], d184["interfaces"])
    assert d184["stats"] == {
        "line_seed_simulations": 250,
        "rigid_checks": 12442,
        "molecules": 16,
        "interfaces": 4,
        "species_total": 20,
    }
    assert f184["stats"] == {
        "molecules_kept": 2,
        "interfaces_kept": 2,
        "molecules_removed": 14,
        "interfaces_removed": 2,
        "species_kept_total": 4,
    }
    # Negative controls 0 and 255 are vacuous under the declared seed caps.
    for rule in (0, 255):
        bg = core.select_background(rule, 8, "max_p")
        disc = core.discover_elementary_species(rule, bg, caps)
        assert disc["stats"]["species_total"] == 0
        assert disc["stats"]["rigid_checks"] == 0


def test_min_token_parser_and_kinematic_consensus_on_known_reaction():
    bg, disc, filt, species, caps = _rule110_discovery()
    sp_by_id = {s["species_id"]: s for s in species}
    left = sp_by_id["R110-I-07dbafa7275e"]
    right = sp_by_id["R110-I-a398b2c4e686"]
    templates = run_all.prepare_for_rule(110, bg, species, caps)
    kin = run_all.kinematics_map(species, 110, bg, caps)
    rec = core.run_pair_experiment(
        110, bg, left, right,
        sorted(left["alignments"])[0], sorted(right["alignments"])[0],
        caps, templates, kin,
    )
    assert rec["outcome_class"] == "emergent_known"
    assert rec["outgoing_ids"] == ["R110-I-17fef48c7c08"]
    assert rec["initial_row_sha256"] is not None
    assert rec["final_row_sha256"] is not None
    # Kinematic consistency rejects the wrong velocity partner ac19 in the
    # ambiguous sharp-interface shape class on the raw final-row parse.
    assert len(rec["consistent_multisets"]) == 1


def test_organization_fixed_point_synthetic():
    species = ["A", "B", "C", "D"]
    reactions = [
        {"reactants": ["A", "B"], "products": ["A"]},
        {"reactants": ["A", "B"], "products": ["B"]},
        {"reactants": ["C", "D"], "products": ["C"]},
        {"reactants": ["C", "D"], "products": ["D"]},
    ]
    res = core.organization_analysis(species, reactions, max_closed_sets=1000)
    assert res["closed_enumeration_capped"] is False
    org_ids = sorted(o["species_ids"] for o in res["organizations"])
    assert org_ids == [["A", "B"], ["A", "B", "C", "D"], ["C", "D"]]
    core_ids = sorted(c["species_ids"] for c in res["minimal_cores"])
    assert core_ids == [["A", "B"], ["C", "D"]]
    assert sorted(c["size"] for c in res["minimal_cores"]) == [2, 2]


def test_ring1120_witness_reconstruction_hash_and_parse():
    witness = _r13()["domain_interface_witness_ring1120"]
    bg, disc, filt, species, caps = _rule110_discovery()
    rule = 110
    N = int(witness["ring_size"])
    line = core.LineBackground(rule, bg, N, N // 2)
    start, end = witness["initial_interval"]
    row = line.piecewise_row(
        [0, witness["interior_shift_phase"], 0], [0, start, end, N]
    )
    assert core.sha256_text(core.int_to_word(row, N)) == witness["ring_row_sha256_t0"]
    # Simulate directly to t=420 and check the committed final hash and counts.
    defects = {}
    rows = {}
    checkpoints = set(witness["checkpoint_times"])
    phase_bg = line
    for t in range(0, 421):
        if t in checkpoints:
            rows[t] = row
            defects[str(t)] = bin(
                row ^ phase_bg.phase_row_int((bg["s"] * t) % bg["p"])
            ).count("1")
        if t < 420:
            row = core.ring_step(row, rule, N)
    assert core.sha256_text(core.int_to_word(rows[420], N)) == witness["ring_row_sha256_t420"]
    assert defects == {str(k): int(v) for k, v in witness["expected_defect_counts"].items()}
    templates = core.prepare_templates(core.template_table(species), line)
    pr = core.parse_ring_row(
        rows[0], rule, bg, N, templates,
        max_tokens=caps["parse_max_tokens"], max_parses=caps["parse_max_parses"],
        max_nodes=caps["ring_parse_max_nodes"], vacuum_cut_pad=caps["ring_vacuum_cut_pad"],
    )
    assert pr["unique"] is True
    assert pr["multiset"] == [
        "R110-I-a398b2c4e686", "R110-I-ad0723260fe9"
    ]


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_manifest_consistency_and_classifications():
    manifest = _manifest()
    results = _results()
    raw = (LANE / "data/results.json").read_bytes()
    assert manifest["lane"] == "round14_org_discovery"
    assert manifest["command"] == "python3 -m experiments.round14_org_discovery.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round14_org_discovery.py"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["results_bytes"] == len(raw)
    assert not _has_float(results)
    for rel, sha in manifest["source_sha256"].items():
        assert _sha256_file(ROOT / rel) == sha, rel
    summary = results["summary"]
    assert summary["rule110_committed_organization_count"] == 4
    assert summary["rule110_committed_minimal_core_sizes"] == [9, 17]
    assert summary["rule110_committed_core00_unresolved_internal"] == 0
    assert summary["rule110_primary_class"] == "algebraic_only"
    assert summary["rule54_control_class"] == "non_vacuous_no_algebraic_organization_within_caps"
    assert summary["rule184_control_class"] == "non_vacuous_no_algebraic_organization_within_caps"
    assert summary["negative_controls"] == {"0": "vacuous", "255": "vacuous",
                                           "30": "vacuous", "90": "vacuous"}
    assert summary["ring1120_hash_and_counts_match"] is True
    assert summary["ring1120_parsed_species_ids"] == [
        "R110-I-a398b2c4e686", "R110-I-ad0723260fe9"
    ]
    assert summary["full_organization_realization_found"] is False
    assert summary["partial_core_membership_realization_found"] is True
    verify = results["lanes"]["rule110_primary"]["committed_network"]["independent_verification_sample"]
    assert verify["sample_size"] == 28
    assert verify["exact_match_count"] == 22
    assert verify["conflict_count"] == 0
    # Every organization has zero closure escapes on resolved reactive outcomes.
    for net in (
        results["lanes"]["rule110_primary"]["own_minimal_grain_network"]["organization_analysis"],
        results["lanes"]["rule110_primary"]["read_species_network"]["organization_analysis"],
        results["lanes"]["rule110_primary"]["committed_network"]["organization_analysis"],
    ):
        for org in net["organizations"]:
            assert org["closure_escape_count"] == 0


def test_claims_and_manifest_schema():
    claims_path = LANE / "claims.tsv"
    lines = claims_path.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    rows = [line.split("\t") for line in lines[1:]]
    assert 10 <= len(rows) <= 15
    for row in rows:
        assert len(row) == 9, row
        assert row[2] in STATUS_LABELS
        assert row[7] == "round14-org-discovery"
        assert row[8] == "14"
        assert row[0].isdigit()
    manifest = _manifest()
    required_keys = {"lane", "command", "test_command", "results_file",
                     "results_sha256", "results_bytes", "source_sha256", "parameters"}
    assert required_keys <= set(manifest.keys())
    expected_sources = {
        "experiments/round14_org_discovery/__init__.py",
        "experiments/round14_org_discovery/core.py",
        "experiments/round14_org_discovery/run_all.py",
        "experiments/round14_org_discovery/notes.md",
        "experiments/round14_org_discovery/claims.tsv",
        "tests/test_round14_org_discovery.py",
    }
    assert expected_sources <= set(manifest["source_sha256"].keys())
    assert "caps" in manifest["parameters"]
