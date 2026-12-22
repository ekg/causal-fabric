"""Exact deterministic tests for Round 5B lane 8 (automatic grammar inference)."""

from __future__ import annotations

import hashlib
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.reference import ca as ref_ca
from experiments.r5b_grammar_infer import ca_data as cd
from experiments.r5b_grammar_infer import grammar as gr
from experiments.r5b_grammar_infer import run_all

DATA_DIR = ROOT / "experiments" / "r5b_grammar_infer" / "data"
REP_ORDER = ("bit_slp", "token_slp", "block_dag", "bdd")


def _load_results() -> dict:
    return json.loads((DATA_DIR / "results.json").read_text())


def _load_manifest() -> dict:
    return json.loads((DATA_DIR / "manifest.json").read_text())


def _load_timings() -> dict:
    return json.loads((DATA_DIR / "timings.json").read_text())


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _iter_records(results: dict):
    for name in ("all_rule_scan_open_w2h2", "all_rule_scan_ring_N3h2"):
        yield from results[name]["records"]
    yield from results["heldout_open_rectangle"]["cases"]
    yield from results["heldout_ring_spacetime"]["cases"]


def _contains_key(obj, needle: str) -> bool:
    if isinstance(obj, dict):
        return any(
            needle in str(k) or _contains_key(v, needle) for k, v in obj.items()
        )
    if isinstance(obj, list):
        return any(_contains_key(v, needle) for v in obj)
    return False


def test_manifest_source_hashes_and_deterministic_split() -> None:
    manifest = _load_manifest()
    results_path = DATA_DIR / manifest["results_file"]
    results_bytes = results_path.read_bytes()
    assert _sha256_bytes(results_bytes) == manifest["results_sha256"]
    assert len(results_bytes) == manifest["results_bytes"]
    for name, expected in manifest["source_sha256"].items():
        path = ROOT / "experiments" / "r5b_grammar_infer" / name
        assert _sha256_bytes(path.read_bytes()) == expected, name

    assert manifest["timings_file"] == "timings.json"
    assert manifest["timings_hashed"] is False
    timings = _load_timings()
    assert "excluded" in timings["note"]
    assert timings["parameters"]["query_repeats"] == run_all.QUERY_REPEATS
    assert timings["parameters"]["slp_update_repeats"] == run_all.SLP_UPDATE_REPEATS
    assert timings["cases"]["all_rule_scans"]["open_w2h2_cases"] == 256
    assert timings["cases"]["all_rule_scans"]["ring_N3h2_cases"] == 256
    assert timings["cases"]["heldout_open_rectangle_total_seconds"] >= 0
    assert timings["cases"]["heldout_ring_spacetime_total_seconds"] >= 0

    params = manifest["parameters"]
    expected_heldout = [r for r in range(256) if r % 16 == 3]
    expected_dev = [r for r in range(256) if r % 16 == 0]
    assert params["heldout_rules_residue_mod16_eq_3"] == expected_heldout
    assert params["dev_rules_residue_mod16_eq_0"] == expected_dev
    assert params["heldout_open_shapes"] == [list(s) for s in run_all.HELDOUT_OPEN_SHAPES]
    assert params["heldout_ring_shapes"] == [list(s) for s in run_all.HELDOUT_RING_SHAPES]
    assert params["case_counts"] == {
        "heldout_open_cases": 64,
        "heldout_ring_cases": 80,
        "open_scan_cases": 256,
        "ring_scan_cases": 256,
    }

    results = _load_results()
    assert results["lane"] == "round5b-lane8-grammar-infer"
    assert set(results["model"]["representations"]) == set(REP_ORDER)
    assert results["splits"]["heldout_rules_residue_mod16_eq_3"] == expected_heldout
    # Deterministic results must not contain wall-clock timing fields.
    assert not _contains_key(results, "seconds")
    assert not _contains_key(results, "elapsed")
    assert not _contains_key(results, "query_seconds")
    assert not _contains_key(results, "update_seconds")


def test_ca_conventions_against_independent_reference() -> None:
    # Closed ring spacetime table checked against the reference lane evolve().
    for rule in (3, 30, 90, 110, 195, 243):
        table = cd.ring_spacetime_table(rule, 4, 2)
        assert table.num_rows == 16
        assert table.n_outputs == 12
        assert table.payload_bits == 192
        assert cd.verify_ring_spacetime_against_direct(table)["ok"]
        for initial in range(16):
            state = tuple((initial >> i) & 1 for i in range(4))
            token = table.rows[initial]
            for t in range(3):
                expected_state = ref_ca.evolve(state, rule, t)
                for cell in range(4):
                    got = cd.ring_spacetime_output_at(token, t, cell, 4)
                    assert got == expected_state[cell], (rule, initial, t, cell)

    # Open rectangle table checked against an independent direct implementation.
    for rule in (3, 30, 110):
        w, h = 2, 2
        table = cd.open_rectangle_table(rule, w, h)
        assert table.n_vars == w + 2 * h
        assert table.n_outputs == w + 2 * h
        assert table.payload_bits == table.num_rows * table.n_outputs
        assert table.relation_bits == table.num_rows * 2 * (w + 2 * h)
        for index in range(table.num_rows):
            x0 = index & ((1 << w) - 1)
            ls = (index >> w) & ((1 << h) - 1)
            rs = (index >> (w + h)) & ((1 << h) - 1)
            state = [(x0 >> i) & 1 for i in range(w)]
            lt = 0
            rt = 0
            for t in range(h):
                lt |= state[0] << t
                rt |= state[w - 1] << t
                next_state = []
                for i in range(w):
                    left = ((ls >> t) & 1) if i == 0 else state[i - 1]
                    centre = state[i]
                    right = ((rs >> t) & 1) if i == w - 1 else state[i + 1]
                    bit = (rule >> (4 * left + 2 * centre + right)) & 1
                    next_state.append(bit)
                state = next_state
            final = sum(bit << i for i, bit in enumerate(state))
            expected_token = final | (lt << w) | (rt << (w + h))
            assert table.rows[index] == expected_token, (rule, index)
            assert cd.open_rectangle_output_ports(
                table.rows[index], w, h
            ) == (final, lt, rt)
        assert cd.verify_open_rectangle_against_ports(table)["ok"]

    ring_table = cd.ring_spacetime_table(30, 5, 2)
    assert cd.verify_ring_spacetime_against_direct(ring_table)["ok"]
    assert cd.open_rectangle_input_index(3, 2, 1, 2, 2) == 3 | (2 << 2) | (1 << 4)


def test_slp_repair_exact_reconstruction_queries_and_equality() -> None:
    rng = random.Random(20250308)
    sequences = [
        [0],
        [0, 1],
        [0, 0, 0, 0],
        [0, 1] * 9,
        [rng.randrange(2) for _ in range(64)],
        list(cd.open_rectangle_table(3, 2, 2).flat_bits()),
    ]
    for seq in sequences:
        for tie in ("lexmin", "lexmax"):
            slp = gr.SLP.from_repair(seq, 2, tie=tie)
            assert list(slp.expand()) == seq
            assert slp.total_length == len(seq)
            for pos, value in enumerate(seq):
                got, visits = slp.symbol_at(pos)
                assert got == value
                assert 0 <= visits <= slp.max_depth
            for start, length in [
                (0, 0),
                (0, len(seq)),
                (len(seq) // 3, len(seq) // 2),
                (len(seq) - 1, 1),
            ]:
                got, visits = slp.slice_symbols(start, length)
                assert got == seq[start : start + length]
                assert visits >= 0
            bits_info = slp.program_bits()
            assert bits_info["program_bits"] > 0
            assert bits_info["rule_count"] == len(slp.rules)
            assert bits_info["expanded_length"] == len(seq)

        primary = gr.SLP.from_repair(seq, 2, tie="lexmin")
        alt = gr.SLP.from_repair(seq, 2, tie="lexmax")
        eq_same = gr.slp_equal_exact(primary, alt)
        assert eq_same["equal"] is True
        assert eq_same["calls"] >= 1
        eq_self = gr.slp_equal_exact(primary, primary)
        assert eq_self["equal"] is True and eq_self["calls"] == 1
        longer = gr.SLP.from_repair(seq + [0], 2)
        assert gr.slp_equal_exact(primary, longer)["equal"] is False

        pos = len(seq) // 2
        new_value = 1 - seq[pos]
        updated = primary.update_symbol(pos, new_value)
        assert updated["changed"] is True
        expected = seq[:pos] + [new_value] + seq[pos + 1 :]
        new_slp = updated["new_slp"]
        assert list(new_slp.expand()) == expected
        assert new_slp.symbol_at(pos)[0] == new_value
        compacted = new_slp.compacted()
        assert list(compacted.expand()) == expected
        assert len(compacted.rules) <= len(new_slp.rules)
        assert gr.slp_equal_exact(primary, new_slp)["equal"] is False
        same_update = primary.update_symbol(pos, seq[pos])
        assert same_update["changed"] is False
        assert same_update["rules_added"] == 0

    # Token SLP over row words.
    table = cd.open_rectangle_table(30, 2, 2)
    token_slp = gr.SLP.from_repair(
        table.rows, 1 << table.n_outputs, terminal_width=table.n_outputs
    )
    assert list(token_slp.expand()) == list(table.rows)
    mid = table.num_rows // 2
    new_token = table.rows[mid] ^ 1
    upd = token_slp.update_symbol(mid, new_token)
    expected_rows = list(table.rows)
    expected_rows[mid] = new_token
    assert list(upd["new_slp"].expand()) == expected_rows
    assert upd["new_slp"].symbol_at(mid)[0] == new_token


def test_blockdag_exact_repeated_blocks_equality_and_updates() -> None:
    # Repeated-block DAG on a highly repeated string has logarithmic nodes.
    zeros = [0] * 1024
    dag = gr.BlockDAG.build(zeros)
    assert dag.internal_count() == 10
    assert list(dag.expand()) == zeros
    info = dag.program_bits()
    assert info["internal_nodes"] == 10
    assert info["expanded_length"] == 1024
    assert Fraction(1024, info["program_bits"]) > 10
    for pos in (0, 1, 511, 1023):
        assert dag.symbol_at(pos)[0] == 0
    assert dag.slice_symbols(500, 20) == ([0] * 20, dag.slice_symbols(500, 20)[1])

    copy = gr.BlockDAG.build(zeros)
    eq = dag.equal_exact(copy)
    assert eq["equal"] is True
    assert eq["calls"] <= dag.internal_count() + 4

    other = gr.BlockDAG.build([0] * 1023 + [1])
    assert dag.equal_exact(other)["equal"] is False
    assert dag.equal_exact(gr.BlockDAG.build([0] * 7))["equal"] is False

    upd = dag.update_bit(500, 1)
    assert upd["changed"] is True
    expected = list(zeros)
    expected[500] = 1
    assert list(dag.expand()) == expected
    assert dag.symbol_at(500)[0] == 1
    assert dag.symbol_at(499)[0] == 0
    assert upd["nodes_added"] <= 11
    assert upd["reachable_internal_nodes"] == dag.reachable_internal_count()
    assert upd["dead_internal_nodes"] >= 1

    rng = random.Random(9917)
    for length in (1, 2, 3, 7, 16, 37, 64, 129):
        seq = [rng.randrange(2) for _ in range(length)]
        dag_a = gr.BlockDAG.build(seq)
        dag_b = gr.BlockDAG.build(seq)
        assert list(dag_a.expand()) == seq
        assert dag_a.equal_exact(dag_b)["equal"] is True
        for pos, value in enumerate(seq):
            assert dag_a.symbol_at(pos)[0] == value
        start = length // 3
        slen = min(5, length - start)
        got, _ = dag_a.slice_symbols(start, slen)
        assert got == seq[start : start + slen]
        pos = rng.randrange(length)
        new_bit = 1 - seq[pos]
        dag_a.update_bit(pos, new_bit)
        want = seq[:pos] + [new_bit] + seq[pos + 1 :]
        assert list(dag_a.expand()) == want
        assert dag_a.equal_exact(gr.BlockDAG.build(want))["equal"] is True


def test_bdd_canonical_equality_eval_and_flip() -> None:
    rng = random.Random(4242)
    for n_vars in (1, 2, 3, 4, 5):
        rows = 1 << n_vars
        n_cols = 2
        table = [
            [rng.randrange(2) for _ in range(n_cols)] for _ in range(rows)
        ]
        cols = [tuple(table[r][j] for r in range(rows)) for j in range(n_cols)]
        mgr = gr.BDDManager(n_vars)
        roots = mgr.build_table(cols)
        for r in range(rows):
            vals, visits = mgr.eval_roots(roots, r)
            assert list(vals) == table[r]
            assert visits >= 0
        pb = mgr.program_bits(roots)
        assert pb["reachable_nodes"] >= 0
        assert pb["root_equality_checks"] == n_cols
        assert pb["variable_order"] == list(range(n_vars - 1, -1, -1))

        roots_copy = mgr.build_table(cols)
        assert roots_copy == roots
        eq = gr.bdd_roots_equal(mgr, roots, roots_copy)
        assert eq["equal"] is True and eq["root_comparisons"] == n_cols

        col_idx = rng.randrange(n_cols)
        row_idx = rng.randrange(rows)
        pert_cols = [list(col) for col in cols]
        pert_cols[col_idx][row_idx] ^= 1
        pert_roots = mgr.build_table([tuple(c) for c in pert_cols])
        assert gr.bdd_roots_equal(mgr, roots, pert_roots)["equal"] is False
        assert gr.bdd_roots_equal_by_evaluation(mgr, roots, pert_roots) is False

        flip = mgr.flip_assignment(roots[col_idx], row_idx)
        assert 1 <= flip["visits"] <= n_vars + 1
        assert flip["nodes_added"] >= 0
        for r in range(rows):
            for j in range(n_cols):
                root = flip["new_root"] if j == col_idx else roots[j]
                got, _ = mgr.eval_root(root, r)
                want = table[r][j] ^ (1 if (r == row_idx and j == col_idx) else 0)
                assert got == want

        # Reachable node count is canonical across isolated/shared managers.
        isolated = gr.BDDManager(n_vars)
        iso_roots = isolated.build_table(cols)
        shared = gr.BDDManager(n_vars)
        other_cols = [tuple(1 - b for b in col) for col in cols]
        shared.build_table(other_cols)
        shared_roots = shared.build_table(cols)
        assert (
            isolated.program_bits(iso_roots)["reachable_nodes"]
            == shared.program_bits(shared_roots)["reachable_nodes"]
        )
        for r in range(rows):
            vals, _ = shared.eval_roots(shared_roots, r)
            assert list(vals) == table[r]

    # build_column is declared for the canonical contiguous variable order.
    mgr = gr.BDDManager(2, order=(0, 1))
    try:
        mgr.build_column([0, 1, 1, 0])
    except NotImplementedError:
        pass
    else:
        raise AssertionError("non-default variable order should not build columns")


def test_no_expansion_operations_on_large_repeated_string() -> None:
    length = 1 << 14
    zeros = [0] * length
    slp = gr.SLP.from_repair(zeros, 2)
    assert slp.total_length == length
    assert len(slp.rules) == 14
    got, visits = slp.symbol_at(12345)
    assert got == 0 and visits <= 14
    sliced, slice_visits = slp.slice_symbols(10000, 50)
    assert sliced == [0] * 50 and slice_visits < length
    updated = slp.update_symbol(12345, 1)
    assert updated["path_depth"] == 14
    assert updated["new_slp"].symbol_at(12345)[0] == 1
    assert updated["new_slp"].symbol_at(12344)[0] == 0
    assert updated["new_slp"].slice_symbols(12340, 10)[0] == [
        0, 0, 0, 0, 0, 1, 0, 0, 0, 0
    ]
    assert gr.slp_equal_exact(slp, updated["new_slp"])["equal"] is False

    # Different structural grammar (4-ary balanced tree) for the same string.
    rules = [(0, 0, 0, 0)]
    for _ in range(6):
        child = 2 + len(rules) - 1
        rules.append((child, child, child, child))
    alt = gr.SLP.from_rules(2, rules, 2 + len(rules) - 1)
    assert alt.total_length == length
    eq = gr.slp_equal_exact(slp, alt)
    assert eq["equal"] is True
    assert eq["calls"] < length

    dag = gr.BlockDAG.build(zeros)
    assert dag.internal_count() == 14
    assert dag.symbol_at(12345) == (0, 14)
    assert dag.slice_symbols(10000, 5)[0] == [0] * 5
    dag_upd = dag.update_bit(12345, 1)
    assert dag_upd["nodes_added"] == 14
    assert dag.symbol_at(12345)[0] == 1
    copy = gr.BlockDAG.build(zeros)
    assert dag.equal_exact(copy)["equal"] is False

    n_vars = 14
    rows = 1 << n_vars
    parity_col = tuple(i.bit_count() & 1 for i in range(rows))
    mgr = gr.BDDManager(n_vars)
    root = mgr.build_column(parity_col)
    pb = mgr.program_bits([root])
    assert pb["reachable_nodes"] <= 2 * n_vars
    assert mgr.eval_root(root, 12345)[0] == ((12345).bit_count() & 1)
    flip = mgr.flip_assignment(root, 12345)
    assert flip["visits"] == n_vars + 1
    assert flip["nodes_added"] <= n_vars
    assert mgr.eval_root(flip["new_root"], 12345)[0] == 1 - ((12345).bit_count() & 1)
    assert mgr.eval_root(flip["new_root"], 12344)[0] == ((12344).bit_count() & 1)


def test_results_exact_sizes_ratios_and_accounting_consistency() -> None:
    results = _load_results()
    assert results["all_rule_scan_open_w2h2"]["summary"]["case_count"] == 256
    assert results["all_rule_scan_ring_N3h2"]["summary"]["case_count"] == 256
    assert results["heldout_open_rectangle"]["summary"]["case_count"] == 64
    assert results["heldout_ring_spacetime"]["summary"]["case_count"] == 80
    assert results["heldout_combined_summary"]["case_count"] == 144
    for name in (
        "all_rule_scan_open_w2h2",
        "all_rule_scan_ring_N3h2",
        "heldout_open_rectangle",
        "heldout_ring_spacetime",
    ):
        assert results[name]["summary"]["all_exact"] is True
    assert results["heldout_combined_summary"]["all_exact"] is True

    records = list(_iter_records(results))
    assert len(records) == 256 + 256 + 64 + 80
    for rec in records:
        n_vars = None
        n_outputs = None
        payload = int(rec["payload_bits"])
        relation = int(rec["relation_bits"])
        assert payload > 0 and relation > 0
        assert rec["exact"]["all"] is True
        assert set(rec["program_bits"]) == set(REP_ORDER)
        assert all(int(rec["program_bits"][rep]) > 0 for rep in REP_ORDER)
        best = min(int(rec["program_bits"][rep]) for rep in REP_ORDER)
        assert int(rec["best_program_bits"]) == best
        assert rec["best_rep"] in rec["tied_best_reps"]
        assert int(rec["program_bits"][rec["best_rep"]]) == best

        # Recover n_vars/n_outputs from shape or case metadata.
        if rec.get("kind") == "open_rectangle_transducer":
            w, h = int(rec["shape"]["w"]), int(rec["shape"]["h"])
            n_vars, n_outputs = w + 2 * h, w + 2 * h
        elif rec.get("kind") == "closed_ring_spacetime":
            n, h = int(rec["shape"]["w"]), int(rec["shape"]["h"])
            n_vars, n_outputs = n, (h + 1) * n
        if n_vars is not None:
            rows = 1 << n_vars
            assert payload == rows * n_outputs
            assert relation == rows * (n_vars + n_outputs)
            assert int(rec["metadata_bits"]) == gr.table_metadata_bits(
                n_vars, n_outputs
            )
            assert int(rec["materialized_encoder_table_bits"]) == (
                gr.materialized_encoder_table_bits(rows, payload)
            )

        query = rec["query_ops"]
        assert query["query_exact"] is True
        assert int(query["explicit_row_bit_reads"]) == payload
        for rep in REP_ORDER:
            if rep in ("bit_slp", "token_slp"):
                total = int(query[rep]["total_rule_visits"])
                max_row = int(query[rep]["max_per_row"])
            else:
                total = int(query[rep]["total_node_visits"])
                max_row = int(query[rep]["max_per_row"])
            assert total >= max_row >= 0

        if "accounting" in rec:
            acc = rec["accounting"]
            meta = int(acc["metadata_bits"])
            enc = int(acc["materialized_encoder_table_bits"])
            assert meta == int(rec["metadata_bits"])
            assert enc == int(rec["materialized_encoder_table_bits"])
            assert int(acc["dense_explicit_total_bits"]) == payload + meta
            assert int(acc["dictionary_explicit_total_bits"]) == relation + meta
            for rep in REP_ORDER:
                info = acc["representations"][rep]
                bits = int(rec["program_bits"][rep])
                assert int(info["program_bits"]) == bits
                assert Fraction(info["payload_over_program"]["exact"]) == Fraction(
                    payload, bits
                )
                assert int(info["encoder_inclusive_total_bits"]) == bits + meta + enc
                assert Fraction(
                    info["dense_explicit_over_encoder_inclusive"]["exact"]
                ) == Fraction(payload + meta, bits + meta + enc)
                assert Fraction(
                    info["dictionary_explicit_over_encoder_inclusive"]["exact"]
                ) == Fraction(relation + meta, bits + meta + enc)

    # Recompute aggregate totals/counts from records and compare to summaries.
    for name, subset in (
        ("all_rule_scan_open_w2h2", results["all_rule_scan_open_w2h2"]["records"]),
        ("all_rule_scan_ring_N3h2", results["all_rule_scan_ring_N3h2"]["records"]),
        ("heldout_open_rectangle", results["heldout_open_rectangle"]["cases"]),
        ("heldout_ring_spacetime", results["heldout_ring_spacetime"]["cases"]),
    ):
        summary = results[name]["summary"]
        total_payload = sum(int(r["payload_bits"]) for r in subset)
        assert int(summary["total_payload_bits"]) == total_payload
        for rep in REP_ORDER:
            total_prog = sum(int(r["program_bits"][rep]) for r in subset)
            st = summary["representations"][rep]
            assert int(st["total_program_bits"]) == total_prog
            assert Fraction(st["aggregate_payload_over_program"]["exact"]) == Fraction(
                total_payload, total_prog
            )
            below = sum(
                1
                for r in subset
                if int(r["program_bits"][rep]) < int(r["payload_bits"])
            )
            assert int(st["count_program_strictly_below_payload"]) == below
        best_counts = {rep: 0 for rep in REP_ORDER}
        for r in subset:
            best_counts[r["best_rep"]] += 1
        assert summary["best"]["selected_rep_counts"] == best_counts
        q = summary["query_operation_totals"]
        assert int(q["explicit_row_bit_reads"]) == total_payload
        for rep in REP_ORDER:
            if rep in ("bit_slp", "token_slp"):
                expected = sum(
                    int(r["query_ops"][rep]["total_rule_visits"]) for r in subset
                )
            else:
                expected = sum(
                    int(r["query_ops"][rep]["total_node_visits"]) for r in subset
                )
            assert int(q[rep]) == expected


def test_specific_heldout_ratios_equality_update_and_encoder_accounting() -> None:
    results = _load_results()
    open_summary = results["heldout_open_rectangle"]["summary"]
    assert open_summary["best"]["selected_rep_counts"]["bdd"] == 64
    assert (
        open_summary["best"]["aggregate_payload_over_best_program"]["exact"]
        == "142336/25423"
    )
    assert open_summary["best"]["max_payload_over_best_program"]["exact"] == "10240/81"
    assert open_summary["best"]["min_payload_over_best_program"]["exact"] == "896/549"
    assert open_summary["representations"]["bdd"][
        "count_program_strictly_below_payload"
    ] == 64
    assert open_summary["representations"]["bit_slp"][
        "count_program_strictly_below_payload"
    ] == 19
    assert open_summary["representations"]["token_slp"][
        "count_program_strictly_below_payload"
    ] == 42
    assert open_summary["representations"]["block_dag"][
        "count_program_strictly_below_payload"
    ] == 21

    ring_summary = results["heldout_ring_spacetime"]["summary"]
    assert ring_summary["best"]["selected_rep_counts"] == {
        "bit_slp": 0,
        "token_slp": 53,
        "block_dag": 0,
        "bdd": 27,
    }
    assert (
        ring_summary["best"]["aggregate_payload_over_best_program"]["exact"]
        == "8704/7819"
    )
    assert ring_summary["best"]["max_payload_over_best_program"]["exact"] == "16/3"
    assert ring_summary["best"]["min_payload_over_best_program"]["exact"] == "24/29"

    open_scan_summary = results["all_rule_scan_open_w2h2"]["summary"]
    assert open_scan_summary["best"]["selected_rep_counts"]["bdd"] == 256
    assert (
        open_scan_summary["best"]["aggregate_payload_over_best_program"]["exact"]
        == "6144/4039"
    )
    assert open_scan_summary["representations"]["bdd"][
        "count_program_strictly_below_payload"
    ] == 244
    assert open_scan_summary["representations"]["token_slp"][
        "count_program_strictly_below_payload"
    ] == 54
    assert open_scan_summary["representations"]["bit_slp"][
        "count_program_strictly_below_payload"
    ] == 6
    assert open_scan_summary["representations"]["block_dag"][
        "count_program_strictly_below_payload"
    ] == 4

    ring_scan_summary = results["all_rule_scan_ring_N3h2"]["summary"]
    assert ring_scan_summary["best"]["selected_rep_counts"] == {
        "bit_slp": 0,
        "token_slp": 245,
        "block_dag": 0,
        "bdd": 11,
    }
    assert (
        ring_scan_summary["best"]["aggregate_payload_over_best_program"]["exact"]
        == "1024/1391"
    )

    # Interface/encoder accounting reverses dense-array compression verdicts.
    ia = open_summary["interface_encoder_accounting"]
    assert ia["count_best_program_below_payload_dense"] == 64
    assert ia["count_encoder_inclusive_below_dense_explicit"] == 0
    assert ia["count_encoder_inclusive_below_dictionary_explicit"] == 60
    assert ia["aggregate_dense_explicit_over_encoder_inclusive"]["exact"] == (
        "142880/228719"
    )
    assert ia["aggregate_dictionary_explicit_over_encoder_inclusive"]["exact"] == (
        "285216/228719"
    )
    assert open_scan_summary["interface_encoder_accounting"][
        "count_encoder_inclusive_below_dense_explicit"
    ] == 0
    assert open_scan_summary["interface_encoder_accounting"][
        "count_encoder_inclusive_below_dictionary_explicit"
    ] == 75

    cases = (
        results["heldout_open_rectangle"]["cases"]
        + results["heldout_ring_spacetime"]["cases"]
    )
    for case in cases:
        eq = case["equality"]
        assert eq["bit_slp_alt_tie"]["equal"] is True
        assert eq["token_slp_alt_tie"]["equal"] is True
        assert eq["block_dag_copy"]["equal"] is True
        assert eq["bit_slp_perturbed"]["equal"] is False
        assert eq["block_dag_perturbed"]["equal"] is False
        assert eq["bdd_copy"]["equal"] is True
        assert eq["bdd_perturbed"]["equal"] is False
        assert eq["bdd_copy"]["canonical_root_id_equality"] is True
        assert eq["bdd_copy"]["root_comparisons"] == int(
            case["program_details"]["bdd"]["root_equality_checks"]
        )
        assert eq["bdd_perturbed"]["evaluation_crosscheck_exact"] is True

        upd = case["update"]
        assert upd["bit_slp"]["expansion_exact"] is True
        assert upd["token_slp"]["expansion_exact"] is True
        assert upd["block_dag"]["expansion_exact"] is True
        assert upd["bdd"]["evaluation_verified_exact"] is True
        assert upd["bit_slp"]["rules_added"] >= 1
        assert upd["token_slp"]["rules_added"] >= 1
        assert upd["block_dag"]["nodes_added"] >= 1
        assert upd["bdd"]["manager_nodes_added"] >= 1
        assert upd["bit_slp"]["rules_after_compaction"] >= 1
        assert (
            upd["bit_slp"]["program_bits_compacted"]
            <= upd["bit_slp"]["program_bits_retained"]
        )
        assert (
            upd["token_slp"]["program_bits_compacted"]
            <= upd["token_slp"]["program_bits_retained"]
        )

    # Recompute one detailed held-out case deterministically from the module.
    table = cd.open_rectangle_table(3, 3, 2)
    recomputed, _ = run_all.detailed_record(
        table, "open_rule3_w3_h2", query_repeats=1, slp_update_repeats=1,
        data_timing={"table": 0.0},
    )
    stored = next(
        c for c in results["heldout_open_rectangle"]["cases"]
        if c["case_id"] == "open_rule3_w3_h2"
    )
    for key in ("program_bits", "accounting", "query_ops", "equality", "update", "structure"):
        assert recomputed[key] == stored[key], key

    # Recompute one compact all-rule scan case.
    table2 = cd.open_rectangle_table(30, 2, 2)
    recomputed2 = run_all.compact_record(table2)
    stored2 = next(
        r for r in results["all_rule_scan_open_w2h2"]["records"] if r["rule"] == 30
    )
    assert recomputed2 == stored2

    table3 = cd.ring_spacetime_table(30, 3, 2)
    recomputed3 = run_all.compact_record(table3)
    stored3 = next(
        r for r in results["all_rule_scan_ring_N3h2"]["records"] if r["rule"] == 30
    )
    assert recomputed3 == stored3
