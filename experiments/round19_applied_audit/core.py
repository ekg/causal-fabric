"""Exact recomputation helpers for the Round-19 applied audit lane (R19AAUD-).

Owned by ``round19-applied-audit``.  Target lanes and root documents are read
only as committed text/JSON/TSV; no target module is imported, executed or
edited.  All arithmetic is exact Python ``int``/``Fraction``/GF(2) bit masks.
No floats, RNG, clock, third-party or sibling imports occur in this module.
"""

from __future__ import annotations

import ast
import hashlib
import heapq
import itertools
import json
from fractions import Fraction


# ---------------------------------------------------------------------------
# Generic exact helpers
# ---------------------------------------------------------------------------

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha256_file(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def floor_log2_int(n: int) -> int:
    return n.bit_length() - 1


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return floor_log2_int(n - 1) + 1


def exact_int_bits(product: int):
    """Return ceil_log2(product) iff product is a power of two, else None."""
    if product > 0 and (product & (product - 1)) == 0:
        return floor_log2_int(product)
    return None


def ceil_root(q: int, k: int) -> int:
    """Smallest integer m >= 1 with m**k >= q."""
    if q <= 1:
        return 1
    m = 1
    while m ** k < q:
        m += 1
    return m


def ceil_log_M(q: int, M: int):
    """Smallest k >= 0 with M**k >= q (None when M < 2 and q > 1)."""
    if q <= 1:
        return 0
    if M < 2:
        return None
    k = 0
    p = 1
    while p < q:
        p *= M
        k += 1
    return k


def min_product_cap(q: int, M: int):
    """Minimum product P >= q over any number of factors in 2..M."""
    if q <= 1:
        return 1
    if M < 2:
        return None
    best = None
    seen = {1}
    frontier = [1]
    while frontier:
        p = frontier.pop()
        for a in range(2, M + 1):
            np = p * a
            if np >= q:
                if best is None or np < best:
                    best = np
            elif np not in seen:
                seen.add(np)
                frontier.append(np)
    return best


def min_sum_cap(q: int, M: int):
    """Minimum sum of factors in 2..M (any count) with product >= q."""
    if q <= 1:
        return 1
    if M < 2:
        return None
    cap = q * M
    dist = {1: 0}
    heap = [(0, 1)]
    while heap:
        s, p = heapq.heappop(heap)
        if s != dist.get(p):
            continue
        if p >= q:
            return s
        for a in range(2, M + 1):
            np = p * a
            if np > cap:
                np = cap
            ns = s + a
            if ns < dist.get(np, ns + 1):
                dist[np] = ns
                heapq.heappush(heap, (ns, np))
    return None


def min_sum_exact_k(q: int, k: int, lo: int = 1):
    """Minimum sum of exactly k integers >= lo with product >= q."""
    best = None
    # exhaustive over k-tuples (small k used in the audit)
    for tup in itertools.product(range(lo, q + 1), repeat=k):
        p = 1
        for a in tup:
            p *= a
        if p >= q:
            s = sum(tup)
            if best is None or s < best:
                best = s
    return best


# ---------------------------------------------------------------------------
# Set partitions (exact restricted-growth representatives)
# ---------------------------------------------------------------------------

def all_partitions(n: int):
    out = []

    def rec(i, labels, mx):
        if i == n:
            out.append(tuple(labels))
            return
        for b in range(mx + 1):
            labels.append(b)
            rec(i + 1, labels, mx if b < mx else mx + 1)
            labels.pop()
        labels.append(mx)
        rec(i + 1, labels, mx + 1)
        labels.pop()

    if n == 0:
        return [()]
    rec(0, [], 0)
    # deduplicate (the recursion above may emit canonical forms directly)
    seen = []
    for p in out:
        if p not in seen:
            seen.append(p)
    return seen


def kernel_partition(func):
    labels = {}
    out = []
    for v in func:
        if v not in labels:
            labels[v] = len(labels)
        out.append(labels[v])
    return tuple(out)


def nblocks(p) -> int:
    return (max(p) + 1) if p else 0


def refines(p, q) -> bool:
    """p is finer than or equal to q (ker(p) subseteq ker(q))."""
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] == p[j] and q[i] != q[j]:
                return False
    return True


def meet_partitions(p, q):
    pairs = [(p[i], q[i]) for i in range(len(p))]
    return kernel_partition(pairs)


# ---------------------------------------------------------------------------
# Resource lane (R19RES-) independent recomputation
# ---------------------------------------------------------------------------

def resource_tradeoff_row(q: int, M: int) -> dict:
    mp = min_product_cap(q, M)
    ms = min_sum_cap(q, M)
    kmin = ceil_log_M(q, M)
    feasible = mp is not None
    row = {
        "M": M,
        "feasible": feasible,
        "k_min_active_edges": kmin,
        "min_comm_product": mp,
        "min_sum_classes": ms,
        "comm_ceil": ceil_log2(mp) if mp else None,
        "comm_floor": floor_log2_int(mp) if mp else None,
        "comm_exact_int_bits": exact_int_bits(mp) if mp else None,
        "penalty_ratio": (str(Fraction(mp, q)) if mp else None),
    }
    return row


def resource_star_bounds(n: int = 4):
    """Exact enumeration over partitions of an n-set for q in 2..n.

    Verifies cut bounds on all star realizations with k=1,2 source edges and
    equality of the minimum communication product with min_product_cap(q, n).
    """
    parts = all_partitions(n)
    results = {}
    for q in range(2, n + 1):
        # canonical target partitions with exactly q blocks
        targets = [p for p in parts if nblocks(p) == q]
        min_prod = None
        min_max = None
        cut_ok = True
        # k = 1 source edge
        for p1 in parts:
            a1 = nblocks(p1)
            for t in targets:
                if not refines(p1, t):
                    continue
                prod = a1
                if prod < q:
                    cut_ok = False
                if min_prod is None or prod < min_prod:
                    min_prod = prod
                if min_max is None or a1 < min_max:
                    min_max = a1
        # k = 2 source edges
        for p1 in parts:
            a1 = nblocks(p1)
            for p2 in parts:
                a2 = nblocks(p2)
                m = meet_partitions(p1, p2)
                for t in targets:
                    if not refines(m, t):
                        continue
                    prod = a1 * a2
                    if prod < q:
                        cut_ok = False
                    if min_prod is None or prod < min_prod:
                        min_prod = prod
                    mx = a1 if a1 > a2 else a2
                    if min_max is None or mx < min_max:
                        min_max = mx
        formula_prod = min_product_cap(q, n)
        formula_max_k2 = ceil_root(q, 2)
        results[q] = {
            "min_comm_product_enum": min_prod,
            "min_comm_product_formula": formula_prod,
            "min_max_classes_enum_k2": min_max,
            "ceil_root_k2": formula_max_k2,
            "min_sum_k2": min_sum_exact_k(q, 2, 1),
            "cut_bound_all_ok": cut_ok,
            "product_match": min_prod == formula_prod,
        }
    return results


def resource_chain_non_refinement(n: int = 4):
    """Exact chain enumeration for id_n: every edge must have q = n."""
    parts = all_partitions(n)
    bottom = tuple(range(n))  # discrete partition = ker(id)
    chain2 = []
    for p1 in parts:
        for p2 in parts:
            if not refines(p1, p2):
                continue
            if not refines(p2, bottom):
                continue
            chain2.append((nblocks(p1), nblocks(p2)))
    chain3 = []
    for p1 in parts:
        for p2 in parts:
            if not refines(p1, p2):
                continue
            for p3 in parts:
                if not refines(p2, p3) or not refines(p3, bottom):
                    continue
                chain3.append((nblocks(p1), nblocks(p2), nblocks(p3)))
    prods2 = sorted({a * b for a, b in chain2})
    prods3 = sorted({a * b * c for a, b, c in chain3})
    return {
        "n": n,
        "chain2_vector_count": len(chain2),
        "chain2_products": prods2,
        "chain3_vector_count": len(chain3),
        "chain3_products": prods3,
        "chain2_min_product": min(prods2) if prods2 else None,
        "chain3_min_product": min(prods3) if prods3 else None,
    }


def _combine_serial(v1: dict, v2: dict) -> dict:
    return {
        "depth": v1["depth"] + v2["depth"],
        "internal_vertices": v1["internal_vertices"] + v2["internal_vertices"],
        "edges": v1["edges"] + v2["edges"],
        "source_edges": v1["source_edges"],
        "active_edges": v1["active_edges"] + v2["active_edges"],
        "interaction_vertices": v1["interaction_vertices"] + v2["interaction_vertices"],
        "max_classes": max(v1["max_classes"], v2["max_classes"]),
        "sum_classes": v1["sum_classes"] + v2["sum_classes"],
        "comm_product": v1["comm_product"] * v2["comm_product"],
        "local_max_table": max(v1["local_max_table"], v2["local_max_table"]),
        "local_sum_table": v1["local_sum_table"] + v2["local_sum_table"],
        "max_span": max(v1["max_span"], v2["max_span"]),
        "active_span": max(v1["active_span"], v2["active_span"]),
    }


def _combine_parallel(v1: dict, v2: dict) -> dict:
    return {
        "depth": max(v1["depth"], v2["depth"]),
        "internal_vertices": v1["internal_vertices"] + v2["internal_vertices"],
        "edges": v1["edges"] + v2["edges"],
        "source_edges": v1["source_edges"] + v2["source_edges"],
        "active_edges": v1["active_edges"] + v2["active_edges"],
        "interaction_vertices": v1["interaction_vertices"] + v2["interaction_vertices"],
        "max_classes": max(v1["max_classes"], v2["max_classes"]),
        "sum_classes": v1["sum_classes"] + v2["sum_classes"],
        "comm_product": v1["comm_product"] * v2["comm_product"],
        "local_max_table": max(v1["local_max_table"], v2["local_max_table"]),
        "local_sum_table": v1["local_sum_table"] + v2["local_sum_table"],
        "max_span": max(v1["max_span"], v2["max_span"]),
        "active_span": max(v1["active_span"], v2["active_span"]),
    }


# ---------------------------------------------------------------------------
# CA recovery lane (R19CA-) independent GF(2) cyclic bit-mask algebra
# ---------------------------------------------------------------------------

def _mask_all(n: int) -> int:
    return (1 << n) - 1


def rotl(x: int, k: int, n: int) -> int:
    k %= n
    if k == 0:
        return x & _mask_all(n)
    return ((x << k) | (x >> (n - k))) & _mask_all(n)


def mul_mod(a: int, b: int, n: int) -> int:
    out = 0
    bb = b
    while bb:
        low = bb & -bb
        i = low.bit_length() - 1
        out ^= rotl(a, i, n)
        bb ^= low
    return out


def mul_P_mask(x: int, n: int) -> int:
    """Multiply by P_n = 1 + S + S^{-1} in GF(2)[S]/(S^n+1)."""
    return x ^ rotl(x, 1, n) ^ rotl(x, n - 1, n)


def p_mask(n: int) -> int:
    return (1 << 0) | (1 << 1) | (1 << (n - 1))


def q_mask_closed(n: int) -> int:
    """Closed form Q_n = D_k(S^3) = 1 + sum_{i=1}^k (S^{3i}+S^{-3i})."""
    k = n // 3
    m = 1
    for i in range(1, k + 1):
        m |= 1 << ((3 * i) % n)
        m |= 1 << ((-3 * i) % n)
    return m


def support(mask: int):
    out = []
    e = 0
    mm = mask
    while mm:
        if mm & 1:
            out.append(e)
        mm >>= 1
        e += 1
    return out


def weight(mask: int) -> int:
    return bin(mask).count("1")


def circ_radius(mask: int, n: int) -> int:
    """rho(p) = max_{e in supp} min(e, n-e)."""
    s = support(mask)
    if not s:
        return 0
    return max(min(e, n - e) for e in s)


def cyclic_span(mask: int, n: int) -> int:
    s = support(mask)
    if len(s) <= 1:
        return 1
    gaps = [s[i + 1] - s[i] for i in range(len(s) - 1)]
    gaps.append(s[0] + n - s[-1])
    return n - max(gaps)


def decimate(mask: int, m: int, n: int) -> int:
    out = 0
    for e in support(mask):
        out |= 1 << ((m * e) % n)
    return out


def order_P(n: int, cap: int = 500000):
    x = 1
    for d in range(1, cap + 1):
        x = mul_P_mask(x, n)
        if x == 1:
            return d
    return None


def ca_local_compatibility(n: int, mask: int, radius: int) -> dict:
    """Exact check that output cell 0 depends only on the declared window."""
    offsets = list(range(-radius, radius + 1))
    table = {}
    ok = True
    for bits in itertools.product((0, 1), repeat=n):
        def bit(pos):
            return bits[pos % n]
        sig = 0
        for k, e in enumerate(support(mask)):
            if bit(e):
                sig ^= 1
        key = tuple(bit(o) for o in offsets)
        if key in table and table[key] != sig:
            ok = False
        table[key] = sig
    return {
        "n": n,
        "radius": radius,
        "window_size": 2 * radius + 1,
        "deterministic_from_window": ok,
        "distinct_window_patterns": len(table),
        "edge_count": n * (2 * radius + 1),
    }


def ca_causal_cone(n: int, taps_seq, radii_seq) -> dict:
    """Exact causal-cone partition check for a declared layered window CA.

    ``taps_seq`` is a list of tap-offset tuples per layer; ``radii_seq`` the
    declared window radii.  After all layers the output cell 0 must depend
    only on offsets in [-sum(radii), sum(radii)] (mod n).
    """
    R = sum(radii_seq)

    def run(bits):
        cur = list(bits)
        for taps in taps_seq:
            nxt = []
            for i in range(n):
                v = 0
                for o in taps:
                    v ^= cur[(i + o) % n]
                nxt.append(v)
            cur = nxt
        return cur[0]

    table = {}
    ok = True
    for bits in itertools.product((0, 1), repeat=n):
        key = tuple(bits[(o) % n] for o in range(-R, R + 1))
        sig = run(bits)
        if key in table and table[key] != sig:
            ok = False
        table[key] = sig
    return {
        "n": n,
        "total_radius": R,
        "cone_size": len(range(-R, R + 1)),
        "cone_partition_ok": ok,
        "distinct_cone_patterns": len(table),
    }


def box_axis_cost(rho_vec):
    """Omega_min/N = 2 sum_i rho_i + k for a product mask."""
    return 2 * sum(rho_vec) + sum(1 for r in rho_vec if r >= 1)


def min_depth_under_budget(d: int, budget: int) -> int:
    """Exact DP: min layers to cover every axis with box layers of cost 3^r.

    A layer with active subset S of size r >= 1 costs 3^r (radius 1 on each
    active axis; higher radii only increase cost and coverage per axis is
    handled by allowing multiple layers on the same axis).
    """
    full = (1 << d) - 1
    # Dijkstra over (covered_mask) with cost; track minimum depth for budget
    best = {}
    # state: (cost, mask) -> min depth
    heap = [(0, 0, 0)]
    dist = {(0, 0): 0}
    while heap:
        cost, mask, depth = heapq.heappop(heap)
        if depth != dist.get((cost, mask)):
            continue
        if mask == full:
            continue
        for r in range(1, d + 1):
            c = 3 ** r
            if cost + c > budget:
                continue
            for subset in itertools.combinations(range(d), r):
                sm = 0
                for i in subset:
                    sm |= 1 << i
                nm = mask | sm
                nc = cost + c
                nd = depth + 1
                key = (nc, nm)
                if nd < dist.get(key, nd + 10 ** 9):
                    dist[key] = nd
                    heapq.heappush(heap, (nc, nm, nd))
    ans = None
    for (cost, mask), depth in dist.items():
        if mask == full and cost <= budget:
            if ans is None or depth < ans:
                ans = depth
    return ans


# ---------------------------------------------------------------------------
# Cybernetics lane (R19CYB-) independent finite deterministic recomputation
# ---------------------------------------------------------------------------

def set_partitions_of(elems):
    n = len(elems)
    out = []
    for p in all_partitions(n):
        blocks = {}
        for i, b in enumerate(p):
            blocks.setdefault(b, []).append(elems[i])
        out.append([tuple(blocks[b]) for b in sorted(blocks)])
    return out


def hitting_number(R, action_size: int):
    """Minimum |S|, S subseteq A, with S cap R_d nonempty for all d."""
    if any(len(r) == 0 for r in R):
        return None
    for k in range(1, action_size + 1):
        for S in itertools.combinations(range(action_size), k):
            ss = set(S)
            if all(ss & set(r) for r in R):
                return k
    return None


def demand_lists(phi, d_size: int, a_size: int, goal):
    g = set(goal)
    return [set(a for a in range(a_size) if phi[d * a_size + a] in g)
            for d in range(d_size)]


def column_injective(phi, d_size: int, a_size: int) -> bool:
    for a in range(a_size):
        col = [phi[d * a_size + a] for d in range(d_size)]
        if len(set(col)) != d_size:
            return False
    return True


def _admissible_partitions_count(R, blocks_list):
    n = 0
    for blocks in blocks_list:
        ok = True
        for B in blocks:
            inter = set(range(len(R[0]) if R and R[0] else 0))
            # use union universe of actions from first block domain
            inter = None
            for d in B:
                inter = set(R[d]) if inter is None else (inter & set(R[d]))
            if not inter:
                ok = False
                break
        if ok:
            n += 1
    # when R is empty this returns 0; R is nonempty in scans
    return n


def universe_scan(d_size: int, a_size: int, z_size: int, goals) -> dict:
    tables = z_size ** (d_size * a_size)
    col_inj = 0
    goal_stats = {}
    for goal in goals:
        goal_stats[goal] = {
            "all_demand_lists_nonempty": 0,
            "tau_hist": {},
            "admissible_partition_hist": {},
            "helly_failures": 0,
            "ashby_strategy_cases": 0,
            "ashby_equalities": 0,
            "ashby_violations": 0,
        }
    blocks_list = set_partitions_of(list(range(d_size)))
    for phi in itertools.product(range(z_size), repeat=d_size * a_size):
        if not column_injective(phi, d_size, a_size):
            continue
        col_inj += 1
        for goal in goals:
            st = goal_stats[goal]
            R = demand_lists(phi, d_size, a_size, goal)
            all_nonempty = all(len(r) > 0 for r in R)
            if all_nonempty:
                st["all_demand_lists_nonempty"] += 1
            tau = hitting_number(R, a_size)
            if tau is not None:
                st["tau_hist"][tau] = st["tau_hist"].get(tau, 0) + 1
                ac = _admissible_partitions_count(R, blocks_list)
                st["admissible_partition_hist"][ac] = \
                    st["admissible_partition_hist"].get(ac, 0) + 1
            # Helly failure: every pair intersects, full intersection empty
            pair_ok = all(len(R[i] & R[j]) > 0
                          for i in range(d_size) for j in range(i + 1, d_size))
            full_inter = set(range(a_size))
            for r in R:
                full_inter &= r
            if pair_ok and not full_inter:
                st["helly_failures"] += 1
            # Ashby scan over all deterministic strategies h: D -> A
            for h in itertools.product(range(a_size), repeat=d_size):
                st["ashby_strategy_cases"] += 1
                V_D = d_size
                V_R = len(set(h))
                V_O = len({phi[d * a_size + h[d]] for d in range(d_size)})
                if V_O * V_R < V_D:
                    st["ashby_violations"] += 1
                if V_O * V_R == V_D:
                    st["ashby_equalities"] += 1
    return {
        "tables": tables,
        "column_injective_tables": col_inj,
        "goals": {str(g): goal_stats[g] for g in goals},
    }


# --- interactive frames ----------------------------------------------------

def make_frame(T, X, D, A, Y, X0, h0, delta, h, target):
    return {
        "T": T, "X": X, "D": D, "A": A, "Y": Y,
        "X0": tuple(X0), "h0": tuple(h0), "delta": tuple(delta),
        "h": tuple(h), "target": tuple(target),
    }


def frame_delta(f, x, d, a):
    return f["delta"][(x * f["D"] + d) * f["A"] + a]


def frame_h(f, x, a):
    return f["h"][x * f["A"] + a]


def disturbance_words(f):
    for w in itertools.product(range(f["D"]), repeat=f["T"]):
        yield w


def simulate_history(f, policy) -> bool:
    for w in disturbance_words(f):
        for x0 in f["X0"]:
            x = x0
            y = f["h0"][x]
            hist = (y,)
            for t in range(f["T"]):
                a = policy(hist)
                x = frame_delta(f, x, w[t], a)
                if t < f["T"] - 1:
                    y = frame_h(f, x, a)
                    hist = hist + (y,)
            if x not in f["target"]:
                return False
    return True


def simulate_fsm(f, alpha, beta, m: int, c0: int = 0) -> bool:
    Y = f["Y"]
    for w in disturbance_words(f):
        for x0 in f["X0"]:
            x = x0
            c = c0
            y = f["h0"][x]
            for t in range(f["T"]):
                a = alpha[c * Y + y]
                x = frame_delta(f, x, w[t], a)
                if t < f["T"] - 1:
                    y_next = frame_h(f, x, a)
                    c = beta[c * Y + y]
                    y = y_next
            if x not in f["target"]:
                return False
    return True


def belief_step(f, B, a):
    out = {}
    for x in B:
        for d in range(f["D"]):
            nx = frame_delta(f, x, d, a)
            y = frame_h(f, nx, a)
            out.setdefault(y, set()).add(nx)
    return out


def belief_win(f, B, r: int, memo=None) -> bool:
    if memo is None:
        memo = {}
    key = (frozenset(B), r)
    if key in memo:
        return memo[key]
    if r == 0:
        val = all(x in f["target"] for x in B)
        memo[key] = val
        return val
    for a in range(f["A"]):
        succ = belief_step(f, B, a)
        if all(belief_win(f, nb, r - 1, memo) for nb in succ.values()):
            memo[key] = True
            return True
    memo[key] = False
    return False


def belief_dp_win(f) -> bool:
    memo = {}
    y0s = {}
    for x in f["X0"]:
        y0s.setdefault(f["h0"][x], set()).add(x)
    return all(belief_win(f, B, f["T"], memo) for B in y0s.values())


def probe_frames():
    T, X, D, A, Y = 2, 4, 2, 2, 2
    target = (3,)
    delta = [0] * (X * D * A)
    for d in range(D):
        delta[(0 * D + d) * A + 0] = 1 if d == 0 else 2
        delta[(0 * D + d) * A + 1] = 0
        delta[(1 * D + d) * A + 0] = 3
        delta[(1 * D + d) * A + 1] = 0
        delta[(2 * D + d) * A + 0] = 0
        delta[(2 * D + d) * A + 1] = 3
        for a in range(A):
            delta[(3 * D + d) * A + a] = 0
    h_dep = [0] * (X * A)
    h_dep[1 * A + 0] = 0
    h_dep[2 * A + 0] = 1
    h_const = [0] * (X * A)
    f_dep = make_frame(T, X, D, A, Y, (0,), (0,) * X,
                       tuple(delta), tuple(h_dep), target)
    f_const = make_frame(T, X, D, A, Y, (0,), (0,) * X,
                         tuple(delta), tuple(h_const), target)
    return f_dep, f_const


def memory_frame():
    T, X, D, A, Y = 3, 6, 2, 2, 2
    target = (5,)
    delta = [0] * (X * D * A)
    for d in range(D):
        delta[(0 * D + d) * A + 0] = 1 if d == 0 else 2
        delta[(0 * D + d) * A + 1] = 0
        for a in range(A):
            delta[(1 * D + d) * A + a] = 3
            delta[(2 * D + d) * A + a] = 4
        delta[(3 * D + d) * A + 0] = 5
        delta[(3 * D + d) * A + 1] = 0
        delta[(4 * D + d) * A + 0] = 0
        delta[(4 * D + d) * A + 1] = 5
        delta[(5 * D + d) * A + 0] = 0
        delta[(5 * D + d) * A + 1] = 0
    h = [0] * (X * A)
    for a in range(A):
        h[1 * A + a] = 0
        h[2 * A + a] = 1
    return make_frame(T, X, D, A, Y, (0,), (0,) * X,
                      tuple(delta), tuple(h), target)


def adaptation_frames():
    T, X, D, A, Y = 2, 4, 2, 3, 2
    target = (3,)
    frames = []
    for theta in (0, 1):
        delta = [0] * (X * D * A)
        for d in range(D):
            delta[(0 * D + d) * A + 0] = 1 if theta == 0 else 2
            delta[(0 * D + d) * A + 1] = 0
            delta[(0 * D + d) * A + 2] = 0
            delta[(1 * D + d) * A + 0] = 0
            delta[(1 * D + d) * A + 1] = 3 if theta == 0 else 0
            delta[(1 * D + d) * A + 2] = 0
            delta[(2 * D + d) * A + 0] = 0
            delta[(2 * D + d) * A + 1] = 0
            delta[(2 * D + d) * A + 2] = 3 if theta == 1 else 0
            for a in range(A):
                delta[(3 * D + d) * A + a] = 0
        h = [0] * (X * A)
        h[1 * A + 0] = 0
        h[2 * A + 0] = 1
        frames.append(make_frame(T, X, D, A, Y, (0,), (0,) * X,
                                 tuple(delta), tuple(h), target))
    return frames


def interactive_universe_2() -> dict:
    """Exhaustive T=2, X=D=A=Y=2, X0={0}, h0 const, target={0} universe."""
    frames = 0
    open_ok = 0
    mem_ok = 0
    hist_ok = 0
    cross = {}
    state_only_frames = 0
    state_only_solvable = 0
    action_dep_frames = 0
    action_dep_solvable = 0
    action_dep_no_state_only = 0
    belief_agree = 0
    belief_true = 0

    def eval_frame(delta, h):
        f = make_frame(2, 2, 2, 2, 2, (0,), (0, 0), delta, h, (0,))
        o = any(simulate_history(
            f, lambda hist, a0=a0, a1=a1: a0 if len(hist) == 1 else a1)
            for a0 in range(2) for a1 in range(2))
        m = any(simulate_history(
            f, lambda hist, sig=sig: sig[hist[-1]])
            for sig in itertools.product(range(2), repeat=2))
        hi = any(simulate_history(
            f, lambda hist, a0=a0, s1=s1: a0 if len(hist) == 1 else s1[hist[-1]])
            for a0 in range(2) for s1 in itertools.product(range(2), repeat=2))
        return o, m, hi

    for delta in itertools.product(range(2), repeat=8):
        for h in itertools.product(range(2), repeat=4):
            frames += 1
            o, m, hi = eval_frame(delta, h)
            open_ok += int(o)
            mem_ok += int(m)
            hist_ok += int(hi)
            key = "%d%d%d" % (int(o), int(m), int(hi))
            cross[key] = cross.get(key, 0) + 1
            f = make_frame(2, 2, 2, 2, 2, (0,), (0, 0), delta, h, (0,))
            dp = belief_dp_win(f)
            belief_agree += int(dp == hi)
            belief_true += int(dp)
            state_only = all(h[x * 2 + 0] == h[x * 2 + 1] for x in range(2))
            if state_only:
                state_only_frames += 1
                state_only_solvable += int(hi)
            else:
                action_dep_frames += 1
                if hi:
                    action_dep_solvable += 1
                    any_so = False
                    for hx in itertools.product(range(2), repeat=2):
                        h2 = (hx[0], hx[0], hx[1], hx[1])
                        if eval_frame(delta, h2)[2]:
                            any_so = True
                            break
                    if not any_so:
                        action_dep_no_state_only += 1
    return {
        "frames": frames,
        "open_loop_solvable": open_ok,
        "memoryless_solvable": mem_ok,
        "full_history_solvable": hist_ok,
        "cross_table": cross,
        "open_loop_but_not_memoryless": hist_ok - mem_ok,
        "memoryless_but_not_open": cross.get("011", 0),
        "belief_dp_agrees_with_bruteforce": belief_agree,
        "belief_dp_win_true": belief_true,
        "state_only_observation_frames": state_only_frames,
        "state_only_observation_solvable": state_only_solvable,
        "action_dependent_observation_frames": action_dep_frames,
        "action_dependent_observation_solvable": action_dep_solvable,
        "action_dependent_solvable_with_no_state_only_h_prime":
            action_dep_no_state_only,
    }


def adaptation_family_one_shot() -> dict:
    """All ordered distinct pairs of 64 one-shot models (D=A=Y=2)."""
    models = []
    for obs in itertools.product(range(2), repeat=2):
        for good in itertools.product((0, 1), repeat=4):
            models.append((obs, good))

    def individual_ok(m):
        obs, good = m
        R = [frozenset(a for a in range(2) if good[d * 2 + a]) for d in range(2)]
        for y in range(2):
            inter = None
            for d in range(2):
                if obs[d] == y:
                    inter = set(R[d]) if inter is None else inter & set(R[d])
            if inter is not None and not inter:
                return False
        return True

    def common_ok(m0, m1):
        inter = {}
        for m in (m0, m1):
            obs, good = m
            R = [frozenset(a for a in range(2) if good[d * 2 + a])
                 for d in range(2)]
            for y in range(2):
                present = False
                for d in range(2):
                    if obs[d] == y:
                        if y not in inter:
                            inter[y] = {0, 1}
                        inter[y] = inter[y] & set(R[d])
                        present = True
                if present and not inter.get(y):
                    return False
        return True

    pairs = both_ind = common = both_no_common = 0
    same_obs_no_common = both_ind_same_obs_no_common = 0
    for i, m0 in enumerate(models):
        for j, m1 in enumerate(models):
            if i == j:
                continue
            pairs += 1
            i0 = individual_ok(m0)
            i1 = individual_ok(m1)
            c = common_ok(m0, m1)
            if i0 and i1:
                both_ind += 1
            if c:
                common += 1
            if i0 and i1 and not c:
                both_no_common += 1
            if not c and m0[0] == m1[0]:
                same_obs_no_common += 1
                if i0 and i1:
                    both_ind_same_obs_no_common += 1
    return {
        "models": len(models),
        "ordered_distinct_model_pairs": pairs,
        "both_individually_regulable": both_ind,
        "common_policy_exists": common,
        "both_individually_regulable_but_no_common_policy": both_no_common,
        "no_common_policy_with_identical_observation_map": same_obs_no_common,
        "both_individually_regulable_and_identical_obs_no_common":
            both_ind_same_obs_no_common,
    }


def cyb_examples_recompute() -> dict:
    """Probe, memory and adaptation example exact recomputation."""
    out = {}
    # probe
    f_dep, f_const = probe_frames()
    open_seq = []
    for a0 in range(2):
        for a1 in range(2):
            if simulate_history(f_dep, lambda hist, a0=a0, a1=a1:
                                a0 if len(hist) == 1 else a1):
                open_seq.append([a0, a1])
    mem_win = []
    for sig in itertools.product(range(2), repeat=2):
        if simulate_history(f_dep, lambda hist, sig=sig: sig[hist[-1]]):
            mem_win.append(list(sig))
    hist_total = 0
    hist_wins = []
    for a0 in range(2):
        for s1 in itertools.product(range(2), repeat=2):
            hist_total += 1
            if simulate_history(f_dep, lambda hist, a0=a0, s1=s1:
                                a0 if len(hist) == 1 else s1[hist[-1]]):
                hist_wins.append([a0, list(s1)])
    mem_const_win = []
    for sig in itertools.product(range(2), repeat=2):
        if simulate_history(f_const, lambda hist, sig=sig: sig[hist[-1]]):
            mem_const_win.append(list(sig))
    out["probe"] = {
        "open_loop_winning_sequences": open_seq,
        "memoryless_policy_total": 2 ** 2,
        "memoryless_winning_policies": mem_win,
        "history_strategy_total": hist_total,
        "history_winning_strategies": hist_wins,
        "belief_dp_win_action_dependent": belief_dp_win(f_dep),
        "belief_dp_win_constant_observation": belief_dp_win(f_const),
        "constant_observation_memoryless_winning": mem_const_win,
    }
    # memory
    f_mem = memory_frame()
    mem_pol_win = sum(
        1 for sig in itertools.product(range(2), repeat=2)
        if simulate_history(f_mem, lambda hist, sig=sig: sig[hist[-1]]))
    m1_total = 0
    m1_wins = 0
    for alpha in itertools.product(range(2), repeat=1 * 2):
        for beta in itertools.product(range(1), repeat=1 * 2):
            m1_total += 1
            if simulate_fsm(f_mem, alpha, beta, 1):
                m1_wins += 1
    m2_total = 0
    m2_wins = 0
    first_m2 = None
    for alpha in itertools.product(range(2), repeat=2 * 2):
        for beta in itertools.product(range(2), repeat=2 * 2):
            m2_total += 1
            if simulate_fsm(f_mem, alpha, beta, 2):
                m2_wins += 1
                if first_m2 is None:
                    first_m2 = {"alpha": list(alpha), "beta": list(beta)}
    hist_total_mem = 0
    hist_wins_mem = 0
    for a0 in range(2):
        for s1 in itertools.product(range(2), repeat=2):
            for s2 in itertools.product(range(2), repeat=4):
                hist_total_mem += 1

                def pol(hist, a0=a0, s1=s1, s2=s2):
                    if len(hist) == 1:
                        return a0
                    if len(hist) == 2:
                        return s1[hist[-1]]
                    return s2[hist[-2] * 2 + hist[-1]]

                if simulate_history(f_mem, pol):
                    hist_wins_mem += 1

    def safe1(B):
        res = []
        for a in range(2):
            succ = belief_step(f_mem, B, a)
            if all(belief_win(f_mem, nb, 0) for nb in succ.values()):
                res.append(a)
        return res

    out["memory"] = {
        "memoryless_total": 2 ** 2,
        "memoryless_winning_count": mem_pol_win,
        "m1_controller_total": m1_total,
        "m1_winning_count": m1_wins,
        "m2_controller_total": m2_total,
        "m2_winning_count": m2_wins,
        "first_winning_m2": first_m2,
        "history_strategy_total": hist_total_mem,
        "history_winning_count": hist_wins_mem,
        "safe_remaining1_belief3": safe1({3}),
        "safe_remaining1_belief4": safe1({4}),
        "belief_dp_win": belief_dp_win(f_mem),
    }
    # adaptation
    fa0, fa1 = adaptation_frames()
    common_open = []
    for a0 in range(3):
        for a1 in range(3):
            if (simulate_history(fa0, lambda hist, a0=a0, a1=a1:
                                 a0 if len(hist) == 1 else a1)
                    and simulate_history(fa1, lambda hist, a0=a0, a1=a1:
                                         a0 if len(hist) == 1 else a1)):
                common_open.append([a0, a1])
    mem_total = 3 ** 2
    common_mem = []
    for sig in itertools.product(range(3), repeat=2):
        if (simulate_history(fa0, lambda hist, sig=sig: sig[hist[-1]])
                and simulate_history(fa1, lambda hist, sig=sig: sig[hist[-1]])):
            common_mem.append(list(sig))
    tree_total = 0
    common_trees = []
    for a0 in range(3):
        for s1 in itertools.product(range(3), repeat=2):
            tree_total += 1
            pol = lambda hist, a0=a0, s1=s1: a0 if len(hist) == 1 else s1[hist[-1]]
            if simulate_history(fa0, pol) and simulate_history(fa1, pol):
                common_trees.append([a0, list(s1)])
    joint_total = 0
    joint_wins = 0
    first_joint = None
    for alpha in itertools.product(range(3), repeat=2 * 2):
        for beta in itertools.product(range(2), repeat=2 * 2):
            joint_total += 1
            if simulate_fsm(fa0, alpha, beta, 2) and simulate_fsm(fa1, alpha, beta, 2):
                joint_wins += 1
                if first_joint is None:
                    first_joint = {"alpha": list(alpha), "beta": list(beta)}
    out["adaptation"] = {
        "common_open_loop_sequences": common_open,
        "common_memoryless_total": mem_total,
        "common_memoryless_policies": common_mem,
        "time_aware_tree_total": tree_total,
        "common_time_aware_trees": common_trees,
        "joint_m2_total": joint_total,
        "joint_m2_winning_count": joint_wins,
        "first_joint_m2": first_joint,
    }
    return out


# ---------------------------------------------------------------------------
# Static text / AST checks (never import or execute target modules)
# ---------------------------------------------------------------------------

FORBIDDEN_MODULES = {
    "random", "secrets", "time", "datetime", "numpy", "scipy",
    "sympy", "pandas", "torch", "jax", "clock",
}


def ast_scan_text(text: str):
    """Return float-literal count, forbidden imports, sibling lane imports.

    Imports of this audit lane's own package are allowed; imports of any other
    committed Round-18/19 lane are flagged as sibling imports.
    """
    own_pkg = "experiments.round19_applied_audit"
    tree = ast.parse(text)
    floats = 0
    forbidden = []
    sibling = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            floats += 1
        if isinstance(node, ast.Import):
            for al in node.names:
                top = al.name.split(".")[0]
                if top in FORBIDDEN_MODULES:
                    forbidden.append(al.name)
                if (al.name.startswith("experiments.round19_")
                        or al.name.startswith("experiments.round18_")) \
                        and not al.name.startswith(own_pkg):
                    sibling.append(al.name)
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            top = mod.split(".")[0]
            if top in FORBIDDEN_MODULES:
                forbidden.append(mod)
            if (mod.startswith("experiments.round19_")
                    or mod.startswith("experiments.round18_")) \
                    and not mod.startswith(own_pkg):
                sibling.append(mod)
            for al in node.names:
                if al.name in FORBIDDEN_MODULES:
                    forbidden.append(al.name)
    return {"float_literals": floats, "forbidden_imports": forbidden,
            "sibling_imports": sibling}


def read_text(path) -> str:
    return path.read_text(encoding="utf-8")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))
