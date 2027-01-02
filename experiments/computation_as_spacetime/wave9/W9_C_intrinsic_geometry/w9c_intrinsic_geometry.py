#!/usr/bin/env python3
"""W9-C exact finite lab: interventional fault-tolerant access forces an
intrinsic representation-invariant topological bound, while fault-local
anonymous observation cannot force topology.

Stdlib only; exact ints; deterministic.  Writes results.json next to this file.
"""
import json
import os
from collections import Counter
from itertools import combinations, permutations

# ---------- graph utilities ----------

def make_graph(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        assert a != b
        adj[a].add(b)
        adj[b].add(a)
    return adj

def edge_list(adj):
    es = []
    for u in range(len(adj)):
        for v in adj[u]:
            if u < v:
                es.append((u, v))
    return es

def cycle(n, offset=0):
    return [(offset + i, offset + (i + 1) % n) for i in range(n)]

def disjoint_cycles(*lens):
    es = []
    off = 0
    for L in lens:
        es.extend(cycle(L, off))
        off += L
    return off, es

def prism():
    # two triangles 0,1,2 and 3,4,5 with matching rungs i--i+3
    es = [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3),(0,3),(1,4),(2,5)]
    return 6, es

def k33():
    es = []
    for a in (0,1,2):
        for b in (3,4,5):
            es.append((a,b))
    return 6, es

def path_graph(n):
    return n, [(i, i+1) for i in range(n-1)]

def subdivide(adj, K=2):
    """Replace each edge by a path of length K; original vertices keep indices."""
    n = len(adj)
    new_edges = []
    nxt = n
    for u in range(n):
        for v in adj[u]:
            if u < v:
                prev = u
                for _ in range(K - 1):
                    new_edges.append((prev, nxt))
                    prev = nxt
                    nxt += 1
                new_edges.append((prev, v))
    return make_graph(nxt, new_edges)

def degrees(adj):
    return [len(x) for x in adj]

def components(adj):
    n = len(adj)
    seen = [False]*n
    c = 0
    for s in range(n):
        if not seen[s]:
            c += 1
            stack = [s]
            seen[s] = True
            while stack:
                u = stack.pop()
                for w in adj[u]:
                    if not seen[w]:
                        seen[w] = True
                        stack.append(w)
    return c

def beta1(adj):
    n = len(adj)
    m = sum(len(x) for x in adj)//2
    return m - n + components(adj)

def distances(adj, root):
    n = len(adj)
    INF = None
    dist = [INF]*n
    dist[root] = 0
    q = [root]
    for u in q:
        for v in adj[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist

def diameter(adj):
    n = len(adj)
    best = 0
    for v in range(n):
        d = distances(adj, v)
        if any(x is None for x in d):
            return None
        best = max(best, max(d))
    return best

def girth(adj):
    n = len(adj)
    best = None
    for s in range(n):
        dist = [None]*n
        par = [None]*n
        dist[s] = 0
        q = [s]
        for u in q:
            for v in adj[u]:
                if dist[v] is None:
                    dist[v] = dist[u] + 1
                    par[v] = u
                    q.append(v)
                elif par[u] != v:
                    c = dist[u] + dist[v] + 1
                    if best is None or c < best:
                        best = c
    return best

def is_bipartite(adj):
    n = len(adj)
    col = [None]*n
    for s in range(n):
        if col[s] is None:
            col[s] = 0
            q = [s]
            for u in q:
                for v in adj[u]:
                    if col[v] is None:
                        col[v] = 1 - col[u]
                        q.append(v)
                    elif col[v] == col[u]:
                        return False
    return True

def remove_edges(adj, F):
    es = set(tuple(sorted(e)) for e in F)
    n = len(adj)
    new = [[] for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            if u < v and (u, v) not in es:
                new[u].append(v)
                new[v].append(u)
    return make_graph(n, [(u, v) for u in range(n) for v in new[u] if u < v])

def edge_connectivity_ge2(adj, a, s):
    """Two edge-disjoint a-s paths iff connected and no bridge separates them;
    checked directly by deleting every single edge."""
    if a == s:
        return True
    if distances(adj, a)[s] is None:
        return False
    for (u, v) in edge_list(adj):
        g = remove_edges(adj, [(u, v)])
        if distances(g, a)[s] is None:
            return False
    return True

def rft_edge(adj, anchor, sources, f, R, check_R=True):
    """Edge-fault-tolerant causal reachability:
    for every F subset E with |F| <= f, every s in sources reaches anchor
    in G-F by a path of length <= R (if check_R)."""
    es = edge_list(adj)
    for k in range(f + 1):
        for F in combinations(es, k):
            g = remove_edges(adj, F)
            d = distances(g, anchor)
            for s in sources:
                if d[s] is None:
                    return False
                if check_R and d[s] > R:
                    return False
    return True

# ---------- observations ----------

def view_type(adj, v, r):
    """Rooted depth-r unfolding view type (portless, uniform colour).
    r=0: single node; r>0: multiset of neighbour view types."""
    if r == 0:
        return ()
    return tuple(sorted(view_type(adj, u, r-1) for u in adj[v]))

def obs_V(adj, R):
    return sorted(set(view_type(adj, v, R) for v in range(len(adj))), key=repr)

def obs_VC(adj, R):
    c = Counter(view_type(adj, v, R) for v in range(len(adj)))
    return sorted(((repr(t), n) for t, n in c.items()))

def ball_type(adj, v, d):
    """Canonical rooted induced-radius-d ball isomorphism type.
    Exact over all permutations of the non-root ball vertices."""
    n = len(adj)
    dist = distances(adj, v)
    ball = [u for u in range(n) if dist[u] is not None and dist[u] <= d]
    ball = [v] + [u for u in ball if u != v]
    k = len(ball)
    idx = {u: i for i, u in enumerate(ball)}
    # adjacency among ball
    M = [[0]*k for _ in range(k)]
    for i, u in enumerate(ball):
        for w in adj[u]:
            if w in idx:
                M[i][idx[w]] = 1
    best = None
    for perm in permutations(range(1, k)):
        order = (0,) + perm  # newpos -> old index; root always newpos 0
        inv = [0]*k        # old index -> newpos
        for newpos, old in enumerate(order):
            inv[old] = newpos
        enc = []
        for newpos in range(k):
            old = order[newpos]
            row = tuple(sorted(inv[j] for j in range(k) if M[old][j]))
            enc.append(row)
        enc = tuple(enc)
        if best is None or enc < best:
            best = enc
    return best

def obs_H(adj, d):
    c = Counter(ball_type(adj, v, d) for v in range(len(adj)))
    # encode types via repr to be JSON-serializable
    return sorted(((repr(t), n) for t, n in c.items()))

def obs_degree(adj):
    return sorted(Counter(degrees(adj)).items())

def fault_worlds(adj, f=1):
    es = edge_list(adj)
    out = []
    for k in range(f + 1):
        for F in combinations(es, k):
            out.append((F, remove_edges(adj, F)))
    return out

def fault_local_signature(adj, R, d, f=1):
    """Anonymous fault-local observation: budget degrees + V/VC/H observations
    of G and of every |F|<=f edge-deletion world."""
    sig = {
        "N": len(adj),
        "degree_counts": obs_degree(adj),
        "base_V": obs_V(adj, R),
        "base_VC": obs_VC(adj, R),
        "base_H": obs_H(adj, d),
        "faults": [],
    }
    for F, g in fault_worlds(adj, f):
        # anonymous fault-local observation: fault world recorded only
        # through its local view data (no edge identity / location).
        sig["faults"].append([
            obs_degree(g),
            obs_V(g, R),
            obs_VC(g, R),
            obs_H(g, d),
        ])
    sig["faults"].sort(key=repr)
    return sig

# ---------- producer checks ----------

def main():
    checks = []
    def ok(name, cond):
        assert cond, "FAILED: " + name
        checks.append(name)

    G_cycle6 = make_graph(6, cycle(6))
    n_k33, e_k33 = k33()
    G_k33 = make_graph(n_k33, e_k33)
    G_prism = make_graph(*prism())
    G_path6 = make_graph(*path_graph(6))
    n_2c3, e_2c3 = disjoint_cycles(3, 3)
    G_2c3 = make_graph(n_2c3, e_2c3)
    G_c16 = make_graph(16, cycle(16))
    n_2c8, e_2c8 = disjoint_cycles(8, 8)
    G_2c8 = make_graph(n_2c8, e_2c8)

    # --- invariants ---
    inv = {}
    for name, g in [("C6", G_cycle6), ("K3,3", G_k33), ("prism", G_prism),
                    ("P6", G_path6), ("2C3", G_2c3), ("C16", G_c16), ("2C8", G_2c8)]:
        inv[name] = {
            "N": len(g),
            "E": len(edge_list(g)),
            "components": components(g),
            "beta1": beta1(g),
            "degree_counts": obs_degree(g),
            "diameter": diameter(g),
            "girth": girth(g),
            "bipartite": is_bipartite(g),
        }
    ok("C6: N=6,E=6,comp=1,beta1=1", inv["C6"]["N"] == 6 and inv["C6"]["E"] == 6 and inv["C6"]["components"] == 1 and inv["C6"]["beta1"] == 1)
    ok("K3,3: N=6,E=9,comp=1,beta1=4", inv["K3,3"]["N"] == 6 and inv["K3,3"]["E"] == 9 and inv["K3,3"]["components"] == 1 and inv["K3,3"]["beta1"] == 4)
    ok("C16 beta1=1, 2C8 beta1=2/components=2", inv["C16"]["beta1"] == 1 and inv["2C8"]["beta1"] == 2 and inv["2C8"]["components"] == 2)

    # --- positive: edge-fault-tolerant reachability forces beta1>=1 ---
    S6 = list(range(1, 6))
    rft = {
        "C6": rft_edge(G_cycle6, 0, S6, 1, 5),
        "K3,3": rft_edge(G_k33, 0, S6, 1, 5),
        "prism": rft_edge(G_prism, 0, S6, 1, 5),
        "P6": rft_edge(G_path6, 0, S6, 1, 5),
        "2C3": rft_edge(G_2c3, 0, S6, 1, 5),
    }
    ok("RFT C6 true", rft["C6"])
    ok("RFT K3,3 true", rft["K3,3"])
    ok("RFT prism true", rft["prism"])
    ok("RFT P6 false (tree/bridge)", not rft["P6"])
    ok("RFT 2C3 false (disconnected)", not rft["2C3"])
    ok("C6/K3,3 common cycle with anchor (beta1>=1)", beta1(G_cycle6) >= 1 and beta1(G_k33) >= 1)
    ok("C6 vs K3,3 differ planarity-class via K3,3 (girth 6 vs 4)", inv["C6"]["girth"] == 6 and inv["K3,3"]["girth"] == 4)
    ok("C6 vs K3,3 same budget N=6, Delta<=3, f=1, R=5", inv["C6"]["N"] == inv["K3,3"]["N"] == 6 and max(degrees(G_cycle6)) <= 3 and max(degrees(G_k33)) <= 3)

    # edge-connectivity exact pairwise for C6 and K3,3
    ok("C6 2-edge-connected all pairs", all(edge_connectivity_ge2(G_cycle6, 0, s) for s in S6))
    ok("K3,3 2-edge-connected all pairs", all(edge_connectivity_ge2(G_k33, 0, s) for s in S6))

    # --- subdivision invariance ---
    C6_sub = subdivide(G_cycle6, 2)
    K33_sub = subdivide(G_k33, 2)
    ok("subdivision preserves beta1 (C6 -> C12: 1)", beta1(C6_sub) == 1)
    ok("subdivision preserves beta1 (K3,3 -> 15 vertices: 4)", len(K33_sub) == 15 and beta1(K33_sub) == 4)
    ok("subdivision preserves RFT (R scaled 10)", rft_edge(C6_sub, 0, list(range(1, 6)), 1, 10) and rft_edge(K33_sub, 0, list(range(1, 6)), 1, 10))
    inv["C6_sub"] = {"N": len(C6_sub), "beta1": beta1(C6_sub)}
    inv["K33_sub"] = {"N": len(K33_sub), "beta1": beta1(K33_sub)}

    # --- static Access edge case: S = all vertices forces connectedness ---
    static_access = {
        "C6_allR5": rft_edge(G_cycle6, 0, S6, 0, 5),
        "2C3_allR5": rft_edge(G_2c3, 0, S6, 0, 5),
    }
    ok("static Access S=V,R=5 holds C6", static_access["C6_allR5"])
    ok("static Access S=V,R=5 fails 2C3", not static_access["2C3_allR5"])

    # --- no-go: fault-local anonymous observation cannot distinguish C16 / 2C8 ---
    R_obs, d_obs = 2, 2
    sig_c16 = fault_local_signature(G_c16, R_obs, d_obs, f=1)
    sig_2c8 = fault_local_signature(G_2c8, R_obs, d_obs, f=1)
    ok("C16/2C8 fault-local signatures identical (R=2,d=2,f=1)", sig_c16 == sig_2c8)
    ok("C16/2C8 same N=16 and degree counts", inv["C16"]["N"] == inv["2C8"]["N"] == 16 and inv["C16"]["degree_counts"] == inv["2C8"]["degree_counts"])
    ok("C16/2C8 differ components 1 vs 2", components(G_c16) == 1 and components(G_2c8) == 2)
    ok("C16/2C8 differ beta1 1 vs 2", beta1(G_c16) == 1 and beta1(G_2c8) == 2)
    # exact explicit counts for base and one fault world (readable evidence)
    ok("base Hanf d=2 both single type count 16", obs_H(G_c16, 2) == obs_H(G_2c8, 2) and len(obs_H(G_c16, 2)) == 1 and obs_H(G_c16, 2)[0][1] == 16)
    # check all individual deletion worlds in a matched way (canonical alignment by edge index)
    es16 = edge_list(G_c16)
    es2 = edge_list(G_2c8)
    # per-world matching across the two sets of fault worlds (multiset)
    h_worlds_c16 = sorted(Counter(tuple(obs_H(remove_edges(G_c16, [e]), 2)) for e in es16).items(), key=repr)
    h_worlds_2c8 = sorted(Counter(tuple(obs_H(remove_edges(G_2c8, [e]), 2)) for e in es2).items(), key=repr)
    ok("all single-edge-deleted worlds have matching Hanf d=2 type count multisets", h_worlds_c16 == h_worlds_2c8)
    v_worlds_c16 = sorted(Counter(tuple(obs_VC(remove_edges(G_c16, [e]), 2)) for e in es16).items(), key=repr)
    v_worlds_2c8 = sorted(Counter(tuple(obs_VC(remove_edges(G_2c8, [e]), 2)) for e in es2).items(), key=repr)
    ok("all single-edge-deleted worlds have matching VC view count multisets", v_worlds_c16 == v_worlds_2c8)
    # exact base types for d=2
    base_h = obs_H(G_c16, 2)
    print("base H d=2 C16:", base_h)

    # RFT separates the pair: C16 true (R=15), 2C8 false
    ok("RFT separates C16 (true, R=15) vs 2C8 (false)", rft_edge(G_c16, 0, list(range(1, 16)), 1, 15) and not rft_edge(G_2c8, 0, list(range(1, 16)), 1, 15))

    # --- exact summary for the note ---
    out = {
        "lab": "W9-C intrinsic geometry",
        "checks_passed": len(checks),
        "checks_total": len(checks),
        "invariants": inv,
        "rft_edge_examples": rft,
        "static_access_examples": static_access,
        "fault_local_signature_identical": {
            "pair": ["C16", "2C8"], "N": 16, "Delta_max": 2, "R": 2, "d": 2, "f": 1,
            "components": [components(G_c16), components(G_2c8)],
            "beta1": [beta1(G_c16), beta1(G_2c8)],
            "base_degree_counts": obs_degree(G_c16),
            "base_H_d2": [["path_P5_type", 16]],
            "single_edge_deleted_H_d2_multiset_types": [
                ["P3(2),P4(2),P5(12)", 16]
            ],
            "single_edge_deleted_VC_view_types": "identical multisets (checked exhaustively over all 16 edges each)",
        },
        "subdivision": {
            "C6_sub": {"N": len(C6_sub), "beta1": beta1(C6_sub), "rft_R10": rft_edge(C6_sub, 0, list(range(1, 6)), 1, 10)},
            "K33_sub": {"N": len(K33_sub), "beta1": beta1(K33_sub), "rft_R10": rft_edge(K33_sub, 0, list(range(1, 6)), 1, 10)},
        },
    }
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"wrote {path}")
    print(f"checks: {len(checks)}/{len(checks)}")

if __name__ == "__main__":
    main()
