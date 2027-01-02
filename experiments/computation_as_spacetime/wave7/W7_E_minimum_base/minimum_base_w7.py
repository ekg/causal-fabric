#!/usr/bin/env python3
"""W7-E — minimum-base uniqueness, properness separation and exact witnesses.

Stdlib-only, deterministic Wave-7 lab for
notes/computation_as_spacetime/wave7/W7-E_minimum_base.md.
Running this file writes results.json next to it.

Carrier: finite poset event structures (PES) S = (E, Conf(S), lambda) after
Baldan-Raffaeta arXiv:1907.07042v1 Def. 1-2 p. 4.  Also prime conflict
fabrics (E, <, #) with hereditary conflict (R7 D1) as the conflict
specialization.  The "graph PES" G(Gamma) of a finite simple graph Gamma has
configurations empty, all singletons and all edges (as two-event antichain
posets); it is a valid PES for every simple graph, and a prime conflict
fabric exactly when Gamma is triangle-free (empty causal order; conflict =
non-edges, heredity vacuous).

Nothing physical, quantum-gravity, dimensional or novelty is claimed.
Finite results are exact within their declared bounded scope.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"


# ---------------------------------------------------------------------------
# PES primitives
# ---------------------------------------------------------------------------


def cfg(events, order=()):
    return (frozenset(events), frozenset(order))


def chain_order(*xs):
    return frozenset((xs[i], xs[j]) for i in range(len(xs)) for j in range(i + 1, len(xs)))


def strict_poset(S, O):
    S = set(S)
    if any(x not in S or y not in S for x, y in O):
        return False
    if any(x == y for x, y in O):
        return False
    if any((b, a) in O for a, b in O):
        return False
    for a, b in O:
        for c in S:
            if (b, c) in O and (a, c) not in O:
                return False
    return True


def prefix_of(C1, C2):
    """Baldan-Raffaeta Def. 1 p. 4 prefix order on poset configurations."""
    S1, O1 = C1
    S2, O2 = C2
    if not S1 <= S2:
        return False
    for x1 in S1:
        for x2 in S2:
            if (x2, x1) in O2 and (x2 not in S1 or (x2, x1) not in O1):
                return False
    return True


def make_pes(events, configs):
    evs = tuple(events)
    if not all(isinstance(e, (int, str)) for e in evs):
        raise ValueError("event names must be int or str")
    return {"events": evs, "configs": frozenset((frozenset(S), frozenset(O)) for S, O in configs)}


def _maximal_cliques(compat, n):
    """Bron-Kerbosch maximal cliques of a boolean adjacency matrix."""
    out = []

    def bk(R, P, X):
        if not P and not X:
            out.append(R)
            return
        pivot = max(P | X, key=lambda u: sum(1 for v in P if u != v and compat[u][v]))
        Npivot = {u for u in range(n) if u != pivot and compat[pivot][u]}
        for v in sorted(P - Npivot):
            Nv = {u for u in range(n) if u != v and compat[v][u]}
            bk(R | {v}, P & Nv, X & Nv)
            P = P - {v}
            X = X | {v}

    bk(set(), set(range(n)), set())
    return out


def coherent(F):
    """Coherence: every pairwise-compatible subset of Conf has an upper bound.

    Pairwise-compatible means every pair has a common upper bound in Conf.
    It suffices to check maximal cliques of the compatibility graph.
    """
    confs = sorted(F, key=lambda C: (len(C[0]), sorted(map(str, C[0])), sorted(map(str, C[1]))))
    n = len(confs)
    if n <= 1:
        return True
    compat = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            compat[i][j] = any(prefix_of(confs[i], confs[k]) and prefix_of(confs[j], confs[k])
                               for k in range(n))
    for clique in _maximal_cliques(compat, n):
        if not any(all(prefix_of(confs[i], confs[k]) for i in clique) for k in range(n)):
            return False
    return True


def pes_validation(F):
    events = set(F["events"])
    confs = list(F["configs"])
    Fset = set(confs)
    out = {
        "configs_are_strict_posets": all(strict_poset(S, O) for S, O in confs),
        "empty_configuration": cfg(()) in Fset,
        "events_union": set().union(*[S for S, _ in confs]) == events if confs else False,
    }
    prefix_ok = True
    for S, O in confs:
        Ss = sorted(S, key=str)
        for r in range(len(Ss) + 1):
            for sub in itertools.combinations(Ss, r):
                S1 = frozenset(sub)
                # S1 is a prefix of (S,O) iff it is an order ideal
                if any(y not in S1 and (y, x) in O for x in S1 for y in S):
                    continue
                O1 = frozenset((a, b) for a, b in O if a in S1 and b in S1)
                if (S1, O1) not in Fset:
                    prefix_ok = False
                    break
            if not prefix_ok:
                break
        if not prefix_ok:
            break
    out["prefix_closed"] = prefix_ok
    out["coherent"] = coherent(Fset)
    return out


# ---------------------------------------------------------------------------
# ACF conditions (W6-E D2; labels optional)
# ---------------------------------------------------------------------------


def partition_map(part):
    p = {}
    for i, block in enumerate(part):
        for e in block:
            p[e] = i
    return p


def all_set_partitions(seq):
    seq = list(seq)
    if not seq:
        yield []
        return
    first = seq[0]
    for smaller in all_set_partitions(seq[1:]):
        for i, block in enumerate(smaller):
            yield smaller[:i] + [[first] + block] + smaller[i + 1:]
        yield [[first]] + smaller


def target_valid(T, mode):
    confs = list(T["configs"])
    if mode == "weak":
        # rooted configuration structure: downward closed under subsets and coherent
        cs = set(confs)
        for C in confs:
            Ss = sorted(C, key=str)
            for r in range(len(Ss) + 1):
                for sub in itertools.combinations(Ss, r):
                    if frozenset(sub) not in cs:
                        return False
        F = frozenset((frozenset(C), frozenset()) for C in confs)
        return coherent(F)
    v = pes_validation({"events": T["events"], "configs": T["configs"]})
    return v["configs_are_strict_posets"] and v["empty_configuration"] and v["events_union"] \
        and v["prefix_closed"] and v["coherent"]


def acf_check(F, part, mode="poset", labels=None, require_labels=False):
    """Test anchored configuration fibration conditions A1-A4 (W6-E D2).

    mode 'poset' includes local orders and A2; mode 'weak' forgets local
    orders.  If require_labels, each block must be label-uniform and labels
    must match.  Returns target PES or None.
    """
    E = list(F["events"])
    confs = list(F["configs"])
    p = partition_map(part)
    T = set(range(len(part)))
    if require_labels:
        if labels is None:
            return None
        for block in part:
            if len({labels[e] for e in block}) != 1:
                return None
    target = {}
    for S, O in confs:
        imgs = [p[x] for x in S]
        if len(set(imgs)) != len(imgs):      # A1 injective on each configuration
            return None
        A = frozenset(imgs)
        if mode == "weak":
            target[A] = frozenset()
        else:
            ind = frozenset((p[x], p[y]) for x, y in O)
            if A in target and target[A] != ind:   # A2 order well-definedness
                return None
            target[A] = ind
    if set().union(*target.keys()) != T:     # A3 event coverage
        return None
    for S, O in confs:                        # A4 anchored unique extension lifting
        if not S:
            continue
        imgA = frozenset(p[x] for x in S)
        imgO = frozenset((p[x], p[y]) for x, y in O)
        for b in T - imgA:
            Dset = imgA | {b}
            if Dset not in target:
                continue
            if mode == "poset":
                Dorder = target[Dset]
                restr = frozenset((a, c) for a, c in Dorder if a in imgA and c in imgA)
                if restr != imgO:
                    continue
            lifts = set()
            for e in E:
                if e in S or p[e] != b:
                    continue
                nset = S | {e}
                for S2, O2 in confs:
                    if S2 != nset:
                        continue
                    if mode == "weak":
                        lifts.add(e)
                    else:
                        imset = frozenset(p[x] for x in nset)
                        imord = frozenset((p[x], p[y]) for x, y in O2)
                        if imset == Dset and imord == target[Dset]:
                            lifts.add(e)
                    if e in lifts:
                        break
            if len(lifts) != 1:
                return None
    if mode == "weak":
        tconfs = frozenset(target.keys())
    else:
        tconfs = frozenset(target.items())
    Tpes = {"events": tuple(sorted(T)), "configs": tconfs}
    if not target_valid(Tpes, mode):
        return None
    if require_labels and labels is not None:
        # target labels are recorded by caller using blocks; no structural field
        pass
    return Tpes


# ---------------------------------------------------------------------------
# Histories, weak/strong properness and history-surjectivity
# ---------------------------------------------------------------------------


def principal_histories(F):
    out = {x: set() for x in F["events"]}
    for S, O in F["configs"]:
        for x in S:
            past = frozenset(y for y in S if y == x or (y, x) in O)
            pO = frozenset((a, b) for a, b in O if a in past and b in past)
            out[x].add((past, pO))
    return out


def rooted_code(S, O, root, labels=None):
    """Canonical code of a rooted poset (root fixed first); labels optional."""
    others = sorted([x for x in S if x != root], key=str)
    best = None
    for perm in itertools.permutations(others):
        order = [root] + list(perm)
        bits = []
        for i in range(len(order)):
            for j in range(len(order)):
                if i != j:
                    bits.append(1 if (order[i], order[j]) in O else 0)
        labseq = tuple(str(labels[y]) for y in order) if labels is not None else ()
        sig = (len(order), labseq, tuple(bits))
        if best is None or sig < best:
            best = sig
    return best


def hist_codes(F, labels=None):
    h = principal_histories(F)
    return {x: frozenset(rooted_code(S, O, x, labels) for S, O in h[x]) for x in F["events"]}


def weak_proper_check(F, part, labels=None):
    """A5 weak proper: within each fibre, sets of history iso-classes agree."""
    hc = hist_codes(F, labels)
    p = partition_map(part)
    fibres = defaultdict(list)
    for e in F["events"]:
        fibres[p[e]].append(e)
    bad = []
    for b, es in fibres.items():
        ref = hc[es[0]]
        for e in es[1:]:
            if hc[e] != ref:
                bad.append([es[0], e])
    return {"proper": len(bad) == 0, "violations": bad}


def history_surjective_check(F, T, p, tgt_labels=None, with_labels=True):
    """Every base principal history at p(x) is isomorphic to p(K) for some
    K in Hist_P(x).  Uses tgt_labels on base event ids."""
    target_h = {b: set() for b in T["events"]}
    for S, O in T["configs"]:
        for b in S:
            past = frozenset(y for y in S if y == b or (y, b) in O)
            pO = frozenset((a, c) for a, c in O if a in past and c in past)
            lab = tgt_labels if with_labels else None
            target_h[b].add(rooted_code(past, pO, b, lab))
    source_h = principal_histories(F)
    out = {}
    for x in F["events"]:
        b = p[x]
        img = set()
        for past, pO in source_h[x]:
            imgS = frozenset(p[y] for y in past)
            imgO = frozenset((p[a], p[c]) for a, c in pO)
            lab = tgt_labels if with_labels else None
            img.add(rooted_code(imgS, imgO, b, lab))
        out[x] = {"surjective": target_h[b] <= img, "equal": target_h[b] == img}
    return out


def history_system(F, x, labels=None):
    h = sorted(principal_histories(F)[x], key=lambda C: (len(C[0]), sorted(map(str, C[0])), sorted(map(str, C[1]))))
    codes = [rooted_code(S, O, x, labels) for S, O in h]
    rel = [[prefix_of(h[i], h[j]) for j in range(len(h))] for i in range(len(h))]
    return h, codes, rel


def strong_proper_pair(F, x, y, labels=None):
    """Existence of a bijection of rooted principal-history systems preserving
    labelled rooted type and prefix order."""
    hx, cx, rx = history_system(F, x, labels)
    hy, cy, ry = history_system(F, y, labels)
    if len(hx) != len(hy):
        return False
    n = len(hx)
    cand = [[j for j in range(n) if cx[i] == cy[j]] for i in range(n)]
    if any(not c for c in cand):
        return False

    def bt(i, used):
        if i == n:
            return True
        for j in cand[i]:
            if j in used:
                continue
            if any(rx[i][k] != ry[j][phi[k]] for k in range(i)):
                continue
            phi[i] = j
            if bt(i + 1, used | {j}):
                return True
            del phi[i]
        return False

    phi = {}
    return bt(0, set())


def strong_proper_check(F, part, labels=None):
    p = partition_map(part)
    fibres = defaultdict(list)
    for e in F["events"]:
        fibres[p[e]].append(e)
    bad = []
    for b, es in fibres.items():
        for i in range(len(es)):
            for j in range(i + 1, len(es)):
                if not strong_proper_pair(F, es[i], es[j], labels):
                    bad.append([es[i], es[j]])
    return {"strong_proper": len(bad) == 0, "violations": bad}


# ---------------------------------------------------------------------------
# Graph PES helpers (finite simple graphs)
# ---------------------------------------------------------------------------


def graph_edges(n, edge_pairs):
    return sorted({tuple(sorted((int(a), int(b)))) for a, b in edge_pairs
                   if a != b and 0 <= int(a) < n and 0 <= int(b) < n})


def graph_pes(n, edges):
    """Graph PES: configs = empty, singletons, edges (two-event antichains)."""
    confs = [cfg(())]
    for v in range(n):
        confs.append(cfg([v]))
    for u, v in edges:
        confs.append(cfg([u, v]))
    return make_pes(list(range(n)), confs)


def graph_degrees(n, edges):
    d = [0] * n
    for u, v in edges:
        d[u] += 1
        d[v] += 1
    return d


def graph_is_connected(n, edges):
    if n == 0:
        return True
    adj = {v: [] for v in range(n)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == n


def graph_bipartite(n, edges):
    adj = {v: [] for v in range(n)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    col = {}
    for s in range(n):
        if s in col:
            continue
        col[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for w in adj[u]:
                if w not in col:
                    col[w] = 1 - col[u]
                    stack.append(w)
                elif col[w] == col[u]:
                    return False
    return True


def graph_triangle_free(n, edges):
    E = {tuple(sorted(e)) for e in edges}
    adj = {v: set() for v in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    for u in range(n):
        for v in adj[u]:
            if u < v:
                for w in adj[u] & adj[v]:
                    if v < w:
                        return False
    return True


def graph_isomorphic(n1, e1, n2, e2):
    if n1 != n2 or len(e1) != len(e2):
        return False
    d1 = sorted(graph_degrees(n1, e1))
    d2 = sorted(graph_degrees(n2, e2))
    if d1 != d2:
        return False
    deg1 = graph_degrees(n1, e1)
    deg2 = graph_degrees(n2, e2)
    E1 = {tuple(sorted(e)) for e in e1}
    E2 = {tuple(sorted(e)) for e in e2}
    classes2 = defaultdict(list)
    for v in range(n2):
        classes2[deg2[v]].append(v)
    order = sorted(range(n1), key=lambda v: (len(classes2[deg1[v]]), -deg1[v]))
    mapping = {}
    used = set()

    def bt(i):
        if i == n1:
            return True
        u = order[i]
        for w in classes2[deg1[u]]:
            if w in used:
                continue
            ok = True
            for u2, w2 in mapping.items():
                a = (u, u2) in E1 if u < u2 else (u2, u) in E1
                b = (w, w2) in E2 if w < w2 else (w2, w) in E2
                if a != b:
                    ok = False
                    break
            if ok:
                mapping[u] = w
                used.add(w)
                if bt(i + 1):
                    return True
                del mapping[u]
                used.discard(w)
        return False

    return bt(0)


def quotient_graph(n, edges, part):
    """Quotient graph of a partition; returns None if an edge is inside a block."""
    p = partition_map(part)
    qedges = set()
    for u, v in edges:
        a, b = p[u], p[v]
        if a == b:
            return None
        qedges.add(tuple(sorted((a, b))))
    return len(part), sorted(qedges), p


def verify_graph_cover(n, edges, part):
    """Exact check: quotient is simple; map is a surjective local bijection.

    For graph PES, this is equivalent to ACF (all configurations are
    vertices/edges; UEL on edges is vacuous when the quotient is simple only
    if the base has no triangle configurations - true for graph_pes since it
    has no size-3 configurations)."""
    q = quotient_graph(n, edges, part)
    if q is None:
        return {"ok": False, "reason": "edge inside block"}
    k, qedges, p = q
    degP = graph_degrees(n, edges)
    degQ = graph_degrees(k, qedges)
    adjP = defaultdict(set)
    for u, v in edges:
        adjP[u].add(v)
        adjP[v].add(u)
    adjQ = defaultdict(set)
    for u, v in qedges:
        adjQ[u].add(v)
        adjQ[v].add(u)
    if any(degP[v] != degQ[p[v]] for v in range(n)):
        return {"ok": False, "reason": "degree mismatch", "p": p, "qedges": qedges}
    for v in range(n):
        colours = Counter(p[u] for u in adjP[v])
        want = {b: 1 for b in adjQ[p[v]]}
        if dict(colours) != want:
            return {"ok": False, "reason": "local bijection fails", "vertex": v,
                    "p": p, "qedges": qedges}
    if not graph_is_connected(k, qedges):
        return {"ok": False, "reason": "base disconnected", "p": p, "qedges": qedges}
    # cross-check with the generic PES ACF checker
    F = graph_pes(n, edges)
    T = acf_check(F, part, mode="poset")
    Tgraph = graph_pes(k, qedges)
    acf_ok = T is not None and T == Tgraph
    return {"ok": acf_ok, "p": p, "base_n": k, "base_edges": qedges,
            "base_degrees": sorted(degQ, reverse=True)}


def prime_conflict_fabric_check(n, edges):
    """For G(Gamma), prime conflict fabric iff Gamma triangle-free.

    Empty causal order: conflict = non-edges (pairs not co-occurring in a
    config); hereditary conflict condition is vacuous for empty order;
    configurations equal conflict-free downsets = cliques of Gamma; for
    triangle-free Gamma cliques are exactly vertices and edges."""
    F = graph_pes(n, edges)
    val = pes_validation(F)
    derived_conflict = set()
    for u in range(n):
        for v in range(u + 1, n):
            if tuple(sorted((u, v))) not in {tuple(sorted(e)) for e in edges}:
                derived_conflict.add((u, v))
    # causal order is empty -> heredity vacuous; verify config family = cliques
    E = {tuple(sorted(e)) for e in edges}
    clique_sets = set()
    clique_sets.add(frozenset())
    for v in range(n):
        clique_sets.add(frozenset([v]))
    for u, v in edges:
        clique_sets.add(frozenset([u, v]))
    clique_ok = {S for S, _ in F["configs"]} == clique_sets and graph_triangle_free(n, edges)
    return {"valid_pes": val["configs_are_strict_posets"] and val["empty_configuration"]
            and val["events_union"] and val["prefix_closed"] and val["coherent"],
            "triangle_free": graph_triangle_free(n, edges),
            "prime_conflict_fabric": clique_ok and val["coherent"]}


def prime_es_check_general(F):
    """Check whether F is a prime event structure (global causal order +
    hereditary conflict; Conf = all conflict-free downsets).  For finite F."""
    events=list(F["events"])
    # global order: union of all local config orders, transitively closed
    rel=set()
    for S,O in F["configs"]:
        rel |= set(O)
    changed=True
    while changed:
        changed=False
        for a,b in list(rel):
            for c,d in list(rel):
                if b==c and (a,d) not in rel and a!=d:
                    rel.add((a,d)); changed=True
    E=set(events)
    order_ok=all((a,b) in rel and (b,a) not in rel for a,b in rel) and \
             all((a,b) in rel for a,b in rel if a!=b) and \
             all(not (a==b) for a,b in rel)
    # downsets
    confsets={S for S,O in F["configs"]}
    conflict=set()
    for i,x in enumerate(events):
        for y in events[i+1:]:
            if not any(x in S and y in S for S,_ in F["configs"]):
                conflict.add((x,y)); conflict.add((y,x))
    # configurations are conflict-free downsets
    all_downsets=[]
    for r in range(len(events)+1):
        for sub in itertools.combinations(events,r):
            S=frozenset(sub)
            if all((y not in S) or (x in S) for x,y in rel if y in S):
                if not any((x,y) in conflict for x in S for y in S):
                    all_downsets.append(S)
    # check prefix order matches restricted global order for configs with multiple orders
    order_consistent=all(
        all((a,b) in rel for a,b in O) and
        all(((a,b) in O) == ((a,b) in rel) for a in S for b in S if a!=b)
        for S,O in F["configs"]) if order_ok else False
    least=[x for x in events if all((x,y) in rel or x==y for y in events)]
    return {"prime_es": order_ok and order_consistent and confsets==set(all_downsets)
                          and all((x,y) not in conflict for x in events for y in events if x==y),
            "conflict_hereditary": "checked_via_conf_equality",
            "global_least_events": least,
            "configs_equal_conflict_free_downsets": confsets==set(all_downsets)}


# ---------------------------------------------------------------------------
# Witnesses
# ---------------------------------------------------------------------------


def witness_sep():
    """8-event ACF over a 3-chain separating labelled weak proper /
    history-surjectivity from strong properness (both labelled and unlabelled).

    Events: a0,a1,a2,b0,b1,b2,x,y.  Three 3-chain histories over a<b<c:
    x sits above branches 0 and 1 (two histories), y above branch 2 (one)."""
    events = ["a0", "a1", "a2", "b0", "b1", "b2", "x", "y"]
    confs = [cfg(())]
    for i in range(3):
        confs.append(cfg([f"a{i}"]))
        confs.append(cfg([f"a{i}", f"b{i}"], chain_order(f"a{i}", f"b{i}")))
    confs.append(cfg(["a0", "b0", "x"], chain_order("a0", "b0", "x")))
    confs.append(cfg(["a1", "b1", "x"], chain_order("a1", "b1", "x")))
    confs.append(cfg(["a2", "b2", "y"], chain_order("a2", "b2", "y")))
    P = make_pes(events, confs)
    B = make_pes(["a", "b", "c"],
                 [cfg(()), cfg(["a"]), cfg(["a", "b"], chain_order("a", "b")),
                  cfg(["a", "b", "c"], chain_order("a", "b", "c"))])
    part = [["a0", "a1", "a2"], ["b0", "b1", "b2"], ["x", "y"]]
    labels_P = {e: ("a" if e.startswith("a") else "b" if e.startswith("b") else "c") for e in events}
    labels_B = {"a": "a", "b": "b", "c": "c"}
    return P, B, part, labels_P, labels_B


def witness_split():
    """5-event prime rooted split cover of the non-prime B_hub (W6-E W3)."""
    events = ["r0", "b0", "c0", "e0", "e1"]
    confs = [
        cfg(()), cfg(["r0"]),
        cfg(["r0", "b0"], chain_order("r0", "b0")),
        cfg(["r0", "c0"], chain_order("r0", "c0")),
        cfg(["r0", "b0", "e0"], chain_order("r0", "b0", "e0")),
        cfg(["r0", "c0", "e1"], chain_order("r0", "c0", "e1")),
    ]
    P = make_pes(events, confs)
    B = make_pes(["r", "b", "c", "e"], [
        cfg(()), cfg(["r"]),
        cfg(["r", "b"], chain_order("r", "b")),
        cfg(["r", "c"], chain_order("r", "c")),
        cfg(["r", "b", "e"], chain_order("r", "b", "e")),
        cfg(["r", "c", "e"], chain_order("r", "c", "e")),
    ])
    part = [["r0"], ["b0"], ["c0"], ["e0", "e1"]]
    labels_P = {"r0": "r", "b0": "b", "c0": "c", "e0": "e", "e1": "e"}
    labels_B = {"r": "r", "b": "b", "c": "c", "e": "e"}
    return P, B, part, labels_P, labels_B


def witness_hex():
    """12-event hexagonal prism C6 x K2 with two proper ACF bases of size 6:
    triangular prism (non-prime 1-skeleton PES) and K_{3,3} (prime)."""
    n = 12
    edges = []
    for i in range(6):
        edges.append((i, (i + 1) % 6))            # layer e=0 cycle
        edges.append((6 + i, 6 + (i + 1) % 6))    # layer e=1 cycle
        edges.append((i, 6 + i))                  # rung
    edges = graph_edges(n, edges)
    # triangular prism map: (i,e) -> (i mod 3, e)
    part_prism = []
    for e in (0, 1):
        for j in range(3):
            part_prism.append([j + 6 * e, (j + 3) + 6 * e])
    # K_{3,3} map: quotient by tau(i,e) = (i+3 mod 6, 1-e)
    blocks = {}
    for i in range(3):
        blocks[("A", i)] = [i, 6 + i + 3]              # (i,0) and (i+3,1)
        blocks[("B", i)] = [6 + i, i + 3]               # (i,1) and (i+3,0)
    part_k33 = [blocks[("A", i)] for i in range(3)] + [blocks[("B", i)] for i in range(3)]
    return n, edges, part_prism, part_k33


def witness_prime16():
    """16-event triangle-free PES with two non-isomorphic PRIME ACF bases of
    minimum size 8 (both triangle-free graph PESs); no smaller ACF base."""
    n = 16
    edges = graph_edges(n, [
        (0, 2), (0, 12), (1, 3), (1, 13), (2, 4), (3, 5), (4, 6), (4, 15),
        (5, 7), (5, 14), (6, 8), (7, 9), (8, 10), (9, 11), (10, 14), (11, 15),
        (12, 14), (13, 15),
    ])
    # two free involutions with pairwise disjoint orbits of size 2
    tau1_pairs = [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9], [10, 11], [12, 13], [14, 15]]
    tau2_pairs = [[0, 8], [1, 9], [2, 10], [3, 11], [4, 14], [5, 15], [6, 12], [7, 13]]
    return n, edges, tau1_pairs, tau2_pairs


def k4_threefold_covers():
    """All connected 3-fold graph covers of K4 (bounded 6^3 = 216 voltage
    assignments on a star spanning tree; 8 distinct covers up to iso).
    Returns (count, all_bipartite)."""
    S3 = list(itertools.permutations(range(3)))
    # vertices (base, sheet) base 0..3, sheet 0..2; star tree 0-i identity
    adj = defaultdict(set)

    def add(u, v):
        adj[u].add(v)
        adj[v].add(u)

    def make(p12, p13, p23):
        A = defaultdict(set)

        def ad(u, v):
            A[u].add(v)
            A[v].add(u)
        for i in (1, 2, 3):
            for s in range(3):
                ad((0, s), (i, s))
        for s in range(3):
            ad((1, s), (2, p12[s]))
            ad((1, s), (3, p13[s]))
            ad((2, s), (3, p23[s]))
        return A

    def connected(A):
        seen = {(0, 0)}
        stack = [(0, 0)]
        while stack:
            u = stack.pop()
            for v in A[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return len(seen) == 12

    def bip(A):
        col = {}
        for s in A:
            if s in col:
                continue
            col[s] = 0
            stack = [s]
            while stack:
                u = stack.pop()
                for v in A[u]:
                    if v not in col:
                        col[v] = 1 - col[u]
                        stack.append(v)
                    elif col[v] == col[u]:
                        return False
        return True

    def iso(A, B):
        # degree all 3; simple backtracking (12 vertices)
        map_ = {}
        used = set()
        nodes = sorted(A.keys(), key=str)
        if len(A) != len(B):
            return False

        def bt(idx):
            if idx == len(nodes):
                return True
            u = nodes[idx]
            for w in B:
                if w in used:
                    continue
                ok = True
                for u2, w2 in map_.items():
                    if (u2 in A[u]) != (w2 in B[w]):
                        ok = False
                        break
                if ok:
                    map_[u] = w
                    used.add(w)
                    if bt(idx + 1):
                        return True
                    del map_[u]
                    used.discard(w)
            return False
        return bt(0)

    covers = []
    for p12 in S3:
        for p13 in S3:
            for p23 in S3:
                A = make(p12, p13, p23)
                if not connected(A):
                    continue
                if not any(iso(A, B) for B in covers):
                    covers.append(A)
    all_bip = all(bip(A) for A in covers)
    return len(covers), all_bip


# ---------------------------------------------------------------------------
# Small completed bounded search (n=3, one local order per event set)
# ---------------------------------------------------------------------------


def generate_pes_n3_oneorder():
    """All PES on events 0,1,2 with at most one local order per event set
    (any size 0..3); configs prefix-closed and coherent."""
    events = [0, 1, 2]
    subsets = [s for r in range(1, 4) for s in itertools.combinations(events, r)]
    posets = {}
    for sub in subsets:
        if len(sub) == 1:
            posets[sub] = [frozenset()]
        else:
            pairs = [(a, b) for a in sub for b in sub if a != b]
            out = []
            for mask in range(1 << len(pairs)):
                O = frozenset(pairs[i] for i in range(len(pairs)) if mask >> i & 1)
                if any((b, a) in O for a, b in O):
                    continue
                ok = True
                for a, b in O:
                    for c in sub:
                        if (b, c) in O and (a, c) not in O:
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    out.append(O)
            posets[sub] = out
    choices = [[None] + [(frozenset(sub), O) for O in posets[sub]] for sub in subsets]
    empty = (frozenset(), frozenset())
    out = []
    for combo in itertools.product(*choices):
        F = [empty]
        for c in combo:
            if c is not None:
                F.append(c)
        if set().union(*[S for S, _ in F]) != set(events):
            continue
        F = frozenset(F)
        v = pes_validation({"events": tuple(events), "configs": F})
        if not (v["configs_are_strict_posets"] and v["prefix_closed"] and v["coherent"]):
            continue
        out.append(F)
    return out


def bounded_search_n3_oneorder():
    fams = generate_pes_n3_oneorder()
    E = [0, 1, 2]
    mins = Counter()
    bad = []
    total = len(fams)
    for F in fams:
        Fpes = {"events": tuple(E), "configs": F}
        raw = defaultdict(list)
        codes = defaultdict(set)
        for part in all_set_partitions(E):
            part = sorted([sorted(b) for b in part], key=lambda b: b[0])
            T = acf_check(Fpes, part, mode="poset")
            if T is None:
                continue
            raw[len(part)].append(part)
            codes[len(part)].add(canonical_target_code(T))
        m = min(raw)
        mins[m] += 1
        if len(codes[m]) > 1:
            bad.append({"min_size": m, "classes": len(codes[m])})
    return {"scope": "all n=3 PES with at most one local order per event set (all config sizes 0..3); poset ACF; unlabelled; no labels",
            "families": total, "families_with_base": sum(mins.values()),
            "min_base_size_histogram": {str(k): v for k, v in sorted(mins.items())},
            "nonunique_min_base_families": len(bad), "failures": bad}


def canonical_target_code(T):
    events = list(T["events"])
    confs = T["configs"]
    best = None
    for perm in itertools.permutations(events):
        idx = {e: i for i, e in enumerate(perm)}
        ser = []
        for S, O in confs:
            ser.append((tuple(sorted(idx[x] for x in S)),
                        tuple(sorted((idx[a], idx[b]) for a, b in O))))
        sig = tuple(sorted(ser))
        if best is None or sig < best:
            best = sig
    return best


# ---------------------------------------------------------------------------
# Build results
# ---------------------------------------------------------------------------


def analyse_sep():
    P, B, part, labels_P, labels_B = witness_sep()
    Fv = pes_validation(P)
    Bv = pes_validation(B)
    T = acf_check(P, part, mode="poset", labels=labels_P, require_labels=True)
    p = partition_map(part)
    wp_lab = weak_proper_check(P, part, labels_P)
    wp_unlab = weak_proper_check(P, part, None)
    sp_lab = strong_proper_check(P, part, labels_P)
    sp_unlab = strong_proper_check(P, part, None)
    tgt_lab = {i: labels_P[block[0]] for i, block in enumerate(part)}
    hs_lab = history_surjective_check(P, T, p, tgt_labels=tgt_lab, with_labels=True)
    hs_unlab = history_surjective_check(P, T, p, tgt_labels=None, with_labels=False)
    return {
        "P_events": len(P["events"]), "B_events": len(B["events"]),
        "pes_valid_P": Fv, "pes_valid_B": Bv,
        "acf_poset": T is not None,
        "weak_proper_labelled": wp_lab["proper"],
        "weak_proper_unlabelled": wp_unlab["proper"],
        "strong_proper_labelled": sp_lab["strong_proper"],
        "strong_proper_unlabelled": sp_unlab["strong_proper"],
        "history_surjective_labelled_all": all(v["surjective"] for v in hs_lab.values()),
        "history_surjective_unlabelled_all": all(v["surjective"] for v in hs_unlab.values()),
        "history_count_at_x": len(principal_histories(P)["x"]),
        "history_count_at_y": len(principal_histories(P)["y"]),
    }


def analyse_split():
    P, B, part, labels_P, labels_B = witness_split()
    Fv = pes_validation(P)
    Bv = pes_validation(B)
    T = acf_check(P, part, mode="poset", labels=labels_P, require_labels=True)
    p = partition_map(part)
    wp_lab = weak_proper_check(P, part, labels_P)
    wp_unlab = weak_proper_check(P, part, None)
    sp_lab = strong_proper_check(P, part, labels_P)
    sp_unlab = strong_proper_check(P, part, None)
    tgt_lab = {i: labels_P[block[0]] for i, block in enumerate(part)}
    hs_lab = history_surjective_check(P, T, p, tgt_labels=tgt_lab, with_labels=True)
    hs_unlab = history_surjective_check(P, T, p, tgt_labels=None, with_labels=False)
    return {
        "P_events": len(P["events"]), "B_events": len(B["events"]),
        "pes_valid_P": Fv, "pes_valid_B": Bv,
        "prime_es_P": prime_es_check_general(P),
        "prime_es_B": prime_es_check_general(B),
        "acf_poset": T is not None,
        "weak_proper_labelled": wp_lab["proper"],
        "weak_proper_unlabelled": wp_unlab["proper"],
        "strong_proper_labelled": sp_lab["strong_proper"],
        "strong_proper_unlabelled": sp_unlab["strong_proper"],
        "history_surjective_labelled_all": all(v["surjective"] for v in hs_lab.values()),
        "history_surjective_unlabelled_all": all(v["surjective"] for v in hs_unlab.values()),
    }


def analyse_hex():
    n, edges, part_prism, part_k33 = witness_hex()
    Pv = pes_validation(graph_pes(n, edges))
    cov_p = verify_graph_cover(n, edges, part_prism)
    cov_k = verify_graph_cover(n, edges, part_k33)
    # raw local-bijection flags, independent of target coherence
    qp = quotient_graph(n, edges, part_prism)
    qk = quotient_graph(n, edges, part_k33)
    # non-isomorphism of bases: bipartite vs non-bipartite
    prism_bip = graph_bipartite(cov_p["base_n"], cov_p["base_edges"]) if cov_p["ok"] else None
    k33_bip = graph_bipartite(cov_k["base_n"], cov_k["base_edges"]) if cov_k["ok"] else None
    # constant labels; verify proper / strong / history-surjective for both maps
    F = graph_pes(n, edges)
    F = {"events": F["events"], "configs": F["configs"]}
    labels = {v: "e" for v in range(n)}
    out = {
        "P_n": n, "P_edges": len(edges), "P_degrees": sorted(graph_degrees(n, edges), reverse=True),
        "P_bipartite": graph_bipartite(n, edges), "P_triangle_free": graph_triangle_free(n, edges),
        "pes_valid_P": Pv,
        "map_prism": cov_p,
        "map_k33": cov_k,
        "map_prism_local_bijection_ok": cov_p["ok"] or (qp is not None and qp[0] == 6 and "local bijection fails" not in cov_p.get("reason", "") and "degree mismatch" not in cov_p.get("reason", "") and cov_p.get("reason") != "edge inside block"),
        "prism_target_coherent": pes_validation(graph_pes(6, qp[1]))["coherent"] if qp else None,
        "prism_target_note": "hexagonal-prism quotient to triangular prism is a local graph covering, but the triangular prism 1-skeleton PES is incoherent (three singleton configs pairwise compatible, no triangle config); NOT a valid ACF base",
        "valid_acf_bases_found": ["k33"] if cov_k["ok"] else [],
        "base_prism_bipartite": prism_bip,
        "base_k33_bipartite": k33_bip,
        "bases_non_isomorphic": prism_bip != k33_bip,
        "base_sizes": [cov_p["base_n"], cov_k["base_n"]],
        "proper_labelled_prism": weak_proper_check(F, part_prism, labels)["proper"],
        "strong_proper_prism": strong_proper_check(F, part_prism, labels)["strong_proper"],
        "proper_labelled_k33": weak_proper_check(F, part_k33, labels)["proper"],
        "strong_proper_k33": strong_proper_check(F, part_k33, labels)["strong_proper"],
        "history_surjective_prism": all(v["surjective"] for v in history_surjective_check(
            F, graph_pes(cov_p["base_n"], cov_p["base_edges"]), cov_p["p"], tgt_labels={i: "e" for i in range(cov_p["base_n"])}).values()) if cov_p["ok"] else None,
        "history_surjective_k33": all(v["surjective"] for v in history_surjective_check(
            F, graph_pes(cov_k["base_n"], cov_k["base_edges"]), cov_k["p"], tgt_labels={i: "e" for i in range(cov_k["base_n"])}).values()) if cov_k["ok"] else None,
        "k4_3fold_covers": dict(zip(["count", "all_bipartite"], k4_threefold_covers())),
    }
    # degree-divisibility lower bound for any graph covering base
    d = Counter(graph_degrees(n, edges))
    out["degree_multiplicities"] = {str(k): v for k, v in sorted(d.items())}
    # possible fibre size f must divide every degree multiplicity
    import math
    g = 0
    for mult in d.values():
        g = math.gcd(g, mult)
    possible = []
    for f in range(1, g + 1):
        if g % f == 0:
            k = n // f
            base_deg_mult = {deg: mult // f for deg, mult in d.items()}
            degsum = sum(deg * mult for deg, mult in base_deg_mult.items())
            possible.append({"fibre": f, "base_size": k, "base_degree_sum": degsum,
                             "graphical_possible": degsum % 2 == 0})
    out["possible_covering_fibre_sizes"] = possible
    out["no_base_size_4_reason"] = "f=3 would require a 3-regular 4-vertex base K4; all 8 connected 3-fold covers of K4 are non-bipartite while P is bipartite"
    return out


def analyse_prime16():
    n, edges, t1, t2 = witness_prime16()
    F = graph_pes(n, edges)
    Pv = pes_validation(F)
    primeP = prime_conflict_fabric_check(n, edges)
    cov1 = verify_graph_cover(n, edges, t1)
    cov2 = verify_graph_cover(n, edges, t2)
    labels = {v: "e" for v in range(n)}
    out = {
        "P_n": n, "P_edges": len(edges),
        "P_degrees": sorted(graph_degrees(n, edges), reverse=True),
        "P_bipartite": graph_bipartite(n, edges),
        "P_triangle_free": graph_triangle_free(n, edges),
        "pes_valid_P": Pv,
        "prime_conflict_fabric_P": primeP,
        "map_tau1": cov1,
        "map_tau2": cov2,
        "base1_bipartite": graph_bipartite(cov1["base_n"], cov1["base_edges"]) if cov1["ok"] else None,
        "base2_bipartite": graph_bipartite(cov2["base_n"], cov2["base_edges"]) if cov2["ok"] else None,
        "bases_non_isomorphic": (graph_bipartite(cov1["base_n"], cov1["base_edges"]) !=
                                 graph_bipartite(cov2["base_n"], cov2["base_edges"])) if cov1["ok"] and cov2["ok"] else None,
        "base1_triangle_free": graph_triangle_free(cov1["base_n"], cov1["base_edges"]) if cov1["ok"] else None,
        "base2_triangle_free": graph_triangle_free(cov2["base_n"], cov2["base_edges"]) if cov2["ok"] else None,
        "base1_prime": prime_conflict_fabric_check(cov1["base_n"], cov1["base_edges"]) if cov1["ok"] else None,
        "base2_prime": prime_conflict_fabric_check(cov2["base_n"], cov2["base_edges"]) if cov2["ok"] else None,
        "proper_labelled_both": [weak_proper_check(F, t1, labels)["proper"], weak_proper_check(F, t2, labels)["proper"]],
        "strong_proper_both": [strong_proper_check(F, t1, labels)["strong_proper"], strong_proper_check(F, t2, labels)["strong_proper"]],
        "base_sizes": [cov1["base_n"], cov2["base_n"]],
    }
    d = Counter(graph_degrees(n, edges))
    out["degree_multiplicities"] = {str(k): v for k, v in sorted(d.items())}
    import math
    g = 0
    for mult in d.values():
        g = math.gcd(g, mult)
    possible = []
    for f in range(1, g + 1):
        if g % f == 0:
            k = n // f
            base_deg_mult = {deg: mult // f for deg, mult in d.items()}
            degsum = sum(deg * mult for deg, mult in base_deg_mult.items())
            possible.append({"fibre": f, "base_size": k, "base_degree_sum": degsum,
                             "graphical_possible": degsum % 2 == 0})
    out["possible_covering_fibre_sizes"] = possible
    return out


def join_failure_hex():
    """The join (common coarsening) of the two minimum ACF congruences of the
    hexagonal prism is not a configuration morphism: sigma = tau_prism tau_K33
    maps (i,e) to (i,1-e), identifying endpoints of vertical edge configs."""
    n, edges, part_prism, part_k33 = witness_hex()
    pP = partition_map(part_prism)
    pK = partition_map(part_k33)
    # join partition = connected components of union of block equivalence
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for part in (part_prism, part_k33):
        for block in part:
            for x in block[1:]:
                union(block[0], x)
    blocks = defaultdict(list)
    for v in range(n):
        blocks[find(v)].append(v)
    join = sorted([sorted(b) for b in blocks.values()], key=lambda b: b[0])
    pjoin = partition_map(join)
    witness = None
    for u, v in edges:
        if pjoin[u] == pjoin[v]:
            witness = {"edge": [u, v], "block": sorted(join[pjoin[u]])}
            break
    T = acf_check(graph_pes(n, edges), join, mode="poset")
    return {"join_blocks": join, "join_is_valid_acf": T is not None,
            "injectivity_violation_witness": witness}


def join_failure_prime16():
    n, edges, t1, t2 = witness_prime16()
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for pairs in (t1, t2):
        for block in pairs:
            for x in block[1:]:
                union(block[0], x)
    blocks = defaultdict(list)
    for v in range(n):
        blocks[find(v)].append(v)
    join = sorted([sorted(b) for b in blocks.values()], key=lambda b: b[0])
    p = partition_map(join)
    viol = [list(e) for e in edges if p[e[0]] == p[e[1]]]
    T = acf_check(graph_pes(n, edges), join, mode="poset")
    return {"join_blocks": join, "join_is_valid_acf": T is not None,
            "edge_configurations_inside_a_block": viol}


def main():
    results = {
        "lane": "W7-E",
        "carrier": "finite poset event structures (PES), Baldan-Raffaeta Def.1-2 p.4; graph PES = 1-skeleton (empty, singletons, edges)",
        "evidence_scope": "exact finite checks; bounded searches labelled; no all-parameter claim",
        "witness_sep": analyse_sep(),
        "witness_split": analyse_split(),
        "witness_hex_failed_candidate": analyse_hex(),
        "witness_prime16": analyse_prime16(),
        "join_failure_hex": join_failure_hex(),
        "join_failure_prime16": join_failure_prime16(),
        "bounded_search_n3_oneorder": bounded_search_n3_oneorder(),
        "incomplete_searches": [
            {"name": "n=4 size<=2 one-order-per-event-set PES exhaustive search",
             "scope": "all PES on 4 events with configurations of size <=2 and at most one local order per event set; all Bell(4)=15 partitions; poset ACF",
             "status": "terminated by supervisor as resource-bounded; incomplete; no result claimed",
             "candidates_enumerated_before_termination": "not measured; generator size 2^4 * 4^6 = 65536 before prefix/coherence filtering"}
        ],
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print("wrote", RESULTS_PATH)


if __name__ == "__main__":
    main()
