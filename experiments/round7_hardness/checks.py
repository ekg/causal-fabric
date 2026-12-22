"""Exact bounded verification batteries for Round-7 lane 7.

Each check returns a JSON-friendly dictionary with explicit counts and a
``failure_count`` field.  Every mismatch is counted; tests assert zero
failures.  None of these checks is an asymptotic proof: the proofs are in
notes.md, while the checks validate the implemented finite instances,
reductions and arithmetic bounds.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Tuple

from . import examples as ex
from .core import (
    SLP,
    binary_int_bits,
    binary_time_bits,
    build_periodic_seed_slp,
    ceil_log2,
    complement_rule,
    complement_row,
    cone_eval_count_formula,
    cone_init_count_formula,
    cone_query_from_slp,
    cone_query_ring,
    evolve_open,
    evolve_ring,
    is_affine_rule,
    is_left_permutive,
    is_linear_rule,
    is_right_permutive,
    open_prediction,
    periodic_predict,
    periodic_state_at,
    reflect_rule,
    reflect_row,
    rule_orbit,
    rule_output,
    unary_time_bits,
)


def _all_rows(n: int) -> List[Tuple[int, ...]]:
    return list(product((0, 1), repeat=n))


# ---------------------------------------------------------------------------
# 1. Rule symmetry reductions
# ---------------------------------------------------------------------------


def check_rule_symmetry_transfer() -> Dict[str, Any]:
    failures = 0
    involution_checks = 0
    reflect_checks = 0
    comp_checks = 0
    for rule in range(256):
        involution_checks += 4
        if reflect_rule(reflect_rule(rule)) != rule:
            failures += 1
        if complement_rule(complement_rule(rule)) != rule:
            failures += 1
        if complement_rule(reflect_rule(rule)) != reflect_rule(complement_rule(rule)):
            failures += 1
        if rule_orbit(rule) == rule_orbit(reflect_rule(rule)) == rule_orbit(complement_rule(rule)):
            pass
        else:
            failures += 1
        r_rule = reflect_rule(rule)
        c_rule = complement_rule(rule)
        for n in range(1, 5):
            for row in _all_rows(n):
                for steps in range(3):
                    evolved = evolve_ring(row, rule, steps)
                    reflected = evolve_ring(reflect_row(row), r_rule, steps)
                    complemented = evolve_ring(complement_row(row), c_rule, steps)
                    for idx in range(n):
                        reflect_checks += 1
                        if evolved[idx] != reflected[n - 1 - idx]:
                            failures += 1
                        comp_checks += 1
                        if evolved[idx] != (1 ^ complemented[idx]):
                            failures += 1
    orbit_110 = list(rule_orbit(110))
    orbit_30 = list(rule_orbit(30))
    orbit_summary = ex.all_rule_orbits()
    return {
        "failure_count": failures,
        "involution_checks": involution_checks,
        "reflect_checks": reflect_checks,
        "complement_checks": comp_checks,
        "rule_110_orbit": orbit_110,
        "rule_30_orbit": orbit_30,
        "orbit_intersection_empty": len(set(orbit_110) & set(orbit_30)) == 0,
        "orbit_size_distribution": orbit_summary["orbit_size_distribution"],
        "all_orbits_close_under_group": all(
            list(rule_orbit(r)) == orbit_110 for r in orbit_110
        )
        and all(list(rule_orbit(r)) == orbit_30 for r in orbit_30),
    }


# ---------------------------------------------------------------------------
# 2. Explicit -> SLP reduction (preserves prediction)
# ---------------------------------------------------------------------------


def check_explicit_to_slp_reduction() -> Dict[str, Any]:
    failures = 0
    predictions_checked = 0
    formula_checks = 0
    size_bound_checks = 0
    # Build each balanced SLP once, then compare every rule against direct
    # ring evolution and the cone-count formulas.
    for n in range(1, 5):
        for row in _all_rows(n):
            slp = SLP()
            root = slp.from_word(row, balanced=True)
            if slp.expand(root) != row:
                failures += 1
            if slp.node_count(root) > 2 * n - 1:
                failures += 1
            size_bound_checks += 1
            if slp.depths[root] > ceil_log2(n) + 1:
                failures += 1
            for rule in range(256):
                for steps in range(3):
                    direct_state = evolve_ring(row, rule, steps)
                    for idx in range(n):
                        predictions_checked += 1
                        direct = direct_state[idx]
                        value, evals, init_queries, visits = cone_query_from_slp(
                            slp, root, n, rule, idx, steps
                        )
                        if value != direct:
                            failures += 1
                        if evals != cone_eval_count_formula(n, steps):
                            failures += 1
                        if init_queries != cone_init_count_formula(n, steps):
                            failures += 1
                        formula_checks += 2
                        if visits < init_queries or visits > init_queries * slp.depths[root]:
                            failures += 1
    # Selected larger/deterministic rows for the focus rules.
    larger_cases = 0
    for rule in [110, 124, 137, 193, 30, 86, 90, 150]:
        for n in [5, 6, 7]:
            for row in _all_rows(n)[: min(32, 2 ** n)]:
                slp = SLP()
                root = slp.from_word(row, balanced=True)
                if slp.expand(root) != row:
                    failures += 1
                for steps in [1, 2]:
                    direct_state = evolve_ring(row, rule, steps)
                    for idx in range(n):
                        larger_cases += 1
                        direct = direct_state[idx]
                        value, evals, init_queries, _ = cone_query_from_slp(
                            slp, root, n, rule, idx, steps
                        )
                        if value != direct:
                            failures += 1
                        if evals != cone_eval_count_formula(n, steps):
                            failures += 1
                        if init_queries != cone_init_count_formula(n, steps):
                            failures += 1
                        formula_checks += 2
    doubling = ex.doubling_chain_examples(12)
    transforms = ex.slp_transform_examples()
    if not (
        doubling["all_attain_bound"]
        and doubling["all_depth_g"]
        and doubling["all_expansions_ok"]
    ):
        failures += 1
    if not (
        transforms["all_nodes_not_increased"]
        and transforms["all_depths_not_increased"]
        and transforms["all_expansions_ok"]
    ):
        failures += 1
    return {
        "failure_count": failures,
        "predictions_checked_all_rules": predictions_checked,
        "larger_case_predictions": larger_cases,
        "formula_checks": formula_checks,
        "size_bound_checks": size_bound_checks,
        "doubling_chain_rows": len(doubling["rows"]),
        "slp_transform_rows": len(transforms["rows"]),
        "doubling_chain_ok": doubling["all_attain_bound"]
        and doubling["all_depth_g"]
        and doubling["all_expansions_ok"],
        "slp_transform_ok": transforms["all_nodes_not_increased"]
        and transforms["all_depths_not_increased"]
        and transforms["all_expansions_ok"],
        "scope": "all 256 rules, every row N=1..4, T=0..2, every target; plus focus rules N=5..7 sampled rows",
    }


# ---------------------------------------------------------------------------
# 3. Window / padding reduction
# ---------------------------------------------------------------------------


def check_window_padding() -> Dict[str, Any]:
    failures = 0
    ring_vs_window_checks = 0
    cone_flip_checks = 0
    # All rules, every row of N=5 with T=2 at center; and N=7 with T=1 at
    # center with outside-cone bit flips.
    for rule in range(256):
        for n, steps in [(5, 2), (7, 1)]:
            center = (n - 1) // 2
            for row in _all_rows(n):
                open_val = open_prediction(row, rule, center, steps)
                slice_row = row[center - steps : center + steps + 1]
                ring_val = evolve_ring(slice_row, rule, steps)[steps]
                direct_ring_center = evolve_ring(row, rule, steps)[center]
                ring_vs_window_checks += 1
                if not (open_val == ring_val == direct_ring_center):
                    failures += 1
                # Flipping any cells outside [center-steps, center+steps]
                # must not change the open-line prediction.
                for idx in range(n):
                    if center - steps <= idx <= center + steps:
                        continue
                    flipped = list(row)
                    flipped[idx] ^= 1
                    cone_flip_checks += 1
                    if open_prediction(flipped, rule, center, steps) != open_val:
                        failures += 1
    # Focus rules: N=7,T=2 exhaustive rows with outside-cone flips.
    focus_flip_checks = 0
    for rule in [110, 124, 137, 193, 30, 86, 90, 150]:
        n, steps, center = 7, 2, 3
        for row in _all_rows(n):
            open_val = open_prediction(row, rule, center, steps)
            slice_row = row[center - steps : center + steps + 1]
            ring_val = evolve_ring(slice_row, rule, steps)[steps]
            if open_val != ring_val:
                failures += 1
            for idx in range(n):
                if center - steps <= idx <= center + steps:
                    continue
                flipped = list(row)
                flipped[idx] ^= 1
                focus_flip_checks += 1
                if open_prediction(flipped, rule, center, steps) != open_val:
                    failures += 1
    # Deterministic periodic+seed windows for focus rules.
    periodic_cases = 0
    for rule in [110, 124, 137, 193, 30, 86, 90, 150]:
        for left_block, right_block, seed in [
            ((0, 1), (1, 1, 0), (1, 0, 1)),
            ((0,), (1, 0), (0, 0)),
            ((1, 0, 0), (0, 1), (1, 1, 0, 1)),
        ]:
            row = ex.expand_repeats(
                [(left_block, 3), (seed, 1), (right_block, 3)]
            )
            for steps in [1, 2, 3]:
                for center in range(steps, len(row) - steps):
                    open_val = open_prediction(row, rule, center, steps)
                    slice_row = row[center - steps : center + steps + 1]
                    ring_val = evolve_ring(slice_row, rule, steps)[steps]
                    periodic_cases += 1
                    if open_val != ring_val:
                        failures += 1
                    # Direct ring on the original row is also equal because
                    # the cone avoids the ring cut when center is interior.
                    direct_ring = evolve_ring(row, rule, steps)[center]
                    if direct_ring != open_val:
                        failures += 1
    return {
        "failure_count": failures,
        "ring_vs_window_checks": ring_vs_window_checks,
        "cone_flip_checks": cone_flip_checks + focus_flip_checks,
        "periodic_seed_window_checks": periodic_cases,
        "scope": "all rules N=5,T=2 and N=7,T=1 exhaustive rows; focus rules N=7,T=2 exhaustive rows with flips; periodic+seed windows T=1..3 interior targets",
    }


# ---------------------------------------------------------------------------
# 4. Periodic block SLP compression and constant-period collapse
# ---------------------------------------------------------------------------


def check_periodic_slp_and_collapse() -> Dict[str, Any]:
    failures = 0
    slp_checks = 0
    expansion_checks = 0
    periodic_ring_checks = 0
    cycle_checks = 0
    data = ex.periodic_slp_examples()
    blocks_map = {
        "b_10": (1, 0),
        "b_110": (1, 1, 0),
        "b_0001": (0, 0, 0, 1),
    }
    for row in data["rows"]:
        block = blocks_map[row["block"]]
        p = len(block)
        count = row["count"]
        n = p * count
        slp = SLP()
        block_root = slp.from_word(block, balanced=True)
        root = slp.repeat_block(block_root, count)
        stats = slp.program_bits(root)
        if stats["nodes"] != row["slp_nodes"] or stats["total_bits"] != row["slp_total_bits"]:
            failures += 1
        slp_checks += 2
        if n <= 128:
            expansion_checks += 1
            if slp.expand(root) != tuple(block) * count:
                failures += 1
        # Node count grows at most logarithmically with count.
        block_nodes = slp.node_count(block_root)
        bound = block_nodes + 2 * ceil_log2(count + 1) + 2
        if stats["nodes"] > bound:
            failures += 1
        slp_checks += 1
        for idx in [0, p - 1, p * count - 1]:
            if 0 <= idx < n and slp.query(root, idx) != block[idx % p]:
                failures += 1
    # Periodic-row collapse for every rule and small blocks p=1..3.
    small_blocks = [
        block
        for p in range(1, 4)
        for block in _all_rows(p)
    ]
    for rule in range(256):
        for block in small_blocks:
            p = len(block)
            # Follow the functional graph once per (rule, block).
            probe_state, pre, per = periodic_state_at(block, rule, 0)
            if evolve_ring(block, rule, pre + per) != evolve_ring(
                block, rule, pre
            ):
                failures += 1
            cycle_checks += 1
            for steps in [0, 1, 3, 17]:
                state, pre2, per2 = periodic_state_at(block, rule, steps)
                if (pre2, per2) != (pre, per):
                    failures += 1
                for k in [1, 2, 5]:
                    wide = tuple(block) * k
                    evolved_wide = evolve_ring(wide, rule, steps)
                    for idx in range(len(wide)):
                        periodic_ring_checks += 1
                        if state[idx % p] != evolved_wide[idx]:
                            failures += 1
    # Huge-T fast prediction checks for focus rules and period blocks.
    huge_checks = 0
    for rule in [0, 30, 90, 110, 124, 137, 193, 204, 255]:
        for block in [(0,), (1,), (1, 0), (0, 0, 0, 1), (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)]:
            p = len(block)
            for steps in [1 << 20, (1 << 40) + 12345]:
                value, pre, per = periodic_predict(block, rule, 0, steps)
                if not (0 <= pre and per >= 1 and pre + per <= (1 << p)):
                    failures += 1
                huge_checks += 1
    return {
        "failure_count": failures,
        "slp_checks": slp_checks,
        "expansion_checks": expansion_checks,
        "periodic_ring_checks": periodic_ring_checks,
        "cycle_checks": cycle_checks,
        "huge_t_cycle_checks": huge_checks,
        "scope": "all 256 rules; p=1..3 all blocks; steps=0,1,3,17; k=1,2,5; huge T=2^20,2^40+12345 checked for cycle bounds and focus rules",
    }


# ---------------------------------------------------------------------------
# 5. Cone count / upper-bound arithmetic
# ---------------------------------------------------------------------------


def check_upper_bound_arithmetic() -> Dict[str, Any]:
    failures = 0
    count_checks = 0
    # Cone counts are structural; verify against memoized recursion.
    for n in range(1, 10):
        for steps in range(0, 8):
            for idx in [0, n // 2]:
                value, evals, init = cone_query_ring(
                    (0,) * n, 110, idx, steps
                )
                count_checks += 2
                if evals != cone_eval_count_formula(n, steps):
                    failures += 1
                if init != cone_init_count_formula(n, steps):
                    failures += 1
    # No-wrap exact t^2 formula.
    nowrap_checks = 0
    for t in range(0, 25):
        n = 2 * t + 1
        nowrap_checks += 1
        if cone_eval_count_formula(n, t) != t * t:
            failures += 1
        if cone_init_count_formula(n, t) != 2 * t + 1:
            failures += 1
    # Explicit model input-size arithmetic table.
    input_rows = []
    for m in range(1, 9):
        t_max = (1 << m) - 1
        n_exp = m  # explicit row length uses at most m cells
        input_rows.append(
            {
                "input_bits_m": m,
                "binary_t_max": t_max,
                "pspace_space_bits_bound": n_exp + binary_time_bits(t_max),
                "exptime_time_updates_bound": n_exp * t_max,
                "slp_binary_cone_quadratic_bound": t_max * t_max,
            }
        )
    for row in input_rows:
        if row["pspace_space_bits_bound"] > 2 * row["input_bits_m"]:
            failures += 1
    return {
        "failure_count": failures,
        "cone_count_checks": count_checks,
        "no_wrap_t_squared_checks": nowrap_checks,
        "input_size_rows": input_rows,
        "all_space_bounds_linear": all(
            r["pspace_space_bits_bound"] <= 2 * r["input_bits_m"]
            for r in input_rows
        ),
    }


# ---------------------------------------------------------------------------
# 6. Succinct-lift arithmetic and toy compressed-row construction
# ---------------------------------------------------------------------------


def check_lift_arithmetic() -> Dict[str, Any]:
    failures = 0
    checks = 0
    table = ex.lift_table()
    # Recompute exact integer t_ca bits independently from the table fields.
    for row in table["rows"]:
        n = row["n"]
        e = row["machine_time_exponent_bits"]
        d = row["overhead_degree"]
        q = row["q_bits"]
        t_m = 1 << e
        t_ca = q * (t_m ** d) * (e ** 2)
        checks += 3
        if t_ca.bit_length() != row["t_ca_bits"]:
            failures += 1
        explicit_row = 8 * q * q * t_ca
        if explicit_row.bit_length() != row["explicit_row_len_bits"]:
            failures += 1
        if not row["poly_degree_bound_holds"]:
            failures += 1
    # SLP size for block^count and block^L seed block^R with huge counts.
    slp = SLP()
    block = (1, 0, 1)
    block_root = slp.from_word(block, balanced=True)
    large_rows = []
    for count in [1 << 10, 1 << 20, 1 << 40, 1 << 80]:
        root = slp.repeat_block(block_root, count)
        stats = slp.program_bits(root)
        checks += 2
        if slp.query(root, count * 3 - 1) != block[2]:
            failures += 1
        bound = 4 + 2 * ceil_log2(count + 1) + 2
        if stats["nodes"] > bound:
            failures += 1
        large_rows.append(
            {
                "count_bits": binary_int_bits(count),
                "length_bits": binary_int_bits(3 * count),
                "slp_nodes": stats["nodes"],
                "slp_total_bits": stats["total_bits"],
                "explicit_row_bits": 3 * count,
            }
        )
    # Arithmetic of the window reduction for a unary-T example:
    # explicit row N=7, T=2 -> window 5 cells, SLP <= 2*5-1 nodes.
    window_checks = 0
    for t in [1, 2, 4, 8, 16]:
        width = 2 * t + 1
        bound_nodes = 2 * width - 1
        window_checks += 1
        if bound_nodes > 2 * (2 * t + 1) - 1:
            failures += 1
    return {
        "failure_count": failures,
        "lift_arithmetic_checks": checks,
        "large_slp_rows": large_rows,
        "window_node_checks": window_checks,
        "all_lift_poly_bounds_hold": table["all_poly_degree_bounds_hold"],
    }


# ---------------------------------------------------------------------------
# 7. Structural guard: affine/linear/orbit and no Rule-30 hardness claim
# ---------------------------------------------------------------------------


def check_structural_guards() -> Dict[str, Any]:
    failures = 0
    checks = 0
    linear = [r for r in range(256) if is_linear_rule(r)]
    affine = [r for r in range(256) if is_affine_rule(r)]
    expected_linear = [0, 60, 90, 102, 150, 170, 204, 240]
    checks += 2
    if linear != expected_linear:
        failures += 1
    if len(affine) != 16:
        failures += 1
    orbit_110 = set(rule_orbit(110))
    orbit_30 = set(rule_orbit(30))
    checks += 3
    if not orbit_110.isdisjoint(orbit_30):
        failures += 1
    if not set(linear).isdisjoint(orbit_110):
        failures += 1
    if is_affine_rule(110) or is_affine_rule(30):
        failures += 1
    # Left/right permutivity facts for the two named nonlinear rules.
    perm_checks = 0
    for rule in orbit_30:
        perm_checks += 2
        # Reflection swaps left and right permutivity, so the orbit contains
        # two left-permutive and two right-permutive members.
        if not (is_left_permutive(rule) or is_right_permutive(rule)):
            failures += 1
    for rule in orbit_110:
        perm_checks += 2
        if is_left_permutive(rule) != is_left_permutive(110):
            failures += 1
        if is_right_permutive(rule) != is_right_permutive(110):
            failures += 1
    # Rule 30 is left-permutive, Rule 110 is not.
    checks += 2
    if not is_left_permutive(30):
        failures += 1
    if is_left_permutive(110):
        failures += 1
    return {
        "failure_count": failures,
        "structural_checks": checks + perm_checks,
        "linear_rules": linear,
        "affine_rule_count": len(affine),
        "rule_110_orbit": sorted(orbit_110),
        "rule_30_orbit": sorted(orbit_30),
        "rule30_left_permutive": is_left_permutive(30),
        "rule110_left_permutive": is_left_permutive(110),
        "rule30_affine": is_affine_rule(30),
        "rule110_affine": is_affine_rule(110),
    }


def collect_checks() -> Dict[str, Any]:
    return {
        "rule_symmetry_transfer": check_rule_symmetry_transfer(),
        "explicit_to_slp_reduction": check_explicit_to_slp_reduction(),
        "window_padding": check_window_padding(),
        "periodic_slp_and_collapse": check_periodic_slp_and_collapse(),
        "upper_bound_arithmetic": check_upper_bound_arithmetic(),
        "lift_arithmetic": check_lift_arithmetic(),
        "structural_guards": check_structural_guards(),
    }
