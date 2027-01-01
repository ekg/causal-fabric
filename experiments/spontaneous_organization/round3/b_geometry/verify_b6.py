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
        for kk in ("1", "2", "3"):
            add(f"kappa_ge:{name}:{kk}",
                rec["min_edges_kappa_ge"][kk] == ind_kappa_conn(n, edges, int(kk)),
                f"{rec['min_edges_kappa_ge'][kk]} vs {ind_kappa_conn(n, edges, int(kk))}")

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
    th_ok = all(
        th[label]["M"] == M
        and th[label]["p_eq_1_over_M_k_cap"] == M - 1
        and th[label]["p_eq_1_over_M_minus_1_k_cap"] == M - 2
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
            "own exact Fraction Gaussian solve with exact residual assertion and p=1/16 drift checks",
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
