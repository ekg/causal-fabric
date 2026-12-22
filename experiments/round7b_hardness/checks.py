"""Bounded exact verification batteries for the Round-7B hardness lane.

Every check is an exact finite computation with explicit caps.  No floating
point, wall-clock timing, or unbounded search is used.  The checks validate
the reduction implementations on small instances; general theorems and
external hypotheses are stated in ``notes.md`` and ``claims.tsv``.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from . import ca_core as ca
from . import circuits as cc
from . import compressed_word as cw
from . import periodic as per
from . import reductions as rd
from . import slp as slp_mod
from . import succinct as su
from . import tiling as tl


def _check(cond: bool, stats: Dict[str, int]) -> bool:
    stats["checks"] += 1
    if not cond:
        stats["failures"] += 1
    return bool(cond)


# ---------------------------------------------------------------------------
# SLP size, point-query and seed+padding checks
# ---------------------------------------------------------------------------


def check_slp_bounds() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    rows: List[Dict[str, object]] = []
    for g in range(1, 11):
        builder = slp_mod.SLPBuilder()
        node = builder.symbol(1)
        for _ in range(g - 1):
            node = builder.cat(node, node)
        builder.root = node
        length = slp_mod.slp_length(builder)
        max_len = slp_mod.max_length_for_size(g)
        _check(length == max_len, stats)
        _check(builder.node_count == g, stats)
        for pos in (0, length - 1, length // 2):
            symbol, visited = slp_mod.slp_point_query(builder, pos)
            _check(symbol == 1, stats)
            _check(visited == g, stats)
        rows.append(
            {
                "g": g,
                "length": length,
                "max_length_for_size": max_len,
                "node_count": builder.node_count,
            }
        )

    padding_rows: List[Dict[str, object]] = []
    for seed_len in (1, 2, 5, 11):
        seed = [(3 * i + 1) % 2 for i in range(seed_len)]
        for k in (0, 1, 3, 8, 16):
            width = seed_len + (1 << k)
            builder = slp_mod.slp_seed_padding(seed, 0, width)
            _check(slp_mod.slp_length(builder) == width, stats)
            _check(builder.node_count <= 2 * seed_len + 2 * width.bit_length() + 8, stats)
            expected = tuple(seed) + (0,) * (width - seed_len)
            if width <= 2048:
                expansion = slp_mod.slp_expand(builder, max_len=2048)
                _check(expansion == expected, stats)
            for pos in (0, seed_len - 1, seed_len, width - 1):
                symbol, visited = slp_mod.slp_point_query(builder, pos)
                _check(symbol == expected[pos], stats)
                _check(visited <= builder.node_count, stats)
            padding_rows.append(
                {
                    "seed_len": seed_len,
                    "k": k,
                    "width": width,
                    "node_count": builder.node_count,
                    "length": slp_mod.slp_length(builder),
                }
            )

    # Point queries on an exponential-width seed+padding row without expansion.
    seed = [1, 0, 1, 1, 0, 1]
    huge_width = 1 << 40
    huge = slp_mod.slp_seed_padding(seed, 0, huge_width)
    _check(slp_mod.slp_length(huge) == huge_width, stats)
    _check(huge.node_count <= 2 * len(seed) + 2 * huge_width.bit_length() + 8, stats)
    for pos, expected in (
        (0, 1),
        (len(seed) - 1, 1),
        (len(seed), 0),
        (huge_width - 1, 0),
        (huge_width // 2, 0),
    ):
        symbol, visited = slp_mod.slp_point_query(huge, pos)
        _check(symbol == expected, stats)
        _check(visited <= huge.node_count, stats)

    # Pure periodic SLP.
    for repeats in (1, 2, 7, 64):
        periodic = slp_mod.slp_periodic([0, 1], repeats)
        _check(slp_mod.slp_length(periodic) == 2 * repeats, stats)
        expansion = slp_mod.slp_expand(periodic, max_len=256)
        _check(expansion == tuple([0, 1] * repeats), stats)
        _check(slp_mod.minimal_period(expansion) == 2, stats)
        _check(slp_mod.is_pure_periodic(expansion) == (repeats > 1), stats)

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "doubling_rows": rows,
        "padding_rows": padding_rows,
        "huge_seed_padding": {
            "width": huge_width,
            "seed_len": len(seed),
            "node_count": huge.node_count,
        },
    }


# ---------------------------------------------------------------------------
# Causal-cone battery
# ---------------------------------------------------------------------------


def check_cone_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    rules_all = list(range(256))
    selected_rules = [0, 30, 90, 102, 110, 150, 170, 204, 255]

    def run_one(row, rule, index, steps):
        n = len(row)
        full = ca.simulate_binary_ring(row, rule, steps)[index]
        result = ca.predict_binary_cone(
            lambda pos: (row[pos], 1), n, rule, index, steps
        )
        _check(result["value"] == full, stats)
        expected_queries = (
            1 if steps == 0 else (n if 2 * steps + 1 >= n else 2 * steps + 1)
        )
        expected_evals = (
            0
            if steps == 0
            else (n * steps if 2 * steps + 1 >= n else steps * steps)
        )
        _check(result["initial_queries"] == expected_queries, stats)
        _check(result["rule_evaluations"] == expected_evals, stats)
        _check(
            result["max_window"] == (1 if steps == 0 else min(n, 2 * steps + 1)),
            stats,
        )

    # Every binary rule on one fixed small case.
    row5 = (1, 0, 1, 1, 0)
    for rule in rules_all:
        run_one(row5, rule, 1, 1)
        run_one(row5, rule, 2, 2)

    # Selected rules over widths, horizons, all targets.
    for rule in selected_rules:
        for n in range(1, 9):
            row = tuple((3 * i * i + i + 1) % 2 for i in range(n))
            for steps in range(0, 5):
                for index in range(n):
                    run_one(row, rule, index, steps)

    # SLP point-query version and independent reference implementation.
    slp_rows = 0
    for rule in selected_rules:
        row = (1, 0, 0, 1, 1, 0, 1)
        builder = slp_mod.SLPBuilder()
        builder.set_word(row)
        for steps in range(0, 4):
            for index in range(len(row)):
                result = ca.predict_binary_cone(
                    lambda pos, b=builder: slp_mod.slp_point_query(b, pos),
                    len(row),
                    rule,
                    index,
                    steps,
                )
                _check(
                    result["value"] == ca.simulate_binary_ring(row, rule, steps)[index],
                    stats,
                )
                slp_rows += 1

    # q-ary cone predictor spot checks (deterministic rules over q=3,4).
    qary_predictions = 0
    for q, qrule in (
        (3, lambda l, c, h: (l + 2 * c + 3 * h) % 3),
        (4, lambda l, c, h: (l * c + h + 1) % 4),
    ):
        for n in (2, 5):
            qrow = tuple((i * i + 2 * i + 1) % q for i in range(n))
            for steps in range(0, 4):
                ring_row = ca.simulate_qary_ring(qrow, q, qrule, steps)
                for index in range(n):
                    result = ca.predict_qary_cone(
                        lambda pos, r=qrow: r[pos], n, q, qrule, index, steps
                    )
                    _check(result["value"] == ring_row[index], stats)
                    expected_evals = (
                        0
                        if steps == 0
                        else (n * steps if 2 * steps + 1 >= n else steps * steps)
                    )
                    _check(result["rule_evaluations"] == expected_evals, stats)
                    qary_predictions += 1

    reference_checks = 0
    try:
        from experiments.reference import ca as reference_ca

        for rule in (0, 30, 90, 102, 110, 150, 170, 204, 255):
            for n in (1, 2, 3, 5, 7):
                row = tuple((i * 5 + 1) % 2 for i in range(n))
                for steps in range(0, 4):
                    ours = ca.simulate_binary_ring(row, rule, steps)
                    theirs = reference_ca.evolve(row, rule, steps)
                    _check(tuple(ours) == tuple(theirs), stats)
                    reference_checks += 1
    except Exception:
        # Reference module is optional; its absence is not a lane failure.
        pass

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "all_rules_tested": len(rules_all),
        "selected_rules": selected_rules,
        "slp_cone_checks": slp_rows,
        "qary_cone_predictions": qary_predictions,
        "reference_checks": reference_checks,
        "cone_eval_formula": "0 if T=0; N*T if 2T+1>=N; T^2 otherwise",
    }


# ---------------------------------------------------------------------------
# TM -> CA compiler battery
# ---------------------------------------------------------------------------


def _small_tms() -> List[Tuple[str, ca.TM]]:
    tm_toggle = ca.TM(
        2,
        2,
        {(0, 0): (1, 1, 0), (0, 1): (1, 0, 0)},
        0,
        frozenset({1}),
    )
    tm_move_write = ca.TM(
        2,
        4,
        {
            (0, 0): (1, 1, 1),
            (0, 1): (1, 1, 1),
            (1, 0): (2, 0, 1),
            (1, 1): (2, 0, 1),
            (2, 0): (3, 1, 0),
            (2, 1): (3, 1, 0),
        },
        0,
        frozenset({3}),
    )
    tm_left_flip = ca.TM(
        2,
        3,
        {
            (0, 0): (1, 1, -1),
            (0, 1): (1, 0, -1),
            (1, 0): (2, 0, 0),
            (1, 1): (2, 0, 0),
        },
        0,
        frozenset({2}),
    )
    tm_scan_toggle = ca.TM(
        2,
        1,
        {(0, 0): (0, 1, 1), (0, 1): (0, 0, 1)},
        0,
        frozenset(),
    )
    return [
        ("toggle_halt", tm_toggle),
        ("move_write_101", tm_move_write),
        ("left_flip_halt", tm_left_flip),
        ("scan_toggle_forever", tm_scan_toggle),
    ]


def _decode_ca_row(row: Sequence[int], tm: ca.TM) -> Tuple[Tuple[int, ...], List[Tuple[int, int]]]:
    tape = []
    heads: List[Tuple[int, int]] = []
    for i, symbol in enumerate(row):
        tape_symbol, state = ca.decode_ca_symbol(symbol, tm)
        tape.append(tape_symbol)
        if state is not None:
            heads.append((i, state))
    return tuple(tape), heads


def check_tm_ca_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    per_tm: List[Dict[str, object]] = []
    for name, tm in _small_tms():
        tm.validate()
        q = ca.tm_ca_alphabet_size(tm)
        table = ca.tm_ca_rule_table(tm, max_alphabet=40)
        tm_checks = 0
        fatal_residue = None
        for tape_length in (3, 4):
            for mask in range(1 << tape_length):
                tape = tuple((mask >> i) & 1 for i in range(tape_length))
                for start_head in range(tape_length):
                    trace = ca.run_tm_trace(tm, tape, start_head, tm.start_state, 4)
                    for steps in range(0, 5):
                        expected_tape, expected_head, expected_state = trace[steps]
                        row, _ = ca.simulate_tm_ca(
                            tm,
                            tape,
                            start_head,
                            tm.start_state,
                            steps,
                            use_table=True,
                            table=table,
                        )
                        got_tape, heads = _decode_ca_row(row, tm)
                        _check(got_tape == expected_tape, stats)
                        _check(len(heads) == 1, stats)
                        if len(heads) == 1:
                            hpos, hstate = heads[0]
                            _check(hpos == expected_head, stats)
                            _check(hstate == expected_state, stats)
                        tm_checks += 1
        per_tm.append(
            {
                "name": name,
                "n_symbols": tm.n_symbols,
                "n_states": tm.n_states,
                "q_ca": q,
                "rule_table_entries": q ** 3,
                "trace_checks": tm_checks,
            }
        )
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "tms": per_tm,
    }


# ---------------------------------------------------------------------------
# CVP -> TM -> CA and Wang tiling battery
# ---------------------------------------------------------------------------


def _test_circuits() -> List[Tuple[str, cc.Circuit]]:
    return [
        ("not1", cc.circuit_from_spec(1, [("NOT", 0, None)])),
        ("and2", cc.circuit_from_spec(2, [("AND", 0, 1)])),
        ("nand2", cc.circuit_from_spec(2, [("NAND", 0, 1)])),
        ("fanout2", cc.circuit_from_spec(2, [("NAND", 0, 1), ("XOR", 0, 2)])),
        ("three2", cc.circuit_from_spec(3, [("AND", 0, 1), ("OR", 2, 3)])),
    ]


def check_cvp_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    rows: List[Dict[str, object]] = []
    for name, circuit in _test_circuits():
        compiled = cc.circuit_to_tm(circuit)
        table = (
            ca.tm_ca_rule_table(compiled.tm, max_alphabet=200)
            if compiled.q_ca <= 200
            else None
        )
        input_count = 1 << circuit.n_inputs
        matches = 0
        for mask in range(input_count):
            inputs = tuple((mask >> i) & 1 for i in range(circuit.n_inputs))
            res = rd.cvp_reduction(
                circuit, inputs, compiled=compiled, table=table
            )
            _check(res["all_match"], stats)
            if res["all_match"]:
                matches += 1
        rows.append(
            {
                "name": name,
                "n_inputs": circuit.n_inputs,
                "n_gates": circuit.n_gates,
                "tm_states": compiled.tm.n_states,
                "tape_length": compiled.tape_length,
                "q_ca": compiled.q_ca,
                "rule_table_entries": compiled.q_ca ** 3,
                "table_materialized": table is not None,
                "tm_steps": compiled.steps_to_halt,
                "instances_checked": input_count,
                "all_match_count": matches,
            }
        )

    # Wang tiling instance for a one-gate circuit.
    nand = cc.circuit_from_spec(2, [("NAND", 0, 1)])
    tiling_rows: List[Dict[str, object]] = []
    for inputs in ((0, 0), (0, 1), (1, 0), (1, 1)):
        res = rd.cvp_to_wang_tiling(nand, inputs)
        _check(res["all_match"], stats)
        tiling_rows.append(
            {
                "inputs": list(inputs),
                "grid_height": res["grid_height"],
                "grid_width": res["grid_width"],
                "valid": res["valid"],
                "output_bit": res["output_bit"],
                "expected": res["expected"],
            }
        )
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "circuits": rows,
        "wang_instances": tiling_rows,
    }


# ---------------------------------------------------------------------------
# Succinct circuit and seed+padding battery
# ---------------------------------------------------------------------------


def check_succinct_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    instances: List[Dict[str, object]] = []

    # m=1, S=2, n_inputs=1: gate0 = COPY(x), gate1 = NAND(x, gate0).
    sc1 = su.build_descriptor_from_table(
        [("COPY", 0, 0), ("NAND", 0, 1)], n_inputs=1, address_bits=1
    )
    for x in (0, 1):
        res = rd.succinct_reduction(sc1, (x,))
        _check(res["matches"], stats)
        instances.append(
            {
                "m": 1,
                "S": 2,
                "inputs": [x],
                "direct": res["direct_output"],
                "expanded": res["expanded_output"],
                "expanded_gates": res["expanded_gates"],
                "matches": res["matches"],
                "has_cvp_ca": "cvp_reduction" in res,
            }
        )

    # m=2, S=4, n_inputs=2: four-gate topological circuit.
    sc2 = su.build_descriptor_from_table(
        [
            ("AND", 0, 1),
            ("NOT", 2, 0),
            ("OR", 0, 3),
            ("XOR", 4, 1),
        ],
        n_inputs=2,
        address_bits=2,
    )
    for mask in range(4):
        inputs = ((mask >> 0) & 1, (mask >> 1) & 1)
        res = rd.succinct_reduction(sc2, inputs)
        _check(res["matches"], stats)
        instances.append(
            {
                "m": 2,
                "S": 4,
                "inputs": list(inputs),
                "direct": res["direct_output"],
                "expanded": res["expanded_output"],
                "expanded_gates": res["expanded_gates"],
                "matches": res["matches"],
                "has_cvp_ca": "cvp_reduction" in res,
            }
        )

    # Seed+padding SLP wrapper for grammar descriptions.
    builder = slp_mod.SLPBuilder()
    builder.set_word([1, 0, 1, 1, 0, 0, 1])
    desc_stats = cw.slp_description_stats(builder)
    desc = cw.encode_slp_description(builder)
    seed_rows: List[Dict[str, object]] = []
    for width in (len(desc) + 16, 1024, 1 << 30):
        target, desc2 = cw.seed_padding_slp_for_description(builder, width)
        _check(desc2 == desc, stats)
        _check(slp_mod.slp_length(target) == width, stats)
        _check(
            target.node_count <= 2 * len(desc) + 2 * width.bit_length() + 8,
            stats,
        )
        if width <= 2048:
            expansion = slp_mod.slp_expand(target, max_len=4096)
            _check(expansion[: len(desc)] == tuple(desc), stats)
            _check(all(v == 0 for v in expansion[len(desc) :]), stats)
        for pos in (0, len(desc) - 1, len(desc), width - 1):
            symbol, _visited = slp_mod.slp_point_query(target, pos)
            expected = desc[pos] if pos < len(desc) else 0
            _check(symbol == expected, stats)
        seed_rows.append(
            {
                "width": width,
                "description_bits": len(desc),
                "target_nodes": target.node_count,
            }
        )
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "instances": instances,
        "descriptor_stats": desc_stats,
        "seed_padding_rows": seed_rows,
    }


# ---------------------------------------------------------------------------
# Wang tiling battery
# ---------------------------------------------------------------------------


def check_tiling_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    unique_rows: List[Dict[str, object]] = []
    for rule in (30, 90, 110):
        for width, height, row in (
            (3, 2, (0, 1, 1)),
            (2, 3, (1, 0)),
        ):
            trajectory = [tuple(row)]
            for _ in range(height):
                trajectory.append(ca.simulate_binary_ring(trajectory[-1], rule, 1))
            f = lambda l, c, h, rr=rule: ca.binary_rule_output(rr, l, c, h)
            tiles = tl.rule_tile_set(2, f)
            grid = tl.tiling_from_ca_trajectory(trajectory, 2, f)
            _check(tl.check_wang_grid(grid), stats)
            _check(tl.bottom_south_colors(grid) == tuple(row), stats)
            _check(tl.top_north_colors(grid) == tuple(trajectory[-1]), stats)
            solutions = tl.brute_force_tilings(
                tiles, row, width, height, cap=8
            )
            _check(len(solutions) == 1, stats)
            if len(solutions) == 1:
                _check(tl.top_north_colors(solutions[0]) == tuple(trajectory[-1]), stats)
            unique_rows.append(
                {
                    "rule": rule,
                    "width": width,
                    "height": height,
                    "tile_count": len(tiles),
                    "solution_count": len(solutions),
                    "valid": True,
                }
            )

    # Nondeterministic tile set: two tilings with same bottom boundary but
    # different top colours.
    witness_tiles = tl.nondeterministic_witness_tiles()
    witness_solutions = tl.brute_force_tilings(
        witness_tiles, [0], width=1, height=1, cap=8
    )
    witness_tops = sorted(tl.top_north_colors(s) for s in witness_solutions)
    _check(len(witness_solutions) == 2, stats)
    _check(witness_tops == [(0,), (1,)], stats)

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "unique_rows": unique_rows,
        "nondeterministic_witness": {
            "tile_count": len(witness_tiles),
            "solution_count": len(witness_solutions),
            "top_colors": [list(t) for t in witness_tops],
        },
    }


# ---------------------------------------------------------------------------
# Compressed word battery
# ---------------------------------------------------------------------------


def _small_dfas() -> List[Tuple[str, cw.DFA]]:
    parity = cw.DFA(
        n_states=2,
        alphabet_size=2,
        transition=((0, 1), (1, 0)),
        start_state=0,
        accepting=(False, True),
    )
    contains_11 = cw.DFA(
        n_states=3,
        alphabet_size=2,
        transition=(
            (0, 1),  # state 0 (no 1): on 0 stay 0, on 1 -> 1
            (0, 2),  # state 1 (seen one trailing 1): 0->0, 1->2
            (2, 2),  # state 2 (accepted): stay
        ),
        start_state=0,
        accepting=(False, False, True),
    )
    return [("parity", parity), ("contains_11", contains_11)]


def check_compressed_word_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    word_rows: List[Dict[str, object]] = []
    words = [
        [0, 1, 1],
        [1, 0],
        [1, 1, 0, 1],
        [0, 0, 0, 0],
        [1, 1, 1],
        [0, 1, 0, 1, 1],
    ]
    for name, dfa in _small_dfas():
        for word in words:
            builder = slp_mod.SLPBuilder()
            builder.set_word(word)
            source_state = cw.slp_eval_dfa(builder, dfa)
            _check(source_state == cw.run_dfa(dfa, word), stats)
            res = rd.compressed_word_reduction(dfa, builder)
            _check(res["all_match"], stats)
            _check(res["final_state"] == source_state, stats)
            _check(res["T"] == len(word), stats)
            _check(res["target_nodes"] <= 2 * builder.node_count, stats)
            word_rows.append(
                {
                    "dfa": name,
                    "word": word,
                    "source_nodes": builder.node_count,
                    "target_nodes": res["target_nodes"],
                    "T": res["T"],
                    "state": source_state,
                    "matches": res["all_match"],
                }
            )

    # Longer SLP-compressed words (balanced and periodic grammars).
    slp_rows: List[Dict[str, object]] = []
    for name, dfa in _small_dfas():
        for kind, builder in (
            (
                "periodic_01_x4",
                slp_mod.slp_periodic([0, 1], 4),
            ),
            (
                "double_1_x8",
                slp_mod.slp_periodic([1], 8),
            ),
            (
                "mixed_chain",
                slp_mod.slp_periodic([0, 1, 1, 0], 2),
            ),
        ):
            source_state = cw.slp_eval_dfa(builder, dfa)
            res = rd.compressed_word_reduction(dfa, builder)
            _check(res["all_match"], stats)
            _check(res["final_state"] == source_state, stats)
            slp_rows.append(
                {
                    "dfa": name,
                    "grammar": kind,
                    "source_nodes": builder.node_count,
                    "source_length": slp_mod.slp_length(builder),
                    "target_nodes": res["target_nodes"],
                    "T": res["T"],
                    "matches": res["all_match"],
                }
            )

    # Description encoding and seed+padding wrapper.
    wrapper_rows: List[Dict[str, object]] = []
    for builder in (
        slp_mod.slp_periodic([0, 1], 3),
        slp_mod.slp_periodic([1], 8),
    ):
        desc = cw.encode_slp_description(builder)
        _check(desc[0] == 1, stats)
        stats_desc = cw.slp_description_stats(builder)
        _check(stats_desc["description_bits"] == len(desc), stats)
        width = len(desc) + 40
        target, desc2 = cw.seed_padding_slp_for_description(builder, width)
        _check(desc2 == desc, stats)
        expansion = slp_mod.slp_expand(target, max_len=1024)
        _check(len(expansion) == width, stats)
        _check(expansion[: len(desc)] == tuple(desc), stats)
        _check(all(v == 0 for v in expansion[len(desc) :]), stats)
        wrapper_rows.append(
            {
                "source_nodes": builder.node_count,
                "source_length": slp_mod.slp_length(builder),
                "description_bits": len(desc),
                "target_width": width,
                "target_nodes": target.node_count,
            }
        )

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "word_rows": word_rows,
        "slp_rows": slp_rows,
        "wrapper_rows": wrapper_rows,
    }


# ---------------------------------------------------------------------------
# Pure periodic row battery
# ---------------------------------------------------------------------------


def check_periodic_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    equality_rows = 0
    for rule in (30, 90, 110):
        f = lambda l, c, h, r=rule: ca.binary_rule_output(r, l, c, h)
        for block in ((0,), (0, 1), (1, 0, 1), (0, 1, 1, 0)):
            for repeats in (1, 2, 3):
                for steps in range(0, 4):
                    res = per.verify_periodic_reduction(
                        block, repeats, 2, f, steps
                    )
                    _check(res["matches"], stats)
                    equality_rows += 1

    # Huge binary T via cycle jumping.
    cycle_rows: List[Dict[str, object]] = []
    for rule in (30, 90, 110):
        f = lambda l, c, h, r=rule: ca.binary_rule_output(r, l, c, h)
        for block in ((0, 1), (1, 0, 1), (0, 1, 1, 0)):
            for steps in (0, 1, 5, 17, 1000000007):
                res = per.cycle_predict_periodic(block, 2, f, index=1, steps=steps)
                # Compare with direct iteration for small horizon and with the
                # orbit formula by evaluating the stored cycle state.
                mu = res["preperiod"]
                lam = res["period"]
                if steps < mu:
                    idx = steps
                else:
                    idx = mu + (steps - mu) % lam
                direct_state = block
                for _ in range(idx):
                    direct_state = ca.simulate_qary_ring(direct_state, 2, f, 1)
                _check(res["value"] == direct_state[1 % len(block)], stats)
                _check(res["target_state"] == direct_state, stats)
                cycle_rows.append(
                    {
                        "rule": rule,
                        "block": list(block),
                        "steps": steps,
                        "preperiod": mu,
                        "period": lam,
                        "value": res["value"],
                    }
                )

    # Exponential-width purely periodic SLP row handled by the cone algorithm.
    huge_repeats = 1 << 19
    periodic_slp = slp_mod.slp_periodic([0, 1], huge_repeats)
    n_huge = slp_mod.slp_length(periodic_slp)
    _check(n_huge == (1 << 20), stats)
    target = 500001
    result = ca.predict_binary_cone(
        lambda pos: slp_mod.slp_point_query(periodic_slp, pos)[0:2],
        n_huge,
        110,
        target,
        4,
    )
    expected = per.cycle_predict_periodic(
        [0, 1], 2, lambda l, c, h: ca.binary_rule_output(110, l, c, h), target, 4
    )["value"]
    _check(result["value"] == expected, stats)
    _check(result["initial_queries"] == 9, stats)
    _check(result["rule_evaluations"] == 16, stats)

    # Seed+padding row is not purely periodic.
    seed_pad = slp_mod.slp_seed_padding([1, 0, 1], 0, 16)
    expanded = slp_mod.slp_expand(seed_pad)
    _check(slp_mod.minimal_period(expanded) == 16, stats)
    _check(not slp_mod.is_pure_periodic(expanded), stats)
    pure = slp_mod.slp_expand(slp_mod.slp_periodic([0, 1], 8))
    _check(slp_mod.is_pure_periodic(pure), stats)

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "equality_row_count": equality_rows,
        "cycle_rows": cycle_rows,
        "huge_periodic_cone": {
            "N": n_huge,
            "period": 2,
            "T": 4,
            "slp_nodes": periodic_slp.node_count,
            "initial_queries": result["initial_queries"],
            "rule_evaluations": result["rule_evaluations"],
            "value": result["value"],
        },
    }


# ---------------------------------------------------------------------------
# Rule-110 boundary and SLP-wrapper checks
# ---------------------------------------------------------------------------


def check_rule110_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    # Nonlinearity witness for Rule 110: second discrete derivative in l,c.
    h = 1
    second = (
        ca.binary_rule_output(110, 0, 0, h)
        ^ ca.binary_rule_output(110, 0, 1, h)
        ^ ca.binary_rule_output(110, 1, 0, h)
        ^ ca.binary_rule_output(110, 1, 1, h)
    )
    _check(second == 1, stats)
    witness = {"h": h, "second_difference_lc": second}

    # SLP wrapper of explicit rows: P-hardness transfer step.
    wrapper_checks = 0
    for n in range(2, 7):
        row = tuple((5 * i + 1) % 2 for i in range(n))
        builder = slp_mod.SLPBuilder()
        builder.set_word(row)
        _check(slp_mod.slp_expand(builder, max_len=64) == row, stats)
        _check(builder.node_count <= 2 * n - 1, stats)
        for steps in range(0, 4):
            for index in range(n):
                explicit_val = ca.simulate_binary_ring(row, 110, steps)[index]
                cone_val = ca.predict_binary_cone(
                    lambda pos: slp_mod.slp_point_query(builder, pos),
                    n,
                    110,
                    index,
                    steps,
                )["value"]
                _check(cone_val == explicit_val, stats)
                wrapper_checks += 1

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "nonlinearity_witness": witness,
        "slp_wrapper_checks": wrapper_checks,
        "note": "Rule-110 universality/P-completeness itself is cited externally, not verified here.",
    }


def collect_checks() -> Dict[str, object]:
    batteries = {
        "slp_bounds": check_slp_bounds(),
        "cone": check_cone_battery(),
        "tm_ca": check_tm_ca_battery(),
        "cvp": check_cvp_battery(),
        "succinct": check_succinct_battery(),
        "tiling": check_tiling_battery(),
        "compressed_word": check_compressed_word_battery(),
        "periodic": check_periodic_battery(),
        "rule110": check_rule110_battery(),
    }
    total_checks = sum(int(b["checks"]) for b in batteries.values())
    total_failures = sum(int(b["failures"]) for b in batteries.values())
    return {
        "batteries": batteries,
        "total_checks": total_checks,
        "total_failures": total_failures,
    }
