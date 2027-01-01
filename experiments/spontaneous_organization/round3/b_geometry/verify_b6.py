"""Independent verifier for the Round-3 B6 geometry-necessity-bounds study.

Recomputes every load-bearing value in data/results.json from scratch with a
separate code path (own graph/BFS/connectivity/enumeration/determinant, own
tuple-state endogenous BFS, own product-BFS trace equivalence, own exact
rational linear solver) and runs tamper probes that must be caught.

Writes data/verification.json.  Exit code 0 iff all checks pass and all tamper
probes are caught.
"""
from __future__ import annotations

import copy
import json
import os
import sys
from collections import deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb
from typing import Any, Dict, List, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
INF = 10 ** 9


# ---------------------------------------------------------------------------
# Independent graph routines
# ---------------------------------------------------------------------------

def ind_edges():
    E: Dict[str, Tuple[int, List[Tuple[int, int]]]] = {}
    E["path8"] = (8, [(i, i + 1) for i in range(7)])
    E["cycle8"] = (8, [(i, (i + 1) % 8) for i in range(8)])
    g = []
    for r in range(2):
        for c in range(4):
            v = 4 * r + c
            if c + 1 < 4:
                g.append((v, v + 1))
            if r + 1 < 2:
                g.append((v, v + 4))
    E["grid2x4"] = (8, g)
    E["star8"] = (8, [(0, i) for i in range(1, 8)])
    E["complete8"] = (8, [(i, j) for i in range(8) for j in range(i + 1, 8)])
    cube = []
    for x in range(8):
        for b in (1, 2, 4):
            y = x ^ b
            if x < y:
                cube.append((x, y))
    E["cube_Q3"] = (8, cube)
    E["wagner_M8"] = (8, [(i, (i + 1) % 8) for i in range(8)] + [(i, i + 4) for i in range(4)])

    E["path6"] = (6, [(i, i + 1) for i in range(5)])
    E["cycle6"] = (6, [(i, (i + 1) % 6) for i in range(6)])
    g6 = []
    for r in range(2):
        for c in range(3):
            v = 3 * r + c
            if c + 1 < 3:
                g6.append((v, v + 1))
            if r + 1 < 2:
                g6.append((v, v + 3))
    E["grid2x3"] = (6, g6)
    E["star6"] = (6, [(0, i) for i in range(1, 6)])
    E["K3,3"] = (6, [(i, j) for i in range(3) for j in range(3, 6)])

    E["path5"] = (5, [(i, i + 1) for i in range(4)])
    E["cycle5"] = (5, [(i, (i + 1) % 5) for i in range(5)])
    E["star5"] = (5, [(0, i) for i in range(1, 5)])
    E["complete5"] = (5, [(i, j) for i in range(5) for j in range(i + 1, 5)])
    return {k: (n, sorted(tuple(sorted(e)) for e in es)) for k, (n, es) in E.items()}


def ind_nbrs(n, edges):
    out = [set() for _ in range(n)]
    for u, v in edges:
        out[u].add(v)
        out[v].add(u)
    return [sorted(x) for x in out]


def ind_dist(n, edges, s):
    nb = ind_nbrs(n, edges)
    d = [-1] * n
    d[s] = 0
    q = deque([s])
    while q:
        x = q.popleft()
        for y in nb[x]:
            if d[y] == -1:
                d[y] = d[x] + 1
                q.append(y)
    return d


def ind_diameter(n, edges):
    ds = [ind_dist(n, edges, s) for s in range(n)]
    if any(x == -1 for row in ds for x in row):
        return -1
    return max(max(row) for row in ds)


def ind_max_degree(n, edges):
    return max(len(x) for x in ind_nbrs(n, edges))


def ind_connected(n, edges):
    return n <= 1 or all(x != -1 for x in ind_dist(n, edges, 0))


def ind_kappa(n, edges):
    if len(edges) == n * (n - 1) // 2:
        return n - 1
    for k in range(1, n):
        for S in combinations(range(n), k):
            rem = set(S)
            keep = [v for v in range(n) if v not in rem]
            if not keep:
                continue
            idx = {v: i for i, v in enumerate(keep)}
            sub = [(idx[u], idx[v]) for u, v in edges if u not in rem and v not in rem]
            if not ind_connected(len(keep), sub):
                return k
    return n - 1


def ind_tree_count(n, edges):
    """Independent count: exact Bareiss determinant of Laplacian minor."""
    nb = ind_nbrs(n, edges)
    m = [[0] * (n - 1) for _ in range(n - 1)]
    for i in range(n - 1):
        m[i][i] = len(nb[i])
        for j in nb[i]:
            if j < n - 1:
                m[i][j] -= 1
    # Bareiss fraction-free elimination
    sign = 1
    prev = 1
    for k in range(n - 2):
        if m[k][k] == 0:
            piv = None
            for r in range(k + 1, n - 1):
                if m[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            m[k], m[piv] = m[piv], m[k]
            sign = -sign
        for i in range(k + 1, n - 1):
            for j in range(k + 1, n - 1):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return abs(m[n - 2][n - 2]) if n > 1 else 1


def ind_is_tree(n, edges):
    if len(edges) != n - 1:
        return False
    # connectivity + n-1 edges suffices
    return ind_connected(n, edges)


def ind_frontier(n, edges):
    emax = len(edges)
    if emax > 14:
        # verify the complete-graph analytic rule on K5 and K6 independently
        for nn in (5, 6):
            ee = [(i, j) for i in range(nn) for j in range(i + 1, nn)]
            by_e = {}
            for mask in range(1 << len(ee)):
                sub = [ee[i] for i in range(len(ee)) if (mask >> i) & 1]
                if len(sub) < nn - 1 or not ind_connected(nn, sub):
                    continue
                e = len(sub)
                d = ind_diameter(nn, sub)
                if e not in by_e or d < by_e[e]:
                    by_e[e] = d
            assert all(by_e[e] == 2 for e in range(nn - 1, len(ee)))
            assert by_e[len(ee)] == 1
        by_edges = {e: 2 for e in range(n - 1, emax)}
        by_edges[emax] = 1
        return {"by_edges": by_edges, "by_diameter": {2: n - 1, 1: emax}}
    by_edges = {}
    by_diam = {}
    for mask in range(1 << emax):
        sub = [edges[i] for i in range(emax) if (mask >> i) & 1]
        e = len(sub)
        if e < n - 1 or not ind_connected(n, sub):
            continue
        d = ind_diameter(n, sub)
        if e not in by_edges or d < by_edges[e]:
            by_edges[e] = d
        if d not in by_diam or e < by_diam[d]:
            by_diam[d] = e
    return {"by_edges": by_edges, "by_diameter": by_diam}


def ind_kappa_conn(n, edges, kappa):
    if kappa <= 1:
        return n - 1 if ind_connected(n, edges) else None
    lower = (kappa * n + 1) // 2
    emax = len(edges)
    if emax == n * (n - 1) // 2:
        return lower
    for e in range(max(lower, n - 1), emax + 1):
        for sub in combinations(edges, e):
            ok = True
            verts = list(range(n))
            for j in range(1, kappa):
                for S in combinations(verts, j):
                    rem = set(S)
                    keep = [v for v in verts if v not in rem]
                    if len(keep) <= 1:
                        continue
                    idx = {v: i for i, v in enumerate(keep)}
                    s2 = [(idx[u], idx[v]) for u, v in sub if u not in rem and v not in rem]
                    if not ind_connected(len(keep), s2):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                return e
    return None


# ---------------------------------------------------------------------------
# Independent endogenous tuple-state BFS
# ---------------------------------------------------------------------------

def ind_endogenous(n, edges):
    """Own tuple-state BFS: state = (live tuple, reg tuple)."""
    r = len(edges)
    full_live = tuple([1] * n)
    epairs = list(edges)

    def realized_connected(reg):
        sub = [epairs[i] for i in range(r) if reg[i]]
        return ind_connected(n, sub)

    def is_goal(st):
        live, reg = st
        return live == full_live and realized_connected(reg)

    def transitions(st):
        live, reg = st
        out = []
        for i, (u, v) in enumerate(epairs):
            # install: enabled iff endpoint live
            if (live[u] or live[v]) and not reg[i]:
                nr = list(reg)
                nr[i] = 1
                out.append(((live, tuple(nr)), f"install:{i}"))
            if reg[i] and u != v:
                if live[u] and not live[v]:
                    nl = list(live)
                    nl[v] = 1
                    out.append(((tuple(nl), reg), f"prop:{i}:{v}"))
                if live[v] and not live[u]:
                    nl = list(live)
                    nl[u] = 1
                    out.append(((tuple(nl), reg), f"prop:{i}:{u}"))
        return out

    start = (tuple([1] + [0] * (n - 1)), tuple([0] * r))
    dist = {start: 0}
    q = deque([start])
    while q:
        st = q.popleft()
        for nxt, _ev in transitions(st):
            if nxt not in dist:
                dist[nxt] = dist[st] + 1
                q.append(nxt)
    goals = [s for s in dist if is_goal(s)]
    md = min(dist[s] for s in goals)
    return {
        "min_formation_cost": md,
        "goal_states_at_min": sum(1 for s in goals if dist[s] == md),
        "n_reachable_states": len(dist),
    }


def ind_repair_costs(n, edges, tree_edges):
    """Independent BFS repair costs from selected damaged states."""
    r = len(edges)
    epairs = list(edges)
    lookup = {tuple(sorted(e)): i for i, e in enumerate(epairs)}
    tree_idx = [lookup[tuple(sorted(e))] for e in tree_edges]

    def realized_connected(reg):
        sub = [epairs[i] for i in range(r) if reg[i]]
        return ind_connected(n, sub)

    def is_goal(st):
        return st[0] == tuple([1] * n) and realized_connected(st[1])

    def nexts(st):
        live, reg = st
        out = []
        for i, (u, v) in enumerate(epairs):
            if (live[u] or live[v]) and not reg[i]:
                nr = list(reg)
                nr[i] = 1
                out.append((live, tuple(nr)))
            if reg[i]:
                if live[u] and not live[v]:
                    nl = list(live)
                    nl[v] = 1
                    out.append((tuple(nl), reg))
                if live[v] and not live[u]:
                    nl = list(live)
                    nl[u] = 1
                    out.append((tuple(nl), reg))
        return out

    def repair_cost(damaged):
        if is_goal(damaged):
            return 0
        dist = {damaged: 0}
        q = deque([damaged])
        while q:
            st = q.popleft()
            for nxt in nexts(st):
                if nxt not in dist:
                    dist[nxt] = dist[st] + 1
                    if is_goal(nxt):
                        return dist[nxt]
                    q.append(nxt)
        return INF

    goal = (tuple([1] * n), tuple(1 if i in tree_idx else 0 for i in range(r)))
    out = {"single_kill": {}, "single_break": {}, "pair_kill": {}, "kill_all": None}
    for v in range(n):
        live = list(goal[0])
        live[v] = 0
        out["single_kill"][v] = repair_cost((tuple(live), goal[1]))
    for i in tree_idx:
        reg = list(goal[1])
        reg[i] = 0
        out["single_break"][i] = repair_cost((goal[0], tuple(reg)))
    for u, v in combinations(range(n), 2):
        live = list(goal[0])
        live[u] = 0
        live[v] = 0
        out["pair_kill"][(u, v)] = repair_cost((tuple(live), goal[1]))
    live = [0] * n
    out["kill_all"] = repair_cost((tuple(live), goal[1]))
    return out


# ---------------------------------------------------------------------------
# Independent observation equivalence (own event application)
# ---------------------------------------------------------------------------

class MiniWorld:
    def __init__(self, n, initial, events, protocols, regs, links=()):
        self.n = n
        self.initial = initial
        self.events = events  # name -> (reads, write, fn)
        self.protocols = protocols
        self.regs = regs
        self.links = tuple(links)

    def apply_event(self, st, nm):
        reads, write, fn = self.events[nm]
        new = fn(tuple(st[i] for i in reads), st[write])
        if new is None:
            return None
        out = list(st)
        out[write] = new
        return tuple(out)

    def apply(self, st, label):
        seq = self.protocols.get(label, (label,) if label in self.events else None)
        if seq is None:
            return None
        cur = st
        for nm in seq:
            cur = self.apply_event(cur, nm)
            if cur is None:
                return None
        return cur


def ind_direct_relay_worlds():
    one = lambda r, o: 1
    zero = lambda r, o: 0
    tg = lambda r, o: 1 - o

    def gated_prop(reads, old):
        # reads = (link_register, live_enabler); propagation needs both equal to 1
        return 1 if (reads[0] == 1 and reads[-1] == 1) else None

    def install_live(reads, old):
        return 1 if any(x == 1 for x in reads) else None

    direct = MiniWorld(
        4, (0, 0, 0, 0),
        {"d_set0": ((), 0, one), "d_clear0": ((), 0, zero),
         "d_install": ((0, 2), 3, install_live), "d_prop": ((3, 0), 2, gated_prop),
         "d_reset": ((), 2, zero), "d_toggle": ((), 2, tg)},
        {"pulse": ("d_set0", "d_install", "d_prop"), "reset1": ("d_clear0", "d_reset"),
         "toggle": ("d_toggle",)}, {(0, 2): 3}, links=((0, 2),),
    )
    relay = MiniWorld(
        5, (0, 0, 0, 0, 0),
        {"r_set0": ((), 0, one), "r_clear0": ((), 0, zero),
         "r_install_a": ((0, 1), 3, install_live), "r_install_b": ((1, 2), 4, install_live),
         "r_copy01": ((3, 0), 1, gated_prop), "r_copy12": ((4, 1), 2, gated_prop),
         "r_reset": ((), 2, zero), "r_toggle": ((), 2, tg)},
        {"pulse": ("r_set0", "r_install_a", "r_copy01", "r_install_b", "r_copy12"),
         "reset1": ("r_clear0", "r_reset"), "toggle": ("r_toggle",)},
        {(0, 1): 3, (1, 2): 4}, links=((0, 1), (1, 2)),
    )
    dead = MiniWorld(6, (0, 0, 0, 0, 0, 0), dict(relay.events), relay.protocols,
                     {(0, 1): 3, (1, 2): 4, (0, 2): 5},
                     links=((0, 1), (1, 2), (0, 2)))
    return {"direct": direct, "relay": relay, "dead": dead}


def ind_trace_equiv(w1, s1, w2, s2, reads, actions):
    def obs(st):
        return tuple(st[i] for i in reads)

    if obs(s1) != obs(s2):
        return {"equivalent": False, "relation_size": 0, "witness_word": []}
    start = (s1, s2)
    q = deque([(start, ())])
    seen = {start}
    while q:
        (a, b), word = q.popleft()
        for lab in sorted(actions):
            na = w1.apply(a, lab)
            nb = w2.apply(b, lab)
            if (na is None) != (nb is None):
                return {"equivalent": False, "relation_size": len(seen),
                        "witness_word": list(word + (lab,))}
            if na is None:
                continue
            if obs(na) != obs(nb):
                return {"equivalent": False, "relation_size": len(seen),
                        "witness_word": list(word + (lab,))}
            pr = (na, nb)
            if pr not in seen:
                seen.add(pr)
                q.append((pr, word + (lab,)))
    return {"equivalent": True, "relation_size": len(seen), "witness_word": None}


def ind_raw_reachable(w):
    """Independent BFS over the raw event alphabet of a MiniWorld."""
    start = w.initial
    seen = {start}
    q = deque([start])
    while q:
        st = q.popleft()
        for nm in sorted(w.events):
            nxt = w.apply_event(st, nm)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return seen


def ind_shortest_raw(w, start, target):
    """Independent raw-event BFS distance from start to target."""
    if start == target:
        return 0
    dist = {start: 0}
    q = deque([start])
    while q:
        st = q.popleft()
        for nm in sorted(w.events):
            nxt = w.apply_event(st, nm)
            if nxt is None or nxt in dist:
                continue
            if nxt == target:
                return dist[st] + 1
            dist[nxt] = dist[st] + 1
            q.append(nxt)
    return None


def ind_interleaved_cycle(w, target):
    """Independent single-site interleaved reset-cycle computation."""
    reach = ind_raw_reachable(w)
    live_sites = [i for i, v in enumerate(target) if v == 1]
    costs = {}
    for i in live_sites:
        damaged = list(target)
        damaged[i] = 0
        costs[i] = ind_shortest_raw(w, tuple(damaged), target)
    feasible = all(c is not None for c in costs.values())
    lower = len(live_sites)
    upper = sum(c for c in costs.values() if c is not None) if feasible else None
    exact = lower if (feasible and upper == lower) else None
    return {
        "target_reachable_from_initial": target in reach,
        "n_live_sites": lower,
        "single_reset_costs": costs,
        "all_single_resets_repairable": feasible,
        "lower": lower,
        "upper": upper,
        "exact": exact,
    }


def ind_link_distance(w, src, dst):
    """Independent shortest-path hop distance on a MiniWorld's declared potential links."""
    nbrs = {}
    for u, v in w.links:
        nbrs.setdefault(u, set()).add(v)
        nbrs.setdefault(v, set()).add(u)
    if src == dst:
        return 0
    dist = {src: 0}
    q = deque([src])
    while q:
        x = q.popleft()
        for y in sorted(nbrs.get(x, ())):
            if y not in dist:
                dist[y] = dist[x] + 1
                if y == dst:
                    return dist[y]
                q.append(y)
    return None


def ind_executable_propagation_distance(w, src, dst):
    """Independent 0-1 BFS over link-install (0) and propagation (1) events.

    Starts from one live signal seed at ``src`` with no installed registers;
    only link-install and propagation events are allowed, respecting each
    event's declared reads/writes and gating rule.  Returns the minimum count
    of propagation events that makes ``dst`` live, or None.
    """
    reg_sites = set(w.regs.values())

    def reads_reg(nm):
        return any(r in reg_sites for r in w.events[nm][0])

    def writes_reg(nm):
        return w.events[nm][1] in reg_sites

    props = {nm for nm in w.events if reads_reg(nm)}
    installs = {nm for nm in w.events if writes_reg(nm) and not reads_reg(nm)}
    allowed = sorted(props | installs)
    st = list(w.initial)
    for s in range(w.n):
        if s not in reg_sites:
            st[s] = 1 if s == src else 0
    start = tuple(st)
    INF = 10 ** 9
    dist = {start: 0}
    dq = deque([start])
    while dq:
        cur = dq.popleft()
        for nm in allowed:
            nxt = w.apply_event(cur, nm)
            if nxt is None or nxt == cur:
                continue
            wgt = 1 if nm in props else 0
            nd = dist[cur] + wgt
            if nd < dist.get(nxt, INF):
                dist[nxt] = nd
                if wgt == 0:
                    dq.appendleft(nxt)
                else:
                    dq.append(nxt)
    vals = [d for s, d in dist.items() if s[dst] == 1]
    return min(vals) if vals else None


def ind_break_counterexample(n, edges, chosen_edges, break_edge):
    """Independent tuple-state check of the same-cost break-repair counterexample."""
    epairs = list(edges)
    lookup = {tuple(sorted(e)): i for i, e in enumerate(epairs)}
    r = len(epairs)
    chosen_idx = {lookup[tuple(sorted(e))] for e in chosen_edges}
    goal_live = tuple([1] * n)

    def is_goal(st):
        live, reg = st
        if live != goal_live:
            return False
        sub = [epairs[i] for i in range(r) if reg[i]]
        return ind_connected(n, sub)

    def constructive_nexts(st):
        live, reg = st
        out = []
        for i, (u, v) in enumerate(epairs):
            if (live[u] or live[v]) and not reg[i]:
                nr = list(reg)
                nr[i] = 1
                out.append((live, tuple(nr)))
            if reg[i]:
                if live[u] and not live[v]:
                    nl = list(live)
                    nl[v] = 1
                    out.append((tuple(nl), reg))
                if live[v] and not live[u]:
                    nl = list(live)
                    nl[u] = 1
                    out.append((tuple(nl), reg))
        return out

    target_reg = tuple(1 if i in chosen_idx else 0 for i in range(r))
    target = (goal_live, target_reg)
    start = (tuple([1] + [0] * (n - 1)), tuple([0] * r))
    dist = {start: 0}
    q = deque([start])
    min_formation = None
    while q:
        st = q.popleft()
        if st == target:
            min_formation = dist[st]
            break
        for nxt in constructive_nexts(st):
            if nxt not in dist:
                dist[nxt] = dist[st] + 1
                q.append(nxt)
    bi = lookup[tuple(sorted(break_edge))]
    broken_reg = list(target_reg)
    broken_reg[bi] = 0
    broken = (goal_live, tuple(broken_reg))
    if is_goal(broken):
        repair = 0
    else:
        repair = None
        rd = {broken: 0}
        rq = deque([broken])
        while rq and repair is None:
            st = rq.popleft()
            for nxt in constructive_nexts(st):
                if nxt in rd:
                    continue
                rd[nxt] = rd[st] + 1
                if is_goal(nxt):
                    repair = rd[nxt]
                    break
                rq.append(nxt)
    remaining = [tuple(sorted(e)) for e in chosen_edges
                 if tuple(sorted(e)) != tuple(sorted(break_edge))]
    return {
        "goal_satisfied": is_goal(target),
        "min_formation_events": min_formation,
        "register_count": len(chosen_idx),
        "edge_is_bridge": not ind_connected(n, remaining),
        "goal_after_break": is_goal(broken),
        "repair_events": repair,
    }


# ---------------------------------------------------------------------------
# Independent endogenous event application, constructive distance and reset BFS
# ---------------------------------------------------------------------------

def ind_endo_apply(n, edges, state, ev):
    """Apply one endogenous event (install/prop/kill/break) to a tuple state."""
    live, reg = state
    parts = ev.split(":")
    kind = parts[0]
    if kind == "install":
        i = int(parts[1])
        u, v = edges[i]
        if not (live[u] or live[v]):
            return None
        nr = list(reg)
        nr[i] = 1
        return (live, tuple(nr))
    if kind == "prop":
        i = int(parts[1])
        target = int(parts[2])
        u, v = edges[i]
        if target not in (u, v):
            return None
        other = v if target == u else u
        if not reg[i] or not live[other]:
            return None
        nl = list(live)
        nl[target] = 1
        return (tuple(nl), reg)
    if kind == "kill":
        v = int(parts[1])
        nl = list(live)
        nl[v] = 0
        return (tuple(nl), reg)
    if kind == "break":
        i = int(parts[1])
        nr = list(reg)
        nr[i] = 0
        return (live, tuple(nr))
    return None


def ind_endo_goal(n, edges, state):
    live, reg = state
    if any(x != 1 for x in live):
        return False
    sub = [edges[i] for i in range(len(edges)) if reg[i]]
    return ind_connected(n, sub)


def ind_replay_actions(n, edges, start_state, actions):
    """Replay reset/install/prop actions; returns (final_state, error_or_None)."""
    st = start_state
    for act in actions:
        if act.startswith("reset:signal:"):
            idx = int(act.split(":")[2])
            if not st[0][idx]:
                return None, f"reset of dead signal {idx}"
            nl = list(st[0])
            nl[idx] = 0
            if sum(nl) == 0:
                return None, "reset leaves no live signal enabler"
            st = (tuple(nl), st[1])
        elif act.startswith("reset:register:"):
            idx = int(act.split(":")[2])
            if not st[1][idx]:
                return None, f"reset of dead register {idx}"
            nr = list(st[1])
            nr[idx] = 0
            st = (st[0], tuple(nr))
        else:
            nxt = ind_endo_apply(n, edges, st, act)
            if nxt is None:
                return None, f"invalid event {act}"
            st = nxt
    return st, None


def ind_reset_covered(start_live, start_reg, actions):
    covered = set()
    for act in actions:
        parts = act.split(":")
        if parts[0] == "reset" and len(parts) == 3:
            covered.add((parts[1], int(parts[2])))
    need = ({("signal", i) for i, v in enumerate(start_live) if v}
            | {("register", i) for i, v in enumerate(start_reg) if v})
    return covered, need


@lru_cache(maxsize=None)
def ind_event_distance(n, edges, live, reg, dst, allow_install, allow_prop):
    """Independent BFS over install/prop events to make site dst live."""
    if live[dst]:
        return 0, ()
    start = (live, reg)

    def nexts(state):
        out = []
        lv, rg = state
        for i, (u, v) in enumerate(edges):
            if allow_install and (lv[u] or lv[v]) and not rg[i]:
                nr = list(rg)
                nr[i] = 1
                out.append(((lv, tuple(nr)), f"install:{i}"))
            if allow_prop and rg[i]:
                if lv[u] and not lv[v]:
                    nl = list(lv)
                    nl[v] = 1
                    out.append(((tuple(nl), rg), f"prop:{i}:{v}"))
                if lv[v] and not lv[u]:
                    nl = list(lv)
                    nl[u] = 1
                    out.append(((tuple(nl), rg), f"prop:{i}:{u}"))
        return out

    dist = {start: 0}
    parent = {}
    q = deque([start])
    while q:
        st = q.popleft()
        for nxt, ev in nexts(st):
            if nxt in dist:
                continue
            dist[nxt] = dist[st] + 1
            parent[nxt] = (st, ev)
            if nxt[0][dst]:
                word = []
                cur = nxt
                while cur != start:
                    prev, pev = parent[cur]
                    word.append(pev)
                    cur = prev
                return dist[nxt], tuple(reversed(word))
            q.append(nxt)
    return None, None


@lru_cache(maxsize=None)
def ind_reset_recovery(n, edges, target_live, target_reg, goal_kind):
    """Independent Dijkstra for interleaved reset cycles.

    goal_kind = 'exact' (final state == target) or 'predicate' (final in O).
    Returns (writes, witness_actions, n_states_explored).
    """
    r = len(edges)
    live_bits = ([(0, i) for i in range(n) if target_live[i]]
                 + [(1, i) for i in range(r) if target_reg[i]])
    m_live = len(live_bits)
    full_mask = (1 << m_live) - 1
    start = (target_live, target_reg, 0)
    target_state = (target_live, target_reg)

    def goal_ok(state):
        if goal_kind == "exact":
            return state == target_state
        return ind_endo_goal(n, edges, state)

    def nexts(state):
        out = []
        lv, rg = state
        for i, (u, v) in enumerate(edges):
            if (lv[u] or lv[v]) and not rg[i]:
                nr = list(rg)
                nr[i] = 1
                out.append(((lv, tuple(nr)), f"install:{i}"))
            if rg[i]:
                if lv[u] and not lv[v]:
                    nl = list(lv)
                    nl[v] = 1
                    out.append(((tuple(nl), rg), f"prop:{i}:{v}"))
                if lv[v] and not lv[u]:
                    nl = list(lv)
                    nl[u] = 1
                    out.append(((tuple(nl), rg), f"prop:{i}:{u}"))
        return out

    import heapq as _hq
    dist = {start: 0}
    parent = {}
    heap = [(0, start)]
    while heap:
        d, key = _hq.heappop(heap)
        if d != dist.get(key):
            continue
        lv, rg, rm = key
        if rm == full_mask and goal_ok((lv, rg)):
            actions = []
            cur = key
            while cur in parent:
                prev, act = parent[cur]
                actions.append(act)
                cur = prev
            return d, tuple(reversed(actions)), len(dist)
        if d > m_live:
            continue
        for k, (kind, idx) in enumerate(live_bits):
            if (rm >> k) & 1:
                continue
            if kind == 0:
                if not lv[idx]:
                    continue
                nl = list(lv)
                nl[idx] = 0
                if sum(nl) == 0:
                    continue
                ns = (tuple(nl), rg, rm | (1 << k))
                label = f"reset:signal:{idx}"
            else:
                if not rg[idx]:
                    continue
                nr = list(rg)
                nr[idx] = 0
                ns = (lv, tuple(nr), rm | (1 << k))
                label = f"reset:register:{idx}"
            if d < dist.get(ns, 10 ** 9):
                dist[ns] = d
                parent[ns] = (key, label)
                _hq.heappush(heap, (d, ns))
        for nxt, ev in nexts((lv, rg)):
            ns = (nxt[0], nxt[1], rm)
            nd = d + 1
            if nd < dist.get(ns, 10 ** 9):
                dist[ns] = nd
                parent[ns] = (key, ev)
                _hq.heappush(heap, (nd, ns))
    return None, None, len(dist)


# ---------------------------------------------------------------------------
# Independent exact Markov solver
# ---------------------------------------------------------------------------

def ind_chain_transitions(M, p):
    """Own transition law construction (separate from b6_core)."""
    p = Fraction(p)
    q = 1 - p
    trans = []
    for k in range(M + 1):
        if k == 0:
            trans.append([(0, Fraction(1))])
            continue
        acc = {}
        for j in range(k + 1):
            pr = Fraction(comb(k, j)) * p ** j * q ** (k - j)
            k2 = 0 if j == k else min(M, k - j + 1)
            acc[k2] = acc.get(k2, Fraction(0)) + pr
        trans.append(list(acc.items()))
    return trans


def ind_chain_solve(M, p):
    """Own exact solve (assert residual)."""
    p = Fraction(p)
    trans = ind_chain_transitions(M, p)
    A = [[Fraction(0)] * M for _ in range(M)]
    b = [Fraction(1)] * M
    for k in range(1, M + 1):
        A[k - 1][k - 1] += 1
        for k2, pr in trans[k]:
            if k2 >= 1:
                A[k - 1][k2 - 1] -= pr
    # Gaussian elimination (own implementation)
    for col in range(M):
        piv = next(r for r in range(col, M) if A[r][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        b[col], b[piv] = b[piv], b[col]
        d = A[col][col]
        A[col] = [x / d for x in A[col]]
        b[col] = b[col] / d
        for r in range(M):
            if r != col and A[r][col] != 0:
                f = A[r][col]
                A[r] = [x - f * y for x, y in zip(A[r], A[col])]
                b[r] = b[r] - f * b[col]
    t = [Fraction(0)] + b
    # residual check
    for k in range(1, M + 1):
        lhs = t[k] - sum(pr * t[k2] for k2, pr in trans[k])
        assert lhs == 1, (M, p, k, lhs)
    return t, trans


# ---------------------------------------------------------------------------
# Checks against results.json
# ---------------------------------------------------------------------------

def run_checks(R: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})

    E = ind_edges()
    S8 = R["structural8"]
    S6 = R["structural6"]

    # ---- structural invariants ----
    ind_frontiers: Dict[str, Dict[int, int]] = {}
    for name, (n, edges) in E.items():
        rec = S8.get(name) or S6.get(name)
        if rec is None:
            continue
        add(f"diameter:{name}", rec["diameter"] == ind_diameter(n, edges),
            f"{rec['diameter']} vs {ind_diameter(n, edges)}")
        add(f"kappa:{name}", rec["vertex_connectivity"] == ind_kappa(n, edges),
            f"{rec['vertex_connectivity']} vs {ind_kappa(n, edges)}")
        add(f"tree_count:{name}", rec["spanning_tree_count"] == ind_tree_count(n, edges),
            f"{rec['spanning_tree_count']} vs {ind_tree_count(n, edges)}")
        fr = rec["diameter_register_frontier"]
        if name == "complete8":
            indf = ind_frontier(n, edges)
            add("frontier:complete8_rule", {int(k): v for k, v in fr["by_edges"].items()} == indf["by_edges"]
                and {int(k): v for k, v in fr["by_diameter"].items()} == indf["by_diameter"])
        else:
            indf = ind_frontier(n, edges)
            add(f"frontier_by_edges:{name}",
                {int(k): v for k, v in fr["by_edges"].items()} == indf["by_edges"],
                f"{fr['by_edges']} vs {indf['by_edges']}")
            add(f"frontier_by_diameter:{name}",
                {int(k): v for k, v in fr["by_diameter"].items()} == indf["by_diameter"],
                f"{fr['by_diameter']} vs {indf['by_diameter']}")
        ind_frontiers[name] = indf["by_diameter"]
        for kk in ("1", "2", "3"):
            add(f"kappa_ge:{name}:{kk}",
                rec["min_edges_kappa_ge"][kk] == ind_kappa_conn(n, edges, int(kk)),
                f"{rec['min_edges_kappa_ge'][kk]} vs {ind_kappa_conn(n, edges, int(kk))}")

    # ---- kappa=1 connectivity price is n-1 (spanning tree), not ceil(n/2) ----
    # The degree-sum price ceil(kappa*n/2) applies only to kappa>=2 (k>=1
    # blocked sites); for kappa=1 (k=0) plain connectivity needs a connected
    # spanning subgraph, exact minimum n-1.  complete8 therefore costs 7
    # connectivity registers, not ceil(8/2)=4.  complete_graph_witnesses covers
    # only kappa>=2 (C5/C6/C8 etc) and does not contradict the n-1 price.
    for nm in ("complete8", "cycle8"):
        n_k1, e_k1 = E[nm]
        k1 = S8[nm]["min_edges_kappa_ge"]["1"]
        ceil_half = (n_k1 + 1) // 2
        add(f"kappa1_spanning_tree:{nm}",
            ind_connected(n_k1, e_k1)
            and k1 == ind_kappa_conn(n_k1, e_k1, 1) == n_k1 - 1
            and k1 != ceil_half,
            f"{k1} vs n-1={n_k1 - 1}, ceil(n/2)={ceil_half}")
    c8 = S8["complete8"]["min_edges_kappa_ge"]
    add("kappa23_complete8_values",
        c8["2"] == ind_kappa_conn(8, E["complete8"][1], 2) == 8
        and c8["3"] == ind_kappa_conn(8, E["complete8"][1], 3) == 12,
        f"kappa2={c8['2']} kappa3={c8['3']}")
    complete6_edges = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    k1_vals = {
        5: ind_kappa_conn(5, E["complete5"][1], 1),
        6: ind_kappa_conn(6, complete6_edges, 1),
        8: ind_kappa_conn(8, E["complete8"][1], 1),
    }
    stored_k1 = {
        5: R["structural5"]["complete5"]["min_edges_kappa_ge"]["1"],
        8: R["structural8"]["complete8"]["min_edges_kappa_ge"]["1"],
    }
    add("complete_kappa1_n_minus_1",
        k1_vals == {5: 4, 6: 5, 8: 7}
        and stored_k1 == {5: 4, 8: 7}
        and all(k1_vals[n_c] == n_c - 1 != (n_c + 1) // 2 for n_c in (5, 6, 8)),
        f"ind={k1_vals} stored={stored_k1}")
    witness_kappas = [int(k.split("_kappa_ge_")[1])
                      for k in R["complete_graph_witnesses"]]
    add("complete_witnesses_scope_kappa_ge_2",
        len(witness_kappas) == 6 and all(k >= 2 for k in witness_kappas),
        f"witness kappa values {sorted(witness_kappas)}")

    # ---- Moore scope: degree 3 permits diameter 2 at n=8 (M_{3,2}=10) ----
    # wagner_M8 is bounded-degree (max degree 3) and realizes diameter 2 at all
    # 12 registers; supplied-diameter>2 bounded-degree geometric worlds cannot.
    w_n, w_edges = E["wagner_M8"]
    w_rec = S8["wagner_M8"]
    w_min_e2 = min([e for d, e in ind_frontiers["wagner_M8"].items() if d <= 2], default=None)
    bd_names = ("path8", "cycle8", "grid2x4", "cube_Q3")
    bd_ok = all(
        S8[nm]["max_degree"] == ind_max_degree(*E[nm]) <= 3
        and S8[nm]["diameter"] == ind_diameter(*E[nm]) > 2
        and S8[nm]["min_registers_for_diameter_le_2"] is None
        and all(d > 2 for d in ind_frontiers[nm])
        for nm in bd_names
    )
    moore_ok = (
        w_rec["max_degree"] == ind_max_degree(w_n, w_edges) == 3
        and w_rec["diameter"] == ind_diameter(w_n, w_edges) == 2
        and w_rec["min_registers_for_diameter_le_2"] == w_min_e2 == 12
        and ind_frontiers["wagner_M8"].get(2) == 12
        and bd_ok
    )
    add("moore_scope_degree3_diameter2", moore_ok,
        f"wagner deg={w_rec['max_degree']} diam={w_rec['diameter']} "
        f"min_e_d2={w_rec['min_registers_for_diameter_le_2']}; bd_ok={bd_ok}")

    # ---- frontier monotonicity and witness validity ----
    for name, rec in S8.items():
        n, edges = E[name]
        fr = rec["diameter_register_frontier"]
        by_e = {int(k): v for k, v in fr["by_edges"].items()}
        es = sorted(by_e)
        mono = all(by_e[es[i]] >= by_e[es[i + 1]] for i in range(len(es) - 1))
        add(f"frontier_monotone:{name}", mono, str(by_e))
        if "witness_by_edges" in fr:
            for e_str, w in fr["witness_by_edges"].items():
                w = [tuple(sorted(x)) for x in w]
                ok = (len(w) == int(e_str) and all(x in [tuple(sorted(y)) for y in edges] for x in w)
                      and ind_diameter(n, w) == by_e[int(e_str)])
                add(f"frontier_witness:{name}:{e_str}", ok)
        # tree-budget value equals MDST diameter
        if 7 in by_e:
            add(f"tree_budget_eq_mdst:{name}", by_e[7] == rec["mdst"]["min_diameter"],
                f"{by_e[7]} vs {rec['mdst']['min_diameter']}")

    # ---- endogenous n=5 and n=6 (tuple BFS independent) ----
    endo = dict(R["endogenous5"])
    endo.update(R["endogenous6"])
    for name, rec in endo.items():
        n, edges = E[name]
        ind = ind_endogenous(n, edges)
        add(f"endo_min_formation:{name}", rec["min_formation_cost"] == ind["min_formation_cost"],
            f"{rec['min_formation_cost']} vs {ind['min_formation_cost']}")
        add(f"endo_goal_states_at_min:{name}",
            rec["goal_states_at_min"] == ind["goal_states_at_min"],
            f"{rec['goal_states_at_min']} vs {ind['goal_states_at_min']}")
        add(f"endo_reachable_states:{name}",
            rec["n_reachable_states"] == ind["n_reachable_states"],
            f"{rec['n_reachable_states']} vs {ind['n_reachable_states']}")
        add(f"endo_identity_2n_minus_2:{name}",
            rec["min_formation_cost"] == 2 * (n - 1), rec["min_formation_cost"])
        add(f"endo_goal_equals_tau:{name}",
            rec["goal_states_at_min"] == rec["spanning_tree_count"])

    # ---- repair costs independent on n=5, path6, cycle6, star6 ----
    small = ["path5", "cycle5", "star5", "complete5", "path6", "cycle6", "grid2x3", "star6", "K3,3"]
    for name in small:
        rec = endo[name]
        n, edges = E[name]
        mdst_w = None
        for store in (R["structural8"], R["structural6"], R["structural5"]):
            if name in store:
                mdst_w = store[name]["mdst"]["witness"]
        assert mdst_w is not None, name
        tree_w = [tuple(sorted(x)) for x in mdst_w]
        ind = ind_repair_costs(n, edges, tree_w)
        add(f"repair_single_kill:{name}",
            sorted(set(ind["single_kill"].values())) == rec["repair_single_kill"]["finite_costs"]
            and rec["repair_single_kill"]["n_unreachable"] == 0,
            f"{sorted(set(ind['single_kill'].values()))} vs {rec['repair_single_kill']['finite_costs']}")
        add(f"repair_single_break:{name}",
            sorted(set(ind["single_break"].values())) == rec["repair_single_tree_break"]["finite_costs"]
            and rec["repair_single_tree_break"]["n_unreachable"] == 0,
            f"{sorted(set(ind['single_break'].values()))} vs {rec['repair_single_tree_break']['finite_costs']}")
        add(f"repair_pair_kill:{name}",
            sorted(set(ind["pair_kill"].values())) == rec["repair_pair_kill"]["finite_costs"],
            f"{sorted(set(ind['pair_kill'].values()))} vs {rec['repair_pair_kill']['finite_costs']}")
        add(f"repair_kill_all_unreachable:{name}",
            (ind["kill_all"] >= INF) == rec["kill_all_unreachable"] and rec["kill_all_unreachable"],
            f"{ind['kill_all']} vs {rec['kill_all_unreachable']}")

    # complete-graph register witnesses (constructive attainability of the bound)
    import re as _re
    for key, rec in R["complete_graph_witnesses"].items():
        mm = _re.match(r"K(\d+)_kappa_ge_(\d+)", key)
        n_w, kappa = int(mm.group(1)), int(mm.group(2))
        w = [tuple(sorted(e)) for e in rec["witness"]]
        complete_edges = [(i, j) for i in range(n_w) for j in range(i + 1, n_w)]
        bound = (kappa * n_w + 1) // 2
        ok = (all(e in complete_edges for e in w)
              and len(w) == rec["witness_edges"]
              and ind_kappa(n_w, w) == rec["witness_kappa"]
              and ind_kappa(n_w, w) >= kappa
              and rec["witness_edges"] == bound
              and rec["lower_bound_degree_sum"] == bound
              and rec["attains_bound"] is True)
        add(f"complete_witness:{key}", ok, f"n={n_w} kappa={kappa}")
    for name, n_w in (("complete8", 8), ("complete5", 5)):
        store = R["structural8"] if name == "complete8" else R["structural5"]
        for kappa in (2, 3):
            bound = (kappa * n_w + 1) // 2
            add(f"complete_bound:{name}:{kappa}",
                store[name]["min_edges_kappa_ge"][str(kappa)] == bound,
                f"{store[name]['min_edges_kappa_ge'][str(kappa)]} vs {bound}")

    # ---- layer separation ----
    L = R["layer_separation"]
    ws = ind_direct_relay_worlds()
    eq = ind_trace_equiv(ws["direct"], ws["direct"].initial, ws["relay"], ws["relay"].initial,
                         (0, 2), ("pulse", "reset1", "toggle"))
    add("direct_relay_equivalent", eq["equivalent"] and L["direct_vs_relay"]["equivalence"]["equivalent"],
        str(eq))
    add("direct_relay_relation_size", eq["relation_size"] == L["direct_vs_relay"]["equivalence"]["relation_size"],
        f"{eq['relation_size']} vs {L['direct_vs_relay']['equivalence']['relation_size']}")
    enr = ind_trace_equiv(ws["direct"], ws["direct"].initial, ws["relay"], ws["relay"].initial,
                          (0, 1, 2), ("pulse", "reset1", "toggle"))
    add("direct_relay_enriched_separated",
        (not enr["equivalent"]) and (not L["direct_vs_relay"]["enriched_equivalence"]["equivalent"])
        and enr["witness_word"] == L["direct_vs_relay"]["enriched_equivalence"]["witness_word"],
        str(enr))
    dead = ind_trace_equiv(ws["relay"], ws["relay"].initial, ws["dead"], ws["dead"].initial,
                           (0, 2), ("pulse", "reset1", "toggle"))
    add("dead_supplied_link_equivalent",
        dead["equivalent"] and L["supplied_dead_link_unobservable"]["equivalence_reads_0_2"]["equivalent"],
        str(dead))
    dsu = L["supplied_dead_link_unobservable"]
    relay_pot = ind_link_distance(ws["relay"], 0, 2)
    dead_pot = ind_link_distance(ws["dead"], 0, 2)
    relay_exec = ind_executable_propagation_distance(ws["relay"], 0, 2)
    dead_exec = ind_executable_propagation_distance(ws["dead"], 0, 2)
    add("dead_supplied_potential_hop_distinction",
        dsu["relay_potential_hop_distance_0_to_2"] == relay_pot == 2
        and dsu["dead_supplied_potential_hop_distance_0_to_2"] == dead_pot == 1,
        f"relay {relay_pot} dead {dead_pot}")
    add("dead_supplied_executable_propagation_distinction",
        dsu["relay_executable_propagation_distance_0_to_2"] == relay_exec == 2
        and dsu["dead_supplied_executable_propagation_distance_0_to_2"] == dead_exec == 2,
        f"relay {relay_exec} dead {dead_exec}")
    # observer-world transition semantics: propagation requires active link
    # registers, installs require a live endpoint, and all resource claims are
    # computed from the raw transition system (direct all-live is unreachable).
    D_w, R_w = ws["direct"], ws["relay"]
    gate_ok = (
        D_w.apply_event((1, 0, 0, 0), "d_prop") is None
        and D_w.apply_event((1, 0, 0, 1), "d_prop") == (1, 0, 1, 1)
        and D_w.apply_event((0, 0, 1, 1), "d_prop") is None
        and D_w.apply_event((0, 0, 0, 0), "d_install") is None
        and D_w.apply_event((1, 0, 0, 0), "d_install") == (1, 0, 0, 1)
        and R_w.apply_event((1, 0, 0, 0, 0), "r_copy01") is None
        and R_w.apply_event((1, 0, 0, 1, 0), "r_copy01") == (1, 1, 0, 1, 0)
        and R_w.apply_event((0, 1, 0, 1, 0), "r_copy01") is None
        and R_w.apply_event((1, 1, 0, 1, 0), "r_copy12") is None
        and R_w.apply_event((1, 1, 0, 1, 1), "r_copy12") == (1, 1, 1, 1, 1)
        and R_w.apply_event((1, 0, 0, 1, 1), "r_copy12") is None
        and R_w.apply_event((0, 0, 0, 0, 0), "r_install_a") is None
        and R_w.apply_event((0, 1, 0, 0, 0), "r_install_a") == (0, 1, 0, 1, 0)
    )
    add("observer_propagation_requires_active_register", gate_ok)

    for label, data, mw in (("direct", L["direct_vs_relay"]["direct"], D_w),
                            ("relay", L["direct_vs_relay"]["relay"], R_w)):
        reach = ind_raw_reachable(mw)
        all_live = tuple([1] * mw.n)
        max_live = max(sum(s) for s in reach)
        max_state = max(sorted(reach), key=sum)
        pulse_final = mw.apply(mw.initial, "pulse")
        pulse_live = sum(1 for v in pulse_final if v == 1)
        add(f"all_live_reachable:{label}",
            data["all_live_reachable"] == (all_live in reach),
            f"{data['all_live_reachable']} vs {all_live in reach}")
        add(f"reachable_state_count:{label}",
            data["reachable_state_count"] == len(reach),
            f"{data['reachable_state_count']} vs {len(reach)}")
        add(f"max_reachable_live_bits:{label}",
            data["max_reachable_live_bits"] == max_live,
            f"{data['max_reachable_live_bits']} vs {max_live}")
        add(f"max_reachable_live_witness:{label}",
            tuple(data["max_reachable_live_state_witness"]) == max_state)
        add(f"pulse_final_state:{label}",
            tuple(data["pulse_final_state"]) == pulse_final)
        add(f"pulse_live_bits:{label}",
            data["n_required_live_bits_for_pulse"] == pulse_live,
            f"{data['n_required_live_bits_for_pulse']} vs {pulse_live}")
        add(f"pulse_event_count:{label}",
            data["pulse_event_count"] == len(mw.protocols["pulse"]))
        add(f"pulse_install_events:{label}",
            data["pulse_install_event_count"] ==
            sum(1 for nm in mw.protocols["pulse"]
                if mw.events[nm][1] in set(mw.regs.values())))
        add(f"pulse_propagation_events:{label}",
            data["pulse_propagation_event_count"] ==
            sum(1 for nm in mw.protocols["pulse"]
                if any(r in set(mw.regs.values()) for r in mw.events[nm][0])))
        exec_prop_ind = ind_executable_propagation_distance(mw, 0, 2)
        pot_ind = ind_link_distance(mw, 0, 2)
        add(f"executable_propagation_distance_0_2:{label}",
            data["executable_propagation_distance_0_to_2"] == exec_prop_ind,
            f"{data['executable_propagation_distance_0_to_2']} vs {exec_prop_ind}")
        add(f"potential_hop_distance_0_2:{label}",
            data["potential_hop_distance_0_to_2"] == pot_ind,
            f"{data['potential_hop_distance_0_to_2']} vs {pot_ind}")
        rep = data["executable_propagation_report_0_to_2"]
        add(f"executable_propagation_report:{label}",
            rep["executable_propagation_events"] == exec_prop_ind
            and rep["potential_hop_distance"] == pot_ind
            and rep["witness_propagation_event_count"] == exec_prop_ind
            and rep["witness_constructive_events"] == len(rep["witness_events"]),
            f"{rep['executable_propagation_events']} vs {exec_prop_ind}")
        cyc_all = ind_interleaved_cycle(mw, all_live)
        stored_all_costs = {
            int(k): v for k, v in
            data["maintenance_cycle_report_all_live"]["single_reset_repair_costs"].items()
        }
        add(f"all_live_maintenance:{label}",
            data["maintenance_writes_per_cycle_all_live"] == cyc_all["exact"]
            and data["maintenance_cycle_report_all_live"]["target_reachable_from_initial"]
            == cyc_all["target_reachable_from_initial"]
            and stored_all_costs == cyc_all["single_reset_costs"],
            f"{data['maintenance_writes_per_cycle_all_live']} vs {cyc_all['exact']}")
        cyc_max = ind_interleaved_cycle(mw, max_state)
        stored_max_costs = {
            int(k): v for k, v in
            data["maintenance_cycle_report_max_reachable_live_support"]["single_reset_repair_costs"].items()
        }
        add(f"max_support_maintenance:{label}",
            data["maintenance_writes_per_cycle_max_reachable_live_support"] == cyc_max["exact"]
            and data["maintenance_cycle_report_max_reachable_live_support"]["interleaved_reset_lower_bound_writes"] == cyc_max["lower"]
            and data["maintenance_cycle_report_max_reachable_live_support"]["sequential_immediate_repair_upper_bound_writes"] == cyc_max["upper"]
            and data["maintenance_cycle_report_max_reachable_live_support"]["all_single_resets_repairable"] == cyc_max["all_single_resets_repairable"]
            and stored_max_costs == cyc_max["single_reset_costs"],
            f"{data['maintenance_writes_per_cycle_max_reachable_live_support']} vs {cyc_max['exact']}")
    # same realized path claim
    for name, rec in L["same_realized_path_different_supplied"].items():
        n, edges = E[name]
        hp = S8[name]["hamiltonian_path"]
        pe = [tuple(sorted((a, b))) for a, b in zip(hp, hp[1:])]
        ok = (len(hp) == n and len(set(hp)) == n
              and all(e in [tuple(sorted(x)) for x in edges] for e in pe)
              and ind_diameter(n, pe) == rec["realized_path_diameter"]
              and rec["realized_registers"] == n - 1
              and rec["maintenance_writes_per_cycle"] == 2 * n - 1
              and rec["supplied_diameter"] == ind_diameter(n, edges)
              and rec["supplied_kappa"] == ind_kappa(n, edges))
        add(f"same_realized_path:{name}", ok, str(hp))
    # same supplied different realized
    g = L["same_supplied_different_realized"]
    add("same_supplied_diff_realized", g["realized_tree_registers_7_diameter"] != g["realized_8_registers_diameter"],
        str(g))

    # ---- writable-damage same-cost break-repair counterexample on complete5 ----
    cx = R["writable_damage_break_counterexample"]
    n5, edges5 = E["complete5"]
    break_edge = tuple(sorted(cx["break_edge"]))
    add("break_cex:world_and_edge",
        cx["world"] == "complete5" and cx["n"] == 5 and break_edge == (3, 4)
        and cx["m_supplied_edges"] == 10 and cx["same_register_count"] == 5
        and cx["same_construction_cost_events"] == 9)
    repair_vals_expected = []
    formation_vals = []
    for name, rec in cx["networks"].items():
        es = [tuple(sorted(e)) for e in rec["edges"]]
        ind = ind_break_counterexample(n5, edges5, es, break_edge)
        add(f"break_cex:{name}:construction",
            rec["min_construction_events_from_one_seed"] == ind["min_formation_events"] == 9,
            f"{rec['min_construction_events_from_one_seed']} vs {ind['min_formation_events']}")
        add(f"break_cex:{name}:repair",
            rec["repair_events_after_break34"] == ind["repair_events"],
            f"{rec['repair_events_after_break34']} vs {ind['repair_events']}")
        add(f"break_cex:{name}:bridge",
            rec["edge34_is_bridge"] == ind["edge_is_bridge"]
            and rec["goal_satisfied"] is True and rec["goal_satisfied_after_break34"] == ind["goal_after_break"],
            f"{rec['edge34_is_bridge']} vs {ind['edge_is_bridge']}")
        add(f"break_cex:{name}:register_count",
            rec["register_count"] == ind["register_count"] == 5
            and rec["goal_satisfied"] == ind["goal_satisfied"] is True)
        repair_vals_expected.append(rec["repair_events_after_break34"])
        formation_vals.append(rec["min_construction_events_from_one_seed"])
    add("break_cex:same_cost_0_vs_1_repair",
        sorted(repair_vals_expected) == [0, 1]
        and cx["repair_event_values"] == [0, 1]
        and formation_vals == [9, 9],
        f"repair={sorted(repair_vals_expected)} formation={formation_vals}")

    # ---- constructive vs realized distance (complete5 damaged P5) ----
    cd = R["constructive_distance_vs_realized_distance"]
    n5d, edges5d = E["complete5"]
    edges5t = tuple(edges5d)
    path_edges = [(0, 1), (1, 2), (2, 3), (3, 4)]
    path_set = {tuple(sorted(e)) for e in path_edges}
    path_reg = tuple(1 if tuple(sorted(e)) in path_set else 0 for e in edges5d)
    source_set = {tuple(sorted(tuple(e))) for e in cd["source_goal_edges"]}
    source_reg = tuple(1 if tuple(sorted(e)) in source_set else 0 for e in edges5d)
    source_state = (tuple([1] * 5), source_reg)
    damaged_state = ((1, 0, 0, 0, 0), path_reg)
    start_one_seed = ((1, 0, 0, 0, 0), tuple([0] * len(edges5d)))
    add("constructive_dist:world_and_target",
        cd["world"] == "complete5" and cd["n"] == 5
        and cd["m_supplied_edges"] == 10
        and ind_endo_goal(n5d, edges5t, source_state)
        and [tuple(sorted(e)) for e in cd["source_goal_edges"]]
        == sorted(tuple(sorted(e)) for e in [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]),
        str(cd["source_goal_edges"]))
    form_word = tuple(cd["formation_witness_word"])
    st_form, err_form = ind_replay_actions(n5d, edges5t, start_one_seed, form_word)
    add("constructive_dist:formation_witness",
        st_form == source_state
        and len(form_word) == cd["formation_events_from_one_seed"] == 9,
        f"err={err_form} len={len(form_word)}")
    dmg_word = tuple(cd["damage_word_from_goal"])
    st_dmg, err_dmg = ind_replay_actions(n5d, edges5t, source_state, dmg_word)
    add("constructive_dist:damage_witness",
        st_dmg == damaged_state
        and cd["damaged_state_live_bits"] == [1, 0, 0, 0, 0]
        and cd["damaged_state_register_mask"]
        == sum((1 << i) for i, b in enumerate(path_reg) if b)
        and [tuple(sorted(e)) for e in cd["realized_edges"]]
        == [(0, 1), (1, 2), (2, 3), (3, 4)]
        and cd["reachable_from_initial"] is True,
        f"err={err_dmg}")
    st_reach, err_reach = ind_replay_actions(
        n5d, edges5t, start_one_seed, tuple(cd["reachable_from_initial_witness"]))
    add("constructive_dist:reachable_from_initial_witness",
        st_reach == damaged_state, str(err_reach))
    d_real_ind = ind_dist(5, path_edges, 0)[4]
    d_prop_ind, w_prop_ind = ind_event_distance(
        n5d, edges5t, damaged_state[0], damaged_state[1], 4, False, True)
    d_cons_ind, w_cons_ind = ind_event_distance(
        n5d, edges5t, damaged_state[0], damaged_state[1], 4, True, True)
    add("constructive_dist:realized_graph_distance",
        cd["realized_graph_distance_0_to_4"] == d_real_ind == 4,
        f"{cd['realized_graph_distance_0_to_4']} vs {d_real_ind}")
    add("constructive_dist:frozen_register_distance",
        cd["frozen_register_prop_distance_0_to_4"] == d_prop_ind == 4
        and w_prop_ind is not None
        and tuple(cd["frozen_register_witness_word"]) == tuple(w_prop_ind),
        f"{cd['frozen_register_prop_distance_0_to_4']} vs {d_prop_ind}")
    add("constructive_dist:constructive_distance",
        cd["executable_constructive_distance_0_to_4"] == d_cons_ind == 2
        and cd["executable_constructive_witness_word"] == ["install:3", "prop:3:4"]
        and w_cons_ind is not None
        and tuple(cd["executable_constructive_witness_word"]) == tuple(w_cons_ind),
        f"{cd['executable_constructive_distance_0_to_4']} vs {d_cons_ind}; "
        f"{cd['executable_constructive_witness_word']} vs {w_cons_ind}")
    st_cons, err_cons = ind_replay_actions(
        n5d, edges5t, damaged_state, tuple(cd["executable_constructive_witness_word"]))
    add("constructive_dist:constructive_witness_replay",
        st_cons is not None and st_cons[0][4] == 1
        and len(cd["executable_constructive_witness_word"]) == 2,
        str(err_cons))
    add("constructive_dist:unique_live_source_condition",
        cd["unique_live_source"] is True
        and cd["damaged_state_live_sites"] == [0]
        and cd["graph_distance_from_live_source_set_to_4"] == 4
        and cd["frozen_register_prop_equals_source_specific_graph_distance"] is True
        and cd["executable_constructive_changes_distance_via_install_shortcut"] is True
        and ind_endo_apply(n5d, edges5t, damaged_state, "prop:9:4") is None
        and d_prop_ind == d_real_ind == 4 and d_cons_ind == 2 and d_cons_ind < d_real_ind,
        f"real={d_real_ind} prop={d_prop_ind} cons={d_cons_ind}")
    add("constructive_dist:equality_conditions_documented",
        "min_{u in L(s)} d_H(u,v)" in cd["effective_distance_definition"]
        and "nearest live source" in cd["equality_conditions"]["prop_only_vs_source_specific_graph_distance"]
        and "no install shortcut" in cd["equality_conditions"]["executable_constructive_vs_source_specific_graph_distance"],
        cd["effective_distance_definition"])

    # ---- live-source-set counterexample on the same reachable realized path ----
    ls = cd["live_source_set_counterexample"]
    live_state = ((1, 0, 0, 1, 0), path_reg)
    add("live_source_cex:world_and_target",
        ls["world"] == "complete5" and ls["n"] == 5 and ls["m_supplied_edges"] == 10
        and ls["reachable_from_initial"] is True
        and ls["damaged_state_live_bits"] == [1, 0, 0, 1, 0]
        and ls["damaged_state_live_sites"] == [0, 3]
        and ls["damaged_state_register_mask"]
        == sum((1 << i) for i, b in enumerate(path_reg) if b)
        and [tuple(sorted(e)) for e in ls["realized_edges"]]
        == [(0, 1), (1, 2), (2, 3), (3, 4)],
        str(ls["realized_edges"]))
    ls_form = tuple(ls["formation_witness_word"])
    st_ls_form, err_ls_form = ind_replay_actions(n5d, edges5t, start_one_seed, ls_form)
    add("live_source_cex:formation_witness",
        st_ls_form == source_state
        and len(ls_form) == ls["formation_events_from_one_seed"] == 9,
        f"err={err_ls_form} len={len(ls_form)}")
    ls_dmg = tuple(ls["damage_word_from_goal"])
    st_ls_dmg, err_ls_dmg = ind_replay_actions(n5d, edges5t, source_state, ls_dmg)
    add("live_source_cex:damage_witness",
        st_ls_dmg == live_state
        and ls["damage_word_from_goal"] == ["break:3", "kill:1", "kill:2", "kill:4"],
        f"err={err_ls_dmg}")
    st_ls_reach, err_ls_reach = ind_replay_actions(
        n5d, edges5t, start_one_seed, tuple(ls["reachable_from_initial_witness"]))
    add("live_source_cex:reachable_from_initial_witness",
        st_ls_reach == live_state, str(err_ls_reach))
    ls_source = ind_dist(5, path_edges, 0)[4]
    ls_min = min(ind_dist(5, path_edges, u)[4] for u in (0, 3))
    ls_prop, ls_prop_word = ind_event_distance(
        n5d, edges5t, live_state[0], live_state[1], 4, False, True)
    ls_cons, ls_cons_word = ind_event_distance(
        n5d, edges5t, live_state[0], live_state[1], 4, True, True)
    add("live_source_cex:source_specific_graph_distance",
        ls["realized_graph_distance_0_to_4"] == ls_source == 4,
        f"{ls['realized_graph_distance_0_to_4']} vs {ls_source}")
    add("live_source_cex:live_source_min_graph_distance",
        ls["graph_distance_from_live_source_set_to_4"] == ls_min == 1
        and ls["nearest_live_source_for_target_4"] == 3
        and ls_min == min(ind_dist(5, path_edges, u)[4]
                          for u in ls["damaged_state_live_sites"]),
        f"{ls['graph_distance_from_live_source_set_to_4']} vs {ls_min}")
    add("live_source_cex:frozen_prop_distance",
        ls["frozen_register_prop_distance_live_set_to_4"] == ls_prop == 1
        and ls_prop_word is not None
        and tuple(ls["frozen_register_witness_word"]) == tuple(ls_prop_word)
        and tuple(ls_prop_word) == ("prop:9:4",),
        f"{ls['frozen_register_prop_distance_live_set_to_4']} vs {ls_prop}; "
        f"{ls['frozen_register_witness_word']} vs {ls_prop_word}")
    add("live_source_cex:constructive_distance",
        ls["executable_constructive_distance_live_set_to_4"] == ls_cons == 1
        and ls_cons_word is not None
        and tuple(ls["executable_constructive_witness_word"]) == tuple(ls_cons_word)
        and tuple(ls_cons_word) == ("prop:9:4",),
        f"{ls['executable_constructive_distance_live_set_to_4']} vs {ls_cons}")
    st_ls_cons, err_ls_cons = ind_replay_actions(
        n5d, edges5t, live_state, tuple(ls["executable_constructive_witness_word"]))
    add("live_source_cex:constructive_witness_replay",
        st_ls_cons is not None and st_ls_cons[0][4] == 1
        and live_state[0][4] == 0
        and ind_endo_apply(n5d, edges5t, live_state, "prop:9:4") == st_ls_cons,
        str(err_ls_cons))
    add("live_source_cex:frozen_registers_alone_insufficient",
        ls["frozen_registers_alone_sufficient_for_source_specific_equality"] is False
        and ls_prop == 1 < ls_source == 4
        and ls["graph_distance_from_live_source_set_to_4"] == 1,
        f"d_H(0,4)={ls_source} prop={ls_prop}")

    # ---- reset recovery: exact restoration vs predicate recovery ----
    rr = R["reset_recovery_costs"]
    n5c, edges5c = E["cycle5"]
    edges5ct = tuple(edges5c)
    target_live = tuple([1] * 5)
    reset_cases = (
        ("cycle5_full_cycle_realization",
         [(0, 1), (0, 4), (1, 2), (2, 3), (3, 4)], 10, 9, 10),
        ("cycle5_spanning_tree_realization",
         [(0, 1), (1, 2), (2, 3), (3, 4)], 9, 9, 9),
    )
    for label, tedges, exp_exact, exp_pred, exp_M in reset_cases:
        rec = rr[label]
        tset = {tuple(sorted(e)) for e in tedges}
        treg = tuple(1 if tuple(sorted(e)) in tset else 0 for e in edges5c)
        tstate = (target_live, treg)
        add(f"reset_recovery:{label}:target",
            rec["n"] == 5 and rec["m_supplied_edges"] == 5
            and rec["target_live_bits"] == [1] * 5
            and rec["target_register_count"] == len(tedges)
            and rec["target_goal_satisfied"] is True
            and [tuple(sorted(e)) for e in rec["target_edges"]]
            == sorted(tuple(sorted(e)) for e in tedges)
            and rec["n_initially_live_bits"] == exp_M,
            f"M={rec['n_initially_live_bits']} vs {exp_M}")
        add(f"reset_recovery:{label}:bounds",
            rec["exact_restoration_lower_bound"] == exp_exact
            and rec["predicate_recovery_lower_bound"] == exp_pred,
            f"{rec['exact_restoration_lower_bound']}/{rec['predicate_recovery_lower_bound']}")
        add(f"reset_recovery:{label}:writes",
            rec["exact_restoration_writes"] == exp_exact
            and rec["exact_restoration_matches_lower_bound"] is True
            and rec["predicate_recovery_writes"] == exp_pred
            and rec["predicate_recovery_matches_lower_bound"] is True,
            f"{rec['exact_restoration_writes']}/{rec['predicate_recovery_writes']}")
        ind_exact, _wa, _nse = ind_reset_recovery(
            n5c, edges5ct, target_live, treg, "exact")
        ind_pred, _wb, _nsp = ind_reset_recovery(
            n5c, edges5ct, target_live, treg, "predicate")
        add(f"reset_recovery:{label}:independent",
            ind_exact == exp_exact and ind_pred == exp_pred
            and rec["exact_restoration_writes"] == ind_exact
            and rec["predicate_recovery_writes"] == ind_pred,
            f"ind exact={ind_exact} pred={ind_pred}")
        for kind, goal_kind in (("exact_restoration", "exact"),
                                ("predicate_recovery", "predicate")):
            acts = tuple(rec[f"{kind}_witness_actions"])
            st_end, werr = ind_replay_actions(n5c, edges5ct, tstate, acts)
            covered, need = ind_reset_covered(target_live, treg, acts)
            n_constructive = sum(1 for a in acts if not a.startswith("reset:"))
            if goal_kind == "exact":
                goal_ok = st_end == tstate
            else:
                goal_ok = st_end is not None and ind_endo_goal(n5c, edges5ct, st_end)
            add(f"reset_recovery:{label}:{kind}:witness",
                st_end is not None and goal_ok and covered == need
                and n_constructive == rec[f"{kind}_writes"] and werr is None,
                f"err={werr} goal={goal_ok} covered={covered == need} "
                f"writes={n_constructive} vs {rec[f'{kind}_writes']}")

    # ---- headline consistency for the new qualifications ----
    mi = R["headline"]["maintenance_identity"]
    add("headline:maintenance_exact_vs_predicate",
        mi["cycle5_exact_restoration_writes"] == 10
        and mi["cycle5_predicate_recovery_writes"] == 9
        and mi["cycle5_initially_live_bits"] == 10
        and mi["cycle5_exact_restoration_lower_bound"] == 10
        and mi["cycle5_predicate_recovery_lower_bound"] == 9
        and mi["n6_minimum_writes_per_cycle"] == 11
        and mi["n8_minimum_writes_per_cycle"] == 15
        and "exact restoration" in mi["statement"]
        and "9" in mi["statement"],
        str({k: mi[k] for k in mi if k != "statement"}))
    cdb = R["headline"]["constructive_distance_brief"]
    add("headline:constructive_distance",
        cdb["realized_graph_distance_0_to_4"] == 4
        and cdb["frozen_register_prop_distance_0_to_4"] == 4
        and cdb["executable_constructive_distance_0_to_4"] == 2
        and cdb["executable_constructive_witness_word"] == ["install:3", "prop:3:4"]
        and cdb["unique_live_source"] is True
        and cdb["frozen_register_prop_equals_source_specific_graph_distance"] is True
        and cdb["executable_constructive_changes_distance_via_install_shortcut"] is True
        and cdb["live_source_set_counterexample"]["live_sites"] == [0, 3]
        and cdb["live_source_set_counterexample"]["realized_graph_distance_0_to_4"] == 4
        and cdb["live_source_set_counterexample"]["frozen_register_prop_distance_live_set_to_4"] == 1
        and cdb["live_source_set_counterexample"]["executable_constructive_distance_live_set_to_4"] == 1
        and cdb["live_source_set_counterexample"]["executable_constructive_witness_word"] == ["prop:9:4"]
        and cdb["live_source_set_counterexample"]["frozen_registers_alone_sufficient_for_source_specific_equality"] is False
        and "min_{u in L(s)}" in cdb["scope"],
        str(cdb))

    # ---- stochastic ----
    st = R["stochastic"]
    di = st["drift_identity"]
    drift_record_ok = (
        di["full_occupancy_strictly_negative"] is True
        and di["bernoulli_bound_verified"] is True
        and di["verified_exact_on_M_5_9_15"] is True
        and di["difference_verified_exact_on_M_5_9_15"] is True
    )
    # drift identities, boundary-corrected differences, full-occupancy
    # negativity and capacity threshold across the whole exact grid
    for p_str in ("1/4", "1/6", "1/10", "1/20"):
        p = Fraction(p_str)
        kcap = out_kcap(p)
        grid_ok = True
        detail = ""
        for M in (5, 7, 9, 11, 13, 15):
            row = st["grid"][f"M={M},p={p_str}"]
            trans = ind_chain_transitions(M, p)
            dr = [sum(pr * (k2 - k) for k2, pr in trans[k]) for k in range(M + 1)]
            interior_ok = all(dr[k] == 1 - p * k - p ** k for k in range(1, M))
            top_ok = (dr[M] == 1 - p * M - p ** M - (1 - p) ** M
                      and dr[M] < 0 and dr[M] <= -(p ** M))
            diff_ok = (all(dr[k] - dr[k + 1] == p - p ** k * (1 - p)
                           for k in range(1, M - 1))
                       and dr[M - 1] - dr[M] == p - p ** (M - 1) * (1 - p) + (1 - p) ** M)
            pos = [k for k in range(1, M) if dr[k] > 0]
            row_ok = (
                row["drift_at_M"] == f"{dr[M].numerator}/{dr[M].denominator}"
                and row["drift_at_M_negative"] is True
                and row["drift_at_M_le_minus_p_to_M"] is True
                and row["M_minus_1_le_k_cap"] == (M - 1 <= kcap)
                and row["all_interior_positive"] == (pos == list(range(1, M)))
                and row["max_interior_positive_drift_k"] == (max(pos) if pos else None)
            )
            if not (interior_ok and top_ok and diff_ok and row_ok):
                grid_ok = False
                detail = f"M={M} interior={interior_ok} top={top_ok} diff={diff_ok} row={row_ok}"
                break
        cap_rec = st["capacity_threshold"][p_str]
        cap_ok = (cap_rec["k_cap"] == kcap
                  and cap_rec["full_occupancy_strictly_negative"] is True)
        row15 = st["grid"][f"M=15,p={p_str}"]
        add(f"capacity:{p_str}", grid_ok and cap_ok and drift_record_ok
            and row15["max_interior_positive_drift_k"] == min(kcap, 14),
            detail or f"{row15['max_interior_positive_drift_k']} vs {min(kcap, 14)}; k_cap={kcap}")
    # direction example: at p=1/16 additional registers lower tolerable p:
    # M=15 penultimate k=14 positive; M=20 penultimate k=19 negative
    ex = st["penultimate_direction_example_p_1_16"]
    p16 = Fraction(1, 16)
    tr15 = ind_chain_transitions(15, p16)
    tr20 = ind_chain_transitions(20, p16)
    dr15 = [sum(pr * (k2 - k) for k2, pr in tr15[k]) for k in range(16)]
    dr20 = [sum(pr * (k2 - k) for k2, pr in tr20[k]) for k in range(21)]
    ex_ok = (
        ex["p"] == "1/16"
        and ex["k_cap"] == out_kcap(p16) == 15
        and ex["threshold_M_all_nonfull_positive"] == 16
        and ex["M_15_tree_e7"]["M"] == 15
        and ex["M_15_tree_e7"]["penultimate_k"] == 14
        and ex["M_15_tree_e7"]["penultimate_drift"]
        == f"{dr15[14].numerator}/{dr15[14].denominator}"
        and dr15[14] > 0
        and ex["M_15_tree_e7"]["penultimate_drift_positive"] is True
        and ex["M_15_tree_e7"]["all_nonfull_positive"]
        == all(dr15[k] > 0 for k in range(1, 15))
        and ex["M_20_wagner_e12"]["M"] == 20
        and ex["M_20_wagner_e12"]["penultimate_k"] == 19
        and ex["M_20_wagner_e12"]["penultimate_drift"]
        == f"{dr20[19].numerator}/{dr20[19].denominator}"
        and dr20[19] < 0
        and ex["M_20_wagner_e12"]["penultimate_drift_positive"] is False
        and ex["M_20_wagner_e12"]["all_nonfull_positive"]
        == all(dr20[k] > 0 for k in range(1, 20))
        and ex["more_registers_lowers_tolerable_p"] is True
    )
    add("penultimate_direction_p_1_16", ex_ok,
        f"D15[14]={dr15[14]} D20[19]={dr20[19]}")
    # exact expectations vs independent solver on selected (M,p)
    for M, p_str in ((5, "1/4"), (7, "1/10"), (9, "1/10"), (15, "1/10"), (11, "1/6")):
        p = Fraction(p_str)
        t, trans = ind_chain_solve(M, p)
        row = st["grid"][f"M={M},p={p_str}"]
        add(f"exact_E:{M}:{p_str}", row["expected_absorption_from_M"] == f"{t[M].numerator}/{t[M].denominator}",
            f"mismatch for M={M} p={p_str}")
        dr = [sum(pr * (k2 - k) for k2, pr in trans[k]) for k in range(M + 1)]
        top_ok = (dr[M] == 1 - p * M - p ** M - (1 - p) ** M
                  and dr[M] < 0 and dr[M] <= -(p ** M))
        diff_ok = (all(dr[k] - dr[k + 1] == p - p ** k * (1 - p)
                       for k in range(1, M - 1))
                   and dr[M - 1] - dr[M] == p - p ** (M - 1) * (1 - p) + (1 - p) ** M)
        row_ok = (row["drift_at_M"] == f"{dr[M].numerator}/{dr[M].denominator}"
                  and row["drift_at_M_negative"] is True
                  and row["drift_at_M_le_minus_p_to_M"] is True)
        add(f"drift_at_M:{M}:{p_str}", top_ok and diff_ok and row_ok,
            f"top={top_ok} diff={diff_ok} row={row_ok}")
    # absorption accessibility: p^M > 0 and residual-verified finite t_M
    for p_str in ("1/10", "1/20"):
        rows = st["lifetime_vs_M_saturation"][f"p={p_str}"]
        inc = all(r["strictly_larger_than_previous"] is not False for r in rows)
        add(f"saturation_strict_increasing:{p_str}", inc)
        plateau = rows[-1]["expected_absorption_float"] / rows[-2]["expected_absorption_float"]
        add(f"saturation_plateau:{p_str}", 1.0 <= plateau < 1.01, f"ratio {plateau:.6f}")
    # registers sensitivity monotonic in M for p=1/20
    rc = st["register_cost_sensitivity_n8"]["1/20"]
    vals = [rc[k]["expected_absorption_float"] for k in ("tree_e7", "kappa2_e8", "diam2_wagner_e12", "complete_diam1_e28")]
    th = st["interior_positive_thresholds_n8"]
    # exact threshold evaluation at n=8 including M=36: stored condition string,
    # (M-1)p+p**(M-1) sign, independent penultimate drift and k_cap must agree
    th_ok = all(
        th[label]["M"] == M
        and th[label]["p_eq_1_over_M_k_cap"] == M - 1
        and th[label]["p_eq_1_over_M_minus_1_k_cap"] == M - 2
        and th[label]["exact_condition_all_nonfull_positive"]
        == f"({M - 1})*p + p**{M - 1} < 1"
        and all(
            ((M - 1) * p_chk + p_chk ** (M - 1) < 1)
            == (sum(pr * (k2 - (M - 1))
                    for k2, pr in ind_chain_transitions(M, p_chk)[M - 1]) > 0)
            == (out_kcap(p_chk) >= M - 1)
            for p_chk in (Fraction(1, M), Fraction(1, M - 1))
        )
        for label, M in (("tree_e7", 15), ("kappa2_e8", 16),
                        ("diam2_wagner_e12", 20), ("complete_diam1_e28", 36))
    )
    add("register_cost_sensitivity_monotone_p1_20", all(vals[i] < vals[i + 1] for i in range(3)) and th_ok, str(vals))

    return checks


def out_kcap(p: Fraction) -> int:
    kcap = 0
    k = 1
    while p * k + p ** k < 1:
        kcap = k
        k += 1
    return kcap


# ---------------------------------------------------------------------------
# Tamper probes
# ---------------------------------------------------------------------------

def tamper_probes(R: Dict[str, Any]) -> List[Dict[str, Any]]:
    probes: List[Dict[str, Any]] = []

    def try_probe(name, mutate):
        M = copy.deepcopy(R)
        mutate(M)
        checks = run_checks(M)
        failed = [c["name"] for c in checks if not c["ok"]]
        probes.append({
            "probe": name,
            "caught": len(failed) > 0,
            "n_failed_checks": len(failed),
            "example_failed": failed[:3],
        })

    def m1(r): r["structural8"]["star8"]["diameter"] = 3
    def m2(r): r["structural8"]["grid2x4"]["diameter_register_frontier"]["by_edges"]["8"] = 9
    def m3(r): r["structural8"]["cube_Q3"]["min_edges_kappa_ge"]["3"] = 13
    def m4(r): r["endogenous6"]["path6"]["min_formation_cost"] = 9
    def m5(r): r["endogenous6"]["K3,3"]["goal_states_at_min"] = 80
    def m6(r): r["endogenous6"]["K3,3"]["repair_single_kill"]["finite_costs"] = [2]
    def m7(r): r["layer_separation"]["direct_vs_relay"]["equivalence"]["equivalent"] = False
    def m8(r): r["layer_separation"]["direct_vs_relay"]["equivalence"]["relation_size"] = 5
    def m9(r):
        r["stochastic"]["grid"]["M=15,p=1/10"]["expected_absorption_from_M"] = "1/1"
        r["stochastic"]["grid"]["M=15,p=1/10"]["drift_at_M"] = "1/1"
        r["stochastic"]["grid"]["M=15,p=1/10"]["drift_at_M_negative"] = False
    def m10(r): r["stochastic"]["lifetime_vs_M_saturation"]["p=1/10"][0]["strictly_larger_than_previous"] = False
    def m11(r): r["layer_separation"]["same_realized_path_different_supplied"]["complete8"]["supplied_diameter"] = 2
    def m12(r): r["structural8"]["wagner_M8"]["vertex_connectivity"] = 2
    def m13(r):
        r["layer_separation"]["direct_vs_relay"]["direct"]["all_live_reachable"] = True
        r["layer_separation"]["direct_vs_relay"]["direct"]["maintenance_writes_per_cycle_all_live"] = 4
    def m14(r):
        r["layer_separation"]["direct_vs_relay"]["relay"]["max_reachable_live_bits"] = 4
        r["layer_separation"]["direct_vs_relay"]["relay"]["maintenance_writes_per_cycle_max_reachable_live_support"] = 4
    def m15(r):
        ex = r["stochastic"]["penultimate_direction_example_p_1_16"]
        ex["M_20_wagner_e12"]["penultimate_drift_positive"] = True
        ex["more_registers_lowers_tolerable_p"] = False
    def m16(r):
        r["writable_damage_break_counterexample"]["networks"]["edge34_on_cycle"]["repair_events_after_break34"] = 1
    def m17(r):
        r["layer_separation"]["direct_vs_relay"]["direct"]["executable_propagation_distance_0_to_2"] = 2
    def m18(r):
        r["layer_separation"]["supplied_dead_link_unobservable"]["dead_supplied_executable_propagation_distance_0_to_2"] = 1
    def m19(r):
        r["constructive_distance_vs_realized_distance"]["realized_graph_distance_0_to_4"] = 2
    def m20(r):
        r["constructive_distance_vs_realized_distance"]["executable_constructive_distance_0_to_4"] = 4
    def m21(r):
        r["constructive_distance_vs_realized_distance"]["frozen_register_prop_distance_0_to_4"] = 3
    def m22(r):
        r["constructive_distance_vs_realized_distance"]["executable_constructive_witness_word"] = ["install:0", "prop:0:4"]
    def m23(r):
        r["constructive_distance_vs_realized_distance"]["unique_live_source"] = False
        r["constructive_distance_vs_realized_distance"]["frozen_register_prop_equals_source_specific_graph_distance"] = False
    def m23b(r):
        r["constructive_distance_vs_realized_distance"]["live_source_set_counterexample"]["frozen_register_prop_distance_live_set_to_4"] = 4
    def m23c(r):
        r["constructive_distance_vs_realized_distance"]["live_source_set_counterexample"]["executable_constructive_witness_word"] = ["install:3", "prop:3:4"]
    def m23d(r):
        r["constructive_distance_vs_realized_distance"]["live_source_set_counterexample"]["frozen_registers_alone_sufficient_for_source_specific_equality"] = True
    def m23e(r):
        r["constructive_distance_vs_realized_distance"]["live_source_set_counterexample"]["damaged_state_live_sites"] = [0]
    def m23f(r):
        r["headline"]["constructive_distance_brief"]["live_source_set_counterexample"]["frozen_register_prop_distance_live_set_to_4"] = 4
    def m24(r):
        r["reset_recovery_costs"]["cycle5_full_cycle_realization"]["predicate_recovery_writes"] = 10
    def m25(r):
        r["reset_recovery_costs"]["cycle5_full_cycle_realization"]["exact_restoration_writes"] = 9
    def m26(r):
        r["reset_recovery_costs"]["cycle5_spanning_tree_realization"]["predicate_recovery_writes"] = 10
    def m27(r):
        r["headline"]["maintenance_identity"]["cycle5_predicate_recovery_writes"] = 10
        r["headline"]["constructive_distance_brief"]["executable_constructive_distance_0_to_4"] = 4
    def m28(r):
        r["structural8"]["wagner_M8"]["max_degree"] = 4
        r["structural8"]["wagner_M8"]["min_registers_for_diameter_le_2"] = None
    def m29(r): r["structural8"]["complete8"]["min_edges_kappa_ge"]["1"] = 4
    def m30(r): r["structural8"]["cycle8"]["min_edges_kappa_ge"]["1"] = 4

    try_probe("star8 diameter 2->3", m1)
    try_probe("grid2x4 frontier e=8 4->9", m2)
    try_probe("cube kappa>=3 12->13", m3)
    try_probe("path6 mini formation 10->9", m4)
    try_probe("K3,3 goal states 81->80", m5)
    try_probe("K3,3 single kill cost 1->2", m6)
    try_probe("direct/relay equivalence flip", m7)
    try_probe("direct/relay relation size 6->5", m8)
    try_probe("stochastic E_15 1/10 -> 1/1 and full-occupancy drift positive", m9)
    try_probe("saturation strict-increase flip", m10)
    try_probe("complete8 supplied diameter 1->2", m11)
    try_probe("wagner kappa 3->2", m12)
    try_probe("direct all-live/maintenance 4 hardcode", m13)
    try_probe("relay max live support/maintenance 5->4", m14)
    try_probe("p=1/16 M=20 penultimate direction flip", m15)
    try_probe("break counterexample repair 0->1", m16)
    try_probe("direct executable propagation distance 1->2", m17)
    try_probe("dead supplied executable distance 2->1", m18)
    try_probe("damaged complete5 realized graph distance 4->2", m19)
    try_probe("damaged complete5 constructive distance 2->4", m20)
    try_probe("damaged complete5 frozen prop distance 4->3", m21)
    try_probe("damaged complete5 constructive witness changed", m22)
    try_probe("unique-live-source equality condition flipped", m23)
    try_probe("live-source cex frozen prop distance 1->4", m23b)
    try_probe("live-source cex constructive witness changed", m23c)
    try_probe("live-source cex frozen-registers-alone flag false->true", m23d)
    try_probe("live-source cex live sites {0,3}->{0}", m23e)
    try_probe("headline live-source prop distance 1->4", m23f)
    try_probe("cycle5 predicate recovery 9->10", m24)
    try_probe("cycle5 exact restoration 10->9", m25)
    try_probe("cycle5 tree predicate recovery 9->10", m26)
    try_probe("headline cycle5/constructive distance flipped", m27)
    try_probe("wagner degree-3 diameter-2 Moore scope", m28)
    try_probe("kappa=1 complete8 price 7->4", m29)
    try_probe("kappa=1 cycle8 price 7->4", m30)
    return probes


def main() -> int:
    rpath = os.path.join(DATA, "results.json")
    with open(rpath) as fh:
        R = json.load(fh)
    checks = run_checks(R)
    n_ok = sum(1 for c in checks if c["ok"])
    probes = tamper_probes(R)
    n_caught = sum(1 for p in probes if p["caught"])
    ok = (n_ok == len(checks)) and (n_caught == len(probes))
    out = {
        "ok": ok,
        "n_checks": len(checks),
        "n_ok": n_ok,
        "n_errors": len(checks) - n_ok,
        "errors": [c for c in checks if not c["ok"]],
        "tamper_probes": probes,
        "n_tamper": len(probes),
        "n_caught": n_caught,
        "independent_methods": [
            "own BFS distances and vertex-connectivity subset enumeration",
            "own Bareiss determinant spanning-tree count (vs Matrix-Tree Fraction code)",
            "own exhaustive subgraph frontier enumeration (vs Bitmask enumeration)",
            "own tuple-state endogenous BFS and per-state repair BFS (vs bitmask BFS + monotone DP)",
            "own tuple-state complete5 same-cost break-repair counterexample BFS",
            "own product-BFS trace equivalence (vs b6_core observation_equivalence)",
            "own raw-event reachability and single-reset interleaved-cycle BFS for observer worlds",
            "own 0-1 BFS executable propagation distance over link-install and propagation events",
            "own tuple-state constructive distance BFS and complete5 damaged P5 recomputation",
            "own live-source-set counterexample recomputation ({0,3} live path: d_H(0,4)=4, prop-only/constructive 1 via prop:9:4)",
            "own tuple-state Dijkstra for interleaved reset cycles (exact restoration vs O recovery)",
            "own degree check and Moore-scope witness (wagner_M8 max degree 3, diameter 2, min 12 registers; supplied-diam>2 worlds None)",
            "own exact Fraction Gaussian solve with exact residual assertion and p=1/16 drift checks",
            "own kappa=1 spanning-tree price check (complete8/cycle8 n-1=7, not ceil(n/2)=4; K5/K6/K8 4/5/7; complete8 kappa=2,3 8/12; complete_graph_witnesses scope kappa>=2)",
        ],
    }
    with open(os.path.join(DATA, "verification.json"), "w") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
    print(json.dumps({k: v for k, v in out.items() if k not in ("errors", "tamper_probes")}, indent=2))
    for p in probes:
        print("probe", p["probe"], "caught", p["caught"], "failed", p["n_failed_checks"])
    if not ok:
        for c in out["errors"]:
            print("ERROR:", c)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
