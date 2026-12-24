"""Core exact machinery for lane ``round18_orbit_separator`` (R18OSEP-).

Everything in this module is exact rational arithmetic over
``fractions.Fraction``; there is no floating point, no randomness and no
third-party import.  Committed sibling lanes and root documents are read at
most as text and are never imported.

Contents
--------
* exact rational tensors, local maps, cut/singleton Gram matrices;
* exact rank (Gauss elimination), exact characteristic polynomial
  (Faddeev-LeVerrier) and exact rational spectrum extraction;
* the exact 1-parameter-subgroup (1PS) *limit oracle* of Theorem OS-1:
  ``top_weight_tensor`` + ``limit_profiles``;
* exact rational vertex data of the cited moment polytopes
  (:mod:`cited_data`) parsed into Fractions;
* exact rational feasibility LP (two-phase simplex, Bland's rule) used for
  exact convex-hull membership tests, plus support-function evaluation;
* the declared tensor catalogue.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from . import cited_data

F = Fraction


# ---------------------------------------------------------------------------
# Exact tensors
# ---------------------------------------------------------------------------


def tensor_from_terms(terms, dims):
    """Build an exact tensor ``(dims, support)`` from ``(index_tuple, coeff)``."""
    supp = {}
    for key, val in terms:
        key = tuple(int(k) for k in key)
        val = F(val)
        new = supp.get(key, F(0)) + val
        if new == 0:
            supp.pop(key, None)
        else:
            supp[key] = new
    return (tuple(int(d) for d in dims), dict(supp))


def scale_tensor(t, c):
    c = F(c)
    dims, supp = t
    return (dims, {k: v * c for k, v in supp.items() if v * c != 0})


def apply_local_maps(t, mats):
    """Apply a list of rational matrices (one per party) to a tensor."""
    dims, supp = t
    prepared = []
    for M in mats:
        drow = len(M)
        dcol = len(M[0]) if drow else 0
        cols = []
        for j in range(dcol):
            cols.append([(i, F(M[i][j])) for i in range(drow) if F(M[i][j]) != 0])
        prepared.append(cols)
    out = {}
    for key, val in supp.items():
        lists = [prepared[p][key[p]] for p in range(len(dims))]
        if any(not L for L in lists):
            continue
        for combo in product(*lists):
            nk = tuple(c[0] for c in combo)
            w = val
            for c in combo:
                w *= c[1]
            nv = out.get(nk, F(0)) + w
            if nv == 0:
                out.pop(nk, None)
            else:
                out[nk] = nv
    new_dims = tuple(len(M) for M in mats)
    return (new_dims, out)


# ---------------------------------------------------------------------------
# Exact linear algebra
# ---------------------------------------------------------------------------


def mat_mul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum((A[i][t] * B[t][j] for t in range(k)), F(0)) for j in range(m)]
            for i in range(n)]


def mat_vec(A, v):
    return [sum((A[i][j] * v[j] for j in range(len(v))), F(0)) for i in range(len(A))]


def rref(M):
    """Exact reduced row echelon form over Q; returns (rref, pivot_cols, rank)."""
    A = [[F(v) for v in row] for row in M]
    nrows = len(A)
    ncols = len(A[0]) if nrows else 0
    pivots = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [v / pv for v in A[r]]
        for i in range(nrows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        pivots.append(c)
        r += 1
        if r == nrows:
            break
    return A, pivots, r


def rank(M):
    if not M:
        return 0
    return rref(M)[2]


def charpoly_faddeev(M):
    """Exact characteristic polynomial of a square matrix over Q.

    Returns the coefficient list ``[1, c1, ..., cn]`` of
    ``x^n + c1 x^{n-1} + ... + cn``.
    """
    n = len(M)
    A = [[F(v) for v in row] for row in M]
    B = [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]
    coeffs = [F(1)]
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        tr = sum((AB[i][i] for i in range(n)), F(0))
        ck = -tr / k
        coeffs.append(ck)
        B = [[AB[i][j] + (ck if i == j else F(0)) for j in range(n)]
             for i in range(n)]
    return coeffs


def _divisors(n, cap=20000):
    n = abs(int(n))
    if n == 0:
        return []
    small, large = [], []
    d = 1
    while d * d <= n and d <= cap:
        if n % d == 0:
            small.append(d)
            if d * d != n:
                large.append(n // d)
        d += 1
    return small + large[::-1]


def _poly_eval(coeffs, x):
    acc = F(0)
    for c in coeffs:
        acc = acc * x + c
    return acc


def _poly_div_linear(coeffs, root):
    """Divide ``coeffs`` (monic leading) by ``(x - root)``; return quotient."""
    q = [coeffs[0]]
    for c in coeffs[1:-1]:
        q.append(c + q[-1] * root)
    return q


def rational_roots(coeffs):
    """Exact rational roots with multiplicity, or ``None`` if some root is not rational."""
    coeffs = [F(c) for c in coeffs]
    roots = []
    while len(coeffs) > 1:
        if coeffs[-1] == 0:
            roots.append(F(0))
            coeffs = coeffs[:-1]
            continue
        den = 1
        for c in coeffs:
            den = den * c.denominator // _gcd(den, c.denominator)
        ints = [c * den for c in coeffs]
        # clear denominators completely to integers
        scale = 1
        for c in ints:
            scale = scale * c.denominator // _gcd(scale, c.denominator)
        ints = [int(c * scale) for c in ints]
        g = 0
        for c in ints:
            g = _gcd(g, abs(c))
        if g > 1:
            ints = [c // g for c in ints]
        lead, const = ints[0], ints[-1]
        found = None
        for p in _divisors(const):
            for q in _divisors(lead):
                for sign in (1, -1):
                    r = F(sign * p, q)
                    if _poly_eval(ints, r) == 0:
                        found = r
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is None:
            return None
        roots.append(found)
        coeffs = _poly_div_linear(coeffs, found)
        # renormalise the quotient to monic
        lead_q = coeffs[0]
        coeffs = [c / lead_q for c in coeffs]
    return roots


def _gcd(a, b):
    a, b = abs(int(a)), abs(int(b))
    while b:
        a, b = b, a % b
    return a


def exact_spectrum(M):
    """Sorted decreasing exact rational spectrum of a symmetric rational matrix.

    Returns ``(spectrum_tuple, method)`` where ``spectrum_tuple`` is ``None``
    when the (real) eigenvalues are not all rational, and ``method`` is one of
    ``"diagonal"``, ``"rank_one"``, ``"flat"``, ``"charpoly"``, ``"non_rational"``.
    """
    n = len(M)
    off = any(M[i][j] != 0 for i in range(n) for j in range(n) if i != j)
    if not off:
        return tuple(sorted((M[i][i] for i in range(n)), reverse=True)), "diagonal"
    r = rank(M)
    if r == 0:
        return tuple(F(0) for _ in range(n)), "diagonal"
    if r == 1:
        tr = sum((M[i][i] for i in range(n)), F(0))
        return (tr,) + tuple(F(0) for _ in range(n - 1)), "rank_one"
    M2 = mat_mul(M, M)
    tr = sum((M[i][i] for i in range(n)), F(0))
    c = tr / r
    if all(M2[i][j] == c * M[i][j] for i in range(n) for j in range(n)):
        return tuple(sorted([c] * r + [F(0)] * (n - r), reverse=True)), "flat"
    coeffs = charpoly_faddeev(M)
    roots = rational_roots(coeffs)
    if roots is None:
        return None, "non_rational"
    return tuple(sorted(roots, reverse=True)), "charpoly"


# ---------------------------------------------------------------------------
# Gram matrices
# ---------------------------------------------------------------------------


def singleton_gram(t, party):
    """One-party reduced Gram matrix ``G[a][b] = sum_rest T[a,rest] T[b,rest]``.

    Grouped by the complementary index so the cost is ``sum over rest buckets``
    of the squared bucket size.
    """
    dims, supp = t
    d = dims[party]
    n = len(dims)
    G = [[F(0) for _ in range(d)] for _ in range(d)]
    buckets = {}
    for u, cu in supp.items():
        rest = tuple(u[i] for i in range(n) if i != party)
        buckets.setdefault(rest, []).append((u[party], cu))
    for entries in buckets.values():
        for a, ca in entries:
            row = G[a]
            for b, cb in entries:
                row[b] += ca * cb
    return G


def cut_gram(t, mask):
    """Gram matrix of a canonical cut on the smaller side (mask lists parties)."""
    dims, supp = t
    n = len(dims)
    side = [i for i in range(n) if (mask >> i) & 1]
    other = [i for i in range(n) if not (mask >> i) & 1]
    if len(other) < len(side):
        side, other = other, side
    d = 1
    for i in side:
        d *= dims[i]
    G = [[F(0) for _ in range(d)] for _ in range(d)]
    keyed = {}
    for u, cu in supp.items():
        sk = tuple(u[i] for i in side)
        ok = tuple(u[i] for i in other)
        keyed.setdefault(sk, {})[ok] = cu
    skeys = sorted(keyed)
    for a, ka in enumerate(skeys):
        da = keyed[ka]
        for b, kb in enumerate(skeys):
            db = keyed[kb]
            acc = F(0)
            for ok, cu in da.items():
                cv = db.get(ok)
                if cv is not None:
                    acc += cu * cv
            G[a][b] = acc
    return G


def normalized_gram_spectrum(G):
    """Normalised (trace 1) Gram spectrum; returns (spectrum, method, rank, trace)."""
    n = len(G)
    tr = sum((G[i][i] for i in range(n)), F(0))
    if tr == 0:
        return tuple(F(0) for _ in range(n)), "zero", 0, tr
    Gn = [[G[i][j] / tr for j in range(n)] for i in range(n)]
    spec, method = exact_spectrum(Gn)
    return spec, method, rank(G), tr


# ---------------------------------------------------------------------------
# 1PS limit oracle (Theorem OS-1)
# ---------------------------------------------------------------------------


def weight_of(u, exps):
    return sum(exps[i][u[i]] for i in range(len(u)))


def top_weight_tensor(t, exps):
    """The initial (top-weight) sub-tensor along the 1PS ``diag(t^{exps})``.

    ``exps`` is a tuple of integer tuples, ``exps[i]`` of length ``dims[i]``.
    The returned tensor keeps exactly the support elements of maximal weight
    ``W = max_u sum_i exps[i][u_i]``.  For every rational pre-filter family and
    every rational invertible local map ``A`` the tensor
    ``A * top_weight_tensor(A^{-1} T, exps)`` is a limit point of the orbit
    closure ``GL . T`` as ``t -> infinity`` (see Theorem OS-1 in notes.md).
    """
    dims, supp = t
    if not supp:
        return (dims, {})
    W = None
    for u in supp:
        w = weight_of(u, exps)
        if W is None or w > W:
            W = w
    return (dims, {u: c for u, c in supp.items() if weight_of(u, exps) == W})


def limit_profile(t, exps, prefilter=None, parties=None, cuts=None):
    """Exact limit profile of the normalised cut/singleton Gram spectra.

    ``prefilter`` is a list of rational square matrices (one per party) applied
    before the 1PS; the result is a certified point of ``M(T)`` (and its
    singleton part a certified point of ``Delta_T``).
    """
    dims = t[0]
    n = len(dims)
    t2 = apply_local_maps(t, prefilter) if prefilter is not None else t
    top = top_weight_tensor(t2, exps)
    out = {"parties": None, "cuts": None,
           "support_size": len(top[1]),
           "top_index": sorted(top[1].keys())[:8]}
    if parties is None:
        parties = list(range(n))
    out["parties"] = tuple(
        normalized_gram_spectrum(singleton_gram(top, p)) for p in parties
    )
    if cuts is not None:
        out["cuts"] = tuple(
            normalized_gram_spectrum(cut_gram(top, m)) for m in cuts
        )
    return out


def profile_signature(prof, parties=True, cuts=False):
    """Rational-only signature tuple of a limit profile (``None`` if non-rational)."""
    parts = []
    if parties and prof["parties"] is not None:
        for spec, _m, r, _tr in prof["parties"]:
            if spec is None:
                return None
            parts.append((r,) + tuple(spec))
    if cuts and prof["cuts"] is not None:
        for spec, _m, r, _tr in prof["cuts"]:
            if spec is None:
                return None
            parts.append((r,) + tuple(spec))
    return tuple(parts)


def moment_point(prof):
    """Concatenated sorted singleton spectra (a point of ``Delta_T``), or None."""
    vals = []
    for spec, _m, _r, _tr in prof["parties"]:
        if spec is None:
            return None
        vals.extend(spec)
    return tuple(vals)


# ---------------------------------------------------------------------------
# Exact rational polytopes and feasibility LP
# ---------------------------------------------------------------------------


def parse_polytope(rows):
    """Parse a tuple of rational strings into a tuple of Fraction tuples."""
    verts = []
    for row in rows:
        verts.append(tuple(F(tok) for tok in row.split()))
    return tuple(verts)


def load_cited_polytopes_3x3x3():
    return {name: parse_polytope(rows)
            for name, rows in cited_data.POLYTOPES_3X3X3.items()}


def load_cited_polytopes_2x2x2():
    return {name: parse_polytope(rows)
            for name, rows in cited_data.POLYTOPES_2X2X2.items()}


def load_cited_polytopes_4x4x4():
    return {name: parse_polytope(rows)
            for name, rows in cited_data.POLYTOPES_4X4X4.items()}


def support_value(w, verts):
    """``max_v <w, v>`` over a finite vertex set, exact."""
    best = None
    for v in verts:
        s = sum((wi * vi for wi, vi in zip(w, v)), F(0))
        if best is None or s > best:
            best = s
    return best


def lp_feasible(M, d, max_iter=4000):
    """Exact feasibility of ``M x = d, x >= 0`` over Q (two-phase simplex).

    Returns a feasible ``x`` (list of Fractions) or ``None``.  Bland's rule is
    used, so the procedure terminates.  Row and column counts are small
    (``<= 64``) by the lane caps; the number of pivots is capped by
    ``max_iter`` (an exceeded cap returns ``None`` and is reported as such).
    """
    r = len(M)
    if r == 0:
        return []
    m = len(M[0])
    A = [[F(v) for v in row] for row in M]
    b = [F(v) for v in d]
    for i in range(r):
        if b[i] < 0:
            A[i] = [-v for v in A[i]]
            b[i] = -b[i]
    # tableau: original m vars + r artificials + rhs
    T = []
    for i in range(r):
        T.append(A[i] + [F(1) if j == i else F(0) for j in range(r)] + [b[i]])
    obj = [F(0)] * m + [F(1)] * r + [F(0)]
    basis = [m + i for i in range(r)]
    # eliminate basic artificials from the objective row (c_B = 1 each)
    for i in range(r):
        for j in range(m + r + 1):
            obj[j] -= T[i][j]
    for _ in range(max_iter):
        # Bland: smallest index with negative reduced cost
        entering = None
        for j in range(m + r):
            if obj[j] < 0:
                entering = j
                break
        if entering is None:
            break
        leaving = None
        best_ratio = None
        for i in range(r):
            aij = T[i][entering]
            if aij > 0:
                ratio = T[i][-1] / aij
                if (best_ratio is None or ratio < best_ratio or
                        (ratio == best_ratio and basis[i] < basis[leaving])):
                    best_ratio = ratio
                    leaving = i
        if leaving is None:
            return None  # unbounded (cannot happen for our phase-1 problems)
        pv = T[leaving][entering]
        T[leaving] = [v / pv for v in T[leaving]]
        for i in range(r):
            if i != leaving and T[i][entering] != 0:
                fac = T[i][entering]
                T[i] = [T[i][j] - fac * T[leaving][j] for j in range(m + r + 1)]
        fac = obj[entering]
        if fac != 0:
            obj = [obj[j] - fac * T[leaving][j] for j in range(m + r + 1)]
        basis[leaving] = entering
    # objective value = -obj[-1]
    if obj[-1] != 0:
        return None
    x = [F(0)] * m
    for i in range(r):
        if basis[i] < m:
            x[basis[i]] = T[i][-1]
    return x


def hull_membership(p, verts):
    """Exact test ``p in conv(verts)``; returns ``(is_member, certificate)``.

    ``certificate`` is ``("vertex", index)``, ``("lp", weights)`` or
    ``("bound", coordinate_index, direction)``.  ``weights`` is a verified
    nonnegative convex combination (checked exactly here).
    """
    p = tuple(F(v) for v in p)
    for i, v in enumerate(verts):
        if v == p:
            return True, ("vertex", i)
    if not verts:
        return False, ("empty", None)
    for j in range(len(p)):
        lo = min(v[j] for v in verts)
        hi = max(v[j] for v in verts)
        if p[j] < lo:
            return False, ("bound", j, "lo")
        if p[j] > hi:
            return False, ("bound", j, "hi")
    dim = len(p)
    m = len(verts)
    # equations: sum_i lambda_i v_i[j] = p[j] for each coordinate, sum lambda = 1
    rows = []
    rhs = []
    for j in range(dim):
        rows.append([verts[i][j] for i in range(m)])
        rhs.append(p[j])
    rows.append([F(1)] * m)
    rhs.append(F(1))
    # drop redundant rows via exact rref on the augmented system
    aug = [rows[i] + [rhs[i]] for i in range(len(rows))]
    R, _pivots, _rk = rref(aug)
    M = []
    dvec = []
    for i in range(len(R)):
        coeff = R[i][:m]
        if all(v == 0 for v in coeff):
            if R[i][m] != 0:
                return False, ("inconsistent", None)
            continue
        M.append(coeff)
        dvec.append(R[i][m])
    if not M:
        return True
    x = lp_feasible(M, dvec)
    if x is None:
        return False, ("lp_infeasible", None)
    # exact re-verification of the certificate
    if any(v < 0 for v in x):
        raise AssertionError("negative weight in LP certificate")
    if sum(x) != 1:
        raise AssertionError("weights do not sum to one")
    for j in range(dim):
        if sum((x[i] * verts[i][j] for i in range(m)), F(0)) != p[j]:
            raise AssertionError("convex combination mismatch")
    return True, ("lp", tuple(x))


# ---------------------------------------------------------------------------
# Declared tensor catalogue (definitions transcribed from committed sibling
# *text*; nothing is imported from sibling lanes)
# ---------------------------------------------------------------------------


def delta_tensor(r, k=3):
    return tensor_from_terms([(tuple([i] * k), 1) for i in range(r)], [r] * k)


def mm2_tensor():
    terms = []
    for i, j, k in product((0, 1), repeat=3):
        terms.append(((2 * i + j, 2 * j + k, 2 * k + i), 1))
    return tensor_from_terms(terms, [4, 4, 4])


def w3_tensor():
    return tensor_from_terms([((0, 1, 1), 1), ((1, 0, 1), 1), ((1, 1, 0), 1)], [2, 2, 2])


def ghz3_tensor():
    return tensor_from_terms([((0, 0, 0), 1), ((1, 1, 1), 1)], [2, 2, 2])


def u3_cw2_tensor():
    terms = []
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            terms.append((key, 1))
    return tensor_from_terms(terms, [3, 3, 3])


def slices_tensor(S):
    dA = len(S)
    dB = len(S[0])
    dC = len(S[0][0])
    terms = []
    for a, M in enumerate(S):
        for b in range(dB):
            for c in range(dC):
                if M[b][c] != 0:
                    terms.append(((a, b, c), M[b][c]))
    return tensor_from_terms(terms, [dA, dB, dC])


def t_sk_tensor():
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    return slices_tensor([A1, A2, A3])


def s_prime_tensor():
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    return slices_tensor([N1, N2, N3])


def _gf4_mul(a, b):
    tbl = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
    return tbl[a][b]


def oa_tensor(sign_minus=False):
    terms = []
    for i in range(4):
        for j in range(4):
            key = (i, j, i ^ j, i ^ _gf4_mul(2, j))
            s = -1 if (sign_minus and key == (0, 0, 0, 0)) else 1
            terms.append((key, s))
    return tensor_from_terms(terms, [4, 4, 4, 4])


PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)


def m_lift_tensor(phi, signs):
    supp = {}
    for a in range(4):
        for b in range(4):
            idx = 4 * a + b
            supp[(a, b, a ^ b, phi[idx])] = F(signs[idx])
    return ((4, 4, 4, 4), {k: v for k, v in supp.items() if v != 0})


def _bit(x, i):
    return (x >> i) & 1


def alpha_trivial(a, b):
    return 1


def alpha_pauli_hl(a, b):
    return -1 if (_bit(a, 1) and _bit(b, 0)) else 1


def alpha_alternating(a, b):
    e = (_bit(a, 1) * _bit(b, 0) + _bit(a, 0) * _bit(b, 1)) % 2
    return -1 if e else 1


def cocycle_4party(kind="trivial"):
    if kind == "trivial":
        alpha = alpha_trivial
    elif kind == "pauli":
        alpha = alpha_pauli_hl
    elif kind == "alternating":
        alpha = alpha_alternating
    else:
        raise ValueError(kind)
    terms = []
    for a in range(4):
        for b in range(4):
            c = a ^ b
            terms.append(((a, b, c, c), alpha(a, b)))
    return tensor_from_terms(terms, [4, 4, 4, 4])


def build_catalogue():
    """Return the declared matched catalogue used by this lane."""
    return {
        # three-party, local dimension 2
        "GHZ_3": ghz3_tensor(),
        "W_3": w3_tensor(),
        # three-party, local dimension 3
        "Y_3": delta_tensor(3, 3),
        "Delta_3": delta_tensor(3, 3),
        "T_sk": t_sk_tensor(),
        "S_prime": s_prime_tensor(),
        "U_3_cw2": u3_cw2_tensor(),
        # three-party, local dimension 4
        "Delta_4": delta_tensor(4, 3),
        "M_2": mm2_tensor(),
        # four-party, local dimension 4
        "T_trivial": cocycle_4party("trivial"),
        "T_pauli": cocycle_4party("pauli"),
        "T_alternating": cocycle_4party("alternating"),
        "OA_plus": oa_tensor(False),
        "OA_minus": oa_tensor(True),
        "m0": m_lift_tensor(PHI_M0, SIGNS_M0),
        "m1": m_lift_tensor(PHI_M1, SIGNS_M1),
    }


CANONICAL_MASKS = {2: (1,), 3: (1, 3, 5), 4: (1, 3, 5, 7, 9, 11, 13)}


def cut_profile_ledger(t):
    """Exact ranks and flatness of every canonical cut (smaller side)."""
    dims = t[0]
    n = len(dims)
    out = []
    for mask in CANONICAL_MASKS[n]:
        G = cut_gram(t, mask)
        spec, method, r, tr = normalized_gram_spectrum(G)
        flat = (method in ("flat", "diagonal")) and spec is not None and \
            all(spec[i] == spec[0] for i in range(r)) and spec[0] == F(1, r)
        out.append({
            "mask": mask,
            "rank": r,
            "trace": str(tr),
            "spectrum_method": method,
            "spectrum": None if spec is None else [str(v) for v in spec],
            "flat": bool(flat),
        })
    return out


# ---------------------------------------------------------------------------
# Determinant-cubic GL invariant for 3x3x3 tensors (Theorem OS-4)
# ---------------------------------------------------------------------------


def slices_party(t, party=0):
    """Matrices ``M_a[b][c] = T[a][b][c]`` with ``a`` the party-``party`` index."""
    dims, supp = t
    da = dims[party]
    others = [i for i in range(len(dims)) if i != party]
    db, dc = dims[others[0]], dims[others[1]]
    out = [[[F(0) for _ in range(dc)] for _ in range(db)] for _ in range(da)]
    for u, c in supp.items():
        out[u[party]][u[others[0]]][u[others[1]]] = c
    return out


def det3(M):
    return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))


def det_cubic(t, party=0):
    """Coefficients of the ternary cubic ``x -> det(sum_a x_a M_a)``.

    Returns a dict mapping exponent triples ``(e0,e1,e2)`` to exact Fractions
    (only nonzero coefficients).  Defined for 3x3x3 tensors (``dims == (3,3,3)``).
    """
    if t[0] != (3, 3, 3):
        raise ValueError("det_cubic requires dims (3,3,3)")
    S = slices_party(t, party)
    coeffs = {}
    for perm in product(range(3), repeat=3):
        if len(set(perm)) != 3:
            continue
        inv = sum(1 for i in range(3) for j in range(i + 1, 3) if perm[i] > perm[j])
        sign = F(-1) if inv % 2 else F(1)
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    val = sign * S[a][0][perm[0]] * S[b][1][perm[1]] * S[c][2][perm[2]]
                    if val != 0:
                        e = [0, 0, 0]
                        e[a] += 1
                        e[b] += 1
                        e[c] += 1
                        key = tuple(e)
                        coeffs[key] = coeffs.get(key, F(0)) + val
    return {k: v for k, v in coeffs.items() if v != 0}


def cubic_substitute(cubic, M):
    """Return the cubic ``x -> F(M x)`` for a rational 3x3 matrix ``M``."""
    rows = [[(F(M[j][i]), F(0)) for i in range(3)] for j in range(3)]
    out = {}
    for key, c in cubic.items():
        forms = []
        for j in range(3):
            forms.extend([rows[j]] * key[j])
        if not forms:
            continue
        term = cubic_product_of_forms(forms, (F(c), F(0)))
        for k, v in term.items():
            prev = out.get(k, (F(0), F(0)))
            out[k] = _gadd(prev, v)
    return {k: v[0] for k, v in out.items() if v != (F(0), F(0))}


def _gmul(z, w):
    """Multiply Gaussian rationals represented as pairs ``(a, b)``."""
    return (z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0])


def _gadd(z, w):
    return (z[0] + w[0], z[1] + w[1])


def cubic_product_of_forms(forms, scalar=(F(1), F(0))):
    """Expand ``scalar * prod_i (forms[i][0] x0 + forms[i][1] x1 + forms[i][2] x2)``.

    Coefficients are Gaussian rationals ``(a, b)``; returns dict power -> pair.
    """
    poly = {(0, 0, 0): (F(1), F(0))}
    for form in forms:
        form = [(F(c[0]), F(c[1])) if isinstance(c, tuple) else (F(c), F(0))
                for c in form]
        nxt = {}
        for key, coef in poly.items():
            for j in range(3):
                if form[j] == (F(0), F(0)):
                    continue
                nkey = list(key)
                nkey[j] += 1
                nkey = tuple(nkey)
                val = _gmul(coef, form[j])
                prev = nxt.get(nkey, (F(0), F(0)))
                nxt[nkey] = _gadd(prev, val)
        poly = {k: v for k, v in nxt.items() if v != (F(0), F(0))}
    if scalar != (F(1), F(0)):
        poly = {k: _gmul(v, scalar) for k, v in poly.items()}
    return {k: v for k, v in poly.items() if v != (F(0), F(0))}


def verify_cubic_factorization(cubic, forms, scalar=(F(1), F(0))):
    """Verify ``cubic == scalar * prod(forms)`` exactly; returns (ok, expanded)."""
    expanded = cubic_product_of_forms(forms, scalar)
    target = {k: (v, F(0)) for k, v in cubic.items()}
    return expanded == target, expanded
