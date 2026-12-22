"""Exact deterministic checker for Round 5 lane 3 boundary-process theory.

Run from repository root:

    python3 -m experiments.round5_boundary_theory.checker

Writes ``experiments/round5_boundary_theory/results.json`` deterministically.
All values are exact integers, strings, booleans, or exact rational strings.
"""

from __future__ import annotations

import json
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Any

from experiments.contextual_theory.model import (
    MealyMachine,
    couple,
    minimize_mealy,
    reach_layers,
)
from experiments.round5_boundary_theory import core
from experiments.round5_boundary_theory import fixtures


def _trim_layered(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "horizon": result["horizon"],
        "min_max_states": result["min_max_states"],
        "persistent_bits": result["persistent_bits"],
        "min_table_states": result["min_table_states"],
        "assignment_layer_counts": result["assignment_layer_counts"],
        "reachable_layer_counts": result["reachable_layer_counts"],
        "max_reached_states": result["max_reached_states"],
        "valid_assignment_count": result["valid_assignment_count"],
        "lower_bound_witness": result["lower_bound_witness"],
        "initial_map": result["initial_map"],
        "witness_transition": result["witness_transition"],
        "witness_output": result["witness_output"],
        "witness_layers": result["witness_layers"],
    }


def _trim_stationary(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "min_states": result["min_states"],
        "persistent_bits": result["persistent_bits"],
        "reachable_states": result["reachable_states"],
        "machines_tested": result["machines_tested"],
        "initial_map": result["initial_map"],
        "witness_transition": result["witness_transition"],
        "witness_output": result["witness_output"],
    }


def _trim_quotient(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "min_states": result["min_states"],
        "persistent_bits": result["persistent_bits"],
        "blocks": result["blocks"],
        "reachable_states": result["reachable_states"],
    }


def _trim_layered_quotient(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "min_max_states": result["min_max_states"],
        "persistent_bits": result["persistent_bits"],
        "min_table_states": result["min_table_states"],
        "layer_class_counts": result["layer_class_counts"],
        "blocks_by_layer": result["blocks_by_layer"],
    }


def main_fixture_report() -> dict[str, Any]:
    region = fixtures.memory_coupling_region()
    processes = fixtures.process_library()
    rows: dict[str, Any] = {}
    full_quotient = minimize_mealy(region)
    for name, gen in processes.items():
        layered2 = core.exact_layered_minimal_realization(region, gen, 2)
        layered3 = core.exact_layered_minimal_realization(region, gen, 3)
        stationary = core.exact_stationary_minimal_realization(region, gen)
        stat_quot = core.exact_stationary_quotient(region, gen)
        lay_quot2 = core.exact_layered_quotient(region, gen, 2)
        rows[name] = {
            "schedule_T3": [list(a) for a in core.per_time_alphabets(gen, 3)],
            "projection_equal_T2": core.projection_equal(gen, 2),
            "projection_equal_T3": core.projection_equal(gen, 3),
            "word_count_T2": len(core.trace_words(gen, 2)),
            "projection_word_count_T2": len(core.projection_words(gen, 2)),
            "layered_T2": _trim_layered(layered2),
            "layered_T3": _trim_layered(layered3),
            "stationary": _trim_stationary(stationary),
            "stationary_quotient": _trim_quotient(stat_quot),
            "layered_quotient_T2": _trim_layered_quotient(lay_quot2),
        }
    return {
        "region": "R_memory_coupling",
        "full_interface_quotient_states": full_quotient.state_count,
        "full_interface_quotient_bits": full_quotient.bits,
        "processes": rows,
    }


def temporal_correlation_report(main_report: dict[str, Any]) -> dict[str, Any]:
    const = main_report["processes"]["constant_streams"]
    full = main_report["processes"]["all_streams"]
    alt = main_report["processes"]["alternating_two_phases"]
    periodic = main_report["processes"]["periodic_alternating_phase0"]
    return {
        "same_per_time_alphabet_pair": ["constant_streams", "all_streams"],
        "same_schedule_T3": const["schedule_T3"] == full["schedule_T3"],
        "constant_streams": {
            "layered_T2_bits": const["layered_T2"]["persistent_bits"],
            "stationary_bits": const["stationary"]["persistent_bits"],
            "layered_quotient_T2_bits": const["layered_quotient_T2"]["persistent_bits"],
            "stationary_quotient_bits": const["stationary_quotient"]["persistent_bits"],
        },
        "all_streams": {
            "layered_T2_bits": full["layered_T2"]["persistent_bits"],
            "stationary_bits": full["stationary"]["persistent_bits"],
            "layered_quotient_T2_bits": full["layered_quotient_T2"]["persistent_bits"],
            "stationary_quotient_bits": full["stationary_quotient"]["persistent_bits"],
        },
        "alphabet_abstraction_strict_for_constant_streams": (
            const["layered_T2"]["persistent_bits"] < full["layered_T2"]["persistent_bits"]
            and const["stationary"]["persistent_bits"] < full["stationary"]["persistent_bits"]
        ),
        "alternating": {
            "schedule_T3": alt["schedule_T3"],
            "projection_equal_T2": alt["projection_equal_T2"],
            "layered_T2_bits": alt["layered_T2"]["persistent_bits"],
            "stationary_bits": alt["stationary"]["persistent_bits"],
        },
        "periodic_single_stream": {
            "schedule_T3": periodic["schedule_T3"],
            "projection_equal_T2": periodic["projection_equal_T2"],
            "layered_T2_bits": periodic["layered_T2"]["persistent_bits"],
            "stationary_bits": periodic["stationary"]["persistent_bits"],
        },
    }


def monotonicity_scan_report() -> dict[str, Any]:
    region = fixtures.memory_coupling_region()
    alphabet = (0, 1)
    horizon = 2
    languages = sorted(
        core.all_prefix_closed_languages(alphabet, horizon),
        key=lambda L: (len(L), repr(sorted(L))),
    )
    records = []
    for index, language in enumerate(languages):
        gen = core.trie_automaton(f"L{index}", language, alphabet)
        lay = core.exact_layered_minimal_realization(region, gen, horizon)
        quot = core.exact_layered_quotient(region, gen, horizon)
        projection = core.finite_language_projection(language, alphabet, horizon)
        assert projection == core.projection_words(gen, horizon)
        proj_gen = core.trie_automaton(f"PL{index}", projection, alphabet)
        lay_proj = core.exact_layered_minimal_realization(region, proj_gen, horizon)
        quot_proj = core.exact_layered_quotient(region, proj_gen, horizon)
        records.append({
            "index": index,
            "words": sorted([list(w) for w in language], key=repr),
            "arb_min_max_states": lay["min_max_states"],
            "arb_bits": lay["persistent_bits"],
            "quot_min_max_states": quot["min_max_states"],
            "quot_bits": quot["persistent_bits"],
            "projection_min_max_states": lay_proj["min_max_states"],
            "projection_bits": lay_proj["persistent_bits"],
            "projection_quot_min_max_states": quot_proj["min_max_states"],
            "projection_quot_bits": quot_proj["persistent_bits"],
            "structural_projection_equal": language == projection,
            "alphabet_upper_arb_ok": (
                lay["min_max_states"] <= lay_proj["min_max_states"]
                and lay["persistent_bits"] <= lay_proj["persistent_bits"]
            ),
            "alphabet_upper_quot_ok": (
                quot["min_max_states"] <= quot_proj["min_max_states"]
                and quot["persistent_bits"] <= quot_proj["persistent_bits"]
            ),
            "arb_le_quot_ok": (
                lay["min_max_states"] <= quot["min_max_states"]
                and lay["persistent_bits"] <= quot["persistent_bits"]
            ),
            "cost_exact_without_structural": (
                language != projection
                and lay["min_max_states"] == lay_proj["min_max_states"]
                and lay["persistent_bits"] == lay_proj["persistent_bits"]
            ),
            "alphabet_strict_arb": (
                lay["min_max_states"] < lay_proj["min_max_states"]
                or lay["persistent_bits"] < lay_proj["persistent_bits"]
            ),
        })
    monotonicity_violations = []
    subset_pair_count = 0
    for i, rec_i in enumerate(records):
        Li = set(tuple(w) for w in rec_i["words"])
        for j, rec_j in enumerate(records):
            Lj = set(tuple(w) for w in rec_j["words"])
            if not Li <= Lj:
                continue
            subset_pair_count += 1
            if (
                rec_i["arb_min_max_states"] > rec_j["arb_min_max_states"]
                or rec_i["arb_bits"] > rec_j["arb_bits"]
                or rec_i["quot_min_max_states"] > rec_j["quot_min_max_states"]
                or rec_i["quot_bits"] > rec_j["quot_bits"]
            ):
                monotonicity_violations.append([i, j])
    return {
        "horizon": horizon,
        "language_count": len(languages),
        "subset_pair_count": subset_pair_count,
        "monotonicity_violations": monotonicity_violations,
        "alphabet_upper_violations_arb": [
            r["index"] for r in records if not r["alphabet_upper_arb_ok"]
        ],
        "alphabet_upper_violations_quot": [
            r["index"] for r in records if not r["alphabet_upper_quot_ok"]
        ],
        "arb_le_quot_violations": [
            r["index"] for r in records if not r["arb_le_quot_ok"]
        ],
        "structural_projection_equal_count": sum(
            1 for r in records if r["structural_projection_equal"]
        ),
        "alphabet_cost_exact_count": sum(
            1 for r in records
            if r["arb_min_max_states"] == r["projection_min_max_states"]
        ),
        "strict_alphabet_abstraction_indices": [
            r["index"] for r in records if r["alphabet_strict_arb"]
        ],
        "cost_exact_without_structural_indices": [
            r["index"] for r in records
            if r["cost_exact_without_structural"]
        ],
        "strict_quotient_gap_indices": [
            r["index"] for r in records
            if r["arb_min_max_states"] < r["quot_min_max_states"]
        ],
        "records": records,
    }


def product_shuffle_report() -> dict[str, Any]:
    full = core.full_automaton((0, 1), "G_full01")
    const = core.constant_stream_automaton((0, 1), "G_const01")
    phase01 = core.periodic_stream_automaton((0, 1), "G_phase01")
    phase10 = core.periodic_stream_automaton((1, 0), "G_phase10")
    full_x = core.full_automaton((2,), "G_full_x")
    product_cases = [
        ("full_full", full, full),
        ("periodic_pair", phase01, phase10),
        ("periodic_full", phase01, full),
        ("const_const", const, const),
        ("const_full", const, full),
    ]
    product_rows = []
    theorem_violations = []
    for name, g1, g2 in product_cases:
        for horizon in (2, 3):
            prod = core.product_automaton(g1, g2)
            exact = core.projection_equal(prod, horizon)
            factor_exact = (
                core.projection_equal(g1, horizon)
                and core.projection_equal(g2, horizon)
            )
            if exact != factor_exact:
                theorem_violations.append([name, horizon])
            product_rows.append({
                "case": name,
                "horizon": horizon,
                "product_projection_equal": exact,
                "factor_projection_equal": factor_exact,
                "word_count": len(core.trace_words(prod, horizon)),
                "projection_word_count": len(core.projection_words(prod, horizon)),
            })

    shuffle_rows = []
    for horizon in (2, 3):
        const_words = core.trace_words(const, horizon)
        full_words = core.trace_words(full, horizon)
        full_x_words = core.trace_words(full_x, horizon)
        for name, L1, A1, L2, A2 in [
            ("const01_shuffle_fullx", const_words, (0, 1), full_x_words, (2,)),
            ("full01_shuffle_fullx", full_words, (0, 1), full_x_words, (2,)),
        ]:
            union = tuple(A1) + tuple(A2)
            shuffled = core.shuffle_language(L1, A1, L2, A2, horizon)
            projection = core.finite_language_projection(shuffled, union, horizon)
            strict_witness = sorted(projection - shuffled)
            shuffle_rows.append({
                "case": name,
                "horizon": horizon,
                "shuffle_projection_equal": shuffled == projection,
                "shuffle_word_count": len(shuffled),
                "projection_word_count": len(projection),
                "shuffle_subset_of_projection": shuffled <= projection,
                "first_projection_not_shuffle": (
                    list(strict_witness[0]) if strict_witness else None
                ),
                "per_time_alphabets": [
                    list(a)
                    for a in core.finite_language_per_time_alphabets(
                        shuffled, union, horizon
                    )
                ],
            })
    return {
        "product_theorem_violations": theorem_violations,
        "product_cases": product_rows,
        "shuffle_cases": shuffle_rows,
    }


def _layered_one_state_output_witness(
    alphabets: tuple[int, ...],
    outputs: tuple[int, ...],
    horizon: int,
) -> Any:
    from experiments.contextual_theory.model import LayeredTransducer

    layers = tuple((0,) for _ in range(horizon + 1))
    transition = {
        (t, 0, a): 0
        for t in range(horizon)
        for a in alphabets
    }
    output = {
        (t, 0, a): outputs[a]
        for t in range(horizon)
        for a in alphabets
    }
    return LayeredTransducer(
        name="one-state-candidate",
        inputs=tuple(alphabets),
        outputs=tuple(outputs),
        layers=layers,
        transition=transition,
        output=output,
        initial=(0,),
    )


def feedback_report() -> dict[str, Any]:
    region = fixtures.feedback_observer_region()
    env = fixtures.feedback_self_read_environment((0, 1))
    coupled_words_T3 = core.coupled_emitted_words(region, env, 3)
    expected_constant_T3 = {
        word
        for a in (0, 1)
        for word in [(a,) * k for k in range(4)]
    }
    schedules_T3 = core.coupled_per_time_alphabets(region, env, 3)
    infinite_alphabet = core.coupled_infinite_reachable_alphabets(region, env)

    # Check every coupled reachable pair stays on a constant emitted stream.
    prod = couple(region, env)
    reachable_pairs = sorted(
        frozenset().union(*reach_layers(prod, None)), key=repr
    )
    constant_stream_invariant = True
    for (s, q) in reachable_pairs:
        emitted = {
            env.interface_output[(q, i)] for i in env.external_inputs
        }
        if len(emitted) != 1:
            constant_stream_invariant = False
            break
        a = next(iter(emitted))
        for i in env.external_inputs:
            b = region.output[(s, a)]
            s2 = region.transition[(s, a)]
            q2 = env.transition[(q, i, b)]
            emitted_next = {
                env.interface_output[(q2, i2)] for i2 in env.external_inputs
            }
            if emitted_next != {a}:
                constant_stream_invariant = False
                break
        if not constant_stream_invariant:
            break

    # Exact coupled stationary witness: one state, lambda'(a)=a.
    repl = MealyMachine(
        "R_feedback_one_state",
        (0,),
        (0, 1),
        (0, 1),
        {(0, a): 0 for a in (0, 1)},
        {(0, a): a for a in (0, 1)},
        (0,),
    )
    stationary_valid, stationary_cex = core.coupled_stationary_validity(
        region, env, repl, {0: 0}
    )

    layered_results = {}
    for horizon in (2, 3):
        layered = _layered_one_state_output_witness(
            (0, 1), (0, 1), horizon
        )
        valid, cex = core.coupled_layered_validity(
            region, env, layered, {0: 0}, horizon
        )
        layered_results[str(horizon)] = {
            "valid_one_state_per_layer": valid,
            "counterexample": list(cex) if cex is not None else None,
            "persistent_bits": 0,
        }

    # Actual emitted trace language cost (finite trie T=2,3 and infinite
    # constant-stream generator).
    emitted_trie_T3 = core.trie_automaton(
        "coupled_emitted_T3", coupled_words_T3, (0, 1)
    )
    emitted_layered_T2 = core.exact_layered_minimal_realization(
        region, emitted_trie_T3, 2
    )
    emitted_layered_T3 = core.exact_layered_minimal_realization(
        region, emitted_trie_T3, 3
    )
    const_gen = core.constant_stream_automaton((0, 1), "G_const")
    emitted_stationary = core.exact_stationary_minimal_realization(
        region, const_gen
    )

    # Alphabet abstraction: per-time schedule is {0,1} at every layer.
    full_gen = core.full_automaton((0, 1), "G_full_abstraction")
    alphabet_layered_T2 = core.exact_layered_minimal_realization(
        region, full_gen, 2
    )
    alphabet_layered_T3 = core.exact_layered_minimal_realization(
        region, full_gen, 3
    )
    alphabet_stationary = core.exact_stationary_minimal_realization(
        region, full_gen
    )

    # Output-dependent feedback vs holding q fixed (ignoring b).
    cycle_region = fixtures.fed_back_cycle_region()
    env_initial_one = fixtures.feedback_self_read_environment((1,))
    coupled_words_cycle_T3 = core.coupled_emitted_words(
        cycle_region, env_initial_one, 3
    )
    ignored_words_cycle_T3 = {
        (1,) * k for k in range(4)
    }
    return {
        "coupled_words_T3": sorted(
            [list(w) for w in coupled_words_T3], key=lambda w: (len(w), repr(w))
        ),
        "coupled_words_equal_constant_prefixes_T3": (
            coupled_words_T3 == expected_constant_T3
        ),
        "coupled_constant_stream_invariant_on_all_reachable_pairs": (
            constant_stream_invariant
        ),
        "coupled_schedules_T3": [list(a) for a in schedules_T3],
        "coupled_infinite_alphabet": list(infinite_alphabet),
        "coupled_stationary_one_state_valid": stationary_valid,
        "coupled_stationary_counterexample": (
            list(stationary_cex) if stationary_cex is not None else None
        ),
        "coupled_stationary_exact": {
            "min_states": 1,
            "persistent_bits": 0,
        },
        "coupled_layered_exact": layered_results,
        "emitted_language_layered_T2_bits": emitted_layered_T2["persistent_bits"],
        "emitted_language_layered_T3_bits": emitted_layered_T3["persistent_bits"],
        "emitted_language_stationary_bits": emitted_stationary["persistent_bits"],
        "alphabet_abstraction_layered_T2_bits": alphabet_layered_T2["persistent_bits"],
        "alphabet_abstraction_layered_T3_bits": alphabet_layered_T3["persistent_bits"],
        "alphabet_abstraction_stationary_bits": alphabet_stationary["persistent_bits"],
        "alphabet_abstraction_strict": (
            0 < alphabet_layered_T2["persistent_bits"]
            and 0 < alphabet_stationary["persistent_bits"]
        ),
        "feedback_ignored_comparison": {
            "region": "R_memory_coupling",
            "environment": "B_feedback_self_read_init1",
            "coupled_words_T3": sorted(
                [list(w) for w in coupled_words_cycle_T3],
                key=lambda w: (len(w), repr(w)),
            ),
            "held_q_fixed_words_T3": sorted(
                [list(w) for w in ignored_words_cycle_T3],
                key=lambda w: (len(w), repr(w)),
            ),
            "languages_differ": coupled_words_cycle_T3 != ignored_words_cycle_T3,
            "difference_words": sorted(
                [list(w) for w in (coupled_words_cycle_T3 ^ ignored_words_cycle_T3)],
                key=lambda w: (len(w), repr(w)),
            ),
        },
    }


def distribution_report() -> dict[str, Any]:
    region = fixtures.swapped_output_region()
    iid = core.iid_word_distribution(
        (0, 1), 2, {0: Fraction(1, 2), 1: Fraction(1, 2)}
    )
    iid3 = core.iid_word_distribution(
        (0, 1), 3, {0: Fraction(1, 2), 1: Fraction(1, 2)}
    )
    rows = {}
    for horizon, dist in [(2, iid), (3, iid3)]:
        d0 = core.output_word_distribution(region, 0, dist)
        d1 = core.output_word_distribution(region, 1, dist)
        rows[f"iid_fair_T{horizon}"] = {
            "distributions_equal": core.distributions_equal(d0, d1),
            "total_variation": str(core.distribution_total_variation(d0, d1)),
            "output_word_count": len(d0),
            "all_probabilities_equal_2_to_minus_T": all(
                p == Fraction(1, 2 ** horizon) for p in d0.values()
            ) and all(p == Fraction(1, 2 ** horizon) for p in d1.values()),
        }
    zero_dist = {(0,) * 3: Fraction(1)}
    d0_zero = core.output_word_distribution(region, 0, zero_dist)
    d1_zero = core.output_word_distribution(region, 1, zero_dist)
    # Deterministic constant streams with asymmetric weights 1/3 on 0^3 and
    # 2/3 on 1^3.
    const_law = {
        (0,) * 3: Fraction(1, 3),
        (1,) * 3: Fraction(2, 3),
    }
    d0_const = core.output_word_distribution(region, 0, const_law)
    d1_const = core.output_word_distribution(region, 1, const_law)
    return {
        "region": "R_swapped_output",
        "iid_fair_rows": rows,
        "deterministic_zero_T3": {
            "state0_output_word": list(next(iter(d0_zero))) if len(d0_zero) == 1 else None,
            "state1_output_word": list(next(iter(d1_zero))) if len(d1_zero) == 1 else None,
            "distributions_equal": core.distributions_equal(d0_zero, d1_zero),
            "total_variation": str(core.distribution_total_variation(d0_zero, d1_zero)),
        },
        "constant_stream_law_asymmetric_T3": {
            "state0_distribution": {
                repr(k): str(v) for k, v in sorted(d0_const.items())
            },
            "state1_distribution": {
                repr(k): str(v) for k, v in sorted(d1_const.items())
            },
            "distributions_equal": core.distributions_equal(d0_const, d1_const),
            "total_variation": str(core.distribution_total_variation(d0_const, d1_const)),
        },
        "pointwise_trace_note": (
            "On every deterministic input word the two states output "
            "complementary words, so pointwise trace semantics distinguishes "
            "them while the fair iid output distributions coincide."
        ),
    }


def run_checks() -> dict[str, Any]:
    main = main_fixture_report()
    results: dict[str, Any] = {
        "theory_version": "round5_lane3_boundary_process_v1",
        "cost_conventions": {
            "persistent_bits": (
                "ceil(log2(max reachable replacement states per layer)); "
                "1 state = 0 bits"
            ),
            "layered_clock": "free layer transitions, layered transducer layers 0..T",
            "table_states": "sum of reachable replacement states over layers including terminal sink",
            "environment_states": "free (not charged), Round-4 convention",
            "interface_encoder_program_cost": "not charged in this lane",
            "runtime": "not modeled; static state counts only",
        },
        "fixtures": fixtures.fixture_descriptions(),
        "main_fixture": main,
        "temporal_correlation": temporal_correlation_report(main),
        "monotonicity_scan_T2": monotonicity_scan_report(),
        "product_shuffle": product_shuffle_report(),
        "feedback": feedback_report(),
        "distribution": distribution_report(),
    }
    payload = json.dumps(results, sort_keys=True, indent=2)
    results["_meta"] = {
        "canonical_json_sha256_without_meta": hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()
    }
    return results


def main() -> None:
    results = run_checks()
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(
        json.dumps(results, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {out}")
    print("main fixture const/full bits:",
          results["temporal_correlation"]["constant_streams"]["stationary_bits"],
          results["temporal_correlation"]["all_streams"]["stationary_bits"])
    print("monotonicity violations:",
          results["monotonicity_scan_T2"]["monotonicity_violations"])
    print("alphabet upper violations:",
          results["monotonicity_scan_T2"]["alphabet_upper_violations_arb"])
    print("feedback alphabet strict:",
          results["feedback"]["alphabet_abstraction_strict"])


if __name__ == "__main__":
    main()
