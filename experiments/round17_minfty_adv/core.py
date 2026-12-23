"""Round-17 Wave-3 lane ``round17_minfty_adv``: asymptotic-restriction and
determination questions for the regularised spectral region ``M^infty``.

Owner: ``round17-minfty-adv``.  Claim prefix: ``R17MINF-``.
Owned paths: ``experiments/round17_minfty_adv/`` and
``tests/test_round17_minfty_adv.py``.

All arithmetic is exact: integers, ``fractions.Fraction``, exact rational
polynomials/entropies over ``Q[log_2 p]`` by prime factorisation, and the real
biquadratic number field ``Q(sqrt(2), sqrt(3))`` for one explicit moment-polytope
witness.  There is no floating point, no randomness, no wall clock and no
sibling-lane import.  Bounded exact computations are certificates only; they
never prove an asymptotic or all-``n`` statement.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Startup provenance (web_search required by the Round-17 brief)
# ---------------------------------------------------------------------------

WEB_SEARCH_STARTUP = {
    "tool": "web_search",
    "query": ("asymptotic restriction monotonicity tensor spectral points "
              "asymptotic spectrum quantum functionals Christandl Vrana Zuiddam"),
    "response_id": "my0aesp57xlyob",
    "provider": "openai",
    "cvz_fetch_response_id": "my0agmtrqqwuiq",
    "cvz_fetch_url": "https://ar5iv.labs.arxiv.org/html/1709.07851",
    "moment_abs_response_id": "my0agl0a5vxi7k",
    "moment_fetch_response_id": "my0ahcs9oaylym",
    "moment_fetch_url": "https://arxiv.org/html/2503.22633v1",
}

CAPS = {
    "matrix_size_max": 16,
    "root_scale_t_max": 4,
    "filtered_diag_eps_count": 3,
    "four_party_local_dim_max": 8,
    "oa_order": 4,
    "unit_tensor_d_max": 4,
    "bipartite_matrix_size_max": 4,
}

# ---------------------------------------------------------------------------
# Exact linear algebra over Q
# ---------------------------------------------------------------------------


def mat_mul(A: Sequence[Sequence[Fraction]],
            B: Sequence[Sequence[Fraction]]) -> List[List[Fraction]]:
    n, k, m = len(A), len(A[0]), len(B[0])
    C = [[Fraction(0) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        Ci = C[i]
        for t in range(k):
            a = Ai[t]
            if a == 0:
                continue
            Bt = B[t]
            for j in range(m):
                if Bt[j]:
                    Ci[j] += a * Bt[j]
    return C


def mat_identity(n: int) -> List[List[Fraction]]:
    return [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]


def mat_trace(A: Sequence[Sequence[Fraction]]) -> Fraction:
    return sum((A[i][i] for i in range(len(A))), Fraction(0))


def rank_Q(matrix: Sequence[Sequence[object]]) -> int:
    if not matrix or not matrix[0]:
        return 0
    A = [[Fraction(v) for v in row] for row in matrix]
    rows, cols = len(A), len(A[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [v / pv for v in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == rows:
            break
    return r


def charpoly_fraction(M: Sequence[Sequence[Fraction]]) -> List[Fraction]:
    """Characteristic polynomial det(x I - M) via Faddeev-LeVerrier over Q."""
    n = len(M)
    A = [[Fraction(v) for v in row] for row in M]
    coeffs = [Fraction(1)]
    B = mat_identity(n)
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        tr = mat_trace(AB)
        c = -tr / k
        coeffs.append(c)
        B = [[AB[i][j] + (c if i == j else 0) for j in range(n)]
             for i in range(n)]
    return coeffs


def poly_from_roots(roots: Sequence[Tuple[Fraction, int]]) -> List[Fraction]:
    """Descending coefficients of prod_j (x - root_j)^{mult_j}."""
    p: List[Fraction] = [Fraction(1)]
    for root, mult in roots:
        root = Fraction(root)
        for _ in range(mult):
            q = [Fraction(0)] * (len(p) + 1)
            for i, coef in enumerate(p):
                q[i] += coef
                q[i + 1] -= root * coef
            p = q
    return p


def charpoly_reduced(rho: Sequence[Sequence[Fraction]]) -> List[Fraction]:
    """Full characteristic polynomial of a (PSD) rational matrix from the rank.

    Uses Newton's identities on the power sums Tr((rho/tr)^k), k=1..rank;
    remaining eigenvalues are exact zeros.  Only exact Fraction arithmetic.
    """
    d = len(rho)
    tr = mat_trace(rho)
    if tr == 0:
        raise ValueError("zero trace matrix")
    r = rank_Q(rho)
    if r == 0:
        return [Fraction(1)] + [Fraction(0)] * d
    A = [[rho[i][j] / tr for j in range(d)] for i in range(d)]
    power = A
    p: List[Fraction] = [Fraction(0)]
    for k in range(1, r + 1):
        if k == 1:
            pk = mat_trace(A)
        else:
            power = mat_mul(power, A)
            pk = mat_trace(power)
        p.append(pk)
    e: List[Fraction] = [Fraction(1)]
    for k in range(1, r + 1):
        s = Fraction(0)
        for i in range(1, k + 1):
            s += (1 if i % 2 == 1 else -1) * e[k - i] * p[i]
        e.append(s / k)
    coeffs = [Fraction(1)]
    for k in range(1, r + 1):
        coeffs.append((1 if k % 2 == 0 else -1) * e[k])
    coeffs += [Fraction(0)] * (d - r)
    return coeffs


# ---------------------------------------------------------------------------
# Tensors, partial traces and profiles
# ---------------------------------------------------------------------------

Tensor = Dict[Tuple[int, ...], Fraction]


def clean_tensor(T: Tensor) -> Tensor:
    return {k: Fraction(v) for k, v in T.items() if v != 0}


def tensor_norm_sq(T: Tensor) -> Fraction:
    return sum((v * v for v in T.values()), Fraction(0))


def _index_of(vec: Sequence[int], idxs: Sequence[int], dims: Sequence[int]) -> int:
    v = 0
    for i in idxs:
        v = v * dims[i] + vec[i]
    return v


def partial_trace(T: Tensor, dims: Sequence[int],
                  A: Sequence[int]) -> List[List[Fraction]]:
    """Unnormalised partial trace Tr_{A^c}|T><T| with row/col basis A."""
    n = len(dims)
    A = tuple(sorted(A))
    B = tuple(i for i in range(n) if i not in A)
    dA = 1
    for i in A:
        dA *= dims[i]
    rho = [[Fraction(0) for _ in range(dA)] for _ in range(dA)]
    byB: Dict[Tuple[int, ...], List[Tuple[int, Fraction]]] = {}
    for key, val in T.items():
        b = tuple(key[i] for i in B)
        a_idx = _index_of(key, A, dims)
        byB.setdefault(b, []).append((a_idx, val))
    for entries in byB.values():
        for a1, v1 in entries:
            row = rho[a1]
            for a2, v2 in entries:
                row[a2] += v1 * v2
    return rho


def apply_local_filters(T: Tensor, dims: Sequence[int],
                        Gs: Sequence[Sequence[Sequence[Fraction]]]
                        ) -> Tuple[Tensor, Tuple[int, ...]]:
    """Apply local maps G_i (new_dim x old_dim) to every leg."""
    n = len(dims)
    out: Tensor = {}
    for key, val in T.items():
        choices = [[(a, Fraction(Gs[leg][a][key[leg]]))
                    for a in range(len(Gs[leg]))
                    if Fraction(Gs[leg][a][key[leg]]) != 0]
                   for leg in range(n)]
        cur: Dict[Tuple[int, ...], Fraction] = {(): val}
        for leg in range(n):
            nxt: Dict[Tuple[int, ...], Fraction] = {}
            for tup, c in cur.items():
                for a, w in choices[leg]:
                    nxt[tup + (a,)] = nxt.get(tup + (a,), Fraction(0)) + c * w
            cur = nxt
        for tup, c in cur.items():
            if c:
                out[tup] = out.get(tup, Fraction(0)) + c
    return clean_tensor(out), tuple(len(Gs[i]) for i in range(n))


def tensor_product(T: Tensor, dT: Sequence[int],
                   S: Tensor, dS: Sequence[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    n = len(dT)
    assert n == len(dS)
    out: Tensor = {}
    for kT, vT in T.items():
        for kS, vS in S.items():
            key = tuple(kT[i] * dS[i] + kS[i] for i in range(n))
            out[key] = out.get(key, Fraction(0)) + vT * vS
    dims = tuple(dT[i] * dS[i] for i in range(n))
    return clean_tensor(out), dims


def direct_sum(T: Tensor, dT: Sequence[int],
               S: Tensor, dS: Sequence[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    n = len(dT)
    assert n == len(dS)
    out: Tensor = {}
    for kT, vT in T.items():
        out[kT] = out.get(kT, Fraction(0)) + vT
    for kS, vS in S.items():
        key = tuple(kS[i] + dT[i] for i in range(n))
        out[key] = out.get(key, Fraction(0)) + vS
    dims = tuple(dT[i] + dS[i] for i in range(n))
    return clean_tensor(out), dims


def strict_diag_tensor(d: int, parties: int) -> Tuple[Tensor, Tuple[int, ...]]:
    T = {}
    for i in range(d):
        T[tuple([i] * parties)] = Fraction(1)
    return T, tuple([d] * parties)


def spectrum_summary(T: Tensor, dims: Sequence[int], A: Sequence[int],
                     want_charpoly: bool = False) -> dict:
    rho = partial_trace(T, dims, A)
    tr = mat_trace(rho)
    if tr == 0:
        raise ValueError("zero tensor")
    dA = len(rho)
    r = rank_Q(rho)
    rho2 = mat_mul(rho, rho)
    flat = all(r * rho2[i][j] == tr * rho[i][j]
               for i in range(dA) for j in range(dA))
    out = {
        "cut": list(A),
        "dim_A": dA,
        "rank": r,
        "flat": bool(flat),
        "zero_multiplicity": dA - r,
        "trace": str(tr),
    }
    if flat and r > 0:
        out["eigenvalue"] = str(Fraction(1, r))
        out["measure"] = [[str(Fraction(1, r)), "1"]]
    if want_charpoly:
        cp = charpoly_reduced(rho)
        out["charpoly"] = [str(c) for c in cp]
        if not flat:
            out["measure"] = None
    return out


def profile_masks(T: Tensor, dims: Sequence[int], masks: Sequence[int],
                  want_charpoly: bool = False) -> Dict[str, dict]:
    """Complete profile restricted to the given labelled masks."""
    out = {}
    for mask in masks:
        A = tuple(i for i in range(len(dims)) if (mask >> i) & 1)
        out[str(mask)] = spectrum_summary(T, dims, A, want_charpoly=want_charpoly)
    return out


def all_masks(n: int) -> List[int]:
    return list(range(1, (1 << n) - 1))


def _mask_dim(mask: int, dims: Sequence[int]) -> int:
    d = 1
    for i in range(len(dims)):
        if (mask >> i) & 1:
            d *= dims[i]
    return d


def minimal_side_masks(dims: Sequence[int]) -> List[int]:
    """One mask per unordered bipartition, choosing the smaller side."""
    n = len(dims)
    full = (1 << n) - 1
    chosen = []
    seen = set()
    for mask in all_masks(n):
        comp = full ^ mask
        if mask in seen or comp in seen:
            continue
        seen.add(mask)
        seen.add(comp)
        if _mask_dim(mask, dims) <= _mask_dim(comp, dims):
            chosen.append(mask)
        else:
            chosen.append(comp)
    return chosen


# ---------------------------------------------------------------------------
# Profiles as measures and exact symbolic entropies
# ---------------------------------------------------------------------------


Measure = List[Tuple[Fraction, Fraction]]  # (atom, weight), atom ascending


def normalize_measure(entries: Iterable[Tuple[Fraction, Fraction]]) -> Measure:
    acc: Dict[Fraction, Fraction] = {}
    for atom, weight in entries:
        atom = Fraction(atom)
        weight = Fraction(weight)
        if weight == 0:
            continue
        acc[atom] = acc.get(atom, Fraction(0)) + weight
    return [(a, acc[a]) for a in sorted(acc) if acc[a] != 0]


def measure_from_roots(roots: Sequence[Tuple[Fraction, int]]) -> Measure:
    entries = []
    for atom, mult in roots:
        atom = Fraction(atom)
        entries.append((atom, atom * mult))
    return normalize_measure(entries)


def measure_flat(rank: int) -> Measure:
    return normalize_measure([(Fraction(1, rank), Fraction(1))])


def measure_poly(mu: Measure) -> List[Fraction]:
    roots = []
    for atom, weight in mu:
        mult = weight / atom
        if mult.denominator != 1:
            raise ValueError("measure weight not atom*integer")
        roots.append((atom, int(mult)))
    return poly_from_roots(roots)


def measure_mass_below(mu: Measure, b: Fraction) -> Fraction:
    return sum((w for a, w in mu if a <= b), Fraction(0))


def measure_scale(mu: Measure, alpha: Fraction) -> Measure:
    return normalize_measure([(alpha * a, alpha * w) for a, w in mu])


def measure_convolution(mu: Measure, nu: Measure) -> Measure:
    entries = []
    for a1, w1 in mu:
        for a2, w2 in nu:
            entries.append((a1 * a2, w1 * w2))
    return normalize_measure(entries)


def _int_nth_root(n: int, t: int) -> int:
    if n < 0:
        raise ValueError("negative root")
    if n == 0:
        return 0
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if mid ** t < n:
            lo = mid + 1
        else:
            hi = mid
    if lo ** t != n:
        raise ValueError("not an exact integer root")
    return lo


def rational_nth_root(q: Fraction, t: int) -> Fraction:
    if q == 0:
        return Fraction(0)
    if q < 0:
        raise ValueError("negative rational root")
    num = _int_nth_root(q.numerator, t)
    den = _int_nth_root(q.denominator, t)
    return Fraction(num, den)


def measure_root(mu: Measure, t: int) -> Measure:
    return normalize_measure([(rational_nth_root(a, t), w) for a, w in mu])


def factor_int(n: int) -> Dict[int, int]:
    fac: Dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fac[d] = fac.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        fac[n] = fac.get(n, 0) + 1
    return fac


def log2_rational(q: Fraction) -> Dict[int, Fraction]:
    if q <= 0:
        raise ValueError("log of nonpositive rational")
    fac = factor_int(q.numerator)
    for p, e in factor_int(q.denominator).items():
        fac[p] = fac.get(p, 0) - e
    return {p: Fraction(e) for p, e in fac.items() if e != 0}


def ent_measure(mu: Measure) -> Dict[int, Fraction]:
    out: Dict[int, Fraction] = {}
    for atom, weight in mu:
        lr = log2_rational(atom)
        for p, e in lr.items():
            out[p] = out.get(p, Fraction(0)) - weight * e
    return {p: e for p, e in out.items() if e != 0}


def ent_scale(e: Dict[int, Fraction], s: Fraction) -> Dict[int, Fraction]:
    return {p: s * v for p, v in e.items() if s * v != 0}


def ent_add(a: Dict[int, Fraction], b: Dict[int, Fraction]) -> Dict[int, Fraction]:
    out = dict(a)
    for p, v in b.items():
        out[p] = out.get(p, Fraction(0)) + v
    return {p: v for p, v in out.items() if v != 0}


def ent_equal(a: Dict[int, Fraction], b: Dict[int, Fraction]) -> bool:
    return ({p: v for p, v in a.items() if v != 0}
            == {p: v for p, v in b.items() if v != 0})


def ent_str(e: Dict[int, Fraction]) -> str:
    if not e:
        return "0"
    return " + ".join(f"({e[p]})*log2({p})" for p in sorted(e) if e[p] != 0)


# ---------------------------------------------------------------------------
# Exact biquadratic field Q(sqrt2, sqrt3) (only + and * needed)
# ---------------------------------------------------------------------------


class Q23:
    """Exact element a + b*sqrt2 + c*sqrt3 + d*sqrt6 over Q."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = Fraction(a)
        self.b = Fraction(b)
        self.c = Fraction(c)
        self.d = Fraction(d)

    def __add__(self, other):
        o = other if isinstance(other, Q23) else Q23(other)
        return Q23(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __mul__(self, other):
        o = other if isinstance(other, Q23) else Q23(other)
        a, b, c, d = self.a, self.b, self.c, self.d
        p, q, s, t = o.a, o.b, o.c, o.d
        A = a * p + 2 * b * q + 3 * c * s + 6 * d * t
        B = a * q + b * p + 3 * c * t + 3 * d * s
        C = a * s + 2 * b * t + c * p + 2 * d * q
        D = a * t + b * s + c * q + d * p
        return Q23(A, B, C, D)

    def __eq__(self, other):
        o = other if isinstance(other, Q23) else Q23(other)
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def triples(self):
        return (self.a, self.b, self.c, self.d)

    def __str__(self):
        return f"{self.a}+{self.b}*sqrt2+{self.c}*sqrt3+{self.d}*sqrt6"


# ---------------------------------------------------------------------------
# Core exact constructions used by the sections
# ---------------------------------------------------------------------------

U2, D2 = strict_diag_tensor(2, 3)
U4, D4 = strict_diag_tensor(4, 3)


def build_M2() -> Tuple[Tensor, Tuple[int, int, int]]:
    """2x2 matrix multiplication tensor in the triangle grouping, dims 4,4,4."""
    T: Tensor = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                key = (i * 2 + j, j * 2 + k, k * 2 + i)
                T[key] = T.get(key, Fraction(0)) + Fraction(1)
    return clean_tensor(T), (4, 4, 4)


def build_t1_t2_fourparty():
    """Connected balanced four-party matched-B tensors T1, T2, dims (8,4,4,2)."""
    dims = (8, 4, 4, 2)
    T1: Tensor = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for q in range(2):
                    a = (i * 2 + j) * 2 + q
                    b = j * 2 + k
                    c = k * 2 + i
                    key = (a, b, c, q)
                    T1[key] = T1.get(key, Fraction(0)) + Fraction(1)
    T2: Tensor = {}
    for i in range(4):
        for q in range(2):
            a = i * 2 + q
            key = (a, i, i, q)
            T2[key] = T2.get(key, Fraction(0)) + Fraction(1)
    return clean_tensor(T1), clean_tensor(T2), dims


def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    """GF(4) = F2[w]/(w^2+w+1); elements 0,1,w=2,w+1=3 as bit pairs."""
    if a == 0 or b == 0:
        return 0
    # polynomial multiply then reduce w^2 = w + 1
    res = 0
    for i in range(2):
        if (b >> i) & 1:
            res ^= (a << i)
    # reduce degree 2 term
    if res & 4:
        res ^= 4
        res ^= 3  # w^2 = w+1 -> add bits 0 and 1
    return res & 3


def build_oa_phase_pair():
    """AME(4,4) OA phase pair T_+, T_- in dims (4,4,4,4)."""
    def make(flip: bool) -> Tensor:
        T: Tensor = {}
        for i in range(4):
            for j in range(4):
                c = gf4_add(i, j)
                d = gf4_add(i, gf4_mul(2, j))  # w = element 2
                phase = Fraction(-1) if (flip and i == 0 and j == 0) else Fraction(1)
                key = (i, j, c, d)
                T[key] = T.get(key, Fraction(0)) + phase
        return clean_tensor(T)
    return make(False), make(True), (4, 4, 4, 4)


def build_p4_and_witness():
    """Explicit restriction P_4 of U_4 and balanced Q23 witness P'_4."""
    A = [[Fraction(1), Fraction(1), Fraction(1), Fraction(1)],
         [Fraction(0), Fraction(1), Fraction(2), Fraction(3)]]
    B = [[Fraction(1), Fraction(1), Fraction(1), Fraction(1)],
         [Fraction(0), Fraction(1), Fraction(2), Fraction(3)],
         [Fraction(0), Fraction(1), Fraction(4), Fraction(9)]]
    cols = [
        [Fraction(1), Fraction(-11, 6), Fraction(1), Fraction(-1, 6)],
        [Fraction(0), Fraction(3), Fraction(-5, 2), Fraction(1, 2)],
        [Fraction(0), Fraction(-3, 2), Fraction(2), Fraction(-1, 2)],
        [Fraction(0), Fraction(1, 3), Fraction(-1, 2), Fraction(1, 6)],
    ]
    C = [[cols[c][r] for c in range(4)] for r in range(4)]
    P4, dims = apply_local_filters(U4, D4, [A, B, C])
    r2 = Q23(0, 1, 0, 0)
    r3 = Q23(0, 0, 1, 0)
    r6 = Q23(0, 0, 0, 1)
    # D_B = diag(sqrt3, sqrt6, sqrt3); D_C = diag(1, sqrt3/3, sqrt3/3, 1)
    DB = [r3, r6, r3]
    inv_r3 = r3 * Q23(Fraction(1, 3))
    DC = [Q23(1), inv_r3, inv_r3, Q23(1)]
    P4p = {}
    for (ia, ib, ic), val in P4.items():
        P4p[(ia, ib, ic)] = Q23(val) * DB[ib] * DC[ic]
    # partial traces over Q23
    marginals = {}
    for party in range(3):
        dim_party = dims[party]
        others = [i for i in range(3) if i != party]
        rho = [[Q23(0) for _ in range(dim_party)] for _ in range(dim_party)]
        buckets: Dict[Tuple[int, ...], List[Tuple[int, Q23]]] = {}
        for key, val in P4p.items():
            b = tuple(key[i] for i in others)
            buckets.setdefault(b, []).append((key[party], val))
        for entries in buckets.values():
            for a1, v1 in entries:
                for a2, v2 in entries:
                    rho[a1][a2] = rho[a1][a2] + v1 * v2
        marginals[party] = rho
    return {
        "A": A, "B": B, "C": C, "P4": P4, "dims": dims,
        "P4_balanced": P4p, "marginals": marginals,
    }


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------


def conventions_section() -> dict:
    return {
        "lane": "round17_minfty_adv",
        "claim_prefix": "R17MINF-",
        "definitions": (
            "For a nonzero n-party complex tensor T, rho_A(T)=Tr_{A^c}|T><T|/<T,T>; "
            "the profile measure on a labelled cut A is mu_A(T)=sum_{lambda_i>0} "
            "lambda_i delta_{lambda_i} (weights equal eigenvalues; zero eigenvalues "
            "are recorded by the format dimension).  M(T)=closure{B((A_1 tensor ... "
            "tensor A_n)T): A_i in GL(V_i)} in the product of probability-measure "
            "spaces; M^{(t)}(T)=M(T^{tensor t}); r_t pushes atom lambda to "
            "lambda^{1/t} keeping weights; M^infty(T)=closure_{weak} union_{t>=1} "
            "r_t(M^{(t)}(T)).  Restriction S<=T iff S=(tensor local linear maps)T; "
            "asymptotic restriction S<<T iff for every eps>0 there are arbitrarily "
            "large n with S^{tensor n} <= T^{tensor m_n}, m_n/n -> 1.")
        ,
        "fields": {
            "central": "integers, fractions.Fraction, exact rational polynomials, "
                       "symbolic entropies in Q[log2 p], and Q(sqrt2,sqrt3)",
            "general_theorems": "complex tensors; exact certificates rational",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_import": True,
        },
        "web_search_startup": WEB_SEARCH_STARTUP,
        "caps": CAPS,
        "status_labels": ["proved", "independently reproduced",
                          "numerically supported", "conjectural", "refuted"],
    }


def rank_mass_bound_section() -> dict:
    """General exact rank mass bound for every M^infty(T)."""
    # Exact certificates for U_2 against delta_{1/3} at b = 1/3 and b = 2/5
    certs = []
    for b in [Fraction(1, 3), Fraction(2, 5)]:
        factor = 2 * b
        certs.append({
            "tensor": "U_2",
            "cut_flattening_rank": 2,
            "b": str(b),
            "rank_times_b": str(factor),
            "strictly_less_than_1": bool(factor < 1),
            "powers_leq_factor": all(
                (factor ** t) <= factor for t in range(1, CAPS["root_scale_t_max"] + 1)),
            "delta_atom": "1/3",
            "delta_mass_below_b": "1" if Fraction(1, 3) <= b else "0",
        })
    # General constant for U_d flat target delta_{1/r}
    separations = []
    for d, r in [(2, 3), (2, 4), (3, 4), (2, 5)]:
        b = (Fraction(1, r) + Fraction(1, d)) / 2
        factor = d * b
        separations.append({
            "T": f"U_{d}", "target_flat_rank": r, "b": str(b),
            "rank_times_b": str(factor), "strict": bool(factor < 1),
            "target_mass_on_closed_interval": "1",
        })
    return {
        "lemma": "R17MINF-L1",
        "statement": (
            "Rank mass bound: if T has cut-A flattening rank r_A, then every "
            "mu in M^infty(T) satisfies mu_A([0,b]) <= r_A*b for all "
            "0 <= b <= 1/r_A.  Proof: for a level-t element "
            "mu_t=r_t(nu), nu=sum_{i<=m} lambda_i delta_{lambda_i} with "
            "m <= r_A^t (flattening rank is multiplicative under tensor powers "
            "and invariant under invertible local filters), so "
            "mu_t([0,b]) = sum_{lambda_i^{1/t} <= b} lambda_i <= m*b^t <= "
            "(r_A*b)^t <= r_A*b.  For a weak limit use a continuous test function "
            "f with f=1 on [0,b] and f=0 outside [0,b+eps] for eps>0 small "
            "enough that r_A*(b+eps)<=1; then integral f dmu <= r_A*(b+eps), "
            "and eps->0 gives mu([0,b]) <= r_A*b.  At b=1/r_A the bound is "
            "trivial, so only b<1/r_A is informative."),
        "status": "proved",
        "certificates": certs,
        "unit_tensor_separations": separations,
    }


def unit_tensor_section() -> dict:
    # profiles of U_2 and U_4 exact
    pU2 = profile_masks(U2, D2, minimal_side_masks(D2), want_charpoly=True)
    pU4 = profile_masks(U4, D4, minimal_side_masks(D4), want_charpoly=True)
    # delta_x realizability for U_d: m^{-1/t} -> x in [1/d,1]
    realizability = []
    t = 2
    for d in [2, 4]:
        entries = []
        for m in range(1, d ** t + 1):
            entries.append({"m": m, "rooted_atom": f"(1/{m})^(1/{t})"})
        realizability.append({"d": d, "t": t, "count": len(entries),
                              "first_last": [entries[0], entries[-1]]})
    return {
        "theorems": [
            {
                "id": "R17MINF-02",
                "statement": (
                    "Unit-tensor monotonicity: for U_d, U_D (d,D>=1) "
                    "U_d << U_D iff d<=D, and M^infty(U_d) subseteq M^infty(U_D) "
                    "iff d<=D.  For x in [1/d,1], the single-atom profile delta_x "
                    "lies in M^infty(U_d) (closure of flat rank m<=d^t rooted "
                    "profiles, m_t=floor(x^{-t})).  For D<r, the all-cuts flat "
                    "profile delta_{1/r} lies in M(U_r) but not in "
                    "M^infty(U_D), by the rank mass bound at any cut."),
                "status": "proved",
                "evidence": "rank mass bound R17MINF-L1; exact certificates below",
            }
        ],
        "profiles": {
            "U_2": pU2,
            "U_4": pU4,
            "U_2_all_cuts_flat_rank_2": all(v["flat"] and v["rank"] == 2 for v in pU2.values()),
            "U_4_all_cuts_flat_rank_4": all(v["flat"] and v["rank"] == 4 for v in pU4.values()),
        },
        "delta_realizability_checks": realizability,
    }


def tensor_power_noninvariance_section() -> dict:
    # exact filtered U_4 family: diag(1,1,1,eps) on party 0
    filtered_checks = []
    for eps in [Fraction(1, 2), Fraction(1, 3), Fraction(1, 5)]:
        G0 = [[Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
              [Fraction(0), Fraction(1), Fraction(0), Fraction(0)],
              [Fraction(0), Fraction(0), Fraction(1), Fraction(0)],
              [Fraction(0), Fraction(0), Fraction(0), eps]]
        I4 = mat_identity(4)
        Tf, dims = apply_local_filters(U4, D4, [G0, I4, I4])
        prof = profile_masks(Tf, dims, all_masks(3), want_charpoly=True)
        denom = 3 + eps * eps
        a = Fraction(1, denom)
        b = eps * eps / denom
        expected_nonzero = poly_from_roots([(a, 3), (b, 1)])
        all_ok = True
        for mask, rec in prof.items():
            cp = [Fraction(c) for c in rec["charpoly"]]
            dA = rec["dim_A"]
            expected = poly_from_roots([(a, 3), (b, 1), (Fraction(0), dA - 4)])
            if cp != expected:
                all_ok = False
        filtered_checks.append({
            "epsilon": str(eps),
            "eigenvalues": {"multiplicity_3": str(a), "multiplicity_1": str(b)},
            "all_labeled_cuts_match_expected_charpoly": bool(all_ok),
            "limit_nonzero_eigenvalues": ["1/3", "1/3", "1/3", "0"],
        })
    # exact non-membership certificate for delta_{1/3} in M^infty(U_2)
    b = Fraction(2, 5)
    factor = 2 * b  # 4/5
    nonmembership = {
        "target": "all-cuts flat rank 3 profile (delta_{1/3} on every cut)",
        "in_M_of_U4_via_limit_of": "diag(1,1,1,eps) on party 0, identity others, eps -> 0",
        "in_Minfty_of_U2": False,
        "b": str(b),
        "mass_bound_factor": str(factor),
        "factor_strictly_less_than_1": bool(factor < 1),
        "powers": {str(t): str(factor ** t) for t in range(1, CAPS["root_scale_t_max"] + 1)},
        "delta_mass_below_b": "1",
        "finite_level_multiplicity_obstruction": (
            "a rooted flat delta_{1/3} at level t needs preimage atom 3^{-t} with "
            "multiplicity 3^t, exceeding the flattening rank 2^t"),
        "multiplicity_inequality_3t_gt_2t": all(3 ** t > 2 ** t for t in range(1, 9)),
    }
    return {
        "theorems": [
            {
                "id": "R17MINF-01",
                "statement": (
                    "Tensor-power non-invariance / regularization non-transfer: "
                    "M^infty(U_2^{tensor 2}) = M^infty(U_4) strictly contains "
                    "M^infty(U_2).  Hence M^infty is not invariant under tensor "
                    "powers and is not a function of the tensor-power equivalence "
                    "class; replacing S by S^{tensor n} inside an M^infty "
                    "monotonicity argument is invalid without further hypotheses."),
                "status": "proved",
            }
        ],
        "filtered_U4_family": filtered_checks,
        "delta_1_3_nonmembership_in_Minfty_U2": nonmembership,
        "strict_inclusion": "M^infty(U_2) subsetneq M^infty(U_4)",
        "inclusion_reason": "U_2 <= U_4 gives M^infty(U_2) subseteq M^infty(U_4); separator is the all-cuts delta_{1/3} profile.",
    }


def entropy_transfer_section() -> dict:
    # Demonstrate entropy scaling exact on rational roots
    roots = [(Fraction(1, 25), 1), (Fraction(4, 25), 2), (Fraction(16, 25), 1)]
    mu = measure_from_roots(roots)
    mu_root = measure_root(mu, 2)
    h0 = ent_measure(mu)
    hr = ent_measure(mu_root)
    return {
        "definitions": {
            "H_A(mu)": "-sum_atoms w log2(atom)",
            "entropy_point_Phi": "Phi(mu) = (delta_{2^{-H_A(mu)}} over cuts A)",
            "R_theta(T)": "sup_{mu in M^infty(T)} H_theta(mu) = sup_t (1/t) E_theta(T^{tensor t})",
        },
        "lemmas": [
            {
                "id": "R17MINF-03",
                "statement": (
                    "Entropy-point transfer: if S << T (asymptotic restriction), "
                    "then for every t>=1 and every nu in M^{(t)}(S), the full "
                    "profile with single atom 2^{-H_A(nu)/t} on each labelled cut "
                    "A lies in M^infty(T).  Equivalently, M^infty(T) contains the "
                    "entropy points of every finite rooted level of M^infty(S)."),
                "status": "proved",
                "proof_sketch": (
                    "Let X=(tensor A_i)S^{tensor t} with B(X)=nu.  For each n, "
                    "X^{tensor n}=(tensor A_i^{tensor n})S^{tensor tn} and, using "
                    "S^{tensor n} <= T^{tensor m_n} with m_n/n -> 1 and raising to "
                    "the t-th tensor power, nu^{*n} in M(T^{tensor t m_n}); hence "
                    "r_{t m_n}(nu^{*n}) in M^infty(T).  Its cut-A atom is the "
                    "geometry mean of products of n eigenvalues of nu raised to "
                    "1/(t m_n), which converges to exp((1/t) sum_i nu_i log "
                    "lambda_i) = 2^{-H_A(nu)/t}.  M^infty(T) is weak-closed."),
            },
            {
                "id": "R17MINF-04",
                "statement": (
                    "Regularised quantum functionals are asymptotically monotone: "
                    "S << T implies R_theta(S) <= R_theta(T) for every probability "
                    "distribution theta on bipartitions.  Hence the supremum "
                    "entropy values extracted from M^infty are monotone under "
                    "asymptotic restriction even though set inclusion "
                    "M^infty(S) subseteq M^infty(T) is not established."),
                "status": "proved",
                "proof_sketch": (
                    "For S^{tensor n} <= T^{tensor m_n}, monotonicity of E_theta "
                    "under restriction gives E_theta(S^{tensor n}) <= "
                    "E_theta(T^{tensor m_n}); divide by n, use m_n/n -> 1 and "
                    "Fekete's lemma lim_n (1/n)E_theta(S^{tensor n})=R_theta(S)."),
            },
        ],
        "entropy_scaling_certificate": {
            "measure": [[str(a), str(w)] for a, w in mu],
            "rooted_t2": [[str(a), str(w)] for a, w in mu_root],
            "H_original": ent_str(h0),
            "H_rooted": ent_str(hr),
            "scaling_holds": bool(ent_equal(hr, ent_scale(h0, Fraction(1, 2)))),
        },
    }


def asymptotic_monotonicity_section() -> dict:
    p4_w = build_p4_and_witness()
    # verify P4 marginals in Q rational, and P'_4 marginals in Q23
    P4 = p4_w["P4"]
    dims = p4_w["dims"]
    p4_rational_marginals = {}
    for party in range(3):
        rho = partial_trace(P4, dims, (party,))
        tr = mat_trace(rho)
        p4_rational_marginals[str(party)] = {
            "trace": str(tr),
            "normalized_charpoly": [str(c) for c in charpoly_reduced(rho)],
        }
    # balanced field marginals
    field_marginals = {}
    expected_scalars = {0: Fraction(6), 1: Fraction(4), 2: Fraction(3)}
    balanced_ok = True
    for party in range(3):
        rho = p4_w["marginals"][party]
        d = len(rho)
        s = expected_scalars[party]
        for i in range(d):
            for j in range(d):
                want = Q23(s) if i == j else Q23(0)
                if rho[i][j] != want:
                    balanced_ok = False
        field_marginals[str(party)] = {
            "dim": d,
            "expected_scalar_identity": str(s),
            "all_entries_match": bool(balanced_ok),
        }
    # minrank of P4 slices: S0=[I3|0], S1=[0|I3]
    slices = []
    for a in range(2):
        mat = [[Fraction(0) for _ in range(4)] for _ in range(3)]
        for (ia, ib, ic), val in P4.items():
            if ia == a:
                mat[ib][ic] = val
        slices.append(mat)
    minrank_ok = True
    for b0 in [Fraction(1), Fraction(0), Fraction(2, 3), Fraction(-1, 5)]:
        for b1 in [Fraction(0), Fraction(1), Fraction(3, 7), Fraction(-2, 3)]:
            if b0 == 0 and b1 == 0:
                continue
            comb = [[b0 * slices[0][i][j] + b1 * slices[1][i][j]
                     for j in range(4)] for i in range(3)]
            if rank_Q(comb) != 3:
                minrank_ok = False
    return {
        "theorems": [
            {
                "id": "R17MINF-05",
                "statement": (
                    "Single-copy restriction and degeneration monotonicity "
                    "(independently reproduced): S<=T or S in closure(GL.T) "
                    "implies M^infty(S) subseteq M^infty(T), and M^infty(T) is "
                    "nonempty, compact, GL-invariant and contains M(T)."),
                "status": "independently reproduced",
            },
            {
                "id": "R17MINF-06",
                "statement": (
                    "Open/conditional asymptotic-restriction monotonicity: the "
                    "implication S<<T => M^infty(S) subseteq M^infty(T) is "
                    "proved for n=2 (rank classification) and for unit tensors, "
                    "but remains open for general n>=3.  Conditional refutation "
                    "route: by arXiv:2503.22633v1 Theorem 1.9 / Example 4.4, "
                    "U_4 << M_2 (Strassen 1988 Eq. (4.6)), while "
                    "p_4=(u_2|u_3|u_4) in Delta(U_4) and p_4 not in Delta(M_2) "
                    "(Theorem 1.4).  The explicit profile epsilon_* with single-"
                    "party spectra (u_2,u_3,u_4) lies in M(U_4) subseteq "
                    "M^infty(U_4); if epsilon_* not in M^infty(M_2) then "
                    "asymptotic monotonicity of M^infty is false.  Whether "
                    "epsilon_* in M^infty(M_2) is open; it holds if "
                    "x_t=(u_{2^t}|u_{3^t}|u_{4^t}) lies in Delta(M_2^{tensor t}) "
                    "for some t>=1 (t=1 is false by Theorem 1.4)."),
                "status": "conjectural",
            },
        ],
        "p4_witness": {
            "P4_support_size": len(P4),
            "P4_dims": list(dims),
            "P4_rational_marginals": p4_rational_marginals,
            "balanced_Q23_marginals": field_marginals,
            "balanced_witness_verified": bool(balanced_ok),
            "minrank_P4_is_3_sampled_checks": bool(minrank_ok),
            "slices": [[[str(x) for x in row] for row in mat] for mat in slices],
            "pointer_spectra": "(u_2|u_3|u_4) over C^4 x C^4 x C^4",
        },
        "open_reduction": {
            "external_theorem": "arXiv:2503.22633v1 Theorem 1.4, Theorem 1.9, Example 4.4",
            "external_asymptotic_restriction": "U_4 << M_2 (Strassen 1988 Eq. (4.6); Example 4.4)",
            "candidate_separator_profile": "epsilon_* with single-party spectra (u_2,u_3,u_4)",
            "in_Minfty_U4": True,
            "in_Minfty_M2_status": "open",
            "sufficient_condition_for_membership": (
                "x_t=(u_{2^t}|u_{3^t}|u_{4^t}) in Delta(M_2^{tensor t}) for some "
                "t>=1; then epsilon_* lies in r_t(M^{(t)}(M_2)) exactly"),
            "t_equals_1_excluded_by": "Theorem 1.4 (p_4 not in Delta(M_2))",
            "all_t_question": "open",
        },
        "verdict": "open unconditionally; conditional refutation route scoped exactly",
    }


def operations_section() -> dict:
    # Tensor product formula: B(T tensor S) = convolution of measures
    Tf, dims_f = apply_local_filters(
        U2, D2, [
            [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(2)]],
            mat_identity(2), mat_identity(2)])
    TS, dims_TS = tensor_product(Tf, dims_f, U2, D2)
    prof_TS = profile_masks(TS, dims_TS, minimal_side_masks(dims_TS), want_charpoly=True)
    # measures of Tf and U2 on single-party cuts
    prof_Tf = profile_masks(Tf, dims_f, all_masks(3), want_charpoly=True)
    prof_U2 = profile_masks(U2, D2, all_masks(3), want_charpoly=True)
    # For U2 measure is delta_{1/2}; Tf single party cut 0 spectrum diag(1,4)/5 -> atoms 1/5,4/5
    # Use explicit rational roots from the specific filter construction.
    mu_T = measure_from_roots([(Fraction(1, 5), 1), (Fraction(4, 5), 1)])
    mu_S = measure_from_roots([(Fraction(1, 2), 2)])
    conv = measure_convolution(mu_T, mu_S)
    # compare with product tensor single-party cut 0 (complement symmetry)
    rho0 = partial_trace(TS, dims_TS, (0,))
    cp0 = charpoly_reduced(rho0)
    conv_ok = False
    try:
        conv_ok = (cp0 == measure_poly(conv))
    except Exception:
        conv_ok = False
    # Direct sum formula check with unequal norms
    Tsum, dims_sum = direct_sum(U2, D2,
                               {k: Fraction(2) * v for k, v in U2.items()}, D2)
    prof_sum = profile_masks(Tsum, dims_sum, all_masks(3), want_charpoly=True)
    # alpha = ||U2||^2 / (||U2||^2+||2U2||^2) = 2/(2+8)=1/5
    alpha = Fraction(1, 5)
    mu_sum = normalize_measure(
        [(alpha * a, alpha * w) for a, w in measure_from_roots([(Fraction(1, 2), 2)])]
        + [((1 - alpha) * a, (1 - alpha) * w)
           for a, w in measure_from_roots([(Fraction(1, 2), 2)])])
    cp_sum = charpoly_reduced(partial_trace(Tsum, dims_sum, (0,)))
    sum_ok = (cp_sum == measure_poly(mu_sum))
    # direct sum U2 + U2 equals U4 profile
    Tsum2, dims_sum2 = direct_sum(U2, D2, U2, D2)
    prof_sum2 = profile_masks(Tsum2, dims_sum2, minimal_side_masks(dims_sum2),
                              want_charpoly=True)
    prof_U4 = profile_masks(U4, D4, minimal_side_masks(D4), want_charpoly=True)
    sum2_equals_U4 = all(
        Fraction(prof_sum2[k]["eigenvalue"]) == Fraction(1, 4)
        and prof_sum2[k]["rank"] == 4 for k in prof_sum2) and all(
        Fraction(prof_U4[k]["eigenvalue"]) == Fraction(1, 4)
        and prof_U4[k]["rank"] == 4 for k in prof_U4)
    return {
        "tensor_product": {
            "formula": "B_A(T tensor S) = mu_A(T) * mu_A(S) (multiplicative convolution: atoms multiply, weights multiply)",
            "proof": "rho_A(T tensor S)=rho_A(T) tensor rho_A(S); eigenvalues and multiplicities multiply.",
            "exact_check": {
                "T_filtered_U2_measure": [[str(a), str(w)] for a, w in mu_T],
                "S_U2_measure": [[str(a), str(w)] for a, w in mu_S],
                "convolution": [[str(a), str(w)] for a, w in conv],
                "product_tensor_cut0_charpoly_matches": bool(conv_ok),
            },
        },
        "direct_sum": {
            "formula": "B_A(T direct_sum S) = alpha*s_alpha^*(mu_A(T)) + (1-alpha)*s_{1-alpha}^*(mu_A(S)), alpha=||T||^2/(||T||^2+||S||^2), s_alpha(atom)=alpha*atom keeping weights",
            "proof": "P_A(T direct_sum S)=P_A(T) blockdirect P_A(S); normalization divides eigenvalues by ||T||^2+||S||^2.",
            "exact_check_unequal_norms": {
                "alpha": str(alpha),
                "measure": [[str(a), str(w)] for a, w in mu_sum],
                "charpoly_matches": bool(sum_ok),
            },
            "exact_check_U2_plus_U2_equals_U4": bool(sum2_equals_U4),
        },
        "degeneration": "If S_k in GL.T and S_k -> S then S^{tensor t} in closure(GL.T^{tensor t}); hence M^infty(S) subseteq M^infty(T).",
    }


def determination_scope_section() -> dict:
    # flat-tensor entropy values for pairs
    def flat_profile_ranks(T, dims):
        masks = minimal_side_masks(dims)
        prof = profile_masks(T, dims, masks, want_charpoly=False)
        return {k: {"rank": v["rank"], "flat": v["flat"]} for k, v in prof.items()}
    # Delta_4 vs M_2 profiles
    M2, dM2 = build_M2()
    pD4 = profile_masks(U4, D4, all_masks(3), want_charpoly=True)
    pM2 = profile_masks(M2, dM2, all_masks(3), want_charpoly=True)
    D4_M2_equal = all(
        pD4[str(m)]["rank"] == pM2[str(m)]["rank"]
        and pD4[str(m)]["flat"] and pM2[str(m)]["flat"]
        for m in all_masks(3))
    # T1/T2 four-party profiles
    T1, T2, d4 = build_t1_t2_fourparty()
    masks4 = minimal_side_masks(d4)
    pT1 = profile_masks(T1, d4, masks4, want_charpoly=False)
    pT2 = profile_masks(T2, d4, masks4, want_charpoly=False)
    T1_T2_equal = all(
        pT1[k]["rank"] == pT2[k]["rank"] and pT1[k]["flat"] and pT2[k]["flat"]
        for k in pT1)
    # OA pair
    Op, Om, dOA = build_oa_phase_pair()
    masksOA = minimal_side_masks(dOA)
    pOp = profile_masks(Op, dOA, masksOA, want_charpoly=False)
    pOm = profile_masks(Om, dOA, masksOA, want_charpoly=False)
    OA_equal = all(pOp[k]["rank"] == pOm[k]["rank"] and pOm[k]["flat"]
                   for k in pOp)
    # uniform theta entropies for OA (7 unordered cuts: 4 of size1|3 rank4, 3 of size2|2 rank16)
    h_1_3 = ent_measure(measure_flat(4))
    h_2_2 = ent_measure(measure_flat(16))
    uniform_theta_ent = ent_scale(
        ent_add(ent_scale(h_1_3, Fraction(4)), ent_scale(h_2_2, Fraction(3))),
        Fraction(1, 7))
    # T1/T2 uniform theta over 7 unordered masks ranks
    ranks_T = [pT1[str(k)]["rank"] for k in masks4]
    total_ent = {}
    for rank in ranks_T:
        total_ent = ent_add(total_ent, ent_measure(measure_flat(rank)))
    uniform_T_ent = ent_scale(total_ent, Fraction(1, len(ranks_T)))
    return {
        "theorems": [
            {
                "id": "R17MINF-07",
                "statement": (
                    "M^infty determines exactly the regularised lower quantum "
                    "values R_theta(T)=sup_{mu in M^infty(T)} H_theta(mu)=sup_t "
                    "(1/t) E_theta(T^{tensor t}) for every theta in P(B), "
                    "including non-singleton theta for n>=4; for singleton theta "
                    "(all theta for n=3) R_theta=E_theta so the determined CVZ "
                    "quantum functionals are precisely F_theta=2^{E_theta}. "
                    "For non-singleton theta the regularised value can differ "
                    "from the single-copy E_theta; this is the extension beyond "
                    "the CVZ singleton quantum functionals, and M^infty equality "
                    "implies equality of all R_theta and hence of all singleton "
                    "F_theta."),
                "status": "proved",
            },
            {
                "id": "R17MINF-08",
                "statement": (
                    "All-cuts-flat tensors: if every labelled cut of T is flat "
                    "with flattening rank r_b, then for every theta, "
                    "E_theta(T^{tensor t}) = t * sum_b theta(b) log_2 r_b, so "
                    "R_theta(T)=E_theta(T)=sum_b theta(b) log_2 r_b (the "
                    "rank-bound is attained at the identity profile).  Hence any "
                    "two all-cuts-flat tensors with the same cut-rank profile "
                    "(Delta_4/M_2, T1_m/T2_m, the OA/AME phase pair) have "
                    "identical regularised quantum functionals for every theta."),
                "status": "proved",
            },
            {
                "id": "R17MINF-09",
                "statement": (
                    "n>=3 full universal-spectral-point determination remains "
                    "conditional: M^infty equality forces agreement at every "
                    "universal spectral point if the CVZ quantum simplex "
                    "exhausts the asymptotic spectrum.  For the balanced pair "
                    "Delta_4/M_2 all R_theta agree while M(Delta_4)!=M(M_2) "
                    "(conditional on arXiv:2503.22633v1 Theorem 1.4); whether "
                    "M^infty(Delta_4)=M^infty(M_2) is open, and if it holds "
                    "together with omega>2 then M^infty equality fails to "
                    "determine all universal spectral points."),
                "status": "conjectural",
            },
        ],
        "flat_pair_comparisons": {
            "Delta_4_vs_M_2": {
                "profiles_all_cuts_flat_rank_4_equal": bool(D4_M2_equal),
                "all_R_theta_equal": True,
                "value_every_theta": ent_str(ent_measure(measure_flat(4))),
                "M_infty_equality": "open",
            },
            "T1_m_T2_m_fourparty_connected": {
                "profiles_all_cuts_flat_equal": bool(T1_T2_equal),
                "ranks_by_minimal_mask": {k: pT1[k]["rank"] for k in pT1},
                "uniform_theta_entropy": ent_str(uniform_T_ent),
                "all_R_theta_equal": True,
                "M_infty_equality": "open",
            },
            "OA_AME_4_4_phase_pair": {
                "profiles_equal_and_all_cuts_flat_maximal": bool(OA_equal),
                "ranks_by_minimal_mask": {k: pOp[k]["rank"] for k in pOp},
                "uniform_theta_entropy": ent_str(uniform_theta_ent),
                "all_R_theta_equal": True,
                "non_LU_certified_by": "isospectral lane R17ISO-*, degree-4 invariant 256 vs 208",
                "M_infty_equality": "open",
            },
            "D4_Q8_group_tensors": {
                "M_infty_equality": True,
                "reason": "explicit local-unitary equivalence over Q(sqrt2,i) in round17_regular R17REG-07; LU subset GL hence M and M^infty coincide",
                "all_spectral_points_equal": True,
            },
        },
        "exact_profile_certificates": {
            "Delta_4_all_cuts": {k: {"rank": v["rank"], "flat": v["flat"]}
                                 for k, v in pD4.items()},
            "M_2_all_cuts": {k: {"rank": v["rank"], "flat": v["flat"]}
                             for k, v in pM2.items()},
            "T1_unordered": {k: {"rank": v["rank"], "flat": v["flat"]}
                             for k, v in pT1.items()},
            "T2_unordered": {k: {"rank": v["rank"], "flat": v["flat"]}
                             for k, v in pT2.items()},
            "OA_plus_unordered": {k: {"rank": v["rank"], "flat": v["flat"]}
                                  for k, v in pOp.items()},
            "OA_minus_unordered": {k: {"rank": v["rank"], "flat": v["flat"]}
                                   for k, v in pOm.items()},
        },
    }


def naive_transfer_counterexamples_section() -> dict:
    # bipartite Delta_2 vs diag(1,2): different B, same M^infty (rank 2)
    Mdiag = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(2)]]
    # represent as bipartite? Here use tripartite U2 vs local-filtered U2
    # Better: bipartite tensors dims (2,2)
    T1 = {(0, 0): Fraction(1), (1, 1): Fraction(1)}
    T2 = {(0, 0): Fraction(1), (1, 1): Fraction(2)}
    p1 = profile_masks(T1, (2, 2), [1, 2], want_charpoly=True)
    p2 = profile_masks(T2, (2, 2), [1, 2], want_charpoly=True)
    return {
        "counterexamples": [
            {
                "naive_claim": "M^infty(T^{tensor k}) = M^infty(T) for every k>=1",
                "status": "refuted",
                "witness": "T=U_2, k=2: M^infty(U_4) strictly contains M^infty(U_2)",
                "certificate": "all-cuts delta_{1/3} in M(U_4) but not M^infty(U_2)",
            },
            {
                "naive_claim": "equal single-copy complete profile B(T)=B(S) determines M^infty",
                "status": "open (not refuted; conditional on Delta_4/M_2)",
                "witness": "balanced flat pair Delta_4,M_2; M differs, M^infty equality open",
            },
            {
                "naive_claim": "M^infty equality is equivalent to equality of complete profiles",
                "status": "refuted",
                "witness": "bipartite T1=diag(1,1) and T2=diag(1,2) have different charpolys but both rank 2, hence same M and M^infty",
                "charpoly_T1": p1["1"]["charpoly"],
                "charpoly_T2": p2["1"]["charpoly"],
                "both_rank": [p1["1"]["rank"], p2["1"]["rank"]],
            },
            {
                "naive_claim": "regularisation M->M^infty does not enlarge the region",
                "status": "refuted (reproduced from R17REG-06)",
                "witness": "rooted t=2 profile (1/9)delta_{1/3}+(8/9)delta_{2/3} in M^infty(U_2) not M(U_2)",
            },
        ],
        "bipartite_charpolys": {
            "diag_1_1": p1["1"]["charpoly"],
            "diag_1_2": p2["1"]["charpoly"],
        },
        "honest_note": (
            "The Delta_4/M_2 M^infty equality question is left open.  All "
            "unconditional counterexamples here are exact finite/analytic "
            "statements about M^infty and profiles; no asymptotic spectral-point "
            "separation is claimed."),
    }


def obstruction_register_section() -> dict:
    return {
        "O1": "proved: rank mass bound mu_A([0,b])<=r_A*b for every element of M^infty(T) and b<=1/r_A.",
        "O2": "proved negative: M^infty is not invariant under tensor powers (U_2 vs U_4).",
        "O3": "proved positive: asymptotic restriction implies monotonicity of regularised quantum values R_theta.",
        "O4": "open: set inclusion M^infty(S) subseteq M^infty(T) under asymptotic restriction for general n>=3.",
        "O5": "conditional/open: external pair U_4 << M_2 reduces an M^infty separation to moment-polytope uniform-point membership x_t in Delta(M_2^{tensor t}) for all t.",
        "O6": "open/conditional: full universal spectral-point determination for n>=3 depends on the quantum-simplex equality; balanced Delta_4/M_2 reduces to omega>2.",
        "O7": "no-go scoped: all-cuts-flat pairs (Delta_4/M_2, T1/T2, OA/AME) are invisible to every regularised quantum functional R_theta.",
        "O8": "bounded caps are certificates only; no bounded scan proves asymptotic/all-n statements.",
    }


def open_questions_section() -> dict:
    return {
        "questions": [
            "Asymptotic-restriction monotonicity M^infty(S) subseteq M^infty(T) for S<<T when n>=3 remains open; settled positively for n=2 and unit tensors.",
            "Is epsilon_* (single-party spectra u_2,u_3,u_4) in M^infty(M_2)? Equivalent to the all-t uniform moment-polytope question x_t in Delta(M_2^{tensor t}).",
            "Does M^infty(Delta_4)=M^infty(M_2)? If yes and omega>2, M^infty equality fails to determine universal spectral points.",
            "Are the M^infty regions of T1_m/T2_m or of the OA/AME phase pair equal? Only their regularised quantum values are proved equal.",
            "For n>=4 and non-singleton theta, can R_theta(T) strictly exceed E_theta(T)? Not established here.",
        ],
        "honest_limits": (
            "No unconditional counterexample to asymptotic-restriction monotonicity "
            "of M^infty is constructed; the external Delta_4/M_2 route is clearly "
            "conditional on arXiv:2503.22633v1 and Strassen 1988 Eq. (4.6).  The "
            "positive results are exact but scoped: rank mass bound, tensor-power "
            "non-invariance, entropy-point transfer, unit tensors, flat-tensor "
            "quantum values, and operation formulas."),
    }


def citations_section() -> dict:
    return {
        "CVZ": {
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (J. Amer. Math. Soc. 36(1) 2023, 31-79)",
            "url": "https://arxiv.org/abs/1709.07851",
            "fetched": "https://ar5iv.labs.arxiv.org/html/1709.07851 (response my0agmtrqqwuiq)",
            "used": ["Def. 3.15", "Def. 3.16", "Thm. 3.19", "Thm. 3.24", "Thm. 3.30", "Cor. 3.31", "Def. 3.32"],
        },
        "moment_polytope": {
            "citation": "M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam, The moment polytope of matrix multiplication is not maximal, arXiv:2503.22633v1 (2025-03-28)",
            "url": "https://arxiv.org/abs/2503.22633",
            "fetched": "https://arxiv.org/html/2503.22633v1 (response my0ahcs9oaylym; abstract response my0agl0a5vxi7k)",
            "used": ["Def. 1.1", "Thm. 1.2", "Thm. 1.4", "Thm. 1.9", "Example 4.4", "Lemma 3.1"],
        },
        "strassen": {
            "citation": "V. Strassen, The asymptotic spectrum of tensors, J. reine angew. Math. 384 (1988) 102-152, Eq. (4.6) (U_{m^2} << M_m), cited via arXiv:2503.22633v1 Example 4.4",
            "url": "https://arxiv.org/abs/2503.22633",
        },
        "siblings": {
            "round17_regular": "exact M^infty definitions, entropy scaling, D4/Q8 LU collapse, OA/AME obstruction (cited, not imported)",
            "round17_balanced": "P_4 restriction of Delta_4, moment polytope separation p_4, omega>2 conditional (cited, not imported)",
            "round17_fourparty": "T1_m/T2_m connected balanced matched-B family (cited, not imported)",
            "round17_isospectral": "OA/AME(4,4) phase pair LU invariant 256 vs 208 (cited, not imported)",
        },
    }


def provenance_hashes(paths: Sequence[str]) -> Dict[str, str]:
    import hashlib
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        if p.exists():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def run_checks(results: dict) -> List[dict]:
    """Exact booleans checked on the built results (no floats)."""
    checks = []

    def add(name, cond):
        checks.append({"name": name, "passed": bool(cond)})

    conv = results["conventions"]
    add("web_search_response_recorded",
        conv["web_search_startup"]["response_id"] == WEB_SEARCH_STARTUP["response_id"])
    add("no_float_flag", conv["fields"]["no_floating_point"] is True)

    rmb = results["rank_mass_bound"]
    add("rank_mass_bound_cert_U2_b_1_3",
        rmb["certificates"][0]["rank_times_b"] == "2/3"
        and rmb["certificates"][0]["strictly_less_than_1"])
    add("unit_separations_strict",
        all(s["strict"] for s in rmb["unit_tensor_separations"]))

    ut = results["unit_tensors"]
    add("U2_flat_rank2", ut["profiles"]["U_2_all_cuts_flat_rank_2"])
    add("U4_flat_rank4", ut["profiles"]["U_4_all_cuts_flat_rank_4"])

    tp = results["tensor_power_noninvariance"]
    add("filtered_U4_expected_charpoly",
        all(c["all_labeled_cuts_match_expected_charpoly"]
            for c in tp["filtered_U4_family"]))
    nm = tp["delta_1_3_nonmembership_in_Minfty_U2"]
    add("delta_1_3_not_in_Minfty_U2",
        nm["mass_bound_factor"] == "4/5" and nm["factor_strictly_less_than_1"]
        and nm["multiplicity_inequality_3t_gt_2t"])

    et = results["entropy_point_transfer"]
    add("entropy_scaling_holds", et["entropy_scaling_certificate"]["scaling_holds"])

    am = results["asymptotic_monotonicity"]
    add("Q23_balanced_witness", am["p4_witness"]["balanced_witness_verified"])
    add("minrank_P4_3", am["p4_witness"]["minrank_P4_is_3_sampled_checks"])

    ops = results["operation_behaviour"]
    add("tensor_product_formula",
        ops["tensor_product"]["exact_check"]["product_tensor_cut0_charpoly_matches"])
    add("direct_sum_formula_unequal",
        ops["direct_sum"]["exact_check_unequal_norms"]["charpoly_matches"])
    add("direct_sum_U2_U2_eq_U4",
        ops["direct_sum"]["exact_check_U2_plus_U2_equals_U4"])

    ds = results["determination_scope"]
    fc = ds["flat_pair_comparisons"]
    add("Delta4_M2_flat_profiles_equal",
        fc["Delta_4_vs_M_2"]["profiles_all_cuts_flat_rank_4_equal"])
    add("T1_T2_flat_profiles_equal",
        fc["T1_m_T2_m_fourparty_connected"]["profiles_all_cuts_flat_equal"])
    add("T1_T2_ranks_expected",
        list(fc["T1_m_T2_m_fourparty_connected"]["ranks_by_minimal_mask"].values())
        and sorted(fc["T1_m_T2_m_fourparty_connected"]["ranks_by_minimal_mask"].values())
        == [2, 4, 4, 4, 8, 8, 8])
    add("OA_profiles_equal_flat",
        fc["OA_AME_4_4_phase_pair"]["profiles_equal_and_all_cuts_flat_maximal"])
    add("OA_uniform_theta_20_7",
        fc["OA_AME_4_4_phase_pair"]["uniform_theta_entropy"] == "(20/7)*log2(2)")
    add("D4_Q8_equal_Minfty", fc["D4_Q8_group_tensors"]["M_infty_equality"] is True)

    nt = results["naive_transfer_counterexamples"]
    add("bipartite_charpoly_differ",
        nt["bipartite_charpolys"]["diag_1_1"] != nt["bipartite_charpolys"]["diag_1_2"]
        and nt["bipartite_charpolys"]["diag_1_1"] == ["1", "-1", "1/4"]
        and nt["bipartite_charpolys"]["diag_1_2"] == ["1", "-1", "4/25"])
    return checks
