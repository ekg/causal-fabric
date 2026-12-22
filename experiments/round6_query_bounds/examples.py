"""Exact small families, certificates and boundary tables for lane 6.

Every returned quantity is an exact integer, boolean, tuple or dict entry.
The rows deliberately separate (a) proved structural bounds, (b) exact finite
measurements and (c) externally cited complexity results.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from .core import (
    DFA,
    ROBDD,
    SLP1Builder,
    SLP2Builder,
    ca_cone_query_from_slp,
    ca_simulate_open_grid,
    ca_simulate_ring_grid,
    ceil_log2,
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


def lcg_bits(n: int, seed: int = 123456789) -> Tuple[int, ...]:
    """Deterministic pseudo-random bit sequence (documented LCG, no RNG state)."""
    state = seed & 0x7FFFFFFF
    out = []
    for _ in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        out.append((state >> 16) & 1)
    return tuple(out)


def doubling_1d_examples(max_g: int = 12) -> Dict[str, Any]:
    """Chain SLP node_i = cat(node_{i-1}, node_{i-1}); length 2^(g-1)."""
    rows = []
    for g in range(1, max_g + 1):
        b = SLP1Builder()
        node = b.bit(1)
        for _ in range(g - 1):
            node = b.cat(node, node)
        b.root = node
        bits = slp1_program_bits(b)
        stats = slp1_query_stats(b)
        rows.append(
            {
                "g": g,
                "node_count": len(b.nodes),
                "expanded_length": bits["expanded_length"],
                "area_bound_2_pow_g_minus_1": 1 << (g - 1),
                "bound_tight": bits["expanded_length"] == (1 << (g - 1)),
                "depth_nodes": slp1_depth_nodes(b),
                "program_bits": bits["program_bits"],
                "explicit_bits": bits["explicit_bits"],
                "explicit_bits_with_header": bits["explicit_bits_with_header"],
                "min_query_visits": stats["min_visits"],
                "max_query_visits": stats["max_visits"],
                "sum_query_visits": stats["sum_visits"],
                "census_work_over_expansion_num": stats["sum_visits"],
                "census_work_over_expansion_den": bits["expanded_length"],
                "all_cells_visit_g": stats["min_visits"] == g and stats["max_visits"] == g,
                "expansion_matches_all_ones": all(v == 1 for v in stats["bits"]),
            }
        )
    return {"rows": rows, "max_g": max_g}


def doubling_2d_examples(max_g: int = 12) -> Dict[str, Any]:
    """Alternating self-vcat/self-hcat chain; area 2^(g-1), depth g."""
    rows = []
    for g in range(1, max_g + 1):
        b = SLP2Builder()
        node = b.bit(1)
        for _ in range(g - 1):
            cur = b.nodes[node]
            if cur.height <= cur.width:
                node = b.vcat(node, node)
            else:
                node = b.hcat(node, node)
        b.root = node
        bits = slp2_program_bits(b)
        expanded = slp2_expand(b)
        stats = slp2_query_stats(b)
        rows.append(
            {
                "g": g,
                "node_count": len(b.nodes),
                "height": bits["height"],
                "width": bits["width"],
                "expanded_cells": bits["expanded_cells"],
                "area_bound_2_pow_g_minus_1": 1 << (g - 1),
                "bound_tight": bits["expanded_cells"] == (1 << (g - 1)),
                "depth_nodes": slp2_depth_nodes(b),
                "program_bits": bits["program_bits"],
                "explicit_bits": bits["explicit_bits"],
                "min_query_visits": stats["min_visits"],
                "max_query_visits": stats["max_visits"],
                "sum_query_visits": stats["sum_visits"],
                "census_work_over_expansion_num": stats["sum_visits"],
                "census_work_over_expansion_den": bits["expanded_cells"],
                "all_cells_visit_g": stats["min_visits"] == g and stats["max_visits"] == g,
                "expansion_matches_grid": expanded == stats["grid"],
                "all_one_cells": all(
                    cell == 1 for row in stats["grid"] for cell in row
                ),
            }
        )
    return {"rows": rows, "max_g": max_g}


def periodic_word_examples() -> Dict[str, Any]:
    """Ground SLP family (01) repeated 2^k times: g = k+3, N = 2^(k+1)."""
    rows = []
    for k in range(0, 10):
        b = SLP1Builder()
        base = b.cat(b.bit(0), b.bit(1))
        root = b.power2(base, k)
        b.root = root
        bits = slp1_program_bits(b)
        stats = slp1_query_stats(b)
        rows.append(
            {
                "k": k,
                "node_count": len(b.nodes),
                "expanded_length": bits["expanded_length"],
                "depth_nodes": slp1_depth_nodes(b),
                "program_bits": bits["program_bits"],
                "explicit_bits": bits["explicit_bits"],
                "max_query_visits": stats["max_visits"],
                "min_query_visits": stats["min_visits"],
                "sum_query_visits": stats["sum_visits"],
                "census_work_over_expansion_num": stats["sum_visits"],
                "census_work_over_expansion_den": bits["expanded_length"],
                "expansion_is_01_periodic": stats["bits"] == tuple(
                    i & 1 for i in range(bits["expanded_length"])
                ),
            }
        )
    return {"rows": rows}


# ---------------------------------------------------------------------------
# DFAs and compressed evaluation
# ---------------------------------------------------------------------------


def dfa_parity() -> DFA:
    return DFA(
        "parity",
        2,
        (0, 1),
        0,
        (1,),
        ((0, 1), (1, 0)),
    )


def dfa_count_ones_mod(m: int) -> DFA:
    transition = []
    for q in range(m):
        transition.append(((q + 0) % m, (q + 1) % m))
    return DFA(
        f"count_ones_mod_{m}",
        m,
        (0, 1),
        0,
        (0,),
        tuple(transition),
    )


def dfa_contains_11() -> DFA:
    # 0: no trailing 1, 1: trailing 1, 2: seen 11 (absorbing accept)
    return DFA(
        "contains_11",
        3,
        (0, 1),
        0,
        (2,),
        ((0, 1), (0, 2), (2, 2)),
    )


def dfa_binary_double_mod(m: int) -> DFA:
    transition = []
    for q in range(m):
        transition.append(((2 * q) % m, (2 * q + 1) % m))
    return DFA(
        f"binary_double_mod_{m}",
        m,
        (0, 1),
        0,
        (0,),
        tuple(transition),
    )


def _transition_pair_examples(
    slp: SLP1Builder, dfa: DFA, verify_cap: int = 100000
) -> Dict[str, Any]:
    bits = slp1_program_bits(slp)
    N = bits["expanded_length"]
    word = slp1_expand(slp, max_len=4096)
    final_explicit, explicit_steps = dfa_run(dfa, word)
    comp = slp1_transition_maps(slp, dfa)
    memo_res = slp1_eval_memo(slp, dfa)
    root_map = comp["root_map"]
    state_bits = max(1, ceil_log2(dfa.s)) if dfa.s > 1 else 0
    verify_all = N * dfa.s <= verify_cap
    if verify_all:
        map_ok = all(
            dfa_run(dfa, word, start=q)[0] == root_map[q]
            for q in range(dfa.s)
        )
        memo_all_states_ok = all(
            slp1_eval_memo(slp, dfa, start=q)["final_state"] == root_map[q]
            for q in range(dfa.s)
        )
        root_all_verified = map_ok
    else:
        map_ok = dfa_run(dfa, word, start=dfa.start)[0] == root_map[dfa.start]
        memo_all_states_ok = None
        root_all_verified = None
    return {
        "node_count": len(slp.nodes),
        "expanded_length": N,
        "program_bits": bits["program_bits"],
        "explicit_bits": bits["explicit_bits"],
        "dfa": dfa.name,
        "dfa_states": dfa.s,
        "state_bits": state_bits,
        "explicit_steps": explicit_steps,
        "explicit_final_state": final_explicit,
        "slp_full_map_total_lookups": comp["total_transition_lookups"],
        "slp_full_map_equals_g_times_s": comp["total_transition_lookups"]
        == len(slp.nodes) * dfa.s,
        "slp_full_map_stored_bits": comp["stored_map_bits_conservative"],
        "slp_memo_entries": memo_res["memo_entries"],
        "slp_memo_leaf_transitions": memo_res["leaf_pair_transitions"],
        "slp_memo_recursive_calls": memo_res["recursive_calls"],
        "slp_memo_cache_bits_estimate": memo_res["cache_bits_estimate"],
        "slp_memo_bound_g_times_s": memo_res["bound_g_times_s"],
        "final_state_agrees": final_explicit == memo_res["final_state"],
        "root_map_start_state_verified": map_ok,
        "root_map_all_states_verified": root_all_verified,
        "memo_all_states_verified": memo_all_states_ok,
        "verify_scope": "all_states" if verify_all else "start_state_only",
        "full_map_beats_explicit_time": comp["total_transition_lookups"] < explicit_steps,
    }


def dfa_compressed_eval_examples() -> Dict[str, Any]:
    parity = dfa_parity()
    mod3 = dfa_count_ones_mod(3)
    rows: List[Dict[str, Any]] = []
    for k in range(0, 10):
        b = SLP1Builder()
        base = b.cat(b.bit(0), b.bit(1))
        b.root = b.power2(base, k)
        for dfa in (parity, mod3):
            row = _transition_pair_examples(b, dfa)
            row.update({"family": "alt_01", "k": k})
            rows.append(row)

    # All-one doubling row for comparison.
    b = SLP1Builder()
    node = b.bit(1)
    for _ in range(11):
        node = b.cat(node, node)
    b.root = node
    row = _transition_pair_examples(b, parity)
    row.update({"family": "all_ones_doubling", "k": 9})
    rows.append(row)

    # Reversal instances: high state count erases or reverses grammar gain.
    random8 = lcg_bits(8, seed=246813579)
    b8 = slp1_from_word(random8)
    high_state_rows = []
    for dfa in (dfa_count_ones_mod(64), dfa_binary_double_mod(64), dfa_count_ones_mod(100)):
        row = _transition_pair_examples(b8, dfa)
        row.update({"family": "random_len8", "seed": 246813579})
        high_state_rows.append(row)
    for s in (64, 128):
        b = SLP1Builder()
        base = b.cat(b.bit(0), b.bit(1))
        b.root = b.power2(base, 9)  # N=1024, g=12
        row = _transition_pair_examples(b, dfa_count_ones_mod(s))
        row.update({"family": "alt_01_len1024", "k": 9})
        high_state_rows.append(row)

    return {"rows": rows, "high_state_rows": high_state_rows}


# ---------------------------------------------------------------------------
# OBDD / residual / streaming certificates
# ---------------------------------------------------------------------------


def obdd_streaming_examples(n: int = 8) -> Dict[str, Any]:
    automata = [dfa_parity(), dfa_contains_11(), dfa_count_ones_mod(3), dfa_count_ones_mod(5)]
    rows = []
    for dfa in automata:
        truth = dfa_truth_table(dfa, n)
        bdd = ROBDD()
        root = bdd.build_truth(truth, n)
        valid = bdd.validate(root, truth, n)
        widths = bdd.widths(root, n)
        profile = residual_profile(truth, n)
        max_width = max(widths) if widths else 0
        max_residual = max(profile)
        rows.append(
            {
                "dfa": dfa.name,
                "s": dfa.s,
                "n": n,
                "all_assignments_valid": valid,
                "assignment_count": 1 << n,
                "bdd_widths_by_level": widths,
                "max_bdd_width": max_width,
                "residual_counts_by_prefix_length": profile,
                "max_residual_classes": max_residual,
                "bdd_width_le_residual_each_level": all(
                    w <= r for w, r in zip(widths, profile[:n])
                ),
                "max_bdd_width_le_residual": max_width <= max_residual,
                "max_residual_le_dfa_states": max_residual <= dfa.s,
                "bdd_internal_nodes": bdd.reachable_internal_count(root),
                "streaming_states_lower_bound": max_residual,
                "streaming_memory_bits_lower_bound": ceil_log2(max(1, max_residual)),
                "dfa_state_bits": max(1, ceil_log2(dfa.s)) if dfa.s > 1 else 0,
            }
        )
    return {"n": n, "rows": rows}


# ---------------------------------------------------------------------------
# CA spacetime 2D SLP examples and compressed-input cone queries
# ---------------------------------------------------------------------------


def ca_spacetime_examples() -> Dict[str, Any]:
    N = 32
    h = 64
    random_row = lcg_bits(N, seed=314159265)
    seed_row = tuple(1 if i == 0 else 0 for i in range(N))
    configs = [
        ("zero_rule0", 0, (0,) * N),
        ("rule90_single_seed", 90, seed_row),
        ("rule90_pseudorandom", 90, random_row),
        ("rule204_identity_pseudorandom", 204, random_row),
        ("rule30_pseudorandom", 30, random_row),
        ("rule110_pseudorandom", 110, random_row),
    ]
    rows = []
    for name, rule, initial in configs:
        grid = ca_simulate_ring_grid(rule, initial, h)
        b = slp2_from_grid(grid)
        bits = slp2_program_bits(b)
        stats = slp2_query_stats(b)
        expanded = slp2_expand(b)
        rows.append(
            {
                "name": name,
                "rule": rule,
                "ring_width": N,
                "horizon": h,
                "expanded_cells": bits["expanded_cells"],
                "node_count": len(b.nodes),
                "depth_nodes": slp2_depth_nodes(b),
                "program_bits": bits["program_bits"],
                "explicit_bits": bits["explicit_bits"],
                "explicit_bits_with_header": bits["explicit_bits_with_header"],
                "ratio_program_to_explicit_num": bits["program_bits"],
                "ratio_program_to_explicit_den": bits["explicit_bits"],
                "compression_bits_saved": bits["explicit_bits"] - bits["program_bits"],
                "program_bits_less_than_explicit": bits["program_bits"]
                < bits["explicit_bits"],
                "min_query_visits": stats["min_visits"],
                "max_query_visits": stats["max_visits"],
                "mean_query_visits_exact_num": stats["mean_visits_exact_num"],
                "mean_query_visits_exact_den": stats["mean_visits_exact_den"],
                "expansion_matches_simulation": tuple(expanded) == tuple(grid),
            }
        )
    return {"rows": rows, "ring_width": N, "horizon": h}


def ca_cone_examples() -> Dict[str, Any]:
    N = 32
    # Periodic compressed initial row (01)^16 -> 32 bits, g=7.
    b = SLP1Builder()
    base = b.cat(b.bit(0), b.bit(1))
    b.root = b.power2(base, 4)
    periodic = slp1_expand(b)
    base_bits = slp1_program_bits(b)
    rows = []
    for rule in (30, 90, 110, 150):
        for t in (1, 2, 3, 4, 5, 6, 7, 8):
            target = 17 % N
            cone = ca_cone_query_from_slp(b, rule, t, target, N)
            explicit_rows = ca_simulate_ring_grid(rule, periodic, t)
            actual = explicit_rows[t - 1][target]
            predicted_rule_evals = sum(min(N, 2 * r + 1) for r in range(t))
            predicted_base = min(N, 2 * t + 1)
            rows.append(
                {
                    "rule": rule,
                    "t": t,
                    "target": target,
                    "result_bit": cone["result_bit"],
                    "matches_explicit_simulation": cone["result_bit"] == actual,
                    "rule_evals": cone["rule_evals"],
                    "predicted_rule_evals": predicted_rule_evals,
                    "rule_evals_match_formula": cone["rule_evals"] == predicted_rule_evals,
                    "base_queries": cone["base_queries"],
                    "predicted_base_queries": predicted_base,
                    "base_queries_match_formula": cone["base_queries"] == predicted_base,
                    "slp_visits": cone["slp_visits"],
                    "full_explicit_simulation_rule_evals": N * t,
                    "cone_total_work": cone["rule_evals"] + cone["slp_visits"],
                }
            )

    # Same compressed row, balanced vs left-fold grammar for a random row.
    random_bits = lcg_bits(16, seed=271828182)
    balanced = slp1_from_word(random_bits)
    left = slp1_left_fold(random_bits)
    grammar_compare = []
    for label, slp in (("balanced_dyadic", balanced), ("left_fold", left)):
        bits = slp1_program_bits(slp)
        stats = slp1_query_stats(slp)
        for rule in (30, 110):
            cone = ca_cone_query_from_slp(slp, rule, 4, 8, 16)
            explicit_rows = ca_simulate_ring_grid(rule, random_bits, 4)
            grammar_compare.append(
                {
                    "grammar": label,
                    "rule": rule,
                    "t": 4,
                    "node_count": len(slp.nodes),
                    "depth_nodes": slp1_depth_nodes(slp),
                    "program_bits": bits["program_bits"],
                    "max_cell_visits": stats["max_visits"],
                    "cone_slp_visits": cone["slp_visits"],
                    "cone_rule_evals": cone["rule_evals"],
                    "cone_total_work": cone["slp_visits"] + cone["rule_evals"],
                    "matches_explicit_simulation": cone["result_bit"]
                    == explicit_rows[3][8],
                }
            )

    # Rule 90 exact GF(2) binomial shortcut on SLP-compressed input.
    shortcut_rows = []
    for t in range(1, 9):
        target = 17 % N
        short = rule90_shortcut_query(b, t, target, N)
        cone = ca_cone_query_from_slp(b, 90, t, target, N)
        explicit_rows = ca_simulate_ring_grid(90, periodic, t)
        shortcut_rows.append(
            {
                "t": t,
                "terms": short["terms"],
                "popcount_t": short["popcount_t"],
                "shortcut_slp_visits": short["slp_visits"],
                "shortcut_xor_operations": short["xor_operations"],
                "shortcut_total_work": short["slp_visits"] + short["xor_operations"],
                "generic_cone_rule_evals": cone["rule_evals"],
                "generic_cone_slp_visits": cone["slp_visits"],
                "generic_cone_total_work": cone["rule_evals"] + cone["slp_visits"],
                "result_bit": short["result_bit"],
                "shortcut_matches_generic": short["result_bit"] == cone["result_bit"],
                "matches_explicit_simulation": short["result_bit"]
                == explicit_rows[t - 1][target],
            }
        )

    # Open-grid 2D SLP example to include the open-boundary local rule.
    open_initial = tuple(1 if i == 16 else 0 for i in range(33))
    open_grid = ca_simulate_open_grid(30, open_initial, 8)
    ob = slp2_from_grid(open_grid)
    open_demo = {
        "rule": 30,
        "width": 33,
        "horizon": 8,
        "node_count": len(ob.nodes),
        "program_bits": slp2_program_bits(ob)["program_bits"],
        "expanded_cells": slp2_program_bits(ob)["expanded_cells"],
        "expansion_matches_simulation": slp2_expand(ob) == tuple(open_grid),
        "max_query_visits": slp2_query_stats(ob)["max_visits"],
    }

    # Small ring where the cone wraps and saturates at N=8.
    wb = SLP1Builder()
    wbase = wb.cat(wb.bit(0), wb.bit(1))
    wb.root = wb.power2(wbase, 2)  # length 8
    wrap_initial = slp1_expand(wb)
    wrap_rows = []
    for t in (4, 5, 6):
        target = 3
        cone = ca_cone_query_from_slp(wb, 30, t, target, 8)
        explicit_rows = ca_simulate_ring_grid(30, wrap_initial, t)
        predicted_rule_evals = sum(min(8, 2 * r + 1) for r in range(t))
        predicted_base = min(8, 2 * t + 1)
        wrap_rows.append(
            {
                "ring_width": 8,
                "t": t,
                "target": target,
                "rule_evals": cone["rule_evals"],
                "predicted_rule_evals": predicted_rule_evals,
                "base_queries": cone["base_queries"],
                "predicted_base_queries": predicted_base,
                "rule_evals_match_formula": cone["rule_evals"] == predicted_rule_evals,
                "base_queries_match_formula": cone["base_queries"] == predicted_base,
                "slp_visits": cone["slp_visits"],
                "matches_explicit_simulation": cone["result_bit"]
                == explicit_rows[t - 1][target],
            }
        )

    return {
        "periodic_row_grammar": base_bits,
        "periodic_ring_width": N,
        "cone_rows": rows,
        "wrap_rows": wrap_rows,
        "grammar_shape_comparison": grammar_compare,
        "rule90_shortcut_rows": shortcut_rows,
        "open_demo": open_demo,
    }


# ---------------------------------------------------------------------------
# Query-class boundary table (local proofs vs external citations)
# ---------------------------------------------------------------------------


def query_class_boundaries() -> List[Dict[str, Any]]:
    return [
        {
            "query_class": "1D SLP point/random access",
            "representation": "binary-concat SLP, size g, length N",
            "bound": "at most depth+1 <= g node inspections; tight at g for doubling chain; O(log N) after O(g) balancing",
            "status": "proved here (unbalanced/pointer traversal) + cited (Bille et al. 2011/2015; Ganardi-Jez-Lohrey FOCS 2019)",
            "conditions": "online node-inspection model without precomputed expansion; balanced grammar; fixed alphabet",
        },
        {
            "query_class": "2D SLP cell query / fixed spacetime bitmap",
            "representation": "hcat/vcat 2D SLP, size g, dimensions H x W, area A=HW",
            "bound": "A <= 2^(g-1) (tight); point query <= depth+1 <= g node inspections; full census needs A output cells",
            "status": "proved here; 2D SLP g=Omega(log A) and O(h) random access with balanced h=O(log A) cited (Carfagna et al. 2024/2025 Prop. 3, p.6)",
            "conditions": "declared binary concatenation grammar; terminal bits; no cached expansions; heuristic compressor sizes are not optimality claims",
        },
        {
            "query_class": "finite-state transducer / DFA evaluation on SLP word",
            "representation": "SLP size g over finite alphabet, total DFA/Mealy M with s states",
            "bound": "bottom-up transition-map composition exactly g*s transition-table lookups and g*s*ceil(log2 s) stored bits; memoized single-start uses <= g*s node-state pairs; explicit streaming uses N steps and ceil(log2 s) state bits",
            "status": "proved here; finite-monoid compressed word problem polynomial cited (Lohrey 2006; Round-5 source audit)",
            "conditions": "finite state set Q of size s; deterministic total transition table charged; operation units are transition lookups, not wall-clock",
        },
        {
            "query_class": "membership in fixed deterministic linear language on SLP word",
            "representation": "SLP word, fixed recognizer with unbounded stack/linear grammar",
            "bound": "PSPACE-complete",
            "status": "cited: Lohrey 2006 SIAM J. Comput. 35(5):1210-1240 Cor. 6.7 (from Round-5 source audit R5-S22/R5-S23); not reproved here",
            "conditions": "fixed deterministic linear language, binary/unary? compressed membership; implies no poly algorithm unless P=PSPACE; does not apply to finite-state recognizers",
        },
        {
            "query_class": "time-ordered OBDD width / one-way streaming memory for length-n DFA language",
            "representation": "truth table of acceptance function f_n on {0,1}^n from DFA M",
            "bound": "width_v(BDD) <= residual_classes_v <= s; any deterministic one-way stream needs >= max_v residual_classes_v states and ceil(log2 max residual) bits",
            "status": "proved here + matches Round-5B lane-5 lower-bound hierarchy; exact small certificates n=6",
            "conditions": "fixed variable order x_0..x_{n-1}; exact finite n; revocation of terminal-only states in width count declared",
        },
        {
            "query_class": "CA point query at (t,i) from SLP-compressed initial ring row",
            "representation": "1D SLP row size g, width N, radius-1 local rule",
            "bound": "generic causal-cone recursion evaluates exactly sum_{r=0}^{t-1} min(N,2r+1) rule cells and min(N,2t+1) base SLP queries, each <= g visits; total <= g*min(N,2t+1)+t^2 (when N>=2t+1); explicit row simulation uses N*t rule evals",
            "status": "proved here; overlaps Round-5 lane-7 cone cost formula (Rule 30 etc.) with added SLP-input accounting",
            "conditions": "memoized cell evaluation; closed ring; radius-one local rule; Rule 90 has an exact GF(2) binomial shortcut with 2^popcount(t) queries so generic cone cost is not optimal",
        },
        {
            "query_class": "smallest grammar / 2D SLP size optimization",
            "representation": "optimal SLP or 2D SLP for a given word/grid",
            "bound": "1D smallest grammar NP-hard with no poly approx < 8569/8568 unless P=NP; 2D SLP size <= k NP-complete",
            "status": "cited: Charikar et al. 2005 Thm 1; Carfagna et al. 2024/2025 Prop. 4 (from Round-5/5B source audits); not reproved",
            "conditions": "decision/optimization of grammar size, not query cost; heuristic grammars in this lane are upper bounds only",
        },
        {
            "query_class": "CA prediction from explicit finite configuration",
            "representation": "explicit initial row, time t unary, Rule 110",
            "bound": "P-complete (prediction in P, no NC algorithm unless P=NC)",
            "status": "cited: Neary-Woods (from Round-5 source audit; reported); not reproved",
            "conditions": "explicit input, rule 110 with t in unary; does not establish PSPACE/EXPTIME hardness for SLP-compressed CA inputs",
        },
    ]


def collect_examples() -> Dict[str, Any]:
    return {
        "doubling_1d": doubling_1d_examples(),
        "doubling_2d": doubling_2d_examples(),
        "periodic_word": periodic_word_examples(),
        "dfa_compressed_eval": dfa_compressed_eval_examples(),
        "obdd_streaming": obdd_streaming_examples(8),
        "ca_spacetime": ca_spacetime_examples(),
        "ca_cone": ca_cone_examples(),
        "query_class_boundaries": query_class_boundaries(),
    }
