"""Exact entanglement geometry for finite QCA circuits and boundary transducers.

Arithmetic conventions
---------------------
* GF(2) linear algebra uses packed Python integers (bit ``i`` is coordinate
  ``i``); elimination is exact over GF(2).
* Rational amplitudes are exact ``fractions.Fraction`` values.  Schmidt ranks
  are exact ranks over Q computed by gcd-normalised integer elimination on
  integer-scaled matrices.  Flat Schmidt spectra are certified by the exact
  integer identity ``rank * G^2 = (sum A^2) * G`` on the Gram matrix ``G=A A^T``.
* Stabilizer entropies are exact integers from the GF(2) Lagrangian stabilizer
  space: ``S(A) = |A| - dim L_A`` where ``L_A`` is the subgroup supported only
  on A.
* Entropy values are reported in bits.  A flat Schmidt spectrum with rank r has
  exact entropy ``log2(r)``; no floating-point number is needed for the
  area-law inequalities reported here.  Numeric bounds derived from exact
  purity are supporting evidence only.

CA/QCA conventions
-------------------
* Classical rule convention: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``;
  linear part ``(a,b,c)`` means ``y_i = a*x_{i-1} + b*x_i + c*x_{i+1}`` over
  GF(2).
* A one-layer qubit circuit gate acts on a declared tuple of qubit sites; all
  gates in a layer must be disjoint.  Open-chain, even-ring and 2D-patch
  brickwork layers are declared explicitly below.
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd, log2

# ---------------------------------------------------------------------------
# GF(2) linear algebra (packed integers)
# ---------------------------------------------------------------------------


def gf2_echelon_basis(rows):
    pivots = {}
    for row in rows:
        x = int(row)
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def gf2_rank(rows):
    return len(gf2_echelon_basis(rows))


def gf2_nullspace(rows, ncols):
    """Basis of ``{x in GF(2)^ncols : r . x = 0 for every packed row r}``."""
    mat = [int(r) for r in rows if r]
    pivots = []
    r = 0
    m = len(mat)
    for col in range(ncols):
        sel = None
        for i in range(r, m):
            if (mat[i] >> col) & 1:
                sel = i
                break
        if sel is None:
            continue
        mat[r], mat[sel] = mat[sel], mat[r]
        for i in range(m):
            if i != r and ((mat[i] >> col) & 1):
                mat[i] ^= mat[r]
        pivots.append(col)
        r += 1
        if r == m:
            break
    mat = mat[:r]
    pivot_set = set(pivots)
    out = []
    for free in range(ncols):
        if free in pivot_set:
            continue
        v = 1 << free
        for j, p in enumerate(pivots):
            if (mat[j] >> free) & 1:
                v |= 1 << p
        out.append(v)
    return out


def gf2_kernel_on_coords(basis, zero_mask):
    """Elements of rowspace ``basis`` vanishing on the coordinates in ``zero_mask``."""
    basis = tuple(basis)
    d = len(basis)
    if d == 0:
        return ()
    eqs = []
    m = zero_mask
    while m:
        lsb = m & -m
        coord = lsb.bit_length() - 1
        coeff = 0
        for i, row in enumerate(basis):
            if (row >> coord) & 1:
                coeff |= 1 << i
        if coeff:
            eqs.append(coeff)
        m ^= lsb
    if not eqs:
        return gf2_echelon_basis(basis)
    out = []
    for coeff in gf2_nullspace(eqs, d):
        v = 0
        x = coeff
        while x:
            lsb = x & -x
            i = lsb.bit_length() - 1
            v ^= basis[i]
            x ^= lsb
        out.append(v)
    return gf2_echelon_basis(out)


def gf2_projection_dim(basis, mask):
    return gf2_rank([row & mask for row in basis])


def code_connectivity(basis, mask, ncols):
    """Matroid connectivity lambda(U) = r(U)+r(E\\U)-r(E) of a binary code."""
    basis = tuple(basis)
    full = (1 << ncols) - 1
    k = gf2_rank(basis)
    a = gf2_projection_dim(basis, mask)
    b = gf2_projection_dim(basis, full ^ mask)
    return a + b - k


def graph_code_basis(map_rows, n):
    """Basis of ``C = {(x, M x)}`` in GF(2)^{2n}; ``map_rows[i]`` is M e_i."""
    if len(map_rows) != n:
        raise ValueError("map_rows must have length n")
    basis = []
    for i in range(n):
        v = (1 << i) | (int(map_rows[i]) << n)
        basis.append(v)
    return tuple(gf2_echelon_basis(basis))


def code_words(basis, cap_dim=14):
    basis = tuple(basis)
    if len(basis) > cap_dim:
        raise ValueError("code too large for word enumeration")
    words = [0]
    for r in basis:
        words += [w ^ r for w in words]
    return words


def code_flattening_support_data(basis, mask, ncols):
    """Exact support flattening data for a small binary linear code."""
    basis = tuple(basis)
    full = (1 << ncols) - 1
    k = gf2_rank(basis)
    a = gf2_projection_dim(basis, mask)
    b = gf2_projection_dim(basis, full ^ mask)
    lam = a + b - k
    words = code_words(basis)
    vmask = full ^ mask
    v_patterns = sorted({w & vmask for w in words})
    vidx = {v: i for i, v in enumerate(v_patterns)}
    row_support = {}
    for w in words:
        row_support.setdefault(w & mask, set()).add(w & vmask)
    u_patterns = sorted(row_support)
    int_rows = []
    for u in u_patterns:
        bits = 0
        for v in row_support[u]:
            bits |= 1 << vidx[v]
        int_rows.append([(bits >> j) & 1 for j in range(len(v_patterns))])
    return {
        "k": k,
        "a": a,
        "b": b,
        "lambda": lam,
        "num_rows": len(u_patterns),
        "num_cols": len(v_patterns),
        "matrix": int_rows,
        "distinct_rows": len({tuple(r) for r in int_rows}),
    }


# ---------------------------------------------------------------------------
# Exact rational linear algebra and Schmidt data
# ---------------------------------------------------------------------------


def _lcm(a, b):
    return a * b // gcd(a, b) if a and b else max(a, b)


def integerize_rows(rows):
    """Scale a rational matrix to an integer matrix; return (int_rows, scale)."""
    rows = [[Fraction(x) for x in row] for row in rows]
    scale = 1
    for row in rows:
        for x in row:
            scale = _lcm(scale, x.denominator)
    int_rows = [[int(x * scale) for x in row] for row in rows]
    return int_rows, scale


def integer_rank_exact(mat, ncols=None):
    """Exact rank over Q of an integer matrix by integer row operations.

    Uses gcd-normalised integer elimination, which preserves the row space over
    Q exactly and avoids rational pivots.
    """
    if not mat:
        return 0
    rows = [list(r) for r in mat]
    m = len(rows)
    n = len(rows[0]) if ncols is None else ncols
    rank = 0
    for col in range(n):
        sel = None
        for i in range(rank, m):
            if rows[i][col]:
                sel = i
                break
        if sel is None:
            continue
        rows[rank], rows[sel] = rows[sel], rows[rank]
        pivot_row = rows[rank]
        pv = pivot_row[col]
        for i in range(rank + 1, m):
            rowi = rows[i]
            factor = rowi[col]
            if factor == 0:
                continue
            g = gcd(abs(pv), abs(factor))
            mul_i = pv // g
            mul_p = factor // g
            new_row = [
                rowi[j] * mul_i - pivot_row[j] * mul_p
                for j in range(n)
            ]
            row_gcd = 0
            for v in new_row:
                row_gcd = gcd(row_gcd, abs(v))
            if row_gcd > 1:
                new_row = [v // row_gcd for v in new_row]
            rows[i] = new_row
        rank += 1
        if rank == m:
            break
    return rank


def fraction_str(x):
    x = Fraction(x)
    return f"{x.numerator}/{x.denominator}"


def schmidt_data(psi, dim_a, dim_b):
    """Exact Schmidt rank/purity/flat-spectrum certificate of a rational vector.

    ``psi`` is indexed ``a * dim_b + b``.  The state need not be normalised;
    purity and flatness are scale invariant.
    """
    if len(psi) != dim_a * dim_b:
        raise ValueError("vector length does not match dim_a*dim_b")
    mat = [[Fraction(psi[a * dim_b + b]) for b in range(dim_b)] for a in range(dim_a)]
    return schmidt_data_from_matrix(mat)


def schmidt_data_from_matrix(mat):
    dim_a = len(mat)
    dim_b = len(mat[0]) if dim_a else 0
    if dim_a == 0 or dim_b == 0:
        return {"dim_a": dim_a, "dim_b": dim_b, "rank": 0}
    int_mat, _ = integerize_rows(mat)
    rank = integer_rank_exact(int_mat, dim_b)
    norm2 = sum(x * x for row in int_mat for x in row)
    if norm2 == 0:
        return {"dim_a": dim_a, "dim_b": dim_b, "rank": 0}
    # Gram G = A A^T (integers).
    gram = [[0] * dim_a for _ in range(dim_a)]
    for i in range(dim_a):
        ri = int_mat[i]
        for j in range(i, dim_a):
            rj = int_mat[j]
            s = 0
            for k in range(dim_b):
                s += ri[k] * rj[k]
            gram[i][j] = s
            gram[j][i] = s
    # Purity numerator: sum_{ij} G_ij^2; purity = numerator / norm2^2.
    purity_num = sum(v * v for row in gram for v in row)
    purity = Fraction(purity_num, norm2 * norm2)
    # Flatness: rank * G^2 == norm2 * G.
    flat = True
    for i in range(dim_a):
        for j in range(dim_a):
            s = 0
            for k in range(dim_a):
                s += gram[i][k] * gram[k][j]
            if rank * s != norm2 * gram[i][j]:
                flat = False
                break
        if not flat:
            break
    out = {
        "dim_a": dim_a,
        "dim_b": dim_b,
        "rank": rank,
        "rank_is_power_of_two": bool(rank > 0 and (rank & (rank - 1)) == 0),
        "flat_spectrum": flat,
        "purity": fraction_str(purity),
        "norm2": fraction_str(Fraction(norm2, 1)),
        # If flat, S = log2(rank); ``exact_entropy_log2_arg`` records rank.
        "exact_entropy_log2_arg": rank if flat else None,
        "exact_entropy_bits_int": (
            rank.bit_length() - 1
            if flat and rank > 0 and (rank & (rank - 1)) == 0
            else None
        ),
    }
    if not flat:
        # Supporting numerical bracket only; exact rank and purity are exact.
        p = float(purity)
        out["entropy_lower_renyi2_bits_num"] = f"{-log2(p):.6f}"
        out["entropy_upper_rank_bits_num"] = f"{log2(rank):.6f}"
    return out


def _compress_bits(x, mask):
    out = 0
    pos = 0
    m = mask
    while m:
        lsb = m & -m
        q = lsb.bit_length() - 1
        if (x >> q) & 1:
            out |= 1 << pos
        pos += 1
        m ^= lsb
    return out


def split_state_vector(psi, n, mask):
    """Reshape an n-qubit vector into (dimA, dimB) by qubit mask."""
    full = (1 << n) - 1
    comp = full ^ mask
    n_a = mask.bit_count()
    n_b = comp.bit_count()
    dim_a, dim_b = 1 << n_a, 1 << n_b
    out = [Fraction(0)] * (dim_a * dim_b)
    for x, amp in enumerate(psi):
        if amp:
            a = _compress_bits(x, mask)
            b = _compress_bits(x, comp)
            out[a * dim_b + b] = Fraction(amp)
    return out, dim_a, dim_b


def state_entropy_data(psi, n, mask):
    flat, dim_a, dim_b = split_state_vector(psi, n, mask)
    data = schmidt_data(flat, dim_a, dim_b)
    data["mask"] = mask
    data["n_a"] = mask.bit_count()
    data["n_b"] = n - mask.bit_count()
    data["wire_bound_bits"] = min(mask.bit_count(), n - mask.bit_count())
    return data


# ---------------------------------------------------------------------------
# Stabilizer formalism over GF(2)
# ---------------------------------------------------------------------------
# Packed Pauli on m qubits: X bits 0..m-1, Z bits m..2m-1; phases ignored.


def pauli_pack(m, x, z):
    return (int(x) & ((1 << m) - 1)) | (int(z) << m)


def pauli_unpack(p, m):
    return p & ((1 << m) - 1), p >> m


def pauli_support(p, m):
    x, z = pauli_unpack(p, m)
    s = x | z
    return tuple(q for q in range(m) if (s >> q) & 1)


def party_pauli_mask(qubits, m):
    mask = 0
    for q in qubits:
        mask |= 1 << q
        mask |= 1 << (m + q)
    return mask


def clifford_conjugate_pauli(p, m, gate):
    """Conjugate a packed Pauli by one Clifford gate (phases ignored)."""
    x, z = pauli_unpack(p, m)
    name = gate[0]
    if name == "I":
        pass
    elif name == "H":
        q = gate[1]
        xb = (x >> q) & 1
        zb = (z >> q) & 1
        if xb != zb:
            x ^= 1 << q
            z ^= 1 << q
    elif name == "S":
        q = gate[1]
        xb = (x >> q) & 1
        if xb:
            z ^= 1 << q
    elif name == "X":
        pass
    elif name == "Z":
        pass
    elif name == "CNOT":
        c, t = gate[1], gate[2]
        if (x >> c) & 1:
            x ^= 1 << t
        if (z >> t) & 1:
            z ^= 1 << c
    elif name == "CZ":
        c, t = gate[1], gate[2]
        if (x >> c) & 1:
            z ^= 1 << t
        if (x >> t) & 1:
            z ^= 1 << c
    elif name == "SWAP":
        a, b = gate[1], gate[2]
        xa, xb = (x >> a) & 1, (x >> b) & 1
        za, zb = (z >> a) & 1, (z >> b) & 1
        if xa != xb:
            x ^= (1 << a) | (1 << b)
        if za != zb:
            z ^= (1 << a) | (1 << b)
    else:
        raise ValueError(f"unknown Clifford gate {name}")
    return pauli_pack(m, x, z)


def stabilizer_entropy_from_generators(L_basis, m, party_qubits):
    """Exact stabilizer entropy (bits) of a pure stabilizer state on m qubits."""
    party_set = sorted(party_qubits)
    party_mask = party_pauli_mask(party_set, m)
    full_pauli = (1 << (2 * m)) - 1
    local = gf2_kernel_on_coords(tuple(L_basis), full_pauli ^ party_mask)
    return len(party_set) - len(local), len(local)


def clifford_state_stabilizer(n, gates):
    """Lagrangian stabilizer of U|0...0> for a Clifford gate list."""
    m = n
    basis = [pauli_pack(m, 0, 1 << q) for q in range(n)]  # Z_q generators
    for gate in gates:
        basis = [clifford_conjugate_pauli(p, m, gate) for p in basis]
    basis = list(gf2_echelon_basis(basis))
    return basis


def clifford_state_entropy(n, gates, party_mask):
    L = clifford_state_stabilizer(n, gates)
    party = [q for q in range(n) if (party_mask >> q) & 1]
    s, local_dim = stabilizer_entropy_from_generators(L, n, party)
    return {
        "entropy_bits": s,
        "local_stabilizer_dim": local_dim,
        "schmidt_rank": 1 << s,
        "flat_spectrum": True,
    }


def clifford_choi_stabilizer(n, gates):
    """Lagrangian stabilizer of |U>> on 2n qubits (input qubits then output)."""
    m = 2 * n
    basis = []
    for q in range(n):
        iq, oq = q, n + q
        basis.append(pauli_pack(m, (1 << iq) | (1 << oq), 0))
        basis.append(pauli_pack(m, 0, (1 << iq) | (1 << oq)))
    for gate in gates:
        shifted = _shift_gate_output(gate, n)
        basis = [clifford_conjugate_pauli(p, m, shifted) for p in basis]
    return list(gf2_echelon_basis(basis))


def _shift_gate_output(gate, n):
    name = gate[0]
    if name in ("H", "S", "X", "Z"):
        return (name, gate[1] + n)
    if name in ("CNOT", "CZ", "SWAP"):
        return (name, gate[1] + n, gate[2] + n)
    raise ValueError(f"unknown gate {name}")


def clifford_choi_operator_entropy(n, gates, a_qubits):
    """Exact operator entanglement (bits) of a Clifford unitary across A|B."""
    L = clifford_choi_stabilizer(n, gates)
    m = 2 * n
    a_list = sorted(a_qubits)
    party = a_list + [n + q for q in a_list]
    s, local_dim = stabilizer_entropy_from_generators(L, m, party)
    return {
        "operator_entropy_bits": s,
        "operator_schmidt_rank": 1 << s,
        "local_stabilizer_dim": local_dim,
        "flat_spectrum": True,
    }


def conjugate_pauli_string(n, gates, pauli):
    """Apply Clifford gates chronologically to a packed Pauli string."""
    p = pauli
    for gate in gates:
        p = clifford_conjugate_pauli(p, n, gate)
    return p


# ---------------------------------------------------------------------------
# Exact gate matrices (real rational orthogonal matrices; entries in Q)
# ---------------------------------------------------------------------------


def _mat_mul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[Fraction(0)] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            if A[i][t]:
                for j in range(m):
                    out[i][j] += A[i][t] * B[t][j]
    return out


def _mat_transpose(A):
    return [list(row) for row in zip(*A)]


def _op_schmidt_rank_matrix(U, local_dims):
    """Exact operator Schmidt rank of a matrix across a bipartition of dims."""
    dim_a, dim_b = local_dims
    dim = dim_a * dim_b
    if len(U) != dim or len(U[0]) != dim:
        raise ValueError("matrix size mismatch")
    # rows: (a_in, a_out), cols: (b_in, b_out)
    resh = [[Fraction(0)] * (dim_b * dim_b) for _ in range(dim_a * dim_a)]
    for bi in range(dim_b):
        for bo in range(dim_b):
            col = bi * dim_b + bo
            for ai in range(dim_a):
                for ao in range(dim_a):
                    in_idx = ai * dim_b + bi
                    out_idx = ao * dim_b + bo
                    resh[ai * dim_a + ao][col] = Fraction(U[out_idx][in_idx])
    int_mat, _ = integerize_rows(resh)
    return integer_rank_exact(int_mat, dim_b * dim_b)


def _identity(n):
    return [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]


def _gate_matrix_from_map(k, mapping):
    """Build a 2^k x 2^k deterministic matrix from local index mapping."""
    dim = 1 << k
    M = [[Fraction(0)] * dim for _ in range(dim)]
    for col in range(dim):
        M[mapping[col]][col] = Fraction(1)
    return M


CNOT_MATRIX = _gate_matrix_from_map(
    2, [((idx & 1) + 2 * (((idx >> 1) & 1) ^ (idx & 1)))
        for idx in range(4)]
)
# CNOT local index = control_bit + 2*target_bit (control is bit 0).
SWAP_MATRIX = _gate_matrix_from_map(
    2, [((idx >> 1) & 1) + 2 * (idx & 1) for idx in range(4)]
)
CZ_MATRIX = [
    [Fraction(v) for v in row]
    for row in (
        (1, 0, 0, 0),
        (0, 1, 0, 0),
        (0, 0, 1, 0),
        (0, 0, 0, -1),
    )
]
I2_MATRIX = _identity(2)
X_MATRIX = _gate_matrix_from_map(1, [1, 0])
R1_MATRIX = [
    [Fraction(3, 5), Fraction(4, 5)],
    [Fraction(-4, 5), Fraction(3, 5)],
]
R2_MATRIX = [
    [Fraction(5, 13), Fraction(12, 13)],
    [Fraction(-12, 13), Fraction(5, 13)],
]


def _givens4(i, j, c, s):
    M = _identity(4)
    c, s = Fraction(c), Fraction(s)
    M[i][i] = c
    M[i][j] = s
    M[j][i] = -s
    M[j][j] = c
    return M


def _build_dense2():
    G = _identity(4)
    for (i, j, c, s) in (
        (0, 1, Fraction(3, 5), Fraction(4, 5)),
        (1, 2, Fraction(5, 13), Fraction(12, 13)),
        (2, 3, Fraction(3, 5), Fraction(4, 5)),
        (0, 2, Fraction(5, 13), Fraction(12, 13)),
        (1, 3, Fraction(3, 5), Fraction(4, 5)),
        (0, 3, Fraction(5, 13), Fraction(12, 13)),
    ):
        G = _mat_mul(_givens4(i, j, c, s), G)
    return G


# Dense non-Clifford rational orthogonal two-qubit gate (all entries nonzero).
DENSE2_MATRIX = _build_dense2()


# ---------------------------------------------------------------------------
# Circuit simulation helpers (exact rational statevectors)
# ---------------------------------------------------------------------------


def apply_gate_to_statevector(vec, n, qubits, matrix):
    """Apply a 2^k x 2^k matrix to the declared qubits of an n-qubit vector."""
    k = len(qubits)
    dim = 1 << k
    out = [Fraction(0)] * (1 << n)
    bit_positions = list(qubits)
    for x, amp in enumerate(vec):
        if amp == 0:
            continue
        local_in = 0
        for i, q in enumerate(bit_positions):
            if (x >> q) & 1:
                local_in |= 1 << i
        base = x
        for i, q in enumerate(bit_positions):
            if (x >> q) & 1:
                base ^= 1 << q
        for local_out in range(dim):
            coeff = matrix[local_out][local_in]
            if coeff:
                y = base
                for i, q in enumerate(bit_positions):
                    if (local_out >> i) & 1:
                        y |= 1 << q
                out[y] += amp * coeff
    return out


def simulate_state_q(n, gates):
    vec = [Fraction(0)] * (1 << n)
    vec[0] = Fraction(1)
    for qubits, matrix in gates:
        vec = apply_gate_to_statevector(vec, n, qubits, matrix)
    return vec


def simulate_choi_q(n, gates):
    """Exact rational Choi vector of an n-qubit unitary on 2n qubits."""
    vec = [Fraction(0)] * (1 << (2 * n))
    for x in range(1 << n):
        vec[x | (x << n)] = Fraction(1)
    for qubits, matrix in gates:
        shifted = tuple(n + q for q in qubits)
        vec = apply_gate_to_statevector(vec, 2 * n, shifted, matrix)
    return vec


def operator_entanglement_q(n, gates, a_qubits):
    """Exact rational operator entanglement data of an n-qubit dense circuit."""
    vec = simulate_choi_q(n, gates)
    mask = 0
    for q in a_qubits:
        mask |= 1 << q
        mask |= 1 << (n + q)
    return state_entropy_data(vec, 2 * n, mask)


def operator_entanglement_matrix_q(U, dim_a, dim_b):
    """Exact operator Schmidt data of a bipartite matrix across dim_a|dim_b."""
    dim = dim_a * dim_b
    if len(U) != dim or len(U[0]) != dim:
        raise ValueError("matrix size mismatch")
    resh = [[Fraction(0)] * (dim_b * dim_b) for _ in range(dim_a * dim_a)]
    for bi in range(dim_b):
        for bo in range(dim_b):
            col = bi * dim_b + bo
            for ai in range(dim_a):
                for ao in range(dim_a):
                    in_idx = ai * dim_b + bi
                    out_idx = ao * dim_b + bo
                    resh[ai * dim_a + ao][col] = Fraction(U[out_idx][in_idx])
    return schmidt_data_from_matrix(resh)


def state_entanglement_q(n, gates, mask):
    return state_entropy_data(simulate_state_q(n, gates), n, mask)


# ---------------------------------------------------------------------------
# Declared circuits and layers
# ---------------------------------------------------------------------------


def brickwork_edges_open(n):
    even = [(i, i + 1) for i in range(0, n - 1, 2)]
    odd = [(i, i + 1) for i in range(1, n - 1, 2)]
    return [even, odd]


def brickwork_edges_ring_even(n):
    if n % 2:
        raise ValueError("even ring required for a two-coloring of ring edges")
    even = [(i, i + 1) for i in range(0, n, 2)]
    odd = [(i, (i + 1) % n) for i in range(1, n, 2)]
    return [even, odd]


def brickwork_edges_patch(rows, cols):
    """2D grid nearest-neighbor edges split into four disjoint matchings."""
    def idx(r, c):
        return r * cols + c

    horiz_even = [(idx(r, c), idx(r, c + 1)) for r in range(rows) for c in range(0, cols - 1, 2)]
    horiz_odd = [(idx(r, c), idx(r, c + 1)) for r in range(rows) for c in range(1, cols - 1, 2)]
    vert = [(idx(r, c), idx(r + 1, c)) for r in range(rows - 1) for c in range(cols)]
    # Two vertical matchings by row parity.
    vert0 = [e for e in vert if (e[0] // cols) % 2 == 0]
    vert1 = [e for e in vert if (e[0] // cols) % 2 == 1]
    return [horiz_even, vert0, horiz_odd, vert1]


def clifford_brickwork_circuit(n, edges_layers, depth):
    """Chronological Clifford gate list for declared brickwork edges.

    Each layer first applies a Hadamard to every site (all single-qubit gates
    are mutually disjoint), then applies CZ on every edge of the matching
    ``edges_layers[t % len(edges_layers)]``.  Edges in one matching must be
    disjoint; overlapping gates are rejected.
    """
    gates = []
    for t in range(depth):
        for q in range(n):
            gates.append(("H", q))
        edges = edges_layers[t % len(edges_layers)]
        used = set()
        for a, b in edges:
            if a in used or b in used:
                raise ValueError("edges in a layer must be disjoint")
            used.add(a)
            used.add(b)
            gates.append(("CZ", a, b))
    return gates


def dense_brickwork_circuit(n, edges_layers, depth, gate_matrix=None):
    """Chronological dense rational circuit on declared brickwork edges."""
    if gate_matrix is None:
        gate_matrix = DENSE2_MATRIX
    gates = []
    for t in range(depth):
        edges = edges_layers[t % len(edges_layers)]
        used = set()
        for a, b in edges:
            if a in used or b in used:
                raise ValueError("edges in a layer must be disjoint")
            used.add(a)
            used.add(b)
            gates.append(((a, b), gate_matrix))
        # Single-qubit rational rotations on all sites after each edge layer.
        single = R1_MATRIX if t % 2 == 0 else R2_MATRIX
        for q in range(n):
            gates.append(((q,), single))
    return gates


def dense_circuit_gate_qubits(gates):
    return [qubits for qubits, _ in gates]


# ---------------------------------------------------------------------------
# Static linear-support states and graph states
# ---------------------------------------------------------------------------


def linear_map_graph_state_entropy(F_rows, n, mask):
    """Exact entropy (bits) of |F> = sum_x |x>|Fx> across a coordinate cut."""
    basis = graph_code_basis(F_rows, n)
    ncols = 2 * n
    lam = code_connectivity(basis, mask, ncols)
    return {
        "entropy_bits": lam,
        "schmidt_rank": 1 << lam,
        "flat_spectrum": True,
        "basis_dim": len(basis),
    }


# ---------------------------------------------------------------------------
# Additive CA / Round-9 boundary-transducer bridge
# ---------------------------------------------------------------------------


def affine_parts(rule):
    """Return ((a,b,c), e) if rule is affine over GF(2), else None."""
    def f(l, c, h):
        return (rule >> (4 * l + 2 * c + h)) & 1

    e = f(0, 0, 0)
    a, b, c = f(1, 0, 0) ^ e, f(0, 1, 0) ^ e, f(0, 0, 1) ^ e
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                if f(l, cc, h) != (e ^ ((a & l) ^ (b & cc) ^ (c & h))):
                    return None
    return (a, b, c), e


def affine_rules():
    out = []
    for r in range(256):
        p = affine_parts(r)
        if p is not None:
            out.append((r, p[0], p[1]))
    return out


def ca_matrix_A(a, b, c, w):
    A = [[0] * w for _ in range(w)]
    for i in range(w):
        if b:
            A[i][i] ^= 1
        if a and i > 0:
            A[i][i - 1] ^= 1
        if c and i + 1 < w:
            A[i][i + 1] ^= 1
    return A


def _row_mul(v, A):
    w = len(v)
    out = [0] * w
    for i, vi in enumerate(v):
        if vi:
            for j in range(w):
                out[j] ^= v[i] & A[i][j]
    return out


def observability_rows(a, b, c, w, T):
    """Row functionals e_0^T A^t and e_{w-1}^T A^t for t=0..T (packed ints)."""
    A = ca_matrix_A(a, b, c, w)
    gens = []
    e0 = [0] * w
    e0[0] = 1
    gens.append(e0)
    if w > 1:
        el = [0] * w
        el[-1] = 1
        gens.append(el)
    cur = gens
    rows = []
    for t in range(T + 1):
        for v in cur:
            packed = 0
            for i, bit in enumerate(v):
                if bit:
                    packed |= 1 << i
            rows.append(packed)
        if t < T:
            cur = [_row_mul(v, A) for v in cur]
    return rows


def observability_rank_exact(a, b, c, w, T):
    return gf2_rank(observability_rows(a, b, c, w, T))


def formula_rank(a, b, c, w, T):
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    if a == 0 and c == 0:
        return min(w, 1 if w == 1 else 2)
    if a != c:
        return min(w, T + 2)
    return min(w, 2 * T + 2)


def structural_cone_width(w, T):
    """Number of initial block sites inside the two-sided structural cone."""
    return min(w, 2 * (T + 1))


def boundary_graph_code_basis(a, b, c, w, T):
    """Basis of C_O = {(x, O x)} for the boundary-observation map O."""
    rows = observability_rows(a, b, c, w, T)
    n_out = len(rows)
    basis = []
    for i in range(w):
        v = 1 << i
        for j, row in enumerate(rows):
            if (row >> i) & 1:
                v |= 1 << (w + j)
        basis.append(v)
    return tuple(gf2_echelon_basis(basis)), n_out


def boundary_graph_entropy(a, b, c, w, T):
    basis, n_out = boundary_graph_code_basis(a, b, c, w, T)
    ncols = w + n_out
    mask_input = (1 << w) - 1
    lam = code_connectivity(basis, mask_input, ncols)
    rank_map = gf2_rank(observability_rows(a, b, c, w, T))
    return {
        "entropy_bits": lam,
        "schmidt_rank": 1 << lam,
        "map_rank": rank_map,
        "basis_dim": len(basis),
        "n_input_coords": w,
        "n_output_coords": n_out,
        "flat_spectrum": True,
        "entropy_equals_map_rank": bool(lam == rank_map),
    }


def exact_influence_columns(a, b, c, w, T):
    """Set of initial sites with nonzero exact influence on boundary outputs."""
    rows = observability_rows(a, b, c, w, T)
    cols = []
    for i in range(w):
        if any((row >> i) & 1 for row in rows):
            cols.append(i)
    return cols


def ca_evolve_map_rows(rule, n, T, ring=True):
    """Matrix rows of the T-step GF(2) map for an affine rule on n cells."""
    parts = affine_parts(rule)
    if parts is None:
        raise ValueError("rule is not affine")
    (a, b, c), _ = parts
    # Track image of each unit basis vector through T steps.
    rows = []
    for start in range(n):
        state = [0] * n
        state[start] = 1
        for _ in range(T):
            nxt = [0] * n
            for i in range(n):
                if ring:
                    left = state[(i - 1) % n]
                    right = state[(i + 1) % n]
                else:
                    left = state[i - 1] if i > 0 else 0
                    right = state[i + 1] if i + 1 < n else 0
                val = 0
                if a:
                    val ^= left
                if b:
                    val ^= state[i]
                if c:
                    val ^= right
                nxt[i] = val
            state = nxt
        packed = 0
        for i, bit in enumerate(state):
            if bit:
                packed |= 1 << i
        rows.append(packed)
    return rows


# ---------------------------------------------------------------------------
# State/operator MPO bond dimensions and cone checks
# ---------------------------------------------------------------------------


def state_prefix_bond_dimensions_q(psi, n):
    """Exact flattening ranks across open-chain prefix cuts k=1..n-1."""
    out = []
    for k in range(1, n):
        mask = (1 << k) - 1
        flat, dim_a, dim_b = split_state_vector(psi, n, mask)
        data = schmidt_data(flat, dim_a, dim_b)
        out.append({
            "cut": k,
            "rank": data["rank"],
            "flat_spectrum": data["flat_spectrum"],
            "rank_is_power_of_two": data["rank_is_power_of_two"],
        })
    return out


def operator_prefix_bond_dimensions_clifford(n, gates):
    """Exact operator MPO bond dimensions (Clifford) across prefix cuts."""
    out = []
    for k in range(1, n):
        data = clifford_choi_operator_entropy(n, gates, tuple(range(k)))
        out.append({
            "cut": k,
            "operator_schmidt_rank": data["operator_schmidt_rank"],
            "operator_entropy_bits": data["operator_entropy_bits"],
        })
    return out


def operator_prefix_bond_dimensions_q(n, gates):
    out = []
    for k in range(1, n):
        data = operator_entanglement_q(n, gates, tuple(range(k)))
        out.append({
            "cut": k,
            "operator_schmidt_rank": data["rank"],
            "flat_spectrum": data["flat_spectrum"],
        })
    return out


def gate_qubit_support(qubits):
    return set(qubits)


def structural_light_cone_after_steps(n, start_qubits, steps, geometry="open"):
    """Structural support set after ``steps`` local nearest-neighbor layers."""
    support = set(start_qubits)
    for _ in range(steps):
        new = set(support)
        for q in support:
            if geometry == "open":
                if q > 0:
                    new.add(q - 1)
                if q < n - 1:
                    new.add(q + 1)
            elif geometry == "ring":
                new.add((q - 1) % n)
                new.add((q + 1) % n)
            elif geometry == "patch":
                new.add(q)  # patch cones handled separately where needed
            else:
                raise ValueError("unknown geometry")
        support = new
    return tuple(sorted(support))


def gate_support_set(gates):
    s = set()
    for qubits, _ in gates:
        s.update(qubits)
    return tuple(sorted(s))


def clifford_circuit_gate_list(n, edges_layers, depth):
    """Return (clifford_gate_tuples, dense_style_pairs) list for conversion."""
    return clifford_brickwork_circuit(n, edges_layers, depth)


def clifford_gate_qubits(gate):
    name = gate[0]
    if name in ("H", "S", "X", "Z"):
        return (gate[1],)
    if name in ("CNOT", "CZ", "SWAP"):
        return (gate[1], gate[2])
    raise ValueError(f"unknown gate {name}")


def crossing_gate_occurrences(gates_flat, cut_mask):
    """Gate occurrences whose qubit support meets both sides of a cut."""
    out = []
    for gate in gates_flat:
        qubits = clifford_gate_qubits(gate)
        left = any((cut_mask >> q) & 1 for q in qubits)
        right = any(not ((cut_mask >> q) & 1) for q in qubits)
        if left and right:
            out.append(gate)
    return out


def clifford_layer_gate_op_rank_across_cut(gate, cut_mask):
    """Exact operator Schmidt rank of a Clifford gate across a local cut."""
    name = gate[0]
    qubits = clifford_gate_qubits(gate)
    if len(qubits) == 1:
        return 1
    a = qubits[0]
    b = qubits[1]
    same = ((cut_mask >> a) & 1) == ((cut_mask >> b) & 1)
    if same:
        return 1
    if name == "CNOT":
        return 2
    if name == "CZ":
        return 2
    if name == "SWAP":
        return 4
    raise ValueError(f"unknown two-qubit gate {name}")


def spacetime_cut_rank_bound_clifford(gates, cut_mask):
    """Product of operator Schmidt ranks of gates crossing the spatial cut."""
    prod = 1
    occ = 0
    for gate in crossing_gate_occurrences(gates, cut_mask):
        prod *= clifford_layer_gate_op_rank_across_cut(gate, cut_mask)
        occ += 1
    return occ, prod


def spacetime_cut_rank_bound_q(gates, cut_mask):
    """Product of operator Schmidt ranks for a dense gate list across a cut."""
    prod = 1
    occ = 0
    for qubits, matrix in gates:
        left = any((cut_mask >> q) & 1 for q in qubits)
        right = any(not ((cut_mask >> q) & 1) for q in qubits)
        if not (left and right):
            continue
        occ += 1
        # Operator Schmidt rank of the gate matrix across its local cut.
        k = len(qubits)
        local_a = [q for q in qubits if (cut_mask >> q) & 1]
        local_b = [q for q in qubits if not ((cut_mask >> q) & 1)]
        dim_a = 1 << len(local_a)
        dim_b = 1 << len(local_b)
        # Gate qubit order determines local basis; qubits are ordered.
        # Reorder qubits so A-side qubits come first.
        order = local_a + local_b
        if list(qubits) != order:
            # Permute matrix so that A-side qubits come first.
            perm = [qubits.index(q) for q in order]
            dim = 1 << k
            P = [[Fraction(0)] * dim for _ in range(dim)]
            for new_idx in range(dim):
                old_idx = 0
                for new_pos, old_pos in enumerate(perm):
                    if (new_idx >> new_pos) & 1:
                        old_idx |= 1 << old_pos
                P[old_idx][new_idx] = Fraction(1)
            Pt = _mat_transpose(P)
            matrix = _mat_mul(_mat_mul(Pt, matrix), P)
        prod *= _op_schmidt_rank_matrix(matrix, (dim_a, dim_b))
    return occ, prod


# ---------------------------------------------------------------------------
# Named finite circuits and witnesses
# ---------------------------------------------------------------------------


def geometry_edges(geometry, n):
    if geometry == "open":
        return brickwork_edges_open(n)
    if geometry == "ring":
        return brickwork_edges_ring_even(n)
    if geometry == "patch_2x2":
        if n != 4:
            raise ValueError("2x2 patch has n=4")
        return brickwork_edges_patch(2, 2)
    if geometry == "patch_2x3":
        if n != 6:
            raise ValueError("2x3 patch has n=6")
        return brickwork_edges_patch(2, 3)
    if geometry == "patch_2x4":
        if n != 8:
            raise ValueError("2x4 patch has n=8")
        return brickwork_edges_patch(2, 4)
    raise ValueError("unknown geometry")


def clifford_circuit_flat_list(n, edges_layers, depth):
    gates = clifford_brickwork_circuit(n, edges_layers, depth)
    return gates


def clifford_gate_list_from_pairs(n, edges_layers, depth):
    return clifford_brickwork_circuit(n, edges_layers, depth)


def count_cut_pairs_state(n, mask):
    """Structural nearest-neighbor cut edges for declared geometries."""
    return None  # filled by callers with an explicit edge list


def unitary_matrix_from_gates_q(n, gates):
    """Exact rational unitary matrix rows=outputs, cols=inputs of a gate list."""
    dim = 1 << n
    U = [[Fraction(0)] * dim for _ in range(dim)]
    for x in range(dim):
        vec = [Fraction(0)] * dim
        vec[x] = Fraction(1)
        for qubits, matrix in gates:
            vec = apply_gate_to_statevector(vec, n, qubits, matrix)
        for y in range(dim):
            U[y][x] = vec[y]
    return U


def mps_state_vector(bond_dims, tensors):
    """Contract an exact rational MPS; tensors[i] has shape (chi_prev, 2, chi_next)."""
    n = len(tensors)
    if len(bond_dims) != n + 1:
        raise ValueError("bond_dims must have length n+1")
    if bond_dims[0] != 1 or bond_dims[-1] != 1:
        raise ValueError("open MPS requires boundary bond dimension 1")
    for i, T in enumerate(tensors):
        if len(T) != bond_dims[i]:
            raise ValueError("tensor left bond mismatch")
        for row in T:
            if len(row) != 2:
                raise ValueError("physical dimension must be 2")
            for col in row:
                if len(col) != bond_dims[i + 1]:
                    raise ValueError("tensor right bond mismatch")
    vec = [Fraction(0)] * (1 << n)
    for x in range(1 << n):
        v = [Fraction(1)]
        for i in range(n):
            bit = (x >> i) & 1
            T = tensors[i]
            new = [Fraction(0)] * bond_dims[i + 1]
            for a in range(bond_dims[i]):
                va = v[a] if a < len(v) else Fraction(0)
                if va == 0:
                    continue
                for b in range(bond_dims[i + 1]):
                    new[b] += va * T[a][bit][b]
            v = new
        vec[x] = v[0]
    return vec


def flat_spectrum_certificate_int_rows(int_rows):
    """Exact rational rank + flat-spectrum certificate for an integer matrix."""
    if not int_rows:
        return {"rank": 0, "flat_spectrum": True, "norm2": 0, "purity": "0/1"}
    rank = integer_rank_exact(int_rows, len(int_rows[0]))
    norm2 = sum(x * x for row in int_rows for x in row)
    if norm2 == 0:
        return {"rank": 0, "flat_spectrum": True, "norm2": 0, "purity": "0/1"}
    m = len(int_rows)
    gram = [[0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i, m):
            s = sum(int_rows[i][k] * int_rows[j][k] for k in range(len(int_rows[0])))
            gram[i][j] = s
            gram[j][i] = s
    raw_purity_num = sum(v * v for row in gram for v in row)
    purity = Fraction(raw_purity_num, norm2 * norm2)
    if rank == 0:
        flat = True
    else:
        flat = True
        for i in range(m):
            for j in range(m):
                s = sum(gram[i][k] * gram[k][j] for k in range(m))
                if rank * s != norm2 * gram[i][j]:
                    flat = False
                    break
            if not flat:
                break
    return {
        "rank": rank,
        "flat_spectrum": flat,
        "norm2": norm2,
        "purity": fraction_str(purity),
        "exact_entropy_log2_arg": rank if flat else None,
        "exact_entropy_bits_int": (
            rank.bit_length() - 1
            if flat and rank > 0 and (rank & (rank - 1)) == 0
            else None
        ),
    }


PAULI_I = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
PAULI_X = [[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]
PAULI_Z = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]
PAULI_XZ = _mat_mul(PAULI_X, PAULI_Z)


def pauli_matrix_real(p, m):
    """A real exact representative matrix of a packed Pauli string (phases ignored)."""
    x, z = pauli_unpack(p, m)
    mats = []
    for q in range(m):
        xb = (x >> q) & 1
        zb = (z >> q) & 1
        if xb == 0 and zb == 0:
            mats.append(PAULI_I)
        elif xb == 1 and zb == 0:
            mats.append(PAULI_X)
        elif xb == 0 and zb == 1:
            mats.append(PAULI_Z)
        else:
            mats.append(PAULI_XZ)
    M = mats[0]
    for A in mats[1:]:
        M = _kron(A, M)
    return M


def _kron(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[Fraction(0)] * (ca * cb) for _ in range(ra * rb)]
    for i in range(ra):
        for j in range(ca):
            if A[i][j] == 0:
                continue
            for k in range(rb):
                for l in range(cb):
                    out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
    return out


def pauli_string_operator_entanglement(p, m, a_qubits):
    """Exact operator Schmidt data of a single Pauli string across a qubit cut."""
    dim_a = 1 << len(a_qubits)
    dim_b = 1 << (m - len(a_qubits))
    M = pauli_matrix_real(p, m)
    # Reorder qubits into A then B if needed.
    order = list(a_qubits) + [q for q in range(m) if q not in set(a_qubits)]
    if order != list(range(m)):
        # Rebuild as tensor product in declared order directly.
        x, z = pauli_unpack(p, m)
        mats = []
        for q in order:
            xb = (x >> q) & 1
            zb = (z >> q) & 1
            mats.append(PAULI_I if (xb == 0 and zb == 0) else
                        PAULI_X if (xb == 1 and zb == 0) else
                        PAULI_Z if (xb == 0 and zb == 1) else PAULI_XZ)
        M = mats[0]
        for A in mats[1:]:
            M = _kron(A, M)
    resh = [[Fraction(0)] * (dim_b * dim_b) for _ in range(dim_a * dim_a)]
    for bi in range(dim_b):
        for bo in range(dim_b):
            for ai in range(dim_a):
                for ao in range(dim_a):
                    resh[ai * dim_a + ao][bi * dim_b + bo] = M[ao * dim_b + bo][ai * dim_b + bi]
    return schmidt_data_from_matrix(resh)


def symplectic_inner(p, q, m):
    x1, z1 = pauli_unpack(p, m)
    x2, z2 = pauli_unpack(q, m)
    return (((x1 & z2).bit_count() + (z1 & x2).bit_count()) & 1)


def structural_support_from_layers(n, support, edges_layers, depth):
    """Exact structural dependency support after declared brickwork layers."""
    support = set(support)
    for t in range(depth):
        edges = edges_layers[t % len(edges_layers)]
        new = set(support)
        for a, b in edges:
            if a in support:
                new.add(b)
            if b in support:
                new.add(a)
        support = new
    return tuple(sorted(support))

