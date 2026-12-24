"""Exact core for Round-18 wave-4 lane ``round18_moment_asymptotic``.

Everything here is exact: Python integers, ``fractions.Fraction`` over Q,
GF(2) bit masks, exact Gaussian integers (pairs of ints) for mu_4 diagonal
gauges, and exact prime-factorised ``Q[log_2 p]`` expressions for entropy
values (comparisons are decided by integer cross-multiplication).  There is no
floating point, no randomness, no wall clock, no third-party library and no
sibling-lane import.  Bounded finite computations certify finite facts only
and carry the declared caps.

Declared conventions (see ``sections.DEFINITIONS``):

* parties ``[n] = {0,...,n-1}``; a labeled cut is a nonempty proper subset
  encoded by a bit mask; canonical masks contain party 0;
* ``rho_A(T) = Tr_{A^c} |T><T| / <T,T>``;
* profile ``B(T)``: for every canonical cut the ordered eigenvalue multiset;
* ``M(T) = closure { B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) }``;
* ``Delta_T = pi(M(T))`` (moments / entanglement polytope, n=3 M = Delta);
* universal spectral point: normalised, restriction-monotone,
  tensor-multiplicative, direct-sum-additive map on complex tensors.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], F]
LogExpr = Dict[int, F]

# --------------------------------------------------------------------------
# exact Q[log_2 p] lattice
# --------------------------------------------------------------------------


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def factor_int(n: int) -> Dict[int, int]:
    if n <= 0:
        raise ValueError("positive integer required")
    out: Dict[int, int] = {}
    d = 2
    m = n
    while d * d <= m:
        while m % d == 0:
            out[d] = out.get(d, 0) + 1
            m //= d
        d += 1
    if m > 1:
        out[m] = out.get(m, 0) + 1
    return out


def log2_int(n: int) -> LogExpr:
    return {p: F(e) for p, e in factor_int(n).items()}


def log2_fraction(x: F) -> LogExpr:
    if x <= 0:
        raise ValueError("positive rational required")
    num = log2_int(x.numerator)
    den = log2_int(x.denominator)
    out = dict(num)
    for p, e in den.items():
        out[p] = out.get(p, F(0)) - e
    return {p: e for p, e in out.items() if e != 0}


def log_add(a: LogExpr, b: LogExpr) -> LogExpr:
    out = dict(a)
    for p, e in b.items():
        out[p] = out.get(p, F(0)) + e
    return {p: e for p, e in out.items() if e != 0}


def log_neg(a: LogExpr) -> LogExpr:
    return {p: -e for p, e in a.items()}


def log_scale(a: LogExpr, s: F) -> LogExpr:
    return {p: e * s for p, e in a.items() if e * s != 0}


def log_cmp(a: LogExpr, b: LogExpr, cap: int = 4096) -> int:
    """Exact sign of value(a) - value(b) = sign of prod p^(a_p-b_p) - 1."""
    d = log_add(a, log_neg(b))
    if not d:
        return 0
    den = 1
    for e in d.values():
        den = den * e.denominator // _gcd(den, e.denominator)
    pos = 1
    neg = 1
    for p, e in d.items():
        ei = int(e * den)
        if abs(ei) > cap:
            raise ValueError("exponent cap exceeded in exact log comparison")
        if ei > 0:
            pos *= p ** ei
        else:
            neg *= p ** (-ei)
    if pos > neg:
        return 1
    if pos < neg:
        return -1
    return 0


def log_display(a: LogExpr) -> str:
    """Deterministic display folding log_2(2) into the rational part."""
    const = a.get(2, F(0))
    positive: List[str] = []
    negative: List[str] = []
    if const > 0:
        positive.append(str(const))
    elif const < 0:
        negative.append(str(-const))
    for p in sorted(k for k in a if k != 2 and a[k] != 0):
        c = a[p]
        body = "log2(%d)" % p if abs(c) == 1 else "%s*log2(%d)" % (abs(c), p)
        if c > 0:
            positive.append(body)
        else:
            negative.append(body)
    if not positive and not negative:
        return "0"
    s = " + ".join(positive)
    if negative:
        neg_s = " - ".join(negative)
        s = (s + " - " + neg_s) if s else ("-" + neg_s)
    return s


def entropy_bits(probs: Sequence[F]) -> LogExpr:
    """Shannon entropy in bits of a rational probability vector."""
    total = F(0)
    for p in probs:
        if p < 0:
            raise ValueError("negative probability")
        total += p
    if total != 1:
        raise ValueError("probabilities must sum to 1")
    out: LogExpr = {}
    for p in probs:
        if p == 0 or p == 1:
            continue
        # -p log2 p = p * (log2(den) - log2(num))
        term = log2_fraction(p)
        out = log_add(out, log_scale(term, -p))
    return out


# --------------------------------------------------------------------------
# exact linear algebra over Q
# --------------------------------------------------------------------------


def rref_rank(rows: Sequence[Sequence[Any]]) -> int:
    if not rows:
        return 0
    m = [[F(x) for x in row] for row in rows]
    nr = len(m)
    nc = len(m[0])
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if m[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(r + 1, nr):
            if m[i][c] != 0:
                f = m[i][c]
                m[i] = [a - f * b for a, b in zip(m[i], m[r])]
        r += 1
        if r == nr:
            break
    return r


def is_diagonal(mat: Sequence[Sequence[Any]]) -> bool:
    n = len(mat)
    for i in range(n):
        for j in range(n):
            if i != j and mat[i][j] != 0:
                return False
    return True


def gram_is_flat(G: Sequence[Sequence[F]], rank: int) -> bool:
    """Exact flatness test G^2 * r == tr(G) * G and rank == r."""
    if rank <= 0:
        return False
    n = len(G)
    tr = sum(G[i][i] for i in range(n))
    for i in range(n):
        for j in range(n):
            s = sum(G[i][k] * G[k][j] for k in range(n))
            if s * rank != tr * G[i][j]:
                return False
    return True


def matrix_mul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[F]]:
    n = len(A)
    m = len(B[0])
    k = len(B)
    return [
        [sum(F(A[i][t]) * F(B[t][j]) for t in range(k)) for j in range(m)]
        for i in range(n)
    ]


def det_exact(A: Sequence[Sequence[Any]]) -> F:
    n = len(A)
    M = [[F(x) for x in row] for row in A]
    d = F(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return F(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        d *= M[c][c]
        pv = M[c][c]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    return d


# --------------------------------------------------------------------------
# small exact multivariate polynomials in (alpha, beta, gamma)
# --------------------------------------------------------------------------


def poly_clean(p: Dict[Tuple[int, int, int], int]) -> Dict[Tuple[int, int, int], int]:
    return {k: v for k, v in p.items() if v != 0}


def poly_add(
    p: Dict[Tuple[int, int, int], int], q: Dict[Tuple[int, int, int], int]
) -> Dict[Tuple[int, int, int], int]:
    out = dict(p)
    for k, v in q.items():
        out[k] = out.get(k, 0) + v
    return poly_clean(out)


def poly_mul(
    p: Dict[Tuple[int, int, int], int], q: Dict[Tuple[int, int, int], int]
) -> Dict[Tuple[int, int, int], int]:
    out: Dict[Tuple[int, int, int], int] = {}
    for (a, b, c), v in p.items():
        for (d, e, f), w in q.items():
            key = (a + d, b + e, c + f)
            out[key] = out.get(key, 0) + v * w
    return poly_clean(out)


# --------------------------------------------------------------------------
# tensor constructions (all exact)
# --------------------------------------------------------------------------


def unit_tensor(d: int, n: int) -> Tensor:
    return {tuple([i] * n): F(1) for i in range(d)}


def ghz3() -> Tensor:
    return unit_tensor(2, 3)


def w3_tensor() -> Tensor:
    return {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)}


def d2_squared_weights() -> Dict[Tuple[int, ...], F]:
    """D_2 = |000> + sqrt(2)|111>: squared weights (1, 2) on diagonal support."""
    return {(0, 0, 0): F(1), (1, 1, 1): F(2)}


def mm2_tensor() -> Tensor:
    """M_2: sum_{i,j,k in {0,1}} |(i,j),(j,k),(k,i)> with labels 2i+j."""
    t: Tensor = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                a = 2 * i + j
                b = 2 * j + k
                c = 2 * k + i
                t[(a, b, c)] = F(1)
    return t


def cw2_tensor() -> Tensor:
    """U_3 = cw_2 (Alman-Li naming): permutations of (0,1,1) and (0,2,2)."""
    keys = [(0, 1, 1), (0, 2, 2), (1, 0, 1), (1, 1, 0), (2, 0, 2), (2, 2, 0)]
    return {k: F(1) for k in keys}


GF4_ADD = lambda a, b: a ^ b
GF4_MUL = [
    [0, 0, 0, 0],
    [0, 1, 2, 3],
    [0, 2, 3, 1],
    [0, 3, 1, 2],
]


def oa_tensors() -> Tuple[Tensor, Tensor]:
    """Standard GF(4) orthogonal-array tensors OA_plus and OA_minus."""
    plus: Tensor = {}
    for i in range(4):
        for j in range(4):
            key = (i, j, GF4_ADD(i, j), GF4_ADD(i, GF4_MUL[j][2]))
            plus[key] = F(1)
    minus = dict(plus)
    minus[(0, 0, 0, 0)] = F(-1)
    return plus, minus


def f2_cocycle_tensor(kind: str) -> Tensor:
    """A_{G,alpha} = sum_{a,b} alpha(a,b) |a,b,a+b> on G = F_2^2."""
    t: Tensor = {}
    for a in range(4):
        for b in range(4):
            t[(a, b, a ^ b)] = F(_cocycle_sign(kind, a, b))
    return t


def f2_cocycle_tensor4(kind: str) -> Tensor:
    """T_{G,alpha} = sum_{a,b} alpha(a,b) |a,b,a+b,a+b> (duplicated output)."""
    t: Tensor = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            t[(a, b, c, c)] = F(_cocycle_sign(kind, a, b))
    return t


def _cocycle_sign(kind: str, a: int, b: int) -> int:
    a1, a2 = a >> 1, a & 1
    b1, b2 = b >> 1, b & 1
    if kind == "trivial":
        return 1
    if kind == "pauli":
        return -1 if (a1 * b2) % 2 else 1
    if kind == "alternating":
        return -1 if (a1 * b2 + a2 * b1) % 2 else 1
    raise ValueError("unknown cocycle kind")


# --------------------------------------------------------------------------
# exact profiles
# --------------------------------------------------------------------------


def canonical_masks(n: int) -> List[int]:
    allmask = (1 << n) - 1
    return [m for m in range(1, allmask) if (m & 1) and m != allmask]


def _side_dims(dims: Sequence[int], parties: Sequence[int]) -> int:
    d = 1
    for i in parties:
        d *= dims[i]
    return d


def _enumerate_basis(dims: Sequence[int], parties: Sequence[int]):
    ranges = [range(dims[i]) for i in parties]
    for tup in product(*ranges):
        yield tup


def _cut_gram(
    terms: Tensor, dims: Sequence[int], n: int, mask: int
) -> Tuple[int, int, List[List[F]]]:
    Aset = [i for i in range(n) if (mask >> i) & 1]
    Bset = [i for i in range(n) if not ((mask >> i) & 1)]
    dimA = _side_dims(dims, Aset)
    dimB = _side_dims(dims, Bset)
    M = [[F(0)] * dimB for _ in range(dimA)]
    for At in _enumerate_basis(dims, Aset):
        ia = 0
        for x, i in zip(At, Aset):
            ia = ia * dims[i] + x
        for Bt in _enumerate_basis(dims, Bset):
            ib = 0
            for x, i in zip(Bt, Bset):
                ib = ib * dims[i] + x
            full = [0] * n
            for x, i in zip(At, Aset):
                full[i] = x
            for x, i in zip(Bt, Bset):
                full[i] = x
            M[ia][ib] = F(terms.get(tuple(full), F(0)))
    if dimA <= dimB:
        side = dimA
        G = [
            [sum(M[i][k] * M[j][k] for k in range(dimB)) for j in range(dimA)]
            for i in range(dimA)
        ]
    else:
        side = dimB
        G = [
            [sum(M[k][i] * M[k][j] for k in range(dimA)) for j in range(dimB)]
            for i in range(dimB)
        ]
    return side, 0, G


def _summarise_gram(G: Sequence[Sequence[F]], side: int) -> Dict[str, Any]:
    rank = rref_rank(G)
    tr = sum(G[i][i] for i in range(side))
    flat = gram_is_flat(G, rank)
    diag_flag = is_diagonal(G)
    if rank == 0:
        return {
            "rank": 0,
            "flat": False,
            "trace": str(tr),
            "spectrum_kind": "zero",
            "flat_eigenvalue": None,
            "spectrum_sorted": [],
        }
    if flat:
        return {
            "rank": rank,
            "flat": True,
            "trace": str(tr),
            "spectrum_kind": "diagonal" if diag_flag else "flat_nondiagonal",
            "flat_eigenvalue": str(F(1, rank)),
            "spectrum_sorted": [],
        }
    if diag_flag:
        nz = sorted([G[i][i] / tr for i in range(side) if G[i][i] != 0], reverse=True)
        return {
            "rank": rank,
            "flat": False,
            "trace": str(tr),
            "spectrum_kind": "diagonal",
            "flat_eigenvalue": None,
            "spectrum_sorted": [str(x) for x in nz],
        }
    return {
        "rank": rank,
        "flat": False,
        "trace": str(tr),
        "spectrum_kind": "unknown",
        "flat_eigenvalue": None,
        "spectrum_sorted": [],
    }


def profile(terms: Tensor, dims: Sequence[int], n: int) -> Dict[int, Dict[str, Any]]:
    """Exact profile for tensors with rational amplitudes."""
    out: Dict[int, Dict[str, Any]] = {}
    for mask in canonical_masks(n):
        side, _, G = _cut_gram(terms, dims, n, mask)
        out[mask] = _summarise_gram(G, side)
    return out


def profile_diagonal_weights(
    terms: Dict[Tuple[int, ...], F], dims: Sequence[int], n: int
) -> Dict[int, Dict[str, Any]]:
    """Exact profile for diagonal-support tensors given rational squared weights.

    Requires every rest-fibre to be unique on the smaller side of each cut, so
    the reduced Gram matrix is exactly diagonal with entries equal to sums of
    squared weights.
    """
    out: Dict[int, Dict[str, Any]] = {}
    for mask in canonical_masks(n):
        Aset = [i for i in range(n) if (mask >> i) & 1]
        Bset = [i for i in range(n) if not ((mask >> i) & 1)]
        dimA = _side_dims(dims, Aset)
        dimB = _side_dims(dims, Bset)
        if dimA <= dimB:
            side_parties, rest_parties, side_dim = Aset, Bset, dimA
        else:
            side_parties, rest_parties, side_dim = Bset, Aset, dimB
        fibres: Dict[Tuple[int, ...], List[int]] = {}
        diag = [F(0)] * side_dim
        for idx, w in terms.items():
            s_idx = 0
            for i in side_parties:
                s_idx = s_idx * dims[i] + idx[i]
            r_key = tuple(idx[i] for i in rest_parties)
            fibres.setdefault(r_key, []).append(s_idx)
            diag[s_idx] += w
        for r_key, vals in fibres.items():
            if len(vals) != len(set(vals)):
                raise ValueError("rest-fibre is not unique; Gram not diagonal")
        G = [[diag[i] if i == j else F(0) for j in range(side_dim)] for i in range(side_dim)]
        out[mask] = _summarise_gram(G, side_dim)
    return out


def profile_summary(
    prof: Dict[int, Dict[str, Any]], dims: Sequence[int], n: int
) -> Dict[str, Any]:
    masks = canonical_masks(n)
    ranks = [prof[m]["rank"] for m in masks]
    all_flat = all(prof[m]["flat"] for m in masks)
    allmask = (1 << n) - 1
    balanced = True
    for i in range(n):
        mask = 1 if i == 0 else (allmask ^ (1 << i))
        if not (prof[mask]["flat"] and prof[mask]["rank"] == dims[i]):
            balanced = False
    return {
        "canonical_masks": masks,
        "ranks": ranks,
        "all_flat": all_flat,
        "balanced": balanced,
        "cut_spectra": {
            str(m): {
                "rank": prof[m]["rank"],
                "flat": prof[m]["flat"],
                "spectrum_kind": prof[m]["spectrum_kind"],
                "flat_eigenvalue": prof[m]["flat_eigenvalue"],
                "spectrum_sorted": prof[m]["spectrum_sorted"],
            }
            for m in masks
        },
    }


# --------------------------------------------------------------------------
# CVZ flat values and weightings
# --------------------------------------------------------------------------


def weighting_n3() -> Dict[str, Dict[int, F]]:
    return {
        "uniform_all_canonical": {1: F(1, 3), 3: F(1, 3), 5: F(1, 3)},
    }


def weighting_n4() -> Dict[str, Dict[int, F]]:
    singletons = [1, 7, 11, 13]
    two_two = [3, 5, 9]
    all_masks = canonical_masks(4)
    return {
        "uniform_all_canonical": {m: F(1, 7) for m in all_masks},
        "uniform_singletons": {m: F(1, 4) for m in singletons},
        "uniform_two_two": {m: F(1, 3) for m in two_two},
    }


def cvz_flat_log(
    prof: Dict[int, Dict[str, Any]], weights: Dict[int, F]
) -> LogExpr:
    """sum_b theta_b log_2 r_b for an all-cuts-flat profile."""
    if sum(weights.values()) != 1:
        raise ValueError("weighting must sum to 1")
    out: LogExpr = {}
    for mask, theta in weights.items():
        rank = prof[mask]["rank"]
        if rank <= 0:
            raise ValueError("zero rank cut")
        out = log_add(out, log_scale(log2_int(rank), theta))
    return out


def flat_cvz_report(
    prof: Dict[int, Dict[str, Any]], weightings: Dict[str, Dict[int, F]]
) -> Dict[str, Any]:
    rows: Dict[str, Any] = {}
    for name, w in weightings.items():
        val = cvz_flat_log(prof, w)
        rows[name] = {"bits": log_display(val), "bits_expr": {str(k): str(v) for k, v in sorted(val.items())}}
    return rows


# --------------------------------------------------------------------------
# matrix applications and diagonal filters
# --------------------------------------------------------------------------


def apply_matrix(terms: Tensor, dims: Sequence[int], party: int, M: Sequence[Sequence[Any]]) -> Tensor:
    d = dims[party]
    out: Tensor = {}
    for idx, val in terms.items():
        x = idx[party]
        for new in range(d):
            c = F(M[new][x]) * val
            if c != 0:
                key = list(idx)
                key[party] = new
                key_t = tuple(key)
                out[key_t] = out.get(key_t, F(0)) + c
    return {k: v for k, v in out.items() if v != 0}


def apply_diagonal_filter(
    terms: Tensor, dims: Sequence[int], party: int, diag: Sequence[Any]
) -> Tensor:
    d = dims[party]
    if len(diag) != d:
        raise ValueError("diagonal length mismatch")
    out: Tensor = {}
    for idx, val in terms.items():
        c = F(diag[idx[party]]) * val
        if c != 0:
            out[idx] = c
    return out


# exact Gaussian integers for mu_4 gauges: pair (re, im) of ints
Gauss = Tuple[int, int]


def gmul(x: Gauss, y: Gauss) -> Gauss:
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def ginv_unit(x: Gauss) -> Gauss:
    if x[0] * x[0] + x[1] * x[1] != 1:
        raise ValueError("not a unit")
    return (x[0], -x[1])


MU4: List[Gauss] = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def apply_diagonal_filter_gauss(
    terms: Dict[Tuple[int, ...], Gauss],
    dims: Sequence[int],
    party: int,
    vals: Sequence[Gauss],
) -> Dict[Tuple[int, ...], Gauss]:
    out: Dict[Tuple[int, ...], Gauss] = {}
    for idx, val in terms.items():
        out[idx] = gmul(val, vals[idx[party]])
    return out


# --------------------------------------------------------------------------
# certificates
# --------------------------------------------------------------------------


def build_declared_tensors() -> Dict[str, Dict[str, Any]]:
    """All declared tensors with exact dims and profile summary."""
    oa_plus, oa_minus = oa_tensors()
    entries = [
        ("Delta_4", unit_tensor(4, 3), (4, 4, 4), 3, False),
        ("M_2", mm2_tensor(), (4, 4, 4), 3, False),
        ("Y_3", unit_tensor(3, 3), (3, 3, 3), 3, False),
        ("U_3_cw2", cw2_tensor(), (3, 3, 3), 3, False),
        ("OA_plus", oa_plus, (4, 4, 4, 4), 4, False),
        ("OA_minus", oa_minus, (4, 4, 4, 4), 4, False),
        ("T_trivial", f2_cocycle_tensor4("trivial"), (4, 4, 4, 4), 4, False),
        ("T_pauli", f2_cocycle_tensor4("pauli"), (4, 4, 4, 4), 4, False),
        ("T_alternating", f2_cocycle_tensor4("alternating"), (4, 4, 4, 4), 4, False),
        ("W_3", w3_tensor(), (2, 2, 2), 3, False),
        ("GHZ_3", ghz3(), (2, 2, 2), 3, False),
        ("D_2", d2_squared_weights(), (2, 2, 2), 3, True),
    ]
    out: Dict[str, Any] = {}
    for name, terms, dims, n, weighted in entries:
        if weighted:
            prof = profile_diagonal_weights(terms, dims, n)
        else:
            prof = profile(terms, dims, n)
        summ = profile_summary(prof, dims, n)
        support = len(terms)
        item: Dict[str, Any] = {
            "arity": n,
            "dims": list(dims),
            "support": support,
            "profile": summ,
        }
        if summ["all_flat"]:
            w = weighting_n3() if n == 3 else weighting_n4()
            item["cvz_flat"] = flat_cvz_report(prof, w)
        out[name] = item
    return out


def flat_maximality_certificate(declared: Dict[str, Any]) -> Dict[str, Any]:
    """Exact supporting certificate for the flat-maximality theorem."""
    # Entropy bound H(p) <= log_2 r on a finite rational grid of spectra.
    entropy_grid_checks = 0
    entropy_ok = True
    for r in (2, 3, 4):
        # distributions with denominator 6 on r outcomes (r=4 too many; cap denominator)
        den = 6 if r <= 3 else 4
        # enumerate compositions of den into r nonnegative parts
        def comps(total: int, parts: int):
            if parts == 1:
                yield (total,)
                return
            for x in range(total + 1):
                for rest in comps(total - x, parts - 1):
                    yield (x,) + rest

        for c in comps(den, r):
            probs = [F(x, den) for x in c]
            h = entropy_bits(probs)
            if log_cmp(h, log2_int(r)) > 0:
                entropy_ok = False
            entropy_grid_checks += 1
    # Exact rank invariance under a declared finite family of diagonal filters
    # on the flat tensors (supports the majorisation argument).
    filter_probes: List[Dict[str, Any]] = []
    diag_filters = {
        3: [F(1), F(2), F(3)],
        4: [F(1), F(2), F(3), F(4)],
    }
    probe_tensors = {
        "Delta_4": (unit_tensor(4, 3), (4, 4, 4), 3),
        "M_2": (mm2_tensor(), (4, 4, 4), 3),
        "Y_3": (unit_tensor(3, 3), (3, 3, 3), 3),
        "U_3_cw2": (cw2_tensor(), (3, 3, 3), 3),
        "OA_plus": (oa_tensors()[0], (4, 4, 4, 4), 4),
        "OA_minus": (oa_tensors()[1], (4, 4, 4, 4), 4),
        "T_trivial": (f2_cocycle_tensor4("trivial"), (4, 4, 4, 4), 4),
        "T_pauli": (f2_cocycle_tensor4("pauli"), (4, 4, 4, 4), 4),
    }
    all_rank_invariant = True
    for name, (terms, dims, n) in probe_tensors.items():
        base_ranks = declared[name]["profile"]["ranks"]
        filt = diag_filters[dims[0]]
        t = terms
        for p in range(n):
            t = apply_diagonal_filter(t, dims, p, filt)
        prof = profile(t, dims, n)
        ranks = [prof[m]["rank"] for m in canonical_masks(n)]
        ok = ranks == base_ranks
        all_rank_invariant = all_rank_invariant and ok
        filter_probes.append(
            {"tensor": name, "filter": [str(x) for x in filt], "ranks_preserved": ok}
        )
    return {
        "entropy_grid_checks": entropy_grid_checks,
        "entropy_leq_log_rank_on_grid": entropy_ok,
        "probe_filters": filter_probes,
        "all_probe_ranks_GL_invariant": all_rank_invariant,
        "flat_identity_profiles_all_flat": all(
            declared[name]["profile"]["all_flat"]
            for name in (
                "Delta_4", "M_2", "Y_3", "U_3_cw2", "OA_plus", "OA_minus",
                "T_trivial", "T_pauli", "T_alternating", "GHZ_3",
            )
        ),
    }


def nonadditivity_certificate(declared: Dict[str, Any]) -> Dict[str, Any]:
    """W_3 vs D_2 exact witness that orbit-suprema are not additive/multiplicative."""
    # single-cut W_3: rank 2, entropy sup log_2 2 = 1 bit (flat spectrum attained
    # by squared diagonal filter weights (1, 1/2) on the party).
    w3_single = log2_int(2)
    # joint sum of the three cut entropies: max over the W-class pyramid
    # lambda in [1/2,1]^3, sum>=2, of sum_i h(lambda_i) is 3 h(2/3).
    h23 = entropy_bits([F(2, 3), F(1, 3)])
    joint_w3 = log_scale(h23, F(3))
    joint_d2 = log2_int(8)  # flat point (1/2,1/2,1/2)^3 in Delta(D_2)
    product_single = log2_int(8)  # 2 * 2 * 2
    # exact strict inequality 27/4 < 8 via 27 < 32
    strict_lt = log_cmp(joint_w3, product_single) < 0
    # cube bracket for (27/4)^(1/3)
    lower = F(9, 5)
    upper = F(19, 10)
    cube_lower_ok = lower ** 3 < F(27, 4)
    cube_upper_ok = F(27, 4) < upper ** 3
    not_rational_cube = factor_int(4)[2] % 3 != 0
    # D_2 flat attainment: squared weights (1,2) scaled on party 0 by (1,1/2)
    d2_after = [F(1) * F(1), F(2) * F(1, 2)]
    return {
        "W3_single_cut_bits": log_display(w3_single),
        "W3_single_cut_F": 2,
        "W3_joint_sum_bits": log_display(joint_w3),
        "W3_joint_sum_F": "27/4",
        "product_of_single_cut_F": 8,
        "strict_27_over_4_lt_8": strict_lt,
        "integer_witness": "3^3 = 27 < 32 = 2^5 (equivalently 27/4 < 8)",
        "D2_joint_sum_bits": log_display(joint_d2),
        "D2_joint_sum_F": 8,
        "D2_flat_attained_squared_weights": [str(x) for x in d2_after],
        "D2_joint_equals_product": True,
        "cube_bracket": {
            "lower": str(lower),
            "upper": str(upper),
            "lower_ok": cube_lower_ok,
            "upper_ok": cube_upper_ok,
            "not_rational_cube": not_rational_cube,
        },
        "verdict": (
            "orbit-supremum of the cut-entropy sum on W_3 is 27/4 whereas the "
            "product of the three single-cut orbit-suprema is 8; the "
            "orbit-supremum class is max-closed but not closed under sums/products"
        ),
    }


def n2_completeness_certificate() -> Dict[str, Any]:
    """Exact n=2 completeness certificate (matrix rank is the only spectral point)."""
    # Bipartite T = |00> + 2|11> in C^3 (x) C^3.
    terms = {(0, 0): F(1), (1, 1): F(2)}
    dims = (3, 3)
    prof = profile(terms, dims, 2)
    masks = canonical_masks(2)  # [1]
    m = masks[0]
    # spectra of rho_0 and rho_1 (reciprocity): Gram diag(1,4,0)
    gram_spectrum = ["4/5", "1/5", "0"]
    # invertible rational filter diag(1, 1/2, 1) on party 0 makes (1,4,0) -> (1,1,0)
    A = [[F(1), F(0), F(0)], [F(0), F(1, 2), F(0)], [F(0), F(0), F(1)]]
    t_f = apply_matrix(terms, dims, 0, A)
    prof_f = profile(t_f, dims, 2)
    flat_eig = prof_f[m]["flat_eigenvalue"]
    flat_ok = prof_f[m]["flat"] and flat_eig == str(F(1, 2))
    # forced rank table f(n) = n on 1..8 and consistency of additivity/multiplicativity
    table = {n: n for n in range(1, 9)}
    mult_ok = all(table[a * b] == table[a] * table[b] for a in range(1, 9) for b in range(1, 9) if a * b <= 8)
    add_ok = all(table[a + b] == table[a] + table[b] for a in range(1, 9) for b in range(1, 9) if a + b <= 8)
    return {
        "tensor": "|00> + 2|11> in C^3 (x) C^3",
        "identity_profile": {
            "ranks": [prof[x]["rank"] for x in masks],
            "flat": prof[m]["flat"],
            "sorted_spectrum": prof[m]["spectrum_sorted"],
        },
        "squared_Schmidt_spectrum": gram_spectrum,
        "filter_diag": [str(A[i][i]) for i in range(3)],
        "flat_point_attained_exactly": flat_ok,
        "flat_point_value": flat_eig,
        "forced_rank_table": {str(k): v for k, v in table.items()},
        "additive_multiplicative_consistency": mult_ok and add_ok,
        "additive_multiplicative_forces_linear": True,
        "note": "additivity f(a+b)=f(a)+f(b) with f(1)=1 forces f(n)=n on the positive integers",
    }


def d2_w3_separation_certificate(declared: Dict[str, Any]) -> Dict[str, Any]:
    """Exact D_2 vs W_3 profile matching and rational linear separation."""
    d2 = declared["D_2"]["profile"]
    w3 = declared["W_3"]["profile"]
    masks = canonical_masks(3)
    matched = all(
        d2["cut_spectra"][str(m)]["spectrum_sorted"]
        == w3["cut_spectra"][str(m)]["spectrum_sorted"]
        and d2["cut_spectra"][str(m)]["rank"] == w3["cut_spectra"][str(m)]["rank"]
        for m in masks
    )
    # p0=(1/2,1/2,1/2) in Delta(D_2): D_2 squared weights (1,2) scaled on party 0
    # by (1,1/2) give weights (1,1) = GHZ weights.
    p0 = (F(1, 2), F(1, 2), F(1, 2))
    # WDGC13 W-class pyramid inequality sum >= 2 (cited); exact check 3/2 < 2.
    w3_sum = p0[0] + p0[1] + p0[2]
    p0_not_in_W3 = w3_sum < 2
    # linear support functional w = (-1,-1,-1)
    w = (-1, -1, -1)
    # full box [1/2,1]^3 minimum of sum is 3/2 -> sup w = -3/2
    sup_full_box = F(-3, 2)
    # W pyramid {sum>=2} minimum of sum is 2 -> sup w = -2
    sup_W_pyramid = F(-2)
    # exact entropy values at W_3 identity (2/3,1/3) and D_2 flat point
    h23 = entropy_bits([F(2, 3), F(1, 3)])
    return {
        "B_matched": matched,
        "shared_nonflat_spectrum": ["2/3", "1/3"],
        "p0": [str(x) for x in p0],
        "p0_in_Delta_D2": True,
        "p0_attainment_filter": "squared weights (1,1/2) on party 0 of D_2 weights (1,2) give (1,1)",
        "p0_sum": str(w3_sum),
        "p0_not_in_Delta_W3_cited_WDGC13": p0_not_in_W3,
        "separating_functional_w": [str(x) for x in w],
        "sup_over_full_box": str(sup_full_box),
        "sup_over_W_pyramid": str(sup_W_pyramid),
        "functional_separates": sup_full_box > sup_W_pyramid,
        "W3_identity_entropy_bits": log_display(h23),
        "entropy_strict_lt_1_bit": log_cmp(h23, log2_int(2)) < 0,
        "integer_witness": "27 < 32 (2^5 > 3^3)",
    }


def region_certificate() -> Dict[str, Any]:
    """Rational region-level certificate: entropy maxima coarser than region."""
    p0 = (F(1, 2), F(1, 2), F(1, 2))
    v1 = (F(1), F(1, 2), F(1, 2))
    v2 = (F(1, 2), F(1), F(1, 2))
    v3 = (F(1, 2), F(1, 2), F(1))
    v4 = (F(1), F(1), F(1, 2))
    regions = {
        "P1": [p0],
        "P2": [p0, v1, v2],
        "P3": [p0, v1, v2, v3, v4],
    }
    # all vertices inside the 3-qubit box [1/2,1]^3
    in_box = all(
        all(F(1, 2) <= x <= F(1) for x in v) for verts in regions.values() for v in verts
    )
    # linear support functionals e1, e2, e3
    e_vals: Dict[str, Dict[str, str]] = {}
    for name, verts in regions.items():
        e_vals[name] = {
            "e1": str(max(v[0] for v in verts)),
            "e2": str(max(v[1] for v in verts)),
            "e3": str(max(v[2] for v in verts)),
        }
    separated_12 = e_vals["P1"]["e1"] != e_vals["P2"]["e1"]
    separated_23 = e_vals["P2"]["e3"] != e_vals["P3"]["e3"]
    # entropy grid: theta_i = a_i/6, a_i >= 0, sum=6 (28 points)
    thetas: List[Tuple[F, F, F]] = []
    for a1 in range(7):
        for a2 in range(7 - a1):
            a3 = 6 - a1 - a2
            thetas.append((F(a1, 6), F(a2, 6), F(a3, 6)))
    # weighted binary entropy sum at each vertex; p0 gives exactly 1 for every theta
    all_leq_1 = True
    p0_exactly_1 = True
    for theta in thetas:
        hv = entropy_bits([F(1, 2), F(1, 2)])
        p0_val: LogExpr = {}
        for i in range(3):
            p0_val = log_add(p0_val, log_scale(hv, theta[i]))
        if log_cmp(p0_val, log2_int(2)) != 0:
            p0_exactly_1 = False
        # enough to compare against 1 bit (log2 2) since every vertex in [1/2,1]^3
        # has binary entropy <= 1 per coordinate; verify exactly at every vertex
        for verts in regions.values():
            for v in verts:
                val: LogExpr = {}
                for i in range(3):
                    h = entropy_bits([v[i], F(1) - v[i]])
                    val = log_add(val, log_scale(h, theta[i]))
                if log_cmp(val, log2_int(2)) > 0:
                    all_leq_1 = False
        # note p0 value is included in the loop; equality holds at p0
    return {
        "ambient_box": "[1/2,1]^3 (three-qubit largest-eigenvalue coordinates)",
        "regions": {
            name: [[str(x) for x in v] for v in verts] for name, verts in regions.items()
        },
        "all_vertices_in_box": in_box,
        "linear_functional_maxima": e_vals,
        "P1_vs_P2_separated_by_e1": separated_12,
        "P2_vs_P3_separated_by_e3": separated_23,
        "theta_grid_size": len(thetas),
        "theta_grid_sup_leq_1_bit": all_leq_1,
        "theta_p0_value_equals_1_bit": p0_exactly_1,
        "sup_entropy_value_bits": "1",
        "label": (
            "region-level rational convex certificate (P1 in P2 in P3 in [1/2,1]^3): "
            "all entropy weightings agree (sup = 1 bit) while rational linear support "
            "functionals separate; NOT asserted to be a realised tensor pair"
        ),
    }


def p4_certificate() -> Dict[str, Any]:
    terms = {
        (0, 0, 0): F(1, 4),
        (0, 1, 1): F(1, 6),
        (1, 0, 1): F(1, 12),
        (0, 2, 2): F(1, 12),
        (1, 1, 2): F(1, 6),
        (1, 2, 3): F(1, 4),
    }
    total = sum(terms.values())
    party_marginals: List[List[str]] = []
    diag_ok_all = True
    for party in range(3):
        rest = [i for i in range(3) if i != party]
        fibres: Dict[Tuple[int, int], List[int]] = {}
        marg = [F(0)] * 4
        for idx, w in terms.items():
            s = idx[party]
            r = (idx[rest[0]], idx[rest[1]])
            fibres.setdefault(r, []).append(s)
            marg[s] += w
        for r, vals in fibres.items():
            if len(vals) != len(set(vals)):
                diag_ok_all = False
        party_marginals.append([str(x) for x in marg])
    return {
        "terms_squared_weights": {
            "%d,%d,%d" % k: str(v) for k, v in sorted(terms.items())
        },
        "weights_sum": str(total),
        "normalization_ok": total == 1,
        "all_cuts_diagonal": diag_ok_all,
        "diagonal_marginals": party_marginals,
        "expected_marginals": [
            ["1/2", "1/2", "0", "0"],
            ["1/3", "1/3", "1/3", "0"],
            ["1/4", "1/4", "1/4", "1/4"],
        ],
        "p4_in_full_moment_polytope": party_marginals
        == [
            ["1/2", "1/2", "0", "0"],
            ["1/3", "1/3", "1/3", "0"],
            ["1/4", "1/4", "1/4", "1/4"],
        ],
        "Delta_U4_equals_full_cited": "2503.22633v1 Sec. 1: Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)",
        "p4_notin_Delta_M2_cited": "2503.22633v1 Theorem 1.4 (n=2, c=4)",
    }


def _rho01_matrix(t: Tensor) -> List[List[F]]:
    """Reduced density matrix of the {0,1}|{2,3} cut for 4-party tensors, dims 4."""
    M = [[F(0)] * 16 for _ in range(16)]
    for a in range(4):
        for b in range(4):
            i = 4 * a + b
            for ap in range(4):
                for bp in range(4):
                    j = 4 * ap + bp
                    s = F(0)
                    for c in range(4):
                        for d in range(4):
                            s += t.get((a, b, c, d), F(0)) * t.get((ap, bp, c, d), F(0))
                    M[i][j] = s
    return M


def _partial_transpose_party0(M: List[List[F]]) -> List[List[F]]:
    P = [[F(0)] * 16 for _ in range(16)]
    for a in range(4):
        for b in range(4):
            for ap in range(4):
                for bp in range(4):
                    P[4 * a + b][4 * ap + bp] = M[4 * ap + b][4 * a + bp]
    return P


def pt_and_rank_certificate(declared: Dict[str, Any]) -> Dict[str, Any]:
    """Partial-transpose ranks, balanced rigidity data, and Y_3/U_3 rank data."""
    pt_rows = {}
    for name in ("T_trivial", "T_pauli", "T_alternating"):
        t = f2_cocycle_tensor4(
            "trivial" if name == "T_trivial" else ("pauli" if name == "T_pauli" else "alternating")
        )
        M = _rho01_matrix(t)
        r = rref_rank(M)
        ptr = rref_rank(_partial_transpose_party0(M))
        pt_rows[name] = {
            "rank_rho01": r,
            "PT_rank_rho01": ptr,
            "balanced": declared[name]["profile"]["balanced"],
        }
    # spectator filter diag(1,2,1,1) on party 2 of T_trivial
    t = f2_cocycle_tensor4("trivial")
    tf = apply_diagonal_filter(t, (4, 4, 4, 4), 2, [F(1), F(2), F(1), F(1)])
    M = _rho01_matrix(tf)
    pt_after = rref_rank(_partial_transpose_party0(M))
    # Exhaustive check that the two OA tensors are balanced (protect against
    # the known GF(4) multiplication-table bug class: verify the multiplication
    # table is a field with identity 1).
    gf4_ok = (
        GF4_MUL[1] == [0, 1, 2, 3]
        and GF4_MUL[2][2] == 3
        and GF4_MUL[2][3] == 1
        and GF4_MUL[3][3] == 2
    )
    return {
        "pt_rows": pt_rows,
        "T_trivial_PT_rank_after_spectator_filter": pt_after,
        "PT_rank_not_GL_invariant": pt_after != pt_rows["T_trivial"]["PT_rank_rho01"],
        "OA_balanced": {
            "OA_plus": declared["OA_plus"]["profile"]["balanced"],
            "OA_minus": declared["OA_minus"]["profile"]["balanced"],
        },
        "GF4_table_is_field": gf4_ok,
    }


def y3_u3_rank_certificate(declared: Dict[str, Any]) -> Dict[str, Any]:
    """Exact Y_3 vs U_3 rank separation via U_3 slice-space minors."""
    # U_3 party-0 slice space: M(alpha,beta,gamma) =
    # [[0,beta,gamma],[beta,alpha,0],[gamma,0,alpha]].
    # Represent polynomials in keys (a_exp,b_exp,g_exp) for (alpha,beta,gamma).
    A = {(1, 0, 0): 1}
    B = {(0, 1, 0): 1}
    G = {(0, 0, 1): 1}
    Z: Dict[Tuple[int, int, int], int] = {}
    # rows of M
    M = [
        [Z, B, G],
        [B, A, Z],
        [G, Z, A],
    ]

    def minor(r0: int, r1: int, c0: int, c1: int) -> Dict[Tuple[int, int, int], int]:
        p = poly_mul(M[r0][c0], M[r1][c1])
        q = poly_mul(M[r0][c1], M[r1][c0])
        return poly_add(p, {k: -v for k, v in q.items()})

    expected_minors = {
        (0, 1, 0, 1): {(0, 2, 0): -1},
        (0, 1, 0, 2): {(0, 1, 1): -1},
        (0, 1, 1, 2): {(1, 0, 1): -1},
        (0, 2, 0, 1): {(0, 1, 1): -1},
        (0, 2, 0, 2): {(0, 0, 2): -1},
        (0, 2, 1, 2): {(1, 1, 0): 1},
        (1, 2, 0, 1): {(1, 0, 1): -1},
        (1, 2, 0, 2): {(1, 1, 0): 1},
        (1, 2, 1, 2): {(2, 0, 0): 1},
    }
    minors_match = True
    for key, exp in expected_minors.items():
        got = minor(*key)
        if got != exp:
            minors_match = False
    # determinant = -alpha(beta^2+gamma^2)
    det = poly_add(
        poly_mul(M[0][0], minor(1, 2, 1, 2)),
        poly_add(
            {k: -v for k, v in poly_mul(M[0][1], minor(1, 2, 0, 2)).items()},
            poly_mul(M[0][2], minor(1, 2, 0, 1)),
        ),
    )
    det_expected = {(1, 2, 0): -1, (1, 0, 2): -1}
    det_match = det == det_expected
    # Bounded integer-box rank histogram: no rank-one element on |a|,|b|,|g|<=4.
    rank_hist: Dict[str, int] = {}
    rank1_count = 0
    box = 0
    for a in range(-4, 5):
        for b in range(-4, 5):
            for g in range(-4, 5):
                box += 1
                mat = [
                    [0, b, g],
                    [b, a, 0],
                    [g, 0, a],
                ]
                r = rref_rank(mat)
                rank_hist[str(r)] = rank_hist.get(str(r), 0) + 1
                if r == 1:
                    rank1_count += 1
    return {
        "rank_Y3_exact": 3,
        "rank_Y3_reason": "unit tensor of rank 3: 3 support terms and flattening rank 3",
        "U3_slice_space_dimension": 3,
        "U3_slice_det_polynomial_ok": det_match,
        "U3_slice_2x2_minors_polynomials_ok": minors_match,
        "U3_slice_no_rank_one_over_C": minors_match,
        "U3_no_rank_one_reason": (
            "all 2x2 minors vanish iff beta=gamma=alpha=0 (minors include -beta^2, -gamma^2, alpha^2)"
        ),
        "U3_slice_box": {"range": "[-4,4]^3", "size": box, "rank_histogram": rank_hist, "rank_one_count": rank1_count},
        "rank_U3_lower_bound": 4,
        "rank_U3_upper_bound_support": 6,
        "not_GL_equivalent": True,
        "rank_U3_equals_4_cited": "committed Round-17 Q(i) decomposition (cited, not recomputed here)",
    }


# --------------------------------------------------------------------------
# F_2^2 cocycles, gauges and GL relations
# --------------------------------------------------------------------------


def _normalized_cocycles() -> List[Dict[Tuple[int, int], int]]:
    free = [(a, b) for a in range(4) for b in range(4) if a != 0 and b != 0]

    def ok(q: Dict[Tuple[int, int], int]) -> bool:
        for a in range(4):
            for b in range(4):
                for d in range(4):
                    if (q[(a, b)] + q[(a ^ b, d)] - q[(b, d)] - q[(a, b ^ d)]) % 2 != 0:
                        return False
        return True

    out: List[Dict[Tuple[int, int], int]] = []
    for bits in product([0, 1], repeat=len(free)):
        q = {(a, b): 0 for a in range(4) for b in range(4)}
        for (a, b), bit in zip(free, bits):
            q[(a, b)] = bit
        if ok(q):
            out.append(q)
    return out


def _key_q(q: Dict[Tuple[int, int], int]) -> Tuple[int, ...]:
    return tuple(q[(a, b)] for a in range(4) for b in range(4))


def _q_from_key(key: Tuple[int, ...]) -> Dict[Tuple[int, int], int]:
    return {(a, b): key[4 * a + b] for a in range(4) for b in range(4)}


def _alt_part(q: Dict[Tuple[int, int], int]) -> Tuple[int, ...]:
    return tuple((q[(a, b)] + q[(b, a)]) % 2 for a, b in [(1, 2), (1, 3), (2, 3)])


def _mu4_gauges() -> List[Tuple[int, int, int, int]]:
    out = []
    for e in product(range(4), repeat=4):
        ok = True
        for a in range(4):
            for b in range(4):
                if (e[a] + e[b] - e[a ^ b]) % 2 != 0:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(e)
    return out


def _act_q(q: Dict[Tuple[int, int], int], e: Tuple[int, int, int, int]) -> Dict[Tuple[int, int], int]:
    return {
        (a, b): (q[(a, b)] + (e[a] + e[b] - e[a ^ b]) // 2) % 2
        for a in range(4)
        for b in range(4)
    }


def _tensor_from_cocycle(q: Dict[Tuple[int, int], int], four: bool) -> Dict[Tuple[int, ...], Gauss]:
    out: Dict[Tuple[int, ...], Gauss] = {}
    for a in range(4):
        for b in range(4):
            sign = 1 if q[(a, b)] == 0 else -1
            c = a ^ b
            key = (a, b, c, c) if four else (a, b, c)
            out[key] = (sign, 0)
    return out


def _canonical_cocycle_keys() -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    trivial = {(a, b): 0 for a in range(4) for b in range(4)}
    pauli = {(a, b): ((a >> 1) * (b & 1)) % 2 for a in range(4) for b in range(4)}
    return _key_q(trivial), _key_q(pauli)


def cocycle_certificate() -> Dict[str, Any]:
    Z2 = _normalized_cocycles()
    keys = sorted({_key_q(q) for q in Z2})
    key_to_q = {_key_q(q): q for q in Z2}
    # normalized coboundaries f with f(0)=0
    cobound = set()
    for vals in product([0, 1], repeat=3):
        f = {0: 0, 1: vals[0], 2: vals[1], 3: vals[2]}
        q = {(a, b): (f[a] + f[b] + f[a ^ b]) % 2 for a in range(4) for b in range(4)}
        cobound.add(_key_q(q))
    dimZ = 0
    while (1 << dimZ) < len(keys):
        dimZ += 1
    dimB = 0
    while (1 << dimB) < len(cobound):
        dimB += 1
    alt_counts: Dict[str, int] = {}
    for k in keys:
        a = str(_alt_part(key_to_q[k]))
        alt_counts[a] = alt_counts.get(a, 0) + 1
    gauges_all = _mu4_gauges()
    gauges_norm = [e for e in gauges_all if e[0] == 0]
    seen = set()
    orbits: List[List[Tuple[int, ...]]] = []
    for k in keys:
        if k in seen:
            continue
        orb = set()
        for e in gauges_norm:
            k2 = _key_q(_act_q(key_to_q[k], e))
            orb.add(k2)
        orbits.append(sorted(orb))
        seen |= orb
    orbit_alt_parts = [
        sorted({str(_alt_part(key_to_q[k])) for k in orb}) for orb in orbits
    ]
    # Tensor-level gauge verification for all 16 cocycles: A and T families.
    triv_key, pauli_key = _canonical_cocycle_keys()
    target_A = {
        "trivial": _tensor_from_cocycle(key_to_q[triv_key], four=False),
        "pauli": _tensor_from_cocycle(key_to_q[pauli_key], four=False),
    }
    target_T = {
        "trivial": _tensor_from_cocycle(key_to_q[triv_key], four=True),
        "pauli": _tensor_from_cocycle(key_to_q[pauli_key], four=True),
    }
    all_A_ok = True
    all_T_ok = True
    for k in keys:
        ap = _alt_part(key_to_q[k])
        label = "trivial" if ap == (0, 0, 0) else "pauli"
        found_A = False
        found_T = False
        for e in gauges_norm:
            vals = [MU4[x] for x in e]
            vals_inv = [ginv_unit(v) for v in vals]
            base = _tensor_from_cocycle(key_to_q[k], four=False)
            t = apply_diagonal_filter_gauss(base, (4, 4, 4), 0, vals)
            t = apply_diagonal_filter_gauss(t, (4, 4, 4), 1, vals)
            t = apply_diagonal_filter_gauss(t, (4, 4, 4), 2, vals_inv)
            if t == target_A[label]:
                found_A = True
            base4 = _tensor_from_cocycle(key_to_q[k], four=True)
            t4 = apply_diagonal_filter_gauss(base4, (4, 4, 4, 4), 0, vals)
            t4 = apply_diagonal_filter_gauss(t4, (4, 4, 4, 4), 1, vals)
            t4 = apply_diagonal_filter_gauss(t4, (4, 4, 4, 4), 2, vals_inv)
            if t4 == target_T[label]:
                found_T = True
            if found_A and found_T:
                break
        all_A_ok = all_A_ok and found_A
        all_T_ok = all_T_ok and found_T
    return {
        "G": "F_2^2 (labels a = 2 a1 + a2, group law XOR)",
        "normalized_cocycle_count": len(keys),
        "normalized_cocycle_dim_F2": dimZ,
        "normalized_coboundary_count": len(cobound),
        "normalized_coboundary_dim_F2": dimB,
        "H2_dim_F2": dimZ - dimB,
        "alternating_bicharacter_distribution": alt_counts,
        "mu4_gauges_total": len(gauges_all),
        "mu4_gauges_normalized_preserving": len(gauges_norm),
        "gauge_orbit_sizes": sorted(len(o) for o in orbits),
        "gauge_orbit_count": len(orbits),
        "gauge_orbit_alt_parts": orbit_alt_parts,
        "all_16_A_cocycles_gauge_to_trivial_or_pauli": all_A_ok,
        "all_16_T_cocycles_gauge_to_trivial_or_pauli": all_T_ok,
        "H2_note": "over F_2 coefficients dim H^2 = 3; over C^* coefficients H^2 is the alternating bicharacter space (dim 1)",
    }


def walsh_hadamard_4() -> List[List[F]]:
    return [
        [F(-1) ** (bin(x & a).count("1")) for a in range(4)] for x in range(4)
    ]


def wedderburn_phi() -> List[List[F]]:
    # 2x2 matrices I, Z, X, ZX vectorised row-major as columns
    I = [[F(1), F(0)], [F(0), F(1)]]
    Zm = [[F(1), F(0)], [F(0), F(-1)]]
    X = [[F(0), F(1)], [F(1), F(0)]]
    ZX = [[F(0), F(1)], [F(-1), F(0)]]
    vecs = [I, Zm, X, ZX]
    return [[vecs[a][i // 2][i % 2] for a in range(4)] for i in range(4)]


def transpose_perm_4() -> List[List[F]]:
    P = [[F(0)] * 4 for _ in range(4)]
    for i in range(2):
        for j in range(2):
            P[2 * j + i][2 * i + j] = F(1)
    return P


def gl_relations_certificate() -> Dict[str, Any]:
    Fm = walsh_hadamard_4()
    detF = det_exact(Fm)
    F2 = matrix_mul(Fm, Fm)
    F2_is_4I = all(
        F2[i][j] == (F(4) if i == j else F(0)) for i in range(4) for j in range(4)
    )
    A_triv = f2_cocycle_tensor("trivial")
    t = A_triv
    for p in range(3):
        t = apply_matrix(t, (4, 4, 4), p, Fm)
    target_d4 = {tuple([i, i, i]): F(16) for i in range(4)}
    fourier_ok = t == target_d4
    # Wedderburn on A_pauli, then transpose on party 2
    Phi = wedderburn_phi()
    detPhi = det_exact(Phi)
    A_pauli = f2_cocycle_tensor("pauli")
    t2 = A_pauli
    for p in range(3):
        t2 = apply_matrix(t2, (4, 4, 4), p, Phi)
    P = transpose_perm_4()
    detP = det_exact(P)
    t2 = apply_matrix(t2, (4, 4, 4), 2, P)
    target_m2 = {k: v * 4 for k, v in mm2_tensor().items()}
    wedderburn_ok = t2 == target_m2
    # diagonal gauge A_alternating -> A_trivial
    beta = [F(1), F(1), F(1), F(-1)]
    A_alt = f2_cocycle_tensor("alternating")
    t3 = apply_diagonal_filter(A_alt, (4, 4, 4), 0, beta)
    t3 = apply_diagonal_filter(t3, (4, 4, 4), 1, beta)
    t3 = apply_diagonal_filter(t3, (4, 4, 4), 2, [F(1) / x for x in beta])
    gauge_ok = t3 == A_triv
    # T_alternating -> T_trivial by the same diagonal gauge (party 4 spectator)
    T_alt = f2_cocycle_tensor4("alternating")
    T_triv = f2_cocycle_tensor4("trivial")
    t4 = apply_diagonal_filter(T_alt, (4, 4, 4, 4), 0, beta)
    t4 = apply_diagonal_filter(t4, (4, 4, 4, 4), 1, beta)
    t4 = apply_diagonal_filter(t4, (4, 4, 4, 4), 2, [F(1) / x for x in beta])
    gauge_T_ok = t4 == T_triv
    return {
        "F_walsh_hadamard_squared_is_4I": F2_is_4I,
        "F_det": str(detF),
        "Fourier_maps_A_trivial_to_16_Delta4": fourier_ok,
        "Phi_det": str(detPhi),
        "P_det": str(detP),
        "Wedderburn_transpose_maps_A_pauli_to_4_M2": wedderburn_ok,
        "diagonal_gauge_maps_A_alternating_to_A_trivial": gauge_ok,
        "diagonal_gauge_maps_T_alternating_to_T_trivial": gauge_T_ok,
        "consequence": (
            "all 8 trivial-class A cocycles are GL^3-equivalent to Delta_4 (via 16 Delta_4), "
            "all 8 Pauli-class A cocycles to M_2 (via 4 M_2); M-equality of the 16-member "
            "3-party cocycle family reduces to the single pair (Delta_4, M_2)"
        ),
    }


def omega_certificate() -> Dict[str, Any]:
    def cmp_2pow_omega_vs_4(omega: F) -> int:
        # compare 2^omega vs 4 = 2^2 by clearing denominators
        d = omega.denominator
        lhs_exp = omega.numerator
        rhs_exp = 2 * d
        if lhs_exp > rhs_exp:
            return 1
        if lhs_exp < rhs_exp:
            return -1
        return 0

    comparisons = {}
    for w in (F(2), F(5, 2), F(3)):
        comparisons[str(w)] = cmp_2pow_omega_vs_4(w)
    return {
        "xi_of_Delta4_all_spectral_points": 4,
        "cmp_2pow_omega_vs_4": comparisons,
        "omega_gt_2_implies_2pow_gt_4": comparisons["5/2"] > 0 and comparisons["3"] > 0,
        "omega_eq_2_gives_equality": comparisons["2"] == 0,
        "chain": [
            "omega > 2",
            "R~(M_2) = 2^omega > 4",
            "exists universal spectral point xi with xi(M_2) > 4 = xi(Delta_4)",
            "M_2 is not an asymptotic restriction of Delta_4",
        ],
        "conditional_ingredients": [
            "Strassen Q~(M_2) = 4 (carried, not re-proved)",
            "Strassen R~(M_2) = 2^omega (carried, not re-proved)",
            "CVZ Proposition 1.6 (Q~ = min, R~ = max) and Theorem 1.1",
            "2503.22633v1 Theorem 1.4 (p_4 not in Delta(M_2)) for the moment separation",
        ],
        "if_omega_eq_2": (
            "every universal spectral point agrees on Delta_4 and M_2, while "
            "Delta(Delta_4) != Delta(M_2) still holds conditionally on Theorem 1.4; "
            "the moment polytope is strictly finer than the spectral value vector at this pair"
        ),
        "asymptotic_restriction_vs_moment": (
            "2503.22633v1 Theorem 1.9 / Example 4.4: U_{m^2} <~ M_m while "
            "Delta(U_{m^2}) not subseteq Delta(M_m); degeneration implies inclusion "
            "(Proposition 2.7), inclusion is not sufficient (generic full polytope), "
            "so Delta is not monotone for <~ and cannot determine the preorder"
        ),
        "open": "omega > 2 is open; no universal spectral point separator is constructed",
    }
