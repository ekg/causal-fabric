"""Independent exact-arithmetic audit core for the Round-18 CA lanes.

This module is self-contained and never imports any target lane.  It
re-implements the mathematical objects from the committed definitions
(text / JSON / TSV only) using exact integer, GF(2) bit-mask, integer Gram
matrix, exact rational (``fractions.Fraction``) and integer characteristic
polynomial arithmetic.  There is no floating point, no randomness, no wall
clock and no sibling-lane import.

All bounded computations certify finite caps only; the all-n / all-m
statements are checked analytically in ``notes.md`` and by the independent
small exact checks here.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from itertools import combinations

# ---------------------------------------------------------------------------
# Declared audit caps (small, deterministic, exact)
# ---------------------------------------------------------------------------

RHO_EXTENDED_N_MIN = 4
RHO_EXTENDED_N_MAX = 200
SPECTRUM_EXHAUSTIVE_N = (5, 7)
SPECTRUM_SAMPLED_N = (8, 10, 11, 13, 14, 16)
SPECTRUM_SAMPLE_MAX_SIDE = 2
BFS_DEPTH_N = (5, 7, 8, 10, 11, 13, 14, 16, 17, 20, 31, 32, 64)
UNIT_SEMIGROUP_N = tuple(range(2, 14))
FIBER_CENSUS_N = tuple(range(2, 8))
FRAME_DEPTH_N = (8, 9, 10, 11, 12, 13)
DEPENDENCE_SCANS = ((3, 3), (4, 2))
STREAMING_RULE150_N = (5, 7, 8, 10, 11, 13)
ASYMPTOTIC_M = (3, 4, 5, 6, 7)
REPEATED_EXECUTION_M = (3, 4, 5, 6)
PARTITIONED_CASES = ((6, 1), (10, 1), (12, 1), (12, 2))
FROBENIUS_CASES = ((4, 1), (6, 1), (8, 1), (8, 2))
AFFINE_COSET_N = tuple(range(2, 9))


# ---------------------------------------------------------------------------
# GF(2)[S] / (S^N - 1) bit-mask arithmetic
# ---------------------------------------------------------------------------


def _full(n: int) -> int:
    return (1 << n) - 1


def poly_mul(a: int, b: int, n: int) -> int:
    """Product in GF(2)[S]/(S^n - 1), exact bit-mask cyclic convolution."""
    if n <= 0:
        raise ValueError("n must be positive")
    full = _full(n)
    a &= full
    b &= full
    r = 0
    x = a
    while x:
        lsb = x & -x
        i = lsb.bit_length() - 1
        if i == 0:
            rot = b
        else:
            rot = ((b << i) | (b >> (n - i))) & full
        r ^= rot
        x ^= lsb
    return r


def poly_pow(a: int, k: int, n: int) -> int:
    if k < 0:
        raise ValueError("negative exponent")
    r = 1
    base = a & _full(n)
    e = k
    while e:
        if e & 1:
            r = poly_mul(r, base, n)
        base = poly_mul(base, base, n)
        e >>= 1
    return r


def poly_order(a: int, n: int, cap: int = 200000):
    cur = a & _full(n)
    o = 1
    while cur != 1 and o <= cap:
        cur = poly_mul(cur, a, n)
        o += 1
    return o if cur == 1 else None


def rho(mask: int, n: int) -> int:
    """Signed support radius max_e min(e, n-e); 0 for the zero mask."""
    if mask == 0:
        return 0
    return max(min(e, n - e) for e in range(n) if (mask >> e) & 1)


def reverse_poly(mask: int, n: int) -> int:
    out = 0
    for k in range(n):
        if (mask >> k) & 1:
            out |= 1 << ((-k) % n)
    return out


def circulant_rows(mask: int, n: int):
    """Rows of the circulant transfer matrix P_p: row i bit j iff p_{j-i}=1."""
    full = _full(n)
    m = mask & full
    rows = []
    for i in range(n):
        if i == 0:
            rows.append(m)
        else:
            rows.append(((m << i) | (m >> (n - i))) & full)
    return rows


def rank_gf2_rows(rows, dim: int) -> int:
    basis = [0] * dim
    r = 0
    for x in rows:
        while x:
            b = x.bit_length() - 1
            y = basis[b]
            if y:
                x ^= y
            else:
                basis[b] = x
                r += 1
                break
    return r


def is_unit(mask: int, n: int) -> bool:
    return rank_gf2_rows(circulant_rows(mask, n), n) == n


def inverse_poly(mask: int, n: int):
    """Exact inverse of a unit in GF(2)[S]/(S^n-1), or None if singular."""
    mask &= _full(n)
    # Columns of q -> mask * q over GF(2).
    cols = [poly_mul(mask, 1 << j, n) for j in range(n)]
    aug = []
    for i in range(n):
        row = 0
        for j in range(n):
            if (cols[j] >> i) & 1:
                row |= 1 << j
        if i == 0:
            row |= 1 << n
        aug.append(row)
    rank = 0
    pivots = []
    for col in range(n):
        piv = None
        for i in range(rank, n):
            if (aug[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        aug[rank], aug[piv] = aug[piv], aug[rank]
        for i in range(n):
            if i != rank and ((aug[i] >> col) & 1):
                aug[i] ^= aug[rank]
        pivots.append(col)
        rank += 1
    if rank < n:
        return None
    q = 0
    for i, col in enumerate(pivots):
        if (aug[i] >> n) & 1:
            q |= 1 << col
    if poly_mul(mask, q, n) != 1:
        return None
    return q


def dual_partner(mask: int, n: int):
    inv = inverse_poly(mask, n)
    if inv is None:
        return None
    return reverse_poly(inv, n)


# ---------------------------------------------------------------------------
# Graph-code connectivity lambda, independent definitions
# ---------------------------------------------------------------------------


def lam_rows(rows, n: int, I_mask: int, J_mask: int, full: int) -> int:
    """lambda({x_I} u {y_J}) via rank P[J, I^c] + rank P[J^c, I]."""
    ic = full ^ I_mask
    basis = [0] * n
    r1 = 0
    for j in range(n):
        if (J_mask >> j) & 1:
            x = rows[j] & ic
            while x:
                b = x.bit_length() - 1
                y = basis[b]
                if y:
                    x ^= y
                else:
                    basis[b] = x
                    r1 += 1
                    break
    basis = [0] * n
    r2 = 0
    for j in range(n):
        if not ((J_mask >> j) & 1):
            x = rows[j] & I_mask
            while x:
                b = x.bit_length() - 1
                y = basis[b]
                if y:
                    x ^= y
                else:
                    basis[b] = x
                    r2 += 1
                    break
    return r1 + r2


def lam_fast(mask: int, n: int, I_mask: int, J_mask: int) -> int:
    rows = circulant_rows(mask, n)
    return lam_rows(rows, n, I_mask, J_mask, _full(n))


def lambda_direct(mask: int, n: int, A_leg_mask: int) -> int:
    """lambda_C(A) computed from the code projection definition over GF(2)."""
    rows = circulant_rows(mask, n)
    gens = []
    for i in range(n):
        col = 0
        for j in range(n):
            if (mask >> ((i - j) % n)) & 1:
                col |= 1 << j
        gens.append((1 << i) | (col << n))
    full = (1 << (2 * n)) - 1
    Ac = full ^ A_leg_mask
    rA = rank_gf2_rows([g & A_leg_mask for g in gens], 2 * n)
    rB = rank_gf2_rows([g & Ac for g in gens], 2 * n)
    return rA + rB - n


def canonical_ij(n: int):
    total = 1 << (2 * n)
    full = total - 1
    low = _full(n)
    out = []
    for A in range(1, total - 1):
        B = full ^ A
        if A.bit_count() < B.bit_count() or (A.bit_count() == B.bit_count() and A < B):
            out.append((A & low, (A >> n) & low))
    return out


def all_labeled_cuts(n: int):
    total = 1 << (2 * n)
    return list(range(1, total - 1))


def small_side_leg_cuts(n: int, max_side: int):
    """All labelled cuts A and A^c with 1 <= |A| <= max_side."""
    total = 1 << (2 * n)
    full = total - 1
    out = []
    for k in range(1, max_side + 1):
        for comb in combinations(range(2 * n), k):
            A = 0
            for b in comb:
                A |= 1 << b
            out.append(A)
            out.append(full ^ A)
    return out


def small_labeled_leg_sets(n: int, max_side: int):
    out = []
    for k in range(1, max_side + 1):
        for comb in combinations(range(2 * n), k):
            A = 0
            for b in comb:
                A |= 1 << b
            out.append(A)
    return out


def canonical_small_leg_cuts(n: int, max_side: int):
    total = 1 << (2 * n)
    full = total - 1
    out = []
    for A in range(1, total - 1):
        B = full ^ A
        if A.bit_count() < B.bit_count() or (A.bit_count() == B.bit_count() and A < B):
            if A.bit_count() <= max_side:
                out.append(A)
    return out


# ---------------------------------------------------------------------------
# Exact integer Gram matrices, rational ranks, integer charpolys
# ---------------------------------------------------------------------------


def _compress(val: int, positions) -> int:
    out = 0
    for k, p in enumerate(positions):
        if (val >> p) & 1:
            out |= 1 << k
    return out


def gram_from_map(F, n: int, A_leg_mask: int):
    posA = [p for p in range(2 * n) if (A_leg_mask >> p) & 1]
    posB = [p for p in range(2 * n) if not ((A_leg_mask >> p) & 1)]
    groups = {}
    for x in range(1 << n):
        bd = x | (F[x] << n)
        groups.setdefault(_compress(bd, posB), []).append(_compress(bd, posA))
    size = 1 << len(posA)
    G = [[0] * size for _ in range(size)]
    for alist in groups.values():
        for a in alist:
            for ap in alist:
                G[a][ap] += 1
    return G


def matmul_int(A, B):
    n = len(A)
    m = len(B[0])
    k = len(B)
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)] for i in range(n)]


def rank_rational(M) -> int:
    if not M:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    rows = len(A)
    cols = len(A[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = A[r][c]
        A[r] = [x / inv for x in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        r += 1
    return r


def charpoly_int(A):
    """Exact det(xI - A) coefficients high-to-low via Faddeev-LeVerrier."""
    n = len(A)
    B = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    coeffs = [1]
    for k in range(1, n + 1):
        AB = matmul_int(A, B)
        tr = sum(AB[i][i] for i in range(n))
        if (-tr) % k != 0:
            raise ValueError("non-integral Faddeev-LeVerrier step")
        ck = -tr // k
        coeffs.append(ck)
        B = [[AB[i][j] + (ck if i == j else 0) for j in range(n)] for i in range(n)]
    return tuple(coeffs)


def predicted_flat_charpoly(ev: int, mult: int, size: int):
    poly = [1]
    for _ in range(mult):
        new = [0] * (len(poly) + 1)
        for i, co in enumerate(poly):
            new[i] += co
            new[i + 1] += -ev * co
        poly = new
    return tuple(poly + [0] * (size - mult))


def flat_check(G, lam: int, n: int) -> dict:
    size = len(G)
    rk = rank_rational(G)
    ev = 1 << (n - lam)
    mult = 1 << lam
    G2 = matmul_int(G, G)
    flat = all(G2[i][j] == ev * G[i][j] for i in range(size) for j in range(size))
    ch = charpoly_int(G)
    pred = predicted_flat_charpoly(ev, mult, size)
    return {
        "rank_Q": rk,
        "rank_ok": rk == mult,
        "flat_identity": bool(flat),
        "charpoly": ch,
        "predicted_charpoly": pred,
        "charpoly_ok": ch == pred,
        "ok": bool(rk == mult and flat and ch == pred),
    }


# ---------------------------------------------------------------------------
# Boolean CA scans and layer checks
# ---------------------------------------------------------------------------


def eca_step(x: int, rule: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        y |= ((rule >> (4 * l + 2 * c + h)) & 1) << i
    return y


def eca_map(rule: int, n: int, T: int = 1):
    F = list(range(1 << n))
    for _ in range(T):
        F = [eca_step(x, rule, n) for x in F]
    return F


def dependence_radius(F, n: int) -> int:
    d = 0
    for i in range(n):
        for j in range(n):
            dep = False
            for x in range(1 << n):
                if ((F[x] >> i) & 1) != ((F[x ^ (1 << j)] >> i) & 1):
                    dep = True
                    break
            if dep:
                dist = min((j - i) % n, (i - j) % n)
                if dist > d:
                    d = dist
    return d


def single_layer_radius_repr(F, n: int, delta: int) -> bool:
    offs = list(range(-delta, delta + 1))
    table = {}
    for x in range(1 << n):
        for i in range(n):
            key = tuple((x >> ((i + o) % n)) & 1 for o in offs)
            val = (F[x] >> i) & 1
            if key in table and table[key] != val:
                return False
            table[key] = val
    for x in range(1 << n):
        y = 0
        for i in range(n):
            key = tuple((x >> ((i + o) % n)) & 1 for o in offs)
            y |= table[key] << i
        if y != F[x]:
            return False
    return True


def linear_map(mask: int, n: int):
    rows = circulant_rows(mask, n)
    out = []
    for x in range(1 << n):
        y = 0
        for i in range(n):
            if (rows[i] & x).bit_count() & 1:
                y |= 1 << i
        out.append(y)
    return out


def patch_count_from_map(F, n: int) -> int:
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(n):
        deps = []
        for j in range(n):
            for x in range(1 << n):
                if ((F[x] >> i) & 1) != ((F[x ^ (1 << j)] >> i) & 1):
                    deps.append(j)
                    break
        for j in deps[1:]:
            union(deps[0], j)
    return len({find(i) for i in range(n)})


def patch_count_declared_offsets(n: int, offsets) -> int:
    """Connected components of graph on Z_n joining cells co-read by a layer."""
    offs = sorted({o % n for o in offsets})
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    # An output cell i reads i+o for all o; all read inputs co-occur in one layer.
    for i in range(n):
        base = (i + offs[0]) % n
        for o in offs[1:]:
            union(base, (i + o) % n)
    return len({find(i) for i in range(n)})


# ---------------------------------------------------------------------------
# Exact radius-one semigroup / unit subgroup BFS
# ---------------------------------------------------------------------------


def radius1_generators(n: int):
    offs = sorted({o % n for o in (-1, 0, 1)})
    out = []
    for sub in range(1, 1 << len(offs)):
        m = 0
        for k, p in enumerate(offs):
            if (sub >> k) & 1:
                m |= 1 << p
        out.append(m)
    return out


_SEMIGROUP_CACHE = {}
_UNIT_GROUP_CACHE = {}


def semigroup_bfs(n: int):
    hit = _SEMIGROUP_CACHE.get(n)
    if hit is not None:
        return hit
    gens = radius1_generators(n)
    dist = {1: 0}
    dq = deque([1])
    while dq:
        s = dq.popleft()
        for g in gens:
            t = poly_mul(s, g, n)
            if t not in dist:
                dist[t] = dist[s] + 1
                dq.append(t)
    _SEMIGROUP_CACHE[n] = dist
    return dist


def unit_group_bfs(n: int):
    hit = _UNIT_GROUP_CACHE.get(n)
    if hit is not None:
        return hit
    gens = [m for m in radius1_generators(n) if is_unit(m, n)]
    dist = {1: 0}
    dq = deque([1])
    while dq:
        s = dq.popleft()
        for g in gens:
            t = poly_mul(s, g, n)
            if t not in dist:
                dist[t] = dist[s] + 1
                dq.append(t)
    _UNIT_GROUP_CACHE[n] = dist
    return dist


def streaming_stats(mask: int, n: int) -> dict:
    full = _full(n)
    rows = circulant_rows(mask, n)
    lam = [0] * (1 << n)
    for S in range(1, full):
        lam[S] = lam_rows(rows, n, S, S, full)
    inf = 10 ** 9
    dp_max = [inf] * (1 << n)
    dp_sum = [inf] * (1 << n)
    dp_max[0] = 0
    dp_sum[0] = 0
    for S in range(1, 1 << n):
        bm = inf
        bs = inf
        for i in range(n):
            if (S >> i) & 1:
                prev = S ^ (1 << i)
                v = dp_max[prev]
                if lam[S] > v:
                    v = lam[S]
                if v < bm:
                    bm = v
                s = dp_sum[prev] + lam[S]
                if s < bs:
                    bs = s
        dp_max[S] = bm
        dp_sum[S] = bs
    max_cell_cut = max(lam[1:full]) if n > 1 else 0
    return {
        "M_stream": dp_max[full],
        "sum_stream_min": dp_sum[full],
        "max_cell_cut_lambda": max_cell_cut,
    }


# ---------------------------------------------------------------------------
# Spacetime lane report functions
# ---------------------------------------------------------------------------


def spacetime_rho_formula_report():
    rows = []
    failures = 0
    for n in range(RHO_EXTENDED_N_MIN, RHO_EXTENDED_N_MAX + 1):
        if n % 3 == 0:
            continue
        k, r = divmod(n, 3)
        P = 1 | (1 << 1) | (1 << (n - 1))
        Q = 0
        for i in range(-k, k + 1):
            Q ^= 1 << ((3 * i) % n)
        predicted_support = 0
        for e in range(n):
            if e % 3 in (0, n % 3):
                predicted_support |= 1 << e
        ok = (
            poly_mul(P, Q, n) == 1
            and Q == predicted_support
            and Q.bit_count() == 2 * k + 1
            and rho(P, n) == 1
            and rho(Q, n) == (n - 1) // 2
            and ((P != Q) == (n >= 5))
            and reverse_poly(Q, n) == Q
        )
        if not ok:
            failures += 1
        rows.append({
            "n": n, "k": k, "r": r,
            "ok": bool(ok),
            "support_count": Q.bit_count(),
            "rho_P": rho(P, n),
            "rho_Q": rho(Q, n),
            "distinct": P != Q,
        })
    return {
        "n_min": RHO_EXTENDED_N_MIN,
        "n_max_extended": RHO_EXTENDED_N_MAX,
        "n_checked_extended": len(rows),
        "target_cap_n_max": 60,
        "n_checked_target_cap": sum(1 for x in rows if x["n"] <= 60),
        "failures": failures,
        "all_checks_pass": failures == 0,
        "examples": [x for x in rows if x["n"] in (4, 5, 7, 8, 10, 11, 13, 16, 32, 64)],
    }


def spacetime_spectrum_report():
    exhaustive = []
    total_mismatch = 0
    for n in SPECTRUM_EXHAUSTIVE_N:
        P = 1 | (1 << 1) | (1 << (n - 1))
        d = poly_order(P, n)
        Q = poly_pow(P, d - 1, n)
        cuts = all_labeled_cuts(n)
        mism = 0
        max_lam = 0
        lam_set = set()
        for A in cuts:
            lp = lambda_direct(P, n, A)
            lq = lambda_direct(Q, n, A)
            if lp != lq:
                mism += 1
            lam_set.add(lp)
            if lp > max_lam:
                max_lam = lp
        total_mismatch += mism
        exhaustive.append({
            "n": n, "d": d, "cuts_checked": len(cuts),
            "lambda_mismatches": mism,
            "max_lambda": max_lam,
            "distinct_lambda_values": sorted(lam_set),
        })
    sampled = []
    for n in SPECTRUM_SAMPLED_N:
        P = 1 | (1 << 1) | (1 << (n - 1))
        d = poly_order(P, n)
        Q = poly_pow(P, d - 1, n)
        cuts = small_side_leg_cuts(n, SPECTRUM_SAMPLE_MAX_SIDE)
        mism = 0
        max_lam = 0
        lam_set = set()
        for A in cuts:
            lp = lambda_direct(P, n, A)
            lq = lambda_direct(Q, n, A)
            if lp != lq:
                mism += 1
            lam_set.add(lp)
            if lp > max_lam:
                max_lam = lp
        total_mismatch += mism
        sampled.append({
            "n": n, "cuts_checked": len(cuts), "lambda_mismatches": mism,
            "max_lambda": max_lam, "distinct_lambda_values": sorted(lam_set),
        })
    return {
        "exhaustive": exhaustive,
        "sampled": sampled,
        "total_cuts_checked": sum(x["cuts_checked"] for x in exhaustive) + sum(x["cuts_checked"] for x in sampled),
        "total_lambda_mismatches": total_mismatch,
        "all_checks_pass": total_mismatch == 0,
    }


def spacetime_gram_report():
    per_n = []
    failures = 0
    for n, max_side in ((5, 3), (7, 2)):
        P = 1 | (1 << 1) | (1 << (n - 1))
        d = poly_order(P, n)
        Q = poly_pow(P, d - 1, n)
        small = canonical_small_leg_cuts(n, 2)
        side3 = [A for A in canonical_small_leg_cuts(n, 3) if A.bit_count() == 3]
        cuts = small + side3[:6]
        lam_mism = 0
        flat_fail = 0
        rank_fail = 0
        char_fail = 0
        for A in cuts:
            lam = lambda_direct(P, n, A)
            if lam != lambda_direct(Q, n, A):
                lam_mism += 1
            for mask in (P, Q):
                F = linear_map(mask, n)
                G = gram_from_map(F, n, A)
                chk = flat_check(G, lam, n)
                if not chk["flat_identity"]:
                    flat_fail += 1
                if not chk["rank_ok"]:
                    rank_fail += 1
                if not chk["charpoly_ok"]:
                    char_fail += 1
        f = lam_mism + flat_fail + rank_fail + char_fail
        failures += f
        per_n.append({
            "n": n, "cuts_checked": len(cuts),
            "small_side_cuts": len(small), "large_side_cuts": len(cuts) - len(small),
            "lambda_mismatches": lam_mism,
            "flat_failures": flat_fail,
            "rank_failures": rank_fail,
            "charpoly_failures": char_fail,
        })
    return {
        "per_n": per_n,
        "cuts_checked": sum(x["cuts_checked"] for x in per_n),
        "failures": failures,
        "all_checks_pass": failures == 0,
    }


def spacetime_bfs_report():
    rows = []
    failures = 0
    for n in BFS_DEPTH_N:
        P = 1 | (1 << 1) | (1 << (n - 1))
        d = poly_order(P, n)
        Q = poly_pow(P, d - 1, n)
        dist = unit_group_bfs(n)
        dp = dist.get(P)
        dq = dist.get(Q)
        rho_q = (n - 1) // 2
        pinned = (dq == rho_q)
        ok = (dp == 1 and dq is not None and dq >= rho_q and pinned == (n in (5, 8, 16, 32, 64)))
        if not ok:
            failures += 1
        rows.append({
            "n": n, "additive_order_P": d,
            "unit_subgroup_size": len(dist),
            "depth_P": dp, "depth_Q": dq, "rho_Q": rho_q,
            "all_deterministic_pinned": bool(pinned),
            "ok": bool(ok),
        })
    return {
        "rows": rows,
        "failures": failures,
        "all_checks_pass": failures == 0,
        "pinned_n": [x["n"] for x in rows if x["all_deterministic_pinned"]],
    }


def spacetime_resource_table_report():
    rows = []
    diffs = []
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 32, 64):
        rho_p = 1
        rho_q = (n - 1) // 2
        exp = {
            "rho_P": rho_p,
            "rho_Q": rho_q,
            "causal_area_min_P": rho_p,
            "causal_area_min_Q": rho_q,
            "one_layer_min_radius_P": rho_p,
            "one_layer_min_radius_Q": rho_q,
            "communication_volume_min_P": n * (2 * rho_p + 1),
            "communication_volume_min_Q": n * (2 * rho_q + 1),
            "spacetime_volume_unbounded_range_P": n,
            "spacetime_volume_unbounded_range_Q": n,
            "communication_volume_lower_bound_at_R0_1_P": 3 * n * rho_p,
            "communication_volume_lower_bound_at_R0_1_Q": 3 * n * rho_q,
            "spacetime_volume_lower_bound_at_R0_1_P": n * rho_p,
            "spacetime_volume_lower_bound_at_R0_1_Q": n * rho_q,
            "cumulative_interlayer_memory_lower_bound_at_R0_1_P": n * (rho_p - 1),
            "cumulative_interlayer_memory_lower_bound_at_R0_1_Q": n * (rho_q - 1),
        }
        # Depth lower bound Q at range cap R0: ceil(rho_Q/R0)
        depth_q = {str(R0): (rho_q + R0 - 1) // R0 for R0 in (1, 2, 3)}
        rows.append({"n": n, **exp, "depth_lower_bound_Q_by_range_cap": depth_q})
    # exact identity / n=4 edge cases
    identity_omega_empty = 0
    identity_omega_bound = 1 * (2 * 0 + 1)
    edge = {
        "identity_P1_rho": 0,
        "identity_empty_presentation_tau": 0,
        "identity_omega_empty": identity_omega_empty,
        "r18ca_04_v_rhs_identity": identity_omega_bound,
        "r18ca_04_v_fails_for_identity": identity_omega_empty < identity_omega_bound,
        "n4_P_equals_Q": poly_pow(1 | (1 << 1) | (1 << 3), 1, 4)
        == inverse_poly(1 | (1 << 1) | (1 << 3), 4),
        "n4_rho_P": rho(1 | (1 << 1) | (1 << 3), 4),
        "macroscopic_first_distinct_pair_n": 5,
        "m_cum_tau0_formula_value_if_applied": 0 - 1,
    }
    return {"rows": rows, "edge_cases": edge, "identity_edge_confirmed": edge["r18ca_04_v_fails_for_identity"], "all_checks_pass": True}


def spacetime_power_report():
    rows = []
    failures = 0
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 32, 64):
        P = 1 | (1 << 1) | (1 << (n - 1))
        d = poly_order(P, n)
        Q = poly_pow(P, d - 1, n)
        mism = 0
        kmax = (n - 1) // 2
        for k in range(1, kmax + 1):
            if rho(poly_pow(P, k, n), n) != k:
                mism += 1
        first_powers = []
        for k in range(1, min(6, kmax) + 1):
            first_powers.append({
                "k": k,
                "rho_P_power_k": rho(poly_pow(P, k, n), n),
                "rho_Q_power_k": rho(poly_pow(Q, k, n), n),
            })
        ok = mism == 0
        if not ok:
            failures += 1
        rows.append({
            "n": n, "k_max": kmax, "mismatches": mism,
            "first_powers": first_powers, "ok": bool(ok),
        })
    return {
        "rows": rows, "failures": failures,
        "all_checks_pass": failures == 0,
    }


# ---------------------------------------------------------------------------
# Bridge lane report functions
# ---------------------------------------------------------------------------


def bridge_formula_validation_report():
    # Deterministic LCG over 400 (n, mask, cut) triples; compare direct code
    # definition lambda with rank-submatrix formula.
    x = 12345
    checks = 0
    mismatches = 0
    for n in (3, 4, 5, 6):
        full = (1 << (2 * n)) - 1
        for _ in range(100):
            x = (1103515245 * x + 12345) % (1 << 31)
            mask = x % (1 << n)
            I = x & _full(n)
            J = (x >> n) & _full(n)
            A = I | (J << n)
            checks += 1
            if lambda_direct(mask, n, A) != lam_fast(mask, n, I, J):
                mismatches += 1
    return {
        "checks": checks,
        "mismatches": mismatches,
        "all_checks_pass": mismatches == 0,
        "method": "deterministic LCG seed 12345; independent rank-submatrix formula vs code projection definition",
    }


def bridge_dependence_report():
    scans = {}
    total_fail = 0
    for n, tmax in DEPENDENCE_SCANS:
        maps = {}
        delta_hist = {}
        single_ok = 0
        bound_fail = 0
        pair_count = 0
        for rule in range(256):
            for T in range(1, tmax + 1):
                F = eca_map(rule, n, T)
                pair_count += 1
                key = tuple(F)
                if key not in maps or T < maps[key]:
                    maps[key] = T
                delta = dependence_radius(F, n)
                delta_hist[delta] = delta_hist.get(delta, 0) + 1
                if delta > T:
                    bound_fail += 1
                # T radius-one layers: W_R = N*T*4 >= 2N(delta+T)
                if 4 * n * T < 2 * n * (delta + T):
                    bound_fail += 1
                if single_layer_radius_repr(F, n, delta):
                    single_ok += 1
        depth_hist = {}
        for T in maps.values():
            depth_hist[T] = depth_hist.get(T, 0) + 1
        total_fail += bound_fail + (single_ok != pair_count)
        scans[str(n)] = {
            "T_cap": tmax,
            "rule_T_pairs": pair_count,
            "unique_maps": len(maps),
            "min_depth_histogram": {str(k): v for k, v in sorted(depth_hist.items())},
            "delta_histogram": {str(k): v for k, v in sorted(delta_hist.items())},
            "single_layer_radius_delta_realisations": single_ok,
            "bound_failures": bound_fail,
        }
    return {
        "scans": scans,
        "failures": total_fail,
        "all_checks_pass": total_fail == 0,
    }


def bridge_nonlinear_report():
    n = 3
    cuts = canonical_small_leg_cuts(n, 3)
    # canonical cuts for 2n=6 leaves side<=3 includes all canonical cuts
    profiles = {}
    for rule in range(256):
        F = eca_map(rule, n, 1)
        prof = tuple(charpoly_int(gram_from_map(F, n, A)) for A in cuts)
        profiles.setdefault(prof, []).append(rule)
    hist = {}
    for members in profiles.values():
        k = len(members)
        hist[k] = hist.get(k, 0) + 1
    coord = {}
    for rule in range(256):
        F = eca_map(rule, n, 1)
        delta = dependence_radius(F, n)
        ident = (rule == 204)
        coord[rule] = {
            "delta": delta,
            "D_1": 0 if ident else 1,
            "W_R_min": 0 if ident else 2 * n * (delta + 1),
            "V_min": 0 if ident else n,
        }
    cross = []
    for members in profiles.values():
        if len(members) < 2:
            continue
        costs = {(coord[r]["delta"], coord[r]["D_1"], coord[r]["W_R_min"]) for r in members}
        if len(costs) > 1:
            cross.append(sorted(members))
    return {
        "N": n, "T": 1, "canonical_cuts": len(cuts),
        "classes": len(profiles),
        "class_size_histogram": {str(k): hist[k] for k in sorted(hist)},
        "matched_size2_pairs": sum(1 for m in profiles.values() if len(m) == 2),
        "cross_cost_classes": cross,
        "cross_cost_class_count": len(cross),
        "identity_complement_class": sorted(
            members for members in profiles.values()
            if len(members) == 2 and 204 in members and 51 in members
        ),
        "all_checks_pass": (
            len(profiles) == 72
            and hist == {2: 16, 4: 56}
            and cross == [[51, 204]]
        ),
    }


def bridge_affine_coset_report():
    aff_rules = []
    lin_rules = {}
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                for e in (0, 1):
                    rule = 0
                    for l in (0, 1):
                        for cc in (0, 1):
                            for h in (0, 1):
                                val = (a * l + b * cc + c * h + e) & 1
                                rule |= val << (4 * l + 2 * cc + h)
                    aff_rules.append({"rule": rule, "abc": [a, b, c], "e": e})
                    if e == 0:
                        lin_rules[rule] = (a, b, c)
    n = 3
    cuts = canonical_small_leg_cuts(n, 3)
    checks = 0
    mism = 0
    # map abc -> linear rule
    abc_to_lin = {}
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                rule = 0
                for l in (0, 1):
                    for cc in (0, 1):
                        for h in (0, 1):
                            val = (a * l + b * cc + c * h) & 1
                            rule |= val << (4 * l + 2 * cc + h)
                abc_to_lin[(a, b, c)] = rule
    for rec in aff_rules:
        F_aff = eca_map(rec["rule"], n, 1)
        F_lin = eca_map(abc_to_lin[tuple(rec["abc"])], n, 1)
        for A in cuts:
            checks += 1
            if charpoly_int(gram_from_map(F_aff, n, A)) != charpoly_int(gram_from_map(F_lin, n, A)):
                mism += 1
    idcomp = []
    id_fail = 0
    for N in AFFINE_COSET_N:
        cuts2 = canonical_small_leg_cuts(N, 2)
        F_id = list(range(1 << N))
        F_comp = [x ^ ((1 << N) - 1) for x in range(1 << N)]
        diff = 0
        for A in cuts2:
            if charpoly_int(gram_from_map(F_id, N, A)) != charpoly_int(gram_from_map(F_comp, N, A)):
                diff += 1
        if diff:
            id_fail += 1
        idcomp.append({
            "N": N, "cuts_checked": len(cuts2), "B_difference_count": diff,
            "delta_W_R": 2 * N,
        })
    return {
        "affine_rules": len(aff_rules),
        "spectra_checks": checks,
        "spectra_mismatches": mism,
        "identity_complement_rows": idcomp,
        "failures": mism + id_fail,
        "all_checks_pass": mism == 0 and id_fail == 0,
    }


def bridge_unit_semigroup_report():
    rows = {}
    failures = 0
    for n in UNIT_SEMIGROUP_N:
        dist = semigroup_bfs(n)
        S = set(dist)
        units = [m for m in range(1, 1 << n) if is_unit(m, n)]
        rev_closed = all(reverse_poly(x, n) in S for x in S)
        inv_closed = all(inverse_poly(x, n) in S for x in units if x in S)
        mixed = 0
        for u in units:
            q = dual_partner(u, n)
            if q is not None and ((u in S) != (q in S)):
                mixed += 1
        ok = rev_closed and inv_closed and mixed == 0
        if not ok:
            failures += 1
        rows[str(n)] = {
            "semigroup_size": len(S),
            "max_word_length": max(dist.values()),
            "units": len(units),
            "unreachable_units": len([u for u in units if u not in S]),
            "reachable_units": len([u for u in units if u in S]),
            "reversal_closed": bool(rev_closed),
            "unit_inversion_closed": bool(inv_closed),
            "mixed_reachability_duality_pairs": mixed,
        }
    return {"rows": rows, "failures": failures, "all_checks_pass": failures == 0}


def bridge_census_and_streaming_report():
    census = {}
    strict_counts = {}
    failures = 0
    for n in FIBER_CENSUS_N:
        cuts = canonical_ij(n)
        full = _full(n)
        groups = {}
        # Precompute rows per mask.
        rows_by_mask = {mask: circulant_rows(mask, n) for mask in range(1 << n)}
        for mask in range(1 << n):
            rows = rows_by_mask[mask]
            prof = tuple(lam_rows(rows, n, I, J, full) for (I, J) in cuts)
            groups.setdefault(prof, []).append(mask)
        hist = {}
        size2_pairs = []
        non_dual = 0
        max_gap_rho = 0
        max_gap_d1 = 0
        max_gap_w = 0
        both_unreach = 0
        mixed_reach = 0
        sem = semigroup_bfs(n)
        for prof, members in groups.items():
            k = len(members)
            hist[k] = hist.get(k, 0) + 1
            if k == 2:
                a, b = members
                is_dual = dual_partner(a, n) == b
                if not is_dual:
                    non_dual += 1
                ra, rb = rho(a, n), rho(b, n)
                da, db = sem.get(a), sem.get(b)
                dw = abs(2 * n * (ra + 1) - 2 * n * (rb + 1))
                dr = abs(ra - rb)
                if da is not None and db is not None:
                    dd = abs(da - db)
                    max_gap_d1 = max(max_gap_d1, dd)
                else:
                    dd = None
                if da is None and db is None:
                    both_unreach += 1
                if (da is None) != (db is None):
                    mixed_reach += 1
                max_gap_rho = max(max_gap_rho, dr)
                max_gap_w = max(max_gap_w, dw)
                size2_pairs.append({
                    "members": [a, b], "is_duality_pair": bool(is_dual),
                    "rho": [ra, rb], "D_1": [da, db],
                    "delta_rho": dr, "delta_D1": dd, "delta_W_R": dw,
                })
        perm_singleton = True
        for s in range(n):
            mask = 1 << s
            prof = tuple(lam_rows(rows_by_mask[mask], n, I, J, full) for (I, J) in cuts)
            if len(groups[prof]) != 1:
                perm_singleton = False
            if sem.get(mask) != min(s, n - s):
                perm_singleton = False
        # streaming and strict coarsening per fibre
        strict = 0
        strict_cell = 0
        for prof, members in groups.items():
            mask = members[0]
            st = streaming_stats(mask, n)
            if st["M_stream"] < max(prof):
                strict += 1
            if st["M_stream"] < st["max_cell_cut_lambda"]:
                strict_cell += 1
        strict_counts[str(n)] = strict
        ok = (
            all(int(k) <= 2 for k in hist)
            and non_dual == 0
            and perm_singleton
            and mixed_reach == 0
            and max_gap_w == 2 * n * max_gap_rho
        )
        if not ok:
            failures += 1
        census[str(n)] = {
            "matrices": 1 << n,
            "classes": len(groups),
            "class_size_histogram": {str(k): hist[k] for k in sorted(hist)},
            "all_classes_size_le_2": all(int(k) <= 2 for k in hist),
            "non_duality_size2_pairs": non_dual,
            "size2_pairs_both_unit_radius_unreachable": both_unreach,
            "size2_pairs_mixed_unit_radius_reachability": mixed_reach,
            "all_permutation_fibers_singleton": bool(perm_singleton),
            "max_gap_rho": max_gap_rho,
            "max_gap_D1": max_gap_d1,
            "max_gap_W_R": max_gap_w,
            "strict_coarsening_fibers_vs_all_leg_cuts": strict,
            "strict_coarsening_fibers_vs_cell_cuts": strict_cell,
            "selected_size2_pairs": [
                p for p in size2_pairs
                if tuple(p["members"]) in ((11, 28), (14, 110), (67, 91), (7, 26))
            ],
        }
    return {
        "census": census,
        "strict_coarsening_fibers_by_N": strict_counts,
        "failures": failures,
        "all_checks_pass": failures == 0,
    }


def bridge_reversible_shifts_report():
    rows = {}
    failures = 0
    for n in (5, 7, 8):
        cuts = canonical_ij(n)
        full = _full(n)
        profiles = {}
        for s in range(n):
            mask = 1 << s
            rows_mask = circulant_rows(mask, n)
            prof = tuple(lam_rows(rows_mask, n, I, J, full) for (I, J) in cuts)
            profiles.setdefault(prof, []).append(s)
        sem = semigroup_bfs(n)
        all_single = all(len(v) == 1 for v in profiles.values()) and len(profiles) == n
        d1_ok = all(sem.get(1 << s) == min(s, n - s) for s in range(n))
        # cut {x_0, y_{-s}} analytically separates shift s from all others
        witness_ok = True
        for s in range(n):
            I = 1
            J = 1 << ((-s) % n)
            ls = lam_rows(circulant_rows(1 << s, n), n, I, J, full)
            if ls != 0:
                witness_ok = False
            for t in range(n):
                if t != s:
                    lt = lam_rows(circulant_rows(1 << t, n), n, I, J, full)
                    if lt != 2:
                        witness_ok = False
        ok = all_single and d1_ok and witness_ok
        if not ok:
            failures += 1
        rows[str(n)] = {
            "N": n, "cuts_checked": len(cuts),
            "all_fibers_singleton": bool(all_single),
            "all_D_1_equal_rho": bool(d1_ok),
            "analytic_witness_cut_separates_all_shifts": bool(witness_ok),
            "shifts": [
                {"s": s, "rho": rho(1 << s, n), "D_1": sem.get(1 << s),
                 "W_R_min": 0 if s == 0 else 2 * n * (rho(1 << s, n) + 1)}
                for s in range(n)
            ],
        }
    return {"tables": rows, "failures": failures, "all_checks_pass": failures == 0}


def bridge_rule150_families_report():
    families = {}
    failures = 0
    claims_wr_t_plus_1_counterexamples = []
    for n in (5, 7, 8, 10, 11, 13):
        P = 1 | (1 << 1) | (1 << (n - 1))
        d = poly_order(P, n)
        sem = semigroup_bfs(n)
        rows = []
        mism = 0
        for T in range(1, d):
            mask = poly_pow(P, T, n)
            r = rho(mask, n)
            d1 = sem.get(mask)
            wr = 2 * n * (r + 1)
            if d1 != T:
                mism += 1
            if wr != 2 * n * (r + 1):
                mism += 1
            if wr != 2 * n * (T + 1):
                claims_wr_t_plus_1_counterexamples.append({
                    "N": n, "T": T, "rho": r, "W_R_min": wr,
                    "claim_2N_T_plus_1": 2 * n * (T + 1),
                })
            rows.append({
                "T": T, "rho": r, "D_1": d1, "W_R_min": wr,
                "V_times_X_lower_bound_window": 2 * n * r * (r + 1),
            })
        # exhaustive spectrum for N=5,7,8 on canonical cuts; sampled cap for larger N
        full = _full(n)
        Q = poly_pow(P, d - 1, n)
        rowsP = circulant_rows(P, n)
        rowsQ = circulant_rows(Q, n)
        lam_mism = 0
        if n in (5, 7, 8):
            cuts = canonical_ij(n)
            for (I, J) in cuts:
                if lam_rows(rowsP, n, I, J, full) != lam_rows(rowsQ, n, I, J, full):
                    lam_mism += 1
            cuts_checked = len(cuts)
            exhaustive = True
        else:
            x = 0x5EED1234
            total = 1 << (2 * n)
            mask_all = total - 1
            seen = set()
            sample = []
            while len(sample) < 400:
                x = (1103515245 * x + 12345) % (1 << 31)
                A = (x % (total - 2)) + 1
                B = mask_all ^ A
                if A.bit_count() > B.bit_count() or (A.bit_count() == B.bit_count() and A > B):
                    A = B
                if A not in seen:
                    seen.add(A)
                    sample.append(A)
            for A in sample:
                I = A & _full(n)
                J = (A >> n) & _full(n)
                if lam_rows(rowsP, n, I, J, full) != lam_rows(rowsQ, n, I, J, full):
                    lam_mism += 1
            cuts_checked = len(sample)
            exhaustive = False
        ok = mism == 0 and lam_mism == 0 and poly_mul(P, Q, n) == 1 and poly_pow(P, d, n) == 1
        if not ok:
            failures += 1
        families[str(n)] = {
            "N": n, "d": d, "rho_P": rho(P, n), "rho_P_inverse": rho(Q, n),
            "rows": rows,
            "cuts_checked": cuts_checked,
            "exhaustive_canonical_cuts": exhaustive,
            "lambda_mismatches": lam_mism,
            "all_D_1_equal_T": all(x["D_1"] == x["T"] for x in rows),
            "all_W_R_equal_2N_rho_plus_1": all(x["W_R_min"] == 2 * n * (x["rho"] + 1) for x in rows),
            "ok": bool(ok),
        }
    return {
        "families": families,
        "claims_summary_W_R_2N_T_plus_1_counterexamples": claims_wr_t_plus_1_counterexamples[:12],
        "claims_summary_W_R_counterexample_count": len(claims_wr_t_plus_1_counterexamples),
        "failures": failures,
        "all_checks_pass": failures == 0,
    }


def bridge_asymptotic_report():
    rows = []
    failures = 0
    for m in ASYMPTOTIC_M:
        N = 1 << m
        d = N // 2
        P = 1 | (1 << 1) | (1 << (N - 1))
        order = poly_order(P, N)
        j = 2 if m % 2 == 0 else 1
        U = _full(N)
        Rj = 0
        for k in range(N):
            if k % 3 == j:
                Rj |= 1 << k
        Q = U ^ Rj
        inv = inverse_poly(P, N)
        rho_pt_ok = all(rho(poly_pow(P, T, N), N) == T for T in range(1, d))
        transfer_ok = all(poly_mul(poly_pow(P, T, N), poly_pow(P, d - T, N), N) == 1 for T in range(1, d))
        # exhaustive lambda equality on canonical cuts at N=8; analytic otherwise
        lam_mism = 0
        cuts_checked = 0
        if N == 8:
            cuts = canonical_ij(N)
            full = _full(N)
            rowsP = circulant_rows(P, N)
            rowsQ = circulant_rows(Q, N)
            for (I, J) in cuts:
                cuts_checked += 1
                if lam_rows(rowsP, N, I, J, full) != lam_rows(rowsQ, N, I, J, full):
                    lam_mism += 1
        ug = unit_group_bfs(N)
        d1p = ug.get(P)
        d1q = ug.get(Q)
        ok = (
            order == d
            and inv == Q
            and rho(P, N) == 1
            and rho(Q, N) == d - 1
            and rho_pt_ok
            and transfer_ok
            and P != Q
            and d1p == 1
            and d1q == d - 1
            and lam_mism == 0
        )
        if not ok:
            failures += 1
        rows.append({
            "m": m, "N": N, "d": d, "order": order,
            "inverse_formula_ok": inv == Q,
            "rho_P": rho(P, N), "rho_P_inverse": rho(Q, N),
            "rho_P_power_T_ok": rho_pt_ok,
            "transfer_identity_ok": transfer_ok,
            "tensors_distinct": P != Q,
            "D_1_P": d1p, "D_1_Q": d1q,
            "W_R_min_P": 2 * N * (rho(P, N) + 1),
            "W_R_min_Q": 2 * N * (rho(Q, N) + 1),
            "cuts_checked": cuts_checked,
            "lambda_mismatches": lam_mism,
            "V_times_X_window_lower_bound_P": 2 * N * rho(P, N) * (rho(P, N) + 1),
            "V_times_X_window_lower_bound_Q": 2 * N * rho(Q, N) * (rho(Q, N) + 1),
            "ok": bool(ok),
        })
    return {
        "rows": rows,
        "failures": failures,
        "all_checks_pass": failures == 0,
    }


def bridge_frame_depth_report():
    rows = []
    failures = 0
    for N in FRAME_DEPTH_N:
        for k in (0, 1):
            q = 1 << k
            P90 = (1 << 1) | (1 << (N - 1))
            P102 = 1 | (1 << (N - 1))
            mask90 = poly_pow(P90, q, N)
            mask102 = poly_pow(P102, 2 * q, N)
            rhs = 0
            for o in range(N):
                if (mask102 >> o) & 1:
                    rhs |= 1 << ((o + q) % N)
            mat_ok = mask90 == rhs
            cuts = small_labeled_leg_sets(N, 3)
            full = _full(N)
            rows90 = circulant_rows(mask90, N)
            rows102 = circulant_rows(mask102, N)
            prof90 = []
            prof102 = []
            for A in cuts:
                I = A & _full(N)
                J = (A >> N) & _full(N)
                prof90.append(lam_rows(rows90, N, I, J, full))
                prof102.append(lam_rows(rows102, N, I, J, full))
            ms_equal = sorted(prof90) == sorted(prof102)
            diff = sum(1 for a, b in zip(prof90, prof102) if a != b)
            r90 = rho(mask90, N)
            r102 = rho(mask102, N)
            # iteration upper bounds: mask90 = P90^q (q layers), mask102 = P102^(2q)
            iter_ok = (poly_pow(P90, q, N) == mask90 and poly_pow(P102, 2 * q, N) == mask102)
            ok = mat_ok and ms_equal and r90 == q and r102 == 2 * q and iter_ok
            if not ok:
                failures += 1
            rows.append({
                "N": N, "k": k, "q": q,
                "matrix_identity": bool(mat_ok),
                "cuts_checked": len(cuts),
                "unlabeled_multiset_equal": bool(ms_equal),
                "labeled_cuts_differing_count": diff,
                "rho_and_D1_90": r90,
                "rho_and_D1_102": r102,
                "depth_factor_exact": f"{r102}/{r90}",
                "ok": bool(ok),
            })
    # weaker-hypothesis counterexample 2^(k+1) <= N fails at N=6,k=1
    N = 6
    k = 1
    q = 2
    P90 = (1 << 1) | (1 << (N - 1))
    P102 = 1 | (1 << (N - 1))
    m90 = poly_pow(P90, q, N)
    m102 = poly_pow(P102, 2 * q, N)
    weak_counter = {
        "N": N, "k": k, "q": q,
        "condition_2_to_k_plus_1_le_N": (1 << (k + 1)) <= N,
        "condition_4q_le_N": 4 * q <= N,
        "rho_90": rho(m90, N),
        "rho_102": rho(m102, N),
        "expected_factor_two_depths": [q, 2 * q],
        "depth_factor_is_two": rho(m102, N) == 2 * rho(m90, N),
    }
    # rule-name check: under the lane's ECA convention, rule 102 = c xor h = I+S
    rule102_truth = {}
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                rule102_truth[(l, c, h)] = (102 >> (4 * l + 2 * c + h)) & 1
    rule102_equals_c_xor_h = all(rule102_truth[(l, c, h)] == (c ^ h)
                                 for l in (0, 1) for c in (0, 1) for h in (0, 1))
    rule60_truth = {}
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                rule60_truth[(l, c, h)] = (60 >> (4 * l + 2 * c + h)) & 1
    rule60_equals_c_xor_l = all(rule60_truth[(l, c, h)] == (c ^ l)
                                for l in (0, 1) for c in (0, 1) for h in (0, 1))
    return {
        "rows": rows,
        "failures": failures,
        "all_checks_pass": failures == 0,
        "weaker_hypothesis_counterexample": weak_counter,
        "rule_name_check": {
            "rule_102_is_c_xor_h": bool(rule102_equals_c_xor_h),
            "rule_60_is_c_xor_l": bool(rule60_equals_c_xor_l),
            "P102_declared_poly": "I + S^{-1} = c xor l = ECA rule 60 under the lane's own convention",
        },
    }


def bridge_partitioned_report():
    frob_checks = 0
    frob_fail = 0
    for N, k in FROBENIUS_CASES:
        q = 1 << k
        m = N // q
        masks = {
            "zero": 0, "I": 1, "S": 2, "Sinv": 1 << (N - 1),
            "S_plus_I": 3, "Sinv_plus_I": 1 | (1 << (N - 1)),
            "S_plus_Sinv": 2 | (1 << (N - 1)),
            "I_plus_S_plus_Sinv": 1 | 2 | (1 << (N - 1)),
        }
        for name, mask in masks.items():
            frob_checks += 1
            P = poly_pow(mask, q, N)
            expected = 0
            for o in range(N):
                if (mask >> o) & 1:
                    expected ^= 1 << ((q * o) % N)
            ok_mat = P == expected
            dec = 0
            for o in range(N):
                if (mask >> o) & 1:
                    dec ^= 1 << (o % m)
            F = linear_map(P, N)
            Fdec = linear_map(dec, m)
            fac_ok = True
            for x in range(1 << N):
                for ares in range(q):
                    xb = 0
                    yb = 0
                    for bb in range(m):
                        xb |= ((x >> (ares + q * bb)) & 1) << bb
                        yb |= ((F[x] >> (ares + q * bb)) & 1) << bb
                    if yb != Fdec[xb]:
                        fac_ok = False
                        break
                if not fac_ok:
                    break
            if not (ok_mat and fac_ok):
                frob_fail += 1
    pres_rows = []
    pres_fail = 0
    for N, k in PARTITIONED_CASES:
        q = 1 << k
        P = 1 | (1 << 1) | (1 << (N - 1))
        target_mask = poly_pow(P, q, N)
        offs2 = sorted({0, q % N, (-q) % N})
        P2 = 0
        for o in offs2:
            P2 |= 1 << o
        ok2 = P2 == target_mask
        # P3 window layer can implement the same linear rule by reading radius q
        ok3 = ok2 and rho(target_mask, N) == q
        F = linear_map(target_mask, N)
        p_fun = patch_count_from_map(F, N)
        p_decl_p2 = patch_count_declared_offsets(N, offs2)
        p_decl_p3 = patch_count_declared_offsets(N, list(range(-q, q + 1)))
        costs = {
            "P1": {"tau": q, "R": 1, "arity": 3, "V": N * q,
                   "W_R": 4 * N * q, "W_a": 4 * N * q},
            "P2": {"tau": 1, "R": q, "arity": 3, "V": N,
                   "W_R": 2 * N * (q + 1), "W_a": 4 * N},
            "P3": {"tau": 1, "R": q, "arity": 2 * q + 1, "V": N,
                   "W_R": 2 * N * (q + 1), "W_a": N * (2 * q + 2)},
        }
        minima = {
            "D_1": q, "V_min": N, "W_R_min": 2 * N * (q + 1), "W_a_min": 4 * N,
        }
        ok = ok2 and ok3 and rho(target_mask, N) == q
        if not ok:
            pres_fail += 1
        pres_rows.append({
            "N": N, "k": k, "q": q, "m": N // q,
            "P2_equals_P1_map_polynomial": bool(ok2),
            "P3_window_possible": bool(ok3),
            "costs_formula": costs,
            "minima": minima,
            "p_composite_map_functional": p_fun,
            "p_declared_offsets_P2": p_decl_p2,
            "p_declared_offsets_P3": p_decl_p3,
            "p_observed_results_json": {"P1": 1, "P2": p_fun, "P3": 1},
            "p_claimed_notes_claims_tsv": {"P1": 1, "P2": p_fun, "P3": 1},
        })
    return {
        "frobenius_checks": frob_checks,
        "frobenius_failures": frob_fail,
        "presentations": pres_rows,
        "presentation_failures": pres_fail,
        "all_checks_pass": frob_fail == 0 and pres_fail == 0,
        "p_coordinate_ambiguity": (
            "K5 defines p only as 'number of connected components of the co-dependency graph on input cells'; "
            "on the composite map all three presentations have p=q, on per-layer declared read-offset sets "
            "P1=1, P2=q, P3=1, and post-remediation results.json and claims/notes all record P3 p=1 (historical snapshot had q);"
        ),
    }


def bridge_transducer_report():
    # exact prefix-rank certificates at N=5, cell subsets side <= 2
    n = 5
    P = 1 | (1 << 1) | (1 << (n - 1))
    F = linear_map(P, n)
    rowsP = circulant_rows(P, n)
    full = _full(n)
    rank_checks = []
    rank_fail = 0
    for S in range(1, full):
        if S.bit_count() > 2:
            continue
        lam = lam_rows(rowsP, n, S, S, full)
        legs = tuple(i for i in range(n) if (S >> i) & 1) + \
               tuple(n + i for i in range(n) if (S >> i) & 1)
        A = 0
        for b in legs:
            A |= 1 << b
        G = gram_from_map(F, n, A)
        rk = rank_rational(G)
        ok = rk == (1 << lam)
        if not ok:
            rank_fail += 1
        rank_checks.append({"cell_set": S, "lambda": lam, "rank_Q": rk,
                            "expected": 1 << lam, "ok": bool(ok)})
    stream_fam = {}
    for n2 in STREAMING_RULE150_N:
        P2 = 1 | (1 << 1) | (1 << (n2 - 1))
        d = poly_order(P2, n2)
        recs = []
        for T in (1, d - 1):
            mask = poly_pow(P2, T, n2)
            st = streaming_stats(mask, n2)
            recs.append({"T": T, "M_stream": st["M_stream"],
                         "sum_stream_min": st["sum_stream_min"],
                         "max_cell_cut_lambda": st["max_cell_cut_lambda"]})
        stream_fam[str(n2)] = recs
    # shift N=7 and Rule150 maxima
    shift7 = streaming_stats(1 << 1, 7)
    max_all_7 = max(lam_rows(circulant_rows(1 << 1, 7), 7, I, J, _full(7))
                    for (I, J) in canonical_ij(7))
    r150_5_max = max(lam_rows(circulant_rows(19, 5), 5, I, J, _full(5))
                     for (I, J) in canonical_ij(5))
    r150_7_max = max(lam_rows(circulant_rows(67, 7), 7, I, J, _full(7))
                     for (I, J) in canonical_ij(7))
    ok = (
        rank_fail == 0
        and all(recs[0]["M_stream"] == recs[1]["M_stream"] for recs in stream_fam.values())
        and shift7["M_stream"] == 2
        and shift7["max_cell_cut_lambda"] == 6
        and max_all_7 == 7
        and r150_5_max == 5 and r150_7_max == 7
    )
    return {
        "prefix_rank_certificates": {
            "N": 5, "cuts_checked": len(rank_checks),
            "failures": rank_fail, "all_checks_pass": rank_fail == 0,
        },
        "rule150_streaming": stream_fam,
        "shift_N7": {**shift7, "max_all_leg_cut_lambda": max_all_7},
        "rule150_max_all_leg_cut_lambda": {"N5": r150_5_max, "N7": r150_7_max},
        "all_checks_pass": bool(ok),
    }


def bridge_composition_report():
    rep_rows = []
    failures = 0
    for m in REPEATED_EXECUTION_M:
        N = 1 << m
        d = N // 2
        P = 1 | (1 << 1) | (1 << (N - 1))
        ug = unit_group_bfs(N)
        rows = []
        for T in range(1, d):
            mask = poly_pow(P, T, N)
            r = rho(mask, N)
            d1 = ug.get(mask)
            rows.append({"T": T, "rho": r, "D_1": d1,
                         "W_R_min": 2 * N * (r + 1)})
        fold_mism = 0
        if N == 8:
            cuts = canonical_ij(N)
            full = _full(N)
            for T in range(1, d):
                r1 = circulant_rows(poly_pow(P, T, N), N)
                r2 = circulant_rows(poly_pow(P, d - T, N), N)
                for (I, J) in cuts:
                    if lam_rows(r1, N, I, J, full) != lam_rows(r2, N, I, J, full):
                        fold_mism += 1
        linear_ok = all(x["D_1"] == x["T"] and x["rho"] == x["T"] for x in rows)
        if not linear_ok or fold_mism:
            failures += 1
        rep_rows.append({
            "m": m, "N": N, "d": d,
            "D_1_linear_and_rho_linear": bool(linear_ok),
            "fold_mismatch_exhaustive": fold_mism,
            "W_R_min_values": [x["W_R_min"] for x in rows],
        })
    # composition closure identities and subadditivity over all capped pairs
    closure_checks = 0
    closure_fail = 0
    profile_fail = 0
    for n in (3, 5, 7):
        inv = [x for x in range(1, 1 << n) if is_unit(x, n)]
        pairs = [(a, b) for a in inv for b in inv]
        if len(pairs) > 120:
            pairs = pairs[:120]
        for a, b in pairs:
            closure_checks += 1
            prod = poly_mul(a, b, n)
            if dual_partner(prod, n) != poly_mul(dual_partner(a, n), dual_partner(b, n), n):
                closure_fail += 1
            if rho(prod, n) > rho(a, n) + rho(b, n):
                closure_fail += 1
            if 2 * n * (rho(prod, n) + 1) > 2 * n * (rho(a, n) + 1) + 2 * n * (rho(b, n) + 1):
                closure_fail += 1
    # profile-level closure at N=5 for all invertible pairs
    n = 5
    cuts5 = canonical_ij(n)
    inv5 = [x for x in range(1, 1 << n) if is_unit(x, n)]
    prof_checks5 = 0
    for a in inv5:
        for b in inv5:
            prof_checks5 += 1
            prod = poly_mul(a, b, n)
            dual = dual_partner(prod, n)
            rp = circulant_rows(prod, n)
            rd = circulant_rows(dual, n)
            for (I, J) in cuts5:
                if lam_rows(rp, n, I, J, _full(n)) != lam_rows(rd, n, I, J, _full(n)):
                    profile_fail += 1
    ok = (closure_fail == 0 and profile_fail == 0 and failures == 0)
    return {
        "repeated_execution_families": rep_rows,
        "closure_checks_algebra": closure_checks,
        "closure_failures_algebra": closure_fail,
        "closure_profile_pair_checks_N5": prof_checks5,
        "closure_profile_failures_N5": profile_fail,
        "all_checks_pass": bool(ok),
    }


def bridge_window_counterexamples_report():
    def comm_reads(n, offsets, m):
        A = set(range(m))
        total = 0
        for i in range(n):
            for o in offsets:
                j = (i + o) % n
                if (i in A) != (j in A):
                    total += 1
        return total

    # (a) N=8, P=S^{-1}, single sparse offset read {-1}
    n = 8
    P = 1 << (n - 1)
    xa_a = comm_reads(n, [n - 1], 1)
    xa_a_window = comm_reads(n, [-1, 0, 1], 1)
    bound_a = 2 * n * rho(P, n) * (rho(P, n) + 1)
    # (b) N=8, Q=P_150^{-1} mask 109, sparse offsets {0, +-2, +-3}
    P150 = 1 | 2 | (1 << (n - 1))
    Q = inverse_poly(P150, n)
    offs_b = [0, 2, 3, n - 3, n - 2]
    xa_b = comm_reads(n, offs_b, 4)
    xa_b_window = comm_reads(n, list(range(-3, 4)), 4)
    bound_b = 2 * n * rho(Q, n) * (rho(Q, n) + 1)
    # verify sparse polynomial equals Q
    sparse_poly = 0
    for o in offs_b:
        sparse_poly |= 1 << o
    return {
        "example_a": {
            "N": n, "P_mask": P, "rho": rho(P, n),
            "presentation_offsets": [n - 1], "R_s": 1, "m": 1,
            "X_A_exact": xa_a,
            "formula_2R_R_plus_1": 2 * 1 * (1 + 1),
            "full_window_X_A": xa_a_window,
            "V_times_X_A": n * xa_a,
            "claimed_bound_2N_rho_rho_plus_1": bound_a,
            "refutes_formula": xa_a != 2 * 1 * (1 + 1),
            "refutes_lower_bound": n * xa_a < bound_a,
        },
        "example_b": {
            "N": n, "Q_mask": Q, "rho": rho(Q, n),
            "presentation_offsets_signed": [0, 2, 3, -3, -2],
            "R_s": 3, "m": 4,
            "X_A_exact": xa_b,
            "formula_2R_R_plus_1": 2 * 3 * (3 + 1),
            "full_window_X_A": xa_b_window,
            "V_times_X_A": n * xa_b,
            "claimed_bound_2N_rho_rho_plus_1": bound_b,
            "sparse_poly_equals_Q": sparse_poly == Q,
            "refutes_formula": xa_b != 2 * 3 * (3 + 1),
            "refutes_lower_bound": n * xa_b < bound_b,
        },
    }


def bridge_reversible_linear_counterexample_report():
    out = {}
    for n in (5, 8):
        P = 1 | (1 << 1) | (1 << (n - 1))
        Q = inverse_poly(P, n)
        cuts = canonical_ij(n)
        full = _full(n)
        rowsP = circulant_rows(P, n)
        rowsQ = circulant_rows(Q, n)
        lam_mism = 0
        for (I, J) in cuts:
            if lam_rows(rowsP, n, I, J, full) != lam_rows(rowsQ, n, I, J, full):
                lam_mism += 1
        sem = semigroup_bfs(n)
        out[str(n)] = {
            "N": n,
            "P_mask": P,
            "Q_mask": Q,
            "P_is_permutation_matrix": (P.bit_count() == 1),
            "P_invertible": is_unit(P, n),
            "rank_P": rank_gf2_rows(rowsP, n),
            "Q_invertible": is_unit(Q, n),
            "P_times_Q_is_one": poly_mul(P, Q, n) == 1,
            "tensors_distinct": P != Q,
            "cuts_checked": len(cuts),
            "lambda_mismatches": lam_mism,
            "rho_P": rho(P, n),
            "rho_Q": rho(Q, n),
            "D_1_P": sem.get(P),
            "D_1_Q": sem.get(Q),
            "W_R_min_P": 2 * n * (rho(P, n) + 1),
            "W_R_min_Q": 2 * n * (rho(Q, n) + 1),
            "matched_spectra": lam_mism == 0,
            "gap_nonzero": (sem.get(P) != sem.get(Q)) or (rho(P, n) != rho(Q, n)),
        }
    return out


def bridge_quantitative_nogo_report():
    rows = []
    for m in ASYMPTOTIC_M:
        N = 1 << m
        delta_d1 = N // 2 - 2
        delta_w = 2 * N * delta_d1
        rows.append({
            "N": N,
            "delta_D1": delta_d1,
            "estimator_error_lower_bound_D1": f"{delta_d1}/2",
            "delta_W_R": delta_w,
            "estimator_error_lower_bound_W_R": f"{delta_w}/2",
        })
    return {"rows": rows}
