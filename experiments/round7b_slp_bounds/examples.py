"""Named exact families and bounded tables for Round-7B lane 5."""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from experiments.round6_query_bounds.core import (
    SLP1Builder,
    ca_simulate_ring_grid,
    slp1_expand,
    slp1_from_word,
    slp1_left_fold,
    slp1_program_bits,
    slp1_query_stats,
)

from .core import (
    additive_kernel,
    additive_query_from_slp,
    ca_cone_batch_from_slp,
    cone_batch_formula,
    cone_required_level_sets,
    dependency_coefficients,
    essential_variables_from_table,
    is_power_of_two,
    is_self_similar_doubling_chain,
    point_query_census,
    point_query_visit_count,
    query_set_costs,
    rule102_expected_offsets,
    rule150_period,
    rule90_expected_offsets,
    simulate_rule_ring_table,
    slp1_depth,
    visit_sum_from_occurrences,
    window_cover_bounds,
    window_cover_details,
)


def lcg_bits(n: int, seed: int = 123456789) -> Tuple[int, ...]:
    state = seed & 0x7FFFFFFF
    out = []
    for _ in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        out.append((state >> 16) & 1)
    return tuple(out)


def doubling_chain(g: int, bit: int = 1) -> SLP1Builder:
    b = SLP1Builder()
    node = b.bit(bit)
    for _ in range(g - 1):
        node = b.cat(node, node)
    b.root = node
    return b


def periodic_builder(N: int) -> SLP1Builder:
    if not is_power_of_two(N) or N < 2:
        raise ValueError("periodic builder supports N=2^k >=2")
    b = SLP1Builder()
    base = b.cat(b.bit(0), b.bit(1))
    b.root = b.power2(base, N.bit_length() - 2)
    return b


# ---------------------------------------------------------------------------
# Window extraction on the doubling chain
# ---------------------------------------------------------------------------


def doubling_window_examples(max_g: int = 12, census_max_g: int = 9) -> Dict[str, Any]:
    rows = []
    for g in range(1, max_g + 1):
        b = doubling_chain(g, bit=1)
        N = 1 << (g - 1) if g >= 1 else 0
        depth = slp1_depth(b)
        stats = slp1_query_stats(b)
        bounds = window_cover_bounds(depth)
        row: Dict[str, Any] = {
            "g": g,
            "expanded_length": N,
            "depth": depth,
            "point_min_visits": stats["min_visits"],
            "point_max_visits": stats["max_visits"],
            "point_all_equal_g": stats["min_visits"] == g and stats["max_visits"] == g,
            "self_similar": is_self_similar_doubling_chain(b),
            "sharing_aware_window_record_reads": g,
            "bounds": bounds,
        }
        if g <= census_max_g:
            max_cover = 0
            max_visits = 0
            max_visit_len = 0
            max_visit_start = 0
            intervals = 0
            full = slp1_expand(b, max_len=max(4096, N))
            expand_cache: Dict[int, Tuple[int, ...]] = {}
            for s in range(N):
                for L in range(1, N - s + 1):
                    detail = window_cover_details(
                        b, s, L, full=full, expand_cache=expand_cache
                    )
                    if not detail["matches_expansion"]:
                        raise AssertionError("cover expansion mismatch")
                    if detail["cover_size"] > max_cover:
                        max_cover = detail["cover_size"]
                    if detail["visits"] > max_visits:
                        max_visits = detail["visits"]
                        max_visit_len = L
                        max_visit_start = s
                    intervals += 1
            row.update(
                {
                    "all_intervals_checked": intervals,
                    "max_cover_size": max_cover,
                    "max_cover_matches_bound": max_cover
                    == (1 if g <= 2 else 2 * g - 4),
                    "max_visits": max_visits,
                    "max_visits_matches_bound": max_visits
                    == (1 if g == 1 else (2 if g == 2 else 4 * g - 7)),
                    "max_visits_window_start": max_visit_start,
                    "max_visits_window_length": max_visit_len,
                }
            )
            if g >= 3:
                internal = window_cover_details(b, 1, N - 2, full=full, expand_cache=expand_cache)
                prefix = window_cover_details(b, 0, N - 1, full=full, expand_cache=expand_cache)
                row.update(
                    {
                        "internal_window_cover": internal["cover_size"],
                        "internal_window_visits": internal["visits"],
                        "internal_window_is_tight": internal["cover_size"]
                        == 2 * g - 4
                        and internal["visits"] == 4 * g - 7,
                        "prefix_window_cover": prefix["cover_size"],
                        "prefix_window_visits": prefix["visits"],
                        "prefix_window_is_tight": prefix["cover_size"] == g - 1
                        and prefix["visits"] == 2 * g - 2,
                    }
                )
        # Whole-string extraction reads only the root (full-cover call).
        whole = window_cover_details(b, 0, N)
        row["whole_string_visits"] = whole["visits"]
        row["whole_string_cover_size"] = whole["cover_size"]
        rows.append(row)
    return {"rows": rows, "max_g": max_g, "census_max_g": census_max_g}


# ---------------------------------------------------------------------------
# Visit-sum identity and named grammar comparisons
# ---------------------------------------------------------------------------


def grammar_family_builders() -> List[Tuple[str, SLP1Builder]]:
    random16 = lcg_bits(16, seed=271828182)
    return [
        ("doubling_g7", doubling_chain(7, bit=1)),
        ("doubling_g10", doubling_chain(10, bit=1)),
        ("periodic_01_32", periodic_builder(32)),
        ("balanced_random16", slp1_from_word(random16)),
        ("left_fold_random16", slp1_left_fold(random16)),
    ]


def visit_identity_examples() -> Dict[str, Any]:
    rows = []
    for name, slp in grammar_family_builders():
        census = point_query_census(slp)
        bits = slp1_program_bits(slp)
        reachable_nodes = len(slp.nodes)
        depth = slp1_depth(slp)
        N = bits["expanded_length"]
        # Exact first q (prefix positions queried) where census total ops wins.
        q_min = None
        running = 0
        for q in range(1, N + 1):
            running += point_query_visit_count(slp, q - 1)
            if reachable_nodes + N < running:
                q_min = q
                break
        rows.append(
            {
                "name": name,
                "g": len(slp.nodes),
                "N": N,
                "depth": depth,
                "program_bits": bits["program_bits"],
                "explicit_bits": bits["explicit_bits"],
                "min_visits": census["min_visits"],
                "max_visits": census["max_visits"],
                "sum_visits": census["sum_visits"],
                "predicted_sum_visits": census["predicted_sum_visits"],
                "identity_holds": census["identity_holds"],
                "sum_visits_over_Ng_exact_num": census["sum_visits"],
                "sum_visits_over_Ng_exact_den": N * len(slp.nodes),
                "census_record_reads": reachable_nodes,
                "census_total_ops_all_cells": reachable_nodes + 2 * N,
                "independent_total_ops_all_cells": census["sum_visits"] + N,
                "first_prefix_q_census_beats_independent_total_ops": q_min,
            }
        )
    return {"rows": rows}


# ---------------------------------------------------------------------------
# Window vs point queries vs full census on named grammars
# ---------------------------------------------------------------------------


def window_strategy_examples() -> Dict[str, Any]:
    random16 = lcg_bits(16, seed=271828182)
    builders = [
        ("balanced_random16", slp1_from_word(random16)),
        ("left_fold_random16", slp1_left_fold(random16)),
        ("periodic_01_32", periodic_builder(32)),
    ]
    rows = []
    for name, slp in builders:
        N = slp.nodes[slp.root].length
        g = len(slp.nodes)
        pairs = sorted(
            {
                (start, L)
                for start in (0, N // 2, N - 1)
                for L in (1, 4, min(8, N - start), N - start)
                if L > 0 and start + L <= N
            }
        )
        for start, L in pairs:
            detail = window_cover_details(slp, start, L)
            positions = list(range(start, start + L))
            q_costs = query_set_costs(slp, positions)
            rows.append(
                {
                    "name": name,
                    "g": g,
                    "N": N,
                    "start": start,
                    "length": L,
                    "window_cover_size": detail["cover_size"],
                    "window_decomp_visits": detail["visits"],
                    "window_occurrence_total_ops": detail["occurrence_total_ops"],
                    "window_memoized_total_ops": detail["memoized_total_ops"],
                    "independent_point_total_ops": q_costs["independent_total_ops"],
                    "window_occurrence_beats_independent": detail[
                        "occurrence_total_ops"
                    ]
                    < q_costs["independent_total_ops"],
                    "window_memoized_beats_independent": detail[
                        "memoized_total_ops"
                    ]
                    < q_costs["independent_total_ops"],
                    "census_total_ops_for_block": g + N + L,
                    "matches_expansion": detail["matches_expansion"],
                }
            )
    return {"rows": rows}


# ---------------------------------------------------------------------------
# Batch CA cone examples
# ---------------------------------------------------------------------------


def cone_batch_examples() -> Dict[str, Any]:
    N = 32
    T = 8
    slp = periodic_builder(N)
    g = len(slp.nodes)
    depth = slp1_depth(slp)
    levels_bits = slp1_expand(slp)
    # Formula table for q contiguous targets.
    q_rows = []
    for q in (1, 2, 4, 8, 16, 32):
        formula = cone_batch_formula(N, T, q)
        targets = list(range(q))
        batch = ca_cone_batch_from_slp(slp, 30, T, targets, N)
        single = ca_cone_batch_from_slp(slp, 30, T, [0], N)
        explicit = ca_simulate_ring_grid(30, levels_bits, T)
        matches = all(
            batch["result_map"][t] == explicit[T - 1][t] for t in targets
        )
        q_rows.append(
            {
                "q": q,
                "formula_rule_evals": formula["rule_evals"],
                "formula_base_queries": formula["base_queries"],
                "batch_rule_evals": batch["rule_evals"],
                "batch_base_queries": batch["base_queries"],
                "batch_slp_visits": batch["slp_visits"],
                "batch_total_work": batch["total_work"],
                "matches_formula": batch["rule_evals"] == formula["rule_evals"]
                and batch["base_queries"] == formula["base_queries"],
                "matches_explicit": matches,
                "independent_rule_evals": q * single["rule_evals"],
                "independent_base_queries": q * single["base_queries"],
                "saved_rule_evals": q * single["rule_evals"] - batch["rule_evals"],
                "explicit_expand_and_simulate_ops": g + N + N * T,
                "batch_beats_explicit_expand": batch["total_work"] + q
                < g + N + N * T,
            }
        )
    # Exact first target-block width q where shared cone loses to expansion.
    first_loss = None
    explicit_ops = g + N + N * T
    for q in range(1, N + 1):
        b = ca_cone_batch_from_slp(slp, 30, T, list(range(q)), N)
        if b["total_work"] + q >= explicit_ops:
            first_loss = q
            break
    # Wrap saturation table on N=8.
    slp8 = periodic_builder(8)
    wrap_rows = []
    for T8 in range(1, 8):
        for q in (1, 3, 8):
            formula = cone_batch_formula(8, T8, q)
            batch = ca_cone_batch_from_slp(slp8, 30, T8, list(range(q)), 8)
            wrap_rows.append(
                {
                    "N": 8,
                    "T": T8,
                    "q": q,
                    "formula_rule_evals": formula["rule_evals"],
                    "formula_base_queries": formula["base_queries"],
                    "matches_formula": batch["rule_evals"] == formula["rule_evals"]
                    and batch["base_queries"] == formula["base_queries"],
                }
            )
    return {
        "ring_width": N,
        "time": T,
        "grammar_g": g,
        "grammar_depth": depth,
        "q_rows": q_rows,
        "first_q_batch_exceeds_explicit": first_loss,
        "wrap_rows": wrap_rows,
    }


# ---------------------------------------------------------------------------
# Additive rule dependency masks and nilpotency / period tables
# ---------------------------------------------------------------------------


def additive_support_examples() -> Dict[str, Any]:
    rules = (90, 102, 150, 170, 204)
    rows = []
    for N in (8, 16):
        slp = periodic_builder(N)
        initial = slp1_expand(slp)
        for rule in rules:
            for T in range(0, N + 1):
                query = additive_query_from_slp(slp, rule, T, 0, N)
                explicit = ca_simulate_ring_grid(rule, initial, T) if T > 0 else (
                    initial,
                )
                actual = explicit[T - 1][0] if T > 0 else initial[0]
                rows.append(
                    {
                        "N": N,
                        "rule": rule,
                        "T": T,
                        "support_size": query["support_size"],
                        "generic_base_queries": min(N, 2 * T + 1),
                        "raw_rule90_terms": (1 << bin(T).count("1"))
                        if rule == 90
                        else None,
                        "slp_visits": query["slp_visits"],
                        "result_bit": query["result_bit"],
                        "matches_explicit": query["result_bit"] == actual,
                        "total_work": query["total_work"],
                    }
                )
    # Exact nilpotency / period operator-level checks for N=2^k.
    operator_rows = []
    for N in (2, 4, 8, 16):
        kernel90 = additive_kernel(90)
        kernel102 = additive_kernel(102)
        kernel150 = additive_kernel(150)
        period150 = rule150_period(N)
        nonzero_before_nil90 = all(
            dependency_coefficients(kernel90, N, T) == rule90_expected_offsets(N, T)
            and (dependency_coefficients(kernel90, N, T) == ()) == (T >= N // 2)
            for T in range(0, 2 * N + 1)
        )
        formula102 = all(
            dependency_coefficients(kernel102, N, T) == rule102_expected_offsets(N, T)
            and (dependency_coefficients(kernel102, N, T) == ()) == (T >= N)
            for T in range(0, 2 * N + 1)
        )
        period_ok = all(
            dependency_coefficients(kernel150, N, T)
            == dependency_coefficients(kernel150, N, T % period150)
            and dependency_coefficients(kernel150, N, T % period150) != ()
            for T in range(0, 2 * N + 1)
            if T % period150 != 0
        )
        operator_rows.append(
            {
                "N": N,
                "kernel90": kernel90,
                "kernel102": kernel102,
                "kernel150": kernel150,
                "rule90_matches_nilpotency_formula": nonzero_before_nil90,
                "rule102_matches_nilpotency_formula": formula102,
                "rule150_period": period150,
                "rule150_matches_period_formula": period_ok,
                "rule90_identity_at_half": dependency_coefficients(
                    kernel90, N, N // 2
                )
                == (),
                "rule150_identity_at_period": dependency_coefficients(
                    kernel150, N, period150
                )
                == (0,),
            }
        )
    return {"rows": rows, "operator_rows": operator_rows}


# ---------------------------------------------------------------------------
# Bounded essential-variable tables (nonlinear rules)
# ---------------------------------------------------------------------------


def nonlinear_dependency_examples() -> Dict[str, Any]:
    rows = []
    for N in (6, 8):
        for rule in (30, 110, 128, 254):
            for T in (1, 2, 3):
                B = min(N, 2 * T + 1)
                table = simulate_rule_ring_table(rule, N, T)
                counts = []
                for target in range(N):
                    ess = essential_variables_from_table(table, N, target)
                    counts.append(len(ess))
                rows.append(
                    {
                        "N": N,
                        "rule": rule,
                        "T": T,
                        "generic_cone_base_queries": B,
                        "min_essential": min(counts),
                        "max_essential": max(counts),
                        "all_targets_same_essential_count": len(set(counts)) == 1,
                        "all_cone_cells_essential": all(c == B for c in counts),
                    }
                )
    return {"rows": rows}


# ---------------------------------------------------------------------------
# Representation size vs algorithm-artifact witnesses
# ---------------------------------------------------------------------------


def artifact_witness_examples() -> Dict[str, Any]:
    # Same represented word, same g=5 and N=4, two different depths.
    word = (0, 0, 0, 1)
    bal = SLP1Builder()
    t0 = bal.bit(0)
    t1 = bal.bit(1)
    n01 = bal.cat(t0, t1)  # (0,1)
    n00 = bal.cat(t0, t0)  # (0,0)
    bal.root = bal.cat(n00, n01)  # (0,0,0,1)
    left = SLP1Builder()
    t0 = left.bit(0)
    t1 = left.bit(1)
    cur = left.cat(t0, t0)  # (0,0)
    cur = left.cat(cur, t0)  # (0,0,0)
    left.root = left.cat(cur, t1)  # (0,0,0,1)
    pair = []
    for label, slp in (("depth3_pair", bal), ("depth4_pair", left)):
        census = point_query_census(slp)
        pair.append(
            {
                "label": label,
                "g": len(slp.nodes),
                "N": slp.nodes[slp.root].length,
                "word": slp1_expand(slp),
                "depth": slp1_depth(slp),
                "max_visits": census["max_visits"],
                "sum_visits": census["sum_visits"],
                "min_visits": census["min_visits"],
            }
        )
    # Right-side vs left-fold shapes for a 16-bit word.
    random16 = lcg_bits(16, seed=271828182)
    balanced = slp1_from_word(random16)
    leftfold = slp1_left_fold(random16)
    shape_rows = []
    for label, slp in (("balanced_dyadic", balanced), ("left_fold", leftfold)):
        census = point_query_census(slp)
        bits = slp1_program_bits(slp)
        shape_rows.append(
            {
                "label": label,
                "g": len(slp.nodes),
                "N": bits["expanded_length"],
                "depth": slp1_depth(slp),
                "min_visits": census["min_visits"],
                "max_visits": census["max_visits"],
                "sum_visits": census["sum_visits"],
                "program_bits": bits["program_bits"],
            }
        )
    # Chain: canonical cover worst case vs sharing-aware optimal.
    chain = doubling_chain(9, bit=1)
    N = chain.nodes[chain.root].length
    internal = window_cover_details(chain, 1, N - 2)
    return {
        "same_g_same_N_same_word_pair": pair,
        "shape_rows": shape_rows,
        "chain_canonical_vs_sharing": {
            "g": len(chain.nodes),
            "N": N,
            "canonical_cover_visits_internal_window": internal["visits"],
            "canonical_cover_size_internal_window": internal["cover_size"],
            "sharing_aware_record_reads": len(chain.nodes),
            "sharing_aware_saves_factor_num": internal["visits"],
            "sharing_aware_saves_factor_den": len(chain.nodes),
        },
    }


# ---------------------------------------------------------------------------
# Aggregate
# ---------------------------------------------------------------------------


def collect_examples() -> Dict[str, Any]:
    return {
        "doubling_window": doubling_window_examples(),
        "visit_identity": visit_identity_examples(),
        "window_strategy": window_strategy_examples(),
        "cone_batch": cone_batch_examples(),
        "additive_support": additive_support_examples(),
        "nonlinear_dependency": nonlinear_dependency_examples(),
        "artifact_witness": artifact_witness_examples(),
    }
