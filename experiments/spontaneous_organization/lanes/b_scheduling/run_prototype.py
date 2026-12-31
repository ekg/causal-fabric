"""Run the Lane B Team 1 exact scheduler-information prototype and write JSON."""
from __future__ import annotations

import hashlib
import json
from collections import deque
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import scheduler_info as si

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def shortest_goal_word_non_disrupt(
    world: Any, initial: Tuple[int, ...], goal: Any, actions: Tuple[str, ...]
) -> Dict[str, Any]:
    """Exact BFS for the shortest legal word reaching the goal."""
    if goal(initial):
        return {"min_events": 0, "witness": []}
    q = deque([initial])
    prev: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]] = {
        initial: (None, None)
    }
    dist = {initial: 0}
    while q:
        s = q.popleft()
        d = dist[s]
        for a in actions:
            nxt = si.apply_event(world, s, a)
            if nxt is None or nxt in prev:
                continue
            prev[nxt] = (s, a)
            dist[nxt] = d + 1
            if goal(nxt):
                word: List[str] = []
                cur = nxt
                while prev[cur][0] is not None:
                    p, act = prev[cur]
                    assert p is not None and act is not None
                    word.append(act)
                    cur = p
                return {
                    "min_events": d + 1,
                    "witness": list(reversed(word)),
                    "states_explored": len(prev),
                }
            q.append(nxt)
    return {"min_events": None, "witness": None, "states_explored": len(prev)}


def selection_bias_summary(
    p_ue: Fraction,
    p_uh: Fraction,
    p_us: Fraction,
    p_uc: Optional[Fraction] = None,
) -> Dict[str, Any]:
    """Exact rarity/likelihood-ratio selection-bias summary for one scenario."""
    out: Dict[str, Any] = {
        "rarity_P_UE": si.fstr(p_ue),
        "rarity_P_UH": si.fstr(p_uh),
        "rarity_P_US": si.fstr(p_us),
        "likelihood_ratio_P_UE_over_P_UH": (
            si.fstr(p_ue / p_uh) if p_uh > 0 else None
        ),
        "likelihood_ratio_P_UE_over_P_US": (
            si.fstr(p_ue / p_us) if p_us > 0 else None
        ),
        "conditioning_cost_UE_bits_approx": (
            si.log2_approx(Fraction(1, p_ue)) if p_ue > 0 else None
        ),
        "conditioning_cost_UH_bits_approx": (
            si.log2_approx(Fraction(1, p_uh)) if p_uh > 0 else None
        ),
    }
    if p_uc is not None:
        out["rarity_P_UC"] = si.fstr(p_uc)
        out["likelihood_ratio_P_UE_over_P_UC"] = (
            si.fstr(p_ue / p_uc) if p_uc > 0 else None
        )
        out["conditioning_cost_UC_bits_approx"] = (
            si.log2_approx(Fraction(1, p_uc)) if p_uc > 0 else None
        )
    return out


def canonical_walk_bytes(walk: List[Dict[str, Any]]) -> bytes:
    return json.dumps(walk, sort_keys=True, separators=(",", ":")).encode("utf-8")


def analyse_graph(graph: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    ctx = si.make_world(graph)
    world = ctx["world"]
    initial = ctx["initial"]
    goal = ctx["goal"]
    non_disrupt = ctx["non_disrupt"]
    actions = ctx["actions"]

    nd_reachable, _succ_nd = si.reachable_graph(world, initial, non_disrupt)
    min_goal = shortest_goal_word_non_disrupt(world, initial, goal, non_disrupt)

    result: Dict[str, Any] = {
        "graph": graph,
        "initial_state": list(initial),
        "site_count": world.n,
        "neighbors": [list(nb) for nb in world.neighbors],
        "event_count": len(actions),
        "non_disrupt_event_count": len(non_disrupt),
        "disrupt_event_count": len(actions) - len(non_disrupt),
        "goal_rule": (
            "scaffold>=3 and role>=2 and a simple alternating "
            "SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of length 4"
        ),
        "reachable_states_non_disrupt": len(nd_reachable),
        "shortest_goal_word_non_disrupt": min_goal,
    }

    fixed_nd: Dict[str, Any] = {}
    for length in (5, 6):
        policy = si.finite_horizon_policy_stats(
            world, initial, goal, length, non_disrupt
        )
        trace = si.trace_analysis(world, initial, goal, length, non_disrupt)
        word_tv = si.policy_tv_analysis(
            world, initial, length, non_disrupt, policy["total_legal_words"]
        )
        theorem = si.scenario_rarity_theorem(
            world,
            initial,
            goal,
            non_disrupt,
            length,
            f"{graph}_non_disrupt_fixed_length_{length}",
        )
        fixed_nd[str(length)] = {
            "policy_stats": policy,
            "word_level_policy_tv": word_tv,
            "selection_bias": selection_bias_summary(
                Fraction(policy["P_UE_final"]),
                Fraction(policy["P_UH_final"]),
                Fraction(policy["P_US_final"]),
                Fraction(trace["P_UC_goal"]),
            ),
            "trace_analysis": {
                k: v for k, v in trace.items() if k != "class_records"
            },
            "class_records": trace["class_records"],
            "theorem_sandwich": theorem,
        }
    result["fixed_length_non_disrupt"] = fixed_nd

    # Terminal disruption-free histories (all maximal finite growth histories).
    terminal = si.terminal_analysis(world, initial, goal, non_disrupt)
    # All fixed-length-6 non-disrupt words must be terminal in these worlds.
    all_len6_terminal = terminal["all_histories_same_length"] and terminal[
        "length_histogram"
    ] == {"6": terminal["terminal_history_count"]}
    all_len6_words = si.enumerate_enabled_words(world, initial, 6, non_disrupt)
    all_len6_are_terminal = all(
        len(si.enabled_actions(world, s, non_disrupt)) == 0 for _w, s in all_len6_words
    )
    terminal["fixed_length_6_equals_terminal"] = bool(
        all_len6_terminal and all_len6_are_terminal
    )
    terminal["fixed_length_5_terminal_count"] = sum(
        1
        for _w, s in si.enumerate_enabled_words(world, initial, 5, non_disrupt)
        if len(si.enabled_actions(world, s, non_disrupt)) == 0
    )
    theorem_terminal = si.theorem_sandwich(
        Fraction(terminal["P_UE_goal"]),
        terminal["goal_terminal_count"],
        terminal["min_goal_branch_product"],
    )
    terminal["theorem_sandwich"] = theorem_terminal
    terminal["selection_bias"] = selection_bias_summary(
        Fraction(terminal["P_UE_goal"]),
        Fraction(terminal["P_UH_goal"]),
        Fraction(terminal["P_US_goal"]),
    )
    result["terminal_disrupt_free"] = terminal

    # Disruption-enabled fixed-length policy comparison (n=5 and n=6).
    full_fixed: Dict[str, Any] = {}
    for length in (5, 6):
        full_policy = si.finite_horizon_policy_stats(
            world, initial, goal, length, actions
        )
        full_word_tv = si.policy_tv_analysis(
            world, initial, length, actions, full_policy["total_legal_words"]
        )
        entry: Dict[str, Any] = {
            "policy_stats": full_policy,
            "word_level_policy_tv": full_word_tv,
            "selection_bias": selection_bias_summary(
                Fraction(full_policy["P_UE_final"]),
                Fraction(full_policy["P_UH_final"]),
                Fraction(full_policy["P_US_final"]),
            ),
        }
        if length == 5:
            entry["theorem_sandwich"] = si.scenario_rarity_theorem(
                world,
                initial,
                goal,
                actions,
                length,
                f"{graph}_full_actions_fixed_length_{length}",
            )
        full_fixed[str(length)] = entry
    result["fixed_length_full_actions"] = full_fixed

    # Exact forcing-intervention game.
    result["intervention_game"] = {
        "growth_only_horizon_5": si.intervention_game(
            world, initial, goal, non_disrupt, 5
        ),
        "growth_only_horizon_6": si.intervention_game(
            world, initial, goal, non_disrupt, 6
        ),
        "full_actions_horizon_5": si.intervention_game(world, initial, goal, actions, 5),
        "full_actions_horizon_6": si.intervention_game(world, initial, goal, actions, 6),
    }

    # Adversarial fairness; move long constructed walk to a separate file.
    fairness = si.fairness_analysis(world, initial, goal, actions, non_disrupt)
    nontrivial = fairness.get("nontrivial_event_strong_fair_lasso")
    walks_payload: Dict[str, Any] = {"graph": graph}
    if nontrivial is not None:
        walk = nontrivial["walk"]
        walk_hash = hashlib.sha256(canonical_walk_bytes(walk)).hexdigest()
        walks_payload["nontrivial_event_strong_fair_walk"] = {
            "root_state": nontrivial["root_state"],
            "prefix_actions": nontrivial["prefix_actions"],
            "walk": walk,
        }
        fairness["nontrivial_event_strong_fair_lasso"] = {
            k: v for k, v in nontrivial.items() if k != "walk"
        }
        fairness["nontrivial_event_strong_fair_lasso"]["walk_sha256"] = walk_hash
        fairness["nontrivial_event_strong_fair_lasso"]["walk_first_12"] = walk[:12]
        fairness["nontrivial_event_strong_fair_lasso"]["walks_file"] = (
            "data/fairness_walks.json"
        )
    result["fairness"] = fairness
    return result, walks_payload


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    graphs: Dict[str, Any] = {}
    walks: Dict[str, Any] = {"schema": "b_scheduling_fairness_walks_v1", "graphs": {}}
    for graph in ("path", "cycle"):
        result, walks_payload = analyse_graph(graph)
        graphs[graph] = result
        walks["graphs"][graph] = walks_payload

    results = {
        "lane": "B_scheduling_team1",
        "schema": "spontaneous_organization_lane_b_scheduling_v1",
        "arithmetic": (
            "All probabilities and state/action computations use exact "
            "fractions.Fraction and integers. Any float field contains an "
            "explicitly labelled approximate log2 for display only."
        ),
        "definitions": {
            "branch_product": (
                "b(w)=prod_i |{e in A: e enabled at s_{i-1}}| for a legal word "
                "w over action set A from the initial state."
            ),
            "self_information_bits": "I(w)=log2 b(w) relative to uniform enabled events on A.",
            "P_UE": "uniform enabled events: at each state choose uniformly among all enabled events in A; P_UE(w)=1/b(w).",
            "P_US": (
                "uniform enabled sites: choose uniformly among sites with at "
                "least one enabled event in A, then uniformly among enabled "
                "events at that site."
            ),
            "P_UH": "uniform histories: each legal fixed-length word or maximal terminal word has equal weight.",
            "P_UC": "uniform causal equivalence classes: each Mazurkiewicz trace class has equal weight.",
            "trace_equivalence": (
                "Two legal words are trace equivalent iff connected by adjacent "
                "swaps of event occurrences with disjoint read/write conflict: "
                "write(a)!=write(b), write(a) not in reads(b), write(b) not in reads(a)."
            ),
            "local_stochastic": (
                "Independent Exp(1) clocks on each enabled event give embedded "
                "jump chain P_UE; independent Exp(1) clocks on each site with an "
                "enabled event (uniform enabled event type at that site) give "
                "embedded chain P_US. Holding times do not affect embedded "
                "organization probabilities. On the disruption-free path6/cycle6 "
                "worlds P_UE and P_US coincide per word; with disrupt actions at "
                "n=5 their word-level TV is 203558102093/980184240000 (path) and "
                "205204899973/980184240000 (cycle)."
            ),
            "selection_bias_conditioning_cost": (
                "For baseline P0 and organization event G, the minimum KL "
                "divergence from P0 to a distribution supported on G is "
                "log2(1/P0(G)), attained by P0(.|G). Word-level and trace-class "
                "total-variation distances among P_UH, P_UE, P_US and P_UC are "
                "reported separately."
            ),
            "intervention_cost_game": (
                "Minimum number of steps at which a controller must choose the "
                "enabled action to guarantee reaching G within a fixed horizon "
                "against an adversarial environment choosing any enabled action "
                "at non-controlled steps."
            ),
        },
        "world_family_scope": (
            "Stage-1 path6/cycle6 intact generational world; finite deterministic "
            "one-site-write local events; non-disrupt action set (nucleate/grow/"
            "role/catalyze) and full action set including disrupt. No physical, "
            "quantum or gravity claim; path/cycle are calibration worlds, not the "
            "target phenomenon."
        ),
        "graphs": graphs,
    }

    results_path = DATA / "results.json"
    walks_path = DATA / "fairness_walks.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    walks_path.write_text(json.dumps(walks, indent=2, sort_keys=True) + "\n")

    # Concise console summary for validation.
    for graph in ("path", "cycle"):
        r = graphs[graph]
        print(f"== {graph}6 ==")
        for length in ("5", "6"):
            p = r["fixed_length_non_disrupt"][length]["policy_stats"]
            t = r["fixed_length_non_disrupt"][length]["trace_analysis"]
            print(
                f"non-disrupt n={length}: words={p['total_legal_words']} "
                f"goal={p['goal_final_words']} P_UH={p['P_UH_final']} "
                f"P_UE={p['P_UE_final']} P_US={p['P_US_final']} "
                f"classes={t['trace_class_count']} goal_classes={t['goal_trace_class_count']} "
                f"varying_I={t['classes_with_varying_I']}/{t['trace_class_count']}"
            )
        term = r["terminal_disrupt_free"]
        print(
            f"terminal non-disrupt: histories={term['terminal_history_count']} "
            f"goal={term['goal_terminal_count']} P_UH={term['P_UH_goal']} "
            f"P_UE={term['P_UE_goal']} min_prod={term['min_goal_branch_product']} "
            f"c_bits≈{term['min_goal_self_information_bits_approx']:.6f}"
        )
        for length in ("5", "6"):
            p = r["fixed_length_full_actions"][length]["policy_stats"]
            print(
                f"full-action n={length}: words={p['total_legal_words']} "
                f"hit_words={p['goal_hit_words']} final_words={p['goal_final_words']} "
                f"P_UH_hit={p['P_UH_hit']} P_UE_hit={p['P_UE_hit']} P_US_hit={p['P_US_hit']}"
            )
        for key, val in r["intervention_game"].items():
            print(f"intervention {key}: min={val['min_interventions']} minus1_fails={val['min_minus_one_fails']}")
        f = r["fairness"]
        print(
            "fairness: strong SCC sizes", f["event_strong_fair_avoiding_scc_sizes"],
            "gouda SCC sizes", f["gouda_transition_fair_avoiding_scc_sizes"],
            "trivial prefix", f["trivial_all_vac_fair_lasso"]["prefix_actions"],
        )
        if f.get("nontrivial_event_strong_fair_lasso"):
            print(
                "nontrivial fair walk length",
                f["nontrivial_event_strong_fair_lasso"]["verification"]["walk_length"],
                "sha256", f["nontrivial_event_strong_fair_lasso"]["walk_sha256"],
            )
    print(f"wrote {results_path}")
    print(f"wrote {walks_path}")


if __name__ == "__main__":
    main()
