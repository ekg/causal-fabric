"""Tests for Round-7B lane 7: hardness of SLP-compressed CA prediction."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7b_hardness import ca_core as ca
from experiments.round7b_hardness import checks as c
from experiments.round7b_hardness import circuits as cc
from experiments.round7b_hardness import compressed_word as cw
from experiments.round7b_hardness import periodic as per
from experiments.round7b_hardness import reductions as rd
from experiments.round7b_hardness import run_all
from experiments.round7b_hardness import slp as slp_mod
from experiments.round7b_hardness import succinct as su
from experiments.round7b_hardness import theorems as th
from experiments.round7b_hardness import tiling as tl

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7b_hardness"


def _load_results():
    return json.loads((LANE / "data/results.json").read_text())


def test_committed_results_and_manifest_reproduce_exactly():
    committed = _load_results()
    recomputed = json.loads(json.dumps(run_all.collect()))
    assert recomputed == committed
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round7b_hardness.run_all"
    assert manifest["results_file"] == "results.json"
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()
    assert manifest["results_bytes"] == results_path.stat().st_size
    checks = committed["checks"]
    assert checks["total_checks"] == 16941
    assert checks["total_failures"] == 0
    expected = {
        "slp_bounds": 324,
        "cone": 9072,
        "tm_ca": 7040,
        "cvp": 26,
        "succinct": 31,
        "tiling": 32,
        "compressed_word": 84,
        "periodic": 241,
        "rule110": 91,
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


def test_slp_bounds_and_seed_padding():
    res = _load_results()["checks"]["batteries"]["slp_bounds"]
    assert res["failures"] == 0
    doubling = {row["g"]: row for row in res["doubling_rows"]}
    assert doubling[1]["length"] == 1
    assert doubling[10]["length"] == 512 == 2 ** 9
    assert all(row["length"] == row["max_length_for_size"] for row in doubling.values())
    assert res["huge_seed_padding"] == {
        "width": 1 << 40,
        "seed_len": 6,
        "node_count": 82,
    }
    # Direct builder spot checks.
    builder = slp_mod.slp_seed_padding([1, 0, 1], 0, 16)
    expansion = slp_mod.slp_expand(builder)
    assert expansion == (1, 0, 1) + (0,) * 13
    assert slp_mod.minimal_period(expansion) == 16
    assert not slp_mod.is_pure_periodic(expansion)
    pure = slp_mod.slp_expand(slp_mod.slp_periodic([0, 1], 8))
    assert slp_mod.is_pure_periodic(pure)
    assert slp_mod.minimal_period(pure) == 2


def test_cone_battery_exact_formulas_and_reference():
    res = _load_results()["checks"]["batteries"]["cone"]
    assert res["failures"] == 0
    assert res["all_rules_tested"] == 256
    assert res["selected_rules"] == [0, 30, 90, 102, 110, 150, 170, 204, 255]
    assert res["reference_checks"] == 180
    assert res["cone_eval_formula"] == "0 if T=0; N*T if 2T+1>=N; T^2 otherwise"
    # Direct spot check of cone values/counters.
    row = (1, 0, 1, 1, 0, 1, 0)
    for rule in res["selected_rules"]:
        for steps in (0, 1, 2, 3):
            value = ca.predict_binary_cone(
                lambda pos: (row[pos], 1), len(row), rule, 2, steps
            )
            assert value["value"] == ca.simulate_binary_ring(row, rule, steps)[2]
            expected_evals = (
                0 if steps == 0 else (len(row) * steps if 2 * steps + 1 >= len(row) else steps * steps)
            )
            assert value["rule_evaluations"] == expected_evals
    # Large periodic SLP row, cone without expansion.
    huge = slp_mod.slp_periodic([0, 1], 1 << 19)
    assert slp_mod.slp_length(huge) == 1 << 20
    result = ca.predict_binary_cone(
        lambda pos: slp_mod.slp_point_query(huge, pos)[0:2],
        slp_mod.slp_length(huge),
        110,
        500001,
        4,
    )
    assert result["initial_queries"] == 9
    assert result["rule_evaluations"] == 16


def test_periodic_collapse_and_cycle_jump():
    res = _load_results()["checks"]["batteries"]["periodic"]
    assert res["failures"] == 0
    assert res["equality_row_count"] == 144
    huge = res["huge_periodic_cone"]
    assert huge["N"] == 1 << 20
    assert huge["period"] == 2
    assert huge["T"] == 4
    assert huge["initial_queries"] == 9
    assert huge["rule_evaluations"] == 16
    # Cycle prediction at T=10^9+7 matches orbit formula.
    f = lambda l, c, h: ca.binary_rule_output(110, l, c, h)
    out = per.cycle_predict_periodic([0, 1], 2, f, 1, 10 ** 9 + 7)
    assert 1 <= out["period"] <= 4
    assert out["preperiod"] <= 2
    # Exact equality for a small periodic case.
    check = per.verify_periodic_reduction([0, 1], 5, 2, f, 3)
    assert check["matches"] is True


def test_tm_ca_and_cvp_reductions():
    tm_res = _load_results()["checks"]["batteries"]["tm_ca"]
    assert tm_res["failures"] == 0
    names = {entry["name"] for entry in tm_res["tms"]}
    assert names == {
        "toggle_halt",
        "move_write_101",
        "left_flip_halt",
        "scan_toggle_forever",
    }
    assert all(entry["trace_checks"] == 440 for entry in tm_res["tms"])
    cvp = _load_results()["checks"]["batteries"]["cvp"]
    assert cvp["failures"] == 0
    by_name = {row["name"]: row for row in cvp["circuits"]}
    assert by_name["not1"]["q_ca"] == 14
    assert by_name["nand2"]["q_ca"] == 30
    assert by_name["fanout2"]["q_ca"] == 64
    assert by_name["three2"]["q_ca"] == 66
    assert all(row["instances_checked"] == row["all_match_count"] for row in by_name.values())
    assert len(cvp["wang_instances"]) == 4
    assert all(row["valid"] and row["output_bit"] == row["expected"] for row in cvp["wang_instances"])
    # Direct NAND reduction spot check.
    nand = cc.circuit_from_spec(2, [("NAND", 0, 1)])
    red = rd.cvp_reduction(nand, (1, 1))
    assert red["expected"] == red["tm_output"] == red["ca_output"] == 0
    assert red["q_ca"] == 30 and red["tm_steps"] == 5


def test_tiling_unique_and_nondeterministic():
    res = _load_results()["checks"]["batteries"]["tiling"]
    assert res["failures"] == 0
    assert len(res["unique_rows"]) == 6
    assert all(row["solution_count"] == 1 for row in res["unique_rows"])
    assert {row["rule"] for row in res["unique_rows"]} == {30, 90, 110}
    witness = res["nondeterministic_witness"]
    assert witness["solution_count"] == 2
    assert witness["top_colors"] == [[0], [1]]
    # Direct tiling check.
    f = lambda l, c, h: ca.binary_rule_output(90, l, c, h)
    traj = [(0, 1, 1, 0)]
    for _ in range(2):
        traj.append(ca.simulate_binary_ring(traj[-1], 90, 1))
    grid = tl.tiling_from_ca_trajectory(traj, 2, f)
    assert tl.check_wang_grid(grid)
    assert tl.top_north_colors(grid) == traj[-1]
    sols = tl.brute_force_tilings(tl.rule_tile_set(2, f), traj[0], 4, 2, cap=8)
    assert len(sols) == 1 and tl.top_north_colors(sols[0]) == traj[-1]


def test_succinct_expansion_and_seed_padding():
    res = _load_results()["checks"]["batteries"]["succinct"]
    assert res["failures"] == 0
    instances = res["instances"]
    assert any(inst["m"] == 1 and inst["has_cvp_ca"] for inst in instances)
    assert any(inst["m"] == 2 and not inst["has_cvp_ca"] for inst in instances)
    assert all(inst["matches"] for inst in instances)
    rows = {row["width"]: row for row in res["seed_padding_rows"]}
    assert rows[1 << 30]["target_nodes"] == 82
    assert rows[1024]["description_bits"] == 47
    # Direct descriptor check.
    sc = su.build_descriptor_from_table(
        [("COPY", 0, 0), ("NAND", 0, 1)], n_inputs=1, address_bits=1
    )
    assert su.eval_succinct(sc, (0,)) == 1
    assert su.eval_succinct(sc, (1,)) == 0
    assert su.eval_succinct_direct(sc, (0,)) == 1
    assert su.eval_succinct_direct(sc, (1,)) == 0


def test_compressed_word_sweep_and_wrapper():
    res = _load_results()["checks"]["batteries"]["compressed_word"]
    assert res["failures"] == 0
    assert len(res["word_rows"]) == 12
    assert len(res["slp_rows"]) == 6
    assert all(row["matches"] for row in res["word_rows"])
    assert all(row["matches"] for row in res["slp_rows"])
    assert len(res["wrapper_rows"]) == 2
    parity = cw.DFA(
        n_states=2,
        alphabet_size=2,
        transition=((0, 1), (1, 0)),
        start_state=0,
        accepting=(False, True),
    )
    builder = slp_mod.SLPBuilder()
    builder.set_word([1, 0, 1, 1])
    assert cw.slp_eval_dfa(builder, parity) == 1
    red = rd.compressed_word_reduction(parity, builder)
    assert red["all_match"] and red["final_state"] == 1 and red["T"] == 4
    # Target SLP size is at most 2*g and preserves length.
    assert red["target_nodes"] <= 2 * builder.node_count
    assert red["target_length"] == builder.nodes[builder.root].length
    # Description encoder starts with marker bit 1 and preserves node count info.
    desc = cw.encode_slp_description(builder)
    assert desc[0] == 1
    assert cw.slp_description_stats(builder)["description_bits"] == len(desc)


def test_theorems_catalog_axes_and_claim_statuses():
    results = _load_results()
    theorems = results["theorems"]["theorems"]
    ids = {t["id"]: t for t in theorems}
    assert "T1-cone-and-upper-bounds" in ids
    assert "T5-binary-T-SLP-EXPTIME" in ids
    assert "C1-Rule110-binary-lift" in ids
    assert "C2-additive-binary-horizon" in ids
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    assert all(t["status"] in allowed for t in theorems)
    assert ids["C1-Rule110-binary-lift"]["status"] == "conjectural"
    assert ids["C2-additive-binary-horizon"]["status"] == "conjectural"
    assert "q-ary" in ids["T5-binary-T-SLP-EXPTIME"]["statement"]
    axes = results["theorems"]["axes_table"]
    assert len(axes) >= 7
    assert any("purely periodic" in row["row"] for row in axes)
    catalog = results["reduction_catalog"]
    catalog_ids = {entry["id"] for entry in catalog}
    assert {
        "R1-CVP-TM-CA",
        "R2-CVP-WANG",
        "R3-SUCCINCT-EXPTIME",
        "R4-COMPRESSED-WORD-P",
        "R5-COMPRESSED-MEMBERSHIP-WRAPPER",
        "R6-PERIODIC-COLLAPSE",
        "R7-BINARY-RULE110",
    } <= catalog_ids
    # Claim ledger sanity.
    rows = list(csv.reader((LANE / "claims.tsv").open(), delimiter="\t"))
    header, body = rows[0], rows[1:]
    assert header == [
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
    assert len(body) == 17
    assert all(len(row) == 9 for row in body)
    statuses = {row[2] for row in body}
    assert statuses <= allowed
    assert any(row[2] == "conjectural" for row in body)
    assert any(row[2] == "proved" for row in body)
