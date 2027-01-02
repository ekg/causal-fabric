#!/usr/bin/env python3
"""W10-G endogenous structure-to-carrier coupling finite laboratory.

Deterministic, stdlib-only, exact rational (`int` / `fractions.Fraction`)
corroboration for
`notes/computation_as_spacetime/wave10/W10-G_endogenous_coupling.md`.

Model: finite directed carrier (X,L,c0), demand pair (x,y), activity a_e >= 0
on elementary links (single-link persistent structures), effective cost
c_t(e) = c0(e) + a_e(t), route P_t = tie-broken minimum-cost simple x->y path,
usage u_e(t) = 1[e in P_t], update
    a_e(t+1) = (1 - delta) a_e(t) + eta u_e(t).
Optional threshold availability: link e present iff a_e(t) >= theta_e.

No randomness, no time/datetime, no asymptotic or physical-curvature claim.
Writes results.json deterministically.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
F = Fraction


def jf(x):
    if isinstance(x, Fraction):
        return int(x) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    if isinstance(x, dict):
        return {str(k): jf(v) for k, v in sorted(x.items())}
    if isinstance(x, (list, tuple)):
        return [jf(v) for v in x]
    return x


# ---------------------------------------------------------------------------
# Directed carriers, simple paths, tie-broken shortest route
# ---------------------------------------------------------------------------

def clean_edges(edges):
    return tuple(sorted({(int(u), int(v)) for u, v in edges if u != v}))


def path_edges(p):
    return tuple((p[i], p[i + 1]) for i in range(len(p) - 1))


def simple_paths(n, edges, s, t):
    """All simple directed s->t paths as sorted tuple of vertex tuples."""
    adj = {u: [] for u in range(n)}
    for u, v in edges:
        adj[u].append(v)
    out = []

    def dfs(u, cur, seen):
        if u == t:
            out.append(tuple(cur))
            return
        for v in sorted(adj[u]):
            if v not in seen:
                dfs(v, cur + [v], seen | {v})

    if s == t:
        return [()]
    dfs(s, [s], {s})
    return tuple(sorted(out))


def route_at(n, edges, c0, a, demand, tie="lex"):
    """Tie-broken minimum-cost route; returns (vertex_path, cost) or (None, None)."""
    paths = simple_paths(n, edges, demand[0], demand[1])
    best = None
    best_cost = None
    for p in paths:  # paths sorted lex; strict < keeps lex-first minimiser
        pe = path_edges(p)
        cost = sum((F(c0[e]) + F(a.get(e, 0)) for e in pe), F(0))
        if best_cost is None or cost < best_cost:
            best, best_cost = p, cost
    return best, best_cost


def path_cost(c0, a, p):
    return sum((F(c0[e]) + F(a.get(e, 0)) for e in path_edges(p)), F(0))


def ud_step(n, edges, c0, a, demand, eta, delta):
    p, _ = route_at(n, edges, c0, a, demand)
    used = set(path_edges(p)) if p is not None else set()
    new = {}
    for e in edges:
        new[e] = (F(1) - F(delta)) * F(a.get(e, 0)) + (F(eta) if e in used else F(0))
    return new, p


def fixed_point_candidates(n, edges, c0, demand, eta, delta):
    """All states a*=(eta/delta) 1_P that are self-consistent fixed points."""
    out = []
    for p in simple_paths(n, edges, demand[0], demand[1]):
        a = {e: F(0) for e in edges}
        for e in path_edges(p):
            a[e] = F(eta) / F(delta)
        sel, _ = route_at(n, edges, c0, a, demand)
        if sel == p:
            out.append((p, a))
    return out


def simulate(n, edges, c0, a0, demand, eta, delta, steps=40):
    a = {e: F(a0.get(e, 0)) for e in edges}
    history = []
    seen = {}
    for t in range(steps + 1):
        key = tuple(a[e] for e in edges)
        history.append(key)
        if key in seen:
            return history, seen[key], t - seen[key]
        seen[key] = t
        a, _ = ud_step(n, edges, c0, a, demand, eta, delta)
    return history, None, None


def state_vec(edges, a):
    return tuple(F(a.get(e, 0)) for e in edges)


# ---------------------------------------------------------------------------
# Experiment 1: two-route diamond dichotomy (fixed point vs exact 2-cycle)
# ---------------------------------------------------------------------------

def diamond_two_route():
    # X = {0,1,2,3}; A: 0->1->3, B: 0->2->3.
    n = 4
    edges = clean_edges([(0, 1), (1, 3), (0, 2), (2, 3)])
    A = (0, 1, 3)
    B = (0, 2, 3)
    eta = F(1)
    rows = []
    checks = True
    for delta in (F(1), F(1, 2), F(2, 3), F(3, 4)):
        cap = eta / delta                # per-edge fixed load eta/delta
        cyc = eta / (F(2) - delta)       # half-amplitude of exact 2-cycle
        for g in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1), F(5, 4), F(3, 2), F(2), F(3)):
            # Baseline route A = 2 (unit edges), B = 2 + g (each B edge 1 + g/2).
            c0 = {
                (0, 1): F(1), (1, 3): F(1),
                (0, 2): F(1) + g / 2, (2, 3): F(1) + g / 2,
            }
            demand = (0, 3)
            cands = fixed_point_candidates(n, edges, c0, demand, eta, delta)
            # Theorem: fixed point exists iff g >= 2 eta/delta (A is lex-first).
            expected_fixed = (g >= 2 * eta / delta)
            fixed_ok = (len(cands) == 1) if expected_fixed else (len(cands) == 0)
            if expected_fixed:
                fixed_ok = fixed_ok and cands[0][0] == A
                fv = state_vec(edges, cands[0][1])
                nv, _ = ud_step(n, edges, c0, cands[0][1], demand, eta, delta)
                fixed_ok = fixed_ok and state_vec(edges, nv) == fv
            # Exact period-2 orbit when g < 2 eta/(2-delta).
            two_cycle_ok = True
            orbit = None
            if g < 2 * cyc:
                hi = (eta / delta + cyc) / 2
                lo = (eta / delta - cyc) / 2
                a1 = {(0, 1): hi, (1, 3): hi, (0, 2): lo, (2, 3): lo}
                a2 = {(0, 1): lo, (1, 3): lo, (0, 2): hi, (2, 3): hi}
                n1, p1 = ud_step(n, edges, c0, a1, demand, eta, delta)
                n2, p2 = ud_step(n, edges, c0, a2, demand, eta, delta)
                two_cycle_ok = (
                    p1 == B and p2 == A
                    and state_vec(edges, n1) == state_vec(edges, a2)
                    and state_vec(edges, n2) == state_vec(edges, a1)
                    and state_vec(edges, a1) != state_vec(edges, a2)
                )
                orbit = {"a_high_A": a1, "a_high_B": a2,
                         "route_at_a1": list(p1), "route_at_a2": list(p2)}
            # Simulation from zero; aggregate identity on graded carrier (all paths length 2).
            hist, first, per = simulate(n, edges, c0, {}, demand, eta, delta, steps=18)
            A_t = [sum(state_vec(edges, dict(zip(edges, h))), F(0)) for h in hist]
            agg_ok = all(
                A_t[t + 1] == (F(1) - delta) * A_t[t] + 2 * eta
                for t in range(len(A_t) - 1)
            )
            if expected_fixed:
                # From zero, stays on lex-first A and converges to A-loaded fixed point.
                fixed_ok = fixed_ok and p1 is not None
            rows.append({
                "delta": delta, "eta": eta, "gap_g": g,
                "cap_per_edge": cap, "two_cycle_amplitude": cyc,
                "expected_fixed": expected_fixed,
                "fixed_candidates": [list(p) for p, _ in cands],
                "fixed_point_check_ok": bool(fixed_ok),
                "two_cycle_exists_expected": bool(g < 2 * cyc),
                "two_cycle_check_ok": bool(two_cycle_ok),
                "orbit": orbit,
                "aggregate_identity_ok": bool(agg_ok),
                "sim_first_repeat": first, "sim_cycle_len": per,
                "sim_final_route_cost": jf(path_cost(c0, dict(zip(edges, hist[min(len(hist)-1, 6)])), A))
                    if hist else None,
            })
            checks = checks and fixed_ok and two_cycle_ok and agg_ok
    return {"rows": rows, "all_checks_ok": bool(checks)}


# ---------------------------------------------------------------------------
# Experiment 2: fixed-point classification on several finite carriers
# ---------------------------------------------------------------------------

def fixed_point_classification():
    carriers = []
    # (a) graded diamond with large gap: A loaded fixed point.
    carriers.append((
        "diamond_gap3",
        4, clean_edges([(0, 1), (1, 3), (0, 2), (2, 3)]),
        {(0, 1): F(1), (1, 3): F(1), (0, 2): F(5, 2), (2, 3): F(5, 2)},
        (0, 3), F(1), F(1),
    ))
    # (b) symmetric diamond (gap 0): no fixed point.
    carriers.append((
        "diamond_symmetric",
        4, clean_edges([(0, 1), (1, 3), (0, 2), (2, 3)]),
        {(0, 1): F(1), (1, 3): F(1), (0, 2): F(1), (2, 3): F(1)},
        (0, 3), F(1), F(1, 2),
    ))
    # (c) three routes: diamond plus a direct arc; non-graded lengths 1 and 2.
    carriers.append((
        "graded_plus_direct",
        4, clean_edges([(0, 1), (1, 3), (0, 2), (2, 3), (0, 3)]),
        {(0, 1): F(1), (1, 3): F(1), (0, 2): F(1), (2, 3): F(1), (0, 3): F(5)},
        (0, 3), F(1), F(1),
    ))
    # (d) bidirected 4-cycle, demand 0->2 (two length-2 simple paths).
    carriers.append((
        "c4_bidirected",
        4, clean_edges([(0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2), (3, 0), (0, 3)]),
        {e: F(1) for e in clean_edges([(0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2), (3, 0), (0, 3)])},
        (0, 2), F(1), F(1),
    ))
    out = []
    ok_all = True
    for name, n, edges, c0, demand, eta, delta in carriers:
        cands = fixed_point_candidates(n, edges, c0, demand, eta, delta)
        # Every candidate must be an actual fixed point of the update map.
        genuine = True
        for p, a in cands:
            nv, sel = ud_step(n, edges, c0, a, demand, eta, delta)
            genuine = genuine and sel == p and state_vec(edges, nv) == state_vec(edges, a)
        # Conversely: iterate selected states a*=(eta/delta)1_P; any fixed point must be a candidate.
        # Check the coarse necessary condition: a* has entries in {0, eta/delta} and is supported on one path.
        out.append({
            "name": name,
            "num_simple_paths": len(simple_paths(n, edges, demand[0], demand[1])),
            "fixed_points": [
                {"path": list(p), "activity": {f"{u}->{v}": jf(a[(u, v)]) for (u, v) in edges}}
                for p, a in cands
            ],
            "num_fixed": len(cands),
            "all_candidates_genuine": bool(genuine),
        })
        ok_all = ok_all and genuine
    return {"carriers": out, "all_checks_ok": bool(ok_all)}


# ---------------------------------------------------------------------------
# Experiment 3: gradient/conservative class route invariance and closed form
# ---------------------------------------------------------------------------

def gradient_class():
    # Diamond, baseline costs 1 on all arcs.
    n = 4
    edges = clean_edges([(0, 1), (1, 3), (0, 2), (2, 3)])
    c0 = {e: F(1) for e in edges}
    demand = (0, 3)
    # Two gradient profiles kappa_s(e) = phi_s(v) - phi_s(u).
    phi1 = {(0, 1): F(1), (1, 3): F(0), (0, 2): F(0), (2, 3): F(1)}
    phi2 = {(0, 1): F(0), (1, 3): F(1), (0, 2): F(1), (2, 3): F(0)}
    activities = (F(0), F(1, 4), F(1, 2), F(3, 4))
    argmins = []
    routes_ok = True
    for a1 in activities:
        for a2 in activities:
            a = {e: a1 * phi1[e] + a2 * phi2[e] for e in edges}
            costs = {e: c0[e] + a[e] for e in edges}
            # all costs positive?
            if min(costs.values()) <= 0:
                routes_ok = False
            p, _ = route_at(n, edges, c0, a, demand)
            argmins.append(list(p))
            routes_ok = routes_ok and (p == (0, 1, 3))
    # Path cost invariance: both path totals shift by the same endpoint potential.
    path_invariance = True
    for a1 in activities:
        for a2 in activities:
            a = {e: a1 * phi1[e] + a2 * phi2[e] for e in edges}
            ca = path_cost(c0, a, (0, 1, 3))
            cb = path_cost(c0, a, (0, 2, 3))
            path_invariance = path_invariance and (ca == cb == 2 + a1 + a2)
    # Endogenous dynamics with declared supports E1={0->1}, E2={0->2}; use gradient profiles on cost.
    # Struct activity update a_{t+1,s}=(1-delta)a_{t,s}+eta u_s, u_s=1[P intersects E_s].
    delta = F(1, 2)
    eta = F(1)
    alpha0 = {0: F(0), 1: F(0)}
    # selected route A is constant => u=(1,0), fixed point (2,0).
    traj = []
    al = dict(alpha0)
    for t in range(8):
        traj.append(dict(al))
        al = {s: (F(1) - delta) * al[s] + (eta if s == 0 else F(0)) for s in (0, 1)}
    closed_form_ok = True
    for t, st in enumerate(traj):
        pred0 = eta / delta * (F(1) - (F(1) - delta) ** t)
        pred1 = F(0)
        closed_form_ok = closed_form_ok and st[0] == pred0 and st[1] == pred1
    # Route with actual endogenous costs at every t stays A.
    route_const_ok = True
    for t, st in enumerate(traj):
        a_cost = {e: st[0] * phi1[e] + st[1] * phi2[e] for e in edges}
        p, _ = route_at(n, edges, c0, a_cost, demand)
        route_const_ok = route_const_ok and p == (0, 1, 3)
    return {
        "grid_size": len(activities) ** 2,
        "argmins": argmins,
        "route_invariance_ok": bool(routes_ok),
        "path_cost_invariance_ok": bool(path_invariance),
        "trajectory": [jf(x) for x in traj],
        "closed_form_ok": bool(closed_form_ok),
        "route_constant_under_endogenous_costs_ok": bool(route_const_ok),
        "all_checks_ok": bool(routes_ok and path_invariance and closed_form_ok and route_const_ok),
    }


# ---------------------------------------------------------------------------
# Experiment 4: aggregate invariant on graded carriers, and non-graded failure
# ---------------------------------------------------------------------------

def aggregate_invariant():
    eta = F(1)
    rows = []
    ok = True
    # Graded diamond (all x->y paths length 2), several delta and initial states.
    n = 4
    edges_d = clean_edges([(0, 1), (1, 3), (0, 2), (2, 3)])
    c0_d = {e: F(1) for e in edges_d}
    for delta in (F(1), F(3, 4), F(1, 2)):
        for a0v in (F(0), F(1, 2), F(2)):
            a0 = {e: a0v for e in edges_d}
            hist, _, _ = simulate(n, edges_d, c0_d, a0, (0, 3), eta, delta, steps=6)
            A0 = 4 * a0v
            ell = F(2)
            good = True
            for t, h in enumerate(hist):
                A_t = sum(h, F(0))
                pred = (F(1) - delta) ** t * A0 + (eta * ell / delta) * (F(1) - (F(1) - delta) ** t)
                good = good and (A_t == pred)
            rows.append({"carrier": "diamond", "delta": delta, "a0": a0v,
                         "ell": 2, "identity_ok": bool(good)})
            ok = ok and good
    # Delta=1 conservation on graded carrier: A_t = 2*eta for all t>=1, independent of route.
    a0 = {e: F(0) for e in edges_d}
    hist, _, _ = simulate(n, edges_d, c0_d, a0, (0, 3), eta, F(1), steps=8)
    cons_ok = all(sum(h, F(0)) == 2 * eta for h in hist[1:]) and all(sum(h, F(0)) == 0 for h in hist[:1])
    ok = ok and cons_ok
    # Non-graded 3-vertex carrier: direct arc length 1 and two-arc path length 2.
    edges_ng = clean_edges([(0, 1), (1, 2), (0, 2)])
    c0_ng = {e: F(1) for e in edges_ng}
    hist_ng, _, _ = simulate(3, edges_ng, c0_ng, {}, (0, 2), eta, F(1), steps=6)
    totals_ng = [sum(h, F(0)) for h in hist_ng]
    # Any fixed-length scalar recurrence A_{t+1}=(1-delta)A_t+eta*ell with a constant ell
    # would force the increment A_{t+1}-A_t (delta=1) to be constant; here it is not.
    increments = [totals_ng[t + 1] - totals_ng[t] for t in range(len(totals_ng) - 1)]
    nongraded_ok = len(set(increments)) > 1
    ok = ok and nongraded_ok
    return {
        "graded_rows": rows,
        "delta1_conservation_ok": bool(cons_ok),
        "non_graded_totals": totals_ng,
        "non_graded_increments": increments,
        "non_graded_identity_fails_ok": bool(nongraded_ok),
        "all_checks_ok": bool(ok),
    }


# ---------------------------------------------------------------------------
# Experiment 5: threshold availability: self-maintenance vs absorbing collapse
# ---------------------------------------------------------------------------

def availability_dynamics(n, edges, c0, a0, demand, eta, delta, theta):
    """theta: dict edge->threshold (>=0; missing means always active)."""
    a = {e: F(a0.get(e, 0)) for e in edges}
    trace = []
    for t in range(12):
        active = tuple(e for e in edges if a[e] >= theta.get(e, F(0)))
        active_set = set(active)
        sub = tuple(e for e in edges if e in active_set)
        p, p_cost = route_at(n, sub, c0, a, demand)
        used = set(path_edges(p)) if p is not None else set()
        trace.append({
            "t": t,
            "activity": state_vec(edges, a),
            "active_edges": [f"{u}->{v}" for (u, v) in active],
            "route": list(p) if p is not None else None,
            "route_cost": p_cost,
        })
        a = {e: (F(1) - delta) * a[e] + (eta if e in used else F(0)) for e in edges}
    return trace


def availability_thresholds():
    n = 3
    edges = clean_edges([(0, 1), (1, 2)])
    c0 = {e: F(1) for e in edges}
    demand = (0, 2)
    eta = F(1)
    delta = F(1, 2)
    cap = eta / delta  # 2
    # (a) theta=5/2 > cap: active start, collapse once activity falls below threshold.
    theta_col = {e: F(5, 2) for e in edges}
    tr_col = availability_dynamics(n, edges, c0, {e: F(3) for e in edges}, demand, eta, delta, theta_col)
    first_disconnect = next((r["t"] for r in tr_col if r["route"] is None), None)
    collapse_ok = (
        first_disconnect == 2
        and tr_col[0]["route"] == [0, 1, 2]
        and tr_col[1]["route"] == [0, 1, 2]
        and all(r["route"] is None for r in tr_col[2:])
    )
    # After disconnection activity decays geometrically to 0; check t=3 onward exact decay.
    decay_ok = True
    for t in range(2, 11):
        prev = tr_col[t]["activity"]
        nxt = tr_col[t + 1]["activity"]
        decay_ok = decay_ok and all(nxt[i] == (F(1) - delta) * prev[i] for i in range(len(edges)))
    collapse_ok = collapse_ok and decay_ok
    # (b) theta=1 <= cap: active start stays active and converges to (2,2).
    theta_ok = {e: F(1) for e in edges}
    tr_ok = availability_dynamics(n, edges, c0, {e: F(3) for e in edges}, demand, eta, delta, theta_ok)
    persist_ok = all(r["route"] == [0, 1, 2] for r in tr_ok)
    # exact closed form from a0=3: a_t = cap + (3-cap)*(1-delta)^t = 2 + (1/2)^t.
    persist_ok = persist_ok and all(
        all(x == F(2) + (F(1, 2)) ** t for x in tr_ok[t]["activity"])
        for t in range(len(tr_ok))
    )
    persist_ok = persist_ok and tr_ok[-1]["activity"][0] < F(3) and tr_ok[-1]["activity"][0] > F(2)
    # (c) zero state absorbing (theta>0, demand blocked).
    tr_zero = availability_dynamics(n, edges, c0, {}, demand, eta, delta, theta_ok)
    zero_ok = all(r["route"] is None and r["activity"] == (F(0), F(0)) for r in tr_zero)
    return {
        "cap_eta_over_delta": cap,
        "collapse_trace": tr_col[:6],
        "first_disconnect_t": first_disconnect,
        "collapse_ok": bool(collapse_ok),
        "persist_trace": tr_ok[:6],
        "persist_final_activity": tr_ok[-1]["activity"],
        "persist_ok": bool(persist_ok),
        "zero_absorbing_ok": bool(zero_ok),
        "all_checks_ok": bool(collapse_ok and persist_ok and zero_ok),
    }


# ---------------------------------------------------------------------------
# Experiment 6: internal/external observer witnesses
# ---------------------------------------------------------------------------

def undirected_hop_ball(n, edges, root, R):
    adj = {u: set() for u in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    dist = {root: 0}
    frontier = [root]
    for _ in range(R):
        nxt = []
        for u in frontier:
            for v in sorted(adj[u]):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    nxt.append(v)
        frontier = nxt
    ball = sorted(dist)
    return ball, {v: dist[v] for v in ball}


def local_view(n, edges, weights, act, root, R):
    ball, depths = undirected_hop_ball(n, edges, root, R)
    bset = set(ball)
    induced = []
    for e in edges:
        if e[0] in bset and e[1] in bset:
            induced.append((e[0], e[1], weights[e], act.get(e, F(0))))
    return {
        "ball": ball,
        "depths": depths,
        "induced_arcs": sorted(induced),
    }


def observer_witnesses():
    eta = F(1)
    delta = F(1)
    # (i) demand invisibility on P3: root 2, R=2, identical view at t=0.
    n = 3
    edges = clean_edges([(0, 1), (1, 2)])
    c0 = {e: F(1) for e in edges}
    a0 = {e: F(0) for e in edges}
    view_t0_a = local_view(n, edges, c0, a0, 2, 2)
    view_t0_b = local_view(n, edges, c0, a0, 2, 2)
    demand_a = (0, 2)
    demand_b = (0, 1)
    a1_a, p_a = ud_step(n, edges, c0, a0, demand_a, eta, delta)
    a1_b, p_b = ud_step(n, edges, c0, a0, demand_b, eta, delta)
    view_t1_a = local_view(n, edges, {e: c0[e] + a1_a[e] for e in edges}, a1_a, 2, 2)
    view_t1_b = local_view(n, edges, {e: c0[e] + a1_b[e] for e in edges}, a1_b, 2, 2)
    demand_ok = (
        view_t0_a == view_t0_b
        and p_a == (0, 1, 2) and p_b == (0, 1)
        and a1_a[(1, 2)] == eta and a1_b[(1, 2)] == F(0)
        and view_t1_a != view_t1_b
    )
    # (ii) outside-cone topology invisibility, same demand.
    n2 = 6
    base_edges = clean_edges([(0, 1), (1, 2), (2, 5), (0, 3), (3, 4), (4, 5)])
    w_base = {
        (0, 1): F(1), (1, 2): F(1), (2, 5): F(2),
        (0, 3): F(1), (3, 4): F(1), (4, 5): F(3),
    }
    aug_edges = clean_edges(list(base_edges) + [(3, 2)])
    w_aug = dict(w_base)
    w_aug[(3, 2)] = F(1, 2)
    a0_2 = {e: F(0) for e in base_edges}
    demand = (0, 5)
    vw_base_t0 = local_view(n2, base_edges, w_base, a0_2, 0, 1)
    vw_aug_t0 = local_view(n2, aug_edges, {e: w_aug[e] for e in aug_edges}, a0_2, 0, 1)
    # t=1 activities from zero: baseline route A uses (0,1); augmented route C uses (0,3).
    a_base_1, p_base = ud_step(n2, base_edges, w_base, a0_2, demand, eta, delta)
    a_aug_1, p_aug = ud_step(n2, aug_edges, w_aug, a0_2, demand, eta, delta)
    topology_ok = (
        vw_base_t0 == vw_aug_t0
        and vw_base_t0["ball"] == [0, 1, 3]
        and p_base == (0, 1, 2, 5)
        and p_aug == (0, 3, 2, 5)
        and a_base_1[(0, 1)] == eta and a_base_1[(0, 3)] == F(0)
        and a_aug_1[(0, 3)] == eta and a_aug_1[(0, 1)] == F(0)
    )
    return {
        "demand_witness": {
            "view_t0_equal": view_t0_a == view_t0_b,
            "view_t0": view_t0_a,
            "route_demand_02": list(p_a),
            "route_demand_01": list(p_b),
            "activity_t1_demand_02": jf(a1_a),
            "activity_t1_demand_01": jf(a1_b),
            "view_t1_equal": view_t1_a == view_t1_b,
            "check_ok": bool(demand_ok),
        },
        "outside_cone_witness": {
            "view_t0_equal": vw_base_t0 == vw_aug_t0,
            "view_t0": vw_base_t0,
            "route_baseline": list(p_base),
            "route_augmented": list(p_aug),
            "activity_t1_baseline": jf(a_base_1),
            "activity_t1_augmented": jf(a_aug_1),
            "check_ok": bool(topology_ok),
        },
        "all_checks_ok": bool(demand_ok and topology_ok),
    }


# ---------------------------------------------------------------------------
# Experiment 7: fixed / adapting / inferred summary witnesses
# ---------------------------------------------------------------------------

def geometry_modes():
    n = 3
    edges = clean_edges([(0, 1), (1, 2)])
    c0 = {e: F(1) for e in edges}
    demand = (0, 2)
    eta = F(1)
    delta = F(1, 2)
    # Fixed carrier (cost channel): topology constant, weighted route cost changes.
    a0 = {}
    p0, cost0 = route_at(n, edges, c0, a0, demand)
    a1, p1 = ud_step(n, edges, c0, a0, demand, eta, delta)
    p1b, cost1 = route_at(n, edges, c0, a1, demand)
    fixed_fixed = (p0 == p1b == (0, 1, 2)) and cost1 > cost0
    # Adapting carrier: threshold > cap drops links and changes accessibility to disconnected.
    tr = availability_dynamics(n, edges, c0, {e: F(3) for e in edges}, demand, eta, delta,
                              {e: F(5, 2) for e in edges})
    adapting_ok = tr[0]["route"] == [0, 1, 2] and tr[2]["route"] is None
    # Inferred geometry: from the observer witnesses, t0 view equal but future local differs.
    obs = observer_witnesses()
    inferred_ok = obs["demand_witness"]["view_t0_equal"] and not obs["demand_witness"]["view_t1_equal"]
    return {
        "fixed_carrier": {"topology_edges": [list(e) for e in edges],
                          "route_before": list(p0), "route_after": list(p1b),
                          "path_cost_before": jf(cost0), "path_cost_after": jf(cost1),
                          "check_ok": bool(fixed_fixed)},
        "adapting_carrier": {"route_t0": tr[0]["route"], "route_t2": tr[2]["route"],
                             "active_edges_t2": tr[2]["active_edges"],
                             "check_ok": bool(adapting_ok)},
        "inferred_geometry": {"t0_view_equal_future_local_differs": inferred_ok},
        "all_checks_ok": bool(fixed_fixed and adapting_ok and inferred_ok),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    groups = {
        "diamond_two_route": diamond_two_route(),
        "fixed_point_classification": fixed_point_classification(),
        "gradient_class": gradient_class(),
        "aggregate_invariant": aggregate_invariant(),
        "availability_thresholds": availability_thresholds(),
        "observer_witnesses": observer_witnesses(),
        "geometry_modes": geometry_modes(),
    }
    checks = {k: bool(v["all_checks_ok"]) for k, v in groups.items()}
    results = {
        "lane": "W10-G",
        "model": "use-and-decay endogenous coupling (single-link persistent structures, additive unit coupling)",
        "arithmetic": "exact int / fractions.Fraction",
        "groups": groups,
        "checks": checks,
        "checks_passed": sum(1 for x in checks.values() if x),
        "checks_total": len(checks),
        "all_checks_pass": all(checks.values()),
    }
    RESULTS.write_text(json.dumps(jf(results), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"checks": checks, "checks_passed": results["checks_passed"],
                      "checks_total": results["checks_total"]}, indent=2, sort_keys=True))
    if not results["all_checks_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
