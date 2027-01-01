"""Generate exact results for the Round 3 H4 Transformation Semigroup Foundation.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 run_tsf.py
Writes data/tsf_exact_results.json.  Exact integer/rational-free combinatorics.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import tsf_core as T
from tsf_worlds import build_worlds


def jdefault(o):
    if isinstance(o, tuple):
        return list(o)
    if isinstance(o, frozenset):
        return sorted(o)
    if isinstance(o, dict):
        return {str(k): jdefault(v) for k, v in o.items()}
    if isinstance(o, (set,)):
        return sorted(jdefault(x) for x in o)
    raise TypeError(f"not JSON serialisable: {type(o)}")


def orbit_bounds(elements, n):
    """Max preperiod/period over state orbits of every monoid element."""
    max_pre = 0
    max_per = 0
    for f in elements:
        for x in range(n):
            seen = {}
            cur = x
            while cur != -1 and cur not in seen:
                seen[cur] = len(seen)
                cur = f[cur]
            mu = seen[cur] if cur != -1 else len(seen)
            per = len(seen) - mu if cur != -1 else 1
            max_pre = max(max_pre, mu)
            max_per = max(max_per, per)
    return {"max_preperiod": max_pre, "max_period": max_per}


def collapse_and_image_info(elements, S):
    S = tuple(sorted(S))
    cols = T.collapse_elements(elements, S)
    defined_on_S = [f for f in elements if all(f[x] != -1 for x in S)]
    min_img = min((len({f[x] for x in S}) for f in defined_on_S), default=None)
    return {
        "S": list(S),
        "num_elements_defined_on_S": len(defined_on_S),
        "collapse_elements_count": len(cols),
        "min_image_size_on_S": min_img,
        "collapse_rank1_domain_sizes": sorted(
            {len(T.dom(f)) for f in cols}
        ),
    }


def world_entry(key, w):
    n = w["n"]
    fmap = w["fmap"]
    M = T.generated_monoid(n, fmap)
    sm = T.monoid_summary(list(M.keys()))
    entry = {
        "name": key,
        "description": w.get("description", ""),
        "n_states": n,
        "alphabet": list(fmap.keys()),
        "initial": w["initial"],
        "obs": list(w["obs"]) if "obs" in w else None,
        "monoid": {
            k: v for k, v in sm.items()
            if k not in ("elements", "green_partitions", "idempotent_indices")
        },
        "shortest_word_lengths": dict(sorted(Counter(len(wd) for wd in M.values()).items())),
        "state_distances_from_initial": {
            str(s): d for s, d in sorted(
                T.reachable_states(fmap, n, [w["initial"]]).items()
            )
        },
        "orbit_bounds": orbit_bounds(sm["elements"], n),
    }
    if sm["num_elements"] <= 60:
        entry["elements_ordered"] = [list(f) for f in sm["elements"]]
        entry["green_partitions"] = {
            k: [list(b) for b in v] for k, v in sm["green_partitions"].items()
        }
        entry["idempotent_indices"] = sm["idempotent_indices"]
    # total synchronisation: a word defined on all states and constant
    const_els = [f for f in sm["elements"]
                 if len(T.dom(f)) == n and T.rank(f) == 1]
    entry["synchronizing_total"] = bool(const_els)
    entry["num_total_constant_elements"] = len(const_els)
    entry["rank1_domain_size_distribution"] = dict(sorted(
        Counter(len(T.dom(f)) for f in sm["elements"] if T.rank(f) == 1).items()
    ))
    if "role_support" in w:
        entry["role_chain"] = T.longest_role_chain(
            fmap, n, w["initial"], w["role_support"]
        )
        entry["role_support"] = [sorted(sorted(rs)) for rs in w["role_support"]]
    if "accept" in w:
        entry["behavior_classes"] = [list(c) for c in
                                     T.behavior_classes(n, fmap, w["obs"])]
        entry["minimal_dfa"] = T.minimal_dfa(n, fmap, w["initial"], w["accept"])
    return entry, M, sm


def repair_obs_map(w):
    """Observation maps for the org repair-observer ladder."""
    n = w["n"]
    bits = w["bits"]

    def tup(s):
        return tuple(bits(s))

    return {
        "no_observation": tuple(0 for _ in range(n)),
        "b0_only": tuple(bits(s)[0] for s in range(n)),
        "b0_b1": tuple((bits(s)[0], bits(s)[1]) for s in range(n)),
        "b0_b2": tuple((bits(s)[0], bits(s)[2]) for s in range(n)),
        "b1_b2": tuple((bits(s)[1], bits(s)[2]) for s in range(n)),
        "full_state": tuple(range(n)),
    }


def main():
    here = Path(__file__).resolve().parent
    worlds = build_worlds()
    results = {
        "foundation": "Transformation Semigroup Foundation (TSF), Round 3 H4",
        "convention": (
            "partial transformations on finite X; postfix composition "
            "(x.(fg) = (x.f).g); -1 = undefined/disabled; empty word = identity"
        ),
        "worlds": {},
    }
    monoids = {}
    for key, w in worlds.items():
        entry, M, sm = world_entry(key, w)
        results["worlds"][key] = entry
        monoids[key] = (M, sm)

    # ------------------------------------------------------------------
    # T_3 calibration: exact Green egg-box and ambient characterisations
    # ------------------------------------------------------------------
    e, sm = results["worlds"]["full_T3"], monoids["full_T3"][1]
    t3 = {
        "num_elements": sm["num_elements"],
        "rank_spectrum": sm["rank_spectrum"],
        "rank_class_sizes_J": sorted(len(b) for b in sm["green_partitions"]["J"]),
        "num_R_classes": sm["num_R_classes"],
        "num_L_classes": sm["num_L_classes"],
        "num_J_classes": sm["num_J_classes"],
        "num_H_classes": sm["num_H_classes"],
        "R_class_sizes": sm["R_class_sizes"],
        "L_class_sizes": sm["L_class_sizes"],
        "J_class_sizes": sm["J_class_sizes"],
        "H_class_sizes": sm["H_class_sizes"],
        "num_idempotents": sm["num_idempotents"],
        "maximal_subgroup_orders": sm["maximal_subgroup_orders"],
        "maximal_subgroup_order_distribution": dict(sorted(Counter(
            sm["maximal_subgroup_orders"]).items())),
        "is_aperiodic": sm["is_aperiodic_by_subgroups"],
        "is_group": sm["is_group"],
        "is_regular": sm["is_regular"],
        "min_rank": sm["min_rank"],
        "num_min_rank_constants": sm["num_min_rank"],
        "synchronizing_total": e["synchronizing_total"],
        "R_matches_kernel_partition": sm["R_matches_kernel_partition"],
        "L_matches_image_partition": sm["L_matches_image_partition"],
        "J_matches_rank_partition": sm["J_matches_rank_partition"],
        "R_ambient_char_holds": sm["R_ambient_char_holds"],
        "L_ambient_char_holds": sm["L_ambient_char_holds"],
        "J_ambient_char_holds": sm["J_ambient_char_holds"],
        "synchronizing_with_nontrivial_maximal_subgroups": bool(
            e["synchronizing_total"] and not sm["is_aperiodic_by_subgroups"]),
    }
    results["T3_calibration"] = t3
    # hard-calibration guards
    assert t3["num_elements"] == 27
    assert t3["rank_spectrum"] == {1: 3, 2: 18, 3: 6}
    assert t3["num_R_classes"] == 5
    assert t3["num_L_classes"] == 7
    assert t3["num_J_classes"] == 3
    assert t3["num_idempotents"] == 10
    assert t3["maximal_subgroup_order_distribution"] == {1: 3, 2: 6, 6: 1}
    assert t3["R_matches_kernel_partition"] is True
    assert t3["L_matches_image_partition"] is True
    assert t3["J_matches_rank_partition"] is True

    # ------------------------------------------------------------------
    # 2x2 synchronisation x aperiodicity table over calibration worlds
    # ------------------------------------------------------------------
    table = {}
    for key in ["sing", "crystal", "osc", "noise", "c3", "c3_red", "inc", "full_T3"]:
        e = results["worlds"][key]["monoid"]
        table[key] = {
            "synchronizing_total": results["worlds"][key]["synchronizing_total"],
            "aperiodic": e["is_aperiodic_by_subgroups"],
            "is_group": e["is_group"],
            "is_regular": e["is_regular"],
            "num_elements": e["num_elements"],
            "rank_spectrum": e["rank_spectrum"],
            "maximal_subgroup_orders": e["maximal_subgroup_orders"],
        }
    groups = {}
    for key, v in table.items():
        g = f"sync={v['synchronizing_total']},aperiodic={v['aperiodic']}"
        groups.setdefault(g, []).append(key)
    results["sync_aperiodic_table"] = {"worlds": table, "grouped": groups}
    assert set(groups) == {
        "sync=True,aperiodic=True", "sync=True,aperiodic=False",
        "sync=False,aperiodic=False", "sync=False,aperiodic=True",
    }

    # ------------------------------------------------------------------
    # Organizational worlds: rank-1 ambiguity, traps, repair, chains
    # ------------------------------------------------------------------
    org3 = worlds["org3"]
    org3s = worlds["org3_safe"]
    org4 = worlds["org4"]
    M3, sm3 = monoids["org3"]
    M3s, sm3s = monoids["org3_safe"]
    M4, sm4 = monoids["org4"]
    V = (6, 7)   # sites 0 and 1 active

    rank1_info = {}
    for key in ["org3", "org3_safe", "noise", "crystal", "full_T3", "inc", "osc", "c3"]:
        e = results["worlds"][key]
        rank1_info[key] = {
            "num_rank1_elements": e["monoid"]["rank_spectrum"].get(1, 0),
            "rank1_domain_size_distribution": e["rank1_domain_size_distribution"],
        }
    # the shortest growth word and its element
    grow_word = ("grow1", "grow2")
    grow_el = T.word_element(org3["fmap"], 8, grow_word)
    rank1_info["org3_growth_witness"] = {
        "word": list(grow_word),
        "element": list(grow_el),
        "rank": T.rank(grow_el),
        "domain": list(T.dom(grow_el)),
        "image": list(T.im(grow_el)),
        "maps_initial_4_to_7": grow_el[4] == 7,
        "is_partial_injective": T.is_partial_injective(grow_el),
        "is_total": len(T.dom(grow_el)) == 8,
    }
    # collapse checks on role and seed sets
    collapse_info = {
        "org3_V_110_111": collapse_and_image_info(list(M3.keys()), V),
        "org3_seed1_states": collapse_and_image_info(list(M3.keys()), (4, 5, 6, 7)),
        "org3_safe_V_110_111": collapse_and_image_info(list(M3s.keys()), V),
        "noise_all_states": collapse_and_image_info(list(monoids["noise"][0].keys()), (0, 1, 2)),
        "crystal_all_states": collapse_and_image_info(
            list(monoids["crystal"][0].keys()), (0, 1)),
    }

    # traps and seed protection
    Z = [s for s in range(8) if org3["bits"](s)[0] == 0]
    b0_one = [s for s in range(8) if org3["bits"](s)[0] == 1]
    trap_info = {
        "org3_Z_b0_zero": {
            "states": Z,
            "forward_closed": T.forward_closed(org3["fmap"], Z),
            "closure_under_all_events": sorted(T.forward_closure(org3["fmap"], Z)),
            "reachable_from_initial_4": all(s in T.reachable_states(
                org3["fmap"], 8, [4]) for s in Z),
            "shortest_word_to_erase0_outcome": ["erase0"],
            "erase0_from_initial": T.apply_word(org3["fmap"], 4, ("erase0",)),
            "seed1_forward_closed": T.forward_closed(org3["fmap"], b0_one),
            "seed1_reachable_from_4": sorted(T.reachable_states(
                org3["fmap"], 8, [4]).keys()),
        },
        "org3_safe_Z_b0_zero": {
            "states": Z,
            "forward_closed": T.forward_closed(org3s["fmap"], Z),
            "closure_under_all_events": sorted(T.forward_closure(org3s["fmap"], Z)),
            "seed1_forward_closed": T.forward_closed(org3s["fmap"], b0_one),
            "reachable_from_initial_4": sorted(T.reachable_states(
                org3s["fmap"], 8, [4]).keys()),
            "Z_reachable_from_4": bool(set(T.reachable_states(
                org3s["fmap"], 8, [4]).keys()) & set(Z)),
        },
        "org4_seed1_forward_closed": T.forward_closed(
            org4["fmap"], [s for s in range(16) if org4["bits"](s)[0] == 1]),
        "org4_shortest_chain_distances": {
            str(s): T.reachable_states(org4["fmap"], 16, [8]).get(s)
            for s in (8, 12, 14, 15)
        },
    }

    # repair ladder
    obs_maps = repair_obs_map(org3)
    rep_two = T.repair_analysis(
        list(M3.keys()), M3, org3["fmap"], 8, V,
        [("decay1",), ("decay2",)], obs_maps)
    rep_single = T.repair_analysis(
        list(M3.keys()), M3, org3["fmap"], 8, V,
        [("decay1",)], obs_maps)
    # role predicate = seed site 0 active, damage decay1
    rep_seed = T.repair_analysis(
        list(M3.keys()), M3, org3["fmap"], 8, (4, 5, 6, 7),
        [("decay1",)], obs_maps)
    repair_info = {
        "setup": {
            "V": list(V),
            "V_meaning": "states 110,111: sites 0 and 1 active",
        },
        "two_mode_damage_decay1_decay2": rep_two,
        "single_damage_decay1": rep_single,
        "seed_role_damage_decay1": rep_seed,
        "expected_ladder": {
            "two_mode_uniform": rep_two["uniform_exists"],
            "two_mode_per_state": rep_two["per_state_exists"],
            "two_mode_obs": {o["observation"]: o["possible"]
                             for o in rep_two["observation_feedback"]},
            "single_uniform": rep_single["uniform_exists"],
            "seed_uniform": rep_seed["uniform_exists"],
        },
    }
    assert rep_two["uniform_exists"] is False
    assert rep_two["per_state_exists"] is True
    obs_status = {o["observation"]: o["possible"] for o in rep_two["observation_feedback"]}
    assert obs_status["no_observation"] is False
    assert obs_status["b0_only"] is False
    assert obs_status["b0_b1"] is True
    assert obs_status["b0_b2"] is False
    assert obs_status["b1_b2"] is True
    assert obs_status["full_state"] is True
    assert rep_single["uniform_exists"] is True
    assert rep_seed["uniform_exists"] is True

    # event-graph cycle in an aperiodic monoid
    cyc = T.event_cycle(org3["fmap"])
    cycle_info = {
        "org3_event_cycle": cyc,
        "org3_aperiodic": sm3["is_aperiodic_by_subgroups"],
        "org3_element_periods": sm3["element_periods"],
        "c3_event_cycle": T.event_cycle(worlds["c3"]["fmap"]),
        "c3_element_periods": monoids["c3"][1]["element_periods"],
        "interpretation": (
            "event-graph 2-cycle exists in aperiodic org3 (all maximal "
            "subgroups trivial); aperiodicity concerns repeated words, not edges"
        ),
    }
    assert cyc is not None and sm3["is_aperiodic_by_subgroups"] is True

    # frame extension embedding check org3 -> org4
    emb = {s: 2 * s for s in range(8)}
    extend_ok = True
    for a, f3 in org3["fmap"].items():
        f4 = org4["fmap"][a]
        for s in range(8):
            y3 = f3[s]
            y4 = f4[emb[s]]
            if y3 == -1:
                if y4 != -1:
                    extend_ok = False
            else:
                if y4 != emb[y3]:
                    extend_ok = False
    grow3_4 = org4["fmap"]["grow3"]
    extension_info = {
        "embedding": "s -> 2*s (appending inactive site 3)",
        "old_events_restrict_correctly": extend_ok,
        "grow3_enabled_at_1110_state_14": grow3_4[14] == 15,
        "grow3_output": grow3_4[14],
        "org3_monoid_size": sm3["num_elements"],
        "org4_monoid_size": sm4["num_elements"],
        "org3_max_role_chain": results["worlds"]["org3"]["role_chain"]["length_edges"],
        "org4_max_role_chain": results["worlds"]["org4"]["role_chain"]["length_edges"],
        "org3_chain": results["worlds"]["org3"]["role_chain"],
        "org4_chain": results["worlds"]["org4"]["role_chain"],
        "org3_safe_chain": results["worlds"]["org3_safe"]["role_chain"],
    }
    # logical guards
    assert org3["bits"](4) == (1, 0, 0)
    assert org4["bits"](8) == (1, 0, 0, 0)
    assert results["worlds"]["org3"]["role_chain"]["length_edges"] == 2
    assert results["worlds"]["org4"]["role_chain"]["length_edges"] == 3
    assert results["worlds"]["org3"]["role_chain"]["chain"] == [4, 6, 7]
    assert results["worlds"]["org4"]["role_chain"]["chain"] == [8, 12, 14, 15]
    assert sm3["all_partial_injective"] is True
    assert sm3s["all_partial_injective"] is True
    assert sm4["all_partial_injective"] is True

    results["org_study"] = {
        "rank1_ambiguity": rank1_info,
        "collapse_vs_traps": {
            "collapse_checks": collapse_info,
            "traps": trap_info,
        },
        "repair_ladder": repair_info,
        "event_cycle_vs_aperiodicity": cycle_info,
        "frame_extension": extension_info,
        "monoid_sizes": {
            "org3": sm3["num_elements"], "org3_safe": sm3s["num_elements"],
            "org4": sm4["num_elements"],
        },
        "org3_green": {
            "num_R": sm3["num_R_classes"], "num_L": sm3["num_L_classes"],
            "num_J": sm3["num_J_classes"], "num_H": sm3["num_H_classes"],
            "J_class_sizes": sm3["J_class_sizes"],
            "R_class_sizes": sm3["R_class_sizes"],
            "L_class_sizes": sm3["L_class_sizes"],
            "num_idempotents": sm3["num_idempotents"],
            "maximal_subgroup_orders": sm3["maximal_subgroup_orders"],
            "J_matches_rank_partition": sm3["J_matches_rank_partition"],
            "L_matches_image_partition": sm3["L_matches_image_partition"],
            "R_matches_kernel_partition": sm3["R_matches_kernel_partition"],
            "J_ambient_char_holds": sm3["J_ambient_char_holds"],
            "R_ambient_char_holds": sm3["R_ambient_char_holds"],
            "L_ambient_char_holds": sm3["L_ambient_char_holds"],
        },
        "fixed_law_boundary": {
            "statement": (
                "for every finite world, every element has an ultimately "
                "periodic action on every state and an idempotent power; "
                "cumulative role chains are finite (<= |P| for role poset P)"
            ),
            "orbit_bounds_by_world": {
                k: results["worlds"][k]["orbit_bounds"]
                for k in ["org3", "org4", "c3", "osc", "full_T3", "noise"]
            },
            "element_periods_by_world": {
                k: results["worlds"][k]["monoid"]["element_periods"]
                for k in ["org3", "org4", "c3", "osc", "full_T3", "noise"]
            },
        },
    }

    # ------------------------------------------------------------------
    # Geometry / representation / observer layer
    # ------------------------------------------------------------------
    M_c3, sm_c3 = monoids["c3"]
    M_c3r, sm_c3r = monoids["c3_red"]
    r2_el = T.word_element(worlds["c3"]["fmap"], 3, ("r", "r"))
    geom = {
        "c3_vs_c3_redundant": {
            "same_transformation_set": set(M_c3.keys()) == set(M_c3r.keys()),
            "monoid_size": len(M_c3),
            "shortest_word_c3_for_r2": list(M_c3[r2_el]),
            "shortest_word_c3_red_for_r2": list(M_c3r[r2_el]),
            "state_distance_0_to_2_c3": T.reachable_states(
                worlds["c3"]["fmap"], 3, [0])[2],
            "state_distance_0_to_2_c3_red": T.reachable_states(
                worlds["c3_red"]["fmap"], 3, [0])[2],
            "green_summary_equal": (
                sm_c3["num_R_classes"] == sm_c3r["num_R_classes"]
                and sm_c3["num_L_classes"] == sm_c3r["num_L_classes"]
                and sm_c3["num_J_classes"] == sm_c3r["num_J_classes"]
                and sm_c3["maximal_subgroup_orders"] == sm_c3r["maximal_subgroup_orders"]
            ),
        },
        "obs_direct_vs_hidden": {
            "behavior_classes_direct": results["worlds"]["obs_direct"]["behavior_classes"],
            "behavior_classes_hidden": results["worlds"]["obs_hidden"]["behavior_classes"],
            "minimal_dfa_direct": results["worlds"]["obs_direct"]["minimal_dfa"],
            "minimal_dfa_hidden": results["worlds"]["obs_hidden"]["minimal_dfa"],
            "syntactic_monoid_equal": (
                results["worlds"]["obs_direct"]["minimal_dfa"]["monoid_size"]
                == results["worlds"]["obs_hidden"]["minimal_dfa"]["monoid_size"]
                and results["worlds"]["obs_direct"]["minimal_dfa"]["transitions"]
                == results["worlds"]["obs_hidden"]["minimal_dfa"]["transitions"]
            ),
            "realized_monoid_size_direct": monoids["obs_direct"][1]["num_elements"],
            "realized_monoid_size_hidden": monoids["obs_hidden"][1]["num_elements"],
            "realized_rank_spectrum_direct": monoids["obs_direct"][1]["rank_spectrum"],
            "realized_rank_spectrum_hidden": monoids["obs_hidden"][1]["rank_spectrum"],
            "trace_equivalence_up_to_length_6": T.trace_equivalence_bruteforce(
                2, worlds["obs_direct"]["fmap"], worlds["obs_direct"]["obs"], 0,
                3, worlds["obs_hidden"]["fmap"], worlds["obs_hidden"]["obs"], 0,
                max_len=6),
            "distance_to_accept_direct": T.reachable_states(
                worlds["obs_direct"]["fmap"], 2, [0])[1],
            "distance_to_accept_hidden": T.reachable_states(
                worlds["obs_hidden"]["fmap"], 3, [0])[2],
        },
        "hide_c2": {
            "behavior_classes": results["worlds"]["hide_c2"]["behavior_classes"],
            "minimal_dfa": results["worlds"]["hide_c2"]["minimal_dfa"],
            "realized_monoid_size": monoids["hide_c2"][1]["num_elements"],
            "realized_rank_spectrum": monoids["hide_c2"][1]["rank_spectrum"],
            "realized_maximal_subgroup_orders":
                monoids["hide_c2"][1]["maximal_subgroup_orders"],
            "realized_is_aperiodic":
                monoids["hide_c2"][1]["is_aperiodic_by_subgroups"],
            "realized_is_regular": monoids["hide_c2"][1]["is_regular"],
            "observer_syntactic_is_aperiodic":
                results["worlds"]["hide_c2"]["minimal_dfa"]["is_aperiodic"],
        },
    }
    assert geom["c3_vs_c3_redundant"]["same_transformation_set"] is True
    assert geom["c3_vs_c3_redundant"]["state_distance_0_to_2_c3"] == 2
    assert geom["c3_vs_c3_redundant"]["state_distance_0_to_2_c3_red"] == 1
    assert geom["obs_direct_vs_hidden"]["syntactic_monoid_equal"] is True
    assert geom["obs_direct_vs_hidden"]["realized_monoid_size_direct"] == 2
    assert geom["obs_direct_vs_hidden"]["realized_monoid_size_hidden"] == 3
    assert geom["hide_c2"]["observer_syntactic_is_aperiodic"] is True
    assert geom["hide_c2"]["realized_is_aperiodic"] is False
    assert geom["hide_c2"]["realized_maximal_subgroup_orders"] == [2, 2]
    results["geometry_layer"] = geom

    # ------------------------------------------------------------------
    # Counterexample index
    # ------------------------------------------------------------------
    results["counterexample_index"] = [
        {"id": "C1", "world": "sing/crystal",
         "claim_refuted": "maximal persistence (all words defined / unique fixed point) implies organization or generativity",
         "witness": "sing: |M|=1, only identity; crystal settle is idempotent constant rank 1; both persist trivially with no new roles"},
        {"id": "C2", "world": "osc/c3",
         "claim_refuted": "non-collapsing / periodic persistence implies generativity",
         "witness": "osc C2 and c3 C3 are groups (no collapse word) but every orbit is a fixed finite cycle; no strict role chain"},
        {"id": "C3", "world": "noise",
         "claim_refuted": "unrestricted reachability/control implies sustained organization",
         "witness": "noise: from any state any singleton {i} reachable in one event, yet every nonempty word is a constant total map (all distinctions destroyed)"},
        {"id": "C4", "world": "org3 vs noise",
         "claim_refuted": "rank one (or minimal rank) identifies extinction/collapse",
         "witness": "org3 grow1grow2 has rank 1 with domain {4} (growth witness 4->7); noise resets have rank 1 with domain {0,1,2} (total collapse). Rank-1 domain sizes: org3 all 1; noise all 3"},
        {"id": "C5", "world": "org3",
         "claim_refuted": "merge immunity (no collapse word) implies trap immunity / persistence",
         "witness": "org3 all elements partial injective, no collapse word on V={6,7} or {4,5,6,7}; yet erase0 sends V to closed trap Z={0,1,2,3} from which seed 0 cannot be restored"},
        {"id": "C6", "world": "org3",
         "claim_refuted": "existential per-state repair implies a uniform repair word or coarse-observation policy",
         "witness": "V={6,7}, damage {decay1,decay2}: outcomes {4,5,6}; all individually repairable, no uniform word; obs b0 only fails; obs b0,b1 succeeds (grow1 on {4,5}, identity on {6})"},
        {"id": "C7", "world": "org3",
         "claim_refuted": "an event-graph cycle is a reversible/oscillatory group component",
         "witness": "org3 has 2-cycle 4 --grow1--> 6 --decay1--> 4, yet M is aperiodic (all maximal subgroups trivial, element periods all 1)"},
        {"id": "C8", "world": "hide_c2 and obs_direct/obs_hidden",
         "claim_refuted": "syntactic/observer-recoverable invariants determine realized semigroup structure, or vice versa",
         "witness": "hide_c2: syntactic monoid of visible readout has size 2 and is aperiodic while realized M has two C2 maximal subgroups; obs_direct vs obs_hidden have identical minimal DFA/syntactic monoid and traces but realized monoid sizes 2 vs 3 and accept distance 1 vs 2"},
        {"id": "C9", "world": "c3 vs c3_red",
         "claim_refuted": "effective word distance is an invariant of the realized transformation semigroup",
         "witness": "same C3 transformation set and Green structure; d(0,2)=2 with generator {r} and 1 with {r,s=r^2}"},
        {"id": "C10", "world": "org3/org4",
         "claim_refuted": "unbounded cumulative organization in a fixed finite world",
         "witness": "max strict role chain 2 in org3 (3 sites), 3 in org4 (4 sites); orbit bounds finite; every element has idempotent power"},
        {"id": "C11", "world": "full_T3",
         "claim_refuted": "synchronizing implies group-free / aperiodic, and group-free implies non-synchronizing",
         "witness": "T3 is synchronizing (3 constant maps, min ideal rank 1) and contains maximal subgroups S2 (six) and S3; noise is synchronizing and aperiodic; inc is aperiodic and non-synchronizing"},
        {"id": "C12", "world": "org3",
         "claim_refuted": "ambient T_n kernel/image/rank characterisations of Green's relations hold in arbitrary subsemigroups",
         "witness": "org3: L matches image partition, but J has 5 classes at rank 1 and 5 at rank 2 (15 J classes overall), so J != rank layers; R has 33 classes over only 13 domains"},
        {"id": "C13", "world": "crystal",
         "claim_refuted": "a single algebraic element distinguishes a static crystal from distinction collapse",
         "witness": "settle=(0,0) is both the unique fixed role 0 (V={0} invariant) and the word that merges state 1 into 0 (rank-1 total constant); verdict depends on declared role predicate V"},
    ]

    # ------------------------------------------------------------------
    # Integrity / summary metadata
    # ------------------------------------------------------------------
    results["summary_counts"] = {
        "num_worlds": len(results["worlds"]),
        "monoid_sizes": {k: results["worlds"][k]["monoid"]["num_elements"]
                         for k in results["worlds"]},
        "org3_partial_injective": sm3["all_partial_injective"],
        "org3_aperiodic": sm3["is_aperiodic_by_subgroups"],
        "org3_J_classes": sm3["num_J_classes"],
        "org3_R_classes": sm3["num_R_classes"],
        "org3_L_classes": sm3["num_L_classes"],
        "org4_aperiodic": sm4["is_aperiodic_by_subgroups"],
        "org4_J_classes": sm4["num_J_classes"],
    }
    out = here / "data" / "tsf_exact_results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=1, sort_keys=True, default=jdefault) + "\n")
    print("wrote", out)
    print("worlds:", len(results["worlds"]))
    print("monoid sizes:", results["summary_counts"]["monoid_sizes"])
    print("org3 |M|", sm3["num_elements"], "aperiodic", sm3["is_aperiodic_by_subgroups"],
          "J/R/L", sm3["num_J_classes"], sm3["num_R_classes"], sm3["num_L_classes"])
    print("org4 |M|", sm4["num_elements"], "J", sm4["num_J_classes"])
    print("repair ladder:", repair_info["expected_ladder"])


if __name__ == "__main__":
    main()
