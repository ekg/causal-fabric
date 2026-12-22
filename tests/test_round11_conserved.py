"""Tests for Round-11 lane B1 (conservation-laws / experiments/round11_conserved)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round11_conserved import analysis, core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_conserved"
CLAIMS_HEADER = [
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


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _datasets() -> dict:
    return analysis.parse_datasets(analysis.load_merged_results())


def test_manifest_and_results_schema():
    manifest = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round11_conserved"
    assert manifest["command"] == "python3 -m experiments.round11_conserved.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(raw)
    res = _results()
    assert manifest["parameters"] == res["caps"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    assert res["lane"] == "round11_conserved"
    assert res["owner"] == "round11-conservation-laws"
    assert res["round"] == 11
    assert "exact integer" in res["evidence_type"]
    # Input provenance must match current committed files.
    for item in res["input_provenance"]["results_files"]:
        p = ROOT / item["path"]
        assert p.exists(), item["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == item["sha256"], item["path"]
        assert p.stat().st_size == item["bytes"]
    for item in res["input_provenance"]["documents"]:
        p = ROOT / item["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == item["sha256"], item["path"]


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) >= 12
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round11-conservation-laws"
        assert cols[8] == "11"


def test_core_ca_primitives_and_hash():
    assert core.rule_bit(184, 1, 0, 0) == 1
    assert core.rule_bit(184, 1, 1, 0) == 0
    assert core.rule_bit(54, 0, 1, 0) == 1
    assert core.rule_bit(110, 0, 1, 0) == 1
    # Fast bit formulas equal the definition for all states of small rings.
    for rule in (110, 54, 184, 90, 102, 170):
        for n in range(1, 7):
            for x in range(1 << n):
                y = 0
                for i in range(n):
                    l = (x >> ((i - 1) % n)) & 1
                    c = (x >> i) & 1
                    h = (x >> ((i + 1) % n)) & 1
                    if core.rule_bit(rule, l, c, h):
                        y |= 1 << i
                assert core.step_ring(x, rule, n) == y, (rule, n, x)
    # Word/serialisation and hash helpers.
    assert core.word_to_int("1000", 4) == 1
    assert core.int_to_word(1, 4) == "1000"
    assert core.sha256_text("abc") == hashlib.sha256(b"abc").hexdigest()
    assert len(core.hash_rows([1, 2], 4, "hdr")) == 64


def test_rule184_microscopic_particle_number():
    res = _results()["microscopic_invariants"]["rule184_particle_number"]
    assert res["local_identity"]["failures"] == 0
    assert res["local_identity"]["triple_checks"] == 8
    assert res["ring_exhaustive"]["failures"] == 0
    assert res["ring_exhaustive"]["states_checked"] == 8190
    assert res["open_exhaustive"]["failures"] == 0
    assert res["open_exhaustive"]["states_checked"] == 8190
    w = res["open_loss_witness"]
    assert w["initial_word"] == "0001" and w["next_word"] == "0000"
    assert w["initial_particles"] == 1 and w["next_particles"] == 0
    # Direct recomputation on a subset and the open loss formula.
    for n in range(1, 11):
        for x in range(1 << n):
            assert core.step_ring(x, 184, n).bit_count() == x.bit_count()
            loss = (x >> (n - 1)) & 1
            assert core.step_open(x, 184, n).bit_count() == x.bit_count() - loss


def test_gf2_linear_invariants():
    table = _results()["microscopic_invariants"]["gf2_linear_invariants"]["rules"]
    assert table["90"]["nullity_by_n"] == {
        "3": 2, "4": 0, "5": 0, "6": 2, "7": 0, "8": 0, "9": 2, "10": 0, "11": 0, "12": 2
    }
    assert table["102"]["nullity_by_n"] == {str(n): 0 for n in range(3, 13)}
    assert table["170"]["nullity_by_n"] == {str(n): 1 for n in range(3, 13)}
    assert table["184"]["nullity_by_n"] == {str(n): 1 for n in range(3, 13)}
    expected_54 = {str(n): 0 for n in range(3, 13)}
    expected_54["4"] = 2
    assert table["54"]["nullity_by_n"] == expected_54
    assert table["110"]["nullity_by_n"] == {str(n): 0 for n in range(3, 13)}
    # Recompute small instances and verify the basis functionals are conserved.
    r54 = core.linear_invariants_gf2(54, 4)
    assert r54["linear_invariant_nullity"] == 2
    assert sorted(r54["basis_bitstrings"]) == ["0101", "1010"]
    r90 = core.linear_invariants_gf2(90, 3)
    assert r90["linear_invariant_nullity"] == 2
    r184 = core.linear_invariants_gf2(184, 5)
    assert r184["linear_invariant_nullity"] == 1
    assert r184["basis_bitstrings"] == ["11111"]
    for n, rule in ((4, 54), (3, 90), (5, 184)):
        inv = core.linear_invariants_gf2(rule, n)
        for bits in inv["basis_vectors"]:
            mask = sum(bit << i for i, bit in enumerate(bits))
            for x in range(1 << n):
                y = core.step_ring(x, rule, n)
                assert (x & mask).bit_count() % 2 == (y & mask).bit_count() % 2


def test_local_additive_charges():
    table = _results()["microscopic_invariants"]["local_additive_charges_Q"]
    rules = table["rules"]
    assert rules["184"]["nontrivial_dimensions"] == {str(k): 1 for k in range(1, 7)}
    assert rules["170"]["nontrivial_dimensions"] == {
        "1": 1, "2": 2, "3": 4, "4": 8, "5": 16, "6": 32
    }
    for r in ("54", "110", "90", "102"):
        assert rules[r]["nontrivial_dimensions"] == {str(k): 0 for k in range(1, 7)}
    cross = table["ring_crosscheck"]
    assert cross["failures"] == 0
    assert cross["checks"] == 12
    # Recompute one coboundary and one direct ring check.
    c184 = core.local_additive_charge_coboundary(184, 1)
    assert c184["phi_space_dimension"] == 2
    assert c184["trivial_dimension"] == 1
    assert c184["nontrivial_dimension"] == 1
    c54 = core.local_additive_charge_coboundary(54, 3)
    assert c54["nontrivial_dimension"] == 0
    ring184 = core.local_additive_charge_ring(184, 10, 1)
    assert ring184["phi_space_dimension"] == 2
    assert ring184["nontrivial_dimension"] == 1
    ring54 = core.local_additive_charge_ring(54, 10, 1)
    assert ring54["nontrivial_dimension"] == 0


def test_rule110_audit_and_linear_systems():
    res = _results()
    ls = res["collision_table_linear_algebra"]["rule110"]
    assert ls["species_order"] == [
        "R110-N01", "R110-N02", "R110-N03", "R110-S01", "R110-S03",
        "R110-S04", "R110-S05", "R110-S06", "R110-S07", "R110-S08",
    ]
    assert ls["count_system"]["rank"] == 7
    assert ls["count_system"]["nullity"] == 3
    assert ls["count_system"]["basis_vectors"] == [
        [1, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        [0, 1, 1, 0, 0, 1, 0, 0, 0, 0],
        [1, 1, -1, 1, 0, 0, -1, -1, -1, -1],
    ]
    assert ls["count_system"]["verification"] == {"checks": 1059, "failures": 0}
    assert ls["count_velocity_system"]["rank"] == 10
    assert ls["count_velocity_system"]["nullity"] == 0
    assert ls["excluded_unresolved_entries"] == 210
    assert ls["testable_entries"] == 334 + 19
    mods = {k: v["nullity"] for k, v in ls["modular_nullspace"].items()}
    assert mods == {"2": 3, "3": 3, "5": 3, "7": 3}
    assert ls["mod2_lifting"]["basis_lifts_to_Q_charge"] == [True, True, True]
    assert ls["mod2_lifting"]["torsion_only_vectors"] == []
    assert ls["mod2_lifting"]["verification"]["failures"] == 0
    # Recompute the system independently from parsed JSON.
    ds = _datasets()["rule110"]
    rec = analysis.collision_linear_systems(ds)
    assert rec["species_order"] == ls["species_order"]
    assert rec["count_system"]["basis_vectors"] == ls["count_system"]["basis_vectors"]
    assert rec["count_velocity_system"]["nullity"] == 0
    audit = res["rule110_glider_charge_audit"]
    assert audit["binary_eca_gf2_linear_nullity_by_n"] == {str(n): 0 for n in range(3, 13)}
    assert audit["binary_eca_local_additive_nontrivial_dims"] == {str(k): 0 for k in range(1, 7)}
    assert audit["ether_residue_vacuous"] is True
    assert "R11-S10" in audit["prior_note"]


def test_rule54_audit_and_linear_systems():
    res = _results()
    ls = res["collision_table_linear_algebra"]["rule54"]
    assert ls["species_order"] == ["R54-N01", "R54-S01", "R54-S02", "R54-S03"]
    assert ls["testable_entries"] == 16
    assert ls["count_system"]["rank"] == 3
    assert ls["count_system"]["nullity"] == 1
    assert ls["count_system"]["basis_vectors"] == [[1, 0, 1, 0]]
    assert ls["count_velocity_system"]["rank"] == 3
    assert ls["count_velocity_system"]["nullity"] == 1
    assert ls["count_velocity_system"]["basis_vectors"] == [[1, 0, 1, 0]]
    assert ls["count_system"]["verification"]["failures"] == 0
    assert ls["count_velocity_system"]["verification"]["failures"] == 0
    mods = {k: v["nullity"] for k, v in ls["modular_nullspace"].items()}
    assert mods == {"2": 2, "3": 1, "5": 1, "7": 1}
    assert ls["mod2_lifting"]["basis_lifts_to_Q_charge"] == [True, False]
    assert ls["mod2_lifting"]["torsion_only_vectors"] == [[1, 1, 0, 1]]
    assert ls["mod2_lifting"]["verification"]["failures"] == 0
    ds = _datasets()["rule54"]
    rec = analysis.collision_linear_systems(ds)
    assert rec["count_system"]["basis_vectors"] == [[1, 0, 1, 0]]
    audit = res["rule54_known_charge_audit"]
    assert audit["binary_eca_local_additive_nontrivial_dims"] == {str(k): 0 for k in range(1, 7)}
    assert audit["candidate_net_mover_violations"] == 8
    assert audit["candidate_velocity_sum_violations"] == 8
    assert len(audit["table_mod2_torsion_only_vectors"]) == 1
    assert "R11-S12" in audit["prior_charge_scope"]


def test_rule184_linear_systems_and_bridge():
    res = _results()
    ls = res["collision_table_linear_algebra"]["rule184_alternating"]
    assert ls["species_order"] == ["R184-S01", "R184-S02"]
    assert ls["testable_entries"] == 5
    assert ls["count_system"]["basis_vectors"] == [[1, -1]]
    assert ls["count_velocity_system"]["nullity"] == 0
    assert ls["count_system"]["verification"]["failures"] == 0
    bridge = res["particle_microscopic_bridges"]["rule184_alternating"]
    assert bridge["species_defect_charge"] == {"R184-S01": 1, "R184-S02": -1}
    assert bridge["entry_checks"] == 5
    assert bridge["entry_failures"] == 0
    assert bridge["table_charge_matches_signed_count"] is True
    cands = res["candidate_invariant_tests"]["rule184_alternating"]["candidates"]
    assert cands["particle_number"]["violations"] == 2
    assert cands["signed_count"]["violations"] == 0
    assert cands["lab_velocity_sum"]["violations"] == 0
    assert cands["ether_residue_sum_mod_p"]["vacuous_or_algebraically_determined"] is True
    # Independent replay of the two alternating collision entries.
    ds = _datasets()["rule184_alternating"]
    for tag in ("R184-00001", "R184-00002"):
        entry = analysis._find_entry(ds, tag)
        rep = analysis.replay_entry(entry, ds["attrs"])
        assert rep["all_hashes_match"] is True
        assert rep["accounting_defect_cells_t0_match"] is True
        assert rep["accounting_defect_cells_tT_match"] is True
        assert rep["ones_constant_all_t"] is True
        assert rep["ones_t0"] == rep["background_ones_t0"] == 120


def test_rule184_zero_baseline_and_cluster():
    res = _results()
    ls = res["collision_table_linear_algebra"]["rule184_zero"]
    assert ls["species_order"] == ["R184Z-S01"]
    assert ls["count_system"]["nullity"] == 1
    assert ls["count_velocity_system"]["nullity"] == 1
    assert ls["count_system"]["basis_vectors"] == [[1]]
    cluster = res["micro_replays"]["rule184_adjacent_cluster_replay"]
    assert cluster["all_hashes_match"] is True
    assert cluster["supports_match"] is True
    assert cluster["ones_constant_all_t"] is True
    assert cluster["ones_counts"] == [2]
    ds = _datasets()["rule184_zero"]
    rec = analysis.replay_rule184_adjacent_cluster(ds["adjacent_cluster"])
    assert rec["all_hashes_match"] is True
    assert rec["supports_match"] is True


def test_candidate_invariant_failures_and_witnesses():
    res = _results()
    cand = res["candidate_invariant_tests"]
    c110 = cand["rule110"]["candidates"]
    assert c110["particle_number"]["violations"] == 334
    assert c110["total_defect_cells_endpoint"]["violations"] == 339
    assert len(c110["total_defect_cells_endpoint"]["violating_control_tags"]) == 17
    assert len(c110["total_defect_cells_endpoint"]["violating_collision_tags"]) == 322
    assert c110["lab_velocity_sum"]["violations"] == 278
    assert c110["ether_frame_velocity_sum"]["violations"] == 334
    assert c110["ether_residue_sum_mod_p"]["violations"] == 0
    assert c110["ether_residue_sum_mod_p"]["vacuous_or_algebraically_determined"] is True
    assert c110["period_sum_q"]["violations"] == 334
    assert c110["displacement_sum_e"]["violations"] == 182
    assert c110["defect_width_sum"]["violations"] == 334
    assert c110["signed_count"]["violations"] == 126
    assert c110["species_multiset_identity"]["violations"] == 334
    assert c110["particle_number_mod_2"]["violations"] == 238
    assert c110["displacement_sum_e_mod_2"]["violations"] == 0
    assert c110["displacement_sum_e_mod_2"]["vacuous_or_algebraically_determined"] is True
    assert len(cand["rule110"]["excluded_unresolved_tags"]) == 210
    c54 = cand["rule54"]["candidates"]
    assert c54["particle_number"]["violations"] == 10
    assert c54["lab_velocity_sum"]["violations"] == 8
    assert c54["signed_count"]["violations"] == 8
    assert c54["ether_frame_velocity_sum"]["applicable"] is False
    c184 = cand["rule184_alternating"]["candidates"]
    assert c184["particle_number"]["violations"] == 2
    assert c184["total_defect_cells_endpoint"]["violations"] == 2
    assert c184["signed_count"]["violations"] == 0
    # Every violating tag has an exact witness record with hashes.
    for name in ("rule110", "rule54", "rule184_alternating", "rule184_zero"):
        block = cand[name]
        widx = block["witness_index"]
        for cname, c in block["candidates"].items():
            tags = c["violating_collision_tags"] + c["violating_control_tags"]
            assert len(tags) == c["violations"], (name, cname)
            for tag in tags:
                assert tag in widx, (name, cname, tag)
                hashes = widx[tag]["hashes"]
                assert len(hashes["initial_row_sha256"]) == 64
                assert len(hashes["spacetime_sha256"]) == 64
            if tags:
                assert c["example_witness_tag"] == tags[0]
                assert c["example_witness"]["tag"] == tags[0]


def test_no_microscopic_bridge_for_54_110():
    res = _results()
    micro = res["microscopic_invariants"]
    assert micro["naive_number_change_witnesses"]["54"]["found"] is True
    assert micro["naive_number_change_witnesses"]["54"]["initial_word"] == "1000"
    assert micro["naive_number_change_witnesses"]["54"]["next_word"] == "1101"
    assert micro["naive_number_change_witnesses"]["110"]["found"] is True
    assert micro["naive_number_change_witnesses"]["110"]["initial_word"] == "1000"
    assert micro["naive_number_change_witnesses"]["110"]["next_word"] == "1001"
    assert micro["naive_number_change_witnesses"]["184"]["found"] is False
    bridges = res["particle_microscopic_bridges"]
    assert bridges["rule54"]["microscopic_additive_Q_charge_found"] is False
    assert bridges["rule110"]["microscopic_additive_Q_charge_found"] is False
    assert bridges["rule110"]["microscopic_gf2_linear_invariant_found"] == "none for n=3..12"
    # Rule-110 template number changes are alignment-dependent; S01 is not constant.
    changes = bridges["species_number_change_by_alignment"]["rule110"]
    assert changes["R110-S01"]["constant_across_alignments"] is False
    assert set(changes["R110-S01"]["charges_by_alignment"]) == {0, 1, 3}
    # Replay witnesses show ones are not conserved.
    reps = res["micro_replays"]["selected_replays"]
    r110 = {r["tag"]: r for r in reps["rule110"]}
    assert r110["R110-00001"]["ones_t0"] == 558 and r110["R110-00001"]["ones_tT"] == 561
    assert r110["R110-00113"]["ones_t0"] == 561 and r110["R110-00113"]["ones_tT"] == 560
    r54 = {r["tag"]: r for r in reps["rule54"]}
    assert r54["R54-00001"]["ones_t0"] == 82 and r54["R54-00001"]["ones_tT"] == 81
    assert r54["R54-00005"]["ones_constant_all_t"] is False
    assert r54["R54-00005"]["ones_t0"] == 84 and r54["R54-00005"]["ones_tT"] == 80


def test_composition_and_replays():
    res = _results()
    comp = res["rule110_composition_test_checks"]
    assert comp["experiments"] == 5
    assert comp["testable_with_count_basis"] == 4
    assert comp["conserved_on_testable"] == 4
    assert comp["untestable_unregistered_emergent"] == 1
    unmatched = [r for r in comp["records"] if not r["testable_with_count_basis"]]
    assert len(unmatched) == 1
    assert unmatched[0]["unmatched_tokens"] == ["EMERGENT(q=7,e=0,w=46)"]
    replays = res["micro_replays"]
    assert replays["hash_failures"] == 0
    assert replays["rule184_adjacent_cluster_replay"]["all_hashes_match"] is True
    for name, records in replays["selected_replays"].items():
        assert records, name
        for r in records:
            assert r["all_hashes_match"] is True, r["tag"]
            assert r["accounting_defect_cells_t0_match"] is True, r["tag"]
            assert r["accounting_defect_cells_tT_match"] is True, r["tag"]
    # Independent recomputation of one replay entry.
    ds = _datasets()["rule110"]
    e = analysis._find_entry(ds, "R110-00001")
    rep = analysis.replay_entry(e, ds["attrs"])
    assert rep["all_hashes_match"] is True
    assert rep["ones_t0"] == 558
    assert rep["ones_tT"] == 561
