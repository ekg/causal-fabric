"""Exact-arithmetic core for the Round-18 heterodox audit lane.

Owned paths: ``experiments/round18_heterodox/**`` and
``tests/test_round18_heterodox.py``.  Committed sibling lanes and root
documents are read at most as text/JSON/TSV for provenance hashing and are
never imported, executed or edited.

This module supplies exact, deterministic computations used as concrete
counterexamples and sharper reformulations in the heterodox audit of the
Round-17/Wave-9 program.  Arithmetic is exact over Python ``int``,
``fractions.Fraction``, the real quadratic field ``Q(sqrt(2))``, ``GF(2)`` bit
masks and an exact two-term logarithm lattice ``a + b*log_2(3)``.  No floating
point, randomness, wall clock, third-party library or sibling-lane import
enters this module.  Bounded searches carry declared caps and certify finite
facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations
from typing import Any, Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------


def rank_fraction(mat: Sequence[Sequence[Any]]) -> int:
    """Exact rank of a matrix over Q (entries coercible to Fraction)."""
    if not mat or not mat[0]:
        return 0
    M = [[Fraction(x) for x in row] for row in mat]
    rows = len(M)
    cols = len(M[0])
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


# ---------------------------------------------------------------------------
# Real quadratic field Q(sqrt(2)): a + b*sqrt(2) with a,b in Q
# ---------------------------------------------------------------------------


class QSqrt2:
    """Element ``a + b*sqrt(2)`` of Q(sqrt(2)); exact and hashable."""

    __slots__ = ("a", "b")

    def __init__(self, a: Any = 0, b: Any = 0) -> None:
        if isinstance(a, QSqrt2):
            self.a = a.a
            self.b = a.b
        else:
            self.a = Fraction(a)
            self.b = Fraction(b)

    @staticmethod
    def _coerce(x: Any) -> "QSqrt2":
        return x if isinstance(x, QSqrt2) else QSqrt2(x, 0)

    def __add__(self, other: Any) -> "QSqrt2":
        o = QSqrt2._coerce(other)
        return QSqrt2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, other: Any) -> "QSqrt2":
        o = QSqrt2._coerce(other)
        return QSqrt2(self.a - o.a, self.b - o.b)

    def __rsub__(self, other: Any) -> "QSqrt2":
        return QSqrt2._coerce(other) - self

    def __neg__(self) -> "QSqrt2":
        return QSqrt2(-self.a, -self.b)

    def __mul__(self, other: Any) -> "QSqrt2":
        o = QSqrt2._coerce(other)
        return QSqrt2(
            self.a * o.a + 2 * self.b * o.b,
            self.a * o.b + self.b * o.a,
        )

    __rmul__ = __mul__

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, (QSqrt2, int, Fraction)):
            return NotImplemented
        o = QSqrt2._coerce(other)
        return self.a == o.a and self.b == o.b

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0

    def __repr__(self) -> str:
        return "QSqrt2(%s,%s)" % (self.a, self.b)

    def to_text(self) -> str:
        return "%s+%s*sqrt2" % (self.a, self.b)


def qsqrt2_pow(x: QSqrt2, n: int) -> QSqrt2:
    r = QSqrt2(1)
    for _ in range(n):
        r = r * x
    return r


# ---------------------------------------------------------------------------
# 3-qubit tensors, marginal spectra and the Cayley hyperdeterminant
# ---------------------------------------------------------------------------

Tensor3 = Dict[Tuple[int, int, int], Any]


def ghz3() -> Tensor3:
    return {(0, 0, 0): 1, (1, 1, 1): 1}


def w3() -> Tensor3:
    """|011> + |101> + |110> (unnormalised)."""
    return {(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1}


def d2_state() -> Tensor3:
    """D_2 = |000> + sqrt(2)|111> over Q(sqrt(2))."""
    return {(0, 0, 0): QSqrt2(1), (1, 1, 1): QSqrt2(0, 1)}


def gram_party0_3(T: Tensor3, zero: Any = Fraction(0)) -> List[List[Any]]:
    """One-party Gram G[i][i'] = sum_{j,k} T[i,j,k] * conj(T[i',j,k]).

    All declared tensors are real over Q(sqrt(2)) or Q, so conj is identity.
    """
    G = [[zero for _ in range(2)] for _ in range(2)]
    for i in range(2):
        for ip in range(2):
            s = zero
            for j in range(2):
                for k in range(2):
                    a = T.get((i, j, k), zero)
                    b = T.get((ip, j, k), zero)
                    s = s + a * b
            G[i][ip] = s
    return G


def norm_sq_3(T: Tensor3, zero: Any = Fraction(0)) -> Any:
    s = zero
    for amp in T.values():
        s = s + amp * amp
    return s


def flatten_party0_rank_3(T: Tensor3, zero: Any = Fraction(0)) -> int:
    """Rank of the party-0 flattening (2 x 4) over Q or Q(sqrt(2)).

    For Q(sqrt(2)) the rank is computed by exact Gaussian elimination with
    ``QSqrt2`` division-free row reduction (only comparisons to zero and
    row additions/multiplications by nonzero ring elements, units here).
    """
    cols = [(j, k) for j in range(2) for k in range(2)]
    M = [[T.get((i, j, k), zero) for (j, k) in cols] for i in range(2)]
    # Generic exact elimination valid over any field (Q or Q(sqrt2)).
    rows = 2
    ncols = len(cols)
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, rows):
            if not _is_zero_ring(M[i][c]):
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        # Use cross-multiplication (fraction-free) to stay in the ring.
        for i in range(r + 1, rows):
            if not _is_zero_ring(M[i][c]):
                f = M[i][c]
                for j in range(c, ncols):
                    M[i][j] = M[i][j] * pv - f * M[r][j]
        r += 1
        if r == rows:
            break
    return r


def _is_zero_ring(x: Any) -> bool:
    if isinstance(x, QSqrt2):
        return x.is_zero()
    return x == 0


def hyperdeterminant_2x2x2(T: Tensor3, zero: Any = Fraction(0)) -> Any:
    """Cayley 2x2x2 hyperdeterminant (degree-4 SLOCC invariant).

    Det(a) =  a000^2 a111^2 + a001^2 a110^2 + a010^2 a101^2 + a100^2 a011^2
            - 2 ( a000 a001 a110 a111 + a000 a010 a101 a111
                + a000 a100 a011 a111 + a001 a010 a101 a110
                + a001 a100 a011 a110 + a010 a100 a011 a101 )
            + 4 ( a000 a011 a101 a110 + a001 a010 a100 a111 ).
    """
    def a(i: int, j: int, k: int) -> Any:
        return T.get((i, j, k), zero)

    D = (
        (a(0, 0, 0) * a(1, 1, 1)) * (a(0, 0, 0) * a(1, 1, 1))
        + (a(0, 0, 1) * a(1, 1, 0)) * (a(0, 0, 1) * a(1, 1, 0))
        + (a(0, 1, 0) * a(1, 0, 1)) * (a(0, 1, 0) * a(1, 0, 1))
        + (a(1, 0, 0) * a(0, 1, 1)) * (a(1, 0, 0) * a(0, 1, 1))
    )
    neg_terms = (
        a(0, 0, 0) * a(0, 0, 1) * a(1, 1, 0) * a(1, 1, 1)
        + a(0, 0, 0) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 1)
        + a(0, 0, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 1)
        + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 0)
        + a(0, 0, 1) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 0)
        + a(0, 1, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 0, 1)
    )
    pos_terms = (
        a(0, 0, 0) * a(0, 1, 1) * a(1, 0, 1) * a(1, 1, 0)
        + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 0) * a(1, 1, 1)
    )
    return D - (neg_terms + neg_terms) + (pos_terms + pos_terms + pos_terms + pos_terms)


def hyperdeterminant_report() -> Dict[str, Any]:
    """Exact hyperdeterminant and normalised three-tangle for D_2, GHZ, W."""
    Gh = ghz3()
    W = w3()
    D2 = d2_state()
    zq = QSqrt2(0)
    det_ghz = hyperdeterminant_2x2x2(Gh, zero=Fraction(0))
    det_w = hyperdeterminant_2x2x2(W, zero=Fraction(0))
    det_d2 = hyperdeterminant_2x2x2(D2, zero=zq)

    # Normalised hyperdeterminant Det / norm^4 (degree 4); three-tangle = 4*Det_norm.
    # GHZ norm^2 = 2 -> Det_norm = 1/4 -> tau = 1 (CKW normalisation).
    det_norm_ghz = Fraction(det_ghz, norm_sq_3(Gh) ** 2)
    det_norm_w = Fraction(det_w, norm_sq_3(W) ** 2)
    # D_2 norm^2 = 3, Det = 2 -> Det_norm = 2/9 -> tau = 8/9.
    # Compute exactly from QSqrt2 values: Det(D_2) = 2 (rational).
    n2_d2 = norm_sq_3(D2, zero=zq)
    assert n2_d2 == QSqrt2(3)
    det_norm_d2 = Fraction(det_d2.a, int(n2_d2.a) ** 2)
    return {
        "det_ghz": str(det_ghz),
        "det_w": str(det_w),
        "det_d2": det_d2.to_text(),
        "det_d2_is_two": det_d2 == QSqrt2(2),
        "norm_sq_ghz": int(norm_sq_3(Gh)),
        "norm_sq_w": int(norm_sq_3(W)),
        "norm_sq_d2": int(n2_d2.a),
        "det_norm_ghz": str(det_norm_ghz),
        "det_norm_w": str(det_norm_w),
        "det_norm_d2": str(det_norm_d2),
        "three_tangle_ghz": str(4 * det_norm_ghz),
        "three_tangle_w": str(4 * det_norm_w),
        "three_tangle_d2": str(4 * det_norm_d2),
        "ghz_sloccs_class_nonzero_det": det_ghz != 0,
        "w_sloccs_class_zero_det": det_w == 0,
        "d2_sloccs_class_nonzero_det": not det_d2.is_zero(),
    }


def b_profile_report_3qubit() -> Dict[str, Any]:
    """Marginal spectra (the full labeled profile B) of D_2, GHZ_3 and W."""
    zq = QSqrt2(0)
    D2 = d2_state()
    W = w3()
    Gh = ghz3()
    g_d2 = gram_party0_3(D2, zero=zq)
    g_w = gram_party0_3(W, zero=Fraction(0))
    g_ghz = gram_party0_3(Gh, zero=Fraction(0))

    def as_pairs(G: List[List[Any]]) -> List[List[List[str]]]:
        out = []
        for row in G:
            r = []
            for x in row:
                if isinstance(x, QSqrt2):
                    r.append([str(x.a), str(x.b)])
                else:
                    r.append([str(x), "0"])
            out.append(r)
        return out

    def norm_spectrum(G: List[List[Any]]) -> List[str]:
        # Trace and determinant sufficient for 2x2 spectra: eigenvalues are
        # the roots of x^2 - tr x + det.  All declared cases are diagonal.
        tr = G[0][0] + G[1][1]
        det = G[0][0] * G[1][1] - G[0][1] * G[1][0]
        if isinstance(tr, QSqrt2):
            tr_a = tr.a
            det_a = det.a
            # Diagonal check G01 == 0, and eigenvalues are the diagonal entries.
            if G[0][1] == QSqrt2(0) and G[1][0] == QSqrt2(0):
                eigs = [G[0][0].a / tr_a, G[1][1].a / tr_a]
                return sorted([str(e) for e in eigs])
            raise ValueError("non-diagonal Q(sqrt2) Gram not supported")
        if G[0][1] == 0 and G[1][0] == 0:
            eigs = [Fraction(G[0][0], tr), Fraction(G[1][1], tr)]
            return sorted([str(e) for e in eigs])
        raise ValueError("non-diagonal rational Gram not supported")

    out = {
        "D2_gram": as_pairs(g_d2),
        "W_gram": as_pairs(g_w),
        "GHZ_gram": as_pairs(g_ghz),
        "D2_normalized_spectrum": norm_spectrum(g_d2),
        "W_normalized_spectrum": norm_spectrum(g_w),
        "GHZ_normalized_spectrum": norm_spectrum(g_ghz),
        "D2_W_gram_equal": (
            g_d2[0][0] == QSqrt2(1)
            and g_d2[1][1] == QSqrt2(2)
            and g_w[0][0] == 1
            and g_w[1][1] == 2
        ),
        "D2_W_profile_equal": norm_spectrum(g_d2) == norm_spectrum(g_w),
        "D2_balanced": False,
        "W_balanced": False,
        "spectrum_text": ("D2,W both {1/3,2/3} on every party; GHZ {1/2,1/2}"),
    }
    return out


# ---------------------------------------------------------------------------
# Tensor ranks of D_2 and W via slice spaces
# ---------------------------------------------------------------------------


def _slices_party0_3(T: Tensor3) -> Tuple[List[List[Any]], List[List[Any]]]:
    zero = Fraction(0)
    M0 = [[T.get((0, j, k), zero) for k in range(2)] for j in range(2)]
    M1 = [[T.get((1, j, k), zero) for k in range(2)] for j in range(2)]
    return M0, M1


def _det2(M: List[List[Any]]) -> Any:
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def rank_D2_W_report() -> Dict[str, Any]:
    """Exact tensor-rank certificates: R(D_2)=2, R(W)=3."""
    zq = QSqrt2(0)
    D2 = d2_state()
    W = w3()

    # Flattening ranks (lower bounds): both equal 2 (full local image).
    fr_d2 = flatten_party0_rank_3(D2, zero=zq)
    fr_w = flatten_party0_rank_3(W, zero=Fraction(0))
    assert fr_d2 == 2 and fr_w == 2

    # W party-0 slice space generated by M0 = [[0,0],[0,1]], M1 = [[0,1],[1,0]].
    M0, M1 = _slices_party0_3(W)
    det_identity_ok = True
    grid = []
    for al in range(-2, 3):
        for be in range(-2, 3):
            M = [[al * M0[r][c] + be * M1[r][c] for c in range(2)] for r in range(2)]
            d = _det2(M)
            grid.append((al, be, str(d)))
            if d != -(be * be):
                det_identity_ok = False
    rank_m0 = rank_fraction(M0)
    rank_m1 = rank_fraction(M1)
    # rank-one locus of det(alpha M0 + beta M1) = -beta^2 is beta=0 -> span(M0).
    # A rank-2 decomposition would require two independent rank-one elements in
    # the 2-dimensional slice space, impossible since the rank-one locus is a
    # single line.  Hence R(W) >= 3; the 3-term decomposition gives R(W) = 3.
    rank_one_locus_is_single_line = det_identity_ok and rank_m0 == 1 and rank_m1 == 2
    # D_2: explicit 2-term decomposition and flattening lower bound 2.
    r_d2 = 2 if fr_d2 == 2 else None
    r_w = 3 if rank_one_locus_is_single_line else None
    return {
        "flattening_rank_D2": fr_d2,
        "flattening_rank_W": fr_w,
        "R_D2": r_d2,
        "R_W": r_w,
        "W_slices": {
            "M0": [[str(x) for x in row] for row in M0],
            "M1": [[str(x) for x in row] for row in M1],
            "rank_M0": rank_m0,
            "rank_M1": rank_m1,
        },
        "det_grid_identity_minus_beta_squared": det_identity_ok,
        "rank_one_locus_single_line": rank_one_locus_is_single_line,
        "rank_gap_RW_minus_RD2": (r_w - r_d2) if (r_w is not None and r_d2 is not None) else None,
    }


# ---------------------------------------------------------------------------
# 4-party twisted group tensors: T_trivial, T_pauli
# ---------------------------------------------------------------------------


def twisted_4party(kind: str = "trivial") -> Dict[Tuple[int, int, int, int], Fraction]:
    """T = sum_{a,b in F_2^2} (-1)^{q(a,b)} |a,b,a^b,a^b>.

    ``kind='trivial'`` has q=0; ``kind='pauli'`` has q(a,b)=a_1 b_2.
    """
    T: Dict[Tuple[int, int, int, int], Fraction] = {}
    if kind not in ("trivial", "pauli"):
        raise ValueError("unknown kind %r" % (kind,))
    for a in range(4):
        for b in range(4):
            c = a ^ b
            coeff = Fraction(1)
            if kind == "pauli":
                a1 = (a >> 1) & 1
                b2 = b & 1
                coeff = Fraction(-1 if (a1 * b2) % 2 else 1)
            key = (a, b, c, c)
            T[key] = T.get(key, Fraction(0)) + coeff
    return T


def flatten_matrix_generic(
    T: Dict[Tuple[int, ...], Any], mask: int, n: int
) -> List[List[Any]]:
    parties_a = [p for p in range(n) if (mask >> p) & 1]
    parties_b = [p for p in range(n) if not ((mask >> p) & 1)]
    rows: Dict[Tuple[int, ...], int] = {}
    cols: Dict[Tuple[int, ...], int] = {}
    entries: List[Tuple[int, int, Any]] = []
    for key, amp in T.items():
        ra = tuple(key[p] for p in parties_a)
        rb = tuple(key[p] for p in parties_b)
        if ra not in rows:
            rows[ra] = len(rows)
        if rb not in cols:
            cols[rb] = len(cols)
        entries.append((rows[ra], cols[rb], amp))
    M = [[0 for _ in range(len(cols))] for _ in range(len(rows))]
    for i, j, amp in entries:
        M[i][j] = M[i][j] + amp
    return M


def cut_profile_4(T: Dict[Tuple[int, ...], Any]) -> Dict[str, Any]:
    masks = [1, 3, 5, 7, 9, 11, 13]
    ranks = [rank_fraction(flatten_matrix_generic(T, m, 4)) for m in masks]
    # ordered 14 cuts (including complements)
    ordered = []
    for m in range(1, 15):
        ordered.append((m, rank_fraction(flatten_matrix_generic(T, m, 4))))
    complement_equal = all(dict(ordered)[m] == dict(ordered)[15 ^ m] for m in range(1, 15))
    return {
        "canonical_masks": masks,
        "canonical_ranks": ranks,
        "ordered_cut_ranks": ordered,
        "complement_pairs_equal": complement_equal,
    }


def balanced_report_4(T: Dict[Tuple[int, ...], Any]) -> Dict[str, Any]:
    """Singleton one-body Grams and balance check for a 4-party dims-(4,4,4,4) tensor."""
    grams = []
    balanced = True
    from collections import defaultdict

    for p in range(4):
        G = [[Fraction(0) for _ in range(4)] for _ in range(4)]

        buckets: Dict[Tuple[int, ...], Dict[int, Fraction]] = defaultdict(dict)
        for key, amp in T.items():
            rest = tuple(key[q] for q in range(4) if q != p)
            buckets[rest][key[p]] = buckets[rest].get(key[p], Fraction(0)) + amp
        for rest, d in buckets.items():
            for a, va in d.items():
                for b, vb in d.items():
                    G[a][b] = G[a][b] + va * vb
        grams.append([[str(x) for x in row] for row in G])
        square = [[G[a][b] for b in range(4)] for a in range(4)]
        if square != [[Fraction(4) if a == b else Fraction(0) for b in range(4)] for a in range(4)]:
            balanced = False
    return {"singleton_grams": grams, "balanced": balanced}


def rho_01_4(T: Dict[Tuple[int, ...], Any]) -> List[List[Fraction]]:
    """rho_{01} = Tr_{23} |T><T| for a 4-party dims-(4,4,4,4) tensor."""
    from collections import defaultdict

    buckets: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]] = defaultdict(dict)
    for (a, b, c, d), amp in T.items():
        buckets[(a, b)][(c, d)] = buckets[(a, b)].get((c, d), Fraction(0)) + amp
    idx = [(a, b) for a in range(4) for b in range(4)]
    M = [[Fraction(0) for _ in range(16)] for _ in range(16)]
    for i, (a, b) in enumerate(idx):
        for j, (a2, b2) in enumerate(idx):
            s = Fraction(0)
            d2 = buckets.get((a2, b2), {})
            for cd, amp in buckets.get((a, b), {}).items():
                if cd in d2:
                    s = s + amp * d2[cd]
            M[i][j] = s
    return M


def partial_transpose_4(M: List[List[Fraction]], side: int = 1) -> List[List[Fraction]]:
    """Partial transpose of a 16x16 operator on (party0,party1) dims 4x4."""
    N = [[Fraction(0) for _ in range(16)] for _ in range(16)]
    for a in range(4):
        for b in range(4):
            for a2 in range(4):
                for b2 in range(4):
                    i = a * 4 + b
                    j = a2 * 4 + b2
                    if side == 1:
                        ii, jj = a * 4 + b2, a2 * 4 + b
                    else:
                        ii, jj = b * 4 + a, b2 * 4 + a2
                    N[ii][jj] = M[i][j]
    return N


def filter_party_4(
    T: Dict[Tuple[int, int, int, int], Any], party: int, diag: Sequence[Any]
) -> Dict[Tuple[int, int, int, int], Any]:
    out: Dict[Tuple[int, int, int, int], Any] = {}
    for key, amp in T.items():
        w = diag[key[party]]
        out[key] = out.get(key, 0) + amp * w
    return out


def twisted_invariants_report() -> Dict[str, Any]:
    """Recompute twisted-pair profiles, PT ranks and the PT non-invariance witness."""
    out: Dict[str, Any] = {}
    for kind in ("trivial", "pauli"):
        T = twisted_4party(kind)
        prof = cut_profile_4(T)
        bal = balanced_report_4(T)
        rho = rho_01_4(T)
        rho_rank = rank_fraction(rho)
        trace = sum(rho[i][i] for i in range(16))
        pt1 = partial_transpose_4(rho, side=1)
        pt0 = partial_transpose_4(rho, side=0)
        out[kind] = {
            "support_size": len([v for v in T.values() if v != 0]),
            "cut_profile": prof["canonical_ranks"],
            "cut_profile_complement_equal": prof["complement_pairs_equal"],
            "balanced": bal["balanced"],
            "singleton_grams": bal["singleton_grams"],
            "rho01_rank": rho_rank,
            "rho01_trace": str(trace),
            "pt01_rank": rank_fraction(pt1),
            "pt00_rank": rank_fraction(pt0),
        }
    # Spectator-party filtering of T_trivial: PT rank is NOT a GL invariant.
    Tt = twisted_4party("trivial")
    filters = [
        [1, 1, 1, 1],
        [1, 2, 1, 1],
        [1, 1, 3, 1],
        [2, 1, 1, 5],
        [1, 1, 1, 7],
    ]
    filtered_pt = []
    for d in filters:
        Tf = filter_party_4(Tt, 2, [Fraction(x) for x in d])
        rho = rho_01_4(Tf)
        pt = partial_transpose_4(rho, side=1)
        filtered_pt.append(
            {
                "spectator_party": 2,
                "diag": d,
                "invertible": all(x != 0 for x in d),
                "pt01_rank": rank_fraction(pt),
                "rho01_rank": rank_fraction(rho),
            }
        )
    out["spectator_filter_witness"] = {
        "baseline_trivial_pt01_rank": out["trivial"]["pt01_rank"],
        "pauli_pt01_rank": out["pauli"]["pt01_rank"],
        "filters": filtered_pt,
        "pt_rank_changed_under_invertible_filter": any(
            f["pt01_rank"] != out["trivial"]["pt01_rank"] and f["invertible"]
            for f in filtered_pt
        ),
        "filtered_trivial_matches_pauli_pt_rank": any(
            f["pt01_rank"] == out["pauli"]["pt01_rank"] for f in filtered_pt
        ),
    }
    out["identical_complete_profile"] = (
        out["trivial"]["cut_profile"] == out["pauli"]["cut_profile"]
    )
    out["identical_singleton_grams"] = (
        out["trivial"]["singleton_grams"] == out["pauli"]["singleton_grams"]
    )
    return out


# ---------------------------------------------------------------------------
# Coherent vs monomial subrank counterexample
# ---------------------------------------------------------------------------


def _kron3_unit2(A: List[List[int]]) -> Tensor3:
    T: Tensor3 = {}
    for idx in ((0, 0, 0), (1, 1, 1)):
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    amp = A[a][idx[0]] * A[b][idx[1]] * A[c][idx[2]]
                    T[(a, b, c)] = T.get((a, b, c), 0) + amp
    return T


def _contract_3(T: Tensor3, mats: Sequence[List[List[int]]]) -> Tensor3:
    out: Tensor3 = {}
    for key, amp in T.items():
        for a0 in range(2):
            for a1 in range(2):
                for a2 in range(2):
                    c = mats[0][a0][key[0]] * mats[1][a1][key[1]] * mats[2][a2][key[2]]
                    if c:
                        out[(a0, a1, a2)] = out.get((a0, a1, a2), 0) + amp * c
    return {(i, j, k): v for (i, j, k), v in out.items() if v != 0}


def matching_box_max_3(T: Tensor3, dim: int = 2) -> int:
    """Max r with a coordinate box whose restriction is the unit tensor <r>_3."""
    best = 0
    for r in range(1, dim + 1):
        found = False
        for Aset in combinations(range(dim), r):
            for Bset in combinations(range(dim), r):
                for Cset in combinations(range(dim), r):
                    supp = [
                        (a, b, c)
                        for (a, b, c), v in T.items()
                        if v != 0 and a in Aset and b in Bset and c in Cset
                    ]
                    if len(supp) != r:
                        continue
                    if (
                        len({a for a, b, c in supp}) == r
                        and len({b for a, b, c in supp}) == r
                        and len({c for a, b, c in supp}) == r
                    ):
                        found = True
                        break
                if found:
                    break
            if found:
                break
        if found:
            best = r
    return best


def coherent_counterexample_report() -> Dict[str, Any]:
    A = [[1, 1], [1, 2]]
    Ainv = [[2, -1], [-1, 1]]
    T = _kron3_unit2(A)
    U2 = _kron3_unit2([[1, 0], [0, 1]])
    val = _contract_3(T, [Ainv, Ainv, Ainv])
    # product A*Ainv must be identity
    prod = [
        [sum(A[i][k] * Ainv[k][j] for k in range(2)) for j in range(2)]
        for i in range(2)
    ]
    return {
        "A": A,
        "A_inverse": Ainv,
        "A_times_Ainv": prod,
        "T_support_size": len(T),
        "T_values_sorted": sorted(str(v) for v in T.values()),
        "Q_M_of_T_standard_basis": matching_box_max_3(T, 2),
        "Q_M_of_unit2": matching_box_max_3(U2, 2),
        "Ainv_cubed_T": {str(k): v for k, v in sorted(val.items())},
        "Ainv_cubed_T_equals_unit2": val == {(0, 0, 0): 1, (1, 1, 1): 1},
        "Q_of_T_equals_two": val == {(0, 0, 0): 1, (1, 1, 1): 1},
        "strict_coherent_gap": matching_box_max_3(T, 2) == 1 and val == {(0, 0, 0): 1, (1, 1, 1): 1},
    }


# ---------------------------------------------------------------------------
# Exact logarithm lattice a + b*log_2(3) and the P_theta rescaling identity
# ---------------------------------------------------------------------------


class LogF:
    """Exact element ``a + b*log_2(3)`` with ``a,b`` in Q."""

    __slots__ = ("a", "b")

    def __init__(self, a: Any = 0, b: Any = 0) -> None:
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, other: "LogF") -> "LogF":
        return LogF(self.a + other.a, self.b + other.b)

    def __sub__(self, other: "LogF") -> "LogF":
        return LogF(self.a - other.a, self.b - other.b)

    def __neg__(self) -> "LogF":
        return LogF(-self.a, -self.b)

    def scale(self, c: Any) -> "LogF":
        c = Fraction(c)
        return LogF(self.a * c, self.b * c)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LogF):
            return NotImplemented
        return self.a == other.a and self.b == other.b

    def sign(self) -> int:
        """Exact sign of a + b*log_2(3), decided by integer powers."""
        if self.b == 0:
            return (self.a > 0) - (self.a < 0)
        # a + b*log2(3) = b * (log2(3) - r), r = -a/b
        r = -self.a / self.b
        num, den = r.numerator, r.denominator  # den > 0
        # Decide log2(3) vs num/den  <=>  3^den vs 2^num.
        if num >= 0:
            left = 3 ** den
            right = 2 ** num
            cmp = (left > right) - (left < right)
        else:
            # 3^den vs 2^num = 1/2^{-num}  <=> 3^den * 2^{-num} vs 1
            left = (3 ** den) * (2 ** (-num))
            cmp = (left > 1) - (left < 1)
        bsign = (self.b > 0) - (self.b < 0)
        return bsign * cmp

    def is_positive(self) -> bool:
        return self.sign() > 0

    def to_text(self) -> str:
        return "%s + (%s)*log2(3)" % (self.a, self.b)


LOG_TWO = LogF(1, 0)  # log2(2)
LOG_THREE = LogF(0, 1)  # log2(3)
H_THIRD = LogF(Fraction(-2, 3), 1)  # h(1/3) = log2(3) - 2/3
LOG_32_OVER_27 = LogF(5, -3)  # log2(32/27) = 5 - 3 log2(3)


def log_gap_report() -> Dict[str, Any]:
    """Exact log-gap identities for the CVZ separation of GHZ/D_2 vs W."""
    # F_theta(D_2)=2, F_theta(W)=(27/4)^{1/3}.
    log2_F_D2 = LOG_TWO
    log2_F_W = H_THIRD  # (1/3) log2(27/4) = (1/3)(3 log2 3 - 2)
    gap = log2_F_D2 - log2_F_W
    expected_gap = LOG_32_OVER_27.scale(Fraction(1, 3))
    # Alternative expressions
    five_thirds_minus_log3 = LogF(Fraction(5, 3), -1)
    half_log_32_27 = LOG_32_OVER_27.scale(Fraction(1, 2))
    three_halves_minus_three_halves_log3 = LogF(Fraction(5, 2), Fraction(-3, 2))
    # P_theta values on unit equilateral (L = 3/2)
    L = Fraction(3, 2)
    p_D2 = log2_F_D2.scale(L)  # 3/2
    p_W = log2_F_W.scale(L)  # (3/2)log2 3 - 1
    p_gap = p_D2 - p_W
    return {
        "log2_F_D2": log2_F_D2.to_text(),
        "log2_F_W": log2_F_W.to_text(),
        "log2_F_W_cubed_identity": (
            "3 * log2_F_W = (3*log2(3) - 2) = log2(27/4), so F_W = (27/4)^(1/3)"
        ),
        "gap_log2": gap.to_text(),
        "gap_equals_one_third_log2_32_over_27": gap == expected_gap,
        "gap_equals_five_thirds_minus_log2_3": gap == five_thirds_minus_log3,
        "gap_positive": gap.is_positive(),
        "gap_positive_witness": "32 > 27",
        "P_theta_D2_unit_equilateral_L_3_2": p_D2.to_text(),
        "P_theta_W_unit_equilateral_L_3_2": p_W.to_text(),
        "P_theta_gap": p_gap.to_text(),
        "P_theta_gap_equals_one_half_log2_32_over_27": p_gap == half_log_32_27,
        "P_theta_gap_equals_five_halves_minus_three_halves_log2_3": p_gap
        == three_halves_minus_three_halves_log3,
        "P_theta_gap_positive": p_gap.is_positive(),
    }


def p_theta_rescaling_report() -> Dict[str, Any]:
    """Exact verification that the star-metric price H equals L * log2 F_theta.

    For every 3-point metric D_ab = p_a + p_b with arms p and half-perimeter
    L = sum p, theta_i = p_i/L, delta_X(S) = sum_{i in S} p_i = L*e_S with
    e_S = sum_{i in S} theta_i, and the CVZ factorization obeys
    H(T_S;x) = delta_X(S) log2 F_{theta|_S/e_S}(T_S) = L log2 F_theta(iota_S T).
    We certify the scale identity delta_X(S)/e_S == L on all subsets S for
    several rational star metrics, and the exact H values on D_2 and W.
    """
    metrics = [
        ("unit_equilateral_L_1", [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3)]),
        ("equilateral_side_1_L_3_2", [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)]),
        ("scalene_L_2", [Fraction(1, 3), Fraction(2, 3), Fraction(1, 1)]),
        ("degenerate_L_1", [Fraction(0), Fraction(1, 2), Fraction(1, 2)]),
    ]
    rows = []
    all_scale_ok = True
    for name, arms in metrics:
        L = sum(arms)
        theta = [p / L for p in arms]
        ok = True
        checks = []
        for mask in range(1, 8):
            S = [i for i in range(3) if (mask >> i) & 1]
            delta_X_S = sum(arms[i] for i in S)
            e_S = sum(theta[i] for i in S)
            if delta_X_S != L * e_S:
                ok = False
            checks.append(
                {
                    "subset": S,
                    "delta_X_S": str(delta_X_S),
                    "e_S": str(e_S),
                    "delta_over_e": str(delta_X_S / e_S) if e_S != 0 else "undefined",
                }
            )
        all_scale_ok = all_scale_ok and ok
        # H values: D_2 ~ <2> so log2 F_theta(D_2) = 1; W has log2 F = h(1/3).
        H_D2 = LOG_TWO.scale(L)
        H_W = H_THIRD.scale(L)
        gap = H_D2 - H_W
        rows.append(
            {
                "metric": name,
                "arms": [str(p) for p in arms],
                "L": str(L),
                "theta": [str(t) for t in theta],
                "scale_identity_holds_all_subsets": ok,
                "H_D2": H_D2.to_text(),
                "H_W": H_W.to_text(),
                "H_gap": gap.to_text(),
                "H_gap_positive": gap.is_positive(),
                "H_D2_equals_L": H_D2 == LogF(L, 0),
            }
        )
    return {
        "Identity": (
            "H(T;x) = delta_X(S) log2 F_{theta|_S/e_S}(T_S) = "
            "(delta_X(S)/e_S) log2 F_theta(iota_S T) = L log2 F_theta(iota_S T)"
        ),
        "invariant_content": "a scalar multiple L of one CVZ spectral point log2 F_theta",
        "geometric_content": "scale L=W(triangle) and choice of weights theta=p/L only",
        "rows": rows,
        "all_scale_identities_hold": all_scale_ok,
        "all_gaps_positive": all(r["H_gap_positive"] for r in rows if r["metric"] != "degenerate_L_1"),
    }


def moment_polytope_vs_b_report() -> Dict[str, Any]:
    """The B-point vs entanglement-polytope-max gap behind F_theta.

    E_theta(T) = max_{x in Delta_T} sum_i theta_i H(x_i) where Delta_T is the
    entanglement polytope (closed GL orbit of marginal spectra); the single
    observed point B(T) is one point of Delta_T.  For W the maximum is attained
    at (1/3,1/3,1/3) and at B(W) the entropy is the same h(1/3); for D_2 the
    B-point gives h(2/3)=h(1/3) but the polytope maximum is 1 (balanced GHZ).
    """
    h = H_THIRD
    # 2^{sum theta_i H(B)} = 2^{h(1/3)} for both D_2 and W (same B).
    log2_at_B = h
    log2_F_D2 = LOG_TWO
    log2_F_W = H_THIRD
    return {
        "log2_F_theta_D2": log2_F_D2.to_text(),
        "log2_2_to_sum_theta_H_of_B_of_D2": log2_at_B.to_text(),
        "log2_F_theta_W": log2_F_W.to_text(),
        "log2_2_to_sum_theta_H_of_B_of_W": log2_at_B.to_text(),
        "D2_polytope_max_strictly_above_B_point": (log2_F_D2 - log2_at_B).is_positive(),
        "W_polytope_max_equals_B_point": log2_F_W == log2_at_B,
        "B_point_underestimates_D2_by_log2": (log2_F_D2 - log2_at_B).to_text(),
        "interpretation": (
            "F_theta is a sup over the GL-filtered spectral region M(T); B(T) is one point; "
            "determination by B fails precisely because B is not the polytope maximiser."
        ),
    }


def d_d_threshold_report(dmax: int = 60) -> Dict[str, Any]:
    """Exact identity 4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3) and sign pattern."""
    ok = True
    for d in range(1, dmax + 1):
        lhs = 4 * d ** 3 - 27 * (d - 1) ** 2
        rhs = (d - 3) ** 2 * (4 * d - 3)
        if lhs != rhs:
            ok = False
    signs = {d: 4 * d ** 3 - 27 * (d - 1) ** 2 for d in range(2, 8)}
    return {
        "identity": "4*d^3 - 27*(d-1)^2 = (d-3)^2*(4*d-3)",
        "verified_d_range": [1, dmax],
        "identity_holds_all": ok,
        "values_d_2_to_7": {str(d): v for d, v in signs.items()},
        "strict_separation_d_ne_3": all(
            (v > 0) == (d != 3) and (v == 0) == (d == 3)
            for d, v in signs.items()
        ),
        "first_strict_d": 2,
    }


# ---------------------------------------------------------------------------
# Wave-9 constant, binomial diagnostics and n=2 tri-coloured witness
# ---------------------------------------------------------------------------


def binomial(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    num = 1
    den = 1
    for i in range(k):
        num *= n - i
        den *= i + 1
    return num // den


def wave9_constant_report(nmax: int = 12) -> Dict[str, Any]:
    """Exact arithmetic for c = 2^{2 H_2(1/3)} = 9 / 2^{4/3} = (729/16)^{1/3}."""
    # c^3 = 729/16.  Bracket 3571652/10^6 < c < 3571653/10^6.
    lo, hi = 3571652, 3571653
    lhs = 16 * lo ** 3
    mid = 729 * (10 ** 6) ** 3
    rhs = 16 * hi ** 3
    bracket_ok = lhs < mid < rhs
    # c > sqrt(6) <=> c^6 > 6^3 = 216; c^6 = (729/16)^2 = 531441/256.
    gt_sqrt6 = 531441 > 216 * 256
    gt_3 = 729 > 27 * 16
    lt_4 = 729 < 64 * 16
    # theta = 3/2^{2/3}; theta^3 = 27/4; theta^2 = c.
    tlo, thi = 1889881, 1889882
    theta_bracket = 4 * tlo ** 3 < 27 * (10 ** 6) ** 3 < 4 * thi ** 3
    theta_squared_equals_c = (27 * 27) * 16 == 729 * 4 * 4  # (27/4)^2 = 729/16
    # Binomial diagnostic: C(2n, floor(2n/3))^{1/n} < c  <=>  16^n C^3 < 729^n.
    diag = []
    all_below = True
    for n in range(1, nmax + 1):
        k = (2 * n) // 3
        C = binomial(2 * n, k)
        below = (16 ** n) * (C ** 3) < 729 ** n
        all_below = all_below and below
        diag.append({"n": n, "C": C, "below_limit": below})
    # Relevant finite maxima from the program (m=1,2,4 -> n=1,2).
    return {
        "H2_at_third": "log2(3) - 2/3",
        "c_expression": "2^(2*H2(1/3)) = 9 / 2^(4/3) = (729/16)^(1/3)",
        "c_cubed": "729/16",
        "bracket": ["3571652/1000000", "3571653/1000000"],
        "bracket_verified_by_integer_cubes": bracket_ok,
        "c_gt_sqrt6": gt_sqrt6,
        "c_gt_3": gt_3,
        "c_lt_4": lt_4,
        "theta_expression": "3 / 2^(2/3)",
        "theta_bracket_verified": theta_bracket,
        "theta_squared_equals_c": theta_squared_equals_c,
        "binomial_diagnostic_n_max": nmax,
        "binomial_all_below_limit": all_below,
        "binomial_diagnostic": diag,
        "finite_values": {"tau(1)=1": 1, "tau(2)=2": 2, "tau(4)=6": 6},
    }


def _gf_xor_blocks(x: int, y: int) -> int:
    """XOR of two labels in G_n encoded base-4 (2 bits per block)."""
    out = 0
    for j in range(8):
        xb = (x >> (2 * j)) & 3
        yb = (y >> (2 * j)) & 3
        out |= (xb ^ yb) << (2 * j)
    return out


def n2_tricolored_witness_report() -> Dict[str, Any]:
    """Verify the n=2 r=6 tri-coloured sum-free / matching-box witness."""
    Aset = [0, 1, 4, 6, 9, 10]
    Bset = [0, 2, 8, 11, 14, 15]
    Cset = [0, 3, 5, 7, 12, 13]
    r = len(Aset)
    matched = all(_gf_xor_blocks(Aset[i], Bset[i]) in Cset for i in range(r))
    cross_ok = True
    for i in range(r):
        for j in range(r):
            if i != j:
                if _gf_xor_blocks(Aset[i], Bset[j]) in Cset:
                    cross_ok = False
    # Pauli coefficient on matched diagonal (a_i,b_i): (-1)^{a_1 b_2} per copy.
    def pauli_exp(x: int, y: int) -> int:
        s = 0
        for j in range(2):
            a = (x >> (2 * j)) & 3
            b = (y >> (2 * j)) & 3
            a1 = (a >> 1) & 1
            b2 = b & 1
            s += a1 * b2
        return s % 2

    coeffs = [(-1 if pauli_exp(Aset[i], Bset[i]) else 1) for i in range(r)]
    pairs = [(_gf_xor_blocks(Aset[i], Bset[i])) for i in range(r)]
    ordered_triples = [(Aset[i], Bset[i], pairs[i]) for i in range(r)]
    return {
        "A": Aset,
        "B": Bset,
        "C": Cset,
        "r": r,
        "distinct_labels": len(set(Aset)) == r and len(set(Bset)) == r and len(set(Cset)) == r,
        "matched": matched,
        "cross_sum_free": cross_ok,
        "is_tricolored_sum_free": matched and cross_ok and r == 6,
        "pauli_coefficients": coeffs,
        "all_pauli_coefficients_nonzero": all(c != 0 for c in coeffs),
        "ordered_triples": ordered_triples,
        "note": (
            "For T_pauli^{x2} the six matched coefficients are +-1 and are removed by a "
            "diagonal rescaling on the fourth leg, giving <6>_4 as a monomial restriction."
        ),
    }


# ---------------------------------------------------------------------------
# Additive CAS: Rule-150 matched spectra, different minimal radius-one depth
# ---------------------------------------------------------------------------


def gf2_poly_mul(a: int, b: int, N: int) -> int:
    r = 0
    for i in range(N):
        if (a >> i) & 1:
            for j in range(N):
                if (b >> j) & 1:
                    r ^= 1 << ((i + j) % N)
    return r


def gf2_poly_order(a: int, N: int, cap: int = 2000) -> int:
    x = 1
    for k in range(1, cap + 1):
        x = gf2_poly_mul(x, a, N)
        if x == 1:
            return k
    return -1


def rule_step(x: int, rule: int, N: int) -> int:
    out = 0
    for i in range(N):
        l = (x >> ((i - 1) % N)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % N)) & 1
        bit = (rule >> (4 * l + 2 * c + h)) & 1
        out |= bit << i
    return out


def spacetime_support(rule: int, N: int, T: int) -> frozenset:
    sup = set()
    for x in range(1 << N):
        y = x
        for _ in range(T):
            y = rule_step(y, rule, N)
        sup.add((x << N) | y)
    return frozenset(sup)


def lambda_profile_linear(N: int, P_rows: Sequence[int]) -> Dict[int, int]:
    """Labeled matroid connectivity lambda(A) for graph code C={(x,Px)}.

    ``P_rows`` are N bitmasks of the N x N GF(2) transfer matrix rows:
    y_i = XOR_j P[i][j] x_j.  For a subset A of the 2N spacetime legs
    (0..N-1 = x legs, N..2N-1 = y legs), lambda(A) = r(A)+r(A^c)-N where
    r(A) = dim projection of C onto coordinates A.
    """
    # Basis of C: rows [I | P] in GF(2)^{2N}.
    basis = []
    for i in range(N):
        row = (1 << i) | (P_rows[i] << N)
        basis.append(row)

    def rank_on(mask: int) -> int:
        vecs = []
        for row in basis:
            v = 0
            pos = 0
            for b in range(2 * N):
                if (mask >> b) & 1:
                    if (row >> b) & 1:
                        v |= 1 << pos
                    pos += 1
            vecs.append(v)
        # GF(2) rank by Gaussian elimination on bitmasks
        basis2: List[int] = []
        for v in vecs:
            for bb in basis2:
                v = min(v, v ^ bb)
            if v:
                basis2.append(v)
                basis2.sort(reverse=True)
        return len(basis2)

    lam: Dict[int, int] = {}
    full = (1 << (2 * N)) - 1
    for m in range(1, full):
        lam[m] = rank_on(m) + rank_on(full ^ m) - N
    return lam


def rule150_transfer_rows(N: int) -> List[int]:
    """GF(2) transfer matrix rows of Rule 150 on the N-ring: y_i = x_{i-1}+x_i+x_{i+1}."""
    rows = []
    for i in range(N):
        mask = (1 << ((i - 1) % N)) | (1 << i) | (1 << ((i + 1) % N))
        rows.append(mask)
    return rows


def ca_static_causal_report(N: int = 5, max_depth: int = 4) -> Dict[str, Any]:
    """Exact N=5 check: Rule-150 T=1 vs T=2 matched complete spectra, distinct
    tensors, and different minimal radius-one presentation depth (1 vs 2)."""
    P = 1 | (1 << 1) | (1 << (N - 1))
    order = gf2_poly_order(P, N)
    rows = rule150_transfer_rows(N)
    lam_T1 = lambda_profile_linear(N, rows)

    def apply_linear(rows_local: Sequence[int], x: int) -> int:
        y = 0
        for i, row in enumerate(rows_local):
            if bin(row & x).count("1") % 2:
                y |= 1 << i
        return y

    P2_rows = []
    for i in range(N):
        # row i of P^2: image coefficients; column j = (P^2)_{ij}
        colbits = 0
        for j in range(N):
            e = 1 << j
            y1 = apply_linear(rows, e)
            y2 = apply_linear(rows, y1)
            if (y2 >> i) & 1:
                colbits |= 1 << j
        P2_rows.append(colbits)
    lam_T2 = lambda_profile_linear(N, P2_rows)

    profile_equal = lam_T1 == lam_T2
    distinct_tensors = spacetime_support(150, N, 1) != spacetime_support(150, N, 2)

    # Minimal radius-one depths over all 256 radius-one ECA rules (finite cap).
    targets = {1: spacetime_support(150, N, 1), 2: spacetime_support(150, N, 2)}
    min_depth = {}
    cap_hit = False
    for Ttrue, target in targets.items():
        found = None
        for d in range(0, max_depth + 1):
            for r in range(256):
                if spacetime_support(r, N, d) == target:
                    found = d
                    break
            if found is not None:
                break
        if found is None:
            cap_hit = True
        min_depth[Ttrue] = found

    return {
        "N": N,
        "rule150_transfer_order_d_N": order,
        "cuts_checked": len(lam_T1),
        "lambda_profiles_every_cut_equal": profile_equal,
        "tensors_distinct": distinct_tensors,
        "T1_support_size": len(targets[1]),
        "T2_support_size": len(targets[2]),
        "min_radius1_depth_T1": min_depth[1],
        "min_radius1_depth_T2": min_depth[2],
        "min_depth_differs": min_depth[1] != min_depth[2],
        "search_cap_max_depth": max_depth,
        "search_cap_hit": cap_hit,
        "presentation_class_note": (
            "Costs are minima over the declared 256-rule radius-one ECA presentation "
            "class; they are presentation-class-relative, not tensor invariants."
        ),
    }


# ---------------------------------------------------------------------------
# Public ledger of definition audits and hidden assumptions (data, not prose)
# ---------------------------------------------------------------------------

DEFINITIONS_AUDIT: List[Dict[str, Any]] = [
    {
        "id": "DA-01",
        "object": "complete labeled bipartition spectral profile B(T)",
        "declared": "B(T) = (Spec rho_A(T)) over all nonempty proper labeled cuts",
        "gauge": "G_U (local unitary) invariant; NOT G_GL invariant",
        "issue": (
            "For n=3 pure tensors the cuts are the three one-party marginals, so B is "
            "only the triple of marginal spectra (3 real parameters) while the "
            "local-unitary moduli space of 3-qubit states is 5-dimensional "
            "(Acin et al. quant-ph/0003050); B omits relative alignment/phase data "
            "such as the Cayley hyperdeterminant / three-tangle."
        ),
        "verdict": "misleading_name_incomplete_by_construction",
    },
    {
        "id": "DA-02",
        "object": "locally filtered spectral region M(T)",
        "declared": "M(T)=closure{B((A_1 (x)...(x) A_n)T): A_i in GL}",
        "gauge": "G_GL invariant (gauge-correct companion of B)",
        "issue": (
            "B(T) is a single point of M(T); CVZ quantum functionals are sup over "
            "M(T) (CVZ Definition/Theorem 3.30 entanglement polytope). Asking whether "
            "B determines a spectral point is asking whether one point of a polytope "
            "determines a maximum over it: generically false by definition."
        ),
        "verdict": "correct_gauge_corrected_question_object",
    },
    {
        "id": "DA-03",
        "object": "spectral point / geometric price H = log2 F",
        "declared": "F(0)=0,F(1)=1, restriction-monotone, tensor-multiplicative, "
        "direct-sum-additive, F(<n>)=n",
        "gauge": "G_GL invariant",
        "issue": (
            "Restriction-monotone quantities that are NOT spectral points are mixed "
            "into the same ledger: tensor rank R is monotone but not multiplicative/"
            "additive; asymptotic subrank Q~ fails multiplicativity (R17BALCON-09); "
            "partial-transpose rank is only a LU invariant and is not GL-invariant "
            "(exact filter witness in this lane)."
        ),
        "verdict": "conflation_invariant_classes",
    },
    {
        "id": "DA-04",
        "object": "geometric price P_theta on finite 3-point metrics (GP1-GP8)",
        "declared": "P_theta(T;x)=delta_X(S) log2 F_{theta|_S/e_S}(T_S)",
        "gauge": "G_GL invariant scalar multiple of a CVZ spectral point",
        "issue": (
            "Exact identity H(T;x)=L log2 F_theta(iota_S T) for every star metric "
            "D_ab=p_a+p_b, L=sum p, theta=p/L. The 'geometry' only contributes the "
            "scale L and choice of weights theta; the invariant content is exactly "
            "the single CVZ spectral point F_theta. P_theta is NOT an independent "
            "geometric-price construction."
        ),
        "verdict": "rescaling_of_cvz_spectral_point",
    },
    {
        "id": "DA-05",
        "object": "abstract Minkowski-additive geometric price (A1,A2,A5,TB+HL/A6)",
        "declared": "translation-invariance, Minkowski additivity, segment law, "
        "universal triangle bound, monotonicity/Lipschitz",
        "gauge": "abstract convex-body valuation",
        "issue": (
            "Under A1,A2,A5,TB+HL/A6 all such functionals are forced to be mean width "
            "W_2 (Round-17 Conjecture F theorem). The abstract class is a 1-dimensional "
            "cone, so 'does B determine the geometric price' has no room for a family "
            "of independent geometric prices at the abstract level."
        ),
        "verdict": "unique_functional_rigidity_no_room",
    },
    {
        "id": "DA-06",
        "object": "asymptotic monomial subrank Q_M~ vs coherent asymptotic subrank Q~",
        "declared": "Q_M uses coordinate boxes / monomial restrictions in a fixed basis; "
        "Q~ uses arbitrary local linear maps",
        "gauge": "Q~ is GL-invariant; Q_M and Q_M~ are not GL-invariant and Q_M is not "
        "even restriction-monotone",
        "issue": (
            "Wave-9 exact value 9/2^{4/3} is proved for Q_M~ in the displayed basis. "
            "By the exact counterexample (A^{x3})<2>_3 (Q_M=1<Q=2) coherent changes "
            "strictly change Q_M, so Q_M~ cannot determine the coherent Q~; the "
            "Wave-9 value is a combinatorial constant of tri-coloured sum-free sets."
        ),
        "verdict": "basis_dependent_lower_bound_not_invariant",
    },
    {
        "id": "DA-07",
        "object": "cellular-spacetime tensor and CA realization cost",
        "declared": "B(T) static spectra; minimal radius-one depth D_1, volume, wire "
        "count over a declared CA presentation class",
        "gauge": "B is presentation-invariant; minimal depth is presentation-class relative",
        "issue": (
            "The Rule-150 matched-spectrum pair T_{150,N,T} / T_{150,N,d(N)-T} are "
            "distinct tensors with identical B and different minimal radius-one depth. "
            "Depth is a minimum over a restricted presentation family, not a property "
            "of the spacetime tensor; no static-to-causal bridge is proved."
        ),
        "verdict": "presentation_relative_cost_no_bridge",
    },
    {
        "id": "DA-08",
        "object": "balanced condition rho_i=I/d_i",
        "declared": "all single-party marginals maximally mixed",
        "gauge": "LU/GU invariant; makes local GL equivalence equal to local LU up to scalars",
        "issue": (
            "CORRECTED: balanced 1-uniform rigidity is REFUTED by GHZ_3/GHZ_4 "
            "nonunitary stabilizers (R18AR-04). PT rank/invariant I_33 are LU-only; "
            "non-GL of specific matched pairs uses R18AR-06/08 determinant/singleton "
            "rigidity and is orbit inequivalence, not a monotone/price separation."
        ),
        "verdict": "load_bearing_but_only_orbit_level",
    },
]

HIDDEN_ASSUMPTIONS: List[Dict[str, str]] = [
    {
        "id": "H1",
        "assumption": "B(T) is treated as 'complete bipartite information' for a G_GL-invariant question.",
        "why_hidden": "B is only G_U-invariant (LU-invariant); restriction/prices are G_GL-invariant.",
        "consequence": "Determination fails definitionally whenever a B-fiber contains GL-inequivalent tensors.",
    },
    {
        "id": "H2",
        "assumption": "For n=3 the labeled profile B is 'complete'.",
        "why_hidden": "B records only the three one-party marginal spectra; 3-qubit LU moduli are 5-dimensional.",
        "consequence": "B cannot see the hyperdeterminant/three-tangle and is incomplete by construction.",
    },
    {
        "id": "H3",
        "assumption": "P_theta is an independent geometric-price construction.",
        "why_hidden": "P_theta = L log2 F_theta is a scalar multiple of one CVZ quantum functional.",
        "consequence": "The 'unconditional geometric-price separation' is a repackaging of the textbook GHZ/W CVZ separation.",
    },
    {
        "id": "H4",
        "assumption": "Non-GL / non-LU orbit inequivalence is a resource cost or price separation.",
        "why_hidden": "Orbit inequivalence only says no local invertible map relates the tensors; a monotone/spectral point must still be exhibited.",
        "consequence": "PT rank, hyperdeterminant, I_33 witness different orbits, not different measured costs.",
    },
    {
        "id": "H5",
        "assumption": "Displayed-basis monomial box maxima measure the coherent subrank Q~.",
        "why_hidden": "Q_M fails GL invariance and monotonicity; coherent basis changes can strictly raise it.",
        "consequence": "Wave-9 exact value is a lower bound for Q~, not a determination; Q~ is not a spectral point (fails multiplicativity).",
    },
    {
        "id": "H6",
        "assumption": "The abstract geometric-price axioms leave room for many distinct prices.",
        "why_hidden": "A1,A2,A5,TB+HL/A6 force a unique mean-width functional W_2.",
        "consequence": "No independent 'geometric price' degree of freedom exists at the abstract level.",
    },
    {
        "id": "H7",
        "assumption": "Minimal CA depth/volume are intrinsic resource costs of a spacetime tensor.",
        "why_hidden": "They are minima over a declared layered CA presentation class; different classes or radii change them.",
        "consequence": "Rule-150 separation is a presentation-class fact with no static-to-causal bridge.",
    },
    {
        "id": "H8",
        "assumption": "Balanced geometric-price separation of Delta_4/M_2 is an independent geometric question.",
        "why_hidden": "Round-17 realizes a GP1-GP7 balanced separator iff omega>2 (open).",
        "consequence": "The central bounded campaign is equivalent to a major open complexity conjecture.",
    },
    {
        "id": "H9",
        "assumption": "The connected balanced all-n T1_m/T2_m rank family is an irreducibly n-party phenomenon.",
        "why_hidden": "It is a controlled shared-party Bell lift of the 3-party M2/Delta_4 seed (party A splits).",
        "consequence": "Its rank gap and any spectral separation inherit the omega>2 condition from the seed.",
    },
    {
        "id": "H10",
        "assumption": "Finite exact scans (boxes, graphs, catalogues) constrain asymptotic invariants.",
        "why_hidden": "Bounded enumeration proves finite facts only; Kleinberg's theorem is asymptotic and its threshold is unspecified.",
        "consequence": "Finite catalogues cannot settle Q~, omega>2 or R~(U_3)>3.",
    },
]

CONFLATION_RISKS: List[Dict[str, str]] = [
    {
        "id": "C1",
        "pair": "B(T) vs M(T)",
        "risk": "Treating a single marginal-spectrum point as the whole locally filtered region / entanglement polytope.",
        "resolution": "Use M(T)=closure B(GL.T); CVZ quantum functionals are maxima over M(T).",
    },
    {
        "id": "C2",
        "pair": "Q_M~ vs Q~",
        "risk": "Quoting the displayed-basis monomial value 9/2^{4/3} as the coherent asymptotic subrank.",
        "resolution": "Q_M~ is a basis-dependent lower bound; Q~ remains in [9/2^{4/3},4].",
    },
    {
        "id": "C3",
        "pair": "orbit inequivalence vs monotone separation",
        "risk": "Using non-GL/non-LU (PT rank, hyperdeterminant, I_33) as if it were a price or resource cost.",
        "resolution": "Orbit inequivalence is qualitative; a numerical separation needs a restriction-monotone functional.",
    },
    {
        "id": "C4",
        "pair": "LU invariant vs GL invariant vs spectral point",
        "risk": "PT rank is treated as GL-invariant; in fact spectator-party invertible filtering maps T_trivial PT rank 4 to 16.",
        "resolution": "Keep LU invariants, GL invariants and spectral points separate; balanced 1-uniform rigidity is refuted (R18AR-04); non-GL uses R18AR-06/08.",
    },
    {
        "id": "C5",
        "pair": "geometric price P_theta vs CVZ spectral point F_theta",
        "risk": "Counting P_theta as a new geometric-price object separate from spectral points.",
        "resolution": "Exact identity H = L log2 F_theta shows P_theta carries no extra content.",
    },
    {
        "id": "C6",
        "pair": "abstract mean-width W_2 vs source Euclidean price P_E",
        "risk": "Conflating the unique abstract mean-width functional with the existential/non-canonical source price P_E.",
        "resolution": "P_E is source-dependent and open at d=2,3; the abstract class is 1-dimensional (W_2).",
    },
    {
        "id": "C7",
        "pair": "presentation-class cost vs tensor invariant",
        "risk": "Reporting minimal radius-one CA depth as an invariant of the spacetime tensor.",
        "resolution": "Costs are minima over the declared CA presentation class; no static-to-causal bridge exists.",
    },
    {
        "id": "C8",
        "pair": "labeled cuts count conventions (7 vs 14)",
        "risk": "Mixing unordered canonical masks and ordered complement-pair cut counts.",
        "resolution": "Declare which convention is used; complement pairs always have equal spectra by construction.",
    },
]

CRITIQUE_ITEMS: List[Dict[str, Any]] = [
    {
        "id": "F1",
        "title": "The 'wrong question' is the gauge mismatch, not a deep obstruction",
        "summary": (
            "Locally filtered prices/spectral points are G_GL-invariant while B is only "
            "G_U-invariant. Any B-fiber containing GL-inequivalent tensors refutes "
            "determination by B; for n>=3 such fibers are generic (3-dim B space vs "
            "5-dim 3-qubit LU moduli). The program's unconditional counterexample is "
            "therefore a gauge-mismatch illustration, not an irreducible structure theorem."
        ),
        "status": "heterodox_finding",
    },
    {
        "id": "F2",
        "title": "Unconditional separation is the classical GHZ/W SLOCC dichotomy",
        "summary": (
            "D_2=(diag(1,sqrt2) x I x I)GHZ_3 and W have equal B; the Cayley "
            "hyperdeterminant (1845) is Det(D_2)=2 != 0 and Det(W)=0 (three-tangles "
            "8/9 vs 0), and CVZ F_theta separates them (2 vs (27/4)^{1/3}). This is the "
            "textbook GHZ (nonzero hyperdeterminant) vs W (zero) SLOCC distinction "
            "(CKW 2000; Acin et al. 2000; Dur-Vidal-Cirac 2000; CVZ Example/Theorem "
            "quantum functionals)."
        ),
        "status": "established_math_explanation",
    },
    {
        "id": "F3",
        "title": "P_theta is a rescaling of a single CVZ spectral point",
        "summary": (
            "For every star metric D_ab=p_a+p_b with L=sum p and theta=p/L, the "
            "geometric price obeys H(T;x)=L log2 F_theta(iota_S T). The metric enters "
            "only through L and theta; the invariant content is one CVZ spectral point. "
            "The unconditional 'geometric-price separation' adds no information beyond "
            "the CVZ GHZ/W separation."
        ),
        "status": "reduce_encode_triviality",
    },
    {
        "id": "F4",
        "title": "PT rank is an LU invariant only; non-GL is orbit-level",
        "summary": (
            "Partial-transpose rank separates T_trivial (4) from T_pauli (16) as LU "
            "orbits, but an invertible filter diag(1,2,1,1) on a spectator party maps "
            "T_trivial PT rank to 16. So PT rank is not a G_GL invariant or a resource "
            "monotone. The balanced 1-uniform rigidity route is refuted (R18AR-04); "
            "non-GL follows from R18AR-06/08 and is orbit inequivalence, not a monotone/price separation."
        ),
        "status": "concrete_counterexample_to_GL_invariance",
    },
    {
        "id": "F5",
        "title": "Wave-9 exact constant is combinatorial and basis-dependent",
        "summary": (
            "Q_M~=9/2^{4/3} is the growth rate of tri-coloured sum-free sets in "
            "F_2^{2n} (Kleinberg 2016), equal for T_trivial and T_pauli. Q_M is not "
            "even monotone and fails GL invariance: (A^{x3})<2>_3 has Q_M=1 in the "
            "standard basis yet coherent Q=2. The exact value cannot determine the "
            "coherent Q~; it is one lower-bound inequality."
        ),
        "status": "reframing_do_not_advertise_as_Q_tilde",
    },
    {
        "id": "F6",
        "title": "Q~ is not a spectral point; determining it would not yield a price",
        "summary": (
            "Asymptotic subrank Q~ fails multiplicativity (R17BALCON-09 refutation with "
            "M_2 = <2,1,1>(x)<1,2,1>(x)<1,1,2>). The Round-18 campaign target 'attack "
            "Q~(T)>9/2^{4/3}' therefore targets a non-multiplicative quantity, not a "
            "spectral point or geometric price; the balanced separator remains "
            "equivalent to omega>2."
        ),
        "status": "conflation_warning",
    },
    {
        "id": "F7",
        "title": "Balanced flat-pair separations are orbit-level; constructive points are blind",
        "summary": (
            "On all-cuts-flat balanced pairs (Delta_4/M_2, Y_3/U_3, T_trivial/T_pauli, "
            "T1_m/T2_m) every CVZ quantum functional and every cut-rank/gauge/support "
            "point takes equal values; the certified separations are exact tensor rank "
            "(Y_3=3 vs U_3=4; T2_m=2^{n-1} vs T1_m>=2^{n-1}+1), which is monotone but "
            "not a spectral point. The only spectral-point separator for Delta_4/M_2 is "
            "equivalent to the open omega>2."
        ),
        "status": "honest_negative_sharpened",
    },
    {
        "id": "F8",
        "title": "CA matched-spectrum separation is presentation-class relative",
        "summary": (
            "Rule-150 T=1 vs T=d(N)-1 at N=5 are distinct tensors with identical "
            "lambda profiles on all 1022 cuts and minimal radius-one depths 1 vs 2. "
            "Minimal depth is a minimum over the 256-rule radius-one presentation class "
            "and is not a tensor invariant; no static-to-causal bridge is proved. In the "
            "additive ring-CA class B<->lambda, so B-factorizable prices cannot separate."
        ),
        "status": "scoped_no_go_and_presentation_dependence",
    },
    {
        "id": "F9",
        "title": "Abstract geometric prices are unique (mean width), so no geometric freedom",
        "summary": (
            "A1,A2,A5,TB+HL/A6 force f=W_2. The abstract price class is a 1-dimensional "
            "cone; combined with F3, the 'geometric price' programme is exhausted by "
            "(i) mean-width rigidity and (ii) CVZ/support spectral points."
        ),
        "status": "rigidity_no_go",
    },
    {
        "id": "F10",
        "title": "Central bounded campaign reduces to omega>2 or exotic spectral points",
        "summary": (
            "Round-17 realize proves GP1-GP7 balanced separator for Delta_4/M_2 iff "
            "omega>2; Y_3/U_3 under omega>2; T1_m/T2_m inherits the condition. On flat "
            "balanced pairs all constructive points are blind, so the remaining open "
            "content is a famous complexity conjecture or an exotic universal point "
            "with no explicit construction (ALP26 abstract)."
        ),
        "status": "redirected_question_priority",
    },
]

CAMPAIGN_CLASSIFICATION: List[Dict[str, str]] = [
    {
        "campaign": "1. Coherent tensor extraction / immediate Pauli single-copy target",
        "verdict": "partially_substantive_low_ceiling",
        "reason": (
            "Exact finite subrank bounds are valid; Q(T_pauli) in {2,3} is a tiny "
            "finite distinction; Q~(T_pauli)>9/2^{4/3} (strict) requires a coherent "
            "improvement over the monomial rate and is open. The headline exact value "
            "is monomial/basis-dependent (Q_M~), not coherent Q~."
        ),
    },
    {
        "campaign": "2. Algebraic separation (connected balanced same-B distinct asymptotic classes)",
        "verdict": "partially_substantive_conditional_on_exotic_points",
        "reason": (
            "Exact rank/restriction-incomparability and LU/GL orbit inequivalence are "
            "real (Y_3/U_3, T_trivial/T_pauli, T1_m/T2_m). But 'distinct asymptotic "
            "restriction classes' and 'noncommutativity resource cost' are not established: "
            "all constructive spectral points agree, R~=16 both, and class-K is blind. "
            "Noncommutativity (C^4 vs M_2(C) Brauer class) is classical and yields no "
            "monotone cost on this pair."
        ),
    },
    {
        "campaign": "3. New tensor geometry (monotones / spectral points / incidence)",
        "verdict": "substantive_only_as_no_go_or_moment_polytope",
        "reason": (
            "Abstract Minkowski-additive prices collapse to mean width (no-go); "
            "constructive spectral points are blind on flat balanced pairs; Q_M~ is not "
            "an invariant. The gauge-correct open question is moment-polytope/filtered-"
            "region determination, which on the central pair is omega>2."
        ),
    },
    {
        "campaign": "4. Cellular spacetime (matched boundary spectra, different realization costs)",
        "verdict": "substantive_only_as_presentation_complexity",
        "reason": (
            "Rule-150 depth/volume separations are exact but presentation-class-relative; "
            "in the additive ring-CA class B<->lambda so B-factorizable prices cannot "
            "separate (no-go). Without a static-to-causal bridge this is a circuit/"
            "presentation question, not 'structure invisible to bipartite information'."
        ),
    },
    {
        "campaign": "5. Matrix multiplication connection (omega>2)",
        "verdict": "substantive_load_bearing_open_problem",
        "reason": (
            "This is the actual open content: balanced GP1-GP7 separator for Delta_4/M_2 "
            "iff omega>2 (Round-17 realize). Finite scans cannot settle it; no geometric "
            "advance should be claimed without it."
        ),
    },
    {
        "campaign": "6. Independent heterodox audit",
        "verdict": "substantive_meta_level",
        "reason": (
            "Provides gauge-correct definitions, classical prior explanations, exact "
            "counterexamples (PT non-invariance of GL, P_theta rescaling, Q_M basis "
            "dependence) and a redirected-question ledger."
        ),
    },
]

REDIRECTED_QUESTIONS: List[Dict[str, str]] = [
    {
        "id": "Q1",
        "question": (
            "Is the locally filtered spectral region M(T)=closure B(GL.T) (or the "
            "entanglement polytope Delta_T) a complete invariant for all universal "
            "spectral points / asymptotic restriction?"
        ),
        "why": (
            "It is the gauge-correct replacement for B; CVZ quantum functionals are "
            "maxima over Delta_T. B-determination is a strawman (one point of a polytope)."
        ),
        "status": "open_on_balanced_locus_reduces_to_omega_gt_2",
    },
    {
        "id": "Q2",
        "question": (
            "Does Delta_T determine the asymptotic restriction preorder (i.e. T >_asym S "
            "iff Delta_T contains/dominates Delta_S)?"
        ),
        "why": "Moment polytopes/moment cones are the natural geometric complete invariants in GIT.",
        "status": "open; classical GIT-flavoured",
    },
    {
        "id": "Q3",
        "question": (
            "Find an explicit universal spectral point (or prove none exists) separating "
            "Delta_4 from M_2 inside the all-cuts-flat balanced locus."
        ),
        "why": "This is equivalent to omega>2 and is the only load-bearing separation target.",
        "status": "equivalent_to_omega_gt_2",
    },
    {
        "id": "Q4",
        "question": (
            "Does noncommutativity of the twisted group algebra C^omega[G] produce a "
            "restriction-monotone cost, or only LU/GL orbit inequivalence?"
        ),
        "why": (
            "T_trivial/T_pauli have C^4 vs M_2(C) algebras yet identical R=R~=16 and "
            "class-K values; the exact question is whether a monotone separates them."
        ),
        "status": "no_monotone_known; classical Brauer-class invariant",
    },
    {
        "id": "Q5",
        "question": (
            "Is there a genuine static-to-causal bridge (a restriction-monotone quantity "
            "of the spacetime tensor equal to a realization cost asymptotically)?"
        ),
        "why": (
            "The additive ring-CA class has B<->lambda and matched B-factorizable prices, "
            "so any bridge must be presentation-dependent or leave the additive class."
        ),
        "status": "open; presentation-relative costs currently",
    },
    {
        "id": "Q6",
        "question": (
            "For Q~=lim Q(T^n)^{1/n}, find a coherent construction beating the monomial "
            "rate 9/2^{4/3}, or prove Q~ equals the monomial rate."
        ),
        "why": (
            "Q~ is not a spectral point (fails multiplicativity), so this is a separate "
            "combinatorial-algebraic target; 9/2^{4/3} is the tri-coloured sum-free rate."
        ),
        "status": "open; coherent-vs-monomial gap untouched",
    },
    {
        "id": "Q7",
        "question": (
            "Classify all 3-qubit LU/SLOCC orbits and for each decide whether B determines "
            "the spectral points; for 3 qubits the classical AAJT/hyperdeterminant "
            "classification already answers this."
        ),
        "why": (
            "The 3-qubit case is closed by Acin-Andrianov-Costa-Jane-Latorre-Tarrach "
            "(5 parameters), CKW (three-tangle) and the Cayley hyperdeterminant; the open "
            "frontier starts at d=3 balanced or n>=4."
        ),
        "status": "3_qubit_case_classical_closed",
    },
]

VERDICT_ENTRIES: List[Dict[str, str]] = [
    {
        "id": "R17UNCOND-04",
        "claim": "Cayley hyperdeterminant Det(D_2)=2 != 0, Det(W)=0",
        "verdict": "confirmed",
        "audit_note": (
            "Exact recomputation matches. Heterodox note: this is the classical Cayley "
            "1845 hyperdeterminant / CKW 2000 three-tangle, hence the simplest established-"
            "math explanation of the D_2 vs W separation."
        ),
    },
    {
        "id": "R17UNCOND-07",
        "claim": "F_theta(D_2)=2 > F_theta(W)=(27/4)^{1/3} with log gap (1/3)log2(32/27)",
        "verdict": "confirmed",
        "audit_note": (
            "Exact LogF arithmetic matches; textbook CVZ quantum-functional separation of "
            "the GHZ and W SLOCC classes."
        ),
    },
    {
        "id": "R17UNCOND-12",
        "claim": "finite spectral-space geometric-price counterexample on K_theta",
        "verdict": "confirmed_with_reframing",
        "audit_note": (
            "Values confirmed; reframed: H=L log2 F_theta is a scalar multiple of one CVZ "
            "spectral point (exact identity certified in this lane). No geometric content "
            "beyond the CVZ point and the scale L."
        ),
    },
    {
        "id": "R17GEO-15",
        "claim": "P_theta(D_2)=3/2, P_theta(W)=(3/2)log2 3-1, gap (1/2)log2(32/27)",
        "verdict": "confirmed_with_reframing",
        "audit_note": (
            "Values confirmed; equals (3/2) log2 F_theta. The separation is the CVZ GHZ/W "
            "separation rescaled by L=3/2, and D_2 is GL-filtered GHZ_3."
        ),
    },
    {
        "id": "R17GEO-16",
        "claim": "CVZ quantum functionals constant on balanced tripartite tensors",
        "verdict": "confirmed",
        "audit_note": (
            "Confirmed; consequence: all CVZ points are blind on balanced matched-B pairs "
            "(Delta_4/M_2, Y_3/U_3), leaving only exotic points or omega>2."
        ),
    },
    {
        "id": "R17PAULI-03",
        "claim": "diagonal sign-gauge removes Pauli phases on matchings (party-0 injective)",
        "verdict": "confirmed",
        "audit_note": "Elementary exact linear algebra; party-0 injectivity is a light hypothesis.",
    },
    {
        "id": "R17PAULI-05",
        "claim": "Q_M~(T_trivial)=Q_M~(T_pauli)=2^{2H_2(1/3)}=9/2^{4/3}",
        "verdict": "confirmed_with_qualification",
        "audit_note": (
            "Exact arithmetic and tri-coloured sum-free reduction confirmed; qualification: "
            "this is displayed-basis asymptotic MONOMIAL subrank, a basis-dependent, non-"
            "monotone combinatorial constant, not the coherent Q~."
        ),
    },
    {
        "id": "R17PAULI-06",
        "claim": "exact radical/bracket certificates for 9/2^{4/3}",
        "verdict": "confirmed",
        "audit_note": "Integer cubes/brackets independently recomputed and match.",
    },
    {
        "id": "R17PAULI-10",
        "claim": "T_trivial, T_pauli identical 14-cut profile [4,4,16,4,16,4,4], balanced",
        "verdict": "confirmed",
        "audit_note": "Exact cut-rank recomputation matches on all 14 ordered cuts.",
    },
    {
        "id": "R17PAULI-11",
        "claim": "PT rank of rho_01 is 4 (trivial) vs 16 (pauli), non-LU",
        "verdict": "confirmed_with_counterexample",
        "audit_note": (
            "Ranks recomputed (4 vs 16). New exact witness: invertible filter "
            "diag(1,2,1,1) on spectator party 2 maps T_trivial PT rank to 16, so PT rank "
            "is an LU invariant only, not GL-invariant or monotone. Non-GL uses "
            "R18AR-06/08 (balanced-rigidity lemma refuted R18AR-04)."
        ),
    },
    {
        "id": "R17PAULI-12",
        "claim": "T_trivial/T_pauli non-GL and restriction-incomparable",
        "verdict": "confirmed_with_qualification",
        "audit_note": (
            "Non-GL/incomparability follows from R18AR-06/08 determinant/singleton rigidity "
            "(balanced-rigidity lemma refuted R18AR-04); this is orbit inequivalence, not a monotone/price separation."
        ),
    },
    {
        "id": "R17COHER-04",
        "claim": "(A^{x3})<2>_3 has Q_M=1 < Q=2 (coherent gap)",
        "verdict": "confirmed",
        "audit_note": (
            "Exact recomputation matches (full support 8 values 2,3,3,3,5,5,5,9; A^{-1} "
            "contracts back to <2>_3). Supports the basis-dependence of Q_M/Q_M~."
        ),
    },
    {
        "id": "R17COHER-07",
        "claim": "Q_M~=theta^2=9/2^{4/3} via Kleinberg + KSS",
        "verdict": "confirmed_with_qualification",
        "audit_note": (
            "Constant and theta^2 relation confirmed; Kleinberg is an unrefereed v1 "
            "preprint and the lower bound is asymptotic with unspecified threshold."
        ),
    },
    {
        "id": "R17COHER-08",
        "claim": "interval [9/2^{4/3},4] for Q~(T_trivial/T_pauli)",
        "verdict": "confirmed_with_qualification",
        "audit_note": (
            "Lower endpoint is monomial Q_M~; upper 4 is singleton flattening/gauge. "
            "Interval is not tight and Q~ is not a spectral point."
        ),
    },
    {
        "id": "R17COHER-09",
        "claim": "coherent contrast: Fourier support 16 vs 64, PT rank 4 vs 16",
        "verdict": "confirmed_with_qualification",
        "audit_note": (
            "Confirmed as LU/basis-dependent diagnostics; PT rank is not GL-invariant "
            "(see spectator-filter witness) and Fourier support is basis-dependent."
        ),
    },
    {
        "id": "R17BALCON-03",
        "claim": "Q_M(T^{x n}) = tcsf(F_2^{2n}) for twisted tensors",
        "verdict": "confirmed",
        "audit_note": "Elementary box/diagonal equivalence; independently checked on the n=2 witness.",
    },
    {
        "id": "R17BALCON-09",
        "claim": "Q~ is not a universal spectral point (fails multiplicativity)",
        "verdict": "confirmed",
        "audit_note": (
            "Confirmed; consequence: determining Q~ would not produce a spectral point or "
            "price, so the Round-18 'attack Q~' target is not a price-separation target."
        ),
    },
    {
        "id": "R17BALCON-11",
        "claim": "class-K blindness on matched all-cuts-flat pairs; no separator",
        "verdict": "confirmed",
        "audit_note": "Load-bearing negative; consistent with CVZ balanced-constancy.",
    },
    {
        "id": "R17BALCON-12",
        "claim": "endpoint ledger: all declared pairs intersect; no disjoint interval",
        "verdict": "confirmed",
        "audit_note": "Confirmed; the only below-threshold ledger member (Y_3, R~=3) has no matched partner.",
    },
    {
        "id": "R17CA-05",
        "claim": "Rule-150 depth-T and depth-(d(N)-T) tensors distinct with identical B",
        "verdict": "confirmed_with_qualification",
        "audit_note": (
            "N=5 recomputed: d(5)=3, lambda identical on all 1022 cuts, tensors distinct. "
            "Qualification: this is matched spectra of two different tensors, not a "
            "price separation."
        ),
    },
    {
        "id": "R17CA-06",
        "claim": "minimal radius-one depth = T vs d(N)-T",
        "verdict": "confirmed_with_qualification",
        "audit_note": (
            "N=5 recomputed: minimal depths 1 vs 2 over the 256 radius-one rules. "
            "Qualification: presentation-class-relative cost; no static-to-causal bridge."
        ),
    },
    {
        "id": "R17CA5-03",
        "claim": "scoped no-go: no B-factorizable functional separates matched-profile CA pairs",
        "verdict": "confirmed",
        "audit_note": "Follows from B<->lambda in the additive ring-CA class.",
    },
    {
        "id": "R17W9AUD-11",
        "claim": "no disjoint endpoint interval; class-K averages (18/7, 10/3, 2; 20/7, 4, 2)",
        "verdict": "confirmed",
        "audit_note": (
            "Averages match log-rank sums; reinforces that flat-pair separations are "
            "orbit-level / exotic-point-level, not constructive spectral-point-level."
        ),
    },
]


def verdict_counts(entries: Sequence[Dict[str, str]]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for e in entries:
        v = e["verdict"]
        counts[v] = counts.get(v, 0) + 1
    return counts
