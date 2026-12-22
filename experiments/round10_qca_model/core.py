"""Canonical Round-10 QCA model and exact reference implementation.

This lane is a scoping/model milestone.  It defines two explicitly separated
finite-dimensional model sectors over exact arithmetic and gives executable
checks for their primitives and their bridge to Round 1--9 CA primitives.

Arithmetic field: Gaussian rationals Q(i).  Every finite check below is exact
(QI = pair of Fractions (re, im)); no floating point is used as evidence.
Formal Laurent polynomials in z=e^{ik} have coefficients in Q(i).

Conventions
-----------
* TP-QCA (tensor-product local QCA): local dimension d, lattice ring
  Z_N or open block {0..N-1}, Hilbert space (C^d)^{otimes N}, global basis
  index ``sum_j a_j * d**j`` (site 0 least significant).  Finite-depth local
  circuits with declared layers; Heisenberg action on Pauli/operator basis;
  path-sum amplitudes; reduced states by exact partial trace.
* SI-QCA (shift-invariant local-rule / Bloch QCA): single-cell local degree
  of freedom C^d on lattice Z or ring Z_N, Hilbert space C^{|Lambda|} otimes
  C^d, ring basis index ``j*d + alpha`` (site-major).  One-step unitary with
  finite kernel ``(U psi)_{j,beta} = sum_{m,alpha} A_m[beta,alpha] psi_{j+m,alpha}``
  and Fourier symbol ``U(k) = sum_m A_m z^m`` with ``z = exp(i k)``.
  Conditional shifts right by s act as z^{-s}.  This is the finite symbol
  sector used for dispersion bands (e.g. 1+1D coin+shift / Dirac QCA).
* A general tensor-product QCA does not have a single d x d Bloch symbol.
  The two sectors are declared separately; the bridge is stated explicitly
  (e.g. a linear permutation QCA restricted to a one-excitation subspace is
  a scalar SI-QCA walk).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Exact field Q(i)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class QI:
    """Exact Gaussian rational re + i*im."""

    re: Fraction = Fraction(0)
    im: Fraction = Fraction(0)

    def __post_init__(self) -> None:
        object.__setattr__(self, "re", Fraction(self.re))
        object.__setattr__(self, "im", Fraction(self.im))

    def __add__(self, other: Any) -> "QI":
        o = _as_qi(other)
        if o is None:
            return NotImplemented
        return QI(self.re + o.re, self.im + o.im)

    __radd__ = __add__

    def __sub__(self, other: Any) -> "QI":
        o = _as_qi(other)
        if o is None:
            return NotImplemented
        return QI(self.re - o.re, self.im - o.im)

    def __rsub__(self, other: Any) -> "QI":
        o = _as_qi(other)
        if o is None:
            return NotImplemented
        return QI(o.re - self.re, o.im - self.im)

    def __mul__(self, other: Any) -> "QI":
        o = _as_qi(other)
        if o is None:
            return NotImplemented
        return QI(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    __rmul__ = __mul__

    def __truediv__(self, other: Any) -> "QI":
        o = _as_qi(other)
        if o is None:
            return NotImplemented
        return self * o.inv()

    def __rtruediv__(self, other: Any) -> "QI":
        o = _as_qi(other)
        if o is None:
            return NotImplemented
        return o * self.inv()

    def __neg__(self) -> "QI":
        return QI(-self.re, -self.im)

    def __eq__(self, other: Any) -> bool:
        o = _as_qi(other)
        if o is None:
            return NotImplemented
        return self.re == o.re and self.im == o.im

    def __hash__(self) -> int:
        return hash((self.re, self.im))

    def is_zero(self) -> bool:
        return self.re == 0 and self.im == 0

    def conj(self) -> "QI":
        return QI(self.re, -self.im)

    def norm2(self) -> Fraction:
        return self.re * self.re + self.im * self.im

    def inv(self) -> "QI":
        n = self.norm2()
        if n == 0:
            raise ZeroDivisionError("division by zero in Q(i)")
        return QI(self.re / n, -self.im / n)

    def to_json(self) -> Dict[str, str]:
        return {"re": str(self.re), "im": str(self.im)}

    def __repr__(self) -> str:  # pragma: no cover - readability aid
        if self.im == 0:
            return f"QI({self.re})"
        return f"QI({self.re},{self.im}i)"


def _as_qi(x: Any) -> Optional[QI]:
    if isinstance(x, QI):
        return x
    if isinstance(x, (int, Fraction)):
        return QI(Fraction(x), Fraction(0))
    return None


ZERO = QI(0, 0)
ONE = QI(1, 0)
IMAG = QI(0, 1)
NEG_ONE = QI(-1, 0)


def qi_pow(z: QI, n: int) -> QI:
    if n < 0:
        return qi_pow(z.inv(), -n)
    out = ONE
    base = z
    e = n
    while e:
        if e & 1:
            out = out * base
        base = base * base
        e >>= 1
    return out


# ---------------------------------------------------------------------------
# Matrix algebra over Q(i)
# ---------------------------------------------------------------------------

Matrix = List[List[QI]]
Vector = List[QI]


def mat_zero(n: int, m: int) -> Matrix:
    return [[ZERO for _ in range(m)] for _ in range(n)]


def mat_eye(n: int) -> Matrix:
    M = mat_zero(n, n)
    for i in range(n):
        M[i][i] = ONE
    return M


def mat_from_ints(rows: Sequence[Sequence[int]]) -> Matrix:
    return [[QI(x, 0) for x in row] for row in rows]


def mat_add(A: Matrix, B: Matrix) -> Matrix:
    return [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_sub(A: Matrix, B: Matrix) -> Matrix:
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_scale(A: Matrix, c: Any) -> Matrix:
    cq = _as_qi(c)
    assert cq is not None
    return [[a * cq for a in row] for row in A]


def mat_mul(A: Matrix, B: Matrix) -> Matrix:
    n = len(A)
    k = len(B)
    m = len(B[0])
    assert len(A[0]) == k
    C = mat_zero(n, m)
    for i in range(n):
        Ci = C[i]
        for t in range(k):
            a = A[i][t]
            if a.is_zero():
                continue
            Bt = B[t]
            for j in range(m):
                b = Bt[j]
                if not b.is_zero():
                    Ci[j] = Ci[j] + a * b
    return C


def mat_adjoint(A: Matrix) -> Matrix:
    n = len(A)
    m = len(A[0])
    return [[A[j][i].conj() for j in range(n)] for i in range(m)]


def mat_conj(A: Matrix) -> Matrix:
    return [[a.conj() for a in row] for row in A]


def mat_transpose(A: Matrix) -> Matrix:
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def mat_equal(A: Matrix, B: Matrix) -> bool:
    return len(A) == len(B) and all(
        len(ra) == len(rb) and all(a == b for a, b in zip(ra, rb))
        for ra, rb in zip(A, B)
    )


def mat_is_unitary(U: Matrix) -> bool:
    n = len(U)
    return all(len(row) == n for row in U) and mat_equal(mat_mul(mat_adjoint(U), U), mat_eye(n))


def mat_trace(A: Matrix) -> QI:
    return sum((A[i][i] for i in range(len(A))), ZERO)


def mat_vec(A: Matrix, v: Vector) -> Vector:
    out = [ZERO for _ in range(len(A))]
    for i, row in enumerate(A):
        acc = ZERO
        for a, x in zip(row, v):
            if not (a.is_zero() or x.is_zero()):
                acc = acc + a * x
        out[i] = acc
    return out


def bra_ket(bra: Vector, ket: Vector) -> QI:
    acc = ZERO
    for b, k in zip(bra, ket):
        if not (b.is_zero() or k.is_zero()):
            acc = acc + b.conj() * k
    return acc


def vec_norm2(psi: Vector) -> QI:
    return bra_ket(psi, psi)


def mat_rank_qi(A: Matrix) -> int:
    """Exact rank over the field Q(i)."""
    if not A:
        return 0
    m = [row[:] for row in A]
    nrows = len(m)
    ncols = len(m[0])
    rank = 0
    for col in range(ncols):
        piv = -1
        for r in range(rank, nrows):
            if not m[r][col].is_zero():
                piv = r
                break
        if piv < 0:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        pv = m[rank][col].inv()
        for c in range(col, ncols):
            m[rank][c] = m[rank][c] * pv
        for r in range(nrows):
            if r != rank and not m[r][col].is_zero():
                f = m[r][col]
                for c in range(col, ncols):
                    m[r][c] = m[r][c] - f * m[rank][c]
        rank += 1
        if rank == nrows:
            break
    return rank


def mat_kron_low_first(A: Matrix, B: Matrix) -> Matrix:
    """Kronecker product with A acting on the low-order (fast) index."""
    da = len(A)
    db = len(B)
    C = mat_zero(da * db, da * db)
    for a1 in range(da):
        for a2 in range(da):
            for b1 in range(db):
                for b2 in range(db):
                    C[a1 + da * b1][a2 + da * b2] = A[a1][a2] * B[b1][b2]
    return C


# ---------------------------------------------------------------------------
# Gates (exact unitary matrices over Q(i))
# ---------------------------------------------------------------------------


def gate_identity(d: int) -> Matrix:
    return mat_eye(d)


def gate_permutation(perm: Sequence[int]) -> Matrix:
    d = len(perm)
    U = mat_zero(d, d)
    for i, p in enumerate(perm):
        U[p][i] = ONE
    return U


def gate_diagonal(diag: Sequence[Any]) -> Matrix:
    d = len(diag)
    U = mat_zero(d, d)
    for i, x in enumerate(diag):
        q = _as_qi(x)
        assert q is not None
        U[i][i] = q
    return U


def gate_x() -> Matrix:
    return gate_permutation([1, 0])


def gate_z() -> Matrix:
    return gate_diagonal([1, -1])


def gate_s() -> Matrix:
    return gate_diagonal([1, IMAG])


def gate_y() -> Matrix:
    return [[ZERO, -IMAG], [IMAG, ZERO]]


def gate_rotation_3_5() -> Matrix:
    """Real orthogonal 2x2 rotation with det 1 (rational Pythagorean point)."""
    return [
        [QI(Fraction(3, 5)), QI(Fraction(4, 5))],
        [QI(Fraction(-4, 5)), QI(Fraction(3, 5))],
    ]


def gate_complex_coin_3_5() -> Matrix:
    """Unitary 2x2 over Q(i): [[3/5, 4i/5], [4i/5, 3/5]]."""
    a = Fraction(3, 5)
    b = Fraction(4, 5)
    return [[QI(a, 0), QI(0, b)], [QI(0, b), QI(a, 0)]]


def gate_cnot(control_position: int = 0) -> Matrix:
    """4x4 CNOT on two ordered sites; local index a0 + 2*a1."""
    U = mat_zero(4, 4)
    for a0 in (0, 1):
        for a1 in (0, 1):
            inp = a0 + 2 * a1
            if control_position == 0:
                out0, out1 = a0, a1 ^ a0
            else:
                out0, out1 = a0 ^ a1, a1
            out = out0 + 2 * out1
            U[out][inp] = ONE
    return U


def gate_swap() -> Matrix:
    U = mat_zero(4, 4)
    for a0 in (0, 1):
        for a1 in (0, 1):
            U[a1 + 2 * a0][a0 + 2 * a1] = ONE
    return U


def gate_cz() -> Matrix:
    return gate_diagonal([1, 1, 1, -1])


def gate_cphase_i() -> Matrix:
    return gate_diagonal([1, 1, 1, IMAG])


def gate_block_diag(blocks: Sequence[Matrix]) -> Matrix:
    sizes = [len(B) for B in blocks]
    D = sum(sizes)
    U = mat_zero(D, D)
    off = 0
    for B, s in zip(blocks, sizes):
        for i in range(s):
            for j in range(s):
                U[off + i][off + j] = B[i][j]
        off += s
    return U


def gate_coin_d4() -> Matrix:
    """Declared d=4 Dirac-like coin example (block diag of two unitaries)."""
    return gate_block_diag([gate_rotation_3_5(), gate_complex_coin_3_5()])


# ---------------------------------------------------------------------------
# Tensor-product local QCA (TP-QCA): finite-depth local circuits
# ---------------------------------------------------------------------------


class Gate:
    def __init__(self, sites: Sequence[int], matrix: Matrix):
        self.sites: Tuple[int, ...] = tuple(int(s) for s in sites)
        if not self.sites:
            raise ValueError("gate needs at least one site")
        if len(set(self.sites)) != len(self.sites):
            raise ValueError("gate sites must be distinct")
        self.matrix: Matrix = [[a for a in row] for row in matrix]

    def key(self) -> Tuple[Tuple[int, ...], Matrix]:
        return (self.sites, self.matrix)


class LocalCircuit:
    """TP-QCA finite-depth local circuit with declared layers."""

    def __init__(self, n_sites: int, d: int = 2, boundary: str = "ring"):
        if n_sites < 1 or d < 2:
            raise ValueError("n_sites>=1 and d>=2 required")
        if boundary not in ("ring", "open"):
            raise ValueError("boundary must be 'ring' or 'open'")
        self.n_sites = int(n_sites)
        self.d = int(d)
        self.boundary = boundary
        self.layers: List[List[Gate]] = []

    def add_layer(self, gates: Iterable[Any]) -> None:
        layer: List[Gate] = []
        used = set()
        for item in gates:
            if isinstance(item, Gate):
                g = item
            else:
                sites, matrix = item
                g = Gate(sites, matrix)
            for s in g.sites:
                if s < 0 or s >= self.n_sites:
                    raise ValueError(f"site {s} out of range")
                if s in used:
                    raise ValueError(f"overlapping gates in layer at site {s}")
                used.add(s)
            k = len(g.sites)
            want = self.d ** k
            if len(g.matrix) != want or any(len(row) != want for row in g.matrix):
                raise ValueError(f"gate matrix shape mismatch: expected {want}x{want}")
            layer.append(g)
        self.layers.append(layer)

    @property
    def depth(self) -> int:
        return len(self.layers)

    def gate_diameter(self, g: Gate) -> int:
        if len(g.sites) <= 1:
            return 0
        return max(
            lattice_distance(self.n_sites, self.boundary, a, b)
            for a in g.sites
            for b in g.sites
        )

    @property
    def light_cone_radius(self) -> int:
        if not self.layers:
            return 0
        return max((self.gate_diameter(g) for layer in self.layers for g in layer), default=0)


def lattice_distance(n_sites: int, boundary: str, i: int, j: int) -> int:
    if boundary == "open":
        return abs(i - j)
    if boundary == "ring":
        delta = abs(i - j)
        return min(delta, n_sites - delta)
    raise ValueError(boundary)


def _apply_gate_to_statevector(psi: Vector, g: Gate, n: int, d: int) -> Vector:
    dim = d ** n
    k = len(g.sites)
    ldim = d ** k
    site_powers = [d ** s for s in g.sites]
    out = [ZERO for _ in range(dim)]
    for idx in range(dim):
        val = psi[idx]
        if val.is_zero():
            continue
        digits = [(idx // d ** s) % d for s in g.sites]
        loc_in = 0
        rest = idx
        for t in range(k):
            loc_in += digits[t] * (d ** t)
            rest -= digits[t] * site_powers[t]
        for loc_out in range(ldim):
            coeff = g.matrix[loc_out][loc_in]
            if coeff.is_zero():
                continue
            new_idx = rest
            tmp = loc_out
            for t in range(k):
                digit = tmp % d
                tmp //= d
                new_idx += digit * site_powers[t]
            out[new_idx] = out[new_idx] + val * coeff
    return out


def apply_circuit_to_statevector(circuit: LocalCircuit, psi: Vector) -> Vector:
    if len(psi) != circuit.d ** circuit.n_sites:
        raise ValueError("statevector dimension mismatch")
    cur = psi[:]
    for layer in circuit.layers:
        for g in layer:
            cur = _apply_gate_to_statevector(cur, g, circuit.n_sites, circuit.d)
    return cur


def circuit_unitary(circuit: LocalCircuit) -> Matrix:
    dim = circuit.d ** circuit.n_sites
    U = mat_zero(dim, dim)
    for in_idx in range(dim):
        psi = [ZERO for _ in range(dim)]
        psi[in_idx] = ONE
        out = apply_circuit_to_statevector(circuit, psi)
        for row in range(dim):
            U[row][in_idx] = out[row]
    return U


def heisenberg_support_sites(circuit: LocalCircuit, initial_sites: Iterable[int], repeat: int = 1) -> Tuple[int, ...]:
    """Exact support propagation under Heisenberg conjugation by the circuit."""
    S = set(int(s) for s in initial_sites)
    for _ in range(repeat):
        for layer in reversed(circuit.layers):
            for g in layer:
                if S.intersection(g.sites):
                    S.update(g.sites)
    return tuple(sorted(S))


def heisenberg_support_trace(circuit: LocalCircuit, initial_sites: Iterable[int], repeat: int) -> List[Tuple[int, ...]]:
    out = []
    S = set(int(s) for s in initial_sites)
    out.append(tuple(sorted(S)))
    for _ in range(repeat):
        for layer in reversed(circuit.layers):
            for g in layer:
                if S.intersection(g.sites):
                    S.update(g.sites)
        out.append(tuple(sorted(S)))
    return out


def ball_sites(n_sites: int, boundary: str, center: int, radius: int) -> Tuple[int, ...]:
    return tuple(
        j for j in range(n_sites) if lattice_distance(n_sites, boundary, center, j) <= radius
    )


# ---------------------------------------------------------------------------
# Pauli algebra (d=2) and Heisenberg action
# ---------------------------------------------------------------------------

_PAULI_CACHE: Dict[str, Matrix] = {}


def pauli_letter_matrix(letter: str) -> Matrix:
    if letter == "I":
        return mat_eye(2)
    if letter == "X":
        return gate_x()
    if letter == "Y":
        return gate_y()
    if letter == "Z":
        return gate_z()
    raise ValueError(f"unknown Pauli letter {letter}")


def pauli_string_matrix(s: str) -> Matrix:
    if s in _PAULI_CACHE:
        return _PAULI_CACHE[s]
    M = mat_eye(1)
    for j, letter in enumerate(s):
        M = mat_kron_low_first(M, pauli_letter_matrix(letter)) if j > 0 else pauli_letter_matrix(letter)
    _PAULI_CACHE[s] = M
    return M


def all_pauli_strings(n: int) -> List[str]:
    return ["".join(p) for p in product("IXYZ", repeat=n)]


def heisenberg_conjugate(circuit: LocalCircuit, O: Matrix) -> Matrix:
    U = circuit_unitary(circuit)
    return mat_mul(mat_mul(mat_adjoint(U), O), U)


def pauli_decompose(O: Matrix, n: int) -> Dict[str, QI]:
    """Decompose a 2^n x 2^n operator in the Pauli-string basis."""
    dim = 2 ** n
    denom = QI(dim, 0)
    out: Dict[str, QI] = {}
    for s in all_pauli_strings(n):
        P = pauli_string_matrix(s)
        acc = ZERO
        for i in range(dim):
            Pi = P[i]
            for j in range(dim):
                if Pi[j].is_zero() or O[j][i].is_zero():
                    continue
                acc = acc + Pi[j] * O[j][i]
        coeff = acc / denom
        if not coeff.is_zero():
            out[s] = coeff
    return out


def pauli_string_to_xz(s: str) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    xs, zs = [], []
    for letter in s:
        xs.append(1 if letter in ("X", "Y") else 0)
        zs.append(1 if letter in ("Z", "Y") else 0)
    return tuple(xs), tuple(zs)


def xz_to_pauli_string(xs: Sequence[int], zs: Sequence[int]) -> str:
    letters = []
    for x, z in zip(xs, zs):
        if x and z:
            letters.append("Y")
        elif x:
            letters.append("X")
        elif z:
            letters.append("Z")
        else:
            letters.append("I")
    return "".join(letters)


def operator_support(circuit: LocalCircuit, O: Matrix, n: int) -> Tuple[int, ...]:
    dec = pauli_decompose(heisenberg_conjugate(circuit, O), n)
    support = set()
    for s in dec:
        for j, letter in enumerate(s):
            if letter != "I":
                support.add(j)
    return tuple(sorted(support))


def matrix_commutator_zero(A: Matrix, B: Matrix) -> bool:
    return mat_equal(mat_mul(A, B), mat_mul(B, A))


def local_pauli(n: int, site: int, letter: str) -> Matrix:
    s = ["I"] * n
    s[site] = letter
    return pauli_string_matrix("".join(s))


# ---------------------------------------------------------------------------
# Tensor / path-sum amplitudes and reduced states
# ---------------------------------------------------------------------------


def config_index(config: Sequence[int], d: int) -> int:
    idx = 0
    for j, a in enumerate(config):
        idx += int(a) * (d ** j)
    return idx


def index_config(idx: int, n: int, d: int) -> Tuple[int, ...]:
    out = []
    for _ in range(n):
        out.append(idx % d)
        idx //= d
    return tuple(out)


def product_state(local_vectors: Sequence[Sequence[Any]], d: int) -> Vector:
    n = len(local_vectors)
    qvecs: List[List[QI]] = []
    for v in local_vectors:
        qv = [_as_qi(x) for x in v]
        if len(qv) != d or any(x is None for x in qv):
            raise ValueError("product state local vector dimension mismatch")
        qvecs.append([x for x in qv if x is not None])
    psi = [ZERO for _ in range(d ** n)]
    for cfg in product(range(d), repeat=n):
        amp = ONE
        for j, a in enumerate(cfg):
            amp = amp * qvecs[j][a]
            if amp.is_zero():
                break
        psi[config_index(cfg, d)] = amp
    return psi


def basis_product_vectors(n: int, d: int, config: Sequence[int]) -> List[List[QI]]:
    out = []
    for j in range(n):
        v = [ZERO for _ in range(d)]
        v[int(config[j])] = ONE
        out.append(v)
    return out


def density_matrix(psi: Vector) -> Matrix:
    return [[psi[i] * psi[j].conj() for j in range(len(psi))] for i in range(len(psi))]


def is_hermitian(M: Matrix) -> bool:
    return mat_equal(M, mat_adjoint(M))


def partial_trace(rho: Matrix, n: int, d: int, keep_sites: Sequence[int]) -> Matrix:
    keep = tuple(sorted(int(s) for s in keep_sites))
    if len(set(keep)) != len(keep) or any(s < 0 or s >= n for s in keep):
        raise ValueError("bad keep_sites")
    trace_sites = tuple(j for j in range(n) if j not in set(keep))
    dim_keep = d ** len(keep)
    dim_tr = d ** len(trace_sites)
    keep_indices: List[int] = []
    for cfg in product(range(d), repeat=len(keep)):
        idx = 0
        for site, a in zip(keep, cfg):
            idx += a * (d ** site)
        keep_indices.append(idx)
    tr_indices: List[int] = []
    for cfg in product(range(d), repeat=len(trace_sites)):
        idx = 0
        for site, a in zip(trace_sites, cfg):
            idx += a * (d ** site)
        tr_indices.append(idx)
    out = mat_zero(dim_keep, dim_keep)
    for i, bi in enumerate(keep_indices):
        for j, bj in enumerate(keep_indices):
            acc = ZERO
            for t in tr_indices:
                acc = acc + rho[bi + t][bj + t]
            out[i][j] = acc
    return out


def reduced_gram_factor(psi: Vector, n: int, d: int, keep_sites: Sequence[int]) -> Matrix:
    """Return V with rho_keep = V V^dagger (exact PSD witness for pure states)."""
    keep = tuple(sorted(int(s) for s in keep_sites))
    trace_sites = tuple(j for j in range(n) if j not in set(keep))
    dim_keep = d ** len(keep)
    dim_tr = d ** len(trace_sites)
    keep_indices = []
    for cfg in product(range(d), repeat=len(keep)):
        idx = 0
        for site, a in zip(keep, cfg):
            idx += a * (d ** site)
        keep_indices.append(idx)
    tr_indices = []
    for cfg in product(range(d), repeat=len(trace_sites)):
        idx = 0
        for site, a in zip(trace_sites, cfg):
            idx += a * (d ** site)
        tr_indices.append(idx)
    V = [[psi[bi + t] for t in tr_indices] for bi in keep_indices]
    return V


def layer_transition_amplitude(layer: Sequence[Gate], x_out: Sequence[int], x_in: Sequence[int], n: int, d: int) -> QI:
    amp = ONE
    touched = set()
    for g in layer:
        loc_in = 0
        loc_out = 0
        for t, s in enumerate(g.sites):
            loc_in += x_in[s] * (d ** t)
            loc_out += x_out[s] * (d ** t)
            touched.add(s)
        coeff = g.matrix[loc_out][loc_in]
        if coeff.is_zero():
            return ZERO
        amp = amp * coeff
    for j in range(n):
        if j not in touched and x_out[j] != x_in[j]:
            return ZERO
    return amp


def path_sum_amplitude(
    circuit: LocalCircuit,
    init_vectors: Sequence[Sequence[Any]],
    final_vectors: Sequence[Sequence[Any]],
) -> QI:
    """Path sum over all spacetime configurations of the declared slab."""
    n, d = circuit.n_sites, circuit.d
    cfgs = list(product(range(d), repeat=n))
    init_w: Dict[int, QI] = {}
    for cfg in cfgs:
        amp = ONE
        for j, a in enumerate(cfg):
            q = _as_qi(init_vectors[j][a])
            assert q is not None
            amp = amp * q
            if amp.is_zero():
                break
        init_w[config_index(cfg, d)] = amp
    state = dict(init_w)
    for layer in circuit.layers:
        nxt: Dict[int, QI] = {}
        for y_idx, y_cfg in ((config_index(c, d), c) for c in cfgs):
            acc = ZERO
            for x_cfg in cfgs:
                x_idx = config_index(x_cfg, d)
                sx = state[x_idx]
                if sx.is_zero():
                    continue
                ta = layer_transition_amplitude(layer, y_cfg, x_cfg, n, d)
                if not ta.is_zero():
                    acc = acc + ta * sx
            nxt[y_idx] = acc
        state = nxt
    total = ZERO
    for cfg in cfgs:
        bra = ONE
        for j, a in enumerate(cfg):
            q = _as_qi(final_vectors[j][a])
            assert q is not None
            bra = bra * q.conj()
            if bra.is_zero():
                break
        idx = config_index(cfg, d)
        if not (bra.is_zero() or state[idx].is_zero()):
            total = total + bra * state[idx]
    return total


def explicit_path_sum_amplitude(
    circuit: LocalCircuit,
    init_vectors: Sequence[Sequence[Any]],
    final_vectors: Sequence[Sequence[Any]],
    max_paths: int = 2_000_000,
) -> Tuple[QI, int]:
    """Literal enumeration over x_0,...,x_T; returns (amplitude, path_count)."""
    n, d = circuit.n_sites, circuit.d
    T = len(circuit.layers)
    n_cfg = d ** n
    n_paths = n_cfg ** (T + 1)
    if n_paths > max_paths:
        raise ValueError(f"path count {n_paths} exceeds cap {max_paths}")
    cfgs = list(product(range(d), repeat=n))
    total = ZERO
    count = 0
    for path in product(cfgs, repeat=T + 1):
        count += 1
        amp = ONE
        for j, a in enumerate(path[0]):
            q = _as_qi(init_vectors[j][a])
            assert q is not None
            amp = amp * q
        if amp.is_zero():
            continue
        for t, layer in enumerate(circuit.layers):
            ta = layer_transition_amplitude(layer, path[t + 1], path[t], n, d)
            if ta.is_zero():
                amp = ZERO
                break
            amp = amp * ta
        if amp.is_zero():
            continue
        for j, a in enumerate(path[-1]):
            q = _as_qi(final_vectors[j][a])
            assert q is not None
            amp = amp * q.conj()
        total = total + amp
    return total, count


def direct_circuit_amplitude(
    circuit: LocalCircuit,
    init_vectors: Sequence[Sequence[Any]],
    final_vectors: Sequence[Sequence[Any]],
) -> QI:
    init_psi = product_state(init_vectors, circuit.d)
    final_psi = product_state(final_vectors, circuit.d)
    evolved = apply_circuit_to_statevector(circuit, init_psi)
    return bra_ket(final_psi, evolved)


# ---------------------------------------------------------------------------
# Laurent polynomials and shift-invariant local-rule QCA (SI-QCA)
# ---------------------------------------------------------------------------


class LaurentPoly:
    """Finite Laurent polynomial in z over Q(i)."""

    __slots__ = ("terms",)

    def __init__(self, terms: Optional[Dict[int, QI]] = None):
        clean: Dict[int, QI] = {}
        if terms:
            for e, c in terms.items():
                q = _as_qi(c)
                if q is None:
                    raise TypeError("LaurentPoly coefficients must be Q(i)")
                if not q.is_zero():
                    clean[int(e)] = q
        self.terms = clean

    @staticmethod
    def zero() -> "LaurentPoly":
        return LaurentPoly({})

    @staticmethod
    def one() -> "LaurentPoly":
        return LaurentPoly({0: ONE})

    @staticmethod
    def constant(c: Any) -> "LaurentPoly":
        q = _as_qi(c)
        assert q is not None
        return LaurentPoly({0: q})

    @staticmethod
    def monomial(exp: int, coeff: Any = 1) -> "LaurentPoly":
        return LaurentPoly({exp: coeff})

    def is_zero(self) -> bool:
        return not self.terms

    def __add__(self, other: Any) -> "LaurentPoly":
        if not isinstance(other, LaurentPoly):
            other = LaurentPoly.constant(other)
        out = dict(self.terms)
        for e, c in other.terms.items():
            out[e] = out.get(e, ZERO) + c
        return LaurentPoly(out)

    __radd__ = __add__

    def __sub__(self, other: Any) -> "LaurentPoly":
        if not isinstance(other, LaurentPoly):
            other = LaurentPoly.constant(other)
        return self + (-other)

    def __rsub__(self, other: Any) -> "LaurentPoly":
        return LaurentPoly.constant(other) - self

    def __neg__(self) -> "LaurentPoly":
        return LaurentPoly({e: -c for e, c in self.terms.items()})

    def __mul__(self, other: Any) -> "LaurentPoly":
        if not isinstance(other, LaurentPoly):
            other = LaurentPoly.constant(other)
        out: Dict[int, QI] = {}
        for e1, c1 in self.terms.items():
            for e2, c2 in other.terms.items():
                e = e1 + e2
                out[e] = out.get(e, ZERO) + c1 * c2
        return LaurentPoly(out)

    __rmul__ = __mul__

    def star(self) -> "LaurentPoly":
        """Adjoint on the unit circle: z -> z^{-1}, coefficients conjugated."""
        return LaurentPoly({-e: c.conj() for e, c in self.terms.items()})

    def evaluate(self, z: QI) -> QI:
        acc = ZERO
        for e, c in self.terms.items():
            acc = acc + c * qi_pow(z, e)
        return acc

    def max_abs_exponent(self) -> int:
        return max((abs(e) for e in self.terms), default=0)

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, LaurentPoly):
            other = LaurentPoly.constant(other)
        return self.terms == other.terms

    def to_json(self) -> List[List[Any]]:
        return [[e, str(c.re), str(c.im)] for e, c in sorted(self.terms.items())]

    def __repr__(self) -> str:  # pragma: no cover
        return f"LaurentPoly({self.terms})"


PolyMatrix = List[List[LaurentPoly]]


def poly_mat_identity(d: int) -> PolyMatrix:
    return [[LaurentPoly.one() if i == j else LaurentPoly.zero() for j in range(d)] for i in range(d)]


def poly_mat_mul(A: PolyMatrix, B: PolyMatrix) -> PolyMatrix:
    n = len(A)
    k = len(B)
    m = len(B[0])
    C: PolyMatrix = [[LaurentPoly.zero() for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a.is_zero():
                continue
            for j in range(m):
                b = B[t][j]
                if not b.is_zero():
                    C[i][j] = C[i][j] + a * b
    return C


def poly_mat_star(A: PolyMatrix) -> PolyMatrix:
    n = len(A)
    m = len(A[0])
    return [[A[j][i].star() for j in range(n)] for i in range(m)]


def poly_mat_equal(A: PolyMatrix, B: PolyMatrix) -> bool:
    return len(A) == len(B) and all(
        len(ra) == len(rb) and all(a == b for a, b in zip(ra, rb))
        for ra, rb in zip(A, B)
    )


def symbol_is_unitary(symbol: PolyMatrix) -> bool:
    d = len(symbol)
    return all(len(row) == d for row in symbol) and poly_mat_equal(
        poly_mat_mul(poly_mat_star(symbol), symbol), poly_mat_identity(d)
    )


def symbol_kernel(symbol: PolyMatrix, d: int) -> Dict[int, Matrix]:
    kernel: Dict[int, Matrix] = {}
    for beta in range(d):
        for alpha in range(d):
            for e, coeff in symbol[beta][alpha].terms.items():
                if e not in kernel:
                    kernel[e] = mat_zero(d, d)
                kernel[e][beta][alpha] = kernel[e][beta][alpha] + coeff
    return {e: M for e, M in sorted(kernel.items())}


def symbol_evaluate(symbol: PolyMatrix, z: QI) -> Matrix:
    return [[symbol[i][j].evaluate(z) for j in range(len(symbol[0]))] for i in range(len(symbol))]


def symbol_exponents(symbol: PolyMatrix) -> List[int]:
    exps = set()
    for row in symbol:
        for poly in row:
            exps.update(poly.terms.keys())
    return sorted(exps)


def symbol_trace_det_2x2(symbol: PolyMatrix) -> Tuple[LaurentPoly, LaurentPoly]:
    return symbol[0][0] + symbol[1][1], symbol[0][0] * symbol[1][1] - symbol[0][1] * symbol[1][0]


class ShiftInvariantRule:
    """SI-QCA one-step local rule with finite kernel and Laurent symbol."""

    def __init__(self, d: int, symbol: PolyMatrix, kernel: Dict[int, Matrix], name: str, layer_description: Any):
        self.d = d
        self.symbol = symbol
        self.kernel = kernel
        self.name = name
        self.layer_description = layer_description
        self.radius = max((abs(e) for e, M in kernel.items() if any(not x.is_zero() for row in M for x in row)), default=0)

    def kernel_exponents(self) -> List[int]:
        return sorted(self.kernel.keys())


def build_symbol_from_layers(d: int, layer_specs: Sequence[Any]) -> Tuple[PolyMatrix, List[Dict[str, Any]]]:
    symbol = poly_mat_identity(d)
    description: List[Dict[str, Any]] = []
    for spec in layer_specs:
        kind = spec[0]
        if kind == "local":
            G: Matrix = spec[1]
            if len(G) != d or any(len(row) != d for row in G):
                raise ValueError("local gate dimension mismatch")
            L: PolyMatrix = [[LaurentPoly.constant(G[i][j]) for j in range(d)] for i in range(d)]
            description.append({"kind": "local"})
        elif kind == "conditional_shift":
            shifts = tuple(int(s) for s in spec[1])
            if len(shifts) != d:
                raise ValueError("conditional_shift needs d shifts")
            L = [[LaurentPoly.zero() for _ in range(d)] for _ in range(d)]
            for alpha, s in enumerate(shifts):
                L[alpha][alpha] = LaurentPoly.monomial(-s)
            description.append({"kind": "conditional_shift", "shifts": list(shifts)})
        elif kind == "uniform_shift":
            s = int(spec[1])
            L = [[LaurentPoly.zero() for _ in range(d)] for _ in range(d)]
            for alpha in range(d):
                L[alpha][alpha] = LaurentPoly.monomial(-s)
            description.append({"kind": "uniform_shift", "shift": s})
        else:
            raise ValueError(f"unknown layer kind {kind}")
        symbol = poly_mat_mul(L, symbol)
    return symbol, description


def rule_from_layers(d: int, layer_specs: Sequence[Any], name: str, require_unitary: bool = True) -> ShiftInvariantRule:
    symbol, description = build_symbol_from_layers(d, layer_specs)
    if require_unitary and not symbol_is_unitary(symbol):
        raise ValueError(f"symbol of rule {name} is not unitary")
    return ShiftInvariantRule(d, symbol, symbol_kernel(symbol, d), name, description)


def rule_from_kernel(d: int, kernel: Dict[int, Matrix], name: str, require_unitary: bool = True) -> ShiftInvariantRule:
    symbol: PolyMatrix = [[LaurentPoly.zero() for _ in range(d)] for _ in range(d)]
    for e, M in kernel.items():
        if len(M) != d or any(len(row) != d for row in M):
            raise ValueError("kernel matrix dimension mismatch")
        for beta in range(d):
            for alpha in range(d):
                symbol[beta][alpha] = symbol[beta][alpha] + LaurentPoly.monomial(e, M[beta][alpha])
    if require_unitary and not symbol_is_unitary(symbol):
        raise ValueError(f"symbol of rule {name} is not unitary")
    return ShiftInvariantRule(d, symbol, symbol_kernel(symbol, d), name, kernel)


def rational_coin_walk_rule(require_unitary: bool = True) -> ShiftInvariantRule:
    """1+1D rational coin+shift walk: coin C=[[3/5,4/5],[-4/5,3/5]],
    conditional shift right/left for states 0/1."""
    return rule_from_layers(
        2,
        [("local", gate_rotation_3_5()), ("conditional_shift", (1, -1))],
        "rational_coin_walk",
        require_unitary=require_unitary,
    )


def complex_coin_walk_rule(require_unitary: bool = True) -> ShiftInvariantRule:
    """Complex coin variant over Q(i): [[3/5,4i/5],[4i/5,3/5]] then shift."""
    return rule_from_layers(
        2,
        [("local", gate_complex_coin_3_5()), ("conditional_shift", (1, -1))],
        "complex_coin_walk",
        require_unitary=require_unitary,
    )


def ring_unitary_from_rule(rule: ShiftInvariantRule, N: int) -> Matrix:
    """Periodic ring unitary on C^N otimes C^d, index j*d+alpha."""
    d = rule.d
    dim = N * d
    U = mat_zero(dim, dim)
    for j0 in range(N):
        for alpha0 in range(d):
            in_idx = j0 * d + alpha0
            for m, A in rule.kernel.items():
                j_out = (j0 - m) % N
                for beta in range(d):
                    coeff = A[beta][alpha0]
                    if not coeff.is_zero():
                        out_idx = j_out * d + beta
                        U[out_idx][in_idx] = U[out_idx][in_idx] + coeff
    return U


def open_block_matrix_from_rule(rule: ShiftInvariantRule, N: int) -> Matrix:
    """Zero-padded open-block matrix (declared non-unitary in general)."""
    d = rule.d
    dim = N * d
    U = mat_zero(dim, dim)
    for j0 in range(N):
        for alpha0 in range(d):
            in_idx = j0 * d + alpha0
            for m, A in rule.kernel.items():
                j_out = j0 - m
                if not (0 <= j_out < N):
                    continue
                for beta in range(d):
                    coeff = A[beta][alpha0]
                    if not coeff.is_zero():
                        U[j_out * d + beta][in_idx] = U[j_out * d + beta][in_idx] + coeff
    return U


def plane_wave_state(N: int, d: int, z: QI, alpha: int) -> Vector:
    psi = [ZERO for _ in range(N * d)]
    for j in range(N):
        psi[j * d + alpha] = qi_pow(z, j)
    return psi


def check_ring_symbol_consistency(rule: ShiftInvariantRule, N: int, roots: Sequence[QI]) -> Dict[str, Any]:
    """Compare direct ring evolution of plane waves with U(k) at roots of unity."""
    U = ring_unitary_from_rule(rule, N)
    checks = 0
    failures: List[Dict[str, Any]] = []
    for z in roots:
        if qi_pow(z, N) != ONE:
            raise ValueError("root does not satisfy z^N=1")
        Mz = symbol_evaluate(rule.symbol, z)
        for alpha in range(rule.d):
            psi = plane_wave_state(N, rule.d, z, alpha)
            out = mat_vec(U, psi)
            for j in range(N):
                zj = qi_pow(z, j)
                for beta in range(rule.d):
                    predicted = zj * Mz[beta][alpha]
                    got = out[j * rule.d + beta]
                    checks += 1
                    if got != predicted:
                        failures.append({"z": z.to_json(), "alpha": alpha, "j": j, "beta": beta})
    return {"N": N, "checks": checks, "failures": failures}


def check_symbol_eigenpairs(rule: ShiftInvariantRule, z: QI, expected: Sequence[QI]) -> Dict[str, Any]:
    """Exact 2x2 eigenvalue certificate: char poly and 1-D eigenspaces."""
    if rule.d != 2:
        raise ValueError("2x2 symbol only")
    Mz = symbol_evaluate(rule.symbol, z)
    tr = Mz[0][0] + Mz[1][1]
    det = Mz[0][0] * Mz[1][1] - Mz[0][1] * Mz[1][0]
    checks = {
        "unitary_at_root": mat_is_unitary(Mz),
        "det_unit_modulus": det.norm2() == 1,
        "trace": tr.to_json(),
        "det": det.to_json(),
    }
    roots_ok = []
    for lam in expected:
        char_ok = (lam * lam - tr * lam + det) == ZERO
        Mminus = mat_sub(Mz, mat_scale(mat_eye(2), lam))
        rank = mat_rank_qi(Mminus)
        roots_ok.append({"lambda": lam.to_json(), "char_zero": char_ok, "eigenspace_rank": rank})
    checks["expected_roots"] = roots_ok
    checks["all_ok"] = bool(
        checks["unitary_at_root"]
        and checks["det_unit_modulus"]
        and all(r["char_zero"] and r["eigenspace_rank"] == 1 for r in roots_ok)
    )
    return checks


def si_vector_support(psi: Vector, N: int, d: int) -> List[int]:
    support = []
    for j in range(N):
        block = psi[j * d : (j + 1) * d]
        if any(not x.is_zero() for x in block):
            support.append(j)
    return support


def translation_operator_ring(N: int, d: int, s: int = 1) -> Matrix:
    """Right translation by s cells on SI ring space (index j*d+alpha)."""
    dim = N * d
    T = mat_zero(dim, dim)
    for j in range(N):
        for alpha in range(d):
            T[((j + s) % N) * d + alpha][j * d + alpha] = ONE
    return T


# ---------------------------------------------------------------------------
# GF(2) helpers and bridges to additive CA / matroids / stabilizers
# ---------------------------------------------------------------------------


def gf2_rank(rows: Sequence[Sequence[int]]) -> int:
    m = [[int(x) & 1 for x in row] for row in rows]
    if not m:
        return 0
    ncols = len(m[0])
    rank = 0
    for col in range(ncols):
        piv = -1
        for r in range(rank, len(m)):
            if m[r][col]:
                piv = r
                break
        if piv < 0:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for r in range(len(m)):
            if r != rank and m[r][col]:
                m[r] = [x ^ y for x, y in zip(m[r], m[rank])]
        rank += 1
        if rank == len(m):
            break
    return rank


def gf2_mat_mul(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    n = len(A)
    k = len(B)
    m = len(B[0])
    C = [[0] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            if A[i][t] & 1:
                for j in range(m):
                    C[i][j] ^= B[t][j] & 1
    return C


def gf2_mat_pow(A: Sequence[Sequence[int]], e: int) -> List[List[int]]:
    n = len(A)
    out = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    base = [[x & 1 for x in row] for row in A]
    while e:
        if e & 1:
            out = gf2_mat_mul(out, base)
        base = gf2_mat_mul(base, base)
        e >>= 1
    return out


def gf2_mat_eye(n: int) -> List[List[int]]:
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def gf2_mat_inv(A: Sequence[Sequence[int]]) -> List[List[int]]:
    n = len(A)
    aug = [[int(A[i][j]) & 1 for j in range(n)] + [1 if i == j else 0 for j in range(n)] for i in range(n)]
    rank = 0
    for col in range(n):
        piv = -1
        for r in range(rank, n):
            if aug[r][col]:
                piv = r
                break
        if piv < 0:
            raise ValueError("singular matrix over GF(2)")
        aug[rank], aug[piv] = aug[piv], aug[rank]
        for r in range(n):
            if r != rank and aug[r][col]:
                aug[r] = [x ^ y for x, y in zip(aug[r], aug[rank])]
        rank += 1
    return [row[n:] for row in aug]


def gf2_nullspace(rows: Sequence[Sequence[int]], ncols: int) -> List[List[int]]:
    """Basis of {w : rows * w^T = 0} over GF(2)."""
    m = [[int(x) & 1 for x in row] for row in rows]
    pivots: List[int] = []
    rank = 0
    for col in range(ncols):
        piv = -1
        for r in range(rank, len(m)):
            if m[r][col]:
                piv = r
                break
        if piv < 0:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for r in range(len(m)):
            if r != rank and m[r][col]:
                m[r] = [x ^ y for x, y in zip(m[r], m[rank])]
        pivots.append(col)
        rank += 1
        if rank == len(m):
            break
    free = [c for c in range(ncols) if c not in pivots]
    basis = []
    for f in free:
        v = [0] * ncols
        v[f] = 1
        for r, pc in enumerate(pivots):
            # row r has pivot pc and coefficients on free columns
            if m[r][f]:
                v[pc] = 1
        basis.append(v)
    return basis


def gf2_mat_transpose(A: Sequence[Sequence[int]]) -> List[List[int]]:
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def gf2_mat_vec(A: Sequence[Sequence[int]], x: Sequence[int]) -> List[int]:
    return [sum((A[i][j] & 1) * (x[j] & 1) for j in range(len(x))) & 1 for i in range(len(A))]


def gf2_matrix_from_additive(a: int, b: int, c: int, N: int) -> List[List[int]]:
    A = [[0] * N for _ in range(N)]
    for i in range(N):
        if a:
            A[i][(i - 1) % N] ^= 1
        if b:
            A[i][i] ^= 1
        if c:
            A[i][(i + 1) % N] ^= 1
    return A


def gf2_frobenius_matrix(a: int, b: int, c: int, N: int, e: int) -> List[List[int]]:
    """a*L^e + b*I + c*R^e over GF(2) on a ring of N sites."""
    M = [[0] * N for _ in range(N)]
    for i in range(N):
        if a:
            M[i][(i - e) % N] ^= 1
        if b:
            M[i][i] ^= 1
        if c:
            M[i][(i + e) % N] ^= 1
    return M


def gf2_linear_permutation_unitary(A: Sequence[Sequence[int]], N: int) -> Matrix:
    """Permutation unitary U|x> = |Ax> on N qubits (dimension 2^N)."""
    dim = 2 ** N
    U = mat_zero(dim, dim)
    for x in range(dim):
        bits = [(x >> i) & 1 for i in range(N)]
        ybits = gf2_mat_vec(A, bits)
        y = sum(ybits[i] << i for i in range(N))
        U[y][x] = ONE
    return U


def gf2_heisenberg_symplectic_map(A: Sequence[Sequence[int]], N: int) -> Tuple[List[List[int]], List[List[int]]]:
    """Return (A^{-1}, A^T) mapping (x,z) -> (A^{-1} x, A^T z)."""
    return gf2_mat_inv(A), gf2_mat_transpose(A)


def gf2_symplectic_product(x1: Sequence[int], z1: Sequence[int], x2: Sequence[int], z2: Sequence[int]) -> int:
    return (sum(a * b for a, b in zip(x1, z2)) + sum(a * b for a, b in zip(z1, x2))) & 1


def round9_observability_rank_exact(a: int, b: int, c: int, w: int, T: int) -> int:
    """Exact finite-horizon observability rank of the additive open block."""
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    A = [[0] * w for _ in range(w)]
    for i in range(w):
        if a and i > 0:
            A[i][i - 1] ^= 1
        if b:
            A[i][i] ^= 1
        if c and i + 1 < w:
            A[i][i + 1] ^= 1

    def row_mul(v: Sequence[int], M: Sequence[Sequence[int]]) -> List[int]:
        out = [0] * w
        for i, vi in enumerate(v):
            if vi:
                for j in range(w):
                    out[j] ^= M[i][j] & 1
        return out

    gens = []
    e0 = [0] * w
    e0[0] = 1
    gens.append(e0)
    if w > 1:
        el = [0] * w
        el[-1] = 1
        gens.append(el)
    rows = []
    cur = gens
    for t in range(T + 1):
        rows.extend(cur)
        if t < T:
            cur = [row_mul(v, A) for v in cur]
    return gf2_rank(rows)


def round9_formula_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    if a == 0 and c == 0:
        return min(w, 1 if w == 1 else 2)
    if a != c:
        return min(w, T + 2)
    return min(w, 2 * T + 2)


def graph_generator(A: Sequence[Sequence[int]], N: int) -> List[List[int]]:
    """Generator rows of graph code C_F={(x,y): y=A x} in coords (x_0..,y_0..)."""
    G = [[0] * (2 * N) for _ in range(N)]
    for i in range(N):
        G[i][i] = 1
        for j in range(N):
            if A[j][i] & 1:
                G[i][N + j] = 1
    return G


def gf2_submatrix_rank(generator: Sequence[Sequence[int]], cols: Sequence[int]) -> int:
    return gf2_rank([[row[c] for c in cols] for row in generator])


def matroid_connectivity(generator: Sequence[Sequence[int]], subset: Sequence[int], ncol: int) -> int:
    S = sorted(set(subset))
    comp = [c for c in range(ncol) if c not in set(S)]
    rS = gf2_submatrix_rank(generator, S)
    rC = gf2_submatrix_rank(generator, comp)
    rE = gf2_submatrix_rank(generator, list(range(ncol)))
    return rS + rC - rE


def flattening_matrix_graph(A: Sequence[Sequence[int]], N: int, subset: Sequence[int]) -> Matrix:
    """Exact 0/1 flattening matrix of the graph tensor support across a cut."""
    G = graph_generator(A, N)
    code_points: List[Tuple[int, ...]] = []
    for x in product((0, 1), repeat=N):
        bits = list(x)
        y = gf2_mat_vec(A, bits)
        code_points.append(tuple(bits + y))
    S = sorted(set(subset))
    comp = [c for c in range(2 * N) if c not in set(S)]
    row_keys = sorted({tuple(p[c] for c in S) for p in code_points})
    col_keys = sorted({tuple(p[c] for c in comp) for p in code_points})
    row_map = {k: i for i, k in enumerate(row_keys)}
    col_map = {k: i for i, k in enumerate(col_keys)}
    M = mat_zero(len(row_keys), len(col_keys))
    for p in code_points:
        rk = tuple(p[c] for c in S)
        ck = tuple(p[c] for c in comp)
        M[row_map[rk]][col_map[ck]] = ONE
    return M


def graph_state_stabilizer_generators(A: Sequence[Sequence[int]], N: int) -> List[Tuple[List[int], List[int]]]:
    """Symplectic vectors (x,z) of X^u Z^w stabilizers of sum_{c in C}|c>.

    u runs over a basis of C, w over a basis of C^perp; qubit ordering is the
    2N coordinate order (x_0..x_{N-1}, y_0..y_{N-1}).
    """
    G = graph_generator(A, N)
    ncol = 2 * N
    u_basis = G
    w_basis = gf2_nullspace(G, ncol)
    gens: List[Tuple[List[int], List[int]]] = []
    for u in u_basis:
        gens.append((list(u), [0] * ncol))
    for w in w_basis:
        gens.append(([0] * ncol, list(w)))
    return gens


def stabilizer_checks_for_graph_code(A: Sequence[Sequence[int]], N: int) -> Dict[str, Any]:
    gens = graph_state_stabilizer_generators(A, N)
    vectors = [x + z for x, z in gens]
    rank = gf2_rank(vectors)
    isotropic_ok = True
    for i in range(len(gens)):
        for j in range(i + 1, len(gens)):
            if gf2_symplectic_product(gens[i][0], gens[i][1], gens[j][0], gens[j][1]) != 0:
                isotropic_ok = False
    return {
        "generator_count": len(gens),
        "rank": rank,
        "expected_rank": 2 * N,
        "isotropic": isotropic_ok,
        "lagrangian": bool(isotropic_ok and rank == 2 * N and len(gens) == 2 * N),
    }


def operator_schmidt_rank(U: Matrix, n_sites: int, d: int, left_sites: Sequence[int]) -> int:
    """Exact operator Schmidt rank / MPO bond dimension across a site cut."""
    left = sorted(set(int(s) for s in left_sites))
    right = [s for s in range(n_sites) if s not in set(left)]
    dimA = d ** len(left)
    dimB = d ** len(right)
    # enumerate local configs for left and right
    left_cfgs = list(product(range(d), repeat=len(left)))
    right_cfgs = list(product(range(d), repeat=len(right)))

    def global_idx(lcfg: Sequence[int], rcfg: Sequence[int]) -> int:
        idx = 0
        for site, a in zip(left, lcfg):
            idx += a * (d ** site)
        for site, a in zip(right, rcfg):
            idx += a * (d ** site)
        return idx

    M = mat_zero(dimA * dimA, dimB * dimB)
    for lout in left_cfgs:
        for lin in left_cfgs:
            row = config_index(lout, d) * dimA + config_index(lin, d)
            for rout in right_cfgs:
                for rin in right_cfgs:
                    col = config_index(rout, d) * dimB + config_index(rin, d)
                    out_idx = global_idx(lout, rout)
                    in_idx = global_idx(lin, rin)
                    M[row][col] = U[out_idx][in_idx]
    return mat_rank_qi(M)


# ---------------------------------------------------------------------------
# Axiom / assumption census and Round-10 hypotheses
# ---------------------------------------------------------------------------

HYPOTHESES: Dict[str, Dict[str, str]] = {
    "HQ-ARITH-1": {
        "name": "exact arithmetic field",
        "statement": "All finite certificates are exact in a declared field Q, Q(i), Q(zeta_m), or formal Laurent series with rational coefficients; floating point/tolerance-swept numerics are supporting evidence only.",
    },
    "HQ-QCA-1": {
        "name": "local Hilbert space and tensor product",
        "statement": "Local Hilbert space C^d with declared d; TP-QCA Hilbert space is (C^d)^{otimes N} with standard inner product; SI-QCA Hilbert space is C^{N} otimes C^d (single-cell/single-particle sector).",
    },
    "HQ-QCA-2": {
        "name": "lattice and boundary condition",
        "statement": "Lattice is Z, ring Z_N, or open block {0..N-1}; periodic/open/zero-padded boundary is declared; finite-N computational statements are bounded.",
    },
    "HQ-QCA-3": {
        "name": "unitary finite-depth locality",
        "statement": "One-step evolution is unitary (U^dagger U = I), given by a finite-depth local circuit with declared layers/sites or a shift-invariant finite kernel with declared radius r.",
    },
    "HQ-QCA-4": {
        "name": "Bloch symbol and dispersion convention",
        "statement": "For SI-QCA, U(k)=sum_m A_m z^m with z=e^{ik}; eigenvalues are exp(-i omega(k) tau) with declared branch and band; the symbol is a Laurent polynomial matrix and periodic in k.",
    },
    "HQ-QCA-5": {
        "name": "continuum scaling parameters",
        "statement": "Lattice spacing a>0, time step tau>0, c=a/tau, momentum k, fixed macroscopic x=a*j, t=tau*n, scaling schedule a,tau->0 with announced uniform remainder bounds; no continuum claim follows from finite checks alone.",
    },
    "HQ-QM-1": {
        "name": "Born and measurement axioms (assumed by qm-hilbert-born)",
        "statement": "Outcome probabilities are Tr(rho P) for declared projectors/POVMs with post-measurement state update; these axioms are assumed, not derived in this lane.",
    },
    "HQ-QM-2": {
        "name": "subsystem factorization",
        "statement": "Independent subsystems compose by tensor product; local operations act on local factors and commute on spacelike-disjoint factors.",
    },
    "HQ-SR-1": {
        "name": "discrete frames and boosts",
        "statement": "A frame/boost transformation is a declared lattice map; exact covariance must be proved for that declared map; no exact continuous Lorentz symmetry is assumed at finite a.",
    },
    "HQ-BRIDGE-1": {
        "name": "classical CA to QCA embedding",
        "statement": "A deterministic classical CA embeds as a permutation unitary QCA exactly when its step is bijective (e.g. invertible additive linear map); non-bijective CA is a non-unitary channel or requires dilation, not a unitary QCA.",
    },
    "HQ-BRIDGE-2": {
        "name": "tensor network semantics",
        "statement": "Graph tensors are unnormalised sums over support; entropy normalization uses 2^{-N/2}; flattening rank equals minimal MPO bond dimension across the cut; modular ranks lower-bound rational rank.",
    },
    "HQ-MODEL-1": {
        "name": "model units and physical scope",
        "statement": "a, tau, c, k, mass and energy are declared model units; no physical constants, hardware runtime, or experimental prediction is claimed.",
    },
}


AXIOM_CENSUS: List[Dict[str, str]] = [
    {
        "id": "AX-HILBERT",
        "item": "complex Hilbert space and tensor product",
        "status": "assumed",
        "detail": "Finite-dimensional C^d factors, standard inner product, tensor product factorization; assumed by HQ-QCA-1/HQ-QM-2; not derived here.",
    },
    {
        "id": "AX-BORN",
        "item": "Born rule and measurement",
        "status": "assumed",
        "detail": "Probability Tr(rho P) and post-measurement update; HQ-QM-1; sibling lane qm-hilbert-born studies what is conditional/derived.",
    },
    {
        "id": "AX-UNITARY",
        "item": "unitary evolution",
        "status": "assumed",
        "detail": "U^dagger U = I for the declared one-step/circuit unitary; checked exactly on finite instances, assumed for theorems.",
    },
    {
        "id": "AX-LOCALITY",
        "item": "local finite-depth structure",
        "status": "assumed",
        "detail": "Gate layers act on declared finite site sets; finite-radius kernel; light-cone containment is derived for finite circuits.",
    },
    {
        "id": "AX-FIELD",
        "item": "exact arithmetic declaration",
        "status": "assumed",
        "detail": "Q(i) for finite checks; formal Laurent polynomials in z for SI-QCA symbol; HQ-ARITH-1.",
    },
    {
        "id": "AX-CONTINUUM",
        "item": "continuum limit smoothness and scaling",
        "status": "assumed_for_later_lanes",
        "detail": "a,tau->0 schedule, analyticity/Taylor differentiability and remainder control are required for continuum statements; HQ-QCA-5; no continuum theorem in this lane.",
    },
    {
        "id": "AX-FRAME",
        "item": "frame/boost covariance",
        "status": "assumed_for_later_lanes",
        "detail": "HQ-SR-1; translation covariance of shift-invariant rules is checked, but exact Lorentz/boost covariance is not assumed or claimed.",
    },
    {
        "id": "AX-BRIDGE",
        "item": "classical-to-quantum embedding restrictions",
        "status": "declared_scope",
        "detail": "Bijectivity is required for a permutation QCA embedding of a classical CA (HQ-BRIDGE-1); non-bijective CA are not represented as unitaries.",
    },
    {
        "id": "AX-OBSERVERS",
        "item": "observer access / boundary ports",
        "status": "assumed_for_later_lanes",
        "detail": "Separate past/future access, reduced boundary states, and no-signaling statements require explicit operational definitions in sibling lanes.",
    },
    {
        "id": "AX-UNITS",
        "item": "model units / no physical claim",
        "status": "assumed",
        "detail": "HQ-MODEL-1: all parameters are model units; no physical constants or experimental predictions.",
    },
]


DERIVED_HERE: List[Dict[str, str]] = [
    {
        "id": "D-UNITARITY",
        "item": "exact unitarity of declared finite gates/circuits/ring rules",
        "status": "derived_finite_check",
        "detail": "U^dagger U = I verified exactly over Q(i) on declared finite instances.",
    },
    {
        "id": "D-CONE",
        "item": "finite-depth light-cone support containment",
        "status": "derived_finite_circuit",
        "detail": "Heisenberg support propagation by intersecting gate supports is exact; containment in the declared radius ball checked on finite circuits.",
    },
    {
        "id": "D-SYMBOL",
        "item": "symbol as Laurent polynomial / ring plane-wave agreement",
        "status": "derived",
        "detail": "SI-QCA symbol U(k)=sum A_m z^m is a Laurent polynomial matrix; exact agreement with ring evolution on z^N=1 plane waves is checked.",
    },
    {
        "id": "D-PATHSUM",
        "item": "path-sum and direct circuit amplitude equality",
        "status": "derived_finite_check",
        "detail": "Literal spacetime path enumeration over x_0..x_T equals direct statevector evolution for declared small circuits.",
    },
    {
        "id": "D-REDUCED",
        "item": "reduced-state Hermiticity, normalization, Gram positivity witness",
        "status": "derived_finite_check",
        "detail": "Partial trace exact; rho_keep = V V^dagger and Tr rho_keep = 1 verified for normalized states.",
    },
    {
        "id": "D-BRIDGE",
        "item": "GF(2)/Frobenius/graph-tensor/stabilizer bridge instances",
        "status": "derived_finite_check",
        "detail": "Additive CA linear part, Frobenius A^{2^k}, permutation QCA Heisenberg symplectic map, graph-code flattening ranks, Lagrangian stabilizer generators and MPO bond dimensions checked exactly on small instances.",
    },
]


# ---------------------------------------------------------------------------
# Bridge dictionary (Round 1-9 primitives -> Round-10 QCA notions)
# ---------------------------------------------------------------------------

BRIDGE_DICTIONARY: List[Dict[str, Any]] = [
    {
        "id": "BR-01",
        "round": 9,
        "primitive": "boundary transducer / behavioral quotient of a finite spacetime region",
        "qca": "TP-QCA reduced boundary state (partial trace) and Heisenberg algebra of local boundary observables; behavioral equivalence corresponds to equality of all boundary observable expectation/probability functions, not to equality of state vectors",
        "qualification": "For a non-bijective classical CA the boundary map is a stochastic/deterministic classical channel, not a unitary QCA (HQ-BRIDGE-1); exact correspondence is checked for invertible additive CA and finite circuits.",
    },
    {
        "id": "BR-02",
        "round": 9,
        "primitive": "monoid composition / temporal cascade / coarse-graining / frame shift",
        "qca": "circuit composition -> unitary product; time blocking -> U^T; spatial blocking -> blocking isometry/MPO regroup; frame shift -> lattice translation T (and conjugated moving-frame step T^{-v} U)",
        "qualification": "Translation covariance holds for shift-invariant SI-QCA; generic TP-QCA only if each layer commutes with T. Clock/wiring costs are not quantum energies.",
    },
    {
        "id": "BR-03",
        "round": 9,
        "primitive": "structural causal cone and exact GF(2) observable cone",
        "qca": "Heisenberg support of local operators under finite-depth unitary; exact finite propagation support contained in the radius ball r*t; spacelike-disjoint local observables commute",
        "qualification": "Operator support uses a declared local operator basis (Pauli for d=2); support is the exact union of non-identity local factors.",
    },
    {
        "id": "BR-04",
        "round": 8,
        "primitive": "additive GF(2) CA linear part (a,b,c) and Frobenius A^{2^k}=aL^{2^k}+bI+cR^{2^k}",
        "qca": "GF(2)-linear permutation QCA U_A|x>=|Ax> when A is invertible; Heisenberg action on Z/X strings is the symplectic map (x,z)->(A^{-1}x, A^T z); n-step QCA A^n matches A^{2^k} in the Frobenius regime",
        "qualification": "If A is not invertible the classical step is not a permutation unitary; only the GF(2) matrix/Frobenius identity, not unitary QCA realization, is claimed.",
    },
    {
        "id": "BR-05",
        "round": 1,
        "primitive": "complex-amplitude graph tensor T_F = sum_x |x,y=F(x)> over GF(2) linear F",
        "qca": "Stabilizer graph state of the graph code C_F={(x,Ax)}; flattening rank across a coordinate cut equals 2^{matroid connectivity lambda(S)} and equals the minimal MPO bond dimension across that cut",
        "qualification": "Exact for linear GF(2) maps; modular GF(2) ranks lower-bound rational ranks; non-linear tensors require separate analysis.",
    },
    {
        "id": "BR-06",
        "round": 2,
        "primitive": "stabilizer normal forms (g, EPR, GHZ counts) and MPO bond dimension",
        "qca": "Pauli/Clifford Heisenberg dynamics and stabilizer generators of graph/subspace states; exact operator Schmidt rank = MPO bond dimension across a site cut; entropy normalization 2^{-N/2} only when computing entropies",
        "qualification": "Exact checks are finite d=2 instances; Clifford QCA symplectic dynamics belongs to qm-stabilizer-clifford.",
    },
    {
        "id": "BR-07",
        "round": 9,
        "primitive": "moving objects (Rule 184/54/110 gliders) and moving-region transducers",
        "qca": "Translation-covariant localized SI-QCA mode/wavepacket; group velocity from symbol derivative; Rule 170 shift pattern maps to the one-excitation sector of a shift permutation QCA",
        "qualification": "Classical pattern velocity d/p and quantum group velocity are different definitions; equality is not assumed and is studied in relativistic-objects.",
    },
    {
        "id": "BR-08",
        "round": 9,
        "primitive": "finite-horizon observability rank r(w,T) of an additive open block",
        "qca": "Rank of GF(2) span of Heisenberg-evolved edge Z observables under the linear QCA (or of rows of A^t for the classical linear map); matches the Round-9 formula for declared affine linear parts",
        "qualification": "Quantum observable rank and classical observability rank coincide here because of the linear GF(2) structure; not a general quantum statement.",
    },
    {
        "id": "BR-09",
        "round": 9,
        "primitive": "separated cost tuple (state bits, table/program/interface/clock/encoder)",
        "qca": "Separate QCA resources: local dimension d, bond/MPO bond dimension, circuit depth/layers, light-cone radius, gate count, symbol polynomial degree, interface/port bits; no scalar 'complexity' is formed",
        "qualification": "Round-9 classical bits and QCA quantum resources are different cost categories and are kept separate.",
    },
]


# ---------------------------------------------------------------------------
# Bridge executable checks
# ---------------------------------------------------------------------------


def bridge_checks() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    failures: List[Any] = []

    def record(name: str, ok: bool, detail: Any) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            failures.append({"name": name, "detail": detail})

    # BR-04: additive GF(2) Frobenius and invertible permutation QCA
    frob_count = 0
    frob_fail = []
    for a, b, c in product((0, 1), repeat=3):
        for N in (3, 4, 5, 6):
            A = gf2_matrix_from_additive(a, b, c, N)
            for k in range(0, 5):
                e = 1 << k
                lhs = gf2_mat_pow(A, e)
                rhs = gf2_frobenius_matrix(a, b, c, N, e)
                frob_count += 1
                if lhs != rhs:
                    frob_fail.append({"a": a, "b": b, "c": c, "N": N, "k": k})
    record("frobenius_additive_ring", not frob_fail, {"checks": frob_count, "failures": len(frob_fail)})

    # invertible linear rules on small rings (Rule 170 shift; Rule 150 on N=4)
    lin_cases = [
        ("rule170_N3", 0, 0, 1, 3),
        ("rule150_N4", 1, 1, 1, 4),
    ]
    symplectic_results = []
    for name, a, b, c, N in lin_cases:
        A = gf2_matrix_from_additive(a, b, c, N)
        inv = gf2_mat_inv(A)  # raises if not invertible
        U = gf2_linear_permutation_unitary(A, N)
        unit_ok = mat_is_unitary(U)
        z_ok = True
        x_ok = True
        if N <= 3:
            # Compare exact Pauli images against symplectic map (x,z)->(A^{-1}x, A^T z).
            for i in range(N):
                dec_z = pauli_decompose(mat_mul(mat_mul(mat_adjoint(U), local_pauli(N, i, "Z")), U), N)
                row = [A[i][j] for j in range(N)]
                exp_z = xz_to_pauli_string([0] * N, row)
                if set(dec_z.keys()) != {exp_z} or dec_z[exp_z] != ONE:
                    z_ok = False
                dec_x = pauli_decompose(mat_mul(mat_mul(mat_adjoint(U), local_pauli(N, i, "X")), U), N)
                col = [inv[j][i] for j in range(N)]
                exp_x = xz_to_pauli_string(col, [0] * N)
                if set(dec_x.keys()) != {exp_x} or dec_x[exp_x] != ONE:
                    x_ok = False
        # k-step unitary equals permutation of A^{2^k} for k=0..3
        pow_ok = True
        for k in range(0, 4):
            e = 1 << k
            Ap = gf2_mat_pow(A, e)
            Up = gf2_linear_permutation_unitary(Ap, N)
            for x in range(2 ** N):
                bits = [(x >> i) & 1 for i in range(N)]
                y = gf2_mat_vec(Ap, bits)
                yi = sum(y[i] << i for i in range(N))
                colvec = [Up[row][x] for row in range(2 ** N)]
                if not (Up[yi][x] == ONE and sum(1 for val in colvec if not val.is_zero()) == 1):
                    pow_ok = False
        symplectic_results.append({
            "name": name, "N": N, "unitary": unit_ok, "Z_images_ok": z_ok,
            "X_images_ok": x_ok, "power_map_ok": pow_ok,
            "pauli_checked": N <= 3,
        })
    record(
        "linear_permutation_qca_heisenberg",
        all(r["unitary"] and r["Z_images_ok"] and r["X_images_ok"] and r["power_map_ok"] for r in symplectic_results),
        symplectic_results,
    )

    # BR-08: Round-9 observability rank formula matches exact block rank
    obs_count = 0
    obs_fail = []
    for a, b, c in product((0, 1), repeat=3):
        for w in range(1, 9):
            for T in range(0, 6):
                got = round9_observability_rank_exact(a, b, c, w, T)
                exp = round9_formula_rank(a, b, c, w, T)
                obs_count += 1
                if got != exp:
                    obs_fail.append({"a": a, "b": b, "c": c, "w": w, "T": T, "got": got, "exp": exp})
    record("round9_observability_rank_formula", not obs_fail, {"checks": obs_count, "failures": len(obs_fail)})

    # BR-05: graph tensor flattening rank equals 2^{matroid connectivity}
    graph_results = []
    graph_fail = []
    rules_graph = {
        "rule90": (1, 0, 1),
        "rule102": (0, 1, 1),
        "rule150": (1, 1, 1),
        "rule170": (0, 0, 1),
    }
    N = 3
    party_cuts = {
        "A": [0, N + 0],
        "B": [1, N + 1],
        "C": [2, N + 2],
    }
    for rname, (a, b, c) in rules_graph.items():
        A = gf2_matrix_from_additive(a, b, c, N)
        G = graph_generator(A, N)
        for pname, sub in party_cuts.items():
            lam = matroid_connectivity(G, sub, 2 * N)
            F = flattening_matrix_graph(A, N, sub)
            rk = mat_rank_qi(F)
            ok = rk == 2 ** lam
            graph_results.append({"rule": rname, "cut": pname, "lambda": lam, "flattening_rank": rk, "expected": 2 ** lam, "ok": ok})
            if not ok:
                graph_fail.append(graph_results[-1])
    record("graph_tensor_flattening_matroid", not graph_fail, {"checks": len(graph_results), "failures": len(graph_fail), "sample": graph_results[:4]})

    # BR-06: stabilizer generators Lagrangian and operator Schmidt rank / MPO bond dimension
    stab_results = []
    stab_fail = []
    for rname, (a, b, c) in rules_graph.items():
        A = gf2_matrix_from_additive(a, b, c, N)
        st = stabilizer_checks_for_graph_code(A, N)
        stab_results.append({"rule": rname, **st})
        if not st["lagrangian"]:
            stab_fail.append(rname)
    record("graph_state_stabilizer_lagrangian", not stab_fail, {"checks": len(stab_results), "failures": len(stab_fail), "sample": stab_results[:2]})

    # MPO bond dimension / operator Schmidt rank of CNOT and SWAP circuits
    c = LocalCircuit(2, 2, "open")
    c.add_layer([((0, 1), gate_cnot(0))])
    Uc = circuit_unitary(c)
    r_cnot = operator_schmidt_rank(Uc, 2, 2, [0])
    c2 = LocalCircuit(2, 2, "open")
    c2.add_layer([((0, 1), gate_swap())])
    Uswap = circuit_unitary(c2)
    r_swap = operator_schmidt_rank(Uswap, 2, 2, [0])
    record("mpo_operator_schmidt_rank", r_cnot == 2 and r_swap == 4, {"cnot": r_cnot, "swap": r_swap})

    # BR-03: light-cone support containment and spacelike commutation (open block N=4)
    ccone = LocalCircuit(4, 2, "open")
    ccone.add_layer([((0, 1), gate_cnot(0))])
    ccone.add_layer([((1, 2), gate_cnot(0))])
    tr1 = heisenberg_support_trace(ccone, [0], 1)
    tr2 = heisenberg_support_trace(ccone, [0], 2)
    cone_ok = all(
        set(sup).issubset(set(ball_sites(4, "open", 0, ccone.light_cone_radius * t)))
        for t, sup in enumerate(tr1)
    ) and all(
        set(sup).issubset(set(ball_sites(4, "open", 0, ccone.light_cone_radius * t)))
        for t, sup in enumerate(tr2)
    )
    Ucone = circuit_unitary(ccone)
    # one step: O0 = U^dagger X0 U, distance 3 commutes
    O0 = mat_mul(mat_mul(mat_adjoint(Ucone), local_pauli(4, 0, "X")), Ucone)
    Z3 = local_pauli(4, 3, "Z")
    comm_ok = matrix_commutator_zero(O0, Z3)
    record("light_cone_support_and_spacelike_commutation", cone_ok and comm_ok, {"trace1": tr1, "trace2": tr2, "commutes_with_site3": comm_ok})

    # BR-02/BR-07: translation covariance of SI rule and ring symmetry
    rule = rational_coin_walk_rule()
    U4 = ring_unitary_from_rule(rule, 4)
    T4 = translation_operator_ring(4, 2, 1)
    trans_ok = mat_is_unitary(T4) and mat_equal(mat_mul(T4, U4), mat_mul(U4, T4))
    record("translation_covariance_si_rule", trans_ok, {"N": 4, "commutes": True})

    return {"checks": checks, "failures": failures, "total_checks": len(checks)}


# ---------------------------------------------------------------------------
# Core run_all
# ---------------------------------------------------------------------------


def _json_check_counts(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"checks": len(rows), "failures": [r for r in rows if not r.get("ok", True)]}


def run_all() -> Dict[str, Any]:
    results: Dict[str, Any] = {
        "model": {
            "name": "Round-10 canonical QCA model (qca-model lane)",
            "arithmetic_field": "Gaussian rationals Q(i) for finite checks; Laurent polynomials in z=e^{ik} over Q(i) for SI-QCA symbols",
            "sectors": {
                "TP-QCA": {
                    "hilbert_space": "(C^d)^{otimes N}",
                    "lattice": "ring Z_N or open block {0..N-1}",
                    "basis_index": "sum_j a_j d^j (site 0 least significant)",
                    "dynamics": "finite-depth local circuit with declared layers",
                    "checks": ["exact unitarity", "Heisenberg Pauli action", "path-sum amplitude", "reduced density matrix", "light-cone support"],
                },
                "SI-QCA": {
                    "hilbert_space": "C^N otimes C^d (single-cell/single-particle sector)",
                    "lattice": "ring Z_N, open zero-padded block, or infinite line (symbolic kernel)",
                    "basis_index": "j*d + alpha (site-major)",
                    "dynamics": "shift-invariant finite kernel (U psi)_{j,beta} = sum_{m,alpha} A_m[beta,alpha] psi_{j+m,alpha}",
                    "symbol": "U(k) = sum_m A_m z^m, z = exp(i k)",
                    "checks": ["Laurent-polynomial unitarity", "ring plane-wave vs symbol equality", "exact eigenvalues at fourth roots", "finite-radius support"],
                },
            },
            "conventions": {
                "classical_ca": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
                "etiquette": "TP-QCA Hilbert space and SI-QCA Bloch symbol are declared separately; no general d x d symbol is claimed for TP-QCA",
                "phase": "on |z|=1, z^{-1} = conj(z); symbol adjoint replaces z->z^{-1} and conjugates coefficients",
            },
        },
        "axiom_census": {"assumed": AXIOM_CENSUS, "derived_here": DERIVED_HERE, "hypotheses": HYPOTHESES},
        "bridge_dictionary": BRIDGE_DICTIONARY,
    }

    # --- exact unitarity checks ---
    unitary_rows: List[Dict[str, Any]] = []
    gate_set = {
        "I2": gate_identity(2),
        "X": gate_x(),
        "Y": gate_y(),
        "Z": gate_z(),
        "S": gate_s(),
        "rot_3_5": gate_rotation_3_5(),
        "complex_coin_3_5": gate_complex_coin_3_5(),
        "CNOT": gate_cnot(0),
        "SWAP": gate_swap(),
        "CZ": gate_cz(),
        "CPhase_i": gate_cphase_i(),
        "coin_d4": gate_coin_d4(),
    }
    for name, G in gate_set.items():
        ok = mat_is_unitary(G)
        unitary_rows.append({"name": name, "ok": ok, "det_norm2": _det_norm2(G)})
    # finite local circuits: N=3 d=2 ring and N=2 d=2 open
    circ = LocalCircuit(3, 2, "ring")
    circ.add_layer([((0,), gate_rotation_3_5()), ((1,), gate_complex_coin_3_5()), ((2,), gate_z())])
    circ.add_layer([((0, 1), gate_cnot(0))])
    circ.add_layer([((1, 2), gate_cz()), ((0,), gate_rotation_3_5())])
    Ucirc = circuit_unitary(circ)
    unitary_rows.append({"name": "local_circuit_N3_ring", "ok": mat_is_unitary(Ucirc), "depth": circ.depth, "radius": circ.light_cone_radius})
    c_open = LocalCircuit(2, 2, "open")
    c_open.add_layer([((0, 1), gate_swap())])
    unitary_rows.append({"name": "local_circuit_N2_open", "ok": mat_is_unitary(circuit_unitary(c_open))})
    cert_unitary = {"checks": len(unitary_rows), "failures": [r for r in unitary_rows if not r["ok"]], "rows": unitary_rows}

    # --- SI-QCA symbol and ring checks ---
    rational_rule = rational_coin_walk_rule()
    complex_rule = complex_coin_walk_rule()
    qca_symbol_rows: List[Dict[str, Any]] = []
    roots4 = [ONE, QI(-1), IMAG, -IMAG]
    for rule in (rational_rule, complex_rule):
        sym_unit = symbol_is_unitary(rule.symbol)
        ring4 = ring_unitary_from_rule(rule, 4)
        ring_unit = mat_is_unitary(ring4)
        cons = check_ring_symbol_consistency(rule, 4, roots4)
        kernel_radius_ok = all(abs(e) <= rule.radius for e in rule.kernel_exponents())
        qca_symbol_rows.append({
            "name": rule.name,
            "symbol_is_unitary": sym_unit,
            "ring_N4_is_unitary": ring_unit,
            "ring_symbol_consistency_checks": cons["checks"],
            "ring_symbol_consistency_failures": len(cons["failures"]),
            "radius": rule.radius,
            "kernel_exponents": rule.kernel_exponents(),
            "kernel_radius_ok": kernel_radius_ok,
        })
    # exact eigenvalues for rational walk at fourth roots (over Q(i))
    eig_cases = {
        "z=1": (ONE, [QI(Fraction(3, 5), Fraction(4, 5)), QI(Fraction(3, 5), Fraction(-4, 5))]),
        "z=-1": (QI(-1), [QI(Fraction(-3, 5), Fraction(4, 5)), QI(Fraction(-3, 5), Fraction(-4, 5))]),
        "z=i": (IMAG, [IMAG, -IMAG]),
        "z=-i": (-IMAG, [IMAG, -IMAG]),
    }
    eig_rows = []
    for label, (z, expected) in eig_cases.items():
        cert = check_symbol_eigenpairs(rational_rule, z, expected)
        eig_rows.append({"z": label, **cert})
    # open-block zero-padded non-unitarity witness (declared boundary warning)
    open_mat = open_block_matrix_from_rule(rational_rule, 3)
    open_unit = mat_is_unitary(open_mat)
    cert_symbol = {
        "checks": len(qca_symbol_rows) + len(eig_rows) + 1,
        "rules": qca_symbol_rows,
        "eigenpairs_rational_walk": eig_rows,
        "eigenpair_failures": [r for r in eig_rows if not r["all_ok"]],
        "open_block_zero_padded_N3_is_unitary": open_unit,
        "open_block_note": "zero-padded truncation of a shift rule is not unitary in general; use a local circuit for unitary open-block dynamics",
        "failures": [r for r in qca_symbol_rows if not (r["symbol_is_unitary"] and r["ring_N4_is_unitary"] and r["ring_symbol_consistency_failures"] == 0 and r["kernel_radius_ok"])]
        + [r for r in eig_rows if not r["all_ok"]],
    }

    # --- path-sum vs direct amplitude ---
    # small N=2 circuit
    c_ps2 = LocalCircuit(2, 2, "open")
    c_ps2.add_layer([((0,), gate_rotation_3_5()), ((1,), gate_z())])
    c_ps2.add_layer([((0, 1), gate_cnot(0))])
    # N=3 ring circuit
    c_ps3 = LocalCircuit(3, 2, "ring")
    c_ps3.add_layer([((0,), gate_rotation_3_5()), ((1,), gate_complex_coin_3_5()), ((2,), gate_z())])
    c_ps3.add_layer([((0, 1), gate_cnot(0))])
    init_vecs = [[QI(1), ZERO], [QI(Fraction(3, 5)), QI(Fraction(4, 5))], [QI(Fraction(1, 2)), QI(Fraction(1, 2))]]
    final_vecs = [[QI(Fraction(1, 2)), QI(Fraction(-1, 2))], [QI(1), ZERO], [QI(Fraction(3, 5)), QI(Fraction(-4, 5))]]
    ps_rows = []
    for name, c, iv, fv in (
        ("N2_open", c_ps2, init_vecs[:2], final_vecs[:2]),
        ("N3_ring", c_ps3, init_vecs, final_vecs),
    ):
        direct = direct_circuit_amplitude(c, iv, fv)
        dp = path_sum_amplitude(c, iv, fv)
        literal, npaths = explicit_path_sum_amplitude(c, iv, fv)
        ok = direct == dp == literal
        ps_rows.append({"name": name, "direct": direct.to_json(), "dp": dp.to_json(), "literal": literal.to_json(), "paths": npaths, "ok": ok})
    cert_pathsum = {"checks": len(ps_rows), "failures": [r for r in ps_rows if not r["ok"]], "rows": ps_rows}

    # --- reduced states / partial trace / positivity ---
    red_rows = []
    # N=3 ring circuit state starting from |000> -> exact normalized pure state
    c_red = LocalCircuit(3, 2, "ring")
    c_red.add_layer([((0,), gate_rotation_3_5()), ((1,), gate_rotation_3_5())])
    c_red.add_layer([((0, 1), gate_cnot(0))])
    c_red.add_layer([((1, 2), gate_cnot(0))])
    psi0 = product_state(basis_product_vectors(3, 2, (0, 0, 0)), 2)
    psi = apply_circuit_to_statevector(c_red, psi0)
    norm2 = vec_norm2(psi)
    rho = density_matrix(psi)
    for keep in ([0], [0, 1]):
        rhoA = partial_trace(rho, 3, 2, keep)
        V = reduced_gram_factor(psi, 3, 2, keep)
        rhoV = mat_mul(V, mat_adjoint(V))
        hermitian = is_hermitian(rhoA)
        trace = mat_trace(rhoA)
        gram_ok = mat_equal(rhoA, rhoV)
        rank = mat_rank_qi(V)
        purity = mat_trace(mat_mul(rhoA, rhoA))
        red_rows.append({
            "keep_sites": keep,
            "hermitian": hermitian,
            "trace": trace.to_json(),
            "gram_positive_witness": gram_ok,
            "schmidt_rank": rank,
            "purity": purity.to_json(),
            "ok": bool(hermitian and trace == ONE and gram_ok),
        })
    # local unitary on complement leaves reduced state invariant (model-level no-signaling sanity)
    c_loc = LocalCircuit(3, 2, "ring")
    c_loc.add_layer([((1,), gate_rotation_3_5()), ((2,), gate_complex_coin_3_5())])
    psi_loc = apply_circuit_to_statevector(c_loc, psi)
    rhoA2 = partial_trace(density_matrix(psi_loc), 3, 2, [0])
    rhoA1 = partial_trace(rho, 3, 2, [0])
    loc_inv = mat_equal(rhoA1, rhoA2)
    red_rows.append({"keep_sites": [0], "local_unitary_on_complement_invariant": loc_inv, "ok": loc_inv})
    cert_reduced = {"checks": len(red_rows), "failures": [r for r in red_rows if not r["ok"]], "normalized_norm2": norm2.to_json(), "rows": red_rows}

    # --- Heisenberg and light-cone sanity ---
    lc_rows = []
    # N=4 open circuit light cone trace + commutation
    c_lc = LocalCircuit(4, 2, "open")
    c_lc.add_layer([((0, 1), gate_cnot(0))])
    c_lc.add_layer([((1, 2), gate_cnot(0))])
    traces = heisenberg_support_trace(c_lc, [0], 2)
    radius = c_lc.light_cone_radius
    cone_ok = all(
        set(sup).issubset(set(ball_sites(4, "open", 0, radius * t))) for t, sup in enumerate(traces)
    )
    U_lc = circuit_unitary(c_lc)
    U_lc2 = mat_mul(U_lc, U_lc)
    O0 = mat_mul(mat_mul(mat_adjoint(U_lc2), local_pauli(4, 0, "X")), U_lc2)
    decomp = pauli_decompose(O0, 4)
    support = sorted({j for s in decomp for j, ch in enumerate(s) if ch != "I"})
    comm = matrix_commutator_zero(O0, local_pauli(4, 3, "Z"))
    lc_rows.append({
        "name": "N4_open_X0_t2",
        "radius": radius,
        "support_trace": [list(t) for t in traces],
        "pauli_support": support,
        "within_ball": cone_ok,
        "commutes_with_site3": comm,
        "ok": bool(cone_ok and comm and set(support).issubset(set(traces[-1]))),
    })
    # SI ring light cone for rational coin walk N=7 starting at site 0 coin 0
    rule = rational_coin_walk_rule()
    N7 = 7
    U7 = ring_unitary_from_rule(rule, N7)
    vec = [ZERO for _ in range(N7 * 2)]
    vec[0] = ONE
    cone_ok_si = True
    si_support_trace = []
    for t in range(0, 3):
        sup = si_vector_support(vec, N7, 2)
        si_support_trace.append(sup)
        if not set(sup).issubset(set(ball_sites(N7, "ring", 0, rule.radius * t))):
            cone_ok_si = False
        vec = mat_vec(U7, vec)
    lc_rows.append({"name": "SI_ring_N7_coin_walk", "radius": rule.radius, "support_trace": si_support_trace, "ok": cone_ok_si})
    cert_lightcone = {"checks": len(lc_rows), "failures": [r for r in lc_rows if not r["ok"]], "rows": lc_rows}

    # --- Pauli Heisenberg basis action (small N=2 full superoperator) ---
    c_heis = LocalCircuit(2, 2, "open")
    c_heis.add_layer([((0,), gate_rotation_3_5()), ((1,), gate_z())])
    c_heis.add_layer([((0, 1), gate_cnot(0))])
    U_heis = circuit_unitary(c_heis)
    basis_action = []
    for s in all_pauli_strings(2):
        P = pauli_string_matrix(s)
        conj = mat_mul(mat_mul(mat_adjoint(U_heis), P), U_heis)
        dec = pauli_decompose(conj, 2)
        basis_action.append({"in": s, "out_terms": {k: v.to_json() for k, v in sorted(dec.items())}})
    heis_ok = all(len(row["out_terms"]) >= 1 for row in basis_action)
    cert_heisenberg = {"checks": len(basis_action), "failures": [] if heis_ok else ["empty"], "sample": basis_action[:4], "basis_size": len(basis_action)}

    bridge_res = bridge_checks()

    results["exact_checks"] = {
        "unitarity": cert_unitary,
        "symbol": cert_symbol,
        "path_sum": cert_pathsum,
        "reduced_state": cert_reduced,
        "light_cone": cert_lightcone,
        "heisenberg": cert_heisenberg,
    }
    results["bridge"] = {"dictionary": BRIDGE_DICTIONARY, "execution": bridge_res}
    results["totals"] = {
        "bridge_dictionary_entries": len(BRIDGE_DICTIONARY),
        "axiom_census_entries": len(AXIOM_CENSUS),
        "derived_entries": len(DERIVED_HERE),
        "hypotheses": len(HYPOTHESES),
        "unitarity_checks": len(unitary_rows),
        "symbol_checks": cert_symbol["checks"],
        "path_sum_checks": len(ps_rows),
        "reduced_checks": len(red_rows),
        "light_cone_checks": len(lc_rows),
        "heisenberg_checks": len(basis_action),
        "bridge_checks": bridge_res["total_checks"],
    }
    return results


def _det_norm2(G: Matrix) -> str:
    """|det G|^2 for small square matrices (exact Fraction)."""
    n = len(G)
    if n == 1:
        return str(G[0][0].norm2())
    # recursive Laplace expansion using QI
    def det(M: Matrix) -> QI:
        k = len(M)
        if k == 1:
            return M[0][0]
        if k == 2:
            return M[0][0] * M[1][1] - M[0][1] * M[1][0]
        acc = ZERO
        for j in range(k):
            cof = [[M[r][c] for c in range(k) if c != j] for r in range(1, k)]
            term = M[0][j] * det(cof)
            acc = acc + term if j % 2 == 0 else acc - term
        return acc
    return str(det(G).norm2())
