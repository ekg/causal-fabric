"""B6 study driver: geometry necessity bounds under local resource constraints.

Round 3 Program B, worker B6.  Runs exact finite computations for:

  S1. Structural invariants and the exact diameter/register frontier on n=8
      supplied worlds (realized geometry H <= G).
  S2. Fault-tolerant realizations: exact minimum realized register counts for
      kappa(H) >= 2 and kappa(H) >= 3 (1- and 2-blocked-site tolerance).
  S3. Endogenous local-event world (n=6, n=5): exact minimum formation cost,
      number of optimal goal states (= spanning trees), and exact repair-cost
      tables under writable damage and under loss of all live enablers.
  S4. Layer separation witnesses: same supplied/different realized; same
      realized/different supplied (Hamiltonian path in every connected world);
      direct vs relay observer-identical worlds with different register cost;
      supplied dead-link unobservability.
  S5. Exact rational stochastic maintenance chain: expected absorption times,
      exact drift formulas (interior and full-occupancy boundary), interior
      positive-drift threshold near 1/(M-1) with full occupancy always
      negative, geometry independence (chain depends on M = n + e only).
  S6. Effective/constructive distance depends on the current live source set
      L(s) and allowed installs: unique-live-source complete5 path has
      realized/frozen/constructive 4/4/2 via install:3,prop:3:4; the same
      path with live sites {0,3} has source-specific graph distance 0->4 = 4
      but prop-only and constructive distance 1 via prop:9:4 (frozen
      registers alone are insufficient).  Exact reset-recovery costs compare
      exact restoration with organization-predicate recovery (five-site cycle
      10 vs 9).

Writes data/results.json.  No physical, quantum, gravitational, metric,
dimension or curvature claim is made; all graphs are declared potential
adjacency specializations and all counts are finite exact calibration.
"""
from __future__ import annotations

import json
import os
from fractions import Fraction
from itertools import combinations
from typing import Any, Dict, List, Optional, Sequence, Tuple

import b6_core as C

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")


def frac_str(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


def jf(x: Any) -> Any:
    if isinstance(x, Fraction):
        return frac_str(x)
    if isinstance(x, dict):
        return {str(k): jf(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jf(v) for v in x]
    return x


def find_hamiltonian_path(n: int, edges: Sequence[Tuple[int, int]]) -> Optional[Tuple[int, ...]]:
    nbrs = C.adjacency(n, edges)
    start_candidates = sorted(range(n), key=lambda v: len(nbrs[v]))
    for start in start_candidates:
        path = [start]
        used = {start}

        def rec(x: int) -> bool:
            if len(path) == n:
                return True
            for y in nbrs[x]:
                if y not in used:
                    used.add(y)
                    path.append(y)
                    if rec(y):
                        return True
                    path.pop()
                    used.remove(y)
            return False

        if rec(start):
            return tuple(path)
    return None


def path_edges(path: Sequence[int]) -> List[Tuple[int, int]]:
    return [(min(a, b), max(a, b)) for a, b in zip(path, path[1:])]


# ---------------------------------------------------------------------------
# S1 + S2: n=8 structural worlds
# ---------------------------------------------------------------------------

def structural_study(specs: Dict[str, Tuple[int, List[Tuple[int, int]]]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for name, (n, edges) in specs.items():
        md, mx = C.degree_stats(n, edges)
        mdst = C.min_diameter_spanning_tree(n, edges)
        fr = C.diameter_register_frontier(n, edges)
        kappa = C.vertex_connectivity(n, edges)
        rec: Dict[str, Any] = {
            "n": n,
            "m_supplied_edges": len(edges),
            "min_degree": md,
            "max_degree": mx,
            "diameter": C.diameter(n, edges),
            "vertex_connectivity": kappa,
            "spanning_tree_count": C.spanning_tree_count(n, edges),
            "mdst": {
                "min_diameter": mdst["min_diameter"],
                "witness": [list(e) for e in mdst["witness"]],
                "max_degree": mdst["max_degree"],
                "n_min_diameter_trees": mdst["n_min_diameter_trees"],
            },
            "diameter_register_frontier": fr,
            "min_edges_kappa_ge": {
                "1": C.min_edges_for_vertex_connectivity(n, edges, 1),
                "2": C.min_edges_for_vertex_connectivity(n, edges, 2),
                "3": C.min_edges_for_vertex_connectivity(n, edges, 3),
            },
        }
        # tree-budget and best-achievable summaries
        fr_by_d = {int(k): v for k, v in fr["by_diameter"].items()}
        rec["diameter_at_tree_budget"] = mdst["min_diameter"]
        rec["min_registers_for_supplied_diameter"] = fr_by_d.get(C.diameter(n, edges))
        rec["best_realizable_diameter"] = min(fr_by_d)
        rec["min_registers_for_diameter_le_2"] = _min_edges_le(fr, 2)
        rec["min_registers_for_diameter_le_3"] = _min_edges_le(fr, 3)
        rec["min_registers_for_diameter_le_4"] = _min_edges_le(fr, 4)
        # Hamiltonian path realization (same realized P8 in every world)
        hp = find_hamiltonian_path(n, edges)
        rec["hamiltonian_path"] = list(hp) if hp else None
        if hp:
            pe = path_edges(hp)
            rec["hamiltonian_path_is_subgraph"] = all(e in [tuple(x) for x in edges] for e in pe)
            rec["hamiltonian_path_register_count"] = len(pe)
            rec["hamiltonian_path_diameter"] = C.diameter(n, pe)
            rec["hamiltonian_path_maintenance_writes_per_cycle"] = n + len(pe)
        out[name] = rec
    return out


def _min_edges_le(fr: Dict[str, Any], d: int) -> Optional[int]:
    cands = [e for dd, e in ((int(k), v) for k, v in fr["by_diameter"].items()) if dd <= d]
    return min(cands) if cands else None


# ---------------------------------------------------------------------------
# S3: endogenous local-event world
# ---------------------------------------------------------------------------

def _summarize_cost_values(vals: Sequence[int], inf_sentinel: int = 10 ** 9) -> Dict[str, Any]:
    finite = sorted(set(v for v in vals if v < inf_sentinel))
    inf_count = sum(1 for v in vals if v >= inf_sentinel)
    return {"finite_costs": finite, "n_unreachable": inf_count}


def endogenous_study(specs: Dict[str, Tuple[int, List[Tuple[int, int]]]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for name, (n, edges) in specs.items():
        w = C.EndogenousWorld(name, n, edges)
        mdst = C.min_diameter_spanning_tree(n, edges)
        b = w.bfs_from_initial()
        goal = w.canonical_goal(mdst["witness"])
        tab = w.repair_cost_table()
        INF = 10 ** 9

        # formation witness decomposition
        word = b["witness_word"]
        n_installs = sum(1 for e in word if e.startswith("install:"))
        n_props = sum(1 for e in word if e.startswith("prop:"))

        # single damages
        kill_costs = [tab[w.apply(goal, f"kill:{v}")] for v in range(n)]
        tree_edge_idx = [i for i in range(w.r) if (goal[1] >> i) & 1]
        break_costs = [tab[w.apply(goal, f"break:{i}")] for i in tree_edge_idx]
        pair_kill_costs = []
        for u, v in combinations(range(n), 2):
            st = w.apply(goal, f"kill:{u}")
            st = w.apply(st, f"kill:{v}")
            pair_kill_costs.append(tab[st])
        # kill all
        st = goal
        for v in range(n):
            st = w.apply(st, f"kill:{v}")
        kill_all_cost = tab[st]
        # break all realized registers
        st = goal
        for i in tree_edge_idx:
            st = w.apply(st, f"break:{i}")
        break_all_cost = tab[st]
        # kill k of n sites: all costs
        kill_sizes: Dict[str, Any] = {}
        for k in range(1, n + 1):
            vals = []
            for S in combinations(range(n), k):
                st = goal
                for v in S:
                    st = w.apply(st, f"kill:{v}")
                vals.append(tab[st])
            kill_sizes[str(k)] = _summarize_cost_values(vals, INF)
        # non-tree register break: installing an extra register then breaking it
        extra = None
        for i in range(w.r):
            if i not in tree_edge_idx:
                st_extra = w.apply(goal, f"install:{i}")
                extra = {
                    "edge_index": i,
                    "install_cost": 1,
                    "repair_after_break": tab[w.apply(st_extra, f"break:{i}")],
                }
                break

        out[name] = {
            "n": n,
            "m_edges": len(edges),
            "min_formation_cost": b["min_formation_cost"],
            "expected_2_sqrt_m": 2 * (n - 1),
            "goal_states_at_min": b["n_goal_states_at_min"],
            "n_reachable_states": b["n_reachable_states"],
            "spanning_tree_count": C.spanning_tree_count(n, edges),
            "formation_install_events_in_witness": n_installs,
            "formation_prop_events_in_witness": n_props,
            "witness_word": word,
            "canonical_goal_kind": "minimum_diameter_spanning_tree",
            "canonical_goal_tree_diameter": mdst["min_diameter"],
            "canonical_goal_register_count": n - 1,
            "repair_single_kill": _summarize_cost_values(kill_costs, INF),
            "repair_single_tree_break": _summarize_cost_values(break_costs, INF),
            "repair_pair_kill": _summarize_cost_values(pair_kill_costs, INF),
            "kill_all_cost": kill_all_cost if kill_all_cost < INF else None,
            "kill_all_unreachable": kill_all_cost >= INF,
            "break_all_tree_registers_cost": break_all_cost,
            "kill_by_size": kill_sizes,
            "maintenance_writes_full_reset_cycle": n + (n - 1),
            "maintenance_exact_restoration_writes": n + (n - 1),
            "maintenance_predicate_recovery_writes": n + (n - 1),
            "maintenance_cycle_assumption": "interleaved single-site reset/repair with a "
            "live enabler remaining; count is for EXACT restoration of the canonical "
            "spanning-tree goal state (e=n-1), where exact restoration and predicate "
            "recovery coincide at 2n-1; simultaneous reset of all live bits disables "
            "every constructive event (kill all unreachable)",
            "maintenance_cycle_scope": "e=n-1 spanning tree: exact restoration and "
            "predicate recovery coincide at 2n-1; for e>n-1 exact restoration is n+e "
            "while predicate recovery is 2n-1 (five-site cycle 9 vs 10; see "
            "reset_recovery_costs)",
            "extra_non_tree_register": extra,
        }
    return out


# ---------------------------------------------------------------------------
# S4: layer separation witnesses
# ---------------------------------------------------------------------------

def _world_with_dead_supplied_register() -> C.OWorld:
    """Relay world plus a supplied-but-never-writable register (dead supply)."""
    base = C.build_direct_relay_worlds()["relay"]
    events = dict(base.events)
    # site 5 is a supplied register that no event ever writes (constant 0)
    lr = dict(base.link_registers)
    lr[(0, 2)] = 5
    return C.OWorld(
        name="relay_plus_dead_supplied",
        n=6,
        initial=base.initial + (0,),
        events=events,
        protocols=base.protocols,
        signal_sites=base.signal_sites,
        potential_links=base.potential_links + ((0, 2),),
        link_registers=lr,
    )


def layer_separation_study(struct8: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    # (a) same supplied, different realized
    g = C.world_specs8()["grid2x4"]
    n, edges = g
    fr = C.diameter_register_frontier(n, edges)
    out["same_supplied_different_realized"] = {
        "world": "grid2x4",
        "supplied_diameter": C.diameter(n, edges),
        "realized_tree_registers_7_diameter": int(fr["by_edges"]["7"]),
        "realized_8_registers_diameter": int(fr["by_edges"]["8"]),
        "supplied_vs_effective_gap_witness": {
            "realized_7_edges": fr["witness_by_edges"]["7"],
            "realized_8_edges": fr["witness_by_edges"]["8"],
        },
        "diameter_scope": "all-pairs graph-metric diameter of the frozen-register "
        "realized subgraph H; state-level propagation depends on the live source "
        "set L(s) and executable constructive distance can be smaller (N-B6-10)",
    }

    # (b) same realized (P8), different supplied
    same_p8 = {}
    for name, rec in struct8.items():
        if rec["hamiltonian_path"]:
            same_p8[name] = {
                "supplied_diameter": rec["diameter"],
                "supplied_kappa": rec["vertex_connectivity"],
                "realized_path_diameter": rec["hamiltonian_path_diameter"],
                "realized_path_diameter_scope": "all-pairs graph-metric diameter of "
                "the frozen-register realized subgraph H",
                "realized_registers": rec["hamiltonian_path_register_count"],
                "maintenance_exact_restoration_writes_per_cycle": rec["hamiltonian_path_maintenance_writes_per_cycle"],
                "maintenance_writes_per_cycle": rec["hamiltonian_path_maintenance_writes_per_cycle"],
            }
    out["same_realized_path_different_supplied"] = same_p8

    # (c) direct vs relay observer equivalence + computed resource difference
    ws = C.build_direct_relay_worlds()
    D, R = ws["direct"], ws["relay"]
    eq = C.observation_equivalence(D, D.initial, R, R.initial, reads=(0, 2),
                                   actions=("pulse", "reset1", "toggle"))
    enriched = C.observation_equivalence(D, D.initial, R, R.initial, reads=(0, 1, 2),
                                         actions=("pulse", "reset1", "toggle"))
    Dsum = C.observer_world_summary(D)
    Rsum = C.observer_world_summary(R)
    D_cycle_all = C.interleaved_reset_cycle_report(D, tuple(Dsum["all_live_state"]))
    R_cycle_all = C.interleaved_reset_cycle_report(R, tuple(Rsum["all_live_state"]))
    D_cycle_max = C.interleaved_reset_cycle_report(
        D, tuple(Dsum["max_reachable_live_state_witness"]))
    R_cycle_max = C.interleaved_reset_cycle_report(
        R, tuple(Rsum["max_reachable_live_state_witness"]))

    def _observer_resource_record(summary, cycle_all, cycle_max):
        return {
            "n_sites": summary["n_sites"],
            "n_signal_sites": summary["n_signal_sites"],
            "n_registers": summary["n_registers"],
            "reachable_state_count": summary["reachable_state_count"],
            "sites_written_by_some_event": summary["sites_written_by_some_event"],
            "sites_ever_live": summary["sites_ever_live"],
            "all_live_state": summary["all_live_state"],
            "all_live_reachable": summary["all_live_reachable"],
            "max_reachable_live_bits": summary["max_reachable_live_bits"],
            "max_reachable_live_state_witness": summary["max_reachable_live_state_witness"],
            "n_required_live_bits_for_pulse": summary["pulse"]["final_live_bits"],
            "pulse_event_count": summary["pulse"]["event_count"],
            "pulse_event_cost": summary["pulse"]["event_cost"],
            "pulse_install_event_count": len(summary["pulse"]["install_event_names"]),
            "pulse_propagation_event_count": len(summary["pulse"]["propagation_event_names"]),
            "pulse_final_state": summary["pulse"]["final_state"],
            "potential_hop_distance_0_to_2": summary["potential_hop_distance_0_to_2"],
            "executable_propagation_distance_0_to_2": summary["executable_propagation_distance_0_to_2"],
            "executable_propagation_report_0_to_2": summary["executable_propagation_report_0_to_2"],
            "maintenance_writes_per_cycle_all_live": cycle_all["exact_interleaved_cycle_writes"],
            "maintenance_cycle_report_all_live": cycle_all,
            "maintenance_writes_per_cycle_max_reachable_live_support": (
                cycle_max["exact_interleaved_cycle_writes"]),
            "maintenance_cycle_report_max_reachable_live_support": cycle_max,
        }

    out["direct_vs_relay"] = {
        "signal_reads": [0, 2],
        "observer_actions": ["pulse", "reset1", "toggle"],
        "equivalence": eq,
        "enriched_reads": [0, 1, 2],
        "enriched_equivalence": enriched,
        "direct": _observer_resource_record(Dsum, D_cycle_all, D_cycle_max),
        "relay": _observer_resource_record(Rsum, R_cycle_all, R_cycle_max),
    }

    # (d) supplied dead-link unobservability: the extra potential link changes
    # the potential graph hop distance but has no executable propagation event,
    # so the executable propagation distance is unchanged.
    Rdead = _world_with_dead_supplied_register()
    eq_dead = C.observation_equivalence(R, R.initial, Rdead, Rdead.initial, reads=(0, 2),
                                        actions=("pulse", "reset1", "toggle"))
    Rsum_dead = C.observer_world_summary(Rdead)
    out["supplied_dead_link_unobservable"] = {
        "base": "relay",
        "extended": "relay_plus_dead_supplied (extra supplied potential link 0-2 with "
                    "register site 5 that no event writes)",
        "supplied_links_base": [list(x) for x in R.potential_links],
        "supplied_links_extended": [list(x) for x in Rdead.potential_links],
        "equivalence_reads_0_2": eq_dead,
        "relay_potential_hop_distance_0_to_2": Rsum["potential_hop_distance_0_to_2"],
        "dead_supplied_potential_hop_distance_0_to_2": Rsum_dead["potential_hop_distance_0_to_2"],
        "relay_executable_propagation_distance_0_to_2":
            Rsum["executable_propagation_distance_0_to_2"],
        "dead_supplied_executable_propagation_distance_0_to_2":
            Rsum_dead["executable_propagation_distance_0_to_2"],
        "dead_supplied_executable_propagation_report_0_to_2":
            Rsum_dead["executable_propagation_report_0_to_2"],
        "note": "Potential graph hop distance 0->2 drops from 2 to 1 with the extra "
                "supplied link, but no propagation event reads its register, so "
                "executable propagation distance remains 2; potential hop distance "
                "is not executable propagation distance.",
    }
    return out


# ---------------------------------------------------------------------------
# S6: executable constructive distance vs realized graph distance; reset recovery
# ---------------------------------------------------------------------------

def constructive_distance_study() -> Dict[str, Any]:
    """Complete5 damaged-path distance examples and corrected equality condition.

    Effective distance is measured from the current live source set L(s) (any
    live source may enable propagation), not from a source-specific graph
    distance alone.  Two reachable complete5 damaged path states separate the
    two failure modes: unique live source {0} gives realized/frozen/constructive
    4/4/2 (install shortcut), while live sites {0,3} give source-specific graph
    distance 0->4 = 4 but frozen prop-only and constructive distance 1 via
    prop:9:4 (live-source-set effect even with frozen registers).
    """
    out = C.complete5_damaged_constructive_distance()
    live = C.complete5_live_source_set_counterexample()
    out["live_source_set_counterexample"] = live
    out["effective_distance_definition"] = (
        "Let L(s)={u: live_u=1}. Executable constructive distance D_cons(s,v) is "
        "the minimum length of an install/prop word from s making v live. "
        "Frozen-register prop-only distance D_prop(s,v)=min_{u in L(s)} d_H(u,v) "
        "when L(s) is nonempty (any live source may enable propagation). Thus "
        "D_cons(s,v) <= D_prop(s,v) <= d_H(u0,v) for every u0 in L(s)."
    )
    out["equality_conditions"] = {
        "prop_only_vs_source_specific_graph_distance": (
            "D_prop(s,v)=d_H(u0,v) requires u0 to be a nearest live source in "
            "L(s) (guaranteed if L(s)={u0}); it can fail when another live site "
            "is closer (live-source counterexample: L(s)={0,3}, d_H(0,4)=4, "
            "frozen prop-only distance 1 via prop:9:4)."
        ),
        "executable_constructive_vs_prop_only": (
            "D_cons(s,v) <= D_prop(s,v); equality holds when no install event can "
            "shorten the route (sufficient: registers frozen/prop-only alphabet, "
            "or all supplied edges on a shorter route already installed). It can "
            "be strict (unique-live-source example: 4 -> 2 via install:3, "
            "prop:3:4)."
        ),
        "executable_constructive_vs_source_specific_graph_distance": (
            "D_cons(s,v)=d_H(u0,v) requires both conditions: u0 is a nearest live "
            "source in L(s), and no install shortcut reduces the constructive "
            "distance. The realized-subgraph diameter is the all-pairs "
            "graph-metric diameter of H(s), not a state-level distance from L(s)."
        ),
        "live_source_set": "L(s)={u: live_u=1}",
    }
    return out


def reset_recovery_study() -> Dict[str, Any]:
    """Exact interleaved reset-cycle costs: exact restoration vs predicate recovery."""
    n, edges = C.world_specs5()["cycle5"]
    w = C.EndogenousWorld("cycle5", n, edges)
    full_cycle = C.norm_edges(n, [(i, (i + 1) % n) for i in range(n)])
    tree_path = C.norm_edges(n, [(0, 1), (1, 2), (2, 3), (3, 4)])
    full_target = (w.full_live, w.reg_mask(full_cycle))
    tree_target = (w.full_live, w.reg_mask(tree_path))
    full_rep = C.reset_recovery_report(w, full_target)
    tree_rep = C.reset_recovery_report(w, tree_target)
    full_rep["note"] = (
        "five-site cycle (n=e=5, ten initially live bits): resetting all ten live bits "
        "permits recovery to the organization predicate O in 9 writes, not 10; exact "
        "restoration of the same five-register cycle state costs 10 writes. The n+e "
        "maintenance identity is an exact-restoration identity; predicate recovery has "
        "lower bound n+(n-1)=2n-1.")
    tree_rep["note"] = (
        "spanning-tree realization (e=n-1=4, nine initially live bits): exact restoration "
        "and predicate recovery coincide at 2n-1=9 writes.")
    return {
        "definitions": {
            "reset_cycle": "starting from a goal state s, the adversary resets every bit that "
                           "is live in s at least once, one live bit at a time (cost 0), "
                           "interleaved with constructive install/prop writes (cost 1); a "
                           "reset leaving no live signal enabler is disallowed; repeated "
                           "resets of a bit are omitted because they cannot reduce the "
                           "write count",
            "exact_restoration": "final state equals s; lower bound n+e (all n signal bits "
                               "and e realized registers rewritten after their last reset)",
            "predicate_recovery": "final state satisfies O = all n signal sites live and "
                                 "realized register graph connected; lower bound "
                                 "n+(n-1)=2n-1 when all e>=n-1 realized registers are reset",
            "search": "exact Dijkstra over (live, register, reset_mask) states; writes are "
                     "the cost",
        },
        "cycle5_full_cycle_realization": full_rep,
        "cycle5_spanning_tree_realization": tree_rep,
    }


def complete_graph_witnesses() -> Dict[str, Any]:
    """Constructive witnesses that complete graphs attain the degree-sum bound."""
    def complete(n: int):
        return [(i, j) for i in range(n) for j in range(i + 1, n)]

    k5_2 = [(i, (i + 1) % 5) for i in range(5)]
    k5_3 = k5_2 + [(0, 2), (1, 3), (2, 4)]
    k6_2 = [(i, (i + 1) % 6) for i in range(6)]
    k6_3 = [(i, j) for i in range(3) for j in range(3, 6)]
    k8_2 = [(i, (i + 1) % 8) for i in range(8)]
    k8_3 = [(i, (i + 1) % 8) for i in range(8)] + [(i, i + 4) for i in range(4)]
    out: Dict[str, Any] = {}
    for n, w2, w3 in [(5, k5_2, k5_3), (6, k6_2, k6_3), (8, k8_2, k8_3)]:
        E = [tuple(sorted(e)) for e in complete(n)]
        for kappa, w in [(2, w2), (3, w3)]:
            wn = C.norm_edges(n, w)
            assert all(e in E for e in wn)
            kap = C.vertex_connectivity(n, wn)
            lower = (kappa * n + 1) // 2
            out[f"K{n}_kappa_ge_{kappa}"] = {
                "lower_bound_degree_sum": lower,
                "witness_edges": len(wn),
                "witness_kappa": kap,
                "attains_bound": (len(wn) == lower and kap >= kappa),
                "witness": [list(e) for e in wn],
            }
    return out


# ---------------------------------------------------------------------------
# S5: exact stochastic maintenance chain
# ---------------------------------------------------------------------------

def stochastic_study() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    grid: Dict[str, Any] = {}
    for M in (5, 7, 9, 11, 13, 15):
        for p_str in ("1/4", "1/6", "1/10", "1/20"):
            p = Fraction(p_str)
            t = C.expected_absorption_times(M, p)
            dr = C.expected_drift(M, p)
            kcap = C.capacity_k(p)
            pos = [k for k in range(1, M) if dr[k] > 0]
            zero = [k for k in range(1, M) if dr[k] == 0]
            grid[f"M={M},p={p_str}"] = {
                "M": M,
                "p": p_str,
                "expected_absorption_from_M": frac_str(t[M]),
                "expected_absorption_from_M_float": float(t[M]),
                "log10_expected_absorption_from_M": float(t[M]) if t[M] == 0 else _log10_frac(t[M]),
                "drift_at_M": frac_str(dr[M]),
                "drift_at_M_float": float(dr[M]),
                "drift_at_M_negative": bool(dr[M] < 0),
                "drift_at_M_le_minus_p_to_M": bool(dr[M] <= -(p ** M)),
                "interior_positive_drift_k": pos,
                "interior_zero_drift_k": zero,
                "max_interior_positive_drift_k": max(pos) if pos else None,
                "M_minus_1_le_k_cap": bool(M - 1 <= kcap),
                "all_interior_positive": bool(pos == list(range(1, M))),
                "p_times_M_float": float(p * M),
                "one_step_full_loss_probability_p_to_M": frac_str(C.absorption_accessible_bound(M, p)),
            }
    out["grid"] = grid

    # drift identity and difference checks: interior D(k)=1-pk-p^k (k<M),
    # full-occupancy D(M)=1-pM-p^M-(1-p)^M, with a boundary correction in the
    # last difference; full occupancy is always strictly negative.
    drift_identity_ok = True
    difference_identity_ok = True
    full_occupancy_strictly_negative = True
    bernoulli_bound_ok = True
    for M in (5, 9, 15):
        for p_str in ("1/4", "1/10", "1/20"):
            p = Fraction(p_str)
            dr = C.expected_drift(M, p)
            for k in range(1, M):
                if dr[k] != C.interior_drift_formula(k, p):
                    drift_identity_ok = False
            if dr[M] != C.top_drift_formula(M, p):
                drift_identity_ok = False
            for k in range(1, M - 1):
                if dr[k] - dr[k + 1] != C.drift_difference_formula(k, M, p):
                    difference_identity_ok = False
            if dr[M - 1] - dr[M] != C.drift_difference_formula(M - 1, M, p):
                difference_identity_ok = False
            if not (dr[M] < 0):
                full_occupancy_strictly_negative = False
            if not (dr[M] <= -(p ** M)):
                bernoulli_bound_ok = False
    out["drift_identity"] = {
        "formula_interior": "D(k) = 1 - p*k - p**k for 1 <= k < M",
        "formula_top": "D(M) = 1 - p*M - p**M - (1-p)**M",
        "difference_interior": "D(k) - D(k+1) = p - p**k*(1-p) for 1 <= k <= M-2",
        "difference_boundary": "D(M-1) - D(M) = p - p**(M-1)*(1-p) + (1-p)**M",
        "full_occupancy_strictly_negative": full_occupancy_strictly_negative,
        "bernoulli_bound": "D(M) <= -p**M < 0 for all M >= 1 and 0 < p < 1",
        "bernoulli_bound_verified": bernoulli_bound_ok,
        "difference_verified_exact_on_M_5_9_15": difference_identity_ok,
        "verified_exact_on_M_5_9_15": drift_identity_ok,
    }

    # geometry-irrelevance demonstration: same M => same chain
    out["geometry_irrelevance"] = {
        "statement": "The chain depends on the realized organization only through "
                     "M = number of required live bits (signal sites + realized link "
                     "registers); the supplied graph and the realized diameter do not enter.",
        "M_for_n8_tree_realization": 8 + 7,
        "M_for_n8_complete_diameter1_realization": 8 + 28,
        "M_for_direct_observer_world_max_reachable_live_support": 3,
        "M_for_relay_observer_world_all_live": 5,
    }

    # M = 15 (n=8 tree) vs M = 36 (n=8 complete diameter-1 realization), p = 1/10, 1/20
    exposure = {}
    for p_str in ("1/10", "1/20"):
        p = Fraction(p_str)
        t15 = C.expected_absorption_times(15, p)
        t36 = C.expected_absorption_times(36, p)
        exposure[f"p={p_str}"] = {
            "M_15_expected_absorption": frac_str(t15[15]),
            "M_15_float": float(t15[15]),
            "M_36_expected_absorption_float": float(t36[36]),
            "M_36_expected_absorption_fraction": frac_str(t36[36]),
            "M_36_log10_float": _log10_frac(t36[36]),
            "p_times_M_15": float(p * 15),
            "p_times_M_36": float(p * 36),
        }
    out["maintenance_burden_exposure"] = exposure

    # exact capacity threshold k_cap(p) = max({0} U {k >= 1 : p*k + p**k < 1})
    capacity = {}
    for p_str in ("1/4", "1/6", "1/10", "1/20"):
        p = Fraction(p_str)
        kcap = C.capacity_k(p)
        M_star = kcap + 1
        d_star = C.expected_drift(M_star, p)
        d_over = C.expected_drift(M_star + 1, p)
        # exact check that interior D(k_cap) > 0 and D(k_cap + 1) <= 0
        assert (1 - p * kcap - p ** kcap) > 0
        assert (1 - p * (kcap + 1) - p ** (kcap + 1)) <= 0
        # all non-full states positive exactly when M <= k_cap + 1
        assert all(d_star[k] > 0 for k in range(1, M_star))
        assert d_star[M_star] < 0
        # at M = k_cap + 2 the penultimate interior state is nonpositive;
        # full occupancy remains strictly negative in both cases
        assert d_over[M_star] <= 0
        assert d_over[M_star + 1] < 0
        assert d_star[M_star] <= -(p ** M_star)
        assert d_over[M_star + 1] <= -(p ** (M_star + 1))
        capacity[p_str] = {
            "k_cap": kcap,
            "p_times_k_cap_float": float(p * kcap),
            "drift_formula": "D(k) = 1 - p*k - p**k for 1 <= k < M; k_cap is the largest k >= 1 with D(k) > 0 (0 if p >= 1/2)",
            "full_occupancy_strictly_negative": True,
            "full_occupancy_drift_bound": "D(M) = 1 - p*M - p**M - (1-p)**M <= -p**M < 0 for all M >= 1",
            "all_nonfull_positive_condition": "M <= k_cap + 1, equivalently (M-1)*p + p**(M-1) < 1",
            "highest_positive_drift_state_note": "k = M-1 is the highest state that can have positive drift; k = M always has strictly negative drift",
        }
    out["capacity_threshold"] = capacity

    # Direction illustration: additional registers (larger M) lower the tolerable
    # decay probability p.  At p=1/16, k_cap(1/16)=15, so M=15 has penultimate
    # k=14 with D(14)>0, whereas M=20 has penultimate k=19 with D(19)<0.
    p_ex = Fraction(1, 16)
    kcap_ex = C.capacity_k(p_ex)
    assert kcap_ex == 15
    dr15 = C.expected_drift(15, p_ex)
    dr20 = C.expected_drift(20, p_ex)
    assert dr15[14] > 0 and dr20[19] < 0
    assert dr15[14] == C.interior_drift_formula(14, p_ex)
    assert dr20[19] == C.interior_drift_formula(19, p_ex)
    out["penultimate_direction_example_p_1_16"] = {
        "p": "1/16",
        "k_cap": kcap_ex,
        "threshold_M_all_nonfull_positive": kcap_ex + 1,
        "M_15_tree_e7": {
            "M": 15,
            "n_registers_e": 7,
            "penultimate_k": 14,
            "penultimate_drift": frac_str(dr15[14]),
            "penultimate_drift_float": float(dr15[14]),
            "penultimate_drift_positive": bool(dr15[14] > 0),
            "all_nonfull_positive": all(dr15[k] > 0 for k in range(1, 15)),
        },
        "M_20_wagner_e12": {
            "M": 20,
            "n_registers_e": 12,
            "penultimate_k": 19,
            "penultimate_drift": frac_str(dr20[19]),
            "penultimate_drift_float": float(dr20[19]),
            "penultimate_drift_positive": bool(dr20[19] > 0),
            "all_nonfull_positive": all(dr20[k] > 0 for k in range(1, 20)),
        },
        "more_registers_lowers_tolerable_p": bool(
            dr15[14] > 0 and dr20[19] < 0 and 20 > kcap_ex + 1 >= 15),
        "direction": "larger M (additional realized registers) lowers the decay "
                     "probability p tolerable in the non-full region",
    }

    # threshold location for n=8 realizations: all non-full states positive iff
    # (M-1)*p + p**(M-1) < 1, i.e. p below the root near 1/(M-1), strictly
    # below it (p=1/M passes; p=1/(M-1) fails by exactly one capacity step).
    thresholds = {}
    for label, M in (("tree_e7", 15), ("kappa2_e8", 16),
                     ("diam2_wagner_e12", 20), ("complete_diam1_e28", 36)):
        k_at_1_over_M = C.capacity_k(Fraction(1, M))
        k_at_1_over_M_minus_1 = C.capacity_k(Fraction(1, M - 1))
        assert k_at_1_over_M == M - 1
        assert k_at_1_over_M_minus_1 == M - 2
        thresholds[label] = {
            "M": M,
            "exact_condition_all_nonfull_positive": f"({M - 1})*p + p**{M - 1} < 1",
            "approx_p_threshold": float(Fraction(1, M - 1)),
            "approx_threshold_note": "root of (M-1)*p + p**(M-1) = 1 is slightly below 1/(M-1)",
            "p_eq_1_over_M_k_cap": k_at_1_over_M,
            "p_eq_1_over_M_minus_1_k_cap": k_at_1_over_M_minus_1,
        }
    out["interior_positive_thresholds_n8"] = thresholds

    # lifetime vs M saturation table (strictly increasing, plateau above capacity)
    sat: Dict[str, Any] = {}
    for p_str, Ms in (("1/10", [5, 7, 9, 11, 13, 15, 17, 19, 21, 25, 30, 36]),
                      ("1/20", [5, 7, 9, 11, 13, 15, 17, 19, 21, 25, 30, 36])):
        p = Fraction(p_str)
        prev = None
        rows = []
        for M in Ms:
            t = C.expected_absorption_times(M, p)[M]
            rows.append({
                "M": M,
                "expected_absorption_float": float(t),
                "log10_expected_absorption": _log10_frac(t),
                "strictly_larger_than_previous": None if prev is None else bool(prev < t),
                "expected_absorption_fraction": frac_str(t),
            })
            prev = t
        sat[f"p={p_str}"] = rows
    out["lifetime_vs_M_saturation"] = sat

    # register-cost sensitivity: n=8 realizations and their M = n + e
    reg_cost = {}
    for p_str in ("1/10", "1/20"):
        p = Fraction(p_str)
        row = {}
        for label, M in (("tree_e7", 15), ("kappa2_e8", 16), ("diam2_wagner_e12", 20),
                         ("complete_diam1_e28", 36)):
            t = C.expected_absorption_times(M, p)[M]
            row[label] = {
                "M": M,
                "expected_absorption_float": float(t),
                "log10_expected_absorption": _log10_frac(t),
            }
        reg_cost[p_str] = row
    out["register_cost_sensitivity_n8"] = reg_cost
    return out


def _log10_frac(x: Fraction) -> float:
    import math
    if x == 0:
        return float("-inf")

    def lg_int(s: str) -> float:
        n = len(s)
        if n > 16:
            return math.log10(float(s[:16])) + (n - 16)
        return math.log10(float(s))

    return lg_int(str(x.numerator)) - lg_int(str(x.denominator))


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> Dict[str, Any]:
    os.makedirs(DATA, exist_ok=True)
    specs8 = C.world_specs8()
    specs6 = C.world_specs6()
    specs5 = C.world_specs5()

    struct8 = structural_study(specs8)
    struct6 = structural_study(specs6)
    struct5 = structural_study(specs5)
    endo6 = endogenous_study(specs6)
    endo5 = endogenous_study(specs5)
    layers = layer_separation_study(struct8)
    stoch = stochastic_study()
    complete_witnesses = complete_graph_witnesses()
    break_cex = C.writable_break_counterexample_complete5()
    constructive_dist = constructive_distance_study()
    reset_recovery = reset_recovery_study()

    # compact "headline" summary
    headline = {
        "formation_identity": {
            "statement": "min formation cost from one live seed to all n live and "
                         "realized register graph connected equals 2(n-1) in every "
                         "connected supplied world; goal states at that distance "
                         "equal the number of spanning trees.",
            "n6_min_formation": {k: v["min_formation_cost"] for k, v in endo6.items()},
            "n6_goal_states_at_min": {k: v["goal_states_at_min"] for k, v in endo6.items()},
            "n6_spanning_tree_count": {k: v["spanning_tree_count"] for k, v in endo6.items()},
            "n5_min_formation": {k: v["min_formation_cost"] for k, v in endo5.items()},
            "n5_goal_states_at_min": {k: v["goal_states_at_min"] for k, v in endo5.items()},
            "n5_spanning_tree_count": {k: v["spanning_tree_count"] for k, v in endo5.items()},
        },
        "maintenance_identity": {
            "statement": "Under interleaved single-bit resets with at least one live signal "
                         "enabler remaining: exact restoration of a goal state with e realized "
                         "registers costs exactly n + e constructive writes (each of the n signal "
                         "sites and e realized registers rewritten after its last reset); minimum "
                         "e = n-1 gives 2n-1 (15 at n=8), attained in every connected world. "
                         "Recovery to the organization predicate O instead has lower bound "
                         "n + (n-1) = 2n-1 regardless of e >= n-1 and can be strictly cheaper than "
                         "exact restoration: on the five-site cycle (n=e=5, ten initially live "
                         "bits) exact search gives 10 writes for exact restoration and 9 for O "
                         "recovery (5 signal propagations + 4 register reinstalls). Exact "
                         "restoration and predicate recovery coincide at e = n-1 (spanning tree). "
                         "Simultaneous reset of all live bits leaves no live enabler and is the "
                         "absorbing loss class.",
            "n6_minimum_writes_per_cycle": 2 * 6 - 1,
            "n8_minimum_writes_per_cycle": 2 * 8 - 1,
            "cycle5_exact_restoration_writes": reset_recovery["cycle5_full_cycle_realization"]["exact_restoration_writes"],
            "cycle5_predicate_recovery_writes": reset_recovery["cycle5_full_cycle_realization"]["predicate_recovery_writes"],
            "cycle5_initially_live_bits": reset_recovery["cycle5_full_cycle_realization"]["n_initially_live_bits"],
            "cycle5_exact_restoration_lower_bound": reset_recovery["cycle5_full_cycle_realization"]["exact_restoration_lower_bound"],
            "cycle5_predicate_recovery_lower_bound": reset_recovery["cycle5_full_cycle_realization"]["predicate_recovery_lower_bound"],
        },
        "constructive_distance_brief": {
            "world": constructive_dist["world"],
            "realized_graph_distance_0_to_4": constructive_dist["realized_graph_distance_0_to_4"],
            "frozen_register_prop_distance_0_to_4": constructive_dist["frozen_register_prop_distance_0_to_4"],
            "executable_constructive_distance_0_to_4": constructive_dist["executable_constructive_distance_0_to_4"],
            "executable_constructive_witness_word": constructive_dist["executable_constructive_witness_word"],
            "unique_live_source": constructive_dist["unique_live_source"],
            "frozen_register_prop_equals_source_specific_graph_distance": constructive_dist["frozen_register_prop_equals_source_specific_graph_distance"],
            "executable_constructive_changes_distance_via_install_shortcut": constructive_dist["executable_constructive_changes_distance_via_install_shortcut"],
            "live_source_set_counterexample": {
                "live_sites": constructive_dist["live_source_set_counterexample"]["damaged_state_live_sites"],
                "realized_graph_distance_0_to_4": constructive_dist["live_source_set_counterexample"]["realized_graph_distance_0_to_4"],
                "graph_distance_from_live_source_set_to_4": constructive_dist["live_source_set_counterexample"]["graph_distance_from_live_source_set_to_4"],
                "frozen_register_prop_distance_live_set_to_4": constructive_dist["live_source_set_counterexample"]["frozen_register_prop_distance_live_set_to_4"],
                "executable_constructive_distance_live_set_to_4": constructive_dist["live_source_set_counterexample"]["executable_constructive_distance_live_set_to_4"],
                "executable_constructive_witness_word": constructive_dist["live_source_set_counterexample"]["executable_constructive_witness_word"],
                "frozen_registers_alone_sufficient_for_source_specific_equality": constructive_dist["live_source_set_counterexample"]["frozen_registers_alone_sufficient_for_source_specific_equality"],
            },
            "scope": "D_prop(s,v)=min_{u in L(s)} d_H(u,v); D_cons(s,v)<=D_prop(s,v); "
                     "source-specific equality requires a nearest live source (e.g. L(s)={u0}) "
                     "and no install shortcut; frozen registers alone are insufficient "
                     "(live-source counterexample {0,3} live: graph 0->4=4, prop cost 1 via prop:9:4)",
        },
        "writable_damage_boundary": {
            "summary": "Geometry is not universally idle under writable damage: "
                       "complete5 has two reachable five-register goal states, both "
                       "constructed in exactly 9 events, with repair cost 0 vs 1 after "
                       "breaking supplied edge (3,4) (non-bridge vs bridge). Signal "
                       "kills and canonical spanning-tree realization repairs remain "
                       "geometry-invariant.",
            "complete5_same_cost_break_counterexample": break_cex,
            "kill_costs_geometry_invariant": {
                "n6_single_kill_costs": {k: v["repair_single_kill"]["finite_costs"] for k, v in endo6.items()},
                "n6_pair_kill_costs": {k: v["repair_pair_kill"]["finite_costs"] for k, v in endo6.items()},
                "n6_kill_by_size": {k: {s: v["finite_costs"] for s, v in rec["kill_by_size"].items()}
                                   for k, rec in endo6.items()},
                "n6_kill_all_unreachable": {k: v["kill_all_unreachable"] for k, v in endo6.items()},
            },
            "canonical_tree_single_tree_break_costs": {
                k: v["repair_single_tree_break"]["finite_costs"] for k, v in endo6.items()},
        },
        "diameter_register_frontier_brief": {
            k: {
                "supplied_diameter": v["diameter"],
                "tree_budget_e": 7,
                "diameter_at_tree_budget": v["diameter_at_tree_budget"],
                "min_registers_for_supplied_diameter": v["min_registers_for_supplied_diameter"],
                "min_registers_diameter_le_2": v["min_registers_for_diameter_le_2"],
                "min_registers_diameter_le_3": v["min_registers_for_diameter_le_3"],
                "min_registers_diameter_le_4": v["min_registers_for_diameter_le_4"],
            }
            for k, v in struct8.items()
        },
        "fault_tolerance_registers": {
            k: {
                "kappa_supplied": v["vertex_connectivity"],
                "min_edges_kappa_ge_2": v["min_edges_kappa_ge"]["2"],
                "min_edges_kappa_ge_3": v["min_edges_kappa_ge"]["3"],
            }
            for k, v in struct8.items()
        },
        "layer_separation_brief": {
            "direct_vs_relay_equivalent": layers["direct_vs_relay"]["equivalence"]["equivalent"],
            "direct_vs_relay_relation_size": layers["direct_vs_relay"]["equivalence"]["relation_size"],
            "direct_registers": layers["direct_vs_relay"]["direct"]["n_registers"],
            "relay_registers": layers["direct_vs_relay"]["relay"]["n_registers"],
            "direct_all_live_reachable": layers["direct_vs_relay"]["direct"]["all_live_reachable"],
            "relay_all_live_reachable": layers["direct_vs_relay"]["relay"]["all_live_reachable"],
            "direct_max_reachable_live_bits": layers["direct_vs_relay"]["direct"]["max_reachable_live_bits"],
            "relay_max_reachable_live_bits": layers["direct_vs_relay"]["relay"]["max_reachable_live_bits"],
            "direct_interleaved_cycle_writes_max_support": layers["direct_vs_relay"]["direct"]["maintenance_writes_per_cycle_max_reachable_live_support"],
            "relay_interleaved_cycle_writes_max_support": layers["direct_vs_relay"]["relay"]["maintenance_writes_per_cycle_max_reachable_live_support"],
            "direct_all_live_maintenance_writes": layers["direct_vs_relay"]["direct"]["maintenance_writes_per_cycle_all_live"],
            "relay_all_live_maintenance_writes": layers["direct_vs_relay"]["relay"]["maintenance_writes_per_cycle_all_live"],
            "direct_potential_hop_distance_0_to_2": layers["direct_vs_relay"]["direct"]["potential_hop_distance_0_to_2"],
            "relay_potential_hop_distance_0_to_2": layers["direct_vs_relay"]["relay"]["potential_hop_distance_0_to_2"],
            "direct_executable_propagation_distance_0_to_2": layers["direct_vs_relay"]["direct"]["executable_propagation_distance_0_to_2"],
            "relay_executable_propagation_distance_0_to_2": layers["direct_vs_relay"]["relay"]["executable_propagation_distance_0_to_2"],
            "dead_supplied_potential_hop_distance_0_to_2": layers["supplied_dead_link_unobservable"]["dead_supplied_potential_hop_distance_0_to_2"],
            "dead_supplied_executable_propagation_distance_0_to_2": layers["supplied_dead_link_unobservable"]["dead_supplied_executable_propagation_distance_0_to_2"],
            "same_realized_path_worlds": list(layers["same_realized_path_different_supplied"].keys()),
            "dead_supplied_link_equivalent": layers["supplied_dead_link_unobservable"]["equivalence_reads_0_2"]["equivalent"],
        },
    }

    results: Dict[str, Any] = {
        "meta": {
            "lane": "round3/b_geometry (B6)",
            "governing_vision": "DIRECTION.md",
            "artifact_kind": "exact finite calibration; single-worker unblinded; no priority claim",
            "no_clock": True,
            "no_physical_claim": True,
            "note": "Graphs are declared potential adjacency specializations. "
                    "'Geometry' means declared graph structure or realized register "
                    "structure only; no metric, dimension, curvature, quantum, "
                    "gravity, agency or evolutionary-selection claim is made.",
        },
        "headline": headline,
        "structural8": struct8,
        "structural6": struct6,
        "structural5": struct5,
        "endogenous6": endo6,
        "endogenous5": endo5,
        "layer_separation": layers,
        "stochastic": stoch,
        "complete_graph_witnesses": complete_witnesses,
        "writable_damage_break_counterexample": break_cex,
        "constructive_distance_vs_realized_distance": constructive_dist,
        "reset_recovery_costs": reset_recovery,
    }
    path = os.path.join(DATA, "results.json")
    with open(path, "w") as fh:
        json.dump(jf(results), fh, indent=2, sort_keys=True)
    print(f"wrote {path}")
    print(json.dumps(jf(headline), indent=2, sort_keys=True)[:6000])
    return results


if __name__ == "__main__":
    main()
