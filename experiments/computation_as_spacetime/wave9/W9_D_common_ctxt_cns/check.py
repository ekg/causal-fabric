#!/usr/bin/env python3
"""
W9-D independent checker.

Recomputes the load-bearing claims of experiment.py through a separate
code path: explicit 16x16 matrices over Q(sqrt(2)) for the OCB process
block (PSD certificate, same-support pair, protocol functional, partial
traces), and independent enumeration for the CTX gluing / parity /
support / Mermin checks.  Compares against results.json and prints
CHECK OK.  Standard library only; exact arithmetic; no floating point.
"""

from fractions import Fraction as F
from itertools import product
import ast
import json
import os


# ---------------------------------------------------------------------------
# Exact arithmetic Q(sqrt(2)) (independent implementation)
# ---------------------------------------------------------------------------


class Q:
    __slots__ = ("u", "v")

    def __init__(self, u=0, v=0):
        self.u = F(u) if not isinstance(u, F) else u
        self.v = F(v) if not isinstance(v, F) else v

    def __add__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.u + o.u, self.v + o.v)

    def __sub__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.u - o.u, self.v - o.v)

    def __neg__(self):
        return Q(-self.u, -self.v)

    def __mul__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.u * o.u + 2 * self.v * o.v,
                 self.u * o.v + self.v * o.u)

    def __truediv__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        d = o.u * o.u - 2 * o.v * o.v
        assert d != 0
        return Q((self.u * o.u - 2 * self.v * o.v) / d,
                 (self.v * o.u - self.u * o.v) / d)

    def __eq__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return self.u == o.u and self.v == o.v

    def __hash__(self):
        return hash((self.u, self.v))

    def iszero(self):
        return self.u == 0 and self.v == 0

    def sgn(self):
        u, v = self.u, self.v
        if u == 0 and v == 0:
            return 0
        if u >= 0 and v >= 0:
            return 1
        if u <= 0 and v <= 0:
            return -1
        if u > 0:
            return 1 if u * u > 2 * v * v else (-1 if u * u < 2 * v * v else 0)
        return 1 if 2 * v * v > u * u else (-1 if 2 * v * v < u * u else 0)


Q0 = Q(0)
Q1 = Q(1)
QH = Q(F(1, 2))
QT = Q(F(1, 4))
SQ2 = Q(0, 1)
ISQ2 = Q(0, F(1, 2))


def qs(x):
    return {"a": str(x.u), "b": str(x.v)}


def parse_q(d):
    return Q(F(d["a"]), F(d["b"]))


def le1(x):
    return (Q1 - x).sgn() >= 0


def aq(x):
    return x if x.sgn() >= 0 else -x


# ---------------------------------------------------------------------------
# Dense matrix algebra over Q (16x16 and 4x4)
# ---------------------------------------------------------------------------


def zeros(n, m):
    return [[Q0 for _ in range(m)] for _ in range(n)]


def eye(n):
    M = zeros(n, n)
    for i in range(n):
        M[i][i] = Q1
    return M


def madd(A, B):
    n, m = len(A), len(A[0])
    return [[A[i][j] + B[i][j] for j in range(m)] for i in range(n)]


def mscale(A, c):
    c = c if isinstance(c, Q) else Q(c)
    return [[c * A[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    C = zeros(n, m)
    for i in range(n):
        Ai = A[i]
        Ci = C[i]
        for t in range(k):
            a = Ai[t]
            if a.iszero():
                continue
            Bt = B[t]
            for j in range(m):
                if not Bt[j].iszero():
                    Ci[j] = Ci[j] + a * Bt[j]
    return C


def mtrace(A):
    s = Q0
    for i in range(len(A)):
        s = s + A[i][i]
    return s


def meq(A, B):
    return A == B


def kron(A, B):
    n, m = len(A), len(A[0])
    p, q = len(B), len(B[0])
    C = zeros(n * p, m * q)
    for i in range(n):
        for j in range(m):
            a = A[i][j]
            if a.iszero():
                continue
            for r in range(p):
                for s in range(q):
                    C[i * p + r][j * q + s] = a * B[r][s]
    return C


def kron4(A, B, C, D):
    return kron(kron(kron(A, B), C), D)


def is_psd(M):
    """Exact symmetric indefinite (LDL^T) PSD test without pivoting."""
    n = len(M)
    for i in range(n):
        for j in range(n):
            if M[i][j] != M[j][i]:
                return False
    A = [row[:] for row in M]
    for k in range(n):
        piv = A[k][k]
        if piv.sgn() < 0:
            return False
        if piv.iszero():
            for i in range(k + 1, n):
                if not A[i][k].iszero() or not A[k][i].iszero():
                    return False
            continue
        for i in range(k + 1, n):
            fac = A[i][k] / piv
            if fac.iszero():
                continue
            for j in range(k, n):
                A[i][j] = A[i][j] - fac * A[k][j]
            for j in range(k + 1, n):
                A[j][i] = A[i][j]
    return True


# ---------------------------------------------------------------------------
# Explicit Pauli matrices and the OCB block
# ---------------------------------------------------------------------------

I2 = [[Q1, Q0], [Q0, Q1]]
X2 = [[Q0, Q1], [Q1, Q0]]
Z2 = [[Q1, Q0], [Q0, Q(-1)]]


def proj(P, s):
    return mscale(madd(I2, mscale(P, Q(s))), QH)


def W_matrix(a, b):
    a = a if isinstance(a, Q) else Q(a)
    b = b if isinstance(b, Q) else Q(b)
    T1 = kron4(I2, Z2, Z2, I2)
    T2 = kron4(Z2, I2, X2, Z2)
    I16 = eye(16)
    return mscale(madd(madd(I16, mscale(T1, a)), mscale(T2, b)), QT)


T1M = kron4(I2, Z2, Z2, I2)
T2M = kron4(Z2, I2, X2, Z2)
I16M = eye(16)


def protocol_operator():
    """Return S such that p_succ(W) = Tr(W S), in the declared protocol."""
    rho = mscale(I2, QH)
    xi4 = {}
    eta4 = {}
    for x in (0, 1):
        for a in (0, 1):
            xi4[(x, a)] = kron(proj(Z2, 1 if x == 0 else -1),
                               proj(Z2, 1 if a == 0 else -1))
    for y in (0, 1):
        for b in (0, 1):
            eta4[(y, b, 1)] = kron(proj(Z2, 1 if y == 0 else -1), rho)
            eta4[(y, b, 0)] = kron(proj(X2, 1 if y == 0 else -1),
                                   proj(Z2, 1 if (b + y) % 2 == 0 else -1))
    S = zeros(16, 16)
    for a in (0, 1):
        for b in (0, 1):
            for y in (0, 1):
                M = kron(xi4[(b, a)], eta4[(y, b, 0)])
                S = madd(S, mscale(M, Q(F(1, 8))))
            for x in (0, 1):
                M = kron(xi4[(x, a)], eta4[(a, b, 1)])
                S = madd(S, mscale(M, Q(F(1, 8))))
    return S


def trace_prod(W, M):
    s = Q0
    for i in range(16):
        for j in range(16):
            s = s + W[i][j] * M[j][i]
    return s


def partial_trace_A(W):
    """Trace over B1,B2 -> 4x4 matrix on (A1,A2)."""
    out = zeros(4, 4)
    for i1 in range(2):
        for i2 in range(2):
            for j1 in range(2):
                for j2 in range(2):
                    s = Q0
                    for b1 in range(2):
                        for b2 in range(2):
                            r = i1 * 8 + i2 * 4 + b1 * 2 + b2
                            c = j1 * 8 + j2 * 4 + b1 * 2 + b2
                            s = s + W[r][c]
                    out[i1 * 2 + i2][j1 * 2 + j2] = s
    return out


def partial_trace_B(W):
    """Trace over A1,A2 -> 4x4 matrix on (B1,B2)."""
    out = zeros(4, 4)
    for k1 in range(2):
        for k2 in range(2):
            for l1 in range(2):
                for l2 in range(2):
                    s = Q0
                    for a1 in range(2):
                        for a2 in range(2):
                            r = a1 * 8 + a2 * 4 + k1 * 2 + k2
                            c = a1 * 8 + a2 * 4 + l1 * 2 + l2
                            s = s + W[r][c]
                    out[k1 * 2 + k2][l1 * 2 + l2] = s
    return out


def check_cns_block(res):
    cns = res["cns_diamond"]
    errs = []

    # (1) Pauli relations by explicit matrix multiplication.
    if not meq(mmul(T1M, T1M), I16M):
        errs.append("T1^2 != I")
    if not meq(mmul(T2M, T2M), I16M):
        errs.append("T2^2 != I")
    if not meq(madd(mmul(T1M, T2M), mmul(T2M, T1M)), zeros(16, 16)):
        errs.append("T1 T2 + T2 T1 != 0")

    # (2) U^2 = (a^2+b^2) I for sample rational points.
    for a, b in [(F(1, 2), F(1, 2)), (F(3, 5), F(3, 5)), (F(1), F(0)),
                 (F(0), F(1)), (F(2, 3), F(1, 3)), (F(-1, 2), F(1, 4))]:
        U = madd(mscale(T1M, Q(a)), mscale(T2M, Q(b)))
        U2 = mmul(U, U)
        if not meq(U2, mscale(I16M, Q(a * a + b * b))):
            errs.append("U^2 identity failed at %s,%s" % (a, b))

    # (3) PSD classification on rational grid, via exact LDL test.
    grid = [(F(0), F(0)), (F(1), F(0)), (F(1, 2), F(1, 2)),
            (F(3, 5), F(3, 5)), (F(2, 3), F(2, 3)),
            (F(3, 4), F(3, 4)), (F(1), F(1)), (F(-1, 2), F(1, 2))]
    for a, b in grid:
        W = W_matrix(a, b)
        psd = is_psd(W)
        expected = (a * a + b * b <= 1)
        if psd != expected:
            errs.append("PSD mismatch at %s,%s: %s vs %s" % (a, b, psd, expected))

    # (4) Named processes, protocol values, same support, reductions.
    W_OCB = W_matrix(ISQ2, ISQ2)
    W_pinch = W_matrix(ISQ2, Q(0))
    W_sep = W_matrix(Q(F(1, 2)), Q(F(1, 2)))
    W_oneA = W_matrix(Q(1), Q(0))
    W_oneB = W_matrix(Q(0), Q(1))
    W_mix = W_matrix(Q(0), Q(0))

    # PSD of W_OCB via U^2 = I and U symmetric; W_sep via LDL.
    U_ocb = madd(mscale(T1M, ISQ2), mscale(T2M, ISQ2))
    if not meq(mmul(U_ocb, U_ocb), I16M):
        errs.append("U_OCB^2 != I")
    if not is_psd(W_sep):
        errs.append("W_sep not PSD by LDL")
    if not is_psd(W_pinch):
        errs.append("W_pinch not PSD by LDL")

    S = protocol_operator()
    named = {"W_OCB": W_OCB, "W_pinch": W_pinch, "W_sep": W_sep,
             "W_oneA": W_oneA, "W_oneB": W_oneB, "W_mix": W_mix}
    expected_p = {
        "W_OCB": Q(F(1, 2)) + Q(0, F(1, 4)),
        "W_pinch": Q(F(1, 2)) + Q(0, F(1, 8)),
        "W_sep": Q(F(3, 4)),
        "W_oneA": Q(F(3, 4)),
        "W_oneB": Q(F(3, 4)),
        "W_mix": Q(F(1, 2)),
    }
    for name, W in named.items():
        p = trace_prod(W, S)
        if p != expected_p[name]:
            errs.append("p_succ mismatch %s: %s vs %s" % (name, p, expected_p[name]))
        stored = parse_q(cns["named_processes"][name]["protocol"]["p_succ"])
        if stored != p:
            errs.append("stored p_succ mismatch %s" % name)

    # protocol normalization: Tr(W T_{a,b,bp}) = 1 for all 8 profiles.
    rho = mscale(I2, QH)
    for a in (0, 1):
        for b in (0, 1):
            for bp in (0, 1):
                T = zeros(16, 16)
                for x in (0, 1):
                    for y in (0, 1):
                        xi = kron(proj(Z2, 1 if x == 0 else -1),
                                  proj(Z2, 1 if a == 0 else -1))
                        if bp == 1:
                            eta = kron(proj(Z2, 1 if y == 0 else -1), rho)
                        else:
                            eta = kron(proj(X2, 1 if y == 0 else -1),
                                       proj(Z2, 1 if (b + y) % 2 == 0 else -1))
                        T = madd(T, kron(xi, eta))
                for W in (W_OCB, W_sep, W_pinch):
                    if trace_prod(W, T) != Q1:
                        errs.append("normalization failed")
                        break

    # Same-support pair: Hilbert-Schmidt coefficients against I, T1, T2.
    def hs_coeffs(W):
        return [mtrace(W) / Q(16), mtrace(mmul(W, T1M)) / Q(16),
                mtrace(mmul(W, T2M)) / Q(16)]

    c_sep = hs_coeffs(W_sep)
    c_ocb = hs_coeffs(W_OCB)
    sup_sep = [i for i, c in enumerate(c_sep) if not c.iszero()]
    sup_ocb = [i for i, c in enumerate(c_ocb) if not c.iszero()]
    if sup_sep != [0, 1, 2] or sup_ocb != [0, 1, 2]:
        errs.append("same-support coefficients unexpected: %s %s" % (sup_sep, sup_ocb))
    # reconstruction from the three orthogonal basis elements
    def reconstruct(cs):
        return madd(madd(mscale(I16M, cs[0]), mscale(T1M, cs[1])),
                    mscale(T2M, cs[2]))
    if not meq(reconstruct(c_sep), W_sep) or not meq(reconstruct(c_ocb), W_OCB):
        errs.append("HS reconstruction failed")
    # orthogonality of the three basis elements
    if not (mtrace(T1M).iszero() and mtrace(T2M).iszero()
            and mtrace(mmul(T1M, T2M)).iszero()):
        errs.append("I,T1,T2 not orthogonal")
    if not (mtrace(mmul(T1M, T1M)) == Q(16)
            and mtrace(mmul(T2M, T2M)) == Q(16)):
        errs.append("T1,T2 normalization wrong")

    # W_sep = (1/2) W(1,0) + (1/2) W(0,1)
    if not meq(W_sep, mscale(madd(W_oneA, W_oneB), QH)):
        errs.append("W_sep decomposition failed")

    # Proper-lab reductions: partial traces equal 4x4 identities.
    I4 = eye(4)
    for W in (W_OCB, W_sep, W_pinch):
        if not meq(partial_trace_A(W), I4):
            errs.append("reduction A != I4")
        if not meq(partial_trace_B(W), I4):
            errs.append("reduction B != I4")

    # Classification grid stored in results matches independent rule.
    for row in cns["classification_grid"]:
        a = F(row["a"])
        b = F(row["b"])
        valid = (a * a + b * b <= 1)
        diamond = (abs(a) + abs(b) <= 1)
        if row["valid_process"] != valid:
            errs.append("stored valid mismatch %s,%s" % (a, b))
        if row["causally_separable_diamond"] != diamond:
            errs.append("stored diamond mismatch %s,%s" % (a, b))

    # Segment endpoint/threshold identities.
    t_star = SQ2 - Q1
    if t_star != Q(-1, 1):
        errs.append("t_star != sqrt2-1")
    # t* + 1 = sqrt2 -> (t*+1)^2 = 2 -> t*^2 + 2 t* - 1 = 0
    if not (t_star * t_star + Q(2) * t_star - Q1).iszero():
        errs.append("t_star quadratic failed")
    # p_succ at t=t* equals 3/4 and at t=1 equals (2+sqrt2)/4
    p_at_star = trace_prod(W_matrix(ISQ2, t_star * ISQ2), S)
    if p_at_star != Q(F(3, 4)):
        errs.append("p_succ at t* != 3/4")
    p_at_1 = trace_prod(W_OCB, S)
    if not (p_at_1 - Q(F(3, 4))).sgn() > 0:
        errs.append("p_succ(W_OCB) <= 3/4")
    # at t=2/5 < t*: p_succ < 3/4 and |a|+|b| < 1
    t40 = Q(F(2, 5))
    W40 = W_matrix(ISQ2, t40 * ISQ2)
    if not le1(aq(ISQ2) + aq(t40 * ISQ2)):
        errs.append("t=2/5 not separable")
    if (trace_prod(W40, S) - Q(F(3, 4))).sgn() >= 0:
        errs.append("p_succ(t=2/5) >= 3/4")

    return errs


# ---------------------------------------------------------------------------
# CTX block independent checks
# ---------------------------------------------------------------------------


def check_ctx_block(res):
    ctx = res["ctx_gluing"]
    errs = []

    vals = list(product((0, 1), repeat=3))
    S = {
        (0, 1): {(0, 0), (1, 1)},
        (1, 2): {(0, 0), (1, 1)},
        (0, 2): {(0, 1), (1, 0)},
    }
    secs = [g for g in vals
            if (g[0], g[1]) in S[(0, 1)] and (g[1], g[2]) in S[(1, 2)]
            and (g[0], g[2]) in S[(0, 2)]]
    if len(secs) != 0 or ctx["parity_triangle"]["n_global_sections"] != 0:
        errs.append("parity sections != 0")
    ells = [int(g[0] == g[1]) + int(g[1] == g[2]) + int(g[0] != g[2])
            for g in vals]
    if max(ells) != 2 or ctx["parity_triangle"]["separator_Pr_xy_Pr_yz_Pr_x_neq_z"]["max_over_atoms"] != 2:
        errs.append("parity max ell != 2")

    # compatibility of local uniform distributions on overlaps
    def marg(d, i):
        o = {}
        for k, v in d.items():
            o[k[i]] = o.get(k[i], F(0)) + v
        return o
    dXY = {(0, 0): F(1, 2), (1, 1): F(1, 2)}
    dYZ = {(0, 0): F(1, 2), (1, 1): F(1, 2)}
    dXZ = {(0, 1): F(1, 2), (1, 0): F(1, 2)}
    if not (marg(dXY, 0) == marg(dXZ, 0)
            and marg(dXY, 1) == marg(dYZ, 0)
            and marg(dYZ, 1) == marg(dXZ, 1)):
        errs.append("parity overlap marginals not compatible")

    # 4-cycle
    vals4 = list(product((0, 1), repeat=4))
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    S4 = [{(0, 0), (1, 1)}, {(0, 0), (1, 1)}, {(0, 0), (1, 1)}, {(0, 1), (1, 0)}]
    sec4 = [g for g in vals4
            if all((g[e[0]], g[e[1]]) in s for e, s in zip(edges, S4))]
    if len(sec4) != 0 or ctx["four_cycle"]["n_global_sections"] != 0:
        errs.append("4-cycle sections != 0")
    ell4 = []
    for g in vals4:
        v = 0
        for i, e in enumerate(edges):
            eq = g[e[0]] == g[e[1]]
            v += int(eq) if i < 3 else int(not eq)
        ell4.append(v)
    if max(ell4) != 3 or ctx["four_cycle"]["max_over_atoms"] != 3:
        errs.append("4-cycle max ell != 3")

    # tree gluing exactness, independently recomputed
    for case in ("case1_positive_Y_marginal", "case2_zero_mass_on_y1"):
        row = ctx["tree_gluing"][case]
        dxy = {ast.literal_eval(k): F(v) for k, v in row["d_XY"].items()}
        dyz = {ast.literal_eval(k): F(v) for k, v in row["d_YZ"].items()}
        stored_joint = {ast.literal_eval(k): F(v)
                        for k, v in row["joint"].items()}
        my = {}
        for (x, y), v in dxy.items():
            my[y] = my.get(y, F(0)) + v
        my2 = {}
        for (y, z), v in dyz.items():
            my2[y] = my2.get(y, F(0)) + v
        if my != my2:
            errs.append("tree marginals incompatible in %s" % case)
            continue
        joint = {}
        for (x, y), px in dxy.items():
            for (y2, z), pz in dyz.items():
                if y2 != y:
                    continue
                den = my[y]
                p = F(0) if den == 0 else px * pz / den
                if p != 0:
                    joint[(x, y, z)] = joint.get((x, y, z), F(0)) + p
        if joint != stored_joint:
            errs.append("tree joint mismatch in %s" % case)
        if sum(joint.values(), F(0)) != 1:
            errs.append("tree joint not normalized")
        # verify marginals
        mxy = {}
        myz = {}
        for (x, y, z), p in joint.items():
            mxy[(x, y)] = mxy.get((x, y), F(0)) + p
            myz[(y, z)] = myz.get((y, z), F(0)) + p
        if any(mxy.get(k, F(0)) != v for k, v in dxy.items()):
            errs.append("tree XY marginal mismatch")
        if any(myz.get(k, F(0)) != v for k, v in dyz.items()):
            errs.append("tree YZ marginal mismatch")

    # support tree contrast
    st = ctx["support_tree_contrast"]
    S_XY = {(0, 0), (1, 0)}
    S_YZ = {(1, 0), (1, 1)}
    sec = [g for g in vals if (g[0], g[1]) in S_XY and (g[1], g[2]) in S_YZ]
    if len(sec) != 0 or st["n_global_sections"] != 0:
        errs.append("support tree sections != 0")
    if st["overlap_projections_agree"]:
        errs.append("support tree overlap projections should differ")

    # pairwise-consistent support parity
    projX1 = {k[0] for k in S[(0, 1)]}
    projX2 = {k[0] for k in S[(0, 2)]}
    projY1 = {k[1] for k in S[(0, 1)]}
    projY2 = {k[0] for k in S[(1, 2)]}
    projZ1 = {k[1] for k in S[(1, 2)]}
    projZ2 = {k[1] for k in S[(0, 2)]}
    if not (projX1 == projX2 == projY1 == projY2 == projZ1 == projZ2 == {0, 1}):
        errs.append("support parity projections not pairwise consistent")
    if not ctx["support_parity_pairwise_consistent"]["pairwise_consistent"]:
        errs.append("stored support parity pairwise_consistent false")

    # Mermin
    rows = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]
    cols = [(0, 3, 6), (1, 4, 7), (2, 5, 8)]
    cnt = 0
    for g in product((1, -1), repeat=9):
        rp = [g[a] * g[b] * g[c] for a, b, c in rows]
        cp = [g[a] * g[b] * g[c] for a, b, c in cols]
        if rp == [1, 1, 1] and cp == [1, 1, -1]:
            cnt += 1
    if cnt != 0 or ctx["mermin_square"]["n_global_sections"] != 0:
        errs.append("Mermin sections != 0")

    return errs


# ---------------------------------------------------------------------------
# General hygiene and comparison
# ---------------------------------------------------------------------------


def has_float(x):
    if isinstance(x, float):
        return True
    if isinstance(x, dict):
        return any(has_float(v) for v in x.values())
    if isinstance(x, list):
        return any(has_float(v) for v in x)
    return False


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), encoding="utf-8") as f:
        res = json.load(f)
    errs = []
    if has_float(res):
        errs.append("results.json contains a float")
    errs += check_cns_block(res)
    errs += check_ctx_block(res)
    # key summary flags must be true
    sm = res["summary"]
    for key in ("W_OCB_p_succ_gt_3_4", "W_sep_p_succ_eq_3_4",
                "W_sep_W_OCB_same_support", "proper_reductions_all_equal",
                "p_succ_formula_all_match", "W_processes_square_identity",
                "tree_gluing_case1", "tree_gluing_case2",
                "support_parity_pairwise_consistent"):
        if sm[key] is not True:
            errs.append("summary flag not true: " + key)
    if errs:
        print("CHECK FAILED:")
        for e in errs:
            print(" -", e)
        raise SystemExit(1)
    print("CHECK OK")
    print("independent checks: explicit 16x16 OCB matrices/PSD/support/"
          "protocol/reductions and CTX enumeration/tree/support/Mermin")


if __name__ == "__main__":
    main()
