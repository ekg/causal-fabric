import csv
import hashlib
import json
from itertools import product
from pathlib import Path

from experiments.round9_renorm_bench import checks, core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments" / "round9_renorm_bench"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_rule_convention_and_block_step():
    assert core.rule_bit(90, 1, 0, 0) == 1
    assert core.rule_bit(90, 0, 0, 1) == 1
    assert core.rule_bit(90, 0, 0, 0) == 0
    assert core.rule_bit(90, 1, 0, 1) == 0
    # rule 90 on x=(0,1,0) with zero boundaries -> (1,0,1)
    assert core.step_state(90, 3, 0b010, (0, 0)) == 0b101
    # rule 170 has f(l,c,h)=h, so x'_0=x1, x'_1=x2, x'_2=u_R
    assert core.step_state(170, 3, 0b010, (1, 0)) == 0b001
    ports = core.observation_ports(3, 0b101, "current_edges")
    assert ports == ((1,), (1,))
    assert core.observation_ports(1, 1, "edges_bundled") == ((1,),)
    assert core.observation_ports(3, 0b101, "edges_bundled") == ((1, 1),)


def test_affine_classification_exact():
    rules = core.affine_rules()
    assert len(rules) == 16
    assert {r for r, _abc, _e in rules} == {
        0,
        15,
        51,
        60,
        85,
        90,
        102,
        105,
        150,
        153,
        165,
        170,
        195,
        204,
        240,
        255,
    }


def test_affine_rank_formula_small():
    for rule, (a, b, c), _e in core.affine_rules():
        for w in range(1, 6):
            for T in range(0, 4):
                got = core.horizon_state_count(
                    rule, w, core.U_FULL4, "current_edges", T
                )
                predicted = core.affine_formula_states(rule, w, T)
                assert got == predicted, (rule, w, T, got, predicted)
                assert predicted == 1 << core.formula_rank(a, b, c, w, T)


def test_affine_alphabet_independence():
    for rule, _abc, _e in core.affine_rules():
        for w in (1, 2, 3):
            for T in (0, 1, 2):
                q_full = core.horizon_state_count(
                    rule, w, core.U_FULL4, "current_edges", T
                )
                for alphabet in (core.U_SYMMETRIC2, core.U_ZERO1):
                    assert (
                        core.horizon_state_count(
                            rule, w, alphabet, "current_edges", T
                        )
                        == q_full
                    )


def test_refinement_matches_direct_signature():
    configs = (
        (128, 3),
        (170, 3),
        (90, 3),
        (0, 2),
        (184, 3),
    )
    for rule, w in configs:
        for obs in core.OBS_CONVENTIONS:
            for T in (0, 1):
                sig_classes, sig_q = core.direct_signature_partition(
                    rule, w, core.U_FULL4, obs, T
                )
                ref_classes = core.horizon_classes(
                    rule, w, core.U_FULL4, obs, T
                )
                assert sig_q == len(set(ref_classes))
                assert checks.partition_blocks(sig_classes) == checks.partition_blocks(
                    ref_classes
                ), (rule, w, obs, T)


def test_quotient_idempotence_and_replay():
    configs = (
        (128, 3, "current_edges"),
        (90, 4, "current_edges"),
        (170, 3, "post_edges"),
        (110, 3, "left_edge"),
        (184, 3, "full_state"),
    )
    words = list(product(range(4), repeat=2))
    for rule, w, obs in configs:
        qt = core.quotient_transducer(rule, w, core.U_FULL4, obs)
        assert qt["transition_well_defined"]
        assert qt["output_well_defined"]
        rem = core.minimize_raw_automaton(
            qt["q"],
            qt["trans"],
            outputs=qt["outputs"],
            mealy_outputs=qt["mealy_outputs"],
            initial_observed=(obs != "post_edges"),
        )
        assert rem["stabilized"]
        assert rem["class_count"] == qt["q"]
        assert len(set(rem["classes"])) == qt["q"]

        trans = core.transition_table(rule, w, core.U_FULL4)
        underlying = "current_edges" if obs == "post_edges" else obs
        out_syms = [
            core.observation_symbol(w, s, underlying) for s in range(1 << w)
        ]
        initial_observed = obs != "post_edges"
        for state in range(1 << w):
            for word in words:
                cur = state
                qcur = qt["classes"][state]
                raw = []
                qtrace = []
                if initial_observed:
                    raw.append(out_syms[cur])
                    qtrace.append(qt["outputs"][qcur])
                for b in word:
                    cur = trans[cur][b]
                    raw.append(out_syms[cur])
                    if initial_observed:
                        qcur = qt["trans"][qcur][b]
                        qtrace.append(qt["outputs"][qcur])
                    else:
                        qtrace.append(qt["mealy_outputs"][qcur][b])
                        qcur = qt["trans"][qcur][b]
                assert tuple(raw) == tuple(qtrace)


def test_quotient_bound_small():
    for rule in range(256):
        for w in (1, 2):
            for T in (0, 1):
                qh = core.horizon_state_count(
                    rule, w, core.U_FULL4, "current_edges", T
                )
                _classes, qs, stabilized = core.stabilized_classes(
                    rule, w, core.U_FULL4, "current_edges"
                )
                assert stabilized
                assert 1 <= qh <= qs <= (1 << w)


def test_non_affine_formula_failure_witnesses():
    assert core.linear_part_formula_states(128, 3, 1) == 4
    assert (
        core.horizon_state_count(128, 3, core.U_FULL4, "current_edges", 1)
        == 7
    )
    assert core.linear_part_formula_states(4, 3, 1) == 4
    assert (
        core.horizon_state_count(4, 3, core.U_FULL4, "current_edges", 1) == 7
    )
    assert core.linear_part_formula_states(1, 3, 1) == 8
    assert (
        core.horizon_state_count(1, 3, core.U_FULL4, "current_edges", 1) == 7
    )


def test_alternate_output_convention_breaks_formula():
    assert core.affine_formula_states(170, 3, 1) == 8
    assert core.horizon_state_count(170, 3, core.U_FULL4, "current_edges", 1) == 8
    assert core.horizon_state_count(170, 3, core.U_FULL4, "edges_bundled", 1) == 8
    assert core.horizon_state_count(170, 3, core.U_FULL4, "left_edge", 1) == 4
    assert core.horizon_state_count(170, 3, core.U_FULL4, "right_edge", 1) == 2
    assert core.horizon_state_count(170, 3, core.U_FULL4, "edge_xor", 1) == 4
    assert core.horizon_state_count(170, 3, core.U_FULL4, "post_edges", 1) == 2

    assert core.affine_formula_states(90, 3, 0) == 4
    assert core.horizon_state_count(90, 3, core.U_FULL4, "current_edges", 0) == 4
    assert core.horizon_state_count(90, 3, core.U_FULL4, "full_state", 0) == 8
    assert core.horizon_state_count(90, 3, core.U_FULL4, "full_bundled", 0) == 8


def test_boundary_alphabet_effects():
    q_full = core.horizon_state_count(128, 3, core.U_FULL4, "current_edges", 1)
    q_sym = core.horizon_state_count(
        128, 3, core.U_SYMMETRIC2, "current_edges", 1
    )
    q_zero = core.horizon_state_count(
        128, 3, core.U_ZERO1, "current_edges", 1
    )
    assert (q_full, q_sym, q_zero) == (7, 7, 4)
    for alphabet in (core.U_FULL4, core.U_SYMMETRIC2, core.U_ZERO1):
        assert (
            core.horizon_state_count(170, 3, alphabet, "current_edges", 1) == 8
        )


def test_horizon_vs_stabilized_witness():
    qh = core.horizon_state_count(170, 3, core.U_FULL4, "post_edges", 1)
    _classes, qs, stabilized = core.stabilized_classes(
        170, 3, core.U_FULL4, "post_edges"
    )
    assert stabilized
    assert (qh, qs) == (2, 4)


def test_cost_vector_components_separate():
    row = core.cost_vector(170, 3, "full4", "current_edges", 1, 8, 8)
    assert row["q_horizon"] == 8
    assert row["state_bits_horizon"] == 3
    assert row["input_ports"] == 2
    assert row["input_interface_bits_per_step"] == 2
    assert row["input_alphabet_bits_per_step"] == 2
    assert row["output_ports"] == 2
    assert row["output_interface_bits_per_step"] == 2
    assert row["output_alphabet_size"] == 4
    assert row["output_symbol_bits"] == 2
    assert row["transition_entries_horizon"] == 32
    assert row["program_bits_table_horizon"] == 112
    assert row["program_bits_rule"] == 8
    assert row["encoder_table_bits_horizon"] == 24
    assert row["clock_bits"] == 0
    assert row["interface_bits_per_step"] == 4
    assert "total" not in row
    bundled = core.cost_vector(170, 3, "full4", "edges_bundled", 1, 8, 8)
    assert bundled["q_horizon"] == row["q_horizon"]
    assert bundled["output_ports"] == 1
    assert bundled["output_interface_bits_per_step"] == 2
    assert set(row) == set(core.COST_VECTOR_COLUMNS) - {"panel"}


def test_committed_results_and_manifest():
    results_path = BASE / "data" / "results.json"
    results = json.loads(results_path.read_text())
    manifest = json.loads((BASE / "manifest.json").read_text())

    assert results["counts"]["panel_row_count"] == 4602
    assert results["counts"]["config_count"] == 1208
    assert results["counts"]["panel_row_counts"] == {
        "base": 3072,
        "selected_w4_w5": 104,
        "wide_horizon_w4_w5": 130,
        "ablation_conventions": 1296,
    }
    inv = results["invariants"]
    assert inv["quotient_leq_2pw"]["failure_count"] == 0
    assert inv["quotient_leq_2pw"]["row_checks"] == 4602
    assert inv["quotient_leq_2pw"]["inequality_checks"] == 13806
    assert inv["horizon_monotone"]["failure_count"] == 0
    assert inv["minimization_idempotence"]["failure_count"] == 0
    assert inv["behavior_replay_equality"]["failure_count"] == 0
    assert inv["behavior_replay_equality"]["state_word_checks"] == 325472
    assert inv["refinement_vs_signature"]["failure_count"] == 0
    assert inv["refinement_vs_signature"]["checks"] == 4444
    assert results["affine_formula_scan"]["checks"] == 896
    assert results["affine_formula_scan"]["failure_count"] == 0
    assert (
        results["affine_formula_scan"]["affine_alphabet_invariance"][
            "failure_count"
        ]
        == 0
    )
    assert (
        results["failure_cases"]["non_affine_vs_linear_part_formula"][
            "mismatch_count"
        ]
        == 260
    )
    assert (
        results["failure_cases"]["non_affine_vs_linear_part_formula"][
            "rules_affected_count"
        ]
        == 92
    )

    # timing-free / exact-arithmetic check: no float value in results JSON
    def _walk(value):
        assert not isinstance(value, float), value
        if isinstance(value, dict):
            for v in value.values():
                _walk(v)
        elif isinstance(value, list):
            for v in value:
                _walk(v)

    _walk(results)

    assert manifest["lane"] == "round9_renorm_bench"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    for rel, expected in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == expected, rel
    assert "tests/test_round9_renorm_bench.py" in manifest["source_sha256"]
    for rel, meta in manifest["files"].items():
        path = BASE / rel
        if not path.exists():
            path = ROOT / rel
        assert _sha256(path) == meta["sha256"], rel

    cost_path = BASE / "data" / "cost_vectors.json"
    cost_table = json.loads(cost_path.read_text())
    assert cost_table["row_count"] == 4602
    assert len(cost_table["rows"]) == 4602
    assert cost_table["columns"] == list(core.COST_VECTOR_COLUMNS)

    csv_path = BASE / "data" / "cost_vectors.csv"
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter=",")
        assert reader.fieldnames == list(core.COST_VECTOR_COLUMNS)
        csv_rows = list(reader)
    assert len(csv_rows) == 4602


def test_claims_ledger_header_and_owner():
    claims_path = BASE / "claims.tsv"
    expected_header = [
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
    with claims_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        assert reader.fieldnames == expected_header
        rows = list(reader)
    assert rows
    ids = set()
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    for row in rows:
        assert row["id"]
        assert row["id"] not in ids
        ids.add(row["id"])
        assert row["status"] in allowed, row["status"]
        assert row["owner"] == "round9-renorm-bench"
        assert row["round"] == "9"
        for field in expected_header:
            assert row[field] is not None
    assert any(row["status"] == "refuted" for row in rows)
