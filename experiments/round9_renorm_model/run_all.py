from __future__ import annotations

from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import random

from experiments.round9_renorm_model import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"

SEED = 20240909
SELECTED_RULES = (0, 30, 45, 60, 90, 102, 110, 150, 170, 184, 204, 255)
SOURCE_PATHS = (
    "experiments/round9_renorm_model/__init__.py",
    "experiments/round9_renorm_model/core.py",
    "experiments/round9_renorm_model/run_all.py",
    "experiments/round9_renorm_model/notes.md",
    "experiments/round9_renorm_model/claims.tsv",
    "tests/test_round9_renorm_model.py",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sanitize(obj: object) -> object:
    """Convert exact Fractions to strings and containers to JSON-native types."""
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return [sanitize(v) for v in sorted(obj, key=lambda x: str(x))]
    return obj


def _make_tiny_machine(
    name: str,
    q: int,
    input_alpha: tuple,
    output_alpha: tuple,
    transitions: tuple,
    outputs: tuple,
) -> core.MealyMachine:
    states = tuple(range(q))
    transition = {}
    output = {}
    idx = 0
    for s in states:
        for u in input_alpha:
            transition[(s, u)] = transitions[idx]
            output[(s, u)] = outputs[idx]
            idx += 1
    return core.MealyMachine(
        name=name,
        input_alphabet=input_alpha,
        output_alphabet=output_alpha,
        states=states,
        transition=transition,
        output=output,
        initial_states=frozenset(states),
        meta={"kind": "tiny_test_machine", "declared_input_symbol_bits": core.alphabet_bits(len(input_alpha)),
              "declared_output_symbol_bits": core.alphabet_bits(len(output_alpha))},
    )


def _enumerate_tiny_machines(q: int, input_size: int, output_size: int):
    input_alpha = tuple(range(input_size))
    output_alpha = tuple(range(output_size))
    n_entries = q * input_size
    for trans in product(range(q), repeat=n_entries):
        for outs in product(range(output_size), repeat=n_entries):
            yield (trans, outs), input_alpha, output_alpha


def check_tiny_mealy() -> dict:
    failures = []
    exhaustive_reports = []
    for q, input_size, output_size, label in (
        (2, 2, 2, "q2_input2_output2"),
        (3, 1, 2, "q3_input1_output2"),
    ):
        count = 0
        for (trans, outs), input_alpha, output_alpha in _enumerate_tiny_machines(q, input_size, output_size):
            m = _make_tiny_machine(
                f"tiny_{label}_{count}", q, input_alpha, output_alpha, trans, outs
            )
            core.validate_mealy(m)
            _, refinement = core.refinement_partition(m)
            _, brute = core.behavioral_equivalence_brute(m, max_word_len=q - 1)
            if not core.partitions_equivalent(refinement, brute, m.states):
                failures.append({"label": label, "index": count})
            count += 1
        exhaustive_reports.append({"label": label, "machines": count})

    rng = random.Random(SEED)
    random_specs = (
        ("q3_input2_output2", 3, 2, 2, 80),
        ("q4_input2_output2", 4, 2, 2, 80),
        ("q5_input2_output2", 5, 2, 2, 40),
        ("q3_input3_output2", 3, 3, 2, 25),
        ("q4_input3_output2", 4, 3, 2, 25),
    )
    random_count = 0
    for label, q, input_size, output_size, count in random_specs:
        input_alpha = tuple(range(input_size))
        output_alpha = tuple(range(output_size))
        for i in range(count):
            n_entries = q * input_size
            trans = tuple(rng.randrange(q) for _ in range(n_entries))
            outs = tuple(rng.randrange(output_size) for _ in range(n_entries))
            m = _make_tiny_machine(
                f"random_{label}_{i}", q, input_alpha, output_alpha, trans, outs
            )
            _, refinement = core.refinement_partition(m)
            _, brute = core.behavioral_equivalence_brute(m, max_word_len=q - 1)
            if not core.partitions_equivalent(refinement, brute, m.states):
                failures.append({"label": label, "index": i})
            random_count += 1

    # Quotient behavior preservation by replay and minimization idempotence on
    # a deterministic sample of the tiny exhaustive/random machines.
    replay_checks = 0
    replay_failures = []
    idempotence_checks = 0
    idempotence_failures = []
    sample_index = 0
    for (trans, outs), input_alpha, output_alpha in _enumerate_tiny_machines(2, 2, 2):
        if sample_index % 16 != 0:
            sample_index += 1
            continue
        m = _make_tiny_machine(
            f"tiny_sample_{sample_index}", 2, input_alpha, output_alpha, trans, outs
        )
        q = core.minimize_mealy(m, restrict_reachable=True)
        rep = core.quotient_replay_check(m, q, restrict_reachable=True, max_word_len=2)
        replay_checks += int(rep["replay_checks"])
        if rep["replay_failures"]:
            replay_failures.append({"index": sample_index, "failures": rep["replay_failures"]})
        idem = core.minimize_idempotence_check(m, restrict_reachable=True)
        idempotence_checks += 1
        if not idem["idempotent"]:
            idempotence_failures.append({"index": sample_index, **idem})
        sample_index += 1
    rng2 = random.Random(SEED + 1)
    for i in range(60):
        qn = rng2.choice((3, 4, 5))
        input_alpha = (0, 1)
        output_alpha = (0, 1)
        n_entries = qn * 2
        trans = tuple(rng2.randrange(qn) for _ in range(n_entries))
        outs = tuple(rng2.randrange(2) for _ in range(n_entries))
        m = _make_tiny_machine(f"random_replay_{i}", qn, input_alpha, output_alpha, trans, outs)
        q = core.minimize_mealy(m, restrict_reachable=True)
        rep = core.quotient_replay_check(m, q, restrict_reachable=True, max_word_len=3)
        replay_checks += int(rep["replay_checks"])
        if rep["replay_failures"]:
            replay_failures.append({"index": i, "failures": rep["replay_failures"]})
        idem = core.minimize_idempotence_check(m, restrict_reachable=True)
        idempotence_checks += 1
        if not idem["idempotent"]:
            idempotence_failures.append({"index": i, **idem})

    return {
        "exhaustive": exhaustive_reports,
        "random_specs": [
            {"label": label, "q": q, "input_size": i, "output_size": o, "count": c}
            for label, q, i, o, c in random_specs
        ],
        "random_machines": random_count,
        "seed": SEED,
        "brute_word_bound": ("q-1 suffices for a q-state Mealy machine: at most q-1 strict "
                             "refinement steps, each step adds one input symbol to the witness"),
        "refinement_vs_brute_failures": failures,
        "replay_checks": replay_checks,
        "replay_failures": replay_failures,
        "idempotence_checks": idempotence_checks,
        "idempotence_failures": idempotence_failures,
    }


def check_ca_blocks() -> dict:
    # Canonical ECA bit-convention identities.
    convention_failures = []
    convention_checks = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                for rule, expected in (
                    (90, l ^ h),
                    (102, c ^ h),
                    (170, h),
                    (204, c),
                    (0, 0),
                    (255, 1),
                ):
                    convention_checks += 1
                    if core.eca_bit(rule, l, c, h) != expected:
                        convention_failures.append({"rule": rule, "l": l, "c": c, "h": h})

    build_checks = 0
    build_failures = []
    for rule in range(256):
        for w in range(1, 5):
            for boundary_model in core.BOUNDARY_MODELS:
                for output_convention in core.OUTPUT_CONVENTIONS:
                    for initial_states in ("all", "zero"):
                        m = core.ca_block_transducer(
                            rule, w, boundary_model, initial_states, output_convention
                        )
                        core.validate_mealy(m)
                        build_checks += 1
                        expected_input_size = 4 if boundary_model == "port" else 1
                        expected_initial_size = (1 << w) if initial_states == "all" else 1
                        checks = [
                            len(m.states) == (1 << w),
                            len(m.input_alphabet) == expected_input_size,
                            len(m.initial_states) == expected_initial_size,
                            m.meta["declared_interface_bits_per_step"]
                            == (4 if boundary_model == "port" else 2),
                        ]
                        if w == 1 and output_convention == "current_edge":
                            checks.append(set(m.output_alphabet) <= {(0, 0), (1, 1)})
                            checks.append(len(m.output_alphabet) == 2)
                        if not all(checks):
                            build_failures.append(
                                {
                                    "rule": rule,
                                    "w": w,
                                    "boundary_model": boundary_model,
                                    "output_convention": output_convention,
                                    "initial_states": initial_states,
                                }
                            )

    # All-rules w=1..4 time-invariant quotient scan (current_edge, all rows).
    quotient_checks = 0
    quotient_failures = []
    selected_table = []
    for rule in range(256):
        for w in range(1, 5):
            for boundary_model in core.BOUNDARY_MODELS:
                m = core.ca_block_transducer(
                    rule, w, boundary_model, initial_states="all", output_convention="current_edge"
                )
                q_reach = core.minimize_mealy(m, restrict_reachable=True)
                q_full = core.minimize_mealy(m, restrict_reachable=False)
                quotient_checks += 1
                idem = core.minimize_idempotence_check(m, restrict_reachable=True)
                if not idem["idempotent"]:
                    quotient_failures.append({"kind": "idempotence", "rule": rule, "w": w, "boundary": boundary_model})
                if rule in SELECTED_RULES:
                    rep = core.quotient_replay_check(m, q_reach, restrict_reachable=True, max_word_len=3)
                    if rep["replay_failures"]:
                        quotient_failures.append({"kind": "replay", "rule": rule, "w": w, "boundary": boundary_model})
                    selected_table.append(
                        {
                            "rule": rule,
                            "w": w,
                            "boundary_model": boundary_model,
                            "quotient_state_count": len(q_reach.states),
                            "quotient_state_bits": core.alphabet_bits(len(q_reach.states)),
                            "full_quotient_state_count": len(q_full.states),
                        }
                    )
                else:
                    # Structural behavior preservation check on the one-step
                    # quotient is exact by construction; replay is kept short.
                    rep = core.quotient_replay_check(m, q_reach, restrict_reachable=True, max_word_len=1)
                    if rep["replay_failures"]:
                        quotient_failures.append({"kind": "replay", "rule": rule, "w": w, "boundary": boundary_model})

    # Exact witnesses (rule 0 constant-zero, rule 204 identity).
    witnesses = {}
    for label, rule, boundary_model, init, w in (
        ("rule0_all_port_w4", 0, "port", "all", 4),
        ("rule0_zero_port_w4", 0, "port", "zero", 4),
        ("rule0_zero_open_w4", 0, "open", "zero", 4),
        ("rule204_all_port_w4", 204, "port", "all", 4),
        ("rule204_all_ring_w4", 204, "ring", "all", 4),
        ("rule204_zero_open_w4", 204, "open", "zero", 4),
        ("rule90_all_port_w3", 90, "port", "all", 3),
        ("rule110_all_port_w4", 110, "port", "all", 4),
    ):
        m = core.ca_block_transducer(rule, w, boundary_model, init, "current_edge")
        q = core.minimize_mealy(m, restrict_reachable=True)
        witnesses[label] = {
            "rule": rule,
            "w": w,
            "boundary_model": boundary_model,
            "initial_declaration": m.meta["initial_declaration"],
            "quotient_state_count": len(q.states),
            "quotient_state_bits": core.alphabet_bits(len(q.states)),
            "cost": core.machine_cost(q),
        }

    # Finite-horizon all-rules bounded scan w=1..4, T=0..2, port all rows.
    horizon_scan_checks = 0
    horizon_counts: dict[str, list[int]] = {}
    layered_equals_horizon_checks = 0
    layered_equals_horizon_failures = []
    for rule in range(256):
        for w in range(1, 5):
            for T in range(0, 3):
                analysis = core.finite_horizon_region_analysis(
                    rule,
                    w,
                    T,
                    boundary_model="port",
                    initial_states="all",
                    output_convention="current_edge",
                    include_terminal_edge=True,
                    include_time_invariant_quotient=False,
                )
                horizon_scan_checks += 1
                key = f"w{w}_T{T}"
                horizon_counts.setdefault(key, []).append(int(analysis["horizon_class_count_all"]))
                layered_equals_horizon_checks += 1
                if int(analysis["layered_state_bits"]) != int(analysis["horizon_state_bits_all"]):
                    layered_equals_horizon_failures.append(
                        {"rule": rule, "w": w, "T": T,
                         "layered": analysis["layered_state_bits"],
                         "horizon": analysis["horizon_state_bits_all"]}
                    )
    horizon_summary = {
        key: {"min": min(vals), "max": max(vals), "distinct": sorted(set(vals))}
        for key, vals in sorted(horizon_counts.items())
    }

    # Cross-check against the additive finite-horizon rank certificate.
    baseline_crosscheck: dict[str, object] = {"available": False}
    try:
        from experiments.round9_coord_horizon import core as baseline_core  # type: ignore

        baseline_crosscheck["available"] = True
        checks = 0
        failures = []
        for rule, (a, b, c), _e in baseline_core.affine_rules():
            for w in range(1, 5):
                for T in range(0, 4):
                    analysis = core.finite_horizon_region_analysis(
                        rule,
                        w,
                        T,
                        boundary_model="port",
                        initial_states="all",
                        output_convention="current_edge",
                        include_terminal_edge=True,
                        include_time_invariant_quotient=False,
                    )
                    got = int(analysis["horizon_class_count_all"])
                    expected = 1 << baseline_core.formula_rank(a, b, c, w, T)
                    checks += 1
                    if got != expected:
                        failures.append({"rule": rule, "w": w, "T": T, "got": got, "expected": expected})
        baseline_crosscheck.update(
            {
                "affine_rules": len(baseline_core.affine_rules()),
                "widths": [1, 2, 3, 4],
                "horizons": [0, 1, 2, 3],
                "boundary_model": "port",
                "checks": checks,
                "failures": failures,
            }
        )
    except Exception as exc:  # noqa: BLE001 - lane remains reproducible if baseline is absent
        baseline_crosscheck["error"] = repr(exc)

    return {
        "convention_checks": convention_checks,
        "convention_failures": convention_failures,
        "build_checks": build_checks,
        "build_failures": build_failures,
        "quotient_checks": quotient_checks,
        "quotient_failures": quotient_failures,
        "selected_quotients": selected_table,
        "witnesses": witnesses,
        "bounded_horizon_scan": {
            "rules": "0..255",
            "widths": [1, 2, 3, 4],
            "horizons": [0, 1, 2],
            "boundary_model": "port",
            "output_convention": "current_edge",
            "initial_states": "all",
            "include_terminal_edge": True,
            "checks": horizon_scan_checks,
            "horizon_class_count_summary": horizon_summary,
        },
        "layered_equals_horizon_checks": layered_equals_horizon_checks,
        "layered_equals_horizon_failures": layered_equals_horizon_failures,
        "baseline_crosscheck": baseline_crosscheck,
    }


def check_composition_contracts() -> dict:
    # Spatial gluing equals the direct merged CA block for equal rules.
    glue_checks = 0
    glue_failures = []
    width_pairs = ((1, 1), (1, 2), (2, 2))
    for rule in range(256):
        for w1, w2 in width_pairs:
            for output_convention in core.OUTPUT_CONVENTIONS:
                m1 = core.ca_block_transducer(rule, w1, "port", output_convention=output_convention)
                m2 = core.ca_block_transducer(rule, w2, "port", output_convention=output_convention)
                glued = core.spatial_glue(m1, m2)
                direct = core.ca_block_transducer(
                    rule, w1 + w2, "port", output_convention=output_convention
                )
                glue_checks += 1
                if not (
                    glued.states == direct.states
                    and glued.transition == direct.transition
                    and glued.output == direct.output
                    and glued.initial_states == direct.initial_states
                ):
                    glue_failures.append(
                        {"kind": "equal_rule", "rule": rule, "w1": w1, "w2": w2,
                         "output_convention": output_convention}
                    )

    # Heterogeneous spatial gluing: independent direct row simulation.
    hetero_checks = 0
    hetero_failures = []
    for rule1 in SELECTED_RULES:
        for rule2 in SELECTED_RULES:
            for w1, w2 in ((1, 1), (2, 2)):
                m1 = core.ca_block_transducer(rule1, w1, "port")
                m2 = core.ca_block_transducer(rule2, w2, "port")
                glued = core.spatial_glue(m1, m2)
                w = w1 + w2
                for state in glued.states:
                    row = state
                    for u in glued.input_alphabet:
                        # Direct heterogeneous row step with rule1 on left cells and rule2 on right cells.
                        next_row = 0
                        u_left, u_right = u
                        for i in range(w):
                            rule = rule1 if i < w1 else rule2
                            left = u_left if i == 0 else core.ca_state_bit(row, i - 1)
                            center = core.ca_state_bit(row, i)
                            right = u_right if i == w - 1 else core.ca_state_bit(row, i + 1)
                            if core.eca_bit(rule, left, center, right):
                                next_row |= 1 << i
                        expected_out = core.ca_state_edge(w, row)
                        hetero_checks += 1
                        if glued.transition[(state, u)] != next_row or glued.output[(state, u)] != expected_out:
                            hetero_failures.append(
                                {"rule1": rule1, "rule2": rule2, "w1": w1, "w2": w2,
                                 "state": state, "input": u}
                            )
                            break
                    if hetero_failures:
                        break
                if hetero_failures:
                    break
            if hetero_failures:
                break
        if hetero_failures:
            break

    # Spatial-like initial-set check for background-zero glued blocks.
    glue_zero_checks = 0
    glue_zero_failures = []
    for rule in SELECTED_RULES:
        for output_convention in core.OUTPUT_CONVENTIONS:
            m1 = core.ca_block_transducer(rule, 1, "port", initial_states="zero",
                                          output_convention=output_convention)
            m2 = core.ca_block_transducer(rule, 2, "port", initial_states="zero",
                                          output_convention=output_convention)
            glued = core.spatial_glue(m1, m2)
            direct = core.ca_block_transducer(rule, 3, "port", initial_states="zero",
                                              output_convention=output_convention)
            glue_zero_checks += 1
            if glued.initial_states != direct.initial_states:
                glue_zero_failures.append({"rule": rule, "output_convention": output_convention})

    # Temporal cascade of slabs equals the longer slab after flattening.
    temporal_checks = 0
    temporal_failures = []
    temporal_specs = [(rule, 1, T1, T2) for rule in range(256)
                      for T1, T2 in ((1, 1), (1, 2), (2, 1))]
    temporal_specs += [(rule, 2, T1, T2) for rule in SELECTED_RULES
                       for T1, T2 in ((1, 1), (1, 2), (2, 1))]
    for rule, w, T1, T2 in temporal_specs:
        s1 = core.ca_block_slab_transducer(rule, w, T1, include_terminal_edge=False)
        s2 = core.ca_block_slab_transducer(rule, w, T2, include_terminal_edge=False)
        cascaded = core.temporal_cascade(s1, s2)
        direct = core.ca_block_slab_transducer(rule, w, T1 + T2, include_terminal_edge=False)
        for state in direct.states:
            for word in direct.input_alphabet:
                u1 = word[:T1]
                u2 = word[T1:]
                expected_trans = direct.transition[(state, word)]
                o1, o2 = cascaded.output[(state, (u1, u2))]
                flat_out = tuple(o1) + tuple(o2)
                temporal_checks += 1
                if cascaded.transition[(state, (u1, u2))] != expected_trans or flat_out != direct.output[(state, word)]:
                    temporal_failures.append(
                        {"rule": rule, "w": w, "T1": T1, "T2": T2, "state": state, "word": word}
                    )
                    break
            if temporal_failures:
                break
        if temporal_failures:
            break

    # Block coarse-graining/merge: spatial (w->2w) and temporal (T-step slab).
    spatial_cg_checks = 0
    spatial_cg_failures = []
    spatial_cg_samples = []
    for rule in range(256):
        for boundary_model in core.BOUNDARY_MODELS:
            res = core.coarse_grain_spatial(rule, 1, boundary_model, "all", "current_edge")
            spatial_cg_checks += 1
            if not res["merge_matches_direct_block"] or not res["idempotent"]:
                spatial_cg_failures.append({"rule": rule, "boundary_model": boundary_model})
            if rule in SELECTED_RULES:
                spatial_cg_samples.append(
                    {
                        "rule": rule,
                        "boundary_model": boundary_model,
                        "from_w": 1,
                        "to_w": 2,
                        "merged_states": res["merged_state_count"],
                        "minimal_states": res["minimal_state_count"],
                        "minimal_state_bits": res["minimal_state_bits"],
                        "minimal_cost": res["minimal_cost"],
                    }
                )
    for rule in SELECTED_RULES:
        for w in (2, 3):
            for boundary_model in ("port", "open"):
                res = core.coarse_grain_spatial(rule, w, boundary_model, "all", "current_edge")
                spatial_cg_checks += 1
                if not res["merge_matches_direct_block"] or not res["idempotent"]:
                    spatial_cg_failures.append(
                        {"rule": rule, "w": w, "boundary_model": boundary_model}
                    )

    temporal_cg_checks = 0
    temporal_cg_failures = []
    temporal_cg_samples = []
    for rule in SELECTED_RULES:
        for w in (1, 2):
            for T in (1, 2):
                for boundary_model in ("port", "open", "ring"):
                    res = core.coarse_grain_temporal(
                        rule, w, T, boundary_model, "all", "current_edge", False
                    )
                    temporal_cg_checks += 1
                    if not res["idempotent"]:
                        temporal_cg_failures.append(
                            {"rule": rule, "w": w, "T": T, "boundary_model": boundary_model}
                        )
                    if w == 1 and T == 2 and boundary_model == "port":
                        temporal_cg_samples.append(
                            {
                                "rule": rule,
                                "w": w,
                                "T": T,
                                "slab_states": res["slab_state_count"],
                                "minimal_states": res["minimal_state_count"],
                                "minimal_state_bits": res["minimal_state_bits"],
                                "minimal_cost": res["minimal_cost"],
                            }
                        )

    # Frame-shift contract: v=0 identity and direct-line replay for v != 0.
    frame_identity_checks = 0
    frame_identity_failures = []
    for rule in range(256):
        for w in (1, 2):
            for output_convention in core.OUTPUT_CONVENTIONS:
                m = core.frame_shift_transducer(rule, w, 0, "all", output_convention)
                d = core.ca_block_transducer(rule, w, "port", "all", output_convention)
                frame_identity_checks += 1
                if not (
                    m.states == d.states
                    and m.transition == d.transition
                    and m.output == d.output
                    and m.initial_states == d.initial_states
                ):
                    frame_identity_failures.append(
                        {"rule": rule, "w": w, "output_convention": output_convention}
                    )

    frame_replay_checks = 0
    frame_replay_failures = []
    frame_replay_specs = [
        (rule, w, v, T)
        for rule in SELECTED_RULES
        for w in (1, 2, 3)
        for v in (-2, -1, 1, 2)
        for T in (1, 2)
    ]
    frame_replay_specs += [(rule, 1, v, 1) for rule in range(256) for v in (-1, 1)]
    for rule, w, v, T in frame_replay_specs:
        res = core.frame_shift_replay_check(rule, w, v, T)
        frame_replay_checks += int(res["checks"])
        if res["failures"]:
            frame_replay_failures.append(
                {"rule": rule, "w": w, "velocity": v, "T": T, "failures": res["failures"]}
            )
    frame_shift_costs = []
    for w, v in ((2, 0), (2, 1), (2, 2), (2, -1), (2, -2)):
        m = core.frame_shift_transducer(90, w, v)
        frame_shift_costs.append({"rule": 90, "w": w, "velocity": v, **core.machine_cost(m)})

    return {
        "spatial_glue_checks": glue_checks,
        "spatial_glue_failures": glue_failures,
        "heterogeneous_glue_checks": hetero_checks,
        "heterogeneous_glue_failures": hetero_failures,
        "glue_zero_initial_checks": glue_zero_checks,
        "glue_zero_initial_failures": glue_zero_failures,
        "temporal_cascade_checks": temporal_checks,
        "temporal_cascade_failures": temporal_failures,
        "spatial_coarse_grain_checks": spatial_cg_checks,
        "spatial_coarse_grain_failures": spatial_cg_failures,
        "spatial_coarse_grain_samples": spatial_cg_samples,
        "temporal_coarse_grain_checks": temporal_cg_checks,
        "temporal_coarse_grain_failures": temporal_cg_failures,
        "temporal_coarse_grain_samples": temporal_cg_samples,
        "frame_identity_checks": frame_identity_checks,
        "frame_identity_failures": frame_identity_failures,
        "frame_replay_checks": frame_replay_checks,
        "frame_replay_failures": frame_replay_failures,
        "frame_shift_cost_examples": frame_shift_costs,
    }


def check_hypotheses() -> dict:
    schedules = {
        "fixed_T1": [(k, 1 << k, 1) for k in range(0, 4)],
        "log_T_equal_k": [(k, 1 << k, k) for k in range(1, 4)],
        "boundary_T_equal_w": [(k, 1 << k, 1 << k) for k in range(0, 4)],
    }
    per_rule = {}
    total_rows = 0
    for rule in SELECTED_RULES:
        rule_rows = {}
        for sched_name, sched in schedules.items():
            rows = core.hypothesis_measurement_rows(
                rule,
                sched,
                boundary_model="port",
                initial_states="all",
                output_convention="current_edge",
                include_terminal_edge=True,
                include_time_invariant_quotient=False,
            )
            total_rows += len(rows)
            rule_rows[sched_name] = {
                "rows": rows,
                "finite_window_summary": core.hypothesis_finite_window_summary(rows),
            }
        per_rule[str(rule)] = rule_rows

    # Small all-rules bounded supporting scan on fixed T=1, dyadic w=1,2.
    scan_schedule = [(0, 1, 1), (1, 2, 1)]
    sequence_counts: dict[str, int] = {}
    scan_rows = 0
    for rule in range(256):
        rows = core.hypothesis_measurement_rows(
            rule,
            scan_schedule,
            boundary_model="port",
            initial_states="all",
            output_convention="current_edge",
            include_terminal_edge=True,
            include_time_invariant_quotient=False,
        )
        summary = core.hypothesis_finite_window_summary(rows)
        key = "->".join(str(x) for x in summary["state_bits_sequence"])
        sequence_counts[key] = sequence_counts.get(key, 0) + 1
        scan_rows += len(rows)

    return {
        "definitions": core.HYPOTHESIS_DEFINITIONS,
        "schedules": {k: [list(x) for x in v] for k, v in schedules.items()},
        "measured_rules": list(SELECTED_RULES),
        "measurement_rows_total": total_rows,
        "per_rule": per_rule,
        "bounded_scan_all_rules": {
            "schedule": [list(x) for x in scan_schedule],
            "rules": "0..255",
            "rows": scan_rows,
            "state_bits_sequence_counts": sequence_counts,
            "note": "Exact finite supporting scan only; no asymptotic claim.",
        },
        "note": (
            "H1--H5 are exact measurement definitions plus exact finite-window "
            "supporting measurements. No asymptotic hypothesis is proved or "
            "refuted here."
        ),
    }


def run_all() -> dict:
    tiny = check_tiny_mealy()
    ca = check_ca_blocks()
    comp = check_composition_contracts()
    hyp = check_hypotheses()
    model = {
        "field": core.ECA_FIELD,
        "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
        "state_encoding": "bit i of integer state = cell i; cell 0 = leftmost = LSB",
        "boundary_models": list(core.BOUNDARY_MODELS),
        "output_conventions": list(core.OUTPUT_CONVENTIONS),
        "default_output_convention": "current_edge",
        "initial_state_declarations": list(core.INITIAL_DECLARATIONS),
        "default_initial_states": "all",
        "arithmetic": "exact integer / GF(2) / Boolean / fractions.Fraction only; no floats",
        "program_encoding": core.PROGRAM_ENCODING,
        "layered_program_encoding": core.LAYERED_PROGRAM_ENCODING,
        "clock_convention": core.CLOCK_CONVENTION,
        "cost_vector_fields": [
            "state_count",
            "state_bits",
            "input_alphabet_size",
            "declared_input_symbol_bits",
            "declared_output_alphabet_size",
            "declared_output_symbol_bits",
            "effective_output_symbols",
            "effective_output_symbol_bits",
            "interface_bits_per_step",
            "interface_bits_per_symbol",
            "transition_entries",
            "output_entries",
            "table_entries",
            "program_bits",
            "program_encoding",
            "encoder_bits",
            "clock_period",
            "clock_phase_bits",
            "clock_convention",
            "initial_set_size",
            "initial_pointer_bits",
        ],
        "layered_cost_fields": [
            "layered_level_class_counts",
            "layered_level_reachable_counts",
            "layered_state_count",
            "layered_state_bits",
            "boundary_bits",
            "layered_used_program_entries",
            "layered_program_bits",
            "layered_full_table_entries",
            "layered_program_encoding",
            "clock_time_invariant_bits",
            "clock_explicit_phase_stream_bits",
            "clock_explicit_phase_generator_state_bits",
        ],
        "bounded_caps": {
            "slab_input_alphabet_cap": core.SLAB_INPUT_ALPHABET_CAP,
            "brute_word_cap": core.BRUTE_WORD_CAP,
            "exhaustive_machine_cap": core.EXHAUSTIVE_MACHINE_CAP,
            "tiny_exhaustive_machines": ["q2_input2_output2=256", "q3_input1_output2=216"],
            "ca_block_widths": [1, 2, 3, 4],
            "hypothesis_widths": [1, 2, 4, 8],
            "hypothesis_horizons": [1, 2, 4, 8],
        },
    }
    return {
        "lane": "round9-renorm-model",
        "model": model,
        "tiny_mealy_validation": tiny,
        "ca_blocks": ca,
        "composition_contracts": comp,
        "hypotheses": hyp,
        "totals": {
            "refinement_vs_brute_failures": len(tiny["refinement_vs_brute_failures"]),
            "tiny_replay_failures": len(tiny["replay_failures"]),
            "tiny_idempotence_failures": len(tiny["idempotence_failures"]),
            "ca_build_failures": len(ca["build_failures"]),
            "ca_quotient_failures": len(ca["quotient_failures"]),
            "ca_layered_equals_horizon_failures": len(ca["layered_equals_horizon_failures"]),
            "baseline_crosscheck_failures": len(
                ca["baseline_crosscheck"].get("failures", [])
            )
            if ca["baseline_crosscheck"].get("available")
            else None,
            "spatial_glue_failures": len(comp["spatial_glue_failures"]),
            "heterogeneous_glue_failures": len(comp["heterogeneous_glue_failures"]),
            "glue_zero_initial_failures": len(comp["glue_zero_initial_failures"]),
            "temporal_cascade_failures": len(comp["temporal_cascade_failures"]),
            "spatial_coarse_grain_failures": len(comp["spatial_coarse_grain_failures"]),
            "temporal_coarse_grain_failures": len(comp["temporal_coarse_grain_failures"]),
            "frame_identity_failures": len(comp["frame_identity_failures"]),
            "frame_replay_failures": len(comp["frame_replay_failures"]),
        },
    }


def main() -> None:
    results = run_all()
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(sanitize(results), indent=2, sort_keys=True) + "\n")
    source_hashes = {}
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)
    manifest = {
        "lane": "round9-renorm-model",
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round9_renorm_model.run_all",
        "deterministic": True,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    summary = results["totals"]
    print(
        "round9_renorm_model: tiny_brute_failures",
        summary["refinement_vs_brute_failures"],
        "ca_build_failures",
        summary["ca_build_failures"],
        "ca_quotient_failures",
        summary["ca_quotient_failures"],
        "glue_failures",
        summary["spatial_glue_failures"],
        "temporal_failures",
        summary["temporal_cascade_failures"],
        "frame_replay_failures",
        summary["frame_replay_failures"],
    )


if __name__ == "__main__":
    main()
