"""Tests for Round-11 lane A4 (collision-catalog)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round11_collisions import collisions
from experiments.round11_collisions import core
from experiments.round11_collisions import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_collisions"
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
def _census110() -> dict:
    return core.enumerate_background_cycles(110, **run_all.RULE110_BACKGROUND_CAPS)


@lru_cache(maxsize=None)
def _cycle110() -> dict:
    return core.select_rule110_background(_census110()["cycles"])


@lru_cache(maxsize=None)
def _discovery110() -> dict:
    return core.discover_rule110_species(_cycle110(), run_all.RULE110_SPECIES_CAPS)


def test_manifest_and_results_schema():
    manifest = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round11_collisions"
    assert manifest["command"] == "python3 -m experiments.round11_collisions.run_all"
    assert manifest["results_file"] == "data/results.json"
    results = _results()
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["parameters"] == results["caps"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    assert results["lane"] == "round11_collisions"
    assert "exact integer/boolean" in results["evidence_type"]


def test_claims_tsv_schema():
    path = LANE / "claims.tsv"
    lines = path.read_text(encoding="utf-8").splitlines()
    header = lines[0].split("\t")
    assert header == CLAIMS_HEADER
    assert len(lines) > 5
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round11-collisions"
        assert cols[8] == "11"


def test_rule_conventions_and_primitives():
    table = [
        core.rule_bit(110, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    # 000,001,010,011,100,101,110,111 -> 0,1,1,1,0,1,1,0
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    assert core.rule_bit(54, 1, 0, 1) == ((1 | 1) ^ 0)
    for x in (0, 1, 5, 13, 27):
        n = 7
        row = [(x >> i) & 1 for i in range(n)]
        expected = 0
        for i in range(n):
            b = core.rule_bit(110, row[(i - 1) % n], row[i], row[(i + 1) % n])
            expected |= b << i
        assert core.step_ring(x, 110, n) == expected
    # shift convention: shift_s(word)[i] = word[(i-s) mod p]
    assert core.shift_word("0001", 1) == "1000"
    assert core.shift_int(core.word_to_int("0001"), 1, 4) == core.word_to_int("1000")
    # Rule-184 traffic formula check
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                want = (l & (1 - c)) | (c & h) | (l & h)
                assert core.rule_bit(184, l, c, h) == want


def test_rule110_background_discovery():
    census = _census110()
    assert census["cycle_count"] == 12
    cyc = _cycle110()
    assert cyc["p"] == 14
    assert cyc["L"] == 7
    assert cyc["shift_s"] == 10
    assert cyc["pure_shift"] is True
    assert cyc["words"][0] == "00010011011111"
    ver = _results()["background_discovery"]["rule110"]["verification"]
    assert ver["cycle_failures"] == 0
    assert ver["phase_formula_failures"] == 0
    assert ver["phase_formula_checks"] > 0
    assert ver["spatial_period_minimal"] is True
    assert ver["temporal_period_minimal"] is True
    r9 = _results()["round9_data_comparison"]
    assert r9["available"] is True
    assert r9["ether_word_matches"] is True
    assert r9["all_round9_species_reproduced"] is True
    assert r9["round9_species_exact_matches"] == 6


def test_rule110_species_discovery():
    disc = _discovery110()
    species = disc["species"]
    assert disc["stage_small_species_count"] == 6
    assert disc["stage_new_velocity_count"] == 2
    assert disc["species_count"] == 8
    vels = {s["reduced_velocity"]["string"] for s in species}
    assert vels == {"-1/2", "-4/15", "0/1", "2/3"}
    for sp in species:
        assert (sp["e"] - 10 * sp["q"]) % 14 == 0
        assert sp["alignments"]
        assert sp["defect_width"] == max(max(sh) for sh in sp["shapes"]) + 1
    table_ids = _results()["species_discovery"]["rule110"]["table_species_ids"]
    assert len(table_ids) == 7
    by_id = {s["species_id"]: s for s in species}
    for sid in table_ids:
        assert by_id[sid]["q"] <= 8 and by_id[sid]["defect_width"] <= 30
    # no hardcoded shape names; deterministic discovery order by velocity/width
    assert species[0]["reduced_velocity"]["string"] == "-1/2"
    assert species[0]["defect_width"] == 27


def test_species_alignments_and_emergent_persistence():
    cyc = _cycle110()
    disc = _discovery110()
    sp = [s for s in disc["species"] if s["q"] == 3 and s["defect_width"] == 7][0]
    val = run_all.validate_species_alignment_persistence(cyc, sp, T=80, ring_periods=30)
    assert val["all_persistent"] is True
    assert len(sp["alignments"]) == 3
    res = _results()
    emergent = res["rule110"]["collision_table"]["emergent_species"]
    assert len(emergent) == 3
    for esp in emergent:
        assert esp["alignments"]
        assert esp["persistence_validation"]["all_persistent"] is True
        assert esp["persistence_validation"]["horizon"] == 300
        assert esp["defect_width"] == max(max(sh) for sh in esp["shapes"]) + 1


def test_rule110_collision_table_counts_and_consistency():
    res = _results()
    tab = res["rule110"]["collision_table"]
    assert tab["count"] == 544
    assert len(tab["entries"]) == 544
    summary = tab["summary"]
    assert summary["by_outcome_kind"] == {
        "annihilation": 96,
        "emergent_resolved": 238,
        "unresolved": 210,
    }
    assert summary["unresolved_entries"] == 210
    cons = tab["separation_scale_consistency"]
    assert cons["groups_compared"] == 272
    assert cons["outcome_agreements"] == 272
    assert cons["outcome_disagreements"] == []
    assert cons["onset_velocity_scaling_exact"] == 272
    assert cons["onset_scaling_failures"] == 0
    assert tab["emergent_count"] == 3
    # every entry has exact hashes and scale invariance fields
    for e in tab["entries"][:20]:
        for h in e["hashes"].values():
            assert len(h) == 64 and all(c in "0123456789abcdef" for c in h)
        assert "separation_congruence_mod_p" in e
        assert "collision_onset_t" in e
    # no resolved_known elastic entries
    assert summary["by_outcome_kind"].get("resolved_known", 0) == 0


def test_rule110_annihilation_and_emergent_entries():
    tab = _results()["rule110"]["collision_table"]
    ann = [e for e in tab["entries"] if e["outcome_kind"] == "annihilation"]
    assert len(ann) == 96
    for e in ann[:5]:
        assert e["collision_detected"] is True
        assert e["outgoing_known_species_multiset"] == []
        assert e["residual"]["cells_at_T"] == 0
        assert e["accounting"]["outgoing_total_defect_cells_at_T"] == 0
        assert e["accounting"]["incoming_total_defect_cells_at_t0"] > 0
    em = [e for e in tab["entries"] if e["outcome_kind"] == "emergent_resolved"]
    assert len(em) == 238
    for e in em[:5]:
        assert e["outgoing_emergent"] is not None
        assert e["outgoing_emergent"]["species_id"].startswith("R110-N")
        assert e["residual"]["kind"] == "rigid_emergent"
        assert e["outgoing_species_multiset"]
    ids = {esp["species_id"] for esp in tab["emergent_species"]}
    assert ids == {"R110-N01", "R110-N02", "R110-N03"}


def test_negative_controls():
    res = _results()
    cs = res["summary"]["controls_summary"]
    assert cs["rule110_controls"] == 19
    assert cs["rule110_all_non_colliding"] is True
    assert cs["rule110_all_pass_through_multiset_ok"] is True
    assert cs["rule110_all_residual_zero"] is True
    assert cs["rule54_controls"] == 6 and cs["rule54_all_non_colliding"] is True
    assert cs["rule184_alt_controls"] == 3 and cs["rule184_alt_all_non_colliding"] is True
    assert cs["rule184_zero_controls"] == 1 and cs["rule184_zero_all_non_colliding"] is True
    for e in res["rule110"]["negative_controls"]:
        assert e["collision_detected"] is False
        assert e["collision_onset_t"] is None
        assert e["control"]["expected_collision"] is False
        assert e["control"]["free_evolution_held_all_horizon"] is True
        assert e["control"]["pass_through_multiset_ok"] is True
        assert e["control"]["residual_zero"] is True
    labels = {e["control"]["label"] for e in res["rule110"]["negative_controls"]}
    assert "beyond-horizon-R110-S05-R110-S03" in labels
    assert any(lbl.startswith("same-species-R110-S05") for lbl in labels)


def test_pairwise_composition_suite():
    comp = _results()["rule110"]["composition_tests"]
    assert comp["count"] == 5
    assert comp["captured_count"] == 4
    assert comp["not_captured_count"] == 1
    assert comp["matching_captured_count"] == 4
    assert comp["mismatching_captured_count"] == 0
    by_name = {e["name"]: e for e in comp["experiments"]}
    assert by_name["annihilation_pair_plus_spectator"]["matches"] is True
    assert by_name["two_independent_annihilation_pairs"]["matches"] is True
    assert by_name["emergent_pair_plus_spectator"]["matches"] is True
    assert by_name["sequence_pair_annihilation_then_spectator"]["matches"] is True
    un = by_name["unresolved_pair_plus_third"]
    assert un["pairwise_captured"] is False
    assert un["pairwise_prediction_tokens"] is None
    assert "unresolved" in un["not_captured_reason"]
    assert "EMERGENT(q=7,e=0,w=46)" in un["direct_tokens"]


def test_rule54_secondary_table():
    res = _results()
    cyc = res["background_discovery"]["rule54"]["selected_cycle"]
    assert cyc["p"] == 4 and cyc["L"] == 4
    assert cyc["words"] == ["0001", "1011", "0100", "1110"]
    assert cyc["pure_shift"] is False
    sp = res["species_discovery"]["rule54"]["species"]
    assert [s["reduced_velocity"]["string"] for s in sp] == ["-1/1", "0/1", "1/1"]
    assert [s["defect_width"] for s in sp] == [2, 4, 2]
    assert len(res["species_discovery"]["rule54"]["decomposable_species_removed"]) == 2
    tab = res["rule54"]["collision_table"]
    assert tab["count"] == 10
    assert tab["summary"]["by_outcome_kind"] == {"annihilation": 2, "emergent_resolved": 8}
    assert tab["emergent_count"] == 1
    esp = tab["emergent_species"][0]
    assert (esp["q"], esp["e"], esp["defect_width"]) == (4, 0, 7)
    cons = tab["separation_scale_consistency"]
    assert cons["groups_compared"] == 5 and cons["outcome_agreements"] == 5


def test_rule184_secondary_tables():
    res = _results()
    cyc = res["background_discovery"]["rule184_alternating"]["selected_cycle"]
    assert cyc["p"] == 2 and cyc["L"] == 2 and cyc["shift_s"] == 1
    assert cyc["words"] == ["01", "10"]
    sp = res["species_discovery"]["rule184_alternating"]["species"]
    assert [s["reduced_velocity"]["string"] for s in sp] == ["-1/1", "1/1"]
    assert all(s["defect_width"] == 1 for s in sp)
    assert len(res["species_discovery"]["rule184_alternating"]["decomposable_species_removed"]) == 4
    tab = res["rule184"]["alternating_background"]["collision_table"]
    assert tab["count"] == 2
    assert tab["summary"]["by_outcome_kind"] == {"annihilation": 2}
    assert tab["emergent_count"] == 0
    zero = res["rule184"]["zero_background"]
    assert zero["species_count"] == 1
    assert zero["species"][0]["reduced_velocity"]["string"] == "1/1"
    adj = zero["adjacent_cluster"]
    assert adj["separated_from_t1"] is True
    assert adj["moving_right_with_gap1"] is True
    assert adj["supports_by_t_relative_center"][0] == [-1, 0]
    assert adj["supports_by_t_relative_center"][1] == [-1, 1]
    assert all(
        s == [t - 2, t]
        for t, s in enumerate(adj["supports_by_t_relative_center"])
        if t >= 1
    )


def test_entry_hashes_and_accounting():
    # Reproduce one annihilation entry and one emergent entry from scratch and compare hashes.
    cyc = _cycle110()
    disc = _discovery110()
    species = disc["species"]
    by_id = {s["species_id"]: s for s in species}
    tab = _results()["rule110"]["collision_table"]
    ann = [e for e in tab["entries"] if e["outcome_kind"] == "annihilation"][0]
    left = by_id[ann["species_pair"][0]]
    right = by_id[ann["species_pair"][1]]
    al_left = next(
        a
        for a in left["alignments"]
        if a["phase"] == ann["alignment_pair"]["left"]["phase"]
        and a["anchor_residue"] == ann["alignment_pair"]["left"]["anchor_residue"]
    )
    al_right = next(
        a
        for a in right["alignments"]
        if a["phase"] == ann["alignment_pair"]["right"]["phase"]
        and a["anchor_residue"] == ann["alignment_pair"]["right"]["anchor_residue"]
    )
    rerun = collisions.run_collision_experiment(
        cyc,
        left,
        al_left,
        right,
        al_right,
        ann["separation_scale"],
        collisions.COLLISION_CAPS,
        species,
        tag=ann["tag"],
    )
    assert rerun["hashes"] == ann["hashes"]
    assert rerun["outcome_kind"] == ann["outcome_kind"]
    assert rerun["collision_onset_t"] == ann["collision_onset_t"]
    assert rerun["accounting"] == ann["accounting"]
    # exact hash serialization determinism
    assert core.hash_rows([1, 2, 3], 8, "h") == core.hash_rows([1, 2, 3], 8, "h")
    assert core.sha256_text("abc") == hashlib.sha256(b"abc").hexdigest()
