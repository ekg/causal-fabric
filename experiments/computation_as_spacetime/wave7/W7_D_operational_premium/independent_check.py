"""Independent re-implementation checker for W7-D (stdlib only; no import of
experiment.py or w7d_lib.py).  Rebuilds the Round-34 data and all key
witnesses from scratch and re-verifies them with an independently written
strict functional-chart verifier (k components, proper-subset parts).

Run:  timeout 120 python3 independent_check.py
Prints {"ok": bool, "checks": int, "failures": [...]}.
"""
from __future__ import annotations
import json
import math
from collections import deque
from itertools import product

FAIL = []
CHECKS = 0


def chk(cond, label):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAIL.append(label)


R34_MASKS = (126, 62, 62, 94, 94, 30, 31)
R34_STEP = ((0, 1, 2, 3, 4, 0, 0), (1, 1, 1, 5, 6, 0, 1), (2, 2, 2, 5, 5, 2, 2),
            (3, 5, 5, 3, 3, 3, 3), (4, 6, 5, 4, 4, 4, 0), (5, 5, 5, 5, 5, 5, 5),
            (6, 6, 6, 6, 6, 6, 6))
R34_OUT = ((1, 1), (0, 1), (0, 1), (1, 0), (1, 0), (0, 0), (0, 0))
WIT = {
    "u": ((25, 36, 98), (7, 40, 112),
          ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1)),
          ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))),
    "l63": ((1, 2, 8, 16, 64, 36), (7, 40, 112),
            ((-1, -1, -1, -1, 4, -1), (1, 1, 5, 4, 4, 5), (5, 1, 5, 5, 4, 5),
             (2, 5, 2, 3, 4, 5), (3, 4, 2, 3, 4, 5), (0, 0, -1, -1, -1, 5),
             (0, -1, 2, 0, -1, -1)),
            ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))),
    "l36": ((25, 36, 98), (1, 2, 4, 16, 64, 40),
            ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1)),
            ((-1, -1, -1, -1, 4, -1), (1, 1, 2, 4, 4, 5), (2, 1, 2, 5, 4, 5),
             (5, 5, 5, 3, 4, 5), (3, 4, 5, 3, 4, 5), (0, 0, 2, -1, -1, -1),
             (0, -1, -1, 0, -1, 5))),
}


def adv(spec, X, a):
    b = 0
    for q in range(spec["R"]):
        if (X >> q) & 1 and (spec["masks"][q] >> a) & 1:
            b |= 1 << spec["step"][q][a]
    return b


def ready(spec, comp, X):
    am = 0
    for a, p in enumerate(spec["parts"]):
        if comp in p:
            am |= 1 << a
    b = 0
    for q in range(spec["R"]):
        if (X >> q) & 1:
            b |= spec["masks"][q] & am
    return b


def strict_verify(spec, supps, trans, lossless):
    """Fresh strict verifier. supps: list of per-component tuples of bitmasks."""
    k, R, A = spec["k"], spec["R"], spec["A"]
    allm = (1 << R) - 1
    err = 0
    for i in range(k):
        if len(set(supps[i])) != len(supps[i]) or not supps[i]:
            err += 1
        u = 0
        for X in supps[i]:
            if X == 0 or X & ~allm:
                err += 1
            u |= X
            if len({spec["outputs"][q][i] for q in range(R) if (X >> q) & 1}) > 1:
                err += 1
        if u != allm or not ((supps[i][0] >> spec["q0"]) & 1):
            err += 1
    rdy = [[ready(spec, i, X) for X in supps[i]] for i in range(k)]
    for i in range(k):
        am = 0
        for a, p in enumerate(spec["parts"]):
            if i in p:
                am |= 1 << a
        for s, X in enumerate(supps[i]):
            for a in range(A):
                if not ((am >> a) & 1):
                    continue
                key = (i, s, a)
                isr = bool((rdy[i][s] >> a) & 1)
                if isr:
                    if key not in trans:
                        err += 1
                        continue
                    t = trans[key]
                    if not (0 <= t < len(supps[i])) or (adv(spec, X, a) & ~supps[i][t]):
                        err += 1
                elif key in trans:
                    err += 1
    init = tuple(0 for _ in range(k))
    tmap = {init: spec["q0"]}
    dq = deque([init])
    while dq:
        tup = dq.popleft()
        q = tmap[tup]
        for i in range(k):
            if not ((supps[i][tup[i]] >> q) & 1):
                err += 1
        for a in range(A):
            P = spec["parts"][a]
            en = all(bool((rdy[i][tup[i]] >> a) & 1) for i in P)
            if en != bool((spec["masks"][q] >> a) & 1):
                err += 1
            if not (spec["masks"][q] >> a) & 1:
                continue
            nt = list(tup)
            ok = True
            for i in P:
                if (i, tup[i], a) not in trans:
                    ok = False
                    err += 1
                    break
                nt[i] = trans[(i, tup[i], a)]
            if not ok:
                continue
            nt = tuple(nt)
            nq = spec["step"][q][a]
            if nt in tmap and tmap[nt] != nq:
                err += 1
            tmap.setdefault(nt, nq)
            for i in range(k):
                if not ((supps[i][nt[i]] >> nq) & 1):
                    err += 1
            # enqueue new tuples exactly once
            if nt not in SEEN[0]:
                SEEN[0].add(nt)
                dq.append(nt)
    for i in range(k):
        for s, X in enumerate(supps[i]):
            r = 0
            for tup, q in tmap.items():
                if tup[i] == s:
                    r |= 1 << q
            if r != X:
                err += 1
    for q in range(R):
        E = {t for t, qq in tmap.items() if qq == q}
        Aq = [{s for s, X in enumerate(supps[i]) if (X >> q) & 1} for i in range(k)]
        box = set(product(*Aq))
        if lossless and E != box:
            err += 1
        for i in range(k):
            if {t[i] for t in E} != Aq[i]:
                err += 1
    return err == 0, len(tmap)


# Non-reentrant helper set for enqueue order (single-threaded use).
SEEN = [set()]


def verify(spec, supps, trans, lossless):
    SEEN[0] = {tuple(0 for _ in range(spec["k"]))}
    return strict_verify(spec, supps, trans, lossless)


def r34_spec():
    return {"R": 7, "A": 7, "k": 2, "q0": 0,
            "parts": [frozenset({0, 1})] * 7,
            "masks": list(R34_MASKS),
            "step": [list(r) for r in R34_STEP],
            "outputs": [tuple(o) for o in R34_OUT]}


def tables_to_trans(T0, T1):
    trans = {}
    for i, T in enumerate((T0, T1)):
        for a, row in enumerate(T):
            for s, t in enumerate(row):
                if t >= 0:
                    trans[(i, s, a)] = t
    return trans


def r34_wit(name):
    F0, F1, T0, T1 = WIT[name]
    return (tuple(F0), tuple(F1)), tables_to_trans(T0, T1)


# ---- 1. R34 witnesses ----
sp = r34_spec()
for name, lossless in (("u", False), ("l63", True), ("l36", True)):
    supps, trans = r34_wit(name)
    ok, pairs = verify(sp, supps, trans, lossless)
    chk(ok, f"r34_{name}_strict")
    inc = sum(bin(X).count("1") for comp in supps for X in comp)
    chk(inc == (16 if name == "u" else 15), f"r34_{name}_incidence_{inc}")
    chk(pairs == (9 if name == "u" else 8), f"r34_{name}_pairs_{pairs}")

# ---- 2. Composite S_m for m=1,2 ----
def build_composite(m):
    R = 7 * m
    Aint = 7 * m
    nconn = max(0, m - 1)
    A = Aint + nconn
    masks = [0] * R
    step = [[q for _ in range(A)] for q in range(R)]
    outputs = [None] * R
    for b in range(m):
        for l in range(7):
            q = 7 * b + l
            masks[q] = R34_MASKS[l] << (7 * b)
            if l == 0 and b < m - 1:
                masks[q] |= 1 << (Aint + b)
            outputs[q] = (2 * b + R34_OUT[l][0], 2 * b + R34_OUT[l][1])
            for j in range(7):
                if (R34_MASKS[l] >> j) & 1:
                    step[q][7 * b + j] = 7 * b + R34_STEP[l][j]
                else:
                    step[q][7 * b + j] = q
            for cc in range(nconn):
                step[q][Aint + cc] = q
            if l == 0 and b < m - 1:
                step[q][Aint + b] = 7 * (b + 1)
    return {"R": R, "A": A, "k": 2, "q0": 0,
            "parts": [frozenset({0, 1})] * A,
            "masks": masks, "step": step, "outputs": outputs}


def shift(local, b):
    return sum((1 << (7 * b + l)) for l in range(7) if (local >> l) & 1)


def comp_witness(m, orient):
    spec = build_composite(m)
    assert len(orient) == m
    n0 = [{"u": 3, "63": 6, "36": 3}[o] for o in orient]
    n1 = [{"u": 3, "63": 3, "36": 6}[o] for o in orient]
    S0, S1, trans = [], [], {}
    o0 = o1 = 0
    TAG = {"u": "u", "63": "l63", "36": "l36"}
    for b, tag in enumerate(orient):
        F0, F1, T0, T1 = WIT[TAG[tag]]
        S0.extend(shift(X, b) for X in F0)
        S1.extend(shift(Y, b) for Y in F1)
        for i, T in enumerate((T0, T1)):
            off = o0 if i == 0 else o1
            for a in range(7):
                for st, t in enumerate(T[a]):
                    if t >= 0:
                        trans[(i, off + st, 7 * b + a)] = off + t
        if b < m - 1:
            c = 7 * m + b
            trans[(0, o0, c)] = o0 + n0[b]
            trans[(1, o1, c)] = o1 + n1[b]
        o0 += n0[b]
        o1 += n1[b]
    return spec, (tuple(S0), tuple(S1)), trans


for m in (1, 2):
    spec, supps, trans = comp_witness(m, ["u"] * m)
    ok, pairs = verify(spec, supps, trans, False)
    chk(ok and len(supps[0]) == 3 * m and len(supps[1]) == 3 * m,
        f"composite_u_m{m}_profile_{len(supps[0])},{len(supps[1])}")
    k = m // 2
    spec, supps, trans = comp_witness(m, ["63"] * k + ["36"] * (m - k))
    ok, pairs = verify(spec, supps, trans, True)
    exp0 = 6 * k + 3 * (m - k)
    exp1 = 3 * k + 6 * (m - k)
    chk(ok and len(supps[0]) == exp0 and len(supps[1]) == exp1,
        f"composite_l_m{m}_profile_{len(supps[0])},{len(supps[1])}")
    incu = sum(bin(X).count("1") for comp in supps for X in comp)
    chk(incu == 15 * m, f"composite_l_m{m}_incidence_{incu}")

# ---- 3. Tensor square witnesses ----
def tensor_spec(s1, s2):
    R1, A1, R2, A2 = s1["R"], s1["A"], s2["R"], s2["A"]
    R, A = R1 * R2, A1 * A2
    idx = lambda x, y: x * R2 + y
    masks, step, outputs = [], [], []
    for q1 in range(R1):
        for q2 in range(R2):
            m = 0
            for a1 in range(A1):
                if (s1["masks"][q1] >> a1) & 1:
                    for a2 in range(A2):
                        if (s2["masks"][q2] >> a2) & 1:
                            m |= 1 << (a1 * A2 + a2)
            masks.append(m)
            row = []
            for a in range(A):
                a1, a2 = divmod(a, A2)
                if (s1["masks"][q1] >> a1) & 1 and (s2["masks"][q2] >> a2) & 1:
                    row.append(idx(s1["step"][q1][a1], s2["step"][q2][a2]))
                else:
                    row.append(idx(q1, q2))
            step.append(row)
            outputs.append(((s1["outputs"][q1][0], s2["outputs"][q2][0]),
                            (s1["outputs"][q1][1], s2["outputs"][q2][1])))
    return {"R": R, "A": A, "k": 2, "q0": 0,
            "parts": [frozenset({0, 1})] * A,
            "masks": masks, "step": step, "outputs": outputs}


def prod_supp(X, Y, s1, s2):
    b = 0
    for q1 in range(s1["R"]):
        if (X >> q1) & 1:
            for q2 in range(s2["R"]):
                if (Y >> q2) & 1:
                    b |= 1 << (q1 * s2["R"] + q2)
    return b


def tensor_wit(w1, w2):
    s1, s2 = r34_spec(), r34_spec()
    ts = tensor_spec(s1, s2)
    (F01, F11), T1 = r34_wit(w1)
    (F02, F12), T2 = r34_wit(w2)
    S0 = tuple(prod_supp(X, Y, s1, s2) for X in F01 for Y in F02)
    S1 = tuple(prod_supp(X, Y, s1, s2) for X in F11 for Y in F12)
    trans = {}
    for i in range(2):
        nA = len(F01) if i == 0 else len(F11)
        nB = len(F02) if i == 0 else len(F12)
        for a1 in range(7):
            for a2 in range(7):
                for sA in range(nA):
                    for sB in range(nB):
                        k1 = (i, sA, a1)
                        k2 = (i, sB, a2)
                        if k1 in T1 and k2 in T2:
                            trans[(i, sA * nB + sB, a1 * 7 + a2)] = T1[k1] * nB + T2[k2]
    return ts, (S0, S1), trans


SRC_PAIRS = {"u": 9, "l63": 8, "l36": 8}
for w1, w2, lossless, exp in (
        ("u", "u", False, (9, 9, 81)),
        ("l63", "l36", True, (18, 18, 64)),
        ("l63", "l63", True, (36, 9, 64))):
    ts, supps, trans = tensor_wit(w1, w2)
    ok, pairs = verify(ts, supps, trans, lossless)
    chk(ok, f"tensor_{w1}_{w2}_strict")
    chk((len(supps[0]), len(supps[1]), pairs) == exp,
        f"tensor_{w1}_{w2}_shape_{len(supps[0])},{len(supps[1])},{pairs}")
    chk(pairs == SRC_PAIRS[w1] * SRC_PAIRS[w2], f"tensor_{w1}_{w2}_exact_sync")

# ---- 3b. Counterexample to unrestricted tensor submultiplicativity ----
def residual_reach(spec):
    seen = {spec["q0"]}
    stack = [spec["q0"]]
    while stack:
        q = stack.pop()
        for a in range(spec["A"]):
            if (spec["masks"][q] >> a) & 1:
                nq = spec["step"][q][a]
                if nq not in seen:
                    seen.add(nq)
                    stack.append(nq)
    return seen


S = {"R": 2, "A": 1, "k": 2, "q0": 0, "parts": [frozenset({0, 1})],
     "masks": [1, 1], "step": [[1], [1]],
     "outputs": [(0, 0), (0, 0)]}
S_supps = ((1, 2), (1, 2))
S_trans = {(i, st, 0): 1 for i in range(2) for st in range(2)}
ok_s, pairs_s = verify(S, S_supps, S_trans, True)
chk(ok_s and pairs_s == 2, f"counterexample_S_lossless_{ok_s}_{pairs_s}")
ok_s12, pairs_s12 = verify(S, ((3,), (1, 2)),
                            {(0, 0, 0): 0, (1, 0, 0): 1, (1, 1, 0): 1}, True)
chk(ok_s12 and pairs_s12 == 2, f"counterexample_S_lossless_1_2_{ok_s12}_{pairs_s12}")
TS = tensor_spec(S, S)
reach_ts = residual_reach(TS)
chk(reach_ts == {0, 3}, f"counterexample_SxS_reachable_{sorted(reach_ts)}")
S0p = tuple(prod_supp(X, Y, S, S) for X in S_supps[0] for Y in S_supps[0])
S1p = tuple(prod_supp(X, Y, S, S) for X in S_supps[1] for Y in S_supps[1])
trans_tp = {}
for i in range(2):
    for sA in range(2):
        for sB in range(2):
            trans_tp[(i, sA * 2 + sB, 0)] = 1 * 2 + 1
ok_tp, pairs_tp = verify(TS, (S0p, S1p), trans_tp, True)
chk(not ok_tp and pairs_tp == 2, f"counterexample_naive_product_rejected_{ok_tp}_{pairs_tp}")

# ---- 4. Constant-map k-component grids ----
def const_spec(R, k):
    return {"R": R, "A": R, "k": k, "q0": 0,
            "parts": [frozenset(range(k))] * R,
            "masks": [(1 << R) - 1] * R,
            "step": [[j for j in range(R)] for _ in range(R)],
            "outputs": [tuple(0 for _ in range(k)) for _ in range(R)]}


def star_cells(R, dims):
    k = len(dims)
    if math.prod(dims) < R or sum(dims) - k + 1 > R:
        return None
    used = {tuple(0 for _ in range(k))}
    cells = [tuple(0 for _ in range(k))]
    for i, n in enumerate(dims):
        for c in range(1, n):
            cell = tuple(c if j == i else 0 for j in range(k))
            if cell not in used:
                used.add(cell)
                cells.append(cell)
    if len(cells) > R:
        return None
    for cell in product(*[range(n) for n in dims]):
        if len(cells) == R:
            break
        if cell not in used:
            used.add(cell)
            cells.append(cell)
    if len(cells) != R:
        return None
    for i, n in enumerate(dims):
        if len({c[i] for c in cells}) != n:
            return None
    return cells


def grid_wit_from_dims(R, k, dims):
    spec = const_spec(R, k)
    cells = star_cells(R, dims)
    supps, look = [], []
    for i in range(k):
        by = {}
        for q in range(R):
            by[cells[q][i]] = by.get(cells[q][i], 0) | (1 << q)
        supps.append(tuple(by[c] for c in range(dims[i])))
        look.append({q: cells[q][i] for q in range(R)})
    trans = {}
    for i in range(k):
        for st in range(len(supps[i])):
            for a in range(R):
                trans[(i, st, a)] = look[i][a]
    return spec, tuple(supps), trans


def min_sum_tuple(R, k):
    best = None
    def rec(pref, last, prodv, s):
        nonlocal best
        if len(pref) == k:
            if prodv >= R and (best is None or s < best[0]):
                best = (s, tuple(pref))
            return
        for n in range(last, R + 1):
            if s + n >= (best[0] if best else 10 ** 9):
                break
            rec(pref + [n], n, min(R, prodv * n), s + n)
    rec([], 1, 1, 0)
    return best[1]


def peak_tuple(R, k):
    root = 1
    while root ** k < R:
        root += 1
    choice = None
    for tup in product(range(1, root + 1), repeat=k):
        if max(tup) != root or math.prod(tup) < R:
            continue
        if star_cells(R, tup) is None:
            continue
        key = (sum(tup), tup)
        if choice is None or key < choice:
            choice = key
    return root, choice[1]


for k in (2, 3, 4):
    for R in (1, 2, 3, 5, 7, 10, 12, 16):
        mdims = min_sum_tuple(R, k)
        msum = sum(mdims)
        spec, supps, trans = grid_wit_from_dims(R, k, mdims)
        ok, pairs = verify(spec, supps, trans, True)
        chk(ok and pairs == R, f"const_k{k}_R{R}_minsum_lossless_grid")
        chk(msum == min((sum(t) for t in product(range(1, R + 1), repeat=k)
                         if math.prod(t) >= R), default=None),
            f"const_k{k}_R{R}_minsum_exact")
        root, pdims = peak_tuple(R, k)
        specp, suppsp, transp = grid_wit_from_dims(R, k, pdims)
        okp, pairsp = verify(specp, suppsp, transp, True)
        chk(okp and pairsp == R and max(pdims) == root and len(suppsp[0]) <= root,
            f"const_k{k}_R{R}_peak_grid")
        chk(math.prod(len(x) for x in supps) >= R, f"const_k{k}_R{R}_product")

# ---- 5. Inert embedding (m=1, k=3 all-shared) ----
spec2, supps2, trans2 = comp_witness(1, ["63"])
spec3 = {"R": spec2["R"], "A": spec2["A"], "k": 3, "q0": 0,
         "parts": [frozenset({0, 1, 2})] * spec2["A"],
         "masks": spec2["masks"], "step": spec2["step"],
         "outputs": [tuple(list(o) + [0]) for o in spec2["outputs"]]}
Qm = (1 << spec2["R"]) - 1
supps3 = (supps2[0], supps2[1], (Qm,))
trans3 = dict(trans2)
for a in range(spec3["A"]):
    trans3[(2, 0, a)] = 0
ok, pairs = verify(spec3, supps3, trans3, True)
chk(ok and pairs == 8, f"inert_3comp_lossless_{ok}_{pairs}")

# ---- 6. Universal arithmetic k=2 ----
for R in range(1, 101):
    cs = math.isqrt(R)
    cs = cs if cs * cs == R else cs + 1
    s4 = math.isqrt(4 * R)
    c2 = s4 if s4 * s4 == 4 * R else s4 + 1
    ms = min(p + (R + p - 1) // p for p in range(1, R + 1))
    if ms != c2 or not (cs * cs >= R > (cs - 1) ** 2):
        chk(False, f"arith_R{R}")
chk(True, "arith_range_done")

print(json.dumps({"ok": not FAIL, "checks": CHECKS, "failures": FAIL}, sort_keys=True))
