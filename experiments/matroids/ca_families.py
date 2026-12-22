"""Symbolic shift-polynomial and exact small linear-CA families.

Periodic ring
-------------
On ``GF(2)[x]/(x^N + 1)`` a translation-invariant linear rule with one-step
polynomial ``h`` evolves by multiplication by ``h^t``.  For a circulant map
``M = multiplication by g``, ``rank_GF(2)(M) = N - deg gcd(g, x^N + 1)``.
The rules use the conventions of the repository seed:

* Rule 90:  ``y_i = x_{i-1} + x_{i+1}``      (``h = x + x^{-1}``)
* Rule 102: ``y_i = x_i + x_{i+1}``           (``h = 1 + x``)
* Rule 170: ``y_i = x_{i+1}``                 (``h = x``)

Open interval
-------------
Cells are ``0..N-1`` with zero boundary outside the interval; the rules use
only in-range neighbours.  Rule 90 is the path adjacency matrix
``A_N`` over GF(2).
"""

from __future__ import annotations

from experiments.matroids import gf2, linear_codes, stabilizer


# ---------------------------------------------------------------------------
# GF(2) polynomial chores (packed bitmasks)
# ---------------------------------------------------------------------------


def poly_deg(p):
    return p.bit_length() - 1 if p else -1


def poly_mod(a, b):
    if b == 0:
        raise ZeroDivisionError("polynomial division by zero")
    db = poly_deg(b)
    while a and poly_deg(a) >= db:
        a ^= b << (poly_deg(a) - db)
    return a


def poly_gcd(a, b):
    while b:
        a, b = b, poly_mod(a, b)
    return a


def poly_mul(a, b):
    out = 0
    while b:
        if b & 1:
            out ^= a
        a <<= 1
        b >>= 1
    return out


def poly_pow(base, exponent):
    result = 1
    b = base
    e = exponent
    while e:
        if e & 1:
            result = poly_mul(result, b)
        b = poly_mul(b, b)
        e >>= 1
    return result


def poly_x_n_plus_one(N):
    """Over GF(2), x^N - 1 = x^N + 1 has set bits at 0 and N."""
    return 1 | (1 << N)


def v2(n):
    if n == 0:
        raise ValueError("v2(0) undefined")
    count = 0
    while n % 2 == 0:
        n //= 2
        count += 1
    return count


# ---------------------------------------------------------------------------
# Linear CA matrices over GF(2)
# ---------------------------------------------------------------------------


def _matmul(A, B):
    out = []
    for row_a in A:
        r = 0
        x = row_a
        while x:
            lsb = x & -x
            j = lsb.bit_length() - 1
            r ^= B[j]
            x ^= lsb
        out.append(r)
    return out


def _matpow(base, exponent):
    N = len(base)
    M = [1 << i for i in range(N)]
    B = list(base)
    e = exponent
    while e:
        if e & 1:
            M = _matmul(M, B)
        B = _matmul(B, B)
        e >>= 1
    return M


def periodic_step_rows(N, rule):
    if rule == 90:
        return [(1 << ((i - 1) % N)) ^ (1 << ((i + 1) % N)) for i in range(N)]
    if rule == 102:
        return [(1 << i) ^ (1 << ((i + 1) % N)) for i in range(N)]
    if rule == 170:
        return [1 << ((i + 1) % N) for i in range(N)]
    raise ValueError(f"unsupported rule {rule}")


def open_step_rows(N, rule):
    rows = []
    for i in range(N):
        m = 0
        if rule == 90:
            if i > 0:
                m |= 1 << (i - 1)
            if i < N - 1:
                m |= 1 << (i + 1)
        elif rule == 102:
            m |= 1 << i
            if i < N - 1:
                m |= 1 << (i + 1)
        elif rule == 170:
            if i < N - 1:
                m |= 1 << (i + 1)
        else:
            raise ValueError(f"unsupported rule {rule}")
        rows.append(m)
    return rows


def periodic_map_rows(N, rule, t):
    """Rows of ``F^t`` on a periodic ring of N cells."""
    return _matpow(periodic_step_rows(N, rule), t)


def open_map_rows_rule(N, rule, t):
    """Rows of ``F^t`` on an open interval of N cells with zero boundary."""
    return _matpow(open_step_rows(N, rule), t)


def map_rank(F_rows, N):
    return gf2.projection_dim(F_rows, (1 << N) - 1)


# ---------------------------------------------------------------------------
# Symbolic rank formulas
# ---------------------------------------------------------------------------


def periodic_shift_poly(rule, t):
    """Polynomial representative of ``h^t`` modulo units of x.

    Multiplying by a monomial does not change gcd with ``x^N + 1`` or the
    circulant rank.  For Rule 90 we use ``(x^2 + 1)^t = (x + 1)^{2t}``; for
    Rule 102 ``(x + 1)^t``; and for Rule 170 the unit polynomial 1.
    """
    if rule == 90:
        return poly_pow(0b11, 2 * t)
    if rule == 102:
        return poly_pow(0b11, t)
    if rule == 170:
        return 1
    raise ValueError(f"unsupported rule {rule}")


def periodic_rank_via_gcd(N, rule, t):
    """Symbolic rank ``N - deg gcd(h^t, x^N + 1)``."""
    h = periodic_shift_poly(rule, t)
    modulus = poly_x_n_plus_one(N)
    g = poly_gcd(h, modulus)
    return N - poly_deg(g)


def periodic_rank_closed_N3t(rule, t):
    """Closed form for periodic ring N = 3t at time t."""
    if rule in (90, 102):
        return 3 * t - (1 << v2(t))
    if rule == 170:
        return 3 * t
    raise ValueError(f"unsupported rule {rule}")


def path_charpoly(N):
    """Characteristic polynomial of the N-vertex path adjacency over GF(2)."""
    # p_0 = 1, p_1 = x, p_n = x p_{n-1} + p_{n-2}
    if N == 0:
        return 1
    if N == 1:
        return 0b10
    p_prev, p_cur = 1, 0b10
    for _ in range(2, N + 1):
        p_prev, p_cur = p_cur, (p_cur << 1) ^ p_prev
    return p_cur


def path_charpoly_x_valuation(N):
    """Closed form ``v_x(p_N(x)) = 2^{v2(N+1)} - 1``."""
    return (1 << v2(N + 1)) - 1


def open_rank_rule90(N, t):
    """Rank of A_N^t for path adjacency A_N over GF(2)."""
    return N - min(t, path_charpoly_x_valuation(N))


def open_rank_closed(N, rule, t):
    if rule == 90:
        return open_rank_rule90(N, t)
    if rule == 102:
        return N  # triangular matrix with unit diagonal
    if rule == 170:
        return max(N - t, 0)
    raise ValueError(f"unsupported rule {rule}")


# ---------------------------------------------------------------------------
# Graph-state stabilizer counts for linear maps
# ---------------------------------------------------------------------------


def graph_stabilizer_space(F_rows, N):
    """Stabilizer space of the graph tensor ``sum_x |x>|F x>``.

    Returns ``(L_basis, parties, n_qubits)`` where ``n_qubits = 2N`` and
    parties group input and output qubits of the three contiguous blocks of
    cells ``0..t-1``, ``t..2t-1``, ``2t..3t-1`` (requires ``N`` divisible by 3).
    """
    if N % 3 != 0:
        raise ValueError("N must be divisible by 3 for the tripartite block grouping")
    t = N // 3
    C_basis = linear_codes.graph_code_basis(F_rows, N)
    C_perp = gf2.nullspace(C_basis, 2 * N)
    n_qubits = 2 * N
    L_basis = gf2.rref_basis(list(C_basis) + [d << n_qubits for d in C_perp])
    parties = []
    for block in range(3):
        qs = []
        for cell in range(block * t, (block + 1) * t):
            qs.append(cell)        # input qubit x_cell
            qs.append(N + cell)    # output qubit y_cell
        parties.append(tuple(qs))
    return L_basis, tuple(parties), n_qubits


def graph_state_counts(F_rows, N):
    """Tripartite normal-form counts of the graph stabilizer state of F."""
    L_basis, parties, n_qubits = graph_stabilizer_space(F_rows, N)
    return stabilizer.tripartite_counts(L_basis, parties, n_qubits)


def periodic_graph_counts(N, t, rule):
    return graph_state_counts(periodic_map_rows(N, rule, t), N)


def open_graph_counts(N, t, rule):
    return graph_state_counts(open_map_rows_rule(N, rule, t), N)
