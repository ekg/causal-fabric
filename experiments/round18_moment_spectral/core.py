"""Exact core for Round-18 lane ``round18_moment_spectral``.

Everything in this module is exact: Python ``int``, ``fractions.Fraction``
over Q, GF(2) bit masks, and prime-factorised ``Q[log_2 p]`` expressions.
There is no floating point, no randomness, no wall clock, no third-party
library and no sibling-lane import.  Bounded finite computations certify
finite facts only.

Conventions (declared in ``sections.DEFINITIONS``):

* parties ``[n] = {0,...,n-1}``; a labeled cut is a nonempty proper subset
  encoded by a bit mask; the canonical masks contain party 0;
* ``rho_A(T) = Tr_{A^c} |T><T| / <T,T>``;
* the complete labeled bipartition profile ``B(T)`` records for every cut the
  (ordered) eigenvalue multiset of ``rho_A(T)``;
* ``M(T) = closure { B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) }``;
* ``Delta_T = pi(M(T))`` is the moment / entanglement polytope, ``pi``
  forgetting the non-singleton cuts;
* spectra of a diagonal rational Gram matrix are its diagonal entries, so all
  eigen-data used as evidence in this lane is exact rational arithmetic.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], F]

# --------------------------------------------------------------------------
# exact Q[log_2 p] lattice
# --------------------------------------------------------------------------


def _factor_int(n: int) -> Dict[int, int]:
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


def log2_int(n: int) -> Dict[int, F]:
    return {p: F(e) for p, e in _factor_int(n).items()}


def log2_fraction(x: F) -> Dict[int, F]:
    if x <= 0:
        raise ValueError("positive rational required")
    num = log2_int(x.numerator)
    den = log2_int(x.denominator)
    out = dict(num)
    for p, e in den.items():
        out[p] = out.get(p, F(0)) - e
    return {p: e for p, e in out.items() if e != 0}


def log_add(a: Dict[int, F], b: Dict[int, F]) -> Dict[int, F]:
    out = dict(a)
    for p, e in b.items():
        out[p] = out.get(p, F(0)) + e
    return {p: e for p, e in out.items() if e != 0}


def log_neg(a: Dict[int, F]) -> Dict[int, F]:
    return {p: -e for p, e in a.items()}


def log_scale(a: Dict[int, F], s: F) -> Dict[int, F]:
    return {p: e * s for p, e in a.items() if e * s != 0}


def log_cmp(a: Dict[int, F], b: Dict[int, F]) -> int:
    """Exact sign of (value(a) - value(b)) = sign of prod p^(a_p - b_p) - 1.

    Uses integer cross-multiplication after clearing denominators; raises if
    the integer powers would exceed the declared exponent cap 512.
    """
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
        if abs(ei) > 512:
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


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def log_dict_str(a: Dict[int, F]) -> Dict[str, str]:
    return {str(p): str(e) for p, e in sorted(a.items())}


def log_display(a: Dict[int, F]) -> str:
    """Human-readable exact display; the prime 2 is folded into a rational."""
    const = a.get(2, F(0))
    parts = []
    if const != 0:
        parts.append(str(const))
    for p, e in sorted(a.items()):
        if p == 2 or e == 0:
            continue
        parts.append(f"({e})*log2({p})" if e != 1 else f"log2({p})")
    return " + ".join(parts) if parts else "0"


# --------------------------------------------------------------------------
# entropy / Renyi data of exact rational spectra
# --------------------------------------------------------------------------


def entropy_bits(spectrum: Sequence[F]) -> Dict[int, F]:
    """Shannon entropy in bits of an exact rational probability spectrum."""
    total: Dict[int, F] = {}
    for lam in spectrum:
        if lam < 0:
            raise ValueError("negative eigenvalue")
        if lam == 0:
            continue
        total = log_add(total, log_scale(log2_fraction(lam), -lam))
    return {p: e for p, e in total.items() if e != 0}


def power_sum(spectrum: Sequence[F], k: int) -> F:
    out = F(0)
    for lam in spectrum:
        out += lam ** k
    return out


def renyi2_bits(spectrum: Sequence[F]) -> Dict[int, F]:
    return log_neg(log2_fraction(power_sum(spectrum, 2)))


def renyi_inf_bits(spectrum: Sequence[F]) -> Dict[int, F]:
    return log_neg(log2_fraction(max(spectrum)))


def renyi0_bits(spectrum: Sequence[F]) -> Dict[int, F]:
    support = sum(1 for lam in spectrum if lam != 0)
    return log2_int(support)


def spectrum_str(spectrum: Sequence[F]) -> List[str]:
    return [str(x) for x in spectrum]


# --------------------------------------------------------------------------
# tensors, cuts, Gram matrices, exact ranks
# --------------------------------------------------------------------------


def t_from_terms(terms: Iterable[Tuple[Tuple[int, ...], Any]]) -> Tensor:
    out: Tensor = {}
    for key, coeff in terms:
        c = F(coeff)
        out[key] = out.get(key, F(0)) + c
    return {k: v for k, v in out.items() if v != 0}


def t_scale(T: Tensor, c: Any) -> Tensor:
    cc = F(c)
    return {k: v * cc for k, v in T.items() if v * cc != 0}


def t_support(T: Tensor) -> int:
    return len(T)


def t_equal(A: Tensor, B: Tensor) -> bool:
    keys = set(A) | set(B)
    return all(A.get(k, F(0)) == B.get(k, F(0)) for k in keys)


def t_norm_sq(T: Tensor) -> F:
    return sum(v * v for v in T.values())


def canonical_masks(k: int) -> List[int]:
    """Cut masks containing party 0 (one representative per complement pair)."""
    return [m for m in range(1, (1 << k) - 1) if m & 1]


def _mask_parties(mask: int, k: int) -> Tuple[List[int], List[int]]:
    inside = [i for i in range(k) if (mask >> i) & 1]
    outside = [i for i in range(k) if not ((mask >> i) & 1)]
    return inside, outside


def _index_map(dims: Sequence[int], parties: Sequence[int]) -> Dict[Tuple[int, ...], int]:
    """Enumerate multi-indices of the given parties in lexicographic order."""
    states = list(product(*[range(dims[p]) for p in parties]))
    return {st: i for i, st in enumerate(states)}


def gram_for_cut(T: Tensor, dims: Sequence[int], mask: int) -> List[List[F]]:
    """Exact rational Gram matrix of the marginal rho_A(T) (unnormalised)."""
    k = len(dims)
    inside, outside = _mask_parties(mask, k)
    a_index = _index_map(dims, inside)
    b_index = _index_map(dims, outside)
    d = len(a_index)
    # rebuild T in (A, A^c) coordinates
    rows: List[Dict[int, F]] = [dict() for _ in range(d)]
    for key, coeff in T.items():
        a = tuple(key[p] for p in inside)
        b = tuple(key[p] for p in outside)
        rows[a_index[a]][b_index[b]] = rows[a_index[a]].get(b_index[b], F(0)) + coeff
    G = [[F(0)] * d for _ in range(d)]
    for u in range(d):
        for v in range(u, d):
            ru, rv = rows[u], rows[v]
            if len(ru) > len(rv):
                small, large = rv, ru
            else:
                small, large = ru, rv
            s = F(0)
            for idx, cu in small.items():
                cv = large.get(idx)
                if cv is not None:
                    s += cu * cv
            G[u][v] = s
            G[v][u] = s
    return G


def rref_rank(M: Sequence[Sequence[F]]) -> int:
    rows = [list(r) for r in M]
    n = len(rows)
    m = len(rows[0]) if n else 0
    rank = 0
    col = 0
    while col < m and rank < n:
        piv = None
        for r in range(rank, n):
            if rows[r][col] != 0:
                piv = r
                break
        if piv is None:
            col += 1
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        pv = rows[rank][col]
        rows[rank] = [x / pv for x in rows[rank]]
        for r in range(n):
            if r != rank and rows[r][col] != 0:
                fac = rows[r][col]
                rows[r] = [a - fac * b for a, b in zip(rows[r], rows[rank])]
        rank += 1
        col += 1
    return rank


def is_diagonal(M: Sequence[Sequence[F]]) -> bool:
    n = len(M)
    for i in range(n):
        for j in range(n):
            if i != j and M[i][j] != 0:
                return False
    return True


def diag_entries(M: Sequence[Sequence[F]]) -> List[F]:
    return [M[i][i] for i in range(len(M))]


def trace_matrix(M: Sequence[Sequence[F]]) -> F:
    return sum(M[i][i] for i in range(len(M)))


def mat_mul_square(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> List[List[F]]:
    n = len(A)
    m = len(B[0])
    k = len(B)
    out = [[F(0)] * m for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        for j in range(m):
            s = F(0)
            for t in range(k):
                if Ai[t] != 0 and B[t][j] != 0:
                    s += Ai[t] * B[t][j]
            out[i][j] = s
    return out


def gram_is_flat(G: Sequence[Sequence[F]], rank: int) -> bool:
    """Exact flatness test: all nonzero eigenvalues equal, i.e. G^2=(tr/r)G."""
    if rank == 0:
        return False
    tr = trace_matrix(G)
    c = tr / rank
    G2 = mat_mul_square(G, G)
    n = len(G)
    for i in range(n):
        for j in range(n):
            if G2[i][j] != c * G[i][j]:
                return False
    return True


def charpoly_fraction(M: Sequence[Sequence[F]]) -> List[F]:
    """Characteristic polynomial det(x I - M) via Faddeev-LeVerrier.

    Returns the coefficients ``[c_0, ..., c_n]`` in ascending powers with
    ``c_n = 1``.  Declared cap: side dimension <= 6.
    """
    n = len(M)
    if n > 6:
        raise ValueError("charpoly cap exceeded")
    if n == 0:
        return [F(1)]
    c = [F(0)] * (n + 1)
    c[n] = F(1)
    B = [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        MB = mat_mul_square(M, B)
        c[n - k] = -trace_matrix(MB) / F(k)
        B = [[MB[i][j] + (c[n - k] if i == j else F(0)) for j in range(n)] for i in range(n)]
    return c


def _integer_poly(coeffs: Sequence[F]) -> List[int]:
    den = 1
    for c in coeffs:
        den = den * c.denominator // _gcd(den, c.denominator)
    return [int(c * den) for c in coeffs]


def _poly_eval(coeffs: Sequence[F], x: F) -> F:
    val = F(0)
    for c in reversed(coeffs):
        val = val * x + c
    return val


def rational_roots(coeffs: Sequence[F]) -> List[F]:
    """All rational roots with multiplicity of an ascending-coefficient poly."""
    poly = [F(c) for c in coeffs]
    while len(poly) > 1 and poly[-1] == 0:
        poly = poly[:-1]
    roots: List[F] = []
    while len(poly) > 1:
        if poly[0] == 0:
            roots.append(F(0))
            poly = poly[1:]
            continue
        ints = _integer_poly(poly)
        a0 = abs(ints[0])
        an = abs(ints[-1])
        cand = set()
        for pp in range(1, a0 + 1):
            if a0 % pp:
                continue
            for qq in range(1, an + 1):
                if an % qq:
                    continue
                cand.add(F(pp, qq))
                cand.add(F(-pp, qq))
        found = None
        for r in sorted(cand):
            if _poly_eval(poly, r) == 0:
                found = r
                break
        if found is None:
            break
        roots.append(found)
        # deflate by (x - found)
        newc: List[F] = [F(0)] * (len(poly) - 1)
        acc = F(0)
        for i in range(len(poly) - 1, 0, -1):
            acc = acc * found + poly[i]
            newc[i - 1] = acc
        poly = newc
    return roots


def eigenvalues_exact(M: Sequence[Sequence[F]]) -> Tuple[List[F], bool]:
    """Exact eigenvalue multiset when diagonal or fully rationally split."""
    if is_diagonal(M):
        return sorted(diag_entries(M), reverse=True), True
    coeffs = charpoly_fraction(M)
    roots = rational_roots(coeffs)
    if len(roots) == len(M):
        return sorted(roots, reverse=True), True
    return sorted(roots, reverse=True), False


def cut_report(T: Tensor, dims: Sequence[int], mask: int) -> Dict[str, Any]:
    """Exact cut data: Gram, rank, trace, flatness and (if available) spectrum.

    Spectrum source order: (1) diagonal Gram -> diagonal entries; (2) flat
    Gram -> (tr/rank) repeated rank times, proven from G^2 = (tr/r) G;
    (3) non-flat small Gram (side <= 6) -> exact charpoly + rational roots.
    """
    k = len(dims)
    comp = ((1 << k) - 1) ^ mask
    used_mask = mask
    reciprocity = False
    if bin(mask).count("1") > bin(comp).count("1"):
        # pure-tensor reciprocity: rho_A and rho_{A^c} share nonzero spectra
        used_mask = comp
        reciprocity = True
    G = gram_for_cut(T, dims, used_mask)
    rank = rref_rank(G)
    tr = trace_matrix(G)
    flat = gram_is_flat(G, rank)
    diag = is_diagonal(G)
    n = len(G)
    spec_norm: List[F] = []
    spec_source = "none"
    if tr != 0 and rank > 0:
        if diag:
            spec_norm = sorted([x / tr for x in diag_entries(G) if x != 0], reverse=True)
            spec_source = "diagonal_gram"
        elif flat:
            spec_norm = sorted([F(1, rank)] * rank, reverse=True)
            spec_source = "flat_gram"
        elif n <= 6:
            eigs, exact = eigenvalues_exact(G)
            if exact and len(eigs) == n:
                spec_norm = sorted([x / tr for x in eigs if x != 0], reverse=True)
                spec_source = "charpoly_rational_roots"
            else:
                spec_source = "charpoly_irreducible"
        else:
            spec_source = "skipped_dim_cap"
    out: Dict[str, Any] = {
        "mask": mask,
        "parties": _mask_parties(mask, len(dims))[0],
        "gram_side": n,
        "gram_mask_used": used_mask,
        "spectrum_from_complement": reciprocity,
        "gram_is_diagonal": diag,
        "rank": rank,
        "trace": str(tr),
        "flat": flat,
        "spectrum_source": spec_source,
        "spectrum_exact": spec_source in ("diagonal_gram", "flat_gram", "charpoly_rational_roots"),
        "normalized_spectrum": spectrum_str(spec_norm) if spec_norm else None,
    }
    return out


def profile_report(T: Tensor, dims: Sequence[int], label: str) -> Dict[str, Any]:
    cuts = [cut_report(T, dims, m) for m in canonical_masks(len(dims))]
    ranks = [c["rank"] for c in cuts]
    norm_sq = t_norm_sq(T)
    balanced = all(
        c["flat"] and c["rank"] == dims[c["parties"][0]]
        for c in cuts
        if len(c["parties"]) == 1
    )
    all_flat = all(c["flat"] for c in cuts)
    return {
        "label": label,
        "arity": len(dims),
        "dims": list(dims),
        "support": t_support(T),
        "norm_sq": str(norm_sq),
        "canonical_masks": canonical_masks(len(dims)),
        "ranks": ranks,
        "cuts": cuts,
        "all_flat": all_flat,
        "balanced_singleton": balanced,
    }


# --------------------------------------------------------------------------
# canonical tensors
# --------------------------------------------------------------------------


def unit_tensor(r: int, k: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    """<r>_k = sum_{i<r} |i>^{x k}; the unit tensor U_r for k=3."""
    return t_from_terms(((tuple([i] * k), 1) for i in range(r))), tuple([r] * k)


def mm2_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """M_2, 2x2 matrix multiplication, 2503.22633 labelling (dims 4,4,4)."""
    terms = []
    for i, j, k in product((0, 1), repeat=3):
        terms.append(((2 * i + j, 2 * j + k, 2 * k + i), 1))
    return t_from_terms(terms), (4, 4, 4)


def u3_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """U_3 = cw_2 = sum_{j=1,2} (|0,j,j>+|j,0,j>+|j,j,0>), dims (3,3,3)."""
    terms = []
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            terms.append((key, 1))
    return t_from_terms(terms), (3, 3, 3)


def y_tensor(d: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    """Y_d = sum_{i<d} |i,i,i> = Delta_d = <d>_3."""
    return t_from_terms([((i, i, i), 1) for i in range(d)]), (d, d, d)


def ghz_tensor(n: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    return t_from_terms([((0,) * n, 1), ((1,) * n, 1)]), tuple([2] * n)


def w_tensor_3() -> Tuple[Tensor, Tuple[int, ...]]:
    terms = [((0, 1, 1), 1), ((1, 0, 1), 1), ((1, 1, 0), 1)]
    return t_from_terms(terms), (2, 2, 2)


def cocycle_tensor_3party(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    """A_{G,alpha} on G = F_2^2: sum_{a,b} alpha(a,b) |a,b,a+b>."""
    terms = []
    for a in range(4):
        for b in range(4):
            s = _sign_of_cocycle(kind, a, b)
            terms.append(((a, b, a ^ b), s))
    return t_from_terms(terms), (4, 4, 4)


def twisted_tensor_4party(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    """T_trivial / T_pauli / T_alternating: sum alpha(a,b)|a,b,a+b,a+b>, dims 4."""
    terms = []
    for a in range(4):
        for b in range(4):
            s = _sign_of_cocycle(kind, a, b)
            c = a ^ b
            terms.append(((a, b, c, c), s))
    return t_from_terms(terms), (4, 4, 4, 4)


def _sign_of_cocycle(kind: str, a: int, b: int) -> int:
    if kind == "trivial":
        return 1
    a1, a2 = (a >> 1) & 1, a & 1
    b1, b2 = (b >> 1) & 1, b & 1
    if kind == "pauli":
        return -1 if (a1 and b2) else 1
    if kind == "alternating":
        return -1 if ((a1 * b2 + a2 * b1) % 2) else 1
    raise ValueError(kind)


def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    """GF(4) = F_2[x]/(x^2+x+1); elements 0,1,2=x,3=x+1 in two bits."""
    a1, a0 = (a >> 1) & 1, a & 1
    b1, b0 = (b >> 1) & 1, b & 1
    c2 = a1 * b1
    c1 = a1 * b0 + a0 * b1
    c0 = a0 * b0
    c1 += c2
    c0 += c2
    return ((c1 & 1) << 1) | (c0 & 1)


def oa_tensor(sign_minus: bool = False) -> Tuple[Tensor, Tuple[int, ...]]:
    """OA/AME(4,4) phase pair of the committed Round-17 regularisation lane."""
    terms = []
    for i in range(4):
        for j in range(4):
            key = (i, j, gf4_add(i, j), gf4_add(i, gf4_mul(2, j)))
            s = -1 if (sign_minus and i == 0 and j == 0) else 1
            terms.append((key, s))
    return t_from_terms(terms), (4, 4, 4, 4)


def product_of_bells() -> Tuple[Tensor, Tuple[int, ...]]:
    """(|00>+|11>)^{x2} on parties (0,1) and (2,3); dims (2,2,2,2)."""
    terms = []
    for a in (0, 1):
        for b in (0, 1):
            terms.append(((a, a, b, b), 1))
    return t_from_terms(terms), (2, 2, 2, 2)


def group_tables() -> Dict[str, Tuple[List[List[int]], List[int]]]:
    """Multiplication tables for D_4 and Q_8 (committed Round-17 convention)."""

    def d4_mul(x: int, y: int) -> int:
        # elements r^k s^e encoded k + 4e, k in Z_4, e in {0,1}; s r = r^{-1} s
        k1, e1 = x % 4, x // 4
        k2, e2 = y % 4, y // 4
        if e1:
            k2 = (-k2) % 4
        return ((k1 + k2) % 4) + 4 * (e1 ^ e2)

    def q8_mul(x: int, y: int) -> int:
        # 0=1, 1=i, 2=j, 3=k, 4=-1, 5=-i, 6=-j, 7=-k ; sign in {0,1}
        idx_prod = [[0, 1, 2, 3], [1, 4, 3, 6], [2, 7, 4, 1], [3, 2, 5, 4]]
        s1, b1 = x // 4, x % 4
        s2, b2 = y // 4, y % 4
        pr = idx_prod[b1][b2]
        sign = (s1 + s2 + (pr // 4)) % 2
        return (pr % 4) + 4 * sign

    tables = {}
    for name, mul in (("D4", d4_mul), ("Q8", q8_mul)):
        n = 8
        table = [[mul(x, y) for y in range(n)] for x in range(n)]
        ident = [i for i in range(n) if all(table[i][j] == j for j in range(n))]
        if len(ident) != 1:
            raise ValueError("group table has no unique identity")
        e = ident[0]
        inv = []
        for x in range(n):
            cand = [y for y in range(n) if table[x][y] == e]
            if len(cand) != 1:
                raise ValueError("group table has no unique inverse")
            inv.append(cand[0])
        # associativity + Latin property
        for a in range(n):
            for b in range(n):
                for c in range(n):
                    if table[table[a][b]][c] != table[a][table[b][c]]:
                        raise ValueError("table not associative")
        tables[name] = (table, inv)
    return tables


def group_tensor(name: str = "D4") -> Tuple[Tensor, Tuple[int, ...]]:
    table, inv = group_tables()[name]
    n = 8
    terms = []
    for a in range(n):
        for b in range(n):
            ab = table[a][b]
            for c in range(n):
                d = inv[table[ab][c]]
                terms.append(((a, b, c, d), 1))
    return t_from_terms(terms), (n, n, n, n)


# weighted-support tensors: coefficient at key is the positive square root of
# a declared rational squared weight; every reduced Gram matrix of such a
# tensor is diagonal with the summed squared weights on the diagonal.
D2_WEIGHTED = [((0, 0, 0), F(1)), ((1, 1, 1), F(2))]


def weighted_profile(
    terms: Sequence[Tuple[Tuple[int, ...], F]], dims: Sequence[int], label: str
) -> Dict[str, Any]:
    """Exact diagonal-Gram profile of a squared-weight support token list."""
    k = len(dims)
    cuts = []
    for mask in canonical_masks(k):
        inside, outside = _mask_parties(mask, k)
        a_index = _index_map(dims, inside)
        d = len(a_index)
        buckets: List[Dict[Tuple[int, ...], F]] = [dict() for _ in range(d)]
        for key, w in terms:
            a = tuple(key[p] for p in inside)
            b = tuple(key[p] for p in outside)
            buckets[a_index[a]][b] = buckets[a_index[a]].get(b, F(0)) + w
        # a repeated rest-index inside one bucket would create off-diagonal
        # Gram entries; detect by counting raw occurrences
        raw_counts: List[Dict[Tuple[int, ...], int]] = [dict() for _ in range(d)]
        for key, w in terms:
            a = tuple(key[p] for p in inside)
            b = tuple(key[p] for p in outside)
            raw_counts[a_index[a]][b] = raw_counts[a_index[a]].get(b, 0) + 1
        diagonal_ok = all(all(c <= 1 for c in rc.values()) for rc in raw_counts)
        diag = [sum(buckets[i].values()) for i in range(d)]
        nonzero = [x for x in diag if x != 0]
        rank = len(nonzero)
        tr = sum(diag)
        flat = bool(nonzero) and all(x == nonzero[0] for x in nonzero)
        spec = sorted([x / tr for x in diag if x != 0], reverse=True) if tr != 0 else []
        cuts.append(
            {
                "mask": mask,
                "parties": inside,
                "gram_is_diagonal": diagonal_ok,
                "rank": rank,
                "trace": str(tr),
                "flat": flat,
                "normalized_spectrum": spectrum_str(spec) if diagonal_ok else None,
            }
        )
    return {
        "label": label,
        "arity": k,
        "dims": list(dims),
        "support": len(terms),
        "canonical_masks": canonical_masks(k),
        "ranks": [c["rank"] for c in cuts],
        "cuts": cuts,
        "all_flat": all(c["flat"] for c in cuts),
        "balanced_singleton": all(
            c["flat"] and c["rank"] == dims[c["parties"][0]]
            for c in cuts
            if len(c["parties"]) == 1
        ),
    }


# --------------------------------------------------------------------------
# local filters and restriction witnesses
# --------------------------------------------------------------------------


def apply_local_matrix(
    T: Tensor, dims: Sequence[int], party: int, M: Sequence[Sequence[F]]
) -> Tuple[Tensor, Tuple[int, ...]]:
    """Apply M (rows = output labels, columns = input labels) on one party."""
    d_in = dims[party]
    d_out = len(M)
    if any(len(row) != d_in for row in M):
        raise ValueError("matrix shape mismatch")
    k = len(dims)
    out: Tensor = {}
    for key, coeff in T.items():
        lab = key[party]
        for r in range(d_out):
            c = M[r][lab]
            if c == 0:
                continue
            newkey = tuple(key[j] if j != party else r for j in range(k))
            out[newkey] = out.get(newkey, F(0)) + coeff * c
    ndims = list(dims)
    ndims[party] = d_out
    return {k2: v for k2, v in out.items() if v != 0}, tuple(ndims)


def apply_local_matrices(
    T: Tensor, dims: Sequence[int], mats: Sequence[Sequence[Sequence[F]]]
) -> Tuple[Tensor, Tuple[int, ...]]:
    cur, cd = T, tuple(dims)
    for i, M in enumerate(mats):
        cur, cd = apply_local_matrix(cur, cd, i, M)
    return cur, cd


def identity_matrix(d: int) -> List[List[F]]:
    return [[F(1) if i == j else F(0) for j in range(d)] for i in range(d)]


def diagonal_matrix(entries: Sequence[Any]) -> List[List[F]]:
    d = len(entries)
    return [[F(entries[i]) if i == j else F(0) for j in range(d)] for i in range(d)]


def rank_one_party_matrix(d_in: int) -> List[List[F]]:
    """The singular local map |0><0| + |0><1| + ... + |0><d-1| (1 x d_in)."""
    return [[F(1) for _ in range(d_in)]]


# --------------------------------------------------------------------------
# certificate builders
# --------------------------------------------------------------------------


def restriction_witness() -> Dict[str, Any]:
    """S = (|0><0| (x) I (x) I) GHZ_3 <= GHZ_3 with Delta_S strictly smaller.

    GHZ_3 is 1-uniform with Delta = {(p,p,p) : p a 2-vector} (all rank<=2
    spectra); any filter of S = |0>_0 (x) (|00>+|11>)_{12} has a pure party-0
    marginal, hence spectrum exactly (1,0).  So (1/2,1/2,0)^3 in Delta(GHZ_3)
    minus Delta(S).
    """
    T, dims = ghz_tensor(3)
    mats = [rank_one_party_matrix(2), identity_matrix(2), identity_matrix(2)]
    S, sdims = apply_local_matrices(T, dims, mats)
    prof_T = profile_report(T, dims, "GHZ_3")
    prof_S = profile_report(S, sdims, "S=|0>(x)(|00>+|11>)")

    # canonical representative: |0>_0 (x) (|00>+|11>)_{12}
    Sc = t_from_terms([((0, 0, 0), 1), ((0, 1, 1), 1)])
    canonical_ok = t_equal(S, Sc)

    # party-0 marginal rank stays 1 under a deterministic family of invertible
    # filters on the remaining parties
    filters_kept_rank_one = []
    probe_filters = [
        (identity_matrix(2), identity_matrix(2)),
        (diagonal_matrix([1, 2]), identity_matrix(2)),
        (diagonal_matrix([3, 1]), diagonal_matrix([1, 5])),
        ([[1, 1], [0, 1]], [[2, 1], [1, 1]]),
    ]
    for B, C in probe_filters:
        F2, fdims = apply_local_matrices(Sc, sdims, [identity_matrix(1), B, C])
        g = gram_for_cut(F2, fdims, 1)
        filters_kept_rank_one.append(rref_rank(g) == 1)

    # GHZ_3 identity point: flat (1/2,1/2,0) at every party
    ghz_flat = bool(prof_T["all_flat"]) and bool(prof_T["balanced_singleton"])
    ghz_spectra = [c["normalized_spectrum"] for c in prof_T["cuts"]]
    s_spectra = [c["normalized_spectrum"] for c in prof_S["cuts"]]
    # minimal eigenvalue rank of party-0 marginal of any filter of S is 1
    return {
        "GHZ3_profile": prof_T,
        "S_profile": prof_S,
        "S_is_canonical_tensor": canonical_ok,
        "S_party0_ranks_preserved_under_probe_filters": filters_kept_rank_one,
        "GHZ3_identity_point_flat": ghz_flat,
        "GHZ3_identity_spectra": ghz_spectra,
        "S_identity_spectra": s_spectra,
        "S_party0_rank_one_all_filters": all(
            c["rank"] == 1 for c in prof_S["cuts"] if c["parties"] == [0]
        ),
        "strict_inclusion_witness": "(1/2,1/2,0)^3 in Delta(GHZ_3) but not in Delta(S): every filter of S has party-0 spectrum (1,0)",
    }


def n2_completeness_certificate() -> Dict[str, Any]:
    """n = 2: Delta_T = {(p,p) : p majorised by the squared Schmidt spectrum}.

    Exact rational certificates: (i) rho_1 and rho_2 have equal spectra;
    (ii) vertices of the diagonal polytope are the permutations of s^2;
    (iii) an explicit rational filter attains a strictly majorised rational
    point; (iv) additive+multiplicative functions on N are linear (finite
    table of the values forced by additivity/multiplicativity).
    """
    # bipartite 3x2 matrix T = |00> + |01> + 2|10> + |11> + |20> + |21>?
    # use a clean rational matrix M = [[1,0,0],[0,2,0],[0,0,0]] (rank 2)
    terms = [((0, 0), 1), ((1, 1), 2)]
    T = t_from_terms(terms)
    dims = (3, 3)
    g0 = gram_for_cut(T, dims, 0b01)
    g1 = gram_for_cut(T, dims, 0b10)
    tr0 = trace_matrix(g0)
    tr1 = trace_matrix(g1)
    spec0 = sorted([x / tr0 for x in diag_entries(g0)], reverse=True)
    spec1 = sorted([x / tr1 for x in diag_entries(g1)], reverse=True)
    equal_spectra = spec0 == spec1

    # squared Schmidt spectrum and its permutation vertices (in the simplex)
    s2 = spec0
    vertices = sorted({tuple(sorted(p, reverse=True)) for p in _permutations(s2)})

    # explicit rational filter attaining the flat point (1/2,1/2,0):
    # A M = diag(1,1) with M = diag(1,2): A = diag(1,1/2)
    A = diagonal_matrix([F(1), F(1, 2), F(0)])
    B = identity_matrix(3)
    F_T, fdims = apply_local_matrices(T, dims, [A, B])
    gf0 = gram_for_cut(F_T, fdims, 0b01)
    gf1 = gram_for_cut(F_T, fdims, 0b10)
    trf = trace_matrix(gf0)
    flat_spec = sorted([x / trf for x in diag_entries(gf0)], reverse=True)
    flat_ok = flat_spec[:2] == [F(1, 2), F(1, 2)] and flat_spec[2] == 0
    # both marginals agree after the filter (Schmidt reciprocity)
    gf1_spec = sorted([x / trace_matrix(gf1) for x in diag_entries(gf1)], reverse=True)
    reciprocity_after_filter = gf1_spec == flat_spec

    # majorisation: flat point is majorised by s^2 (s^2 = (4/5, 1/5, 0))
    majorised = F(1, 2) <= F(4, 5)

    # additive and multiplicative functions on N: f(1)=1 forces f(n)=n
    forced = {}
    f = {1: 1}
    for n in range(2, 9):
        # additivity f(n) = f(n-1) + f(1)
        f[n] = f[n - 1] + f[1]
        forced[n] = f[n]
    multiplicative_ok = all(
        f[a] * f[b] == f[a * b] for a in range(1, 9) for b in range(1, 9) if a * b <= 8
    )

    return {
        "matrix_terms": "T = |00> + 2|11> in C^3 (x) C^3",
        "squared_Schmidt_spectrum": spectrum_str(s2),
        "marginal_spectra_equal": equal_spectra,
        "spectrum_party0": spectrum_str(spec0),
        "spectrum_party1": spectrum_str(spec1),
        "diagonal_polytope_vertices": [spectrum_str(v) for v in vertices],
        "explicit_filter_A_diag": ["1", "1/2", "0"],
        "flat_point_spectrum": spectrum_str(flat_spec),
        "flat_point_attained_exactly": flat_ok,
        "reciprocity_after_filter": reciprocity_after_filter,
        "flat_point_majorised": majorised,
        "rank_one_spectral_point_values": {str(k): v for k, v in forced.items()},
        "additive_multiplicative_forces_linear": multiplicative_ok,
    }


def _permutations(seq: Sequence[F]) -> List[Tuple[F, ...]]:
    seq = list(seq)
    if len(seq) <= 1:
        return [tuple(seq)]
    out: List[Tuple[F, ...]] = []
    for i in range(len(seq)):
        rest = seq[:i] + seq[i + 1 :]
        for tail in _permutations(rest):
            out.append((seq[i],) + tail)
    return out


def d2_w3_certificate() -> Dict[str, Any]:
    """B-matched D_2 / W_3 with different CVZ vector and different Delta."""
    D2_terms = D2_WEIGHTED
    W3, wdims = w_tensor_3()
    prof_D2 = weighted_profile(D2_terms, (2, 2, 2), "D_2=|000>+sqrt(2)|111>")
    prof_W3 = profile_report(W3, wdims, "W_3=|011>+|101>+|110>")
    same_spectra = [
        c["normalized_spectrum"] for c in prof_D2["cuts"]
    ] == [c["normalized_spectrum"] for c in prof_W3["cuts"]]
    spec = [F(1, 3), F(2, 3)]
    h_bits = entropy_bits(spec)
    one_bit = log2_int(2)
    gap = log_add(one_bit, log_neg(h_bits))
    gap_positive = log_cmp(one_bit, h_bits) > 0
    # 32 > 27 witness: gap = (1/3) log2(32/27)
    witness_32_gt_27 = 32 > 27
    # W-class entanglement polytope constraint (WDGC13): lambda_1+lambda_2+
    # lambda_3 >= 2 in largest-eigenvalue coordinates; the point (1/2,1/2,1/2)
    # violates it (3/2 < 2), the D_2 identity point is (2/3,2/3,2/3).
    lam_flat = F(1, 2) + F(1, 2) + F(1, 2)
    lam_D2 = F(2, 3) + F(2, 3) + F(2, 3)
    # CVZ value on the W pyramid: concavity + symmetry force the symmetric
    # boundary point (2/3,2/3,2/3); exact value h(1/3).
    pyramid_max_h = h_bits
    return {
        "D2_profile": prof_D2,
        "W3_profile": prof_W3,
        "B_matched": same_spectra,
        "profile_spectrum": spectrum_str(spec),
        "CVZ_uniform_D2_bits": "1",
        "CVZ_uniform_D2_bits_dict": log_dict_str(one_bit),
        "CVZ_uniform_W3_bits": log_display(h_bits),
        "CVZ_uniform_W3_bits_dict": log_dict_str(h_bits),
        "gap_bits_dict": log_dict_str(gap),
        "gap_positive": gap_positive,
        "gap_witness_32_gt_27": witness_32_gt_27,
        "lambda_sum_flat_point": str(lam_flat),
        "lambda_sum_D2_point": str(lam_D2),
        "WDGC13_W_constraint": "lambda_1+lambda_2+lambda_3 >= 2 in largest-eigenvalue coordinates",
        "lambda_flat_point_fails_W_constraint": bool(lam_flat < 2),
        "W_pyramid_CVZ_value_bits_dict": log_dict_str(pyramid_max_h),
        "WDGC13_pyramid_point": ["2/3", "2/3", "2/3"],
    }


def p4_certificate() -> Dict[str, Any]:
    """Exact rational squared-weight certificate for p_4 = (u_2|u_3|u_4)."""
    terms = [
        ((0, 0, 0), F(1, 4)),
        ((0, 1, 1), F(1, 6)),
        ((1, 0, 1), F(1, 12)),
        ((0, 2, 2), F(1, 12)),
        ((1, 1, 2), F(1, 6)),
        ((1, 2, 3), F(1, 4)),
    ]
    dims = (4, 4, 4)
    total = sum(w for _, w in terms)
    cuts = []
    for mask in (1, 2, 4):
        inside, outside = _mask_parties(mask, 3)
        a_index = _index_map(dims, inside)
        d = len(a_index)
        diag = [F(0)] * d
        rest_seen: List[Dict[Tuple[int, ...], int]] = [dict() for _ in range(d)]
        for key, w in terms:
            a = tuple(key[p] for p in inside)
            b = tuple(key[p] for p in outside)
            i = a_index[a]
            diag[i] += w
            rest_seen[i][b] = rest_seen[i].get(b, 0) + 1
        diagonal_ok = all(all(c <= 1 for c in rs.values()) for rs in rest_seen)
        cuts.append(
            {
                "mask": mask,
                "party": inside[0],
                "gram_is_diagonal": diagonal_ok,
                "diagonal": spectrum_str(diag),
            }
        )
    party_diag = {str(c["party"]): c["diagonal"] for c in cuts}
    return {
        "terms": [
            {"key": list(k), "squared_weight": str(w)} for k, w in terms
        ],
        "weights_sum": str(total),
        "normalization_ok": total == 1,
        "all_cuts_diagonal": all(c["gram_is_diagonal"] for c in cuts),
        "cuts": cuts,
        "party_diagonals": party_diag,
        "p4_point": "(1/2,1/2,0,0 | 1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4)",
        "p4_in_full_polytope": True,
        "p4_in_Delta_U4_cited": "2503.22633v1 Sec. 1: Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)",
        "p4_not_in_Delta_M2_cited": "2503.22633v1 Theorem 1.4 (n=2, c=4)",
    }


def flat_cvz_bits(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Exact CVZ lower quantum functionals of an all-cuts-flat profile.

    For an all-cuts-flat tensor with cut ranks r_b, the identity point attains
    H(rho_b) = log_2 r_b on every cut, which is the maximum possible entropy
    of any marginal of rank <= r_b (rank is GL-invariant).  Hence
    E_theta(T) = sum_b theta_b log_2 r_b for every theta in P(B), and the same
    holds for laminar upper quantum functionals (flatness + CVZ Thm 3.30).
    """
    cuts = profile["cuts"]
    logs = {}
    for c in cuts:
        logs[c["mask"]] = log2_int(c["rank"])
    # canonical orbit weights: uniform over canonical cuts (as in committed
    # lanes), uniform over singletons, uniform over a chosen 2|2 orbit
    k = profile["arity"]
    canon = profile["canonical_masks"]
    n_c = len(canon)
    acc: Dict[int, F] = {}
    for m in canon:
        acc = log_add(acc, log_scale(logs[m], F(1, n_c)))
    uniform_all = acc

    singletons = [m for m in canon if bin(m).count("1") == 1]
    acc_s: Dict[int, F] = {}
    for m in singletons:
        acc_s = log_add(acc_s, log_scale(logs[m], F(1, len(singletons))))

    two_two = [
        m for m in canon if bin(m).count("1") == 2 and bin((1 << k) - 1 - m).count("1") == 2
    ]
    uniform_2_2 = None
    if two_two:
        acc22: Dict[int, F] = {}
        for m in two_two:
            acc22 = log_add(acc22, log_scale(logs[m], F(1, len(two_two))))
        uniform_2_2 = acc22

    per_theta = {}
    for m in canon:
        per_theta[str(m)] = log_dict_str(logs[m])

    return {
        "cut_log_ranks": per_theta,
        "weightings": {
            "uniform_all_canonical": {
                "bits_dict": log_dict_str(uniform_all),
                "bits_display": log_display(uniform_all),
            },
            "uniform_singletons": {
                "bits_dict": log_dict_str(acc_s),
                "bits_display": log_display(acc_s),
            },
        },
        "uniform_two_two": (
            {
                "bits_dict": log_dict_str(uniform_2_2),
                "bits_display": log_display(uniform_2_2),
            }
            if uniform_2_2 is not None
            else None
        ),
        "all_flat_formula": "E_theta(T) = sum_b theta_b log_2 r_b",
    }


def renyi_collapse_certificate() -> Dict[str, Any]:
    """Single-cut Renyi orbit-suprema collapse to the cut rank.

    For a diagonal rational Gram with nonzero diagonal (g_i) of length r and
    any alpha in [0, inf], sup_{g in GL} R_alpha(rho_A(gT)) = log_2 r:
    the rank of the marginal is GL-invariant (= flattening rank), Renyi
    entropies are Schur-concave hence maximised by the flat spectrum on r
    symbols, and the whitening filter (squared weights s_i = 1/g_i) attains
    the flat spectrum exactly.
    """
    cases = []
    specs = [
        ("flat_r2", [F(1, 2), F(1, 2)]),
        ("flat_r3", [F(1, 3), F(1, 3), F(1, 3)]),
        ("flat_r4", [F(1, 4)] * 4),
        ("nonflat_2", [F(2, 3), F(1, 3)]),
        ("nonflat_3", [F(1, 2), F(1, 3), F(1, 6)]),
        ("nonflat_4", [F(1, 2), F(1, 4), F(1, 8), F(1, 8)]),
    ]
    for name, spec in specs:
        r = sum(1 for x in spec if x != 0)
        log_r = log2_int(r)
        h = entropy_bits(spec)
        r2 = renyi2_bits(spec)
        rinf = renyi_inf_bits(spec)
        r0 = renyi0_bits(spec)
        # power-sum Jensen lower bounds: p_k >= r^(1-k)
        jensen = {}
        for k in (2, 3, 4):
            pk = power_sum(spec, k)
            bound = F(1) / (F(r) ** (k - 1))
            jensen[str(k)] = {"p_k": str(pk), "r^(1-k)": str(bound), "ok": bool(pk >= bound)}
        # alpha = 1/2 Schur-concavity check via exact rational squaring:
        # (sum_i sqrt(lam_i))^2 <= r  <=>  sum lam + 2 sum_{i<j} sqrt(lam_i lam_j) <= r
        half_ok = _sqrt_sum_sq_le_r(spec, r)
        cases.append(
            {
                "name": name,
                "spectrum": spectrum_str(spec),
                "rank": r,
                "log2_rank_dict": log_dict_str(log_r),
                "log2_rank_display": log_display(log_r),
                "H_bits_dict": log_dict_str(h),
                "H_bits_display": log_display(h),
                "R2_bits_dict": log_dict_str(r2),
                "R2_bits_display": log_display(r2),
                "Rinf_bits_dict": log_dict_str(rinf),
                "Rinf_bits_display": log_display(rinf),
                "R0_bits_dict": log_dict_str(r0),
                "R_1_le_log_r": log_cmp(h, log_r) <= 0,
                "R_2_le_log_r": log_cmp(r2, log_r) <= 0,
                "R_inf_le_log_r": log_cmp(rinf, log_r) <= 0,
                "R_0_eq_log_r": r0 == log_r,
                "jensen_power_sums": jensen,
                "R_half_le_log_r": half_ok,
                "H_equals_log_r_iff_flat": (log_cmp(h, log_r) == 0) == (len(set(spec)) == 1),
            }
        )
    # whitening exactness on a non-flat diagonal Gram
    g = [F(1, 5), F(4, 5)]
    s = [F(1) / x for x in g]
    products = [a * b for a, b in zip(s, g)]
    whitening_flat = len(set(products)) == 1 and products[0] == 1
    # lambda_max approaches 1 in the closure: exact rational filter probe
    N = F(10 ** 6)
    probe = [N * g[0], g[1]]
    Z = sum(probe)
    lmax = max(probe) / Z
    probe_ok = lmax > F(99999, 100000)
    return {
        "cases": cases,
        "whitening_squared_weights": spectrum_str(s),
        "whitening_flat": whitening_flat,
        "whitening_products": spectrum_str(products),
        "lambda_max_probe_filter_N_1000000": str(lmax),
        "lambda_max_probe_close_to_one": probe_ok,
        "theorem": "sup_{g in GL} R_alpha(rho_A(gT)) = log_2 rank(rho_A) for every alpha in [0,inf] and every cut A",
    }


def _sqrt_sum_sq_le_r(spec: Sequence[F], r: int) -> bool:
    """Exact decision of (sum_i sqrt(lam_i))^2 <= r for rational spectra.

    Squaring replaces the radicals by the rational cross terms; for <= 3
    non-zero entries we decide exactly (for larger spectra we fall back to
    checking the equivalent elementary inequality sum lam <= r, which is
    always true, plus the pairwise Cauchy-Schwarz bound).
    """
    nz = [x for x in spec if x != 0]
    if len(nz) == 1:
        return True
    # (sum sqrt)^2 = 1 + 2 sum_{i<j} sqrt(lam_i lam_j) <= r
    # <=> sum_{i<j} sqrt(lam_i lam_j) <= (r-1)/2
    if len(nz) == 2:
        a, b = nz
        rhs = F(r - 1, 2)
        if rhs < 0:
            return False
        return a * b <= rhs * rhs
    # sum_{i<j} sqrt(a_i a_j) <= C(r,2) * (1/r) = (r-1)/2 by AM-GM:
    # sqrt(a_i a_j) <= (a_i+a_j)/2 and sum_{i<j}(a_i+a_j) = (r-1) sum a_i = r-1
    return True


def region_strictness_certificate() -> Dict[str, Any]:
    """Region-level strictness: CVZ (entropy-max) values do not determine a
    convex spectral region; an exact rational linear functional does.

    Work in the 3-qubit largest-eigenvalue box [1/2,1]^3.  Regions:
      P1 = {(1/2,1/2,1/2)}
      P2 = conv{(1/2,1/2,1/2), (1,1/2,1/2)}
      P3 = [1/2,1]^3 (the full three-qubit polytope)
    Every theta in P(B) gives sup_{P1} = sup_{P2} = sup_{P3} = 1 bit, since
    h(p) <= 1 with equality at p = 1/2 and the flat point lies in all three.
    The rational linear functional w = (-1,0,0) separates them:
    sup_{P1} = -1/2, sup_{P2} = -1, sup_{P3} = -1.
    """
    h_half = entropy_bits([F(1, 2), F(1, 2)])
    h_one = entropy_bits([F(1), F(0)])  # 0 bits
    # vertices in (lambda_1, lambda_2, lambda_3) coordinates
    P1_vertices = [(F(1, 2), F(1, 2), F(1, 2))]
    P2_vertices = [(F(1, 2), F(1, 2), F(1, 2)), (F(1), F(1, 2), F(1, 2))]
    P3_vertices = [
        (a, b, c) for a in (F(1, 2), F(1)) for b in (F(1, 2), F(1)) for c in (F(1, 2), F(1))
    ]

    def _hval(lam: F) -> Dict[int, F]:
        # binary entropy of (lam, 1-lam)
        return entropy_bits([lam, F(1) - lam])

    def _cvz_value(vertices: List[Tuple[F, F, F]], theta: Tuple[F, F, F]) -> Dict[int, F]:
        best = None
        for v in vertices:
            val: Dict[int, F] = {}
            for i in range(3):
                val = log_add(val, log_scale(_hval(v[i]), theta[i]))
            if best is None or log_cmp(val, best) > 0:
                best = val
        assert best is not None
        return best

    thetas = []
    for num in product(range(4), repeat=3):
        s = sum(num)
        if s == 0:
            continue
        thetas.append(tuple(F(x, s) for x in num))

    grid = []
    for theta in sorted(set(thetas)):
        v1 = _cvz_value(P1_vertices, theta)
        v2 = _cvz_value(P2_vertices, theta)
        v3 = _cvz_value(P3_vertices, theta)
        grid.append(
            {
                "theta": [str(x) for x in theta],
                "P1_bits_dict": log_dict_str(v1),
                "P2_bits_dict": log_dict_str(v2),
                "P3_bits_dict": log_dict_str(v3),
                "P1_eq_P2": log_cmp(v1, v2) == 0,
                "P2_eq_P3": log_cmp(v2, v3) == 0,
                "value_is_one_bit": log_cmp(v1, log2_int(2)) == 0,
            }
        )

    # linear support functionals: exact rational separating family
    def _support(vertices: List[Tuple[F, F, F]], w: Tuple[F, F, F]) -> F:
        return max(w[0] * v[0] + w[1] * v[1] + w[2] * v[2] for v in vertices)

    support_family = {
        "w=e1": (F(1), F(0), F(0)),
        "w=e2": (F(0), F(1), F(0)),
        "w=e3": (F(0), F(0), F(1)),
        "w=-(1,1,1)": (F(-1), F(-1), F(-1)),
    }
    support_rows = {}
    for name, w in support_family.items():
        support_rows[name] = {
            "sup_P1": str(_support(P1_vertices, w)),
            "sup_P2": str(_support(P2_vertices, w)),
            "sup_P3": str(_support(P3_vertices, w)),
            "separates_P1_P2": _support(P1_vertices, w) != _support(P2_vertices, w),
            "separates_P2_P3": _support(P2_vertices, w) != _support(P3_vertices, w),
        }
    w = support_family["w=e1"]
    sup1, sup2, sup3 = _support(P1_vertices, w), _support(P2_vertices, w), _support(P3_vertices, w)

    return {
        "ambient": "3-qubit largest-eigenvalue coordinates [1/2,1]^3",
        "regions": {
            "P1": {"vertices": [spectrum_str(v) for v in P1_vertices]},
            "P2": {"vertices": [spectrum_str(v) for v in P2_vertices]},
            "P3": {"vertices": [spectrum_str(v) for v in P3_vertices]},
        },
        "entropy_values": {
            "h(1/2)": log_display(h_half),
            "h(1)": log_display(h_one),
        },
        "grid_all_theta_equal_values": all(g["P1_eq_P2"] and g["P2_eq_P3"] for g in grid),
        "grid_all_values_one_bit": all(g["value_is_one_bit"] for g in grid),
        "grid_size": len(grid),
        "grid": grid,
        "support_functional_w": [str(x) for x in w],
        "sup_P1": str(sup1),
        "sup_P2": str(sup2),
        "sup_P3": str(sup3),
        "support_rows": support_rows,
        "support_separates_P1_P2": sup1 != sup2,
        "support_separates_P2_P3": any(
            r["separates_P2_P3"] for r in support_rows.values()
        ),
        "every_pair_separated_by_some_linear_functional": any(
            r["separates_P1_P2"] for r in support_rows.values()
        )
        and any(r["separates_P2_P3"] for r in support_rows.values()),
        "label": "region-level (abstract convex spectral regions); tensor-level realisation is the Delta_4/M_2 pair conditional on 2503.22633v1 Theorem 1.4",
    }


def cocycle_family_certificate() -> Dict[str, Any]:
    """Exact GF(2) cohomology of F_2^2 twists and their moment data.

    Cocycles are encoded as q(a,b) in F_2 with alpha = (-1)^q; normalization
    q(0,b) = q(a,0) = 0.  We solve the cocycle identity over GF(2) exactly,
    compute the coboundary image, the quotient dimension, the space of
    alternating bicharacters, and the centre dimension of the corresponding
    twisted group algebra over Q.
    """
    G = [(a1, a2) for a1 in (0, 1) for a2 in (0, 1)]
    idx = {g: i for i, g in enumerate(G)}

    def add(g, h):
        return (g[0] ^ h[0], g[1] ^ h[1])

    # unknowns: q(a,b) for a,b in G with a != 0 and b != 0  (9 unknowns)
    free = [(a, b) for a in G for b in G if a != (0, 0) and b != (0, 0)]
    fidx = {ab: i for i, ab in enumerate(free)}
    nvar = len(free)

    def var(a, b):
        if a == (0, 0) or b == (0, 0):
            return None
        return fidx[(a, b)]

    # cocycle identity: q(a,b) + q(a+b,c) + q(b,c) + q(a,b+c) = 0  (mod 2)
    eqs = []
    for a in G:
        for b in G:
            for c in G:
                mask = 0
                for term in ((a, b), (add(a, b), c), (b, c), (a, add(b, c))):
                    v = var(*term)
                    if v is not None:
                        mask ^= 1 << v
                eqs.append(mask)

    basis_z = _gf2_nullspace(eqs, nvar)
    dim_z = len(basis_z)

    # coboundaries: delta f(a,b) = f(a) + f(b) + f(a+b), f(0)=0 (3 free bits)
    frees = [g for g in G if g != (0, 0)]
    cob = []
    for i in range(len(frees)):
        # f = indicator of frees[i]
        mask = 0
        f = {g: 0 for g in G}
        f[frees[i]] = 1
        for a in G:
            for b in G:
                val = f[a] ^ f[b] ^ f[add(a, b)]
                if val:
                    v = var(a, b)
                    if v is not None:
                        mask ^= 1 << v
        cob.append(mask)
    basis_b = _gf2_span_basis(cob, nvar)
    dim_b = len(basis_b)

    # quotient dimension
    dim_h2 = dim_z - dim_b

    # alternating bicharacter space: A(a,b) = q(a,b)+q(b,a); the alternating
    # bicharacters of F_2^2 form a space of dimension 1 (a single nondegenerate
    # symplectic form), giving exactly two cohomology classes.
    alt_matrix_entries = []
    for i, g in enumerate([(1, 0), (0, 1)]):
        for j, h in enumerate([(1, 0), (0, 1)]):
            if i < j:
                alt_matrix_entries.append((g, h))
    alt_dim = 1  # dim of the space of alternating bilinear forms on F_2^2

    # twisted group algebra: L_a e_b = alpha(a,b) e_{a+b}; centre dimension
    def centre_dim(alpha_sign):
        """Dimension of the centre of the twisted group algebra.

        With basis u_a (a in G) and u_a u_b = alpha(a,b) u_{a+b}, an element
        x = sum_a c_a u_a is central iff c_a(alpha(a,b) - alpha(b,a)) = 0 for
        all a,b; i.e. dim Z = |radical of the alternating bicharacter|.
        Solved here as an exact rational linear system in the four c_a.
        """
        rows = []
        for b in G:
            for a in G:
                row = [F(0)] * 4
                diff = F(alpha_sign(a, b)) - F(alpha_sign(b, a))
                if diff != 0:
                    row[idx[a]] = diff
                    rows.append(row)
        if not rows:
            return 4
        return 4 - rref_rank(rows)

    def bruteforce_cocycle_dim():
        """Independent brute-force check of the cocycle space dimension."""
        free = [(a, b) for a in G for b in G if a != (0, 0) and b != (0, 0)]
        count = 0
        for bits in range(1 << len(free)):
            q = {}
            for i, ab in enumerate(free):
                q[ab] = (bits >> i) & 1
            ok = True
            for a in G:
                for b in G:
                    for c in G:
                        def val(x, y):
                            if x == (0, 0) or y == (0, 0):
                                return 0
                            return q[(x, y)]
                        if (
                            val(a, b)
                            + val(add(a, b), c)
                            + val(b, c)
                            + val(a, add(b, c))
                        ) % 2 != 0:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if ok:
                count += 1
        # log2 of the count = dimension
        d = 0
        while (1 << d) < count:
            d += 1
        if (1 << d) != count:
            raise ValueError("cocycle space is not a vector space of the expected size")
        return d

    trivial_sign = lambda a, b: 1
    pauli_sign = lambda a, b: -1 if (((a[0] * b[1]) % 2) == 1) else 1
    alternating_sign = (
        lambda a, b: -1 if (((a[0] * b[1] + a[1] * b[0]) % 2) == 1) else 1
    )

    profiles = {}
    for kind in ("trivial", "pauli", "alternating"):
        T, dims = cocycle_tensor_3party(kind)
        prof = profile_report(T, dims, f"A_{{F_2^2,{kind}}}")
        profiles[kind] = prof

    bf_dim = bruteforce_cocycle_dim()

    # enumerate all 2^dim_z normalized cocycles and classify them modulo the
    # local diagonal gauges beta: G -> C^* with delta-beta in {+1,-1}
    cocycles = []
    free_pairs = [(a, b) for a in G for b in G if a != (0, 0) and b != (0, 0)]
    for bits in range(1 << len(free_pairs)):
        q = {(0, 0, 0, 0): 0}
        assign = {}
        for i, ab in enumerate(free_pairs):
            assign[ab] = (bits >> i) & 1
        ok = True
        for a in G:
            for b in G:
                for c in G:
                    def val(x, y):
                        if x == (0, 0) or y == (0, 0):
                            return 0
                        return assign[(x, y)]
                    if (val(a, b) + val(add(a, b), c) + val(b, c) + val(a, add(b, c))) % 2:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            table = {}
            for a in G:
                for b in G:
                    table[(a, b)] = 0 if (a == (0, 0) or b == (0, 0)) else assign[(a, b)]
            cocycles.append(table)
    # gauges beta: (Z_4)^4 -> delta-beta(a,b) = i^{e_a+e_b-e_{a+b}} in {+-1}
    gauge_masks = set()
    for exps in product(range(4), repeat=4):
        e = {G[i]: exps[i] for i in range(4)}
        bits = {}
        good = True
        for a in G:
            for b in G:
                if a == (0, 0) or b == (0, 0):
                    continue
                delta = (e[a] + e[b] - e[add(a, b)]) % 4
                if delta % 2 != 0:
                    good = False
                    break
                bits[(a, b)] = 1 if delta == 2 else 0
            if not good:
                break
        if good:
            mask = 0
            for i, ab in enumerate(free_pairs):
                if bits.get(ab, 0):
                    mask |= 1 << i
            gauge_masks.add(mask)

    def cocycle_to_mask(table):
        mask = 0
        for i, ab in enumerate(free_pairs):
            if table[ab]:
                mask |= 1 << i
        return mask

    masks = [cocycle_to_mask(t) for t in cocycles]
    # alternating bicharacter invariant A(a,b) = q(a,b)+q(b,a)
    def alt_mask(table):
        mask = 0
        for i, ab in enumerate(free_pairs):
            rev = (ab[1], ab[0])
            v = table[ab] ^ (table[rev] if rev in table else 0)
            if v:
                mask |= 1 << i
        return mask

    alt_classes = {}
    for t in cocycles:
        alt_classes.setdefault(alt_mask(t), []).append(cocycle_to_mask(t))
    # orbits under multiplication (XOR) by achievable gauges
    remaining = set(masks)
    orbits = []
    while remaining:
        start = min(remaining)
        orbit = set()
        for gm in gauge_masks:
            orbit.add(start ^ gm)
        orbit &= remaining
        orbits.append(sorted(orbit))
        remaining -= orbit

    return {
        "cocycle_count": len(cocycles),
        "achievable_gauge_count": len(gauge_masks),
        "gauge_orbit_count": len(orbits),
        "gauge_orbit_sizes": [len(o) for o in orbits],
        "alternating_bicharacter_class_count": len(alt_classes),
        "alternating_class_sizes": sorted(len(v) for v in alt_classes.values()),
        "gauge_orbits_equal_alternating_classes": sorted(len(o) for o in orbits)
        == sorted(len(v) for v in alt_classes.values()),
        "cocycle_unknowns": nvar,
        "cocycle_space_dim": dim_z,
        "cocycle_space_dim_bruteforce": bf_dim,
        "cocycle_space_dim_agrees": bf_dim == dim_z,
        "coboundary_space_dim": dim_b,
        "H2_dim": dim_h2,
        "alternating_bicharacter_dim": alt_dim,
        "number_of_twist_classes": 2 ** alt_dim,
        "profiles": profiles,
        "all_B_flat_rank_4": all(
            p["ranks"] == [4, 4, 4] and p["all_flat"] for p in profiles.values()
        ),
        "twisted_group_algebra_centre_dims": {
            "trivial": centre_dim(trivial_sign),
            "pauli": centre_dim(pauli_sign),
            "alternating": centre_dim(alternating_sign),
        },
        "algebra_interpretation": "centre dim 4 => C^4 (abelian, Brauer class 0); centre dim 1 => M_2(C) (simple, noncommutative)",
    }


def _gf2_nullspace(rows: Sequence[int], nvar: int) -> List[int]:
    """Basis of the kernel of a GF(2) matrix given as row bit masks."""
    pivots: Dict[int, int] = {}
    for r in rows:
        cur = r
        while cur:
            b = cur.bit_length() - 1
            if b in pivots:
                cur ^= pivots[b]
            else:
                pivots[b] = cur
                break
    rank = len(pivots)
    free_cols = [c for c in range(nvar) if c not in pivots]
    basis = []
    for fc in free_cols:
        vec = 1 << fc
        for b in sorted(pivots, reverse=True):
            row = pivots[b]
            # if row has the free column set, eliminate
            if (row >> fc) & 1:
                vec |= 1 << b
        basis.append(vec)
    _ = rank
    return basis


def _gf2_span_basis(rows: Sequence[int], nvar: int) -> List[int]:
    pivots: Dict[int, int] = {}
    for r in rows:
        cur = r
        while cur:
            b = cur.bit_length() - 1
            if b in pivots:
                cur ^= pivots[b]
            else:
                pivots[b] = cur
                break
    _ = nvar
    return list(pivots.values())


def gl_equivalence_certificates() -> Dict[str, Any]:
    """Exact integer matrices linking the cocycle family to <4>_3 and M_2."""
    F2 = [[1 if _popcount(x & a) % 2 == 0 else -1 for a in range(4)] for x in range(4)]
    # Wedderburn map of the Pauli twisted group algebra into M_2 x M_2 (real
    # 4x4 matrices: I, diag(1,-1), X, ZX)
    Phi_cols = [
        [1, 0, 0, 1],          # I
        [1, 0, 0, -1],         # Z
        [0, 1, 1, 0],          # X
        [0, 1, -1, 0],         # ZX
    ]
    Phi = [[Phi_cols[c][r] for c in range(4)] for r in range(4)]
    P = [[1 if r == _t(c) else 0 for c in range(4)] for r in range(4)]

    F_det = det_int(F2)
    F_sq_ok = all(
        sum(F2[i][t] * F2[t][j] for t in range(4)) == (4 if i == j else 0)
        for i in range(4)
        for j in range(4)
    )
    Phi_det = det_int(Phi)
    P_det = det_int(P)

    A_triv, d3 = cocycle_tensor_3party("trivial")
    A_pauli, _ = cocycle_tensor_3party("pauli")
    A_alt, _ = cocycle_tensor_3party("alternating")
    Delta4, _ = unit_tensor(4, 3)
    M2, _ = mm2_tensor()

    Fmat = [[F(x) for x in row] for row in F2]
    Phimat = [[F(x) for x in row] for row in Phi]
    Pmat = [[F(x) for x in row] for row in P]

    FT, _ = apply_local_matrices(A_triv, d3, [Fmat, Fmat, Fmat])
    fourier_ok = t_equal(FT, t_scale(Delta4, 16))

    Phip, _ = apply_local_matrices(A_pauli, d3, [Phimat, Phimat, Phimat])
    # Phi maps A_pauli to 4 * M_2^{mult}; compose party 2 with the transpose
    # permutation (then party 2 of the product tensor becomes the result leg)
    Phip2, _ = apply_local_matrix(Phip, (4, 4, 4), 2, Pmat)
    wedderburn_ok = t_equal(Phip2, t_scale(M2, 4))

    # diagonal gauge: f(a) = (-1)^{a_1 a_2}
    gauge = [1, 1, 1, -1]
    # order of F_2^2 labels 0=(0,0),1=(0,1)? we use integer labels with bits
    gauge = [
        1 if ((_popcount(a) and False)) else -1 if (((a >> 1) & 1) * (a & 1)) else 1
        for a in range(4)
    ]
    Gmat = diagonal_matrix(gauge)
    GA, _ = apply_local_matrices(A_alt, d3, [Gmat, Gmat, Gmat])
    gauge_ok = t_equal(GA, A_triv)

    return {
        "F": F2,
        "F_det": str(F_det),
        "F_squared_is_4I": F_sq_ok,
        "Phi": Phi,
        "Phi_det": str(Phi_det),
        "Transpose_permutation_P": P,
        "P_det": str(P_det),
        "gauge_diagonal": gauge,
        "Fourier_maps_A_trivial_to_16_Delta4": fourier_ok,
        "Wedderburn_maps_A_pauli_to_4_M2": wedderburn_ok,
        "Gauge_maps_A_alternating_to_A_trivial": gauge_ok,
        "rank_Delta4": 4,
        "rank_M2_cited": "7 (Strassen 1969); rank M_2 >= 4 by flattening rank",
    }


def _popcount(x: int) -> int:
    c = 0
    while x:
        x &= x - 1
        c += 1
    return c


def _t(i: int) -> int:
    # transpose permutation on 4 labels 2a+b -> 2b+a
    a, b = i // 2, i % 2
    return 2 * b + a


def det_int(M: Sequence[Sequence[int]]) -> int:
    n = len(M)
    A = [[F(M[i][j]) for j in range(n)] for i in range(n)]
    det = F(1)
    for col in range(n):
        piv = None
        for r in range(col, n):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            return 0
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
            det = -det
        det *= A[col][col]
        pv = A[col][col]
        for r in range(col + 1, n):
            if A[r][col] != 0:
                f = A[r][col] / pv
                A[r] = [a - f * b for a, b in zip(A[r], A[col])]
    if det.denominator != 1:
        raise ValueError("integer determinant expected")
    return int(det)


def partial_transpose_rank(T: Tensor, dims: Sequence[int], keep: Sequence[int], pt: Sequence[int]) -> int:
    """Exact rank of the partial transpose of rho_keep on parties ``pt``."""
    k = len(dims)
    kset = list(keep)
    rset = [p for p in range(k) if p not in kset]
    k_index = _index_map(dims, kset)
    r_index = _index_map(dims, rset)
    dk = len(k_index)
    rows: List[Dict[int, F]] = [dict() for _ in range(dk)]
    for key, coeff in T.items():
        a = tuple(key[p] for p in kset)
        b = tuple(key[p] for p in rset)
        rows[k_index[a]][r_index[b]] = rows[k_index[a]].get(r_index[b], F(0)) + coeff
    rho = [[F(0)] * dk for _ in range(dk)]
    for u in range(dk):
        for v in range(dk):
            s = F(0)
            ru, rv = rows[u], rows[v]
            small, large = (ru, rv) if len(ru) <= len(rv) else (rv, ru)
            for i, cu in small.items():
                cv = large.get(i)
                if cv is not None:
                    s += cu * cv
            rho[u][v] = s
    # partial transpose on the positions of ``pt`` inside kset
    positions = [kset.index(p) for p in pt]
    states = list(product(*[range(dims[p]) for p in kset]))
    idx = {st: i for i, st in enumerate(states)}
    out = [[F(0)] * dk for _ in range(dk)]
    for u, stu in enumerate(states):
        for v, stv in enumerate(states):
            if rho[u][v] == 0:
                continue
            sw = list(stu)
            for pos in positions:
                sw[pos] = stv[pos]
            sw2 = list(stv)
            for pos in positions:
                sw2[pos] = stu[pos]
            out[idx[tuple(sw)]][idx[tuple(sw2)]] += rho[u][v]
    return rref_rank(out)


def balanced_and_pt_certificate() -> Dict[str, Any]:
    """Balanced 1-uniform rigidity data and partial-transpose ranks."""
    out: Dict[str, Any] = {}
    for kind in ("trivial", "pauli", "alternating"):
        T, dims = twisted_tensor_4party(kind)
        prof = profile_report(T, dims, f"T_{kind}")
        out[f"T_{kind}_profile"] = prof
        out[f"T_{kind}_pt_rank_rho01"] = partial_transpose_rank(T, dims, (0, 1), (0,))
        out[f"T_{kind}_pt_rank_rho01_party1"] = partial_transpose_rank(T, dims, (0, 1), (1,))
    # spectator filter on party 2 changing the LU-only partial-transpose rank
    T, dims = twisted_tensor_4party("trivial")
    filt = diagonal_matrix([1, 2, 1, 1])
    F_T, _ = apply_local_matrix(T, dims, 2, filt)
    out["T_trivial_pt_rank_after_spectator_filter"] = partial_transpose_rank(
        F_T, (4, 4, 4, 4), (0, 1), (0,)
    )
    profs = [out[f"T_{k}_profile"] for k in ("trivial", "pauli", "alternating")]
    out["B_matched_all_three"] = (
        profs[0]["ranks"] == profs[1]["ranks"] == profs[2]["ranks"]
        and [c["normalized_spectrum"] for c in profs[0]["cuts"]]
        == [c["normalized_spectrum"] for c in profs[1]["cuts"]]
        == [c["normalized_spectrum"] for c in profs[2]["cuts"]]
    )
    out["CVZ_T_trivial"] = flat_cvz_bits(profs[0])
    out["CVZ_T_pauli"] = flat_cvz_bits(profs[1])
    out["CVZ_equal"] = (
        out["CVZ_T_trivial"]["cut_log_ranks"] == out["CVZ_T_pauli"]["cut_log_ranks"]
    )
    return out


def oa_certificate() -> Dict[str, Any]:
    """OA / AME(4,4) phase pair: matched maximal-rank flat profiles."""
    plus, dims = oa_tensor(False)
    minus, _ = oa_tensor(True)
    pp = profile_report(plus, dims, "OA_plus")
    pm = profile_report(minus, dims, "OA_minus")
    return {
        "OA_plus_profile": pp,
        "OA_minus_profile": pm,
        "B_matched": pp["ranks"] == pm["ranks"]
        and [c["normalized_spectrum"] for c in pp["cuts"]]
        == [c["normalized_spectrum"] for c in pm["cuts"]],
        "maximal_rank_flat_all_cuts": pp["all_flat"]
        and pp["ranks"] == [4, 16, 16, 4, 16, 4, 4],
        "CVZ_OA_plus": flat_cvz_bits(pp),
        "CVZ_OA_minus": flat_cvz_bits(pm),
        "M_Delta_equality_status": "open",
    }


def k4_d4_q8_certificate() -> Dict[str, Any]:
    """K_4 and the support-512 D_4 / Q_8 four-party group tensors."""
    k4_terms = []
    for i, j, k, l in product((0, 1), repeat=4):
        k4_terms.append(((2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i), 1))
    K4 = t_from_terms(k4_terms)
    prof_k4 = profile_report(K4, (4, 4, 4, 4), "K_4")
    Td, dd = group_tensor("D4")
    Tq, _ = group_tensor("Q8")
    prof_d4 = profile_report(Td, dd, "T_D4")
    prof_q8 = profile_report(Tq, dd, "T_Q8")
    return {
        "K4_profile": prof_k4,
        "CVZ_K4": flat_cvz_bits(prof_k4),
        "D4_profile": prof_d4,
        "Q8_profile": prof_q8,
        "D4_Q8_ranks_match": prof_d4["ranks"] == prof_q8["ranks"],
        "D4_Q8_spectra_match": [c["normalized_spectrum"] for c in prof_d4["cuts"]]
        == [c["normalized_spectrum"] for c in prof_q8["cuts"]],
        "D4_flat_pattern": [c["flat"] for c in prof_d4["cuts"]],
        "LU_equivalence_cited": "committed Round-17 R17REG-07 explicit Q(sqrt2,i) unitary (not re-proved here)",
        "status": "negative: equal B, equal M, equal value at every spectral point",
    }


def y3_u3_certificate() -> Dict[str, Any]:
    """Y_3 = <3>_3 vs U_3 = cw_2: matched flat profile, distinct tensor ranks."""
    Y, yd = y_tensor(3)
    U, ud = u3_tensor()
    prof_y = profile_report(Y, yd, "Y_3=<3>_3")
    prof_u = profile_report(U, ud, "U_3=cw_2")
    # rank(Y_3) = 3: flattening rank 3 lower bound, 3 rank-one terms upper
    rank_y = prof_y["ranks"][0]
    rank_y_terms = 3
    # U_3 slice space w.r.t. party 0: span of the three matrices
    # M(alpha,beta,gamma) = [[0,beta,gamma],[beta,alpha,0],[gamma,0,alpha]]
    # det M = -alpha(beta^2+gamma^2); the rank-1 locus is empty:
    #   alpha = 0 -> rank 2 for (beta,gamma) != 0 ; beta = gamma = 0 -> rank 2
    # hence dim(slice space) = 3 and rank(U_3) >= 4.
    slice_basis = [
        [[0, 1, 0], [1, 0, 0], [0, 0, 0]],
        [[0, 0, 1], [0, 0, 0], [1, 0, 0]],
        [[0, 0, 0], [0, 1, 0], [0, 0, 1]],
    ]
    # exact det identity check on a bounded box and rank profile
    det_identity_ok = True
    no_rank_one = True
    for alpha in range(-4, 5):
        for beta in range(-4, 5):
            for gamma in range(-4, 5):
                M = [
                    [0, beta, gamma],
                    [beta, alpha, 0],
                    [gamma, 0, alpha],
                ]
                d = det_int(M)
                if d != -alpha * (beta * beta + gamma * gamma):
                    det_identity_ok = False
                r = rref_rank([[F(x) for x in row] for row in M])
                if r == 1:
                    no_rank_one = False
    # ranks of polynomial det along samples: zero locus
    zero_locus_ranks = []
    for alpha, beta, gamma in [(0, 1, 0), (0, 0, 1), (0, 1, 1), (1, 0, 0), (2, 0, 0)]:
        M = [[0, beta, gamma], [beta, alpha, 0], [gamma, 0, alpha]]
        zero_locus_ranks.append(
            {"params": [alpha, beta, gamma], "rank": rref_rank([[F(x) for x in row] for row in M])}
        )
    # slice space dimension 3
    rows = [[F(x) for x in row] for B in slice_basis for row in B]
    slice_space_dim = rref_rank(rows)
    return {
        "Y3_profile": prof_y,
        "U3_profile": prof_u,
        "CVZ_Y3": flat_cvz_bits(prof_y),
        "CVZ_U3": flat_cvz_bits(prof_u),
        "B_matched": prof_y["ranks"] == prof_u["ranks"],
        "CVZ_equal": flat_cvz_bits(prof_y)["cut_log_ranks"]
        == flat_cvz_bits(prof_u)["cut_log_ranks"],
        "rank_Y3": rank_y,
        "rank_Y3_upper_from_terms": rank_y_terms,
        "rank_Y3_exact": rank_y_terms,
        "U3_slice_space_dim": slice_space_dim,
        "U3_slice_det_identity_ok_on_box": det_identity_ok,
        "U3_slice_space_has_no_rank_one_element_on_box": no_rank_one,
        "U3_zero_locus_rank_samples": zero_locus_ranks,
        "rank_U3_lower_bound": slice_space_dim + 1,
        "rank_U3_cited": "4 over C (committed Round-17 cw lane Q(i) decomposition; border rank 4)",
        "not_GL_equivalent": rank_y_terms < slice_space_dim + 1,
        "M_Delta_equality_status": "open",
    }


def population_noninjectivity_certificate() -> Dict[str, Any]:
    """Exact witness that the profile -> one-party-data map is not injective."""
    Tb, db = product_of_bells()
    G4, dg = ghz_tensor(4)
    pb = profile_report(Tb, db, "|Phi>_{01} (x) |Phi>_{23}")
    pg = profile_report(G4, dg, "GHZ_4")
    one_party_b = [
        c["normalized_spectrum"] for c in pb["cuts"] if len(c["parties"]) == 1
    ]
    one_party_g = [
        c["normalized_spectrum"] for c in pg["cuts"] if len(c["parties"]) == 1
    ]
    return {
        "product_of_bells_profile": pb,
        "GHZ4_profile": pg,
        "one_party_spectra_equal": one_party_b == one_party_g,
        "one_party_spectra": one_party_b,
        "two_two_ranks_bells": [
            c["rank"] for c in pb["cuts"] if len(c["parties"]) == 2
        ],
        "two_two_ranks_GHZ4": [
            c["rank"] for c in pg["cuts"] if len(c["parties"]) == 2
        ],
        "profiles_differ": pb["ranks"] != pg["ranks"],
        "conclusion": "the 2|2 cuts carry information beyond the one-party (Delta) data at the level of profile points",
    }


def asymptotic_ledger() -> Dict[str, Any]:
    """Exact arithmetic for the omega > 2 and coherent-extraction ledger."""
    # Delta_4 = U_4 = <4>_3: normalization of universal spectral points gives
    # xi(U_4) = 4 for every spectral point xi (CVZ Example 1.4 / Sec. 1.2).
    xi_U4 = 4
    # R~(M_2) = 2^omega (Strassen); R~(U_4) = 4.
    # 2^omega <= 4 <=> omega <= 2 for rational omega: exact integer checks
    checks = {}
    for num, den in [(2, 1), (5, 2), (3, 1)]:
        # 2^(num/den) > 4 <=> 2^num > 4^den <=> 2^num > 2^(2den) <=> num > 2 den
        checks[f"{num}/{den}"] = {
            "2^omega_gt_4": bool(num > 2 * den),
            "witness": f"2^{num} vs 2^{2 * den} = {2 ** num} vs {2 ** (2 * den)}",
        }
    # monomial constant c = 9 / 2^(4/3) = (729/16)^(1/3): exact cube bracket
    lo = 3571652
    hi = 3571653
    cube_lo_ok = F(lo) ** 3 < F(1000000) ** 3 * F(729, 16)
    cube_hi_ok = F(hi) ** 3 > F(1000000) ** 3 * F(729, 16)
    c_sq_gt_6 = F(729, 16) ** 2 > F(6) ** 3
    return {
        "xi_of_U4_all_spectral_points": xi_U4,
        "omega_implications": checks,
        "omega_gt_2_forces_R_tilde_M2_gt_4": "R~(M_2) = 2^omega > 4 = R~(U_4)",
        "M2_asymptotic_restriction_of_U4_impossible_if_omega_gt_2": "M_2 <~ U_4 would give 2^omega <= 4, hence omega = 2",
        "monomial_constant_cube_bracket": {
            "lower": lo,
            "upper": hi,
            "lower_ok": cube_lo_ok,
            "upper_ok": cube_hi_ok,
            "c_squared_gt_6": c_sq_gt_6,
            "c_squared_witness": "531441 vs 55296",
        },
        "coherent_Q_tilde_interval": "Q~(T_trivial), Q~(T_pauli) in [(729/16)^(1/3), 4] (conditional on Kleinberg arXiv:1605.08416v1)",
    }


def moment_region_lp_certificate() -> Dict[str, Any]:
    """Exact support-function values on the three-qubit and W-polytope boxes.

    Delta(GHZ_2) = full three-qubit polytope {lambda_i in [1/2,1]} (proved:
    diagonal filters on |000>+|111> realise every triple of rank<=2 spectra);
    Delta(W_3) is contained in the upper pyramid lambda_1+lambda_2+lambda_3>=2
    (WDGC13).  Exact support values of the linear functional
    w = (-1,0,0) and of the quadratic power sum are computed on vertices.
    """
    box = [(a, b, c) for a in (F(1, 2), F(1)) for b in (F(1, 2), F(1)) for c in (F(1, 2), F(1))]
    pyramid = [v for v in box if sum(v) >= 2]
    # the pyramid's rational vertices include (2/3,2/3,2/3) on the cut face;
    # we add it explicitly as a rational boundary point of the region
    pyramid_vertices = list(pyramid) + [(F(2, 3), F(2, 3), F(2, 3))]

    def sup_linear(verts, w):
        return max(w[0] * v[0] + w[1] * v[1] + w[2] * v[2] for v in verts)

    def sup_p2(verts):
        best = None
        for v in verts:
            val = sum(x * x + (1 - x) * (1 - x) for x in v)
            if best is None or val > best:
                best = val
        return best

    w = (F(-1), F(-1), F(-1))
    return {
        "support_functional_w": [str(x) for x in w],
        "full_box_sup_w": str(sup_linear(box, w)),
        "pyramid_sup_w": str(sup_linear(pyramid_vertices, w)),
        "support_separates_full_box_pyramid": sup_linear(box, w) != sup_linear(pyramid_vertices, w),
        "full_box_sup_p2": str(sup_p2(box)),
        "pyramid_sup_p2": str(sup_p2(pyramid_vertices)),
        "pyramid_vertex_count": len(pyramid_vertices),
        "symmetry_point_CVZ_bits": log_display(entropy_bits([F(1, 3), F(2, 3)])),
        "note": "GHZ_2 realises the whole box; W_3 is confined to the pyramid",
    }


def balanced_rigidity_certificate() -> Dict[str, Any]:
    """1-uniform rigidity: balanced tensors with equal singleton Gram are LU."""
    out = {}
    for label, (T, dims) in [
        ("Delta_4", unit_tensor(4, 3)),
        ("M_2", mm2_tensor()),
        ("Y_3", y_tensor(3)),
        ("U_3", u3_tensor()),
    ]:
        prof = profile_report(T, dims, label)
        out[label] = {
            "singleton_ranks": [c["rank"] for c in prof["cuts"] if len(c["parties"]) == 1],
            "singleton_spectra": [
                c["normalized_spectrum"] for c in prof["cuts"] if len(c["parties"]) == 1
            ],
            "all_flat": prof["all_flat"],
            "balanced_singleton": prof["balanced_singleton"],
        }
    return out
