#!/usr/bin/env python3
"""R3 — Geometry under a matched local budget (Wave 3, Computation as Spacetime).

Exact finite experiment comparing 2-D grids, bounded-degree low-diameter /
random / degree-preserving rewired graphs, paths/cycles and balanced trees under
one matched local budget:

    alphabet b = 1 bit, closed-neighbourhood fan-in <= 5, max degree <= 4,
    same finite local rule family (parity or majority-with-self-tiebreak),
    same temporal extent T = 8, same family-independent Lorentzian-free
    layered causal template.

The script is stdlib-only and deterministic; it writes ``results.json`` next to
itself.  It deliberately separates:

  * the supplied spatial skeleton (graph metric, degree, separator, doubling,
    growth) from
  * the anonymous layered causal fabric (parents, state labels, ranks) and
  * an observer reconstruction that sees only shuffled parent lists.

No physical, quantum-gravity, relativity or novelty claim is made: all
statements are exact finite facts about the declared constructions.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import sys
from collections import deque

T_LAYERS = 8
ALPHABET_BITS = 1
MAX_FANIN_BOUND = 5       # closed neighbourhood of a degree-4 vertex
MAX_DEGREE_BOUND = 4
RULES = ("parity", "majority")

# ---------------------------------------------------------------------------
# graph builders (simple undirected graphs, vertices 0..n-1)
# ---------------------------------------------------------------------------

def path_graph(n):
    adj = [set() for _ in range(n)]
    for i in range(n - 1):
        adj[i].add(i + 1)
        adj[i + 1].add(i)
    return [sorted(s) for s in adj]


def cycle_graph(n):
    adj = [set() for _ in range(n)]
    for i in range(n):
        j = (i + 1) % n
        adj[i].add(j)
        adj[j].add(i)
    return [sorted(s) for s in adj]


def torus_grid(side):
    n = side * side
    adj = [set() for _ in range(n)]
    for i in range(side):
        for j in range(side):
            v = i * side + j
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u = ((i + di) % side) * side + ((j + dj) % side)
                if u != v:
                    adj[v].add(u)
    return [sorted(s) for s in adj]


def complete_binary_tree(n):
    """Heap-ordered complete binary tree on n vertices (root 0, max deg 3)."""
    adj = [set() for _ in range(n)]
    for v in range(1, n):
        p = (v - 1) // 2
        adj[p].add(v)
        adj[v].add(p)
    return [sorted(s) for s in adj]


def _add_edges(adj, edges):
    for a, b in edges:
        if a != b:
            adj[a].add(b)
            adj[b].add(a)


def _perfect_matching(rng, n):
    perm = list(range(n))
    rng.shuffle(perm)
    return [(perm[2 * i], perm[2 * i + 1]) for i in range(n // 2)]


def random_4regular(n, seed, max_tries=500):
    """Cycle (degree 2) + two edge-disjoint random perfect matchings.

    Guaranteed simple and connected (contains the spanning cycle).  For n = 16
    and n = 36 this is a deterministic low-diameter / expander candidate; we
    verify its diameter and ball growth rather than assuming expansion.
    """
    assert n % 2 == 0
    rng = random.Random(seed)
    base_edges = {(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)}
    for _ in range(max_tries):
        adj = [set() for _ in range(n)]
        for a, b in base_edges:
            adj[a].add(b)
            adj[b].add(a)
        used = set(base_edges)
        ok = True
        for _m in range(2):
            done = False
            for _try in range(max_tries):
                m = _perfect_matching(rng, n)
                es = {(min(a, b), max(a, b)) for a, b in m}
                if len(es) == n // 2 and not (es & used):
                    used |= es
                    for a, b in es:
                        adj[a].add(b)
                        adj[b].add(a)
                    done = True
                    break
            if not done:
                ok = False
                break
        if ok:
            g = [sorted(s) for s in adj]
            if is_connected(g) and all(len(s) == 4 for s in g):
                return g
    raise RuntimeError("failed to build random 4-regular graph")


def rewired_grid(side, seed, swaps=240):
    """Degree-preserving 2-switch rewiring of the side x side torus grid."""
    rng = random.Random(seed)
    adj = [set(s) for s in torus_grid(side)]
    edges = set()
    for u in range(len(adj)):
        for v in adj[u]:
            if u < v:
                edges.add((u, v))
    done = 0
    attempts = 0
    def norm(x, y):
        return (x, y) if x < y else (y, x)
    while done < swaps and attempts < swaps * 40:
        attempts += 1
        e1, e2 = rng.sample(sorted(edges), 2)
        a, b = e1
        c, d = e2
        if len({a, b, c, d}) < 4:
            continue
        if rng.random() < 0.5:
            c, d = d, c
        n1, n2 = norm(a, c), norm(b, d)
        if n1 in edges or n2 in edges or a == c or b == d:
            continue
        # perform 2-switch: remove (a,b),(c,d); add (a,c),(b,d)
        edges.discard(e1)
        edges.discard(e2)
        adj[a].discard(b); adj[b].discard(a)
        adj[c].discard(d); adj[d].discard(c)
        for x, y in ((a, c), (b, d)):
            adj[x].add(y); adj[y].add(x)
            edges.add(norm(x, y))
        done += 1
    g = [sorted(s) for s in adj]
    assert done == swaps, (done, swaps)
    assert all(len(s) == 4 for s in g), "degree sequence changed"
    assert is_connected(g), "rewiring disconnected the graph"
    return g


def star_graph(n):
    adj = [set() for _ in range(n)]
    for v in range(1, n):
        adj[0].add(v); adj[v].add(0)
    return [sorted(s) for s in adj]


def complete_graph(n):
    adj = [set() for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u != v:
                adj[u].add(v)
    return [sorted(s) for s in adj]


# ---------------------------------------------------------------------------
# graph invariants
# ---------------------------------------------------------------------------

def is_connected(adj):
    n = len(adj)
    seen = {0}
    dq = deque([0])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if v not in seen:
                seen.add(v); dq.append(v)
    return len(seen) == n


def bfs_dist(adj, src):
    n = len(adj)
    dist = [None] * n
    dist[src] = 0
    dq = deque([src])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1
                dq.append(v)
    return dist


def all_pairs_dist(adj):
    return [bfs_dist(adj, s) for s in range(len(adj))]


def graph_core_stats(adj, dist):
    n = len(adj)
    degs = [len(s) for s in adj]
    ecc = [max(d for d in row if d is not None) for row in dist]
    diameter = max(ecc)
    radius = min(ecc)
    edges = sum(degs) // 2
    return {
        "n": n,
        "edges": edges,
        "degree_sequence": sorted(degs, reverse=True),
        "min_degree": min(degs),
        "max_degree": max(degs),
        "mean_degree": round(sum(degs) / n, 6),
        "connected": is_connected(adj),
        "diameter": diameter,
        "radius": radius,
        "eccentricities": ecc,
        "radius_vertices": [i for i, e in enumerate(ecc) if e == radius],
        "unit_ball_density_M": max(deg + 1 for deg in degs),
    }


def ball_mask_from_dist(row, doubled_radius):
    """Bitmask of vertices with 2*dist <= doubled_radius."""
    mask = 0
    for u, d in enumerate(row):
        if d is not None and 2 * d <= doubled_radius:
            mask |= 1 << u
    return mask


def bits(mask):
    out = []
    while mask:
        lsb = mask & -mask
        out.append(lsb.bit_length() - 1)
        mask ^= lsb
    return out


def exact_set_cover(target, masks):
    """Exact minimum number of masks whose union covers target (n <= ~18)."""
    masks = [m & target for m in masks if m & target]
    # remove dominated masks
    masks = sorted(set(masks), key=lambda m: -m.bit_count())
    keep = []
    for m in masks:
        if not any((m | k) == k for k in keep):
            keep.append(m)
    masks = keep
    if target == 0:
        return 0
    full = target
    best = [len(masks) + 1]

    def rec(covered, count):
        if covered == full:
            best[0] = min(best[0], count)
            return
        if count >= best[0] - 1:
            return
        # choose an uncovered element with fewest candidate masks
        rem = full & ~covered
        best_choices = None
        for v in bits(rem):
            choices = [m for m in masks if (m >> v) & 1]
            if best_choices is None or len(choices) < len(best_choices):
                best_choices = choices
            if len(choices) == 1:
                break
        for m in sorted(best_choices, key=lambda m: -(m & ~covered).bit_count()):
            rec(covered | m, count + 1)

    rec(0, 0)
    return best[0]


def greedy_cover_count(target, masks):
    coverage = []
    for m in masks:
        c = m & target
        if c:
            coverage.append(c)
    covered = 0
    count = 0
    while covered != target:
        best_c = None
        best_gain = -1
        for c in coverage:
            gain = (c & ~covered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best_c = c
        if best_gain <= 0:
            raise RuntimeError("uncoverable target")
        covered |= best_c
        count += 1
    return count


def doubling_proxy(adj, dist, exact_limit=18):
    """Covering-number bounds for every ball scale R = 1..diameter.

    A ball of doubled radius 2R (graph radius R) is covered by balls of doubled
    radius R (graph radius R/2).  For n <= exact_limit the covering number is
    exact; otherwise we report [counting_lower, greedy_upper].
    """
    n = len(adj)
    diameter = max(max(d for d in row if d is not None) for row in dist)
    by_scale = []
    worst_upper = 1
    worst_lower = 1
    for R in range(1, diameter + 1):
        covers_upper = []
        covers_lower = []
        for v in range(n):
            target = ball_mask_from_dist(dist[v], 2 * R)
            # half-radius R/2 -> doubled radius R
            masks = [ball_mask_from_dist(dist[c], R) for c in range(n)]
            if R == 1:
                # half-radius 0.5: each ball is a singleton
                cover = target.bit_count()
                lo = hi = cover
            elif n <= exact_limit:
                cover = exact_set_cover(target, masks)
                lo = hi = cover
            else:
                hi = greedy_cover_count(target, masks)
                max_half = max((m & target).bit_count() for m in masks)
                lo = (target.bit_count() + max_half - 1) // max_half
            covers_upper.append(hi)
            covers_lower.append(lo)
        worst_upper = max(worst_upper, max(covers_upper))
        worst_lower = max(worst_lower, max(covers_lower))
        by_scale.append({
            "R": R,
            "max_cover": max(covers_upper),
            "min_cover": min(covers_upper),
            "median_cover": sorted(covers_upper)[n // 2],
            "lower_bound_max_cover": max(covers_lower),
            "exact": bool(n <= exact_limit or R == 1),
        })
    return {
        "lambda_upper": worst_upper,
        "lambda_lower": worst_lower,
        "doubling_dim_upper": round(math.log2(worst_upper), 6),
        "doubling_dim_lower": round(math.log2(worst_lower), 6),
        "by_scale": by_scale,
    }


def components_after_removal(adj, removed_mask):
    n = len(adj)
    seen = 0
    comps = []
    for s in range(n):
        if (removed_mask >> s) & 1 or (seen >> s) & 1:
            continue
        comp = 0
        dq = deque([s])
        seen |= 1 << s
        while dq:
            u = dq.popleft()
            comp |= 1 << u
            for v in adj[u]:
                if not ((removed_mask >> v) & 1) and not ((seen >> v) & 1):
                    seen |= 1 << v
                    dq.append(v)
        comps.append(comp.bit_count())
    return comps


def balanced_separator_exact(adj, balance_denom=2):
    """Exact minimum vertex subset whose deletion leaves all comps <= n/2."""
    n = len(adj)
    limit = n // balance_denom
    for k in range(n + 1):
        for comb in itertools.combinations(range(n), k):
            mask = 0
            for v in comb:
                mask |= 1 << v
            comps = components_after_removal(adj, mask)
            if max(comps, default=0) <= limit:
                return {"size": k, "example": list(comb), "balance_limit": limit,
                        "exact": True}
    return {"size": n, "example": list(range(n)), "balance_limit": limit,
            "exact": True}


def balanced_separator_bounds(adj, exhaustive_up_to=3, balance_denom=2):
    """For larger n: exact no-separator certificate up to k, ball-boundary upper bound."""
    n = len(adj)
    limit = n // balance_denom
    found_low = None
    for k in range(1, exhaustive_up_to + 1):
        for comb in itertools.combinations(range(n), k):
            mask = 0
            for v in comb:
                mask |= 1 << v
            comps = components_after_removal(adj, mask)
            if max(comps, default=0) <= limit:
                found_low = {"size": k, "example": list(comb)}
                break
        if found_low:
            break
    lower = found_low["size"] if found_low else exhaustive_up_to + 1
    # heuristic upper bound: boundary of a ball B(r,h) with |B| <= n/2
    dist = all_pairs_dist(adj)
    best = None
    for r in range(n):
        for h in range(1, max(dist[r]) + 1):
            B = {u for u, d in enumerate(dist[r]) if d <= h}
            if len(B) >= n // 2:
                break
            boundary = set()
            for u in B:
                for v in adj[u]:
                    if v not in B:
                        boundary.add(v)
            mask = 0
            for v in boundary:
                mask |= 1 << v
            comps = components_after_removal(adj, mask)
            if max(comps, default=0) <= limit:
                if best is None or len(boundary) < best["size"]:
                    best = {"size": len(boundary), "example": sorted(boundary),
                            "method": "boundary of BFS ball", "ball_radius": h,
                            "ball_center": r}
    if found_low is not None:
        # exhaustive increasing-k search found the exact minimum <= exhaustive_up_to
        upper = found_low["size"]
        lower = found_low["size"]
        upper_witness = {"size": found_low["size"], "example": found_low["example"],
                         "method": "exhaustive subset enumeration up to k=" + str(exhaustive_up_to)}
        exact_found = True
    else:
        upper = best["size"] if best else n
        upper_witness = best
        exact_found = False
    return {
        "lower_bound": lower,
        "upper_bound": upper,
        "exhaustive_up_to": exhaustive_up_to,
        "exact_found_by_exhaustive_search": exact_found,
        "upper_witness": upper_witness,
        "balanced_definition": f"all components <= floor(n/{balance_denom}) = {limit}",
        "exact": bool(exact_found),
    }


def cheeger_ball_proxy(adj, dist):
    """min |d(B)| / |B| over BFS balls B with |B| <= n/2 (upper bound on Cheeger)."""
    n = len(adj)
    best = None
    for r in range(n):
        for h in range(0, max(dist[r]) + 1):
            B = {u for u, d in enumerate(dist[r]) if d <= h}
            if len(B) > n // 2:
                break
            cut = 0
            for u in B:
                for v in adj[u]:
                    if v not in B:
                        cut += 1
            val = cut / len(B)
            if best is None or val < best[0]:
                best = (val, r, h, len(B), cut)
    return {"min_edge_boundary_over_size": round(best[0], 6),
            "center": best[1], "ball_radius": best[2],
            "ball_size": best[3], "edge_boundary": best[4],
            "scope": "BFS balls of size <= n/2 only"}


def growth_proxies(adj, dist):
    n = len(adj)
    diameter = max(max(d for d in row if d is not None) for row in dist)
    mean_ball = []
    shell = []
    for h in range(diameter + 1):
        sizes = [sum(1 for d in row if d is not None and d <= h) for row in dist]
        mean_ball.append(round(sum(sizes) / n, 6))
    for h in range(1, diameter + 1):
        shell.append(round(mean_ball[h] - mean_ball[h - 1], 6))
    # log-log slope over pre-saturation range 1.5 <= mean ball <= 0.5 n
    pts = []
    for h in range(1, diameter + 1):
        if 1.5 <= mean_ball[h] <= 0.5 * n:
            pts.append((h, mean_ball[h]))
    slope = None
    used = []
    if len(pts) >= 2:
        xs = [math.log(p[0]) for p in pts]
        ys = [math.log(p[1]) for p in pts]
        mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = sum((x - mx) ** 2 for x in xs)
        if den > 0:
            slope = round(num / den, 6)
        used = [p[0] for p in pts]
    return {
        "mean_ball_size_by_radius": mean_ball,
        "mean_shell_size_by_radius": shell,
        "pre_saturation_radii": used,
        "growth_exponent_proxy": slope,
        "saturation_radius_median_eccentricity": sorted(
            max(d for d in row if d is not None) for row in dist)[n // 2],
    }


# ---------------------------------------------------------------------------
# finite rule layer
# ---------------------------------------------------------------------------

def eval_rule(rule, vals):
    m = len(vals)
    s = sum(vals)
    if rule == "parity":
        return s & 1
    if rule == "majority":
        if 2 * s > m:
            return 1
        if 2 * s < m:
            return 0
        return vals[0]  # supplied tie-break: self bit (index 0)
    raise ValueError(rule)


def syntactic_support(rule, m):
    """Exact essential-slot mask by exhaustive local context enumeration."""
    mask = 0
    for i in range(m):
        essential = False
        for ctx in range(1 << m):
            vals = [(ctx >> k) & 1 for k in range(m)]
            out = eval_rule(rule, vals)
            vals2 = list(vals); vals2[i] ^= 1
            if eval_rule(rule, vals2) != out:
                essential = True
                break
        if essential:
            mask |= 1 << i
    return mask


def analytic_direct_effective_fraction(rule, m, slot):
    """Uniform-context probability that flipping slot changes the output."""
    total = 0
    eff = 0
    for ctx in range(1 << m):
        vals = [(ctx >> k) & 1 for k in range(m)]
        out = eval_rule(rule, vals)
        vals2 = list(vals); vals2[slot] ^= 1
        total += 1
        eff += int(eval_rule(rule, vals2) != out)
    return eff / total


# ---------------------------------------------------------------------------
# layered causal fabric
# ---------------------------------------------------------------------------

def build_fabric_parents(n, T, closed, layered_rng=None, layered_k=5):
    """Return parents[event] as list of event indices, event = t*n + v."""
    E = n * T
    parents = [[] for _ in range(E)]
    if layered_rng is None:
        for t in range(1, T):
            for v in range(n):
                parents[t * n + v] = [(t - 1) * n + u for u in closed[v]]
    else:
        for t in range(1, T):
            for v in range(n):
                chosen = layered_rng.sample(range(n), layered_k)
                parents[t * n + v] = [(t - 1) * n + u for u in chosen]
    return parents


def simulate(parents, n, T, rule, init_bits):
    states = [list(init_bits)]
    for t in range(1, T):
        prev = states[t - 1]
        layer = []
        for v in range(n):
            vals = [prev[u - (t - 1) * n] for u in parents[t * n + v]]
            layer.append(eval_rule(rule, vals))
        states.append(layer)
    return states


def direct_effective_stats(parents, states, n, T, rule):
    total = 0
    eff_total = 0
    eff_self = 0
    self_total = 0
    eff_other = 0
    other_total = 0
    by_m = {}
    for t in range(1, T):
        prev = states[t - 1]
        for v in range(n):
            par = parents[t * n + v]
            m = len(par)
            base_vals = [prev[u - (t - 1) * n] for u in par]
            base_out = eval_rule(rule, base_vals)
            rec = by_m.setdefault(m, {"slots": 0, "effective": 0, "self_slots": 0,
                                      "self_effective": 0, "other_slots": 0,
                                      "other_effective": 0})
            for i in range(m):
                vals2 = list(base_vals); vals2[i] ^= 1
                is_eff = eval_rule(rule, vals2) != base_out
                total += 1; eff_total += int(is_eff)
                rec["slots"] += 1; rec["effective"] += int(is_eff)
                if i == 0:
                    self_total += 1; eff_self += int(is_eff)
                    rec["self_slots"] += 1; rec["self_effective"] += int(is_eff)
                else:
                    other_total += 1; eff_other += int(is_eff)
                    rec["other_slots"] += 1; rec["other_effective"] += int(is_eff)
    return {
        "template_slots": total,
        "direct_effective_slots": eff_total,
        "direct_effective_fraction": round(eff_total / total, 6),
        "self_effective_fraction": round(eff_self / self_total, 6) if self_total else None,
        "neighbour_effective_fraction": round(eff_other / other_total, 6) if other_total else None,
        "by_closed_neighbourhood_size": by_m,
    }


def all_event_effective_masks(parents, states, n, T, rule):
    """For every event e=(v,t), flip its state and recompute all later layers.

    Returns direct masks (bits of changed later events) and direct edge lists.
    Exact all-event intervention semantics on the declared deterministic rule.
    """
    E = n * T
    eff_masks = [0] * E
    for t in range(T - 1):
        for v in range(n):
            i = t * n + v
            flipped_layer = list(states[t])
            flipped_layer[v] ^= 1
            cur = flipped_layer
            mask = 0
            for tp in range(t + 1, T):
                nxt = []
                for w in range(n):
                    par = parents[tp * n + w]
                    vals = [cur[p - (tp - 1) * n] for p in par]
                    nxt.append(eval_rule(rule, vals))
                base = states[tp]
                for w in range(n):
                    if nxt[w] != base[w]:
                        mask |= 1 << (tp * n + w)
                cur = nxt
            eff_masks[i] = mask
    return eff_masks


def direct_masks_from_parents(parents, E):
    m = [0] * E
    for j, par in enumerate(parents):
        for i in par:
            m[i] |= 1 << j
    return m


def transitive_closure_masks(direct_masks, E):
    clo = list(direct_masks)
    for i in range(E - 1, -1, -1):
        m = clo[i]
        acc = m
        rest = direct_masks[i]
        while rest:
            lsb = rest & -rest
            j = lsb.bit_length() - 1
            acc |= clo[j]
            rest ^= lsb
        clo[i] = acc
    return clo


def longest_chain_edges(direct_masks, E):
    """Longest directed path length in edges from direct masks (topological = index)."""
    depth = [0] * E
    for i in range(E):
        d = depth[i]
        m = direct_masks[i]
        while m:
            lsb = m & -m
            j = lsb.bit_length() - 1
            if d + 1 > depth[j]:
                depth[j] = d + 1
            m ^= lsb
    return max(depth) if depth else 0


def max_matching_size(adj_lists, n_left, n_right):
    """Hopcroft-Karp maximum bipartite matching."""
    INF = 10 ** 9
    pair_u = [-1] * n_left
    pair_v = [-1] * n_right
    dist = [0] * n_left

    def bfs():
        dq = deque()
        found = False
        for u in range(n_left):
            if pair_u[u] == -1:
                dist[u] = 0
                dq.append(u)
            else:
                dist[u] = INF
        while dq:
            u = dq.popleft()
            for v in adj_lists[u]:
                pu = pair_v[v]
                if pu == -1:
                    found = True
                elif dist[pu] == INF:
                    dist[pu] = dist[u] + 1
                    dq.append(pu)
        return found

    def dfs(u):
        for v in adj_lists[u]:
            pu = pair_v[v]
            if pu == -1 or (dist[pu] == dist[u] + 1 and dfs(pu)):
                pair_u[u] = v
                pair_v[v] = u
                return True
        dist[u] = INF
        return False

    matching = 0
    while bfs():
        for u in range(n_left):
            if pair_u[u] == -1 and dfs(u):
                matching += 1
    return matching


def poset_width_from_closure(closure_masks, E):
    adj = [bits(m) for m in closure_masks]
    matching = max_matching_size(adj, E, E)
    return E - matching


def effective_analysis(parents, states, n, T, rule):
    E = n * T
    eff_masks = all_event_effective_masks(parents, states, n, T, rule)
    eff_closure = transitive_closure_masks(eff_masks, E)
    syn_direct = direct_masks_from_parents(parents, E)
    syn_closure = transitive_closure_masks(syn_direct, E)
    syn_pairs = sum(m.bit_count() for m in syn_closure)
    eff_pairs = sum(m.bit_count() for m in eff_masks)
    eff_closure_pairs = sum(m.bit_count() for m in eff_closure)
    # transitivity violations among direct effective triples a->b->c, a->c missing
    pred_lists = [[] for _ in range(E)]
    succ_lists = [bits(m) for m in eff_masks]
    for a, m in enumerate(eff_masks):
        for b in succ_lists[a]:
            pred_lists[b].append(a)
    violations = 0
    eligible = 0
    for b in range(E):
        sb = eff_masks[b]
        if not sb:
            continue
        for a in pred_lists[b]:
            eligible += sb.bit_count()
            violations += (sb & ~eff_masks[a]).bit_count()
    # exact cross-check: direct effective Δt=1 count equals direct local slots
    local_time1 = 0
    for i, m in enumerate(eff_masks):
        t_i = i // n
        tgt = m & (((1 << n) - 1) << ((t_i + 1) * n)) if t_i + 1 < T else 0
        local_time1 += tgt.bit_count()
    return {
        "event_count": E,
        "template_edges": sum(len(p) for p in parents),
        "syntactic_reachable_pairs": syn_pairs,
        "effective_pairs": eff_pairs,
        "effective_coverage_of_syntactic": round(eff_pairs / syn_pairs, 6) if syn_pairs else None,
        "effective_closure_pairs": eff_closure_pairs,
        "transitivity_eligible_triples": eligible,
        "transitivity_violations": violations,
        "transitivity_violation_fraction": round(violations / eligible, 6) if eligible else None,
        "syntactic_longest_chain_edges": longest_chain_edges(syn_direct, E),
        "effective_longest_chain_edges": longest_chain_edges(eff_masks, E),
        "effective_closure_longest_chain_edges": longest_chain_edges(eff_closure, E),
        "syntactic_poset_width": poset_width_from_closure(syn_closure, E),
        "effective_closure_poset_width": poset_width_from_closure(eff_closure, E),
        "direct_effective_time1_pairs": local_time1,
    }


# ---------------------------------------------------------------------------
# defect / object counts (supplied uniform background reference)
# ---------------------------------------------------------------------------

def defect_counts(parents, n, T, rule, seed_vertex=0):
    init = [0] * n
    init[seed_vertex] = 1
    states = simulate(parents, n, T, rule, init)
    E = n * T
    defect_nodes = []
    for t in range(T):
        for v in range(n):
            if states[t][v] != 0:
                defect_nodes.append(t * n + v)
    dset = set(defect_nodes)
    # undirected components on defect events, edges = causal template parent-child
    d_parent = {e: [] for e in defect_nodes}
    for j in defect_nodes:
        for i in parents[j]:
            if i in dset:
                d_parent[i].append(j)
                d_parent[j].append(i)
    seen = set()
    comps = []
    for e in defect_nodes:
        if e in seen:
            continue
        dq = deque([e]); seen.add(e); comp = []
        while dq:
            u = dq.popleft(); comp.append(u)
            for w in d_parent[u]:
                if w not in seen:
                    seen.add(w); dq.append(w)
        comps.append(comp)
    ranks_spanned = [sorted({e // n for e in c}) for c in comps]
    zero_states = simulate(parents, n, T, rule, [0] * n)
    zero_defects = sum(sum(layer) for layer in zero_states)
    return {
        "rule": rule,
        "background_reference": "all-zero state (supplied reference)",
        "seed": {"vertex": seed_vertex, "time": 0},
        "defect_events": len(defect_nodes),
        "defect_fraction_of_events": round(len(defect_nodes) / E, 6),
        "defect_components": len(comps),
        "largest_defect_component": max((len(c) for c in comps), default=0),
        "components_spanning_ge2_ranks": sum(1 for rs in ranks_spanned if len(rs) >= 2),
        "component_rank_spans": [rs for rs in sorted(ranks_spanned, key=len, reverse=True)[:5]],
        "final_layer_defects": sum(states[T - 1]),
        "persists_to_final_layer": bool(sum(states[T - 1]) > 0),
        "zero_initial_control_defect_events": zero_defects,
    }


# ---------------------------------------------------------------------------
# anonymous-fabric observer / reconstruction
# ---------------------------------------------------------------------------

def observer_reconstruct(parents, n, T, seed):
    """Observer sees only shuffled parent lists of an unlabelled graded fabric.

    Returns recovered ranks, overlap graphs H_t on each rank (edges between
    events at rank t sharing >= 2 parents at rank t-1), stationarity signature,
    and a fixed-rule topology-class prediction.  No spatial labels are used.
    """
    E = n * T
    rng = random.Random(seed)
    order = list(range(E))
    rng.shuffle(order)
    # internal event i -> public id order[i]? use public id = position
    pub_of = [0] * E
    for pos, i in enumerate(order):
        pub_of[i] = pos
    pub_parents = [[] for _ in range(E)]
    for i in range(E):
        pub_parents[pub_of[i]] = sorted(pub_of[p] for p in parents[i])

    # ranks from anonymous parent lists
    rank = [-1] * E
    # DAG topological by construction; compute via repeated relaxation
    changed = True
    while changed:
        changed = False
        for i in range(E):
            if not pub_parents[i]:
                r = 0
            else:
                rs = [rank[p] for p in pub_parents[i]]
                if any(r is None or r < 0 for r in rs):
                    continue
                r = 1 + max(rs)
            if rank[i] != r:
                rank[i] = r; changed = True
    layers = {}
    for i, r in enumerate(rank):
        layers.setdefault(r, []).append(i)
    rank_values = sorted(layers)
    graded = all(len(layers[r]) == n for r in rank_values) and rank_values == list(range(T))
    max_fanin = max(len(p) for p in pub_parents)

    signatures = []
    overlap_edges_by_rank = {}
    for r in rank_values:
        if r == 0:
            continue
        evs = layers[r]
        hears = {e: set(pub_parents[e]) for e in evs}
        edges = set()
        for ai in range(len(evs)):
            a = evs[ai]
            for bi in range(ai + 1, len(evs)):
                b = evs[bi]
                if len(hears[a] & hears[b]) >= 2:
                    edges.add((min(a, b), max(a, b)))
        deg = {e: 0 for e in evs}
        for a, b in edges:
            deg[a] += 1; deg[b] += 1
        sig = tuple(sorted(deg.values(), reverse=True))
        signatures.append((r, len(evs), len(edges), sig))
        overlap_edges_by_rank[r] = (evs, edges, deg)
    stationarity_keys = [(ne, sig) for (_r, _s, ne, sig) in signatures]
    stationary = len(set(stationarity_keys)) <= 1 if stationarity_keys else False

    # fixed-rule classifier (declared in README; not blinded)
    if max_fanin > MAX_FANIN_BOUND:
        predicted = "out_of_budget"
    elif not stationary:
        predicted = "nonstationary"
    else:
        r_check = signatures[0][0]
        evs, edges, deg = overlap_edges_by_rank[r_check]
        # connectedness of overlap graph
        ad = {e: set() for e in evs}
        for a, b in edges:
            ad[a].add(b); ad[b].add(a)
        seen = set()
        dq = deque([evs[0]]); seen.add(evs[0])
        while dq:
            u = dq.popleft()
            for w in ad[u]:
                if w not in seen:
                    seen.add(w); dq.append(w)
        connected = len(seen) == len(evs)
        dvals = [deg[e] for e in evs]
        if connected and max(dvals) <= 2:
            predicted = "1d_ordered"
        elif connected and len(edges) == len(evs) - 1 and max(dvals) <= 3:
            predicted = "tree"
        elif connected and min(dvals) == max(dvals) == 8:
            predicted = "2d_grid"
        else:
            predicted = "low_diameter"

    return {
        "graded_rank_reconstruction": graded,
        "recovered_rank_count": len(rank_values),
        "recovered_rank_sizes": [len(layers[r]) for r in rank_values],
        "recovered_max_fanin": max_fanin,
        "overlap_signatures": [
            {"rank": r, "layer_size": s, "overlap_edges": ne,
             "sorted_degrees": list(sig)} for (r, s, ne, sig) in signatures
        ],
        "stationary_overlap_signature": stationary,
        "predicted_class": predicted,
        "public_to_internal": None,  # filled only for evaluator, not part of observer view
        "_evaluator_only": {"pub_of": pub_of, "layers": layers,
                           "overlap_edges_by_rank": overlap_edges_by_rank},
    }


def evaluator_edge_recovery(obs, true_adj):
    """Evaluator scores overlap graph edges at rank 1 against the true graph."""
    n = len(true_adj)
    info = obs["_evaluator_only"]
    pub_of = info["pub_of"]
    layers = info["layers"]
    # rank 1 events: internal event n+v (t=1)
    evs = layers.get(1, [])
    if len(evs) != n:
        return {"edge_precision": None, "edge_recall": None, "edge_f1": None,
                "note": "rank 1 layer not aligned with true graph size"}
    # map public event id -> true vertex: internal i = n+v  => v = i - n
    # pub_of[i] = public id; inverse:
    inv = {pub: i for i, pub in enumerate(pub_of)}
    pub_to_vertex = {}
    for e in evs:
        internal = inv[e]
        pub_to_vertex[e] = internal - n
    _evs, edges, _deg = info["overlap_edges_by_rank"][1]
    pred = set()
    for a, b in edges:
        va, vb = pub_to_vertex[a], pub_to_vertex[b]
        pred.add((min(va, vb), max(va, vb)))
    truth = set()
    for u in range(n):
        for v in true_adj[u]:
            if u < v:
                truth.add((u, v))
    inter = len(pred & truth)
    precision = inter / len(pred) if pred else 0.0
    recall = inter / len(truth) if truth else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {
        "edge_precision": round(precision, 6),
        "edge_recall": round(recall, 6),
        "edge_f1": round(f1, 6),
        "predicted_overlap_edges": len(pred),
        "true_edges": len(truth),
        "true_positives": inter,
    }


# ---------------------------------------------------------------------------
# family construction and per-family analysis
# ---------------------------------------------------------------------------

def famspec_main():
    return [
        ("path_36", "graph", lambda: path_graph(36), "1d_ordered"),
        ("cycle_36", "graph", lambda: cycle_graph(36), "1d_ordered"),
        ("grid_6x6_torus", "graph", lambda: torus_grid(6), "2d_grid"),
        ("tree_36", "graph", lambda: complete_binary_tree(36), "tree"),
        ("random_4reg_36_r0", "graph", lambda: random_4regular(36, 31001), "low_diameter"),
        ("random_4reg_36_r1", "graph", lambda: random_4regular(36, 31002), "low_diameter"),
        ("rewired_grid_36_r0", "graph", lambda: rewired_grid(6, 32001), "low_diameter"),
        ("rewired_grid_36_r1", "graph", lambda: rewired_grid(6, 32002), "low_diameter"),
        ("random_layered_36_r0", "layered", 33001, "nonstationary"),
        ("random_layered_36_r1", "layered", 33002, "nonstationary"),
    ]


def famspec_small():
    return [
        ("path_16", "graph", lambda: path_graph(16), "1d_ordered"),
        ("cycle_16", "graph", lambda: cycle_graph(16), "1d_ordered"),
        ("grid_4x4_torus", "graph", lambda: torus_grid(4), "2d_grid"),
        ("tree_16", "graph", lambda: complete_binary_tree(16), "tree"),
        ("random_4reg_16_r0", "graph", lambda: random_4regular(16, 31101), "low_diameter"),
        ("rewired_grid_16_r0", "graph", lambda: rewired_grid(4, 32101), "low_diameter"),
        ("star_16", "graph", lambda: star_graph(16), "out_of_budget"),
        ("complete_16", "graph", lambda: complete_graph(16), "out_of_budget"),
    ]


def derive_seed(name, rule):
    h = hashlib.sha256((name + "|" + rule).encode()).hexdigest()[:8]
    return int(h, 16)


def analyse_family(name, kind, spec, target, n, T, full=True):
    if kind == "graph":
        adj = spec()
        dist = all_pairs_dist(adj)
        closed = [[v] + sorted(set(adj[v]) - {v}) for v in range(n)]
        parents = build_fabric_parents(n, T, closed)
        gstats = graph_core_stats(adj, dist)
        gstats["growth"] = growth_proxies(adj, dist)
        gstats["doubling"] = doubling_proxy(adj, dist)
        if full:
            gstats["balanced_separator"] = balanced_separator_bounds(adj)
        else:
            gstats["balanced_separator"] = balanced_separator_exact(adj)
        gstats["cheeger_ball_proxy"] = cheeger_ball_proxy(adj, dist)
        gstats["closed_neighbourhood_sizes"] = sorted({len(c) for c in closed})
        graph_block = gstats
    else:
        layered_rng = random.Random(spec)
        parents = build_fabric_parents(n, T, None, layered_rng=layered_rng,
                                       layered_k=MAX_FANIN_BOUND)
        adj = None
        dist = None
        closed = None
        graph_block = {
            "note": "no stationary spatial skeleton is supplied; parents are iid random 5-subsets of the previous rank",
        }
    E = n * T
    rules_block = {}
    for rule in RULES:
        # syntactic support per closed-neighbourhood size present
        ms = sorted({len(p) for p in parents if p})
        syn_support = {str(m): {
            "support_mask": syntactic_support(rule, m),
            "essential_slots": [i for i in range(m) if (syntactic_support(rule, m) >> i) & 1],
            "analytic_uniform_direct_fraction_self": round(analytic_direct_effective_fraction(rule, m, 0), 6),
            "analytic_uniform_direct_fraction_other": round(analytic_direct_effective_fraction(rule, m, 1), 6) if m > 1 else None,
        } for m in ms}
        seed = derive_seed(name, rule)
        rng = random.Random(seed)
        init_bits = [rng.randint(0, 1) for _ in range(n)]
        states = simulate(parents, n, T, rule, init_bits)
        direct = direct_effective_stats(parents, states, n, T, rule)
        dyn = effective_analysis(parents, states, n, T, rule)
        # cross-check: direct local effective slots == Δt=1 perturbation pairs
        cross = {
            "direct_local_effective_slots": direct["direct_effective_slots"],
            "perturbation_time1_pairs": dyn["direct_effective_time1_pairs"],
            "exact_match": direct["direct_effective_slots"] == dyn["direct_effective_time1_pairs"],
        }
        rules_block[rule] = {
            "seed": seed,
            "initial_bits": "".join(map(str, init_bits)),
            "syntactic_support_by_fanin": syn_support,
            "direct_effective": direct,
            "effective_analysis": dyn,
            "cross_check_direct_vs_time1": cross,
            "defects": defect_counts(parents, n, T, rule),
        }
    # observer / reconstruction (topology only)
    obs = observer_reconstruct(parents, n, T, derive_seed(name, "observer"))
    eval_block = {"predicted_class": obs["predicted_class"],
                  "target_class": target,
                  "correct": obs["predicted_class"] == target,
                  "graded_rank_reconstruction": obs["graded_rank_reconstruction"],
                  "recovered_max_fanin": obs["recovered_max_fanin"],
                  "stationary_overlap_signature": obs["stationary_overlap_signature"]}
    if adj is not None:
        ev = evaluator_edge_recovery(obs, adj)
        eval_block["edge_recovery"] = ev
    else:
        eval_block["edge_recovery"] = {"edge_precision": None, "edge_recall": None,
                                       "edge_f1": None,
                                       "note": "no stationary spatial graph to score"}
    obs_public = {k: v for k, v in obs.items() if not k.startswith("_")}
    return {
        "name": name,
        "kind": kind,
        "n": n,
        "T": T,
        "target_class": target,
        "graph": graph_block,
        "rules": rules_block,
        "observer": obs_public,
        "evaluation": eval_block,
    }


# ---------------------------------------------------------------------------
# exact controls and forcing tests
# ---------------------------------------------------------------------------

def c4_torus_q4_identity():
    """Explicit isomorphism certificate: C4 x C4 torus is exactly Q4."""
    grid = torus_grid(4)
    def gray(k):
        return k ^ (k >> 1)
    mapping = {}
    for i in range(4):
        for j in range(4):
            mapping[i * 4 + j] = gray(i) | (gray(j) << 2)
    q4 = [[] for _ in range(16)]
    for x in range(16):
        for b in range(4):
            q4[x].append(x ^ (1 << b))
    q4 = [sorted(s) for s in q4]
    edges_ok = True
    for v in range(16):
        mapped_nbrs = sorted(mapping[u] for u in grid[v])
        if mapped_nbrs != q4[mapping[v]]:
            edges_ok = False
    return {
        "statement": "C4 x C4 torus (4x4 toroidal grid) is exactly the 4-cube Q4",
        "mapping_vertex_to_4bit": {str(k): format(v, "04b") for k, v in mapping.items()},
        "edges_preserved": edges_ok,
        "bijection": len(set(mapping.values())) == 16,
    }


def centralized_control(n):
    return {
        "description": "single output event with unbounded fan-in computes parity of all n inputs",
        "violates_local_budget": True,
        "fan_in": n,
        "events": 2,
        "causal_depth_edges": 1,
        "poset_width": 1,
        "doubling_dim_proxy": 0,
        "note": "outside the matched budget (fan-in > 5); its existence is why bounded local resources are load-bearing",
    }


def forcing_tests(main_results):
    rows = []
    for r in main_results:
        if r["kind"] != "graph":
            rows.append({"family": r["name"], "kind": r["kind"],
                         "note": "no supplied graph metric; doubling/growth not defined"})
            continue
        g = r["graph"]
        n = g["n"]
        M = g["unit_ball_density_M"]
        t = g["radius"]
        lam_hi = g["doubling"]["lambda_upper"]
        lam_lo = g["doubling"]["lambda_lower"]
        rhs = M * (lam_hi ** math.ceil(math.log2(t))) if t >= 1 else M
        rows.append({
            "family": r["name"],
            "n": n,
            "max_degree": g["max_degree"],
            "unit_ball_density_M": M,
            "radius_gather_depth_t": t,
            "diameter": g["diameter"],
            "cone_bound_log_k_n": math.ceil(math.log(max(n * (M - 1) + 1, 1), M) - 1) if M > 1 else None,
            "doubling_lambda_lower": lam_lo,
            "doubling_lambda_upper": lam_hi,
            "depth_volume_rhs_M_lambda_ceillog2t": round(rhs, 6),
            "depth_volume_holds": bool(n <= rhs + 1e-9),
            "doubling_dim_upper": g["doubling"]["doubling_dim_upper"],
        })
    return rows


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    small_results = []
    for name, kind, spec, target in famspec_small():
        n = 16
        small_results.append(analyse_family(name, kind, spec, target, n, T_LAYERS, full=False))

    main_results = []
    for name, kind, spec, target in famspec_main():
        n = 36
        main_results.append(analyse_family(name, kind, spec, target, n, T_LAYERS, full=True))

    checks = {}
    checks["c4_torus_equals_q4"] = c4_torus_q4_identity()
    # in-budget check
    in_budget_main = []
    for r in main_results:
        if r["kind"] == "graph":
            in_budget_main.append(r["graph"]["max_degree"] <= MAX_DEGREE_BOUND)
        else:
            in_budget_main.append(r["observer"]["recovered_max_fanin"] <= MAX_FANIN_BOUND)
    checks["main_families_within_matched_degree_fanin_budget"] = {
        "all": all(in_budget_main), "per_family": in_budget_main,
        "max_degree_bound": MAX_DEGREE_BOUND, "max_fanin_bound": MAX_FANIN_BOUND,
    }
    checks["small_controls_in_budget"] = {
        "in_budget": [r["name"] for r in small_results if r["target_class"] != "out_of_budget"],
        "out_of_budget": [r["name"] for r in small_results if r["target_class"] == "out_of_budget"],
    }
    # exact cross-checks and unit invariants
    all_cross = []
    all_zero_controls = []
    syn_direct_parity = []
    for r in small_results + main_results:
        for rule in RULES:
            rb = r["rules"][rule]
            all_cross.append((r["name"], rule, rb["cross_check_direct_vs_time1"]["exact_match"]))
            all_zero_controls.append((r["name"], rule,
                                      rb["defects"]["zero_initial_control_defect_events"]))
            if rule == "parity":
                syn_direct_parity.append((r["name"],
                                          rb["direct_effective"]["direct_effective_fraction"] == 1.0))
    checks["direct_local_equals_time1_perturbation_all"] = {
        "all": all(x[2] for x in all_cross),
        "failures": [x for x in all_cross if not x[2]],
    }
    checks["zero_background_control_defects_zero_all"] = {
        "all": all(x[2] == 0 for x in all_zero_controls),
        "failures": [x for x in all_zero_controls if x[2] != 0],
    }
    checks["parity_direct_effective_fraction_is_one"] = {
        "all": all(x[1] for x in syn_direct_parity),
        "failures": [x for x in syn_direct_parity if not x[1]],
    }
    # exact small controls: separator values
    sep_small = {}
    for r in small_results:
        if r["kind"] == "graph":
            sep_small[r["name"]] = r["graph"]["balanced_separator"]
    checks["small_exact_balanced_separators"] = sep_small
    # exact small doubling bounds sanity
    checks["small_doubling_bounds"] = {
        r["name"]: {"lambda_lower": r["graph"]["doubling"]["lambda_lower"],
                    "lambda_upper": r["graph"]["doubling"]["lambda_upper"],
                    "all_scales_exact": all(s["exact"] for s in r["graph"]["doubling"]["by_scale"])}
        for r in small_results if r["kind"] == "graph"
    }
    # reconstruction accuracy on main in-budget families
    main_eval = [r["evaluation"] for r in main_results]
    acc_main = sum(1 for e in main_eval if e["correct"]) / len(main_eval)
    f1s = [e["edge_recovery"]["edge_f1"] for e in main_eval
           if e["edge_recovery"]["edge_f1"] is not None]
    checks["reconstruction_main"] = {
        "topology_class_accuracy": round(acc_main, 6),
        "n_main_families": len(main_eval),
        "per_family": {r["name"]: {"predicted": r["evaluation"]["predicted_class"],
                                   "target": r["evaluation"]["target_class"],
                                   "correct": r["evaluation"]["correct"],
                                   "edge_f1": r["evaluation"]["edge_recovery"]["edge_f1"]}
                       for r in main_results},
        "edge_f1_families": {r["name"]: r["evaluation"]["edge_recovery"]["edge_f1"]
                             for r in main_results},
        "mean_edge_f1_over_graph_families": round(sum(f1s) / len(f1s), 6) if f1s else None,
    }
    small_eval = {r["name"]: {"predicted": r["evaluation"]["predicted_class"],
                              "target": r["evaluation"]["target_class"],
                              "correct": r["evaluation"]["correct"],
                              "edge_f1": r["evaluation"]["edge_recovery"]["edge_f1"]}
                  for r in small_results}
    checks["reconstruction_small_controls"] = small_eval
    checks["rank_reconstruction_all"] = {
        "all": all(r["evaluation"]["graded_rank_reconstruction"]
                   for r in small_results + main_results),
        "failures": [r["name"] for r in small_results + main_results
                     if not r["evaluation"]["graded_rank_reconstruction"]],
    }
    # forcing / non-forcing summary
    force_rows = forcing_tests(main_results)
    checks["depth_volume_doubling_inequalities"] = {
        "all_hold": all(row.get("depth_volume_holds", True) for row in force_rows),
        "rows": force_rows,
    }

    results = {
        "experiment": "R3_geometry_matched_budget",
        "wave": "wave3",
        "scope": "exact finite comparison of grids, low-diameter/random/rewired graphs, trees and paths under one matched local budget; supplied metrics are never claimed as fabric-forced",
        "orientation": {
            "conceptual_question": "Under matched local alphabet/fan-in/degree/rule/time budget, which geometric invariants (dimension, separators, doubling, growth) are forced by computation and which are supplied by the chosen spatial skeleton?",
            "alternatives": [
                "geometry is forced by local bounded-resource computation",
                "geometry is supplied by the skeleton; only order/topology-specific tradeoffs follow",
                "low diameter is not dimension; bounded degree + low diameter is compatible with unbounded doubling/growth",
                "rewiring preserves degree sequence but destroys grid geometry; a random layered fabric has matched fan-in but no stationary skeleton",
            ],
            "advance_boundary_failure": "Advance: exact matched-budget comparison of causal invariants and geometry proxies with an explicit anonymous reconstruction and exact small controls. Boundary: causal depth, width, syntactic/effective dependence and defect counts are compared exactly; geometry proxies distinguish supplied skeletons but do not derive a metric. Failure: would be treating a supplied graph metric or low diameter as forced physical geometry.",
            "avoiding_proxy_progress": "No single scalar is used as a progress measure; the report compares multiple independent invariants and includes negative/boundary controls (star, complete, 4x4 torus=Q4, random layered, centralized collapse).",
            "unresolved": "No infinite/asymptotic limit; no intrinsic geometry from behavior alone; no claim that reconstructed overlap graphs identify the true interaction graph in general (4-cycle common-neighbour ambiguity is measured).",
        },
        "declared_budget": {
            "alphabet_bits": ALPHABET_BITS,
            "max_degree_bound": MAX_DEGREE_BOUND,
            "max_closed_neighbourhood_fanin_bound": MAX_FANIN_BOUND,
            "temporal_extent_T": T_LAYERS,
            "rules": list(RULES),
            "rule_class": "finite binary local rule on <=5 inputs: parity, or majority with supplied self tie-break",
            "tie_break": "majority ties resolved by self bit (index 0 of closed neighbourhood)",
            "causal_template": "closed-neighbourhood synchronous layered DAG; (u,t-1)->(v,t) iff u in N[v]",
            "matched_budget_statement": "all main graph families have max degree <=4 (so fan-in <=5) and alphabet 1 bit; tree/path use fewer slots but stay inside the same upper bound; random layered uses exactly 5 parents",
            "note_on_exact_matching": "main graph families are matched on an upper bound, not on exact degree; small control grid_4x4_torus, random_4reg_16 and rewired_grid_16 are all exactly 4-regular on the same 16 vertices",
        },
        "definitions": {
            "syntactic_reach": "transitive closure of causal-template parent edges",
            "direct_effective_slot": "flip one parent's realized bit in a realized event context and evaluate the local rule; changes output",
            "effective_influence_pair": "flip one event's realized state and recompute all later layers; pair (e,f) if f changes",
            "effective_closure": "transitive closure of the effective-influence relation; width by Dilworth (E - max bipartite matching)",
            "transitivity_violation": "triple a->b, b->c direct effective with a->c not direct effective; fraction over all eligible triples",
            "doubling_proxy": "cover number of each graph radius-R ball by graph radius-R/2 balls, R=1..diameter; exact for n<=16, lower/upper bounds for n=36",
            "growth_exponent_proxy": "log-log least-squares slope of mean ball size vs radius over pre-saturation radii with 1.5 <= mean ball <= n/2; finite, not an asymptotic dimension",
            "balanced_separator": "minimum vertex deletion leaving every connected component of size <= floor(n/2); exact for n=16 by exhaustive enumeration, bounds for n=36",
            "defect": "event state 1 under supplied all-zero background with a single seeded 1 at vertex 0, time 0; supplied reference, not an intrinsic object ontology",
            "overlap_graph_reconstruction": "on each anonymous rank layer, link two events whose parent sets (previous rank) intersect in >=2 events",
            "stationarity_signature": "all rank layers have equal overlap edge count and equal sorted degree sequence",
            "reconstruction_classifier": "fixed rules: max fan-in >5 -> out_of_budget; nonstationary signatures -> nonstationary; connected overlap max degree <=2 -> 1d_ordered; connected overlap tree with max degree <=3 -> tree; connected 8-regular overlap -> 2d_grid; else low_diameter",
            "reconstruction_not_blinded": "classifier rules were fixed in code before running, but the same worker wrote construction and classifier; accuracy is descriptive, not a blinded generalization claim",
        },
        "exact_small_controls": small_results,
        "main_families": main_results,
        "centralized_collapse_control": centralized_control(36),
        "checks": checks,
    }

    # strip evaluator-only data before serialization
    def strip_eval(obj):
        if isinstance(obj, dict):
            return {k: strip_eval(v) for k, v in obj.items() if k != "_evaluator_only"}
        if isinstance(obj, list):
            return [strip_eval(v) for v in obj]
        return obj

    results = strip_eval(results)
    text = json.dumps(results, indent=1, sort_keys=True)
    if out_path is None:
        out_path = "results.json"
    with open(out_path, "w") as fh:
        fh.write(text + "\n")
    print("wrote", out_path, "bytes", len(text))
    # quick headline summary to stdout
    print("main topology-class accuracy:", checks["reconstruction_main"]["topology_class_accuracy"])
    print("main edge F1 by family:", checks["reconstruction_main"]["edge_f1_families"])
    print("all cross checks:", checks["direct_local_equals_time1_perturbation_all"]["all"])
    print("all zero controls:", checks["zero_background_control_defects_zero_all"]["all"])
    print("depth-volume all hold:", checks["depth_volume_doubling_inequalities"]["all_hold"])


if __name__ == "__main__":
    main()
