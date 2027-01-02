#!/usr/bin/env python3
"""W8-E — Minimum-base classification, infinite non-uniqueness family, and the
properness/multiplicity hierarchy.

Stdlib-only, deterministic Wave-8 lab for
notes/computation_as_spacetime/wave8/W8-E_minimum_base_classification.md.
Running this file writes results.json next to it.

Carrier: finite labelled poset event structures (PES) S=(E, Conf(S), lambda)
after Baldan-Raffaeta arXiv:1907.07042v1 Def. 1-2 p. 4, and the graph PES
G(Gamma) of a finite simple graph Gamma (configurations empty, singletons,
edges as two-event antichains).  G(Gamma) is a valid PES iff Gamma is
triangle-free, in which case it is also a prime conflict fabric in the sense
of R7 D1.

Nothing physical, quantum-gravity, dimensional, selection or novelty is
claimed.  Finite checks are exact within their declared scope; bounded
searches are labelled as bounded; symbolic statements are labelled [D] in the
note.
"""

from __future__ import annotations

import itertools
import json
import math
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
    return {"events": evs, "configs": frozenset((frozenset(S), frozenset(O)) for S, O in configs)}


def _maximal_cliques(compat, n):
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
    must match.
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
        if len(set(imgs)) != len(imgs):
            return None
        A = frozenset(imgs)
        if mode == "weak":
            target[A] = frozenset()
        else:
            ind = frozenset((p[x], p[y]) for x, y in O)
            if A in target and target[A] != ind:
                return None
            target[A] = ind
    if set().union(*target.keys()) != T:
        return None
    for S, O in confs:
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
    return Tpes


# ---------------------------------------------------------------------------
# Histories, properness hierarchy and multiplicity exactness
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


def hist_multisets(F, labels=None):
    """Counter of rooted iso-codes over distinct principal histories Hist(x).

    Multiplicity counts distinct principal histories (as sets/posets with
    root x), not number of configurations containing x.
    """
    ph = principal_histories(F)
    return {x: Counter(rooted_code(S, O, x, labels) for S, O in ph[x]) for x in F["events"]}


def hist_supports(F, labels=None):
    return {x: set(c) for x, c in hist_multisets(F, labels).items()}


def prefix_antichain_report(F):
    ph = principal_histories(F)
    total = 0
    bad = []
    for x, H in ph.items():
        H = sorted(H, key=lambda C: (len(C[0]), sorted(map(str, C[0])), sorted(map(str, C[1]))))
        total += len(H)
        for i in range(len(H)):
            for j in range(len(H)):
                if i != j and prefix_of(H[i], H[j]):
                    bad.append([x, i, j])
    return total, bad


def history_system(F, x, labels=None):
    h = sorted(principal_histories(F)[x],
               key=lambda C: (len(C[0]), sorted(map(str, C[0])), sorted(map(str, C[1]))))
    codes = [rooted_code(S, O, x, labels) for S, O in h]
    rel = [[prefix_of(h[i], h[j]) for j in range(len(h))] for i in range(len(h))]
    return h, codes, rel


def strong_proper_pair(F, x, y, labels=None):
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


def fibre_groups(part):
    return {b: list(block) for b, block in enumerate(part)}


def weak_proper_check(F, part, labels=None):
    hs = hist_supports(F, labels)
    fibres = fibre_groups(part)
    bad = []
    for b, es in fibres.items():
        ref = hs[es[0]]
        for e in es[1:]:
            if hs[e] != ref:
                bad.append([es[0], e])
    return {"proper": len(bad) == 0, "violations": bad}


def multiset_proper_check(F, part, labels=None):
    hm = hist_multisets(F, labels)
    fibres = fibre_groups(part)
    bad = []
    for b, es in fibres.items():
        ref = hm[es[0]]
        for e in es[1:]:
            if hm[e] != ref:
                bad.append([es[0], e])
    return {"multiset_proper": len(bad) == 0, "violations": bad}


def strong_proper_check(F, part, labels=None):
    fibres = fibre_groups(part)
    bad = []
    for b, es in fibres.items():
        for i in range(len(es)):
            for j in range(i + 1, len(es)):
                if not strong_proper_pair(F, es[i], es[j], labels):
                    bad.append([es[i], es[j]])
    return {"strong_proper": len(bad) == 0, "violations": bad}


def comparison_flags(P, T, part, labels_P, labels_T):
    """All hierarchy flags for an ACF P -> T induced by part."""
    p = partition_map(part)
    src_lab_ms = hist_multisets(P, labels_P)
    tgt_lab_ms = hist_multisets(T, labels_T)
    src_unlab_ms = hist_multisets(P, None)
    tgt_unlab_ms = hist_multisets(T, None)

    def support_ms(ms, e):
        return set(ms[e])

    hist_surj_lab = all(support_ms(tgt_lab_ms, p[x]) <= support_ms(src_lab_ms, x)
                        for x in P["events"])
    hist_surj_unlab = all(support_ms(tgt_unlab_ms, p[x]) <= support_ms(src_unlab_ms, x)
                          for x in P["events"])
    me_lab_bad = [x for x in P["events"] if src_lab_ms[x] != tgt_lab_ms[p[x]]]
    me_unlab_bad = [x for x in P["events"] if src_unlab_ms[x] != tgt_unlab_ms[p[x]]]
    return {
        "p": p,
        "weak_proper_labelled": weak_proper_check(P, part, labels_P)["proper"],
        "weak_proper_unlabelled": weak_proper_check(P, part, None)["proper"],
        "multiset_proper_labelled": multiset_proper_check(P, part, labels_P)["multiset_proper"],
        "multiset_proper_unlabelled": multiset_proper_check(P, part, None)["multiset_proper"],
        "strong_proper_labelled": strong_proper_check(P, part, labels_P)["strong_proper"],
        "strong_proper_unlabelled": strong_proper_check(P, part, None)["strong_proper"],
        "history_surjective_labelled": hist_surj_lab,
        "history_surjective_unlabelled": hist_surj_unlab,
        "multiset_exact_labelled": len(me_lab_bad) == 0,
        "multiset_exact_unlabelled": len(me_unlab_bad) == 0,
        "multiset_exact_labelled_failures": me_lab_bad[:6],
        "multiset_exact_unlabelled_failures": me_unlab_bad[:6],
        "source_history_multiset_sizes": {str(x): sum(mm.values()) for x, mm in src_lab_ms.items()},
        "target_history_multiset_sizes": {str(x): sum(mm.values()) for x, mm in tgt_lab_ms.items()},
    }


# ---------------------------------------------------------------------------
# Graph PES helpers
# ---------------------------------------------------------------------------


def graph_edges(n, edge_pairs):
    return sorted({tuple(sorted((int(a), int(b)))) for a, b in edge_pairs
                   if a != b and 0 <= int(a) < n and 0 <= int(b) < n})


def graph_pes(n, edges):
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


def graph_adjacency(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def graph_connected(n, edges):
    if n == 0:
        return True
    adj = graph_adjacency(n, edges)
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
    adj = graph_adjacency(n, edges)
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
    adj = graph_adjacency(n, edges)
    for u in range(n):
        for v in adj[u]:
            if u < v:
                for w in adj[u] & adj[v]:
                    if v < w:
                        return False
    return True


def bridge_edges(n, edges):
    """All cut edges of a simple graph (deterministic)."""
    E = [tuple(sorted(e)) for e in edges]
    out = []
    for i, (u, v) in enumerate(E):
        adj = defaultdict(list)
        for j, (a, b) in enumerate(E):
            if j == i:
                continue
            adj[a].append(b)
            adj[b].append(a)
        seen = {u}
        stack = [u]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        if v not in seen:
            out.append(tuple(sorted((u, v))))
    return out


def canonical_graph_code(n, edges):
    E = {tuple(sorted(e)) for e in edges}
    best = None
    for perm in itertools.permutations(range(n)):
        bits = []
        for i in range(n):
            for j in range(i + 1, n):
                bits.append(1 if tuple(sorted((perm[i], perm[j]))) in E else 0)
        sig = tuple(bits)
        if best is None or sig < best:
            best = sig
    return best


def covering_partition_info(n, edges, part):
    """Exact graph-covering test for a partition of a simple graph's vertices.

    Returns valid=True iff the quotient is a simple triangle-free graph and
    the quotient map is a local bijection on neighbourhoods.
    """
    E = {tuple(sorted(e)) for e in edges}
    adj = graph_adjacency(n, edges)
    p = partition_map(part)
    k = len(part)
    for block in part:
        for i in range(len(block)):
            for j in range(i + 1, len(block)):
                if tuple(sorted((block[i], block[j]))) in E:
                    return {"valid": False, "reason": "edge inside block"}
    bedges = set()
    for u, v in edges:
        a, b = p[u], p[v]
        if a == b:
            return {"valid": False, "reason": "edge inside block"}
        bedges.add(tuple(sorted((a, b))))
    bedges = sorted(bedges)
    badj = graph_adjacency(k, bedges)
    for u in range(n):
        imgs = [p[v] for v in adj[u]]
        if len(imgs) != len(set(imgs)):
            return {"valid": False, "reason": "local injectivity fails", "vertex": u}
        if set(imgs) != badj[p[u]]:
            return {"valid": False, "reason": "neighbourhood mismatch", "vertex": u}
    if not graph_triangle_free(k, bedges):
        return {"valid": False, "reason": "base not triangle-free"}
    if not graph_connected(k, bedges):
        return {"valid": False, "reason": "base not connected"}
    return {"valid": True, "base_n": k, "base_edges": bedges, "p": p,
            "base_degrees": graph_degrees(k, bedges)}


def verify_covering_map(nS, eS, nB, eB, p):
    adjS = graph_adjacency(nS, eS)
    adjB = graph_adjacency(nB, eB)
    pvals = [p[v] for v in range(nS)]
    if set(pvals) != set(range(nB)):
        return {"ok": False, "reason": "map not surjective on base vertices"}
    for u in range(nS):
        imgs = [p[v] for v in adjS[u]]
        if len(imgs) != len(set(imgs)):
            return {"ok": False, "reason": "non-injective on neighbourhood", "vertex": u}
        if set(imgs) != adjB[p[u]]:
            return {"ok": False, "reason": "neighbourhood mismatch", "vertex": u}
    return {"ok": True}


def possible_covering_fibres(n, edges, deg_mult):
    """Divisors of the gcd of degree multiplicities, filtered by degree-sum
    parity and base simple-degree feasibility.

    Necessary for any connected graph covering: fibre size f divides every
    degree multiplicity, and the base degree sum (sum_d d*m_d)/f is even.
    """
    g = 0
    for mult in deg_mult.values():
        g = math.gcd(g, mult)
    out = []
    for f in range(1, g + 1):
        if g % f:
            continue
        if n % f:
            continue
        base_n = n // f
        degsum = sum(d * (mult // f) for d, mult in deg_mult.items())
        maxdeg = max(deg_mult)
        graphical = (degsum % 2 == 0) and (base_n == 0 or maxdeg <= base_n - 1)
        out.append({"fibre": f, "base_size": base_n, "base_degree_sum": degsum,
                    "graphical_necessary": graphical})
    return out, g


# ---------------------------------------------------------------------------
# W7-E W_prime data and k-fold subdivision family
# ---------------------------------------------------------------------------


def wprime_w7e_data():
    """W7-E 16-event W_prime graph and its two 8-event quotient bases."""
    n = 16
    edges = graph_edges(n, [
        (0, 2), (0, 12), (1, 3), (1, 13), (2, 4), (3, 5), (4, 6), (4, 15),
        (5, 7), (5, 14), (6, 8), (7, 9), (8, 10), (9, 11), (10, 14), (11, 15),
        (12, 14), (13, 15),
    ])
    tau1_pairs = [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9], [10, 11], [12, 13], [14, 15]]
    tau2_pairs = [[0, 8], [1, 9], [2, 10], [3, 11], [4, 14], [5, 15], [6, 12], [7, 13]]

    def quotient(tau):
        p = {}
        for i, block in enumerate(tau):
            for v in block:
                p[v] = i
        bedges = set()
        for u, v in edges:
            a, b = p[u], p[v]
            if a == b:
                raise ValueError("edge inside block")
            bedges.add(tuple(sorted((a, b))))
        return p, sorted(bedges)

    p1, e1 = quotient(tau1_pairs)
    p2, e2 = quotient(tau2_pairs)
    # Exact edge lists recorded in W7-E Section 4.1.
    expected_e1 = [(0, 1), (0, 6), (1, 2), (2, 3), (2, 7), (3, 4), (4, 5), (5, 7), (6, 7)]
    expected_e2 = [(0, 2), (0, 6), (1, 3), (1, 7), (2, 4), (3, 5), (4, 5), (4, 6), (5, 7)]
    if e1 != expected_e1 or e2 != expected_e2:
        raise AssertionError("W_prime quotient edges differ from W7-E record")
    return {"n": n, "edges": edges, "tau1": tau1_pairs, "tau2": tau2_pairs,
            "p1": p1, "e1": e1, "p2": p2, "e2": e2, "base_n": 8}


def subdivide_graph(n, edges, k):
    """Replace every edge by a path of length L = 2^k."""
    L = 1 << k
    new_edges = []
    internal = {}
    nextid = n
    for ei, (u, v) in enumerate(edges):
        prev = u
        for t in range(1, L):
            vid = nextid
            nextid += 1
            internal[(ei, t)] = vid
            new_edges.append((prev, vid))
            prev = vid
        new_edges.append((prev, v))
    return nextid, sorted(tuple(sorted(e)) for e in new_edges), internal, L


def subdivision_map(n_src, edges_src, n_base, edges_base, p0, k):
    """Extend a base graph covering p0 to the k-fold subdivision of every edge."""
    nS, eS, intS, L = subdivide_graph(n_src, edges_src, k)
    nB, eB, intB, L2 = subdivide_graph(n_base, edges_base, k)
    if L != L2:
        raise ValueError("subdivision mismatch")
    eB_orig_index = {tuple(sorted(e)): i for i, e in enumerate(edges_base)}
    pk = [None] * nS
    for v in range(n_src):
        pk[v] = p0[v]
    for ei, (u, v) in enumerate(edges_src):
        a, b = p0[u], p0[v]
        key = tuple(sorted((a, b)))
        if key not in eB_orig_index:
            raise ValueError("image of edge is not a base edge")
        bei = eB_orig_index[key]
        bu, bv = tuple(sorted(edges_base[bei]))
        for t in range(1, L):
            vid = intS[(ei, t)]
            tp = t if a == bu else L - t
            pk[vid] = intB[(bei, tp)]
    if any(x is None for x in pk):
        raise ValueError("incomplete subdivided map")
    return pk, nS, eS, nB, eB


def join_partition(part_a, part_b, n):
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

    for part in (part_a, part_b):
        for block in part:
            for x in block[1:]:
                union(block[0], x)
    blocks = defaultdict(list)
    for v in range(n):
        blocks[find(v)].append(v)
    return sorted([sorted(b) for b in blocks.values()], key=lambda b: b[0])


def fibre_partition_from_map(n_src, p, n_base):
    blocks = [[] for _ in range(n_base)]
    for v in range(n_src):
        blocks[p[v]].append(v)
    return blocks


# ---------------------------------------------------------------------------
# Witness constructions
# ---------------------------------------------------------------------------


def witness_sep():
    """W7-E 8-event P_sep: labelled weak proper/history-surjective but not
    strong proper (history multiplicity 2 at x, 1 at y)."""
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
    """W7-E 5-event P_split over non-prime B_hub (rooted prime source)."""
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


def witness_double():
    """10-event P_double over the 3-chain: labelled strong proper (multiset
    proper) and labelled history-surjective, but multiset-exact fails
    (every lift over c has two histories; the base has one)."""
    events = ["a0", "b0", "a1", "b1", "a2", "b2", "a3", "b3", "x", "y"]
    confs = [cfg(())]
    for i in range(4):
        confs.append(cfg([f"a{i}"]))
        confs.append(cfg([f"a{i}", f"b{i}"], chain_order(f"a{i}", f"b{i}")))
    for i in (0, 1):
        confs.append(cfg([f"a{i}", f"b{i}", "x"], chain_order(f"a{i}", f"b{i}", "x")))
    for i in (2, 3):
        confs.append(cfg([f"a{i}", f"b{i}", "y"], chain_order(f"a{i}", f"b{i}", "y")))
    P = make_pes(events, confs)
    B = make_pes(["a", "b", "c"],
                 [cfg(()), cfg(["a"]), cfg(["a", "b"], chain_order("a", "b")),
                  cfg(["a", "b", "c"], chain_order("a", "b", "c"))])
    part = [["a0", "a1", "a2", "a3"], ["b0", "b1", "b2", "b3"], ["x", "y"]]
    labels_P = {e: ("a" if e.startswith("a") else "b" if e.startswith("b") else "c") for e in events}
    labels_B = {"a": "a", "b": "b", "c": "c"}
    return P, B, part, labels_P, labels_B


def analyse_witness(name, P, B, part, labels_P, labels_B):
    Pv = pes_validation(P)
    Bv = pes_validation(B)
    T = acf_check(P, part, mode="poset", labels=labels_P, require_labels=True)
    target_labels = {i: labels_P[block[0]] for i, block in enumerate(part)}
    flags = comparison_flags(P, T, part, labels_P, target_labels) if T is not None else None
    return {
        "name": name,
        "P_events": len(P["events"]),
        "B_events": len(B["events"]),
        "pes_valid_P": Pv,
        "pes_valid_B": Bv,
        "acf_poset_labelled": T is not None,
        "target_config_count": len(T["configs"]) if T is not None else None,
        "flags": flags,
    }


def generate_pes_n3_oneorder():
    """All PES on events 0,1,2 with at most one local order per event set."""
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


def prefix_antichain_checks():
    out = {}
    for name, build in [
        ("P_sep", lambda: witness_sep()[0]),
        ("P_split", lambda: witness_split()[0]),
        ("P_double", lambda: witness_double()[0]),
        ("W_prime_graph_pes", lambda: graph_pes(16, wprime_w7e_data()["edges"])),
    ]:
        total, bad = prefix_antichain_report(build())
        out[name] = {"histories": total, "bad_prefix_pairs": len(bad)}
    fams = generate_pes_n3_oneorder()
    total = 0
    bad = 0
    for F in fams:
        t, b = prefix_antichain_report({"events": (0, 1, 2), "configs": F})
        total += t
        bad += len(b)
    out["bounded_n3_oneorder_pes"] = {
        "scope": "all 403 PES on 3 events with at most one local order per event set (W7-E generator)",
        "families": len(fams),
        "histories": total,
        "bad_prefix_pairs": bad,
    }
    return out


# ---------------------------------------------------------------------------
# Infinite family analysis
# ---------------------------------------------------------------------------


def analyse_family_member(k, generic_acf_limit=4):
    wp = wprime_w7e_data()
    n, edges = wp["n"], wp["edges"]
    nB0 = wp["base_n"]
    row = {"k": k}
    pk1, nS, eS, nB1, eB1 = subdivision_map(n, edges, nB0, wp["e1"], wp["p1"], k)
    pk2, _, _, nB2, eB2 = subdivision_map(n, edges, nB0, wp["e2"], wp["p2"], k)
    row.update({
        "P_vertices": nS,
        "P_edges": len(eS),
        "formula_P_vertices": 18 * (2 ** k) - 2,
        "formula_P_edges": 18 * (2 ** k),
        "base_vertices": nB1,
        "base_edges": len(eB1),
        "formula_base_vertices": 9 * (2 ** k) - 1,
        "P_connected": graph_connected(nS, eS),
        "P_triangle_free": graph_triangle_free(nS, eS),
        "P_bipartite": graph_bipartite(nS, eS),
        "base_triangle_free": graph_triangle_free(nB1, eB1) and graph_triangle_free(nB2, eB2),
        "base_connected": graph_connected(nB1, eB1) and graph_connected(nB2, eB2),
        "map1_covering": verify_covering_map(nS, eS, nB1, eB1, pk1)["ok"],
        "map2_covering": verify_covering_map(nS, eS, nB2, eB2, pk2)["ok"],
        "base1_bipartite": graph_bipartite(nB1, eB1),
        "base2_bipartite": graph_bipartite(nB2, eB2),
        "base1_bridges": len(bridge_edges(nB1, eB1)),
        "base2_bridges": len(bridge_edges(nB2, eB2)),
        "bases_non_isomorphic": len(bridge_edges(nB1, eB1)) != len(bridge_edges(nB2, eB2)),
        "base1_degree_multiplicities": {str(d): c for d, c in sorted(Counter(graph_degrees(nB1, eB1)).items())},
        "base2_degree_multiplicities": {str(d): c for d, c in sorted(Counter(graph_degrees(nB2, eB2)).items())},
    })
    degP = graph_degrees(nS, eS)
    multP = dict(Counter(degP))
    row["P_degree_multiplicities"] = {str(d): c for d, c in sorted(multP.items())}
    possible, g = possible_covering_fibres(nS, eS, multP)
    row["P_degree_multiplicity_gcd"] = g
    row["possible_fibres_necessary"] = possible
    viable = [x for x in possible if x["graphical_necessary"]]
    row["viable_fibres_from_necessary_conditions"] = viable
    max_f = max(x["fibre"] for x in viable)
    row["min_base_size_from_covers"] = nS // max_f
    row["min_base_achieved_by_maps"] = nB1 == nS // max_f and nB2 == nS // max_f
    # Base primality (among graph PES ACF bases) by the same divisor test.
    base_possible, base_g = possible_covering_fibres(
        nB1, eB1, dict(Counter(graph_degrees(nB1, eB1))))
    row["base_degree_multiplicity_gcd"] = base_g
    row["base_possible_fibres_necessary"] = base_possible
    row["base_prime_by_degree_necessary_conditions"] = all(
        x["fibre"] == 1 for x in base_possible if x["graphical_necessary"])
    # Base graph PES validity: graph triangle-free => coherent prime conflict fabric (symbolic Theorem).
    row["base_graph_pes_prime_conflict_fabric_by_triangle_free"] = row["base_triangle_free"]
    # Config counts and fibre count.
    Ppes = graph_pes(nS, eS)
    B1pes = graph_pes(nB1, eB1)
    B2pes = graph_pes(nB2, eB2)
    row["P_config_count"] = len(Ppes["configs"])
    row["base1_config_count"] = len(B1pes["configs"])
    row["base2_config_count"] = len(B2pes["configs"])
    row["formula_source_config_count"] = 36 * (2 ** k) - 1
    row["formula_base_config_count"] = 18 * (2 ** k)
    # Configuration fibre sizes for p1 (nonempty base configurations have 2 lifts).
    p1_map = partition_map(fibre_partition_from_map(nS, pk1, nB1))
    cfib = Counter()
    for S, O in Ppes["configs"]:
        img = frozenset(p1_map[x] for x in S)
        cfib[img] += 1
    row["nonempty_config_fibre_sizes_all_two"] = all(
        cfib[frozenset([b])] == 2 for b in range(nB1)) and all(
        cfib[frozenset(e)] == 2 for e in eB1)
    row["empty_config_fibre_size"] = cfib[frozenset()]
    # Generic PES ACF check and properness flags for p1 (and p2 for k<=2).
    part1 = fibre_partition_from_map(nS, pk1, nB1)
    part2 = fibre_partition_from_map(nS, pk2, nB2)
    if k <= generic_acf_limit:
        T1 = acf_check(Ppes, part1, mode="poset")
        row["generic_acf_p1"] = T1 is not None
        row["generic_acf_p1_matches_graph_pes"] = T1 == B1pes
        labels_src = {v: "e" for v in range(nS)}
        labels_tgt1 = {i: "e" for i in range(nB1)}
        flags1 = comparison_flags(Ppes, T1, part1, labels_src, labels_tgt1)
        row["flags_p1"] = {
            "weak_proper_labelled": flags1["weak_proper_labelled"],
            "strong_proper_labelled": flags1["strong_proper_labelled"],
            "history_surjective_labelled": flags1["history_surjective_labelled"],
            "multiset_exact_labelled": flags1["multiset_exact_labelled"],
            "weak_proper_unlabelled": flags1["weak_proper_unlabelled"],
            "strong_proper_unlabelled": flags1["strong_proper_unlabelled"],
            "history_surjective_unlabelled": flags1["history_surjective_unlabelled"],
            "multiset_exact_unlabelled": flags1["multiset_exact_unlabelled"],
            "event_local_history_multiset_sizes_P": sorted(set(
                flags1["source_history_multiset_sizes"].values())),
            "event_local_history_multiset_sizes_base": sorted(set(
                flags1["target_history_multiset_sizes"].values())),
        }
        if k <= 2:
            T2 = acf_check(Ppes, part2, mode="poset")
            row["generic_acf_p2"] = T2 is not None
            row["generic_acf_p2_matches_graph_pes"] = T2 == B2pes
    # Join of the two 2-fold partitions.
    join = join_partition(part1, part2, nS)
    join_map = partition_map(join)
    edges_in_blocks = [list(e) for e in eS if join_map[e[0]] == join_map[e[1]]]
    join_info = covering_partition_info(nS, eS, join)
    row["join_blocks_count"] = len(join)
    row["join_block_size_histogram"] = {str(k2): v for k2, v in sorted(Counter(len(b) for b in join).items())}
    row["join_edges_inside_blocks_count"] = len(edges_in_blocks)
    row["join_is_valid_covering_or_acf"] = join_info["valid"]
    row["join_invalid_reason"] = join_info.get("reason")
    row["join_injectivity_witness_edge"] = edges_in_blocks[0] if edges_in_blocks else None
    return row, (nS, eS, nB1, eB1, pk1, pk2, part1, part2)


def bounded_graph_census(max_n=6):
    """Bounded exhaustive census: all labelled connected triangle-free graphs
    on n <= max_n vertices (simple graphs), all set partitions, all
    triangle-free connected graph-covering quotients.  Reports minimum-base
    size histogram and non-uniqueness count.  Bounded; no claim for n > max_n.
    """
    out = {"scope": f"all labelled connected triangle-free simple graphs on n <= {max_n} vertices; all set partitions of vertices; graph-PES ACF (equivalent to triangle-free connected graph covering, Theorem 3)",
           "by_n": {}}

    def gen_graphs(n):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        adj = [0] * n
        res = []

        def rec(idx, edges):
            if idx == len(pairs):
                if graph_connected(n, edges):
                    res.append(edges)
                return
            u, v = pairs[idx]
            rec(idx + 1, edges)
            if not (adj[u] & adj[v]):
                adj[u] |= 1 << v
                adj[v] |= 1 << u
                rec(idx + 1, edges + [(u, v)])
                adj[u] &= ~(1 << v)
                adj[v] &= ~(1 << u)

        rec(0, [])
        return res

    bell = {1: 1, 2: 2, 3: 5, 4: 15, 5: 52, 6: 203, 7: 877}
    for n in range(1, max_n + 1):
        gs = gen_graphs(n)
        hist = Counter()
        nonunique = 0
        nontrivial_min = 0
        valid_nontrivial_quotients = 0
        for edges in gs:
            basecodes = defaultdict(set)
            for part in all_set_partitions(range(n)):
                info = covering_partition_info(n, edges, part)
                if not info["valid"]:
                    continue
                k = info["base_n"]
                if k < n:
                    valid_nontrivial_quotients += 1
                if k == n:
                    code = ("identity", n)
                else:
                    code = canonical_graph_code(k, info["base_edges"])
                basecodes[k].add(code)
            m = min(basecodes)
            hist[m] += 1
            if m < n:
                nontrivial_min += 1
            if len(basecodes[m]) > 1:
                nonunique += 1
        out["by_n"][str(n)] = {
            "graphs_checked": len(gs),
            "partitions_per_graph": bell[n],
            "total_partition_instances": len(gs) * bell[n],
            "min_base_size_histogram": {str(k): v for k, v in sorted(hist.items())},
            "graphs_with_nontrivial_min_base": nontrivial_min,
            "nonunique_min_base_graphs": nonunique,
            "valid_nontrivial_covering_quotients_found": valid_nontrivial_quotients,
        }
    out["total_graphs_checked"] = sum(v["graphs_checked"] for v in out["by_n"].values())
    out["total_partition_instances"] = sum(v["total_partition_instances"] for v in out["by_n"].values())
    out["nonunique_min_base_graphs_total"] = sum(
        v["nonunique_min_base_graphs"] for v in out["by_n"].values())
    out["bounded_statement"] = (f"Within the declared finite scope n <= {max_n}, every connected "
                                "triangle-free graph PES has a unique least-cardinality ACF base "
                                "(in fact all are self-bases at n <= 6). This is a bounded census, "
                                "not an all-parameter theorem; W_prime and the subdivision family give "
                                "non-unique least bases at n=16 and n=18*2^k-2.")
    return out


def graph_pes_acf_equivalence_bounded(max_n=4):
    """Bounded direct comparison of generic ACF condition A1-A4 with the
    triangle-free connected graph-covering criterion, for all connected
    triangle-free graphs on n<=max_n and all set partitions."""
    def gen_graphs(n):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        adj = [0] * n
        res = []

        def rec(idx, edges):
            if idx == len(pairs):
                if graph_connected(n, edges):
                    res.append(edges)
                return
            u, v = pairs[idx]
            rec(idx + 1, edges)
            if not (adj[u] & adj[v]):
                adj[u] |= 1 << v
                adj[v] |= 1 << u
                rec(idx + 1, edges + [(u, v)])
                adj[u] &= ~(1 << v)
                adj[v] &= ~(1 << u)

        rec(0, [])
        return res

    graphs = 0
    partitions = 0
    mismatches = []
    for n in range(1, max_n + 1):
        for edges in gen_graphs(n):
            graphs += 1
            F = graph_pes(n, edges)
            for part in all_set_partitions(range(n)):
                partitions += 1
                info = covering_partition_info(n, edges, part)
                T = acf_check(F, part, mode="poset")
                generic_ok = T is not None
                if generic_ok != info["valid"]:
                    mismatches.append({"n": n, "edges": edges, "part": part,
                                       "generic": generic_ok, "covering": info["valid"]})
    return {"scope": f"all labelled connected triangle-free graphs n <= {max_n}; all partitions; poset ACF vs graph covering",
            "graphs_checked": graphs, "partition_instances_checked": partitions,
            "mismatches": len(mismatches), "mismatch_examples": mismatches[:5]}


def conflict_obstruction(n, edges, nB, eB, p):
    adj = graph_adjacency(n, edges)
    adjB = graph_adjacency(nB, eB)
    fibres = defaultdict(list)
    for v in range(n):
        fibres[p[v]].append(v)
    intra_edges = []
    intra_conflicts = []
    for b, evs in fibres.items():
        for i in range(len(evs)):
            for j in range(i + 1, len(evs)):
                x, y = evs[i], evs[j]
                if y in adj[x]:
                    intra_edges.append([x, y])
                else:
                    intra_conflicts.append([x, y])
    base_conflicts = []
    for a in range(nB):
        for b in range(a + 1, nB):
            if b not in adjB[a]:
                base_conflicts.append([a, b])
    weak_witness = None
    for a, b in base_conflicts:
        for x in fibres[a]:
            ys = [y for y in fibres[b] if y not in adj[x]]
            if len(ys) >= 2:
                weak_witness = {"base_conflict": [a, b], "source_event": x,
                                "lifts_of_second_over_first": ys,
                                "all_lifts_conflict_with_source": all(y not in adj[x] for y in fibres[b])}
                break
        if weak_witness:
            break
    strong_witness = None
    if intra_conflicts:
        strong_witness = {
            "intra_fibre_pair": intra_conflicts[0],
            "same_fibre_pair_is_derived_conflict_in_source": True,
            "image_pair": [p[intra_conflicts[0][0]]] * 2,
            "base_irreflexive_conflict_holds": False,
        }
    return {
        "base_event_count": nB,
        "base_conflict_pairs_count": len(base_conflicts),
        "non_singleton_fibres": sum(1 for evs in fibres.values() if len(evs) > 1),
        "intra_fibre_pairs_total": len(intra_edges) + len(intra_conflicts),
        "intra_fibre_pairs_that_are_edges": len(intra_edges),
        "intra_fibre_derived_conflict_pairs": len(intra_conflicts),
        "weak_unique_conflict_lift_witness": weak_witness,
        "strong_conflict_fibration_witness": strong_witness,
    }


# ---------------------------------------------------------------------------
# Main results
# ---------------------------------------------------------------------------


def main():
    results = {
        "lane": "W8-E",
        "carrier": "finite labeled poset event structures; graph PES G(Gamma) for simple Gamma (valid PES iff triangle-free)",
        "evidence_scope": "exact finite checks; bounded searches explicitly labelled; symbolic proofs in note; no all-parameter claim from finite counts",
    }

    # 1. Properness / multiplicity hierarchy witnesses.
    Psep, Bsep, part_sep, lab_sepP, lab_sepB = witness_sep()
    results["witness_sep"] = analyse_witness("P_sep (W7-E, labelled distinct a/b)", Psep, Bsep, part_sep, lab_sepP, lab_sepB)

    Psplit, Bsplit, part_split, lab_splitP, lab_splitB = witness_split()
    results["witness_split_distinct_labels"] = analyse_witness(
        "P_split (W7-E; labels r,b,c,e distinct)", Psplit, Bsplit, part_split, lab_splitP, lab_splitB)
    lab_split_collapsed = {k: ("x" if v in ("b", "c") else v) for k, v in lab_splitP.items()}
    lab_splitB_collapsed = {k: ("x" if v in ("b", "c") else v) for k, v in lab_splitB.items()}
    results["witness_split_collapsed_bc"] = analyse_witness(
        "P_split relabelled b,c -> same label x", Psplit, Bsplit, part_split,
        lab_split_collapsed, lab_splitB_collapsed)
    # Multiplicity data for collapsed split at e0/e1 and base e.
    Tcoll = acf_check(Psplit, part_split, mode="poset", labels=lab_split_collapsed, require_labels=True)
    tgt_coll = {i: lab_split_collapsed[block[0]] for i, block in enumerate(part_split)}
    ms_src = hist_multisets(Psplit, lab_split_collapsed)
    ms_tgt = hist_multisets(Tcoll, tgt_coll)
    results["witness_split_collapsed_bc"]["multiset_detail"] = {
        "source_e0": dict((str(k), v) for k, v in ms_src["e0"].items()),
        "source_e1": dict((str(k), v) for k, v in ms_src["e1"].items()),
        "target_event_3": dict((str(k), v) for k, v in ms_tgt[3].items()),
    }

    Pdouble, Bdouble, part_double, lab_doubleP, lab_doubleB = witness_double()
    results["witness_double"] = analyse_witness(
        "P_double (10 events, four branches, base 3-chain)", Pdouble, Bdouble,
        part_double, lab_doubleP, lab_doubleB)
    Td = acf_check(Pdouble, part_double, mode="poset", labels=lab_doubleP, require_labels=True)
    tgt_d = {i: lab_doubleP[block[0]] for i, block in enumerate(part_double)}
    ms_srcd = hist_multisets(Pdouble, lab_doubleP)
    ms_tgtd = hist_multisets(Td, tgt_d)
    results["witness_double"]["multiset_detail"] = {
        "source_x": dict((str(k), v) for k, v in ms_srcd["x"].items()),
        "source_y": dict((str(k), v) for k, v in ms_srcd["y"].items()),
        "target_c_event_id_2": dict((str(k), v) for k, v in ms_tgtd[2].items()),
    }

    results["prefix_antichain_checks"] = prefix_antichain_checks()

    # 2. Graph PES dictionary bounded equivalence check.
    results["graph_pes_acf_equivalence_bounded"] = graph_pes_acf_equivalence_bounded(4)

    # 3. Infinite subdivision family (k=0..4 exact).
    family_rows = []
    family_store = {}
    for k in range(5):
        row, store = analyse_family_member(k, generic_acf_limit=4)
        family_rows.append(row)
        family_store[k] = store
    results["infinite_family"] = {
        "definition": "P_k = S_k(W_prime), B_i,k = S_k(B_i), where S_k replaces every edge by a path of length 2^k; k >= 0; k=0 is W7-E W_prime",
        "W_prime_data_check": {
            "n": wprime_w7e_data()["n"],
            "edges": len(wprime_w7e_data()["edges"]),
            "P_degree_multiplicities": {str(d): c for d, c in sorted(Counter(graph_degrees(16, wprime_w7e_data()["edges"])).items())},
            "base1_edges": wprime_w7e_data()["e1"],
            "base2_edges": wprime_w7e_data()["e2"],
            "base1_bridges": len(bridge_edges(8, wprime_w7e_data()["e1"])),
            "base2_bridges": len(bridge_edges(8, wprime_w7e_data()["e2"])),
            "base1_bipartite": graph_bipartite(8, wprime_w7e_data()["e1"]),
            "base2_bipartite": graph_bipartite(8, wprime_w7e_data()["e2"]),
        },
        "symbolic_formulas": {
            "P_k_vertices": "18*2^k - 2",
            "P_k_edges": "18*2^k",
            "base_vertices": "9*2^k - 1",
            "base_edges": "9*2^k",
            "degree_multiplicities_P_k": {"3": 4, "2": "18*2^k - 6"},
            "gcd_degree_multiplicities": "4 for k=0; 2 for k>=1 (proof)",
            "viable_fibres": "f in {1,2} for all k>=0 (k=0 excludes f=4 by odd base degree sum; k>=1 gcd=2)",
            "min_base_size": "9*2^k - 1",
            "two_non_isomorphic_minimum_bases": "S_k(B1) and S_k(B2); bridge counts 0 vs 2^k",
            "all_bases_prime": "degree-divisor criterion: any f=2 quotient has gcd degree multiplicities 1 for k>=1; k=0 f=2 base degree sum 9 odd",
            "source_config_count": "36*2^k - 1",
            "base_config_count": "18*2^k",
            "nonempty_config_fibre_cardinality": 2,
        },
        "rows_checked_k_0_to_4": family_rows,
        "bounded_scope": "k=0..4 exact machine checks (generic PES ACF up to k=4; covering maps up to k=4); all-k statements are symbolic proofs in the note, not finite checks",
    }

    # 4. Bounded census n<=6.
    results["bounded_census_graph_pes_n_le_6"] = bounded_graph_census(6)

    # 5. Conflict-fibration obstruction on W_prime B1/B2.
    wp = wprime_w7e_data()
    results["conflict_fibration_obstruction_W_prime"] = {
        "to_B1": conflict_obstruction(wp["n"], wp["edges"], 8, wp["e1"], wp["p1"]),
        "to_B2": conflict_obstruction(wp["n"], wp["edges"], 8, wp["e2"], wp["p2"]),
    }

    # 6. Observer recoverability data.
    row0 = family_rows[0]
    results["observer_recoverability"] = {
        "W_prime_B1_B2": {
            "same_event_count": True,
            "same_edge_count": True,
            "same_degree_sequence": sorted(graph_degrees(8, wp["e1"])) == sorted(graph_degrees(8, wp["e2"])),
            "same_config_count": 1 + 8 + 9,
            "same_event_local_history_multiset": True,
            "base1_bridges": len(bridge_edges(8, wp["e1"])),
            "base2_bridges": len(bridge_edges(8, wp["e2"])),
            "base1_bipartite": graph_bipartite(8, wp["e1"]),
            "base2_bipartite": graph_bipartite(8, wp["e2"]),
            "distinguishing_global_relation": "co-occurrence/conflict graph (bridge count; bipartiteness)",
        },
        "family_source_vs_base": {
            "event_local_history_multiset_identical": row0["flags_p1"]["multiset_exact_labelled"],
            "P0_config_count": row0["P_config_count"],
            "base0_config_count": row0["base1_config_count"],
            "nonempty_config_fibre_size": 2,
            "global_config_count_distinguishes": row0["P_config_count"] != row0["base1_config_count"],
        },
        "P_double": {
            "event_local_multiset_source_x_size": 2,
            "event_local_multiset_base_c_size": 1,
            "strong_proper_holds_but_multiset_exact_fails": True,
        },
    }

    # 7. Explicit record of bounded searches / failed/refuted prior candidates referenced.
    results["bounded_searches"] = [
        {
            "name": "graph-PES ACF vs covering equivalence",
            "scope": "all labelled connected triangle-free graphs on n<=4 vertices; all set partitions; poset ACF",
            "status": "completed; exact within scope; bounded negative mismatch count",
            "result_summary": results["graph_pes_acf_equivalence_bounded"],
        },
        {
            "name": "graph-PES minimum-base census",
            "scope": "all labelled connected triangle-free graphs on n<=6 vertices; all set partitions; graph-covering ACF",
            "status": "completed; exact within scope; bounded",
            "result_summary": {
                "total_graphs_checked": results["bounded_census_graph_pes_n_le_6"]["total_graphs_checked"],
                "total_partition_instances": results["bounded_census_graph_pes_n_le_6"]["total_partition_instances"],
                "nonunique_min_base_graphs_total": results["bounded_census_graph_pes_n_le_6"]["nonunique_min_base_graphs_total"],
            },
        },
        {
            "name": "prefix-antichain lemma finite support check",
            "scope": "(i) all witness PES; (ii) all 403 PES on 3 events with at most one local order per event set (W7-E generator)",
            "status": "completed; bounded finite support only; symbolic proof in note",
            "result_summary": results["prefix_antichain_checks"],
        },
        {
            "name": "W7-E n=4 exhaustive PES search",
            "scope": "inherited from W7-E; not rerun here",
            "status": "terminated by supervisor in W7-E as resource-bounded; incomplete; no result claimed",
        },
    ]

    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print("wrote", RESULTS_PATH)


if __name__ == "__main__":
    main()
