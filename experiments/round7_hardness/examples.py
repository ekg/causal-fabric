"""Exact small families, tables and boundary rows for Round-7 lane 7.

Every value is an exact integer, boolean, tuple or dict entry.  The tables
keep local theorems, exact finite checks and externally cited results in
separate fields so the committed JSON can be audited mechanically.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

from .core import (
    SLP,
    binary_int_bits,
    binary_time_bits,
    build_periodic_seed_slp,
    ceil_log2,
    complement_rule,
    cone_eval_count_formula,
    cone_init_count_formula,
    evolve_ring,
    expand_repeats,
    is_affine_rule,
    is_left_permutive,
    is_linear_rule,
    is_right_permutive,
    lift_arithmetic,
    periodic_predict,
    reflect_rule,
    rule_orbit,
    rule_output,
    transform_slp,
    unary_time_bits,
)


# ---------------------------------------------------------------------------
# Rule symmetry orbit table
# ---------------------------------------------------------------------------


def all_rule_orbits() -> Dict[str, Any]:
    orbits: Dict[Tuple[int, ...], int] = {}
    for rule in range(256):
        orb = rule_orbit(rule)
        orbits[orb] = orbits.get(orb, 0) + 1
    size_counts: Dict[str, int] = {}
    for orb in orbits:
        key = str(len(orb))
        size_counts[key] = size_counts.get(key, 0) + 1
    return {
        "orbit_count": len(orbits),
        "orbit_size_distribution": size_counts,
        "rule_110_orbit": list(rule_orbit(110)),
        "rule_30_orbit": list(rule_orbit(30)),
        "orbit_intersection": sorted(set(rule_orbit(110)) & set(rule_orbit(30))),
    }


def focus_rules_structural_table() -> List[Dict[str, Any]]:
    focus = [110, 124, 137, 193, 30, 86, 135, 149, 90, 150, 204, 0, 255]
    rows: List[Dict[str, Any]] = []
    for rule in focus:
        rows.append(
            {
                "rule": rule,
                "orbit": list(rule_orbit(rule)),
                "linear": is_linear_rule(rule),
                "affine": is_affine_rule(rule),
                "left_permutive": is_left_permutive(rule),
                "right_permutive": is_right_permutive(rule),
                "f000": rule_output(rule, 0, 0, 0),
            }
        )
    return rows


def additive_rule_table() -> Dict[str, Any]:
    linear = [r for r in range(256) if is_linear_rule(r)]
    affine = [r for r in range(256) if is_affine_rule(r)]
    return {
        "linear_rules": linear,
        "affine_rules": affine,
        "linear_count": len(linear),
        "affine_count": len(affine),
        "linear_in_110_orbit": sorted(set(linear) & set(rule_orbit(110))),
        "affine_in_110_orbit": sorted(set(affine) & set(rule_orbit(110))),
        "linear_in_30_orbit": sorted(set(linear) & set(rule_orbit(30))),
        "affine_in_30_orbit": sorted(set(affine) & set(rule_orbit(30))),
    }


# ---------------------------------------------------------------------------
# Explicit -> SLP reduction examples
# ---------------------------------------------------------------------------


def _fixed_words() -> Dict[str, Tuple[int, ...]]:
    return {
        "n1_0": (0,),
        "n1_1": (1,),
        "n4_alternating": (1, 0, 1, 0),
        "n8_aperiodic": (1, 0, 0, 1, 1, 1, 0, 1),
        "n16_aperiodic": (1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1),
        "n16_constant": (1,) * 16,
    }


def explicit_to_slp_examples() -> Dict[str, Any]:
    rows = []
    for name, word in _fixed_words().items():
        n = len(word)
        slp = SLP()
        root_bal = slp.from_word(word, balanced=True)
        stats_bal = slp.program_bits(root_bal)
        visits = slp.query_stats_for_all(root_bal)
        root_left = slp.from_word(word, balanced=False)
        stats_left = slp.program_bits(root_left)
        visits_left = slp.query_stats_for_all(root_left)
        expansion_ok = slp.expand(root_bal) == tuple(word)
        left_ok = slp.expand(root_left) == tuple(word)
        rows.append(
            {
                "name": name,
                "length": n,
                "word": list(word),
                "balanced_nodes": stats_bal["nodes"],
                "balanced_depth": stats_bal["depth_nodes"],
                "balanced_total_bits": stats_bal["total_bits"],
                "balanced_min_visits": min(visits),
                "balanced_max_visits": max(visits),
                "left_nodes": stats_left["nodes"],
                "left_depth": stats_left["depth_nodes"],
                "left_total_bits": stats_left["total_bits"],
                "left_min_visits": min(visits_left),
                "left_max_visits": max(visits_left),
                "balanced_expansion_ok": expansion_ok,
                "left_expansion_ok": left_ok,
                "balanced_nodes_within_2n_minus_1": stats_bal["nodes"] <= 2 * n - 1,
                "left_nodes_within_2n_minus_1": stats_left["nodes"] <= 2 * n - 1,
                "depth_bound_balanced": ceil_log2(n) + 1,
            }
        )
    return {
        "rows": rows,
        "max_balanced_nodes": max(r["balanced_nodes"] for r in rows),
        "max_balanced_depth": max(r["balanced_depth"] for r in rows),
        "all_expansions_ok": all(r["balanced_expansion_ok"] for r in rows),
    }


# ---------------------------------------------------------------------------
# Periodic block SLP and constant-period collapse examples
# ---------------------------------------------------------------------------


def doubling_chain_examples(max_g: int = 12) -> Dict[str, Any]:
    rows = []
    for g in range(1, max_g + 1):
        slp = SLP()
        root = slp.bit(0)
        for _ in range(g - 1):
            root = slp.cat(root, root)
        stats = slp.program_bits(root)
        rows.append(
            {
                "g": g,
                "expanded_length": stats["length"],
                "attains_2pow_g_minus_1": stats["length"] == (1 << (g - 1)),
                "depth": stats["depth_nodes"],
                "nodes": stats["nodes"],
                "total_bits": stats["total_bits"],
                "query_visits_at_zero": slp.query_stats(root, 0)[1],
                "query_visits_at_last": slp.query_stats(root, stats["length"] - 1)[1],
                "expansion_ok": slp.expand(root) == (0,) * (1 << (g - 1)),
            }
        )
    return {
        "rows": rows,
        "max_g": max_g,
        "all_attain_bound": all(r["attains_2pow_g_minus_1"] for r in rows),
        "all_depth_g": all(r["depth"] == r["g"] for r in rows),
        "all_expansions_ok": all(r["expansion_ok"] for r in rows),
    }


def slp_transform_examples() -> Dict[str, Any]:
    rows = []
    words = {
        "n8_aperiodic": (1, 0, 0, 1, 1, 1, 0, 1),
        "n16_aperiodic": (1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1),
    }
    for name, word in words.items():
        slp = SLP()
        root = slp.from_word(word, balanced=True)
        base = slp.program_bits(root)
        for reverse in [False, True]:
            for complement in [False, True]:
                new_slp, new_root = transform_slp(
                    slp, root, reverse=reverse, complement=complement
                )
                expected = tuple(word)
                if reverse:
                    expected = tuple(reversed(expected))
                if complement:
                    expected = tuple(1 ^ b for b in expected)
                stats = new_slp.program_bits(new_root)
                rows.append(
                    {
                        "name": name,
                        "reverse": reverse,
                        "complement": complement,
                        "original_nodes": base["nodes"],
                        "transformed_nodes": stats["nodes"],
                        "original_depth": base["depth_nodes"],
                        "transformed_depth": stats["depth_nodes"],
                        "nodes_not_increased": stats["nodes"] <= base["nodes"],
                        "depth_not_increased": stats["depth_nodes"] <= base["depth_nodes"],
                        "expands_to_expected": new_slp.expand(new_root) == expected,
                    }
                )
    return {
        "rows": rows,
        "all_nodes_not_increased": all(r["nodes_not_increased"] for r in rows),
        "all_depths_not_increased": all(r["depth_not_increased"] for r in rows),
        "all_expansions_ok": all(r["expands_to_expected"] for r in rows),
    }


def periodic_slp_examples() -> Dict[str, Any]:
    blocks = {
        "b_10": (1, 0),
        "b_110": (1, 1, 0),
        "b_0001": (0, 0, 0, 1),
    }
    counts = [1, 2, 3, 4, 7, 8, 16, 64, 1024, 1 << 20, 1 << 40]
    rows = []
    for name, block in blocks.items():
        for count in counts:
            slp = SLP()
            block_root = slp.from_word(block, balanced=True)
            root = slp.repeat_block(block_root, count)
            stats = slp.program_bits(root)
            n = len(block) * count
            expansion_ok = True
            if n <= 128:
                expansion_ok = slp.expand(root) == tuple(block) * count
            sample_indices = [0, 1, len(block) - 1, len(block), n - 1]
            queries_ok = all(
                slp.query(root, i) == block[i % len(block)]
                for i in sample_indices
                if 0 <= i < n
            )
            rows.append(
                {
                    "block": name,
                    "block_length": len(block),
                    "count": count,
                    "count_bits": binary_int_bits(count),
                    "total_length": n,
                    "total_length_bits": binary_int_bits(n),
                    "slp_nodes": stats["nodes"],
                    "slp_depth": stats["depth_nodes"],
                    "slp_total_bits": stats["total_bits"],
                    "explicit_row_bits": n,
                    "expansion_ok": expansion_ok,
                    "sampled_queries_ok": queries_ok,
                }
            )
    return {
        "rows": rows,
        "max_nodes_any_count": max(r["slp_nodes"] for r in rows),
        "all_queries_ok": all(r["sampled_queries_ok"] for r in rows),
        "all_expansions_ok": all(r["expansion_ok"] for r in rows),
        "large_count_rows": [
            r for r in rows if r["count"] >= 1024 and r["block"] == "b_10"
        ],
    }


def periodic_seed_slp_example() -> Dict[str, Any]:
    # A toy analog of the Neary-Woods initial row structure:
    # left constant/periodic block ^ L, central seed, right block ^ R.
    rows: List[Dict[str, Any]] = []
    slp = SLP()
    left_block = (0, 1, 0)
    right_block = (1, 1, 0, 1)
    seed = (1, 0, 0, 1, 1)
    for L, R in [(1, 1), (3, 2), (8, 5), (1024, 2048), (1 << 30, 1 << 20)]:
        root = build_periodic_seed_slp(
            slp,
            segments_before_seed=[(left_block, L)],
            seed=seed,
            segments_after_seed=[(right_block, R)],
        )
        stats = slp.program_bits(root)
        n = len(left_block) * L + len(seed) + len(right_block) * R
        expansions_ok = True
        if n <= 20000:
            expected = (
                tuple(left_block) * L + tuple(seed) + tuple(right_block) * R
            )
            expansions_ok = slp.expand(root) == expected
        # Arithmetic query check without expansion.
        positions = [
            0,
            len(left_block) - 1,
            len(left_block) * L,
            len(left_block) * L + len(seed) - 1,
            n - 1,
        ]
        queries_ok = True
        for idx in positions:
            if idx < len(left_block) * L:
                expected_bit = left_block[idx % len(left_block)]
            elif idx < len(left_block) * L + len(seed):
                expected_bit = seed[idx - len(left_block) * L]
            else:
                offset = idx - len(left_block) * L - len(seed)
                expected_bit = right_block[offset % len(right_block)]
            if slp.query(root, idx) != expected_bit:
                queries_ok = False
        row_entry: Dict[str, Any] = {
            "left_count": L,
            "right_count": R,
            "total_length": n,
            "slp_nodes": stats["nodes"],
            "slp_depth": stats["depth_nodes"],
            "slp_total_bits": stats["total_bits"],
            "explicit_row_bits": n,
            "expansions_ok": expansions_ok,
            "sampled_queries_ok": queries_ok,
        }
        rows.append(row_entry)
    return {
        "rows": rows,
        "all_queries_ok": all(r["sampled_queries_ok"] for r in rows),
        "all_expansions_ok": all(r["expansions_ok"] for r in rows),
        "max_slp_nodes": max(r["slp_nodes"] for r in rows),
        "max_depth": max(r["slp_depth"] for r in rows),
    }


def constant_period_collapse_examples() -> Dict[str, Any]:
    # Rule 110 ether is the 14-cell word 00010011011111; on a ring of length
    # N=k*14 the entire row is periodic and evolution is equivalent to the
    # 14-cell ring, regardless of how huge N and T are.
    ether = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)
    rows = []
    for rule in [110, 30, 90, 0, 255]:
        value0, pre, per = periodic_predict(ether, rule, 5, 0)
        value_big, pre_big, per_big = periodic_predict(ether, rule, 5, 1 << 20)
        value_big2, pre_big2, per_big2 = periodic_predict(
            ether, rule, 5, (1 << 40) + 12345
        )
        rows.append(
            {
                "rule": rule,
                "period_block_length": len(ether),
                "preperiod": pre,
                "period": per,
                "value_t0": value0,
                "value_t_2_20": value_big,
                "value_t_2_40_plus": value_big2,
                "same_cycle_params": (pre, per) == (pre_big, per_big) == (pre_big2, per_big2),
                "state_space_bound": 1 << len(ether),
                "preperiod_plus_period_within_2powp": pre + per <= (1 << len(ether)),
            }
        )
    # Free-group check: for every rule, evolution of a p-periodic ring of
    # width p*k equals evolution of the p-cell ring at index mod p.
    equivalent_rows = []
    for rule in [0, 30, 90, 110, 124, 137, 193, 204, 255]:
        for block in [(0,), (1,), (1, 0), (0, 1), (1, 1, 0), (0, 0, 0, 1)]:
            for k in [1, 2, 3, 5]:
                for steps in [0, 1, 2, 3]:
                    wide = tuple(block) * k
                    for idx in range(len(wide)):
                        fast, _, _ = periodic_predict(block, rule, idx, steps)
                        direct = evolve_ring(wide, rule, steps)[idx]
                        equivalent_rows.append(
                            {
                                "rule": rule,
                                "block": list(block),
                                "k": k,
                                "steps": steps,
                                "index": idx,
                                "matches": fast == direct,
                            }
                        )
    return {
        "ether_rows": rows,
        "periodic_ring_checks": len(equivalent_rows),
        "periodic_ring_failures": sum(1 for r in equivalent_rows if not r["matches"]),
        "all_ether_same_cycle": all(r["same_cycle_params"] for r in rows),
        "all_ether_within_state_bound": all(
            r["preperiod_plus_period_within_2powp"] for r in rows
        ),
    }


def evolve_ring_for_examples(row: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    # Backwards-compatible helper kept for callers outside this module.
    return evolve_ring(row, rule, steps)


# ---------------------------------------------------------------------------
# Input-size table (unary vs binary T)
# ---------------------------------------------------------------------------


def input_size_table(max_k: int = 20) -> Dict[str, Any]:
    rows = []
    for k in range(max_k + 1):
        t = 1 << k
        n_no_wrap = 2 * t + 1  # smallest ring for no-wrap cone at horizon t
        rows.append(
            {
                "k": k,
                "t": t,
                "t_binary_bits": binary_time_bits(t),
                "t_unary_bits": unary_time_bits(t),
                "unary_over_binary_bits_exact": [
                    unary_time_bits(t),
                    binary_time_bits(t),
                ],
                "no_wrap_ring_width": n_no_wrap,
                "cone_rule_evals_no_wrap": cone_eval_count_formula(n_no_wrap, t),
                "cone_initial_cells_no_wrap": cone_init_count_formula(n_no_wrap, t),
                "explicit_ring_updates": n_no_wrap * t,
            }
        )
    first_k = None
    for k in range(max_k + 1):
        if unary_time_bits(1 << k) > binary_time_bits(1 << k):
            first_k = k
            break
    return {
        "rows": rows,
        "max_k": max_k,
        "first_k_unary_exceeds_binary": first_k,
        "t_2_20_unary_bits": unary_time_bits(1 << 20),
        "t_2_20_binary_bits": binary_time_bits(1 << 20),
        "t_2_20_cone_rule_evals": cone_eval_count_formula(2 * (1 << 20) + 1, 1 << 20),
    }


# ---------------------------------------------------------------------------
# Succinct-lift arithmetic table
# ---------------------------------------------------------------------------


def lift_table() -> Dict[str, Any]:
    rows = []
    for n in range(1, 5):
        for overhead_degree in [4, 6]:
            q_bits = (n + 2) ** 2
            arith = lift_arithmetic(
                n=n,
                machine_time_exponent_bits=n * n,
                overhead_degree=overhead_degree,
                q_bits=q_bits,
            )
            arith["poly_degree_bound_holds"] = (
                arith["t_ca_bits"] <= 8 * n * n * overhead_degree
                and arith["explicit_row_len_bits"] <= 16 * n * n * overhead_degree
                and arith["slp_nodes_bits"] <= 16 * n * n + 8
            )
            rows.append(arith)
    return {
        "rows": rows,
        "all_poly_degree_bounds_hold": all(
            r["poly_degree_bound_holds"] for r in rows
        ),
        "max_t_ca_bits": max(r["t_ca_bits"] for r in rows),
        "max_slp_nodes_bits": max(r["slp_nodes_bits"] for r in rows),
    }


# ---------------------------------------------------------------------------
# Model matrix and citation boundary table
# ---------------------------------------------------------------------------


def model_matrix() -> List[Dict[str, Any]]:
    return [
        {
            "model": "M1_explicit_unary",
            "initial_row": "explicit N-bit word",
            "time_encoding": "T unary",
            "rule_input": "fixed or 8-bit rule",
            "upper_bound": "P for every fixed elementary rule; O(T^2 + g*min(N,2T+1)) cone work with g=O(N) SLP query",
            "hardness": "Rule 110 (and orbit 110,124,137,193) P-complete, logspace-complete for P (Neary-Woods Thm 1, cited)",
            "status": "proved here: upper bound and orbit transfer; base theorem cited from primary PDF",
        },
        {
            "model": "M2_slp_unary",
            "initial_row": "binary-concatenation SLP size g; N binary",
            "time_encoding": "T unary",
            "rule_input": "fixed or 8-bit rule",
            "upper_bound": "P for every fixed rule via causal cone; at most min(N,2T+1) SLP point queries",
            "hardness": "Rule 110 orbit P-hard by explicit->SLP reduction, hence P-complete",
            "status": "proved here from cited M1 base plus explicit->SLP and symmetry reductions",
        },
        {
            "model": "M3_explicit_binary",
            "initial_row": "explicit N-bit word",
            "time_encoding": "T binary",
            "rule_input": "fixed or 8-bit rule",
            "upper_bound": "PSPACE (O(N+log T) space, O(N*T) time) and hence EXPTIME; not known PSPACE-hard here",
            "hardness": "Rule 110 orbit P-hard trivially; EXPTIME-hard only if space-efficient simulation H_space holds (not established); if PSPACE != EXPTIME it is not EXPTIME-hard",
            "status": "proved here: upper bounds and conditional exclusion; PSPACE-completeness open",
        },
        {
            "model": "M4_slp_binary",
            "initial_row": "SLP size g; N binary",
            "time_encoding": "T binary",
            "rule_input": "fixed or 8-bit rule",
            "upper_bound": "EXPTIME for every fixed rule via causal cone; O(T^2 + g*min(N,2T+1)) = 2^{O(input size)}",
            "hardness": "Rule 110 orbit EXPTIME-hard conditional on SLP-lift hypothesis H1 for Neary-Woods/Cook reduction; exact completeness conditional",
            "status": "proved here: EXPTIME upper bound and conditional lifting theorem; H1 structural premise cited/not re-verified",
        },
        {
            "model": "M5_constant_period_binary",
            "initial_row": "p-periodic repeated row, p explicit constant (e.g. all-zero or 14-cell ether), N binary",
            "time_encoding": "T binary",
            "rule_input": "fixed or 8-bit rule",
            "upper_bound": "P for each fixed constant p via 2^p-state functional graph and T mod period; O(2^p p + log T) time",
            "hardness": "Cannot be EXPTIME-hard unless P=EXPTIME; cannot be PSPACE-hard unless P=PSPACE",
            "status": "proved here",
        },
        {
            "model": "M6_rule_as_input",
            "initial_row": "as any row above",
            "time_encoding": "as any time encoding above",
            "rule_input": "r in 0..255 part of input",
            "upper_bound": "Same class as maximum over the 256 fixed rules; finite lookup overhead",
            "hardness": "Hardness of one fixed rule (e.g. 110) transfers to rule-as-input; no uniform hardness over all nonlinear rules (affine rules excluded)",
            "status": "proved here by finite lookup and verified orbit/affine tables",
        },
    ]


def citation_boundary_table() -> List[Dict[str, Any]]:
    return [
        {
            "item": "Neary-Woods Theorem 1",
            "statement": "Rule 110 prediction is logspace-complete for P with explicit bounded initial configuration and T in unary.",
            "source": "primary PDF read: Neary-Woods BCRI-04-06, Definition 1 and Theorem 1; Lemma 1 (clockwise TM O(T^2)), Lemma 2 (cyclic tag system O(|Q| T^2 log T)), Lemma 3 (logspace reduction and periodic-block initial row description)",
            "scope_here": "cited base for M1/M2 P-hardness; not reproved locally; does not assert PSPACE/EXPTIME hardness",
            "status": "cited external theorem (primary text read)",
        },
        {
            "item": "Cook 2004 / 2009 Rule 110 universality",
            "statement": "Rule 110 simulates cyclic tag systems; 2009 paper gives an explicit compiler from Turing machines to Rule 110 initial states, with blocks stored as 30 bit strings each.",
            "source": "primary PDFs read: Cook, Complex Systems 15 (2004) 1-40; Cook, EPTCS 1 (2009) 31-55 (arXiv:0906.3248v1)",
            "scope_here": "source for the simulation structure behind H1; the glider compiler was not re-implemented or re-verified in this lane",
            "status": "cited construction; local verification open",
        },
        {
            "item": "Succinct circuit value / iterated circuit value",
            "statement": "Succinct versions of P-complete circuit problems become EXPTIME-complete; iterating an explicitly given circuit for binary T steps is PSPACE-complete.",
            "source": "standard complexity fact; used only as context for the lifting theorem's class boundaries, not as a black-box reduction",
            "scope_here": "scaling analogy; the lifting theorem in notes.md is proved directly from the simulation hypothesis",
            "status": "cited/standard context (no theorem number claimed)",
        },
        {
            "item": "Rule 30 hardness",
            "statement": "Rule 30 is left-permutive and chaotic in informal/statistical discussions, but no P-complete, PSPACE-hard or EXPTIME-hard reduction is known to this lane; Wolfram's universality question is not settled here.",
            "source": "no primary hardness source located; structural check in this lane shows Rule 30 left-permutive, non-affine, and its symmetry orbit {30,86,135,149} disjoint from Rule 110 orbit",
            "scope_here": "no hardness claim; H_sim30 is an explicitly conjectural sufficient hypothesis",
            "status": "open / conjectural",
        },
    ]


def reduction_certificate_table() -> List[Dict[str, Any]]:
    """Compact map of every reduction/transfer claimed by this lane."""
    return [
        {
            "id": "R1_explicit_to_slp",
            "from_model": "M1 explicit row (any fixed rule)",
            "to_model": "M2 SLP row (same rule)",
            "mapping": "balanced binary-concatenation SLP, at most 2N-1 nodes and depth <= ceil_log2(N)+1; expansion and prediction preserved",
            "overhead": "O(N) nodes, O(N log N) declared bits",
            "evidence": "75,264 all-rule predictions + 9,216 larger predictions + 30 size checks + doubling chain g=1..12, 0 failures",
            "status": "proved locally",
        },
        {
            "id": "R2_reflect_complement",
            "from_model": "M1/M2/M3/M4 for rule r",
            "to_model": "same model for r^rev or r^comp",
            "mapping": "reverse row and index N-1-i, or complement row and flip output bit; SLP reversal swaps children, complementation flips terminals",
            "overhead": "same N/g/T; SLP node count not increased",
            "evidence": "1,024 involution checks + 75,264 reflection + 75,264 complement comparisons + 8 SLP transform rows, 0 failures",
            "status": "proved locally",
        },
        {
            "id": "R3_window_padding",
            "from_model": "infinite-line / ring prediction at (i,T)",
            "to_model": "ring window of width 2T+1 (or padded larger ring)",
            "mapping": "slice initial cells [i-T,i+T]; if original ring is shorter, list residues in order; outside-cone cells irrelevant",
            "overhead": "window length 2T+1; SLP size via R4 if row is periodic-block+seed",
            "evidence": "40,960 ring-vs-window checks + 133,120 outside-cone flips + 864 periodic+seed windows, 0 failures",
            "status": "proved locally",
        },
        {
            "id": "R4_periodic_block_slp",
            "from_model": "row b1^k1 ... seed ... bm^km with binary counts",
            "to_model": "SLP row in M2/M4",
            "mapping": "binary-doubling repeat nodes + concatenation; point queries by descent",
            "overhead": "O(sum |bj| + |seed| + sum log kj) nodes and depth O(log(max kj)+max |bj|)",
            "evidence": "99 SLP checks + 22 expansions; b_10^(2^40) = 43 nodes/628 bits for 2,199,023,255,552 cells; toy Neary-Woods-style row 61 nodes/870 bits for 3,225,419,781 cells",
            "status": "proved locally",
        },
        {
            "id": "U4_constant_period_cycle",
            "from_model": "M5 pure p-periodic row, fixed p",
            "to_model": "p-cell ring functional graph",
            "mapping": "shift invariance F(u^(N/p)) = F(u)^(N/p); reduce T modulo cycle length <= 2^p",
            "overhead": "O(p 2^p + log T) time for fixed p",
            "evidence": "all 256 rules, blocks p=1..3, 278,528 periodic-ring comparisons + 3,584 cycle checks + 90 huge-T checks, 0 failures",
            "status": "proved locally",
        },
        {
            "id": "L_succinct_lift",
            "from_model": "arbitrary EXPTIME language with time 2^p(n)",
            "to_model": "M4 SLP+binary T for a rule satisfying H1",
            "mapping": "apply H1 at simulated time T_M=2^p(n); build SLP for periodic-block target window (pad to 2T_CA+1); output binary N,i,T_CA",
            "overhead": "SLP size O(poly(n)); N,i,T_CA bit lengths poly(n); reduction time poly(n)",
            "evidence": "Theorem L proof in notes.md; lift_table arithmetic n=1..4, degrees 4 and 6, all polynomial bit bounds; 32 arithmetic checks",
            "status": "conditional theorem proved locally; premise H1 conjectural",
        },
        {
            "id": "H1_structural_premise",
            "from_model": "Neary-Woods/Cook Rule 110 reduction",
            "to_model": "SLP-liftable reduction required by L",
            "mapping": "Lemma 3 describes contiguous input seed, left constant word repeated O(t), right cyclic tag system program repeated O(t); Cook 2009 gives blocks as 30-row bit strings",
            "overhead": "claimed poly(n)+log t SLP nodes and poly(log t) target/time formulas (not locally verified)",
            "evidence": "primary texts read; glider compiler not re-implemented; target/phase uniformity not verified",
            "status": "conjectural / cited-structural",
        },
        {
            "id": "H_sim30_conditional",
            "from_model": "SLP-liftable universal CA simulation",
            "to_model": "M4 for Rule 30",
            "mapping": "none constructed; if Rule 30 simulates an H1-compatible universal CA with polynomial overhead, Theorem L applies",
            "overhead": "polynomial by hypothesis",
            "evidence": "no reduction known; Rule 30 orbit disjoint from Rule 110 orbit; structural checks only",
            "status": "open / conjectural",
        },
    ]

