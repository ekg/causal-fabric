#!/usr/bin/env python3
"""W7-B deterministic stdlib lab: realization fibers and non-forcing.

This producer is self-contained, deterministic and standard-library only.
It writes results.json in the same directory.  It does not import any prior
Wave-1--Wave-6 lab code.  Finite computations corroborate exact definitions,
non-forcing witnesses and positive forcing examples; asymptotic statements
belong to the companion note W7-B_realization_fibers_nonforcing.md.

Evidence labels used in the companion note:
  [E] exact finite computation produced here.
"""

from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

BLANK, INERT, ZERO, ONE = 0, 1, 2, 3


# --------------------------------------------------------------------------
# graph / metric utilities
# --------------------------------------------------------------------------

def graph_from_edges(n: int, edges) -> list[tuple[int, ...]]:
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u == v:
            continue
        assert 0 <= u < n and 0 <= v < n
        adj[u].add(v)
        adj[v].add(u)
    return [tuple(sorted(s)) for s in adj]


def edge_count(adj) -> int:
    return sum(len(x) for x in adj) // 2


def degree_sequence(adj) -> list[int]:
    return sorted(len(x) for x in adj)


def is_connected(adj) -> bool:
    n = len(adj)
    if n == 0:
        return False
    seen = {0}
    q = [0]
    for v in q:
        for u in adj[v]:
            if u not in seen:
                seen.add(u)
                q.append(u)
    return len(seen) == n


def bfs_distances(adj, start: int) -> list[int]:
    dist = [-1] * len(adj)
    dist[start] = 0
    q = [start]
    for v in q:
        for u in adj[v]:
            if dist[u] < 0:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


def all_pairs_distances(adj) -> list[list[int]]:
    return [bfs_distances(adj, s) for s in range(len(adj))]


def metric_diameter(dist) -> int:
    return max(max(row) for row in dist)


def graph_diameter(adj) -> int:
    return metric_diameter(all_pairs_distances(adj))


def graph_girth(adj):
    n = len(adj)
    best = None
    for u in range(n):
        for v in adj[u]:
            if u >= v:
                continue
            # shortest u-v path avoiding the direct edge
            dist = [-1] * n
            dist[u] = 0
            q = [u]
            for x in q:
                for y in adj[x]:
                    if (x == u and y == v) or (x == v and y == u):
                        continue
                    if dist[y] < 0:
                        dist[y] = dist[x] + 1
                        q.append(y)
            if dist[v] >= 0:
                cand = dist[v] + 1
                best = cand if best is None else min(best, cand)
    return best


def first_betti(adj):
    if not is_connected(adj):
        return None
    return edge_count(adj) - len(adj) + 1


def is_bipartite(adj) -> bool:
    n = len(adj)
    color = [-1] * n
    for s in range(n):
        if color[s] != -1:
            continue
        color[s] = 0
        q = [s]
        for v in q:
            for u in adj[v]:
                if color[u] == -1:
                    color[u] = 1 - color[v]
                    q.append(u)
                elif color[u] == color[v]:
                    return False
    return True


def component_sizes_after_removal(adj, removed) -> list[int]:
    n = len(adj)
    seen = set(removed)
    sizes = []
    for s in range(n):
        if s in seen:
            continue
        seen.add(s)
        q = [s]
        cnt = 0
        for v in q:
            cnt += 1
            for u in adj[v]:
                if u not in seen:
                    seen.add(u)
                    q.append(u)
        sizes.append(cnt)
    return sizes


def exact_balanced_separator(adj, max_k: int = 6):
    """Minimum |S| with every component of G-S of size <= 2|V|/3.

    Exact for the small graphs used here; returns (k, S) or (None, None) if
    not found up to max_k.
    """
    n = len(adj)
    for k in range(0, min(max_k, n) + 1):
        for S in itertools.combinations(range(n), k):
            sizes = component_sizes_after_removal(adj, S)
            mx = max(sizes) if sizes else 0
            if 3 * mx <= 2 * n:
                return k, list(S)
    return None, None


def balls_from_distances(dist):
    n = len(dist)
    diam = metric_diameter(dist)
    balls = {}
    for v in range(n):
        for r in range(0, diam + 1):
            mask = 0
            for u in range(n):
                if dist[v][u] <= r:
                    mask |= 1 << u
            balls[(v, r)] = mask
    return diam, balls


def min_set_cover(universe_mask: int, masks) -> int:
    """Exact minimum number of masks covering universe_mask (bit masks)."""
    if universe_mask == 0:
        return 0
    ms = sorted({m & universe_mask for m in masks if (m & universe_mask)})
    # retain inclusion-maximal masks only
    maximal = []
    for i, m in enumerate(ms):
        if not any(i != j and (m | ms[j]) == ms[j] for j in range(len(ms))):
            maximal.append(m)
    memo = {}

    def rec(rem: int) -> int:
        if rem == 0:
            return 0
        if rem in memo:
            return memo[rem]
        b = rem & -rem
        best = 10 ** 9
        for m in maximal:
            if m & b:
                val = 1 + rec(rem & ~m)
                if val < best:
                    best = val
        memo[rem] = best
        return best

    return rec(universe_mask)


def exact_discrete_doubling(dist):
    """Exact integer-radius doubling profile for an integer-valued metric.

    For unweighted graphs, B(x,r) depends on floor(r); covering B(x,r) by
    radius-r/2 balls means covering it by B(c, floor(r/2)).  Returns
    (lambda_int, diam, worst_case_tuple, table).  This is a finite convention
    for exact checks; it is not the asymptotic doubling dimension.
    """
    n = len(dist)
    diam, balls = balls_from_distances(dist)
    lam = 1
    worst = None
    table = []
    for r in range(1, diam + 1):
        half = r // 2
        masks = [balls[(c, half)] for c in range(n)]
        for x in range(n):
            target = balls[(x, r)]
            if half == 0:
                cov = target.bit_count()
            else:
                cov = min_set_cover(target, masks)
            table.append({"r": r, "x": x, "cover": cov})
            if cov > lam:
                lam = cov
                worst = (r, x, cov)
    return lam, diam, worst, table


def truncated_view(adj, colors, root: int, depth: int):
    """Rooted depth-'depth' universal-cover view, no ports, node-colored."""
    # nested tuple: (color, sorted child views)
    if depth == 0:
        return (colors[root],)
    children = [truncated_view(adj, colors, u, depth - 1) for u in adj[root]]
    children.sort()
    return (colors[root], tuple(children))


def views_for_graph(adj, colors, depth: int):
    return [truncated_view(adj, colors, v, depth) for v in range(len(adj))]


# --------------------------------------------------------------------------
# named small graphs
# --------------------------------------------------------------------------

def cycle_graph(n: int):
    return graph_from_edges(n, [(i, (i + 1) % n) for i in range(n)])


def path_graph(n: int):
    return graph_from_edges(n, [(i, i + 1) for i in range(n - 1)])


def complete_graph(n: int):
    return graph_from_edges(n, [(i, j) for i in range(n) for j in range(i + 1, n)])


def cube_q3():
    edges = []
    for x in range(8):
        for bit in range(3):
            y = x ^ (1 << bit)
            if x < y:
                edges.append((x, y))
    return graph_from_edges(8, edges)


def k33():
    return graph_from_edges(6, [(i, j) for i in range(3) for j in range(3, 6)])


def triangular_prism():
    return graph_from_edges(
        6,
        [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3),
         (0, 3), (1, 4), (2, 5)],
    )


def mobius_ladder_8():
    edges = [(i, (i + 1) % 8) for i in range(8)] + [(i, i + 4) for i in range(4)]
    return graph_from_edges(8, edges)


def torus_c4_c4():
    edges = set()
    for i in range(4):
        for j in range(4):
            u = 4 * i + j
            for v in (4 * ((i + 1) % 4) + j, 4 * i + (j + 1) % 4):
                if u != v:
                    edges.add((min(u, v), max(u, v)))
    return graph_from_edges(16, sorted(edges))


def complete_binary_tree(n: int):
    edges = []
    for i in range(n):
        l, r = 2 * i + 1, 2 * i + 2
        if l < n:
            edges.append((i, l))
        if r < n:
            edges.append((i, r))
    return graph_from_edges(n, edges)


# --------------------------------------------------------------------------
# covering tests
# --------------------------------------------------------------------------

def cover_map_ok(adj_prime, adj_base, mapping) -> bool:
    if set(mapping) != set(range(len(adj_base))):
        return False
    if len(adj_prime) == 0 or len(adj_base) == 0:
        return False
    for v in range(len(adj_prime)):
        images = sorted(mapping[u] for u in adj_prime[v])
        if images != sorted(adj_base[mapping[v]]):
            return False
    return True


def map_c6_to_c3(v: int) -> int:
    return v % 3


def map_q3_to_k4(x: int) -> int:
    w = x.bit_count()
    if w == 0 or w == 3:
        return 0
    if w == 1:
        return x.bit_length()  # 1, 2, 3
    comp = (~x) & 7
    return comp.bit_length()


def parity_step(adj, state):
    return tuple(
        (state[v] + sum(state[u] for u in adj[v])) % 2 for v in range(len(adj))
    )


def majority_step(adj, state):
    out = []
    for v in range(len(adj)):
        vals = [state[v]] + [state[u] for u in adj[v]]
        out.append(1 if 2 * sum(vals) > len(vals) else 0)
    return tuple(out)


# --------------------------------------------------------------------------
# hardened block blow-up and rule h
# --------------------------------------------------------------------------

def rule_h_step(adj, state):
    out = []
    for v in range(len(adj)):
        s = state[v]
        if s in (ZERO, ONE):
            out.append(s)
        elif s == INERT:
            out.append(INERT)
        else:  # BLANK
            z = sum(1 for u in adj[v] if state[u] == ZERO)
            o = sum(1 for u in adj[v] if state[u] == ONE)
            if z + o >= 2:
                out.append(ONE if o > z else ZERO)
            else:
                out.append(INERT)
    return tuple(out)


def block_blowup(base_adj, f: int):
    """W6-C Construction 4.1 block blow-up B_f(G)."""
    n = len(base_adj)
    k = f + 2
    adj = [set() for _ in range(n * k)]
    for b in range(n):
        for i in range(k):
            for j in range(i + 1, k):
                adj[b * k + i].add(b * k + j)
                adj[b * k + j].add(b * k + i)
    next_port = [0] * n
    for u in range(n):
        for v in base_adj[u]:
            if u < v:
                pu = u * k + next_port[u]
                next_port[u] += 1
                pv = v * k + next_port[v]
                next_port[v] += 1
                w1 = len(adj)
                adj.append(set())
                w2 = len(adj)
                adj.append(set())
                for a, b in ((pu, w1), (w1, w2), (w2, pv)):
                    adj[a].add(b)
                    adj[b].add(a)
    return [tuple(sorted(s)) for s in adj]


def pristine_state(adj, nblocks: int, f: int, bits):
    k = f + 2
    state = [INERT] * len(adj)
    for b in range(nblocks):
        val = ONE if bits[b] else ZERO
        for i in range(k):
            state[b * k + i] = val
    return tuple(state)


def check_block_blowup_properties(adj, nblocks: int, f: int):
    k = f + 2
    delta = f + 2
    checks = {}
    checks["max_degree_ok"] = max(len(x) for x in adj) <= delta
    internal_ok = True
    external_ok = True
    for b in range(nblocks):
        block = set(range(b * k, (b + 1) * k))
        for i in range(k):
            for j in range(i + 1, k):
                if (b * k + j) not in adj[b * k + i]:
                    checks["clique_ok"] = False
        for v in block:
            internal = sum(1 for u in adj[v] if u in block)
            if internal != k - 1:
                internal_ok = False
            if len(adj[v]) - internal > 1:
                external_ok = False
    connector_ok = True
    for v in range(nblocks * k, len(adj)):
        if sum(1 for u in adj[v] if u < nblocks * k) > 1:
            connector_ok = False
    distance_ok = True
    from collections import deque
    for b in range(nblocks):
        block = set(range(b * k, (b + 1) * k))
        dist = {v: 0 for v in block}
        q = deque(block)
        while q:
            v = q.popleft()
            for u in adj[v]:
                if u not in dist:
                    dist[u] = dist[v] + 1
                    q.append(u)
        for b2 in range(nblocks):
            if b2 == b:
                continue
            mind = min(dist[v] for v in range(b2 * k, (b2 + 1) * k))
            if mind < 3:
                distance_ok = False
    checks.update(
        clique_ok=checks.get("clique_ok", True),
        internal_degree_ok=internal_ok,
        external_degree_at_most_1=external_ok,
        connector_block_neighbours_at_most_1=connector_ok,
        block_distance_ge_3=distance_ok,
        connected=is_connected(adj),
    )
    checks["all_ok"] = all(checks.values())
    return checks


def adaptive_campaign_f1(adj, nblocks: int, bits, epochs: int):
    """Exhaustive over all per-epoch deletion sets |D|<=1 for f=1."""
    f = 1
    init = pristine_state(adj, nblocks, f, bits)
    n = len(adj)
    deletions = [()] + [(v,) for v in range(n)]
    transitions = 0

    def rec(state, t):
        nonlocal transitions
        if t == epochs:
            return True
        for D in deletions:
            attacked = list(state)
            for v in D:
                attacked[v] = BLANK
            # every block still has >=2 surviving equal bit cells
            for b in range(nblocks):
                vals = [
                    attacked[b * (f + 2) + i]
                    for i in range(f + 2)
                    if attacked[b * (f + 2) + i] in (ZERO, ONE)
                ]
                if len(vals) < 2 or len(set(vals)) != 1:
                    return False
            nxt = rule_h_step(adj, attacked)
            if nxt != init:
                return False
            transitions += 1
            if not rec(nxt, t + 1):
                return False
        return True

    ok = rec(init, 0)
    return ok, transitions, len(deletions)


def one_step_closure_f2(adj, nblocks: int, bits):
    """Exhaustive all deletion subsets |D|<=2 from pristine (f=2, K4)."""
    f = 2
    init = pristine_state(adj, nblocks, f, bits)
    n = len(adj)
    deletions = [()] + [(v,) for v in range(n)]
    deletions += list(itertools.combinations(range(n), 2))
    bad = 0
    for D in deletions:
        attacked = list(init)
        for v in D:
            attacked[v] = BLANK
        for b in range(nblocks):
            vals = [
                attacked[b * (f + 2) + i]
                for i in range(f + 2)
                if attacked[b * (f + 2) + i] in (ZERO, ONE)
            ]
            if len(vals) < 2 or len(set(vals)) != 1:
                bad += 1
                break
        if rule_h_step(adj, attacked) != init:
            bad += 1
    return bad == 0, len(deletions), bad


# --------------------------------------------------------------------------
# order dimension: standard example S_n
# --------------------------------------------------------------------------

def standard_example_rel(n: int):
    """a_i=i, b_i=n+i; a_i < b_j iff i != j."""
    return {(i, n + j) for i in range(n) for j in range(n) if i != j}


def coordinator_rel(n: int):
    return {(i, n + j) for i in range(n) for j in range(n)}


def is_linear_extension(order, rel, m: int) -> bool:
    pos = {x: i for i, x in enumerate(order)}
    return all(pos[u] < pos[v] for u, v in rel)


def linear_extensions(rel, m: int):
    out = []
    for perm in itertools.permutations(range(m)):
        if is_linear_extension(perm, rel, m):
            out.append(perm)
    return out


def intersection_of_orders(orders, m: int):
    rel = set()
    for u in range(m):
        for v in range(m):
            if u != v and all(o.index(u) < o.index(v) for o in orders):
                rel.add((u, v))
    return rel


def corrected_Sn_realizer(n: int):
    """For each i: all a_j (j!=i), then b_i, then a_i, then all b_j (j!=i)."""
    orders = []
    for i in range(n):
        order = [j for j in range(n) if j != i]
        order += [n + i, i]
        order += [n + j for j in range(n) if j != i]
        orders.append(tuple(order))
    return orders


# --------------------------------------------------------------------------
# fiber-decomposition toy
# --------------------------------------------------------------------------

def analyze_fiber_toy():
    # realization records: (name, Obs, G)
    recs = [
        ("r0", "a", 0),
        ("r1", "a", 0),
        ("r2", "b", 1),
        ("r3", "b", 1),
        ("r4", "b", 0),
    ]
    ids = [r[0] for r in recs]
    obs = {r[0]: r[1] for r in recs}
    gval = {r[0]: r[2] for r in recs}
    obs_fibers = {}
    for r in ids:
        obs_fibers.setdefault(obs[r], set()).add(r)
    all_subsets = []
    for mask in range(1, 1 << len(ids)):
        F = [ids[i] for i in range(len(ids)) if mask & (1 << i)]
        vals = {gval[r] for r in F}
        forced = len(vals) <= 1
        # Obs-recoverable on F: every same-Obs pair in F has equal G
        recoverable = True
        for i in range(len(F)):
            for j in range(i + 1, len(F)):
                if obs[F[i]] == obs[F[j]] and gval[F[i]] != gval[F[j]]:
                    recoverable = False
        obs_defined = all(
            (obs_fibers[obs[r]].issubset(set(F))) for r in F
        )
        # for Obs-defined F, induced value must be constant on Obs(F)
        profile_constant = True
        if recoverable:
            by_obs = {}
            for r in F:
                by_obs.setdefault(obs[r], set()).add(gval[r])
            profile_constant = all(len(v) == 1 for v in by_obs.values())
            profile_values = {next(iter(v)) for v in by_obs.values()}
            profile_constant = profile_constant and len(profile_values) <= 1
        all_subsets.append({
            "F": F,
            "forced": forced,
            "recoverable": recoverable,
            "obs_defined": obs_defined,
            "profile_constant": profile_constant,
        })
    forced_count = sum(1 for x in all_subsets if x["forced"])
    recoverable_count = sum(1 for x in all_subsets if x["recoverable"])
    obs_defined = [x for x in all_subsets if x["obs_defined"]]
    forced_implies_recoverable = all(
        (not x["forced"]) or x["recoverable"] for x in all_subsets
    )
    obs_defined_theorem = all(
        x["forced"] == (x["recoverable"] and x["profile_constant"])
        for x in obs_defined
    )
    recoverable_not_forced = [
        x["F"] for x in all_subsets if x["recoverable"] and not x["forced"]
    ]
    return {
        "realizations": [
            {"id": r[0], "Obs": r[1], "G": r[2]} for r in recs
        ],
        "obs_fiber_sizes": {k: len(v) for k, v in sorted(obs_fibers.items())},
        "n_nonempty_behaviors": len(all_subsets),
        "n_forced": forced_count,
        "n_recoverable": recoverable_count,
        "n_obs_defined": len(obs_defined),
        "forced_implies_recoverable_all": forced_implies_recoverable,
        "obs_defined_theorem_all": obs_defined_theorem,
        "recoverable_not_forced_witness": recoverable_not_forced[:3],
        "same_obs_different_G_pair": ["r2", "r4"],
        "obs_defined_behaviors": [x["F"] for x in obs_defined],
    }


# --------------------------------------------------------------------------
# main assembly
# --------------------------------------------------------------------------

def main():
    checks = []
    def add_check(name, cond):
        checks.append({"name": name, "passed": bool(cond)})
        if not cond:
            raise AssertionError(f"check failed: {name}")

    # ---------------- fiber toy ----------------
    toy = analyze_fiber_toy()
    add_check("toy_forced_implies_recoverable", toy["forced_implies_recoverable_all"])
    add_check("toy_obs_defined_theorem", toy["obs_defined_theorem_all"])
    add_check("toy_recoverable_not_forced_exists", len(toy["recoverable_not_forced_witness"]) > 0)

    # ---------------- regular graph / view witnesses ----------------
    named = {
        "C3": cycle_graph(3),
        "C6": cycle_graph(6),
        "C16": cycle_graph(16),
        "P6": path_graph(6),
        "K4": complete_graph(4),
        "Q3": cube_q3(),
        "K3_3": k33(),
        "prism": triangular_prism(),
        "Mobius8": mobius_ladder_8(),
        "torus4x4": torus_c4_c4(),
        "bintree7": complete_binary_tree(7),
        "bintree15": complete_binary_tree(15),
    }
    for name, adj in named.items():
        add_check(f"graph_connected_{name}", is_connected(adj))

    # invariant / doubling table for named graphs
    graph_table = {}
    for name, adj in named.items():
        dist = all_pairs_distances(adj)
        lam, diam, worst, _ = exact_discrete_doubling(dist)
        degs = degree_sequence(adj)
        max_deg = max(degs)
        M_unit = max(
            sum(1 for j in range(len(adj)) if dist[i][j] <= 1)
            for i in range(len(adj))
        )
        # finite check of the A4-style ball inequality and cone bound
        ineq_ok = True
        cone_ok = True
        for x in range(len(adj)):
            for R in range(1, diam + 1):
                bsz = sum(1 for y in range(len(adj)) if dist[x][y] <= R)
                if bsz > M_unit * (lam ** ((R - 1).bit_length())):
                    ineq_ok = False
                if bsz > (max_deg + 1) ** R:
                    cone_ok = False
        sep_k, _ = exact_balanced_separator(adj)
        graph_table[name] = {
            "N": len(adj),
            "E": edge_count(adj),
            "degrees": degs,
            "max_degree": max_deg,
            "diameter": diam,
            "girth": graph_girth(adj),
            "beta1": first_betti(adj),
            "bipartite": is_bipartite(adj),
            "M_unit_ball": M_unit,
            "lambda_discrete": lam,
            "lambda_worst": list(worst) if worst else None,
            "balanced_separator_exact": sep_k,
            "ball_inequality_ok": ineq_ok,
            "cone_inequality_ok": cone_ok,
        }
        add_check(f"ball_ineq_{name}", ineq_ok and cone_ok)
    add_check("bintree_doubling_exceeds_cycle",
              graph_table["bintree15"]["lambda_discrete"] >
              graph_table["C16"]["lambda_discrete"])
    add_check("same_N_cubic_girth_split",
              graph_table["K3_3"]["girth"] != graph_table["prism"]["girth"])
    add_check("same_N_cubic_diameter_split",
              graph_table["Q3"]["diameter"] != graph_table["Mobius8"]["diameter"])

    # view equality across regular graphs (uniform initial state)
    pairs = [
        ("C3_C6", "C3", "C6"),
        ("K4_Q3", "K4", "Q3"),
        ("K33_prism", "K3_3", "prism"),
        ("Q3_Mobius8", "Q3", "Mobius8"),
    ]
    regular_pairs = {}
    for pair_name, a_name, b_name in pairs:
        ga, gb = named[a_name], named[b_name]
        va = views_for_graph(ga, (0,) * len(ga), 3)
        vb = views_for_graph(gb, (0,) * len(gb), 3)
        within_a = len(set(va)) == 1
        within_b = len(set(vb)) == 1
        equal_ab = (va[0] == vb[0]) if (within_a and within_b) else False
        same_degree = degree_sequence(ga) == degree_sequence(gb) and len(set(degree_sequence(ga))) == 1
        regular_pairs[pair_name] = {
            "graphs": [a_name, b_name],
            "same_degree_sequence": same_degree,
            "same_N": len(ga) == len(gb),
            "views_equal_up_to_depth_3": bool(equal_ab and within_a and within_b),
            "invariants": {
                a_name: {
                    "N": graph_table[a_name]["N"],
                    "diameter": graph_table[a_name]["diameter"],
                    "girth": graph_table[a_name]["girth"],
                    "beta1": graph_table[a_name]["beta1"],
                    "bipartite": graph_table[a_name]["bipartite"],
                },
                b_name: {
                    "N": graph_table[b_name]["N"],
                    "diameter": graph_table[b_name]["diameter"],
                    "girth": graph_table[b_name]["girth"],
                    "beta1": graph_table[b_name]["beta1"],
                    "bipartite": graph_table[b_name]["bipartite"],
                },
            },
        }
        add_check(f"regular_pair_views_{pair_name}", regular_pairs[pair_name]["views_equal_up_to_depth_3"])

    # ---------------- covering transfer ----------------
    covers = {}
    cover_specs = [
        ("C6_to_C3", cycle_graph(6), cycle_graph(3), [map_c6_to_c3(i) for i in range(6)]),
        ("Q3_to_K4", cube_q3(), complete_graph(4), [map_q3_to_k4(x) for x in range(8)]),
    ]
    for cname, gp, gb, mp in cover_specs:
        ok_cover = cover_map_ok(gp, gb, mp)
        fiber_size = len(gp) // len(gb)
        base_colors = tuple((i * 7 + 1) % 2 for i in range(len(gb)))
        lift_colors = tuple(base_colors[mp[i]] for i in range(len(gp)))
        views_equal = True
        for depth in (1, 2, 3):
            vp = views_for_graph(gp, lift_colors, depth)
            vb = views_for_graph(gb, base_colors, depth)
            if any(vp[i] != vb[mp[i]] for i in range(len(gp))):
                views_equal = False
        trajectory = {}
        for rule_name, fn in (("parity", parity_step), ("majority", majority_step)):
            state_b = base_colors
            state_p = lift_colors
            ok = True
            for _t in range(4):
                if any(state_p[i] != state_b[mp[i]] for i in range(len(gp))):
                    ok = False
                state_b = fn(gb, state_b)
                state_p = fn(gp, state_p)
            trajectory[rule_name] = ok
        # ball volumes from a root (for C3/C6 and K4/Q3 root 0)
        distb = all_pairs_distances(gb)
        distp = all_pairs_distances(gp)
        rootb = mp[0]
        max_r = max(graph_diameter(gb), graph_diameter(gp))
        ball_sizes_b = [
            sum(1 for j in range(len(gb)) if distb[rootb][j] <= r)
            for r in range(1, max_r + 1)
        ]
        ball_sizes_p = [
            sum(1 for j in range(len(gp)) if distp[0][j] <= r)
            for r in range(1, max_r + 1)
        ]
        covers[cname] = {
            "base": cname.split("_to_")[1],
            "cover": cname.split("_to_")[0],
            "cover_map_ok": ok_cover,
            "covering_degree": fiber_size,
            "N_base": len(gb),
            "N_cover": len(gp),
            "beta1_base": first_betti(gb),
            "beta1_cover": first_betti(gp),
            "beta1_covering_identity_ok": (
                first_betti(gp) == fiber_size * (first_betti(gb) - 1) + 1
            ),
            "diam_base": graph_table[cname.split("_to_")[1]]["diameter"],
            "diam_cover": graph_table[cname.split("_to_")[0]]["diameter"],
            "girth_base": graph_table[cname.split("_to_")[1]]["girth"],
            "girth_cover": graph_table[cname.split("_to_")[0]]["girth"],
            "views_equal_all_depths_1_2_3": views_equal,
            "lifted_trajectory_equal": trajectory,
            "ball_sizes_base_radii": ball_sizes_b,
            "ball_sizes_cover_radii": ball_sizes_p,
        }
        add_check(f"cover_ok_{cname}", ok_cover and fiber_size >= 2)
        add_check(f"cover_beta_{cname}", covers[cname]["beta1_covering_identity_ok"])
        add_check(f"cover_views_{cname}", views_equal)
        add_check(f"cover_traj_{cname}", all(trajectory.values()))

    # ---------------- repair blow-up f=1 ----------------
    base_carriers = {
        "P4": (path_graph(4), (1, 0, 1, 0)),
        "C4": (cycle_graph(4), (1, 1, 0, 0)),
        "K4": (complete_graph(4), (1, 0, 1, 1)),
        "star4": (graph_from_edges(4, [(0, 1), (0, 2), (0, 3)]), (1, 0, 1, 0)),
    }
    repair = {
        "f": 1,
        "Delta": 3,
        "alphabet_bits": 2,
        "rule": "h_threshold2",
        "block_template": "K3",
        "periods_exhausted": 3,
        "carriers": {},
    }
    total_transitions = 0
    for cname, (base, bits) in base_carriers.items():
        blow = block_blowup(base, 1)
        prop_checks = check_block_blowup_properties(blow, len(base), 1)
        ok_campaign, transitions, per_epoch_choices = adaptive_campaign_f1(
            blow, len(base), bits, epochs=3
        )
        total_transitions += transitions
        dist = all_pairs_distances(blow)
        lam, diam, worst, _ = exact_discrete_doubling(dist)
        sep_k, sep_set = exact_balanced_separator(blow)
        repair["carriers"][cname] = {
            "base_N": len(base),
            "base_diameter": graph_diameter(base),
            "base_balanced_separator_exact": exact_balanced_separator(base)[0],
            "blowup_N": len(blow),
            "blowup_E": edge_count(blow),
            "blowup_diameter": diam,
            "blowup_balanced_separator_exact": sep_k,
            "blowup_lambda_discrete": lam,
            "blowup_lambda_worst": list(worst) if worst else None,
            "degree_values": sorted(set(degree_sequence(blow))),
            "property_checks": prop_checks,
            "adaptive_campaign_T3_ok": ok_campaign,
            "per_epoch_deletion_choices": per_epoch_choices,
            "update_transitions_checked": transitions,
        }
        add_check(f"blowup_props_{cname}", prop_checks["all_ok"])
        add_check(f"blowup_campaign_{cname}", ok_campaign)
    repair["total_update_transitions"] = total_transitions
    add_check("repair_carriers_differ_diameter",
              len({repair["carriers"][c]["blowup_diameter"] for c in repair["carriers"]}) > 1)
    add_check("repair_carriers_differ_separator",
              len({repair["carriers"][c]["blowup_balanced_separator_exact"] for c in repair["carriers"]}) > 1)

    # ---------------- repair blow-up f=2 one-step closure ----------------
    repair_f2 = {"f": 2, "Delta": 4, "block_template": "K4", "carriers": {}}
    for cname, base, bits in (
        ("P3", path_graph(3), (1, 0, 1)),
        ("C3", cycle_graph(3), (1, 0, 0)),
    ):
        blow = block_blowup(base, 2)
        prop_checks = check_block_blowup_properties(blow, len(base), 2)
        ok, n_actions, bad = one_step_closure_f2(blow, len(base), bits)
        repair_f2["carriers"][cname] = {
            "base_N": len(base),
            "blowup_N": len(blow),
            "blowup_E": edge_count(blow),
            "delete_actions_checked": n_actions,
            "bad_transitions": bad,
            "one_step_closure_ok": ok,
            "property_checks": prop_checks,
        }
        add_check(f"f2_props_{cname}", prop_checks["all_ok"])
        add_check(f"f2_closure_{cname}", ok)

    # ---------------- metric dressing on the same path P6 ----------------
    p6 = path_graph(6)
    dist_path = all_pairs_distances(p6)
    dist_equilateral = [[0 if i == j else 1 for j in range(6)] for i in range(6)]
    def metric_summary(dist, name):
        lam, diam, worst, _ = exact_discrete_doubling(dist)
        M = max(sum(1 for j in range(len(dist)) if dist[i][j] <= 1) for i in range(len(dist)))
        steps_ok = True
        for i in range(len(dist)):
            if dist[i][i] > 1:
                steps_ok = False
        for i, adj in enumerate(p6):
            for j in adj:
                if dist[i][j] > 1:
                    steps_ok = False
        return {
            "name": name,
            "M_unit_ball": M,
            "lambda_discrete": lam,
            "diameter": diam,
            "lambda_worst": list(worst) if worst else None,
            "direct_steps_length_le_1": steps_ok,
        }
    metric_dressing = {
        "carrier": "P6",
        "N": 6,
        "metrics": {
            "path_shortest_path": metric_summary(dist_path, "path"),
            "equilateral_unit": metric_summary(dist_equilateral, "equilateral"),
        },
    }
    add_check("metric_dressing_steps_ok",
              all(m["direct_steps_length_le_1"] for m in metric_dressing["metrics"].values()))
    add_check("metric_dressing_differs",
              metric_dressing["metrics"]["path_shortest_path"]["M_unit_ball"] !=
              metric_dressing["metrics"]["equilateral_unit"]["M_unit_ball"])

    # ---------------- order dimension standard example ----------------
    orderdim = {}
    for n in (2, 3, 4):
        m = 2 * n
        rel = standard_example_rel(n)
        exts = linear_extensions(rel, m)
        max_rev = 0
        rev_hist = {}
        for perm in exts:
            pos = {x: i for i, x in enumerate(perm)}
            rev = sum(1 for i in range(n) if pos[n + i] < pos[i])
            rev_hist[rev] = rev_hist.get(rev, 0) + 1
            max_rev = max(max_rev, rev)
        L = corrected_Sn_realizer(n)
        L_valid = [is_linear_extension(order, rel, m) for order in L]
        inter = intersection_of_orders(L, m)
        # coordinator complete height-2 poset
        rel_c = coordinator_rel(n)
        o1 = tuple(range(m))
        o2 = tuple(list(range(n - 1, -1, -1)) + list(range(m - 1, n - 1, -1)))
        inter_c = intersection_of_orders([o1, o2], m)
        coord_ok = (inter_c == rel_c)
        coord_not_chain = len(linear_extensions(rel_c, m)) > 1
        orderdim[f"n{n}"] = {
            "n": n,
            "num_elements": m,
            "num_linear_extensions": len(exts),
            "max_diagonal_pairs_reversed_in_one_extension": max_rev,
            "histogram_diagonal_reversals": {str(k): v for k, v in sorted(rev_hist.items())},
            "explicit_corrected_realizer_valid": all(L_valid),
            "explicit_corrected_realizer_intersection_is_Sn": inter == rel,
            "dim_Sn": n,
            "coordinator_two_order_intersection_is_complete_height2": coord_ok,
            "coordinator_not_a_chain": coord_not_chain,
            "coordinator_dim": 2,
        }
        add_check(f"orderdim_maxrev_{n}", max_rev == 1)
        add_check(f"orderdim_realizer_{n}", all(L_valid) and inter == rel)
        add_check(f"orderdim_coordinator_{n}", coord_ok and coord_not_chain)

    # ---------------- assemble results ----------------
    result = {
        "meta": {
            "lane": "W7-B",
            "wave": 7,
            "stdlib_only": True,
            "deterministic": True,
            "note": "Finite corroboration only; asymptotic claims are in the companion note.",
        },
        "fiber_decomposition_toy": toy,
        "regular_graph_view_nonforcing": {
            "observation": "no-port universal-cover views with uniform initial state",
            "view_depth_checked": 3,
            "pairs": regular_pairs,
        },
        "cover_transfer": covers,
        "repair_blowup_f1": repair,
        "repair_blowup_f2_one_step": repair_f2,
        "metric_dressing_P6": metric_dressing,
        "order_dimension_standard_example": orderdim,
        "ball_doubling_table": graph_table,
        "checks": {
            "total": len(checks),
            "passed": sum(1 for c in checks if c["passed"]),
            "all_passed": all(c["passed"] for c in checks),
        },
    }

    out_path = Path(__file__).resolve().parent / "results.json"
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(f"wrote {out_path}")
    print(f"checks: {result['checks']['passed']}/{result['checks']['total']}")
    print(f"repair f=1 transitions: {total_transitions}")


if __name__ == "__main__":
    main()
