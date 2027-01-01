"""Build exact data for Round-2 Program A, task A1 (extinction obstruction)."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import extinction_theory as et  # noqa: E402
from extinction_model import SymmetricModel  # noqa: E402


THEOREM = {
    "name": "finite_extinction_obstruction",
    "statement": (
        "Let S be a finite state space and A a finite enabled-event family. "
        "At each non-absorbing state choose uniformly among the enabled events "
        "(no event enabled => absorbing). Let D subset S be a nonempty absorbing "
        "(irreversible) extinction class. Suppose: (F) S and A are finite; "
        "(I) D is absorbing; (A) from every state there is an enabled path to D; "
        "and (P) at every non-extinct state at least one progress action toward "
        "D is enabled (for Lane C, a decay action), with uniform selection "
        "giving each enabled action probability at least 1/M, where M bounds "
        "the enabled-event count. Then from every initial state the chain is "
        "absorbed in D almost surely, with exact block bound "
        "P_s(T > k D) <= (1 - M^{-D})^k and E_s[T] <= D M^D, where D is the "
        "maximum enabled path length to D (in Lane C D = max rank = n + L m). "
        "If at every non-extinct state the enabled progress actions are a "
        "fraction at least q of the enabled actions, the sharper bound "
        "P_s(T > k D) <= (1 - q^D)^k and E_s[T] <= D / q^D holds."
    ),
    "hypotheses": [
        "F: finite state space and finite action alphabet",
        "I: extinction class D is absorbing / irreversible (once entered, stays in D)",
        "A: D is accessible from every state by an enabled finite path",
        "P: at every non-extinct state a progress/decay action is enabled; under uniform selection every enabled action has probability >= 1/M (time-homogeneous finite selection)",
    ],
    "conclusions": [
        "P_s(T < infinity) = 1 for every initial state s",
        "P_s(T > k L) <= (1 - M^{-L})^k with L = max enabled distance to D",
        "E_s[T] <= L M^L (finite expected absorption time)",
        "sharpened: P_s(T > k D) <= (1 - q^D)^k and E_s[T] <= D/q^D when progress fraction >= q",
    ],
    "proof_sketch": [
        "1. Finiteness gives L = max_s dist_enabled(s, D) <= |S|-1 and M = max_s |Enabled(s)| < infinity.",
        "2. If a state s is not in D, follow a shortest enabled path of length l <= L to D. Uniform selection assigns each step probability >= 1/M, so P_s(T <= L) >= M^{-L}.",
        "3. By the Markov property at times kL, P_s(T > (k+1)L) <= (1 - M^{-L}) P_s(T > kL), hence P_s(T > kL) <= (1 - M^{-L})^k -> 0. Thus P_s(T < infinity)=1.",
        "4. E_s[T] = sum_{t>=0} P_s(T>t) <= L sum_{k>=0} (1-M^{-L})^k = L M^L.",
        "5. Rank refinement in the Lane-C symmetric model: R = #active nodes + sum edge lifetimes. R=0 iff all-inactive/all-zero, which is the unique absorbing state. Every enabled decay event lowers R by exactly 1; every enabled constructive event raises R by at least 1. Every non-extinct state has an enabled decay event. The canonical all-decay word has length R(s) and reaches zero. Hence dist(s,extinction)=R(s), L=D=n+L m, and q=min d(s)/e(s) gives P(T<=D) >= q^D. Blocks give P(T>kD) <= (1-q^D)^k and E[T] <= D/q^D.",
    ],
}


def summarize_analysis(name: str, a: Dict[str, Any]) -> Dict[str, Any]:
    ep = a["exact_parameters"]
    bo = a["bounds"]
    return {
        "name": name,
        "model": a["model"],
        "D_rank_max": ep["D_rank_max"],
        "M_max_enabled": ep["M_max_enabled"],
        "q_min_decay_fraction": ep["min_decay_fraction_q"],
        "rank_distribution": a["exhaustive"]["rank_distribution"],
        "enabled_count_distribution": a["exhaustive"]["enabled_count_distribution"],
        "max_shortest_distance_to_zero": a["exhaustive"]["max_shortest_distance_to_zero"],
        "rank_equals_shortest_distance": a["exhaustive"]["rank_equals_shortest_distance"],
        "p_general": bo["general_accessibility_rank_path"]["p_block"],
        "expected_time_general_upper": bo["general_accessibility_rank_path"]["expected_time_upper"],
        "p_decay_sharpened": bo["decay_fraction_sharpened"]["p_block"],
        "expected_time_sharpened_upper": bo["decay_fraction_sharpened"]["expected_time_upper"],
        "improvement_ratio": bo["improvement_ratio_general_over_sharpened"],
        "initial_enabled_count": a["initial_state"]["enabled_count"],
        "initial_enabled_actions": a["initial_state"]["enabled_actions"],
        "initial_enabled_decay_count": a["initial_state"]["enabled_decay_count"],
        "immediate_extinction_probability": a["initial_state"]["immediate_extinction_probability"],
        "survival_at_D": a["exact_survival_summary"]["survival_at_D"],
        "absorbed_by_D": a["exact_survival_summary"]["absorbed_by_D"],
        "survival_at_2D": a["exact_survival_summary"]["survival_at_2D"],
        "absorbed_by_2D": a["exact_survival_summary"]["absorbed_by_2D"],
        "all_checks_pass": all(a["checks"].values()),
        "checks": a["checks"],
        "round1_c_cross_check": a.get("round1_c_cross_check"),
    }


def build() -> Dict[str, Any]:
    world_specs = [
        ("K4", 4, "complete", 2),
        ("ring_C4", 4, "ring", 2),
        ("tree_P4", 4, "path", 2),
    ]
    worlds: Dict[str, Any] = {}
    for name, n, kind, L in world_specs:
        model = SymmetricModel(n, kind, L)
        worlds[name] = et.analyze_model(model, cross_check=True)

    # Cross-check against frozen Round-1 K3 finite-horizon numbers.
    k3_cross = et.verify_k3_round1_finite_horizon()

    # Counterexamples delimiting each hypothesis.
    no_decay = {}
    for name, n, kind, L in world_specs:
        no_decay[name] = et.no_decay_counterexample(SymmetricModel(n, kind, L))
    adversarial = {}
    for name, n, kind, L in world_specs:
        adversarial[name] = et.adversarial_scheduler_cycle(SymmetricModel(n, kind, L))
    infinite = et.infinite_state_counterexample(max_k=12)
    nonabsorbing = et.nonabsorbing_extinction_counterexample()

    all_model_checks = {
        f"{name}:{key}": bool(value)
        for name, a in worlds.items()
        for key, value in a["checks"].items()
    }
    all_cross_checks = all(
        a["round1_c_cross_check"]["all_transitions_match"] for a in worlds.values()
    )
    summary = {
        "schema": "round2_a1_extinction_obstruction_results_v1",
        "task": "Round-2 Program A1: finite extinction obstruction for the symmetric model under uniform enabled-event selection",
        "status": "pass" if (all(all_model_checks.values()) and all_cross_checks and k3_cross["matches_frozen_round1_values"]) else "fail",
        "all_model_checks_pass": all(all_model_checks.values()),
        "model_check_count": len(all_model_checks),
        "all_round1_c_transition_checks_match": all_cross_checks,
        "round1_K3_finite_horizon_matches": k3_cross["matches_frozen_round1_values"],
        "worlds": {name: summarize_analysis(name, a) for name, a in worlds.items()},
        "K3_round1_cross_check": {
            "matches_frozen_round1_values": k3_cross["matches_frozen_round1_values"],
            "rows": k3_cross["recomputed_rows"],
        },
        "counterexamples": {
            "no_decay_accessibility_failure": {
                name: {
                    "finite_state_space": v["finite_state_space"],
                    "reachable_from_seed": v["reachable_from_seed"],
                    "zero_reachable_from_seed": v["zero_reachable_from_seed"],
                    "nonextinct_absorbing_state_count": v["nonextinct_absorbing_state_count"],
                    "conclusion": v["conclusion"],
                }
                for name, v in no_decay.items()
            },
            "adversarial_scheduler_cycle": {
                name: {
                    "start_state": v["start_state"],
                    "word": v["word"],
                    "all_events_enabled": v["all_events_enabled"],
                    "two_step_cycle_returns_to_start": v["two_step_cycle_returns_to_start"],
                    "ever_extinct": v["ever_extinct"],
                    "exact_uniform_probability_of_one_period": v["exact_uniform_probability_of_one_period"],
                    "conclusion": v["conclusion"],
                }
                for name, v in adversarial.items()
            },
            "infinite_state": {
                "hypothesis_failed": infinite["hypothesis_failed"],
                "extinction_accessible_from_every_state": infinite["extinction_accessible_from_every_state"],
                "finite_prefix_product_at_max_k": infinite["finite_prefix_product_at_max_k"],
                "finite_weierstrass_lower_bound_at_max_k": infinite["finite_weierstrass_lower_bound_at_max_k"],
                "analytic_lower_bound_at_infinity": infinite["analytic_lower_bound_at_infinity"],
                "conclusion": infinite["conclusion"],
            },
            "nonabsorbing_extinction": nonabsorbing,
        },
        "exact_bound_summary": {
            "general_theorem": "P_s(T > kL) <= (1-M^-L)^k; E_s[T] <= L M^L",
            "rank_refinement": "P_s(T > kD) <= (1-q^D)^k; E_s[T] <= D/q^D",
            "K4": {
                "D": 16,
                "M": 16,
                "q": "1/4",
                "p_general": "2^-64 = 1/18446744073709551616",
                "E_general_upper": 295147905179352825856,
                "p_decay": "2^-32 = 1/4294967296",
                "E_decay_upper": 68719476736,
            },
            "ring_C4": {
                "D": 12,
                "M": 12,
                "q": "1/3",
                "p_general": "12^-12 = 1/8916100448256",
                "E_general_upper": 106993205379072,
                "p_decay": "3^-12 = 1/531441",
                "E_decay_upper": 6377292,
            },
            "tree_P4": {
                "D": 10,
                "M": 10,
                "q": "1/3",
                "p_general": "10^-10 = 1/10000000000",
                "E_general_upper": 100000000000,
                "p_decay": "3^-10 = 1/59049",
                "E_decay_upper": 590490,
            },
        },
        "scope": (
            "Exact finite-model results and a finite-state Markov obstruction. "
            "No asymptotic scaling, infinite-system, physical, quantum, or "
            "gravity claim is made; exact expected extinction times and "
            "quasi-stationary distributions remain follow-up tasks."
        ),
    }

    raw: Dict[str, Any] = {
        "schema": "round2_a1_extinction_obstruction_raw_v1",
        "orientation": {
            "governing_document": "DIRECTION.md",
            "task": "Round-2 Program A1",
            "files_read": [
                "AGENTS.md",
                "DIRECTION.md",
                "AUTONOMOUS_ORGANIZATION_AGENDA.md",
                "manuscript_necessary_fabric.md",
                "notes/spontaneous_organization/round2/orientation.md",
                "notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md",
                "experiments/spontaneous_organization/lanes/c_self_maintenance/*",
                "notes/autonomous_organization/dialectic/stage1/*",
            ],
        },
        "theorem": THEOREM,
        "concrete_worlds": worlds,
        "cross_checks": {"round1_K3_finite_horizon": k3_cross},
        "counterexamples": {
            "no_decay_accessibility_failure": no_decay,
            "adversarial_scheduler_cycle": adversarial,
            "infinite_state_counterexample": infinite,
            "nonabsorbing_extinction_counterexample": nonabsorbing,
        },
        "summary": summary,
    }
    return raw


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    raw = build()
    (DATA / "raw.json").write_text(json.dumps(raw, indent=1, sort_keys=True) + "\n")
    (DATA / "results.json").write_text(
        json.dumps(raw["summary"], indent=1, sort_keys=True) + "\n"
    )
    print("wrote", DATA / "raw.json", "and", DATA / "results.json")
    print("status", raw["summary"]["status"])
    for name, w in raw["summary"]["worlds"].items():
        print(
            name,
            "D", w["D_rank_max"],
            "M", w["M_max_enabled"],
            "q", w["q_min_decay_fraction"]["numerator"], "/", w["q_min_decay_fraction"]["denominator"],
            "all_checks", w["all_checks_pass"],
            "cross_check", w["round1_c_cross_check"]["all_transitions_match"],
        )


if __name__ == "__main__":
    main()
