"""Exact arithmetic tensor geometry core (Round-16 lane A4).

All arithmetic in this module is exact: integers, ``fractions.Fraction``,
finite fields represented by modular integers, and complex rationals
represented explicitly as pairs of fractions.  No floating point is used.

Primary-source reconstruction targets (sentences and theorem numbers are
those of the released LaTeX sources hashed in ``build_results``):

* OpenAI, *Arithmetic tensor geometry* (Dec 11, 2026), ``main.tex``.
* OpenAI, *Simultaneous adelic comparison and arithmetic tensor geometry*
  (Dec 14, 2026), ``main.tex``.
* OpenAI, *Adelic comparison for tensors and Hodge filtrations*
  (Dec 11, 2026), ``main.tex`` (antecedent comparison theorem).
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import product
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Deterministic check log and serialisation helpers
# ---------------------------------------------------------------------------


class CheckLog:
    """Collect named exact checks; a failed check raises immediately."""

    def __init__(self) -> None:
        self.items: List[Dict[str, object]] = []

    def check(self, name: str, condition: bool, detail: str = "") -> None:
        ok = bool(condition)
        self.items.append({"name": name, "passed": ok, "detail": detail})
        if not ok:
            raise AssertionError(f"check failed: {name}: {detail}")

    def record(self, name: str, payload: object) -> None:
        self.items.append({"name": name, "passed": True, "detail": payload})

    def count(self) -> int:
        return len(self.items)

    def failures(self) -> int:
        return sum(0 if item["passed"] else 1 for item in self.items)


def fraction_str(value: Fraction) -> str:
    """Canonical exact string for a Fraction (integers without denominator)."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


# ---------------------------------------------------------------------------
# Exact linear algebra over Q, Z, and F_p
# ---------------------------------------------------------------------------


def rank_rational(matrix: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q by Fraction Gaussian elimination."""
    if not matrix:
        return 0
    a = [[Fraction(x) for x in row] for row in matrix]
    m, n = len(a), len(a[0])
    r = 0
    for c in range(n):
        pivot = None
        for i in range(r, m):
            if a[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        inv = a[r][c]
        a[r] = [x / inv for x in a[r]]
        for i in range(m):
            if i != r and a[i][c] != 0:
                factor = a[i][c]
                a[i] = [a[i][j] - factor * a[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def rank_mod_p(matrix: Sequence[Sequence[int]], p: int) -> int:
    """Exact rank over F_p for prime p by Gaussian elimination."""
    if not matrix:
        return 0
    a = [[int(x) % p for x in row] for row in matrix]
    m, n = len(a), len(a[0])
    r = 0
    for c in range(n):
        pivot = None
        for i in range(r, m):
            if a[i][c] % p != 0:
                pivot = i
                break
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        inv = pow(a[r][c], p - 2, p)
        a[r] = [(x * inv) % p for x in a[r]]
        for i in range(m):
            if i != r and a[i][c] % p != 0:
                factor = a[i][c]
                a[i] = [(a[i][j] - factor * a[r][j]) % p for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def snf_invariant_factors(matrix: Sequence[Sequence[int]]) -> List[int]:
    """Smith normal form diagonal over Z (nonzero invariant factors).

    The returned entries are positive and satisfy ``d_i | d_{i+1}``.  The
    matrix is assumed to have integer entries.
    """
    if not matrix:
        return []
    a = [[int(x) for x in row] for row in matrix]
    m, n = len(a), len(a[0])
    factors: List[int] = []
    k = 0
    while k < m and k < n:
        pivot = None
        for i in range(k, m):
            for j in range(k, n):
                if a[i][j] != 0:
                    pivot = (i, j)
                    break
            if pivot is not None:
                break
        if pivot is None:
            break
        pi, pj = pivot
        a[k], a[pi] = a[pi], a[k]
        for i in range(m):
            a[i][k], a[i][pj] = a[i][pj], a[i][k]
        while True:
            changed = False
            # Clear column k below the pivot.
            for i in range(k + 1, m):
                if a[i][k] != 0:
                    q = a[i][k] // a[k][k]
                    if q:
                        for j in range(k, n):
                            a[i][j] -= q * a[k][j]
                    if a[i][k] != 0:
                        a[k], a[i] = a[i], a[k]
                        changed = True
            # Clear row k right of the pivot.
            for j in range(k + 1, n):
                if a[k][j] != 0:
                    q = a[k][j] // a[k][k]
                    if q:
                        for i in range(k, m):
                            a[i][j] -= q * a[i][k]
                    if a[k][j] != 0:
                        for i in range(m):
                            a[i][k], a[i][j] = a[i][j], a[i][k]
                        changed = True
            if changed:
                continue
            # Check that the pivot divides every remaining entry.
            inject = False
            for i in range(k + 1, m):
                for j in range(k + 1, n):
                    if a[i][j] != 0 and a[i][j] % a[k][k] != 0:
                        for jj in range(k, n):
                            a[k][jj] += a[i][jj]
                        inject = True
                        break
                if inject:
                    break
            if inject:
                continue
            break
        if a[k][k] < 0:
            for j in range(k, n):
                a[k][j] = -a[k][j]
        factors.append(a[k][k])
        k += 1
    return factors


def determinant_rational(matrix: Sequence[Sequence[object]]) -> Fraction:
    """Exact determinant over Q (square matrix)."""
    if not matrix:
        return Fraction(1)
    a = [[Fraction(x) for x in row] for row in matrix]
    n = len(a)
    det = Fraction(1)
    for c in range(n):
        pivot = None
        for i in range(c, n):
            if a[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            return Fraction(0)
        if pivot != c:
            a[c], a[pivot] = a[pivot], a[c]
            det = -det
        pv = a[c][c]
        det *= pv
        for i in range(c + 1, n):
            if a[i][c] != 0:
                factor = a[i][c] / pv
                for j in range(c, n):
                    a[i][j] -= factor * a[c][j]
    return det


# ---------------------------------------------------------------------------
# Valuations, absolute values, product formula
# ---------------------------------------------------------------------------


def vp_int(n: int, p: int) -> int:
    """Exponent of prime p in nonzero integer n."""
    n = abs(int(n))
    if n == 0:
        raise ValueError("vp_int requires nonzero integer")
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def prime_factors(n: int) -> List[int]:
    """Sorted prime factors of nonzero integer n."""
    n = abs(int(n))
    if n == 0:
        raise ValueError("prime_factors requires nonzero integer")
    out: List[int] = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out.append(n)
    return sorted(out)


def vp_fraction(x: Fraction, p: int) -> int:
    """Exponent of prime p in nonzero rational x."""
    if x == 0:
        raise ValueError("vp_fraction requires nonzero rational")
    return vp_int(x.numerator, p) - vp_int(x.denominator, p)


def abs_p_fraction(x: Fraction, p: int) -> Fraction:
    """Normalised p-adic absolute value |x|_p = p^{-v_p(x)}."""
    v = vp_fraction(x, p)
    if v < 0:
        return Fraction(p ** (-v), 1)
    return Fraction(1, p ** v)


def product_formula_Q(x: Fraction) -> Dict[str, object]:
    """Exact product formula for nonzero rational x: |x|_inf * prod_p |x|_p = 1."""
    if x == 0:
        raise ValueError("product_formula_Q requires nonzero rational")
    factors = sorted(set(prime_factors(x.numerator)) | set(prime_factors(x.denominator)))
    finite = Fraction(1)
    per_prime = {}
    for p in factors:
        ap = abs_p_fraction(x, p)
        per_prime[str(p)] = fraction_str(ap)
        finite *= ap
    arch = abs(x)
    total = arch * finite
    return {
        "x": fraction_str(x),
        "arch_abs": fraction_str(arch),
        "per_prime_abs": per_prime,
        "finite_product": fraction_str(finite),
        "total": fraction_str(total),
        "identity": total == 1,
    }


def sqrt_minus_one_mod_p(p: int) -> int | None:
    """Smallest r in [0,p) with r^2 = -1 mod p, or None (p odd)."""
    if p == 2:
        return 1
    for r in range(1, p):
        if (r * r + 1) % p == 0:
            return r
    return None


def hensel_root_lift(p: int, r: int, mod_exp: int) -> int:
    """Lift a simple root r of x^2+1 mod p to a root mod p^mod_exp (p odd)."""
    modulus = p
    root = r % p
    for _ in range(1, mod_exp):
        # Solve (root^2+1)/modulus + t*2*root = 0 mod p.
        residual = (root * root + 1) // modulus
        inv = pow((2 * root) % p, p - 2, p)
        t = (-residual * inv) % p
        root += t * modulus
        modulus *= p
    return root % modulus


def product_formula_Zi(a: int, b: int) -> Dict[str, object]:
    """Exact product formula for x=a+bi in Z[i], with place decomposition.

    Weights follow Theorem 1.3: n_v = [K_v:Q_p]/[K:Q].  At the unique
    complex place n_v=1 and |x|_v=(a^2+b^2)^{1/2}; at a finite place above
    p, |x|_v = p^{-v_P(x)/e_P}.  Squared products are kept in Q so the
    check stays exact.
    """
    norm = a * a + b * b
    if norm == 0:
        raise ValueError("product_formula_Zi requires nonzero Gaussian integer")
    places = []
    finite_sq_product = Fraction(1)
    for p in prime_factors(norm):
        vnorm = vp_int(norm, p)
        if p == 2:
            # Ramified: (2) = P^2, e=2, f=1, v_P(x)=v_2(N(x)).
            vP = vnorm
            e = 2
            # |x|_v = 2^{-vP/e}, squared weighted contribution with n_v=1:
            contrib_sq = Fraction(1, p ** vnorm)
            places.append(
                {
                    "p": p,
                    "kind": "ramified",
                    "weight_n": "1",
                    "e": e,
                    "v_P": vP,
                    "contribution_sq": fraction_str(contrib_sq),
                }
            )
            finite_sq_product *= contrib_sq
        elif p % 4 == 1:
            # Split: two degree-one places P, P'.  Find root r of -1 mod p.
            r = sqrt_minus_one_mod_p(p)
            assert r is not None
            root = hensel_root_lift(p, r, vnorm + 2)
            modulus = p ** (vnorm + 2)
            val = a + b * root
            if val % modulus == 0:
                vP = vnorm + 2
                raise AssertionError("Hensel lift precision unexpectedly insufficient")
            vP = vp_int(val % modulus, p)
            vPp = vnorm - vP
            if vP + vPp != vnorm:
                raise AssertionError("split valuation sum mismatch")
            # Each place has weight n_v=1/2, local |x|_P = p^{-v_P}.
            contrib_sq = Fraction(1, p ** vnorm)
            places.append(
                {
                    "p": p,
                    "kind": "split",
                    "root_mod_p": r,
                    "weight_n": "1/2 each",
                    "e": 1,
                    "v_P": [vP, vPp],
                    "contribution_sq": fraction_str(contrib_sq),
                }
            )
            finite_sq_product *= contrib_sq
        else:
            # Inert: one place, e=1, f=2, v_v(x)=v_p(N(x))/2.
            if vnorm % 2 != 0:
                raise AssertionError("inert norm valuation must be even")
            vv = vnorm // 2
            contrib_sq = Fraction(1, p ** vnorm)
            places.append(
                {
                    "p": p,
                    "kind": "inert",
                    "weight_n": "1",
                    "e": 1,
                    "f": 2,
                    "v_v": vv,
                    "contribution_sq": fraction_str(contrib_sq),
                }
            )
            finite_sq_product *= contrib_sq
    arch_sq = Fraction(norm)  # (sqrt(norm))^2, weight n_v=1
    total_sq = arch_sq * finite_sq_product
    return {
        "x": [a, b],
        "norm": norm,
        "arch_sq": fraction_str(arch_sq),
        "finite_sq_product": fraction_str(finite_sq_product),
        "total_sq": fraction_str(total_sq),
        "squared_identity": total_sq == 1,
        "places": places,
    }


# ---------------------------------------------------------------------------
# Polynomials over F_p (function-field arithmetic and additive CA)
# ---------------------------------------------------------------------------


def poly_trim(a: Sequence[int], p: int) -> Tuple[int, ...]:
    out = [x % p for x in a]
    while out and out[-1] == 0:
        out.pop()
    return tuple(out)


def poly_add(a: Sequence[int], b: Sequence[int], p: int) -> Tuple[int, ...]:
    n = max(len(a), len(b))
    return poly_trim([((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)) % p for i in range(n)], p)


def poly_mul(a: Sequence[int], b: Sequence[int], p: int) -> Tuple[int, ...]:
    if not a or not b:
        return ()
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] = (out[i + j] + ai * bj) % p
    return poly_trim(out, p)


def poly_divmod(a: Sequence[int], b: Sequence[int], p: int) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    a = list(poly_trim(a, p))
    b = list(poly_trim(b, p))
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    inv_lead = pow(b[-1], p - 2, p)
    if len(a) < len(b):
        return (), tuple(a)
    q = [0] * (len(a) - len(b) + 1)
    while len(a) >= len(b) and a:
        shift = len(a) - len(b)
        coef = (a[-1] * inv_lead) % p
        q[shift] = coef
        for j in range(len(b)):
            a[shift + j] = (a[shift + j] - coef * b[j]) % p
        while a and a[-1] == 0:
            a.pop()
    return poly_trim(q, p), poly_trim(a, p)


def poly_mod_pow(base: Sequence[int], exponent: int, modulus: Sequence[int], p: int) -> Tuple[int, ...]:
    result: Tuple[int, ...] = (1 % p,)
    b = poly_divmod(base, modulus, p)[1]
    e = exponent
    while e:
        if e & 1:
            result = poly_divmod(poly_mul(result, b, p), modulus, p)[1]
        b = poly_divmod(poly_mul(b, b, p), modulus, p)[1]
        e >>= 1
    return result


def poly_gcd(a: Sequence[int], b: Sequence[int], p: int) -> Tuple[int, ...]:
    a = poly_trim(a, p)
    b = poly_trim(b, p)
    while b:
        a, b = b, poly_divmod(a, b, p)[1]
    if a:
        inv = pow(a[-1], p - 2, p)
        a = tuple((x * inv) % p for x in a)
    return a


def poly_is_irreducible(f: Sequence[int], p: int) -> bool:
    f = poly_trim(f, p)
    if len(f) <= 1:
        return False
    if f[-1] != 1:
        inv = pow(f[-1], p - 2, p)
        f = tuple((x * inv) % p for x in f)
    # Brute-force check against all monic polynomials of degree 1..deg/2.
    deg = len(f) - 1
    for d in range(1, deg // 2 + 1):
        for coeffs in product(range(p), repeat=d):
            g = tuple(coeffs) + (1,)
            if not poly_divmod(f, g, p)[1]:
                return False
    return True


def poly_factor_monic(f: Sequence[int], p: int) -> Dict[Tuple[int, ...], int]:
    """Factor a nonzero polynomial over F_p into monic irreducibles."""
    f = poly_trim(f, p)
    if not f:
        raise ValueError("poly_factor_monic requires nonzero polynomial")
    inv_lead = pow(f[-1], p - 2, p)
    f = tuple((x * inv_lead) % p for x in f)
    out: Dict[Tuple[int, ...], int] = {}
    deg = len(f) - 1
    for d in range(1, deg + 1):
        for coeffs in product(range(p), repeat=d):
            g = tuple(coeffs) + (1,)
            if not poly_is_irreducible(g, p):
                continue
            while True:
                q, r = poly_divmod(f, g, p)
                if r:
                    break
                out[g] = out.get(g, 0) + 1
                f = q
        if len(f) - 1 < d + 1 and f:
            # Remaining factor (if any) is irreducible of higher degree; loop catches it.
            pass
    if len(f) > 1 or (len(f) == 1 and f[0] != 1):
        # Remaining nonconstant factor must be irreducible; global scan will find it.
        # Fallback: store as is if monic irreducible check passes.
        if poly_is_irreducible(f, p):
            out[f] = out.get(f, 0) + 1
        else:
            raise AssertionError("factorization fallback failed")
    return out


def function_field_product_formula(f: Sequence[int], g: Sequence[int], p: int) -> Dict[str, object]:
    """Exact product formula in F_p(z) for the rational function f/g.

    Finite places are monic irreducible polynomials P with weight deg P;
    the place at infinity has weight 1 and valuation deg g - deg f.
    """
    f = poly_trim(f, p)
    g = poly_trim(g, p)
    if not f or not g:
        raise ValueError("function_field_product_formula requires nonzero f,g")
    ff = poly_factor_monic(f, p)
    gf = poly_factor_monic(g, p)
    keys = sorted(set(ff) | set(gf))
    total = 0
    place_data = []
    for P in keys:
        v = ff.get(P, 0) - gf.get(P, 0)
        if v:
            deg = len(P) - 1
            total += deg * v
            place_data.append({"factor": list(P), "degree": deg, "valuation": v})
    ord_inf = (len(g) - 1) - (len(f) - 1)
    total += ord_inf
    return {
        "f": list(f),
        "g": list(g),
        "p": p,
        "finite_places": place_data,
        "ord_infinity": ord_inf,
        "weighted_sum": total,
        "identity": total == 0,
    }


# ---------------------------------------------------------------------------
# Planar mean width / shared-label geometry
# ---------------------------------------------------------------------------


def convex_hull_rational(points: Sequence[Tuple[Fraction, Fraction]]) -> List[Tuple[Fraction, Fraction]]:
    """Convex hull (CCW) of rational planar points, monotone chain."""
    pts = sorted(set(points))
    if len(pts) <= 1:
        return list(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for pt in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], pt) <= 0:
            lower.pop()
        lower.append(pt)
    upper = []
    for pt in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], pt) <= 0:
            upper.pop()
        upper.append(pt)
    return lower[:-1] + upper[:-1]


def exact_sqrt_fraction(value: Fraction) -> Fraction | None:
    """Return exact rational sqrt when it exists, else None."""
    if value < 0:
        return None
    num, den = value.numerator, value.denominator
    sn = int(round(num ** 0.5)) if num else 0
    # integer isqrt without float
    import math

    sn = math.isqrt(num)
    sd = math.isqrt(den)
    if sn * sn == num and sd * sd == den:
        return Fraction(sn, sd)
    return None


def distance_fraction(p: Tuple[Fraction, Fraction], q: Tuple[Fraction, Fraction]) -> Fraction:
    sq = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    root = exact_sqrt_fraction(sq)
    if root is None:
        raise ValueError("edge length is irrational; exact rational perimeter unavailable")
    return root


def half_perimeter_exact(points: Sequence[Tuple[Fraction, Fraction]]) -> Fraction:
    """Half the perimeter of the convex hull (segment counted twice)."""
    hull = convex_hull_rational(points)
    if len(hull) == 0:
        return Fraction(0)
    if len(hull) == 1:
        return Fraction(0)
    if len(hull) == 2:
        return distance_fraction(hull[0], hull[1])
    perimeter = sum(
        distance_fraction(hull[i], hull[(i + 1) % len(hull)]) for i in range(len(hull))
    )
    return perimeter / 2


def delta_from_three_distances(d12: Fraction, d23: Fraction, d31: Fraction) -> Fraction:
    """Half perimeter for a (possibly collinear) triangle given exact distances."""
    return (d12 + d23 + d31) / 2


# ---------------------------------------------------------------------------
# Coppersmith-Winograd cut-rank example (Arithmetic paper 1.1 and interlude)
# ---------------------------------------------------------------------------


def diagonal_shared_label_tensor(d: int) -> List[List[List[int]]]:
    """Y = D_{x,w,y}(d) = sum_{j=0}^{d-1} e_j tensor e_j tensor e_j."""
    t = [[[0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for j in range(d):
        t[j][j][j] = 1
    return t


def coppersmith_winograd_tensor(d: int) -> List[List[List[int]]]:
    """U = sum_{k=1}^{d-1} (e_0 e_k e_k + e_k e_0 e_k + e_k e_k e_0)."""
    t = [[[0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for k in range(1, d):
        t[0][k][k] += 1
        t[k][0][k] += 1
        t[k][k][0] += 1
    return t


def flatten_three_party(tensor: List[List[List[int]]], cut: str) -> List[List[int]]:
    """Flatten a d x d x d tensor across one of the three parties."""
    d = len(tensor)
    if cut == "A":
        # rows index 0, cols index (1,2)
        return [[tensor[i][j][k] for j in range(d) for k in range(d)] for i in range(d)]
    if cut == "B":
        return [[tensor[i][j][k] for i in range(d) for k in range(d)] for j in range(d)]
    if cut == "C":
        return [[tensor[i][j][k] for i in range(d) for j in range(d)] for k in range(d)]
    raise ValueError(f"unknown cut {cut}")


def coppersmith_winograd_results(log: CheckLog, d_max: int = 8) -> Dict[str, object]:
    """Exact checks for the cut-rank example and the wire-sum upper bound.

    Tensor/rank rows are computed for 2 <= d <= d_max; the exact gap
    threshold d^3 > 27(d-1)^2 is checked over 2 <= d <= 64.
    """
    rows = []
    thresholds = []
    for d in range(2, d_max + 1):
        y = diagonal_shared_label_tensor(d)
        u = coppersmith_winograd_tensor(d)
        y_ranks = {cut: rank_rational(flatten_three_party(y, cut)) for cut in "ABC"}
        u_ranks = {cut: rank_rational(flatten_three_party(u, cut)) for cut in "ABC"}
        # Wire decomposition of U into three wires of dimension d-1.
        w1 = [[[0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
        w2 = [[[0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
        w3 = [[[0 for _ in range(d)] for _ in range(d)] for _ in range(d)]
        for k in range(1, d):
            w1[0][k][k] = 1
            w2[k][0][k] = 1
            w3[k][k][0] = 1
        sum_wires = [
            [[w1[i][j][k] + w2[i][j][k] + w3[i][j][k] for k in range(d)] for j in range(d)]
            for i in range(d)
        ]
        log.check(
            f"cw_ranks_d{d}",
            all(v == d for v in y_ranks.values()) and all(v == d for v in u_ranks.values()),
            f"Y={y_ranks} U={u_ranks}",
        )
        log.check(
            f"cw_wire_decomposition_d{d}",
            u == sum_wires,
            "U equals sum of three fixed-vector wires of dimension d-1",
        )
        # Exact comparison w(Y) > log2(d-1) + (3/2) log2 3 is d^3 > 27 (d-1)^2.
        gap_positive = d ** 3 > 27 * (d - 1) ** 2
        thresholds.append({"d": d, "d^3": d ** 3, "27(d-1)^2": 27 * (d - 1) ** 2, "gap_positive": gap_positive})
        rows.append(
            {
                "d": d,
                "Y_cut_ranks": y_ranks,
                "U_cut_ranks": u_ranks,
                "U_sum_of_three_wires_dim": d - 1,
                "w(Y)_symbolic": f"({fraction_str(Fraction(3, 2))})*log2({d})",
                "U_bound_symbolic": f"log2({d - 1})+(3/2)*log2(3)",
                "gap_positive_exact": gap_positive,
            }
        )
    smallest = next(
        (d for d in range(2, 65) if d ** 3 > 27 * (d - 1) ** 2), None
    )
    log.check(
        "cw_gap_threshold",
        smallest == 25,
        f"smallest d in 2..64 with d^3>27(d-1)^2 is {smallest} (wire upper-bound certificate inequality)",
    )
    # Verify for all d in 2..64 that gap positivity matches the integer test.
    all_match = True
    for d in range(2, 65):
        if (d ** 3 > 27 * (d - 1) ** 2) != (d >= 25):
            all_match = False
    log.check("cw_gap_threshold_to_64", all_match,
              "integer test matches d>=25 through 64; this is the upper-bound-certificate inequality threshold, "
              "not the actual tensor-price separation threshold (open below 25, including d=3)")
    return {
        "rows": rows,
        "smallest_gap_positive_d": smallest,
        "upper_bound_certificate_inequality_first_d": smallest,
        "comparison_meaning": "exact comparison w(Y)=(3/2)log2 d against the wire-sum upper bound log2(d-1)+(3/2)log2 3",
        "separation_certificate": "wire_sum_upper_bound (source ordinary-sum bound); inequality d^3>27(d-1)^2",
        "certified_d_range": "d>=25",
        "actual_price_threshold_status": "open",
        "qualification": "does not prove P(U) equals the wire upper bound; actual tensor-price separation for 2<=d<=24 (including d=3) is open",
        "asymptotic_gap": "w(Y) - [log2(d-1)+(3/2)log2 3] = (1/2)log2 d + O(1) -> infinity",
    }


# ---------------------------------------------------------------------------
# Exact group-averaging / projection identity (Theorem 8.3 construction)
# ---------------------------------------------------------------------------


def _permutations(n: int) -> List[Tuple[int, ...]]:
    if n == 0:
        return [()]
    out = []
    for perm in _permutations(n - 1):
        for i in range(n):
            out.append(perm[:i] + (n - 1,) + perm[i:])
    return out


def group_average_projection_check(log: CheckLog, d: int = 2) -> Dict[str, object]:
    """Verify exact averaging over alphabet permutations and sign matrices.

    For Y = D_{3}(d) on three points, the proof of Theorem 8.3 averages X
    over S_d on each support and independent diagonal sign matrices on the
    first |P|-1 legs, with the last leg multiplied by their product.  The
    average equals the orthogonal projection onto the line spanned by Y.
    We check the d=2 case exactly over Q.
    """
    import itertools

    # Deterministic integer test tensor X on a d x d x d format.
    x = [[[(i * 7 + j * 3 + k * 5 + 11) % 13 - 6 for k in range(d)] for j in range(d)] for i in range(d)]
    perms = _permutations(d)
    sign_vectors = [tuple(1 if bit == 0 else -1 for bit in bits) for bits in product([0, 1], repeat=d)]
    # Check no duplicate action on all three legs? We sum over all group elements.
    acc = [[[Fraction(0) for _ in range(d)] for _ in range(d)] for _ in range(d)]
    count = 0
    for perm in perms:
        # pi maps old index a to new index perm[a].
        inv_perm = [0] * d
        for old, new in enumerate(perm):
            inv_perm[new] = old
        for s1 in sign_vectors:
            for s2 in sign_vectors:
                s3 = tuple(s1[i] * s2[i] for i in range(d))
                for i1 in range(d):
                    j1 = inv_perm[i1]
                    for i2 in range(d):
                        j2 = inv_perm[i2]
                        for i3 in range(d):
                            j3 = inv_perm[i3]
                            val = s1[j1] * s2[j2] * s3[j3] * x[j1][j2][j3]
                            acc[i1][i2][i3] += val
                count += 1
    avg = [[[acc[i][j][k] / count for k in range(d)] for j in range(d)] for i in range(d)]
    diag_sum = sum(x[j][j][j] for j in range(d))
    coeff = Fraction(diag_sum, d)  # <X,Y>/<Y,Y>, <Y,Y>=d
    expected = [[[coeff if i == j == k else Fraction(0) for k in range(d)] for j in range(d)] for i in range(d)]
    ok = avg == expected
    log.check(
        "group_average_projection_d2",
        ok,
        f"group elements={count}, projection coefficient={fraction_str(coeff)}",
    )
    return {
        "d": d,
        "group_size_per_support": len(perms) * len(sign_vectors) ** 2,
        "group_elements_total": count,
        "diagonal_sum": diag_sum,
        "projection_coefficient": fraction_str(coeff),
        "identity": ok,
    }


# ---------------------------------------------------------------------------
# Modular / denominator example (Theorem 6.1) and divisibility bound
# ---------------------------------------------------------------------------


def identity_rank_one_example_check(log: CheckLog, m_max: int = 4) -> Dict[str, object]:
    """Verify the J=2^m, L=D^{m^2}, A_{ij}=L^{i-j} example in Theorem 6.1."""
    rows = []
    for m in range(1, m_max + 1):
        J = 2 ** m
        D = 2
        L = D ** (m * m)
        # A_{ij} = L^{i-j}; keep exact Fractions.
        A = [
            [
                Fraction(L ** (i - j), 1) if i >= j else Fraction(1, L ** (j - i))
                for j in range(J)
            ]
            for i in range(J)
        ]
        # Rank one: A = u v^T with u_i=L^i, v_j=L^{-j}.
        rank = rank_rational(A)
        diag_ok = all(A[i][i] == 1 for i in range(J))
        below_ok = all(A[i][j].denominator == 1 and A[i][j].numerator % L == 0 for i in range(J) for j in range(i))
        above_ok = all(0 < abs(A[i][j]) <= Fraction(1, L) for i in range(J) for j in range(i + 1, J))
        # Common denominator exponent for N = A - I.
        den_exponents = []
        for i in range(J):
            for j in range(J):
                if i != j:
                    val = A[i][j] - (1 if i == j else 0)
                    if val != 0:
                        den_exponents.append(vp_int(val.denominator, D))
        h_m = max(den_exponents) if den_exponents else 0
        h_formula = m * m * (J - 1)
        log.check(
            f"theorem61_example_m{m}",
            rank == 1 and diag_ok and below_ok and above_ok and h_m == h_formula,
            f"J={J} rank={rank} h_m={h_m} formula={h_formula}",
        )
        # w_m = log2 J = m on a unit wire; Delta=1.  The denominator term
        # log2(2+h_m) dominates w_m when 2+h_m >= 2^m (exact integer check).
        dominates = (2 + h_m) >= (1 << m)
        log.check(f"theorem61_denominator_dominates_m{m}", dominates, f"2+h_m={2+h_m} vs 2^m={1<<m}")
        rows.append(
            {
                "m": m,
                "J": J,
                "L": L,
                "rank_A": rank,
                "diagonal_equals_identity": diag_ok,
                "below_diagonal_divisible_by_L": below_ok,
                "above_diagonal_abs_at_most_1_over_L": above_ok,
                "h_m": h_m,
                "h_m_formula": h_formula,
                "log2_2_plus_h_m_at_least_w_m": dominates,
            }
        )
    return {"rows": rows}


def divisibility_bound_example_check(log: CheckLog) -> Dict[str, object]:
    """Exact check of the multilinearity divisibility bound in Theorem 2.1.

    The proof shows: if B = Z_0 + G_0 on an s x s block, Z_0 has entries
    in 2^{-b}Z and rank R, G_0 has entries in 2^q Z, and R <= s, then every
    nonzero s x s minor D of B satisfies |D| >= 2^{q(s-R)-bR}.
    """
    b, q = 1, 2
    # Dense representation of B = Z_0 + G_0 with Z_0 rank 1, s=2, R=1.
    Z = [[Fraction(1, 2), Fraction(1, 2)], [Fraction(1, 2), Fraction(1, 2)]]
    G = [[0, 0], [0, 4]]
    B = [[Z[i][j] + G[i][j] for j in range(2)] for i in range(2)]
    R = rank_rational(Z)
    s = 2
    detB = determinant_rational(B)
    bound = Fraction(2 ** (q * (s - R) - b * R), 1)
    log.check(
        "divisibility_bound_example",
        R == 1 and detB == 2 and abs(detB) >= bound,
        f"B={[[fraction_str(x) for x in row] for row in B]} det={fraction_str(detB)} bound={fraction_str(bound)}",
    )
    # R=0 special case: B = G in 2^q Z, every s-minor divisible by 2^{q s}.
    M = [[3, 1], [2, 5]]
    G2 = [[(2 ** q) * x for x in row] for row in M]
    detG2 = determinant_rational(G2)
    log.check(
        "divisibility_bound_R0",
        detG2 == Fraction((2 ** q) ** s * (3 * 5 - 1 * 2), 1) and abs(detG2) >= Fraction(2 ** (q * s), 1),
        f"det(2^q M)={fraction_str(detG2)} lower={2 ** (q * s)}",
    )
    return {
        "b": b,
        "q": q,
        "R": R,
        "s": s,
        "det_B": fraction_str(detB),
        "lower_bound": fraction_str(bound),
        "R0_det": fraction_str(detG2),
    }


# ---------------------------------------------------------------------------
# Smith normal form and the exact matrix case of the adelic comparison
# ---------------------------------------------------------------------------


def matrix_rank_from_snf(diag: Sequence[int], p: int) -> int:
    """Rank modulo p from Smith factors: count factors not divisible by p."""
    return sum(1 for d in diag if d % p != 0)


def adelic_matrix_inequality(T: Sequence[Sequence[int]], lam: int) -> Dict[str, object]:
    """Exact verification of the opening matrix inequality for integer lam > 0.

    sum_p log(q / sum_j |d_j|_p^lam) <= lam * log ||T||_F
    is checked after exponentiating: prod_p (q / S_p)^2 <= (||T||_F^2)^lam,
    where S_p = sum_j p^{-lam v_p(d_j)} and ||T||_F^2 is an integer.
    """
    if lam <= 0:
        raise ValueError("lam must be a positive integer")
    diag = snf_invariant_factors(T)
    q = len(diag)
    if q == 0:
        raise ValueError("adelic_matrix_inequality requires a nonzero matrix")
    primes = sorted({p for d in diag for p in prime_factors(d)})
    ratios: Dict[str, str] = {}
    prod = Fraction(1)
    for p in primes:
        S = Fraction(0)
        for d in diag:
            S += Fraction(1, p ** (lam * vp_int(d, p)))
        ratio = Fraction(q, 1) / S
        ratios[str(p)] = fraction_str(ratio)
        prod *= ratio
    S2 = sum(int(x) * int(x) for row in T for x in row)
    lhs_sq = prod * prod
    rhs_pow = Fraction(S2 ** lam, 1)
    ok = lhs_sq <= rhs_pow
    nonnegative_losses = all(Fraction(v) >= 1 for v in ratios.values())
    return {
        "snf": diag,
        "rank_q": q,
        "lam": lam,
        "prime_ratios_q_over_S": ratios,
        "prod_ratio_squared": fraction_str(lhs_sq),
        "frobenius_squared_to_lam": fraction_str(rhs_pow),
        "inequality": ok,
        "all_losses_nonnegative": nonnegative_losses,
    }


def smith_adelic_matrix_checks(log: CheckLog) -> Dict[str, object]:
    """Verify the matrix case of Theorem 1.3 / Arithmetic 1.1(3) exactly."""
    matrices = {
        "I2": [[1, 0], [0, 1]],
        "diag_1_2": [[1, 0], [0, 2]],
        "diag_2_4": [[2, 0], [0, 4]],
        "rank1_1_2": [[1, 2], [2, 4]],
        "snf_2_4": [[2, 4], [6, 8]],
        "det2_0_1": [[1, 1, 0], [1, 0, 1], [0, 1, 1]],
        "det8_3_1": [[3, 1], [1, 3]],
        "scalar_6": [[6]],
        "rank1_scaled": [[2, 4], [4, 8]],
        "all_four": [[2, 0, 0], [0, 3, 0], [0, 0, 12]],
    }
    rows = []
    for name, T in matrices.items():
        diag = snf_invariant_factors(T)
        # Check divisibility d_i | d_{i+1} and rank from SNF matches rank_Q.
        div_ok = all(diag[i + 1] % diag[i] == 0 for i in range(len(diag) - 1))
        rank_ok = len(diag) == rank_rational(T)
        mod_ok = all(
            rank_mod_p(T, p) == matrix_rank_from_snf(diag, p) for p in (2, 3, 5, 7)
        )
        log.check(
            f"snf_structure_{name}",
            div_ok and rank_ok and mod_ok,
            f"snf={diag} rankQ={rank_rational(T)}",
        )
        lam_rows = []
        for lam in (1, 2, 3, 4):
            res = adelic_matrix_inequality(T, lam)
            log.check(
                f"adelic_matrix_{name}_lam{lam}",
                res["inequality"] and res["all_losses_nonnegative"],
                f"prod^2={res['prod_ratio_squared']} rhs={res['frobenius_squared_to_lam']}",
            )
            lam_rows.append(
                {
                    "lam": lam,
                    "prime_ratios": res["prime_ratios_q_over_S"],
                    "prod_ratio_squared": res["prod_ratio_squared"],
                    "rhs": res["frobenius_squared_to_lam"],
                    "inequality": res["inequality"],
                }
            )
        rows.append({"name": name, "matrix": T, "snf": diag, "lam_checks": lam_rows})
    # diag(1,p^m): losses increase with m, rank mod p stays 1.
    growth = []
    p = 3
    for m in range(1, 6):
        T = [[1, 0], [0, p ** m]]
        diag = snf_invariant_factors(T)
        lam = 1
        S_p = Fraction(1, 1) + Fraction(1, p ** (lam * m))
        ratio = Fraction(2, 1) / S_p  # q/S_p = 2/(1+p^{-m lam})
        growth.append(
            {
                "m": m,
                "snf": diag,
                "rank_mod_p": rank_mod_p(T, p),
                "ratio_q_over_S_p": fraction_str(ratio),
            }
        )
        log.check(
            f"diag1p_example_m{m}",
            diag == [1, p ** m] and rank_mod_p(T, p) == 1 and ratio >= 1,
            f"ratio={fraction_str(ratio)}",
        )
    log.check(
        "diag1p_loss_increasing",
        all(Fraction(growth[i]["ratio_q_over_S_p"]) < Fraction(growth[i + 1]["ratio_q_over_S_p"]) for i in range(len(growth) - 1)),
        "q/S_p strictly increases with m; rank mod p stays 1",
    )
    # Scalar equality case of the product formula.
    scalar_rows = []
    for c in (6, 10, 12):
        T = [[c]]
        for lam in (1, 2):
            res = adelic_matrix_inequality(T, lam)
            log.check(
                f"scalar_product_formula_{c}_lam{lam}",
                res["inequality"] and res["prod_ratio_squared"] == res["frobenius_squared_to_lam"],
                f"equality prod^2={res['prod_ratio_squared']} rhs={res['frobenius_squared_to_lam']}",
            )
            scalar_rows.append(
                {
                    "c": c,
                    "lam": lam,
                    "prod_ratio_squared": res["prod_ratio_squared"],
                    "rhs": res["frobenius_squared_to_lam"],
                    "equality": True,
                }
            )
    return {"rows": rows, "diag_1_pm_growth": growth, "scalar_equalities": scalar_rows}


# ---------------------------------------------------------------------------
# Place-dependent tensor rank: multiplication in quadratic algebras
# ---------------------------------------------------------------------------


def quadratic_mult_tensor(d: int) -> List[List[List[int]]]:
    """Structure tensor of k[r]/(r^2-d) in basis (1, r).

    (a + b r)(c + e r) = (ac + d b e) + (a e + b c) r.
    Tensor indices are (input1, input2, output).
    """
    t = [[[0 for _ in range(2)] for _ in range(2)] for _ in range(2)]
    t[0][0][0] = 1
    t[1][1][0] = d
    t[0][1][1] = 1
    t[1][0][1] = 1
    return t


def quadratic_karatsuba_terms(d: int) -> List[Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]]:
    """Explicit rank-3 decomposition over any ring: m1=ac, m2=be, m3=(a+b)(c+e)."""
    return [
        ((1, 0), (1, 0), (1, -1)),  # m1 contributes (real +1, imag -1)
        ((0, 1), (0, 1), (d, -1)),  # m2 contributes (real +d, imag -1)
        ((1, 1), (1, 1), (0, 1)),   # m3 contributes (real 0, imag +1)
    ]


def reconstruct_rank_terms(terms):
    """Reconstruct a 2x2x2 tensor from rank-1 terms over Q."""
    out = [[[Fraction(0) for _ in range(2)] for _ in range(2)] for _ in range(2)]
    for u, v, w in terms:
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    out[i][j][k] += Fraction(u[i] * v[j] * w[k])
    return out


def tensor_equal(a, b) -> bool:
    if len(a) != len(b):
        return False
    return all(
        all(
            all(a[i][j][k] == b[i][j][k] for k in range(len(a[0][0])))
            for j in range(len(a[0]))
        )
        for i in range(len(a))
    )


def tensor_mod_p(t, p: int):
    return [[[int(t[i][j][k]) % p for k in range(2)] for j in range(2)] for i in range(2)]


def rank1_tensors_2x2x2_mod_p(p: int) -> frozenset:
    """All distinct nonzero rank-1 arrays of format 2x2x2 over F_p."""
    return _rank1_tensors_2x2x2_mod_p_cached(p)


@lru_cache(maxsize=None)
def _rank1_tensors_2x2x2_mod_p_cached(p: int) -> frozenset:
    vecs = [(a, b) for a in range(p) for b in range(p) if (a, b) != (0, 0)]
    out = set()
    for u in vecs:
        for v in vecs:
            for w in vecs:
                arr = tuple(
                    (u[i] * v[j] * w[k]) % p
                    for i in range(2)
                    for j in range(2)
                    for k in range(2)
                )
                out.add(arr)
    return frozenset(out)


def tensor_to_tuple_mod_p(t, p: int) -> Tuple[int, ...]:
    return tuple(int(t[i][j][k]) % p for i in range(2) for j in range(2) for k in range(2))


def rank_at_most_two_mod_p(t, p: int, rank1_set: set | None = None) -> bool:
    """Exact membership test for rank <= 2 over F_p (2x2x2 format)."""
    if rank1_set is None:
        rank1_set = rank1_tensors_2x2x2_mod_p(p)
    arr = tensor_to_tuple_mod_p(t, p)
    for a in rank1_set:
        b = tuple((arr[i] - a[i]) % p for i in range(8))
        if b in rank1_set:
            return True
    return False


def quadratic_rank2_witness_mod_p(d: int, p: int, s: int):
    """Rank-2 decomposition of k[r]/(r^2-d) when s^2=d mod p, p odd, s!=0.

    Uses idempotents (1 +/- r/s)/2; returns terms (u, v, w) over F_p.
    """
    inv2 = pow(2, p - 2, p)
    inv2s = pow((2 * s) % p, p - 2, p)
    u1 = (1, s)
    v1 = (1, s)
    w1 = (inv2, inv2s)
    u2 = (1, (-s) % p)
    v2 = (1, (-s) % p)
    w2 = (inv2, (-inv2s) % p)
    return [(u1, v1, w1), (u2, v2, w2)]


def verify_rank2_witness_mod_p(t, p: int, terms) -> bool:
    arr = [[[0 for _ in range(2)] for _ in range(2)] for _ in range(2)]
    for u, v, w in terms:
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    arr[i][j][k] = (arr[i][j][k] + u[i] * v[j] * w[k]) % p
    return tensor_equal(arr, tensor_mod_p(t, p))


def complex_rational_mul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def complex_rational_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def complex_rank2_witness_d_minus_one():
    """Explicit rank-2 decomposition of multiplication in Q(i) over Q(i).

    phi_+(a,b)=a+i b, phi_-(a,b)=a-i b; idempotents e_+=(1 - i r)/2,
    e_-=(1 + i r)/2.  Each coefficient is a complex rational (re, im).
    """
    zero = (Fraction(0), Fraction(0))
    one = (Fraction(1), Fraction(0))
    i = (Fraction(0), Fraction(1))
    half = (Fraction(1, 2), Fraction(0))
    minus_i_half = (Fraction(0), Fraction(-1, 2))
    i_half = (Fraction(0), Fraction(1, 2))
    # u_+ = (1, i), v_+ = (1, i), w_+ = (1/2, -i/2)
    u_plus = [one, i]
    v_plus = [one, i]
    w_plus = [half, minus_i_half]
    # u_- = (1, -i), v_- = (1, -i), w_- = (1/2, i/2)
    u_minus = [one, (Fraction(0), Fraction(-1))]
    v_minus = [one, (Fraction(0), Fraction(-1))]
    w_minus = [half, i_half]
    return [(u_plus, v_plus, w_plus), (u_minus, v_minus, w_minus)]


def verify_complex_rank2_witness(log: CheckLog) -> bool:
    t = quadratic_mult_tensor(-1)
    terms = complex_rank2_witness_d_minus_one()
    out = [[[(Fraction(0), Fraction(0)) for _ in range(2)] for _ in range(2)] for _ in range(2)]
    for u, v, w in terms:
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    prod = complex_rational_mul(complex_rational_mul(u[i], v[j]), w[k])
                    out[i][j][k] = complex_rational_add(out[i][j][k], prod)
    expected = [[[(Fraction(t[i][j][k]), Fraction(0)) for k in range(2)] for j in range(2)] for i in range(2)]
    ok = out == expected
    log.check("complex_rank2_witness_Q_i", ok, "explicit rank-2 decomposition of Q(i) multiplication over Q(i)")
    return ok


def place_dependent_rank_results(log: CheckLog, d_values: Sequence[int] = (-1, 2, 3), primes: Sequence[int] = (2, 3, 5, 7, 11)) -> Dict[str, object]:
    """Exact place-dependent tensor-rank gaps for quadratic multiplication tensors.

    Flattening ranks are 2 for every d and p.  Over F_p (p odd, d nonzero
    mod p) the algebra splits iff d is a nonzero square, giving exact rank 2;
    otherwise it is a field (or, for p|d or p=2, a local/double-root case)
    and exhaustive search confirms rank > 2, while Karatsuba gives rank 3.
    """
    rows = []
    for d in d_values:
        t = quadratic_mult_tensor(d)
        flatten_ranks = {
            "Q": [rank_rational(flatten_three_party(t, cut)) for cut in "ABC"],
            **{f"F{p}": [rank_mod_p(flatten_three_party(t, cut), p) for cut in "ABC"] for p in primes},
        }
        # Karatsuba 3-term decomposition over Z.
        karatsuba = reconstruct_rank_terms(quadratic_karatsuba_terms(d))
        karatsuba_ok = tensor_equal(karatsuba, t)
        log.check(f"quadratic_karatsuba_d{d}", karatsuba_ok, "explicit rank-3 decomposition over Z")
        per_prime = []
        for p in primes:
            rank1 = rank1_tensors_2x2x2_mod_p(p)
            expected_rank1_count = (p - 1) * (p + 1) ** 3
            log.check(
                f"rank1_count_d{d}_p{p}",
                len(rank1) == expected_rank1_count,
                f"|R1|={len(rank1)} expected={expected_rank1_count}",
            )
            at_most_two = rank_at_most_two_mod_p(t, p, rank1)
            # Predict split case: p odd, d != 0 mod p, d a nonzero square.
            square_root = None
            if p != 2 and d % p != 0:
                for r in range(1, p):
                    if (r * r - d) % p == 0:
                        square_root = r
                        break
            expected_split = square_root is not None
            witness_ok = None
            if expected_split:
                terms = quadratic_rank2_witness_mod_p(d, p, square_root)
                witness_ok = verify_rank2_witness_mod_p(t, p, terms)
                log.check(
                    f"quadratic_rank2_witness_d{d}_p{p}",
                    witness_ok and at_most_two,
                    f"root={square_root} rank<=2={at_most_two}",
                )
            else:
                log.check(
                    f"quadratic_no_rank2_d{d}_p{p}",
                    not at_most_two,
                    f"exhaustive |R1|={len(rank1)}; no sum of two rank-1 tensors",
                )
            exact_rank = 2 if at_most_two else 3
            # For p=5, d=-1 at_most_two should be True; for p=5,d=2 False, etc.
            log.check(
                f"quadratic_rank_exact_d{d}_p{p}",
                exact_rank == (2 if expected_split else 3),
                f"rank={exact_rank} split={expected_split}",
            )
            per_prime.append(
                {
                    "p": p,
                    "d_mod_p": d % p,
                    "square_root": square_root,
                    "rank_at_most_two": at_most_two,
                    "rank2_witness_ok": witness_ok,
                    "exact_rank": exact_rank,
                    "rank1_set_size": len(rank1),
                }
            )
        rows.append(
            {
                "d": d,
                "flattening_ranks": flatten_ranks,
                "karatsuba_rank3_ok": karatsuba_ok,
                "per_prime": per_prime,
                "Q_rank_lower_via_division_algebra": 3 if d not in (0, 1) else None,
                "Q_rank_upper_via_karatsuba": 3,
                "C_rank": 2 if d != 0 else None,
            }
        )
    # Explicit Q(i) rank-2 witness check for d=-1.
    verify_complex_rank2_witness(log)
    return {"rows": rows}


# ---------------------------------------------------------------------------
# ECA graph tensors: exact SNF atlas for place-wise flattening ranks
# ---------------------------------------------------------------------------


def eca_rule(rule: int, left: int, center: int, right: int) -> int:
    """Mandatory ECA convention f_R(l,c,h)=(R>>(4*l+2*c+h))&1."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def graph_tensor_ring(rule: int, n: int, steps: int = 1) -> Dict[Tuple[int, ...], int]:
    """Unnormalised graph tensor of ring size n evolved ``steps`` steps.

    Leg order is (x_0, y_0, x_1, y_1, ..., x_{n-1}, y_{n-1}); entries are 1.
    """
    out: Dict[Tuple[int, ...], int] = {}
    for initial in product((0, 1), repeat=n):
        cur = list(initial)
        for _ in range(steps):
            nxt = [
                eca_rule(rule, cur[(i - 1) % n], cur[i], cur[(i + 1) % n])
                for i in range(n)
            ]
            cur = nxt
        legs: List[int] = []
        for i in range(n):
            legs.extend((initial[i], cur[i]))
        out[tuple(legs)] = 1
    return out


def flatten_graph_tensor(
    tensor: Dict[Tuple[int, ...], int],
    n_legs: int,
    mask: int,
) -> List[List[int]]:
    """Flatten a 0/1 tensor across the leg bipartition given by ``mask``.

    Leg bits are packed in increasing leg order as binary integers, which
    avoids rebuilding row/column products for every cut in a full atlas scan.
    """
    left = [i for i in range(n_legs) if (mask >> i) & 1]
    right = [i for i in range(n_legs) if not ((mask >> i) & 1)]
    n_rows = 1 << len(left)
    n_cols = 1 << len(right)
    mat = [[0] * n_cols for _ in range(n_rows)]
    for idx in tensor:
        r = 0
        for i in left:
            r = (r << 1) | idx[i]
        c = 0
        for i in right:
            c = (c << 1) | idx[i]
        mat[r][c] = 1
    return mat


def eca_snf_atlas(log: CheckLog) -> Dict[str, object]:
    """Exhaustive exact SNF scan showing place-independent flattening ranks.

    Caps: ring size N=3 with time steps t=1,2,3 and all 256 ECA rules and
    all 31 leg bipartitions; and ring size N=4 with t=1 and all 256 rules
    and all 127 bipartitions.  Every invariant factor is 1, hence every
    flattening rank over Q equals the rank over F_p for every prime p.
    """
    summary = []
    for n, steps in ((3, 1), (3, 2), (3, 3), (4, 1)):
        n_legs = 2 * n
        total_cuts = (1 << (n_legs - 1)) - 1
        non_unit = []
        rank_histogram: Dict[int, int] = {}
        for rule in range(256):
            tensor = graph_tensor_ring(rule, n, steps)
            for mask in range(1, 1 << (n_legs - 1)):
                mat = flatten_graph_tensor(tensor, n_legs, mask)
                diag = snf_invariant_factors(mat)
                if any(x != 1 for x in diag):
                    non_unit.append({"rule": rule, "mask": mask, "snf": diag})
                rank = len(diag)
                rank_histogram[rank] = rank_histogram.get(rank, 0) + 1
        log.check(
            f"eca_snf_unit_N{n}_t{steps}",
            not non_unit,
            f"scanned 256 rules x {total_cuts} cuts; nonunit count={len(non_unit)}",
        )
        summary.append(
            {
                "ring_N": n,
                "steps": steps,
                "rules": 256,
                "cuts_per_rule": total_cuts,
                "matrices_scanned": 256 * total_cuts,
                "non_unit_snf_count": len(non_unit),
                "rank_histogram": {str(k): v for k, v in sorted(rank_histogram.items())},
            }
        )
    # Named-rule party cuts at N=6, t=2 (three contiguous blocks of t=2 cells).
    n, steps = 6, 2
    party_cuts = []
    for rule in (90, 102, 170, 30, 110):
        tensor = graph_tensor_ring(rule, n, steps)
        for party in range(3):
            # party p owns cells [party*steps, (party+1)*steps), legs 2*cell,2*cell+1.
            mask = 0
            for cell in range(party * steps, (party + 1) * steps):
                mask |= (1 << (2 * cell)) | (1 << (2 * cell + 1))
            mat = flatten_graph_tensor(tensor, 2 * n, mask)
            diag = snf_invariant_factors(mat)
            all_one = all(x == 1 for x in diag)
            log.check(
                f"eca_party_cut_N6_t2_rule{rule}_party{party}",
                all_one,
                f"rank={len(diag)} snf_all_one={all_one}",
            )
            party_cuts.append(
                {
                    "rule": rule,
                    "party": party,
                    "matrix_shape": [len(mat), len(mat[0])],
                    "rank_rank_Q": len(diag),
                    "snf_all_one": all_one,
                }
            )
    return {"atlas": summary, "party_cuts_N6_t2": party_cuts}


def eca_laurent_checks(log: CheckLog) -> Dict[str, object]:
    """Exact Laurent-polynomial representation of additive ECA rules.

    On F_2[z,z^{-1}]/(z^N-1), multiplication by z shifts left
    (coefficient at i becomes x_{i-1}) and z^{-1} shifts right.
    Rule 90 -> z+z^{-1}; Rule 102 -> 1+z^{-1}; Rule 170 -> z^{-1}.
    """
    multipliers = {
        90: lambda n: poly_add((0, 1), (0,) * (n - 1) + (1,), 2),
        102: lambda n: poly_add((1,), (0,) * (n - 1) + (1,), 2),
        170: lambda n: (0,) * (n - 1) + (1,),
    }
    checks = []
    for n in (3, 4, 5, 6):
        modulus = [1] + [0] * (n - 1) + [1]  # z^n + 1 over F_2
        # Matrix of multiplication by each multiplier on basis 1,z,...,z^{n-1}.
        for rule, mult_fn in multipliers.items():
            mult = mult_fn(n)
            mult_mod = poly_divmod(mult, modulus, 2)[1]
            # Compute multiplication by mult_mod directly on each basis monomial.
            cols = []
            for j in range(n):
                basis = tuple([0] * j + [1])
                prod = poly_divmod(poly_mul(mult_mod, basis, 2), modulus, 2)[1]
                vec = [prod[i] if i < len(prod) else 0 for i in range(n)]
                cols.append(vec)
            # Matrix columns -> rows.
            poly_matrix = [[cols[j][i] for j in range(n)] for i in range(n)]
            for t in (1, 2, 3):
                # Iterate multiplication matrix t times.
                def mat_mul(a, b):
                    return [
                        [
                            sum(a[i][k] * b[k][j] for k in range(n)) % 2
                            for j in range(n)
                        ]
                        for i in range(n)
                    ]

                power = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
                for _ in range(t):
                    power = mat_mul(power, poly_matrix)
                # Direct CA simulation matrix on basis vectors.
                direct = []
                for j in range(n):
                    initial = [0] * n
                    initial[j] = 1
                    cur = initial
                    for _ in range(t):
                        cur = [
                            eca_rule(rule, cur[(i - 1) % n], cur[i], cur[(i + 1) % n])
                            for i in range(n)
                        ]
                    direct.append(cur)
                direct_matrix = [[direct[j][i] for j in range(n)] for i in range(n)]
                ok = power == direct_matrix
                log.check(
                    f"laurent_rule{rule}_N{n}_t{t}_mod2_rule",
                    ok,
                    "polynomial multiplier matrix equals direct simulation matrix",
                )
                checks.append(
                    {"rule": rule, "N": n, "t": t, "matches": ok}
                )
    # Frobenius identity (z+z^{-1})^{2^k} = z^{2^k}+z^{-2^k}.
    frob = []
    for n in (3, 5, 7):
        modulus = [1] + [0] * (n - 1) + [1]
        mult = poly_mod_pow(poly_add((0, 1), (0,) * (n - 1) + (1,), 2), 1, modulus, 2)
        for k in range(0, 4):
            lhs = poly_mod_pow(mult, 2 ** k, modulus, 2)
            a = 2 ** k % n
            rhs_terms = []
            # z^{2^k} and z^{-2^k} mod z^N - 1.
            rhs = poly_add(
                tuple([0] * a + [1]) if a < n else (),
                tuple([0] * ((-a) % n) + [1]),
                2,
            )
            rhs = poly_divmod(rhs, modulus, 2)[1]
            ok = lhs == rhs
            log.check(f"laurent_frobenius_N{n}_k{k}", ok, "char-2 Frobenius identity")
            frob.append({"N": n, "k": k, "matches": ok})
    # z^3 - 1 = (z+1)(z^2+z+1) over F_2 and coprimality.
    factor_a = (1, 1)  # z+1
    factor_b = (1, 1, 1)  # z^2+z+1
    prod = poly_mul(factor_a, factor_b, 2)
    z3_plus_1 = (1, 0, 0, 1)
    gcd_ab = poly_gcd(factor_a, factor_b, 2)
    log.check(
        "F2_z3_minus_1_factorization",
        prod == z3_plus_1 and gcd_ab == (1,),
        f"product={prod} gcd={gcd_ab}",
    )
    return {"checks": checks, "frobenius": frob, "z3_factorization": {"product": list(prod), "gcd": list(gcd_ab)}}


def function_field_examples(log: CheckLog) -> Dict[str, object]:
    """Exact F_p(z) product formula examples (function-field counterpart)."""
    examples = [
        (2, (0, 1), (1,)),            # z / 1
        (2, (0, 1, 1), (1,)),         # (z^2+z) / 1 = z(z+1)
        (2, (1, 0, 0, 1), (0, 1)),    # (z^3+1)/z = (z+1)(z^2+z+1)/z
        (2, (1, 1, 0, 1), (1, 1)),    # (z^3+z+1)/(z+1)
        (3, (2, 0, 1), (0, 1)),       # (z^2+2)/z over F_3
        (3, (1, 0, 2), (1, 1)),       # (2z^2+1)/(z+1) over F_3
    ]
    rows = []
    for p, f, g in examples:
        res = function_field_product_formula(f, g, p)
        log.check(
            f"function_field_product_formula_p{p}_f{f}_g{g}",
            res["identity"],
            f"weighted_sum={res['weighted_sum']} ord_inf={res['ord_infinity']}",
        )
        rows.append(res)
    return {"examples": rows}


# ---------------------------------------------------------------------------
# Aggregate result builder
# ---------------------------------------------------------------------------


def build_results() -> Dict[str, object]:
    """Run all exact checks and return the deterministic results dictionary."""
    log = CheckLog()

    # 1. Product formula: Q, check Z[i] and function field.
    q_examples = [product_formula_Q(Fraction(x, 1)) for x in (2, 6, 12, -15, Fraction(7, 12))]
    for item in q_examples:
        log.check(
            f"product_formula_Q_{item['x']}",
            item["identity"],
            f"total={item['total']}",
        )
    zi_examples = [product_formula_Zi(a, b) for a, b in ((1, 1), (2, 1), (1, 2), (3, 2), (2, -1), (4, 0), (3, 0))]
    for item in zi_examples:
        log.check(
            f"product_formula_Zi_{item['x']}",
            item["squared_identity"],
            f"total_sq={item['total_sq']}",
        )
    # SNF sanity check on a 0/1 matrix with determinant 2.
    snf_witness = [[1, 1, 0], [1, 0, 1], [0, 1, 1]]
    log.check(
        "snf_witness_det2",
        snf_invariant_factors(snf_witness) == [1, 1, 2],
        f"snf={snf_invariant_factors(snf_witness)}",
    )

    # 2. Geometry and shared labels.
    delta_checks = {
        "segment_unit": {
            "delta": fraction_str(half_perimeter_exact([(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0))])),
            "expected": "1",
        },
        "collinear_0_1_2": {
            "delta": fraction_str(half_perimeter_exact([(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(2), Fraction(0))])),
            "expected": "2",
        },
        "right_triangle_3_4_5": {
            "delta": fraction_str(half_perimeter_exact([(Fraction(0), Fraction(0)), (Fraction(3), Fraction(0)), (Fraction(0), Fraction(4))])),
            "expected": "6",
        },
        "equilateral_unit_distances": {
            "delta": fraction_str(delta_from_three_distances(Fraction(1), Fraction(1), Fraction(1))),
            "expected": "3/2",
        },
    }
    for name, item in delta_checks.items():
        log.check(f"delta_{name}", item["delta"] == item["expected"], f"delta={item['delta']}")
    # Gaussian-cut integral normalized mean width: W(segment)=1 and
    # W(equilateral unit triangle)=3/2 are the exact Cauchy values used later.
    log.check(
        "mean_width_identities",
        Fraction(1) == half_perimeter_exact([(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0))])
        and Fraction(3, 2) == delta_from_three_distances(Fraction(1), Fraction(1), Fraction(1)),
        "W(segment)=1, W(equilateral side 1)=3/2",
    )

    cw = coppersmith_winograd_results(log)
    avg = group_average_projection_check(log, d=2)
    mod_example = identity_rank_one_example_check(log, m_max=4)
    div_example = divisibility_bound_example_check(log)

    smith = smith_adelic_matrix_checks(log)
    place_rank = place_dependent_rank_results(log)
    ca_atlas = eca_snf_atlas(log)
    laurent = eca_laurent_checks(log)
    func_field = function_field_examples(log)

    # Importable witness for the statement that a 0/1 matrix can drop rank mod 2.
    log.check(
        "rank_drop_0_1_witness",
        rank_rational(snf_witness) == 3 and rank_mod_p(snf_witness, 2) == 2,
        "rank_Q=3, rank_F2=2",
    )

    return {
        "lane": "round16_arithmetic_geom",
        "owner": "round16-arithmetic-geom",
        "round": 16,
        "stage": "A",
        "status": "exact bounded reconstruction; primary-source full text retrieved",
        "conventions": {
            "arithmetic": "integers, Fractions, F_p modular arithmetic, exact complex rationals; no floating point",
            "ECA": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1; ring cell i bit i; neighbours i-1,i+1 mod N",
            "tensors": "leg ordering declared per construction; restriction S <= T iff S=(tensor local linear maps)T",
        },
        "primary_sources": {
            "arithmetic_tensor_geometry": {
                "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex",
                "sha256": "e2535996d9b9d318fd527f56fff8e0480a20027220c37a196bc02f98a44dee23",
                "lines": 8156,
                "bytes": 428909,
            },
            "simultaneous_adelic_comparison": {
                "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex",
                "sha256": "78ff160248ae96732f1a6a4c3867ff9fd77dc1ef1d1c607d367c2d4595332d98",
                "lines": 12281,
                "bytes": 571409,
            },
            "adelic_comparison_hodge_antecedent": {
                "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex",
                "sha256": "d64a5cd89ef50873c2619a3e85d5bc05fe3cc1f5b1ad7ab1a95e39b751949f9c",
                "lines": 16844,
                "bytes": 864284,
            },
            "lean_scope_382": {
                "url": "https://raw.githubusercontent.com/openai/math/main/lean/docs/382.md",
                "note": "Comparator statements do not cover the papers' general tensor bounds or adelic comparison of Hodge filtrations.",
            },
            "lean_scope_385": {
                "url": "https://raw.githubusercontent.com/openai/math/main/lean/docs/385.md",
                "note": "Formalization does not cover the main results of the simultaneous adelic comparison paper.",
            },
        },
        "theorem_numbers": {
            "arithmetic_tensor_geometry": {
                "Theorem 1.1": "Planar spectral functionals and the two-error bound (label thm:geometric-cost)",
                "Corollary 1.2": "Lower bound per copy (cor:no-saving)",
                "Theorem 2.1": "Rank under a norm error and a divisible error (thm:robust-cut-rank)",
                "Definition 5.1": "modular preorder X <=_M Y (modular:def:modorder)",
                "Proposition 5.7": "Extension of a modular spectral space",
                "Theorem 5.8": "Euclidean flats for modular comparison",
                "Corollary 5.9": "Invariant Hilbert-space functionals",
                "Theorem 6.1": "Lower bound at high precision (modular:thm:diagonals)",
                "Theorem 8.1": "Modular approximation of shared labels (modular:thm:modular-hyper)",
                "Theorem 8.3": "Correlation with shared labels (modular:thm:hyperedge)",
                "Corollary 8.5": "Opposite coordinate terminals",
                "Definition 16.1": "Polynomial certificate (def:A-certificate)",
                "Theorem 16.4": "Archimedean transfer",
                "Theorem 16.7": "Transfer through a finite prime (thm:A3)",
                "Corollary 16.9": "Arithmetic transfer on a line",
                "Theorem A.1": "Gaussian cut formula for abelian codes (thm:code-cut)",
            },
            "simultaneous_adelic_comparison": {
                "Definition 1.1": "Restriction and direct sum",
                "Definition 1.2": "Tensor functional",
                "Theorem 1.3": "Simultaneous adelic comparison (thm:A3)",
                "Corollary 2.2": "First-order loss",
                "Definition 2.3": "Weighted Gauss valuation",
                "Proposition 2.5": "Gauss extension",
                "Theorem 2.11": "Height inequality with Newton cuts",
                "Theorem 7.12": "Bose law (thm:F6)",
                "Theorem 10.3": "Window rules (thm:I1)",
                "Theorem 10.12": "Finite-field profiles (thm:Ifold)",
                "Theorem 11.5": "Change in cone value due to a sensor",
                "Corollary 11.13": "Geometric limit for linear forms",
                "Theorem 13.7": "Polynomial window increments (thm:L6)",
            },
            "adelic_comparison_antecedent": {
                "Theorem 1.1 (source label thm:Aprices)": "Adelic comparison theorem for tensors; cited by [Dec 14] as Theorem A.1; bibliographic number mismatch recorded",
            },
        },
        "checks": log.items,
        "check_count": log.count(),
        "check_failures": log.failures(),
        "product_formula_Q": q_examples,
        "product_formula_Zi": zi_examples,
        "geometry": delta_checks,
        "coppersmith_winograd": cw,
        "group_average_projection": avg,
        "theorem61_rank_one_example": mod_example,
        "divisibility_bound_example": div_example,
        "smith_adelic_matrices": smith,
        "place_dependent_rank": place_rank,
        "eca_snf_atlas": ca_atlas,
        "eca_laurent": laurent,
        "function_field_product_formula": func_field,
        "negative_and_gap_summary": {
            "place_dependent_flattening_rank_in_ECA": (
                "None found: every flattening matrix in the scanned caps has Smith "
                "normal form with all invariant factors 1, so rank over Q equals rank "
                "over F_p for every prime p."
            ),
            "place_dependent_tensor_rank_outside_ECA": (
                "Exact gap 2 vs 3 for the quadratic multiplication tensor, invisible to "
                "all three flattening ranks (which are 2 everywhere)."
            ),
            "adelic_two_error_model_for_Boolean_CA": (
                "Not instantiated by deterministic ECA graph tensors: no denominators, "
                "no field trace, no conjugates, no simultaneous approximation family. "
                "Any such model requires an externally imposed number-field lifting "
                "and two-error decomposition."
            ),
        },
    }
