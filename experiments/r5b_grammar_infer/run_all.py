"""Deterministic generator for Round 5B lane 8 (automatic grammar inference).

Generates:
  * ``data/results.json``: deterministic exact sizes, ratios, equality/query/
    update operation counts, and interface/encoder accounting for finite CA
    open-rectangle transducers and closed-ring spacetime ensemble tables.
  * ``data/timings.json``: machine-dependent wall-clock timings, explicitly
    excluded from the deterministic manifest (timings vary across machines).
  * ``data/manifest.json``: SHA-256 of results and lane source files plus the
    declared parameter/split record.

Reproduction (from repository root):
    python3 -m experiments.r5b_grammar_infer.run_all
"""

from __future__ import annotations

import hashlib
import json
import platform
import time
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from experiments.r5b_grammar_infer import ca_data as cd
from experiments.r5b_grammar_infer import grammar as gr

LANE_DIR = Path(__file__).resolve().parent
DATA_DIR = LANE_DIR / "data"

# ---------------------------------------------------------------------------
# Declared deterministic splits and benchmark parameters
# ---------------------------------------------------------------------------

ALL_RULES: List[int] = list(range(256))
DEV_RULES: List[int] = [r for r in range(256) if r % 16 == 0]
HELDOUT_RULES: List[int] = [r for r in range(256) if r % 16 == 3]

# Sizes are split into development/sanity and held-out evaluation shapes.
DEV_OPEN_SHAPES: List[Tuple[int, int]] = [(2, 1), (2, 2), (2, 3)]
HELDOUT_OPEN_SHAPES: List[Tuple[int, int]] = [(3, 2), (3, 3), (4, 2), (2, 4)]
DEV_RING_SHAPES: List[Tuple[int, int]] = [(3, 1), (3, 2)]
HELDOUT_RING_SHAPES: List[Tuple[int, int]] = [
    (4, 2),
    (4, 3),
    (5, 2),
    (5, 3),
    (6, 2),
]

REP_ORDER: Tuple[str, ...] = ("bit_slp", "token_slp", "block_dag", "bdd")
QUERY_REPEATS: int = 10
SLP_UPDATE_REPEATS: int = 100


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _fraction_dict(value: Fraction) -> Dict[str, str]:
    return {
        "exact": f"{value.numerator}/{value.denominator}",
        "decimal": f"{float(value):.6f}",
    }


def _best_rep(program_bits: Dict[str, int]) -> Tuple[str, List[str]]:
    best = min(program_bits[rep] for rep in REP_ORDER)
    tied = [rep for rep in REP_ORDER if program_bits[rep] == best]
    return tied[0], tied


# ---------------------------------------------------------------------------
# Representation construction
# ---------------------------------------------------------------------------


def build_representations(
    table: cd.BinaryTable, timing: Dict[str, float] | None = None
) -> Dict[str, object]:
    """Build all four exact representations for one table."""
    flat = table.flat_bits()
    rows = table.rows
    t0 = time.perf_counter()
    bit_slp = gr.SLP.from_repair(flat, 2, terminal_width=1)
    t1 = time.perf_counter()
    token_slp = gr.SLP.from_repair(
        rows, 1 << table.n_outputs, terminal_width=table.n_outputs
    )
    t2 = time.perf_counter()
    block_dag = gr.BlockDAG.build(flat)
    t3 = time.perf_counter()
    mgr = gr.BDDManager(table.n_vars)
    roots = mgr.build_table(table.columns())
    t4 = time.perf_counter()
    if timing is not None:
        timing["bit_slp"] = t1 - t0
        timing["token_slp"] = t2 - t1
        timing["block_dag"] = t3 - t2
        timing["bdd"] = t4 - t3
        timing["total_build"] = t4 - t0
    return {
        "flat": flat,
        "bit_slp": bit_slp,
        "token_slp": token_slp,
        "block_dag": block_dag,
        "bdd_manager": mgr,
        "bdd_roots": roots,
    }


def _row_bits(token: int, n_outputs: int) -> List[int]:
    return [(token >> j) & 1 for j in range(n_outputs)]


def verify_and_query_ops(
    table: cd.BinaryTable, reps: Dict[str, object]
) -> Dict[str, object]:
    """Verify expansions/queries exactly and return exact operation counts."""
    flat = reps["flat"]
    bit_slp: gr.SLP = reps["bit_slp"]
    token_slp: gr.SLP = reps["token_slp"]
    block_dag: gr.BlockDAG = reps["block_dag"]
    mgr: gr.BDDManager = reps["bdd_manager"]
    roots: Tuple[int, ...] = reps["bdd_roots"]

    assertions = {
        "bit_slp_expansion_exact": list(bit_slp.expand()) == list(flat),
        "token_slp_expansion_exact": list(token_slp.expand()) == list(table.rows),
        "block_dag_expansion_exact": list(block_dag.expand()) == list(flat),
    }
    if not all(assertions.values()):
        raise AssertionError(f"representation reconstruction failed: {assertions}")

    rows = table.num_rows
    n_outputs = table.n_outputs
    bit_total = bit_max = 0
    tok_total = tok_max = 0
    dag_total = dag_max = 0
    bdd_total = bdd_max = 0
    for r in range(rows):
        want = _row_bits(table.rows[r], n_outputs)
        got, visits = bit_slp.slice_symbols(r * n_outputs, n_outputs)
        if got != want:
            raise AssertionError(f"bit SLP query mismatch at row {r}")
        bit_total += visits
        bit_max = max(bit_max, visits)
        tok_val, tok_visits = token_slp.symbol_at(r)
        if tok_val != table.rows[r]:
            raise AssertionError(f"token SLP query mismatch at row {r}")
        tok_total += tok_visits
        tok_max = max(tok_max, tok_visits)
        got_dag, dag_visits = block_dag.slice_symbols(r * n_outputs, n_outputs)
        if got_dag != want:
            raise AssertionError(f"block DAG query mismatch at row {r}")
        dag_total += dag_visits
        dag_max = max(dag_max, dag_visits)
        got_bdd, bdd_visits = mgr.eval_roots(roots, r)
        if list(got_bdd) != want:
            raise AssertionError(f"BDD query mismatch at row {r}")
        bdd_total += bdd_visits
        bdd_max = max(bdd_max, bdd_visits)

    return {
        "query_exact": True,
        "explicit_row_reads": rows,
        "explicit_row_bit_reads": rows * n_outputs,
        "bit_slp": {
            "total_rule_visits": bit_total,
            "max_per_row": bit_max,
            "implementation": "SLP.slice_symbols(row*n_outputs, n_outputs)",
        },
        "token_slp": {
            "total_rule_visits": tok_total,
            "max_per_row": tok_max,
            "implementation": "SLP.symbol_at(row)",
        },
        "block_dag": {
            "total_node_visits": dag_total,
            "max_per_row": dag_max,
            "implementation": "BlockDAG.slice_symbols(row*n_outputs, n_outputs)",
        },
        "bdd": {
            "total_node_visits": bdd_total,
            "max_per_row": bdd_max,
            "implementation": "BDDManager.eval_roots(roots, row)",
        },
    }


def accounting_for(
    table: cd.BinaryTable, program_bits: Dict[str, int]
) -> Dict[str, object]:
    metadata_bits = gr.table_metadata_bits(table.n_vars, table.n_outputs)
    encoder_bits = gr.materialized_encoder_table_bits(
        table.num_rows, table.payload_bits
    )
    dense_explicit = table.payload_bits + metadata_bits
    dictionary_explicit = table.relation_bits + metadata_bits
    reps: Dict[str, object] = {}
    for rep in REP_ORDER:
        bits = program_bits[rep]
        reps[rep] = {
            "program_bits": bits,
            "payload_over_program": gr.exact_ratio(table.payload_bits, bits),
            "dense_total_bits": bits + metadata_bits,
            "payload_plus_meta_over_program_plus_meta": gr.exact_ratio(
                dense_explicit, bits + metadata_bits
            ),
            "encoder_inclusive_total_bits": bits + metadata_bits + encoder_bits,
            "dense_explicit_over_encoder_inclusive": gr.exact_ratio(
                dense_explicit, bits + metadata_bits + encoder_bits
            ),
            "dictionary_explicit_over_encoder_inclusive": gr.exact_ratio(
                dictionary_explicit, bits + metadata_bits + encoder_bits
            ),
        }
    return {
        "metadata_bits": metadata_bits,
        "materialized_encoder_table_bits": encoder_bits,
        "dense_explicit_total_bits": dense_explicit,
        "dictionary_explicit_total_bits": dictionary_explicit,
        "representations": reps,
    }


# ---------------------------------------------------------------------------
# Compact records (all-rule scans) and detailed records (held-out cases)
# ---------------------------------------------------------------------------


def compact_record(table: cd.BinaryTable) -> Dict[str, object]:
    reps = build_representations(table)
    query_ops = verify_and_query_ops(table, reps)
    bit_slp: gr.SLP = reps["bit_slp"]
    token_slp: gr.SLP = reps["token_slp"]
    block_dag: gr.BlockDAG = reps["block_dag"]
    mgr: gr.BDDManager = reps["bdd_manager"]
    roots: Tuple[int, ...] = reps["bdd_roots"]
    sp = bit_slp.program_bits()
    tp = token_slp.program_bits()
    dp = block_dag.program_bits()
    bp = mgr.program_bits(roots)
    program_bits = {
        "bit_slp": sp["program_bits"],
        "token_slp": tp["program_bits"],
        "block_dag": dp["program_bits"],
        "bdd": bp["program_bits"],
    }
    best_rep, tied = _best_rep(program_bits)
    return {
        "rule": table.rule,
        "shape": {"w": table.w, "h": table.h},
        "kind": table.kind,
        "payload_bits": table.payload_bits,
        "relation_bits": table.relation_bits,
        "metadata_bits": gr.table_metadata_bits(table.n_vars, table.n_outputs),
        "materialized_encoder_table_bits": gr.materialized_encoder_table_bits(
            table.num_rows, table.payload_bits
        ),
        "program_bits": program_bits,
        "best_rep": best_rep,
        "tied_best_reps": tied,
        "best_program_bits": program_bits[best_rep],
        "exact": {
            "bit_slp": True,
            "token_slp": True,
            "block_dag": True,
            "bdd_eval": True,
            "all": True,
        },
        "structure": {
            "bit_slp_rules": sp["rule_count"],
            "bit_slp_max_depth": sp["max_depth"],
            "token_slp_rules": tp["rule_count"],
            "block_dag_internal_nodes": dp["internal_nodes"],
            "bdd_reachable_nodes": bp["reachable_nodes"],
            "bdd_variable_order": bp["variable_order"],
        },
        "query_ops": query_ops,
    }


def detailed_record(
    table: cd.BinaryTable,
    case_id: str,
    query_repeats: int,
    slp_update_repeats: int,
    data_timing: Dict[str, float],
) -> Tuple[Dict[str, object], Dict[str, object]]:
    rep_timing: Dict[str, float] = {}
    reps = build_representations(table, timing=rep_timing)
    query_ops = verify_and_query_ops(table, reps)

    flat: Tuple[int, ...] = reps["flat"]
    bit_slp: gr.SLP = reps["bit_slp"]
    token_slp: gr.SLP = reps["token_slp"]
    block_dag: gr.BlockDAG = reps["block_dag"]
    mgr: gr.BDDManager = reps["bdd_manager"]
    roots: Tuple[int, ...] = reps["bdd_roots"]

    sp = bit_slp.program_bits()
    tp = token_slp.program_bits()
    dp = block_dag.program_bits()
    bp = mgr.program_bits(roots)
    program_bits = {
        "bit_slp": sp["program_bits"],
        "token_slp": tp["program_bits"],
        "block_dag": dp["program_bits"],
        "bdd": bp["program_bits"],
    }
    best_rep, tied = _best_rep(program_bits)
    accounting = accounting_for(table, program_bits)

    # ---------------- deterministic equality checks -----------------------
    mid_pos = len(flat) // 2
    new_bit = 1 - flat[mid_pos]
    perturbed_flat = list(flat)
    perturbed_flat[mid_pos] = new_bit
    perturbed_flat_t = tuple(perturbed_flat)

    bit_alt = gr.SLP.from_repair(flat, 2, tie="lexmax", terminal_width=1)
    if list(bit_alt.expand()) != list(flat):
        raise AssertionError("lexmax bit SLP reconstruction failed")
    eq_bit_alt = gr.slp_equal_exact(bit_slp, bit_alt)
    if not eq_bit_alt["equal"]:
        raise AssertionError("exact equality failed for identical bit sequence")

    token_alt = gr.SLP.from_repair(
        table.rows,
        1 << table.n_outputs,
        tie="lexmax",
        terminal_width=table.n_outputs,
    )
    if list(token_alt.expand()) != list(table.rows):
        raise AssertionError("lexmax token SLP reconstruction failed")
    eq_token_alt = gr.slp_equal_exact(token_slp, token_alt)
    if not eq_token_alt["equal"]:
        raise AssertionError("exact equality failed for identical token sequence")

    bit_perturbed_slp = gr.SLP.from_repair(
        perturbed_flat_t, 2, terminal_width=1
    )
    eq_bit_perturbed = gr.slp_equal_exact(bit_slp, bit_perturbed_slp)
    if eq_bit_perturbed["equal"]:
        raise AssertionError("exact equality failed to detect one-bit difference")

    dag_copy = gr.BlockDAG.build(flat)
    eq_dag_copy = block_dag.equal_exact(dag_copy)
    if not eq_dag_copy["equal"]:
        raise AssertionError("BlockDAG exact equality failed on identical strings")
    dag_perturbed = gr.BlockDAG.build(perturbed_flat_t)
    eq_dag_perturbed = block_dag.equal_exact(dag_perturbed)
    if eq_dag_perturbed["equal"]:
        raise AssertionError("BlockDAG equality failed to detect one-bit difference")

    roots_copy = mgr.build_table(table.columns())
    eq_bdd_copy = gr.bdd_roots_equal(mgr, roots, roots_copy)
    if not eq_bdd_copy["equal"]:
        raise AssertionError("BDD canonical root equality failed on copy")

    mid_row = table.num_rows // 2
    pert_cols = [list(col) for col in table.columns()]
    pert_cols[0][mid_row] ^= 1
    pert_roots = mgr.build_table([tuple(col) for col in pert_cols])
    eq_bdd_perturbed = gr.bdd_roots_equal(mgr, roots, pert_roots)
    if eq_bdd_perturbed["equal"]:
        raise AssertionError("BDD canonical root equality failed to detect change")
    # Explicit exact-domain check that original roots != perturbed roots and
    # that root equality matches evaluation on the full domain.
    if gr.bdd_roots_equal_by_evaluation(mgr, roots, pert_roots):
        raise AssertionError("BDD root equality/evaluation cross-check failed")
    for r in range(table.num_rows):
        vals, _ = mgr.eval_roots(roots, r)
        pvals, _ = mgr.eval_roots(pert_roots, r)
        want = list(_row_bits(table.rows[r], table.n_outputs))
        if r == mid_row:
            want[0] ^= 1
        if list(pvals) != want or (r != mid_row and list(vals) != want):
            raise AssertionError("BDD perturbation evaluation verification failed")

    equality = {
        "bit_slp_alt_tie": {
            **eq_bit_alt,
            "alt_program_bits": bit_alt.program_bits()["program_bits"],
            "expanded_length": len(flat),
        },
        "token_slp_alt_tie": {
            **eq_token_alt,
            "alt_program_bits": token_alt.program_bits()["program_bits"],
            "expanded_length": len(table.rows),
        },
        "block_dag_copy": {
            **eq_dag_copy,
            "expanded_length": len(flat),
        },
        "bit_slp_perturbed": {
            **eq_bit_perturbed,
            "perturbed_position": mid_pos,
            "expanded_length": len(flat),
        },
        "block_dag_perturbed": {
            **eq_dag_perturbed,
            "perturbed_position": mid_pos,
            "expanded_length": len(flat),
        },
        "bdd_copy": {
            **eq_bdd_copy,
            "canonical_root_id_equality": True,
        },
        "bdd_perturbed": {
            **eq_bdd_perturbed,
            "changed_column": 0,
            "changed_row": mid_row,
            "canonical_root_id_equality": True,
            "evaluation_crosscheck_exact": True,
        },
    }

    # ---------------- deterministic update checks -------------------------
    # Bit SLP: path-copy point update of the mid flat bit.
    bit_update = bit_slp.update_symbol(mid_pos, new_bit)
    bit_updated_slp: gr.SLP = bit_update["new_slp"]
    if list(bit_updated_slp.expand()) != perturbed_flat:
        raise AssertionError("bit SLP point update expansion mismatch")
    bit_updated_compacted = bit_updated_slp.compacted()
    if list(bit_updated_compacted.expand()) != perturbed_flat:
        raise AssertionError("bit SLP compacted update expansion mismatch")
    bit_reachable_rules = len(bit_updated_compacted.rules)

    # Token SLP: path-copy point update of the mid row token (flip bit 0).
    old_token = table.rows[mid_row]
    new_token = old_token ^ 1
    token_update = token_slp.update_symbol(mid_row, new_token)
    token_updated_slp: gr.SLP = token_update["new_slp"]
    expected_rows = list(table.rows)
    expected_rows[mid_row] = new_token
    if list(token_updated_slp.expand()) != expected_rows:
        raise AssertionError("token SLP point update expansion mismatch")
    token_updated_compacted = token_updated_slp.compacted()
    if list(token_updated_compacted.expand()) != expected_rows:
        raise AssertionError("token SLP compacted update expansion mismatch")

    # BlockDAG: fresh DAG path update of the same mid bit.
    dag_update = gr.BlockDAG.build(flat)
    dag_update_stats = dag_update.update_bit(mid_pos, new_bit)
    if list(dag_update.expand()) != perturbed_flat:
        raise AssertionError("BlockDAG point update expansion mismatch")

    # BDD: flip one output-column truth-table entry via path-copy on a fresh
    # isolated manager so manager_nodes_added reflects this table only.
    mgr_update = gr.BDDManager(table.n_vars)
    roots_update = mgr_update.build_table(table.columns())
    bdd_flip = mgr_update.flip_assignment(roots_update[0], mid_row)
    new_roots = (bdd_flip["new_root"],) + tuple(roots_update[1:])
    if mgr_update.eval_root(new_roots[0], mid_row)[0] != (table.rows[mid_row] & 1) ^ 1:
        raise AssertionError("BDD flip root target mismatch")
    for r in range(table.num_rows):
        vals, _ = mgr_update.eval_roots(new_roots, r)
        want = list(_row_bits(table.rows[r], table.n_outputs))
        if r == mid_row:
            want[0] ^= 1
        if list(vals) != want:
            raise AssertionError("BDD flip root evaluation mismatch")
    bdd_updated_pb = mgr_update.program_bits(new_roots)

    update = {
        "bit_slp": {
            "changed": bool(bit_update["changed"]),
            "position": mid_pos,
            "new_bit": new_bit,
            "path_depth": int(bit_update["path_depth"]),
            "rules_added": int(bit_update["rules_added"]),
            "rules_before": len(bit_slp.rules),
            "rules_retained": len(bit_updated_slp.rules),
            "rules_after_compaction": bit_reachable_rules,
            "program_bits_retained": bit_updated_slp.program_bits()["program_bits"],
            "program_bits_compacted": bit_updated_compacted.program_bits()[
                "program_bits"
            ],
            "expansion_exact": True,
        },
        "token_slp": {
            "changed": bool(token_update["changed"]),
            "row": mid_row,
            "old_token": old_token,
            "new_token": new_token,
            "path_depth": int(token_update["path_depth"]),
            "rules_added": int(token_update["rules_added"]),
            "rules_before": len(token_slp.rules),
            "rules_retained": len(token_updated_slp.rules),
            "rules_after_compaction": len(token_updated_compacted.rules),
            "program_bits_retained": token_updated_slp.program_bits()[
                "program_bits"
            ],
            "program_bits_compacted": token_updated_compacted.program_bits()[
                "program_bits"
            ],
            "expansion_exact": True,
        },
        "block_dag": {
            "changed": bool(dag_update_stats["changed"]),
            "position": mid_pos,
            "new_bit": new_bit,
            "path_visits": int(dag_update_stats["path_depth"]),
            "nodes_added": int(dag_update_stats["nodes_added"]),
            "total_internal_nodes": int(dag_update_stats["total_internal_nodes"]),
            "reachable_internal_nodes": int(
                dag_update_stats["reachable_internal_nodes"]
            ),
            "dead_internal_nodes": int(dag_update_stats["dead_internal_nodes"]),
            "expansion_exact": True,
        },
        "bdd": {
            "changed": True,
            "column": 0,
            "row": mid_row,
            "visits": int(bdd_flip["visits"]),
            "manager_nodes_added": int(bdd_flip["nodes_added"]),
            "reachable_nodes_after": int(bdd_updated_pb["reachable_nodes"]),
            "program_bits_after": int(bdd_updated_pb["program_bits"]),
            "evaluation_verified_exact": True,
        },
    }

    # ---------------- timings (machine-dependent, separate file) ----------
    qrep = query_repeats
    n_rows = table.num_rows
    n_out = table.n_outputs
    t0 = time.perf_counter()
    acc = 0
    for _ in range(qrep):
        for r in range(n_rows):
            acc ^= table.rows[r]
    t_explicit = time.perf_counter() - t0
    t0 = time.perf_counter()
    acc = 0
    for _ in range(qrep):
        for r in range(n_rows):
            vals, _ = bit_slp.slice_symbols(r * n_out, n_out)
            acc += vals[0]
    t_bit_slp = time.perf_counter() - t0
    t0 = time.perf_counter()
    acc = 0
    for _ in range(qrep):
        for r in range(n_rows):
            val, _ = token_slp.symbol_at(r)
            acc += val
    t_token_slp = time.perf_counter() - t0
    t0 = time.perf_counter()
    acc = 0
    for _ in range(qrep):
        for r in range(n_rows):
            vals, _ = block_dag.slice_symbols(r * n_out, n_out)
            acc += vals[0]
    t_block_dag = time.perf_counter() - t0
    t0 = time.perf_counter()
    acc = 0
    for _ in range(qrep):
        for r in range(n_rows):
            vals, _ = mgr.eval_roots(roots, r)
            acc += vals[0]
    t_bdd = time.perf_counter() - t0

    t0 = time.perf_counter()
    total_added = 0
    for _ in range(slp_update_repeats):
        res = bit_slp.update_symbol(mid_pos, new_bit)
        total_added += res["rules_added"]
    t_bit_update = time.perf_counter() - t0
    t0 = time.perf_counter()
    total_added = 0
    for _ in range(slp_update_repeats):
        res = token_slp.update_symbol(mid_row, new_token)
        total_added += res["rules_added"]
    t_token_update = time.perf_counter() - t0

    dag_update_timer = gr.BlockDAG.build(flat)
    t0 = time.perf_counter()
    dag_update_timer.update_bit(mid_pos, new_bit)
    t_dag_update = time.perf_counter() - t0

    mgr_update_timer = gr.BDDManager(table.n_vars)
    timer_roots = mgr_update_timer.build_table(table.columns())
    t0 = time.perf_counter()
    mgr_update_timer.flip_assignment(timer_roots[0], mid_row)
    t_bdd_update = time.perf_counter() - t0

    timing = {
        "data_table_seconds": data_timing.get("table", 0.0),
        "inference_seconds": rep_timing,
        "query_seconds": {
            "repeats": qrep,
            "explicit": t_explicit,
            "bit_slp": t_bit_slp,
            "token_slp": t_token_slp,
            "block_dag": t_block_dag,
            "bdd": t_bdd,
        },
        "update_seconds": {
            "slp_repeats": slp_update_repeats,
            "bit_slp_total": t_bit_update,
            "bit_slp_per_op": t_bit_update / slp_update_repeats,
            "token_slp_total": t_token_update,
            "token_slp_per_op": t_token_update / slp_update_repeats,
            "block_dag_single": t_dag_update,
            "bdd_single": t_bdd_update,
        },
    }

    record = {
        "case_id": case_id,
        "kind": table.kind,
        "rule": table.rule,
        "shape": {"w": table.w, "h": table.h},
        "payload_bits": table.payload_bits,
        "relation_bits": table.relation_bits,
        "metadata_bits": accounting["metadata_bits"],
        "materialized_encoder_table_bits": accounting[
            "materialized_encoder_table_bits"
        ],
        "distinct_output_rows": len(set(table.rows)),
        "program_bits": program_bits,
        "best_rep": best_rep,
        "tied_best_reps": tied,
        "best_program_bits": program_bits[best_rep],
        "exact": {
            "bit_slp": True,
            "token_slp": True,
            "block_dag": True,
            "bdd_eval": True,
            "all": True,
        },
        "structure": {
            "bit_slp_rules": sp["rule_count"],
            "bit_slp_max_depth": sp["max_depth"],
            "bit_slp_max_arity": sp["max_arity"],
            "token_slp_rules": tp["rule_count"],
            "token_slp_max_depth": tp["max_depth"],
            "token_slp_max_arity": tp["max_arity"],
            "block_dag_internal_nodes": dp["internal_nodes"],
            "block_dag_max_depth": dp["max_depth"],
            "bdd_reachable_nodes": bp["reachable_nodes"],
            "bdd_manager_internal_nodes": bp["internal_nodes_manager_total"],
            "bdd_variable_order": bp["variable_order"],
            "bdd_variable_order_table_bits_canonical": bp[
                "variable_order_table_bits_canonical"
            ],
            "bdd_variable_order_table_bits_materialized": bp[
                "variable_order_table_bits_materialized"
            ],
        },
        "program_details": {
            "bit_slp": sp,
            "token_slp": tp,
            "block_dag": dp,
            "bdd": bp,
        },
        "accounting": accounting,
        "query_ops": query_ops,
        "equality": equality,
        "update": update,
    }
    return record, timing


# ---------------------------------------------------------------------------
# Dataset builders and exact aggregate summaries
# ---------------------------------------------------------------------------


def _summary(records: Sequence[Dict[str, object]]) -> Dict[str, object]:
    n = len(records)
    total_payload = sum(int(r["payload_bits"]) for r in records)
    total_relation = sum(int(r["relation_bits"]) for r in records)
    total_metadata = sum(int(r["metadata_bits"]) for r in records)
    total_encoder = sum(
        int(r["materialized_encoder_table_bits"]) for r in records
    )
    rep_stats: Dict[str, object] = {}
    for rep in REP_ORDER:
        ratios = [
            Fraction(int(r["payload_bits"]), int(r["program_bits"][rep]))
            for r in records
        ]
        sorted_ratios = sorted(ratios)
        total_program = sum(int(r["program_bits"][rep]) for r in records)
        strict_smaller = sum(
            1
            for r in records
            if int(r["program_bits"][rep]) < int(r["payload_bits"])
        )
        equal = sum(
            1
            for r in records
            if int(r["program_bits"][rep]) == int(r["payload_bits"])
        )
        larger = n - strict_smaller - equal
        if n % 2 == 1:
            median = sorted_ratios[n // 2]
        else:
            median = (sorted_ratios[n // 2 - 1] + sorted_ratios[n // 2]) / 2
        rep_stats[rep] = {
            "total_program_bits": total_program,
            "aggregate_payload_over_program": gr.exact_ratio(
                total_payload, total_program
            ),
            "min_payload_over_program": _fraction_dict(sorted_ratios[0]),
            "max_payload_over_program": _fraction_dict(sorted_ratios[-1]),
            "median_payload_over_program": _fraction_dict(median),
            "count_program_strictly_below_payload": strict_smaller,
            "count_program_equal_payload": equal,
            "count_program_above_payload": larger,
        }

    best_ratios = [
        Fraction(int(r["payload_bits"]), int(r["best_program_bits"]))
        for r in records
    ]
    sorted_best = sorted(best_ratios)
    if n % 2 == 1:
        median_best = sorted_best[n // 2]
    else:
        median_best = (sorted_best[n // 2 - 1] + sorted_best[n // 2]) / 2
    best_rep_counts = {rep: 0 for rep in REP_ORDER}
    tied_counts = {rep: 0 for rep in REP_ORDER}
    unique_best_counts = {rep: 0 for rep in REP_ORDER}
    for r in records:
        best_rep_counts[str(r["best_rep"])] += 1
        tied = list(r["tied_best_reps"])
        for rep in tied:
            tied_counts[rep] += 1
        if len(tied) == 1:
            unique_best_counts[tied[0]] += 1

    total_best_program = sum(int(r["best_program_bits"]) for r in records)
    dense_explicit_total = total_payload + total_metadata
    dictionary_explicit_total = total_relation + total_metadata
    encoder_inclusive_total = total_best_program + total_metadata + total_encoder
    dense_wins = sum(
        1
        for r in records
        if int(r["best_program_bits"]) + int(r["metadata_bits"])
        < int(r["payload_bits"]) + int(r["metadata_bits"])
    )
    encoder_vs_dictionary_wins = sum(
        1
        for r in records
        if int(r["best_program_bits"])
        + int(r["metadata_bits"])
        + int(r["materialized_encoder_table_bits"])
        < int(r["relation_bits"]) + int(r["metadata_bits"])
    )
    encoder_vs_dense_wins = sum(
        1
        for r in records
        if int(r["best_program_bits"])
        + int(r["metadata_bits"])
        + int(r["materialized_encoder_table_bits"])
        < int(r["payload_bits"]) + int(r["metadata_bits"])
    )

    query_totals = {
        "explicit_row_reads": sum(
            int(r["query_ops"]["explicit_row_reads"]) for r in records
        ),
        "explicit_row_bit_reads": sum(
            int(r["query_ops"]["explicit_row_bit_reads"]) for r in records
        ),
    }
    for rep in REP_ORDER:
        query_totals[rep] = sum(
            int(r["query_ops"][rep]["total_rule_visits"]
                if "total_rule_visits" in r["query_ops"][rep]
                else r["query_ops"][rep]["total_node_visits"])
            for r in records
        )

    return {
        "case_count": n,
        "all_exact": all(bool(r["exact"]["all"]) for r in records),
        "total_payload_bits": total_payload,
        "total_relation_bits": total_relation,
        "total_metadata_bits": total_metadata,
        "total_materialized_encoder_table_bits": total_encoder,
        "representations": rep_stats,
        "best": {
            "total_best_program_bits": total_best_program,
            "aggregate_payload_over_best_program": gr.exact_ratio(
                total_payload, total_best_program
            ),
            "min_payload_over_best_program": _fraction_dict(sorted_best[0]),
            "max_payload_over_best_program": _fraction_dict(sorted_best[-1]),
            "median_payload_over_best_program": _fraction_dict(median_best),
            "selected_rep_counts": best_rep_counts,
            "tied_minimum_counts": tied_counts,
            "unique_minimum_counts": unique_best_counts,
        },
        "interface_encoder_accounting": {
            "dense_explicit_total_bits": dense_explicit_total,
            "dictionary_explicit_total_bits": dictionary_explicit_total,
            "encoder_inclusive_best_total_bits": encoder_inclusive_total,
            "aggregate_dense_explicit_over_encoder_inclusive": gr.exact_ratio(
                dense_explicit_total, encoder_inclusive_total
            ),
            "aggregate_dictionary_explicit_over_encoder_inclusive": gr.exact_ratio(
                dictionary_explicit_total, encoder_inclusive_total
            ),
            "count_best_program_below_payload_dense": dense_wins,
            "count_encoder_inclusive_below_dictionary_explicit": (
                encoder_vs_dictionary_wins
            ),
            "count_encoder_inclusive_below_dense_explicit": encoder_vs_dense_wins,
        },
        "query_operation_totals": query_totals,
    }


def _grouped_shape_summaries(
    records: Sequence[Dict[str, object]], *, ring: bool
) -> Dict[str, object]:
    groups: Dict[Tuple[int, int], List[Dict[str, object]]] = {}
    for record in records:
        shape = record["shape"]
        key = (int(shape["w"]), int(shape["h"]))
        groups.setdefault(key, []).append(record)
    out: Dict[str, object] = {}
    for (w, h), group in sorted(groups.items()):
        label = f"ring_cells{w}_h{h}" if ring else f"w{w}_h{h}"
        out[label] = _summary(group)
    return out


def _collect_timings(
    timing_records: Dict[str, Dict[str, object]]
) -> Dict[str, object]:
    return {
        "lane": "round5b-lane8-grammar-infer",
        "note": (
            "Wall-clock timings are machine-dependent and are intentionally "
            "excluded from results.json and from the deterministic manifest "
            "hash. Exact operation counts are in results.json."
        ),
        "machine": {
            "python": platform.python_version(),
            "platform": platform.platform(),
        },
        "parameters": {
            "query_repeats": QUERY_REPEATS,
            "slp_update_repeats": SLP_UPDATE_REPEATS,
        },
        "cases": timing_records,
    }


def build_results() -> Tuple[Dict[str, object], Dict[str, object], Dict[str, object]]:
    results: Dict[str, object] = {
        "lane": "round5b-lane8-grammar-infer",
        "model": {
            "ca_rule": "f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1",
            "open_rectangle": (
                "deterministic open-rectangle transducer table; input bits "
                "(x0, L_stream, R_stream), output bits (F, LT, RT)"
            ),
            "ring_spacetime": (
                "homogeneous periodic ring ensemble over all 2^N initial "
                "states; output bits time-major (t, cell)"
            ),
            "representations": {
                "bit_slp": "deterministic RePair SLP over flat payload bits",
                "token_slp": "deterministic RePair SLP over output row tokens",
                "block_dag": "hash-consed balanced dyadic repeated-block DAG over flat bits",
                "bdd": "shared-per-table reduced ordered BDD over output bit columns, canonical descending variable order",
            },
            "units": (
                "exact bits and exact operation counts; ratios are reduced "
                "Fractions over equal bit units; timings are separate"
            ),
        },
        "splits": {
            "all_rules": [0, 255],
            "dev_rules_residue_mod16_eq_0": DEV_RULES,
            "heldout_rules_residue_mod16_eq_3": HELDOUT_RULES,
            "dev_open_shapes": [list(s) for s in DEV_OPEN_SHAPES],
            "heldout_open_shapes": [list(s) for s in HELDOUT_OPEN_SHAPES],
            "dev_ring_shapes": [list(s) for s in DEV_RING_SHAPES],
            "heldout_ring_shapes": [list(s) for s in HELDOUT_RING_SHAPES],
        },
        "parameters": {
            "repair_tie": "lexmin (deterministic); lexmax used only as exact-equality alternative",
            "bdd_variable_order": "descending input bit index [n_vars-1, ..., 0]",
            "query_implementation": "row query without full expansion",
            "update_semantics": "single point/symbol update via path copy; table correctness is not preserved (data-structure mutation benchmark)",
            "query_repeats_in_timings": QUERY_REPEATS,
            "slp_update_repeats_in_timings": SLP_UPDATE_REPEATS,
        },
        "verification": {},
    }
    timing_records: Dict[str, Dict[str, object]] = {}

    # Exact CA convention cross-checks on every held-out shape and rule 3.
    open_checks = {}
    for w, h in HELDOUT_OPEN_SHAPES:
        tab = cd.open_rectangle_table(HELDOUT_RULES[0], w, h)
        open_checks[f"w{w}_h{h}"] = cd.verify_open_rectangle_against_ports(tab)
        if not open_checks[f"w{w}_h{h}"]["ok"]:
            raise AssertionError("open rectangle cross-check failed")
    ring_checks = {}
    for n, h in HELDOUT_RING_SHAPES:
        tab = cd.ring_spacetime_table(HELDOUT_RULES[0], n, h)
        ring_checks[f"N{n}_h{h}"] = cd.verify_ring_spacetime_against_direct(tab)
        if not ring_checks[f"N{n}_h{h}"]["ok"]:
            raise AssertionError("ring spacetime cross-check failed")
    results["verification"]["ca_convention_crosschecks"] = {
        "open_rectangle_rule": HELDOUT_RULES[0],
        "open_rectangle": open_checks,
        "ring_spacetime_rule": HELDOUT_RULES[0],
        "ring_spacetime": ring_checks,
    }

    # 1. Exhaustive small scans over all 256 rules at development shapes.
    t_scan_start = time.perf_counter()
    open_scan_records = []
    for rule in ALL_RULES:
        table = cd.open_rectangle_table(rule, 2, 2)
        open_scan_records.append(compact_record(table))
    ring_scan_records = []
    for rule in ALL_RULES:
        table = cd.ring_spacetime_table(rule, 3, 2)
        ring_scan_records.append(compact_record(table))
    results["all_rule_scan_open_w2h2"] = {
        "summary": _summary(open_scan_records),
        "records": open_scan_records,
    }
    results["all_rule_scan_ring_N3h2"] = {
        "summary": _summary(ring_scan_records),
        "records": ring_scan_records,
    }
    timing_records["all_rule_scans"] = {
        "seconds_total": time.perf_counter() - t_scan_start,
        "open_w2h2_cases": len(open_scan_records),
        "ring_N3h2_cases": len(ring_scan_records),
    }

    # 2. Held-out rules at held-out open-rectangle shapes.
    heldout_open_records = []
    t_open_start = time.perf_counter()
    for rule in HELDOUT_RULES:
        for w, h in HELDOUT_OPEN_SHAPES:
            t0 = time.perf_counter()
            table = cd.open_rectangle_table(rule, w, h)
            data_timing = {"table": time.perf_counter() - t0}
            case_id = f"open_rule{rule}_w{w}_h{h}"
            record, timing = detailed_record(
                table, case_id, QUERY_REPEATS, SLP_UPDATE_REPEATS, data_timing
            )
            heldout_open_records.append(record)
            timing_records[case_id] = timing
    results["heldout_open_rectangle"] = {
        "summary": _summary(heldout_open_records),
        "by_shape_summary": _grouped_shape_summaries(
            heldout_open_records, ring=False
        ),
        "cases": heldout_open_records,
    }
    timing_records["heldout_open_rectangle_total_seconds"] = (
        time.perf_counter() - t_open_start
    )

    # 3. Held-out rules at held-out ring spacetime ensemble shapes.
    heldout_ring_records = []
    t_ring_start = time.perf_counter()
    for rule in HELDOUT_RULES:
        for n, h in HELDOUT_RING_SHAPES:
            t0 = time.perf_counter()
            table = cd.ring_spacetime_table(rule, n, h)
            data_timing = {"table": time.perf_counter() - t0}
            case_id = f"ring_rule{rule}_N{n}_h{h}"
            record, timing = detailed_record(
                table, case_id, QUERY_REPEATS, SLP_UPDATE_REPEATS, data_timing
            )
            heldout_ring_records.append(record)
            timing_records[case_id] = timing
    results["heldout_ring_spacetime"] = {
        "summary": _summary(heldout_ring_records),
        "by_shape_summary": _grouped_shape_summaries(
            heldout_ring_records, ring=True
        ),
        "cases": heldout_ring_records,
    }
    timing_records["heldout_ring_spacetime_total_seconds"] = (
        time.perf_counter() - t_ring_start
    )

    # 4. Combined held-out aggregate summary (exact integer sums / Fractions).
    combined_records = heldout_open_records + heldout_ring_records
    results["heldout_combined_summary"] = _summary(combined_records)

    timing_doc = _collect_timings(timing_records)
    return results, timing_doc, {
        "heldout_open_cases": len(heldout_open_records),
        "heldout_ring_cases": len(heldout_ring_records),
        "open_scan_cases": len(open_scan_records),
        "ring_scan_cases": len(ring_scan_records),
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results, timing_doc, counts = build_results()
    results_text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path = DATA_DIR / "results.json"
    results_path.write_text(results_text)

    timing_text = json.dumps(timing_doc, indent=2, sort_keys=True) + "\n"
    timing_path = DATA_DIR / "timings.json"
    timing_path.write_text(timing_text)

    sources = [
        LANE_DIR / "__init__.py",
        LANE_DIR / "grammar.py",
        LANE_DIR / "ca_data.py",
        LANE_DIR / "run_all.py",
    ]
    manifest = {
        "lane": "round5b-lane8-grammar-infer",
        "results_file": "results.json",
        "results_bytes": len(results_text.encode("utf-8")),
        "results_sha256": _sha256_bytes(results_text.encode("utf-8")),
        "timings_file": "timings.json",
        "timings_hashed": False,
        "timings_note": (
            "timings.json records wall-clock measurements and is intentionally "
            "excluded from this deterministic manifest; exact operation counts "
            "and ratios are in results.json"
        ),
        "source_sha256": {p.name: _sha256_file(p) for p in sources},
        "parameters": {
            "all_rules": [0, 255],
            "dev_rules_residue_mod16_eq_0": DEV_RULES,
            "heldout_rules_residue_mod16_eq_3": HELDOUT_RULES,
            "dev_open_shapes": [list(s) for s in DEV_OPEN_SHAPES],
            "heldout_open_shapes": [list(s) for s in HELDOUT_OPEN_SHAPES],
            "dev_ring_shapes": [list(s) for s in DEV_RING_SHAPES],
            "heldout_ring_shapes": [list(s) for s in HELDOUT_RING_SHAPES],
            "query_repeats": QUERY_REPEATS,
            "slp_update_repeats": SLP_UPDATE_REPEATS,
            "case_counts": counts,
        },
    }
    manifest_text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    (DATA_DIR / "manifest.json").write_text(manifest_text)
    print("wrote", results_path)
    print("wrote", timing_path)
    print("wrote", DATA_DIR / "manifest.json")
    print("counts", counts)
    print("results_sha256", manifest["results_sha256"])


if __name__ == "__main__":
    main()
