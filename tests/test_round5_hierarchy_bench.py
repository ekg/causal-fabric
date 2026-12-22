"""Tests for lane 6 Round 5 grammar/DAG-compressed spacetime benchmark.

The tests combine:
  * manifest/claims/notes artifact checks;
  * exact small recomputations independent of the committed JSON for selected
    representatives;
  * regression tests for the assignment-key and output-encoding bugs fixed
    during the lane;
  * exact stored-result checks for all-rule, held-out, and family summaries.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round5_hierarchy_bench import ca, circuit, hierarchical, slp, tensor_dag
from experiments.round5_hierarchy_bench import run_benchmark as rb

LANE = Path(__file__).resolve().parents[1] / "experiments" / "round5_hierarchy_bench"
RESULTS_PATH = LANE / "data" / "results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
NOTES_PATH = LANE / "notes.md"
CLAIMS_COLUMNS = [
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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


# ---------------------------------------------------------------------------
# Artifact / manifest integrity
# ---------------------------------------------------------------------------


def test_manifest_hashes_and_source_files():
    manifest = json.loads(MANIFEST_PATH.read_text())
    res_meta = manifest["files"]["results.json"]
    assert res_meta["bytes"] == RESULTS_PATH.stat().st_size
    assert res_meta["sha256"] == sha256_file(RESULTS_PATH)
    expected_sources = {
        "ca.py",
        "slp.py",
        "circuit.py",
        "hierarchical.py",
        "tensor_dag.py",
        "run_benchmark.py",
    }
    assert set(manifest["source_files"]) == expected_sources
    for name, want in manifest["source_files"].items():
        assert want == sha256_file(LANE / name), name
    assert manifest["seed"] == rb.HELDOUT_SEED
    assert manifest["parameters"]["heldout_rules"] == rb.HELDOUT_RULES


def test_claims_and_notes_artifacts():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == CLAIMS_COLUMNS
        rows = list(reader)
    assert len(rows) >= 8
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
        "coverage-limited negative",
    }
    ids = []
    for row in rows:
        assert row["id"].strip()
        ids.append(row["id"])
        assert row["status"].strip() in allowed
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["owner"] == "round5-l6-hierarchy-bench"
        assert row["round"] == "5"
    assert len(ids) == len(set(ids))
    notes = NOTES_PATH.read_text()
    for phrase in [
        "Reproduction",
        "cost model",
        "Exact small all-rule verification",
        "Held-out rules and sizes",
        "Compressible families",
        "Residual task/novelty",
    ]:
        assert phrase.lower() in notes.lower(), phrase


# ---------------------------------------------------------------------------
# Exact all-rule small verification and regressions
# ---------------------------------------------------------------------------


def test_all_rules_small_exact_recomputation(results):
    # Recompute the full finite check (about 1.7 s) rather than trusting JSON.
    recomputed = rb.verify_all_rules()
    assert recomputed["open_w2_h2"]["mismatches"] == 0
    assert recomputed["ring_N3_h2"]["mismatches"] == 0
    assert recomputed["ring_N3_h2"]["dense_tensor_mismatches"] == 0
    stored = results["all_rules_small_exact"]
    assert stored["open_w2_h2"]["mismatches"] == 0
    assert stored["ring_N3_h2"]["mismatches"] == 0
    assert stored["ring_N3_h2"]["dense_tensor_mismatches"] == 0
    assert stored["open_w2_h2"]["rules_checked"] == 256
    assert stored["ring_N3_h2"]["rules_checked"] == 256
    assert stored["open_w2_h2"]["valid_membership_checks"] == 16384
    assert stored["open_w2_h2"]["invalid_output_flip_checks"] == 98304
    assert stored["ring_N3_h2"]["valid_membership_checks"] == 2048
    assert stored["ring_N3_h2"]["invalid_cell_flip_checks"] == 4096
    assert len(stored["open_w2_h2"]["per_rule"]) == 256
    assert len(stored["ring_N3_h2"]["per_rule"]) == 256


def test_assignment_key_and_output_encoding_regressions():
    # Open factor membership requires the internal state variable X_1_0;
    # supplying only external ports used to fail with a missing-key error.
    w, h, rule = 2, 2, 30
    bits = ca.bits_of_int(17, w + 2 * h)
    net = tensor_dag.build_open_rectangle_network(rule, w, h)
    full = rb.open_full_assignment(rule, w, h, bits)
    assert "X_1_0" in full and "X_1_1" in full
    assert tensor_dag.membership(net, full)["value"] == 1
    missing = dict(full)
    del missing["X_1_0"]
    with pytest.raises(ValueError):
        tensor_dag.membership(net, missing)

    # Ring constant rule: flipping the initial cell of rule 0 is another
    # valid trajectory (all other states remain zero), while flipping a forced
    # final-row cell is invalid.  Flip expectations must be compared to the
    # exact trajectory support rather than assumed always invalid.
    n, h = 3, 2
    ring_net = tensor_dag.build_ring_spacetime_network(0, n, h)
    rows = [(0, 0, 0), (0, 0, 0), (0, 0, 0)]
    assignment = {f"X_{t}_{i}": rows[t][i] for t in range(h + 1) for i in range(n)}
    assert tensor_dag.membership(ring_net, assignment)["value"] == 1
    flip_initial = dict(assignment)
    flip_initial["X_0_0"] = 1
    assert tensor_dag.membership(ring_net, flip_initial)["value"] == 1
    flip_final = dict(assignment)
    flip_final["X_2_0"] = 1
    assert tensor_dag.membership(ring_net, flip_final)["value"] == 0

    # Ring spacetime output code is an integer; compare ints, not int vs tuple.
    rule = 30
    table_sp = ca.ring_table(rule, n, h, "spacetime")
    c_sp = circuit.build_ring_circuit(rule, n, h, "spacetime")
    pb, root = hierarchical.build_ring_program(rule, n, h)
    x0 = 3
    x0_bits = ca.bits_of_int(x0, n)
    want_int = table_sp[x0]
    assert isinstance(want_int, int)
    got_c = ca.int_of_bits(c_sp.evaluate_outputs(x0_bits))
    got_h = ca.int_of_bits(
        hierarchical.eval_feedback_program(pb, root, x0_bits, "spacetime")["spacetime"]
    )
    assert got_c == got_h == want_int


# ---------------------------------------------------------------------------
# Representation exactness on selected cases
# ---------------------------------------------------------------------------


def test_circuit_hierarchical_representations_exact():
    for rule in [0, 6, 30, 90, 110, 170, 204, 255]:
        for w, h in [(2, 2), (2, 3)]:
            tab = ca.open_table(rule, w, h)
            c_s = circuit.build_open_block_circuit(rule, w, h, simplify=True)
            c_e = circuit.build_open_block_circuit(rule, w, h, simplify=False, dedupe=False)
            pb, root = hierarchical.build_open_program(rule, w, h)
            n_in = w + 2 * h
            for val in range(1 << n_in):
                bits = ca.bits_of_int(val, n_in)
                want = tab[val]
                assert ca.int_of_bits(c_s.evaluate_outputs(bits)) == want
                assert ca.int_of_bits(c_e.evaluate_outputs(bits)) == want
                bounds = [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)]
                res = hierarchical.eval_open_program(pb, root, bits[:w], bounds)
                assert ca.int_of_bits(res["top"] + res["lt"] + res["rt"]) == want
                # Single top-cell cone query matches the same row output.
                cell = w // 2
                q = hierarchical.query_cell_open(pb, root, bits[:w], bounds, h, cell)
                assert q["value"] == res["top"][cell]
        for n, h in [(3, 2), (4, 2)]:
            tab_top = ca.ring_table(rule, n, h, "top")
            tab_sp = ca.ring_table(rule, n, h, "spacetime")
            c_s = circuit.build_ring_circuit(rule, n, h, "top", simplify=True)
            c_e = circuit.build_ring_circuit(rule, n, h, "top", simplify=False, dedupe=False)
            pb, root = hierarchical.build_ring_program(rule, n, h)
            for x0 in range(1 << n):
                bits = ca.bits_of_int(x0, n)
                assert ca.int_of_bits(c_s.evaluate_outputs(bits)) == tab_top[x0]
                assert ca.int_of_bits(c_e.evaluate_outputs(bits)) == tab_top[x0]
                res_top = hierarchical.eval_feedback_program(pb, root, bits, "top")
                assert ca.int_of_bits(res_top["top"]) == tab_top[x0]
                res_sp = hierarchical.eval_feedback_program(pb, root, bits, "spacetime")
                assert ca.int_of_bits(res_sp["spacetime"]) == tab_sp[x0]
            # Ring single-cell cone query matches brute final row.
            q = hierarchical.query_cell_ring(pb, root, [1] + [0] * (n - 1), h, 0)
            brute = ca.ring_eval(rule, n, h, [1] + [0] * (n - 1), "top")
            assert q["value"] == brute[0]


def test_linear_power_certificate_and_bits(results):
    # Basis certificate: zero + all unit vectors prove the GF(2)-linear map.
    for rule, n, h in [(90, 12, 4), (150, 8, 8), (60, 8, 3)]:
        c_lin = circuit.build_linear_ring_circuit(rule, n, h)
        cert = circuit.verify_linear_ring_circuit(c_lin, rule, n, h)
        assert cert["exact_for_all_inputs"]
        assert cert["basis_checks"] == n + 1
        # A deterministic sample of non-basis inputs also matches brute CA.
        for x0 in [0, 1, 3, (1 << n) - 1, 0b10110 % (1 << n)]:
            bits = ca.bits_of_int(x0, n)
            want = ca.ring_eval(rule, n, h, bits, "top")
            assert tuple(c_lin.evaluate_outputs(bits)) == tuple(want)
    # Stored exact bits for the flagship rule90 (48,16) case.
    rows = results["families"]["linear_self_similar"]
    row = next(r for r in rows if r["rule"] == 90 and r["width"] == 48 and r["horizon"] == 16)
    assert row["linear_power_metrics"]["total_program_bits"] == 2016
    assert row["expanded_metrics"]["total_program_bits"] == 27328
    assert row["expanded_over_linear_power_bits"] == {
        "numerator": 27328,
        "denominator": 2016,
        "value": round(27328 / 2016, 6),
    }
    assert row["evaluation"]["linear_power_evaluated_nodes"] == 48
    assert row["evaluation"]["expanded_evaluated_nodes"] == 768
    # Recompute the same bit counts directly.
    c_lin = circuit.build_linear_ring_circuit(90, 48, 16)
    c_exp = circuit.build_ring_circuit(90, 48, 16, "top", simplify=False, dedupe=False)
    assert c_lin.metrics()["total_program_bits"] == 2016
    assert c_exp.metrics()["total_program_bits"] == 27328


def test_series_parallel_feedback_hierarchical():
    # Series power exactness.
    pb, root = hierarchical.build_open_program(30, 2, 8)
    for val in [0, 1, 17, 255, 12345]:
        bits = ca.bits_of_int(val, 2 + 2 * 8)
        bounds = [(bits[2 + 2 * t], bits[3 + 2 * t]) for t in range(8)]
        res = hierarchical.eval_open_program(pb, root, bits[:2], bounds)
        want = ca.run_open(30, 2, 8, bits[:2], bounds)
        assert (res["top"], res["lt"], res["rt"]) == want
    # Parallel heterogeneous program exactness against run_open_rules.
    pb, root = hierarchical.build_parallel_program(30, 2, 90, 2, 2, repeat_b=2)
    rules = [30, 30] + [90] * 4
    m = hierarchical.program_metrics(root, pb)
    assert m["width"] == 6 and m["horizon"] == 2
    for val in [0, 3, 100, 4095]:
        bits = ca.bits_of_int(val, 6 + 4)
        row = bits[:6]
        bounds = [(bits[6 + 2 * t], bits[7 + 2 * t]) for t in range(2)]
        res = hierarchical.eval_open_program(pb, root, row, bounds)
        want = ca.run_open_rules(rules, 6, 2, row, bounds)
        assert (res["top"], res["lt"], res["rt"]) == want
    # Feedback ring spacetime exactness and causal-cone count.
    pb, root = hierarchical.build_ring_program(110, 8, 3)
    row = [1, 0, 1, 1, 0, 0, 1, 0]
    res = hierarchical.eval_feedback_program(pb, root, row, "spacetime")
    assert tuple(res["spacetime"]) == tuple(ca.ring_eval(110, 8, 3, row, "spacetime"))
    q = hierarchical.query_cell_ring(pb, root, row, 2, 4)
    brute = ca.ring_eval(110, 8, 3, row, "top")
    # cell at time 2 is row 2; reconstruct from spacetime output
    t2_row = res["spacetime"][(2 - 1) * 8 : 2 * 8]
    assert q["value"] == t2_row[4]
    # Causal cone for t=2 on N=8 has 1+3+5 = 9 distinct cells.
    assert q["cells_evaluated"] == 9
    # t=0 query is just the input bit.
    assert hierarchical.query_cell_ring(pb, root, row, 0, 4)["cells_evaluated"] == 1


def test_feedback_interface_accounting(results):
    row64 = next(
        r
        for r in results["families"]["feedback_interface_overhead"]
        if r["rule"] == 30 and r["horizon"] == 64
    )
    pb, root = hierarchical.build_ring_program(30, 2, 64)
    m = hierarchical.program_metrics(root, pb)
    assert m["program_node_bits"] == 69
    assert m["residual_interface_bits"] == 1185
    assert m["total_program_bits"] == 1282
    assert m["total_program_bits_regular_interface"] == 127
    assert m["expanded_cells"] == 128
    c_exp = circuit.build_ring_circuit(30, 2, 64, "top", simplify=False, dedupe=False)
    assert c_exp.metrics()["total_program_bits"] == 3620
    assert row64["hierarchical_metrics"]["program_node_bits"] == 69
    assert row64["hierarchical_metrics"]["residual_interface_bits"] == 1185
    assert row64["hierarchical_metrics"]["total_program_bits"] == 1282
    assert row64["hierarchical_metrics"]["total_program_bits_regular_interface"] == 127
    assert row64["expanded_metrics"]["total_program_bits"] == 3620
    assert row64["expanded_area_bits"] == 128
    # Explicit interface dominates program nodes; regular implicit does not.
    assert m["residual_interface_bits"] > 10 * m["program_node_bits"]
    assert m["total_program_bits_regular_interface"] < m["total_program_bits"]
    # h=4 checks the same formula on a smaller row.
    pb4, root4 = hierarchical.build_ring_program(30, 2, 4)
    m4 = hierarchical.program_metrics(root4, pb4)
    assert (m4["program_node_bits"], m4["residual_interface_bits"], m4["total_program_bits"]) == (
        27,
        47,
        102,
    )
    assert m4["total_program_bits_regular_interface"] == 63


def test_series_power_query_negative(results):
    rows = results["families"]["series_power_repeated_blocks"]
    row = next(
        r
        for r in rows
        if r["kind"] == "open" and r["rule"] == 30 and r["width"] == 2 and r["horizon"] == 64
    )
    assert row["hierarchical_metrics"]["program_node_bits"] == 63
    assert row["expanded_metrics"]["total_program_bits"] == 8014
    assert row["hierarchical_metrics"]["total_program_bits"] == 2712
    assert row["hierarchical_metrics"]["total_program_bits_regular_interface"] == 2700
    assert row["evaluation"]["hierarchical_rule_evals"] == 128
    assert row["evaluation"]["hierarchical_rule_at_calls"] == 896
    assert row["evaluation"]["expanded_evaluated_nodes"] == 128
    # Compression does not reduce query work; measured timings are positive.
    assert row["evaluation"]["hierarchical_rule_at_calls"] > row["evaluation"]["expanded_evaluated_nodes"]
    assert row["evaluation"]["hierarchical_us"] > 0
    assert row["evaluation"]["expanded_us"] > 0
    # Recompute exact metrics.
    pb, root = hierarchical.build_open_program(30, 2, 64)
    m = hierarchical.program_metrics(root, pb)
    assert m["program_node_bits"] == 63
    assert m["total_program_bits"] == 2712
    assert m["total_program_bits_regular_interface"] == 2700


# ---------------------------------------------------------------------------
# SLP, tensor contraction, and held-out summaries
# ---------------------------------------------------------------------------


def test_slp_grammar_roundtrip_and_ratios(results):
    # Small explicit roundtrip and query checks.
    n, h, rule = 16, 8, 90
    row = [1] + [0] * (n - 1)
    x = tuple(row)
    grid = [x]
    for _ in range(h):
        x = ca.step_ring(x, rule)
        grid.append(x)
    grammar, which = slp.best_grid_grammar(grid)
    assert which in ("runs", "dyadic")
    assert grammar.expand() == tuple(tuple(r) for r in grid)
    for r, c in [(0, 0), (3, 7), (h, 15), (h // 2, 5)]:
        bit, visits = grammar.query_cell(r, c)
        assert bit == grid[r][c]
        assert visits >= 1
    # Exact stored row at 32x16 rule90 single1.
    row32 = next(
        r
        for r in results["families"]["slp_fixed_trajectories"]
        if r["n"] == 32 and r["horizon"] == 16 and r["case"] == "rule90_single1"
    )
    assert row32["expanded_cells"] == 544
    assert row32["grammar_metrics"]["program_bits_with_metadata"] == 626
    assert row32["expanded_bits_over_grammar_bits"]["value"] == round(544 / 626, 6)
    # Negative: random rule110 row at 32x16 has grammar bits > cells.
    rng = __import__("random").Random(3)
    row110 = [rng.randint(0, 1) for _ in range(32)]
    x = tuple(row110)
    grid110 = [x]
    for _ in range(16):
        x = ca.step_ring(x, 110)
        grid110.append(x)
    g110, _ = slp.best_grid_grammar(grid110)
    bits110 = g110.program_bits()["program_bits_with_metadata"]
    assert bits110 > 544
    stored110 = next(
        r
        for r in results["families"]["slp_fixed_trajectories"]
        if r["n"] == 32 and r["horizon"] == 16 and r["case"] == "rule110_random"
    )
    assert stored110["grammar_metrics"]["program_bits_with_metadata"] == bits110
    assert stored110["expanded_bits_over_grammar_bits"]["value"] < 1.0
    # At 128x64 structured grids compress; random grids do not.
    stored128_zero = next(
        r
        for r in results["families"]["slp_fixed_trajectories"]
        if r["n"] == 128 and r["horizon"] == 64 and r["case"] == "zero_0"
    )
    stored128_rand = next(
        r
        for r in results["families"]["slp_fixed_trajectories"]
        if r["n"] == 128 and r["horizon"] == 64 and r["case"] == "rule110_random"
    )
    assert stored128_zero["grammar_metrics"]["program_bits_with_metadata"] == 163
    assert stored128_zero["expanded_bits_over_grammar_bits"]["value"] == round(8320 / 163, 6)
    assert stored128_rand["expanded_bits_over_grammar_bits"]["value"] < 1.0


def test_tensor_contraction_values_and_composition(results):
    # Open (2,2) rule90 membership and marginal contraction.
    rule, w, h = 90, 2, 2
    net = tensor_dag.build_open_rectangle_network(rule, w, h)
    m = net.program_metrics()
    assert m["total_program_bits"] == 200
    assert m["dense_external_bits"] == 4096
    bits = ca.bits_of_int(17, w + 2 * h)
    full = rb.open_full_assignment(rule, w, h, bits)
    assert tensor_dag.membership(net, full)["value"] == 1
    bad = dict(full)
    bad["F_0"] = 1 - bad["F_0"]
    assert tensor_dag.membership(net, bad)["value"] == 0
    obs = {"I_0": 1, "F_0": 0}
    elim = tensor_dag.bucket_eliminate(net, observed=obs)
    assert elim["value"] == 16
    assert elim["entries_created"] == 84
    assert elim["multiplications"] == 230
    dense = tensor_dag.dense_enumerate_all(net, observed=obs)
    assert dense["value"] == 16
    assert dense["assignments"] == 4096
    # Ring (N=5,h=2) rule90 marginal contraction and dense equality.
    rnet = tensor_dag.build_ring_spacetime_network(90, 5, 2)
    rm = rnet.program_metrics()
    assert rm["total_program_bits"] == 266
    assert rm["dense_all_variable_entries"] == 32768
    robs = {"X_0_0": 1, "X_2_0": 1}
    relim = tensor_dag.bucket_eliminate(rnet, observed=robs)
    assert relim["value"] == 8
    assert relim["entries_created"] == 479
    rdense = tensor_dag.dense_enumerate_all(rnet, observed=robs)
    assert rdense["value"] == 8 and rdense["assignments"] == 8192
    # Composition exactness + interface charges.
    for rule, w, h1, h2, iface in [(90, 2, 1, 1, 10), (30, 2, 1, 2, 12)]:
        comp = tensor_dag.series_compose_rectangles(rule, w, h1, h2)
        direct = tensor_dag.build_open_rectangle_network(rule, w, h1 + h2)
        assert sorted((f.op, f.scope, f.rule) for f in comp.factors) == sorted(
            (f.op, f.scope, f.rule) for f in direct.factors
        )
        assert comp.program_metrics()["composition_interface_bits"] == iface
    comp = tensor_dag.parallel_compose_rectangles(90, 2, 30, 2, 2)
    direct = tensor_dag.build_open_rectangle_network(
        90, 4, 2, rules_by_cell=[90, 90, 30, 30]
    )
    assert sorted((f.op, f.scope, f.rule) for f in comp.factors) == sorted(
        (f.op, f.scope, f.rule) for f in direct.factors
    )
    assert comp.program_metrics()["composition_interface_bits"] == 24
    fb = tensor_dag.feedback_close_ring(tensor_dag.build_open_rectangle_network(90, 4, 2))
    assert fb.program_metrics()["composition_interface_bits"] == 20
    # Stored tensor rows agree.
    open_rows = results["families"]["tensor_contraction"]["open"]
    row90 = next(r for r in open_rows if r["rule"] == 90 and r["width"] == 2 and r["horizon"] == 2)
    assert row90["marginal_value"] == 16
    assert row90["elimination"]["entries_created"] == 84


def test_heldout_records_complete_and_exact(results):
    h = results["heldout"]
    assert h["heldout_seed"] == rb.HELDOUT_SEED
    assert h["heldout_rules"] == rb.HELDOUT_RULES
    assert len(h["records"]) == 128
    assert h["summary"]["exhaustive_mismatches"] == 0
    assert h["summary"]["update_mismatches"] == 0
    assert {r["rule"] for r in h["records"]} == set(rb.HELDOUT_RULES)
    for rec in h["records"]:
        assert rec["exhaustive_mismatches"] == 0
        assert rec["update"]["mismatches"] == 0
        assert rec["simplified_metrics"]["total_program_bits"] > 0
        assert rec["expanded_metrics"]["total_program_bits"] > 0
        assert rec["hierarchical_metrics"]["total_program_bits"] > 0
        assert rec["full_table_metrics"]["function_table_bits"] > 0
        # Stored ratios agree with stored exact components.
        me = rec["expanded_metrics"]["total_program_bits"]
        ms = rec["simplified_metrics"]["total_program_bits"]
        assert rec["expanded_over_simplified_bits"]["value"] == round(me / ms, 6)
        assert rec["full_query"]["simplified_evaluated_nodes"] >= 0
        assert rec["full_query"]["table_lookup_ops"] == 1
        assert rec["update"]["table_update_lookups"] == 1
        assert rec["full_query"]["simplified_us"] > 0
        assert rec["update"]["full_eval_us"] > 0


def test_heldout_summary_boundaries(results):
    summary = results["heldout"]["summary"]
    wins = summary["wins"]
    assert wins["hier_explicit_bits_lt_expanded_circuit"] == 128
    assert wins["hier_regular_bits_lt_expanded_circuit"] == 128
    assert wins["simplified_bits_lt_expanded_circuit"] == 0
    assert wins["hier_regular_bits_lt_raw_area"] == 0
    assert wins["table_bits_lt_expanded_circuit"] == 32
    assert summary["expanded_over_simplified_bits"]["max"] == 1.0
    assert summary["expanded_over_simplified_bits"]["min"] == 1.0
    assert summary["expanded_area_over_hierarchical_regular_bits"]["max"] < 1.0
    # Exact bit-ratio checks on a few representative held-out records.
    records = results["heldout"]["records"]
    rec_open = next(
        r for r in records if r["rule"] == 6 and r["kind"] == "open" and r["width"] == 2 and r["horizon"] == 2
    )
    assert rec_open["expanded_metrics"]["total_program_bits"] == 176
    assert rec_open["hierarchical_metrics"]["total_program_bits_regular_interface"] == 89
    assert rec_open["expanded_over_hierarchical_regular_bits"]["value"] == round(176 / 89, 6)
    rec_ring = next(
        r
        for r in records
        if r["rule"] == 6 and r["kind"] == "ring" and r["width"] == 4 and r["horizon"] == 2 and r["observe"] == "top"
    )
    assert rec_ring["expanded_metrics"]["total_program_bits"] > 0
    assert rec_ring["hierarchical_metrics"]["total_program_bits_regular_interface"] > 0


def test_incremental_update_matches_full():
    # Non-trivial circuit: incremental update equals full evaluation.
    c = circuit.build_ring_circuit(110, 6, 2, "top", simplify=True, dedupe=True)
    base_bits = [0, 1, 0, 1, 1, 0]
    base = c.evaluate(base_bits, return_values=True)
    for j in range(6):
        new_bits = list(base_bits)
        new_bits[j] ^= 1
        upd = c.incremental_update(base["values"], base_bits, new_bits)
        want = c.evaluate_outputs(new_bits)
        assert tuple(upd["outputs"]) == tuple(want)
        assert upd["recomputed_nodes"] <= base["evaluated_nodes"]
        assert upd["recomputed_nodes"] >= 1
    # Constant rule circuit has no rule gates and incremental update is tiny.
    c0 = circuit.build_ring_circuit(0, 5, 2, "top", simplify=True, dedupe=True)
    assert c0.metrics()["distinct_rules"] == 0
    base0 = c0.evaluate([0] * 5, return_values=True)
    upd0 = c0.incremental_update(base0["values"], [0] * 5, [1] + [0] * 4)
    assert tuple(upd0["outputs"]) == tuple(c0.evaluate_outputs([1] + [0] * 4))
