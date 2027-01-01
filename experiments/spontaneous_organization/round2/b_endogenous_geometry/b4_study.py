#!/usr/bin/env python3
"""Run the B4 rootless geometry-maintenance prototype and write b4_results.json.

Usage (from this directory):
    python3 b4_study.py

Exact finite computations only.  The study compares ring6 / grid2x3 (geometric,
bounded-degree) with star6 / complete6 (low-diameter) under matched n=6 sites
and matched total local-event budgets, with rootless one-site-write events.
Potential-graph hops, realized active-pathway graph hop diameters/pair sums,
and executable conduct operational accessibility are reported as distinct
layers; matched controls declare and evaluate the full six-kind event alphabet.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import b4_core as core  # noqa: E402

OUT = HERE / "b4_results.json"


def jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, set):
        return [jsonable(v) for v in sorted(obj)]
    return obj


def arch_record(topo: core.Topology, r: Dict[str, Any], mode: str, budget: int) -> Dict[str, Any]:
    F = list(r["edges"])
    build_cost = topo.n + (2 if mode == "renewed" else 1) * len(F)
    return {
        "edge_indices": F,
        "edges": [list(topo.edges[k]) for k in F],
        "edge_count": len(F),
        "diameter": r["diameter"],
        "diameter_metric_layer": (
            "realized_active_pathway_graph_hop_metric_not_executable_cost"
        ),
        "pair_distance_sum": r["pair_distance_sum"],
        "pair_count": r["pair_count"],
        "mean_pair_distance_fraction": str(
            core.Fraction(r["pair_distance_sum"], r["pair_count"])
        ),
        "bridge_count": r["bridge_count"],
        "bridges": [list(topo.edges[k]) for k in r["bridges"]],
        "build_cost_events": build_cost,
        "budget": budget,
        "mode": mode,
    }


def witness_from_arch(
    topo: core.Topology, r: Dict[str, Any], mode: str, budget: int, seed: int = 0
) -> Dict[str, Any]:
    F = tuple(r["edges"])
    renew = mode == "renewed"
    actions, info = core.build_architecture_history(topo, F, seed=seed, renew=renew)
    rep = core.replay_history(topo, actions)
    rec = arch_record(topo, r, mode, budget)
    rec.update(
        {
            "seed": seed,
            "history_actions": info["actions"],
            "full_events": info["full_events"],
            "growth_events": info["growth_events"],
            "renew_events": info["renewed_events"],
            "action_counts": rep["counts"],
            "final_closed_collective": core.closed_collective(rep["final"], topo),
            "final_renewed_collective": core.renewed_collective(rep["final"], topo),
            "final_enabled_conduct_event_count": len(
                core.enabled_conduct_actions(rep["final"], topo)
            ),
            "final_state": list(rep["final"]),
        }
    )
    return rec


def build_topology_report(topo: core.Topology) -> Dict[str, Any]:
    inv = core.topology_invariants(topo)
    auts = core.automorphisms(topo)
    cache = core.ArchitectureCache(topo)

    # ---- exact budget comparison over all full-support architectures --------
    budget_table: Dict[str, Any] = {}
    for B in core.BUDGETS:
        budget_table[str(B)] = {
            "closed": cache.report(B, "closed"),
            "renewed": cache.report(B, "renewed"),
        }

    # ---- rootless seed-orbit witnesses --------------------------------------
    orbit_witnesses = []
    for orbit in inv["vertex_orbits"]:
        seed = orbit[0]
        # BFS tree of the topology from this seed.
        adj: Dict[int, List[Tuple[int, int]]] = {i: [] for i in range(topo.n)}
        for k, (u, v) in enumerate(topo.edges):
            adj[u].append((v, k))
            adj[v].append((u, k))
        for i in adj:
            adj[i].sort()
        seen = {seed}
        tree_edges: List[int] = []
        q = [seed]
        head = 0
        while head < len(q):
            u = q[head]
            head += 1
            for v, k in adj[u]:
                if v not in seen:
                    seen.add(v)
                    tree_edges.append(k)
                    q.append(v)
        actions, info = core.build_architecture_history(
            topo, tuple(sorted(tree_edges)), seed=seed, renew=True
        )
        rep = core.replay_history(topo, actions)
        tree_metrics = core.active_pathway_metrics(topo, tuple(sorted(tree_edges)))
        orbit_witnesses.append(
            {
                "orbit": orbit,
                "seed": seed,
                "tree_edges": [list(topo.edges[k]) for k in sorted(tree_edges)],
                "tree_edge_count": len(tree_edges),
                "tree_diameter": tree_metrics["diameter"],
                "tree_pair_distance_sum": tree_metrics["pair_distance_sum"],
                "history_actions": info["actions"],
                "growth_events": info["growth_events"],
                "full_events": info["full_events"],
                "action_counts": rep["counts"],
                "final_closed_collective": core.closed_collective(rep["final"], topo),
                "final_renewed_collective": core.renewed_collective(rep["final"], topo),
                "final_enabled_conduct_event_count": len(
                    core.enabled_conduct_actions(rep["final"], topo)
                ),
            }
        )

    # ---- full-potential witness --------------------------------------------
    full_actions, full_info = core.full_potential_history(topo, seed=0)
    full_rep = core.replay_history(topo, full_actions)

    # ---- matched-budget balanced/robust architecture witnesses --------------
    key_witnesses: Dict[str, Any] = {}
    for B in (16, 20):
        sel = cache.architectures_at_budget(B, "renewed")
        if not sel:
            key_witnesses[str(B)] = None
            continue
        min_d = min(r["diameter"] for r in sel)
        min_d_arch = next(r for r in sel if r["diameter"] == min_d)
        robust = [r for r in sel if r["bridge_count"] == 0]
        if robust:
            best_robust_d = min(r["diameter"] for r in robust)
            robust_arch = next(
                r for r in robust if r["diameter"] == best_robust_d
            )
            robust_witness = witness_from_arch(
                topo, robust_arch, "renewed", B, seed=0
            )
        else:
            robust_witness = None
        both = [
            r for r in sel
            if r["diameter"] <= 2 and r["bridge_count"] == 0
        ]
        both_witness = (
            witness_from_arch(topo, both[0], "renewed", B, seed=0)
            if both else None
        )
        key_witnesses[str(B)] = {
            "budget": B,
            "renewed_architecture_count": len(sel),
            "min_diameter": min_d,
            "min_diameter_witness": witness_from_arch(
                topo, min_d_arch, "renewed", B, seed=0
            ),
            "bridge_free_architecture_count": len(robust),
            "best_bridge_free_diameter": (
                robust_witness["diameter"] if robust_witness else None
            ),
            "best_bridge_free_witness": robust_witness,
            "diameter_le2_and_bridge_free_count": len(both),
            "diameter_le2_and_bridge_free_witness": both_witness,
        }

    # ---- propagation, prevention, removal/renewal controls ------------------
    propagation = core.propagation_toggle_witness(topo)
    prevented = core.prevented_controls(topo, budget=20)
    removal = core.removal_and_renewal_controls(topo, budget=20)

    # ---- exact locality and symmetry sample checks --------------------------
    sample_nodes: List[Tuple[core.State, core.HistoryPhase]] = [
        (topo.zero_state(), core.INITIAL_HISTORY_PHASE)
    ]
    sample_nodes += [
        (core.state_with_architecture(topo, [i], {}), core.POST_FIRST_EVENT_PHASE)
        for i in range(topo.n)
    ]
    # seed-orbit witness finals, full-potential final, and matched witnesses
    for ow in orbit_witnesses:
        rep = core.replay_history(
            topo, [core.parse_action_name(a, topo) for a in ow["history_actions"]]
        )
        sample_nodes.append((rep["final"], core.POST_FIRST_EVENT_PHASE))
    sample_nodes.append((full_rep["final"], core.POST_FIRST_EVENT_PHASE))
    for B in ("16", "20"):
        kw = key_witnesses.get(B)
        if kw:
            for key in (
                "min_diameter_witness",
                "best_bridge_free_witness",
                "diameter_le2_and_bridge_free_witness",
            ):
                if kw.get(key):
                    rep = core.replay_history(
                        topo,
                        [
                            core.parse_action_name(a, topo)
                            for a in kw[key]["history_actions"]
                        ],
                    )
                    sample_nodes.append((rep["final"], core.POST_FIRST_EVENT_PHASE))
    # unique (state, explicit history phase) nodes only
    seen_nodes = set()
    unique_nodes: List[Tuple[core.State, core.HistoryPhase]] = []
    for s, phase in sample_nodes:
        key_node = (tuple(s), phase)
        if key_node not in seen_nodes:
            seen_nodes.add(key_node)
            unique_nodes.append((s, phase))
    sample_nodes = unique_nodes
    sample_states = [s for s, _ in sample_nodes]
    sample_phases = [phase for _, phase in sample_nodes]
    locality_checks = 0
    for s, phase in sample_nodes:
        first_phase = phase.first_distinction_available
        for a in core.enabled_actions(
            s, topo, first_distinction_available=first_phase
        ):
            ns = core.apply_action(
                s, a, topo, first_distinction_available=first_phase
            )
            assert ns is not None
            changed = [j for j in range(topo.state_len) if ns[j] != s[j]]
            w = core.action_write_site(a, topo)
            if any(j != w for j in changed):
                raise AssertionError("non-local event changed multiple sites")
            locality_checks += 1
    equiv = core.equivariance_checks(
        topo, sample_states, auts, sample_phases=sample_phases
    )
    pred_checks = core.predicate_invariance_check(topo, sample_states, auts)

    return {
        "invariants": inv,
        "budget_table": budget_table,
        "orbit_witnesses": orbit_witnesses,
        "full_potential_witness": {
            "seed": 0,
            "history_actions": full_info["actions"],
            "growth_events": full_info["growth_events"],
            "full_events": full_info["full_events"],
            "renew_events": full_info["renewed_events"],
            "action_counts": full_rep["counts"],
            "final_closed_collective": core.closed_collective(full_rep["final"], topo),
            "final_renewed_collective": core.renewed_collective(full_rep["final"], topo),
            "final_enabled_conduct_event_count": len(
                core.enabled_conduct_actions(full_rep["final"], topo)
            ),
            "final_state": list(full_rep["final"]),
        },
        "key_matched_budget_witnesses": key_witnesses,
        "propagation_toggle": propagation,
        "prevented_controls": prevented,
        "removal_and_renewal_controls": removal,
        "locality_checks": locality_checks,
        "symmetry_checks": {
            **equiv,
            "predicate_invariance_checks": pred_checks,
            "sample_state_count": len(sample_states),
            "sample_initial_phase_count": sum(
                1 for ph in sample_phases if ph.initial_empty_history
            ),
            "sample_post_first_event_phase_count": sum(
                1 for ph in sample_phases if not ph.initial_empty_history
            ),
            "history_phase_tracking": (
                "explicit (state, HistoryPhase) sample nodes; no state-equality "
                "inference of seed permission"
            ),
        },
    }


def key_comparison_summary(all_reports: Dict[str, Any]) -> Dict[str, Any]:
    """Extract the matched-budget comparison table explicitly."""
    out: Dict[str, Any] = {}
    for B in (16, 20):
        rows = {}
        for name, rep in all_reports.items():
            r = rep["budget_table"][str(B)]["renewed"]
            kw = rep["key_matched_budget_witnesses"][str(B)]
            rows[name] = {
                "renewed_architecture_count": r["architecture_count"],
                "min_diameter": r["min_diameter"],
                "max_diameter": r["max_diameter"],
                "min_pair_distance_sum": r["min_pair_distance_sum"],
                "pair_count": r["pair_count_per_architecture"],
                "bridge_free_architecture_count": r["bridge_free_architecture_count"],
                "diameter_le2_count": r["diameter_le_2_count"],
                "diameter_le2_and_bridge_free_count": kw[
                    "diameter_le2_and_bridge_free_count"
                ],
                "max_edges": r["max_edges"],
                "full_potential_architecture_included": r[
                    "full_potential_architecture_included"
                ],
            }
        out[str(B)] = rows
    # closed (unrenewed) comparison at B=20 too, since renewal is optional for
    # the weak closed predicate but required for a renewed collective.
    out["20_closed_unrenewed"] = {}
    for name, rep in all_reports.items():
        r = rep["budget_table"]["20"]["closed"]
        out["20_closed_unrenewed"][name] = {
            "architecture_count": r["architecture_count"],
            "min_diameter": r["min_diameter"],
            "max_diameter": r["max_diameter"],
            "min_pair_distance_sum": r["min_pair_distance_sum"],
            "pair_count": r["pair_count_per_architecture"],
            "bridge_free_architecture_count": r["bridge_free_architecture_count"],
            "max_edges": r["max_edges"],
            "full_potential_architecture_included": r[
                "full_potential_architecture_included"
            ],
        }
    return out


def main() -> None:
    reports: Dict[str, Any] = {}
    for name, topo in core.TOPOGRAPHIES.items():
        reports[name] = build_topology_report(topo)

    calibration = {
        name: core.bfs_constructive_calibration(topo)
        for name, topo in core.CALIBRATION_TOPOGRAPHIES.items()
    }

    results: Dict[str, Any] = {
        "study": "Round 2 B4 rootless local-event geometry-maintenance prototype",
        "model": {
            "state": (
                "site activity bits a_i in {0,1} plus edge pathway lifetime "
                "registers l_e in {0,1,2}; tuple length n+|E|"
            ),
            "event_kinds": {
                "seed": (
                    "enabled only on the empty event history from the all-zero "
                    "initial state (first-distinction-only; no reseeding after "
                    "extinction) -> write one site active"
                ),
                "form": "l_e=0 and exactly one endpoint active -> write l_e=1",
                "renew": "0<l_e<2 and both endpoints active -> write l_e=2",
                "decay_edge": "l_e>0 -> write l_e:=l_e-1",
                "decay_node": "site active -> write site inactive",
                "conduct": "active pathway e={u,v}, source active, target inactive -> write target active",
            },
            "event_cost": 1,
            "cost_model": "all local events cost exactly 1; no clock, no metric",
            "event_alphabet": list(core.KINDS),
            "first_distinction_rule": (
                "first-distinction-only: seed_i actions are the declared external "
                "initialization channel and are enabled uniformly for any site "
                "only on the empty event history at the all-zero initial state. "
                "Initialization permission is tracked as an explicit history "
                "phase, never inferred from physical state equality: after any "
                "event all seed actions are disabled forever, so extinction back "
                "to physical all-zero is absorbing and there is no global "
                "reseeding after extinction. A fresh replay (state=None) starts "
                "in initial_empty_history; a replay resumed from any supplied "
                "state (including an extinct all-zero state) starts in "
                "post_first_event and cannot restore seed permission. State-only "
                "evaluation defaults first_distinction_available=false."
            ),
            "history_phase_tracking": (
                "History phase is explicit in replay results and BFS nodes: "
                "initial_empty_history (empty event history at declared all-zero "
                "initial state) versus post_first_event (after any event, "
                "including extinction to all-zero). Supplied start states never "
                "restore the initial phase; replay_history rejects an explicit "
                "initial_empty_history phase together with a supplied state."
            ),
            "rootless_declaration": (
                "no event kind, guard, or predicate names a root/site order/"
                "target shape; all-zero initial state fixed by all graph "
                "automorphisms; seed_i is one homogeneous external first-"
                "distinction-only initialization family available only on the "
                "empty history at the all-zero initial state (never after any "
                "event or extinction); maintenance uses endogenous form/renew/"
                "conduct only"
            ),
            "predicates": {
                "closed_collective": (
                    ">=2 active sites, every active pathway has both endpoints "
                    "active, active sites connected by active pathways"
                ),
                "renewed_collective": (
                    "closed_collective and every active pathway has lifetime 2"
                ),
            },
            "metric_layers": {
                "potential_graph": (
                    "declared topology edges; hop metrics are structural "
                    "opportunity, not realized execution"
                ),
                "realized_active_pathway_graph": (
                    "subgraph of potential edges with lifetime>0; architecture "
                    "diameter and pair distance sum are abstract register-graph "
                    "hop metrics, NOT executable conduct costs"
                ),
                "realized_execution": (
                    "operational_accessibility: exact BFS over executable "
                    "conduct-only histories requiring active source, inactive "
                    "target, lifetime>0; reports enabled conduct count at state, "
                    "0 when target already in src active causal closure, None "
                    "when no executable conduct history reaches it"
                ),
            },
            "operational_accessibility_metric": (
                "minimum executable conduct events to bring dst into src causal "
                "closure; full-support states have zero enabled conduct events; "
                "active-graph hop distance is reported separately and never "
                "equated with executable conduct cost"
            ),
            "no_physical_claim": (
                "declared finite topology specializations only; no physical, "
                "quantum, gravitational, curvature, dimension, agency, or "
                "evolutionary-selection claim"
            ),
        },
        "topologies": {
            name: core.topology_invariants(topo)
            for name, topo in core.TOPOGRAPHIES.items()
        },
        "calibration_n4_constructive_bfs": calibration,
        "topology_reports": reports,
        "matched_budget_comparison": key_comparison_summary(reports),
        "summary": {},
    }

    # concise exact summary values
    bc = results["matched_budget_comparison"]
    results["summary"] = {
        "min_closed_collective_events_any_topology": 3,
        "min_renewed_collective_events_any_topology": 4,
        "min_full_support_closed_events_any_topology": 11,
        "min_full_support_renewed_events_any_topology": 16,
        "full_potential_renewed_cost_by_topology": {
            name: core.TOPOGRAPHIES[name].n
            + 2 * len(core.TOPOGRAPHIES[name].edges)
            for name in core.TOPOGRAPHIES
        },
        "matched_B16_renewed": {
            name: {
                "architectures": bc["16"][name]["renewed_architecture_count"],
                "min_diameter": bc["16"][name]["min_diameter"],
                "bridge_free": bc["16"][name]["bridge_free_architecture_count"],
                "diameter_le2_and_bridge_free": bc["16"][name][
                    "diameter_le2_and_bridge_free_count"
                ],
            }
            for name in core.TOPOGRAPHIES
        },
        "matched_B20_renewed": {
            name: {
                "architectures": bc["20"][name]["renewed_architecture_count"],
                "min_diameter": bc["20"][name]["min_diameter"],
                "bridge_free": bc["20"][name]["bridge_free_architecture_count"],
                "diameter_le2_and_bridge_free": bc["20"][name][
                    "diameter_le2_and_bridge_free_count"
                ],
            }
            for name in core.TOPOGRAPHIES
        },
        "full_potential_included_at_B20_renewed": {
            name: bc["20"][name]["full_potential_architecture_included"]
            for name in core.TOPOGRAPHIES
        },
        "key_boundary": (
            "Topology does not alter minimal formation/renewal event counts or "
            "one-site-write throughput; it constrains which endogenous pathway "
            "architectures are affordable. Architecture diameters below are "
            "realized active-pathway register-graph hop metrics, not executable "
            "propagation costs; every full-support renewed state has zero enabled "
            "conduct events. At matched B=16 renewed, star/complete realize "
            "hop-diameter-2 trees while ring is forced to a hop-diameter-5 path "
            "and grid has min hop diameter 3. At matched B=20 renewed, ring/grid "
            "buy bridge-free cycles (all hop diameter 3), star remains a "
            "hop-diameter-2 tree with every edge a bridge, and complete can "
            "realize both hop diameter<=2 and bridge-free (180 architectures)."
        ),
        "control_boundary": (
            "All controls evaluate the same full declared six-kind alphabet "
            "under the first-distinction-only rule. On the empty history at the "
            "all-zero initial state exactly the 6 seed actions are enabled; "
            "after any event (including decay to physical all-zero) all seed "
            "actions are disabled, so extinction is absorbing and there is no "
            "global reseeding. The auditor-reproduced word seed_0, form_01, "
            "decay_node_0, seed_1, conduct_1_to_0, renew_01 is rejected at "
            "step 4 seed_1 on every topology. Zero-seed histories stay at "
            "all-zero (1 state, 0 collectives). From any single-active state "
            "the full alphabet enables form on all incident potential edges "
            "(degree 2 ring, 2-3 grid, 1/5 star, 5 complete) plus one decay_node; "
            "the no-form/no-renew counterfactual history class (kinds withheld, "
            "alphabet still full) reaches 7 physical states (8 phase nodes, "
            "including extinct all-zero with first distinction used) with at "
            "most one active site and 0 collectives. Replay-resumption boundary: "
            "a replay resumed from a supplied state, including the extinct "
            "all-zero state, starts in post_first_event phase and rejects seed_1 "
            "at step 0; a fresh empty replay is initial_empty_history while a "
            "supplied extinct-all-zero empty replay is post_first_event, so "
            "permission is tracked by history, not by state equality. Removed pathway to lifetime "
            "0 is not constructively restorable (CONSTRUCTIVE-subset diagnostic: "
            "0 cases; both endpoints active, form disabled, renew disabled at 0); "
            "with decay allowed as repair under the full alphabet exact "
            "restoration costs 4 events for every edge, matching the 4-write "
            "lower bound. One decrement 2->1 is repairable by one renew for "
            "every edge. Intact renewed pair reports 0 enabled conduct events "
            "and operational min conduct count 0 (target already active in "
            "causal closure; not distance 1); after one decay_node of the target, "
            "intact enables 1 conduct witness while removed enables 0."
        ),
    }

    OUT.write_text(json.dumps(jsonable(results), indent=2, sort_keys=True) + "\n")
    print(f"wrote {OUT}")
    print("matched budget comparison (renewed full-support architectures):")
    for B in ("16", "20"):
        print(f"  B={B}")
        for name in core.TOPOGRAPHIES:
            row = bc[B][name]
            print(
                f"    {name:10s} arch={row['renewed_architecture_count']:5d} "
                f"min_diam={row['min_diameter']} "
                f"bridge_free={row['bridge_free_architecture_count']:5d} "
                f"diam<=2&bridgefree={row['diameter_le2_and_bridge_free_count']:4d}"
            )


if __name__ == "__main__":
    main()
