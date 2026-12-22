"""Exact tensor checks for tripartite boundary blocks and gluing.

All tensor entries, ranks, Gram characteristic polynomials, and 3-tangle
values are computed with exact integers/Fractions. No floating point is used
in this module.
"""

from fractions import Fraction
from itertools import product


def bit_tuples(n):
    return list(product((0, 1), repeat=n))


def tensor_from_amplitudes3(amplitudes):
    """Build a 3-party, one-bit-per-party tensor from 8 ordered amplitudes."""
    return {
        bits: amp
        for bits, amp in zip(bit_tuples(3), amplitudes)
        if amp != 0
    }


def flatten_matrix(tensor, n, party_indices):
    """Flatten a tensor into a full ambient matrix (party bits x rest bits)."""
    rest_indices = [i for i in range(n) if i not in party_indices]
    pkeys = bit_tuples(len(party_indices))
    rkeys = bit_tuples(len(rest_indices))
    pidx = {k: i for i, k in enumerate(pkeys)}
    ridx = {k: i for i, k in enumerate(rkeys)}
    matrix = [[0] * len(rkeys) for _ in range(len(pkeys))]
    for key, amp in tensor.items():
        pk = tuple(key[i] for i in party_indices)
        rk = tuple(key[i] for i in rest_indices)
        matrix[pidx[pk]][ridx[rk]] += amp
    return matrix


def rank_rational(matrix):
    """Exact rank over Q via Fraction Gaussian elimination."""
    if not matrix or not matrix[0]:
        return 0
    a = [[Fraction(x) for x in row] for row in matrix]
    n = len(a)
    m = len(a[0])
    row = 0
    for col in range(m):
        pivot = None
        for i in range(row, n):
            if a[i][col] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        inv = a[row][col]
        a[row] = [x / inv for x in a[row]]
        for i in range(n):
            if i != row and a[i][col] != 0:
                factor = a[i][col]
                a[i] = [a[i][j] - factor * a[row][j] for j in range(m)]
        row += 1
        if row == n:
            break
    return row


def charpoly_int_matrix(matrix):
    """Return [1, c1, ..., cn] for det(lambda I - A), over Fractions."""
    n = len(matrix)
    if n == 0:
        return (Fraction(1),)

    def matmul(x, y):
        return [
            [sum(x[i][k] * y[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)
        ]

    def trace(x):
        return sum(x[i][i] for i in range(n))

    a = [[Fraction(matrix[i][j]) for j in range(n)] for i in range(n)]
    b_prev = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    coeffs = [Fraction(1)]
    for k in range(1, n + 1):
        ab = matmul(a, b_prev)
        ck = -trace(ab) / k
        coeffs.append(ck)
        b_prev = [
            [ab[i][j] + (ck if i == j else 0) for j in range(n)]
            for i in range(n)
        ]
    return tuple(coeffs)


def party_cut_signature(tensor, n, party_indices):
    """Exact rank, norm squared, Gram characteristic polynomial, and size.

    The flattening uses fixed ambient dimensions 2^|party| by 2^|rest| so
    zero rows/columns and zero eigenvalues are recorded consistently.
    """
    matrix = flatten_matrix(tensor, n, party_indices)
    party_dim = len(matrix)
    rest_dim = len(matrix[0]) if matrix else 0
    gram = [
        [sum(matrix[i][k] * matrix[j][k] for k in range(rest_dim)) for j in range(party_dim)]
        for i in range(party_dim)
    ]
    norm2 = sum(a * a for a in tensor.values())
    return {
        "party_dim": party_dim,
        "rest_dim": rest_dim,
        "rank": rank_rational(matrix),
        "norm2": norm2,
        "gram_charpoly": charpoly_int_matrix(gram),
    }


def tripartite_summary(tensor, n=3, parties=None):
    if parties is None:
        parties = [[0], [1], [2]]
    return tuple(party_cut_signature(tensor, n, p) for p in parties)


def fast_summary3_amplitudes(amplitudes):
    """Integer-arithmetic summary for the exhaustive 3-party, 1-bit search.

    Each party cut has a 2x2 integer Gram matrix G = M M^T, so its exact
    characteristic polynomial is lambda^2 - trace(G) lambda + det(G).
    Returns, for each labeled party, (rank, norm2, trace, det).
    """
    norm2 = sum(a * a for a in amplitudes)
    basis = bit_tuples(3)
    out = []
    for party in range(3):
        rows = [[0] * 4 for _ in range(2)]
        for idx, bits in enumerate(basis):
            amp = amplitudes[idx]
            if amp == 0:
                continue
            other = bits[:party] + bits[party + 1:]
            col = (other[0] << 1) | other[1]
            rows[bits[party]][col] += amp
        g00 = sum(x * x for x in rows[0])
        g11 = sum(x * x for x in rows[1])
        g01 = sum(x * y for x, y in zip(rows[0], rows[1]))
        det = g00 * g11 - g01 * g01
        trace = g00 + g11
        if g00 == 0 or g11 == 0:
            rank = 1 if (g00 + g11) > 0 else 0
        else:
            rank = 2 if det > 0 else 1
        out.append((rank, norm2, trace, det))
    return tuple(out)


def tangle_raw_amplitudes(amplitudes):
    """Unnormalized 3-qubit hyperdeterminant-derived 3-tangle expression."""
    a000, a001, a010, a011, a100, a101, a110, a111 = amplitudes
    d1 = (
        a000 ** 2 * a111 ** 2
        + a001 ** 2 * a110 ** 2
        + a010 ** 2 * a101 ** 2
        + a100 ** 2 * a011 ** 2
    )
    d2 = (
        a000 * a001 * a110 * a111
        + a000 * a010 * a101 * a111
        + a000 * a100 * a011 * a111
        + a001 * a010 * a101 * a110
        + a001 * a100 * a011 * a110
        + a010 * a100 * a011 * a101
    )
    d3 = a000 * a011 * a101 * a110 + a001 * a010 * a100 * a111
    return 4 * abs(d1 - 2 * d2 + 4 * d3)


def tangle_normalized_amplitudes(amplitudes):
    norm2 = sum(a * a for a in amplitudes)
    if norm2 == 0:
        return Fraction(0)
    return Fraction(tangle_raw_amplitudes(amplitudes), norm2 * norm2)


def slocc_class3_amplitudes(amplitudes):
    """Classify the 3-qubit pure-state SLOCC type from ranks and zero tangle.

    For three qubits the SLOCC classes are product/biseparable (some local
    rank < 2), W (all local ranks 2, zero 3-tangle), and GHZ (nonzero
    3-tangle). The zero/nonzero tangle distinction is SLOCC-invariant.
    """
    ranks = [sig[0] for sig in fast_summary3_amplitudes(amplitudes)]
    if any(r < 2 for r in ranks):
        return "not_genuine_tripartite"
    if tangle_raw_amplitudes(amplitudes) == 0:
        return "W"
    return "GHZ"


def tensor_summary_json(tensor, n=3, parties=None):
    summary = tripartite_summary(tensor, n=n, parties=parties)
    return [
        {
            "party_dim": s["party_dim"],
            "rest_dim": s["rest_dim"],
            "rank": s["rank"],
            "norm2": s["norm2"],
            "gram_charpoly": [str(c) for c in s["gram_charpoly"]],
        }
        for s in summary
    ]


def neighbor_parity_3party():
    """Neighbor block N(C,D,E) supported on even parity C xor D xor E = 0."""
    return {
        (c, d, e): 1
        for c in (0, 1)
        for d in (0, 1)
        for e in (0, 1)
        if c == (d ^ e)
    }


def neighbor_copy_3party():
    """Control neighbor N(C,D,E) = delta_{E,C} with D free (a copy/fan-out)."""
    return {
        (c, d, e): 1
        for c in (0, 1)
        for d in (0, 1)
        for e in (0, 1)
        if e == c
    }


def glue_three_party_with_neighbor(tensor3, neighbor):
    """Contract the third party C of tensor3 with neighbor port C."""
    out = {}
    for (a, b, c), amp in tensor3.items():
        for (c2, d, e), namp in neighbor.items():
            if c != c2:
                continue
            key = (a, b, d, e)
            out[key] = out.get(key, 0) + amp * namp
    return {k: v for k, v in out.items() if v != 0}


def local_map_tensor(tensor, matrices):
    """Apply a local matrix per party to a tensor, with exact Fractions."""
    n = len(next(iter(tensor)))
    out = {}
    for bits, amp in tensor.items():
        for new_bits in bit_tuples(n):
            value = Fraction(amp)
            for i in range(n):
                value *= Fraction(matrices[i][new_bits[i]][bits[i]])
            if value != 0:
                out[new_bits] = out.get(new_bits, Fraction(0)) + value
    return {k: v for k, v in out.items() if v != 0}


def apply_matrix_on_party(neighbor, party_index, matrix):
    """Apply a 2x2 matrix on one port of a 3-party neighbor block."""
    out = {}
    for bits, amp in neighbor.items():
        for new_bit in (0, 1):
            value = Fraction(amp) * Fraction(matrix[new_bit][bits[party_index]])
            if value == 0:
                continue
            new_bits = list(bits)
            new_bits[party_index] = new_bit
            key = tuple(new_bits)
            out[key] = out.get(key, Fraction(0)) + value
    return {k: v for k, v in out.items() if v != 0}


def matrix_inverse_2x2(matrix):
    a, b = matrix[0]
    c, d = matrix[1]
    det = a * d - b * c
    return [
        [Fraction(d, det), Fraction(-b, det)],
        [Fraction(-c, det), Fraction(a, det)],
    ]


# --- Calibration graph tensors and tripartite stabilizer g -----------------

def graph_tensor_rule3(rule):
    """Six-bit graph tensor for one step of a radius-one rule on a 3-ring.

    Bit positions (x0,x1,x2,y0,y1,y2); parties are (x_i,y_i) for i=0,1,2.
    """
    tensor = {}
    for x in bit_tuples(3):
        y = []
        for i in range(3):
            l = x[(i - 1) % 3]
            c = x[i]
            h = x[(i + 1) % 3]
            y.append((rule >> (4 * l + 2 * c + h)) & 1)
        key = x + tuple(y)
        tensor[key] = 1
    return tensor


GRAPH_PARTIES = [[0, 3], [1, 4], [2, 5]]


def summary_graph_rule3(rule):
    tensor = graph_tensor_rule3(rule)
    return tripartite_summary(tensor, n=6, parties=GRAPH_PARTIES)


def _gf2_rank(rows, nbits):
    basis = {}
    for row in rows:
        x = row
        while x:
            bit = x.bit_length() - 1
            if bit in basis:
                x ^= basis[bit]
            else:
                basis[bit] = x
                break
    return len(basis)


def _gf2_nullspace(rows_in, ncols):
    rows = [r for r in rows_in]
    piv_cols = []
    row = 0
    for col in range(ncols):
        pivot = None
        for i in range(row, len(rows)):
            if (rows[i] >> col) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[row], rows[pivot] = rows[pivot], rows[row]
        for i in range(len(rows)):
            if i != row and ((rows[i] >> col) & 1):
                rows[i] ^= rows[row]
        piv_cols.append(col)
        row += 1
        if row == len(rows):
            break
    free = [c for c in range(ncols) if c not in piv_cols]
    basis = []
    for f in free:
        vec = 1 << f
        for i, col in enumerate(piv_cols):
            if (rows[i] >> f) & 1:
                vec |= 1 << col
        basis.append(vec)
    return basis


def graph_tensor_g3(rule):
    """Return (g, [s_A, s_B, s_C]) for a 3-party, 6-qubit graph tensor.

    Uses the binary stabilizer generator space L (ignoring phases) and
    g = dim L - dim(L_hatA + L_hatB + L_hatC), with s_i = log2 Schmidt rank.
    Scope: only the 3-site graph tensors in this module.
    """
    n = 6
    tensor = graph_tensor_rule3(rule)
    code = []
    for key in tensor:
        vec = 0
        for j, bit in enumerate(key):
            if bit:
                vec |= 1 << j
        code.append(vec)
    basis_c = {}
    for vec in code:
        x = vec
        while x:
            bit = x.bit_length() - 1
            if bit in basis_c:
                x ^= basis_c[bit]
            else:
                basis_c[bit] = x
                break
    basis_c = list(basis_c.values())
    k = len(basis_c)
    h_perp = _gf2_nullspace(basis_c, n)
    generators = [(c, 0) for c in basis_c] + [(0, h) for h in h_perp]
    dim_l = _gf2_rank([x | (z << n) for x, z in generators], 2 * n)
    # Build an independent basis of L.
    l_basis = []
    for vec in generators:
        if _gf2_rank([x | (z << n) for x, z in l_basis + [vec]], 2 * n) > len(l_basis):
            l_basis.append(vec)
    parties = GRAPH_PARTIES
    sum_rows = []
    for party in parties:
        mask = 0
        for bit in party:
            mask |= 1 << bit
        for coeffs in range(1 << len(l_basis)):
            vx = vz = 0
            for i, (x, z) in enumerate(l_basis):
                if (coeffs >> i) & 1:
                    vx ^= x
                    vz ^= z
            if (vx & mask) == 0 and (vz & mask) == 0:
                sum_rows.append(vx | (vz << n))
    dim_sum = _gf2_rank(sum_rows, 2 * n)
    g = dim_l - dim_sum
    # s_i = dim proj_party C + dim proj_rest C - k
    s_values = []
    for party in parties:
        rest_bits = [b for b in range(n) if b not in party]
        proj_party = [vec & sum(1 << b for b in party) for vec in basis_c]
        proj_rest = [vec & sum(1 << b for b in rest_bits) for vec in basis_c]
        d_u = _gf2_rank(proj_party, n)
        d_v = _gf2_rank(proj_rest, n)
        s_values.append(d_u + d_v - k)
    return g, s_values
