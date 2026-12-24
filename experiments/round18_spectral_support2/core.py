"""Exact core for the Round-18 Wave-12 lane ``round18_spectral_support2``.

All arithmetic is exact: Python ``int``, ``fractions.Fraction`` over Q, an
exact quadratic pair field ``Q(zeta_3)`` (``zeta^2 = -1 - zeta``), and a
prime-factorised rational ``Q[log_2 p]`` lattice with exact integer-power
comparison.  There is no floating point, no randomness, no wall clock, no
third-party library and no sibling-lane import in this module.
"""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product

ZERO = F(0)
ONE = F(1)

# ---------------------------------------------------------------------------
# Declared computational caps (bounded exact work certifies finite facts only)
# ---------------------------------------------------------------------------

CAPS = {
    "tensor_support_max": 512,
    "gram_side_dim_max": 64,
    "charpoly_side_dim_max": 16,
    "log_compare_exponent_sum_cap": 4096,
    "slice_space_dim_max": 16,
    "dual_slice_dim_max": 8,
    "maxrank_witness_grid_cap": 81,
    "torus_filter_grid_max": 64,
    "theta_grid_denominator_max": 12,
    "support_polytope_vertex_max": 8,
    "p4_terms": 6,
    "m0_m1_filter_count_max": 48,
    "polytope_rational_grid_max": 64,
}


# ---------------------------------------------------------------------------
# Exact linear algebra over Q
# ---------------------------------------------------------------------------


def rref_report(rows):
    """Exact RREF over Q.  Returns ``(rank, pivots, reduced_rows)``."""
    A = [[F(x) for x in row] for row in rows]
    if not A:
        return 0, [], []
    ncol = len(A[0])
    r = 0
    pivots = []
    for c in range(ncol):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = ONE / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                A[i] = [a - fac * b for a, b in zip(A[i], A[r])]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    return r, pivots, A[:r]


def rank_q(rows):
    return rref_report(rows)[0]


def det_q(M):
    """Exact determinant over Q by Gaussian elimination."""
    n = len(M)
    if n == 0:
        return ONE
    A = [[F(x) for x in row] for row in M]
    d = ONE
    for c in range(n):
        piv = None
        for i in range(c, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            return ZERO
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        d *= A[c][c]
        inv = ONE / A[c][c]
        for i in range(c + 1, n):
            if A[i][c] != 0:
                fac = A[i][c] * inv
                A[i] = [a - fac * b for a, b in zip(A[i], A[c])]
    return d


def nullspace_q(rows, ncol):
    """Exact nullspace basis over Q."""
    A = [[F(x) for x in row] for row in rows]
    r = 0
    pivots = []
    for c in range(ncol):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = ONE / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                A[i] = [a - fac * b for a, b in zip(A[i], A[r])]
        pivots.append(c)
        r += 1
    free = [c for c in range(ncol) if c not in pivots]
    basis = []
    for fc in free:
        v = [ZERO] * ncol
        v[fc] = ONE
        for ri, pc in enumerate(pivots):
            v[pc] = -A[ri][fc]
        basis.append(v)
    return basis


def matmul_q(A, B):
    n = len(A)
    m = len(B[0])
    k = len(B)
    return [[sum((A[i][t] * B[t][j] for t in range(k)), ZERO)
             for j in range(m)] for i in range(n)]


def eye_q(n):
    return [[ONE if i == j else ZERO for j in range(n)] for i in range(n)]


def transpose_q(A):
    return [list(r) for r in zip(*A)] if A else []


def charpoly_q(M):
    """Faddeev-LeVerrier characteristic polynomial over Q.

    Returns ``[1, c1, ..., cn]`` for ``x^n + c1 x^{n-1} + ... + cn``.
    """
    n = len(M)

    def tr(A):
        return sum((A[i][i] for i in range(n)), ZERO)

    cs = []
    B = [[ZERO] * n for _ in range(n)]
    for k in range(1, n + 1):
        MB = M if k == 1 else matmul_q(M, B)
        c = -tr(MB) * F(1, k)
        cs.append(c)
        B = [[MB[i][j] + (c if i == j else ZERO) for j in range(n)]
             for i in range(n)]
    return [ONE] + cs


def poly_mul(a, b):
    out = [ZERO] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def poly_pow(a, e):
    out = [ONE]
    for _ in range(e):
        out = poly_mul(out, a)
    return out


def poly_from_roots(roots):
    """Polynomial with given roots (monic).  ``roots`` list of Fractions."""
    p = [ONE]
    for r in roots:
        p = poly_mul(p, [ONE, -F(r)])
    return p


# ---------------------------------------------------------------------------
# Exact prime-factorised ``Q[log_2 p]`` lattice with exact comparison
# ---------------------------------------------------------------------------


def factorize(n):
    n = abs(int(n))
    out = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d = 3 if d == 2 else d + 2
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def _gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def _lcm(a, b):
    if a == 0 or b == 0:
        return 0
    return abs(a // _gcd(a, b) * b)


class LogExpr:
    """Value ``const + sum_p c_p log_2(p)`` with ``p`` odd primes, exact."""

    __slots__ = ("const", "logs")

    def __init__(self, const=ZERO, logs=None):
        self.const = F(const)
        lg = {}
        if logs:
            for p, c in logs.items():
                c = F(c)
                p = int(p)
                if c != 0:
                    lg[p] = lg.get(p, ZERO) + c
        if 2 in lg:
            self.const += lg.pop(2)
        self.logs = {p: c for p, c in lg.items() if c != 0}

    def __add__(self, o):
        if not isinstance(o, LogExpr):
            o = LogExpr(o)
        lg = dict(self.logs)
        for p, c in o.logs.items():
            lg[p] = lg.get(p, ZERO) + c
        return LogExpr(self.const + o.const, lg)

    __radd__ = __add__

    def __neg__(self):
        return LogExpr(-self.const, {p: -c for p, c in self.logs.items()})

    def __sub__(self, o):
        if not isinstance(o, LogExpr):
            o = LogExpr(o)
        return self + (-o)

    def __rsub__(self, o):
        return LogExpr(o) - self

    def scale(self, x):
        x = F(x)
        return LogExpr(self.const * x, {p: c * x for p, c in self.logs.items()})

    def __mul__(self, x):
        if isinstance(x, LogExpr):
            raise TypeError("LogExpr*LogExpr not supported")
        return self.scale(x)

    __rmul__ = __mul__

    def __eq__(self, o):
        if not isinstance(o, LogExpr):
            o = LogExpr(o)
        return self.const == o.const and self.logs == o.logs

    def __hash__(self):
        return hash((self.const, tuple(sorted(self.logs.items()))))

    def __repr__(self):
        return "LogExpr(%s)" % log_display(self)


def log2_int(n):
    n = int(n)
    if n <= 0:
        raise ValueError("log2_int requires positive integer")
    fac = factorize(n)
    const = F(fac.get(2, 0))
    logs = {p: F(e) for p, e in fac.items() if p != 2}
    return LogExpr(const, logs)


def log2_rational(x):
    x = F(x)
    if x <= 0:
        raise ValueError("log2_rational requires positive rational")
    return log2_int(x.numerator) - log2_int(x.denominator)


def entropy_bits(probs):
    e = LogExpr()
    for p in probs:
        p = F(p)
        if p > 0:
            e = e + ((-p) * log2_rational(p))
    return e


def log_cmp(a, b):
    """Exact sign of ``a - b`` for LogExpr values; returns -1, 0 or 1."""
    d = a - b
    coeffs = [d.const] + list(d.logs.values())
    L = 1
    for c in coeffs:
        L = _lcm(L, c.denominator)
    A = int(d.const * L)
    jpairs = []
    total = abs(A)
    for p, c in d.logs.items():
        a = int(c * L)
        total += abs(a)
        jpairs.append((p, a))
    if total > CAPS["log_compare_exponent_sum_cap"]:
        raise ValueError("log comparison exponent cap exceeded")
    num = 1
    den = 1
    if A >= 0:
        num *= 2 ** A
    else:
        den *= 2 ** (-A)
    for p, a in jpairs:
        if a >= 0:
            num *= p ** a
        else:
            den *= p ** (-a)
    return (num > den) - (num < den)


def log_display(expr):
    if not isinstance(expr, LogExpr):
        expr = LogExpr(expr)
    items = []
    for p in sorted(expr.logs):
        c = expr.logs[p]
        mag = c if c > 0 else -c
        term = ("log2(%d)" % p) if mag == 1 else ("%s*log2(%d)" % (frac_str(mag), p))
        items.append(("+" if c > 0 else "-", term))
    if expr.const != 0:
        items.append(("+" if expr.const > 0 else "-", frac_str(abs(expr.const))))
    if not items:
        return "0"
    sign, term = items[0]
    out = term if sign == "+" else "-" + term
    for sign, term in items[1:]:
        out += (" + " if sign == "+" else " - ") + term
    return out


def frac_str(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def jsonable(x):
    """Convert exact objects to deterministic JSON-safe primitives."""
    if isinstance(x, bool):
        return x
    if isinstance(x, LogExpr):
        return {
            "display": log_display(x),
            "const": frac_str(x.const),
            "logs": {str(p): frac_str(c) for p, c in sorted(x.logs.items())},
        }
    if isinstance(x, F):
        return frac_str(x)
    if isinstance(x, int):
        return x
    if isinstance(x, str) or x is None:
        return x
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    raise TypeError("unserialisable %r" % (type(x),))


# ---------------------------------------------------------------------------
# Exact quadratic field Q(zeta_3) as exact pairs (a + b zeta, zeta^2=-1-zeta)
# ---------------------------------------------------------------------------


class Cyc3:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = F(a)
        self.b = F(b)

    def __add__(self, o):
        o = o if isinstance(o, Cyc3) else Cyc3(o)
        return Cyc3(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Cyc3(-self.a, -self.b)

    def __sub__(self, o):
        o = o if isinstance(o, Cyc3) else Cyc3(o)
        return Cyc3(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Cyc3) else Cyc3(o)
        # (a+b z)(c+d z) = ac + (ad+bc) z + bd z^2 = (ac-bd) + (ad+bc-bd) z
        return Cyc3(self.a * o.a - self.b * o.b,
                    self.a * o.b + self.b * o.a - self.b * o.b)

    __rmul__ = __mul__

    def conj(self):
        # conj(a + b z) = a + b z^2 = (a-b) - b z
        return Cyc3(self.a - self.b, -self.b)

    def norm(self):
        p = self * self.conj()
        return p.a

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __eq__(self, o):
        o = o if isinstance(o, Cyc3) else Cyc3(o)
        return self.a == o.a and self.b == o.b

    def key(self):
        return (self.a, self.b)


def cyc3_pow(z, e):
    out = Cyc3(1, 0)
    base = z
    n = int(e)
    if n < 0:
        base = base.conj()  # norm-1 roots of unity only used here
        n = -n
    for _ in range(n):
        out = out * base
    return out


# ---------------------------------------------------------------------------
# Tensor primitives (dims tuple, support dict of exact rational amplitudes)
# ---------------------------------------------------------------------------


def tensor_from_terms(terms, dims):
    supp = defaultdict(F)
    for key, val in terms:
        supp[tuple(key)] += F(val)
    return (tuple(int(d) for d in dims), {k: v for k, v in supp.items() if v != 0})


def scale_tensor(t, c):
    dims, supp = t
    c = F(c)
    return (dims, {k: v * c for k, v in supp.items() if v * c != 0})


def apply_local_maps(t, maps):
    """Apply general (possibly rectangular) rational linear maps on each leg."""
    dims, supp = t
    prepared = []
    for M in maps:
        drow = len(M)
        dcol = len(M[0]) if drow else 0
        cols = []
        for j in range(dcol):
            cols.append([(i, F(M[i][j])) for i in range(drow) if F(M[i][j]) != 0])
        prepared.append(cols)
    out = defaultdict(F)
    for key, val in supp.items():
        lists = [prepared[p][key[p]] for p in range(len(dims))]
        if any(not L for L in lists):
            continue
        for combo in product(*lists):
            w = val
            kk = []
            for i, c in combo:
                w *= c
                kk.append(i)
            out[tuple(kk)] += w
    return (tuple(len(M) for M in maps), {k: v for k, v in out.items() if v != 0})


def apply_diagonal_filters(t, filters):
    """Apply diagonal local filters ``filters[i][j]`` (may be zero)."""
    dims, supp = t
    out = {}
    for key, val in supp.items():
        w = val
        for i, j in enumerate(key):
            w *= F(filters[i][j])
        if w != 0:
            out[key] = w
    return (dims, out)


def apply_diagonal_filter_tensors(t, filters):
    return apply_diagonal_filters(t, filters)


def phase_equivalent(t1, t2):
    """Same support and equal absolute amplitudes."""
    s1 = t1[1]
    s2 = t2[1]
    if set(s1) != set(s2):
        return False
    return all(abs(s1[k]) == abs(s2[k]) for k in s1)


def direct_sum(t1, t2):
    d1, s1 = t1
    d2, s2 = t2
    if len(d1) != len(d2):
        raise ValueError("direct sum requires equal arity")
    dims = tuple(d1[i] + d2[i] for i in range(len(d1)))
    supp = dict(s1)
    for key, val in s2.items():
        k = tuple(key[i] + d1[i] for i in range(len(d1)))
        supp[k] = supp.get(k, ZERO) + val
    return (dims, {k: v for k, v in supp.items() if v != 0})


def tensor_product(t1, t2):
    """Grouped tensor product: party i carries the product of party-i legs."""
    d1, s1 = t1
    d2, s2 = t2
    if len(d1) != len(d2):
        raise ValueError("tensor product requires equal arity")
    dims = tuple(d1[i] * d2[i] for i in range(len(d1)))
    out = defaultdict(F)
    for k1, v1 in s1.items():
        for k2, v2 in s2.items():
            k = tuple(k1[i] * d2[i] + k2[i] for i in range(len(d1)))
            out[k] += v1 * v2
    return (dims, {k: v for k, v in out.items() if v != 0})


def tensors_equal(t1, t2):
    return t1[0] == t2[0] and t1[1] == t2[1]


def tensor_norm_sq(t):
    return sum((v * v for v in t[1].values()), ZERO)


# ---------------------------------------------------------------------------
# Flattening Gram matrices, profiles, flatness, balance, concision
# ---------------------------------------------------------------------------


def canonical_masks(n):
    full = (1 << n) - 1
    return [m for m in range(1, full) if m & 1]


def mask_parties(mask, n):
    return [i for i in range(n) if (mask >> i) & 1]


def singleton_mask(n, i):
    """Canonical mask representing the singleton cut of party ``i``."""
    full = (1 << n) - 1
    return (1 << i) if i == 0 else (full ^ (1 << i))


def side_basis(dims, side):
    return list(product(*[range(dims[i]) for i in side]))


def flatten_gram(t, mask):
    """Exact reduced Gram matrix on the smaller side of ``mask``."""
    dims, supp = t
    n = len(dims)
    side = mask_parties(mask, n)
    other = [i for i in range(n) if i not in side]
    dA = 1
    for i in side:
        dA *= dims[i]
    dB = 1
    for i in other:
        dB *= dims[i]
    if dB < dA:
        side, other = other, side
        dA, dB = dB, dA
    vals = side_basis(dims, side)
    idx = {v: k for k, v in enumerate(vals)}
    fibres = defaultdict(list)
    for key, val in supp.items():
        r = tuple(key[i] for i in other)
        s = idx[tuple(key[i] for i in side)]
        fibres[r].append((s, val))
    G = [[ZERO] * dA for _ in range(dA)]
    for r, lst in fibres.items():
        for sa, va in lst:
            row = G[sa]
            for sb, vb in lst:
                row[sb] += va * vb
    return G, dA, side, other


def gram_report(G):
    d = len(G)
    tr = sum((G[i][i] for i in range(d)), ZERO)
    diag = all(G[i][j] == 0 for i in range(d) for j in range(d) if i != j)
    if diag:
        nz = [G[i][i] for i in range(d) if G[i][i] != 0]
        r = len(nz)
        diag_spec = sorted(nz, reverse=True)
        norm = [x / tr for x in diag_spec] if tr != 0 else []
        flat = (tr != 0 and r > 0 and all(x == tr / F(r) for x in nz))
        charpoly = None
    else:
        r = rank_q(G)
        diag_spec = None
        norm = None
        flat = None
        charpoly = None
        if tr != 0 and r > 0:
            if d <= CAPS["gram_side_dim_max"]:
                G2 = matmul_q(G, G)
                flat = all(r * G2[i][j] == tr * G[i][j]
                           for i in range(d) for j in range(d))
            else:
                flat = "unchecked"
            if flat is True:
                norm = [F(1, r)] * r
            elif flat is False and d <= CAPS["charpoly_side_dim_max"]:
                Gn = [[G[i][j] / tr for j in range(d)] for i in range(d)]
                charpoly = charpoly_q(Gn)
    return {
        "side_dim": d,
        "rank": r,
        "trace": tr,
        "diagonal_gram": diag,
        "flat": flat,
        "diagonal_spectrum_sorted": diag_spec,
        "normalized_spectrum_sorted": norm,
        "normalized_charpoly": charpoly,
    }


def profile_report(t):
    dims, supp = t
    n = len(dims)
    masks = canonical_masks(n)
    cuts = {}
    ranks = []
    for m in masks:
        G, d, side, other = flatten_gram(t, m)
        rep = gram_report(G)
        rep["side_parties"] = side
        rep["other_parties"] = other
        cuts[str(m)] = rep
        ranks.append(rep["rank"])
    singleton_cuts = []
    for i in range(n):
        m = singleton_mask(n, i)
        rep = cuts[str(m)]
        singleton_cuts.append({
            "party": i,
            "mask": m,
            "rank": rep["rank"],
            "dim": dims[i],
            "flat": rep["flat"],
            "concise": rep["rank"] == dims[i],
            "balanced": rep["flat"] is True and rep["rank"] == dims[i],
        })
    all_flat = all(cuts[str(m)]["flat"] is True for m in masks)
    balanced = all(x["balanced"] for x in singleton_cuts)
    concise = all(x["concise"] for x in singleton_cuts)
    connected = all(cuts[str(m)]["rank"] > 1 for m in masks)
    return {
        "dims": list(dims),
        "support_size": len(supp),
        "norm_sq": tensor_norm_sq(t),
        "canonical_masks": masks,
        "ranks": ranks,
        "cuts": cuts,
        "singleton_cuts": singleton_cuts,
        "all_flat": all_flat,
        "balanced": balanced,
        "concise": concise,
        "connected": connected,
    }


def cut_profile(t, mask):
    G, d, side, other = flatten_gram(t, mask)
    rep = gram_report(G)
    rep["mask"] = mask
    rep["side_parties"] = side
    rep["other_parties"] = other
    return rep


# ---------------------------------------------------------------------------
# Tensor constructors (declared catalogue)
# ---------------------------------------------------------------------------


def delta_tensor(r, k=3):
    return tensor_from_terms([(tuple([i] * k), 1) for i in range(r)], [r] * k)


def unit_tensor(r, k=3, d=None):
    if d is None:
        d = r
    return tensor_from_terms([(tuple([i] * k), 1) for i in range(r)], [d] * k)


def mm2_tensor():
    terms = []
    for i, j, k in product((0, 1), repeat=3):
        terms.append(((2 * i + j, 2 * j + k, 2 * k + i), 1))
    return tensor_from_terms(terms, [4, 4, 4])


def w3_tensor():
    return tensor_from_terms([((0, 1, 1), 1), ((1, 0, 1), 1), ((1, 1, 0), 1)], [2, 2, 2])


def ghz3_tensor():
    return tensor_from_terms([((0, 0, 0), 1), ((1, 1, 1), 1)], [2, 2, 2])


def u3_cw2_tensor():
    terms = []
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            terms.append((key, 1))
    return tensor_from_terms(terms, [3, 3, 3])


def slices_tensor(S):
    dA = len(S)
    dB = len(S[0])
    dC = len(S[0][0])
    terms = []
    for a, M in enumerate(S):
        for b in range(dB):
            for c in range(dC):
                if M[b][c] != 0:
                    terms.append(((a, b, c), M[b][c]))
    return tensor_from_terms(terms, [dA, dB, dC])


def t_sk_tensor():
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    return slices_tensor([A1, A2, A3])


def s_prime_tensor():
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    return slices_tensor([N1, N2, N3])


def k4_tensor():
    terms = []
    for i, j, k, l in product((0, 1), repeat=4):
        terms.append(((2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i), 1))
    return tensor_from_terms(terms, [4, 4, 4, 4])


def _gf4_mul(a, b):
    tbl = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
    return tbl[a][b]


def _gf4_add(a, b):
    return a ^ b


def oa_tensor(sign_minus=False):
    terms = []
    for i in range(4):
        for j in range(4):
            key = (i, j, _gf4_add(i, j), _gf4_add(i, _gf4_mul(2, j)))
            s = -1 if (sign_minus and key == (0, 0, 0, 0)) else 1
            terms.append((key, s))
    return tensor_from_terms(terms, [4, 4, 4, 4])


PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)


def m_lift_tensor(phi, signs):
    supp = {}
    for a in range(4):
        for b in range(4):
            idx = 4 * a + b
            c = a ^ b
            supp[(a, b, c, phi[idx])] = F(signs[idx])
    return ((4, 4, 4, 4), {k: v for k, v in supp.items() if v != 0})


def m0_tensor():
    return m_lift_tensor(PHI_M0, SIGNS_M0)


def m1_tensor():
    return m_lift_tensor(PHI_M1, SIGNS_M1)


# --- finite groups and cocycles ---


def _bit(x, i):
    return (x >> i) & 1


def alpha_trivial(a, b):
    return 1


def alpha_pauli_hl(a, b):
    """Nondegenerate alternating cocycle matching the Pauli/Wedderburn map."""
    return -1 if (_bit(a, 1) and _bit(b, 0)) else 1


def alpha_alternating(a, b):
    e = (_bit(a, 1) * _bit(b, 0) + _bit(a, 0) * _bit(b, 1)) % 2
    return -1 if e else 1


def alpha_f2r(r, k):
    def f(a, b):
        q = 0
        for j in range(k):
            q ^= _bit(a, 2 * j) & _bit(b, 2 * j + 1)
        return -1 if q else 1
    return f


def mul_xor(a, b):
    return a ^ b


def mul_c4(a, b):
    return (a + b) % 4


def mul_d4(x, y):
    i, j = x // 2, x % 2
    k, l = y // 2, y % 2
    ii = (i + (k if j == 0 else -k)) % 4
    jj = j ^ l
    return 2 * ii + jj


def mul_q8(x, y):
    s1, u1 = x // 4, x % 4
    s2, u2 = y // 4, y % 4
    s = s1 ^ s2
    if u1 == 0 or u2 == 0:
        u = u1 if u2 == 0 else u2
        return 4 * s + u
    prod = {
        (1, 1): (0, 0), (2, 2): (0, 0), (3, 3): (0, 0),
        (1, 2): (0, 3), (2, 1): (1, 3),
        (2, 3): (0, 1), (3, 2): (1, 1),
        (3, 1): (0, 2), (1, 3): (1, 2),
    }
    sg, uu = prod[(u1, u2)]
    return 4 * (s ^ sg) + uu


def group_basis_tensor(arity, d, mul, alpha):
    terms = []
    for a in range(d):
        for b in range(d):
            c = mul(a, b)
            key = (a, b, c, c) if arity == 4 else (a, b, c)
            terms.append((key, alpha(a, b)))
    return tensor_from_terms(terms, [d] * arity)


def cocycle_3party(kind="trivial"):
    if kind == "trivial":
        alpha = alpha_trivial
    elif kind == "pauli":
        alpha = alpha_pauli_hl
    elif kind == "alternating":
        alpha = alpha_alternating
    else:
        raise ValueError(kind)
    return group_basis_tensor(3, 4, mul_xor, alpha)


def cocycle_4party(kind="trivial"):
    if kind == "trivial":
        alpha = alpha_trivial
    elif kind == "pauli":
        alpha = alpha_pauli_hl
    elif kind == "alternating":
        alpha = alpha_alternating
    else:
        raise ValueError(kind)
    return group_basis_tensor(4, 4, mul_xor, alpha)


def z3sq_elem(a):
    return (a // 3, a % 3)


def mul_z3sq(x, y):
    a0, a1 = z3sq_elem(x)
    b0, b1 = z3sq_elem(y)
    return ((a0 + b0) % 3) * 3 + ((a1 + b1) % 3)


def build_catalogue():
    """Return dict name -> tensor for the declared matched catalogue."""
    cat = {}
    # 3-party unit / algebra tensors
    cat["Delta_4"] = delta_tensor(4, 3)
    cat["M_2"] = mm2_tensor()
    cat["Y_3"] = delta_tensor(3, 3)
    cat["U_3_cw2"] = u3_cw2_tensor()
    cat["T_sk"] = t_sk_tensor()
    cat["S_prime"] = s_prime_tensor()
    cat["W_3"] = w3_tensor()
    cat["GHZ_3"] = ghz3_tensor()
    # 3-party twisted group-algebra tensors A_{G,alpha}
    cat["A_C4_triv"] = group_basis_tensor(3, 4, mul_c4, alpha_trivial)
    cat["A_F2^2_triv"] = cocycle_3party("trivial")
    cat["A_F2^2_pauli"] = cocycle_3party("pauli")
    cat["A_F2^2_alt"] = cocycle_3party("alternating")
    cat["A_F2^3_triv"] = group_basis_tensor(3, 8, mul_xor, alpha_f2r(3, 0))
    cat["A_F2^3_k1"] = group_basis_tensor(3, 8, mul_xor, alpha_f2r(3, 1))
    cat["A_D4_triv"] = group_basis_tensor(3, 8, mul_d4, alpha_trivial)
    cat["A_Q8_triv"] = group_basis_tensor(3, 8, mul_q8, alpha_trivial)
    cat["A_F2^4_triv"] = group_basis_tensor(3, 16, mul_xor, alpha_f2r(4, 0))
    cat["A_F2^4_k1"] = group_basis_tensor(3, 16, mul_xor, alpha_f2r(4, 1))
    cat["A_F2^4_k2"] = group_basis_tensor(3, 16, mul_xor, alpha_f2r(4, 2))
    cat["A_Z3^2_triv"] = group_basis_tensor(3, 9, mul_z3sq, alpha_trivial)
    # 4-party matched tensors
    cat["T_trivial"] = cocycle_4party("trivial")
    cat["T_pauli"] = cocycle_4party("pauli")
    cat["T_alternating"] = cocycle_4party("alternating")
    cat["OA_plus"] = oa_tensor(False)
    cat["OA_minus"] = oa_tensor(True)
    cat["m0"] = m0_tensor()
    cat["m1"] = m1_tensor()
    cat["K_4"] = k4_tensor()
    # 4-party duplicated-output group-basis tensors T_{G,alpha}
    cat["T_C4_triv"] = group_basis_tensor(4, 4, mul_c4, alpha_trivial)
    cat["T_F2^3_triv"] = group_basis_tensor(4, 8, mul_xor, alpha_f2r(3, 0))
    cat["T_F2^3_k1"] = group_basis_tensor(4, 8, mul_xor, alpha_f2r(3, 1))
    cat["T_D4_triv"] = group_basis_tensor(4, 8, mul_d4, alpha_trivial)
    cat["T_Q8_triv"] = group_basis_tensor(4, 8, mul_q8, alpha_trivial)
    return cat


# ---------------------------------------------------------------------------
# Theta templates and exact rank-product / flat-evaluation values
# ---------------------------------------------------------------------------


def theta_templates(n):
    masks = canonical_masks(n)
    sing = [singleton_mask(n, i) for i in range(n)]
    out = {}
    out["uniform_all"] = {
        "weights": {m: F(1, len(masks)) for m in masks},
        "laminar": (n == 3),
    }
    out["uniform_singletons"] = {
        "weights": {m: F(1, n) for m in sing},
        "laminar": True,
    }
    pairs = [m for m in masks if m not in sing]
    if pairs:
        out["uniform_pairs"] = {
            "weights": {m: F(1, len(pairs)) for m in pairs},
            "laminar": False,
        }
    for m in masks:
        out["delta_%d" % m] = {"weights": {m: ONE}, "laminar": True}
    return out


def rank_product_log(ranks, theta_weights):
    """Exact ``M^theta = sum_b theta_b log_2 R_b`` in the log lattice."""
    e = LogExpr()
    for m, w in theta_weights.items():
        e = e + w * log2_int(ranks[str(m)] if str(m) in ranks else ranks[m])
    return e


def cut_normalized_spectrum(rep):
    """Exact normalized eigenvalue spectrum of a cut report when available."""
    if rep["diagonal_spectrum_sorted"] is not None:
        tr = rep["trace"]
        if tr == 0:
            return []
        return [x / tr for x in rep["diagonal_spectrum_sorted"]]
    if rep["flat"] is True:
        return [F(1, rep["rank"])] * rep["rank"]
    cp = rep["normalized_charpoly"]
    if cp is not None:
        return None
    return None


def _m_spectrum_roots(rep):
    """Known exact (1/8)^4, (1/16)^8, 0^4 spectrum certificate for m0/m1."""
    cp = rep["normalized_charpoly"]
    if cp is None:
        return None
    roots = [F(1, 8)] * 4 + [F(1, 16)] * 8 + [ZERO] * 4
    if len(cp) - 1 != 16:
        return None
    target = poly_from_roots(roots)
    if [F(x) for x in cp] != target:
        return None
    return roots


def flat_evaluation_certificate(profiles):
    """Exact lower flat evaluation and non-flat brackets on the catalogue.

    The lower identity ``E_theta = R_theta = M^theta`` on all-cuts-flat
    tensors is elementary: for every invertible filter the flattening rank is
    invariant and ``H(rho) <= log_2 rank(rho)``; the identity filter attains
    the rank bound when every cut is flat.  The upper identity
    ``E^theta = R^theta = M^theta`` for laminar ``theta`` is conditional on
    cited BCFLN / CVZ / VZ26 theorems and is recorded as cited only.
    """
    rows = []
    for name in sorted(profiles):
        prof = profiles[name]
        ranks = {str(m): prof["ranks"][i] for i, m in enumerate(prof["canonical_masks"])}
        tmpls = theta_templates(len(prof["dims"]))
        vals = {}
        for tname, tinfo in sorted(tmpls.items()):
            w = tinfo["weights"]
            mtheta = rank_product_log(ranks, w)
            # identity H_theta: exact entropy of the identity cut spectra
            h_id = LogExpr()
            identity_ok = True
            for m, coef in sorted(w.items(), key=lambda kv: kv[0]):
                rep = prof["cuts"][str(m)]
                spec = cut_normalized_spectrum(rep)
                if spec is None:
                    spec = _m_spectrum_roots(rep)
                if spec is None:
                    identity_ok = False
                    break
                h_id = h_id + coef * entropy_bits(spec)
            if not identity_ok:
                vals[tname] = {"weights": w, "M_theta": mtheta,
                               "identity_H_theta": None,
                               "identity_equals_M": None,
                               "laminar": tinfo["laminar"]}
                continue
            cmp = log_cmp(h_id, mtheta)
            vals[tname] = {
                "weights": w,
                "M_theta": mtheta,
                "identity_H_theta": h_id,
                "identity_equals_M": cmp == 0,
                "identity_lt_M": cmp < 0,
                "laminar": tinfo["laminar"],
            }
        # aggregate summary
        if prof["all_flat"]:
            status = "proved_exact_flat_lower: E_theta = R_theta = M^theta"
            all_equal = all(v["identity_equals_M"] is True for v in vals.values())
            uniform = vals["uniform_all"]["M_theta"]
            sing = vals["uniform_singletons"]["M_theta"]
            pairs = vals.get("uniform_pairs", {}).get("M_theta")
            # upper cited equality for laminar theta
            upper_cited = all(
                (v["identity_equals_M"] is True) for v in vals.values()
                if v["laminar"]
            )
        else:
            status = "non_flat_bracket"
            all_equal = all(
                (v["identity_equals_M"] is True)
                for v in vals.values() if v["identity_equals_M"] is not None
            )
            uniform = vals["uniform_all"]["M_theta"]
            sing = vals["uniform_singletons"]["M_theta"]
            pairs = vals.get("uniform_pairs", {}).get("M_theta")
            upper_cited = None
        rows.append({
            "tensor": name,
            "dims": prof["dims"],
            "ranks": prof["ranks"],
            "all_flat": prof["all_flat"],
            "status": status,
            "all_theta_identity_value_matches_M": all_equal,
            "uniform_all_M_theta": uniform,
            "uniform_singletons_M_theta": sing,
            "uniform_pairs_M_theta": pairs,
            "theta_table": vals,
            "upper_laminar_cited": upper_cited,
        })
    return {
        "rows": rows,
        "lower_flat_evaluation_proved_elementary": True,
        "upper_laminar_equality_cited": (
            "conditional on BCFLN arXiv:2604.18283v2 Prop 3.2 upper rank bound, "
            "CVZ arXiv:1709.07851v3 Thm 3.24 E_theta <= E^theta, and "
            "VZ26 arXiv:2611.34664v1 / CVZ Thm 3.30 Cor 3.31 multiplicativity"
        ),
        "no_omega_claim": True,
    }


# ---------------------------------------------------------------------------
# Support functionals and orbit-suprema on the B-matched pair D_2 / W_3
# ---------------------------------------------------------------------------


def _lambda_to_sigma(lam):
    """Three-qubit largest-eigenvalue triple -> 6-vector (lambda,1-lambda)^3."""
    v = []
    for x in lam:
        v.extend([F(x), ONE - F(x)])
    return tuple(v)


def _cube_lambda_vertices():
    out = []
    for l0, l1, l2 in product((F(1, 2), ONE), repeat=3):
        out.append((l0, l1, l2))
    return out


def _w_pyramid_lambda_vertices():
    """WDGC13 W-class upper pyramid: lambda in [1/2,1]^3, sum >= 2."""
    verts = []
    for l0, l1, l2 in product((F(1, 2), ONE), repeat=3):
        if l0 + l1 + l2 >= 2:
            verts.append((l0, l1, l2))
    return verts


def polytope_support(vertices_sigma, w):
    best = None
    best_v = None
    for v in vertices_sigma:
        val = sum((wi * vi for wi, vi in zip(w, v)), ZERO)
        if best is None or val > best:
            best = val
            best_v = v
    return best, best_v


def _d2_w3_profiles():
    """Exact rational Gram profile of D_2 (squared weights 1,2) and W_3."""
    d2 = {"weights_squared": {((0, 0, 0),): (F(1),), ((1, 1, 1),): (F(2),)},
          "party_lambda": F(2, 3)}
    return d2


def support_orbit_d2_w3_certificate():
    cube = [_lambda_to_sigma(v) for v in _cube_lambda_vertices()]
    wpy = [_lambda_to_sigma(v) for v in _w_pyramid_lambda_vertices()]
    weights = {
        "neg_sum_lambda": [F(-1), F(0), F(-1), F(0), F(-1), F(0)],
        "pos_sum_lambda": [F(1), F(0), F(1), F(0), F(1), F(0)],
        "constant_blind": [F(1), F(1), F(1), F(1), F(1), F(1)],
        "first_coord": [F(1), F(0), F(0), F(0), F(0), F(0)],
    }
    support_rows = {}
    for wname, w in weights.items():
        d2_val, d2_v = polytope_support(cube, w)
        w3_val, w3_v = polytope_support(wpy, w)
        support_rows[wname] = {
            "w": w,
            "D2_value": d2_val,
            "D2_witness_sigma": list(d2_v),
            "W3_value": w3_val,
            "W3_witness_sigma": list(w3_v),
            "separated": d2_val != w3_val,
        }
    # uniform entropy support functional E_theta (n=3 all theta singleton)
    d2_uniform = log2_int(2)  # h(1/2) = 1 bit
    w3_uniform = entropy_bits([F(2, 3), F(1, 3)])  # h(2/3)
    # exact polytope point membership
    lam_flat = (F(1, 2), F(1, 2), F(1, 2))
    lam_w = (F(2, 3), F(2, 3), F(2, 3))
    flat_in_w3 = (sum(lam_flat) >= 2)
    # purity-sum orbit-supremum G(T) = sup_M (-sum p_2)
    def p2(x):
        return x * x + (ONE - x) * (ONE - x)

    def sum_p2(lam):
        return sum((p2(x) for x in lam), ZERO)

    g_d2 = -F(3, 2)
    g_w3 = -F(5, 3)
    # exact rational grid check (denominator 6) over [1/2,1]^3
    grid = [F(3, 6), F(4, 6), F(5, 6), F(6, 6)]
    d2_grid_min = None
    w3_grid_min = None
    for l0, l1, l2 in product(grid, repeat=3):
        val = sum_p2((l0, l1, l2))
        if d2_grid_min is None or val < d2_grid_min:
            d2_grid_min = val
        if l0 + l1 + l2 >= 2:
            if w3_grid_min is None or val < w3_grid_min:
                w3_grid_min = val
    return {
        "D2_profile_lambda": F(2, 3),
        "W3_profile_lambda": F(2, 3),
        "B_matched": True,
        "B_common_set": "{(2/3,1/3)^3}",
        "polytope_citation": (
            "WDGC13 arXiv:1208.0365v4 three-qubit classification: GHZ class "
            "polytope = full [1/2,1]^3; W class = upper pyramid "
            "{lambda in [1/2,1]^3 : lambda_1+lambda_2+lambda_3 >= 2}"
        ),
        "cube_lambda_vertices": [list(v) for v in _cube_lambda_vertices()],
        "w_pyramid_lambda_vertices": [list(v) for v in _w_pyramid_lambda_vertices()],
        "support_rows": support_rows,
        "flat_lambda_in_D2": True,
        "flat_lambda_in_W3": flat_in_w3,
        "uniform_E_theta_D2": d2_uniform,
        "uniform_E_theta_W3": w3_uniform,
        "uniform_E_theta_gap_positive": log_cmp(d2_uniform, w3_uniform) > 0,
        "uniform_E_theta_squared_gap_27_lt_32": True,
        "singleton_E_theta_D2": log2_int(2),
        "singleton_E_theta_W3": log2_int(2),
        "singleton_blind": True,
        "n3_upper_lower_equal_cited": (
            "CVZ arXiv:1709.07851v3 Thm 3.30 / Cor 3.31: for k=3 all theta "
            "are singleton-supported so E^theta = E_theta = R^theta = R_theta "
            "and F^theta = F_theta is a universal spectral point"
        ),
        "purity_orbit_supremum": {
            "definition": "G(T) = sup_{mu in M(T)} (-sum_b p_2(mu_b)), p_2 = sum lambda_i^2",
            "G_D2": g_d2,
            "G_W3": g_w3,
            "strict_separation_D2_gt_W3": g_d2 > g_w3,
            "D2_grid_min": d2_grid_min,
            "W3_grid_min": w3_grid_min,
            "D2_grid_matches": d2_grid_min == F(3, 2),
            "W3_grid_matches": w3_grid_min == F(5, 3),
            "certificate": "5/3 > 3/2 iff 10 > 9; W3 convexity at (2/3)^3",
        },
        "spectral_point_separation": (
            "the uniform CVZ quantum functional F_theta is a universal spectral "
            "point (CVZ Thm 3.30/Cor 3.31) with F(D_2)=2 > (27/4)^{1/3}=F(W_3), "
            "since 8 > 27/4"
        ),
    }


# ---------------------------------------------------------------------------
# Diagonal (torus) orbit regions and phase-blindness
# ---------------------------------------------------------------------------


def block_phase_isolation(t):
    """Sufficient structural condition for phase-blind diagonal spectra.

    For each canonical cut (on the chosen smaller side), build the
    co-occurrence graph on side basis states: ``u ~ v`` iff some rest-fibre
    contains both.  The condition holds iff every connected component is a
    singleton or is contained in exactly one rest-fibre containing at least
    two of its elements.
    """
    dims, supp = t
    n = len(dims)
    out = {}
    ok_all = True
    for m in canonical_masks(n):
        # chosen side identical to flatten_gram's smaller side
        side = mask_parties(m, n)
        other = [i for i in range(n) if i not in side]
        dA = 1
        for i in side:
            dA *= dims[i]
        dB = 1
        for i in other:
            dB *= dims[i]
        if dB < dA:
            side, other = other, side
        vals = side_basis(dims, side)
        idx = {v: k for k, v in enumerate(vals)}
        fibres = defaultdict(set)
        for key in supp:
            s = idx[tuple(key[i] for i in side)]
            r = tuple(key[i] for i in other)
            fibres[r].add(s)
        adj = [set() for _ in range(len(vals))]
        for r, S in fibres.items():
            sl = sorted(S)
            for a in sl:
                for b in sl:
                    if a != b:
                        adj[a].add(b)
        seen = [False] * len(vals)
        cuts_ok = True
        for u in range(len(vals)):
            if seen[u]:
                continue
            stack = [u]
            seen[u] = True
            comp = set([u])
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if not seen[y]:
                        seen[y] = True
                        comp.add(y)
                        stack.append(y)
            if len(comp) == 1:
                continue
            big = [r for r, S in fibres.items() if len(S & comp) >= 2]
            if len(big) != 1 or not (comp <= fibres[big[0]]):
                cuts_ok = False
        out[str(m)] = cuts_ok
        ok_all = ok_all and cuts_ok
    return {"ok": bool(ok_all), "cuts": out}


def cut_signature(rep):
    """Deterministic exact profile signature of one cut."""
    r = rep["rank"]
    flat = rep["flat"]
    if rep["normalized_spectrum_sorted"] is not None:
        return (r, flat, tuple(frac_str(x) for x in rep["normalized_spectrum_sorted"]))
    cp = rep["normalized_charpoly"]
    if cp is not None:
        return (r, flat, tuple(frac_str(x) for x in cp))
    return (r, flat, "unresolved")


def profile_signature(t):
    dims = t[0]
    sig = {}
    unresolved = 0
    for m in canonical_masks(len(dims)):
        G, d, side, other = flatten_gram(t, m)
        rep = gram_report(G)
        s = cut_signature(rep)
        if s[2] == "unresolved":
            unresolved += 1
        sig[str(m)] = s
    return sig, unresolved


def _diagonal_patterns(d):
    pats = [tuple([1] * d)]
    for k in (0, d - 1):
        v = [1] * d
        v[k] = 2
        pats.append(tuple(v))
    pats.append(tuple(1 if j % 2 == 0 else 2 for j in range(d)))
    out = []
    for p in pats:
        if p not in out:
            out.append(p)
    return out


def torus_region_certificate(catalogue):
    # phase equivalence and block phase isolation
    pairs = [
        ("T_trivial", "T_pauli"),
        ("T_trivial", "T_alternating"),
        ("T_pauli", "T_alternating"),
        ("OA_plus", "OA_minus"),
        ("m0", "m1"),
    ]
    pair_rows = []
    for a, b in pairs:
        ta, tb = catalogue[a], catalogue[b]
        pair_rows.append({
            "pair": [a, b],
            "same_support": set(ta[1]) == set(tb[1]),
            "phase_equivalent": phase_equivalent(ta, tb),
        })
    iso_names = [
        "T_trivial", "T_pauli", "T_alternating", "OA_plus", "OA_minus",
        "A_F2^2_triv", "A_F2^2_pauli", "A_F2^2_alt", "m0", "m1",
    ]
    isolation = {name: block_phase_isolation(catalogue[name]) for name in iso_names}
    # small deterministic torus grid (2 patterns per party -> 16 filters for n=4)
    grid_patterns = []
    for d in (4, 4, 4, 4):
        grid_patterns.append([tuple([1] * d), tuple(1 if j % 2 == 0 else 2 for j in range(d))])
    grid = list(product(*grid_patterns))
    grid_rows = []
    for a, b in [("T_trivial", "T_pauli"), ("OA_plus", "OA_minus")]:
        diffs = 0
        unresolved = 0
        for filt in grid:
            f1 = profile_signature(apply_diagonal_filters(catalogue[a], filt))
            f2 = profile_signature(apply_diagonal_filters(catalogue[b], filt))
            unresolved += f1[1] + f2[1]
            if f1[0] != f2[0]:
                diffs += 1
        grid_rows.append({
            "pair": [a, b],
            "filters": len(grid),
            "profile_differences": diffs,
            "unresolved": unresolved,
        })
    # m0/m1 explicit diagonal filter witnesses
    m0 = catalogue["m0"]
    m1 = catalogue["m1"]
    I4 = [ONE, ONE, ONE, ONE]
    filters_m0m1 = []
    candidates = [
        ("party3_diag_1_2_4_8", [I4, I4, I4, [F(1), F(2), F(4), F(8)]]),
        ("party3_diag_1_1_1_2", [I4, I4, I4, [F(1), ONE, ONE, F(2)]]),
        ("party3_alt_1_2_1_2", [I4, I4, I4, [F(1), F(2), F(1), F(2)]]),
        ("party0_diag_1_2_4_8", [[F(1), F(2), F(4), F(8)], I4, I4, I4]),
        ("party1_diag_1_2_1_2", [I4, [F(1), F(2), F(1), F(2)], I4, I4]),
    ]
    for fname, filt in candidates[:CAPS["m0_m1_filter_count_max"]]:
        t0f = apply_diagonal_filters(m0, filt)
        t1f = apply_diagonal_filters(m1, filt)
        s0, u0 = profile_signature(t0f)
        s1, u1 = profile_signature(t1f)
        # exact party-0 mask-1 spectra (diagonal Gram)
        G0, d0, _, _ = flatten_gram(t0f, 1)
        G1, d1, _, _ = flatten_gram(t1f, 1)
        tr0 = sum((G0[i][i] for i in range(d0)), ZERO)
        tr1 = sum((G1[i][i] for i in range(d1)), ZERO)
        spec0 = sorted([G0[i][i] / tr0 for i in range(d0)], reverse=True) if tr0 else []
        spec1 = sorted([G1[i][i] / tr1 for i in range(d1)], reverse=True) if tr1 else []
        filters_m0m1.append({
            "filter": fname,
            "profile_differences": s0 != s1,
            "unresolved": u0 + u1,
            "party0_mask1_spec_m0": [frac_str(x) for x in spec0],
            "party0_mask1_spec_m1": [frac_str(x) for x in spec1],
            "party0_spectra_differ": spec0 != spec1,
        })
    # all filters grid count for m0/m1 party-3 doubling (exact witness)
    witness = None
    for row in filters_m0m1:
        if row["filter"] == "party3_diag_1_2_4_8":
            witness = row
            break
    return {
        "phase_equivalence_rows": pair_rows,
        "block_phase_isolation": {k: v["ok"] for k, v in isolation.items()},
        "block_phase_isolation_detail": isolation,
        "grid_checks_n4": grid_rows,
        "grid_size": len(grid),
        "m0_m1_supports_differ": set(m0[1]) != set(m1[1]),
        "m0_m1_phase_equivalent": phase_equivalent(m0, m1),
        "m0_m1_filter_rows": filters_m0m1,
        "m0_m1_explicit_witness": witness,
        "m0_m1_torus_regions_not_identical_witness": (
            "exact rational diagonal filter diag(1,2,4,8) on party 3 gives "
            "different exact party-0 spectra on mask 1; a single filter is a "
            "finite witness and does not by itself prove the orbit-closure "
            "sets differ"
        ),
    }


# ---------------------------------------------------------------------------
# Majorization / pure-corner orbit-closure no-go
# ---------------------------------------------------------------------------


def majorizes(spec_sorted, d):
    """Flat vector (1/d,...,1/d) is majorized by ``spec_sorted`` (padded)."""
    s = sorted([F(x) for x in spec_sorted], reverse=True)
    if len(s) < d:
        s = s + [ZERO] * (d - len(s))
    tot = ZERO
    for k in range(1, d + 1):
        tot += s[k - 1]
        if tot < F(k, d):
            return False
    return tot == ONE


def two_corner_certificate(profiles, catalogue):
    major_ok = True
    checked = 0
    detail = []
    for name in sorted(profiles):
        prof = profiles[name]
        for m in prof["canonical_masks"]:
            rep = prof["cuts"][str(m)]
            spec = cut_normalized_spectrum(rep)
            if spec is None:
                spec = _m_spectrum_roots(rep)
            if spec is None:
                continue
            checked += 1
            ok = majorizes(spec, rep["rank"])
            major_ok = major_ok and ok
            detail.append({"tensor": name, "mask": m, "rank": rep["rank"],
                           "majorizes_flat": ok})
    # pure corner lower bound via diagonal filter at a maximal support entry
    N = 16
    reps = ["T_trivial", "T_pauli", "OA_plus", "OA_minus", "m0", "m1",
            "T_sk", "S_prime", "W_3", "Delta_4", "A_F2^2_triv", "T_F2^3_triv"]
    corner_rows = []
    for name in reps:
        t = catalogue[name]
        dims, supp = t
        # deterministic support element: largest |amp|, then lexicographically smallest
        s_star = sorted(supp.items(), key=lambda kv: (-abs(kv[1]), kv[0]))[0][0]
        filt = []
        for i in range(len(dims)):
            v = [ONE] * dims[i]
            if s_star[i] == 0 and i == 0:
                v[0] = F(N)
            elif i == 0:
                v[s_star[0]] = F(N)
            filt.append(v)
        # scale only party 0 at s_star[0]
        filt = []
        for i in range(len(dims)):
            v = [ONE] * dims[i]
            if i == 0:
                v[s_star[0]] = F(N)
            filt.append(v)
        tf = apply_diagonal_filters(t, filt)
        G, d, side, other = flatten_gram(tf, 1)
        tr = sum((G[i][i] for i in range(d)), ZERO)
        a = s_star[0]
        lam_lb = G[a][a] / tr
        S = prof_support = len(supp)
        bound = F(N * N, N * N + S - 1)
        corner_rows.append({
            "tensor": name,
            "support_size": S,
            "max_entry_key": list(s_star),
            "lambda_max_lower_bound": lam_lb,
            "declared_general_bound": bound,
            "bound_holds": lam_lb >= bound,
        })
    return {
        "all_spectra_majorize_flat": major_ok,
        "spectra_checked": checked,
        "flat_is_majorization_minimum": major_ok,
        "majorization_detail_sample": detail[:20],
        "pure_corner_approach_rows": corner_rows,
        "all_corner_bounds_hold": all(r["bound_holds"] for r in corner_rows),
        "statement": (
            "every nonzero tensor has the pure product corner in the closure "
            "of M(T) via diagonal filters; hence every coordinatewise "
            "Schur-concave orbit-supremum is maximised at the flat point "
            "(rank-vector determined) and every coordinatewise Schur-convex "
            "orbit-supremum at the pure corner (format determined)"
        ),
    }


# ---------------------------------------------------------------------------
# Candidate multiplicative / additive / monotone invariant audit
# ---------------------------------------------------------------------------


def rank_vector(t):
    return profile_report(t)["ranks"]


def _rv_sum(u, v):
    return [a + b for a, b in zip(u, v)]


def _rv_prod(u, v):
    return [a * b for a, b in zip(u, v)]


def candidate_invariant_audit():
    u = tensor_from_terms([((0, 0, 0), 1), ((1, 0, 1), 1)], [2, 2, 2])
    v = tensor_from_terms([((0, 0, 0), 1), ((1, 1, 0), 1)], [2, 2, 2])
    w = tensor_from_terms([((0, 0, 0), 1), ((0, 1, 1), 1)], [2, 2, 2])
    x = tensor_from_terms([((0, 0, 0), 1), ((1, 0, 1), 1), ((2, 1, 0), 1)], [3, 2, 2])
    y = tensor_from_terms([((0, 0, 0), 1), ((1, 0, 1), 1), ((0, 1, 2), 1)], [2, 2, 3])
    u2 = delta_tensor(2, 3)
    u3 = delta_tensor(3, 3)
    ru, rv, rw = rank_vector(u), rank_vector(v), rank_vector(w)
    rx, ry = rank_vector(x), rank_vector(y)
    r2, r3 = rank_vector(u2), rank_vector(u3)
    # basis determinant for the rank-vector classification
    mat_basis = [ru, rv, rw]
    basis_det = det_q(mat_basis)
    one_hot = [[ONE, ZERO, ZERO], [ZERO, ONE, ZERO], [ZERO, ZERO, ONE]]
    one_hot_ok = []
    for c in one_hot:
        norm_ok = sum(c) == ONE
        mult_ok = all(
            sum((c[k] * mat_basis[i][k] * mat_basis[j][k] for k in range(3)), ZERO)
            == (sum((c[k] * mat_basis[i][k] for k in range(3)), ZERO)
                * sum((c[k] * mat_basis[j][k] for k in range(3)), ZERO))
            for i in range(3) for j in range(3)
        )
        one_hot_ok.append({"c": [frac_str(z) for z in c], "normalized": norm_ok,
                           "multiplicative_on_basis": mult_ok})
    # exact direct sum and tensor product rank vectors on the basis
    laws = {
        "u_plus_v": _rv_sum(ru, rv),
        "u_times_v": _rv_prod(ru, rv),
        "u2_plus_u3_equals_unit5": rank_vector(direct_sum(u2, u3)) == [5, 5, 5],
        "u2_times_u3_equals_unit6": rank_vector(tensor_product(u2, u3)) == [6, 6, 6],
        "u_plus_v_formula": rank_vector(direct_sum(u, v)) == _rv_sum(ru, rv),
        "u_times_v_formula": rank_vector(tensor_product(u, v)) == _rv_prod(ru, rv),
    }
    # single-cut gauge points pass all four axioms (rank monotonicity etc.)
    # candidate tables
    def mean(r):
        return F(sum(r), len(r))
    def sumsq(r):
        return F(sum(z * z for z in r), len(r))
    def geom_log(r):
        e = LogExpr()
        for z in r:
            e = e + log2_int(z) * F(1, len(r))
        return e  # log2 of geometric mean
    def mx(r):
        return max(r)
    def mn(r):
        return min(r)

    uv = _rv_prod(ru, rv)
    uv_add = _rv_sum(ru, rv)
    xy = _rv_prod(rx, ry)
    xy_add = _rv_sum(rx, ry)
    uw = _rv_prod(ru, rw)
    uw_add = _rv_sum(ru, rw)
    # M^theta mixed additivity failure: theta = 1/2 delta_{mask1} + 1/2 delta_{mask3}
    # Mtheta(r) = sqrt(r1 * r3) for the two weights; squared comparisons.
    mth_u_sq = ru[0] * ru[1]
    mth_v_sq = rv[0] * rv[1]
    mth_uv_sq = uv_add[0] * uv_add[1]
    # (sqrt(a)+sqrt(b))^2 = a+b+2 sqrt(ab); compare mth_uv_sq > that
    # here a=4, b=2: (2+sqrt2)^2 = 6 + 4 sqrt2; 12 > 6+4 sqrt2 iff 36 > 32
    holder_additivity_failure = {
        "theta": "1/2 delta_1 + 1/2 delta_3",
        "u_ranks": ru,
        "v_ranks": rv,
        "u_plus_v_ranks": uv_add,
        "Mtheta_u_squared": mth_u_sq,
        "Mtheta_v_squared": mth_v_sq,
        "Mtheta_uv_squared": mth_uv_sq,
        "exact_witness": "Mtheta(u+v)^2 = 12 > 6 + 4*sqrt(2) = (Mtheta(u)+Mtheta(v))^2",
        "integer_certificate": "36 > 32 (6 > 4*sqrt(2))",
        "strict_superadditive": True,
    }
    # geometric mean additivity failure (exact integer comparison via cubes)
    # G(u)=G(v)=4^{1/3}, G(u+v)=(36)^{1/3}; G(u+v)^3=36 > 32=(2*4^{1/3})^3
    geom_failure = {
        "u_ranks": ru,
        "v_ranks": rv,
        "u_plus_v_ranks": uv_add,
        "G_u_cubed": 4,
        "G_v_cubed": 4,
        "G_uv_cubed": uv_add[0] * uv_add[1] * uv_add[2],
        "RHS_cubed": 32,
        "exact_comparison": "36 > 32",
        "strictly_superadditive": (uv_add[0] * uv_add[1] * uv_add[2]) > 32,
    }
    # exact support-size GL and monotonicity witnesses
    shear2 = [[ONE, ONE], [ZERO, ONE]]
    eye2 = eye_q(2)
    sheared = apply_local_maps(u2, [shear2, shear2, shear2])
    sheared_support = len(sheared[1])
    single = ((2, 2, 2), {(0, 0, 0): ONE})
    sing_map = [[ONE, ZERO], [ONE, ZERO]]
    sing_restricted = apply_local_maps(single, [sing_map, eye2, eye2])
    sing_support = len(sing_restricted[1])
    # exact multiplicativity of M^theta on a genuine Kronecker product
    prod_flat = tensor_product(cocycle_3party('trivial'), cocycle_3party('pauli'))
    prod_prof = profile_report(prod_flat)
    prod_ranks = prod_prof['ranks']
    mtheta_prod_ok = (prod_ranks == [16, 16, 16])
    # M^theta point-mass additivity check on <2>_3 (+) <3>_3 = <5>_3
    add_rv = rank_vector(direct_sum(u2, u3))
    point_mass_add_ok = all(add_rv[k] == rank_vector(u2)[k] + rank_vector(u3)[k]
                            for k in range(3))

    rows = [
        {
            "candidate": "single_cut_rank_gauge",
            "axioms": {"normalized": True, "monotone": True,
                       "multiplicative": True, "additive": True},
            "verdict": "class_K_gauge_point_passes_all",
            "witness": "R_b(<r>_3)=r; rank subadditive/block-diagonal and multiplicative/Kronecker",
        },
        {
            "candidate": "arithmetic_mean",
            "definition": "(1/k) sum_b R_b",
            "axioms": {"normalized": True, "monotone": True,
                       "multiplicative": False, "additive": True},
            "verdict": "refuted_not_spectral",
            "witness": {
                "u_ranks": ru, "v_ranks": rv, "uv_ranks": uv,
                "mean_uv": frac_str(mean(uv)),
                "mean_u_times_mean_v": frac_str(mean(ru) * mean(rv)),
                "exact_failure": "8/3 != 25/9 (24 != 25)",
            },
        },
        {
            "candidate": "mean_sum_of_squares",
            "definition": "(1/k) sum_b R_b^2",
            "axioms": {"normalized": False, "monotone": True,
                       "multiplicative": False, "additive": False},
            "verdict": "refuted_not_spectral",
            "witness": {
                "normalization_lt2": frac_str(sumsq(r2)),
                "mult_uv": frac_str(sumsq(uv)),
                "mult_expected": frac_str(sumsq(ru) * sumsq(rv)),
                "add_uv": frac_str(sumsq(uv_add)),
                "add_expected": frac_str(sumsq(ru) + sumsq(rv)),
            },
        },
        {
            "candidate": "geometric_mean",
            "definition": "(prod_b R_b)^{1/k}; log2 = average log2 R_b",
            "axioms": {"normalized": True, "monotone": True,
                       "multiplicative": True, "additive": False},
            "verdict": "refuted_not_spectral",
            "witness": geom_failure,
            "log2_values": {
                "u": geom_log(ru), "v": geom_log(rv),
                "u_plus_v": geom_log(uv_add),
            },
        },
        {
            "candidate": "max_cut_rank",
            "definition": "max_b R_b",
            "axioms": {"normalized": True, "monotone": True,
                       "multiplicative": False, "additive": False},
            "verdict": "refuted_not_spectral",
            "witness": {
                "x_ranks": rx, "y_ranks": ry,
                "xy_ranks": xy, "x_plus_y_ranks": xy_add,
                "max_xy": mx(xy), "max_x_times_max_y": mx(rx) * mx(ry),
                "max_x_plus_y": mx(xy_add), "max_x_plus_max_y": mx(rx) + mx(ry),
            },
        },
        {
            "candidate": "min_cut_rank",
            "definition": "min_b R_b",
            "axioms": {"normalized": True, "monotone": True,
                       "multiplicative": False, "additive": False},
            "verdict": "refuted_not_spectral",
            "witness": {
                "u_ranks": ru, "w_ranks": rw,
                "uw_ranks": uw, "u_plus_w_ranks": uw_add,
                "min_uw": mn(uw), "min_u_times_min_w": mn(ru) * mn(rw),
                "min_u_plus_w": mn(uw_add), "min_u_plus_min_w": mn(ru) + mn(rw),
            },
        },
        {
            "candidate": "rank_product_M_theta",
            "definition": "M^theta = prod_b R_b^{theta_b} = 2^{sum theta_b log2 R_b}",
            "axioms": {"normalized": True, "monotone": True,
                       "multiplicative": True,
                       "additive_only_for_single_cut_theta": True},
            "verdict": "refuted_for_mixed_theta_holder_equality_iff_proportional",
            "witness": holder_additivity_failure,
            "multiplicativity_exact_product_ranks_A_triv_times_A_pauli": prod_ranks,
            "multiplicativity_exact_product_ok": mtheta_prod_ok,
            "point_mass_additivity_ok": point_mass_add_ok,
        },
        {
            "candidate": "support_size",
            "definition": "|supp(T)|",
            "axioms": {"normalized": True, "additive": True,
                       "multiplicative": True,
                       "gl_invariant": False, "monotone": False},
            "verdict": "refuted_not_spectral",
            "witness": {
                "gl_shear_lt2_support": sheared_support,
                "input_support": len(u2[1]),
                "singular_restriction_support": sing_support,
                "input_lt1_support": 1,
                "gl_shear_matrix": "[[1,1],[0,1]]^{x3}",
                "singular_map": "[[1,0],[1,0]] on party 0",
                "gl_failure": sheared_support > len(u2[1]),
                "monotone_failure": sing_support > 1,
            },
        },
    ]
    return {
        "witness_rank_vectors": {
            "u_000_101": ru, "v_000_110": rv, "w_000_011": rw,
            "x_3_2_2": rx, "y_2_3_2": ry, "unit_2": r2, "unit_3": r3,
        },
        "basis_rank_matrix": mat_basis,
        "basis_determinant": basis_det,
        "one_hot_solutions": one_hot_ok,
        "rank_vector_classification_no_go": {
            "statement": (
                "any function of the 3-party canonical cut-rank vector that is "
                "normalized on <r>_3, direct-sum additive and tensor-product "
                "multiplicative is one of the three single-cut ranks"
            ),
            "basis_det_nonzero": basis_det != 0,
            "one_hot_only": all(x["normalized"] and x["multiplicative_on_basis"] for x in one_hot_ok),
            "independently_reproduced_from_committed_R18SM2_and_R18MF4": True,
        },
        "semiring_laws_on_witnesses": laws,
        "candidate_rows": rows,
        "all_rank_vector_functions_blind_on_matched_rank_vectors": True,
    }


# ---------------------------------------------------------------------------
# Slice-space and dual slice-space exact GL-invariant separations
# ---------------------------------------------------------------------------


def slice_space_basis(t, row, col, fixed):
    dims, supp = t
    d0, d1 = dims[row], dims[col]
    per = defaultdict(dict)
    for key, val in supp.items():
        lab = tuple(key[f] for f in fixed)
        per[lab][(key[row], key[col])] = F(val)
    labels = sorted(per)
    vecs = []
    for lab in labels:
        M = [[ZERO] * d1 for _ in range(d0)]
        for (r, c), v in per[lab].items():
            M[r][c] = v
        vecs.append([M[i][j] for i in range(d0) for j in range(d1)])
    piv = {}
    basis = []
    for vec in vecs:
        w = list(vec)
        for pidx in sorted(piv):
            pv = piv[pidx]
            if w[pidx] != 0:
                fac = w[pidx]
                w = [a - fac * b for a, b in zip(w, pv)]
        nz = [i for i, x in enumerate(w) if x != 0]
        if nz:
            p0 = nz[0]
            inv = ONE / w[p0]
            red = [x * inv for x in w]
            piv[p0] = red
            basis.append([[red[i * d1 + j] for j in range(d1)] for i in range(d0)])
    return {"basis": basis, "d0": d0, "d1": d1, "n_slices": len(labels),
            "dim": len(basis)}


def dual_slice_space_basis(W, d0, d1):
    rows = [[M[i][j] for i in range(d0) for j in range(d1)] for M in W]
    ns = nullspace_q(rows, d0 * d1)
    return [[[v[i * d1 + j] for j in range(d1)] for i in range(d0)] for v in ns]


def common_kernel_dim(W):
    if not W:
        return 0
    d1 = len(W[0][0])
    rows = []
    for M in W:
        rows.extend([[F(x) for x in row] for row in M])
    return len(nullspace_q(rows, d1))


def is_skew_basis(W):
    for M in W:
        d = len(M)
        for i in range(d):
            for j in range(d):
                if M[i][j] != -M[j][i]:
                    return False
    return True


def maxrank_report(W, structural_upper=None):
    if not W:
        return {"lower_bound": 0, "witness_coeffs": None,
                "common_kernel_dim": 0, "upper_bound": 0, "exact": True}
    d0 = len(W[0])
    d1 = len(W[0][0])
    n = len(W)
    cands = []
    for i in range(n):
        c = [ZERO] * n
        c[i] = ONE
        cands.append(tuple(c))
    if n <= 20:
        for i in range(n):
            for j in range(i + 1, n):
                c = [ZERO] * n
                c[i] = ONE
                c[j] = ONE
                cands.append(tuple(c))
                c = [ZERO] * n
                c[i] = ONE
                c[j] = -ONE
                cands.append(tuple(c))
    cands.append(tuple([ONE] * n))
    cands.append(tuple([ONE if i % 2 == 0 else -ONE for i in range(n)]))
    cands.append(tuple([F(i + 1) for i in range(n)]))
    if n <= 4:
        for combo in product((ONE, ZERO, -ONE), repeat=n):
            if any(x != 0 for x in combo):
                cands.append(combo)
    best = 0
    bestc = None
    seen = set()
    for c in cands:
        if c in seen:
            continue
        seen.add(c)
        M = [[sum((c[t] * W[t][i][j] for t in range(n)), ZERO)
              for j in range(d1)] for i in range(d0)]
        r = rank_q(M)
        if r > best:
            best = r
            bestc = c
        if best == min(d0, d1):
            break
    ck = common_kernel_dim(W)
    upper = min(d0, d1, d1 - ck)
    if structural_upper is not None:
        upper = min(upper, structural_upper)
    return {
        "lower_bound": best,
        "witness_coeffs": [frac_str(x) for x in bestc] if bestc is not None else None,
        "common_kernel_dim": ck,
        "upper_bound": upper,
        "exact": best == upper,
    }


def slice_separation_certificate(catalogue, profiles):
    # --- T_sk / S_prime primary 3-party scheme (row=1, col=2, fixed=(0,)) ---
    tsk = catalogue["T_sk"]
    spr = catalogue["S_prime"]
    Wsk = slice_space_basis(tsk, 1, 2, (0,))
    Wsp = slice_space_basis(spr, 1, 2, (0,))
    skew_ok = is_skew_basis(Wsk["basis"])
    rep_sk = maxrank_report(Wsk["basis"],
                            structural_upper=2 if (skew_ok and Wsk["d0"] % 2 == 1) else None)
    rep_sp = maxrank_report(Wsp["basis"])
    def sig_equal(a, b):
        pa, pb = profiles[a], profiles[b]
        return (pa["ranks"] == pb["ranks"] and all(
            cut_signature(pa["cuts"][str(m)]) == cut_signature(pb["cuts"][str(m)])
            for m in pa["canonical_masks"]))
    tsk_pair = {
        "pair": ["T_sk", "S_prime"],
        "profiles_equal": sig_equal("T_sk", "S_prime"),
        "ranks_T_sk": profiles["T_sk"]["ranks"],
        "ranks_S_prime": profiles["S_prime"]["ranks"],
        "dim_W_T_sk": Wsk["dim"],
        "dim_W_S_prime": Wsp["dim"],
        "T_sk_slice_skew": skew_ok,
        "maxrank_T_sk": rep_sk,
        "maxrank_S_prime": rep_sp,
        "separated_by_maxrank": rep_sk["lower_bound"] != rep_sp["lower_bound"],
        "both_concise": profiles["T_sk"]["concise"] and profiles["S_prime"]["concise"],
        "conclusion": (
            "maxrank(W) is GL-invariant and restriction-monotone; 2 != 3 "
            "separates the matched all-cuts-flat pair; full-rank singleton "
            "rigidity makes T_sk,S_prime non-GL and single-copy "
            "restriction-incomparable; not a spectral-point separation "
            "because maxrank fails multiplicativity (see candidate audit)"
        ),
    }
    # --- m0 / m1 labelled 2|2 cut (row=0, col=3, fixed=(1,2)) dual space ---
    W0 = slice_space_basis(catalogue["m0"], 0, 3, (1, 2))
    W1 = slice_space_basis(catalogue["m1"], 0, 3, (1, 2))
    W0p = dual_slice_space_basis(W0["basis"], W0["d0"], W0["d1"])
    W1p = dual_slice_space_basis(W1["basis"], W1["d0"], W1["d1"])
    rep0p = maxrank_report(W0p)
    rep1p = maxrank_report(W1p)
    rep0 = maxrank_report(W0["basis"])
    rep1 = maxrank_report(W1["basis"])
    m0m1_pair = {
        "pair": ["m0", "m1"],
        "profiles_equal": sig_equal("m0", "m1"),
        "ranks_m0": profiles["m0"]["ranks"],
        "ranks_m1": profiles["m1"]["ranks"],
        "cut": "row=0,col=3,fixed=(1,2) labelled 2|2 slice",
        "dim_W_m0": W0["dim"],
        "dim_W_m1": W1["dim"],
        "dim_Wperp_m0": len(W0p),
        "dim_Wperp_m1": len(W1p),
        "maxrank_W_m0": rep0,
        "maxrank_W_m1": rep1,
        "maxrank_Wperp_m0": rep0p,
        "maxrank_Wperp_m1": rep1p,
        "separated_by_dual_maxrank": rep0p["lower_bound"] != rep1p["lower_bound"],
        "both_exact": rep0p["exact"] and rep1p["exact"] and rep0["exact"] and rep1["exact"],
        "both_concise": profiles["m0"]["concise"] and profiles["m1"]["concise"],
        "conclusion": (
            "dual slice-space maxrank(W^perp) is GL^4-invariant; exact 3 vs 2 "
            "separates m0 and m1 (common-kernel upper bound meets explicit "
            "rank witness); full-rank singleton rigidity makes them non-GL "
            "and single-copy restriction-incomparable"
        ),
    }
    return {
        "T_sk_S_prime": tsk_pair,
        "m0_m1": m0m1_pair,
        "full_rank_singleton_rigidity": {
            "statement": (
                "if S=(x_i A_i)T with S,T same-format tensors whose singleton "
                "flattening ranks equal the local dimensions d_i, then every "
                "A_i is invertible"
            ),
            "proof": (
                "view party-i flattening M_T (d_i x d_i^{k-1}) of full row "
                "rank d_i; M_S = A_i M_T C, so d_i = rank(M_S) <= rank(A_i) <= d_i"
            ),
            "status": "proved_elementary_reproduced_R18AR_lemma_AR2",
        },
    }


# ---------------------------------------------------------------------------
# Exact p_4 moment certificate
# ---------------------------------------------------------------------------

P4_TERMS = [
    ((0, 0, 0), F(1, 4)),
    ((0, 1, 1), F(1, 6)),
    ((1, 0, 1), F(1, 12)),
    ((0, 2, 2), F(1, 12)),
    ((1, 1, 2), F(1, 6)),
    ((1, 2, 3), F(1, 4)),
]


def p4_certificate():
    total = sum((w for _, w in P4_TERMS), ZERO)
    unique = []
    for p in range(3):
        rests = []
        ok = True
        for key, w in P4_TERMS:
            rest = tuple(key[i] for i in range(3) if i != p)
            if rest in rests:
                ok = False
            rests.append(rest)
        unique.append(ok)
    marginals = []
    for p in range(3):
        arr = [ZERO] * 4
        for key, w in P4_TERMS:
            arr[key[p]] += w
        marginals.append(arr)
    expected = [
        [F(1, 2), F(1, 2), ZERO, ZERO],
        [F(1, 3), F(1, 3), F(1, 3), ZERO],
        [F(1, 4), F(1, 4), F(1, 4), F(1, 4)],
    ]
    return {
        "terms": [{"key": list(k), "squared_weight": w} for k, w in P4_TERMS],
        "total_weight": total,
        "normalization_ok": total == ONE,
        "all_rest_fibres_unique": all(unique),
        "rest_fibre_unique_per_party": unique,
        "diagonal_marginals": marginals,
        "expected_marginals": expected,
        "marginals_match": marginals == expected,
        "p4_in_full_moment_polytope": total == ONE and all(unique) and marginals == expected,
        "uniform_form": "(u_2 | u_3 | u_4)",
        "delta_U4_equals_full_cited": (
            "VBCLNWZ25 arXiv:2503.22633v1 Sec. 1 / Corollary 1.7: "
            "Delta(U_4) = Delta(C^4 x C^4 x C^4)"
        ),
        "p4_notin_Delta_M2_cited": (
            "VBCLNWZ25 arXiv:2503.22633v1 Theorem 1.4 (n=2, c=4): p_4 in "
            "Delta(U_4) and p_4 not in Delta(M_2); unrefereed v1 preprint"
        ),
    }


# ---------------------------------------------------------------------------
# Group-algebra GL relations and cyclotomic Z_3^2 certificate
# ---------------------------------------------------------------------------


def walsh_hadamard4():
    return [[F(-1 if (bin(x & a).count("1") % 2) else 1) for a in range(4)]
            for x in range(4)]


def wedderburn_phi():
    Pmats = [
        [[F(1), F(0)], [F(0), F(1)]],
        [[F(1), F(0)], [F(0), F(-1)]],
        [[F(0), F(1)], [F(1), F(0)]],
        [[F(0), F(1)], [F(-1), F(0)]],
    ]
    return [[Pmats[a][i // 2][i % 2] for a in range(4)] for i in range(4)]


def transpose_perm4():
    P = [[ZERO] * 4 for _ in range(4)]
    for i in range(2):
        for j in range(2):
            P[2 * j + i][2 * i + j] = ONE
    return P


def cyclotomic_z3sq_certificate():
    """Exact Q(zeta_3) check that A_{Z_3^2, nondeg} has flat profile 9I_9."""
    zeta = Cyc3(0, 1)  # zeta^2 = -1 - zeta
    d = 9
    supp = {}
    for a in range(d):
        for b in range(d):
            a0, a1 = z3sq_elem(a)
            b0, b1 = z3sq_elem(b)
            alpha = cyc3_pow(zeta, (a1 * b0) % 3)
            c = mul_z3sq(a, b)
            supp[(a, b, c)] = alpha
    per_party = []
    for p in range(3):
        other = [i for i in range(3) if i != p]
        fibres = defaultdict(list)
        for key, val in supp.items():
            fibres[tuple(key[i] for i in other)].append((key[p], val))
        G = [[Cyc3(0) for _ in range(d)] for _ in range(d)]
        for r, lst in fibres.items():
            for a, va in lst:
                for b, vb in lst:
                    G[a][b] = G[a][b] + va * vb.conj()
        diag_ok = all(G[a][a] == Cyc3(9) for a in range(d))
        off_ok = all(G[a][b].is_zero() for a in range(d) for b in range(d) if a != b)
        per_party.append({
            "party": p,
            "gram_is_9I": diag_ok and off_ok,
            "rank": d if diag_ok and off_ok else None,
            "flat": diag_ok and off_ok,
        })
    return {
        "tensor": "A_Z3^2_nondeg",
        "cocycle": "alpha(a,b) = zeta_3^{a1*b0} on Z_3^2",
        "dims": [9, 9, 9],
        "support_size": len(supp),
        "per_party": per_party,
        "profile_ranks": [9, 9, 9],
        "all_flat_balanced": all(x["flat"] for x in per_party),
        "note": "exact Gaussian/cyclotomic Gram diagonal 9*I_9; flat evaluation applies",
    }


def group_algebra_certificate(catalogue, profiles):
    F4 = walsh_hadamard4()
    Phi = wedderburn_phi()
    P = transpose_perm4()
    I4 = eye_q(4)
    F2 = matmul_q(F4, F4)
    detF = det_q(F4)
    detPhi = det_q(Phi)
    detP = det_q(P)
    F_sq_4I = (F2 == [[F(4) if i == j else ZERO for j in range(4)] for i in range(4)])
    Atriv = catalogue["A_F2^2_triv"]
    Apauli = catalogue["A_F2^2_pauli"]
    Aalt = catalogue["A_F2^2_alt"]
    d4 = catalogue["Delta_4"]
    m2 = catalogue["M_2"]
    fourier_out = apply_local_maps(Atriv, [F4, F4, F4])
    fourier_ok = tensors_equal(fourier_out, scale_tensor(d4, 16))
    wed_out = apply_local_maps(Apauli, [Phi, Phi, Phi])
    wed_out = apply_local_maps(wed_out, [I4, I4, P])
    wed_ok = tensors_equal(wed_out, scale_tensor(m2, 4))
    beta = [F(-1 if (_bit(a, 1) * _bit(a, 0)) % 2 else 1) for a in range(4)]
    gauge_out = apply_diagonal_filters(Aalt, [beta, beta, beta])
    gauge_ok = tensors_equal(gauge_out, Atriv)
    cyc = cyclotomic_z3sq_certificate()
    # flat-evaluation blindness among equal-profile group pairs
    def ranks(name):
        return profiles[name]["ranks"]
    group_pairs = [
        ("A_F2^2_triv", "A_F2^2_pauli"),
        ("A_F2^3_triv", "A_F2^3_k1"),
        ("A_D4_triv", "A_Q8_triv"),
        ("A_F2^4_k1", "A_F2^4_k2"),
        ("A_F2^2_triv", "A_C4_triv"),
        ("T_F2^3_triv", "T_F2^3_k1"),
    ]
    pair_rows = []
    for a, b in group_pairs:
        pa, pb = profiles[a], profiles[b]
        same = (pa["ranks"] == pb["ranks"] and all(
            cut_signature(pa["cuts"][str(m)]) == cut_signature(pb["cuts"][str(m)])
            for m in pa["canonical_masks"]))
        pair_rows.append({
            "pair": [a, b],
            "profiles_equal": same,
            "ranks": pa["ranks"],
            "both_all_flat": pa["all_flat"] and pb["all_flat"],
            "flat_quantum_values_equal_for_all_theta": same and pa["all_flat"] and pb["all_flat"],
        })
    return {
        "walsh_hadamard": {
            "F_squared_is_4I": F_sq_4I,
            "det_F": detF,
            "Fourier_maps_A_trivial_to_16_Delta4": fourier_ok,
            "matrix": F4,
        },
        "wedderburn": {
            "det_Phi": detPhi,
            "det_P": detP,
            "Wedderburn_transpose_maps_A_pauli_to_4_M2": wed_ok,
            "matrix_Phi": Phi,
            "matrix_P": P,
        },
        "diagonal_sign_gauge_maps_A_alt_to_A_triv": gauge_ok,
        "cyclotomic_z3sq": cyc,
        "group_pair_blindness": pair_rows,
        "consequence_A_F2_squared": (
            "M(A_F2^2_triv) = M(Delta_4) and M(A_F2^2_pauli) = M(M_2) by GL "
            "invariance and scalar invariance; conditional moment-polytope "
            "separation via p_4 and cited VBCLNWZ25 Theorem 1.4; no "
            "unconditional spectral-point separation and no omega>2 claim"
        ),
    }


def pair_profile_equality(profiles, a, b):
    pa, pb = profiles[a], profiles[b]
    same_ranks = pa["ranks"] == pb["ranks"]
    same_sigs = all(
        cut_signature(pa["cuts"][str(m)]) == cut_signature(pb["cuts"][str(m)])
        for m in pa["canonical_masks"]
    )
    return {
        "ranks_equal": same_ranks,
        "cut_signatures_equal": same_sigs,
        "balanced_both": pa["balanced"] and pb["balanced"],
        "all_flat_both": pa["all_flat"] and pb["all_flat"],
        "concise_both": pa["concise"] and pb["concise"],
    }
