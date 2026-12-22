"""Exact bounded verification batteries for lane 6.

Each check returns JSON-friendly counts; every mismatch raises or is counted
explicitly so the integrated tests can assert zero errors.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List

from . import examples as ex
from .core import (
    DFA,
    ROBDD,
    SLP1Builder,
    SLP2Builder,
    ca_cone_query_from_slp,
    ca_simulate_ring_grid,
    dfa_run,
    dfa_truth_table,
    residual_profile,
    rule90_shortcut_query,
    slp1_depth_nodes,
    slp1_expand,
    slp1_from_word,
    slp1_left_fold,
    slp1_program_bits,
    slp1_query_stats,
    slp1_transition_maps,
    slp1_eval_memo,
    slp2_depth_nodes,
    slp2_expand,
    slp2_from_grid,
    slp2_program_bits,
    slp2_query_stats,
)


def check_doubling_bounds() -> Dict[str, Any]:
    one_d = ex.doubling_1d_examples(12)
    two_d = ex.doubling_2d_examples(12)
    failures: List[str] = []
    first_one_d_win = None
    first_two_d_win = None
    for row in one_d["rows"]:
        g = row["g"]
        if row["node_count"] != g:
            failures.append(f"1d node_count {g}")
        if not row["bound_tight"]:
            failures.append(f"1d bound tight {g}")
        if row["depth_nodes"] != g:
            failures.append(f"1d depth {g}")
        if not row["all_cells_visit_g"]:
            failures.append(f"1d visits {g}")
        if not row["expansion_matches_all_ones"]:
            failures.append(f"1d expansion {g}")
        if row["program_bits"] < row["explicit_bits"] and first_one_d_win is None:
            first_one_d_win = g
    for row in two_d["rows"]:
        g = row["g"]
        if row["node_count"] != g:
            failures.append(f"2d node_count {g}")
        if not row["bound_tight"]:
            failures.append(f"2d bound tight {g}")
        if row["depth_nodes"] != g:
            failures.append(f"2d depth {g}")
        if not row["all_cells_visit_g"]:
            failures.append(f"2d visits {g}")
        if not row["expansion_matches_grid"] or not row["all_one_cells"]:
            failures.append(f"2d expansion {g}")
        if row["program_bits"] < row["explicit_bits"] and first_two_d_win is None:
            first_two_d_win = g
    # Pointer-model chain structure for two terminal values: every path has g nodes.
    chain_checks = 0
    for g in range(1, 13):
        for bit in (0, 1):
            b = SLP1Builder()
            node = b.bit(bit)
            for _ in range(g - 1):
                node = b.cat(node, node)
            b.root = node
            stats = slp1_query_stats(b)
            if slp1_depth_nodes(b) != g:
                failures.append(f"chain depth g={g} bit={bit}")
            if stats["min_visits"] != g or stats["max_visits"] != g:
                failures.append(f"chain visits g={g} bit={bit}")
            if any(v != bit for v in stats["bits"]):
                failures.append(f"chain expansion g={g} bit={bit}")
            chain_checks += 1
    # Opposite-terminal pair with identical topology/dimensions and opposite answers.
    pair_checks = 0
    for g in range(1, 8):
        builders = []
        for bit in (0, 1):
            b = SLP1Builder()
            node = b.bit(bit)
            for _ in range(g - 1):
                node = b.cat(node, node)
            b.root = node
            builders.append(b)
        topologies_equal = [
            (n.op, n.left, n.right, n.length) for n in builders[0].nodes
        ] == [(n.op, n.left, n.right, n.length) for n in builders[1].nodes]
        if not topologies_equal:
            failures.append(f"chain topology pair g={g}")
        zeros = slp1_expand(builders[0])
        ones = slp1_expand(builders[1])
        for p in range(len(zeros)):
            if zeros[p] != 0:
                failures.append(f"chain zero bit g={g} p={p}")
            if ones[p] != 1:
                failures.append(f"chain one bit g={g} p={p}")
            pair_checks += 1
    return {
        "one_d_rows": len(one_d["rows"]),
        "two_d_rows": len(two_d["rows"]),
        "chain_checks": chain_checks,
        "opposite_answer_cells_checked": pair_checks,
        "first_g_program_bits_below_explicit_1d": first_one_d_win,
        "first_g_program_bits_below_explicit_2d": first_two_d_win,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_slp_query_battery() -> Dict[str, Any]:
    failures: List[str] = []
    words_checked = 0
    queries_checked = 0
    for n in range(1, 8):
        for word in product((0, 1), repeat=n):
            for kind, builder in (
                ("dyadic", slp1_from_word(word)),
                ("left_fold", slp1_left_fold(word)),
            ):
                bits = slp1_program_bits(builder)
                stats = slp1_query_stats(builder)
                if stats["bits"] != tuple(word):
                    failures.append(f"slp1 {kind} expansion n={n}")
                if bits["expanded_length"] != n:
                    failures.append(f"slp1 {kind} length n={n}")
                if slp1_depth_nodes(builder) > len(builder.nodes):
                    failures.append(f"slp1 {kind} depth>g n={n}")
                max_len_bound = 1 << (len(builder.nodes) - 1)
                if bits["expanded_length"] > max_len_bound:
                    failures.append(f"slp1 {kind} length bound n={n}")
                if stats["max_visits"] > slp1_depth_nodes(builder):
                    failures.append(f"slp1 {kind} visits>depth n={n}")
                words_checked += 1
                queries_checked += n
    # 2D grids.
    grids: List[tuple] = [
        ((0, 0), (0, 0)),
        ((1, 1, 1), (1, 1, 1)),
        ((0, 1, 0), (1, 0, 1)),
        ((0, 1, 1), (1, 0, 0)),
        ((1, 0, 0, 1), (0, 1, 1, 0), (0, 1, 1, 0), (1, 0, 0, 1)),
    ]
    for n in (4, 8):
        rows = [ex.lcg_bits(n, seed=1000 + n + i) for i in range(3)]
        grids.append(tuple(tuple(r) for r in rows))
    cells_checked = 0
    for grid in grids:
        b = slp2_from_grid(grid)
        bits = slp2_program_bits(b)
        stats = slp2_query_stats(b)
        expanded = slp2_expand(b)
        if tuple(expanded) != tuple(tuple(r) for r in grid):
            failures.append("slp2 expansion mismatch")
        if stats["grid"] != tuple(tuple(r) for r in grid):
            failures.append("slp2 query mismatch")
        if stats["max_visits"] > slp2_depth_nodes(b):
            failures.append("slp2 visits>depth")
        if bits["expanded_cells"] > (1 << (len(b.nodes) - 1)):
            failures.append("slp2 area bound")
        cells_checked += bits["expanded_cells"]
    # Empty word/grid guards are bounded exceptions, not in tests here.
    return {
        "slp1_words_checked": words_checked,
        "slp1_queries_checked": queries_checked,
        "grids_checked": len(grids),
        "slp2_cells_checked": cells_checked,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_dfa_eval_battery() -> Dict[str, Any]:
    automata = [
        ex.dfa_parity(),
        ex.dfa_contains_11(),
        ex.dfa_count_ones_mod(3),
        ex.dfa_count_ones_mod(5),
        ex.dfa_binary_double_mod(7),
    ]
    words: List[tuple] = []
    for n in range(1, 5):
        words.extend(product((0, 1), repeat=n))
    for length in (8, 16, 32, 64):
        words.append(tuple(i & 1 for i in range(length)))
        words.append((1,) * length)
        words.append(tuple(ex.lcg_bits(length, seed=42 + length)))
    checks = 0
    failures: List[str] = []
    for word in words:
        slp = slp1_from_word(word)
        for dfa in automata:
            comp = slp1_transition_maps(slp, dfa)
            if comp["total_transition_lookups"] != len(slp.nodes) * dfa.s:
                failures.append(f"lookup count {dfa.name} len={len(word)}")
            for q in range(dfa.s):
                want, _ = dfa_run(dfa, word, start=q)
                if comp["root_map"][q] != want:
                    failures.append(f"map mismatch {dfa.name} q={q}")
                memo = slp1_eval_memo(slp, dfa, start=q)
                if memo["final_state"] != want:
                    failures.append(f"memo mismatch {dfa.name} q={q}")
                if memo["memo_entries"] > len(slp.nodes) * dfa.s:
                    failures.append(f"memo bound {dfa.name} q={q}")
                if memo["recursive_calls"] != 1 + 2 * memo["internal_pair_evaluations"]:
                    failures.append(f"memo call count {dfa.name} q={q}")
                if memo["recursive_calls"] > 1 + 2 * (len(slp.nodes) * dfa.s):
                    failures.append(f"memo call bound {dfa.name} q={q}")
                checks += 1
            memo0 = slp1_eval_memo(slp, dfa)
            if memo0["final_state"] != comp["root_map"][dfa.start]:
                failures.append(f"memo start mismatch {dfa.name}")
            if memo0["leaf_pair_transitions"] > len(slp.nodes) * dfa.s:
                failures.append(f"memo leaf bound {dfa.name}")
    return {
        "automata": len(automata),
        "words": len(words),
        "state_evaluations_checked": checks,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_obdd_residual_battery() -> Dict[str, Any]:
    automata = [
        ex.dfa_parity(),
        ex.dfa_contains_11(),
        ex.dfa_count_ones_mod(3),
        ex.dfa_count_ones_mod(5),
    ]
    failures: List[str] = []
    assignments = 0
    cases = 0
    for dfa in automata:
        for n in range(2, 7):
            truth = dfa_truth_table(dfa, n)
            bdd = ROBDD()
            root = bdd.build_truth(truth, n)
            if not bdd.validate(root, truth, n):
                failures.append(f"bdd invalid {dfa.name} n={n}")
            widths = bdd.widths(root, n)
            profile = residual_profile(truth, n)
            if any(w > r for w, r in zip(widths, profile[:n])):
                failures.append(f"width>residual {dfa.name} n={n}")
            if max(profile) > dfa.s:
                failures.append(f"residual>states {dfa.name} n={n}")
            if max(widths) > max(profile):
                failures.append(f"max width>max residual {dfa.name} n={n}")
            # Check the theorem's length-n residual bound against direct DFA runs.
            for v in range(n + 1):
                direct = set()
                for prefix in range(1 << v):
                    vec = []
                    for suffix in range(1 << (n - v)):
                        x = prefix | (suffix << v)
                        q = dfa.start
                        for i in range(n):
                            q = dfa.step(q, (x >> i) & 1)
                        vec.append(1 if dfa.accepts(q) else 0)
                    direct.add(tuple(vec))
                if len(direct) != profile[v]:
                    failures.append(f"residual direct mismatch {dfa.name} n={n} v={v}")
            assignments += 1 << n
            cases += 1
    return {
        "automata": len(automata),
        "n_values": [2, 3, 4, 5, 6],
        "cases": cases,
        "assignments_checked": assignments,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_ca_cone_battery() -> Dict[str, Any]:
    failures: List[str] = []
    cone_cases = 0
    shortcut_cases = 0
    # Periodic compressed rows of width N=8 and 16.
    builders = []
    for N in (8, 16):
        b = SLP1Builder()
        base = b.cat(b.bit(0), b.bit(1))
        b.root = b.power2(base, 2 if N == 8 else 3)
        builders.append((N, b))
    for N, b in builders:
        initial = slp1_expand(b)
        depth = slp1_depth_nodes(b)
        g = len(b.nodes)
        for rule in (30, 90, 110, 150):
            for t in range(1, 7):
                explicit_rows = ca_simulate_ring_grid(rule, initial, t)
                predicted_rule_evals = sum(min(N, 2 * r + 1) for r in range(t))
                predicted_base = min(N, 2 * t + 1)
                for target in range(N):
                    cone = ca_cone_query_from_slp(b, rule, t, target, N)
                    if cone["result_bit"] != explicit_rows[t - 1][target]:
                        failures.append(f"cone result N={N} rule={rule} t={t} target={target}")
                    if cone["rule_evals"] != predicted_rule_evals:
                        failures.append(f"cone rule_evals N={N} rule={rule} t={t}")
                    if cone["base_queries"] != predicted_base:
                        failures.append(f"cone base_queries N={N} rule={rule} t={t}")
                    if cone["slp_visits"] > depth * cone["base_queries"]:
                        failures.append(f"cone visits bound N={N} rule={rule} t={t}")
                    if depth > g:
                        failures.append(f"cone depth>g N={N}")
                    cone_cases += 1
    # Rule 90 shortcut verification on several rings and all target cells.
    for N in (8, 16, 32):
        b = SLP1Builder()
        base = b.cat(b.bit(0), b.bit(1))
        if N == 8:
            b.root = b.power2(base, 2)
        elif N == 16:
            b.root = b.power2(base, 3)
        else:
            b.root = b.power2(base, 4)
        initial = slp1_expand(b)
        for t in range(1, 9):
            explicit_rows = ca_simulate_ring_grid(90, initial, t)
            for target in range(N):
                short = rule90_shortcut_query(b, t, target, N)
                cone = ca_cone_query_from_slp(b, 90, t, target, N)
                if short["result_bit"] != explicit_rows[t - 1][target]:
                    failures.append(f"shortcut explicit N={N} t={t} target={target}")
                if short["result_bit"] != cone["result_bit"]:
                    failures.append(f"shortcut cone N={N} t={t} target={target}")
                if short["terms"] != 1 << short["popcount_t"]:
                    failures.append(f"shortcut terms N={N} t={t}")
                shortcut_cases += 1
    return {
        "cone_cases": cone_cases,
        "shortcut_cases": shortcut_cases,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_boundary_table() -> Dict[str, Any]:
    table = ex.query_class_boundaries()
    required_keys = {"query_class", "representation", "bound", "status", "conditions"}
    failures = []
    for i, row in enumerate(table):
        if set(row.keys()) != required_keys:
            failures.append(f"boundary keys row {i}")
    return {
        "rows": len(table),
        "failure_count": len(failures),
        "failures": failures,
    }


def collect_checks() -> Dict[str, Any]:
    return {
        "doubling_bounds": check_doubling_bounds(),
        "slp_query_battery": check_slp_query_battery(),
        "dfa_eval_battery": check_dfa_eval_battery(),
        "obdd_residual_battery": check_obdd_residual_battery(),
        "ca_cone_battery": check_ca_cone_battery(),
        "boundary_table": check_boundary_table(),
    }
