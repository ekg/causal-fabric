"""Independent verifier for Wave-6 W6-A results.

Does NOT import experiment.py or w6a_lib.py.  Re-implements the strict
operational semantics, the composite/tensor/star constructions and the
Round-34 enumeration from scratch, then checks results.json against them.

Run from the repository root:

    python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/independent_check.py

Exits 0 iff all checks pass; prints a JSON summary.
"""
from __future__ import annotations

from collections import deque
from itertools import combinations
from pathlib import Path
import json
import math
import sys

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"

FAILS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)


def _ceil_sqrt(n):
    r = math.isqrt(n)
    return r if r * r == n else r + 1


def _ceil_2sqrt(n):
    s = math.isqrt(4 * n)
    return s if s * s == 4 * n else s + 1


# ---------------------------------------------------------------------------
# Independent strict semantics
# ---------------------------------------------------------------------------
class S:
    def __init__(self, R, A, masks, step, outputs, q0=0):
        self.R, self.A = R, A
        self.masks = list(masks)
        self.step = [list(r) for r in step]
        self.outputs = [tuple(o) for o in outputs]
        self.q0 = q0


def bit(spec, q, a):
    return (spec.masks[q] >> a) & 1


def ready(spec, X):
    r = 0
    for q in range(spec.R):
        if (X >> q) & 1:
            r |= spec.masks[q]
    return r


def img(spec, X, a):
    y = 0
    for q in range(spec.R):
        if ((X >> q) & 1) and ((spec.masks[q] >> a) & 1):
            y |= 1 << spec.step[q][a]
    return y


def outconst(spec, i, X):
    return len({spec.outputs[q][i] for q in range(spec.R) if (X >> q) & 1}) == 1


def strict_ok(spec, supps, trans, lossless=False):
    """Independent strict verifier. Returns (ok, info)."""
    R = spec.R
    n = [len(supps[0]), len(supps[1])]
    allm = (1 << R) - 1
    errs = []
    for i in range(2):
        if len(set(supps[i])) != n[i]:
            errs.append(f"dup{i}")
        u = 0
        for X in supps[i]:
            if X == 0:
                errs.append(f"empty{i}")
            u |= X
            if not outconst(spec, i, X):
                errs.append(f"outconst{i}")
            for a in range(spec.A):
                y = img(spec, X, a)
                if y and not any((y & ~Z) == 0 for Z in supps[i]):
                    errs.append(f"closure{i}_{a}")
        if u != allm:
            errs.append(f"cover{i}")
        if not ((supps[i][0] >> spec.q0) & 1):
            errs.append(f"init{i}")
    ready_sets = [[ready(spec, X) for X in supps[i]] for i in range(2)]
    # readiness-definedness and image containment
    for i in range(2):
        for st, X in enumerate(supps[i]):
            for a in range(spec.A):
                key = (i, st, a)
                rdy = bool((ready_sets[i][st] >> a) & 1)
                if rdy:
                    if key not in trans:
                        errs.append(f"misstrans{i}_{st}_{a}")
                        continue
                    t = trans[key]
                    if not (0 <= t < n[i]):
                        errs.append(f"badtgt{i}_{st}_{a}")
                        continue
                    if img(spec, X, a) & ~supps[i][t]:
                        errs.append(f"imgcontain{i}_{st}_{a}")
                elif key in trans:
                    errs.append(f"extratrans{i}_{st}_{a}")
    # BFS with functional chart on pairs
    p2q = {(0, 0): spec.q0}
    seen = {(spec.q0, 0, 0)}
    dq = deque([(spec.q0, 0, 0)])
    while dq:
        q, s0, s1 = dq.popleft()
        X0, X1 = supps[0][s0], supps[1][s1]
        if not ((X0 >> q) & 1 and (X1 >> q) & 1):
            errs.append(f"contain_{q}_{s0}_{s1}")
        for a in range(spec.A):
            r0 = bool((ready_sets[0][s0] >> a) & 1)
            r1 = bool((ready_sets[1][s1] >> a) & 1)
            if (r0 and r1) != bool(bit(spec, q, a)):
                errs.append(f"guard_{q}_{s0}_{s1}_{a}")
            if bit(spec, q, a):
                k0, k1 = (0, s0, a), (1, s1, a)
                if k0 not in trans or k1 not in trans:
                    continue
                ns0, ns1 = trans[k0], trans[k1]
                nq = spec.step[q][a]
                if (ns0, ns1) in p2q and p2q[(ns0, ns1)] != nq:
                    errs.append(f"nonfunc_{ns0}_{ns1}")
                else:
                    p2q[(ns0, ns1)] = nq
                if not (((supps[0][ns0] >> nq) & 1) and ((supps[1][ns1] >> nq) & 1)):
                    errs.append(f"tgtcontain_{q}_{s0}_{s1}_{a}")
                st = (nq, ns0, ns1)
                if st not in seen:
                    seen.add(st)
                    dq.append(st)
    # exact projection
    for i in range(2):
        for st, X in enumerate(supps[i]):
            real = 0
            for (q, a, b) in seen:
                if (a if i == 0 else b) == st:
                    real |= 1 << q
            if real != X:
                errs.append(f"exact{i}_{st}")
    loss = 0
    per_q = []
    for q in range(R):
        Aq = {st for st, X in enumerate(supps[0]) if (X >> q) & 1}
        Bq = {st for st, Y in enumerate(supps[1]) if (Y >> q) & 1}
        Eq = {(a, b) for (qq, a, b) in seen if qq == q}
        box = {(a, b) for a in Aq for b in Bq}
        l = len(box - Eq)
        loss += l
        per_q.append(l)
        if {a for a, b in Eq} != Aq or {b for a, b in Eq} != Bq:
            errs.append(f"proj_{q}")
        if lossless and Eq != box:
            errs.append(f"lossy_{q}")
    return len(errs) == 0, {
        "errors": errs, "pairs": len(p2q), "triples": len(seen),
        "join_loss": loss, "per_q_loss": per_q,
    }


def residual_reach(spec):
    seen = {spec.q0}
    dq = deque([spec.q0])
    while dq:
        q = dq.popleft()
        for a in range(spec.A):
            if bit(spec, q, a):
                y = spec.step[q][a]
                if y not in seen:
                    seen.add(y)
                    dq.append(y)
    return seen


# ---------------------------------------------------------------------------
# Independent data / builders
# ---------------------------------------------------------------------------
M34 = (126, 62, 62, 94, 94, 30, 31)
ST34 = (
    (0, 1, 2, 3, 4, 0, 0),
    (1, 1, 1, 5, 6, 0, 1),
    (2, 2, 2, 5, 5, 2, 2),
    (3, 5, 5, 3, 3, 3, 3),
    (4, 6, 5, 4, 4, 4, 0),
    (5, 5, 5, 5, 5, 5, 5),
    (6, 6, 6, 6, 6, 6, 6),
)
O34 = ((1, 1), (0, 1), (0, 1), (1, 0), (1, 0), (0, 0), (0, 0))


def r34():
    return S(7, 7, M34, ST34, O34, 0)


UF0, UF1 = (25, 36, 98), (7, 40, 112)
UT0 = ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1))
UT1 = ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))
L63F0, L63F1 = (1, 2, 8, 16, 64, 36), (7, 40, 112)
L63T0 = ((-1, -1, -1, -1, 4, -1), (1, 1, 5, 4, 4, 5), (5, 1, 5, 5, 4, 5),
         (2, 5, 2, 3, 4, 5), (3, 4, 2, 3, 4, 5), (0, 0, -1, -1, -1, 5),
         (0, -1, 2, 0, -1, -1))
L63T1 = ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))
L36F0, L36F1 = (25, 36, 98), (1, 2, 4, 16, 64, 40)
L36T0 = ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1))
L36T1 = ((-1, -1, -1, -1, 4, -1), (1, 1, 2, 4, 4, 5), (2, 1, 2, 5, 4, 5),
         (5, 5, 5, 3, 4, 5), (3, 4, 5, 3, 4, 5), (0, 0, 2, -1, -1, -1),
         (0, -1, -1, 0, -1, 5))


def make_trans(T, off0=0, off1=0, aoff=0):
    tr = {}
    for i, Ti in enumerate(T):
        off = off0 if i == 0 else off1
        for a in range(7):
            for st in range(len(Ti[a])):
                if Ti[a][st] >= 0:
                    tr[(i, off + st, aoff + a)] = off + Ti[a][st]
    return tr


def shift(X, b):
    y = 0
    for l in range(7):
        if (X >> l) & 1:
            y |= 1 << (7 * b + l)
    return y


def composite(m):
    R = 7 * m
    Ai = 7 * m
    nc = max(0, m - 1)
    A = Ai + nc
    masks = [0] * R
    step = [[q for _ in range(A)] for q in range(R)]
    outs = [None] * R
    for b in range(m):
        for l in range(7):
            q = 7 * b + l
            masks[q] = M34[l] << (7 * b)
            if l == 0 and b < m - 1:
                masks[q] |= 1 << (Ai + b)
            outs[q] = (2 * b + O34[l][0], 2 * b + O34[l][1])
            for j in range(7):
                step[q][7 * b + j] = 7 * b + ST34[l][j] if (M34[l] >> j) & 1 else q
            for cc in range(nc):
                step[q][Ai + cc] = q
            if l == 0 and b < m - 1:
                step[q][Ai + b] = 7 * (b + 1)
    return S(R, A, masks, step, outs, 0)


def composite_witness(m, kinds):
    n0s = [{"u": 3, "63": 6, "36": 3}[k] for k in kinds]
    n1s = [{"u": 3, "63": 3, "36": 6}[k] for k in kinds]
    s0, s1, tr = [], [], {}
    o0 = o1 = 0
    for b, k in enumerate(kinds):
        if k == "u":
            F0, F1, T = UF0, UF1, (UT0, UT1)
        elif k == "63":
            F0, F1, T = L63F0, L63F1, (L63T0, L63T1)
        else:
            F0, F1, T = L36F0, L36F1, (L36T0, L36T1)
        s0 += [shift(X, b) for X in F0]
        s1 += [shift(Y, b) for Y in F1]
        tr.update(make_trans(T, o0, o1, 7 * b))
        if b < m - 1:
            c = 7 * m + b
            tr[(0, o0, c)] = o0 + n0s[b]
            tr[(1, o1, c)] = o1 + n1s[b]
        o0 += n0s[b]
        o1 += n1s[b]
    return (tuple(s0), tuple(s1)), tr


def tensor(s1, s2):
    R1, A1, R2, A2 = s1.R, s1.A, s2.R, s2.A
    R, A = R1 * R2, A1 * A2
    masks, step, outs = [], [], []
    for q1 in range(R1):
        for q2 in range(R2):
            q = q1 * R2 + q2
            m = 0
            for a1 in range(A1):
                if bit(s1, q1, a1):
                    for a2 in range(A2):
                        if bit(s2, q2, a2):
                            m |= 1 << (a1 * A2 + a2)
            masks.append(m)
            row = []
            for a in range(A):
                a1, a2 = divmod(a, A2)
                row.append(q1 * R2 + q2 if not (bit(s1, q1, a1) and bit(s2, q2, a2))
                           else s1.step[q1][a1] * R2 + s2.step[q2][a2])
            step.append(row)
            outs.append(((s1.outputs[q1][0], s2.outputs[q2][0]),
                         (s1.outputs[q1][1], s2.outputs[q2][1])))
    return S(R, A, masks, step, outs, 0)


def prod_support(X, Y, s1, s2):
    b = 0
    for q1 in range(s1.R):
        if (X >> q1) & 1:
            for q2 in range(s2.R):
                if (Y >> q2) & 1:
                    b |= 1 << (q1 * s2.R + q2)
    return b


def tensor_witness(s1, s2, F01, F11, T1, F02, F12, T2):
    s0 = tuple(prod_support(X, Y, s1, s2) for X in F01 for Y in F02)
    s1_ = tuple(prod_support(X, Y, s1, s2) for X in F11 for Y in F12)
    n01, n11, n02, n12 = len(F01), len(F11), len(F02), len(F12)
    tr = {}
    for i in range(2):
        TA, TB = T1[i], T2[i]
        nA = n01 if i == 0 else n11
        nB = n02 if i == 0 else n12
        for sa in range(nA):
            for sb in range(nB):
                st = sa * nB + sb
                for a1 in range(7):
                    for a2 in range(7):
                        ta, tb = TA[a1][sa], TB[a2][sb]
                        if ta >= 0 and tb >= 0:
                            tr[(i, st, a1 * 7 + a2)] = ta * nB + tb
    return (s0, s1_), tr


def star_spec(m):
    return S(m, m, [(1 << m) - 1] * m, [[j for j in range(m)] for _ in range(m)],
             [(0, 0)] * m, 0)


def const_map_spec(R):
    return S(R, R, [(1 << R) - 1] * R, [[j for j in range(R)] for _ in range(R)],
             [(0, 0)] * R, 0)


def grid_witness(spec, p, q):
    R = spec.R
    rows = [0] * p
    cols = [0] * q
    for r in range(R):
        i, j = divmod(r, q)
        rows[i] |= 1 << r
        cols[j] |= 1 << r
    rows = tuple(X for X in rows if X)
    cols = tuple(Y for Y in cols if Y)
    row_of = {r: i for i, X in enumerate(rows) for r in range(R) if (X >> r) & 1}
    col_of = {r: j for j, Y in enumerate(cols) for r in range(R) if (Y >> r) & 1}
    tr = {}
    for a in range(spec.A):
        for i in range(len(rows)):
            tr[(0, i, a)] = row_of[a]
        for j in range(len(cols)):
            tr[(1, j, a)] = col_of[a]
    return (rows, cols), tr


# ---------------------------------------------------------------------------
def run():
    data = json.loads(RESULTS.read_text())
    check(data.get("schema") == "computation_as_spacetime_wave6_W6A_operational_premium_v1",
          "schema mismatch")

    # ---- R34 enumeration, recomputed independently ----
    r34s = r34()
    C = [[X for X in range(1, 1 << 7) if outconst(r34s, i, X)] for i in range(2)]
    check(len(C[0]) == 22 and len(C[1]) == 22, "r34 candidate counts")
    rb = data["r34_block"]
    check(rb["candidate_support_counts"] == [22, 22], "results candidate counts")

    def fam_valid(F):
        u = 0
        for X in F:
            u |= X
        if u != 127 or not any(X & 1 for X in F):
            return False
        for X in F:
            for a in range(7):
                y = img(r34s, X, a)
                if y and not any((y & ~Z) == 0 for Z in F):
                    return False
        return True

    vcounts = []
    for i in range(2):
        cs = []
        for n in range(1, 8):
            cs.append(sum(1 for F in combinations(C[i], n) if fam_valid(F)))
        vcounts.append(cs)
    check(vcounts[0] == [0, 0, 2, 32, 240, 1089, 3287], "r34 valid comp0 counts")
    check(vcounts[1] == vcounts[0], "r34 valid comp1 counts")
    check(rb["valid_family_counts_by_size"]["comp0"] == vcounts[0], "results valid counts")

    # filter pairs
    cb = {}
    for X in C[0]:
        b = 0
        RX = ready(r34s, X)
        for j, Y in enumerate(C[1]):
            I = X & Y
            if I == 0:
                ok = True
            elif I.bit_count() > 1:
                ok = False
            else:
                q = (I & -I).bit_length() - 1
                ok = (RX & ready(r34s, Y)) == M34[q]
            if ok:
                b |= 1 << j
        cb[X] = b
    V = [[[F for F in combinations(C[i], n) if fam_valid(F)] for n in range(1, 8)]
         for i in range(2)]
    idx = {Y: j for j, Y in enumerate(C[1])}
    prof = {}
    for n0 in range(1, 8):
        for F0 in V[0][n0 - 1]:
            allowed = (1 << 22) - 1
            for X in F0:
                allowed &= cb[X]
            for n1 in range(1, 8):
                if allowed.bit_count() < n1:
                    continue
                c = 0
                for F1 in V[1][n1 - 1]:
                    msk = 0
                    for Y in F1:
                        msk |= 1 << idx[Y]
                    if msk & ~allowed == 0:
                        c += 1
                if c:
                    prof[f"{n0},{n1}"] = prof.get(f"{n0},{n1}", 0) + c
    check(prof == rb["lossless_filter_profile_counts"], "r34 filter profile counts")
    check(sum(prof.values()) == 37184, "r34 filter total 37184")
    check(all(max(map(int, k.split(","))) > 5 for k in prof), "no filter pair max<=5")
    check(min(max(map(int, k.split(","))) for k in prof) == 6, "min filter peak 6")
    check(min(sum(map(int, k.split(","))) for k in prof) == 9, "min filter total 9")
    ex = rb["exact_optima"]
    check(ex["unrestricted_min_peak"] == 3 and ex["unrestricted_min_total"] == 6,
          "r34 U optima")
    check(ex["lossless_min_peak"] == 6 and ex["lossless_min_total"] == 9,
          "r34 L optima")
    check(ex["peak_premium"] == 3 and ex["total_premium"] == 3, "r34 premium")
    # witnesses
    wdata = rb["witnesses"]
    triples = [
        ("unrestricted_3_3", (UF0, UF1), (UT0, UT1), False, 9, 1),
        ("lossless_6_3", (L63F0, L63F1), (L63T0, L63T1), True, 8, 0),
        ("lossless_3_6", (L36F0, L36F1), (L36T0, L36T1), True, 8, 0),
    ]
    for name, supps, T, ll, pairs, loss in triples:
        tr = make_trans(T)
        ok, info = strict_ok(r34s, supps, tr, ll)
        check(ok, f"r34 witness {name} strict ok")
        check(info["pairs"] == pairs and info["join_loss"] == loss,
              f"r34 witness {name} pairs/loss")
        check(wdata[name]["ok"] and wdata[name]["pairs"] == pairs
              and wdata[name]["join_loss"] == loss, f"results r34 witness {name}")

    # ---- composite family ----
    comp = data["composite_family"]
    check(comp["all_rows_match"], "composite all rows match flag")
    rows = {r["m"]: r for r in comp["rows"]}
    for m in range(1, 11):
        sp = composite(m)
        check(sp.R == 7 * m and sp.A == 8 * m - 1, f"composite spec dims m={m}")
        check(len(residual_reach(sp)) == sp.R, f"composite reach m={m}")
        (su0, su1), tu = composite_witness(m, ["u"] * m)
        ok, iu = strict_ok(sp, (su0, su1), tu, False)
        check(ok and max(len(su0), len(su1)) == 3 * m
              and len(su0) + len(su1) == 6 * m, f"composite U witness m={m}")
        k = m // 2
        (sl0, sl1), tl = composite_witness(m, ["63"] * k + ["36"] * (m - k))
        ok2, il = strict_ok(sp, (sl0, sl1), tl, True)
        target_peak = max(3 * m + 3 * k, 6 * m - 3 * k)
        check(ok2 and max(len(sl0), len(sl1)) == target_peak
              and len(sl0) + len(sl1) == 9 * m, f"composite L witness m={m}")
        check(target_peak == min(max(3 * m + 3 * x, 6 * m - 3 * x)
                                 for x in range(m + 1)), f"IP optimum m={m}")
        row = rows[m]
        check(row["unrestricted_witness"]["ok"] and row["lossless_witness"]["ok"],
              f"results composite witnesses m={m}")
        check(row["exact_claim"]["unrestricted_min_peak"] == 3 * m
              and row["exact_claim"]["unrestricted_min_total"] == 6 * m
              and row["exact_claim"]["lossless_min_peak"] == target_peak
              and row["exact_claim"]["lossless_min_total"] == 9 * m,
              f"results composite claim m={m}")
        check(row["exact_claim"]["peak_premium"] == target_peak - 3 * m
              and row["exact_claim"]["total_premium"] == 3 * m,
              f"results composite premium m={m}")
        check(row["matches_claim"], f"results composite match flag m={m}")
    # block-local enumeration m=2
    sp2 = composite(2)
    for i in range(2):
        cands = [X for X in range(1, 1 << 14) if outconst(sp2, i, X)]
        check(len(cands) == 44, f"m2 candidate supports comp{i}")
        check(all(not ((X & 127) and (X & ~127)) for X in cands),
              f"m2 block-local comp{i}")
    check(comp["m2_block_local_enumeration"]["comp0"]["n_output_constant_supports"] == 44,
          "results m2 enum")

    # ---- tensor route ----
    tr = data["tensor_route"]
    sp = tensor(r34s, r34s)
    check(sp.R == 49 and sp.A == 49, "tensor dims")
    check(len(residual_reach(sp)) == 49, "tensor residual reachability")
    (u0, u1), tu = tensor_witness(r34s, r34s, UF0, UF1, (UT0, UT1),
                                   UF0, UF1, (UT0, UT1))
    ok, iu = strict_ok(sp, (u0, u1), tu, False)
    check(ok and iu["pairs"] == 81 and max(len(u0), len(u1)) == 9, "tensor U lift")
    (m0, m1), tm = tensor_witness(r34s, r34s, L63F0, L63F1, (L63T0, L63T1),
                                   L36F0, L36F1, (L36T0, L36T1))
    ok, im = strict_ok(sp, (m0, m1), tm, True)
    check(ok and im["pairs"] == 64 and max(len(m0), len(m1)) == 18, "tensor L mixed")
    (l0, l1), tll = tensor_witness(r34s, r34s, L63F0, L63F1, (L63T0, L63T1),
                                    L63F0, L63F1, (L63T0, L63T1))
    ok, il = strict_ok(sp, (l0, l1), tll, True)
    check(ok and il["pairs"] == 64 and (len(l0), len(l1)) == (36, 9), "tensor L both63")
    check(tr["naive_unrestricted_product_witness"]["ok"]
          and tr["mixed_lossless_product_witness"]["ok"]
          and tr["both_63_lossless_product_witness"]["ok"], "results tensor flags")

    # ---- star lift / constant-map class ----
    sr = data["star_lift_route"]
    check(sr["all_grids_ok"], "star all grids ok")
    for m in range(2, 7):
        sp = star_spec(m)
        p = _ceil_sqrt(m)
        q = (m + p - 1) // p
        supps, tr_ = grid_witness(sp, p, q)
        ok, info = strict_ok(sp, supps, tr_, True)
        check(ok, f"star grid m={m}")
        check(max(len(supps[0]), len(supps[1])) == p, f"star grid peak m={m}")
        check(len(supps[0]) + len(supps[1]) == _ceil_2sqrt(m),
              f"star grid total m={m}")
        check(any(r["m"] == m and r["ok"] and r["grid_lossless_peak"] == p
                  and r["grid_lossless_total"] == _ceil_2sqrt(m)
                  for r in sr["star_grid_rows"]), f"results star row m={m}")
    for m in (2, 3):
        lay = sr["star_relation_layouts"][str(m)]
        check(lay["found"], f"star layout found m={m}")
        Q = (1 << m) - 1
        F = tuple([Q] + [1 << i for i in range(m)])
        tr_ = {(i, s, a): t for [i, s, a, t] in lay["transitions"]}
        ok, info = strict_ok(star_spec(m), (F, F), tr_, False)
        check(ok and info["pairs"] == 3 * m + 1 and info["join_loss"] == m - 1,
              f"star layout strict m={m}")
    for R in range(1, 11):
        sp = const_map_spec(R)
        p = _ceil_sqrt(R)
        q = (R + p - 1) // p
        supps, tr_ = grid_witness(sp, p, q)
        ok, info = strict_ok(sp, supps, tr_, True)
        check(ok and max(len(supps[0]), len(supps[1])) == p
              and len(supps[0]) + len(supps[1]) == _ceil_2sqrt(R),
              f"const-map grid R={R} peak+total")
        check(any(r["R"] == R and r["ok"] and r["peak"] == p
                  and r["total"] == _ceil_2sqrt(R)
                  and r["profile"] == [len(supps[0]), len(supps[1])]
                  for r in sr["constant_map_class_rows"]),
              f"results const-map R={R} peak+total")

    # ---- corrections ----
    corr = data["corrections"]
    X0 = 25
    check(img(r34s, X0, 3) == 24 and 24 != 25 and (24 & ~25) == 0, "lemma1 counterexample U")
    check(img(r34s, 36, 3) == 32 and 32 != 36 and (32 & ~36) == 0, "lemma1 counterexample L")
    check(corr["T11_lemma1_counterexample"]["strict_containment_unrestricted"]
          and corr["T11_lemma1_counterexample"]["strict_containment_lossless"],
          "results lemma1 flags")
    triv = S(3, 1, [1, 1, 1], [[0], [1], [2]], [(0, 0)] * 3, 0)
    check(len(residual_reach(triv)) == 1 < 3, "theoremA infeasible")
    check(corr["T11_theoremA_counterexample"]["infeasible"], "results theoremA flag")
    swap = S(2, 1, [1, 1], [[1], [0]], [(0, 0)] * 2, 0)
    # permissive loop (no pair functionality)
    seen = {(swap.q0, 0, 0)}
    dq = deque(seen)
    permissive_ok = True
    while dq and permissive_ok:
        q, s0, s1 = dq.popleft()
        X0b, X1b = 3, 3
        for a in range(1):
            if bit(swap, q, a):
                st = (swap.step[q][a], 0, 0)
                if st not in seen:
                    seen.add(st)
                    dq.append(st)
    permissive_ok = len(seen) == 2
    ok_strict, _ = strict_ok(swap, ((3,), (3,)), {(0, 0, 0): 0, (1, 0, 0): 0}, False)
    check(permissive_ok and not ok_strict, "R12 functionality gap")
    ok12, i12 = strict_ok(swap, ((3,), (1, 2)),
                          {(0, 0, 0): 0, (1, 0, 0): 1, (1, 1, 0): 0}, True)
    check(ok12 and i12["pairs"] == 2, "strict (1,2) witness")
    check(corr["R12_verifier_functionality_gap"]["permissive_accepts_(1,1)"]
          and corr["R12_verifier_functionality_gap"]["strict_rejects_(1,1)"]
          and corr["R12_verifier_functionality_gap"]["strict_lossless_witness_(1,2)_ok"],
          "results R12 gap flags")

    # ---- universal bounds consistency ----
    ub = data["universal_bounds"]
    check("n0*n1 >= R" in ub["n0_n1_ge_R"], "universal bound recorded")
    check(ub.get("total_premium_upper") == "T_l - T_u <= 2R - ceil(2*sqrt R)",
          "universal total premium upper bound string")
    check(ub.get("total_lower") == "T_u >= ceil(2*sqrt R)",
          "universal total lower bound string")
    # Independent exact integer check of min{n0+n1 : n0*n1 >= R} = ceil(2 sqrt R).
    sum_checks_ok = True
    peak_checks_ok = True
    for R in range(1, 501):
        best_sum = min(n0 + (R + n0 - 1) // n0 for n0 in range(1, R + 1))
        best_peak = min(max(n0, (R + n0 - 1) // n0) for n0 in range(1, R + 1))
        if best_sum != _ceil_2sqrt(R):
            sum_checks_ok = False
            break
        if best_peak != _ceil_sqrt(R):
            peak_checks_ok = False
            break
    check(sum_checks_ok, "integer min n0+n1 == ceil(2*sqrt R) for R=1..500")
    check(peak_checks_ok, "integer min peak == ceil(sqrt R) for R=1..500")
    check(min(n0 + (2 + n0 - 1) // n0 for n0 in range(1, 3)) == 3
          and 2 * _ceil_sqrt(2) == 4,
          "R=2 witness: true min sum 3 vs naive doubled-ceiling bound 4")

    out = {"ok": len(FAILS) == 0, "checks": CHECKS, "failures": FAILS[:20]}
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(run())
