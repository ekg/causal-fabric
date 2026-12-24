"""Independent audit implementation for Round-22 campaigns."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations


def partitions(n):
    out = []

    def go(i, cur, mx):
        if i == n:
            out.append(tuple(cur))
            return
        for c in range(mx + 1):
            cur.append(c)
            go(i + 1, cur, max(mx, c + 1))
            cur.pop()

    go(0, [], 0)
    return out


def dist_xor(t):
    n = 1 << t
    ps = partitions(n)
    best = None
    prof = None
    for p in ps:
        for q in ps:
            seen = {}
            ok = True
            for x in range(n):
                for y in range(n):
                    k = (p[x], q[y])
                    v = x ^ y
                    if k in seen and seen[k] != v:
                        ok = False
                        break
                    seen[k] = v
                if not ok:
                    break
            if ok:
                prod = len(set(p)) * len(set(q))
                if best is None or prod < best:
                    best, prof = prod, [len(set(p)), len(set(q))]
    return {"prod": best, "profile": prof, "common": n}


def triangle():
    ok_u = ok_d = True
    cu, cd = set(), set()
    for s in range(8):
        x = [(s >> i) & 1 for i in range(3)]
        y = x[0] ^ x[1] ^ x[2]
        cu.add(y)
        for i in range(3):
            other = [x[j] for j in range(3) if j != i]
            if (y ^ other[0] ^ other[1]) != x[i]:
                ok_u = False
        yd = (x[0] ^ x[1], x[1] ^ x[2])
        cd.add(yd)
        if (yd[0] ^ x[1]) != x[0] or (yd[1] ^ x[2]) != x[1]:
            ok_d = False
        x1 = yd[0] ^ x[0]
        if x1 != x[1] or (yd[1] ^ x1) != x[2]:
            ok_d = False
    return {"u_ok": ok_u, "d_ok": ok_d, "u_classes": len(cu), "d_classes": len(cd)}


NONBASES = {
    frozenset((0, 1, 2, 3)), frozenset((0, 1, 4, 5)), frozenset((0, 1, 6, 7)),
    frozenset((2, 3, 4, 5)), frozenset((2, 3, 6, 7)),
}


def vrank(S):
    S = frozenset(S)
    if len(S) <= 3:
        return len(S)
    if len(S) == 4 and S in NONBASES:
        return 3
    return min(4, len(S))


def vamos():
    subs = [frozenset(c) for r in range(9) for c in combinations(range(8), r)]
    sub_ok = True
    for A in subs:
        for B in subs:
            if vrank(A) + vrank(B) < vrank(A & B) + vrank(A | B):
                sub_ok = False
    A, B, C, D = (frozenset((0, 1)), frozenset((2, 3)), frozenset((4, 5)), frozenset((6, 7)))
    lhs = sum(vrank(x | y) for x in (A,) for y in (B, C, D)) + vrank(B | C) + vrank(B | D)
    rhs = vrank(A) + vrank(B) + vrank(C | D) + vrank(A | B | C) + vrank(A | B | D)
    return {"ok": sub_ok and lhs < rhs, "submodular": sub_ok, "lhs": lhs, "rhs": rhs, "defect": lhs - rhs}


ZY = {
    frozenset(): 0,
    frozenset((0,)): 2, frozenset((1,)): 2, frozenset((2,)): 2, frozenset((3,)): 2,
    frozenset((0, 1)): 4,
    frozenset((0, 2)): 3, frozenset((0, 3)): 3,
    frozenset((1, 2)): 3, frozenset((1, 3)): 3, frozenset((2, 3)): 3,
    frozenset((0, 1, 2)): 4, frozenset((0, 1, 3)): 4,
    frozenset((0, 2, 3)): 4, frozenset((1, 2, 3)): 4,
    frozenset((0, 1, 2, 3)): 4,
}


def zy():
    subs = [frozenset(c) for r in range(5) for c in combinations(range(4), r)]
    sub_ok = True
    mono_ok = True
    for A in subs:
        for B in subs:
            if A <= B and ZY[A] > ZY[B]:
                mono_ok = False
            if ZY[A] + ZY[B] < ZY[A & B] + ZY[A | B]:
                sub_ok = False

    def I(A, B, C=frozenset()):
        A, B = frozenset(A), frozenset(B)
        if C:
            return Fraction(ZY[A | C] + ZY[B | C] - ZY[A | B | C] - ZY[C])
        return Fraction(ZY[A] + ZY[B] - ZY[A | B])

    vals = {
        "I_AB": str(I((0,), (1,))),
        "I_A_CD": str(I((0,), (2, 3))),
        "I_CD_A": str(I((2,), (3,), frozenset((0,)))),
        "I_CD_B": str(I((2,), (3,), frozenset((1,)))),
        "I_CD": str(I((2,), (3,))),
    }
    val = I((0,), (1,)) + I((0,), (2, 3)) + 3 * I((2,), (3,), frozenset((0,))) + I((2,), (3,), frozenset((1,))) - 2 * I((2,), (3,))
    return {"ok": sub_ok and mono_ok and val == -1, "shannon": sub_ok and mono_ok, "vals": vals, "zy": str(val)}
