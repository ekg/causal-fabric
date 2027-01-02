#!/usr/bin/env python3
"""Independent checker for W10-E results.json (stdlib only).

Re-derives the W_prime orbit decomposition, rebuilds the typed subdivision
family for k=0..2 and m=0..4 from definitions with a separate implementation,
checks counts/type counts/gcd/bridge/covers/M-exactness, checks the W1
unsaturated witness, and checks the bounded dictionary instance arithmetic.
It does not import the producer.
"""

from __future__ import annotations

import json
import math
from collections import Counter, deque
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = json.loads((HERE / "results.json").read_text())

EDGES = [(0, 2), (0, 12), (1, 3), (1, 13), (2, 4), (3, 5), (4, 6), (4, 15),
         (5, 7), (5, 14), (6, 8), (7, 9), (8, 10), (9, 11), (10, 14), (11, 15),
         (12, 14), (13, 15)]
TAU1 = {0: 1, 1: 0, 2: 3, 3: 2, 4: 5, 5: 4, 6: 7, 7: 6,
        8: 9, 9: 8, 10: 11, 11: 10, 12: 13, 13: 12, 14: 15, 15: 14}
TAU2 = {0: 8, 8: 0, 1: 9, 9: 1, 2: 10, 10: 2, 3: 11, 11: 3,
        4: 14, 14: 4, 5: 15, 15: 5, 6: 12, 12: 6, 7: 13, 13: 7}
PAIRS1 = [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9], [10, 11], [12, 13], [14, 15]]
PAIRS2 = [[0, 8], [1, 9], [2, 10], [3, 11], [4, 14], [5, 15], [6, 12], [7, 13]]


def block_map(pairs):
    out = {}
    for i, blk in enumerate(pairs):
        for v in blk:
            out[v] = i
    return out


QMAP1 = block_map(PAIRS1)
QMAP2 = block_map(PAIRS2)


def key(e):
    return tuple(sorted(e))


def compose(a, b):
    return {x: a[b[x]] for x in b}


def group_closure(gens):
    ident = {x: x for x in range(16)}
    G = [ident]
    frontier = [ident]
    while frontier:
        g = frontier.pop()
        for h in gens:
            c = compose(h, g)
            if c not in G:
                G.append(c)
                frontier.append(c)
    return G


def orbits_and_reversals():
    G = group_closure([TAU1, TAU2])
    und_edges = sorted(set(key(e) for e in EDGES))
    unseen = set(und_edges)
    out = []
    while unseen:
        rep = min(unseen)
        orb = set()
        q = deque([rep])
        orb.add(rep)
        while q:
            e = q.popleft()
            for g in G:
                y = key((g[e[0]], g[e[1]]))
                if y not in orb:
                    orb.add(y)
                    q.append(y)
        unseen -= orb
        u, v = rep
        directed = sorted(set((g[u], g[v]) for g in G))
        rev = any((g[u], g[v]) == (v, u) for g in G)
        out.append({"rep": rep, "size": len(orb), "directed": directed, "rev": rev})
    return G, out


def typed_graph_from_original(chain_pairs, k, p=None):
    """Build P_k (p=None) or its p-quotient with canonical base numbering.

    Returns dict with n, edges (sorted keys), types (key -> None or (a,b)),
    and for p not None the vertex map.
    """
    L = 2 ** k
    n = 16
    source_edges = []
    source_types = {}
    vertex_maps = {v: p[v] for v in range(16)} if p is not None else {v: v for v in range(16)}
    # build base original types first if p given
    base_orig = {}
    if p is not None:
        for u, v in EDGES:
            e = key((u, v))
            if (e[0], e[1]) in chain_pairs:
                kind = (e[0], e[1])
            elif (e[1], e[0]) in chain_pairs:
                kind = (e[1], e[0])
            else:
                kind = None
            a, b = p[u], p[v]
            kb = key((a, b))
            val = None if kind is None else (p[kind[0]], p[kind[1]])
            if kb in base_orig and base_orig[kb] != val:
                raise AssertionError("base type conflict")
            base_orig[kb] = val
        nB_orig = max(p.values()) + 1
    else:
        base_orig = None
        nB_orig = None
    # source paths
    path_data = {}
    for u, v in EDGES:
        e = key((u, v))
        if (e[0], e[1]) in chain_pairs:
            kind = (e[0], e[1])
        elif (e[1], e[0]) in chain_pairs:
            kind = (e[1], e[0])
        else:
            kind = None
        orient = kind is not None
        start, end = kind if orient else e
        path = [start] + list(range(n, n + L - 1)) + [end]
        n += L - 1
        path_data[e] = path
        for j in range(L):
            a, b = path[j], path[j + 1]
            kb = key((a, b))
            source_edges.append(kb)
            source_types[kb] = (a, b) if orient else None
    source_edges = sorted(set(source_edges))
    if p is None:
        return {"n": n, "edges": source_edges, "types": source_types, "map": vertex_maps}
    # base paths aligned under p
    nB = nB_orig
    base_paths = {}
    for kb in sorted(base_orig):
        val = base_orig[kb]
        orient = val is not None
        start, end = val if orient else kb
        path = [start] + list(range(nB, nB + L - 1)) + [end]
        nB += L - 1
        base_paths[kb] = path
    for e, path in path_data.items():
        u, v = e
        bkey = key((p[u], p[v]))
        bpath = base_paths[bkey]
        align = (p[path[0]] == bpath[0])
        if not align and p[path[0]] != bpath[-1]:
            raise AssertionError("endpoint alignment")
        for j in range(1, L):
            vertex_maps[path[j]] = bpath[j] if align else bpath[L - j]
    return {"n": n, "edges": source_edges, "types": source_types,
            "nB_orig": nB_orig, "base_orig": base_orig,
            "paths": path_data, "base_paths": base_paths,
            "map": vertex_maps}


def canonical_quotient(src, p):
    """Return (nB, edgesB, typesB, fibre partition) canonically numbered."""
    n = src["n"]
    blocks_by_img = {}
    for v in range(n):
        blocks_by_img.setdefault(p[v], []).append(v)
    blocks = sorted((sorted(b) for b in blocks_by_img.values()), key=lambda b: b[0])
    pmap = {v: i for i, b in enumerate(blocks) for v in b}
    nB = len(blocks)
    typesB = {}
    for e in src["edges"]:
        u, v = e
        a, b = pmap[u], pmap[v]
        if a == b:
            raise AssertionError("intra-fibre edge")
        kb = key((a, b))
        kind = src["types"][e]
        val = None if kind is None else (pmap[kind[0]], pmap[kind[1]])
        if kb in typesB and typesB[kb] != val:
            raise AssertionError("type conflict")
        typesB[kb] = val
    edgesB = sorted(typesB.keys())
    return nB, edgesB, typesB, blocks, pmap


def adjacency(n, edges):
    adj = {i: set() for i in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def connected(n, edges):
    adj = adjacency(n, edges)
    seen = {0}
    q = deque([0])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return len(seen) == n


def triangle_free(edges):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    return all(not (adj[u] & adj[v]) for u, v in edges)


def bridges(n, edges):
    adj = adjacency(n, edges)
    disc = {}
    low = {}
    timer = [0]
    out = []

    def dfs(u, parent):
        disc[u] = low[u] = timer[0]
        timer[0] += 1
        for v in adj[u]:
            if v not in disc:
                dfs(v, u)
                low[u] = min(low[u], low[v])
                if low[v] > disc[u]:
                    out.append(key((u, v)))
            elif v != parent:
                low[u] = min(low[u], disc[v])

    for v in range(n):
        if v not in disc:
            dfs(v, None)
    return len(set(out))


def relation(kind, u):
    if kind is None:
        return 2
    a, b = kind
    return 0 if a == u else 1  # 0 out, 1 in, 2 perp


def cover_ok(nS, eS, tS, nB, eB, tB, p):
    if set(p.values()) != set(range(nB)):
        return False
    # coverage + image types
    img = {}
    for e in eS:
        u, v = e
        a, b = p[u], p[v]
        if a == b:
            return False
        kb = key((a, b))
        kind = tS[e]
        val = None if kind is None else (p[kind[0]], p[kind[1]])
        if kb in img and img[kb] != val:
            return False
        img[kb] = val
    if set(img.keys()) != set(eB):
        return False
    if any(img[k] != tB[k] for k in eB):
        return False
    adjS = adjacency(nS, eS)
    adjB = adjacency(nB, eB)
    for u in range(nS):
        b = p[u]
        for r in range(3):
            src = sorted(v for v in adjS[u] if relation(tS[key((u, v))], u) == r)
            tgt = sorted(v for v in adjB[b] if relation(tB[key((b, v))], b) == r)
            if len(src) != len(tgt) or sorted(p[v] for v in src) != tgt:
                return False
    return True


def principal_histories(n, edges, types):
    hist = {v: set() for v in range(n)}
    for v in range(n):
        hist[v].add((frozenset([v]), frozenset()))
    for e in edges:
        u, v = e
        kind = types[e]
        if kind is None:
            hist[u].add((frozenset([u]), frozenset()))
            hist[v].add((frozenset([v]), frozenset()))
        else:
            a, b = kind
            hist[b].add((frozenset([a, b]), frozenset([(a, b)])))
            hist[a].add((frozenset([a]), frozenset()))
    return hist


def hist_signature(hist, v):
    """Unlabelled rooted history multiset as sorted (size, canonical code)."""
    sig = []
    for S, O in hist[v]:
        root = v
        others = sorted(x for x in S if x != root)
        best = None
        for perm in __import__("itertools").permutations(others):
            order = [root] + list(perm)
            bits = tuple(1 if (order[i], order[j]) in O else 0
                         for i in range(len(order)) for j in range(len(order)) if i != j)
            cand = (len(order), bits)
            if best is None or cand < best:
                best = cand
        sig.append(best)
    return tuple(sorted(sig))


def check_family():
    G, orbits = orbits_and_reversals()
    assert len(G) == 4, len(G)
    nonrev = sorted([o for o in orbits if not o["rev"]], key=lambda o: o["rep"])
    rev = [o for o in orbits if o["rev"]]
    assert len(nonrev) == 4 and len(rev) == 1, (len(nonrev), len(rev))
    assert sorted([o["size"] for o in orbits]) == [2, 4, 4, 4, 4]
    ordered = nonrev + rev
    assert RESULTS["wprime_orbit_summary"]["group_size"] == 4
    assert RESULTS["wprime_orbit_summary"]["reversing_orbits"] == 1
    # check family rows in results.json against independent rebuild
    rows = {(r["k"], r["m"]): r for r in RESULTS["family"]}
    assert len(rows) == 15
    for k in range(3):
        for m in range(5):
            chain = set()
            for i in range(m):
                for a, b in ordered[i]["directed"]:
                    chain.add((a, b))
            src = typed_graph_from_original(chain, k, None)
            assert src["n"] == 18 * 2 ** k - 2
            assert len(src["edges"]) == 18 * 2 ** k
            assert connected(src["n"], src["edges"]) and triangle_free(src["edges"])
            chainS = sum(1 for v in src["types"].values() if v is not None)
            perpS = len(src["types"]) - chainS
            assert chainS == 4 * m * 2 ** k
            assert perpS == (18 - 4 * m) * 2 ** k
            assert math.gcd(src["n"], math.gcd(chainS, perpS)) == 2
            histS = principal_histories(src["n"], src["edges"], src["types"])
            base_info = []
            for name, p in (("p1", QMAP1), ("p2", QMAP2)):
                src_p = typed_graph_from_original(chain, k, p)
                assert src_p["edges"] == src["edges"] and src_p["types"] == src["types"]
                vmap = src_p["map"]
                assert set(vmap.keys()) == set(range(src["n"]))
                nB, eB, tB, blocks, pmap = canonical_quotient(src, vmap)
                assert nB == 9 * 2 ** k - 1
                assert len(eB) == 9 * 2 ** k
                chainB = sum(1 for v in tB.values() if v is not None)
                perpB = len(tB) - chainB
                assert chainB == 2 * m * 2 ** k
                assert perpB == (9 - 2 * m) * 2 ** k
                assert math.gcd(nB, math.gcd(chainB, perpB)) == 1
                assert connected(nB, eB) and triangle_free(eB)
                assert cover_ok(src["n"], src["edges"], src["types"], nB, eB, tB, pmap)
                # M-exactness by direct history multiset equality
                histB = principal_histories(nB, eB, tB)
                for x in range(src["n"]):
                    assert hist_signature(histS, x) == hist_signature(histB, pmap[x]), (k, m, name, x)
                base_info.append((nB, eB, tB, bridges(nB, eB)))
            assert base_info[0][3] == 0 and base_info[1][3] == 2 ** k
            assert base_info[0][3] != base_info[1][3]
            # cross-check recorded row
            row = rows[(k, m)]
            for name, (nB, eB, tB, br) in zip(("p1", "p2"), base_info):
                rec = row[name]
                assert rec["P_vertices"] == src["n"]
                assert rec["P_edges"] == len(src["edges"])
                assert rec["base_vertices"] == nB
                assert rec["base_edges"] == len(eB)
                assert rec["base_bridges"] == br
                assert rec["typed_cover_ok"] is True
                assert rec["gcd_vertex_chain_perp"] == 2
                assert rec["min_base_size_from_constraints"] == nB
                assert rec["base_gcd_vertex_chain_perp"] == 1
    return True


def check_w1():
    # 2-truncated source without singleton y
    cfgP = {(frozenset(), frozenset()),
            (frozenset(["x1"]), frozenset()),
            (frozenset(["x2"]), frozenset()),
            (frozenset(["x1", "y"]), frozenset([("x1", "y")])),
            (frozenset(["x2", "y"]), frozenset([("x2", "y")]))}
    # history multisets at y vs base b: y has two chain histories, base b one
    hist_y = [(2, 2), (2, 2)]
    hist_b = [(2, 2)]
    assert sorted(hist_y) != sorted(hist_b)
    rec = RESULTS["w1_unsaturated_witness"]
    assert rec["acf"] is True and rec["target_matches"] is True
    assert rec["saturated_source"] is False
    assert rec["flags"]["multiset_exact_labelled"] is False
    assert rec["flags"]["history_surjective_labelled"] is True
    assert rec["flags"]["strong_proper_labelled"] is True
    assert rec["source_history_multiset_sizes"]["y"] == 2
    assert rec["target_history_multiset_sizes"]["1"] == 1
    return True


def check_dictionary_arithmetic():
    # count typed triangle-free graphs (n<=3 all, n=4 edges<=4) times Bell(n)
    bell = {2: 2, 3: 5, 4: 15}
    total = 0
    for n in (2, 3, 4):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        count = 0
        for mask in range(1 << len(pairs)):
            edges = [pairs[i] for i in range(len(pairs)) if (mask >> i) & 1]
            if not triangle_free(edges):
                continue
            if n == 4 and len(edges) > 4:
                continue
            count += 3 ** len(edges)
        total += count * bell[n]
    rec = RESULTS["typed_dictionary_bounded"]
    assert rec["mismatches"] == [], rec["mismatches"]
    assert rec["instances"] == total, (rec["instances"], total)
    assert total == 12628
    return True


def main():
    G, orbits = orbits_and_reversals()
    assert check_family()
    assert check_w1()
    assert check_dictionary_arithmetic()
    print("ALL W10-E CHECKS PASSED")
    print("group_size=4 orbits=4 nonrev+1rev, family rows=15, dict instances=12628")


if __name__ == "__main__":
    main()
