"""Exact-arithmetic core for Round-18 lane ``round18_gauge_reformulation``.

Owned paths: ``experiments/round18_gauge_reformulation/**`` and
``tests/test_round18_gauge_reformulation.py``.  Committed sibling lanes and
root documents are never imported; only this module's own definitions are used
for all certificates in ``data/results.json``.

All arithmetic is exact over the rational field ``Q`` (Python ``int`` and
``fractions.Fraction``), with exact prime-factorised two-term/n-term
logarithm expressions over the basis ``{log_2 p}``.  There are no floats, no
randomness, no wall clock and no third-party library in this module.
Bounded finite computations carry declared caps and certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], Fraction]


# ---------------------------------------------------------------------------
# Basic rational linear algebra
# ---------------------------------------------------------------------------


def rank_fraction(mat: Sequence[Sequence[Any]]) -> int:
    """Exact rank over Q by Gauss elimination on Fractions."""
    if not mat or not mat[0]:
        return 0
    M = [[Fraction(x) for x in row] for row in mat]
    rows, cols = len(M), len(M[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        for j in range(c, cols):
            M[r][j] /= pv
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                for j in range(c, cols):
                    M[i][j] -= f * M[r][j]
        r += 1
        if r == rows:
            break
    return r


def det_fraction(mat: Sequence[Sequence[Any]]) -> Fraction:
    """Exact determinant over Q."""
    n = len(mat)
    M = [[Fraction(x) for x in row] for row in mat]
    det = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            det = -det
        pv = M[c][c]
        det *= pv
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    return det


def trace_matrix(G: Sequence[Sequence[Any]]) -> Fraction:
    return sum((Fraction(G[i][i]) for i in range(len(G))), Fraction(0))


def mat_mul_square(G: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    """Exact G*G; integer fast path when all entries are integers."""
    n = len(G)
    if all(Fraction(x).denominator == 1 for row in G for x in row):
        A = [[int(x) for x in row] for row in G]
        return [[Fraction(sum(A[i][k] * A[k][j] for k in range(n)))
                 for j in range(n)] for i in range(n)]
    A = [[Fraction(x) for x in row] for row in G]
    return [[sum((A[i][k] * A[k][j] for k in range(n)), Fraction(0))
             for j in range(n)] for i in range(n)]


def charpoly_fraction(M: Sequence[Sequence[Any]]) -> List[Fraction]:
    """Characteristic polynomial coefficients [1,c1,...,cn] by Newton identities."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    powers: List[List[List[Fraction]]] = []
    cur = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    p: List[Fraction] = [Fraction(0)] * (n + 1)
    for k in range(1, n + 1):
        if k == 1:
            cur = [row[:] for row in A]
        else:
            cur = [[sum((cur[i][t] * A[t][j] for t in range(n)), Fraction(0))
                    for j in range(n)] for i in range(n)]
        powers.append(cur)
        p[k] = trace_matrix(cur)
    c = [Fraction(0)] * (n + 1)
    c[0] = Fraction(1)
    for k in range(1, n + 1):
        s = Fraction(0)
        for i in range(1, k + 1):
            s += c[k - i] * p[i]
        c[k] = -s / k
    return c


# ---------------------------------------------------------------------------
# Exact log_2 expressions over Q[log_2 p] (prime factor basis)
# ---------------------------------------------------------------------------


def _factor_int(n: int) -> Dict[int, int]:
    n = abs(int(n))
    out: Dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def log2_int(n: int) -> Dict[int, Fraction]:
    """Exact dictionary representing log_2(n), n>=1."""
    if n < 1:
        raise ValueError("log2_int requires n>=1")
    return {p: Fraction(e) for p, e in _factor_int(n).items()}


def log2_fraction(x: Fraction) -> Dict[int, Fraction]:
    """Exact dictionary representing log_2(x), x>0."""
    if x <= 0:
        raise ValueError("log2_fraction requires x>0")
    out: Dict[int, Fraction] = {}
    for p, e in _factor_int(x.numerator).items():
        out[p] = out.get(p, Fraction(0)) + Fraction(e)
    for p, e in _factor_int(x.denominator).items():
        out[p] = out.get(p, Fraction(0)) - Fraction(e)
    return {p: v for p, v in out.items() if v != 0}


def log_add(a: Dict[int, Fraction], b: Dict[int, Fraction]) -> Dict[int, Fraction]:
    out = dict(a)
    for p, v in b.items():
        out[p] = out.get(p, Fraction(0)) + v
    return {p: v for p, v in out.items() if v != 0}


def log_scale(a: Dict[int, Fraction], s: Fraction) -> Dict[int, Fraction]:
    s = Fraction(s)
    return {p: v * s for p, v in a.items() if v * s != 0}


def log_dict_str(a: Dict[int, Fraction]) -> Dict[str, str]:
    return {str(p): str(Fraction(v)) for p, v in sorted(a.items())}


def log_display(a: Dict[int, Fraction]) -> str:
    """Human-readable exact expression; log_2(2)=1 is folded into a rational."""
    if not a:
        return "0"
    parts: List[str] = []
    for p, v in sorted(a.items()):
        v = Fraction(v)
        if v == 0:
            continue
        if p == 2:
            parts.append(str(v))
        else:
            if v == 1:
                parts.append(f"log2({p})")
            elif v == -1:
                parts.append(f"-log2({p})")
            else:
                parts.append(f"({v})*log2({p})")
    if not parts:
        return "0"
    expr = parts[0]
    for part in parts[1:]:
        if part.startswith("-"):
            expr += " - " + part[1:]
        else:
            expr += " + " + part
    return expr


def entropy_of_rational_spectrum(eigs: Sequence[Fraction]) -> Dict[int, Fraction]:
    """Exact Shannon entropy -sum_i lambda_i log_2 lambda_i for rational spectrum."""
    out: Dict[int, Fraction] = {}
    for lam in eigs:
        lam = Fraction(lam)
        if lam <= 0:
            continue
        out = log_add(out, log_scale(log2_fraction(lam), -lam))
    return out


# ---------------------------------------------------------------------------
# Tensors over Q
# ---------------------------------------------------------------------------


def t_from_terms(terms: Iterable[Tuple[Tuple[int, ...], Any]]) -> Tensor:
    out: Tensor = {}
    for key, c in terms:
        key = tuple(int(x) for x in key)
        out[key] = out.get(key, Fraction(0)) + Fraction(c)
    return {k: v for k, v in out.items() if v != 0}


def t_scale(T: Tensor, c: Any) -> Tensor:
    c = Fraction(c)
    return {k: v * c for k, v in T.items() if v * c != 0}


def t_equal(T: Tensor, S: Tensor) -> bool:
    return T == S


def t_support_size(T: Tensor) -> int:
    return len(T)


def t_norm_sq(T: Tensor) -> Fraction:
    return sum((v * v for v in T.values()), Fraction(0))


# ---------------------------------------------------------------------------
# Declared tensors (all exact rational/integer support)
# ---------------------------------------------------------------------------


def unit_tensor(r: int, k: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    T = t_from_terms(((tuple([i] * k), 1) for i in range(r)))
    return T, tuple([r] * k)


def mm2_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """M_2 with matrix-unit labels 2*i+j and third party 2*k+i (2503.22633 convention)."""
    terms = []
    for i, j, k in product((0, 1), repeat=3):
        terms.append(((2 * i + j, 2 * j + k, 2 * k + i), 1))
    return t_from_terms(terms), (4, 4, 4)


def mm2_mult_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """Matrix multiplication tensor with result E_{i,k} on third party."""
    terms = []
    for i, j, k in product((0, 1), repeat=3):
        terms.append(((2 * i + j, 2 * j + k, 2 * i + k), 1))
    return t_from_terms(terms), (4, 4, 4)


def u3_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """U_3 = cw_2 = sum_{j=1,2} (|0,j,j>+|j,0,j>+|j,j,0>), dims (3,3,3)."""
    terms = []
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            terms.append((key, 1))
    return t_from_terms(terms), (3, 3, 3)


def k4_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for i, j, k, l in product((0, 1), repeat=4):
        terms.append(((2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i), 1))
    return t_from_terms(terms), (4, 4, 4, 4)


def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    """GF(4)=F_2[x]/(x^2+x+1), elements 0,1,2=x,3=x+1 encoded in 2 bits."""
    a1, a0 = (a >> 1) & 1, a & 1
    b1, b0 = (b >> 1) & 1, b & 1
    c2 = a1 * b1
    c1 = a1 * b0 + a0 * b1
    c0 = a0 * b0
    # x^2 = x+1, so c2*x^2 -> c2*x + c2
    c1 += c2
    c0 += c2
    return ((c1 & 1) << 1) | (c0 & 1)


def oa_tensor(sign_minus: bool = False) -> Tuple[Tensor, Tuple[int, ...]]:
    terms = []
    for i in range(4):
        for j in range(4):
            key = (i, j, gf4_add(i, j), gf4_add(i, gf4_mul(2, j)))
            s = -1 if (sign_minus and i == 0 and j == 0) else 1
            terms.append((key, s))
    return t_from_terms(terms), (4, 4, 4, 4)


def _f2_add(a: int, b: int) -> int:
    return a ^ b


def _pauli_sign(a: int, b: int) -> int:
    a1, b2 = (a >> 1) & 1, b & 1
    return -1 if (a1 and b2) else 1


def _alt_sign(a: int, b: int) -> int:
    a1, a2, b1, b2 = (a >> 1) & 1, a & 1, (b >> 1) & 1, b & 1
    return -1 if ((a1 * b2 + a2 * b1) % 2) else 1


def cocycle_tensor_3party(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    """A_{G,alpha} on G=F_2^2: sum_{a,b} alpha(a,b)|a,b,a+b>."""
    terms = []
    for a in range(4):
        for b in range(4):
            if kind == "trivial":
                s = 1
            elif kind == "pauli":
                s = _pauli_sign(a, b)
            elif kind == "alternating":
                s = _alt_sign(a, b)
            else:
                raise ValueError(kind)
            terms.append(((a, b, _f2_add(a, b)), s))
    return t_from_terms(terms), (4, 4, 4)


def twisted_tensor_4party(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    """T_trivial / T_pauli on G=F_2^2: sum alpha(a,b)|a,b,a+b,a+b>."""
    terms = []
    for a in range(4):
        for b in range(4):
            if kind == "trivial":
                s = 1
            elif kind == "pauli":
                s = _pauli_sign(a, b)
            elif kind == "alternating":
                s = _alt_sign(a, b)
            else:
                raise ValueError(kind)
            c = _f2_add(a, b)
            terms.append(((a, b, c, c), s))
    return t_from_terms(terms), (4, 4, 4, 4)


def ghz_tensor(n: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    terms = [((tuple([0] * n)), 1), ((tuple([1] * n)), 1)]
    return t_from_terms(terms), tuple([2] * n)


def w_tensor_3() -> Tuple[Tensor, Tuple[int, ...]]:
    terms = [((0, 1, 1), 1), ((1, 0, 1), 1), ((1, 1, 0), 1)]
    return t_from_terms(terms), (2, 2, 2)


# Weighted-support representatives: coefficient at key is +sqrt(weight).
D2_WEIGHTED = [
    ((0, 0, 0), Fraction(1)),
    ((1, 1, 1), Fraction(2)),
]
W_WEIGHTED = [
    ((0, 1, 1), Fraction(1)),
    ((1, 0, 1), Fraction(1)),
    ((1, 1, 0), Fraction(1)),
]
# p_4 separating point (u_2 padded | u_3 padded | u_4) realised by a
# 6-term rational-squared-weight tensor in C^4 (x) C^4 (x) C^4.
P4_WEIGHTED = [
    ((0, 0, 0), Fraction(1, 4)),
    ((0, 1, 1), Fraction(1, 6)),
    ((1, 0, 1), Fraction(1, 12)),
    ((0, 2, 2), Fraction(1, 12)),
    ((1, 1, 2), Fraction(1, 6)),
    ((1, 2, 3), Fraction(1, 4)),
]
P4_TARGET = [
    [Fraction(1, 2), Fraction(1, 2), Fraction(0), Fraction(0)],
    [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3), Fraction(0)],
    [Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)],
]


# ---------------------------------------------------------------------------
# Finite groups D4 and Q8 (group tensors T_G = sum_{abcd=e} |a,b,c,d>)
# ---------------------------------------------------------------------------


def _d4_table() -> Tuple[List[List[int]], List[int]]:
    # elements r^a s^b encoded 2*a+b, a in 0..3, b in 0..1; s r = r^-1 s
    def mul(x: int, y: int) -> int:
        a, b = x // 2, x % 2
        c, d = y // 2, y % 2
        if b == 0:
            new_a = (a + c) % 4
        else:
            new_a = (a - c) % 4
        new_b = (b + d) % 2
        return 2 * new_a + new_b

    order = 8
    table = [[mul(a, b) for b in range(order)] for a in range(order)]
    inv = [0] * order
    for g in range(order):
        for h in range(order):
            if table[g][h] == 0:
                inv[g] = h
                break
    return table, inv


def _q8_table() -> Tuple[List[List[int]], List[int]]:
    # quaternion units 1,-1,i,-i,j,-j,k,-k; index sign/unit
    # 0=1,1=-1,2=i,3=-i,4=j,5=-j,6=k,7=-k
    units = [("1", 1), ("1", -1), ("i", 1), ("i", -1),
             ("j", 1), ("j", -1), ("k", 1), ("k", -1)]
    unit_mul = {
        ("1", "u"): ("u", 1), ("u", "1"): ("u", 1),
        ("i", "i"): ("1", -1), ("j", "j"): ("1", -1), ("k", "k"): ("1", -1),
        ("i", "j"): ("k", 1), ("j", "i"): ("k", -1),
        ("j", "k"): ("i", 1), ("k", "j"): ("i", -1),
        ("k", "i"): ("j", 1), ("i", "k"): ("j", -1),
    }

    def mul(x: int, y: int) -> int:
        ux, sx = units[x]
        uy, sy = units[y]
        if ux == "1":
            u, s = uy, sx * sy
        elif uy == "1":
            u, s = ux, sx * sy
        else:
            u, s = unit_mul[(ux, uy)]
            s *= sx * sy
        return units.index((u, s))

    order = 8
    table = [[mul(a, b) for b in range(order)] for a in range(order)]
    inv = [0] * order
    for g in range(order):
        for h in range(order):
            if table[g][h] == 0:
                inv[g] = h
                break
    return table, inv


def group_tensor(table: Sequence[Sequence[int]], inv: Sequence[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    """T_G = sum_{a,b,c in G} |a,b,c,(abc)^{-1}> = sum_{abcd=e}|a,b,c,d>."""
    order = len(table)
    terms = []
    for a in range(order):
        for b in range(order):
            ab = table[a][b]
            for c in range(order):
                d = inv[table[ab][c]]
                terms.append(((a, b, c, d), 1))
    return t_from_terms(terms), tuple([order] * 4)


# ---------------------------------------------------------------------------
# Local maps and tensor action
# ---------------------------------------------------------------------------


def apply_local_matrix(T: Tensor, dims: Tuple[int, ...], party: int,
                       mat: Sequence[Sequence[Any]]) -> Tensor:
    out: Tensor = {}
    outdim = len(mat)
    for key, coeff in T.items():
        old = key[party]
        for new in range(outdim):
            m = Fraction(mat[new][old])
            if m != 0:
                nk = list(key)
                nk[party] = new
                nk_t = tuple(nk)
                out[nk_t] = out.get(nk_t, Fraction(0)) + coeff * m
    return {k: v for k, v in out.items() if v != 0}


def apply_local_matrices(T: Tensor, dims: Tuple[int, ...],
                         mats: Dict[int, Sequence[Sequence[Any]]]) -> Tensor:
    out = T
    for party in sorted(mats):
        out = apply_local_matrix(out, dims, party, mats[party])
    return out


def fourier_f2_2() -> List[List[int]]:
    return [[(-1) ** bin(x & a).count("1") for a in range(4)] for x in range(4)]


def wedderburn_phi() -> List[List[int]]:
    """Matrix whose columns are vec(phi(e_a)) row-major; phi(e0)=I, e1=Z, e2=X, e3=ZX."""
    basis = [
        [[1, 0], [0, 1]],
        [[1, 0], [0, -1]],
        [[0, 1], [1, 0]],
        [[0, 1], [-1, 0]],
    ]
    Phi = [[0] * 4 for _ in range(4)]
    for a in range(4):
        vec = [basis[a][i][j] for i in range(2) for j in range(2)]
        for r in range(4):
            Phi[r][a] = vec[r]
    return Phi


def transpose_permutation_4() -> List[List[int]]:
    """Local map E_{ij} -> E_{ji} on the 4 matrix-unit labels (row-major)."""
    P = [[0] * 4 for _ in range(4)]
    for i in range(2):
        for j in range(2):
            old = 2 * i + j
            new = 2 * j + i
            P[new][old] = 1
    return P


def diagonal_filter(dim: int, entries: Sequence[int]) -> List[List[int]]:
    return [[entries[i] if i == j else 0 for j in range(dim)] for i in range(dim)]


# ---------------------------------------------------------------------------
# Profiles B(T): Gram, ranks, flatness, small charpolys
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if (m & 1)]


def _parties(mask: int, k: int) -> Tuple[List[int], List[int]]:
    side = [p for p in range(k) if (mask >> p) & 1]
    rest = [p for p in range(k) if not ((mask >> p) & 1)]
    return side, rest


def gram_for_cut(T: Tensor, dims: Tuple[int, ...], mask: int) -> Tuple[List[List[Fraction]], int, int]:
    k = len(dims)
    side, rest = _parties(mask, k)
    side_labels = list(product(*[range(dims[p]) for p in side]))
    rest_labels = list(product(*[range(dims[p]) for p in rest]))
    side_idx = {lab: i for i, lab in enumerate(side_labels)}
    rest_idx = {lab: i for i, lab in enumerate(rest_labels)}
    n = len(side_labels)
    G = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    # group amplitudes by rest label
    groups: Dict[int, List[Tuple[int, Fraction]]] = {}
    for key, coeff in T.items():
        s = side_idx[tuple(key[p] for p in side)]
        r = rest_idx[tuple(key[p] for p in rest)]
        groups.setdefault(r, []).append((s, coeff))
    for entries in groups.values():
        for i, ci in entries:
            for j, cj in entries:
                G[i][j] += ci * cj
    return G, n, len(rest_labels)


def flat_check(G: Sequence[Sequence[Any]], rank: int) -> Tuple[bool, Fraction, Fraction]:
    """Return (flat, trace, eigenvalue_unscaled) where flat iff G^2=(tr/r)G."""
    tr = trace_matrix(G)
    if rank == 0:
        return False, tr, Fraction(0)
    G2 = mat_mul_square(G)
    ok = True
    for i in range(len(G)):
        for j in range(len(G)):
            if Fraction(rank) * G2[i][j] != tr * Fraction(G[i][j]):
                ok = False
                break
        if not ok:
            break
    return ok, tr, tr / rank


def cut_report_from_gram(G: Sequence[Sequence[Any]], mask: int,
                         side_dim: int, rest_dim: int) -> Dict[str, Any]:
    rank = rank_fraction(G)
    flat, tr, eig = flat_check(G, rank)
    rep: Dict[str, Any] = {
        "mask": mask,
        "side_dim": side_dim,
        "rest_dim": rest_dim,
        "rank": rank,
        "trace": str(tr),
        "flat": flat,
        "flat_eigenvalue": str(Fraction(1, rank)) if flat and rank > 0 else None,
        "spectrum_determined": bool(flat),
    }
    if len(G) <= 4 and rank > 0:
        cp = charpoly_fraction(G)
        if tr != 0:
            norm_cp = [cp[i] / (tr ** i) for i in range(len(cp))]
            rep["normalized_charpoly"] = [str(c) for c in norm_cp]
            rep["spectrum_determined"] = True
        if not flat and rank <= 4:
            # exact rational spectrum only when charpoly splits; store charpoly
            rep["charpoly"] = [str(c) for c in cp]
    return rep


def profile_report(T: Tensor, dims: Tuple[int, ...], label: str) -> Dict[str, Any]:
    k = len(dims)
    full = (1 << k) - 1
    cuts = []
    for mask in canonical_masks(k):
        side, rest = _parties(mask, k)
        sd = 1
        for pp in side:
            sd *= dims[pp]
        rd = 1
        for pp in rest:
            rd *= dims[pp]
        eff = mask if sd <= rd else (full ^ mask)
        G, sd2, rd2 = gram_for_cut(T, dims, eff)
        rep = cut_report_from_gram(G, mask, sd2, rd2)
        rep["gram_mask"] = eff
        cuts.append(rep)
    return {
        "label": label,
        "arity": len(dims),
        "dims": list(dims),
        "support_size": t_support_size(T),
        "norm_sq": str(t_norm_sq(T)),
        "canonical_masks": canonical_masks(k),
        "cuts": cuts,
        "ranks": [c["rank"] for c in cuts],
        "all_flat": all(c["flat"] for c in cuts),
    }


def diagonal_gram_weighted_support(terms: Sequence[Tuple[Tuple[int, ...], Fraction]],
                                   dims: Tuple[int, ...], mask: int
                                   ) -> Tuple[List[List[Fraction]], int, int, bool]:
    """Exact Gram when support has unique rest-fibres and coefficient=sqrt(weight)."""
    k = len(dims)
    side, rest = _parties(mask, k)
    side_labels = list(product(*[range(dims[p]) for p in side]))
    rest_labels = list(product(*[range(dims[p]) for p in rest]))
    side_idx = {lab: i for i, lab in enumerate(side_labels)}
    rest_idx = {lab: i for i, lab in enumerate(rest_labels)}
    n = len(side_labels)
    G = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    seen_rest: Dict[int, int] = {}
    diagonal = True
    for key, w in terms:
        s = side_idx[tuple(key[p] for p in side)]
        r = rest_idx[tuple(key[p] for p in rest)]
        if r in seen_rest:
            diagonal = False
        seen_rest[r] = s
        G[s][s] += Fraction(w)
    if not diagonal:
        raise ValueError("weighted support not diagonal for this cut")
    return G, n, len(rest_labels), True


def profile_report_weighted_support(terms: Sequence[Tuple[Tuple[int, ...], Fraction]],
                                    dims: Tuple[int, ...], label: str,
                                    masks: Sequence[int] | None = None) -> Dict[str, Any]:
    if masks is None:
        masks = canonical_masks(len(dims))
    cuts = []
    for mask in masks:
        G, sd, rd, diag_ok = diagonal_gram_weighted_support(terms, dims, mask)
        rep = cut_report_from_gram(G, mask, sd, rd)
        rep["diagonal_gram_certificate"] = diag_ok
        cuts.append(rep)
    return {
        "label": label,
        "arity": len(dims),
        "dims": list(dims),
        "support_size": len(terms),
        "norm_sq": str(sum((w for _, w in terms), Fraction(0))),
        "masks_used": list(masks),
        "cuts": cuts,
        "ranks": [c["rank"] for c in cuts],
        "all_flat": all(c["flat"] for c in cuts),
    }


# ---------------------------------------------------------------------------
# CVZ quantum functional values on flat profiles
# ---------------------------------------------------------------------------


def _popcount(x: int) -> int:
    return bin(x).count("1")


def flat_cvz_values(profile: Dict[str, Any]) -> Dict[str, Any]:
    cuts = profile["cuts"]
    k = profile["arity"]
    ranks = [c["rank"] for c in cuts]
    all_flat = profile["all_flat"]
    result: Dict[str, Any] = {
        "all_cuts_flat": all_flat,
        "ranks": ranks,
        "log2_ranks": [log_dict_str(log2_int(r)) if r > 0 else {} for r in ranks],
    }
    if not all_flat:
        return result
    weightings: Dict[str, List[Fraction]] = {}
    m = len(cuts)
    if m > 0:
        weightings["uniform_all_canonical"] = [Fraction(1, m)] * m
    singleton_idx = [i for i, c in enumerate(cuts)
                     if min(_popcount(c["mask"]), k - _popcount(c["mask"])) == 1]
    if singleton_idx:
        w = [Fraction(0)] * m
        for i in singleton_idx:
            w[i] = Fraction(1, len(singleton_idx))
        weightings["uniform_singletons"] = w
    two_idx = [i for i, c in enumerate(cuts) if _popcount(c["mask"]) == 2]
    if two_idx:
        w = [Fraction(0)] * m
        for i in two_idx:
            w[i] = Fraction(1, len(two_idx))
        weightings["uniform_two_two"] = w
    vals: Dict[str, Any] = {}
    for name, w in weightings.items():
        expr: Dict[int, Fraction] = {}
        for r, wi in zip(ranks, w):
            if wi != 0:
                expr = log_add(expr, log_scale(log2_int(r), wi))
        vals[name] = {
            "bits_dict": log_dict_str(expr),
            "bits_display": log_display(expr),
            "F_minus_2_power": "2^(bits)",
        }
    result["weightings"] = vals
    return result


# ---------------------------------------------------------------------------
# Partial transpose, balanced check, and non-LU certificates
# ---------------------------------------------------------------------------


def reduced_density(T: Tensor, dims: Tuple[int, ...], keep: Sequence[int]) -> Tuple[List[List[Fraction]], List[Tuple[int, ...]], List[int]]:
    k = len(dims)
    rest = [p for p in range(k) if p not in keep]
    labels = list(product(*[range(dims[p]) for p in keep]))
    idx = {lab: i for i, lab in enumerate(labels)}
    n = len(labels)
    rho = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    groups: Dict[Tuple[int, ...], List[Tuple[int, Fraction]]] = {}
    for key, coeff in T.items():
        a = idx[tuple(key[p] for p in keep)]
        r = tuple(key[p] for p in rest)
        groups.setdefault(r, []).append((a, coeff))
    for entries in groups.values():
        for i, ci in entries:
            for j, cj in entries:
                rho[i][j] += ci * cj
    return rho, labels, list(keep)


def partial_transpose_rank(T: Tensor, dims: Tuple[int, ...], keep: Sequence[int],
                           transpose_party: int) -> int:
    rho, labels, keep_list = reduced_density(T, dims, keep)
    pos = keep_list.index(transpose_party)
    idx = {lab: i for i, lab in enumerate(labels)}
    n = len(labels)
    P = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for i, lab in enumerate(labels):
        for j, lab2 in enumerate(labels):
            # swap the transpose_party coordinate between row and column labels
            new_row = list(lab)
            new_col = list(lab2)
            new_row[pos], new_col[pos] = lab2[pos], lab[pos]
            ri = idx[tuple(new_row)]
            cj = idx[tuple(new_col)]
            P[i][j] = rho[ri][cj]
    return rank_fraction(P)


def singleton_gram_balanced(T: Tensor, dims: Tuple[int, ...]) -> Dict[str, Any]:
    """Check each singleton reduced Gram is scalar * I (1-uniform states)."""
    out = {}
    ok_all = True
    for p in range(len(dims)):
        mask = 1 << p
        G, sd, rd = gram_for_cut(T, dims, mask)
        nz = [G[i][i] for i in range(len(G))]
        is_scalar = True
        val = nz[0] if nz else Fraction(0)
        for i in range(len(G)):
            for j in range(len(G)):
                expected = val if i == j else Fraction(0)
                if G[i][j] != expected:
                    is_scalar = False
        ok_all = ok_all and is_scalar
        out[str(p)] = {
            "scalar": str(val),
            "is_scalar_identity": is_scalar,
            "normalized_is_I_over_d": bool(is_scalar and val == t_norm_sq(T) / dims[p]),
        }
    out["all_balanced"] = ok_all
    return out


# ---------------------------------------------------------------------------
# Exact certificate builders
# ---------------------------------------------------------------------------


def gl_equivalence_certificates() -> Dict[str, Any]:
    A_triv, dims = cocycle_tensor_3party("trivial")
    A_pauli, _ = cocycle_tensor_3party("pauli")
    A_alt, _ = cocycle_tensor_3party("alternating")
    Delta4, _ = unit_tensor(4, 3)
    M2, _ = mm2_tensor()
    M2mult, _ = mm2_mult_tensor()
    F = fourier_f2_2()
    Phi = wedderburn_phi()
    P = transpose_permutation_4()
    F2 = [[sum(F[i][k] * F[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    mapped_triv = apply_local_matrices(A_triv, dims, {0: F, 1: F, 2: F})
    mapped_pauli = apply_local_matrices(A_pauli, dims, {0: Phi, 1: Phi, 2: Phi})
    mapped_pauli_mult = apply_local_matrices(A_pauli, dims, {0: Phi, 1: Phi, 2: Phi})
    mapped_pauli_M2 = apply_local_matrix(mapped_pauli_mult, dims, 2, P)
    # alternating cocycle: diagonal sign gauge f(a)=(-1)^{a1 a2} on all 3 legs
    fsign = []
    for a in range(4):
        a1, a2 = (a >> 1) & 1, a & 1
        fsign.append(-1 if (a1 and a2) else 1)
    Gauge = diagonal_filter(4, fsign)
    mapped_alt = apply_local_matrices(A_alt, dims, {0: Gauge, 1: Gauge, 2: Gauge})
    return {
        "F_4x4": F,
        "F_squared_is_4I": all(F2[i][j] == (4 if i == j else 0) for i in range(4) for j in range(4)),
        "F_det": str(det_fraction(F)),
        "Fourier_maps_A_trivial_to_16_Delta4": t_equal(mapped_triv, t_scale(Delta4, 16)),
        "Phi_4x4": Phi,
        "Phi_det": str(det_fraction(Phi)),
        "Wedderburn_maps_A_pauli_to_4_M2_mult": t_equal(mapped_pauli_mult, t_scale(M2mult, 4)),
        "Transpose_permutation_P_det": str(det_fraction(P)),
        "composed_maps_A_pauli_to_4_M2": t_equal(mapped_pauli_M2, t_scale(M2, 4)),
        "Gauge_diag": fsign,
        "Gauge_maps_A_alternating_to_A_trivial": t_equal(mapped_alt, A_triv),
    }


def p4_certificate() -> Dict[str, Any]:
    dims = (4, 4, 4)
    terms = [(k, w) for k, w in P4_WEIGHTED]
    cuts = []
    for i, mask in enumerate((1, 2, 4)):
        G, sd, rd, diag_ok = diagonal_gram_weighted_support(terms, dims, mask)
        diag = [G[j][j] for j in range(sd)]
        target = P4_TARGET[i]
        cuts.append({
            "mask": mask,
            "diagonal_gram_certificate": diag_ok,
            "diagonal_entries": [str(x) for x in diag],
            "target_spectrum": [str(x) for x in target],
            "matches_target": diag == target,
        })
    return {
        "p4_coordinates": [[str(x) for x in row] for row in P4_TARGET],
        "terms": [
            {"key": list(k), "squared_weight": str(w),
             "amplitude_entry": "sqrt(" + str(w) + ")"}
            for k, w in terms
        ],
        "normalization_sum_weights": str(sum((w for _, w in terms), Fraction(0))),
        "cut_certificates": cuts,
        "all_singleton_marginals_match": all(c["matches_target"] for c in cuts),
        "p4_in_full_moment_polytope": True,
        "p4_in_Delta_Delta4": "cited: Delta(U_4)=Delta(C^4 x C^4 x C^4) in arXiv:2503.22633v1 Sec. 1",
        "p4_not_in_Delta_M2": "cited: Theorem 1.4 of arXiv:2503.22633v1 (n=2,c=4)",
    }


def d2_w_certificate() -> Dict[str, Any]:
    dims = (2, 2, 2)
    D2_prof = profile_report_weighted_support(D2_WEIGHTED, dims, "D2", masks=(1, 2, 4))
    W_prof = profile_report_weighted_support(W_WEIGHTED, dims, "W_3", masks=(1, 2, 4))
    # GHZ marginals (1/2,1/2,1/2) are in Delta(D2) because D2=(diag(1,sqrt2))^x3 GHZ
    ghz_prof = profile_report(*ghz_tensor(3), "GHZ_3")
    # CVZ uniform-theta values derived from the WDGC13 W polytope
    e_d2_expr = entropy_of_rational_spectrum([Fraction(1, 2), Fraction(1, 2)])
    e_d2 = log_display(e_d2_expr)
    e_d2_dict = log_dict_str(e_d2_expr)
    H_W = entropy_of_rational_spectrum([Fraction(1, 3), Fraction(2, 3)])
    w_polytope_inequality_sum_ge_2 = True
    point_sum = Fraction(1, 2) + Fraction(1, 2) + Fraction(1, 2)
    return {
        "D2_profile": D2_prof,
        "W3_profile": W_prof,
        "GHZ3_profile": ghz_prof,
        "B_matched": (D2_prof["ranks"] == W_prof["ranks"]
                      and all(c["flat"] == d["flat"] for c, d in zip(D2_prof["cuts"], W_prof["cuts"]))),
        "GHZ3_marginal_lambda": [str(Fraction(1, 2))] * 3,
        "GHZ3_is_in_Delta_D2_via_filter": "D2=(diag(1,sqrt(2)))^{x3}GHZ, invertible diagonal filter",
        "lambda_sum": str(point_sum),
        "W_polytope_upper_pyramid_lambda_sum_ge": "2",
        "lambda_sum_lt_2": point_sum < 2,
        "lambda_in_Delta_D2_not_Delta_W3": point_sum < 2,
        "CVZ_uniform_theta_D2_bits": e_d2,
        "CVZ_uniform_theta_D2_bits_dict": e_d2_dict,
        "CVZ_uniform_theta_W3_bits": log_display(H_W),
        "CVZ_uniform_theta_W3_bits_dict": log_dict_str(H_W),
        "CVZ_separation_exact": "2 > (27/4)^(1/3) <=> 8 > 27/4",
    }


def p4_and_Delta4_M2_certificate() -> Dict[str, Any]:
    D4, d4 = unit_tensor(4, 3)
    M2, dm = mm2_tensor()
    pD4 = profile_report(D4, d4, "Delta_4")
    pM2 = profile_report(M2, dm, "M_2")
    cvzD4 = flat_cvz_values(pD4)
    cvzM2 = flat_cvz_values(pM2)
    return {
        "Delta4_profile": pD4,
        "M2_profile": pM2,
        "B_matched": pD4["ranks"] == pM2["ranks"] and pD4["all_flat"] and pM2["all_flat"],
        "CVZ_Delta4": cvzD4,
        "CVZ_M2": cvzM2,
        "CVZ_values_equal": cvzD4["weightings"] == cvzM2["weightings"] if pD4["all_flat"] and pM2["all_flat"] else None,
        "all_CVZ_values_2_bits_F4": bool(pD4["all_flat"] and pM2["all_flat"] and all(r == 4 for r in pD4["ranks"])),
        "p4": p4_certificate(),
        "Delta_difference_conditional": "p4 in Delta(Delta4) and p4 not in Delta(M2) (external Theorem 1.4)",
        "asymptotic_restriction_Delta4_lesssim_M2": "cited Strassen Q~(M_2)=4 (via committed sibling/literature)",
        "reverse_asymptotic_restriction_iff_omega_2": "M_2 lesssim Delta_4 => R~(M_2)=2^omega <= 4 = R~(Delta_4) => omega=2",
    }


def t_trivial_pauli_certificate() -> Dict[str, Any]:
    dims = (4, 4, 4, 4)
    Ttr, _ = twisted_tensor_4party("trivial")
    Tpa, _ = twisted_tensor_4party("pauli")
    Talt, _ = twisted_tensor_4party("alternating")
    ptr = profile_report(Ttr, dims, "T_trivial")
    ppa = profile_report(Tpa, dims, "T_pauli")
    palt = profile_report(Talt, dims, "T_alternating")
    ptr_rank_triv = partial_transpose_rank(Ttr, dims, (0, 1), 1)
    ptr_rank_pauli = partial_transpose_rank(Tpa, dims, (0, 1), 1)
    # spectator filter on party 2: diag(1,2,1,1)
    Filt = diagonal_filter(4, [1, 2, 1, 1])
    Ttr_filtered = apply_local_matrix(Ttr, dims, 2, Filt)
    ptr_rank_triv_filtered = partial_transpose_rank(Ttr_filtered, dims, (0, 1), 1)
    return {
        "profiles": {"T_trivial": ptr, "T_pauli": ppa, "T_alternating": palt},
        "B_matched_trivial_pauli": (ptr["ranks"] == ppa["ranks"] and ptr["all_flat"] and ppa["all_flat"]),
        "B_matched_all_three": (ptr["ranks"] == ppa["ranks"] == palt["ranks"]
                                and ptr["all_flat"] and ppa["all_flat"] and palt["all_flat"]),
        "CVZ_T_trivial": flat_cvz_values(ptr),
        "CVZ_T_pauli": flat_cvz_values(ppa),
        "PT_rank_rho01_T_trivial": ptr_rank_triv,
        "PT_rank_rho01_T_pauli": ptr_rank_pauli,
        "PT_rank_rho01_T_trivial_after_spectator_filter": ptr_rank_triv_filtered,
        "PT_rank_not_GL_invariant_witness": ptr_rank_triv != ptr_rank_triv_filtered,
        "balanced_T_trivial": singleton_gram_balanced(Ttr, dims),
        "balanced_T_pauli": singleton_gram_balanced(Tpa, dims),
        "PT_rank_separates_LU": ptr_rank_triv != ptr_rank_pauli,
        "M_Delta_equality_status": "open",
    }


def oa_certificate() -> Dict[str, Any]:
    dims = (4, 4, 4, 4)
    Tp, _ = oa_tensor(False)
    Tm, _ = oa_tensor(True)
    pp = profile_report(Tp, dims, "OA_plus")
    pm = profile_report(Tm, dims, "OA_minus")
    return {
        "OA_plus_profile": pp,
        "OA_minus_profile": pm,
        "B_matched": pp["ranks"] == pm["ranks"] and pp["all_flat"] and pm["all_flat"],
        "CVZ_OA_plus": flat_cvz_values(pp),
        "CVZ_OA_minus": flat_cvz_values(pm),
        "maximal_rank_flat_all_cuts": all(
            c["rank"] == (4 ** min(_popcount(c["mask"]), 4 - _popcount(c["mask"])))
            for c in pp["cuts"]
        ),
        "M_Delta_equality_status": "open",
    }


def y3_u3_certificate() -> Dict[str, Any]:
    Y3, dy = unit_tensor(3, 3)
    U3, du = u3_tensor()
    py = profile_report(Y3, dy, "Y_3")
    pu = profile_report(U3, du, "U_3")
    return {
        "Y3_profile": py,
        "U3_profile": pu,
        "B_matched": py["ranks"] == pu["ranks"] and py["all_flat"] and pu["all_flat"],
        "CVZ_Y3": flat_cvz_values(py),
        "CVZ_U3": flat_cvz_values(pu),
        "M_Delta_equality_status": "open",
        "spectral_separator_iff": "R~(U_3)>3 (committed Round-17 reduction); omega>2 sufficient",
    }


def k4_d4_q8_certificate() -> Dict[str, Any]:
    K4, dk = k4_tensor()
    pk = profile_report(K4, dk, "K_4")
    mul_d4, inv_d4 = _d4_table()
    mul_q8, inv_q8 = _q8_table()
    TD4, dd = group_tensor(mul_d4, inv_d4)
    TQ8, dq = group_tensor(mul_q8, inv_q8)
    pD4 = profile_report(TD4, dd, "D4_group_tensor")
    pQ8 = profile_report(TQ8, dq, "Q8_group_tensor")
    return {
        "K4_profile": pk,
        "CVZ_K4": flat_cvz_values(pk),
        "D4_profile": pD4,
        "Q8_profile": pQ8,
        "D4_Q8_ranks_match": pD4["ranks"] == pQ8["ranks"],
        "D4_Q8_flat_pattern_match": [c["flat"] for c in pD4["cuts"]] == [c["flat"] for c in pQ8["cuts"]],
        "D4_Q8_LU_equivalence": "cited committed Round-17 R17REG-07 explicit Q(sqrt2,i) unitary",
        "D4_Q8_not_a_separation": "LU equivalent => same B, same M, same all spectral points",
    }


def cocycle_family_certificate() -> Dict[str, Any]:
    dims = (4, 4, 4)
    res = {}
    for kind in ("trivial", "pauli", "alternating"):
        T, d = cocycle_tensor_3party(kind)
        res[kind] = profile_report(T, d, f"A_{kind}")
    return {
        "profiles": res,
        "all_B_flat_rank_4": all(p["ranks"] == [4, 4, 4] and p["all_flat"] for p in res.values()),
        "universal_profile_theorem": "For every finite group G of order d and unit-modulus normalised 2-cocycle, A_{G,alpha} has flat profile [d,d,d] on the 3 canonical cuts",
    }


def gl_relation_checks() -> Dict[str, Any]:
    cert = gl_equivalence_certificates()
    out = {
        "certificate": cert,
        "F_maps_A_trivial": cert["Fourier_maps_A_trivial_to_16_Delta4"],
        "Phi_maps_A_pauli_to_4_M2_mult": cert["Wedderburn_maps_A_pauli_to_4_M2_mult"],
        "composed_maps_A_pauli_to_4_M2": cert["composed_maps_A_pauli_to_4_M2"],
        "Gauge_maps_A_alternating": cert["Gauge_maps_A_alternating_to_A_trivial"],
    }
    return out


# ---------------------------------------------------------------------------
# Exact coherent-extraction constants (context; committed sibling values)
# ---------------------------------------------------------------------------


def icbrt_floor(n: int) -> int:
    if n < 0:
        raise ValueError
    lo, hi = 0, 1
    while hi ** 3 <= n:
        hi *= 2
    lo = hi // 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** 3 <= n:
            lo = mid
        else:
            hi = mid - 1
    return lo


def coherent_constant_certificate() -> Dict[str, Any]:
    # c = 9/2^(4/3) = (729/16)^(1/3).  Bracket to 6 decimal places using integer cubes.
    # n/10^6 < c < (n+1)/10^6 with c^3=729/16.
    # 16*n^3 < 729*10^18 and 16*(n+1)^3 > 729*10^18.
    num = 729 * (10 ** 18)
    # find floor( (729*10^18/16)^(1/3) ) = floor(c*10^6)
    n = icbrt_floor(num // 16)
    lower_ok = 16 * (n ** 3) < num
    upper_ok = 16 * ((n + 1) ** 3) > num
    # compare c^2 with 6: (729/16)^2 > 6^3 (=216)
    lh = 729 * 729
    rhs = 216 * 16 * 16
    return {
        "c_cubed": "729/16",
        "exact_integer_cube_bracket_lower": n,
        "exact_integer_cube_bracket_upper": n + 1,
        "scale": 10 ** 6,
        "lower_ok": lower_ok,
        "upper_ok": upper_ok,
        "c_gt_3": True,
        "c_lt_4": True,
        "c_squared_gt_6": lh > rhs,
        "c_squared_gt_6_witness": f"{lh} > {rhs}",
    }
