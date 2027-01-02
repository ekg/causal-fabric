#!/usr/bin/env python3
"""W11-F multi-structure local carrier laboratory.

Deterministic, stdlib-only, exact rational (`int` / `fractions.Fraction`)
corroboration for
`notes/computation_as_spacetime/wave11/W11-F_multi_structure_coupling.md`.

Model: finite directed carrier (X, L, c0) carrying one mobile token.  Three
persistent structure types can be attached to links; each type has its own
local state, update rule, scale and coupling channel (NO common coupling
algebra is declared):

  L (load):      counter a_e in {0..capL}, on traversal a_e <- min(capL,a_e+1),
                 effective cost contribution +lamL * a_e.
  F (facilitation): counter b_e in {0..capF}, on traversal b_e <- min(capF,b_e+1),
                 effective cost contribution -lamF * b_e (floored at `floor`).
  G (gate):      wear w_e in {0..K_e}, on traversal w_e <- min(K_e,w_e+1);
                 link e is available iff w_e < K_e.

At the token vertex v, the next event is *local*: among available outgoing
arcs of v, choose the lexicographically first minimiser of the effective cost
c_t(e) = max(floor, c0(e) + lamL*a_e - lamF*b_e).  Only the traversed arc's
counters are updated; no global route minimum, demand pair, global scheduler
or global clock is part of the state.  The event index t is external analysis
bookkeeping.  State space is finite (all counters capped), so every trajectory
halts or eventually repeats.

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
        return {str(k): jf(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    if isinstance(x, (tuple, list)):
        return [jf(v) for v in x]
    return x


# ---------------------------------------------------------------------------
# Core local-carrier model
# ---------------------------------------------------------------------------

def clean_arcs(arcs):
    return tuple(sorted({(int(u), int(v)) for u, v in arcs if u != v}))


def empty_state(arcs, pos=0, init_a=None, init_b=None, init_w=None):
    return {
        "pos": int(pos),
        "a": {e: int((init_a or {}).get(e, 0)) for e in arcs},
        "b": {e: int((init_b or {}).get(e, 0)) for e in arcs},
        "w": {e: int((init_w or {}).get(e, 0)) for e in arcs},
    }


def copy_state(st):
    return {
        "pos": st["pos"],
        "a": dict(st["a"]),
        "b": dict(st["b"]),
        "w": dict(st["w"]),
    }


def state_key(arcs, st):
    return (
        st["pos"],
        tuple(st["a"][e] for e in arcs),
        tuple(st["b"][e] for e in arcs),
        tuple(st["w"][e] for e in arcs),
    )


def eff_cost(e, st, params):
    """Effective local cost of arc e at state st."""
    val = F(params["c0"][e])
    if "L" in params["types"].get(e, ()):
        val += F(params["lamL"]) * st["a"][e]
    if "F" in params["types"].get(e, ()):
        val -= F(params["lamF"]) * st["b"][e]
    return max(F(params["floor"]), val)


def is_available(e, st, params):
    if "G" in params["types"].get(e, ()):
        K = int(params["gate_limit"].get(e, 1))
        return st["w"][e] < K
    return True


def outgoing_arcs(arcs, v, removed=frozenset()):
    return [e for e in arcs if e[0] == v and e not in removed]


def local_choice(arcs, st, params, removed=frozenset()):
    """Local next-event rule at st['pos'].

    Returns (selected_arc_or_None, detail) with detail listing outgoing arcs,
    availability and effective costs.  `removed` is an interventional set of
    arcs deleted from the carrier for this decision.
    """
    v = st["pos"]
    out = outgoing_arcs(arcs, v, removed)
    detail = []
    best = None
    best_val = None
    for e in sorted(out):
        avail = is_available(e, st, params)
        val = eff_cost(e, st, params)
        detail.append({
            "arc": list(e),
            "available": bool(avail),
            "effective_cost": val,
        })
        if avail:
            if best_val is None or val < best_val:
                best, best_val = e, val
    return best, detail


def advance(arcs, st, params, removed=frozenset()):
    """One local event: choose arc, update only traversed arc, move token."""
    sel, detail = local_choice(arcs, st, params, removed)
    if sel is None:
        return None, {
            "selected": None,
            "detail": detail,
            "state": copy_state(st),
            "halted": True,
        }
    ns = copy_state(st)
    if "L" in params["types"].get(sel, ()):
        ns["a"][sel] = min(int(params["capL"]), ns["a"][sel] + 1)
    if "F" in params["types"].get(sel, ()):
        ns["b"][sel] = min(int(params["capF"]), ns["b"][sel] + 1)
    if "G" in params["types"].get(sel, ()):
        K = int(params["gate_limit"].get(sel, 1))
        ns["w"][sel] = min(K, ns["w"][sel] + 1)
    ns["pos"] = sel[1]
    return ns, {
        "selected": sel,
        "detail": detail,
        "state": ns,
        "halted": False,
    }


def simulate(arcs, st, params, max_steps=40):
    """Run local events for up to max_steps; detect halting or first repetition."""
    cur = copy_state(st)
    seen = {state_key(arcs, cur): 0}
    trace = []
    repeat = None
    for t in range(max_steps):
        ns, rec = advance(arcs, cur, params)
        rec["t"] = t
        rec["pos_before"] = cur["pos"]
        if rec["selected"] is None:
            rec["state"] = cur
            trace.append(rec)
            return {"trace": trace, "repeat": repeat, "final_state": cur,
                    "halted": True, "halt_pos": cur["pos"], "steps": len(trace)}
        trace.append(rec)
        cur = ns
        key = state_key(arcs, cur)
        if key in seen and repeat is None:
            repeat = {"first_seen": seen[key], "t": t + 1, "period": t + 1 - seen[key]}
        else:
            seen.setdefault(key, t + 1)
    return {"trace": trace, "repeat": repeat, "final_state": cur,
            "halted": False, "steps": len(trace)}


def selected_sequence(sim):
    return [r["selected"] for r in sim["trace"]]


def departures_from(sim, vertex):
    return [r["selected"] for r in sim["trace"]
            if r["pos_before"] == vertex and r["selected"] is not None]


# ---------------------------------------------------------------------------
# Views (undirected hop ball, induced arcs with local structure data)
# ---------------------------------------------------------------------------

def hop_ball(arcs, root, R):
    nbr = {}
    for u, v in arcs:
        nbr.setdefault(u, set()).add(v)
        nbr.setdefault(v, set()).add(u)
    nbr.setdefault(root, set())
    dist = {root: 0}
    frontier = [root]
    for _ in range(R):
        nxt = []
        for u in frontier:
            for v in sorted(nbr.get(u, ())):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    nxt.append(v)
        frontier = nxt
    return {v: dist[v] for v in sorted(dist)}


def local_view(arcs, st, params, root, R):
    """Rooted radius-R undirected view with induced arc state.

    Token position is recorded only if it lies inside the ball; outside is
    reported as "outside".
    """
    depths = hop_ball(arcs, root, R)
    ball = set(depths)
    induced = []
    for e in sorted(arcs):
        if e[0] in ball and e[1] in ball:
            induced.append({
                "arc": list(e),
                "c0": params["c0"][e],
                "types": sorted(params["types"].get(e, ())),
                "a": st["a"][e],
                "b": st["b"][e],
                "w": st["w"][e],
                "available": bool(is_available(e, st, params)),
                "effective_cost": eff_cost(e, st, params),
            })
    return {
        "root": root,
        "radius": R,
        "ball": sorted(ball),
        "depths": {str(v): d for v, d in sorted(depths.items())},
        "induced_arcs": induced,
        "token_at": st["pos"] if st["pos"] in ball else "outside",
    }


def path_costs(arcs, weights, s, t):
    """All simple directed s->t path costs (exact Fractions)."""
    adj = {}
    for u, v in arcs:
        adj.setdefault(u, []).append(v)
    out = []

    def dfs(u, cur, seen, cost):
        if u == t:
            out.append((tuple(cur), cost))
            return
        for v in sorted(adj.get(u, ())):
            if v not in seen:
                dfs(v, cur + [v], seen | {v}, cost + F(weights[(u, v)]))

    if s == t:
        return [((s,), F(0))]
    dfs(s, [s], {s}, F(0))
    return sorted(out)


def shortest_cost(arcs, weights, s, t):
    ps = path_costs(arcs, weights, s, t)
    return min((c for _, c in ps), default=None)


def effective_weights(arcs, st, params, removed=frozenset()):
    return {e: eff_cost(e, st, params) for e in arcs if e not in removed}


def potential_consistent(arcs, weights):
    """Check whether directed weights are a gradient on the arcs.

    Solves phi(v) - phi(u) = w(u->v) by propagation; returns (bool, phi).
    """
    vertices = sorted({u for u, _ in arcs} | {v for _, v in arcs})
    adj = {v: [] for v in vertices}
    for u, v in arcs:
        w = F(weights[(u, v)])
        adj[u].append((v, w))
        adj[v].append((u, -w))
    phi = {}
    for start in vertices:
        if start in phi:
            continue
        phi[start] = F(0)
        stack = [start]
        while stack:
            u = stack.pop()
            for v, delta in adj[u]:
                want = phi[u] + delta
                if v in phi:
                    if phi[v] != want:
                        return False, None
                else:
                    phi[v] = want
                    stack.append(v)
    return True, phi


# ---------------------------------------------------------------------------
# Experiment 1: heterogeneous local feedback at one choice vertex
# ---------------------------------------------------------------------------

def group_choice_vertex():
    arcs = clean_arcs([(0, 1), (1, 0), (0, 2), (2, 0)])
    e1, r1, e2, r2 = (0, 1), (1, 0), (0, 2), (2, 0)
    c0 = {e: F(1) for e in arcs}
    base = {
        "n": 3, "arcs": arcs, "c0": c0,
        "lamL": F(1, 2), "lamF": F(1, 2), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {e1: 3},
    }
    worlds = {
        "L": dict(base, types={e1: ("L",)}),
        "F": dict(base, types={e1: ("F",)}),
        "G": dict(base, types={e1: ("G",)}),
        "LF_matched": dict(base, types={e1: ("L", "F")}),
        "LF_mismatched": dict(base, types={e1: ("L", "F")}, lamF=F(1, 4)),
    }
    expected_departures = {
        "L": [e1] + [e2] * 7,
        "F": [e1] * 8,
        "G": [e1, e1, e1] + [e2] * 5,
        "LF_matched": [e1] * 8,
        "LF_mismatched": [e1] + [e2] * 7,
    }
    out = {}
    all_ok = True
    for name, params in worlds.items():
        st = empty_state(arcs, pos=0)
        sim = simulate(arcs, st, params, max_steps=24)
        deps = departures_from(sim, 0)
        follow = deps[:8]
        exp = expected_departures[name]
        ok = (follow == exp) and (sim["repeat"] is not None or sim["halted"])
        # final effective state of e1 at the final token-at-0 state if any
        final_cost = eff_cost(e1, sim["final_state"], params)
        final_avail = is_available(e1, sim["final_state"], params)
        out[name] = {
            "departures_from_0": [list(x) for x in deps[:8]],
            "expected_departures": [list(x) for x in exp],
            "departures_ok": bool(follow == exp),
            "period": None if sim["repeat"] is None else sim["repeat"]["period"],
            "halted": bool(sim["halted"]),
            "final_pos": sim["final_state"]["pos"],
            "final_a_e1": sim["final_state"]["a"][e1],
            "final_b_e1": sim["final_state"]["b"][e1],
            "final_w_e1": sim["final_state"]["w"][e1],
            "final_effective_cost_e1": final_cost,
            "final_e1_available": bool(final_avail),
            "check_ok": bool(ok),
        }
        all_ok = all_ok and ok
    return {
        "carrier": {"arcs": [list(e) for e in arcs],
                    "c0": {f"{u}->{v}": F(1) for (u, v) in arcs}},
        "worlds": out,
        "interpretation": "L self-repels e1 after one use; F locks e1 in at the floor; G exhausts e1 after K=3 uses; matched L+F cancels and stays tied; mismatched units switch like L.",
        "all_checks_ok": bool(all_ok),
    }


# ---------------------------------------------------------------------------
# Experiment 2: local greedy trap, global route, dynamic accessibility
# ---------------------------------------------------------------------------

def group_local_trap():
    arcs = clean_arcs([(0, 1), (1, 0), (0, 2), (2, 3)])
    e01, e10, e02, e23 = (0, 1), (1, 0), (0, 2), (2, 3)
    c0 = {e01: F(1), e10: F(1), e02: F(2), e23: F(1)}
    base = {
        "n": 4, "arcs": arcs, "c0": c0,
        "types": {}, "lamL": F(2), "lamF": F(1), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {e01: 2},
    }
    worlds = {
        "baseline": dict(base),
        "L_on_e01_lam2": dict(base, types={e01: ("L",)}),
        "G_on_e01_K2": dict(base, types={e01: ("G",)}),
        "F_on_e02_zero_init": dict(base, types={e02: ("F",)}),
        "F_on_e02_init_b2": dict(base, types={e02: ("F",)}),
    }
    inits = {
        "baseline": empty_state(arcs, pos=0),
        "L_on_e01_lam2": empty_state(arcs, pos=0),
        "G_on_e01_K2": empty_state(arcs, pos=0),
        "F_on_e02_zero_init": empty_state(arcs, pos=0),
        "F_on_e02_init_b2": empty_state(arcs, pos=0, init_b={e02: 2}),
    }
    expected_positions = {
        "baseline": [0, 1, 0, 1, 0, 1],
        "L_on_e01_lam2": [0, 1, 0, 2, 3],
        "G_on_e01_K2": [0, 1, 0, 1, 0, 2, 3],
        "F_on_e02_zero_init": [0, 1, 0, 1, 0, 1],
        "F_on_e02_init_b2": [0, 2, 3],
    }
    out = {}
    all_ok = True
    for name, params in worlds.items():
        sim = simulate(arcs, inits[name], params, max_steps=14)
        pos_seq = [r["pos_before"] for r in sim["trace"] if r["selected"] is not None]
        visited = sorted({r["pos_before"] for r in sim["trace"] if r["selected"] is not None} |
                         ({sim["final_state"]["pos"]} if sim["halted"] else set()))
        if sim["halted"] and sim["final_state"]["pos"] not in pos_seq:
            pos_seq = pos_seq + [sim["final_state"]["pos"]]
        exp = expected_positions[name]
        ok = (pos_seq[:len(exp)] == exp)
        # halting status: L, G and F_init halt at sink 3; baseline/F_zero do not halt
        should_halt = name in ("L_on_e01_lam2", "G_on_e01_K2", "F_on_e02_init_b2")
        ok = ok and (sim["halted"] == should_halt)
        out[name] = {
            "position_sequence": pos_seq,
            "expected_prefix": exp,
            "visited": visited,
            "reached_3": 3 in visited,
            "halted": bool(sim["halted"]),
            "halt_pos": sim.get("halt_pos"),
            "check_ok": bool(ok),
        }
        all_ok = all_ok and ok
    # Global shortest path exists (0->2->3 cost 3) while local greedy picks e01.
    gw = {e: F(max(F(1, 2), c0[e])) for e in arcs}
    global_cost = shortest_cost(arcs, gw, 0, 3)
    global_paths = path_costs(arcs, gw, 0, 3)
    first_choice, first_detail = local_choice(arcs, empty_state(arcs, pos=0), dict(base))
    contrast_ok = (
        global_cost == 3
        and first_choice == e01
        and global_paths == [((0, 2, 3), F(3))]
    )
    all_ok = all_ok and contrast_ok
    return {
        "carrier": {"arcs": [list(e) for e in arcs],
                    "c0": {f"{u}->{v}": c0[(u, v)] for (u, v) in arcs}},
        "global_shortest_paths_0_to_3": [[list(p), c] for p, c in global_paths],
        "global_shortest_cost": global_cost,
        "baseline_local_first_choice": list(first_choice) if first_choice else None,
        "baseline_local_first_detail": first_detail,
        "worlds": out,
        "interpretation": "Global path 0->2->3 cost 3 exists, but the local greedy rule at 0 picks cost-1 arc 0->1 and loops forever. L(lam=2) and G(K=2) on 0->1 break the trap via local feedback; zero-initialised F on the unused arc 0->2 cannot bootstrap; initial F load can.",
        "all_checks_ok": bool(all_ok),
    }


# ---------------------------------------------------------------------------
# Experiment 3: trajectory indistinguishability of L and G; intervention
# ---------------------------------------------------------------------------

def group_indistinguishability():
    arcs = clean_arcs([(0, 1), (1, 0), (0, 2), (2, 0)])
    e1, r1, e2, r2 = (0, 1), (1, 0), (0, 2), (2, 0)
    c0 = {e1: F(1), e2: F(2), r1: F(1), r2: F(1)}
    base = {
        "n": 3, "arcs": arcs, "c0": c0,
        "lamL": F(1, 2), "lamF": F(1, 2), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {e1: 3},
    }
    pL = dict(base, types={e1: ("L",)})
    pG = dict(base, types={e1: ("G",)})
    simL = simulate(arcs, empty_state(arcs, pos=0), pL, max_steps=20)
    simG = simulate(arcs, empty_state(arcs, pos=0), pG, max_steps=20)
    depL = departures_from(simL, 0)[:8]
    depG = departures_from(simG, 0)[:8]
    exp = [e1, e1, e1, e2, e2, e2, e2, e2]
    prefix_ok = (depL == exp) and (depG == exp)

    # Matched state at n=3 uses of e1, token back at 0.
    stL = empty_state(arcs, pos=0, init_a={e1: 3})
    stG = empty_state(arcs, pos=0, init_w={e1: 3})
    # Default decision with e2 present.
    selL0, _ = local_choice(arcs, stL, pL)
    selG0, _ = local_choice(arcs, stG, pG)
    # Intervention: delete e2 from the carrier for the decision.
    selL1, detL1 = local_choice(arcs, stL, pL, removed=frozenset({e2}))
    selG1, detG1 = local_choice(arcs, stG, pG, removed=frozenset({e2}))
    e1L = eff_cost(e1, stL, pL)
    availL = is_available(e1, stL, pL)
    availG = is_available(e1, stG, pG)
    ok = (
        prefix_ok
        and selL0 == e2 and selG0 == e2
        and selL1 == e1 and selG1 is None
        and e1L == F(5, 2) and availL and not availG
    )
    return {
        "carrier": {"arcs": [list(e) for e in arcs],
                    "c0": {f"{u}->{v}": c0[(u, v)] for (u, v) in arcs}},
        "departures_L": [list(x) for x in depL],
        "departures_G": [list(x) for x in depG],
        "expected_prefix": [list(x) for x in exp],
        "identical_default_trace": bool(depL == depG == exp),
        "matched_state_n3": {
            "L": {"a_e1": 3, "available_e1": bool(availL),
                  "effective_cost_e1": e1L,
                  "selected_e2_present": None if selL0 is None else list(selL0),
                  "selected_e2_removed": None if selL1 is None else list(selL1)},
            "G": {"w_e1": 3, "available_e1": bool(availG),
                  "effective_cost_e1": eff_cost(e1, stG, pG),
                  "selected_e2_present": None if selG0 is None else list(selG0),
                  "selected_e2_removed": None if selG1 is None else list(selG1)},
        },
        "intervention_detail_L": detL1,
        "intervention_detail_G": detG1,
        "interpretation": "L and G have identical default departure traces e1,e1,e1,e2,e2,...; removing e2 separates them: L still traverses e1 at finite cost 5/2, G halts at the same activity count 3.",
        "check_ok": bool(ok),
        "all_checks_ok": bool(ok),
    }


# ---------------------------------------------------------------------------
# Experiment 4: exact obstructions to a common coupling algebra/geometry
# ---------------------------------------------------------------------------

def group_common_algebra_obstructions():
    # (a) Availability (G) is not representable by any finite additive cost.
    arcs_a = clean_arcs([(0, 1), (1, 0)])
    e, r = (0, 1), (1, 0)
    c0_a = {e: F(1), r: F(1)}
    pG = {
        "n": 2, "arcs": arcs_a, "c0": c0_a, "types": {e: ("G",)},
        "lamL": F(1), "lamF": F(1), "floor": F(1, 2),
        "capL": 5, "capF": 5, "gate_limit": {e: 1},
    }
    simG = simulate(arcs_a, empty_state(arcs_a, pos=0), pG, max_steps=8)
    selG = selected_sequence(simG)
    G_halts = simG["halted"] and simG.get("halt_pos") == 0 and selG[:3] == [e, r, None]
    # finite additive cost comparison: no availability channel, any finite c > 0
    finite_costs = [F(1, 4), F(1, 2), F(1), F(2), F(4), F(16), F(100)]
    fin_never_halts = True
    fin_sel = []
    p_fin = {
        "n": 2, "arcs": arcs_a, "c0": c0_a, "types": {},
        "lamL": F(1), "lamF": F(1), "floor": F(1, 2),
        "capL": 5, "capF": 5, "gate_limit": {},
    }
    for cval in finite_costs:
        p_try = dict(p_fin, floor=F(1, 1000))
        # effective cost of unique outgoing arc (0,1) is cval > 0; select it
        st = empty_state(arcs_a, pos=0)
        p_try = dict(p_try, c0={e: cval, r: F(1)}, floor=F(1, 1000))
        sel, _ = local_choice(arcs_a, st, p_try)
        fin_sel.append(None if sel is None else list(sel))
        fin_never_halts = fin_never_halts and (sel == e)
    obstruction_a = G_halts and fin_never_halts

    # (b) Matched-activity non-commensurability at one choice vertex.
    arcs_b = clean_arcs([(0, 1), (1, 0), (0, 2), (2, 0)])
    e1, e2 = (0, 1), (0, 2)
    c0_b = {e1: F(1), e2: F(2), (1, 0): F(1), (2, 0): F(1)}
    base_b = {
        "n": 3, "arcs": arcs_b, "c0": c0_b,
        "lamL": F(1, 2), "lamF": F(1, 2), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {e1: 3},
    }
    pL = dict(base_b, types={e1: ("L",)})
    pF = dict(base_b, types={e1: ("F",)})
    pG = dict(base_b, types={e1: ("G",)})
    table = {}
    for n in range(0, 4):
        row = {}
        for name, params, st in (
            ("L", pL, empty_state(arcs_b, pos=0, init_a={e1: n})),
            ("F", pF, empty_state(arcs_b, pos=0, init_b={e1: n})),
            ("G", pG, empty_state(arcs_b, pos=0, init_w={e1: n})),
        ):
            avail = is_available(e1, st, params)
            sel, _ = local_choice(arcs_b, st, params)
            row[name] = {
                "available": bool(avail),
                "effective_cost_e1": eff_cost(e1, st, params) if avail else None,
                "selected": None if sel is None else list(sel),
            }
        table[str(n)] = row
    r3 = table["3"]
    matched_noncommensurable = (
        r3["L"]["available"] and r3["F"]["available"] and not r3["G"]["available"]
        and r3["L"]["effective_cost_e1"] == F(5, 2)
        and r3["F"]["effective_cost_e1"] == F(1, 2)
        and r3["L"]["selected"] == list(e2)
        and r3["F"]["selected"] == list(e1)
        and r3["G"]["selected"] == list(e2)
    )

    # (c) No common potential/gradient geometry: diamond baseline gradient,
    # single-arc L activity creates nonzero circulation.
    arcs_c = clean_arcs([(0, 1), (1, 3), (0, 2), (2, 3)])
    c0_c = {e: F(1) for e in arcs_c}
    base_c = {
        "n": 4, "arcs": arcs_c, "c0": c0_c, "types": {(0, 1): ("L",)},
        "lamL": F(1, 2), "lamF": F(1, 2), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {},
    }
    st0 = empty_state(arcs_c, pos=0)
    w_base = {e: F(1) for e in arcs_c}
    w_pert = effective_weights(arcs_c, empty_state(arcs_c, pos=0, init_a={(0, 1): 1}), base_c)
    grad_base, phi_base = potential_consistent(arcs_c, w_base)
    grad_pert, phi_pert = potential_consistent(arcs_c, w_pert)
    ps_base = path_costs(arcs_c, w_base, 0, 3)
    ps_pert = path_costs(arcs_c, w_pert, 0, 3)
    # orientation-free circulation on the underlying 4-cycle
    # w(0->1) + w(1->3) - w(0->2) - w(2->3)
    circ = (w_pert[(0, 1)] + w_pert[(1, 3)] - w_pert[(0, 2)] - w_pert[(2, 3)])
    obstruction_c = (
        grad_base and (not grad_pert)
        and circ == F(1, 2)
        and ps_base[0][1] == ps_base[1][1] == F(2)
        and sorted(c for _, c in ps_pert) == [F(2), F(5, 2)]
    )

    # (d) Matched L+F additive cancellation is a tuned special case.
    c0_d = {e1: F(1), e2: F(1), (1, 0): F(1), (2, 0): F(1)}
    base_d = {
        "n": 3, "arcs": arcs_b, "c0": c0_d,
        "lamL": F(1, 2), "lamF": F(1, 2), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {},
    }
    p_match = dict(base_d, types={e1: ("L", "F")})
    p_mis = dict(base_d, types={e1: ("L", "F")}, lamF=F(1, 4))
    d_table = {}
    for n in range(0, 5):
        st = empty_state(arcs_b, pos=0, init_a={e1: n}, init_b={e1: n})
        c_match = eff_cost(e1, st, p_match)
        c_mis = eff_cost(e1, st, p_mis)
        sel_match, _ = local_choice(arcs_b, st, p_match)
        sel_mis, _ = local_choice(arcs_b, st, p_mis)
        d_table[str(n)] = {
            "matched_cost_e1": c_match, "matched_selected": list(sel_match),
            "mismatched_cost_e1": c_mis, "mismatched_selected": list(sel_mis),
        }
    matched_const = all(d_table[str(n)]["matched_cost_e1"] == F(1) for n in range(5))
    mismatched_grows = all(d_table[str(n)]["mismatched_cost_e1"] == F(1) + F(n, 4)
                           for n in range(5))
    matched_selects_e1 = all(d_table[str(n)]["matched_selected"] == list(e1) for n in range(5))
    mismatched_switches = (d_table["0"]["mismatched_selected"] == list(e1)
                           and all(d_table[str(n)]["mismatched_selected"] == list(e2)
                                   for n in range(1, 5)))
    obstruction_d = matched_const and mismatched_grows and matched_selects_e1 and mismatched_switches

    all_ok = obstruction_a and matched_noncommensurable and obstruction_c and obstruction_d
    return {
        "availability_not_finite_additive": {
            "G_trajectory_selected": [None if x is None else list(x) for x in selG],
            "G_halts_at_0": bool(G_halts),
            "finite_cost_grid": [jf(x) for x in finite_costs],
            "finite_additive_selected": fin_sel,
            "finite_additive_never_halts": bool(fin_never_halts),
            "check_ok": bool(obstruction_a),
        },
        "matched_activity_table": {
            "carrier_c0_e1": 1, "carrier_c0_e2": 2,
            "rows": table,
            "n3_values": {"L": table["3"]["L"], "F": table["3"]["F"], "G": table["3"]["G"]},
            "check_ok": bool(matched_noncommensurable),
        },
        "non_gradient_witness": {
            "baseline_gradient": bool(grad_base),
            "baseline_potential": None if phi_base is None else {str(k): jf(v) for k, v in phi_base.items()},
            "perturbed_gradient": bool(grad_pert),
            "perturbed_weights": {f"{u}->{v}": w_pert[(u, v)] for (u, v) in arcs_c},
            "baseline_path_costs_0_to_3": [[list(p), c] for p, c in ps_base],
            "perturbed_path_costs_0_to_3": [[list(p), c] for p, c in ps_pert],
            "cycle_circulation": circ,
            "check_ok": bool(obstruction_c),
        },
        "matched_cancellation_table": {
            "rows": d_table,
            "matched_constant_cost": bool(matched_const),
            "mismatched_linear_growth": bool(mismatched_grows),
            "check_ok": bool(obstruction_d),
        },
        "all_checks_ok": bool(all_ok),
    }


# ---------------------------------------------------------------------------
# Experiment 5: fixed / adapting / inferred geometry and observers
# ---------------------------------------------------------------------------

def group_geometry_observers():
    # (a) Fixed carrier, cost channel changes weighted cost, adjacency fixed.
    arcs_f = clean_arcs([(0, 1), (0, 2)])
    c0_f = {(0, 1): F(1), (0, 2): F(2)}
    p_f = {
        "n": 3, "arcs": arcs_f, "c0": c0_f, "types": {(0, 1): ("L",)},
        "lamL": F(1, 2), "lamF": F(1, 2), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {},
    }
    st_a0 = empty_state(arcs_f, pos=0)
    st_a1 = empty_state(arcs_f, pos=0, init_a={(0, 1): 1})
    w_a0 = effective_weights(arcs_f, st_a0, p_f)
    w_a1 = effective_weights(arcs_f, st_a1, p_f)
    fixed_ok = (
        list(arcs_f) == list(arcs_f)
        and shortest_cost(arcs_f, w_a0, 0, 1) == 1
        and shortest_cost(arcs_f, w_a1, 0, 1) == F(3, 2)
        and shortest_cost(arcs_f, w_a0, 0, 2) == shortest_cost(arcs_f, w_a1, 0, 2) == 2
    )

    # (b) Adapting carrier: G threshold removes an active arc.
    arcs_b = clean_arcs([(0, 1), (1, 2)])
    e01, e12 = (0, 1), (1, 2)
    c0_b = {e01: F(1), e12: F(1)}
    p_b = {
        "n": 3, "arcs": arcs_b, "c0": c0_b, "types": {e01: ("G",)},
        "lamL": F(1), "lamF": F(1), "floor": F(1, 2),
        "capL": 5, "capF": 5, "gate_limit": {e01: 1},
    }
    sim_b = simulate(arcs_b, empty_state(arcs_b, pos=0), p_b, max_steps=8)
    sel_b = [None if x is None else list(x) for x in selected_sequence(sim_b)]
    st_before = empty_state(arcs_b, pos=0)
    st_after = empty_state(arcs_b, pos=0, init_w={e01: 1})
    active_before = [e for e in arcs_b if is_available(e, st_before, p_b)]
    active_after = [e for e in arcs_b if is_available(e, st_after, p_b)]
    w_before = effective_weights(arcs_b, st_before, p_b)
    w_after = effective_weights(arcs_b, st_after, p_b)
    reach_before = shortest_cost(arcs_b, w_before, 0, 2) is not None
    reach_after_arcs = [e for e in active_after]
    reach_after = shortest_cost(tuple(reach_after_arcs), w_after, 0, 2) is not None
    visited_b = sorted({r["pos_before"] for r in sim_b["trace"] if r["selected"] is not None} |
                       ({sim_b["final_state"]["pos"]} if sim_b["halted"] else set()))
    adapting_ok = (
        sel_b == [list(e01), list(e12), None]
        and active_before == [e01, e12]
        and active_after == [e12]
        and reach_before and (not reach_after)
        and visited_b == [0, 1, 2]
    )

    # (c) Observer witness: outside-cone initial activity, same radius-1 view.
    arcs_o = clean_arcs([(3, 0), (3, 2), (0, 1), (2, 1)])
    c0_o = {(3, 0): F(2), (3, 2): F(1), (0, 1): F(1), (2, 1): F(1)}
    p_o = {
        "n": 4, "arcs": arcs_o, "c0": c0_o,
        "types": {(0, 1): ("L",), (2, 1): ("L",), (3, 2): ("L",)},
        "lamL": F(1), "lamF": F(1), "floor": F(1, 2),
        "capL": 10, "capF": 10, "gate_limit": {},
    }
    stA = empty_state(arcs_o, pos=3)
    stB = empty_state(arcs_o, pos=3, init_a={(3, 2): 2})
    simA = simulate(arcs_o, stA, p_o, max_steps=8)
    simB = simulate(arcs_o, stB, p_o, max_steps=8)
    selA = [None if x is None else list(x) for x in selected_sequence(simA)]
    selB = [None if x is None else list(x) for x in selected_sequence(simB)]
    # Views at t=0 (root o=1, R=1) and at the end of the 2nd event.
    vA0 = local_view(arcs_o, stA, p_o, root=1, R=1)
    vB0 = local_view(arcs_o, stB, p_o, root=1, R=1)
    # States after two selected steps (both at pos 1).
    endA = simA["trace"][1]["state"] if len(simA["trace"]) >= 2 else stA
    endB = simB["trace"][1]["state"] if len(simB["trace"]) >= 2 else stB
    vA2 = local_view(arcs_o, endA, p_o, root=1, R=1)
    vB2 = local_view(arcs_o, endB, p_o, root=1, R=1)
    wA0 = effective_weights(arcs_o, stA, p_o)
    wB0 = effective_weights(arcs_o, stB, p_o)
    ext_distA = shortest_cost(arcs_o, wA0, 3, 1)
    ext_distB = shortest_cost(arcs_o, wB0, 3, 1)
    # Local view at the token vertex 3, R=1: sees the two outgoing arcs,
    # so it determines the next arc.
    vtA0 = local_view(arcs_o, stA, p_o, root=3, R=1)
    vtB0 = local_view(arcs_o, stB, p_o, root=3, R=1)
    next_from_view_A = local_choice(arcs_o, stA, p_o)[0]
    next_from_view_B = local_choice(arcs_o, stB, p_o)[0]
    observer_ok = (
        vA0 == vB0
        and vA2 != vB2
        and selA[:2] == [[3, 2], [2, 1]]
        and selB[:2] == [[3, 0], [0, 1]]
        and ext_distA == 2 and ext_distB == 3
        and vtA0 != vtB0
        and next_from_view_A == (3, 2) and next_from_view_B == (3, 0)
        and endA["pos"] == 1 and endB["pos"] == 1
    )
    all_ok = fixed_ok and adapting_ok and observer_ok
    return {
        "fixed_carrier_cost": {
            "arcs": [list(e) for e in arcs_f],
            "weights_before": {f"{u}->{v}": w_a0[(u, v)] for (u, v) in arcs_f},
            "weights_after": {f"{u}->{v}": w_a1[(u, v)] for (u, v) in arcs_f},
            "d_0_1_before": shortest_cost(arcs_f, w_a0, 0, 1),
            "d_0_1_after": shortest_cost(arcs_f, w_a1, 0, 1),
            "d_0_2_before_after": [shortest_cost(arcs_f, w_a0, 0, 2),
                                   shortest_cost(arcs_f, w_a1, 0, 2)],
            "check_ok": bool(fixed_ok),
        },
        "adapting_carrier_gate": {
            "selected_trace": sel_b,
            "active_arcs_before": [list(e) for e in active_before],
            "active_arcs_after": [list(e) for e in active_after],
            "external_reachable_0_to_2_before": bool(reach_before),
            "external_reachable_0_to_2_after": bool(reach_after),
            "dynamic_visited_set": visited_b,
            "halted": bool(sim_b["halted"]),
            "check_ok": bool(adapting_ok),
        },
        "observer_witness": {
            "view_o1_t0_A": vA0,
            "view_o1_t0_B": vB0,
            "views_o1_t0_equal": bool(vA0 == vB0),
            "views_o1_t2_equal": bool(vA2 == vB2),
            "view_o1_t2_A": vA2,
            "view_o1_t2_B": vB2,
            "external_weighted_d_3_1_A": ext_distA,
            "external_weighted_d_3_1_B": ext_distB,
            "selected_A": selA,
            "selected_B": selB,
            "local_token_view_3_R1_differs": bool(vtA0 != vtB0),
            "next_arc_A": list(next_from_view_A),
            "next_arc_B": list(next_from_view_B),
            "check_ok": bool(observer_ok),
        },
        "all_checks_ok": bool(all_ok),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    groups = {
        "choice_vertex": group_choice_vertex(),
        "local_trap": group_local_trap(),
        "trajectory_indistinguishability": group_indistinguishability(),
        "common_algebra_obstructions": group_common_algebra_obstructions(),
        "geometry_observers": group_geometry_observers(),
    }
    checks = {k: bool(v["all_checks_ok"]) for k, v in groups.items()}
    results = {
        "lane": "W11-F",
        "model": "local token walk on finite directed carrier with heterogeneous L/F/G persistent structure types (no common coupling algebra)",
        "arithmetic": "exact int / fractions.Fraction",
        "groups": groups,
        "checks": checks,
        "checks_passed": sum(1 for x in checks.values() if x),
        "checks_total": len(checks),
        "all_checks_pass": all(checks.values()),
    }
    RESULTS.write_text(json.dumps(jf(results), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "checks": checks,
        "checks_passed": results["checks_passed"],
        "checks_total": results["checks_total"],
    }, indent=2, sort_keys=True))
    if not results["all_checks_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
