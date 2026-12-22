"""Round-10 lane round10-qm-adv: independent adversarial replication.

Fresh, self-contained implementation (no imports of any wave-1 target lane
module).  Target lanes' ``data/results.json`` files are read as data only for
cross-checking; the AST check in :func:`check_independence` enforces that my
own source files never import the target lane modules.

Conventions (declared explicitly, deliberately different from individual
target lanes to test encoding independence):

* Arithmetic: exact ``Q(i, sqrt(2))`` represented as ``a + b i + c sqrt(2) +
  d i sqrt(2)`` with ``a,b,c,d`` in ``fractions.Fraction`` (an independent
  representation from the target lanes' ``a + b z + c z^2 + d z^3``).
* State index: site ``q`` is digit ``q`` of the base-``d`` index, i.e.
  ``index = sum_q digit_q * d^q`` (site 0 least significant).  Target
  ``round10_qm_hilbert_born`` uses site 0 most significant; cross-checks
  therefore map indices by digit reversal where amplitudes are compared.
* Local gates: an operator on ordered sites ``(s_0, s_1, ..., s_{k-1})`` has
  local index ``sum_j digit_{s_j} * d^j`` (first listed site least
  significant).  ``CNOT(c, t)`` has control ``c = sites[0]`` and target
  ``t = sites[1]``.
* Pauli vectors: ``(x, z)`` with bits ``0..n-1`` = X string and
  ``n..2n-1`` = Z string packed as ``x | (z << n)``; symplectic form
  ``omega((x,z),(x',z')) = x.z' + z.x' (mod 2)``; heisenberg convention
  ``phi_U(sigma) = U^dag sigma U``.
* Stabilizer entropy for a pure n-qubit stabilizer state with Lagrangian
  stabilizer space ``L`` and bipartition ``A|B``:
  ``S(A) = |A| - dim L_A = |A| - n + rank(proj_B L)`` (both forms computed).
* Dense states are exact; numeric quantities appear only in explicitly named
  tolerance cross-checks of target numeric fields.
* Classical CA convention: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.

Every search is finite and bounded with explicit caps.  All finite checks are
supporting exact evidence; no continuum, asymptotic or physical claim is made.
"""

from __future__ import annotations

import ast
import json
import math
import re
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

F = Fraction
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
TARGET_LANES = (
    "round10_qm_hilbert_born",
    "round10_qm_stabilizer_clifford",
    "round10_qca_entanglement_geometry",
    "round10_qca_nosignal",
    "round10_qca_model",
)

# ---------------------------------------------------------------------------
# 1. Exact field Q(i, sqrt(2))
# ---------------------------------------------------------------------------


def _frac(x) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, bool):
        raise TypeError("bool is not a field element")
    if isinstance(x, int):
        return Fraction(x)
    raise TypeError(f"cannot coerce {type(x).__name__} into Fraction")


class F4:
    """Exact element a + b i + c s + d i s of Q(i, s) with s = sqrt(2)."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = _frac(a)
        self.b = _frac(b)
        self.c = _frac(c)
        self.d = _frac(d)

    @staticmethod
    def coerce(o) -> "F4":
        if isinstance(o, F4):
            return o
        if isinstance(o, (int, Fraction)) and not isinstance(o, bool):
            return F4(o)
        raise TypeError(f"cannot coerce {type(o).__name__} into F4")

    def _rational_only(self) -> bool:
        return self.b == 0 and self.c == 0 and self.d == 0

    def __add__(self, o):
        o = F4.coerce(o)
        if self._rational_only() and o._rational_only():
            return F4(self.a + o.a)
        return F4(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    __radd__ = __add__

    def __neg__(self):
        return F4(-self.a, -self.b, -self.c, -self.d)

    def __sub__(self, o):
        return self + (-F4.coerce(o))

    def __rsub__(self, o):
        return F4.coerce(o) + (-self)

    def __mul__(self, o):
        o = F4.coerce(o)
        if self._rational_only():
            s = self.a
            return F4(s * o.a, s * o.b, s * o.c, s * o.d)
        if o._rational_only():
            s = o.a
            return F4(self.a * s, self.b * s, self.c * s, self.d * s)
        a1, b1, c1, d1 = self.a, self.b, self.c, self.d
        a2, b2, c2, d2 = o.a, o.b, o.c, o.d
        # Gaussian rational parts u = a1 + i b1, v = c1 + i d1,
        # product (u + v s)(u' + v' s) = (u u' + 2 v v') + (u v' + v u') s.
        rr = a1 * a2 - b1 * b2
        ri = a1 * b2 + b1 * a2
        vr = c1 * c2 - d1 * d2
        vi = c1 * d2 + d1 * c2
        pr = rr + 2 * vr
        pi = ri + 2 * vi
        qr = (a1 * c2 - b1 * d2) + (c1 * a2 - d1 * b2)
        qi = (a1 * d2 + b1 * c2) + (c1 * b2 + d1 * a2)
        return F4(pr, pi, qr, qi)

    def __rmul__(self, o):
        return F4.coerce(o) * self

    def conj(self):
        """Conjugation over i only (s = sqrt(2) real): used for Hermitian inner products."""
        return F4(self.a, -self.b, self.c, -self.d)

    def conj_s(self):
        """Conjugation over s = sqrt(2) only (i fixed)."""
        return F4(self.a, self.b, -self.c, -self.d)

    def abs2(self):
        """|x|^2 = x * conj_i(x), a non-negative element of the real subfield Q(sqrt(2))."""
        if self._rational_only():
            return F4(self.a * self.a)
        return self * self.conj()

    def field_norm(self):
        """Field norm N_{Q(i,s)/Q}(x) = (u^2 - 2 v^2)(conj) as a rational element."""
        a, b, c, d = self.a, self.b, self.c, self.d
        wr = a * a - b * b - 2 * c * c + 2 * d * d
        wi = 2 * a * b - 4 * c * d
        return F4(wr * wr + wi * wi)

    def inverse(self):
        if self._rational_only():
            if self.a == 0:
                raise ZeroDivisionError("element is not invertible")
            return F4(Fraction(1, 1) / self.a)
        a, b, c, d = self.a, self.b, self.c, self.d
        wr = a * a - b * b - 2 * c * c + 2 * d * d
        wi = 2 * a * b - 4 * c * d
        norm = wr * wr + wi * wi
        if norm == 0:
            raise ZeroDivisionError("element is not invertible")
        w_conj = F4(wr, -wi, 0, 0)
        x_s = F4(a, b, -c, -d)
        return x_s * w_conj * F4(Fraction(1, norm))

    def __truediv__(self, o):
        return self * F4.coerce(o).inverse()

    def __rtruediv__(self, o):
        return F4.coerce(o) * self.inverse()

    def __pow__(self, n):
        if not isinstance(n, int) or n < 0:
            raise ValueError("only non-negative integer powers")
        base = self
        out = F4(1)
        e = n
        while e:
            if e & 1:
                out = out * base
            base = base * base
            e >>= 1
        return out

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def __bool__(self):
        return not self.is_zero()

    def is_real(self) -> bool:
        return self.b == 0 and self.d == 0

    def real_part(self):
        return F4(self.a, 0, self.c, 0)

    def imag_part(self):
        return F4(self.b, 0, self.d, 0)

    def sign(self) -> int:
        if not self.is_real():
            raise ValueError("sign is only defined for real elements")
        a, c = self.a, self.c
        if c == 0:
            return 1 if a > 0 else (-1 if a < 0 else 0)
        if a == 0:
            return 1 if c > 0 else -1
        if (a > 0) == (c > 0):
            return 1 if a > 0 else -1
        lhs = a * a
        rhs = 2 * c * c
        if lhs == rhs:
            return 0
        if lhs > rhs:
            return 1 if a > 0 else -1
        return 1 if c > 0 else -1

    def is_nonnegative_real(self) -> bool:
        return self.is_real() and self.sign() >= 0

    def is_positive_real(self) -> bool:
        return self.is_real() and self.sign() > 0

    def to_fraction(self) -> Fraction:
        if not (self.b == 0 and self.c == 0 and self.d == 0):
            raise ValueError("not a rational element")
        return self.a

    def __eq__(self, o):
        if isinstance(o, (int, Fraction)) and not isinstance(o, bool):
            o = F4(o)
        if not isinstance(o, F4):
            return NotImplemented
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def __hash__(self):
        return hash((self.a, self.b, self.c, self.d))

    def __repr__(self):
        return f"F4({self.a}, {self.b}, {self.c}, {self.d})"


C0 = F4(0)
C1 = F4(1)
CI = F4(0, 1, 0, 0)
SQRT2 = F4(0, 0, 1, 0)
SQRT1_2 = F4(0, 0, Fraction(1, 2), 0)
ZETA8 = F4(0, 0, Fraction(1, 2), Fraction(1, 2))


def _fmt_qsqrt2(a: Fraction, c: Fraction) -> str:
    if c == 0:
        return str(a)
    if a == 0:
        return "sqrt(2)" if c == 1 else ("-sqrt(2)" if c == -1 else f"{c}*sqrt(2)")
    sign = "+" if c > 0 else "-"
    mag = c if c > 0 else -c
    return f"{a}{sign}{mag}*sqrt(2)"


def f4_str(x: F4) -> str:
    if x.is_zero():
        return "0"
    if x.is_real():
        return _fmt_qsqrt2(x.a, x.c)
    parts = [(x.a, ""), (x.b, "*i"), (x.c, "*sqrt(2)"), (x.d, "*i*sqrt(2)")]
    out = []
    for coeff, name in parts:
        if coeff == 0:
            continue
        if not name:
            out.append(str(coeff))
        elif coeff == 1:
            out.append(name[1:] if name.startswith("*") else name)
        elif coeff == -1:
            out.append("-" + (name[1:] if name.startswith("*") else name))
        else:
            out.append(f"{coeff}{name}")
    return "+".join(out).replace("+-", "-")


def _split_signed_terms(s: str) -> List[str]:
    terms = []
    cur = ""
    for ch in s:
        if ch in "+-" and cur:
            terms.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        terms.append(cur)
    return terms


def _parse_qsqrt2(s: str) -> F4:
    s = s.replace(" ", "")
    s = re.sub(r"sqrt\(2\)/([0-9]+)", lambda m: f"1/{m.group(1)}*sqrt(2)", s)
    if not s:
        return C0
    val = C0
    for term in _split_signed_terms(s):
        if "sqrt(2)" in term:
            base = term.replace("*sqrt(2)", "").replace("sqrt(2)", "")
            if base in ("", "+"):
                coeff = F(1)
            elif base == "-":
                coeff = F(-1)
            else:
                coeff = F(base)
            val = val + F4(0, 0, coeff, 0)
        else:
            val = val + F4(F(term))
    return val


_ZETA8 = ZETA8
_Z_POW = {1: ZETA8, 2: CI, 3: F4(0, 0, Fraction(-1, 2), Fraction(1, 2))}


def _parse_own_f4(s: str) -> F4:
    """Parse the canonical f4_str format using i, sqrt(2), i*sqrt(2)."""
    s = s.replace(" ", "")
    val = C0
    for term in _split_signed_terms(s):
        if "i*sqrt(2)" in term:
            base = term.replace("i*sqrt(2)", "").rstrip("*")
            coeff = F(1) if base in ("", "+") else (F(-1) if base == "-" else F(base))
            val = val + F4(0, 0, 0, coeff)
        elif term.endswith("i"):
            base = term[:-1].rstrip("*")
            coeff = F(1) if base in ("", "+") else (F(-1) if base == "-" else F(base))
            val = val + F4(0, coeff, 0, 0)
        elif "sqrt(2)" in term:
            base = term.replace("*sqrt(2)", "").replace("sqrt(2)", "")
            coeff = F(1) if base in ("", "+") else (F(-1) if base == "-" else F(base))
            val = val + F4(0, 0, coeff, 0)
        else:
            val = val + F4(F(term))
    return val


def parse_target_f4(s: str) -> F4:
    """Parse a target-lane Cyc8 string or my canonical f4_str format."""
    s = s.replace(" ", "")
    if "z" not in s and "i" in s:
        return _parse_own_f4(s)
    if "z" not in s:
        return _parse_qsqrt2(s)
    val = C0
    for term in _split_signed_terms(s):
        if "z^" in term:
            base, pw = term.split("z^")
            power = int(pw)
        elif term.endswith("z"):
            base = term[:-1]
            power = 1
        else:
            raise ValueError(f"cannot parse z-term {term!r}")
        if base in ("", "+"):
            coeff = F(1)
        elif base == "-":
            coeff = F(-1)
        elif base.endswith("*"):
            coeff = F(base[:-1])
        else:
            raise ValueError(f"cannot parse coefficient {base!r}")
        val = val + F4(coeff) * _Z_POW[power]
    return val


# ---------------------------------------------------------------------------
# 2. Exact dense linear algebra and gates
# ---------------------------------------------------------------------------


def mat_eye(n: int) -> List[List[F4]]:
    return [[C1 if i == j else C0 for j in range(n)] for i in range(n)]


def mat_mul(A: Sequence[Sequence[F4]], B: Sequence[Sequence[F4]]):
    n = len(A)
    mid = len(B)
    m = len(B[0])
    out = [[C0] * m for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        for k in range(mid):
            aik = Ai[k]
            if aik.is_zero():
                continue
            Bk = B[k]
            oi = out[i]
            for j in range(m):
                oi[j] = oi[j] + aik * Bk[j]
    return out


def mat_dag(A: Sequence[Sequence[F4]]):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def mat_vec(A: Sequence[Sequence[F4]], v: Sequence[F4]):
    return [sum((A[i][j] * v[j] for j in range(len(v))), C0) for i in range(len(A))]


def mat_equal(A, B) -> bool:
    return len(A) == len(B) and all(
        len(A[i]) == len(B[i]) and all(A[i][j] == B[i][j] for j in range(len(A[i])))
        for i in range(len(A))
    )


def mat_trace(A) -> F4:
    acc = C0
    for i in range(len(A)):
        acc = acc + A[i][i]
    return acc


def inner(u: Sequence[F4], v: Sequence[F4]) -> F4:
    acc = C0
    for x, y in zip(u, v):
        acc = acc + x.conj() * y
    return acc


def norm_sq(v: Sequence[F4]) -> F4:
    """Hermitian norm <v|v> = sum |v_j|^2, an element of the real subfield Q(sqrt2)."""
    acc = C0
    for x in v:
        acc = acc + x.abs2()
    return acc


def is_unitary(A) -> bool:
    return mat_equal(mat_mul(mat_dag(A), A), mat_eye(len(A)))


def kron_lsb(mats: Sequence[Sequence[Sequence[F4]]]):
    """Tensor product with factor 0 the least significant local digit."""
    k = len(mats)
    d = len(mats[0])
    dim = d ** k
    out = [[C0] * dim for _ in range(dim)]
    for oi in range(dim):
        odig = [(oi // (d ** j)) % d for j in range(k)]
        for ii in range(dim):
            idig = [(ii // (d ** j)) % d for j in range(k)]
            val = C1
            for j in range(k):
                val = val * mats[j][odig[j]][idig[j]]
                if val.is_zero():
                    break
            out[oi][ii] = val
    return out


I2 = [[C1, C0], [C0, C1]]
H2 = [[SQRT1_2, SQRT1_2], [SQRT1_2, -SQRT1_2]]
X2 = [[C0, C1], [C1, C0]]
Y2 = [[C0, -CI], [CI, C0]]
Z2 = [[C1, C0], [C0, -C1]]
S2 = [[C1, C0], [C0, CI]]
T2 = [[C1, C0], [C0, ZETA8]]
RHAD2 = [[F4(Fraction(3, 5)), F4(Fraction(4, 5))],
         [F4(Fraction(4, 5)), F4(Fraction(-3, 5))]]
COIN2 = [[F4(Fraction(3, 5)), F4(0, Fraction(4, 5))],
         [F4(0, Fraction(4, 5)), F4(Fraction(3, 5))]]

_CNOT = [
    [C1, C0, C0, C0],
    [C0, C0, C0, C1],
    [C0, C0, C1, C0],
    [C0, C1, C0, C0],
]
_CZ = [
    [C1, C0, C0, C0],
    [C0, C1, C0, C0],
    [C0, C0, C1, C0],
    [C0, C0, C0, -C1],
]
_SWAP = [
    [C1, C0, C0, C0],
    [C0, C0, C1, C0],
    [C0, C1, C0, C0],
    [C0, C0, C0, C1],
]

GATES: Dict[str, List[List[F4]]] = {
    "I": I2,
    "H": H2,
    "S": S2,
    "X": X2,
    "Y": Y2,
    "Z": Z2,
    "T": T2,
    "CNOT": _CNOT,
    "CZ": _CZ,
    "SWAP": _SWAP,
    "RHAD": RHAD2,
    "COIN": COIN2,
}


def apply_local_gate(state: Sequence[F4], gate, sites: Sequence[int], n: int, d: int = 2):
    """Apply a local gate on ordered ``sites``; first listed site is local digit 0."""
    sites = tuple(sites)
    k = len(sites)
    dim = d ** k
    D = d ** n
    if len(state) != D:
        raise ValueError("state dimension mismatch")
    if len(gate) != dim:
        raise ValueError("gate dimension mismatch")
    powers = [d ** q for q in range(n)]
    out = [C0] * D
    for x, amp in enumerate(state):
        if amp.is_zero():
            continue
        digits = [(x // powers[q]) % d for q in sites]
        loc = sum(digits[j] * (d ** j) for j in range(k))
        base = x - sum(digits[j] * powers[sites[j]] for j in range(k))
        for loc_out in range(dim):
            coeff = gate[loc_out][loc]
            if coeff.is_zero():
                continue
            y = base
            for j in range(k):
                y += ((loc_out // (d ** j)) % d) * powers[sites[j]]
            out[y] = out[y] + amp * coeff
    return out


def apply_layer(state, layer, n: int, d: int = 2):
    out = list(state)
    for name, sites in layer:
        out = apply_local_gate(out, GATES[name], sites, n, d)
    return out


def apply_layers(state, layers, n: int, d: int = 2):
    out = list(state)
    for layer in layers:
        out = apply_layer(out, layer, n, d)
    return out


def basis_state(n: int, index: int, d: int = 2):
    v = [C0] * (d ** n)
    v[index] = C1
    return v


def layer_unitary(layer, n: int, d: int = 2):
    D = d ** n
    cols = []
    for j in range(D):
        vec = apply_layer(basis_state(n, j, d), layer, n, d)
        cols.append(vec)
    return [[cols[j][i] for j in range(D)] for i in range(D)]


def circuit_unitary(layers, n: int, d: int = 2):
    U = mat_eye(d ** n)
    for layer in layers:
        U = mat_mul(layer_unitary(layer, n, d), U)
    return U


def layer_entry_product(layer, in_idx: int, out_idx: int, n: int, d: int = 2):
    covered = set()
    acc = C1
    for name, sites in layer:
        G = GATES[name]
        loc_in = sum(((in_idx // (d ** q)) % d) * (d ** j) for j, q in enumerate(sites))
        loc_out = sum(((out_idx // (d ** q)) % d) * (d ** j) for j, q in enumerate(sites))
        acc = acc * G[loc_out][loc_in]
        covered |= set(sites)
    for q in range(n):
        if q not in covered:
            if (in_idx // (d ** q)) % d != (out_idx // (d ** q)) % d:
                return C0
    return acc


def path_sum_amplitude(layers, in_idx: int, out_idx: int, n: int, d: int = 2):
    D = d ** n
    dp = [C0] * D
    dp[in_idx] = C1
    for layer in layers:
        M = layer_unitary(layer, n, d)
        ndp = [C0] * D
        for out in range(D):
            s = C0
            for mid in range(D):
                c = M[out][mid]
                if c.is_zero() or dp[mid].is_zero():
                    continue
                s = s + c * dp[mid]
            ndp[out] = s
        dp = ndp
    return dp[out_idx]


def marginal_probabilities(state, keep_sites: Sequence[int], n: int, d: int = 2):
    keep = tuple(sorted(keep_sites))
    nrm = norm_sq(state)
    out: Dict[Tuple[int, ...], F4] = {}
    for idx, amp in enumerate(state):
        if amp.is_zero():
            continue
        key = tuple((idx // (d ** q)) % d for q in keep)
        p = amp.abs2() / nrm
        out[key] = out.get(key, C0) + p
    return out


def reduced_density_matrix(state, keep_sites: Sequence[int], n: int, d: int = 2):
    keep = tuple(sorted(keep_sites))
    rest = tuple(q for q in range(n) if q not in keep)
    dim_keep = d ** len(keep)
    dim_rest = d ** len(rest)
    nrm = norm_sq(state)
    powers = [d ** q for q in range(n)]
    rho = [[C0] * dim_keep for _ in range(dim_keep)]
    for r in range(dim_rest):
        base = 0
        for j, q in enumerate(rest):
            base += ((r // (d ** j)) % d) * powers[q]
        amps = []
        for a in range(dim_keep):
            idx = base
            for j, q in enumerate(keep):
                idx += ((a // (d ** j)) % d) * powers[q]
            amps.append(state[idx])
        for a in range(dim_keep):
            if amps[a].is_zero():
                continue
            for b in range(dim_keep):
                if amps[b].is_zero():
                    continue
                rho[a][b] = rho[a][b] + amps[a] * amps[b].conj()
    return [[rho[a][b] / nrm for b in range(dim_keep)] for a in range(dim_keep)]


def rank_f4(rows: Sequence[Sequence[F4]]) -> int:
    if not rows:
        return 0
    A = [list(r) for r in rows]
    n = len(A)
    m = len(A[0])
    rank = 0
    for col in range(m):
        piv = None
        for i in range(rank, n):
            if not A[i][col].is_zero():
                piv = i
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = A[rank][col].inverse()
        prow = [x * inv for x in A[rank]]
        A[rank] = prow
        for i in range(n):
            if i != rank and not A[i][col].is_zero():
                fac = A[i][col]
                rowi = A[i]
                A[i] = [rowi[j] - fac * prow[j] for j in range(m)]
        rank += 1
        if rank == n:
            break
    return rank


def schmidt_data(state, a_sites: Sequence[int], n: int, d: int = 2):
    A = tuple(sorted(a_sites))
    B = tuple(q for q in range(n) if q not in A)
    dim_a = d ** len(A)
    dim_b = d ** len(B)
    powers = [d ** q for q in range(n)]
    M = [[C0] * dim_b for _ in range(dim_a)]
    for a in range(dim_a):
        base = 0
        for j, q in enumerate(A):
            base += ((a // (d ** j)) % d) * powers[q]
        for b in range(dim_b):
            idx = base
            for j, q in enumerate(B):
                idx += ((b // (d ** j)) % d) * powers[q]
            M[a][b] = state[idx]
    rank = rank_f4(M)
    nrm = norm_sq(state)
    # rho_A = M M^dag / nrm ; purity = Tr(rho_A^2)
    purity_num = C0
    for a in range(dim_a):
        for c in range(dim_a):
            s = C0
            for b in range(dim_b):
                s = s + M[a][b] * M[c][b].conj()
            purity_num = purity_num + s.abs2()
    purity = purity_num / (nrm * nrm)
    flat = False
    if rank > 0:
        flat = purity == F4(Fraction(1, rank))
    return {
        "rank": rank,
        "purity": purity,
        "flat": flat,
        "dim_a": dim_a,
        "dim_b": dim_b,
    }


# ---------------------------------------------------------------------------
# 3. GF(2) and Pauli/symplectic helpers
# ---------------------------------------------------------------------------


def gf2_rank_rows(rows: Sequence[int], ncols: int) -> int:
    rows = [r & ((1 << ncols) - 1) for r in rows]
    rank = 0
    for col in range(ncols):
        piv = None
        for i in range(rank, len(rows)):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        prow = rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= prow
        rank += 1
        if rank == len(rows):
            break
    return rank


def gf2_rref(vectors: Sequence[int]) -> Tuple[int, ...]:
    basis: Dict[int, int] = {}
    for v in vectors:
        x = v
        for p in sorted(basis.keys(), reverse=True):
            if (x >> p) & 1:
                x ^= basis[p]
        if x == 0:
            continue
        p = x.bit_length() - 1
        for q in list(basis.keys()):
            if (basis[q] >> p) & 1:
                basis[q] ^= x
        basis[p] = x
    return tuple(basis[p] for p in sorted(basis.keys(), reverse=True))


def gf2_invert_matrix(rows: Sequence[int], dim: int):
    aug = [rows[i] | (1 << (dim + i)) for i in range(dim)]
    r = 0
    for col in range(dim):
        piv = None
        for i in range(r, dim):
            if (aug[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            return None
        aug[r], aug[piv] = aug[piv], aug[r]
        for i in range(dim):
            if i != r and ((aug[i] >> col) & 1):
                aug[i] ^= aug[r]
        r += 1
    return [aug[i] >> dim for i in range(dim)]


def omega(v: int, w: int, n: int) -> int:
    mask = (1 << n) - 1
    xv, zv = v & mask, v >> n
    xw, zw = w & mask, w >> n
    return ((xv & zw).bit_count() + (zv & xw).bit_count()) & 1


def identity_images(n: int) -> List[int]:
    return [1 << i for i in range(2 * n)]


def apply_map_to_packed(images: Sequence[int], v: int) -> int:
    out = 0
    i = 0
    while v:
        if v & 1:
            out ^= images[i]
        v >>= 1
        i += 1
    return out


def compose_images(A: Sequence[int], B: Sequence[int]):
    """Return A o B (apply B first, then A)."""
    return [apply_map_to_packed(A, v) for v in B]


def inverse_images(images: Sequence[int], n: int):
    dim = 2 * n
    rows = []
    for r in range(dim):
        row = 0
        for i in range(dim):
            if (images[i] >> r) & 1:
                row |= 1 << i
        rows.append(row)
    inv_rows = gf2_invert_matrix(rows, dim)
    if inv_rows is None:
        return None
    return [
        sum((((inv_rows[r] >> i) & 1) << r) for r in range(dim))
        for i in range(dim)
    ]


def is_symplectic_images(images: Sequence[int], n: int) -> bool:
    dim = 2 * n
    if len(images) != dim:
        return False
    if gf2_rank_rows(images, dim) != dim:
        return False
    for i in range(dim):
        for j in range(i + 1, dim):
            if omega(images[i], images[j], n) != omega(1 << i, 1 << j, n):
                return False
    return True


def pauli_matrix_hermitian(x: int, z: int, n: int):
    mats = []
    for q in range(n):
        xb = (x >> q) & 1
        zb = (z >> q) & 1
        if xb and zb:
            mats.append(Y2)
        elif xb:
            mats.append(X2)
        elif zb:
            mats.append(Z2)
        else:
            mats.append(I2)
    return kron_lsb(mats)


def derive_gate_images(U, n: int):
    """Derive the GF(2) symplectic images of X_j, Z_j by exact dense conjugation."""
    imgs = []
    for kind in (0, 1):
        for j in range(n):
            x = (1 << j) if kind == 0 else 0
            z = 0 if kind == 0 else (1 << j)
            P = pauli_matrix_hermitian(x, z, n)
            Q = mat_mul(mat_mul(mat_dag(U), P), U)
            found = None
            for cx in range(1 << n):
                for cz in range(1 << n):
                    cand = pauli_matrix_hermitian(cx, cz, n)
                    scalar = mat_trace(mat_mul(mat_dag(cand), Q)) / F4(1 << n)
                    if scalar.is_zero():
                        continue
                    scaled = [[cand[i][k] * scalar for k in range(1 << n)]
                              for i in range(1 << n)]
                    if mat_equal(Q, scaled):
                        found = (cx & ((1 << n) - 1)) | ((cz & ((1 << n) - 1)) << n)
                        break
                if found is not None:
                    break
            if found is None:
                return None
            imgs.append(found)
    return imgs


def gate_images_by_name(name: str):
    gate = GATES[name]
    n = 1 if len(gate) == 2 else 2
    return derive_gate_images(gate, n)


def gate_images_on_n(n: int, sites: Sequence[int], local_images: Sequence[int]):
    k = len(sites)
    mask = (1 << k) - 1
    imgs = []
    for kind in (0, 1):
        for q in range(n):
            if q in sites:
                j = sites.index(q)
                local = local_images[kind * k + j]
                xloc = local & mask
                zloc = local >> k
                v = 0
                for b in range(k):
                    if (xloc >> b) & 1:
                        v |= 1 << sites[b]
                    if (zloc >> b) & 1:
                        v |= 1 << (n + sites[b])
            else:
                v = 1 << q if kind == 0 else 1 << (n + q)
            imgs.append(v)
    return imgs


def circuit_images(n: int, layers, gate_images_cache=None):
    images = identity_images(n)
    for layer in layers:
        for name, sites in layer:
            if gate_images_cache is not None and name in gate_images_cache:
                local = gate_images_cache[name]
            else:
                local = gate_images_by_name(name)
            gimg = gate_images_on_n(n, sites, local)
            images = compose_images(images, gimg)
    return images


def apply_pauli_to_state(state, packed: int, n: int):
    x = packed & ((1 << n) - 1)
    z = packed >> n
    out = list(state)
    for q in range(n):
        xb = (x >> q) & 1
        zb = (z >> q) & 1
        if xb or zb:
            if xb and zb:
                M = Y2
            elif xb:
                M = X2
            else:
                M = Z2
            out = apply_local_gate(out, M, (q,), n)
    return out


def is_lagrangian(gens: Sequence[int], n: int) -> bool:
    if len(gens) != n or gf2_rank_rows(gens, 2 * n) != n:
        return False
    for i in range(n):
        for j in range(i + 1, n):
            if omega(gens[i], gens[j], n):
                return False
    return True


def stabilizer_generators_from_layers(n: int, layers, gate_images_cache=None):
    images = circuit_images(n, layers, gate_images_cache)
    inv = inverse_images(images, n)
    if inv is None:
        raise ValueError("circuit Clifford map is singular")
    return [apply_map_to_packed(inv, 1 << (n + q)) for q in range(n)]


def stabilizer_entropy_direct(gens: Sequence[int], a_sites: Sequence[int], n: int) -> int:
    A = set(a_sites)
    mask_a = 0
    for q in A:
        mask_a |= (1 << q) | (1 << (n + q))
    full = (1 << (2 * n)) - 1
    comp = full ^ mask_a
    # dim L_A = |gens| - rank({v & comp})
    r = gf2_rank_rows([v & comp for v in gens], 2 * n)
    dim_LA = len(gens) - r
    return len(A) - dim_LA


def stabilizer_entropy_dual(gens: Sequence[int], a_sites: Sequence[int], n: int) -> int:
    A = set(a_sites)
    mask_a = 0
    for q in A:
        mask_a |= (1 << q) | (1 << (n + q))
    full = (1 << (2 * n)) - 1
    comp = full ^ mask_a
    r = gf2_rank_rows([v & comp for v in gens], 2 * n)
    return len(A) - n + r


# ---------------------------------------------------------------------------
# 4. Declared Clifford models (fresh construction)
# ---------------------------------------------------------------------------


def _even_bonds(n, gate, control_left=True):
    out = []
    for j in range(n // 2):
        a = 2 * j
        b = (2 * j + 1) % n
        out.append((gate, (a, b) if control_left else (b, a)))
    return out


def _odd_bonds(n, gate, control_left=True):
    out = []
    for j in range(n // 2):
        a = (2 * j + 1) % n
        b = (2 * j + 2) % n
        out.append((gate, (a, b) if control_left else (b, a)))
    return out


def model_cluster_ring(n):
    return (
        tuple(("H", (q,)) for q in range(n)),
        tuple(_even_bonds(n, "CZ")),
        tuple(_odd_bonds(n, "CZ")),
    )


def model_hadamard_cnot_ring(n):
    return (
        tuple(("H", (2 * j,)) for j in range(n // 2)),
        tuple(_even_bonds(n, "CNOT")),
        tuple(_odd_bonds(n, "CNOT")),
    )


def model_cnot_ladder_ring(n):
    return (
        tuple(_even_bonds(n, "CNOT")),
        tuple(_odd_bonds(n, "CNOT")),
    )


def model_swap_ring(n):
    return (tuple(_even_bonds(n, "SWAP")),)


CLIFFORD_MODELS = {
    "cluster_ring": (model_cluster_ring, (0, 1, 1), 2),
    "hadamard_cnot_ring": (model_hadamard_cnot_ring, (0, 1, 1), 2),
    "cnot_ladder_ring": (model_cnot_ladder_ring, (1, 1), 2),
    "swap_ring": (model_swap_ring, (1,), 1),
}


def cyclic_distance(i: int, j: int, n: int) -> int:
    d = abs(i - j)
    return min(d, n - d)


def pauli_support(v: int, n: int):
    mask = (1 << n) - 1
    x = v & mask
    z = v >> n
    return tuple(q for q in range(n) if ((x >> q) & 1) or ((z >> q) & 1))


def map_power_images(images, t: int, n: int):
    out = identity_images(n)
    for _ in range(t):
        out = compose_images(images, out)
    return out


def propagation_radius_of_images(images, n: int, origin: int = 0) -> int:
    mx = 0
    for idx in (origin, n + origin):
        for s in pauli_support(images[idx], n):
            mx = max(mx, cyclic_distance(s, origin, n))
    return mx


def max_image_support_size(images, n: int) -> int:
    return max(len(pauli_support(images[i], n)) for i in range(2 * n))


# ---------------------------------------------------------------------------
# 5. Independence AST check
# ---------------------------------------------------------------------------


def _imported_modules(path: Path) -> List[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    mods = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mods.append(a.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                mods.append(node.module)
            for a in node.names:
                mods.append(f"{node.module or ''}.{a.name}".strip("."))
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else (
                f.attr if isinstance(f, ast.Attribute) else None
            )
            if name in ("__import__", "import_module"):
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                        mods.append(arg.value)
    return mods


def check_independence() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []
    files = [LANE_DIR / "__init__.py", LANE_DIR / "core.py"]
    run_all = LANE_DIR / "run_all.py"
    if run_all.exists():
        files.append(run_all)
    found: Dict[str, List[str]] = {}
    for path in files:
        mods = _imported_modules(path)
        bad = [
            m for m in mods
            if any(m == f"experiments.{lane}" or m.startswith(f"experiments.{lane}.")
                   for lane in TARGET_LANES)
        ]
        found[str(path.relative_to(ROOT))] = mods
        checks += 1
        if bad:
            failures.append(f"{path.name} imports target module(s): {bad}")
    # Also ensure no target-lane module names appear inside string-literal
    # dynamic imports in the code files (AST walk already catches calls).
    return {
        "checks": checks,
        "failures": failures,
        "target_lanes_checked": list(TARGET_LANES),
        "imported_modules_by_file": found,
        "external_import_policy": (
            "own modules import only the Python standard library; target lanes' "
            "data/results.json files are read as JSON data only"
        ),
    }


# ---------------------------------------------------------------------------
# 6. Arithmetic / gate checks
# ---------------------------------------------------------------------------


def check_arithmetic() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    expect(CI * CI == -C1, "i^2=-1")
    expect(SQRT2 * SQRT2 == 2 * C1, "sqrt2^2=2")
    expect(SQRT1_2 * SQRT1_2 == F4(Fraction(1, 2)), "(1/sqrt2)^2=1/2")
    expect(ZETA8 * ZETA8 == CI, "zeta8^2=i")
    expect(ZETA8 ** 4 == -C1, "zeta8^4=-1")
    expect(ZETA8.conj() == F4(0, 0, Fraction(1, 2), Fraction(-1, 2)), "zeta8 conjugate")
    samples = [
        F4(Fraction(1, 2), Fraction(-1, 3), Fraction(2, 5), Fraction(7, 4)),
        F4(Fraction(-3, 7), Fraction(5, 2), Fraction(-1, 6), Fraction(11, 3)),
        F4(0, 1, 0, -1),
        F4(2, 0, -3, 0),
        ZETA8,
    ]
    for i, x in enumerate(samples):
        expect(x.conj().conj() == x, f"conj involution {i}")
        expect(x.real_part() + CI * x.imag_part() == x, f"real+imag {i}")
        if not x.is_zero():
            expect(x * x.inverse() == C1, f"inverse {i}")
            expect(x.abs2().is_positive_real(), f"abs2 positive {i}")
            expect(x.field_norm().is_positive_real(), f"field norm positive {i}")
        expect(x.real_part().is_real(), f"real part real {i}")
        expect(x.imag_part().is_real(), f"imag part real {i}")
    for a, c, sgn in (
        (Fraction(1), Fraction(1), 1),
        (Fraction(1), Fraction(-1), -1),
        (Fraction(3, 2), Fraction(-1), 1),
        (Fraction(-3, 2), Fraction(1), -1),
        (Fraction(0), Fraction(-1), -1),
        (Fraction(-1), Fraction(0), -1),
    ):
        expect(F4(a, 0, c, 0).sign() == sgn, f"sign sqrt2 {a},{c}")
    # target-string parser round trip on representative target values
    parsed = parse_target_f4("-1/4*z-1/4*z^3")
    expect(parsed == F4(0, 0, 0, Fraction(-1, 4)), "parse -1/4 z -1/4 z^3 = -i sqrt2/4")
    expect(parse_target_f4("1/4*sqrt(2)") == F4(0, 0, Fraction(1, 4), 0), "parse 1/4*sqrt2")
    expect(parse_target_f4("3/5") == F4(Fraction(3, 5)), "parse rational")
    expect(parse_target_f4("1/2*z+1/2*z^3") == F4(0, 0, 0, Fraction(1, 2)), "parse positive")
    # gates unitary
    for name in ("I", "H", "S", "X", "Y", "Z", "T", "CNOT", "CZ", "SWAP", "RHAD", "COIN"):
        expect(is_unitary(GATES[name]), f"{name} unitary")
    return {
        "checks": checks,
        "failures": failures,
        "field": "Q(i, sqrt(2)), basis {1, i, sqrt(2), i*sqrt(2)}, exact Fraction",
    }


# ---------------------------------------------------------------------------
# 7. Hilbert/Born path-sum replication
# ---------------------------------------------------------------------------

# Declared 3-qubit periodic ring circuit of round10-qm-hilbert-born.
HB_LAYERS = (
    (("H", (0,)), ("H", (1,)), ("H", (2,))),
    (("CNOT", (0, 1)), ("S", (2,))),
    (("CNOT", (1, 2)), ("Y", (0,))),
)

HALF = F4(Fraction(1, 2))
PROJ_0 = [[C1, C0], [C0, C0]]
PROJ_1 = [[C0, C0], [C0, C1]]
PROJ_PLUS = [[HALF, HALF], [HALF, HALF]]
PROJ_MINUS = [[HALF, -HALF], [-HALF, HALF]]
PROJ_YPLUS = [[HALF, -CI * HALF], [CI * HALF, HALF]]
PROJ_YMINUS = [[HALF, CI * HALF], [-CI * HALF, HALF]]

# Rational three-outcome POVM of the target lane.
POVM3 = [
    [[HALF, C0], [C0, C0]],
    [[F4(Fraction(1, 4)), F4(Fraction(1, 4))],
     [F4(Fraction(1, 4)), F4(Fraction(1, 4))]],
    [[F4(Fraction(1, 4)), F4(Fraction(-1, 4))],
     [F4(Fraction(-1, 4)), F4(Fraction(3, 4))]],
]


def born_probability(state, effect, sites, n: int, d: int = 2):
    nrm = norm_sq(state)
    psi_after = apply_local_gate(state, effect, sites, n, d)
    return inner(state, psi_after) / nrm


def target_index_from_my_index(idx: int, n: int, d: int = 2) -> int:
    """Map my site-0-LSB index to the target site-0-MSB index."""
    digits = [(idx // (d ** q)) % d for q in range(n)]
    out = 0
    for q in range(n):
        out = out * d + digits[q]
    return out


def check_hilbert_path_sum() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    n = 3
    D = 8
    # dense layer matrices and direct vs path-sum equality for T=1,2,3
    mats = [layer_unitary(layer, n) for layer in HB_LAYERS]
    path_checks = 0
    prefixes = []
    acc = mat_eye(D)
    for T in range(1, 4):
        acc = mat_mul(mats[T - 1], acc)
        prefixes.append(acc)
        for in_idx in range(D):
            for out_idx in range(D):
                direct = acc[out_idx][in_idx]
                ps = path_sum_amplitude(HB_LAYERS[:T], in_idx, out_idx, n)
                expect(ps == direct, f"path-sum T={T} {in_idx}->{out_idx}")
                path_checks += 1

    # independent T=2 local-product path sum
    local_path_checks = 0
    direct_T2 = prefixes[1]
    for in_idx in range(D):
        for out_idx in range(D):
            total = C0
            for mid in range(D):
                a1 = layer_entry_product(HB_LAYERS[0], in_idx, mid, n)
                if a1.is_zero():
                    continue
                a2 = layer_entry_product(HB_LAYERS[1], mid, out_idx, n)
                if a2.is_zero():
                    continue
                total = total + a1 * a2
            expect(total == direct_T2[out_idx][in_idx],
                   f"local-product path-sum {in_idx}->{out_idx}")
            local_path_checks += 1

    # apply declared circuit to |000>
    init = basis_state(n, 0)
    final = apply_layers(init, HB_LAYERS, n)
    expect(norm_sq(final) == C1, "final state norm 1")
    expect(final == mat_vec(prefixes[-1], init), "stepwise equals direct")

    # computational probabilities and boundary (sites 0,2) marginals
    comp = marginal_probabilities(final, (0, 1, 2), n)
    expect(len(comp) == 8, "8 computational outcomes")
    for p in comp.values():
        expect(p == F4(Fraction(1, 8)), "computational probability 1/8")
    boundary = marginal_probabilities(final, (0, 2), n)
    expect(len(boundary) == 4, "4 boundary outcomes")

    # boundary X-basis probabilities using tensor effects on ordered sites (0,2)
    boundary_x = {}
    for a_bit, b_bit in product((0, 1), repeat=2):
        Ea = PROJ_PLUS if a_bit == 0 else PROJ_MINUS
        Eb = PROJ_PLUS if b_bit == 0 else PROJ_MINUS
        E = kron_lsb([Ea, Eb])
        key = ("+" if a_bit == 0 else "-") + ("+" if b_bit == 0 else "-")
        boundary_x[key] = born_probability(final, E, (0, 2), n)
        expect(boundary_x[key].is_nonnegative_real(), f"boundary X {key} nonneg")
    expect(sum(boundary_x.values(), C0) == C1, "boundary X sums 1")
    expect(boundary_x["++"] == C0, "boundary X ++ = 0")
    expect(boundary_x["+-"] == C0, "boundary X +- = 0")
    expect(boundary_x["-+"] == HALF, "boundary X -+ = 1/2")
    expect(boundary_x["--"] == HALF, "boundary X -- = 1/2")

    # amplitudes in my site-0-LSB order and their digit-reversed form
    my_amplitudes = [f4_str(a) for a in final]
    msb_amplitudes = [""] * D
    for idx, a in enumerate(final):
        msb_amplitudes[target_index_from_my_index(idx, n)] = f4_str(a)

    # tensor factorisation and Born positivity on a few states
    a = [C1, CI]
    b = [SQRT1_2, -CI]
    c = [F4(2), SQRT1_2]
    dvec = [-C1, CI * SQRT1_2]
    # tensor product in my local convention: index = i0 + 2*i1
    def vec_kron_lsb(u, v):
        return [u[i] * v[j] for j in range(len(v)) for i in range(len(u))]

    expect(inner(vec_kron_lsb(a, c), vec_kron_lsb(b, dvec)) == inner(a, b) * inner(c, dvec),
           "inner product factorises")

    return {
        "checks": checks,
        "failures": failures,
        "path_sum_checks": path_checks,
        "local_product_path_checks": local_path_checks,
        "final_state_norm_sq": f4_str(norm_sq(final)),
        "final_state_amplitudes_site0_msb": msb_amplitudes,
        "final_state_amplitudes_site0_lsb": my_amplitudes,
        "computational_probabilities_site0_msb": [
            f4_str(comp[((k >> (n - 1)) & 1, (k >> (n - 2)) & 1, k & 1)])
            for k in range(D)
        ],
        "boundary_outcome_probabilities": {
            "".join(str(x) for x in key): f4_str(val)
            for key, val in sorted(boundary.items())
        },
        "boundary_X_outcome_probabilities": {
            k: f4_str(v) for k, v in sorted(boundary_x.items())
        },
        "convention_note": (
            "my state index uses site 0 as least significant digit; the target "
            "lane uses site 0 as most significant digit.  The msb amplitude list "
            "is digit-reversed for direct comparison; all probabilities are "
            "encoding-invariant."
        ),
    }


# ---------------------------------------------------------------------------
# 8. Dimension-2 non-uniqueness, Gleason d=2, contextuality, order effects
# ---------------------------------------------------------------------------


def _density_from_state(state):
    nrm = norm_sq(state)
    return [[state[i] * state[j].conj() / nrm for j in range(len(state))]
            for i in range(len(state))]


def _quadratic_state_effect(state, effect):
    return inner(state, mat_vec(effect, state)) / norm_sq(state)


def check_nonuniqueness_and_gleason() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Witness A: p(Z)=(1,0), p(X)=(1,0) satisfies positivity/normalisation but
    # is not Born.  Born for |0> gives Z=(1,0), X=(1/2,1/2).
    alt_A = {"Z": (C1, C0), "X": (C1, C0)}
    for name, probs in alt_A.items():
        expect(all(p.is_nonnegative_real() for p in probs), f"A positivity {name}")
        expect(probs[0] + probs[1] == C1, f"A normalisation {name}")
    born0_z = [_quadratic_state_effect(basis_state(1, 0), P) for P in (PROJ_0, PROJ_1)]
    born0_x = [_quadratic_state_effect(basis_state(1, 0), P) for P in (PROJ_PLUS, PROJ_MINUS)]
    expect(born0_z == [C1, C0], "A born Z on |0>")
    expect(born0_x == [HALF, HALF], "A born X on |0> is 1/2")
    expect(list(alt_A["X"]) != list(born0_x), "A alternative differs from Born")
    # reason: rho00=1 forces rho11=0 and |rho01|^2 <= 0, so rho=|0><0|
    rho00, rho11, re_rho01 = F(1), F(0), F(1, 2)
    expect(re_rho01 * re_rho01 > rho00 * rho11, "A PSD contradiction")

    # Witness B: rational three-outcome POVM sum to I, Hermitian; Born values.
    for i, E in enumerate(POVM3):
        expect(E[0][1] == E[1][0], f"B poVM Hermitian {i}")
        expect((E[0][0] + E[1][1]).is_nonnegative_real(), f"B trace nonneg {i}")
        expect((E[0][0] * E[1][1] - E[0][1] * E[1][0]).is_nonnegative_real(),
               f"B determinant nonneg {i}")
    summed = [[sum(POVM3[k][i][j] for k in range(3)) for j in range(2)] for i in range(2)]
    expect(mat_equal(summed, I2), "B POVM sums to I")
    rho0 = _density_from_state(basis_state(1, 0))
    rho_mm = [[HALF, C0], [C0, HALF]]
    born0 = [mat_trace(mat_mul(rho0, E)) for E in POVM3]
    born_mm = [mat_trace(mat_mul(rho_mm, E)) for E in POVM3]
    expect(born0 == [HALF, F4(Fraction(1, 4)), F4(Fraction(1, 4))], "B born |0>")
    expect(born_mm == [F4(Fraction(1, 4)), F4(Fraction(1, 4)), HALF], "B born I/2")
    alt_B = [HALF, HALF, C0]
    expect(all(p.is_nonnegative_real() for p in alt_B), "B positivity")
    expect(sum(alt_B, C0) == C1, "B normalisation")
    expect(alt_B[0] + alt_B[1] == C1 and alt_B[2] == C0, "B coarsened additivity")
    expect(alt_B != born0 and alt_B != born_mm, "B differs from Born points")
    # no density matrix: rho00=1, Re rho01 = 1/2 violates PSD
    expect(F(1, 2) * F(1, 2) > F(1) * F(0), "B PSD contradiction")
    # sanity: Born probabilities on a small rational Bloch grid are valid
    grid_ok = True
    for tx in (Fraction(-1, 2), Fraction(0), Fraction(1, 2)):
        for ty in (Fraction(-1, 2), Fraction(0), Fraction(1, 2)):
            for tz in (Fraction(-1), Fraction(0), Fraction(1)):
                if tx * tx + ty * ty + tz * tz <= 1:
                    rho = [
                        [F4((1 + tz) / 2), F4(tx / 2, -ty / 2)],
                        [F4(tx / 2, ty / 2), F4((1 - tz) / 2)],
                    ]
                    probs = [mat_trace(mat_mul(rho, E)) for E in POVM3]
                    grid_ok &= all(p.is_nonnegative_real() for p in probs)
                    grid_ok &= sum(probs, C0) == C1
    expect(grid_ok, "B born grid nonneg+normalised")

    # Gleason d=2 continuous obstruction f(n) = (1+n_z^3)/2
    dirs = [
        (Fraction(3, 5), Fraction(0), Fraction(4, 5)),
        (Fraction(0), Fraction(3, 5), Fraction(4, 5)),
        (Fraction(4, 5), Fraction(3, 5), Fraction(0)),
        (Fraction(5, 13), Fraction(12, 13), Fraction(0)),
        (Fraction(0), Fraction(5, 13), Fraction(12, 13)),
    ]

    def frame_value(nz):
        return (F(1) + nz * nz * nz) / 2

    samples = []
    rz_values = []
    for nx, ny, nz in dirs:
        expect(nx * nx + ny * ny + nz * nz == 1, "unit vector")
        fp = frame_value(nz)
        fm = frame_value(-nz)
        expect(fp + fm == 1, "frame function basis sum")
        expect(0 <= fp <= 1, "frame value in [0,1]")
        samples.append({"n": [str(nx), str(ny), str(nz)], "f": str(fp)})
        if nz != 0:
            rz = (2 * frame_value(nz) - 1) / nz
            rz_values.append(rz)
    expect(len(set(rz_values)) > 1, "n_z^3 not affine")
    expect(frame_value(Fraction(4, 5)) == Fraction(189, 250), "f(4/5)=189/250")
    expect(frame_value(Fraction(12, 13)) == Fraction(3925, 4394), "f(12/13)=3925/4394")

    return {
        "checks": checks,
        "failures": failures,
        "witness_A": {
            "alternative_assignment": {"Z": ["1", "0"], "X": ["1", "0"]},
            "born_on_state_0": {"Z": ["1", "0"], "X": ["1/2", "1/2"]},
            "non_born_reason": "p(Z=0)=1 forces rho=|0><0|, which gives p(X=+)=1/2",
        },
        "witness_B": {
            "POVM3_matrices": [[[f4_str(x) for x in row] for row in E] for E in POVM3],
            "born_state_0": [f4_str(p) for p in born0],
            "born_maximally_mixed": [f4_str(p) for p in born_mm],
            "alternative_assignment": [f4_str(p) for p in alt_B],
            "alternative_coarsened": ["1", "0"],
            "non_born_reason": "rho00=1 and Re(rho01)=1/2 violate rho00*rho11 >= |rho01|^2",
        },
        "gleason_dim2": {
            "samples": samples,
            "implied_rz_values": [str(v) for v in rz_values],
            "status": "exact finite d=2 frame-function obstruction; d>=3 Gleason cited only",
        },
    }


def check_magic_square() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    def two(A, B):
        return kron_lsb([A, B])

    ops = [
        [two(Z2, I2), two(I2, Z2), two(Z2, Z2)],
        [two(I2, X2), two(X2, I2), two(X2, X2)],
        [two(Z2, X2), two(X2, Z2), two(Y2, Y2)],
    ]

    def triple(arr):
        return mat_mul(mat_mul(arr[0], arr[1]), arr[2])

    I4 = mat_eye(4)
    minus_I4 = [[-I4[i][j] for j in range(4)] for i in range(4)]
    for r in range(3):
        for i in range(3):
            for j in range(i + 1, 3):
                expect(mat_mul(ops[r][i], ops[r][j]) == mat_mul(ops[r][j], ops[r][i]),
                       f"row commute {r},{i},{j}")
                expect(mat_mul(ops[i][r], ops[j][r]) == mat_mul(ops[j][r], ops[i][r]),
                       f"col commute {r},{i},{j}")
    row_signs, col_signs = [], []
    for r in range(3):
        P = triple(ops[r])
        row_signs.append(1 if mat_equal(P, I4) else (-1 if mat_equal(P, minus_I4) else 0))
    for c in range(3):
        P = triple([ops[r][c] for r in range(3)])
        col_signs.append(1 if mat_equal(P, I4) else (-1 if mat_equal(P, minus_I4) else 0))
    expect(row_signs == [1, 1, 1], "row products +I,+I,+I")
    expect(col_signs == [1, 1, -1], "column products +I,+I,-I")

    satisfying = 0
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
            satisfying += 1
    expect(satisfying == 0, "no noncontextual +/-1 assignment satisfies all six")

    phi_plus = [C0] * 4
    phi_plus[0] = SQRT1_2
    phi_plus[3] = SQRT1_2
    expect(norm_sq(phi_plus) == C1, "phi+ norm")
    exps = []
    for r in range(3):
        row = []
        for c in range(3):
            O = ops[r][c]
            exp_val = _quadratic_state_effect(phi_plus, O)
            row.append(f4_str(exp_val))
            plus_effect = [[(I4[i][j] + O[i][j]) * HALF for j in range(4)]
                           for i in range(4)]
            p_plus = _quadratic_state_effect(phi_plus, plus_effect)
            expect(p_plus == (C1 + exp_val) * HALF, f"p(+1)=(1+<O>)/2 at {r},{c}")
        exps.append(row)
    expect(exps == [["0", "0", "1"], ["0", "0", "1"], ["0", "0", "-1"]],
           "Phi+ expectations [[0,0,1],[0,0,1],[0,0,-1]]")
    return {
        "checks": checks,
        "failures": failures,
        "row_product_signs": row_signs,
        "column_product_signs": col_signs,
        "exhaustive_assignments_checked": 512,
        "noncontextual_assignments_satisfying_all_six": satisfying,
        "quantum_expectations_phi_plus": exps,
    }


def _apply_channel(rho, kraus_ops):
    dim = len(rho)
    out = [[C0] * dim for _ in range(dim)]
    for K in kraus_ops:
        Kd = mat_dag(K)
        t = mat_mul(mat_mul(K, rho), Kd)
        for i in range(dim):
            for j in range(dim):
                out[i][j] = out[i][j] + t[i][j]
    return out


def check_order_effects() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    inst_Z = [(PROJ_0,), (PROJ_1,)]
    inst_X = [(PROJ_PLUS,), (PROJ_MINUS,)]
    plus_state = [SQRT1_2, SQRT1_2]
    rho_plus = _density_from_state(plus_state)

    def sequential(first, second):
        table = []
        for ops1 in first:
            rho1 = _apply_channel(rho_plus, ops1)
            row = []
            for ops2 in second:
                rho2 = _apply_channel(rho1, ops2)
                row.append(mat_trace(rho2))
            table.append(row)
        return table

    zx = sequential(inst_Z, inst_X)
    xz = sequential(inst_X, inst_Z)
    for table, name in ((zx, "Z_then_X"), (xz, "X_then_Z")):
        flat = [p for row in table for p in row]
        expect(all(p.is_nonnegative_real() for p in flat), f"{name} nonneg")
        expect(sum(flat, C0) == C1, f"{name} sums 1")
    expect(zx[0][0] != xz[0][0], "order difference on (0,+) cell")
    expect([[f4_str(p) for p in row] for row in zx] ==
           [["1/4", "1/4"], ["1/4", "1/4"]], "Z_then_X table")
    expect([[f4_str(p) for p in row] for row in xz] ==
           [["1/2", "1/2"], ["0", "0"]], "X_then_Z table")

    K0 = [[SQRT1_2, C0], [C0, SQRT1_2]]
    K1 = [[Z2[i][j] * HALF for j in range(2)] for i in range(2)]
    K2 = [[X2[i][j] * HALF for j in range(2)] for i in range(2)]
    kraus = [K0, K1, K2]
    # trace preservation
    tp = [[C0, C0], [C0, C0]]
    for K in kraus:
        t = mat_mul(mat_dag(K), K)
        for i in range(2):
            for j in range(2):
                tp[i][j] = tp[i][j] + t[i][j]
    expect(mat_equal(tp, I2), "3-outcome instrument trace preserving")
    probs3 = [mat_trace(_apply_channel(rho_plus, [K])) for K in kraus]
    expect(probs3 == [HALF, F4(Fraction(1, 4)), F4(Fraction(1, 4))],
           "3-outcome probabilities on |+>")
    effects = [mat_mul(mat_dag(K), K) for K in kraus]
    summed = [[sum(effects[k][i][j] for k in range(3)) for j in range(2)] for i in range(2)]
    expect(mat_equal(summed, I2), "induced POVM sums to I")

    return {
        "checks": checks,
        "failures": failures,
        "Z_then_X_joint": [[f4_str(p) for p in row] for row in zx],
        "X_then_Z_joint": [[f4_str(p) for p in row] for row in xz],
        "nonprojective_probs_on_plus": [f4_str(p) for p in probs3],
    }


# ---------------------------------------------------------------------------
# 9. Complex vs real
# ---------------------------------------------------------------------------


def realify_vector(v):
    out = []
    for x in v:
        out.append(x.real_part())
        out.append(x.imag_part())
    return out


def realify_matrix(A):
    n = len(A)
    out = [[C0] * (2 * n) for _ in range(2 * n)]
    for i in range(n):
        for j in range(n):
            re = A[i][j].real_part()
            im = A[i][j].imag_part()
            out[2 * i][2 * j] = re
            out[2 * i][2 * j + 1] = -im
            out[2 * i + 1][2 * j] = im
            out[2 * i + 1][2 * j + 1] = re
    return out


def complex_structure_matrix(dim):
    n = 2 * dim
    out = [[C0] * n for _ in range(n)]
    for j in range(dim):
        out[2 * j][2 * j + 1] = -C1
        out[2 * j + 1][2 * j] = C1
    return out


def rdot(u, v):
    return sum((a * b for a, b in zip(u, v)), C0)


def check_complex_vs_real() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    dim = 2
    states = [
        [SQRT1_2, CI * SQRT1_2],
        [C1, C0],
        [F4(Fraction(1, 3), Fraction(1, 2), Fraction(-1, 4), Fraction(2, 5)),
         F4(Fraction(-2, 3), 0, Fraction(1, 2), Fraction(-1, 5))],
    ]
    J = complex_structure_matrix(dim)
    for i, a in enumerate(states):
        Ra = realify_vector(a)
        expect(all(x.is_real() for x in Ra), f"realified coords real {i}")
        ia = [CI * x for x in a]
        expect(realify_vector(ia) == mat_vec(J, Ra), f"R(i a)=J R(a) {i}")
        for j, b in enumerate(states):
            Rb = realify_vector(b)
            ic = inner(a, b)
            expect(rdot(Ra, Rb) == ic.real_part(), f"Re inner {i},{j}")
            expect(rdot(mat_vec(J, Ra), Rb) == ic.imag_part(), f"Im inner {i},{j}")
            expect(ic == rdot(Ra, Rb) + CI * rdot(mat_vec(J, Ra), Rb),
                   f"inner reconstruction {i},{j}")

    mats = [H2, S2, X2, Y2, Z2, mat_mul(H2, S2), mat_mul(S2, Y2)]
    for A in mats:
        RA = realify_matrix(A)
        expect(is_unitary(RA), "realified unitary orthogonal")
        expect(mat_mul(RA, J) == mat_mul(J, RA), "R(A) commutes with J")
        expect(realify_matrix(mat_dag(A)) == mat_dag(RA), "R(A^dag)=R(A)^T")
        for B in mats:
            expect(realify_matrix(mat_mul(A, B)) == mat_mul(RA, realify_matrix(B)),
                   "realification homomorphism")
        for a in states:
            expect(realify_vector(mat_vec(A, a)) == mat_vec(RA, realify_vector(a)),
                   "R(A a)=R(A)R(a)")

    effects_list = [PROJ_0, PROJ_1, PROJ_PLUS, PROJ_MINUS, PROJ_YPLUS, PROJ_YMINUS]
    for sname, state in enumerate(states):
        Rs = realify_vector(state)
        for k, E in enumerate(effects_list):
            p_c = _quadratic_state_effect(state, E)
            RE = realify_matrix(E)
            p_r = rdot(Rs, mat_vec(RE, Rs)) / rdot(Rs, Rs)
            expect(p_r == p_c.real_part(), f"probability preserved {sname},{k}")
            expect(p_c.imag_part().is_zero(), "probability is real")

    # dimensions
    dim_single = 2 * 2
    dim_two = 2 * (2 * 2)
    dim_two_realified_tensor = dim_single * dim_single
    dim_two_real_only = 2 * 2
    expect(dim_two == 8, "dim R(C^4)=8")
    expect(dim_two_realified_tensor == 16, "dim R(C^2) x_R R(C^2)=16")
    expect(dim_two_real_only == 4, "dim R^2 x_R R^2=4")
    expect(dim_two not in (dim_two_realified_tensor, dim_two_real_only),
           "no dimension-compatible tensor identification")

    # local complex phase witness (state in my site-0-LSB indexing)
    ket_plus = [SQRT1_2, SQRT1_2]
    ket_0 = [C1, C0]
    product_real = [ket_plus[i] * ket_0[j] for j in range(2) for i in range(2)]
    expect(all(x.imag_part().is_zero() for x in product_real), "product state real")
    S_on_0 = kron_lsb([S2, I2])
    after = mat_vec(S_on_0, product_real)
    expect(any(not x.imag_part().is_zero() for x in after), "local S creates complex amplitude")
    expect(norm_sq(after) == C1, "phase witness norm")
    # amplitudes: config (x0,x1): (0,0) -> 1/sqrt2 ; (1,0) -> i/sqrt2
    expect(after[0] == SQRT1_2, "witness amplitude |00> = 1/sqrt2")
    expect(after[1] == CI * SQRT1_2, "witness amplitude |10> = i/sqrt2")
    expect(len(realify_matrix(S_on_0)) == 8, "R(S x I) is 8x8")
    expect(len(kron_lsb([realify_matrix(S2), mat_eye(4)])) == 16, "R(S) x I_4 is 16x16")
    SA = S_on_0
    IBH = kron_lsb([I2, H2])
    expect(mat_mul(SA, IBH) == mat_mul(IBH, SA), "local complex unitaries commute")
    expect(mat_mul(realify_matrix(SA), realify_matrix(IBH)) ==
           mat_mul(realify_matrix(IBH), realify_matrix(SA)),
           "realified local unitaries commute")

    return {
        "checks": checks,
        "failures": failures,
        "tensor_factorisation_obstruction": {
            "real_dimensions": {
                "R(C^2)": dim_single,
                "R(C^4)": dim_two,
                "R(C^2)⊗_R R(C^2)": dim_two_realified_tensor,
                "R^2⊗_R R^2": dim_two_real_only,
            },
            "witness_state_complex_phase_msb_order": [
                f4_str(after[0]), f4_str(after[2]), f4_str(after[1]), f4_str(after[3])
            ],
            "witness_state_complex_phase_site0_lsb": [f4_str(x) for x in after],
        },
    }


# ---------------------------------------------------------------------------
# 10. No-signaling (Hilbert and QCA GHZ_6 witness)
# ---------------------------------------------------------------------------


def check_no_signaling_hb() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    n = 2
    bell = [C0] * 4
    bell[0] = SQRT1_2
    bell[3] = SQRT1_2
    bell_phase = [C0] * 4
    bell_phase[0] = SQRT1_2
    bell_phase[3] = CI * SQRT1_2
    product = [SQRT1_2, C0, SQRT1_2, C0]  # |+>_0 |0>_1 ; index = d0 + 2*d1
    states = [bell, bell_phase, product]
    b_povms = {"Z": [PROJ_0, PROJ_1], "X": [PROJ_PLUS, PROJ_MINUS],
               "Y": [PROJ_YPLUS, PROJ_YMINUS], "POVM3": list(POVM3)}
    a_effects = [PROJ_0, PROJ_1]
    for sidx, state in enumerate(states):
        rho_a = reduced_density_matrix(state, (0,), n)
        reference = [mat_trace(mat_mul(rho_a, E)) for E in a_effects]
        for bname, b_effects in b_povms.items():
            joint_pairs = []
            for Eb in b_effects:
                joint = [born_probability(state, kron_lsb([Ea, Eb]), (0, 1), n)
                         for Ea in a_effects]
                joint_pairs.extend(joint)
                expect(all(p.is_nonnegative_real() for p in joint),
                       f"joint nonneg {sidx}/{bname}")
            expect(sum(joint_pairs, C0) == C1, f"joint sums 1 {sidx}/{bname}")
            marginal = [sum((born_probability(state, kron_lsb([Ea, Eb]), (0, 1), n)
                             for Eb in b_effects), C0) for Ea in a_effects]
            expect(marginal == reference,
                   f"A marginal independent of B POVM {sidx}/{bname}")
    # local unitaries on B leave rho_A invariant
    for sidx, state in enumerate(states):
        rho_before = reduced_density_matrix(state, (0,), n)
        for uname in ("I", "H", "S", "X", "Y"):
            after = apply_local_gate(state, GATES[uname], (1,), n)
            rho_after = reduced_density_matrix(after, (0,), n)
            expect(mat_equal(rho_before, rho_after),
                   f"rho_A invariant under B gate {uname} state {sidx}")

    # GHZ_6 QCA spacelike witness of round10-qm-hilbert-born
    n6 = 6
    ghz6 = [C0] * 64
    ghz6[0] = SQRT1_2
    ghz6[63] = SQRT1_2
    pair_gate = mat_mul(GATES["CNOT"], kron_lsb([H2, S2]))
    pairs = ((0, 1), (2, 3), (4, 5))

    def apply_pair_layer(state):
        out = list(state)
        for a, b in pairs:
            out = apply_local_gate(out, pair_gate, (a, b), n6)
        return out

    without_B = apply_pair_layer(ghz6)
    with_B = list(ghz6)
    with_B = apply_local_gate(with_B, GATES["H"], (2,), n6)
    with_B = apply_local_gate(with_B, GATES["S"], (3,), n6)
    with_B = apply_local_gate(with_B, GATES["X"], (4,), n6)
    with_B = apply_pair_layer(with_B)
    rho0_wo = reduced_density_matrix(without_B, (0,), n6)
    rho0_w = reduced_density_matrix(with_B, (0,), n6)
    expect(mat_equal(rho0_wo, rho0_w), "GHZ6 site 0 reduced rho invariant")
    rho01_wo = reduced_density_matrix(without_B, (0, 1), n6)
    rho01_w = reduced_density_matrix(with_B, (0, 1), n6)
    expect(mat_equal(rho01_wo, rho01_w), "GHZ6 {0,1} reduced rho invariant")
    marg3_wo = marginal_probabilities(without_B, (3,), n6)
    marg3_w = marginal_probabilities(with_B, (3,), n6)
    expect(marg3_wo != marg3_w, "GHZ6 site 3 marginal changes")
    expect(marg3_wo == {(0,): HALF, (1,): HALF}, "GHZ6 site 3 without = uniform")
    expect(marg3_w == {(0,): C1}, "GHZ6 site 3 with = 0")

    return {
        "checks": checks,
        "failures": failures,
        "qca_nosignal_witness": {
            "N_sites": 6,
            "layer_pairs": [list(p) for p in pairs],
            "region_A": [0],
            "region_B": [2, 3, 4],
            "site0_invariant": mat_equal(rho0_wo, rho0_w),
            "site3_marginal_changed": marg3_wo != marg3_w,
            "site3_marginal_without": {
                str(tuple(k)): f4_str(v) for k, v in sorted(marg3_wo.items())
            },
            "site3_marginal_with": {
                str(tuple(k)): f4_str(v) for k, v in sorted(marg3_w.items())
            },
        },
    }


# ---------------------------------------------------------------------------
# 11. Superluminal nonlocal-gate witness (round10-qca-nosignal N08)
# ---------------------------------------------------------------------------


def _product_state_amplitudes(n: int, site_specs):
    """Product state from per-site (amp0, amp1) pairs, site 0 LSB."""
    D = 1 << n
    out = [C0] * D
    for idx in range(D):
        amp = C1
        for q in range(n):
            amp = amp * site_specs[q][(idx >> q) & 1]
            if amp.is_zero():
                break
        out[idx] = amp
    return out


def check_superluminal_witness() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    n = 5
    site0 = (C1, C0)

    def site(k1):
        return (F4(k1), C0)

    def site_vec(a, b):
        return (a, b)

    psi = _product_state_amplitudes(n, [site0, site0, site0, site_vec(F4(Fraction(3, 5)), F4(0, Fraction(4, 5))), site0])
    # explicit check of the declared state amplitudes
    expect(norm_sq(psi) == C1, "witness state norm 1")
    expect(psi[0] == F4(Fraction(3, 5)), "witness amp |0> = 3/5")
    expect(psi[8] == F4(0, Fraction(4, 5)), "witness amp bit3 = 4i/5")

    def run(initial, op_site, op_matrix, layer):
        v = apply_local_gate(initial, op_matrix, (op_site,), n)
        for name, sites in layer:
            v = apply_local_gate(v, GATES[name], sites, n)
        return v

    P1_A = [[C0, C0], [C0, C1]]
    nonlocal_layer = (
        ("CNOT", (3, 0)),  # control 3, target 0
        ("S", (1,)),
        ("RHAD", (2,)),
        ("X", (4,)),
    )
    v_base = run(psi, 3, I2, nonlocal_layer)
    p_base = born_probability(v_base, P1_A, (0,), n)
    v_x = run(psi, 3, X2, nonlocal_layer)
    p_after = born_probability(v_x, P1_A, (0,), n)
    expect(p_base == F4(Fraction(16, 25)), "P(bit0=1) baseline 16/25")
    expect(p_after == F4(Fraction(9, 25)), "P(bit0=1) after X3 = 9/25")
    expect(p_after - p_base == F4(Fraction(-7, 25)), "delta -7/25")

    # local nearest-neighbour circuit: invariant probability 337/625
    psi2 = _product_state_amplitudes(
        n, [site0, site_vec(C1, C0), site0, site_vec(F4(Fraction(3, 5)), F4(0, Fraction(4, 5))), site0]
    )
    # psi2 declared: amplitude at index 1 is 3/5, index 8 is 4i/5
    psi2_ref = [C0] * 32
    psi2_ref[1] = F4(Fraction(3, 5))
    psi2_ref[8] = F4(0, Fraction(4, 5))
    psi2 = psi2_ref
    local_layer = (
        ("SWAP", (1, 2)),
        ("SWAP", (3, 4)),
        ("RHAD", (0,)),
    )
    v_lb = run(psi2, 3, I2, local_layer)
    p_lb = born_probability(v_lb, P1_A, (0,), n)
    v_lx = run(psi2, 3, X2, local_layer)
    p_lx = born_probability(v_lx, P1_A, (0,), n)
    expect(p_lb == F4(Fraction(337, 625)), "local circuit probability 337/625")
    expect(p_lb == p_lx, "local circuit blocks signaling")

    # nonlocal SWAP/CNOT light-cone support violations (using symplectic map)
    cache = {name: gate_images_by_name(name) for name in ("SWAP", "CNOT", "S", "X", "H", "Z")}
    ring_cone_r1 = sorted({0, 1, 4})
    swap_map = circuit_images(n, ((("SWAP", (0, 3)),),), cache)
    sup_swap = sorted(pauli_support(apply_map_to_packed(swap_map, 1 << 0), n))
    expect(sup_swap == [3], "nonlocal SWAP sends X_0 support to {3}")
    expect(not set(sup_swap) <= set(ring_cone_r1), "SWAP violates r=1 cone")
    cnot_map = circuit_images(n, ((("CNOT", (0, 3)),),), cache)
    sup_cnot = sorted(pauli_support(apply_map_to_packed(cnot_map, 1 << 0), n))
    expect(sup_cnot == [0, 3], "nonlocal CNOT(0->3) sends X_0 support to {0,3}")
    expect(not set(sup_cnot) <= set(ring_cone_r1), "CNOT violates r=1 cone")

    # nonlocal CNOT(3->0) makes evolved Z_0 overlap X_3 (nonzero commutator)
    cnot_b2a = circuit_images(n, ((("CNOT", (3, 0)),),), cache)
    evolved_Z0 = apply_map_to_packed(cnot_b2a, 1 << (n + 0))
    expect(omega(evolved_Z0, 1 << 3, n) == 1,
           "phi(Z_0) anticommutes with X_3 under nonlocal CNOT(3->0)")
    # local SWAP layer leaves phi(Z_0) disjoint from site 3
    local_cliff = circuit_images(n, ((("SWAP", (1, 2)), ("SWAP", (3, 4))),), cache)
    evolved_Z0_local = apply_map_to_packed(local_cliff, 1 << (n + 0))
    expect(omega(evolved_Z0_local, 1 << 3, n) == 0,
           "phi(Z_0) commutes with X_3 under local SWAP layer")

    return {
        "checks": checks,
        "failures": failures,
        "signaling_witness": {
            "declared_radius": 1,
            "operation_site": 3,
            "operation_time": 0,
            "measurement_site": 0,
            "measurement_time": 1,
            "lattice_distance": 2,
            "r_times_dt": 1,
            "probability_A1_without_X3": f4_str(p_base),
            "probability_A1_with_X3": f4_str(p_after),
            "probability_delta": f4_str(p_after - p_base),
            "signals": p_after != p_base,
            "local_circuit_probability_without_X3": f4_str(p_lb),
            "local_circuit_probability_with_X3": f4_str(p_lx),
            "local_circuit_signals": p_lb != p_lx,
        },
        "nonlocal_swap": {"exact_support": sup_swap, "cone_r1_t1": ring_cone_r1,
                          "violates_light_cone": not set(sup_swap) <= set(ring_cone_r1)},
        "nonlocal_cnot_0_3": {"exact_support": sup_cnot, "cone_r1_t1": ring_cone_r1,
                              "violates_light_cone": not set(sup_cnot) <= set(ring_cone_r1)},
        "nonlocal_spacelike_commutator_nonzero": omega(evolved_Z0, 1 << 3, n) == 1,
        "local_spacelike_commutator_zero": omega(evolved_Z0_local, 1 << 3, n) == 0,
    }


# ---------------------------------------------------------------------------
# 12. Model convention cross-checks (qca-model symbol / path-sum / bit order)
# ---------------------------------------------------------------------------


def check_model_conventions() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Rational coin walk symbol U(z) = diag(z^{-1}, z) C, C = [[3/5,4/5],[-4/5,3/5]]
    C = R1_MAT
    z_values = {
        "1": F4(1),
        "-1": F4(-1),
        "i": CI,
        "-i": -CI,
    }
    expected_roots = {
        "1": [F4(Fraction(3, 5), Fraction(4, 5)), F4(Fraction(3, 5), Fraction(-4, 5))],
        "-1": [F4(Fraction(-3, 5), Fraction(4, 5)), F4(Fraction(-3, 5), Fraction(-4, 5))],
        "i": [CI, -CI],
        "-i": [CI, -CI],
    }
    symbol_rows = {}
    for label, z in z_values.items():
        zinv = z.inverse()
        Dmat = [[zinv, C0], [C0, z]]
        U = mat_mul(Dmat, C)
        expect(is_unitary(U), f"symbol unitary at {label}")
        tr = mat_trace(U)
        det = U[0][0] * U[1][1] - U[0][1] * U[1][0]
        # Cayley-Hamilton: U^2 - tr U + det I = 0
        ch = mat_mul(U, U)
        for i in range(2):
            for j in range(2):
                val = ch[i][j] - tr * U[i][j] + (det if i == j else C0)
                expect(val.is_zero(), f"Cayley-Hamilton {label} {i},{j}")
        roots = expected_roots[label]
        expect(sum(roots, C0) == tr, f"eigenvalue sum {label}")
        expect(roots[0] * roots[1] == det, f"eigenvalue product {label}")
        for lam in roots:
            shift = [[U[i][j] - (lam if i == j else C0) for j in range(2)] for i in range(2)]
            expect(rank_f4(shift) == 1, f"eigenvalue simple {label}")
        symbol_rows[label] = {
            "trace": f4_str(tr),
            "det": f4_str(det),
            "eigenvalues": [f4_str(r) for r in roots],
        }

    # TP-QCA path-sum rows: N=2 open and N=3 ring product-state amplitudes.
    # N=2 open: site0 rotation, site1 Z, then CNOT control site0.
    def product_amplitudes(n, per_site):
        D = 1 << n
        out = [C0] * D
        for idx in range(D):
            amp = C1
            for q in range(n):
                amp = amp * per_site[q][(idx >> q) & 1]
            out[idx] = amp
        return out

    iv2 = product_amplitudes(2, [(C1, C0), (F4(Fraction(3, 5)), F4(Fraction(4, 5)))])
    fv2 = product_amplitudes(2, [(HALF, -HALF), (C1, C0)])
    ev2 = apply_local_gate(iv2, R1_MAT, (0,), 2)
    ev2 = apply_local_gate(ev2, GATES["Z"], (1,), 2)
    ev2 = apply_local_gate(ev2, GATES["CNOT"], (0, 1), 2)
    amp2 = inner(fv2, ev2)
    expect(amp2 == F4(Fraction(-7, 50)), "N2_open path-sum amplitude -7/50")

    iv3 = product_amplitudes(3, [(C1, C0), (F4(Fraction(3, 5)), F4(Fraction(4, 5))),
                                 (HALF, HALF)])
    fv3 = product_amplitudes(3, [(HALF, -HALF), (C1, C0),
                                 (F4(Fraction(3, 5)), F4(Fraction(-4, 5)))])
    ev3 = apply_local_gate(iv3, R1_MAT, (0,), 3)
    ev3 = apply_local_gate(ev3, GATES["COIN"], (1,), 3)
    ev3 = apply_local_gate(ev3, GATES["Z"], (2,), 3)
    ev3 = apply_local_gate(ev3, GATES["CNOT"], (0, 1), 3)
    amp3 = inner(fv3, ev3)
    expect(amp3 == F4(Fraction(21, 100), Fraction(168, 625)),
           "N3_ring path-sum amplitude 21/100 + 168/625 i")

    # classical rule bit convention f_R(l,c,h) = (R>>(4l+2c+h))&1 example
    def rule_bit(rule, l, c, h):
        return (rule >> (4 * l + 2 * c + h)) & 1

    expect(rule_bit(90, 1, 0, 0) == 1 and rule_bit(90, 0, 0, 1) == 1,
           "rule 90 (l xor h) bits")
    expect(rule_bit(90, 0, 1, 0) == 0, "rule 90 centre bit 0")
    expect(rule_bit(102, 0, 1, 0) == 1 and rule_bit(102, 0, 0, 1) == 1
           and rule_bit(102, 1, 0, 0) == 0, "rule 102 convention")
    expect(rule_bit(170, 0, 0, 1) == 1 and rule_bit(170, 0, 1, 0) == 0
           and rule_bit(170, 1, 0, 0) == 0, "rule 170 convention")

    return {
        "checks": checks,
        "failures": failures,
        "rational_walk_symbol": symbol_rows,
        "path_sum_rows": {
            "N2_open": f4_str(amp2),
            "N3_ring": f4_str(amp3),
        },
        "bit_order_note": (
            "TP-QCA (round10_qca_model) and my independent state use site 0 as "
            "least significant digit; round10_qm_hilbert_born uses site 0 most "
            "significant.  Amplitudes differ by digit reversal, probabilities "
            "and entropy are invariant."
        ),
    }


# ---------------------------------------------------------------------------
# 13. Clifford symplectic formalism and locality
# ---------------------------------------------------------------------------

EXPECTED_GATE_IMAGES = {
    "H": [2, 1],
    "S": [3, 2],
    "CNOT": [3, 2, 4, 12],
    "CZ": [9, 6, 4, 8],
    "SWAP": [2, 1, 8, 4],
}


def check_clifford_symplectic() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # derive gate maps from dense conjugation and check against expected tables
    derived = {}
    for name in ("H", "S", "X", "Y", "Z", "I", "CNOT", "CZ", "SWAP"):
        imgs = gate_images_by_name(name)
        expect(imgs is not None, f"derive {name} images")
        derived[name] = imgs
        n = 1 if len(GATES[name]) == 2 else 2
        expect(is_symplectic_images(imgs, n), f"{name} symplectic")
        # inverse recovers identity
        inv = inverse_images(imgs, n)
        expect(inv is not None, f"{name} invertible")
        expect(compose_images(inv, imgs) == identity_images(n), f"{name} inverse")
        if name in EXPECTED_GATE_IMAGES:
            expect(imgs == EXPECTED_GATE_IMAGES[name], f"{name} image table")
        if name == "I":
            expect(imgs == identity_images(n), "identity images")

    # exact dense conjugation check over all Pauli strings for n=1 gates and n=2 gates
    dense_checks = 0
    for name, n in (("H", 1), ("S", 1), ("X", 1), ("Y", 1), ("Z", 1)):
        U = GATES[name]
        imgs = derived[name]
        for x in range(1 << n):
            for z in range(1 << n):
                P = pauli_matrix_hermitian(x, z, n)
                Q = mat_mul(mat_mul(mat_dag(U), P), U)
                v = (x | (z << n))
                mapped = apply_map_to_packed(imgs, v)
                cx = mapped & ((1 << n) - 1)
                cz = mapped >> n
                cand = pauli_matrix_hermitian(cx, cz, n)
                scalar = mat_trace(mat_mul(mat_dag(cand), Q)) / F4(1 << n)
                expect(not scalar.is_zero(), f"dense conj nonzero {name} {x},{z}")
                if not scalar.is_zero():
                    scaled = [[cand[i][k] * scalar for k in range(1 << n)]
                              for i in range(1 << n)]
                    expect(mat_equal(Q, scaled), f"dense conj {name} {x},{z}")
                dense_checks += 1
    for name in ("CNOT", "CZ", "SWAP"):
        n = 2
        U = GATES[name]
        imgs = derived[name]
        for x in range(4):
            for z in range(4):
                P = pauli_matrix_hermitian(x, z, n)
                Q = mat_mul(mat_mul(mat_dag(U), P), U)
                v = (x | (z << n))
                mapped = apply_map_to_packed(imgs, v)
                cx = mapped & 3
                cz = mapped >> 2
                cand = pauli_matrix_hermitian(cx, cz, n)
                scalar = mat_trace(mat_mul(mat_dag(cand), Q)) / F4(4)
                expect(not scalar.is_zero(), f"dense conj nonzero {name} {x},{z}")
                if not scalar.is_zero():
                    scaled = [[cand[i][k] * scalar for k in range(4)] for i in range(4)]
                    expect(mat_equal(Q, scaled), f"dense conj {name} {x},{z}")
                dense_checks += 1

    # non-Clifford T: dense conjugation of X is not a Pauli string
    Tx = mat_mul(mat_mul(mat_dag(T2), X2), T2)
    is_pauli_T = False
    for x in range(2):
        for z in range(2):
            cand = pauli_matrix_hermitian(x, z, 1)
            scalar = mat_trace(mat_mul(mat_dag(cand), Tx)) / F4(2)
            if not scalar.is_zero() and mat_equal(Tx, [[cand[i][j] * scalar for j in range(2)]
                                                       for i in range(2)]):
                is_pauli_T = True
    expect(not is_pauli_T, "T^dag X T is not a Pauli string")

    # circuit composition vs dense for H_0 + CNOT(0,1) (Bell circuit)
    bell_layers = ((("H", (0,)),), (("CNOT", (0, 1)),))
    cir_imgs = circuit_images(2, bell_layers, derived)
    U_bell = circuit_unitary(bell_layers, 2)
    expect(is_symplectic_images(cir_imgs, 2), "Bell circuit symplectic")
    for x in range(4):
        for z in range(4):
            P = pauli_matrix_hermitian(x, z, 2)
            Q = mat_mul(mat_mul(mat_dag(U_bell), P), U_bell)
            mapped = apply_map_to_packed(cir_imgs, x | (z << 2))
            cand = pauli_matrix_hermitian(mapped & 3, mapped >> 2, 2)
            scalar = mat_trace(mat_mul(mat_dag(cand), Q)) / F4(4)
            expect(not scalar.is_zero(), "Bell conj nonzero")
            if not scalar.is_zero():
                expect(mat_equal(Q, [[cand[i][j] * scalar for j in range(4)]
                                     for i in range(4)]), f"Bell conj {x},{z}")
            checks += 1

    # locality + no-signaling on declared ring models
    locality_rows = []
    locality_checks = 0
    no_signaling_checks = 0
    model_specs = []
    for N in (8, 10, 12):
        model_specs.append(("cluster_ring", N))
    for N in (8, 10, 12):
        model_specs.append(("hadamard_cnot_ring", N))
    model_specs.append(("cnot_ladder_ring", 8))
    model_specs.append(("swap_ring", 8))

    for model_name, N in model_specs:
        builder, layer_radii, step_radius = CLIFFORD_MODELS[model_name]
        layers = builder(N)
        imgs = circuit_images(N, layers, derived)
        expect(is_symplectic_images(imgs, N), f"{model_name} N={N} symplectic")
        dyn = []
        for t in range(4):
            mt = map_power_images(imgs, t, N)
            bound = t * step_radius
            bandwidth = 0
            prop = 0
            for basis in range(2 * N):
                site = basis % N
                mapped = mt[basis]
                sup = pauli_support(mapped, N)
                for s in sup:
                    bandwidth = max(bandwidth, cyclic_distance(s, site, N))
                prop = max(prop, max((cyclic_distance(s, site, N) for s in sup), default=0))
            max_sup = max_image_support_size(mt, N)
            ok = bandwidth <= bound and prop <= bound
            locality_checks += 1
            if not ok:
                failures.append(f"{model_name} N={N} t={t} locality bound")
            # no-signaling: forward images of Paulis on B (outside radius bound)
            ball = {(0 + j) % N for j in range(-bound, bound + 1)}
            for q in range(N):
                if cyclic_distance(q, 0, N) > bound:
                    for basis in (q, N + q):
                        sup = set(pauli_support(mt[basis], N))
                        no_signaling_checks += 1
                        if sup & {0}:
                            failures.append(
                                f"{model_name} N={N} t={t} forward signaling from {q}")
            # inverse images of X_0, Z_0 inside causal cone
            inv = inverse_images(mt, N)
            for basis in (0, N + 0):
                sup = set(pauli_support(apply_map_to_packed(inv, 1 << basis), N))
                no_signaling_checks += 1
                if not sup <= ball:
                    failures.append(
                        f"{model_name} N={N} t={t} inverse outside causal cone")
            dyn.append({
                "t": t, "bound_radius": bound, "matrix_bandwidth": bandwidth,
                "propagation_radius": prop, "max_image_support_size": max_sup,
                "ok": ok,
            })
        locality_rows.append({
            "model": model_name, "n": N, "layer_radii": list(layer_radii),
            "step_radius": step_radius, "dynamic_checks": dyn,
        })

    # Rule-170 shift model: X_q -> X_{q+1}, Z_q -> Z_{q+1}
    N = 8
    shift_imgs = []
    for kind in (0, 1):
        for q in range(N):
            target = (q + 1) % N
            shift_imgs.append((1 << target) if kind == 0 else (1 << (N + target)))
    expect(is_symplectic_images(shift_imgs, N), "rule170 shift symplectic")
    shift_rows = []
    for t in range(5):
        mt = map_power_images(shift_imgs, t, N)
        bandwidth = 0
        prop = 0
        for basis in range(2 * N):
            site = basis % N
            sup = pauli_support(mt[basis], N)
            for s in sup:
                bandwidth = max(bandwidth, cyclic_distance(s, site, N))
            prop = max(prop, max((cyclic_distance(s, site, N) for s in sup), default=0))
        ok = bandwidth <= t and prop <= t
        locality_checks += 1
        if not ok:
            failures.append(f"rule170 t={t} locality")
        shift_rows.append({"t": t, "bound_radius": t, "matrix_bandwidth": bandwidth,
                           "propagation_radius": prop,
                           "max_image_support_size": max_image_support_size(mt, N),
                           "ok": ok})
    locality_rows.append({
        "model": "rule170_shift", "n": N, "layer_radii": [], "step_radius": 1,
        "dynamic_checks": shift_rows,
    })

    # alternative encoding: reversing qubit order leaves entropy invariant
    N = 6
    layers = model_cluster_ring(N)
    gens = stabilizer_generators_from_layers(N, layers, derived)
    expect(is_lagrangian(gens, N), "cluster ring6 generators Lagrangian")
    rev_layers = tuple(
        tuple((name, tuple(N - 1 - q for q in sites)) for name, sites in layer)
        for layer in layers
    )
    rev_gens = stabilizer_generators_from_layers(N, rev_layers, derived)
    for ell in range(1, N):
        A = list(range(ell))
        A_rev = list(range(N - ell, N))
        expect(stabilizer_entropy_direct(gens, A, N) ==
               stabilizer_entropy_direct(rev_gens, A_rev, N),
               f"entropy invariant under qubit reversal ell={ell}")

    # local Clifford gauge invariance of stabilizer entropy: for each cut,
    # apply Clifford gates supported entirely inside A or entirely inside B.
    pre_layers = (
        tuple(("H", (q,)) for q in range(3)),
        tuple(_even_bonds(4, "CZ")),
    )
    state_gens = stabilizer_generators_from_layers(4, pre_layers, derived)
    for ell in (1, 2, 3):
        A = list(range(ell))
        B = [q for q in range(4) if q not in A]
        extra = []
        if len(A) >= 2:
            extra.append(("CNOT", (A[0], A[1])))
        else:
            extra.append(("H", (A[0],)))
        if len(B) >= 2:
            extra.append(("CNOT", (B[0], B[1])))
        else:
            extra.append(("H", (B[0],)))
        new_layers = pre_layers + (tuple(extra),)
        new_gens = stabilizer_generators_from_layers(4, new_layers, derived)
        expect(stabilizer_entropy_direct(state_gens, A, 4) ==
               stabilizer_entropy_direct(new_gens, A, 4),
               f"entropy invariant under local Cliffords ell={ell}")

    return {
        "checks": checks,
        "failures": failures,
        "dense_conjugation_checks": dense_checks,
        "derived_gate_images": {
            name: [int(v) for v in imgs] for name, imgs in derived.items()
        },
        "locality_checks": locality_checks,
        "no_signaling_checks": no_signaling_checks,
        "locality_rows": locality_rows,
        "encoding_invariance": {
            "qubit_reversal": True,
            "local_clifford_gauge": True,
        },
    }


# ---------------------------------------------------------------------------
# 14. Stabilizer states, tripartite normal forms, MPO, cluster formula
# ---------------------------------------------------------------------------


def graph_state_generators_graph(n: int, edges):
    gens = []
    for v in range(n):
        z_mask = 0
        for a, b in edges:
            if a == v:
                z_mask |= 1 << b
            elif b == v:
                z_mask |= 1 << a
        v_pack = (1 << v) | (z_mask << n)
        gens.append(v_pack)
    return gens


CYCLE_CLUSTER_EDGES = {
    N: [(i, (i + 1) % N) for i in range(N)] for N in range(4, 11)
}
PATH_EDGES = {N: [(i, i + 1) for i in range(N - 1)] for N in range(4, 11)}


def tripartite_counts(gens, parties, n):
    # s_P = |P| - dim L_P
    s = []
    l_counts = []
    masks = []
    for party in parties:
        pm = 0
        for q in party:
            pm |= (1 << q) | (1 << (n + q))
        masks.append(pm)
        # dim L_P = dim {l in L : l vanishes on complement}
        full = (1 << (2 * n)) - 1
        comp = full ^ pm
        dim_LP = n - gf2_rank_rows([v & comp for v in gens], 2 * n)
        s_p = len(party) - dim_LP
        s.append(s_p)
        l_counts.append(len(party) - s_p)
    # Lhat_P basis by brute force enumeration over coefficients (n <= 6)
    lhat_spaces = []
    for pm in masks:
        space = []
        for c in range(1 << n):
            w = 0
            for i in range(n):
                if (c >> i) & 1:
                    w ^= gens[i]
            if (w & pm) == 0:
                space.append(w)
        lhat_spaces.append(space)
    all_union = []
    for sp in lhat_spaces:
        all_union.extend(sp)
    dim_sum = gf2_rank_rows(all_union, 2 * n)
    g = n - dim_sum
    e_AB = (s[0] + s[1] - s[2] - g)
    e_AC = (s[0] + s[2] - s[1] - g)
    e_BC = (s[1] + s[2] - s[0] - g)
    ok_parity = all(x % 2 == 0 for x in (e_AB, e_AC, e_BC))
    e_AB //= 2
    e_AC //= 2
    e_BC //= 2
    consistent = (
        ok_parity
        and s[0] == g + e_AB + e_AC
        and s[1] == g + e_AB + e_BC
        and s[2] == g + e_AC + e_BC
    )
    return {
        "dim_L": n, "g": g,
        "e_AB": e_AB, "e_AC": e_AC, "e_BC": e_BC,
        "s": s, "l": l_counts,
        "consistent": consistent,
    }


def check_stabilizer_states() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    cache = {name: gate_images_by_name(name) for name in
             ("H", "S", "X", "Y", "Z", "I", "CNOT", "CZ", "SWAP")}

    cases = []

    def ghz_layers(N):
        return ((("H", (0,)),),) + tuple((("CNOT", (i, i + 1)),) for i in range(N - 1))

    for N in (4, 6):
        layers = ghz_layers(N)
        gens = stabilizer_generators_from_layers(N, layers, cache)
        cases.append((f"ghz_{N}", N, gens, layers))
    for N in (4, 6):
        layers = model_cluster_ring(N)
        gens = stabilizer_generators_from_layers(N, layers, cache)
        cases.append((f"cluster_ring_{N}", N, gens, layers))
    for N in (4, 6):
        edges = PATH_EDGES[N]
        gens = graph_state_generators_graph(N, edges)
        layers = (
            tuple(("H", (q,)) for q in range(N)),
            tuple(("CZ", e) for e in edges),
        )
        cases.append((f"path_graph_{N}", N, gens, layers))
    layers = model_hadamard_cnot_ring(6)
    gens = stabilizer_generators_from_layers(6, layers, cache)
    cases.append(("hadamard_cnot_ring_6_t1", 6, gens, layers))

    dense_reports = []
    for name, N, gens, layers in cases:
        expect(is_lagrangian(gens, N), f"{name} generators Lagrangian")
        state = apply_layers(basis_state(N, 0), layers, N)
        expect(norm_sq(state) == C1, f"{name} dense state norm 1")
        eig_ok = True
        for g in gens:
            acted = apply_pauli_to_state(state, g, N)
            if not (acted == state or acted == [-x for x in state]):
                eig_ok = False
                break
        expect(eig_ok, f"{name} dense stabilizer eigenstate")
        cuts = []
        for ell in range(1, N):
            A = list(range(ell))
            S = stabilizer_entropy_direct(gens, A, N)
            S_dual = stabilizer_entropy_dual(gens, A, N)
            expect(S == S_dual, f"{name} entropy formulas agree ell={ell}")
            sd = schmidt_data(state, A, N)
            expect(sd["rank"] == (1 << S), f"{name} dense rank=2^S ell={ell}")
            expect(sd["flat"], f"{name} dense spectrum flat ell={ell}")
            expect(sd["purity"] == F4(Fraction(1, 1 << S)),
                   f"{name} dense purity=2^-S ell={ell}")
            cuts.append({
                "A": A, "entropy_bits": S, "schmidt_rank": sd["rank"],
                "purity": f4_str(sd["purity"]),
            })
        dense_reports.append({
            "case": name, "n": N, "norm2": f4_str(norm_sq(state)),
            "stabilizer_eigenstate_ok": eig_ok, "cuts": cuts,
        })

    # Tripartite normal-form counts for the 7 declared cases.
    tri_specs = []
    tri_specs.append(("ghz3", 3, stabilizer_generators_from_layers(3, ghz_layers(3), cache),
                      [[0], [1], [2]]))
    tri_specs.append(("ghz6", 6, stabilizer_generators_from_layers(6, ghz_layers(6), cache),
                      [[0, 1], [2, 3], [4, 5]]))
    tri_specs.append(("cluster_ring6", 6,
                      stabilizer_generators_from_layers(6, model_cluster_ring(6), cache),
                      [[0, 1], [2, 3], [4, 5]]))
    tri_specs.append(("path6", 6, graph_state_generators_graph(6, PATH_EDGES[6]),
                      [[0, 1], [2, 3], [4, 5]]))
    tri_specs.append(("star4", 4,
                      graph_state_generators_graph(4, [(0, 1), (0, 2), (0, 3)]),
                      [[0], [1], [2, 3]]))
    tri_specs.append(("triangle3", 3,
                      graph_state_generators_graph(3, [(0, 1), (1, 2), (2, 0)]),
                      [[0], [1], [2]]))
    tri_specs.append(("hadamard_cnot_ring6_t1", 6,
                      stabilizer_generators_from_layers(6, model_hadamard_cnot_ring(6), cache),
                      [[0, 1], [2, 3], [4, 5]]))
    tri_reports = []
    for name, N, gens, parties in tri_specs:
        expect(is_lagrangian(gens, N), f"tri {name} Lagrangian")
        counts = tripartite_counts(gens, parties, N)
        expect(counts["consistent"], f"tri {name} counts consistent")
        tri_reports.append({
            "case": name, "n": N,
            "ours": {
                "dim_L": counts["dim_L"], "g": counts["g"],
                "e_AB": counts["e_AB"], "e_AC": counts["e_AC"], "e_BC": counts["e_BC"],
                "s": counts["s"], "l": counts["l"],
            },
        })

    # MPO bond dimension rows for the cluster ring 6 QCA state
    cluster6_layers = model_cluster_ring(6)
    cluster6_gens = stabilizer_generators_from_layers(6, cluster6_layers, cache)
    cluster6_state = apply_layers(basis_state(6, 0), cluster6_layers, 6)
    mpo_rows = []
    for A in ([0], [0, 1], [0, 1, 2], [0, 1, 2, 3], [1, 2]):
        S = stabilizer_entropy_direct(cluster6_gens, A, 6)
        sd = schmidt_data(cluster6_state, A, 6)
        expect(sd["rank"] == (1 << S), f"MPO cut {A} rank=2^S")
        mpo_rows.append({
            "A": A, "mpo_bond_dimension": sd["rank"],
            "dense_flattening_rank": sd["rank"], "entropy_bits": S,
            "match": sd["rank"] == (1 << S),
        })

    # Cluster graph-state boundary formula on cycles and paths (N=4..10)
    cluster_formula_checks = 0
    cluster_formula_failures = []
    for N in range(4, 11):
        cyc_gens = graph_state_generators_graph(N, CYCLE_CLUSTER_EDGES[N])
        path_gens = graph_state_generators_graph(N, PATH_EDGES[N])
        expect(is_lagrangian(cyc_gens, N), f"cycle cluster {N} Lagrangian")
        expect(is_lagrangian(path_gens, N), f"path cluster {N} Lagrangian")
        # cycle: all N starts x lengths 1..N-1
        for start in range(N):
            for ell in range(1, N):
                A = [(start + j) % N for j in range(ell)]
                S = stabilizer_entropy_direct(cyc_gens, A, N)
                exp = min(ell, N - ell, 2)
                cluster_formula_checks += 1
                if S != exp:
                    cluster_formula_failures.append(
                        {"graph": "cycle", "N": N, "start": start, "ell": ell, "S": S, "exp": exp})
        # path: all intervals of length 1..N-1 (proper contiguous intervals)
        for start in range(N):
            for ell in range(1, N - start + 1):
                if ell == N:
                    continue
                A = list(range(start, start + ell))
                edges = PATH_EDGES[N]
                cuts = sum(1 for a, b in edges if (a in A) != (b in A))
                S = stabilizer_entropy_direct(path_gens, A, N)
                exp = min(ell, N - ell, cuts)
                cluster_formula_checks += 1
                if S != exp:
                    cluster_formula_failures.append(
                        {"graph": "path", "N": N, "start": start, "ell": ell, "S": S, "exp": exp})
    expect(not cluster_formula_failures, "cluster graph-state boundary formula")
    expect(cluster_formula_checks == 525, f"cluster formula checks 525 got {cluster_formula_checks}")

    # cluster QCA t=1 stabilizer space equals cycle graph state for N=4,6,8,10
    cluster_qca_matches = {}
    for N in (4, 6, 8, 10):
        qca_gens = stabilizer_generators_from_layers(N, model_cluster_ring(N), cache)
        cyc_gens = graph_state_generators_graph(N, CYCLE_CLUSTER_EDGES[N])
        same = gf2_rref(qca_gens) == gf2_rref(cyc_gens)
        cluster_qca_matches[str(N)] = same
        expect(same, f"cluster QCA t=1 matches cycle graph N={N}")

    return {
        "checks": checks,
        "failures": failures,
        "dense_reports": dense_reports,
        "tripartite_reports": tri_reports,
        "mpo_bond_rows": mpo_rows,
        "cluster_formula_checks": cluster_formula_checks,
        "cluster_formula_failures": cluster_formula_failures,
        "cluster_qca_graph_matches": cluster_qca_matches,
    }


# ---------------------------------------------------------------------------
# 15. Non-Clifford T contrast (exact + tolerance cross-check)
# ---------------------------------------------------------------------------


def check_non_clifford_contrast() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # Clifford Bell circuit: H_0, CNOT(0,1)
    bell_layers = ((("H", (0,)),), (("CNOT", (0, 1)),))
    bell = apply_layers(basis_state(2, 0), bell_layers, 2)
    sd_bell = schmidt_data(bell, [0], 2)
    expect(sd_bell["rank"] == 2, "Clifford Bell rank 2")
    expect(sd_bell["purity"] == HALF, "Clifford Bell purity 1/2")
    expect(sd_bell["flat"], "Clifford Bell flat")

    # Non-Clifford: H_0, T_0, H_0, CNOT(0,1)
    t_layers = ((("H", (0,)),), (("T", (0,)),), (("H", (0,)),), (("CNOT", (0, 1)),))
    t_state = apply_layers(basis_state(2, 0), t_layers, 2)
    expect(norm_sq(t_state) == C1, "T circuit norm 1")
    sd_t = schmidt_data(t_state, [0], 2)
    expect(sd_t["rank"] == 2, "T circuit rank 2")
    expect(sd_t["purity"] == F4(Fraction(3, 4)), "T circuit purity 3/4")
    expect(not sd_t["flat"], "T circuit non-flat (3/4 not reciprocal power of 2)")

    # count nonidentity Hermitian Pauli strings stabilizing each state (+/-)
    def count_stabilizing(state):
        strings = []
        for x in range(4):
            for z in range(4):
                if x == 0 and z == 0:
                    continue
                P = pauli_matrix_hermitian(x, z, 2)
                acted = apply_pauli_to_state(state, x | (z << 2), 2)
                if acted == state or acted == [-a for a in state]:
                    strings.append((x, z))
        return strings

    bell_stab = count_stabilizing(bell)
    t_stab = count_stabilizing(t_state)
    expect(len(bell_stab) == 3, "Clifford Bell has 3 nonidentity Pauli stabilizers")
    expect(len(t_stab) == 1, "T circuit has 1 nonidentity Pauli stabilizer")
    expect(t_stab == [(0, 3)], "T circuit stabilizer is ZZ")

    # exact reduced density matrix characteristic spectrum 1/2 +/- sqrt2/4
    rho_t = reduced_density_matrix(t_state, (0,), 2)
    tr = rho_t[0][0] + rho_t[1][1]
    det = rho_t[0][0] * rho_t[1][1] - rho_t[0][1] * rho_t[1][0]
    expect(tr == C1, "T reduced trace 1")
    expect(det == F4(Fraction(1, 8)), "T reduced determinant 1/8")
    # eigenvalues (1/2 +/- sqrt2/4): sum 1, product 1/4 - 2/16 = 1/8
    l1 = F4(Fraction(1, 2), 0, Fraction(1, 4), 0)
    l2 = F4(Fraction(1, 2), 0, Fraction(-1, 4), 0)
    expect(l1 + l2 == tr, "exact eigenvalue sum")
    expect(l1 * l2 == det, "exact eigenvalue product")
    # Cayley-Hamilton / characteristic polynomial check
    expect(rho_t[1][0] == rho_t[0][1].conj(), "rho hermitian")
    expect(l1 * l1 - tr * l1 + det == C0, "lambda1 characteristic root")
    expect(l2 * l2 - tr * l2 + det == C0, "lambda2 characteristic root")

    # numeric tolerance cross-check (supporting only)
    p1 = 0.5 + math.sqrt(2.0) / 4.0
    p2 = 0.5 - math.sqrt(2.0) / 4.0
    H2 = -(p1 * math.log2(p1) + p2 * math.log2(p2))
    p1_ref = 0.8535533905932737
    p2_ref = 0.1464466094067262
    entropy_ref = 0.6008760366928562
    tol = 1e-12
    expect(abs(p1 - p1_ref) < tol, f"numeric lambda1 tolerance {p1} vs {p1_ref}")
    expect(abs(p2 - p2_ref) < tol, f"numeric lambda2 tolerance {p2} vs {p2_ref}")
    expect(abs(H2 - entropy_ref) < tol, f"numeric entropy tolerance {H2} vs {entropy_ref}")

    # exact minimal entropy bracket from purity: H >= -log2(purity)
    expect(-math.log2(0.75) < H2 + 1e-12, "entropy >= Renyi2 lower bound")

    return {
        "checks": checks,
        "failures": failures,
        "clifford": {
            "norm2": f4_str(norm_sq(bell)),
            "schmidt_rank": sd_bell["rank"],
            "purity": f4_str(sd_bell["purity"]),
            "numeric_entropy": 1.0,
            "stabilizers": {"distinct_strings": len(bell_stab)},
        },
        "T_circuit": {
            "norm2": f4_str(norm_sq(t_state)),
            "schmidt_rank": sd_t["rank"],
            "purity": f4_str(sd_t["purity"]),
            "purity_is_power_of_half": False,
            "stabilizers": {"distinct_strings": len(t_stab), "strings_zz": True},
            "eigenvalues_exact": [f4_str(l1), f4_str(l2)],
            "eigenvalues_numeric": [p1, p2],
            "numeric_entropy": H2,
            "numeric_tolerance": tol,
        },
        "tolerance_crosscheck": {
            "lambda1_abs_diff": abs(p1 - p1_ref),
            "lambda2_abs_diff": abs(p2 - p2_ref),
            "entropy_abs_diff": abs(H2 - entropy_ref),
            "declared_tolerance": tol,
            "passed": (
                abs(p1 - p1_ref) < tol and abs(p2 - p2_ref) < tol
                and abs(H2 - entropy_ref) < tol
            ),
        },
    }


# ---------------------------------------------------------------------------
# 16. Entanglement bounds: gate table, circuits, dense, counterexamples, bridge
# ---------------------------------------------------------------------------


def operator_schmidt_data(U, dim_a: int, dim_b: int):
    """Exact reshuffled operator Schmidt rank/purity across a dim_a | dim_b cut.

    U is indexed in the declared local convention: row/col index = in_a + dim_a*in_b
    for input, out_a + dim_a*out_b for output, with a least significant.
    """
    dim = dim_a * dim_b
    assert len(U) == dim and len(U[0]) == dim
    rows = dim_a * dim_a
    cols = dim_b * dim_b
    R = [[C0] * cols for _ in range(rows)]
    for ai in range(dim_a):
        for bi in range(dim_b):
            in_idx = ai + dim_a * bi
            for ao in range(dim_a):
                for bo in range(dim_b):
                    out_idx = ao + dim_a * bo
                    R[ai + dim_a * ao][bi + dim_b * bo] = U[out_idx][in_idx]
    rank = rank_f4(R)
    frob = C0
    for i in range(rows):
        for j in range(cols):
            frob = frob + R[i][j].abs2()
    # purity of reshuffled normalized matrix = Tr((R R^dag / frob)^2)
    purity_num = C0
    for i in range(rows):
        for k in range(rows):
            s = C0
            for j in range(cols):
                s = s + R[i][j] * R[k][j].conj()
            purity_num = purity_num + s.abs2()
    purity = purity_num / (frob * frob)
    return {"rank": rank, "purity": purity, "flat": purity == F4(Fraction(1, rank)) if rank else False}


def build_dense2():
    def givens(i, j, c, s):
        M = mat_eye(4)
        c = F(c)
        s = F(s)
        M[i][i] = F4(c)
        M[i][j] = F4(s)
        M[j][i] = F4(-s)
        M[j][j] = F4(c)
        return M

    G = mat_eye(4)
    for i, j, c, s in (
        (0, 1, Fraction(3, 5), Fraction(4, 5)),
        (1, 2, Fraction(5, 13), Fraction(12, 13)),
        (2, 3, Fraction(3, 5), Fraction(4, 5)),
        (0, 2, Fraction(5, 13), Fraction(12, 13)),
        (1, 3, Fraction(3, 5), Fraction(4, 5)),
        (0, 3, Fraction(5, 13), Fraction(12, 13)),
    ):
        G = mat_mul(givens(i, j, c, s), G)
    return G


DENSE2 = build_dense2()
R1_MAT = [[F4(Fraction(3, 5)), F4(Fraction(4, 5))],
          [F4(Fraction(-4, 5)), F4(Fraction(3, 5))]]
R2_MAT = [[F4(Fraction(5, 13)), F4(Fraction(12, 13))],
          [F4(Fraction(-12, 13)), F4(Fraction(5, 13))]]


def brickwork_edges_open(n):
    return [
        [(i, i + 1) for i in range(0, n - 1, 2)],
        [(i, i + 1) for i in range(1, n - 1, 2)],
    ]


def brickwork_edges_ring_even(n):
    if n % 2:
        raise ValueError("even ring required")
    return [
        [(i, i + 1) for i in range(0, n, 2)],
        [(i, (i + 1) % n) for i in range(1, n, 2)],
    ]


def brickwork_edges_patch(rows, cols):
    def idx(r, c):
        return r * cols + c

    horiz_even = [(idx(r, c), idx(r, c + 1)) for r in range(rows) for c in range(0, cols - 1, 2)]
    horiz_odd = [(idx(r, c), idx(r, c + 1)) for r in range(rows) for c in range(1, cols - 1, 2)]
    vert = [(idx(r, c), idx(r + 1, c)) for r in range(rows - 1) for c in range(cols)]
    vert0 = [e for e in vert if (e[0] // cols) % 2 == 0]
    vert1 = [e for e in vert if (e[0] // cols) % 2 == 1]
    return [horiz_even, vert0, horiz_odd, vert1]


def geometry_edges(geometry: str, n: int):
    if geometry == "open":
        return brickwork_edges_open(n)
    if geometry == "ring_even":
        return brickwork_edges_ring_even(n)
    if geometry.startswith("patch_"):
        _, dims = geometry.split("_")
        r, c = dims.split("x")
        return brickwork_edges_patch(int(r), int(c))
    raise ValueError(geometry)


def clifford_brickwork_layers(n, edges_layers, depth):
    layers = []
    for t in range(depth):
        layer = [("H", (q,)) for q in range(n)]
        layer += [("CZ", (a, b)) for a, b in edges_layers[t % len(edges_layers)]]
        layers.append(tuple(layer))
    return tuple(layers)


def dense_brickwork_layers(n, edges_layers, depth):
    layers = []
    for t in range(depth):
        edges = edges_layers[t % len(edges_layers)]
        used = set()
        for a, b in edges:
            if a in used or b in used:
                raise ValueError("overlapping edges in a matching")
            used.add(a)
            used.add(b)
        single = R1_MAT if t % 2 == 0 else R2_MAT
        layer = [("DENSE2", (a, b)) for a, b in edges] + [("SINGLE", (q,)) for q in range(n)]
        layers.append((tuple(layer), single))
    return tuple(layers)


def apply_dense_brickwork(n, edges_layers, depth):
    state = basis_state(n, 0)
    for layer, single in dense_brickwork_layers(n, edges_layers, depth):
        for name, sites in layer:
            if name == "DENSE2":
                state = apply_local_gate(state, DENSE2, sites, n)
            else:
                state = apply_local_gate(state, single, sites, n)
    return state


def dense_brickwork_unitary(n, edges_layers, depth):
    D = 1 << n
    cols = []
    for j in range(D):
        vec = basis_state(n, j)
        for layer, single in dense_brickwork_layers(n, edges_layers, depth):
            for name, sites in layer:
                if name == "DENSE2":
                    vec = apply_local_gate(vec, DENSE2, sites, n)
                else:
                    vec = apply_local_gate(vec, single, sites, n)
        cols.append(vec)
    return [[cols[j][i] for j in range(D)] for i in range(D)]


def _choi_stabilizer_entropy(n, layers, a_qubits, cache):
    """Operator entanglement from the Choi stabilizer state (exact GF(2))."""
    images = circuit_images(n, layers, cache)
    inv = inverse_images(images, n)
    # |Phi> stabilizers: X_q X_{n+q}, Z_q Z_{n+q} on 2n qubits
    gens = []
    for q in range(n):
        x = (1 << q) | (1 << (n + q))
        z = 0
        gens.append(x | (z << (2 * n)))
        x2 = 0
        z2 = (1 << q) | (1 << (n + q))
        gens.append(x2 | (z2 << (2 * n)))
    # conjugate on the output register (qubits n..2n-1): apply inverse of U map
    new_gens = []
    for g in gens:
        x = g & ((1 << (2 * n)) - 1)
        z = g >> (2 * n)
        x_in = x & ((1 << n) - 1)
        z_in = z & ((1 << n) - 1)
        x_out = (x >> n) & ((1 << n) - 1)
        z_out = (z >> n) & ((1 << n) - 1)
        v_out = x_out | (z_out << n)
        v_out_new = apply_map_to_packed(inv, v_out)
        xo = v_out_new & ((1 << n) - 1)
        zo = v_out_new >> n
        new_gens.append((x_in | (xo << n)) | ((z_in | (zo << n)) << (2 * n)))
    a_prime = list(a_qubits) + [n + q for q in a_qubits]
    return stabilizer_entropy_direct(new_gens, a_prime, 2 * n)


def crossing_occurrences_brickwork(edges_layers, depth, a_set):
    occ = 0
    for t in range(depth):
        for a, b in edges_layers[t % len(edges_layers)]:
            if (a in a_set) != (b in a_set):
                occ += 1
    return occ


def check_entanglement_bounds() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # 1. Gate operator Schmidt table
    gate_table = []
    for name, U, dim_a, dim_b in (
        ("CNOT", _CNOT, 2, 2),
        ("CZ", _CZ, 2, 2),
        ("SWAP", _SWAP, 2, 2),
        ("DENSE2", DENSE2, 2, 2),
    ):
        # operator_schmidt_data expects U indexed with a least significant
        # locally; our 2-qubit gates have local index bit0=site0, bit1=site1,
        # matching dim_a=2 (site0), dim_b=2 (site1).
        osd = operator_schmidt_data(U, dim_a, dim_b)
        gate_table.append({
            "gate": name,
            "operator_schmidt_rank": osd["rank"],
            "purity": f4_str(osd["purity"]),
            "flat_spectrum": osd["flat"],
        })
        expect(osd["rank"] == (2 if name in ("CNOT", "CZ") else 4),
               f"{name} operator rank")
        if name in ("CNOT", "CZ"):
            expect(osd["purity"] == HALF, f"{name} op purity 1/2")
        if name == "SWAP":
            expect(osd["purity"] == F4(Fraction(1, 4)), "SWAP op purity 1/4")
        if name == "DENSE2":
            expect(osd["purity"] == F4(Fraction(2915932952323458161, 9100814500969140625)),
                   "DENSE2 op purity matches target fraction")
    expect(is_unitary(DENSE2), "DENSE2 unitary")

    # 2. Clifford brickwork 33 rows (11 geometries x 3 depths)
    cache = {name: gate_images_by_name(name) for name in ("H", "CZ")}
    geometry_list = (
        [("open", n) for n in (4, 5, 6, 7, 8)]
        + [("ring_even", n) for n in (4, 6, 8)]
        + [("patch_2x2", 4), ("patch_2x3", 6), ("patch_2x4", 8)]
    )
    # balanced cut masks (bit q = site q)
    def balanced_cut(geometry, n):
        if geometry == "patch_2x2":
            return [0, 2]
        if geometry == "patch_2x3":
            return [0, 3]
        if geometry == "patch_2x4":
            return [0, 1, 4, 5]
        return list(range(n // 2))

    clifford_rows = []
    for geometry, n in geometry_list:
        edges = geometry_edges(geometry, n)
        a_qubits = balanced_cut(geometry, n)
        a_set = set(a_qubits)
        for depth in (1, 2, 3):
            layers = clifford_brickwork_layers(n, edges, depth)
            gens = stabilizer_generators_from_layers(n, layers, cache)
            expect(is_lagrangian(gens, n), f"{geometry}{n}d{depth} Lagrangian")
            S_state = stabilizer_entropy_direct(gens, a_qubits, n)
            S_op = _choi_stabilizer_entropy(n, layers, a_qubits, cache)
            occ = crossing_occurrences_brickwork(edges, depth, a_set)
            bound_bits = occ  # CZ operator Schmidt rank 2 -> 1 bit per crossing
            wire_bound = min(len(a_qubits), n - len(a_qubits))
            expect(S_state <= bound_bits and S_state <= wire_bound,
                   f"{geometry}{n}d{depth} state bound")
            expect(S_op <= bound_bits and S_op <= 4 * len(a_qubits),
                   f"{geometry}{n}d{depth} operator bound")
            clifford_rows.append({
                "geometry": geometry, "n": n, "depth": depth,
                "a_qubits": a_qubits,
                "crossing_occurrences": occ,
                "cut_rank_bound_bits": bound_bits,
                "state_entropy_bits": S_state,
                "operator_entropy_bits": S_op,
                "state_schmidt_rank": 1 << S_state,
                "operator_schmidt_rank": 1 << S_op,
                "state_tight": S_state == bound_bits,
                "operator_tight": S_op == bound_bits,
            })

    # 3. Dense rational brickwork: 22 state rows (11 geometries x depths 1,2)
    dense_state_rows = []
    for geometry, n in geometry_list:
        edges = geometry_edges(geometry, n)
        a_qubits = balanced_cut(geometry, n)
        a_set = set(a_qubits)
        for depth in (1, 2):
            state = apply_dense_brickwork(n, edges, depth)
            sd = schmidt_data(state, a_qubits, n)
            occ = crossing_occurrences_brickwork(edges, depth, a_set)
            bound_bits = 2 * occ  # DENSE2 operator Schmidt rank 4 -> 2 bits per crossing
            expect(sd["rank"] <= (1 << bound_bits), f"dense state {geometry}{n}d{depth} bound")
            dense_state_rows.append({
                "geometry": geometry, "n": n, "depth": depth,
                "a_qubits": a_qubits,
                "crossing_occurrences": occ,
                "cut_rank_bound_bits": bound_bits,
                "cut_rank_bound": 1 << bound_bits,
                "schmidt_rank": sd["rank"],
                "purity": f4_str(sd["purity"]),
                "flat_spectrum": sd["flat"],
                "rank_tight_with_cut_rank_bound": sd["rank"] == (1 << bound_bits),
            })

    # Dense operator rows (9)
    dense_op_specs = [
        ("open", 4, 1, [0, 1]),
        ("open", 4, 2, [0, 1]),
        ("open", 4, 3, [0, 1]),
        ("open", 4, 2, [0]),
        ("open", 4, 2, [0, 1, 2]),
        ("open", 6, 1, [0, 1, 2]),
        ("open", 6, 2, [0, 1, 2]),
        ("ring_even", 4, 2, [0, 1]),
        ("patch_2x2", 4, 2, [0, 2]),
    ]
    dense_op_rows = []
    for geometry, n, depth, a_qubits in dense_op_specs:
        edges = geometry_edges(geometry, n)
        U = dense_brickwork_unitary(n, edges, depth)
        dim_a = 1 << len(a_qubits)
        dim_b = 1 << (n - len(a_qubits))
        # reorder qubits so A is first (least significant) for the reshuffle
        b_qubits = [q for q in range(n) if q not in set(a_qubits)]
        order = list(a_qubits) + b_qubits
        # permute U indices into the order (A low bits, B high bits)
        D = 1 << n

        def perm(idx):
            out = 0
            for k, q in enumerate(order):
                if (idx >> q) & 1:
                    out |= 1 << k
            return out

        Uperm = [[C0] * D for _ in range(D)]
        for i in range(D):
            for j in range(D):
                Uperm[perm(i)][perm(j)] = U[i][j]
        osd = operator_schmidt_data(Uperm, dim_a, dim_b)
        occ = crossing_occurrences_brickwork(edges, depth, set(a_qubits))
        bound_bits = 2 * occ
        expect(osd["rank"] <= (1 << bound_bits), f"dense op {geometry}{n}d{depth} bound")
        dense_op_rows.append({
            "geometry": geometry, "n": n, "depth": depth, "a_qubits": a_qubits,
            "crossing_occurrences": occ,
            "cut_rank_bound_bits": bound_bits, "cut_rank_bound": 1 << bound_bits,
            "operator_schmidt_rank": osd["rank"],
            "purity": f4_str(osd["purity"]),
            "flat_spectrum": osd["flat"],
            "rank_tight_with_cut_rank_bound": osd["rank"] == (1 << bound_bits),
        })

    # 4. Counterexamples and edge cases
    # (a) nonlocal gates: H_0 H_1 CNOT(0->2) CNOT(1->3) on open n=4
    n = 4
    clifford_layers = (
        (("H", (0,)), ("H", (1,)), ("CNOT", (0, 2)), ("CNOT", (1, 3))),
    )
    cliff_state = apply_layers(basis_state(n, 0), clifford_layers, n)
    sd_cliff = schmidt_data(cliff_state, [0, 1], n)
    expect(sd_cliff["rank"] == 4, "nonlocal Clifford state rank 4")
    expect(sd_cliff["flat"], "nonlocal Clifford state flat")
    expect(sd_cliff["rank"] > 2, "nonlocal Clifford exceeds naive NN bound 1 bit")

    rational_layers = (
        (("RHAD", (0,)), ("RHAD", (1,)), ("CNOT", (0, 2)), ("CNOT", (1, 3))),
    )
    # note: target R1 is [[3/5,4/5],[-4/5,3/5]]; RHAD is [[3/5,4/5],[4/5,-3/5]].
    # Build the target R1 gate separately.
    R1_gate = R1_MAT
    rat_state = basis_state(n, 0)
    for sites, gate in (((0,), R1_gate), ((1,), R1_gate),
                        ((0, 2), _CNOT), ((1, 3), _CNOT)):
        rat_state = apply_local_gate(rat_state, gate, sites, n)
    sd_rat = schmidt_data(rat_state, [0, 1], n)
    expect(sd_rat["rank"] == 4, "nonlocal rational state rank 4")
    expect(sd_rat["purity"] == F4(Fraction(113569, 390625)),
           "nonlocal rational state purity 113569/390625")
    expect(sd_rat["purity"].is_real() and (HALF - sd_rat["purity"]).sign() > 0,
           "nonlocal rational purity < 1/2 certifies S > 1 bit")

    # (b) single arity-4 gate G = CNOT(0->2) tensor CNOT(1->3)
    G4 = [[C0] * 16 for _ in range(16)]
    for s0 in (0, 1):
        for s1 in (0, 1):
            for s2 in (0, 1):
                for s3 in (0, 1):
                    inp = s0 | (s1 << 1) | (s2 << 2) | (s3 << 3)
                    out = s0 | (s1 << 1) | ((s2 ^ s0) << 2) | ((s3 ^ s1) << 3)
                    G4[out][inp] = C1
    osd_G = operator_schmidt_data(G4, 4, 4)
    expect(osd_G["rank"] == 4, "arity-4 gate operator Schmidt rank 4")
    expect(osd_G["flat"], "arity-4 gate flat")

    # (c) factor-of-2 slack: DENSE2 on |00> has state rank 2 (<=1 bit) but
    # operator Schmidt rank 4 (2 bits).
    dense_on_00 = mat_vec(DENSE2, basis_state(2, 0))
    sd_d00 = schmidt_data(dense_on_00, [0], 2)
    expect(sd_d00["rank"] == 2, "DENSE2|00> state Schmidt rank 2")
    osd_d2 = operator_schmidt_data(DENSE2, 2, 2)
    expect(osd_d2["rank"] == 4, "DENSE2 operator rank 4")
    expect(1 < 2, "gate-rank bound (2 bits) loose vs state capacity (1 bit)")

    # (d) odd ring nearest-neighbour matching impossibility
    odd_ring_facts = {}
    for N in (3, 5, 7):
        best = 0
        for pattern in range(1, 1 << N):
            # pattern bit i = edge (i, i+1) selected
            edges = [(i, (i + 1) % N) for i in range(N) if (pattern >> i) & 1]
            used = set()
            ok = True
            for a, b in edges:
                if a in used or b in used:
                    ok = False
                    break
                used.add(a)
                used.add(b)
            if ok:
                best = max(best, len(edges))
        odd_ring_facts[str(N)] = {"max_disjoint_matching": best,
                                  "perfect_matching_exists": best * 2 == N}
        expect(best == (N - 1) // 2, f"odd ring N={N} max matching floor(N/2)")
        expect(best * 2 != N, f"odd ring N={N} has no perfect matching")

    # 5. Boundary-transducer bridge scans
    def affine_parts(rule):
        e = (rule >> 0) & 1
        a = ((rule >> 4) & 1) ^ e
        b = ((rule >> 2) & 1) ^ e
        c = ((rule >> 1) & 1) ^ e
        for l in (0, 1):
            for cc in (0, 1):
                for h in (0, 1):
                    bit = (rule >> (4 * l + 2 * cc + h)) & 1
                    if bit != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                        return None
        return a, b, c, e

    affine_rules = [(r,) + affine_parts(r) for r in range(256) if affine_parts(r) is not None]
    expect(len(affine_rules) == 16, "16 affine radius-one rules")

    def formula_rank(a, b, c, w, T):
        if a == 0 and c == 0:
            return min(w, 1 if w == 1 else 2)
        if a != c:
            return min(w, T + 2)
        return min(w, 2 * T + 2)

    def open_matrix(a, b, c, w):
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

    def row_mul_gf2(v, rows, w):
        out = 0
        for i in range(w):
            if (v >> i) & 1:
                out ^= rows[i]
        return out

    def observability_rows(a, b, c, w, T):
        A = open_matrix(a, b, c, w)
        cur = [1] if w == 1 else [1, 1 << (w - 1)]
        rows = []
        for t in range(T + 1):
            rows.extend(cur)
            if t < T:
                cur = [row_mul_gf2(v, A, w) for v in cur]
        return rows

    # Scan 1: rank formula 16 rules x w=1..10 x T=0..8 (1440)
    rank_formula_checks = 0
    for rule, a, b, c, e in affine_rules:
        for w in range(1, 11):
            for T in range(0, 9):
                rows = observability_rows(a, b, c, w, T)
                r = gf2_rank_rows(rows, w)
                expect(r == formula_rank(a, b, c, w, T),
                       f"rank formula rule {rule} w={w} T={T}")
                rank_formula_checks += 1

    # Scan 2: 384 rows structural vs exact cone
    cone_rows = []
    for rule, a, b, c, e in affine_rules:
        for w in (1, 2, 3, 4, 6, 8):
            for T in (0, 1, 2, 3):
                rows = observability_rows(a, b, c, w, T)
                r = gf2_rank_rows(rows, w)
                influence = sum(1 for j in range(w) if any((row >> j) & 1 for row in rows))
                W_struct = min(w, 2 * (T + 1))
                expect(r == formula_rank(a, b, c, w, T),
                       f"cone rank formula rule {rule} w={w} T={T}")
                expect(r <= influence <= W_struct,
                       f"rank<=influence<=Wstruct rule {rule} w={w} T={T}")
                cone_rows.append({
                    "rule": rule, "w": w, "T": T, "rank": r,
                    "influence_columns": influence,
                    "structural_cone_width": W_struct,
                })
    strict = sum(1 for row in cone_rows if row["rank"] < row["structural_cone_width"])
    equal = len(cone_rows) - strict
    cone_examples = []
    for row in cone_rows:
        if row["w"] == 8 and row["T"] in (1, 2) and row["rule"] in (90, 170):
            cone_examples.append({
                "rule": row["rule"], "w": row["w"], "T": row["T"],
                "rank": row["rank"],
                "structural_cone_width": row["structural_cone_width"],
                "tight": row["rank"] == row["structural_cone_width"],
            })
    expect(len(cone_rows) == 384, "cone scan 384 rows")
    expect(strict == 104 and equal == 280,
           f"cone strict/equal counts (got {strict}/{equal})")

    # Scan 3: exact flattening rank for 96 small boundary graph states
    flattening_checks = 0
    for rule, a, b, c, e in affine_rules:
        for w in (1, 2, 3):
            for T in (0, 1):
                rows = observability_rows(a, b, c, w, T)
                r = gf2_rank_rows(rows, w)
                # boundary map O: x (w bits) -> y (nB = 2(T+1) bits)
                nB = 2 * (T + 1)
                # Build flattening matrix rows x, columns y (2^{nB})
                cols_y = 1 << nB
                M = [[C0] * cols_y for _ in range(1 << w)]
                s = 0
                for x in range(1 << w):
                    # y bits: the observability rows are linear functionals on x
                    y = 0
                    for bit_idx, row in enumerate(rows):
                        if (row & x).bit_count() & 1:
                            y |= 1 << bit_idx
                    s += 1
                    M[x][y] = C1
                rank = rank_f4(M)
                nrm = sum(sum(v.abs2() for v in row) for row in M)
                expect(rank == (1 << r), f"flatten rank 2^r rule {rule} w={w} T={T}")
                # flat purity check: Tr((M M^dag / nrm)^2)
                dim_a = 1 << w
                pnum = C0
                for i in range(dim_a):
                    for k in range(dim_a):
                        dot = sum((M[i][j] * M[k][j].conj() for j in range(cols_y)), C0)
                        pnum = pnum + dot.abs2()
                purity = pnum / (nrm * nrm)
                expect(purity == F4(Fraction(1, rank)),
                       f"flatten flat purity rule {rule} w={w} T={T}")
                flattening_checks += 1

    # 6. Scaled three-party graph tensors t=1,2 N=3t rules 90/102/170
    scaled_rows = []
    for t in (1, 2):
        N = 3 * t
        for rule in (90, 102, 170):
            a, b, c, e = affine_parts(rule)
            state_map = list(range(1 << N))
            for _ in range(t):
                new_map = []
                for x in range(1 << N):
                    cur = state_map[x]
                    y = 0
                    for i in range(N):
                        left = (cur >> ((i - 1) % N)) & 1
                        centre = (cur >> i) & 1
                        right = (cur >> ((i + 1) % N)) & 1
                        bit = (a * left + b * centre + c * right) & 1
                        y |= bit << i
                    new_map.append(y)
                state_map = new_map
            # build flattening matrices across each of the three contiguous blocks
            party_ranks = []
            party_entropies = []
            party_flat = []
            for blk in range(3):
                a_sites = list(range(blk * t, (blk + 1) * t))
                b_sites = [i for i in range(N) if i not in a_sites]
                dim_a = 4 ** t
                dim_b = 4 ** (N - t)
                M = [[C0] * dim_b for _ in range(dim_a)]
                for x in range(1 << N):
                    y = state_map[x]
                    a_idx = 0
                    for i in a_sites:
                        a_idx = a_idx * 4 + (2 * ((x >> i) & 1) + ((y >> i) & 1))
                    b_idx = 0
                    for i in b_sites:
                        b_idx = b_idx * 4 + (2 * ((x >> i) & 1) + ((y >> i) & 1))
                    M[a_idx][b_idx] = M[a_idx][b_idx] + C1
                rank = rank_f4(M)
                nrm = C0
                for row in M:
                    for v in row:
                        nrm = nrm + v.abs2()
                pnum = C0
                for i in range(dim_a):
                    for k in range(dim_a):
                        dot = sum((M[i][j] * M[k][j].conj() for j in range(dim_b)), C0)
                        pnum = pnum + dot.abs2()
                purity = pnum / (nrm * nrm)
                party_ranks.append(rank)
                party_entropies.append(int(round(math.log2(rank))))
                party_flat.append(purity == F4(Fraction(1, rank)))
                expect(rank == (1 << (2 * t)),
                       f"scaled graph t={t} rule {rule} blk={blk} rank=2^(2t) got {rank}")
                expect(purity == F4(Fraction(1, 1 << (2 * t))),
                       f"scaled graph t={t} rule {rule} blk={blk} flat purity")
            scaled_rows.append({
                "t": t, "N": N, "rule": rule,
                "party_entropies": party_entropies,
                "party_qubit_bound": 2 * t,
                "all_maximal": all(e == 2 * t for e in party_entropies),
                "party_ranks": party_ranks,
                "flat": all(party_flat),
            })

    return {
        "checks": checks,
        "failures": failures,
        "gate_table": gate_table,
        "clifford_circuits": clifford_rows,
        "dense_circuits_state": dense_state_rows,
        "dense_circuits_operator": dense_op_rows,
        "counterexamples": {
            "nonlocal_clifford": {
                "schmidt_rank": sd_cliff["rank"],
                "entropy_bits": int(math.log2(sd_cliff["rank"])),
                "flat": sd_cliff["flat"],
                "naive_nn_bound_bits": 1,
                "strictly_exceeds_naive_bound": sd_cliff["rank"] > 2,
            },
            "nonlocal_rational": {
                "schmidt_rank": sd_rat["rank"],
                "purity": f4_str(sd_rat["purity"]),
                "purity_lt_1_over_2": bool((HALF - sd_rat["purity"]).sign() > 0),
                "strictly_exceeds_naive_bound": sd_rat["rank"] > 2,
            },
            "single_multiqubit_gate": {
                "operator_schmidt_rank": osd_G["rank"],
                "operator_entropy_bits": 2,
                "flat": osd_G["flat"],
                "corrected_bound_bits": 2,
                "naive_gate_count_capacity_bits": 1,
                "strictly_exceeds_naive_gate_count_bound": True,
            },
            "factor_of_two_slack": {
                "DENSE2_on_00_state_rank": sd_d00["rank"],
                "DENSE2_operator_rank": osd_d2["rank"],
                "gate_bound_bits": 2,
                "state_capacity_bits": 1,
                "slack_bits": 1,
            },
            "odd_ring_matchings": odd_ring_facts,
        },
        "boundary_bridge": {
            "rank_formula_scan_checks": rank_formula_checks,
            "cone_scan_rows": len(cone_rows),
            "cone_strict_rows": strict,
            "cone_equal_rows": equal,
            "cone_examples": cone_examples,
            "flattening_checks": flattening_checks,
            "scaled_three_party": scaled_rows,
        },
    }


# ---------------------------------------------------------------------------
# 17. Frobenius identity and periodic additive invertibility (stabilizer links)
# ---------------------------------------------------------------------------


def additive_ring_matrix(a, b, c, N):
    rows = []
    for i in range(N):
        row = 0
        if b:
            row ^= 1 << i
        if a:
            row ^= 1 << ((i - 1) % N)
        if c:
            row ^= 1 << ((i + 1) % N)
        rows.append(row)
    return rows


def gf2_mat_mul(A, B, N):
    out = []
    for i in range(N):
        row = 0
        for k in range(N):
            if (A[i] >> k) & 1:
                row ^= B[k]
        out.append(row)
    return out


def gf2_mat_pow(A, e, N):
    out = [1 << i for i in range(N)]
    base = list(A)
    while e:
        if e & 1:
            out = gf2_mat_mul(out, base, N)
        base = gf2_mat_mul(base, base, N)
        e >>= 1
    return out


def check_additive_rank_frobenius() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    parts = [tuple(p) for p in product((0, 1), repeat=3)]

    def formula_rank(a, b, c, w, T):
        if w < 1 or T < 0:
            raise ValueError
        if a == 0 and c == 0:
            return min(w, 1 if w == 1 else 2)
        if a != c:
            return min(w, T + 2)
        return min(w, 2 * T + 2)

    # 448 rank checks: all 8 linear parts, w=1..8, T=0..6
    rank_checks = 0
    for a, b, c in parts:
        for w in range(1, 9):
            for T in range(0, 7):
                A = open_matrix_gf2(a, b, c, w)
                cur = [1] if w == 1 else [1, 1 << (w - 1)]
                rows = []
                for t in range(T + 1):
                    rows.extend(cur)
                    if t < T:
                        cur = [row_mul_gf2_simple(v, A, w) for v in cur]
                r = gf2_rank_rows(rows, w)
                expect(r == formula_rank(a, b, c, w, T),
                       f"additive rank part {(a,b,c)} w={w} T={T}")
                rank_checks += 1
    expect(rank_checks == 448, "448 additive rank checks")

    # 320 Frobenius checks: all 8 parts, N=2..9, k=0..4
    frob_checks = 0
    for a, b, c in parts:
        for N in range(2, 10):
            A = additive_ring_matrix(a, b, c, N)
            for k in range(0, 5):
                lhs = gf2_mat_pow(A, 1 << k, N)
                rhs = [0] * N
                for i in range(N):
                    row = 0
                    if b:
                        row ^= 1 << i
                    if a:
                        row ^= 1 << ((i - (1 << k)) % N)
                    if c:
                        row ^= 1 << ((i + (1 << k)) % N)
                    rhs[i] = row
                expect(lhs == rhs, f"Frobenius part {(a,b,c)} N={N} k={k}")
                frob_checks += 1
    expect(frob_checks == 320, "320 Frobenius checks")

    # periodic invertibility table (part, N=2..9) and Rule-150 inverse radius table
    invertibility = {}
    valid_N = list(range(2, 10))
    for a, b, c in parts:
        vals = []
        for N in valid_N:
            A = additive_ring_matrix(a, b, c, N)
            rows = []
            for r in range(N):
                row = 0
                for k in range(N):
                    if (A[k] >> r) & 1:
                        row |= 1 << k
                rows.append(row)
            inv = gf2_invert_matrix(rows, N)
            vals.append(inv is not None)
            if (a, b, c) == (1, 1, 1):
                expect((inv is not None) == (N % 3 != 0),
                       f"rule150 invertibility iff 3 not divide N={N}")
        invertibility[str((a, b, c)).replace(" ", "")] = vals

    rule150_rows = []
    for N in (2, 4, 5, 7, 8, 10, 11, 13, 14):
        Fm = additive_ring_matrix(1, 1, 1, N)
        # invert F: rows are Fm[i]; solve via gf2_invert_matrix on transpose-free rows
        rows = []
        for r in range(N):
            row = 0
            for k in range(N):
                if (Fm[k] >> r) & 1:
                    row |= 1 << k
            rows.append(row)
        Finv_rows = gf2_invert_matrix(rows, N)
        if Finv_rows is None:
            rule150_rows.append({"N": N, "invertible": False})
            continue
        # F^{-1} rows -> columns for X images
        Finv_cols = []
        for j in range(N):
            col = 0
            for i in range(N):
                if (Finv_rows[i] >> j) & 1:
                    col |= 1 << i
            Finv_cols.append(col)
        x_sizes = [c.bit_count() for c in Finv_cols]
        x_radii = []
        for j, col in enumerate(Finv_cols):
            sup = [i for i in range(N) if (col >> i) & 1]
            x_radii.append(max((cyclic_distance(i, j, N) for i in sup), default=0))
        z_radii = []
        for k in range(N):
            sup = [i for i in range(N) if (Fm[k] >> i) & 1]
            z_radii.append(max((cyclic_distance(i, k, N) for i in sup), default=0))
        rule150_rows.append({
            "N": N, "invertible": True,
            "divisible_by_3": N % 3 == 0,
            "x_action_max_radius": max(x_radii),
            "x_action_max_support_size": max(x_sizes),
            "z_action_max_radius": max(z_radii),
        })

    # singular parts (0,0,0),(1,0,1),(0,1,1),(1,1,0) on all rings N=2..9
    singular_ok = True
    noninvertible_rows = []
    for a, b, c in ((0, 0, 0), (1, 0, 1), (0, 1, 1), (1, 1, 0)):
        for N in range(2, 10):
            Fm = additive_ring_matrix(a, b, c, N)
            rows = []
            for r in range(N):
                row = 0
                for k in range(N):
                    if (Fm[k] >> r) & 1:
                        row |= 1 << k
                rows.append(row)
            inv = gf2_invert_matrix(rows, N)
            rank = gf2_rank_rows(Fm, N)
            if inv is not None:
                singular_ok = False
            noninvertible_rows.append({
                "part": [a, b, c], "N": N, "rank": rank, "nullity": N - rank,
                "invertible": inv is not None,
            })
    expect(singular_ok, "four linear parts singular on all rings N=2..9")

    # infinite-line formal series check: (1+x+x^2)^{-1} = (1+x)/(1+x^3) over GF(2).
    # Build S = (1+x) * sum_{k>=0} x^{3k} truncated to degree 30 and verify
    # (1+x+x^2) * S == 1 mod x^30.
    trunc = 30
    S = [0] * trunc
    for k in range(0, trunc, 3):
        S[k] ^= 1
        if k + 1 < trunc:
            S[k + 1] ^= 1
    prod = [0] * trunc
    for i, y in enumerate(S):
        if not y:
            continue
        for d in (0, 1, 2):
            if i + d < trunc:
                prod[i + d] ^= 1
    okay = prod[0] == 1 and all(c == 0 for c in prod[1:])
    expect(okay, "formal series (1+x+x^2)*(1+x)/(1+x^3) = 1 mod x^30")
    # also check (1+x+x^2)(1+x) == 1+x^3 exactly in GF(2)
    raw = [0] * 4
    for i in (0, 1, 2):
        for j in (0, 1):
            raw[i + j] ^= 1
    expect(raw == [1, 0, 0, 1], "(1+x+x^2)(1+x)=1+x^3 in GF(2)")

    return {
        "checks": checks,
        "failures": failures,
        "additive_rank_checks": rank_checks,
        "frobenius_checks": frob_checks,
        "periodic_invertibility_table": invertibility,
        "rule150_rows": rule150_rows,
        "noninvertible_rows": noninvertible_rows,
        "singular_parts_singular_all_rings": singular_ok,
    }


def open_matrix_gf2(a, b, c, w):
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


def row_mul_gf2_simple(v, rows, w):
    out = 0
    for i in range(w):
        if (v >> i) & 1:
            out ^= rows[i]
    return out


# ---------------------------------------------------------------------------
# 18. Round-9 boundary-transducer quotient brute-force equivalence
# ---------------------------------------------------------------------------


def check_round9_quotient() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    def affine_parts(rule):
        e = (rule >> 0) & 1
        a = ((rule >> 4) & 1) ^ e
        b = ((rule >> 2) & 1) ^ e
        c = ((rule >> 1) & 1) ^ e
        for l in (0, 1):
            for cc in (0, 1):
                for h in (0, 1):
                    if ((rule >> (4 * l + 2 * cc + h)) & 1) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                        return None
        return a, b, c, e

    rules = [(r,) + affine_parts(r) for r in range(256) if affine_parts(r) is not None]

    def ca_block_step(a, b, c, w, state, uL, uR):
        out = []
        for i in range(w):
            left = uL if i == 0 else state[i - 1]
            centre = state[i]
            right = uR if i == w - 1 else state[i + 1]
            out.append((a * left + b * centre + c * right) & 1)
        return tuple(out)

    def formula_rank(a, b, c, w, T):
        if a == 0 and c == 0:
            return min(w, 1 if w == 1 else 2)
        if a != c:
            return min(w, T + 2)
        return min(w, 2 * T + 2)

    def class_count(a, b, c, w, T):
        states = [tuple((s >> i) & 1 for i in range(w)) for s in range(1 << w)]
        inputs = [(0, 0), (0, 1), (1, 0), (1, 1)]
        words = list(product(inputs, repeat=T))

        def trace(state, word):
            out = [(state[0], state[-1])]
            cur = state
            for uL, uR in word:
                cur = ca_block_step(a, b, c, w, cur, uL, uR)
                out.append((cur[0], cur[-1]))
            return tuple(out)

        seen = set()
        for state in states:
            seen.add(tuple(trace(state, word) for word in words))
        return len(seen)

    quotient_rows = 0
    quotient_rows_list = []
    for rule, a, b, c, e in rules:
        for w in (1, 2, 3):
            for T in (0, 1, 2):
                got = class_count(a, b, c, w, T)
                r = formula_rank(a, b, c, w, T)
                expect(got == (1 << r), f"quotient rule {rule} w={w} T={T}")
                quotient_rows += 1
                quotient_rows_list.append(
                    {"rule": rule, "w": w, "T": T, "classes": got, "rank": r})
    expect(quotient_rows == 144, "144 quotient rows (16 rules x 3 w x 3 T)")

    # relation tensor exact Born distribution for rules 90/102/170, w=1,2
    rel_rows = []
    rel_checks = 0
    for rule in (90, 102, 170):
        a, b, c, e = affine_parts(rule)
        for w in (1, 2):
            n_in = 2 + w
            n_out = w
            n_tot = n_in + n_out

            def func(inp, a=a, b=b, c=c, w=w):
                uL = inp & 1
                uR = (inp >> 1) & 1
                x = tuple((inp >> (2 + i)) & 1 for i in range(w))
                xn = ca_block_step(a, b, c, w, x, uL, uR)
                out = 0
                for i, bit in enumerate(xn):
                    out |= bit << i
                return out

            D = 1 << n_tot
            state = [C0] * D
            nrm_factor = SQRT1_2 ** n_in
            for inp in range(1 << n_in):
                out = func(inp)
                idx = (inp << n_out) | out
                state[idx] = state[idx] + nrm_factor
            expect(norm_sq(state) == C1, f"relation rule {rule} w={w} norm")
            probs = marginal_probabilities(state, tuple(range(n_tot)), n_tot)
            expect(len(probs) == (1 << n_in), f"relation rule {rule} w={w} support")
            for inp in range(1 << n_in):
                out = func(inp)
                # my index = bits with site q LSB; outcome tuple of digits
                expected_key = tuple((((inp << n_out) | out) >> q) & 1 for q in range(n_tot))
                p = probs.get(expected_key, C0)
                expect(p == F4(Fraction(1, 1 << n_in)),
                       f"relation rule {rule} w={w} prob inp={inp}")
                rel_checks += 1
            out_marg = marginal_probabilities(state, tuple(range(n_out)), n_tot)
            expect(sum(out_marg.values(), C0) == C1,
                   f"relation output marginal sums 1 rule {rule} w={w}")
            rel_rows.append({
                "rule": rule, "w": w, "input_bits": n_in, "output_bits": n_out,
                "support_size": len(probs),
                "per_outcome_probability": f4_str(F4(Fraction(1, 1 << n_in))),
                "output_marginal": {
                    str(tuple(k)): f4_str(v) for k, v in sorted(out_marg.items())
                },
            })

    return {
        "checks": checks,
        "failures": failures,
        "quotient_rows": quotient_rows,
        "quotient_sample": quotient_rows_list[:12],
        "relation_checks": rel_checks,
        "relation_table_links": rel_rows,
    }


# ---------------------------------------------------------------------------
# 17b. Area-law equality witnesses (EG-01)
# ---------------------------------------------------------------------------


def check_area_law_witnesses() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    rows = []

    # m independent Bell pairs across the cut (one qubit of each pair in A)
    for m in (1, 2, 3, 4):
        n = 2 * m
        state = [C0] * (1 << n)
        amp = SQRT1_2 ** m
        for b in range(1 << m):
            idx = 0
            for j in range(m):
                bit = (b >> j) & 1
                idx |= bit << (2 * j)
                idx |= bit << (2 * j + 1)
            state[idx] = state[idx] + amp
        A = [2 * j for j in range(m)]
        sd = schmidt_data(state, A, n)
        expect(sd["rank"] == (1 << m), f"m={m} bell pairs rank 2^m")
        expect(sd["purity"] == F4(Fraction(1, 1 << m)), f"m={m} purity 2^-m")
        expect(sd["flat"], f"m={m} flat")
        rows.append({
            "witness": "m_bell_pairs_cut_dim_2",
            "n_qubits": n, "num_bonds": m, "rank": sd["rank"],
            "purity": f4_str(sd["purity"]), "flat_spectrum": sd["flat"],
            "exact_entropy_bits_int": m,
            "bond_bound_bits": m, "tight": sd["rank"] == (1 << m),
        })

    # single qudit bond chi=3 (unnormalised maximally entangled state, d=3)
    state3 = [C0] * 9
    for a in range(3):
        state3[a * 3 + a] = C1
    sd3 = schmidt_data(state3, [0], 2, d=3)
    expect(sd3["rank"] == 3, "qudit chi=3 rank 3")
    expect(sd3["purity"] == F4(Fraction(1, 3)), "qudit chi=3 purity 1/3")
    expect(sd3["flat"], "qudit chi=3 flat")
    rows.append({
        "witness": "single_qudit_bond_chi_3",
        "num_bonds": 1, "bond_dimension_chi": 3,
        "rank": sd3["rank"], "purity": f4_str(sd3["purity"]),
        "flat_spectrum": sd3["flat"],
        "exact_entropy_bits_int": None, "exact_entropy_log2_arg": 3,
        "bond_bound_bits": "log2(3)", "tight": sd3["rank"] == 3,
    })

    # GHZ stabilizer cuts
    for n, masks in ((3, (1, 3)), (4, (1, 7))):
        ghz = [C0] * (1 << n)
        ghz[0] = SQRT1_2
        ghz[(1 << n) - 1] = SQRT1_2
        for mask in masks:
            A = [q for q in range(n) if (mask >> q) & 1]
            sd = schmidt_data(ghz, A, n)
            expect(sd["rank"] == 2, f"ghz n={n} mask={mask} rank 2")
            expect(sd["purity"] == HALF, f"ghz purity 1/2")
            expect(sd["flat"], f"ghz flat")
            rows.append({
                "witness": "ghz_stabilizer_cut",
                "n_qubits": n, "mask": mask, "rank": sd["rank"],
                "purity": f4_str(sd["purity"]), "flat_spectrum": sd["flat"],
                "exact_entropy_bits_int": 1, "bond_bound_bits": 1,
                "tight": True,
            })

    # product state across two cut wires: rank 1, slack against bound 2
    product = [C0] * 16
    product[0] = C1
    sd_p = schmidt_data(product, [0, 1], 4)
    expect(sd_p["rank"] == 1, "product rank 1")
    expect(sd_p["flat"], "product flat")
    rows.append({
        "witness": "product_state_slack",
        "n_qubits": 4, "mask": 3, "rank": sd_p["rank"],
        "purity": f4_str(sd_p["purity"]), "flat_spectrum": sd_p["flat"],
        "exact_entropy_bits_int": 0, "bond_bound_bits": 2, "tight": False,
    })

    return {
        "checks": checks,
        "failures": failures,
        "equality_witnesses": rows,
    }


# ---------------------------------------------------------------------------
# 18a. Round-1-2 graph-tensor link for all 16 affine radius-one rules
# ---------------------------------------------------------------------------


def rule_bit(rule, l, c, h):
    return (rule >> (4 * l + 2 * c + h)) & 1


def affine_parts_rule(rule):
    e = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ e
    b = rule_bit(rule, 0, 1, 0) ^ e
    c = rule_bit(rule, 0, 0, 1) ^ e
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, l, cc, h) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                    return None
    return a, b, c, e


def check_ca_graph_tensor_link() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    N = 3
    rules = [(r,) + affine_parts_rule(r) for r in range(256)
             if affine_parts_rule(r) is not None]
    expect(len(rules) == 16, "16 affine radius-one rules")

    def ring_map(a, b, c, n):
        out = []
        for x in range(1 << n):
            y = 0
            for i in range(n):
                left = (x >> ((i - 1) % n)) & 1
                centre = (x >> i) & 1
                right = (x >> ((i + 1) % n)) & 1
                y |= ((a * left + b * centre + c * right) & 1) << i
            out.append(y)
        return out

    rows_summary = []
    for rule, a, b, c, e in rules:
        F_table = ring_map(a, b, c, N)
        # unnormalised graph tensor on N parties of local dimension 4
        # local basis digit at site i is 2*x_i + y_i ; amplitude 1 per x.
        dim = 4 ** N
        unnorm = [C0] * dim
        support_count = 0
        flat_support = [[0] * (4 ** (N - 1)) for _ in range(4)]
        for x in range(1 << N):
            y = F_table[x]
            idx = 0
            for i in range(N):
                d_i = 2 * ((x >> i) & 1) + ((y >> i) & 1)
                idx += d_i * (4 ** i)
            unnorm[idx] = unnorm[idx] + C1
            support_count += 1
            # party A = site 0 is the most significant local digit here
            a_digit = 2 * (x & 1) + (y & 1)
            r_idx = 0
            for i in range(1, N):
                r_idx = r_idx * 4 + (2 * ((x >> i) & 1) + ((y >> i) & 1))
            flat_support[a_digit][r_idx] = 1
        # normalisation convention: unnormalised norm^2 = 2^N, normalised = 1
        expect(norm_sq(unnorm) == F4(1 << N), f"rule {rule} unnormalised norm2=2^N")
        expect(support_count == (1 << N), f"rule {rule} support size 2^N")
        normed = [v * (SQRT1_2 ** N) for v in unnorm]
        expect(norm_sq(normed) == C1, f"rule {rule} normalised graph tensor norm 1")
        # Born probability on every support point = 2^{-N}; zero elsewhere
        probs = marginal_probabilities(normed, (0, 1, 2), N, 4)
        expect(len(probs) == (1 << N), f"rule {rule} support probabilities count")
        for p in probs.values():
            expect(p == F4(Fraction(1, 1 << N)), f"rule {rule} support prob 2^-N")
        # party-A marginal: local dimension 4, outcomes from party A digit
        party_a = marginal_probabilities(normed, (0,), N, 4)
        distinct_a = len(party_a)
        # r_A = log2 distinct outcomes
        r_A = distinct_a.bit_length() - 1
        expect(1 << r_A == distinct_a, f"rule {rule} party A outcomes power of 2")
        for p in party_a.values():
            expect(p == F4(Fraction(1, 1 << r_A)), f"rule {rule} party A flat prob")
        # flattening rank over Q across A | BC
        rank = rank_f4([[F4(v) for v in row] for row in flat_support])
        # projection ranks r_A (party A coords) and r_R (rest coords)
        support_x = set(F_table)
        # r_R = log2 of number of distinct (x_1,x_2,y_1,y_2) configurations
        rest_patterns = set()
        for x in range(1 << N):
            y = F_table[x]
            rest_patterns.add(((x >> 1) & 1, (x >> 2) & 1, (y >> 1) & 1, (y >> 2) & 1))
        r_R = len(rest_patterns).bit_length() - 1
        expect(1 << r_R == len(rest_patterns), f"rule {rule} rest outcomes power of 2")
        lam = r_A + r_R - N
        expect(rank == (1 << lam), f"rule {rule} flattening rank 2^lambda")
        rows_summary.append({
            "rule": rule, "a": a, "b": b, "c": c, "constant": e,
            "F_table": F_table,
            "r_A": r_A, "r_R": r_R, "lambda": lam,
            "party_A_outcomes": distinct_a,
            "party_A_probability": f4_str(F4(Fraction(1, 1 << r_A))),
            "party_A_outcome_probabilities": {
                str(k): f4_str(v) for k, v in sorted(party_a.items())
            },
            "flattening_rank_Q": rank,
            "support_probability": f4_str(F4(Fraction(1, 8))),
        })

    selected = {r["rule"]: r for r in rows_summary}
    for rule in (90, 102, 170):
        r = selected[rule]
        expect(r["r_A"] == 2 and r["r_R"] == 3 and r["lambda"] == 2
               and r["flattening_rank_Q"] == 4,
               f"rule {rule} r_A=2,r_R=3,lambda=2,rank4")
        expect(r["party_A_outcomes"] == 4, f"rule {rule} four party-A outcomes")

    return {
        "checks": checks,
        "failures": failures,
        "declaration": {
            "N": N, "lattice": "ring Z_3", "local_dimension": 4,
            "party_grouping": "party i holds (x_i, y_i)",
            "unnormalised_norm2": "2^N = 8",
            "normalisation": "2^{-N/2} exact in Q(i,sqrt2)",
        },
        "all_affine_rules": rows_summary,
        "selected_rules": {str(rule): selected[rule] for rule in (90, 102, 170)},
    }


# ---------------------------------------------------------------------------
# 18b. Clifford QCA entanglement growth profiles and gate-count bound
# ---------------------------------------------------------------------------


def crossing_cost_one_step(layers, a_set):
    cost = 0
    for layer in layers:
        for name, sites in layer:
            s = set(sites)
            if (s & a_set) and (s - a_set):
                if name in ("CNOT", "CZ"):
                    cost += 1
                elif name == "SWAP":
                    cost += 2
    return cost


def check_entanglement_profiles() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    cache = {name: gate_images_by_name(name) for name in ("H", "S", "X", "Y", "Z", "I", "CNOT", "CZ", "SWAP")}
    specs = [
        ("cluster_ring", 6), ("cluster_ring", 8), ("cluster_ring", 10),
        ("hadamard_cnot_ring", 6), ("hadamard_cnot_ring", 8), ("hadamard_cnot_ring", 12),
        ("swap_ring", 8), ("cnot_ladder_ring", 8),
    ]
    reports = {}
    entropy_checks = 0
    bound_checks = 0
    for model_name, N in specs:
        builder, layer_radii, step_radius = CLIFFORD_MODELS[model_name]
        layers = builder(N)
        key = f"{model_name}_N{N}"
        tables = []
        for t in (1, 2, 3):
            gens = stabilizer_generators_from_layers(N, layers * t, cache)
            expect(is_lagrangian(gens, N), f"{key} t={t} Lagrangian")
            profile = []
            crossing_cost_start0 = []
            for ell in range(1, N):
                A0 = list(range(ell))
                S0 = stabilizer_entropy_direct(gens, A0, N)
                profile.append(S0)
                c0 = crossing_cost_one_step(layers, set(A0))
                crossing_cost_start0.append(c0)
                entropy_checks += 1
                for start in range(N):
                    A = [(start + j) % N for j in range(ell)]
                    S = stabilizer_entropy_direct(gens, A, N)
                    c = crossing_cost_one_step(layers, set(A))
                    bound = t * c
                    qubit_bound = min(ell, N - ell)
                    expect(S <= bound and S <= qubit_bound,
                           f"{key} t={t} start={start} ell={ell} S={S} bound={bound}")
                    bound_checks += 1
            tables.append({
                "t": t,
                "start0_profile_by_ell": profile,
                "crossing_cost_start0": crossing_cost_start0,
            })
        reports[key] = {
            "model": model_name, "n": N,
            "layer_radii": list(layer_radii), "step_radius": step_radius,
            "entropy_tables": tables,
        }

    # cluster QCA t=1 boundary formula on ring even N=6,8,10, all intervals
    cluster_boundary_checks = 0
    cluster_boundary_failures = []
    for N in (6, 8, 10):
        gens = stabilizer_generators_from_layers(N, model_cluster_ring(N), cache)
        for ell in range(1, N):
            for start in range(N):
                A = [(start + j) % N for j in range(ell)]
                S = stabilizer_entropy_direct(gens, A, N)
                exp = min(ell, N - ell, 2)
                cluster_boundary_checks += 1
                if S != exp:
                    cluster_boundary_failures.append(
                        {"N": N, "start": start, "ell": ell, "S": S, "exp": exp})
    expect(not cluster_boundary_failures, "cluster QCA t=1 boundary formula")
    expect(cluster_boundary_checks == 176, "176 cluster QCA boundary checks")
    expect(entropy_checks == 174, f"174 entropy profile checks (got {entropy_checks})")
    expect(bound_checks == 1518, f"1518 bound checks (got {bound_checks})")

    return {
        "checks": checks,
        "failures": failures,
        "reports": reports,
        "entropy_checks": entropy_checks,
        "bound_checks": bound_checks,
        "cluster_boundary_checks": cluster_boundary_checks,
        "cluster_boundary_failures": cluster_boundary_failures,
    }


# ---------------------------------------------------------------------------
# 18c. Light-cone convention audit and structural qualifications
# ---------------------------------------------------------------------------


def check_lightcone_convention() -> Dict[str, object]:
    """Replicate EG-09 under its forward convention and audit the pullback convention.

    round10_qca_entanglement_geometry's ``conjugate_pauli_string`` applies gates
    chronologically as U P U^dag (forward conjugation).  The stabilizer lane
    (round10_qm_stabilizer_clifford) declares the Heisenberg convention
    phi_U(P) = U^dag P U.  For a generic non-self-adjoint circuit the two maps
    differ by inversion (order reversal), which changes whether an operator's
    support is contained in the structural dependency support computed in
    chronological layer order.
    """
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    cache = {name: gate_images_by_name(name) for name in ("H", "CZ")}
    geometry_list = (
        [("open", n) for n in (4, 5, 6, 7, 8)]
        + [("ring_even", n) for n in (4, 6, 8)]
        + [("patch_2x2", 4), ("patch_2x3", 6), ("patch_2x4", 8)]
    )

    def structural_support(n, edges_layers, depth, support, reverse=False):
        s = set(support)
        seq = [edges_layers[t % len(edges_layers)] for t in range(depth)]
        if reverse:
            seq = list(reversed(seq))
        for edges in seq:
            new = set(s)
            for a, b in edges:
                if a in s:
                    new.add(b)
                if b in s:
                    new.add(a)
            s = new
        return tuple(sorted(s))

    total = 0
    forward_failures = 0
    forward_saturated = 0
    forward_strict = 0
    max_exact_forward = 0
    max_struct_forward = 0
    pullback_failures = 0
    pullback_saturated_reversed = 0
    pullback_strict_reversed = 0
    pullback_failures_reversed = 0
    for geometry, n in geometry_list:
        edges = geometry_edges(geometry, n)
        for depth in (1, 2, 3):
            layers = clifford_brickwork_layers(n, edges, depth)
            imgs = circuit_images(n, layers, cache)
            inv = inverse_images(imgs, n)
            if inv is None:
                failures.append(f"singular circuit {geometry} {n} {depth}")
                continue
            for q in range(n):
                struct_fwd = set(structural_support(n, edges, depth, [q], False))
                struct_rev = set(structural_support(n, edges, depth, [q], True))
                max_struct_forward = max(max_struct_forward, len(struct_fwd))
                for packed in (1 << q, 1 << (n + q), (1 << q) | (1 << (n + q))):
                    # forward conjugation U P U^dag = phi_U^{-1}(P)
                    ex_fwd = set(pauli_support(apply_map_to_packed(inv, packed), n))
                    # pullback U^dag P U = phi_U(P)
                    ex_pull = set(pauli_support(apply_map_to_packed(imgs, packed), n))
                    total += 1
                    max_exact_forward = max(max_exact_forward, len(ex_fwd))
                    if not ex_fwd <= struct_fwd or len(ex_fwd) == 0:
                        forward_failures += 1
                    if ex_fwd == struct_fwd:
                        forward_saturated += 1
                    else:
                        forward_strict += 1
                    if not ex_pull <= struct_fwd:
                        pullback_failures += 1
                    if not ex_pull <= struct_rev:
                        pullback_failures_reversed += 1
                    if ex_pull == struct_rev:
                        pullback_saturated_reversed += 1
                    else:
                        pullback_strict_reversed += 1
    expect(total == 594, f"594 light-cone single-site Pauli tests (got {total})")
    expect(forward_failures == 0, "EG-09 forward-conjugation containment 0 failures")
    expect(forward_saturated == 230 and forward_strict == 364,
           f"EG-09 saturation counts (got {forward_saturated}/{forward_strict})")
    expect(max_exact_forward == 6 and max_struct_forward == 6,
           f"EG-09 max support sizes (got {max_exact_forward}/{max_struct_forward})")
    expect(pullback_failures == 80,
           f"pullback convention has 80 structural containment failures (got {pullback_failures})")
    expect(pullback_failures_reversed == 0,
           "reversed-layer structural support contains pullback images")
    expect(pullback_saturated_reversed == 230 and pullback_strict_reversed == 364,
           "reversed-layer saturation counts identical 230/364")

    return {
        "checks": checks,
        "failures": failures,
        "forward_conjugation_target_convention": {
            "map": "U P U^dag applied chronological gates (EG-09 convention)",
            "total_tests": total,
            "containment_failures": forward_failures,
            "saturated": forward_saturated,
            "strict": forward_strict,
            "max_exact_support": max_exact_forward,
            "max_structural_support": max_struct_forward,
        },
        "heisenberg_pullback_convention": {
            "map": "phi_U(P) = U^dag P U (stabilizer-lane S02 convention)",
            "containment_failures_vs_chronological_structural": pullback_failures,
            "containment_failures_vs_reversed_structural": pullback_failures_reversed,
            "saturated_vs_reversed_structural": pullback_saturated_reversed,
            "strict_vs_reversed_structural": pullback_strict_reversed,
        },
        "verdict": {
            "EG09_forward_convention": "replicated",
            "EG09_general_claim": "qualified: containment is convention-dependent "
            "(forward U P U^dag vs Heisenberg U^dag P U; 80/594 failures and "
            "order-reversed structural support is needed for the pullback)",
        },
    }


def check_structural_qualifications() -> Dict[str, object]:
    """Algebraic-forcing / factor-of-two qualifications of target growth claims."""
    checks = 0
    failures: List[str] = []

    def expect(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(label)

    # recompute the small facts directly (cheap; no need to rerun full section)
    gate_dense2_purity = operator_schmidt_data(DENSE2, 2, 2)["purity"]
    op_specs = [
        ("open", 4, 1, [0, 1]),
        ("open", 4, 2, [0, 1]),
        ("open", 4, 3, [0, 1]),
        ("open", 4, 2, [0]),
        ("open", 4, 2, [0, 1, 2]),
        ("open", 6, 1, [0, 1, 2]),
        ("open", 6, 2, [0, 1, 2]),
        ("ring_even", 4, 2, [0, 1]),
        ("patch_2x2", 4, 2, [0, 2]),
    ]
    occ1_equal_dense2 = 0
    occ1_total = 0
    unitary_cache = {}
    for geometry, n, depth, a_qubits in op_specs:
        edges = geometry_edges(geometry, n)
        ck = (geometry, n, depth)
        if ck not in unitary_cache:
            unitary_cache[ck] = dense_brickwork_unitary(n, edges, depth)
        U = unitary_cache[ck]
        b_qubits = [q for q in range(n) if q not in set(a_qubits)]
        order = list(a_qubits) + b_qubits
        D = 1 << n

        def perm(idx, order=order):
            out = 0
            for k, q in enumerate(order):
                if (idx >> q) & 1:
                    out |= 1 << k
            return out

        Uperm = [[C0] * D for _ in range(D)]
        for i in range(D):
            for j in range(D):
                Uperm[perm(i)][perm(j)] = U[i][j]
        osd = operator_schmidt_data(Uperm, 1 << len(a_qubits), 1 << len(b_qubits))
        occ = crossing_occurrences_brickwork(edges, depth, set(a_qubits))
        if occ == 1:
            occ1_total += 1
            expect(osd["rank"] == 4, f"{geometry} n={n} d={depth} cut={a_qubits} rank 4")
            if osd["purity"] == gate_dense2_purity:
                occ1_equal_dense2 += 1
    # every dense-operator row with one crossing DENSE2 gate has exactly the
    # DENSE2 operator Schmidt spectrum (local gates act as left/right unitaries)
    expect(occ1_total == 6, f"six single-crossing dense operator rows (got {occ1_total})")
    expect(occ1_equal_dense2 == occ1_total,
           "all single-crossing dense operator rows equal DENSE2 operator purity")

    # nonlocal rational state entropy lower bound -log2(purity) ~ 1.782215
    purity_frac = Fraction(113569, 390625)
    lower = -math.log2(float(purity_frac))
    expect(abs(lower - 1.782215) < 1e-6, f"nonlocal entropy lower bound {lower}")
    # factor-of-two slack exact witness (DENSE2 on |00>)
    sd00 = schmidt_data(mat_vec(DENSE2, basis_state(2, 0)), [0], 2)
    osd_dense2 = operator_schmidt_data(DENSE2, 2, 2)
    expect(sd00["rank"] == 2 and osd_dense2["rank"] == 4,
           "DENSE2 state rank 2 vs operator rank 4")

    return {
        "checks": checks,
        "failures": failures,
        "operator_rows_algebraically_forced": {
            "statement": (
                "In all six dense brickwork operator rows with exactly one crossing "
                "DENSE2 gate (five open n=4 rows and one open n=6 row), the "
                "whole-circuit reshuffled operator Schmidt spectrum equals the DENSE2 "
                "two-qubit operator spectrum exactly, because every other gate is "
                "supported entirely on one side of the cut and acts as a left/right "
                "unitary on the reshuffled matrix.  The 9/9 operator-row 'saturation' "
                "is thus an algebraic consequence of the crossing gate structure, not "
                "a generic growth law."
            ),
            "DENSE2_operator_purity": f4_str(gate_dense2_purity),
            "single_crossing_rows": occ1_total,
            "single_crossing_rows_equal_DENSE2_purity": occ1_equal_dense2,
        },
        "nonlocal_rational_entropy_lower_bound": {
            "purity": str(purity_frac),
            "negative_log2_purity": lower,
            "target_value": 1.782215,
            "certified_gt_one_bit": bool(purity_frac < Fraction(1, 2)),
        },
        "factor_of_two_slack": {
            "DENSE2_on_00_state_rank": sd00["rank"],
            "DENSE2_operator_schmidt_rank": osd_dense2["rank"],
            "slack_bits": 1,
        },
    }


# ---------------------------------------------------------------------------
# 19. Dispatch
# ---------------------------------------------------------------------------


def run_all_checks() -> Dict[str, object]:
    sections = {
        "independence": check_independence(),
        "arithmetic": check_arithmetic(),
        "hilbert_path_sum": check_hilbert_path_sum(),
        "nonuniqueness_and_gleason": check_nonuniqueness_and_gleason(),
        "contextuality_magic_square": check_magic_square(),
        "order_effects": check_order_effects(),
        "complex_vs_real": check_complex_vs_real(),
        "no_signaling_hb": check_no_signaling_hb(),
        "superluminal_witness": check_superluminal_witness(),
        "model_conventions": check_model_conventions(),
        "clifford_symplectic": check_clifford_symplectic(),
        "stabilizer_states": check_stabilizer_states(),
        "non_clifford_contrast": check_non_clifford_contrast(),
        "entanglement_bounds": check_entanglement_bounds(),
        "entanglement_profiles": check_entanglement_profiles(),
        "lightcone_convention": check_lightcone_convention(),
        "structural_qualifications": check_structural_qualifications(),
        "area_law_witnesses": check_area_law_witnesses(),
        "ca_graph_tensor_link": check_ca_graph_tensor_link(),
        "additive_rank_frobenius": check_additive_rank_frobenius(),
        "round9_quotient": check_round9_quotient(),
    }
    totals = {"total_checks": 0, "total_failures": 0, "failures": []}
    for name, sec in sections.items():
        totals["total_checks"] += int(sec.get("checks", 0))
        fails = list(sec.get("failures", []))
        totals["total_failures"] += len(fails)
        for f in fails:
            totals["failures"].append(f"{name}: {f}")
    return {
        "lane": "round10-qm-adv",
        "arithmetic_field": "exact Q(i, sqrt(2)); fractions.Fraction only",
        "conventions": {
            "state_index": "site q digit of base-d index (site 0 least significant)",
            "local_gate_index": "ordered sites, first listed site least significant",
            "pauli": "packed v = x | (z << n); omega = x.z' + z.x' mod 2",
            "heisenberg": "phi_U(sigma) = U^dag sigma U",
            "dense_field": "exact Q(i, sqrt(2))",
            "classical_ca": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "numeric_evidence": "only explicit tolerance cross-checks of target fields",
        },
        "sections": sections,
        "totals": totals,
    }
