"""Tests for Round-13 lane A3 (closure-chemistry)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round13_closure_chemistry import closure
from experiments.round13_closure_chemistry import core
from experiments.round13_closure_chemistry import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_closure_chemistry"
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
STATUS_LABELS = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def _canonical_cycle(shapes):
    cyc = tuple(tuple(int(v) for v in sh) for sh in shapes)
    q = len(cyc)
    if q == 0:
        return tuple()
    return min(tuple(cyc[(i + u) % q] for i in range(q)) for u in range(q))


def test_manifest_and_results_schema():
    manifest = _manifest()
    results = _results()
    assert manifest["lane"] == "round13_closure_chemistry"
    assert manifest["command"] == "python3 -m experiments.round13_closure_chemistry.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert set(manifest["source_sha256"]) == set(run_all.SOURCE_FILES)
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    assert results["lane"] == "round13_closure_chemistry"
    assert results["round"] == 13
    assert results["owner"] == "round13-closure-chemistry"
    assert "exact integer" in results["evidence_type"]
    assert "no floating point" in results["evidence_type"]
    assert manifest["parameters"]["primary_rule"] == 110
    assert manifest["parameters"]["primary_caps"] == results["caps"]["primary_caps"]
    assert manifest["parameters"]["panel_caps"] == results["caps"]["panel_caps"]
    assert manifest["parameters"]["control_caps"] == results["caps"]["control_caps"]


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) >= 12
    ids = set()
    statuses = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        ids.add(cols[0])
        assert cols[2] in STATUS_LABELS, cols[2]
        statuses.add(cols[2])
        assert cols[7] == "round13-closure-chemistry"
        assert cols[8] == "13"
        for col in cols:
            assert col.strip() != ""
    assert len(ids) == len(lines) - 1
    assert "proved" in statuses
    assert "refuted" in statuses
    assert "independently reproduced" in statuses


def test_eca_and_background_census():
    # Naive rule implementation cross-check against bit-mask ring_step.
    for rule in (110, 54, 184, 30, 90):
        for x in range(1 << 8):
            naive = 0
            for i in range(8):
                l = (x >> ((i - 1) % 8)) & 1
                c = (x >> i) & 1
                h = (x >> ((i + 1) % 8)) & 1
                if core.rule_bit(rule, l, c, h):
                    naive |= 1 << i
            assert core.ring_step(x, rule, 8) == naive
    bg = core.select_background(110, 14)
    assert bg["word"] == "00010011011111"
    assert bg["p"] == 14
    assert bg["s"] == 10
    assert bg["L"] == 7
    assert bg["pure_shift_classes_within_p_max"] == 5
    # Phase formula F^t(w)[i] = w[(i - s t) mod p] at every cell.
    row = bg["word_int"]
    p = bg["p"]
    s = bg["s"]
    cur = row
    for t in range(bg["L"]):
        for i in range(p):
            bit_cur = (cur >> i) & 1
            bit_phase = (row >> ((i - s * t) % p)) & 1
            assert bit_cur == bit_phase, (t, i)
        cur = core.ring_step(cur, 110, p)
    assert cur == row


def test_elementary_discovery_matches_round11():
    results = _results()
    bg = core.select_background(110, 14)
    disc = core.discover_elementary_species(110, bg, run_all.PRIMARY_CAPS)
    primary = results["primary_rule110"]
    assert disc["stats"] == primary["discovery_stats"]
    assert disc["stats"]["molecules"] == 6
    assert disc["stats"]["interfaces"] == 13
    # Witness interfaces exist: sharp Q=8 q=4 e=-2 and sharp Q=6 q=3 e=2.
    iface_keys = {
        (int(sp["charge"]), int(sp["q"]), int(sp["e"]), int(sp["width"]))
        for sp in disc["interfaces"]
    }
    assert (8, 4, -2, 0) in iface_keys
    assert (6, 3, 2, 0) in iface_keys
    # Every discovered molecule is rigid/non-empty and every result species has alignments.
    for sp in disc["molecules"]:
        assert sp["kind"] == "molecule"
        assert sp["charge"] == 0
        assert all(len(sh) > 0 for sh in sp["shape_cycle"])
    for sp in primary["species"]:
        assert len(sp["alignments"]) > 0, sp["species_id"]
    # Mapping table exactness for elementary molecules.
    mapping = {row["our_species_id"]: row for row in results["comparison_round11"]["mapping_table"]}
    elementary_mols = [
        sp for sp in primary["species"] if sp["kind"] == "molecule" and sp["origin"] == "seed"
    ]
    assert len(elementary_mols) == 6
    mapped = {mapping[sp["species_id"]]["round11_species_id"] for sp in elementary_mols}
    assert mapped == {f"R110-S0{i}" for i in range(3, 9)}


def test_ring1120_witness_independent():
    results = _results()
    witness = results["domain_interface_witness_ring1120"]
    bg = core.select_background(110, 14)
    p = bg["p"]
    s = bg["s"]
    pi = bg["phase_ints"]
    N = 1120

    def pbit(phase, i):
        return (pi[phase % p] >> (i % p)) & 1

    x = 0
    for i in range(N):
        bit = pbit(8, i) if 281 <= i < 302 else pbit(0, i)
        if bit:
            x |= 1 << i
    rows = [x]
    for _ in range(420):
        x = core.ring_step(x, 110, N)
        rows.append(x)
    expected = {0: 11, 84: 67, 168: 123, 252: 179, 336: 235, 420: 291}
    l_positions = []
    r_positions = []
    failures = 0
    for t in range(421):
        At = (s * t) % p
        row = rows[t]
        bad = [i for i in range(N) if ((row >> i) & 1) != pbit(At, i)]
        if t in expected:
            assert len(bad) == expected[t], (t, len(bad))
        l = min(bad)
        r = max(bad) + 1
        l_positions.append(l)
        r_positions.append(r)
        if not all(((row >> i) & 1) == pbit((At + 8) % p, i) for i in range(l, r)):
            failures += 1
    assert failures == 0
    assert set(l_positions[t + 4] - l_positions[t] for t in range(421 - 4)) == {-2}
    assert set(r_positions[t + 3] - r_positions[t] for t in range(421 - 3)) == {2}
    assert (8 + 6) % 14 == 0
    assert witness["defect_counts_match"] is True
    assert witness["piecewise_formula_failures"] == 0
    assert witness["charge_sum_mod_p"] == 0
    assert witness["left_cut_kinematics_q4_deltas"] == [-2]
    assert witness["right_cut_kinematics_q3_deltas"] == [2]
    # The two interface species used in the witness are in the discovered vocabulary.
    assert witness["left_interface_species"]["charge"] == 8
    assert witness["left_interface_species"]["q"] == 4
    assert witness["left_interface_species"]["e"] == -2
    assert witness["right_interface_species"]["charge"] == 6
    assert witness["right_interface_species"]["q"] == 3
    assert witness["right_interface_species"]["e"] == 2
    # Interface composition layout: Q=8 then Q=6 composes to total charge 0.
    primary = results["primary_rule110"]
    species = {sp["species_id"]: sp for sp in primary["species"]}
    left = species[witness["left_interface_species"]["species_id"]]
    right = species[witness["right_interface_species"]["species_id"]]
    line = core.LineBackground(110, bg, run_all.PRIMARY_CAPS["product_n"], run_all.PRIMARY_CAPS["product_center"])
    tokens = [
        {
            "kind": "interface",
            "species": left,
            "u": left["alignments"][0][0],
            "a": left["alignments"][0][1],
        },
        {
            "kind": "interface",
            "species": right,
            "u": right["alignments"][0][0],
            "a": right["alignments"][0][1],
        },
    ]
    layout = closure.build_token_layout(line, tokens, run_all.PRIMARY_CAPS["product_min_gap"], run_all.PRIMARY_CAPS["product_margin"])
    assert layout["row"] is not None
    assert layout["total_charge"] == 0
    assert layout["phases"] == [0, 8, 0]
    assert len(layout["cuts"]) == 2


def test_closure_rule110_results():
    results = _results()
    primary = results["primary_rule110"]
    rounds = primary["rounds"]
    assert len(rounds) == 3
    assert [r["experiments_run"] for r in rounds] == [266, 591, 900]
    assert [r["proposals_total_before_cap"] for r in rounds] == [266, 591, 1047]
    assert [r["cap_truncated"] for r in rounds] == [False, False, True]
    assert [r["new_species_count"] for r in rounds] == [13, 11, 1]
    assert rounds[0]["outcome_class_counts"] == {
        "annihilation": 2,
        "composite_bound": 2,
        "domain_interface": 112,
        "emergent_known": 62,
        "unresolved": 88,
    }
    assert rounds[1]["outcome_class_counts"]["unresolved"] == 179
    assert rounds[2]["outcome_class_counts"]["unresolved"] == 232
    assert len(primary["species"]) == 44
    summary = primary["final_registry_summary"]
    assert summary["molecules"] == 11
    assert summary["interfaces"] == 33
    assert summary["elementary"] == 19
    assert summary["composite"] == 25
    # Provenance present for every composite species.
    for sp in primary["species"]:
        if sp["origin"] != "seed":
            assert "producer_experiment" in sp["provenance"], sp["species_id"]
    classification = primary["classification"]
    assert classification["closure_status"] == "capped_open"
    assert classification["primary_class_finite_round_observed"] == "combinatorial_chemistry_within_caps"
    flags = classification["finite_round_observed_flags"]
    assert flags["finite_closure_strong"] is False
    assert flags["weak_fixed_point"] is False
    assert flags["growing_species_repeated_rounds"] is True
    assert flags["breakdown_present_final_round"] is True
    assert flags["breakdown_dominant_final_round"] is False
    assert flags["self_constructing_witness_found"] is True
    assert flags["product_cap_truncated_final_round"] is True
    assert flags["species_cap_reached"] is False
    grammar = classification["grammar_vs_molecule_count"]
    assert grammar["elementary_species_count"] == 19
    assert grammar["composite_species_count"] == 25
    assert grammar["species_total"] == 44
    assert grammar["generating_grammar_size"] == 150
    # Conservation dimensions and zero charge failures.
    assert [r["conservation"]["nullity_over_Q"] for r in rounds] == [1, 0, 1]
    assert [r["conservation"]["nullity_over_GF2"] for r in rounds] == [2, 1, 2]
    assert [r["conservation"]["charge_conservation_failures"] for r in rounds] == [0, 0, 0]
    # Round-11 N03 composite match exact shapes.
    mapping = {row["our_species_id"]: row for row in results["comparison_round11"]["mapping_table"]}
    composite = results["comparison_round11"]["composite_bound_mapping_witness"]
    assert composite is not None
    out_id = composite["outgoing_ids"][0]
    assert mapping[out_id]["round11_species_id"] == "R110-N03"
    r11 = json.loads((ROOT / run_all.ROUND11_RESULTS).read_text(encoding="utf-8"))
    n03 = next(
        sp for sp in r11["rule110"]["collision_table"]["emergent_species"]
        if sp["species_id"] == "R110-N03"
    )
    our_sp = next(sp for sp in primary["species"] if sp["species_id"] == out_id)
    assert _canonical_cycle(our_sp["shape_cycle"]) == _canonical_cycle(n03["shapes"])
    # Domain-interface verdict-change witness maps to Round-11 S05+S03.
    verdict = results["comparison_round11"]["domain_interface_verdict_change_witness"]
    assert verdict is not None
    incoming_r11 = {mapping[i]["round11_species_id"] for i in verdict["incoming_ids"]}
    assert incoming_r11 == {"R110-S05", "R110-S03"}
    assert verdict["outcome_class"] == "domain_interface"
    assert len(verdict["outgoing_ids"]) == 3
    for oid in verdict["outgoing_ids"]:
        assert mapping[oid]["kind"] == "interface"
        assert mapping[oid]["round11_species_id"] is None


def test_conservation_linear_algebra():
    assert closure.rational_rank([[1, 1, 0], [0, 1, 1]], 3) == 2
    assert closure.rational_rank([[1, 0, -1], [2, 0, -2]], 3) == 1
    assert closure.rational_rank([[0, 0, 0]], 3) == 0
    assert closure.modular_rank([[1, 1, 0], [0, 1, 1]], 3, 2) == 2
    # A matrix with GF(2) rank drop: [[1,1,0],[1,1,0]] rank 1 over Q and GF(2).
    assert closure.rational_rank([[1, 1], [1, 1]], 2) == 1
    assert closure.modular_rank([[1, 1], [1, 1]], 2, 2) == 1
    results = _results()
    primary = results["primary_rule110"]
    for r in primary["rounds"]:
        c = r["conservation"]
        assert c["nullity_over_Q"] == c["species_columns"] - c["rank_over_Q"]
        assert c["nullity_over_GF2"] == c["species_columns"] - c["rank_over_GF2"]
        assert c["charge_checks"] == c["resolved_rows"]
        assert c["charge_conservation_failures"] == 0


def test_three_body_and_self_constructing():
    results = _results()
    primary = results["primary_rule110"]
    audit = primary["three_body_audit"]
    assert audit["three_body_experiments"] == 60
    assert audit["three_body_resolved"] == 31
    assert audit["three_body_novel_witness_count"] == 4
    witness_ids = {
        w["experiment_id"] for w in audit["three_body_novel_witnesses"]
    }
    assert len(witness_ids) >= 1
    assert any(
        "R110-M-99789fd17b08" in w["novel_out_ids"]
        for w in audit["three_body_novel_witnesses"]
    )
    self_w = primary["self_constructing_witnesses"]
    assert len(self_w) == 4
    unique_signatures = set()
    for item in self_w:
        w = item["witness"]
        assert w["kind"] == "species_multiplied"
        for sid in w["species_ids"]:
            assert w["outgoing_counts"][sid] > w["incoming_counts"].get(sid, 0)
        unique_signatures.add(json.dumps(w, sort_keys=True))
    assert len(unique_signatures) == 2
    # Scope wording: finite-round observations, not agency/biology.
    assert "not biological" in (LANE / "notes.md").read_text(encoding="utf-8")


def test_mapping_and_round11_hash():
    results = _results()
    cmp = results["comparison_round11"]
    r11_path = ROOT / run_all.ROUND11_RESULTS
    assert cmp["round11_results_sha256"] == hashlib.sha256(r11_path.read_bytes()).hexdigest()
    mapping = cmp["mapping_table"]
    assert len(mapping) == len(results["primary_rule110"]["species"]) == 44
    assert set(cmp["round11_ids_mapped"]) == {
        "R110-S03", "R110-S04", "R110-S05", "R110-S06",
        "R110-S07", "R110-S08", "R110-N03",
    }
    assert set(cmp["round11_ids_unmapped"]) == {
        "R110-S01", "R110-S02", "R110-N01", "R110-N02",
    }
    # Every interface row has no Round-11 ID.
    for row in mapping:
        if row["kind"] == "interface":
            assert row["round11_species_id"] is None
    r11 = json.loads(r11_path.read_text(encoding="utf-8"))
    assert cmp["outcome_comparison"]["round11_rule110_collision_entries"] == r11["summary"]["rule110_collision_entries"]
    assert cmp["outcome_comparison"]["round11_rule110_outcome_counts"] == r11["summary"]["rule110_outcome_counts"]


def test_panel_classifications():
    results = _results()
    panel = {int(p["rule"]): p for p in results["panel"]}
    assert set(panel) == {110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204}
    for rule in (30, 45, 22, 90, 0, 255, 8):
        assert panel[rule]["elementary_species"] == 0
        assert panel[rule]["classification"]["closure_status"] == "vacuous"
        assert panel[rule]["classification"]["primary_class_finite_round_observed"] == "vacuous"
    assert panel[54]["final_species"] == 11
    assert panel[54]["classification"]["closure_status"] == "weak_fixed_point"
    assert panel[54]["classification"]["primary_class_finite_round_observed"] == "weak_fixed_point_with_unresolved"
    assert panel[54]["rounds"][1]["outcome_class_counts"]["unresolved"] == 17
    assert panel[54]["rounds"][1]["new_species_count"] == 0
    for rule, expected_species in ((184, 61), (170, 16), (204, 16)):
        assert panel[rule]["final_species"] == expected_species
        assert panel[rule]["classification"]["closure_status"] == "no_approaching_products_within_caps"
        assert panel[rule]["classification"]["primary_class_finite_round_observed"] == "ballistic_no_approaching_products_within_caps"
    assert panel[110]["final_species"] == 44
    assert panel[110]["classification"]["primary_class_finite_round_observed"] == "combinatorial_chemistry_within_caps"


def test_aliasing_and_controls():
    results = _results()
    checks = results["aliasing_and_negative_checks"]
    alias = {a["rule"]: a for a in checks["background_choice_aliasing"]}
    assert set(alias) == {184, 54, 110}
    for item in alias.values():
        assert item["vocabulary_changed"] is True
        assert item["alternative_background"]["found"] is True
    assert alias[184]["alternative_background"]["molecules"] == 16
    assert alias[184]["alternative_background"]["interfaces"] == 4
    assert alias[54]["alternative_background"]["molecules"] == 0
    assert alias[110]["alternative_background"]["molecules"] == 7
    assert alias[110]["alternative_background"]["interfaces"] == 1
    gauge = checks["translation_phase_gauge_alignment_checks"]
    assert gauge["checks"] == 4
    assert gauge["failures"] == 0
    assert checks["reflection_rule110_to_rule124"] == 124
    assert checks["reflection_is_symmetry_of_rule110"] is False
    assert set(checks["negative_control_vacuous_rules"]) == {30, 45, 22, 90, 0, 255, 8}
