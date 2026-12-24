"""Round-20 lane ``round20_algebra_ca_control`` (prefix ``R20ACC-``).

Owned paths: ``experiments/round20_algebra_ca_control/**`` and
``tests/test_round20_algebra_ca_control.py``.

Self-contained exact synthesis/extension of committed Round-19 results:
linear partition-to-subspace dictionary and representability losses, the
non-coset AND and Ingleton witnesses, tensor restriction in the corrected
graph/partition model, Rule-150 inverse/support/layout coordinates and
corrected canonical word-metric endpoints, interactive time-unrolling and
Ashby/good-regulator scope, and resource/planar/interface tradeoffs.

Exact arithmetic only: Python ``int``, ``fractions.Fraction`` for rational
linear algebra, GF(2) bit masks and finite partitions.  No float, RNG, wall
clock, third-party package or sibling-lane import enters this module.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

FIELD_MOD = {"F2": 2, "F3": 3, "F5": 5, "F7": 7, "F11": 11}


# ===========================================================================
# Exact field / matrix linear algebra
# ===========================================================================

def field_mod(field: str) -> Optional[int]:
    if field == "Q":
        return None
    return FIELD_MOD[field]


def sc(x, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x)
    return int(x) % p


def s_zero(field: str):
    return sc(0, field)


def s_one(field: str):
    return sc(1, field)


def s_add(x, y, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x) + Fraction(y)
    return (int(x) + int(y)) % p


def s_sub(x, y, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x) - Fraction(y)
    return (int(x) - int(y)) % p


def s_mul(x, y, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x) * Fraction(y)
    return (int(x) * int(y)) % p


def s_neg(x, field: str):
    p = field_mod(field)
    if p is None:
        return -Fraction(x)
    return (-int(x)) % p


def s_is_zero(x, field: str) -> bool:
    p = field_mod(field)
    if p is None:
        return Fraction(x) == 0
    return int(x) % p == 0


def s_inv(x, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(1) / Fraction(x)
    return pow(int(x) % p, p - 2, p)


def mat(rows: Sequence[Sequence[Any]], field: str) -> List[List[Any]]:
    return [[sc(x, field) for x in row] for row in rows]


def mat_zero(r: int, c: int, field: str) -> List[List[Any]]:
    return [[s_zero(field) for _ in range(c)] for _ in range(r)]


def mat_eye(n: int, field: str) -> List[List[Any]]:
    M = mat_zero(n, n, field)
    for i in range(n):
        M[i][i] = s_one(field)
    return M


def mat_stack(*mats: Sequence[Sequence[Sequence[Any]]], field: str = "Q"):
    out: List[List[Any]] = []
    for M in mats:
        for row in M:
            out.append([sc(x, field) for x in row])
    return out


def mat_mul(A, B, field: str):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    if ca != rb:
        raise ValueError("mat_mul dimension mismatch")
    C = mat_zero(ra, cb, field)
    for i in range(ra):
        for k in range(ca):
            if s_is_zero(A[i][k], field):
                continue
            for j in range(cb):
                C[i][j] = s_add(C[i][j], s_mul(A[i][k], B[k][j], field), field)
    return C


def rref_with_transform(M, field: str):
    A = [[sc(x, field) for x in row] for row in M]
    rows = len(A)
    cols = len(A[0]) if rows else 0
    E = mat_eye(rows, field)
    piv: List[int] = []
    r = 0
    for c in range(cols):
        pr = None
        for i in range(r, rows):
            if not s_is_zero(A[i][c], field):
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        E[r], E[pr] = E[pr], E[r]
        inv = s_inv(A[r][c], field)
        A[r] = [s_mul(inv, x, field) for x in A[r]]
        E[r] = [s_mul(inv, x, field) for x in E[r]]
        for i in range(rows):
            if i != r and not s_is_zero(A[i][c], field):
                fac = A[i][c]
                A[i] = [s_sub(A[i][j], s_mul(fac, A[r][j], field), field)
                        for j in range(cols)]
                E[i] = [s_sub(E[i][j], s_mul(fac, E[r][j], field), field)
                        for j in range(rows)]
        piv.append(c)
        r += 1
        if r == rows:
            break
    return A, E, piv


def rref(M, field: str):
    A, _, piv = rref_with_transform(M, field)
    return A, piv


def rank(M, field: str) -> int:
    if not M:
        return 0
    return len(rref(M, field)[1])


def is_rowspace_contained(L, M, field: str) -> bool:
    if not L:
        return True
    return rank(M, field) == rank(mat_stack(M, L, field=field), field)


def factor_matrix(L, M, field: str):
    """Return A with A M = L, or None."""
    if not L:
        return []
    if not is_rowspace_contained(L, M, field):
        return None
    n = len(L[0])
    R, E, piv = rref_with_transform(M, field)
    r = len(piv)
    k = len(M)
    l = len(L)
    A = mat_zero(l, k, field)
    for t in range(l):
        row = [sc(x, field) for x in L[t]]
        coeffs = [row[piv[i]] for i in range(r)]
        for j in range(k):
            acc = s_zero(field)
            for i in range(r):
                acc = s_add(acc, s_mul(coeffs[i], E[i][j], field), field)
            A[t][j] = acc
    prod = mat_mul(A, M, field)
    if len(prod) != len(L):
        return None
    for i in range(l):
        for j in range(n):
            if s_sub(prod[i][j], sc(L[i][j], field), field) != s_zero(field):
                return None
    return A


def kernel_dim(M, field: str) -> int:
    if not M:
        return 0
    return len(M[0]) - rank(M, field)


def kernel_basis(M, field: str):
    if not M:
        return []
    n = len(M[0])
    R, piv = rref(M, field)
    free = [c for c in range(n) if c not in piv]
    basis = []
    for f in free:
        v = [s_zero(field) for _ in range(n)]
        v[f] = s_one(field)
        for i, p in enumerate(piv):
            v[p] = s_neg(R[i][f], field)
        basis.append(v)
    return basis


def mat_vec_mul(M, v, field: str):
    out = []
    for row in M:
        acc = s_zero(field)
        for a, b in zip(row, v):
            acc = s_add(acc, s_mul(a, b, field), field)
        out.append(acc)
    return out


def period_subspace_dim(values: Sequence[Any], field: str, n: int) -> int:
    """dim{l in F_2^n : values[x xor l] == values[x] for all x}."""
    periods = [l for l in range(1 << n)
               if all(values[x ^ l] == values[x] for x in range(1 << n))]
    if not periods:
        return 0
    rows = [[(l >> j) & 1 for j in range(n)] for l in periods]
    return rank(rows, "F2")


# ===========================================================================
# Partitions, class counts, refinement lattice
# ===========================================================================

def class_count(part: Sequence[Any]) -> int:
    return len(set(part))


def joint_class_counts(partitions: Sequence[Sequence[Any]], n_x: int) -> Dict[int, int]:
    k = len(partitions)
    counts: Dict[int, int] = {0: 1}
    for mask in range(1, 1 << k):
        idx = [i for i in range(k) if (mask >> i) & 1]
        seen = set()
        for x in range(n_x):
            seen.add(tuple(partitions[i][x] for i in idx))
        counts[mask] = len(seen)
    return counts


def log_submodularity_violations(counts: Dict[int, int]) -> int:
    """Violations of H(A)+H(B) >= H(A u B)+H(A cap B) in product form."""
    masks = sorted(counts)
    bad = 0
    for a in masks:
        for b in masks:
            if counts[a] * counts[b] < counts[a | b] * counts[a & b]:
                bad += 1
    return bad


def raw_submodularity_violations(counts: Dict[int, int]) -> int:
    masks = sorted(counts)
    bad = 0
    for a in masks:
        for b in masks:
            if counts[a] + counts[b] < counts[a | b] + counts[a & b]:
                bad += 1
    return bad


def ingleton_product(counts: Dict[int, int]) -> Tuple[int, int]:
    lhs = counts[1] * counts[2] * counts[7] * counts[11] * counts[12]
    rhs = counts[3] * counts[5] * counts[9] * counts[6] * counts[10]
    return lhs, rhs


def partition_refines(pi: Sequence[Any], sigma: Sequence[Any]) -> bool:
    """pi refines sigma (every pi-class is inside a sigma-class)."""
    seen: Dict[Any, Any] = {}
    for a, b in zip(pi, sigma):
        if a in seen and seen[a] != b:
            return False
        seen[a] = b
    return True


def partition_meet(p: Sequence[Any], q: Sequence[Any]) -> List[Tuple[Any, Any]]:
    return list(zip(p, q))


def partition_join(p: Sequence[Any], q: Sequence[Any]) -> List[int]:
    n = len(p)
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(n):
        for j in range(i + 1, n):
            if p[i] == p[j] or q[i] == q[j]:
                union(i, j)
    roots = {}
    out = []
    for i in range(n):
        r = find(i)
        if r not in roots:
            roots[r] = len(roots)
        out.append(roots[r])
    return out


def set_partitions(n: int) -> List[List[int]]:
    """All set partitions of {0..n-1} as restricted growth strings."""
    out: List[List[int]] = []

    def rec(prefix: List[int], mx: int):
        if len(prefix) == n:
            out.append(prefix[:])
            return
        for v in range(mx + 2):
            prefix.append(v)
            rec(prefix, max(mx, v))
            prefix.pop()

    rec([0], 0)
    return out


def fiber_sizes(part: Sequence[Any]) -> List[int]:
    counts: Dict[Any, int] = {}
    for v in part:
        counts[v] = counts.get(v, 0) + 1
    return sorted(counts.values())


def is_coset_partition_f2(values: Sequence[int], n: int) -> bool:
    """True iff values: F_2^n -> image is a coset partition of some subspace."""
    part = list(values)
    fs = fiber_sizes(part)
    if len(set(fs)) != 1:
        return False
    block0 = [x for x in range(1 << n) if part[x] == part[0]]
    if not block0:
        return False
    if len(block0) & (len(block0) - 1):
        return False
    zero = block0[0]
    K = {x ^ zero for x in block0}
    if 0 not in K:
        return False
    if any((a ^ b) not in K for a in K for b in K):
        return False
    for x in range(1 << n):
        coset = {k ^ x for k in K}
        if {y for y in range(1 << n) if part[y] == part[x]} != coset:
            return False
    return True


# ===========================================================================
# Subspace arrangements and Ingleton
# ===========================================================================

def canonical_basis_key(basis: Sequence[Sequence[Any]], field: str):
    if not basis:
        return ()
    R, piv = rref(basis, field)
    rows = [tuple(R[i]) for i in range(len(piv))]
    return tuple(rows)


def subspaces_f2_2() -> List[List[List[int]]]:
    opts = [
        [],
        [[1, 0]],
        [[0, 1]],
        [[1, 1]],
        [[1, 0], [0, 1]],
    ]
    keys = {}
    for b in opts:
        keys[canonical_basis_key(b, "F2")] = b
    return list(keys.values())


def subspace_profile(subspaces: Sequence[Sequence[Sequence[Any]]],
                     field: str) -> Dict[int, int]:
    k = len(subspaces)
    out: Dict[int, int] = {}
    for mask in range(1, 1 << k):
        basis: List[List[Any]] = []
        for i in range(k):
            if (mask >> i) & 1:
                for row in subspaces[i]:
                    basis.append([sc(x, field) for x in row])
        out[mask] = rank(basis, field) if basis else 0
    out[0] = 0
    return out


def ingleton_subspace_expression(rho: Dict[int, int]) -> Tuple[int, int]:
    lhs = rho[1] + rho[2] + rho[7] + rho[11] + rho[12]
    rhs = rho[3] + rho[5] + rho[9] + rho[6] + rho[10]
    return lhs, rhs


def pairwise_independent_vectors(vectors: Sequence[Sequence[Any]], field: str) -> bool:
    for a, b in combinations(range(len(vectors)), 2):
        if rank([list(vectors[a]), list(vectors[b])], field) != 2:
            return False
    return True


# ===========================================================================
# Tensors, flattenings, graph-state cut rank
# ===========================================================================

def flatten_tensor(tensor: Sequence[Any], dims: Sequence[int],
                   left_axes: Sequence[int], field: str):
    """Mixed-radix flattening: rows = left axes, cols = remaining axes."""
    k = len(dims)
    left = list(left_axes)
    right = [i for i in range(k) if i not in left]
    strides = [1] * k
    for i in range(k - 2, -1, -1):
        strides[i] = strides[i + 1] * dims[i + 1]
    ldim = 1
    for i in left:
        ldim *= dims[i]
    rdim = 1
    for i in right:
        rdim *= dims[i]
    M = mat_zero(ldim, rdim, field)
    for idx, val in enumerate(tensor):
        coords = []
        rem = idx
        for i in range(k):
            coords.append((rem // strides[i]) % dims[i])
        li = 0
        for i in left:
            li = li * dims[i] + coords[i]
        ri = 0
        for i in right:
            ri = ri * dims[i] + coords[i]
        M[li][ri] = s_add(M[li][ri], sc(val, field), field)
    return M


def apply_local_matrix(tensor: Sequence[Any], dims: Sequence[int], axis: int,
                       A: Sequence[Sequence[Any]], field: str):
    k = len(dims)
    new_dims = list(dims)
    new_dims[axis] = len(A)
    total = 1
    for d in new_dims:
        total *= d
    out = [s_zero(field) for _ in range(total)]
    strides_old = [1] * k
    for i in range(k - 2, -1, -1):
        strides_old[i] = strides_old[i + 1] * dims[i + 1]
    strides_new = [1] * k
    for i in range(k - 2, -1, -1):
        strides_new[i] = strides_new[i + 1] * new_dims[i + 1]
    for idx, val in enumerate(tensor):
        if s_is_zero(val, field):
            continue
        coords = []
        rem = idx
        for i in range(k):
            coords.append((rem // strides_old[i]) % dims[i])
        old = coords[axis]
        for new in range(new_dims[axis]):
            coeff = A[new][old]
            if s_is_zero(coeff, field):
                continue
            ni = 0
            for i in range(k):
                c = new if i == axis else coords[i]
                ni += c * strides_new[i]
            out[ni] = s_add(out[ni], s_mul(coeff, val, field), field)
    return out, new_dims


def deterministic_cell_tensor(values: Sequence[int], n_bits: int) -> List[int]:
    """3-cell paired tensor T_F = sum_x |x_0,y_0>|x_1,y_1>|x_2,y_2>."""
    if n_bits != 3:
        raise ValueError("deterministic_cell_tensor is declared for 3 cells")
    tensor = [0] * (4 ** 3)
    for x in range(8):
        y = values[x]
        x0, x1, x2 = (x >> 2) & 1, (x >> 1) & 1, x & 1
        y0, y1, y2 = (y >> 2) & 1, (y >> 1) & 1, y & 1
        s0 = x0 * 2 + y0
        s1 = x1 * 2 + y1
        s2 = x2 * 2 + y2
        tensor[s0 * 16 + s1 * 4 + s2] += 1
    return tensor


def cut_ranks_cells(tensor: Sequence[Any], dims: Sequence[int],
                    field: str) -> Dict[int, int]:
    k = len(dims)
    out = {}
    for mask in range(1 << k):
        axes = [i for i in range(k) if (mask >> i) & 1]
        out[mask] = rank(flatten_tensor(tensor, dims, axes, field), field)
    return out


def graph_state_tensor(adj: Sequence[Sequence[int]]) -> List[int]:
    """Graph-state tensor |G_A> = sum_x (-1)^{q_A(x)} |x> over Q.

    Axis i is the most-significant mixed-radix coordinate, matching
    ``flatten_tensor``; vertex i therefore reads bit ``n-1-i`` of the flat index.
    """
    n = len(adj)
    tensor = []
    for x in range(1 << n):
        bits = [(x >> (n - 1 - i)) & 1 for i in range(n)]
        q = 0
        for i in range(n):
            if not bits[i]:
                continue
            for j in range(i + 1, n):
                if adj[i][j] and bits[j]:
                    q ^= 1
        tensor.append(-1 if q else 1)
    return tensor


def gf2_submatrix_rank(adj: Sequence[Sequence[int]], rows: Sequence[int],
                       cols: Sequence[int]) -> int:
    M = [[adj[i][j] for j in cols] for i in rows]
    return rank(M, "F2")


# ===========================================================================
# GF(2) polynomial ring R_n = GF(2)[S]/(S^n+1) and Rule 150
# ===========================================================================

def mask_exponents(mask: int) -> List[int]:
    return [e for e in range(mask.bit_length()) if (mask >> e) & 1]


def ring_mul(a: int, b: int, n: int) -> int:
    """Multiplication in GF(2)[S]/(S^n+1); char 2 means S^n = 1."""
    out = 0
    for e in mask_exponents(a):
        rb = ((b << e) | (b >> (n - e))) & ((1 << n) - 1) if e else b & ((1 << n) - 1)
        out ^= rb
    return out


def ring_pow(a: int, k: int, n: int) -> int:
    out = 1
    base = a & ((1 << n) - 1)
    e = k
    while e > 0:
        if e & 1:
            out = ring_mul(out, base, n)
        base = ring_mul(base, base, n)
        e >>= 1
    return out


def poly_deg(a: int) -> int:
    return a.bit_length() - 1


def poly_mod(a: int, b: int) -> int:
    db = poly_deg(b)
    while a and poly_deg(a) >= db:
        a ^= b << (poly_deg(a) - db)
    return a


def poly_gcd(a: int, b: int) -> int:
    while b:
        a, b = b, poly_mod(a, b)
    return a


def rotl_bits(mask: int, shift: int, n: int) -> int:
    shift %= n
    full = (1 << n) - 1
    return ((mask << shift) | (mask >> (n - shift))) & full if shift else mask & full


def gf2_row_rank(rows: Sequence[int]) -> int:
    basis: Dict[int, int] = {}
    for row in rows:
        x = row
        while x:
            b = x.bit_length() - 1
            if b in basis:
                x ^= basis[b]
            else:
                basis[b] = x
                break
    return len(basis)


def transfer_rank_f2(mask: int, n: int) -> int:
    full = (1 << n) - 1
    rows = [rotl_bits(mask & full, i, n) for i in range(n)]
    return gf2_row_rank(rows)


def rule150_mask(n: int) -> int:
    return 1 | (1 << 1) | (1 << (n - 1))


def closed_form_Q_mask(n: int) -> int:
    k = (n - 1) // 3
    m = 1
    for i in range(1, k + 1):
        m |= 1 << ((3 * i) % n)
        m |= 1 << ((-3 * i) % n)
    return m


def rule150_order(n: int, cap: int = 200000):
    """Exact order of P_n in R_n; returns (d, first_monomial_power, capped)."""
    P = rule150_mask(n)
    cur = 1
    for j in range(1, cap + 1):
        cur = ring_mul(cur, P, n)
        if cur == 1:
            return j, None, False
        if j < cap and cur & (cur - 1) == 0:
            # monomial S^e with e != 0 is a nontrivial <S> intersection
            return None, (j, mask_exponents(cur)[0]), True
    return None, None, True


def gcd_int(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def units_mod_n_noimport(n: int) -> List[int]:
    return [m for m in range(1, n) if gcd_int(m, n) == 1]


def decimate_mask(mask: int, m: int, n: int) -> int:
    out = 0
    for e in mask_exponents(mask):
        out |= 1 << ((m * e) % n)
    return out


def cyclic_radius(mask: int, n: int) -> int:
    exps = mask_exponents(mask)
    if not exps:
        return 0
    return max(min(e, n - e) for e in exps)


def cyclic_span(mask: int, n: int) -> int:
    exps = sorted(mask_exponents(mask))
    w = len(exps)
    if w <= 1:
        return w
    gaps = [exps[i + 1] - exps[i] for i in range(w - 1)]
    gaps.append(exps[0] + n - exps[-1])
    return n - max(gaps) + 1


def weight(mask: int) -> int:
    return bin(mask).count("1")


def lambda_support(mask: int) -> int:
    return weight(mask) // 2


def min_decimation_radius(mask: int, n: int) -> int:
    return min(cyclic_radius(decimate_mask(mask, m, n), n)
               for m in units_mod_n_noimport(n))


def min_decimation_span_radius(mask: int, n: int) -> int:
    return min(cyclic_span(decimate_mask(mask, m, n), n) // 2
               for m in units_mod_n_noimport(n))


def bfs_word_metric(n: int, max_states: int):
    """Exact BFS word metric in <S, S^{-1}, P_n> (monoid length)."""
    P = rule150_mask(n)
    gens = [1 << 1, 1 << (n - 1), P]
    full = (1 << n) - 1
    dist = {1: 0}
    frontier = [1]
    d = 0
    while frontier:
        nxt = []
        d += 1
        for g in frontier:
            for gen in gens:
                h = ring_mul(g, gen, n) & full
                if h not in dist:
                    if len(dist) >= max_states:
                        return None
                    dist[h] = d
                    nxt.append(h)
        frontier = nxt
    return dist


# ===========================================================================
# Interactive frames, controllers, belief DP, time unrolling
# ===========================================================================

def frame_initial_observations(frame: Dict[str, Any]) -> List[int]:
    return sorted({frame["h0"][x] for x in frame["X0"]})


def simulate_controller(frame: Dict[str, Any], alpha, beta, m: int) -> bool:
    T = frame["T"]
    X0 = frame["X0"]
    D = frame["D"]
    A = frame["A"]
    delta = frame["delta"]
    h = frame["h"]
    h0 = frame["h0"]
    target = set(frame["target"])
    for x0 in X0:
        for dword in product(range(D), repeat=T):
            x = x0
            c = 0
            y = h0[x]
            for t in range(T):
                a = alpha[c][y]
                c_next = beta[c][y] if m > 1 else 0
                x = delta[x][dword[t]][a]
                if t + 1 < T:
                    y = h[x][a]
                c = c_next
            if x not in target:
                return False
    return True


def count_controllers(frame: Dict[str, Any], m: int) -> Dict[str, Any]:
    Y = frame["Y"]
    A = frame["A"]
    alpha_maps = list(product(range(A), repeat=m * Y))
    beta_maps = list(product(range(m), repeat=m * Y))
    total = 0
    wins = 0
    for am in alpha_maps:
        alpha = [[am[c * Y + y] for y in range(Y)] for c in range(m)]
        for bm in beta_maps:
            beta = [[bm[c * Y + y] for y in range(Y)] for c in range(m)]
            total += 1
            if simulate_controller(frame, alpha, beta, m):
                wins += 1
    return {"m": m, "total": total, "wins": wins}


def count_open_loop(frame: Dict[str, Any]) -> Dict[str, Any]:
    T = frame["T"]
    A = frame["A"]
    D = frame["D"]
    delta = frame["delta"]
    target = set(frame["target"])
    total = 0
    wins = 0
    for seq in product(range(A), repeat=T):
        total += 1
        ok = True
        for x0 in frame["X0"]:
            for dword in product(range(D), repeat=T):
                x = x0
                for t in range(T):
                    x = delta[x][dword[t]][seq[t]]
                if x not in target:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            wins += 1
    return {"total": total, "wins": wins}


def winning_open_loop_sequences(frame: Dict[str, Any]) -> List[Tuple[int, ...]]:
    T = frame["T"]
    A = frame["A"]
    D = frame["D"]
    delta = frame["delta"]
    target = set(frame["target"])
    wins = []
    for seq in product(range(A), repeat=T):
        ok = True
        for x0 in frame["X0"]:
            for dword in product(range(D), repeat=T):
                x = x0
                for t in range(T):
                    x = delta[x][dword[t]][seq[t]]
                if x not in target:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            wins.append(seq)
    return wins


def next_belief(frame: Dict[str, Any], B: frozenset, a: int) -> Dict[int, frozenset]:
    delta = frame["delta"]
    h = frame["h"]
    D = frame["D"]
    out: Dict[int, set] = {}
    for x in B:
        for d in range(D):
            nx = delta[x][d][a]
            y = h[nx][a]
            out.setdefault(y, set()).add(nx)
    return {y: frozenset(s) for y, s in out.items()}


def belief_dp(frame: Dict[str, Any]) -> Dict[str, Any]:
    T = frame["T"]
    A = frame["A"]
    delta = frame["delta"]
    h = frame["h"]
    D = frame["D"]
    target = frozenset(frame["target"])
    X = frame["X"]
    all_subsets = [frozenset(s) for r in range(X + 1)
                   for s in combinations(range(X), r)]

    def win_r(B: frozenset, r: int, memo) -> bool:
        key = (B, r)
        if key in memo:
            return memo[key]
        if r == 0:
            ans = B <= target
        else:
            ans = False
            for a in range(A):
                nxt = next_belief(frame, B, a)
                if not nxt:
                    continue
                if all(win_r(nb, r - 1, memo) for nb in nxt.values()):
                    ans = True
                    break
        memo[key] = ans
        return ans

    memo: Dict[Any, bool] = {}
    per_y0 = {}
    for y0 in frame_initial_observations(frame):
        B0 = frozenset(x for x in frame["X0"] if frame["h0"][x] == y0)
        per_y0[str(y0)] = win_r(B0, T, memo)
    return {"win": all(per_y0.values()) if per_y0 else False,
            "per_initial_observation": per_y0,
            "memo_entries": len(memo)}


def reachable_observation_histories(frame: Dict[str, Any]):
    """All observation histories reachable at decision times t=0..T-1."""
    T = frame["T"]
    D = frame["D"]
    delta = frame["delta"]
    h = frame["h"]
    h0 = frame["h0"]
    states_by_tuple: Dict[Tuple[int, ...], set] = {}

    def dfs(x: int, t: int, hist: Tuple[int, ...]):
        states_by_tuple.setdefault(hist, set()).add(x)
        if t == T:
            return
        for d in range(D):
            for a in range(frame["A"]):
                nx = delta[x][d][a]
                if t < T - 1:
                    y = h[nx][a]
                    dfs(nx, t + 1, hist + (y,))
                else:
                    dfs(nx, t + 1, hist)

    for x0 in frame["X0"]:
        dfs(x0, 0, (h0[x0],))
    # keep only decision histories (length <= T)
    decision_histories = sorted(h for h in states_by_tuple if len(h) <= T)
    return decision_histories


def count_history_policies(frame: Dict[str, Any]) -> Dict[str, Any]:
    """Exact brute-force over reachable observation-history strategies."""
    hist = reachable_observation_histories(frame)
    A = frame["A"]
    T = frame["T"]
    X0 = frame["X0"]
    D = frame["D"]
    delta = frame["delta"]
    h = frame["h"]
    target = set(frame["target"])
    total = 0
    wins = 0
    for choices in product(range(A), repeat=len(hist)):
        policy = dict(zip(hist, choices))
        total += 1
        ok = True
        for x0 in X0:
            for dword in product(range(D), repeat=T):
                x = x0
                hcur = (frame["h0"][x],)
                for t in range(T):
                    a = policy[hcur]
                    x = delta[x][dword[t]][a]
                    if t + 1 < T:
                        hcur = hcur + (h[x][a],)
                if x not in target:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            wins += 1
    return {"history_count": len(hist), "total": total, "wins": wins}


def full_observation_histories(frame: Dict[str, Any]) -> List[Tuple[int, ...]]:
    T = frame["T"]
    Y = frame["Y"]
    y0s = sorted({frame["h0"][x] for x in frame["X0"]})
    hists: List[Tuple[int, ...]] = []
    for y0 in y0s:
        hists.append((y0,))
        for t in range(1, T):
            for tail in product(range(Y), repeat=t):
                hists.append((y0,) + tail)
    return hists


def works_history_policy(frame: Dict[str, Any], policy: Dict[Tuple[int, ...], int]) -> bool:
    T = frame["T"]
    X0 = frame["X0"]
    D = frame["D"]
    delta = frame["delta"]
    h = frame["h"]
    target = set(frame["target"])
    for x0 in X0:
        for dword in product(range(D), repeat=T):
            x = x0
            hcur = (frame["h0"][x],)
            for t in range(T):
                a = policy[hcur]
                x = delta[x][dword[t]][a]
                if t + 1 < T:
                    hcur = hcur + (h[x][a],)
            if x not in target:
                return False
    return True


def count_history_policies_full_obs(frame: Dict[str, Any]) -> Dict[str, Any]:
    """Enumerate policies on all observation histories (including unreachable)."""
    hist = full_observation_histories(frame)
    A = frame["A"]
    total = 0
    wins = 0
    for choices in product(range(A), repeat=len(hist)):
        policy = dict(zip(hist, choices))
        total += 1
        if works_history_policy(frame, policy):
            wins += 1
    return {"history_count": len(hist), "total": total, "wins": wins}


def count_joint_open_loop(frame0: Dict[str, Any], frame1: Dict[str, Any]) -> Dict[str, Any]:
    s0 = set(winning_open_loop_sequences(frame0))
    s1 = set(winning_open_loop_sequences(frame1))
    return {"total": max(frame0["A"], frame1["A"]) ** frame0["T"],
            "wins_in_frame0": len(s0), "wins_in_frame1": len(s1),
            "common_wins": len(s0 & s1), "common_sequences": [list(x) for x in sorted(s0 & s1)]}


def count_joint_controllers(frame0: Dict[str, Any], frame1: Dict[str, Any], m: int) -> Dict[str, Any]:
    Y = frame0["Y"]
    A = frame0["A"]
    total = 0
    wins = 0
    for am in product(range(A), repeat=m * Y):
        alpha = [[am[c * Y + y] for y in range(Y)] for c in range(m)]
        for bm in product(range(m), repeat=m * Y):
            beta = [[bm[c * Y + y] for y in range(Y)] for c in range(m)]
            total += 1
            if (simulate_controller(frame0, alpha, beta, m)
                    and simulate_controller(frame1, alpha, beta, m)):
                wins += 1
    return {"m": m, "total": total, "wins": wins}


def count_joint_history_policies_full_obs(frame0: Dict[str, Any], frame1: Dict[str, Any]) -> Dict[str, Any]:
    hist = full_observation_histories(frame0)
    A = frame0["A"]
    total = 0
    wins = 0
    for choices in product(range(A), repeat=len(hist)):
        policy = dict(zip(hist, choices))
        total += 1
        if works_history_policy(frame0, policy) and works_history_policy(frame1, policy):
            wins += 1
    return {"history_count": len(hist), "total": total, "wins": wins}


def interaction_tree_report(frame: Dict[str, Any], policy: Dict[Tuple[int, ...], int]
                            ) -> Dict[str, Any]:
    T = frame["T"]
    X0 = frame["X0"]
    D = frame["D"]
    delta = frame["delta"]
    h = frame["h"]
    target = set(frame["target"])
    nodes = 0
    leaves = 0
    accepted = 0
    obs_histories = set()

    def rec(x: int, t: int, hist: Tuple[int, ...]):
        nonlocal nodes, leaves, accepted
        nodes += 1
        obs_histories.add(hist)
        if t == T:
            leaves += 1
            if x in target:
                accepted += 1
            return
        a = policy[hist]
        for d in range(D):
            nx = delta[x][d][a]
            if t + 1 < T:
                rec(nx, t + 1, hist + (h[nx][a],))
            else:
                rec(nx, t + 1, hist)

    for x0 in X0:
        rec(x0, 0, (frame["h0"][x0],))
    return {"nodes": nodes, "leaves": leaves, "accepted": accepted,
            "distinct_observation_histories": len(obs_histories),
            "all_leaves_accepted": leaves > 0 and accepted == leaves}


def ceil_log2(q: int) -> int:
    return (q - 1).bit_length() if q > 0 else 0


def unroll_controller_dag(frame: Dict[str, Any], alpha, beta, m: int) -> Dict[str, Any]:
    """Time-unrolled finite DAG certificate for a finite-state controller."""
    T = frame["T"]
    X0 = frame["X0"]
    D = frame["D"]
    delta = frame["delta"]
    h = frame["h"]
    h0 = frame["h0"]
    target = set(frame["target"])
    omega = [(x0, dword) for x0 in X0
             for dword in product(range(D), repeat=T)]
    N = len(omega)

    def idx(x0, dword):
        return omega.index((x0, dword))

    msgs: Dict[str, List[int]] = {}
    layers: Dict[str, int] = {}
    incoming: Dict[str, List[str]] = {}
    edges: List[str] = []

    def add_edge(name: str, vec: List[int], layer: int, inc: List[str]):
        msgs[name] = vec
        layers[name] = layer
        incoming[name] = inc
        edges.append(name)

    # sources
    for name in ["x0", "c0"] + [f"d{t}" for t in range(T)]:
        vec = []
        for x0, dword in omega:
            if name == "x0":
                vec.append(x0)
            elif name == "c0":
                vec.append(0)
            else:
                vec.append(dword[int(name[1:])])
        add_edge(name, vec, 0, [])

    def simulate(x0, dword):
        x = x0
        c = 0
        y = h0[x]
        trace = {"x0": x0, "c0": 0, "y0": y}
        for t in range(T):
            trace[f"d{t}"] = dword[t]
            trace[f"y{t}"] = y
            trace[f"c{t}"] = c
            trace[f"x{t}"] = x
            a = alpha[c][y]
            trace[f"a{t}"] = a
            c_next = beta[c][y] if m > 1 else 0
            x_next = delta[x][dword[t]][a]
            trace[f"c{t+1}"] = c_next
            trace[f"x{t+1}"] = x_next
            if t + 1 < T:
                trace[f"y{t+1}"] = h[x_next][a]
            x, c, y = x_next, c_next, (h[x_next][a] if t + 1 < T else y)
        trace["z"] = 1 if x in target else 0
        return trace

    traces = [simulate(x0, dword) for x0, dword in omega]

    add_edge("y0", [tr["y0"] for tr in traces], 1, ["x0"])
    for t in range(T):
        add_edge(f"a{t}", [tr[f"a{t}"] for tr in traces], 4 * t + 2,
                 [f"c{t}", f"y{t}"])
        add_edge(f"c{t+1}", [tr[f"c{t+1}"] for tr in traces], 4 * t + 4,
                 [f"c{t}", f"y{t}"])
        add_edge(f"x{t+1}", [tr[f"x{t+1}"] for tr in traces], 4 * t + 3,
                 [f"x{t}", f"d{t}", f"a{t}"])
        if t + 1 < T:
            add_edge(f"y{t+1}", [tr[f"y{t+1}"] for tr in traces], 4 * t + 5,
                     [f"x{t+1}", f"a{t}"])
    add_edge("z", [tr["z"] for tr in traces], 4 * T + 1, [f"x{T}"])

    source_edges = [name for name in edges if not incoming[name]]
    computed_edges = [name for name in edges if incoming[name]]
    class_counts = {name: class_count(msgs[name]) for name in edges}
    caps = {name: class_counts[name] for name in edges}

    local_failures: List[str] = []
    local_checks = 0
    for e in computed_edges:
        local_checks += 1
        mapping: Dict[Tuple[int, ...], int] = {}
        for i in range(N):
            key = tuple(msgs[inc][i] for inc in incoming[e])
            val = msgs[e][i]
            if key in mapping and mapping[key] != val:
                local_failures.append(e)
                break
            mapping[key] = val

    output_failures: List[str] = []
    for e in ["z"]:
        # z is decoded from x_T alone
        mapping: Dict[int, int] = {}
        for i in range(N):
            key = msgs[f"x{T}"][i]
            val = msgs[e][i]
            if key in mapping and mapping[key] != val:
                output_failures.append(e)
                break
            mapping[key] = val

    source_checks = len(source_edges)
    cap_failures = [e for e in edges if class_counts[e] > caps[e]]
    dag_checks = 0
    dag_failures: List[str] = []
    for e in computed_edges:
        dag_checks += 1
        if any(layers[e] <= layers[inc] for inc in incoming[e]):
            dag_failures.append(e)

    # closed-loop final-state consistency over Omega
    run_failures = []
    for i, (x0, dword) in enumerate(omega):
        tr = simulate(x0, dword)
        if tr[f"x{T}"] != traces[i][f"x{T}"] or tr["z"] != traces[i]["z"]:
            run_failures.append(i)

    return {
        "Omega": N,
        "vertices": len(source_edges) + len(computed_edges),
        "edges": len(edges),
        "source_edges": source_edges,
        "computed_edges": computed_edges,
        "local_kernel_checks": local_checks,
        "source_checks": source_checks,
        "output_checks": 1,
        "capacity_checks": len(edges),
        "dag_checks": dag_checks,
        "class_counts": class_counts,
        "sum_class_counts": sum(class_counts.values()),
        "sum_ceil_log2_bits": sum(ceil_log2(class_counts[e]) for e in edges),
        "depth": max(layers.values()),
        "failures": {
            "local": local_failures,
            "output": output_failures,
            "capacity": cap_failures,
            "dag": dag_failures,
            "run": run_failures,
        },
        "failure_count": (len(local_failures) + len(output_failures)
                          + len(cap_failures) + len(dag_failures) + len(run_failures)),
        "layers": layers,
    }


# ===========================================================================
# One-shot Ashby / good-regulator helpers
# ===========================================================================

def demand_lists(phi: Sequence[Sequence[int]], A: int,
                 goal: Iterable[int]) -> List[List[int]]:
    G = set(goal)
    return [[a for a in range(A) if phi[d][a] in G] for d in range(len(phi))]


def column_injective(phi: Sequence[Sequence[int]], D: int, A: int) -> bool:
    for a in range(A):
        if len({phi[d][a] for d in range(D)}) != D:
            return False
    return True


def hitting_number(demand: Sequence[Sequence[int]], A: int) -> int:
    for k in range(1, A + 1):
        for S in combinations(range(A), k):
            Sset = set(S)
            if all(any(a in Sset for a in R) for R in demand):
                return k
    return A + 1


def admissible_partition_count(demand: Sequence[Sequence[int]], D: int) -> Dict[str, Any]:
    parts = set_partitions(D)
    admissible = []
    for pi in parts:
        blocks: Dict[int, List[int]] = {}
        for d, b in enumerate(pi):
            blocks.setdefault(b, []).append(d)
        ok = True
        for ds in blocks.values():
            common = None
            for d in ds:
                s = set(demand[d])
                common = s if common is None else (common & s)
            if not common:
                ok = False
                break
        if ok:
            admissible.append(pi)
    return {"total_partitions": len(parts), "admissible_count": len(admissible),
            "admissible_partitions": admissible}


def ashby_scan(phi: Sequence[Sequence[int]], D: int, A: int, goal: Iterable[int]):
    """Exact scan over all deterministic strategies h: D -> A."""
    col_inj = column_injective(phi, D, A)
    R = demand_lists(phi, A, goal)
    violations = 0
    equalities = 0
    good_policies = []
    total = 0
    for h in product(range(A), repeat=D):
        total += 1
        V_D = D
        V_R = len(set(h))
        V_O = len({phi[d][h[d]] for d in range(D)})
        if col_inj and V_O * V_R < V_D:
            violations += 1
        if col_inj and V_O * V_R == V_D:
            equalities += 1
        if all(h[d] in R[d] for d in range(D)):
            good_policies.append(list(h))
    return {"column_injective": col_inj, "violations": violations,
            "equalities": equalities, "strategy_cases": total,
            "good_policy_count": len(good_policies),
            "good_policies": good_policies[:8]}


# ===========================================================================
# Resource / planar / interface tradeoff helpers
# ===========================================================================

def ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b


def ceil_root(q: int, k: int) -> int:
    m = 1
    while m ** k < q:
        m += 1
    return m


def factor_optima(q: int, M: int, max_k: int = 6) -> Dict[str, Any]:
    """Exact min active edges, min product, min class sum under factor cap M."""
    best_product = None
    best_sum = None
    min_active = None
    for k in range(1, max_k + 1):
        for fac in combinations_with_replacement(range(2, M + 1), k):
            p = 1
            for f in fac:
                p *= f
            if p >= q:
                if min_active is None:
                    min_active = k
                if best_product is None or p < best_product:
                    best_product = p
                s = sum(fac)
                if best_sum is None or s < best_sum:
                    best_sum = s
    return {"M": M, "min_active_edges": min_active,
            "min_comm_product": best_product, "min_sum_classes": best_sum}


def combinations_with_replacement(seq: Sequence[int], k: int):
    # tiny exact nondecreasing tuple enumerator (no itertools dependency issues)
    out = []

    def rec(start: int, cur: List[int]):
        if len(cur) == k:
            out.append(tuple(cur))
            return
        for i in range(start, len(seq)):
            cur.append(seq[i])
            rec(i, cur)
            cur.pop()

    rec(0, [])
    return out


# ===========================================================================
# JSON exact encoding
# ===========================================================================

def fit(x) -> Any:
    if x is None:
        return None
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return int(x.numerator)
        return [int(x.numerator), int(x.denominator)]
    if isinstance(x, bool) or isinstance(x, int) or isinstance(x, str):
        return x
    if isinstance(x, (list, tuple)):
        return [fit(y) for y in x]
    if isinstance(x, dict):
        return {str(k): fit(v) for k, v in x.items()}
    if isinstance(x, set) or isinstance(x, frozenset):
        return [fit(y) for y in sorted(x)]
    raise TypeError(f"non-exact value of type {type(x)}")
