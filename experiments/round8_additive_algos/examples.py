"""Deterministic Round-8 lane A2 example tables and exact ratios."""

from __future__ import annotations

from math import gcd
from typing import Any, Dict, List, Sequence, Tuple

from . import core as c

from experiments.round7_slp_algorithms import core as r7


def exact_ratio(num: int, den: int) -> Dict[str, Any]:
    if den == 0:
        raise ZeroDivisionError("zero denominator")
    g = gcd(abs(num), abs(den))
    n = num // g
    d = den // g
    if d < 0:
        n, d = -n, -d
    return {"numerator": n, "denominator": d, "exact": f"{n}/{d}"}


def _lcg_word(n: int, seed: int = 1) -> Tuple[int, ...]:
    x = seed & 0xFFFF
    out = []
    for _ in range(n):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        out.append((x >> 16) & 1)
    return tuple(out)


# ---------------------------------------------------------------------------
# Special T = 2^L - 1: arbitrary SLP O(g) queries at huge T
# ---------------------------------------------------------------------------


def special_T_huge_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    word = _lcg_word(7, 61)
    padded = word + (0,) * (16 - len(word))
    dslp = r7.canonical_dyadic_from_word(padded)
    left = r7.slp_left_fold(word)
    builders = [("left_fold", left), ("balanced", r7.slp_from_word(word))]
    rules = [60, 90, 102, 150, 195, 165, 153, 105]
    for L in (16, 32, 64, 100, 128):
        T = (1 << L) - 1
        for rule in rules:
            for target in (0, 3, 6):
                want = r7.predict_dyadic(dslp, rule, T, target, model="infinite")[
                    "bit"
                ]
                for gname, slp in builders:
                    res = c.predict_all_ones_T(slp, rule, L, target)
                    rows.append(
                        {
                            "grammar": gname,
                            "grammar_nodes": len(r7.reachable_node_ids(slp)),
                            "grammar_program_bits": r7.slp_program_bits(slp)[
                                "program_bits"
                            ],
                            "explicit_row_bits": slp.length,
                            "rule": rule,
                            "L": L,
                            "time_bits": L,
                            "target": target,
                            "bit": res["bit"],
                            "padded_dyadic_bit": want,
                            "agrees": res["bit"] == want,
                            "range_visits": res["range_visits"],
                            "range_cover_nodes": res["range_cover_nodes"],
                            "node_parity_evaluations": res["node_parity_evaluations"],
                            "visits_to_explicit_bits": exact_ratio(
                                res["range_visits"], slp.length
                            ),
                        }
                    )
    return rows


# ---------------------------------------------------------------------------
# Offset-residue state growth on separator families
# ---------------------------------------------------------------------------


def offset_state_growth_rows(max_k: int = 10) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for rich in (False, True):
        for k in range(1, max_k + 1):
            info = c.separator_family_slp(k, rich)
            slp = info["slp"]
            N = info["length"]
            Ltime = 2 * k + 1
            T = (1 << Ltime) - 1
            target = 123 % N
            off = c.predict_offset_dp(slp, 150, T, target, model="infinite")
            short = c.predict_all_ones_T(slp, 150, Ltime, target)
            up = c.offset_table_upper_bound(slp)
            bits = r7.slp_program_bits(slp)
            rows.append(
                {
                    "rich": rich,
                    "k": k,
                    "grammar_nodes": info["grammar_nodes_reachable"],
                    "length": N,
                    "height_ceil_log2": r7.ceil_log2(N),
                    "program_bits": bits["program_bits"],
                    "explicit_row_bits": N,
                    "time_bits": Ltime,
                    "memo_states": off["memo_states"],
                    "max_states_one_node": off["max_states_one_node"],
                    "full_table_entries_upper_bound": up["full_table_entries"],
                    "matrix_multiplications": off["matrix_multiplications"],
                    "matrix_adds": off["matrix_adds"],
                    "declared_state_bits": off["declared_state_bits"],
                    "declared_memory_bits": off["declared_memory_bits"],
                    "all_ones_shortcut_visits": short["range_visits"],
                    "bit": off["bit"],
                    "all_ones_bit": short["bit"],
                    "agrees": off["bit"] == short["bit"],
                    "states_to_grammar_nodes": exact_ratio(
                        off["memo_states"], info["grammar_nodes_reachable"]
                    ),
                    "max_one_node_to_grammar_nodes": exact_ratio(
                        off["max_states_one_node"], info["grammar_nodes_reachable"]
                    ),
                    "full_table_to_grammar_nodes": exact_ratio(
                        up["full_table_entries"], info["grammar_nodes_reachable"]
                    ),
                }
            )
    return rows



# ---------------------------------------------------------------------------
# Frobenius-term baseline on the separator family (resource comparison)
# ---------------------------------------------------------------------------


def term_baseline_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for k in range(1, 5):
        info = c.separator_family_slp(k, False)
        slp = info["slp"]
        N = info["length"]
        Ltime = 2 * k + 1
        T = (1 << Ltime) - 1
        target = 123 % N
        for rule in (90, 150):
            D = r7.polynomial_terms(rule)
            td = r7.frobenius_terms(
                D,
                T,
                modulus=None,
                max_terms=2000000,
                max_updates=20000000,
            )
            terms_res = r7.predict_slp_terms(
                slp,
                rule,
                T,
                target,
                model="infinite",
                max_terms=2000000,
                max_updates=20000000,
            )
            fast = c.predict_all_ones_T(slp, rule, Ltime, target)
            rows.append(
                {
                    "k": k,
                    "rule": rule,
                    "grammar_nodes": info["grammar_nodes_reachable"],
                    "length": N,
                    "time_bits": Ltime,
                    "term_support_size": td["support_size"],
                    "term_updates": td["term_updates"],
                    "terms_in_range": terms_res["terms_in_range"],
                    "slp_queries": terms_res["slp_queries"],
                    "slp_node_visits": terms_res["slp_node_visits"],
                    "term_bit": terms_res["bit"],
                    "all_ones_bit": fast["bit"],
                    "agrees": terms_res["bit"] == fast["bit"],
                    "support_to_grammar_nodes": exact_ratio(
                        td["support_size"], info["grammar_nodes_reachable"]
                    ),
                    "visits_to_grammar_nodes": exact_ratio(
                        terms_res["slp_node_visits"],
                        info["grammar_nodes_reachable"],
                    ),
                }
            )
    return rows


# ---------------------------------------------------------------------------
# Canonical dyadic recompression growth on separator families
# ---------------------------------------------------------------------------


def dyadic_recompression_rows(max_k: int = 8) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for rich in (False, True):
        for k in range(1, max_k + 1):
            info = c.separator_family_slp(k, rich)
            word = r7.slp_expand(info["slp"], max_len=1 << 17)
            stats = c.canonical_dyadic_stats_from_word(
                word, max_padded_length=1 << 18
            )
            level_k = next(
                row["distinct_blocks"]
                for row in stats["levels"]
                if row["level"] == k
            )
            bits = r7.slp_program_bits(info["slp"])
            rows.append(
                {
                    "rich": rich,
                    "k": k,
                    "grammar_nodes": info["grammar_nodes_reachable"],
                    "length": info["length"],
                    "padded_length": stats["padded_length"],
                    "height": stats["height"],
                    "program_bits": bits["program_bits"],
                    "explicit_bits_with_header": bits["explicit_bits_with_header"],
                    "dyadic_nodes": stats["distinct_dyadic_nodes"],
                    "level_k_distinct_blocks": level_k,
                    "provable_level_k_lower_bound": (1 << k) + 1,
                    "dyadic_nodes_to_grammar_nodes": exact_ratio(
                        stats["distinct_dyadic_nodes"],
                        info["grammar_nodes_reachable"],
                    ),
                    "program_bits_to_explicit_bits": exact_ratio(
                        bits["program_bits"], bits["explicit_bits_with_header"]
                    ),
                }
            )
    return rows


# ---------------------------------------------------------------------------
# Unaligned padded periodic family: cheap canonical recompression but large
# offset-residue state demand on the supplied unbalanced grammar
# ---------------------------------------------------------------------------


def unaligned_padded_rows(max_k: int = 8) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    huge_T = (1 << 70) + (1 << 40) + 12345
    for k in range(2, max_k + 1):
        info = c.unaligned_padded_periodic_family(k)
        slp = info["slp"]
        N = slp.length
        word = r7.slp_expand(slp, max_len=1 << 16)
        dslp, stats = c.canonical_dyadic_slp_from_word(
            word, max_padded_length=1 << 16
        )
        off_ring = c.predict_offset_dp(slp, 150, huge_T, 3 % N, model="ring")
        off_inf = c.predict_offset_dp(slp, 150, huge_T, 3 % N, model="infinite")
        fast_ring = r7.predict_dyadic(dslp, 150, huge_T, 3 % N, model="ring")
        fast_inf = r7.predict_dyadic(dslp, 150, huge_T, 3 % N, model="infinite")
        bits = r7.slp_program_bits(slp)
        rows.append(
            {
                "k": k,
                "pattern": list(info["pattern"]),
                "grammar_nodes": info["grammar_nodes_reachable"],
                "macro_length": info["macro_length"],
                "repeat_count": info["repeat_count"],
                "unpadded_length": info["unpadded_length"],
                "padded_length": N,
                "height": info["H"],
                "padding_length": info["padding_length"],
                "program_bits": bits["program_bits"],
                "explicit_row_bits": N,
                "time_bits": 70,
                "canonical_nodes": stats["distinct_dyadic_nodes"],
                "canonical_nodes_to_grammar_nodes": exact_ratio(
                    stats["distinct_dyadic_nodes"],
                    info["grammar_nodes_reachable"],
                ),
                "offset_ring_states": off_ring["memo_states"],
                "offset_ring_max_one_node": off_ring["max_states_one_node"],
                "offset_infinite_states": off_inf["memo_states"],
                "offset_infinite_max_one_node": off_inf["max_states_one_node"],
                "offset_ring_matrix_multiplications": off_ring[
                    "matrix_multiplications"
                ],
                "ring_bit": off_ring["bit"],
                "canonical_ring_bit": fast_ring["bit"],
                "ring_agrees": off_ring["bit"] == fast_ring["bit"],
                "infinite_bit": off_inf["bit"],
                "canonical_infinite_bit": fast_inf["bit"],
                "infinite_agrees": off_inf["bit"] == fast_inf["bit"],
                "offset_ring_states_to_grammar_nodes": exact_ratio(
                    off_ring["memo_states"], info["grammar_nodes_reachable"]
                ),
                "offset_ring_max_one_node_to_grammar_nodes": exact_ratio(
                    off_ring["max_states_one_node"],
                    info["grammar_nodes_reachable"],
                ),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Huge canonical-dyadic comparison: offset-residue DP vs Round-7 dyadic path
# ---------------------------------------------------------------------------


def large_canonical_comparison_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    # (a) delta rows
    for H in (16, 32, 64, 128):
        N = 1 << H
        seed = 123456789 % N
        T = (1 << (H - 1)) + (1 << (H // 2)) + 7
        slp = r7.dyadic_delta(H, seed)
        nodes = len(r7.reachable_node_ids(slp))
        bits = r7.slp_program_bits(slp)
        for rule in (90, 150):
            target = seed
            off = c.predict_offset_dp(slp, rule, T, target, model="ring")
            fast = r7.predict_dyadic(slp, rule, T, target, model="ring")
            form = r7.predict_delta_formula(
                rule, T, target, model="ring", N=N, seed_pos=seed
            )
            rows.append(
                {
                    "kind": "dyadic_delta_ring",
                    "H": H,
                    "rule": rule,
                    "time_bits": T.bit_length(),
                    "grammar_nodes": nodes,
                    "program_bits": bits["program_bits"],
                    "explicit_row_bits": N,
                    "offset_memo_states": off["memo_states"],
                    "offset_matrix_multiplications": off["matrix_multiplications"],
                    "dyadic_matrix_multiplications": fast["matrix_multiplications"],
                    "offset_declared_memory_bits": off["declared_memory_bits"],
                    "dyadic_declared_memory_bits": fast["declared_memory_bits"],
                    "offset_bit": off["bit"],
                    "dyadic_bit": fast["bit"],
                    "formula_bit": form["bit"],
                    "agrees": off["bit"] == fast["bit"] == form["bit"],
                    "dyadic_shortcut_zero": fast["shortcut_zero"],
                    "offset_muls_to_dyadic_muls": (
                        exact_ratio(
                            off["matrix_multiplications"],
                            fast["matrix_multiplications"],
                        )
                        if fast["matrix_multiplications"] > 0
                        else None
                    ),
                    "program_bits_to_explicit_bits": exact_ratio(
                        bits["program_bits"], N
                    ),
                    "states_to_grammar_nodes": exact_ratio(
                        off["memo_states"], nodes
                    ),
                }
            )
    # (b) periodic pattern rows
    pattern = (1, 0, 1, 1)
    huge_T = (1 << 70) + (1 << 40) + 12345
    for H in (16, 32, 64, 96):
        N = 1 << H
        slp = r7.dyadic_periodic_pattern(H, pattern)
        nodes = len(r7.reachable_node_ids(slp))
        bits = r7.slp_program_bits(slp)
        for rule in (90, 150):
            target = 12345 % N
            off = c.predict_offset_dp(slp, rule, huge_T, target, model="ring")
            fast = r7.predict_dyadic(slp, rule, huge_T, target, model="ring")
            form = r7.periodic_row_formula(pattern, rule, huge_T, target)
            rows.append(
                {
                    "kind": "dyadic_periodic_ring",
                    "H": H,
                    "rule": rule,
                    "time_bits": huge_T.bit_length(),
                    "grammar_nodes": nodes,
                    "program_bits": bits["program_bits"],
                    "explicit_row_bits": N,
                    "offset_memo_states": off["memo_states"],
                    "offset_matrix_multiplications": off["matrix_multiplications"],
                    "dyadic_matrix_multiplications": fast["matrix_multiplications"],
                    "offset_declared_memory_bits": off["declared_memory_bits"],
                    "dyadic_declared_memory_bits": fast["declared_memory_bits"],
                    "offset_bit": off["bit"],
                    "dyadic_bit": fast["bit"],
                    "formula_bit": form["bit"],
                    "agrees": off["bit"] == fast["bit"] == form["bit"],
                    "dyadic_shortcut_zero": fast["shortcut_zero"],
                    "offset_muls_to_dyadic_muls": (
                        exact_ratio(
                            off["matrix_multiplications"],
                            fast["matrix_multiplications"],
                        )
                        if fast["matrix_multiplications"] > 0
                        else None
                    ),
                    "program_bits_to_explicit_bits": exact_ratio(
                        bits["program_bits"], N
                    ),
                    "states_to_grammar_nodes": exact_ratio(
                        off["memo_states"], nodes
                    ),
                }
            )
    return rows


# ---------------------------------------------------------------------------
# Non-dyadic ring cyclic-offset obstruction: 2-kernel linear representation
# ---------------------------------------------------------------------------


def ring_kernel_contrast_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    # Rule 90, T=1 contrast across dyadic widths, 3*2^k widths, and odd widths.
    width_groups = {
        "dyadic_2^k": [2, 4, 8, 16, 32, 64],
        "odd_part_3": [3, 6, 12, 24, 48, 96],
        "odd_mixed": [5, 7, 15, 17, 19, 31],
    }
    for group, widths in width_groups.items():
        for N in widths:
            vec = c.ring_polynomial_vector(90, 1, N)
            res = c.two_kernel_closure_periodic(vec, N, cap=100000)
            rows.append(
                {
                    "group": group,
                    "N": N,
                    "odd_part": c.odd_part(N),
                    "rule": 90,
                    "T": 1,
                    "kernel_size": res["kernel_size"],
                    "span_rank": res["span_rank"],
                    "capped": res["capped"],
                    "rank_to_N": exact_ratio(res["span_rank"] or 0, N),
                }
            )
    # Full dense time on a small odd ring: still large kernel on the odd part.
    for N, rule, T in ((7, 150, 3), (15, 150, 7), (17, 90, 1), (61, 90, 1)):
        vec = c.ring_polynomial_vector(rule, T, N)
        res = c.two_kernel_closure_periodic(vec, N, cap=100000)
        rows.append(
            {
                "group": "extra_contrast",
                "N": N,
                "odd_part": c.odd_part(N),
                "rule": rule,
                "T": T,
                "kernel_size": res["kernel_size"],
                "span_rank": res["span_rank"],
                "capped": res["capped"],
                "rank_to_N": exact_ratio(res["span_rank"] or 0, N),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Exact counterexample witness rows
# ---------------------------------------------------------------------------


def counterexample_witness_rows() -> Dict[str, Any]:
    # Padded-dyadic candidate on non-dyadic ring: smallest explicit witnesses.
    padded_witnesses = []
    for N, word, rule, T, i in (
        (3, (1, 0, 0), 60, 3, 0),
        (3, (1, 0, 0), 90, 1, 2),
        (5, (1, 0, 0, 0, 0), 90, 1, 4),
        (6, _lcg_word(6, 85), 60, 2, 0),
        (7, _lcg_word(7, 86), 60, 1, 0),
    ):
        slp = r7.slp_from_word(word)
        cand = c.predict_ring_via_dyadic_padding(slp, rule, T, i)["bit"]
        true = r7.predict_slp_terms(
            slp, rule, T, i, model="ring", max_terms=200000
        )["bit"]
        padded_witnesses.append(
            {
                "N": N,
                "word": list(word),
                "rule": rule,
                "T": T,
                "i": i,
                "padded_dyadic_candidate_bit": cand,
                "true_ring_bit": true,
                "mismatch": cand != true,
            }
        )
    # Naive height-only recurrence: smallest explicit witnesses.
    naive_witnesses = []
    for n, word, rule, T, i in (
        (3, (1, 1, 0), 90, 0, 2),
        (3, (1, 1, 0), 90, 1, 2),
        (3, (1, 1, 0), 150, 0, 2),
        (3, (0, 1, 1), 150, 1, 0),
    ):
        slp = r7.slp_from_word(word)
        cand = c.predict_naive_height_dp(slp, rule, T, i)["bit"]
        true = r7.predict_slp_terms(
            slp, rule, T, i, model="infinite", max_terms=200000
        )["bit"]
        naive_witnesses.append(
            {
                "n": n,
                "word": list(word),
                "rule": rule,
                "T": T,
                "i": i,
                "naive_height_candidate_bit": cand,
                "true_infinite_bit": true,
                "mismatch": cand != true,
            }
        )
    return {
        "padded_dyadic_ring_witnesses": padded_witnesses,
        "naive_height_dp_witnesses": naive_witnesses,
    }


def collect_examples() -> Dict[str, Any]:
    return {
        "special_T_huge_rows": special_T_huge_rows(),
        "offset_state_growth_rows": offset_state_growth_rows(max_k=10),
        "term_baseline_rows": term_baseline_rows(),
        "dyadic_recompression_rows": dyadic_recompression_rows(max_k=8),
        "unaligned_padded_rows": unaligned_padded_rows(max_k=8),
        "large_canonical_comparison_rows": large_canonical_comparison_rows(),
        "ring_kernel_contrast_rows": ring_kernel_contrast_rows(),
        "counterexample_witness_rows": counterexample_witness_rows(),
    }
