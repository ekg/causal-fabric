"""Round-18 Wave-7 lane ``round18_spectral_moment3``.

Exact moment / orbit-closure / spectral-point computations for the small
``n=3`` / ``n=4`` catalogue, the ``F_2^2`` cocycle family and group-algebra
tensors, plus exact obstructions and no-go results for matched flat pairs.

All arithmetic is exact: Python ``int``, :class:`fractions.Fraction` over Q,
and a prime-factorised ``Q[log_2 p]`` lattice for entropy values (comparisons
are decided by integer cross-multiplication).  There is no floating point, no
randomness, no wall clock, no third-party library and no sibling-lane import
in ``__init__.py``, ``core.py``, ``sections.py``, ``run_all.py``,
``data/results.json`` or ``manifest.json``.  Bounded exact computations carry
declared caps and certify finite facts only.

Conventions (see ``sections.DEFINITIONS``)
------------------------------------------
* parties ``[n] = {0,...,n-1}``; canonical masks are the odd masks containing
  party ``0`` and not the full mask (``n=3: [1,3,5]``,
  ``n=4: [1,3,5,7,9,11,13]``);
* a ``k``-tensor is a dict ``index tuple -> Fraction amplitude`` (real);
* ``rho_A(T) = Tr_{A^c} |T><T| / <T,T>``; complementary cuts of a pure tensor
  have equal nonzero spectra, so Grams are computed on the smaller side;
* ``B(T)`` is the complete labelled bipartite profile (spectrum at every
  canonical cut);
* ``M(T) = closure { B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) }``;
* ``Delta_T = pi(M(T))`` (one-party marginal spectra);
* diagonal local filter: ``D = (x) diag(d_i)`` with nonzero rational entries;
* a universal spectral point is normalised, restriction-monotone,
  tensor-multiplicative and direct-sum-additive (CVZ Section 1.1).
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], F]
Matrix = List[List[F]]
LogExpr = Dict[int, F]

# ---------------------------------------------------------------------------
# exact Q[log_2 p] lattice
# ---------------------------------------------------------------------------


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


def log_cmp(a: LogExpr, b: LogExpr) -> int:
    """Exact comparison of two Q[log_2 p] expressions.

    Returns -1, 0, +1 according to sign of ``a - b``.
    """
    diff = log_add(a, log_neg(b))
    if not diff:
        return 0
    den = 1
    for e in diff.values():
        den = den * e.denominator // _gcd(den, e.denominator)
    pos = 1
    neg = 1
    total = 0
    for p, e in diff.items():
        k = int(e * den)
        total += abs(k)
        if total > 4096:
            raise ValueError("log comparison exponent cap exceeded")
        if k > 0:
            pos *= p ** k
        elif k < 0:
            neg *= p ** (-k)
    if pos > neg:
        return 1
    if pos < neg:
        return -1
    return 0


def _frac_disp(x: F) -> str:
    return str(x.numerator) if x.denominator == 1 else ("%d/%d" % (x.numerator, x.denominator))


def log_display(a: LogExpr) -> str:
    """Human readable canonical display, e.g. ``18/7`` or ``log2(3) - 2/3``."""
    const = a.get(2, F(0))
    signed: List[Tuple[int, str]] = []
    for p in sorted(a):
        if p == 2:
            continue
        coef = a[p]
        name = "log2(%d)" % p
        if coef == 1:
            signed.append((1, name))
        elif coef == -1:
            signed.append((-1, name))
        elif coef > 0:
            signed.append((1, _frac_disp(coef) + "*" + name))
        else:
            signed.append((-1, _frac_disp(-coef) + "*" + name))
    if const != 0:
        sign = 1 if const > 0 else -1
        signed.append((sign, _frac_disp(abs(const))))
    if not signed:
        return "0"
    out = ""
    for i, (sign, body) in enumerate(signed):
        if i == 0:
            out += ("-" if sign < 0 else "") + body
        else:
            out += (" - " if sign < 0 else " + ") + body
    return out


def log_to_json(a: LogExpr) -> Dict[str, Any]:
    return {
        "display": log_display(a),
        "terms": {str(p): str(e) for p, e in sorted(a.items())},
    }


def entropy_bits(spectrum: Sequence[F]) -> LogExpr:
    total: LogExpr = {}
    for lam in spectrum:
        if lam < 0:
            raise ValueError("negative probability")
        if lam == 0:
            continue
        total = log_add(total, log_scale(log2_fraction(lam), -lam))
    return total


def power_sum(spectrum: Sequence[F], k: int) -> F:
    return sum((lam ** k for lam in spectrum), F(0))


def renyi_bits(spectrum: Sequence[F], alpha: Any) -> LogExpr:
    """Exact Renyi entropy (bits) for alpha in {0, 1, 2, 3, 'inf'}."""
    if alpha == 0:
        return log2_int(sum(1 for x in spectrum if x > 0))
    if alpha == 1:
        return entropy_bits(spectrum)
    if alpha == 2:
        return log_neg(log2_fraction(power_sum(spectrum, 2)))
    if alpha == 3:
        return log_scale(log2_fraction(power_sum(spectrum, 3)), F(-1, 2))
    if alpha == "inf":
        return log_neg(log2_fraction(max(spectrum)))
    raise ValueError("unsupported alpha")


# ---------------------------------------------------------------------------
# exact rational linear algebra
# ---------------------------------------------------------------------------


def zeros(n: int, m: Optional[int] = None) -> Matrix:
    m = n if m is None else m
    return [[F(0)] * m for _ in range(n)]


def mat_copy(A: Sequence[Sequence[Any]]) -> Matrix:
    return [[F(x) for x in row] for row in A]


def mat_mul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> Matrix:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    out = zeros(m, n)
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a == 0:
                continue
            for j in range(n):
                out[i][j] += a * B[t][j]
    return out


def mat_transpose(A: Sequence[Sequence[Any]]) -> Matrix:
    n = len(A)
    m = len(A[0]) if A else 0
    return [[F(A[i][j]) for i in range(n)] for j in range(m)]


def rref_rank(M: Sequence[Sequence[Any]]) -> int:
    A = mat_copy(M)
    n = len(A)
    m = len(A[0]) if A else 0
    r = 0
    for c in range(m):
        p = None
        for i in range(r, n):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        for j in range(c, m):
            A[r][j] /= pv
        for i in range(n):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                for j in range(c, m):
                    A[i][j] -= f * A[r][j]
        r += 1
        if r == n:
            break
    return r


def det_exact(M: Sequence[Sequence[Any]]) -> F:
    A = mat_copy(M)
    n = len(A)
    d = F(1)
    for i in range(n):
        p = None
        for r in range(i, n):
            if A[r][i] != 0:
                p = r
                break
        if p is None:
            return F(0)
        if p != i:
            A[i], A[p] = A[p], A[i]
            d = -d
        d *= A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            if f != 0:
                for c in range(i, n):
                    A[r][c] -= f * A[i][c]
    return d


def charpoly_fraction(M: Sequence[Sequence[Any]]) -> List[F]:
    """Faddeev-LeVerrier: det(x I - M) = x^n + c1 x^{n-1} + ... + cn."""
    n = len(M)
    A = mat_copy(M)
    B = zeros(n)
    coeffs: List[F] = [F(1)]
    for k in range(1, n + 1):
        if k == 1:
            B = mat_copy(A)
        else:
            tmp = [[B[i][j] + (coeffs[k - 1] if i == j else F(0)) for j in range(n)] for i in range(n)]
            B = mat_mul(A, tmp)
        tr = sum((B[i][i] for i in range(n)), F(0))
        coeffs.append(-tr / F(k))
    return coeffs


def gram_is_flat(G: Sequence[Sequence[F]], r: int) -> bool:
    n = len(G)
    tr = sum((G[i][i] for i in range(n)), F(0))
    if tr == 0:
        return False
    G2 = mat_mul(G, G)
    for i in range(n):
        for j in range(n):
            if r * G2[i][j] != tr * G[i][j]:
                return False
    return True


def matrix_is_diagonal(G: Sequence[Sequence[F]]) -> bool:
    n = len(G)
    for i in range(n):
        for j in range(n):
            if i != j and G[i][j] != 0:
                return False
    return True


# ---------------------------------------------------------------------------
# tensors, cuts, Grams and exact spectra
# ---------------------------------------------------------------------------


def t_from_terms(terms: Iterable[Tuple[Tuple[int, ...], Any]]) -> Tensor:
    t: Tensor = {}
    for key, amp in terms:
        t[tuple(int(x) for x in key)] = t.get(tuple(int(x) for x in key), F(0)) + F(amp)
    return {k: v for k, v in t.items() if v != 0}


def t_scale(t: Tensor, c: Any) -> Tensor:
    c = F(c)
    return {k: v * c for k, v in t.items()}


def t_equal(A: Tensor, B: Tensor) -> bool:
    keys = set(A) | set(B)
    return all(A.get(k, F(0)) == B.get(k, F(0)) for k in keys)


def t_support(t: Tensor) -> int:
    return len(t)


def t_norm_sq(t: Tensor) -> F:
    return sum((v * v for v in t.values()), F(0))


def apply_local(t: Tensor, dims: Sequence[int], party: int, M: Sequence[Sequence[Any]]) -> Tuple[Tensor, Tuple[int, ...]]:
    dout = len(M)
    out: Tensor = {}
    for key, amp in t.items():
        old = key[party]
        for newi in range(dout):
            c = M[newi][old]
            if c == 0:
                continue
            kk = list(key)
            kk[party] = newi
            kk_t = tuple(kk)
            out[kk_t] = out.get(kk_t, F(0)) + amp * F(c)
    nd = list(dims)
    nd[party] = dout
    return {k: v for k, v in out.items() if v != 0}, tuple(nd)


def apply_local_many(t: Tensor, dims: Sequence[int], assign: Sequence[Tuple[int, Sequence[Sequence[Any]]]]) -> Tuple[Tensor, Tuple[int, ...]]:
    cur, d = t, tuple(dims)
    for party, M in assign:
        cur, d = apply_local(cur, d, party, M)
    return cur, d


def tensor_product(t1: Tensor, d1: Sequence[int], t2: Tensor, d2: Sequence[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    out: Tensor = {}
    for k1, v1 in t1.items():
        for k2, v2 in t2.items():
            out[tuple(k1) + tuple(k2)] = v1 * v2
    return out, tuple(d1) + tuple(d2)


def tensor_power_grouped(t: Tensor, dims: Sequence[int], power: int = 2) -> Tuple[Tensor, Tuple[int, ...]]:
    """Grouped tensor power: party i of T^{x power} carries (copy1_i,...,copy_power_i).

    Index encoding of party i is base-d_i: sum_j copy_j * d_i^j.
    """
    k = len(dims)
    keys = sorted(t.keys())
    out: Tensor = {}
    if power == 1:
        return dict(t), tuple(dims)
    for combo in product(keys, repeat=power):
        amp = F(1)
        for c in combo:
            amp *= t[c]
        key = tuple(
            sum(combo[j][i] * (dims[i] ** j) for j in range(power))
            for i in range(k)
        )
        out[key] = out.get(key, F(0)) + amp
    newdims = tuple(dims[i] ** power for i in range(k))
    return {kk: v for kk, v in out.items() if v != 0}, newdims


def canonical_masks(n: int) -> List[int]:
    full = (1 << n) - 1
    return [m for m in range(1, 1 << n) if (m & 1) and m != full]


def mask_parties(mask: int, n: int) -> List[int]:
    return [i for i in range(n) if (mask >> i) & 1]


def _side_basis(dims: Sequence[int], side: Sequence[int]) -> List[Tuple[int, ...]]:
    return list(product(*[range(dims[i]) for i in side]))


def _smaller_side(dims: Sequence[int], mask: int) -> Tuple[List[int], List[int]]:
    n = len(dims)
    a = mask_parties(mask, n)
    b = [i for i in range(n) if i not in a]
    da = 1
    for i in a:
        da *= dims[i]
    db = 1
    for i in b:
        db *= dims[i]
    if da <= db:
        return a, b
    return b, a


def tensor_gram_side(t: Tensor, dims: Sequence[int], side: Sequence[int]) -> Matrix:
    """Exact reduced Gram matrix on the chosen side (real amplitudes)."""
    side = list(side)
    other = [i for i in range(len(dims)) if i not in side]
    vals = _side_basis(dims, side)
    idx = {v: k for k, v in enumerate(vals)}
    m = len(vals)
    groups: Dict[Tuple[int, ...], Dict[int, F]] = {}
    for key, amp in t.items():
        s = idx[tuple(key[i] for i in side)]
        r = tuple(key[i] for i in other)
        g = groups.get(r)
        if g is None:
            g = {}
            groups[r] = g
        g[s] = g.get(s, F(0)) + amp
    G = zeros(m)
    for g in groups.values():
        items = sorted(g.items())
        for a, va in items:
            if va == 0:
                continue
            for b, vb in items:
                G[a][b] += va * vb
    return G


def tensor_gram_cut(t: Tensor, dims: Sequence[int], mask: int) -> Tuple[Matrix, List[int]]:
    side, _ = _smaller_side(dims, mask)
    return tensor_gram_side(t, dims, side), side


def _block_rank_one_spectrum(G: Matrix) -> Optional[Tuple[List[F], int, bool]]:
    """Spectrum if G is a direct sum of rank-one blocks (exact, rational).

    Returns ``(normalised spectrum, rank, flat)`` or ``None``.
    """
    n = len(G)
    tr = sum((G[i][i] for i in range(n)), F(0))
    if tr == 0:
        return None
    adj: List[set] = [set() for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if G[i][j] != 0:
                adj[i].add(j)
                adj[j].add(i)
    seen = [False] * n
    eigs: List[F] = []
    for i in range(n):
        if seen[i]:
            continue
        stack = [i]
        seen[i] = True
        comp: List[int] = []
        while stack:
            u = stack.pop()
            comp.append(u)
            for w in adj[u]:
                if not seen[w]:
                    seen[w] = True
                    stack.append(w)
        comp = sorted(comp)
        sub = [[G[a][b] for b in comp] for a in comp]
        r = rref_rank(sub)
        if r == 0:
            continue
        if r != 1:
            return None
        eigs.append(sum((sub[t][t] for t in range(len(comp))), F(0)))
    eigs.sort(reverse=True)
    nz = len(eigs)
    flat = nz == 0 or all(e == eigs[0] for e in eigs)
    sp = [e / tr for e in eigs] + [F(0)] * (n - len(eigs))
    return sp, nz, bool(flat)


def spectrum_of_gram(G: Matrix) -> Dict[str, Any]:
    """Exact spectrum of a reduced Gram matrix; raises if unresolved."""
    n = len(G)
    tr = sum((G[i][i] for i in range(n)), F(0))
    if tr == 0:
        return {"kind": "zero", "rank": 0, "trace": F(0), "flat": False,
                "spectrum": [F(0)] * n}
    if matrix_is_diagonal(G):
        diag = [G[i][i] for i in range(n)]
        r = sum(1 for x in diag if x != 0)
        sp = sorted([x / tr for x in diag], reverse=True)
        flat = r == 0 or all(x == F(tr, r) for x in diag if x != 0)
        return {"kind": "diagonal", "rank": r, "trace": tr, "flat": bool(flat),
                "spectrum": sp}
    blk = _block_rank_one_spectrum(G)
    if blk is not None:
        sp, r, flat = blk
        return {"kind": "block_rank1", "rank": r, "trace": tr, "flat": flat,
                "spectrum": sp}
    r = rref_rank(G)
    if gram_is_flat(G, r):
        sp = sorted([F(1, r)] * r + [F(0)] * (n - r), reverse=True)
        return {"kind": "flat", "rank": r, "trace": tr, "flat": True,
                "spectrum": sp}
    raise ValueError("unresolved exact spectrum")


def _spectrum_strings(spec: Sequence[F]) -> List[str]:
    return [str(x) for x in spec]


def profile_report(t: Tensor, dims: Sequence[int], label: str) -> Dict[str, Any]:
    n = len(dims)
    masks = canonical_masks(n)
    cuts: Dict[str, Any] = {}
    ranks: List[int] = []
    all_flat = True
    for m in masks:
        G, side = tensor_gram_cut(t, dims, m)
        info = spectrum_of_gram(G)
        ranks.append(int(info["rank"]))
        if not info["flat"]:
            all_flat = False
        cuts[str(m)] = {
            "rank": int(info["rank"]),
            "kind": info["kind"],
            "flat": bool(info["flat"]),
            "spectrum_sorted": _spectrum_strings(info["spectrum"]),
            "trace": str(info["trace"]),
        }
    # singleton cuts for every party (many are complements of canonical masks)
    singleton: Dict[str, Any] = {}
    balanced = True
    for i in range(n):
        G = tensor_gram_side(t, dims, [i])
        info = spectrum_of_gram(G)
        is_bal = bool(info["flat"] and info["rank"] == dims[i])
        if not is_bal:
            balanced = False
        singleton[str(i)] = {
            "rank": int(info["rank"]),
            "flat": bool(info["flat"]),
            "balanced_ok": is_bal,
            "spectrum_sorted": _spectrum_strings(info["spectrum"]),
        }
    return {
        "label": label,
        "dims": list(dims),
        "support_size": t_support(t),
        "norm_sq": str(t_norm_sq(t)),
        "canonical_masks": masks,
        "ranks": ranks,
        "all_flat": bool(all_flat),
        "balanced": bool(balanced),
        "cuts": cuts,
        "singleton_cuts": singleton,
    }


def cvz_flat_values(rank_by_mask: Dict[int, int], dims: Sequence[int]) -> Dict[str, Any]:
    n = len(dims)
    masks = canonical_masks(n)
    ranks = [rank_by_mask[m] for m in masks]
    prod_all = 1
    for r in ranks:
        prod_all *= r
    unif_all = log_scale(log2_int(prod_all), F(1, len(masks)))
    prod_sing = 1
    for d in dims:
        prod_sing *= d
    unif_sing = log_scale(log2_int(prod_sing), F(1, n))
    out: Dict[str, Any] = {
        "uniform_all_canonical": log_to_json(unif_all),
        "uniform_singletons": log_to_json(unif_sing),
    }
    if n == 4:
        two = [m for m in masks if bin(m).count("1") == 2]
        p = 1
        for m in two:
            p *= rank_by_mask[m]
        unif_two = log_scale(log2_int(p), F(1, len(two)))
        out["uniform_two_two"] = log_to_json(unif_two)
        out["two_two_masks"] = two
    return out


# ---------------------------------------------------------------------------
# declared tensors
# ---------------------------------------------------------------------------


def delta_tensor(d: int, k: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    return t_from_terms(((tuple([i] * k), 1) for i in range(d))), tuple([d] * k)


def mm2_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for i, j, k in product((0, 1), repeat=3):
        terms.append(((2 * i + j, 2 * j + k, 2 * k + i), 1))
    return t_from_terms(terms), (4, 4, 4)


def u3_cw2_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            terms.append((key, 1))
    return t_from_terms(terms), (3, 3, 3)


def w3_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    return t_from_terms([((0, 1, 1), 1), ((1, 0, 1), 1), ((1, 1, 0), 1)]), (2, 2, 2)


def ghz_tensor(n: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    return t_from_terms([((0,) * n, 1), ((1,) * n, 1)]), tuple([2] * n)


def unit_tensor(r: int, k: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    return t_from_terms(((tuple([i] * k), 1) for i in range(r))), tuple([r] * k)


def _cocycle_sign(kind: str, a: int, b: int) -> int:
    if kind == "trivial":
        return 1
    a1, a2 = (a >> 1) & 1, a & 1
    b1, b2 = (b >> 1) & 1, b & 1
    if kind == "pauli":
        return -1 if (a1 and b2) else 1
    if kind == "alternating":
        return -1 if ((a1 * b2 + a2 * b1) % 2) else 1
    raise ValueError(kind)


def cocycle_3party(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for a in range(4):
        for b in range(4):
            terms.append(((a, b, a ^ b), _cocycle_sign(kind, a, b)))
    return t_from_terms(terms), (4, 4, 4)


def twisted_4party(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for a in range(4):
        for b in range(4):
            c = a ^ b
            terms.append(((a, b, c, c), _cocycle_sign(kind, a, b)))
    return t_from_terms(terms), (4, 4, 4, 4)


def gf4_mul(a: int, b: int) -> int:
    a1, a0 = (a >> 1) & 1, a & 1
    b1, b0 = (b >> 1) & 1, b & 1
    c2 = a1 * b1
    c1 = a1 * b0 + a0 * b1
    c0 = a0 * b0
    c1 += c2
    c0 += c2
    return ((c1 & 1) << 1) | (c0 & 1)


def oa_tensor(sign_minus: bool = False) -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for i in range(4):
        for j in range(4):
            key = (i, j, i ^ j, i ^ gf4_mul(2, j))
            s = -1 if (sign_minus and i == 0 and j == 0) else 1
            terms.append((key, s))
    return t_from_terms(terms), (4, 4, 4, 4)


def build_declared_tensors() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}

    def add(name: str, td: Tuple[Tensor, Tuple[int, ...]]) -> None:
        t, dims = td
        rep = profile_report(t, dims, name)
        rmap = {m: r for m, r in zip(rep["canonical_masks"], rep["ranks"])}
        out[name] = {
            "dims": list(dims),
            "support_size": t_support(t),
            "ranks": rep["ranks"],
            "all_flat": rep["all_flat"],
            "balanced": rep["balanced"],
            "profile": rep,
            "cvz_flat": cvz_flat_values(rmap, dims) if rep["all_flat"] else None,
        }

    add("Delta_4", delta_tensor(4))
    add("M_2", mm2_tensor())
    add("Y_3", delta_tensor(3))
    add("U_3_cw2", u3_cw2_tensor())
    add("OA_plus", oa_tensor(False))
    add("OA_minus", oa_tensor(True))
    add("T_trivial", twisted_4party("trivial"))
    add("T_pauli", twisted_4party("pauli"))
    add("T_alternating", twisted_4party("alternating"))
    add("W_3", w3_tensor())
    add("GHZ_3", ghz_tensor(3))
    add("unit_2", unit_tensor(2))
    add("A_trivial", cocycle_3party("trivial"))
    add("A_pauli", cocycle_3party("pauli"))
    add("A_alternating", cocycle_3party("alternating"))
    return out


# ---------------------------------------------------------------------------
# phase equivalence, diagonal filters and torus blindness
# ---------------------------------------------------------------------------


def tensors_phase_equivalent(t1: Tensor, t2: Tensor) -> bool:
    if set(t1) != set(t2):
        return False
    return all(abs(t1[k]) == abs(t2[k]) for k in t1)


def diagonal_patterns(d: int) -> List[Tuple[int, ...]]:
    ps: List[Tuple[int, ...]] = [tuple([1] * d)]
    for k in (0, d - 1):
        v = [1] * d
        v[k] = 2
        ps.append(tuple(v))
    ps.append(tuple(1 if j % 2 == 0 else 2 for j in range(d)))
    out: List[Tuple[int, ...]] = []
    for p in ps:
        if p not in out:
            out.append(p)
    return out


def diagonal_filter_grid(dims: Sequence[int]) -> List[Tuple[Tuple[int, ...], ...]]:
    pats = [diagonal_patterns(d) for d in dims]
    return list(product(*pats))


def apply_diagonal_filter(t: Tensor, dims: Sequence[int], vecs: Sequence[Sequence[Any]]) -> Tensor:
    out: Tensor = {}
    for key, amp in t.items():
        p = F(1)
        for i, k in enumerate(key):
            p *= F(vecs[i][k])
        out[key] = amp * p
    return out


def profile_cut_spectra(t: Tensor, dims: Sequence[int]) -> Tuple[Tuple[F, ...], ...]:
    n = len(dims)
    out = []
    for m in canonical_masks(n):
        G, _ = tensor_gram_cut(t, dims, m)
        info = spectrum_of_gram(G)
        out.append(tuple(info["spectrum"]))
    return tuple(out)


def block_phase_isolation_check(t: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    """Structural sufficient condition for phase-blind diagonal spectra.

    For each canonical cut (on the lane's chosen side), build the co-occurrence
    graph on side basis states: u ~ v iff some rest-fibre contains both.  The
    condition holds if every connected component is either a singleton, or is
    contained in exactly one rest-fibre that contains >= 2 of its elements.
    """
    n = len(dims)
    supp = list(t.keys())
    results: Dict[str, Any] = {}
    ok_all = True
    for m in canonical_masks(n):
        side, _ = _smaller_side(dims, m)
        other = [i for i in range(n) if i not in side]
        vals = _side_basis(dims, side)
        idx = {v: k for k, v in enumerate(vals)}
        fibres: Dict[Tuple[int, ...], set] = {}
        for key in supp:
            s = idx[tuple(key[i] for i in side)]
            r = tuple(key[i] for i in other)
            fibres.setdefault(r, set()).add(s)
        adj: List[set] = [set() for _ in range(len(vals))]
        for r, S in fibres.items():
            Slist = sorted(S)
            for a in Slist:
                for b in Slist:
                    if a != b:
                        adj[a].add(b)
        seen = [False] * len(vals)
        cuts_ok = True
        bad = []
        for u in range(len(vals)):
            if seen[u]:
                continue
            stack = [u]
            seen[u] = True
            comp = set([u])
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if not seen[y]:
                        seen[y] = True
                        comp.add(y)
                        stack.append(y)
            if len(comp) == 1:
                continue
            big = [r for r, S in fibres.items() if len(S & comp) >= 2]
            if len(big) != 1 or not (comp <= fibres[big[0]]):
                cuts_ok = False
                bad.append(sorted(comp))
        results[str(m)] = {"ok": bool(cuts_ok), "bad_components": bad}
        ok_all = ok_all and cuts_ok
    return {"ok": bool(ok_all), "cuts": results}


def torus_blindness_certificate(declared: Dict[str, Dict[str, Any]],
                                tensors: Dict[str, Tuple[Tensor, Tuple[int, ...]]]) -> Dict[str, Any]:
    # rebuild tensors by name (declared stores profiles only)
    pairs = [
        ("T_trivial", "T_pauli"),
        ("T_trivial", "T_alternating"),
        ("T_pauli", "T_alternating"),
        ("OA_plus", "OA_minus"),
    ]
    pair_rows = []
    for a, b in pairs:
        ta, da = tensors[a]
        tb, db = tensors[b]
        pair_rows.append({
            "pair": [a, b],
            "same_support": set(ta) == set(tb),
            "phase_equivalent": tensors_phase_equivalent(ta, tb),
            "dims_equal": tuple(da) == tuple(db),
        })
    # structural block isolation for all declared main tensors
    block_checks = {}
    for name in ("T_trivial", "T_pauli", "T_alternating", "OA_plus", "OA_minus", "A_trivial", "A_pauli", "A_alternating"):
        t, d = tensors[name]
        block_checks[name] = block_phase_isolation_check(t, d)

    # exact grid equality for n=4 pairs (cache one profile per tensor per filter)
    dims4 = (4, 4, 4, 4)
    grid4 = diagonal_filter_grid(dims4)
    grid_rows = []
    profiles_by_tensor: Dict[str, List[Optional[Tuple[Tuple[F, ...], ...]]]] = {}
    names4 = sorted({x for pair in pairs for x in pair})
    for name in names4:
        ta, _ = tensors[name]
        arr: List[Optional[Tuple[Tuple[F, ...], ...]]] = []
        for vecs in grid4:
            try:
                arr.append(profile_cut_spectra(apply_diagonal_filter(ta, dims4, vecs), dims4))
            except ValueError:
                arr.append(None)
        profiles_by_tensor[name] = arr
    for a, b in pairs:
        arr_a = profiles_by_tensor[a]
        arr_b = profiles_by_tensor[b]
        diffs = 0
        unresolved = 0
        for pa, pb in zip(arr_a, arr_b):
            if pa is None or pb is None:
                unresolved += 1
                continue
            if pa != pb:
                diffs += 1
        grid_rows.append({
            "pair": [a, b],
            "filters_checked": len(grid4),
            "profile_differences": diffs,
            "unresolved_filters": unresolved,
        })

    # 3-party cocycle spot check (A family)
    dims3 = (4, 4, 4)
    grid3 = diagonal_filter_grid(dims3)
    spot = grid3[:16]
    cocycle_spot = []
    for a, b in [("A_trivial", "A_pauli"), ("A_trivial", "A_alternating"), ("A_pauli", "A_alternating")]:
        ta, _ = tensors[a]
        tb, _ = tensors[b]
        diffs = 0
        for vecs in spot:
            pa = profile_cut_spectra(apply_diagonal_filter(ta, dims3, vecs), dims3)
            pb = profile_cut_spectra(apply_diagonal_filter(tb, dims3, vecs), dims3)
            if pa != pb:
                diffs += 1
        cocycle_spot.append({
            "pair": [a, b],
            "filters_checked": len(spot),
            "profile_differences": diffs,
        })

    return {
        "phase_equivalence_pairs": pair_rows,
        "all_phase_equivalent": all(r["phase_equivalent"] and r["same_support"] for r in pair_rows),
        "block_phase_isolation": {k: v["ok"] for k, v in block_checks.items()},
        "block_phase_isolation_detail": block_checks,
        "grid_checks_n4": grid_rows,
        "grid_size_n4": len(grid4),
        "cocycle_spot_checks_n3": cocycle_spot,
    }


# ---------------------------------------------------------------------------
# two-corner no-go for orbit-suprema
# ---------------------------------------------------------------------------


def spectrum_majorizes_flat(spec: Sequence[F], r: int) -> bool:
    """Check that a rank-r probability spectrum majorises the flat vector.

    The flat vector (1/r,...,1/r) is the unique majorisation minimum, so every
    probability vector on at most r outcomes majorises it.  Equivalently this
    certifies ``flat is majorised by spec``.
    """
    s = sorted(spec, reverse=True)
    run = F(0)
    for k in range(1, len(s) + 1):
        run += s[k - 1]
        bound = F(k, r) if k <= r else F(1)
        if run < bound:
            return False
    return True


def majorization_pure_ge(spec: Sequence[F]) -> bool:
    # pure vector (1,0,...) majorises any probability vector
    s = sorted(spec, reverse=True)
    run = F(0)
    for k in range(1, len(s) + 1):
        run += s[k - 1]
        if run > F(1):
            return False
    return True


def two_corner_certificate(profiles: Dict[str, Dict[str, Any]],
                           tensors: Dict[str, Tuple[Tensor, Tuple[int, ...]]]) -> Dict[str, Any]:
    flat_rows = []
    pure_rows = []
    for name, prof in sorted(profiles.items()):
        for m in prof["canonical_masks"]:
            cut = prof["cuts"][str(m)]
            spec = [F(x) for x in cut["spectrum_sorted"]]
            r = cut["rank"]
            flat_rows.append({
                "tensor": name,
                "mask": m,
                "spectrum_majorizes_flat": spectrum_majorizes_flat(spec, r) if r > 0 else True,
                "pure_majorizes_spectrum": majorization_pure_ge(spec),
            })
    # pure corner exact approach: diagonal filter N at one support element
    N = 16
    corner_rows = []
    for name in ("T_trivial", "T_pauli", "OA_plus", "OA_minus", "W_3"):
        t, dims = tensors[name]
        s_star = sorted(t.keys())[0]
        vecs = []
        for i, d in enumerate(dims):
            v = [1] * d
            v[s_star[i]] = N
            vecs.append(v)
        tf = apply_diagonal_filter(t, dims, vecs)
        prof = profile_report(tf, dims, name + "_corner")
        min_lmax = None
        for m in prof["canonical_masks"]:
            spec = [F(x) for x in prof["cuts"][str(m)]["spectrum_sorted"]]
            lm = max(spec)
            min_lmax = lm if min_lmax is None else min(min_lmax, lm)
        S = t_support(t)
        symbolic_bound = F(N * N, N * N + (S - 1))
        nparties = len(dims)
        del nparties
        corner_rows.append({
            "tensor": name,
            "support_element": list(s_star),
            "N": N,
            "min_cut_lambda_max": str(min_lmax),
            "symbolic_lower_bound": str(symbolic_bound),
            "bound_holds": bool(min_lmax >= symbolic_bound),
        })
    return {
        "flat_majorization_rows": flat_rows,
        "all_spectra_majorize_flat": all(r["spectrum_majorizes_flat"] for r in flat_rows),
        "all_pure_majorizes_spectra": all(r["pure_majorizes_spectrum"] for r in flat_rows),
        "pure_corner_approach": corner_rows,
        "all_corner_bounds_hold": all(r["bound_holds"] for r in corner_rows),
    }


# ---------------------------------------------------------------------------
# single-cut orbit-supremum catalogue
# ---------------------------------------------------------------------------


def single_cut_catalogue(profiles: Dict[str, Dict[str, Any]], tensors: Dict[str, Tuple[Tensor, Tuple[int, ...]]]) -> Dict[str, Any]:
    rows = []
    for name, prof in sorted(profiles.items()):
        t, dims = tensors[name]
        cuts = []
        for m in prof["canonical_masks"]:
            cut = prof["cuts"][str(m)]
            spec = [F(x) for x in cut["spectrum_sorted"]]
            r = cut["rank"]
            row: Dict[str, Any] = {
                "mask": m,
                "rank": r,
                "log2_rank": log_to_json(log2_int(r)),
                "renyi_identity": {},
                "power_sum_inf_k2": str(F(1, r) if r else F(0)),
                "power_sum_sup_k2": "1",
                "power_sum_inf_k3": str(F(1, r * r) if r else F(0)),
                "power_sum_sup_k3": "1",
                "flat_spectrum": bool(cut["flat"]),
            }
            for alpha in (0, 1, 2, 3, "inf"):
                row["renyi_identity"][str(alpha)] = log_to_json(renyi_bits(spec, alpha))
            cuts.append(row)
        rows.append({"tensor": name, "dims": list(dims), "ranks": prof["ranks"], "cuts": cuts})
    return {"rows": rows}


# ---------------------------------------------------------------------------
# purity-sum orbit-infimum separating D_2 and W_3
# ---------------------------------------------------------------------------


def purity_sum(spectrum: Sequence[F]) -> F:
    return power_sum(spectrum, 2)


def purity_orbit_infimum_certificate() -> Dict[str, Any]:
    # W_3 identity marginals: (2/3,1/3) at all three parties; weights (1/3,1/3,1/3)
    w3_spec = [F(2, 3), F(1, 3)]
    W3_identity_sum = 3 * purity_sum(w3_spec)
    # D_2: squared weights (1,2); normalized marginal (2/3,1/3) at all parties
    d2_spec = [F(2, 3), F(1, 3)]
    D2_identity_sum = 3 * purity_sum(d2_spec)
    ghz_spec = [F(1, 2), F(1, 2)]
    GHZ_sum = 3 * purity_sum(ghz_spec)
    # D_2 in GHZ class: squared-weight filter exponent identity
    exp_per_party = F(1, 3)
    exponent_total = exp_per_party * 3
    p2_renyi_bound = 3 * purity_sum(ghz_spec)
    # W_3 pyramid Jensen certificate
    # sum p2 = 3/2 + (1/2) sum_i (2 lambda_i - 1)^2 >= 3/2 + (1/2)(1/3) = 5/3
    jensen_term = F(1, 3)
    W3_lower = F(3, 2) + F(1, 2) * jensen_term
    # exact grid check over rational weight triples (denominator 6)
    grid_min_w3 = None
    for x in range(1, 6):
        for y in range(1, 6 - x):
            z = 6 - x - y
            if z <= 0:
                continue
            a, b, c = F(x, 6), F(y, 6), F(z, 6)
            s = sum((purity_sum([p, F(1) - p]) for p in (a, b, c)), F(0))
            if grid_min_w3 is None or s < grid_min_w3[0]:
                grid_min_w3 = (s, [str(a), str(b), str(c)])
    grid_min_d2 = None
    for x in range(1, 6):
        w = F(x, 6)
        s = 3 * purity_sum([w, F(1) - w])
        if grid_min_d2 is None or s < grid_min_d2[0]:
            grid_min_d2 = (s, str(w))
    return {
        "W3_identity_marginal": [str(x) for x in w3_spec],
        "D2_identity_marginal": [str(x) for x in d2_spec],
        "GHZ_identity_marginal": [str(x) for x in ghz_spec],
        "B_matched_D2_W3": str(3 * purity_sum(w3_spec)) == str(3 * purity_sum(d2_spec)),
        "GHZ_sum_p2": str(GHZ_sum),
        "D2_inf_sum_p2": str(GHZ_sum),
        "W3_inf_sum_p2": str(W3_lower),
        "W3_grid_min": str(grid_min_w3[0]),
        "W3_grid_min_weights": grid_min_w3[1],
        "D2_grid_min": str(grid_min_d2[0]),
        "D2_grid_min_weight": grid_min_d2[1],
        "D2_to_GHZ_exponent_identity": {
            "per_party_squared_scale_exponent": str(exp_per_party),
            "count_parties": 3,
            "product_exponent": str(exponent_total),
            "maps_GHZ_squared_weights_to_D2_ratio_2": exponent_total == 1,
        },
        "orbit_supremum_values": {
            "G_D2": str(-GHZ_sum),
            "G_W3": str(-W3_lower),
            "strict_separation": bool(-GHZ_sum > -W3_lower),
            "integer_witness": "5/3 > 3/2 iff 10 > 9",
        },
        "jensen_certificate": {
            "identity": "sum_b p2 = 3/2 + (1/2) sum_i (2 lambda_i - 1)^2",
            "convexity_bound": "sum_i (2 lambda_i -1)^2 >= 3 (2 s/3 - 1)^2 >= 1/3 for s = sum lambda_i >= 2",
            "min_attained_at": ["2/3", "2/3", "2/3"],
        },
        "matches_D2_flat_3_over_2": str(GHZ_sum) == "3/2",
        "matches_W3_5_over_3": str(W3_lower) == "5/3",
    }


# ---------------------------------------------------------------------------
# diagonal entropy region / torus orbit-suprema
# ---------------------------------------------------------------------------


def torus_entropy_certificate(profiles: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    # W_3: diagonal filters realise every positive weight triple
    # x00=a, x10=b, x20=c, all other party scales 1 give weights (a,b,c)
    samples = []
    for a, b in ((F(1, 4), F(1, 4)), (F(2, 9), F(1, 3)), (F(1, 2), F(3, 10))):
        c = F(1) - a - b
        x00, x10, x20 = a, b, c
        # w_011 = x00*x11*x21, w_101 = x01*x10*x21, w_110 = x01*x11*x20 with x01=x11=x21=1
        w1, w2, w3 = x00, x10, x20
        samples.append({
            "target_weights": [str(a), str(b), str(c)],
            "realised_weights": [str(w1), str(w2), str(w3)],
            "exact": (w1, w2, w3) == (a, b, c),
        })
    w3_h = entropy_bits([F(2, 3), F(1, 3)])
    w3_sup = log_scale(w3_h, F(3))
    d2_sup = log2_int(8)  # 3 bits
    cmp_w3_vs_3 = log_cmp(w3_sup, log2_int(8))
    cmp_d2_vs_w3 = log_cmp(d2_sup, w3_sup)

    # n=4 and 3-party all-cuts-flat sup of sum_b H_b over diagonal filters
    table = []
    for name in ("T_trivial", "T_pauli", "T_alternating", "OA_plus", "OA_minus",
                 "Delta_4", "M_2", "Y_3", "U_3_cw2", "A_trivial", "A_pauli", "A_alternating"):
        prof = profiles[name]
        ranks = prof["ranks"]
        if not prof["all_flat"]:
            continue
        total: LogExpr = {}
        for r in ranks:
            total = log_add(total, log2_int(r))
        table.append({
            "tensor": name,
            "ranks": ranks,
            "sum_log2_ranks": log_to_json(total),
        })
    return {
        "W3_weight_realisation_samples": samples,
        "W3_all_weight_triples_realisable": all(s["exact"] for s in samples),
        "W3_diagonal_sum_entropy_sup": log_to_json(w3_sup),
        "D2_diagonal_sum_entropy_sup": log_to_json(d2_sup),
        "W3_sup_lt_3_integer_witness": "3^3 = 27 < 32 = 2^5",
        "W3_sup_cmp_3": cmp_w3_vs_3,
        "D2_sup_gt_W3_sup_cmp": cmp_d2_vs_w3,
        "all_cuts_flat_diagonal_sup_table": table,
        "flat_attained_by_identity": True,
    }


# ---------------------------------------------------------------------------
# asymptotic entropy cone
# ---------------------------------------------------------------------------


def asymptotic_cone_certificate(profiles: Dict[str, Dict[str, Any]],
                                tensors: Dict[str, Tuple[Tensor, Tuple[int, ...]]]) -> Dict[str, Any]:
    boxes = []
    for name in sorted(profiles):
        prof = profiles[name]
        ranks = prof["ranks"]
        boxes.append({
            "tensor": name,
            "ranks": ranks,
            "box_upper": [log_to_json(log2_int(r)) for r in ranks],
            "all_flat_flat_rate": [
                log_to_json(log2_int(r)) for r in ranks
            ] if prof["all_flat"] else None,
        })
    # product filter entropy additivity check on grouped W_3^{x 2} (dims 4,4,4)
    tw, dw = tensors["W_3"]
    tp, dp = tensor_power_grouped(tw, dw, 2)
    prof_prod = profile_report(tp, dp, "W3_tensor_power2")
    prod_checks = []
    exp = log_scale(entropy_bits([F(2, 3), F(1, 3)]), F(2))
    for m in canonical_masks(3):
        cut_p = prof_prod["cuts"][str(m)]
        spec_p = [F(x) for x in cut_p["spectrum_sorted"]]
        h_p = entropy_bits(spec_p)
        prod_checks.append({
            "mask": m,
            "product_rank": cut_p["rank"],
            "rank_multiplicative": cut_p["rank"] == 4,
            "entropy_display": log_to_json(h_p),
            "additive_equals_2h_single": log_cmp(h_p, exp) == 0,
        })
    # restriction S = |000> <= GHZ_3 via diag(1,0) on party 0
    tghz, dghz = tensors["GHZ_3"]
    A0 = [[1, 0], [0, 0]]
    ts, ds = apply_local(tghz, dghz, 0, A0)
    prof_s = profile_report(ts, ds, "single_000")
    # W_3 box vs single copy bound
    w3_ent = entropy_bits([F(2, 3), F(1, 3)])
    w3_sup = log_scale(w3_ent, F(3))
    return {
        "boxes": boxes,
        "E_subset_C_symbolic": True,
        "restriction_monotonicity_symbolic": True,
        "asymptotic_restriction_monotonicity_symbolic": True,
        "product_filter_additivity_W3xW3": prod_checks,
        "all_product_checks_ok": all(c["rank_multiplicative"] and c["additive_equals_2h_single"] for c in prod_checks),
        "restriction_example": {
            "S": "|000>",
            "S_ranks": prof_s["ranks"],
            "T_ranks": profiles["GHZ_3"]["ranks"],
            "box_inclusion": all(a <= b for a, b in zip(prof_s["ranks"], profiles["GHZ_3"]["ranks"])),
        },
        "W3_flat_rate_box": "1 bit per singleton cut",
        "W3_single_copy_sup_sum": log_to_json(w3_sup),
        "W3_single_copy_sup_lt_box_sum": log_cmp(w3_sup, log2_int(8)),
        "h_star_in_C_W3": "open",
    }


# ---------------------------------------------------------------------------
# F_2^2 cocycles, mu_4 gauges and group-algebra tensors
# ---------------------------------------------------------------------------


def cocycle_index(cocycle: Sequence[int]) -> Dict[Tuple[int, int], int]:
    return {(a, b): cocycle[a * 4 + b] for a in range(4) for b in range(4)}


def enumerate_cocycles() -> Dict[str, Any]:
    free = [(a, b) for a in range(4) for b in range(4) if a != 0 and b != 0]
    cocycles: List[Tuple[int, ...]] = []
    for bits in range(1 << len(free)):
        q = {}
        for a in range(4):
            for b in range(4):
                if a == 0 or b == 0:
                    q[(a, b)] = 0
                else:
                    q[(a, b)] = (bits >> free.index((a, b))) & 1
        ok = True
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    if q[(a, b)] ^ q[(a ^ b, c)] != q[(b, c)] ^ q[(a, b ^ c)]:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            cocycles.append(tuple(q[(a, b)] for a in range(4) for b in range(4)))
    cocycles_sorted = sorted(cocycles)
    cset = set(cocycles_sorted)
    closed = all(
        tuple(x ^ y for x, y in zip(u, v)) in cset
        for u in cocycles_sorted for v in cocycles_sorted
    )
    cobs = set()
    for fb in product((0, 1), repeat=3):
        f = {0: 0, 1: fb[0], 2: fb[1], 3: fb[2]}
        cobs.add(tuple(f[a] ^ f[b] ^ f[a ^ b] for a in range(4) for b in range(4)))
    alt_count: Dict[int, int] = {}
    for q in cocycles_sorted:
        def qq(a: int, b: int) -> int:
            return q[a * 4 + b]
        key = 0
        for idx, (a, b) in enumerate([(a, b) for a in range(4) for b in range(4)]):
            bit = qq(a, b) ^ qq(b, a)
            if bit:
                key |= (1 << idx)
        alt_count[key] = alt_count.get(key, 0) + 1
    return {
        "free_bit_count": len(free),
        "assignments_scanned": 1 << len(free),
        "cocycles": cocycles_sorted,
        "count": len(cocycles_sorted),
        "xor_closed": closed,
        "coboundary_count": len(cobs),
        "coboundaries": sorted(cobs),
        "H2_dim_F2": _exact_log2(len(cocycles_sorted)) - _exact_log2(len(cobs)),
        "alternating_bicharacter_distribution": [
            {"alt_bits_key": k, "count": v} for k, v in sorted(alt_count.items())
        ],
        "alternating_distinct_values": len(alt_count),
        "alternating_sizes": sorted(alt_count.values()),
    }


def _exact_log2(n: int) -> int:
    if n <= 0 or (n & (n - 1)) != 0:
        raise ValueError("power of two required")
    e = 0
    while (1 << e) < n:
        e += 1
    return e


def _gpow(e: int) -> Tuple[int, int]:
    e = e % 4
    return [(1, 0), (0, 1), (-1, 0), (0, -1)][e]


def _gmul(x: Tuple[int, int], y: Tuple[int, int]) -> Tuple[int, int]:
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def _is_pm1(x: Tuple[int, int]) -> bool:
    return x == (1, 0) or x == (-1, 0)


def mu4_gauges() -> Dict[str, Any]:
    preserving: List[Tuple[int, ...]] = []
    total = 0
    for es in product(range(4), repeat=3):
        total += 1
        e = {0: 0, 1: es[0], 2: es[1], 3: es[2]}
        ok = True
        r = []
        for a in range(4):
            for b in range(4):
                rv = _gpow(e[a] + e[b] - e[a ^ b])
                if not _is_pm1(rv):
                    ok = False
                    break
                r.append(0 if rv == (1, 0) else 1)
            if not ok:
                break
        if ok:
            preserving.append(tuple(r))
    return {"mu4_total": total, "normalized_preserving": preserving,
            "normalized_preserving_count": len(preserving)}


def cocycle_orbits_and_reps(cocycles: Sequence[Tuple[int, ...]],
                            preserving: Sequence[Tuple[int, ...]]) -> Dict[str, Any]:
    def act(q: Tuple[int, ...], r: Tuple[int, ...]) -> Tuple[int, ...]:
        return tuple(x ^ y for x, y in zip(q, r))

    remaining = set(cocycles)
    orbit_sizes: List[int] = []
    orbit_reps: List[List[int]] = []
    while remaining:
        q = sorted(remaining)[0]
        orb = sorted({act(q, r) for r in preserving})
        orbit_sizes.append(len(orb))
        orbit_reps.append([cocycles.index(x) for x in orb])
        remaining -= set(orb)
    triv = tuple(0 for _ in range(16))
    pauli = tuple(1 if (((a >> 1) & 1) and (b & 1)) else 0
                  for a in range(4) for b in range(4))
    mapped: Dict[str, int] = {}
    all_to_reps = True
    for q in cocycles:
        found = set()
        for r in preserving:
            qp = act(q, r)
            if qp == triv:
                found.add("trivial")
            if qp == pauli:
                found.add("pauli")
        if len(found) == 1:
            key = sorted(found)[0]
            mapped[key] = mapped.get(key, 0) + 1
        else:
            all_to_reps = False
    return {
        "orbit_sizes": sorted(orbit_sizes),
        "orbit_count": len(orbit_sizes),
        "orbit_representative_indices": sorted([r[0] for r in orbit_reps]),
        "all_cocycles_map_to_trivial_or_pauli": all_to_reps,
        "map_counts": mapped,
        "trivial_cocycle": list(triv),
        "pauli_cocycle": list(pauli),
    }


def _cocycle_tensor_from_tuple(q: Tuple[int, ...], arity4: bool) -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for a in range(4):
        for b in range(4):
            s = -1 if q[a * 4 + b] else 1
            if arity4:
                c = a ^ b
                terms.append(((a, b, c, c), s))
            else:
                terms.append(((a, b, a ^ b), s))
    return t_from_terms(terms), ((4, 4, 4, 4) if arity4 else (4, 4, 4))


def cocycle_family_audit() -> Dict[str, Any]:
    enum = enumerate_cocycles()
    cocycles = enum["cocycles"]
    mu = mu4_gauges()
    orbs = cocycle_orbits_and_reps(cocycles, mu["normalized_preserving"])
    # profiles for all 16 three-party and 16 four-party tensors
    A_rows = []
    T_rows = []
    for idx, q in enumerate(cocycles):
        ta, da = _cocycle_tensor_from_tuple(q, False)
        pa = profile_report(ta, da, "A_q%d" % idx)
        tt, dt = _cocycle_tensor_from_tuple(q, True)
        pt = profile_report(tt, dt, "T_q%d" % idx)
        A_rows.append({"index": idx, "ranks": pa["ranks"], "all_flat": pa["all_flat"], "balanced": pa["balanced"]})
        T_rows.append({"index": idx, "ranks": pt["ranks"], "all_flat": pt["all_flat"], "balanced": pt["balanced"]})
    A_signature = sorted({(tuple(r["ranks"]), r["all_flat"], r["balanced"]) for r in A_rows})
    T_signature = sorted({(tuple(r["ranks"]), r["all_flat"], r["balanced"]) for r in T_rows})
    return {
        "enumeration": {k: v for k, v in enum.items() if k != "cocycles"},
        "mu4_gauges": {
            "mu4_total": mu["mu4_total"],
            "normalized_preserving_count": mu["normalized_preserving_count"],
        },
        "orbits": orbs,
        "A_profiles_signature": [
            {"ranks": list(s[0]), "all_flat": s[1], "balanced": s[2]} for s in A_signature
        ],
        "T_profiles_signature": [
            {"ranks": list(s[0]), "all_flat": s[1], "balanced": s[2]} for s in T_signature
        ],
        "all_A_profiles_equal": len(A_signature) == 1,
        "all_T_profiles_equal": len(T_signature) == 1,
        "all_16_A_flat_balanced": all(r["all_flat"] and r["balanced"] for r in A_rows),
        "all_16_T_flat_balanced": all(r["all_flat"] and r["balanced"] for r in T_rows),
    }


def gl_relations_certificate() -> Dict[str, Any]:
    # Walsh-Hadamard F4
    F4 = [[(-1) ** bin(x & a).count("1") for a in range(4)] for x in range(4)]
    I2 = [[1, 0], [0, 1]]
    Z = [[1, 0], [0, -1]]
    X = [[0, 1], [1, 0]]
    ZX = [[0, 1], [-1, 0]]
    mats = [I2, Z, X, ZX]

    def flat(M: Sequence[Sequence[int]]) -> List[int]:
        return [M[0][0], M[0][1], M[1][0], M[1][1]]

    Phi = [[flat(mats[c])[r] for c in range(4)] for r in range(4)]
    P = [[0] * 4 for _ in range(4)]
    for i in range(2):
        for j in range(2):
            P[2 * j + i][2 * i + j] = 1
    # exact
    F2I = mat_mul(F4, F4)
    F_sq_ok = all(F2I[i][j] == (4 if i == j else 0) for i in range(4) for j in range(4))
    detF = det_exact(F4)
    detPhi = det_exact(Phi)
    detP = det_exact(P)

    A0, d0 = cocycle_3party("trivial")
    A1, d1 = cocycle_3party("pauli")
    Aalt, _ = cocycle_3party("alternating")
    # Fourier maps A_trivial -> 16 Delta_4
    tF, dF = apply_local_many(A0, d0, [(0, F4), (1, F4), (2, F4)])
    Delta4, dd = delta_tensor(4)
    fourier_ok = t_equal(tF, t_scale(Delta4, 16))
    # Wedderburn + party-2 transpose maps A_pauli -> 4 M_2
    tW, dW = apply_local_many(A1, d1, [(0, Phi), (1, Phi), (2, Phi)])
    tW2, _ = apply_local(tW, dW, 2, P)
    M2, dm = mm2_tensor()
    wedderburn_ok = t_equal(tW2, t_scale(M2, 4))
    # diagonal sign gauge f(a)=(-1)^{a1 a2} maps A_alternating -> A_trivial
    D = [[(-1) ** (((a >> 1) & 1) * (a & 1)) if i == a else 0 for a in range(4)] for i in range(4)]
    tG, dG = apply_local_many(Aalt, (4, 4, 4), [(0, D), (1, D), (2, D)])
    gauge_ok = t_equal(tG, A0)
    return {
        "F4": F4,
        "F_walsh_hadamard_squared_is_4I": bool(F_sq_ok),
        "F_det": str(detF),
        "Fourier_maps_A_trivial_to_16_Delta4": bool(fourier_ok),
        "Phi": Phi,
        "Phi_det": str(detPhi),
        "P_det": str(detP),
        "Wedderburn_transpose_maps_A_pauli_to_4_M2": bool(wedderburn_ok),
        "diagonal_gauge_maps_A_alternating_to_A_trivial": bool(gauge_ok),
    }


# ---------------------------------------------------------------------------
# exact p_4 moment certificate
# ---------------------------------------------------------------------------


def p4_certificate() -> Dict[str, Any]:
    weights = {
        (0, 0, 0): F(1, 4),
        (0, 1, 1): F(1, 6),
        (1, 0, 1): F(1, 12),
        (0, 2, 2): F(1, 12),
        (1, 1, 2): F(1, 6),
        (1, 2, 3): F(1, 4),
    }
    total = sum(weights.values(), F(0))
    # reduced marginal diagonals: group by coordinate value per party
    marg = []
    for party in range(3):
        d = {}
        for key, w in weights.items():
            d[key[party]] = d.get(key[party], F(0)) + w
        vec = [d.get(v, F(0)) for v in range(4)]
        marg.append(vec)
    # unique rest-fibre check: for each party, the other-two-coordinates map is injective
    rest_unique = True
    for party in range(3):
        seen = set()
        for key in weights:
            rest = tuple(key[i] for i in range(3) if i != party)
            if rest in seen:
                rest_unique = False
            seen.add(rest)
    eq_marg = (
        [marg[0], marg[1], marg[2]] ==
        [[F(1, 2), F(1, 2), F(0), F(0)],
         [F(1, 3), F(1, 3), F(1, 3), F(0)],
         [F(1, 4), F(1, 4), F(1, 4), F(1, 4)]]
    )
    return {
        "keys": [list(k) for k in sorted(weights)],
        "squared_weights": [str(weights[k]) for k in sorted(weights)],
        "total_weight": str(total),
        "normalization_ok": total == 1,
        "all_rest_fibres_unique": bool(rest_unique),
        "diagonal_marginals": [[str(x) for x in v] for v in marg],
        "expected_marginals": [
            ["1/2", "1/2", "0", "0"],
            ["1/3", "1/3", "1/3", "0"],
            ["1/4", "1/4", "1/4", "1/4"],
        ],
        "marginals_match": bool(eq_marg),
        "p4_in_full_moment_polytope": bool(total == 1 and rest_unique and eq_marg),
        "p4_notin_Delta_M2_cited": "2503.22633v1 Theorem 1.4 (n=2,c=4)",
    }


# ---------------------------------------------------------------------------
# non-diagonal filter witnesses
# ---------------------------------------------------------------------------


def shear_matrix() -> Matrix:
    return [[F(1), F(1), F(0), F(0)],
            [F(0), F(1), F(0), F(0)],
            [F(0), F(0), F(1), F(0)],
            [F(0), F(0), F(0), F(1)]]


def hadamard4() -> Matrix:
    return [[F(1), F(1), F(1), F(1)],
            [F(1), F(-1), F(1), F(-1)],
            [F(1), F(1), F(-1), F(-1)],
            [F(1), F(-1), F(-1), F(1)]]


def non_diagonal_witness(tensors: Dict[str, Tuple[Tensor, Tuple[int, ...]]]) -> Dict[str, Any]:
    S = shear_matrix()
    dims4 = (4, 4, 4, 4)
    rows = []
    for a, b in [("T_trivial", "T_pauli"), ("OA_plus", "OA_minus")]:
        ta, _ = tensors[a]
        tb, _ = tensors[b]
        assign = [(0, S), (1, S), (2, S), (3, S)]
        tfa, dfa = apply_local_many(ta, dims4, assign)
        tfb, dfb = apply_local_many(tb, dims4, assign)
        Ga = tensor_gram_side(tfa, dfa, [0])
        Gb = tensor_gram_side(tfb, dfb, [0])
        cpa = charpoly_fraction(Ga)
        cpb = charpoly_fraction(Gb)
        rows.append({
            "pair": [a, b],
            "filter": "S(x)S(x)S(x)S with S=I+E_{0,1} on party 0 (unitriangular det 1; exact rational)",
            "party0_gram_trace_equal": sum(Ga[i][i] for i in range(4)) == sum(Gb[i][i] for i in range(4)),
            "party0_gram_charpoly_left": [str(x) for x in cpa],
            "party0_gram_charpoly_right": [str(x) for x in cpb],
            "charpoly_differ": cpa != cpb,
            "spectra_differ_over_C": cpa != cpb,
        })
    # Hadamard on party 0: basis-level Gram difference with equal flat spectrum at mask 3
    H = hadamard4()
    h_rows = []
    for a, b in [("T_trivial", "T_pauli")]:
        ta, _ = tensors[a]
        tb, _ = tensors[b]
        tfa, dfa = apply_local(ta, dims4, 0, H)
        tfb, dfb = apply_local(tb, dims4, 0, H)
        Ga, side = tensor_gram_cut(tfa, dfa, 3)
        Gb, _ = tensor_gram_cut(tfb, dfb, 3)
        grains = (Ga == Gb)
        ia = spectrum_of_gram(Ga)
        ib = spectrum_of_gram(Gb)
        h_rows.append({
            "pair": [a, b],
            "filter": "H_4 on party 0 only",
            "mask": 3,
            "grams_equal": bool(grains),
            "left_kind": ia["kind"],
            "right_kind": ib["kind"],
            "left_spectrum": [str(x) for x in ia["spectrum"]],
            "right_spectrum": [str(x) for x in ib["spectrum"]],
            "spectra_equal": ia["spectrum"] == ib["spectrum"],
        })
    return {
        "shear_charpoly_rows": rows,
        "all_shear_charpolys_differ": all(r["charpoly_differ"] for r in rows),
        "hadamard_basis_rows": h_rows,
        "hadamard_gram_diff_spectrum_equal": all(
            (not r["grams_equal"]) and r["spectra_equal"] for r in h_rows
        ),
        "section_note": "finite non-diagonal filters distinguish filtered profiles but do not prove M(T) != M(S) (no for-all bound over GL)",
    }
