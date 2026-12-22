"""Tests for Round-8 lane B3: block CA, q-ary transfer, separation, no-go."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7b_hardness import ca_core as ca
from experiments.round7b_hardness import circuits as cc
from experiments.round7b_hardness import compressed_word as cw
from experiments.round7b_hardness import slp as slp_mod
from experiments.round7b_hardness import tiling as tl
from experiments.round8_nonlinear_hardness import block_ca as bc
from experiments.round8_nonlinear_hardness import checks as c
from experiments.round8_nonlinear_hardness import reductions as rd
from experiments.round8_nonlinear_hardness import run_all
from experiments.round8_nonlinear_hardness import theorems as th

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_nonlinear_hardness"


def _load_results():
    return json.loads((LANE / "data/results.json").read_text())


def test_committed_results_and_manifest_reproduce_exactly():
    committed = _load_results()
    recomputed = json.loads(json.dumps(run_all.collect()))
    assert recomputed == committed
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round8_nonlinear_hardness.run_all"
    assert manifest["results_file"] == "results.json"
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()
    assert manifest["results_bytes"] == results_path.stat().st_size
    checks = committed["checks"]
    assert checks["total_checks"] == 371009
    assert checks["total_failures"] == 0
    expected = {
        "model_separation": 149,
        "block_encoding": 19602,
        "no_go": 350986,
        "reductions": 202,
        "block_seed_padding": 50,
        "rule30_facts": 20,
    }
    for name, count in expected.items():
        battery = checks["batteries"][name]
        assert battery["checks"] == count
        assert battery["failures"] == 0


def test_no_floats_or_nonfinite_values_in_committed_results():
    def walk(value):
        if isinstance(value, dict):
            for v in value.values():
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
        else:
            assert not isinstance(value, float), value

    walk(_load_results())


def test_theorems_models_hypotheses_and_open_questions():
    data = _load_results()["theorems"]
    ids = {t["id"]: t for t in data["theorems"]}
    assert set(ids) == {
        "B3-T1-block-encoding",
        "B3-T2-no-direct-block-simulation",
        "B3-T3-rule-model-separation",
        "B3-T4-block-CA-hardness-transfer",
        "B3-T5-tiling-compressed-word-transfer",
        "B3-T6-rule30-status",
    }
    assert ids["B3-T1-block-encoding"]["status"] == "proved"
    assert ids["B3-T2-no-direct-block-simulation"]["status"] == "proved"
    assert ids["B3-T3-rule-model-separation"]["status"] == "proved"
    assert "H-UTM" in ids["B3-T4-block-CA-hardness-transfer"]["status"]
    assert "Rule-30 hardness open" in ids["B3-T6-rule30-status"]["status"]
    hyp_ids = {h["id"] for h in data["hypotheses"]}
    assert hyp_ids == {"H-UTM", "H-symbolwise-block-code", "H-CM-PSPACE"}
    open_ids = {q["id"] for q in data["open_questions"]}
    assert open_ids == {
        "B3-O1-rule30",
        "B3-O2-block-to-single-bit-gadget",
        "B3-O3-class-separation",
    }
    assert len(data["axes_table"]) == 4


def test_claims_tsv_schema_and_key_claims():
    path = LANE / "claims.tsv"
    lines = path.read_text().splitlines()
    assert len(lines) == 12
    for line in lines:
        assert line.count("\t") == 8, line[:80]
    rows = list(csv.DictReader(path.open(), delimiter="\t"))
    assert len(rows) == 11
    by_id = {row["id"]: row for row in rows}
    assert by_id["B3-01"]["status"] == "proved"
    assert by_id["B3-03"]["status"] == "proved"
    assert "H-UTM" in by_id["B3-06"]["status"]
    assert "open" in by_id["B3-09"]["status"].lower()
    assert "open" in by_id["B3-11"]["status"].lower()
    assert "no Rule-30 impossibility" in by_id["B3-09"]["claim"] or "No Rule-30" in by_id["B3-09"]["claim"]


def test_model_separation_counts_and_bounds():
    res = _load_results()["checks"]["batteries"]["model_separation"]
    assert res["failures"] == 0
    assert res["binary_rule_count"] == 256
    rows = {int(r["q"]): r for r in res["size_transfer_rows"]}
    assert set(rows) == {2, 3, 4, 5, 6, 7, 8, 14, 30, 64, 66}
    assert rows[2]["block_width"] == 1
    assert rows[3]["block_width"] == 2
    assert rows[5]["block_width"] == 3
    assert rows[66]["block_width"] == 7
    assert rows[3]["qary_rule_count"] == 3 ** 27
    assert rows[4]["block_rule_count"] == 2 ** 128
    assert all(r["block_bits_le_8_b_q3"] for r in rows.values())
    assert all(r["qary_bits_le_block_bits"] for r in rows.values())
    counts = {int(r["block_width"]): r["rule_count"] for r in res["block_rule_count_rows"]}
    assert counts == {1: 256, 2: 2 ** 128, 3: 2 ** 1536}
    bounds = {int(r["q"]): r for r in res["direct_bound_rows"]}
    assert bounds[3]["direct_simulation_upper_bound"] == 3 ** 12 == 531441
    assert bounds[4]["direct_simulation_upper_bound"] == 4 ** 16 == 4294967296
    assert bounds[3]["total_rules"] == 3 ** 27
    assert bounds[4]["total_rules"] == 4 ** 64
    assert all(r["bound_strictly_smaller"] for r in bounds.values())
    assert all(r["exponent_gap_q3_minus_4q"] > 0 for r in bounds.values())
    anf = {int(r["rule"]): r for r in res["anf_rows"]}
    assert anf[0]["anf_degree"] == 0
    assert anf[30]["anf_degree"] == 2 and anf[30]["nonlinear"]
    assert anf[90]["anf_degree"] == 1 and not anf[90]["nonlinear"]
    assert anf[110]["anf_degree"] == 3 and anf[110]["nonlinear"]
    assert anf[150]["anf_degree"] == 1
    assert anf[255]["anf_degree"] == 0


def test_block_encoding_direct_spot_checks_and_counts():
    res = _load_results()["checks"]["batteries"]["block_encoding"]
    assert res["failures"] == 0
    rows = res["rows"]
    by_case = {}
    for row in rows:
        if row["case"] == "trajectory_equality":
            by_case["trajectory"] = {int(x["q"]): x for x in row["by_q"]}
    traj = by_case["trajectory"]
    assert traj[2]["checks"] == 10752
    assert traj[3]["checks"] == 312
    assert traj[4]["checks"] == 1008
    assert traj[5]["checks"] == 240
    assert traj[8]["checks"] == 864

    # Direct spot checks: q=4 bitwise Rule 30 block lift commutes on a ring.
    rule = lambda l, c, r: (
        ca.binary_rule_output(30, l & 1, c & 1, r & 1) & 1
    ) | (ca.binary_rule_output(30, (l >> 1) & 1, (c >> 1) & 1, (r >> 1) & 1) << 1)
    row = (0, 3, 2, 1, 3)
    for steps in (0, 1, 2, 3):
        qary_out = ca.simulate_qary_ring(row, 4, rule, steps)
        block_rule = bc.qary_to_block_rule_fn(4, 2, rule)
        block_out = bc.simulate_block_ring(row, 2, block_rule, steps)
        assert qary_out == block_out
        assert bc.decode_bits_to_blocks(bc.encode_blocks_to_bits(block_out, 2), 2) == block_out
    # q=2^b reverse exactness.
    table = bc.qary_to_block_table(4, 2, rule)
    assert bc.block_to_qary_table(2, table) == table
    assert len(table) == 4 ** 3 == 64


def test_no_go_counts_and_direct_witnesses():
    res = _load_results()["checks"]["batteries"]["no_go"]
    assert res["failures"] == 0
    by_case = {(r["case"], r.get("q")): r for r in res["rows"]}
    assert by_case[("q2_positive_boundary", None)]["checks"] == 2048
    assert by_case[("exhaustive_no_go", 3)]["pairs_checked"] == 6144
    assert by_case[("exhaustive_no_go", 3)]["failure_witnesses"] == 6144
    assert by_case[("exhaustive_no_go", 4)]["pairs_checked"] == 6144
    assert by_case[("exhaustive_no_go", 4)]["failure_witnesses"] == 6144
    assert by_case[("exhaustive_no_go", 3)]["injective_encodings"] == 24
    assert by_case[("exhaustive_no_go", 4)]["injective_encodings"] == 24
    assert by_case[("width3_sample_no_go", 5)]["pairs_checked"] == 768
    assert by_case[("width3_sample_no_go", 8)]["pairs_checked"] == 512
    wit = {int(r["q"]): r for r in res["nonlinear_witness_rows"]}
    assert wit[3]["nonlinear"] and wit[3]["max_anf_degree"] >= 2
    assert wit[4]["nonlinear"] and wit[4]["max_anf_degree"] == 2
    fixed = {int(r["q"]): r for r in res["fixed_witness_rows"]}
    assert fixed[3]["nonlinear"] and fixed[3]["binary_rules_failed"] == 256
    assert fixed[4]["nonlinear"] and fixed[4]["binary_rules_failed"] == 256
    assert fixed[3]["expected_blocks"] == [0, 1]
    assert fixed[4]["expected_blocks"] == [0, 1]

    # Direct witness: identity q=4 code, binary Rule 30, left pair (0,1).
    phi = (0, 1, 2, 3)
    witness = bc.no_go_witness_for_encoding(4, 2, 30, phi)
    assert witness["left_pair"] == [0, 1]
    assert witness["binary_outputs_equal"]
    assert witness["expected_blocks_differ"]
    assert witness["commutation_fails"]
    out0 = bc.center_block_after_binary_step((0, 0, 0), phi, 2, 30)
    out1 = bc.center_block_after_binary_step((1, 0, 0), phi, 2, 30)
    assert out0 == out1
    # Positive q=2 L=1 boundary: output equals the elementary rule.
    for g in (30, 90, 110, 150):
        for l in range(2):
            for c in range(2):
                for r in range(2):
                    assert bc.center_block_after_binary_step((l, c, r), (0, 1), 1, g) == ca.binary_rule_output(g, l, c, r)


def test_reduction_battery_circuits_tiling_and_words():
    res = _load_results()["checks"]["batteries"]["reductions"]
    assert res["failures"] == 0
    assert res["circuit_instances_checked"] == 22
    assert res["compressed_word_instances_checked"] == 18
    circuits = {r["name"]: r for r in res["circuits"]}
    assert set(circuits) == {"not1", "and2", "nand2", "fanout2", "three2"}
    assert circuits["not1"]["block_width"] == 4
    assert circuits["and2"]["block_width"] == 5
    assert circuits["fanout2"]["block_width"] == 6
    assert circuits["three2"]["block_width"] == 7
    assert circuits["not1"]["all_match_count"] == 2
    assert circuits["and2"]["all_match_count"] == 4
    assert circuits["three2"]["all_match_count"] == 8
    for name in ("not1", "and2", "nand2"):
        assert circuits[name]["local_rule_nonlinear"] is True
        assert circuits[name]["local_rule_max_anf_degree"] >= 2
    assert {r["dfa"] for r in res["dfa_rule_nonlinearity"]} == {"parity", "contains_11"}
    assert all(r["nonlinear"] for r in res["dfa_rule_nonlinearity"])

    nand = cc.circuit_from_spec(2, [("NAND", 0, 1)])
    for inputs in ((0, 0), (0, 1), (1, 0), (1, 1)):
        out = rd.cvp_to_block_ca(nand, inputs)
        assert out["all_match"]
        assert out["output_bit"] == (1 - (inputs[0] & inputs[1]))
        tiling = rd.block_wang_tiling_for_cvp(nand, inputs)
        assert tiling["all_match"] and tiling["valid"]
        assert tiling["grid_height"] == 5 and tiling["grid_width"] == 3
    assert len(res["wang_instances"]) == 4

    # Direct compressed-word spot check.
    dfa = rd.small_dfas()[0][1]  # parity
    builder = slp_mod.SLPBuilder()
    builder.set_word([1, 0, 1, 1])
    out = rd.compressed_word_to_block_ca(dfa, builder)
    assert out["all_match"]
    assert out["q_ca"] == 6 and out["block_width"] == 3
    assert out["encoded_bit_slp_matches"]
    assert out["target_binary_slp_length"] == 3 * out["target_length"]
    assert out["final_state"] == cw.slp_eval_dfa(builder, dfa)


def test_block_seed_padding_exponential_width():
    res = _load_results()["checks"]["batteries"]["block_seed_padding"]
    assert res["failures"] == 0
    assert res["q"] == 14 and res["block_width"] == 4
    assert res["width_blocks"] == 1 << 30
    assert res["width_bits"] == 1 << 32
    assert res["block_slp_nodes"] == 64
    assert res["binary_slp_nodes"] == 70
    rows = {int(r["block_pos"]): r for r in res["point_rows"]}
    assert rows[0]["block_symbol"] == 1
    assert rows[1]["block_symbol"] == 2
    assert rows[2]["block_symbol"] == 3
    assert rows[1 << 29]["block_symbol"] == 0
    assert rows[(1 << 30) - 1]["block_symbol"] == 0

    # Direct builder check at a huge width without expansion.
    source = slp_mod.slp_seed_padding([1, 2, 3], 0, 1 << 20)
    bits = rd.recode_block_slp_to_bits(source, 4)
    assert slp_mod.slp_length(source) == 1 << 20
    assert slp_mod.slp_length(bits) == 4 * (1 << 20)
    assert slp_mod.slp_point_query(source, 1 << 19)[0] == 0
    assert slp_mod.slp_point_query(bits, (1 << 20) * 4 - 1)[0] == 0
    # Block 0 = code 1 (bits 1000), block 1 = code 2 (bits 0100), block 2 = code 3 (bits 1100).
    assert slp_mod.slp_point_query(bits, 1 * 4 + 0)[0] == 0
    assert slp_mod.slp_point_query(bits, 1 * 4 + 1)[0] == 1
    assert slp_mod.slp_point_query(bits, 2 * 4 + 0)[0] == 1
    assert slp_mod.slp_point_query(bits, 2 * 4 + 1)[0] == 1


def test_rule30_bounded_facts_and_open_status():
    res = _load_results()["checks"]["batteries"]["rule30_facts"]
    assert res["failures"] == 0
    assert res["left_permutive"] is True
    assert res["right_permutive"] is False
    assert "no Rule-30 hardness reduction" in res["note"]
    counts = [(r["N"], r["distinct_images"]) for r in res["finite_rings"]]
    assert counts == [(1, 1), (2, 3), (3, 5), (4, 11), (5, 26), (6, 52)]
    assert all(not r["injective"] for r in res["finite_rings"])
    # Truth-table identity.
    for l in range(2):
        for c in range(2):
            for r in range(2):
                assert ca.binary_rule_output(30, l, c, r) == (l ^ (c | r))


def test_lane_artifacts_exist():
    """Lane-owned files only; tests do not write outside the lane tree."""
    lane_files = {p.name for p in LANE.iterdir()}
    for required in (
        "notes.md",
        "claims.tsv",
        "block_ca.py",
        "reductions.py",
        "theorems.py",
        "checks.py",
        "run_all.py",
        "manifest.json",
        "data",
    ):
        assert required in lane_files
    assert (ROOT / "tests/test_round8_nonlinear_hardness.py").exists()
