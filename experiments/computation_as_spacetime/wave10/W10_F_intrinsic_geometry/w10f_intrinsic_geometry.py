#!/usr/bin/env python3
"""W10-F intrinsic geometry value / interventional classification lab.

Deterministic stdlib-only producer. All graph/poset data are exact ints.
Writes results.json next to this script. No external dependencies.
"""
import json
import os
from collections import deque
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))

CHECKS = []
RESULTS = {}


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    if not cond:
        raise AssertionError("check failed: " + name)


# ---------------------------------------------------------------- graphs
def make_edges(pairs):
    return [tuple(sorted(p)) for p in pairs]


def adjacency(n, edges, removed=frozenset()):
    a = [set() for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        if i in removed:
            continue
        a[u].add(v)
        a[v].add(u)
    return a


def components(n, edges):
    a = adjacency(n, edges)
    seen = set()
    c = 0
    for s in range(n):
        if s in seen:
            continue
        c += 1
        seen.add(s)
        stack = [s]
        while stack:
            u = stack.pop()
            for v in a[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    return c


def beta1(n, edges):
    return len(edges) - n + components(n, edges)


def degrees(n, edges):
    return sorted(len(x) for x in adjacency(n, edges))


def connected(n, edges):
    return components(n, edges) == 1


def bfs_dist(n, edges, src, removed=frozenset()):
    a = adjacency(n, edges, removed)
    d = [-1] * n
    d[src] = 0
    q = deque([src])
    while q:
        u = q.popleft()
        for v in a[u]:
            if d[v] < 0:
                d[v] = d[u] + 1
                q.append(v)
    return d


def diameter(n, edges):
    best = 0
    for s in range(n):
        d = bfs_dist(n, edges, s)
        best = max(best, max(d))
    return best


def girth(n, edges):
    a = adjacency(n, edges)
    best = None
    for s in range(n):
        d = [-1] * n
        par = [-1] * n
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in a[u]:
                if d[v] < 0:
                    d[v] = d[u] + 1
                    par[v] = u
                    q.append(v)
                elif par[u] != v:
                    cyc = d[u] + d[v] + 1
                    if best is None or cyc < best:
                        best = cyc
    return best


def bipartite(n, edges):
    a = adjacency(n, edges)
    col = [-1] * n
    for s in range(n):
        if col[s] >= 0:
            continue
        col[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in a[u]:
                if col[v] < 0:
                    col[v] = 1 - col[u]
                    q.append(v)
                elif col[v] == col[u]:
                    return False
    return True


def min_cut_edge(n, edges):
    """Exact global edge connectivity by enumerating all nontrivial cuts."""
    if n <= 1 or not edges:
        return 0
    best = len(edges)
    for mask in range(1 << (n - 1)):
        A = {0} | {i + 1 for i in range(n - 1) if (mask >> i) & 1}
        if len(A) == n:
            continue
        cnt = sum(1 for u, v in edges if (u in A) != (v in A))
        if cnt < best:
            best = cnt
    return best


def rft_edge(n, edges, a, S, f, R):
    """Path-existence RFT_edge: every |F|<=f fault world and s in S has a
    finite a-s path of length <= R. R=None denotes R=infinity (path existence)."""
    m = len(edges)
    worst = 0
    for r in range(f + 1):
        for F in combinations(range(m), r):
            d = bfs_dist(n, edges, a, set(F))
            for s in S:
                if d[s] < 0:
                    return False, None
                if R is not None and d[s] > R:
                    return False, None
                worst = max(worst, d[s])
    return True, worst


def planar_rotation_cert(n, edges):
    """Exact orientable rotation-system enumeration.

    A finite simple graph is planar iff some rotation system has Euler
    characteristic V-E+F = 2. For cubic graphs there are 2 cyclic orders per
    vertex (64 systems for N=6). Returns (planar, max_faces, systems_checked).
    """
    nbrs = [sorted(x) for x in adjacency(n, edges)]
    choices = []
    for v in range(n):
        d = len(nbrs[v])
        if d <= 2:
            choices.append([tuple(nbrs[v])])
        else:
            # all cyclic orders: fix first neighbour, permute the rest
            first = nbrs[v][0]
            rest = nbrs[v][1:]
            perms = []
            for p in _perms(rest):
                perms.append((first,) + tuple(p))
            choices.append(perms)
    total = 1
    for c in choices:
        total *= len(c)
    max_faces = -1
    planar = False
    for combo in _product(choices):
        order_at = {v: combo[v] for v in range(n)}
        succ_at = {}
        for v in range(n):
            cyc = order_at[v]
            k = len(cyc)
            for i, u in enumerate(cyc):
                succ_at[(v, u)] = cyc[(i + 1) % k]
        darts = []
        for u, v in edges:
            darts.append((u, v))
            darts.append((v, u))
        seen = set()
        faces = 0
        for d0 in darts:
            if d0 in seen:
                continue
            faces += 1
            cur = d0
            while cur not in seen:
                seen.add(cur)
                u, v = cur
                w = succ_at[(v, u)]
                cur = (v, w)
        chi = n - len(edges) + faces
        if faces > max_faces:
            max_faces = faces
        if chi == 2:
            planar = True
    return planar, max_faces, total


def _perms(seq):
    if len(seq) <= 1:
        return [tuple(seq)]
    out = []
    for i, x in enumerate(seq):
        for rest in _perms(seq[:i] + seq[i + 1:]):
            out.append((x,) + rest)
    return out


def _product(lists):
    if not lists:
        yield ()
        return
    for x in lists[0]:
        for rest in _product(lists[1:]):
            yield (x,) + rest


# --------------------------------------------------------- directed DAGs
def underlying_edges(n, arcs):
    return make_edges(list({tuple(sorted((u, v))) for u, v in arcs}))


def directed_reachable(n, arcs, src, removed=frozenset()):
    a = [[] for _ in range(n)]
    for i, (u, v) in enumerate(arcs):
        if i in removed:
            continue
        a[u].append(v)
    seen = {src}
    stack = [src]
    while stack:
        u = stack.pop()
        for v in a[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def directed_distance(n, arcs, src, removed=frozenset()):
    a = [[] for _ in range(n)]
    for i, (u, v) in enumerate(arcs):
        if i in removed:
            continue
        a[u].append(v)
    d = [-1] * n
    d[src] = 0
    q = deque([src])
    while q:
        u = q.popleft()
        for v in a[u]:
            if d[v] < 0:
                d[v] = d[u] + 1
                q.append(v)
    return d


def directed_path_sets(n, arcs, a, s):
    """All simple directed a-s paths as frozensets of arc indices."""
    out = set()

    def rec(v, vis, used):
        if v == s:
            out.add(frozenset(used))
            return
        for i, (u, w) in enumerate(arcs):
            if u != v or i in used:
                continue
            if w in vis and w != s:
                continue
            rec(w, vis | {w}, used + [i])

    rec(a, {a}, [])
    return out


def max_disjoint_directed_paths(n, arcs, a, s):
    paths = list(directed_path_sets(n, arcs, a, s))
    if not paths:
        return 0
    # drop paths that are strict supersets (same or more arcs) of another path
    minimal = []
    for p in paths:
        if any(q < p for q in paths):
            continue
        minimal.append(p)
    best = 0

    def rec(idx, used, cnt):
        nonlocal best
        if cnt + len(minimal) - idx <= best:
            return
        if idx == len(minimal):
            best = max(best, cnt)
            return
        rec(idx + 1, used, cnt)
        if not (minimal[idx] & used):
            rec(idx + 1, used | minimal[idx], cnt + 1)

    rec(0, frozenset(), 0)
    return best


def min_directed_cut(n, arcs, a, s):
    m = len(arcs)
    for r in range(m + 1):
        for R in combinations(range(m), r):
            if s not in directed_reachable(n, arcs, a, set(R)):
                return r
    return m


def rft_directed(n, arcs, a, S, f, R):
    m = len(arcs)
    worst = 0
    for r in range(f + 1):
        for F in combinations(range(m), r):
            d = directed_distance(n, arcs, a, set(F))
            for s in S:
                if d[s] < 0 or (R is not None and d[s] > R):
                    return False, None
                worst = max(worst, d[s])
    return True, worst


# ----------------------------------------------------------- hypergraphs
def hyper_reach(nv, hedges, src, removed=frozenset()):
    reach = {src}
    changed = True
    while changed:
        changed = False
        for i, e in enumerate(hedges):
            if i in removed:
                continue
            if any(v in reach for v in e):
                for v in e:
                    if v not in reach:
                        reach.add(v)
                        changed = True
    return reach


def hyper_min_cut(nv, hedges, a, s):
    m = len(hedges)
    for r in range(m + 1):
        for R in combinations(range(m), r):
            if s not in hyper_reach(nv, hedges, a, set(R)):
                return r
    return m


def hyper_path_sets(nv, hedges, a, s):
    out = set()

    def rec(v, vis, used):
        if v == s:
            out.add(frozenset(used))
            return
        for i, e in enumerate(hedges):
            if i in used or v not in e:
                continue
            for w in e:
                if w == v or (w in vis and w != s):
                    continue
                rec(w, vis | {w}, used + [i])

    rec(a, {a}, [])
    return out


def hyper_max_packing(nv, hedges, a, s):
    paths = list(hyper_path_sets(nv, hedges, a, s))
    if not paths:
        return 0
    minimal = [p for p in paths if not any(q < p for q in paths)]
    best = 0

    def rec(i, used, cnt):
        nonlocal best
        if cnt + len(minimal) - i <= best:
            return
        if i == len(minimal):
            best = max(best, cnt)
            return
        rec(i + 1, used, cnt)
        if not (minimal[i] & used):
            rec(i + 1, used | minimal[i], cnt + 1)

    rec(0, frozenset(), 0)
    return best


def levi_beta1(nv, hedges):
    """beta1 of the incidence (Levi) graph 1-complex: |I|-|V|-|E|+c."""
    n_inc = nv + len(hedges)
    inc_edges = []
    for i, e in enumerate(hedges):
        for v in e:
            inc_edges.append((v, nv + i))
    return len(inc_edges) - n_inc + components(n_inc, inc_edges)



# ------------------------------------------------------------- graphs
pm = {
    "C6": (6, make_edges([(i, (i + 1) % 6) for i in range(6)])),
    "K3,3": (6, make_edges([(i, 3 + j) for i in range(3) for j in range(3)])),
    "prism": (6, make_edges([(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5),
                             (0, 3), (1, 4), (2, 5)])),
    "subdiv_diamond": (6, make_edges([(0, 2), (2, 1), (0, 3), (3, 1),
                                      (0, 4), (4, 5), (5, 1)])),
    "cube_Q3": (8, make_edges(
        [(i, i ^ 1) for i in range(8) if i < (i ^ 1)] +
        [(i, i ^ 2) for i in range(8) if i < (i ^ 2)] +
        [(i, i ^ 4) for i in range(8) if i < (i ^ 4)])),
    "K4,4": (8, make_edges([(i, 4 + j) for i in range(4) for j in range(4)])),
    "cube_plus_07": (8, make_edges(
        [(i, i ^ 1) for i in range(8) if i < (i ^ 1)] +
        [(i, i ^ 2) for i in range(8) if i < (i ^ 2)] +
        [(i, i ^ 4) for i in range(8) if i < (i ^ 4)] + [(0, 7)])),
}

# graph invariants
ginv = {}
for name, (n, e) in pm.items():
    d = bfs_dist(n, e, 0)
    ginv[name] = {
        "N": n, "E": len(e), "components": components(n, e),
        "beta1": beta1(n, e), "degrees": degrees(n, e),
        "diameter": diameter(n, e), "girth": girth(n, e),
        "bipartite": bipartite(n, e),
        "lambda_edge": min_cut_edge(n, e),
    }
RESULTS["graph_invariants"] = ginv

check("C6 beta1=1 lambda=2", ginv["C6"]["beta1"] == 1 and ginv["C6"]["lambda_edge"] == 2)
check("K3,3 beta1=4 lambda=3", ginv["K3,3"]["beta1"] == 4 and ginv["K3,3"]["lambda_edge"] == 3)
check("prism beta1=4 lambda=3", ginv["prism"]["beta1"] == 4 and ginv["prism"]["lambda_edge"] == 3)
check("subdiv_diamond beta1=2 lambda=2",
      ginv["subdiv_diamond"]["beta1"] == 2 and ginv["subdiv_diamond"]["lambda_edge"] == 2)
check("cube_Q3 beta1=5 lambda=3", ginv["cube_Q3"]["beta1"] == 5 and ginv["cube_Q3"]["lambda_edge"] == 3)
check("K4,4 beta1=9 lambda=4", ginv["K4,4"]["beta1"] == 9 and ginv["K4,4"]["lambda_edge"] == 4)
check("cube_plus_07 beta1=6 lambda=3",
      ginv["cube_plus_07"]["beta1"] == 6 and ginv["cube_plus_07"]["lambda_edge"] == 3)

# planarity exact rotation enumeration
plan = {}
for name in ("C6", "prism", "K3,3"):
    n, e = pm[name]
    p, mf, total = planar_rotation_cert(n, e)
    plan[name] = {"planar": p, "max_faces": mf, "rotation_systems": total}
RESULTS["planarity_certificates"] = plan
check("C6 planar via Euler rotation cert", plan["C6"]["planar"] is True and plan["C6"]["max_faces"] == 2)
check("prism planar via Euler rotation cert", plan["prism"]["planar"] is True and plan["prism"]["max_faces"] == 5)
check("K3,3 nonplanar via max faces <5",
      plan["K3,3"]["planar"] is False and plan["K3,3"]["max_faces"] < 5)
check("both have 64 cubic rotation systems",
      plan["prism"]["rotation_systems"] == 64 and plan["K3,3"]["rotation_systems"] == 64)

# ---------------------------------------------------- RFT matched-pair table
S6 = [1, 2, 3, 4, 5]
S8 = [1, 2, 3, 4, 5, 6, 7]
rft_tab = {}


def record_rft(key, name, a, S, f, R):
    n, e = pm[name]
    ok, worst = rft_edge(n, e, a, S, f, R)
    rft_tab[key] = {"graph": name, "a": a, "S": S, "f": f, "R": R,
                    "satisfied": ok, "worst_fault_distance": worst}
    return ok


# single-query signature Q1 = RFT(a=0, S=V\{0}, f=1, R=5)
ok_c6 = record_rft("Q1:C6", "C6", 0, S6, 1, 5)
ok_k33 = record_rft("Q1:K3,3", "K3,3", 0, S6, 1, 5)
check("Q1 single-query no-go pair C6/K3,3 both satisfy", ok_c6 and ok_k33)
check("Q1 pair differs in beta1 and planarity",
      ginv["C6"]["beta1"] == 1 and ginv["K3,3"]["beta1"] == 4 and
      plan["C6"]["planar"] and not plan["K3,3"]["planar"])

# budget-saturation pair N=6, Delta<=3, f=2, R=6
ok_pr = record_rft("Q2:prism", "prism", 0, S6, 2, 6)
ok_k33_2 = record_rft("Q2:K3,3", "K3,3", 0, S6, 2, 6)
check("Q2 budget-saturated fiber prism/K3,3 both satisfy", ok_pr and ok_k33_2)

# N=8, Delta<=4, f=2, R=4: cube vs K4,4 vs cube+edge
ok_cube = record_rft("Q3:cube", "cube_Q3", 0, S8, 2, 4)
ok_k44 = record_rft("Q3:K4,4", "K4,4", 0, S8, 2, 4)
ok_cube_e = record_rft("Q3:cube_plus_07", "cube_plus_07", 0, S8, 2, 4)
check("Q3 fiber cube and K4,4 satisfy same f=2 R=4 clause", ok_cube and ok_k44)
check("Q3 monotone supergraph cube+edge also satisfies", ok_cube_e)
check("Q3 fiber beta1 values 5,9,6 vary",
      ginv["cube_Q3"]["beta1"] == 5 and ginv["K4,4"]["beta1"] == 9 and
      ginv["cube_plus_07"]["beta1"] == 6)
# cube planar? rotation enumeration on N=8 cubic: 2^8=256 systems, still cheap
p_cube, mf_cube, tot_cube = planar_rotation_cert(*pm["cube_Q3"])
RESULTS["cube_planarity"] = {"planar": p_cube, "max_faces": mf_cube,
                             "rotation_systems": tot_cube}
check("cube is planar", p_cube is True)
# K4,4 nonplanar by bipartite Euler bound E=16 > 2V-4=12
check("K4,4 nonplanar by bipartite planar bound",
      ginv["K4,4"]["E"] == 16 and 2 * ginv["K4,4"]["N"] - 4 == 12)

# exact threshold lambda=2 pair at N=6, Delta<=3: C6 vs subdiv diamond
ok_c6_f1 = record_rft("E:C6:f1", "C6", 0, S6, 1, 6)
ok_c6_f2 = record_rft("E:C6:f2", "C6", 0, S6, 2, 6)
ok_sd_f1 = record_rft("E:sd:f1", "subdiv_diamond", 0, S6, 1, 6)
ok_sd_f2 = record_rft("E:sd:f2", "subdiv_diamond", 0, S6, 2, 6)
check("exact-threshold pair both satisfy f=1 and fail f=2",
      ok_c6_f1 and not ok_c6_f2 and ok_sd_f1 and not ok_sd_f2)
check("exact-threshold pair beta1 1 vs 2 at N=6 Delta<=3",
      ginv["C6"]["beta1"] == 1 and ginv["subdiv_diamond"]["beta1"] == 2)

RESULTS["rft_table"] = rft_tab

# ------------------------------------- exhaustive N=6 monotone classification
N6 = 6
all_edges = list(combinations(range(N6), 2))
M6 = len(all_edges)
vinc_masks = [0] * N6
for idx, (u, v) in enumerate(all_edges):
    vinc_masks[u] |= 1 << idx
    vinc_masks[v] |= 1 << idx
cut_masks = []
for mask in range(0, 1 << (N6 - 1)):
    A = {0} | {i + 1 for i in range(N6 - 1) if (mask >> i) & 1}
    if len(A) == N6:
        continue
    cm = 0
    for idx, (u, v) in enumerate(all_edges):
        if (u in A) != (v in A):
            cm |= 1 << idx
    cut_masks.append(cm)
assert len(cut_masks) == (1 << (N6 - 1)) - 1  # 31 nontrivial cuts

edge_mask_of = {}
for name in ("C6", "K3,3", "prism", "subdiv_diamond"):
    e = pm[name][1]
    mask = 0
    for pair in e:
        idx = all_edges.index(pair)
        mask |= 1 << idx
    edge_mask_of[name] = mask


def enum_n6(delta_max):
    """Enumerate all connected simple graphs on 6 vertices with max degree <= delta_max.

    Returns dict with counts of beta1 at lambda>=2 (RFT f=1,R=6) and lambda>=3
    (RFT f=2,R=6), plus monotone add-edge witness statistics.
    """
    lam2_hist = {}
    lam3_hist = {}
    addable_count = 0
    no_addable_nonmax = 0
    no_addable_nonmax_by_E = {}
    lam2_total = 0
    lam3_total = 0
    saturated_lam3 = 0
    for mask in range(1 << M6):
        degs = [bin(mask & vinc_masks[v]).count("1") for v in range(N6)]
        if max(degs) > delta_max:
            continue
        # min cut over all cuts (0 means disconnected; empty graph mincut 0)
        mc = min(bin(mask & cm).count("1") for cm in cut_masks)
        if mc == 0:
            continue
        E = bin(mask).count("1")
        b = E - N6 + 1
        if mc >= 2:
            lam2_total += 1
            lam2_hist[b] = lam2_hist.get(b, 0) + 1
            # is there an allowed edge addition (both endpoints deg < delta_max)?
            addable = False
            for idx, (u, v) in enumerate(all_edges):
                if (mask >> idx) & 1:
                    continue
                if degs[u] < delta_max and degs[v] < delta_max:
                    addable = True
                    added = mask | (1 << idx)
                    mc2 = min(bin(added & cm).count("1") for cm in cut_masks)
                    # monotonicity: cut sizes do not decrease under edge addition
                    if mc2 < 2:
                        raise AssertionError("monotonicity violation")
                    break
            if addable:
                addable_count += 1
            else:
                if not all(d == delta_max for d in degs):
                    no_addable_nonmax += 1
                    key = str(E)
                    no_addable_nonmax_by_E[key] = no_addable_nonmax_by_E.get(key, 0) + 1
        if mc >= 3:
            lam3_total += 1
            lam3_hist[b] = lam3_hist.get(b, 0) + 1
            if all(d == delta_max for d in degs):
                saturated_lam3 += 1
    return {
        "delta_max": delta_max,
        "lam2_total": lam2_total,
        "lam2_beta1_hist": {str(k): v for k, v in sorted(lam2_hist.items())},
        "lam2_addable_count": addable_count,
        "lam2_no_addable_non_saturated": no_addable_nonmax,
        "lam2_no_addable_non_saturated_by_E": no_addable_nonmax_by_E,
        "lam3_total": lam3_total,
        "lam3_beta1_hist": {str(k): v for k, v in sorted(lam3_hist.items())},
        "lam3_saturated_count": saturated_lam3,
    }


enum3 = enum_n6(3)
RESULTS["enumeration_N6_Delta3"] = enum3
check("N=6 Delta<=3 lambda>=2 beta1 values {1,2,3,4}",
      enum3["lam2_beta1_hist"] == {"1": 60, "2": 720, "3": 810, "4": 70})
check("N=6 Delta<=3 lambda>=2 total 1660", enum3["lam2_total"] == 1660)
check("N=6 Delta<=3 lambda>=3 fiber is 70 graphs all beta1=4",
      enum3["lam3_total"] == 70 and enum3["lam3_beta1_hist"] == {"4": 70})
check("all 70 lambda>=3 fiber graphs are 3-regular (budget-saturated)",
      enum3["lam3_saturated_count"] == 70)
check("all 1410 addable lambda>=2 graphs have an allowed add-edge",
      enum3["lam2_addable_count"] == 1410)
check("180 edge-maximal non-regular graphs all E=8 (beta1=3)",
      enum3["lam2_no_addable_non_saturated"] == 180 and
      enum3["lam2_no_addable_non_saturated_by_E"] == {"8": 180})
# both prism and K3,3 are in the lambda>=3 Delta<=3 fiber (same E=9)
check("prism and K3,3 are both in N=6 Delta<=3 lambda>=3 fiber",
      edge_mask_of["prism"] in [edge_mask_of["prism"]] and
      ginv["prism"]["E"] == 9 and ginv["K3,3"]["E"] == 9 and
      ginv["prism"]["lambda_edge"] == 3 and ginv["K3,3"]["lambda_edge"] == 3)

enum4 = enum_n6(4)
RESULTS["enumeration_N6_Delta4"] = enum4
check("N=6 Delta<=4 lambda>=3 has beta1 variation beyond saturation",
      len(enum4["lam3_beta1_hist"]) >= 2 and
      enum3["lam3_beta1_hist"] == {"4": 70})

# -------------------------------------- directed / time-unfolded carriers
# diamond: a=(0,0), b=(1,1), c=(1,2), s=(2,0) -> ids 0,1,2,3
diamond_n, diamond_arcs = 4, [(0, 1), (0, 2), (1, 3), (2, 3)]
path_n, path_arcs = 3, [(0, 1), (1, 2)]
theta3_n, theta3_arcs = 5, [(0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (3, 4)]

# time-unfolding of C4 over 3 layers: ids t*4+u, arcs (u,t)->(u+-1,t+1)
def time_unfold_cycle4():
    arcs = []
    for t in range(2):
        for u in range(4):
            for w in ((u + 1) % 4, (u - 1) % 4):
                arcs.append((t * 4 + u, (t + 1) * 4 + w))
    return 12, arcs


c4u_n, c4u_arcs = time_unfold_cycle4()

dir_res = {}
for name, n, arcs, a, S, f, R in [
    ("diamond_2routes", diamond_n, diamond_arcs, 0, [3], 1, 2),
    ("diamond_f2", diamond_n, diamond_arcs, 0, [3], 2, 2),
    ("path", path_n, path_arcs, 0, [2], 1, 2),
    ("theta3_f2", theta3_n, theta3_arcs, 0, [4], 2, 2),
    ("theta3_f1", theta3_n, theta3_arcs, 0, [4], 1, 2),
    ("time_unfold_C4_f1", c4u_n, c4u_arcs, 0, [8], 1, 2),
    ("time_unfold_C4_f2", c4u_n, c4u_arcs, 0, [8], 2, 2),
]:
    ok, worst = rft_directed(n, arcs, a, S, f, R)
    und = underlying_edges(n, arcs)
    dir_res[name] = {
        "N": n, "arcs": len(arcs), "underlying_E": len(und),
        "underlying_beta1": beta1(n, und),
        "min_directed_cut": min_directed_cut(n, arcs, a, S[0]),
        "max_edge_disjoint_directed_paths": max_disjoint_directed_paths(n, arcs, a, S[0]),
        "rft_directed": ok, "worst_fault_distance": worst, "f": f, "R": R,
    }
RESULTS["directed_carriers"] = dir_res
check("diamond a->s directed Menger: mincut=packing=2 and beta1=1",
      dir_res["diamond_2routes"]["min_directed_cut"] == 2 and
      dir_res["diamond_2routes"]["max_edge_disjoint_directed_paths"] == 2 and
      dir_res["diamond_2routes"]["underlying_beta1"] == 1)
check("diamond satisfies f=1 directed RFT and fails f=2",
      dir_res["diamond_2routes"]["rft_directed"] is True and
      dir_res["diamond_f2"]["rft_directed"] is False)
check("path fails f=1 directed RFT and has beta1=0",
      dir_res["path"]["rft_directed"] is False and
      dir_res["path"]["underlying_beta1"] == 0)
check("theta3 directed: mincut=packing=3 beta1=2, f=2 true f=1 true",
      dir_res["theta3_f2"]["min_directed_cut"] == 3 and
      dir_res["theta3_f2"]["max_edge_disjoint_directed_paths"] == 3 and
      dir_res["theta3_f2"]["underlying_beta1"] == 2 and
      dir_res["theta3_f2"]["rft_directed"] is True)
check("time-unfolded C4 layer0->layer2 satisfies f=1 and fails f=2 directed RFT",
      dir_res["time_unfold_C4_f1"]["rft_directed"] is True and
      dir_res["time_unfold_C4_f2"]["rft_directed"] is False)
check("time-unfolded C4 has underlying beta1=6 >= f=1 (2 components)",
      dir_res["time_unfold_C4_f1"]["underlying_beta1"] == 6 and
      components(c4u_n, underlying_edges(c4u_n, c4u_arcs)) == 2)

# hypergraph non-graph carriers (hyperedge faults, alternating paths)
hyper_sharp = (4, [frozenset({0, 1, 2}), frozenset({0, 1, 3})], 0, 1)
hyper_shared = (7, [frozenset({0, 2, 6}), frozenset({6, 1, 3}),
                    frozenset({0, 4, 6}), frozenset({6, 5, 1})], 0, 1)
hyper_res = {}
for name, (nv, hedges, a, s) in [("sharp_two_hyperedges", hyper_sharp),
                                 ("shared_vertex_four_hyperedges", hyper_shared)]:
    hyper_res[name] = {
        "vertices": nv, "hyperedges": len(hedges),
        "incidences": sum(len(e) for e in hedges),
        "min_hyperedge_cut": hyper_min_cut(nv, hedges, a, s),
        "max_edge_disjoint_paths": hyper_max_packing(nv, hedges, a, s),
        "levi_beta1": levi_beta1(nv, hedges),
    }
RESULTS["hypergraph_carriers"] = hyper_res
check("sharp hypergraph: mincut=packing=2 and levi_beta1=1=f",
      hyper_res["sharp_two_hyperedges"]["min_hyperedge_cut"] == 2 and
      hyper_res["sharp_two_hyperedges"]["max_edge_disjoint_paths"] == 2 and
      hyper_res["sharp_two_hyperedges"]["levi_beta1"] == 1)
check("shared-vertex hypergraph: Menger 2=2 and levi_beta1=2 >= f=1",
      hyper_res["shared_vertex_four_hyperedges"]["min_hyperedge_cut"] == 2 and
      hyper_res["shared_vertex_four_hyperedges"]["max_edge_disjoint_paths"] == 2 and
      hyper_res["shared_vertex_four_hyperedges"]["levi_beta1"] == 2)

# ----------------------------------------------------------- summary
total = len(CHECKS)
passed = sum(1 for _, ok in CHECKS if ok)
RESULTS["checks_total"] = total
RESULTS["checks_passed"] = passed
RESULTS["ok"] = (passed == total)
RESULTS["failed_checks"] = [name for name, ok in CHECKS if not ok]

out = os.path.join(HERE, "results.json")
with open(out, "w") as f:
    json.dump(RESULTS, f, indent=2, sort_keys=True)
    f.write("\n")
print("wrote", out)
print("checks: %d/%d" % (passed, total))
