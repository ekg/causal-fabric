#!/usr/bin/env python3
"""Independent exact checker for W10-D lab (stdlib only; exact arithmetic)."""
from __future__ import annotations

import itertools
import json
import os
from fractions import Fraction


# minimal independent Q(sqrt 2) arithmetic
def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def mul(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def vscale(s, v):
    return [mul(s, x) for x in v]


def vadd(u, v):
    return [add(x, y) for x, y in zip(u, v)]


def inv(x):
    d = x[0] * x[0] - 2 * x[1] * x[1]
    assert d != 0
    return (x[0] / d, -x[1] / d)


def sign(x):
    a, b = x
    if a == 0 and b == 0:
        return 0
    if a >= 0 and b >= 0:
        return 1
    if a <= 0 and b <= 0:
        return -1
    if a > 0:
        return 1 if a * a > 2 * b * b else (-1 if a * a < 2 * b * b else 0)
    return -1 if a * a > 2 * b * b else (1 if a * a < 2 * b * b else 0)


def is_zero(x):
    return x[0] == 0 and x[1] == 0


def rank_q2(mat):
    m = [list(r) for r in mat]
    nr = len(m)
    nc = len(m[0]) if nr else 0
    r = 0
    for c in range(nc):
        piv = next((i for i in range(r, nr) if not is_zero(m[i][c])), None)
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        iv = inv(m[r][c])
        m[r] = [mul(iv, z) for z in m[r]]
        for i in range(nr):
            if i != r and not is_zero(m[i][c]):
                f = m[i][c]
                m[i] = [sub(m[i][j], mul(f, m[r][j])) for j in range(nc)]
        r += 1
        if r == nr:
            break
    return r


def consistent_q2(mat, rhs):
    nr = len(mat)
    nc = len(mat[0]) if nr else 0
    m = [list(mat[i]) + [rhs[i]] for i in range(nr)]
    r = 0
    for c in range(nc):
        piv = next((i for i in range(r, nr) if not is_zero(m[i][c])), None)
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        iv = inv(m[r][c])
        m[r] = [mul(iv, z) for z in m[r]]
        for i in range(nr):
            if i != r and not is_zero(m[i][c]):
                f = m[i][c]
                m[i] = [sub(m[i][j], mul(f, m[r][j])) for j in range(nc + 1)]
        r += 1
        if r == nr:
            break
    for i in range(r, nr):
        if all(is_zero(m[i][j]) for j in range(nc)) and not is_zero(m[i][nc]):
            return False, r
    return True, r


Q = (Fraction(0), Fraction(0))
ONE = (Fraction(1), Fraction(0))
F = lambda a, b=0: (Fraction(a), Fraction(b))


def chsh_rows():
    rows = []
    for (i, j) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        for a in (0, 1):
            for b in (0, 1):
                rows.append((i, j, a, b))
    return rows


def check_chsh(res):
    rows = chsh_rows()
    assigns = list(itertools.product((0, 1), repeat=4))
    dets = []
    for s in assigns:
        a = (s[0], s[1])
        b = (s[2], s[3])
        dets.append([ONE if (a[i] == aa and b[j] == bb) else Q for (i, j, aa, bb) in rows])
    A = [[dets[s][r] for s in range(16)] for r in range(16)]
    assert rank_q2(A) == 9
    assert rank_q2([[sub(dets[i][k], dets[0][k]) for k in range(16)] for i in range(1, 16)]) == 8
    E = {(0, 0): F(0, Fraction(1, 2)), (0, 1): F(0, Fraction(1, 2)),
         (1, 0): F(0, Fraction(1, 2)), (1, 1): F(0, Fraction(-1, 2))}
    Mq = []
    for (i, j, aa, bb) in rows:
        sgn = 1 if aa == bb else -1
        t = E[(i, j)] if sgn == 1 else (-E[(i, j)][0], -E[(i, j)][1])
        Mq.append(mul(add(ONE, t), F(Fraction(1, 4))))
    Mu = [F(Fraction(1, 4)) for _ in rows]
    # both satisfy the linear comparison equation (affine consistency)
    ok_mu, r_mu = consistent_q2(A, Mu)
    ok_mq, r_mq = consistent_q2(A, Mq)
    assert ok_mu and ok_mq and r_mu == r_mq == 9
    # uniform nonnegative witness
    p = [F(Fraction(1, 16)) for _ in range(16)]
    Ap = []
    for r in range(16):
        acc = Q
        for s in range(16):
            acc = add(acc, mul(A[r][s], p[s]))
        Ap.append(acc)
    assert all(is_zero(sub(x, y)) for x, y in zip(Ap, Mu))
    # quantum CHSH
    def S_det(s):
        a = (s[0], s[1])
        b = (s[2], s[3])
        c = lambda i, j: 1 if a[i] == b[j] else -1
        return c(0, 0) + c(0, 1) + c(1, 0) - c(1, 1)
    vals = [S_det(s) for s in assigns]
    assert set(vals) == {-2, 2}
    sq = add(add(E[(0, 0)], E[(0, 1)]), add(E[(1, 0)], (-E[(1, 1)][0], -E[(1, 1)][1])))
    assert is_zero(sub(sq, F(0, 2)))
    assert sign(sub(sq, F(2))) > 0  # violates deterministic max 2
    # Mq in affine hull: solve sum lambda_s det_s = Mq, sum lambda = 1
    mat = [[dets[s][r] for s in range(16)] for r in range(16)] + [[ONE] * 16]
    rhs = list(Mq) + [ONE]
    ok, rk = consistent_q2(mat, rhs)
    assert ok and rk == 9
    # no deterministic assignment equals M_u or M_q
    assert all(any(not is_zero(sub(dets[s][k], Mu[k])) for k in range(16)) for s in range(16))
    assert all(any(not is_zero(sub(dets[s][k], Mq[k])) for k in range(16)) for s in range(16))
    assert all(sign(x) > 0 for x in Mq)
    # compare to results.json
    c = res["chsh_affine_solvability"]
    assert c["rank_A"] == 9 and c["affine_rank_differences"] == 8
    assert c["linear_solution_dim"] == 7 and c["affine_solution_dim"] == 7
    assert c["same_affine_solvability_data"] is True
    assert c["uniform"]["feasible"] is True and c["quantum"]["feasible"] is False
    assert c["same_full_support"] is True


def check_cns(res):
    W00 = [F(1), F(0), F(0)]
    W10 = [F(1), F(1), F(0)]
    W01 = [F(1), F(0), F(1)]
    Wsep = [F(1), F(Fraction(1, 2)), F(Fraction(1, 2))]
    q = F(0, Fraction(1, 2))
    Wocb = [F(1), q, q]
    half = F(Fraction(1, 2))
    a = vadd(vscale(half, W10), vscale(half, W01))
    assert a == Wsep
    weights = [F(1, -1), q, q]
    assert add(add(weights[0], weights[1]), weights[2]) == ONE
    comb = [Q, Q, Q]
    for k, v in enumerate([W00, W10, W01]):
        comb = vadd(comb, vscale(weights[k], v))
    assert comb == Wocb
    assert sign(weights[0]) < 0 and sign(weights[1]) > 0 and sign(weights[2]) > 0
    # linear independence of the three definite-order points
    L = [[W00[i], W10[i], W01[i]] for i in range(3)]
    assert rank_q2(L) == 3
    # diamond and p_succ
    assert sign(sub(add(q, q), ONE)) > 0
    p_succ = add(half, mul(F(Fraction(1, 4)), add(q, q)))
    assert p_succ == F(Fraction(1, 2), Fraction(1, 4))
    assert sign(sub(p_succ, F(Fraction(3, 4)))) > 0
    # supports
    sup_sep = [i for i, x in enumerate(Wsep) if not is_zero(x)]
    sup_ocb = [i for i, x in enumerate(Wocb) if not is_zero(x)]
    assert sup_sep == sup_ocb == [0, 1, 2]
    c = res["cns_affine"]
    assert c["sep_decomposition_matches"] and c["ocb_signed_decomposition_matches"]
    assert c["ocb_weight_sum_is_one"] and c["rank_definite_points"] == 3
    assert c["separable_nonnegative_barycentric"] and c["ocb_barycentric_has_negative_component"]
    assert c["support_equal"] and c["diamond_violated"] and c["p_succ_gt_3_4"]


def check_parity(res):
    ctx = [(0, 1, "eq"), (1, 2, "eq"), (0, 2, "neq")]
    assigns = list(itertools.product((0, 1), repeat=3))
    sections = 0
    vals = []
    for s in assigns:
        ok = True
        for (i, j, rel) in ctx:
            if (rel == "eq") != (s[i] == s[j]):
                ok = False
        if ok:
            sections += 1
        vals.append(int(s[0] == s[1]) + int(s[1] == s[2]) + int(s[0] != s[2]))
    assert sections == 0 and set(vals) == {0, 2}
    # local model compatible, value 3
    # by hand: each of three allowed events has prob 1 for the uniform local model
    model_val = 3
    gap = model_val - max(vals)
    assert gap == 1
    assert res["parity_face"]["global_sections"] == 0
    assert res["parity_face"]["det_separator_max"] == 2
    assert res["parity_face"]["local_model_compatible"] is True


def check_mermin(res):
    contexts = [((0, 1, 2), 1), ((3, 4, 5), 1), ((6, 7, 8), 1),
                ((0, 3, 6), 1), ((1, 4, 7), 1), ((2, 5, 8), -1)]
    sec = 0
    total = 0
    for s in itertools.product((0, 1), repeat=9):
        total += 1
        ok = True
        for idx, want in contexts:
            prod = 1
            for k in idx:
                prod *= -1 if s[k] else 1
            if prod != want:
                ok = False
                break
        if ok:
            sec += 1
    assert total == 512 and sec == 0
    assert res["mermin"]["global_sections"] == 0 and res["mermin"]["assignments"] == 512
    allowed = []
    for idx, want in contexts:
        cnt = 0
        for vals in itertools.product((0, 1), repeat=3):
            prod = 1
            for v in vals:
                prod *= -1 if v else 1
            if prod == want:
                cnt += 1
        allowed.append(cnt)
    assert allowed == [4] * 6


def check_json_clean(obj):
    if isinstance(obj, float):
        raise AssertionError("float found in results.json")
    if isinstance(obj, dict):
        for v in obj.values():
            check_json_clean(v)
    elif isinstance(obj, list):
        for v in obj:
            check_json_clean(v)


def main():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(path, encoding="utf-8") as f:
        res = json.load(f)
    check_json_clean(res)
    check_chsh(res)
    check_cns(res)
    check_parity(res)
    check_mermin(res)
    assert res["all_checks_pass"] is True
    assert res["t14_independence"] is True
    profiles = [(r["CTX"], r["CNS"]) for r in res["t14_profiles"]]
    assert len(set(profiles)) == 4
    print("CHECK OK")


if __name__ == "__main__":
    main()
