"""Round-10 lane W8 -- exact Pauli/Clifford algebra, GF(2) symplectic
Clifford QCA, additive GF(2) CA bridge, and stabilizer/graph-state entropy.

Field and phase conventions
---------------------------
* Pauli vectors live in GF(2)^{2n}.  Qubit ``q`` has X-coordinate bit ``q``
  and Z-coordinate bit ``n + q``; a packed vector is ``x | (z << n)``.
* A Pauli operator is stored as ``(v, p)`` meaning the honest operator
  ``i^p X^x Z^z`` with ``p in Z/4``.  Multiplication is exact:
  ``(i^p X^x Z^z)(i^q X^u Z^w) = i^(p+q+2*popcount(z & u)) X^{x+u} Z^{z+w}``.
* Clifford conjugation uses the **Heisenberg** convention
  ``phi_U(sigma) = U^dagger sigma U`` so that, for the classical permutation
  unitary ``U_F |x> = |F x>``, ``phi_{U_F}(Z_k) = Z^(row k of F)``.
  Gate maps are verified against exact dense matrix conjugation.
* Dense amplitudes use the exact cyclotomic field ``Q(zeta_8) = Q(i, sqrt2)``
  represented as ``a + b i + c sqrt2 + d i sqrt2`` with rational ``a,b,c,d``.
  No floating point is used in any certificate; numerical supporting evidence
  (if any) is labelled explicitly.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Exact cyclotomic field Q(zeta_8) = Q(i, sqrt2)
# ---------------------------------------------------------------------------


class Cyc8:
    """Exact element ``a + b i + c sqrt(2) + d i sqrt(2)`` of Q(zeta_8)."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = a if isinstance(a, Fraction) else Fraction(a)
        self.b = b if isinstance(b, Fraction) else Fraction(b)
        self.c = c if isinstance(c, Fraction) else Fraction(c)
        self.d = d if isinstance(d, Fraction) else Fraction(d)

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Cyc8({self.a},{self.b},{self.c},{self.d})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Cyc8):
            other = Cyc8(other)
        return (self.a, self.b, self.c, self.d) == (other.a, other.b, other.c, other.d)

    def __hash__(self) -> int:
        return hash((self.a, self.b, self.c, self.d))

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def __add__(self, other):
        if not isinstance(other, Cyc8):
            other = Cyc8(other)
        return Cyc8(self.a + other.a, self.b + other.b, self.c + other.c, self.d + other.d)

    __radd__ = __add__

    def __neg__(self):
        return Cyc8(-self.a, -self.b, -self.c, -self.d)

    def __sub__(self, other):
        if not isinstance(other, Cyc8):
            other = Cyc8(other)
        return self + (-other)

    def __mul__(self, other):
        if not isinstance(other, Cyc8):
            other = Cyc8(other)
        a, b, c, d = self.a, self.b, self.c, self.d
        e, f, g, h = other.a, other.b, other.c, other.d
        # (A + B sqrt2)(C + D sqrt2) = (AC + 2BD) + (AD + BC) sqrt2,
        # with A,B,C,D Gaussian rationals.
        ac_a = a * e - b * f
        ac_b = a * f + b * e
        bd_a = c * g - d * h
        bd_b = c * h + d * g
        ad_a = a * g - b * h
        ad_b = a * h + b * g
        cb_a = c * e - d * f
        cb_b = c * f + d * e
        return Cyc8(
            ac_a + 2 * bd_a,
            ac_b + 2 * bd_b,
            ad_a + cb_a,
            ad_b + cb_b,
        )

    __rmul__ = __mul__

    def conj(self):
        """Complex conjugation (fixes sqrt2, negates i)."""
        return Cyc8(self.a, -self.b, self.c, -self.d)

    def _mul_matrix(self):
        """Matrix of multiplication by ``self`` on the Q-basis (1,i,s2,i*s2)."""
        a, b, c, d = self.a, self.b, self.c, self.d
        # Columns = components of self * basis_j.
        cols = [
            (a, b, c, d),          # * 1
            (-b, a, -d, c),        # * i
            (2 * c, 2 * d, a, b),  # * sqrt2
            (-2 * d, 2 * c, -b, a),  # * i*sqrt2
        ]
        return [[cols[j][i] for j in range(4)] for i in range(4)]

    def inverse(self):
        if self.is_zero():
            raise ZeroDivisionError("Cyc8 inverse of zero")
        M = self._mul_matrix()
        rhs = [Fraction(1), Fraction(0), Fraction(0), Fraction(0)]
        # Gaussian elimination with exact Fractions.
        for col in range(4):
            piv = None
            for row in range(col, 4):
                if M[row][col] != 0:
                    piv = row
                    break
            if piv is None:
                raise ZeroDivisionError("Cyc8 singular multiplication matrix")
            M[col], M[piv] = M[piv], M[col]
            rhs[col], rhs[piv] = rhs[piv], rhs[col]
            inv = Fraction(1) / M[col][col]
            M[col] = [x * inv for x in M[col]]
            rhs[col] = rhs[col] * inv
            for row in range(4):
                if row != col and M[row][col] != 0:
                    fac = M[row][col]
                    M[row] = [x - fac * y for x, y in zip(M[row], M[col])]
                    rhs[row] = rhs[row] - fac * rhs[col]
        return Cyc8(rhs[0], rhs[1], rhs[2], rhs[3])

    def __truediv__(self, other):
        if not isinstance(other, Cyc8):
            other = Cyc8(other)
        return self * other.inverse()


CYC_ZERO = Cyc8(0, 0, 0, 0)
CYC_ONE = Cyc8(1, 0, 0, 0)
CYC_I = Cyc8(0, 1, 0, 0)
CYC_SQRT2 = Cyc8(0, 0, 1, 0)
CYC_INV_SQRT2 = Cyc8(0, 0, Fraction(1, 2), 0)
# zeta_8 = (1 + i)/sqrt2 = sqrt2/2 + i sqrt2/2
CYC_ZETA8 = Cyc8(0, 0, Fraction(1, 2), Fraction(1, 2))
CYC_ZETA8_INV = CYC_ZETA8.conj()


def cyc_from_int(k: int) -> Cyc8:
    return Cyc8(k)


# ---------------------------------------------------------------------------
# Exact GF(2) linear algebra on packed integer rows
# ---------------------------------------------------------------------------


def gf2_echelon(rows: Iterable[int]) -> Tuple[int, ...]:
    pivots: Dict[int, int] = {}
    for r in rows:
        x = int(r)
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def gf2_rank(rows: Iterable[int]) -> int:
    return len(gf2_echelon(rows))


def gf2_rref(rows: Iterable[int]) -> Tuple[int, ...]:
    pivots: Dict[int, int] = {}
    for r in rows:
        x = int(r)
        for p in sorted(pivots.keys(), reverse=True):
            if (x >> p) & 1:
                x ^= pivots[p]
        if not x:
            continue
        new_p = x.bit_length() - 1
        for q in list(pivots.keys()):
            if (pivots[q] >> new_p) & 1:
                pivots[q] ^= x
        pivots[new_p] = x
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def gf2_nullspace(rows: Sequence[int], ncols: int) -> Tuple[int, ...]:
    mat = [int(r) for r in rows if r]
    pivots: List[int] = []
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
    out: List[int] = []
    for free in range(ncols):
        if free in pivot_set:
            continue
        v = 1 << free
        for j, p in enumerate(pivots):
            if (mat[j] >> free) & 1:
                v |= 1 << p
        out.append(v)
    return tuple(out)


def gf2_mat_identity(n: int) -> List[int]:
    return [1 << i for i in range(n)]


def gf2_mat_mul(A: Sequence[int], B: Sequence[int]) -> List[int]:
    out: List[int] = []
    for ra in A:
        r = 0
        x = ra
        while x:
            lsb = x & -x
            i = lsb.bit_length() - 1
            r ^= B[i]
            x ^= lsb
        out.append(r)
    return out


def gf2_mat_transpose(A: Sequence[int], ncols: int) -> List[int]:
    rows: List[int] = []
    for col in range(ncols):
        r = 0
        for i, row in enumerate(A):
            if (row >> col) & 1:
                r |= 1 << i
        rows.append(r)
    return rows


def gf2_mat_inv(A: Sequence[int], n: int) -> List[int] | None:
    """Inverse of an n x n GF(2) matrix (rows packed), or None if singular."""
    m = [int(r) for r in A]
    inv = gf2_mat_identity(n)
    for col in range(n):
        piv = None
        for row in range(col, n):
            if (m[row] >> col) & 1:
                piv = row
                break
        if piv is None:
            return None
        m[col], m[piv] = m[piv], m[col]
        inv[col], inv[piv] = inv[piv], inv[col]
        for row in range(n):
            if row != col and ((m[row] >> col) & 1):
                m[row] ^= m[col]
                inv[row] ^= inv[col]
    return inv


def gf2_mat_pow(A: Sequence[int], n: int, k: int) -> List[int]:
    out = gf2_mat_identity(n)
    base = [int(r) for r in A]
    while k > 0:
        if k & 1:
            out = gf2_mat_mul(out, base)
        base = gf2_mat_mul(base, base)
        k >>= 1
    return out


def gf2_mat_is_zero(A: Sequence[int]) -> bool:
    return all(r == 0 for r in A)


# ---------------------------------------------------------------------------
# Pauli group: exact multiplication and symplectic form
# ---------------------------------------------------------------------------


def symplectic_inner(v1: int, v2: int, n: int) -> int:
    m = (1 << n) - 1
    x1 = v1 & m
    z1 = v1 >> n
    x2 = v2 & m
    z2 = v2 >> n
    return ((x1 & z2).bit_count() + (z1 & x2).bit_count()) & 1


def pauli_mul(v1: int, p1: int, v2: int, p2: int, n: int) -> Tuple[int, int]:
    """Multiply (i^p1 X^x1 Z^z1)(i^p2 X^x2 Z^z2) in the declared normal form."""
    x_mask = (1 << n) - 1
    z1 = v1 >> n
    x2 = v2 & x_mask
    phase = (p1 + p2 + 2 * ((z1 & x2).bit_count())) & 3
    return v1 ^ v2, phase


def pauli_commutes(v1: int, v2: int, n: int) -> bool:
    return symplectic_inner(v1, v2, n) == 0


def pauli_canonical_phase(v: int, n: int) -> int:
    """Phase p_c = popcount(x & z) mod 4 of the Hermitian representative i^p_c X^xZ^z."""
    m = (1 << n) - 1
    x = v & m
    z = v >> n
    return (x & z).bit_count() & 3


def pauli_is_hermitian(v: int, p: int, n: int) -> bool:
    return ((p - pauli_canonical_phase(v, n)) & 1) == 0


def pauli_hermitian_sign(v: int, p: int, n: int) -> int:
    """Return +1 or -1 for a Hermitian Pauli ``(v, p)``."""
    if not pauli_is_hermitian(v, p, n):
        raise ValueError("Pauli operator is not Hermitian")
    diff = (p - pauli_canonical_phase(v, n)) & 3
    if diff == 0:
        return 1
    if diff == 2:
        return -1
    raise ValueError("inconsistent Hermitian phase")


def pauli_from_hermitian_sign(v: int, sign: int, n: int) -> Tuple[int, int]:
    base = pauli_canonical_phase(v, n)
    if sign == 1:
        return v, base
    if sign == -1:
        return v, (base + 2) & 3
    raise ValueError("sign must be +1 or -1")


def pauli_support(v: int, n: int) -> Tuple[int, ...]:
    m = (1 << n) - 1
    x = v & m
    z = v >> n
    return tuple(q for q in range(n) if ((x >> q) & 1) or ((z >> q) & 1))


# ---------------------------------------------------------------------------
# Dense exact matrices over Q(zeta_8) for small n and verification
# ---------------------------------------------------------------------------


def mat_identity(d: int) -> List[List[Cyc8]]:
    return [[CYC_ONE if i == j else CYC_ZERO for j in range(d)] for i in range(d)]


def mat_mul(A: Sequence[Sequence[Cyc8]], B: Sequence[Sequence[Cyc8]]):
    d = len(A)
    mid = len(B)
    e = len(B[0])
    out = [[CYC_ZERO for _ in range(e)] for _ in range(d)]
    for i in range(d):
        Ai = A[i]
        for k in range(mid):
            aik = Ai[k]
            if aik.is_zero():
                continue
            Bk = B[k]
            for j in range(e):
                bkj = Bk[j]
                if not bkj.is_zero():
                    out[i][j] = out[i][j] + aik * bkj
    return out


def mat_dagger(A: Sequence[Sequence[Cyc8]]):
    d = len(A)
    e = len(A[0])
    return [[A[i][j].conj() for i in range(d)] for j in range(e)]


def mat_kron(A: Sequence[Sequence[Cyc8]], B: Sequence[Sequence[Cyc8]]):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[CYC_ZERO for _ in range(ca * cb)] for _ in range(ra * rb)]
    for i in range(ra):
        for j in range(ca):
            aij = A[i][j]
            if aij.is_zero():
                continue
            for k in range(rb):
                for l in range(cb):
                    if not B[k][l].is_zero():
                        out[i * rb + k][j * cb + l] = aij * B[k][l]
    return out


def mat_vec_mul(A: Sequence[Sequence[Cyc8]], vec: Sequence[Cyc8]):
    d = len(A)
    e = len(vec)
    out = [CYC_ZERO for _ in range(d)]
    for i in range(d):
        s = CYC_ZERO
        Ai = A[i]
        for j in range(e):
            if not Ai[j].is_zero() and not vec[j].is_zero():
                s = s + Ai[j] * vec[j]
        out[i] = s
    return out


def mat_trace(A: Sequence[Sequence[Cyc8]]) -> Cyc8:
    s = CYC_ZERO
    for i in range(len(A)):
        s = s + A[i][i]
    return s


def mat_is_identity(A: Sequence[Sequence[Cyc8]]) -> bool:
    d = len(A)
    for i in range(d):
        for j in range(d):
            expected = CYC_ONE if i == j else CYC_ZERO
            if A[i][j] != expected:
                return False
    return True


def embed_unitary(n: int, targets: Sequence[int], local_mat: Sequence[Sequence[Cyc8]]):
    """Embed a k-qubit local matrix on ``targets`` (targets[0] = local bit 0)."""
    k = len(targets)
    d = 1 << n
    out = [[CYC_ZERO for _ in range(d)] for _ in range(d)]
    for s in range(d):
        loc_in = 0
        for j, q in enumerate(targets):
            if (s >> q) & 1:
                loc_in |= 1 << j
        others = s
        for q in targets:
            others &= ~(1 << q)
        for loc_out in range(1 << k):
            amp = local_mat[loc_out][loc_in]
            if amp.is_zero():
                continue
            s2 = others
            for j, q in enumerate(targets):
                if (loc_out >> j) & 1:
                    s2 |= 1 << q
            out[s2][s] = out[s2][s] + amp
    return out


# Local gate matrices (single-qubit, index = bit 0; two-qubit, index = bit q0 + 2 bit q1)
X2 = [[CYC_ZERO, CYC_ONE], [CYC_ONE, CYC_ZERO]]
Y2 = [[CYC_ZERO, -CYC_I], [CYC_I, CYC_ZERO]]
Z2 = [[CYC_ONE, CYC_ZERO], [CYC_ZERO, -CYC_ONE]]
I2 = mat_identity(2)
H2 = [
    [CYC_INV_SQRT2, CYC_INV_SQRT2],
    [CYC_INV_SQRT2, -CYC_INV_SQRT2],
]
S2 = [[CYC_ONE, CYC_ZERO], [CYC_ZERO, CYC_I]]
SDAG2 = [[CYC_ONE, CYC_ZERO], [CYC_ZERO, -CYC_I]]
T2 = [[CYC_ONE, CYC_ZERO], [CYC_ZERO, CYC_ZETA8]]


def _cnot_local_matrix():
    M = [[CYC_ZERO for _ in range(4)] for _ in range(4)]
    for c in (0, 1):
        for t in (0, 1):
            in_idx = c | (t << 1)
            out_idx = c | ((c ^ t) << 1)
            M[out_idx][in_idx] = CYC_ONE
    return M


def _cz_local_matrix():
    M = [[CYC_ZERO for _ in range(4)] for _ in range(4)]
    for a in (0, 1):
        for b in (0, 1):
            idx = a | (b << 1)
            M[idx][idx] = CYC_ONE if not (a and b) else -CYC_ONE
    return M


def _swap_local_matrix():
    M = [[CYC_ZERO for _ in range(4)] for _ in range(4)]
    for a in (0, 1):
        for b in (0, 1):
            in_idx = a | (b << 1)
            out_idx = b | (a << 1)
            M[out_idx][in_idx] = CYC_ONE
    return M


ONE_QUBIT_LOCAL_MATRICES = {
    "I": I2,
    "H": H2,
    "S": S2,
    "Sdag": SDAG2,
    "X": X2,
    "Z": Z2,
    "T": T2,
}
TWO_QUBIT_LOCAL_MATRICES = {
    "CNOT": _cnot_local_matrix(),
    "CZ": _cz_local_matrix(),
    "SWAP": _swap_local_matrix(),
}


def gate_unitary_matrix(n: int, gate: str, targets: Sequence[int]):
    if gate in ONE_QUBIT_LOCAL_MATRICES:
        if len(targets) != 1:
            raise ValueError("single-qubit gate needs one target")
        return embed_unitary(n, targets, ONE_QUBIT_LOCAL_MATRICES[gate])
    if gate in TWO_QUBIT_LOCAL_MATRICES:
        if len(targets) != 2:
            raise ValueError("two-qubit gate needs two targets")
        return embed_unitary(n, targets, TWO_QUBIT_LOCAL_MATRICES[gate])
    raise ValueError(f"unknown gate {gate!r}")


def pauli_matrix(v: int, p: int, n: int):
    """Dense matrix of the honest operator i^p X^x Z^z in basis bit q = qubit q."""
    m = (1 << n) - 1
    x = v & m
    z = v >> n
    M = [[CYC_ONE]]
    # Full matrix = U_{n-1} kron ... kron U_0 (qubit 0 = LSB).
    for q in range(n - 1, -1, -1):
        xq = (x >> q) & 1
        zq = (z >> q) & 1
        if xq == 0 and zq == 0:
            Uq = I2
        elif xq == 1 and zq == 0:
            Uq = X2
        elif xq == 0 and zq == 1:
            Uq = Z2
        else:
            Uq = mat_mul(X2, Z2)  # XZ
        M = mat_kron(M, Uq)
    if p & 3:
        phase = power_i(p & 3)
        M = [[phase * entry for entry in row] for row in M]
    return M


def power_i(p: int) -> Cyc8:
    p &= 3
    if p == 0:
        return CYC_ONE
    if p == 1:
        return CYC_I
    if p == 2:
        return -CYC_ONE
    return -CYC_I


def dense_heisenberg_conjugate(U, v: int, p: int, n: int):
    """Return U^dagger (i^p X^x Z^z) U as a dense matrix."""
    P = pauli_matrix(v, p, n)
    return mat_mul(mat_mul(mat_dagger(U), P), U)


def matrix_is_pauli_string(Q, n: int):
    """If Q is exactly i^p X^x Z^z, return ``(v, p)``; else return None.

    Only intended for tiny n (brute enumeration over 4^n * 4 candidates).
    """
    for v in range(1 << (2 * n)):
        for p in range(4):
            if Q == pauli_matrix(v, p, n):
                return v, p
    return None


# ---------------------------------------------------------------------------
# Clifford maps: images of the 2n symplectic basis Paulis
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CliffordMap:
    n: int
    images: Tuple[Tuple[int, int], ...]  # length 2n; (v, p) for X_0..X_{n-1},Z_0..Z_{n-1}
    name: str = ""


# Local images under Heisenberg conjugation sigma -> U^dagger sigma U.
# For one-qubit gates: table maps ("X"|"Z") -> (local_x, local_z, p).
SINGLE_QUBIT_IMAGES = {
    "I": {"X": (1, 0, 0), "Z": (0, 1, 0)},
    "H": {"X": (0, 1, 0), "Z": (1, 0, 0)},
    # S = diag(1, i): S^dagger X S = -Y = -i X Z = i^3 X Z.
    "S": {"X": (1, 1, 3), "Z": (0, 1, 0)},
    "Sdag": {"X": (1, 1, 1), "Z": (0, 1, 0)},
    "X": {"X": (1, 0, 0), "Z": (0, 1, 2)},
    "Z": {"X": (1, 0, 2), "Z": (0, 1, 0)},
}

# Two-qubit gates on targets (q0, q1): local bit j = qubit q_j.
# Entries map ("X"/"Z", local qubit index) -> (local_x mask, local_z mask, p).
TWO_QUBIT_IMAGES = {
    "CNOT": {
        ("X", 0): (0b11, 0b00, 0),
        ("Z", 0): (0b00, 0b01, 0),
        ("X", 1): (0b10, 0b00, 0),
        ("Z", 1): (0b00, 0b11, 0),
    },
    "CZ": {
        ("X", 0): (0b01, 0b10, 0),
        ("Z", 0): (0b00, 0b01, 0),
        ("X", 1): (0b10, 0b01, 0),
        ("Z", 1): (0b00, 0b10, 0),
    },
    "SWAP": {
        ("X", 0): (0b10, 0b00, 0),
        ("Z", 0): (0b00, 0b10, 0),
        ("X", 1): (0b01, 0b00, 0),
        ("Z", 1): (0b00, 0b01, 0),
    },
}


def _embed_local_pauli(n: int, targets: Sequence[int], local_x: int, local_z: int, p: int):
    v = 0
    for j, q in enumerate(targets):
        if (local_x >> j) & 1:
            v |= 1 << q
        if (local_z >> j) & 1:
            v |= 1 << (n + q)
    return v, p


def identity_clifford_map(n: int) -> CliffordMap:
    images = [(1 << q, 0) for q in range(n)]
    images += [(1 << (n + q), 0) for q in range(n)]
    return CliffordMap(n, tuple(images), "identity")


def gate_clifford_map(n: int, gate: str, targets: Sequence[int]) -> CliffordMap:
    targets = tuple(targets)
    if len(set(targets)) != len(targets):
        raise ValueError("gate targets must be distinct")
    for q in targets:
        if not (0 <= q < n):
            raise ValueError("target out of range")
    if gate in SINGLE_QUBIT_IMAGES:
        if len(targets) != 1:
            raise ValueError("single-qubit gate needs one target")
        table = SINGLE_QUBIT_IMAGES[gate]
        q = targets[0]
        images: List[Tuple[int, int]] = []
        for qi in range(n):
            if qi == q:
                lx, lz, p = table["X"]
                images.append(_embed_local_pauli(n, targets, lx, lz, p))
            else:
                images.append((1 << qi, 0))
        for qi in range(n):
            if qi == q:
                lx, lz, p = table["Z"]
                images.append(_embed_local_pauli(n, targets, lx, lz, p))
            else:
                images.append((1 << (n + qi), 0))
        return CliffordMap(n, tuple(images), gate)
    if gate in TWO_QUBIT_IMAGES:
        if len(targets) != 2:
            raise ValueError("two-qubit gate needs two targets")
        table = TWO_QUBIT_IMAGES[gate]
        images = []
        for qi in range(n):
            if qi in targets:
                j = targets.index(qi)
                lx, lz, p = table[("X", j)]
                images.append(_embed_local_pauli(n, targets, lx, lz, p))
            else:
                images.append((1 << qi, 0))
        for qi in range(n):
            if qi in targets:
                j = targets.index(qi)
                lx, lz, p = table[("Z", j)]
                images.append(_embed_local_pauli(n, targets, lx, lz, p))
            else:
                images.append((1 << (n + qi), 0))
        return CliffordMap(n, tuple(images), gate)
    raise ValueError(f"unknown Clifford gate {gate!r}")


def apply_clifford_map(n: int, images: Sequence[Tuple[int, int]], v: int, p: int = 0):
    """Apply a Clifford map (given generator images) to the Pauli (v, p)."""
    mask = (1 << n) - 1
    x = v & mask
    z = v >> n
    res_v = 0
    res_p = p & 3
    for q in range(n):
        if (x >> q) & 1:
            iv, ip = images[q]
            res_v, res_p = pauli_mul(res_v, res_p, iv, ip, n)
    for q in range(n):
        if (z >> q) & 1:
            iv, ip = images[n + q]
            res_v, res_p = pauli_mul(res_v, res_p, iv, ip, n)
    return res_v, res_p


def apply_map_to_pauli(m: CliffordMap, v: int, p: int = 0):
    return apply_clifford_map(m.n, m.images, v, p)


def compose_clifford_maps(first: CliffordMap, second: CliffordMap) -> CliffordMap:
    """Return the map ``sigma -> second(first(sigma))``."""
    if first.n != second.n:
        raise ValueError("qubit count mismatch")
    n = first.n
    images = tuple(apply_clifford_map(n, second.images, v, p) for (v, p) in first.images)
    return CliffordMap(n, images, f"{second.name} o {first.name}")


def clifford_map_power(m: CliffordMap, steps: int) -> CliffordMap:
    """Return the t-fold composition of a Heisenberg Clifford map with itself."""
    out = identity_clifford_map(m.n)
    for _ in range(steps):
        out = compose_clifford_maps(m, out)
    return out


def circuit_clifford_map(n: int, layers: Sequence[Sequence[Tuple[str, Sequence[int]]]]) -> CliffordMap:
    """Heisenberg Clifford map of a layered circuit applied in listed order.

    Each layer is a sequence of ``(gate, targets)``; gates in a layer must act
    on pairwise disjoint qubits (valid parallel layer) and are commuting.
    """
    combined = identity_clifford_map(n)
    for layer in layers:
        used = set()
        for gate, targets in layer:
            ts = tuple(targets)
            if len(set(ts)) != len(ts):
                raise ValueError("gate targets not distinct")
            if used & set(ts):
                raise ValueError("gates in a layer are not disjoint")
            used |= set(ts)
            gm = gate_clifford_map(n, gate, ts)
            # Circuit applies gates in list order, so Heisenberg maps compose
            # in reverse: new combined = old_combined o gm.
            combined = compose_clifford_maps(gm, combined)
    return combined


def clifford_map_unitary(n: int, layers: Sequence[Sequence[Tuple[str, Sequence[int]]]]):
    """Dense exact unitary U for the layered circuit (state action, listed order)."""
    d = 1 << n
    U = mat_identity(d)
    for layer in layers:
        for gate, targets in layer:
            Gm = gate_unitary_matrix(n, gate, tuple(targets))
            # State applies gates in listed order: U_new = G U_old.
            U = mat_mul(Gm, U)
    return U


def symplectic_matrix_rows(m: CliffordMap) -> List[int]:
    """GF(2) matrix acting on packed symplectic vectors (column vectors).

    Row r, column k = bit r of the vector image of basis vector k.  Thus for a
    packed symplectic vector v (bit k = coefficient), the image has bits given
    by matrix * v over GF(2).
    """
    n = m.n
    rows = [0] * (2 * n)
    for k, (v, _p) in enumerate(m.images):
        for r in range(2 * n):
            if (v >> r) & 1:
                rows[r] |= 1 << k
    return rows


def symplectic_form_matrix(n: int) -> List[int]:
    rows: List[int] = []
    for q in range(n):
        # omega(e_xq, e_zq) = 1: row for x_q pairs with column z_q.
        rows.append(1 << (n + q))
    for q in range(n):
        rows.append(1 << q)
    return rows


def is_symplectic_map(m: CliffordMap) -> bool:
    n = m.n
    M = symplectic_matrix_rows(m)
    if gf2_rank(M) != 2 * n:
        return False
    J = symplectic_form_matrix(n)
    MT = gf2_mat_transpose(M, 2 * n)
    # M^T J M == J
    left = gf2_mat_mul(gf2_mat_mul(MT, J), M)
    return left == J


def verify_clifford_map_linearity(m: CliffordMap) -> bool:
    """Check vector-part GF(2) linearity and phase homomorphism on basis pairs."""
    n = m.n
    basis = [(1 << k, 0) for k in range(2 * n)]
    imgs = [apply_map_to_pauli(m, v, p) for (v, p) in basis]
    # Vector-linearity for all pairs.
    for i in range(2 * n):
        for j in range(2 * n):
            combined_v = basis[i][0] ^ basis[j][0]
            # Use the actual product order of basis_i * basis_j.
            prod_v, prod_p = pauli_mul(basis[i][0], basis[i][1], basis[j][0], basis[j][1], n)
            img_combined = apply_map_to_pauli(m, combined_v, 0)
            img_direct = pauli_mul(imgs[i][0], imgs[i][1], imgs[j][0], imgs[j][1], n)
            if img_combined[0] != (imgs[i][0] ^ imgs[j][0]):
                return False
            if img_direct != apply_map_to_pauli(m, prod_v, prod_p):
                return False
    return True


def inverse_clifford_map(m: CliffordMap) -> CliffordMap:
    """Exact inverse Heisenberg map (valid because the symplectic map is invertible)."""
    n = m.n
    M = symplectic_matrix_rows(m)
    Minv = gf2_mat_inv(M, 2 * n)
    if Minv is None:
        raise ValueError("map is not invertible")
    images: List[Tuple[int, int]] = []
    for k in range(2 * n):
        # Column k of Minv gives preimage vector of basis e_k.
        v = 0
        for r in range(2 * n):
            if (Minv[r] >> k) & 1:
                v |= 1 << r
        # Determine phase so that m(v, p) == (e_k, 0).
        img_v, img_p = apply_map_to_pauli(m, v, 0)
        if img_v != (1 << k):
            raise RuntimeError("inverse vector mismatch")
        images.append((v, (-img_p) & 3))
    return CliffordMap(n, tuple(images), f"inv({m.name})")


# ---------------------------------------------------------------------------
# Stabilizer states: entropy, normal-form counts, graph states
# ---------------------------------------------------------------------------


def pauli_coord_mask_for_qubits(qubits: Sequence[int], n: int) -> int:
    mask = 0
    for q in qubits:
        mask |= 1 << q
        mask |= 1 << (n + q)
    return mask


def is_isotropic(gens: Sequence[Tuple[int, int]], n: int) -> bool:
    vs = [v for (v, _p) in gens]
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            if symplectic_inner(vs[i], vs[j], n):
                return False
    return True


def is_lagrangian_group(gens: Sequence[Tuple[int, int]], n: int) -> bool:
    vs = [v for (v, _p) in gens]
    return len(gf2_echelon(vs)) == n and is_isotropic(gens, n)


def stabilizer_entropy_from_generators(gens: Sequence[Tuple[int, int]], subset_A: Sequence[int], n: int) -> int:
    """Exact bipartite entanglement entropy S(A) in bits for a pure stabilizer state.

    Formula: for Lagrangian stabilizer space L of dimension n,
        S(A) = |A| - dim(L_A),
    where L_A = {l in L : l is supported only within A} = kernel of the
    projection of L onto the complement B = {0..n-1} \\ A.
    Equivalently S(A) = |A| - n + rank(proj_B L).
    """
    subset = tuple(subset_A)
    A_set = set(subset)
    if not A_set <= set(range(n)):
        raise ValueError("subset out of range")
    vs = [v for (v, _p) in gens]
    dim_L = len(gf2_echelon(vs))
    if dim_L != n:
        raise ValueError("stabilizer generators are not independent (need pure state rank n)")
    B = [q for q in range(n) if q not in A_set]
    B_mask = pauli_coord_mask_for_qubits(B, n)
    rank_B = gf2_rank([v & B_mask for v in vs])
    return len(A_set) - dim_L + rank_B


def stabilizer_entropy_dual(gens: Sequence[Tuple[int, int]], subset_A: Sequence[int], n: int) -> int:
    """Independent equivalent formula S(A) = |A| - dim(L_A) via a direct kernel."""
    subset = tuple(subset_A)
    if not set(subset) <= set(range(n)):
        raise ValueError("subset out of range")
    vs = [v for (v, _p) in gens]
    # L_A = combinations of generators that vanish on B coordinates.
    # Build map generator coefficients -> B-coordinate projections; kernel dim.
    B = [q for q in range(n) if q not in set(subset)]
    B_mask = pauli_coord_mask_for_qubits(B, n)
    # Coordinates of B, each yields a linear equation on generator coeffs.
    b_coords = []
    for q in B:
        b_coords.append(q)
        b_coords.append(n + q)
    eqs = []
    for coord in b_coords:
        coeff = 0
        for i, v in enumerate(vs):
            if (v >> coord) & 1:
                coeff |= 1 << i
        if coeff:
            eqs.append(coeff)
    kernel_dim = len(gf2_nullspace(eqs, len(vs)))
    return len(subset) - kernel_dim


def stabilizer_generators_of_state_from_circuit(n: int, layers) -> Tuple[Tuple[int, int], ...]:
    """Exact Hermitian stabilizer generators ``(v, p)`` with eigenvalue +1 for U|0...0>.

    For state |psi> = U|0...0>, the n generators U Z_q U^dagger stabilize
    |psi> with eigenvalue +1.  The inverse Heisenberg map of the circuit
    computes U Z_q U^dagger; its phase p is kept exactly (p mod 4).
    """
    m = circuit_clifford_map(n, layers)
    inv = inverse_clifford_map(m)
    out = []
    for q in range(n):
        v = 1 << (n + q)
        gv, gp = apply_map_to_pauli(inv, v, 0)
        if not pauli_is_hermitian(gv, gp, n):
            raise RuntimeError("state stabilizer must be Hermitian")
        out.append((gv, gp))
    return tuple(out)


def stabilizer_generators_after_qca_steps(model, steps: int) -> Tuple[Tuple[int, int], ...]:
    """Stabilizer generators of U_model^steps |0...0> on the finite ring."""
    n = model.n_sites
    mt = qca_step_map(model, steps)
    inv = inverse_clifford_map(mt)
    out = []
    for q in range(n):
        gv, gp = apply_map_to_pauli(inv, 1 << (n + q), 0)
        if not pauli_is_hermitian(gv, gp, n):
            raise RuntimeError("state stabilizer must be Hermitian")
        out.append((gv, gp))
    return tuple(out)


def graph_state_generators(n: int, edges: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    """Stabilizers K_i = X_i prod_{j~i} Z_j of a graph state, signs +1."""
    gens = []
    for i in range(n):
        v = 1 << i
        for (a, b) in edges:
            if a == i:
                v |= 1 << (n + b)
            elif b == i:
                v |= 1 << (n + a)
        # X_i and Z_j on distinct qubits commute; p = 0 Hermitian.
        gens.append((v, 0))
    return tuple(gens)


def tripartite_normal_form_counts(gens: Sequence[Tuple[int, int]], parties: Sequence[Sequence[int]], n: int):
    """Independent tripartite stabilizer normal-form counts (g, e_AB,e_AC,e_BC, s).

    Parties partition all qubits.  Uses symplectic subspace dimensions only.
    """
    if len(parties) != 3:
        raise ValueError("exactly three parties required")
    all_q = sorted(q for p in parties for q in p)
    if all_q != list(range(n)):
        raise ValueError("parties must partition qubits")
    if not is_lagrangian_group(gens, n):
        raise ValueError("need pure tripartite stabilizer state (Lagrangian)")

    vs = [v for (v, _p) in gens]
    s = [stabilizer_entropy_from_generators(gens, p, n) for p in parties]
    l_counts = [len(p) - s_p for p, s_p in zip(parties, s)]

    # dim L_hat_P = subspace of L supported only on the other two parties
    # = kernel of projection onto P coordinates; dim sum over P.
    Lhat_bases = []
    for p in parties:
        p_mask = pauli_coord_mask_for_qubits(p, n)
        # Kernel of projection onto p_mask: coordinates in p_mask give equations.
        p_coords = []
        for q in p:
            p_coords.append(q)
            p_coords.append(n + q)
        eqs = []
        for coord in p_coords:
            coeff = 0
            for i, v in enumerate(vs):
                if (v >> coord) & 1:
                    coeff |= 1 << i
            if coeff:
                eqs.append(coeff)
        coeff_kernel = gf2_nullspace(eqs, len(vs))
        basis = []
        for coeff in coeff_kernel:
            v = 0
            x = coeff
            while x:
                lsb = x & -x
                i = lsb.bit_length() - 1
                v ^= vs[i]
                x ^= lsb
            basis.append(v)
        Lhat_bases.append(gf2_echelon(basis))

    sum_rows = []
    for basis in Lhat_bases:
        sum_rows.extend(basis)
    dim_sum = gf2_rank(sum_rows)
    dim_L = len(gf2_echelon(vs))
    g = dim_L - dim_sum
    if g < 0:
        raise ValueError("negative g")

    e_nums = [s[0] + s[1] - s[2] - g, s[0] + s[2] - s[1] - g, s[1] + s[2] - s[0] - g]
    if any(x % 2 for x in e_nums) or any(x < 0 for x in e_nums):
        raise ValueError("inconsistent tripartite counts")
    e = tuple(x // 2 for x in e_nums)
    return {
        "g": g,
        "e_AB": e[0],
        "e_AC": e[1],
        "e_BC": e[2],
        "s": tuple(s),
        "l": tuple(l_counts),
        "dim_L": dim_L,
        "dim_Lhat": tuple(len(b) for b in Lhat_bases),
    }


def dense_state_norm2(vec: Sequence[Cyc8]) -> Cyc8:
    s = CYC_ZERO
    for x in vec:
        s = s + x.conj() * x
    return s


def dense_reduced_state(vec: Sequence[Cyc8], n: int, subset_A: Sequence[int]):
    """Reduced density matrix on subset A (qubits in ascending order)."""
    A = list(subset_A)
    B = [q for q in range(n) if q not in set(A)]
    dA = 1 << len(A)
    dB = 1 << len(B)
    rho = [[CYC_ZERO for _ in range(dA)] for _ in range(dA)]
    for b in range(dB):
        # assemble index for B bits
        idx_b = 0
        for j, q in enumerate(B):
            if (b >> j) & 1:
                idx_b |= 1 << q
        # vector psi_A(b) over A indices
        psi = []
        for a in range(dA):
            idx_a = 0
            for j, q in enumerate(A):
                if (a >> j) & 1:
                    idx_a |= 1 << q
            psi.append(vec[idx_a | idx_b])
        for i in range(dA):
            pi = psi[i]
            if pi.is_zero():
                continue
            for j in range(dA):
                if not psi[j].is_zero():
                    rho[i][j] = rho[i][j] + pi * psi[j].conj()
    return rho


def dense_schmidt_rank(vec: Sequence[Cyc8], n: int, subset_A: Sequence[int]) -> int:
    """Exact Schmidt rank over Q(zeta_8) of a dense state across A|B."""
    A = list(subset_A)
    B = [q for q in range(n) if q not in set(A)]
    dA = 1 << len(A)
    dB = 1 << len(B)
    # Build matrix M[a][b] = state amplitude.
    M = [[CYC_ZERO for _ in range(dB)] for _ in range(dA)]
    for s in range(1 << n):
        ia = 0
        for j, q in enumerate(A):
            if (s >> q) & 1:
                ia |= 1 << j
        ib = 0
        for j, q in enumerate(B):
            if (s >> q) & 1:
                ib |= 1 << j
        M[ia][ib] = vec[s]
    # Gaussian elimination over the exact field Q(zeta_8).
    rows = [row[:] for row in M]
    rank = 0
    ncols = dB
    for col in range(ncols):
        piv = None
        for r in range(rank, dA):
            if not rows[r][col].is_zero():
                piv = r
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        pv = rows[rank][col]
        inv_pv = pv.inverse()
        rows[rank] = [x * inv_pv for x in rows[rank]]
        for r in range(dA):
            if r != rank and not rows[r][col].is_zero():
                fac = rows[r][col]
                rows[r] = [x - fac * y for x, y in zip(rows[r], rows[rank])]
        rank += 1
        if rank == dA:
            break
    return rank


def apply_gate_to_state(n: int, vec: Sequence[Cyc8], gate: str, targets: Sequence[int]):
    """Apply one local gate to a dense state vector in the computational basis."""
    targets = tuple(targets)
    if gate in ONE_QUBIT_LOCAL_MATRICES:
        local = ONE_QUBIT_LOCAL_MATRICES[gate]
    elif gate in TWO_QUBIT_LOCAL_MATRICES:
        local = TWO_QUBIT_LOCAL_MATRICES[gate]
    else:
        raise ValueError(f"unknown gate {gate!r}")
    k = len(targets)
    d = 1 << n
    out = [CYC_ZERO for _ in range(d)]
    for s in range(d):
        amp_in = vec[s]
        if amp_in.is_zero():
            continue
        loc_in = 0
        for j, q in enumerate(targets):
            if (s >> q) & 1:
                loc_in |= 1 << j
        others = s
        for q in targets:
            others &= ~(1 << q)
        for loc_out in range(1 << k):
            a = local[loc_out][loc_in]
            if a.is_zero():
                continue
            s2 = others
            for j, q in enumerate(targets):
                if (loc_out >> j) & 1:
                    s2 |= 1 << q
            out[s2] = out[s2] + a * amp_in
    return out


def dense_state_from_layers(n: int, layers, steps: int = 1) -> List[Cyc8]:
    """Exact dense state vector Q|0...0> for a layered circuit applied ``steps`` times."""
    vec = [CYC_ZERO for _ in range(1 << n)]
    vec[0] = CYC_ONE
    for _ in range(steps):
        for layer in layers:
            for gate, targets in layer:
                vec = apply_gate_to_state(n, vec, gate, tuple(targets))
    return vec


def apply_pauli_string_to_state(n: int, vec: Sequence[Cyc8], v: int, p: int):
    """Apply the exact Pauli operator i^p X^x Z^z to a dense state vector."""
    m = (1 << n) - 1
    x = v & m
    z = v >> n
    d = 1 << n
    out = [CYC_ZERO for _ in range(d)]
    phase_i = power_i(p & 3)
    for s in range(d):
        amp = vec[s]
        if amp.is_zero():
            continue
        sign = -1 if ((z & s).bit_count() & 1) else 1
        coeff = phase_i if sign == 1 else -phase_i
        out[s ^ x] = out[s ^ x] + coeff * amp
    return out


def check_pauli_generators_on_dense_state(vec: Sequence[Cyc8], gens, n: int) -> bool:
    """Verify every (v, p) generator has eigenvalue +1 on the dense state."""
    for v, p in gens:
        if apply_pauli_string_to_state(n, vec, v, p) != list(vec):
            return False
    return True


def dense_reduced_spectrum_numeric(vec: Sequence[Cyc8], n: int, subset_A: Sequence[int]):
    """Numerically diagonalize the exact reduced density matrix (supporting only).

    Returns (eigenvalues_sorted_descending, entropy_bits, tolerance).  The
    reduced density matrix entries are converted from exact Q(zeta_8) to
    complex float; eigenvalues are numeric with declared tolerance 1e-12.
    """
    import numpy as np  # local import: only supporting numeric evidence

    rho = dense_reduced_state(vec, n, subset_A)
    d = len(rho)
    arr = np.zeros((d, d), dtype=complex)
    for i in range(d):
        for j in range(d):
            e = rho[i][j]
            arr[i, j] = float(e.a) + 1j * float(e.b) + np.sqrt(2.0) * (
                float(e.c) + 1j * float(e.d)
            )
    vals = np.linalg.eigvalsh(arr)
    vals = np.sort(vals.real)[::-1]
    tol = 1e-12
    clipped = np.where(vals > tol, vals, 0.0)
    entropy = float(-np.sum(clipped * np.log2(np.where(clipped > 0, clipped, 1.0))))
    return vals, entropy, tol


def symplectic_matrix_bandwidth_on_ring(m: CliffordMap) -> int:
    """Max cyclic site distance |site(row)-site(col)| over nonzero symplectic entries."""
    n = m.n
    rows = symplectic_matrix_rows(m)
    max_d = 0
    for r, row in enumerate(rows):
        site_r = r % n
        x = row
        while x:
            lsb = x & -x
            k = lsb.bit_length() - 1
            site_k = k % n
            d = cyclic_distance_on_ring(site_r, site_k, n)
            if d > max_d:
                max_d = d
            x ^= lsb
    return max_d


def dense_reduced_purity_exact(vec: Sequence[Cyc8], n: int, subset_A: Sequence[int]) -> Cyc8:
    """Exact Tr(rho_A^2) over Q(zeta_8) for a dense state vector."""
    rho = dense_reduced_state(vec, n, subset_A)
    d = len(rho)
    total = CYC_ZERO
    for i in range(d):
        for j in range(d):
            total = total + rho[i][j] * rho[j][i]
    return total


def counting_pauli_stabilizers_dense(vec: Sequence[Cyc8], n: int):
    """Exhaustive (tiny n <= 2) count of nonidentity Hermitian Pauli stabilizers.

    Returns dict with counts of (v != 0, p) pairs such that P(v,p)|psi> = +|psi>
    or = -|psi>, plus the number of distinct nonidentity Hermitian Pauli
    strings (ignoring the overall sign) that stabilize |psi> up to sign.
    """
    if n > 2:
        raise ValueError("exhaustive Pauli stabilizer count intended for n<=2")
    plus = []
    minus = []
    strings = set()
    for v in range(1, 1 << (2 * n)):
        for p in range(4):
            if not pauli_is_hermitian(v, p, n):
                continue
            img = apply_pauli_string_to_state(n, vec, v, p)
            if img == list(vec):
                plus.append((v, p))
                strings.add(v)
            elif img == [-x for x in vec]:
                minus.append((v, p))
                strings.add(v)
    return {"plus_count": len(plus), "minus_count": len(minus), "distinct_strings": len(strings)}


# ---------------------------------------------------------------------------
# Additive GF(2) CA operator algebra and Round-9 rank formula
# ---------------------------------------------------------------------------


def affine_parts(rule: int):
    """Return ((a,b,c), constant) if radius-one ECA ``rule`` is affine else None."""
    def f(l, c, h):
        return (rule >> (4 * l + 2 * c + h)) & 1

    e = f(0, 0, 0)
    a = f(1, 0, 0) ^ e
    b = f(0, 1, 0) ^ e
    c = f(0, 0, 1) ^ e
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                if f(l, cc, h) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                    return None
    return (a, b, c), e


def affine_linear_parts() -> List[Tuple[int, int, int]]:
    seen = set()
    out = []
    for rule in range(256):
        p = affine_parts(rule)
        if p is not None and p[0] not in seen:
            seen.add(p[0])
            out.append(p[0])
    return sorted(out)


def additive_open_matrix(a: int, b: int, c: int, w: int) -> List[int]:
    """Open-block truncated GF(2) matrix: rows packed, bit j = coefficient of x_j."""
    rows = []
    for i in range(w):
        row = 0
        if b:
            row ^= 1 << i
        if a and i > 0:
            row ^= 1 << (i - 1)
        if c and i + 1 < w:
            row ^= 1 << (i + 1)
        rows.append(row)
    return rows


def additive_ring_matrix(a: int, b: int, c: int, n: int) -> List[int]:
    """Periodic ring GF(2) matrix: y_i = a x_{i-1} + b x_i + c x_{i+1}."""
    rows = []
    for i in range(n):
        row = 0
        if b:
            row ^= 1 << i
        if a:
            row ^= 1 << ((i - 1) % n)
        if c:
            row ^= 1 << ((i + 1) % n)
        rows.append(row)
    return rows


def additive_formula_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    """Round-9 exact finite-horizon observability rank formula r(w,T).

    Includes the declared w=1 special case when a=c=0 (both output ports carry
    the same bit, so the output rank is 1 for w=1 and 2 for w>=2).
    """
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    if a == 0 and c == 0:
        return min(w, 1 if w == 1 else 2)
    if a != c:
        return min(w, T + 2)
    return min(w, 2 * T + 2)


def additive_observability_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    """Direct GF(2) rank of stacked edge rows e_0^T A^t, e_{w-1}^T A^t (t=0..T)."""
    A = additive_open_matrix(a, b, c, w)
    edge_rows = [1 << 0]
    if w > 1:
        edge_rows.append(1 << (w - 1))
    cur = edge_rows
    rows = []
    for t in range(T + 1):
        rows.extend(cur)
        if t < T:
            cur = [row_mul_gf2(r, A, w) for r in cur]
    return gf2_rank(rows)


def row_mul_gf2(row: int, A: Sequence[int], ncols: int) -> int:
    out = 0
    x = row
    while x:
        lsb = x & -x
        i = lsb.bit_length() - 1
        out ^= A[i]
        x ^= lsb
    return out


def additive_z_observable_span_rank(
    a: int, b: int, c: int, w: int, T: int, edge_sites: Sequence[int] | None = None
) -> int:
    """Rank of the Z-observable subspace generated by edge Z_i(t), t=0..T.

    The additive CA operator algebra sends Z_i -> Z^{row i of A} under one step
    in the Heisenberg convention (row 0..w-1 of the truncated open matrix A).
    We compute the span of ``row i of A^t`` for declared edge sites.  For a
    w-dimensional block the initial observable vector for Z_i is basis vector
    e_i, and its time-t image is e_i^T A^t (a row vector), same as the stacked
    observability rows.  Works for non-invertible A as an endomorphism of the
    abelian Z-subalgebra.
    """
    A = additive_open_matrix(a, b, c, w)
    if edge_sites is None:
        edge_sites = [0] if w == 1 else [0, w - 1]
    cur = [1 << i for i in edge_sites]
    rows = []
    for t in range(T + 1):
        rows.extend(cur)
        if t < T:
            cur = [row_mul_gf2(r, A, w) for r in cur]
    return gf2_rank(rows)


def frobenius_lhs(a: int, b: int, c: int, n: int, k: int) -> List[int]:
    """Ring matrix power A^{2^k} over GF(2)."""
    A = additive_ring_matrix(a, b, c, n)
    return gf2_mat_pow(A, n, 1 << k)


def frobenius_rhs(a: int, b: int, c: int, n: int, k: int) -> List[int]:
    """a L^{2^k} + b I + c R^{2^k} on the periodic ring (GF(2))."""
    shift = (1 << k) % n if n > 0 else 0
    rows = []
    for i in range(n):
        row = 0
        if b:
            row ^= 1 << i
        if a:
            row ^= 1 << ((i - shift) % n)
        if c:
            row ^= 1 << ((i + shift) % n)
        rows.append(row)
    return rows


def clifford_map_from_classical_matrix(n: int, F_rows: Sequence[int]) -> CliffordMap:
    """Clifford Heisenberg map for the permutation unitary U_F|x> = |F x>.

    For invertible F over GF(2): X_j -> X^{column j of F^{-1}},
    Z_k -> Z^{row k of F} (all phases 0), which is symplectic.
    """
    Finv = gf2_mat_inv(F_rows, n)
    if Finv is None:
        raise ValueError("classical linear map F is not invertible")
    images: List[Tuple[int, int]] = []
    # X_j images: column j of F^{-1}.
    for j in range(n):
        v = 0
        for i in range(n):
            if (Finv[i] >> j) & 1:
                v |= 1 << i
        images.append((v, 0))
    # Z_k images: row k of F.
    for k in range(n):
        v = 0
        for i in range(n):
            if (F_rows[k] >> i) & 1:
                v |= 1 << (n + i)
        images.append((v, 0))
    return CliffordMap(n, tuple(images), "classical_linear")


# ---------------------------------------------------------------------------
# QCA finite-ring model constructors
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CircuitQCA:
    name: str
    n_sites: int
    layers: Tuple[Tuple[Tuple[str, Tuple[int, ...]], ...], ...]
    layer_radii: Tuple[int, ...]
    step_radius: int
    periodic: bool = True


def _even_bonds(n: int, gate: str, control_left: bool = True):
    out = []
    for j in range(n // 2):
        a = 2 * j
        b = (2 * j + 1) % n
        out.append((gate, (a, b) if control_left else (b, a)))
    return tuple(out)


def _odd_bonds(n: int, gate: str, control_left: bool = True):
    out = []
    for j in range(n // 2):
        a = (2 * j + 1) % n
        b = (2 * j + 2) % n
        out.append((gate, (a, b) if control_left else (b, a)))
    return tuple(out)


def model_hadamard_cnot_ring(n: int) -> CircuitQCA:
    """Depth-3 Clifford QCA: H on even sites, then even-bond CNOT, then odd-bond CNOT.

    Period-2 unit cell (H on one sublattice) so |0...0> is not a fixed uniform
    superposition; this is the entangling Hadamard+CNOT brickwork example.
    """
    if n < 4 or n % 2 != 0:
        raise ValueError("ring size must be even and >= 4")
    layers = (
        tuple(("H", (2 * j,)) for j in range(n // 2)),
        _even_bonds(n, "CNOT"),
        _odd_bonds(n, "CNOT"),
    )
    return CircuitQCA("hadamard_cnot_ring", n, layers, (0, 1, 1), 2, True)


def model_cluster_ring(n: int) -> CircuitQCA:
    """Depth-3 Clifford QCA: H on all, even-bond CZ, odd-bond CZ (1D cluster prep)."""
    if n < 4 or n % 2 != 0:
        raise ValueError("ring size must be even and >= 4")
    layers = (
        tuple(("H", (i,)) for i in range(n)),
        _even_bonds(n, "CZ"),
        _odd_bonds(n, "CZ"),
    )
    return CircuitQCA("cluster_ring", n, layers, (0, 1, 1), 2, True)


def model_cnot_ladder_ring(n: int) -> CircuitQCA:
    """Depth-2 CNOT-ladder QCA (linear reversible, preserves Z-subspace)."""
    if n < 4 or n % 2 != 0:
        raise ValueError("ring size must be even and >= 4")
    layers = (
        _even_bonds(n, "CNOT"),
        _odd_bonds(n, "CNOT"),
    )
    return CircuitQCA("cnot_ladder_ring", n, layers, (1, 1), 2, True)


def model_swap_ring(n: int) -> CircuitQCA:
    """Depth-1 SWAP QCA on even bonds."""
    if n < 4 or n % 2 != 0:
        raise ValueError("ring size must be even and >= 4")
    layers = (_even_bonds(n, "SWAP"),)
    return CircuitQCA("swap_ring", n, layers, (1,), 1, True)


def clifford_map_of_circuit_qca(model: CircuitQCA) -> CliffordMap:
    m = circuit_clifford_map(model.n_sites, model.layers)
    return CliffordMap(model.n_sites, m.images, model.name)


def qca_step_map(model: CircuitQCA, steps: int) -> CliffordMap:
    """Heisenberg map of ``steps`` applications of the QCA step."""
    base = clifford_map_of_circuit_qca(model)
    return CliffordMap(model.n_sites, clifford_map_power(base, steps).images, model.name)


def support_set_of_map_image(m: CliffordMap, basis_index: int) -> Tuple[int, ...]:
    v, _p = apply_map_to_pauli(m, 1 << basis_index, 0)
    return pauli_support(v, m.n)


def max_image_support(m: CliffordMap, site: int) -> int:
    """Max number of sites in support of X_site and Z_site images."""
    mx = 0
    for basis_index in (site, m.n + site):
        mx = max(mx, len(support_set_of_map_image(m, basis_index)))
    return mx


def cyclic_distance_on_ring(a: int, b: int, n: int) -> int:
    d = (a - b) % n
    return min(d, n - d)


def propagation_radius_of_map(m: CliffordMap, origin: int = 0) -> int:
    """Max cyclic ring distance from origin of sites in images of X_origin, Z_origin."""
    mx = 0
    for basis_index in (origin, m.n + origin):
        sup = support_set_of_map_image(m, basis_index)
        for s in sup:
            mx = max(mx, cyclic_distance_on_ring(s, origin, m.n))
    return mx


def causality_cone_sites(origin: int, radius: int, n: int) -> Tuple[int, ...]:
    out = set()
    for i in range(origin - radius, origin + radius + 1):
        out.add(i % n)
    return tuple(sorted(out))


def no_signaling_check(symplectic_map: CliffordMap, region_A: Sequence[int], region_B: Sequence[int], n: int):
    """Check that forward evolution of any Pauli on B stays outside A when
    cyclic distances exceed the stated light-cone separation (caller ensures)."""
    A = set(region_A)
    for q in region_B:
        for basis_index in (q, n + q):
            sup = set(support_set_of_map_image(symplectic_map, basis_index))
            if sup & A:
                return False
    return True
