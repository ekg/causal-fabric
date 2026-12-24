"""Round-20 lane `round20_composition` — exact primitives.

All arithmetic is exact: Python ``int`` and ``fractions.Fraction`` only.
No floats, no RNG, no clock, no third-party or sibling imports.

Contents
--------
1. Partial maps (histories / admissible continuations with partial domains):
   domain+value equality, agreement where both defined, composition,
   extension order, residuals against a declared admissible set.
2. Finite constraint hypergraphs: running intersection property, join trees,
   acyclicity classes, finite CSP consistency notions, constructive gluing.
3. Serial modular composition: interface types, conversion costs, exact
   min-plus (tropical) shortest-path evaluation of ``K_F(a, b)``.
4. Pareto resource profiles: composition rules, fronts and scalarised bounds.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

# ---------------------------------------------------------------------------
# 1. Partial maps on a finite carrier
#
# A partial map over the carrier ``range(n)`` is a tuple of length ``n`` whose
# entries are values in ``range(m)`` or the sentinel ``UNDEF``.  A partial map
# is a *history* when read as a partial assignment of boundary inputs; it is a
# *continuation* when read as an admissible experiment with partial domain.
# ---------------------------------------------------------------------------

UNDEF = -1


def all_partial_maps(n_domain, n_codomain=0):
    """All partial maps ``[n_domain] -> [n_codomain]`` (undefined allowed)."""
    if n_codomain == 0:
        n_codomain = n_domain
    values = tuple(range(n_codomain)) + (UNDEF,)
    return [tuple(p) for p in product(values, repeat=n_domain)]


def all_total_maps(n_domain, n_codomain=0):
    """All total maps ``[n_domain] -> [n_codomain]``."""
    if n_codomain == 0:
        n_codomain = n_domain
    return [tuple(p) for p in product(range(n_codomain), repeat=n_domain)]


def pm_domain(p):
    """Domain of a partial map as a sorted tuple of points."""
    return tuple(x for x in range(len(p)) if p[x] != UNDEF)


def pm_domain_eq(p, q):
    """Domain equality of two partial maps on the same carrier."""
    return pm_domain(p) == pm_domain(q)


def pm_strong_eq(p, q):
    """Domain plus value equality (the synchronised equality ``==_d``)."""
    return len(p) == len(q) and p == q


def pm_conflict_points(p, q):
    """Points where both partial maps are defined with different values."""
    n = min(len(p), len(q))
    return tuple(
        x for x in range(n) if p[x] != UNDEF and q[x] != UNDEF and p[x] != q[x]
    )


def pm_compatible(p, q):
    """Agreement where both maps are defined (``~``)."""
    return pm_conflict_points(p, q) == ()


def pm_union(p, q):
    """Least upper bound (union) of compatible partial maps, else ``None``."""
    if len(p) != len(q):
        raise ValueError("carrier mismatch")
    if not pm_compatible(p, q):
        return None
    return tuple(p[x] if p[x] != UNDEF else q[x] for x in range(len(p)))


def pm_extends(hi, lo):
    """True iff ``lo`` is a sub-history of ``hi``: ``lo <= hi`` in ``<=_ext``."""
    if len(hi) != len(lo):
        return False
    for x in range(len(lo)):
        if lo[x] != UNDEF and hi[x] != lo[x]:
            return False
    return True


def pm_restrict(p, subset):
    """Restriction of ``p`` to a declared subset of the carrier."""
    keep = set(subset)
    return tuple(p[x] if x in keep else UNDEF for x in range(len(p)))


def pm_compose(g, f):
    """Partial composition ``f o g`` (apply ``g`` first, then ``f``)."""
    out = []
    for x in range(len(g)):
        y = g[x]
        if y == UNDEF or f[y] == UNDEF:
            out.append(UNDEF)
        else:
            out.append(f[y])
    return tuple(out)


def pm_identity(n):
    """Total identity partial map on the carrier ``range(n)``."""
    return tuple(range(n))


def relation_transitive_closure(items, rel):
    """Transitive closure of a reflexive-free boolean relation on ``items``."""
    n = len(items)
    reach = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if rel(items[i], items[j]):
                reach[i][j] = True
    for k in range(n):
        for i in range(n):
            if not reach[i][k]:
                continue
            for j in range(n):
                if reach[k][j]:
                    reach[i][j] = True
    return reach


def relation_violations(items, rel):
    """Reflexivity/symmetry/transitivity violation lists for a relation."""
    n = len(items)
    out = {"reflexivity": [], "symmetry": [], "transitivity": []}
    for i in range(n):
        if not rel(items[i], items[i]):
            out["reflexivity"].append([i])
    for i in range(n):
        for j in range(n):
            if rel(items[i], items[j]) and not rel(items[j], items[i]):
                out["symmetry"].append([i, j])
    for i in range(n):
        for j in range(n):
            if not rel(items[i], items[j]):
                continue
            for k in range(n):
                if rel(items[j], items[k]) and not rel(items[i], items[k]):
                    out["transitivity"].append([i, j, k])
    return out


# ---------------------------------------------------------------------------
# Residuals against a declared admissible continuation set
# ---------------------------------------------------------------------------


def residual(admissible, h):
    """Residual ``Res(h) = {c in admissible : c ~ h}`` as a sorted tuple."""
    return tuple(c for c in admissible if pm_compatible(c, h))


def residual_intersection(admissible, h, h2):
    """Common admissible continuations of two histories."""
    return tuple(
        c
        for c in admissible
        if pm_compatible(c, h) and pm_compatible(c, h2)
    )


def phi(histories, admissible):
    """Galois map ``Phi(H) = {c in admissible : c ~ h for all h in H}``."""
    return tuple(
        c for c in admissible if all(pm_compatible(c, h) for h in histories)
    )


def psi(histories, admissible, x_set):
    """Galois map ``Psi(X) = {h in histories : c ~ h for all c in X}``."""
    return tuple(
        h for h in histories if all(pm_compatible(c, h) for c in x_set)
    )


# ---------------------------------------------------------------------------
# Colouring realised as proper partial colourings
# ---------------------------------------------------------------------------


def graph_adjacency(n_vars, graph_edges):
    adj = {v: set() for v in range(n_vars)}
    for u, v in graph_edges:
        if u != v:
            adj[u].add(v)
            adj[v].add(u)
    return adj


def proper_colorings(n_vars, n_colors, graph_edges):
    """All proper total colourings ``[n_vars] -> [n_colors]``."""
    adj = graph_adjacency(n_vars, graph_edges)
    out = []
    for chi in product(range(n_colors), repeat=n_vars):
        if all(chi[u] != chi[v] for u in range(n_vars) for v in adj[u]):
            out.append(tuple(chi))
    return out


def proper_partial_colorings(n_vars, n_colors, graph_edges):
    """All proper partial colourings (undefined allowed outside the domain)."""
    adj = graph_adjacency(n_vars, graph_edges)
    out = []
    for chi in all_partial_maps(n_vars, n_colors):
        ok = True
        for u in range(n_vars):
            if chi[u] == UNDEF:
                continue
            for v in adj[u]:
                if chi[v] != UNDEF and chi[v] == chi[u]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(tuple(chi))
    return out


# ---------------------------------------------------------------------------
# 2. Finite constraint hypergraphs
#
# A hypergraph on variables ``range(n)`` is a normalised tuple of hyperedges,
# each hyperedge a sorted tuple of variable indices.
# ---------------------------------------------------------------------------


def normalize_edges(edges):
    """Canonical hypergraph: tuple of sorted nonempty edges, sorted."""
    seen = set()
    for e in edges:
        e2 = tuple(sorted(set(e)))
        if e2:
            seen.add(e2)
    return tuple(sorted(seen))


def nonempty_subsets(n):
    out = []
    for r in range(1, n + 1):
        for c in combinations(range(n), r):
            out.append(tuple(c))
    return out


def all_hypergraphs(n_vars, max_edges):
    """All hypergraphs on ``n_vars`` variables with at most ``max_edges``."""
    subs = nonempty_subsets(n_vars)
    out = []
    for k in range(1, max_edges + 1):
        for comb in combinations(subs, k):
            out.append(tuple(sorted(comb)))
    return out


def is_tree(n_nodes, tree_edges):
    """True iff ``tree_edges`` is a spanning tree on ``range(n_nodes)``."""
    if n_nodes <= 1:
        return len(tree_edges) == 0
    if len(tree_edges) != n_nodes - 1:
        return False
    parent = list(range(n_nodes))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in tree_edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        parent[rb] = ra
    return len({find(i) for i in range(n_nodes)}) == 1


def is_running_intersection(edges, tree_edges):
    """Running intersection property of a tree on the hyperedge indices."""
    m = len(edges)
    if m <= 1:
        return not tree_edges
    if not is_tree(m, tree_edges):
        return False
    adj = {i: set() for i in range(m)}
    for a, b in tree_edges:
        adj[a].add(b)
        adj[b].add(a)
    all_vars = sorted({v for e in edges for v in e})
    for v in all_vars:
        holders = [i for i, e in enumerate(edges) if v in e]
        if len(holders) <= 1:
            continue
        holder_set = set(holders)
        seen = {holders[0]}
        stack = [holders[0]]
        while stack:
            a = stack.pop()
            for b in adj[a]:
                if b in holder_set and b not in seen:
                    seen.add(b)
                    stack.append(b)
        if seen != holder_set:
            return False
    return True


def all_trees(n_nodes):
    """All labelled spanning trees on ``range(n_nodes)`` (small ``n`` only)."""
    if n_nodes <= 1:
        return [tuple()]
    pairs = list(combinations(range(n_nodes), 2))
    out = []
    for comb in combinations(pairs, n_nodes - 1):
        if is_tree(n_nodes, comb):
            out.append(tuple(comb))
    return out


def find_join_tree(edges):
    """A join tree (running intersection) for the hypergraph, or ``None``."""
    m = len(edges)
    if m <= 1:
        return tuple()
    for tree in all_trees(m):
        if is_running_intersection(edges, tree):
            return tree
    return None


def is_alpha_acyclic(edges):
    """alpha-acyclicity: the hypergraph admits a join tree."""
    return find_join_tree(edges) is not None


def is_berge_acyclic(edges):
    """Berge-acyclicity: the variable/hyperedge incidence graph is a forest."""
    nodes = {}
    for i, e in enumerate(edges):
        nodes[("e", i)] = len(nodes)
        for v in e:
            nodes[("v", v)] = nodes.get(("v", v), len(nodes))
    # deterministic node ids
    node_ids = {k: idx for idx, k in enumerate(sorted(nodes, key=str))}
    n = len(node_ids)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i, e in enumerate(edges):
        for v in e:
            a = find(node_ids[("e", i)])
            b = find(node_ids[("v", v)])
            if a == b:
                return False
            parent[b] = a
    return True


def primal_graph(edges):
    """Primal graph: variables adjacent iff they co-occur in a hyperedge."""
    vars_ = sorted({v for e in edges for v in e})
    adj = {v: set() for v in vars_}
    for e in edges:
        for u, v in combinations(sorted(set(e)), 2):
            adj[u].add(v)
            adj[v].add(u)
    return adj


def is_chordal_primal(edges):
    """True iff the primal graph is chordal (has a perfect elimination order)."""
    adj = primal_graph(edges)
    verts = sorted(adj)
    if len(verts) <= 3:
        # every graph on at most 3 vertices is chordal
        return True
    for order in _permutations(verts):
        pos = {v: i for i, v in enumerate(order)}
        ok = True
        for i, v in enumerate(order):
            later = [w for w in adj[v] if pos[w] > i]
            for a, b in combinations(later, 2):
                if b not in adj[a]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return True
    return False


def _permutations(seq):
    """Deterministic permutations without importing itertools.permutations."""
    seq = list(seq)
    if len(seq) <= 1:
        yield tuple(seq)
        return
    for i in range(len(seq)):
        rest = seq[:i] + seq[i + 1 :]
        for p in _permutations(rest):
            yield (seq[i],) + p


# ---------------------------------------------------------------------------
# Finite CSP over Boolean domains
#
# A constraint system is (n_vars, edges, relations) where ``relations`` maps
# each hyperedge (sorted tuple of variables) to the *set* of allowed tuples
# (each tuple over the variables in the edge's order).
# ---------------------------------------------------------------------------


def boolean_relation(scope, mask):
    """Relation over ``scope`` (tuple of vars) from a bitmask over 2^|scope|."""
    k = len(scope)
    rel = set()
    for idx, values in enumerate(product((0, 1), repeat=k)):
        if (mask >> idx) & 1:
            rel.add(tuple(values))
    return frozenset(rel)


def all_boolean_binary_relations(scope):
    """All 16 Boolean relations on a two-variable scope."""
    return [boolean_relation(scope, mask) for mask in range(16)]


def project_relation(relation, scope, sub_scope):
    """Projection of a relation onto ``sub_scope`` (ordered tuple)."""
    idx = [scope.index(v) for v in sub_scope]
    return frozenset(tuple(t[i] for i in idx) for t in relation)


def global_solutions(edges, relations, n_vars):
    """All global assignments satisfying every relation (brute force)."""
    out = []
    for vals in product((0, 1), repeat=n_vars):
        ok = True
        for e in edges:
            tup = tuple(vals[v] for v in e)
            if tup not in relations[e]:
                ok = False
                break
        if ok:
            out.append(vals)
    return out


def local_family_exists(edges, relations, tree_edges):
    """Existence of a separator-consistent local family on the given tree."""
    for family in _iterate_local_families(edges, relations):
        if local_family_separator_consistent(edges, family, tree_edges):
            return True
    return False


def all_separator_consistent_families(edges, relations, tree_edges):
    out = []
    for family in _iterate_local_families(edges, relations):
        if local_family_separator_consistent(edges, family, tree_edges):
            out.append(family)
    return out


def _iterate_local_families(edges, relations):
    lists = [sorted(relations[e]) for e in edges]
    for combo in product(*lists):
        yield {edges[i]: combo[i] for i in range(len(edges))}


def local_family_separator_consistent(edges, family, tree_edges):
    for a, b in tree_edges:
        ea, eb = edges[a], edges[b]
        common = tuple(sorted(set(ea) & set(eb)))
        if not common:
            continue
        ta = tuple(family[ea][ea.index(v)] for v in common)
        tb = tuple(family[eb][eb.index(v)] for v in common)
        if ta != tb:
            return False
    return True


def separator_relation_equal(edges, relations, tree_edges):
    """``RelEq``: separator projections are equal (and relations nonempty)."""
    for e in edges:
        if not relations[e]:
            return False
    for a, b in tree_edges:
        ea, eb = edges[a], edges[b]
        common = tuple(sorted(set(ea) & set(eb)))
        if not common:
            continue
        pa = project_relation(relations[ea], ea, common)
        pb = project_relation(relations[eb], eb, common)
        if pa != pb:
            return False
    return True


def separator_relation_nonempty(edges, relations, tree_edges):
    """``SepNonempty``: separator projections have nonempty intersection."""
    for a, b in tree_edges:
        ea, eb = edges[a], edges[b]
        common = tuple(sorted(set(ea) & set(eb)))
        if not common:
            continue
        pa = project_relation(relations[ea], ea, common)
        pb = project_relation(relations[eb], eb, common)
        if not (pa & pb):
            return False
    return True


def arc_consistent(edges, relations):
    """``AC``: nonempty relations, equal single-variable projections."""
    for e in edges:
        if not relations[e]:
            return False
    for i, ea in enumerate(edges):
        for eb in edges[i + 1 :]:
            for v in set(ea) & set(eb):
                pa = project_relation(relations[ea], ea, (v,))
                pb = project_relation(relations[eb], eb, (v,))
                if pa != pb:
                    return False
    return True


def glue_local_family(edges, tree_edges, family, n_vars):
    """Constructive witness recovery: glue a separator-consistent family.

    Returns the recovered global assignment as a tuple, or ``None`` if the
    family is not separator consistent / the tree violates running
    intersection in a way that makes gluing contradictory.
    """
    if not is_running_intersection(edges, tree_edges):
        return None
    value = {}
    for e in edges:
        t = family[e]
        for idx, v in enumerate(e):
            if v in value and value[v] != t[idx]:
                return None
            value[v] = t[idx]
    return tuple(value.get(v) for v in range(n_vars))


def glue_and_check(edges, relations, tree_edges, family, n_vars):
    """Glue a family and verify the result satisfies every local relation."""
    sigma = glue_local_family(edges, tree_edges, family, n_vars)
    if sigma is None:
        return None
    for e in edges:
        if tuple(sigma[v] for v in e) not in relations[e]:
            return None
    return sigma


# ---------------------------------------------------------------------------
# 3. Serial modular composition: types, conversions, min-plus cost
# ---------------------------------------------------------------------------

INF = None


def mp_add(a, b):
    """Min-plus addition with ``None`` as infinity."""
    if a is None or b is None:
        return None
    return a + b


def mp_min(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return a if a <= b else b


def minplus_closure(types, costs):
    """All-pairs min-plus closure of a directed conversion cost matrix."""
    dist = {}
    for a in types:
        for b in types:
            if a == b:
                dist[(a, b)] = Fraction(0)
            else:
                dist[(a, b)] = costs.get((a, b))
    for c in types:
        for a in types:
            for b in types:
                via = mp_add(dist[(a, c)], dist[(c, b)])
                dist[(a, b)] = mp_min(dist[(a, b)], via)
    return dist


def make_module(name, in_type, out_type, behavior, cost):
    return {
        "name": name,
        "in_type": in_type,
        "out_type": out_type,
        "behavior": tuple(behavior),
        "cost": Fraction(cost),
    }


def _state_index(carrier_size, types):
    pms = all_partial_maps(carrier_size)
    states = []
    for p in pms:
        for t in types:
            states.append((p, t))
    return states, {s: i for i, s in enumerate(states)}


def build_minplus_graph(carrier_size, types, conv_closure, library):
    """Nodes ``(behavior, wire_type)``; edges are conversions and modules."""
    states, index = _state_index(carrier_size, types)
    n = len(states)
    edges = [[] for _ in range(n)]
    for i, (p, t) in enumerate(states):
        for s in types:
            w = conv_closure[(t, s)]
            if w is not None:
                edges[i].append((index[(p, s)], w, ("conv", t, s)))
        for m in library:
            newp = pm_compose(p, m["behavior"])
            cost = mp_add(conv_closure[(t, m["in_type"])], m["cost"])
            if cost is not None:
                edges[i].append(
                    (index[(newp, m["out_type"])], cost, ("module", m["name"]))
                )
    return states, index, edges


def all_pairs_minplus(n_nodes, edges):
    """Bellman-Ford style all-pairs min-plus shortest paths (exact Fractions)."""
    dist = [[None] * n_nodes for _ in range(n_nodes)]
    for s in range(n_nodes):
        dist[s][s] = Fraction(0)
        for _ in range(n_nodes - 1):
            changed = False
            for u in range(n_nodes):
                du = dist[s][u]
                if du is None:
                    continue
                for v, w, _label in edges[u]:
                    cand = du + w
                    if dist[s][v] is None or cand < dist[s][v]:
                        dist[s][v] = cand
                        changed = True
            if not changed:
                break
    return dist


def compute_K_table(carrier_size, types, conv_closure, library):
    """Exact ``K_F(a, b)`` for every partial-map behavior and every boundary.

    ``K_F(a, b)`` is the minimum total cost of a serial chain of declared
    atomic modules and conversions that realizes the logical partial map
    ``F`` with input boundary type ``a`` and output boundary type ``b``.
    """
    states, index, edges = build_minplus_graph(
        carrier_size, types, conv_closure, library
    )
    dist = all_pairs_minplus(len(states), edges)
    id_map = pm_identity(carrier_size)
    table = {}
    for F in all_partial_maps(carrier_size):
        for a in types:
            src = index[(id_map, a)]
            for b in types:
                dst = index[(F, b)]
                table[(F, a, b)] = dist[src][dst]
    return table, states, index, edges


def optimal_behavior_paths(carrier_size, types, conv_closure, library, target, a, b):
    """Return one optimal path (labels) realizing ``target`` from ``a`` to ``b``."""
    states, index, edges = build_minplus_graph(
        carrier_size, types, conv_closure, library
    )
    src = index[(pm_identity(carrier_size), a)]
    dst = index[(target, b)]
    n = len(states)
    dist = [None] * n
    prev = [None] * n
    dist[src] = Fraction(0)
    for _ in range(n - 1):
        changed = False
        for u in range(n):
            if dist[u] is None:
                continue
            for v, w, label in edges[u]:
                cand = dist[u] + w
                if dist[v] is None or cand < dist[v]:
                    dist[v] = cand
                    prev[v] = (u, label, w)
                    changed = True
        if not changed:
            break
    if dist[dst] is None:
        return None, None
    path = []
    cur = dst
    while cur != src:
        u, label, w = prev[cur]
        path.append((label, states[cur][0], states[cur][1], w))
        cur = u
    path.reverse()
    return dist[dst], path


# ---------------------------------------------------------------------------
# 4. Pareto resource profiles
# ---------------------------------------------------------------------------


def pareto_front(points):
    """Minimal antichain of a finite set of integer coordinate tuples."""
    pts = sorted(set(tuple(p) for p in points))
    front = []
    for p in pts:
        dominated = False
        for q in pts:
            if q == p:
                continue
            if len(q) == len(p) and all(q[i] <= p[i] for i in range(len(p))):
                dominated = True
                break
        if not dominated:
            front.append(p)
    return tuple(front)


def pareto_dominates(p, q):
    """True iff ``p <= q`` componentwise with at least one strict inequality."""
    return all(a <= b for a, b in zip(p, q)) and any(a < b for a, b in zip(p, q))


def rule_serial_reuse(p, q):
    """Sequential composition with state reuse: depth adds, space is max."""
    return (p[0] + q[0], max(p[1], q[1]))


def rule_parallel(p, q):
    """Parallel composition: depth is max, space adds."""
    return (max(p[0], q[0]), p[1] + q[1])


def rule_additive(p, q):
    """Sequential composition without reuse: both coordinates add."""
    return (p[0] + q[0], p[1] + q[1])


def compose_fronts(front_a, front_b, rule):
    """Pareto front of all rule(p, q) for p in front_a, q in front_b."""
    return pareto_front(rule(p, q) for p in front_a for q in front_b)


def scalarised_min(points, weights):
    """Exact Fraction minimum of ``sum_i weights[i] * points[k][i]``."""
    best = None
    for p in points:
        val = sum((Fraction(weights[i]) * p[i] for i in range(len(p))), Fraction(0))
        if best is None or val < best:
            best = val
    return best
