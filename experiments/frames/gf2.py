"""Packed GF(2) linear algebra and elementary CA matrix builders.

Conventions (matching context.md):
  * rule bits: f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1
  * ring shift S: (S u)_i = u_{i+1}
  * reflection R: (R u)_i = u_{-i}
  * matrix rows are Python ints; bit j of row i is F[i, j].
"""

from itertools import product


def rank_bits(rows, ncols):
    """Rank over GF(2) of a list of row bitmasks of width ncols."""
    rows = list(rows)
    rank = 0
    for col in range(ncols):
        pivot = None
        for i in range(rank, len(rows)):
            if (rows[i] >> col) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pivot_row = rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= pivot_row
        rank += 1
    return rank


def nullspace_basis(rows, ncols):
    """Basis of {v in GF(2)^ncols : row . v = 0 for all rows}."""
    rows = list(rows)
    pivots = []
    r = 0
    for col in range(ncols):
        pivot = None
        for i in range(r, len(rows)):
            if (rows[i] >> col) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        pivot_row = rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> col) & 1):
                rows[i] ^= pivot_row
        pivots.append(col)
        r += 1
    free = [c for c in range(ncols) if c not in pivots]
    out = []
    for f in free:
        v = 1 << f
        for i, p in enumerate(pivots):
            if (rows[i] >> f) & 1:
                v |= 1 << p
        out.append(v)
    return out


def orthogonal_basis(basis, n):
    """Basis of the orthogonal complement of span(basis) in GF(2)^n."""
    return nullspace_basis(list(basis), n)


def mat_mul_rows(A, B, n):
    """Product of two n x n GF(2) matrices given as row bitmasks."""
    out = [0] * n
    for i in range(n):
        row = A[i]
        acc = 0
        while row:
            lsb = row & -row
            k = lsb.bit_length() - 1
            acc ^= B[k]
            row ^= lsb
        out[i] = acc
    return out


def mat_pow(A, exponent, n):
    """A^exponent over GF(2), 0 <= exponent."""
    result = [1 << i for i in range(n)]
    base = list(A)
    e = exponent
    while e:
        if e & 1:
            result = mat_mul_rows(result, base, n)
        base = mat_mul_rows(base, base, n)
        e //= 2
    return result


def circ_rows(taps, n):
    """Circulant matrix with (F x)_i = sum_j taps_j x_{i+j}."""
    rows = []
    for i in range(n):
        row = 0
        for j in range(n):
            if (taps >> j) & 1:
                row |= 1 << ((i + j) % n)
        rows.append(row)
    return rows


def shift_rows(M, s):
    """Matrix rows of S^s M: (S u)_i = u_{i+s}."""
    n = len(M)
    return [M[(i + s) % n] for i in range(n)]


def reflect_rows(M):
    """Matrix rows of R M: (R u)_i = u_{-i}."""
    n = len(M)
    return [M[(-i) % n] for i in range(n)]


def rule_linear_coefficients(rule):
    """Return (a, b, d, const) if rule is affine radius-one linear.

    f(l,c,h) = a*l ^ b*c ^ d*h ^ const for all eight neighborhoods.
    Raises ValueError for nonlinear rules.
    """
    def bit(l, c, h):
        return (rule >> (4 * l + 2 * c + h)) & 1

    const = bit(0, 0, 0)
    a = bit(1, 0, 0) ^ const
    b = bit(0, 1, 0) ^ const
    d = bit(0, 0, 1) ^ const
    for l, c, h in product((0, 1), repeat=3):
        expected = (a * l) ^ (b * c) ^ (d * h) ^ const
        if bit(l, c, h) != expected:
            raise ValueError(f"rule {rule} is not affine linear")
    return a, b, d, const


def _affine_rule_number(a, b, d, const):
    rule = 0
    for l, c, h in product((0, 1), repeat=3):
        val = (a * l) ^ (b * c) ^ (d * h) ^ const
        if val:
            rule |= 1 << (4 * l + 2 * c + h)
    return rule


AFFINE_RULES = tuple(
    (_affine_rule_number(a, b, d, e), (a, b, d, e))
    for a, b, d, e in product((0, 1), repeat=4)
)


def ring_matrix_from_rule(rule, n, steps=1):
    """Linear part of `steps` synchronous steps of an affine radius-one rule
    on a periodic ring of length n.  The constant term is dropped (it is a
    local output bit flip and does not affect cut ranks or g/e invariants)."""
    a, b, d, _const = rule_linear_coefficients(rule)
    taps = 0
    if a:
        taps |= 1 << ((n - 1) % n)
    if b:
        taps |= 1 << 0
    if d:
        taps |= 1 << (1 % n)
    one = circ_rows(taps, n)
    return mat_pow(one, steps, n)


def open_matrix_from_rule(rule, n, steps=1):
    """Linear part of `steps` synchronous steps of an affine radius-one rule
    on an open chain of length n (outside cells are 0)."""
    a, b, d, _const = rule_linear_coefficients(rule)
    one = []
    for i in range(n):
        row = 0
        if a and i > 0:
            row |= 1 << (i - 1)
        if b:
            row |= 1 << i
        if d and i + 1 < n:
            row |= 1 << (i + 1)
        one.append(row)
    return mat_pow(one, steps, n)


def dependency_components(M, n):
    """Connected-component size multiset of the bipartite dependency graph.

    Vertices 0..n-1 are inputs x_j; vertices n..2n-1 are outputs y_i.
    Edge (j, n+i) exists when M[i, j] = 1.  Returns sorted ((size, count), ...).
    """
    parent = list(range(2 * n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    for i in range(n):
        row = M[i]
        while row:
            lsb = row & -row
            j = lsb.bit_length() - 1
            row ^= lsb
            union(j, n + i)
    comps = {}
    for x in range(2 * n):
        r = find(x)
        comps[r] = comps.get(r, 0) + 1
    counts = {}
    for size in comps.values():
        counts[size] = counts.get(size, 0) + 1
    return tuple(sorted(counts.items()))


def factorization_class(component_sizes, n):
    """Classify a ring/open dependency graph relative to bounded triples.

    Returns one of:
      'triple_repeated'  - exactly n/3 components each of size 6 (3 cells)
      'connected'        - a single component containing all 2n vertices
      'equal_blocks'     - several equal-size nontriple components
      'other'
    """
    total = 2 * n
    if len(component_sizes) == 1 and component_sizes[0][0] == total and component_sizes[0][1] == 1:
        return "connected"
    if component_sizes == ((6, n // 3),):
        return "triple_repeated"
    if len(component_sizes) == 1:
        size, count = component_sizes[0]
        if count > 1 and size * count == total:
            return "equal_blocks"
    return "other"
