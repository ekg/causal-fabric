"""B1 exact study: fixed vs adaptively maintained connectivity at matched cost.

Run:  python3 b1_study.py
Writes b1_results.json in this directory.  All exact values are integer or
Fraction; Fractions are serialized as numerator/denominator strings plus a
display decimal.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
import itertools
import json
import os
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import b1_core as core
import b1_worlds as worlds_mod
from b1_core import (
    N, SITES, PAIRS, ALL_LINKS, World, Costs,
    state_id, unpack, bits_of, popcount, diameter, distance_sum,
    is_org_common, canonical_state_id, canonical_adaptive_topologies,
    org_state_for_links, canonical_fixed_state, enabled_events,
    dijkstra, reachable_states, site_loss_burst, link_loss_event,
    round_cost, automorphisms, vertex_orbits, maps_links, pair_index,
)

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# Exact rational / JSON helpers
# ---------------------------------------------------------------------------

def frac(x: Fraction) -> Dict[str, object]:
    x = Fraction(x)
    return {"num": x.numerator, "den": x.denominator,
            "str": f"{x.numerator}/{x.denominator}", "decimal": float(x)}


def replay(start: int, word: Sequence[Tuple[str, int]], world: World,
           costs: Costs) -> Tuple[int, int, bool]:
    """Replay a word checking each event is enabled; return end, cost, ok."""
    s = start
    total = 0
    for name, c in word:
        evs = enabled_events(s, world, costs)
        match = [nxt for nm, _kind, nxt in evs if nm == name]
        if not match:
            return s, total, False
        s = match[0]
        total += c
    return s, total, True


def event_transition_map(world: World, costs: Costs, state: int):
    return [(name, kind, nxt) for name, kind, nxt in enabled_events(state, world, costs)]


# ---------------------------------------------------------------------------
# Activation and accessibility formulas
# ---------------------------------------------------------------------------

def activation_min(cn: int, cc: int) -> int:
    """Minimum activation cost for all 4 sites given links can be formed: min_r r*cn+(4-r)*cc."""
    return min(r * cn + (N - r) * cc for r in range(1, N + 1))


def min_links_for_target(world: World) -> Optional[int]:
    """Minimum number of simultaneously active allowed links making all-active O.

    Enumerates all subsets of the allowed pair set (at most 64) and checks
    world.is_org on the all-active state.  Returns None if no subset satisfies
    the target, or if the required count exceeds the world's active-link cap.
    """
    allowed = sorted(world.allowed_links)
    best: Optional[int] = None
    for r in range(len(allowed) + 1):
        if world.max_active_links is not None and r > world.max_active_links:
            continue
        for sub in itertools.combinations(allowed, r):
            rm = bits_of(sub)
            if world.is_org((1 << N) - 1, rm):
                if best is None or r < best:
                    best = r
        if best is not None:
            break
    return best


def formula_accessibility(world: World, costs: Costs) -> Optional[int]:
    cn, cf, cc, _cd, _cb = costs
    k = min_links_for_target(world)
    if k is None:
        return None
    return k * cf + activation_min(cn, cc)


# ---------------------------------------------------------------------------
# Accessibility table
# ---------------------------------------------------------------------------

def accessibility_table(worlds: Dict[str, World]) -> Dict[str, object]:
    out: Dict[str, object] = {}
    # Build cap-3 variants as well
    cap = worlds_mod.cap_worlds(3)

    for scenario, costs in worlds_mod.COST_VECTORS.items():
        rows = {}
        for name, w in list(worlds.items()) + list(cap.items()):
            start = state_id(0, 0)
            d, word = dijkstra(w, costs, start, w.is_org)
            formula = formula_accessibility(w, costs)
            row: Dict[str, object] = {
                "dijkstra_cost": d,
                "formula_cost": formula,
                "ok": (d == formula),
                "allowed_links": sorted(w.allowed_links),
                "target": w.target,
                "cap": w.max_active_links,
            }
            if d is not None and word is not None:
                end, total, ok = replay(start, word, w, costs)
                row["word"] = [[nm, c] for nm, c in word]
                row["word_cost_total"] = total
                row["word_end_is_org"] = w.is_org(*unpack(end))
                row["word_replay_ok"] = ok and total == d and w.is_org(*unpack(end))
            else:
                row["word"] = None
            if d is None:
                row["reachable"] = False
            else:
                row["reachable"] = True
            rows[name] = row
        out[scenario] = {"costs": list(costs), "rows": rows}

    # Reachable state counts (constructive-only and full event family)
    counts = {}
    base_costs = worlds_mod.COST_VECTORS["high_nucleation"]
    for name, w in list(worlds.items()) + list(cap.items()):
        counts[name] = {
            "constructive_reachable": len(reachable_states(w, base_costs, 0, constructive_only=True)),
            "full_reachable": len(reachable_states(w, base_costs, 0, constructive_only=False)),
        }
    out["reachable_counts"] = counts
    return out


# ---------------------------------------------------------------------------
# Repair profiles
# ---------------------------------------------------------------------------

def repair_profile(world: World, state: int, costs: Costs) -> Dict[str, object]:
    if not world.is_org(*unpack(state)):
        return {"is_org": False, "site_bursts": None, "link_bursts": None}
    site_rows = []
    for i in SITES:
        damaged, burst = site_loss_burst(state, i, world)
        d, word = dijkstra(world, costs, damaged, world.is_org)
        site_rows.append({
            "site": i,
            "damage_burst_word": burst,
            "damage_burst_event_count": len(burst),
            "repair_cost": d,
            "repair_word": None if word is None else [[nm, c] for nm, c in word],
            "repair_replay_ok": None if word is None else replay(damaged, word, world, costs)[2],
        })
    xm, rm = unpack(state)
    link_rows = []
    for k in sorted(world.allowed_links):
        if not ((rm >> k) & 1):
            continue
        damaged, burst = link_loss_event(state, k)
        d, word = dijkstra(world, costs, damaged, world.is_org)
        link_rows.append({
            "link_index": k,
            "pair": list(PAIRS[k]),
            "damage_word": burst,
            "repair_cost": d,
            "repair_word": None if word is None else [[nm, c] for nm, c in word],
            "repair_replay_ok": None if word is None else replay(damaged, word, world, costs)[2],
        })
    site_costs = [r["repair_cost"] for r in site_rows if r["repair_cost"] is not None]
    link_costs = [r["repair_cost"] for r in link_rows if r["repair_cost"] is not None]
    return {
        "is_org": True,
        "site_bursts": site_rows,
        "link_bursts": link_rows,
        "site_repair_min": min(site_costs) if site_costs else None,
        "site_repair_avg": frac(Fraction(sum(site_costs), len(site_costs))) if site_costs else None,
        "site_repair_max": max(site_costs) if site_costs else None,
        "link_repair_min": min(link_costs) if link_costs else None,
        "link_repair_avg": frac(Fraction(sum(link_costs), len(link_costs))) if link_costs else None,
        "link_repair_max": max(link_costs) if link_costs else None,
        "link_breaks_tolerated_zero_cost": sum(1 for c in link_costs if c == 0),
        "link_breaks_total": len(link_costs),
    }


def repair_tables(worlds: Dict[str, World]) -> Dict[str, object]:
    costs = worlds_mod.COST_VECTORS["high_nucleation"]
    t = world_tables(worlds)
    out: Dict[str, object] = {
        "costs": list(costs),
        "m_min_cn_cc": min(costs[0], costs[2]),
        "profiles": {},
        "viability_by_cost_vector": {},
    }
    # Adaptive canonical topologies
    for label, links in canonical_adaptive_topologies().items():
        st = org_state_for_links(links)
        out["profiles"][f"A::{label}"] = repair_profile(worlds["A"], st, costs)
    # Fixed canonical topologies
    for name in ("F_C4", "F_K4_strict", "F_star0"):
        st = canonical_fixed_state(worlds[name])
        out["profiles"][name] = repair_profile(worlds[name], st, costs)
    # F_K4 common predicate from full6 state
    st_full = canonical_fixed_state(worlds["F_K4_strict"])
    out["profiles"]["F_K4_common::full6"] = repair_profile(worlds["F_K4_common"], st_full, costs)
    # path and matching are not O_common; report geometry/unreachability
    for name in ("F_path0", "F_2K2"):
        st = canonical_fixed_state(worlds[name])
        xm, rm = unpack(st)
        out["profiles"][name] = {
            "is_org": False,
            "diameter": diameter(rm),
            "connected": diameter(rm) is not None,
            "links": sorted(worlds[name].fixed_links),
            "min_cost_to_O_common": dijkstra(worlds[name], costs, state_id(0, 0), worlds[name].is_org)[0],
        }

    # Viability thresholds (minimum per-round repair budget B for every
    # site-loss burst and every single-link break from the canonical state).
    for scenario, cvec in worlds_mod.COST_VECTORS.items():
        rows = {}
        for label, links in canonical_adaptive_topologies().items():
            prof = repair_profile(worlds["A"], org_state_for_links(links), cvec)
            rows[f"A::{label}"] = {
                "site_max": prof["site_repair_max"],
                "link_max": prof["link_repair_max"],
                "viability_threshold_B": max(prof["site_repair_max"], prof["link_repair_max"]),
            }
        for name in ("F_C4", "F_K4_strict", "F_star0"):
            st = canonical_fixed_state(worlds[name])
            prof = repair_profile(worlds[name], st, cvec)
            rows[name] = {
                "site_max": prof["site_repair_max"],
                "link_max": prof["link_repair_max"],
                "viability_threshold_B": max(prof["site_repair_max"], prof["link_repair_max"]),
            }
        prof = repair_profile(worlds["F_K4_common"], st_full, cvec)
        rows["F_K4_common::full6"] = {
            "site_max": prof["site_repair_max"],
            "link_max": prof["link_repair_max"],
            "viability_threshold_B": max(prof["site_repair_max"], prof["link_repair_max"]),
        }
        out["viability_by_cost_vector"][scenario] = {"costs": list(cvec), "rows": rows}

    # Boolean viability grid for the representative cost vector (B = 0..6)
    cvec = worlds_mod.COST_VECTORS["high_nucleation"]
    grid = {}
    for label, links in canonical_adaptive_topologies().items():
        prof = repair_profile(worlds["A"], org_state_for_links(links), cvec)
        th = max(prof["site_repair_max"], prof["link_repair_max"])
        grid[f"A::{label}"] = {str(B): (B >= th) for B in range(0, 8)}
    for name in ("F_C4", "F_K4_strict", "F_star0"):
        prof = repair_profile(worlds[name], canonical_fixed_state(worlds[name]), cvec)
        th = max(prof["site_repair_max"], prof["link_repair_max"])
        grid[name] = {str(B): (B >= th) for B in range(0, 8)}
    prof = repair_profile(worlds["F_K4_common"], st_full, cvec)
    th = max(prof["site_repair_max"], prof["link_repair_max"])
    grid["F_K4_common::full6"] = {str(B): (B >= th) for B in range(0, 8)}
    out["viability_grid_B_0_to_7"] = grid
    return out


# ---------------------------------------------------------------------------
# Topology trade-off table, round-cost identity, rootless enumeration
# ---------------------------------------------------------------------------

def topology_tradeoffs(worlds: Dict[str, World]) -> Dict[str, object]:
    costs = worlds_mod.COST_VECTORS["high_nucleation"]
    rows = {}

    entries = []
    for label, links in canonical_adaptive_topologies().items():
        entries.append((f"A::{label}", worlds["A"], links))
    entries += [
        ("F_C4", worlds["F_C4"], core.ring_links()),
        ("F_star0", worlds["F_star0"], core.star_links(0)),
        ("F_K4_strict", worlds["F_K4_strict"], core.complete_links()),
        ("F_K4_common::full6", worlds["F_K4_common"], core.complete_links()),
        ("F_path0", worlds["F_path0"], core.path_links()),
        ("F_2K2", worlds["F_2K2"], core.matching_links()),
    ]
    for label, w, links in entries:
        rm = bits_of(links)
        xm = (1 << N) - 1
        prof = repair_profile(w, state_id(xm, rm), costs) if w.is_org(xm, rm) else None
        rows[label] = {
            "links": sorted(links),
            "num_links": len(links),
            "degree_sequence_sorted_desc": sorted(
                [sum(1 for k in links if i in PAIRS[k]) for i in SITES], reverse=True),
            "diameter": diameter(rm),
            "distance_sum_S": distance_sum(rm),
            "num_links_plus_S": (len(links) + distance_sum(rm)) if distance_sum(rm) is not None else None,
            "is_org_common": is_org_common(xm, rm),
            "repair": None if prof is None else {
                "site_repair_min": prof["site_repair_min"],
                "site_repair_avg": prof["site_repair_avg"],
                "site_repair_max": prof["site_repair_max"],
                "link_repair_max": prof["link_repair_max"],
                "link_breaks_tolerated_zero_cost": prof["link_breaks_tolerated_zero_cost"],
                "link_breaks_total": prof["link_breaks_total"],
            },
        }

    # Enumerate all 64 realizable link sets: check the |E| + S = 12 identity
    # on every connected diameter<=2 graph and enumerate O_common shapes.
    by_edges: Dict[str, int] = defaultdict(int)
    identity_rows = []
    identity_ok = True
    all_org = []
    for x in range(1 << len(ALL_LINKS)):
        d = diameter(x)
        if d is not None and d <= 2:
            ecount = popcount(x)
            S = distance_sum(x)
            total = ecount + S
            identity_rows.append({"rmask": x, "E": ecount, "S": S, "sum": total})
            by_edges[str(ecount)] += 1
            if total != 12:
                identity_ok = False
            all_org.append(x)
    rows["_identity_E_plus_S_12"] = {
        "verified_all_O_common_subsets": identity_ok,
        "count_O_common_subsets": len(all_org),
        "counts_by_edge_number": dict(sorted(by_edges.items())),
    }

    # Round-cost optimum across all O_common topologies for cost pairs (cm, cc)
    round_rows = {}
    for name, cm, cc in [
        ("maintenance_heavy_cm3_cc1", 3, 1),
        ("communication_heavy_cm1_cc3", 1, 3),
        ("tie_cm2_cc2", 2, 2),
        ("communication_very_heavy_cm1_cc5", 1, 5),
        ("maintenance_very_heavy_cm5_cc1", 5, 1),
    ]:
        vals = []
        for x in all_org:
            rc = round_cost(x, cm, cc)
            vals.append((rc, popcount(x), x))
        mincost = min(v[0] for v in vals)
        opt = [{"E": e, "S": distance_sum(x), "cost": rc}
               for rc, e, x in vals if rc == mincost]
        round_rows[name] = {
            "cm": cm, "cc": cc,
            "min_cost": mincost,
            "optimal_E_values": sorted({o["E"] for o in opt}),
            "num_optimal_subsets": len(opt),
            "ring_C4_cost": round_cost(bits_of(core.ring_links()), cm, cc),
            "star3_cost": round_cost(bits_of(core.star_links(0)), cm, cc),
            "K4_cost": round_cost(bits_of(core.complete_links()), cm, cc),
            "K4minus1_cost": round_cost(bits_of(set(ALL_LINKS) - {pair_index(0, 1)}), cm, cc),
            "star_minus_ring": round_cost(bits_of(core.star_links(0)), cm, cc)
                               - round_cost(bits_of(core.ring_links()), cm, cc),
        }
    rows["_round_cost_optima"] = round_rows

    # Rootless fixed topology enumeration over all 64 allowed-pair sets.
    # Classify allowed sets T by vertex-transitivity, connectedness, and
    # whether T contains an O_common subgraph on all 4 active sites.  Keep
    # ALLOWED link count (len(T)) distinct from ACTIVE link count (subset size
    # actually formed and simultaneously active).
    def min_active_links_O(allowed):
        allowed = sorted(allowed)
        for r in range(0, len(allowed) + 1):
            for sub in itertools.combinations(allowed, r):
                if is_org_common((1 << N) - 1, bits_of(sub)):
                    return r
        return None

    enum_rows = []
    rootless_that_can_O = []
    nonrootless_that_can_O = []
    for x in range(1 << len(ALL_LINKS)):
        T = frozenset(k for k in ALL_LINKS if (x >> k) & 1)
        vt = core.is_vertex_transitive(T)
        connected = diameter(x) is not None if len(T) > 0 else False
        min_active_O = min_active_links_O(T)
        can_O = min_active_O is not None
        row = {"links": sorted(T), "num_links": len(T),
               "allowed_links_count": len(T),
               "min_active_links_to_O_common": min_active_O,
               "vertex_transitive": vt,
               "connected": connected, "can_reach_O_common": can_O,
               "can_reach_O_common_cap3": can_O and min_active_O <= 3}
        enum_rows.append(row)
        if vt and can_O:
            rootless_that_can_O.append(row)
        if (not vt) and can_O:
            nonrootless_that_can_O.append(row)
    rootless_cap3 = [r for r in rootless_that_can_O
                     if r["min_active_links_to_O_common"] <= 3]
    rootless_cap2 = [r for r in rootless_that_can_O
                     if r["min_active_links_to_O_common"] <= 2]
    rootless_allowed_le3 = [r for r in rootless_that_can_O if r["num_links"] <= 3]
    cap3 = worlds_mod.cap_worlds(3)
    rows["_rootless_fixed_enumeration"] = {
        "total_allowed_sets_T": len(enum_rows),
        "rootless_T_that_can_reach_O_common": rootless_that_can_O,
        "rootless_can_reach_O_count": len(rootless_that_can_O),
        "min_allowed_links_rootless_fixed_reaching_O": min(
            (r["num_links"] for r in rootless_that_can_O), default=None),
        "min_active_links_rootless_fixed_reaching_O": min(
            (r["min_active_links_to_O_common"] for r in rootless_that_can_O),
            default=None),
        "min_links_rootless_fixed_reaching_O": min(
            (r["num_links"] for r in rootless_that_can_O), default=None),
        "nonrootless_can_reach_O_count": len(nonrootless_that_can_O),
        "nonrootless_min_links": min(
            (r["num_links"] for r in nonrootless_that_can_O), default=None),
        "rootless_fixed_allowed_le3_can_reach_O": len(rootless_allowed_le3) > 0,
        "cap3_rootless_fixed_can_reach_O": len(rootless_cap3) > 0,
        "cap3_rootless_fixed_reaching_O_count": len(rootless_cap3),
        "cap3_rootless_fixed_reaching_O_allowed_sets": [
            r["links"] for r in rootless_cap3],
        "cap2_rootless_fixed_can_reach_O": len(rootless_cap2) > 0,
        "cap3_adaptive_star_reaches_O": formula_accessibility(cap3["A_cap3"], costs) is not None,
        "cap3_fixed_K4_common_reaches_O": formula_accessibility(
            cap3["F_K4_common_cap3"], costs) is not None,
        "cap3_adaptive_cost": formula_accessibility(cap3["A_cap3"], costs),
        "cap3_fixed_K4_common_cost": formula_accessibility(
            cap3["F_K4_common_cap3"], costs),
    }

    return {"costs_for_repair": list(costs), "rows": rows}


def world_tables(worlds: Dict[str, World]) -> Dict[str, object]:
    return {
        name: {
            "allowed_links": sorted(w.allowed_links),
            "fixed_links": None if w.fixed_links is None else sorted(w.fixed_links),
            "target": w.target,
            "cap": w.max_active_links,
            "rootless_vertex_transitive": w.rootless(),
            "vertex_orbits": [list(o) for o in vertex_orbits(w.allowed_links)],
            "automorphism_count": len(automorphisms(w.allowed_links)),
        }
        for name, w in worlds.items()
    }


# ---------------------------------------------------------------------------
# Symmetry / relabeling checks
# ---------------------------------------------------------------------------

def permute_state(state: int, perm: Sequence[int]) -> int:
    xm, rm = unpack(state)
    nx = 0
    for i in SITES:
        if (xm >> i) & 1:
            nx |= 1 << perm[i]
    nr = 0
    for k in ALL_LINKS:
        if (rm >> k) & 1:
            i, j = PAIRS[k]
            nr |= 1 << pair_index(perm[i], perm[j])
    return state_id(nx, nr)


def symmetry_checks(worlds: Dict[str, World]) -> Dict[str, object]:
    costs = worlds_mod.COST_VECTORS["high_nucleation"]
    out: Dict[str, object] = {}
    A = worlds["A"]
    reach = reachable_states(A, costs, 0, constructive_only=False)
    perms = list(itertools.permutations(SITES))
    ok = True
    checked = 0
    for s in reach:
        xm, rm = unpack(s)
        evs = enabled_events(s, A, costs)
        for p in perms:
            ps = permute_state(s, p)
            mapped_nexts = sorted(permute_state(nxt, p) for _n, _k, nxt in evs)
            ps_events = sorted(nxt for _n, _k, nxt in enabled_events(ps, A, costs))
            checked += len(evs)
            if mapped_nexts != ps_events:
                ok = False
                break
        if not ok:
            break
    out["adaptive_S4_event_equivariance"] = {
        "ok": ok,
        "permutations": len(perms),
        "reachable_states": len(reach),
        "event_images_checked": checked,
    }

    # Automorphism equivariance for fixed worlds (using their own Aut(T))
    fixed_ok = True
    fixed_checked = 0
    for name in ("F_C4", "F_star0", "F_K4_strict", "F_2K2"):
        w = worlds[name]
        aut = automorphisms(w.allowed_links)
        r = reachable_states(w, costs, 0, constructive_only=False)
        for s in r:
            evs = enabled_events(s, w, costs)
            for p in aut:
                ps = permute_state(s, p)
                mapped = sorted(permute_state(nxt, p) for _n, _k, nxt in evs)
                got = sorted(nxt for _n, _k, nxt in enabled_events(ps, w, costs))
                fixed_checked += len(evs)
                if mapped != got:
                    fixed_ok = False
                    break
            if not fixed_ok:
                break
    out["fixed_automorphism_event_equivariance"] = {
        "ok": fixed_ok,
        "event_images_checked": fixed_checked,
    }

    # Relabeling sample: rotate all sites and verify invariant exact observables
    perm = (1, 2, 3, 0)
    inv = {v: i for i, v in enumerate(perm)}
    st = org_state_for_links(core.ring_links())
    prof = repair_profile(worlds["F_C4"], st, costs)
    pst = permute_state(st, perm)
    prof2 = repair_profile(worlds["F_C4"], pst, costs)
    out["relabeling_ring_rotation"] = {
        "perm": list(perm),
        "repair_min_equal": prof["site_repair_min"] == prof2["site_repair_min"],
        "repair_avg_equal": prof["site_repair_avg"] == prof2["site_repair_avg"],
        "repair_max_equal": prof["site_repair_max"] == prof2["site_repair_max"],
        "distance_sum_equal": distance_sum(unpack(st)[1]) == distance_sum(unpack(pst)[1]),
    }
    return out


# ---------------------------------------------------------------------------
# Stochastic lifetime via exact orbit quotient and rational linear solve
# ---------------------------------------------------------------------------

def solve_linear(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    m = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(m):
        piv = None
        for r in range(col, m):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise RuntimeError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        for r in range(m):
            if r != col and M[r][col] != 0:
                fac = M[r][col] / pv
                for c in range(col, m + 1):
                    M[r][c] -= fac * M[col][c]
    return [M[i][m] / M[i][i] for i in range(m)]


class Automaton:
    """Orbit quotient of a world's reachable local-event state graph under Aut(T)."""

    def __init__(self, world: World):
        self.world = world
        self.costs_dummy: Costs = (1, 1, 1, 1, 1)
        start = state_id(0, 0)
        self.reachable = reachable_states(world, self.costs_dummy, start, constructive_only=False)
        groups: Dict[int, List[int]] = defaultdict(list)
        for s in self.reachable:
            xm, rm = unpack(s)
            key = canonical_state_id(xm, rm, world.allowed_links)
            groups[key].append(s)
        self.orbits = groups
        self.keys = sorted(groups.keys())
        self.index = {k: i for i, k in enumerate(self.keys)}
        self.trans: Dict[int, Dict[int, Dict[int, int]]] = {}
        self.total_events: Dict[int, int] = {}
        # Build transitions from canonical reps and verify equitability over all members.
        self.equitable = True
        self.checked_states = 0
        for key in self.keys:
            i = self.index[key]
            rep = key  # canonical image is reachable and in this orbit
            cnt: Dict[int, Dict[int, int]] = defaultdict(lambda: defaultdict(int))
            evs = enabled_events(rep, world, self.costs_dummy)
            for _nm, kind, nxt in evs:
                txm, trm = unpack(nxt)
                tkey = canonical_state_id(txm, trm, world.allowed_links)
                j = self.index[tkey]
                cnt[j][kind] += 1
            self.trans[i] = {j: dict(kinds) for j, kinds in cnt.items()}
            self.total_events[i] = len(evs)
            for s in groups[key]:
                evs2 = enabled_events(s, world, self.costs_dummy)
                cnt2: Dict[int, Dict[int, int]] = defaultdict(lambda: defaultdict(int))
                for _nm, kind, nxt in evs2:
                    txm, trm = unpack(nxt)
                    tkey = canonical_state_id(txm, trm, world.allowed_links)
                    cnt2[self.index[tkey]][kind] += 1
                self.checked_states += 1
                if {j: dict(k) for j, k in cnt2.items()} != self.trans[i] or len(evs2) != self.total_events[i]:
                    self.equitable = False
        self.empty_state = state_id(0, 0)
        self.empty_idx = self.index[canonical_state_id(0, 0, world.allowed_links)]

    def orbit_of(self, state: int) -> int:
        xm, rm = unpack(state)
        return self.index[canonical_state_id(xm, rm, self.world.allowed_links)]

    def solve(self, costs: Costs, rates: Sequence[Fraction]) -> Dict[str, List[Fraction]]:
        """Exact expected events, time and cumulative event cost until zero state."""
        n_orb = len(self.keys)
        # Build rate totals and probability rows.
        A: List[List[Fraction]] = []
        b_steps: List[Fraction] = []
        b_time: List[Fraction] = []
        b_cost: List[Fraction] = []
        for i in range(n_orb):
            row = [Fraction(1 if j == i else 0) for j in range(n_orb)]
            if i == self.empty_idx:
                A.append(row)
                b_steps.append(Fraction(0))
                b_time.append(Fraction(0))
                b_cost.append(Fraction(0))
                continue
            rate_total = Fraction(0)
            rate_to: Dict[int, Fraction] = defaultdict(Fraction)
            cost_rate_total = Fraction(0)
            for j, kinds in self.trans[i].items():
                for kind, cnt_mult in kinds.items():
                    w = Fraction(cnt_mult) * Fraction(rates[kind])
                    rate_total += w
                    rate_to[j] += w
                    cost_rate_total += w * Fraction(costs[kind])
            assert rate_total > 0
            for j, w in rate_to.items():
                row[j] -= w / rate_total
            A.append(row)
            b_steps.append(Fraction(1))
            b_time.append(Fraction(1) / rate_total)
            b_cost.append(cost_rate_total / rate_total)
        V = solve_linear(A, b_steps)
        T = solve_linear(A, b_time)
        W = solve_linear(A, b_cost)
        return {"expected_steps": V, "expected_time": T, "expected_cost": W}


def lifetime_study(worlds: Dict[str, World]) -> Dict[str, object]:
    out: Dict[str, object] = {}
    all6_key = tuple(sorted(ALL_LINKS))
    automata: Dict[tuple, Automaton] = {}

    def get_aut(w: World) -> Automaton:
        key = tuple(sorted(w.allowed_links))
        if key not in automata:
            automata[key] = Automaton(w)
        return automata[key]

    # canonical start states per event-system label
    starts: Dict[str, List[Tuple[str, int]]] = {
        "F_C4": [("ring4", canonical_fixed_state(worlds["F_C4"]))],
        "F_star0": [("star3", canonical_fixed_state(worlds["F_star0"]))],
        "F_path0": [("path3_not_O_common", canonical_fixed_state(worlds["F_path0"]))],
        "F_2K2": [("match2_not_O_common", canonical_fixed_state(worlds["F_2K2"]))],
        "F_K4_strict": [("k4_full6_strict", canonical_fixed_state(worlds["F_K4_strict"]))],
        "F_K4_common": [("star3", org_state_for_links(core.star_links(0))),
                        ("k4_full6", canonical_fixed_state(worlds["F_K4_strict"]))],
    }
    starts["A"] = [(label, org_state_for_links(links))
                   for label, links in canonical_adaptive_topologies().items()]
    # cap-3 adaptive world start
    A_cap3 = worlds_mod.cap_worlds(3)["A_cap3"]
    starts_cap3 = [("A_cap3:star3", org_state_for_links(core.star_links(0)))]

    orbit_info = {}
    for key, aut in ((k, get_aut(worlds[name])) for name, k in [
            ("A", all6_key),
            ("F_C4", tuple(sorted(core.ring_links()))),
            ("F_star0", tuple(sorted(core.star_links(0)))),
            ("F_path0", tuple(sorted(core.path_links()))),
            ("F_2K2", tuple(sorted(core.matching_links()))),
        ]):
        orbit_info[str(key)] = {
            "num_reachable_states": len(aut.reachable),
            "num_orbits": len(aut.keys),
            "equitable_verified_all_states": aut.equitable,
            "checked_states": aut.checked_states,
            "empty_orbit_index": aut.empty_idx,
        }
    orbit_info["A_cap3"] = None  # filled below
    aut_cap3 = Automaton(A_cap3)
    orbit_info["A_cap3"] = {
        "num_reachable_states": len(aut_cap3.reachable),
        "num_orbits": len(aut_cap3.keys),
        "equitable_verified_all_states": aut_cap3.equitable,
        "checked_states": aut_cap3.checked_states,
        "empty_orbit_index": aut_cap3.empty_idx,
    }

    scenarios = {}
    for sc_name, sc in worlds_mod.RATE_SCENARIOS.items():
        costs = tuple(sc["costs"])
        rates = [Fraction(r) for r in sc["rates"]]
        rows = {}
        # shared event-system values: compute once per unique aut
        solved: Dict[tuple, Dict[str, List[Fraction]]] = {}
        for wname in ("A", "F_C4", "F_star0", "F_path0", "F_K4_strict", "F_K4_common", "F_2K2"):
            w = worlds[wname]
            key = tuple(sorted(w.allowed_links))
            if key not in solved:
                solved[key] = get_aut(w).solve(costs, rates)
        solved_cap3 = aut_cap3.solve(costs, rates)

        for wname, lst in starts.items():
            w = worlds[wname]
            aut = get_aut(w)
            sol = solved[tuple(sorted(w.allowed_links))]
            for label, st in lst:
                i = aut.orbit_of(st)
                rows[f"{wname}::{label}"] = {
                    "orbit_index": i,
                    "expected_steps": frac(sol["expected_steps"][i]),
                    "expected_time": frac(sol["expected_time"][i]),
                    "expected_cost": frac(sol["expected_cost"][i]),
                }
        for label, st in starts_cap3:
            i = aut_cap3.orbit_of(st)
            rows[label] = {
                "orbit_index": i,
                "expected_steps": frac(solved_cap3["expected_steps"][i]),
                "expected_time": frac(solved_cap3["expected_time"][i]),
                "expected_cost": frac(solved_cap3["expected_cost"][i]),
            }
        scenarios[sc_name] = {
            "costs": list(costs),
            "rates": [str(r) for r in rates],
            "rows": rows,
        }

    out["orbit_quotients"] = orbit_info
    out["scenarios"] = scenarios
    return out


# ---------------------------------------------------------------------------
# Counterexample / boundary register
# ---------------------------------------------------------------------------

def counterexamples(worlds: Dict[str, World],
                    lifetime_res: Optional[Dict[str, object]] = None) -> List[Dict[str, object]]:
    c1 = worlds_mod.COST_VECTORS["high_nucleation"]  # (10,1,1,5,1)
    # exact values for CE statements
    A_star = org_state_for_links(core.star_links(0))
    ring_rm = bits_of(core.ring_links())
    star_rm = bits_of(core.star_links(0))
    tri_rm = bits_of(core.canonical_adaptive_topologies()["tri_pendant4"])
    k4m1_rm = bits_of(core.canonical_adaptive_topologies()["k4_minus1"])
    k4full_rm = bits_of(core.complete_links())

    prof_star = repair_profile(worlds["A"], A_star, c1)
    prof_ring = repair_profile(worlds["F_C4"], canonical_fixed_state(worlds["F_C4"]), c1)
    prof_A_ring = repair_profile(worlds["A"], state_id((1 << N) - 1, ring_rm), c1)
    prof_tri = repair_profile(worlds["A"], state_id((1 << N) - 1, tri_rm), c1)
    prof_k4m1 = repair_profile(worlds["A"], state_id((1 << N) - 1, k4m1_rm), c1)
    prof_k4full_common = repair_profile(worlds["F_K4_common"], state_id((1 << N) - 1, k4full_rm), c1)
    prof_k4full_strict = repair_profile(worlds["F_K4_strict"], canonical_fixed_state(worlds["F_K4_strict"]), c1)

    def lifetime_step(scenario: str, key: str):
        if lifetime_res is None:
            return None
        return lifetime_res["scenarios"][scenario]["rows"][key]["expected_steps"]["str"]

    def lifetime_decimal(scenario: str, key: str):
        if lifetime_res is None:
            return None
        return lifetime_res["scenarios"][scenario]["rows"][key]["expected_steps"]["decimal"]

    cap3_worlds = worlds_mod.cap_worlds(3)
    cap2_complete = {
        "A_cap2": World("A_cap2", core.complete_links(), fixed_links=None,
                        target="common", max_active_links=2, adaptive=True),
        "F_K4_common_cap2": World("F_K4_common_cap2", core.complete_links(),
                                  fixed_links=None, target="common",
                                  max_active_links=2, adaptive=False),
    }
    cap3_costs = {
        sc_name: {
            name: formula_accessibility(cap3_worlds[name], sc_costs)
            for name in ("A_cap3", "F_K4_common_cap3", "F_C4_cap3",
                         "F_K4_strict_cap3", "F_star0_cap3")
        }
        for sc_name, sc_costs in worlds_mod.COST_VECTORS.items()
    }
    adaptive_star_steps = lifetime_step("high_nucleation", "A::star3")
    fixed_star0_steps = lifetime_step("high_nucleation", "F_star0::star3")
    adaptive_star_dec = lifetime_decimal("high_nucleation", "A::star3")
    fixed_star0_dec = lifetime_decimal("high_nucleation", "F_star0::star3")

    out = [
        {
            "id": "CE1_no_universal_adaptive_benefit",
            "claim": "Adaptive connectivity does not dominate every fixed potentiality at matched memory/budgets.",
            "witness": {
                "A_allowed": sorted(worlds["A"].allowed_links),
                "F_K4_common_allowed": sorted(worlds["F_K4_common"].allowed_links),
                "event_system_identical": worlds["A"].allowed_links == worlds["F_K4_common"].allowed_links
                                          and worlds["A"].target == worlds["F_K4_common"].target,
                "accessibility_high_nucleation_equal": formula_accessibility(worlds["A"], c1)
                                                       == formula_accessibility(worlds["F_K4_common"], c1),
                "accessibility_value": formula_accessibility(worlds["A"], c1),
                "lifetime_star3_A": lifetime_step("high_nucleation", "A::star3"),
                "lifetime_star3_F_K4_common": lifetime_step("high_nucleation", "F_K4_common::star3"),
                "lifetime_star3_equal": (lifetime_step("high_nucleation", "A::star3")
                                         == lifetime_step("high_nucleation", "F_K4_common::star3")),
                "lifetime_k4full_A": lifetime_step("high_nucleation", "A::k4_full6"),
                "lifetime_k4full_F_K4_common": lifetime_step("high_nucleation", "F_K4_common::k4_full6"),
                "lifetime_k4full_equal": (lifetime_step("high_nucleation", "A::k4_full6")
                                          == lifetime_step("high_nucleation", "F_K4_common::k4_full6")),
            },
        },
        {
            "id": "CE2_nonrootless_fixed_star_ties_accessibility_not_lifetime",
            "claim": "A fixed star with a privileged hub ties adaptive accessibility (16) and star repair profile (min 2, avg 5/2, max 4), but NOT lifetime: under the high_nucleation rate process F_star0::star3 has 295.0425 expected events vs 2307.2046 for A::star3, because F_star0 allows only the 3 star pairs while A allows all 6 pairs (fewer enabled formation events and recovery routes).",
            "witness": {
                "adaptive_star_cost": formula_accessibility(worlds["A"], c1),
                "fixed_star0_cost": formula_accessibility(worlds["F_star0"], c1),
                "accessibility_equal": formula_accessibility(worlds["A"], c1) == formula_accessibility(worlds["F_star0"], c1),
                "adaptive_star_repair": {
                    "min": prof_star["site_repair_min"],
                    "avg": prof_star["site_repair_avg"],
                    "max": prof_star["site_repair_max"],
                },
                "fixed_star0_repair": prof_fixed(worlds["F_star0"], c1),
                "repair_profile_equal": (
                    prof_star["site_repair_min"] == prof_fixed(worlds["F_star0"], c1)["min"]
                    and prof_star["site_repair_avg"] == prof_fixed(worlds["F_star0"], c1)["avg"]
                    and prof_star["site_repair_max"] == prof_fixed(worlds["F_star0"], c1)["max"]),
                "adaptive_star_lifetime_steps_high_nucleation": adaptive_star_dec,
                "fixed_star0_lifetime_steps_high_nucleation": fixed_star0_dec,
                "adaptive_star_lifetime_steps_fraction_high_nucleation": adaptive_star_steps,
                "fixed_star0_lifetime_steps_fraction_high_nucleation": fixed_star0_steps,
                "lifetimes_equal": (None if adaptive_star_steps is None or fixed_star0_steps is None
                                    else adaptive_star_steps == fixed_star0_steps),
                "lifetime_ratio_adaptive_over_fixed": (None if adaptive_star_dec is None or fixed_star0_dec is None
                                                        else adaptive_star_dec / fixed_star0_dec),
                "lifetime_explanation": "F_star0 allows only 3 star pairs; A allows all 6 pairs, giving more enabled formation events and recovery routes in the declared lifetime process.",
            },
        },
        {
            "id": "CE3_minimal_star_hurts_when_communication_dominates",
            "claim": "A 3-link self-built star is worse than fixed ring C4 in per-round maintenance+communication cost when cm < cc.",
            "witness": {
                "cm": 1, "cc": 3,
                "star3_round_cost": round_cost(star_rm, 1, 3),
                "ring4_round_cost": round_cost(ring_rm, 1, 3),
                "star_minus_ring": round_cost(star_rm, 1, 3) - round_cost(ring_rm, 1, 3),
                "distance_sum_star": distance_sum(star_rm),
                "distance_sum_ring": distance_sum(ring_rm),
            },
        },
        {
            "id": "CE4_minimal_star_helps_when_maintenance_dominates",
            "claim": "The same self-built star saves per-round cost when link maintenance is more expensive than a communication hop.",
            "witness": {
                "cm": 3, "cc": 1,
                "star3_round_cost": round_cost(star_rm, 3, 1),
                "ring4_round_cost": round_cost(ring_rm, 3, 1),
                "star_minus_ring": round_cost(star_rm, 3, 1) - round_cost(ring_rm, 3, 1),
            },
        },
        {
            "id": "CE5_exact_tie_when_cm_equals_cc",
            "claim": "Every connected diameter<=2 topology on 4 vertices has |E|+S=12, hence identical round cost when cm=cc.",
            "witness": {
                "cm": 2, "cc": 2,
                "star": round_cost(star_rm, 2, 2),
                "ring": round_cost(ring_rm, 2, 2),
                "tri_pendant": round_cost(tri_rm, 2, 2),
                "k4_minus1": round_cost(k4m1_rm, 2, 2),
                "k4_full": round_cost(k4full_rm, 2, 2),
            },
        },
        {
            "id": "CE6_hub_site_loss_worst_case_hurts_adaptive_star",
            "claim": "Under a single-site-loss burst plus incident link breaks, the adaptive star's hub repair cost exceeds the fixed ring's.",
            "witness": {
                "costs": list(c1),
                "star_site_repair_max": prof_star["site_repair_max"],
                "ring_site_repair_max": prof_ring["site_repair_max"],
                "star_avg": prof_star["site_repair_avg"],
                "ring_avg": prof_ring["site_repair_avg"],
                "budget_B": 3,
                "ring_viable_at_B3": prof_ring["site_repair_max"] <= 3,
                "star_viable_at_B3": prof_star["site_repair_max"] <= 3,
            },
        },
        {
            "id": "CE7_equal_link_count_no_scalar_dominance",
            "claim": "At equal 4-link count, diameter 2, distance sum 8 and identical round cost, adaptive tri_pendant4 tolerates one link break at zero cost (adaptive ring4 tolerates none) but has worse site-loss repair average/max (9/4, 3 vs 2, 2) and slightly lower exact rate-weighted lifetime than adaptive ring4 in all four scenarios; no single scalar orders them.",
            "witness": {
                "tri_links_tolerated_zero_cost": prof_tri["link_breaks_tolerated_zero_cost"],
                "tri_links_total": prof_tri["link_breaks_total"],
                "adaptive_ring4_links_tolerated_zero_cost": prof_A_ring["link_breaks_tolerated_zero_cost"],
                "adaptive_ring4_links_total": prof_A_ring["link_breaks_total"],
                "tri_site_repair_avg": prof_tri["site_repair_avg"],
                "tri_site_repair_max": prof_tri["site_repair_max"],
                "adaptive_ring4_site_repair_avg": prof_A_ring["site_repair_avg"],
                "adaptive_ring4_site_repair_max": prof_A_ring["site_repair_max"],
                "tri_degree_sequence": [3, 2, 2, 1],
                "ring_degree_sequence": [2, 2, 2, 2],
                "tri_round_cost_cm1_cc3": round_cost(tri_rm, 1, 3),
                "ring_round_cost_cm1_cc3": round_cost(ring_rm, 1, 3),
                "lifetime_steps_tri_high_nucleation": lifetime_decimal("high_nucleation", "A::tri_pendant4"),
                "lifetime_steps_ring4_high_nucleation": lifetime_decimal("high_nucleation", "A::ring4"),
                "lifetime_tri_minus_ring_high_nucleation": (
                    None if lifetime_decimal("high_nucleation", "A::tri_pendant4") is None
                    else lifetime_decimal("high_nucleation", "A::tri_pendant4")
                    - lifetime_decimal("high_nucleation", "A::ring4")),
                "lifetime_tri_below_ring_all_scenarios": (
                    None if lifetime_res is None else all(
                        lifetime_res["scenarios"][sc]["rows"]["A::tri_pendant4"]["expected_steps"]["num"]
                        * lifetime_res["scenarios"][sc]["rows"]["A::ring4"]["expected_steps"]["den"]
                        < lifetime_res["scenarios"][sc]["rows"]["A::ring4"]["expected_steps"]["num"]
                        * lifetime_res["scenarios"][sc]["rows"]["A::tri_pendant4"]["expected_steps"]["den"]
                        for sc in lifetime_res["scenarios"])),
            },
        },
        {
            "id": "CE13_adaptive_diagonal_helps_site_loss_repair_even_from_ring_state",
            "claim": "From the same all-active 4-link ring state, adaptive formation of a diagonal repairs a site-loss burst in 2 events instead of 3 for fixed C4, by converting the broken ring into a 2-hop star.",
            "witness": {
                "A_ring4_site_repair_costs": [r["repair_cost"] for r in prof_A_ring["site_bursts"]],
                "A_ring4_site_repair_words": [r["repair_word"] for r in prof_A_ring["site_bursts"]],
                "F_C4_site_repair_costs": [r["repair_cost"] for r in prof_ring["site_bursts"]],
                "F_C4_site_repair_words": [r["repair_word"] for r in prof_ring["site_bursts"]],
                "A_ring4_max": prof_A_ring["site_repair_max"],
                "F_C4_max": prof_ring["site_repair_max"],
            },
        },
        {
            "id": "CE8_dense_self_built_redundancy_helps_repair_but_costs_formation",
            "claim": "K4-minus-one tolerates all single-link breaks and has low site repair, but pays more formation and only beats ring in round cost when cm<cc.",
            "witness": {
                "k4m1_site_repair_max": prof_k4m1["site_repair_max"],
                "ring_site_repair_max": prof_ring["site_repair_max"],
                "k4m1_links_tolerated": f"{prof_k4m1['link_breaks_tolerated_zero_cost']}/{prof_k4m1['link_breaks_total']}",
                "k4m1_formation_extra_cf": len(canonical_adaptive_topologies()["k4_minus1"]) - len(core.ring_links()),
                "k4m1_round_minus_ring_cm3_cc1": round_cost(k4m1_rm, 3, 1) - round_cost(ring_rm, 3, 1),
                "k4m1_round_minus_ring_cm1_cc3": round_cost(k4m1_rm, 1, 3) - round_cost(ring_rm, 1, 3),
            },
        },
        {
            "id": "CE9_shape_not_just_link_count",
            "claim": "At equal 3-link count, fixed path P4 is connected but diameter 3 (cannot reach O_common), while star3 reaches O_common with diameter 2.",
            "witness": {
                "path_diameter": diameter(bits_of(core.path_links())),
                "path_reachable_O_common": formula_accessibility(worlds["F_path0"], c1) is not None,
                "star_diameter": diameter(star_rm),
                "star_reachable_O_common": formula_accessibility(worlds["F_star0"], c1) is not None,
            },
        },
        {
            "id": "CE10_rootless_fixed_cap3_boundary",
            "claim": "Allowed links and active links are distinct budgets: no vertex-transitive fixed allowed-link set with <=3 allowed pairs reaches O_common, but under an active-link cap of 3 the rootless fixed world F_K4_common (all 6 pairs allowed, <=3 active) reaches O_common at cost 16 under high_nucleation, identically to A_cap3; F_C4_cap3, F_K4_strict_cap3 and all cap<=2 worlds fail.",
            "witness": {
                "rootless_fixed_labeled_allowed_sets_reaching_O": 4,
                "rootless_fixed_isomorphism_classes": 2,
                "min_allowed_links_rootless_fixed": 4,
                "min_active_links_rootless_fixed": 3,
                "rootless_fixed_topologies": "C4 (4 allowed links, 3 labeled 4-cycles; min 4 active to reach O_common), K4 (6 allowed links; min 3 active to reach O_common)",
                "rootless_fixed_allowed_le3_reaches_O": False,
                "active_cap3_rootless_fixed_reaches_O": True,
                "fixed_K4_common_cap3_reaches_O": cap3_costs["high_nucleation"]["F_K4_common_cap3"] is not None,
                "fixed_K4_common_cap3_cost_high_nucleation": cap3_costs["high_nucleation"]["F_K4_common_cap3"],
                "adaptive_cap3_reaches_O": cap3_costs["high_nucleation"]["A_cap3"] is not None,
                "adaptive_cap3_cost_high_nucleation": cap3_costs["high_nucleation"]["A_cap3"],
                "fixed_K4_common_cap3_equals_adaptive_cap3_cost": (cap3_costs["high_nucleation"]["F_K4_common_cap3"]
                                                                  == cap3_costs["high_nucleation"]["A_cap3"]),
                "fixed_C4_cap3_reaches_O": cap3_costs["high_nucleation"]["F_C4_cap3"] is not None,
                "fixed_K4_strict_cap3_reaches_O": cap3_costs["high_nucleation"]["F_K4_strict_cap3"] is not None,
                "cap2_rootless_fixed_reaches_O": formula_accessibility(cap2_complete["F_K4_common_cap2"], c1) is not None,
                "cap2_adaptive_reaches_O": formula_accessibility(cap2_complete["A_cap2"], c1) is not None,
                "nonrootless_fixed_star_cap3_reaches_O": cap3_costs["high_nucleation"]["F_star0_cap3"] is not None,
                "cap3_costs_by_scenario": cap3_costs,
            },
        },
        {
            "id": "CE11_predicate_matters_fixed_intact_vs_functional",
            "claim": "From the same full K4 state, strict fixed-intact maintenance has higher site-loss repair cost than functional O_common.",
            "witness": {
                "K4_strict_site_repair_max": prof_k4full_strict["site_repair_max"],
                "K4_common_site_repair_max": prof_k4full_common["site_repair_max"],
                "strict_link_breaks_tolerated": prof_k4full_strict["link_breaks_tolerated_zero_cost"],
                "common_link_breaks_tolerated": prof_k4full_common["link_breaks_tolerated_zero_cost"],
            },
        },
        {
            "id": "CE12_no_supplied_structure_zero_step",
            "claim": "The rootless initial state has no organization and every O state requires paying for all sites and links.",
            "witness": {
                "initial_state_id": state_id(0, 0),
                "initial_is_org_common": is_org_common(0, 0),
                "initial_links_active": 0,
                "initial_sites_active": 0,
                "min_links_in_any_O_common": min(popcount(x) for x in range(1 << len(ALL_LINKS))
                                                if is_org_common((1 << N) - 1, x)),
            },
        },
    ]
    return out


def prof_fixed(world: World, costs: Costs) -> Dict[str, object]:
    prof = repair_profile(world, canonical_fixed_state(world), costs)
    return {"min": prof["site_repair_min"], "avg": prof["site_repair_avg"],
            "max": prof["site_repair_max"]}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    worlds = worlds_mod.worlds()
    results: Dict[str, object] = {
        "schema": "b1_fixed_vs_adaptive_connectivity_v1",
        "governing_vision": "DIRECTION.md",
        "scope": {
            "n_sites": N,
            "state_space": "binary site activity x six binary link registers",
            "no_clock_metric_lattice": True,
            "one_site_write": True,
            "finite_exact_only": True,
            "physical_or_quantum_claim": "none",
            "memory_structure": "same 6 link registers in every world",
            "initial_state": "all sites vacant, all links off (no supplied structure)",
        },
        "matched_budgets": worlds_mod.matched_budget_statement(),
        "worlds": world_tables(worlds),
        "accessibility": accessibility_table(worlds),
        "repair": repair_tables(worlds),
        "topology_tradeoffs": topology_tradeoffs(worlds),
        "symmetry_checks": symmetry_checks(worlds),
        "lifetime": lifetime_study(worlds),
        "counterexamples": [],
    }
    results["counterexamples"] = counterexamples(worlds, results["lifetime"])
    results.update({
        "definitions": {
            "O_common": "all 4 sites active AND active-link graph connected with diameter <= 2",
            "O_fixed_intact": "O_common AND all declared fixed links active",
            "site_loss_burst": "one damage(site) event plus one break(link) event per incident active link (each event one-site-write)",
            "link_loss": "one break(link) event",
            "expected_steps": "exact expected number of events to first all-vacant/all-links-off state under declared rate-weighted embedded chain, empty state treated as absorbing measurement boundary",
            "expected_time": "exact expected continuous time to that boundary for the declared rates",
            "expected_cost": "exact expected cumulative declared event cost to that boundary",
        },
    })
    # add exact max-topology costs for path/matching controls
    cvec = worlds_mod.COST_VECTORS["high_nucleation"]
    controls = {}
    for name in ("F_path0", "F_2K2"):
        w = worlds[name]
        st_target = org_state_for_links(w.fixed_links)
        d, word = dijkstra(w, cvec, state_id(0, 0),
                           lambda xm, rm, w=w: xm == (1 << N) - 1 and (rm & bits_of(w.fixed_links)) == bits_of(w.fixed_links))
        controls[name] = {
            "max_topology_state_is_O_common": is_org_common(*unpack(st_target)),
            "min_cost_to_max_topology": d,
            "word": None if word is None else [[nm, c] for nm, c in word],
        }
    results["topology_deficient_controls"] = controls

    out_path = os.path.join(HERE, "b1_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote", out_path)
    print("worlds", len(worlds), "counterexamples", len(results["counterexamples"]))


if __name__ == "__main__":
    main()
