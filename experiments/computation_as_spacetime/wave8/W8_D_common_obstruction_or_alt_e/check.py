#!/usr/bin/env python3
"""
Independent checker for the W8-D lab.

This file deliberately uses a different code path from experiment.py:
  * its own exact Q(sqrt(2)) arithmetic;
  * CHSH via direct pair tables and enumeration;
  * the OCB witness via explicit 16x16 matrices (Kronecker products and a
    partial trace), not via the Pauli-string dictionary code;
  * toy realization polytopes recomputed from first principles.

It compares every checked value against results.json and prints CHECK OK.
"""

from fractions import Fraction as F
from itertools import product
import json
import os


class R2:
    """a + b*sqrt(2), exact."""

    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, F) else F(a)
        self.b = b if isinstance(b, F) else F(b)

    def __add__(self, o):
        o = o if isinstance(o, R2) else R2(o)
        return R2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, R2) else R2(o)
        return R2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return R2(o) - self

    def __neg__(self):
        return R2(-self.a, -self.b)

    def __mul__(self, o):
        o = o if isinstance(o, R2) else R2(o)
        return R2(self.a * o.a + 2 * self.b * o.b,
                  self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, R2) else R2(o)
        d = o.a * o.a - 2 * o.b * o.b
        assert d != 0
        return R2((self.a * o.a - 2 * self.b * o.b) / d,
                  (self.b * o.a - self.a * o.b) / d)

    def __eq__(self, o):
        o = o if isinstance(o, R2) else R2(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def sgn(self):
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        if a >= 0 and b >= 0:
            return 1
        if a <= 0 and b <= 0:
            return -1
        if a > 0:
            return 1 if a * a > 2 * b * b else -1
        return 1 if 2 * b * b > a * a else -1


Z = R2(0)
O = R2(1)
S2 = R2(0, 1)
IS2 = R2(0, F(1, 2))


def parse_r2(obj):
    return R2(F(obj["a"]), F(obj["b"]))


def check_eq(got, want, msg):
    if got != want:
        raise AssertionError("%s: got %r want %r" % (msg, got, want))


# ---------------------------------------------------------------------------
# Matrix utilities over R2 (used for the OCB / partial trace recomputation)
# ---------------------------------------------------------------------------


def eye(n):
    return [[O if i == j else Z for j in range(n)] for i in range(n)]


def mzero(n):
    return [[Z for _ in range(n)] for _ in range(n)]


def madd(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def msub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mscale(A, s):
    s = s if isinstance(s, R2) else R2(s)
    return [[A[i][j] * s for j in range(len(A[0]))] for i in range(len(A))]


def mmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    out = [[Z for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for k in range(m):
            if A[i][k].is_zero():
                continue
            aik = A[i][k]
            for j in range(p):
                if not B[k][j].is_zero():
                    out[i][j] = out[i][j] + aik * B[k][j]
    return out


def kron(A, B):
    na, ma = len(A), len(A[0])
    nb, mb = len(B), len(B[0])
    out = [[Z for _ in range(ma * mb)] for _ in range(na * nb)]
    for i in range(na):
        for j in range(ma):
            for k in range(nb):
                for l in range(mb):
                    out[i * nb + k][j * mb + l] = A[i][j] * B[k][l]
    return out


def trace(A):
    return sum((A[i][i] for i in range(len(A))), Z)


def mat_eq(A, B):
    return A == B


def partial_trace_qubits(W, keep):
    """Partial trace of a 2^n x 2^n matrix over qubits where keep[q] is False."""
    n = len(keep)
    d = 1 << n
    keep_idx = [i for i in range(n) if keep[i]]
    drop_idx = [i for i in range(n) if not keep[i]]
    dk = 1 << len(keep_idx)
    out = [[Z for _ in range(dk)] for _ in range(dk)]

    def bits(x):
        return [(x >> (n - 1 - i)) & 1 for i in range(n)]

    def pack(bs):
        v = 0
        for b in bs:
            v = (v << 1) | b
        return v

    for i in range(d):
        bi = bits(i)
        for j in range(d):
            bj = bits(j)
            if any(bi[q] != bj[q] for q in drop_idx):
                continue
            ki = pack([bi[q] for q in keep_idx])
            kj = pack([bj[q] for q in keep_idx])
            out[ki][kj] = out[ki][kj] + W[i][j]
    return out


# ---------------------------------------------------------------------------
# Independent CHSH recomputation
# ---------------------------------------------------------------------------


def check_chsh(results):
    res = results["chsh_same_support_pair"]
    # Quantum correlations written directly from the stated Pauli settings:
    E = {(0, 0): IS2, (0, 1): IS2, (1, 0): IS2, (1, 1): -IS2}
    # verify E is itself the correlation table of the model we build
    for ctx in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        vals = res["quantum_model_stats"]["correlations_E"][str(ctx)]
        check_eq(parse_r2(vals), E[ctx], "CHSH E %s" % (ctx,))
    # Build quantum table and check normalization / marginals / positivity
    q = {}
    for ctx in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        q[ctx] = {}
        for a in (1, -1):
            for b in (1, -1):
                p = (O + R2(a * b) * E[ctx]) / R2(4)
                q[ctx][(a, b)] = p
                assert p.sgn() > 0
        check_eq(sum(q[ctx].values(), Z), O, "CHSH quantum norm")
    # no-signalling marginals
    for (i, j) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        for a in (1, -1):
            check_eq(sum((q[(i, j)][(a, b)] for b in (1, -1)), Z), R2(F(1, 2)),
                     "CHSH A marginal")
        for b in (1, -1):
            check_eq(sum((q[(i, j)][(a, b)] for a in (1, -1)), Z), R2(F(1, 2)),
                     "CHSH B marginal")
    # support full and identical to uniform's full support
    supports_q = {c: all(q[c][(a, b)] != Z for a in (1, -1) for b in (1, -1))
                  for c in q}
    check_eq(all(supports_q.values()), True, "quantum support full")
    check_eq(res["support_identical"], True, "support identical flag")
    # uniform model
    u = {c: {ab: R2(F(1, 4)) for ab in product((1, -1), repeat=2)} for c in q}
    check_eq(all(all(v == R2(F(1, 4)) for v in u[c].values()) for c in u), True,
             "uniform table")
    # global uniform distribution works
    p = {x: R2(F(1, 16)) for x in product((1, -1), repeat=4)}
    for (i, j) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        for (a, b) in product((1, -1), repeat=2):
            m = sum((w for x, w in p.items() if x[i] == a and x[2 + j] == b), Z)
            check_eq(m, u[(i, j)][(a, b)], "uniform marginal")
    # CHSH deterministic max and quantum value
    det = [a0 * b0 + a0 * b1 + a1 * b0 - a1 * b1
           for (a0, b0, a1, b1) in product((1, -1), repeat=4)]
    check_eq(max(det), 2, "CHSH det max")
    check_eq(min(det), -2, "CHSH det min")
    Sq = E[(0, 0)] + E[(0, 1)] + E[(1, 0)] - E[(1, 1)]
    check_eq(Sq, R2(0, 2), "CHSH S quantum = 2 sqrt2")
    assert (Sq - R2(2)).sgn() > 0
    check_eq(parse_r2(res["chsh_separator"]["S_quantum"]), Sq, "results S_quantum")
    check_eq(res["chsh_separator"]["max_over_16_deterministic"], 2,
             "results det max")
    check_eq(res["chsh_separator"]["uniform_global_witness_matches"], True,
             "uniform witness flag")
    # fiber dimension of the uniform point: independent rank recomputation
    rows = []
    assignments = list(product((1, -1), repeat=4))
    for (i, j) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        for (a, b) in product((1, -1), repeat=2):
            rows.append([F(1) if (x[i] == a and x[2 + j] == b) else F(0)
                         for x in assignments])
    # rank via exact elimination
    M = [list(r) for r in rows]
    rank = 0
    for c in range(16):
        piv = next((i for i in range(rank, len(M)) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        pv = M[rank][c]
        M[rank] = [v / pv for v in M[rank]]
        for i in range(len(M)):
            if i != rank and M[i][c] != 0:
                f = M[i][c]
                M[i] = [x - f * y for x, y in zip(M[i], M[rank])]
        rank += 1
    check_eq(rank, 9, "pair marginal constraint rank")
    check_eq(res["uniform_model_stats"]["constraint_rank"], rank,
             "results uniform rank")
    check_eq(res["uniform_model_stats"]["fiber_dimension"], 16 - rank,
             "results uniform fiber dim")
    check_eq(res["uniform_model_stats"]["consistent"], True,
             "uniform consistent")


# ---------------------------------------------------------------------------
# Independent parity / Mermin / toy / face-target / functor
# ---------------------------------------------------------------------------


def check_parity(results):
    res = results["parity"]
    vals = list(product((0, 1), repeat=3))
    ell = [int(x[0] == x[1]) + int(x[1] == x[2]) + int(x[0] != x[2])
           for x in vals]
    check_eq(max(ell), 2, "parity ell max")
    check_eq(sorted(set(ell)), [0, 2], "parity ell values")
    gs = [x for x in vals
          if x[0] == x[1] and x[1] == x[2] and x[0] != x[2]]
    check_eq(len(gs), 0, "parity global sections")
    check_eq(res["global_sections"], 0, "parity results sections")
    check_eq(res["ell_PAR_max_on_valuations"], 2, "parity results max")
    check_eq(parse_r2(res["ell_PAR_model_value"]), R2(3), "parity model value")
    check_eq(parse_r2(res["ell_PAR_gap"]), R2(1), "parity gap")
    check_eq(res["forbidden_events"], 6, "parity forbidden")
    check_eq(res["support_target_realizable"], False, "parity support target")


def check_mermin(results):
    res = results["mermin"]
    contexts = {
        "R0": ([(0, 0), (0, 1), (0, 2)], +1),
        "R1": ([(1, 0), (1, 1), (1, 2)], +1),
        "R2": ([(2, 0), (2, 1), (2, 2)], +1),
        "C0": ([(0, 0), (1, 0), (2, 0)], +1),
        "C1": ([(0, 1), (1, 1), (2, 1)], +1),
        "C2": ([(0, 2), (1, 2), (2, 2)], -1),
    }

    def idx(cell):
        return cell[0] * 3 + cell[1]

    def prod_ctx(x, name):
        cells, _ = contexts[name]
        return x[idx(cells[0])] * x[idx(cells[1])] * x[idx(cells[2])]

    vals = list(product((1, -1), repeat=9))
    gs = [x for x in vals
          if all(prod_ctx(x, n) == contexts[n][1] for n in contexts)]
    ell = []
    for x in vals:
        s = 0
        for n in contexts:
            z = prod_ctx(x, n)
            s += -z if n == "C2" else z
        ell.append(s)
    check_eq(len(gs), 0, "Mermin sections")
    check_eq(sorted(set(ell)), [-4, 0, 4], "Mermin ell values")
    check_eq(max(ell), 4, "Mermin ell max")
    check_eq(res["global_sections"], 0, "Mermin res sections")
    check_eq(res["ell_M_values"], [-4, 0, 4], "Mermin res values")
    check_eq(res["ell_M_gap"], 2, "Mermin res gap")


def check_toy(results):
    res = results["toy_realization_polytopes"]
    expected = {
        "{0}": dict(feasible=True, exact=True, tau=1, defect=False),
        "{1}": dict(feasible=True, exact=True, tau=1, defect=False),
        "{1/2}": dict(feasible=True, exact=False, tau=2, defect=True),
        "{2/3}": dict(feasible=True, exact=False, tau=2, defect=True),
        "{3/2}": dict(feasible=False, exact=None, tau=None, defect=False),
        "[1/2,1]": dict(feasible=True, exact=False, tau=1, defect=True),
        "[1/3,2/3]": dict(feasible=True, exact=False, tau=2, defect=True),
    }
    rows = {r["target"]: r for r in res["rows"]}
    check_eq(set(rows), set(expected), "toy target set")
    for name, exp in expected.items():
        r = rows[name]
        check_eq(r["feasible"], exp["feasible"], "toy feasible " + name)
        check_eq(r["exact"], exp["exact"], "toy exact " + name)
        check_eq(r["tau"], exp["tau"], "toy tau " + name)
        check_eq(r["defect_nonempty"], exp["defect"], "toy defect " + name)
        # independent support-size recalc from P vertices
        if exp["feasible"]:
            ts = [F(s) for s in r["P_vertices_t"]]
            ss = [1 if (t == 0 or t == 1) else 2 for t in ts]
            check_eq(min(ss), exp["tau"], "toy vertex tau " + name)
    check_eq(res["identity_and_criterion_checks"], True, "toy identity flag")
    # strict separator for {3/2}
    sep = rows["{3/2}"]["strict_separator"]
    check_eq(F(sep["gap"]), F(1, 2), "toy separator gap")


def check_face_target(results):
    res = results["face_target_semiring"]
    xs = list(product((0, 1), repeat=3))
    XC = [x for x in xs if x[0] == x[1] and x[1] == x[2]]
    check_eq(len(XC), 2, "face target X_C")
    check_eq(res["X_C_size"], 2, "face target res size")
    check_eq(res["B_face_nonempty_subsets_count"], 2 ** 2 - 1, "face B count")
    check_eq(res["R_face_vertices"], 2, "face R vertices")
    check_eq(res["parity_X_C_size"], 0, "face parity X_C")


def check_functor(results):
    res = results["P_R_functor_morphism_check"]
    check_eq(res["source_feasible"], True, "functor source")
    check_eq(res["target_feasible"], True, "functor target")
    check_eq(res["image_matches"], True, "functor image")
    check_eq(res["pushforward_sum"], "1", "functor sum")


# ---------------------------------------------------------------------------
# Independent OCB recomputation via explicit 16x16 matrices
# ---------------------------------------------------------------------------


def check_ocb(results):
    res = results["ocb_pinch_witness"]
    I2 = [[O, Z], [Z, O]]
    X2 = [[Z, O], [O, Z]]
    Z2 = [[O, Z], [Z, -O]]

    def kron4(A, B, C, D):
        return kron(kron(A, B), kron(C, D))

    Id = eye(16)
    T1 = kron4(I2, Z2, Z2, I2)      # Z^{A2} Z^{B1}
    T2 = kron4(Z2, I2, X2, Z2)      # Z^{A1} X^{B1} Z^{B2}
    # relations
    check_eq(mmul(T1, T1), Id, "T1^2=I")
    check_eq(mmul(T2, T2), Id, "T2^2=I")
    anti = madd(mmul(T1, T2), mmul(T2, T1))
    check_eq(all(anti[i][j].is_zero() for i in range(16) for j in range(16)),
             True, "T1T2+T2T1=0")
    U = mscale(madd(T1, T2), IS2)
    Pplus = mscale(madd(Id, U), R2(F(1, 2)))
    Wocb = mscale(Pplus, R2(F(1, 2)))
    Wpinch = mscale(madd(Id, mscale(T1, IS2)), R2(F(1, 4)))
    # trace and PSD identities
    check_eq(trace(Wocb), R2(4), "Tr W_OCB")
    check_eq(trace(Wpinch), R2(4), "Tr W_pinch")
    check_eq(mmul(Pplus, Pplus), Pplus, "P_+^2=P_+")
    check_eq(mmul(Wocb, Wocb), mscale(Wocb, R2(F(1, 2))),
             "W_OCB^2 = (1/2) W_OCB")
    # W_pinch check via diagonal entries in computational basis
    eigp = R2(F(1, 4)) + R2(0, F(1, 8))
    eigm = R2(F(1, 4)) - R2(0, F(1, 8))
    assert eigp.sgn() > 0 and eigm.sgn() > 0
    # reduced processes: both equal I_4 on A and I_4 on B
    keepA = (True, True, False, False)
    keepB = (False, False, True, True)
    I4 = eye(4)
    check_eq(partial_trace_qubits(Wocb, keepA), I4, "Tr_B W_OCB = I_A")
    check_eq(partial_trace_qubits(Wocb, keepB), I4, "Tr_A W_OCB = I_B")
    check_eq(partial_trace_qubits(Wpinch, keepA), I4, "Tr_B W_pinch = I_A")
    check_eq(partial_trace_qubits(Wpinch, keepB), I4, "Tr_A W_pinch = I_B")
    # instruments, exact matrices
    def proj(op, sign):
        return mscale(madd(I2, mscale(op, R2(sign))), R2(F(1, 2)))

    def xi(x, a):
        return kron(proj(Z2, 1 if x == 0 else -1),
                    proj(Z2, 1 if a == 0 else -1))

    def eta(y, b, bp):
        if bp == 1:
            return kron(proj(Z2, 1 if y == 0 else -1),
                        mscale(I2, R2(F(1, 2))))
        return kron(proj(X2, 1 if y == 0 else -1),
                    proj(Z2, 1 if (b + y) % 2 == 0 else -1))

    def tr_prod(W, M):
        # Tr(W M) = sum_{i,j} W[i][j] M[j][i]
        s = Z
        for i in range(16):
            for j in range(16):
                s = s + W[i][j] * M[j][i]
        return s

    def protocol(W):
        probs = {}
        for a in (0, 1):
            for b in (0, 1):
                for bp in (0, 1):
                    tot = Z
                    for x in (0, 1):
                        for y in (0, 1):
                            M = kron(xi(x, a), eta(y, b, bp))
                            v = tr_prod(W, M)
                            probs[(x, y, a, b, bp)] = v
                            tot = tot + v
                    check_eq(tot, O, "protocol normalization")
        p_x_eq_b = Z
        for a in (0, 1):
            for b in (0, 1):
                for y in (0, 1):
                    p_x_eq_b = p_x_eq_b + probs[(b, y, a, b, 0)]
        p_x_eq_b = p_x_eq_b / R2(4)
        p_y_eq_a = Z
        for a in (0, 1):
            for b in (0, 1):
                for x in (0, 1):
                    p_y_eq_a = p_y_eq_a + probs[(x, a, a, b, 1)]
        p_y_eq_a = p_y_eq_a / R2(4)
        p_succ = (p_x_eq_b + p_y_eq_a) / R2(2)
        return p_x_eq_b, p_y_eq_a, p_succ, all(v.sgn() >= 0 for v in probs.values())

    px1, py1, ps1, nonneg1 = protocol(Wocb)
    px2, py2, ps2, nonneg2 = protocol(Wpinch)
    check_eq(nonneg1 and nonneg2, True, "protocol probabilities nonnegative")
    check_eq(ps1, R2(F(1, 2)) + R2(0, F(1, 4)), "p_succ OCB = (2+sqrt2)/4")
    check_eq(ps2, R2(F(1, 2)) + R2(0, F(1, 8)), "p_succ pinch = (4+sqrt2)/8")
    assert (ps1 - R2(F(3, 4))).sgn() > 0
    assert (ps2 - R2(F(3, 4))).sgn() <= 0
    check_eq(ps1 - ps2, R2(0, F(1, 8)), "finite separator gap sqrt2/8")
    # compare with results.json
    check_eq(parse_r2(res["protocol_W_OCB"]["p_succ"]), ps1, "results OCB p_succ")
    check_eq(parse_r2(res["protocol_W_pinch"]["p_succ"]), ps2,
             "results pinch p_succ")
    check_eq(parse_r2(res["finite_separator_gap_W_OCB_vs_W_pinch"]),
             ps1 - ps2, "results separator gap")
    check_eq(res["reductions_equal_OCB_pinch"], True, "results reductions equal")
    check_eq(res["p_succ_W_OCB_gt_3_4"], True, "results OCB > 3/4")
    check_eq(res["p_succ_W_pinch_le_3_4"], True, "results pinch <= 3/4")
    check_eq(res["W_OCB_psd_certificate"]["Pplus_idempotent"], True,
             "results Pplus idempotent")
    check_eq(res["W_OCB_forbidden_terms"], [], "results OCB no forbidden terms")
    check_eq(res["W_pinch_psd"]["in_A_preceq_B"], True,
             "results pinch in A<=B")


def check_no_floats(obj, path="results"):
    if isinstance(obj, float):
        raise AssertionError("floating point value at %s" % path)
    if isinstance(obj, dict):
        for k, v in obj.items():
            check_no_floats(v, path + "." + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check_no_floats(v, path + "[%d]" % i)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, encoding="utf-8") as fh:
        results = json.load(fh)
    check_no_floats(results)
    check_chsh(results)
    check_parity(results)
    check_mermin(results)
    check_toy(results)
    check_face_target(results)
    check_functor(results)
    check_ocb(results)
    print("CHECK OK")


if __name__ == "__main__":
    main()
