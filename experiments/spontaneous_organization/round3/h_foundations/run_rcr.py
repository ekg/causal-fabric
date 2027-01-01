"""Generate deterministic exact RCR results for the H3 foundation.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 run_rcr.py
Writes data/rcr_exact_results.json.
"""

from __future__ import annotations

import hashlib
import json
from itertools import combinations
from pathlib import Path

from rcr_core import (
    World,
    build_worlds,
    enumerate_single_token_worlds,
    simple_directed_cycles,
    structural_certificates,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "rcr_exact_results.json"


def _event_effects_on_support(world, Q, event):
    """For a hypothetical event (inputs, outputs), return trap/siphon/product effects."""
    Q = set(Q)
    inp, out = event
    consumes = bool(set(inp) & Q)
    produces = bool(set(out) & Q)
    base_trap = world.is_trap(Q)
    base_siphon = world.is_siphon(Q)
    base_product = world.product_closed(Q)
    trap_after = base_trap and (not consumes or produces)
    siphon_after = base_siphon and (not produces or consumes)
    product_after = base_product and (
        not (set(inp) <= Q) or set(out) <= Q
    )
    return {
        "event_inputs": {p: v for p, v in sorted(inp.items())},
        "event_outputs": {p: v for p, v in sorted(out.items())},
        "consumes_Q": consumes,
        "produces_into_Q": produces,
        "trap_before": base_trap,
        "trap_after": trap_after,
        "siphon_before": base_siphon,
        "siphon_after": siphon_after,
        "product_closed_before": base_product,
        "product_closed_after": product_after,
    }


def _fairness_forcing_cycles(world, target_events):
    """Exact check of target-event-avoiding simple cycles in a finite graph.

    For each target event, enumerate the simple directed cycles of the
    reachable graph that avoid that event and record whether the event is
    enabled at some/all states of each cycle.  If every such cycle enables the
    event at some state, then any infinite history avoiding it enables it
    infinitely often (so strong fairness forces it).
    """
    graph = world.reachable_graph()
    if graph["status"] != "complete":
        return None
    states = [world.dict_to_tuple(d) for d in graph["states"]]
    edges = [
        (states[ed["from"]], ed["event"], states[ed["to"]])
        for ed in graph["edges"]
    ]
    out = {}
    for target_event in target_events:
        # Restrict to states reachable from m0 without ever firing target_event.
        reach = {world.m0}
        stack = [world.m0]
        while stack:
            m = stack.pop()
            for e, m2 in world.successors(m):
                if e == target_event:
                    continue
                if m2 not in reach:
                    reach.add(m2)
                    stack.append(m2)
        sub_edges = [
            (u, e, v) for (u, e, v) in edges
            if u in reach and v in reach and e != target_event
        ]
        cycles = simple_directed_cycles(sorted(reach), sub_edges)
        recs = []
        for cyc in cycles:
            enabled_any = any(world.enabled(s, target_event) for s in cyc)
            enabled_all = all(world.enabled(s, target_event) for s in cyc)
            recs.append({
                "cycle_states": [world.tuple_to_dict(s) for s in cyc],
                "target_enabled_at_some_cycle_state": enabled_any,
                "target_enabled_at_all_cycle_states": enabled_all,
            })
        out[target_event] = {
            "target_event": target_event,
            "states_reachable_without_target": [world.tuple_to_dict(s) for s in sorted(reach)],
            "avoiding_simple_cycles": recs,
            "all_avoiding_cycles_enable_target_somewhere": all(
                rec["target_enabled_at_some_cycle_state"] for rec in recs
            ) if recs else None,
        }
    return out


def collect():
    worlds = build_worlds()
    data = {
        "foundation": "Reservoir-Closure Rewriting (RCR)",
        "round": 3,
        "program": "H3",
        "scope": (
            "Finite multiset-rewriting (place/transition) worlds; exact structural "
            "trap/siphon/P-invariant profile, exact finite reachability where "
            "bounded, and declared fairness checks. No probability/rate, metric, "
            "spatial lattice or physical lift is assumed."
        ),
    }

    world_records = {}
    for name, world in worlds.items():
        structure = structural_certificates(world)
        reach = world.reachable_graph()
        rec = {
            "description": world.description,
            "places": list(world.places),
            "events": {
                e: {
                    "inputs": world.events[e][0],
                    "outputs": world.events[e][1],
                }
                for e in world.event_names
            },
            "m0": world.m0_dict(),
            "incidence": world.incidence_json(),
            "structure": structure,
            "reachability": reach,
        }
        if reach["status"] == "complete":
            states = [world.dict_to_tuple(d) for d in reach["states"]]
            reached_empty_siphons = []
            emptied_initial_siphons = []
            for Q in structure["siphons"]:
                if any(not world.marked(Q, m) for m in states):
                    reached_empty_siphons.append(Q)
                    if world.marked(Q, world.m0):
                        emptied_initial_siphons.append(Q)
            newly_marked_traps = [
                Q for Q in structure["traps"]
                if (not world.marked(Q, world.m0)) and any(world.marked(Q, m) for m in states)
            ]
            rec["reachability_extinction"] = {
                "reachable_empty_siphons": reached_empty_siphons,
                "initially_marked_siphons_that_emptied": emptied_initial_siphons,
                "initially_unmarked_traps_that_became_marked": newly_marked_traps,
            }
        else:
            rec["reachability_extinction"] = {
                "status": "not_computed_unbounded",
            }
        world_records[name] = rec
    data["worlds"] = world_records

    # Minimality enumeration
    data["minimal_single_token_enumeration"] = enumerate_single_token_worlds()

    # Exact state-equation gap witness
    w_state = worlds["W_state_gap"]
    target = {"x": 1, "y": 1, "r": 1}
    witness = w_state.state_equation_witness(target, {"t1": 1, "t2": 1})
    reach_states = [w_state.dict_to_tuple(d) for d in w_state.reachable_graph()["states"]]
    witness["reachable_states"] = [w_state.tuple_to_dict(m) for m in reach_states]
    witness["target_reachable"] = w_state.dict_to_tuple(target) in set(reach_states)
    data["state_equation_gap"] = witness

    # Latent persistence boundary
    w_lat = worlds["W_latent"]
    lat_reach = w_lat.reachable_graph()
    lat_states = [w_lat.dict_to_tuple(d) for d in lat_reach["states"]]
    data["latent_persistence"] = {
        "m0": w_lat.m0_dict(),
        "reachable_states": [w_lat.tuple_to_dict(m) for m in lat_states],
        "place_p_marked_in_all_reachable": all(m[w_lat.index["p"]] > 0 for m in lat_states),
        "singleton_p_is_trap": w_lat.is_trap(("p",)),
        "minimal_traps": [list(q) for q in w_lat.minimal_subsets(w_lat.all_traps())],
        "marked_minimal_traps": [
            list(q) for q in w_lat.minimal_subsets(w_lat.all_traps()) if w_lat.marked(q)
        ],
    }

    # Trap/siphon/product-closure independence witnesses
    w_pc = worlds["W_product_closed_not_trap"]
    w_tp = worlds["W_add_preserves"]
    w_ts = worlds["W_trap_not_siphon"]
    w_st = worlds["W_siph_not_trap"]
    data["closure_vs_trap"] = {
        "product_closed_not_trap": {
            "world": "W_product_closed_not_trap",
            "support": ["a", "b"],
            "product_closed": w_pc.product_closed(("a", "b")),
            "trap": w_pc.is_trap(("a", "b")),
            "siphon": w_pc.is_siphon(("a", "b")),
            "marked_initial": w_pc.marked(("a", "b")),
        },
        "trap_not_product_closed": {
            "world": "W_add_preserves",
            "support": ["a", "b"],
            "product_closed": w_tp.product_closed(("a", "b")),
            "trap": w_tp.is_trap(("a", "b")),
            "siphon": w_tp.is_siphon(("a", "b")),
            "marked_initial": w_tp.marked(("a", "b")),
        },
        "trap_not_siphon": {
            "world": "W_trap_not_siphon",
            "support": ["a", "b"],
            "trap": w_ts.is_trap(("a", "b")),
            "siphon": w_ts.is_siphon(("a", "b")),
            "marked_initial": w_ts.marked(("a", "b")),
        },
        "siphon_not_trap": {
            "world": "W_siph_not_trap",
            "support": ["a", "b"],
            "trap": w_st.is_trap(("a", "b")),
            "siphon": w_st.is_siphon(("a", "b")),
            "marked_initial": w_st.marked(("a", "b")),
        },
    }
    # Interaction extension table from W_osc (Q={a,b})
    w_osc = worlds["W_osc"]
    Q = ("a", "b")
    data["extension_checks_from_W_osc"] = {
        "support": list(Q),
        "baseline": {
            "trap": w_osc.is_trap(Q),
            "siphon": w_osc.is_siphon(Q),
            "product_closed": w_osc.product_closed(Q),
        },
        "added_events": {
            "grow_a_to_a_plus_c": _event_effects_on_support(w_osc, Q, ({"a": 1}, {"a": 1, "c": 1})),
            "leak_a_to_c": _event_effects_on_support(w_osc, Q, ({"a": 1}, {"c": 1})),
            "source_s_to_a": _event_effects_on_support(w_osc, Q, ({"s": 1}, {"a": 1})),
        },
    }

    # Cycle profiles and fairness
    profiles = {
        "W_osc_cycle": w_osc.cycle_profile({"a": 1}, ["r1", "r2"]),
        "W_noise_cycle": worlds["W_noise"].cycle_profile({"a": 1}, ["e1"]),
        "W_noise_fair_cycle": worlds["W_noise"].cycle_profile({"a": 1}, ["e1", "e2"]),
        "W_fair_weak_cycle_avoiding_r3": worlds["W_fair"].cycle_profile({"a": 1}, ["r1", "r2"]),
        "W_fair_r3r4_cycle": worlds["W_fair"].cycle_profile({"a": 1}, ["r3", "r4"]),
        "W_generate_weak_cycle_avoiding_g": worlds["W_generate"].cycle_profile(
            {"a": 2}, ["r1", "r2"]
        ),
    }
    data["cycle_profiles"] = profiles

    # Strong-fairness forcing checks on simple target-event-avoiding cycles
    data["fairness_forcing_checks"] = {
        "W_fair_avoiding_r3": _fairness_forcing_cycles(worlds["W_fair"], ["r3"]),
        "W_generate_avoiding_g": _fairness_forcing_cycles(worlds["W_generate"], ["g"]),
    }

    # Generative path in W_generate and ablation check
    w_gen = worlds["W_generate"]
    gen_graph = w_gen.reachable_graph()
    gen_states = [w_gen.dict_to_tuple(d) for d in gen_graph["states"]]
    gen_world_ablate = World(
        "W_generate_ablated_Q",
        w_gen.places,
        w_gen.events,
        {"a": 0},  # remove Q tokens: a=0, b=0 initially
        enumerate_reach=True,
    )
    ablation_graph = gen_world_ablate.reachable_graph()
    data["generativity_W_generate"] = {
        "m0": w_gen.m0_dict(),
        "reachable_state_count": len(gen_states),
        "generative_word": ["r1", "g"],
        "state_after_word": w_gen.tuple_to_dict(
            w_gen.fire(w_gen.fire(w_gen.m0, "r1"), "g")
        ),
        "Q": ["a", "b"],
        "Q2": ["c", "d"],
        "Q2_marked_after_word": w_gen.marked(("c", "d"), w_gen.fire(w_gen.fire(w_gen.m0, "r1"), "g")),
        "Q_remains_marked_after_word": w_gen.marked(("a", "b"), w_gen.fire(w_gen.fire(w_gen.m0, "r1"), "g")),
        "Q2_unmarked_initially": not w_gen.marked(("c", "d")),
        "Q2_reachable_without_Q_initial_tokens": any(
            w_gen.marked(("c", "d"), m) for m in
            [gen_world_ablate.dict_to_tuple(d) for d in ablation_graph["states"]]
        ),
        "ablated_reachable_state_count": ablation_graph["num_states"],
        "minimal_traps": [list(q) for q in w_gen.minimal_subsets(w_gen.all_traps())],
        "marked_minimal_traps_initial": [
            list(q) for q in w_gen.minimal_subsets(w_gen.all_traps()) if w_gen.marked(q)
        ],
        "terminal_scc_state_count": (
            len(gen_graph["terminal_sccs"][0]) if gen_graph["terminal_sccs"] else 0
        ),
    }

    # Directed accessibility witnesses (no metric claim)
    def shortest_from(world, start_dict, target_dict, max_steps=20):
        start = world.dict_to_tuple(start_dict)
        target = world.dict_to_tuple(target_dict)
        if start == target:
            return 0
        seen = {start}
        frontier = [(start, 0)]
        while frontier:
            m, d = frontier.pop(0)
            if d >= max_steps:
                continue
            for _e, m2 in world.successors(m):
                if m2 == target:
                    return d + 1
                if m2 not in seen:
                    seen.add(m2)
                    frontier.append((m2, d + 1))
        return None

    accessibility_specs = {
        "W_osc_a_to_b": (w_osc, {"a": 1}, {"b": 1}),
        "W_osc_b_to_a": (w_osc, {"b": 1}, {"a": 1}),
        "W_die_a_to_b": (worlds["W_die"], {"a": 1}, {"b": 1}),
        "W_die_b_to_a": (worlds["W_die"], {"b": 1}, {"a": 1}),
        "W_generate_m0_to_Q2_marked_a1_c1": (w_gen, {"a": 2}, {"a": 1, "c": 1}),
        "W_generate_m0_to_Q2_d_marked_a1_d1": (w_gen, {"a": 2}, {"a": 1, "d": 1}),
        "W_generate_from_a1_c1_back_to_m0": (w_gen, {"a": 1, "c": 1}, {"a": 2}),
        "W_seed_gap_m0_to_a": (worlds["W_seed_gap"], {"c": 1}, {"a": 1}),
        "W_fair_a_to_c": (worlds["W_fair"], {"a": 1}, {"c": 1}),
        "W_fair_c_to_b": (worlds["W_fair"], {"c": 1}, {"b": 1}),
    }
    data["directed_accessibility"] = {
        key: {
            "world": world.name,
            "start": start,
            "target": target,
            "shortest_distance": shortest_from(world, start, target),
        }
        for key, (world, start, target) in accessibility_specs.items()
    }

    data["world_count"] = len(world_records)
    data["world_names"] = sorted(world_records)
    return data


def main():
    data = collect()
    OUT.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"wrote {OUT}")
    print(f"sha256 {digest}")
    print(f"worlds {len(data['worlds'])}")


if __name__ == "__main__":
    main()
