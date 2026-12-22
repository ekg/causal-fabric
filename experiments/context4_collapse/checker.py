"""Deterministic exact checker for Round 4 lane 1 response-equality collapse."""

from __future__ import annotations

import hashlib
import itertools
import json
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from typing import Any, Hashable

from experiments.contextual_theory.model import (
    Environment,
    MealyMachine,
    check_stationary_replacement,
    couple,
    find_one_state_replacements,
    replacement_coupled_state_counts,
    replacement_from_singleton_state_quotient,
)

from . import fixtures as F
from .collapse import (
    bounded_search_summary,
    bounded_stationary_replacement_search,
    environment_to_dict,
    exact_min_cost_singleton,
    machine_to_dict,
    profile_summary,
    profiles_equal,
    quotient_cost_summary,
    response_profile,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def full_interface_env(region: MealyMachine) -> Environment:
    """Singleton context exposing every interface input and output faithfully."""
    q = 0
    A = tuple(region.inputs)
    B = tuple(region.outputs)
    return Environment(
        name="E_full_interface",
        states=(q,),
        external_inputs=A,
        external_outputs=B,
        interface_inputs=A,
        interface_outputs=B,
        transition={(q, i, b): q for i in A for b in B},
        interface_output={(q, i): i for i in A},
        observation={(q, i, b): b for i in A for b in B},
        initial=(q,),
    )


def _cost_vector(cost: dict[str, Any]) -> list[int]:
    if "layer_counts" in cost:
        return list(cost["layer_counts"])
    return [int(cost["states"])]


def singleton_pair_report(
    label: str,
    r1: MealyMachine,
    r2: MealyMachine,
    env: Environment,
    horizons: tuple[int, ...],
) -> dict[str, Any]:
    """Exact report for a pair in a singleton environment (all formulas exact)."""
    profile_rows: dict[str, Any] = {}
    cost_rows: dict[str, Any] = {}
    for h in (None,) + tuple(horizons):
        key = "stationary" if h is None else f"T{h}"
        p1 = response_profile(r1, env, h)
        p2 = response_profile(r2, env, h)
        profile_rows[key] = {
            "R1": profile_summary(p1),
            "R2": profile_summary(p2),
            "equal": profiles_equal(p1, p2),
        }
        c1 = exact_min_cost_singleton(r1, env, h)
        c2 = exact_min_cost_singleton(r2, env, h)
        cost_rows[key] = {
            "R1": c1,
            "R2": c2,
            "equal_states": _cost_vector(c1) == _cost_vector(c2),
            "equal_bits": c1["bits"] == c2["bits"],
        }
    q1 = quotient_cost_summary(r1, env)
    q2 = quotient_cost_summary(r2, env)
    full = full_interface_env(r1)
    fp1 = response_profile(r1, full, None)
    fp2 = response_profile(r2, full, None)
    return {
        "label": label,
        "environment": env.name,
        "regions": {"R1": r1.name, "R2": r2.name},
        "E_response_profiles": profile_rows,
        "arbitrary_costs": cost_rows,
        "quotient_costs": {"R1": q1, "R2": q2},
        "full_interface_response_equal": profiles_equal(fp1, fp2),
        "full_interface_response_profiles": {
            "R1": profile_summary(fp1),
            "R2": profile_summary(fp2),
        },
        "full_interface_arbitrary_cost": {
            "R1": exact_min_cost_singleton(r1, full, None),
            "R2": exact_min_cost_singleton(r2, full, None),
        },
    }


def _explicit_validity_report(
    region: MealyMachine,
    env: Environment,
    candidate: MealyMachine,
    initial_map: dict[Hashable, Hashable],
) -> dict[str, Any]:
    ok, cex = check_stationary_replacement(region, env, candidate, initial_map)
    counts = replacement_coupled_state_counts(region, env, candidate, initial_map)
    return {
        "valid": ok,
        "counterexample": None if cex is None else [repr(x) for x in cex],
        **counts,
    }


def multi_init_hidden_report() -> dict[str, Any]:
    """Hidden environment initial state fixture (Q has two initial states)."""
    env = F.multi_init_env()
    r1 = F.const0_1state()
    r2 = F.delayed_switch()
    env_q0 = replace(env, name="E_multi_init_q0_only", initial=("q0",))

    full_profiles = {
        "R1": response_profile(r1, env, None),
        "R2": response_profile(r2, env, None),
    }
    q0_profiles = {
        "R1": response_profile(r1, env_q0, None),
        "R2": response_profile(r2, env_q0, None),
    }
    one_state_r1 = find_one_state_replacements(r1, env, horizon=None)
    one_state_r2 = find_one_state_replacements(r2, env, horizon=None)
    # R2 itself is a valid 2-state replacement under the full declared Q0.
    score_ok = _explicit_validity_report(
        r2, env, r2, {r2.initial[0]: r2.initial[0]}
    )
    score_r1 = _explicit_validity_report(
        r1, env, r1, {r1.initial[0]: r1.initial[0]}
    )
    search_r1 = bounded_stationary_replacement_search(r1, env, max_states=2)
    search_r2 = bounded_stationary_replacement_search(r2, env, max_states=2)
    return {
        "label": "hidden_environment_initial_state",
        "environment": environment_to_dict(env),
        "regions": {"R1": machine_to_dict(r1), "R2": machine_to_dict(r2)},
        "full_declared_Q0_response_equal": profiles_equal(
            full_profiles["R1"], full_profiles["R2"]
        ),
        "q0_only_response_equal": profiles_equal(
            q0_profiles["R1"], q0_profiles["R2"]
        ),
        "full_profile_summaries": {
            "R1": profile_summary(full_profiles["R1"]),
            "R2": profile_summary(full_profiles["R2"]),
        },
        "q0_profile_summaries": {
            "R1": profile_summary(q0_profiles["R1"]),
            "R2": profile_summary(q0_profiles["R2"]),
        },
        "one_state_search_full_Q0": {
            "R1": one_state_r1,
            "R2": one_state_r2,
        },
        "identity_replacement_validity": {"R1": score_r1, "R2": score_ok},
        "bounded_search_full_Q0": {
            "R1": bounded_search_summary(search_r1),
            "R2": bounded_search_summary(search_r2),
        },
        "exact_arbitrary_bits_full_Q0": {"R1": 0, "R2": 1},
    }


def phase_mask_report() -> dict[str, Any]:
    """Partial observation / masked-don't-care phases (Q has two states)."""
    env = F.phase_mask_env()
    r1 = F.const0_1state()
    r2 = F.toggle_visible()
    profiles = {}
    for h in (None, 1, 2, 3):
        key = "stationary" if h is None else f"T{h}"
        p1 = response_profile(r1, env, h)
        p2 = response_profile(r2, env, h)
        profiles[key] = {
            "R1": profile_summary(p1),
            "R2": profile_summary(p2),
            "equal": profiles_equal(p1, p2),
        }
    one_state_r1 = find_one_state_replacements(r1, env, horizon=None)
    one_state_r2 = find_one_state_replacements(r2, env, horizon=None)
    search_r1 = bounded_stationary_replacement_search(r1, env, max_states=2)
    search_r2 = bounded_stationary_replacement_search(r2, env, max_states=2)
    full = full_interface_env(r1)
    full_profiles = {
        "R1": response_profile(r1, full, None),
        "R2": response_profile(r2, full, None),
    }
    q1 = quotient_cost_summary(r1, env)
    q2 = quotient_cost_summary(r2, env)
    return {
        "label": "phase_masked_partial_observation",
        "environment": environment_to_dict(env),
        "regions": {"R1": machine_to_dict(r1), "R2": machine_to_dict(r2)},
        "E_response_profiles": profiles,
        "one_state_search": {"R1": one_state_r1, "R2": one_state_r2},
        "bounded_search": {
            "R1": bounded_search_summary(search_r1),
            "R2": bounded_search_summary(search_r2),
        },
        "bounded_search_feasible_sets_equal": (
            search_r1["feasible_table_signatures"]
            == search_r2["feasible_table_signatures"]
        ),
        "quotient_costs": {"R1": q1, "R2": q2},
        "full_interface_response_equal": profiles_equal(
            full_profiles["R1"], full_profiles["R2"]
        ),
        "full_interface_arbitrary_cost": {
            "R1": exact_min_cost_singleton(r1, full, None),
            "R2": exact_min_cost_singleton(r2, full, None),
        },
    }


# ---------------------------------------------------------------------------
# Distributional vs pointwise fixture
# ---------------------------------------------------------------------------

def output_word_distribution(
    region: MealyMachine,
    env: Environment,
    length: int,
) -> dict[tuple[str, ...], Fraction]:
    """Exact output-trace distribution under uniform iid external inputs."""
    product = couple(region, env)
    p = Fraction(1, 2 ** length)
    dist: Counter[tuple[str, ...]] = Counter()
    for word in itertools.product(product.inputs, repeat=length):
        state = product.initial[0]
        out: list[str] = []
        for i in word:
            out.append(repr(product.output[(state, i)]))
            state = product.transition[(state, i)]
        dist[tuple(out)] += p
    return dict(dist)


def total_variation(dist1: dict[Any, Fraction], dist2: dict[Any, Fraction]) -> Fraction:
    keys = set(dist1) | set(dist2)
    return sum((abs(dist1.get(k, Fraction(0)) - dist2.get(k, Fraction(0))) for k in keys), Fraction(0)) / 2


def distribution_report() -> dict[str, Any]:
    env = F.full_env()
    r1 = F.not_a_region()
    r2 = F.parity_accumulate()
    dist_rows = {}
    for n in (1, 2, 3, 4):
        d1 = output_word_distribution(r1, env, n)
        d2 = output_word_distribution(r2, env, n)
        dist_rows[f"length_{n}"] = {
            "R1_support": len(d1),
            "R2_support": len(d2),
            "R1_uniform": all(v == Fraction(1, 2 ** n) for v in d1.values()) and len(d1) == 2 ** n,
            "R2_uniform": all(v == Fraction(1, 2 ** n) for v in d2.values()) and len(d2) == 2 ** n,
            "distributions_equal": d1 == d2,
            "total_variation": str(total_variation(d1, d2)),
        }
    p1 = response_profile(r1, env, None)
    p2 = response_profile(r2, env, None)
    return {
        "label": "exact_pointwise_vs_distributional",
        "environment": environment_to_dict(env),
        "regions": {"R1": machine_to_dict(r1), "R2": machine_to_dict(r2)},
        "input_law": "uniform iid over external inputs {0,1}",
        "distributions": dist_rows,
        "pointwise_response_equal": profiles_equal(p1, p2),
        "pointwise_profile_summaries": {
            "R1": profile_summary(p1),
            "R2": profile_summary(p2),
        },
        "exact_stationary_arbitrary_cost": {
            "R1": exact_min_cost_singleton(r1, env, None),
            "R2": exact_min_cost_singleton(r2, env, None),
        },
    }


# ---------------------------------------------------------------------------
# Exhaustive two-state scan
# ---------------------------------------------------------------------------

def enumerate_two_state_regions() -> list[MealyMachine]:
    """All 256 deterministic 2-state tables with A=B={0,1}, all 3 initial sets."""
    A = (0, 1)
    B = (0, 1)
    cells = [(s, a) for s in (0, 1) for a in A]
    regions: list[MealyMachine] = []
    for next_vals in itertools.product((0, 1), repeat=len(cells)):
        for out_vals in itertools.product(B, repeat=len(cells)):
            trans = {cells[k]: next_vals[k] for k in range(len(cells))}
            outs = {cells[k]: out_vals[k] for k in range(len(cells))}
            for init in ((0,), (1,), (0, 1)):
                regions.append(
                    MealyMachine(
                        name=f"two_state_{next_vals}_{out_vals}_init_{init}",
                        states=(0, 1),
                        inputs=A,
                        outputs=B,
                        transition=trans,
                        output=outs,
                        initial=init,
                    )
                )
    return regions


def _fixed0_observe_env() -> Environment:
    q = 0
    I = (0,)
    A = (0, 1)
    B = (0, 1)
    return Environment(
        name="E_fixed0_observe",
        states=(q,),
        external_inputs=I,
        external_outputs=B,
        interface_inputs=A,
        interface_outputs=B,
        transition={(q, i, b): q for i in I for b in B},
        interface_output={(q, i): 0 for i in I},
        observation={(q, i, b): b for i in I for b in B},
        initial=(q,),
    )


def exhaustive_scan() -> dict[str, Any]:
    """Group all 2-state regions by E-response profile and test collapse."""
    regions = enumerate_two_state_regions()
    envs = [F.full_env(), _fixed0_observe_env(), F.empty_fixed0_env()]
    env_reports: dict[str, Any] = {}
    for env in envs:
        rows = []
        for region in regions:
            row = {"region": region, "profiles": {}, "costs": {}, "quotient": None}
            for h in (None, 1, 2):
                key = "stationary" if h is None else f"T{h}"
                row["profiles"][key] = response_profile(region, env, h)["set"]
                row["costs"][key] = exact_min_cost_singleton(region, env, h)
            row["quotient"] = quotient_cost_summary(region, env)
            rows.append(row)

        collapse_violations: list[dict[str, Any]] = []
        quotient_violations: list[dict[str, Any]] = []
        groups_by_horizon: dict[str, int] = {}
        for key in ("stationary", "T1", "T2"):
            groups: dict[Any, list[dict[str, Any]]] = {}
            for row in rows:
                groups.setdefault(row["profiles"][key], []).append(row)
            groups_by_horizon[key] = len(groups)
            for group in groups.values():
                base = group[0]
                for row in group[1:]:
                    c0 = base["costs"][key]
                    c1 = row["costs"][key]
                    if _cost_vector(c0) != _cost_vector(c1) or c0["bits"] != c1["bits"]:
                        collapse_violations.append(
                            {
                                "horizon": key,
                                "region_a": machine_to_dict(base["region"]),
                                "region_b": machine_to_dict(row["region"]),
                                "cost_a": c0,
                                "cost_b": c1,
                            }
                        )
        # Quotient collapse checked on stationary profiles.
        groups = {}
        for row in rows:
            groups.setdefault(row["profiles"]["stationary"], []).append(row)
        for group in groups.values():
            base = group[0]
            for row in group[1:]:
                q0 = base["quotient"]
                q1 = row["quotient"]
                if (
                    q0["min_bits"] != q1["min_bits"]
                    or q0["min_reachable_states"] != q1["min_reachable_states"]
                ):
                    quotient_violations.append(
                        {
                            "region_a": machine_to_dict(base["region"]),
                            "region_b": machine_to_dict(row["region"]),
                            "quotient_a": q0,
                            "quotient_b": q1,
                            "profile_sha256": profile_summary(
                                {"set": base["profiles"]["stationary"], "indexed": {}}
                            )["profile_sha256"],
                        }
                    )
        env_reports[env.name] = {
            "regions_checked": len(rows),
            "profile_groups_by_horizon": groups_by_horizon,
            "collapse_violation_count": len(collapse_violations),
            "collapse_violations": collapse_violations[:5],
            "quotient_violation_count": len(quotient_violations),
            "quotient_violation_example": (
                quotient_violations[0] if quotient_violations else None
            ),
        }
    return {
        "region_count": len(regions),
        "environments": env_reports,
        "total_collapse_violations": sum(
            e["collapse_violation_count"] for e in env_reports.values()
        ),
    }


# ---------------------------------------------------------------------------
# Main check suite
# ---------------------------------------------------------------------------

def run_checks() -> dict[str, Any]:
    # 1. Nontrivial positive pair / quotient failure under partial output observation.
    parity_pair = singleton_pair_report(
        "parity2_vs_parity4_parity_observation",
        F.parity2(),
        F.parity4(),
        F.parity_coarse_single_env(),
        horizons=(1, 2, 3),
    )
    env_p = F.parity_coarse_single_env()
    rp2, imap2 = replacement_from_singleton_state_quotient(F.parity2(), env_p)
    rp4, imap4 = replacement_from_singleton_state_quotient(F.parity4(), env_p)
    parity_pair["explicit_singleton_replacements"] = {
        "R1": _explicit_validity_report(F.parity2(), env_p, rp2, imap2),
        "R2": _explicit_validity_report(F.parity4(), env_p, rp4, imap4),
    }

    # 2. Unobserved interface port pair (singleton env).
    unobserved_pair = singleton_pair_report(
        "const0_vs_toggle_unusedport_unobserved_port",
        F.const0_1state(),
        F.toggle_unusedport(),
        F.empty_fixed0_env(),
        horizons=(1, 2),
    )
    env_e = F.empty_fixed0_env()
    search_u1 = bounded_stationary_replacement_search(F.const0_1state(), env_e, max_states=2)
    search_u2 = bounded_stationary_replacement_search(F.toggle_unusedport(), env_e, max_states=2)
    unobserved_pair["bounded_search"] = {
        "R1": bounded_search_summary(search_u1),
        "R2": bounded_search_summary(search_u2),
    }
    unobserved_pair["bounded_search_feasible_sets_equal"] = (
        search_u1["feasible_table_signatures"] == search_u2["feasible_table_signatures"]
    )

    # 3. Partial observation / masked phases (Q=2).
    phase = phase_mask_report()

    # 4. Hidden environment initial state (Q=2, Q0 has 2 states).
    hidden_init = multi_init_hidden_report()

    # 5. Fixed vs varying region initial set.
    full = F.full_env()
    r_const = F.const0_1state()
    r_two = F.two_consts()
    r_two_var = F.with_initial(r_two, (0, 1), "varying_all_states")
    fixed_report = singleton_pair_report(
        "fixed_initial_set_const0_vs_two_consts",
        r_const,
        r_two,
        full,
        horizons=(1, 2),
    )
    varying_profiles = {
        "R1": profile_summary(response_profile(r_const, full, None)),
        "R2": profile_summary(response_profile(r_two_var, full, None)),
        "equal": profiles_equal(
            response_profile(r_const, full, None),
            response_profile(r_two_var, full, None),
        ),
    }
    varying_costs = {
        "stationary": {
            "R1": exact_min_cost_singleton(r_const, full, None),
            "R2": exact_min_cost_singleton(r_two_var, full, None),
        },
        "T1": {
            "R1": exact_min_cost_singleton(r_const, full, 1),
            "R2": exact_min_cost_singleton(r_two_var, full, 1),
        },
        "T2": {
            "R1": exact_min_cost_singleton(r_const, full, 2),
            "R2": exact_min_cost_singleton(r_two_var, full, 2),
        },
    }
    varying_report = {
        "label": "varying_initial_set_all_states",
        "profiles": varying_profiles,
        "costs": varying_costs,
        "quotient_costs": {
            "R1_fixed": quotient_cost_summary(r_const, full),
            "R2_fixed": quotient_cost_summary(r_two, full),
            "R2_varying": quotient_cost_summary(r_two_var, full),
        },
    }

    # 6. Finite horizon vs stationary.
    horizon_report = singleton_pair_report(
        "const0_vs_delay2_finite_horizon",
        r_const,
        F.delay2_region(),
        full,
        horizons=(1, 2, 3, 4),
    )

    # 7. Distributional vs exact pointwise.
    dist_report = distribution_report()

    # 8. Exhaustive two-state scan.
    scan = exhaustive_scan()

    results = {
        "definitions": {
            "region": "finite deterministic Mealy machine R=(S,A,B,delta,lambda,S0)",
            "environment": "finite deterministic transducer E=(Q,I,O,eta,omega,nu,Q0)",
            "response_profile": (
                "For each s0 in S0, tuple over q0 in Q0 (declared order) of rooted "
                "external response of product (s0,q0); horizon finite tree or "
                "infinite canonical rooted Mealy realization; profile set ignores "
                "duplicate identical vectors across initial states."
            ),
            "arbitrary_cost": (
                "minimum coupled-reachable replacement state count / ceil(log2) "
                "persistent bits over deterministic Mealy replacements with same A,B "
                "valid in E from initial map on S0; for singleton Q exact via Round-3 "
                "product minimization; finite-horizon layered via product layered "
                "residual classes."
            ),
            "quotient_cost": (
                "minimum over Mealy congruences/quotients of R valid in E of "
                "coupled-reachable quotient state count/bits (relative to full "
                "interface behavior of R)."
            ),
            "cost_units": "state count and ceil_log2 persistent bits reported separately from table bits",
        },
        "fixture_tables": {
            "R_const0_1state": machine_to_dict(F.const0_1state()),
            "R_toggle_unusedport": machine_to_dict(F.toggle_unusedport()),
            "R_toggle_visible": machine_to_dict(F.toggle_visible()),
            "R_parity2": machine_to_dict(F.parity2()),
            "R_parity4": machine_to_dict(F.parity4()),
            "R_two_consts": machine_to_dict(F.two_consts()),
            "R_delayed_switch": machine_to_dict(F.delayed_switch()),
            "R_delay2": machine_to_dict(F.delay2_region()),
            "R_not_a": machine_to_dict(F.not_a_region()),
            "R_parity_accumulate": machine_to_dict(F.parity_accumulate()),
            "E_empty_fixed0": environment_to_dict(F.empty_fixed0_env()),
            "E_phase_mask": environment_to_dict(F.phase_mask_env()),
            "E_parity_coarse_single": environment_to_dict(F.parity_coarse_single_env()),
            "E_multi_init": environment_to_dict(F.multi_init_env()),
            "E_full": environment_to_dict(F.full_env()),
        },
        "fixture_pairs": {
            "parity_pair": parity_pair,
            "unobserved_port_pair": unobserved_pair,
            "phase_mask_pair": phase,
            "hidden_initial_state_pair": hidden_init,
            "fixed_initial_set_pair": fixed_report,
            "varying_initial_set_pair": varying_report,
            "finite_horizon_pair": horizon_report,
            "distributional_pair": dist_report,
        },
        "exhaustive_scan": scan,
    }

    # Summary expected invariants (tests assert these; stored for audit).
    results["summary_checks"] = {
        "parity_pair_E_response_equal_all_horizons": all(
            row["equal"] for row in parity_pair["E_response_profiles"].values()
        ),
        "parity_pair_arbitrary_costs_equal_all_horizons": all(
            row["equal_bits"] and row["equal_states"]
            for row in parity_pair["arbitrary_costs"].values()
        ),
        "parity_pair_quotient_differs": (
            parity_pair["quotient_costs"]["R1"]["min_bits"]
            != parity_pair["quotient_costs"]["R2"]["min_bits"]
        ),
        "unobserved_port_E_response_equal": all(
            row["equal"] for row in unobserved_pair["E_response_profiles"].values()
        ),
        "unobserved_port_arbitrary_costs_equal": all(
            row["equal_bits"] and row["equal_states"]
            for row in unobserved_pair["arbitrary_costs"].values()
        ),
        "unobserved_port_quotient_differs": (
            unobserved_pair["quotient_costs"]["R1"]["min_bits"]
            != unobserved_pair["quotient_costs"]["R2"]["min_bits"]
        ),
        "unobserved_port_bounded_feasible_sets_equal": unobserved_pair[
            "bounded_search_feasible_sets_equal"
        ],
        "phase_mask_E_response_equal": all(
            row["equal"] for row in phase["E_response_profiles"].values()
        ),
        "phase_mask_one_state_valid_both": (
            phase["one_state_search"]["R1"]["exact_zero_bits"]
            and phase["one_state_search"]["R2"]["exact_zero_bits"]
        ),
        "phase_mask_bounded_feasible_sets_equal": phase[
            "bounded_search_feasible_sets_equal"
        ],
        "phase_mask_quotient_differs": (
            phase["quotient_costs"]["R1"]["min_bits"]
            != phase["quotient_costs"]["R2"]["min_bits"]
        ),
        "hidden_init_full_response_differs": not hidden_init[
            "full_declared_Q0_response_equal"
        ],
        "hidden_init_q0_response_equal": hidden_init["q0_only_response_equal"],
        "hidden_init_R1_zero_bits": hidden_init["one_state_search_full_Q0"]["R1"][
            "exact_zero_bits"
        ],
        "hidden_init_R2_no_one_state": not hidden_init["one_state_search_full_Q0"]["R2"][
            "exact_zero_bits"
        ],
        "hidden_init_R2_two_state_valid": hidden_init["identity_replacement_validity"][
            "R2"
        ]["valid"],
        "fixed_initial_E_response_equal": all(
            row["equal"] for row in fixed_report["E_response_profiles"].values()
        ),
        "fixed_initial_costs_equal": all(
            row["equal_bits"] and row["equal_states"]
            for row in fixed_report["arbitrary_costs"].values()
        ),
        "varying_initial_profiles_differ": not varying_report["profiles"]["equal"],
        "varying_initial_costs_differ": (
            varying_report["costs"]["stationary"]["R1"]["bits"]
            != varying_report["costs"]["stationary"]["R2"]["bits"]
        ),
        "horizon_T2_response_equal": horizon_report["E_response_profiles"]["T2"][
            "equal"
        ],
        "horizon_T3_response_differs": not horizon_report["E_response_profiles"]["T3"][
            "equal"
        ],
        "horizon_T2_layered_costs_equal": horizon_report["arbitrary_costs"]["T2"][
            "equal_bits"
        ],
        "horizon_stationary_costs_differ": not horizon_report["arbitrary_costs"][
            "stationary"
        ]["equal_bits"],
        "distributional_equal_all_lengths": all(
            row["distributions_equal"] for row in dist_report["distributions"].values()
        ),
        "distributional_pointwise_differs": not dist_report[
            "pointwise_response_equal"
        ],
        "distributional_costs_differ": (
            dist_report["exact_stationary_arbitrary_cost"]["R1"]["bits"]
            != dist_report["exact_stationary_arbitrary_cost"]["R2"]["bits"]
        ),
        "exhaustive_collapse_no_violations": scan["total_collapse_violations"] == 0,
        "exhaustive_full_env_quotient_no_violations": scan["environments"][
            "E_full"
        ]["quotient_violation_count"]
        == 0,
        "exhaustive_quotient_witness_found": scan["environments"][
            "E_empty_fixed0"
        ]["quotient_violation_count"]
        > 0,
    }
    # Stable hash of all content before adding the digest field itself.
    payload = json.dumps(results, sort_keys=True)
    results["results_content_sha256"] = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return results


def main() -> None:
    out_path = Path(__file__).resolve().parent / "results.json"
    results = run_checks()
    out_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out_path}")
    print(json.dumps(results["summary_checks"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
