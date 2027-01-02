#!/usr/bin/env python3
"""W11-A constructive worlds lab (stdlib only, deterministic).

Asynchronous local consumptive reaction/assembly worlds on finite causal fabrics.
No global clock, scheduler, or designated persistent module is part of the model:
a world is (carrier graph, fixed local rule set, initial token multiset); a run is
any maximal sequence of enabled local reaction events.  The lab enumerates exact
finite state/transition graphs and maximal-run distributions, plus explicit
token-provenance runs for causal reach/cost and a declared exogenous token-species
relabeling control (not a rule-instance world; does not conserve mass).
"""

from collections import Counter, deque
from functools import lru_cache
import hashlib
import json
import os
import random

SPECIES = ("F", "A", "C", "D", "T")
F, A, C, D, T = range(5)

# Fixed local rules of the positive world (positive family).  Site rules 1-4 act
# on one site; edge rule 5 acts on an oriented carrier edge (u -> v).  No rule
# names a module, site, pattern or target object: all are uniform local reactions.
POSITIVE_RULES = (
    "R1 site: A + F -> 2A",
    "R2 site: 2A -> A + C",
    "R3 site: 2C -> D",
    "R4 site: C + D -> T",
    "R5 edge u->v: 2A_u + F_u -> A_u + A_v + C_u",
)
TOWER_RULES = (
    "T1 site: A + F -> A + C",
    "T2 site: 2C -> D",
    "T3 site: C + D -> T",
)
HARDENED_RULES = (
    "H1 site: F -> C  (F interpreted as supplied spare stock)",
    "H2 site: 2C -> D",
    "H3 site: C + D -> T",
)
# Exogenous token-relabeling control (NOT a rule-instance world and NOT a noisy
# variant of the positive rules): at each step one token at a random site is
# relabeled to a uniformly random different species (seeded). Token count is
# fixed but the declared mass weight F=1,A=1,C=1,D=2,T=3 is not conserved.
MASS_WEIGHT = (1, 1, 1, 2, 3)
NOISE_STEPS = 200
NOISE_SEEDS = list(range(1, 21))


def cycle_edges(n):
    if n == 2:
        return [(0, 1)]
    return [(i, (i + 1) % n) for i in range(n)]


def path_edges(n):
    return [(i, i + 1) for i in range(n - 1)]


def star_edges(leaves):
    return [(0, i) for i in range(1, leaves + 1)]


def initial_positive(n, m):
    """All sites seeded with one active unit A and m units of food F; no C/D/T."""
    return tuple((m, 1, 0, 0, 0) for _ in range(n))


def enabled_events(state, edges, ruleset="positive"):
    """Return list of (event_label, next_state) for all enabled local events."""
    n = len(state)
    out = []
    for v in range(n):
        f, a, c, d, t = state[v]
        if ruleset == "positive":
            if a >= 1 and f >= 1:  # R1
                ns = list(state)
                ns[v] = (f - 1, a + 1, c, d, t)
                out.append((("R1", v), tuple(ns)))
            if a >= 2:  # R2
                ns = list(state)
                ns[v] = (f, a - 1, c + 1, d, t)
                out.append((("R2", v), tuple(ns)))
            if c >= 2:  # R3
                ns = list(state)
                ns[v] = (f, a, c - 2, d + 1, t)
                out.append((("R3", v), tuple(ns)))
            if c >= 1 and d >= 1:  # R4
                ns = list(state)
                ns[v] = (f, a, c - 1, d - 1, t + 1)
                out.append((("R4", v), tuple(ns)))
        elif ruleset == "tower":
            if a >= 1 and f >= 1:  # T1 (A unchanged, net C+1)
                ns = list(state)
                ns[v] = (f - 1, a, c + 1, d, t)
                out.append((("T1", v), tuple(ns)))
            if c >= 2:  # T2
                ns = list(state)
                ns[v] = (f, a, c - 2, d + 1, t)
                out.append((("T2", v), tuple(ns)))
            if c >= 1 and d >= 1:  # T3
                ns = list(state)
                ns[v] = (f, a, c - 1, d - 1, t + 1)
                out.append((("T3", v), tuple(ns)))
        elif ruleset == "hardened":
            if f >= 1:  # H1 spare -> C
                ns = list(state)
                ns[v] = (f - 1, a, c + 1, d, t)
                out.append((("H1", v), tuple(ns)))
            if c >= 2:  # H2
                ns = list(state)
                ns[v] = (f, a, c - 2, d + 1, t)
                out.append((("H2", v), tuple(ns)))
            if c >= 1 and d >= 1:  # H3
                ns = list(state)
                ns[v] = (f, a, c - 1, d - 1, t + 1)
                out.append((("H3", v), tuple(ns)))
        else:
            raise ValueError(ruleset)
    if ruleset == "positive":
        for u, v in edges:
            for src, dst in ((u, v), (v, u)):
                fs, asrc, cs, ds, ts = state[src]
                fd, adst, cd, dd, td = state[dst]
                if asrc >= 2 and fs >= 1:  # R5
                    ns = list(state)
                    ns[src] = (fs - 1, asrc - 1, cs + 1, ds, ts)
                    ns[dst] = (fd, adst + 1, cd, dd, td)
                    out.append((("R5", src, dst), tuple(ns)))
    # de-duplicate identical (label, next_state)
    seen = set()
    uniq = []
    for lab, ns in out:
        key = (lab, ns)
        if key not in seen:
            seen.add(key)
            uniq.append((lab, ns))
    return uniq


def state_mass(state):
    """Conserved mass: F=1, A=1, C=1, D=2, T=3."""
    return sum(f + a + c + 2 * d + 3 * t for f, a, c, d, t in state)


def structural_mass(state):
    return sum(c + 2 * d + 3 * t for f, a, c, d, t in state)


def site_structural_mass(site):
    f, a, c, d, t = site
    return c + 2 * d + 3 * t


def org(state):
    """Positive-family organization predicate (global, interface-basis relative).

    All sites retain the active type A; every site carries some structural unit
    (C/D/T) at the declared structural interface basis; at least one assembled
    token (D or T) exists somewhere.  Not a single scalar.
    """
    return (
        all(s[1] >= 1 for s in state)
        and all(site_structural_mass(s) >= 1 for s in state)
        and any(s[3] + s[4] >= 1 for s in state)
    )


def structural_org(state):
    """Structure-only predicate used for hardened/static structural comparison."""
    return all(site_structural_mass(s) >= 1 for s in state) and any(
        s[3] + s[4] >= 1 for s in state
    )


def potential(state):
    """Lexicographic termination measure (F_total, A_total, C+D+T total)."""
    ft = sum(s[0] for s in state)
    at = sum(s[1] for s in state)
    nt = sum(s[2] + s[3] + s[4] for s in state)
    return (ft, at, nt)


def enumerate_world(init, edges, ruleset="positive"):
    """Enumerate all reachable states and transitions."""
    seen = {init}
    q = deque([init])
    adj = {}
    while q:
        s = q.popleft()
        tr = enabled_events(s, edges, ruleset)
        adj[s] = tr
        for _lab, ns in tr:
            if ns not in seen:
                seen.add(ns)
                q.append(ns)
    return seen, adj


def terminal_summary(init, edges, ruleset="positive", dt_org=None):
    """Exact terminal states and maximal-run counts (DP on the acyclic state graph)."""
    if dt_org is None:
        dt_org = org
    seen, adj = enumerate_world(init, edges, ruleset)
    terminals = [s for s in seen if not adj[s]]

    @lru_cache(maxsize=None)
    def run_dist(s):
        if not adj[s]:
            return ((s, 1),)
        acc = Counter()
        for _lab, ns in adj[s]:
            for t, k in run_dist(ns):
                acc[t] += k
        return tuple(sorted(acc.items(), key=lambda kv: repr(kv[0])))

    dist = dict(run_dist(init))
    total_runs = sum(dist.values())
    rows = []
    for st in sorted(terminals, key=repr):
        sites = [list(x) for x in st]
        sm = structural_mass(st)
        assembled = sum(x[3] + x[4] for x in st)
        types_present = [
            SPECIES[i] for i in (C, D, T) if any(x[i] > 0 for x in st)
        ]
        max_level = 0
        if any(x[2] > 0 for x in st):
            max_level = 1
        if any(x[3] > 0 for x in st):
            max_level = 2
        if any(x[4] > 0 for x in st):
            max_level = 3
        rows.append(
            {
                "state": sites,
                "runs": dist.get(st, 0),
                "S": sm,
                "site_S": [site_structural_mass(x) for x in st],
                "assembled": assembled,
                "types_present": types_present,
                "max_level": max_level,
                "org": bool(dt_org(st)),
            }
        )
    org_runs = sum(r["runs"] for r in rows if r["org"])
    org_terms = sum(1 for r in rows if r["org"])
    return {
        "n_states": len(seen),
        "n_terminals": len(terminals),
        "total_runs": total_runs,
        "org_runs": org_runs,
        "org_terminals": org_terms,
        "terminal_rows": rows,
        "_seen": seen,
        "_adj": adj,
        "_dist": dist,
    }


def invariant_checks(init, edges, ruleset="positive", all_sites_active=False):
    """Check mass conservation, lexicographic termination, A lower bound."""
    seen, adj = enumerate_world(init, edges, ruleset)
    mass_ok = True
    potential_ok = True
    active_ok = True
    for s in seen:
        m0 = state_mass(s)
        p0 = potential(s)
        if all_sites_active and not all(x[1] >= 1 for x in s):
            active_ok = False
        for _lab, ns in adj[s]:
            if state_mass(ns) != m0:
                mass_ok = False
            if not (potential(ns) < p0):
                potential_ok = False
    return {
        "states_checked": len(seen),
        "mass_conserved": mass_ok,
        "potential_strictly_decreasing": potential_ok,
        "all_sites_A_at_least_1": active_ok,
    }


def active_flux_summary(init, edges, ruleset):
    """Count transitions by net change in total A count (active-pool turnover)."""
    seen, adj = enumerate_world(init, edges, ruleset)
    deltas = Counter()
    for st in seen:
        a0 = sum(x[1] for x in st)
        for _lab, ns in adj[st]:
            deltas[sum(x[1] for x in ns) - a0] += 1
    return {
        "net_A_delta_histogram": {str(k): v for k, v in sorted(deltas.items())},
        "has_positive_flux": any(k > 0 for k in deltas),
        "has_negative_flux": any(k < 0 for k in deltas),
        "all_transitions_zero_flux": all(k == 0 for k in deltas),
    }

def min_events_to(init, edges, pred, ruleset="positive", max_states=200000):
    """Breadth-first minimum number of events to reach pred (None if unreachable)."""
    if pred(init):
        return 0
    q = deque([(init, 0)])
    seen = {init}
    while q:
        s, dist = q.popleft()
        if dist >= 20:
            continue
        for _lab, ns in enabled_events(s, edges, ruleset):
            if ns in seen:
                continue
            if pred(ns):
                return dist + 1
            seen.add(ns)
            if len(seen) <= max_states:
                q.append((ns, dist + 1))
    return None


def _damage(state, v, kind):
    st = list(state)
    f, a, c, d, t = st[v]
    if kind == "del_D":
        st[v] = (f, a, c, d - 1, t)
    elif kind == "clear_struct":
        st[v] = (f, a, 0, 0, 0)
    elif kind == "del_A":
        st[v] = (f, 0, c, d, t)
    else:
        raise ValueError(kind)
    return tuple(st)


def repair_row(init, edges, ruleset, v=0, mid=None, dmg_org=None):
    if dmg_org is None:
        dmg_org = org
    seen, _adj = enumerate_world(init, edges, ruleset)
    out = {
        "mid_reachable": mid in seen,
        "mid_org": bool(dmg_org(mid)),
    }
    for kind in ("del_D", "clear_struct", "del_A"):
        state_after = _damage(mid, v, kind)
        summary = terminal_summary(state_after, edges, ruleset, dt_org=dmg_org)
        out[kind] = {
            "damaged_state": [list(x) for x in state_after],
            "org_immediate": bool(dmg_org(state_after)),
            "min_events_to_org": min_events_to(
                state_after, edges, dmg_org, ruleset
            ),
            "runs_total": summary["total_runs"],
            "org_runs": summary["org_runs"],
            "org_terminals": summary["org_terminals"],
            "n_terminals": summary["n_terminals"],
            "repair_fraction": (
                summary["org_runs"] / summary["total_runs"]
                if summary["total_runs"]
                else None
            ),
        }
    return out


def noise_world_run(seed, n=2, m=3, steps=NOISE_STEPS):
    """Seeded non-specific token-species rewrite noise; no productive rules."""
    rng = random.Random(seed)
    tokens = []
    for v in range(n):
        tokens.append([v, A])
        for _ in range(m):
            tokens.append([v, F])
    org_steps = 0
    episodes = 0
    spell = 0
    max_spell = 0
    prev = False
    last_state = None
    initial_mass = sum(MASS_WEIGHT[sp] for _v, sp in tokens)
    current_mass = initial_mass
    min_mass = max_mass = initial_mass
    max_abs_drift = 0
    for _t in range(steps):
        i = rng.randrange(len(tokens))
        v, sp = tokens[i]
        tokens[i][1] = rng.choice([x for x in range(5) if x != sp])
        current_mass = sum(MASS_WEIGHT[ss] for _vv, ss in tokens)
        min_mass = min(min_mass, current_mass)
        max_mass = max(max_mass, current_mass)
        max_abs_drift = max(max_abs_drift, abs(current_mass - initial_mass))
        st = [[0] * 5 for _ in range(n)]
        for vv, ss in tokens:
            st[vv][ss] += 1
        last_state = tuple(tuple(x) for x in st)
        o = org(last_state)
        if o:
            org_steps += 1
            spell += 1
            max_spell = max(max_spell, spell)
        else:
            spell = 0
        if o and not prev:
            episodes += 1
        prev = o
    return {
        "seed": seed,
        "org_steps": org_steps,
        "org_fraction": org_steps / steps,
        "episodes": episodes,
        "max_org_spell": max_spell,
        "final_org": bool(org(last_state)),
        "initial_mass": initial_mass,
        "final_mass": current_mass,
        "min_mass": min_mass,
        "max_mass": max_mass,
        "max_abs_mass_drift": max_abs_drift,
    }


def noise_ensemble():
    rows = [noise_world_run(s) for s in NOISE_SEEDS]
    return {
        "declared_process": "exogenous token-species relabeling; not a rule-instance world; token count fixed, declared mass not conserved",
        "steps": NOISE_STEPS,
        "seeds": NOISE_SEEDS,
        "rows": rows,
        "org_fraction_min": min(r["org_fraction"] for r in rows),
        "org_fraction_max": max(r["org_fraction"] for r in rows),
        "max_org_spell_observed": max(r["max_org_spell"] for r in rows),
        "episodes_min": min(r["episodes"] for r in rows),
        "episodes_max": max(r["episodes"] for r in rows),
        "seeds_with_sustained_last_half": sum(
            1 for r in rows if r["max_org_spell"] >= NOISE_STEPS // 2
        ),
        "initial_mass_common": rows[0]["initial_mass"] if rows else None,
        "mass_min_overall": min(r["min_mass"] for r in rows),
        "mass_max_overall": max(r["max_mass"] for r in rows),
        "max_abs_mass_drift_overall": max(r["max_abs_mass_drift"] for r in rows),
        "mass_conserved": all(r["min_mass"] == r["initial_mass"] == r["max_mass"] for r in rows),
    }


class ProvenanceSim:
    """Simpler token provenance simulator (explicit ids, producer map)."""

    def __init__(self, init_tokens):
        self.tokens = {}
        self.producer = {}
        self.next_id = 0
        self.events = []
        for site, sp in init_tokens:
            tid = self.next_id
            self.next_id += 1
            self.tokens[tid] = (site, sp)
            self.producer[tid] = None

    def take(self, site, sp, count):
        ids = [tid for tid in sorted(self.tokens) if self.tokens[tid] == (site, sp)][:count]
        assert len(ids) == count, (site, sp, count, ids)
        for tid in ids:
            del self.tokens[tid]
        return ids

    def event(self, rule, label, inputs, outputs):
        eid = len(self.events)
        consumed = []
        for site, sp, count in inputs:
            consumed.extend(self.take(site, sp, count))
        preds = sorted({self.producer[tid] for tid in consumed if self.producer[tid] is not None})
        depth = 0 if not preds else 1 + max(self.events[p]["depth"] for p in preds)
        produced = []
        for site, sp, count in outputs:
            for _ in range(count):
                tid = self.next_id
                self.next_id += 1
                self.tokens[tid] = (site, sp)
                self.producer[tid] = eid
                produced.append(tid)
        ev = {
            "id": eid, "rule": rule, "label": label, "inputs": consumed,
            "outputs": produced, "pred_events": preds, "depth": depth,
        }
        self.events.append(ev)
        return eid

    def token_at(self, site, sp):
        return [tid for tid in sorted(self.tokens) if self.tokens[tid] == (site, sp)]


def colonize_path(food=4):
    """Explicit colonizing run on path P4, one initial A at site 0."""
    n = 4
    init = [(0, A)] + [(v, F) for v in range(n) for _ in range(food)]
    sim = ProvenanceSim(init)
    delivery = {}
    for d in range(n - 1):
        sim.event("R1", f"R1@{d}", [(d, A, 1), (d, F, 1)], [(d, A, 2)])
        sim.event(
            "R5", f"R5 {d}->{d+1}",
            [(d, A, 2), (d, F, 1)],
            [(d, A, 1), (d, C, 1), (d + 1, A, 1)],
        )
        tid = sim.token_at(d + 1, A)[0]
        prod = sim.producer[tid]
        delivery[d + 1] = {
            "delivery_event": prod,
            "causal_depth": sim.events[prod]["depth"],
            "events_so_far": len(sim.events),
            "food_consumed": len(sim.events),  # each event consumes exactly one F
            "carrier_distance": d + 1,
        }
    return {
        "carrier": "path P4, single initial A at site 0, food=4 per site",
        "deliveries": delivery,
        "event_depths": [e["depth"] for e in sim.events],
        "events": [{"id": e["id"], "rule": e["rule"], "depth": e["depth"],
                    "pred_events": e["pred_events"]} for e in sim.events],
        "invariant_causal_depth_2d_minus_1": all(
            delivery[d]["causal_depth"] == 2 * d - 1 for d in delivery
        ),
        "food_cost_equals_2d": all(
            delivery[d]["food_consumed"] == 2 * d for d in delivery
        ),
    }


def colonize_star(leaves=3, food_center=6, food_leaf=0):
    """Explicit colonizing run on star K_{1,3}, single initial A at center."""
    init = [(0, A)] + [(0, F) for _ in range(food_center)]
    for lf in range(1, leaves + 1):
        init += [(lf, F) for _ in range(food_leaf)]
    sim = ProvenanceSim(init)
    delivery = {}
    for lf in range(1, leaves + 1):
        sim.event("R1", "R1@0", [(0, A, 1), (0, F, 1)], [(0, A, 2)])
        sim.event(
            "R5", f"R5 0->{lf}",
            [(0, A, 2), (0, F, 1)],
            [(0, A, 1), (0, C, 1), (lf, A, 1)],
        )
        tid = sim.token_at(lf, A)[0]
        prod = sim.producer[tid]
        delivery[lf] = {
            "delivery_event": prod,
            "causal_depth": sim.events[prod]["depth"],
            "events_so_far": len(sim.events),
            "food_consumed": len(sim.events),
            "carrier_distance": 1,
        }
    return {
        "carrier": "star K1,3, single initial A at center, food_center=6",
        "deliveries": delivery,
        "event_depths": [e["depth"] for e in sim.events],
        "max_causal_depth": max(e["depth"] for e in sim.events),
        "events": [{"id": e["id"], "rule": e["rule"], "depth": e["depth"],
                    "pred_events": e["pred_events"]} for e in sim.events],
    }


def build_results():
    results = {
        "model": {
            "species": list(SPECIES),
            "mass_weights": {"F": 1, "A": 1, "C": 1, "D": 2, "T": 3},
            "positive_rules": list(POSITIVE_RULES),
            "tower_rules": list(TOWER_RULES),
            "hardened_rules": list(HARDENED_RULES),
            "org_definition": (
                "all sites A>=1; all sites structural_mass(C+2D+3T)>=1; "
                "at least one assembled token D or T"
            ),
            "interface_basis": {
                "structural_types": ["C", "D", "T"],
                "assembled_types": ["D", "T"],
                "levels": {"C": 1, "D": 2, "T": 3},
            },
            "supporter_budget_positive": (
                "initial tokens only: n active seeds A=1 per site plus n*m food F; "
                "rules fixed and uniform (5 local rules); no C/D/T initial and no "
                "site-specific or module-specific rule"
            ),
            "semantics": (
                "asynchronous consumptive local reaction events on sites/oriented "
                "edges; every maximal finite event sequence is an admissible run; "
                "no global clock, scheduler, designated module or metric"
            ),
        },
        "positive_family": [],
    }

    family_rows = [
        ("P2_m2", 2, 2, path_edges(2)),
        ("P2_m3", 2, 3, path_edges(2)),
        ("P2_m4", 2, 4, path_edges(2)),
        ("P2_m5", 2, 5, path_edges(2)),
        ("C3_m2", 3, 2, cycle_edges(3)),
        ("C3_m3", 3, 3, cycle_edges(3)),
        ("P3_m2", 3, 2, path_edges(3)),
    ]
    for name, n, m, edges in family_rows:
        init = initial_positive(n, m)
        M = n * m
        inv = invariant_checks(init, edges, "positive", all_sites_active=True)
        summ = terminal_summary(init, edges, "positive", dt_org=org)
        rows = summ["terminal_rows"]
        all_org = all(r["org"] for r in rows)
        all_term_inv = all(
            all(x[0] == 0 and x[1] == 1 for x in r["state"])
            and r["S"] == M
            for r in rows
        )
        assembled_vals = sorted({r["assembled"] for r in rows})
        max_levels = sorted({r["max_level"] for r in rows})
        types_count_vals = sorted({len(r["types_present"]) for r in rows})
        results["positive_family"].append(
            {
                "name": name,
                "n_sites": n,
                "m_food_per_site": m,
                "M_total_food": M,
                "edges": [list(e) for e in edges],
                "initial_state": [list(x) for x in init],
                "initial_org": bool(org(init)),
                "supporter_budget_tokens": n + M,
                "terminal_structural_mass_ratio_to_budget": M / (n + M),
                "invariants": inv,
                "all_terminals_org": all_org,
                "all_terminals_F0_A1_S_eq_M": all_term_inv,
                "n_states": summ["n_states"],
                "n_terminals": summ["n_terminals"],
                "total_maximal_runs": summ["total_runs"],
                "org_runs": summ["org_runs"],
                "assembled_values": assembled_vals,
                "max_level_values": max_levels,
                "types_present_count_values": types_count_vals,
                "terminal_rows": rows,
            }
        )

    # repairs and damage (mid state reached by explicit prefix R1,R2,R1,R2,R3 at each site)
    repair = {}
    for name, n, edges in [("P2", 2, path_edges(2)), ("C3", 3, cycle_edges(3))]:
        m = 4
        init = initial_positive(n, m)
        mid = tuple((2, 1, 0, 1, 0) for _ in range(n))
        repair[name] = repair_row(init, edges, "positive", v=0, mid=mid)
        # explicit canonical prefix witness for mid reachability
        repair[name]["prefix_rules"] = ["R1", "R2", "R1", "R2", "R3", "each site"]
    results["repair_positive"] = repair

    # controls
    controls = {}
    # dead: positive rules, no A seed
    dead_init = tuple((3, 0, 0, 0, 0) for _ in range(2))
    dead_edges = path_edges(2)
    dead_summ = terminal_summary(dead_init, dead_edges, "positive", dt_org=org)
    controls["dead"] = {
        "init": [list(x) for x in dead_init],
        "initial_org": bool(org(dead_init)),
        "n_states": dead_summ["n_states"],
        "total_runs": dead_summ["total_runs"],
        "org_runs": dead_summ["org_runs"],
        "events_enabled": len(enabled_events(dead_init, dead_edges, "positive")),
        "terminal_rows": dead_summ["terminal_rows"],
    }

    # static: terminal structural config pre-supplied, no food, A present
    static_init = tuple((0, 1, 0, 1, 0) for _ in range(2))
    static_summ = terminal_summary(static_init, dead_edges, "positive", dt_org=org)
    static_repair = repair_row(static_init, dead_edges, "positive", v=0, mid=static_init)
    controls["static"] = {
        "init": [list(x) for x in static_init],
        "initial_org": bool(org(static_init)),
        "n_states": static_summ["n_states"],
        "total_runs": static_summ["total_runs"],
        "org_runs": static_summ["org_runs"],
        "events_enabled": len(enabled_events(static_init, dead_edges, "positive")),
        "repair": static_repair,
        "terminal_rows": static_summ["terminal_rows"],
    }

    # preprogrammed tower: T1-T3, no R5, A static catalyst
    tower_init = initial_positive(2, 4)
    tower_mid = tuple((2, 1, 0, 1, 0) for _ in range(2))
    tower_summ = terminal_summary(tower_init, dead_edges, "tower", dt_org=org)
    tower_repair = repair_row(
        tower_init, dead_edges, "tower", v=0, mid=tower_mid, dmg_org=org
    )
    tower_inv = invariant_checks(tower_init, dead_edges, "tower", all_sites_active=True)
    controls["preprogrammed_tower"] = {
        "init": [list(x) for x in tower_init],
        "initial_org": bool(org(tower_init)),
        "n_states": tower_summ["n_states"],
        "total_runs": tower_summ["total_runs"],
        "org_runs": tower_summ["org_runs"],
        "all_terminal_org": all(r["org"] for r in tower_summ["terminal_rows"]),
        "all_terminal_S_eq_M": all(
            r["S"] == 8 for r in tower_summ["terminal_rows"]
        ),
        "invariants": tower_inv,
        "A_count_per_site_is_constant_1": True,
        "active_flux": active_flux_summary(tower_init, dead_edges, "tower"),
        "repair": tower_repair,
        "terminal_rows": tower_summ["terminal_rows"],
    }

    # spectator-hardened: static skeleton + supplied A marker + K spare units F->C
    hard_init = tuple((2, 1, 0, 1, 0) for _ in range(2))  # F=2 spares, A inert marker, D=1
    hard_summ = terminal_summary(hard_init, dead_edges, "hardened", dt_org=org)
    hard_repair = repair_row(
        hard_init, dead_edges, "hardened", v=0, mid=hard_init, dmg_org=org
    )
    hard_inv = invariant_checks(hard_init, dead_edges, "hardened", all_sites_active=True)
    controls["spectator_hardened"] = {
        "init": [list(x) for x in hard_init],
        "initial_org": bool(org(hard_init)),
        "n_states": hard_summ["n_states"],
        "total_runs": hard_summ["total_runs"],
        "org_runs": hard_summ["org_runs"],
        "all_terminal_org": all(r["org"] for r in hard_summ["terminal_rows"]),
        "all_terminal_S": sorted({r["S"] for r in hard_summ["terminal_rows"]}),
        "supplied_spares_total": 4,
        "initial_structural_mass": structural_mass(hard_init),
        "terminal_structural_mass": sorted({r["S"] for r in hard_summ["terminal_rows"]}),
        "increment_from_spares": sorted({r["S"] for r in hard_summ["terminal_rows"]})[0]
        - structural_mass(hard_init),
        "invariants": hard_inv,
        "active_flux": active_flux_summary(hard_init, dead_edges, "hardened"),
        "repair": hard_repair,
        "terminal_rows": hard_summ["terminal_rows"],
    }

    results["controls"] = controls

    # causal reach / cost
    results["causal_reach"] = {
        "path": colonize_path(food=4),
        "star": colonize_star(leaves=3, food_center=6),
    }

    # noisy control
    results["noise_control"] = noise_ensemble()

    # explicit theorem-style checks evaluated from data
    all_family_ok = all(
        r["all_terminals_org"]
        and r["all_terminals_F0_A1_S_eq_M"]
        and r["invariants"]["mass_conserved"]
        and r["invariants"]["potential_strictly_decreasing"]
        and r["invariants"]["all_sites_A_at_least_1"]
        for r in results["positive_family"]
    )
    pos_flux_p2m4 = active_flux_summary(initial_positive(2, 4), dead_edges, "positive")
    results["summary_validations"] = {
        "positive_family_rows": len(results["positive_family"]),
        "positive_active_pool_has_both_flux_signs": (
            pos_flux_p2m4["has_positive_flux"] and pos_flux_p2m4["has_negative_flux"]
        ),
        "tower_all_transitions_zero_A_flux": (
            results["controls"]["preprogrammed_tower"]["active_flux"]["all_transitions_zero_flux"]
        ),
        "hardened_all_transitions_zero_A_flux": (
            results["controls"]["spectator_hardened"]["active_flux"]["all_transitions_zero_flux"]
        ),
        "positive_family_all_invariants_hold": all_family_ok,
        "positive_repair_structural_all_continuations_restore_P2": (
            results["repair_positive"]["P2"]["clear_struct"]["org_runs"]
            == results["repair_positive"]["P2"]["clear_struct"]["runs_total"]
        ),
        "positive_repair_structural_all_continuations_restore_C3": (
            results["repair_positive"]["C3"]["clear_struct"]["org_runs"]
            == results["repair_positive"]["C3"]["clear_struct"]["runs_total"]
        ),
        "positive_repair_active_deletion_partial_P2": (
            results["repair_positive"]["P2"]["del_A"]["org_runs"]
            < results["repair_positive"]["P2"]["del_A"]["runs_total"]
        ),
        "tower_active_deletion_no_repair": (
            results["controls"]["preprogrammed_tower"]["repair"]["del_A"]["org_runs"] == 0
        ),
        "hardened_active_deletion_no_repair": (
            results["controls"]["spectator_hardened"]["repair"]["del_A"]["org_runs"] == 0
        ),
        "static_structural_deletion_no_repair": (
            results["controls"]["static"]["repair"]["del_D"]["org_runs"] == 0
        ),
        "noise_no_sustained_last_half": (
            results["noise_control"]["seeds_with_sustained_last_half"] == 0
        ),
        "causal_path_depth_formula": results["causal_reach"]["path"][
            "invariant_causal_depth_2d_minus_1"
        ],
        "causal_path_cost_formula": results["causal_reach"]["path"][
            "food_cost_equals_2d"
        ],
    }
    return results


def canonical_digest(obj):
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main():
    results = build_results()
    here = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(here, "results.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote", out_path)
    print("canonical_digest", canonical_digest(results))
    for row in results["positive_family"]:
        print(
            "positive",
            row["name"],
            "states", row["n_states"],
            "terminals", row["n_terminals"],
            "runs", row["total_maximal_runs"],
            "S", row["M_total_food"],
            "org_all", row["all_terminals_org"],
            "assembled_vals", row["assembled_values"],
            "levels", row["max_level_values"],
        )
    for k, v in results["repair_positive"].items():
        print(
            "repair", k,
            "clear", v["clear_struct"]["org_runs"], "/", v["clear_struct"]["runs_total"],
            "min_ev", v["clear_struct"]["min_events_to_org"],
            "delA", v["del_A"]["org_runs"], "/", v["del_A"]["runs_total"],
            "min_ev", v["del_A"]["min_events_to_org"],
        )
    print("summary_validations", json.dumps(results["summary_validations"], sort_keys=True))
    print("noise max_spell", results["noise_control"]["max_org_spell_observed"],
          "sustained_seeds", results["noise_control"]["seeds_with_sustained_last_half"])


if __name__ == "__main__":
    main()
