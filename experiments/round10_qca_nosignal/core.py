"""Exact light-cone, causal-order and no-signaling core for local unitary QCA.

Conventions (declared model):
- Local Hilbert space H_site = C^d with d = 2 (qubit) for every exact matrix
  routine in this module.  Arithmetic is exact Gaussian rational Q(i); no
  floating point is used anywhere.
- Lattices: open block {0,...,N-1}, ring Z_N (periodic) and infinite line Z
  (structural/support routines only; exact matrices require a finite block or
  ring).
- Basis ordering: integer index = sum_i s_i * 2^i, so site 0 is the least
  significant bit.  Inside a gate with sites tuple (s_0,...,s_{k-1}) the local
  index is sum_j a_j * 2^j, i.e. position 0 in the tuple is the local LSB.
- Circuit: ordered layers of pairwise-disjoint local unitary gates.  Layer 0 is
  applied first, so the one-period unitary is U = V_{D-1} ... V_0.
- Gate radius: diameter of the gate support in the declared lattice metric.
  Circuit radius r = max gate radius (0 for single-site gates); depth D = number
  of layers.  A nearest-neighbour two-site gate has radius 1.
- Forward operator propagation phi_t(O) = U O U^dag (initial perturbation or
  carried-forward operator) and pullback (Heisenberg observable)
  alpha_t(O) = U^dag O U.  Both directions are implemented and tested.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Exact Gaussian rational arithmetic Q(i)
# ---------------------------------------------------------------------------


def _to_fraction(x) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    raise TypeError(f"cannot convert {x!r} to Fraction")


@dataclass(frozen=True)
class GQ:
    """Exact Gaussian rational a + b*i with a, b in Q."""

    re: Fraction = Fraction(0)
    im: Fraction = Fraction(0)

    def __post_init__(self) -> None:
        object.__setattr__(self, "re", _to_fraction(self.re))
        object.__setattr__(self, "im", _to_fraction(self.im))

    # -- constructors / predicates -----------------------------------------
    def is_zero(self) -> bool:
        return self.re == 0 and self.im == 0

    def conj(self) -> "GQ":
        return GQ(self.re, -self.im)

    def abs2(self) -> Fraction:
        return self.re * self.re + self.im * self.im

    def format(self) -> str:
        if self.im == 0:
            return str(self.re)
        sign = "+" if self.im > 0 else "-"
        im = abs(self.im)
        if self.re == 0:
            return f"{'' if self.im > 0 else '-'}{im}i"
        return f"{self.re}{sign}{im}i"

    # -- arithmetic ---------------------------------------------------------
    def __add__(self, other) -> "GQ":
        o = _as_gq(other)
        return GQ(self.re + o.re, self.im + o.im)

    __radd__ = __add__

    def __sub__(self, other) -> "GQ":
        o = _as_gq(other)
        return GQ(self.re - o.re, self.im - o.im)

    def __rsub__(self, other) -> "GQ":
        o = _as_gq(other)
        return GQ(o.re - self.re, o.im - self.im)

    def __neg__(self) -> "GQ":
        return GQ(-self.re, -self.im)

    def __mul__(self, other) -> "GQ":
        o = _as_gq(other)
        return GQ(
            self.re * o.re - self.im * o.im,
            self.re * o.im + self.im * o.re,
        )

    __rmul__ = __mul__

    def __truediv__(self, other) -> "GQ":
        o = _as_gq(other)
        den = o.abs2()
        if den == 0:
            raise ZeroDivisionError("division by zero in Q(i)")
        num = self * o.conj()
        return GQ(num.re / den, num.im / den)

    def __rtruediv__(self, other) -> "GQ":
        return _as_gq(other) / self

    def __pow__(self, n: int) -> "GQ":
        if not isinstance(n, int) or n < 0:
            raise ValueError("GQ exponent must be a nonnegative integer")
        out = GQ(1)
        base = self
        e = n
        while e:
            if e & 1:
                out = out * base
            base = base * base
            e >>= 1
        return out

    def __eq__(self, other) -> bool:
        if isinstance(other, GQ):
            return self.re == other.re and self.im == other.im
        if isinstance(other, (int, Fraction)):
            return self.im == 0 and self.re == _to_fraction(other)
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self.re, self.im))


def _as_gq(x) -> GQ:
    if isinstance(x, GQ):
        return x
    if isinstance(x, (int, Fraction)):
        return GQ(x, 0)
    raise TypeError(f"cannot convert {x!r} to GQ")


GQ_ZERO = GQ(0)
GQ_ONE = GQ(1)
GQ_I = GQ(0, 1)


# ---------------------------------------------------------------------------
# Exact matrices over Q(i)
# ---------------------------------------------------------------------------

Matrix = List[List[GQ]]


def mat_shape(A: Sequence[Sequence[GQ]]) -> Tuple[int, int]:
    if not A:
        return (0, 0)
    return (len(A), len(A[0]))


def mat_identity(n: int) -> Matrix:
    return [[GQ_ONE if i == j else GQ_ZERO for j in range(n)] for i in range(n)]


def mat_zero(n: int, m: Optional[int] = None) -> Matrix:
    m = n if m is None else m
    return [[GQ_ZERO for _ in range(m)] for _ in range(n)]


def mat_copy(A: Sequence[Sequence[GQ]]) -> Matrix:
    return [[A[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_add(A: Matrix, B: Matrix) -> Matrix:
    n, m = mat_shape(A)
    return [[A[i][j] + B[i][j] for j in range(m)] for i in range(n)]


def mat_sub(A: Matrix, B: Matrix) -> Matrix:
    n, m = mat_shape(A)
    return [[A[i][j] - B[i][j] for j in range(m)] for i in range(n)]


def mat_scale(A: Matrix, s) -> Matrix:
    g = _as_gq(s)
    return [[A[i][j] * g for j in range(len(A[0]))] for i in range(len(A))]


def mat_dagger(A: Sequence[Sequence[GQ]]) -> Matrix:
    n, m = mat_shape(A)
    return [[A[j][i].conj() for j in range(n)] for i in range(m)]


def mat_mul(A: Sequence[Sequence[GQ]], B: Sequence[Sequence[GQ]]) -> Matrix:
    n, k = mat_shape(A)
    k2, m = mat_shape(B)
    if k != k2:
        raise ValueError(f"matrix dimension mismatch: {n}x{k} times {k2}x{m}")
    out = [[GQ_ZERO for _ in range(m)] for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        outi = out[i]
        for t in range(k):
            a = Ai[t]
            if a.is_zero():
                continue
            Bt = B[t]
            for j in range(m):
                b = Bt[j]
                if b.is_zero():
                    continue
                outi[j] = outi[j] + a * b
    return out


def mat_equal(A: Sequence[Sequence[GQ]], B: Sequence[Sequence[GQ]]) -> bool:
    n, m = mat_shape(A)
    n2, m2 = mat_shape(B)
    if (n, m) != (n2, m2):
        return False
    for i in range(n):
        for j in range(m):
            if A[i][j] != B[i][j]:
                return False
    return True


def mat_is_zero(A: Sequence[Sequence[GQ]]) -> bool:
    for row in A:
        for x in row:
            if x.re != 0 or x.im != 0:
                return False
    return True


def mat_trace(A: Sequence[Sequence[GQ]]) -> GQ:
    n, m = mat_shape(A)
    if n != m:
        raise ValueError("trace requires a square matrix")
    out = GQ_ZERO
    for i in range(n):
        out = out + A[i][i]
    return out


def mat_commutator(A: Sequence[Sequence[GQ]], B: Sequence[Sequence[GQ]]) -> Matrix:
    return mat_sub(mat_mul(A, B), mat_mul(B, A))


def mat_is_unitary(A: Sequence[Sequence[GQ]]) -> bool:
    n, m = mat_shape(A)
    if n != m:
        return False
    return mat_equal(mat_mul(A, mat_dagger(A)), mat_identity(n))


def _kron_entry_mats(mats: Sequence[Sequence[Sequence[GQ]]]) -> Matrix:
    """Tensor product with the first factor as the least significant index."""
    dims = [len(M) for M in mats]
    size = 1
    for d in dims:
        size *= d
    out = [[GQ_ZERO for _ in range(size)] for _ in range(size)]
    for l in range(size):
        bits = []
        x = l
        for d in dims:
            bits.append(x % d)
            x //= d
        for m in range(size):
            x = m
            val = GQ_ONE
            ok = True
            for pos, d in enumerate(dims):
                b = x % d
                x //= d
                entry = mats[pos][bits[pos]][b]
                if entry.is_zero():
                    ok = False
                    break
                val = val * entry
            if ok:
                out[l][m] = val
    return out


def mat_kron(A: Sequence[Sequence[GQ]], B: Sequence[Sequence[GQ]]) -> Matrix:
    """Standard matrix Kronecker product A (most significant) kron B."""
    return _kron_entry_mats([B, A])


# ---------------------------------------------------------------------------
# Exact 1-site and 2-site named gates
# ---------------------------------------------------------------------------


def _gq_row(*entries) -> Tuple[GQ, ...]:
    return tuple(_as_gq(e) for e in entries)


MX = (_gq_row(0, 1), _gq_row(1, 0))
MZ = (_gq_row(1, 0), _gq_row(0, -1))
MY = (_gq_row(0, GQ(0, -1)), _gq_row(GQ(0, 1), 0))
MS = (_gq_row(1, 0), _gq_row(0, GQ_I))
MID = (_gq_row(1, 0), _gq_row(0, 1))
# Rational orthogonal reflection: (1/5)[[3,4],[4,-3]].
MRHAD = (
    _gq_row(Fraction(3, 5), Fraction(4, 5)),
    _gq_row(Fraction(4, 5), Fraction(-3, 5)),
)
# Gaussian-rational beam-splitter phase gate: (1/5)[[3,4i],[4i,3]].
MBSPLIT = (
    _gq_row(Fraction(3, 5), GQ(0, Fraction(4, 5))),
    _gq_row(GQ(0, Fraction(4, 5)), Fraction(3, 5)),
)

SINGLE_QUBIT_MATRICES: Dict[str, Tuple[Tuple[GQ, ...], ...]] = {
    "I": MID,
    "X": MX,
    "Z": MZ,
    "Y": MY,
    "S": MS,
    "RHAD": MRHAD,
    "BSPLIT": MBSPLIT,
}

# Two-qubit matrices use local index = bit0(first site) + 2*bit1(second site).
_MSWAP_ROWS = [
    [1, 0, 0, 0],
    [0, 0, 1, 0],
    [0, 1, 0, 0],
    [0, 0, 0, 1],
]
# CNOT: first site = control, second site = target: |c,t> -> |c, c xor t>.
_MCNOT_ROWS = [
    [1, 0, 0, 0],
    [0, 0, 0, 1],
    [0, 0, 1, 0],
    [0, 1, 0, 0],
]
_MCZ_ROWS = [
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 1, 0],
    [0, 0, 0, -1],
]


def rows_to_matrix(rows: Sequence[Sequence]) -> Tuple[Tuple[GQ, ...], ...]:
    return tuple(tuple(_as_gq(x) for x in row) for row in rows)


_rows_to_matrix = rows_to_matrix
MSWAP = rows_to_matrix(_MSWAP_ROWS)
MCNOT = rows_to_matrix(_MCNOT_ROWS)
MCZ = rows_to_matrix(_MCZ_ROWS)


def single_qubit_gate(name: str, site: int) -> "Gate":
    if name not in SINGLE_QUBIT_MATRICES:
        raise ValueError(f"unknown single-qubit gate {name!r}")
    return Gate(f"{name}@{site}", (int(site),), SINGLE_QUBIT_MATRICES[name])


def two_qubit_gate(name: str, a: int, b: int) -> "Gate":
    if name == "SWAP":
        M = MSWAP
    elif name == "CNOT":
        M = MCNOT
    elif name == "CZ":
        M = MCZ
    else:
        raise ValueError(f"unknown two-qubit gate {name!r}")
    if a == b:
        raise ValueError("two-qubit gate needs two distinct sites")
    return Gate(f"{name}@{a},{b}", (int(a), int(b)), M)


# ---------------------------------------------------------------------------
# Lattice geometry
# ---------------------------------------------------------------------------

LATTICES = ("open", "ring", "line")


def lattice_distance(lattice: str, n_sites: Optional[int], x: int, y: int) -> int:
    if lattice not in LATTICES:
        raise ValueError(f"unknown lattice {lattice!r}")
    d = abs(x - y)
    if lattice == "open":
        return d
    if lattice == "line":
        return d
    if n_sites is None or n_sites < 1:
        raise ValueError("ring lattice requires n_sites >= 1")
    return min(d % n_sites, (-d) % n_sites)


def lattice_sites(lattice: str, n_sites: Optional[int]) -> List[int]:
    if lattice in ("open", "ring"):
        if n_sites is None or n_sites < 1:
            raise ValueError("finite lattice requires n_sites >= 1")
        return list(range(n_sites))
    raise ValueError("line lattice has infinitely many sites")


def gate_radius(gate: "Gate", lattice: str, n_sites: Optional[int]) -> int:
    if len(gate.sites) <= 1:
        return 0
    r = 0
    for i in range(len(gate.sites)):
        for j in range(i + 1, len(gate.sites)):
            d = lattice_distance(lattice, n_sites, gate.sites[i], gate.sites[j])
            if d > r:
                r = d
    return r


def region_distance(
    lattice: str, n_sites: Optional[int], A: Iterable[int], B: Iterable[int]
) -> int:
    A = tuple(A)
    B = tuple(B)
    if not A or not B:
        raise ValueError("regions must be nonempty")
    best = None
    for a in A:
        for b in B:
            d = lattice_distance(lattice, n_sites, a, b)
            if best is None or d < best:
                best = d
    assert best is not None
    return best


def light_cone(
    region: Iterable[int],
    r: int,
    t: int,
    lattice: str,
    n_sites: Optional[int] = None,
) -> FrozenSet[int]:
    """Radius-r*t cone of a finite region on the declared lattice."""
    region = tuple(region)
    if not region:
        raise ValueError("region must be nonempty")
    if r < 0 or t < 0:
        raise ValueError("r and t must be nonnegative")
    radius = r * t
    if lattice == "open":
        if n_sites is None or n_sites < 1:
            raise ValueError("open lattice requires n_sites >= 1")
        return frozenset(
            y
            for y in range(n_sites)
            if any(abs(y - a) <= radius for a in region)
        )
    if lattice == "ring":
        if n_sites is None or n_sites < 1:
            raise ValueError("ring lattice requires n_sites >= 1")
        return frozenset(
            y
            for y in range(n_sites)
            if any(lattice_distance("ring", n_sites, y, a) <= radius for a in region)
        )
    if lattice == "line":
        lo = min(region) - radius
        hi = max(region) + radius
        return frozenset(
            y for y in range(lo, hi + 1) if any(abs(y - a) <= radius for a in region)
        )
    raise ValueError(f"unknown lattice {lattice!r}")


# ---------------------------------------------------------------------------
# Gates and circuits
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Gate:
    name: str
    sites: Tuple[int, ...]
    matrix: Tuple[Tuple[GQ, ...], ...]

    def __post_init__(self) -> None:
        if not self.sites:
            raise ValueError("gate must have nonempty support")
        if len(set(self.sites)) != len(self.sites):
            raise ValueError("gate sites must be distinct")
        n, m = len(self.matrix), len(self.matrix[0]) if self.matrix else 0
        if n != m or n != (1 << len(self.sites)):
            raise ValueError(
                f"gate {self.name}: matrix must be {1 << len(self.sites)}x"
                f"{1 << len(self.sites)}, got {n}x{m}"
            )
        if not mat_is_unitary(self.matrix):
            raise ValueError(f"gate {self.name} is not unitary")

    @property
    def support(self) -> FrozenSet[int]:
        return frozenset(self.sites)


@dataclass(frozen=True)
class Circuit:
    name: str
    n_sites: Optional[int]
    lattice: str
    d: int
    layers: Tuple[Tuple[Gate, ...], ...]

    def __post_init__(self) -> None:
        if self.d != 2:
            raise ValueError("exact matrix routines in this lane support d = 2 only")
        if self.lattice not in LATTICES:
            raise ValueError(f"unknown lattice {self.lattice!r}")
        if self.lattice in ("open", "ring"):
            if self.n_sites is None or self.n_sites < 1:
                raise ValueError("finite lattice requires n_sites >= 1")
        seen_global: Set[Tuple[int, int]] = set()
        for li, layer in enumerate(self.layers):
            used: Set[int] = set()
            for gate in layer:
                for s in gate.sites:
                    if self.lattice in ("open", "ring"):
                        assert self.n_sites is not None
                        if not (0 <= s < self.n_sites):
                            raise ValueError(
                                f"layer {li}: site {s} outside lattice 0..{self.n_sites - 1}"
                            )
                    if s in used:
                        raise ValueError(
                            f"layer {li}: gates do not have pairwise-disjoint support"
                        )
                    used.add(s)
                key = (li, hash(gate))
                seen_global.add(key)

    @property
    def depth(self) -> int:
        return len(self.layers)

    @property
    def radius(self) -> int:
        r = 0
        for layer in self.layers:
            for gate in layer:
                gr = gate_radius(gate, self.lattice, self.n_sites)
                if gr > r:
                    r = gr
        return r


def concatenate_circuits(name: str, c1: Circuit, c2: Circuit) -> Circuit:
    if (c1.n_sites, c1.lattice, c1.d) != (c2.n_sites, c2.lattice, c2.d):
        raise ValueError("circuits must share lattice, size and local dimension")
    return Circuit(name, c1.n_sites, c1.lattice, c1.d, c1.layers + c2.layers)


# ---------------------------------------------------------------------------
# Structural support propagation (Heisenberg / forward)
# ---------------------------------------------------------------------------


def propagate_support(
    initial_support: Iterable[int], circuit: Circuit, direction: str = "forward"
) -> Dict[str, object]:
    """Structural support propagation through the declared circuit.

    forward: phi_t(O) = U O U^dag, processing layers in chronological order.
    pullback: alpha_t(O) = U^dag O U, processing layers in reverse order.
    A gate expands the current support only if the two supports intersect.
    """
    if direction not in ("forward", "pullback"):
        raise ValueError("direction must be 'forward' or 'pullback'")
    supp = set(int(s) for s in initial_support)
    if not supp:
        raise ValueError("initial support must be nonempty")
    for s in supp:
        if circuit.lattice in ("open", "ring"):
            assert circuit.n_sites is not None
            if not (0 <= s < circuit.n_sites):
                raise ValueError(f"support site {s} outside lattice")
    layer_indices = range(len(circuit.layers))
    if direction == "pullback":
        layer_indices = reversed(list(layer_indices))
    traces = []
    for li in layer_indices:
        layer = circuit.layers[li]
        new_supp = set(supp)
        for gate in layer:
            if set(gate.sites) & supp:
                new_supp |= set(gate.sites)
        supp = new_supp
        traces.append({"layer": li, "support": sorted(supp)})
    max_dist = 0
    for s in supp:
        for a in initial_support:
            d = lattice_distance(circuit.lattice, circuit.n_sites, s, int(a))
            if d > max_dist:
                max_dist = d
    return {
        "direction": direction,
        "support": sorted(supp),
        "traces": traces,
        "max_distance": max_dist,
    }


# ---------------------------------------------------------------------------
# Exact local operations on vectors, operators and density matrices
# ---------------------------------------------------------------------------


def _outside_indices(sites: Sequence[int], n_sites: int) -> List[int]:
    mask = 0
    for s in sites:
        mask |= 1 << s
    return [i for i in range(1 << n_sites) if (i & mask) == 0]


def _local_global_indices(o: int, sites: Sequence[int]) -> List[int]:
    k = len(sites)
    out = []
    for l in range(1 << k):
        idx = o
        for j, s in enumerate(sites):
            if (l >> j) & 1:
                idx |= 1 << s
        out.append(idx)
    return out


def apply_local_op_to_vector(
    v: Sequence[GQ], K: Sequence[Sequence[GQ]], sites: Sequence[int], n_sites: int
) -> List[GQ]:
    k = len(sites)
    size = 1 << k
    D = 1 << n_sites
    if len(v) != D:
        raise ValueError("vector length does not match n_sites")
    out = [GQ_ZERO for _ in range(D)]
    for o in _outside_indices(sites, n_sites):
        idxs = _local_global_indices(o, sites)
        for i in range(size):
            s = GQ_ZERO
            for j in range(size):
                kij = K[i][j]
                if not kij.is_zero():
                    s = s + kij * v[idxs[j]]
            out[idxs[i]] = s
    return out


def apply_local_superoperator(
    M: Sequence[Sequence[GQ]],
    local_ops: Sequence[Sequence[Sequence[GQ]]],
    sites: Sequence[int],
    n_sites: int,
) -> Matrix:
    """Return sum_k K_k M K_k^dag for local operators K_k acting on `sites`."""
    D = 1 << n_sites
    n, m = mat_shape(M)
    if (n, m) != (D, D):
        raise ValueError("matrix dimension does not match n_sites")
    k = len(sites)
    size = 1 << k
    for K in local_ops:
        kn, km = mat_shape(K)
        if (kn, km) != (size, size):
            raise ValueError("local operator dimension does not match gate support")
    outside = _outside_indices(sites, n_sites)
    idx_map = {o: _local_global_indices(o, sites) for o in outside}
    out = [[GQ_ZERO for _ in range(D)] for _ in range(D)]
    for o_row in outside:
        ridx = idx_map[o_row]
        for o_col in outside:
            cidx = idx_map[o_col]
            acc = [[GQ_ZERO for _ in range(size)] for _ in range(size)]
            for K in local_ops:
                temp = [[GQ_ZERO for _ in range(size)] for _ in range(size)]
                for a in range(size):
                    for i in range(size):
                        kai = K[a][i]
                        if kai.is_zero():
                            continue
                        row_i = ridx[i]
                        for j in range(size):
                            temp[a][j] = temp[a][j] + kai * M[row_i][cidx[j]]
                for a in range(size):
                    for b in range(size):
                        s = GQ_ZERO
                        for j in range(size):
                            kbj = K[b][j]
                            if kbj.is_zero():
                                continue
                            s = s + temp[a][j] * kbj.conj()
                        acc[a][b] = acc[a][b] + s
            for a in range(size):
                for b in range(size):
                    out[ridx[a]][cidx[b]] = acc[a][b]
    return out


def apply_circuit_to_vector(v: Sequence[GQ], circuit: Circuit) -> List[GQ]:
    if circuit.n_sites is None:
        raise ValueError("exact circuit evolution requires a finite lattice")
    out = list(v)
    for layer in circuit.layers:
        for gate in layer:
            out = apply_local_op_to_vector(
                out, gate.matrix, gate.sites, circuit.n_sites
            )
    return out


def apply_circuit_to_operator_forward(
    O: Sequence[Sequence[GQ]], circuit: Circuit
) -> Matrix:
    """phi_D(O) = U O U^dag, layers applied chronologically."""
    if circuit.n_sites is None:
        raise ValueError("exact circuit evolution requires a finite lattice")
    out = mat_copy(O)
    for layer in circuit.layers:
        for gate in layer:
            out = apply_local_superoperator(
                out, [gate.matrix], gate.sites, circuit.n_sites
            )
    return out


def apply_circuit_to_operator_pullback(
    O: Sequence[Sequence[GQ]], circuit: Circuit
) -> Matrix:
    """alpha_D(O) = U^dag O U, layers applied in reverse chronological order."""
    if circuit.n_sites is None:
        raise ValueError("exact circuit evolution requires a finite lattice")
    out = mat_copy(O)
    for layer in reversed(circuit.layers):
        for gate in layer:
            out = apply_local_superoperator(
                out, [mat_dagger(gate.matrix)], gate.sites, circuit.n_sites
            )
    return out


def circuit_unitary(circuit: Circuit) -> Matrix:
    if circuit.n_sites is None:
        raise ValueError("exact circuit unitary requires a finite lattice")
    D = 1 << circuit.n_sites
    cols = []
    for b in range(D):
        v = [GQ_ONE if i == b else GQ_ZERO for i in range(D)]
        cols.append(apply_circuit_to_vector(v, circuit))
    return [[cols[c][r] for c in range(D)] for r in range(D)]


def embed_local_operator(
    K: Sequence[Sequence[GQ]], sites: Sequence[int], n_sites: int
) -> Matrix:
    k = len(sites)
    size = 1 << k
    D = 1 << n_sites
    if (len(K), len(K[0])) != (size, size):
        raise ValueError("local operator dimension does not match sites")
    out = [[GQ_ZERO for _ in range(D)] for _ in range(D)]
    for o in _outside_indices(sites, n_sites):
        idxs = _local_global_indices(o, sites)
        for i in range(size):
            for j in range(size):
                out[idxs[i]][idxs[j]] = K[i][j]
    return out


def local_product_matrix(
    single_mats: Sequence[Sequence[Sequence[GQ]]],
) -> Matrix:
    """Tensor product with the first matrix as the least significant index."""
    return _kron_entry_mats(single_mats)


def local_operator_on_sites(
    matrices: Sequence[Sequence[Sequence[GQ]]], sites: Sequence[int], n_sites: int
) -> Matrix:
    if len(matrices) != len(sites):
        raise ValueError("need one single-site matrix per site")
    loc = local_product_matrix(matrices)
    return embed_local_operator(loc, sites, n_sites)


def pauli_operator(pauli: str, site: int, n_sites: int) -> Matrix:
    return local_operator_on_sites([SINGLE_QUBIT_MATRICES[pauli]], [site], n_sites)


def region_pauli_operator(
    paulis: Sequence[str], sites: Sequence[int], n_sites: int
) -> Matrix:
    if len(paulis) != len(sites):
        raise ValueError("need one Pauli label per site")
    return local_operator_on_sites(
        [SINGLE_QUBIT_MATRICES[p] for p in paulis], sites, n_sites
    )


# ---------------------------------------------------------------------------
# Exact operator support and commutators
# ---------------------------------------------------------------------------


def exact_operator_support(O: Sequence[Sequence[GQ]], n_sites: int) -> Set[int]:
    """Sites on which O does not act as the identity (minimal tensor support)."""
    D = 1 << n_sites
    n, m = mat_shape(O)
    if (n, m) != (D, D):
        raise ValueError("operator dimension does not match n_sites")
    support: Set[int] = set()
    for j in range(n_sites):
        bit = 1 << j
        outs = [i for i in range(D) if not (i & bit)]
        trivial = True
        for o1 in outs:
            for o2 in outs:
                tr = O[o1][o2] + O[o1 | bit][o2 | bit]
                A = tr / 2
                if not (
                    O[o1][o2] == A
                    and O[o1 | bit][o2] == GQ_ZERO
                    and O[o1][o2 | bit] == GQ_ZERO
                    and O[o1 | bit][o2 | bit] == A
                ):
                    trivial = False
                    break
            if not trivial:
                break
        if not trivial:
            support.add(j)
    return support


def support_is_spacelike_disjoint(
    A: Iterable[int], B: Iterable[int], lattice: str, n_sites: Optional[int]
) -> bool:
    A = set(A)
    B = set(B)
    return len(A & B) == 0


# ---------------------------------------------------------------------------
# Exact states, density matrices, partial trace and probability
# ---------------------------------------------------------------------------


def state_from_amplitudes(
    entries: Dict[int, GQ], n_sites: int
) -> List[GQ]:
    v = [GQ_ZERO for _ in range(1 << n_sites)]
    for idx, amp in entries.items():
        v[idx] = _as_gq(amp)
    return v


def state_norm2(v: Sequence[GQ]) -> GQ:
    out = GQ_ZERO
    for a in v:
        out = out + a * a.conj()
    return out


def matrix_from_vector(v: Sequence[GQ]) -> Matrix:
    return [[v[i] * v[j].conj() for j in range(len(v))] for i in range(len(v))]


def _index_from_bits(bits: Sequence[Tuple[int, int]]) -> int:
    idx = 0
    for site, val in bits:
        if val:
            idx |= 1 << site
    return idx


def reduced_density_from_pure(
    psi: Sequence[GQ], keep_sites: Sequence[int], n_sites: int
) -> Matrix:
    keep = sorted(keep_sites)
    env = [s for s in range(n_sites) if s not in keep]
    Dk = 1 << len(keep)
    De = 1 << len(env)
    sub = []
    for e in range(De):
        env_bits = [(env[j], (e >> j) & 1) for j in range(len(env))]
        row = []
        for a in range(Dk):
            keep_bits = [(keep[j], (a >> j) & 1) for j in range(len(keep))]
            idx = _index_from_bits(env_bits + keep_bits)
            row.append(psi[idx])
        sub.append(row)
    rho = [[GQ_ZERO for _ in range(Dk)] for _ in range(Dk)]
    for e in range(De):
        for a in range(Dk):
            for b in range(Dk):
                rho[a][b] = rho[a][b] + sub[e][a] * sub[e][b].conj()
    return rho


def partial_trace_density(
    rho: Sequence[Sequence[GQ]], keep_sites: Sequence[int], n_sites: int
) -> Matrix:
    keep = sorted(keep_sites)
    env = [s for s in range(n_sites) if s not in keep]
    Dk = 1 << len(keep)
    De = 1 << len(env)
    out = [[GQ_ZERO for _ in range(Dk)] for _ in range(Dk)]
    for e in range(De):
        env_bits = [(env[j], (e >> j) & 1) for j in range(len(env))]
        idxs = []
        for a in range(Dk):
            keep_bits = [(keep[j], (a >> j) & 1) for j in range(len(keep))]
            idxs.append(_index_from_bits(env_bits + keep_bits))
        for a in range(Dk):
            for b in range(Dk):
                out[a][b] = out[a][b] + rho[idxs[a]][idxs[b]]
    return out


def expectation_value(
    rho: Sequence[Sequence[GQ]], O: Sequence[Sequence[GQ]]
) -> GQ:
    n, m = mat_shape(rho)
    return mat_trace(mat_mul(rho, O))


def probability_fraction(
    rho: Sequence[Sequence[GQ]], effect: Sequence[Sequence[GQ]]
) -> Fraction:
    val = expectation_value(rho, effect)
    if val.im != 0:
        raise ValueError("probability has non-real imaginary part")
    return val.re


def probability_pure(
    psi: Sequence[GQ], effect_full: Sequence[Sequence[GQ]]
) -> Fraction:
    rho = matrix_from_vector(psi)
    return probability_fraction(rho, effect_full)


def is_hermitian(A: Sequence[Sequence[GQ]]) -> bool:
    return mat_equal(A, mat_dagger(A))


def is_density_matrix(rho: Sequence[Sequence[GQ]], tol_exact: bool = True) -> bool:
    if not is_hermitian(rho):
        return False
    return mat_trace(rho) == GQ_ONE


# ---------------------------------------------------------------------------
# Exact local CPTP channels (single-qubit Kraus operators over Q(i))
# ---------------------------------------------------------------------------

_P0 = _rows_to_matrix([[1, 0], [0, 0]])
_RESET1 = _rows_to_matrix([[0, 1], [0, 0]])
_DAMP_K1 = _rows_to_matrix([[0, Fraction(4, 5)], [0, 0]])


def _scaled(M, s) -> Tuple[Tuple[GQ, ...], ...]:
    g = _as_gq(s)
    return tuple(tuple(x * g for x in row) for row in M)


def named_single_qubit_channels() -> Dict[str, Tuple[Tuple[Tuple[GQ, ...], ...], ...]]:
    return {
        "identity": (MID,),
        "unitary_X": (MX,),
        "unitary_S": (MS,),
        "unitary_RHAD": (MRHAD,),
        "unitary_BSPLIT": (MBSPLIT,),
        # Mixture of I and X: K0^dag K0 + K1^dag K1 = 16/25 + 9/25 = 1.
        "mixture_I_X_9_25": (_scaled(MID, Fraction(4, 5)), _scaled(MX, Fraction(3, 5))),
        # Dephasing mixture of I and Z with weight 9/25.
        "mixture_I_Z_9_25": (_scaled(MID, Fraction(4, 5)), _scaled(MZ, Fraction(3, 5))),
        # Reset to |0>: K0=|0><0|, K1=|0><1|.
        "reset_to_0": (_P0, _RESET1),
        # Amplitude damping with gamma = 16/25.
        "amplitude_damp_16_25": (
            _rows_to_matrix([[1, 0], [0, Fraction(3, 5)]]),
            _DAMP_K1,
        ),
    }


def is_cptp(local_ops: Sequence[Sequence[Sequence[GQ]]]) -> bool:
    if not local_ops:
        return False
    n = len(local_ops[0])
    acc = mat_zero(n)
    for K in local_ops:
        if mat_shape(K) != (n, n):
            return False
        acc = mat_add(acc, mat_mul(mat_dagger(K), K))
    return mat_equal(acc, mat_identity(n))


# ---------------------------------------------------------------------------
# Causal order: cone intersection, distance formula, causal paths
# ---------------------------------------------------------------------------


def future_cone_point(
    x: int,
    t: int,
    r: int,
    t_max: int,
    lattice: str,
    n_sites: Optional[int],
) -> Set[Tuple[int, int]]:
    """Events (z,t'') with t <= t'' <= t_max and d(x,z) <= r*(t''-t)."""
    if r < 0 or t < 0 or t_max < t:
        return set()
    sites = lattice_sites(lattice, n_sites)
    out: Set[Tuple[int, int]] = set()
    for tt in range(t, t_max + 1):
        rad = r * (tt - t)
        for z in sites:
            if lattice_distance(lattice, n_sites, x, z) <= rad:
                out.add((z, tt))
    return out


def past_cone_point(
    y: int,
    t_prime: int,
    r: int,
    lattice: str,
    n_sites: Optional[int],
) -> Set[Tuple[int, int]]:
    """Events (z,t'') with 0 <= t'' <= t' and d(y,z) <= r*(t'-t'')."""
    if r < 0 or t_prime < 0:
        return set()
    sites = lattice_sites(lattice, n_sites)
    out: Set[Tuple[int, int]] = set()
    for tt in range(0, t_prime + 1):
        rad = r * (t_prime - tt)
        for z in sites:
            if lattice_distance(lattice, n_sites, y, z) <= rad:
                out.add((z, tt))
    return out


def influence_cone_intersection(
    x: int,
    t: int,
    y: int,
    t_prime: int,
    r: int,
    lattice: str,
    n_sites: Optional[int],
) -> bool:
    """Definition: x at t influences y at t' iff future(x,t) meets past(y,t')."""
    if t > t_prime:
        return False
    fut = future_cone_point(x, t, r, t_prime, lattice, n_sites)
    pas = past_cone_point(y, t_prime, r, lattice, n_sites)
    return len(fut & pas) > 0


def influence_distance(
    x: int,
    t: int,
    y: int,
    t_prime: int,
    r: int,
    lattice: str,
    n_sites: Optional[int],
) -> bool:
    if t > t_prime:
        return False
    return lattice_distance(lattice, n_sites, x, y) <= r * (t_prime - t)


def causal_path_exists(
    x: int,
    t: int,
    y: int,
    t_prime: int,
    r: int,
    lattice: str,
    n_sites: Optional[int],
) -> bool:
    """Existence of a discrete causal path with L=t'-t steps of length <= r."""
    if t > t_prime:
        return False
    sites = lattice_sites(lattice, n_sites)
    reach = {x}
    for _ in range(t_prime - t):
        nxt = set()
        for w in reach:
            for z in sites:
                if lattice_distance(lattice, n_sites, w, z) <= r:
                    nxt.add(z)
        reach = nxt
    return y in reach


def spacetime_points(
    lattice: str, n_sites: Optional[int], t_max: int
) -> List[Tuple[int, int]]:
    sites = lattice_sites(lattice, n_sites)
    return [(x, t) for x in sites for t in range(t_max + 1)]
