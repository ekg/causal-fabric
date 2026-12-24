"""Exact four-state graph-partition model core (R20GRAPH-).

Self-contained exact arithmetic lane: Python int, fractions.Fraction and GF(2)
polynomial vectors only.  No floating point, no RNG, no clock, no third-party
library and no sibling-lane import.  All costs are stored as exact integer
class-count products (or exact integer ceiling-bit sums); comparisons between
symbolic logs are performed by exact integer/Fraction exponentiation.

Model: a finite simple graph H = (V, E).  Each vertex v chooses a partition
pi_v of the four-state set X = range(4) (equivalently one of the 15 subsets of
the 6 unordered state pairs -- its collision set).  Each edge (u, v) is a pair
demand requiring meet(pi_u, pi_v) = discrete, equivalently collision(pi_u) and
collision(pi_v) disjoint.  Cost conventions: exact log-product cost
sum_v log2 q(pi_v) = log2 prod_v q(pi_v), and ceiling-bit cost
sum_v ceil(log2 q(pi_v)).  The b^2 extension replaces X by range(b^2); the
t-copy joint-encoding instance is b = 2^t.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations


# ---------------------------------------------------------------------------
# Collision-set formulation of the 15 partitions of range(4)
# ---------------------------------------------------------------------------

STATE_COUNT = 4
PAIRS = ((0, 1), (0,2), (0,3), (1,2), (1,3), (2,3))
PAIR_INDEX = {pair: i for i, pair in enumerate(PAIRS)}
FULL_MASK = (1 << 6) - 1  # 63: all six unordered state pairs


def ceil_log2(q):
    """Least integer e >= 0 with 2**e >= q (q >= 1)."""
    if q <= 1:
        return 0
    e = 0
    power = 1
    while power < q:
        power <<= 1
        e += 1
    return e


def rgs_partitions(n):
    """Restricted growth strings of length n (the Bell(n) set partitions)."""
    if n == 0:
        return ((),)
    out = []
    cur = [0] * n

    def rec(i, mx):
        if i == n:
            out.append(tuple(cur))
            return
        for v in range(mx + 2):
            cur[i] = v
            rec(i + 1, mx if v <= mx else v)
            cur[i] = 0

    rec(1, 0)
    return tuple(out)


def canon_labels(labels):
    """Canonical restricted growth relabeling of a tuple of labels."""
    mp = {}
    out = []
    for value in labels:
        if value not in mp:
            mp[value] = len(mp)
        out.append(mp[value])
    return tuple(out)


def class_count(part):
    return len(set(part))


def collision_mask_of_partition(part):
    """Bitmask over the 6 unordered state pairs identified by a partition."""
    mask = 0
    for i in range(len(part)):
        for j in range(i + 1, len(part)):
            if part[i] == part[j]:
                mask |= 1 << PAIR_INDEX[(i, j)]
    return mask


def _build_catalog4():
    by_mask = {}
    for part in rgs_partitions(4):
        mask = collision_mask_of_partition(part)
        q = class_count(part)
        if mask in by_mask:
            raise AssertionError("collision mask is not injective")
        by_mask[mask] = {"rgs": part, "q": q}
    if len(by_mask) != 15:
        raise AssertionError("expected Bell(4) = 15 distinct collision sets")
    return by_mask


_MASK_RGS = _build_catalog4()
MASK_LIST = tuple(sorted(_MASK_RGS))
Q_OF_MASK = {m: _MASK_RGS[m]["q"] for m in MASK_LIST}
RGS_OF_MASK = {m: _MASK_RGS[m]["rgs"] for m in MASK_LIST}
SIZE_OF_MASK = {m: m.bit_count() for m in MASK_LIST}


def _classify_masks():
    balanced = tuple(sorted(m for m in MASK_LIST if SIZE_OF_MASK[m] == 2))
    unbalanced = tuple(sorted(m for m in MASK_LIST if SIZE_OF_MASK[m] == 3))
    singletons = tuple(sorted(m for m in MASK_LIST if SIZE_OF_MASK[m] == 1))
    kinds = {}
    for m in MASK_LIST:
        if m == 0:
            kinds[m] = "discrete"
        elif m == FULL_MASK:
            kinds[m] = "constant"
        elif m in balanced:
            kinds[m] = "balanced_binary"
        elif m in unbalanced:
            kinds[m] = "unbalanced_binary"
        elif m in singletons:
            kinds[m] = "singleton_pair"
        else:
            raise AssertionError("unknown partition kind")
    return balanced, unbalanced, singletons, kinds


BALANCED_BINARY_MASKS, UNBALANCED_BINARY_MASKS, SINGLETON_MASKS, KIND_OF_MASK = (
    _classify_masks()
)
KIND_ORDER = (
    "constant",
    "balanced_binary",
    "unbalanced_binary",
    "singleton_pair",
    "discrete",
)
MASK_ORDER = tuple(sorted(MASK_LIST, key=lambda m: (Q_OF_MASK[m], m)))
MASK_ORDER_CEIL = tuple(
    sorted(MASK_LIST, key=lambda m: (ceil_log2(Q_OF_MASK[m]), Q_OF_MASK[m], m))
)
BINARY_CAP_MASKS = tuple(m for m in MASK_ORDER if Q_OF_MASK[m] <= 2)
NO_UNBALANCED_MASKS = tuple(m for m in MASK_ORDER if KIND_OF_MASK[m] != "unbalanced_binary")

# Minimum number of identified input pairs for a q-class partition of range(4).
A_OF_Q4 = {1: 6, 2: 2, 3: 1, 4: 0}


def meet_is_discrete_masks(mask_a, mask_b):
    return (mask_a & mask_b) == 0


def meet_is_discrete_parts(part_a, part_b):
    combined = tuple(zip(part_a, part_b))
    return len(set(combined)) == len(part_a)


def s4_permutations():
    return tuple(permutations(range(4)))


def permute_mask(mask, perm):
    out = 0
    for bit, (i, j) in enumerate(PAIRS):
        if (mask >> bit) & 1:
            a, b = perm[i], perm[j]
            if a > b:
                a, b = b, a
            out |= 1 << PAIR_INDEX[(a, b)]
    return out


def _mask_orbits():
    perms = s4_permutations()
    unassigned = set(MASK_LIST)
    orbits = []
    while unassigned:
        seed = min(unassigned)
        orbit = {permute_mask(seed, p) for p in perms}
        orbits.append(tuple(sorted(orbit)))
        unassigned -= orbit
    orbits.sort()
    return tuple(orbits)


MASK_ORBITS = _mask_orbits()
MASK_ORBIT_OF = {}
for _orbit in MASK_ORBITS:
    _rep = min(_orbit)
    for _m in _orbit:
        MASK_ORBIT_OF[_m] = _rep
ORBIT_REPS = tuple(sorted(MASK_ORBIT_OF[m] for m in MASK_LIST if MASK_ORBIT_OF[m] == m))


def allowed_orbit_reps(allowed):
    reps = {MASK_ORBIT_OF[m] for m in allowed}
    return tuple(sorted(reps, key=lambda m: (Q_OF_MASK[m], m)))


# ---------------------------------------------------------------------------
# Exact simple-graph container and small exact graph invariants
# ---------------------------------------------------------------------------

class Graph:
    __slots__ = ("n", "edges", "adj", "m")

    def __init__(self, n, edges):
        if n < 0:
            raise ValueError("negative vertex count")
        canonical = set()
        for u, v in edges:
            if u == v:
                raise ValueError("self loop")
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError("vertex out of range")
            if u > v:
                u, v = v, u
            canonical.add((u, v))
        self.n = n
        self.edges = tuple(sorted(canonical))
        self.m = len(self.edges)
        adj = [0] * n
        for u, v in self.edges:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        self.adj = tuple(adj)

    def degrees(self):
        return tuple(a.bit_count() for a in self.adj)

    def isolated(self):
        return tuple(v for v in range(self.n) if self.adj[v] == 0)

    def nonisolated(self):
        return tuple(v for v in range(self.n) if self.adj[v] != 0)

    def degree(self, v):
        return self.adj[v].bit_count()

    def has_edge(self, u, v):
        return bool((self.adj[u] >> v) & 1)

    def neighbors(self, v):
        out = []
        mask = self.adj[v]
        while mask:
            bit = mask & -mask
            out.append(bit.bit_length() - 1)
            mask ^= bit
        return tuple(out)

    def edge_mask_code(self):
        code = 0
        for u, v in self.edges:
            code |= 1 << _pair_index_any(self.n, u, v)
        return code

    def __eq__(self, other):
        return isinstance(other, Graph) and self.n == other.n and self.edges == other.edges

    def __hash__(self):
        return hash((self.n, self.edges))


def _pair_index_any(n, i, j):
    """Lexicographic index of unordered pair (i, j), i < j, among all pairs."""
    if i > j:
        i, j = j, i
    return i * (2 * n - i - 1) // 2 + (j - i - 1)


def induced_subgraph(H, verts):
    verts = tuple(sorted(verts))
    pos = {v: i for i, v in enumerate(verts)}
    edges = []
    for u, v in H.edges:
        if u in pos and v in pos:
            edges.append((pos[u], pos[v]))
    return Graph(len(verts), edges), verts


def connected_components(H):
    seen = 0
    comps = []
    for start in range(H.n):
        if (seen >> start) & 1:
            continue
        stack = [start]
        seen |= 1 << start
        comp = []
        while stack:
            v = stack.pop()
            comp.append(v)
            mask = H.adj[v] & ~seen
            while mask:
                bit = mask & -mask
                u = bit.bit_length() - 1
                mask ^= bit
                seen |= bit
                stack.append(u)
        comps.append(tuple(sorted(comp)))
    return tuple(comps)


def is_forest(H):
    if H.n == 0:
        return True
    return H.m == H.n - len(connected_components(H))


def girth(H):
    """Exact girth of a simple graph; returns None when acyclic."""
    best = None
    for u, v in H.edges:
        # BFS from u without using edge (u, v)
        dist = [-1] * H.n
        dist[u] = 0
        queue = [u]
        head = 0
        while head < len(queue):
            x = queue[head]
            head += 1
            if dist[x] >= (best if best is not None else H.n + 1):
                continue
            mask = H.adj[x]
            while mask:
                bit = mask & -mask
                y = bit.bit_length() - 1
                mask ^= bit
                if (x, y) == (u, v) or (x, y) == (v, u):
                    continue
                if dist[y] == -1:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        if dist[v] != -1:
            cycle = dist[v] + 1
            if best is None or cycle < best:
                best = cycle
    return best


def k_colorable(H, k):
    """Exact decision: is H properly k-colorable?"""
    if k < 1:
        return H.n == 0
    if H.m == 0:
        return True
    if k == 1:
        return False
    order = sorted(range(H.n), key=lambda v: (-H.degree(v), v))
    colors = [-1] * H.n

    def rec(idx, used):
        if idx == H.n:
            return True
        v = order[idx]
        forbidden = 0
        mask = H.adj[v]
        while mask:
            bit = mask & -mask
            u = bit.bit_length() - 1
            mask ^= bit
            if colors[u] >= 0:
                forbidden |= 1 << colors[u]
        limit = used + 1 if used < k else k
        for c in range(limit):
            if not ((forbidden >> c) & 1):
                colors[v] = c
                if rec(idx + 1, used + 1 if c == used else used):
                    return True
                colors[v] = -1
        return False

    return rec(0, 0)


def chromatic_number(H):
    if H.n == 0:
        return 0
    for k in range(1, H.n + 1):
        if k_colorable(H, k):
            return k
    return H.n


def is_3_colorable(H):
    return k_colorable(H, 3)


def independence_number(H, weights=None):
    """Exact (weighted) maximum independent set size via subset DP."""
    if weights is None:
        weights = (1,) * H.n
    if len(weights) != H.n:
        raise ValueError("weights length mismatch")
    n = H.n
    adj = H.adj

    @lru_cache(maxsize=None)
    def rec(mask):
        if mask == 0:
            return 0
        best_v = None
        best_deg = -1
        scan = mask
        while scan:
            bit = scan & -scan
            v = bit.bit_length() - 1
            scan ^= bit
            deg = (adj[v] & mask).bit_count()
            if deg > best_deg:
                best_deg = deg
                best_v = v
        bit = 1 << best_v
        without = rec(mask & ~bit)
        with_v = weights[best_v] + rec(mask & ~bit & ~adj[best_v])
        return with_v if with_v > without else without

    return rec((1 << n) - 1)


# ---------------------------------------------------------------------------
# Fractional perfect matching (exact rational basic feasible solution search)
# ---------------------------------------------------------------------------

def _solve_unique_columns(A_rows, rhs):
    """Solve A x = rhs for full-column-rank A; return x (Fraction list) or None."""
    n_rows = len(A_rows)
    n_cols = len(A_rows[0]) if A_rows else 0
    aug = [[Fraction(A_rows[r][c]) for c in range(n_cols)] + [Fraction(rhs[r])]
           for r in range(n_rows)]
    pivot_row = 0
    pivots = []
    for col in range(n_cols):
        found = None
        for r in range(pivot_row, n_rows):
            if aug[r][col] != 0:
                found = r
                break
        if found is None:
            return None  # columns not independent
        aug[pivot_row], aug[found] = aug[found], aug[pivot_row]
        pivot = aug[pivot_row][col]
        aug[pivot_row] = [val / pivot for val in aug[pivot_row]]
        for r in range(n_rows):
            if r != pivot_row and aug[r][col] != 0:
                factor = aug[r][col]
                aug[r] = [aug[r][c] - factor * aug[pivot_row][c] for c in range(n_cols + 1)]
        pivots.append(col)
        pivot_row += 1
    for r in range(pivot_row, n_rows):
        if aug[r][n_cols] != 0:
            return None  # inconsistent
    if len(pivots) != n_cols:
        return None
    return [aug[i][n_cols] for i in range(n_cols)]


def fractional_perfect_matching(H):
    """Exact Fraction solution of x >= 0, sum_{e incident v} x_e = 1, or None.

    Enumerates supports of at most n edges with linearly independent columns
    (every nonempty bounded polytope has a basic feasible solution).  Because
    x_e <= 1 for every feasible solution, the polytope is bounded.
    """
    edges = list(H.edges)
    n = H.n
    if n == 0:
        return {}
    if H.m == 0:
        return None
    for support_size in range(1, min(n, H.m) + 1):
        for support in combinations(range(H.m), support_size):
            cols = [edges[i] for i in support]
            rows = []
            for v in range(n):
                rows.append([1 if v in col else 0 for col in cols])
            sol = _solve_unique_columns(rows, [1] * n)
            if sol is not None and all(val >= 0 for val in sol):
                return {edges[support[i]]: sol[i] for i in range(support_size)
                        if sol[i] > 0}
    return None


def fpm_criterion(H):
    """Independent-set criterion (standard theorem): |N(S)| >= |S| for all independent S."""
    n = H.n
    independent_sets = []

    def enum_ind(mask, chosen):
        if mask == 0:
            independent_sets.append(chosen)
            return
        bit = mask & -mask
        v = bit.bit_length() - 1
        enum_ind(mask & ~bit, chosen)
        enum_ind(mask & ~bit & ~H.adj[v], chosen | bit)

    enum_ind((1 << n) - 1, 0)
    for s_mask in independent_sets:
        s_size = s_mask.bit_count()
        if s_size == 0:
            continue
        neighbors = 0
        scan = s_mask
        while scan:
            bit = scan & -scan
            v = bit.bit_length() - 1
            scan ^= bit
            neighbors |= H.adj[v] & ~s_mask
        if neighbors.bit_count() < s_size:
            return False
    return True


def fractional_perfect_matching_exists(H):
    return fractional_perfect_matching(H) is not None


# ---------------------------------------------------------------------------
# Exact optimization over the 15 collision sets (unrestricted / capped)
# ---------------------------------------------------------------------------

class CapExceeded(RuntimeError):
    pass


def exact_min_assignment(H, cost_mode="log", allowed_masks=None, weights=None,
                         cap_nodes=2000000):
    """Exact minimum over feasible collision-set assignments of H.

    Isolated vertices are unconstrained and optimally take the constant
    partition (q = 1, cost 0, product factor 1).  Returns a deterministic
    dict with the exact minimum product (log mode) or ceiling-bit sum,
    an optimal assignment, node count and cap status.
    """
    if cost_mode not in ("log", "ceil"):
        raise ValueError("cost_mode must be 'log' or 'ceil'")
    allowed = tuple(MASK_ORDER if allowed_masks is None else allowed_masks)
    if cost_mode == "ceil":
        allowed = tuple(sorted(set(allowed), key=lambda m: (ceil_log2(Q_OF_MASK[m]), Q_OF_MASK[m], m)))
    if weights is None:
        weights = (1,) * H.n
    if len(weights) != H.n:
        raise ValueError("weights length mismatch")
    active = list(H.nonisolated())
    if not active:
        assignment = tuple(FULL_MASK for _ in range(H.n))
        return {
            "feasible": True,
            "min_product": 1,
            "min_ceiling": 0,
            "assignment": assignment,
            "nodes": 1,
            "capped": False,
        }
    root = max(active, key=lambda v: (H.degree(v), -v))
    root_allowed = allowed_orbit_reps(allowed)
    allowed_set = set(allowed)
    active_set = set(active)
    # neighbour lists restricted to active vertices
    neigh = {v: tuple(u for u in H.neighbors(v) if u in active_set) for v in active}

    best = [None, None, None]  # value, assignment
    nodes = [0]
    capped = [False]

    def factor_cost(mask, v):
        q = Q_OF_MASK[mask]
        if cost_mode == "log":
            return q ** weights[v]
        return ceil_log2(q) * weights[v]

    def strength(mask):
        # deterministic promising order: lower cost first, then smaller collision set
        if cost_mode == "log":
            return (Q_OF_MASK[mask], SIZE_OF_MASK[mask], mask)
        return (ceil_log2(Q_OF_MASK[mask]), SIZE_OF_MASK[mask], mask)

    assigned = {}

    def dfs(unassigned, current):
        nodes[0] += 1
        if nodes[0] > cap_nodes:
            capped[0] = True
            raise CapExceeded()
        if not unassigned:
            if best[0] is None or current < best[0]:
                best[0] = current
                best[1] = tuple(assigned.get(v, FULL_MASK) for v in range(H.n))
                best[2] = any(KIND_OF_MASK[m] == "unbalanced_binary" for m in assigned.values())
            return
        # MRV: minimum compatible allowed count; also compute a per-vertex lower bound
        chosen_v = None
        chosen_opts = None
        if cost_mode == "log":
            lower = current
        else:
            lower = current
        for v in unassigned:
            opts = []
            for m in (root_allowed if v == root and not assigned else allowed):
                ok = True
                for u in neigh[v]:
                    if u in assigned and (assigned[u] & m) != 0:
                        ok = False
                        break
                if ok:
                    opts.append(m)
            if not opts:
                return
            if cost_mode == "log":
                lower *= min(factor_cost(m, v) for m in opts)
            else:
                lower += min(factor_cost(m, v) for m in opts)
            if chosen_opts is None or len(opts) < len(chosen_opts) or (
                len(opts) == len(chosen_opts) and (H.degree(v), -v) > (H.degree(chosen_v), -chosen_v)
            ):
                chosen_v = v
                chosen_opts = opts
        if best[0] is not None and lower >= best[0]:
            return
        chosen_opts.sort(key=strength)
        remaining = [v for v in unassigned if v != chosen_v]
        for m in chosen_opts:
            inc = factor_cost(m, chosen_v)
            nxt = current + inc if cost_mode == "ceil" else current * inc
            if best[0] is not None and nxt >= best[0]:
                continue
            assigned[chosen_v] = m
            dfs(remaining, nxt)
            del assigned[chosen_v]

    try:
        dfs(active, 0 if cost_mode == "ceil" else 1)
    except CapExceeded:
        pass
    if best[0] is None:
        return {
            "feasible": False,
            "min_product": None,
            "min_ceiling": None,
            "assignment": None,
            "nodes": nodes[0],
            "capped": capped[0],
        }
    value = best[0]
    return {
        "feasible": True,
        "min_product": value if cost_mode == "log" else None,
        "min_ceiling": value if cost_mode == "ceil" else None,
        "assignment": best[1],
        "used_unbalanced": best[2],
        "nodes": nodes[0],
        "capped": capped[0],
    }


def exact_graph_costs(H, weights=None, cap_nodes=2000000):
    """Both exact cost conventions on H, with optimal assignments."""
    log_res = exact_min_assignment(H, "log", weights=weights, cap_nodes=cap_nodes)
    ceil_res = exact_min_assignment(H, "ceil", weights=weights, cap_nodes=cap_nodes)
    return {
        "feasible": log_res["feasible"],
        "min_product": log_res["min_product"],
        "log_bits_exact_numerator_is_product": log_res["min_product"],
        "min_ceiling": ceil_res["min_ceiling"],
        "log_assignment": log_res["assignment"],
        "ceil_assignment": ceil_res["assignment"],
        "log_nodes": log_res["nodes"],
        "ceil_nodes": ceil_res["nodes"],
        "capped": log_res["capped"] or ceil_res["capped"],
        "log_used_unbalanced": log_res.get("used_unbalanced", False),
        "ceil_used_unbalanced": ceil_res.get("used_unbalanced", False),
    }


def binary_cap_result(H):
    """Uniform cap q_v <= 2 on non-isolated vertices: exact min product or infeasible."""
    active = H.nonisolated()
    res = exact_min_assignment(H, "log", allowed_masks=BINARY_CAP_MASKS)
    if not res["feasible"]:
        return {
            "feasible": False,
            "min_product": None,
            "active_vertex_count": len(active),
            "capped": res["capped"],
        }
    if res["capped"]:
        raise AssertionError("binary cap search unexpectedly capped")
    return {
        "feasible": True,
        "min_product": res["min_product"],
        "expected_product_2_to_active": 1 << len(active),
        "active_vertex_count": len(active),
        "assignment": res["assignment"],
    }


def enumerate_feasible_assignments(H, limit=200000):
    """Exhaustive list of feasible 15-mask assignments (tuple per vertex)."""
    active = list(H.nonisolated())
    out = []

    def rec(idx, assigned):
        if len(out) > limit:
            return
        if idx == len(active):
            out.append(tuple(assigned.get(v, FULL_MASK) for v in range(H.n)))
            return
        v = active[idx]
        for m in MASK_ORDER:
            if all((assigned[u] & m) == 0 for u in H.neighbors(v) if u in assigned):
                nxt = dict(assigned)
                nxt[v] = m
                rec(idx + 1, nxt)

    rec(0, {})
    if len(out) > limit:
        raise CapExceeded()
    return out


# ---------------------------------------------------------------------------
# Sharp profile relaxation and independence-number bounds
# ---------------------------------------------------------------------------

def profile_relaxation(N, alpha, cost_mode="log", exact_sizes=False):
    """Exact minimum over integer profiles with sum_v a(q_v) <= 6*alpha.

    Unweighted b=2 collision sizes are 6,2,1,0 for q=1..4; with exact_sizes
    the unbalanced binary size 3 is used instead of min size 2.  In log mode
    the objective is the exact product prod q_v; in ceil mode the sum of
    ceiling bits.  Returns min value, all optimal profiles and whether the
    closed form 2**E(N, alpha) (log) / E(N, alpha) (ceil) is attained.
    """
    best = None
    best_profiles = []
    for n1 in range(N + 1):
        for n2 in range(N - n1 + 1):
            for n3 in range(N - n1 - n2 + 1):
                n4 = N - n1 - n2 - n3
                if exact_sizes:
                    # split q=2 into balanced (size 2) and unbalanced (size 3)
                    a_sizes = (6, 2, 3, 1, 0)
                    qs = (1, 2, 2, 3, 4)
                    # enumerate balanced/unbalanced split of n2
                    for nb in range(n2 + 1):
                        nu = n2 - nb
                        coll = 6 * n1 + 2 * nb + 3 * nu + n3
                        if coll > 6 * alpha:
                            continue
                        if cost_mode == "log":
                            val = (2 ** n2) * (3 ** n3) * (4 ** n4)
                        else:
                            val = n2 + 2 * (n3 + n4)
                        prof = (n1, nb, nu, n3, n4)
                        if best is None or val < best:
                            best = val
                            best_profiles = [prof]
                        elif val == best:
                            best_profiles.append(prof)
                else:
                    coll = 6 * n1 + 2 * n2 + n3
                    if coll > 6 * alpha:
                        continue
                    if cost_mode == "log":
                        val = (2 ** n2) * (3 ** n3) * (4 ** n4)
                    else:
                        val = n2 + 2 * (n3 + n4)
                    prof = (n1, n2, n3, n4)
                    if best is None or val < best:
                        best = val
                        best_profiles = [prof]
                    elif val == best:
                        best_profiles.append(prof)
    expected = profile_exponent_closed_form(N, alpha)
    if cost_mode == "log":
        value_ok = best == 2 ** expected
    else:
        value_ok = best == expected
    return {
        "N": N,
        "alpha": alpha,
        "cost_mode": cost_mode,
        "exact_sizes": exact_sizes,
        "min_value": best,
        "closed_form_exponent": expected,
        "closed_form_attained": value_ok,
        "optimal_profiles": [list(p) for p in best_profiles],
    }


def profile_exponent_closed_form(N, alpha):
    """E(N, alpha) = 2N - 3alpha if 3alpha <= N else ceil(3(N-alpha)/2)."""
    if 3 * alpha <= N:
        return 2 * N - 3 * alpha
    return -(-3 * (N - alpha) // 2)


def profile_relaxation_b(N, b, alpha, cost_mode="log", cap_profiles=2000000):
    """Exact profile relaxation for the b^2-state model.

    State space X = range(b^2); a_b(q) is the minimum number of identified
    unordered pairs of a q-class partition (balanced block sizes minimize).
    Profile constraint: sum_v a_b(q_v) <= C(b^2, 2) * alpha.
    """
    states = b * b
    pairs_total = states * (states - 1) // 2
    budget = pairs_total * alpha
    a_vals = {q: a_b(q, states, pairs_total) for q in range(1, states + 1)}
    qs = tuple(range(1, states + 1))
    best = [None, None]
    count = [0]

    def rec(idx, remaining, coll_used, product, ceil_sum, counts):
        count[0] += 1
        if count[0] > cap_profiles:
            raise CapExceeded()
        if idx == len(qs):
            if remaining == 0:
                val = product if cost_mode == "log" else ceil_sum
                if best[0] is None or val < best[0]:
                    best[0] = val
                    best[1] = list(counts)
            return
        q = qs[idx]
        aq = a_vals[q]
        for cnt in range(remaining + 1):
            new_coll = coll_used + cnt * aq
            if new_coll > budget:
                break
            counts.append((q, cnt))
            if cost_mode == "log":
                rec(idx + 1, remaining - cnt, new_coll,
                    product * (q ** cnt), ceil_sum + cnt * ceil_log2(q), counts)
            else:
                rec(idx + 1, remaining - cnt, new_coll,
                    product * (q ** cnt), ceil_sum + cnt * ceil_log2(q), counts)
            counts.pop()

    try:
        rec(0, N, 0, 1, 0, [])
    except CapExceeded:
        return {"capped": True, "N": N, "b": b, "alpha": alpha}
    return {
        "capped": False,
        "N": N,
        "b": b,
        "alpha": alpha,
        "cost_mode": cost_mode,
        "states": states,
        "pairs_total": pairs_total,
        "collision_budget": budget,
        "min_value": best[0],
        "optimal_profile_counts": {str(q): c for q, c in (best[1] or []) if c},
    }


def a_b(q, states, pairs_total=None):
    """Minimum identified unordered pairs for q classes on `states` points."""
    if q < 1 or q > states:
        raise ValueError("q out of range")
    if pairs_total is None:
        pairs_total = states * (states - 1) // 2
    if q == 1:
        return pairs_total
    base = states // q
    rem = states % q
    return rem * (base + 1) * base // 2 + (q - rem) * base * (base - 1) // 2


def _cmp_log_ratio(a1, r1, a2, r2):
    """Compare log2(r1)/a1 vs log2(r2)/a2 exactly for Fractions r1,r2 > 1."""
    if r1 == 1:
        left = Fraction(0)
    else:
        left = r1 ** a2
    if r2 == 1:
        right = Fraction(0)
    else:
        right = r2 ** a1
    if r1 == 1 and r2 == 1:
        return 0
    if r1 == 1:
        return -1
    if r2 == 1:
        return 1
    if left < right:
        return -1
    if left > right:
        return 1
    return 0


def best_collision_constant_b(b):
    """Exact maximum saving/collision ratio c_b for the b^2-state model.

    saving(q) = 2*log2(b) - log2(q) = log2(b^2/q); collision minimum a_b(q).
    Returns the maximizing q, exact a, exact rational r = b^2/q, and the
    exact rational coefficient K = C(b^2,2)/a in the bound
    C_b(H) >= log2(b^{2N} / r^{K*alpha}).
    """
    states = b * b
    pairs_total = states * (states - 1) // 2
    best = None
    for q in range(1, states + 1):
        r = Fraction(states, q)
        aq = a_b(q, states, pairs_total)
        if r == 1 or aq == 0:
            continue
        if best is None or _cmp_log_ratio(aq, r, best["a"], best["r"]) > 0:
            best = {"q": q, "a": aq, "r": r, "b": b}
    K = Fraction(pairs_total, best["a"])
    best["pairs_total"] = pairs_total
    best["K"] = K
    best["coefficient_on_alpha_log"] = K * Fraction(1)  # symbolic: K * log2(r) * alpha
    best["bound_description"] = (
        "log2(%d^(2N) / (%d/%d)^(K*alpha))" % (b, states, best["q"])
        + " with K=%s" % K
    )
    return best


def verify_b_bound_product(product_plus, b, N, alpha, cap_info=None):
    """Check product (exact positive integer/Fraction) against C_b bound.

    Tests product >= b^(2N) / r^(K*alpha) exactly without floating point.
    """
    info = cap_info if cap_info is not None else best_collision_constant_b(b)
    r = info["r"]
    K = info["K"]
    # product >= b^(2N) / r^(K*alpha)
    # raise to denom of K: product^den * r^(num*alpha) >= b^(2N*den)
    K_num, K_den = K.numerator, K.denominator
    lhs = Fraction(product_plus) ** K_den * (r ** (K_num * alpha))
    rhs = Fraction(b ** (2 * N * K_den))
    return lhs >= rhs, {"lhs_over_rhs_minus_one_sign": (lhs > rhs) - (lhs < rhs)}


# ---------------------------------------------------------------------------
# GF(2^t) projective-direction partitions (t-copy joint encoding), row/column
# ---------------------------------------------------------------------------

IRREDUCIBLE_POLY = {
    1: 0b11,       # x + 1
    2: 0b111,      # x^2 + x + 1
    3: 0b1011,     # x^3 + x + 1
    4: 0b10011,    # x^4 + x + 1
}


def gf_mul(a, b, t):
    mod = IRREDUCIBLE_POLY[t]
    res = 0
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & (1 << t):
            a ^= mod
    return res


def gf_add(a, b):
    return a ^ b


def gf_pow(a, e, t):
    res = 1
    while e:
        if e & 1:
            res = gf_mul(res, a, t)
        a = gf_mul(a, a, t)
        e >>= 1
    return res


def gf_is_field(t):
    """Verify the polynomial representation is a field (all nonzero invertible)."""
    q = 1 << t
    for a in range(1, q):
        if gf_pow(a, q - 1, t) != 1:
            return False
    return True


def gf_projective_direction_partitions(t):
    """The 2^t + 1 pairwise-orthogonal 2^t-class partitions of range(4^t).

    States are pairs (x, y) in GF(2^t)^2 encoded as x*q + y.  Directions are
    the functionals L_c(x, y) = x + c*y for c in GF(q) plus L_inf(x, y) = y.
    """
    q = 1 << t
    states = q * q
    partitions = []
    for c in range(q):
        labels = []
        for state in range(states):
            x = state // q
            y = state % q
            labels.append(gf_add(x, gf_mul(c, y, t)))
        partitions.append(canon_labels(labels))
    labels = [state % q for state in range(states)]
    partitions.append(canon_labels(labels))
    return tuple(partitions)


def row_column_partitions(b):
    """Two orthogonal b-class coordinate partitions of range(b^2)."""
    states = b * b
    rows = canon_labels([state // b for state in range(states)])
    cols = canon_labels([state % b for state in range(states)])
    return rows, cols


def pairwise_meet_discrete(partitions, states):
    """Return (all_discrete, witness_pair_or_None, class_counts)."""
    counts = [len(set(p)) for p in partitions]
    for i in range(len(partitions)):
        if counts[i] != len(set(partitions[i])):
            return False, (i, i), counts
        for j in range(i + 1, len(partitions)):
            combined = set(zip(partitions[i], partitions[j]))
            if len(combined) != states:
                return False, (i, j), counts
    return True, None, counts


# ---------------------------------------------------------------------------
# Small graph catalog (unlabeled n <= 5 exhaustive; named n >= 6)
# ---------------------------------------------------------------------------

def canonical_code(H):
    """Canonical edge-set code under vertex permutations (small n)."""
    n = H.n
    if n > 7:
        raise ValueError("canonical_code is capped at n <= 7")
    best = None
    for perm in permutations(range(n)):
        es = tuple(sorted((min(perm[u], perm[v]), max(perm[u], perm[v]))
                          for u, v in H.edges))
        if best is None or es < best:
            best = es
    return (n, best)


def unlabeled_graphs(n):
    """Exact exhaustive unlabeled simple graphs on n <= 5 vertices."""
    if n > 5:
        raise ValueError("exhaustive unlabeled enumeration is capped at n <= 5")
    all_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    seen = {}
    for code in range(1 << len(all_pairs)):
        edges = [all_pairs[k] for k in range(len(all_pairs)) if (code >> k) & 1]
        H = Graph(n, edges)
        key = canonical_code(H)
        if key not in seen:
            seen[key] = H
    return tuple(sorted(seen.values(), key=lambda g: (g.m, g.edges)))


def complete_graph(n):
    return Graph(n, [(i, j) for i in range(n) for j in range(i + 1, n)])


def cycle_graph(n):
    return Graph(n, [(i, (i + 1) % n) for i in range(n)])


def path_graph(n):
    return Graph(n, [(i, i + 1) for i in range(n - 1)])


def star_graph(leaves):
    return Graph(leaves + 1, [(0, i) for i in range(1, leaves + 1)])


def complete_bipartite(a, b):
    return Graph(a + b, [(i, a + j) for i in range(a) for j in range(b)])


def wheel5_graph():
    edges = [(0, i) for i in range(1, 6)]
    edges += [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)]
    return Graph(6, edges)


def triangular_prism_graph():
    edges = [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3),
             (0, 3), (1, 4), (2, 5)]
    return Graph(6, edges)


def petersen_graph():
    edges = [(i, (i + 1) % 5) for i in range(5)]
    edges += [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    edges += [(i, 5 + i) for i in range(5)]
    return Graph(10, edges)


def groetzsch_graph():
    # Mycielski graph of C_5: v_0..v_4 cycle, u_0..u_4 shadows, apex w = 10
    edges = [(i, (i + 1) % 5) for i in range(5)]
    for i in range(5):
        edges.append((5 + i, (i - 1) % 5))
        edges.append((5 + i, (i + 1) % 5))
        edges.append((10, 5 + i))
    return Graph(11, edges)


def heawood_graph():
    # bipartite incidence graph of Fano plane: a_i adjacent to b_i, b_{i+1}, b_{i+3} mod 7
    edges = []
    for i in range(7):
        for off in (0, 1, 3):
            edges.append((i, 7 + (i + off) % 7))
    return Graph(14, edges)


def named_graph_catalog():
    catalog = []
    for n in (1, 2, 3, 4, 5, 6, 7):
        catalog.append(("K%d" % n, complete_graph(n)))
    for n in (3, 4, 5, 6, 7, 8):
        catalog.append(("C%d" % n, cycle_graph(n)))
    for k in (2, 3, 4):
        catalog.append(("star_K1_%d" % k, star_graph(k)))
    catalog.append(("K2_3", complete_bipartite(2, 3)))
    catalog.append(("K3_3", complete_bipartite(3, 3)))
    catalog.append(("W5", wheel5_graph()))
    catalog.append(("triangular_prism", triangular_prism_graph()))
    catalog.append(("Petersen", petersen_graph()))
    catalog.append(("Groetzsch", groetzsch_graph()))
    catalog.append(("Heawood", heawood_graph()))
    return tuple(catalog)


def collision_inequality_check(H, assignment):
    """Check sum_v a(q_v) <= 6 alpha(H) and independence of every V_p."""
    alpha = independence_number(H)
    sizes = [Q_OF_MASK[m] for m in assignment]
    a_sum = sum(A_OF_Q4[q] for q in sizes)
    per_pair_independent = []
    for bit in range(6):
        verts = {v for v in range(H.n) if (assignment[v] >> bit) & 1}
        indep = all(not H.has_edge(u, v) for u in verts for v in verts if u < v)
        per_pair_independent.append(indep)
    return {
        "alpha": alpha,
        "sum_a": a_sum,
        "bound_6alpha": 6 * alpha,
        "holds": a_sum <= 6 * alpha,
        "per_pair_vertex_sets_independent": all(per_pair_independent),
    }


# ---------------------------------------------------------------------------
# Machine-readable definitions / catalog reports
# ---------------------------------------------------------------------------

def pair_name(bit):
    a, b = PAIRS[bit]
    return "%d%d" % (a, b)


def collision_catalog_report():
    rows = []
    for m in MASK_LIST:
        compat = [x for x in MASK_LIST if (m & x) == 0]
        rows.append({
            "mask": m,
            "rgs": list(RGS_OF_MASK[m]),
            "q": Q_OF_MASK[m],
            "kind": KIND_OF_MASK[m],
            "collision_pairs": [pair_name(bit) for bit in range(6) if (m >> bit) & 1],
            "collision_size": SIZE_OF_MASK[m],
            "compatible_mask_count": len(compat),
            "compatible_kinds": sorted({KIND_OF_MASK[x] for x in compat}),
        })
    return rows


def definitions_report():
    return {
        "state_set": "X = range(4)",
        "unordered_state_pairs": [list(p) for p in PAIRS],
        "pair_count": len(PAIRS),
        "partition_count": len(MASK_LIST),
        "collision_set_summary": {
            "discrete": {"count": 1, "q": 4, "min_collision_pairs": 0},
            "constant": {"count": 1, "q": 1, "min_collision_pairs": 6},
            "balanced_binary": {"count": len(BALANCED_BINARY_MASKS), "q": 2, "min_collision_pairs": 2},
            "unbalanced_binary": {"count": len(UNBALANCED_BINARY_MASKS), "q": 2, "min_collision_pairs": 3},
            "singleton_pair": {"count": len(SINGLETON_MASKS), "q": 3, "min_collision_pairs": 1},
        },
        "three_complementary_matchings": [
            [pair_name(bit) for bit in range(6) if (m >> bit) & 1]
            for m in BALANCED_BINARY_MASKS
        ],
        "four_unbalanced_triangles": [
            [pair_name(bit) for bit in range(6) if (m >> bit) & 1]
            for m in UNBALANCED_BINARY_MASKS
        ],
        "meet_discrete_equivalence": (
            "meet(pi_u, pi_v) = discrete  <=>  collision(pi_u) & collision(pi_v) = empty"
        ),
        "cost_exact_log_product": "C_log(H) = min feasible sum_v log2 q_v = log2 min prod_v q_v",
        "cost_ceiling_bits": "C_ceil(H) = min feasible sum_v ceil(log2 q_v)",
        "a_of_q4": {str(k): v for k, v in A_OF_Q4.items()},
        "s4_orbits_of_collision_sets": [list(o) for o in MASK_ORBITS],
        "model_b2": (
            "b^2-state extension: X = range(b^2); identical collision-disjointness demands; "
            "t-copy joint encoding is b = 2^t."
        ),
    }
