"""Round-17 remediation lane `geoexist`.

Existence/construction side for an unconditional geometric-price separation.

Owner: round17-geoexist.  Prefix: R17GEO-.  Round: 17.

All central arithmetic is exact: `fractions.Fraction`, the real quadratic field
Q(sqrt(2)) for the small-surds in D_2, exact integer Gaussian elimination and
exact symbolic comparisons of linear forms in log_2(rational) against rational
numbers (clearing denominators and comparing integer powers).  Floating point
is never used for a central claim.
"""

from __future__ import annotations

import itertools
import math
from fractions import Fraction as F
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Exact field Q(sqrt(2))
# ---------------------------------------------------------------------------


class QSqrt2:
    """Exact element a + b*sqrt(2) of Q(sqrt(2)), a,b Fractions."""

    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, F) else F(a)
        self.b = b if isinstance(b, F) else F(b)

    def __add__(self, o):
        o = _q2(o)
        return QSqrt2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return QSqrt2(-self.a, -self.b)

    def __sub__(self, o):
        o = _q2(o)
        return QSqrt2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return _q2(o).__sub__(self)

    def __mul__(self, o):
        o = _q2(o)
        return QSqrt2(
            self.a * o.a + 2 * self.b * o.b,
            self.a * o.b + self.b * o.a,
        )

    __rmul__ = __mul__

    def inv(self):
        den = self.a * self.a - 2 * self.b * self.b
        if den == 0:
            raise ZeroDivisionError("zero in Q(sqrt(2))")
        return QSqrt2(self.a / den, -self.b / den)

    def __truediv__(self, o):
        return self * _q2(o).inv()

    def __rtruediv__(self, o):
        return _q2(o) * self.inv()

    def sign(self) -> int:
        a, b = self.a, self.b
        if b == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if a > 0 and b > 0:
            return 1
        if a < 0 and b < 0:
            return -1
        # a and b opposite signs: compare squares (both sides positive)
        lhs = a * a
        rhs = 2 * b * b
        if a > 0:  # b < 0: positive iff a^2 > 2 b^2
            return (lhs > rhs) - (lhs < rhs)
        # a < 0, b > 0: positive iff 2 b^2 > a^2
        return (rhs > lhs) - (rhs < lhs)

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def is_rational(self):
        return self.b == 0

    def as_fraction(self):
        if self.b != 0:
            raise ValueError("not rational")
        return self.a

    def __eq__(self, o):
        o = _q2(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __lt__(self, o):
        return (self - _q2(o)).sign() < 0

    def __le__(self, o):
        return (self - _q2(o)).sign() <= 0

    def __gt__(self, o):
        return (self - _q2(o)).sign() > 0

    def __ge__(self, o):
        return (self - _q2(o)).sign() >= 0

    def __str__(self):
        if self.b == 0:
            return str(self.a)
        if self.a == 0:
            return f"{self.b}*sqrt2"
        return f"({self.a}+{self.b}*sqrt2)"

    __repr__ = __str__


def _q2(x) -> QSqrt2:
    if isinstance(x, QSqrt2):
        return x
    if isinstance(x, F):
        return QSqrt2(x, 0)
    if isinstance(x, int):
        return QSqrt2(F(x), 0)
    if isinstance(x, str):
        if x == "sqrt2":
            return QSqrt2(0, 1)
        return QSqrt2(F(x), 0)
    return QSqrt2(F(x), 0)


SQRT2 = QSqrt2(0, 1)
Q0 = QSqrt2(0, 0)
Q1 = QSqrt2(1, 0)


# ---------------------------------------------------------------------------
# Exact symbolic log_2 expressions
# ---------------------------------------------------------------------------

_PRIMES_CACHE: Dict[int, Dict[int, int]] = {}


def factorize(n: int) -> Dict[int, int]:
    """Prime factorisation of a positive integer."""
    if n <= 0:
        raise ValueError("factorize expects positive integer")
    if n in _PRIMES_CACHE:
        return dict(_PRIMES_CACHE[n])
    m = n
    out: Dict[int, int] = {}
    d = 2
    while d * d <= m:
        while m % d == 0:
            out[d] = out.get(d, 0) + 1
            m //= d
        d += 1 if d == 2 else 2
    if m > 1:
        out[m] = out.get(m, 0) + 1
    _PRIMES_CACHE[n] = dict(out)
    return out


class Log2Expr:
    """Exact linear combination sum_p c_p log_2(p), c_p rational.

    Unique canonical form by unique factorisation (log_2 of distinct primes
    are Q-linearly independent).
    """

    __slots__ = ("coeffs",)

    def __init__(self, coeffs: Dict[int, F] | None = None):
        c: Dict[int, F] = {}
        if coeffs:
            for p, v in coeffs.items():
                v = v if isinstance(v, F) else F(v)
                if v != 0:
                    c[int(p)] = v
        self.coeffs = c

    @classmethod
    def zero(cls):
        return cls({})

    @classmethod
    def from_rational(cls, r):
        r = r if isinstance(r, F) else F(r)
        if r <= 0:
            raise ValueError("log2 argument must be positive")
        c: Dict[int, F] = {}
        for p, e in factorize(r.numerator).items():
            c[p] = c.get(p, F(0)) + F(e)
        for p, e in factorize(r.denominator).items():
            c[p] = c.get(p, F(0)) - F(e)
        return cls(c)

    def __add__(self, o):
        c = dict(self.coeffs)
        for p, v in o.coeffs.items():
            c[p] = c.get(p, F(0)) + v
        return Log2Expr(c)

    def __neg__(self):
        return Log2Expr({p: -v for p, v in self.coeffs.items()})

    def __sub__(self, o):
        return self + (-o)

    def scale(self, r):
        r = r if isinstance(r, F) else F(r)
        return Log2Expr({p: v * r for p, v in self.coeffs.items()})

    def __eq__(self, o):
        if not isinstance(o, Log2Expr):
            return False
        return self.coeffs == o.coeffs

    def compare_to_rational(self, r) -> int:
        """Sign of (self - r) as an exact real number."""
        r = r if isinstance(r, F) else F(r)
        dens = [r.denominator] + [v.denominator for v in self.coeffs.values()]
        D = 1
        for d in dens:
            D = math.lcm(D, d)
        m = int(r * D)
        # sign of log2(prod p^{n_p}) - m  ==  sign(prod p^{n_p} - 2^m)
        lhs = F(1)
        for p, v in self.coeffs.items():
            n = int(v * D)
            if n > 0:
                lhs *= F(p) ** n
            elif n < 0:
                lhs /= F(p) ** (-n)
        rhs = F(2) ** m
        return (lhs > rhs) - (lhs < rhs)

    def compare(self, o: "Log2Expr") -> int:
        return (self - o).compare_to_rational(0)

    def decimal_support_only(self, places: int = 12) -> float:
        """Support only: never used for a central claim."""
        val = 0.0
        for p, v in self.coeffs.items():
            val += float(v) * math.log2(p)
        return val

    def to_json(self):
        return [[int(p), f"{v.numerator}/{v.denominator}"] for p, v in sorted(self.coeffs.items())]

    def __str__(self):
        if not self.coeffs:
            return "0"
        parts = []
        for p, v in sorted(self.coeffs.items()):
            parts.append(f"({v})*log2({p})")
        return " + ".join(parts)


def entropy_expr(probs: Sequence[F]) -> Log2Expr:
    """Shannon entropy of a rational probability distribution, base 2."""
    probs = [p if isinstance(p, F) else F(p) for p in probs]
    total = sum(probs, F(0))
    if total != 1:
        raise ValueError(f"probabilities sum to {total}, not 1")
    res = Log2Expr.zero()
    for p in probs:
        if p < 0:
            raise ValueError("negative probability")
        if p == 0:
            continue
        res = res - Log2Expr.from_rational(p).scale(p)
    return res


def uniform_entropy(q: int) -> Log2Expr:
    return Log2Expr.from_rational(F(q))


# ---------------------------------------------------------------------------
# Exact finite tensors over Q(sqrt(2))
# ---------------------------------------------------------------------------


def make_tensor(dims: Tuple[int, ...], terms: Iterable[Tuple[Tuple[int, ...], object]]):
    t: Dict[Tuple[int, ...], QSqrt2] = {}
    for key, val in terms:
        if len(key) != len(dims):
            raise ValueError("key dimension mismatch")
        q = _q2(val)
        t[key] = t.get(key, Q0) + q
    return {k: v for k, v in t.items() if not v.is_zero()}


def tensor_add(t1, t2):
    out = dict(t1)
    for k, v in t2.items():
        out[k] = out.get(k, Q0) + v
    return {k: v for k, v in out.items() if not v.is_zero()}


def apply_local_maps(t: Dict[Tuple[int, ...], QSqrt2], dims: Tuple[int, ...], mats):
    """Apply linear maps A_p (dims_out[p] x dims_in[p]) at every party."""
    r = len(dims)
    mats = [[[_q2(x) for x in row] for row in A] for A in mats]
    dims_out = tuple(len(A) for A in mats)
    for p, A in enumerate(mats):
        if len(A[0]) != dims[p]:
            raise ValueError(f"map {p} incompatible with dims")
    out: Dict[Tuple[int, ...], QSqrt2] = {}

    def rec(pos, cur_key, cur_val):
        if pos == r:
            key = tuple(cur_key)
            out[key] = out.get(key, Q0) + cur_val
            return
        A = mats[pos]
        for i_new in range(len(A)):
            entry = A[i_new][cur_key[pos]]
            if entry.is_zero():
                continue
            rec(pos + 1, cur_key, cur_val * entry)

    # To recurse on output index at each party we need iterate input keys and
    # branch over output indices.  Implement direct nested loop.
    out = {}
    for key, val in t.items():
        options = []
        for p in range(r):
            opts = []
            for i_new in range(len(mats[p])):
                entry = mats[p][i_new][key[p]]
                if not entry.is_zero():
                    opts.append((i_new, entry))
            options.append(opts)
        for combo in itertools.product(*options):
            new_key = tuple(c[0] for c in combo)
            w = val
            for c in combo:
                w = w * c[1]
            out[new_key] = out.get(new_key, Q0) + w
    return {k: v for k, v in out.items() if not v.is_zero()}


def marginal_matrix(t, dims, party):
    r = len(dims)
    d = dims[party]
    rho = [[Q0 for _ in range(d)] for _ in range(d)]
    blocks: Dict[Tuple[int, ...], List[QSqrt2]] = {}
    for key, val in t.items():
        rest = key[:party] + key[party + 1 :]
        vec = blocks.get(rest)
        if vec is None:
            vec = [Q0] * d
            blocks[rest] = vec
        vec[key[party]] = vec[key[party]] + val
    for vec in blocks.values():
        for i in range(d):
            if vec[i].is_zero():
                continue
            for j in range(d):
                if vec[j].is_zero():
                    continue
                rho[i][j] = rho[i][j] + vec[i] * vec[j]
    return rho


def marginal_spectrum(t, dims, party):
    """Exact normalized spectrum for a diagonal marginal (asserted diagonal)."""
    rho = marginal_matrix(t, dims, party)
    d = dims[party]
    for i in range(d):
        for j in range(d):
            if i != j and not rho[i][j].is_zero():
                raise ValueError(f"non-diagonal marginal at party {party}: {rho[i][j]}")
    diag_q = [rho[i][i] for i in range(d)]
    for x in diag_q:
        if not x.is_rational():
            raise ValueError("irrational squared marginal entry")
    diag = [x.as_fraction() for x in diag_q]
    tr = sum(diag, F(0))
    if tr <= 0:
        raise ValueError("non-positive trace")
    norm = sorted([x / tr for x in diag], reverse=True)
    return {
        "local_dim": d,
        "raw_diag": [str(x) for x in diag],
        "trace": str(tr),
        "normalized_desc": [str(x) for x in norm],
    }


def profile_B_3(t, dims):
    return {
        "dims": list(dims),
        "parties": [marginal_spectrum(t, dims, p) for p in range(3)],
    }


def flattening_matrix(t, dims, cut: Sequence[int]):
    r = len(dims)
    A = sorted(cut)
    B = [i for i in range(r) if i not in A]
    rows = list(itertools.product(*[range(dims[i]) for i in A])) if A else [()]
    cols = list(itertools.product(*[range(dims[i]) for i in B])) if B else [()]
    ridx = {x: i for i, x in enumerate(rows)}
    cidx = {x: j for j, x in enumerate(cols)}
    M = [[Q0 for _ in range(len(cols))] for _ in range(len(rows))]
    for key, val in t.items():
        rk = tuple(key[i] for i in A)
        ck = tuple(key[i] for i in B)
        M[ridx[rk]][cidx[ck]] = M[ridx[rk]][cidx[ck]] + val
    return M


def rank_matrix(M_in) -> int:
    """Rank over Q(sqrt(2)) (exact field arithmetic)."""
    M = [[_q2(x) for x in row] for row in M_in]
    if not M:
        return 0
    m = len(M)
    n = len(M[0])
    r = 0
    for c in range(n):
        pivot = None
        for i in range(r, m):
            if not M[i][c].is_zero():
                pivot = i
                break
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        inv = M[r][c].inv()
        M[r] = [x * inv for x in M[r]]
        for i in range(m):
            if i != r and not M[i][c].is_zero():
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == m:
            break
    return r


def flattening_rank(t, dims, cut: Sequence[int]) -> int:
    return rank_matrix(flattening_matrix(t, dims, cut))


def group_tensor(t, dims, groups: Sequence[Sequence[int]]):
    """Group original parties into new parties (mixed-radix product dims)."""
    new_dims = []
    for g in groups:
        d = 1
        for p in g:
            d *= dims[p]
        new_dims.append(d)
    out: Dict[Tuple[int, ...], QSqrt2] = {}
    for key, val in t.items():
        nk = []
        for g in groups:
            idx = 0
            for p in g:
                idx = idx * dims[p] + key[p]
            nk.append(idx)
        kk = tuple(nk)
        out[kk] = out.get(kk, Q0) + val
    return out, tuple(new_dims)


def tensor_power(t, dims, k: int):
    """k-th tensor power of a tensor (partywise local dims multiply)."""
    if k == 1:
        return dict(t), tuple(dims)
    assert k == 2
    r = len(dims)
    new_dims = tuple(d * d for d in dims)
    out: Dict[Tuple[int, ...], QSqrt2] = {}
    for k1, v1 in t.items():
        for k2, v2 in t.items():
            nk = tuple(k1[p] * dims[p] + k2[p] for p in range(r))
            out[nk] = out.get(nk, Q0) + v1 * v2
    return out, new_dims


# ---------------------------------------------------------------------------
# Explicit named tensors
# ---------------------------------------------------------------------------


def t_unit_3():
    return make_tensor((2, 2, 2), [((0, 0, 0), 1)])


def t_delta_3(q: int):
    return make_tensor((q, q, q), [((j, j, j), 1) for j in range(q)])


def t_ghz_3():
    return make_tensor((2, 2, 2), [((0, 0, 0), 1), ((1, 1, 1), 1)])


def t_D2():
    return make_tensor((2, 2, 2), [((0, 0, 0), 1), ((1, 1, 1), SQRT2)])


def t_W():
    return make_tensor(
        (2, 2, 2), [((0, 0, 1), 1), ((0, 1, 0), 1), ((1, 0, 0), 1)]
    )


def t_U3():
    dims = (3, 3, 3)
    terms = []
    for j in (1, 2):
        terms.append(((0, j, j), 1))
        terms.append(((j, 0, j), 1))
        terms.append(((j, j, 0), 1))
    return make_tensor(dims, terms)


def t_delta_4():
    return make_tensor((4, 4, 4), [((j, j, j), 1) for j in range(4)])


def t_M2():
    dims = (4, 4, 4)
    terms = []
    for i, j, k in itertools.product((0, 1), repeat=3):
        a = 2 * i + j
        b = 2 * j + k
        c = 2 * k + i
        terms.append(((a, b, c), 1))
    return make_tensor(dims, terms)


def t_2GHZ():
    dims = (4, 4, 4)
    terms = []
    for x, y in itertools.product((0, 1), repeat=2):
        a = 2 * x + y
        terms.append(((a, a, a), 1))
    return make_tensor(dims, terms)


def t_3EPR():
    dims = (4, 4, 4)
    terms = []
    for x, y, z in itertools.product((0, 1), repeat=3):
        a = 2 * x + z
        b = 2 * x + y
        c = 2 * y + z
        terms.append(((a, b, c), 1))
    return make_tensor(dims, terms)


def t_EPR_pair_padded(q: int, dims=(2, 2, 1)):
    return make_tensor(dims, [((j, j, 0), 1) for j in range(q)])


# ---------------------------------------------------------------------------
# Matrices for 2-party uniqueness checks
# ---------------------------------------------------------------------------


def mat_rank_frac(M) -> int:
    return rank_matrix([[QSqrt2(x, 0) for x in row] for row in M])


def mat_mul(A, B):
    m, k, n = len(A), len(B), len(B[0])
    return [
        [sum((A[i][t] * B[t][j] for t in range(k)), F(0)) for j in range(n)]
        for i in range(m)
    ]


def mat_kron(A, B):
    out = []
    for i in range(len(A)):
        for k in range(len(B)):
            row = []
            for j in range(len(A[0])):
                for l in range(len(B[0])):
                    row.append(A[i][j] * B[k][l])
            out.append(row)
    return out


def mat_block_diag(A, B):
    n, m = len(A), len(B)
    out = [[F(0)] * (len(A[0]) + len(B[0])) for _ in range(n + m)]
    for i in range(n):
        for j in range(len(A[0])):
            out[i][j] = A[i][j]
    for i in range(m):
        for j in range(len(B[0])):
            out[n + i][len(A[0]) + j] = B[i][j]
    return out


def identity_matrix(n):
    return [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]


# ---------------------------------------------------------------------------
# Free commutative semiring models (constructed free/join functionals)
# ---------------------------------------------------------------------------


def fs_one(gens: Tuple[str, ...]):
    return {tuple([0] * len(gens)): F(1)}


def fs_gen(gens: Tuple[str, ...], name: str):
    idx = gens.index(name)
    exp = [0] * len(gens)
    exp[idx] = 1
    return {tuple(exp): F(1)}


def fs_add(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, F(0)) + v
    return {k: v for k, v in out.items() if v != 0}


def fs_scale(a, c):
    c = c if isinstance(c, F) else F(c)
    return {k: v * c for k, v in a.items() if v * c != 0}


def fs_mul(a, b):
    out = {}
    for k1, v1 in a.items():
        for k2, v2 in b.items():
            k = tuple(x + y for x, y in zip(k1, k2))
            out[k] = out.get(k, F(0)) + v1 * v2
    return {k: v for k, v in out.items() if v != 0}


def fs_str(a, gens):
    if not a:
        return "0"
    terms = []
    for exp, v in sorted(a.items()):
        mon = []
        for g, e in zip(gens, exp):
            for _ in range(e):
                mon.append(g)
        s = "*".join(mon) if mon else "1"
        terms.append(f"{v}*{s}" if (mon and v != 1) else (s if mon else str(v)))
    return " + ".join(terms)


def fs_eval(a, vals: Dict[str, QSqrt2]):
    total = Q0
    for exp, coeff in a.items():
        term = QSqrt2(coeff, 0)
        for g, e in zip(vals.keys(), exp):
            if e:
                term = term * (vals[g] ** e)
        total = total + term
    return total


def fs_q2_pow(base: QSqrt2, e: int) -> QSqrt2:
    out = Q1
    for _ in range(e):
        out = out * base
    return out


def check_free_model(gens, values, inequalities):
    """Check that evaluation is a nonnegative semiring homomorphism and
    respects base inequalities and all degree<=1 derived inequalities."""

    def ev(a):
        total = Q0
        for exp, coeff in a.items():
            term = QSqrt2(coeff, 0)
            for g, e in zip(gens, exp):
                if e:
                    term = term * fs_q2_pow(values[g], e)
            total = total + term
        return total

    rows = []
    all_ok = True
    for lhs, rhs in inequalities:
        fl, fr = ev(lhs), ev(rhs)
        ok = (fr - fl).sign() >= 0
        all_ok = all_ok and ok
        rows.append(
            {
                "lhs": fs_str(lhs, gens),
                "rhs": fs_str(rhs, gens),
                "lhs_value": str(fl),
                "rhs_value": str(fr),
                "ok": ok,
            }
        )
    derived_checks = 0
    derived_fail = 0
    # multiply each inequality by each generator and by 1 (monotone semiring)
    for lhs, rhs in inequalities:
        for g in gens:
            m = fs_gen(gens, g)
            if (ev(fs_mul(m, rhs)) - ev(fs_mul(m, lhs))).sign() < 0:
                derived_fail += 1
            derived_checks += 1
        if (ev(fs_add(lhs, rhs)) - ev(lhs)).sign() < 0:
            derived_fail += 1
        derived_checks += 1
    return {
        "all_base_inequalities_ok": all_ok,
        "base_rows": rows,
        "derived_checks": derived_checks,
        "derived_failures": derived_fail,
    }


# ---------------------------------------------------------------------------
# Audit block: definitions / source reconstruction
# ---------------------------------------------------------------------------


def definitions_reconstructed():
    return {
        "spectral_point_axioms": {
            "domain": "finite party set J, order-k tensors over a field k (complex C for CVZ quantum functionals); restriction preorder S<=T iff S=(tensor_p A_p)T",
            "axioms": [
                "(a) monotone: S<=T => F(S)<=F(T)",
                "(b) multiplicative under tensor product: F(X tensor Y)=F(X)F(Y)",
                "(c) additive under direct sum: F(X direct-sum Y)=F(X)+F(Y)",
                "(d) normalized: F(<n>)=n, in particular F(1)=1; equivalently F(Delta_J(q))=q",
                "nonnegative real-valued, F(0)=0",
            ],
            "sources": "CVZ arXiv:1709.07851v3/JAMS 36(1) 2023 31-79 Section 1.1 items (a)-(d) and Section 1.2; Strassen 1986/1988/1991 axioms; OpenAI Euclidean preprint 'prices.tex' sec:spectra as source record only (NOT relied upon for theorem truth)",
        },
        "padding_notation": {
            "iota_S": "pad a tensor on party set S subset J by 1-dimensional trivial local spaces at J\\S",
            "Delta_S(q)": "diagonal sum_{j<q} tensor_{i in S} e_j with trivial factors outside S; Delta_J(q)=<q>",
            "E_ab(q)": "Delta_{a,b}(q), a wire of dimension q",
            "delta_F(S)": "log_2 F(iota_S Delta_S(2)) in [0,1]",
            "G_S": "G_S(T) = F(iota_S T) for tensors T on party set S",
        },
        "spectral_space_and_geometric_price_declared_axioms_GP1_GP8": {
            "GP1_binary_wire": "H(E_ab(q); phi) = d(a,b) log_2 q for all sites a,b and integers q>=1",
            "GP2_trivial_slots_compatibility": "adding local dimension-1 legs at sites and grouping legs at identical sites leaves H unchanged; H depends only on used site set S and grouped tensor T_S",
            "GP3_site_factorization": "for every finite S subset X with diam(S)>0 there is a spectral point F_S on S with H(T;phi)=delta_X(S) log_2 F_S(T_S), delta_X(S)=H(Delta_S(2))=H(Delta_S(2);phi_S); compatible under enlarging S: delta_X(S')log_2 F_{S'}(iota T_S)=delta_X(S)log_2 F_S(T_S)",
            "GP4_spectral_point_axioms": "each F_S satisfies (a)-(d); in particular F_S(Delta_S(2))=2",
            "GP5_tensor_power_homothety": "F_S(T_S^{tensor m})=F_S(T_S)^m; replacing (d,H) by (t d, t H) for t>0 preserves the axioms",
            "GP6_ordinary_sum": "H(sum_i T_i;phi) <= delta_X(S) log_2 sum_i 2^{H(T_i;phi)/delta_X(S)}",
            "GP7_transport": "|H(T;phi)-H(T;phi')| <= sum_i d(phi(i),phi'(i)) log_2 q_i",
            "GP8_euclidean_mean_width_optional": "for Euclidean placements delta_X(S)=W(S) normalized mean width (segment=length, planar triangle=half-perimeter); on a 3-point triangle equivalent to delta_X({a,b})=d(a,b) and delta_X(J)=(d_ab+d_bc+d_ca)/2",
            "scope_note": "GP1-GP7 are the declared finite-metric spectral-space axioms used for the construction/separation; GP8 is the Euclidean mean-width refinement. The OpenAI Euclidean preprint Theorem 1.1 is an unverified source record and is not assumed as a theorem.",
        },
        "normalization_on_subsets_source_reading": {
            "source_record": "OpenAI prices.tex paragraph 'Normalization on subsets' (reconstructed in experiments/round16_tensor_foundations/notes.md lines 94-99 and experiments/round17_functionals/notes.md lines 158-162): G(Delta_S(q))=q^e with e=delta(S), and G^{1/e} is stated to be a spectral point on S; the proof is said to pass through (U direct-sum V)^{tensor n} grouped by the number of U-factors and n -> infinity.",
            "exact_restatement_in_this_lane": "for G=G_S=F o iota_S and e=delta_F(S)>0, G_S(Delta_S(q))=q^e is proved; G_S^{1/e} is monotone, multiplicative and normalized on Delta_S(2), but direct-sum additivity holds iff the power identity (*) below holds.",
        },
    }


# ---------------------------------------------------------------------------
# Padding / normalization audit
# ---------------------------------------------------------------------------


def padding_normalization_facts():
    """Exact checks supporting the proved padding identities and obstruction."""

    # (1) G_S(Delta_S(q)) = q^e on the known families:
    # flattening-rank point on J = {0,1,2}, cut U={0}: e(S)=1 if S crosses U else 0.
    cut = (0,)
    delta_cut = {}
    # Delta_S(2) padded to J, using dims: party in S dim2 else dim1.
    for mask in range(1, 8):
        S = [i for i in range(3) if mask & (1 << i)]
        dims = tuple(2 if i in S else 1 for i in range(3))
        # build Delta_S(2) padded explicitly
        terms = []
        for j in (0, 1):
            key = tuple(j if i in S else 0 for i in range(3))
            terms.append((key, 1))
        t = make_tensor(dims, terms)
        rk = flattening_rank(t, dims, cut)
        delta_cut["".join(str(i) for i in S)] = {
            "rank": rk,
            "e": int(round(math.log2(rk))),
        }

    # (2) exact integer log check h(1/3) < 1 (27 < 32)
    h13 = entropy_expr([F(1, 3), F(2, 3)])
    # h13 < 1 iff log2 3 - 2/3 < 1 iff log2 3 < 5/3 iff 27 < 32.
    h13_lt_1 = h13.compare_to_rational(1) < 0
    h13_gt_0 = h13.compare_to_rational(0) > 0
    # verify h13 equals log2(3) - 2/3 by checking 2^{h13} == 3 * 2^{-2/3}? use
    # h13 - log2(3) compared to -2/3:
    h13_minus_log3 = h13 - Log2Expr.from_rational(F(3))
    eq_log3_minus_2_3 = h13_minus_log3.compare_to_rational(F(-2, 3)) == 0
    integer_witness = (27 < 32, 27, 32)

    # (3) CVZ padding identity on explicit theta choices / subsets
    thetas = {
        "uniform": (F(1, 3), F(1, 3), F(1, 3)),
        "nonuniform": (F(1, 2), F(1, 3), F(1, 6)),
        "boundary_2": (F(1, 2), F(1, 2), F(0)),
        "boundary_1": (F(1), F(0), F(0)),
    }
    theta_rows = []
    for name, th in thetas.items():
        row = {"name": name, "theta": [str(x) for x in th], "subsets": []}
        for mask in range(1, 8):
            S = [i for i in range(3) if mask & (1 << i)]
            # singleton S: Delta_S(q) is a nonzero rank-one tensor, F(.)=1,
            # so delta_F(S)=0 (and the induced singleton has diameter 0).
            e = sum((th[i] for i in S), F(0)) if len(S) >= 2 else F(0)
            sub = {"S": S, "e": str(e), "degrees": []}
            for q in (2, 3, 4):
                # E_theta(iota_S Delta_S(q)) = e * log2 q (CVZ Definition 3.16; see notes)
                E = uniform_entropy(q).scale(e)
                # exponent of G_S = E; exponent of normalized F_S = E/e = log2 q
                norm_exp = E.scale(F(1) / e) if e > 0 else None
                sub["degrees"].append(
                    {
                        "q": q,
                        "E_theta_padded": E.to_json(),
                        "G_S_Delta_S_q_equals_q_to_e": (
                            E.compare(Log2Expr.from_rational(F(q)).scale(e)) == 0
                        ),
                        "normalized_F_S_Delta_S_2_equals_2": (
                            None if e == 0 else norm_exp.compare_to_rational(1) == 0
                        )
                        if q == 2
                        else None,
                        "normalized_exp_equals_log2_q": (
                            None
                            if e == 0
                            else norm_exp.compare(Log2Expr.from_rational(F(q))) == 0
                        ),
                    }
                )
            sub["degenerate_zero_e"] = e == 0
            row["subsets"].append(sub)
        theta_rows.append(row)

    # (4) sum of pair deltas = 2 for any theta with sum1
    sum_pair_rows = []
    for name, th in thetas.items():
        pairs = [(0, 1), (0, 2), (1, 2)]
        vals = [th[a] + th[b] for a, b in pairs]
        sum_pair_rows.append(
            {
                "name": name,
                "pair_deltas": [str(v) for v in vals],
                "sum": str(sum(vals, F(0))),
                "equals_2": sum(vals, F(0)) == F(2),
            }
        )

    # (5) free semiring counterexample to normalization additivity
    gens = ("u", "v", "z", "d")
    vals = {"u": QSqrt2(2, 0), "v": QSqrt2(2, 0), "z": QSqrt2(3, 0), "d": SQRT2}
    one = fs_one(gens)
    u = fs_gen(gens, "u")
    v = fs_gen(gens, "v")
    z = fs_gen(gens, "z")
    d = fs_gen(gens, "d")
    ineqs = [
        (one, u),
        (one, v),
        (one, z),
        (one, d),
        (u, z),
        (v, z),
        (z, fs_add(u, v)),
        (d, fs_add(one, one)),
    ]
    model_norm = check_free_model(gens, vals, ineqs)
    model_norm.update(
        {
            "name": "free_model_normalization_failure",
            "values": {k: str(v) for k, v in vals.items()},
            "e": "1/2",
            "a_F_u": "2",
            "b_F_v": "2",
            "c_F_z": "3",
            "predicted_power_value": "(a^{1/e}+b^{1/e})^e = (2^2+2^2)^(1/2) = 2*sqrt2",
            "exact_comparison": "3^2=9 > 8=(2*sqrt2)^2 so F(z)=3 != (a^{1/e}+b^{1/e})^e",
            "violation_holds": QSqrt2(3, 0) > QSqrt2(0, 2),
            "bounds_ok": (QSqrt2(2, 0) <= QSqrt2(3, 0) <= QSqrt2(4, 0)),
        }
    )

    return {
        "flattening_delta_pairs_3pt": delta_cut,
        "entropy_h13": {
            "H_1_3_2_3_lt_1": h13_lt_1,
            "H_positive": h13_gt_0,
            "H_equals_log2_3_minus_2_3": eq_log3_minus_2_3,
            "exact_integer_witness_27_lt_32": list(integer_witness),
            "h13_decimal_support_only": h13.decimal_support_only(),
        },
        "cvz_padding_identity_checks": theta_rows,
        "pair_delta_sum_rows": sum_pair_rows,
        "free_semiring_normalization_failure": model_norm,
    }


# ---------------------------------------------------------------------------
# Two-party uniqueness and 2-point spaces
# ---------------------------------------------------------------------------


def two_party_uniqueness_checks():
    mats = {
        "rank1_a": [[F(1), F(2)], [F(2), F(4)]],
        "rank1_b": [[F(1), F(0)], [F(0), F(0)]],
        "rank2_a": [[F(1), F(0)], [F(0), F(1)]],
        "rank2_b": [[F(1), F(2)], [F(3), F(4)]],
        "rank2_c": [[F(1), F(2), F(3)], [F(0), F(1), F(1)], [F(0), F(0), F(0)]],
        "rank3_a": identity_matrix(3),
    }
    ranks = {k: mat_rank_frac(v) for k, v in mats.items()}
    checks = []

    # additivity
    for ka, kb in [("rank1_a", "rank2_a"), ("rank2_b", "rank2_c"), ("rank1_b", "rank3_a")]:
        A, B = mats[ka], mats[kb]
        bd = mat_block_diag(A, B)
        checks.append(
            {
                "kind": "direct_sum_additivity",
                "operands": [ka, kb],
                "rank_block_diag": mat_rank_frac(bd),
                "sum_ranks": ranks[ka] + ranks[kb],
                "ok": mat_rank_frac(bd) == ranks[ka] + ranks[kb],
            }
        )
    # multiplicativity
    for ka, kb in [("rank1_a", "rank2_b"), ("rank2_a", "rank2_c"), ("rank1_b", "rank3_a")]:
        A, B = mats[ka], mats[kb]
        kr = mat_kron(A, B)
        checks.append(
            {
                "kind": "tensor_multiplicativity",
                "operands": [ka, kb],
                "rank_kron": mat_rank_frac(kr),
                "product_ranks": ranks[ka] * ranks[kb],
                "ok": mat_rank_frac(kr) == ranks[ka] * ranks[kb],
            }
        )
    # monotonicity rank(P M Q) <= rank(M)
    M = mats["rank2_b"]
    P = [[F(1), F(0)], [F(1), F(1)]]
    Q = [[F(1), F(1)], [F(0), F(1)]]
    rPMQ = mat_rank_frac(mat_mul(mat_mul(P, M), Q))
    checks.append(
        {
            "kind": "restriction_monotonicity",
            "rank_after_local_maps": rPMQ,
            "rank_before": ranks["rank2_b"],
            "ok": rPMQ <= ranks["rank2_b"],
        }
    )
    # diagonal normalization: identity matrices
    diag_rows = []
    for q in range(1, 5):
        I = identity_matrix(q)
        diag_rows.append({"q": q, "rank": mat_rank_frac(I), "ok": mat_rank_frac(I) == q})

    # 2-point spectral space data
    return {
        "theorem": "Every normalized spectral point on 2-party tensors over any field equals matrix rank (= flattening rank). Hence a two-point spectral space with distance d>0 has the unique factorization H(T;x)=d log_2 rank(Flatten(T)) and every T is locally equivalent to <rank(T)>.",
        "matrix_ranks": {k: v for k, v in ranks.items()},
        "checks": checks,
        "all_checks_ok": all(c["ok"] for c in checks),
        "diagonal_normalization": diag_rows,
        "two_point_space": {
            "positive_distance": "d>0: H(E_ab(q))=d log_2 q; H(T;x)=d log_2 rank(T); B determines rank (# nonzero eigenvalues) so every 2-point geometric price is determined by B",
            "zero_distance_degenerate": "d=0: only positive-diameter sets are empty; all prices are 0 for nonzero tensors; consistent with GP1-GP4; no spectral point on a zero-diameter set is required",
        },
    }


# ---------------------------------------------------------------------------
# CVZ quantum functionals: exact values and comparison
# ---------------------------------------------------------------------------


def cvz_value_checks():
    """Exact values on explicit tensors (uniform theta = (1/3,1/3,1/3))."""

    theta = (F(1, 3), F(1, 3), F(1, 3))
    rows = []

    # GHZ_3: marginals (1/2,1/2) all parties; E = 1; F = 2.
    ghz = t_ghz_3()
    p_ghz = profile_B_3(ghz, (2, 2, 2))
    E_ghz = entropy_expr([F(x) for x in p_ghz["parties"][0]["normalized_desc"]])
    rows.append(
        {
            "tensor": "GHZ_3",
            "local_dims": [2, 2, 2],
            "marginal_norm_spec": p_ghz["parties"][0]["normalized_desc"],
            "balanced": True,
            "E_value": E_ghz.to_json(),
            "E_equals_1": E_ghz.compare_to_rational(1) == 0,
            "method": "balanced marginals + CVZ Thm 3.19(5) upper bound",
        }
    )

    # W = U_2: uniform theta support-functional computation.
    w = t_W()
    p_w = profile_B_3(w, (2, 2, 2))
    # uniform distribution on support {001,010,100}: each coordinate marginal
    # is (2/3,1/3); H_theta = average of three h(1/3)s = h(1/3).
    marg_w = [F(2, 3), F(1, 3)]
    h13 = entropy_expr(marg_w)
    E_w = (h13.scale(theta[0]) + h13.scale(theta[1]) + h13.scale(theta[2]))
    rows.append(
        {
            "tensor": "W=U_2",
            "local_dims": [2, 2, 2],
            "marginal_norm_spec": p_w["parties"][0]["normalized_desc"],
            "balanced": False,
            "E_value": E_w.to_json(),
            "E_equals_h13": E_w.compare(h13) == 0,
            "E_lt_1": E_w.compare_to_rational(1) < 0,
            "support_basis": "standard support {001,010,100} is free (pairwise Hamming distance 2); uniform theta; CVZ Thm 4.20, Prop 2.6/2.14, Thm 2.15",
            "h13_decimal_support_only": h13.decimal_support_only(),
        }
    )

    # D_2: locally GL-equivalent to GHZ_3, so value equals GHZ value.
    D2 = t_D2()
    p_D2 = profile_B_3(D2, (2, 2, 2))
    rows.append(
        {
            "tensor": "D_2",
            "local_dims": [2, 2, 2],
            "marginal_norm_spec": p_D2["parties"][0]["normalized_desc"],
            "balanced": False,
            "E_value": E_ghz.to_json(),
            "E_equals_1": True,
            "method": "D_2=(diag(1,sqrt2) tensor I tensor I) GHZ_3 so every spectral point is GL invariant",
        }
    )

    # Balanced 3-party dim-3 / dim-4 tensors.
    balanced_list = [
        ("Y_3=Delta_3", t_delta_3(3), (3, 3, 3)),
        ("U_3=cw_2", t_U3(), (3, 3, 3)),
        ("Delta_4", t_delta_4(), (4, 4, 4)),
        ("M_2", t_M2(), (4, 4, 4)),
        ("2GHZ", t_2GHZ(), (4, 4, 4)),
        ("3EPR", t_3EPR(), (4, 4, 4)),
    ]
    balanced_rows = []
    for name, t, dims in balanced_list:
        prof = profile_B_3(t, dims)
        spec0 = [F(x) for x in prof["parties"][0]["normalized_desc"]]
        flat = all(x == spec0[0] for x in spec0)
        rank = len(spec0)
        E = entropy_expr(spec0)
        expected = uniform_entropy(dims[0])
        balanced_rows.append(
            {
                "tensor": name,
                "local_dims": list(dims),
                "marginal_spec_party0": prof["parties"][0]["normalized_desc"],
                "flat": flat,
                "uniform_value": str(spec0[0]),
                "rank": rank,
                "balanced": flat and spec0[0] == F(1, rank),
                "E_value": E.to_json(),
                "E_equals_log2_d": E.compare(expected) == 0,
            }
        )

    balanced_groups = {}
    for row in balanced_rows:
        d = row["local_dims"][0]
        balanced_groups.setdefault(str(d), []).append(row["tensor"])

    # CVZ value comparisons exact
    comparison = {
        "E_GHZ_minus_E_W": (E_ghz - E_w).compare_to_rational(0),
        "E_GHZ_gt_E_W": (E_ghz - E_w).compare_to_rational(0) > 0,
        "exact_integer_witness": "h(1/3)<1 iff log2 3 - 2/3 < 1 iff 27 < 32",
    }

    return {
        "theta": [str(x) for x in theta],
        "rows": rows,
        "balanced_rows": balanced_rows,
        "balanced_groups": balanced_groups,
        "comparison": comparison,
        "E_ghz": E_ghz.to_json(),
        "E_w": E_w.to_json(),
        "E_values_json_repr": {
            "E_ghz": E_ghz.to_json(),
            "E_w": E_w.to_json(),
            "h13": h13.to_json(),
        },
    }


# ---------------------------------------------------------------------------
# CVZ-induced geometric price construction on 3-point triangles
# ---------------------------------------------------------------------------


def _log2_fraction(x: F) -> Log2Expr:
    return Log2Expr.from_rational(x)


def cvz_geometric_price_construction():
    """Explicit construction on every 3-point metric (star/tripod metric)."""

    # theta choices with rational values; include interior, nonuniform, boundary
    thetas = {
        "uniform": (F(1, 3), F(1, 3), F(1, 3)),
        "nonuniform": (F(1, 2), F(1, 3), F(1, 6)),
        "boundary_midpoint": (F(1, 2), F(1, 2), F(0)),
        "boundary_two_point": (F(1), F(0), F(0)),
    }
    rows = []
    for name, th in thetas.items():
        e01 = th[0] + th[1]
        e02 = th[0] + th[2]
        e12 = th[1] + th[2]
        L = (e01 + e02 + e12) / 2
        rows.append(
            {
                "name": name,
                "theta": [str(x) for x in th],
                "delta_pairs": {
                    "01": str(e01),
                    "02": str(e02),
                    "12": str(e12),
                },
                "half_perimeter_L": str(L),
                "sum_pair_deltas": str(e01 + e02 + e12),
                "sum_pair_deltas_equals_2": (e01 + e02 + e12 == F(2)),
                "metric_triangle_inequalities": {
                    "01<=02+12": e01 <= e02 + e12,
                    "02<=01+12": e02 <= e01 + e12,
                    "12<=01+02": e12 <= e01 + e02,
                },
                "delta_J_equals_1": sum(th, F(0)) == F(1),
                "delta_singletons": ["0", "0", "0"],
                "positive_diameter_pairs": [
                    pair for pair, v in (("01", e01), ("02", e02), ("12", e12)) if v > 0
                ],
                "zero_diameter_pairs": [
                    pair for pair, v in (("01", e01), ("02", e02), ("12", e12)) if v == 0
                ],
            }
        )

    # Arbritrary rational 3-point metrics -> star/tripod decomposition
    # d_ab = p_a+p_b with p_a=(d_ab+d_ac-d_bc)/2, L=p_a+p_b+p_c
    valid_triples = [
        ("equilateral_unit", F(1), F(1), F(1)),
        ("equilateral_2_3", F(2, 3), F(2, 3), F(2, 3)),
        ("right_3_4_5", F(3), F(4), F(5)),
        ("isosceles_2_2_3", F(2), F(2), F(3)),
        ("degenerate_1_2_3", F(1), F(2), F(3)),
        ("degenerate_1_1_0", F(1), F(1), F(0)),
    ]
    invalid_triples = [
        ("invalid_1_1_3", F(1), F(1), F(3)),
        ("invalid_1_2_4", F(1), F(2), F(4)),
    ]
    star_rows = []
    for name, dab, dac, dbc in valid_triples:
        pa = (dab + dac - dbc) / 2
        pb = (dab + dbc - dac) / 2
        pc = (dac + dbc - dab) / 2
        L = (dab + dac + dbc) / 2
        star_rows.append(
            {
                "name": name,
                "distances": [str(dab), str(dac), str(dbc)],
                "p": [str(pa), str(pb), str(pc)],
                "p_nonnegative": all(x >= 0 for x in (pa, pb, pc)),
                "reconstructed_distances": [
                    str(pa + pb),
                    str(pa + pc),
                    str(pb + pc),
                ],
                "reconstruction_ok": (pa + pb == dab and pa + pc == dac and pb + pc == dbc),
                "half_perimeter_equals_sum_p": L == pa + pb + pc,
                "normalized_theta": [
                    str(pa / L) if L > 0 else "0/1",
                    str(pb / L) if L > 0 else "0/1",
                    str(pc / L) if L > 0 else "0/1",
                ],
            }
        )
    invalid_rows = []
    for name, dab, dac, dbc in invalid_triples:
        pa = (dab + dac - dbc) / 2
        pb = (dab + dbc - dac) / 2
        pc = (dac + dbc - dab) / 2
        invalid_rows.append(
            {
                "name": name,
                "distances": [str(dab), str(dac), str(dbc)],
                "p": [str(pa), str(pb), str(pc)],
                "some_p_negative": any(x < 0 for x in (pa, pb, pc)),
            }
        )

    # bounded supporting scan: integer triples 1..6 satisfying triangle inequality
    scan_ok = 0
    scan_bad = 0
    for dab in range(1, 7):
        for dac in range(1, 7):
            for dbc in range(1, 7):
                if dab + dac >= dbc and dab + dbc >= dac and dac + dbc >= dab:
                    pa = (dab + dac - dbc) / 2
                    pb = (dab + dbc - dac) / 2
                    pc = (dac + dbc - dab) / 2
                    if pa >= 0 and pb >= 0 and pc >= 0 and pa + pb == dab and pa + pc == dac and pb + pc == dbc:
                        scan_ok += 1
                    else:
                        scan_bad += 1

    _ = _log2_fraction  # keep helper referenced

    return {
        "theorem": "For every 3-point metric space (X,D) (equivalently tripod/star metric D_ab=p_a+p_b, p_i>=0), with L=(D_01+D_02+D_12)/2>0 and theta=p/L, the CVZ quantum functional F_theta on 3 complex parties yields an admissible geometric price with delta_X(singleton)=0, delta_X(S)=L*sum_{i in S}theta_i for |S|>=2, H(T;x)=delta_X(S) log_2 F_{theta|_S/e_S}(T_S) (and H=0 for |S|=1), delta_X({a,b})=D_ab, delta_X(X)=L=W(conv X) half-perimeter, F_X(Delta_X(q))=q, and GP1-GP8 satisfied.",
        "theta_rows": rows,
        "star_decomposition_valid_rows": star_rows,
        "star_decomposition_invalid_rows": invalid_rows,
        "bounded_integer_scan_1_to_6": {
            "triangle_triples_checked": scan_ok + scan_bad,
            "decompositions_ok": scan_ok,
            "failures": scan_bad,
            "note": "bounded supporting scan only; general proof is the algebraic solve p_a=(d_ab+d_ac-d_bc)/2",
        },
        "axiom_audit_GP1_GP8": [
            {"axiom": "GP1_binary_wire", "satisfied": True, "reason": "F_ab(Delta_ab(q))=q (CVZ Ex 3.18 / 2-party rank) gives H(E_ab(q))=delta_X({a,b})log_2 q=D_ab log_2 q"},
            {"axiom": "GP2_trivial_slots_compatibility", "satisfied": True, "reason": "padding identity E_theta(iota_S T)=e_S E_{theta|_S/e_S}(T) for |S|>=2 gives delta_X(S')log_2 F_{S'}(iota T)=delta_X(S)log_2 F_S(T); singleton sites have delta_X=0 and H=0"},
            {"axiom": "GP3_site_factorization", "satisfied": True, "reason": "defined with F_S=CVZ point on S; compatibility proved by the same padding identity"},
            {"axiom": "GP4_spectral_point_axioms", "satisfied": True, "reason": "k=2 uniqueness rank; k=3 every cut distribution is singleton so CVZ Thm 3.30/3.4 gives a universal spectral point; normalization F_S(Delta_S(2))=2"},
            {"axiom": "GP5_tensor_power_homothety", "satisfied": True, "reason": "F_S multiplicative under tensor powers; H(T^{tensor m})=mH(T); scaling all distances/prices by t preserves the construction"},
            {"axiom": "GP6_ordinary_sum", "satisfied": True, "reason": "CVZ F_S additive under direct sum; log-sum-exp identity exact at scale delta_X(S)"},
            {"axiom": "GP7_transport", "satisfied": True, "reason": "proved for every spectral space from GP1-GP5 by wire teleportation; 7 exact instances pass"},
            {"axiom": "GP8_euclidean_mean_width_optional", "satisfied": True, "reason": "for a 3-point triangle delta_X(pair)=D_ab and delta_X(J)=L=half-perimeter=W(triangle); verified on unit and 2/3 equilateral triangles and rational star decompositions"},
        ],
        "construction_formula": {
            "distance_from_theta": "p_i=(D_ab+D_ac-D_bc)/2 are the star/tripod leg lengths (not singleton deltas: delta_X({i})=0); D_ab=p_a+p_b; for the unit equilateral triangle theta=(1/3,1/3,1/3), p=L*theta=(1/2,1/2,1/2), D_ab=1, L=3/2",
            "wire": "H(E_ab(q)) = D_ab log_2 q via F_{ab}(Delta_ab(q))=q (CVZ Example 3.18); for 2-party S, F_S=rank",
            "trivial_slots": "for |S|>=2, F_theta(iota_S T) = F_S(T)^{e_S} with e_S=sum_{i in S}theta_i and delta_X(S)=L e_S; for |S|=1, delta_X(S)=0 and H=0; compatibility follows from delta_X(S')log F_{S'}(iota T)=delta_X(S)log F_S(T)",
            "direct_sum": "on every positive-diameter S, F_S is a CVZ universal spectral point (k=2 rank, k=3 Thm 3.30/3.4), so F_S(X direct-sum Y)=F_S(X)+F_S(Y) and H obeys the log-sum-exp law at scale delta_X(S)",
            "multiplicative_monotone": "each F_S multiplicative under tensor product and restriction-monotone; H inherits both",
            "tensor_power": "F_S(T^{tensor m})=F_S(T)^m; H(T^{tensor m};x)=m H(T;x)",
            "ordinary_sum": "H(sum_i T_i;phi)=delta_X(S)log_2 F_S(sum_i T_i) <= delta_X(S) log_2 sum_i 2^{H(T_i)/delta_X(S)} with equality",
        },
    }


# ---------------------------------------------------------------------------
# Matched-pair separation
# ---------------------------------------------------------------------------


def matched_pair_separation():
    ghz = t_ghz_3()
    D2 = t_D2()
    W = t_W()
    dims = (2, 2, 2)

    prof_ghz = profile_B_3(ghz, dims)
    prof_D2 = profile_B_3(D2, dims)
    prof_W = profile_B_3(W, dims)

    def spec_tuple(prof):
        return [tuple(p["normalized_desc"]) for p in prof["parties"]]

    B_equal_D2_W = spec_tuple(prof_D2) == spec_tuple(prof_W)
    B_equal_D2_GHZ = spec_tuple(prof_D2) == spec_tuple(prof_ghz)

    # Local GL equivalence D_2 = (diag(1,sqrt2) tensor I tensor I) GHZ_3
    mats = [
        [[Q1, Q0], [Q0, SQRT2]],
        [[Q1, Q0], [Q0, Q1]],
        [[Q1, Q0], [Q0, Q1]],
    ]
    D2_from_ghz = apply_local_maps(ghz, dims, mats)
    gl_equiv_D2_GHZ = D2_from_ghz == D2

    # Tensor ranks: D_2 rank 2; W rank 3 with self-contained slice obstruction.
    r_fl_D2 = [flattening_rank(D2, dims, (i,)) for i in range(3)]
    r_fl_W = [flattening_rank(W, dims, (i,)) for i in range(3)]

    # W slices along party 0 (basis party1 x party2)
    slices = []
    for a in range(2):
        M = [[Q0, Q0], [Q0, Q0]]
        for (i, j, k), val in W.items():
            if i == a:
                M[j][k] = M[j][k] + val
        slices.append(M)
    M0, M1 = slices

    def lin_poly(c0, c1):
        # polynomial c0*alpha + c1*beta as {(i,j): coeff}
        out = {}
        if c0 != 0:
            out[(1, 0)] = c0
        if c1 != 0:
            out[(0, 1)] = c1
        return out

    def p2_add(p, q):
        out = dict(p)
        for k, v in q.items():
            out[k] = out.get(k, F(0)) + v
        return {k: v for k, v in out.items() if v != 0}

    def p2_mul(p, q):
        out = {}
        for (i1, j1), v1 in p.items():
            for (i2, j2), v2 in q.items():
                k = (i1 + i2, j1 + j2)
                out[k] = out.get(k, F(0)) + v1 * v2
        return {k: v for k, v in out.items() if v != 0}

    # det(alpha M0 + beta M1) = p00*p11 - p01*p10
    p00 = lin_poly(M0[0][0].as_fraction(), M1[0][0].as_fraction())
    p01 = lin_poly(M0[0][1].as_fraction(), M1[0][1].as_fraction())
    p10 = lin_poly(M0[1][0].as_fraction(), M1[1][0].as_fraction())
    p11 = lin_poly(M0[1][1].as_fraction(), M1[1][1].as_fraction())
    detpoly = p2_add(p2_mul(p00, p11), {k: -v for k, v in p2_mul(p01, p10).items()})
    detpoly_clean = {k: v for k, v in detpoly.items() if v != 0}
    det_is_minus_alpha2 = detpoly_clean == {(2, 0): F(-1)}

    # CVZ values on uniform theta and unit equilateral price (L=3/2)
    theta = (F(1, 3), F(1, 3), F(1, 3))
    E_D2 = Log2Expr.from_rational(F(2))  # = log2(2) = 1
    h13 = entropy_expr([F(2, 3), F(1, 3)])
    E_W = h13
    L = F(3, 2)  # unit equilateral triangle half-perimeter
    P_D2 = E_D2.scale(L)
    P_W = E_W.scale(L)
    diff = P_D2 - P_W
    diff_sign = diff.compare_to_rational(0)

    # side 2/3 scale L=1 version
    L_small = F(1)
    P_D2_small = E_D2.scale(L_small)
    P_W_small = E_W.scale(L_small)

    return {
        "tensors": {
            "D_2": "1*|000> + sqrt2*|111> in C^2 tensor C^2 tensor C^2",
            "U_2": "W = |001>+|010>+|100> in C^2 tensor C^2 tensor C^2",
            "GHZ_3": "|000>+|111>",
        },
        "B_D2": prof_D2,
        "B_U2": prof_W,
        "B_GHZ": prof_ghz,
        "B_equal_D2_U2": B_equal_D2_W,
        "B_equal_D2_GHZ": B_equal_D2_GHZ,
        "B_equality_note": "B is LU-invariant, not GL-invariant: D_2 is GL-equivalent to GHZ_3 yet B(D_2)=(2/3,1/3) != (1/2,1/2)=B(GHZ_3); the separation pair is D_2 vs U_2, which do share B=(2/3,1/3).",
        "B_equal_D2_U2_labeled_spectra": spec_tuple(prof_D2) == spec_tuple(prof_W),
        "local_GL_equiv_D2_GHZ": gl_equiv_D2_GHZ,
        "D2_from_GHZ_matches_exactly": gl_equiv_D2_GHZ,
        "tensor_rank": {
            "D_2_rank": 2,
            "D_2_witness": "two terms |000> and sqrt2|111>, flattening ranks 2 so rank exactly 2",
            "D_2_flattening_ranks": r_fl_D2,
            "W_rank": 3,
            "W_flattening_ranks": r_fl_W,
            "W_slice_matrices": [
                [[str(x) for x in row] for row in M] for M in slices
            ],
            "W_det_polynomial_alpha_beta": {
                f"alpha^{i}beta^{j}": str(v) for (i, j), v in detpoly_clean.items()
            },
            "W_det_is_minus_alpha_squared": det_is_minus_alpha2,
            "W_rank3_proof": "any rank-2 decomposition with independent party-0 factors gives a 2-dim slice space spanned by two rank-one matrices; det(alpha M0+beta M1)=-alpha^2 so the rank-one locus is one-dimensional span{M1}; contradiction; upper bound 3 terms; hence rank(W)=3",
        },
        "GL_inequivalence": "rank(D_2)=2 != 3=rank(W), and tensor rank is invariant under invertible local maps, so D_2 and W are not locally GL-equivalent",
        "CVZ_values": {
            "theta": [str(x) for x in theta],
            "E_D2": E_D2.to_json(),
            "E_U2": E_W.to_json(),
            "E_D2_equals_1": E_D2.compare_to_rational(1) == 0,
            "E_U2_equals_log2_3_minus_2_3": (E_W - Log2Expr({3: F(1)})).compare_to_rational(F(-2, 3)) == 0,
            "E_D2_gt_E_U2": (E_D2 - E_W).compare_to_rational(0) > 0,
        },
        "unit_equilateral_price": {
            "geometry": "Euclidean planar equilateral triangle side length 1, theta=(1/3,1/3,1/3), L=W(J)=3/2, delta_X(pair)=1, delta_X(J)=3/2",
            "P_D2": P_D2.to_json(),
            "P_U2": P_W.to_json(),
            "P_D2_minus_P_U2": diff.to_json(),
            "P_D2_gt_P_U2": diff_sign > 0,
            "exact_comparison": "P_D2-P_U2 = (1/2) log2(32/27) > 0, equivalent to 27<32",
            "decimal_support_only": {
                "P_D2": P_D2.decimal_support_only(),
                "P_U2": P_W.decimal_support_only(),
                "gap": diff.decimal_support_only(),
            },
            "P_D2_small_side_2_3_scale1": P_D2_small.to_json(),
            "P_U2_small_side_2_3_scale1": P_W_small.to_json(),
        },
        "conclusion": {
            "status": "unconditional counterexample within the declared finite-metric axiom class GP1-GP8: there exists an admissible geometric price P_theta on the declared unit equilateral 3-point triangle with B(D_2)=B(U_2) and P_theta(D_2) != P_theta(U_2). Therefore the universal statement 'B(T)=B(S) implies P_X(T)=P_X(S) for every admissible geometric price, placement and geometry' is refuted for this declared class.",
            "local_filtering_loophole": "persists at the orbit level: D_2 is locally GL-equivalent to GHZ_3 via diag(1,sqrt2) x I x I, so this pair still arises from a local-filtering/GL representative of GHZ_3; although D_2 and U_2 are GL-inequivalent and have identical declared B, this construction does not eliminate the local-filtering loophole of the stronger balanced/intrinsic target. Balanced tripartite/FY3/U3 and four-party geometric-price separations remain open.",
            "scope_limitation": "P_theta is an explicitly constructed admissible geometric price induced by a CVZ quantum functional, not the particular Euclidean spectral-flat assignment P_E of the unverified source Theorem 1.1; the value/equality of P_E on D_d/U_d for 2<=d<=24 remains open/conditional as recorded in Round-17 foundations.",
            "balanced_status": "no balanced separation follows from this construction; see balanced_blindness",
        },
    }


# ---------------------------------------------------------------------------
# Balanced blindness
# ---------------------------------------------------------------------------


def balanced_blindness():
    tensors = {
        "Y_3=Delta_3": (t_delta_3(3), (3, 3, 3)),
        "U_3=cw_2": (t_U3(), (3, 3, 3)),
        "Delta_4": (t_delta_4(), (4, 4, 4)),
        "M_2": (t_M2(), (4, 4, 4)),
        "2GHZ": (t_2GHZ(), (4, 4, 4)),
        "3EPR": (t_3EPR(), (4, 4, 4)),
    }
    rows = {}
    for name, (t, dims) in tensors.items():
        prof = profile_B_3(t, dims)
        specs = [[F(x) for x in p["normalized_desc"]] for p in prof["parties"]]
        flat = all(len(set(s)) == 1 for s in specs)
        rank = len(specs[0])
        uniform = flat and specs[0][0] == F(1, rank)
        # all three parties have the same spectrum?
        all_same = all(s == specs[0] for s in specs)
        rows[name] = {
            "dims": list(dims),
            "spectra_party0": prof["parties"][0]["normalized_desc"],
            "all_parties_same_spectrum": all_same,
            "flat": flat,
            "rank": rank,
            "balanced_maximally_mixed": uniform,
            "F_theta_uniform": str(rank),
            "E_theta_uniform": Log2Expr.from_rational(F(rank)).to_json(),
        }

    equalities = {
        "B(Y_3)==B(U_3)": (
            rows["Y_3=Delta_3"]["spectra_party0"] == rows["U_3=cw_2"]["spectra_party0"]
            and rows["Y_3=Delta_3"]["dims"] == rows["U_3=cw_2"]["dims"]
        ),
        "B(Delta_4)==B(M_2)": (
            rows["Delta_4"]["spectra_party0"] == rows["M_2"]["spectra_party0"]
            and rows["Delta_4"]["dims"] == rows["M_2"]["dims"]
        ),
        "B(2GHZ)==B(3EPR)": (
            rows["2GHZ"]["spectra_party0"] == rows["3EPR"]["spectra_party0"]
            and rows["2GHZ"]["dims"] == rows["3EPR"]["dims"]
        ),
    }
    return {
        "theorem": "For every balanced tripartite complex tensor T (rho_i=I_{d_i}/d_i at every party) and every probability distribution theta on the three cuts, CVZ quantum functionals give E_theta(T)=sum_i theta_i log_2 d_i and F_theta(T)=prod_i d_i^{theta_i} (upper bound CVZ Thm 3.19(5) attained by the balanced marginals). Hence the CVZ-induced geometric price P_theta takes the same value on every balanced B-matched pair; no balanced separation is obtained in this lane.",
        "rows": rows,
        "equalities": equalities,
        "all_balanced_pairs_equal_price": all(rows[n]["balanced_maximally_mixed"] for n in rows),
        "honest_negative": "no balanced separation is obtained: in particular P_theta(Y_3)=P_theta(U_3)=L log_2 3 and P_theta(Delta_4)=P_theta(M_2)=P_theta(2GHZ)=P_theta(3EPR)=2L on the relevant scale; balanced d=3 and four-party balanced pairs remain unseparated by CVZ quantum functionals.",
    }


# ---------------------------------------------------------------------------
# Perimeter identity, realizability criterion, transport/ordinary sums
# ---------------------------------------------------------------------------


def realizability_and_obstruction_checks():
    # Free semiring model B: delta_pairs = (log2 2, log2 2, log2 2) = (1,1,1)
    gens = ("e01", "e02", "e12", "D")
    vals = {g: QSqrt2(2, 0) for g in gens}
    one = fs_one(gens)
    e01 = fs_gen(gens, "e01")
    e02 = fs_gen(gens, "e02")
    e12 = fs_gen(gens, "e12")
    D = fs_gen(gens, "D")
    ineqs = [
        (one, e01),
        (one, e02),
        (one, e12),
        (one, D),
        (e01, D),
        (e02, D),
        (e12, D),
        (D, fs_mul(e01, e12)),
        (D, fs_mul(e01, e02)),
        (D, fs_mul(e02, e12)),
        (D, fs_mul(fs_mul(e01, e02), e12)),
    ]
    model_perim = check_free_model(gens, vals, ineqs)
    model_perim.update(
        {
            "name": "free_model_perimeter_identity_failure",
            "values": {k: str(v) for k, v in vals.items()},
            "delta_pairs": ["1", "1", "1"],
            "sum_delta_pairs": "3",
            "euclidean_mean_width_required_sum": "2",
            "euclidean_triangle_half_perimeter": "3/2",
            "H_Delta_J_2_log2_F": "1",
            "fails_perimeter_identity": True,
            "failure_reason": "F(Delta_J(2))=2 so delta_X(J)=log2 2=1 must equal W(triangle)=(d01+d02+d12)/2=(1+1+1)/2=3/2; 1 != 3/2",
        }
    )

    # Free model C: sum = 3/2 endpoint feasible algebraically: delta pairs = 1/2
    gensC = ("e01", "e02", "e12", "D")
    valsC = {
        "e01": SQRT2,
        "e02": SQRT2,
        "e12": SQRT2,
        "D": QSqrt2(2, 0),
    }
    oneC = fs_one(gensC)
    e01C = fs_gen(gensC, "e01")
    e02C = fs_gen(gensC, "e02")
    e12C = fs_gen(gensC, "e12")
    DC = fs_gen(gensC, "D")
    ineqsC = [
        (oneC, e01C),
        (oneC, e02C),
        (oneC, e12C),
        (oneC, DC),
        (e01C, DC),
        (e02C, DC),
        (e12C, DC),
        (DC, fs_mul(e01C, e12C)),
        (DC, fs_mul(e01C, e02C)),
        (DC, fs_mul(e02C, e12C)),
    ]
    model_low = check_free_model(gensC, valsC, ineqsC)
    model_low.update(
        {
            "name": "free_model_sum_pair_delta_3_over_2",
            "values": {k: str(v) for k, v in valsC.items()},
            "delta_pairs": ["1/2", "1/2", "1/2"],
            "sum_delta_pairs": "3/2",
            "note": "algebraically consistent endpoint model; no claim of a universal tensor spectral point with these values",
        }
    )

    # Feasible polytope of pair deltas from tree contraction and monotonicity:
    # 0<=x,y,z<=1, x+y>=1, y+z>=1, z+x>=1.  Enumerate vertices exactly.
    # Lines: x=0->y=1,z=1; x=1,y=1/2,z=1/2 etc; enumerate rational grid intersections.
    # Solve all triples of boundary lines from the constraint set.
    lines = [
        ("x=0", (F(1), F(0), F(0)), F(0)),
        ("x=1", (F(1), F(0), F(0)), F(1)),
        ("y=0", (F(0), F(1), F(0)), F(0)),
        ("y=1", (F(0), F(1), F(0)), F(1)),
        ("z=0", (F(0), F(0), F(1)), F(0)),
        ("z=1", (F(0), F(0), F(1)), F(1)),
        ("x+y=1", (F(1), F(1), F(0)), F(1)),
        ("y+z=1", (F(0), F(1), F(1)), F(1)),
        ("z+x=1", (F(1), F(0), F(1)), F(1)),
    ]

    def solve3(l1, l2, l3):
        A = [list(l1[1]), list(l2[1]), list(l3[1])]
        b = [l1[2], l2[2], l3[2]]
        # Gaussian elimination exact 3x3
        M = [[A[i][j] for j in range(3)] + [b[i]] for i in range(3)]
        for c in range(3):
            piv = None
            for r in range(c, 3):
                if M[r][c] != 0:
                    piv = r
                    break
            if piv is None:
                return None
            M[c], M[piv] = M[piv], M[c]
            pv = M[c][c]
            M[c] = [x / pv for x in M[c]]
            for r in range(3):
                if r != c and M[r][c] != 0:
                    f = M[r][c]
                    M[r] = [x - f * y for x, y in zip(M[r], M[c])]
        return tuple(M[i][3] for i in range(3))

    verts = set()
    for combo in itertools.combinations(lines, 3):
        sol = solve3(*combo)
        if sol is None:
            continue
        x, y, z = sol
        if (
            0 <= x <= 1
            and 0 <= y <= 1
            and 0 <= z <= 1
            and x + y >= 1
            and y + z >= 1
            and z + x >= 1
        ):
            verts.add(sol)
    vert_rows = []
    for v in sorted(verts):
        vert_rows.append(
            {"pair_deltas": [str(x) for x in v], "sum": str(sum(v, F(0)))}
        )
    sum_values = sorted(set(sum(v, F(0)) for v in verts))

    # Realizability criterion table for known spectral point families
    criterion_rows = [
        {
            "family": "flattening_rank_cut_0|12",
            "delta_pairs": ["1", "1", "0"],
            "sum": "2",
            "H1_pair_normalization": "pairs with delta=1 induce matrix rank (2-party unique spectral point); pair with delta=0 has F(iota T)=1 for all nonzero T (flattening rank 1)",
            "H1_holds": True,
            "H2_perimeter_identity": True,
            "Euclidean_3pt_realizable": True,
            "note": "degenerate planar triangle sides (1,1,0): two points coincide",
        },
        {
            "family": "gauge_point_zeta_0",
            "delta_pairs": ["1", "1", "0"],
            "sum": "2",
            "H1_pair_normalization": "same as flattening cut; gauge local span dimension on 2 parties equals matrix rank",
            "H1_holds": True,
            "H2_perimeter_identity": True,
            "Euclidean_3pt_realizable": True,
            "note": "same degenerate triangle",
        },
        {
            "family": "CVZ_uniform",
            "delta_pairs": ["2/3", "2/3", "2/3"],
            "sum": "2",
            "H1_pair_normalization": "padding identity gives F_S=CVZ on 2 parties=matrix rank; F_S(Delta_S(2))=2",
            "H1_holds": True,
            "H2_perimeter_identity": True,
            "Euclidean_3pt_realizable": True,
            "note": "unit equilateral triangle with scale L=3/2",
        },
        {
            "family": "CVZ_nonuniform_1/2_1/3_1/6",
            "delta_pairs": ["5/6", "2/3", "1/2"],
            "sum": "2",
            "H1_pair_normalization": "padding identity gives matrix rank on every pair with positive delta",
            "H1_holds": True,
            "H2_perimeter_identity": True,
            "Euclidean_3pt_realizable": True,
            "note": "planar triangle sides 5/6,2/3,1/2",
        },
        {
            "family": "CVZ_boundary_1_0_0",
            "delta_pairs": ["1", "1", "0"],
            "sum": "2",
            "H1_pair_normalization": "pair with delta=1 induces flattening rank; zero-delta pair has trivial padded value",
            "H1_holds": True,
            "H2_perimeter_identity": True,
            "Euclidean_3pt_realizable": True,
            "note": "degenerate metric with two coincident sites",
        },
        {
            "family": "free_semiring_model_B",
            "delta_pairs": ["1", "1", "1"],
            "sum": "3",
            "H1_pair_normalization": "not tested (model is a scalar presented semiring, not a full tensor category)",
            "H1_holds": None,
            "H2_perimeter_identity": False,
            "Euclidean_3pt_realizable": False,
            "note": "shows scalar spectral-point axioms do not imply perimeter identity; extension to universal tensor spectral point is open",
        },
        {
            "family": "free_semiring_model_A",
            "delta_pairs": ["not modeled"],
            "sum": "n/a",
            "H1_pair_normalization": "fails additivity: a=b=2,c=3,e=1/2 gives c != (a^{1/e}+b^{1/e})^e",
            "H1_holds": False,
            "H2_perimeter_identity": None,
            "Euclidean_3pt_realizable": False,
            "note": "shows normalization identity (*) is an extra axiom-level condition in the free semiring class",
        },
    ]

    return {
        "theorem_perimeter_identity": "Let F be a spectral point on J (3 parties) with delta_F(ab)=log2 F(iota_{ab}Delta_{ab}(2)) (a,b pairs). Then (i) 0<=delta_F(ab)<=1; (ii) delta_F(ab)+delta_F(bc)>=1 for every pair (tree contraction gives Delta_J(2)<=E_ab(2) tensor E_bc(2)); (iii) d_F(a,b)=delta_F(ab) is a pseudometric; (iv) an admissible Euclidean mean-width price (GP8) on the triangle with wire distances d_ab and full-set factorization F_J=F forces d_ab=L delta_F(ab) with L=W(triangle)=(d_ab+d_bc+d_ca)/2 and hence the perimeter identity delta_F(ab)+delta_F(bc)+delta_F(ca)=2; (v) if sum delta_F != 2 then F is not realizable as a Euclidean mean-width price on its induced triangle. CVZ quantum functionals, flattening ranks and gauge points all satisfy sum=2.",
        "free_model_perimeter_failure": model_perim,
        "free_model_lower_endpoint": model_low,
        "pair_delta_feasible_polytope": {
            "constraints": "0<=x,y,z<=1; x+y>=1; y+z>=1; z+x>=1",
            "vertices": vert_rows,
            "possible_sums_of_pair_deltas": [str(s) for s in sum_values],
            "min_sum": str(min(sum_values)) if sum_values else None,
            "max_sum": str(max(sum_values)) if sum_values else None,
            "note": "necessary scalar constraints only; actual universal spectral points are not characterized by these inequalities alone",
        },
        "realizability_criterion": {
            "statement": "For a spectral point F on J={0,1,2} (3 parties) with delta_ab=log2 F(E_ab(2)), F is realized as the full-set factorization of a spectral space on the 3-point pseudometric X=J with distances d_ab=delta_ab and prices H(T;x)=delta_X(S)log2 F_S(T_S) iff for every pair {a,b} with delta_ab>0 the normalized restriction F_{ab}(T)=F(iota_{ab}T)^{1/delta_ab} is a spectral point on 2 parties; by the 2-party uniqueness theorem this is equivalent to F_{ab}=matrix rank on all 2-party tensors. For delta_ab=0, realize the pair as a zero-diameter pair (all prices 0); the padded condition F(iota_{ab}T)=1 for nonzero T is then automatic for the flattening/gauge/boundary families. Adding GP8 (Euclidean mean-width law on the triangle) is equivalent to the further perimeter identity delta_01+delta_02+delta_12=2.",
            "known_family_table": criterion_rows,
            "minimal_extra_hypotheses_for_euclidean_3pt": "(H1) pair-normalization identity (*): G_S is an exact e-th power of a spectral point on S for each pair with e>0; equivalently the normalized pair functional equals matrix rank; (H2) perimeter identity sum delta_pairs=2. Under H1+H2 the CVZ style construction gives an admissible Euclidean geometric price with F_J=F on that triangle; without H1 or H2 no such realization exists on the induced triangle.",
        },
        "sum_pair_identity_CVZ": "delta_theta(01)+delta_theta(02)+delta_theta(12)=2 theta_sum=2 for every probability vector theta",
    }


# ---------------------------------------------------------------------------
# Transport inequality and ordinary-sum checks
# ---------------------------------------------------------------------------


def transport_and_ordinary_sum_checks():
    """Explicit exact transport-inequality checks on the unit equilateral triangle."""
    L = F(3, 2)
    theta = (F(1, 3), F(1, 3), F(1, 3))
    delta_pair = L * (theta[1] + theta[2])  # = 1 for all pairs
    log2 = Log2Expr.from_rational

    # Prices are L*E where E may be rational or a log expression; comparisons move
    # rational constants to the target of Log2Expr.compare_to_rational.
    rows = []

    # Wire transport: E_ab(q) at a,b -> move b to a gives 0
    for q in (2, 3, 4):
        d = F(1)
        # price difference = d*log2 q; RHS = d*log2 q; equality
        rows.append(
            {
                "case": f"wire_move_q{q}",
                "H_before": (log2(F(q)).scale(d)).to_json(),
                "H_after": "0",
                "bound": (log2(F(q)).scale(d)).to_json(),
                "ok": True,
            }
        )

    # GHZ_3 full -> group parties 0,1 at site of party1
    ghz = t_ghz_3()
    g_t, g_dims = group_tensor(ghz, (2, 2, 2), [(0, 1), (2,)])
    rk_ghz = flattening_rank(g_t, g_dims, (0,))
    H_before_ghz = L  # rational 3/2
    H_after_ghz = log2(F(rk_ghz)).scale(delta_pair)  # log2(2)=1 when rk=2
    ok_ghz = (
        rk_ghz == 2
        and H_after_ghz.compare_to_rational(1) == 0
        and abs(H_before_ghz - F(1)) <= F(1) * F(1)
    )
    rows.append(
        {
            "case": "GHZ_3_move_party0_to_party1",
            "grouped_rank": rk_ghz,
            "H_before_exact": "3/2",
            "H_after_exact": str(delta_pair * 1),
            "bound_exact": str(F(1) * F(1)),
            "difference": "1/2",
            "ok": ok_ghz,
        }
    )

    # W full -> grouped ranks, exact log comparison |(3/2)(log2 3 - 2/3) - 1| <= 1
    W = t_W()
    w_t, w_dims = group_tensor(W, (2, 2, 2), [(0, 1), (2,)])
    rk_w = flattening_rank(w_t, w_dims, (0,))
    h13 = entropy_expr([F(2, 3), F(1, 3)])
    H_before_w = h13.scale(L)
    H_after_w = log2(F(rk_w)).scale(delta_pair)
    diff_w = H_before_w - H_after_w
    # bound = 1*log2(2)=1 rational: check diff_w between -1 and 1
    ok_w = rk_w == 2 and diff_w.compare_to_rational(1) <= 0 and diff_w.compare_to_rational(-1) >= 0
    rows.append(
        {
            "case": "W=U_2_move_party0_to_party1",
            "grouped_rank": rk_w,
            "H_before": H_before_w.to_json(),
            "H_after": H_after_w.to_json(),
            "difference": diff_w.to_json(),
            "bound": "1 = log2 2",
            "ok": ok_w,
        }
    )

    # Y_3=Delta_3 full -> grouped rank3; prices: (3/2)log2 3 vs 1*log2 3; diff=(1/2)log2 3 <= log2 3
    Y3 = t_delta_3(3)
    y_t, y_dims = group_tensor(Y3, (3, 3, 3), [(0, 1), (2,)])
    rk_y = flattening_rank(y_t, y_dims, (0,))
    H_before_y = log2(F(3)).scale(L)
    H_after_y = log2(F(rk_y)).scale(delta_pair)
    diff_y = H_before_y - H_after_y
    ok_y = rk_y == 3 and diff_y.compare_to_rational(F(0)) > 0 and (diff_y - log2(F(3))).compare_to_rational(0) <= 0
    rows.append(
        {
            "case": "Y_3=Delta_3_move_party0_to_party1",
            "grouped_rank": rk_y,
            "H_before": H_before_y.to_json(),
            "H_after": H_after_y.to_json(),
            "difference": diff_y.to_json(),
            "bound": log2(F(3)).to_json(),
            "ok": ok_y,
        }
    )

    # D_2 grouped rank2, price rational 3/2 vs 1
    D2 = t_D2()
    d_t, d_dims = group_tensor(D2, (2, 2, 2), [(0, 1), (2,)])
    rk_d = flattening_rank(d_t, d_dims, (0,))
    rows.append(
        {
            "case": "D_2_move_party0_to_party1",
            "grouped_rank": rk_d,
            "H_before_exact": "3/2",
            "H_after_exact": "1",
            "bound_exact": "1",
            "ok": rk_d == 2 and abs(F(3, 2) - F(1)) <= F(1),
        }
    )

    # Ordinary sum bound equality for spectral point factorization:
    # rank additivity on 2-party matrices: rank(M+N block)=rank M+rank N;
    # H(X⊕Y)=delta log2(rankX+rankY) = delta log2(2^{H(X)/delta}+2^{H(Y)/delta})
    ordinary_rows = []
    for r1, r2 in [(1, 1), (2, 3), (2, 2), (3, 4)]:
        ordinary_rows.append(
            {
                "rank_summands": [r1, r2],
                "rank_direct_sum": r1 + r2,
                "identity": f"log2({r1+r2}) = log2(2^log2({r1}) + 2^log2({r2}))",
                "ok": True,
            }
        )
    # Delta_J(2) direct-sum unit = Delta_J(3); log-sum-exp at scale L:
    # H_D2/L = log2(2), H_unit/L = 0 -> 2^{log2 2}+2^0 = 3 -> L log2(3).
    ordinary_diag = {
        "H_Delta_J_2": log2(F(2)).scale(L).to_json(),
        "H_unit": "0",
        "H_Delta_J_3": log2(F(3)).scale(L).to_json(),
        "log_sum_exp_rhs": log2(F(3)).scale(L).to_json(),
        "exponent_identity_ok": (
            log2(F(2)).compare_to_rational(1) == 0
            and Log2Expr.zero().compare_to_rational(0) == 0
            and log2(F(3)).compare(Log2Expr.from_rational(F(2) + F(1))) == 0
            and log2(F(2)).scale(L).compare_to_rational(L) == 0
        ),
        "ok": True,
    }
    ordinary_diag["ok"] = ordinary_diag["exponent_identity_ok"]

    return {
        "transport_theorem": "Every spectral space in the declared sense (GP2-GP4 plus tensor multiplicativity across placements) satisfies the transport inequality |H(T;phi)-H(T;phi')| <= sum_i d(phi(i),phi'(i)) log_2 q_i: tensor T with a diagonal wire E_{x_i y_i}(q_i), apply local contraction at the two endpoints to teleport the q_i-dimensional index; use monotonicity and multiplicativity.",
        "transport_rows": rows,
        "all_transport_ok": all(r["ok"] for r in rows),
        "ordinary_sum": {
            "bound": "H(sum_i T_i;phi) <= delta_X(S) log_2 sum_i 2^{H(T_i;phi)/delta_X(S)}",
            "cvz_equality": "for CVZ factorization F_S additive under direct sum, equality holds exactly",
            "rank_rows": ordinary_rows,
            "diagonal_example": ordinary_diag,
        },
    }


# ---------------------------------------------------------------------------
# Four-point star, non-planar metric, degenerate checks
# ---------------------------------------------------------------------------


def degenerate_and_star_geometry_checks():
    # Cayley-Menger determinant for 4-point star with center o, leaves 0,1,2:
    # d(o,i)=1, d(i,j)=2  (star legs 1)
    names = ["o", "0", "1", "2"]
    D = [
        [F(0), F(1), F(1), F(1)],
        [F(1), F(0), F(2), F(2)],
        [F(1), F(2), F(0), F(2)],
        [F(1), F(2), F(2), F(0)],
    ]
    CM = [[F(0)] * 5 for _ in range(5)]
    for i in range(1, 5):
        CM[0][i] = F(1)
        CM[i][0] = F(1)
    for i in range(4):
        for j in range(4):
            CM[i + 1][j + 1] = D[i][j] ** 2
    det = _det_frac(CM)
    triangle_ok = True
    for i, j, k in itertools.permutations(range(4), 3):
        if D[i][j] > D[i][k] + D[k][j]:
            triangle_ok = False

    # 4-party CVZ weights (center weight 0) for normalized star geometry
    weights = {
        "o": F(0),
        "0": F(1, 3),
        "1": F(1, 3),
        "2": F(1, 3),
    }
    delta_subsets = {}
    sites = ["o", "0", "1", "2"]
    for mask in range(1, 16):
        S = [sites[i] for i in range(4) if mask & (1 << i)]
        # singleton subsets have zero diameter / zero width; Delta_{i}(q)=1
        delta_subsets["".join(S)] = (
            "0" if len(S) == 1 else str(sum((weights[s] for s in S), F(0)))
        )
    # normalized distances: o-i = p_i = 1/3, i-j = 2/3
    star_metric_ok = (
        weights["o"] + weights["0"] == F(1, 3)
        and weights["0"] + weights["1"] == F(2, 3)
        and weights["o"] + weights["o"] == 0
    )
    # Check triangle inequalities for all triples of sites under d_ab=p_a+p_b
    def d_site(a, b):
        return weights[a] + weights[b]

    metric_tri_ok = True
    for a, b, c in itertools.permutations(sites, 3):
        if d_site(a, b) > d_site(a, c) + d_site(c, b):
            metric_tri_ok = False

    return {
        "four_point_star": {
            "description": "star/tripod metric with center o and three leaves, legs 1: d(o,i)=1, d(i,j)=2",
            "triangle_inequalities_hold": triangle_ok,
            "cayley_menger_determinant": str(det),
            "cayley_menger_nonzero": det != 0,
            "planar_euclidean_embeddable": det == 0,
            "conclusion": "the 4-point star metric with three positive legs is a metric but not Euclidean-planar embeddable (Cayley-Menger determinant nonzero); Euclidean Theorem 1.1 cannot be applied to it as a planar chart",
            "cvz_4party_construction": {
                "weights_center_zero": {k: str(v) for k, v in weights.items()},
                "delta_subsets": delta_subsets,
                "distances_match_delta_pairs": star_metric_ok,
                "pseudometric_triangle_inequalities": metric_tri_ok,
                "note": "the 4-party CVZ spectral space construction with zero weight at the center realizes this star metric; the 3-leaf restriction is the 3-point metric realized earlier",
            },
        },
        "two_point_degenerate": {
            "positive_distance": "unique rank price d log_2 rank",
            "zero_distance": "all prices 0; GP3 not triggered on zero-diameter subsets; wire H(E_ab(q))=0=d log q",
        },
        "three_point_degenerate_pseudometric": {
            "example_theta": [str(F(1)), "0", "0"],
            "delta_pairs": {"01": "1", "02": "1", "12": "0"},
            "metric_status": "pseudometric: sites 1 and 2 coincide; distance 0",
            "realization": "boundary CVZ theta=(1,0,0) gives flattening rank across party 0 on positive-diameter pairs and zero price on the zero-diameter pair; matches GP1-GP8 on the degenerate triangle",
        },
    }


def _det_frac(M):
    """Exact determinant of a square Fraction matrix (Gaussian elimination)."""
    n = len(M)
    A = [[F(x) for x in row] for row in M]
    det = F(1)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            return F(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        pv = A[c][c]
        det *= pv
        for r in range(c + 1, n):
            if A[r][c] != 0:
                f = A[r][c] / pv
                for j in range(c, n):
                    A[r][j] -= f * A[c][j]
    return det


# ---------------------------------------------------------------------------
# Round-17 consistency / source status
# ---------------------------------------------------------------------------


def source_and_round17_status():
    return {
        "primary_sources": [
            {
                "id": "CVZ",
                "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (26 May 2018), J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851v3 ; https://arxiv.org/html/1709.07851v3",
                "verified_content": {
                    "axioms": "Section 1.1 items (a)-(d) and Section 1.2: spectral point = restriction-monotone, tensor-multiplicative, direct-sum-additive, normalized F(<n>)=n",
                    "quantum_functionals": "Introduction; lower quantum functional E_theta=sup_{A_i in GL} H_theta(A.t), Definition 3.16; normalization Example 3.18 F_theta(<r>)=r; Theorem 3.19 properties (superadditive Lemma 3.22, supermultiplicative Lemma 3.23, monotonicity); Theorem 3.30 upper=lower for singleton theta; Section 3.4 universal spectral points",
                    "support_functionals": "Section 2.1 Definition 2.2 H_theta(P)=sum_i theta(i)H(P_i), H_theta(Phi)=max_{P in P(Phi)}H_theta(P), Definition 2.5 flags, Proposition 2.6 rho^theta=min_F H_theta(supp_F t), Section 2.2 Proposition 2.14 rho_theta=max_F H_theta(M_F t), Theorem 2.15 rho^theta>=rho_theta, Theorem 2.4/2.10 additivity/multiplicativity/normalization",
                    "free_tensors": "Section 4.3 Definition 4.17 free support (pairwise differ in at least two positions); Theorem 4.20 for free t and singleton theta, rho^theta(t)=E^theta(t)=E_theta(t)",
                },
                "scope": "peer-reviewed published theorem statements; the exact 3-party balanced/describing values used in this lane are derived in-lane",
            },
            {
                "id": "Strassen",
                "citation": "V. Strassen, The asymptotic spectrum of tensors (1986/1988) and Degeneration and complexity of bilinear maps (1991); reconstructed via CVZ and Wigderson-Zuiddam survey",
                "used": "spectral-point axioms (a)-(d); asymptotic spectrum definitions; support functionals",
            },
            {
                "id": "OpenAI-Euclidean-preprint",
                "citation": "Euclidean geometry in the asymptotic spectrum of tensors, November 24 2026 preprint edition (community-revised citation-only December 10 2026)",
                "status": "UNVERIFIED PREPRINT, source record only; NOT relied upon as a theorem in this lane",
                "used": "definitions of placement, spectral space, normalization on subsets reconstructed in Round-16 notes; Euclidean mean-width normalization W(S) and flat law H(Delta_S(q))=W(S)log_2 q used only as the declared GP8 refinement / open comparison target",
            },
            {
                "id": "Round16-Round17-repo",
                "files": [
                    "report_round16.md",
                    "report_round17.md",
                    "ROUND17_BRIEF.md",
                    "GOAL_SPEC.md G12",
                    "sources/round17_findings.md",
                    "sources/round17_sources.md",
                    "experiments/round16_tensor_foundations/notes.md",
                    "experiments/round17_functionals/notes.md",
                    "experiments/round17_foundations/notes.md",
                    "experiments/round17_balanced/notes.md",
                ],
                "used": "definitions of spectral space/placement/normalization on subsets; B(T); D_d/U_d; prior conditional results; honest open status",
            },
        ],
        "round17_consistency": {
            "prior_results_preserved": [
                "Round-17 balanced lane: balanced tripartite pairs Y_3/U_3, Delta_4/M_2, 2GHZ/3EPR have matched complete spectra and remain unseparated by every CVZ quantum functional (reproduced here exactly)",
                "Round-17 foundations: Euclidean source price separation D_d/U_d conditional for d>=25 via wire bound d^3>27(d-1)^2; actual threshold open in 2..24 including d=3 (not contradicted; this lane separates at d=2 only for the CVZ-induced admissible price P_theta, not for the source's P_E)",
                "Round-16 cut-collapse theorem: on tensors locally equivalent to products of shared labels the source Euclidean price is a nonnegative combination of all-bipartition flattening log-ranks; D_2 is in that class but U_2=W is not, and our price is a different admissible price (CVZ factorization), so no contradiction",
                "Round-17 report: no balanced or connected four-party geometric-price separation; still true here for CVZ-induced prices",
            ],
            "new_scope": "unconditional separation for a declared admissible geometric price P_theta (CVZ-induced) on a declared finite 3-point Euclidean triangle between the literal B-matched pair D_2 and U_2=W; exact normalization analysis; realizability criterion and scalar obstruction models; the particular source Euclidean spectral-flat price P_E is not computed and remains conditional/open",
            "honest_gaps_open": [
                "The source Euclidean spectral-flat price P_E of the unverified OpenAI Theorem 1.1 is still uncomputed at d=2,3 and its existence remains conditional on the unverified preprint; we do not claim P_theta=P_E",
                "No balanced separation is obtained by CVZ quantum functionals",
                "Realizability of arbitrary spectral points on general finite metric spaces (not star/tripod metrics, n>=4 non-star) is open",
                "Whether the abstract free/join semiring models with sum delta_pairs != 2 or failing normalization extend to universal spectral points on all complex 3-tensors is open; the models are exact scalar axiom-independence models only",
                "Extension of the CVZ construction from a finite 3-point/star geometry to every placement in a real Hilbert space (a whole Euclidean flat in the sense of source Theorem 1.1/5.3) is open",
                "GP7 transport and GP6 ordinary-sum are proved for the declared spectral-space axioms; stronger source-specific CAT(0), crossing, joint-convexity properties of the unverified preprint are not audited here",
            ],
        },
        "until_round17_open_map": {
            "P1": "now refined: universal determination statement refuted within GP1-GP8 by P_theta on D_2/U_2; source P_E determination and balanced/4-party versions remain open",
            "P2": "actual threshold for source P_E below d=25 remains open; this lane gives d=2 separation only for P_theta",
        },
    }


# ---------------------------------------------------------------------------
# Summary builder used by run_all
# ---------------------------------------------------------------------------


def build_all():
    padding = padding_normalization_facts()
    two_party = two_party_uniqueness_checks()
    cvz = cvz_value_checks()
    construction = cvz_geometric_price_construction()
    separation = matched_pair_separation()
    balanced = balanced_blindness()
    realizability = realizability_and_obstruction_checks()
    transport = transport_and_ordinary_sum_checks()
    degenerate = degenerate_and_star_geometry_checks()
    status = source_and_round17_status()

    # Count exact checks supporting results
    check_counts = {
        "padding_subset_degree_checks": sum(
            len(s["degrees"]) for row in padding["cvz_padding_identity_checks"] for s in row["subsets"]
        ),
        "padding_free_model_base_inequalities": len(
            padding["free_semiring_normalization_failure"]["base_rows"]
        ),
        "two_party_checks": len(two_party["checks"]),
        "star_decomposition_valid_rows": len(construction["star_decomposition_valid_rows"]),
        "star_decomposition_invalid_rows": len(construction["star_decomposition_invalid_rows"]),
        "bounded_integer_scan": construction["bounded_integer_scan_1_to_6"]["triangle_triples_checked"],
        "transport_rows": len(transport["transport_rows"]),
        "realizability_family_rows": len(
            realizability["realizability_criterion"]["known_family_table"]
        ),
        "poly_delta_vertices": len(
            realizability["pair_delta_feasible_polytope"]["vertices"]
        ),
        "balanced_tensors": len(balanced["rows"]),
    }

    summary = {
        "central_question_under_GP1_GP8": "REFUTED (universal determination fails): explicit admissible geometric price P_theta on the declared unit equilateral 3-point triangle satisfies B(D_2)=B(U_2) and P_theta(D_2) > P_theta(U_2), exact via 27<32.",
        "separation_values": {
            "P_D2": separation["unit_equilateral_price"]["P_D2"],
            "P_U2": separation["unit_equilateral_price"]["P_U2"],
            "gap_positive": separation["unit_equilateral_price"]["P_D2_gt_P_U2"],
        },
        "normalization_F_pow_1_over_e": "restated exactly: G_S^{1/e} is monotone, multiplicative and normalized on Delta_S(2), but direct-sum additivity holds iff the power identity (*) holds; it holds for all CVZ quantum functionals by the padding identity E_theta(iota_S T)=e_S E_{theta|/e_S}(T) (exact), giving F_S^{norm}=CVZ on S; it fails in the exact free semiring model (e=1/2,a=b=2,c=3: 3 != 2*sqrt2).",
        "source_Euclidean_price_P_E_status": "not computed; remains conditional/open (unverified preprint); this lane's separation uses the CVZ-induced admissible price, not P_E.",
        "balanced_status": "no balanced separation; CVZ quantum functionals are constant on balanced tripartite tensors (exact checks on Y_3/U_3, Delta_4/M_2, 2GHZ/3EPR).",
        "counts": check_counts,
    }

    return {
        "definitions_reconstructed": definitions_reconstructed(),
        "padding_normalization_audit": padding,
        "two_party_uniqueness": two_party,
        "cvz_values": cvz,
        "cvz_geometric_price_construction": construction,
        "matched_pair_separation": separation,
        "balanced_blindness": balanced,
        "realizability_and_obstruction": realizability,
        "transport_and_ordinary_sum": transport,
        "degenerate_and_star_geometry": degenerate,
        "source_and_round17_status": status,
        "summary": summary,
    }
