"""Bounded exact verification batteries for Round-8 lane B2.

Every battery returns a dictionary with an exact integer ``checks`` count and
``failures`` count; zero failures across all committed batteries is what the
tests and manifest assert.  Counts are deterministic and independent of
wall-clock timing.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Sequence, Tuple

from . import cts as cts_mod
from . import r110
from . import slp_blocks

BitRow = Tuple[int, ...]


# ---------------------------------------------------------------------------
# 1. Bit-integer simulator against tuple reference
# ---------------------------------------------------------------------------


def check_bitstep_reference() -> Dict:
    checks = 0
    failures = 0
    for n in range(1, 8):
        for row in product((0, 1), repeat=n):
            got = r110.int_to_row(r110.rule110_bitstep(r110.row_to_int(row), n), n)
            ref = r110.evolve_row(row, r110.RULE110, 1)
            checks += 1
            if got != ref:
                failures += 1
    return {
        "checks": checks,
        "failures": failures,
        "rule": 110,
        "widths": "1..7",
        "all_binary_rows": True,
    }


# ---------------------------------------------------------------------------
# 2. Periodic background census and ether phase structure
# ---------------------------------------------------------------------------


def check_background_census(p_max: int = 14) -> Dict:
    census = r110.periodic_ring_cycle_census(p_max=p_max)
    ether = r110.ether_checks()

    checks = int(census["checks"])
    failures = int(census["failures"])
    checks += ether["phase_formula_checks"] + ether["shift_commutation_checks"]
    failures += ether["phase_formula_failures"]
    checks += 5
    if not ether["all_five_checks_ok"]:
        failures += 1

    rows_by_p = {row["p"]: row for row in census["rows"]}
    ether_cycle = None
    ether_orbit = None
    for row in rows_by_p[14]["minimal_period_cycles"]:
        if row["is_ether"]:
            ether_cycle = row
            break
    for orbit in rows_by_p[14]["shift_orbit_reps"]:
        if orbit["canonical"] == r110.ETHER_STRING:
            ether_orbit = orbit
            break

    checks += 6
    if not (
        ether_cycle is not None
        and ether_cycle["cycle_length"] == 7
        and ether_cycle["min_shift_q"] == 1
        and ether_cycle["shift_s"] == 10
        and ether_orbit is not None
        and ether_orbit["cycle_count_in_shift_orbit"] == 2
    ):
        failures += 1

    zero_cycle = rows_by_p[1]["minimal_period_cycles"]
    checks += 3
    if not (
        len(zero_cycle) == 1
        and zero_cycle[0]["representative"] == "0"
        and zero_cycle[0]["cycle_length"] == 1
        and zero_cycle[0]["min_shift_q"] == 1
        and zero_cycle[0]["shift_s"] == 0
    ):
        failures += 1

    # Verify two temporal phase cycles of the ether shifts explicitly.
    shift_orbits_ok = (
        len(ether["shift_phase_orbits"]) == 2
        and all(sorted(orbit) == list(range(start, 14, 2))
                for orbit, start in zip(ether["shift_phase_orbits"], (0, 1)))
    )
    checks += 1
    if not shift_orbits_ok:
        failures += 1

    return {
        "checks": checks,
        "failures": failures,
        "p_max": p_max,
        "census": census,
        "ether": ether,
        "ether_cycle_summary": {
            "cycle_length": None if ether_cycle is None else ether_cycle["cycle_length"],
            "min_shift_q": None if ether_cycle is None else ether_cycle["min_shift_q"],
            "shift_s": None if ether_cycle is None else ether_cycle["shift_s"],
            "shift_orbit_cycle_count": (
                None if ether_orbit is None else ether_orbit["cycle_count_in_shift_orbit"]
            ),
            "two_phase_cycles_even_odd": shift_orbits_ok,
        },
    }


# ---------------------------------------------------------------------------
# 3. Bounded glider census and extension
# ---------------------------------------------------------------------------


def check_glider_census(
    seed_len_max: int = 8,
    horizon: int = 60,
    ring_periods: int = 16,
    seed_center: int = 112,
    span_max: int = 50,
    q_max: int = 20,
    extended_horizon: int = 120,
    extended_ring_periods: int = 32,
) -> Dict:
    census = r110.glider_census(
        seed_len_max=seed_len_max,
        horizon=horizon,
        ring_periods=ring_periods,
        seed_center=seed_center,
        span_max=span_max,
        q_max=q_max,
    )
    extended = r110.extend_glider_representatives(
        census["species"],
        extended_horizon=extended_horizon,
        ring_periods=extended_ring_periods,
        span_max=span_max,
    )

    checks = int(census["seeds_tested"])
    failures = 0 if census["glider_seeds"] > 0 else 1
    checks += census["species_count"] * 3
    for info in census["species"]:
        if not info["phase_lock_ok"]:
            failures += 1
        if abs(info["shift_per_q"]) > info["q"]:
            failures += 1
        if info["defect_span_at_t0"] > span_max:
            failures += 1
    checks += extended["species_checked"]
    if not extended["all_ok"]:
        failures += 1
    if not census["all_phase_lock_ok"]:
        failures += 1
    checks += 1

    return {
        "checks": checks,
        "failures": failures,
        "census": census,
        "extended": extended,
    }


# ---------------------------------------------------------------------------
# 4. Target/window/cone mapping for Rule 110
# ---------------------------------------------------------------------------


def _window_around_ring_target(
    row: BitRow, target: int, steps: int
) -> BitRow:
    n = len(row)
    return tuple(row[(target - steps + k) % n] for k in range(2 * steps + 1))


def check_cone_and_window(
    exhaustive_steps_max: int = 4,
    padding_steps_max: int = 4,
    outside_flip_steps_max: int = 4,
    ether_steps_max: int = 10,
) -> Dict:
    failures = 0
    checks = 0

    # (a) Exact cone count formula against memoized backward cone sets.
    cone_pairs = 0
    for n in range(1, 10):
        for steps in range(0, 8):
            target = (2 * steps + 1) % n
            got = r110.cone_work_exact(n, target, steps)
            formula = r110.cone_count_formula(n, steps)
            checks += 2
            if got["evaluations"] != formula["evaluations"]:
                failures += 1
            if got["initial_cell_count"] != formula["initial_cells"]:
                failures += 1
            cone_pairs += 1

    # (b) Window-cone geometry: no wrap for N=2T+1, target=T.
    geometry_rows = []
    for steps in range(0, 21):
        geo = r110.window_cone_geometry(steps)
        geometry_rows.append(geo)
        checks += 3
        if geo["any_wrap"] or not geo["evaluations_is_T_squared"] or not geo["initial_is_ring_width"]:
            failures += 1

    # (c) Exhaustive window-vs-ring equivalence for Rule 110, T=0..4.
    window_predictions = 0
    for steps in range(0, exhaustive_steps_max + 1):
        n = 2 * steps + 1
        for row in product((0, 1), repeat=n):
            for target in range(n):
                ring_val = r110.predict_ring(row, r110.RULE110, target, steps)
                window_val = r110.predict_open_window(
                    _window_around_ring_target(row, target, steps),
                    r110.RULE110,
                    steps,
                )
                checks += 1
                window_predictions += 1
                if ring_val != window_val:
                    failures += 1

    # (d) Padding equivalence on larger rings, center target (no wrap).
    padding_predictions = 0
    for steps in range(0, padding_steps_max + 1):
        for pad in (1, 2):
            n = 2 * steps + 1 + 2 * pad
            target = steps + pad
            for row in product((0, 1), repeat=n):
                slice_ = row[target - steps : target + steps + 1]
                ring_val = r110.predict_ring(row, r110.RULE110, target, steps)
                window_val = r110.predict_open_window(slice_, r110.RULE110, steps)
                checks += 1
                padding_predictions += 1
                if ring_val != window_val:
                    failures += 1

    # (e) Outside-cone flips cannot change the prediction.
    flip_predictions = 0
    for steps in range(1, outside_flip_steps_max + 1):
        n = 2 * steps + 1 + 2
        target = steps + 1
        for row in product((0, 1), repeat=n):
            base = r110.predict_ring(row, r110.RULE110, target, steps)
            outside = [target - steps - 1, target + steps + 1]
            for pos in outside:
                mutated = list(row)
                mutated[pos] ^= 1
                got = r110.predict_ring(tuple(mutated), r110.RULE110, target, steps)
                checks += 1
                flip_predictions += 1
                if got != base:
                    failures += 1

    # (f) Ether window ring-vs-open across phases and larger T.
    ether_window_checks = 0
    for steps in range(3, ether_steps_max + 1):
        n = 2 * steps + 1
        for phase in range(14):
            row = r110.ether_row(n, phase)
            ring_val = r110.predict_ring(row, r110.RULE110, steps, steps)
            window_val = r110.predict_open_window(row, r110.RULE110, steps)
            checks += 1
            ether_window_checks += 1
            if ring_val != window_val:
                failures += 1

    return {
        "checks": checks,
        "failures": failures,
        "cone_pairs": cone_pairs,
        "geometry_rows": geometry_rows,
        "window_predictions": window_predictions,
        "padding_predictions": padding_predictions,
        "flip_predictions": flip_predictions,
        "ether_window_checks": ether_window_checks,
        "exhaustive_steps_max": exhaustive_steps_max,
        "padding_steps_max": padding_steps_max,
        "outside_flip_steps_max": outside_flip_steps_max,
        "ether_steps_max": ether_steps_max,
    }


# ---------------------------------------------------------------------------
# 5. Periodic-block + seed SLP encoding
# ---------------------------------------------------------------------------


def _nodes_bound(block_len: int, seed_len: int, n: int) -> int:
    return 6 * block_len + 2 * seed_len + 8 * slp_blocks.ceil_log2(n + 1) + 30


def predict_slp_window(
    slp: slp_blocks.SLP,
    root: int,
    n: int,
    target: int,
    steps: int,
) -> Dict[str, object]:
    """Predict via an SLP cone window; exact for a non-wrapping cone."""
    window = []
    visits = 0
    for k in range(2 * steps + 1):
        pos = (target - steps + k) % n
        bit, v = slp.query(root, pos)
        visits += v
        window.append(bit)
    value = r110.predict_open_window(window, r110.RULE110, steps)
    return {
        "value": value,
        "initial_queries": 2 * steps + 1,
        "query_visits": visits,
    }


def check_slp_encoding() -> Dict:
    failures = 0
    checks = 0

    # (a) Small exhaustive builder equivalence and node bound.
    blocks = [
        (0,),
        (0, 1),
        (1, 0, 1),
        (0, 1, 1, 0),
        r110.ETHER_BLOCK,
    ]
    seeds = [
        (),
        (1,),
        (0, 1, 1, 1),
        (0, 1, 1, 0, 1, 0),
    ]
    small_cases = 0
    small_queries = 0
    for block in blocks:
        p = len(block)
        for phase in range(p):
            for seed in seeds:
                for n in range(1, 9):
                    if len(seed) > n:
                        continue
                    for seed_pos in range(0, n - len(seed) + 1):
                        slp = slp_blocks.SLP()
                        root, meta = slp_blocks.periodic_block_seed_row_slp(
                            slp, block, phase, seed, seed_pos, n
                        )
                        expected = slp_blocks.direct_periodic_block_seed_row(
                            block, phase, seed, seed_pos, n
                        )
                        expansion = slp.expand(root)
                        small_cases += 1
                        checks += 1
                        if expansion != expected:
                            failures += 1
                        if meta["actual_length"] != n:
                            failures += 1
                        checks += 1
                        if slp.length(root) != n:
                            failures += 1
                        checks += 1
                        if slp.node_count(root) > _nodes_bound(p, len(seed), n):
                            failures += 1
                        checks += 1
                        for idx in range(n):
                            got, visits = slp.query(root, idx)
                            small_queries += 1
                            checks += 1
                            if got != expected[idx] or visits > slp.depth(root) + 1:
                                failures += 1

    # (b) Huge rows built without expansion; sampled point queries exact.
    huge_specs = [
        {
            "name": "ether_window_T_2p20",
            "block": r110.ETHER_BLOCK,
            "phase": 0,
            "seed": (0, 1, 1, 1),
            "seed_pos": 1 << 20,
            "n": 2 * (1 << 20) + 1,
        },
        {
            "name": "ether_phase13_T_2p40",
            "block": r110.ETHER_BLOCK,
            "phase": 13,
            "seed": (1, 0, 1, 1, 0, 1, 0, 1),
            "seed_pos": 123456789,
            "n": (1 << 40) + 13,
        },
        {
            "name": "block_0110_T_1e12",
            "block": (0, 1, 1, 0),
            "phase": 2,
            "seed": (1, 1, 0, 1, 0),
            "seed_pos": 10**12 + 3,
            "n": 10**12 + 12345,
        },
        {
            "name": "constant_block_with_seed",
            "block": (0,),
            "phase": 0,
            "seed": (1, 1, 0, 1),
            "seed_pos": 7,
            "n": (1 << 32) + 7,
        },
    ]
    huge_rows = []
    huge_queries = 0
    for spec in huge_specs:
        slp = slp_blocks.SLP()
        root, meta = slp_blocks.periodic_block_seed_row_slp(
            slp,
            spec["block"],
            spec["phase"],
            spec["seed"],
            spec["seed_pos"],
            spec["n"],
        )
        n = spec["n"]
        seed_len = len(spec["seed"])
        seed_pos = spec["seed_pos"]
        sample = sorted(
            {
                0,
                n - 1,
                seed_pos,
                seed_pos + seed_len - 1,
                max(0, seed_pos - 1),
                min(n - 1, seed_pos + seed_len),
                n // 2,
            }
        )
        qrows = []
        max_visits = 0
        for idx in sample:
            got, visits = slp.query(root, idx)
            expected = slp_blocks.expected_background_seed_bit(
                spec["block"], spec["phase"], spec["seed"], seed_pos, n, idx
            )
            checks += 1
            huge_queries += 1
            max_visits = max(max_visits, visits)
            if got != expected or visits > slp.depth(root) + 1:
                failures += 1
            qrows.append({"index": str(idx), "bit": got, "visits": visits})
        accounting = slp.accounting(root)
        bound = _nodes_bound(len(spec["block"]), seed_len, n)
        checks += 3
        if accounting["nodes"] > bound:
            failures += 1
        if slp.length(root) != n:
            failures += 1
        if meta["actual_length"] != n:
            failures += 1
        huge_rows.append(
            {
                "name": spec["name"],
                "n": str(n),
                "n_bit_length": n.bit_length(),
                "block_len": len(spec["block"]),
                "phase": spec["phase"],
                "seed_len": seed_len,
                "seed_pos": str(seed_pos),
                "seed_pos_bit_length": seed_pos.bit_length(),
                "accounting": accounting,
                "nodes_bound": bound,
                "nodes_bound_ok": accounting["nodes"] <= bound,
                "max_query_visits": max_visits,
                "queries": qrows,
                "prefix_meta": meta["prefix"],
                "suffix_meta": meta["suffix"],
            }
        )

    # (c) Binary-doubling operation count is O(log k), independent of k.
    repeat_rows = []
    repeat_checks = 0
    for k in [1, 2, 3, 5, 17, (1 << 20) + 12345, (1 << 40) + 7]:
        slp = slp_blocks.SLP()
        block_root = slp.from_word(r110.ETHER_BLOCK)
        info = slp_blocks.repeat_root_with_ops(slp, block_root, k)
        root = info["root"]
        bound = 2 * max(1, k.bit_length()) + 2
        repeat_checks += 4
        checks += 4
        if info["created_nodes"] > bound:
            failures += 1
        if slp.length(root) != 14 * k:
            failures += 1
        for idx in [0, min(13, 14 * k - 1), 14 * k - 1]:
            got, _ = slp.query(root, idx)
            expected = r110.ETHER_BLOCK[idx % 14]
            repeat_checks += 1
            checks += 1
            if got != expected:
                failures += 1
        repeat_rows.append(
            {
                "k": str(k),
                "k_bit_length": max(1, k.bit_length()),
                "created_nodes": info["created_nodes"],
                "created_nodes_bound": bound,
                "root_length": str(slp.length(root)),
            }
        )

    # (d) Partial-block necessity for the 14-cell ether on N=2T+1.
    residues = []
    residue_checks = 0
    for t in range(0, 28):
        n = 2 * t + 1
        residues.append(n % 14)
        residue_checks += 2
        checks += 2
        if n % 14 == 0:
            failures += 1
        if n % 14 not in (1, 3, 5, 7, 9, 11, 13):
            failures += 1
    partial_meta_rows = []
    for steps in [3, 5, 10, 20]:
        n = 2 * steps + 1
        slp = slp_blocks.SLP()
        root, meta = slp_blocks.periodic_block_seed_row_slp(
            slp, r110.ETHER_BLOCK, 1, (0, 1, 1, 1), 2, n
        )
        partial_meta_rows.append(
            {
                "steps": steps,
                "n": n,
                "n_mod_14": n % 14,
                "prefix": meta["prefix"],
                "suffix": meta["suffix"],
            }
        )
        checks += 1
        if slp.length(root) != n:
            failures += 1

    # (e) SLP cone prediction against brute-force ring on small instances,
    #     including a glider-seeded ether row.
    slp_cone_rows = []
    slp_cone_checks = 0
    glider = r110.glider_census(
        seed_len_max=8, horizon=60, ring_periods=16, seed_center=112
    )["species"][0]
    seed_full = tuple(int(c) for c in glider["seed_word"])
    for steps in range(1, 7):
        for phase in range(4):
            for pad in (0, 1):
                n = 2 * steps + 1 + 2 * pad
                target = steps + pad
                seed = seed_full[: min(len(seed_full), n)]
                seed_pos = max(0, min(n - len(seed), target - len(seed) // 2))
                slp = slp_blocks.SLP()
                root, _ = slp_blocks.periodic_block_seed_row_slp(
                    slp, r110.ETHER_BLOCK, phase, seed, seed_pos, n
                )
                pred = predict_slp_window(slp, root, n, target, steps)
                explicit = slp.expand(root)
                brute = r110.predict_ring(explicit, r110.RULE110, target, steps)
                slp_cone_checks += 3
                checks += 3
                if pred["value"] != brute:
                    failures += 1
                if pred["initial_queries"] != 2 * steps + 1:
                    failures += 1
                if pred["query_visits"] > (2 * steps + 1) * (slp.depth(root) + 1):
                    failures += 1
                slp_cone_rows.append(
                    {
                        "steps": steps,
                        "phase": phase,
                        "pad": pad,
                        "n": n,
                        "target": target,
                        "value": pred["value"],
                        "query_visits": pred["query_visits"],
                        "depth": slp.depth(root),
                    }
                )

    return {
        "checks": checks,
        "failures": failures,
        "small_cases": small_cases,
        "small_queries": small_queries,
        "huge_rows": huge_rows,
        "huge_queries": huge_queries,
        "repeat_rows": repeat_rows,
        "repeat_checks": repeat_checks,
        "partial_block_residues": residues,
        "partial_block_residue_checks": residue_checks,
        "partial_meta_rows": partial_meta_rows,
        "slp_cone_rows": slp_cone_rows,
        "slp_cone_checks": slp_cone_checks,
    }


# ---------------------------------------------------------------------------
# 6. Uniformity arithmetic for H1(2) and instance bit lengths
# ---------------------------------------------------------------------------


def check_uniformity(
    k_values: Sequence[int] = (8, 16, 24, 32),
    degrees: Sequence[int] = (1, 2, 4, 6),
    machine_factors: Sequence[int] = (1, 2),
) -> Dict:
    failures = 0
    checks = 0
    rows = []
    for k in k_values:
        # t has exactly k binary digits: t = 2^(k-1).
        t = 1 << (k - 1)
        for degree in degrees:
            for factor in machine_factors:
                t_ca = factor * (t ** degree)
                n = 2 * t_ca + 1
                seed = tuple(((i * 3 + 1) & 1) for i in range(4 * factor))
                seed_pos = t_ca // 2
                slp = slp_blocks.SLP()
                root, meta = slp_blocks.periodic_block_seed_row_slp(
                    slp, r110.ETHER_BLOCK, 0, seed, seed_pos, n
                )
                accounting = slp.accounting(root)
                nodes_bound = _nodes_bound(14, len(seed), n)

                sample = sorted(
                    {
                        0,
                        n - 1,
                        seed_pos,
                        seed_pos + len(seed) - 1,
                        max(0, seed_pos - 1),
                        min(n - 1, seed_pos + len(seed)),
                        t_ca,
                    }
                )
                max_visits = 0
                query_ok = True
                for idx in sample:
                    got, visits = slp.query(root, idx)
                    expected = slp_blocks.expected_background_seed_bit(
                        r110.ETHER_BLOCK, 0, seed, seed_pos, n, idx
                    )
                    max_visits = max(max_visits, visits)
                    checks += 1
                    if got != expected or visits > slp.depth(root) + 1:
                        failures += 1
                        query_ok = False

                expected_t_ca_bit_length = (k - 1) * degree + factor.bit_length()
                bit_checks = [
                    (t.bit_length() == k, "t_bit_length"),
                    (t_ca.bit_length() == expected_t_ca_bit_length, "t_ca_bit_length"),
                    (n.bit_length() == expected_t_ca_bit_length + 1, "n_bit_length"),
                    (seed_pos.bit_length() <= expected_t_ca_bit_length, "seed_pos_bits"),
                ]
                for ok, _ in bit_checks:
                    checks += 1
                    if not ok:
                        failures += 1
                checks += 4
                if not meta["actual_length"] == n:
                    failures += 1
                if slp.length(root) != n:
                    failures += 1
                if accounting["nodes"] > nodes_bound:
                    failures += 1
                if not query_ok:
                    failures += 1
                # Analytic bit total bound in the same accounting convention.
                total_bound = (
                    accounting["node_bits"]
                    + accounting["ref_bits"]
                    + slp_blocks.ceil_log2(n + 1)
                )
                coarse_bound = (
                    accounting["nodes"] * (2 + 2 * accounting["ref_bits"])
                    + accounting["ref_bits"]
                    + slp_blocks.ceil_log2(n + 1)
                )
                checks += 2
                if accounting["total_bits"] != total_bound:
                    failures += 1
                if accounting["total_bits"] > coarse_bound:
                    failures += 1

                rows.append(
                    {
                        "k_log2_t": k,
                        "degree": degree,
                        "machine_factor": factor,
                        "t": str(t),
                        "t_bit_length": t.bit_length(),
                        "T_CA": str(t_ca),
                        "T_CA_bit_length": t_ca.bit_length(),
                        "n": str(n),
                        "n_bit_length": n.bit_length(),
                        "seed_len": len(seed),
                        "seed_pos": str(seed_pos),
                        "seed_pos_bit_length": seed_pos.bit_length(),
                        "prefix_full_repeats": str(meta["prefix"]["full_repeats"]),
                        "prefix_partial_len": meta["prefix"]["partial_len"],
                        "suffix_full_repeats": str(meta["suffix"]["full_repeats"]),
                        "suffix_partial_len": meta["suffix"]["partial_len"],
                        "slp_nodes": accounting["nodes"],
                        "slp_depth": accounting["depth"],
                        "ref_bits": accounting["ref_bits"],
                        "declared_slp_bits": accounting["total_bits"],
                        "nodes_bound": nodes_bound,
                        "nodes_bound_ok": accounting["nodes"] <= nodes_bound,
                        "max_query_visits": max_visits,
                        "query_ok": query_ok,
                        "expanded": False,
                    }
                )

    return {
        "checks": checks,
        "failures": failures,
        "parameters": {
            "k_values": list(k_values),
            "degrees": list(degrees),
            "machine_factors": list(machine_factors),
        },
        "rows": rows,
        "max_slp_nodes": max(r["slp_nodes"] for r in rows),
        "max_declared_slp_bits": max(r["declared_slp_bits"] for r in rows),
        "max_query_visits": max(r["max_query_visits"] for r in rows),
    }


# ---------------------------------------------------------------------------
# 7. Cyclic tag system component and program-block encoding
# ---------------------------------------------------------------------------


def check_cts() -> Dict:
    failures = 0
    checks = 0

    # (a) Explicit small CTS trace (hand-checkable).
    app1 = ((1,), (0,))
    run1 = cts_mod.run_cts(app1, (1,), 6)
    expected_data = ["1", "1", "0", ""]
    expected_phase = [0, 1, 0, 1]
    expected_halted = [False, False, False, True]
    for t, (data, phase, halted) in enumerate(
        zip(expected_data, expected_phase, expected_halted)
    ):
        checks += 1
        if (
            run1["trace"][t]["data"] != data
            or run1["trace"][t]["phase"] != phase
            or run1["trace"][t]["halted"] != halted
        ):
            failures += 1
    checks += 2
    if (
        run1["steps_executed"] != 3
        or not run1["halted"]
        or len(run1["trace"]) != 4
    ):
        failures += 1

    # (b) Trace consistency for a few longer systems against direct stepping.
    systems = [
        (((1, 1), (1,)), (1,), 10),
        (((0,), (1, 1)), (1, 0, 1), 12),
        (((1, 0, 1), (0,), (1, 1, 1)), (1, 1, 0), 15),
    ]
    trace_steps = 0
    for app, data, steps in systems:
        run = cts_mod.run_cts(app, data, steps)
        cur_data = data
        cur_phase = 0
        for i, entry in enumerate(run["trace"]):
            checks += 1
            if entry["data"] != "".join(str(b) for b in cur_data):
                failures += 1
            if entry["phase"] != cur_phase:
                failures += 1
            trace_steps += 1
            if entry["halted"] or i == len(run["trace"]) - 1:
                break
            res = cts_mod.cts_step(app, cur_data, cur_phase)
            cur_data = res["data"]
            cur_phase = res["phase"]
        checks += 2
        if run["steps_executed"] > steps:
            failures += 1
        if run["final_data"] != "".join(str(b) for b in cur_data):
            failures += 1

    # (c) Program table encoding/decoding roundtrip.
    programs = [
        ((1,), (0,)),
        ((1, 1), (1,), ()),
        ((0, 1, 1), (1, 0), (1, 1, 1), (0,)),
        ((), (0,)),
    ]
    encode_checks = 0
    for app in programs:
        encoded = cts_mod.encode_cts_program(app)
        decoded = cts_mod.decode_cts_program(encoded, len(app))
        checks += 1
        encode_checks += 1
        if decoded != app:
            failures += 1
        for repeats in (0, 1, 2, 5):
            table = cts_mod.program_table_block(app, repeats)
            decoded_rep = cts_mod.decode_program_table_block(
                table, len(app), repeats
            )
            checks += 1
            encode_checks += 1
            if decoded_rep != tuple(app for _ in range(repeats)):
                failures += 1

    # (d) Repeated program block as an SLP row (Neary-Woods repeated program).
    slp_rows = []
    slp_checks = 0
    app = ((1, 1), (1, 0), (1,), (0, 1, 1))
    program_bits = cts_mod.encode_cts_program(app)
    for repeats in (1, 2, 5, 1 << 30):
        total_len = len(program_bits) * repeats
        slp = slp_blocks.SLP()
        root, meta = slp_blocks.periodic_prefix_slp(slp, program_bits, total_len)
        accounting = slp.accounting(root)
        sample_indices = sorted(
            {
                idx
                for idx in (
                    0,
                    len(program_bits) - 1,
                    len(program_bits),
                    total_len // 2,
                    total_len - 1,
                )
                if 0 <= idx < total_len
            }
        )
        max_visits = 0
        qok = True
        for idx in sample_indices:
            got, visits = slp.query(root, idx)
            expected = program_bits[idx % len(program_bits)]
            max_visits = max(max_visits, visits)
            checks += 1
            slp_checks += 1
            if got != expected or visits > slp.depth(root) + 1:
                failures += 1
                qok = False
        # Recover one complete program copy at a sampled entry boundary.
        entry_copy = []
        entry_len = len(program_bits)
        start = 3 * entry_len
        if repeats >= 4:
            for k in range(entry_len):
                got, _ = slp.query(root, start + k)
                entry_copy.append(got)
            checks += 1
            slp_checks += 1
            try:
                decoded_entry = cts_mod.decode_cts_program(
                    tuple(entry_copy), len(app)
                )
            except ValueError:
                decoded_entry = None
            if decoded_entry != app:
                failures += 1
        slp_rows.append(
            {
                "repeats": str(repeats),
                "program_block_len": len(program_bits),
                "total_len": str(total_len),
                "total_len_bit_length": total_len.bit_length(),
                "slp_nodes": accounting["nodes"],
                "slp_depth": accounting["depth"],
                "declared_bits": accounting["total_bits"],
                "max_query_visits": max_visits,
                "prefix_meta": meta,
                "queries_ok": qok,
            }
        )

    return {
        "checks": checks,
        "failures": failures,
        "trace_steps_checked": trace_steps,
        "encode_roundtrips": encode_checks,
        "slp_checks": slp_checks,
        "simple_trace": run1,
        "systems": [
            {
                "appendants": ["".join(str(b) for b in w) for w in app],
                "data": "".join(str(b) for b in data),
                "steps_requested": steps,
                "steps_executed": cts_mod.run_cts(app, data, steps)["steps_executed"],
                "halted": cts_mod.run_cts(app, data, steps)["halted"],
                "final_data": cts_mod.run_cts(app, data, steps)["final_data"],
                "final_data_len": len(cts_mod.run_cts(app, data, steps)["final_data"]),
            }
            for app, data, steps in systems
        ],
        "program_slp_rows": slp_rows,
    }


def collect_checks() -> Dict:
    """Run every bounded battery and aggregate exact counts/failures."""
    batteries = {
        "bitstep_reference": check_bitstep_reference(),
        "background_census": check_background_census(p_max=14),
        "glider_census": check_glider_census(),
        "cone_and_window": check_cone_and_window(),
        "slp_encoding": check_slp_encoding(),
        "uniformity": check_uniformity(),
        "cts": check_cts(),
    }
    total_checks = sum(int(b["checks"]) for b in batteries.values())
    total_failures = sum(int(b["failures"]) for b in batteries.values())
    return {
        "batteries": batteries,
        "total_checks": total_checks,
        "total_failures": total_failures,
    }
