import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_nonlinear import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round9_renorm_nonlinear"


def test_rule_convention_and_panel_classification():
    # f_R(l,c,h) = (R >> (4l+2c+h)) & 1
    assert core.eca_bit(90, 1, 0, 1) == 0  # 1 XOR 1
    assert core.eca_bit(90, 1, 0, 0) == 1
    assert core.eca_bit(60, 1, 0, 0) == 1  # left XOR center
    assert core.eca_bit(60, 0, 1, 0) == 1
    assert core.eca_bit(102, 0, 1, 1) == 0  # center XOR right
    assert core.eca_bit(170, 0, 0, 1) == 1  # right neighbour
    assert core.affine_parts(60) == ((1, 1, 0), 0)
    assert core.affine_parts(90) == ((1, 0, 1), 0)
    assert core.affine_parts(150) == ((1, 1, 1), 0)
    for rule in core.PANEL_NONLINEAR:
        assert core.affine_parts(rule) is None
    assert set(core.PANEL_RULES) == {22, 30, 45, 54, 110, 126, 184, 60, 90, 150}


def test_partition_refinement_exact_small_witnesses():
    # w=1: both output ports carry the same bit, so only two classes ever.
    assert core.q_at(184, 1, 3) == 2
    assert core.q_at(184, 1, 0) == 2
    # w=2: the edge pair reads the whole state, so P_0 distinguishes all 4 rows.
    assert core.q_at(30, 2, 0) == 4
    assert core.block_data(30, 2)["stable_T"] == 0
    # Non-power-of-two horizon quotient witness (minimal in panel by q).
    assert core.q_at(184, 3, 1) == 7
    assert core.q_at(184, 4, 1) == 9
    res = core.verify_horizon_quotient(184, 3, 1)
    assert res["q"] == 7
    assert res["distinct_signatures"] == 7
    assert res["failures"] == 0
    # Exact stabilised counts for panel blocks.
    assert core.q_at(22, 5, 2) == 31
    assert core.q_at(22, 6, 3) == 60
    assert core.q_at(30, 6, 2) == 40
    assert core.q_at(45, 6, 3) == 64
    assert core.q_at(54, 6, 2) == 36
    assert core.q_at(110, 6, 3) == 59
    assert core.q_at(126, 6, 3) == 54
    assert core.q_at(184, 6, 3) == 39
    assert core.block_data(184, 6)["q_stable"] == 51
    assert core.block_data(110, 6)["stable_T"] == 4
    # Additive controls follow the exact linear observability rank.
    for rule in core.PANEL_ADDITIVE_CONTROLS:
        check = core.additive_control_check(rule)
        assert check["failures"] == []
    assert core.q_at(60, 6, 3) == 32
    assert core.block_data(60, 6)["q_stable"] == 64
    assert core.q_at(90, 6, 2) == 64
    assert core.q_at(150, 6, 2) == 64


def test_cost_tuple_separation_and_values():
    cost = core.quotient_cost(3, 7, 4)
    assert cost["state_count"] == 7
    assert cost["state_bits"] == 3  # ceil_log2(7)
    assert cost["input_alphabet_size"] == 4
    assert cost["input_bits_per_step"] == 2
    assert cost["output_alphabet_size"] == 4
    assert cost["output_bits_per_step"] == 2
    assert cost["interface_bits_per_step"] == 4
    assert cost["transition_entries"] == 28
    assert cost["output_entries"] == 7
    assert cost["transition_table_bits"] == 84
    assert cost["output_table_bits"] == 14
    assert cost["program_bits"] == 98
    assert cost["clock_bits"] == 0
    assert cost["encoder_entries"] == 8
    assert cost["encoder_table_bits"] == 24
    layered = core.layered_cost(3, [4, 7])
    assert layered["layer_count"] == 2
    assert layered["state_count"] == 11
    assert layered["transition_entries"] == 28
    assert layered["output_entries"] == 11
    assert layered["transition_table_bits"] == 56
    assert layered["output_table_bits"] == 22
    assert layered["program_bits"] == 78
    assert layered["clock_bits"] == 1
    assert layered["encoder_table_bits"] == 24
    # q=1 has zero state bits; q not a power of two still rounds up exactly.
    assert core.ceil_log2(1) == 0 and core.ceil_log2(2) == 1 and core.ceil_log2(3) == 2


def test_horizon_replay_and_held_out_replay():
    # Declared horizon passes exhaustively; longer horizon fails exactly when
    # P_3 is not stabilised.
    res = core.verify_horizon_quotient(110, 6, 3)
    assert res["q"] == 59 and res["failures"] == 0
    held = core.held_out_replay(184, 6, hold_T=4)
    assert held["p3_unstable"] is True
    assert held["q_at_3"] == 39 and held["q_stable"] == 51
    assert held["replay_failures"] == 0
    assert held["instability_witness"] is not None
    witness = held["instability_witness"]
    assert witness["rule"] == 184 and witness["w"] == 6
    assert len(witness["word"]) == 4
    assert witness["traces"][0] != witness["traces"][1]
    # Stable quotient for a rule that stabilises by T=3 passes held-out replay.
    held_stable = core.held_out_replay(30, 6, hold_T=4)
    assert held_stable["p3_unstable"] is False
    assert held_stable["replay_failures"] == 0


def test_stable_equivalence_of_distinct_rows_witness():
    # Rule 184 width 4: states 10 and 12 are distinct raw rows in one P_inf class.
    rule, w = 184, 4
    cls, cls_out, delta = core.stable_tables(rule, w)
    s1, s2 = 10, 12
    assert s1 != s2
    assert cls[s1] == cls[s2]
    data = core.block_data(rule, w)
    out_codes = data["out_codes"]
    table = data["table"]
    assert out_codes[s1] == out_codes[s2]
    for u in range(4):
        assert cls[table[s1][u]] == cls[table[s2][u]]
    # Structural bisimulation argument: same output and same next class for
    # every input symbol, hence identical traces for every input word length.
    for word in core.all_words(4):
        assert core.simulate(rule, w, s1, word) == core.simulate(rule, w, s2, word)


def test_compose_then_minimize_versus_direct_global():
    # Max nonlinear strict-compression witness on the panel: Rule 30, 3+3, T=1.
    row = core.compose_split(30, 3, 3, 1)
    assert row["q1"] == 8 and row["q2"] == 8
    assert row["product_state_count"] == 64
    assert row["global_state_count"] == 12
    assert row["composed_min_state_count"] == 12
    assert row["compression_bits"] == 2
    assert row["strict_compression"] is True
    assert row["composed_equals_global"] is True
    assert row["replay_failures"] == 0
    # Equality case and additive strict compression witness.
    eq_row = core.compose_split(22, 1, 1, 0)
    assert eq_row["product_state_count"] == 4 and eq_row["global_state_count"] == 4
    assert eq_row["strict_compression"] is False
    add_row = core.compose_split(60, 3, 3, 1)
    assert add_row["product_state_count"] == 64
    assert add_row["global_state_count"] == 8
    assert add_row["compression_bits"] == 3
    assert add_row["strict_compression"] is True
    assert add_row["composed_equals_global"] is True
    assert add_row["replay_failures"] == 0


def test_committed_results_manifest_and_claims():
    res = json.loads((LANE / "data/results.json").read_text())
    assert res["checks"]["total_failures"] == 0
    assert res["checks"]["control_checks"] == 90
    assert res["checks"]["horizon_cases"] == 240
    assert res["checks"]["composition_rows"] == 600
    assert res["horizon_replay"]["failures"] == []
    assert res["held_out_replay"]["summary"]["replay_failures"] == 0
    assert res["held_out_replay"]["summary"]["p3_unstable_blocks"] == 4
    assert res["composition"]["counts"]["composed_equals_global_failures"] == 0
    assert res["composition"]["counts"]["strict_compression_rows"] == 367
    assert res["negatives"]["non_power_of_two_count"] == 37
    assert res["negatives"]["smallest_non_power_of_two_witness"]["q"] == 7
    assert res["negatives"]["stable_equivalent_witness_count"] == 9
    assert res["regime_witnesses"]["H5_bounded_profile_coincidence"]["groups"] == [[30, 45], [90, 150]]
    # Spot-check committed table against recomputation.
    q_rows = {
        (row["rule"], row["w"], row["T"]): row for row in res["quotient_table"]
    }
    assert len(q_rows) == 240
    for key in [(22, 6, 3), (30, 4, 1), (110, 6, 3), (184, 3, 1), (184, 6, 3), (60, 6, 3), (90, 6, 2)]:
        assert q_rows[key]["q"] == core.q_at(*key)
    assert q_rows[(184, 3, 1)]["quotient_cost"]["program_bits"] == 98
    assert q_rows[(184, 6, 3)]["homogeneous_table_valid"] is False
    assert q_rows[(30, 6, 3)]["is_stable_at_T"] is True

    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["results_file"] == "data/results.json"
    results_path = LANE / "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    required_sources = {
        "experiments/round9_renorm_nonlinear/core.py",
        "experiments/round9_renorm_nonlinear/run_all.py",
        "experiments/round9_renorm_nonlinear/notes.md",
        "experiments/round9_renorm_nonlinear/claims.tsv",
        "tests/test_round9_renorm_nonlinear.py",
    }
    assert required_sources.issubset(set(manifest["source_sha256"]))
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel

    header = ["id", "claim", "status", "evidence", "source", "assumptions", "strongest_objection", "owner", "round"]
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == header
    assert len(rows) > 1
    allowed_status = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
        "conjectural/open",
    }
    for row in rows[1:]:
        assert len(row) == len(header), row
        assert row[0].startswith("R9NL-")
        assert row[7] == "round9-renorm-nonlinear"
        assert row[8] == "9"
        assert row[2].split(";")[0].split("(")[0].strip() in allowed_status or row[2].startswith("proved")
