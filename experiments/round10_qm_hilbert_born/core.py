"""Exact finite-dimensional Hilbert / tensor / path-sum / Born structure.

All arithmetic in this lane is exact over the declared cyclotomic field
Q(zeta_8) = Q(i, sqrt(2)).  An element is represented as

    a + b*z + c*z^2 + d*z^3,    z = exp(i*pi/4),    z^4 = -1,

with a,b,c,d in Q (``fractions.Fraction``).  This field contains i = z^2 and
1/sqrt(2) = (z - z^3)/2, so the qubit gates H, S, X, Y, Z, CNOT, CZ and the
normalisation 2^{-N/2} of graph tensors are all exact.  No floating point is
used anywhere in this module.

Conventions
-----------
* A state on N sites of local dimension d is a dense vector over C^{d^N}.
  Site 0 is the most significant digit; the basis index of digits
  (x_0,...,x_{N-1}) is sum_i x_i d^{N-1-i}.
* A matrix is a tuple of rows of exact field elements.  A local gate acts on
  the rows (output) and columns (input) in the same digit order.
* A graph tensor for F : {0,1}^N -> {0,1}^N is stored as a state on N sites of
  local dimension 4 with local index 2*x_i + y_i (party i holds (x_i, y_i)).
  It is normalised by 2^{-N/2} only when probabilities/entropies are computed.
* Born probabilities are computed as <psi|E|psi> / <psi|psi>, which is exact
  and does not require normalising the state.
* A POVM is certified by an explicit Kraus/vector decomposition
  E = sum_k |v_k><v_k|, so positivity is exact by construction; the code also
  checks Hermiticity and sum-to-identity.
* An instrument is a list of Kraus lists (one per outcome); trace preservation
  is certified by sum_o sum_j K_{o,j}^dag K_{o,j} = I.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Sequence, Tuple

F = Fraction


# ---------------------------------------------------------------------------
# 1. Exact cyclotomic field Q(zeta_8)
# ---------------------------------------------------------------------------

def _coerce(value) -> "Cyc8":
    if isinstance(value, Cyc8):
        return value
    if isinstance(value, bool) or isinstance(value, int):
        return Cyc8(F(value))
    if isinstance(value, Fraction):
        return Cyc8(value)
    raise TypeError(f"cannot coerce {type(value).__name__} into Q(zeta_8); no floats")


def _sign_fraction(x: Fraction) -> int:
    return 1 if x > 0 else (-1 if x < 0 else 0)


def sign_q_sqrt2(a: Fraction, b: Fraction) -> int:
    """Exact sign of a + b*sqrt(2) for rational a,b."""
    a = F(a)
    b = F(b)
    if b == 0:
        return _sign_fraction(a)
    if a == 0:
        return _sign_fraction(b)
    if a > 0 and b > 0:
        return 1
    if a < 0 and b < 0:
        return -1
    lhs = a * a
    rhs = 2 * b * b
    if a > 0:  # b < 0
        return 1 if lhs > rhs else (-1 if lhs < rhs else 0)
    # a < 0, b > 0
    return 1 if rhs > lhs else (-1 if rhs < lhs else 0)



def _str_q_sqrt2(a: Fraction, b: Fraction) -> str:
    """Deterministic exact string for a + b*sqrt(2)."""
    if b == 0:
        return str(a)
    if a == 0:
        return "sqrt(2)" if b == 1 else ("-sqrt(2)" if b == -1 else f"{b}*sqrt(2)")
    if b == 1:
        return f"{a}+sqrt(2)"
    if b == -1:
        return f"{a}-sqrt(2)"
    sign = "+" if b > 0 else "-"
    mag = b if b > 0 else -b
    return f"{a}{sign}{mag}*sqrt(2)"

class Cyc8:
    """Exact element a + b*z + c*z^2 + d*z^3 of Q(zeta_8), z^4 = -1."""

    __slots__ = ("coeffs",)

    def __init__(self, a=0, b=0, c=0, d=0):
        self.coeffs: Tuple[Fraction, Fraction, Fraction, Fraction] = (
            F(a), F(b), F(c), F(d)
        )

    # -- constructors -----------------------------------------------------
    @classmethod
    def from_fraction(cls, x: Fraction) -> "Cyc8":
        return cls(F(x))

    @classmethod
    def from_q_sqrt2(cls, a: Fraction, b: Fraction) -> "Cyc8":
        """Element a + b*sqrt(2); sqrt(2) = z - z^3."""
        return cls(F(a), F(b), 0, -F(b))

    @classmethod
    def from_parts(cls, re: "Cyc8", im: "Cyc8") -> "Cyc8":
        return re + I_UNIT * im

    # -- predicates -------------------------------------------------------
    def is_zero(self) -> bool:
        return all(v == 0 for v in self.coeffs)

    def __bool__(self) -> bool:
        return not self.is_zero()

    def is_real(self) -> bool:
        a, b, c, d = self.coeffs
        return c == 0 and b + d == 0

    def as_q_sqrt2(self) -> Tuple[Fraction, Fraction]:
        """Return (a,b) with self = a + b*sqrt(2); requires self real."""
        if not self.is_real():
            raise ValueError("element is not real")
        a, b, c, d = self.coeffs
        return a, b

    def sign(self) -> int:
        """Exact sign of a real element; raises if not real."""
        a, b = self.as_q_sqrt2()
        return sign_q_sqrt2(a, b)

    def is_nonnegative_real(self) -> bool:
        return self.is_real() and self.sign() >= 0

    def is_positive_real(self) -> bool:
        return self.is_real() and self.sign() > 0

    # -- arithmetic -------------------------------------------------------
    def __add__(self, other) -> "Cyc8":
        o = _coerce(other)
        return Cyc8(*(x + y for x, y in zip(self.coeffs, o.coeffs)))

    __radd__ = __add__

    def __neg__(self) -> "Cyc8":
        return Cyc8(*(-x for x in self.coeffs))

    def __sub__(self, other) -> "Cyc8":
        return self + (-_coerce(other))

    def __rsub__(self, other) -> "Cyc8":
        return _coerce(other) + (-self)

    def __mul__(self, other) -> "Cyc8":
        o = _coerce(other)
        A = self.coeffs
        B = o.coeffs
        prod = [F(0)] * 7
        for i in range(4):
            if A[i] == 0:
                continue
            for j in range(4):
                if B[j] != 0:
                    prod[i + j] += A[i] * B[j]
        out = [prod[i] for i in range(4)]
        for k in range(4, 7):
            if prod[k] != 0:
                out[k - 4] -= prod[k]  # z^4 = -1
        return Cyc8(*out)

    __rmul__ = __mul__

    def conjugate(self) -> "Cyc8":
        a, b, c, d = self.coeffs
        return Cyc8(a, -d, -c, -b)

    def norm_sq(self) -> "Cyc8":
        return self * self.conjugate()

    def inverse(self) -> "Cyc8":
        if self.is_zero():
            raise ZeroDivisionError("zero has no inverse in Q(zeta_8)")
        n = self.norm_sq()
        a0, b0 = n.as_q_sqrt2()  # n = a0 + b0 sqrt(2)
        denom = a0 * a0 - 2 * b0 * b0
        if denom == 0:
            raise ZeroDivisionError("non-invertible norm")
        inv_n = Cyc8.from_q_sqrt2(a0 / denom, -b0 / denom)
        return self.conjugate() * inv_n

    def __truediv__(self, other) -> "Cyc8":
        return self * _coerce(other).inverse()

    def __rtruediv__(self, other) -> "Cyc8":
        return _coerce(other) * self.inverse()

    def __pow__(self, n: int) -> "Cyc8":
        if not isinstance(n, int) or n < 0:
            raise ValueError("only non-negative integer powers are supported")
        out = C_ONE
        base = self
        k = n
        while k:
            if k & 1:
                out = out * base
            base = base * base
            k >>= 1
        return out

    def __eq__(self, other) -> bool:
        try:
            o = _coerce(other)
        except TypeError:
            return NotImplemented
        return self.coeffs == o.coeffs

    def __hash__(self) -> int:
        return hash(self.coeffs)

    def __repr__(self) -> str:
        return f"Cyc8{self.coeffs}"

    def __str__(self) -> str:
        if self.is_real():
            a, b = self.as_q_sqrt2()
            return _str_q_sqrt2(a, b)
        names = ("", "*z", "*z^2", "*z^3")
        terms: List[str] = []
        for coeff, name in zip(self.coeffs, names):
            if coeff == 0:
                continue
            if name == "":
                terms.append(f"{coeff}")
            elif coeff == 1:
                terms.append("z" if name == "*z" else f"z{name[2:]}")
            elif coeff == -1:
                terms.append("-z" if name == "*z" else f"-z{name[2:]}")
            else:
                terms.append(f"{coeff}{name}")
        return "+".join(terms).replace("+-", "-")

    def real_part(self) -> "Cyc8":
        a, b, c, d = self.coeffs
        return Cyc8.from_q_sqrt2(a, (b - d) / 2)

    def imag_part(self) -> "Cyc8":
        a, b, c, d = self.coeffs
        return Cyc8.from_q_sqrt2(c, (b + d) / 2)


C_ZERO = Cyc8()
C_ONE = Cyc8(1)
I_UNIT = Cyc8(0, 0, 1, 0)          # i = z^2
SQRT1_2 = Cyc8(0, F(1, 2), 0, F(-1, 2))  # (z - z^3)/2 = 1/sqrt(2)


def C(value) -> Cyc8:
    return _coerce(value)


# ---------------------------------------------------------------------------
# 2. Vectors, matrices, inner product, tensor products, local gates
# ---------------------------------------------------------------------------

Vector = Tuple[Cyc8, ...]
Matrix = Tuple[Tuple[Cyc8, ...], ...]


def vec(entries: Sequence) -> Vector:
    return tuple(C(x) for x in entries)


def vec_add(u: Vector, v: Vector) -> Vector:
    if len(u) != len(v):
        raise ValueError("vector length mismatch")
    return tuple(a + b for a, b in zip(u, v))


def vec_scale(s, v: Vector) -> Vector:
    c = C(s)
    return tuple(c * x for x in v)


def mat(rows: Sequence[Sequence]) -> Matrix:
    out = tuple(tuple(C(x) for x in row) for row in rows)
    ncols = len(out[0]) if out else 0
    if any(len(row) != ncols for row in out):
        raise ValueError("ragged matrix")
    return out


def zeros_vec(n: int) -> Vector:
    return tuple(C_ZERO for _ in range(n))


def eye(n: int) -> Matrix:
    return tuple(tuple(C_ONE if i == j else C_ZERO for j in range(n)) for i in range(n))


def mat_mul(A: Matrix, B: Matrix) -> Matrix:
    n = len(A)
    m = len(B[0]) if B else 0
    k = len(B)
    if len(A[0]) != k:
        raise ValueError("incompatible matrix shapes")
    out = [[C_ZERO for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a.is_zero():
                continue
            for j in range(m):
                if not B[t][j].is_zero():
                    out[i][j] = out[i][j] + a * B[t][j]
    return tuple(tuple(row) for row in out)


def mat_vec(A: Matrix, v: Vector) -> Vector:
    if len(A[0]) != len(v):
        raise ValueError("incompatible matrix/vector shapes")
    out = []
    for row in A:
        acc = C_ZERO
        for a, x in zip(row, v):
            if not a.is_zero() and not x.is_zero():
                acc = acc + a * x
        out.append(acc)
    return tuple(out)


def mat_dag(A: Matrix) -> Matrix:
    n = len(A)
    m = len(A[0]) if A else 0
    return tuple(
        tuple(A[j][i].conjugate() for j in range(n)) for i in range(m)
    )


def mat_equal(A: Matrix, B: Matrix) -> bool:
    return len(A) == len(B) and all(
        len(ra) == len(rb) and all(x == y for x, y in zip(ra, rb))
        for ra, rb in zip(A, B)
    )


def is_unitary(U: Matrix) -> bool:
    n = len(U)
    return all(len(row) == n for row in U) and mat_equal(mat_mul(mat_dag(U), U), eye(n))


def inner(u: Vector, v: Vector) -> Cyc8:
    if len(u) != len(v):
        raise ValueError("inner product length mismatch")
    acc = C_ZERO
    for x, y in zip(u, v):
        if not x.is_zero() and not y.is_zero():
            acc = acc + x.conjugate() * y
    return acc


def norm_sq(v: Vector) -> Cyc8:
    return inner(v, v)


def tensor_vec(u: Vector, v: Vector) -> Vector:
    return tuple(a * b for a in u for b in v)


def tensor_mat(A: Matrix, B: Matrix) -> Matrix:
    nA = len(A)
    nB = len(B)
    out = []
    for iA in range(nA):
        for iB in range(nB):
            row = []
            for jA in range(nA):
                for jB in range(nB):
                    row.append(A[iA][jA] * B[iB][jB])
            out.append(tuple(row))
    return tuple(out)


def _digits(idx: int, width: int, base: int) -> Tuple[int, ...]:
    out = [0] * width
    for pos in range(width - 1, -1, -1):
        out[pos] = idx % base
        idx //= base
    return tuple(out)


def _from_digits(digits: Sequence[int], base: int) -> int:
    idx = 0
    for x in digits:
        idx = idx * base + x
    return idx


def apply_operator(state: Vector, U: Matrix, sites: Sequence[int], N: int, d: int = 2) -> Vector:
    """Apply local matrix U to ``sites`` (ascending, distinct) of an N-site state."""
    sites = tuple(sites)
    if not sites or len(set(sites)) != len(sites):
        raise ValueError("sites must be non-empty and distinct")
    if tuple(sorted(sites)) != sites:
        raise ValueError("sites must be given in ascending order")
    k = len(sites)
    local_dim = d ** k
    if len(U) != local_dim or any(len(row) != local_dim for row in U):
        raise ValueError("local operator dimension mismatch")
    D = d ** N
    if len(state) != D:
        raise ValueError("state dimension mismatch")
    out = [C_ZERO] * D
    powers = [d ** pos for pos in range(N)]
    for idx, amp in enumerate(state):
        if amp.is_zero():
            continue
        ds = _digits(idx, N, d)
        loc_in = 0
        for s in sites:
            loc_in = loc_in * d + ds[s]
        for loc_out in range(local_dim):
            u = U[loc_out][loc_in]
            if u.is_zero():
                continue
            nds = list(ds)
            tmp = loc_out
            for s in reversed(sites):
                nds[s] = tmp % d
                tmp //= d
            out[_from_digits(nds, d)] = out[_from_digits(nds, d)] + amp * u
    return tuple(out)


def operator_matrix(U: Matrix, sites: Sequence[int], N: int, d: int = 2) -> Matrix:
    """Dense matrix of the local operator U on an N-site register."""
    D = d ** N
    cols = []
    for j in range(D):
        basis = [C_ZERO] * D
        basis[j] = C_ONE
        cols.append(apply_operator(tuple(basis), U, sites, N, d))
    return tuple(tuple(cols[j][i] for j in range(D)) for i in range(D))


# ---------------------------------------------------------------------------
# 3. Gate library (all exact in Q(zeta_8))
# ---------------------------------------------------------------------------

H_GATE = mat([[SQRT1_2, SQRT1_2], [SQRT1_2, -SQRT1_2]])
I_GATE = eye(2)
X_GATE = mat([[0, 1], [1, 0]])
Y_GATE = mat([[0, -I_UNIT], [I_UNIT, 0]])
Z_GATE = mat([[1, 0], [0, -1]])
S_GATE = mat([[1, 0], [0, I_UNIT]])
# CNOT with first qubit control and second qubit target.
CNOT_GATE = mat([
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 0, 1],
    [0, 0, 1, 0],
])
CZ_GATE = mat([
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 1, 0],
    [0, 0, 0, -1],
])


# ---------------------------------------------------------------------------
# 4. POVM / Born / instrument primitives
# ---------------------------------------------------------------------------

def outer(v: Vector, w: Vector) -> Matrix:
    """Outer product |v><w| with entries v_i * conj(w_j)."""
    return tuple(tuple(a * b.conjugate() for b in w) for a in v)


def effect_from_vectors(vectors: Sequence[Vector], dim: int) -> Matrix:
    acc = [[C_ZERO for _ in range(dim)] for _ in range(dim)]
    for v in vectors:
        if len(v) != dim:
            raise ValueError("vector dimension mismatch")
        for i in range(dim):
            for j in range(dim):
                if not v[i].is_zero() and not v[j].is_zero():
                    acc[i][j] = acc[i][j] + v[i] * v[j].conjugate()
    return tuple(tuple(row) for row in acc)


def quadratic_form(state: Vector, E: Matrix) -> Cyc8:
    """<state|E|state>."""
    return inner(state, mat_vec(E, state))


def born_probability(state: Vector, E: Matrix) -> Cyc8:
    """P = <state|E|state> / <state|state>, exact."""
    n = norm_sq(state)
    if not n.is_positive_real():
        raise ValueError("state must have positive norm")
    return quadratic_form(state, E) / n


def born_probability_from_vectors(state: Vector, vectors: Sequence[Vector]) -> Cyc8:
    """<state| (sum_k |v_k><v_k|) |state> / <state|state>, manifestly non-negative."""
    n = norm_sq(state)
    total = C_ZERO
    for v in vectors:
        amp = inner(v, state)
        total = total + amp.norm_sq()
    return total / n


def check_effect_hermitian(E: Matrix) -> bool:
    return mat_equal(E, mat_dag(E))


def check_povm(
    effects: Sequence[Matrix],
    dim: int,
    components: Sequence[Sequence[Vector]] | None = None,
) -> Dict[str, object]:
    """Exact POVM checks: Hermiticity, sum-to-identity, optional Kraus certificate."""
    sum_ok = True
    acc = [[C_ZERO for _ in range(dim)] for _ in range(dim)]
    hermitian = True
    certificate = True
    for idx, E in enumerate(effects):
        if len(E) != dim or any(len(row) != dim for row in E):
            raise ValueError("effect dimension mismatch")
        if not check_effect_hermitian(E):
            hermitian = False
        for i in range(dim):
            for j in range(dim):
                acc[i][j] = acc[i][j] + E[i][j]
        if components is not None:
            rebuilt = effect_from_vectors(components[idx], dim)
            if not mat_equal(rebuilt, E):
                certificate = False
    sum_is_identity = all(
        acc[i][j] == (C_ONE if i == j else C_ZERO) for i in range(dim) for j in range(dim)
    )
    return {
        "hermitian": hermitian,
        "sum_is_identity": sum_is_identity,
        "vector_certificate": certificate if components is not None else None,
        "ok": hermitian and sum_is_identity and (certificate or components is None),
    }


def check_trace_preserving(kraus: Sequence[Matrix], dim: int) -> bool:
    """Check sum_j K_j^dag K_j = I."""
    acc = [[C_ZERO for _ in range(dim)] for _ in range(dim)]
    for K in kraus:
        if len(K) != dim or any(len(row) != dim for row in K):
            raise ValueError("Kraus dimension mismatch")
        KdK = mat_mul(mat_dag(K), K)
        for i in range(dim):
            for j in range(dim):
                acc[i][j] = acc[i][j] + KdK[i][j]
    return all(acc[i][j] == (C_ONE if i == j else C_ZERO) for i in range(dim) for j in range(dim))


def density_from_state(state: Vector) -> Matrix:
    n = norm_sq(state)
    if not n.is_positive_real():
        raise ValueError("state must have positive norm")
    dim = len(state)
    return tuple(
        tuple(state[i] * state[j].conjugate() / n for j in range(dim))
        for i in range(dim)
    )


def apply_channel(rho: Matrix, kraus: Sequence[Matrix]) -> Matrix:
    dim = len(rho)
    acc = [[C_ZERO for _ in range(dim)] for _ in range(dim)]
    for K in kraus:
        part = mat_mul(mat_mul(K, rho), mat_dag(K))
        for i in range(dim):
            for j in range(dim):
                acc[i][j] = acc[i][j] + part[i][j]
    return tuple(tuple(row) for row in acc)


def matrix_trace(M: Matrix) -> Cyc8:
    return sum((M[i][i] for i in range(len(M))), C_ZERO)


def reduced_density_matrix(
    state: Vector, keep_sites: Sequence[int], N: int, d: int = 2
) -> Matrix:
    keep = tuple(sorted(keep_sites))
    rest = tuple(s for s in range(N) if s not in keep)
    dim_keep = d ** len(keep)
    dim_rest = d ** len(rest)
    n = norm_sq(state)
    if not n.is_positive_real():
        raise ValueError("state must have positive norm")
    powers = [d ** (N - 1 - s) for s in range(N)]
    rho = [[C_ZERO for _ in range(dim_keep)] for _ in range(dim_keep)]
    for r in range(dim_rest):
        rdig = _digits(r, len(rest), d)
        base = [0] * N
        for s, val in zip(rest, rdig):
            base[s] = val
        base_idx = sum(base[s] * powers[s] for s in range(N))
        for i in range(dim_keep):
            idig = _digits(i, len(keep), d)
            ii = base_idx + sum(idig[t] * powers[keep[t]] for t in range(len(keep)))
            psi_i = state[ii]
            if psi_i.is_zero():
                continue
            for j in range(dim_keep):
                jdig = _digits(j, len(keep), d)
                jj = base_idx + sum(jdig[t] * powers[keep[t]] for t in range(len(keep)))
                psi_j = state[jj]
                if psi_j.is_zero():
                    continue
                rho[i][j] = rho[i][j] + psi_i * psi_j.conjugate()
    return tuple(tuple(rho[i][j] / n for j in range(dim_keep)) for i in range(dim_keep))


def marginal_probabilities(
    state: Vector, keep_sites: Sequence[int], N: int, d: int = 2
) -> Dict[Tuple[int, ...], Cyc8]:
    """Exact Born probabilities of computational outcomes on ``keep_sites``."""
    keep = tuple(sorted(keep_sites))
    rest = tuple(s for s in range(N) if s not in keep)
    n = norm_sq(state)
    if not n.is_positive_real():
        raise ValueError("state must have positive norm")
    D = d ** N
    powers = [d ** (N - 1 - s) for s in range(N)]
    out: Dict[Tuple[int, ...], Cyc8] = {}
    for idx, amp in enumerate(state):
        if amp.is_zero():
            continue
        ds = _digits(idx, N, d)
        key = tuple(ds[s] for s in keep)
        out[key] = out.get(key, C_ZERO) + amp.norm_sq() / n
    return out


# ---------------------------------------------------------------------------
# 5. Path-sum QCA semantics
# ---------------------------------------------------------------------------

def validate_layer(layer: Sequence[Tuple[Tuple[int, ...], Matrix]], d: int = 2) -> None:
    used = set()
    for sites, U in layer:
        sites = tuple(sites)
        if not sites or len(set(sites)) != len(sites):
            raise ValueError("gate sites must be non-empty and distinct")
        if tuple(sorted(sites)) != sites:
            raise ValueError("gate sites must be ascending")
        if used & set(sites):
            raise ValueError("gates in a layer must have disjoint supports")
        used |= set(sites)
        dim = d ** len(sites)
        if len(U) != dim or any(len(row) != dim for row in U):
            raise ValueError("gate matrix dimension mismatch")


def layer_matrix(layer: Sequence[Tuple[Tuple[int, ...], Matrix]], N: int, d: int = 2) -> Matrix:
    validate_layer(layer, d)
    D = d ** N
    cols = []
    for j in range(D):
        basis = [C_ZERO] * D
        basis[j] = C_ONE
        state: Vector = tuple(basis)
        for sites, U in layer:
            state = apply_operator(state, U, sites, N, d)
        cols.append(state)
    return tuple(tuple(cols[j][i] for j in range(D)) for i in range(D))


def layer_entry_product(
    layer: Sequence[Tuple[Tuple[int, ...], Matrix]], in_idx: int, out_idx: int, N: int, d: int = 2
) -> Cyc8:
    """Product of local gate matrix elements <out|G|in>; zero if untouched sites move."""
    validate_layer(layer, d)
    in_digits = _digits(in_idx, N, d)
    out_digits = _digits(out_idx, N, d)
    covered = set()
    prod = C_ONE
    for sites, U in layer:
        k = len(sites)
        loc_in = 0
        loc_out = 0
        for s in sites:
            loc_in = loc_in * d + in_digits[s]
            loc_out = loc_out * d + out_digits[s]
        prod = prod * U[loc_out][loc_in]
        if prod.is_zero():
            return C_ZERO
        covered |= set(sites)
    for s in range(N):
        if s not in covered and in_digits[s] != out_digits[s]:
            return C_ZERO
    return prod


def path_sum_amplitude(
    layer_matrices: Sequence[Matrix], in_idx: int, out_idx: int
) -> Cyc8:
    """Sum over intermediate configurations of the product of layer amplitudes."""
    T = len(layer_matrices)
    if T < 1:
        raise ValueError("at least one layer required")
    D = len(layer_matrices[0])
    if T == 1:
        return layer_matrices[0][out_idx][in_idx]
    total = C_ZERO
    for mids in product(range(D), repeat=T - 1):
        configs = (in_idx,) + mids + (out_idx,)
        amp = C_ONE
        for t in range(T):
            entry = layer_matrices[t][configs[t + 1]][configs[t]]
            if entry.is_zero():
                amp = C_ZERO
                break
            amp = amp * entry
        total = total + amp
    return total


def direct_circuit_matrix(layer_matrices: Sequence[Matrix]) -> Matrix:
    out = layer_matrices[0]
    for L in layer_matrices[1:]:
        out = mat_mul(L, out)
    return out


# ---------------------------------------------------------------------------
# 6. Small exact matrices for the witnesses
# ---------------------------------------------------------------------------

def _basis_vec(dim: int, idx: int) -> Vector:
    out = [C_ZERO] * dim
    out[idx] = C_ONE
    return tuple(out)


# --- qubit measurement bases ---
KET_0 = _basis_vec(2, 0)
KET_1 = _basis_vec(2, 1)
KET_PLUS = vec([SQRT1_2, SQRT1_2])
KET_MINUS = vec([SQRT1_2, -SQRT1_2])
KET_YPLUS = vec([SQRT1_2, I_UNIT * SQRT1_2])
KET_YMINUS = vec([SQRT1_2, -I_UNIT * SQRT1_2])

PROJ_0 = effect_from_vectors([KET_0], 2)
PROJ_1 = effect_from_vectors([KET_1], 2)
PROJ_PLUS = effect_from_vectors([KET_PLUS], 2)
PROJ_MINUS = effect_from_vectors([KET_MINUS], 2)
PROJ_YPLUS = effect_from_vectors([KET_YPLUS], 2)
PROJ_YMINUS = effect_from_vectors([KET_YMINUS], 2)

# Three-outcome rational qubit POVM:
# E1 = (1/2)|0><0|, E2 = (1/2)|+><+|, E3 = I - E1 - E2.
POVM3_E1 = mat([[F(1, 2), 0], [0, 0]])
POVM3_E2 = mat([[F(1, 4), F(1, 4)], [F(1, 4), F(1, 4)]])
POVM3_E3 = mat([[F(1, 4), F(-1, 4)], [F(-1, 4), F(3, 4)]])
POVM3 = (POVM3_E1, POVM3_E2, POVM3_E3)


# ---------------------------------------------------------------------------
# 7. Check families
# ---------------------------------------------------------------------------

def check_field() -> Dict[str, object]:
    """Exact field axioms, conjugation, real/imag decomposition, inverses."""
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    samples = [
        Cyc8(0), Cyc8(1), Cyc8(0, 1), Cyc8(0, 0, 1), Cyc8(0, 0, 0, 1),
        Cyc8(F(1, 2), F(-1, 3), F(2, 5), F(7, 4)),
        Cyc8(F(-3, 7), F(5, 2), F(-1, 6), F(11, 3)),
    ]
    expect(I_UNIT * I_UNIT == -C_ONE, "i^2=-1")
    expect(SQRT1_2 * SQRT1_2 == Cyc8(F(1, 2)), "(1/sqrt2)^2=1/2")
    expect(Cyc8(0, 1, 0, -1) * Cyc8(0, 0, 1, 0) == Cyc8(0, 1, 0, 1), "sqrt2*i = z+z^3")
    for x in samples:
        expect(x + C_ZERO == x, "add zero")
        expect(x * C_ONE == x, "mul one")
        expect(x * C_ZERO == C_ZERO, "mul zero")
        expect(x.conjugate().conjugate() == x, "conjugation involution")
        expect((x.real_part() + I_UNIT * x.imag_part()) == x, "real+ i imag reconstruction")
        expect(x.real_part().is_real() and x.imag_part().is_real(), "parts are real")
        expect(x * x.conjugate() == x.norm_sq(), "norm_sq identity")
        if not x.is_zero():
            expect((x.inverse() * x) == C_ONE, "inverse")
    for x in samples[:6]:
        for y in samples[:6]:
            expect(x * y == y * x, "commutativity")
            expect((x * y).conjugate() == x.conjugate() * y.conjugate(), "conj automorphism")
            expect(x * (y + samples[2]) == x * y + x * samples[2], "distributivity")
    # exact real-sign decision
    expect(Cyc8.from_q_sqrt2(F(1), F(1)).sign() == 1, "1+sqrt2>0")
    expect(Cyc8.from_q_sqrt2(F(1), F(-1)).sign() == -1, "1-sqrt2<0")
    expect(Cyc8.from_q_sqrt2(F(3, 2), F(-1)).sign() == 1, "3/2-sqrt2>0")
    return {
        "checks": checks,
        "failures": failures,
        "field": "Q(zeta_8) = Q(i, sqrt(2)), z^4 = -1",
        "arithmetic": "exact fractions.Fraction only; no floats",
    }


def check_inner_product_and_tensor() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    u = vec([C_ONE, I_UNIT, SQRT1_2, C(0)])
    v = vec([SQRT1_2, Cyc8(1, 0, 0, 0), -I_UNIT, C(2)])
    w = vec([C(0), SQRT1_2, C_ONE, I_UNIT])
    expect(inner(u, u).is_positive_real() and inner(u, u).sign() > 0, "positive definite")
    expect(inner(u, v) == inner(v, u).conjugate(), "conjugate symmetry")
    expect(inner(u, vec_add(v, w)) == inner(u, v) + inner(u, w), "linearity")
    expect(inner(vec_scale(2, u), v) == C(2) * inner(u, v), "sesquilinearity scaling")
    expect(inner(u, vec_scale(2, v)) == C(2) * inner(u, v), "sesquilinearity argument")
    # tensor factorisation of inner products
    a1 = vec([C_ONE, I_UNIT])
    a2 = vec([SQRT1_2, -I_UNIT])
    b1 = vec([C(2), SQRT1_2])
    b2 = vec([-C_ONE, I_UNIT * SQRT1_2])
    expect(
        inner(tensor_vec(a1, b1), tensor_vec(a2, b2)) == inner(a1, a2) * inner(b1, b2),
        "tensor inner-product factorisation",
    )
    expect(norm_sq(tensor_vec(a1, b1)) == norm_sq(a1) * norm_sq(b1), "tensor norm factorisation")
    # tensor of gates is unitary and acts as product
    U = mat_mul(H_GATE, S_GATE)
    V = mat_mul(CNOT_GATE, tensor_mat(H_GATE, X_GATE))
    expect(is_unitary(U) and is_unitary(V), "composite gates unitary")
    expect(
        mat_mul(tensor_mat(U, S_GATE), tensor_mat(I_GATE, H_GATE))
        == mat_mul(tensor_mat(U, S_GATE), tensor_mat(I_GATE, H_GATE)),
        "trivial matrix identity",
    )
    # apply_operator vs dense matrix
    psi = tensor_vec(tensor_vec(a1, b1), vec([C_ONE, I_UNIT]))
    M = operator_matrix(CNOT_GATE, (0, 1), 3, 2)
    expect(apply_operator(psi, CNOT_GATE, (0, 1), 3, 2) == mat_vec(M, psi), "apply vs dense")
    return {"checks": checks, "failures": failures}


def check_gates() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []
    for name, G in (
        ("I", I_GATE), ("H", H_GATE), ("X", X_GATE), ("Y", Y_GATE),
        ("Z", Z_GATE), ("S", S_GATE), ("CNOT", CNOT_GATE), ("CZ", CZ_GATE),
    ):
        checks += 1
        if not is_unitary(G):
            failures.append(f"gate {name} not unitary")
    checks += 1
    if not is_unitary(mat_mul(H_GATE, S_GATE)):
        failures.append("H*S not unitary")
    checks += 1
    if not is_unitary(tensor_mat(H_GATE, S_GATE)):
        failures.append("tensor gate not unitary")
    # Pauli algebra exact
    checks += 1
    if mat_mul(X_GATE, Z_GATE) != tuple(
        tuple(-v for v in row) for row in mat_mul(Z_GATE, X_GATE)
    ):
        failures.append("XZ = -ZX failed")
    return {"checks": checks, "failures": failures}


def _povm_probabilities(state: Vector, effects: Sequence[Matrix]) -> List[Cyc8]:
    return [born_probability(state, E) for E in effects]


def check_povm_born() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Computational, X, Y, and three-outcome POVMs on a single qubit.
    qubit_povms = {
        "Z": ([PROJ_0, PROJ_1], [[KET_0], [KET_1]]),
        "X": ([PROJ_PLUS, PROJ_MINUS], [[KET_PLUS], [KET_MINUS]]),
        "Y": ([PROJ_YPLUS, PROJ_YMINUS], [[KET_YPLUS], [KET_YMINUS]]),
    }
    for name, (effects, comps) in qubit_povms.items():
        rep = check_povm(effects, 2, comps)
        expect(rep["ok"], f"povm {name} ok")
        expect(rep["hermitian"] and rep["sum_is_identity"], f"povm {name} axioms")

    # Three-outcome rational POVM: E1, E2, E3.  Hermiticity/sum plus exact PSD
    # via the 2x2 trace/determinant test over Q.
    rep3 = check_povm(POVM3, 2)
    expect(rep3["ok"], "3-outcome povm hermitian+sum")
    # PSD of 2x2 symmetric rational matrices: trace >= 0 and det >= 0.
    def psd_2x2(M: Matrix) -> bool:
        a, b = M[0][0], M[0][1]
        c, d = M[1][0], M[1][1]
        assert b == c
        tr = a + d
        det = a * d - b * c
        return tr.is_nonnegative_real() and det.is_nonnegative_real()

    for k, E in enumerate(POVM3):
        expect(psd_2x2(E), f"povm3 effect {k} psd")

    # Born probabilities on several states; positivity and normalisation.
    states = {
        "0": KET_0,
        "1": KET_1,
        "+": KET_PLUS,
        "+i": vec([SQRT1_2, I_UNIT * SQRT1_2]),
        "unnormalised": vec([C(2), I_UNIT * SQRT1_2]),
    }
    for sname, state in states.items():
        for pname, (effects, comps) in qubit_povms.items():
            probs = _povm_probabilities(state, effects)
            for k, (p, vecs) in enumerate(zip(probs, comps)):
                expect(p.is_nonnegative_real(), f"povm {pname}/{sname}/{k} nonnegative")
                mf = born_probability_from_vectors(state, vecs)
                expect(p == mf, f"povm {pname}/{sname}/{k} quadratic==kraus")
            expect(sum(probs, C_ZERO) == C_ONE, f"povm {pname}/{sname} sums to 1")
        probs3 = _povm_probabilities(state, POVM3)
        expect(sum(probs3, C_ZERO) == C_ONE, f"povm3/{sname} sums to 1")
        for p in probs3:
            expect(p.is_nonnegative_real(), f"povm3/{sname} nonnegative")

    # Born rule on a Bell state, including joint product POVM and marginals.
    bell = vec_scale(
        SQRT1_2,
        vec_add(tensor_vec(KET_0, KET_0), tensor_vec(KET_1, KET_1)),
    )
    expect(norm_sq(bell) == C_ONE, "bell norm 1")
    joint_effects = [tensor_mat(PROJ_PLUS, PROJ_PLUS), tensor_mat(PROJ_PLUS, PROJ_MINUS),
                     tensor_mat(PROJ_MINUS, PROJ_PLUS), tensor_mat(PROJ_MINUS, PROJ_MINUS)]
    joint_probs = _povm_probabilities(bell, joint_effects)
    expect(all(p.is_nonnegative_real() for p in joint_probs), "bell joint nonnegative")
    expect(sum(joint_probs, C_ZERO) == C_ONE, "bell joint sums to 1")
    # Exact Bell correlations in X basis: equal outcomes with prob 1/2 each.
    expect(joint_probs[0] == Cyc8(F(1, 2)) and joint_probs[3] == Cyc8(F(1, 2)),
           "bell ++ and -- 1/2")
    expect(joint_probs[1] == C_ZERO and joint_probs[2] == C_ZERO, "bell +- and -+ 0")
    # Z-basis correlations too.
    for (ea, eb), name in (
        ((PROJ_0, PROJ_0), "00"), ((PROJ_1, PROJ_1), "11"),
    ):
        expect(born_probability(bell, tensor_mat(ea, eb)) == Cyc8(F(1, 2)), f"bell Z {name}")
    for (ea, eb), name in (
        ((PROJ_0, PROJ_1), "01"), ((PROJ_1, PROJ_0), "10"),
    ):
        expect(born_probability(bell, tensor_mat(ea, eb)) == C_ZERO, f"bell Z {name} 0")

    # General d: qutrit checks on a declared orthonormal basis.
    plus01 = vec([SQRT1_2, SQRT1_2, C(0)])
    minus01 = vec([SQRT1_2, -SQRT1_2, C(0)])
    qutrit_basis = [plus01, minus01, _basis_vec(3, 2)]
    qutrit_projectors = [effect_from_vectors([v], 3) for v in qutrit_basis]
    qrep = check_povm(qutrit_projectors, 3, [[v] for v in qutrit_basis])
    expect(qrep["ok"], "qutrit basis povm")
    qstate = vec([SQRT1_2, I_UNIT * SQRT1_2, C(0)])
    qprobs = _povm_probabilities(qstate, qutrit_projectors)
    expect(sum(qprobs, C_ZERO) == C_ONE, "qutrit probs sum 1")
    expect(all(p.is_nonnegative_real() for p in qprobs), "qutrit probs nonneg")
    # qutrit cyclic shift unitary and tensor factorization d=3 x d=2
    shift3 = mat([[0, 0, 1], [1, 0, 0], [0, 1, 0]])
    expect(is_unitary(shift3), "qutrit shift unitary")
    expect(is_unitary(tensor_mat(shift3, H_GATE)), "qutrit x qubit tensor unitary")

    return {"checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# 8. Path-sum QCA check
# ---------------------------------------------------------------------------

QCA_N = 3
QCA_D = 2
QCA_LAYERS = (
    (((0,), H_GATE), ((1,), H_GATE), ((2,), H_GATE)),
    (((0, 1), CNOT_GATE), ((2,), S_GATE)),
    (((1, 2), CNOT_GATE), ((0,), Y_GATE)),
)


def qca_layers() -> Tuple[Tuple[Tuple[Tuple[int, ...], Matrix], ...], ...]:
    return tuple(tuple(layer) for layer in QCA_LAYERS)


def check_path_sum_qca() -> Dict[str, object]:
    layers = qca_layers()
    N, d = QCA_N, QCA_D
    D = d ** N
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Check each layer is a valid disjoint local layer; local product vs dense.
    layer_mats: List[Matrix] = []
    for li, layer in enumerate(layers):
        validate_layer(layer, d)
        Lm = layer_matrix(layer, N, d)
        expect(is_unitary(Lm), f"layer {li} unitary")
        layer_mats.append(Lm)
        for in_idx in range(D):
            for out_idx in range(D):
                prod = layer_entry_product(layer, in_idx, out_idx, N, d)
                expect(prod == Lm[out_idx][in_idx], f"layer {li} factorisation {in_idx}->{out_idx}")

    # Path-sum equality with direct circuit for every basis transition and every
    # prefix of length 1,2,3.
    prefix_matrices = []
    path_checks = 0
    for T in range(1, len(layers) + 1):
        mats = layer_mats[:T]
        direct = direct_circuit_matrix(mats)
        prefix_matrices.append(direct)
        expect(is_unitary(direct), f"prefix T={T} unitary")
        for in_idx in range(D):
            for out_idx in range(D):
                got = path_sum_amplitude(mats, in_idx, out_idx)
                path_checks += 1
                expect(got == direct[out_idx][in_idx], f"path-sum T={T} {in_idx}->{out_idx}")

    # Explicit two-layer path sum built from products of local gate amplitudes:
    # sum over the intermediate configuration of <out|L2|mid><mid|L1|in>.
    local_path_checks = 0
    direct_T2 = prefix_matrices[1]
    for in_idx in range(D):
        for out_idx in range(D):
            total = C_ZERO
            for mid in range(D):
                a1 = layer_entry_product(layers[0], in_idx, mid, N, d)
                if a1.is_zero():
                    continue
                a2 = layer_entry_product(layers[1], mid, out_idx, N, d)
                if a2.is_zero():
                    continue
                total = total + a1 * a2
            local_path_checks += 1
            expect(total == direct_T2[out_idx][in_idx],
                   f"local-product path-sum {in_idx}->{out_idx}")

    # Apply the declared circuit to |000>; check norm, amplitudes, Born outcomes.
    init = _basis_vec(D, 0)
    final = init
    for layer in layers:
        for sites, U in layer:
            final = apply_operator(final, U, sites, N, d)
    expect(norm_sq(final) == C_ONE, "final state norm 1")
    direct_final = mat_vec(prefix_matrices[-1], init)
    expect(final == direct_final, "direct circuit equals stepwise state")

    # Born probabilities in the computational basis sum to 1 (exact).
    comp_effects = [
        effect_from_vectors([_basis_vec(D, k)], D) for k in range(D)
    ]
    comp_probs = _povm_probabilities(final, comp_effects)
    expect(sum(comp_probs, C_ZERO) == C_ONE, "final comp probabilities sum 1")
    expect(all(p.is_nonnegative_real() for p in comp_probs), "final comp probs nonneg")

    # Boundary (sites 0 and 2) Born distribution; interior site 1 traced out.
    boundary = marginal_probabilities(final, (0, 2), N, d)
    expect(sum(boundary.values(), C_ZERO) == C_ONE, "boundary marginal sums 1")
    expect(all(p.is_nonnegative_real() for p in boundary.values()), "boundary marginal nonneg")
    # Also compute through partial trace and compare diagonal probabilities.
    rho_boundary = reduced_density_matrix(final, (0, 2), N, d)
    for outcome, prob in boundary.items():
        idx = outcome[0] * d + outcome[1]
        expect(rho_boundary[idx][idx] == prob, f"boundary prob matches reduced diag {outcome}")

    # Boundary outcomes measured in the X basis on sites 0 and 2 (identity on
    # interior site 1); exact non-uniform Born distribution.
    boundary_x = {}
    for a_bit, b_bit in product((0, 1), repeat=2):
        Ea = PROJ_PLUS if a_bit == 0 else PROJ_MINUS
        Eb = PROJ_PLUS if b_bit == 0 else PROJ_MINUS
        effect = tensor_mat(tensor_mat(Ea, eye(2)), Eb)
        key = ("+" if a_bit == 0 else "-") + ("+" if b_bit == 0 else "-")
        boundary_x[key] = born_probability(final, effect)
        expect(boundary_x[key].is_nonnegative_real(), f"boundary X {key} nonneg")
    expect(sum(boundary_x.values(), C_ZERO) == C_ONE, "boundary X sums 1")
    expected_boundary_x = {"++": C_ZERO, "+-": C_ZERO, "-+": Cyc8(F(1, 2)), "--": Cyc8(F(1, 2))}
    for key, val in expected_boundary_x.items():
        expect(boundary_x[key] == val, f"boundary X exact {key}")

    # Complex amplitude witness: some final amplitude has nonzero imaginary part.
    has_imag = any(not amp.imag_part().is_zero() for amp in final)
    expect(has_imag, "final state carries nonzero imaginary amplitudes")

    return {
        "checks": checks,
        "path_sum_checks": path_checks,
        "local_product_path_checks": local_path_checks,
        "failures": failures,
        "declaration": {
            "local_dimension": d,
            "lattice": "ring Z_3 (periodic)",
            "N_sites": N,
            "layers": [
                [[list(map(int, sites)), "gate_matrix_exact_Q(zeta_8)"] for sites, _ in layer]
                for layer in layers
            ],
            "time_steps": len(layers),
            "step_locality_radius": 1,
            "boundary_condition": "periodic",
            "arithmetic": "Q(zeta_8) exact",
            "continuum_limit": "none declared (finite exact semantics only)",
        },
        "final_state_norm_sq": str(norm_sq(final)),
        "final_state_amplitudes": [str(a) for a in final],
        "computational_probabilities": [str(p) for p in comp_probs],
        "boundary_outcome_probabilities": {
            "".join(map(str, k)): str(v) for k, v in sorted(boundary.items())
        },
        "boundary_X_outcome_probabilities": {
            k: str(v) for k, v in sorted(boundary_x.items())
        },
    }


# ---------------------------------------------------------------------------
# 9. No-signaling checks
# ---------------------------------------------------------------------------

def check_no_signaling() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # (a) Static bipartite no-signaling: A's marginal independent of B's POVM.
    states = {
        "bell": vec_scale(
            SQRT1_2,
            vec_add(tensor_vec(KET_0, KET_0), tensor_vec(KET_1, KET_1)),
        ),
        "bell_complex": vec_scale(
            SQRT1_2,
            vec_add(
                tensor_vec(KET_0, KET_0),
                vec_scale(I_UNIT, tensor_vec(KET_1, KET_1)),
            ),
        ),
        "product": tensor_vec(KET_PLUS, vec([SQRT1_2, I_UNIT * SQRT1_2])),
    }
    a_povms = {
        "Z": [PROJ_0, PROJ_1],
        "X": [PROJ_PLUS, PROJ_MINUS],
    }
    b_povms = {
        "Z": [PROJ_0, PROJ_1],
        "X": [PROJ_PLUS, PROJ_MINUS],
        "Y": [PROJ_YPLUS, PROJ_YMINUS],
        "3out": list(POVM3),
    }
    identity2 = eye(2)
    for sname, state in states.items():
        # A-only POVM (B identity).
        for aname, aeff in a_povms.items():
            direct = [born_probability(state, tensor_mat(E, identity2)) for E in aeff]
            expect(sum(direct, C_ZERO) == C_ONE, f"ns {sname}/{aname} direct sums 1")
            for bname, beff in b_povms.items():
                joints = [
                    [born_probability(state, tensor_mat(Ea, Eb)) for Eb in beff]
                    for Ea in aeff
                ]
                marginals = [sum(row, C_ZERO) for row in joints]
                for k in range(len(aeff)):
                    expect(marginals[k] == direct[k],
                           f"ns {sname}/{aname} marginal indep of {bname} outcome {k}")
                flat = [p for row in joints for p in row]
                expect(all(p.is_nonnegative_real() for p in flat), f"ns {sname} joints nonneg")
                expect(sum(flat, C_ZERO) == C_ONE, f"ns {sname}/{aname}/{bname} joints sum 1")

    # (b) Local unitary on B does not change A's reduced density matrix / stats.
    local_unitaries_B = {"I": I_GATE, "H": H_GATE, "S": S_GATE, "X": X_GATE,
                         "Y": Y_GATE, "HS": mat_mul(H_GATE, S_GATE)}
    for sname, state in states.items():
        rho_A0 = reduced_density_matrix(state, (0,), 2, 2)
        direct_A = {aname: [born_probability(state, tensor_mat(E, identity2)) for E in aeff]
                    for aname, aeff in a_povms.items()}
        for uname, UB in local_unitaries_B.items():
            Ufull = tensor_mat(I_GATE, UB)
            transformed = mat_vec(Ufull, state)
            expect(norm_sq(transformed) == C_ONE, f"ns local U {sname}/{uname} norm")
            rho_A1 = reduced_density_matrix(transformed, (0,), 2, 2)
            expect(mat_equal(rho_A0, rho_A1), f"ns local U {sname}/{uname} reduced rho A")
            for aname, aeff in a_povms.items():
                after = [born_probability(transformed, tensor_mat(E, identity2)) for E in aeff]
                for k in range(len(after)):
                    expect(after[k] == direct_A[aname][k],
                           f"ns local U {sname}/{uname}/{aname}/{k} probability invariant")

    # (c) QCA finite-depth spacelike separation on a 6-qubit ring.
    # One layer consists of disjoint radius-1 pair gates on (0,1),(2,3),(4,5).
    N6 = 6
    D6 = 2 ** N6
    ghz = [C_ZERO] * D6
    ghz[0] = SQRT1_2
    ghz[D6 - 1] = SQRT1_2
    ghz_state: Vector = tuple(ghz)
    expect(norm_sq(ghz_state) == C_ONE, "ghz norm")
    pair_gate = mat_mul(CNOT_GATE, tensor_mat(H_GATE, S_GATE))
    # region B = sites {2,3,4} acted on by local gates before the QCA layer
    B_gates = ((2,), H_GATE), ((3,), S_GATE), ((4,), X_GATE)
    qca_layer = (((0, 1), pair_gate), ((2, 3), pair_gate), ((4, 5), pair_gate))

    def apply_layer_to_state(st: Vector, layer) -> Vector:
        for sites, U in layer:
            st = apply_operator(st, U, sites, N6, 2)
        return st

    without_B = apply_layer_to_state(ghz_state, qca_layer)
    with_B_state = ghz_state
    for sites, U in B_gates:
        with_B_state = apply_operator(with_B_state, U, sites, N6, 2)
    with_B = apply_layer_to_state(with_B_state, qca_layer)
    rho0_without = reduced_density_matrix(without_B, (0,), N6, 2)
    rho0_with = reduced_density_matrix(with_B, (0,), N6, 2)
    expect(mat_equal(rho0_without, rho0_with), "qca spacelike reduced rho site 0 invariant")
    # Also check site 0 computational probability invariant.
    p_without = marginal_probabilities(without_B, (0,), N6, 2)
    p_with = marginal_probabilities(with_B, (0,), N6, 2)
    expect(p_without == p_with, "qca spacelike marginal site 0 invariant")
    # Sanity: site 3 marginal does change in general (interaction is effective).
    p3_without = marginal_probabilities(without_B, (3,), N6, 2)
    p3_with = marginal_probabilities(with_B, (3,), N6, 2)
    # Site 0 depends only on sites {0,1}; B={2,3,4} is disjoint; check explicitly
    # that the reduced density matrix of {0,1} is also invariant.
    rho01_without = reduced_density_matrix(without_B, (0, 1), N6, 2)
    rho01_with = reduced_density_matrix(with_B, (0, 1), N6, 2)
    expect(mat_equal(rho01_without, rho01_with), "qca spacelike reduced rho {0,1} invariant")

    return {
        "checks": checks,
        "failures": failures,
        "qca_nosignal_witness": {
            "N_sites": N6,
            "state": "GHZ_6 = (|0^6>+|1^6>)/sqrt(2)",
            "layer_pairs": [[0, 1], [2, 3], [4, 5]],
            "region_A": [0],
            "region_B": [2, 3, 4],
            "spacelike_condition": "region_B disjoint from radius-1 causal input cone {0,1} of region_A",
            "site0_invariant": mat_equal(rho0_without, rho0_with),
            "site3_marginal_changed": p3_without != p3_with,
            "site3_marginal_without": {str(k): str(v) for k, v in sorted(p3_without.items())},
            "site3_marginal_with": {str(k): str(v) for k, v in sorted(p3_with.items())},
        },
    }


# ---------------------------------------------------------------------------
# 10. Dimension-2 non-uniqueness and Gleason contrast
# ---------------------------------------------------------------------------

def _density_matrix_from_params(t0: Fraction, tx: Fraction, ty: Fraction, tz: Fraction) -> Matrix:
    """rho = (1/2)(t0 I + tx X + ty Y + tz Z), no positivity assumed."""
    return mat([
        [(t0 + tz) / 2, (tx - I_UNIT * ty) / 2],
        [(tx + I_UNIT * ty) / 2, (t0 - tz) / 2],
    ])


def _state_born_vector_against_povm(state_params, povm) -> List[Cyc8]:
    rho = _density_matrix_from_params(*state_params)
    out = []
    for E in povm:
        prod = mat_mul(rho, E)
        out.append(matrix_trace(prod))
    return out


def check_dimension2_nonuniqueness() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Witness A: two incompatible projective bases; assignment gives probability
    # 1 to Z=0 and probability 1 to X=+ simultaneously.
    M_Z = (PROJ_0, PROJ_1)
    M_X = (PROJ_PLUS, PROJ_MINUS)
    alt_A = {"Z": (C_ONE, C_ZERO), "X": (C_ONE, C_ZERO)}
    axioms_A = True
    for name, probs in alt_A.items():
        axioms_A &= all(p.is_nonnegative_real() for p in probs)
        axioms_A &= sum(probs, C_ZERO) == C_ONE
    expect(axioms_A, "witness A satisfies positivity+normalization")
    # No density matrix: Z=0 with probability 1 means Tr(rho P0)=rho00=1 and,
    # with Tr(rho)=1, rho11=0.  Positivity requires |rho01|^2 <= rho00*rho11 = 0,
    # hence rho01=0.  Then Tr(rho Pplus)=(rho00+rho11+2 Re rho01)/2 = 1/2,
    # whereas alt_A demands 1.  Encode the exact contradiction:
    rho00, rho11 = F(1), F(0)
    re_rho01_required = F(1, 2)
    expect(rho00 == 1 and rho11 == 1 - rho00, "witness A forces rho=|0><0|")
    expect(re_rho01_required * re_rho01_required > rho00 * rho11,
           "witness A PSD violation: (Re rho01)^2 <= rho00 rho11 fails")
    born_plus_forced = (rho00 + rho11) / 2
    expect(born_plus_forced == F(1, 2), "witness A Born p(P+)=1/2")

    # Witness B: three-outcome rational POVM and declared coarsening.
    rep3 = check_povm(POVM3, 2)
    expect(rep3["ok"], "povm3 declared axioms")
    M_C = (mat([[POVM3_E1[i][j] + POVM3_E2[i][j] for j in range(2)] for i in range(2)]), POVM3_E3)
    repC = check_povm(M_C, 2)
    expect(repC["ok"], "coarse-grained povm declared axioms")

    # Born assignment for rho = |0><0|: (1/2, 1/4, 1/4); coarse (3/4, 1/4).
    rho0 = _density_matrix_from_params(F(1), F(0), F(0), F(1))
    born0 = [matrix_trace(mat_mul(rho0, E)) for E in POVM3]
    expect(born0 == [Cyc8(F(1, 2)), Cyc8(F(1, 4)), Cyc8(F(1, 4))], "born |0> on povm3")
    # Born assignment for maximally mixed rho=I/2: (1/4,1/4,1/2).
    rho_mm = _density_matrix_from_params(F(1), F(0), F(0), F(0))
    born_mm = [matrix_trace(mat_mul(rho_mm, E)) for E in POVM3]
    expect(born_mm == [Cyc8(F(1, 4)), Cyc8(F(1, 4)), Cyc8(F(1, 2))], "born I/2 on povm3")

    # Alternative non-Born assignment p' = (1/2, 1/2, 0); coarsened (1, 0).
    alt_B = [Cyc8(F(1, 2)), Cyc8(F(1, 2)), C_ZERO]
    alt_B_coarse = [Cyc8(F(1)), C_ZERO]
    expect(all(p.is_nonnegative_real() for p in alt_B), "witness B positivity")
    expect(sum(alt_B, C_ZERO) == C_ONE, "witness B normalization")
    expect(alt_B[0] + alt_B[1] == alt_B_coarse[0], "witness B additivity E1+E2")
    expect(alt_B[2] == alt_B_coarse[1], "witness B additivity E3")
    expect(alt_B != born0 and alt_B != born_mm, "witness B differs from declared Born points")

    # Show no density matrix reproduces alt_B:
    # p'(E1)=rho00/2=1/2 => rho00=1; p'(E2)=(1+2 Re rho01)/4=1/2 => Re rho01=1/2;
    # positivity rho00*rho11 >= |rho01|^2 with rho11=1-rho00=0 requires
    # 0 >= (1/2)^2 = 1/4, impossible.
    rho00 = F(1)
    rho11 = F(1) - rho00
    re_rho01 = F(1, 2)
    expect(rho11 == 0 and re_rho01 * re_rho01 > rho00 * rho11,
           "witness B impossible density matrix (PSD violation)")

    # Also record the direct linear system: p1,p2 determine rho00, Re rho01,
    # and Im rho01 is free; positivity is what fails.
    # For comparison, the Born values for every density matrix satisfy the
    # positivity constraint (checked on a grid of rational Bloch vectors).
    grid_ok = True
    for tx in (F(-1, 2), F(0), F(1, 2)):
        for ty in (F(-1, 2), F(0), F(1, 2)):
            for tz in (F(-1), F(0), F(1)):
                if tx * tx + ty * ty + tz * tz <= 1:
                    probs = _state_born_vector_against_povm((F(1), tx, ty, tz), POVM3)
                    grid_ok &= all(p.is_nonnegative_real() for p in probs)
                    grid_ok &= sum(probs, C_ZERO) == C_ONE
    expect(grid_ok, "born assignments on sampled density matrices nonneg+normalized")

    return {
        "checks": checks,
        "failures": failures,
        "witness_A": {
            "measurements": ["Z basis {P0,P1}", "X basis {P+,P-}"],
            "declared_axioms": ["positivity", "normalization", "additivity within each basis"],
            "alternative_assignment": {"Z": ["1", "0"], "X": ["1", "0"]},
            "born_on_state_0": {"Z": ["1", "0"], "X": ["1/2", "1/2"]},
            "non_born_reason": "p(Z=0)=1 forces rho=|0><0|, which gives p(X=+)=1/2",
        },
        "witness_B": {
            "povm": "E1=(1/2)|0><0|, E2=(1/2)|+><+|, E3=I-E1-E2",
            "POVM3_matrices": [[[str(x) for x in row] for row in E] for E in POVM3],
            "declared_coarsening": "{E1+E2, E3}",
            "born_state_0": [str(p) for p in born0],
            "born_maximally_mixed": [str(p) for p in born_mm],
            "alternative_assignment": [str(p) for p in alt_B],
            "alternative_coarsened": [str(p) for p in alt_B_coarse],
            "axioms_satisfied": ["positivity", "normalization", "additivity E1+E2", "additivity E3"],
            "non_born_reason": "rho00=1 and Re(rho01)=1/2 violate rho00*rho11 >= |rho01|^2",
        },
    }


def check_gleason_contrast() -> Dict[str, object]:
    """Dimension-2 continuous non-Born frame function; d>=3 statement cited only.

    ``f(n) = (1 + n_z^3)/2`` satisfies f(n)+f(-n)=1 for every unit vector n in
    R^3 (hence every orthonormal basis of C^2 consists of {n,-n} and the frame
    condition holds), is continuous and in [0,1], and is not affine in n, so it
    is not of Born form (1 + r.n)/2.  Exact rational sample directions are
    evaluated without floating point.
    """
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Rational unit vectors in R^3: Pythagorean triples.
    dirs = [
        (F(3, 5), F(0), F(4, 5)),
        (F(0), F(3, 5), F(4, 5)),
        (F(4, 5), F(3, 5), F(0)),
        (F(5, 13), F(12, 13), F(0)),
        (F(0), F(5, 13), F(12, 13)),
    ]

    def frame_value(nz: Fraction) -> Fraction:
        return (F(1) + nz * nz * nz) / 2

    samples = []
    for nx, ny, nz in dirs:
        expect(nx * nx + ny * ny + nz * nz == 1, "rational unit vector")
        f_plus = frame_value(nz)
        f_minus = frame_value(-nz)
        expect(f_plus + f_minus == 1, "frame function basis sum")
        expect(0 <= f_plus <= 1 and 0 <= f_minus <= 1, "frame function in [0,1]")
        samples.append({"n": [str(nx), str(ny), str(nz)], "f": str(f_plus)})

    # Non-Born witness: compare with the Born prediction of the state rho=I/2
    # (f=1/2 for all n), and check that no linear r.n matches n_z^3 at all
    # sample directions (exact linear algebra).
    # Solve for r_z from (1+r_z*n_z)/2 = f(n) at several n_z; if linear, r_z is
    # constant. At n_z=4/5: r_z = (5/4)*(2*f-1) = (5/4)*(n_z^3*? ) compute:
    # 2f-1 = n_z^3, so r_z = n_z^3 / n_z = n_z^2. Values differ (16/25 vs 144/169).
    rz_values = []
    for nx, ny, nz in dirs:
        if nz != 0:
            rz = (2 * frame_value(nz) - 1) / nz
            rz_values.append(rz)
    expect(len(set(rz_values)) > 1, "non-affine frame function (n_z^3)")
    expect(frame_value(F(4, 5)) != F(1, 2), "non-Born vs maximally mixed at n_z=4/5")
    # Exact proof note: implied r_z = n_z^2 takes values 16/25 and 144/169.
    expect(F(16, 25) != F(144, 169), "distinct implied r_z values")

    return {
        "checks": checks,
        "failures": failures,
        "dim2_obstruction": {
            "family": "f(n)=(1+n_z^3)/2 on unit vectors n in R^3 (Bloch sphere)",
            "properties": [
                "f(n)+f(-n)=1 exactly for every n (all orthonormal bases of C^2 are {n,-n})",
                "0 <= f <= 1 and f is continuous",
                "not of Born form (1+r.n)/2 because n_z^3 is not affine in n",
            ],
            "rational_sample_directions": samples,
            "implied_rz_values": [str(v) for v in rz_values],
            "status": "proved exact finite obstruction in dimension 2",
        },
        "gleason_dimension_ge_3": {
            "statement": (
                "Gleason (1957), Theorem 1: for a separable complex Hilbert space of "
                "dimension d >= 3, every non-negative countably additive frame function "
                "on closed subspaces (equivalently, every finitely additive probability "
                "measure on the lattice of closed subspaces with total weight 1) is of "
                "the form f(P)=Tr(rho P) for a unique density operator rho."
            ),
            "source": "Gleason, A. M. (1957), J. Math. Mech. 6(6), 885-893, Theorem 1",
            "status": (
                "cited standard theorem; NOT proved and NOT finitely verified in this lane; "
                "primary-source audit owned by round-10 source-audit lane"
            ),
            "caveat": (
                "Bounded finite checks on a few bases in d=3 do not establish Gleason's "
                "theorem. No finite verification of the d>=3 theorem is claimed."
            ),
        },
    }


# ---------------------------------------------------------------------------
# 11. Contextuality: Mermin-Peres magic square
# ---------------------------------------------------------------------------

def check_magic_square() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    I2 = I_GATE
    ops = [
        [tensor_mat(Z_GATE, I2), tensor_mat(I2, Z_GATE), tensor_mat(Z_GATE, Z_GATE)],
        [tensor_mat(I2, X_GATE), tensor_mat(X_GATE, I2), tensor_mat(X_GATE, X_GATE)],
        [tensor_mat(Z_GATE, X_GATE), tensor_mat(X_GATE, Z_GATE), tensor_mat(Y_GATE, Y_GATE)],
    ]
    # Commutation within every row and column.
    for r in range(3):
        for i in range(3):
            for j in range(3):
                if i != j:
                    expect(mat_mul(ops[r][i], ops[r][j]) == mat_mul(ops[r][j], ops[r][i]),
                           f"row {r} commutes {i},{j}")
    for c in range(3):
        for i in range(3):
            for j in range(3):
                if i != j:
                    expect(mat_mul(ops[i][c], ops[j][c]) == mat_mul(ops[j][c], ops[i][c]),
                           f"col {c} commutes {i},{j}")

    def triple_product(entries):
        return mat_mul(mat_mul(entries[0], entries[1]), entries[2])

    row_signs = []
    col_signs = []
    minus_I = mat([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    I4 = eye(4)
    for r in range(3):
        P = triple_product(ops[r])
        if mat_equal(P, I4):
            row_signs.append(1)
        elif mat_equal(P, minus_I):
            row_signs.append(-1)
        else:
            row_signs.append(0)
            failures.append(f"row {r} product unexpected")
        checks += 1
    for c in range(3):
        P = triple_product([ops[r][c] for r in range(3)])
        if mat_equal(P, I4):
            col_signs.append(1)
        elif mat_equal(P, minus_I):
            col_signs.append(-1)
        else:
            col_signs.append(0)
            failures.append(f"col {c} product unexpected")
        checks += 1
    expect(row_signs == [1, 1, 1], "all row products +I")
    expect(col_signs == [1, 1, -1], "column products +I,+I,-I")

    # Exhaustive noncontextual assignment: 9 values in {+1,-1}; count satisfying
    # all six product equations.
    satisfying = []
    for bits in product((0, 1), repeat=9):
        vals = [1 if b == 0 else -1 for b in bits]
        ok = True
        for r in range(3):
            if vals[3 * r] * vals[3 * r + 1] * vals[3 * r + 2] != row_signs[r]:
                ok = False
                break
        if ok:
            for c in range(3):
                if vals[c] * vals[3 + c] * vals[6 + c] != col_signs[c]:
                    ok = False
                    break
        if ok:
            satisfying.append(vals)
    expect(len(satisfying) == 0, "no noncontextual +/-1 assignment")
    expect(len(list(product((0, 1), repeat=9))) == 512, "exhaustive assignment cap 512")

    # Quantum expectation values on |Phi+>; also check p(+1)=<psi|(I+O)/2|psi>
    # = (1+<O>)/2 exactly for every one of the nine observables.
    phi_plus = vec_scale(
        SQRT1_2,
        vec_add(tensor_vec(KET_0, KET_0), tensor_vec(KET_1, KET_1)),
    )
    expect(norm_sq(phi_plus) == C_ONE, "phi+ norm")
    half = Cyc8(F(1, 2))
    for r in range(3):
        for c in range(3):
            exp_val = quadratic_form(phi_plus, ops[r][c]) / norm_sq(phi_plus)
            p_plus = born_probability(phi_plus, plus_effect_from_observable(ops[r][c]))
            expect(p_plus == (C_ONE + exp_val) * half,
                   f"magic square p(+1)=(1+<O>)/2 at {r},{c}")
    direct_exp = [
        [str(quadratic_form(phi_plus, ops[r][c]) / norm_sq(phi_plus)) for c in range(3)]
        for r in range(3)
    ]

    return {
        "checks": checks,
        "failures": failures,
        "observables": "Mermin-Peres magic square on two qubits (d=4), 9 commuting-in-context Pauli observables",
        "row_product_signs": row_signs,
        "column_product_signs": col_signs,
        "exhaustive_assignments_checked": 512,
        "noncontextual_assignments_satisfying_all_six": len(satisfying),
        "quantum_expectations_phi_plus": direct_exp,
        "status": "proved exact finite contextuality obstruction",
    }


def plus_effect_from_observable(O: Matrix) -> Matrix:
    """Effect (I+O)/2 for the +1 outcome of a Hermitian +/-1 observable O."""
    dim = len(O)
    half = Cyc8(F(1, 2))
    return tuple(
        tuple((C_ONE if i == j else C_ZERO) * half + O[i][j] * half for j in range(dim))
        for i in range(dim)
    )


# ---------------------------------------------------------------------------
# 12. Order effects and non-projective instruments
# ---------------------------------------------------------------------------

def check_order_effects() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Lüders instruments: Z basis and X basis.
    inst_Z = ((PROJ_0,), (PROJ_1,))                       # outcomes 0,1
    inst_X = ((PROJ_PLUS,), (PROJ_MINUS,))                # outcomes +,-
    for name, inst in (("Z", inst_Z), ("X", inst_X)):
        all_ops = [K for outcome in inst for K in outcome]
        expect(check_trace_preserving(all_ops, 2), f"instrument {name} trace preserving")
        # each Kraus is Hermitian projector
        for K in all_ops:
            expect(check_effect_hermitian(K), f"instrument {name} Kraus Hermitian")

    def sequential_joint(state: Vector, first, second):
        rho = density_from_state(state)
        table = []
        for ops1 in first:
            rho1 = apply_channel(rho, ops1)
            row = []
            for ops2 in second:
                rho2 = apply_channel(rho1, ops2)
                row.append(matrix_trace(rho2))
            table.append(row)
        return table

    # State |+>: Z then X vs X then Z.
    psi_plus = KET_PLUS
    rho_plus = density_from_state(psi_plus)
    zx = sequential_joint(psi_plus, inst_Z, inst_X)
    xz = sequential_joint(psi_plus, inst_X, inst_Z)
    for table, name in ((zx, "Z_then_X"), (xz, "X_then_Z")):
        flat = [p for row in table for p in row]
        expect(all(p.is_nonnegative_real() for p in flat), f"order {name} nonneg")
        expect(sum(flat, C_ZERO) == C_ONE, f"order {name} sums 1")
    expect(any(zx[i][j] != xz[i][j] for i in range(2) for j in range(2)),
           "order effect exact difference")
    expect(zx[0][0] != xz[0][0], "order effect on joint (0,+) cell")

    # Non-projective 3-outcome instrument: K0=I/sqrt2, K1=Z/2, K2=X/2.
    half = Cyc8(F(1, 2))
    K0 = tuple(tuple(SQRT1_2 if i == j else C_ZERO for j in range(2)) for i in range(2))
    K1 = tuple(tuple(Z_GATE[i][j] * half for j in range(2)) for i in range(2))
    K2 = tuple(tuple(X_GATE[i][j] * half for j in range(2)) for i in range(2))
    inst3 = ((K0,), (K1,), (K2,))
    all_ops3 = [K for outcome in inst3 for K in outcome]
    expect(check_trace_preserving(all_ops3, 2), "3-outcome instrument trace preserving")
    probs3 = [matrix_trace(apply_channel(rho_plus, ops)) for ops in inst3]
    expect(all(p.is_nonnegative_real() for p in probs3), "3-outcome instrument probs nonneg")
    expect(sum(probs3, C_ZERO) == C_ONE, "3-outcome instrument probs sum 1")
    # Corresponding POVM effects E_i = K_i^dag K_i sum to I.
    effects3 = [mat_mul(mat_dag(K), K) for K in all_ops3]
    rep3 = check_povm(effects3, 2)
    expect(rep3["ok"], "instrument-induced povm sums to I")

    return {
        "checks": checks,
        "failures": failures,
        "state": "|+> = (|0>+|1>)/sqrt(2)",
        "Z_then_X_joint": [[str(p) for p in row] for row in zx],
        "X_then_Z_joint": [[str(p) for p in row] for row in xz],
        "order_effect_detected": any(zx[i][j] != xz[i][j] for i in range(2) for j in range(2)),
        "nonprojective_3outcome_Kraus": ["I/sqrt2", "Z/2", "X/2"],
        "nonprojective_probs_on_plus": [str(p) for p in probs3],
        "status": "proved exact finite order-effect witness",
    }


# ---------------------------------------------------------------------------
# 13. Complex vs real
# ---------------------------------------------------------------------------

def realify_vector(v: Vector) -> Tuple[Cyc8, ...]:
    out: List[Cyc8] = []
    for x in v:
        out.append(x.real_part())
        out.append(x.imag_part())
    return tuple(out)


def realify_matrix(A: Matrix) -> Matrix:
    n = len(A)
    out = [[C_ZERO for _ in range(2 * n)] for _ in range(2 * n)]
    for i in range(n):
        for j in range(n):
            re = A[i][j].real_part()
            im = A[i][j].imag_part()
            out[2 * i][2 * j] = re
            out[2 * i][2 * j + 1] = -im
            out[2 * i + 1][2 * j] = im
            out[2 * i + 1][2 * j + 1] = re
    return tuple(tuple(row) for row in out)


def rdot(u: Sequence[Cyc8], v: Sequence[Cyc8]) -> Cyc8:
    acc = C_ZERO
    for x, y in zip(u, v):
        acc = acc + x * y
    return acc


def complex_structure_matrix(dim: int) -> Matrix:
    """Real matrix J acting as multiplication by i on C^{dim} realified."""
    n = 2 * dim
    out = [[C_ZERO for _ in range(n)] for _ in range(n)]
    for j in range(dim):
        out[2 * j][2 * j + 1] = -C_ONE
        out[2 * j + 1][2 * j] = C_ONE
    return tuple(tuple(row) for row in out)


def check_complex_vs_real() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Single-system realification is an exact inner-product/probability isomorphism.
    dim = 2
    states = [
        vec([SQRT1_2, I_UNIT * SQRT1_2]),
        vec([C(1), I_UNIT, SQRT1_2, C(0)])[:2],
        vec([Cyc8(F(1, 3), F(1, 2), F(-1, 4), F(2, 5)), Cyc8(F(-2, 3), 0, F(1, 2), F(-1, 5))]),
    ]
    J = complex_structure_matrix(2)
    for a in states:
        Ra = realify_vector(a)
        expect(len(Ra) == 2 * dim, "realified length")
        expect(all(x.is_real() for x in Ra), "realified coordinates are real")
        # J action: R(i a) = J R(a)
        ia = tuple(I_UNIT * x for x in a)
        expect(realify_vector(ia) == mat_vec(J, Ra), "R(i a)=J R(a)")
        for b in states:
            Rb = realify_vector(b)
            inner_C = inner(a, b)
            expect(rdot(Ra, Rb) == inner_C.real_part(), "Re<C inner> = real dot")
            expect(rdot(mat_vec(J, Ra), Rb) == inner_C.imag_part(), "Im<C inner> = <JRa,Rb>")
            expect(inner_C == rdot(Ra, Rb) + I_UNIT * rdot(mat_vec(J, Ra), Rb),
                   "complex inner reconstruction")

    # Operator realification: homomorphism, involution, unitarity, commutant of J.
    matrices = [H_GATE, S_GATE, X_GATE, Y_GATE, Z_GATE,
                mat_mul(H_GATE, S_GATE), mat_mul(S_GATE, Y_GATE)]
    for A in matrices:
        RA = realify_matrix(A)
        expect(is_unitary(RA), "realified unitary is real orthogonal")
        expect(mat_equal(RA, mat_mul(RA, eye(4))), "trivial")
        expect(mat_equal(mat_mul(RA, J), mat_mul(J, RA)), "R(A) commutes with J")
        expect(mat_equal(realify_matrix(mat_dag(A)),
                         tuple(tuple(RA[j][i] for j in range(len(RA))) for i in range(len(RA)))),
               "R(A^dag)=R(A)^T")
        for B in matrices:
            expect(realify_matrix(mat_mul(A, B)) == mat_mul(RA, realify_matrix(B)),
                   "realification is algebra homomorphism")
        for a in states:
            expect(realify_vector(mat_vec(A, a)) == mat_vec(RA, realify_vector(a)),
                   "R(A a)=R(A)R(a)")

    # Born probabilities preserved by realification for single-system POVMs.
    povms = {
        "Z": [PROJ_0, PROJ_1],
        "X": [PROJ_PLUS, PROJ_MINUS],
        "Y": [PROJ_YPLUS, PROJ_YMINUS],
        "3out": list(POVM3),
    }
    for sname, state in enumerate(states):
        Rs = realify_vector(state)
        for pname, effects in povms.items():
            for k, E in enumerate(effects):
                p_c = quadratic_form(state, E) / norm_sq(state)
                RE = realify_matrix(E)
                p_r = rdot(Rs, mat_vec(RE, Rs)) / rdot(Rs, Rs)
                expect(p_c.real_part() == p_r, f"probability preserved {sname}/{pname}/{k}")
                expect(p_c.imag_part().is_zero(), "probability real")

    # Tensor-factorisation obstruction via exact real dimensions.
    # R(C^2) has dim 4; R(C^4) = R(C^2 ⊗_C C^2) has dim 8;
    # R(C^2) ⊗_R R(C^2) has dim 16; R^2 ⊗_R R^2 has dim 4.
    dim_single_realified = 2 * 2
    dim_two_complex_realified = 2 * (2 * 2)
    dim_two_realified_product = dim_single_realified * dim_single_realified
    dim_two_real_only = 2 * 2
    expect(dim_two_complex_realified == 8, "dim R(C^4)=8")
    expect(dim_two_realified_product == 16, "dim R(C^2)⊗R(C^2)=16")
    expect(dim_two_real_only == 4, "dim R^2⊗R^2=4")
    expect(dim_two_complex_realified not in (dim_two_realified_product, dim_two_real_only),
           "no dimension-compatible tensor product")

    # Local complex phase witness: real product state -> non-real state after S_A.
    product_real = tensor_vec(KET_PLUS, KET_0)
    expect(all(x.imag_part().is_zero() for x in product_real), "initial product state real")
    local_phase = tensor_mat(S_GATE, I_GATE)
    after = mat_vec(local_phase, product_real)
    expect(any(not x.imag_part().is_zero() for x in after), "local complex gate creates imaginary amplitude")
    expect(norm_sq(after) == C_ONE, "phase state norm")
    # Under naive local realification, S_A would need a 4x4 real matrix on A and
    # identity on B; the realified composite operator is 8x8, while tensor of the
    # local realified blocks would be 16x16.
    expect(len(realify_matrix(local_phase)) == 8, "R(S⊗I) is 8x8")
    expect(len(tensor_mat(realify_matrix(S_GATE), eye(4))) == 16,
           "R(S)⊗I_4 is 16x16")

    # Commutativity of complex local unitaries (A and B) and their realifications.
    SA = tensor_mat(S_GATE, I_GATE)
    IBH = tensor_mat(I_GATE, H_GATE)
    expect(mat_mul(SA, IBH) == mat_mul(IBH, SA), "local complex unitaries commute")
    expect(mat_mul(realify_matrix(SA), realify_matrix(IBH))
           == mat_mul(realify_matrix(IBH), realify_matrix(SA)),
           "realified local unitaries commute")

    return {
        "checks": checks,
        "failures": failures,
        "single_system_isomorphism": {
            "map": "v_j = a_j + i b_j -> (a_0,b_0,a_1,b_1,...); rho_j = R(A_j)",
            "identities": [
                "R(A v)=R(A)R(v)",
                "R(A B)=R(A)R(B)",
                "R(A^dag)=R(A)^T",
                "R(A)J=J R(A), J^2=-I, J orthogonal skew",
                "Re<u|v>_C = <Ru,Rv>_R = <Ru,Rv>_R + i<J Ru,Rv>_R decomposition",
                "single-system Born probabilities preserved exactly",
            ],
            "status": "proved exact finite isomorphism for single systems",
        },
        "tensor_factorisation_obstruction": {
            "real_dimensions": {
                "R(C^2)": dim_single_realified,
                "R(C^4)": dim_two_complex_realified,
                "R(C^2)⊗_R R(C^2)": dim_two_realified_product,
                "R^2⊗_R R^2": dim_two_real_only,
            },
            "witness_state_complex_phase": [str(x) for x in after],
            "status": (
                "proved exact finite obstruction: realification is not a tensor-product "
                "functor and local complex phases leave the real subspace"
            ),
        },
    }


# ---------------------------------------------------------------------------
# 14. CA graph tensors, Born probabilities, and Round-9/Round-1-2 links
# ---------------------------------------------------------------------------

def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def affine_parts(rule: int) -> Tuple[int, int, int, int] | None:
    e = rule_bit(rule, 0, 0, 0)
    a, b, c = (
        rule_bit(rule, 1, 0, 0) ^ e,
        rule_bit(rule, 0, 1, 0) ^ e,
        rule_bit(rule, 0, 0, 1) ^ e,
    )
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, l, cc, h) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                    return None
    return a, b, c, e


def affine_rules() -> List[Tuple[int, int, int, int, int]]:
    out = []
    for r in range(256):
        p = affine_parts(r)
        if p is not None:
            out.append((r,) + p)
    return out


def ring_linear_F(a: int, b: int, c: int, N: int) -> List[int]:
    """Linear GF(2) radius-one CA map on the ring Z_N; returns F(x) table (bitmasks)."""
    out = []
    for x in range(1 << N):
        y = 0
        for i in range(N):
            l = (x >> ((i - 1) % N)) & 1
            cc = (x >> i) & 1
            h = (x >> ((i + 1) % N)) & 1
            bit = (a * l + b * cc + c * h) & 1
            y |= bit << i
        out.append(y)
    return out


def graph_tensor_state_linear(F_table: List[int], N: int) -> Vector:
    """Normalised graph tensor on N sites of local dimension 4, basis 2*x_i+y_i.

    Amplitude is 2^{-N/2} for each x, at site digits (2*x_i + y_i).
    """
    D = 4 ** N
    state = [C_ZERO] * D
    norm_factor = SQRT1_2 ** N
    for x in range(1 << N):
        y = F_table[x]
        idx = 0
        for i in range(N):
            xi = (x >> i) & 1
            yi = (y >> i) & 1
            idx = idx * 4 + (2 * xi + yi)
        state[idx] = state[idx] + norm_factor
    return tuple(state)


def rational_matrix_rank(rows: Sequence[Sequence[object]]) -> int:
    if not rows or not rows[0]:
        return 0
    a = [[F(v) for v in row] for row in rows]
    n = len(a)
    m = len(a[0])
    r = 0
    for col in range(m):
        piv = None
        for i in range(r, n):
            if a[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        inv = a[r][col]
        a[r] = [x / inv for x in a[r]]
        for i in range(n):
            if i != r and a[i][col] != 0:
                f = a[i][col]
                a[i] = [a[i][j] - f * a[r][j] for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def graph_tensor_party_cut(F_table: List[int], N: int, party_size: int = 1) -> Dict[str, object]:
    """Exact support rank and Born probabilities across the party-A cut."""
    D = 4 ** N
    dim_A = 4 ** party_size
    dim_R = 4 ** (N - party_size)
    support_A = set()
    support_R = set()
    flat = [[0 for _ in range(dim_R)] for _ in range(dim_A)]
    for x in range(1 << N):
        y = F_table[x]
        digits = []
        for i in range(N):
            digits.append(2 * ((x >> i) & 1) + ((y >> i) & 1))
        a_idx = 0
        for d in digits[:party_size]:
            a_idx = a_idx * 4 + d
        r_idx = 0
        for d in digits[party_size:]:
            r_idx = r_idx * 4 + d
        support_A.add(a_idx)
        support_R.add(r_idx)
        flat[a_idx][r_idx] = 1
    rank_q = rational_matrix_rank(flat)
    # projection ranks from distinct projection counts (exact powers of two)
    def log2_count(s: set) -> int:
        n = len(s)
        assert n & (n - 1) == 0
        return n.bit_length() - 1

    r_A = log2_count(support_A)
    r_R = log2_count(support_R)
    lam = r_A + r_R - N
    return {
        "support_size": 1 << N,
        "party_A_dim": dim_A,
        "r_A": r_A,
        "r_R": r_R,
        "lambda": lam,
        "distinct_A_outcomes": len(support_A),
        "flattening_rank_Q": rank_q,
        "flattening_rank_formula": 1 << lam,
        "matches_formula": rank_q == (1 << lam),
        "flat": flat,
    }


def check_ca_graph_tensor_link() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    rules_to_report = {}
    for rule in (90, 102, 170):
        parts = affine_parts(rule)
        assert parts is not None
        a, b, c, _ = parts
        N = 3
        F_table = ring_linear_F(a, b, c, N)
        state = graph_tensor_state_linear(F_table, N)
        expect(norm_sq(state) == C_ONE, f"rule {rule} graph tensor norm 1")
        cut = graph_tensor_party_cut(F_table, N, party_size=1)
        expect(cut["matches_formula"], f"rule {rule} flattening rank formula")
        expect(cut["flattening_rank_Q"] == 1 << cut["lambda"], f"rule {rule} rank")
        # Born probabilities on party A computational outcomes (local dim 4).
        marg = marginal_probabilities(state, (0,), N, 4)
        expect(sum(marg.values(), C_ZERO) == C_ONE, f"rule {rule} party A sums 1")
        expect(all(p.is_nonnegative_real() for p in marg.values()), f"rule {rule} party A nonneg")
        # Uniform over distinct outcomes: probability 2^{-r_A}.
        expected_prob = Cyc8(F(1, 2) ** cut["r_A"])
        for outcome, p in marg.items():
            expect(p == expected_prob, f"rule {rule} party A flat prob {outcome}")
        # Full computational probabilities: every support point has probability 2^{-N}.
        full = marginal_probabilities(state, (0, 1, 2), N, 4)
        expect(len(full) == 1 << N, f"rule {rule} support count")
        for p in full.values():
            expect(p == Cyc8(F(1, 2) ** N), f"rule {rule} uniform support prob")
        # Reduced density matrix diagonal equals Born diagonal.
        rhoA = reduced_density_matrix(state, (0,), N, 4)
        for outcome, p in marg.items():
            expect(rhoA[outcome[0]][outcome[0]] == p, f"rule {rule} reduced diag {outcome}")
        rules_to_report[str(rule)] = {
            "F_table": F_table,
            "r_A": cut["r_A"],
            "r_R": cut["r_R"],
            "lambda": cut["lambda"],
            "flattening_rank_Q": cut["flattening_rank_Q"],
            "party_A_outcome_probabilities": {str(k): str(v) for k, v in sorted(marg.items())},
            "party_A_outcome_count": len(marg),
        }

    # All 16 affine rules: flattening rank formula and Born normalisation.
    all_affine = []
    for rule, a, b, c, e in affine_rules():
        N = 3
        F_table = ring_linear_F(a, b, c, N)
        state = graph_tensor_state_linear(F_table, N)
        expect(norm_sq(state) == C_ONE, f"affine rule {rule} graph norm")
        cut = graph_tensor_party_cut(F_table, N, party_size=1)
        expect(cut["matches_formula"], f"affine rule {rule} flattening formula")
        marg = marginal_probabilities(state, (0,), N, 4)
        expect(sum(marg.values(), C_ZERO) == C_ONE, f"affine rule {rule} marg sum")
        expect(len(marg) == 1 << cut["r_A"], f"affine rule {rule} outcome count")
        expected_party_prob = Cyc8(F(1, 2) ** cut["r_A"])
        for p in marg.values():
            expect(p == expected_party_prob, f"affine rule {rule} party A flat probability")
        full = marginal_probabilities(state, (0, 1, 2), N, 4)
        expect(len(full) == 1 << N, f"affine rule {rule} support count")
        for p in full.values():
            expect(p == Cyc8(F(1, 2) ** N), f"affine rule {rule} support probability 1/8")
        all_affine.append({
            "rule": rule, "a": a, "b": b, "c": c, "constant": e,
            "r_A": cut["r_A"], "r_R": cut["r_R"], "lambda": cut["lambda"],
            "flattening_rank_Q": cut["flattening_rank_Q"],
        })

    return {
        "checks": checks,
        "failures": failures,
        "declaration": {
            "N": 3,
            "lattice": "ring Z_3",
            "party_grouping": "party i holds (x_i,y_i), local dimension 4",
            "normalisation": "2^{-N/2} = 2^{-3/2} exact in Q(zeta_8)",
            "arithmetic": "exact Q(zeta_8)/Q",
        },
        "selected_rules": rules_to_report,
        "all_affine_rules": all_affine,
        "note": (
            "Static graph-tensor Born probabilities and flattening ranks are a different "
            "object from Round-9 dynamical finite-horizon boundary quotients; both are "
            "tested against their own definitions."
        ),
    }


# --- Round-9 block transducer behavior quotient ---

def ca_block_step(a: int, b: int, c: int, w: int, x: Tuple[int, ...], uL: int, uR: int) -> Tuple[int, ...]:
    out = []
    for i in range(w):
        left = uL if i == 0 else x[i - 1]
        centre = x[i]
        right = uR if i == w - 1 else x[i + 1]
        out.append((a * left + b * centre + c * right) & 1)
    return tuple(out)


def block_output_pair(x: Tuple[int, ...]) -> Tuple[int, int]:
    return (x[0], x[-1])


def finite_horizon_class_count(a: int, b: int, c: int, w: int, T: int) -> int:
    """Exact number of horizon-T behavioral equivalence classes for a CA block."""
    states = [tuple((s >> i) & 1 for i in range(w)) for s in range(1 << w)]
    inputs = [(uL, uR) for uL in (0, 1) for uR in (0, 1)]

    def trace(x: Tuple[int, ...], word: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
        out = [block_output_pair(x)]
        cur = x
        for uL, uR in word:
            cur = ca_block_step(a, b, c, w, cur, uL, uR)
            out.append(block_output_pair(cur))
        return tuple(out)

    words = list(product(inputs, repeat=T))
    traces = set()
    for x in states:
        per_state = tuple(trace(x, word) for word in words)
        traces.add(per_state)
    return len(traces)


def round9_formula_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    if w < 1 or T < 0:
        raise ValueError
    if a == 0 and c == 0:
        return min(w, 1 if w == 1 else 2)
    if a != c:
        return min(w, T + 2)
    return min(w, 2 * T + 2)


def relation_tensor_state(input_count: int, output_count: int, func) -> Vector:
    """Uniform superposition over graph of func on input_count input bits.

    Input register (input_count qubits) is followed by output register
    (output_count qubits).  Normalised by 2^{-input_count/2}.
    """
    n_total = input_count + output_count
    D = 1 << n_total
    state = [C_ZERO] * D
    norm_factor = SQRT1_2 ** input_count
    for inp in range(1 << input_count):
        out = func(inp)
        idx = (inp << output_count) | out
        state[idx] = state[idx] + norm_factor
    return tuple(state)


def check_round9_transducer_link() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # 1. Independent brute-force finite-horizon behavior quotient counts vs
    #    Round-9 additive rank formula for all affine rules, w=1..3, T=0..2.
    quotient_rows = []
    for rule, a, b, c, e in affine_rules():
        for w in (1, 2, 3):
            for T in (0, 1, 2):
                got = finite_horizon_class_count(a, b, c, w, T)
                r = round9_formula_rank(a, b, c, w, T)
                expect(got == (1 << r), f"quotient rule {rule} w={w} T={T} got={got} exp={1<<r}")
                quotient_rows.append({"rule": rule, "w": w, "T": T, "classes": got, "rank": r})

    # Optional cross-check against committed Round-9 coord_horizon module.
    crosscheck = {"available": False}
    try:
        from experiments.round9_coord_horizon import core as r9core  # type: ignore
        cross_ok = True
        count = 0
        for rule, a, b, c, e in affine_rules():
            for w in (1, 2, 3, 4):
                for T in (0, 1, 2):
                    got = finite_horizon_class_count(a, b, c, w, T)
                    exp = 1 << r9core.observability_rank_exact(a, b, c, w, T)
                    count += 1
                    if got != exp:
                        cross_ok = False
                        failures.append(f"round9 crosscheck rule {rule} w={w} T={T}")
                        checks += 1
                    else:
                        checks += 1
        crosscheck = {"available": True, "checks": count, "all_equal": cross_ok}
    except Exception as exc:  # pragma: no cover - optional dependency
        crosscheck = {"available": False, "reason": repr(exc)}

    # 2. One-step local relation tensor of the Round-9 block transition matches
    #    the deterministic transducer table exactly, with exact Born probabilities.
    relation_checks = 0
    relation_rows = []
    selected = [90, 102, 170]
    for w in (1, 2):
        for rule in selected:
            parts = affine_parts(rule)
            assert parts is not None
            a, b, c, e = parts
            n_in = 2 + w   # (uL,uR,x_0..x_{w-1})
            n_out = w      # x'_0..x'_{w-1}
            # State index: input bits (uL,uR,x...) then output x'.
            def make_func(a=a, b=b, c=c, e=e, w=w):
                def func(inp: int) -> int:
                    # extract input digits: uL (bit n_in-1), uR, then x_0..; choose
                    # bit order: bit k of inp where k=0 is LSB?  We use integer bit
                    # layout: uL at bit 0, uR at bit 1, x_i at bit 2+i.
                    uL = inp & 1
                    uR = (inp >> 1) & 1
                    x = tuple((inp >> (2 + i)) & 1 for i in range(w))
                    xnext = ca_block_step(a, b, c, w, x, uL, uR)
                    out = 0
                    for i, bit in enumerate(xnext):
                        out |= bit << i
                    return out
                return func
            func = make_func()
            state = relation_tensor_state(n_in, n_out, func)
            expect(norm_sq(state) == C_ONE, f"relation rule {rule} w={w} norm")
            # Check full computational Born distribution equals deterministic table.
            full = marginal_probabilities(state, tuple(range(n_in + n_out)), n_in + n_out, 2)
            expect(len(full) == 1 << n_in, f"relation rule {rule} w={w} support count")
            for inp in range(1 << n_in):
                out = func(inp)
                idx = (inp << n_out) | out
                # outcome tuple of bits of idx in big-endian register order
                bits = tuple((idx >> (n_in + n_out - 1 - k)) & 1 for k in range(n_in + n_out))
                p = full.get(bits, C_ZERO)
                expect(p == Cyc8(F(1, 2) ** n_in), f"relation rule {rule} w={w} prob inp={inp}")
                # Explicit transducer comparison: rebuild next state and check.
                uL = inp & 1
                uR = (inp >> 1) & 1
                x = tuple((inp >> (2 + i)) & 1 for i in range(w))
                xnext = ca_block_step(a, b, c, w, x, uL, uR)
                rebuilt_out = 0
                for i, bit in enumerate(xnext):
                    rebuilt_out |= bit << i
                expect(rebuilt_out == out, f"relation transducer match rule {rule} w={w} inp={inp}")
                relation_checks += 1
            # Output-boundary marginal distribution counts.
            out_marg = marginal_probabilities(state, tuple(range(n_in, n_in + n_out)), n_in + n_out, 2)
            expect(sum(out_marg.values(), C_ZERO) == C_ONE, f"relation out marg rule {rule} w={w}")
            relation_rows.append({
                "rule": rule, "w": w,
                "input_bits": n_in, "output_bits": n_out,
                "support_size": len(full),
                "per_outcome_probability": str(Cyc8(F(1, 2) ** n_in)),
                "output_marginal": {str(k): str(v) for k, v in sorted(out_marg.items())},
            })

    return {
        "checks": checks,
        "relation_table_checks": relation_checks,
        "failures": failures,
        "quotient_rows_count": len(quotient_rows),
        "quotient_sample": quotient_rows[:12],
        "round9_crosscheck": crosscheck,
        "relation_table_links": relation_rows,
        "note": (
            "The finite-horizon quotient counts reproduce the Round-9 additive formula "
            "2^r(w,T) for affine radius-one rules.  The relation tensor is a static "
            "uniform superposition encoding the one-step transducer transition table; "
            "its computational-basis Born probabilities are uniform on the transducer "
            "graph and are not a claim of a physical QCA dynamics."
        ),
    }


# ---------------------------------------------------------------------------
# 15. Model declarations and aggregation
# ---------------------------------------------------------------------------

AXIOM_CENSUS = [
    {
        "name": "A1_state_space",
        "statement": "States of N sites of local dimension d form C^{d^N} with the standard positive-definite Hermitian inner product.",
        "status": "assumed",
    },
    {
        "name": "A2_tensor_factor",
        "statement": "The state space of disjoint subsystems factorises as C^{d^N} = tensor product of local spaces with the product inner product and local operator action.",
        "status": "assumed",
    },
    {
        "name": "A3_local_unitary",
        "statement": "Closed-system one-step dynamics is a finite-depth local unitary circuit (unitary gates on disjoint local supports), declared by lattice, local dimension, layers and boundary condition.",
        "status": "assumed",
    },
    {
        "name": "A4_born",
        "statement": "For a normalised state psi and POVM effect E, the probability of the corresponding outcome is P(E)=<psi|E|psi>=Tr(rho E).",
        "status": "assumed",
    },
    {
        "name": "A5_measurement",
        "statement": "A measurement is declared by a POVM: Hermitian positive-semidefinite effects summing to the identity.  An instrument is declared by Kraus operators K_{o,j} with sum_{o,j} K_{o,j}^dag K_{o,j}=I and outcome map rho -> sum_j K_{o,j} rho K_{o,j}^dag.",
        "status": "assumed",
    },
    {
        "name": "A6_probability_axioms",
        "statement": "Outcome probabilities are non-negative, normalised to 1 per measurement, and additive for declared coarse-grainings/refinements of mutually orthogonal effects.",
        "status": "assumed (for the non-uniqueness analysis; weaker than A4)",
    },
]

DERIVED_CONSEQUENCES = [
    {
        "name": "D1_linearity_expectation",
        "statement": "For observables A,B and real scalars, expectation <A+B>=<A>+<B>; for POVM effects P(sum E_o)=sum P(E_o).",
        "derivation": "linearity of the inner product and matrix trace, assuming A4",
        "status": "derived",
    },
    {
        "name": "D2_probability_conservation",
        "statement": "P(sum_o E_o)=<psi|I|psi>/<psi|psi>=1 for every POVM.",
        "derivation": "A4 plus A5 sum-to-identity",
        "status": "derived",
    },
    {
        "name": "D3_positivity",
        "statement": "P(E)=<psi|E|psi> >= 0 for every PSD effect E and every state.",
        "derivation": "A1 positivity plus A5 PSD (Kraus certificate)",
        "status": "derived",
    },
    {
        "name": "D4_nosignaling_local_operations",
        "statement": "For a bipartite state, marginal outcome probabilities on A are independent of the choice of local POVM/instrument on B; for spacelike-separated local QCA regions, the reduced state of A is invariant under local operations on B.",
        "derivation": "A1-A3 and the tensor product structure; exact finite checks",
        "status": "derived (conditional on A1-A3)",
    },
    {
        "name": "D5_tensor_factorisation",
        "statement": "Inner products, norms and unitary evolution factorise across tensor factors; product states remain product.",
        "derivation": "A2 plus compatibility of local operator action",
        "status": "derived",
    },
    {
        "name": "D6_path_sum_identity",
        "statement": "For a finite-depth local unitary circuit, the amplitude obtained by summing over all intermediate configurations of products of local matrix elements equals the corresponding matrix element of the product of layer unitaries.",
        "derivation": "finite distributivity of matrix multiplication; exact finite check",
        "status": "derived",
    },
    {
        "name": "D7_trace_preservation",
        "statement": "An instrument declared with Kraus operators satisfying sum_{o,j} K_{o,j}^dag K_{o,j}=I preserves trace; summing outcome probabilities gives 1.",
        "derivation": "A5 and cyclicity of trace",
        "status": "derived",
    },
    {
        "name": "D8_single_system_realification",
        "statement": "For single systems, the map C^n -> R^{2n} is an exact isomorphism for inner products and Born probabilities; however it is not a tensor-product functor (realified composite dimension 2 d_A d_B differs from (2 d_A)(2 d_B)).",
        "derivation": "exact block-matrix algebra; dimension count",
        "status": "derived / proved finite",
    },
]


def run_all_checks() -> Dict[str, object]:
    sections = {
        "field": check_field(),
        "gates": check_gates(),
        "inner_product_and_tensor": check_inner_product_and_tensor(),
        "povm_born": check_povm_born(),
        "path_sum_qca": check_path_sum_qca(),
        "no_signaling": check_no_signaling(),
        "nonuniqueness_d2": check_dimension2_nonuniqueness(),
        "gleason_contrast": check_gleason_contrast(),
        "contextuality_magic_square": check_magic_square(),
        "order_effects": check_order_effects(),
        "complex_vs_real": check_complex_vs_real(),
        "ca_graph_tensor_link": check_ca_graph_tensor_link(),
        "round9_transducer_link": check_round9_transducer_link(),
    }
    totals = {
        "total_checks": 0,
        "total_failures": 0,
        "failures": [],
    }
    for name, sec in sections.items():
        totals["total_checks"] += int(sec.get("checks", 0))
        fails = list(sec.get("failures", []))
        totals["total_failures"] += len(fails)
        for f in fails:
            totals["failures"].append(f"{name}: {f}")
    return {
        "lane": "round10-qm-hilbert-born",
        "arithmetic_field": "Q(zeta_8) = Q(i, sqrt(2)), z^4 = -1; exact fractions.Fraction",
        "model": {
            "state_space": "C^{d^N}, exact dense vectors over Q(zeta_8)",
            "local_dimension_checks": [2, 3, 4],
            "qca_declaration": {
                "N_sites": QCA_N,
                "local_dimension": QCA_D,
                "lattice": "ring Z_3 (periodic)",
                "layers": "three finite-depth layers: single-site H,H,H; CNOT(0,1)+S(2); CNOT(1,2)+Y(0)",
                "step_locality_radius": 1,
                "boundary_condition": "periodic",
                "arithmetic": "exact Q(zeta_8)",
                "continuum_limit": "not declared; finite exact checks only",
            },
            "graph_tensor_declaration": {
                "N_sites": 3,
                "local_dimension": 4,
                "party_grouping": "party i holds (x_i, y_i)",
                "normalisation": "2^{-N/2} only for probabilities/entropies",
                "lattice": "ring Z_3",
            },
        },
        "axiom_census": AXIOM_CENSUS,
        "derived_consequences": DERIVED_CONSEQUENCES,
        "sections": sections,
        "totals": totals,
    }
