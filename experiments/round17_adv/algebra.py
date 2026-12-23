"""Exact-arithmetic helpers for the Round-17 ``adv`` adversarial audit.

Standard library only.  No target lane is imported; all target data are parsed
as data by the calling sections.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import combinations
import math


class AuditLog:
    """Deterministic collection of named exact checks."""

    def __init__(self) -> None:
        self.checks: list[dict] = []

    def check(self, name: str, ok: bool, tags: tuple[str, ...] = (), detail: str = "") -> bool:
        ok = bool(ok)
        entry = {"name": name, "ok": ok, "tags": list(tags)}
        if detail:
            entry["detail"] = detail
        self.checks.append(entry)
        return ok

    def count(self) -> int:
        return len(self.checks)

    def failures(self) -> list[dict]:
        return [c for c in self.checks if not c["ok"]]

    def tag_count(self, tag: str) -> int:
        return sum(1 for c in self.checks if tag in c["tags"])

    def by_tag(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for c in self.checks:
            for t in c["tags"]:
                out[t] = out.get(t, 0) + 1
        return dict(sorted(out.items()))


# ---------------------------------------------------------------------------
# integer / rational linear algebra
# ---------------------------------------------------------------------------

def gcd_int(a: int, b: int) -> int:
    return math.gcd(a, b)


def frac(x) -> F:
    if isinstance(x, F):
        return x
    if isinstance(x, str):
        return F(x)
    return F(x)


def mat_zeros(r: int, c: int) -> list[list[F]]:
    return [[F(0) for _ in range(c)] for _ in range(r)]


def mat_identity(n: int) -> list[list[F]]:
    return [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]


def mat_add(A: list[list[F]], B: list[list[F]]) -> list[list[F]]:
    return [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_sub(A: list[list[F]], B: list[list[F]]) -> list[list[F]]:
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_scale(A: list[list[F]], s: F) -> list[list[F]]:
    s = frac(s)
    return [[s * x for x in row] for row in A]


def mat_mul(A: list[list[F]], B: list[list[F]]) -> list[list[F]]:
    if not A or not B:
        return []
    r, k, c = len(A), len(B), len(B[0])
    out = mat_zeros(r, c)
    for i in range(r):
        Ai = A[i]
        oi = out[i]
        for t in range(k):
            a = Ai[t]
            if a:
                Bt = B[t]
                for j in range(c):
                    if Bt[j]:
                        oi[j] += a * Bt[j]
    return out


def mat_transpose(A: list[list[F]]) -> list[list[F]]:
    if not A:
        return []
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def mat_trace(A: list[list[F]]) -> F:
    return sum((A[i][i] for i in range(len(A))), F(0))


def rank_q(A: list[list[F]]) -> int:
    """Exact rank over Q of a dense matrix of Fractions/ints/strings."""
    if not A:
        return 0
    M = [[frac(x) for x in row] for row in A]
    rows, cols = len(M), len(M[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                fac = M[i][c]
                M[i] = [a - fac * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == rows:
            break
    return r


def det_q(A: list[list[F]]) -> F:
    if not A:
        return F(1)
    M = [[frac(x) for x in row] for row in A]
    n = len(M)
    det = F(1)
    sign = 1
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return F(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            sign = -sign
        pv = M[c][c]
        det *= pv
        for i in range(c + 1, n):
            if M[i][c] != 0:
                fac = M[i][c] / pv
                for j in range(c, n):
                    M[i][j] -= fac * M[c][j]
    return det * sign


def charpoly_faddeev(A: list[list[F]]) -> list[F]:
    """Monic characteristic polynomial [1,c1,...,cn] via Faddeev-LeVerrier."""
    n = len(A)
    if n == 0:
        return [F(1)]
    M = [[frac(x) for x in row] for row in A]
    I = mat_identity(n)
    B = mat_identity(n)
    coeffs = [F(1)]
    for k in range(1, n + 1):
        AB = mat_mul(M, B)
        ck = -mat_trace(AB) / k
        coeffs.append(ck)
        B = mat_add(AB, mat_scale(I, ck))
    return coeffs


def poly_from_roots(roots: list[F]) -> list[F]:
    """Monic polynomial coefficients [1,c1,...,cn] from roots."""
    p = [F(1)]
    for r in roots:
        r = frac(r)
        new = [F(0)] * (len(p) + 1)
        for i, a in enumerate(p):
            new[i] += a
            new[i + 1] -= a * r
        p = new
    return p


def trace_square(A: list[list[F]]) -> F:
    return sum((x * x for row in A for x in row), F(0))


# ---------------------------------------------------------------------------
# GF(2) bit-mask linear algebra (rows as ints, bit j = column j)
# ---------------------------------------------------------------------------

def gf2_rank_rows(rows: list[int]) -> int:
    basis: dict[int, int] = {}
    for r in rows:
        x = r
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


def gf2_kernel_basis(rows: list[int], ncols: int) -> list[int]:
    """Basis of {x in GF(2)^ncols : row . x = 0} for each row bitmask."""
    # Build RREF over GF(2) on the given row equations.
    pivots: list[tuple[int, int]] = []  # (pivot_col, row)
    work = list(rows)
    for col in range(ncols):
        piv_idx = None
        for i, r in enumerate(work):
            if (r >> col) & 1:
                piv_idx = i
                break
        if piv_idx is None:
            continue
        piv = work.pop(piv_idx)
        # eliminate col from all remaining rows
        work = [r ^ piv if ((r >> col) & 1) else r for r in work]
        # eliminate from existing pivots (keeps RREF)
        pivots = [(pc, pr ^ piv if ((pr >> col) & 1) else pr) for pc, pr in pivots]
        pivots.append((col, piv))
    piv_cols = {pc for pc, _ in pivots}
    free_cols = [c for c in range(ncols) if c not in piv_cols]
    # sorted pivots by column (they are already increasing except may include duplicates? col distinct)
    pivots.sort()
    basis = []
    for fc in free_cols:
        v = 1 << fc
        for pc, pr in pivots:
            if (pr >> fc) & 1:
                v |= 1 << pc
        basis.append(v)
    return basis


def gf2_nullity(rows: list[int], ncols: int) -> int:
    return ncols - gf2_rank_rows(rows)


def gf2_mat_mul(A: list[int], B: list[int]) -> list[int]:
    out = []
    for r in A:
        x = 0
        t = r
        j = 0
        while t:
            if t & 1:
                x ^= B[j]
            t >>= 1
            j += 1
        out.append(x)
    return out


def gf2_mat_identity(n: int) -> list[int]:
    return [1 << i for i in range(n)]


def gf2_mat_pow(A: list[int], e: int, n: int) -> list[int]:
    res = gf2_mat_identity(n)
    base = list(A)
    while e:
        if e & 1:
            res = gf2_mat_mul(res, base)
        base = gf2_mat_mul(base, base)
        e >>= 1
    return res


def gf2_mat_transpose(A: list[int], n: int) -> list[int]:
    out = [0] * n
    for i, r in enumerate(A):
        for j in range(n):
            if (r >> j) & 1:
                out[j] |= 1 << i
    return out


def gf2_mat_inv(A: list[int], n: int) -> list[int] | None:
    M = [A[i] | (1 << (n + i)) for i in range(n)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if (M[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            return None
        M[r], M[piv] = M[piv], M[r]
        for i in range(n):
            if i != r and ((M[i] >> c) & 1):
                M[i] ^= M[r]
        r += 1
    return [M[i] >> n for i in range(n)]


def gf2_submatrix_rank(P: list[int], row_indices: list[int], col_mask: int) -> int:
    """Rank over GF(2) of P[rows, cols in col_mask]."""
    rows = [P[i] & col_mask for i in row_indices]
    return gf2_rank_rows(rows)


# ---------------------------------------------------------------------------
# sparse tensor -> flattening / Gram profile
# ---------------------------------------------------------------------------

def _prod(vals: list[int]) -> int:
    p = 1
    for v in vals:
        p *= v
    return p


def _decode_index_from_values(leg_values: list[int], dims: list[int], legs: list[int]) -> int:
    idx = 0
    for leg in legs:
        idx = idx * dims[leg] + leg_values[leg]
    return idx


def flatten_matrix_sparse(
    tensor: dict[tuple[int, ...], F], dims: list[int], cut_legs: list[int]
) -> list[list[F]]:
    n = len(dims)
    rest = [i for i in range(n) if i not in cut_legs]
    rows_n = _prod([dims[i] for i in cut_legs])
    cols_n = _prod([dims[i] for i in rest])
    M = [[F(0) for _ in range(cols_n)] for _ in range(rows_n)]
    for key, coeff in tensor.items():
        v = frac(coeff)
        if v == 0:
            continue
        r = _decode_index_from_values(list(key), dims, cut_legs)
        c = _decode_index_from_values(list(key), dims, rest)
        M[r][c] += v
    return M


def gram_matrix(M: list[list[F]]) -> list[list[F]]:
    """M M^T over Q for real amplitudes."""
    if not M:
        return []
    r, c = len(M), len(M[0])
    G = [[F(0) for _ in range(r)] for _ in range(r)]
    for i in range(r):
        Mi = M[i]
        for j in range(i, r):
            Mj = M[j]
            s = sum((Mi[t] * Mj[t] for t in range(c)), F(0))
            G[i][j] = s
            G[j][i] = s
    return G


def profile_from_gram(G: list[list[F]], row_count: int) -> dict:
    """Exact rank/flatness/profile data from a Gram matrix (M M^T)."""
    rank = rank_q(G)
    tr = mat_trace(G)
    tr2 = trace_square(G)
    flat = False
    nonzero_eig = None
    if rank > 0:
        # equal nonzero eigenvalues iff rank * trace(G^2) == trace(G)^2
        flat = (rank * tr2 == tr * tr)
        if flat:
            nonzero_eig = tr / rank
    norm = tr
    normalized_nonzero = None
    if flat and norm != 0:
        normalized_nonzero = nonzero_eig / norm
    return {
        "row_count": row_count,
        "rank": rank,
        "trace": tr,
        "trace_square": tr2,
        "flat": flat,
        "nonzero_eigenvalue": nonzero_eig,
        "normalized_nonzero_eigenvalue": normalized_nonzero,
        "zeros": row_count - rank,
        "norm2": norm,
    }


def tensor_profile(
    tensor: dict[tuple[int, ...], F],
    dims: list[int],
    cut_legs: list[int],
) -> dict:
    M = flatten_matrix_sparse(tensor, dims, cut_legs)
    G = gram_matrix(M)
    return profile_from_gram(G, len(M))


def tensor_profile_all_cuts(
    tensor: dict[tuple[int, ...], F], dims: list[int], complement_reps: bool = False
) -> dict[int, dict]:
    n = len(dims)
    out: dict[int, dict] = {}
    full = (1 << n) - 1
    for mask in range(1, full):
        if complement_reps and not (mask & 1):
            continue
        legs = [i for i in range(n) if (mask >> i) & 1]
        out[mask] = tensor_profile(tensor, dims, legs)
    return out


# ---------------------------------------------------------------------------
# planar convex geometry and exact support-function harmonics
# ---------------------------------------------------------------------------

def cross2(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull(points):
    pts = sorted(set((F(p[0]), F(p[1])) for p in points))
    if len(pts) <= 1:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross2(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross2(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def minkowski_sum_hull(A, B):
    pts = []
    for a in A:
        for b in B:
            pts.append((a[0] + b[0], a[1] + b[1]))
    return convex_hull(pts)


def support_value(K, w):
    return max((p[0] * w[0] + p[1] * w[1] for p in K), default=F(0))


def polygon_perimeter(K) -> F:
    if len(K) == 0:
        return F(0)
    if len(K) == 1:
        return F(0)
    per = F(0)
    for i in range(len(K)):
        a = K[i]
        b = K[(i + 1) % len(K)]
        # exact side length (assumes rational/perfect-square lengths where needed)
        per += sq_dist_sqrt(a, b)
    return per


def sq_dist_sqrt(a, b) -> F:
    d2 = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
    if d2 == 0:
        return F(0)
    n, d = d2.numerator, d2.denominator
    rn, rd = math.isqrt(n), math.isqrt(d)
    if rn * rn != n or rd * rd != d:
        raise ValueError(f"irrational side length squared {d2}")
    return F(rn, rd)


def half_perimeter(K) -> F:
    return polygon_perimeter(K) / 2


def segment_sum_container(u, v):
    """Vertices of [0,u]+[0,v]+[0,v-u]."""
    segs = [[(F(0), F(0)), u], [(F(0), F(0)), v], [(F(0), F(0)), (v[0] - u[0], v[1] - u[1])]]
    hull = [(F(0), F(0))]
    for seg in segs:
        hull = minkowski_sum_hull(hull, seg)
    return convex_hull(hull)


def minkowski_diff_hull(K):
    pts = [(a[0] - b[0], a[1] - b[1]) for a in K for b in K]
    return convex_hull(pts)


def translate_hull(K, t):
    return convex_hull([(p[0] + t[0], p[1] + t[1]) for p in K])


def _cheb_cos_sin(m: int, c: F, s: F) -> tuple[F, F]:
    """cos(m theta), sin(m theta) from rational c=cos theta, s=sin theta."""
    if m == 0:
        return F(1), F(0)
    if m == 1:
        return c, s
    # recurrence using complex multiplication
    cm, sm = F(1), F(0)
    for _ in range(m):
        cm, sm = cm * c - sm * s, cm * s + sm * c
    return cm, sm


def _angle_sector_integrals(
    v: tuple[F, F], n1: tuple[F, F], n2: tuple[F, F], k: int
) -> tuple[F, F, F]:
    """Exact integrals over CCW sector from unit vector n1 to n2 of support
    h(theta)=v0 cos(theta)+v1 sin(theta) times 1, cos(k theta), sin(k theta).
    Requires rational cos/sin endpoints (rational edge lengths).
    """
    c1, s1 = n1
    c2, s2 = n2
    a, b = v

    # integral of cos, sin
    int_cos = s2 - s1
    int_sin = -(c2 - c1)
    i0 = a * int_cos + b * int_sin

    # product-to-sum for k>=2
    # cos(theta) cos(k theta) = [cos((k-1)theta)+cos((k+1)theta)]/2
    # sin(theta) cos(k theta) = [sin((k+1)theta)-sin((k-1)theta)]/2
    # cos(theta) sin(k theta) = [sin((k+1)theta)+sin((k-1)theta)]/2
    # sin(theta) sin(k theta) = [cos((k-1)theta)-cos((k+1)theta)]/2
    def jcos(m):
        if m == 0:
            return F(0)  # angle measure not rational in general; avoided for odd k
        cm1, sm1 = _cheb_cos_sin(m, c1, s1)
        cm2, sm2 = _cheb_cos_sin(m, c2, s2)
        if m == 1:
            raise ValueError("integral of cos(theta) over sector needs angle")
        return (sm2 - sm1) / m

    def jsin(m):
        if m == 0:
            return F(0)
        cm1, sm1 = _cheb_cos_sin(m, c1, s1)
        cm2, sm2 = _cheb_cos_sin(m, c2, s2)
        if m == 1:
            raise ValueError("integral of sin(theta) over sector needs angle")
        return -(cm2 - cm1) / m

    if k == 1:
        raise ValueError("k=1 requires sector angle")
    # k odd >=3, k-1 >=2
    icos_cos = (jcos(k - 1) + jcos(k + 1)) / 2
    isin_cos = (jsin(k + 1) - jsin(k - 1)) / 2  # sin(theta) cos(k theta)
    icos_sin = (jsin(k + 1) + jsin(k - 1)) / 2  # cos(theta) sin(k theta)
    isin_sin = (jcos(k - 1) - jcos(k + 1)) / 2
    ikcos = a * icos_cos + b * isin_cos
    iksin = a * icos_sin + b * isin_sin
    return i0, ikcos, iksin


def _angle_cmp(u, v):
    """Exact CCW angle comparison for rational unit vectors."""
    def half(p):
        x, y = p
        return 0 if (y > 0 or (y == 0 and x >= 0)) else 1
    hu, hv = half(u), half(v)
    if hu != hv:
        return -1 if hu < hv else 1
    cr = u[0] * v[1] - u[1] * v[0]
    if cr > 0:
        return -1
    if cr < 0:
        return 1
    return 0


def polygon_support_integrals(K, ks: list[int]):
    """Exact integrals over [0,2pi) of h_K(theta), h*cos(k theta), h*sin(k theta).

    Requires K a CCW convex polygon with rational coordinates and rational
    edge lengths (so all outward unit normals are rational).
    """
    from functools import cmp_to_key

    n = len(K)
    if n < 2:
        return {k: (F(0), F(0)) for k in ks}
    if n == 2:
        # segment: integrate exactly via two opposite edges? Use polygon with 1 edge
        # handled below by n==2 special construction of two directed edges.
        pass
    # edge outward normals for CCW polygon
    edges = []
    normals = []
    for i in range(n):
        p = K[i]
        q = K[(i + 1) % n]
        ex, ey = q[0] - p[0], q[1] - p[1]
        length = sq_dist_sqrt(p, q)
        normals.append((ey / length, -ex / length))
        edges.append((p, q))
    order = sorted(range(n), key=cmp_to_key(lambda i, j: _angle_cmp(normals[i], normals[j])))
    out = {k: [F(0), F(0)] for k in ks}
    total0 = F(0)
    for idx in range(n):
        i = order[idx]
        j = order[(idx + 1) % n]
        n1 = normals[i]
        n2 = normals[j]
        # The vertex maximizing support in sector between normal of edge i and edge j
        # is the shared vertex: edge i ends at v = K[(i+1)%n] = edge j starts if j=(i+1)%n
        # In convex CCW polygon, sorted normals follow edge order, so j should be i+1 mod n.
        # Use the vertex that lies on both edge i and edge j.
        cand = {edges[i][0], edges[i][1]} & {edges[j][0], edges[j][1]}
        if len(cand) != 1:
            # Fallback: choose vertex maximizing a direction strictly inside sector
            mid = (n1[0] + n2[0], n1[1] + n2[1])
            if mid == (0, 0):
                mid = (n1[1], -n1[0])
            vtx = max(K, key=lambda p: p[0] * mid[0] + p[1] * mid[1])
        else:
            vtx = next(iter(cand))
        i0, _, _ = _angle_sector_integrals(vtx, n1, n2, 3)
        total0 += i0
        for k in ks:
            i0k, ikc, iks = _angle_sector_integrals(vtx, n1, n2, k)
            out[k][0] += ikc
            out[k][1] += iks
    return {"i0": total0, **{k: (out[k][0], out[k][1]) for k in ks}}


# ---------------------------------------------------------------------------
# Q(i) and Q(sqrt2,sqrt3) exact field arithmetic
# ---------------------------------------------------------------------------

class Qi:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = frac(a)
        self.b = frac(b)

    def __add__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return Qi(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return Qi(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return Qi(self.a * o.a - self.b * o.b, self.a * o.b + self.b * o.a)

    def __neg__(self):
        return Qi(-self.a, -self.b)

    def __eq__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        return f"Qi({self.a},{self.b})"

    def is_zero(self):
        return self.a == 0 and self.b == 0


Q23_ZERO = (F(0), F(0), F(0), F(0))


def q23(a=0, b=0, c=0, d=0):
    return (frac(a), frac(b), frac(c), frac(d))


def q23_add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def q23_sub(x, y):
    return tuple(a - b for a, b in zip(x, y))


def q23_mul(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return (
        a * e + 2 * b * f + 3 * c * g + 6 * d * h,
        a * f + b * e + 3 * c * h + 3 * d * g,
        a * g + c * e + 2 * b * h + 2 * d * f,
        a * h + d * e + b * g + c * f,
    )


def q23_scale(s, x):
    s = frac(s)
    return tuple(s * v for v in x)


def q23_inv(x):
    # norm = x0 + x1 sqrt2 + x2 sqrt3 + x3 sqrt6 -> invert via conjugate then solve;
    # use linear solve over Q for y such that x*y=1.
    basis = [q23(1, 0, 0, 0), q23(0, 1, 0, 0), q23(0, 0, 1, 0), q23(0, 0, 0, 1)]
    cols = [q23_mul(x, b) for b in basis]
    # 4x4 rational matrix: entries are coefficients (a,b,c,d) -> rows basis comps
    M = [[cols[j][i] for j in range(4)] + [F(1) if i == 0 else F(0)] for i in range(4)]
    # Gaussian elimination
    n = 4
    for c in range(n):
        piv = None
        for r in range(c, n):
            if M[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ZeroDivisionError
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                fac = M[r][c]
                M[r] = [a - fac * b for a, b in zip(M[r], M[c])]
    return tuple(M[i][n] for i in range(4))


# ---------------------------------------------------------------------------
# tiny sparse multivariate polynomial ring over Q (for exact identities)
# ---------------------------------------------------------------------------

class Poly:
    """Sparse polynomial in named variables with Fraction coefficients."""

    __slots__ = ("terms", "vars")

    def __init__(self, terms: dict[tuple[int, ...], F] | None = None, nvars: int = 0):
        self.vars = nvars
        self.terms = {k: frac(v) for k, v in (terms or {}).items() if v != 0}

    @staticmethod
    def var(i: int, nvars: int):
        e = tuple(1 if j == i else 0 for j in range(nvars))
        return Poly({e: F(1)}, nvars)

    @staticmethod
    def const(c, nvars):
        c = frac(c)
        if c == 0:
            return Poly({}, nvars)
        return Poly({tuple([0] * nvars): c}, nvars)

    def __add__(self, o):
        d = dict(self.terms)
        for k, v in o.terms.items():
            d[k] = d.get(k, F(0)) + v
            if d[k] == 0:
                del d[k]
        return Poly(d, self.vars)

    def __sub__(self, o):
        d = dict(self.terms)
        for k, v in o.terms.items():
            d[k] = d.get(k, F(0)) - v
            if d[k] == 0:
                del d[k]
        return Poly(d, self.vars)

    def __mul__(self, o):
        if isinstance(o, (int, F)):
            return Poly({k: v * frac(o) for k, v in self.terms.items()}, self.vars)
        d: dict[tuple[int, ...], F] = {}
        for k1, v1 in self.terms.items():
            for k2, v2 in o.terms.items():
                k = tuple(a + b for a, b in zip(k1, k2))
                d[k] = d.get(k, F(0)) + v1 * v2
        return Poly({k: v for k, v in d.items() if v != 0}, self.vars)

    def __neg__(self):
        return Poly({k: -v for k, v in self.terms.items()}, self.vars)

    def is_zero(self):
        return not self.terms

    def __eq__(self, o):
        return isinstance(o, Poly) and self.terms == o.terms
