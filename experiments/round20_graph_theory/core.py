"""Exact four-state collision-set graph theory core.

Domain X = {0,1,2,3}.  A message is a partition of X, equivalently a map
m: X -> A normalized to its image.  A constraint graph H=(V,E) carries one
partition per vertex; the edge constraint for uv in E is that the two
partitions meet in the discrete partition, equivalently their collision sets
of unordered input pairs are disjoint.

All arithmetic in this module is exact Python int arithmetic.  A log2 cost is
represented symbolically by the pair (a, b) meaning a + b*log2(3), since every
class count here is in {1,2,3,4}.  No floats, no randomness, no clock, no
third-party library, no sibling-lane import.
"""

from __future__ import annotations

from collections import deque
from itertools import combinations, permutations, product

DOMAIN = (0, 1, 2, 3)
N = 4
ALL_PAIRS = tuple(tuple(sorted(p)) for p in combinations(DOMAIN, 2))
MATCHINGS = (
    ((0, 1), (2, 3)),
    ((0, 2), (1, 3)),
    ((0, 3), (1, 2)),
)
MIN_COLLISION_BY_Q = {1: 6, 2: 2, 3: 1, 4: 0}


def log2_symbol(q):
    """Exact symbolic log2(q) as (a, b) meaning a + b*log2(3), q in 1..4."""
    if q == 1:
        return (0, 0)
    if q == 2:
        return (1, 0)
    if q == 3:
        return (0, 1)
    if q == 4:
        return (2, 0)
    raise ValueError("class count outside 1..4: %r" % (q,))


def add_log2_symbol(x, y):
    return (x[0] + y[0], x[1] + y[1])


def log2_ge_integer(pair, value):
    """Exact check a + b*log2(3) >= value integer, with b >= 0."""
    a, b = pair
    if b == 0:
        return a >= value
    if a >= value:
        return True
    return pow(3, b) >= (1 << (value - a))


def restricted_growth_strings(n):
    """All set partitions of range(n) as restricted growth strings."""
    out = []

    def rec(i, max_label, cur):
        if i == n:
            out.append(tuple(cur))
            return
        for lab in range(max_label + 2):
            rec(i + 1, max(max_label, lab), cur + [lab])

    rec(0, -1, [])
    return out


def build_states():
    """The 15 partitions of a 4-element set with collision data."""
    states = []
    for idx, rgs in enumerate(restricted_growth_strings(N)):
        block_map = {}
        for point, label in enumerate(rgs):
            block_map.setdefault(label, []).append(point)
        blocks = tuple(tuple(block_map[label]) for label in sorted(block_map))
        q = len(blocks)
        collision_pairs = []
        for block in blocks:
            for pair in combinations(block, 2):
                collision_pairs.append(tuple(sorted(pair)))
        collisions = tuple(sorted(set(collision_pairs)))
        block_sizes = tuple(sorted((len(b) for b in blocks), reverse=True))
        if q == 1:
            kind = "constant"
        elif q == 4:
            kind = "discrete"
        elif q == 2 and block_sizes == (2, 2):
            kind = "balanced_binary"
        elif q == 2:
            kind = "unbalanced_binary"
        else:
            kind = "ternary"
        states.append(
            {
                "index": idx,
                "rgs": rgs,
                "blocks": blocks,
                "block_sizes": block_sizes,
                "q": q,
                "type": kind,
                "collisions": collisions,
                "a": len(collisions),
                "log2_cost": log2_symbol(q),
            }
        )
    return tuple(states)


STATES = build_states()
STATE_COUNT = len(STATES)
COLLISION_SETS = tuple(frozenset(st["collisions"]) for st in STATES)
TYPE_INDICES = {}
for _st in STATES:
    TYPE_INDICES.setdefault(_st["type"], []).append(_st["index"])
TYPE_INDICES = {k: tuple(v) for k, v in sorted(TYPE_INDICES.items())}

COMPAT = tuple(
    tuple(COLLISION_SETS[i].isdisjoint(COLLISION_SETS[j]) for j in range(STATE_COUNT))
    for i in range(STATE_COUNT)
)
COMPAT_MASK = tuple(
    sum(1 << j for j in range(STATE_COUNT) if COMPAT[i][j]) for i in range(STATE_COUNT)
)
ALL_STATE_MASK = (1 << STATE_COUNT) - 1
DISCRETE_INDEX = TYPE_INDICES["discrete"][0]


def apply_permutation_to_state(index, perm):
    """Apply an S4 relabelling of the domain to a state; return new state index."""
    old = STATES[index]
    new_blocks = [tuple(sorted(perm[x] for x in block)) for block in old["blocks"]]
    new_blocks = tuple(sorted(new_blocks))
    # canonical restricted growth string of the relabelled partition
    labels = {}
    rgs = []
    next_label = 0
    for point in range(N):
        for block in new_blocks:
            if point in block:
                if block not in labels:
                    labels[block] = next_label
                    next_label += 1
                rgs.append(labels[block])
                break
    rgs = tuple(rgs)
    for st in STATES:
        if st["rgs"] == rgs:
            return st["index"]
    raise AssertionError("relabelled partition not found")


def s4_orbit_sizes():
    """Orbit sizes of the 15 states under the S4 relabelling action."""
    orbits = []
    seen = set()
    for idx in range(STATE_COUNT):
        if idx in seen:
            continue
        orbit = set()
        for perm in permutations(DOMAIN):
            orbit.add(apply_permutation_to_state(idx, perm))
        seen |= orbit
        orbits.append(
            {
                "seed": idx,
                "type": STATES[idx]["type"],
                "size": len(orbit),
                "members": tuple(sorted(orbit)),
            }
        )
    return tuple(orbits)


def normalize_edges(m, edges):
    out = set()
    for u, v in edges:
        if u == v:
            raise ValueError("loops are outside the simple-graph model")
        if not (0 <= u < m and 0 <= v < m):
            raise ValueError("edge endpoint outside vertex range")
        out.add((min(u, v), max(u, v)))
    return tuple(sorted(out))


def adjacency(m, edges):
    edges = normalize_edges(m, edges)
    adj = [[] for _ in range(m)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    for row in adj:
        row.sort()
    return tuple(tuple(row) for row in adj)


def canonical_graph(m, edges):
    """Canonical edge tuple over all vertex relabellings (small m only)."""
    es = normalize_edges(m, edges)
    if not es:
        return ()
    best = None
    for perm in permutations(range(m)):
        mapped = tuple(
            sorted(tuple(sorted((perm[u], perm[v]))) for u, v in es)
        )
        if best is None or mapped < best:
            best = mapped
    return best


def all_labeled_graphs(m):
    if m == 0:
        return [()]
    possible = tuple(combinations(range(m), 2))
    graphs = []
    for mask in range(1 << len(possible)):
        edges = tuple(possible[i] for i in range(len(possible)) if (mask >> i) & 1)
        graphs.append(edges)
    return graphs


def all_unlabeled_graphs(m):
    """One deterministic representative per isomorphism class on m vertices."""
    reps = {}
    for edges in all_labeled_graphs(m):
        canon = canonical_graph(m, edges)
        if canon not in reps:
            reps[canon] = edges
    return tuple(sorted(reps.values(), key=lambda e: (len(e), e)))


def path_graph(m):
    if m < 1:
        raise ValueError("path needs at least one vertex")
    return normalize_edges(m, [(i, i + 1) for i in range(m - 1)])


def cycle_graph(m):
    if m < 3:
        raise ValueError("simple cycle needs at least three vertices")
    return normalize_edges(m, [(i, (i + 1) % m) for i in range(m)])


def complete_graph(m):
    return normalize_edges(m, list(combinations(range(m), 2)))


def star_graph(leaves):
    m = leaves + 1
    return normalize_edges(m, [(0, i) for i in range(1, m)])


def complete_bipartite(a, b):
    m = a + b
    edges = [(i, a + j) for i in range(a) for j in range(b)]
    return normalize_edges(m, edges)


def disjoint_union(parts):
    """parts is a sequence of (m_i, edges_i); returns (sum m_i, shifted edges)."""
    edges = []
    offset = 0
    total = 0
    for m_i, e_i in parts:
        for u, v in normalize_edges(m_i, e_i):
            edges.append((offset + u, offset + v))
        offset += m_i
        total += m_i
    return total, normalize_edges(total, edges)


def permutation_relabel(m, edges, perm):
    return normalize_edges(m, [(perm[u], perm[v]) for u, v in normalize_edges(m, edges)])


def is_connected(m, edges):
    if m == 0:
        return True
    adj = adjacency(m, edges)
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for u in adj[v]:
            if u not in seen:
                seen.add(u)
                stack.append(u)
    return len(seen) == m


def is_bipartite(m, edges):
    adj = adjacency(m, edges)
    color = [-1] * m
    for start in range(m):
        if color[start] != -1:
            continue
        color[start] = 0
        stack = [start]
        while stack:
            v = stack.pop()
            for u in adj[v]:
                if color[u] == -1:
                    color[u] = 1 - color[v]
                    stack.append(u)
                elif color[u] == color[v]:
                    return False
    return True


def triangle_count(m, edges):
    es = set(normalize_edges(m, edges))
    count = 0
    for a, b, c in combinations(range(m), 3):
        if (
            (min(a, b), max(a, b)) in es
            and (min(a, c), max(a, c)) in es
            and (min(b, c), max(b, c)) in es
        ):
            count += 1
    return count


def girth_exact(m, edges):
    """Length of the shortest cycle, or None when acyclic."""
    adj = adjacency(m, edges)
    best = None
    for start in range(m):
        dist = [-1] * m
        parent = [-1] * m
        dist[start] = 0
        q = deque([start])
        while q:
            v = q.popleft()
            for u in adj[v]:
                if dist[u] == -1:
                    dist[u] = dist[v] + 1
                    parent[u] = v
                    q.append(u)
                elif parent[v] != u:
                    length = dist[v] + dist[u] + 1
                    if best is None or length < best:
                        best = length
    return best


def ball_vertices_within(m, edges, center, radius):
    adj = adjacency(m, edges)
    dist = [-1] * m
    dist[center] = 0
    q = deque([center])
    while q:
        v = q.popleft()
        if dist[v] == radius:
            continue
        for u in adj[v]:
            if dist[u] == -1:
                dist[u] = dist[v] + 1
                q.append(u)
    return tuple(v for v in range(m) if 0 <= dist[v] <= radius)


def induced_ball_is_tree(m, edges, center, radius):
    vertices = ball_vertices_within(m, edges, center, radius)
    vertex_set = set(vertices)
    es = normalize_edges(m, edges)
    induced_edges = [(u, v) for u, v in es if u in vertex_set and v in vertex_set]
    # the ball is connected by construction; it is a tree iff |E| = |V|-1
    return len(induced_edges) == len(vertices) - 1


def independence_number(m, edges):
    """Exact maximum independent set size by branch-and-bound (small m)."""
    if m == 0:
        return 0
    adjmask = [0] * m
    for u, v in normalize_edges(m, edges):
        adjmask[u] |= 1 << v
        adjmask[v] |= 1 << u
    best = 0

    def rec(mask, size):
        nonlocal best
        if size + bin(mask).count("1") <= best:
            return
        if mask == 0:
            if size > best:
                best = size
            return
        low = mask & -mask
        v = low.bit_length() - 1
        rec(mask & ~low & ~adjmask[v], size + 1)
        rec(mask & ~low, size)

    rec((1 << m) - 1, 0)
    return best


def maximum_independent_sets(m, edges):
    """All maximum independent sets (small m only)."""
    adjmask = [0] * m
    for u, v in normalize_edges(m, edges):
        adjmask[u] |= 1 << v
        adjmask[v] |= 1 << u
    best = independence_number(m, edges)
    out = []
    for mask in range(1 << m):
        if bin(mask).count("1") != best:
            continue
        ok = True
        for v in range(m):
            if (mask >> v) & 1 and (adjmask[v] & mask):
                ok = False
                break
        if ok:
            out.append(frozenset(v for v in range(m) if (mask >> v) & 1))
    return out


def equality_condition_three_disjoint_max_independent_sets(m, edges):
    """Equality test for the collision-alpha bound, by exact search (small m)."""
    alpha = independence_number(m, edges)
    mis = maximum_independent_sets(m, edges)
    for i in range(len(mis)):
        for j in range(i + 1, len(mis)):
            if mis[i] & mis[j]:
                continue
            for k in range(j + 1, len(mis)):
                if not (mis[i] & mis[k]) and not (mis[j] & mis[k]):
                    return True, (tuple(sorted(mis[i])), tuple(sorted(mis[j])), tuple(sorted(mis[k])))
    return False, None


def max_matching_size(m, edges):
    """Exact maximum matching size by branch-and-bound (small m)."""
    es = normalize_edges(m, edges)
    best = 0

    def rec(i, used_mask, size):
        nonlocal best
        if size + (len(es) - i) <= best:
            return
        if i == len(es):
            if size > best:
                best = size
            return
        u, v = es[i]
        if not ((used_mask >> u) & 1) and not ((used_mask >> v) & 1):
            rec(i + 1, used_mask | (1 << u) | (1 << v), size + 1)
        rec(i + 1, used_mask, size)

    rec(0, 0, 0)
    return best


def alpha_bound_bits(m, alpha):
    return 2 * m - 3 * alpha


def lb_collision_bits_formula(m, alpha):
    """Exact sharp collision-budget lower-bound bit count."""
    if 3 * alpha <= m:
        return 2 * m - 3 * alpha
    return (3 * (m - alpha) + 1) // 2


def lb_collision_product_formula(m, alpha):
    return 1 << lb_collision_bits_formula(m, alpha)


def collision_budget_dp(m, alpha):
    """Exact integer optimum over q-profiles with sum a_min(q_v) <= 6*alpha.

    Returns the minimum product, the list of attaining count profiles
    (n1,n2,n3,n4), and the number of feasible integer profiles examined.
    """
    best = None
    argmins = []
    feasible = 0
    for n1 in range(m + 1):
        for n2 in range(m - n1 + 1):
            for n3 in range(m - n1 - n2 + 1):
                n4 = m - n1 - n2 - n3
                used = 6 * n1 + 2 * n2 + 1 * n3
                if used > 6 * alpha:
                    continue
                feasible += 1
                prod_val = (2 ** n2) * (3 ** n3) * (4 ** n4)
                if best is None or prod_val < best:
                    best = prod_val
                    argmins = [(n1, n2, n3, n4)]
                elif prod_val == best:
                    argmins.append((n1, n2, n3, n4))
    return best, tuple(argmins), feasible


def constant_discrete_upper_product(m, alpha):
    return 4 ** (m - alpha)


def product_for_assignment(assignment):
    result = 1
    for state in assignment:
        result *= STATES[state]["q"]
    return result


def log2_symbol_for_assignment(assignment):
    total = (0, 0)
    for state in assignment:
        total = add_log2_symbol(total, STATES[state]["log2_cost"])
    return total


def edge_constraints_satisfied(edges, assignment):
    for u, v in edges:
        if not COMPAT[assignment[u]][assignment[v]]:
            return False
    return True


def bruteforce_realizable(m, edges, cap=60000):
    """Enumerate all 15^m assignments exactly (small m only)."""
    edges = normalize_edges(m, edges)
    total = STATE_COUNT ** m
    if total > cap:
        raise ValueError("bruteforce cap exceeded: %d > %d" % (total, cap))
    best = None
    opt = []
    feasible = 0
    for assignment in product(range(STATE_COUNT), repeat=m):
        if not edge_constraints_satisfied(edges, assignment):
            continue
        feasible += 1
        value = product_for_assignment(assignment)
        if best is None or value < best:
            best = value
            opt = [assignment]
        elif value == best:
            opt.append(assignment)
    return {
        "min_product": best,
        "optimal_assignments": tuple(opt),
        "optimal_count": len(opt),
        "feasible_count": feasible,
        "assignments_checked": total,
    }


def _reps_for_s4_invariant_allowed(allowed_states):
    allowed = set(allowed_states)
    reps = []
    for kind in (
        "discrete",
        "ternary",
        "balanced_binary",
        "unbalanced_binary",
        "constant",
    ):
        orbit = set(TYPE_INDICES[kind])
        if orbit <= allowed:
            reps.append(STATES[TYPE_INDICES[kind][0]]["index"])
        elif orbit & allowed:
            return None
    return tuple(sorted(set(reps), key=lambda s: (STATES[s]["q"], s)))


def branch_and_bound_solve(m, edges, allowed_states=None, node_cap=2000000):
    """Exact minimum product by branch-and-bound with admissible lower bound.

    The first vertex is restricted to one representative per S4 orbit when
    allowed_states is S4-invariant (None means all 15 states).
    """
    edges = normalize_edges(m, edges)
    if m == 0:
        return {
            "min_product": 1,
            "assignment": (),
            "nodes": 0,
            "cap_hit": False,
            "lower_bound_used": 4,
        }
    if allowed_states is None:
        allowed = tuple(range(STATE_COUNT))
    else:
        allowed = tuple(sorted(set(allowed_states)))
    allowed_mask = 0
    for s in allowed:
        allowed_mask |= 1 << s
    if allowed_mask == 0:
        return {
            "min_product": None,
            "assignment": None,
            "nodes": 0,
            "cap_hit": False,
            "lower_bound_used": None,
        }
    first_reps = _reps_for_s4_invariant_allowed(allowed)
    use_symmetry = first_reps is not None
    adj = adjacency(m, edges)
    order_v = sorted(range(m), key=lambda v: (-len(adj[v]), v))
    candidates_sorted = sorted(
        allowed, key=lambda s: (STATES[s]["q"], s)
    )
    # all-discrete is always feasible when available and is an exact upper bound 4^m
    if COMPAT[DISCRETE_INDEX][DISCRETE_INDEX] and (allowed_mask >> DISCRETE_INDEX) & 1:
        best_val = 4 ** m
        best_ass = (DISCRETE_INDEX,) * m
        have_upper = True
    else:
        best_val = None
        best_ass = None
        have_upper = False

    ass = [-1] * m
    nodes = [0]
    cap_hit = [False]

    def allowed_state_mask(v):
        mask = allowed_mask
        for u in adj[v]:
            su = ass[u]
            if su != -1:
                mask &= COMPAT_MASK[su]
                if mask == 0:
                    return 0
        return mask

    def lower_bound_unassigned(k):
        rem = order_v[k:]
        mins = []
        for v in rem:
            mask = allowed_state_mask(v)
            if mask == 0:
                return None
            mn = 5
            x = mask
            while x:
                low = x & -x
                s = low.bit_length() - 1
                x -= low
                q = STATES[s]["q"]
                if q < mn:
                    mn = q
                if mn == 1:
                    break
            mins.append(mn)
        idx_map = {v: i for i, v in enumerate(rem)}
        used = [False] * len(rem)
        lb = 1
        for i, v in enumerate(rem):
            if used[i]:
                continue
            partner = None
            for u in adj[v]:
                j = idx_map.get(u)
                if j is not None and not used[j]:
                    partner = j
                    break
            if partner is not None:
                used[i] = True
                used[partner] = True
                pair_min = 4
                prod_min = mins[i] * mins[partner]
                if prod_min > pair_min:
                    pair_min = prod_min
                lb *= pair_min
            else:
                used[i] = True
                lb *= mins[i]
        return lb

    def rec(k, current_product):
        nonlocal best_val, best_ass, have_upper
        nodes[0] += 1
        if nodes[0] > node_cap:
            cap_hit[0] = True
            return
        if best_val is not None and current_product >= best_val:
            return
        if k == m:
            best_val = current_product
            best_ass = tuple(ass)
            have_upper = True
            return
        v = order_v[k]
        if k == 0 and use_symmetry:
            cand = list(first_reps)
        else:
            mask = allowed_state_mask(v)
            cand = [s for s in candidates_sorted if (mask >> s) & 1]
        for s in cand:
            new_product = current_product * STATES[s]["q"]
            if best_val is not None and new_product >= best_val:
                continue
            ass[v] = s
            if k + 1 == m:
                rec(k + 1, new_product)
            else:
                lb = lower_bound_unassigned(k + 1)
                if lb is not None:
                    if best_val is None or new_product * lb < best_val:
                        rec(k + 1, new_product)
            ass[v] = -1
            if cap_hit[0]:
                return

    rec(0, 1)
    if cap_hit[0]:
        return {
            "min_product": None,
            "assignment": None,
            "nodes": nodes[0],
            "cap_hit": True,
            "lower_bound_used": None,
        }
    return {
        "min_product": best_val,
        "assignment": best_ass,
        "nodes": nodes[0],
        "cap_hit": False,
        "lower_bound_used": 4,
    }


def k_colorable(m, edges, k, node_cap=2000000):
    """Exact k-colourability by backtracking with colour-symmetry breaking."""
    edges = normalize_edges(m, edges)
    if m == 0:
        return {"colorable": True, "coloring": (), "nodes": 0, "cap_hit": False}
    adj = adjacency(m, edges)
    order = sorted(range(m), key=lambda v: (-len(adj[v]), v))
    color = [-1] * m
    nodes = [0]
    cap_hit = [False]

    def rec(kk, max_used):
        nodes[0] += 1
        if nodes[0] > node_cap:
            cap_hit[0] = True
            return False
        if kk == m:
            return True
        v = order[kk]
        used_mask = 0
        for u in adj[v]:
            cu = color[u]
            if cu != -1:
                used_mask |= 1 << cu
        upper = max_used + 1
        if upper > k - 1:
            upper = k - 1
        for c in range(upper + 1):
            if (used_mask >> c) & 1:
                continue
            color[v] = c
            next_max = max(max_used, c)
            if rec(kk + 1, next_max):
                return True
            color[v] = -1
            if cap_hit[0]:
                return False
        return False

    ok = rec(0, -1)
    if cap_hit[0]:
        return {
            "colorable": None,
            "coloring": None,
            "nodes": nodes[0],
            "cap_hit": True,
        }
    return {
        "colorable": bool(ok),
        "coloring": tuple(color) if ok else None,
        "nodes": nodes[0],
        "cap_hit": False,
    }


def binary_cap_feasible(m, edges, node_cap=2000000, allow_constant=True):
    """Exact existence of a realization with every class count q <= 2."""
    edges = normalize_edges(m, edges)
    allowed = [
        s
        for s in range(STATE_COUNT)
        if STATES[s]["q"] <= 2
        and (allow_constant or STATES[s]["type"] != "constant")
    ]
    if m == 0:
        return {"feasible": True, "assignment": (), "nodes": 0, "cap_hit": False}
    adj = adjacency(m, edges)
    order = sorted(range(m), key=lambda v: (-len(adj[v]), v))
    candidates = sorted(allowed, key=lambda s: (STATES[s]["q"], s))
    ass = [-1] * m
    nodes = [0]
    cap_hit = [False]

    def rec(k):
        nodes[0] += 1
        if nodes[0] > node_cap:
            cap_hit[0] = True
            return False
        if k == m:
            return True
        v = order[k]
        for s in candidates:
            ok = True
            for u in adj[v]:
                if ass[u] != -1 and not COMPAT[s][ass[u]]:
                    ok = False
                    break
            if ok:
                ass[v] = s
                if rec(k + 1):
                    return True
                ass[v] = -1
                if cap_hit[0]:
                    return False
        return False

    ok = rec(0)
    if cap_hit[0]:
        return {
            "feasible": None,
            "assignment": None,
            "nodes": nodes[0],
            "cap_hit": True,
        }
    return {
        "feasible": bool(ok),
        "assignment": tuple(ass) if ok else None,
        "nodes": nodes[0],
        "cap_hit": False,
    }


def tree_dp_solve(m, edges):
    """Exact minimum product on a forest by rooted tree DP over the 15 states."""
    edges = normalize_edges(m, edges)
    if m == 0:
        return {"min_product": 1, "solution": (), "is_forest": True}
    # cycle check: a forest on m vertices has at most m - components edges
    adj = adjacency(m, edges)
    # detect cycles with DFS colours
    color = [0] * m
    is_forest = [True]

    def dfs_cycle(v, parent):
        color[v] = 1
        for u in adj[v]:
            if u == parent:
                continue
            if color[u] == 1:
                is_forest[0] = False
            elif color[u] == 0:
                dfs_cycle(u, v)
        color[v] = 2

    for v in range(m):
        if color[v] == 0:
            dfs_cycle(v, -1)
    if not is_forest[0]:
        raise ValueError("tree_dp_solve requires a forest")

    seen = [False] * m
    component_products = []
    full_assignment = [-1] * m
    for root in range(m):
        if seen[root]:
            continue
        order = []
        parent = [-1] * m
        stack = [root]
        seen[root] = True
        while stack:
            v = stack.pop()
            order.append(v)
            for u in adj[v]:
                if not seen[u]:
                    seen[u] = True
                    parent[u] = v
                    stack.append(u)
        dp = {}
        choice = {}
        for v in reversed(order):
            dp_v = [0] * STATE_COUNT
            best_child_state = {}
            for s in range(STATE_COUNT):
                prod_val = STATES[s]["q"]
                child_choices = []
                for u in adj[v]:
                    if parent[u] != v:
                        continue
                    best_t = None
                    best_val = None
                    for t in range(STATE_COUNT):
                        if COMPAT[s][t]:
                            val = dp[u][t]
                            if best_val is None or val < best_val:
                                best_val = val
                                best_t = t
                    if best_val is None:
                        raise AssertionError("discrete state should always be compatible")
                    prod_val *= best_val
                    child_choices.append((u, best_t))
                dp_v[s] = prod_val
                best_child_state[s] = child_choices
            dp[v] = dp_v
            choice[v] = best_child_state
        root_best_state = None
        root_best_val = None
        for s in range(STATE_COUNT):
            if root_best_val is None or dp[root][s] < root_best_val:
                root_best_val = dp[root][s]
                root_best_state = s
        component_products.append(root_best_val)
        # reconstruct one optimal assignment for this component
        stack = [(root, root_best_state)]
        while stack:
            v, s = stack.pop()
            full_assignment[v] = s
            for u, t in choice[v][s]:
                stack.append((u, t))
    total = 1
    for val in component_products:
        total *= val
    return {
        "min_product": total,
        "solution": tuple(full_assignment),
        "is_forest": True,
    }


def cycle_dp_solve(m):
    """Exact minimum product on the cycle C_m via fixed-first-state path DP."""
    if m < 3:
        raise ValueError("cycle needs m >= 3")
    best = None
    best_assignment = None
    for s0 in range(STATE_COUNT):
        dp = [None] * STATE_COUNT
        back = [[-1] * STATE_COUNT for _ in range(m)]
        dp[s0] = STATES[s0]["q"]
        for pos in range(1, m):
            nd = [None] * STATE_COUNT
            for t in range(STATE_COUNT):
                best_prev_val = None
                best_prev_state = -1
                for s in range(STATE_COUNT):
                    if dp[s] is None or not COMPAT[s][t]:
                        continue
                    if best_prev_val is None or dp[s] < best_prev_val:
                        best_prev_val = dp[s]
                        best_prev_state = s
                if best_prev_val is not None:
                    nd[t] = best_prev_val * STATES[t]["q"]
                    back[pos][t] = best_prev_state
            dp = nd
        for last in range(STATE_COUNT):
            if dp[last] is None or not COMPAT[last][s0]:
                continue
            if best is None or dp[last] < best:
                best = dp[last]
                ass = [-1] * m
                cur = last
                for pos in range(m - 1, 0, -1):
                    ass[pos] = cur
                    cur = back[pos][cur]
                ass[0] = s0
                best_assignment = tuple(ass)
    return {"min_product": best, "assignment": best_assignment}


def non_discrete_cliques():
    """All cliques in the compatibility graph on the 14 non-discrete states."""
    non_discrete = [i for i in range(STATE_COUNT) if STATES[i]["type"] != "discrete"]
    cliques = []
    for r in range(1, len(non_discrete) + 1):
        for comb in combinations(non_discrete, r):
            if all(COMPAT[a][b] for a, b in combinations(comb, 2)):
                cliques.append(comb)
    return tuple(cliques)


def optimal_complete_graph_product(m):
    """Exact optimum on K_m from all compatibility cliques + repeated discrete."""
    if m == 0:
        return {"min_product": 1, "clique": (), "discrete_copies": 0}
    cliques = non_discrete_cliques()
    best = 4 ** m
    best_data = ((), m)
    for clique in cliques:
        if len(clique) > m:
            continue
        prod_val = 4 ** (m - len(clique))
        for s in clique:
            prod_val *= STATES[s]["q"]
        if prod_val < best:
            best = prod_val
            best_data = (clique, m - len(clique))
    # constants are non-discrete too and included in cliques; check m=1 explicitly
    return {
        "min_product": best,
        "clique": best_data[0],
        "clique_types": tuple(STATES[s]["type"] for s in best_data[0]),
        "discrete_copies": best_data[1],
    }


def mycielski(m, edges):
    """Mycielski construction mu(G): original v_i, shadows u_i, apex w."""
    es = normalize_edges(m, edges)
    new_edges = set(es)
    for u, v in es:
        new_edges.add((min(m + u, v), max(m + u, v)))
        new_edges.add((min(m + v, u), max(m + v, u)))
    apex = 2 * m
    for u in range(m):
        new_edges.add((min(m + u, apex), max(m + u, apex)))
    return 2 * m + 1, tuple(sorted(new_edges))


def row_code(assignment, columns):
    """The 4-row code matrix (one row per input state x in 0..3)."""
    rows = []
    for x in range(N):
        row = []
        for state_idx in columns:
            # map input x to its class label (first point of its block)
            block_id = None
            for bidx, block in enumerate(STATES[state_idx]["blocks"]):
                if x in block:
                    block_id = bidx
                    break
            row.append(block_id)
        rows.append(tuple(row))
    return tuple(rows)
