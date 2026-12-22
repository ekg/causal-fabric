"""Packed GF(2) linear algebra and polynomial/ring arithmetic.

Polynomials are integers whose bit k is the coefficient of z^k.
Ring arithmetic is in GF(2)[z]/(z^N + 1) = GF(2)[z]/(z^N - 1); z^N = 1.
"""

from collections import Counter
import random

# ---------------------------------------------------------------------------
# Linear algebra over GF(2), rows represented as Python ints.
# ---------------------------------------------------------------------------


def gf2_rank(rows):
    """Rank over GF(2) of rows given as bitmasks."""
    basis = {}
    for row in rows:
        x = int(row)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


def gf2_nullspace(rows, ncols):
    """Basis of {v in F_2^ncols : dot(row, v) = 0 for all rows}.

    The input rows are bitmasks over ncols coordinates.
    """
    basis = {}
    for row in rows:
        x = int(row)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    # Row-reduce the basis so each pivot column appears in exactly one row.
    for p in sorted(basis):
        for q in list(basis):
            if q != p and ((basis[q] >> p) & 1):
                basis[q] ^= basis[p]
    pivots = set(basis)
    free = [c for c in range(ncols) if c not in pivots]
    out = []
    for f in free:
        v = 1 << f
        for p, row in basis.items():
            if (row >> f) & 1:
                v |= 1 << p
        out.append(v)
    return out


def gf2_kernel_dim(rows, ncols):
    return ncols - gf2_rank(rows)


# ---------------------------------------------------------------------------
# GF(2) polynomial arithmetic.  Bit k is the coefficient of z^k.
# ---------------------------------------------------------------------------


def poly_deg(p):
    return int(p).bit_length() - 1


def poly_mul(a, b):
    res = 0
    a = int(a)
    b = int(b)
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
    return res


def poly_divmod(a, b):
    a = int(a)
    b = int(b)
    if b == 0:
        raise ZeroDivisionError("polynomial division by zero")
    q = 0
    db = poly_deg(b)
    while a and poly_deg(a) >= db:
        shift = poly_deg(a) - db
        q ^= 1 << shift
        a ^= b << shift
    return q, a


def poly_mod(a, m):
    return poly_divmod(a, m)[1]


def poly_gcd(a, b):
    a = int(a)
    b = int(b)
    while b:
        a, b = b, poly_mod(a, b)
    return a


def poly_deriv(f):
    """Formal derivative in characteristic two."""
    res = 0
    k = 0
    x = int(f)
    while x:
        if (x & 1) and (k & 1):
            res |= 1 << (k - 1)
        x >>= 1
        k += 1
    return res


def _poly_sqrt_even(f):
    """Square root of a polynomial with only even-degree terms."""
    res = 0
    k = 0
    x = int(f)
    while x:
        if x & 1:
            if k & 1:
                raise ValueError("polynomial is not a square in GF(2)[z]")
            res |= 1 << (k // 2)
        x >>= 1
        k += 1
    return res


def _split_equal_degree(g, d, rng):
    """Split a square-free product g of irreducibles, all of degree d."""
    if poly_deg(g) == d:
        return [g]
    if d == 1:
        # The only monic linear polynomials over GF(2) are z and z + 1.
        out = []
        for root in (0, 1):
            factor = 0b10 | root
            if poly_mod(g, factor) == 0:
                out.append(factor)
        return out
    for _ in range(2048):
        # Cantor-Zassenhaus equal-degree split in characteristic two:
        # the trace polynomial Tr(a) = a + a^2 + ... + a^(2^(d-1)) maps
        # each degree-d factor's residue field to GF(2).
        a = rng.randrange(1 << poly_deg(g))
        if a in (0, 1):
            continue
        cur = a
        tr = a
        for _ in range(1, d):
            cur = poly_mod(poly_mul(cur, cur), g)
            tr ^= cur
        h = poly_gcd(tr, g)
        if h != 1 and h != g:
            q, r = poly_divmod(g, h)
            if r:
                raise AssertionError("non-exact polynomial division in split")
            return _split_equal_degree(h, d, rng) + _split_equal_degree(q, d, rng)
    raise RuntimeError("Cantor-Zassenhaus splitting failed")


def _factor_squarefree_irreducible(f, rng):
    """Irreducible factorization of a nonconstant square-free polynomial."""
    out = []
    rem = int(f)
    orig = rem
    h = 0b10  # z
    d = 1
    while poly_deg(rem) >= 2 * d:
        h = poly_mod(poly_mul(h, h), orig)
        g = poly_gcd(rem, h ^ 0b10)
        if g != 1:
            out.extend(_split_equal_degree(g, d, rng))
            rem, r = poly_divmod(rem, g)
            if r:
                raise AssertionError("non-exact polynomial division in DDF")
        d += 1
    if rem != 1:
        out.extend(_split_equal_degree(rem, poly_deg(rem), rng))
    return out


def factor_poly(f, seed=20241222):
    """Factor nonzero polynomial f in GF(2)[z].

    Returns sorted list of (irreducible_poly_mask, multiplicity).
    Deterministic for a fixed seed; the seed only drives equal-degree splitting.
    """
    f = int(f)
    if f == 0:
        raise ValueError("cannot factor the zero polynomial")
    if f == 1:
        return []
    rng = random.Random(seed)
    out = []

    def rec(g, mult_scale):
        g = int(g)
        if poly_deg(g) <= 0:
            return
        dg = poly_deriv(g)
        if dg == 0:
            rec(_poly_sqrt_even(g), 2 * mult_scale)
            return
        c = poly_gcd(g, dg)
        w, r = poly_divmod(g, c)
        if r:
            raise AssertionError("non-exact division in square-free part")
        i = 1
        while w != 1:
            y = poly_gcd(w, c)
            z, r = poly_divmod(w, y)
            if r:
                raise AssertionError("non-exact division in square-free loop")
            if z != 1:
                for irr in _factor_squarefree_irreducible(z, rng):
                    out.append((irr, i * mult_scale))
            w = y
            c, r = poly_divmod(c, y)
            if r:
                raise AssertionError("non-exact division in square-free gcd")
            i += 1
        if c != 1:
            rec(_poly_sqrt_even(c), 2 * mult_scale)

    rec(f, 1)
    counts = Counter()
    for irr, mult in out:
        counts[irr] += mult
    return sorted(counts.items())


def factor_degrees(f, seed=20241222):
    """Compact factorization record: list of (degree, multiplicity)."""
    return sorted((poly_deg(p), m) for p, m in factor_poly(f, seed=seed))


# ---------------------------------------------------------------------------
# Cyclic ring R_N = GF(2)[z]/(z^N + 1).
# ---------------------------------------------------------------------------


def ring_mul(a, b, n):
    """Multiply a and b in GF(2)[z]/(z^N + 1)."""
    if n <= 0:
        raise ValueError("ring size must be positive")
    mask = (1 << n) - 1
    a = int(a) & mask
    b = int(b) & mask
    res = 0
    j = 0
    x = b
    while x:
        if x & 1:
            if j == 0:
                shifted = a
            else:
                shifted = ((a << j) | (a >> (n - j))) & mask
            res ^= shifted
        x >>= 1
        j += 1
    return res & mask


def ring_frobenius(a, n):
    """Square a polynomial in GF(2)[z]/(z^N + 1): z^e -> z^(2e mod N)."""
    mask = (1 << n) - 1
    a = int(a) & mask
    res = 0
    e = 0
    x = a
    while x:
        if x & 1:
            res ^= 1 << ((2 * e) % n)
        x >>= 1
        e += 1
    return res & mask


def ring_pow(base, exponent, n):
    """base**exponent in GF(2)[z]/(z^N + 1), using binary squaring.

    Returns (result_mask, popcount_of_exponent).
    In characteristic two, squaring is the Frobenius substitution above, so
    the loop uses popcount(exponent) ring multiplications plus log2(exponent)
    cheap bit-permutations.
    """
    if exponent < 0:
        raise ValueError("negative exponent")
    mask = (1 << n) - 1
    res = 1  # multiplicative identity, including when n = 1
    cur = int(base) & mask
    e = int(exponent)
    pop = e.bit_count()
    while e:
        if e & 1:
            res = ring_mul(res, cur, n)
        e >>= 1
        if e:
            cur = ring_frobenius(cur, n)
    return res & mask, pop


def ring_monomial(n, exponent):
    return 1 << (exponent % n)
