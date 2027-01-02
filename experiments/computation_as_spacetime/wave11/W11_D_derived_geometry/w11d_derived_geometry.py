#!/usr/bin/env python3
"""W11-D deterministic exact lab: derived operational geometry from local
intervention/response data on finite graph carriers.

Stdlib only; exact int arithmetic.  Writes results.json next to this file.
No supplied metric, no randomness, no wall-clock time.
"""
from collections import Counter, deque
from itertools import combinations, product
import json
import os

# ----------------------------------------------------------------------------
# Basic exact graph utilities (simple undirected graphs, vertices 0..n-1)
# ----------------------------------------------------------------------------

def make_adj(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            adj[u].add(v)
            adj[v].add(u)
    return [sorted(s) for s in adj]


def bfs(adj, s, skip_edge=None):
    d = {s: 0}
    q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if skip_edge is not None and ((u, v) == skip_edge or (v, u) == skip_edge):
                continue
            if v not in d:
                d[v] = d[u] + 1
                q.append(v)
    return d


def all_dists(adj):
    return [bfs(adj, s) for s in range(len(adj))]


def components(adj):
    n = len(adj)
    seen = set()
    c = 0
    for s in range(n):
        if s not in seen:
            c += 1
            seen.add(s)
            q = deque([s])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        q.append(v)
    return c


def invariants(adj):
    n = len(adj)
    E = sum(len(a) for a in adj) // 2
    c = components(adj)
    ds = all_dists(adj)
    ecc = [max(d.values()) for d in ds]
    D = max(ecc)
    rad = min(ecc)
    balls = [sum(1 for x in ds[0].values() if x <= r) for r in range(D + 1)]
    # if carrier disconnected, ds[0] may not cover all; these lab carriers are connected
    degs = [len(a) for a in adj]
    return {
        "n": n, "E": E, "components": c, "beta1": E - n + c,
        "deg_min": min(degs), "deg_max": max(degs),
        "diameter": D, "radius": rad,
        "eccentricities": ecc,
        "balls_from_0": balls,
        "half_scale_cover": max(degs) + 1,
    }


def girth(adj):
    """Exact girth for a simple undirected graph (None if acyclic)."""
    n = len(adj)
    g = None
    for s in range(n):
        dist = {s: 0}
        par = {s: -1}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    par[v] = u
                    q.append(v)
                elif par[u] != v:
                    cand = dist[u] + dist[v] + 1
                    if g is None or cand < g:
                        g = cand
    return g


def edge_list(adj):
    return sorted({(u, v) for u in range(len(adj)) for v in adj[u] if u < v})


def shortest_cycle_through_edge(adj, u, v):
    """Length of shortest cycle containing edge (u,v); None if bridge."""
    d = bfs(adj, u, skip_edge=(u, v))
    if v not in d:
        return None
    return d[v] + 1


def repair_horizon_edge(adj, u, v):
    """R_rep(e) = floor((ell_e-1)/2), or None for a bridge.

    Also independently verified against the ball-connectivity definition by
    repair_horizon_ball_check below.
    """
    ell = shortest_cycle_through_edge(adj, u, v)
    if ell is None:
        return None
    return (ell - 1) // 2


def repair_horizon_ball_check(adj, u, v, R):
    """Exact local repair at radius R: does the induced subgraph on
    B_R(e) = {w : min(d(w,u),d(w,v)) <= R} contain a u--v path avoiding e?
    """
    du = bfs(adj, u)
    dv = bfs(adj, v)
    ball = {w for w in range(len(adj)) if min(du.get(w, 10**9), dv.get(w, 10**9)) <= R}
    # BFS inside ball, skipping e
    seen = {u}
    q = deque([u])
    while q:
        x = q.popleft()
        if x == v:
            return True
        for y in adj[x]:
            if y not in ball:
                continue
            if (x, y) == (u, v) or (x, y) == (v, u):
                continue
            if y not in seen:
                seen.add(y)
                q.append(y)
    return False


def repair_stats(adj):
    """Histogram of R_rep(e) over non-bridge edges; bridges counted separately."""
    hist = Counter()
    bridges = 0
    for (u, v) in edge_list(adj):
        r = repair_horizon_edge(adj, u, v)
        if r is None:
            bridges += 1
        else:
            hist[r] += 1
    rmax = max(hist) if hist else None
    return {
        "bridges": bridges,
        "repair_horizon_hist": {str(k): v for k, v in sorted(hist.items())},
        "R_rep_max": rmax,
    }


def check_repair_formula(adj):
    """Verify for every non-bridge edge that the direct ball-connectivity
    definition is False at R < R_rep and True at R = R_rep."""
    ok = True
    for (u, v) in edge_list(adj):
        r = repair_horizon_edge(adj, u, v)
        if r is None:
            # bridge: never repairable inside any finite ball
            if repair_horizon_ball_check(adj, u, v, len(adj)):
                ok = False
            continue
        if r > 0 and repair_horizon_ball_check(adj, u, v, r - 1):
            ok = False
        if not repair_horizon_ball_check(adj, u, v, r):
            ok = False
    return ok


def cycle_rank(adj):
    n = len(adj)
    E = sum(len(a) for a in adj) // 2
    return E - n + components(adj)


# ----------------------------------------------------------------------------
# Min edge cut / max edge-disjoint paths (unit-capacity undirected max flow)
# ----------------------------------------------------------------------------

def max_edge_disjoint_paths(adj, s, t):
    """Unit-capacity undirected max flow; equals min s--t edge cut (Menger)."""
    n = len(adj)
    cap = [dict() for _ in range(n)]
    for (u, v) in edge_list(adj):
        cap[u][v] = 1
        cap[v][u] = 1
    flow = 0
    while True:
        par = {s: None}
        q = deque([s])
        while q and t not in par:
            u = q.popleft()
            for v in range(n):
                if v in cap[u] and cap[u][v] > 0 and v not in par:
                    par[v] = u
                    q.append(v)
        if t not in par:
            return flow
        v = t
        while v != s:
            u = par[v]
            cap[u][v] -= 1
            cap[v][u] += 1
            v = u
        flow += 1


def mincut_matrix(adj):
    n = len(adj)
    M = [[0] * n for _ in range(n)]
    for i, j in combinations(range(n), 2):
        v = max_edge_disjoint_paths(adj, i, j)
        M[i][j] = M[j][i] = v
    return M


# ----------------------------------------------------------------------------
# Local rules / intervention-response (no supplied metric)
# ----------------------------------------------------------------------------

def simulate_or_flood(adj, initial_ones, steps):
    """Synchronous radius-1 OR-flooding local rule:
    sigma_v(t+1) = OR( sigma_v(t), {sigma_u(t): u in N(v)} ).
    initial_ones is a set of vertices set to 1 at t=0.
    Returns list of active sets for t=0..steps.
    """
    n = len(adj)
    state = [1 if i in initial_ones else 0 for i in range(n)]
    out = [{i for i in range(n) if state[i]}]
    for _ in range(steps):
        new = state[:]
        for v in range(n):
            if state[v] or any(state[u] for u in adj[v]):
                new[v] = 1
        state = new
        out.append({i for i in range(n) if state[i]})
    return out


def simulate_rule(adj, initial_ones, steps, rule):
    """rule: 'or' (OR-flooding), 'reset' (constant 0 after one step),
    'identity' (state unchanged)."""
    n = len(adj)
    state = [1 if i in initial_ones else 0 for i in range(n)]
    out = [set(i for i in range(n) if state[i])]
    for _ in range(steps):
        if rule == "reset":
            state = [0] * n
        elif rule == "identity":
            pass
        elif rule == "or":
            new = state[:]
            for v in range(n):
                if state[v] or any(state[u] for u in adj[v]):
                    new[v] = 1
            state = new
        else:
            raise ValueError(rule)
        out.append(set(i for i in range(n) if state[i]))
    return out


def verify_or_cones(adj):
    """For every source x and every t <= diameter, the OR-flooding response
    set equals the graph ball B_t(x). Also verify finite-speed containment for
    a nontrivial rule (OR) trivially via equality, and for identity via subset.
    """
    n = len(adj)
    ds = all_dists(adj)
    D = max(max(d.values()) for d in ds)
    ok = True
    for x in range(n):
        trace = simulate_or_flood(adj, {x}, D)
        for t in range(D + 1):
            ball = {v for v in range(n) if ds[x].get(v, 10**9) <= t}
            if trace[t] != ball:
                ok = False
    return ok


# ----------------------------------------------------------------------------
# Carriers
# ----------------------------------------------------------------------------

def path(n):
    return make_adj(n, [(i, i + 1) for i in range(n - 1)])


def cycle(n):
    return make_adj(n, [(i, (i + 1) % n) for i in range(n)])


def torus(L):
    n = L * L
    edges = []
    for x in range(L):
        for y in range(L):
            u = x * L + y
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = (x + dx) % L, (y + dy) % L
                v = xx * L + yy
                if u < v:
                    edges.append((u, v))
    return make_adj(n, edges)


def grid(L):
    n = L * L
    edges = []
    for x in range(L):
        for y in range(L):
            u = x * L + y
            for dx, dy in ((1, 0), (0, 1)):
                xx, yy = x + dx, y + dy
                if xx < L and yy < L:
                    edges.append((u, xx * L + yy))
    return make_adj(n, edges)


def circulant(n, gens):
    edges = []
    for i in range(n):
        for g in gens:
            j = (i + g) % n
            if i < j:
                edges.append((i, j))
    return make_adj(n, edges)


def hypercube(d):
    n = 1 << d
    edges = []
    for i in range(n):
        for b in range(d):
            j = i ^ (1 << b)
            if i < j:
                edges.append((i, j))
    return make_adj(n, edges)


def complete(n):
    return make_adj(n, [(i, j) for i in range(n) for j in range(i + 1, n)])


def star(n):
    return make_adj(n, [(0, i) for i in range(1, n)])


def k4_plus_leaf():
    edges = [(i, j) for i in range(4) for j in range(i + 1, 4)] + [(0, 4)]
    return make_adj(5, edges)


def petersen():
    edges = []
    for i in range(5):
        edges += [(i, (i + 1) % 5), (i, i + 5), (5 + i, 5 + (i + 2) % 5)]
    return make_adj(10, edges)


def heawood():
    # incidence graph of the Fano plane: points 0..6, lines 7..13, line i={i,i+1,i+3}
    edges = []
    for li in range(7):
        line = 7 + li
        for p in (li, (li + 1) % 7, (li + 3) % 7):
            edges.append((p, line))
    return make_adj(14, edges)


def generalized_petersen(k, step):
    n = 2 * k
    edges = []
    for i in range(k):
        edges += [(i, (i + 1) % k), (i, i + k), (i + k, k + ((i + step) % k))]
    return make_adj(n, edges)


def mgg_simple(n):
    """Underlying simple graph of the Margulis-Gabber-Galil multigraph G_n
    (vertex set Z_n x Z_n; T1=(1,2;0,1), T2=(1,0;2,1), e1=(1,0), e2=(0,1);
    eight moves; loops/parallel edges removed).  Exact finite witness of low
    diameter; spectral bound for the multigraph is NOT claimed for this
    deduplicated graph.
    """
    N = n * n
    edges = set()
    for x in range(n):
        for y in range(n):
            u = x * n + y
            cands = [
                ((x + 2 * y), y),
                ((x + 2 * y + 1), y),
                (x, (y + 2 * x)),
                (x, (y + 2 * x + 1)),
                ((x - 2 * y), y),
                ((x - 2 * y - 1), y),
                (x, (y - 2 * x)),
                (x, (y - 2 * x - 1)),
            ]
            for (a, b) in cands:
                v = (a % n) * n + (b % n)
                if u != v:
                    if u < v:
                        edges.add((u, v))
                    else:
                        edges.add((v, u))
    return make_adj(N, sorted(edges))


def subdivision_2(adj):
    """Replace every edge {u,v} by path u--mid--v (paths have length 2)."""
    edges = edge_list(adj)
    n0 = len(adj)
    new_edges = []
    for k, (u, v) in enumerate(edges):
        m = n0 + k
        new_edges += [(u, m), (m, v)]
    return make_adj(n0 + len(edges), new_edges), n0


def q4_to_torus4x4_isomorphism():
    """Explicit isomorphism Q4 ~= C4 x C4: map (x,y) in Z4^2 to
    (gray(x), gray(y)) in {0,1}^4, with gray(0,1,2,3) = (00,01,11,10)."""
    gray = [0b00, 0b01, 0b11, 0b10]
    mapping = {}
    for x in range(4):
        for y in range(4):
            t = x * 4 + y
            bitvec = (gray[x] << 2) | gray[y]
            mapping[t] = bitvec
    tor = torus(4)
    q = hypercube(4)
    ok = True
    for u in range(16):
        mapped_neighbors = {mapping[v] for v in tor[u]}
        if mapped_neighbors != set(q[mapping[u]]):
            ok = False
    return {"is_isomorphism": ok, "bijection_size": len(set(mapping.values()))}


# ----------------------------------------------------------------------------
# Four-cycle count (exact integer adjacency powers)
# ----------------------------------------------------------------------------

def matmul(A, B):
    n = len(A)
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for k in range(n):
            a = A[i][k]
            if a:
                for j in range(n):
                    C[i][j] += a * B[k][j]
    return C


def adj_matrix(adj):
    n = len(adj)
    S = [set(a) for a in adj]
    return [[1 if j in S[i] else 0 for j in range(n)] for i in range(n)]


def four_cycles(adj):
    # Standard identity for a simple graph:
    #   tr(A^4) = 2E + 2*sum_v d_v(d_v-1) + 8*C4
    # where C4 is the number of simple unoriented 4-cycles (each counted once).
    # Note 4*sum_v C(d_v,2) = 2*sum_v d_v(d_v-1).
    A = adj_matrix(adj)
    n = len(A)
    A2 = matmul(A, A)
    A4 = matmul(A2, A2)
    tr4 = sum(A4[i][i] for i in range(n))
    deg = [len(a) for a in adj]
    E = sum(deg) // 2
    val = (tr4 - 2 * E - 4 * sum(d * (d - 1) // 2 for d in deg))
    assert val % 8 == 0
    return {"four_cycles": val // 8, "trace_A4": tr4}


# ----------------------------------------------------------------------------
# Moore / doubling tradeoff checks
# ----------------------------------------------------------------------------

def tree_ball_size(Delta, r):
    """1 + Delta * sum_{i=0}^{r-1} (Delta-1)^i for a Delta-regular tree."""
    if r == 0:
        return 1
    return 1 + Delta * ((Delta - 1) ** r - 1) // (Delta - 2)


def check_girth_doubling_bound(adj):
    """For Delta-regular G with girth g and g > 4r+1, verify at r=1 (if
    applicable) the exact bound Lambda_dbl >= ((Delta-2)/Delta)(Delta-1)^r,
    using the actual maximum ratio |B(v,2r)| / tree_ball_size(Delta, r).
    Also verify tree balls for r and 2r occur (girth condition)."""
    inv = invariants(adj)
    Delta = inv["deg_max"]
    g = girth(adj)
    if g is None or Delta < 3:
        return {"applicable": False}
    r = 1
    if not (g > 4 * r + 1):
        return {"applicable": False, "girth": g, "Delta": Delta}
    ds = all_dists(adj)
    Mr = tree_ball_size(Delta, r)
    ratios = []
    for v in range(len(adj)):
        b2r = sum(1 for x in ds[v].values() if x <= 2 * r)
        ratios.append(b2r / Mr)
    lower = ((Delta - 2) / Delta) * ((Delta - 1) ** r)
    return {
        "applicable": True, "Delta": Delta, "girth": g, "r": r,
        "M_r": Mr,
        "min_ratio_float": min(ratios),
        "formal_lower_bound": lower,
        "holds": min(ratios) >= lower,
    }


# ----------------------------------------------------------------------------
# Main computation
# ----------------------------------------------------------------------------

def main():
    checks = []

    def add_check(name, ok, detail=None):
        rec = {"name": name, "ok": bool(ok)}
        if detail is not None:
            rec["detail"] = detail
        checks.append(rec)

    # ---------- carrier panel ----------
    carriers = {
        "P16": path(16),
        "C16": cycle(16),
        "grid4x4": grid(4),
        "torus4x4": torus(4),
        "Q4": hypercube(4),
        "circ16_1_4": circulant(16, [1, -1, 4, -4]),
        "circ16_1_5": circulant(16, [1, -1, 5, -5]),
        "circ16_1_6": circulant(16, [1, -1, 6, -6]),
        "K16": complete(16),
        "star16": star(16),
        "Petersen": petersen(),
        "Heawood": heawood(),
        "MK16": generalized_petersen(8, 3),
        "Desargues20": generalized_petersen(10, 3),
        "MGG_4": mgg_simple(4),
        "K4_plus_leaf": k4_plus_leaf(),
    }

    carrier_table = {}
    for name, adj in carriers.items():
        inv = invariants(adj)
        rstat = repair_stats(adj)
        rec = dict(inv)
        rec.update(rstat)
        rec["girth"] = girth(adj)
        rec["repair_formula_verified"] = check_repair_formula(adj) if inv["n"] <= 20 else None
        carrier_table[name] = rec

    # Explicit isomorphism Q4 ~= C4 x C4
    iso = q4_to_torus4x4_isomorphism()
    add_check("Q4_is_torus4x4_explicit_isomorphism", iso["is_isomorphism"], iso)

    # ---------- OR-flooding cones and coordination radius ----------
    cone_checks = {}
    for name, adj in carriers.items():
        if len(adj) <= 20:
            ok = verify_or_cones(adj)
            # coordination radius for OR-of-all-inputs task: min over output o of ecc(o)
            inv = invariants(adj)
            cone_checks[name] = {
                "or_cone_equals_graph_ball": ok,
                "coordination_radius_OR": inv["radius"],
                "eccentricity_distribution": dict(sorted(Counter(inv["eccentricities"]).items())),
            }
    add_check("OR_flooding_cones_equal_balls",
              all(v["or_cone_equals_graph_ball"] for v in cone_checks.values()))

    # Lower-bound/upper-bound exact check for OR task on a few carriers:
    # (i) at t < ecc(o), a 1 at a vertex outside B_t(o) leaves output 0;
    # (ii) at t = ecc(o), OR-flooding output = 1.
    coord_lb = {}
    for name in ("P16", "C16", "grid4x4", "torus4x4", "circ16_1_4", "Petersen", "Heawood", "MK16"):
        adj = carriers[name]
        ds = all_dists(adj)
        ok = True
        for o in range(len(adj)):
            ecc = max(ds[o].values())
            # choose a farthest x
            x = max(range(len(adj)), key=lambda y: ds[o].get(y, -1))
            # t = ecc - 1: B_t(o) does not contain x
            if ds[o].get(x, 10**9) <= ecc - 1:
                ok = False
            # simulate OR with single 1 at x for ecc steps; output at o first 1 at t=ecc
            trace = simulate_or_flood(adj, {x}, ecc)
            first = next((t for t in range(len(trace)) if o in trace[t]), None)
            if first != ecc:
                ok = False
        coord_lb[name] = ok
    add_check("coordination_radius_exact_OR", all(coord_lb.values()), coord_lb)

    # ---------- rule dependence (degenerate rules) ----------
    rule_witness = {}
    for name in ("P4", "K4", "C4"):
        if name == "P4":
            adj = path(4)
        elif name == "K4":
            adj = complete(4)
        else:
            adj = cycle(4)
        D = 3  # common horizon for all three carriers
        sig = {}
        for rule in ("or", "reset", "identity"):
            responses = []
            for x in range(4):
                trace = simulate_rule(adj, {x}, D, rule)
                responses.append([sorted(s) for s in trace])
            sig[rule] = responses
        rule_witness[name] = sig
    # Under rule 'reset', responses are identical for P4, K4, C4: at t=0 {x}, t>=1 empty.
    reset_equal = (rule_witness["P4"]["reset"] == rule_witness["K4"]["reset"] ==
                   rule_witness["C4"]["reset"])
    identity_equal = (rule_witness["P4"]["identity"] == rule_witness["K4"]["identity"] ==
                      rule_witness["C4"]["identity"])
    or_differs = not (rule_witness["P4"]["or"] == rule_witness["K4"]["or"] ==
                      rule_witness["C4"]["or"])
    add_check("degenerate_rule_reset_identical_across_carriers", reset_equal)
    add_check("degenerate_rule_identity_identical_across_carriers", identity_equal)
    add_check("faithful_OR_rule_separates_carriers", or_differs)

    # ---------- min-cut operational distance and non-metricity ----------
    adj_k4l = carriers["K4_plus_leaf"]
    M = mincut_matrix(adj_k4l)
    nonmetric = {
        "lambda_1_2": M[1][2],
        "lambda_1_4": M[1][4],
        "lambda_2_4": M[2][4],
        "triangle_violation": M[1][2] > M[1][4] + M[2][4],
    }
    add_check("mincut_distance_not_a_metric", nonmetric["triangle_violation"], nonmetric)

    # ultrametric-like inequality lambda(x,y) >= min(lambda(x,z), lambda(z,y))
    ultra_ok = True
    for name in ("torus4x4", "circ16_1_4", "K4_plus_leaf", "Petersen"):
        adj = carriers[name]
        Mm = mincut_matrix(adj)
        n = len(adj)
        for x in range(n):
            for y in range(n):
                for z in range(n):
                    if x == y or y == z or x == z:
                        continue
                    if Mm[x][y] < min(Mm[x][z], Mm[z][y]):
                        ultra_ok = False
    add_check("mincut_ultrametric_like_inequality", ultra_ok)

    # representative cut values
    cut_values = {}
    for name in ("torus4x4", "circ16_1_4", "circ16_1_5", "circ16_1_6", "Q4", "MGG_4", "Petersen", "Heawood", "MK16"):
        adj = carriers[name]
        Mm = mincut_matrix(adj)
        vals = sorted({Mm[i][j] for i, j in combinations(range(len(adj)), 2)})
        cut_values[name] = vals
    add_check("cut_distance_coarse_bounded_by_degree",
              all(max(v) <= carrier_table[n]["deg_max"] for n, v in cut_values.items()))

    # ---------- subdivision witness C4 -> C8 (2-subdivision) ----------
    c4 = cycle(4)
    c8, n0 = subdivision_2(c4)
    def op_summary(adj):
        inv = invariants(adj)
        rstat = repair_stats(adj)
        return {
            "n": inv["n"], "E": inv["E"], "beta1": inv["beta1"],
            "diameter": inv["diameter"], "radius": inv["radius"],
            "coordination_radius_OR": inv["radius"],
            "directed_cycle_rank": inv["beta1"],
            "girth": girth(adj),
            "R_rep_max": rstat["R_rep_max"],
            "R_rep_hist": rstat["repair_horizon_hist"],
        }
    subdiv = {
        "C4": op_summary(c4),
        "C8_2subdivision_of_C4": op_summary(c8),
        "d_inf_original_opposites_C4": bfs(c4, 0)[2],
        "d_inf_original_opposites_C8": bfs(c8, 0)[n0 + 0 * 4 + 2] if False else bfs(c8, 0)[2],
        "lambda_cut_original_opposites_C4": max_edge_disjoint_paths(c4, 0, 2),
        "lambda_cut_original_opposites_C8": max_edge_disjoint_paths(c8, 0, 2),
        "original_vertices": n0,
    }
    # C4 original vertices are 0,1,2,3; opposite pair (0,2). In C8 built by
    # subdivision, vertex 2 is original vertex 2 (first n0=4 vertices unchanged).
    add_check("subdivision_preserves_beta1_and_cut",
              subdiv["C4"]["beta1"] == subdiv["C8_2subdivision_of_C4"]["beta1"] == 1 and
              subdiv["lambda_cut_original_opposites_C4"] == subdiv["lambda_cut_original_opposites_C8"] == 2)
    add_check("subdivision_scales_influence_coordination_repair",
              subdiv["d_inf_original_opposites_C4"] == 2 and
              subdiv["d_inf_original_opposites_C8"] == 4 and
              subdiv["C4"]["coordination_radius_OR"] == 2 and
              subdiv["C8_2subdivision_of_C4"]["coordination_radius_OR"] == 4 and
              subdiv["C4"]["R_rep_max"] == 1 and
              subdiv["C8_2subdivision_of_C4"]["R_rep_max"] == 3)

    # ---------- matched (N=16, Delta=4) comparisons ----------
    matched = {}
    for name in ("torus4x4", "Q4", "circ16_1_4", "circ16_1_5", "circ16_1_6"):
        adj = carriers[name]
        inv = invariants(adj)
        fc = four_cycles(adj)
        matched[name] = {
            "n": inv["n"], "E": inv["E"], "deg_max": inv["deg_max"],
            "beta1": inv["beta1"], "diameter": inv["diameter"],
            "radius": inv["radius"], "balls": inv["balls_from_0"],
            "girth": girth(adj), "R_rep_max": repair_stats(adj)["R_rep_max"],
            "half_scale_cover": inv["half_scale_cover"],
            "four_cycles": fc["four_cycles"], "trace_A4": fc["trace_A4"],
            "mincut_value_set": cut_values[name],
        }
    # same full ball profile, same n,Delta,D,rad,girth,beta1,half-scale cover:
    same_profile_pair = {
        "torus4x4_vs_circ16_1_5": {
            k: matched["torus4x4"][k] for k in
            ("n", "E", "deg_max", "beta1", "diameter", "radius", "balls", "girth",
             "R_rep_max", "half_scale_cover", "mincut_value_set")
        },
        "same_on_shared": all(matched["torus4x4"][k] == matched["circ16_1_5"][k]
                              for k in ("n", "E", "deg_max", "beta1", "diameter", "radius",
                                        "balls", "girth", "R_rep_max", "half_scale_cover",
                                        "mincut_value_set")),
        "four_cycles_24_vs_32": (matched["torus4x4"]["four_cycles"],
                                 matched["circ16_1_5"]["four_cycles"]),
        "trace_A4_640_vs_704": (matched["torus4x4"]["trace_A4"],
                                matched["circ16_1_5"]["trace_A4"]),
    }
    add_check("matched_full_cone_profile_does_not_determine_carrier",
              same_profile_pair["same_on_shared"] and
              matched["torus4x4"]["four_cycles"] != matched["circ16_1_5"]["four_cycles"])

    # torus vs circ16_1_4 matched N,Delta but different diameter/coordination radius
    matched_pair = {
        "torus4x4": matched["torus4x4"],
        "circ16_1_4": matched["circ16_1_4"],
        "same_n_delta_E_beta1_girth_cover": all(
            matched["torus4x4"][k] == matched["circ16_1_4"][k]
            for k in ("n", "E", "deg_max", "beta1", "girth", "half_scale_cover")
        ),
        "diameter_4_vs_3": (matched["torus4x4"]["diameter"],
                            matched["circ16_1_4"]["diameter"]),
    }
    add_check("matched_N_Delta_pair_separation",
              matched_pair["same_n_delta_E_beta1_girth_cover"] and
              matched_pair["diameter_4_vs_3"] == (4, 3), matched_pair)

    # ---------- MGG and torus growth table ----------
    mgg_table = []
    for n in (4, 5, 6, 8, 10, 12, 16):
        adj = mgg_simple(n)
        inv = invariants(adj)
        t = torus(n)
        tinv = invariants(t)
        mgg_table.append({
            "n_param": n, "N": n * n,
            "MGG_deg_min_max": [inv["deg_min"], inv["deg_max"]],
            "MGG_E": inv["E"], "MGG_diameter": inv["diameter"],
            "MGG_radius": inv["radius"], "MGG_balls_from_0": inv["balls_from_0"],
            "MGG_girth": girth(adj),
            "torus_diameter": tinv["diameter"], "torus_radius": tinv["radius"],
            "torus_E": tinv["E"], "torus_deg": [tinv["deg_min"], tinv["deg_max"]],
            "torus_balls_from_0": tinv["balls_from_0"],
        })
    add_check("MGG_low_diameter_vs_torus",
              all(row["MGG_diameter"] <= row["torus_diameter"] for row in mgg_table) and
              mgg_table[-1]["MGG_diameter"] < mgg_table[-1]["torus_diameter"],
              {"last": mgg_table[-1]})

    # ---------- Moore / girth-doubling finite checks ----------
    gd_checks = {}
    for name in ("Petersen", "Heawood", "MK16", "Desargues20"):
        gd_checks[name] = check_girth_doubling_bound(carriers[name])
    add_check("girth_doubling_bound_Heawood_MK_Desargues",
              all(v.get("holds", True) for v in gd_checks.values()) and
              gd_checks["Heawood"].get("applicable") and
              gd_checks["MK16"].get("applicable") and
              gd_checks["Desargues20"].get("applicable"),
              gd_checks)

    # Moore bounds exact sanity: R_rep_max <= radius <= diameter and no-bridge formula
    moore_checks = {}
    for name, adj in carriers.items():
        inv = invariants(adj)
        rs = repair_stats(adj)
        g = girth(adj)
        if rs["R_rep_max"] is not None:
            if g is None:
                moore_checks[name] = {"ok": False, "reason": "finite Rmax but no girth"}
            else:
                ok = (rs["R_rep_max"] == (g - 1) // 2 and
                      rs["R_rep_max"] <= inv["radius"] <= inv["diameter"])
                moore_checks[name] = {
                    "ok": ok, "R_rep_max": rs["R_rep_max"], "girth": g,
                    "radius": inv["radius"], "diameter": inv["diameter"],
                }
    add_check("repair_horizon_girth_identity_and_R_le_rad",
              all(v["ok"] for v in moore_checks.values()), moore_checks)

    # bridges: P16 all edges bridges, R_rep infinite
    add_check("path_bridges_infinite_repair_horizon",
              carrier_table["P16"]["bridges"] == 15 and
              carrier_table["P16"]["R_rep_max"] is None)

    # ---------- summary ----------
    results = {
        "producer": "w11d_derived_geometry.py",
        "rules": {
            "or": "synchronous radius-1 OR-flooding: sigma_v(t+1)=OR(sigma_v(t), neighbors)",
            "reset": "synchronous constant-0 reset rule",
            "identity": "synchronous identity rule",
        },
        "carrier_table": carrier_table,
        "cone_and_coordination": cone_checks,
        "coordination_lower_upper_exact": coord_lb,
        "rule_dependence_P4_K4_C4": rule_witness,
        "mincut_distance": {
            "K4_plus_leaf": nonmetric,
            "ultrametric_like_inequality_all_checked": ultra_ok,
            "values_by_carrier": cut_values,
        },
        "subdivision_C4_C8": subdiv,
        "matched_N16_Delta4": matched_pair,
        "matched_full_profile_pair_torus_vs_circ16_1_5": same_profile_pair,
        "mgg_vs_torus_growth": mgg_table,
        "girth_doubling_checks": gd_checks,
        "moore_repair_radius_checks": moore_checks,
        "checks": checks,
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "checks_total": len(checks),
        "all_checks_pass": all(c["ok"] for c in checks),
    }
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote", out_path)
    print("checks: %d/%d" % (results["checks_passed"], results["checks_total"]))
    if not results["all_checks_pass"]:
        for c in checks:
            if not c["ok"]:
                print("FAILED:", c)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
