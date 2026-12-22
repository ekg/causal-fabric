"""Radius-one binary rules, direct sparse enumeration, and packed linear evolution.

Rule convention (context.md):
    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1
for left, center, right neighbours.
"""

import numpy as np

from .gf2 import (
    gf2_rank,
    poly_deg,
    poly_gcd,
    factor_poly,
    ring_mul,
    ring_monomial,
    ring_pow,
)

SCREEN_RULES = (30, 110, 90, 102, 150, 170, 204, 0)


def rule_truth(r):
    """Return the 8-entry truth table indexed by 4*l + 2*c + h."""
    return tuple((int(r) >> v) & 1 for v in range(8))


def affine_params(r):
    """If r is affine f(l,c,h)=a*l^b*c^d*h^e, return params, else None."""
    r = int(r)

    def f(l, c, h):
        return (r >> (4 * l + 2 * c + h)) & 1

    e = f(0, 0, 0)
    a = f(1, 0, 0) ^ e
    b = f(0, 1, 0) ^ e
    d = f(0, 0, 1) ^ e
    ok = all(
        f(l, c, h) == ((a * l) ^ (b * c) ^ (d * h) ^ e)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )
    if not ok:
        return None
    return {"a": a, "b": b, "d": d, "e": e}


def affine_rule_classes():
    """Classify all 256 elementary rules into linear, affine-nonlinear, nonlinear."""
    linear = []
    affine = []
    nonlinear = []
    for r in range(256):
        params = affine_params(r)
        if params is None:
            nonlinear.append(r)
        elif params["e"] == 0:
            linear.append(r)
            affine.append(r)
        else:
            affine.append(r)
    return tuple(linear), tuple(affine), tuple(nonlinear)


def rule_kind(r):
    params = affine_params(r)
    if params is None:
        return {
            "class": "nonlinear",
            "affine": False,
            "linear": False,
            "params": None,
        }
    return {
        "class": "linear" if params["e"] == 0 else "affine",
        "affine": True,
        "linear": params["e"] == 0,
        "params": params,
    }


def _step_table(rule, n):
    """Table step[x] = F_rule(x) for all x in [0, 2^n)."""
    rule = int(rule)
    m = 1 << n
    xs = np.arange(m, dtype=np.uint32)
    bits = [(xs >> i) & 1 for i in range(n)]
    step = np.zeros(m, dtype=np.uint32)
    for i in range(n):
        left = bits[(i - 1) % n]
        center = bits[i]
        right = bits[(i + 1) % n]
        idx = (left << 2) | (center << 1) | right
        out = np.zeros(m, dtype=np.uint32)
        for v in range(8):
            if (rule >> v) & 1:
                out |= (idx == v).astype(np.uint32)
        step |= out << i
    return step


def evolve_tables(rule, n, tmax):
    """Return list [ys_0, ..., ys_tmax] where ys_t[x] = F^t(x).

    Sparse enumeration: arrays have length 2^n; no dense 4^n object is built.
    """
    step = _step_table(rule, n)
    m = 1 << n
    ys = np.arange(m, dtype=np.uint32)
    out = [ys.copy()]
    for _ in range(tmax):
        ys = step[ys]
        out.append(ys.copy())
    return out


def evolve_single(x_bits, rule, t):
    """Direct tuple evolution for a single configuration (small N tests)."""
    x = tuple(int(b) for b in x_bits)
    n = len(x)
    for _ in range(t):
        x = tuple(
            (int(rule) >> (4 * x[(i - 1) % n] + 2 * x[i] + x[(i + 1) % n])) & 1
            for i in range(n)
        )
    return x


# ---------------------------------------------------------------------------
# Packed linear / affine evolution in GF(2)[z]/(z^N + 1).
# ---------------------------------------------------------------------------


def one_step_poly(rule, n):
    """Shift polynomial P(z) for an affine rule's linear part.

    With state polynomial X(z)=sum_i x_i z^i and y_i=a x_{i-1}+b x_i+d x_{i+1},
    multiplication by P(z)=a z + b + d z^{-1} gives Y(z)=P(z) X(z).
    """
    params = affine_params(rule)
    if params is None:
        raise ValueError(f"rule {rule} is not affine")
    a, b, d = params["a"], params["b"], params["d"]
    p = 0
    if a:
        p ^= ring_monomial(n, 1)
    if b:
        p ^= ring_monomial(n, 0)
    if d:
        p ^= ring_monomial(n, -1)
    return p


def time_poly(rule, n, t):
    """P(z)^t mod z^N+1 and popcount(t)."""
    return ring_pow(one_step_poly(rule, n), t, n)


def poly_rows(q, n):
    """Rows of the N x N binary matrix for multiplication by q in R_N.

    y_i = sum_j q_{(i-j) mod N} x_j.
    """
    rows = []
    for i in range(n):
        row = 0
        for j in range(n):
            if (q >> ((i - j) % n)) & 1:
                row |= 1 << j
        rows.append(row)
    return rows


def apply_rows(rows, v):
    """Apply binary rows (each row an input bitmask) to bitmask v."""
    out = 0
    for i, row in enumerate(rows):
        if (row & v).bit_count() & 1:
            out |= 1 << i
    return out


def _compose_linear_rows(outer_rows, inner_rows):
    """Rows of outer(inner(x)); both maps are N x N over GF(2)."""
    res = []
    for row in outer_rows:
        m = 0
        for j in range(len(inner_rows)):
            if (row >> j) & 1:
                m ^= inner_rows[j]
        res.append(m)
    return res


def _compose_affine(outer, inner):
    """Compose affine maps outer(inner(x)) represented as (rows, shift)."""
    f_rows, f_shift = outer
    g_rows, g_shift = inner
    return (
        _compose_linear_rows(f_rows, g_rows),
        apply_rows(f_rows, g_shift) ^ f_shift,
    )


def affine_operator(rule, n, t):
    """Return (rows, shift) of F_rule^t as an affine map on bit vectors.

    rows[i] is a bitmask of input coordinates; shift is a bitmask additive
    constant.  Requires rule affine.  Runs in poly(N, log t) bit operations.
    """
    params = affine_params(rule)
    if params is None:
        raise ValueError(f"rule {rule} is not affine")
    one_rows = []
    for i in range(n):
        m = 0
        if params["a"]:
            m ^= 1 << ((i - 1) % n)
        if params["b"]:
            m ^= 1 << i
        if params["d"]:
            m ^= 1 << ((i + 1) % n)
        one_rows.append(m)
    one_shift = ((1 << n) - 1) if params["e"] else 0
    res_rows = [1 << i for i in range(n)]
    res_shift = 0
    base_rows = one_rows
    base_shift = one_shift
    e = int(t)
    while e:
        if e & 1:
            res_rows, res_shift = _compose_affine(
                (base_rows, base_shift), (res_rows, res_shift)
            )
        e >>= 1
        if e:
            base_rows, base_shift = _compose_affine(
                (base_rows, base_shift), (base_rows, base_shift)
            )
    return res_rows, res_shift


def affine_table_rows_consistent(rule, n):
    """Check that packed rows for t=1 match direct one-step truth."""
    params = affine_params(rule)
    if params is None:
        return False
    rows, shift = affine_operator(rule, n, 1)
    for x in range(1 << n):
        y = apply_rows(rows, x) ^ shift
        bits = [(x >> i) & 1 for i in range(n)]
        y2 = evolve_single(bits, rule, 1)
        y2v = sum(b << i for i, b in enumerate(y2))
        if y != y2v:
            return False
    return True


# ---------------------------------------------------------------------------
# Shift-polynomial record used by the linear scaling atlas.
# ---------------------------------------------------------------------------


def _factor_record(poly, seed):
    if poly == 0:
        return []
    return [
        {"poly_hex": hex(int(p)), "degree": poly_deg(p), "multiplicity": int(m)}
        for p, m in factor_poly(poly, seed=seed)
    ]


def shift_poly_record(rule, n, t, seed=20241222):
    """Exact polynomial record for affine rules: P_t, gcd degree, factorizations."""
    params = affine_params(rule)
    if params is None:
        raise ValueError("shift_poly_record requires an affine rule")
    p1 = one_step_poly(rule, n)
    pt, pop = time_poly(rule, n, t)
    modulus = (1 << n) | 1  # z^N + 1
    g = poly_gcd(pt, modulus)
    gcd_degree = poly_deg(g) if g else 0
    # deg gcd(P_t, z^N+1) is the kernel dimension of multiplication by P_t.
    output_rank = n - gcd_degree
    return {
        "one_step_poly_hex": hex(p1),
        "time_poly_hex": hex(pt),
        "time_binary": bin(int(t))[2:],
        "popcount_time": int(bin(int(t)).count("1")),
        "gcd_with_modulus_degree": int(gcd_degree),
        "output_rank_gf2": int(output_rank),
        "modulus_factors": _factor_record(modulus, seed),
        "time_poly_factors": _factor_record(pt, seed),
        "time_poly_zero": pt == 0,
    }


LINEAR_RULES = tuple(
    r
    for r in range(256)
    if (affine_params(r) is not None and affine_params(r)["e"] == 0)
)
AFFINE_RULES = tuple(r for r in range(256) if affine_params(r) is not None)
